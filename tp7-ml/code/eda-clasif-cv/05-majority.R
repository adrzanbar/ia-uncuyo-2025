library(dplyr)

# 5a
biggerclass_classifier <- function(df) {
  majority <- df %>%
    count(inclinacion_peligrosa) %>%
    slice_max(n, n = 1, with_ties = FALSE) %>%
    pull(inclinacion_peligrosa)

  df$prediction_class <- majority
  df
}

# 5b
val <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-validation.csv"),
                stringsAsFactors = FALSE)

val <- biggerclass_classifier(val)

tp <- val %>% filter(inclinacion_peligrosa == 1, prediction_class == 1) %>% nrow()
tn <- val %>% filter(inclinacion_peligrosa == 0, prediction_class == 0) %>% nrow()
fp <- val %>% filter(inclinacion_peligrosa == 0, prediction_class == 1) %>% nrow()
fn <- val %>% filter(inclinacion_peligrosa == 1, prediction_class == 0) %>% nrow()

cat("TP:", tp, " TN:", tn, " FP:", fp, " FN:", fn, "\n")

cm <- matrix(c(tn, fp, fn, tp), nrow = 2, byrow = TRUE,
             dimnames = list(c("Actual 0", "Actual 1"),
                             c("Predicted 0", "Predicted 1")))
print(cm)
