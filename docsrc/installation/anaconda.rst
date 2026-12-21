###########################
Installation using Anaconda
###########################

1. Make sure anaconda is installed
==================================
   
   In the start menu, type anaconda prompt. If it appears, then anaconda is installed.

   .. note::
      To install anaconda:

      go to https://www.anaconda.com/products/individual

2. Open anaconda prompt and create a new virtual environment
============================================================

   .. code:: bash
      
      conda create -n <env_name> python=3.13
   
   .. note::
      pywfm has been tested using python 3.7.9, 3.7.11, 3.10.2, 3.11.7, 3.12.2, 3.13.11

   .. warning::
      Pin a Python version of 3.13 or earlier. Without a pin, conda installs the
      newest Python (3.15 or later), which puts installed packages one folder
      deeper. pywfm 0.2.6 then can't find the IWFM DLL, and ``import pywfm``
      fails with ``FileNotFoundError: No IWFM API DLL was found.``

3. Activate the conda environment you created
=============================================

   .. code:: bash
      
      conda activate <env_name>

4. Install pywfm
================

   .. code:: bash
      
      conda install -c cadwr-sgmo iwfm-pywfm

   .. note::
      pywfm and the IWFM DLL are published on the ``cadwr-sgmo`` channel, not
      on conda-forge, so the ``-c cadwr-sgmo`` option is required. This matters
      most with Miniforge, which only searches conda-forge by default.

   .. note::
      This will install the latest version of the iwfm dll (IWFM 2025.0.1747)
      
   If you want to install pywfm with version 2015.0.1273 of the dll, use:

   .. code:: bash
      
      conda install -c cadwr-sgmo iwfm-pywfm iwfmdll=2015.0.1273

   Any IWFM API version in the table below can be used in place of 2015.0.1273,
   for example ``iwfmdll=2024.2.1594``.

   Currently, the following versions of the IWFM DLL are available via conda:
   
   
   +----------------------+------------------+
   | IWFM API Version     | pywfm Version    |
   +======================+==================+
   | 2015.0.1273          | 0.2.6            |
   +----------------------+------------------+
   | 2015.0.1403          | 0.2.6            |
   +----------------------+------------------+
   | 2015.1.1443          | 0.2.6            |
   +----------------------+------------------+
   | 2024.2.1594          | 0.2.6            |
   +----------------------+------------------+
   | 2025.0.1747          | 0.2.6            |
   +----------------------+------------------+
   
   