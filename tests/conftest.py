"""Shared fixtures and pytest configuration for the pywfm test suite.

The fixtures here are the foundation for every integration and regression
test. Key design points:

- ``sample_dir`` picks v2025/ (2024/2025 DLLs) or v2026/ (2026.0.1848 and
  later) at session start based on the loaded DLL's IWFM major version.
  Each release's SampleModel is vendored under ``tests/data/sample_model/``
  because newer kernels reject older SampleModel inputs.
- The DLL under test is chosen with ``PYWFM_DLL`` (see pywfm._dll); run the
  suite once per DLL to cover stock and handle-based builds.
- ``_ensure_results`` runs the simulation once per session if the Results/
  directory is empty, since IWFMBudget/IWFMZBudget tests need .hdf outputs
  that aren't vendored.
- ``_SilentLog`` is a subclass of IWFMModel that no-ops set_log_file. The
  IWFM DefaultLogger is a process-wide singleton, so any second-or-later
  instance in the same process must avoid calling set_log_file. This is
  the pattern that test_multi_instance.py uses on the 0.3.x line.
"""
import os
from pathlib import Path

import pytest

import pywfm
from pywfm.misc import IWFMMiscellaneous

REPO = Path(__file__).resolve().parent.parent
SAMPLE_DIR = REPO / "tests" / "data" / "sample_model"


def pytest_addoption(parser):
    parser.addoption(
        "--runslow", action="store_true",
        help="run slow tests (e.g. C2VSimCG)",
    )
    parser.addoption(
        "--runsim", action="store_true",
        help="run simulation-mode tests — they can't coexist with inquiry-"
             "mode tests in the same pytest session (kernel singleton state), "
             "so they're skipped by default. Use a dedicated pytest invocation: "
             "`pytest --runsim tests/integration/model/test_simulation.py`",
    )
    parser.addoption(
        "--update-baselines", action="store_true",
        help="capture regression values into the baseline JSON instead of "
             "comparing — used to refresh tests/regression/data/*.json",
    )


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--runslow"):
        skip = pytest.mark.skip(reason="needs --runslow")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip)
    if not config.getoption("--runsim"):
        skip = pytest.mark.skip(reason="needs --runsim")
        for item in items:
            if "simulation" in item.keywords:
                item.add_marker(skip)


class _SilentLog(pywfm.IWFMModel):
    """IWFMModel subclass that no-ops set_log_file.

    IWFM's DefaultLogger is a process-wide singleton — only one
    set_log_file call is allowed per process. Use this for any
    second-or-later instance you create in a test.
    """

    def set_log_file(self, file_name):
        pass


@pytest.fixture(scope="session")
def iwfm_library():
    """The loaded IWFM library; skips the test when none is installed.

    Unit tests run in CI without an IWFM library (tests/unit on Linux, where
    no stock library exists); the tests that need one skip there and run in
    the jobs that install a library.
    """
    try:
        return pywfm.get_dll()
    except FileNotFoundError as e:
        pytest.skip(f"no IWFM library installed: {str(e).splitlines()[0]}")


@pytest.fixture(scope="session")
def dll_version(iwfm_library):
    """Returns the loaded DLL's IWFM core version string."""
    misc = IWFMMiscellaneous()
    v = misc.get_version()
    return v.get("IWFM Core") or v["IWFM"]


def requires_api(*procedures):
    """Skip the test if the loaded DLL doesn't export every named procedure.

    The IWFM Fortran procedure surface evolves between minor releases and
    branches don't track each other strictly. Tests that call a method
    whose underlying procedure isn't exported get an ``AttributeError``
    from the pywfm wrapper, which pytest reports as a failure rather than
    a skip — this helper turns those into clean skips.

    Apply as a decorator on a test or class, or pass via
    ``pytest.param(..., marks=...)`` inside a ``parametrize`` to skip a
    single parametrization. For spec-dataclass-driven parametrize blocks
    (test_method_smoke.py's ``MethodSpec``, the regression baselines'
    ``RegressionSpec`` / ``C2VRegressionSpec``), declare the needed
    procedures on the spec and check them inside the test instead.

    On 0.3.x this is most useful for tests that exercise procedures added
    between the 393e02e+ kernel rewrite and whatever DLL build the user
    has installed — once upstream ships a stable build, the surface is
    fixed and skips become rare, but until then this keeps the suite
    useful against in-flight kernel snapshots.
    """
    missing = [p for p in procedures if not hasattr(pywfm.IWFM_API, p)]
    return pytest.mark.skipif(
        bool(missing),
        reason=f"loaded DLL doesn't export {missing}",
    )


