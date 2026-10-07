"""
Module: astnode.py
Subsystem: Behavior Compiler (BEH)
Source of Truth: docs/implementation/subsystems/beh/SSysID-BEH-MOD-astnode.md
Author: Aritz Elgezabal
"""

from __future__ import annotations
from typing import List, Dict, Any

class ASTNode:
    def __init__(
        self, 
        local_id: str, 
        kind: str, 
        name: str = "", 
        initial: bool = False, 
        condition: str = "", 
        target_name: str = "",
        actions: List[Dict[str, Any]] | None = None
    ) -> None:
        self.local_id = local_id
        self.kind = kind
        self.name = name
        self.initial = initial
        self.condition = condition
        self.target_name = target_name
        self.actions = actions if actions is not None else []