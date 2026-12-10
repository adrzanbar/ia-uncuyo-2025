#!/usr/bin/env python3
"""
Distance and time matrices between decision nodes, with an external
depot node for the El Borbollón disposal plant.

Two graph layers from the network module:
- service graph (filtered streets): defines the tasks and decision nodes;
- travel graph (every drivable road): routes trucks between tasks and
  to/from the depot. Travel uses a wider-area download merged with the
  Capital driving graph; trunk carriageways and roads just outside the
  department carry travel arcs here, while service tasks come only
  from the service graph.

Matrix layout: indices 0..n-1 follow nodes.csv row order; index n is
the depot. Outputs (../../data/): dist.npy, time.npy, instance_meta.json
"""

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

DATA_DIR = Path(__file__).parent.parent.parent / "data"
DRIVING_PATH = DATA_DIR / "osm_driving.graphml"
NODES_CSV = DATA_DIR / "nodes.csv"
TASKS_CSV = DATA_DIR / "tasks.csv"
TASKS_DEMAND_CSV = DATA_DIR / "tasks_demand.csv"
DIST_NPY = DATA_DIR / "dist.npy"
TIME_NPY = DATA_DIR / "time.npy"
META_JSON = DATA_DIR / "instance_meta.json"

CAPACITY_KG = 7000.0  # assumed compactor capacity (project hypothesis)

# El Borbollón disposal plant (OSM amenity, RP32, Las Heras).
DEPOT_NAME = "Planta El Borbollón"
DEPOT_LAT = -32.7816018
DEPOT_LON = -68.7790090

# Wider-area download rectangle enclosing the Capital driving bounds
# (west -68.988, south -32.906, east -68.816, north -32.861) and the
# plant (-32.782, -68.779), with margins of roughly 3 km west, 5 km
# south, 7 km east and 9 km north so connecting roads are included.
EXTERNAL_BBOX = (-69.02, -32.95, -68.70, -32.70)  # west, south, east, north
SNAP_SPEED_KMH = 30.0  # assumed speed for the plant-to-snap-node remainder

SPEED_KMH_BY_HIGHWAY = {
    "motorway": 90, "motorway_link": 50,
    "trunk": 60, "trunk_link": 50,
    "primary": 50, "primary_link": 40,
    "secondary": 40, "secondary_link": 30,
    "tertiary": 30, "tertiary_link": 25,
    "residential": 20, "unclassified": 20, "unclassified_link": 20,
    "service": 15, "living_street": 10,
}


def haversine_m(lat1, lon1, lat2, lon2):
    radius = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def edge_weights(G, length_attr, time_attr=None):
    """
    Parallel-arc minima per node pair, separately for length and time.

    Returns (index, best_length, best_time): dicts (i, j) -> metres and
    (i, j) -> hours. Node keys are strings (OSM ids).
    """
    index = {str(node): i for i, node in enumerate(G.nodes())}
    best_length = {}
    best_time = {}
    for u, v, _k, data in G.edges(keys=True, data=True):
        i, j = index[str(u)], index[str(v)]
        length_m = float(data[length_attr])
        if time_attr is not None:
            time_h = float(data[time_attr])
        else:
            highway = str(data.get("highway", "")).split(";")[0]
            speed = SPEED_KMH_BY_HIGHWAY.get(highway, 20)
            time_h = (length_m / 1000.0) / speed
        if (i, j) not in best_length or length_m < best_length[(i, j)]:
            best_length[(i, j)] = length_m
        if (i, j) not in best_time or time_h < best_time[(i, j)]:
            best_time[(i, j)] = time_h
    return index, best_length, best_time


def csr_from_best(n_nodes, best):
    rows, cols, vals = [], [], []
    for (i, j), value in best.items():
        rows.append(i)
        cols.append(j)
        vals.append(value)
    return csr_matrix((vals, (rows, cols)), shape=(n_nodes, n_nodes))


def undirected_best(best_length):
    """Symmetrised edge minima: undirected weight per node pair."""
    undirected = {}
    for (i, j), length_m in best_length.items():
        key = (min(i, j), max(i, j))
        if key not in undirected or length_m < undirected[key]:
            undirected[key] = length_m
    return undirected


def merge_tables(index_a, best_a, index_b, best_b):
    """Merge two (index, best) tables over the union of nodes (by OSM id)."""
    merged_index = dict(index_a)
    next_index = len(merged_index)
    remap_b = {}
    for node, i in index_b.items():
        if node in merged_index:
            remap_b[i] = merged_index[node]
        else:
            merged_index[node] = next_index
            remap_b[i] = next_index
            next_index += 1
    merged = dict(best_a)
    for (i, j), value in best_b.items():
        key = (remap_b[i], remap_b[j])
        if key not in merged or value < merged[key]:
            merged[key] = value
    return merged_index, merged


