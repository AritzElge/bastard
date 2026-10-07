from __future__ import annotations
from pathlib import Path
import pytest

from src.subsystems.beh.parser import parse_graph
from src.subsystems.beh.compiler import compile_behavior_ir, write_ir_file

RESOURCES_DIR = Path(__file__).parent / "resources"

def get_test_cases() -> list[str]:
    """Descubre automáticamente los casos de prueba a partir de los XML en xml/."""
    xml_files = (RESOURCES_DIR / "xml").glob("case_*.xml")
    return [p.stem for p in xml_files]

def read_ir_file_content(filepath: Path) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read().strip()

@pytest.mark.parametrize("case_name", get_test_cases())
def test_beh_compiler_golden_files(case_name: str, tmp_path: Path) -> None:
    xml_path = RESOURCES_DIR / "xml" / f"{case_name}.xml"
    expected_ir_path = RESOURCES_DIR / "ir" / f"{case_name}.ir"

    assert xml_path.exists(), f"Falta el fichero XML: {xml_path}"
    assert expected_ir_path.exists(), f"Falta el fichero esperado .ir: {expected_ir_path}"

    # 1. Compilación del XML a BehaviorIR
    _, nodes, incoming, outgoing = parse_graph(str(xml_path))
    generated_ir = compile_behavior_ir(nodes, incoming, outgoing)

    # 2. Serialización a fichero temporal .ir
    tmp_ir_path = tmp_path / f"{case_name}.ir"
    write_ir_file(generated_ir, str(tmp_ir_path))

    # 3. Comparación textual determinista del contenido del .ir
    generated_content = read_ir_file_content(tmp_ir_path)
    expected_content = read_ir_file_content(expected_ir_path)

    assert generated_content == expected_content
