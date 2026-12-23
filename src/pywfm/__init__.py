import os
import ctypes
import platform
import sys

__version__ = "0.2.7"

if platform.uname()[0] == "Windows":
    dll_options = ("IWFM_C_x64.dll", "IWFM2015_C_x64.dll")
    # conda installs the iwfmdll package into <prefix>/Library/bin. Locate it
    # from sys.prefix rather than from this file: the site-packages depth
    # differs between Python builds (Lib/site-packages through 3.14,
    # Lib/python/site-packages in conda-forge's 3.15), so a path relative to
    # __file__ breaks. The __file__-relative path stays as a fallback.
    dll_dirs = (
        os.path.join(sys.prefix, "Library", "bin"),
        os.path.normpath(os.path.join(__file__, "../../../../Library/bin")),
    )
    for DLL_PATH in dll_dirs:
        for DLL in dll_options:
            LIB = os.path.join(DLL_PATH, DLL)
            if os.path.exists(LIB):
                break
        else:
            continue
        break
    else:
        raise FileNotFoundError(
            "No IWFM API DLL was found. Searched: " + ", ".join(dll_dirs)
        )

elif platform.uname()[0] == "Linux":
    SO_PATH = os.path.join(os.path.expanduser("~"), "iwfm-docker/build/iwfm")
    SO = "libIWFMLib.so"
    LIB = os.path.join(SO_PATH, SO)

IWFM_API = ctypes.CDLL(LIB)


from pywfm.model import IWFMModel
from pywfm.budget import IWFMBudget
from pywfm.zbudget import IWFMZBudget
from pywfm.decorators import program_timer
from pywfm.cli import cli
