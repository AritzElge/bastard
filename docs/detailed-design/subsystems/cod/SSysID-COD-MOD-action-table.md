# SSysID-COD-MOD-action-table: Action Table Code Generator Module

## 1. Overview
Responsible for parsing compiled Intermediate Representation (`.ir`) files and generating executable Python code for action tables corresponding to Grafcet behaviors using backend templates and operators.

## 2. External Dependencies
- `typing` (Standard Library)
- `pathlib` (Standard Library)
- `src.subsystems.cod.python_backend` (Internal Code Generator Backend)

## 3. Function Flowcharts

### `get_irfile_list() -> List[str]`
Gets the list of IR files inside the IR_FILE_PATH directory.

```mermaid
graph TD
    START([Start]) --> A["CREATE file_list = []"]
    A --> B["GLOB IR_FILE_PATH for '*.ir'"]
    B --> C["APPEND file_path to file_list"]
    C --> D([End])
```

### `create_actiontable_output_file() -> Path`
Creates the output directory if it does not exist and initializes the action-table output file.

```mermaid
graph TD
    START([Start]) --> A["CREATE parents=True for OUTPUT_PATH"]
    A --> B["SET output_file_path = OUTPUT_PATH / 'action_table.py'"]
    B --> C["OPEN output_file_path in 'w' encoding='utf-8'<br/>TRUNCATE/INITIALIZE file"]
    C --> D([End])
```

### `write_actiontable_file_header(backend: str = "python") -> str`
Gets the template for the file header from backend configuration.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD file_header_template = backend_config['templates']['actiontable_file_header']"]
    B --> C([End])
```

### `parse_action_line(cleaned_line: str, actions_data: Dict) -> Dict`
Parses a fixed IR line format: `action.<ActionName>.<attribute> = <value>`.

```mermaid
graph TD
    START([Start]) --> A["SPLIT cleaned_line BY '=' INTO left, right"]
    A --> B["SPLIT left.strip() BY '.' INTO parts"]
    B --> C["EXTRACT action_name = parts[1], attribute = parts[2]"]
    C --> D["CHECK action_name IN actions_data<br/>INITIALIZE dict if not present"]
    D --> E["STORE value IN actions_data[action_name][attribute]"]
    E --> F([End])
```

### `get_actiontable_function_name(action_table_name: str) -> str`
Gets the name that the function representing the IR will have.

```mermaid
graph TD
    START([Start]) --> A["SET action_table_name = 'actiontable_g' + action_table_name"]
    A --> B([End])
```

### `build_actiontable_function_bottom_by_backend(backend: str = "python") -> str`
Gets the function bottom template.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD file_bottom_template = backend_config['templates']['function_bottom']"]
    B --> C([End])
```

### `write_actiontable_function_bottom(output_file_path: str) -> None`
Writes the function bottom for the actiontable function.

```mermaid
graph TD
    START([Start]) --> A["CAL build_actiontable_function_bottom_by_backend() -> function_bottom_code"]
    A --> B["CAL write_actiontable_line(function_bottom_code, output_file_path)"]
    B --> C([End])
```

### `build_actiontable_function_header_by_backend(actiontable_function_name: str, backend: str = "python") -> str`
Gets the template for the function header and builds the function header.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD header_template = backend_config['templates']['function_header']"]
    B --> C["LD header_code = header_template.format(name=actiontable_function_name)"]
    C --> D([End])
```

### `write_actiontable_line(code_line: str, output_file_path: str) -> None`
Writes code line to actiontable file.

```mermaid
graph TD
    START([Start]) --> A["OPEN output_file_path in append mode ('a', utf-8)"]
    A --> B["WRITE code_line + '\\n'"]
    B --> C([End])
```

### `write_actiontable_function_header(action_table_name: str, output_file_path: str) -> None`
Creates the header of the actiontable function.

```mermaid
graph TD
    START([Start]) --> A["CAL get_actiontable_function_name(action_table_name) -> actiontable_function_name"]
    A --> B["CAL build_actiontable_function_header_by_backend(actiontable_function_name) -> header_code"]
    B --> C["CAL write_actiontable_line(header_code, output_file_path)"]
    C --> D([End])
