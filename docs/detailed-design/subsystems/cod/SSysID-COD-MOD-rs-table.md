# SSysID-COD-MOD-rs-table: RS Table Code Generator Module

## 1. Overview
Responsible for parsing compiled Intermediate Representation (`.ir`) files and generating executable Python code for R/S (Reset/Set) tables corresponding to Grafcet behaviors using backend templates.

## 2. External Dependencies
- `typing` (Standard Library)
- `pathlib` (Standard Library)
- `src.subsystems.cod.python_backend` (Internal Code Generator Backend)

## 3. Function Flowcharts

### `create_rstable_output_file() -> Path`
Creates the output directory if it does not exist and initializes the rs_table output file.

```mermaid
graph TD
    START([Start]) --> A["CREATE parents=True for OUTPUT_PATH"]
    A --> B["SET output_file_path = OUTPUT_PATH / 'rs_table.py'"]
    B --> C["OPEN output_file_path in 'w' encoding='utf-8'<br/>TRUNCATE/INITIALIZE file"]
    C --> D[([End])]
```

### `get_irfile_list() -> List[str]`
Gets the list of ir files inside the IR_FILE_PATH directory.

```mermaid
graph TD
    START([Start]) --> A["CREATE file_list = []"]
    A --> B["GLOB IR_FILE_PATH for '*.ir'"]
    B --> C["APPEND file_path to file_list"]
    C --> D[([End])]
```

### `get_line_purpose(line: str) -> str`
Determines whether the given line corresponds to a SET or RESET rule.

```mermaid
graph TD
    START([Start]) --> A["CHECK '.sets' IN line"]
    A -- True --> B["SET ret_val = 'SET'"]
    A -- False --> C["CHECK '.resets' IN line"]
    C -- True --> D["SET ret_val = 'RESET'"]
    C -- False --> E["SET ret_val = 'UNKNOWN'"]
    B --> F[([End])]
    D --> F
    E --> F
```

### `get_rstable_function_name(rs_table_name: str) -> str`
Gets the name that the function representing the ir will have.

```mermaid
graph TD
    START([Start]) --> A["SET rs_table_name = 'rstable_g' + rs_table_name"]
    A --> B[([End])]
```

### `build_rstable_file_header_by_backend(backend: str = "python") -> str`
Gets the template for the file header from backend configuration.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD file_header_template = backend_config['templates']['file_header']"]
    B --> C[([End])]
```

### `build_rstable_function_header_by_backend(rstable_function_name: str, backend: str = "python") -> str`
Gets the template for the function header and builds the function header.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD header_template = backend_config['templates']['function_header']"]
    B --> C["LD header_code = header_template.format(name=rstable_function_name)"]
    C --> D[([End])]
```

### `build_rstable_function_call_by_backend(rstable_function_name: str, backend: str = "python") -> str`
Gets the template for the function call and builds the function call.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD function_call_template = backend_config['templates']['function_call']"]
    B --> C["LD function_call_code = function_call_template.format(name=rstable_function_name)"]
    C --> D[([End])]
```

### `build_rstable_function_bottom_by_backend(backend: str = "python") -> str`
Gets the function bottom template.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD file_bottom_template = backend_config['templates']['function_bottom']"]
    B --> C[([End])]
```

### `build_rstable_condition_line(step_name_code: str, condition_code: str, rule_type_code: str, backend: str = "python") -> str`
Builds the complete SET or RESET condition line using the backend templates.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD condition_template = backend_config['templates'][rule_type_code]"]
    B --> C["LD condition_lines = condition_template.format(condition=condition_code, step=step_name_code)"]
    C --> D[([End])]
```

### `build_rstable_condition_token(token: str, backend: str = "python") -> str`
Builds or translates the token of the condition line.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B{"token IN backend_config['operator']?<br/>JMPC"}
    B -- True --> C["LD token = backend_config['operator'][token]"]
    B -- False --> D{"token.startswith('Step')?<br/>JMPC"}
    D -- True --> E["LD token_id = token.replace('Step', '')<br/>LD step_template = backend_config['templates']['step_id']<br/>LD token = step_template.format(step_id=token_id)"]
    D -- False --> F
    C --> F[([End])]
    E --> F
    F[([End])]
```

### `write_rstable_file_header(output_file_path: str) -> None`
Writes rstable file header.

```mermaid
graph TD
    START([Start]) --> A["CAL build_rstable_file_header_by_backend() -> file_header_code"]
    A --> B["CAL write_rstable_line(file_header_code, output_file_path)"]
    B --> C[([End])]
```

### `write_rstable_function_bottom(output_file_path: str) -> None`
Writes the function bottom for the rstable function.

```mermaid
graph TD
    START([Start]) --> A["CAL build_rstable_function_bottom_by_backend() -> function_bottom_code"]
    A --> B["CAL write_rstable_line(function_bottom_code, output_file_path)"]
    B --> C[([End])]
```

### `write_rstable_line(code_line: str, output_file_path: str) -> None`
Writes code line to rstable file.

```mermaid
graph TD
    START([Start]) --> A["OPEN output_file_path in append mode ('a', utf-8)"]
    A --> B["WRITE code_line + '\\n'"]
    B --> C[([End])]
```

### `write_rstable_function_header(rs_table_name: str, output_file_path: str) -> None`
Creates the header of the rstable function.

```mermaid
graph TD
    START([Start]) --> A["CAL get_rstable_function_name(rs_table_name) -> rstable_function_name"]
    A --> B["CAL build_rstable_function_header_by_backend(rstable_function_name) -> header_code"]
    B --> C["CAL write_rstable_line(header_code, output_file_path)"]
    C --> D[([End])]
```

