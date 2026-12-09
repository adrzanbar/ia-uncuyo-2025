# GACARP — Modelo formal del CARP multi-viaje bi-objetivo

Este documento formaliza el problema que resuelve el proyecto: un *Capacitated Arc Routing Problem* (CARP) con múltiples viajes, depósito único y dos objetivos en conflicto, kilómetros recorridos y emisiones de CO₂. Corresponde a la actividad 2 del cronograma.

La formulación es **independiente de la instancia**. No fija red, demandas, flota ni valores de calibración: todo lo específico del caso de estudio —red vial, demanda por tramo, depósito, matrices— se construye en las actividades 3 a 5, y la calibración numérica del consumo en la actividad 6.

## 1. Conjuntos

| Símbolo | Descripción |
|---|---|
| $V$ | Nodos de la red: intersecciones y extremos de tramo |
| $0$ | Depósito, base de operaciones y punto de descarga; $0\notin V$ |
| $V_0$ | $V\cup\{0\}$ |
| $A\subseteq V_0\times V_0$ | Arcos dirigidos de circulación, cada uno con largo $c_{ij}>0$ |
| $R$ | Tramos requeridos o *tareas*: cuadras que deben recibir servicio exactamente una vez |
| $A(e)\subseteq A$ | Arcos dirigidos que sirven la tarea $e$ en una dirección legal |
| $A_R$ | $\bigcup_{e\in R}A(e)$, conjunto de arcos de servicio |
| $K$ | Vehículos disponibles |

El conjunto $R$ se clasifica según la cantidad de direcciones legales de servicio:

- $R_1$, tareas de mano única: $|A(e)|=1$.
- $R_2$, tareas de doble mano: $|A(e)|=2$, una por sentido.
- con $R=R_1\cup R_2$ y $R_1\cap R_2=\varnothing$.

La definición mediante $A(e)$ cubre también los tramos mixtos, donde un sentido es requerido y el opuesto solo admite circulación: es una tarea con $|A(e)|=1$ cuyo arco inverso existe en $A$ pero no en $A_R$. Por eso no hace falta un tercer conjunto: la distinción relevante para el modelo es la cantidad de arcos de servicio, no el tipo de calzada.

Un arco $a\in A_R$ sirve a una única tarea, denotada $\tau(a)$. Recíprocamente, $A(e)=\{a\in A_R:\tau(a)=e\}$.

## 2. Parámetros

**Red y circulación.**

| Símbolo | Descripción |
|---|---|
| $c_{ij}$ | Largo del arco $(i,j)\in A$ |
| $v_{ij}$ | Velocidad media de circulación en $(i,j)\in A$ |

**Tareas.**

| Símbolo | Descripción |
|---|---|
| $q_e$ | Residuo recolectado en la tarea $e$, $q_e>0$ |

El largo de una tarea no se introduce como parámetro propio: es el de sus arcos de servicio, $l_e=c_a$ para todo $a\in A(e)$, igual en ambos sentidos si $e\in R_2$. Duplicarlo como parámetro independiente obligaría a mantener dos fuentes para el mismo dato.

**Flota.**

| Símbolo | Descripción |
|---|---|
| $Q$ | Capacidad de un vehículo, en masa |

**Consumo y emisiones.**

| Símbolo | Descripción |
|---|---|
| $\varepsilon_{\mathrm{CO_2}}$ | Factor de conversión combustible → CO₂ (kg CO₂/L) |
| $f^{\text{vac}}_{r}$, $f^{\text{lleno}}_{r}$ | Consumo en vacío y a plena carga, por unidad de distancia, en el régimen $r$ (L/km) |
| $v^{*}$ | Umbral de velocidad que separa los dos regímenes |

El régimen de un arco se define como

$$
\rho(i,j)=
\begin{cases}
\text{recolección} & \text{si } v_{ij}\le v^{*}\\
\text{circulación} & \text{si } v_{ij}> v^{*}
\end{cases}
$$

El umbral $v^{*}$ es una decisión de modelado: distingue el avance detenido, propio del servicio puerta a puerta, del traslado entre zonas. La forma funcional del consumo se presenta en la sección 5; los valores numéricos de los cuatro coeficientes y de $\varepsilon_{\mathrm{CO_2}}$ son objeto de calibración y se determinan en la actividad 6, no aquí.

## 3. Variables

