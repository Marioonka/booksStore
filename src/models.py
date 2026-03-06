from .database import get_connection

def authenticate_user(login, password):
    c = get_connection()
    r = c.execute("SELECT user_id, login, role, fio FROM users WHERE login = ? AND password = ?", (login, password)).fetchone()
    c.close()
    return dict(r) if r else None

def get_all_books(search="", publisher_filter=None, sort_order="asc"):
    c = get_connection()
    params = []
    w = "1=1"
    if search:
        p = f"%{search}%"
        w = "(b.title LIKE ? OR g.name LIKE ? OR a.full_name LIKE ? OR p.name LIKE ? OR b.description LIKE ?)"
        params = [p]*5
    if publisher_filter is not None and publisher_filter >= 0:
        w = w + " AND b.publisher_id = ?" if w != "1=1" else "b.publisher_id = ?"
        params.append(publisher_filter)
    ord = "ASC" if sort_order == "asc" else "DESC"
    sql = f"SELECT b.book_id, b.title, b.description, b.price, b.year, b.stock_quantity, b.discount, b.cover_path, g.name AS genre_name, a.full_name AS author_name, p.name AS publisher_name FROM books b JOIN genres g ON b.genre_id = g.genre_id JOIN authors a ON b.author_id = a.author_id JOIN publishers p ON b.publisher_id = p.publisher_id WHERE {w} ORDER BY b.stock_quantity {ord}"
    r = c.execute(sql, params).fetchall()
    c.close()
    return [dict(x) for x in r]

def get_book_by_id(book_id):
    c = get_connection()
    r = c.execute("SELECT b.*, g.name AS genre_name, a.full_name AS author_name, p.name AS publisher_name FROM books b JOIN genres g ON b.genre_id = g.genre_id JOIN authors a ON b.author_id = a.author_id JOIN publishers p ON b.publisher_id = p.publisher_id WHERE b.book_id = ?", (book_id,)).fetchone()
    c.close()
    return dict(r) if r else None

def get_genres():
    c = get_connection()
    r = c.execute("SELECT genre_id, name FROM genres ORDER BY name").fetchall()
    c.close()
    return [dict(x) for x in r]

def get_authors():
    c = get_connection()
    r = c.execute("SELECT author_id, full_name FROM authors ORDER BY full_name").fetchall()
    c.close()
    return [dict(x) for x in r]

def get_publishers():
    c = get_connection()
    r = c.execute("SELECT publisher_id, name FROM publishers ORDER BY name").fetchall()
    c.close()
    return [dict(x) for x in r]

def insert_book(data):
    c = get_connection()
    cur = c.execute("INSERT INTO books (title, genre_id, description, author_id, publisher_id, price, year, stock_quantity, discount, cover_path) VALUES (?,?,?,?,?,?,?,?,?,?)", (data["title"], data["genre_id"], data.get("description") or "", data["author_id"], data["publisher_id"], data["price"], data.get("year"), data.get("stock_quantity", 0), data.get("discount", 0), data.get("cover_path") or ""))
    id = cur.lastrowid
    c.commit()
    c.close()
    return id

def update_book(book_id, data):
    c = get_connection()
    c.execute("UPDATE books SET title=?, genre_id=?, description=?, author_id=?, publisher_id=?, price=?, year=?, stock_quantity=?, discount=?, cover_path=? WHERE book_id=?", (data["title"], data["genre_id"], data.get("description") or "", data["author_id"], data["publisher_id"], data["price"], data.get("year"), data.get("stock_quantity", 0), data.get("discount", 0), data.get("cover_path") or "", book_id))
    c.commit()
    c.close()

def delete_book(book_id):
    c = get_connection()
    if c.execute("SELECT 1 FROM order_items WHERE book_id = ?", (book_id,)).fetchone():
        c.close()
        return False, "Товар в заказе удалить нельзя"
    c.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
    c.commit()
    c.close()
    return True, "Ок"

def get_max_book_id():
    c = get_connection()
    v = c.execute("SELECT COALESCE(MAX(book_id), 0) FROM books").fetchone()[0]
    c.close()
    return v

def get_all_orders():
    c = get_connection()
    r = c.execute("SELECT o.order_id, o.status, o.delivery_address, o.order_date, o.issue_date, u.fio FROM orders o JOIN users u ON o.user_id = u.user_id ORDER BY o.order_id DESC").fetchall()
    c.close()
    return [dict(x) for x in r]

def get_order_by_id(order_id):
    c = get_connection()
    r = c.execute("SELECT o.*, u.fio FROM orders o JOIN users u ON o.user_id = u.user_id WHERE o.order_id = ?", (order_id,)).fetchone()
    c.close()
    return dict(r) if r else None

def get_order_items(order_id):
    c = get_connection()
    r = c.execute("SELECT oi.item_id, oi.book_id, oi.quantity, b.title FROM order_items oi JOIN books b ON oi.book_id = b.book_id WHERE oi.order_id = ?", (order_id,)).fetchall()
    c.close()
    return [dict(x) for x in r]

def get_users_for_order():
    c = get_connection()
    r = c.execute("SELECT user_id, fio FROM users ORDER BY fio").fetchall()
    c.close()
    return [dict(x) for x in r]

def insert_order(data):
    c = get_connection()
    cur = c.execute("INSERT INTO orders (user_id, status, delivery_address, order_date, issue_date) VALUES (?,?,?,?,?)", (data["user_id"], data["status"], data.get("delivery_address") or "", data.get("order_date") or None, data.get("issue_date") or None))
    id = cur.lastrowid
    c.commit()
    c.close()
    return id

def update_order(order_id, data):
    c = get_connection()
    c.execute("UPDATE orders SET user_id=?, status=?, delivery_address=?, order_date=?, issue_date=? WHERE order_id=?", (data["user_id"], data["status"], data.get("delivery_address") or "", data.get("order_date") or None, data.get("issue_date") or None, order_id))
    c.commit()
    c.close()

def delete_order(order_id):
    c = get_connection()
    c.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
    c.execute("DELETE FROM orders WHERE order_id = ?", (order_id,))
    c.commit()
    c.close()
