# SSysID-BEH-MOD-parser: Parser Module

## 1. Overview
Responsible for parsing industrial PLCOpen XML (IEC 61131-3 SFC format), resolving namespaces and element hierarchies case-insensitively, and deserializing raw structural elements (steps, transitions, jumpls, divergences) into an intermediate connectivity graph (`nodes`, `incoming`, `outgoing`).

## 2. External Dependencies
- `from __future import annotations`
- `xml.etree.ElementTree as ET`
- `from typing import Dict, List, Optional, Tuple, Any`
- `from .astnode import ASTNode`


## 3. Function Flowcharts

### `local_name(tag: str) -> str`
Strips XML namespace URIs from element tags to enable clean local name matching.

```mermaid
graph TD
    START([Start]) --> A["LD tag<br/>FIND_CHAR '#125;'"]
    A --> B{"CMP ACC, -1<br/>JMPC"}
    B -- True --> C["CAL SPLIT(tag, '#125;', 1)"]
    C --> END1([End])
    B -- False --> D["RET tag"]
    D --> END2([End])
```

### `find_children(elem: ET.Element, name: str) -> List[ET.Element]`
Filters and returns direct child elements matching a specific local name.

```mermaid
graph TD
    START([Start]) --> A["LD elem, name<br/>CREATE list res = []<br/>LD ptr = list(elem).begin()"]
    A --> B{"HAS_NEXT(ptr)<br/>JMPC"}
    B -- False --> END([End])
    B -- True --> E["LD *ptr -> child<br/>CAL local_name(child.tag)<br/>CMP local_name, name"]
    E --> F{"EQ name<br/>JMPC"}
    F -- True --> G["APPEND child TO res"]
    F -- False --> H["INC ptr"]
    G --> H
    H --> B
```

### `find_first_child(elem: ET.Element, name: str) -> Optional[ET.Element]`
Finds and returns the first child element matching a given local name.

```mermaid
graph TD
    START([Start]) --> A["LD elem, name<br/>LD ptr = list(elem).begin()"]
    A --> B{"HAS_NEXT(ptr)<br/>JMPC"}
    B -- False --> END_NONE([End])
    B -- True --> E["LD *ptr -> child<br/>CAL local_name(child.tag)<br/>CMP local_name, name"]
    E --> F{"EQ name<br/>JMPC"}
    F -- True --> END_FOUND([End])
    F -- False --> H["INC ptr"]
    H --> B
```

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

### `get_text_recursive(elem: Optional[ET.Element]) -> str`
Recursively extracts and concatenates text and tail content from an XML element subtree.

```mermaid
graph TD
    START([Start]) --> A["LD elem<br/>CMP elem, NULL"]
    A --> B{"IS_NULL<br/>JMPC"}
    B -- True --> END_EMPTY([End])
    B -- False --> D["CREATE list parts = []<br/>LD elem.text<br/>CMP text, NULL"]
    D --> E{"NOT_NULL<br/>JMPC"}
    E -- True --> C1["APPEND elem.text TO parts"]
    E -- False --> F["LD ptr = list(elem).begin()"]
    C1 --> F
    F --> G{"HAS_NEXT(ptr)<br/>JMPC"}
    G -- False --> J["CAL JOIN(parts) & STRIP()"]
    J --> END_STR([End])
    G -- True --> H["CAL get_text_recursive(*ptr)<br/>APPEND TO parts"]
    H --> I["LD *ptr.tail<br/>CMP tail, NULL"]
    I --> I_CHECK{"NOT_NULL<br/>JMPC"}
    I_CHECK -- True --> I1["APPEND *ptr.tail TO parts"]
    I_CHECK -- False --> K["INC ptr"]
    I1 --> K
    K --> G
```

### `parse_graph(xml_path: str) -> Tuple[str, Dict[str, ASTNode], Dict[str, List[str]], Dict[str, List[str]]]`
Parses the PLCopen XML file, locates the SFC container case-insensitively, deserializes nodes, and builds the raw adjacency maps.

