from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from ..config import RESOURCES_DIR
from .book_list_widget import BookListWidget
from .order_list_widget import OrderListWidget

class MainWindow(QMainWindow):
    def __init__(self, user, login_win):
        super().__init__()
        self.user = user
        self.login_win = login_win
        self.setWindowTitle("Магазин книг")
        self.setMinimumSize(900, 600)
        self.resize(1000, 700)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        header = QWidget()
        h = QHBoxLayout(header)
        if (RESOURCES_DIR / "logo.png").exists():
            lbl = QLabel()
            lbl.setPixmap(QPixmap(str(RESOURCES_DIR / "logo.png")).scaled(80, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            h.addWidget(lbl)
        h.addStretch()
        fio = user["fio"] if user else "Гость"
        h.addWidget(QLabel(fio))
        logout = QPushButton("Выход")
        logout.clicked.connect(self.logout)
        h.addWidget(logout)
        layout.addWidget(header)
        nav = QHBoxLayout()
        books_btn = QPushButton("Книги")
        books_btn.clicked.connect(self.show_books)
        orders_btn = QPushButton("Заказы")
        orders_btn.clicked.connect(self.show_orders)
        nav.addWidget(books_btn)
        nav.addWidget(orders_btn)
        self.orders_btn = orders_btn
        nav.addStretch()
        layout.addLayout(nav)
        self.stacked = QStackedWidget()
        self.book_list = BookListWidget(self)
        self.order_list = OrderListWidget(self)
        self.stacked.addWidget(self.book_list)
        self.stacked.addWidget(self.order_list)
        layout.addWidget(self.stacked)
        role = user["role"] if user else "guest"
        self.book_list.set_role(role)
        self.orders_btn.setVisible(role in ("manager", "admin"))

    def show_books(self):
        self.stacked.setCurrentWidget(self.book_list)
        self.book_list.refresh()

    def show_orders(self):
        self.stacked.setCurrentWidget(self.order_list)
        self.order_list.refresh()

    def logout(self):
        if QMessageBox.question(self, "Выход", "Выйти?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            self.login_win.show()
            self.close()