def _sample_variant():
    """Vendored SampleModel matching the loaded DLL's IWFM release.

    The 2026.0.1848 kernel rejects the 2025.0.1747 SampleModel's annual
    Year-4000 time-series setup, and each release's SampleModel is the one
    its DLL is tested against, so pick by the DLL's major version.
    """
    major = int(_core_version().split(".")[0])
    return "v2026" if major >= 2026 else "v2025"


def _core_version():
    v = IWFMMiscellaneous().get_version()
    return v.get("IWFM Core") or v["IWFM"]


def _dss_format():
    """HEC-DSS format the loaded DLL reads: 7 or 6.

    The handle-based fork builds link HEC-DSS 7 and read only DSS-7 files;
    the stock DWR DLLs read only DSS-6. Override with PYWFM_DSS=6|7.
    """
    if os.environ.get("PYWFM_DSS"):
        return int(os.environ["PYWFM_DSS"])
    return 7 if pywfm.abi() == "handle" else 6


def _working_copy(variant, dss):
    """Working copy of a vendored SampleModel with the matching DSS file.

    Kept (git-ignored) under tests/data/sample_model/.work/ so the Results
    simulated by _ensure_results are reused by later sessions with the same
    DLL generation. Rebuilt when the vendored inputs are newer.
    """
    import shutil

    src = SAMPLE_DIR / variant
    work = SAMPLE_DIR / ".work" / f"{variant}-dss{dss}"
    newest = max(p.stat().st_mtime for p in src.rglob("*") if p.is_file())
    stamp = work / ".built"
    if not stamp.exists() or stamp.stat().st_mtime < newest:
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(src, work, ignore=shutil.ignore_patterns("Results"))
        sim = work / "Simulation"
        if dss == 6:
            shutil.copy2(sim / "TSDATA_IN_dss6.DSS", sim / "TSDATA_IN.DSS")
        stamp.touch()
    return work


@pytest.fixture(scope="session")
def sample_dir():
    """SampleModel for the loaded DLL (see _sample_variant and _dss_format).

    Set PYWFM_SAMPLE_DIR to use another SampleModel as-is instead.
    """
    if os.environ.get("PYWFM_SAMPLE_DIR"):
        chosen = Path(os.environ["PYWFM_SAMPLE_DIR"])
    else:
        variant = _sample_variant()
        if not (SAMPLE_DIR / variant / "Preprocessor" / "PreProcessor_MAIN.IN").exists():
            pytest.skip(f"SampleModel not vendored at {SAMPLE_DIR / variant}")
        chosen = _working_copy(variant, _dss_format())
    if not (chosen / "Preprocessor" / "PreProcessor_MAIN.IN").exists():
        pytest.skip(f"SampleModel not found at {chosen}")
    return chosen


@pytest.fixture(scope="session")
def sample_pp_sim(sample_dir):
    return (
        sample_dir / "Preprocessor" / "PreProcessor_MAIN.IN",
        sample_dir / "Simulation" / "Simulation_MAIN.IN",
    )


@pytest.fixture(scope="session")
def _ensure_results(sample_dir, sample_pp_sim):
    """Runs the SampleModel simulation once per session if Results/ is empty.

    IWFMBudget/IWFMZBudget need GW.hdf and GW_ZBud.hdf in Results/, which
    are produced by simulate_all() but not vendored (.gitignore excludes
    Results/). Running once per session amortizes the cost.
    """
    pp, sim = sample_pp_sim
    results_dir = sample_dir / "Results"
    # Results are reused only if the loaded library produced them: the
    # regression tests compare simulated values, so Results from another
    # build of the same release would hide a difference in this one.
    lib = Path(pywfm.dll_path())
    st = lib.stat()
    produced_by = f"{lib.resolve()}|{st.st_size}|{st.st_mtime_ns}"
    stamp = results_dir / ".pywfm_library"
    if (results_dir / "GW.hdf").exists() and stamp.exists() \
            and stamp.read_text(encoding="utf-8") == produced_by:
        return
    # Start from an empty Results/: the inquiry model converts the text
    # hydrographs to GWHyd.hdf etc. on first use and keeps existing ones, so
    # files left from another library would survive a new simulation.
    import shutil
    shutil.rmtree(results_dir, ignore_errors=True)
    results_dir.mkdir()
    cwd = os.getcwd()
    os.chdir(sample_dir / "Simulation")
    try:
        m = pywfm.IWFMModel(str(pp), str(sim), is_for_inquiry=0)
        m.simulate_all()
        m.kill()
    finally:
        os.chdir(cwd)
    stamp.write_text(produced_by, encoding="utf-8")


