# SSysID-BEH-MOD-astnode: AST Model Module

## 1. Overview
Defines the `ASTNode`class, which serves as the core data structure representing raw structural elements (steps, transitions, jumps, divergences) extracted from the PLCopen XML by the parser and consumed by the behavior compiler.

## 2. External Dependencies
- `from __future__ import annotations`
- `from typing import List, Dict, Any`

## 3. Function Flowcharts


### `ASTNode.__init__(self, local_id: str, kind: str, name: str = "", initial: bool = False, condition: str = "", target_name: str = "", actions: List[Dict[str, Any]] | None = None) -> None`
Initializes an AST node instance with its structural attributes, properties, and associated control actions.

```mermaid
graph TD
    START([Start]) --> A["LD self, local_id, kind, name, initial, condition, target_name, actions"]
    A --> B["SET self.local_id = local_id<br/>SET self.kind = kind<br/>SET self.name = name"]
    B --> C["SET self.initial = initial<br/>SET self.condition = condition<br/>SET self.target_name = target_name"]
    C --> D{"actions IS_NULL?<br/>JMPC"}
    D -- True --> E["SET self.actions = []"]
    D -- False --> F["SET self.actions = actions"]
    E --> END([End])
    F --> END
```