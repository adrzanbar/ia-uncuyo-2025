# Algoritmos genéticos para el ruteo vehicular verde de última milla con flota heterogénea y múltiples terminales de despacho (caso YPF Argentina)

**Código del proyecto:** GVRPYPF
**Integrantes:** Adrián Zangla

## Descripción

### El problema

Partiendo del **problema de ruteo vehicular (VRP)**, que diseña las rutas de una flota que atiende a un conjunto de clientes desde uno o más depósitos minimizando el costo de distribución, se consideran tres extensiones estándar:

1. **Verde (Green):** incorpora el **consumo de combustible y las emisiones de CO₂** como objetivo adicional.
2. **Multi-depósito (MD):** existen varios depósitos y la asignación de cada cliente a un depósito es una decisión acoplada con el ruteo.
3. **Flota heterogénea (HF):** se emplean vehículos de distinto tipo y capacidad según la ruta.

El modelo resultante —**HF-MD-G-VRP**— opera en **un escalón de ruteo**: los **terminales de despacho** son los depósitos y una flota heterogénea reparte desde cada terminal hacia las estaciones de servicio. El abastecimiento **refinería→terminal** se realiza mayormente por **poliductos** y se modela como una **restricción de suministro/flujo** por terminal, no como un ruteo de vehículos; por eso no hay transferencias entre terminales ni sincronización entre escalones. Es **bi-objetivo**: minimizar simultáneamente el **VKT** (kilómetros recorridos) y las **emisiones de CO₂**, objetivos en conflicto. Sobre un grafo con terminales $T$, estaciones $S$, tipos de vehículo $K$ y arcos $A$:

$$\min \sum_{k}\sum_{(i,j)\in A} d_{ij}\,x_{ijk} \qquad \min \sum_{k}\sum_{(i,j)\in A} e_k\,d_{ij}\,x_{ijk}$$

sujeto a visita única de cada estación, capacidad $Q_k$ por vehículo, salida y regreso al mismo terminal, suministro $S_t$ por terminal y consistencia entre asignación y rutas. Al ser NP-difícil, multiobjetivo y de gran escala, se aborda con **algoritmos genéticos**.

### Caso de estudio: cadena de abastecimiento de YPF

- **Refinerías (suministro):** La Plata, Luján de Cuyo y Plaza Huincul, más la refinería de Refinor (Banda del Río Salí, Tucumán), incorporada al grupo en 2025. Son orígenes de suministro, no depósitos de reparto.
- **Terminales de despacho (depósitos):** ~16–20 plantas de distribución, muchas con puerto, que constituyen el conjunto de depósitos del ruteo.
- **Clientes:** ~1.400–1.500 estaciones de servicio de la bandera YPF (el número exacto se reconcilia con el padrón oficial).
- **Flota heterogénea:** dos clases de camión cisterna para la última milla —rígido (~20.000 L) y semirremolque (~37.000 L)— con distinta capacidad y consumo.
- **Emisiones:** se estiman con el modelo **COPERT**, macroscópico, en función de velocidad promedio, categoría de vehículo y norma Euro.

### Datos a obtener

La adquisición y limpieza de datos es parte del proyecto. Las fuentes previstas son públicas:

| Dato | Fuente |
|---|---|
| Volumen mensual por estación y producto | *Precios y volúmenes EESS – Res. 1104/04*, Secretaría de Energía |
| Coordenadas y bandera de cada estación | *Precios en Surtidor – Res. 314/2016* (latitud/longitud, geojson) |
| Terminales de despacho georreferenciadas | *Terminales de despacho – Res. 1102/04* (SHP/CSV) |
| Distancias y tiempos por ruta | OSRM sobre la red vial de OpenStreetMap |
| Factores de emisión | COPERT (guía EMEP/EEA) |

Volúmenes y coordenadas provienen de datasets distintos y deben **cruzarse** por operador, dirección y localidad. Si el cruce resulta insuficiente, se prevé una **instancia sintética calibrada** con los totales reales, declarada como supuesto.

### Algoritmos genéticos

Se comparan tres algoritmos de la familia genética, con distinto grado de hibridación:

