# Task: Add Urgency Tier & Recommended Mode Resolver on Click Context

## Objective
Add `resolve_urgency_mode(state_value)` on `click.Context` mapping a `[0, 100]` internal frequency/state score to a deterministic `(tier, recommended_mode)` tuple: `<= 20` -> `('EMERGENCY', 'recover')`, `<= 40` -> `('ELEVATED', 'adjust')`, `<= 75` -> `('NOMINAL', 'maintain')`, `> 75` -> `('OPTIMAL', 'explore')`.

## Target Repository
- Repository: `pallets/click` (`https://github.com/pallets/click.git`)
- Base Commit: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `src/click/core.py` starting from the unmodified repository at `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `tests/test_homeostatic_factory.py` pass.
