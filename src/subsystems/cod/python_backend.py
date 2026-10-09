"""
Module: python_backend.py
Subsystem: Code Generator (COD) - Backend Definitions
Source of Truth: docs/implementation/subsystems/cod/SSysID-COD-MOD-python-backend.md
"""

PYTHON_BACKEND_DICT = {
    "syntax": "python",
    "extension": ".py",
    "templates": {
        "file_header": "",
        "function_header": "def {name}():",
        "function_call": "{name}()",
        "SET": "    if ({condition}):\n        NEXT_STEP[{step}] = True",
        "RESET": "    if ({condition}):\n        NEXT_STEP[{step}] = False",
        "function_bottom": "\n",
        "step_id": "STEP[{step_id}]"
    },
    "operator": {
        "AND":" and ",
        "OR": " or ",
        "+": " + ",
        "-": " - ",
        "/": " / ",
        "*": " * ",
        "!": " not ",
        "NOT": " not ",
        "==": " == ",
        ">": " > ",
        "<": " < ",
        ">=": " >= ",
        "<=": " <= ",
        "!=": " != ",
        "(": "(",
        ")": ")"
    }
}