import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt
from .database import init_database
from .config import RESOURCES_DIR
from .ui.login_window import LoginWindow

def main():
    init_database()
    app = QApplication(sys.argv)
    app.setApplicationName("Магазин книг")
    if (RESOURCES_DIR / "app_icon.png").exists():
        app.setWindowIcon(QIcon(str(RESOURCES_DIR / "app_icon.png")))
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())
