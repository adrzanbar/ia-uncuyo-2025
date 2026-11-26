# tp7B - EDA (ejercicios 2 y 3)

Dataset: `data/arbolado-mendoza-dataset-train.csv` (25.530 árboles).
Código: `code/eda-clasif-cv/02-eda.R` (ejercicio 2) y `code/eda-clasif-cv/03-hist.R` (ejercicio 3).

## 2a) Distribución de `inclinacion_peligrosa`

La clase está desbalanceada: ~89 % no peligrosa (0), ~11 % peligrosa (1).

![eda-02-a](figures/eda-02-a.png)

## 2b) ¿Alguna sección más peligrosa?

**Sí.** La sección con mayor tasa de inclinación peligrosa es **Barrio Civico**.

![eda-02-b](figures/eda-02-b.png)

## 2c) ¿Alguna especie más peligrosa?

**Sí.** La especie con mayor tasa de inclinación peligrosa es **Morera**.

![eda-02-c](figures/eda-02-c.png)

## 3a) Histograma de `circ_tronco_cm`

Se usaron tres reglas para elegir el número de bins: **Sturges** y **raíz
cuadrada** (vistas en clase) y **Freedman–Diaconis** (investigada).

| Regla | Bins |
|-------|-----:|
| Sturges | 16 |
| Raíz cuadrada | 160 |
| Freedman–Diaconis | 76 |

![eda-03-a-sturges](figures/eda-03-a-sturges.png)

![eda-03-a-sqrt](figures/eda-03-a-sqrt.png)

![eda-03-a-fd](figures/eda-03-a-fd.png)

## 3b) Histograma separado por clase

![eda-03-b-sturges](figures/eda-03-b-sturges.png)

![eda-03-b-sqrt](figures/eda-03-b-sqrt.png)

![eda-03-b-fd](figures/eda-03-b-fd.png)

## 3c) Variable categórica `circ_tronco_cm_cat`

Cortes por cuartiles: **60, 110 y 158 cm**.

| Categoría | Rango (cm) |
|-----------|------------|
| bajo      | 0,1 – 60   |
| medio     | 60 – 110   |
| alto      | 110 – 158  |
| muy alto  | 158 – 500  |

El dataframe resultante se guardó en
`data/arbolado-mendoza-dataset-circ_tronco_cm-train.csv`.

![eda-03-c-cat](figures/eda-03-c-cat.png)