@pytest.fixture(scope="session")
def sample_inquiry(sample_dir, sample_pp_sim, _ensure_results):
    """Long-lived read-only IWFMModel — most integration tests share this."""
    pp, sim = sample_pp_sim
    cwd = os.getcwd()
    os.chdir(sample_dir / "Simulation")
    try:
        m = pywfm.IWFMModel(str(pp), str(sim), is_for_inquiry=1)
        yield m
        m.kill()
    finally:
        os.chdir(cwd)


def _copy_model_inputs(sample_dir, dst):
    """Copies the SampleModel's Preprocessor and Simulation inputs to dst.

    Copies from the vendored inputs, not the working copy: an inquiry model
    opened earlier in the session holds a byte-range lock on the working
    copy's TSDATA_IN.DSS, which makes copying that file fail on Windows.
    """
    import shutil

    src = SAMPLE_DIR / _sample_variant()
    if os.environ.get("PYWFM_SAMPLE_DIR") or not src.exists():
        src = sample_dir
    for sub in ("Preprocessor", "Simulation"):
        shutil.copytree(src / sub, dst / sub)
    if src != sample_dir and _dss_format() == 6:
        shutil.copy2(dst / "Simulation" / "TSDATA_IN_dss6.DSS",
                     dst / "Simulation" / "TSDATA_IN.DSS")


@pytest.fixture(scope="session")
def sample_copy(sample_dir, _ensure_results, tmp_path_factory):
    """Private copy of the SampleModel, with Results, for tests that load it
    again while the session-scoped ``sample_inquiry`` may be open.

    A model loaded from its input files keeps some of them open (ET.dat, for
    example), and the library refuses to open a file that is already open in
    the process, so a second full load of the same directory fails. A copy
    in another directory has different file names.
    """
    import shutil

    d = tmp_path_factory.mktemp("copy")
    _copy_model_inputs(sample_dir, d)
    shutil.copytree(sample_dir / "Results", d / "Results")
    (d / "Simulation" / "IW_ModelData_ForInquiry.bin").unlink(missing_ok=True)
    return d


@pytest.fixture(scope="session")
def sample_simulation(sample_dir, tmp_path_factory):
    """Session-scoped sim-mode IWFMModel — shared across all sim tests.

    Function-scoped sim fixtures don't work on the IWFM kernel: after
    the first IWFMModel(is_for_inquiry=0).kill(), a second instantiation
    in the same process crashes the Fortran runtime (CLOSE error on a
    leaked unit). The kernel's simulation-mode bookkeeping is a process
    singleton that doesn't fully reset on kill. So phase 5 tests share
    one model and run sequentially against it; tests that mutate state
    (advance_state, simulate_*) accumulate effects on the shared model.

    Isolated to a tmp_path so simulation output doesn't truncate the
    vendored Results/ that inquiry-mode tests read.

    Copies the vendored Preprocessor + Simulation inputs to tmp_path so
    the simulation writes its Results there. This keeps the vendored
    Results/ (populated by _ensure_results for inquiry-mode tests)
    safe from truncation — IWFMModel(is_for_inquiry=0) opens Results in
    write mode on instantiation, so a sim test running against the
    vendored location would corrupt subsequent inquiry-mode tests.

    Uses _SilentLog so the DefaultLogger singleton isn't tripped after
    sample_inquiry has configured logging, and delete_inquiry_data_file
    =False for the same kernel-state-bookkeeping reason.
    """
    import shutil

    sim_dir = tmp_path_factory.mktemp("sim")
    _copy_model_inputs(sample_dir, sim_dir)
    # Kernel needs Results/ to exist on instantiation (writes output files
    # into it during simulate_*; wants to truncate-or-create them up front).
    (sim_dir / "Results").mkdir(exist_ok=True)
    pp = sim_dir / "Preprocessor" / "PreProcessor_MAIN.IN"
    sim = sim_dir / "Simulation" / "Simulation_MAIN.IN"
    cwd = os.getcwd()
    os.chdir(sim_dir / "Simulation")
    try:
        m = _SilentLog(
            str(pp), str(sim),
            is_for_inquiry=0,
            delete_inquiry_data_file=False,
        )
        yield m
        m.kill()
    finally:
        os.chdir(cwd)


