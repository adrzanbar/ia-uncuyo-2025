# Revisión Bibliográfica — GACARP

## 1. CARP, CARP Multi-viaje y Decodificadores *Split*

**Golden & Wong (1981)** — "Capacitated arc routing problems"
- Formulación fundacional del CARP sobre grafos no dirigidos con demanda en aristas y capacidad $Q$.
- Demuestran la NP-dureza del problema y proponen formulaciones matemáticas y heurísticas iniciales.
- DOI: https://doi.org/10.1002/net.3230110308

**Ulusoy (1985)** — "The fleet size and mix problem for capacitated arc routing"
- Formula el CARP con flota heterogénea (costos fijos y variables) e introduce la estrategia *route-first, cluster-second* para ruteo por arcos.
- Introduce el algoritmo **split**: particiona un recorrido gigante (*giant tour*) en viajes factibles ($\text{carga} \le Q$) resolviendo un camino más corto sobre un grafo auxiliar dirigido acíclico (DAG).
- DOI: https://doi.org/10.1016/0377-2217(85)90252-8

**Ghiani, Improta & Laporte (2001)** — "The capacitated arc routing problem with intermediate facilities"
- Formalizan el **CARP-IF** (*CARP with Intermediate Facilities*), variante multi-viaje propia de la recolección urbana de residuos donde los vehículos descargan en puntos intermedios (como plantas de transferencia o rellenos sanitarios) antes de continuar su turno.
- Base conceptual para modelar múltiples viajes hacia el sitio de disposición final (El Borbollón).
- DOI: https://doi.org/10.1002/net.3

**Prins (2004)** — "A simple and effective evolutionary algorithm for the vehicle routing problem"
- Adapta e integra el *split* de Ulusoy como decodificador dentro de un algoritmo evolutivo para VRP, eliminando delimitadores de viaje del cromosoma.
- Consolida la representación de **permutación pura + decodificador split**, base de los enfoques evolutivos modernos en VRP y CARP.
- DOI: https://doi.org/10.1016/S0305-0548(03)00158-8

**Lacomme, Prins & Ramdane-Chérif (2004)** — "Competitive memetic algorithms for arc routing problems"
- Extienden el enfoque evolutivo + *split* al CARP mono-objetivo en grafos mixtos (arcos dirigidos y aristas) con búsqueda local memética (2-opt, or-opt, inserción y orientación de aristas).
- Demuestran que hibridar el decodificador *split* con búsqueda local específica de arcos supera a metaheurísticas previas en instancias estándar.
- DOI: https://doi.org/10.1023/B:ANOR.0000039517.35989.6d

**Lacomme, Prins & Sevaux (2006)** — "A genetic algorithm for a bi-objective capacitated arc routing problem"
- Extienden el marco memético con *split* al **CARP bi-objetivo** (costo total y longitud del viaje más largo), integrando ordenamiento por dominancia de Pareto y búsqueda local.
- Referente directo para la hibridación de MOEAs con operadores locales en CARP.
- DOI: https://doi.org/10.1016/j.cor.2005.02.017

**Prins, Lacomme & Prodhon (2014)** — "Order-first split-second methods for vehicle routing problems: A review"
- Revisión del marco *order-first, split-second*: el *split* es óptimo sujeto al orden del recorrido gigante, y existen variantes bicriteria que ajustan el propio procedimiento de corte a dos objetivos.
- Marco de referencia para comparar decodificación por split contra codificar los cortes en el cromosoma.
- DOI: https://doi.org/10.1016/j.trc.2014.01.011

**Bean (1994)** — "Genetic algorithms and random keys for sequencing and optimization"
- Introduce las *random keys*: vectores de valores reales cuyo orden inducido representa permutaciones, operables con cruzamiento y mutación estándar de codificación real.
- Sustrato de representación de la codificación adoptada en A7 (claves de orden).
- DOI: https://doi.org/10.1287/ijoc.6.2.154

**Gonçalves & Resende (2011)** — "Biased random-key genetic algorithms for combinatorial optimization"
- Formalizan el marco BRKGA: selección sesgada hacia la élite, cruzamiento uniforme sesgado y mutantes aleatorios sobre vectores de claves reales.
- Referencia del operador de cruzamiento específico de random keys (en pymoo, el algoritmo BRKGA es monobjetivo).
- DOI: https://doi.org/10.1007/s10732-010-9143-1

