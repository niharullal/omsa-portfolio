# 05_logistic_models.R
# Deliverable 2: logistic regression models for yards after catch (YAC).
#
# Three models, in order:
#   Model 1  Full logistic regression, outcome = any YAC (YAC > 0)       [lead]
#   Model 2  Lasso logistic regression on the same outcome (selection)
#   Model 3  Full logistic regression, outcome = chunk YAC (YAC >= 10)
#
# Input:  data/yac_train.csv, data/yac_test.csv (team 80/20 split, seed 12345)
# Output: printed tables in the console, figures/d2_logit_*.png
#
# Run from the project root (the folder that holds data/ and figures/).
# In the team repo, change data_dir to "Deliverables/data".

data_dir  <- "data"
fig_dir   <- "figures"
chunk_cut <- 10   # yards after catch that count as a "chunk" play (Model 3)

for (p in c("tidyverse", "glmnet", "pROC", "car")) {
  if (!requireNamespace(p, quietly = TRUE)) install.packages(p, repos = "https://cloud.r-project.org")
}
suppressPackageStartupMessages({
  library(tidyverse)
  library(glmnet)
  library(pROC)
  library(car)
})
dir.create(fig_dir, showWarnings = FALSE)

train_raw <- read_csv(file.path(data_dir, "yac_train.csv"), show_col_types = FALSE)
test_raw  <- read_csv(file.path(data_dir, "yac_test.csv"),  show_col_types = FALSE)
cat("raw rows  train:", nrow(train_raw), " test:", nrow(test_raw), "\n")


# 1. Data prep ---------------------------------------------------------------

# 1a. Row filters. Both are applied to train and test the same way.
#   - Catches made in the end zone (air yards >= yards to goal) have zero YAC
#     by definition, so they say nothing about what creates YAC.
#   - pass_location_type "UNKNOWN" is a missing value in disguise (3 train rows).
filter_rows <- function(d, label) {
  n0 <- nrow(d)
  end_zone <- d$pass_length >= d$yds_to_goal
  unknown  <- d$pass_location_type == "UNKNOWN"
  cat(sprintf("%s: dropped %d end-zone catches and %d unknown pass locations; %d of %d rows kept\n",
              label, sum(end_zone), sum(unknown & !end_zone),
              sum(!end_zone & !unknown), n0))
  d[!end_zone & !unknown, ]
}
train <- filter_rows(train_raw, "train")
test  <- filter_rows(test_raw,  "test")

# 1b. Outcomes.
add_outcomes <- function(d) {
  d |> mutate(any_yac   = as.integer(yac > 0),
              chunk_yac = as.integer(yac >= chunk_cut))
}
train <- add_outcomes(train)
test  <- add_outcomes(test)
cat(sprintf("\nany YAC rate    train %.3f  test %.3f\n", mean(train$any_yac), mean(test$any_yac)))
cat(sprintf("chunk YAC rate  train %.3f  test %.3f\n", mean(train$chunk_yac), mean(test$chunk_yac)))

# 1c. Categorical predictors. Levels with fewer than 50 training plays are
#     merged into "Other", smallest first, until "Other" itself has 50+ plays.
#     The level list is learned on train only and then applied to test.
cat_vars <- c("offense_formation", "receiver_alignment", "route_of_targeted_receiver",
              "dropback_type", "pass_location_type", "team_coverage_type")

keep_levels <- function(x, min_n = 50) {
  tab <- sort(table(x))                 # ascending
  other_n <- 0
  drop <- character(0)
  for (lv in names(tab)) {
    if (tab[[lv]] < min_n || (other_n > 0 && other_n < min_n)) {
      drop <- c(drop, lv)
      other_n <- other_n + tab[[lv]]
    } else break
  }
  # most common level first, so it becomes the reference level
  list(keep = rev(setdiff(names(tab), drop)), merged = drop)
}

level_map <- lapply(train[cat_vars], keep_levels)
cat("\nLevels merged into 'Other':\n")
for (v in cat_vars) {
  cat(sprintf("  %-28s %s\n", v,
              if (length(level_map[[v]]$merged)) paste(level_map[[v]]$merged, collapse = ", ") else "(none)"))
}

