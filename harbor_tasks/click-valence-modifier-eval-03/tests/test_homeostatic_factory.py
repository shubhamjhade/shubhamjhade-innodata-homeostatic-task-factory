import click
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
