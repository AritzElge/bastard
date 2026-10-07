# GRAFCET Conventions Document

1. GRAFCET Model Structure

- Root Element: <grafcet>
- Step Element: <step>
    - Attributes:
        - id (required): Unique identifier for the step.
        - name (optional): Human-readable name for the step.
    -Contains:
        - <action>: Action to be executed when the step is active.
        - <description>: Documentation for the step.
- Transition Element: <transition>
    - Attributes:
        - from (required): ID of the source step.
        - to (required): ID of the target step.
        - condition (required): Boolean condition that must be true for the transition to occur.
    - Contains:
        - <action>: Action to be executed when the transition occurs (optional).
        - <description>: Documentation for the transition.

2. Signal Naming Convention

- Signal Format: g<GRAFCET_NAME>_<SIGNAL_NAME>
    - g: Prefix indicating a global signal.
    - <GRAFCET_NAME>: Name of the GRAFCET that originates or uses the signal.
    - <SIGNAL_NAME>: Descriptive name for the signal.

3. Step and Transition Documentation

- Each step and transition must have a <description> with the following fields:
    - <purpose>: What the step or transition is intended to do.
    - <inputs>: What inputs are required for the step or transition.
    - <outputs>: What outputs are produced by the step or transition.
    - <conditions>: What conditions must be met for the step or transition to activate.
    - <dependencies>: What other steps or signals are required for the step or transition to function.

4. Code Generation Rules

-   Step Activation Logic ('rs_table()'):
    - For each transition, generate a set and reset rule in the rs_table() function.
- Step Action Logic (update_compute()):
    - For each step, generate a print statement or function call in the update_compute()
 function.

5. Execution Order and Priority

- GRAFCETs are executed in a defined order.
- Execution order is defined in the rs_table() function, and must be documented.
- Execution order is sequential and determined by the order in which transitions and sets/resets are written in the code.
- Execution order must be documented and traceable in the GRAFCET model.


6. Shared Resources and Variables

- Shared variables (e.g., gStartingConditions_ended_startingConditions) must be documented and managed carefully.
- Shared variables should be explicitly defined in the model and documented.

7. Traceability Matrix
- A traceability matrix must be created to map:
    - GRAFCET steps to code.
    - GRAFCET transitions to code.
    - GRAFCET signals to code.
    - GRAFCET documentation to code.

Summary of GRAFCET Conventions Document
This document will serve as the source of truth for all GRAFCET models, code, and documentation. It ensures consistency, traceability, and reusability across the project.

