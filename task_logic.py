
def normalize_task_title(title):
    """Удаляет пробелы в начале и конце названия задачи."""
    return (title or "").strip()


def calculate_task_progress(tasks):
    """Возвращает количество выполненных и общее количество задач."""
    total = len(tasks)
    completed = sum(1 for task in tasks if task["done"])
    return completed, total
def is_valid_task_title(title):
    """Проверяет, что название задачи не пустое."""
    return bool(normalize_task_title(title))