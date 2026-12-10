# Algoritmos genéticos multiobjetivo para el ruteo de la recolección de residuos sólidos urbanos con múltiples viajes y emisiones de CO₂

**Código del proyecto:** GACARP (*Genetic Algorithms for the Capacitated Arc Routing Problem*)
**Integrantes:** Adrián Zangla
**Fecha:** 10/12/2026

## Descripción

### El problema

En el ruteo vehicular tradicional, el servicio se realiza en ubicaciones puntuales (nodos de un grafo). En cambio, el **ruteo por arcos** modela problemas donde la demanda reside sobre las **calles** (arcos): una ruta debe recorrer un conjunto de tramos obligatorios atendiendo cada uno exactamente una vez. Esta formulación, conocida en la literatura como *Capacitated Arc Routing Problem* (CARP), es la que corresponde a servicios urbanos como la recolección de residuos, el barrido o el mantenimiento vial, y es la que requiere la Ciudad de Mendoza.

La recolección domiciliaria en la Capital se realiza puerta a puerta: el camión compactador recorre cada cuadra deteniéndose frente a los domicilios, de modo que la unidad mínima de servicio es el **tramo de calle** y no un punto aislado. Sobre esta estructura aparecen tres características operativas que el modelo debe contemplar:

1. **Carga creciente.** A diferencia de un reparto comercial, el vehículo parte vacío desde el depósito y acumula peso a medida que atiende cuadras.
2. **Múltiples viajes por capacidad.** La demanda total (187,7 t/día) supera la capacidad de un compactador (7 t). Por tanto, la recolección obliga a **al menos 27 viajes** (ida y vuelta al depósito) en total —el mínimo por capacidad; descargas anticipadas para reducir emisiones pueden sumar viajes adicionales—. La decisión crítica del problema es **cómo particionar los 4.224 tramos en esos viajes** y en qué orden servirlos dentro de cada viaje.
3. **Emisiones contaminantes.** Además de la distancia recorrida, interesa reducir las emisiones de dióxido de carbono (CO₂). Dado que el consumo de combustible aumenta con el peso transportado, el nivel de emisiones en cada tramo depende directamente de la carga acumulada y, por lo tanto, de la estrategia de corte de los viajes.

El problema resultante es un **CARP multi-viaje y bi-objetivo** (Green CARP multi-trip), orientado a minimizar simultáneamente la distancia total recorrida y las emisiones totales de CO₂. En la literatura corresponde al **CARP multi-viaje** (Ulusoy, 1985; Prins, 2004), extendido con un objetivo de emisiones según el modelo de Bektaş y Laporte (2011).

### Objetivos del trabajo

* Formular matemáticamente el CARP multi-viaje bi-objetivo, incorporando restricciones de capacidad y balance de carga.
* Construir una instancia real y reproducible de la Ciudad de Mendoza a partir de datos públicos, integrando la red vial de *OpenStreetMap* (OSM) y registros censales y municipales.
* Implementar la representación genética, el decodificador multi-viaje y el modelo de estimación de emisiones.
* Comparar el desempeño de cinco algoritmos evolutivos multiobjetivo bajo un protocolo experimental uniforme y reproducible.

### Enfoque

**Optimización bi-objetivo y frente de Pareto.** A diferencia de un algoritmo genético clásico, que optimiza una única función de aptitud (*fitness*) escalar para hallar una solución óptima, aquí los dos objetivos compiten entre sí: descargar el camión antes de llenarlo reduce el peso transportado —y por ende las emisiones de CO₂—, pero incrementa los kilómetros recorridos en **viajes de descarga** (retorno al depósito para vaciar). En consecuencia, no existe una única ruta óptima, sino un conjunto de soluciones de compromiso denominadas **no dominadas** (ninguna puede mejorar un objetivo sin empeorar el otro). El objetivo de la búsqueda es aproximar ese conjunto, conocido como **frente de Pareto**.

**Representación y codificador por prefijos factibles.** Cada individuo se codifica como un único vector real en $[0,1]^{8447}$: 4.224 claves de orden, cuyo ordenamiento induce el recorrido gigante sobre los tramos requeridos, y 4.223 claves de fracción que gobiernan los cortes entre viajes. El viaje $k$ toma $1+\lfloor \mathrm{frac}_k\cdot L\rfloor$ tramos, donde $L$ es el prefijo más largo del recorrido restante con carga $\le Q$. Todo vector decodifica a viajes factibles por capacidad, y la traducción del vector a viajes lleva un criterio de costo propio: los cortes —incluidos los retornos anticipados al depósito— quedan representados en el cromosoma y los decide la comparación multiobjetivo sobre las métricas (VKT, CO₂) de la solución decodificada. Las orientaciones de los tramos bidireccionales se ajustan por viaje con una programación dinámica de dos estados (primero las piernas de traslado inalcanzables, luego su distancia total); las orientaciones forman parte de la decodificación y quedan fuera del cromosoma.

