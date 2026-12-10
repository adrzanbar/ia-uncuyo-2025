#!/usr/bin/env python3
"""
Allocate Censo 2022 population-based waste demand to network tasks.

Each radio's waste (population x implied per-capita generation) is spread
over the street length of the tasks inside that radio. The implied
per-capita generation comes from the Borbollón monthly tonnage over the
reference period 2023-2024. A single calibration scale factor then makes
the total match the reference daily tonnage exactly; the factor is
reported in the metadata.

Inputs (../../data/): tasks.csv, nodes.csv, censo2022_radios_capital.geojson,
censo2022_poblacion_capital.csv, borbollon_mensual.csv
Outputs (../../data/): tasks_demand.csv, demand_allocation.json
"""

import json
from datetime import date
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import LineString, Point

DATA_DIR = Path(__file__).parent.parent.parent / "data"
TASKS_CSV = DATA_DIR / "tasks.csv"
NODES_CSV = DATA_DIR / "nodes.csv"
RADIOS_GEOJSON = DATA_DIR / "censo2022_radios_capital.geojson"
POPULATION_CSV = DATA_DIR / "censo2022_poblacion_capital.csv"
BORBOLLON_CSV = DATA_DIR / "borbollon_mensual.csv"

REFERENCE_FROM = "2023-01"
REFERENCE_TO = "2024-12"
REFERENCE_DAYS = (date(2025, 1, 1) - date(2023, 1, 1)).days  # 731
UTM_CRS = "EPSG:32719"  # UTM zone 19S, Mendoza


def daily_target_kg():
    series = pd.read_csv(BORBOLLON_CSV)
    in_period = series[(series.month >= REFERENCE_FROM) & (series.month <= REFERENCE_TO)]
    tonnes = in_period.tonnes.sum()
    return tonnes * 1000.0 / REFERENCE_DAYS, tonnes, len(in_period)


def load_inputs():
    tasks = pd.read_csv(TASKS_CSV)
    nodes = pd.read_csv(NODES_CSV)
    radios = gpd.read_file(RADIOS_GEOJSON)
    population = pd.read_csv(POPULATION_CSV, dtype={"cod_indec": str})

    coord = nodes.set_index("node_id")[["lon", "lat"]]
    geometries = []
    for row in tasks.itertuples():
        a = coord.loc[row.i]
        b = coord.loc[row.j]
        if row.i == row.j:
            geometries.append(Point(a.lon, a.lat))
        else:
            geometries.append(LineString([(a.lon, a.lat), (b.lon, b.lat)]))
    tasks_gdf = gpd.GeoDataFrame(tasks, geometry=geometries, crs="EPSG:4326")

    merged = radios.merge(population, on="cod_indec", how="left")
    without_population = merged.loc[merged.population.isna(), "cod_indec"].tolist()
    merged["population"] = merged.population.fillna(0).astype(int)
    return tasks_gdf, merged, without_population


def radio_pieces(tasks_gdf, radios):
    """Street pieces per radio, in UTM metres. Returns (pieces, diagnostics)."""
    tasks_utm = tasks_gdf.to_crs(UTM_CRS)
    radios_utm = radios.to_crs(UTM_CRS)

    lines = tasks_utm[tasks_utm.geometry.geom_type == "LineString"].copy()
    loops = tasks_utm[tasks_utm.geometry.geom_type == "Point"].copy()

    pieces = gpd.overlay(
        lines, radios_utm[["cod_indec", "geometry"]], how="intersection")
    pieces["piece_len_m"] = pieces.geometry.length
    pieces = pieces[pieces.piece_len_m > 0.01][["task_id", "cod_indec", "piece_len_m"]]

    diagnostics = {"loop_tasks": int(len(loops))}

    # Self-loop tasks: the whole task length belongs to the radio of its node.
    if len(loops):
        located = gpd.sjoin(
            loops, radios_utm[["cod_indec", "geometry"]],
            how="left", predicate="within")
        loop_pieces = []
        for row in located.itertuples():
            code = row.cod_indec
            if pd.isna(code):
                code = radios_utm.loc[
                    radios_utm.geometry.distance(row.geometry).idxmin(), "cod_indec"]
            loop_pieces.append({
                "task_id": row.task_id, "cod_indec": str(code),
                "piece_len_m": float(row.len_m)})
        pieces = pd.concat(
            [pieces, pd.DataFrame(loop_pieces)], ignore_index=True)

    # Line parts outside every radio: assign to the nearest radio.
    outside = gpd.overlay(
        lines, gpd.GeoDataFrame(
            geometry=[radios_utm.geometry.union_all()],
            crs=UTM_CRS), how="difference")
    outside = outside[outside.geometry.length > 0.01]
    diagnostics["outside_tasks"] = int(outside.task_id.nunique())
    diagnostics["outside_length_m"] = float(outside.geometry.length.sum())
    if len(outside):
        additions = []
        for row in outside.itertuples():
            nearest = radios_utm.geometry.distance(row.geometry).idxmin()
            additions.append({
                "task_id": row.task_id,
                "cod_indec": str(radios_utm.loc[nearest, "cod_indec"]),
                "piece_len_m": float(row.geometry.length)})
        pieces = pd.concat(
            [pieces, pd.DataFrame(additions)], ignore_index=True)

    return pieces, diagnostics


