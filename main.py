"""Точка входа в приложение «Информационная система управления кафе»."""
import customtkinter as ctk

from database import init_db
from ui.main_window import MainWindow


def main():
    """Инициализирует базу данных и запускает главное окно приложения."""
    try:
        init_db()
    except Exception as exc:
        print(f"Ошибка инициализации базы данных: {exc}")
        return

    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
