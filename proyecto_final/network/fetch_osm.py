#!/usr/bin/env python3
"""
Download and filter the drivable road network of Mendoza Capital from
OpenStreetMap and save it as GraphML, with a metadata record of the query.
"""

import osmnx as ox
import networkx as nx
import json
from datetime import datetime, timezone
from pathlib import Path

PLACE_NAME = "Mendoza, Capital, Mendoza, Argentina"

# Output paths
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

OSM_RAW_PATH = DATA_DIR / "osm_raw.graphml"
OSM_FILTERED_PATH = DATA_DIR / "osm_filtered.graphml"
META_PATH = DATA_DIR / "osm_meta.json"


HIGHWAY_FILTER = [
    "residential", "tertiary", "secondary", "primary",
    "unclassified", "service", "living_street",
    "tertiary_link", "secondary_link", "primary_link",
]

NETWORK_TYPE = "drive"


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
    
    # Keep only relevant highway types for waste collection
    # Exclude motorways, motorway_links, paths, tracks, etc.
    relevant_highways = set(HIGHWAY_FILTER)
    
    edges_to_remove = []
    for u, v, k, data in G.edges(keys=True, data=True):
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]
        if highway not in relevant_highways:
            edges_to_remove.append((u, v, k))
    
    G.remove_edges_from(edges_to_remove)
    
    # Remove isolated nodes
    G.remove_nodes_from(list(nx.isolates(G)))
    
    # Keep only largest weakly connected component
    if not nx.is_weakly_connected(G):
        largest_cc = max(nx.weakly_connected_components(G), key=len)
        G = G.subgraph(largest_cc).copy()
        print(f"Kept largest component: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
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


def add_edge_attributes(G):
    """Add computed attributes: length, travel time, etc."""
    print("Adding edge attributes...")
    
    for u, v, k, data in G.edges(keys=True, data=True):
        # Length in meters (OSMnx adds 'length' in meters)
        length_m = data.get("length", 0)
        data["length_m"] = length_m
        
        # Speed by highway type (km/h)
        highway = data.get("highway", "")
        if isinstance(highway, list):
            highway = highway[0]
        
        speed_kmh = {
            "primary": 50, "primary_link": 40,
            "secondary": 40, "secondary_link": 30,
            "tertiary": 30, "tertiary_link": 25,
            "residential": 20, "unclassified": 20,
            "service": 15, "living_street": 10
        }.get(highway, 20)
        
        data["speed_kmh"] = speed_kmh
        
        # Travel time in hours
        data["time_h"] = (length_m / 1000) / speed_kmh if speed_kmh > 0 else 0
    
    return G


def compute_network_stats(G, raw_nodes, raw_edges):
    """Network statistics and provenance for the filtered graph."""
    total_length_km = sum(data.get("length_m", 0) for _, _, _, data in G.edges(keys=True, data=True)) / 1000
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
        "raw_nodes": raw_nodes,
        "raw_edges": raw_edges,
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
    raw_nodes, raw_edges = G.number_of_nodes(), G.number_of_edges()

    # Clean for GraphML
    G = clean_graph_for_graphml(G)

    # Save raw
    print(f"Saving raw graph to {OSM_RAW_PATH}")
    nx.write_graphml(G, OSM_RAW_PATH)

    # Filter
    G = filter_network(G)

    # Add attributes
    G = add_edge_attributes(G)

    # Compute stats
    stats = compute_network_stats(G, raw_nodes, raw_edges)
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