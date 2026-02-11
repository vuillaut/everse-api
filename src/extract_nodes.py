import json
from pathlib import Path
from urllib.parse import urlparse
import re
import yaml


BASE_DIR = Path("data")
TOOLS_DIR = BASE_DIR / "software-tools"
INDICATORS_DIR = BASE_DIR / "indicators"
DIMENSIONS_DIR = BASE_DIR / "dimensions"
TASKS_DIR = BASE_DIR / "tasks"

OUTPUT_FILE = "graph.json"


# ---------- Utilities ----------


def slug_from_uri(uri: str) -> str:
    path = urlparse(uri).path
    if not path and ":" in uri:
        # Handle cases like dim:compatibility
        return uri.split(":")[-1]
    return Path(path).name


def prefixed_id(prefix: str, uri: str) -> str:
    return f"{prefix}_{slug_from_uri(uri)}"


INDICATOR_MAP = {}
TOOL_MAP = {}


def normalize_indicator_slug(slug: str) -> str:
    if slug in INDICATOR_MAP:
        return INDICATOR_MAP[slug]
    # Try software_ prefix variations
    if slug.startswith("software_"):
        no_prefix = slug[9:]
        if no_prefix in INDICATOR_MAP:
            return INDICATOR_MAP[no_prefix]
    else:
        with_prefix = f"software_{slug}"
        if with_prefix in INDICATOR_MAP:
            return INDICATOR_MAP[with_prefix]
    return slug


def normalize_tool_slug(slug: str) -> str:
    return TOOL_MAP.get(slug, slug)


def load_json_files(directory: Path):
    for path in directory.glob("*.json"):
        with open(path, "r", encoding="utf-8") as f:
            yield json.load(f)


# ---------- Node Builders ----------


def build_tool_node(data):
    return {
        "id": prefixed_id("tool", data["@id"]),
        "uri": data["@id"],
        "label": data.get("name", ""),
        "type": "tool",
        "description": data.get("description", ""),
    }


def build_indicator_node(data):
    return {
        "id": prefixed_id("indicator", data["@id"]),
        "uri": data["@id"],
        "label": data.get("name", ""),
        "type": "indicator",
        "description": data.get("description", ""),
    }


def build_dimension_node(data):
    return {
        "id": prefixed_id("dimension", data["@id"]),
        "uri": data["@id"],
        "label": data.get("name", ""),
        "type": "dimension",
        "description": data.get("description", ""),
    }


# ---------- Edge Builders ----------


def extract_tool_edges(data):
    edges = []
    tool_uri = data.get("@id")
    if not tool_uri:
        return []
    tool_id = prefixed_id("tool", tool_uri)

    # Tool -> Indicator
    indicators = data.get("improvesQualityIndicator", [])
    if isinstance(indicators, (dict, str)):
        indicators = [indicators]

    for ind in indicators:
        ind_uri = ind.get("@id") if isinstance(ind, dict) else ind
        if ind_uri:
            target_id = prefixed_id("indicator", ind_uri)
            edges.append(
                {
                    "id": f"{tool_id}_to_{target_id}",
                    "source": tool_id,
                    "target": target_id,
                    "type": "improves",
                }
            )

    # Tool -> Dimension
    dimensions = data.get("hasQualityDimension", [])
    if isinstance(dimensions, (dict, str)):
        dimensions = [dimensions]

    for dim in dimensions:
        dim_uri = dim.get("@id") if isinstance(dim, dict) else dim
        if dim_uri:
            target_id = prefixed_id("dimension", dim_uri)
            edges.append(
                {
                    "id": f"{tool_id}_to_{target_id}",
                    "uri": dim_uri,
                    "source": tool_id,
                    "target": target_id,
                    "type": "contributes_to",
                }
            )

    return edges


def extract_indicator_edges(data):
    edges = []
    indicator_id = prefixed_id("indicator", data["@id"])

    dim = data.get("qualityDimension")
    if dim and "@id" in dim:
        edges.append(
            {
                "id": f"{indicator_id}_to_{prefixed_id('dimension', dim['@id'])}",
                "source": indicator_id,
                "target": prefixed_id("dimension", dim["@id"]),
                "type": "belongs_to",
            }
        )

    return edges


# ---------- Task Parser ----------


