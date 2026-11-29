# tp7B - EDA (ejercicios 2 y 3)

Dataset: `data/arbolado-mendoza-dataset-train.csv` (25.530 árboles).
Código: `code/eda-clasif-cv/02-eda.R` (ejercicio 2) y `code/eda-clasif-cv/03-histograms.R` (ejercicio 3).

## 2a) ¿Cual es la distribución de las clase inclinacion_peligrosa?

La clase está desbalanceada: 22.649 árboles (88,7 %) pertenecen a la clase 0
(sin inclinación peligrosa) y 2.881 (11,3 %) a la clase 1 (con inclinación
peligrosa).

![02a-class](figures/02a-class.png)

## 2b) ¿Se puede considerar alguna sección más peligrosa que otra?

**Sí.** La sección con mayor proporción de inclinación peligrosa es **Barrio
Civico** (15,1 % sobre 3.023 árboles).

![02b-section](figures/02b-section.png)

## 2c) ¿Se puede considerar alguna especie más peligrosa que otra?

**Sí.** La especie con mayor proporción de inclinación peligrosa es **Algarrobo**
(33,3 %). Sin embargo, Algarrobo cuenta con solo 3 observaciones; tomando en
cuenta las especies con n ≥ 100, la más peligrosa es **Morera** (18,6 % sobre
10.584 árboles).

![02c-species](figures/02c-species.png)

## 3a) Generar un histograma de frecuencia para la variable `circ_tronco_cm`. Probar con diferentes números de bins.

Se usaron tres reglas para elegir el número de bins: **Sturges**, **raíz
cuadrada** y **Freedman–Diaconis**.

| Regla | Bins |
|-------|-----:|
| Sturges | 16 |
| Raíz cuadrada | 160 |
| Freedman–Diaconis | 76 |

![03a-sturges](figures/03a-sturges.png)

![03a-sqrt](figures/03a-sqrt.png)

![03a-fd](figures/03a-fd.png)

## 3b) Repetir el ejercicio (3a) separando por la clase de la variable `inclinacion_peligrosa`.

![03b-sturges](figures/03b-sturges.png)

![03b-sqrt](figures/03b-sqrt.png)

![03b-fd](figures/03b-fd.png)

## 3c) Crear una nueva variable categórica de nombre `circ_tronco_cm_cat` a partir `circ_tronco_cm`, en donde puedan asignarse solo 4 posibles valores [muy alto, alto, medio, bajo]. Utilizar la información del ejercicio (3a) para seleccionar los puntos de corte para cada categoría. Guardar el nuevo dataframe con el nombre `arbolado-mendoza-dataset-circ_tronco_cm-train.csv`.

Se generaron dos versiones: una por inspección del histograma y otra con Jenks.

### Por inspección

Cortes: **62,5 / 125 / 187,5 cm** (cuatro bandas iguales sobre el rango 0–250).

| Categoría | Rango (cm) | Frecuencia |
|-----------|------------|-----------:|
| bajo      | 0,1 – 62,5 | 6.945 |
| medio     | 62,5 – 125 | 7.972 |
| alto      | 125 – 187,5| 7.904 |
| muy alto  | 187,5 – 500| 2.709 |

![03c-inspection](figures/03c-inspection.png)

### Por Jenks

Cortes: **66 / 127 / 187 cm** (minimizan el SSE dentro de cada grupo).

| Categoría | Rango (cm) | Frecuencia |
|-----------|------------|-----------:|
| bajo      | 0,1 – 66   | 7.368 |
| medio     | 66 – 127   | 7.660 |
| alto      | 127 – 187  | 7.793 |
| muy alto  | 187 – 500  | 2.709 |

![03c-jenks](figures/03c-jenks.png)
