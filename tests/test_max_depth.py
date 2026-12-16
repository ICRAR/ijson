"""Tests for the opt-in max_depth nesting budget.

The budget is enforced in ijson.common, so every backend and every input
style (file, iterable reader, coroutine, async) must accept and reject the
same documents. The root container is depth 1.
"""

import pytest

from ijson import common


DEEP = b"[" * 100 + b"1" + b"]" * 100
NORMAL = b'{"a": [1, 2, {"b": "c"}]}'


def test_default_is_unlimited(adaptor):
    events = adaptor.basic_parse(DEEP)
    assert 201 == len(events)
    assert [{"a": [1, 2, {"b": "c"}]}] == adaptor.items(NORMAL, "")


def test_exact_limit_is_allowed(adaptor):
    events = adaptor.basic_parse(b"[[[1]]]", max_depth=3)
    assert 7 == len(events)
    assert [[[1]]] == adaptor.items(b"[[[1]]]", "", max_depth=3)[0]


def test_one_level_past_limit_is_rejected(adaptor):
    with pytest.raises(common.JSONError, match="maximum nesting depth 3 exceeded"):
        adaptor.basic_parse(b"[[[[1]]]]", max_depth=3)


def test_deep_document_is_rejected(adaptor):
    with pytest.raises(common.JSONError, match="maximum nesting depth 10 exceeded"):
        adaptor.basic_parse(DEEP, max_depth=10)


def test_parse_items_kvitems_enforce_the_same_budget(adaptor):
    with pytest.raises(common.JSONError):
        adaptor.parse(DEEP, max_depth=10)
    with pytest.raises(common.JSONError):
        adaptor.items(DEEP, "", max_depth=10)
    with pytest.raises(common.JSONError):
        adaptor.kvitems(b'{"a": ' + DEEP + b"}", "", max_depth=10)


def test_mixed_maps_and_arrays_count_together(adaptor):
    assert [{"a": [{"b": 1}]}] == adaptor.items(
        b'{"a": [{"b": 1}]}', "", max_depth=3
    )
    with pytest.raises(common.JSONError):
        adaptor.items(b'{"a": [{"b": [1]}]}', "", max_depth=3)


def test_sibling_containers_do_not_accumulate_depth(adaptor):
    assert [[[1], [2], [3]]] == adaptor.items(b"[[1], [2], [3]]", "", max_depth=2)


def test_zero_allows_only_scalars(adaptor):
    assert [("number", 1)] == adaptor.basic_parse(b"1", max_depth=0)
    with pytest.raises(common.JSONError):
        adaptor.basic_parse(b"[1]", max_depth=0)
    with pytest.raises(common.JSONError):
        adaptor.basic_parse(b'{"a": 1}', max_depth=0)


def test_normal_document_under_budget_is_unchanged(adaptor):
    assert adaptor.basic_parse(NORMAL) == adaptor.basic_parse(NORMAL, max_depth=10)
    assert adaptor.items(NORMAL, "") == adaptor.items(NORMAL, "", max_depth=10)


@pytest.mark.parametrize("bad", [-1, 1.5, "3", True])
def test_invalid_budget_fails_closed(adaptor, bad):
    with pytest.raises(ValueError, match="max_depth must be"):
        adaptor.basic_parse(b"[1]", max_depth=bad)


def test_event_iterable_entry_points_enforce_budget(backend):
    events = list(backend.basic_parse(b"[[[1]]]"))
    with pytest.raises(common.JSONError):
        list(backend.parse(events, max_depth=2))
    parse_events = list(backend.parse(b"[[[1]]]"))
    with pytest.raises(common.JSONError):
        list(backend.items(parse_events, "", max_depth=2))
    with pytest.raises(common.JSONError):
        list(backend.kvitems(parse_events, "", max_depth=2))