```

### `build_action_condition_token(token: str, backend: str) -> str`
Translates condition tokens or step references for action rules using backend configuration.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B{"token IN backend_config['operator']?<br/>JMPC"}
    B -- True --> C["LD token = backend_config['operator'][token]"]
    B -- False --> D{"token.startswith('Step')?<br/>JMPC"}
    D -- True --> E["LD token_id = token.replace('Step', '')<br/>LD step_template = backend_config['templates']['step_id']<br/>LD token = step_template.format(step_id=token_id)"]
    D --> F([End])
```

### `parse_action_condition(condition: str, backend: str) -> str`
Parses and translates an action condition string using backend tokens.

```mermaid
graph TD
    START([Start]) --> A{"condition is empty or 'None'?<br/>JMPC"}
    A -- True --> B["RET ''"]
    A -- False --> C["PAD parentheses with spaces<br/>SPLIT condition INTO tokens"]
    C --> D["LOOP token IN tokens<br/>CAL build_action_condition_token(token, backend) -> token"]
    D --> E["APPEND token TO condition_code"]
    E --> F([End])
```

### `build_action_trigger_stages_expr(trigger_stages: str, backend: str) -> str`
Builds the logical expression for the trigger stages using backend templates and operators.

```mermaid
graph TD
    START([Start]) --> A["STRIP trigger_stages of brackets<br/>SPLIT into stages_list"]
    A --> B["LOOP stage IN stages_list<br/>FORMAT step_id with step_id template -> stage_conditions"]
    B --> C["JOIN stage_conditions with backend AND operator -> stages_expr"]
    C --> D([End])
```

### `build_action_full_condition(stages_expr: str, parsed_condition: str, backend: str) -> str`
Combines trigger stages expression and custom condition into a single conditional statement.

```mermaid
graph TD
    START([Start]) --> A{"stages_expr AND parsed_condition?<br/>JMPC"}
    A -- Yes --> B["RET f'({stages_expr}) and ({parsed_condition})'"]
    A -- No --> C{"stages_expr?<br/>JMPC"}
    C -- Yes --> D["RET stages_expr"]
    C -- No --> E{"parsed_condition?<br/>JMPC"}
    E -- Yes --> F["RET parsed_condition"]
    E -- No --> G["RET 'True'"]
```

### `build_action_if_line_by_backend(full_condition: str, backend: str) -> str`
Gets the template for the action if condition line and builds it.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]<br/>LD code_line = backend_config['templates']['action_if']"]
    A --> B["FORMAT code_line with condition=full_condition"]
    B --> C([End])
```

### `build_action_statement_line_by_backend(statement: str, backend: str) -> str`
Gets the template for the action statement line and builds it.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]<br/>LD code_line = backend_config['templates']['action_statement']"]
    A --> B["FORMAT code_line with statement=statement"]
    B --> C([End])
```

### `build_action_else_line_by_backend(backend: str) -> str`
Gets the template for the action else clause line.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]<br/>LD code_line = backend_config['templates']['action_else']"]
    A --> B([End])
```

### `build_action_else_statement_line_by_backend(else_statement: str, backend: str) -> str`
Gets the template for the action else statement line and builds it.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]<br/>LD code_line = backend_config['templates']['action_else_statement']"]
    A --> B["FORMAT code_line with else_statement=else_statement"]
    B --> C([End])
```

### `build_action_code_lines(full_condition: str, statement: str, else_statement: str, backend: str) -> List[str]`
Builds the complete list of indented code lines for the action block using backend templates.

```mermaid
graph TD
    START([Start]) --> A["BUILD if line"]
    A --> B{"statement valid?<br/>JMPC"}
    B -- Yes --> C["APPEND statement line"]
    B -- No --> D{"else_statement valid?<br/>JMPC"}
    C --> D
    D -- Yes --> E["APPEND else line and else statement line"]
    D -- No --> F([End])
    E --> F
```

### `build_action_code_by_backend(attrs: Dict[str, str], backend: str = "python") -> List[str]`
Builds the complete action block lines using backend templates/operators.

