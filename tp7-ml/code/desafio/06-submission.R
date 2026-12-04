# Kaggle submission for Parte II: XGBoost probabilities on the competition test set.
# Requires data/arbolado-mza-dataset-test.csv (unlabeled) to be present.
suppressMessages({
  library(caret)
})

data_dir <- file.path("..", "..", "data")
source("functions.R")

train <- prep(read.csv(file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
                       stringsAsFactors = FALSE))
train$inclinacion_peligrosa <- factor(train$inclinacion_peligrosa,
                                      levels = c(0, 1), labels = c("safe", "dangerous"))

ctrl <- trainControl(method = "cv", number = 10,
                     classProbs = TRUE, summaryFunction = twoClassSummary)
set.seed(2025)
model <- train(inclinacion_peligrosa ~ altura + circ_tronco_cm + lat + long + seccion + especie,
               data = train, method = "xgbTree", trControl = ctrl, metric = "ROC")

test_raw <- read.csv(file.path(data_dir, "arbolado-mza-dataset-test.csv"),
                     stringsAsFactors = FALSE)
ids <- test_raw$id

test <- prep(test_raw)
# Align factor levels with train so prediction is well-defined.
test$altura <- factor(as.character(test$altura),  levels = levels(train$altura))
test$especie <- factor(as.character(test$especie), levels = levels(train$especie))

p <- predict(model, test, type = "prob")[, "dangerous"]

sub <- data.frame(id = ids, inclinacion_peligrosa = p)
out <- file.path(data_dir, "arbolado-mza-dataset-submission.csv")
write.csv(sub, out, row.names = FALSE, quote = FALSE)
cat(sprintf("Submission written: %s (%d rows)\n", out, nrow(sub)))
head(sub)