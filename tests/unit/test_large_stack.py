"""Library procedures run on a large-stack thread (pywfm._dll.LargeStackLibrary)."""
import threading
import time

import pytest

from pywfm import _dll
from pywfm.utilities import run_with_large_stack


class FakeLibrary:
    """Stands in for ctypes.CDLL: records the thread each procedure ran on."""

    def __init__(self):
        self.threads = []

    def IW_Where(self):
        self.threads.append(threading.current_thread())
        return _dll.on_large_stack()

    def IW_Fail(self):
        raise OSError("exception: stack overflow")


@pytest.fixture
def lib():
    fake = FakeLibrary()
    return fake, _dll.LargeStackLibrary(fake)


@pytest.mark.unit
def test_calls_run_on_a_large_stack_worker(lib):
    fake, wrapped = lib
    assert not _dll.on_large_stack()
    assert wrapped.IW_Where() is True
    assert fake.threads[0] is not threading.current_thread()
    assert fake.threads[0].name.startswith("pywfm-library-")


@pytest.mark.unit
def test_one_worker_per_calling_thread(lib):
    fake, wrapped = lib
    wrapped.IW_Where()
    wrapped.IW_Where()
    other = threading.Thread(target=wrapped.IW_Where)
    other.start()
    other.join()
    assert fake.threads[0] is fake.threads[1]
    assert fake.threads[2] is not fake.threads[0]


def _call_from_new_thread(wrapped):
    """Call IW_Where from a thread that then ends; return its worker's queue."""
    seen = []
    other = threading.Thread(target=lambda: (wrapped.IW_Where(), seen.append(_dll._worker().requests)))
    other.start()
    other.join()
    deadline = time.monotonic() + 5
    while seen[0] not in _dll._idle_workers and time.monotonic() < deadline:
        time.sleep(0.01)
    return seen[0]


@pytest.mark.unit
def test_worker_is_kept_for_the_next_thread(lib):
    """A worker thread never ends (the OpenMP runtime crashes when a thread
    that ran library code ends, see _dll._Worker): when its calling thread
    ends it is reused by the next one."""
    fake, wrapped = lib
    first = _call_from_new_thread(wrapped)
    assert first in _dll._idle_workers
    second = _call_from_new_thread(wrapped)
    assert second is first
    assert fake.threads[0] is fake.threads[1]
    assert fake.threads[0].is_alive()


@pytest.mark.unit
def test_exceptions_reach_the_caller(lib):
    _, wrapped = lib
    with pytest.raises(OSError, match="stack overflow"):
        wrapped.IW_Fail()


@pytest.mark.unit
def test_missing_procedure_is_attribute_error(lib):
    _, wrapped = lib
    assert not hasattr(wrapped, "IW_Model_Switch")


@pytest.mark.unit
def test_run_with_large_stack_calls_directly(lib):
    fake, wrapped = lib
    caller = run_with_large_stack(lambda: (wrapped.IW_Where(), threading.current_thread()))
    assert caller[0] is True
    assert fake.threads[0] is caller[1]