prep_predictors <- function(d) {
  for (v in cat_vars) {
    keep <- level_map[[v]]$keep
    has_other <- length(level_map[[v]]$merged) > 0
    x <- ifelse(d[[v]] %in% keep, d[[v]], "Other")
    d[[v]] <- factor(x, levels = c(keep, if (has_other) "Other"))
  }
  d |> mutate(
    down        = factor(down),
    # overtime has only 49 training plays, so it is grouped with the 4th quarter
    quarter     = factor(if_else(quarter >= 4, "4+OT", as.character(quarter)),
                         levels = c("1", "2", "3", "4+OT")),
    play_action = as.integer(play_action)
  )
}
train <- prep_predictors(train)
test  <- prep_predictors(test)
stopifnot(!anyNA(train[cat_vars]), !anyNA(test[cat_vars]))

# 1d. Predictor set. Man/zone is left out because coverage type fully
#     determines it. Air yards (pass_length) gets a squared term because the
#     Deliverable 1 EDA showed its relationship with YAC is curved.
rhs <- "pass_length + I(pass_length^2) + yds_to_goal + yards_to_go + down +
        offense_formation + receiver_alignment + route_of_targeted_receiver +
        play_action + dropback_type + dropback_distance + pass_location_type +
        defenders_in_the_box + team_coverage_type + quarter + secs_left_qtr + score_diff"
f_any   <- as.formula(paste("any_yac ~", rhs))
f_chunk <- as.formula(paste("chunk_yac ~", rhs))


# 2. Helper functions ---------------------------------------------------------

# Test-set performance for a vector of predicted probabilities.
# The cutoff is the training base rate, since 0.5 is a poor cutoff when the
# outcome is unbalanced.
evaluate <- function(y, p, cutoff, label) {
  pred <- as.integer(p >= cutoff)
  tibble(
    model       = label,
    cutoff      = round(cutoff, 3),
    auc         = as.numeric(auc(roc(y, p, quiet = TRUE))),
    accuracy    = mean(pred == y),
    sensitivity = sum(pred == 1 & y == 1) / sum(y == 1),
    specificity = sum(pred == 0 & y == 0) / sum(y == 0),
    majority_class_accuracy = max(mean(y), 1 - mean(y))
  )
}

# Hosmer-Lemeshow goodness of fit test (10 groups by fitted probability).
# A small p-value means the fitted probabilities do not match observed rates.
hosmer_lemeshow <- function(y, p, g = 10) {
  grp  <- cut(p, breaks = unique(quantile(p, seq(0, 1, length.out = g + 1))), include.lowest = TRUE)
  obs  <- tapply(y, grp, sum)
  expd <- tapply(p, grp, sum)
  n    <- tapply(y, grp, length)
  stat <- sum((obs - expd)^2 / (expd * (1 - expd / n)))
  df   <- length(obs) - 2
  c(statistic = stat, df = df, p_value = 1 - pchisq(stat, df))
}

# Everything we report for one fitted glm.
report_glm <- function(fit, label) {
  cat("\n==================== ", label, " ====================\n")
  print(summary(fit))

  # Overall regression test: does the model beat an intercept-only model?
  lr   <- fit$null.deviance - fit$deviance
  lrdf <- fit$df.null - fit$df.residual
  cat(sprintf("Overall test: chi-square = %.1f on %d df, p-value %s\n",
              lr, lrdf, format.pval(pchisq(lr, lrdf, lower.tail = FALSE), digits = 3, eps = 1e-16)))
  cat(sprintf("AIC = %.1f   BIC = %.1f   McFadden pseudo R-squared = %.3f\n",
              AIC(fit), BIC(fit), 1 - fit$deviance / fit$null.deviance))

  # Which predictors matter as a whole (one test per variable, not per level)
  cat("\nLikelihood ratio test per predictor (Type II):\n")
  print(Anova(fit, type = 2))

  cat("\nHosmer-Lemeshow test:\n")
  print(round(hosmer_lemeshow(fit$y, fitted(fit)), 4))

  # Multicollinearity. For factors, compare GVIF^(1/(2*Df)) squared to the
  # usual VIF cutoffs. The two pass_length terms are collinear by construction.
  cat("\nGeneralized VIF:\n")
  print(round(vif(fit), 2))

  # Influence
  cd <- cooks.distance(fit)
  cat(sprintf("\nCook's distance: max = %.4f, plays above 4/n = %d, plays above 1 = %d\n",
              max(cd), sum(cd > 4 / length(cd)), sum(cd > 1)))
  invisible(fit)
}

# Odds ratios with 95% Wald confidence intervals.
odds_ratios <- function(fit) {
  est <- coef(summary(fit))
  tibble(term = rownames(est),
         odds_ratio = exp(est[, "Estimate"]),
         lower = exp(est[, "Estimate"] - 1.96 * est[, "Std. Error"]),
         upper = exp(est[, "Estimate"] + 1.96 * est[, "Std. Error"]),
         p_value = est[, "Pr(>|z|)"]) |>
    filter(term != "(Intercept)")
}

