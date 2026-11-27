# tp7B - EDA (ejercicios 2 y 3)

Dataset: `data/arbolado-mendoza-dataset-train.csv` (25.530 árboles).
Código: `code/eda-clasif-cv/02-eda.R` (ejercicio 2) y `code/eda-clasif-cv/03-hist.R` (ejercicio 3).

## 2a) ¿Cual es la distribución de las clase inclinacion_peligrosa?

La clase está desbalanceada: 22.649 árboles (88,7 %) pertenecen a la clase 0
(sin inclinación peligrosa) y 2.881 (11,3 %) a la clase 1 (con inclinación
peligrosa).

![eda-02-a](figures/eda-02-a.png)

## 2b) ¿Se puede considerar alguna sección más peligrosa que otra?

**Sí.** La sección con mayor proporción de inclinación peligrosa es **Barrio
Civico** (15,1 % sobre 3.023 árboles).

![eda-02-b](figures/eda-02-b.png)

## 2c) ¿Se puede considerar alguna especie más peligrosa que otra?

**Sí.** La especie con mayor proporción de inclinación peligrosa es **Algarrobo**
(33,3 %). Sin embargo, Algarrobo cuenta con solo 3 observaciones; tomando en
cuenta las especies con n ≥ 100, la más peligrosa es **Morera** (18,6 % sobre
10.584 árboles).

![eda-02-c](figures/eda-02-c.png)

## 3a) Histograma de `circ_tronco_cm`

Se usaron tres reglas para elegir el número de bins: **Sturges**, **raíz
cuadrada** y **Freedman–Diaconis**.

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
