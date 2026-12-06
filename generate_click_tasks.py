import argparse
import json
import subprocess
from pathlib import Path
from typing import Dict, List


FEATURE_TASKS: List[Dict] = [
    {
        "task_id": "click-homeostatic-budget-01",
        "title": "Add Stateful Resource/Metabolic Budget Tracking to Click Context",
        "feature_summary": (
            "Add `set_homeostatic_budget(energy=100.0, setpoint=100.0, critical_floor=20.0)` and "
            "`consume_budget(cost, label='')` methods on `click.Context` so CLI commands can track "
            "remaining resource/energy budget clamped to [0.0, 100.0], compute homeostatic deviation "
            "`abs(current - setpoint)`, and raise a `click.ClickException` when budget drops to or below "
            "`critical_floor`."
        ),
        "target_file": "src/click/core.py",
        "test_file": "tests/test_homeostatic_factory.py",
        "test_node_ids": [
            "tests/test_homeostatic_factory.py::test_budget_consumption_and_clamping",
            "tests/test_homeostatic_factory.py::test_critical_floor_raises_click_exception",
        ],
        "snippet": """
    # --- Homeostatic & Frequency Task Factory Extension: 01 ---
    def set_homeostatic_budget(
        self, energy: float = 100.0, setpoint: float = 100.0, critical_floor: float = 20.0
    ) -> None:
        self.meta["_homeostatic_budget"] = {
            "energy": max(0.0, min(100.0, float(energy))),
            "setpoint": float(setpoint),
            "critical_floor": float(critical_floor),
        }

    def consume_budget(self, cost: float, label: str = "") -> float:
        cfg = self.meta.get("_homeostatic_budget")
        if cfg is None:
            self.set_homeostatic_budget()
            cfg = self.meta["_homeostatic_budget"]
        updated = max(0.0, min(100.0, cfg["energy"] - float(cost)))
        cfg["energy"] = updated
        if updated <= cfg["critical_floor"]:
            raise ClickException(
                f"Homeostatic critical floor reached ({updated}) during {label or 'operation'}"
            )
        return updated

    def homeostatic_deviation(self) -> float:
        cfg = self.meta.get("_homeostatic_budget")
        if cfg is None:
            return 0.0
        return abs(cfg["energy"] - cfg["setpoint"])
""",
        "test_code": """import pytest
import click
from click.testing import CliRunner


def test_budget_consumption_and_clamping():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        ctx.set_homeostatic_budget(energy=90.0, setpoint=100.0, critical_floor=20.0)
        rem = ctx.consume_budget(15.0, label="step-1")
        dev = ctx.homeostatic_deviation()
        click.echo(f"rem={rem},dev={dev}")

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "rem=75.0,dev=25.0" in res.output


def test_critical_floor_raises_click_exception():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        ctx.set_homeostatic_budget(energy=35.0, setpoint=100.0, critical_floor=25.0)
        ctx.consume_budget(15.0, label="overload")

    res = runner.invoke(cli, [])
    assert res.exit_code != 0
    assert "Homeostatic critical floor reached (20.0)" in res.output
""",
    },
    {
        "task_id": "click-clamped-frequency-param-02",
        "title": "Add ClampedFrequencyParam Parameter Type to Click",
        "feature_summary": (
            "Implement `click.ClampedFrequencyParam(min_val=0.0, max_val=100.0, neutral=50.0)` "
            "subclassing `click.ParamType` so CLI options parse numeric values and clamp them "
            "deterministically into `[min_val, max_val]`, exposing `classify_band(value)` returning "
            "`'CRITICAL'`, `'LOW'`, `'NEUTRAL'`, `'HIGH'`, or `'PEAK'`."
        ),
        "target_file": "src/click/types.py",
        "test_file": "tests/test_homeostatic_factory.py",
        "test_node_ids": [
            "tests/test_homeostatic_factory.py::test_clamped_frequency_param_bounds",
            "tests/test_homeostatic_factory.py::test_clamped_frequency_band_classification",
        ],
        "snippet": """

# --- Homeostatic & Frequency Task Factory Extension: 02 ---
class ClampedFrequencyParam(ParamType):
    name = "frequency"

    def __init__(
        self, min_val: float = 0.0, max_val: float = 100.0, neutral: float = 50.0
    ) -> None:
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.neutral = float(neutral)

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> float:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            num = float(value)
        else:
            try:
                num = float(str(value).strip())
            except ValueError:
                self.fail(f"{value!r} is not a valid frequency number.", param, ctx)
        return max(self.min_val, min(self.max_val, num))

    def classify_band(self, value: float) -> str:
        clamped = self.convert(value, None, None)
        if clamped <= 20.0:
            return "CRITICAL"
        if clamped <= 40.0:
            return "LOW"
        if clamped <= 60.0:
            return "NEUTRAL"
        if clamped <= 80.0:
            return "HIGH"
        return "PEAK"
""",
        "test_code": """import click
from click.testing import CliRunner


def test_clamped_frequency_param_bounds():
    runner = CliRunner()
    freq_type = click.ClampedFrequencyParam(min_val=0.0, max_val=100.0)

    @click.command()
    @click.option("--freq", type=freq_type, default=50.0)
    def cli(freq):
        click.echo(f"freq={freq},band={freq_type.classify_band(freq)}")

    high_res = runner.invoke(cli, ["--freq", "145.5"])
    assert high_res.exit_code == 0
    assert "freq=100.0,band=PEAK" in high_res.output

    low_res = runner.invoke(cli, ["--freq", "-12"])
    assert low_res.exit_code == 0
    assert "freq=0.0,band=CRITICAL" in low_res.output


def test_clamped_frequency_band_classification():
    freq_type = click.ClampedFrequencyParam()
    assert freq_type.classify_band(10.0) == "CRITICAL"
    assert freq_type.classify_band(30.0) == "LOW"
    assert freq_type.classify_band(50.0) == "NEUTRAL"
    assert freq_type.classify_band(70.0) == "HIGH"
    assert freq_type.classify_band(95.0) == "PEAK"
""",
    },
    {
        "task_id": "click-valence-modifier-eval-03",
        "title": "Add Deterministic Valence & Multiplier Evaluator Helper on Click Context",
        "feature_summary": (
            "Add `evaluate_valence_shift(base_state, deltas, length)` on `click.Context` "
            "computing `max(0.0, min(100.0, base_state + sum(deltas) / max(1, length)))` "
            "rounded to 4 decimal places so commands can apply normalized state shifts."
        ),
        "target_file": "src/click/core.py",
        "test_file": "tests/test_homeostatic_factory.py",
        "test_node_ids": [
            "tests/test_homeostatic_factory.py::test_valence_shift_normalization",
            "tests/test_homeostatic_factory.py::test_valence_shift_clamping",
        ],
        "snippet": """
    # --- Homeostatic & Frequency Task Factory Extension: 03 ---
    def evaluate_valence_shift(
        self, base_state: float, deltas: list[float], length: int
    ) -> float:
        denom = length if length > 0 else 1
        shifted = float(base_state) + (sum(float(d) for d in deltas) / float(denom))
        clamped = max(0.0, min(100.0, shifted))
        return round(clamped, 4)
""",
        "test_code": """import click
from click.testing import CliRunner


def test_valence_shift_normalization():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        val = ctx.evaluate_valence_shift(50.0, [15.0], 6)
        click.echo(f"state={val}")

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "state=52.5" in res.output


def test_valence_shift_clamping():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        hi = ctx.evaluate_valence_shift(95.0, [40.0], 1)
        lo = ctx.evaluate_valence_shift(10.0, [-80.0], 1)
        click.echo(f"hi={hi},lo={lo}")

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "hi=100.0,lo=0.0" in res.output
""",
    },
    {
        "task_id": "click-homeostatic-decay-04",
        "title": "Add Passive Homeostatic Restoration Helper on Click Context",
        "feature_summary": (
            "Add `restore_homeostasis(current_state, target=50.0, rate=0.1)` on `click.Context` "
            "returning `round(current_state + (target - current_state) * rate, 4)` so idle or "
            "unperturbed CLI runs drift smoothly back toward equilibrium."
        ),
        "target_file": "src/click/core.py",
        "test_file": "tests/test_homeostatic_factory.py",
        "test_node_ids": [
            "tests/test_homeostatic_factory.py::test_homeostatic_restoration_up_and_down",
            "tests/test_homeostatic_factory.py::test_homeostatic_restoration_at_target",
        ],
        "snippet": """
    # --- Homeostatic & Frequency Task Factory Extension: 04 ---
    def restore_homeostasis(
        self, current_state: float, target: float = 50.0, rate: float = 0.1
    ) -> float:
        next_val = float(current_state) + (float(target) - float(current_state)) * float(rate)
        return round(next_val, 4)
""",
        "test_code": """import click
from click.testing import CliRunner


def test_homeostatic_restoration_up_and_down():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        up = ctx.restore_homeostasis(30.0, target=50.0, rate=0.1)
        down = ctx.restore_homeostasis(70.0, target=50.0, rate=0.1)
        click.echo(f"up={up},down={down}")

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "up=32.0,down=68.0" in res.output


def test_homeostatic_restoration_at_target():
    runner = CliRunner()

    @click.command()
    @click.pass_context
    def cli(ctx):
        same = ctx.restore_homeostasis(50.0, target=50.0, rate=0.1)
        click.echo(f"same={same}")

    res = runner.invoke(cli, [])
    assert res.exit_code == 0
    assert "same=50.0" in res.output
""",
    },
    {
        "task_id": "click-urgency-tier-command-05",
        "title": "Add Urgency Tier & Recommended Mode Resolver on Click Context",
        "feature_summary": (
            "Add `resolve_urgency_mode(state_value)` on `click.Context` mapping a `[0, 100]` "
            "internal frequency/state score to a deterministic `(tier, recommended_mode)` tuple: "
            "`<= 20` -> `('EMERGENCY', 'recover')`, `<= 40` -> `('ELEVATED', 'adjust')`, "
            "`<= 75` -> `('NOMINAL', 'maintain')`, `> 75` -> `('OPTIMAL', 'explore')`."
        ),
        "target_file": "src/click/core.py",
        "test_file": "tests/test_homeostatic_factory.py",
        "test_node_ids": [
            "tests/test_homeostatic_factory.py::test_urgency_mode_all_tiers",
            "tests/test_homeostatic_factory.py::test_urgency_mode_cli_output",
        ],
        "snippet": """
    # --- Homeostatic & Frequency Task Factory Extension: 05 ---
    def resolve_urgency_mode(self, state_value: float) -> tuple[str, str]:
        val = float(state_value)
        if val <= 20.0:
            return ("EMERGENCY", "recover")
        if val <= 40.0:
            return ("ELEVATED", "adjust")
        if val <= 75.0:
            return ("NOMINAL", "maintain")
        return ("OPTIMAL", "explore")
""",
        "test_code": """import click
from click.testing import CliRunner


def test_urgency_mode_all_tiers():
    ctx = click.Context(click.Command("dummy"))
    assert ctx.resolve_urgency_mode(15.0) == ("EMERGENCY", "recover")
    assert ctx.resolve_urgency_mode(35.0) == ("ELEVATED", "adjust")
    assert ctx.resolve_urgency_mode(60.0) == ("NOMINAL", "maintain")
    assert ctx.resolve_urgency_mode(85.0) == ("OPTIMAL", "explore")


def test_urgency_mode_cli_output():
    runner = CliRunner()

    @click.command()
    @click.option("--state", type=float, default=50.0)
    @click.pass_context
    def cli(ctx, state):
        tier, mode = ctx.resolve_urgency_mode(state)
        click.echo(f"{tier}:{mode}")

    res = runner.invoke(cli, ["--state", "12.0"])
    assert res.exit_code == 0
    assert "EMERGENCY:recover" in res.output
""",
    },
]


