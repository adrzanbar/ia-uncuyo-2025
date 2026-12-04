# Final Parte II model: XGBoost (caret default grid), trained on the full Part I
# train split and evaluated ONCE on the Part I validation split.
suppressMessages({
  library(caret)
  library(pROC)
})

data_dir <- file.path("..", "..", "data")
source("functions.R")

train <- prep(read.csv(file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
                       stringsAsFactors = FALSE))
val <- prep(read.csv(file.path(data_dir, "arbolado-mendoza-dataset-validation.csv"),
                     stringsAsFactors = FALSE))

train$inclinacion_peligrosa <- factor(train$inclinacion_peligrosa,
                                      levels = c(0, 1), labels = c("safe", "dangerous"))
val$inclinacion_peligrosa <- factor(val$inclinacion_peligrosa,
                                    levels = c(0, 1), labels = c("safe", "dangerous"))

# Same 10-fold CV used for model selection (caret default xgbTree grid).
ctrl <- trainControl(method = "cv", number = 10,
                     classProbs = TRUE, summaryFunction = twoClassSummary)
set.seed(2025)
model <- train(inclinacion_peligrosa ~ altura + circ_tronco_cm + lat + long + seccion + especie,
               data = train, method = "xgbTree", trControl = ctrl, metric = "ROC")

# Single untouched evaluation on the validation split.
p <- predict(model, val, type = "prob")[, "dangerous"]
auc_val <- as.numeric(auc(roc(val$inclinacion_peligrosa, p, quiet = TRUE)))

cat("=== Final XGBoost (caret default) ===\n")
cat(sprintf("Best CV params: %s\n",
            paste(names(model$bestTune), unlist(model$bestTune), sep = "=", collapse = ", ")))
cat(sprintf("CV AUC (train, 10-fold): %.4f\n", max(model$results$ROC)))
cat(sprintf("Validation AUC (single pass): %.4f\n", auc_val))