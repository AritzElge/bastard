# SSRS-BEH-MOD-IRTABLES: Behavior Intermediate Representation (IR) Tables Module Requirements Specification

## 1. Module Identification and Scope
- **Subsystem Code:** BEH
- **Module Identifier:** MOD-IRTABLES
- **Scope:** Defines the specific functional, interface, and performance requirements that this module must satisfy to fulfill its role within the Behavior (BEH) subsystem. The module is responsible for defining the data structures used to represent the intermediate representation (IR) of behavior definitions, including `StepRSRule`, `ActionRule`, and `BehaviorIR`.

## 2. Applicable Standards & References
- **IEC 61131-3** (Programming languages for programmable controllers)
- **PLCopen XML** (Standard for representing behavior in XML format)
- **SSRS-BEH-IMP.md** – Parent Behavior Subsystem Requirements.

## 3. Module Requirements

### 3.1 Functional Requirements

| Identifier | Requirement Name | Technical Specification |
|------------|------------------|-------------------------|
| **REQ-BEH-IRTABLES-FUN-001** | StepRSRule Definition | The module shall define a `StepRSRule` class representing the Set and Reset conditions for a specific GRAFCET step. |
| **REQ-BEH-IRTABLES-FUN-002** | ActionRule Definition | The module shall define an `ActionRule` class representing a conditional action rule driven by one or more stages. |
| **REQ-BEH-IRTABLES-FUN-003** | BehaviorIR Definition | The module shall define a `BehaviorIR` class as an intermediate representation (IR) container holding the compiled R/S and Action tables. |

### 3.2 Interface Requirements

| Identifier | Interface Target | Technical Specification |
|------------|------------------|-------------------------|
| **REQ-BEH-IRTABLES-INT-001** | StepRSRule | The module must expose the `StepRSRule` class for use by the compiler module. |
| **REQ-BEH-IRTABLES-INT-002** | ActionRule | The module must expose the `ActionRule` class for use by the compiler module. |
| **REQ-BEH-IRTABLES-INT-003** | BehaviorIR | The module must expose the `BehaviorIR` class for use by the compiler module. |

### 3.3 Performance & Constraints

| Identifier | Constraint Type | Technical Specification |
|------------|-----------------|-------------------------|
| **REQ-BEH-IRTABLES-PER-001** | Execution Time | The module must complete execution within 1 millisecond for typical operations on `StepRSRule`, `ActionRule`, and `BehaviorIR` instances. |
| **REQ-BEH-IRTABLES-PER-002** | Memory Usage | The module must use no more than 1 MB of memory for the data structures defined in this module. |
| **REQ-BEH-IRTABLES-PER-003** | Determinism | The module must produce identical output for the same input, ensuring consistency and predictability. |

## 4. Traceability Matrix
Mapping module requirements to parent subsystem requirements.

| Module Requirement ID | Parent SSRS Requirement ID | Verification Method |
|-----------------------|----------------------------|---------------------|
| REQ-BEH-IRTABLES-FUN-001 | REQ-BEH-FUN-006            | Interface Review |
| REQ-BEH-IRTABLES-FUN-002 | REQ-BEH-FUN-007            | Interface Review |
| REQ-BEH-IRTABLES-FUN-003 | REQ-BEH-FUN-008            | Interface Review |
| REQ-BEH-IRTABLES-INT-001 | REQ-BEH-INT-004            | Interface Review |
| REQ-BEH-IRTABLES-INT-002 | REQ-BEH-INT-005            | Interface Review |
| REQ-BEH-IRTABLES-INT-003 | REQ-BEH-INT-006            | Interface Review |
| REQ-BEH-IRTABLES-PER-001 | REQ-BEH-PER-004            | Performance Test |
| REQ-BEH-IRTABLES-PER-002 | REQ-BEH-PER-005            | Performance Test |
| REQ-BEH-IRTABLES-PER-003 | REQ-BEH-PER-006            | Determinism Test |