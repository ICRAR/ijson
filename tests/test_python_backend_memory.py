import io
import tracemalloc

import pytest

import ijson


@pytest.mark.parametrize("value", [b'"%s"' % (b"x" * 10000), b"1" * 4000])
def test_python_backend_does_not_keep_parsed_input(value):
    """The buffer only holds the current chunk and token, not the whole input"""
    doc = b"[" + b",".join([value] * 500) + b"]"
    backend = ijson.get_backend("python")
    tracemalloc.start()
    try:
        items = sum(1 for _ in backend.items(io.BytesIO(doc), "item", buf_size=1024))
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert items == 500
    assert peak < len(doc) / 4
