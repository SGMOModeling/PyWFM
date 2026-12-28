.. PyWFM documentation master file

#####################
PyWFM Documentation
#####################

**Current Version**: |release|

pywfm is a Python interface to the IWFM C API. It runs IWFM simulations from
Python, queries a completed model's inputs and results, and processes budgets
and zone budgets, all with standard Python objects: strings, ints, floats,
lists, NumPy arrays and pandas DataFrames.

.. note::
   pywfm 1.0 works with both generations of the IWFM library: the stock DWR
   releases (2024.2.1594 and later) and the handle-based 2026.0.1848 fork.
   See :doc:`IWFM Libraries <libraries>` to choose one, and
   :doc:`Migrating to 1.0 <migrating>` if you are coming from pywfm 0.2.x or 0.3.x.

   pywfm 1.0 does not support the 2015-series libraries (2015.0.1273,
   2015.0.1403, 2015.1.1443). Use pywfm 0.2.x for those (see
   :doc:`installation/anaconda`).

.. warning::
   Read a model with the IWFM version that simulated it. A model simulated
   with a different version may give wrong results without an error. Either
   rerun the model with the version pywfm uses, or install the IWFM library
   that matches the model (see :doc:`IWFM Libraries <libraries>`).

--------
Overview
--------

pywfm has four classes:

   * :doc:`IWFMModel <reference/model>`: a model's preprocessor and simulation
     data, either in inquiry mode (a model that has already been simulated) or
     in simulation mode (step a model through time from Python)
   * :doc:`IWFMBudget <reference/budget>`: budget output files (HDF5)
   * :doc:`IWFMZBudget <reference/zbudget>`: zone budget output files (HDF5)
   * :doc:`IWFMMiscellaneous <reference/misc>`: the base class of the other
     three, with IWFM's internal type IDs, date utilities and logging

The ``pywfm.supply`` module records the supplies of a supply adjustment run
and writes input files that specify them as fixed data (handle-based library
only).

------
Design
------

The pywfm library wraps each of the IWFM API procedures so that the user does
not have to deal with the IWFM API syntax directly. Instead, users familiar
with python can work with standard python objects such as strings, ints,
floats, lists, and numpy arrays.

Many parts of the IWFM API are handled internally allowing the user to
provide only a few pieces of required information to obtain results.

pywfm loads the IWFM library the first time a model, budget or zone budget
object is created, not at import. It runs every library call on a worker
thread with a large stack, because IWFM models need far more stack than a
Python thread has.

.. note::
   The IWFM API is contained within a shared library (a DLL on Windows) and
   may be referred to as the IWFM DLL or the IWFM library.

.. toctree::
   :maxdepth: 1
   :hidden:

   Installation <installation/index>
   IWFM Libraries <libraries>
   Tutorial <tutorial/index>
   API Reference <reference/index>
   Migrating to 1.0 <migrating>

.. container:: button

    :doc:`Installation <installation/index>` :doc:`IWFM Libraries <libraries>` :doc:`Tutorial <tutorial/index>`
    :doc:`API Reference <reference/index>` `IWFM <https://water.ca.gov/Library/Modeling-and-Analysis/Modeling-Platforms/Integrated-Water-Flow-Model>`_


------------
Useful Links
------------
 `Download IWFM <https://data.cnra.ca.gov/dataset/iwfm-integrated-water-flow-model>`_ | `Source Repository (Github) <https://github.com/SGMOModeling/PyWFM>`_ | `SGMA Data and Tools <https://water.ca.gov/programs/groundwater-management/data-and-tools>`_
