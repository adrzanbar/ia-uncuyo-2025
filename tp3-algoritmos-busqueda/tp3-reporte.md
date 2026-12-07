# Evaluación del desempeño de algoritmos de búsqueda

En este experimento se utiliza el entorno **`FrozenLake`** de la librería **`gymnasium`**, configurado como un escenario **determinista** de $100 \times 100$ celdas. Cada celda tiene una probabilidad de **0.92 de ser transitable (Frozen)** y **0.08 de representar un obstáculo (Hole)**. La posición inicial y el objetivo se eligen **aleatoriamente entre las celdas de la grilla**, por lo que el entorno puede no tener solución.

Se evalúa el desempeño de distintos **algoritmos de búsqueda** en **30 escenarios aleatorios**, considerando **dos modalidades de costo por acción**:

* **Uniform Cost:** todas las acciones tienen un costo igual a 1.
* **Vertical Cost:** los movimientos horizontales tienen un costo de 1 y los movimientos verticales, un costo de 10.

Los algoritmos evaluados son:

* **Búsqueda aleatoria**
* **Breadth-First Search (BFS)**
* **Depth-First Search (DFS)**
* **Depth-Limited Search (DLS)** con límites 50, 75 y 100
* **Uniform Cost Search (UCS)**
* **A* Search**

Para cada ejecución se registran las siguientes métricas de desempeño:

* **Cantidad de estados explorados** hasta encontrar el objetivo o agotar la búsqueda.
* **Número de acciones** ejecutadas en la solución encontrada.
* **Costo total** de las acciones tomadas.
* **Tiempo de ejecución** (en segundos).

Las siguientes tablas resumen **media ± desviación estándar** de las ejecuciones que encontraron solución.

**Uniform Cost**

| Algoritmo | Estados | Acciones | Costo | Tiempo (s) | Encontrados |
| --- | --- | --- | --- | --- | --- |
| Búsqueda aleatoria | $61372 \pm 66643$ | $61370.7 \pm 66642.7$ | $61370.7 \pm 66642.7$ | $0.24 \pm 0.27$ | 30/30 |
| BFS | $4975 \pm 2590$ | $71.1 \pm 33.0$ | $71.1 \pm 33.0$ | $0.14 \pm 0.08$ | 30/30 |
| DFS | $4183 \pm 2567$ | $2139.4 \pm 1119.7$ | $2139.4 \pm 1119.7$ | $2.24 \pm 1.87$ | 30/30 |
| DLS-50 | $8236 \pm 9101$ | $47.9 \pm 4.8$ | $47.9 \pm 4.8$ | $0.05 \pm 0.06$ | 8/30 |
| DLS-75 | $24462 \pm 22365$ | $71.5 \pm 10.7$ | $71.5 \pm 10.7$ | $0.17 \pm 0.15$ | 13/30 |
| DLS-100 | $63120 \pm 50469$ | $97.0 \pm 12.4$ | $97.0 \pm 12.4$ | $0.45 \pm 0.37$ | 26/30 |
| UCS | $4978 \pm 2586$ | $71.1 \pm 33.0$ | $71.1 \pm 33.0$ | $0.33 \pm 0.19$ | 30/30 |
| A* | $537 \pm 813$ | $71.1 \pm 33.0$ | $71.1 \pm 33.0$ | $0.05 \pm 0.09$ | 30/30 |

**Vertical Cost**

| Algoritmo | Estados | Acciones | Costo | Tiempo (s) | Encontrados |
| --- | --- | --- | --- | --- | --- |
| Búsqueda aleatoria | $37318 \pm 23446$ | $37317.5 \pm 23446.1$ | $205319.9 \pm 128958.6$ | $0.17 \pm 0.11$ | 30/30 |
| BFS | $4975 \pm 2590$ | $71.1 \pm 33.0$ | $372.3 \pm 262.8$ | $0.21 \pm 0.12$ | 30/30 |
| DFS | $4183 \pm 2567$ | $2139.4 \pm 1119.7$ | $17191.0 \pm 9057.5$ | $2.74 \pm 2.25$ | 30/30 |
| DLS-50 | $8236 \pm 9101$ | $47.9 \pm 4.8$ | $145.8 \pm 59.6$ | $0.05 \pm 0.06$ | 8/30 |
| DLS-75 | $24462 \pm 22365$ | $71.5 \pm 10.7$ | $236.3 \pm 104.4$ | $0.18 \pm 0.17$ | 13/30 |
| DLS-100 | $63120 \pm 50469$ | $97.0 \pm 12.4$ | $385.3 \pm 209.6$ | $0.45 \pm 0.37$ | 26/30 |
| UCS | $4719 \pm 2802$ | $71.1 \pm 33.0$ | $372.3 \pm 262.8$ | $0.42 \pm 0.24$ | 30/30 |
| A* | $540 \pm 812$ | $71.1 \pm 33.0$ | $372.3 \pm 262.8$ | $0.06 \pm 0.12$ | 30/30 |

