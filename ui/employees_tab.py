"""Вкладка управления сотрудниками: список, добавление, редактирование, удаление."""
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

import models
from ui import theme


class EmployeeDialog(ctk.CTkToplevel):
    """Диалоговое окно добавления или редактирования сотрудника."""

    def __init__(self, master, on_save, employee=None):
        super().__init__(master)
        self.title("Редактировать сотрудника" if employee else "Новый сотрудник")
        self.geometry("380x340")
        self.resizable(False, False)
        self.on_save = on_save
        self.employee = employee
        self.grab_set()

        self.name_var = tk.StringVar(value=employee["name"] if employee else "")
        self.position_var = tk.StringVar(value=employee["position"] if employee else "")
        self.phone_var = tk.StringVar(value=employee["phone"] if employee else "")

        pad = dict(padx=24)
        ctk.CTkLabel(self, text="Имя*", font=theme.font(12, "bold")).pack(anchor="w", pady=(20, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.name_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Должность*", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.position_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Телефон", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.phone_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        self.error_label = ctk.CTkLabel(self, text="", text_color=theme.DANGER, font=theme.font(12))
        self.error_label.pack(pady=10, **pad)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=18, **pad)
        theme.primary_button(btn_frame, text="Сохранить", command=self._save).pack(side="right", padx=(8, 0))
        theme.secondary_button(btn_frame, text="Отмена", command=self.destroy).pack(side="right")

    def _save(self):
        name = self.name_var.get().strip()
        position = self.position_var.get().strip()
        phone = self.phone_var.get().strip()

        if not name or not position:
            self.error_label.configure(text="Заполните имя и должность")
            return

        try:
            if self.employee:
                models.update_employee(self.employee["id"], name, position, phone)
            else:
                models.add_employee(name, position, phone)
        except Exception as exc:
            self.error_label.configure(text=f"Ошибка БД: {exc}")
            return

        self.on_save()
        self.destroy()


class EmployeesTab(ctk.CTkFrame):
    """Вкладка отображения и управления сотрудниками кафе."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._all_employees = []
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Сотрудники", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="Персонал кафе и контактные данные", font=theme.font(13),
            text_color=("gray45", "gray65"),
        ).pack(anchor="w", pady=(2, 0))
        theme.primary_button(header, text="＋  Добавить сотрудника", command=self._add_employee, width=210).pack(
            side="right", anchor="e"
        )

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 10))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._apply_filter())
        ctk.CTkEntry(
            toolbar, textvariable=self.search_var, placeholder_text="🔍  Поиск по имени или должности...",
            height=36, corner_radius=8, width=320,
        ).pack(side="left")

        card = theme.Card(self)
        card.pack(fill="both", expand=True)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)

        columns = ("id", "name", "position", "phone")
        self.tree = ttk.Treeview(card, columns=columns, show="headings", height=16, style="Modern.Treeview")
        headers = {"id": "ID", "name": "Имя", "position": "Должность", "phone": "Телефон"}
        widths = {"id": 50, "name": 240, "position": 170, "phone": 170}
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
        theme.secondary_button(action_frame, text="✏️  Редактировать", command=self._edit_employee).pack(
            side="left", padx=(0, 8)
        )
        theme.danger_button(action_frame, text="🗑  Удалить", command=self._delete_employee).pack(side="left")

    def restyle(self):
        """Переприменяет стили таблицы после смены оформления (светлая/тёмная тема)."""
        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        self.refresh()

    def refresh(self):
        """Перезагружает список сотрудников из базы данных."""
        try:
            self._all_employees = models.get_employees()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return
        self._apply_filter()

    def _apply_filter(self):
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)
        filtered = [
            e for e in self._all_employees
            if query in e["name"].lower() or query in e["position"].lower()
        ]
        for i, e in enumerate(filtered):
            self.tree.insert(
                "",
                "end",
                iid=str(e["id"]),
                values=(e["id"], e["name"], e["position"], e["phone"] or "—"),
                tags=(theme.stripe_tag(i),),
            )

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Выбор сотрудника", "Сначала выберите сотрудника в таблице")
            return None
        return int(sel[0])

    def _add_employee(self):
        EmployeeDialog(self, on_save=self.refresh)

    def _edit_employee(self):
        employee_id = self._selected_id()
        if employee_id is None:
            return
        employee = next((e for e in models.get_employees() if e["id"] == employee_id), None)
        if employee:
            EmployeeDialog(self, on_save=self.refresh, employee=employee)

    def _delete_employee(self):
        employee_id = self._selected_id()
        if employee_id is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранного сотрудника?"):
            try:
                models.delete_employee(employee_id)
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка БД", str(exc))