| Símbolo | Dominio | Descripción |
|---|---|---|
| $x^{k}_{ij}$ | $\{0,1\}$ | El vehículo $k$ recorre el arco $(i,j)$ |
| $s^{k}_{a}$ | $\{0,1\}$ | El vehículo $k$ sirve la tarea $\tau(a)$ recorriendo el arco $a\in A_R$ |
| $u^{k}_{ij}$ | $\mathbb{R}_{\ge 0}$ | Carga transportada por $k$ en $(i,j)$, incluida la recogida en ese mismo arco |
| $r^{k}$ | $\mathbb{Z}_{\ge 0}$ | Cantidad de viajes del vehículo $k$ (salidas y regresos al depósito) |

Cuando un arco $a\in A_R$ se escribe con un solo subíndice, $x^{k}_{a}$ y $u^{k}_{a}$ son la forma corta de $x^{k}_{ij}$ y $u^{k}_{ij}$ para $a=(i,j)$; no son variables distintas.

## 4. Objetivos

Ambos objetivos se calculan sobre las mismas variables, de modo que cualquier solución factible tiene un vector $(f_1,f_2)$ bien definido y comparable.

**Distancia recorrida** (vehículos·km, VKT):

$$
\min\ f_1=\sum_{k\in K}\ \sum_{(i,j)\in A} c_{ij}\,x^{k}_{ij}
$$

**Emisiones de CO₂:**

$$
\min\ f_2=\varepsilon_{\mathrm{CO_2}}\sum_{k\in K}\ \sum_{(i,j)\in A} c_{ij}\left[\,f^{\text{vac}}_{\rho(i,j)}+\frac{u^{k}_{ij}}{Q}\left(f^{\text{lleno}}_{\rho(i,j)}-f^{\text{vac}}_{\rho(i,j)}\right)\right]x^{k}_{ij}
$$

La restricción (5) garantiza $u^{k}_{ij}\le Q$ sobre todo arco utilizado, de manera que la fracción $u^{k}_{ij}/Q$ pertenece a $[0,1]$ y el corchete interpola entre el consumo en vacío y el consumo a plena carga.

**El conflicto entre objetivos es estructural, no un artefacto de la ponderación.** Un vehículo que descarga antes reduce la carga media que transporta y, con ella, el consumo por kilómetro; pero cada descarga anticipada agrega un viaje de retorno al depósito y un nuevo recorrido de salida, que suman kilómetros. $f_1$ penaliza esos kilómetros y $f_2$ los compensa parcialmente con la reducción de consumo. El frente de Pareto caracteriza ese compromiso: no existe una solución que minimice ambos a la vez, y el modelo no impone ninguna suma ponderada entre ellos.

El tamaño de ese compromiso depende de la magnitud relativa del término de carga frente al término de distancia. Si el segundo domina, ambos objetivos quedan fuertemente correlacionados y el frente de Pareto resulta estrecho; si el primero pesa, el frente se abre. Cuál de los dos casos se da no se decide en la formulación sino con los coeficientes calibrados y con los resultados, y conviene reportarlo como hallazgo, no como supuesto.

## 5. Consumo y emisiones: forma funcional

El consumo de combustible de un arco se modela como una **tasa lineal en la carga**, con un par de coeficientes por régimen de velocidad (Xiao et al., 2012):

$$
F^{k}_{ij}=c_{ij}\left[\,f^{\text{vac}}_{\rho(i,j)}+\frac{u^{k}_{ij}}{Q}\left(f^{\text{lleno}}_{\rho(i,j)}-f^{\text{vac}}_{\rho(i,j)}\right)\right]\quad[\text{L}]
$$

y las emisiones asociadas son $E^{k}_{ij}=\varepsilon_{\mathrm{CO_2}}\,F^{k}_{ij}$, de donde $f_2=\sum_{k}\sum_{(i,j)}E^{k}_{ij}$.

Propiedades que el modelo exige a esta función:

- **Lineal en la carga.** El consumo marginal por unidad de carga es constante dentro de cada régimen.
- **Constante a trozos en la velocidad.** Solo dos regímenes, separados por $v^{*}$; no hay dependencia continua de la velocidad.
- **Monótona en la carga.** Requiere $f^{\text{lleno}}_{r}\ge f^{\text{vac}}_{r}$, de modo que transportar más nunca reduce el consumo.
- **Coherente en el límite.** Con $u^{k}_{ij}=0$ el consumo es $f^{\text{vac}}_{r}$ por unidad de distancia.

Estas cuatro propiedades son verificables sobre los parámetros calibrados y se comprueban explícitamente en la actividad 6, junto con el rango de validez de los coeficientes.

## 6. Restricciones

