# SSysID-BEH-MOD-mermaid: Mermaid Backend Module

## 1. Overview
Responisble for consuming the intermediate structural model (nodes, steps, initial states and transitions) and rendering it into a standarized Mermaid `stateDiagram` file for system visualization.

## 2. External Dependencies
- `from __future__ import annotations`
- `os`
- `from typing import Set, Tuple`

## 3. Function Flowcharts

### `prev_steps(node_id: str, nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]`
Recursively traces backward though the graph to resolve preceding active steps.

```mermaid
graph TD
    START([Start]) --> A["LD node_id, nodes, incoming, seen"]
    A --> B{"seen is None"}
    B -- True --> C["SET seen = set()"]
    B -- False --> D["CMP node_id IN seen"]
    C --> D
    D --> E{"ALREADY_SEEN<br/>JMPC"}
    E -- True --> END_EMPTY([End])
    E -- False --> F["CALL seen.add(node_id)<br/>LD n = nodes[node_id]"]
    F --> G{"CMP n.kind, 'step'<br/>JMPC"}
    G -- True --> END_STEP([End])
    G -- False --> H["CREATE set out = {}<br/>LD ptr = incoming.get(node_id, []).begin()"]
    H --> I{"HAS_NEXT(ptr)<br/>JMPC"}
    I -- False --> END_OUT([End])
    I -- True --> J["CAL prev_steps(*ptr, nodes, incoming, seen)<br/>UNION out with result"]
    J --> K["INC ptr<br/>JMP I"]
```

### `next_steps(node_id: str, nodes: Dict[str, ASTNode], outgoing: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]`
Recursively traces forward though the graph to resolve succeding steps or jump targets.

```mermaid
graph TD
    START([Start]) --> A["LD node_id, nodes, outgoing, seen"]
    A --> B{"seen is None"}
    B -- True --> C["SET seen = set()"]
    B -- False --> D["CMP node_id IN seen"]
    C --> D
    D --> E{"ALREADY_SEEN<br/>JMPC"}
    E -- True --> END_EMPTY([End])
    E -- False --> F["CALL seen.add(node_id)<br/>LD n = nodes[node_id]"]
    F --> G{"CMP n.kind, 'step'<br/>JMPC"}
    G -- True --> END_STEP([End])
    G -- False --> H{"CMP n.kind, 'jumpStep'<br/>JMPC"}
    H -- True --> END_JUMP([End])
    H -- False --> I["CREATE set out = {}<br/>LD ptr = outgoing.get(node_id, []).begin()"]
    I --> J{"HAS_NEXT(ptr)<br/>JMPC"}
    J -- False --> END_OUT([End])
    J -- True --> K["CAL next_steps(*ptr, nodes, outgoing, seen)<br/>UNION out with result"]
    K --> L["INC ptr<br/>JMP J"]
```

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

### `write_mermaid(path:str, title: str, steps: Set[str], edges: Set[Tuple[str, str, str]], initial: Set[str]) -> None`
Renders the compiled structural representation into a Mermaid state diagram text file.

```mermaid
graph TD
    START([Start]) --> A["LD path, title, steps, edges, initial<br/>CAL os.makedirs(dirname(path))"]
    A --> B["CREATE list lines = ['stateDiagram', '    %% ' + title]"]
    B --> C["LD ptr = sorted(steps).begin()"]
    C --> D{"HAS_NEXT(ptr)<br/>JMPC"}
    D -- False --> G["LD init_ptr = sorted(initial).begin()"]
    D -- True --> E["LD *ptr -> s<br/>APPEND ' state 's' as s' TO lines"]
    E --> F["INC ptr<br/>JMP C"]
    G --> H{"HAS_NEXT(init_ptr)<br/>JMPC"}
    H -- False --> K["LD edge_ptr = sorted(edges).begin()"]
    H -- True --> I["LD *init_ptr -> s<br/>APPEND '    [*] --> s' TO lines"]
    I --> J["INC init_ptr<br/>JMP H"]
    K --> L{"HAS_NEXT(edge_ptr)<br/>JMPC"}
    L -- False --> O["CAL open(path, 'w', encoding='utf-8')<br/>WRITE join(lines, '\n')"]
    O --> END([End])
    L -- True --> M["LD (src, dst, cond) = *edge_ptr<br/>APPEND '    src --> dst: cond' TO lines"]
    M --> N["INC edge_ptr<br/>JMP K"]
    N --> L
```