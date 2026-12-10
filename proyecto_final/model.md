# GACARP — Modelo formal del CARP multi-viaje bi-objetivo

Un conjunto de tramos de calle debe recibir servicio de recolección. El servicio se organiza en viajes: cada viaje es un recorrido que sale del depósito, atiende tramos con un vehículo de capacidad $Q$ y vuelve a descargar. Se minimizan a la vez la distancia recorrida y el CO₂ emitido.

## 1. Conjuntos

| Símbolo | Descripción |
|---|---|
| $V$ | Nodos de la red: intersecciones y extremos de tramo |
| $0$ | Depósito: base de operaciones y punto de descarga |
| $V_0$ | $V\cup\{0\}$ |
| $A\subseteq V_0\times V_0$ | Arcos dirigidos de circulación, cada uno con largo $c_{ij}>0$ |
| $R$ | Tramos requeridos o *tareas*: cuadras que reciben servicio una vez |
| $A(e)\subseteq A$ | Arcos dirigidos que sirven la tarea $e$ en una dirección legal |
| $A_R$ | $\bigcup_{e\in R}A(e)$, conjunto de arcos de servicio |
| $T$ | Viajes |

El conjunto $R$ se clasifica por la cantidad de direcciones legales de servicio:

- $R_1$: tareas de mano única, $|A(e)|=1$.
- $R_2$: tareas de doble mano, $|A(e)|=2$, una por sentido.
- $R=R_1\cup R_2$.

Un tramo mixto —un sentido requerido y el opuesto de circulación— es una tarea de $R_1$ cuyo arco inverso pertenece a $A$ y sirve de traslado.

Cada arco $a\in A_R$ sirve a una única tarea, denotada $\tau(a)$, y $A(e)=\{a\in A_R:\tau(a)=e\}$.

El conjunto $T$ contiene $|R|$ viajes: todo viaje que atiende servicio cubre al menos una tarea, de modo que esa cantidad alcanza para cualquier solución.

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

El largo de una tarea es el de sus arcos de servicio: $l_e=c_a$ para $a\in A(e)$, igual en ambos sentidos si $e\in R_2$.

**Vehículo.**

| Símbolo | Descripción |
|---|---|
| $Q$ | Capacidad de carga |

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

El umbral $v^{*}$ separa el avance detenido del servicio puerta a puerta del traslado entre zonas.

## 3. Variables

| Símbolo | Dominio | Descripción |
|---|---|---|
| $x^{t}_{ij}$ | $\{0,1\}$ | El viaje $t$ recorre el arco $(i,j)$ |
| $s^{t}_{a}$ | $\{0,1\}$ | El viaje $t$ sirve la tarea $\tau(a)$ recorriendo el arco $a\in A_R$ |
| $u^{t}_{ij}$ | $\mathbb{R}_{\ge 0}$ | Carga transportada en el viaje $t$ sobre $(i,j)$, incluida la recogida en ese mismo arco |
| $\bar u^{t}_{ij}$ | $\mathbb{R}_{\ge 0}$ | Carga media transportada en el viaje $t$ sobre $(i,j)$ |

El subíndice único abrevia: $x^{t}_{a}$ y $u^{t}_{a}$ denotan $x^{t}_{ij}$ y $u^{t}_{ij}$ para $a=(i,j)$.

La carga media de un arco de servicio promedia la carga de entrada y la de salida: $\bar u^{t}_{a}=u^{t}_{a}-\frac{1}{2}q_{\tau(a)}s^{t}_{a}$ para $a\in A_R$. Sobre un arco de circulación $a\in A\setminus A_R$ la carga permanece constante y $\bar u^{t}_{a}=u^{t}_{a}$.

## 4. Objetivos

Ambos objetivos se calculan sobre las mismas variables: cada solución factible tiene un vector $(f_1,f_2)$ y se compara con las demás por ese vector.

**Distancia recorrida** (VKT):

$$
\min\ f_1=\sum_{t\in T}\ \sum_{(i,j)\in A} c_{ij}\,x^{t}_{ij}
$$

**Emisiones de CO₂:**

$$
\min\ f_2=\varepsilon_{\mathrm{CO_2}}\sum_{t\in T}\ \sum_{(i,j)\in A} c_{ij}\left[\,f^{\text{vac}}_{\rho(i,j)}+\frac{\bar u^{t}_{ij}}{Q}\left(f^{\text{lleno}}_{\rho(i,j)}-f^{\text{vac}}_{\rho(i,j)}\right)\right]x^{t}_{ij}
$$

La restricción (5) garantiza $u^{t}_{ij}\le Q$ sobre todo arco utilizado. La carga media $\bar u^{t}_{ij}$ —promedio entre la carga de entrada y la de salida del arco— pertenece también a $[0,Q]$, de manera que $\bar u^{t}_{ij}/Q$ pertenece a $[0,1]$ y el corchete interpola entre el consumo en vacío y el consumo a plena carga.