**Modelo de emisiones.** El consumo de combustible se modela con un **FCR (Fuel Consumption Rate) lineal en la carga y por regímenes de velocidad** (Xiao et al., 2012): un par L/km vacío/lleno para recolección (stop-and-go a ~6 km/h) y otro par para circulación (~35 km/h), con umbral de régimen a 10 km/h. La función es **lineal en la carga** y **a trozos constante en la velocidad** (dos regímenes), lo que acopla ambos objetivos: descargar antes reduce la fracción de carga —y por tanto el L/km— pero agrega kilómetros de retorno al depósito. Los cuatro coeficientes (vacío/lleno × 2 regímenes) se derivan de la función de consumo energético COPERT Tier 3 del EMEP/EEA Guidebook para camión rígido de 14–20 t (diésel Euro V con SCR, pendiente plana), evaluada en las velocidades representativas de cada régimen y con su dispersión por carga; el CO₂ surge del factor de carbono del diésel del mismo manual.

**Algoritmos multiobjetivo y búsqueda local.** Sobre el vector real se comparan cinco algoritmos en `pymoo` (NSGA-II, SPEA2, MOEA/D, SMS-EMOA, AGE-MOEA-II), uno por paradigma de selección multiobjetivo, con muestreo, cruzamiento SBX y mutación polinomial estándar de la codificación real; la canonización de las fracciones inactivas (valor 1,0) opera como paso de reparación. A los cinco se les acopla una misma capa de **búsqueda local** sobre los viajes decodificados (*2-opt* y *or-opt* intra-viaje, más desplazamiento de cortes entre viajes vecinos) con criterio de aceptación por **dominancia de Pareto estricta** (mejora al menos un objetivo sin empeorar el otro), sin pesos, normalización ni escalarización. Se realizará un **estudio de ablación** (con/sin búsqueda local). Dado $n=4.224$, se usará vecindad acotada (listas de candidatos por distancia de traslado, costeo por viaje afectado) y presupuesto fijo de evaluaciones para sostener el costo computacional en 30 semillas × 5 algoritmos × ablación.

La formulación matemática completa y el proceso detallado de construcción de la instancia se documentarán durante el desarrollo del proyecto.

### Alcance y limitaciones

**Alcance:** el trabajo constituye una prueba de concepto **medible** sobre la red vial de la Ciudad de Mendoza (tomada como departamento único del área metropolitana), con demanda determinista, un único día de servicio y **sin restricciones de tiempo** (no hay jornada máxima, no hay turnos). Las extensiones con múltiples depósitos o flota heterogénea quedan fuera de alcance por no resultar necesarias para el caso de estudio.

**Limitaciones:** el depósito único es la Planta El Borbollón, punto de descarga de cada viaje, en la formulación clásica multi-viaje del CARP (inicio, retorno entre viajes y reinicio comparten nodo); la identidad de vehículos, los turnos y los traslados desde el predio de pernocte quedan fuera del alcance del modelo; capacidad $Q=7.000$ kg asumida (Iveco Eurocargo+Scorza 15 m³, ~470 kg/m³ compactado, sin ficha oficial); demanda por tramo inferida desde la población por radio censal (Censo 2022) y el tonelaje mensual registrado en la planta, con calibración del total diario; factores de emisión FCR (Xiao et al., 2012) calibrados contra COPERT Tier 3 (EMEP/EEA) para camión rígido de 14–20 t, sin medición local; tiempos de traslado estimados desde las velocidades etiquetadas en OSM y valores por defecto por clase vial; matrices dirigidas de distancia y tiempo sobre el grafo de circulación completo, con validación de alcanzabilidad (inicio y retorno al depósito) y cuantificación del error por no direccionalidad.

### Forma de evaluación

* **Calidad del frente:** HV e IGD frente a referencia (unión no dominada de todos los frentes).
* **Calidad por objetivo y cota inferior:** mejor VKT y CO₂ vs. cota inferior (longitud obligatoria + retornos mínimos).
* **Eficiencia:** tiempo, evaluaciones, curva HV vs. evaluaciones, evaluaciones al 95 % HV final, tiempo de pared.
* **Visual y estadístico:** frente Pareto km vs. CO₂, mapas, boxplots HV (30 semillas).

