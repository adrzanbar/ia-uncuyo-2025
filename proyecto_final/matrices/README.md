# Instance matrices

Builds directed distance and time matrices between the decision nodes of
the road network, plus an external depot node at the El Borbollón
disposal plant. Inputs come from `../data/` (network and demand
outputs); matrices and metadata land in `../data/`.

## Two graph layers

- **Service graph** (`osm_filtered.graphml`, network module): the
  streets that become tasks. Trunk/motorway carriageways are excluded
  here because a compactor does not collect door-to-door on them.
- **Travel graph** (this module): every drivable road, used for all
  routing between tasks and to/from the depot. Built by merging the
  Capital driving graph (`osm_driving.graphml`: all drivable roads in
  the department, trunk carriageways included as travel-only) with a
  wider-area download around the plant, so depot routes through Las
  Heras and neighboring streets are available too. Exclusion from the
  service graph never removes a road from travel.

## Run

```bash
pip install -r ../requirements.txt   # adds scipy
python3 build_matrices.py              # from this directory
```

The first run downloads the wider-area road graph through OSMnx
(cached under `../data/osm_cache/` afterwards). The download rectangle
(west −69.02, south −32.95, east −68.70, north −32.70) encloses the
Capital driving bounds and the plant point with margins of roughly
3 km west, 5 km south, 7 km east and 9 km north, so connecting roads
through Las Heras are included.

## Definitions

- **Matrix entries** are directed shortest paths on the travel graph
  between decision nodes. Distance uses arc length; time uses arc
  travel time (tagged `maxspeed` where present, otherwise the class
  defaults recorded in the network module). One-way streets are
  respected, including trunk carriageways as travel-only arcs.
- **Depot**: Planta El Borbollón (RP32, Las Heras), the disposal plant
  where trips unload. It sits outside the Capital network, so it is
  added as an external node snapped to its nearest graph node (offset
  recorded in the metadata). Trips are modelled as starting and
  ending at the plant; the legs between the plant and the overnight
  truck yard are outside the model (the model has no shifts or named
  vehicles).
- **Matrix layout**: shape `(n+1) x (n+1)` for `n` decision nodes.
  Indices `0..n-1` follow `nodes.csv` row order; index `n` is the
  depot. Values are kilometres and hours, float32; unreachable pairs
  are `inf`.

## Validation recorded in `instance_meta.json`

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
