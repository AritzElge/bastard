from __future__ import annotations
import pytest
from src.subsystems.beh.irtables import StepRSRule, ActionRule, BehaviorIR

def test_step_rs_rule_initialization() -> None:
    """Valida la instanciación y valores por defecto de StepRSRule."""
    rule = StepRSRule()
    assert isinstance(rule.sets, set)
    assert isinstance(rule.resets, set)
    assert len(rule.sets) == 0
    assert len(rule.resets) == 0

    # Valida asignación explícita
    custom_rule = StepRSRule(sets={"T1"}, resets={"T2"})
    assert custom_rule.sets == {"T1"}
    assert custom_rule.resets == {"T2"}

def test_action_rule_initialization() -> None:
    """Valida la instanciación y valores por defecto de ActionRule."""
    rule = ActionRule()
    assert isinstance(rule.trigger_stages, list)
    assert len(rule.trigger_stages) == 0
    assert rule.condition is None
    assert rule.statement is None
    assert rule.else_statement is None

    # Valida asignación explícita
    custom_rule = ActionRule(
        trigger_stages=["Step0"],
        condition="x > 0",
        statement="val := 1;",
        else_statement="val := 0;"
    )
    assert custom_rule.trigger_stages == ["Step0"]
    assert custom_rule.condition == "x > 0"
    assert custom_rule.statement == "val := 1;"
    assert custom_rule.else_statement == "val := 0;"

def test_behavior_ir_container() -> None:
    """Valida la estructura y contenedores de BehaviorIR."""
    ir = BehaviorIR()
    assert isinstance(ir.rs_table, dict)
    assert isinstance(ir.action_table, dict)
    assert len(ir.rs_table) == 0
    assert len(ir.action_table) == 0

    # Simular llenado de tablas IR
    ir.rs_table["Step0"] = StepRSRule(sets={"T3"}, resets={"T1"})
    ir.action_table["Act1"] = ActionRule(trigger_stages=["Step0"], statement="out := true;")

    assert "Step0" in ir.rs_table
    assert ir.rs_table["Step0"].sets == {"T3"}
    assert "Act1" in ir.action_table
    assert ir.action_table["Act1"].statement == "out := true;"