def parse_task_markdown(file_path: Path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    frontmatter = {}
    frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)

    if frontmatter_match:
        yaml_content = frontmatter_match.group(1)
        frontmatter = yaml.safe_load(yaml_content)
        body = content[frontmatter_match.end() :]
    else:
        body = content

    tool_pattern = r'{%\s*tool\s+["\']([^"\']+)["\']\s*%}'
    tools = sorted(set(re.findall(tool_pattern, body)))

    indicators = frontmatter.get("quality_indicators")
    if indicators is None:
        indicators = frontmatter.get("indicators", [])

    return {
        "id": frontmatter.get("page_id", file_path.stem),
        "label": frontmatter.get("title", file_path.stem),
        "description": frontmatter.get("description", ""),
        "tools": tools,
        "indicators": indicators,
    }


# ---------- Task Node Builder ----------


def build_task_node(task):
    return {"id": f"task_{task['id']}", "label": task["label"], "type": "task", "description": task["description"]}


# ---------- Task Edge Builder ----------


def extract_task_edges(task):
    edges = []
    task_id = f"task_{task['id']}"

    # Task -> Tool
    for tool_slug in task["tools"]:
        norm_slug = normalize_tool_slug(tool_slug)
        edges.append({"id": f"{task_id}_to_tool_{norm_slug}", "source": task_id, "target": f"tool_{norm_slug}", "type": "uses"})

    # Task -> Indicator
    for indicator_slug in task["indicators"]:
        norm_slug = normalize_indicator_slug(indicator_slug)
        edges.append(
            {
                "id": f"{task_id}_to_indicator_{norm_slug}",
                "source": task_id,
                "target": f"indicator_{norm_slug}",
                "type": "addresses",
            }
        )

    return edges


# -------- Validation Utilities --------


def validate_references(edges, tool_ids, indicator_ids, dimension_ids, task_ids):
    errors = []

    for e in edges:
        src = e["source"]
        tgt = e["target"]

        # Check source exists
        if not (src in tool_ids or src in indicator_ids or src in dimension_ids or src in task_ids):
            errors.append(f"Missing source node: {src}")

        # Check target exists
        if not (tgt in tool_ids or tgt in indicator_ids or tgt in dimension_ids or tgt in task_ids):
            errors.append(f"Missing target node: {tgt}")

    return errors


def find_orphans(nodes, edges):
    referenced = set()

    for e in edges:
        referenced.add(e["source"])
        referenced.add(e["target"])

    orphans = [n["id"] for n in nodes if n["id"] not in referenced]
    return orphans


# ---------- Main ----------


def main():
    nodes = []
    edges = []

    # Dimensions
    for data in load_json_files(DIMENSIONS_DIR):
        nodes.append(build_dimension_node(data))

    # Indicators
    for data in load_json_files(INDICATORS_DIR):
        slug = slug_from_uri(data["@id"])
        INDICATOR_MAP[slug] = slug
        if "abbreviation" in data:
            INDICATOR_MAP[data["abbreviation"]] = slug

        nodes.append(build_indicator_node(data))
        edges.extend(extract_indicator_edges(data))

    # Tools
    for data in load_json_files(TOOLS_DIR):
        slug = slug_from_uri(data["@id"])
        TOOL_MAP[slug] = slug
        # Also map tool name if useful
        if "name" in data:
            TOOL_MAP[data["name"].lower().replace(" ", "-")] = slug

        nodes.append(build_tool_node(data))
        edges.extend(extract_tool_edges(data))

    # Tasks
    for path in TASKS_DIR.glob("*.md"):
        task = parse_task_markdown(path)
        nodes.append(build_task_node(task))
        edges.extend(extract_task_edges(task))

    tool_ids = set()
    indicator_ids = set()
    dimension_ids = set()
    task_ids = set()

    for n in nodes:
        if n["type"] == "tool":
            tool_ids.add(n["id"])
        elif n["type"] == "indicator":
            indicator_ids.add(n["id"])
        elif n["type"] == "dimension":
            dimension_ids.add(n["id"])
        elif n["type"] == "task":
            task_ids.add(n["id"])

    errors = validate_references(edges, tool_ids, indicator_ids, dimension_ids, task_ids)
    if errors:
        print("\nReference validation errors:")
        for e in errors:
            print(" -", e)
    else:
        print("All references valid.")

    orphans = find_orphans(nodes, edges)

    if orphans:
        print("\nOrphan nodes:")
        for o in orphans:
            print(" -", o)

    graph = {"nodes": nodes, "edges": edges}

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2, ensure_ascii=False)

    print(f"Exported {len(nodes)} nodes and {len(edges)} edges.")


if __name__ == "__main__":
    main()
