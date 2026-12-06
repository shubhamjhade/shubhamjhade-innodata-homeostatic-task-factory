import click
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
