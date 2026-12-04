# TP7B — Parte III: Árbol de decisión ID3 (AIMA)

## Resultados sobre `tennis.csv`

Ganancias de información:

| Atributo   | Ganancia |
|------------|---------:|
| **outlook**| **0,2467** |
| humidity   | 0,1518 |
| windy      | 0,0481 |
| temp       | 0,0292 |

Árbol aprendido:

```
[outlook]
  = overcast:
    -> yes
  = rainy:
    [windy]
      = false:
        -> yes
      = true:
        -> no
  = sunny:
    [humidity]
      = high:
        -> no
      = normal:
        -> yes
```

Accuracy: $14/14 = 1{,}0000$.

## 2) Estrategias para datos de tipo real

Los árboles de decisión ID3 solo manejan atributos discretos. Para datos reales
hay que extender el algoritmo en dos casos (§18.3.6):

### Atributos de entrada continuos o enteros

Un atributo como `Height` o `Weight` tiene infinitos valores posibles, así que no
se genera una rama por valor. En su lugar se busca el **punto de corte** que da
la mayor ganancia de información (por ejemplo, probar `Weight > 160`). Para
encontrarlo se ordenan los valores del atributo y se consideran únicamente los
cortes que quedan entre dos ejemplos consecutivos de **distinta clase**; a cada
lado del corte se llevan totales acumulados de ejemplos positivos y negativos.
Partir es la parte más costosa del aprendizaje de árboles en aplicaciones reales.

### Atributos de salida continuos

Si se predice un valor numérico (por ejemplo, el precio de un departamento) se
usa un **árbol de regresión** en lugar de uno de clasificación: cada hoja tiene
una **función lineal** de un subconjunto de atributos numéricos, no una sola
clase. El algoritmo debe decidir cuándo dejar de partir y empezar a aplicar
regresión lineal (§18.6).

La regresión lineal (§18.6) parte del caso **univariado**: una función
$h(x) = w_1 x + w_0$, con coeficientes reales $w_0, w_1$ que se aprenden
minimizando el error cuadrático sobre los $N$ ejemplos de entrenamiento:

$$
\text{Loss}(h) = \sum_j \bigl(y_j - (w_1 x_j + w_0)\bigr)^2.
$$

En el caso **multivariado**, cada ejemplo $x_j$ es un vector de $n$ atributos y
la hipótesis es

$$
h(x_j) = w_0 + w_1 x_{j,1} + \cdots + w_n x_{j,n} = w_0 + \sum_i w_i x_{j,i}.
$$
