# Task: Add Deterministic Valence & Multiplier Evaluator Helper on Click Context

## Objective
Add `evaluate_valence_shift(base_state, deltas, length)` on `click.Context` computing `max(0.0, min(100.0, base_state + sum(deltas) / max(1, length)))` rounded to 4 decimal places so commands can apply normalized state shifts.

## Target Repository
- Repository: `pallets/click` (`https://github.com/pallets/click.git`)
- Base Commit: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `src/click/core.py` starting from the unmodified repository at `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `tests/test_homeostatic_factory.py` pass.
