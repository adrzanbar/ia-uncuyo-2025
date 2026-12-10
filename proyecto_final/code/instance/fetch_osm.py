#!/usr/bin/env python3
"""
Download the drivable road network of Mendoza Capital from OpenStreetMap
and save two graphs: the full driving graph (every drivable road, used
for travelling between tasks) and the service graph (the highway classes
a collection truck services, used to build tasks). Metadata records the
query.
"""

import osmnx as ox
import networkx as nx
import json
from datetime import datetime, timezone
from pathlib import Path

PLACE_NAME = "Mendoza, Capital, Mendoza, Argentina"

# Output paths
DATA_DIR = Path(__file__).parent.parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

OSM_DRIVING_PATH = DATA_DIR / "osm_driving.graphml"
OSM_WIDE_PATH = DATA_DIR / "osm_wide_driving.graphml"

# Wider-area rectangle (west, south, east, north) around the Capital
# department and the El Borbollón plant, with margins so boundary
# streets continue past the department edge instead of ending at the
# download polygon. Used to classify genuine street termini.
WIDE_BBOX = (-69.02, -32.95, -68.70, -32.70)
OSM_FILTERED_PATH = DATA_DIR / "osm_filtered.graphml"
META_PATH = DATA_DIR / "osm_meta.json"


# Included highway classes: motor roads where a compactor can circulate
# and serve frontage or reach properties (see README, "Highway filter
# criteria"). Excluded: motorway/trunk and their links (restricted-access
# / divided carriageways without frontage collection), and non-motor
# classes already absent from the drivable download. Class definitions:
# OpenStreetMap Wiki, Key:highway (accessed 2026-12-09).
HIGHWAY_FILTER = [
    "residential", "tertiary", "secondary", "primary",
    "unclassified", "service", "living_street",
    "tertiary_link", "secondary_link", "primary_link",
]

NETWORK_TYPE = "drive"


def download_wide_network():
    """Drivable network of the wider area around Capital and the plant."""
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(DATA_DIR / "osm_cache")
    G = ox.graph_from_bbox(
        WIDE_BBOX, network_type="drive", simplify=True)
    print(f"Wide download: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G


def download_osm_network():
    """Download OSM network for Mendoza Capital."""
    print(f"Downloading OSM network for {PLACE_NAME}...")

    # Configure OSMnx
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(DATA_DIR / "osm_cache")
    ox.settings.log_console = True

    # Download drivable network (OSMnx 2.x API)
    G = ox.graph_from_place(
        PLACE_NAME,
        network_type=NETWORK_TYPE,
        simplify=True,  # Consolidate intersections
        retain_all=False,
        truncate_by_edge=True
    )

    print(f"Downloaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G


def filter_network(G):
    """Filter to relevant road types for waste collection."""
    print("Filtering network...")
    
    # Keep arcs whose highway class is in HIGHWAY_FILTER (service classes;
    # see README "Highway filter criteria").
    relevant_highways = set(HIGHWAY_FILTER)
    
    edges_to_remove = []
    for u, v, k, data in G.edges(keys=True, data=True):
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]
        if highway not in relevant_highways:
            edges_to_remove.append((u, v, k))
    
    G.remove_edges_from(edges_to_remove)
    
    # Every remaining service street stays in the graph, including
    # fragments separated in this graph by travel-only roads; those are
    # reached through the driving graph downstream.
    G.remove_nodes_from(list(nx.isolates(G)))

    return G


def clean_graph_for_graphml(G):
    """Remove non-serializable attributes (geometry) from nodes and edges.
    Convert list values to strings."""
    for u, v, k, data in G.edges(keys=True, data=True):
        if "geometry" in data:
            del data["geometry"]
        # Convert any list values to strings
        for key, val in list(data.items()):
            if isinstance(val, list):
                data[key] = ";".join(str(x) for x in val)
            elif not isinstance(val, (str, int, float, bool, type(None))):
                data[key] = str(val)
    
    for n, data in G.nodes(data=True):
        if "geometry" in data:
            del data["geometry"]
        for key, val in list(data.items()):
            if isinstance(val, list):
                data[key] = ";".join(str(x) for x in val)
            elif not isinstance(val, (str, int, float, bool, type(None))):
                data[key] = str(val)
    return G


# Assumed speeds (km/h) by highway class, used only where the OSM
# maxspeed tag is absent. Classes and defaults are project assumptions
# recorded in the README.
DEFAULT_SPEED_KMH = {
    "motorway": 90, "motorway_link": 50,
    "trunk": 60, "trunk_link": 50,
    "primary": 50, "primary_link": 40,
    "secondary": 40, "secondary_link": 30,
    "tertiary": 30, "tertiary_link": 25,
    "residential": 20, "unclassified": 20, "unclassified_link": 20,
    "service": 15, "living_street": 10,
}


def _tagged_speed_kmh(data):
    raw = data.get("maxspeed")
    if raw is None:
        return None
    text = str(raw).strip().lower()
    try:
        value = float(text.split()[0])
    except (ValueError, IndexError):
        return None
    return value * 1.60934 if "mph" in text else value


def add_edge_attributes(G):
    """Add length_m, speed_kmh (tagged maxspeed or class default) and time_h."""
    print("Adding edge attributes...")

    for u, v, k, data in G.edges(keys=True, data=True):
        length_m = float(data.get("length", 0))
        data["length_m"] = length_m

        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]
        speed_kmh = _tagged_speed_kmh(data)
        if speed_kmh is None:
            speed_kmh = DEFAULT_SPEED_KMH.get(highway, 20)

        data["speed_kmh"] = speed_kmh
        data["time_h"] = (length_m / 1000) / speed_kmh if speed_kmh > 0 else 0

    return G


