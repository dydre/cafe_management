"""Вкладка управления столиками: список, добавление и изменение статуса."""
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

import models
from ui import theme

STATUS_OPTIONS = ["свободен", "занят", "зарезервирован"]


class TableDialog(ctk.CTkToplevel):
    """Диалоговое окно добавления или редактирования столика."""

    def __init__(self, master, on_save, table=None):
        super().__init__(master)
        self.title("Редактировать столик" if table else "Новый столик")
        self.geometry("380x360")
        self.resizable(False, False)
        self.on_save = on_save
        self.table = table
        self.grab_set()

        self.number_var = tk.StringVar(value=str(table["number"]) if table else "")
        self.seats_var = tk.StringVar(value=str(table["seats"]) if table else "")
        self.status_var = tk.StringVar(value=table["status"] if table else STATUS_OPTIONS[0])

        pad = dict(padx=24)
        ctk.CTkLabel(self, text="Номер столика*", font=theme.font(12, "bold")).pack(anchor="w", pady=(20, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.number_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Количество мест*", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkEntry(self, textvariable=self.seats_var, height=36, corner_radius=8).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Статус", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        ctk.CTkOptionMenu(
            self, values=STATUS_OPTIONS, variable=self.status_var, height=36, corner_radius=8,
            fg_color=theme.ACCENT, button_color=theme.ACCENT_HOVER,
        ).pack(fill="x", pady=6, **pad)

        self.error_label = ctk.CTkLabel(self, text="", text_color=theme.DANGER, font=theme.font(12))
        self.error_label.pack(pady=10, **pad)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=18, **pad)
        theme.primary_button(btn_frame, text="Сохранить", command=self._save).pack(side="right", padx=(8, 0))
        theme.secondary_button(btn_frame, text="Отмена", command=self.destroy).pack(side="right")

    def _save(self):
        number_raw = self.number_var.get().strip()
        seats_raw = self.seats_var.get().strip()
        try:
            number = int(number_raw)
            seats = int(seats_raw)
            if number <= 0 or seats <= 0:
                raise ValueError
        except ValueError:
            self.error_label.configure(text="Номер и количество мест должны быть положительными числами")
            return

        try:
            if self.table:
                models.update_table(self.table["id"], number, seats, self.status_var.get())
            else:
                models.add_table(number, seats, self.status_var.get())
        except Exception as exc:
            self.error_label.configure(text=f"Ошибка БД: {exc}")
            return

        self.on_save()
        self.destroy()


class TablesTab(ctk.CTkFrame):
    """Вкладка отображения и управления столиками кафе."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Столики", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="Занятость зала и расположение мест", font=theme.font(13),
            text_color=("gray45", "gray65"),
        ).pack(anchor="w", pady=(2, 0))
        theme.primary_button(header, text="＋  Добавить столик", command=self._add_table, width=190).pack(
            side="right", anchor="e"
        )

        card = theme.Card(self)
        card.pack(fill="both", expand=True)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)

        columns = ("id", "number", "seats", "status")
        self.tree = ttk.Treeview(card, columns=columns, show="headings", height=16, style="Modern.Treeview")
        headers = {"id": "ID", "number": "Номер", "seats": "Мест", "status": "Статус"}
        widths = {"id": 50, "number": 110, "seats": 110, "status": 200}
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(16, 0), pady=16)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        for status, color in theme.STATUS_COLORS.items():
            self.tree.tag_configure(status, foreground=color, font=(theme.FONT_FAMILY, 12, "bold"))

        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=16)
        self.tree.configure(yscrollcommand=scrollbar.set)

        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", pady=(12, 0))
        theme.secondary_button(action_frame, text="✏️  Редактировать", command=self._edit_table).pack(
            side="left", padx=(0, 8)
        )
        theme.secondary_button(action_frame, text="🔄  Изменить статус", command=self._change_status).pack(
            side="left", padx=(0, 8)
        )
        theme.danger_button(action_frame, text="🗑  Удалить", command=self._delete_table).pack(side="left")

    def restyle(self):
        """Переприменяет стили таблицы после смены оформления (светлая/тёмная тема)."""
        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        self.refresh()

    def refresh(self):
        """Перезагружает список столиков из базы данных."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            tables = models.get_tables()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return
        for i, t in enumerate(tables):
            self.tree.insert(
                "",
                "end",
                iid=str(t["id"]),
                values=(t["id"], t["number"], t["seats"], theme.badge_text(t["status"])),
                tags=(t["status"], theme.stripe_tag(i)),
            )

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Выбор столика", "Сначала выберите столик в таблице")
            return None
        return int(sel[0])

    def _add_table(self):
        TableDialog(self, on_save=self.refresh)

    def _edit_table(self):
        table_id = self._selected_id()
        if table_id is None:
            return
        table = next((t for t in models.get_tables() if t["id"] == table_id), None)
        if table:
            TableDialog(self, on_save=self.refresh, table=table)

    def _change_status(self):
        table_id = self._selected_id()
        if table_id is None:
            return
        table = next((t for t in models.get_tables() if t["id"] == table_id), None)
        if not table:
            return

        popup = ctk.CTkToplevel(self)
        popup.title("Изменить статус")
        popup.geometry("300x200")
        popup.resizable(False, False)
        popup.grab_set()
        status_var = tk.StringVar(value=table["status"])
        ctk.CTkLabel(popup, text=f"Столик №{table['number']}", font=theme.font(15, "bold")).pack(pady=(22, 8))
        ctk.CTkOptionMenu(
            popup, values=STATUS_OPTIONS, variable=status_var, height=36, corner_radius=8,
            fg_color=theme.ACCENT, button_color=theme.ACCENT_HOVER,
        ).pack(pady=10, padx=24, fill="x")

        def apply_status():
            try:
                models.set_table_status(table_id, status_var.get())
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка БД", str(exc))
            popup.destroy()

        theme.primary_button(popup, text="Применить", command=apply_status).pack(pady=14, padx=24, fill="x")

    def _delete_table(self):
        table_id = self._selected_id()
        if table_id is None:
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранный столик?"):
            try:
                models.delete_table(table_id)
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка БД", str(exc))