**Servicio único.** Cada tarea recibe servicio exactamente una vez, en una de sus direcciones legales:

$$
\sum_{k\in K}\ \sum_{a\in A(e)} s^{k}_{a}=1 \qquad \forall e\in R \tag{1}
$$

**Conservación de flujo.** Todo vehículo que entra a un nodo de la red sale de él:

$$
\sum_{j:(i,j)\in A} x^{k}_{ij}-\sum_{j:(j,i)\in A} x^{k}_{ji}=0 \qquad \forall i\in V,\ \forall k\in K \tag{2}
$$

**Viajes al depósito.** Cada vehículo sale del depósito tantas veces como regresa:

$$
\sum_{j:(0,j)\in A} x^{k}_{0j}=\sum_{j:(j,0)\in A} x^{k}_{j0}=r^{k} \qquad \forall k\in K \tag{3}
$$

**Servicio implica recorrido.** Un arco solo puede darse por servido si el vehículo efectivamente lo recorre:

$$
s^{k}_{a}\le x^{k}_{a} \qquad \forall a\in A_R,\ \forall k\in K \tag{4}
$$

**Capacidad.** La carga transportada en un arco no supera la capacidad del vehículo, y un arco no utilizado no transporta carga:

$$
u^{k}_{ij}\le Q\,x^{k}_{ij} \qquad \forall (i,j)\in A,\ \forall k\in K \tag{5}
$$

**Balance de carga.** La diferencia entre la carga que sale y la que entra a un nodo es exactamente lo recolectado en los arcos de servicio que allí comienzan:

$$
\sum_{j:(i,j)\in A} u^{k}_{ij}-\sum_{j:(j,i)\in A} u^{k}_{ji}=\sum_{a\in A_R:\ \text{cola}(a)=i} q_{\tau(a)}\,s^{k}_{a} \qquad \forall i\in V,\ \forall k\in K \tag{6}
$$

**Salida del depósito en vacío.** Cada viaje comienza con el vehículo descargado:

$$
u^{k}_{0j}=0 \qquad \forall (0,j)\in A,\ \forall k\in K \tag{7}
$$

### Justificación

- **(1)** cierra el problema: ni una cuadra sin atender ni una atendida dos veces. Al sumar sobre $A(e)$ en lugar de sobre un arco fijo, la restricción vale igual para tramos de mano única y de doble mano, y deja la elección de sentido como decisión del modelo.
- **(2)** impide que un vehículo desaparezca en una intersección o aparezca sin haber llegado.
- **(3)** define la estructura multi-viaje: $r^{k}$ es a la vez la cantidad de salidas y de regresos, de modo que cada viaje es un recorrido cerrado que empieza y termina en el depósito. El modelo no impone un valor a $r^{k}$; lo determina la capacidad a través de (5) y (6).
- **(4)** ata el servicio al recorrido efectivo. Recorrer un arco sin servirlo sigue siendo posible —es el traslado en vacío—, pero servirlo sin recorrerlo no.
- **(5)** acota la carga y, junto con (7), reinicia el contador en cada viaje. Como la carga crece con (6) y solo vuelve a cero al salir del depósito, la cota no se aplica tarea por tarea sino a la **carga acumulada del viaje completo**: un vehículo no puede recolectar más de $Q$ entre dos visitas al depósito. También vuelve válida la fracción $u^{k}_{ij}/Q$ del objetivo $f_2$.
- **(6)** es la ecuación que hace **creciente** la carga a lo largo del recorrido: lo recolectado en un arco se suma a lo que el vehículo ya lleva. Sin ella, el modelo podría servir tareas sin que la carga las refleje y $f_2$ perdería sentido.
- **(7)** fija la condición inicial de (6) en cada viaje. El vehículo llega al depósito con la carga del último tramo y la descarga allí; la recarga de un viaje nuevo empieza en cero.

### Subtours

Las restricciones (5) y (6) eliminan los subtours que contienen servicio: si un ciclo cerrado no pasa por el depósito, al sumar (6) sobre sus nodos el miembro izquierdo se anula y el derecho exige recolectar demanda positiva, lo que es imposible sin violar la conservación. Queda permitido un ciclo cerrado **sin** tareas servidas, que (6) satisface con carga nula; ese ciclo solo agrega kilómetros y consumo, por lo que está dominado por cualquier solución que lo omita y no altera el óptimo ni el frente de Pareto.

### Tamaño de flota y cantidad de viajes

