library(rpart)
source("functions.R")

# 7a
create_folds <- function(df, k) {
  ids <- sample(rep(seq_len(k), length.out = nrow(df)))
  folds <- split(seq_len(nrow(df)), ids)
  names(folds) <- paste0("Fold", seq_len(k))
  folds
}

# 7b
cross_validation <- function(df, k) {
  folds <- create_folds(df, k)
  results <- NULL

  for (i in seq_len(k)) {
    test_idx <- folds[[i]]
    train <- df[-test_idx, ]
    test <- df[test_idx, ]

    model <- rpart(inclinacion_peligrosa ~ altura + circ_tronco_cm + lat + long + seccion + especie,
                   data = train)
    pred <- as.integer(as.character(predict(model, test, type = "class")))
    actual <- as.integer(as.character(test$inclinacion_peligrosa))

    tp <- sum(pred == 1 & actual == 1)
    tn <- sum(pred == 0 & actual == 0)
    fp <- sum(pred == 1 & actual == 0)
    fn <- sum(pred == 0 & actual == 1)

    results <- rbind(results, c(accuracy = accuracy(tp, tn, fp, fn),
                                precision = precision(tp, fp),
                                sensitivity = sensitivity(tp, fn),
                                specificity = specificity(tn, fp)))
  }

  rbind(mean = colMeans(results), sd = apply(results, 2, sd))
}

df <- read.csv(file.path("..", "..", "data", "arbolado-mendoza-dataset-train.csv"),
               stringsAsFactors = FALSE)

df$altura <- as.factor(df$altura)
df$especie <- as.factor(df$especie)
df$inclinacion_peligrosa <- as.factor(df$inclinacion_peligrosa)

set.seed(420)
print(round(cross_validation(df, 10), 4))
