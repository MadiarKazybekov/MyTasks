
import pytest

from task_logic import normalize_task_title, calculate_task_progress


# Тесты нормализации названия задачи
@pytest.mark.parametrize(
    "value, expected",
    [
        ("Купить хлеб", "Купить хлеб"),
        ("  Купить хлеб  ", "Купить хлеб"),
        ("", ""),
        (None, ""),
        ("   ", ""),
    ],
)
def test_normalize_task_title(value, expected):
    assert normalize_task_title(value) == expected


# Тесты подсчёта выполненных задач
@pytest.mark.parametrize(
    "tasks, expected",
    [
        ([], (0, 0)),
        ([{"done": False}], (0, 1)),
        ([{"done": True}], (1, 1)),
        (
            [{"done": True}, {"done": False}, {"done": True}],
            (2, 3),
        ),
        (
            [{"done": False}, {"done": False}],
            (0, 2),
        ),
    ],
)
def test_calculate_task_progress(tasks, expected):
    assert calculate_task_progress(tasks) == expected