Un vehículo que descarga antes transporta menos carga media y consume menos por kilómetro; cada descarga anticipada suma un viaje de retorno al depósito y un recorrido de salida, que agregan kilómetros. $f_1$ mide esos kilómetros y $f_2$ los compensa en parte con la menor carga transportada. El frente de Pareto reúne las soluciones no dominadas.

## 5. Consumo y emisiones: forma funcional

El consumo de combustible de un arco es una **tasa lineal en la carga**, con un par de coeficientes por régimen de velocidad (Xiao et al., 2012):

$$
F^{t}_{ij}=c_{ij}\left[\,f^{\text{vac}}_{\rho(i,j)}+\frac{\bar u^{t}_{ij}}{Q}\left(f^{\text{lleno}}_{\rho(i,j)}-f^{\text{vac}}_{\rho(i,j)}\right)\right]\quad[\text{L}]
$$

Las emisiones del arco son $E^{t}_{ij}=\varepsilon_{\mathrm{CO_2}}\,F^{t}_{ij}$, y $f_2=\sum_{t}\sum_{(i,j)}E^{t}_{ij}$. El consumo de un arco de servicio usa su carga media $\bar u^{t}_{a}$: la carga crece en forma continua a lo largo del arco, entre la entrada $u^{t}_{a}-q_{\tau(a)}s^{t}_{a}$ y la salida $u^{t}_{a}$. Un arco de circulación transporta carga constante, con $\bar u^{t}_{a}=u^{t}_{a}$.

La función tiene cuatro propiedades:

- **Lineal en la carga.** El consumo marginal por unidad de carga es constante dentro de cada régimen.
- **Dos regímenes de velocidad.** El umbral $v^{*}$ selecciona cuál se aplica a cada arco.
- **Creciente en la carga.** Con $f^{\text{lleno}}_{r}\ge f^{\text{vac}}_{r}$, transportar más aumenta el consumo.
- **Consumo en vacío.** Con $\bar u^{t}_{ij}=0$, el consumo por unidad de distancia es $f^{\text{vac}}_{r}$.

## 6. Restricciones

**Servicio único.** Cada tarea recibe servicio exactamente una vez, en una de sus direcciones legales:

$$
\sum_{t\in T}\ \sum_{a\in A(e)} s^{t}_{a}=1 \qquad \forall e\in R \tag{1}
$$

**Conservación de flujo.** Todo viaje que entra a un nodo de la red sale de él:

$$
\sum_{j:(i,j)\in A} x^{t}_{ij}-\sum_{j:(j,i)\in A} x^{t}_{ji}=0 \qquad \forall i\in V,\ \forall t\in T \tag{2}
$$

**Viaje cerrado.** Cada viaje sale del depósito tantas veces como regresa:

$$
\sum_{j:(0,j)\in A} x^{t}_{0j}=\sum_{j:(j,0)\in A} x^{t}_{j0} \qquad \forall t\in T \tag{3}
$$

**Servicio implica recorrido.** Un arco servido se recorre con el mismo viaje:

$$
s^{t}_{a}\le x^{t}_{a} \qquad \forall a\in A_R,\ \forall t\in T \tag{4}
$$

**Capacidad.** La carga transportada en un arco cabe en el vehículo, y un arco sin recorrer transporta carga nula:

$$
u^{t}_{ij}\le Q\,x^{t}_{ij} \qquad \forall (i,j)\in A,\ \forall t\in T \tag{5}
$$

**Balance de carga.** La diferencia entre la carga que sale y la que entra a un nodo es lo recolectado en los arcos de servicio que allí comienzan:

$$
\sum_{j:(i,j)\in A} u^{t}_{ij}-\sum_{j:(j,i)\in A} u^{t}_{ji}=\sum_{a\in A_R:\ \text{cola}(a)=i} q_{\tau(a)}\,s^{t}_{a} \qquad \forall i\in V,\ \forall t\in T \tag{6}
$$

**Salida del depósito en vacío.** Cada viaje comienza sin carga:

$$
u^{t}_{0j}=0 \qquad \forall (0,j)\in A,\ \forall t\in T \tag{7}
$$

### Justificación

