import pytest
from combine_dicts import combine_dicts


@pytest.mark.parametrize(
    "d1, d2, expected",
    [
        ({"a": 1, "b": 2}, {"c": 3, "d": 4}, {"a": 1, "b": 2, "c": 3, "d": 4}),
        ({"a": 1, "b": 2}, {"b": 20, "c": 3}, {"a": 1, "b": 20, "c": 3}),
        ({}, {"a": 1}, {"a": 1}),
        ({"a": 1}, {}, {"a": 1}),
        ({}, {}, {}),
    ],
)
def test_combine_dicts(d1, d2, expected):
    assert combine_dicts(d1, d2) == expected


def test_combine_dicts_order():
    d1 = {"first": 1, "second": 2}
    d2 = {"first": 100, "third": 3}
    res = combine_dicts(d1, d2)
    assert list(res.keys()) == ["first", "second", "third"]
    assert res["first"] == 100


def test_combine_dicts_does_not_mutate_originals():
    d1 = {"a": 1, "b": 2}
    d2 = {"b": 99, "c": 3}
    combine_dicts(d1, d2)
    assert d1 == {"a": 1, "b": 2}
    assert d2 == {"b": 99, "c": 3}