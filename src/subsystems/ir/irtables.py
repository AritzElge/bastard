"""
Module: irtables.py
Subsystem: Intermediate Representation (IR)
Source of Truth: docs/implementation/subsystems/ir/SSysID-IR-MOD-irtables.md
Author: Aritz Elgezabal
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional, Any

@dataclass
class StepRSRule:
    """Represents the Set and Reset conditions for a specific GRAFCET step."""
    sets: Set[str] = field(default_factory=set) #touple instead?
    resets: Set[str] = field(default_factory=set)

@dataclass
class ActionRule:
    """Represents a conditional action rule driven by one or more stages."""
    trigger_stages: List[str] = field(default_factory=list)
    condition: Optional[str] = None
    statement: Optional[str] = None
    else_statement: Optional[str] = None

@dataclass
class BehaviorIR:
    """Intermediate Representation (IR) container holding the compiled R/S and Action tables."""
    rs_table: Dict[str, StepRSRule] = field(default_factory=dict)
    action_table: Dict[str, ActionRule] = field(default_factory=dict)
