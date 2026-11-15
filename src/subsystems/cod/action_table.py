"""
Module: action_table.py
Subsystem: Code Generator (COD) - Backend Definitions
Source of Truth: docs/implementation/subsystems/cod/SSysID-COD-MOD-action-table.md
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

def create_actiontable_output_file():
    """
    Creates the output directory if it does not exist and initializes the action-table output file.
    """
    # 1. Ensure output directory exists:
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    # 2. Initialize output file (python as default) match-case to be implemented later
    output_file_path = OUTPUT_PATH / "action_table.py"

    # Explicit file creation/truncation for the generation phase
    with open(output_file_path, "w", encoding="utf-8") as f:
        pass

    return output_file_path

def build_actiontable_file_header_by_backend(backend: str = "python"):
    """
    Gets the template for the file header
    """
    backend_config = BACKENDS[backend]
    file_header_template = backend_config["templates"]["actiontable_file_header"]
    file_header_template = file_header_template.format(
        version_major_number=2,
        version_minor_number=0,
        version_build_number=0)

    return file_header_template

def write_actiontable_file_header(output_file_path: str):
    """
    Writes actiontable file header
    """
    file_header_code: str = build_actiontable_file_header_by_backend()
    
    write_actiontable_line(file_header_code, output_file_path)

    return None

def parse_action_line(cleaned_line: str, actions_data: Dict):
    """
    Parses a fixed IR line format: action.<ActionName>.<attribute> = <value>
    Returns: actions_data structure
    """
    # 1. Separate by "=":
    left, right = cleaned_line.split("=")

    # 2. Get action_name and attribute
    parts = left.strip().split(".")
    action_name = parts[1]
    attribute = parts[2]
    value = right.strip()

    # 3. Initialice structure if it doesn't exist
    if action_name not in actions_data:
            actions_data[action_name] = {}
    
    # 4. Save attribute
    actions_data[action_name][attribute] = value

    return actions_data

def get_actiontable_function_name(action_table_name: str):
    """
    Gets the name that the function representing the ir will have
    """
    action_table_name = "actiontable_g" + action_table_name

    return action_table_name

def build_actiontable_function_bottom_by_backend(backend: str = "python"):
    """
    Gets the function bottom template
    """

    backend_config = BACKENDS[backend]
    file_bottom_template = backend_config["templates"]["function_bottom"]

    return file_bottom_template

def write_actiontable_function_bottom(output_file_path: str):
    """
    Writes the function bottom for the actiontable function
    """
    function_bottom_code: str = build_actiontable_function_bottom_by_backend()

    write_actiontable_line(function_bottom_code, output_file_path)

    return None


def build_actiontable_function_header_by_backend(actiontable_function_name: str, backend: str = "python"):
    """
    Gets the template for the function header and builds the function header
    """
    backend_config = BACKENDS[backend]
    header_template = backend_config["templates"]["function_header"]
    header_code = header_template.format(name=actiontable_function_name)
    
    return header_code

def write_actiontable_line(code_line: str, output_file_path: str):
    """
    writes code on actiontable file
    """
    with open(output_file_path, "a", encoding="utf-8") as actiontable_file:
        actiontable_file.write(code_line + "\n")
    
    return None

def write_actiontable_function_header(action_table_name: str, output_file_path: str, is_main = False):
    """
    Creates the header of the actiontable function
    """
    if is_main:
        actiontable_function_name = action_table_name
    else:
        actiontable_function_name: str = get_actiontable_function_name(action_table_name)

    header_code: str = build_actiontable_function_header_by_backend(actiontable_function_name)

    write_actiontable_line(header_code, output_file_path)

    return None

def build_action_condition_token(token: str, backend: str) -> str:
    """
    Translates condition tokens or step references for action rules using backend configuration
    """
    backend_config = BACKENDS[backend]

    if token in backend_config["operator"]:
        token = backend_config["operator"][token]
    elif token.startswith("Step"):
        token_id = token.replace("Step", "")
        step_template = backend_config["templates"]["step_id"]
        token = step_template.format(step_id=token_id)
    
    return token

def parse_action_condition(condition: str, backend: str) -> str:
    """
    Parses and translates an action condition string using backend tokens
    """
    if not condition or condition == "None":
        return ""
    
    condition = condition.replace("(", " ( ").replace(")", " ) ")
    tokens = condition.split()
    condition_code = ""
    for token in tokens:
        token = build_action_condition_token(token,backend)
        condition_code = condition_code + token
    
    return condition_code

def build_action_trigger_stages_expr(trigger_stages: str, backend: str) -> str:
    """
    Builds the logical expression for the trigger stages using backend templates and operators
    """
    backend_config = BACKENDS[backend]
    clean_stages = trigger_stages.strip("[]")
    
    stages_list = []
    if clean_stages:
            raw_list = clean_stages.split(",")
            for s in raw_list:
                stages_list.append(s.strip())
    
    stage_conditions = []
    for stage in stages_list:
        step_id = stage.replace("Step", "")
        step_template = backend_config["templates"]["step_id"]
        step_template = step_template.format(step_id=step_id)

        stage_conditions.append(step_template)
    and_op = backend_config["operator"].get("AND", " and ")
    
    stages_expr = ""
    if stage_conditions:
        and_op = backend_config["operator"].get("AND", " and ")
        stages_expr = and_op.join(stage_conditions)
    else:
        stages_expr = ""

    return stages_expr



def build_action_full_condition(stages_expr: str, parsed_condition: str, backend: str) -> str:
    """
    Combines trigger stages expression and custom condition into a single conditional statemnt
    """
    if stages_expr and parsed_condition:
        return f"({stages_expr}) and ({parsed_condition})"
    elif stages_expr:
        return stages_expr
    elif parsed_condition:
        return parsed_condition
    else:
        return "True"

def build_action_if_line_by_backend(full_condition: str, backend: str) -> str:
    """
    Gets the template for the action if condition line and builds it
    """
    backend_config = BACKENDS[backend]
    code_line = backend_config["templates"]["action_if"]
    code_line = code_line.format(condition=full_condition)

    return code_line

def build_action_statement_line_by_backend(statement: str, backend: str) -> str:
    """
    Gets the template for the action statement line and builds it
    """
    backend_config = BACKENDS[backend]
    
    code_line = backend_config["templates"]["action_statement"]
    code_line = code_line.format(statement=statement)

    return code_line

def build_action_else_line_by_backend(backend: str) -> str:
    """
    Gets the template for the action else clause line
    """
    backend_config = BACKENDS[backend]
    
    code_line = backend_config["templates"]["action_else"]

    return code_line

def build_action_else_statement_line_by_backend(else_statement: str, backend: str) -> str:
    """
    Gests the template for the action else statment line and builds it
    """
    backend_config = BACKENDS[backend]
    
    code_line = backend_config["templates"]["action_else_statement"]
    code_line = code_line.format(else_statement=else_statement)

    return code_line

def build_action_code_lines(full_condition: str, statement: str, else_statement: str, backend: str) -> List[str]:
    """
    Builds the complete list of indented code lines for the action block using backend templates
    """
    code_lines = [build_action_if_line_by_backend(full_condition, backend)]
    if statement != "None" and statement:
        code_lines.append(build_action_statement_line_by_backend(statement, backend))
    
    if else_statement != "None" and else_statement:
        code_lines.append(build_action_else_line_by_backend(backend))
        code_lines.append(build_action_else_statement_line_by_backend(else_statement, backend))
    
    return code_lines

def build_action_code_by_backend(attrs: Dict[str, str], backend: str = "python") -> List[str]:
    """
    Builds the complete action block lines using backend templates/operators.
    """
    backend_config = BACKENDS[backend]

    trigger_stages = attrs.get("trigger_stages", "[]")
    condition = attrs.get("condition", "None")
    statement = attrs.get("statement", "None")
    else_statement = attrs.get("else_statement", "None")

    # 1. Parse trigger stages
    stages_expr = build_action_trigger_stages_expr(trigger_stages, backend)

    # 2. Parse custom condition
    parsed_condition = parse_action_condition(condition, backend)

    # 3. Combine stages and condition
    full_condition = build_action_full_condition(stages_expr, parsed_condition, backend)

    # 4. Generate code lines
    code_lines = build_action_code_lines(full_condition, statement, else_statement, backend)

    return code_lines
    

def write_action_code(action_name: str, attrs: Dict[str, str], output_file_path: str):
    """
    Builds and writes the compete conditional block for an action rule using backend templates.
    """
    code_lines = build_action_code_by_backend(attrs)
    for line in code_lines:
        write_actiontable_line(line, output_file_path)
    
    return None

def write_actiontable_from_file(file_name: str, output_file_path: str):
    """
    Reads a single .ir file, parses its action-table rules, and appends
    the corresponding Python function to the output action-table module.
    """
    file_path = Path(file_name)
    actiontable_name: str = file_path.stem # Extracts the name without extension

    # 1. Build the header of the function
    write_actiontable_function_header(actiontable_name, output_file_path)

    # 2. Process the ir file
    actions_data = {}
    with open(file_path, "r") as file:
        for line in file:
            
            cleaned_line = line.strip()
            
            if not cleaned_line.startswith("action."):
                continue

            actions_data = parse_action_line(cleaned_line, actions_data)

    # 3. Write action code for each collected action            
    for action_name, attrs in actions_data.items():
        write_action_code(action_name, attrs, output_file_path)

    write_actiontable_function_bottom(output_file_path)

    return None

def write_actiontable_by_list(file_list: List[str], output_file_path: str):
    """
    Writes action-table functions sequentially following the file_list order.
    """
    # 1. For Filelist loop
    for ir_file in file_list:
        # write the action-table for that grafcet
        write_actiontable_from_file(ir_file, output_file_path)
    
    return None

def write_actiontable_list_function_header(output_file_path: str):
    """
    Writes actiontable main function header
    """
    actiontable_list_function_name = "action_table"
    write_actiontable_function_header(actiontable_list_function_name, output_file_path, is_main=True)

    return None

def build_actiontable_function_call_by_backend(actiontable_function_name: str, backend: str = "python"):
    """
    Gets the tempate for the function call and builds the function call
    """
    backend_config = BACKENDS[backend]
    function_call_template = backend_config["templates"]["function_call"]
    function_call_code = function_call_template.format(name=actiontable_function_name)

    return function_call_code

def write_actiontable_function_call(rstable_function_name: str, output_file_path: str):
    """
    Writes call to a actiontable function
    """
    function_call_code: str = build_actiontable_function_call_by_backend(rstable_function_name)

    write_actiontable_line(function_call_code, output_file_path)

    return None

def write_actiontable_list(file_list: List[str], output_file_path: str):
    """
    Helper function for write_actiontable_file function.
    It will generate the ending of the actiontable file with the calls
    for the actiontable of each ir loaded.
    """
    # 1. Write function header
    write_actiontable_list_function_header(output_file_path)

    # 2. For Filelist loop
    for ir_file in file_list:
        file_path = Path(ir_file)
        action_table_name: str = file_path.stem # Extracts the name without extension
        action_table_function_name: str = get_actiontable_function_name(action_table_name)
        # 1.a write ir function call
        write_actiontable_function_call(action_table_function_name, output_file_path)
    
    write_actiontable_function_bottom(output_file_path)
    
    return None

def write_actiontable_file():
    """
    Main function for action-table file generation.
    """
    # 1. Get the grafcet list from IR_FILES_PATH
    file_list: List[str] = get_irfile_list()
    # 2. Create action-table output file
    output_file_path: str = create_actiontable_output_file()
    # 3. Write the header of the action-table output file
    write_actiontable_file_header(output_file_path)
    # 4. Write the action-table for each grafcet using the list as a guide
    write_actiontable_by_list(file_list, output_file_path)
    # 5. Write the main action-table using the list
    write_actiontable_list(file_list, output_file_path)

    return None