"""IWFMModel methods that turn the library's indices into IDs, and the calls
they make, on a stand-in for the library (no model needed)."""
import ctypes

import numpy as np
import pytest

from pywfm import IWFMModel
from pywfm._dll import _Worker

pytestmark = pytest.mark.unit


class FakeModel:
    """Answers the calls the bypass and stream methods make."""

    def __init__(self, results):
        self.results = results          # export name -> list of output arrays
        self.calls = []
        self.dll = self                 # hasattr(self.dll, name) is True for any name

    def __getattr__(self, name):        # every IW_* procedure "exists"
        if name.startswith("IW_"):
            return object()
        raise AttributeError(name)

    def _call(self, name, *args):
        self.calls.append(name)
        outs = [a for a in args if isinstance(a, ctypes.Array)]
        for dst, src in zip(outs[-len(self.results[name]):], self.results[name]):
            dst[:] = list(src)

    def get_bypass_ids(self):
        return np.array([1, 2, 3, 4])

    def get_stream_node_ids(self):
        return np.array([101, 102, 103])

    def get_element_ids(self):
        return np.array([201, 202, 203])

    def get_lake_ids(self):
        return np.array([301, 302])

    def get_subregion_ids(self):
        return np.array([401, 402, 403])

    def get_n_stream_nodes(self):
        return 3

    def get_last_message(self):
        return ""


def test_bypass_destinations_use_the_destination_indices():
    """Lake and subregion destinations are found by their index, not by the
    destination type; an export node index of 0 (water from outside the
    model) is ID 0, not the last stream node."""
    m = FakeModel({"IW_Model_GetBypassExportDestinationData": [
        [0, 3, 2, 1],        # export stream node indices
        [3, 4, 2, 0],        # destination types: lake, subregion, element, outside
        [2, 1, 3, 0],        # destination indices
    ]})
    nodes, types, dests = IWFMModel.get_bypass_exports_destinations(m, [1, 2, 3, 4])
    assert nodes.tolist() == [0, 103, 102, 101]
    assert types.tolist() == [3, 4, 2, 0]
    assert dests.tolist() == [302, 401, 203, 0]


def test_bypass_export_node_zero_is_outside_the_model():
    m = FakeModel({"IW_Model_GetBypassExportNodes": [[2, 0]]})
    assert IWFMModel.get_bypass_export_nodes(m, [1, 2]).tolist() == [102, 0]


def test_net_bypass_inflows_call_their_own_procedure():
    m = FakeModel({"IW_Model_GetStrmNetBypassInflows": [[1.0, -2.0, 0.5]]})
    assert IWFMModel.get_net_bypass_inflows(m).tolist() == [1.0, -2.0, 0.5]
    assert m.calls == ["IW_Model_GetStrmNetBypassInflows"]


def test_names_of_a_location_type_without_names_are_refused():
    with pytest.raises(ValueError, match="no names"):
        IWFMModel._get_names(FakeModel({}), 99)


def test_worker_that_failed_to_start_is_freed_quietly(monkeypatch):
    """A worker whose thread could not start ("can't start new thread") has
    no request queue: freeing it must not raise."""
    import pywfm._dll as dll

    def fail(*_):
        raise RuntimeError("can't start new thread")

    monkeypatch.setattr(dll, "_idle_workers", [])
    monkeypatch.setattr(dll, "start_large_stack_thread", fail)
    with pytest.raises(RuntimeError):
        _Worker()
    w = _Worker.__new__(_Worker)        # what the failed __init__ leaves behind
    w.__del__()                         # no AttributeError
    assert dll._idle_workers == []