**Resultados esperados:** frentes de Pareto con compromiso cuantificable VKT vs. CO₂, comparación reproducible de 5 algoritmos sobre 4.224 tramos.

## Justificación

El problema combina dos fuentes NP-difícil (ruteo por arcos + partición en viajes) en escenario bi-objetivo. La formulación exacta es intratable; heurísticas clásicas no exploran el compromiso km/CO₂. `pymoo` permite comparar rigurosamente sin reimplementar mecanismos base, concentrando el aporte en la formulación con carga creciente, la codificación por prefijos factibles —que hace evolucionables los retornos anticipados y deja el compromiso VKT/CO₂ en manos de la comparación multiobjetivo— y una instancia real reproducible.

## Listado de actividades a realizar

1. **Revisión bibliográfica:** CARP, CARP multi-viaje, emisiones COPERT Tier 3, algoritmos multiobjetivo. [4d]
2. **Formulación modelo bi-objetivo:** conjuntos, variables, objetivos, restricciones capacidad y balance de carga. [3d]
3. **Construcción red vial:** OSM, filtrado, contracción grado 2. [5d]
4. **Estimación demanda:** radios Censo 2022, metros de calle, calibración El Borbollón. [3d]
5. **Generación de la instancia:** matrices de distancia y tiempo, georreferenciación del depósito, validación de consistencia y cuantificación del error por no direccionalidad en tramos en vacío. [3d]
6. **Modelo emisiones:** FCR lineal 2 regímenes (Xiao et al., 2012), calibración COPERT Tier 3, tests monotonía. [3d]
7. **Codificación por prefijos factibles:** vector real de claves de orden y fracciones de corte, capacidad $Q$ por construcción, orientación por programación dinámica. [6d]
8. **Búsqueda local:** *2-opt*, *or-opt* y desplazamiento de cortes sobre viajes decodificados, con dominancia de Pareto estricta. [4d]
9. **Experimentación:** 5 algoritmos, 30 semillas, HV/IGD, pruebas estadísticas, figuras. [5d]
10. **Cierre:** informe final, `run_all.py` semillas fijas. [4d]

## Cronograma estimado (Gantt)

> Actividad 6 corre en paralelo con 3, 4 y 5 a partir de la 2. Estimación total: 32 días (09/01/2027–10/02/2027).

```mermaid
gantt
    title Cronograma GACARP (09/01/2027–10/02/2027)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Preparación
    A1 Bibliografía                              :a1, 2027-01-09, 4d
    A2 Formulación modelo                        :a2, after a1, 3d
    section Instancia
    A3 Red OSM y contracción                     :a3, after a1, 5d
    A4 Demanda censal y calibración              :a4, after a3, 3d
    A5 Matrices y validación                     :a5, after a4, 3d
    section Modelo
    A6 Modelo emisiones (COPERT Tier 3)          :a6, after a2, 3d
    A7 Codificación por prefijos factibles       :a7, after a5 a6, 6d
    A8 Búsqueda local                            :a8, after a7, 4d
    section Experimentación
    A9 Barrido algoritmos y métricas             :a9, after a8, 5d
    section Cierre
    A10 Informe y reproducibilidad               :a10, after a9, 4d
```

## Bibliografía

