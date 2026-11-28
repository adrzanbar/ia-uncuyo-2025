library(dplyr)

add_prediction_prob <- function(df) {
  df$prediction_prob <- runif(nrow(df))
  df
}

random_classifier <- function(df) {
  df$prediction_class <- ifelse(df$prediction_prob > 0.5, 1, 0)
  df
}

biggerclass_classifier <- function(df) {
  majority <- df %>%
    count(inclinacion_peligrosa) %>%
    slice_max(n, n = 1, with_ties = FALSE) %>%
    pull(inclinacion_peligrosa)

  df$prediction_class <- majority
  df
}

accuracy <- function(tp, tn, fp, fn) (tp + tn) / (tp + tn + fp + fn)
precision <- function(tp, fp) tp / (tp + fp)
sensitivity <- function(tp, fn) tp / (tp + fn)
specificity <- function(tn, fp) tn / (tn + fp)
