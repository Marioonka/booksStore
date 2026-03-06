-- Таблица пользователей
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'client',
    fio TEXT NOT NULL
);

-- Таблица жанров
CREATE TABLE IF NOT EXISTS genres (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

-- Таблица авторов
CREATE TABLE IF NOT EXISTS authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL
);

-- Таблица издательств
CREATE TABLE IF NOT EXISTS publishers (
    publisher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

-- Таблица книг
CREATE TABLE IF NOT EXISTS books (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre_id INTEGER NOT NULL REFERENCES genres(genre_id),
    description TEXT,
    author_id INTEGER NOT NULL REFERENCES authors(author_id),
    publisher_id INTEGER NOT NULL REFERENCES publishers(publisher_id),
    price REAL NOT NULL,
    year INTEGER,
    stock_quantity INTEGER NOT NULL DEFAULT 0,
    discount REAL DEFAULT 0,
    cover_path TEXT
);

-- Таблица заказов
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    status TEXT NOT NULL,
    delivery_address TEXT,
    order_date TEXT,
    issue_date TEXT
);

-- Таблица позиций заказа
CREATE TABLE IF NOT EXISTS order_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    book_id INTEGER NOT NULL REFERENCES books(book_id),
    quantity INTEGER NOT NULL DEFAULT 1
);

-- Начальные данные: пользователи
INSERT INTO users (login, password, role, fio) VALUES
    ('admin', 'admin', 'admin', 'Администратор'),
    ('manager', 'manager', 'manager', 'Менеджер'),
    ('client', 'client', 'client', 'Клиент');

-- Начальные данные: жанры
INSERT INTO genres (name) VALUES
    ('Роман'),
    ('Детектив'),
    ('Фантастика'),
    ('Учебник'),
    ('Справочник');

-- Начальные данные: авторы
INSERT INTO authors (full_name) VALUES
    ('Пушкин А.С.'),
    ('Толстой Л.Н.'),
    ('Достоевский Ф.М.');

-- Начальные данные: издательства
INSERT INTO publishers (name) VALUES
    ('Эксмо'),
    ('АСТ'),
    ('Питер');

INSERT INTO books (title, genre_id, description, author_id, publisher_id, price, year, stock_quantity, discount, cover_path) VALUES
    ('Евгений Онегин', 1, 'Роман в стихах', 1, 1, 350.00, 1833, 25, 0, ''),
    ('Война и мир', 1, 'Роман-эпопея', 2, 1, 890.00, 1869, 15, 10, ''),
    ('Преступление и наказание', 1, 'Психологический роман', 3, 2, 450.00, 1866, 30, 5, ''),
    ('Анна Каренина', 1, 'Роман о любви', 2, 2, 520.00, 1877, 0, 15, ''),
    ('Пиковая дама', 2, 'Повесть', 1, 3, 280.00, 1834, 40, 0, '');
