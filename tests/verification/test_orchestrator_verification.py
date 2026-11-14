"""
Verification Test: test_orchestrator_verification.py
Subsystem: ORC / Orchestrator & End-to-End Pipeline
Description: Executes the full orchestration pipeline on models in 'examples'
             and compares the output files against the golden templates.
"""

import pytest
from pathlib import Path
import shutil

from src.subsystems.beh.parser import parse_graph
from src.subsystems.beh.compiler import compile_behavior_ir, write_ir_file
import src.subsystems.cod.rs_table as rs_table_mod
import src.subsystems.cod.action_table as action_table_mod

EXAMPLES_DIR = Path("examples")
GOLDEN_TEMPLATE_DIR = Path("tests/verification/resources/golden_template")
VERIFICATION_OUTPUT_DIR = Path("output/verification_test")

@pytest.fixture(autouse=True)
def setup_and_teardown(monkeypatch):
    ir_dir = VERIFICATION_OUTPUT_DIR / "ir_files"
    
    monkeypatch.setattr(rs_table_mod, "IR_FILE_PATH", ir_dir)
    monkeypatch.setattr(rs_table_mod, "OUTPUT_PATH", VERIFICATION_OUTPUT_DIR)
    
    monkeypatch.setattr(action_table_mod, "IR_FILE_PATH", ir_dir)
    monkeypatch.setattr(action_table_mod, "OUTPUT_PATH", VERIFICATION_OUTPUT_DIR)
    
    VERIFICATION_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ir_dir.mkdir(parents=True, exist_ok=True)
    
    yield
    
    if VERIFICATION_OUTPUT_DIR.exists():
        shutil.rmtree(VERIFICATION_OUTPUT_DIR)

def test_full_orchestration_golden_verification():
    """
    Runs the complete parsing, compilation, and code generation pipeline
    on XML files found in 'examples/' and verifies the output matches the golden template.
    """
    xml_files = list(EXAMPLES_DIR.glob("**/*.xml"))
    assert xml_files, f"No input PLCOpen XML files found in '{EXAMPLES_DIR}' directory."

    ir_dir = VERIFICATION_OUTPUT_DIR / "ir_files"

    for xml_path in xml_files:
        # 1. Parse and compile behavior (BEH)
        pou_name, nodes, incoming, outgoing = parse_graph(str(xml_path))
        behavior_ir = compile_behavior_ir(nodes, incoming, outgoing)
        ir_filename = ir_dir / f"{pou_name}.ir"
        write_ir_file(behavior_ir, str(ir_filename))

        assert ir_filename.exists(), f"Intermediate representation (.ir) file was not generated for {xml_path}."

    # 2. Generate code (COD)
    rs_table_mod.write_rstable_file()
    action_table_mod.write_actiontable_file()

    # 3. Compare with golden templates
    gen_rs_file = VERIFICATION_OUTPUT_DIR / "rs_table.py"
    golden_rs_file = GOLDEN_TEMPLATE_DIR / "rs_table.py"

    gen_action_file = VERIFICATION_OUTPUT_DIR / "action_table.py"
    golden_action_file = GOLDEN_TEMPLATE_DIR / "action_table.py"

    assert gen_rs_file.exists(), "Generated rs_table.py missing."
    assert golden_rs_file.exists(), "Golden rs_table.py template missing."
    
    assert gen_action_file.exists(), "Generated action_table.py missing."
    assert golden_action_file.exists(), "Golden action_table.py template missing."

    gen_rs_content = gen_rs_file.read_text(encoding="utf-8").strip()
    golden_rs_content = golden_rs_file.read_text(encoding="utf-8").strip()

    gen_action_content = gen_action_file.read_text(encoding="utf-8").strip()
    golden_action_content = golden_action_file.read_text(encoding="utf-8").strip()

    assert gen_rs_content == golden_rs_content, "Generated rs_table does not match golden template."
    assert gen_action_content == golden_action_content, "Generated action_table does not match golden template."