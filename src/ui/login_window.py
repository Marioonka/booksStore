from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from ..models import authenticate_user
from ..config import RESOURCES_DIR

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход")
        self.setMinimumSize(400, 350)
        self.resize(450, 400)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(16)
        if (RESOURCES_DIR / "logo.png").exists():
            lbl = QLabel()
            lbl.setPixmap(QPixmap(str(RESOURCES_DIR / "logo.png")).scaled(120, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            lbl.setAlignment(Qt.AlignCenter)
            layout.addWidget(lbl)
        title = QLabel("Магазин книг")
        title.setFont(QFont("Sans Serif", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        layout.addSpacing(10)
        form = QFrame()
        fl = QVBoxLayout(form)
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Логин")
        self.login_edit.setMinimumHeight(36)
        fl.addWidget(self.login_edit)
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Пароль")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(36)
        self.password_edit.returnPressed.connect(self.do_login)
        fl.addWidget(self.password_edit)
        layout.addWidget(form)
        btn_box = QHBoxLayout()
        login_btn = QPushButton("Войти")
        login_btn.setMinimumHeight(40)
        login_btn.clicked.connect(self.do_login)
        guest_btn = QPushButton("Гость")
        guest_btn.setMinimumHeight(40)
        guest_btn.clicked.connect(self.do_guest)
        btn_box.addWidget(login_btn)
        btn_box.addWidget(guest_btn)
        layout.addLayout(btn_box)
        layout.addStretch()
        self.login_edit.setFocus()

    def do_login(self):
        login = self.login_edit.text().strip()
        pwd = self.password_edit.text()
        if not login or not pwd:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        user = authenticate_user(login, pwd)
        if user:
            self.open_main(user)
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")

    def do_guest(self):
        self.open_main(None)

    def open_main(self, user):
        from .main_window import MainWindow
        self.main_win = MainWindow(user, self)
        self.main_win.book_list.refresh()
        self.main_win.show()
        self.hide()
