# B.A.S.T.A.R.D. - Bare-metal Automated Scaffolding Tool for Architecture & Relay Development

Code generation tool designed to compile GRAFCET behavior models (PLCOpen XML format) into intermediate representations and generate control code (R/S validation tables and action logic) under the following standards or methodologies:

-  [IEC 60848 (Grafcet)](https://tienda.aenor.com/p/norma-iec-60848-2002-18081)
-  [MeiA Methodology](https://web-argitalpena.adm.ehu.es/pdf/UMAPD267494.pdf)

## Dependencies

- Python 3.10+
- Standard library modules (`xml.tree.ElementTree`, `argparse`, `pathlib`, etc.)

## Fast Start

The entry point is `bastard.py`, which coordinates parsing, behaviour compilation, and code generation.

### Default execution (reads from `input/` and writes to `output/grafcet/`)
```bash
python bastard.py
```

### Custom CLI arguments
You can specify custom input and output directories:
```bash
python bastard.py --input-folder examples/ --output-folder output/grafcet/
```

## Project Structure

- `input/`: Directory for input PLCOpen XML files (`.xml`).
- `output/grafcet/`: Generated Python control code (`rs_table.py`, `action_table.py`) and intermediate artifacts (`ir_files/`).
- `src/`: Layered architecture subsystems (BEH, COD, IR, etc.).
- `tests/`: Integration and end-to-end verification test suites.
- `docs/`: Documentation of the project
- `examples/`: Example folders for easy testing in your system.

## Development Roadmap & Status

| Version | Milestone                          | Status |
|--------|-------------------------------------|--------|
| v2.0.0 | Grafcet-to-code Generation | 🔄 **Current Phase**  |
| v2.1.0 | C backend implementation |  ⏳ Pending |
| v2.2.0 | Reverse model generation and comparison |  ⏳ Pending |
| v2.3.0 | Traceability artifact generation  |  ⏳ Pending |
| v2.4.0 | Behaviour Bootstrap |  ⏳ Pending |
| v2.5.0 | Mermaid_Flowchart-to-code Generation|  ⏳ Pending |

## License

This project is licensed under the [MIT License](LICENSE).