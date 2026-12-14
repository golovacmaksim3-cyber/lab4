import pytest
from is_palindrome import is_palindrome


@pytest.mark.parametrize(
    "value, expected",
    [
        ("radar", True),
        ("Level", True),
        ("Madam", True),
        ("python", False),
        ("", True),
        ("a", True),
        (12321, True),
        (12345, False),
        (0, True),
        (-121, False),
        ("Шалаш", True),
    ],
)
def test_is_palindrome(value, expected):
    assert is_palindrome(value) == expected
    