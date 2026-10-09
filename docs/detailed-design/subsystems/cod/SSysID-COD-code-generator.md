# SSysID-BEH-03-Code Generator Subsystem Design

## Overview

The Code Generator is a Python subsystem responsible for reading an Intermediate Representation (IR) and generating a deterministic code using the selected backend (defaulted with python).

## Objectives

- Read Intermediate Representation (IR) files
- Create PLC Scan-Cycle-like loop
- Create `grafcet` subystem for target
- Create `read_inputs` module for target's grafcet subsystem
- Create `rs_table` module for target's grafcet subsystem
- Keep different grafcet rs tables `separated into different functions`
    - If possible, separate for readability, not logically with the use of `forced inline`
- Create `update_outputs` module for target's grafcet subsystem
- Create `data` module for target's grafcet subsystem
