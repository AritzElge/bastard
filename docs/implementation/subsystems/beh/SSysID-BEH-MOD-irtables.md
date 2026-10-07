# SSysID-BEH-MOD-irtables: IR Data Models Module

## 1. Overview
Defines the typed data structures (`StepRSRule`, `ActionRule`, and `BehaviorIR`) acting as the Intermediate Representation (IR) contract produced by the behavior compiler and consumed by downstream backend generators.

## 2. External Dependencies
- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from typing import Dict, List, Set, Optional, Any`

## 3. Function Flowcharts

### `StepRSRule.__init__(self, sets: Set[str] = None, resets: Set[str] = None) -> None`
Initializes a step R/S container with rule sets and resets.

```mermaid
graph TD
    START([Start]) --> A["LD self, sets, resets"]
    A --> B["SET self.sets = sets OR empty set<br/>SET self.resets = resets OR empty set"]
    B --> END([End])
```

### `ActionRule.__init__(self, trigger_stages: List[str] = None, condition: Optional[str] = None, statement: Optional[str] = None, else_statement: Optional[str] = None) -> None`
Initializes a conditional action rule structure.

```mermaid
graph TD
    START([Start]) --> A["LD self, trigger_stages, condition, statement, else_statement"]
    A --> B["SET self.trigger_stages = trigger_stages OR []<br/>SET self.condition = condition"]
    B --> C["SET self.statement = statement<br/>SET self.else_statement = else_statement"]
    C --> END([End])
```

### `BehaviorIR.__init__(self, rs_table: Dict[str, StepRSRule] = None, action_table: Dict[str, ActionRule] = None) -> None`
Initializes the master IR container holding both compilation tables.

```mermaid
graph TD
    START([Start]) --> A["LD self, rs_table, action_table"]
    A --> B["SET self.rs_table = rs_table OR {}<br/>SET self.action_table = action_table OR {}"]
    B --> END([End])
```