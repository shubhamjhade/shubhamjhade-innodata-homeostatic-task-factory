# Task: Add ClampedFrequencyParam Parameter Type to Click

## Objective
Implement `click.ClampedFrequencyParam(min_val=0.0, max_val=100.0, neutral=50.0)` subclassing `click.ParamType` so CLI options parse numeric values and clamp them deterministically into `[min_val, max_val]`, exposing `classify_band(value)` returning `'CRITICAL'`, `'LOW'`, `'NEUTRAL'`, `'HIGH'`, or `'PEAK'`.

## Target Repository
- Repository: `pallets/click` (`https://github.com/pallets/click.git`)
- Base Commit: `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `src/click/types.py` starting from the unmodified repository at `874ca2bc1c30d93a4ac6e36a15ed685eafe89097`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `tests/test_homeostatic_factory.py` pass.
