args <- commandArgs(trailingOnly = TRUE)
csv_path <- if (length(args) >= 1) args[1] else "matches.csv"

if (file.exists(csv_path)) {
  df <- read.csv(csv_path, stringsAsFactors = FALSE)
  win_rates <- aggregate(
    cbind(marvel_win = ifelse(df$winner == "marvel", 1, 0),
          dc_win = ifelse(df$winner == "dc", 1, 0)),
    by = list(difficulty = df$difficulty),
    FUN = mean
  )
  print(win_rates)
} else {
  cat("No match CSV found at:", csv_path, "\n")
}