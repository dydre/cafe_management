"""Модуль работы с базой данных SQLite: создание схемы, соединение и заполнение тестовыми данными."""
import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cafe.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS dishes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    description TEXT,
    is_available INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    number INTEGER NOT NULL UNIQUE,
    seats INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'свободен'
);

CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    position TEXT NOT NULL,
    phone TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER NOT NULL REFERENCES tables(id),
    waiter_id INTEGER REFERENCES employees(id),
    status TEXT NOT NULL DEFAULT 'новый',
    created_at TEXT NOT NULL,
    total_price REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    dish_id INTEGER NOT NULL REFERENCES dishes(id),
    quantity INTEGER NOT NULL DEFAULT 1,
    price REAL NOT NULL
);
"""


def get_connection():
    """Возвращает новое соединение с базой данных SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Создаёт таблицы (если их нет) и заполняет базу тестовыми данными при первом запуске."""
    is_new = not os.path.exists(DB_PATH)
    conn = get_connection()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        if is_new:
            _seed_data(conn)
    finally:
        conn.close()


def _seed_data(conn):
    """Заполняет базу данных начальными тестовыми данными."""
    cur = conn.cursor()

    dishes = [
        ("Цезарь с курицей", "Салаты", 350.0, "Салат с курицей, пармезаном и соусом цезарь", 1),
        ("Борщ", "Супы", 220.0, "Классический борщ со сметаной", 1),
        ("Стейк из говядины", "Горячие блюда", 890.0, "Стейк средней прожарки с овощами гриль", 1),
        ("Паста Карбонара", "Горячие блюда", 420.0, "Паста с беконом, сливочным соусом и пармезаном", 1),
        ("Маргарита", "Пицца", 480.0, "Пицца с томатами, моцареллой и базиликом", 1),
        ("Тирамису", "Десерты", 280.0, "Классический итальянский десерт", 1),
        ("Капучино", "Напитки", 160.0, "Кофе с молочной пенкой", 1),
        ("Лимонад домашний", "Напитки", 190.0, "Освежающий лимонад с мятой", 0),
    ]
    cur.executemany(
        "INSERT INTO dishes (name, category, price, description, is_available) VALUES (?, ?, ?, ?, ?)",
        dishes,
    )

    tables = [
        (1, 2, "свободен"),
        (2, 2, "занят"),
        (3, 4, "свободен"),
        (4, 4, "зарезервирован"),
        (5, 6, "свободен"),
        (6, 2, "занят"),
        (7, 8, "свободен"),
        (8, 4, "свободен"),
    ]
    cur.executemany("INSERT INTO tables (number, seats, status) VALUES (?, ?, ?)", tables)

    employees = [
        ("Иванова Анна", "Официант", "+7 900 111-22-33"),
        ("Петров Сергей", "Официант", "+7 900 222-33-44"),
        ("Смирнова Ольга", "Администратор", "+7 900 333-44-55"),
    ]
    cur.executemany("INSERT INTO employees (name, position, phone) VALUES (?, ?, ?)", employees)
    conn.commit()

    now = datetime.now()
    test_orders = [
        (2, 1, "оплачен", (now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S"),
         [(1, 1), (3, 1), (7, 2)]),
        (6, 2, "готовится", (now - timedelta(minutes=40)).strftime("%Y-%m-%d %H:%M:%S"),
         [(4, 2), (5, 1)]),
        (4, 1, "новый", (now - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
         [(2, 1)]),
        (2, 2, "готов", (now - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S"),
         [(6, 2), (7, 2)]),
        (5, 1, "оплачен", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
         [(3, 2), (5, 1), (6, 1)]),
    ]

    dish_prices = {row["id"]: row["price"] for row in cur.execute("SELECT id, price FROM dishes")}

    for table_id, waiter_id, status, created_at, items in test_orders:
        total = sum(dish_prices[d_id] * qty for d_id, qty in items)
        cur.execute(
            "INSERT INTO orders (table_id, waiter_id, status, created_at, total_price) VALUES (?, ?, ?, ?, ?)",
            (table_id, waiter_id, status, created_at, total),
        )
        order_id = cur.lastrowid
        for dish_id, qty in items:
            cur.execute(
                "INSERT INTO order_items (order_id, dish_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, dish_id, qty, dish_prices[dish_id]),
            )
    conn.commit()