- **(1)** Toda cuadra recibe exactamente un servicio. Al sumar sobre $A(e)$, la restricción rige igual para manos únicas y dobles, y la elección de sentido queda como decisión del modelo.
- **(2)** Todo viaje que entra a un nodo sale de él.
- **(3)** Cada viaje es un recorrido cerrado que empieza y termina en el depósito; la igualdad entre salidas y regresos es lo que lo cierra.
- **(4)** El servicio va acompañado del recorrido: un arco servido se recorre. Un arco puede además recorrerse para trasladarse entre zonas.
- **(5)** La cota rige la carga acumulada del viaje completo: como la carga crece con (6) y vuelve a cero al salir del depósito, un viaje recolecta a lo sumo $Q$. La misma cota acota la carga media de cada arco y da sentido a la fracción $\bar u^{t}_{ij}/Q$ del objetivo $f_2$.
- **(6)** La carga crece a lo largo del recorrido: lo recolectado en un arco se suma a lo que el vehículo lleva, y $f_2$ mide la carga real de cada tramo.
- **(7)** Condición inicial de (6) en cada viaje: el vehículo sale del depósito descargado y empieza a cargar en el primer tramo servido. Al volver, descarga lo último recolectado.

### Subtours

Las restricciones (5) y (6) cierran los subtours con servicio: al sumar (6) sobre los nodos de un ciclo que pasa por fuera del depósito, el miembro izquierdo se anula y el derecho exige recolectar demanda positiva, imposible con carga nula. Un ciclo sin servicio satisface (6) con carga nula y la función objetivo lo descarta, porque suma sus kilómetros y su consumo.

### Cantidad de viajes

La cantidad de viajes es una variable del modelo: resulta de la demanda total y de $Q$, que corta un viaje cada vez que la carga se completa.

## 7. Notación

| Símbolo | Tipo | Significado |
|---|---|---|
| $V$, $V_0$ | conjuntos | Nodos de la red; nodos más el depósito |
| $A$ | conjunto | Arcos dirigidos de circulación |
| $R$, $R_1$, $R_2$ | conjuntos | Tareas; de mano única; de doble mano |
| $A(e)$, $A_R$ | conjuntos | Arcos que sirven $e$; todos los arcos de servicio |
| $T$ | conjunto | Viajes |
| $\tau(a)$ | función | Tarea servida por el arco $a\in A_R$ |
| $\text{cola}(a)$ | función | Nodo inicial del arco $a$ |
| $c_{ij}$, $v_{ij}$ | parámetros | Largo y velocidad media del arco |
| $q_e$ | parámetro | Demanda de la tarea |
| $Q$ | parámetro | Capacidad de carga |
| $\varepsilon_{\mathrm{CO_2}}$ | parámetro | kg CO₂ por litro |
| $f^{\text{vac}}_{r}$, $f^{\text{lleno}}_{r}$ | parámetros | Consumo en vacío y a plena carga por régimen |
| $v^{*}$ | parámetro | Umbral de velocidad entre regímenes |
| $\rho(i,j)$ | función | Régimen del arco |
| $x^{t}_{ij}$ | variable | Recorrido |
| $s^{t}_{a}$ | variable | Servicio |
| $u^{t}_{ij}$ | variable | Carga transportada |
| $\bar u^{t}_{ij}$ | variable | Carga media transportada |
| $f_1$, $f_2$ | objetivos | VKT y CO₂ |

## 8. Supuestos

1. **Demanda conocida y determinista**, fijada por tarea antes de rutear.
2. **Cada tarea cabe en un viaje**: $q_e\le Q$.
3. **Vehículos homogéneos**: todos comparten $Q$ y los coeficientes de consumo.
4. **Depósito único**, con capacidad de descarga ilimitada.
5. **Alcanzabilidad**: desde el depósito se llega a todo arco de servicio y se vuelve.
6. **Red estática**: largos y velocidades constantes en el tiempo.
7. **Jornada ilimitada**: la operación se extiende hasta completar el servicio.
8. **Carga medida en masa**: la compactación reduce volumen y conserva la masa.

## 9. Alcance

El modelo cubre servicio sobre arcos, múltiples viajes, vehículos homogéneos, un depósito único, demanda determinista y dos objetivos: distancia y CO₂.

## 10. Referencias

- Golden, B. L., & Wong, R. T. (1981). Capacitated arc routing problems. *Networks*, 11(3), 305–315. https://doi.org/10.1002/net.3230110308
- Ghiani, G., Improta, G., & Laporte, G. (2001). The capacitated arc routing problem with intermediate facilities. *Networks*, 37(3), 134–143. https://doi.org/10.1002/net.3
- Xiao, Y., Zhao, Q., Kaku, I., & Xu, Y. (2012). Development of a fuel consumption optimization model for the capacitated vehicle routing problem. *Computers & Operations Research*, 39(7), 1419–1431. https://doi.org/10.1016/j.cor.2011.08.013
- Toth, P., & Vigo, D. (Eds.) (2014). *Vehicle Routing: Problems, Methods, and Applications* (2nd ed.). SIAM. https://doi.org/10.1137/1.9781611973594
