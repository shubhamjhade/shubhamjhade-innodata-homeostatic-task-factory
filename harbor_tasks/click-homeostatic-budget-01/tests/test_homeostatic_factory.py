import pytest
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
