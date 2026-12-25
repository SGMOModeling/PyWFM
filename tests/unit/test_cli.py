"""Smoke tests for the pywfm CLI.

These run the CLI commands with --help to confirm they're reachable and
their option metadata parses cleanly. Doesn't exercise DLL-version-fetch
behavior, which needs a loaded DLL.
"""
import pytest
from click.testing import CliRunner

from pywfm.cli import cli


@pytest.fixture
def runner():
    return CliRunner()


@pytest.mark.unit
def test_cli_help(runner):
    """`pywfm --help` lists get-api-version and not the removed setup-pywfm."""
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "get-api-version" in result.output
    assert "setup-pywfm" not in result.output


@pytest.mark.unit
@pytest.mark.parametrize("args", [[], ["--version", "1848"], ["--path", "C:/x/IWFM_C_x64.dll"]])
def test_setup_pywfm_removed(runner, args):
    """setup-pywfm (removed in 1.0) fails with a message naming the alternatives,
    whatever options old instructions pass it."""
    result = runner.invoke(cli, ["setup-pywfm", *args])
    assert result.exit_code == 1
    assert "removed in pywfm 1.0" in result.output
    assert "PYWFM_DLL" in result.output
    assert "iwfmdll" in result.output


@pytest.mark.unit
def test_get_api_version_help(runner):
    """`pywfm get-api-version --help` is reachable."""
    result = runner.invoke(cli, ["get-api-version", "--help"])
    assert result.exit_code == 0
