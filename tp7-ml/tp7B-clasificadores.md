# tp7B - Clasificadores (ejercicios 4, 5 y 6)

Conjunto de validación: `data/arbolado-mendoza-dataset-validation.csv` (6.382 árboles).
Código: `code/eda-clasif-cv/04-random.R`, `05-majority.R`, `06-metrics.R` y `functions.R`.

## 4) Clasificador aleatorio

> 4d) A partir de la columna recientemente generada, y la columna con la clase que indica inclinación peligrosa, calcular utilizando lenguaje R (dplyr):
> i) Número de árboles CON inclinación peligrosa que fueron correctamente predichos como peligrosos por el modelo/algoritmo (True Positive).
> ii) Número de árboles SIN inclinación peligrosa que fueron correctamente predichos como no peligrosos por el modelo (True Negative).
> iii) Número de árboles SIN inclinación peligrosa que fueron incorrectamente predichos como peligrosos según el modelo (False Positives).
> iv) Número de árboles CON inclinación peligrosa que fueron incorrectamente predichos como no peligrosos según el modelo (False Negatives).
> v) A partir de lo anterior, armar la matriz de confusión correspondiente, similar a la siguiente:

Matriz de confusión:

|             | Predicted 0 | Predicted 1 |
|-------------|------------:|------------:|
| **Actual 0** | 2.827 | 2.857 |
| **Actual 1** | 355 | 343 |

TP = 343, TN = 2.827, FP = 2.857, FN = 355.

Métricas:

| Métrica | Valor |
|---------|------:|
| Accuracy | 0,4967 |
| Precision | 0,1072 |
| Sensitivity | 0,4914 |
| Specificity | 0,4974 |

## 5) Clasificador por clase mayoritaria

> 5b) Repetir los ejercicios (4c) y (4d), pero aplicando la función `biggerclass_classifier`.

Matriz de confusión:

|             | Predicted 0 | Predicted 1 |
|-------------|------------:|------------:|
| **Actual 0** | 5.684 | 0 |
| **Actual 1** | 698 | 0 |

TP = 0, TN = 5.684, FP = 0, FN = 698.

Métricas:

| Métrica | Valor |
|---------|------:|
| Accuracy | 0,8906 |
| Precision | NaN |
| Sensitivity | 0,0000 |
| Specificity | 1,0000 |

Precision resulta `NaN` porque el modelo predice siempre la clase mayoritaria (0):
entonces `TP + FP = 0` y `TP / (TP + FP) = 0 / 0`.

## 6) Métricas

> 6. A partir de una matriz de confusión es posible calcular distintas métricas que permiten determinar la calidad del modelo de clasificación. Utilizar la siguiente imagen como guía crear funciones para calcular: Accuracy, Precision, Sensitivity, Specificity, y calcularlas para las matrices de confusión generadas en los ejercicios (4) y (5).

- Accuracy = (TP + TN) / (TP + TN + FP + FN)
- Precision = TP / (TP + FP)
- Sensitivity = TP / (TP + FN)
- Specificity = TN / (TN + FP)

Los valores calculados para cada clasificador están en las tablas de las secciones 4 y 5.
