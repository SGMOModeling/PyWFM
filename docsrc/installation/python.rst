#########################
Installation using Python
#########################

1. Make sure python 3 [#pythonversion]_ is installed on your computer and pip runs from the command line
========================================================================================================

   To check your python version, open command prompt and type:

   .. code-block:: bash
   
      python --version

   .. image:: ../_static/checkpythonversion.png
      :alt: command prompt window showing command to check python version

   .. note::
      if this command does not work, you will need to either install python or add python to the Path Environment Variable

      To install python:
      
      go to: https://www.python.org/

      or

      go to https://www.anaconda.com/products/individual


2. Install pywfm
================

   .. code-block:: bash

      pip install iwfm-pywfm

   .. note::
      This installs pywfm 0.2.8. pywfm 1.0 is a release candidate; to try it,
      use ``pip install --pre iwfm-pywfm``. Its wheels include an IWFM library,
      so step 3 isn't needed.

3. Install the IWFM DLL
=======================

   pywfm needs the IWFM DLL, which the pip package doesn't include. Download
   it from the CNRA Open Data Platform and copy it into your python
   environment with:

   .. code-block:: bash

      pywfm setup-pywfm --version 1747

   Use the build number of the IWFM release you want, for example ``1273``,
   ``1403``, ``1443`` (the default), ``1594`` or ``1747``. The DLL is copied
   to the Library/bin folder of the active python environment.

   If you already downloaded IWFM from
   https://data.cnra.ca.gov/dataset/iwfm-integrated-water-flow-model, point
   setup-pywfm at the folder holding the DLL (IWFM_C_x64.dll, or
   IWFM2015_C_x64.dll for the 2015 series) instead:

   .. code-block:: bash

      pywfm setup-pywfm --path C:\path\to\folder

   .. note::
      pywfm 0.2.6 and 0.2.7 aren't on PyPI. In those versions ``import pywfm``
      fails before a DLL is installed, which also stops setup-pywfm from
      running. Use pywfm 0.2.8 or later with pip.

   To check that pywfm finds the DLL, run:

   .. code-block:: bash

      pywfm get-api-version

4. Once installed, you should be able to open a python console or jupyter notebook and run the following:
=========================================================================================================

   .. code-block:: py
      
	  import pywfm

.. rubric Footnotes

.. [#pythonversion] The pywfm module has been tested using python 3.7.9, 3.7.11, 3.10.2