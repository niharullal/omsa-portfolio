import os, sys, html
from pygments.formatters import HtmlFormatter as _HF
OUT = sys.argv[1]
HL_PLACEHOLDER = _HF(style="friendly").get_style_defs(".hl")


CSS = HL_PLACEHOLDER + """
:root{--bg:#fbfaf7;--card:#ffffff;--ink:#1d2330;--muted:#5d6675;--line:#e3e0d8;--accent:#0b5c6b;--tag:#eaf3f4;--gold:#9a7b2f}
@media (prefers-color-scheme:dark){:root{--bg:#12161d;--card:#1a202a;--ink:#e8eaee;--muted:#a2abb9;--line:#2c3441;--accent:#6fc3d1;--tag:#1f3237;--gold:#d2b46a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Georgia,'Iowan Old Style',serif}
.wrap{max-width:860px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);padding:18px 0;font-family:system-ui,sans-serif;font-size:15px}
header.site .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
header.site a{color:var(--ink);text-decoration:none;font-weight:600}
header.site nav a{font-weight:400;color:var(--muted);margin-left:18px}
main.wrap{padding-top:44px}
h1{font-size:2.1rem;line-height:1.2;margin:0 0 10px}
h2{font-size:1.35rem;margin:44px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:1.1rem;margin:0 0 6px}
p{margin:0 0 14px}
a{color:var(--accent)}
.lede{font-size:1.15rem;color:var(--muted);max-width:44em}
.kicker{font:600 12px/1.3 system-ui,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:var(--gold);margin:0 0 8px}
.meta{font:14px/1.5 system-ui,sans-serif;color:var(--muted);margin:0 0 10px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0;padding:0;list-style:none}
.tags li{font:12.5px/1 system-ui,sans-serif;background:var(--tag);color:var(--accent);padding:6px 9px;border-radius:999px}
.cards{display:grid;gap:16px;margin:18px 0}
.cards.two{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:20px 22px}
.card.feature{border-left:4px solid var(--accent)}
.card a.title{color:var(--ink);text-decoration:none}
.card a.title:hover{color:var(--accent)}
.more{font:600 14px/1 system-ui,sans-serif;display:inline-block;margin-top:12px}
.tablewrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font:15px/1.45 system-ui,sans-serif;margin:12px 0 18px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:13px}
ol.pipe{list-style:none;padding:0;margin:14px 0;counter-reset:s}
ol.pipe li{counter-increment:s;position:relative;padding:0 0 14px 44px}
ol.pipe li:before{content:counter(s);position:absolute;left:0;top:1px;width:28px;height:28px;border-radius:50%;background:var(--accent);color:var(--bg);font:600 14px/28px system-ui,sans-serif;text-align:center}
ol.pipe b{font-family:system-ui,sans-serif;font-size:15px}
figure{margin:22px 0}
figure img{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#fff}
figcaption{font:13.5px/1.45 system-ui,sans-serif;color:var(--muted);margin-top:6px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0}
.stat{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.stat b{display:block;font:700 1.5rem/1.2 system-ui,sans-serif;color:var(--accent)}
.stat span{font:13px/1.35 system-ui,sans-serif;color:var(--muted)}
ul.files{list-style:none;padding:0;margin:12px 0;font-family:system-ui,sans-serif;font-size:15px}
ul.files li{padding:10px 0;border-bottom:1px solid var(--line)}
ul.files a{font-weight:600}
ul.files span{display:block;color:var(--muted);font-size:13.5px}
.codeblock{margin:16px 0 22px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#f7f8fa}
.codecap{font:600 13px/1.4 system-ui,sans-serif;padding:8px 14px;background:#eceff3;color:#39424e;border-bottom:1px solid #dde1e7}
.hl{background:#f7f8fa;color:#1d2330}
.hl pre{margin:0;padding:14px;overflow-x:auto;font:13.5px/1.55 Consolas,'SF Mono',Menlo,monospace}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 4px}
.btns a{font:600 14px/1 system-ui,sans-serif;text-decoration:none;background:var(--accent);color:var(--bg);padding:10px 14px;border-radius:8px}
footer{border-top:1px solid var(--line);margin-top:60px;padding:22px 0 40px;font:14px/1.5 system-ui,sans-serif;color:var(--muted)}
"""

