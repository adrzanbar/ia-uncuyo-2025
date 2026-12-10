# Road network

Builds the road graphs of Mendoza Capital from OpenStreetMap: the full
driving graph (every drivable road, for travelling between tasks), the
service graph (the highway classes a compactor services, for building
tasks), and contraction of degree-2 chains into tasks. Exclusion from
the service graph never removes a road from driving. Outputs land in
`../data/`.

## Run

```bash
pip install -r ../requirements.txt
python3 fetch_osm.py    # download and filter
python3 contract.py     # contraction into tasks
```

Run both from this directory. `fetch_osm.py` queries the live OSM service
through OSMnx and records the query, the retrieval time, and the resulting
counts in `../data/osm_meta.json`. `contract.py` reads the filtered graph
and writes the contracted graph plus the task and node tables.

## Definitions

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

## Highway filter criteria

Included classes are motor roads where a compactor can circulate and
serve properties along the frontage or reach them by access roads
(OSMnx already restricts the download to drivable ways):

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

## Process

1. `fetch_osm.py` downloads the drivable network (`network_type="drive"`,
   simplified) for the place "Mendoza, Capital, Mendoza, Argentina" and
   saves it whole as the driving graph, with per-arc `length_m`,
   `speed_kmh`, and `time_h` (speed from the `maxspeed` tag where
   present, otherwise the class defaults in `DEFAULT_SPEED_KMH` — project
   assumptions). It then keeps the highway types listed in
   `HIGHWAY_FILTER` as the service graph. No connectivity pruning is
   applied to the service graph: a fragment separated only by travel
   roads (e.g. a segment between trunk carriageways) is still reachable
   on the driving graph, so reachability is assessed there, not here.
2. `contract.py` pairs opposite arcs into streets, walks maximal chains
   between decision nodes, and checks that every street lands in exactly
   one task and that total length is preserved. The check is recorded in
   `../data/contract_meta.json`.

## Output files (`../data/`)

| File | Contents |
|---|---|
| `osm_driving.graphml` | Full drivable directed graph of the department, with `length_m`, `speed_kmh`, `time_h`, `highway`, `oneway` per arc (travel layer) |
| `osm_filtered.graphml` | Service graph: highway-filtered directed road graph, same attributes (task layer) |
| `osm_meta.json` | Source, retrieval time, query parameters, counts, node bounds |
| `osm_contracted.graphml` | Decision nodes and task arcs; a reverse arc is added for two-way tasks |
| `tasks.csv` | One row per task: `task_id, i, j, len_m, kg, dir` (`dir` 1 = one-way, 2 = two-way; `kg` written as 0.0) |
| `nodes.csv` | Decision nodes: `node_id, osm_id, lat, lon` |
| `contract_meta.json` | Street/task counts, total lengths in both graphs, direction counts, connectivity |
