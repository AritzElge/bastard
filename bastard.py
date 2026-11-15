# B.A.S.T.A.R.D. - Bare-metal Automated Scaffolding Tool for Architecture & Relay Development
# Complete orchestration entry point

import os
import sys
import argparse
from pathlib import Path

from src.subsystems.beh.parser import parse_graph
from src.subsystems.beh.compiler import compile_behavior_ir, write_ir_file
from src.subsystems.cod.rs_table import write_rstable_file
from src.subsystems.cod.action_table import write_actiontable_file

def main():
    parser = argparse.ArgumentParser(description="B.A.S.T.A.R.D. Orchestrator CLI")
    parser.add_argument(
        "--input-folder",
        type=str,
        default="input",
        help="Path to the directory containing PLCOpen XML files (default: input)"
    )
    parser.add_argument(
        "--output-folder",
        type=str,
        default="output/grafcet",
        help="Path to the directory where generated code and artifacts will be saved (default: output/grafcet)"
    )
    args = parser.parse_args()

    print("=== B.A.S.T.A.R.D. Orchestrator Starting ===")
    
    # 1. Define paths
    input_dir = Path(args.input_folder)
    output_dir = Path(args.output_folder)
    ir_dir = output_dir / "ir_files"
    
    # Update module-level output paths in code generator subsystems
    import src.subsystems.cod.rs_table as rs_mod
    import src.subsystems.cod.action_table as act_mod
    rs_mod.OUTPUT_PATH = output_dir
    act_mod.OUTPUT_PATH = output_dir

    input_dir.mkdir(parents=True, exist_ok=True)
    ir_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Search for XML files inside input_dir
    xml_files = list(input_dir.glob("**/*.xml"))
    
    if not xml_files:
        print(f"[WARNING] No input PLCOpen XML files found in '{input_dir}' directory (*.xml).")
        print("Please place your GRAFCET XML files in the specified input directory.")
        return

    print(f"Found {len(xml_files)} XML model(s) to compile from '{input_dir}'.")

    # 2. Stage 2 / BEH Subsystem: Parse XML & Compile to Intermediate Representation (.ir)
    for xml_path in xml_files:
        print(f"-> Parsing and compiling behavior for: {xml_path}")
        try:
            pou_name, nodes, incoming, outgoing = parse_graph(str(xml_path))
            behavior_ir = compile_behavior_ir(nodes, incoming, outgoing)
            
            ir_filename = ir_dir / f"{pou_name}.ir"
            write_ir_file(behavior_ir, str(ir_filename))
            print(f"   Generated IR: {ir_filename}")
        except Exception as e:
            print(f"[ERROR] Failed to compile {xml_path}: {e}")
            sys.exit(1)

    # 3. Stage 3 / COD Subsystem: Generate Code from IR (.py output)
    print("-> Generating code (RS tables and Action tables)...")
    try:
        write_rstable_file()
        write_actiontable_file()
        print(f"   Code generated successfully in {output_dir}/")
    except Exception as e:
        print(f"[ERROR] Code generation failed: {e}")
        sys.exit(1)

    print("=== B.A.S.T.A.R.D. Execution Complete Successfully ===")

if __name__ == "__main__":
    main()