import os
import ctypes
import platform
import sys

__version__ = "0.2.8"

if platform.uname()[0] == "Windows":
    dll_options = ("IWFM_C_x64.dll", "IWFM2015_C_x64.dll")
    # conda installs the iwfmdll package into <prefix>/Library/bin, and
    # `pywfm setup-pywfm` copies a DLL there for pip installs. Locate it
    # from sys.prefix rather than from this file: the site-packages depth
    # differs between Python builds (Lib/site-packages through 3.14,
    # Lib/python/site-packages in conda-forge's 3.15), so a path relative to
    # __file__ breaks. The __file__-relative path stays as a fallback.
    dll_dirs = (os.path.join(sys.prefix, "Library", "bin"),)
    _fallback = os.path.normpath(os.path.join(__file__, "../../../../Library/bin"))
    if os.path.normcase(_fallback) != os.path.normcase(dll_dirs[0]):
        dll_dirs += (_fallback,)

elif platform.uname()[0] == "Linux":
    dll_options = ("libIWFMLib.so",)
    dll_dirs = (os.path.join(os.path.expanduser("~"), "iwfm-docker/build/iwfm"),)

else:
    dll_options = ()
    dll_dirs = ()


def _find_lib():
    """Return the path of the first IWFM library found, or None."""
    for dll_dir in dll_dirs:
        for dll in dll_options:
            path = os.path.join(dll_dir, dll)
            if os.path.exists(path):
                return path
    return None


# Where the library is, or, when none is installed yet, where
# `pywfm setup-pywfm` puts one. Importing pywfm never fails for a missing
# library: a pip install has none until setup-pywfm runs, and setup-pywfm
# itself imports pywfm.
LIB = _find_lib() or (
    os.path.join(dll_dirs[0], dll_options[0]) if dll_dirs else None
)

_IWFM_API = None


def get_dll():
    """Load the IWFM library on first use and return it.

    Raises
    ------
    FileNotFoundError
        if no IWFM library is installed
    """
    global _IWFM_API, LIB
    if _IWFM_API is None:
        lib = _find_lib()
        if lib is None:
            raise FileNotFoundError(
                "No IWFM API DLL was found. Searched: "
                + ", ".join(dll_dirs)
                + ". With pip, run `pywfm setup-pywfm` to download one; with "
                "conda, install iwfmdll from the cadwr-sgmo channel."
            )
        _IWFM_API = ctypes.CDLL(lib)
        LIB = lib
    return _IWFM_API


def __getattr__(name):
    # pywfm.IWFM_API still works, but loads the library when accessed rather
    # than at import.
    if name == "IWFM_API":
        return get_dll()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


from pywfm.model import IWFMModel
from pywfm.budget import IWFMBudget
from pywfm.zbudget import IWFMZBudget
from pywfm.decorators import program_timer
from pywfm.cli import cli
