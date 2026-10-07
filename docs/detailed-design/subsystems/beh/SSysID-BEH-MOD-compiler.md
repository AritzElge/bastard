# SSysID-BEH-MOD-compiler: IR Compiler Module

## 1. Overview
Responsible for consuming the raw AST graph (`ASTNode` instances) and compiling them into typed Intermediate Representations (`BehaviorIR`) consisting of structured R/S rules (`StepRSRule`) and conditional action mappings (`ActionRule`).

## 2. External Dependencies
- `from __future__ import annotations`
- `from typing import Dict, List, Set, Tuple, Any`
- `from .astnode import ASTNode`
- `from .irtables import StepRSRule, ActionRule, BehaviorIR`
- `from .mermaid import prev_steps, next_steps`

## 3. Function Flowcharts

### `build_edges(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str, List[str]]) -> Tuple[Set[str]], Set[Tuple[str, str, str]], Set[str]]`
Compiles raw nodes and connections into direct step-to-step edges conditioned by transitions.

```mermaid
graph TD
    START([Start]) --> A["LD nodes, incoming, outgoing<br/>CREATE sets: steps, initial, edges"]
    A --> B["LD ptr = nodes.values().begin()"]
    B --> C{"HAS_NEXT(ptr)<br/>JMPC"}
    C -- False --> D["LD transition_ptr = nodes.values().begin()"]
    C -- True --> E["LD *ptr -> n<br/>CMP n.kind, 'step'"]
    E --> F{"IS_STEP<br/>JMPC"}
    F -- True --> G["EXTRACT step name / ID<br/>ADD to steps<br/>CMP n.initial"]
    F -- False --> H["INC ptr<br/>JMP C"]
    G --> I{"IS_INITIAL<br/>JMPC"}
    I -- True --> J["ADD to initial set"]
    I -- False --> H
    J --> H
    D --> K{"HAS_NEXT(transition_ptr)<br/>JMPC"}
    K -- False --> L["RET steps, edges, initial"]
    K -- True --> M["LD *transition_ptr -> tn<br/>CMP tn.kind, 'transition'"]
    M --> N{"IS_TRANSITION<br/>JMPC"}
    N -- True --> O["LD cond = tn.condition OR 'TRUE'<br/>CAL prev_steps(tn.local_id) -> p"]
    N -- False --> P["INC transition_ptr<br/>JMP K"]
    O --> Q["LOOP dest in outgoing[tn.local_id]<br/>CAL next_steps(dest) -> q"]
    Q --> R["CARTESIAN_PRODUCT p x q<br/>ADD (a, b, cond) TO edges"]
    R --> P
```

### `compile_rs_table(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str, List[str]]) -> Dict[str, StepRSRule]`
Compiles graph connectivity into structured `StepRSRule` objects containing sets and resets for each control step.

```mermaid
graph TD
    START([Start]) --> A["LD nodes, incoming, outgoing<br/>CREATE dict rs_table = {}"]
    
    A --> B["LD ptr = nodes.values().begin()"]
    B --> C{"HAS_NEXT(ptr)<br/>JMPC"}
    C -- False --> END_RS([End])
    C -- True --> D["LD *ptr -> n<br/>CMP n.kind"]
    
    D --> E{"n.kind == 'step'<br/>JMPC"}
    E -- True --> F["EXTRACT step_name = n.name OR 'ID_' + n.local_id<br/>SET rs_table[step_name] = StepRSRule()"]
    F --> G["INC ptr<br/>JMP B"]
    
    E -- False --> H{"n.kind == 'transition'<br/>JMPC"}
    
    H -- True --> I["LD cond = n.condition OR 'TRUE'<br/>CAL prev_steps(n.local_id) -> prev_nodes"]
    I --> I2["CHECK if outgoing destination is 'simultaneousdivergence'<br/>SET is_simultaneous_div = True/False"]
    I2 --> J["CREATE next_nodes = set()<br/>FOR dest IN outgoing[n.local_id]:<br/>next_nodes |= next_steps(dest)"]
    
    J --> K["FOR a IN prev_nodes:"]
    K --> K1["FOR b IN next_nodes:<br/>ADD '(a) AND (cond)' TO rs_table[b].sets"]
    K1 --> K2{"is_simultaneous_div AND len(next_nodes) > 1?<br/>JMPC"}
    
    K2 -- True --> L1["JOIN all next_nodes with ' AND '<br/>ADD combined condition TO rs_table[a].resets"]
    K2 -- False --> L2["FOR b IN next_nodes:<br/>ADD '({b})' TO rs_table[a].resets"]
    
    L1 --> G
    L2 --> G
    
    H -- False --> M{"n.kind == 'jumpstep'<br/>JMPC"}
    M -- True --> N["LD target = n.target_name, cond = 'TRUE'"]
    N --> O["FOR p_id IN incoming[n.local_id]:<br/>CHECK if p_node is transition"]
    O --> P["EXTRACT p_node.condition AND prev_nodes = prev_steps(p_id)"]
    P --> Q["FOR a IN prev_nodes:<br/>ADD '(a) AND (cond)' TO rs_table[target].sets<br/>ADD '({target})' TO rs_table[a].resets"]
    Q --> G
    M -- False --> G

    G -.-> B
```

