library(dplyr)

# 4a
add_prediction_prob <- function(df) {
  df$prediction_prob <- runif(nrow(df))
  df
}

# 4b
random_classifier <- function(df) {
  df$prediction_class <- ifelse(df$prediction_prob > 0.5, 1, 0)
  df
}

# 4c
val <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-validation.csv"),
                stringsAsFactors = FALSE)

set.seed(420)

val <- add_prediction_prob(val)
val <- random_classifier(val)

# 4d
tp <- val %>% filter(inclinacion_peligrosa == 1, prediction_class == 1) %>% nrow()
tn <- val %>% filter(inclinacion_peligrosa == 0, prediction_class == 0) %>% nrow()
fp <- val %>% filter(inclinacion_peligrosa == 0, prediction_class == 1) %>% nrow()
fn <- val %>% filter(inclinacion_peligrosa == 1, prediction_class == 0) %>% nrow()

cat("TP:", tp, " TN:", tn, " FP:", fp, " FN:", fn, "\n")

cm <- matrix(c(tp, fn, fp, tn), nrow = 2, byrow = TRUE,
             dimnames = list(c("Peligrosa real", "No peligrosa real"),
                             c("Predicho peligrosa", "Predicho no peligrosa")))
print(cm)
