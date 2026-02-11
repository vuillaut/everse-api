import re
import yaml
from pathlib import Path
from typing import Any, Dict, List, Set


def parse_task_markdown(file_path: Path) -> Dict[str, Any]:
    """
    Parse a task markdown file and extract metadata and tool references.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract YAML frontmatter
    frontmatter = {}
    frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if frontmatter_match:
        yaml_content = frontmatter_match.group(1)
        frontmatter = yaml.safe_load(yaml_content)
        body = content[frontmatter_match.end() :]
    else:
        body = content

    # Extract tool references {% tool "tool_name" %}
    # The tool name might be in double or single quotes
    tool_pattern = r'{%\s*tool\s+["\']([^"\']+)["\']\s*%}'
    tools = re.findall(tool_pattern, body)

    # Also search in frontmatter just in case (though they are usually in body)
    # but the user specifically mentioned the {% tool "..." %} syntax.

    # deduplicate tools
    unique_tools = sorted(list(set(tools)))

    # Handle both "quality_indicators" and "indicators"
    q_indicators = frontmatter.get("quality_indicators")
    if q_indicators is None:
        q_indicators = frontmatter.get("indicators", [])

    result = {
        "id": frontmatter.get("page_id", file_path.stem),
        "name": frontmatter.get("title", file_path.stem),
        "description": frontmatter.get("description", ""),
        "tools": unique_tools,
        "quality_indicators": q_indicators,
        "related_pages": frontmatter.get("related_pages", {}),
        "metadata": frontmatter,
    }

    return result


if __name__ == "__main__":
    # Test with a file
    test_file = Path("data/tasks/documenting_code.md")
    if test_file.exists():
        import json

        data = parse_task_markdown(test_file)
        print(json.dumps(data, indent=2))
