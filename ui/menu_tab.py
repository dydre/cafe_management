"""Вкладка управления меню: список блюд и форма добавления/редактирования."""
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

import models
from ui import theme


class DishDialog(ctk.CTkToplevel):
    """Диалоговое окно добавления или редактирования блюда."""

    def __init__(self, master, on_save, dish=None):
        super().__init__(master)
        self.title("Редактировать блюдо" if dish else "Новое блюдо")
        self.geometry("420x460")
        self.resizable(False, False)
        self.on_save = on_save
        self.dish = dish
        self.grab_set()

        self.name_var = tk.StringVar(value=dish["name"] if dish else "")
        self.category_var = tk.StringVar(value=dish["category"] if dish else "")
        self.price_var = tk.StringVar(value=str(dish["price"]) if dish else "")
        self.available_var = tk.BooleanVar(value=bool(dish["is_available"]) if dish else True)

        pad = dict(padx=24)
        ctk.CTkLabel(self, text="Название*", font=theme.font(12, "bold")).pack(anchor="w", pady=(20, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.name_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Категория*", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.category_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Цена*", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.price_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Описание", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        self.description_box = ctk.CTkTextbox(self, height=80, corner_radius=8)
        self.description_box.pack(fill="x", pady=6, **pad)
        if dish and dish["description"]:
            self.description_box.insert("1.0", dish["description"])

        ctk.CTkCheckBox(
            self, text="Доступно для заказа", variable=self.available_var, checkbox_height=20, checkbox_width=20
        ).pack(anchor="w", pady=16, **pad)

        self.error_label = ctk.CTkLabel(self, text="", text_color=theme.DANGER, font=theme.font(12))
        self.error_label.pack(**pad)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=18, **pad)
        theme.primary_button(btn_frame, text="Сохранить", command=self._save).pack(side="right", padx=(8, 0))
        theme.secondary_button(btn_frame, text="Отмена", command=self.destroy).pack(side="right")

    def _save(self):
        name = self.name_var.get().strip()
        category = self.category_var.get().strip()
        price_raw = self.price_var.get().strip().replace(",", ".")
        description = self.description_box.get("1.0", "end").strip()

        if not name or not category:
            self.error_label.configure(text="Заполните название и категорию")
            return
        try:
            price = float(price_raw)
            if price < 0:
                raise ValueError
        except ValueError:
            self.error_label.configure(text="Цена должна быть положительным числом")
            return

        try:
            if self.dish:
                models.update_dish(
                    self.dish["id"], name, category, price, description, self.available_var.get()
                )
            else:
                models.add_dish(name, category, price, description, self.available_var.get())
        except Exception as exc:
            self.error_label.configure(text=f"Ошибка БД: {exc}")
            return

        self.on_save()
        self.destroy()


class MenuTab(ctk.CTkFrame):
    """Вкладка отображения и управления меню кафе."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._all_dishes = []
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Меню", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="Блюда, цены и доступность", font=theme.font(13), text_color=("gray45", "gray65")
        ).pack(anchor="w", pady=(2, 0))
        theme.primary_button(header, text="＋  Добавить блюдо", command=self._add_dish, width=180).pack(
            side="right", anchor="e"
        )

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 10))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())
        search_entry = ctk.CTkEntry(
            toolbar, textvariable=self.search_var, placeholder_text="🔍  Поиск по названию или категории...",
            height=36, corner_radius=8, width=320,
        )
        search_entry.pack(side="left")

        card = theme.Card(self)
        card.pack(fill="both", expand=True)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)

        columns = ("id", "name", "category", "price", "available")
        self.tree = ttk.Treeview(card, columns=columns, show="headings", height=18, style="Modern.Treeview")
        headers = {
            "id": "ID", "name": "Название", "category": "Категория", "price": "Цена", "available": "Доступно",
        }
        widths = {"id": 50, "name": 280, "category": 160, "price": 110, "available": 110}
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(16, 0), pady=16)
        theme.apply_row_stripes(self.tree, self._odd, self._even)

        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=16)
        self.tree.configure(yscrollcommand=scrollbar.set)

        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", pady=(12, 0))
        theme.secondary_button(action_frame, text="✏️  Редактировать", command=self._edit_dish).pack(
            side="left", padx=(0, 8)
        )
        theme.danger_button(action_frame, text="🗑  Удалить", command=self._delete_dish).pack(side="left")

    def restyle(self):
        """Переприменяет стили таблицы после смены оформления (светлая/тёмная тема)."""
        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        self.refresh()

    def refresh(self):
        """Перезагружает список блюд из базы данных."""
        try:
            self._all_dishes = models.get_dishes()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return
        self._apply_filter()

    def _apply_filter(self):
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)
        filtered = [
            d for d in self._all_dishes
            if query in d["name"].lower() or query in d["category"].lower()
        ]
        for i, dish in enumerate(filtered):
            self.tree.insert(
                "",
                "end",
                iid=str(dish["id"]),
                values=(
                    dish["id"],
                    dish["name"],
                    dish["category"],
                    f"{dish['price']:.2f} ₽",
                    "✅ Да" if dish["is_available"] else "⛔ Нет",
                ),
                tags=(theme.stripe_tag(i),),
            )

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Выбор блюда", "Сначала выберите блюдо в таблице")
            return None
        return int(sel[0])

    def _add_dish(self):
        DishDialog(self, on_save=self.refresh)

    def _edit_dish(self):
        dish_id = self._selected_id()
        if dish_id is None:
            return
        try:
            dish = next(d for d in models.get_dishes() if d["id"] == dish_id)
        except StopIteration:
            return
        DishDialog(self, on_save=self.refresh, dish=dish)

    def _delete_dish(self):
        dish_id = self._selected_id()
        if dish_id is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранное блюдо?"):
            try:
                models.delete_dish(dish_id)
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка БД", str(exc))
