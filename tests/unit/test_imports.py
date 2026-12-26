"""Smoke tests that prove the package imports and the DLL loads.

These run with @pytest.mark.unit because they don't need a model fixture,
just the loaded DLL. They're the cheapest possible signal that something
catastrophic happened during import (missing DLL, version mismatch on
0.3.x, etc.).
"""
import re

import pytest

import pywfm


@pytest.mark.unit
def test_pywfm_imports():
    """The top-level package and the three classes import cleanly."""
    assert pywfm.IWFMModel is not None
    assert pywfm.IWFMBudget is not None
    assert pywfm.IWFMZBudget is not None


@pytest.mark.unit
def test_dll_loaded():
    """ctypes successfully loaded the IWFM DLL into IWFM_API."""
    assert pywfm.IWFM_API is not None
    assert pywfm.get_dll() is pywfm.IWFM_API
    assert pywfm.LIB.endswith(".dll") or pywfm.LIB.endswith(".so")


# Runs in a child process where os.path.exists reports no IWFM library, the
# state of a fresh pip install: pywfm must still import and setup-pywfm must
# still run (it imports pywfm), and the missing library is reported only when
# something needs it.
_NO_DLL_SCRIPT = r"""
import os
_exists = os.path.exists
os.path.exists = lambda p: (
    False if str(p).lower().endswith((".dll", ".so")) else _exists(p)
)
import pywfm
from click.testing import CliRunner
result = CliRunner().invoke(pywfm.cli, ["setup-pywfm", "--help"])
assert result.exit_code == 0, result.output
try:
    pywfm.get_dll()
except FileNotFoundError as e:
    assert "setup-pywfm" in str(e), e
else:
    raise AssertionError("get_dll() loaded a library that should be missing")
try:
    pywfm.IWFM_API
except FileNotFoundError:
    pass
else:
    raise AssertionError("pywfm.IWFM_API loaded a library that should be missing")
print("ok")
"""


@pytest.mark.unit
def test_import_without_dll():
    """pywfm imports and setup-pywfm runs when no IWFM library is installed."""
    import subprocess
    import sys

    out = subprocess.run(
        [sys.executable, "-c", _NO_DLL_SCRIPT],
        capture_output=True, text=True,
    )
    assert out.returncode == 0, out.stdout + out.stderr
    assert out.stdout.strip().endswith("ok")


@pytest.mark.unit
def test_version_string():
    """__version__ matches PEP 440 form."""
    assert re.match(r"^\d+\.\d+\.\d+(-?\w+\d*)?$", pywfm.__version__), pywfm.__version__


@pytest.mark.unit
def test_dll_reports_iwfm_version(dll_version):
    """The DLL responds to IW_GetVersion with a parseable version string.

    Stock builds report ``2025.0.1747``; custom kernel builds may append
    a git short-SHA, e.g. ``2025.0.1747-054223d4``. We only insist on
    major.minor.build_<anything> form.
    """
    parts = dll_version.split(".")
    assert len(parts) == 3, f"Expected major.minor.build, got {dll_version!r}"
    major = int(parts[0])
    minor = int(parts[1])
    build = int(re.match(r"\d+", parts[2]).group())
    assert major >= 2015 and build >= 1000