```mermaid
graph TD
    START([Start]) --> A["LD xml_path<br/>CAL ET.parse(xml_path) -> tree"]
    A --> B["LD root = tree.getroot()<br/>LD pou_name = 'SFC'"]
    B --> C["CAL root.find('.//{*}pou') -> pou"]
    C --> D{"pou != None<br/>JMPC"}
    D -- True --> E["LD pou.get('name') -> pou_name"]
    D -- False --> F["LD sfc = None, ptr = root.iter()"]
    E --> F
    F --> G{"HAS_NEXT(ptr)<br/>JMPC"}
    G -- False --> H{"sfc == None<br/>JMPC"}
    G -- True --> I["LD *ptr -> el<br/>CAL local_name(el.tag).lower()<br/>CMP local_name, 'sfc'"]
    I --> J_CHECK{"EQ 'sfc' & len(list(el)) > 0<br/>JMPC"}
    J_CHECK -- True --> K_CHECK{"has_steps in el.iter()<br/>JMPC"}
    J_CHECK -- False --> L["INC ptr"]
    K_CHECK -- True --> K["LD el -> sfc"]
    K_CHECK -- False --> L
    K --> H
    L --> G
    H --> M{"sfc is None<br/>JMPC"}
    M -- True --> ERR["RAISE ValueError"]
    M -- False --> N["LD allowed = {'step', 'transition', 'selectiondivergence', 'selectionconvergence', 'simultaneousdivergence', 'simultaneousconvergence', 'jumpstep'}<br/>CREATE nodes, incoming, outgoing = {}<br/>CREATE external_actions = {}"]
    ERR --> END_ERR([End])
    N --> PRE_LOOP["LOOP act_block in sfc.iter()<br/>CMP local_name == 'actionblock'"]
    PRE_LOOP --> PRE_CHECK{"IS actionblock<br/>JMPC"}
    PRE_CHECK -- True --> PRE_EXTRACT["FIND connectionPointIn / connection<br/>EXTRACT ref_id -> target_step_id<br/>EXTRACT action details & statements"]
    PRE_EXTRACT --> PRE_STORE["STORE external_actions[target_step_id]"]
    PRE_CHECK -- False --> O["LD ptr = sfc.iter() (pass 1)"]
    PRE_STORE --> O
    O --> P{"HAS_NEXT(ptr)<br/>JMPC"}
    P -- False --> Q["LD ptr = sfc.iter() (pass 2)"]
    P -- True --> R["LD *ptr -> elem<br/>CAL local_name(elem.tag).lower()<br/>CMP in allowed"]
    R --> S_CHECK{"IN allowed<br/>JMPC"}
    S_CHECK -- True --> U["LD elem.get('localId') -> local_id<br/>CMP local_id, ''"]
    S_CHECK -- False --> T["INC ptr"]
    T --> P
    U --> V_CHECK{"local_id != ''<br/>JMPC"}
    V_CHECK -- True --> W["INSTANTIATE ASTNode(...)<br/>CMP kind, 'transition'"]
    V_CHECK -- False --> T
    W --> X_CHECK{"kind == 'transition'<br/>JMPC"}
    X_CHECK -- True --> X["CAL find_first_child & get_text_recursive"]
    X_CHECK -- False --> Y_CHECK{"kind == 'step'<br/>JMPC"}
    X --> Y["STORE nodes[local_id] = n"]
    Y --> T
    Y_CHECK -- True --> YA["EXTRACT internal actionBlock & actions<br/>EXTEND with external_actions[local_id]"]
    YA --> Y
    Y_CHECK -- False --> Y
    Q --> AA{"HAS_NEXT(ptr) pass 2<br/>JMPC"}
    AA -- False --> END([End])
    AA -- True --> AC["LD *ptr -> dest_elem<br/>EXTRACT dest_id<br/>CMP dest_id IN nodes"]
    AC --> AD_CHECK{"IN nodes<br/>JMPC"}
    AD_CHECK -- True --> AF["LD cpin_ptr = find_children(...)"]
    AD_CHECK -- False --> AE["INC ptr"]
    AE --> AA
    AF --> AG["LOOP conn in cpin -> src_id<br/>UPDATE incoming & outgoing<br/>INC ptr"]
    AG --> AA
```