
from behave import given, when, then
from task_logic import is_valid_task_title


@given('у меня есть название задачи "{title}"')
@given('у меня есть название задачи ""')
def step_given_task_title(context, title=""):
    context.title = title


@when("я проверяю название задачи")
def step_when_check_title(context):
    context.result = is_valid_task_title(context.title)


@then("результат проверки должен быть {expected}")
def step_then_check_result(context, expected):
    expected_result = expected == "True"
    assert context.result == expected_result
