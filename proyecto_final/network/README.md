# Road network

Builds the road graph of Mendoza Capital from OpenStreetMap: download,
filter by highway type, and contraction of degree-2 chains into tasks.
Outputs land in `../data/`.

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

## Process

1. `fetch_osm.py` downloads the drivable network (`network_type="drive"`,
   simplified) for the place "Mendoza, Capital, Mendoza, Argentina",
   keeps the highway types listed in `HIGHWAY_FILTER`, and keeps the
   largest weakly connected component.
2. `contract.py` pairs opposite arcs into streets, walks maximal chains
   between decision nodes, and checks that every street lands in exactly
   one task and that total length is preserved. The check is recorded in
   `../data/contract_meta.json`.

## Output files (`../data/`)

| File | Contents |
|---|---|
| `osm_filtered.graphml` | Filtered directed road graph, with `length_m`, `speed_kmh`, `time_h`, `highway`, `oneway` per arc |
| `osm_meta.json` | Source, retrieval time, query parameters, counts, node bounds |
| `osm_contracted.graphml` | Decision nodes and task arcs; a reverse arc is added for two-way tasks |
| `tasks.csv` | One row per task: `task_id, i, j, len_m, kg, dir` (`dir` 1 = one-way, 2 = two-way; `kg` written as 0.0) |
| `nodes.csv` | Decision nodes: `node_id, osm_id, lat, lon` |
| `contract_meta.json` | Street/task counts, total lengths in both graphs, direction counts, connectivity |
