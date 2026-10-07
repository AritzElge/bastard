from __future__ import annotations
import pytest
from src.subsystems.beh.astnode import ASTNode  # Ejemplo con una clase existente del subsistema

def test_ast_node_initialization() -> None:
    """Valida la instanciación y el estado inicial de la clase ASTNode."""
    node = ASTNode(
        local_id="1",
        kind="step",
        name="Step0",
        initial=True,
        condition=""
    )

    # 1. Comprobación de atributos y estado inicial
    assert node.local_id == "1"
    assert node.kind == "step"
    assert node.name == "Step0"
    assert node.initial is True
    assert node.condition == ""
    assert isinstance(node.actions, list)
    assert len(node.actions) == 0

def test_ast_node_mutability_and_methods() -> None:
    """Valida la modificación de atributos y el comportamiento de la clase."""
    node = ASTNode(local_id="2", kind="transition", name="T1")
    
    # Simular asignación de condición posterior
    node.condition = "x > 5"
    assert node.condition == "x > 5"

    # Simular adición de acciones
    action_item = {"name": "Act1", "qualifier": "N", "statement": "out := 1;"}
    node.actions.append(action_item)
    
    assert len(node.actions) == 1
    assert node.actions[0]["statement"] == "out := 1;"