def page(title, body, depth=0):
    r = "../" * depth
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{r}style.css"></head>
<body>
<header class="site"><div class="wrap"><a href="{r}index.html">Nihar Ullal</a>
<nav><a href="{r}index.html#data-engineering">Data engineering</a><a href="{r}index.html#modeling">Modeling</a><a href="{r}index.html#coursework">Coursework</a></nav></div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">Georgia Tech Online MS in Analytics project portfolio. Group projects are described at the team level; raw course data and graded assignment solutions are not published here.</div></footer>
</body></html>"""

def tags(*t): return '<ul class="tags">' + "".join(f"<li>{x}</li>" for x in t) + "</ul>"
def stats(*s): return '<div class="stats">' + "".join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in s) + "</div>"
def pipe(*s): return '<ol class="pipe">' + "".join(f"<li><b>{a}</b><br>{b}</li>" for a, b in s) + "</ol>"
def fig(src, cap): return f'<figure><a href="../assets/{src}"><img src="../assets/{src}" alt="{html.escape(cap)}"></a><figcaption>{cap} Click to open full size.</figcaption></figure>'
def files(slug, *items):
    out = '<h2>Project files</h2><ul class="files">'
    for f, label, note in items:
        view = ""
        if f.endswith(".R"):
            view = f' &middot; <a href="../code/{slug}/{f[:-2]}.html">read in browser</a>'
            label = label + " (download)"
        if f.endswith(".ipynb"):
            view = f' &middot; <a href="../code/{slug}/{f[:-6]}.html">read in browser</a>'
            label = label + " (download)"
        out += f'<li><a href="../files/{slug}/{f}">{label}</a>{view}<span>{note}</span></li>'
    return out + "</ul>"

from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter
_fmt = HtmlFormatter(style="friendly", nowrap=False, cssclass="hl")
def code(lang, src, cap=""):
    body = highlight(src.strip("\n"), get_lexer_by_name(lang), _fmt)
    c = f'<div class="codecap">{cap}</div>' if cap else ""
    return f'<div class="codeblock">{c}{body}</div>'
def btns(*items): return '<p class="btns">' + "".join(f'<a href="{u}">{t}</a>' for t, u in items) + "</p>"

FOOD_R = r'''
df <- train_data
df <- df %>% filter(!is.na(ORDER_TOTAL_QUANTITY))
df <- df %>% filter(ORDER_TOTAL_QUANTITY < quantile(ORDER_TOTAL_QUANTITY, 0.99))
# Create a new variable for average price per unit
df$AVG_PRICE_PER_UNIT <- df$ORDER_TOTAL_AMOUNT / df$ORDER_TOTAL_QUANTITY
df <- df %>% filter(AVG_PRICE_PER_UNIT > 0 & ORDER_TOTAL_QUANTITY > 0)

# Create log-transformed columns
df$log_quantity <- log(df$ORDER_TOTAL_QUANTITY + 1)
df$log_avg_price <- log(df$AVG_PRICE_PER_UNIT + 1)

price_elasticity_model_3 <- lm(log_quantity ~ log_avg_price + USER_INCOME_CLASS,
                               data = df)
summary(price_elasticity_model_3)
'''

YAC_OUTCOME = r'''
# The file has no YAC column, so we build it as yards gained minus air yards.
# pre_penalty_yards_gained is used because yards_gained folds in penalty
# yardage (180 completions differ), which creates fake negative YAC.
# Incompletions and interceptions record 0 yards gained, so YAC only exists
# for completions.
plays <- raw |>
  mutate(
    yac = pre_penalty_yards_gained - pass_length,
    # Field position as yards from the end zone the offense is attacking.
    # yardline_side is NA only at midfield (yardline_number == 50).
    yds_to_goal = if_else(yardline_side == possession_team,
                          100 - yardline_number, yardline_number,
                          missing = 50),
    score_diff = if_else(possession_team == home_team_abbr,
                         pre_snap_home_score - pre_snap_visitor_score,
                         pre_snap_visitor_score - pre_snap_home_score),
    secs_left_qtr = as.numeric(substr(game_clock, 1, 2)) * 60 +
                    as.numeric(substr(game_clock, 4, 5))
  )

completions <- plays |> filter(pass_result == "C", play_nullified_by_penalty == "N")
short_int   <- completions |> filter(pass_length < 20)
analysis    <- short_int |> drop_na(all_of(predictors))
'''

YAC_LEVELS = r'''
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
'''

YAC_EVAL = r'''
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
'''

P = {}

P["food-spending"] = ("Exploring Trends in Food Spending", f"""
<p class="kicker">Data engineering &middot; CSE 6242 Data and Visual Analytics &middot; Fall 2024</p>
<h1>Exploring Trends in Food Spending</h1>
<p class="lede">An interactive dashboard on US grocery prices from 2019 to 2023, built from 5.8 million rows of consumer e-receipt data and fed by three separate models.</p>
<p class="meta">Team of five. I worked across data preparation, analysis, the dashboard and the final report.</p>
{tags("Snowflake", "Python (pandas, statsmodels, pmdarima)", "R (dplyr, caret)", "Tableau", "ARIMA", "Regression")}
{btns(("View the live dashboard", "https://public.tableau.com/views/CSE6242-Final/TrendsinFoodSpending"), ("Read the Python notebook", "../code/food-spending/share_of_wallet_and_arima_analysis.html"), ("Read the R notebook", "../code/food-spending/price_elasticity_analysis.html"), ("Final report (PDF)", "../files/food-spending/final-report.pdf"))}
{stats(("5.8M", "raw transaction rows before preprocessing"), ("4", "food categories kept: chicken, eggs, coffee pods, frozen desserts"), ("3", "models feeding one dashboard"), ("12", "usability test respondents"))}
<h2>The problem</h2>
<p>Grocery prices rose 11.4% in 2022, the fastest in decades. Public price data is aggregated nationally, so it hides regional differences and says little about how shoppers respond. We wanted a tool that let someone pick a food item, a year and an income level and see price, forecast, price sensitivity and where the money is spent.</p>
<h2>Data pipeline</h2>
{pipe(
("Source and scope", "Consumer e-receipt panel data from a commercial provider, explored and preprocessed in Snowflake, R and Python. The raw extract held 5.8M item-level rows with merchant, product description, price, quantity, order totals, zip code and shopper demographics."),
("A dataset pivot", "We started on a food delivery dataset and planned to track items like eggs and french toast. Keyword matching on free-text descriptions did not isolate foods cleanly: a search for &quot;egg&quot; returned cobb salads and breakfast platters. We switched to grocery receipts, where product categories are structured."),
("Filter and standardise", "Narrowed to four categories, restricted poultry to chicken only, cast IDs to strings and dates to datetimes with an explicit type map, and dropped the partial 2024 year from the historical views."),
("Enrich", "Joined US Postal Service zip code detail on zip to add state, which the map and the regional comparisons depend on."),
("Aggregate for serving", "Built separate output tables per analysis (monthly average price, share of wallet by merchant category, model predictions) and aggregated by state, year and item before loading, so Tableau reads small extracts and stays responsive."),
("Serve", "Tableau dashboard connected to the CSV extracts and <a href=\"https://public.tableau.com/views/CSE6242-Final/TrendsinFoodSpending\">published to Tableau Public</a>.")
)}
<p>The dashboard has four linked views, shown enlarged in the sections below. <a href="https://public.tableau.com/views/CSE6242-Final/TrendsinFoodSpending">Open the live dashboard on Tableau Public</a> to use the filters yourself. <a href="../assets/food_dashboard.png">See the whole dashboard in one image.</a></p>
{fig("food_panel_map.png", "Food item and year filters with the state-level average price map, here for eggs in 2021.")}
<h2>Analysis</h2>
<h3>Share of wallet</h3>
<p>Spend split across supercenters, warehouse clubs and supermarkets stays within roughly 30 to 35% each, but a few merchants dominate overall: Walmart 24%, Sam's Club 19%, HEB 14% and Costco 13%.</p>
{fig("food_panel_wallet.png", "Share of wallet by merchant category, relative to a chosen primary merchant.")}
<h3>Price elasticity</h3>
<p>This took several attempts, and the failures were data problems more than modelling problems. Item quantity was almost always 1, so a first log-log model explained very little (R-squared 0.05). Modelling order total with a Box-Cox transform did worse (0.02), and a decision tree had a mean absolute error of 69 against a median order of 123. Deriving average price per unit (order amount divided by order quantity) gave a usable signal: the final log-log model reached R-squared 0.34 with an elasticity of -0.88, and lower income groups were more price sensitive.</p>
{code("r", FOOD_R, "Final elasticity model (R): trim the top 1% of order sizes, derive average unit price, then a log-log fit with income class")}
{fig("food_panel_elasticity.png", "Log quantity against log average price with the fitted elasticity line, filtered by income level.")}
<h3>Price forecasting</h3>
<p>Monthly average prices per category, modelled with ARIMA. We trained through the end of 2023 and compared forecasts against actual 2024 prices, with orders chosen per category by AIC using pmdarima.</p>
{fig("food_panel_forecast.png", "Monthly average egg price with flagged month-over-month changes and the ARIMA forecast for 2024 to 2025.")}
<h2>Evaluation</h2>
<p>Twelve people completed a usability survey with task questions and ease-of-use ratings. Their feedback led to centralised filters, a more neutral colour scheme and dynamic legend scaling on the map.</p>
<h2>Limits</h2>
<p>The receipt panel is not a random sample of US shoppers, and the elasticity model leaves most variation unexplained. The source data is licensed and is not published here.</p>
{files("food-spending",
("final-report.pdf", "Final report (PDF)", "Full write-up: literature survey, methods, experiments and evaluation."),
("poster.pdf", "Project poster (PDF)", "One-page summary presented at the end of the course."),
("share_of_wallet_and_arima_analysis.ipynb", "Share of wallet and ARIMA notebook (Python)", "Data typing, zip code join, share-of-wallet aggregation and per-category forecasting. Outputs showing raw data rows are removed."),
("price_elasticity_analysis.ipynb", "Price elasticity notebook (R)", "The four elasticity model attempts with their summaries. Outputs showing raw data rows are removed."))}
""")

P["nfl-yac"] = ("Moving the Chains: NFL Yards After Catch", f"""
<p class="kicker">Data engineering &middot; ISyE 6414 Regression Analysis &middot; Fall 2026, in progress</p>
<h1>Moving the Chains: What Creates Yards After the Catch?</h1>
<p class="lede">A scripted R pipeline that turns NFL play-by-play data into a modelling table, and a set of regression models asking which pre-pass factors go with yards after catch on short and intermediate throws.</p>
<p class="meta">Team of four. My modelling workstream is logistic regression; the prep pipeline below feeds every model the team fits.</p>
{tags("R", "tidyverse", "glmnet (lasso)", "Logistic regression", "Reproducible pipeline")}
{btns(("Read the data prep script", "../code/nfl-yac/01_prep_data.html"), ("Read the logistic models script", "../code/nfl-yac/05_logistic_models.html"), ("Proposal and EDA (PDF)", "../files/nfl-yac/proposal-and-eda.pdf"))}
{stats(("18,009", "plays in the source file, 349 games"), ("11,547", "completions in the analysis table"), ("17", "pre-pass predictors"), ("0.71", "test AUC, any-YAC model"))}
<h2>The question</h2>
<p>Framed for an offensive coordinator whose quarterback is accurate on short throws but weak on deep ones: which formations, routes, coverages and game situations are associated with more yards after the catch? The data is the supplementary play-by-play file from the NFL Big Data Bowl 2026 on Kaggle.</p>
<h2>Data pipeline</h2>
<p class="meta">Code excerpts on this page are trimmed for reading. The linked scripts hold the full code.</p>
<p>The project runs as numbered R scripts. One prep script writes the analysis table and a row-count log; every figure and model reads from those outputs, so the whole analysis rebuilds from the raw file.</p>
{pipe(
("Derive the outcome", "The file has no YAC column. It is built as pre-penalty yards gained minus air yards. Using pre-penalty yards matters: the plain yards-gained field folds in penalty yardage on 180 completions and would create false negative YAC."),
("Engineer features", "Yards to the goal line from yardline side and number (handling the midfield null), score differential from the possession team's point of view, seconds left in the quarter parsed from the game clock, and pass depth bands."),
("Define the population", "Completed passes, not nullified by penalty, with under 20 air yards, and complete on all 17 predictors."),
("Log the funnel", "Each filter step writes its row count to a small table, which is charted directly so the cleaning is auditable."),
("Split and prepare for modelling", "80/20 train and test files with a fixed seed. Rare category levels (under 50 training plays) are merged into Other, with merges decided on the training set only and then applied to test to avoid leakage. End-zone catches are dropped for the logistic models because their YAC is zero by definition.")
)}
{code("r", YAC_OUTCOME, "01_prep_data.R: deriving the outcome, engineering features and defining the population")}
{fig("yac_data_funnel.png", "Row counts at each cleaning step, generated from the funnel table the prep script writes.")}
{code("r", YAC_LEVELS, "05_logistic_models.R: merging rare category levels, learned on the training set only")}
<h2>What the data looks like</h2>
{fig("yac_eda_2_distribution.png", "Distribution of yards after catch on short and intermediate completions.")}
{fig("yac_eda_4_route.png", "Yards after catch by the targeted receiver's route.")}
<h2>Modelling so far</h2>
<p>27% of catches gain exactly zero yards after the catch, which makes YAC awkward as a continuous outcome. I model two yes/no versions instead: any YAC (at least 1 yard) and chunk YAC (10 or more). Three models: a full logistic regression on any YAC, a lasso version to see which predictors are needed, and a full model on chunk YAC.</p>
{code("r", YAC_EVAL, "05_logistic_models.R: test-set evaluation at the training base-rate cutoff")}
<div class="tablewrap"><table><tr><th>Model</th><th>Test AUC</th><th>Accuracy</th><th>Majority guess</th></tr>
<tr><td>Any YAC, full logistic</td><td>0.708</td><td>63.6%</td><td>76.1%</td></tr>
<tr><td>Any YAC, refit on lasso picks</td><td>0.707</td><td>63.5%</td><td>76.1%</td></tr>
<tr><td>Chunk YAC, full logistic</td><td>0.702</td><td>63.1%</td><td>87.3%</td></tr></table></div>
{fig("yac_d2_logit_roc.png", "Test-set ROC curves for the three logistic models.")}
<p>The models rank situations reasonably but do not call individual plays: accuracy at the base-rate cutoff is below always guessing the majority class. Much of YAC depends on things this data does not record.</p>
{fig("yac_route_odds.png", "Odds of gaining any YAC by route, relative to a hitch, with 95% confidence intervals.")}
<h2>Preliminary findings</h2>
<p>Route and air yards carry most of the signal. Holding the rest fixed, the odds of any YAC are about 3.6 times higher on posts and gos than on a hitch and 2.7 times higher on slants; outs are the only route below a hitch. Play action raises the odds by 23%. The lasso dropped five predictors completely (yards to goal, dropback distance, quarter, game clock and score differential) at almost no cost in fit. Coverage behaves differently by outcome: Cover 2 zone raises the odds of any YAC but lowers the odds of a 10+ yard gain.</p>
<h2>Status</h2>
<p>Proposal and exploratory analysis are complete; modelling is under way and results here are preliminary. The data is observational, so these are associations, not causal effects.</p>
{files("nfl-yac",
("01_prep_data.R", "Data prep script (R)", "Builds the analysis table and the cleaning funnel from the raw play-by-play file."),
("05_logistic_models.R", "Logistic models script (R)", "Row filters, outcome definitions, level merging, the three models, diagnostics and test-set evaluation."),
("proposal-and-eda.pdf", "Proposal and exploratory data analysis (PDF)", "The first project deliverable: research question, prior work, data and EDA slides with notes."))}
<p class="meta">Code shown here covers the work through the progress report. The final models and report will be added once the course has finished.</p>
""")

P["fake-news"] = ("Fake News Detection", f"""
<p class="kicker">Modeling &middot; ISYE 7406 Data Mining and Statistical Learning &middot; Spring 2025</p>
<h1>Fake News or Real News: Text Classification on 72,000 Articles</h1>
<p class="lede">A text preprocessing and feature pipeline feeding a tiered set of classifiers, ending in a stacked ensemble with 96.1% accuracy.</p>
<p class="meta">Team of four.</p>
{tags("Python", "spaCy", "scikit-learn", "TF-IDF", "VADER and TextBlob sentiment", "Stacking ensemble")}
{stats(("72,134", "articles in the WELFake dataset"), ("96.1%", "accuracy, stacked ensemble"), ("0.993", "AUC-ROC, stacked ensemble"))}
<h2>The problem</h2>
<p>Can the language of an article tell real news from fabricated news, and which inputs matter most? The WELFake dataset from Kaggle combines four public news datasets and is close to balanced: 51.4% real and 48.6% fake.</p>
<h2>Data pipeline</h2>
{pipe(
("Clean the text", "Lowercasing, then stop word, punctuation and digit removal and lemmatization with spaCy, run in batches across two processes. This step is slow on 72,000 articles (an overnight run), so the cleaned table is written out once and every later step reads from it."),
("Engineer style features", "Title and body word counts, count of fully capitalised title words, flags for exclamation and question marks in the title, title sentiment (VADER) and body sentiment (TextBlob)."),
("Vectorise", "TF-IDF representation of the cleaned text."),
("Model in tiers", "Engineered features alone, TF-IDF alone, the two combined, then a stacked ensemble, drawing on logistic regression, Naive Bayes, LDA and QDA."),
("Evaluate", "Monte Carlo cross-validation over repeated random train and test splits, reporting accuracy, precision, recall, F1 and AUC-ROC.")
)}
<h2>Findings</h2>
<p>Fake headlines use far more exclamation and question marks and skew negative in sentiment, and fake articles are shorter. Models that combine TF-IDF with the engineered style features clearly beat either input alone, and the stacked ensemble performed best at 96.1% accuracy and 0.993 AUC-ROC.</p>
{fig("fn_title_sentiment.png", "Title sentiment by label (0 = fake, 1 = real): fake headlines skew negative.")}
{fig("fn_roc_combined.png", "ROC curves across Monte Carlo splits for the models using TF-IDF plus engineered features.")}
{fig("fn_roc_stacking.png", "ROC curve for the stacked ensemble.")}
<h2>Limits</h2>
<p>The dataset is balanced and drawn from a handful of sources; real feeds are neither, so performance outside this dataset is untested.</p>
{files("fake-news",
("final-report.pdf", "Final report (PDF)", "Full write-up with methodology, results tables and appendix figures."),
("presentation.pdf", "Presentation slides (PDF)", "The slides from the recorded project presentation."),
("fake_news_detection.ipynb", "Analysis notebook (Python)", "Cleaning, feature engineering, the four model tiers and evaluation, with outputs. Uses the public WELFake dataset from Kaggle."))}
""")

P["options-simulation"] = ("Stock Options Simulation", f"""
<p class="kicker">Modeling &middot; ISYE 6644 Simulation &middot; Summer 2024</p>
<h1>Pricing European Options by Simulation</h1>
<p class="lede">A small Python library that prices European calls and puts three ways and checks each against the Black-Scholes closed form.</p>
<p class="meta">Team of three.</p>
{tags("Python", "NumPy", "SciPy", "Monte Carlo", "Binomial trees", "Black-Scholes")}
<h2>What we built</h2>
{pipe(
("Monte Carlo, normal sampling", "Draw standard normal samples, apply drift and diffusion under geometric Brownian motion to get terminal prices, average the discounted payoffs. One million replications."),
("Monte Carlo, direct lognormal", "Sample the terminal price directly from its lognormal distribution; simpler, with matching results at scale."),
("Binomial simulation", "Discretise time to expiry into 1,000 steps and value the option from the resulting price tree."),
("Benchmark and risk measures", "Compare each estimate with Black-Scholes on the same parameters, and compute the Greeks (delta, gamma, theta, vega, rho) analytically for calls and puts.")
)}
<h2>Findings</h2>
<p>With a $100 stock, $105 strike, 5% rate, 20% volatility and one year to expiry, Black-Scholes values the call at $8.02. The binomial method had the smallest percentage difference from that benchmark. The report also covers where Black-Scholes falls short, such as its constant volatility assumption, using Apple's rolling volatility as an example.</p>
{fig("opt_mc_vs_bs.png", "Monte Carlo estimate against the Black-Scholes value as replications increase.")}
{fig("opt_binomial_vs_bs.png", "Binomial estimate against the Black-Scholes value as the number of nodes increases.")}
{fig("opt_aapl_vol.png", "Apple's rolling volatility, which is far from the constant that Black-Scholes assumes.")}
{files("options-simulation",
("final-report.pdf", "Final report (PDF)", "Background, the three methods, the Greeks and results."),
("options_simulation.ipynb", "Options simulation notebook (Python)", "Monte Carlo, direct lognormal and binomial pricing with the Black-Scholes benchmark."),
("greeks.ipynb", "Greeks notebook (Python)", "Analytical delta, gamma, theta, vega and rho for calls and puts."))}
""")

P["wwf-donor-analytics"] = ("Analytics Design for Donor Funding", f"""
<p class="kicker">Analytics design &middot; ISYE 6501 Introduction to Analytics Modeling &middot; 2024</p>
<h1>Designing an Analytics Pipeline for Donor Funding</h1>
<p class="lede">A design case study: how a conservation non-profit such as the World Wildlife Fund could chain three models to raise donor funding, and what data each one needs.</p>
<p class="meta">Individual project. A written design, with no implementation or data.</p>
{tags("Clustering", "Regression", "A/B testing", "Factorial design", "Model refresh planning")}
<h2>The design</h2>
{pipe(
("Segment donors", "k-means clustering on donation frequency, recency, amount, demographics and channel engagement, giving segments such as high-value supporters, occasional contributors and event enthusiasts. Inputs: donor transaction records plus survey and donation-form responses."),
("Predict donations", "A regression model for expected donation amount, taking the segment from step one as an input alongside location, donation history and payment method. Each model's output is the next model's feature."),
("Test the messaging", "A/B tests and factorial designs per segment across channel, tone and campaign theme, measured on conversion rates, balancing trying new variants against using the ones that already work.")
)}
<h2>Data and refresh</h2>
<p>The essay specifies where each input comes from and how often to rebuild: a six-month refresh by default, since donor behaviour changes slowly, with predictor monitoring to trigger earlier refreshes during fast-moving periods.</p>
""")

index = f"""
<h1>Nihar Ullal</h1>
<p class="lede">Projects from the Online Master of Science in Analytics at Georgia Tech, 2023 to present. The first two are the ones where most of the work was getting data into shape: sourcing, cleaning, joining and serving it to models and dashboards.</p>
{btns(("LinkedIn", "https://www.linkedin.com/in/nihar-ullal-b2023b86/"), ("Resume (PDF)", "files/Nihar_Ullal_Resume.pdf"))}

