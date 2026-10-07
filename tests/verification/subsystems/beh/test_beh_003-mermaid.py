from __future__ import annotations
from pathlib import Path
import pytest

from src.subsystems.beh.parser import parse_graph
from src.subsystems.beh.mermaid import build_edges

RESOURCES_DIR = Path(__file__).parent / "resources"

def get_test_cases() -> list[str]:
    xml_dir = RESOURCES_DIR / "xml"
    if not xml_dir.exists():
        return []
    return [p.stem for p in xml_dir.glob("*.xml") if not p.stem.startswith("error_")]
@pytest.mark.parametrize("case_name", get_test_cases())
def test_beh_mermaid_golden_files(case_name: str) -> None:
    xml_path = RESOURCES_DIR / "xml" / f"{case_name}.xml"
    expected_mmd_path = RESOURCES_DIR / "mmd" / f"{case_name}.mmd"

    assert xml_path.exists(), f"Falta el fichero XML: {xml_path}"
    assert expected_mmd_path.exists(), f"Falta el fichero Mermaid esperado: {expected_mmd_path}"

    # 1. Parseo del XML
    _, nodes, incoming, outgoing = parse_graph(str(xml_path))

    # 2. Construcción de los datos para el diagrama Mermaid
    steps, edges, initial = build_edges(nodes, incoming, outgoing)

    # 3. Simulación de generación de Mermaid en memoria (sin escribir en disco)
    lines = []
    lines.append("stateDiagram")
    lines.append(f"    %% {case_name}")

    for s in sorted(steps):
        lines.append(f"    state \"{s}\" as {s}")

    for s in sorted(initial):
        lines.append(f"    [*] --> {s}")
    
    for src, dst, cond in sorted(edges):
        lines.append(f"    {src} --> {dst}: {cond}")

    generated_mermaid = "\n".join(lines) + "\n"

    # Guarda el Mermaid generado de forma dinámica
    generated_mmd_path = RESOURCES_DIR / "mmd" / f"{case_name}_generated.mmd"
    generated_mmd_path.write_text(generated_mermaid, encoding="utf-8")
    # 4. Carga del Mermaid esperado
    expected_mermaid = expected_mmd_path.read_text(encoding="utf-8")

    # 5. Validación estricta y determinista
    assert generated_mermaid.strip() == expected_mermaid.strip()

