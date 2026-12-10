# Instance generation

Three modules build the problem instance for Mendoza Capital from
public data, in order. Shared outputs live in `../../data/`.

| Module | Produces | Section |
|---|---|---|
| `fetch_osm.py`, `contract.py` | Road graphs, tasks, decision nodes | [Network](#network) |
| `fetch_inputs.py`, `allocate_demand.py` | Waste demand (kg/day) per task | [Demand](#demand) |
| `build_matrices.py` | Directed distance/time matrices, depot at El Borbollón | [Matrices](#matrices) |

Install shared dependencies once from this directory:
`pip install -r ../../requirements.txt`.

## Network

Builds the road graphs of Mendoza Capital from OpenStreetMap: the full
driving graph (every drivable road, for travelling between tasks), the
service graph (the highway classes a compactor services, for building
tasks), and contraction of degree-2 chains into tasks. The driving
graph retains every drivable road for travelling between tasks; the
service graph selects the classes that become tasks.

### Run

```bash
python3 fetch_osm.py    # download and filter
python3 contract.py     # contraction into tasks
```

`fetch_osm.py` queries the live OSM service through OSMnx and records
the query, the retrieval time, and the resulting counts in
`../../data/osm_meta.json`. `contract.py` reads the filtered graph
and writes the contracted graph plus the task and node tables.
`fetch_osm.py` also writes `../../data/osm_wide_driving.graphml`, which
`contract.py` reads to classify termini, so the two scripts run in
this order. OSMnx responses are cached in `../../data/osm_cache/`;
reruns reuse the cache.

### Definitions

- **Street**: one road segment between two endpoints. A pair of opposite
  directed arcs between the same endpoints is one street you can traverse
  both ways; a single directed arc is a one-way street. Parallel streets
  between the same endpoints remain separate streets.
- **Decision node**: a node where the number of incident streets differs
  from two — an intersection (three or more) or a street end (one).
- **Task**: a maximal chain of streets through degree-2 nodes, from one
  decision node to the next. Its length is the sum of its streets. A chain
  whose legal direction changes along the way is split at the change
  point, and that point becomes a decision node.

### Highway filter criteria

Included classes are motor roads where a compactor can circulate and
serve properties along the frontage or reach them by access roads:

- **Through and arterial roads**: `primary`, `secondary`, `tertiary`,
  `unclassified` — the road-importance hierarchy below motorway/trunk.
- **Local access roads**: `residential` (access to housing),
  `living_street` (low-speed residential streets), `service` (access
  roads and alleys to properties).
- **Link roads of the included classes** (`primary_link`,
  `secondary_link`, `tertiary_link`): slip/connector segments at
  junctions, kept for connectivity.

Excluded classes:

- **`motorway`, `motorway_link`**: restricted-access divided highways;
  the link roads carry the same restrictions. No stopping or property
  frontage for collection.
- **`trunk`, `trunk_link`**: in this network these are the one-way
  carriageways of RN40 and RP1 (58 arcs, 7.1 km in the recorded
  snapshot) — divided high-speed roads without door-to-door frontage.
  Parallel frontage streets are included under the classes above.
- **Non-motor classes** (footway, cycleway, path, pedestrian, track):
  already absent from the drivable download.

Class meanings follow the OpenStreetMap Wiki, "Key:highway"
(https://wiki.openstreetmap.org/wiki/Key:highway, accessed 2026-12-09):
motorway = restricted-access major divided highway, trunk = most
important roads that are not motorways, residential = roads serving
as access to housing, service = access roads to properties,
`*_link` = slip/connector roads to the corresponding class.

### Process

1. `fetch_osm.py` downloads the drivable network (`network_type="drive"`,
   simplified) for the place "Mendoza, Capital, Mendoza, Argentina" and
   saves it whole as the driving graph, with per-arc `length_m`,
   `speed_kmh`, and `time_h` (speed from the `maxspeed` tag where
   present, otherwise the class defaults in `DEFAULT_SPEED_KMH` — project
   assumptions). It also downloads the drivable network of a wider
   rectangle around the department (west −69.02, south −32.95,
   east −68.70, north −32.70) saved as `osm_wide_driving.graphml`, so
   streets continuing past the department boundary are represented
   when termini are classified in step 2. It then keeps the highway
   types listed in `HIGHWAY_FILTER` as the service graph, retaining
   every service street in those classes. A service fragment
   separated in the service graph by travel-only roads (e.g. a
   segment between trunk carriageways) remains a service street and
   is reached through the driving graph in the matrices module.
2. `contract.py` pairs opposite arcs into streets, walks maximal chains
   between decision nodes, and checks that every street lands in exactly
   one task and that total length is preserved. Service streets
   incident to a terminus of the merged drivable network (Capital
   driving graph plus wider-area graph; a node with no outgoing or no
   incoming drivable arc — a truck cannot both enter and leave it)
   are excluded from the tasks; those streets remain in the driving
   graphs for travelling, and the excluded nodes are recorded in the
   metadata.
   The check is recorded in `../../data/contract_meta.json`.

### Output files (`../../data/`)

| File | Contents |
|---|---|
| `osm_driving.graphml` | Full drivable directed graph of the department, with `length_m`, `speed_kmh`, `time_h`, `highway`, `oneway` per arc (travel layer) |
| `osm_wide_driving.graphml` | Drivable graph of the wider rectangle (department + plant surroundings), same attributes; used for terminus classification and depot routes |
| `osm_filtered.graphml` | Service graph: highway-filtered directed road graph, same attributes (task layer) |
| `osm_meta.json` | Source, retrieval time, query parameters, counts, node bounds |
| `osm_contracted.graphml` | Decision nodes and task arcs; a reverse arc is added for two-way tasks |
| `tasks.csv` | One row per task: `task_id, i, j, len_m, kg, dir` (`dir` 1 = one-way, 2 = two-way; `kg` written as 0.0) |
| `nodes.csv` | Decision nodes: `node_id, osm_id, lat, lon` |
| `contract_meta.json` | Street/task counts, total lengths in both graphs, direction counts, connectivity |

## Demand

Estimates waste generation per task from Censo 2022 population by census
radio and the monthly tonnage recorded for the city, and calibrates the
total to that tonnage. Inputs come from `../../data/` (task and node tables
from the network module); outputs land in `../../data/`.

### Run

```bash
python3 fetch_inputs.py      # radios, population, tonnage series
python3 allocate_demand.py   # allocation and calibration
```

### Definitions

- **Census radio**: the smallest enumeration unit of Censo 2022, coded
  with nine digits (province, department, fraction, radio). The 210
  radios of the Capital department tile the department.
- **Radio demand**: radio population multiplied by a per-capita
  generation rate in kg/day.
- **Task demand**: the share of a radio's demand corresponding to the
  street length of the task inside that radio. Within a radio, homes are
  taken as evenly spread along street frontage, so length is the share
  weights; density differences come from the radios' populations. A task
  crossing a radio boundary contributes its length in each radio it
  touches; the pieces add up to the task's demand. Street pieces outside
  every radio take the demand rate of the nearest radio.
- **Daily target**: mean daily tonnage over the reference period
  (January 2023 – December 2024, 731 days) from the monthly series.
- **Calibration**: one scale factor applied to all task demands so the
  total equals the daily target. The implied per-capita rate before
  scaling and the scale factor are recorded in the metadata.

### Sources

Recorded with retrieval time and counts in `../../data/demand_sources.json`:

| Input | Source |
|---|---|
| Radio polygons | INDEC GeoNode, layer `geonode:radios_censales2` (WFS), filtered to Mendoza / Capital |
| Population per radio | INDEC, Censo 2022 bases distributed by datos.gob.ar (`50-mendoza-2022.zip`), variable `PERSONA_P02` summed per radio |
| Monthly tonnage | Municipalidad de la Ciudad de Mendoza open data portal, CKAN dataset `residuos`, resource "Total Residuos 2025" |

### Output files (`../../data/`)

| File | Contents |
|---|---|
| `censo2022_radios_capital.geojson` | 210 radio polygons of Capital, EPSG:4326, with `cod_indec` |
| `censo2022_poblacion_capital.csv` | `cod_indec, population` per radio |
| `borbollon_mensual.csv` | `month, tonnes` monthly series as published |
| `demand_sources.json` | Source URLs, retrieval time, counts, code-set differences |
| `tasks_demand.csv` | `task_id, kg, radio_id` — demand per task and its principal radio |
| `demand_allocation.json` | Reference period and target, total population, implied per-capita rate, calibration factor and final total, allocation counts |

Radio 500071611 has enumerated population 0, so its 3 tasks carry
`kg = 0.0`. Radio 500071002 (1,137 residents) has 0 m of filtered
street pieces, so its implied share enters the calibrated total
through the scale factor. Both facts are recorded in
`demand_allocation.json`.

## Matrices

Builds directed distance and time matrices between the decision nodes of
the road network, plus an external depot node at the El Borbollón
disposal plant. Inputs come from `../../data/` (network and demand
outputs); matrices and metadata land in `../../data/`.

### Two graph layers

- **Service graph** (`osm_filtered.graphml`, network module): the
  streets that become tasks, selected by highway class (frontage
  classes a compactor services door-to-door).
- **Travel graph** (this module): every drivable road, used for all
  routing between tasks and to/from the depot. Built by merging the
  Capital driving graph (`osm_driving.graphml`: all drivable roads in
  the department, trunk carriageways present as travel arcs) with a
  wider-area download around the plant, so depot routes through Las
  Heras and neighboring streets are available too. Roads outside the
  service classes remain available here for travelling.

### Run

```bash
python3 build_matrices.py
```

The first run downloads the wider-area road graph through OSMnx
(cached under `../../data/osm_cache/` afterwards). The download rectangle
(west −69.02, south −32.95, east −68.70, north −32.70) encloses the
Capital driving bounds and the plant point with margins of roughly
3 km west, 5 km south, 7 km east and 9 km north, so connecting roads
through Las Heras are included.

### Definitions

- **Matrix entries** are directed shortest paths on the travel graph
  between decision nodes. Distance uses arc length; time uses arc
  travel time (tagged `maxspeed` where present, otherwise the class
  defaults recorded in the network module). One-way streets are
  respected, including trunk carriageways as travel-only arcs.
- **Depot**: Planta El Borbollón (RP32, Las Heras), the disposal plant
  where trips unload. It sits outside the Capital network, so it is
  added as an external node snapped to its nearest graph node (offset
  recorded in the metadata). A trip starts and ends at the plant, its
  unloading point; the represented legs run plant → collection →
  plant, with vehicle identity and shifts outside the model's scope.
- **Matrix layout**: shape `(n+1) x (n+1)` for `n` decision nodes.
  Indices `0..n-1` follow `nodes.csv` row order; index `n` is the
  depot. Values are kilometres and hours, float32; unreachable pairs
  are `inf`.

### Validation recorded in `instance_meta.json`

- Unreachable directed pairs and their share; pairs reachable in
  exactly one direction; asymmetry over mutually reachable pairs.
- Depot reachability in both directions, with the lists of decision
  nodes that cannot be reached from the depot or cannot reach it
  on the travel graph.
- Non-directionality error: directed distances against shortest paths
  on the underlying undirected travel graph — share and size of the
  underestimation an undirected matrix would commit, and pairs that
  are unreachable directed but finite undirected.
- Implied speeds (distance matrix over time matrix) as a coherence
  check between the two matrices.
- Instance totals: service kilometres, demand kilograms from the
  demand module, capacity, and minimum trips by capacity.

## Emissions

`../emissions.py` models fuel consumption and CO₂ for any leg or trip
on this instance. Run it from `code/` (`python3 emissions.py`): it
prints the derived coefficients and runs the monotonicity and validity
checks.

- **Regimes**: arc speed at or below 10 km/h is the collection regime
  (stop-and-go service); above it is the circulation regime.
  Representative speeds are 6 km/h (collection) and 35 km/h
  (circulation, the instance's median implied speed).
- **Fuel rate**: linear in transported load within each regime.
  Coefficients (L/km, empty / half / full) are derived from the COPERT
  Tier 3 energy-consumption function for rigid 14–20 t diesel trucks
  (Euro V, SCR, flat slope) at the representative speeds, with the
  COPERT load spread around half load (empty ×0.869, full ×1.133):
  collection 0.574 / 0.661 / 0.749; circulation 0.225 / 0.259 / 0.294.
  Conversion chain: MJ/km ÷ 42.7 MJ/kg ÷ 0.835 kg/L; CO₂ at
  3.180 kg per kg of diesel (2.655 kg/L).
- **Leg integration**: load grows linearly along a service leg, so its
  mean load is load-before + gained/2; travel legs keep a constant
  load, and the return leg to the plant carries the accumulated load.
- **Validity**: COPERT function range 5–75 km/h; loads 0–7,000 kg
  (assumed compactor capacity).

Sources: EMEP/EEA Emission Inventory Guidebook 2023, chapter
1.A.3.b.i–iv Road transport (equation 25, Tier 1 diesel carbon factor
3.180 kg/kg, Tier 2 fuel/energy table), and its Appendix 4 emission
factor dataset (HOT_EMISSIONS_PARAMETERS, rigid 14–20 t diesel EC
rows):
https://copert.emisia.com/wp-content/uploads/2025/10/1.A.3.b.i-iv-Road-transport-2025.pdf
and https://www.eea.europa.eu/en/analysis/publications/emep-eea-guidebook-2023/part-b-sectoral-guidance-chapters/1-energy/1-a-combustion/1-a-3-b-i-1
(accessed 2026-12-10).

## Encoding

`../encoding.py` represents a complete solution as one vector of
values in [0, 1]: order keys for the giant tour and trip-fraction
keys for the cuts. Run it from `code/` (`python3 encoding.py`) for
the built-in checks on this instance.

- **Order**: sorting the order keys gives the giant tour. Any order
  keys produce some tour, so crossover and mutation on the keys stay
  inside the representation.
- **Trip cuts**: trip *k* takes `1 + floor(frac[k] · L)` arcs, where
  `L` is the longest capacity-feasible prefix of the remaining tour.
  Every vector therefore decodes to capacity-feasible trips — the
  encoding carries validity by construction, with no repair step and
  no decoder-side cost criterion. The fraction vector has `n − 1`
  entries, one per potential trip except the last (which starts with
  one arc remaining). Fraction entries past the trips a decoding
  uses are inactive; canonization rewrites them to 1.0 (fill the
  longest feasible prefix if a later cut wakes them), so inactive
  genes carry a default instead of drifting.
- **Orientations**: fitted per trip by a two-state DP that first
  minimises unreachable directed legs, then deadhead distance;
  one-way tasks keep their legal direction.
- **Evaluation**: trips are costed leg by leg with the emission
  model (loaded return to the plant included). Directed legs with no
  route in the travel matrix are counted and penalised in both
  objectives.

## Solver layer (A7)

`../problem.py` wraps the encoding as a pymoo problem: one real
vector in [0, 1]^L, objectives (VKT, CO₂), with canonization as the
mating repair step (unused fraction genes set to 1.0 on every
offspring). `../algorithms.py` builds the five comparison algorithms
(NSGA-II, SPEA2, MOEA/D, SMS-EMOA, AGE-MOEA-II) on that encoding with
pymoo's standard real-coded sampling, SBX crossover, and polynomial
mutation — no custom genetic operators. `python3 problem.py` runs a
short NSGA-II smoke run.
