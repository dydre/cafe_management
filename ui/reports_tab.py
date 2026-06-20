"""Вкладка отчётов: выручка за период, топ блюд, загруженность по времени."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

import customtkinter as ctk

import models
from ui import theme


class SummaryTile(theme.Card):
    """Небольшая карточка со сводным показателем отчёта."""

    def __init__(self, master, icon, label, accent):
        super().__init__(master)
        self.grid_columnconfigure(1, weight=1)
        icon_box = ctk.CTkFrame(self, width=42, height=42, corner_radius=10, fg_color=accent)
        icon_box.grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=14)
        icon_box.grid_propagate(False)
        ctk.CTkLabel(icon_box, text=icon, font=theme.font(18)).place(relx=0.5, rely=0.5, anchor="center")

        self.value_label = ctk.CTkLabel(self, text="—", font=theme.font(20, "bold"))
        self.value_label.grid(row=0, column=1, sticky="w", padx=(0, 16), pady=(12, 0))
        ctk.CTkLabel(
            self, text=label, font=theme.font(12), text_color=("gray45", "gray65")
        ).grid(row=1, column=1, sticky="w", padx=(0, 16), pady=(0, 12))

    def set_value(self, value):
        """Обновляет значение в карточке."""
        self.value_label.configure(text=value)


class ReportsTab(ctk.CTkFrame):
    """Вкладка с отчётами по выручке, популярным блюдам и загруженности."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Отчёты", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="Аналитика выручки и загруженности за период", font=theme.font(13),
            text_color=("gray45", "gray65"),
        ).pack(anchor="w", pady=(2, 0))

        filter_card = theme.Card(self)
        filter_card.pack(fill="x", pady=(0, 16))
        filter_inner = ctk.CTkFrame(filter_card, fg_color="transparent")
        filter_inner.pack(fill="x", padx=18, pady=14)

        today = datetime.now().strftime("%Y-%m-%d")
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

        ctk.CTkLabel(filter_inner, text="С:", font=theme.font(13)).pack(side="left", padx=(0, 6))
        self.date_from_var = tk.StringVar(value=week_ago)
        ctk.CTkEntry(filter_inner, textvariable=self.date_from_var, width=130, height=34, corner_radius=8).pack(
            side="left", padx=(0, 16)
        )

        ctk.CTkLabel(filter_inner, text="По:", font=theme.font(13)).pack(side="left", padx=(0, 6))
        self.date_to_var = tk.StringVar(value=today)
        ctk.CTkEntry(filter_inner, textvariable=self.date_to_var, width=130, height=34, corner_radius=8).pack(
            side="left", padx=(0, 16)
        )

        theme.primary_button(filter_inner, text="Сформировать отчёт", command=self.refresh, width=180).pack(
            side="left"
        )

        summary_row = ctk.CTkFrame(self, fg_color="transparent")
        summary_row.pack(fill="x", pady=(0, 16))
        summary_row.grid_columnconfigure((0, 1), weight=1)
        self.revenue_tile = SummaryTile(summary_row, "💰", "Выручка за период", theme.SUCCESS)
        self.revenue_tile.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.orders_tile = SummaryTile(summary_row, "🧾", "Оплаченных заказов", theme.ACCENT)
        self.orders_tile.grid(row=0, column=1, sticky="ew", padx=(8, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure((0, 1), weight=1)
        body.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)

        top_card = theme.Card(body)
        top_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        top_card.grid_rowconfigure(1, weight=1)
        top_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(top_card, text="🏆  Топ популярных блюд", font=theme.font(14, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8)
        )
        columns = ("name", "qty", "revenue")
        self.top_tree = ttk.Treeview(top_card, columns=columns, show="headings", height=14, style="Modern.Treeview")
        for col, label, width in (("name", "Блюдо", 180), ("qty", "Продано, шт", 100), ("revenue", "Выручка", 100)):
            self.top_tree.heading(col, text=label)
            self.top_tree.column(col, width=width)
        self.top_tree.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        theme.apply_row_stripes(self.top_tree, self._odd, self._even)

        load_card = theme.Card(body)
        load_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        load_card.grid_rowconfigure(1, weight=1)
        load_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(load_card, text="⏱  Загруженность по часам", font=theme.font(14, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8)
        )
        load_columns = ("hour", "count")
        self.load_tree = ttk.Treeview(
            load_card, columns=load_columns, show="headings", height=14, style="Modern.Treeview"
        )
        for col, label, width in (("hour", "Час", 100), ("count", "Кол-во заказов", 140)):
            self.load_tree.heading(col, text=label)
            self.load_tree.column(col, width=width)
        self.load_tree.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        theme.apply_row_stripes(self.load_tree, self._odd, self._even)

    def restyle(self):
        """Переприменяет стили таблиц после смены оформления (светлая/тёмная тема)."""
        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)
        theme.apply_row_stripes(self.top_tree, self._odd, self._even)
        theme.apply_row_stripes(self.load_tree, self._odd, self._even)
        self.refresh()

    def refresh(self):
        """Формирует отчёт за выбранный период на основе данных из базы данных."""
        date_from = self.date_from_var.get().strip()
        date_to = self.date_to_var.get().strip()

        try:
            datetime.strptime(date_from, "%Y-%m-%d")
            datetime.strptime(date_to, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Даты должны быть в формате ГГГГ-ММ-ДД")
            return

        try:
            summary = models.get_revenue_for_period(date_from, date_to)
            top_dishes = models.get_top_dishes(date_from, date_to)
            hourly_load = models.get_hourly_load(date_from, date_to)
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return

        self.revenue_tile.set_value(f"{summary['revenue']:.0f} ₽")
        self.orders_tile.set_value(str(summary["orders_count"]))

        for row in self.top_tree.get_children():
            self.top_tree.delete(row)
        for i, dish in enumerate(top_dishes):
            self.top_tree.insert(
                "", "end",
                values=(dish["name"], dish["total_qty"], f"{dish['total_revenue']:.0f} ₽"),
                tags=(theme.stripe_tag(i),),
            )

        for row in self.load_tree.get_children():
            self.load_tree.delete(row)
        for i, entry in enumerate(hourly_load):
            self.load_tree.insert(
                "", "end", values=(f"{entry['hour']}:00", entry["orders_count"]), tags=(theme.stripe_tag(i),)
            )