@pytest.fixture(scope="session")
def sample_gw_budget(sample_dir, _ensure_results):
    """IWFMBudget against SampleModel/Results/GW.hdf.

    IW_Budget_OpenFile is process-stateful (one open file per process),
    so this is session-scoped and IWFMBudget tests must run sequentially
    within a worker.
    """
    b = pywfm.IWFMBudget(str(sample_dir / "Results" / "GW.hdf"))
    yield b
    b.close_budget_file()


@pytest.fixture(scope="session")
def sample_gw_zbudget(sample_dir, _ensure_results):
    """IWFMZBudget against SampleModel/Results/GW_ZBud.hdf with zones loaded.

    Most ZBudget queries are zone-keyed (``get_n_zones``, ``get_zone_list``,
    ``get_values_for_a_zone``), so the fixture eagerly loads the vendored
    zone definition file (``ZBudget/ZoneDef_SRs.dat``) via
    ``generate_zone_list_from_file``. Tests that don't need zones still
    work — having zones loaded is harmless to them.
    """
    z = pywfm.IWFMZBudget(str(sample_dir / "Results" / "GW_ZBud.hdf"))
    zone_def = sample_dir / "ZBudget" / "ZoneDef_SRs.dat"
    if zone_def.exists():
        z.generate_zone_list_from_file(str(zone_def))
    yield z
    z.close_zbudget_file()


@pytest.fixture(scope="session")
def c2vsimcg_path():
    """Resolves to the C2VSimCG model directory.

    Set PYWFM_C2VSIMCG to override the default OneDrive path. Tests using
    this fixture should also be marked @pytest.mark.slow so they're
    skipped unless --runslow is passed.

    Also skips if Results/ is missing or empty — C2VSimCG inquiry-mode
    instantiation reads .hdf and .out files from Results/, which only
    exist after a prior sim run. Users must run simulate_all once
    locally before these tests will pass; the suite doesn't run
    simulate_all itself because C2VSimCG simulations take hours.
    """
    env = os.environ.get(
        "PYWFM_C2VSIMCG",
        r"C:\Users\hatch\OneDrive\Desktop\c2vsimcg\C2VSimCG_v2025_WY1974-2015",
    )
    p = Path(env)
    if not (p / "Preprocessor").exists():
        pytest.skip(f"C2VSimCG not found at {p}; set PYWFM_C2VSIMCG")
    results = p / "Results"
    if not results.exists() or not any(results.glob("*.hdf")):
        pytest.skip(
            f"C2VSimCG Results/ at {results} is empty or missing — "
            "run simulate_all locally first to populate it."
        )
    return p


def _find_main_in(directory, hints):
    """Locate a model component's main entry .in file.

    SampleModel uses ``*MAIN*.IN``; C2VSimCG/FG use names like
    ``C2VSimCG.in`` or ``C2VSimCG_Preprocessor.in``. Try the SampleModel
    convention first, then fall back to substring hints in *.in.
    """
    for pattern in ("*MAIN*.IN", "*MAIN*.in"):
        for p in directory.glob(pattern):
            return p
    candidates = [
        p for p in directory.glob("*.in")
        if any(h.lower() in p.name.lower() for h in hints)
    ]
    if candidates:
        return candidates[0]
    raise FileNotFoundError(f"no main .in file found in {directory}")


@pytest.fixture(scope="session")
def c2vsimcg_inquiry(c2vsimcg_path):
    """Long-lived read-only IWFMModel against C2VSimCG."""
    pp = _find_main_in(c2vsimcg_path / "Preprocessor", ["preproc"])
    sim = _find_main_in(c2vsimcg_path / "Simulation", ["c2vsimcg", "sim"])
    cwd = os.getcwd()
    os.chdir(c2vsimcg_path / "Simulation")
    try:
        m = pywfm.IWFMModel(str(pp), str(sim), is_for_inquiry=1)
        yield m
        m.kill()
    finally:
        os.chdir(cwd)