def download_external_graph(bbox):
    import osmnx as ox

    ox.settings.use_cache = True
    ox.settings.cache_folder = str(DATA_DIR / "osm_cache")
    graph = ox.graph_from_bbox(bbox, network_type="drive", simplify=True)
    return graph, ox.__version__


def main():
    print(f"Loading driving graph {DRIVING_PATH}...")
    driving = nx.read_graphml(DRIVING_PATH)
    nodes_df = pd.read_csv(NODES_CSV, dtype={"osm_id": str})
    decision_osm = nodes_df.osm_id.tolist()
    n = len(decision_osm)
    depot_index = n

    index, best_len, best_time = edge_weights(driving, "length_m", "time_h")
    missing = [osm for osm in decision_osm if osm not in index]
    assert not missing, f"decision nodes missing from driving graph: {missing[:5]}"

    bbox = EXTERNAL_BBOX

    print(f"Downloading wider-area travel graph for bbox {bbox}...")
    external, osmnx_version = download_external_graph(bbox)
    ext_index, ext_best_len, ext_best_time = edge_weights(external, "length")
    merged_index, merged_len = merge_tables(index, best_len, ext_index, ext_best_len)
    merged_index, merged_time = merge_tables(
        merged_index, dict(best_time), ext_index, ext_best_time)
    n_merged = len(merged_index)
    print(f"Travel graph: {n_merged} nodes")

    len_adj = csr_from_best(n_merged, merged_len)
    len_adj.data = len_adj.data / 1000.0  # metres -> km
    time_adj = csr_from_best(n_merged, merged_time)

    decision_merged_idx = [merged_index[osm] for osm in decision_osm]

    print(f"Dijkstra from {n} decision sources on the travel graph...")
    dist_full = dijkstra(len_adj, directed=True, indices=decision_merged_idx)
    time_full = dijkstra(time_adj, directed=True, indices=decision_merged_idx)
    dist_decision = dist_full[:, decision_merged_idx].astype(np.float64)
    time_decision = time_full[:, decision_merged_idx].astype(np.float64)

    # Undirected shortest paths on the travel graph (non-directionality error).
    undir = undirected_best(merged_len)
    rows, cols, vals = [], [], []
    for (i, j), length_m in undir.items():
        rows += [i, j]
        cols += [j, i]
        vals += [length_m / 1000.0, length_m / 1000.0]
    undir_adj = csr_matrix((vals, (rows, cols)), shape=(n_merged, n_merged))
    undir_full = dijkstra(undir_adj, directed=True, indices=decision_merged_idx)
    dist_undirected = undir_full[:, decision_merged_idx].astype(np.float64)

    # Depot: snap the plant to its nearest node in the wider graph.
    snap_node, snap_data = min(
        external.nodes(data=True),
        key=lambda nd: haversine_m(DEPOT_LAT, DEPOT_LON,
                                   float(nd[1]["y"]), float(nd[1]["x"])))
    snap_dist_m = haversine_m(DEPOT_LAT, DEPOT_LON,
                              float(snap_data["y"]), float(snap_data["x"]))
    snap_merged = merged_index[str(snap_node)]

    depot_out_len = dijkstra(len_adj, directed=True, indices=[snap_merged])[0]
    depot_in_len = dijkstra(len_adj.T.tocsr(), directed=True, indices=[snap_merged])[0]
    depot_out_time = dijkstra(time_adj, directed=True, indices=[snap_merged])[0]
    depot_in_time = dijkstra(time_adj.T.tocsr(), directed=True, indices=[snap_merged])[0]
    snap_offset_km = snap_dist_m / 1000.0
    snap_offset_h = snap_offset_km / SNAP_SPEED_KMH

    size = n + 1
    dist = np.full((size, size), np.inf, dtype=np.float32)
    time = np.full((size, size), np.inf, dtype=np.float32)
    dist[:n, :n] = dist_decision
    time[:n, :n] = time_decision
    dist[depot_index, :n] = depot_out_len[decision_merged_idx] + snap_offset_km
    dist[:n, depot_index] = depot_in_len[decision_merged_idx] + snap_offset_km
    time[depot_index, :n] = depot_out_time[decision_merged_idx] + snap_offset_h
    time[:n, depot_index] = depot_in_time[decision_merged_idx] + snap_offset_h
    dist[depot_index, depot_index] = 0.0
    time[depot_index, depot_index] = 0.0

    stats = compute_stats(dist_decision, dist_undirected, time_decision,
                          dist, time, depot_index)
    stats["depot_unreachable_from"] = [
        int(nodes_df.node_id[i]) for i in range(n)
        if not np.isfinite(dist[depot_index, i])]
    stats["depot_unreachable_to"] = [
        int(nodes_df.node_id[i]) for i in range(n)
        if not np.isfinite(dist[i, depot_index])]

    tasks_df = pd.read_csv(TASKS_CSV)
    demand_df = pd.read_csv(TASKS_DEMAND_CSV)
    total_demand = float(demand_df.kg.sum())

    metadata = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "matrix_layout": {
            "indices_0_to_n-1": "decision nodes in nodes.csv row order",
            "index_n": "depot (external node)",
            "shape": list(dist.shape),
            "dtype": str(dist.dtype),
        },
        "graphs": {
            "service_graph": "osm_filtered.graphml (network module, task streets)",
            "travel_graph": "osm_driving.graphml merged with wider-area "
                            "download (all drivable roads; used for every "
                            "matrix entry)",
            "travel_nodes": n_merged,
            "travel_bbox_west_south_east_north": list(bbox),
            "external_osmnx_version": osmnx_version,
        },
        "depot": {
            "name": DEPOT_NAME,
            "lat": DEPOT_LAT,
            "lon": DEPOT_LON,
            "index": depot_index,
            "snap_node_osm_id": str(snap_node),
            "snap_offset_m": snap_dist_m,
        },
        "instance": {
            "n_decision_nodes": n,
            "n_tasks": int(len(tasks_df)),
            "total_service_km": float(tasks_df.len_m.sum() / 1000.0),
            "total_demand_kg": total_demand,
            "capacity_kg": CAPACITY_KG,
            "minimum_trips_by_capacity": int(np.ceil(total_demand / CAPACITY_KG)),
        },
        "validation": stats,
    }

    np.save(DIST_NPY, dist)
    np.save(TIME_NPY, time)
    with open(META_JSON, "w") as fh:
        json.dump(metadata, fh, indent=2)
    print(json.dumps(metadata, indent=2))
    print(f"Saved {DIST_NPY}, {TIME_NPY}, {META_JSON}")