def main():
    target_kg, period_tonnes, period_months = daily_target_kg()
    tasks_gdf, radios, without_population = load_inputs()
    total_population = int(radios.population.sum())
    implied_per_capita = target_kg / total_population

    pieces, diagnostics = radio_pieces(tasks_gdf, radios)

    radio_population = radios.set_index("cod_indec")["population"].to_dict()
    radio_length = pieces.groupby("cod_indec").piece_len_m.sum().to_dict()
    radios_without_pieces = [
        code for code in radio_population if code not in radio_length]

    pieces["radio_population"] = pieces.cod_indec.map(radio_population)
    pieces["radio_length"] = pieces.cod_indec.map(radio_length)
    pieces["raw_kg"] = (pieces.radio_population * implied_per_capita
                        * pieces.piece_len_m / pieces.radio_length)

    raw_total = float(pieces.raw_kg.sum())
    scale_factor = target_kg / raw_total
    pieces["kg"] = pieces.raw_kg * scale_factor

    per_task = pieces.groupby("task_id").kg.sum()
    principal = (pieces.groupby(["task_id", "cod_indec"]).piece_len_m.sum()
                 .reset_index().sort_values(
                     ["task_id", "piece_len_m", "cod_indec"],
                     ascending=[True, False, True])
                 .groupby("task_id").first().cod_indec)

    demand = pd.DataFrame({
        "task_id": per_task.index,
        "kg": per_task.values.round(3),
        "radio_id": principal.reindex(per_task.index).values,
    }).sort_values("task_id")
    all_task_ids = set(tasks_gdf.task_id)
    missing = sorted(all_task_ids - set(demand.task_id))
    if missing:
        fill = pd.DataFrame({"task_id": missing, "kg": 0.0, "radio_id": ""})
        demand = pd.concat([demand, fill]).sort_values("task_id")

    out = DATA_DIR / "tasks_demand.csv"
    demand.to_csv(out, index=False)

    final_total = float(demand.kg.sum())
    metadata = {
        "reference_period": {
            "from": REFERENCE_FROM, "to": REFERENCE_TO,
            "months": period_months, "days": REFERENCE_DAYS,
            "tonnes_in_period": period_tonnes,
            "daily_target_kg": target_kg,
        },
        "population": {
            "total": total_population,
            "n_radios": int(radios.shape[0]),
            "radios_without_population_rows": without_population,
            "radios_without_street_pieces": radios_without_pieces,
            "population_in_radios_without_pieces": int(
                sum(radio_population[c] for c in radios_without_pieces)),
        },
        "implied_per_capita_kg_day_before_calibration": implied_per_capita,
        "calibration": {
            "raw_total_kg": raw_total,
            "scale_factor": scale_factor,
            "final_total_kg": final_total,
            "difference_kg": final_total - target_kg,
            "tolerance": "final total equals the daily target after the "
                         "reported scale factor is applied",
        },
        "allocation": {
            "n_tasks": int(len(demand)),
            "tasks_without_pieces": missing,
            "zero_kg_tasks": int((demand.kg == 0).sum()),
            "min_kg": float(demand.kg.min()),
            "mean_kg": float(demand.kg.mean()),
            "max_kg": float(demand.kg.max()),
            "outside_radio_length_m": diagnostics["outside_length_m"],
            "tasks_with_outside_length": diagnostics["outside_tasks"],
            "loop_tasks": diagnostics["loop_tasks"],
        },
    }
    meta_out = DATA_DIR / "demand_allocation.json"
    with open(meta_out, "w") as fh:
        json.dump(metadata, fh, indent=2)
    print(json.dumps(metadata, indent=2))
    print(f"Saved {len(demand)} task demands -> {out}")


if __name__ == "__main__":
    main()
