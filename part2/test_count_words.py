import pytest
from count_words import count_words


@pytest.mark.parametrize(
    "sentence, expected",
    [
        ("hello world", 2),
        ("one", 1),
        ("", 0),
        ("     ", 0),
        ("  python   is   cool  ", 3),
        ("раз два три четыре", 4),
        ("a   b\tc\nd", 4),
    ],
)
def test_count_words(sentence, expected):
    assert count_words(sentence) == expected