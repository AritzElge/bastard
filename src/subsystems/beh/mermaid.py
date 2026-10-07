"""
Module: mermaid.py
Subsystem: Behavior Compiler (BEH)
Source of truth: docs/implementation/subsystems/beh/SSysID-BEH-MOD-mermaid.md
Author: Aritz Elgezabal
"""

# External Dependencies
from __future__ import annotations
import os
from typing import Dict, List, Optional, Set, Tuple
from .astnode import ASTNode

# Funtions
# prev_steps(node_id: str, nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]
def prev_steps(node_id: str, nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]:
    if seen is None:
        seen = set()
    if node_id in seen:
        return set()
    seen.add(node_id)

    n = nodes[node_id]
    if n.kind == "step":
        return {n.name or f"ID_{n.local_id}"}
    
    out: Set[str] = set()
    for p in incoming.get(node_id, []):
        out |= prev_steps(p, nodes, incoming, set(seen))
    return out

# next_steps(node_id: str, nodes: Dict[str, ASTNode], outgoing: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]
def next_steps(node_id: str, nodes: Dict[str, ASTNode], outgoing: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]:
    if seen is None:
        seen = set()
    if node_id in seen:
        return set()
    seen.add(node_id)

    n = nodes[node_id]
    if n.kind == "step":
        return {n.name or f"ID_{n.local_id}"}
    if n.kind == "jumpStep":
        return {n.target_name} if n.target_name else set()
    
    out: Set[str] = set()
    for p in outgoing.get(node_id, []):
        out |= next_steps(p, nodes, outgoing, set(seen))
    return out

# build_edges(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str, List[str]]) -> Tuple[Set[str]], Set[Tuple[str, str, str]], Set[str]]
def build_edges(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str,List[str]]) -> Tuple[Set[str], Set[Tuple[str, str, str]], Set[str]]:
    steps: Set[str] = set()
    initial: Set[str] = set()
    for n in nodes.values():
        if n.kind == "step":
            s = n.name or f"ID_{n.local_id}"
            steps.add(s)
            if n.initial:
                initial.add(s)
    
    edges: Set[Tuple[str, str, str]] = set()
    for n in nodes.values():
        if n.kind != "transition":
            continue
        cond = n.condition or "TRUE"
        p = prev_steps(n.local_id, nodes, incoming)
        q = set()
        for dest in outgoing.get(n.local_id, []):
            q |= next_steps(dest, nodes, outgoing)
        for a in p:
            for b in q:
                edges.add((a, b, cond))
    return steps, edges, initial

# write_mermaid(path: str, title: str, steps: Set[str], edges: Set[Tuple[str, str, str]], initial: Set[str]) -> None
def write_mermaid(path: str, title: str, steps: Set[str], edges: Set[Tuple[str, str, str]], initial: Set[str]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines: List[str] = []
    lines.append("stateDiagram")
    lines.append(f"    %% {title}")

    for s in sorted(steps):
        lines.append(f"    state \"{s}\" as {s}")

    for s in sorted(initial):
        lines.append(f"    [*] --> {s}")
    
    for src, dst, cond in sorted(edges):
        lines.append(f"    {src} --> {dst}: {cond}")
    
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")