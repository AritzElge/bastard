# SSysID-BEH-00-Behavior Compiler Module Design

## Overview

The Behavior Compiler is a Python module responsible for parsing PLCopen XML files and generating an Intermediate Representation (IR) suitable for further processing (e.g., generating Mermaid diagrams, Python code, verification models, etc.).

## Objectives

- Parse PLCopen XML files into an IR that captures the structure of the SFC (Sequential Function Chart) in a structured and abstract way.
- Provide a re-usable IR that can be consumed by multiple backends (e.g., Mermaid diagram generation, Python code generation, verification tools, etc.).
- Ensure robustness and flexibility in handling various PLCopen XML formats and edge cases.
