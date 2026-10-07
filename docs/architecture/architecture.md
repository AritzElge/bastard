# High Level Orchestator (Main GRAFCET) - Happy Path

| Stage | Name | Description |
|-------|------|-------------|
| Stage 0: Initialization | Initialization State | This serves as a known starting point and does not perform any actions. This stage ensures that the GRAFCET starts in a predictable and consistent state. |
| Stage 1: System Readiness Check | System Readiness Check | The Main GRAFCET verifies that all required files, folders, and system conditions are in place. This includes validation of input models to ensure they are correct and usable. |
| Stage 2: Code Generation | Code Generation | The Main GRAFCET triggers the Code Generation GRAFCET to generate code based on the system's inputs, configuration, and model specifications. |
| Stage 3: Inverse Model Generation | Inverse Model Generation | The Main GRAFCET triggers the Inverse Model Generation GRAFCET to generate a model, such as reverse engineering, model inversion, or model generation in the reverse direction. |
| Stage 4: Inverse Model Validation | Inverse Model Validation | The Main GRAFCET validates the inverse model to ensure it is correct, consistent, and usable for the next stage. |
| Stage 5: Model Consistency Check | Model Consistency Check | The Main GRAFCET triggers the Comparison GRAFCET to compare the original model with the inverse generated model, ensuring consistency, correctness, and traceability. |
| Stage 6: Documentation Generation | Documentation Generation | The Main GRAFCET triggers the Documentation GRAFCET to generate documentation based on the code, configuration, and system state, ensuring completeness and traceability. |
| Stage 7: Presentation of Output Files | Presentation of Output Files | The Main GRAFCET presents all final output files (code, models, documentation) to the user, ensuring they are verified and ready for use. |
| Stage 8: System Finalization | System Finalization | The Main GRAFCET signals that the system has completed all tasks. It then prompts the user to decide whether to repeat the process or exit. |