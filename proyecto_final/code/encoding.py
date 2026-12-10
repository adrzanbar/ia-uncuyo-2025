#!/usr/bin/env python3
"""
Feasible-prefix encoding of a complete GACARP solution in one vector.

Layout (all values in [0, 1]):

  x = [order keys (n) | trip-fraction keys (n - 1)]

- Order: argsort of the order keys is the giant tour over tasks.
- Cuts: trip k (0-based) takes t = 1 + floor(frac[k] * L) tasks,
  where L is the longest capacity-feasible prefix of the remaining
  tour. Every cut is therefore capacity-feasible for any x: no repair,
  no penalty, no decoder criterion. There is one fraction per
  potential trip except the last: n - 1 entries always suffice,
  because trip n - 1 starts with a single arc remaining.
- Canonization: fraction entries past the trips a decoding uses are
  inactive; canonicalize() rewrites them to 1.0 (fill the longest
  feasible prefix if a later cut wakes them up), so inactive genes
  carry a default instead of drifting.
- Orientations are fitted per trip after the cuts by a two-state DP
  that first minimises unreachable directed legs, then deadhead
  distance. They carry no chromosome genes.

The decoder only translates x into trips and costs them with the
emission model (loaded return to the depot included). Unreachable
directed legs (distance inf in the travel matrix) are counted and
penalised in the objective values.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from emissions import Regime, leg_emissions, regime_for_speed  # noqa: E402

DATA_DIR = Path(__file__).parent.parent / "data"
DEPOT_INDEX_OFFSET = 1  # depot is the last matrix index


class Instance:
    """Tasks, demands, matrices and depot index for decoding."""

    def __init__(self, data_dir=DATA_DIR):
        self.tasks = pd.read_csv(Path(data_dir) / "tasks.csv").sort_values("task_id")
        demand = pd.read_csv(Path(data_dir) / "tasks_demand.csv").sort_values("task_id")
        # Arrays below are indexed positionally by task_id, so both tables
        # must carry the same contiguous ids 0..n-1 in the same order.
        if not (
            np.array_equal(self.tasks.task_id.values, demand.task_id.values)
            and np.array_equal(
                self.tasks.task_id.values, np.arange(len(self.tasks)))
        ):
            raise ValueError(
                "tasks.csv and tasks_demand.csv must share task_id values 0..n-1")
        self.kg = demand.kg.values
        self.n = len(self.tasks)
        self.task_i = self.tasks.i.values
        self.task_j = self.tasks.j.values
        self.task_len_km = self.tasks.len_m.values / 1000.0
        self.task_dir = self.tasks.dir.values

        nodes = pd.read_csv(Path(data_dir) / "nodes.csv")
        self.row_of_node = {int(nid): i for i, nid in enumerate(nodes.node_id)}
        self.dist = np.load(Path(data_dir) / "dist.npy")
        self.time = np.load(Path(data_dir) / "time.npy")
        self.depot_idx = self.dist.shape[0] - 1
        self.row_of_node_depot = self.depot_idx

        from emissions import Q_KG
        self.Q = Q_KG
        self.frac_length = max(self.n - 1, 0)
        self.vector_length = self.n + self.frac_length

    def node_row(self, node_id):
        return self.row_of_node[int(node_id)]


def _legal_orientations(instance, task_id):
    """(start_node, end_node) options for a task: one if one-way, two if two-way."""
    i, j = int(instance.task_i[task_id]), int(instance.task_j[task_id])
    if instance.task_dir[task_id] == 2:
        return [(i, j), (j, i)]
    return [(i, j)]


def _leg_cost(instance, from_node, to_node):
    """Directed leg cost as (unreachable? 1:0, distance_km)."""
    depot = instance.depot_idx
    r_from = depot if from_node == "depot" else instance.row_of_node[int(from_node)]
    r_to = depot if to_node == "depot" else instance.row_of_node[int(to_node)]
    d = float(instance.dist[r_from, r_to])
    return (0, d) if np.isfinite(d) else (1, 0.0)


def _orient_trip(instance, task_ids):
    """
    Best orientations for one trip by two-state DP.

    Lexicographic cost: fewest unreachable directed legs, then least
    deadhead distance. Returns [(task_id, start, end), ...].
    """
    options = [_legal_orientations(instance, t) for t in task_ids]
    # dp[state] = (unreachable, deadhead_km); parents for backtracking
    dp = []
    parents = []
    first = []
    first_parent = []
    for start, _end in options[0]:
        bad, d = _leg_cost(instance, "depot", start)
        first.append((bad, d))
        first_parent.append(-1)
    dp.append(first)
    parents.append(first_parent)
    for ti in range(1, len(task_ids)):
        cur, par = [], []
        for start, _end in options[ti]:
            best, best_prev = None, -1
            for pi, (_ps, pend) in enumerate(options[ti - 1]):
                bad, d = _leg_cost(instance, pend, start)
                cand = (dp[ti - 1][pi][0] + bad, dp[ti - 1][pi][1] + d)
                if best is None or cand < best:
                    best, best_prev = cand, pi
            cur.append(best)
            par.append(best_prev)
        dp.append(cur)
        parents.append(par)
    # final leg back to depot
    best_state, best_cost = -1, None
    for si, (_s, end) in enumerate(options[-1]):
        bad, d = _leg_cost(instance, end, "depot")
        cand = (dp[-1][si][0] + bad, dp[-1][si][1] + d)
        if best_cost is None or cand < best_cost:
            best_cost, best_state = cand, si
    chosen = [best_state]
    for ti in range(len(task_ids) - 1, 0, -1):
        chosen.append(parents[ti][chosen[-1]])
    chosen.reverse()
    return [(int(t), options[i][chosen[i]][0], options[i][chosen[i]][1])
            for i, t in enumerate(task_ids)]


def decode_structure(x, instance):
    """
    Translate one chromosome into trips.

    Returns (trips, loads): trips is a list of lists of
    (task_id, start_node, end_node); loads[k] is the kg of trip k.
    """
    x = np.asarray(x, dtype=float)
    n = instance.n
    order_keys = x[:n]
    frac_keys = x[n:n + instance.frac_length]

    tour = np.argsort(order_keys)
    trips = []
    loads = []
    pos = 0
    trip_index = 0
    while pos < n:
        # Longest capacity-feasible prefix from pos.
        total = 0.0
        longest = 0
        while pos + longest < n and total + instance.kg[tour[pos + longest]] <= instance.Q + 1e-9:
            total += instance.kg[tour[pos + longest]]
            longest += 1
        if longest == 0:
            raise ValueError("a task exceeds vehicle capacity")
        if trip_index < len(frac_keys):
            take = min(1 + int(frac_keys[trip_index] * longest), longest)
        else:
            take = longest  # final trip: one arc remains, longest == 1

        chunk = [int(t) for t in tour[pos:pos + take]]
        trip = _orient_trip(instance, chunk)
        load = float(instance.kg[chunk].sum())
        trips.append(trip)
        loads.append(load)
        pos += take
        trip_index += 1
    return trips, loads


def canonicalize(x, instance):
    """
    Copy of x with unused fraction genes set to 1.0.

    Decoding is unchanged (the decoder stops reading fractions once
    the tour is exhausted); if a later mutation shrinks an early cut
    and wakes a tail fraction up, it wakes at 1.0 — take the longest
    feasible prefix — instead of a drifted random value.
    """
    trips, _loads = decode_structure(x, instance)
    y = np.array(x, dtype=float, copy=True)
    start = instance.n + len(trips)
    stop = instance.n + instance.frac_length
    if stop > start:
        y[start:stop] = 1.0
    return y


def evaluate(x, instance):
    """
    Decode and cost one chromosome.

    Returns (vkt_km, co2_kg, unreachable_legs, n_trips).
    Unreachable legs add a large penalty to both objectives.
    """
    trips, loads = decode_structure(x, instance)
    dist = instance.dist
    time = instance.time
    depot = instance.depot_idx
    row_of = instance.row_of_node

    total_vkt = 0.0
    total_fuel = 0.0
    unreachable = 0

    def travel_leg(from_node, to_node, load_kg):
        nonlocal total_vkt, total_fuel, unreachable
        r_from = depot if from_node == "depot" else row_of[int(from_node)]
        r_to = depot if to_node == "depot" else row_of[int(to_node)]
        d = float(dist[r_from, r_to])
        if not np.isfinite(d):
            unreachable += 1
            raise _UnreachableLeg
        t = float(time[r_from, r_to])
        speed = d / t if t > 0 else 0.0
        litres, _co2, _after = leg_emissions(d, load_kg, 0.0, regime_for_speed(speed))
        total_vkt += d
        total_fuel += litres

    for trip in trips:
        load = 0.0
        prev_end = "depot"
        try:
            for task_id, start, end in trip:
                travel_leg(prev_end, start, load)
                litres, _co2, load = leg_emissions(
                    float(instance.task_len_km[task_id]), load,
                    float(instance.kg[task_id]), Regime.COLLECTION)
                total_vkt += float(instance.task_len_km[task_id])
                total_fuel += litres
                prev_end = end
            travel_leg(prev_end, "depot", load)
        except _UnreachableLeg:
            continue

    from emissions import CO2_KG_PER_LITRE
    co2 = total_fuel * CO2_KG_PER_LITRE
    if unreachable:
        penalty = 1e7 + 1e5 * unreachable
        return penalty, penalty, unreachable, len(trips)
    return total_vkt, co2, 0, len(trips)


class _UnreachableLeg(Exception):
    pass


def _synthetic_checks():
    """Completeness and closure checks on a small hand-made case."""
    class Fake:
        pass

    inst = Fake()
    inst.n = 4
    inst.kg = np.array([4.0, 4.0, 4.0, 4.0])
    inst.Q = 10.0
    inst.task_i = np.array([0, 1, 2, 3])
    inst.task_j = np.array([1, 2, 3, 0])
    inst.task_dir = np.array([1, 1, 1, 1])
    inst.frac_length = 3
    dist = np.full((5, 5), np.inf)
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        dist[a, b] = 1.0
    dist[4, :] = 1.0
    dist[:, 4] = 1.0
    dist[4, 4] = 0.0
    inst.dist = dist
    inst.depot_idx = 4
    inst.row_of_node = {i: i for i in range(4)}

    # Order keys give tour [0,1,2,3]; frac 0.9 takes the longest prefix
    # (2 arcs: 4+4 <= 10), so trips are [0,1] and [2,3].
    x = np.array([0.1, 0.2, 0.3, 0.4, 0.9, 0.9, 0.0])
    trips, loads = decode_structure(x, inst)
    assert [t[0] for t in trips[0]] == [0, 1] and loads == [8.0, 8.0], trips
    # frac 0.0: one arc per trip.
    x0 = x.copy()
    x0[4:7] = 0.0
    trips0, loads0 = decode_structure(x0, inst)
    assert len(trips0) == 4 and all(l == 4.0 for l in loads0), trips0
    # Canonization: unused fraction (index 2) becomes 1.0, decoding unchanged.
    y = canonicalize(x, inst)
    trips_y, loads_y = decode_structure(y, inst)
    assert trips_y == trips and loads_y == loads and y[6] == 1.0, y
    print("✓ synthetic completeness/closure checks passed")


def main():
    instance = Instance()
    print(f"Instance: {instance.n} tasks, vector length {instance.vector_length} "
          f"(order {instance.n} + frac {instance.frac_length})")
    _synthetic_checks()

    rng = np.random.default_rng(42)
    for label, make in [
            ("uniform keys", lambda: rng.random(instance.vector_length)),
            ("frac ~ U[0.7,1)", None)]:
        x = rng.random(instance.vector_length)
        if make is None:
            x[instance.n:instance.n + instance.frac_length] = rng.uniform(
                0.7, 1.0, instance.frac_length)
        trips, loads = decode_structure(x, instance)
        feasible = all(l <= instance.Q + 1e-9 for l in loads)
        vkt, co2, unreachable, n_trips = evaluate(x, instance)
        print(f"{label}: trips={n_trips} feasible={feasible} "
              f"unreachable_legs={unreachable} VKT={vkt:.1f} km CO2={co2:.1f} kg")
        assert feasible
        yc = canonicalize(x, instance)
        trips_c, _loads_c = decode_structure(yc, instance)
        tail = yc[instance.n + len(trips): instance.n + instance.frac_length]
        assert trips_c == trips and np.all(tail == 1.0)
        print(f"  canonicalized: tail fractions {len(tail)} set to 1.0, decoding unchanged")


if __name__ == "__main__":
    main()
