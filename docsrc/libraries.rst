##############
IWFM Libraries
##############

pywfm calls the IWFM C API, a shared library: ``IWFM_C_x64.dll`` on Windows
and ``libiwfm_c.so`` on Linux. This page explains which libraries pywfm 1.0
works with, how it finds one, and how to choose a specific one.

Supported libraries
===================

pywfm 1.0 works with two generations of the IWFM library, and tells them apart
when it loads one:

* **Stock DWR libraries**, 2024.2.1594 and later, as released on the
  `CNRA Open Data Platform <https://data.cnra.ca.gov/dataset/iwfm-integrated-water-flow-model>`_.
  The library holds one active model; pywfm selects the right model before
  every call. API generation ``"switch"``.
* **The handle-based fork**, 2026.0.1848.rev
  (`source <https://github.com/hatch-tyler/integrated-water-flow-model>`_).
  Every model has its own handle. API generation ``"handle"``.

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * -
     - Stock DWR library (2024.2.1594+)
     - Handle-based fork (2026.0.1848.rev)
   * - API generation (``pywfm.abi()``)
     - ``"switch"``
     - ``"handle"``
   * - Where to get it
     - conda: ``iwfmdll=2024.2.1594`` or ``iwfmdll=2025.0.1747``; any release
       from the CNRA Open Data Platform
     - conda: ``iwfmdll=2026.0.1848`` (the default); included in the pip wheels
   * - Several ``IWFMModel`` objects at once
     - yes: pywfm selects the active model before each call and serializes
       calls
     - yes, fully independent
   * - Killing one model while others are open
     - breaks the others (a library limitation)
     - safe
   * - DSS input files
     - DSS-6
     - DSS-7
   * - Results compared with the official release
     - official
     - within the solver tolerance (its matrix solver keeps the ILUT
       preconditioner across iterations), and different where upstream bugs
       are fixed (subsidence v5.0)
   * - Required pumping and diversion data values (``pywfm.supply``)
     - no
     - yes
   * - ``get_budget_annual_cumulative_gw_storage_change``
     - invalid values (raises)
     - yes

pywfm 1.0 refuses to load the 2015-series libraries (2015.0.1273,
2015.0.1403, 2015.1.1443). Use pywfm 0.2.x for those (see
:doc:`installation/anaconda`).

.. important::
   A model's DSS input files must match the library: the fork reads only DSS-7
   files and stock libraries read only DSS-6. Convert them with HEC-DSSVue if
   needed.

How pywfm finds the library
===========================

pywfm loads the library the first time an ``IWFMModel``, ``IWFMBudget`` or
``IWFMZBudget`` is created, not at import. It uses the first of these that
exists:

1. the library passed to ``pywfm.load_dll(path)`` before that;
2. the ``PYWFM_DLL`` environment variable: the library file, or a folder that
   contains it;
3. the library included in the pip wheel;
4. the active environment's library folder: ``Library\bin`` on Windows,
   ``lib`` on Linux. The conda ``iwfmdll`` package installs the library
   there.

If none exists, the error lists every place pywfm looked.

A process can use only one IWFM library. Loading a second, different one
raises ``IWFMError``: Fortran module state lives in the library, which
cannot be unloaded safely.

To see which library pywfm uses, run:

.. code-block:: bash

   pywfm get-api-version

or, in Python:

.. code-block:: py

   import pywfm
   pywfm.dll_path()       # the library file in use
   pywfm.abi()            # "handle" (fork) or "switch" (stock)
   pywfm.core_version()   # e.g. (2026, 0, 1848)

Using a specific library
========================

To use a library you downloaded or built, such as the stock DWR 2026.0.1848
release, point pywfm at it with ``PYWFM_DLL`` before starting Python. On
Windows:

.. code-block:: bash

   set PYWFM_DLL=C:\path\to\IWFM_C_x64.dll

In PowerShell:

.. code-block:: powershell

   $env:PYWFM_DLL = "C:\path\to\IWFM_C_x64.dll"

On Linux:

.. code-block:: bash

   export PYWFM_DLL=/path/to/libiwfm_c.so

Or call ``load_dll`` before creating a model:

.. code-block:: py

   import pywfm
   pywfm.load_dll(r"C:\path\to\IWFM_C_x64.dll")

``pywfm setup-pywfm`` copies a library into the active environment's library
folder: a stock release downloaded from the CNRA Open Data Platform
(``--version 1594``, ``1747`` or ``1848``, the default), or a local file
(``--path``).

.. note::
   With a pip install, the library included in the wheel comes before the
   environment's library folder, so a library copied with ``setup-pywfm`` is
   not used. In a conda environment, ``setup-pywfm`` replaces the file that
   the ``iwfmdll`` package installed. In both cases ``PYWFM_DLL`` or
   ``load_dll`` is the clearer choice.

Several models at once
======================

Several ``IWFMModel`` objects can be open at the same time with either
library. With a stock library, pywfm selects each object's model before
every library call, under a lock. Killing one model with a stock library
leaves the others unusable; kill them together at the end, or use the fork
library.

The IWFM library keeps a single log file per process. The first model opens
it and later models share it. Asking for a different log file while one is
open gives a warning; call ``close_log_file()`` first to switch.

``IWFMBudget`` and ``IWFMZBudget`` have no handle: the library keeps one open
budget file and one open zone budget file at a time.

Performance
===========

The IWFM library uses the calling thread's stack, and models need far more
than a Python thread has (the IWFM executables reserve 256 MB). pywfm runs
every library call on a worker thread with a 255 MB stack, one worker per
calling thread.

The library runs parts of a simulation on up to 16 OpenMP threads. That helps
large models but slows small ones. With the fork library (2026.0.1848.rev,
fork commit a36acdf or later), set ``OMP_NUM_THREADS`` in the environment
before pywfm loads the library to choose the number of threads; stock
libraries always choose their own.
