"""
Module: rs_table.py
Subsystem: Code Generator (COD)
Source of Truth: docs/implementation/subsystems/cod/SSysID-COD-MOD-rs-table.md
Author: Aritz Elgezabal
"""

from typing import List, Dict, Any
from pathlib import Path

from src.subsystems.cod.python_backend import PYTHON_BACKEND_DICT

# Configuration constants:
IR_FILE_PATH: Path = Path("ir_files/")
OUTPUT_PATH: Path = Path("output/grafcet/")

# Generation Backends
BACKENDS = {
    "python": PYTHON_BACKEND_DICT,
    #"gcc": GCC_BACKEND_DICT
}

def create_rstable_output_file():
    """
    Creates the output directory if it does not exist and initializes the rs_table output file.
    """
    # 1. Ensure output directory exists:
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    # 2. Initialize output file (python as default) match-case to be implemented later
    output_file_path = OUTPUT_PATH / "rs_table.py"

    # Explicit file creation/truncation for the generation phase
    with open(output_file_path, "w", encoding="utf-8") as f:
        pass

    return output_file_path

def get_irfile_list() -> List[str]:
    """
    Gets the list of ir files inside the IR_FILE_PATH
    """
    file_list: List[str] = []
    
    # 1. Load file list in IR_FILES_PATH
    for file_path in IR_FILE_PATH.glob("*.ir"):
        file_list.append(str(file_path))
    
    # 2. return file_list
    return file_list

def get_line_purpose(line: str) -> str:
    """
    Determines whether the given line corresponds to a SET or RESET rule.
    Expected format: step.<StepName>.sets = [...] or step.<StepName>.resets = [...]
    """
    ret_val: str = ""
    if ".sets" in line:
        ret_val = "SET"
    elif ".resets" in line:
        ret_val = "RESET"
    else:
        ret_val = "UNKNOWN"
    
    return ret_val

def get_rstable_function_name(rs_table_name: str):
    """
    Gets the name that the function representing the ir will have
    """
    rs_table_name = "rstable_g" + rs_table_name

    return rs_table_name

def build_rstable_file_header_by_backend(backend: str = "python"):
    """
    Gets the template for the file header
    """
    backend_config = BACKENDS[backend]
    file_header_template = backend_config["templates"]["rstable_file_header"]
    file_header_template = file_header_template.format(
        version_major_number=2,
        version_minor_number=0,
        version_build_number=0)

    return file_header_template

def build_rstable_function_header_by_backend(rstable_function_name: str, backend: str = "python"):
    """
    Gets the template for the function header and builds the function header
    """
    backend_config = BACKENDS[backend]
    header_template = backend_config["templates"]["function_header"]
    header_code = header_template.format(name=rstable_function_name)
    
    return header_code

def build_rstable_function_call_by_backend(rstable_function_name: str, backend: str = "python"):
    """
    Gets the tempate for the function call and builds the function call
    """
    backend_config = BACKENDS[backend]
    function_call_template = backend_config["templates"]["function_call"]
    function_call_code = function_call_template.format(name=rstable_function_name)

    return function_call_code



def build_rstable_function_bottom_by_backend(backend: str = "python"):
    """
    Gets the function bottom template
    """

    backend_config = BACKENDS[backend]
    file_bottom_template = backend_config["templates"]["function_bottom"]

    return file_bottom_template

def build_rstable_condition_line(step_name_code: str, condition_code: str, rule_type_code:str, backend: str = "python"):
    """
    Builds the complete SET or RESET condition line using the backend templates.
    """

    backend_config = BACKENDS[backend]
    condition_template: str = backend_config["templates"][rule_type_code]
    condition_lines = condition_template.format(condition=condition_code, step=step_name_code)

    return condition_lines

def build_rstable_condition_token(token: str, backend: str = "python"):
    """
    builds the token of the condition line
    """

    backend_config = BACKENDS[backend]
    if token in backend_config["operator"]:
        token = backend_config["operator"][token]
    elif token.startswith("Step"):
        token_id = token.replace("Step", "") # re.fullmatch(r"Step(\d+)", token) ???
        step_template = backend_config["templates"]["step_id"]
        token = step_template.format(step_id=token_id)

    return token

def write_rstable_file_header(output_file_path: str):
    """
    Writes rstable file header
    """
    file_header_code: str = build_rstable_file_header_by_backend()
    # Not yet decided how imports will be known...

    write_rstable_line(file_header_code, output_file_path)

    return None

def write_rstable_function_bottom(output_file_path: str):
    """
    writes the function bottom for the rstable function
    """
    function_bottom_code: str = build_rstable_function_bottom_by_backend()

    write_rstable_line(function_bottom_code, output_file_path)

    return None

def write_rstable_line(code_line: str, output_file_path: str):
    """
    writes code on rstable file
    """
    with open(output_file_path, "a", encoding="utf-8") as rstable_file:
        rstable_file.write(code_line + "\n")
    
    return None

