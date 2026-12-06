# Task: Add Stateful Resource/Metabolic Budget Tracking to Click Context

## Objective
Add `set_homeostatic_budget(energy=100.0, setpoint=100.0, critical_floor=20.0)` and `consume_budget(cost, label='')` methods on `click.Context` so CLI commands can track remaining resource/energy budget clamped to [0.0, 100.0], compute homeostatic deviation `abs(current - setpoint)`, and raise a `click.ClickException` when budget drops to or below `critical_floor`.

## Target Repository
- Repository: `pallets/click` (`https://github.com/pallets/click.git`)
- Base Commit: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `src/click/core.py` starting from the unmodified repository at `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `tests/test_homeostatic_factory.py` pass.