<h2 id="data-engineering">Data engineering projects</h2>
<div class="cards">
<div class="card feature"><p class="kicker">CSE 6242 &middot; Fall 2024</p>
<h3><a class="title" href="projects/food-spending.html">Exploring Trends in Food Spending</a></h3>
<p>5.8M rows of grocery receipt data, prepared in Snowflake, R and Python, joined to postal geography and aggregated into extracts that feed forecasting, price elasticity and share-of-wallet views in one Tableau dashboard. <a href="https://public.tableau.com/views/CSE6242-Final/TrendsinFoodSpending">Live dashboard</a>.</p>
{tags("Snowflake", "Python", "R", "Tableau", "ARIMA")}
<a class="more" href="projects/food-spending.html">Read the project</a></div>
<div class="card feature"><p class="kicker">ISyE 6414 &middot; Fall 2026 &middot; In progress</p>
<h3><a class="title" href="projects/nfl-yac.html">Moving the Chains: NFL Yards After Catch</a></h3>
<p>A scripted, rebuildable R pipeline from 18,009 raw NFL plays to an 11,547-row modelling table with an audited cleaning funnel, leakage-safe category handling, and logistic and lasso models on top.</p>
{tags("R", "tidyverse", "glmnet", "Logistic regression")}
<a class="more" href="projects/nfl-yac.html">Read the project</a></div>
</div>

