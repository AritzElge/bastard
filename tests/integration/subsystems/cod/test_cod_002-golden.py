"""
Integration Test: test_cod_002-golden.py
Subsystem: Code Generator (COD)
Description: Compares generated code from IR resources with golden reference files
             in tests/integration/subsystems/cod/resources/golden/
"""

import pytest
from pathlib import Path
from src.subsystems.cod import rs_table, action_table

TEST_IR_DIR = Path("tests/integration/subsystems/cod/resources/ir")
TEST_GOLDEN_DIR = Path("tests/integration/subsystems/cod/resources/golden")
TEST_OUTPUT_DIR = Path("output/test_cod_golden")

@pytest.fixture(autouse=True)
def setup_and_teardown(monkeypatch):
    monkeypatch.setattr(rs_table, "IR_FILE_PATH", TEST_IR_DIR)
    monkeypatch.setattr(rs_table, "OUTPUT_PATH", TEST_OUTPUT_DIR)
    
    monkeypatch.setattr(action_table, "IR_FILE_PATH", TEST_IR_DIR)
    monkeypatch.setattr(action_table, "OUTPUT_PATH", TEST_OUTPUT_DIR)
    
    TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    yield
    
    for file in TEST_OUTPUT_DIR.glob("*.py"):
        file.unlink()
    if TEST_OUTPUT_DIR.exists():
        TEST_OUTPUT_DIR.rmdir()


def test_rs_table_golden_comparison():
    """
    Generates rs_table.py from IR and compares it with the golden reference file.
    """
    rs_table.write_rstable_file()
    
    generated_file = TEST_OUTPUT_DIR / "rs_table.py"
    golden_file = TEST_GOLDEN_DIR / "rs_table.py"
    
    assert generated_file.exists(), "Generated rs_table.py does not exist."
    assert golden_file.exists(), "Golden rs_table.py does not exist."
    
    generated_content = generated_file.read_text(encoding="utf-8")
    golden_content = golden_file.read_text(encoding="utf-8")
    
    assert generated_content.strip() == golden_content.strip()


def test_action_table_golden_comparison():
    """
    Generates action_table.py from IR and compares it with the golden reference file.
    """
    action_table.write_actiontable_file()
    
    generated_file = TEST_OUTPUT_DIR / "action_table.py"
    golden_file = TEST_GOLDEN_DIR / "action_table.py"
    
    assert generated_file.exists(), "Generated action_table.py does not exist."
    assert golden_file.exists(), "Golden action_table.py does not exist."
    
    generated_content = generated_file.read_text(encoding="utf-8")
    golden_content = golden_file.read_text(encoding="utf-8")
    
    assert generated_content.strip() == golden_content.strip()
