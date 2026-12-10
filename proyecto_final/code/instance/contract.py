#!/usr/bin/env python3
"""
Contract degree-2 chains of the filtered road graph into tasks.

A street is one undirected road segment: a pair of opposite directed arcs
between the same endpoints, or a single directed arc. Parallel streets
between the same endpoints stay separate streets. A maximal chain of
streets through degree-2 nodes becomes one task between decision nodes
(intersections and endpoints, degree != 2). Length is summed over the
streets of the chain, so total length is preserved by construction.
"""

import json
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx
import pandas as pd

DATA_DIR = Path(__file__).parent.parent.parent / "data"
OSM_FILTERED_PATH = DATA_DIR / "osm_filtered.graphml"
OSM_CONTRACTED_PATH = DATA_DIR / "osm_contracted.graphml"
TASKS_CSV = DATA_DIR / "tasks.csv"
NODES_CSV = DATA_DIR / "nodes.csv"
CONTRACT_META_PATH = DATA_DIR / "contract_meta.json"
DRIVING_PATH = DATA_DIR / "osm_driving.graphml"
WIDE_DRIVING_PATH = DATA_DIR / "osm_wide_driving.graphml"

MATCH_TOLERANCE_M = 1.0


def load_graph(path):
    """Load GraphML. Node IDs become 0..N-1; the OSM ID is kept as 'osmid'."""
    G = nx.read_graphml(path)
    for n, data in G.nodes(data=True):
        data["osmid"] = n
    mapping = {n: i for i, n in enumerate(G.nodes())}
    return nx.relabel_nodes(G, mapping)


def build_streets(G):
    """
    Pair opposite directed arcs into streets.

    Returns a list of streets, each a dict with endpoints (u, v), length_m,
    highway, and the set of legal traversal directions containing 'uv'
    (u -> v) and/or 'vu' (v -> u). Self-loops pair identical arcs; a single
    one-way loop stays a one-direction street.
    """
    directed = defaultdict(lambda: {"ab": [], "ba": []})
    for u, v, _k, data in G.edges(keys=True, data=True):
        if u == v:
            directed[(u, v)]["ab"].append(data)
            continue
        a, b = (u, v) if u < v else (v, u)
        side = "ab" if (u, v) == (a, b) else "ba"
        directed[(a, b)][side].append(data)

    streets = []
    for (a, b), sides in directed.items():
        ab, ba = sides["ab"], sides["ba"]
        if a == b:
            # Loop arcs: identical arcs describe the same loop street.
            pool = list(ab)
            while pool:
                first = pool.pop(0)
                partner = None
                for i, other in enumerate(pool):
                    if (abs(float(other.get("length_m", 0)) - float(first.get("length_m", 0))) <= MATCH_TOLERANCE_M
                            and other.get("highway") == first.get("highway")):
                        partner = i
                        break
                if partner is not None:
                    pool.pop(partner)
                    legal = {"uv", "vu"}
                else:
                    legal = {"uv"}
                streets.append({
                    "u": a, "v": b,
                    "length_m": float(first.get("length_m", 0)),
                    "highway": first.get("highway", "unknown"),
                    "legal": legal,
                })
            continue

        # Pair opposite arcs with the closest lengths into two-way streets;
        # leftovers are one-way streets.
        pool_a, pool_b = list(ab), list(ba)
        while pool_a and pool_b:
            best = min(
                (abs(float(x.get("length_m", 0)) - float(y.get("length_m", 0))), i, j)
                for i, x in enumerate(pool_a) for j, y in enumerate(pool_b)
            )
            diff, i, j = best
            if diff > MATCH_TOLERANCE_M:
                break
            x = pool_a.pop(i)
            pool_b.pop(j)
            streets.append({
                "u": a, "v": b,
                "length_m": float(x.get("length_m", 0)),
                "highway": x.get("highway", "unknown"),
                "legal": {"uv", "vu"},
            })
        for x in pool_a:
            streets.append({"u": a, "v": b, "length_m": float(x.get("length_m", 0)),
                            "highway": x.get("highway", "unknown"), "legal": {"uv"}})
        for y in pool_b:
            streets.append({"u": a, "v": b, "length_m": float(y.get("length_m", 0)),
                            "highway": y.get("highway", "unknown"), "legal": {"vu"}})

    for sid, street in enumerate(streets):
        street["id"] = sid
    return streets


def street_multigraph(streets):
    """Undirected multigraph whose edges are the streets."""
    SG = nx.MultiGraph()
    for s in streets:
        SG.add_edge(s["u"], s["v"], key=s["id"], length_m=s["length_m"],
                    highway=s["highway"], legal=",".join(sorted(s["legal"])))
    return SG


