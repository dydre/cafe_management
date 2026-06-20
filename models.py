"""Модели данных и функции доступа к БД (CRUD-операции) для всех сущностей системы."""
from database import get_connection


# ---------------------- Блюда ----------------------

def get_dishes():
    """Возвращает список всех блюд."""
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM dishes ORDER BY category, name").fetchall()
    finally:
        conn.close()


def add_dish(name, category, price, description, is_available):
    """Добавляет новое блюдо в меню."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO dishes (name, category, price, description, is_available) VALUES (?, ?, ?, ?, ?)",
            (name, category, price, description, int(is_available)),
        )
        conn.commit()
    finally:
        conn.close()


def update_dish(dish_id, name, category, price, description, is_available):
    """Обновляет данные существующего блюда."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE dishes SET name=?, category=?, price=?, description=?, is_available=? WHERE id=?",
            (name, category, price, description, int(is_available), dish_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_dish(dish_id):
    """Удаляет блюдо из меню."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM dishes WHERE id=?", (dish_id,))
        conn.commit()
    finally:
        conn.close()


# ---------------------- Столики ----------------------

def get_tables():
    """Возвращает список всех столиков."""
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM tables ORDER BY number").fetchall()
    finally:
        conn.close()


def add_table(number, seats, status):
    """Добавляет новый столик."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO tables (number, seats, status) VALUES (?, ?, ?)",
            (number, seats, status),
        )
        conn.commit()
    finally:
        conn.close()


def update_table(table_id, number, seats, status):
    """Обновляет данные столика."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE tables SET number=?, seats=?, status=? WHERE id=?",
            (number, seats, status, table_id),
        )
        conn.commit()
    finally:
        conn.close()


def set_table_status(table_id, status):
    """Изменяет статус столика (свободен/занят/зарезервирован)."""
    conn = get_connection()
    try:
        conn.execute("UPDATE tables SET status=? WHERE id=?", (status, table_id))
        conn.commit()
    finally:
        conn.close()


def delete_table(table_id):
    """Удаляет столик."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM tables WHERE id=?", (table_id,))
        conn.commit()
    finally:
        conn.close()


# ---------------------- Сотрудники ----------------------

def get_employees():
    """Возвращает список всех сотрудников."""
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM employees ORDER BY name").fetchall()
    finally:
        conn.close()


def add_employee(name, position, phone):
    """Добавляет нового сотрудника."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO employees (name, position, phone) VALUES (?, ?, ?)",
            (name, position, phone),
        )
        conn.commit()
    finally:
        conn.close()


def update_employee(employee_id, name, position, phone):
    """Обновляет данные сотрудника."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE employees SET name=?, position=?, phone=? WHERE id=?",
            (name, position, phone, employee_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_employee(employee_id):
    """Удаляет сотрудника."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM employees WHERE id=?", (employee_id,))
        conn.commit()
    finally:
        conn.close()


# ---------------------- Заказы ----------------------

def get_orders(status=None):
    """Возвращает список заказов с информацией о столике и официанте. Можно отфильтровать по статусу."""
    conn = get_connection()
    try:
        query = """
            SELECT o.*, t.number AS table_number, e.name AS waiter_name
            FROM orders o
            LEFT JOIN tables t ON o.table_id = t.id
            LEFT JOIN employees e ON o.waiter_id = e.id
        """
        params = ()
        if status:
            query += " WHERE o.status = ?"
            params = (status,)
        query += " ORDER BY o.created_at DESC"
        return conn.execute(query, params).fetchall()
    finally:
        conn.close()


def get_order_items(order_id):
    """Возвращает позиции заказа с названиями блюд."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT oi.*, d.name AS dish_name
            FROM order_items oi
            JOIN dishes d ON oi.dish_id = d.id
            WHERE oi.order_id = ?
            """,
            (order_id,),
        ).fetchall()
    finally:
        conn.close()


def create_order(table_id, waiter_id, items):
    """Создаёт новый заказ со списком позиций items = [(dish_id, quantity, price), ...]."""
    from datetime import datetime

    conn = get_connection()
    try:
        total = sum(price * qty for _, qty, price in items)
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur = conn.execute(
            "INSERT INTO orders (table_id, waiter_id, status, created_at, total_price) VALUES (?, ?, 'новый', ?, ?)",
            (table_id, waiter_id, created_at, total),
        )
        order_id = cur.lastrowid
        for dish_id, qty, price in items:
            conn.execute(
                "INSERT INTO order_items (order_id, dish_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, dish_id, qty, price),
            )
        conn.execute("UPDATE tables SET status='занят' WHERE id=?", (table_id,))
        conn.commit()
        return order_id
    finally:
        conn.close()


def update_order_status(order_id, status):
    """Изменяет статус заказа. При оплате освобождает столик."""
    conn = get_connection()
    try:
        conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        if status == "оплачен":
            row = conn.execute("SELECT table_id FROM orders WHERE id=?", (order_id,)).fetchone()
            if row:
                conn.execute("UPDATE tables SET status='свободен' WHERE id=?", (row["table_id"],))
        conn.commit()
    finally:
        conn.close()


def delete_order(order_id):
    """Удаляет заказ и его позиции."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM orders WHERE id=?", (order_id,))
        conn.commit()
    finally:
        conn.close()