- **HGS (Hybrid Genetic Search)**, vía **pyvrp**: genético con *giant tour* + Split (decodificación factible por capacidad), operadores OX/SWAP\*/SREX y **educación por búsqueda local** (2-opt, Or-opt), lo que le permite escalar a miles de clientes.
- **NSGA-II** (Deb et al., 2002), vía **pymoo**: genético multiobjetivo de referencia, sin búsqueda local, para medir el aporte de la hibridación.
- **GA base**: permutación con operadores clásicos y decodificación por Split, como línea de base mínima.

El carácter bi-objetivo se resuelve con **ε-constraint**: se minimiza el VKT sujeto a que las emisiones no superen un umbral ε, barriendo ε para construir el frente de Pareto.

Se implementa además un **wrapper de búsqueda de hiperparámetros**: barre tamaño de población, tasas de cruce y mutación, presión selectiva, intensidad de búsqueda local e iteraciones, sobre múltiples semillas, y selecciona la configuración de mayor hipervolumen por instancia. Así la comparación entre algoritmos no depende de parámetros elegidos arbitrariamente.

**Objetivos:**

- Formular el problema HF-MD-G-VRP de última milla de YPF como un problema bi-objetivo (VKT, CO₂).
- Construir la instancia nacional a partir de datos públicos y, si hace falta, de una instancia sintética calibrada.
- Implementar el modelo del problema (decodificación factible + cálculo de emisiones).
- Implementar y comparar HGS, NSGA-II y un GA base.
- Construir el wrapper de tuning y ajustar los hiperparámetros de cada algoritmo.

**Alcance:** prueba de concepto **medible** sobre la cadena nacional de YPF. Ruteo **de un escalón** terminal→estación, modelo determinista, flota heterogénea de dos clases, ~16–20 terminales y ~1.500 estaciones; el abastecimiento refinería→terminal se trata como flujo. **No** se incluyen ruteo de dos escalones con sincronización, incertidumbre, tráfico dinámico, ventanas de tiempo complejas ni modelos microscópicos de emisiones.

**Limitaciones:** la conversión de volumen mensual a demanda por ventana de reposición es un supuesto; la composición y el consumo de la flota son supuestos; el suministro por terminal se modela de forma agregada; la cobertura de los datasets oficiales puede verse afectada por cambios regulatorios recientes; el modelo de emisiones es aproximado. Se asume que cada estación se abastece desde un único terminal, sin transferencias entre terminales.

**Forma de evaluación (métricas):**

- **Calidad multiobjetivo:** hipervolumen (HV) e IGD respecto de un frente de referencia; número de soluciones no dominadas.
- **Objetivos:** mejor VKT y mejor CO₂ alcanzados.
- **Eficiencia:** tiempo de ejecución y número de evaluaciones.
- **Estadística:** prueba de Mann-Whitney pareada por semilla sobre el HV.
- **Tuning:** mejora de HV atribuible al wrapper, por algoritmo.
- **Visualización:** frente de Pareto (VKT vs CO₂), mapa de rutas y boxplot de HV.

**Resultados esperados:** HGS debería producir frentes de Pareto de mayor calidad que NSGA-II y el GA base, y el wrapper mejorar el HV de los tres. El aporte es una evaluación reproducible del efecto de la hibridación genética y del ajuste de hiperparámetros sobre un problema verde a escala nacional.

## Justificación

El problema es NP-difícil, multiobjetivo y de gran escala: los métodos exactos son inviables y los genéticos sin búsqueda local no escalan. Combinada con búsqueda local (HGS), la familia genética alcanza el estado del arte para VRP a gran escala, y su disponibilidad en bibliotecas maduras (**pyvrp**, **pymoo**) permite concentrar el esfuerzo en la formulación y el ajuste de parámetros. Los datos públicos y el wrapper de tuning otorgan reproducibilidad y evitan conclusiones dependientes de parámetros arbitrarios.

## Listado de actividades a realizar

