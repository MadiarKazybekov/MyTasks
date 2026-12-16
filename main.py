import os
from pathlib import Path
import flet as ft
from dotenv import load_dotenv
from supabase import create_client
from task_logic import normalize_task_title, calculate_task_progress

# Путь к .env рядом с main.py
ENV_PATH = Path(__file__).resolve().parent / ".env"

# Загружаем настройки
load_dotenv(dotenv_path=ENV_PATH, override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

print("ENV найден:", ENV_PATH.exists())
print("URL загружен:", bool(SUPABASE_URL))
print("KEY загружен:", bool(SUPABASE_KEY))

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "Не найдены SUPABASE_URL или SUPABASE_KEY"
    )

# Подключаемся к Supabase
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def main(page: ft.Page):
    page.title = "My Tasks"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 25
    page.bgcolor = "#F5F7FB"
    page.window_width = 420
    page.window_height = 750

    tasks = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    task_input = ft.TextField(
        hint_text="Что нужно сделать?",
        expand=True,
        border_radius=12,
        bgcolor="#FFFFFF",
    )

    counter = ft.Text(
        "Мои задачи",
        size=22,
        weight=ft.FontWeight.BOLD,
    )

    status = ft.Text(size=12, color="#64748B")

    def update_counter():
        completed, total = calculate_task_progress([
            {"done": item.controls[0].value}
            for item in tasks.controls
        ])
        counter.value = f"Мои задачи ({completed}/{total})"
    # Загружаем задачи из базы данных
    def load_tasks():
        try:
            response = (
                supabase.table("tasks")
                .select("*")
                .order("created_at", desc=True)
                .execute()
            )

            tasks.controls.clear()

            for task in response.data:
                add_task_card(task)

            update_counter()
            status.value = "Данные синхронизированы с Supabase"
            status.color = "#16A34A"

        except Exception as error:
            status.value = f"Ошибка загрузки: {error}"
            status.color = "#DC2626"

        page.update()

    # Создаём карточку задачи
    def add_task_card(task):
        task_id = task["id"]

        checkbox = ft.Checkbox(
            label=task["title"],
            value=task["done"],
            expand=True,
        )

        def change_task(e):
            new_value = bool(checkbox.value)

            try:
                supabase.table("tasks").update(
                    {"done": new_value}
                ).eq("id", task_id).execute()

                update_counter()
                status.value = "Статус задачи сохранён"
                status.color = "#16A34A"

            except Exception as error:
                checkbox.value = not new_value
                status.value = f"Ошибка обновления: {error}"
                status.color = "#DC2626"

            update_counter()
            page.update()

        checkbox.on_change = change_task

        def delete_task(e):
            try:
                supabase.table("tasks").delete().eq(
                    "id", task_id
                ).execute()

                load_tasks()

            except Exception as error:
                status.value = f"Ошибка удаления: {error}"
                status.color = "#DC2626"
                page.update()

        tasks.controls.append(
            ft.Row(
                controls=[
                    checkbox,
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color="#DC2626",
                        on_click=delete_task,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            )
        )

    # Добавляем задачу в Supabase
    def add_task(e):
        title = normalize_task_title(task_input.value)

        if not title:
            return

        try:
            supabase.table("tasks").insert(
                {"title": title}
            ).execute()

            task_input.value = ""
            load_tasks()

        except Exception as error:
            status.value = f"Ошибка добавления: {error}"
            status.color = "#DC2626"
            page.update()

    page.add(
        ft.Column(
            controls=[
                ft.Text(
                    "MY TASKS",
                    size=14,
                    color="#64748B",
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    "Твой список дел",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color="#172554",
                ),
                ft.Text(
                    "Планируй день и достигай целей",
                    size=14,
                    color="#64748B",
                ),
                ft.Divider(color="#E2E8F0"),
                ft.Row(
                    controls=[
                        task_input,
                        ft.IconButton(
                            icon=ft.Icons.ADD_CIRCLE,
                            icon_color="#2563EB",
                            icon_size=35,
                            on_click=add_task,
                        ),
                    ]
                ),
                counter,
                tasks,
                status,
            ],
            spacing=15,
            expand=True,
        )
    )

    # При запуске загружаем задачи из облака
    load_tasks()


ft.run(main)