import click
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