En **BFS**, **DFS** y los tres **DLS** las dos tablas coinciden en estados y acciones, y solo cambia el costo. **UCS**, **A\*** y la búsqueda aleatoria también difieren en estados: en UCS y A\* el orden de expansión depende del costo, y la búsqueda aleatoria no fija la semilla y recorre caminos distintos en cada ejecución.

![States Explored by Algorithm](images/boxplot_states.png)

Se omiten la **búsqueda aleatoria** y los tres **DLS**: llegan a 237 640 y 192 080 estados respectivamente y fijan la escala, dejando a BFS, DFS, UCS y A\* comprimidos contra el eje. Sin ellos el eje llega a $\sim 9 \times 10^3$, donde se ve que **A\*** explora un orden de magnitud menos (539 de media) que BFS, DFS y UCS (~4 200–5 000).

![Actions Count by Algorithm](images/boxplot_actions.png)

Se omiten la **búsqueda aleatoria** y **DFS**: llegan a 237 639 y 4 034 acciones y fijaban la escala. Sin ellos el eje llega a ~150, donde se ve que BFS, UCS y A\* son idénticos (10–148) y que DLS-50, DLS-75 y DLS-100 quedan con medianas de 49, 74 y 99, acotadas por la profundidad.

![Actions Cost by Algorithm](images/boxplot_cost.png)

Se omiten la **búsqueda aleatoria** y **DFS**: alcanzan 543 429 y 32 897 de costo máximo y fijaban la escala. Sin ellos el eje llega a ~900, donde se ve que BFS, UCS y A\* tienen la misma distribución y que DLS crece con el límite.

![Time by Algorithm](images/boxplot_time.png)

Se omite **DFS**: llega a 9.09 s y fijaba la escala. Sin él el eje llega a ~1.5 s, donde se ve que DLS-100 es el más lento (hasta 1.41 s) y A\* el más rápido (0.05 s de media).

Todos los algoritmos encuentran solución en todas sus ejecuciones salvo **DLS**, que está acotado por el límite de profundidad. Entre los que resuelven, solo **BFS**, **UCS** y **A\*** llegan al costo mínimo: coinciden exactamente en el costo de las 30 ejecuciones resueltas de cada modalidad. Para **UCS** y **A\*** es lo esperable (heurísticas admisibles), pero para **BFS** en Vertical Cost no es obvio. Se explica porque toda ruta que use el mínimo de acciones, $|\Delta\text{fila}| + |\Delta\text{columna}|$, solo puede avanzar hacia el objetivo, y entonces su costo es $10\cdot|\Delta\text{fila}| + |\Delta\text{columna}|$, que es una cota inferior para cualquier ruta. **DFS** y la **búsqueda aleatoria** sí encuentran solución, pero no la óptima: 2 139 y 37 318–61 371 acciones de media frente a 71.

En cuanto a la cantidad de **estados explorados**, **A\*** explora un orden de magnitud menos que **BFS** y **UCS** (539 frente a ~4 900). En **tiempo**, **BFS** es más rápido que **UCS** (0.14 s frente a 0.33 s en Uniform Cost, 0.21 frente a 0.42 en Vertical Cost) pese a expandir una cantidad comparable de estados: la cola de prioridad está implementada sobre un heap, pero la comprobación de pertenencia a la frontera recorre la lista completa, de modo que cada expansión cuesta $O(|\text{frontera}|)$. **A\*** es el más rápido de todos (0.05 s) porque expande ~9 veces menos nodos: el tamaño de su frontera es el mismo que el de **UCS** (~79 nodos de media en ambos), así que la ventaja viene de la cantidad de expansiones y no del tamaño de la cola.

**DLS** es el único que no resuelve la mayoría de los entornos, y su tasa de éxito depende del límite. Las que resuelve tampoco son óptimas: solo en 2 de las 26 ejecuciones resueltas con límite 100 coincide con el costo de **A\***, y en el resto lo supera, porque devuelve el primer objetivo que encuentra en orden de profundidad. Se usa una versión en grafo (`depth_limited_graph_search`) que mantiene un diccionario `estado → menor profundidad alcanzada` y no vuelve a expandir un estado si ya se llegó a él con una profundidad menor o igual. Eso cambia el espacio de $O(b^l)$ a $O(|V|)$ y acota las visitas a $O(|V| \cdot l)$ en lugar de $O(b^l)$, de modo que la búsqueda termina siempre. La versión en árbol (`depth_limited_search`, figura 3.17) no recuerda estados visitados y a esta escala no termina: el límite acota la recursión, no el tamaño del árbol, que sigue siendo $O(b^l)$. **DFS** también es no informada y explora en profundidad, pero termina porque `depth_first_graph_search` mantiene un conjunto global de estados explorados.

