# Task: Add Passive Homeostatic Restoration Helper on Click Context

## Objective
Add `restore_homeostasis(current_state, target=50.0, rate=0.1)` on `click.Context` returning `round(current_state + (target - current_state) * rate, 4)` so idle or unperturbed CLI runs drift smoothly back toward equilibrium.

## Target Repository
- Repository: `pallets/click` (`https://github.com/pallets/click.git`)
- Base Commit: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `src/click/core.py` starting from the unmodified repository at `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `tests/test_homeostatic_factory.py` pass.
