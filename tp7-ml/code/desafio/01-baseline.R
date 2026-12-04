# Baseline for Parte II: the Part I rpart decision tree, scored with AUC.
# All model decisions are made on the Part I TRAIN split via 10-fold CV.
# The Part I validation set is NOT touched here.
suppressMessages({
  library(caret)
  library(pROC)
})

data_dir <- file.path("..", "..", "data")

train <- read.csv(file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
                  stringsAsFactors = FALSE)

# caret needs a factor outcome (valid R names) to do classification with
# class probabilities.
train$inclinacion_peligrosa <- factor(train$inclinacion_peligrosa,
                                      levels = c(0, 1), labels = c("safe", "dangerous"))

# Same formula as Part I exercise 7.
tree_formula <- inclinacion_peligrosa ~ altura + circ_tronco_cm + lat + long + seccion + especie

# 10-fold CV, reproducible. classProbs = TRUE so caret returns per-class
# probabilities (needed for AUC); twoClassSummary uses pROC under the hood.
ctrl <- trainControl(method = "cv", number = 10,
                     classProbs = TRUE, summaryFunction = twoClassSummary,
                     savePredictions = "final")

set.seed(2025)
model <- train(tree_formula, data = train, method = "rpart",
               trControl = ctrl,
               metric = "ROC",
               tuneGrid = data.frame(cp = 0.01))

cat("=== Part I rpart tree, 10-fold CV on Part I train ===\n")
cat(sprintf("AUC (mean over folds): %.4f\n", max(model$results$ROC)))
cat(sprintf("AUC (pooled out-of-fold): %.4f\n",
            as.numeric(auc(roc(model$pred$obs, model$pred$dangerous, quiet = TRUE)))))
cat(sprintf("Majority floor AUC: 0.5000\n"))

# Sanity check: majority predictor must give exactly 0.5.
majority_score <- rep(0, nrow(train))
cat(sprintf("Majority predictor AUC (check): %.4f\n",
            as.numeric(auc(roc(train$inclinacion_peligrosa, majority_score, quiet = TRUE)))))