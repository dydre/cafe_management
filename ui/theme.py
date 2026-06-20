"""Единая дизайн-система приложения: палитра, типографика, стилизация таблиц."""
from tkinter import ttk

import customtkinter as ctk

# ---------------------- Палитра ----------------------
ACCENT = "#5B8DEF"
ACCENT_HOVER = "#4A7BDB"
DANGER = "#E55A5A"
DANGER_HOVER = "#CC4848"
SUCCESS = "#2FB573"
WARNING = "#F2A93B"
INFO = "#5B8DEF"
NEUTRAL = "#8A93A6"

SURFACE_LIGHT = "#FFFFFF"
SURFACE_DARK = "#212635"
CARD_LIGHT = "#F4F6FA"
CARD_DARK = "#262C3D"

STATUS_COLORS = {
    # заказы
    "новый": INFO,
    "готовится": WARNING,
    "готов": SUCCESS,
    "оплачен": NEUTRAL,
    # столики
    "свободен": SUCCESS,
    "занят": DANGER,
    "зарезервирован": WARNING,
}

STATUS_ICONS = {
    "новый": "🆕",
    "готовится": "👨‍🍳",
    "готов": "✅",
    "оплачен": "💳",
    "свободен": "🟢",
    "занят": "🔴",
    "зарезервирован": "🟡",
}

FONT_FAMILY = "Segoe UI"


def font(size=14, weight="normal"):
    """Возвращает шрифт приложения заданного размера и начертания."""
    return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)


def style_treeview(style: ttk.Style):
    """Настраивает внешний вид ttk.Treeview в соответствии с общей дизайн-системой."""
    mode = ctk.get_appearance_mode()
    is_dark = mode == "Dark"

    bg = SURFACE_DARK if is_dark else SURFACE_LIGHT
    fg = "#E6E9F0" if is_dark else "#1F2430"
    heading_bg = CARD_DARK if is_dark else CARD_LIGHT
    selected_bg = ACCENT
    odd_row = bg
    even_row = CARD_DARK if is_dark else "#FAFBFD"

    style.theme_use("clam")

    style.configure(
        "Modern.Treeview",
        background=bg,
        fieldbackground=bg,
        foreground=fg,
        rowheight=32,
        borderwidth=0,
        font=(FONT_FAMILY, 12),
    )
    style.map(
        "Modern.Treeview",
        background=[("selected", selected_bg)],
        foreground=[("selected", "#FFFFFF")],
    )
    style.configure(
        "Modern.Treeview.Heading",
        background=heading_bg,
        foreground=fg,
        font=(FONT_FAMILY, 12, "bold"),
        borderwidth=0,
        relief="flat",
        padding=(10, 8),
    )
    style.map("Modern.Treeview.Heading", background=[("active", heading_bg)])
    style.layout(
        "Modern.Treeview",
        [("Modern.Treeview.treearea", {"sticky": "nswe"})],
    )

    return odd_row, even_row


def apply_row_stripes(tree, odd_color, even_color):
    """Применяет чередующуюся подсветку строк таблицы для лучшей читаемости."""
    tree.tag_configure("oddrow", background=odd_color)
    tree.tag_configure("evenrow", background=even_color)


def stripe_tag(index):
    """Возвращает тег чередования для строки с заданным индексом."""
    return "evenrow" if index % 2 == 0 else "oddrow"


def badge_text(status):
    """Возвращает текст статуса с иконкой-индикатором для визуального восприятия."""
    icon = STATUS_ICONS.get(status, "")
    return f"{icon}  {status}" if icon else status


class Card(ctk.CTkFrame):
    """Карточка-контейнер с единым закруглением и фоном для группировки контента."""

    def __init__(self, master, **kwargs):
        kwargs.setdefault("corner_radius", 14)
        kwargs.setdefault("fg_color", ("#FFFFFF", CARD_DARK))
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", ("#E5E9F0", "#323A4F"))
        super().__init__(master, **kwargs)


def primary_button(master, **kwargs):
    """Возвращает кнопку основного действия в едином стиле приложения."""
    defaults = dict(
        fg_color=ACCENT,
        hover_color=ACCENT_HOVER,
        corner_radius=8,
        font=font(13, "bold"),
        height=36,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)


def secondary_button(master, **kwargs):
    """Возвращает второстепенную кнопку (контурный стиль) в едином стиле приложения."""
    defaults = dict(
        fg_color="transparent",
        text_color=(ACCENT, "#FFFFFF"),
        hover_color=("#EAF0FD", "#2D3650"),
        border_width=1,
        border_color=ACCENT,
        corner_radius=8,
        font=font(13),
        height=36,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)


def danger_button(master, **kwargs):
    """Возвращает кнопку опасного действия (удаление) в едином стиле приложения."""
    defaults = dict(
        fg_color=DANGER,
        hover_color=DANGER_HOVER,
        corner_radius=8,
        font=font(13, "bold"),
        height=36,
    )
    defaults.update(kwargs)
    return ctk.CTkButton(master, **defaults)