# ---------------------- Отчёты ----------------------

def get_revenue_for_period(date_from, date_to):
    """Возвращает суммарную выручку по оплаченным заказам за период (включительно)."""
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT COALESCE(SUM(total_price), 0) AS revenue, COUNT(*) AS orders_count
            FROM orders
            WHERE status = 'оплачен' AND date(created_at) BETWEEN date(?) AND date(?)
            """,
            (date_from, date_to),
        ).fetchone()
        return row
    finally:
        conn.close()


def get_top_dishes(date_from, date_to, limit=10):
    """Возвращает самые популярные блюда по количеству продаж за период."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT d.name, SUM(oi.quantity) AS total_qty, SUM(oi.quantity * oi.price) AS total_revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            JOIN dishes d ON oi.dish_id = d.id
            WHERE o.status = 'оплачен' AND date(o.created_at) BETWEEN date(?) AND date(?)
            GROUP BY d.id
            ORDER BY total_qty DESC
            LIMIT ?
            """,
            (date_from, date_to, limit),
        ).fetchall()
    finally:
        conn.close()


def get_hourly_load(date_from, date_to):
    """Возвращает количество заказов по часам за период (загруженность по времени)."""
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT strftime('%H', created_at) AS hour, COUNT(*) AS orders_count
            FROM orders
            WHERE date(created_at) BETWEEN date(?) AND date(?)
            GROUP BY hour
            ORDER BY hour
            """,
            (date_from, date_to),
        ).fetchall()
    finally:
        conn.close()


def get_dashboard_stats():
    """Возвращает ключевые метрики для главного экрана (дашборда)."""
    conn = get_connection()
    try:
        today_revenue = conn.execute(
            "SELECT COALESCE(SUM(total_price), 0) AS revenue FROM orders WHERE status='оплачен' AND date(created_at) = date('now', 'localtime')"
        ).fetchone()["revenue"]
        active_orders = conn.execute(
            "SELECT COUNT(*) AS cnt FROM orders WHERE status IN ('новый', 'готовится', 'готов')"
        ).fetchone()["cnt"]
        free_tables = conn.execute("SELECT COUNT(*) AS cnt FROM tables WHERE status='свободен'").fetchone()["cnt"]
        total_tables = conn.execute("SELECT COUNT(*) AS cnt FROM tables").fetchone()["cnt"]
        employees_count = conn.execute("SELECT COUNT(*) AS cnt FROM employees").fetchone()["cnt"]
        dishes_count = conn.execute("SELECT COUNT(*) AS cnt FROM dishes WHERE is_available=1").fetchone()["cnt"]
        return {
            "today_revenue": today_revenue,
            "active_orders": active_orders,
            "free_tables": free_tables,
            "total_tables": total_tables,
            "employees_count": employees_count,
            "dishes_count": dishes_count,
        }
    finally:
        conn.close()