def _length_km(G):
    return sum(float(data.get("length_m", 0)) for _, _, _, data in G.edges(keys=True, data=True)) / 1000


def compute_network_stats(G, driving_nodes, driving_edges, driving_length_km,
                        wide_nodes=0, wide_edges=0, wide_length_km=0.0):
    """Provenance and counts for both graphs (driving and service)."""
    total_length_km = _length_km(G)
    lons = [float(data["x"]) for _, data in G.nodes(data=True)]
    lats = [float(data["y"]) for _, data in G.nodes(data=True)]

    return {
        "source": "OpenStreetMap contributors, Open Database License (https://www.openstreetmap.org/)",
        "retrieved_via": "OSMnx graph_from_place",
        "osmnx_version": ox.__version__,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "place_name": PLACE_NAME,
        "network_type": NETWORK_TYPE,
        "simplify": True,
        "highway_filter": HIGHWAY_FILTER,
        "driving_nodes": driving_nodes,
        "driving_edges": driving_edges,
        "driving_total_length_km": round(driving_length_km, 1),
        "wide_bbox_west_south_east_north": list(WIDE_BBOX),
        "wide_driving_nodes": wide_nodes,
        "wide_driving_edges": wide_edges,
        "wide_driving_total_length_km": round(wide_length_km, 1),
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "total_length_km": round(total_length_km, 1),
        "bounds": {
            "west": round(min(lons), 6),
            "east": round(max(lons), 6),
            "south": round(min(lats), 6),
            "north": round(max(lats), 6),
        },
    }


def main():
    print("=" * 60)
    print("OSM download & filter — Mendoza Capital")
    print("=" * 60)

    # Download
    G = download_osm_network()

    # Clean for GraphML, add travel attributes, save the driving graph
    G = clean_graph_for_graphml(G)
    G = add_edge_attributes(G)
    driving_nodes, driving_edges = G.number_of_nodes(), G.number_of_edges()
    driving_length_km = _length_km(G)
    print(f"Saving driving graph to {OSM_DRIVING_PATH}")
    nx.write_graphml(G, OSM_DRIVING_PATH)

    # Wider-area driving graph: streets continuing past the department
    # boundary, used to tell genuine termini from polygon-truncation ends
    wide = clean_graph_for_graphml(download_wide_network())
    wide = add_edge_attributes(wide)
    wide_nodes, wide_edges = wide.number_of_nodes(), wide.number_of_edges()
    wide_length_km = _length_km(wide)
    print(f"Saving wide driving graph to {OSM_WIDE_PATH}")
    nx.write_graphml(wide, OSM_WIDE_PATH)

    # Service graph: highway filter over the department driving graph
    G = filter_network(G)

    # Compute stats
    stats = compute_network_stats(
        G, driving_nodes, driving_edges, driving_length_km,
        wide_nodes, wide_edges, wide_length_km)
    print(f"\nNetwork Statistics:")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    # Save filtered
    print(f"\nSaving filtered graph to {OSM_FILTERED_PATH}")
    nx.write_graphml(G, OSM_FILTERED_PATH)

    # Save metadata
    with open(META_PATH, "w") as f:
        json.dump(stats, f, indent=2)
    print(f"Saved metadata to {META_PATH}")

    return G


if __name__ == "__main__":
    G = main()