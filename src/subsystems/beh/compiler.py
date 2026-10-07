"""
Module: compiler.py
Subsystem: Behavior Compiler (BEH)
Source of Truth: docs/implementation/subsystems/beh/SSysID-BEH-MOD-compiler.md
Author: Aritz Elgezabal
"""

from __future__ import annotations
from typing import Dict, List, Set, Tuple, Any
from .astnode import ASTNode
from ..ir.irtables import StepRSRule, ActionRule, BehaviorIR
from .parser import prev_steps, next_steps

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

def compile_rs_table(nodes: Dict[str, ASTNode], incoming: Dict[str, List[str]], outgoing: Dict[str, List[str]]) -> Dict[str, StepRSRule]:
    """
    Compiles graph connectivity into structured StepRSRule objects for each step,
    handling standard steps, selections (OR), and simultaneous divergences/convergences (AND).
    """
    rs_table: Dict[str, StepRSRule] = {}

    for n in nodes.values():
        if n.kind == "step":
            step_name = n.name or f"ID_{n.local_id}"
            rs_table[step_name] = StepRSRule(sets=set(), resets=set())

    for n in nodes.values():
        if n.kind == "transition":
            cond = n.condition or "TRUE"
            prev_nodes = prev_steps(n.local_id, nodes, incoming)
            
            # Detect if there is a simultaneous divergence or convergence
            is_simultaneous_div = any(
                nodes.get(dest).kind == "simultaneousdivergence" 
                for dest in outgoing.get(n.local_id, [])
            )
            is_simultaneous_conv = any(
                nodes.get(dest).kind == "simultaneousconvergence" 
                for dest in outgoing.get(n.local_id, [])
            )

            next_nodes = set()
            for dest in outgoing.get(n.local_id, []):
                next_nodes |= next_steps(dest, nodes, outgoing)

            for a in prev_nodes:
                for b in next_nodes:
                    if b in rs_table:
                        rs_table[b].sets.add(f"({a}) AND ({cond})")

                if a in rs_table:
                    if is_simultaneous_div and len(next_nodes) > 1:
                        # For divergence (AND), reset requires that all parallel branches are active
                        branches_str = " AND ".join(sorted([f"({b})" for b in next_nodes]))
                        rs_table[a].resets.add(branches_str)
                    elif is_simultaneous_conv and len(next_nodes) > 1:
                        # For convergence (AND), reset requires that all parallel branches are active
                        branches_str = " AND ".join(sorted([f"({b})" for b in next_nodes]))
                        rs_table[a].resets.add(branches_str)
                    else:
                        # Standard behavior / selection (OR)
                        for b in next_nodes:
                            rs_table[a].resets.add(f"({b})")

        elif n.kind == "jumpstep":
            target = n.target_name
            if target:
                cond = "TRUE"
                for p_id in incoming.get(n.local_id, []):
                    p_node = nodes.get(p_id)
                    if p_node and p_node.kind == "transition":
                        if p_node.condition:
                            cond = p_node.condition
                        prev_nodes = prev_steps(p_id, nodes, incoming)
                        for a in prev_nodes:
                            if target in rs_table:
                                rs_table[target].sets.add(f"({a}) AND ({cond})")
                            if a in rs_table:
                                rs_table[a].resets.add(f"({target})")

    return rs_table

def compile_action_table(nodes: Dict[str, ASTNode]) -> Dict[str, ActionRule]:
    """
    Compiles step actions into structured ActionRule objects,
    supporting multi-stage triggers (OR logic), conditions, and else clauses.
    """
    action_table: Dict[str, ActionRule] = {}

    for n in nodes.values():
        if n.kind != "step":
            continue
        
        step_name = n.name or f"ID_{n.local_id}"
        raw_actions = n.actions
        
        for act in raw_actions:
            act_name = act.get("name") or "DefaultAction"
            if act_name not in action_table:
                action_table[act_name] = ActionRule(
                    trigger_stages=[],
                    condition=act.get("condition"),
                    statement=act.get("statement"),
                    else_statement=act.get("else_statement")
                )
            
            if step_name not in action_table[act_name].trigger_stages:
                action_table[act_name].trigger_stages.append(step_name)

    return action_table

def compile_behavior_ir(
    nodes: Dict[str, ASTNode],
    incoming: Dict[str, List[str]],
    outgoing: Dict[str, List[str]]
) -> BehaviorIR:
    """
    Main compilation entry point: produces the complete BehaviorIR container.
    """
    rs_table = compile_rs_table(nodes, incoming, outgoing)
    action_table = compile_action_table(nodes)
    return BehaviorIR(rs_table=rs_table, action_table=action_table)

def write_ir_file(ir: BehaviorIR, filepath: str) -> None:
    """
    Serializes a BehaviorIR instance into a .ir text file format for persistence and traceability.
    """
    lines = []
    lines.append("[BEHAVIOR_IR]")
    
    lines.append("\n[RS_TABLE]")
    for step_name in sorted(ir.rs_table.keys()):
        rule = ir.rs_table[step_name]
        sets_str = " AND ".join(sorted(rule.sets))
        resets_str = " OR ".join(sorted(rule.resets))
        lines.append(f"step.{step_name}.sets = [{sets_str}]")
        lines.append(f"step.{step_name}.resets = [{resets_str}]")

    lines.append("\n[ACTION_TABLE]")
    for act_name in sorted(ir.action_table.keys()):
        rule = ir.action_table[act_name]
        stages_str = ", ".join(rule.trigger_stages)
        lines.append(f"action.{act_name}.trigger_stages = [{stages_str}]")
        lines.append(f"action.{act_name}.condition = {rule.condition}")
        lines.append(f"action.{act_name}.statement = {rule.statement}")
        lines.append(f"action.{act_name}.else_statement = {rule.else_statement}")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")