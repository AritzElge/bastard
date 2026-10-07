"""
Module: parser.py
Subsystem: Behavior Compiler (BEH)
Source of Truth: docs/implementation/subsystems/beh/SSysID-BEH-MOD-parser.md
Author: Aritz Elgezabal
"""

# External Dependencies
from __future__ import annotations
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple, Any
from .astnode import ASTNode

# Functions
# 1. local_name(tag:str) -> str

def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag

# 2. find_children(elem: ET.Element, name: str) -> List[ET.Element]

def find_children(elem: ET.Element, name: str) -> List[ET.Element]:
    return [c for c in list(elem) if local_name(c.tag).lower() == name.lower()]

# 3. find_first_child(elem: ET.Element, name: str) -> Optional[ET.Element]

def find_first_child(elem: ET.Element, name: str) -> Optional[ET.Element]:
    for c in list(elem):
        if local_name(c.tag).lower() == name.lower():
            return c
    return None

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

# 4. get_text_recursive(elem: Optional[ET.Element]) -> str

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

# 5. parse_graph(xml_path: str) -> Tuple[...]

def parse_graph(xml_path: str) -> Tuple[str, Dict[str, ASTNode], Dict[str, List[str]], Dict[str, List[str]]]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    pou_name = "SFC"
    pou = root.find(".//{*}pou")
    if pou is not None and pou.get("name"):
        pou_name = pou.get("name") or pou_name

    sfc = None
    for elem in root.iter():
        if local_name(elem.tag).lower() == "sfc" and len(list(elem)) > 0:
            has_steps = any(local_name(c.tag).lower() in {"step", "transition"} for c in elem.iter())
            if has_steps:
                sfc = elem
                break
    
    if sfc is None:
        for elem in root.iter():
            if local_name(elem.tag).lower() == "sfc" and len(list(elem)) > 0:
                sfc = elem
                break

    if sfc is None:
        raise ValueError(f"No SFC body found in {xml_path}")

    allowed = {"step", "transition", "selectiondivergence", "selectionconvergence", "simultaneousdivergence", "simultaneousconvergence", "jumpstep"}
    nodes: Dict[str, ASTNode] = {}
    incoming: Dict[str, List[str]] = {}
    outgoing: Dict[str, List[str]] = {}

    # Temporary dictionary to map step_id -> list of actions extracted from external actionBlocks
    external_actions: Dict[str, List[Dict[str, Any]]] = {}

    # 1. Pre-process external actionBlocks and associate them with the referenced step
    for act_block in sfc.iter():
        if local_name(act_block.tag).lower() == "actionblock":
            target_step_id = None
            for cpin in find_children(act_block, "connectionPointIn"):
                conn = find_first_child(cpin, "connection")
                if conn is not None:
                    ref_id = conn.get("refLocalId", "")
                    if ref_id:
                        target_step_id = ref_id
                        break
            
            if target_step_id:
                if target_step_id not in external_actions:
                    external_actions[target_step_id] = []
                
                for act in find_children(act_block, "action"):
                    act_name = act.get("name", "")
                    qualifier = act.get("qualifier", "N")
                    statement = " ".join(get_text_recursive(
                        find_first_child(act, "expression") or 
                        find_first_child(act, "body") or 
                        find_first_child(act, "inline")
                    ).split())
                    external_actions[target_step_id].append({
                        "name": act_name,
                        "qualifier": qualifier,
                        "statement": statement
                    })

    for elem in sfc.iter():
        kind = local_name(elem.tag).lower()
        if kind not in allowed:
            continue
        local_id = elem.get("localId", "")
        if not local_id:
            continue
        
        n = ASTNode(
            local_id=local_id,
            kind=kind,
            name=elem.get("name",""),
            initial=(elem.get("initialStep", "false").lower() == "true"),
            target_name=elem.get("targetName","")
        )
        if kind == "transition":
            n.condition = " ".join(get_text_recursive(find_first_child(elem, "condition")).split())
        elif kind == "step":
            actions_list: List[Dict[str, Any]] = []
            
            # Internal action blocks or direct actions
            for act_block in find_children(elem, "actionBlock"):
                for act in find_children(act_block, "action"):
                    act_name = act.get("name", "")
                    qualifier = act.get("qualifier", "N")
                    statement = " ".join(get_text_recursive(find_first_child(act, "expression")).split())
                    actions_list.append({
                        "name": act_name,
                        "qualifier": qualifier,
                        "statement": statement
                    })
            
            for act in find_children(elem, "action"):
                act_name = act.get("name", "")
                qualifier = act.get("qualifier", "N")
                statement = " ".join(get_text_recursive(find_first_child(act, "expression") or find_first_child(act, "body")).split())
                actions_list.append({
                    "name": act_name,
                    "qualifier": qualifier,
                    "statement": statement
                })

            # Append external actions associated with this step
            if local_id in external_actions:
                actions_list.extend(external_actions[local_id])
                
            n.actions = actions_list

        nodes[local_id] = n
        incoming[local_id] = []
        outgoing[local_id] = []

    for dest_elem in sfc.iter():
        kind = local_name(dest_elem.tag).lower()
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