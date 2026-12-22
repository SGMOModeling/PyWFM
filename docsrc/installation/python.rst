######################
Installation using pip
######################

1. Check your Python version
============================

   pywfm 1.0 needs 64-bit Python 3.10 or later. To check your version, open a
   command prompt and type:

   .. code-block:: bash

      python --version

   .. note::
      If this command does not work, install Python from
      https://www.python.org/ or add it to the Path environment variable.

2. Create a virtual environment (recommended)
=============================================

   .. code-block:: bash

      python -m venv pywfm-env

   Activate it on Windows with:

   .. code-block:: bash

      pywfm-env\Scripts\activate

   or on Linux with:

   .. code-block:: bash

      source pywfm-env/bin/activate

3. Install pywfm
================

   .. code-block:: bash

      pip install --pre iwfm-pywfm

   ``--pre`` is needed while pywfm 1.0 is a release candidate; without it, pip
   installs pywfm 0.2.x.

   The wheels for 64-bit Windows and Linux (x86-64) include the handle-based
   2026.0.1848 IWFM library, and pip installs the Intel Fortran and OpenMP
   runtimes it needs (``intel-fortran-rt``, ``intel-openmp``) with them. On
   other platforms pip installs pywfm without a library; see
   :doc:`../libraries` to provide one.

4. Check the installation
=========================

   .. code-block:: bash

      pywfm get-api-version

   This prints the IWFM version, the path of the library pywfm found, and its
   API generation.

Using a different IWFM library
==============================

   The library included in the wheel comes before the environment's library
   folder in pywfm's search order. To use another library, such as a stock DWR
   release, set the ``PYWFM_DLL`` environment variable or call
   ``pywfm.load_dll()``; see :doc:`../libraries`.