def contract_chains(streets):
    """
    Walk maximal chains through degree-2 nodes.

    Returns (tasks, decision_nodes). Every street ends up in exactly one
    task; a street between two decision nodes is a task on its own.
    """
    SG = street_multigraph(streets)
    decision = {n for n in SG.nodes() if SG.degree(n) != 2}
    by_id = {s["id"]: s for s in streets}

    def other_street(node, used_id):
        for _u, _v, _key, _data in SG.edges(node, keys=True, data=True):
            if _key != used_id:
                return _key
        return None

    def walk(start_node, first_id):
        """Chain from start_node through first_id to the next decision node."""
        chain = [first_id]
        node = _other_end(by_id[first_id], start_node)
        while node not in decision:
            nxt = other_street(node, chain[-1])
            if nxt is None or nxt in chain:
                break
            chain.append(nxt)
            node = _other_end(by_id[nxt], node)
        return chain, node

    tasks = []
    used = set()

    extra_decision = set()

    def emit(chain, start, end):
        for sid in chain:
            used.add(sid)
        subtasks, split_nodes = _tasks_from_chain(chain, by_id, start)
        tasks.extend(subtasks)
        extra_decision.update(split_nodes)

    # Chains start at a decision node.
    for s in streets:
        if s["id"] in used:
            continue
        if s["u"] in decision:
            chain, end = walk(s["u"], s["id"])
            emit(chain, s["u"], end)
        elif s["v"] in decision:
            chain, end = walk(s["v"], s["id"])
            emit(chain, s["v"], end)

    # Streets still unused form pure degree-2 cycles (no decision node).
    for s in streets:
        if s["id"] in used:
            continue
        chain, _end = _walk_cycle(s, by_id, used)
        emit(chain, s["u"], s["u"])

    assert used == set(by_id), f"streets not covered: {sorted(set(by_id) - used)}"
    return tasks, decision | extra_decision


def _other_end(street, node):
    return street["v"] if node == street["u"] else street["u"]


def _walk_cycle(first_street, by_id, used):
    """Walk a degree-2 cycle from first_street['u'] back to itself."""
    if first_street["u"] == first_street["v"]:
        return [first_street["id"]], first_street["u"]
    chain = [first_street["id"]]
    node = first_street["v"]
    while node != first_street["u"]:
        nxt = None
        for sid, s in by_id.items():
            if sid != chain[-1] and sid not in used and node in (s["u"], s["v"]):
                nxt = sid
                break
        if nxt is None or nxt in chain:
            break
        chain.append(nxt)
        node = _other_end(by_id[nxt], node)
    return chain, node


def _tasks_from_chain(chain_ids, by_id, start):
    """
    Tasks for one chain, split where the legal direction changes.

    Walks the chain recording, per street, whether traversal is legal in
    the walk direction and against it. A segment that stays legal in at
    least one direction becomes one task; when a street would make a
    segment illegal in both directions, the segment closes before it and
    the shared node becomes a decision node of its own.

    Returns (tasks, split_nodes).
    """
    nodes = [start]
    steps = []  # (forward_legal, backward_legal) per street, walk direction
    node = start
    for sid in chain_ids:
        s = by_id[sid]
        if s["u"] == s["v"]:
            steps.append(("uv" in s["legal"], "vu" in s["legal"]))
            nodes.append(node)
        elif node == s["u"]:
            steps.append(("uv" in s["legal"], "vu" in s["legal"]))
            node = s["v"]
            nodes.append(node)
        else:
            steps.append(("vu" in s["legal"], "uv" in s["legal"]))
            node = s["u"]
            nodes.append(node)

    tasks = []
    split_nodes = set()

    def emit(seg_start, seg_end):
        """One task for steps[seg_start:seg_end], nodes[seg_start]..nodes[seg_end]."""
        seg = steps[seg_start:seg_end]
        can_forward = all(f for f, _b in seg)
        can_backward = all(b for _f, b in seg)
        length = sum(by_id[chain_ids[k]]["length_m"] for k in range(seg_start, seg_end))
        highway = Counter(by_id[chain_ids[k]]["highway"] for k in range(seg_start, seg_end)).most_common(1)[0][0]
        a, b = nodes[seg_start], nodes[seg_end]
        if can_forward and can_backward:
            dir_code, i, j = 2, a, b
        elif can_forward:
            dir_code, i, j = 1, a, b
        else:
            dir_code, i, j = 1, b, a
        tasks.append({"i": i, "j": j, "len_m": round(length, 1), "kg": 0.0,
                      "dir": dir_code, "highway": highway})

    seg_start = 0
    can_forward = can_backward = True
    for idx, (fwd, bwd) in enumerate(steps):
        if (can_forward and fwd) or (can_backward and bwd):
            can_forward = can_forward and fwd
            can_backward = can_backward and bwd
        else:
            emit(seg_start, idx)
            split_nodes.add(nodes[idx])
            seg_start = idx
            can_forward, can_backward = fwd, bwd
    emit(seg_start, len(steps))
    return tasks, split_nodes