El modelo no fija ni el número de vehículos ni el número de viajes. Ambos son endógenos: la cantidad de viajes surge de la demanda total y de $Q$, y el número de vehículos utilizados es cuántos $k$ tienen $r^{k}>0$. Como no hay costo fijo por vehículo, agregar un vehículo o un viaje solo puede aumentar $f_1$, de modo que el óptimo no usa recursos innecesarios. Si se incorporara un costo fijo de flota, haría falta una variable de activación; esa extensión queda fuera del alcance de este modelo.

## 7. Notación

| Símbolo | Tipo | Significado |
|---|---|---|
| $V$, $V_0$ | conjuntos | Nodos de la red; nodos más el depósito |
| $A$ | conjunto | Arcos dirigidos de circulación |
| $R$, $R_1$, $R_2$ | conjuntos | Tareas; de mano única; de doble mano |
| $A(e)$, $A_R$ | conjuntos | Arcos que sirven $e$; todos los arcos de servicio |
| $K$ | conjunto | Vehículos |
| $\tau(a)$ | función | Tarea servida por el arco $a\in A_R$ |
| $\text{cola}(a)$ | función | Nodo inicial del arco $a$ |
| $c_{ij}$, $v_{ij}$ | parámetros | Largo y velocidad media del arco |
| $q_e$ | parámetro | Demanda de la tarea |
| $Q$ | parámetro | Capacidad del vehículo |
| $\varepsilon_{\mathrm{CO_2}}$ | parámetro | kg CO₂ por litro |
| $f^{\text{vac}}_{r}$, $f^{\text{lleno}}_{r}$ | parámetros | Consumo en vacío y a plena carga por régimen |
| $v^{*}$ | parámetro | Umbral de velocidad entre regímenes |
| $\rho(i,j)$ | función | Régimen del arco |
| $x^{k}_{ij}$ | variable | Recorrido |
| $s^{k}_{a}$ | variable | Servicio |
| $u^{k}_{ij}$ | variable | Carga transportada |
| $r^{k}$ | variable | Viajes del vehículo |
| $f_1$, $f_2$ | objetivos | VKT y CO₂ |

## 8. Supuestos

1. **Demanda conocida y determinista**, fijada por tarea antes de rutear.
2. **Servicio indivisible**: $q_e\le Q$ para toda tarea. Una tarea cuya demanda excediera la capacidad requeriría partirse en varios arcos de servicio, lo que cambia el conjunto $R$ y no la formulación.
3. **Flota homogénea**: todos los vehículos comparten $Q$ y los mismos coeficientes de consumo.
4. **Depósito único**, con capacidad de descarga ilimitada y sin costo de permanencia.
5. **Alcanzabilidad**: desde el depósito se puede llegar a todo arco de servicio y volver.
6. **Red estática**: largos y velocidades no dependen del momento del día ni del flujo.
7. **Sin límite de jornada**: el tiempo de servicio y de traslado no restringe la factibilidad. El modelo es de distancia y emisiones, no de tiempo.
8. **Carga medida en masa**; la compactación reduce volumen, no la masa recolectada.

## 9. Alcance y límites

Queda fuera de esta formulación, por decisión de alcance: ventanas de tiempo y jornada laboral, flota heterogénea, instalaciones intermedias distintas del depósito, demanda estocástica, y costo fijo de flota. Cada una de esas variantes es una extensión reconocida del CARP y no forma parte del problema que este proyecto resuelve.

El modelo tampoco se resuelve como programa entero. La formulación fija qué es una solución factible y qué se optimiza; el método de solución —codificación, decodificador y búsqueda— se desarrolla en las actividades 7 y 8, y debe respetar por construcción las restricciones (1) a (7).

## 10. Referencias

- Golden, B. L., & Wong, R. T. (1981). Capacitated arc routing problems. *Networks*, 11(3), 305–315. https://doi.org/10.1002/net.3230110308
- Ghiani, G., Improta, G., & Laporte, G. (2001). The capacitated arc routing problem with intermediate facilities. *Networks*, 37(3), 134–143. https://doi.org/10.1002/net.3
- Xiao, Y., Zhao, Q., Kaku, I., & Xu, Y. (2012). Development of a fuel consumption optimization model for the capacitated vehicle routing problem. *Computers & Operations Research*, 39(7), 1419–1431. https://doi.org/10.1016/j.cor.2011.08.013
- Toth, P., & Vigo, D. (Eds.) (2014). *Vehicle Routing: Problems, Methods, and Applications* (2nd ed.). SIAM. https://doi.org/10.1137/1.9781611973594