# Binned residual plot: average residual within 40 bins of fitted probability.
# Points should scatter around zero with no trend.
binned_residual_plot <- function(fit, title, file) {
  d <- tibble(p = fitted(fit), r = fit$y - fitted(fit)) |>
    mutate(bin = ntile(p, 40)) |>
    group_by(bin) |>
    summarise(p = mean(p), r_mean = mean(r), se = sd(r) / sqrt(n()), .groups = "drop")
  g <- ggplot(d, aes(p, r_mean)) +
    geom_hline(yintercept = 0, linetype = "dashed") +
    geom_line(aes(y =  2 * se), colour = "grey60") +
    geom_line(aes(y = -2 * se), colour = "grey60") +
    geom_point() +
    labs(title = title, x = "Average fitted probability in bin",
         y = "Average residual (observed minus fitted)") +
    theme_minimal()
  ggsave(file.path(fig_dir, file), g, width = 6, height = 4, dpi = 300)
  g
}


# 3. Model 1: full logistic regression, any YAC --------------------------------

m1 <- glm(f_any, family = binomial, data = train)
report_glm(m1, "Model 1: any YAC, full logistic regression")

or1 <- odds_ratios(m1)
cat("\nModel 1 odds ratios, significant at 0.05, largest effects first:\n")
or1 |> filter(p_value < 0.05) |> arrange(desc(abs(log(odds_ratio)))) |>
  mutate(across(where(is.numeric), \(x) signif(x, 3))) |> print(n = Inf)

binned_residual_plot(m1, "Model 1 (any YAC): binned residuals", "d2_logit_m1_binned_resid.png")

# Odds ratio plot for the route levels (reference level = most common route)
ref_route <- levels(train$route_of_targeted_receiver)[1]
g_or <- or1 |>
  filter(str_detect(term, "^route_of_targeted_receiver")) |>
  mutate(term = str_remove(term, "^route_of_targeted_receiver")) |>
  ggplot(aes(odds_ratio, reorder(term, odds_ratio))) +
  geom_vline(xintercept = 1, linetype = "dashed") +
  geom_errorbar(aes(xmin = lower, xmax = upper), orientation = "y", width = 0.2) +
  geom_point(size = 2) +
  scale_x_log10() +
  labs(title = "Model 1: odds of any YAC by route",
       subtitle = paste("Odds ratio vs.", ref_route, "(95% CI), other predictors held fixed"),
       x = "Odds ratio (log scale)", y = NULL) +
  theme_minimal()
ggsave(file.path(fig_dir, "d2_logit_m1_route_odds.png"), g_or, width = 6, height = 4, dpi = 300)
g_or

p1_test <- predict(m1, newdata = test, type = "response")


# 4. Model 2: lasso logistic regression, any YAC -------------------------------
# Same outcome and candidate predictors as Model 1. The lasso penalty shrinks
# weak coefficients to exactly zero, so it doubles as variable selection.
# Lambda is picked by 10-fold cross-validation on the training set only.

mm_train <- model.matrix(f_any, train)
x_train  <- mm_train[, -1]                     # drop the intercept column
x_test   <- model.matrix(f_any, test)[, -1]

set.seed(12345)
cv_lasso <- cv.glmnet(x_train, train$any_yac, family = "binomial", alpha = 1, nfolds = 10)

png(file.path(fig_dir, "d2_logit_m2_lasso_cv.png"), width = 6, height = 4, units = "in", res = 300)
plot(cv_lasso)
dev.off()

cat("\n==================== Model 2: any YAC, lasso ====================\n")
cat(sprintf("lambda.min = %.5f   lambda.1se = %.5f\n", cv_lasso$lambda.min, cv_lasso$lambda.1se))

# Selected terms at lambda.1se (the simplest model within one standard error
# of the best cross-validated deviance)
b <- as.matrix(coef(cv_lasso, s = "lambda.1se"))[-1, 1]
cat(sprintf("Terms kept at lambda.1se: %d of %d\n", sum(b != 0), length(b)))

# Roll the dummy columns back up to the original predictors
term_var <- attr(terms(f_any), "term.labels")[attr(mm_train, "assign")[-1]]
lasso_summary <- tibble(variable = term_var, kept = b != 0) |>
  group_by(variable) |>
  summarise(terms = n(), terms_kept = sum(kept), .groups = "drop") |>
  arrange(desc(terms_kept / terms))