def build_contracted_graph(G, tasks, decision_nodes):
    """Contracted MultiDiGraph: decision nodes, one required arc per task."""
    GC = nx.MultiDiGraph()
    for n in decision_nodes:
        data = G.nodes[n]
        GC.add_node(n, osm_id=str(data.get("osmid", n)),
                    lat=float(data.get("y", 0)), lon=float(data.get("x", 0)))
    for tid, task in enumerate(tasks):
        GC.add_edge(task["i"], task["j"], task_id=tid, length_m=task["len_m"],
                    time_h=task["len_m"] / 1000 / 6.0, kg=task["kg"],
                    dir=task["dir"], highway=task["highway"], required=True)
        if task["dir"] == 2 and task["i"] != task["j"]:
            GC.add_edge(task["j"], task["i"], task_id=tid, length_m=task["len_m"],
                        time_h=task["len_m"] / 1000 / 6.0, kg=0,
                        dir=task["dir"], highway=task["highway"], required=False)
    return GC


def save_tasks_csv(tasks, path):
    df = pd.DataFrame(tasks)
    df.insert(0, "task_id", range(len(df)))
    df = df.drop(columns=["highway"])
    df.to_csv(path, index=False)
    print(f"Saved {len(df)} tasks to {path}")


def save_nodes_csv(GC, path):
    rows = [{"node_id": n, "osm_id": d["osm_id"], "lat": d["lat"], "lon": d["lon"]}
            for n, d in GC.nodes(data=True)]
    pd.DataFrame(rows).sort_values("node_id").to_csv(path, index=False)
    print(f"Saved {len(rows)} nodes to {path}")


def verify(streets, tasks, GC, excluded_tasks=(), excluded_osm_ids=()):
    """Length and connectivity preservation, recorded as metadata."""
    streets_km = sum(s["length_m"] for s in streets) / 1000
    tasks_km = sum(t["len_m"] for t in tasks) / 1000
    excluded_km = sum(t["len_m"] for t in excluded_tasks) / 1000
    meta = {
        "n_streets_filtered": len(streets),
        "streets_total_length_km": round(streets_km, 3),
        "n_tasks": len(tasks),
        "n_decision_nodes": GC.number_of_nodes(),
        "tasks_total_length_km": round(tasks_km, 3),
        "excluded_terminal_tasks": len(excluded_tasks),
        "excluded_terminal_length_m": round(excluded_km * 1000, 1),
        "excluded_terminal_node_osm_ids": sorted(excluded_osm_ids),
        "length_difference_m": round((streets_km - tasks_km - excluded_km) * 1000, 1),
        "dir_counts": {str(k): v for k, v in sorted(Counter(t["dir"] for t in tasks).items())},
        "avg_task_length_m": round(tasks_km * 1000 / len(tasks), 1),
        "weakly_connected_contracted": nx.is_weakly_connected(GC),
        "isolated_nodes_contracted": len(list(nx.isolates(GC))),
    }
    with open(CONTRACT_META_PATH, "w") as f:
        json.dump(meta, f, indent=2)
    print(json.dumps(meta, indent=2))
    return meta


def main():
    print(f"Loading {OSM_FILTERED_PATH}...")
    G = load_graph(OSM_FILTERED_PATH)
    print(f"Loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} directed arcs")

    streets = build_streets(G)
    print(f"Streets: {len(streets)}")

    tasks, decision = contract_chains(streets)
    print(f"Tasks: {len(tasks)}, decision nodes: {len(decision)}")

    # General rule, no list: a service street incident to a terminus of
    # the merged drivable network (Capital driving graph plus the
    # wider-area graph, so boundary streets continuing outside the
    # department are not false termini) is not a service task — a truck
    # cannot both enter and leave it. The street remains in the
    # driving graphs for travelling.
    from collections import Counter
    outdeg = Counter()
    indeg = Counter()
    all_nodes = set()
    for path in (DRIVING_PATH, WIDE_DRIVING_PATH):
        graph = nx.read_graphml(path)
        for node in graph.nodes():
            all_nodes.add(str(node))
        for u, v in graph.edges():
            outdeg[str(u)] += 1
            indeg[str(v)] += 1
    terminus_osm_ids = {
        node for node in all_nodes
        if outdeg[node] == 0 or indeg[node] == 0}
    excluded_nodes = {
        n for n in decision
        if str(G.nodes[n].get("osmid", "")) in terminus_osm_ids}
    excluded_tasks = [t for t in tasks
                      if t["i"] in excluded_nodes or t["j"] in excluded_nodes]
    tasks = [t for t in tasks if t not in excluded_tasks]
    decision = decision - excluded_nodes
    print(f"Excluded {len(excluded_tasks)} terminal-stub tasks at "
          f"{len(excluded_nodes)} nodes; tasks now {len(tasks)}, "
          f"decision nodes {len(decision)}")

    GC = build_contracted_graph(G, tasks, decision)
    nx.write_graphml(GC, OSM_CONTRACTED_PATH)
    print(f"Saved contracted graph to {OSM_CONTRACTED_PATH}")

    save_tasks_csv(tasks, TASKS_CSV)
    save_nodes_csv(GC, NODES_CSV)
    verify(streets, tasks, GC, excluded_tasks,
           [str(G.nodes[n].get("osmid", "")) for n in sorted(excluded_nodes)])


if __name__ == "__main__":
    main()