def compute_stats(directed_km, undirected_km, time_h, dist, time, depot_index):
    n = directed_km.shape[0]
    finite = np.isfinite(directed_km)
    both_dirs = finite & finite.T
    one_way_only = finite ^ finite.T

    iu = np.triu_indices(n, k=1)
    mutual = both_dirs[iu]
    asym = np.abs(directed_km[iu] - directed_km.T[iu])[mutual]

    underestimation = (directed_km - undirected_km)[finite]
    rel_under = underestimation / directed_km[finite]
    unreachable_but_undirected = (~finite) & np.isfinite(undirected_km)

    depot_out = dist[depot_index, :depot_index]
    depot_in = dist[:depot_index, depot_index]
    with np.errstate(invalid="ignore", divide="ignore"):
        implied_speed = np.where(
            np.isfinite(directed_km) & (time_h > 0),
            directed_km / np.where(time_h == 0, np.nan, time_h), np.nan)

    def percentiles(values):
        values = values[np.isfinite(values)]
        if len(values) == 0:
            return {}
        return {
            "mean": float(np.mean(values)),
            "p50": float(np.percentile(values, 50)),
            "p95": float(np.percentile(values, 95)),
            "max": float(np.max(values)),
        }

    return {
        "unreachable_pairs": int((~finite).sum()),
        "unreachable_share": float((~finite).mean()),
        "one_way_only_pairs": int(one_way_only.sum()),
        "mutually_reachable_pairs": int(mutual.sum()),
        "asymmetry_km": percentiles(asym),
        "undirected_underestimation_km": percentiles(underestimation),
        "undirected_underestimation_relative": percentiles(rel_under),
        "pairs_unreachable_directed_but_finite_undirected": int(
            unreachable_but_undirected.sum()),
        "depot_reachable_out": int(np.isfinite(depot_out).sum()),
        "depot_reachable_in": int(np.isfinite(depot_in).sum()),
        "depot_distance_km": {
            **percentiles(depot_out[np.isfinite(depot_out)]),
            "min": float(np.nanmin(depot_out)) if np.isfinite(depot_out).any() else None,
        },
        "implied_speed_kmh_on_finite_pairs": percentiles(implied_speed),
    }


if __name__ == "__main__":
    main()