**Martinez, Loiseau, Resende & Rodriguez (2011)** — "BRKGA algorithm for the Capacitated Arc Routing Problem"
- Aplican BRKGA con codificación de claves aleatorias al CARP estándar (monobjetivo), con búsqueda local.
- Evidencia de que las claves aleatorias son competitivas en CARP cuando el objetivo es escalar; el presente trabajo las combina con optimización multiobjetivo.
- DOI: https://doi.org/10.1016/j.entcs.2011.11.026

---

## 2. Modelos de Emisiones (CO₂)

**Bektaş & Laporte (2011)** — "The pollution-routing problem"
- Introducen el *Pollution-Routing Problem* (PRP), minimizando una función objetivo combinada de costo de combustible/emisiones (dependiente de carga y velocidad, basada en CMEM) y costo laboral del conductor.
- Evidencian el compromiso físico entre carga transportada y distancia: transportar carga acumulada penaliza el consumo por kilómetro, motivando rutas y descargas que no coinciden con el mínimo de distancia (VKT).
- DOI: https://doi.org/10.1016/j.trb.2011.02.004

**Demir, Bektaş & Laporte (2014)** — "The bi-objective pollution-routing problem"
- Formulan la versión explícitamente bi-objetivo del PRP (consumo de combustible vs. tiempo de conducción).
- Resuelven el frente de Pareto mediante ALNS (*Adaptive Large Neighborhood Search*) acoplado a optimización de velocidad y cuatro esquemas *a posteriori* (incluyendo $\varepsilon$-constraint y un método híbrido HM), evaluados con hipervolumen y $\varepsilon$-indicador.
- Confirman frentes de Pareto no triviales con compromisos cuantificables entre eficiencia operativa y emisiones.
- DOI: https://doi.org/10.1016/j.ejor.2013.08.002

**Xiao, Zhao, Kaku & Xu (2012)** — "Development of a fuel consumption optimization model for the capacitated vehicle routing problem"
- Proponen un modelo de tasa de consumo de combustible (**FCR**) **lineal en la carga** para el CVRP: $\rho(q) = \rho_0 + \frac{\rho^* - \rho_0}{Q} q$, parametrizado por consumo vacío ($\rho_0$) y lleno ($\rho^*$).
- Logran reducciones promedio del 5% de combustible frente al CVRP clásico manteniendo una evaluación computacionalmente ligera, adecuada para miles de evaluaciones evolutivas.
- *Adaptación para GACARP:* se extiende el modelo lineal a **4 parámetros** diferenciando dos regímenes operativos: recolección (~6 km/h) y traslado en vacío/lleno (~35 km/h).
- DOI: https://doi.org/10.1016/j.cor.2011.08.013

**EMEP/EEA Air Pollutant Emission Inventory Guidebook 2023 (COPERT / EMISIA)**
- Referencia técnica europea para factores de emisión y consumo vehicular según categoría, pendiente, carga y velocidad.
- Se utiliza para calibrar los parámetros de consumo vacío/lleno en camión recolector pesado (~18 t) en los dos regímenes de velocidad del modelo.
- URL: https://www.eea.europa.eu/en/analysis/publications/emep-eea-guidebook-2023

**NTM (Network for Transport Measures) 2020**
- Metodología estandarizada de cálculo de consumo y emisiones en transporte carretero de carga.
- Aporta validación cruzada de las tasas FCR y factores de conversión combustible → CO₂ para vehículos pesados.
- URL: https://www.transportmeasures.org/en/wiki/manuals/road/fuel-consumption/

---

## 3. Algoritmos Evolutivos Multiobjetivo (5 paradigmas)

**Deb et al. (2002)** — **NSGA-II**
- Paradigma: dominancia de Pareto + *crowding distance* + elitismo.
- Referencia estándar; reduce el ordenamiento no dominado a $O(MN^2)$ (con cálculo de *crowding distance* en $O(MN \log N)$).
- DOI: https://doi.org/10.1109/4235.996017

**Zitzler, Laumanns & Thiele (2001)** — **SPEA2**
- Paradigma: asignación de aptitud por fuerza (*strength*) + archivo externo acotado + densidad *k*-NN con truncamiento iterativo.
- Mantiene una distribución fina sobre el frente no dominado al preservar un archivo separado de tamaño fijo.
- DOI: https://doi.org/10.3929/ethz-a-004284029

