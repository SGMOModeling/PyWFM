"""The Linux loader reads DT_NEEDED to preload the Intel runtimes that a pip
install puts in <prefix>/lib (see pywfm._dll._open), and the environment's
library is found from sys.prefix (see pywfm._dll._candidates)."""
import platform
import shutil

import pytest

from pywfm import _dll


@pytest.mark.unit
def test_elf_needed_of_non_elf_is_empty(tmp_path):
    f = tmp_path / "not_elf.so"
    f.write_bytes(b"not an ELF file")
    assert _dll._elf_needed(f) == []
    assert _dll._elf_needed(tmp_path / "missing.so") == []


@pytest.mark.unit
@pytest.mark.skipif(platform.system() != "Linux", reason="ELF only")
def test_elf_needed_lists_libc():
    ls = shutil.which("ls")
    assert "libc.so.6" in _dll._elf_needed(ls)


@pytest.mark.unit
def test_runtime_needed_orders_dependencies_first(tmp_path, monkeypatch):
    # a needs b and c; b needs c: c must come before b, and b before a's load
    deps = {"a": ["b", "c", "libc.so.6"], "b": ["c"], "c": []}
    for name in deps:
        (tmp_path / name).write_bytes(b"")
    monkeypatch.setattr(_dll, "_elf_needed", lambda p: deps.get(getattr(p, "name", p), []))
    order = [p.name for p in _dll._runtime_needed("a", [tmp_path], [], set())]
    assert order == ["c", "b"]


@pytest.mark.unit
def test_runtime_next_to_library_comes_first(tmp_path, monkeypatch):
    # A build copies Intel's libiomp5.so next to the library; the
    # environment's lib/libiomp5.so may be LLVM libomp and must not win.
    lib_dir, env_dir = tmp_path / "Bin", tmp_path / "env"
    lib_dir.mkdir(); env_dir.mkdir()
    for f in [lib_dir / "libiomp5.so", env_dir / "libiomp5.so", env_dir / "libifcoremt.so.5"]:
        f.write_bytes(b"")
    deps = {"libiwfm_c.so": ["libiomp5.so", "libifcoremt.so.5"]}
    monkeypatch.setattr(_dll, "_elf_needed", lambda p: deps.get(getattr(p, "name", p), []))
    found = _dll._runtime_needed(lib_dir / "libiwfm_c.so", [lib_dir, env_dir], [], set())
    assert found == [lib_dir / "libiomp5.so", env_dir / "libifcoremt.so.5"]


# Python builds put site-packages at different depths below the environment
# prefix (Lib/site-packages, or Lib/python/site-packages in conda-forge's 3.15),
# so the environment's library must be found from sys.prefix, not from the
# package's own location. pywfm 0.2.6 used a path relative to __file__ and
# could not find the DLL under Python 3.15.
@pytest.mark.unit
@pytest.mark.parametrize(
    "site_packages",
    [("Lib", "site-packages"), ("Lib", "python", "site-packages"), ("lib", "python3.15", "site-packages")],
)
def test_environment_library_found_from_sys_prefix(tmp_path, monkeypatch, site_packages):
    prefix = tmp_path / "env"
    package = prefix.joinpath(*site_packages, "pywfm")
    package.mkdir(parents=True)
    env_dir = prefix / "Library" / "bin" if platform.system() == "Windows" else prefix / "lib"
    env_dir.mkdir(parents=True, exist_ok=True)
    library = env_dir / _dll.LIBRARY_NAMES[0]
    library.write_bytes(b"")
    monkeypatch.delenv("PYWFM_DLL", raising=False)
    monkeypatch.setattr(_dll.sys, "prefix", str(prefix))
    monkeypatch.setattr(_dll, "__file__", str(package / "_dll.py"))
    assert _dll.find_library() == library
