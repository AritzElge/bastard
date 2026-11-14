"""
Integration Test: test_cod_001-generation.py
Subsystem: Code Generator (COD)
Description: Validates end-to-end code generation for rs_table and action_table
             using real .ir resource files from tests/integration/subsystems/cod/resources/ir/
"""

import pytest
from pathlib import Path
from src.subsystems.cod import rs_table, action_table

# Resource and output directories for testing
TEST_IR_DIR = Path("tests/integration/subsystems/cod/resources/ir")
TEST_OUTPUT_DIR = Path("output/test_grafcet")

@pytest.fixture(autouse=True)
def setup_and_teardown(monkeypatch):
    """
    Configures COD modules to use test resource directories and cleans up after tests.
    """
    monkeypatch.setattr(rs_table, "IR_FILE_PATH", TEST_IR_DIR)
    monkeypatch.setattr(rs_table, "OUTPUT_PATH", TEST_OUTPUT_DIR)
    
    monkeypatch.setattr(action_table, "IR_FILE_PATH", TEST_IR_DIR)
    monkeypatch.setattr(action_table, "OUTPUT_PATH", TEST_OUTPUT_DIR)
    
    # Ensure test output directory exists
    TEST_OUTPUT_DIR.mkdir
    
    
    yield
    
    # Optional cleanup of generated files
    for file in TEST_OUTPUT_DIR.glob("*.py"):
        file.unlink()
    if TEST_OUTPUT_DIR.exists():
        TEST_OUTPUT_DIR.rmdir()


def test_get_irfile_list():
    """
    Verifies that all expected IR test cases are discovered.
    """
    files = rs_table.get_irfile_list()
    file_names = {Path(f).name for f in files}
    
    expected_files = {
        "case_03_divergence_convergence.ir"
    }
    
    assert expected_files.issubset(file_names)


def test_rs_table_generation():
    """
    Tests the complete generation phase for the R/S table module.
    """
    rs_table.write_rstable_file()
    
    output_file = TEST_OUTPUT_DIR / "rs_table.py"
    assert output_file.exists()
    
    content = output_file.read_text(encoding="utf-8")
    assert "def rstable_gcase_03_divergence_convergence" in content
    assert "def rs_table" in content


def test_action_table_generation():
    """
    Tests the complete generation phase for the Action table module.
    """
    action_table.write_actiontable_file()
    
    output_file = TEST_OUTPUT_DIR / "action_table.py"
    assert output_file.exists()
    
    content = output_file.read_text(encoding="utf-8")
    assert "def actiontable_gcase_03_divergence_convergence" in content
    assert "def action_table" in content