**Zhang & Li (2007)** — **MOEA/D**
- Paradigma: descomposición del problema multiobjetivo en subproblemas escalares definidos por vectores de peso (Tchebycheff, suma ponderada o PBI) optimizados cooperativamente por vecindario.
- Menor costo por generación y alta sensibilidad a la normalización de escalas (clave cuando VKT y CO₂ difieren en magnitud).
- DOI: https://doi.org/10.1109/TEVC.2007.892759

**Beume, Naujoks & Emmerich (2007)** — **SMS-EMOA**
- Paradigma: selección basada en indicador (hipervolumen / *S-metric*) en esquema *steady-state*.
- Descarta en cada paso la solución con menor contribución al hipervolumen en el peor frente, optimizando directamente la calidad del frente aproximado.
- DOI: https://doi.org/10.1016/j.ejor.2006.08.008

**Panichella (2022)** — **AGE-MOEA-II**
- Paradigma: modelado geométrico adaptativo del frente de Pareto.
- Estima la curvatura del frente (norma $L_p$) mediante Newton-Raphson y mide diversidad usando distancias geodésicas sobre la variedad estimada, adaptándose a geometrías convexas, cóncavas o irregulares.
- DOI: https://doi.org/10.1145/3512290.3528732

**Blank & Deb (2020)** — **pymoo**
- Marco modular en Python que implementa de forma homogénea los 5 paradigmas anteriores junto con operadores de permutación (OX, inversión) e indicadores de desempeño (HV, IGD).
- Garantiza comparabilidad experimental sin sesgos de implementación entre algoritmos.
- DOI: https://doi.org/10.1109/ACCESS.2020.2990567

---

## 4. Hallazgos Clave para la Formulación de GACARP

| Aspecto | Decisión de diseño para GACARP | Fundamento bibliográfico |
|---|---|---|
| **Representación** | Un único vector real de claves de orden sobre los arcos requeridos (recorrido gigante inducido por ordenamiento) | Bean (1994); Gonçalves & Resende (2011); Prins et al. (2014) |
| **Decodificador** | Traducción lineal sin criterio de costo: los cortes salen de fracciones del prefijo factible por capacidad $Q$ (validez por construcción) y las orientaciones se ajustan por viaje con DP de dos estados. Los retornos anticipados quedan representados en el cromosoma y los decide el bucle multiobjetivo. Alternativa descartada: *split* óptimo en DAG (CO₂-split/VKT-split), que pre-decide el compromiso en el decodificador | Prins et al. (2014); Martinez et al. (2011); Ulusoy (1985) |
| **Modelo de emisiones** | FCR lineal en carga extendido a 4 parámetros (vacío/lleno × recolección/traslado), calibrado para camión 18 t | Xiao et al. (2012); EMEP/EEA (2023); NTM (2020) |
| **Algoritmos** | Comparación controlada de 5 paradigmas en `pymoo`: NSGA-II, SPEA2, MOEA/D, SMS-EMOA y AGE-MOEA-II | Deb (2002); Zitzler (2001); Zhang & Li (2007); Beume (2007); Panichella (2022); Blank & Deb (2020) |
| **Búsqueda local** | 2-opt y or-opt sobre rutas decodificadas con aceptación por dominancia estricta de Pareto | Lacomme et al. (2004, 2006) |
| **Evaluación** | Hipervolumen (HV) e IGD contra frente de referencia (unión no dominada), 30 semillas independientes y análisis estadístico | Demir et al. (2014); Blank & Deb (2020) |
| **Instancia real** | Red vial de la Ciudad de Mendoza (OSM filtrado y contraído), demanda calibrada por censo y disposición en El Borbollón | INDEC (2022); OSM; Municipalidad de la Ciudad de Mendoza |

---

## 5. Referencias Completas

