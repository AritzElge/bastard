# SSysID-BEH-02-Behavior Compiler Subsystem Design

## Overview

The Behavior Compiler is a Python subsystem responsible for parsing PLCopen XML files and generating an Intermediate Representation (IR) suitable for further processing (e.g., generating Mermaid diagrams, Python code, verification models, etc.).

## Objectives

- Parse PLCopen XML files into an IR that captures the structure of the SFC (Sequential Function Chart) in a structured and abstract way.
- Ensure robustness and flexibility in handling various PLCopen XML formats and edge cases.