### `parse_rstable_line(cleaned_line: str) -> Tuple[str, str, str]`
Parses a fixed IR line format: `step.<StepName>.<type> = [<condition>]`.

```mermaid
graph TD
    START([Start]) --> A["SPLIT cleaned_line BY '=' INTO left, right"]
    A --> B["SPLIT left.strip() BY '.' INTO parts"]
    B --> C["EXTRACT step_name = parts[1], rule_type = parts[2]"]
    C --> D["STRIP right AND REMOVE '[' and ']' -> condition"]
    D --> E["RET step_name, rule_type, condition"]
```

### `parse_rstable_condition(condition: str) -> str`
Parses and transforms the condition string into executable code tokens.

```mermaid
graph TD
    START([Start]) --> A["PAD parentheses in condition with spaces<br/>SPLIT condition INTO condition_list"]
    A --> B["LOOP token IN condition_list"]
    B --> C["CAL build_rstable_condition_token(token) -> token"]
    C --> D["APPEND token TO condition_code"]
    D --> E[([End])]
```

### `write_rstable_condition_code(step_name: str, condition: str, rule_type: str, output_file_path: str) -> None`
Writes the rstable conditional code.

```mermaid
graph TD
    START([Start]) --> A["SET step_name_code = step_name.replace('Step', '')"]
    A --> B["CAL parse_rstable_condition(condition) -> condition_code"]
    B --> C["CAL build_rstable_condition_line(step_name_code, condition_code, rule_type) -> condition_lines"]
    C --> D["CAL write_rstable_line(condition_lines, output_file_path)"]
    D --> E[([End])]
```

### `write_rstable_from_file(file_name: str, output_file_path: str) -> None`
Reads a single .ir file, parses its rs_table rules, and appends the corresponding Python function.

```mermaid
graph TD
    START([Start]) --> A["EXTRACT rs_table_name = Path(file_name).stem"]
    A --> B["CAL write_rstable_function_header(rs_table_name, output_file_path)"]
    B --> C["OPEN file_name for reading"]
    C --> D{"FOR line IN file<br/>JMPC"}
    D -- End of File --> E["CAL write_rstable_function_bottom(output_file_path)"]
    D -- Line Available --> F["CLEAN line -> cleaned_line"]
    F --> G{"cleaned_line == '[ACTION_TABLE]'<br/>JMPC"}
    G -- True --> E
    G -- False --> H{"cleaned_line.startswith('step.')?<br/>JMPC"}
    H -- False --> D
    H -- True --> I["CAL parse_rstable_line(cleaned_line) -> step_name, rule_type, condition"]
    I --> J{"SWITCH rule_type<br/>JMPC"}
    J -- 'sets' --> K["CAL write_rstable_condition_code(step_name, condition, 'SET', output_file_path)"]
    J -- 'resets' --> L["CAL write_rstable_condition_code(step_name, condition, 'RESET', output_file_path)"]
    J -- default --> M["PRINT 'ERROR: Unknown rule type'"]
    K --> D
    L --> D
    M --> D
    E --> N[([End])]
```

### `write_rstable_by_list(file_list: List[str], output_file_path: str) -> None`
Writes rstable functions sequentially following the file_list order.

```mermaid
graph TD
    START([Start]) --> A["FOR ir_file IN file_list"]
    A --> B["CAL write_rstable_from_file(ir_file, output_file_path)"]
    B --> C[([End])]
```

### `write_rstable_list_function_header(output_file_path: str) -> None`
Writes rstable main aggregate function header.

```mermaid
graph TD
    START([Start]) --> A["SET rstable_list_function_name = 'rs_table'"]
    A --> B["CAL write_rstable_function_header(rstable_list_function_name, output_file_path)"]
    B --> C[([End])]
```

### `write_rstable_function_call(rstable_function_name: str, output_file_path: str) -> None`
Writes call to an rstable function.

```mermaid
graph TD
    START([Start]) --> A["CAL build_rstable_function_call_by_backend(rstable_function_name) -> function_call_code"]
    A --> B["CAL write_rstable_line(function_call_code, output_file_path)"]
    B --> C[([End])]
```

### `write_rstable_list(file_list: List[str], output_file_path: str) -> None`
Generates the ending of the rstable file with the aggregate function and calls for each IR loaded.

```mermaid
graph TD
    START([Start]) --> A["CAL write_rstable_list_function_header(output_file_path)"]
    A --> B["FOR ir_file IN file_list"]
    B --> C["EXTRACT rs_table_name = Path(ir_file).stem<br/>CAL get_rstable_function_name(rs_table_name) -> rs_table_function_name"]
    C --> D["CAL write_rstable_function_call(rs_table_function_name, output_file_path)"]
    D --> B
    B -- Loop Done --> E["CAL write_rstable_function_bottom(output_file_path)"]
    E --> F[([End])]
```

### `write_rstable_file() -> None`
Main orchestration function for rstable file generation.

```mermaid
graph TD
    START([Start]) --> A["CAL get_irfile_list() -> file_list"]
    A --> B["CAL create_rstable_output_file() -> output_file_path"]
    B --> C["CAL write_rstable_file_header(output_file_path)"]
    C --> D["CAL write_rstable_by_list(file_list, output_file_path)"]
    D --> E["CAL write_rstable_list(file_list, output_file_path)"]
    E --> F[([End])]
```