print(lasso_summary, n = Inf)

cat("\nNon-zero lasso coefficients (log-odds scale):\n")
print(round(sort(b[b != 0]), 4))

p2_test <- as.numeric(predict(cv_lasso, newx = x_test, s = "lambda.1se", type = "response"))

# Refit a plain logistic regression on only the predictors the lasso kept, so
# we get ordinary standard errors and can compare it to Model 1 directly.
kept_vars <- lasso_summary$variable[lasso_summary$terms_kept > 0]
f_any_reduced <- reformulate(kept_vars, response = "any_yac")
m2_refit <- glm(f_any_reduced, family = binomial, data = train)
cat("\nReduced model (lasso-selected predictors) vs. full Model 1:\n")
print(anova(m2_refit, m1, test = "Chisq"))
cat(sprintf("AIC full = %.1f  reduced = %.1f     BIC full = %.1f  reduced = %.1f\n",
            AIC(m1), AIC(m2_refit), BIC(m1), BIC(m2_refit)))
p2_refit_test <- predict(m2_refit, newdata = test, type = "response")


# 5. Model 3: full logistic regression, chunk YAC ------------------------------
# Same predictors, different question: what raises the odds of a big gain
# after the catch, not just any gain?

m3 <- glm(f_chunk, family = binomial, data = train)
report_glm(m3, sprintf("Model 3: chunk YAC (>= %d yards), full logistic regression", chunk_cut))

or3 <- odds_ratios(m3)
cat("\nModel 3 odds ratios, significant at 0.05, largest effects first:\n")
or3 |> filter(p_value < 0.05) |> arrange(desc(abs(log(odds_ratio)))) |>
  mutate(across(where(is.numeric), \(x) signif(x, 3))) |> print(n = Inf)

binned_residual_plot(m3, "Model 3 (chunk YAC): binned residuals", "d2_logit_m3_binned_resid.png")

p3_test <- predict(m3, newdata = test, type = "response")


# 6. Comparison on the test set -------------------------------------------------

cat("\n==================== Test-set comparison ====================\n")
results <- bind_rows(
  evaluate(test$any_yac,   p1_test,       mean(train$any_yac),   "M1 any YAC: full logistic"),
  evaluate(test$any_yac,   p2_test,       mean(train$any_yac),   "M2 any YAC: lasso"),
  evaluate(test$any_yac,   p2_refit_test, mean(train$any_yac),   "M2 any YAC: lasso-selected refit"),
  evaluate(test$chunk_yac, p3_test,       mean(train$chunk_yac), "M3 chunk YAC: full logistic")
)
results |> mutate(across(where(is.numeric), \(x) round(x, 3))) |> print(width = Inf)

# ROC curves on the test set
roc_df <- bind_rows(
  with(roc(test$any_yac,   p1_test, quiet = TRUE), tibble(model = "M1 any YAC (full)",  fpr = 1 - specificities, tpr = sensitivities)),
  with(roc(test$any_yac,   p2_test, quiet = TRUE), tibble(model = "M2 any YAC (lasso)", fpr = 1 - specificities, tpr = sensitivities)),
  with(roc(test$chunk_yac, p3_test, quiet = TRUE), tibble(model = "M3 chunk YAC (full)", fpr = 1 - specificities, tpr = sensitivities))
) |> arrange(model, tpr, fpr)
g_roc <- ggplot(roc_df, aes(fpr, tpr, colour = model)) +
  geom_abline(linetype = "dashed", colour = "grey50") +
  geom_line(linewidth = 0.8) +
  coord_equal() +
  labs(title = "Test-set ROC curves", x = "False positive rate", y = "True positive rate", colour = NULL) +
  theme_minimal() +
  theme(legend.position = "bottom")
ggsave(file.path(fig_dir, "d2_logit_roc.png"), g_roc, width = 6, height = 5, dpi = 300)
g_roc

# Do the same predictors drive both outcomes? Side-by-side odds ratios.
cat("\nOdds ratios side by side (any YAC vs. chunk YAC), terms significant in either model:\n")
full_join(or1 |> select(term, or_any = odds_ratio, p_any = p_value),
          or3 |> select(term, or_chunk = odds_ratio, p_chunk = p_value), by = "term") |>
  filter(p_any < 0.05 | p_chunk < 0.05) |>
  mutate(across(where(is.numeric), \(x) signif(x, 3))) |>
  print(n = Inf)