<h2 id="modeling">Modeling and analysis projects</h2>
<div class="cards two">
<div class="card"><p class="kicker">ISYE 7406 &middot; Spring 2025</p>
<h3><a class="title" href="projects/fake-news.html">Fake News Detection</a></h3>
<p>Text cleaning and feature pipeline over 72,134 articles; stacked ensemble at 96.1% accuracy. Code included.</p>
{tags("Python", "spaCy", "scikit-learn")}</div>
<div class="card"><p class="kicker">ISYE 6644 &middot; Summer 2024</p>
<h3><a class="title" href="projects/options-simulation.html">Pricing European Options by Simulation</a></h3>
<p>Monte Carlo and binomial pricing in Python, benchmarked against Black-Scholes. Code included.</p>
{tags("Python", "Monte Carlo")}</div>
<div class="card"><p class="kicker">ISYE 6501 &middot; 2024</p>
<h3><a class="title" href="projects/wwf-donor-analytics.html">Analytics Design for Donor Funding</a></h3>
<p>A design case study chaining clustering, prediction and experimentation for a non-profit.</p>
{tags("Analytics design")}</div>
</div>

<h2 id="coursework">Coursework</h2>
<div class="tablewrap"><table>
<tr><th>Term</th><th>Course</th><th>Project</th></tr>
<tr><td>Fall 2023</td><td>CSE 6040 Computing for Data Analysis</td><td></td></tr>
<tr><td>Spring 2024</td><td>MGT 8803 Business Fundamentals for Analytics</td><td></td></tr>
<tr><td>Summer 2024</td><td>ISYE 6501 Introduction to Analytics Modeling</td><td><a href="projects/wwf-donor-analytics.html">Donor funding design</a></td></tr>
<tr><td>Summer 2024</td><td>ISYE 6644 Simulation</td><td><a href="projects/options-simulation.html">Options simulation</a></td></tr>
<tr><td>Fall 2024</td><td>CSE 6242 Data and Visual Analytics</td><td><a href="projects/food-spending.html">Food spending</a></td></tr>
<tr><td>Spring 2025</td><td>ISYE 7406 Data Mining and Statistical Learning</td><td><a href="projects/fake-news.html">Fake news detection</a></td></tr>
<tr><td>Summer 2025</td><td>CSE 8803 Applied Natural Language Processing</td><td></td></tr>
<tr><td>Summer 2026</td><td>MGT 6203 Data Analytics in Business</td><td></td></tr>
<tr><td>Fall 2026</td><td>ISyE 6414 Regression Analysis</td><td><a href="projects/nfl-yac.html">NFL yards after catch</a></td></tr>
</table></div>
"""




FN_CLEAN = r'''
nlp = spacy.load('en_core_web_sm')

def process_dataframe(df):
    df = df.copy()
    df['text'] = df['text'].str.lower()
    # Lemmatize, dropping stop words, punctuation and digits, in batches over two processes
    df["clean_text"] = [
        " ".join([token.lemma_ for token in doc
                  if not token.is_stop and not token.is_punct and not token.is_digit])
        for doc in nlp.pipe(df['text'], batch_size=500, n_process=2)
    ]
    return df

# Runs overnight on 72K articles, so the result is saved once and reloaded afterwards
cleaned_df = process_dataframe(df)
'''

FN_FEATURES = r'''
analyzer = SentimentIntensityAnalyzer()

def vader_sentiment(text):        # short text: headlines
    return analyzer.polarity_scores(str(text))['compound']

def textblob_sentiment(text):     # long text: article body
    return TextBlob(str(text)).sentiment.polarity

cleaned_df["title_sentiment_vader"]   = cleaned_df["title"].apply(vader_sentiment)
cleaned_df["text_sentiment_textblob"] = cleaned_df["clean_text"].apply(textblob_sentiment)

predictors = ["title_word_count", "text_word_count", "title_all_caps_count",
              "has_exclamation", "has_question",
              "title_sentiment_vader", "text_sentiment_textblob"]
'''

FN_STACK = r'''
base_learners = [
    ('lr', LogisticRegression(max_iter=500, solver="saga")),
    ('nb', MultinomialNB()),   # suits count-like TF-IDF input better than GaussianNB
]
meta_model = LogisticRegression(max_iter=500, solver="saga")

stack_clf = StackingClassifier(estimators=base_learners,
                               final_estimator=meta_model, passthrough=True)

# Vectoriser inside the pipeline, so TF-IDF is refit on each training split (no leakage)
pipe = make_pipeline(TfidfVectorizer(max_features=5000), stack_clf)

monte_carlo_cv = ShuffleSplit(n_splits=10, test_size=0.2, random_state=42)
cv_results = cross_validate(pipe, X, y, cv=monte_carlo_cv,
                            scoring=['accuracy', 'precision', 'recall', 'f1', 'roc_auc'],
                            n_jobs=-1)
'''

P["fake-news"] = ("Fake News Detection", f'''
<p class="kicker">Modeling &middot; ISYE 7406 Data Mining and Statistical Learning &middot; Spring 2025</p>
<h1>Fake News or Real News: Text Classification on 72,000 Articles</h1>
<p class="lede">A text preprocessing and feature pipeline feeding four tiers of classifiers, ending in a stacked ensemble with 96.1% accuracy under repeated cross-validation.</p>
<p class="meta">Team of four.</p>
{tags("Python", "spaCy", "scikit-learn", "TF-IDF", "VADER and TextBlob sentiment", "Stacking ensemble")}
{btns(("Read the full notebook", "../code/fake-news/fake_news_detection.html"), ("Final report (PDF)", "../files/fake-news/final-report.pdf"), ("Slides (PDF)", "../files/fake-news/presentation.pdf"))}
{stats(("72,134", "articles in the WELFake dataset"), ("96.1%", "accuracy, stacked ensemble"), ("0.993", "AUC-ROC, stacked ensemble"), ("10", "Monte Carlo splits per model"))}
<h2>The problem</h2>
<p>Can the language of an article tell real news from fabricated news, and which inputs matter most? The WELFake dataset from Kaggle combines four public news datasets and is close to balanced: 51.4% real and 48.6% fake.</p>
<p class="meta">Code excerpts on this page are trimmed and commented for reading. The notebook holds the code as submitted.</p>
<h2>Step 1: clean the text</h2>
<p>Lowercase, lemmatize and strip stop words, punctuation and digits with spaCy. This is the slow step, so it runs once and the cleaned table is saved for everything downstream.</p>
{code("python", FN_CLEAN, "Batch text cleaning with spaCy")}
<h2>Step 2: engineer style features</h2>
<p>Seven hand-built features capture how an article is written, separately from what it says: title and body length, fully capitalised title words, exclamation and question marks in the title, and sentiment for title and body.</p>
{code("python", FN_FEATURES, "Sentiment scoring and the engineered feature set")}
{fig("fn_title_sentiment.png", "Title sentiment by label (0 = fake, 1 = real): fake headlines skew negative.")}
<h2>Step 3: model in four tiers</h2>
<p>Each tier adds information, so the comparison shows what each input is worth. Every model is scored with Monte Carlo cross-validation: 10 random 80/20 splits, averaged.</p>
<div class="tablewrap"><table>
<tr><th>Tier</th><th>Inputs</th><th>Best model</th><th>Accuracy</th><th>AUC-ROC</th></tr>
<tr><td>1</td><td>Engineered style features only</td><td>LDA</td><td>74.1%</td><td>0.78</td></tr>
<tr><td>2</td><td>TF-IDF (1,000 terms) plus style features</td><td>Logistic regression</td><td>95.5%</td><td>0.991</td></tr>
<tr><td>3</td><td>TF-IDF (1,000 terms) only</td><td>Logistic regression</td><td>94.2%</td><td>0.986</td></tr>
<tr><td>4</td><td>TF-IDF (5,000 terms), stacked ensemble</td><td>Logistic regression plus Naive Bayes, logistic meta-model</td><td>96.1%</td><td>0.993</td></tr>
</table></div>
<p>Within each tier we compared logistic regression, LDA, QDA and Naive Bayes. Logistic regression and LDA led throughout; QDA and Naive Bayes trailed by 8 to 12 points once TF-IDF features were included.</p>
{fig("fn_roc_type2.png", "Tier 2 ROC curves across the Monte Carlo splits: TF-IDF plus style features.")}
<h2>Step 4: stack the best performers</h2>
{code("python", FN_STACK, "Stacked ensemble with TF-IDF inside the cross-validation pipeline")}
{fig("fn_roc_stacking.png", "ROC curve for the stacked ensemble, averaged over the Monte Carlo splits.")}
<p>The stacked model averaged 96.1% accuracy, 96.3% precision, 95.7% recall and 0.993 AUC-ROC.</p>
<h2>What we learned</h2>
<p>Style features alone get to about 74%, so how an article is written carries real signal, but word content does most of the work. Adding style features to TF-IDF improved logistic regression from 94.2% to 95.5%, and stacking added a further half point.</p>
<h2>Limits</h2>
<p>The dataset is balanced and drawn from a handful of sources; real feeds are neither, so performance outside this dataset is untested.</p>
{files("fake-news",
("fake_news_detection.ipynb", "Analysis notebook (Python)", "All 45 cells with outputs: cleaning, EDA, feature engineering, the four model tiers and evaluation."),
("final-report.pdf", "Final report (PDF)", "Full write-up with methodology, results tables and appendix figures."),
("presentation.pdf", "Presentation slides (PDF)", "The slides from the recorded project presentation."))}
''')

OPT_MC = r'''
def monte_carlo_estimate_option_value(r, sigma, Time, k, S0, n_replications, option_type='call'):
    np.random.seed(1234)
    Z = np.random.standard_normal(n_replications)
    drift = (r - 0.5 * sigma**2) * Time
    diffusion = sigma * np.sqrt(Time) * Z
    ST = S0 * np.exp(drift + diffusion)          # terminal price under geometric Brownian motion
    if option_type == 'call':
        payoff = np.maximum(ST - k, 0)
    elif option_type == 'put':
        payoff = np.maximum(k - ST, 0)
    return np.exp(-r * Time) * np.mean(payoff)   # discounted expected payoff
'''

OPT_BIN = r'''
def binomial_option_value_european(S0, k, Time, r, sigma, n_nodes, type_='call'):
    dt = Time / n_nodes
    u = np.exp(sigma * np.sqrt(dt))              # up move
    d = np.exp(-sigma * np.sqrt(dt))             # down move
    p = (np.exp(r * dt) - d) / (u - d)           # risk-neutral probability of an up move
    payoff = 0
    for i in range(n_nodes + 1):
        node_prob = comb(n_nodes, i, exact=True) * (p**i) * ((1 - p)**(n_nodes - i))
        ST = S0 * u**i * d**(n_nodes - i)
        if type_ == 'call':
            payoff += max(ST - k, 0) * node_prob
        elif type_ == 'put':
            payoff += max(k - ST, 0) * node_prob
    return np.exp(-r * Time) * payoff
'''

OPT_BS = r'''
def black_scholes_option_price_european(r, sigma, Time, k, S0, option_type='call'):
    b = (r*Time - (sigma**2 * Time) / 2 - np.log(k / S0)) / (sigma * np.sqrt(Time))
    if option_type == 'call':
        return S0 * norm.cdf(b + sigma*np.sqrt(Time)) - k * np.exp(-r * Time) * norm.cdf(b)
    elif option_type == 'put':
        return k * np.exp(-r * Time) * norm.cdf(b) - S0 * norm.cdf(b + sigma*np.sqrt(Time))
'''

P["options-simulation"] = ("Stock Options Simulation", f'''
<p class="kicker">Modeling &middot; ISYE 6644 Simulation &middot; Summer 2024</p>
<h1>Pricing European Options by Simulation</h1>
<p class="lede">A small Python library that prices European calls and puts three ways, checks each against the Black-Scholes closed form, and computes the Greeks.</p>
<p class="meta">Team of three.</p>
{tags("Python", "NumPy", "SciPy", "Monte Carlo", "Binomial trees", "Black-Scholes")}
{btns(("Read the simulation notebook", "../code/options-simulation/options_simulation.html"), ("Read the Greeks notebook", "../code/options-simulation/greeks.html"), ("Final report (PDF)", "../files/options-simulation/final-report.pdf"))}
<h2>Results</h2>
<p>Test case: a $100 stock, $105 strike, 5% risk-free rate, 20% volatility, one year to expiry.</p>
<div class="tablewrap"><table>
<tr><th>Method</th><th>Setup</th><th>Call value</th><th>Difference from Black-Scholes</th></tr>
<tr><td>Black-Scholes (benchmark)</td><td>Closed form</td><td>$8.0214</td><td></td></tr>
<tr><td>Monte Carlo, normal sampling</td><td>1,000,000 replications</td><td>$8.0238</td><td>+$0.0024</td></tr>
<tr><td>Monte Carlo, direct lognormal</td><td>1,000,000 replications</td><td>$8.0238</td><td>+$0.0024</td></tr>
<tr><td>Binomial</td><td>1,000 steps</td><td>$8.0211</td><td>-$0.0003</td></tr>
</table></div>
<p>All three land within a quarter of a cent of the benchmark, and the binomial method is closest. The two Monte Carlo variants agree exactly because they share a random seed and are the same model sampled two ways.</p>
<p class="meta">Code excerpts on this page are trimmed and commented for reading. The notebooks hold the code as submitted.</p>
<h2>Method 1: Monte Carlo</h2>
<p>Draw standard normal samples, turn them into terminal stock prices with drift and diffusion, and average the discounted payoffs.</p>
{code("python", OPT_MC, "Monte Carlo pricing under geometric Brownian motion")}
{fig("opt_mc_vs_bs.png", "Monte Carlo estimate against the Black-Scholes value as replications increase.")}
<h2>Method 2: binomial</h2>
<p>Split the time to expiry into steps where the price moves up or down, then sum each terminal payoff weighted by its binomial probability.</p>
{code("python", OPT_BIN, "Binomial pricing over n time steps")}
{fig("opt_binomial_vs_bs.png", "Binomial estimate against the Black-Scholes value as the number of steps increases.")}
<h2>Benchmark and risk measures</h2>
{code("python", OPT_BS, "Black-Scholes closed form used as the benchmark")}
<p>The library also computes the Greeks analytically. For the test call: delta 0.5422, gamma 0.0198, theta -0.0172 per day, vega 0.3967 per volatility point and rho 0.4620 per rate point.</p>
<h2>Where Black-Scholes falls short</h2>
<p>The benchmark assumes constant volatility, which real stocks do not have. The report uses Apple as the example.</p>
{fig("opt_aapl_vol.png", "Apple's rolling volatility, which is far from the constant that Black-Scholes assumes.")}
{files("options-simulation",
("options_simulation.ipynb", "Options simulation notebook (Python)", "Monte Carlo, direct lognormal and binomial pricing with the Black-Scholes benchmark and the Greeks."),
("greeks.ipynb", "Greeks notebook (Python)", "Analytical delta, gamma, theta, vega and rho for calls and puts."),
("final-report.pdf", "Final report (PDF)", "Background, the three methods, the Greeks and results."))}
''')

open(os.path.join(OUT, "style.css"), "w", encoding="utf8").write(CSS.strip() + "\n")
open(os.path.join(OUT, "index.html"), "w", encoding="utf8").write(page("Nihar Ullal: Analytics Portfolio", index))
for slug, (title, body) in P.items():
    open(os.path.join(OUT, "projects", slug + ".html"), "w", encoding="utf8").write(page(title + " | Nihar Ullal", body, 1))
SCRIPTS = {"nfl-yac": [("01_prep_data.R", "Data prep script"), ("05_logistic_models.R", "Logistic models script")]}
for slug, items in SCRIPTS.items():
    os.makedirs(os.path.join(OUT, "code", slug), exist_ok=True)
    for fname, label in items:
        src = open(os.path.join(OUT, "files", slug, fname), encoding="utf8").read()
        body = f'<p class="kicker">Source code</p><h1>{fname}</h1><p class="meta">{label} for <a href="../../projects/{slug}.html">{P[slug][0]}</a>. {len(src.splitlines())} lines of R.</p>' + code("r", src)
        open(os.path.join(OUT, "code", slug, fname[:-2] + ".html"), "w", encoding="utf8").write(page(fname + " | Nihar Ullal", body, 2))
print("wrote", 2 + len(P), "files")