```mermaid
graph TD
    START([Start]) --> A["EXTRACT attrs (trigger_stages, condition, statement, else_statement)"]
    A --> B["CAL build_action_trigger_stages_expr -> stages_expr"]
    B --> C["CAL parse_action_condition -> parsed_condition"]
    C --> D["CAL build_action_full_condition -> full_condition"]
    D --> E["CAL build_action_code_lines -> code_lines"]
    E --> F([End])
```

### `write_action_code(action_name: str, attrs: Dict[str, str], output_file_path: str) -> None`
Builds and writes the complete conditional block for an action rule.

```mermaid
graph TD
    START([Start]) --> A["CAL build_action_code_by_backend(attrs) -> code_lines"]
    A --> B["LOOP line IN code_lines<br/>CAL write_actiontable_line(line, output_file_path)"]
    B --> C([End])
```

### `write_actiontable_from_file(file_name: str, output_file_path: str) -> None`
Reads a single .ir file, parses its action-table rules, and appends the corresponding Python function.

```mermaid
graph TD
    START([Start]) --> A["EXTRACT actiontable_name = Path(file_name).stem"]
    A --> B["CAL write_actiontable_function_header(actiontable_name, output_file_path)"]
    B --> C["OPEN file_name for reading<br/>LOOP line IN file"]
    C --> D{"line starts with 'action.'?<br/>JMPC"}
    D -- True --> E["CAL parse_action_line"]
    D -- False --> C
    E --> C
    C -- EOF --> F["LOOP action_name, attrs IN actions_data<br/>CAL write_action_code"]
    F --> G["CAL write_actiontable_function_bottom(output_file_path)"]
    G --> H([End])
```

### `write_actiontable_by_list(file_list: List[str], output_file_path: str) -> None`
Writes action-table functions sequentially following the file_list order.

```mermaid
graph TD
    START([Start]) --> A["FOR ir_file IN file_list"]
    A --> B["CAL write_actiontable_from_file(ir_file, output_file_path)"]
    B --> C([End])
```

### `write_actiontable_list_function_header(output_file_path: str) -> None`
Writes actiontable main function header.

```mermaid
graph TD
    START([Start]) --> A["SET actiontable_list_function_name = 'action_table'"]
    A --> B["CAL write_actiontable_function_header(actiontable_list_function_name, output_file_path)"]
    B --> C([End])
```

### `build_actiontable_function_call_by_backend(actiontable_function_name: str, backend: str = "python") -> str`
Gets the template for the function call and builds the function call.

```mermaid
graph TD
    START([Start]) --> A["LD backend_config = BACKENDS[backend]"]
    A --> B["LD function_call_code = template.format(name=actiontable_function_name)"]
    B --> C([End])
```

### `write_actiontable_function_call(rstable_function_name: str, output_file_path: str) -> None`
Writes call to an actiontable function.

```mermaid
graph TD
    START([Start]) --> A["CAL build_actiontable_function_call_by_backend -> function_call_code"]
    A --> B["CAL write_actiontable_line(function_call_code, output_file_path)"]
    B --> C([End])
```

### `write_actiontable_list(file_list: List[str], output_file_path: str) -> None`
Generates the ending of the actiontable file with the aggregate function and calls for each IR loaded.

```mermaid
graph TD
    START([Start]) --> A["CAL write_actiontable_list_function_header(output_file_path)"]
    A --> B["FOR ir_file IN file_list"]
    B --> C["EXTRACT action_table_name, action_table_function_name"]
    C --> D["CAL write_actiontable_function_call"]
    D --> B
    B -- Done --> E["CAL write_actiontable_function_bottom(output_file_path)"]
    E --> F([End])
```

### `write_actiontable_file() -> None`
Main orchestration function for action-table file generation.

```mermaid
graph TD
    START([Start]) --> A["CAL get_irfile_list() -> file_list"]
    A --> B["CAL create_actiontable_output_file() -> output_file_path"]
    B --> C["CAL write_actiontable_file_header(output_file_path)"]
    C --> D["CAL write_actiontable_by_list(file_list, output_file_path)"]
    D --> E["CAL write_actiontable_list(file_list, output_file_path)"]
    E --> F([End])
```