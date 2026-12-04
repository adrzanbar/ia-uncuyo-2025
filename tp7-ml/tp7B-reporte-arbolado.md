# tp7B - Reporte arbolado (Parte II)

Estrategia para predecir la peligrosidad del arbolado público de Mendoza
(superando AUC > 0,69 en la métrica del desafío de Kaggle).

## 1) Preprocesamiento / ingeniería de features

Partimos del dataset original `arbolado-mza-dataset.csv` y de la **misma división
80/20 que Part I** (`set.seed(420)`, muestra aleatoria uniforme,
`arbolado-mendoza-dataset-train.csv` / `-validation.csv`). El preprocesamiento se
aplica en memoria mediante la función `prep()`.

**Variables finales usadas por el modelo:**

| Variable | Tipo | Dominio / valores |
|----------|------|-------------------|
| `altura` | Categórica ordinal | {Muy bajo, Bajo, Medio, Alto} |
| `circ_tronco_cm` | Numérica continua | [0,1 ; 500] |
| `lat` | Numérica continua | [-32,9044 ; -32,8623] |
| `long` | Numérica continua | [-68,9019 ; -68,8174] |
| `seccion` | Categórica nominal | {1, 2, 3, 4, 5, 6, 7, 8, 11} |
| `especie` | Categórica nominal | 32 niveles (sin agrupar) |
| `inclinacion_peligrosa` | Binaria (clase) | {0 = sin inclinación, 1 = con inclinación} |

**Variables eliminadas:**

| Variable | Tipo | Motivo |
|----------|------|--------|
| `id` | Identificador | Número de fila, sin señal predictiva |
| `ultima_modificacion` | Fecha | Marca administrativa, no dato botánico |
| `diametro_tronco` | Categórica ordinal | *Binning* determinista de `circ_tronco_cm` (Chico 0,1–20; Mediano 21–60; Grande 61–500) |
| `nombre_seccion` | Categórica nominal | Redundante con `seccion` |
| `area_seccion` | Numérica continua | Redundante con `seccion` |

Los niveles de `altura` y `especie` se renombraron a nombres válidos de R (sin
espacios ni paréntesis) para compatibilidad con las interfaces de fórmula.

## 2) Selección de modelo

Se compararon **un clasificador por técnica** vista en clase mediante
**validación cruzada de 10 folds** sobre el conjunto de entrenamiento, usando
**AUC** como métrica (todos los modelos generan probabilidades por clase). Se
usaron los **hiperparámetros por defecto de caret** (que ya incluyen una
búsqueda sobre una grilla predefinida):

| Técnica | Modelo | AUC (10-fold CV) |
|---------|--------|-----------------:|
| Boosting | **XGBoost** | **0,7673** |
| Bagging | ranger | 0,7643 |
| Lineal / discriminativo | Regresión logística (glmnet) | 0,7415 |
| Basado en instancias | KNN | 0,7041 |
| Generativo / probabilístico | Naive Bayes | 0,6747 |
| Referencia | Mayoritario | 0,5000 |

Se seleccionó **XGBoost** por obtener el mejor AUC, superando holgadamente el
objetivo de 0,69. Se observa que los primeros modelos están muy próximos
(0,74–0,77) y que la regresión logística (0,742) es casi tan buena como los
modelos complejos: la mayor parte de la señal es **lineal/ordinal** (altura,
girth, sección), por lo que la complejidad aporta poco. El modelo de referencia
(árbol de Part I) obtenía AUC ≈ 0,50 (sin capacidad de ordenamiento por el
*pruning* por defecto).

## 3) Resultados sobre el conjunto de validación

El modelo final (XGBoost con la grilla por defecto de caret) se entrenó sobre el
conjunto de entrenamiento completo y se evaluó **una sola vez** sobre el conjunto
de validación (Part I, `set.seed(420)`):

| Métrica | Valor |
|---------|------:|
| AUC (validación, corrida única) | **0,7728** |
| AUC (train, 10-fold CV) | 0,7674 |

El AUC de validación (0,7728) es consistente con el AUC de validación cruzada
(0,7674) y supera holgadamente el objetivo de 0,69.

## 4) Resultados en Kaggle

Envío: **XGBoost** (probabilidades de la clase peligrosa) sobre el conjunto de
evaluación `arbolado-mza-dataset-test.csv` (13.676 árboles).

| Métrica | Valor |
|---------|------:|
| AUC público (Public Score) | 0,77035 |
| AUC privado (Private Score) | 0,79554 |

El AUC público (0,77035) resulta consistente con el AUC obtenido sobre el
conjunto de validación local (0,7728), y ambos superan holgadamente el objetivo
de 0,69.

## 5) Descripción detallada del algoritmo

**Algoritmo: XGBoost (Extreme Gradient Boosting).**

XGBoost es un algoritmo de *gradient boosting*: construye un conjunto de árboles
de decisión **de forma secuencial**, donde cada nuevo árbol se ajusta a los
**errores (residuos)** del conjunto actual. A diferencia de un único árbol (o de
*bagging* como Random Forest, que promedia árboles independientes), el boosting
reduce el **sesgo** enfocándose iterativamente en los casos difíciles —en este
dataset, los árboles peligrosos, que son minoritarios (~11 %). La predicción final
es la suma ponderada de las probabilidades de todos los árboles.

**Hiperparámetros (grilla por defecto de caret, seleccionados por CV):**

- `nrounds = 150` (número de árboles),
- `max_depth = 3` (profundidad de cada árbol),
- `eta = 0.3` (tasa de aprendizaje),
- `gamma = 0`, `min_child_weight = 1`, `subsample = 1`,
- `colsample_bytree = 0.8`, `lambda = 1`, `alpha = 0`.

**Flujo de entrenamiento:**

1. División 80/20 (Part I, `set.seed(420)`, muestra aleatoria uniforme).
2. Ingeniería de features en memoria (`prep()`): se eliminan `id`,
   `ultima_modificacion`, `diametro_tronco`, `nombre_seccion` y `area_seccion`.
3. Selección de modelo por validación cruzada de 10 folds sobre el conjunto de
   entrenamiento (AUC como métrica).
4. Entrenamiento del modelo final sobre el train completo y evaluación única
   sobre el conjunto de validación.