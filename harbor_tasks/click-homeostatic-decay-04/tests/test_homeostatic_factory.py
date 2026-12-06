import click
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