* Toth, P., Vigo, D. *Vehicle Routing: Problems, Methods, and Applications*, 2.ª ed. SIAM, 2014. [https://doi.org/10.1137/1.9781611973594](https://doi.org/10.1137/1.9781611973594)
* Lacomme, P., Prins, C., Ramdane-Chérif, W. *Competitive memetic algorithms for arc routing problems.* Annals of Operations Research, 131, 2004. [https://doi.org/10.1023/B:ANOR.0000039518.35968.ec](https://doi.org/10.1023/B:ANOR.0000039518.35968.ec)
* Ulusoy, G. *The fleet size and mix problem for capacitated arc routing.* European Journal of Operational Research, 22(3), 1985. [https://doi.org/10.1016/0377-2217(85)90252-8](https://doi.org/10.1016/0377-2217(85)90252-8)
* Prins, C. *A simple and effective evolutionary algorithm for the vehicle routing problem.* Computers & Operations Research, 31(12), 2004. [https://doi.org/10.1016/S0305-0548(03)00158-8](https://doi.org/10.1016/S0305-0548(03)00158-8)
* Bektaş, T., Laporte, G. *The pollution-routing problem.* Transportation Research Part B, 45(8), 2011. [https://doi.org/10.1016/j.trb.2011.02.004](https://doi.org/10.1016/j.trb.2011.02.004)
* Demir, E., Bektaş, T., Laporte, G. *The bi-objective pollution-routing problem.* European Journal of Operational Research, 232(3), 2014. [https://doi.org/10.1016/j.ejor.2013.08.002](https://doi.org/10.1016/j.ejor.2013.08.002)
* Xiao, Y., Zhao, Q., Kaku, I., Xu, Y. *Development of a fuel consumption optimization model for the capacitated vehicle routing problem.* Computers & Operations Research, 39(7), 1419–1431, 2012. [https://doi.org/10.1016/j.cor.2011.08.008](https://doi.org/10.1016/j.cor.2011.08.008)
* EMEP/EEA. *Air Pollutant Emission Inventory Guidebook 2023 — Chapter 1.A.3.b Road Transport.* European Environment Agency (EMISIA), 2023. [https://www.eea.europa.eu/en/analysis/publications/emep-eea-guidebook-2023](https://www.eea.europa.eu/en/analysis/publications/emep-eea-guidebook-2023)
* Deb, K., Pratap, A., Agarwal, S., Meyarivan, T. *A fast and elitist multiobjective genetic algorithm: NSGA-II.* IEEE Transactions on Evolutionary Computation, 6(2), 2002. [https://doi.org/10.1109/4235.996017](https://doi.org/10.1109/4235.996017)
* Zitzler, E., Laumanns, M., Thiele, L. *SPEA2: Improving the strength Pareto evolutionary algorithm.* TIK-Report 103, ETH Zürich, 2001. [https://doi.org/10.3929/ethz-a-004284029](https://doi.org/10.3929/ethz-a-004284029)
* Zhang, Q., Li, H. *MOEA/D: A multiobjective evolutionary algorithm based on decomposition.* IEEE Transactions on Evolutionary Computation, 11(6), 2007. [https://doi.org/10.1109/TEVC.2007.892759](https://doi.org/10.1109/TEVC.2007.892759)
* Beume, N., Naujoks, B., Emmerich, M. *SMS-EMOA: Multiobjective selection based on dominated hypervolume.* European Journal of Operational Research, 181(3), 2007. [https://doi.org/10.1016/j.ejor.2006.08.008](https://doi.org/10.1016/j.ejor.2006.08.008)
* Panichella, A. *An improved Pareto front modeling algorithm for large-scale many-objective optimization (AGE-MOEA-II).* GECCO 2022. [https://doi.org/10.1145/3512290.3528732](https://doi.org/10.1145/3512290.3528732)
* Blank, J., Deb, K. *pymoo: Multi-objective optimization in Python.* IEEE Access, 8, 2020. [https://doi.org/10.1109/ACCESS.2020.2990567](https://doi.org/10.1109/ACCESS.2020.2990567)
* Bean, J. C. *Genetic algorithms and random keys for sequencing and optimization.* ORSA Journal on Computing, 6(2), 1994. [https://doi.org/10.1287/ijoc.6.2.154](https://doi.org/10.1287/ijoc.6.2.154)
* Gonçalves, J. F., & Resende, M. G. C. *Biased random-key genetic algorithms for combinatorial optimization.* Journal of Heuristics, 17(5), 2011. [https://doi.org/10.1007/s10732-010-9143-1](https://doi.org/10.1007/s10732-010-9143-1)
* Prins, C., Lacomme, P., & Prodhon, C. *Order-first split-second methods for vehicle routing problems: A review.* Transportation Research Part C, 40, 2014. [https://doi.org/10.1016/j.trc.2014.01.011](https://doi.org/10.1016/j.trc.2014.01.011)
* Martinez, C., Loiseau, I., Resende, M. G. C., & Rodriguez, S. *BRKGA algorithm for the Capacitated Arc Routing Problem.* Electronic Notes in Theoretical Computer Science, 281, 2011. [https://doi.org/10.1016/j.entcs.2011.11.026](https://doi.org/10.1016/j.entcs.2011.11.026)
* Instituto Nacional de Estadística y Censos. *Censo Nacional de Población, Hogares y Viviendas 2022 — resultados definitivos.* [https://censo.gob.ar/](https://censo.gob.ar/)
* OpenStreetMap contributors. *Datos de la red vial, Open Database License.* [https://www.openstreetmap.org/](https://www.openstreetmap.org/)
* Municipalidad de la Ciudad de Mendoza. *Datos abiertos: residuos procesados en El Borbollón.* [https://datos.ciudaddemendoza.gob.ar/](https://datos.ciudaddemendoza.gob.ar/)