1. **Revisión bibliográfica y selección de algoritmos genéticos (HGS, NSGA-II, GA base) y definición de métricas.** [5 días]
2. **Adquisición y limpieza de datos públicos: volúmenes (Res. 1104/04), estaciones georreferenciadas (Res. 314/2016), terminales (Res. 1102/04), filtrado de bandera YPF y cruce volumen↔coordenadas.** [6 días]
3. **Construcción de la instancia: distancias por ruta (OSRM), demanda por estación y ventana de reposición, flota y suministro por terminal; fallback sintético calibrado si el cruce no alcanza.** [5 días]
4. **Implementación del modelo de emisiones COPERT y tests.** [4 días]
5. **Implementación del modelo bi-objetivo (decodificación factible + VKT + CO₂).** [5 días]
6. **Implementación de HGS (pyvrp) con ε-constraint.** [4 días]
7. **Implementación de NSGA-II (pymoo) y del GA base de referencia.** [4 días]
8. **Desarrollo del wrapper de búsqueda de hiperparámetros (multi-semilla, selección por HV).** [4 días]
9. **Protocolo experimental: 30 semillas, HV/IGD, Mann-Whitney, figuras.** [5 días]
10. **Redacción del informe final y reproducibilidad (`run_all.py`).** [6 días]

## Cronograma estimado de actividades (Gantt)

> Proyecto sin plazo fijo; se expresan duraciones y dependencias relativas.

```mermaid
gantt
    title Cronograma GVRPYPF (relativo)
    dateFormat  YYYY-MM-DD
    axisFormat  %d/%m
    section Preparación
    A1 Bibliografía y algoritmos      :a1, 2026-12-04, 5d
    A2 Datos públicos y cruce         :a2, after a1, 6d
    section Modelo
    A3 Instancia y demanda            :a3, after a2, 5d
    A4 Emisiones COPERT               :a4, after a3, 4d
    A5 Modelo bi-objetivo             :a5, after a4, 5d
    section Algoritmos
    A6 HGS + ε-constraint             :a6, after a5, 4d
    A7 NSGA-II + GA base              :a7, after a5, 4d
    A8 Wrapper de tuning              :a8, after a6, 4d
    section Experimentación
    A9 Protocolo y métricas           :a9, after a8, 5d
    section Cierre
    A10 Informe y reproducibilidad    :a10, after a9, 6d
```

## Bibliografía

- Asghari, M., Mirzapour Al-e-hashem, S. M. J. *Green vehicle routing problem: A state-of-the-art review.* Computers & Industrial Engineering, 2020. https://doi.org/10.1016/j.cie.2020.106912
- Kahalimoghadam, M., Thompson, R. G., Rajabifard, A. *Self-adaptive metaheuristic-based emissions reduction in a collaborative vehicle routing problem.* Sustainable Cities and Society, 110 (2024) 105577. https://doi.org/10.1016/j.scs.2024.105577
- Vidal, T. *Hybrid genetic search for the CVRP: Open-source implementation and SWAP\* neighborhood.* Computers & Operations Research, 140 (2022) 105643. https://doi.org/10.1016/j.cor.2021.105643
- Deb, K., Pratap, A., Agarwal, S., Meyarivan, T. *A fast and elitist multiobjective genetic algorithm: NSGA-II.* IEEE Transactions on Evolutionary Computation, 6(2), 2002. https://doi.org/10.1109/4235.996017
- Haimes, Y. Y., Lasdon, L. S., Wismer, D. A. *On a bicriterion formulation of the problems of integrated system identification and system optimization.* IEEE Transactions on Systems, Man, and Cybernetics, 1971. https://doi.org/10.1109/TSMC.1971.4308298
- Blank, J., Deb, K. *pymoo: Multi-objective optimization in Python.* IEEE Access, 8, 2020. https://doi.org/10.1109/ACCESS.2020.2990567
- European Environment Agency. *EMEP/EEA air pollutant emission inventory guidebook (COPERT).* https://www.eea.europa.eu/publications/emep-eea-guidebook
- pyvrp: open-source implementation of HGS for VRP. https://pyvrp.org
- Secretaría de Energía. *Precios y volúmenes EESS – Resolución 1104/04.* https://datos.gob.ar/dataset/precios-eess-resolucion-1104-04
- Secretaría de Energía. *Precios en Surtidor – Resolución 314/2016 (estaciones georreferenciadas).* https://datos.gob.ar/dataset/precios-en-surtidor
- Secretaría de Energía. *Terminales de despacho de combustibles líquidos – Resolución 1102/04.* https://datos.gob.ar/dataset/comercializacion-hidrocarburos-combustibles-liquidos-terminales-de-despacho
- Secretaría de Energía. *Padrón según Resolución 1104/2004.* https://datos.gob.ar/dataset/padron-1104