### `compile_action_table(nodes: Dict[str, ASTNode]) -> Dict[str, ActionRule]`
Compiles step actions into structured `ActionRule` objects supporting multi-stage triggers, conditions, and else clauses.

```mermaid
graph TD
    START([Start]) --> A["LD nodes<br/>CREATE dict action_table = {}"]
    A --> B["LD ptr = nodes.values().begin()"]
    B --> C{"HAS_NEXT(ptr)<br/>JMPC"}
    C -- False --> END_ACT([End])
    C -- True --> D["LD *ptr -> n<br/>CMP n.kind, 'step'"]
    D --> E{"IS_STEP<br/>JMPC"}
    E -- True --> F["EXTRACT step_name = n.name OR 'ID_' + n.local_id<br/>LD raw_actions = n.actions"]
    E -- False --> G["INC ptr<br/>JMP B"]
    
    F --> H{"HAS_NEXT(action)<br/>JMPC"}
    H -- False --> G
    H -- True --> I["EXTRACT act_name = act.get('name') OR 'DefaultAction'"]
    
    I --> J{"act_name IN action_table?<br/>JMPC"}
    J -- False --> K["CREATE ActionRule(<br/>trigger_stages=[],<br/>condition=act.get('condition'),<br/>statement=act.get('statement'),<br/>else_statement=act.get('else_statement')<br/>)"]
    J -- True --> L
    K --> L["CHECK step_name IN action_table[act_name].trigger_stages"]
    
    L --> M{"EXISTS?<br/>JMPC"}
    M -- False --> N["APPEND step_name TO trigger_stages"]
    M -- True --> H
    N --> H
```

### `compile_behavior_ir(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str, List[str]]) -> BehaviorIR`
Main compilation entry point orchestrating both R/S table and Action table compilation into a single `BehaviorIR` container.

```mermaid
graph TD
    START([Start]) --> A["LD nodes, incoming, outgoing"]
    A --> B["CAL compile_rs_table(nodes, incoming, outgoing) -> rs_table"]
    B --> C["CAL compile_action_table(nodes) -> action_table"]
    C --> D["INSTANTIATE BehaviorIR(rs_table=rs_table, action_table=action_table)"]
    D --> END_IR([End])
```

### `def write_ir_file(ir: BehaviorIR, filepath: str) -> None`
Serializes a BehaviorIR instance into a .ir text file format for persistence and traceability.

```mermaid
graph TD
    START([Start]) --> A["LD ir, filepath"]
    A --> B["CREATE lines = ['[BEHAVIOR_IR]', '', '[RS_TABLE]']"]
    B --> C["FOR each step_name IN sorted(ir.rs_table.keys()):"]
    C --> D["FORMAT sets & resets strings"]
    D --> E["APPEND step rules to lines"]
    E --> F["APPEND '[ACTION_TABLE]' to lines"]
    F --> G["FOR each act_name IN sorted(ir.action_table.keys()):"]
    G --> H["FORMAT trigger_stages, condition, statement, else_statement"]
    H --> I["APPEND action rules to lines"]
    I --> J["OPEN filepath for writing utf-8"]
    J --> K["WRITE joined lines to file"]
    K --> END_WRITE([End])
```