def get_base_commit(repo_path: Path, explicit_commit: str | None) -> str:
    if explicit_commit and len(explicit_commit.strip()) == 40:
        return explicit_commit.strip()
    out = subprocess.check_output(
        ["git", "-C", str(repo_path), "rev-parse", "HEAD"],
        text=True,
    ).strip()
    return out


def build_harbor_task_package(task: Dict, out_root: Path, base_commit: str, repo_url: str) -> Path:
    task_dir = out_root / task["task_id"]
    (task_dir / "solution").mkdir(parents=True, exist_ok=True)
    (task_dir / "tests").mkdir(parents=True, exist_ok=True)
    (task_dir / "environment").mkdir(parents=True, exist_ok=True)

    instruction_md = f"""# Task: {task["title"]}

## Objective
{task["feature_summary"]}

## Target Repository
- Repository: `pallets/click` (`{repo_url}`)
- Base Commit: `{base_commit}`
- Test Framework: `pytest`

## Requirements
1. Implement the requested feature cleanly in `{task["target_file"]}` starting from the unmodified repository at `{base_commit}`.
2. Ensure all existing `pallets/click` tests continue to pass and all new feature tests in `{task["test_file"]}` pass.
"""
    (task_dir / "instruction.md").write_text(instruction_md, encoding="utf-8")

    # Reference implementation snippet and patch helper
    (task_dir / "solution" / "reference_feature.py").write_text(task["snippet"], encoding="utf-8")
    apply_script = f"""from pathlib import Path

target = Path("/workspace/click/{task["target_file"]}")
content = target.read_text(encoding="utf-8")
snippet = {task["snippet"]!r}
if snippet.strip() not in content:
    target.write_text(content + snippet, encoding="utf-8")
"""
    (task_dir / "solution" / "apply_solution.py").write_text(apply_script, encoding="utf-8")

    # Feature test file and fail_to_pass / pass_to_pass manifests
    (task_dir / "tests" / "test_homeostatic_factory.py").write_text(task["test_code"], encoding="utf-8")
    (task_dir / "tests" / "fail_to_pass.json").write_text(
        json.dumps(task["test_node_ids"], indent=2), encoding="utf-8"
    )
    (task_dir / "tests" / "pass_to_pass.json").write_text(
        json.dumps(["tests/test_context.py", "tests/test_basic.py"], indent=2), encoding="utf-8"
    )

    dockerfile = f"""FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace/click

RUN git clone {repo_url} . && git checkout {base_commit}
RUN pip install --no-cache-dir -e . pytest
"""
    (task_dir / "environment" / "Dockerfile").write_text(dockerfile, encoding="utf-8")

    task_toml = f"""version = "1.0"

[metadata]
task_id = "{task["task_id"]}"
author = "Shubham Jhade"
team = "The Synthesis"
track = "Track 1: Coding Task Factory"
research_origin = "Homeostatic Hierarchical Intelligence & Frequency-Based AI"

[repository]
url = "{repo_url}"
base_commit = "{base_commit}"
test_runner = "pytest"

[verification]
fail_to_pass = "tests/fail_to_pass.json"
pass_to_pass = "tests/pass_to_pass.json"
"""
    (task_dir / "task.toml").write_text(task_toml, encoding="utf-8")
    return task_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 5 Harbor-structured feature tasks for pallets/click")
    parser.add_argument("--repo-path", required=True, help="Path to local clone of pallets/click")
    parser.add_argument("--out-dir", default="harbor_tasks", help="Output folder for generated Harbor tasks")
    parser.add_argument("--base-commit", default=None, help="Optional 40-char base commit hash (defaults to HEAD)")
    parser.add_argument("--repo-url", default="https://github.com/pallets/click.git", help="Starter repository URL")
    args = parser.parse_args()

    repo_path = Path(args.repo_path)
    out_root = Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    commit_hash = get_base_commit(repo_path, args.base_commit)
    created = []
    for task in FEATURE_TASKS:
        pkg_path = build_harbor_task_package(task, out_root, commit_hash, args.repo_url)
        created.append(str(pkg_path))

    manifest = {
        "author": "Shubham Jhade",
        "team": "The Synthesis",
        "repository": args.repo_url,
        "base_commit": commit_hash,
        "task_count": len(created),
        "generated_packages": created,
    }
    (out_root / "factory_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
