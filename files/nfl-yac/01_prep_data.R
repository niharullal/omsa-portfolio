# 01_prep_data.R
# Builds the YAC analysis dataset used by every slide in Deliverable 1.
# Input:  supplementary_data.csv (NFL Big Data Bowl 2026, Kaggle)
# Output: data/yac_analysis.csv, data/cleaning_funnel.csv


suppressPackageStartupMessages(library(tidyverse))

raw <- read_csv("supplementary_data.csv", show_col_types = FALSE)

# Outcome -------------------------------------------------------------------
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
                    as.numeric(substr(game_clock, 4, 5)),
    depth = cut(pass_length, c(-Inf, 0, 9, 19, Inf),
                labels = c("Behind/at LOS", "Short (1-9)",
                           "Intermediate (10-19)", "Deep (20+)")),
    touchdown = str_detect(play_description, "TOUCHDOWN")
  )

# Population ----------------------------------------------------------------
predictors <- c(
  "down", "yards_to_go", "yds_to_goal",                          # field situation
  "offense_formation", "receiver_alignment",
  "route_of_targeted_receiver", "play_action",                   # offensive setup
  "pass_location_type", "dropback_type", "dropback_distance",    # passing
  "defenders_in_the_box", "team_coverage_man_zone",
  "team_coverage_type",                                          # defensive setup
  "quarter", "secs_left_qtr", "score_diff",                      # game situation
  "pass_length"                                                  # air yards control
)

completions <- plays |> filter(pass_result == "C", play_nullified_by_penalty == "N")
short_int   <- completions |> filter(pass_length < 20)
analysis    <- short_int |> drop_na(all_of(predictors))

funnel <- tibble(
  step = c("All plays in supplementary file", "Completed passes",
           "Air yards under 20 (short + intermediate)", "Complete cases on 17 predictors"),
  rows = c(nrow(plays), nrow(completions), nrow(short_int), nrow(analysis))
)
print(funnel)
cat("Predictors:", length(predictors), "\n")

dir.create("data", showWarnings = FALSE)
write_csv(analysis, "data/yac_analysis.csv")
write_csv(funnel, "data/cleaning_funnel.csv")
