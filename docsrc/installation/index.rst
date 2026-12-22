############
Installation
############

pywfm 1.0 needs Python 3.10 or later on 64-bit Windows or Linux, and an IWFM
library (see :doc:`../libraries`).

There are two ways to install it:

* **conda** (recommended) installs pywfm and the IWFM library as separate
  packages from the ``cadwr-sgmo`` channel, so you can choose the library
  version.
* **pip** installs a wheel that includes the handle-based 2026.0.1848 library
  and the Intel runtimes it needs.

.. note::
   pywfm 1.0 is a release candidate (|release|). conda installs it only from
   the ``rc`` label of the ``cadwr-sgmo`` channel, and pip only with
   ``--pre``. Without those, both install pywfm 0.2.x.

.. container:: button

    :doc:`Installation with conda <anaconda>` :doc:`Installation with pip <python>`

.. toctree::
   :maxdepth: 1
   :hidden:

   anaconda
   python
