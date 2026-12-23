########################
Installation using conda
########################

1. Install conda
================

   We recommend `Miniforge <https://conda-forge.org/download/>`_. Anaconda
   and Miniconda work too.

   Open the Miniforge Prompt (or the Anaconda Prompt) from the start menu.
   On Linux, open a terminal.

2. Create an environment with pywfm
===================================

   .. code:: bash

      conda create -n pywfm -c cadwr-sgmo/label/rc -c cadwr-sgmo -c conda-forge iwfm-pywfm=1.0.0rc2

   The three channels are all needed:

   * ``cadwr-sgmo/label/rc`` has the pywfm 1.0 release candidates;
   * ``cadwr-sgmo`` has the IWFM library (the ``iwfmdll`` package);
   * ``conda-forge`` has Python and pywfm's other dependencies.

   .. note::
      pywfm 1.0 works with Python 3.10 and later. conda installs the newest
      Python unless you add a version, for example ``python=3.12``.

3. Activate the environment
===========================

   .. code:: bash

      conda activate pywfm

4. Check the installation
=========================

   .. code:: bash

      pywfm get-api-version

   This prints the IWFM version, the path of the library pywfm found, and its
   API generation (``handle`` or ``switch``; see :doc:`../libraries`).

Choosing the IWFM library
=========================

   By default conda installs the newest ``iwfmdll`` package, 2026.0.1848,
   which is the handle-based fork library. To use a stock DWR library instead,
   add its version to the command in step 2:

   .. code:: bash

      conda create -n pywfm -c cadwr-sgmo/label/rc -c cadwr-sgmo -c conda-forge iwfm-pywfm=1.0.0rc2 iwfmdll=2025.0.1747

   These versions of the IWFM library are available on the ``cadwr-sgmo``
   channel:

   +------------------+---------------------------------+----------------+------------------+
   | iwfmdll version  | Library                         | API generation | pywfm versions   |
   +==================+=================================+================+==================+
   | 2026.0.1848      | handle-based fork               | handle         | 1.0              |
   +------------------+---------------------------------+----------------+------------------+
   | 2025.0.1747      | stock DWR                       | switch         | 0.2.7, 1.0       |
   +------------------+---------------------------------+----------------+------------------+
   | 2024.2.1594      | stock DWR                       | switch         | 0.2.7, 1.0       |
   +------------------+---------------------------------+----------------+------------------+
   | 2015.1.1443      | stock DWR                       |                | 0.2.7            |
   +------------------+---------------------------------+----------------+------------------+
   | 2015.0.1403      | stock DWR                       |                | 0.2.7            |
   +------------------+---------------------------------+----------------+------------------+
   | 2015.0.1273      | stock DWR                       |                | 0.2.7            |
   +------------------+---------------------------------+----------------+------------------+

   .. important::
      The ``iwfmdll`` 2026.0.1848 package is the handle-based fork build, not
      the stock DWR 2026.0.1848 release. To use the stock 2026.0.1848 library,
      see :doc:`../libraries`.

Installing pywfm 0.2.x
======================

   pywfm 1.0 does not support the 2015-series libraries. To use one of them,
   install pywfm 0.2.7 with the library version you need:

   .. code:: bash

      conda create -n pywfm02 -c cadwr-sgmo -c conda-forge iwfm-pywfm=0.2.7 iwfmdll=2015.0.1273

   .. note::
      Use pywfm 0.2.7 or later. pywfm 0.2.6 and earlier look for the IWFM DLL in
      a folder relative to their own location, and conda-forge's Python 3.15 and
      later install packages one folder deeper, so ``import pywfm`` fails with
      ``FileNotFoundError: No IWFM API DLL was found.`` If you must use 0.2.6,
      add ``python=3.13`` to the command.
