# Phase 6 — Testing Report

## 1. Testing Objective

Testing verifies that the energy model loads its configuration, classifies switches correctly, calculates energy for each scenario and rejects invalid inputs.

## 2. Test Environment

- Operating environment: Ubuntu Mininet VM
- Programming language: Python
- Test framework: Python unittest
- Implementation: Phase_6/energy_model/energy_model.py
- Test file: Phase_6/tests/test_energy_model.py

## 3. Test Cases

| Test | Expected behavior |
|---|---|
| Low scenario calculation | Returns 1140 J for P3 and 60 seconds |
| Nominal scenario calculation | Returns 1560 J for P3 and 60 seconds |
| High scenario calculation | Returns 1980 J for P3 and 60 seconds |
| P1 classification | S1 and S4 active; S2 and S3 idle |
| P2 classification | S1, S2 and S4 active; S3 idle |
| P3 classification | S1, S3 and S4 active; S2 idle |
| Zero duration | Raises ValueError |
| Negative duration | Raises ValueError |
| Invalid path | Raises ValueError |
| Invalid scenario | Raises ValueError |

## 4. Execution Command

Run the tests from the repository root:

```bash
python3 -m unittest discover -s Phase_6/tests -p "test_*.py" -v
```

## 5. Test Results

The test suite was executed successfully. All 10 tests passed.

The successful tests verify the expected scenario calculations, path-based switch classification and validation of invalid inputs.

## 6. Compilation Check

The energy model was also checked for Python syntax errors using:

```bash
python3 -m py_compile Phase_6/energy_model/energy_model.py
```

The compilation check completed successfully.

## 7. Testing Limitations

These tests verify software behavior and arithmetic under the configured assumptions. They do not validate the assumed wattage against physical equipment measurements. They also do not establish real-world energy savings.
