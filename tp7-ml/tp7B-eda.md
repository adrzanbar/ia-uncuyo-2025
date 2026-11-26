# tp7B - EDA (ejercicios 2 y 3)

Dataset: `data/arbolado-mendoza-dataset-train.csv` (25.530 árboles).
Código: `code/eda-clasif-cv/02-eda.R`.

## 2a) Distribución de `inclinacion_peligrosa`

La clase está desbalanceada: ~89 % no peligrosa (0), ~11 % peligrosa (1).

![eda-02-a](figures/eda-02-a.png)

## 2b) ¿Alguna sección más peligrosa?

**Sí.** La sección con mayor tasa de inclinación peligrosa es **Barrio Civico**.

![eda-02-b](figures/eda-02-b.png)

## 2c) ¿Alguna especie más peligrosa?

**Sí.** La especie con mayor tasa de inclinación peligrosa es **Morera**.

![eda-02-c](figures/eda-02-c.png)

# Ejercicio 3 - Histogramas y categorización

Código: `code/eda-clasif-cv/03-hist.R`.

## 3a) Histograma de `circ_tronco_cm`

Se probaron 10, 30 y 60 bins. Con pocos bins se pierde detalle; con 60 el
histograma se fragmenta demasiado. La forma se mantiene estable: distribución
asimétrica a la derecha, con la mayor concentración entre 0 y 200 cm y una cola
larga de valores atípicos que llega hasta 500 cm.

![eda-03-a-bins10](figures/eda-03-a-bins10.png)

![eda-03-a-bins30](figures/eda-03-a-bins30.png)

![eda-03-a-bins60](figures/eda-03-a-bins60.png)

## 3b) Histograma separado por clase

Al separar por `inclinacion_peligrosa` se ve que los árboles peligrosos se
concentran en circunferencias medias/altas (~100-180 cm), mientras que los no
peligrosos tienen una distribución más amplia y con mayor peso relativo en
circunferencias chicas.

![eda-03-b-class](figures/eda-03-b-class.png)

## 3c) Variable categórica `circ_tronco_cm_cat`

Como la distribución es asimétrica, usar cortes de igual ancho dejaría
categorías muy desbalanceadas. Por eso se usaron los **cuartiles** del ejercicio
3a: 60, 110 y 158 cm, que reparten los datos en cuatro grupos de tamaño
aproximadamente igual.

| Categoría | Rango (cm) | Frecuencia |
|-----------|------------|-----------:|
| bajo      | 0,1 – 60   | 6.845 |
| medio     | 60 – 110   | 6.103 |
| alto      | 110 – 158  | 6.294 |
| muy alto  | 158 – 500  | 6.288 |

El dataframe resultante se guardó en
`data/arbolado-mendoza-dataset-circ_tronco_cm-train.csv`.

![eda-03-c-cat](figures/eda-03-c-cat.png)