1. Golden, B. L., & Wong, R. T. (1981). Capacitated arc routing problems. *Networks*, 11(3), 305–315. https://doi.org/10.1002/net.3230110308
2. Ulusoy, G. (1985). The fleet size and mix problem for capacitated arc routing. *European Journal of Operational Research*, 22(3), 329–337. https://doi.org/10.1016/0377-2217(85)90252-8
3. Ghiani, G., Improta, G., & Laporte, G. (2001). The capacitated arc routing problem with intermediate facilities. *Networks*, 37(3), 134–143. https://doi.org/10.1002/net.3
4. Prins, C. (2004). A simple and effective evolutionary algorithm for the vehicle routing problem. *Computers & Operations Research*, 31(12), 1985–2002. https://doi.org/10.1016/S0305-0548(03)00158-8
5. Lacomme, P., Prins, C., & Ramdane-Chérif, W. (2004). Competitive memetic algorithms for arc routing problems. *Annals of Operations Research*, 131(1), 159–185. https://doi.org/10.1023/B:ANOR.0000039517.35989.6d
6. Lacomme, P., Prins, C., & Sevaux, M. (2006). A genetic algorithm for a bi-objective capacitated arc routing problem. *Computers & Operations Research*, 33(12), 3473–3493. https://doi.org/10.1016/j.cor.2005.02.017
7. Bektaş, T., & Laporte, G. (2011). The pollution-routing problem. *Transportation Research Part B: Methodological*, 45(8), 1232–1250. https://doi.org/10.1016/j.trb.2011.02.004
8. Xiao, Y., Zhao, Q., Kaku, I., & Xu, Y. (2012). Development of a fuel consumption optimization model for the capacitated vehicle routing problem. *Computers & Operations Research*, 39(7), 1419–1431. https://doi.org/10.1016/j.cor.2011.08.013
9. Demir, E., Bektaş, T., & Laporte, G. (2014). The bi-objective pollution-routing problem. *European Journal of Operational Research*, 232(3), 464–478. https://doi.org/10.1016/j.ejor.2013.08.002
10. EMEP/EEA (2023). *Air Pollutant Emission Inventory Guidebook 2023 — Chapter 1.A.3.b Road Transport*. European Environment Agency. https://www.eea.europa.eu/en/analysis/publications/emep-eea-guidebook-2023
11. NTM (2020). *Road Cargo Transport — 5.5 Fuel Consumption*. Network for Transport Measures. https://www.transportmeasures.org/en/wiki/manuals/road/fuel-consumption/
12. Zitzler, E., Laumanns, M., & Thiele, L. (2001). SPEA2: Improving the strength Pareto evolutionary algorithm. *TIK-Report 103*, ETH Zürich. https://doi.org/10.3929/ethz-a-004284029
13. Deb, K., Pratap, A., Agarwal, S., & Meyarivan, T. (2002). A fast and elitist multiobjective genetic algorithm: NSGA-II. *IEEE Transactions on Evolutionary Computation*, 6(2), 182–197. https://doi.org/10.1109/4235.996017
14. Zhang, Q., & Li, H. (2007). MOEA/D: A multiobjective evolutionary algorithm based on decomposition. *IEEE Transactions on Evolutionary Computation*, 11(6), 712–731. https://doi.org/10.1109/TEVC.2007.892759
15. Beume, N., Naujoks, B., & Emmerich, M. (2007). SMS-EMOA: Multiobjective selection based on dominated hypervolume. *European Journal of Operational Research*, 181(3), 1653–1669. https://doi.org/10.1016/j.ejor.2006.08.008
16. Blank, J., & Deb, K. (2020). pymoo: Multi-objective optimization in Python. *IEEE Access*, 8, 89497–89509. https://doi.org/10.1109/ACCESS.2020.2990567
17. Panichella, A. (2022). An improved Pareto front modeling algorithm for large-scale many-objective optimization. *Proceedings of the Genetic and Evolutionary Computation Conference (GECCO '22)*, 565–573. https://doi.org/10.1145/3512290.3528732
18. INDEC (2022). *Censo Nacional de Población, Hogares y Viviendas 2022*. https://censo.gob.ar/
19. OpenStreetMap contributors. *Datos de la red vial (Open Database License)*. https://www.openstreetmap.org/
20. Municipalidad de la Ciudad de Mendoza. *Datos abiertos: residuos procesados en El Borbollón*. https://datos.ciudaddemendoza.gob.ar/
21. Prins, C., Lacomme, P., & Prodhon, C. (2014). Order-first split-second methods for vehicle routing problems: A review. *Transportation Research Part C: Emerging Technologies*, 40, 179–200. https://doi.org/10.1016/j.trc.2014.01.011
22. Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization. *ORSA Journal on Computing*, 6(2), 154–160. https://doi.org/10.1287/ijoc.6.2.154
23. Gonçalves, J. F., & Resende, M. G. C. (2011). Biased random-key genetic algorithms for combinatorial optimization. *Journal of Heuristics*, 17(5), 487–525. https://doi.org/10.1007/s10732-010-9143-1
24. Martinez, C., Loiseau, I., Resende, M. G. C., & Rodriguez, S. (2011). BRKGA algorithm for the Capacitated Arc Routing Problem. *Electronic Notes in Theoretical Computer Science*, 281, 69–83. https://doi.org/10.1016/j.entcs.2011.11.026