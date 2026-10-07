#!/usr/bin/env python3
"""Convert PLCOpen XML to Mermaid stateDiagram"""

from __future__ import annotations

import argparse
import os
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Set, Tuple

def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag

def find_children(elem: ET.Element, name: str) -> List [ET.Element]:
    return [c for c in list(elem) if local_name(c.tag) == name]

def find_first_child(elem: ET.Element, name:str) -> Optional[ET.Element]:
    for c in list(elem):
        if local_name(c.tag) == name:
            return c
    return None

def get_text_recursive(elem: Optional[ET.Element]) -> str:
    if elem is None:
        return ""
    parts: List[str] = []
    if elem.text:
        parts.append(elem.text)
    for child in list(elem):
        parts.append(get_text_recursive(child))
        if child.tail:
            parts.append(child.tail)
    return "".join(parts).strip()

class N:
    def __init__(self, local_id: str, kind: str, name: str = "", initial: bool = False, condition: str = "", target_name: str = "") -> None:
        self.local_id = local_id
        self.kind = kind
        self.name = name
        self.initial = initial
        self.condition = condition
        self.target_name = target_name
    
def parse_graph(xml_path: str) -> Tuple[str, Dict[str, N], Dict[str, List[str]], Dict[str, List[str]]]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    pou_name = "SFC"
    pou = root.find(".//{*}pou")
    if pou is not None and pou.get("name"):
        pou_name = pou.get("name") or pou_name

    sfc = None
    for elem in root.iter():
        if local_name(elem.tag).lower() == "sfc":
            sfc = elem
            break
    
    if sfc is None:
        raise ValueError(f"No SFC body found in {xml_path}")

    allowed = {"step", "transition", "selectionDivergence", "selectionConvergence", "jumpStep"}
    nodes: Dict[str, N] = {}
    incoming: Dict[str, List[str]] = {}
    outgoing: Dict[str, List[str]] = {}

    for elem in list(sfc):
        kind = local_name(elem.tag)
        if kind not in allowed:
            continue
        local_id = elem.get("localId", "")
        if not local_id:
            continue
        
        n = N(
            local_id=local_id,
            kind=kind,
            name=elem.get("name",""),
            initial=(elem.get("initialStep", "false").lower() == "true"),
            target_name=elem.get("targetName","")
        )
        if kind == "transition":
            n.condition = " ".join(get_text_recursive(find_first_child(elem, "condition")).split())

        nodes[local_id] = n
        incoming[local_id] = []
        outgoing[local_id] = []

    for dest_elem in list(sfc):
        kind = local_name(dest_elem.tag)
        if kind not in allowed:
            continue
        dest_id = dest_elem.get("localId", "")
        if not dest_id or dest_id not in nodes:
            continue

        for cpin in find_children(dest_elem, "connectionPointIn"):
            conn = find_first_child(cpin, "connection")
            if conn is None:
                continue
            src_id = conn.get("refLocalId", "")
            if src_id and src_id in nodes:
                incoming[dest_id].append(src_id)
                outgoing[src_id].append(dest_id)
            
    return pou_name, nodes, incoming, outgoing

def prev_steps(node_id: str, nodes: Dict[str, N], incoming: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]:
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

def next_steps(node_id: str, nodes: Dict[str, N], outgoing: Dict[str, List[str]], seen: Optional[Set[str]] = None) -> Set[str]:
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

def build_edges(nodes: Dict[str, N], incoming: Dict[str, List[str]], outgoing: Dict[str,List[str]]) -> Tuple[Set[str], Set[Tuple[str, str, str]], Set[str]]:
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
    
def main() -> int:
    parser = argparse.ArgumentParser(description="Convert PLCOpen XML to Mermaid stateDiagram")
    parser.add_argument("--input", required=True, help="Input PLCOpen XML")
    parser.add_argument("--output", required=True, help="Output Mermaid.mmd path")
    args = parser.parse_args()

    title, nodes, incoming, outgoing = parse_graph(args.input)
    steps, edges, initial = build_edges(nodes, incoming, outgoing)
    write_mermaid(args.output, title, steps, edges, initial)

    print(f"Mermaid generated: {args.output}")
    print(f"Steps: {len(steps)}")
    print(f"Edges: {len(edges)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())