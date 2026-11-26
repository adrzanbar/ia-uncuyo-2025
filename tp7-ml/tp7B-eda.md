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

Se generaron dos versiones: una por inspección del histograma y otra con Jenks.

### Por inspección

Cortes: **62,5 / 125 / 187,5 cm** (cuatro bandas iguales sobre el rango 0–250).

| Categoría | Rango (cm) | Frecuencia |
|-----------|------------|-----------:|
| bajo      | 0,1 – 62,5 | 6.945 |
| medio     | 62,5 – 125 | 7.972 |
| alto      | 125 – 187,5| 7.904 |
| muy alto  | 187,5 – 500| 2.709 |

![eda-03-c-eye](figures/eda-03-c-eye.png)

### Por Jenks

Cortes: **66 / 127 / 187 cm** (minimizan el SSE dentro de cada grupo).

| Categoría | Rango (cm) | Frecuencia |
|-----------|------------|-----------:|
| bajo      | 0,1 – 66   | 7.368 |
| medio     | 66 – 127   | 7.660 |
| alto      | 127 – 187  | 7.793 |
| muy alto  | 187 – 500  | 2.709 |

![eda-03-c-jenks](figures/eda-03-c-jenks.png)

### Comparación

SSE inspección: 10,15 M; SSE Jenks: 10,10 M (0,4 % menos). Ambas versiones
quedan en `data/arbolado-mendoza-dataset-circ_tronco_cm-train.csv` como
`circ_tronco_cm_cat` y `circ_tronco_cm_cat_jenks`.
