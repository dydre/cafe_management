"""Вкладка управления заказами: создание заказа, просмотр позиций, изменение статуса."""
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

import models
from ui import theme

STATUS_FLOW = ["новый", "готовится", "готов", "оплачен"]


class NewOrderDialog(ctk.CTkToplevel):
    """Диалоговое окно создания нового заказа: выбор столика, официанта и блюд."""

    def __init__(self, master, on_save):
        super().__init__(master)
        self.title("Новый заказ")
        self.geometry("540x660")
        self.on_save = on_save
        self.grab_set()

        self.basket = {}  # dish_id -> {"name", "price", "qty"}

        tables = [t for t in models.get_tables() if t["status"] != "занят"]
        self.tables_map = {f"№{t['number']} ({t['seats']} мест)": t["id"] for t in tables}
        employees = models.get_employees()
        self.employees_map = {e["name"]: e["id"] for e in employees}
        self.dishes = [d for d in models.get_dishes() if d["is_available"]]
        self.dishes_map = {f"{d['name']} — {d['price']:.0f} ₽": d for d in self.dishes}

        pad = dict(padx=24)

        ctk.CTkLabel(self, text="Столик*", font=theme.font(12, "bold")).pack(anchor="w", pady=(20, 0), **pad)
        self.table_var = tk.StringVar(value=next(iter(self.tables_map), ""))
        ctk.CTkOptionMenu(
            self, values=list(self.tables_map.keys()) or ["Нет свободных столиков"], variable=self.table_var,
            height=36, corner_radius=8, fg_color=theme.ACCENT, button_color=theme.ACCENT_HOVER,
        ).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Официант*", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        self.waiter_var = tk.StringVar(value=next(iter(self.employees_map), ""))
        ctk.CTkOptionMenu(
            self, values=list(self.employees_map.keys()) or ["Нет сотрудников"], variable=self.waiter_var,
            height=36, corner_radius=8, fg_color=theme.ACCENT, button_color=theme.ACCENT_HOVER,
        ).pack(fill="x", pady=6, **pad)

        ctk.CTkLabel(self, text="Добавить блюдо", font=theme.font(12, "bold")).pack(anchor="w", pady=(8, 0), **pad)
        add_frame = ctk.CTkFrame(self, fg_color="transparent")
        add_frame.pack(fill="x", pady=6, **pad)
        self.dish_var = tk.StringVar(value=next(iter(self.dishes_map), ""))
        ctk.CTkOptionMenu(
            add_frame, values=list(self.dishes_map.keys()) or ["Нет доступных блюд"], variable=self.dish_var,
            height=36, corner_radius=8, fg_color=theme.ACCENT, button_color=theme.ACCENT_HOVER,
        ).pack(side="left", fill="x", expand=True)
        self.qty_var = tk.StringVar(value="1")
        ctk.CTkEntry(add_frame, textvariable=self.qty_var, width=56, height=36, corner_radius=8).pack(
            side="left", padx=8
        )
        ctk.CTkButton(
            add_frame, text="＋", width=44, height=36, corner_radius=8, fg_color=theme.SUCCESS,
            hover_color="#27A065", command=self._add_to_basket,
        ).pack(side="left")

        ctk.CTkLabel(self, text="Состав заказа", font=theme.font(12, "bold")).pack(anchor="w", pady=(10, 0), **pad)
        basket_card = theme.Card(self)
        basket_card.pack(fill="both", expand=True, pady=6, **pad)
        basket_card.grid_rowconfigure(0, weight=1)
        basket_card.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        theme.style_treeview(style)
        columns = ("name", "qty", "price", "sum")
        self.basket_tree = ttk.Treeview(
            basket_card, columns=columns, show="headings", height=7, style="Modern.Treeview"
        )
        for col, label, width in (("name", "Блюдо", 200), ("qty", "Кол-во", 60), ("price", "Цена", 80), ("sum", "Сумма", 80)):
            self.basket_tree.heading(col, text=label)
            self.basket_tree.column(col, width=width)
        self.basket_tree.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        theme.secondary_button(self, text="🗑  Удалить выбранную позицию", command=self._remove_selected).pack(
            pady=(4, 8), **pad
        )

        self.total_label = ctk.CTkLabel(self, text="Итого: 0 ₽", font=theme.font(18, "bold"))
        self.total_label.pack(pady=4)

        self.error_label = ctk.CTkLabel(self, text="", text_color=theme.DANGER, font=theme.font(12))
        self.error_label.pack(**pad)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=14, **pad)
        theme.primary_button(btn_frame, text="Создать заказ", command=self._save).pack(side="right", padx=(8, 0))
        theme.secondary_button(btn_frame, text="Отмена", command=self.destroy).pack(side="right")

    def _add_to_basket(self):
        dish_key = self.dish_var.get()
        dish = self.dishes_map.get(dish_key)
        if not dish:
            self.error_label.configure(text="Выберите блюдо")
            return
        try:
            qty = int(self.qty_var.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            self.error_label.configure(text="Количество должно быть положительным числом")
            return

        if dish["id"] in self.basket:
            self.basket[dish["id"]]["qty"] += qty
        else:
            self.basket[dish["id"]] = {"name": dish["name"], "price": dish["price"], "qty": qty}
        self.error_label.configure(text="")
        self._refresh_basket()

    def _remove_selected(self):
        sel = self.basket_tree.selection()
        if not sel:
            return
        dish_id = int(sel[0])
        del self.basket[dish_id]
        self._refresh_basket()

    def _refresh_basket(self):
        for row in self.basket_tree.get_children():
            self.basket_tree.delete(row)
        total = 0
        for dish_id, item in self.basket.items():
            line_sum = item["qty"] * item["price"]
            total += line_sum
            self.basket_tree.insert(
                "", "end", iid=str(dish_id),
                values=(item["name"], item["qty"], f"{item['price']:.0f}", f"{line_sum:.0f}")
            )
        self.total_label.configure(text=f"Итого: {total:.0f} ₽")

    def _save(self):
        table_key = self.table_var.get()
        waiter_key = self.waiter_var.get()
        table_id = self.tables_map.get(table_key)
        waiter_id = self.employees_map.get(waiter_key)

        if not table_id or not waiter_id:
            self.error_label.configure(text="Выберите столик и официанта")
            return
        if not self.basket:
            self.error_label.configure(text="Добавьте хотя бы одно блюдо")
            return

        items = [(dish_id, item["qty"], item["price"]) for dish_id, item in self.basket.items()]
        try:
            models.create_order(table_id, waiter_id, items)
        except Exception as exc:
            self.error_label.configure(text=f"Ошибка БД: {exc}")
            return

        self.on_save()
        self.destroy()


class OrdersTab(ctk.CTkFrame):
    """Вкладка отображения и управления заказами кафе."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Заказы", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="Текущие и завершённые заказы", font=theme.font(13),
            text_color=("gray45", "gray65"),
        ).pack(anchor="w", pady=(2, 0))
        theme.primary_button(header, text="＋  Новый заказ", command=self._new_order, width=170).pack(
            side="right", anchor="e"
        )

        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(filter_frame, text="Фильтр:", font=theme.font(13)).pack(side="left", padx=(0, 10))
        self.filter_var = tk.StringVar(value="Все")
        self.filter_buttons = ctk.CTkSegmentedButton(
            filter_frame, values=["Все"] + STATUS_FLOW, variable=self.filter_var,
            command=lambda _: self.refresh(), font=theme.font(12),
        )
        self.filter_buttons.pack(side="left")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        orders_card = theme.Card(body)
        orders_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        orders_card.grid_rowconfigure(0, weight=1)
        orders_card.grid_columnconfigure(0, weight=1)

        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)

        columns = ("id", "table", "waiter", "status", "total", "created")
        self.tree = ttk.Treeview(orders_card, columns=columns, show="headings", height=18, style="Modern.Treeview")
        headers = {
            "id": "ID", "table": "Столик", "waiter": "Официант",
            "status": "Статус", "total": "Сумма", "created": "Создан",
        }
        widths = {"id": 40, "table": 70, "waiter": 130, "status": 130, "total": 90, "created": 130}
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(14, 0), pady=14)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        for status, color in theme.STATUS_COLORS.items():
            self.tree.tag_configure(status, foreground=color, font=(theme.FONT_FAMILY, 12, "bold"))
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._show_items())

        scrollbar = ttk.Scrollbar(orders_card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=14)
        self.tree.configure(yscrollcommand=scrollbar.set)

        items_card = theme.Card(body)
        items_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        items_card.grid_rowconfigure(1, weight=1)
        items_card.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(items_card, text="Состав заказа", font=theme.font(14, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(14, 8)
        )
        item_columns = ("name", "qty", "price")
        self.items_tree = ttk.Treeview(
            items_card, columns=item_columns, show="headings", height=14, style="Modern.Treeview"
        )
        for col, label, width in (("name", "Блюдо", 160), ("qty", "Кол-во", 60), ("price", "Цена", 70)):
            self.items_tree.heading(col, text=label)
            self.items_tree.column(col, width=width)
        self.items_tree.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        theme.apply_row_stripes(self.items_tree, self._odd, self._even)

        action_frame = ctk.CTkFrame(self, fg_color="transparent")
        action_frame.pack(fill="x", pady=(12, 0))
        theme.secondary_button(action_frame, text="➡️  Следующий статус", command=self._advance_status).pack(
            side="left", padx=(0, 8)
        )
        theme.danger_button(action_frame, text="🗑  Удалить заказ", command=self._delete_order).pack(side="left")

    def restyle(self):
        """Переприменяет стили таблиц после смены оформления (светлая/тёмная тема)."""
        style = ttk.Style()
        self._odd, self._even = theme.style_treeview(style)
        theme.apply_row_stripes(self.tree, self._odd, self._even)
        theme.apply_row_stripes(self.items_tree, self._odd, self._even)
        self.refresh()

    def refresh(self):
        """Перезагружает список заказов из базы данных с учётом выбранного фильтра."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        status_filter = self.filter_var.get()
        status = None if status_filter == "Все" else status_filter
        try:
            orders = models.get_orders(status=status)
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return
        for i, o in enumerate(orders):
            self.tree.insert(
                "",
                "end",
                iid=str(o["id"]),
                values=(
                    o["id"],
                    o["table_number"],
                    o["waiter_name"] or "—",
                    theme.badge_text(o["status"]),
                    f"{o['total_price']:.0f} ₽",
                    o["created_at"],
                ),
                tags=(o["status"], theme.stripe_tag(i)),
            )
        for row in self.items_tree.get_children():
            self.items_tree.delete(row)

    def _selected_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(sel[0])

    def _show_items(self):
        order_id = self._selected_id()
        for row in self.items_tree.get_children():
            self.items_tree.delete(row)
        if order_id is None:
            return
        try:
            items = models.get_order_items(order_id)
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return
        for i, item in enumerate(items):
            self.items_tree.insert(
                "", "end",
                values=(item["dish_name"], item["quantity"], f"{item['price']:.0f}"),
                tags=(theme.stripe_tag(i),),
            )

    def _new_order(self):
        NewOrderDialog(self, on_save=self.refresh)

    def _advance_status(self):
        order_id = self._selected_id()
        if order_id is None:
            messagebox.showinfo("Выбор заказа", "Сначала выберите заказ в таблице")
            return
        order = next((o for o in models.get_orders() if o["id"] == order_id), None)
        if not order:
            return
        current = order["status"]
        if current not in STATUS_FLOW or current == STATUS_FLOW[-1]:
            messagebox.showinfo("Статус заказа", "Заказ уже находится в конечном статусе «оплачен»")
            return
        next_status = STATUS_FLOW[STATUS_FLOW.index(current) + 1]
        try:
            models.update_order_status(order_id, next_status)
            self.refresh()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))

    def _delete_order(self):
        order_id = self._selected_id()
        if order_id is None:
            messagebox.showinfo("Выбор заказа", "Сначала выберите заказ в таблице")
            return
        if messagebox.askyesno("Подтверждение", "Удалить выбранный заказ?"):
            try:
                models.delete_order(order_id)
                self.refresh()
            except Exception as exc:
                messagebox.showerror("Ошибка БД", str(exc))
