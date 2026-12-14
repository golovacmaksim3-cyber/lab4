def are_anagrams(a, b):
    """Проверяет, являются ли две строки анаграммами друг друга.

    Вход:
        a (str): первая строка.
        b (str): вторая строка.
    Выход:
        bool: True, если строки состоят из одинаковых букв в разном порядке (без учёта регистра).
    """
    first = a.lower()
    second = b.lower()
    if first == second:
        return False
    return sorted(first) == sorted(second)