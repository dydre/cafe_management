"""Главное окно приложения: боковая навигация, переключатель темы и дашборд с метриками."""
import customtkinter as ctk

import models
from ui import theme
from ui.menu_tab import MenuTab
from ui.orders_tab import OrdersTab
from ui.tables_tab import TablesTab
from ui.reports_tab import ReportsTab
from ui.employees_tab import EmployeesTab

ctk.set_widget_scaling(1.0)


class MetricCard(theme.Card):
    """Карточка метрики дашборда с иконкой, значением и подписью."""

    def __init__(self, master, icon, label, accent):
        super().__init__(master)
        self.grid_columnconfigure(1, weight=1)

        icon_box = ctk.CTkFrame(self, width=46, height=46, corner_radius=12, fg_color=accent)
        icon_box.grid(row=0, column=0, rowspan=2, padx=(18, 14), pady=18)
        icon_box.grid_propagate(False)
        ctk.CTkLabel(icon_box, text=icon, font=theme.font(20)).place(relx=0.5, rely=0.5, anchor="center")

        self.value_label = ctk.CTkLabel(self, text="—", font=theme.font(24, "bold"))
        self.value_label.grid(row=0, column=1, sticky="w", padx=(0, 18), pady=(16, 0))

        ctk.CTkLabel(
            self, text=label, font=theme.font(13), text_color=("gray45", "gray65")
        ).grid(row=1, column=1, sticky="w", padx=(0, 18), pady=(0, 16))

    def set_value(self, value):
        """Обновляет отображаемое значение метрики."""
        self.value_label.configure(text=value)


class DashboardFrame(ctk.CTkFrame):
    """Главный экран с ключевыми метриками кафе."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.cards = {}
        self._build()
        self.refresh()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=4, pady=(4, 20))
        ctk.CTkLabel(header, text="Дашборд", font=theme.font(28, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            header,
            text="Обзор ключевых показателей кафе в реальном времени",
            font=theme.font(13),
            text_color=("gray45", "gray65"),
        ).pack(anchor="w", pady=(2, 0))

        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        for col in range(3):
            grid.grid_columnconfigure(col, weight=1)

        specs = [
            ("today_revenue", "💰", "Выручка за сегодня", theme.SUCCESS),
            ("active_orders", "🧾", "Активные заказы", theme.ACCENT),
            ("free_tables", "🪑", "Свободные столики", theme.WARNING),
            ("employees_count", "👥", "Сотрудников", theme.NEUTRAL),
            ("dishes_count", "🍽", "Блюд в меню", "#9B6BD6"),
        ]
        for i, (key, icon, label, accent) in enumerate(specs):
            card = MetricCard(grid, icon, label, accent)
            card.grid(row=i // 3, column=i % 3, padx=10, pady=10, sticky="nsew")
            self.cards[key] = card

    def refresh(self):
        """Обновляет значения метрик на дашборде из базы данных."""
        stats = models.get_dashboard_stats()
        self.cards["today_revenue"].set_value(f"{stats['today_revenue']:.0f} ₽")
        self.cards["active_orders"].set_value(str(stats["active_orders"]))
        self.cards["free_tables"].set_value(f"{stats['free_tables']} / {stats['total_tables']}")
        self.cards["employees_count"].set_value(str(stats["employees_count"]))
        self.cards["dishes_count"].set_value(str(stats["dishes_count"]))


class MainWindow(ctk.CTk):
    """Главное окно с боковой навигацией между разделами системы."""

    SECTIONS = [
        ("dashboard", "🏠", "Дашборд"),
        ("menu", "🍽", "Меню"),
        ("orders", "🧾", "Заказы"),
        ("tables", "🪑", "Столики"),
        ("reports", "📊", "Отчёты"),
        ("employees", "👥", "Сотрудники"),
    ]

    def __init__(self):
        super().__init__()
        self.title("Cafe Manager — Информационная система управления кафе")
        self.geometry("1280x760")
        self.minsize(1040, 640)
        self.configure(fg_color=("#F0F2F7", "#1A1E2A"))

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_content()
        self.show_section("dashboard")

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=("#FFFFFF", "#212635"))
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(len(self.SECTIONS) + 1, weight=1)

        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=24, pady=(28, 24), sticky="w")
        ctk.CTkLabel(logo_frame, text="☕", font=theme.font(26)).pack(side="left", padx=(0, 8))
        title_box = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="Cafe Manager", font=theme.font(17, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            title_box, text="управление кафе", font=theme.font(11), text_color=("gray45", "gray60")
        ).pack(anchor="w")

        self.nav_buttons = {}
        self.nav_indicators = {}
        for i, (key, icon, label) in enumerate(self.SECTIONS, start=1):
            row = ctk.CTkFrame(sidebar, fg_color="transparent", height=44)
            row.grid(row=i, column=0, padx=14, pady=3, sticky="ew")
            row.grid_columnconfigure(1, weight=1)

            indicator = ctk.CTkFrame(row, width=4, height=24, corner_radius=2, fg_color="transparent")
            indicator.grid(row=0, column=0, padx=(0, 8))

            btn = ctk.CTkButton(
                row,
                text=f"{icon}   {label}",
                anchor="w",
                fg_color="transparent",
                text_color=("gray15", "gray90"),
                hover_color=("#EEF2FB", "#2A3145"),
                font=theme.font(13),
                height=40,
                corner_radius=8,
                command=lambda k=key: self.show_section(k),
            )
            btn.grid(row=0, column=1, sticky="ew")
            self.nav_buttons[key] = btn
            self.nav_indicators[key] = indicator

        footer = ctk.CTkFrame(sidebar, fg_color="transparent")
        footer.grid(row=len(self.SECTIONS) + 2, column=0, padx=18, pady=18, sticky="sew")
        ctk.CTkLabel(
            footer, text="ОФОРМЛЕНИЕ", font=theme.font(10, "bold"), text_color=("gray50", "gray55")
        ).pack(anchor="w", pady=(0, 6))
        self.appearance_switch = ctk.CTkSegmentedButton(
            footer,
            values=["Светлая", "Тёмная", "Системная"],
            command=self._on_appearance_change,
            font=theme.font(11),
        )
        self.appearance_switch.set("Системная")
        self.appearance_switch.pack(fill="x")

    def _on_appearance_change(self, value):
        mapping = {"Светлая": "Light", "Тёмная": "Dark", "Системная": "System"}
        ctk.set_appearance_mode(mapping[value])
        for frame in self.sections.values():
            if hasattr(frame, "restyle"):
                frame.restyle()

    def _build_content(self):
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=24)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.sections = {
            "dashboard": DashboardFrame(self.content),
            "menu": MenuTab(self.content),
            "orders": OrdersTab(self.content),
            "tables": TablesTab(self.content),
            "reports": ReportsTab(self.content),
            "employees": EmployeesTab(self.content),
        }
        for frame in self.sections.values():
            frame.grid(row=0, column=0, sticky="nsew")

    def show_section(self, key):
        """Отображает выбранный раздел, обновляет подсветку навигации и данные."""
        for k, btn in self.nav_buttons.items():
            active = k == key
            btn.configure(
                fg_color=("#EEF2FB", "#2A3145") if active else "transparent",
                text_color=(theme.ACCENT, "#FFFFFF") if active else ("gray15", "gray90"),
                font=theme.font(13, "bold" if active else "normal"),
            )
            self.nav_indicators[k].configure(fg_color=theme.ACCENT if active else "transparent")
        self.sections[key].tkraise()
        if hasattr(self.sections[key], "refresh"):
            self.sections[key].refresh()