def write_rstable_function_header(rs_table_name: str, output_file_path: str, is_main: bool = False):
    """
    Creates the header of the rstable function
    """
    if is_main:
            rstable_function_name = rs_table_name
    else:
        rstable_function_name: str = get_rstable_function_name(rs_table_name)

    header_code: str = build_rstable_function_header_by_backend(rstable_function_name)

    write_rstable_line(header_code, output_file_path)

    return None

def parse_rstable_line(cleaned_line: str):
    """
    Parses a fixed IR line format: step.<StepName>.<type> = [<condition>]
    Returns: step_name (str), rule_type (str), condition (str)
    """
    # 1. Split by '=' to isolate conditions from the rest
    left, right = cleaned_line.split("=", 1)
    
    # 2. Split left side by dot (.)
    # Example: "step.Step0.sets" -> ["step", "Step0", "sets"]
    parts = left.strip().split(".")
    step_name = parts[1]
    rule_type = parts[2]  # "sets" or "resets"
    
    # 3. Clean "[" and "]" from condition
    condition = right.strip()
    if condition.startswith("[") and condition.endswith("]"):
        condition = condition[1:-1].strip()
        
    return step_name, rule_type, condition

def parse_rstable_condition(condition: str):
    """
    parses the condition string
    """
    
    condition_code: str = ""
    condition = condition.replace("(", " ( ").replace(")", " ) ")
    condition_list = condition.split()

    for token in condition_list:

        token = build_rstable_condition_token(token)

        condition_code += token

    return condition_code

def write_rstable_condition_code(step_name: str, condition: str, rule_type: str, output_file_path: str):
    """
    Writes de rstable conditional code
    """
    # 1. Get Step Number
    step_name_code = step_name.replace("Step", "")

    # 2. Parse Condition
    condition_code: str = parse_rstable_condition(condition)

    # 3. Write the condition code for each
    condition_lines: str = build_rstable_condition_line(step_name_code, condition_code, rule_type)
    write_rstable_line(condition_lines, output_file_path)

    return None

def write_rstable_from_file(file_name: str, output_file_path: str):
    """
    Reads a single .ir file, parses its rs_table rules, and appends
    the corresponding Python function to the output rs_table module.
    """
    file_path = Path(file_name)
    rs_table_name: str = file_path.stem # Extracts the name without extension

    # 1. Build the header of the function
    write_rstable_function_header(rs_table_name, output_file_path)

    # 2. Process the ir file
    with open(file_path, "r") as file:
        for line in file:
            
            cleaned_line = line.strip()
            if cleaned_line == "[ACTION_TABLE]":
                break
            
            if not cleaned_line.startswith("step."):
                continue

            step_name, rule_type, condition = parse_rstable_line(cleaned_line)

            match (rule_type):
                case "sets":
                    write_rstable_condition_code(step_name, condition, "SET", output_file_path)
                case "resets":
                    write_rstable_condition_code(step_name, condition, "RESET", output_file_path)
                case _:
                    print("ERROR: Unknown rule type")

    write_rstable_function_bottom(output_file_path)

    return None

def write_rstable_by_list(file_list: List[str], output_file_path: str):
    """
    Writes rstable functions sequentially following the file_list order.
    """
    # 1. For Filelist loop
    for ir_file in file_list:
        # write the rstable for that grafcet
        write_rstable_from_file(ir_file, output_file_path)
    
    return None

def write_rstable_list_function_header(output_file_path: str):
    """
    Writes rstable main function header
    """
    rstable_list_function_name = "rs_table"
    write_rstable_function_header(rstable_list_function_name, output_file_path, is_main=True)

    return None

def write_rstable_function_call(rstable_function_name: str, output_file_path: str):
    """
    Writes call to a rstable function
    """
    function_call_code: str = build_rstable_function_call_by_backend(rstable_function_name)

    write_rstable_line(function_call_code, output_file_path)

    return None

def write_rstable_list(file_list: List[str], output_file_path: str):
    """
    Helper function for write_rstable_file function.
    It will generate the ending of the rstable file with the calls
    for the rstable of each ir loaded.
    """
    # 1. Write function header
    write_rstable_list_function_header(output_file_path)

    # 2. For Filelist loop
    for ir_file in file_list:
        file_path = Path(ir_file)
        rs_table_name: str = file_path.stem # Extracts the name without extension
        rs_table_function_name: str = get_rstable_function_name(rs_table_name)
        # 1.a write ir function call
        write_rstable_function_call(rs_table_function_name, output_file_path)
    
    write_rstable_function_bottom(output_file_path)
    
    return None

def write_rstable_file():
    """
    Main function for rstable file generation.
    """
    # 1. Get the grafcet list from IR_FILES_PATH
    file_list: List[str] = get_irfile_list()
    # 2. Create rstable output file
    output_file_path: str = create_rstable_output_file()
    # 3. Write the header of the rstable output file
    write_rstable_file_header(output_file_path)
    # 4. Write the rs_table for each grafcet using the list as a guide
    write_rstable_by_list(file_list, output_file_path)
    # 5. Write the main rs_table using the list
    write_rstable_list(file_list, output_file_path)

    return None