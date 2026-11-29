# tp7B - Validación cruzada (ejercicio 7)

Dataset: `data/arbolado-mendoza-dataset-train.csv` (25.530 árboles), k = 10 folds.
Código: `code/eda-clasif-cv/07-cv.R`, con las métricas de `functions.R`.

## 7a) `create_folds()`

> 7a) Crear una función de nombre `create_folds()` que reciba como parámetro un dataframe y la cantidad de folds y devuelva una lista de R con la siguiente estructura: `list(Fold1=c(...), Fold2=c(...), ..., Fold10=c(...))`, donde `Fold1` contenga los índices del dataframe que fueron seleccionados para el primer fold, `Fold2` para el segundo, y así con los demás.

```r
create_folds <- function(df, k) {
  ids <- sample(rep(seq_len(k), length.out = nrow(df)))
  folds <- split(seq_len(nrow(df)), ids)
  names(folds) <- paste0("Fold", seq_len(k))
  folds
}
```

## 7b) `cross_validation()`

> 7b) Crear una función de nombre `cross_validation()` que reciba como parámetro un dataframe y un número de folds y entrene un modelo de árbol de decisión (utilizar el paquete `rpart`) para cada uno de los posibles conjuntos de entrenamiento y calcule las métricas Accuracy, Precision, Sensitivity, Specificity para cada uno de los posibles conjuntos de tests. Devolver media y desviación estándar.

```r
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
```

## Resultados (media y desviación estándar sobre 10 folds)

| Métrica | Media | Desv. estándar |
|---------|------:|---------------:|
| Accuracy | 0,8872 | 0,0076 |
| Precision | NaN | NA |
| Sensitivity | 0,0000 | 0,0000 |
| Specificity | 1,0000 | 0,0000 |

Precision resulta `NaN` porque el modelo predice siempre la clase mayoritaria (0):
entonces `TP + FP = 0` y `TP / (TP + FP) = 0 / 0`.
