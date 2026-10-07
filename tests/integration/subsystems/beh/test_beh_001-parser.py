from __future__ import annotations
import json
from pathlib import Path
import pytest

from src.subsystems.beh.parser import parse_graph

RESOURCES_DIR = Path(__file__).parent / "resources"
XML_DIR = RESOURCES_DIR / "xml"
JSON_DIR = RESOURCES_DIR / "json"

def get_valid_test_cases() -> list[str]:
    """Automatically discover valid test cases from XML files in resources/xml/ (excluding error_ prefix)."""
    if not XML_DIR.exists():
        return []
    return [p.stem for p in XML_DIR.glob("*.xml") if not p.stem.startswith("error_")]

def get_error_test_cases() -> list[str]:
    """Automatically discover error test cases from XML files starting with error_."""
    if not XML_DIR.exists():
        return []
    return [p.stem for p in XML_DIR.glob("error_*.xml")]

@pytest.mark.parametrize("case_name", get_valid_test_cases())
def test_parse_graph_golden_json(case_name: str) -> None:
    xml_path = XML_DIR / f"{case_name}.xml"
    json_path = JSON_DIR / f"{case_name}.json"

    assert xml_path.exists(), f"Missing XML file: {xml_path}"
    assert json_path.exists(), f"Missing expected JSON file: {json_path}"

    # 1. Parse the XML using the parser
    pou_name, nodes, incoming, outgoing = parse_graph(str(xml_path))

    # 2. Load the expected result from the JSON
    with open(json_path, "r", encoding="utf-8") as f:
        expected_data = json.load(f)

    # 3. Serialize generated ASTNodes into a comparable dictionary format
    serialized_nodes = {}
    for node_id, node in nodes.items():
        serialized_nodes[node_id] = {
            "local_id": node.local_id,
            "kind": node.kind,
            "name": node.name,
            "initial": node.initial,
            "condition": node.condition,
            "target_name": node.target_name,
            "actions": node.actions,
        }

    generated_data = {
        "pou_name": pou_name,
        "nodes": serialized_nodes,
        "incoming": incoming,
        "outgoing": outgoing,
    }

    # 4. Strict structural comparison against the expected JSON
    assert generated_data == expected_data

@pytest.mark.parametrize("case_name", get_error_test_cases())
def test_parse_graph_errors(case_name: str) -> None:
    xml_path = XML_DIR / f"{case_name}.xml"
    assert xml_path.exists(), f"Missing error XML file: {xml_path}"

    with pytest.raises(ValueError):
        parse_graph(str(xml_path))