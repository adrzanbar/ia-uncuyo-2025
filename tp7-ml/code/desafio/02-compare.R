# Compare one classifier per technique seen in class
# (bagging, boosting, instance-based, linear, generative)
# by 10-fold CV AUC on the Part I train split. Validation is NOT touched.
suppressMessages({
  library(caret)
  library(pROC)
})

data_dir <- file.path("..", "..", "data")
source("functions.R")

train <- prep(read.csv(file.path(data_dir, "arbolado-mendoza-dataset-train.csv"),
                       stringsAsFactors = FALSE))
train$inclinacion_peligrosa <- factor(train$inclinacion_peligrosa,
                                      levels = c(0, 1), labels = c("safe", "dangerous"))

# KNN is scale-sensitive, so numeric features are centered+scaled inside CV.
preprocess <- c("center", "scale")

ctrl <- trainControl(method = "cv", number = 10,
                     classProbs = TRUE, summaryFunction = twoClassSummary,
                     savePredictions = "final")

set.seed(2025)

models <- list()
run <- function(name, method, pre = NULL) {
  # No tuneGrid: caret uses each model's DEFAULT hyperparameters/grid.
  # Per-model seed so each train() is reproducible and matches 03-final.R.
  set.seed(2025)
  m <- train(inclinacion_peligrosa ~ altura + circ_tronco_cm + lat + long + seccion + especie,
             data = train, method = method, trControl = ctrl, metric = "ROC",
             preProcess = pre)
  pooled <- as.numeric(auc(roc(m$pred$obs, m$pred$dangerous, quiet = TRUE)))
  cat(sprintf("%-12s AUC = %.4f  (best params: %s)\n", name, pooled,
              paste(names(m$bestTune), unlist(m$bestTune), sep = "=", collapse = ", ")))
  models[[name]] <<- m
  invisible(m)
}

run("randomForest", "ranger")
run("xgboost",      "xgbTree")
run("knn",          "knn", pre = preprocess)
run("logistic",     "glmnet")
run("naiveBayes",   "naive_bayes", pre = preprocess)

cat(sprintf("%-12s AUC = %.4f\n", "majority", 0.5))

# Annex: persist best hyperparameters and full caret grids for every model.
annex <- file.path("..", "..", "tp7B-anexo-parametros.md")
lines <- c("# tp7B - Anexo: parámetros encontrados por caret",
           "",
           "Grilla por defecto de caret evaluada con validación cruzada de 10 folds (AUC).",
           "")
for (nm in names(models)) {
  m <- models[[nm]]
  best <- paste(sprintf("`%s=%s`", names(m$bestTune), unlist(m$bestTune)), collapse = ", ")
  lines <- c(lines,
             sprintf("## %s", nm),
             "",
             sprintf("Mejores parámetros: %s", best),
             "",
             sprintf("AUC (media CV): %.4f", max(m$results$ROC)),
             "",
             "Grilla completa evaluada:",
             "",
             paste0("| ", paste(names(m$results), collapse = " | "), " |"),
             paste0("|---", paste(rep("---:", length(m$results)), collapse = "|"), "|"),
             apply(m$results, 1, function(r) {
               r <- ifelse(grepl("^-?[0-9.]+$", r) & nchar(r) > 6,
                           formatC(as.numeric(r), format = "f", digits = 4), r)
               paste0("| ", paste(r, collapse = " | "), " |")
             }),
             "")
}
writeLines(lines, annex)
cat(sprintf("\nAnexo escrito en: %s\n", annex))