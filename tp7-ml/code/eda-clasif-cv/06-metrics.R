library(dplyr)
source("functions.R")

val <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-validation.csv"),
                stringsAsFactors = FALSE)

# random classifier
set.seed(420)

r <- random_classifier(add_prediction_prob(val))

tp <- r %>% filter(inclinacion_peligrosa == 1, prediction_class == 1) %>% nrow()
tn <- r %>% filter(inclinacion_peligrosa == 0, prediction_class == 0) %>% nrow()
fp <- r %>% filter(inclinacion_peligrosa == 0, prediction_class == 1) %>% nrow()
fn <- r %>% filter(inclinacion_peligrosa == 1, prediction_class == 0) %>% nrow()

random <- c(accuracy = accuracy(tp, tn, fp, fn),
            precision = precision(tp, fp),
            sensitivity = sensitivity(tp, fn),
            specificity = specificity(tn, fp))

# majority classifier
maj <- biggerclass_classifier(val)

tp <- maj %>% filter(inclinacion_peligrosa == 1, prediction_class == 1) %>% nrow()
tn <- maj %>% filter(inclinacion_peligrosa == 0, prediction_class == 0) %>% nrow()
fp <- maj %>% filter(inclinacion_peligrosa == 0, prediction_class == 1) %>% nrow()
fn <- maj %>% filter(inclinacion_peligrosa == 1, prediction_class == 0) %>% nrow()

majority <- c(accuracy = accuracy(tp, tn, fp, fn),
              precision = precision(tp, fp),
              sensitivity = sensitivity(tp, fn),
              specificity = specificity(tn, fp))

print(round(rbind(random = random, majority = majority), 4))
