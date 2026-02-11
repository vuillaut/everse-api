"""
This script converts a JSON graph representation into GEXF format for use in graph visualization tools like Gephi or Retina.
The input JSON should have the following structure:
{
    "nodes": [
        {
            "id": "unique_node_id",
            "label": "Display Label",
            "type": "node_type",
            "description": "Optional description",
            ... other attributes ...
        },
        ...
    ],
    "edges": [
        {
            "source": "source_node_id",
            "target": "target_node_id",
            "type": "edge_type",
            "description": "Optional description",
            ... other attributes ...
        },
        ...
    ]
}

Usage:
python graph.py --input graph.json --output graph.gexf

"""

import re
import json
import argparse
import networkx as nx


def clean_xml_string(s):
    """Remove control characters that are illegal in XML."""
    if not isinstance(s, str):
        s = str(s)
    # Remove characters that can break XML parsers (standard XML 1.0 set)
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", s)


def clean_id(identifier):
    """Helper to ensure IDs are strings, stripped of whitespace, and safe."""
    if identifier is None:
        return ""
    return clean_xml_string(str(identifier).strip().replace(" ", "_"))


def convert_json_to_gexf(input_file, output_file):
    print(f"Reading {input_file}...")

    try:
        with open(input_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error reading JSON: {e}")
        return

    # Initialize Directed Graph
    G = nx.DiGraph()

    # Track seen nodes to handle duplicates
    seen_nodes = set()

    # --- 1. Process Nodes ---
    nodes = data.get("nodes", [])
    print(f"Processing {len(nodes)} node definitions...")

    for node in nodes:
        raw_id = node.get("id")
        node_id = clean_id(raw_id)

        if not node_id:
            continue

        # Retina/Gephi use the 'label' attribute for display
        label = node.get("label", node_id)
        if not label:
            label = node_id

        # Clean attributes
        attrs = {}
        for k, v in node.items():
            if k in ["id", "label"]:
                continue

            # Map 'type' to 'category' for better Retina compatibility (avoiding keyword collision)
            key = "category" if k == "type" else k

            if v is None:
                attrs[key] = ""
            elif isinstance(v, (list, dict)):
                attrs[key] = json.dumps(v)
            else:
                attrs[key] = clean_xml_string(v)

        # Add to graph
        G.add_node(node_id, label=clean_xml_string(label), **attrs)
        seen_nodes.add(node_id)

    # --- 2. Process Edges ---
    edges = data.get("edges", [])
    print(f"Processing {len(edges)} edges...")

    for edge in edges:
        source = clean_id(edge.get("source"))
        target = clean_id(edge.get("target"))

        if not source or not target:
            continue

        # Handle Ghost Nodes
        for node_id in [source, target]:
            if node_id not in seen_nodes:
                print(f"Warning: Found ghost node: '{node_id}'")
                G.add_node(node_id, label=node_id, category="inferred", description="Inferred from relationship")
                seen_nodes.add(node_id)

        # Clean Edge Attributes
        edge_attrs = {}
        for k, v in edge.items():
            if k in ["source", "target", "id"]:  # 'id' is handled by NetworkX separately
                continue

            key = "category" if k == "type" else k

            if v is None:
                edge_attrs[key] = ""
            elif isinstance(v, (list, dict)):
                edge_attrs[key] = json.dumps(v)
            else:
                edge_attrs[key] = clean_xml_string(v)

        # Add Edge - NetworkX uses the 'id' parameter for GEXF edge IDs
        edge_id = clean_id(edge.get("id"))
        G.add_edge(source, target, id=edge_id, **edge_attrs)

    # --- 3. Write to GEXF ---
    print(f"Graph stats: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")
    print(f"Writing to {output_file}...")

    try:
        # Use version 1.2 which is most compatible with Retina/Gephi
        nx.write_gexf(G, output_file, encoding="utf-8", version="1.2draft")
        print(f"Done! {output_file} generated successfully.")
    except Exception as e:
        print(f"Error writing GEXF: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert JSON graph to GEXF format.")
    parser.add_argument("--input", type=str, default="graph.json", help="Input JSON file")
    parser.add_argument("--output", type=str, default="graph.gexf", help="Output GEXF file")
    args = parser.parse_args()

    convert_json_to_gexf(args.input, args.output)
