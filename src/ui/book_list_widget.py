from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QLineEdit, QComboBox, QPushButton, QMessageBox, QAbstractItemView
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPixmap
from ..models import get_all_books, get_publishers, delete_book
from ..config import PLACEHOLDER_IMAGE, ROOT, GREEN, BLUE

class BookListWidget(QWidget):
    def __init__(self, main_win):
        super().__init__()
        self.main_win = main_win
        self.role = "guest"
        self.search_text = ""
        self.pub_filter = -1
        self.sort = "asc"
        self.setup_ui()

    def set_role(self, role):
        self.role = role
        can = role in ("manager", "admin")
        self.search_edit.setVisible(can)
        self.pub_combo.setVisible(can)
        self.sort_combo.setVisible(can)
        self.add_btn.setVisible(role == "admin")
        self.del_btn.setVisible(role == "admin")

    def setup_ui(self):
        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск...")
        self.search_edit.textChanged.connect(lambda: self.apply())
        top.addWidget(self.search_edit)
        self.pub_combo = QComboBox()
        self.pub_combo.addItem("Все поставщики", -1)
        self.pub_combo.currentIndexChanged.connect(lambda: self.apply())
        top.addWidget(self.pub_combo)
        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Кол-во ↑", "asc")
        self.sort_combo.addItem("Кол-во ↓", "desc")
        self.sort_combo.setCurrentIndex(0)
        self.sort_combo.currentIndexChanged.connect(lambda: self.apply())
        top.addWidget(self.sort_combo)
        self.add_btn = QPushButton("Добавить")
        self.add_btn.clicked.connect(self.add_book)
        top.addWidget(self.add_btn)
        self.del_btn = QPushButton("Удалить")
        self.del_btn.clicked.connect(self.del_book)
        top.addWidget(self.del_btn)
        layout.addLayout(top)
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels(["Фото", "Название", "Категория", "Описание", "Автор", "Поставщик", "Цена", "Год", "Кол-во", "Скидка", "Ед."])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.verticalHeader().setDefaultSectionSize(80)
        self.table.cellDoubleClicked.connect(self.edit_book)
        layout.addWidget(self.table)

    def apply(self):
        self.search_text = self.search_edit.text().strip()
        self.pub_filter = self.pub_combo.currentData()
        self.sort = self.sort_combo.currentData()
        self.refresh()

    def add_book(self):
        if self.role != "admin":
            return
        from .book_edit_dialog import BookEditDialog
        if BookEditDialog(self, None).exec_():
            self.refresh()

    def edit_book(self, row, col):
        if self.role != "admin":
            return
        it = self.table.item(row, 1)
        bid = it.data(Qt.UserRole) if it else None
        if bid:
            from .book_edit_dialog import BookEditDialog
            if BookEditDialog(self, bid).exec_():
                self.refresh()

    def del_book(self):
        if self.role != "admin":
            return
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите строку")
            return
        it = self.table.item(row, 1)
        bid = it.data(Qt.UserRole) if it else None
        if not bid:
            return
        if QMessageBox.question(self, "Удалить?", "Удалить?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        ok, msg = delete_book(bid)
        if ok:
            self.refresh()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def refresh(self):
        if self.role in ("manager", "admin"):
            self.pub_combo.blockSignals(True)
            self.pub_combo.clear()
            self.pub_combo.addItem("Все поставщики", -1)
            for p in get_publishers():
                self.pub_combo.addItem(p["name"], p["publisher_id"])
            i = self.pub_combo.findData(self.pub_filter)
            if i >= 0:
                self.pub_combo.setCurrentIndex(i)
            self.pub_combo.blockSignals(False)
        search = self.search_text if self.role in ("manager", "admin") else ""
        pub = self.pub_filter if self.role in ("manager", "admin") and self.pub_filter >= 0 else None
        sort = self.sort if self.role in ("manager", "admin") else "asc"
        books = get_all_books(search=search, publisher_filter=pub, sort_order=sort)
        self.table.setRowCount(len(books))
        for i, b in enumerate(books):
            self.fill(i, b)

    def fill(self, row, b):
        path = b.get("cover_path") or ""
        img = ROOT / path if path else PLACEHOLDER_IMAGE
        if not img.exists():
            img = PLACEHOLDER_IMAGE
        lbl = QLabel()
        pix = QPixmap(str(img))
        if not pix.isNull():
            lbl.setPixmap(pix.scaled(60, 70, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        lbl.setAlignment(Qt.AlignCenter)
        self.table.setCellWidget(row, 0, lbl)
        def cell(t, bid=None):
            it = QTableWidgetItem(str(t) if t is not None else "")
            if bid is not None:
                it.setData(Qt.UserRole, bid)
            return it
        self.table.setItem(row, 1, cell(b["title"], b["book_id"]))
        self.table.setItem(row, 2, cell(b["genre_name"]))
        self.table.setItem(row, 3, cell(b.get("description")))
        self.table.setItem(row, 4, cell(b["author_name"]))
        self.table.setItem(row, 5, cell(b["publisher_name"]))
        price = b["price"]
        disc = b.get("discount") or 0
        if disc > 0:
            fin = round(price * (1 - disc / 100), 2)
            pl = QLabel(f'<span style="color:red; text-decoration:line-through">{price} ₽</span> <span style="color:black">{fin} ₽</span>')
            pl.setTextFormat(Qt.RichText)
            self.table.setCellWidget(row, 6, pl)
        else:
            self.table.setItem(row, 6, cell(f"{price} ₽"))
        self.table.setItem(row, 7, cell(b.get("year")))
        self.table.setItem(row, 8, cell(b["stock_quantity"]))
        self.table.setItem(row, 9, cell(f"{disc}%"))
        self.table.setItem(row, 10, cell("шт"))
        bg = None
        if (b.get("stock_quantity") or 0) == 0:
            bg = QColor(BLUE)
        elif (b.get("discount") or 0) > 15:
            bg = QColor(GREEN)
        if bg:
            for c in range(self.table.columnCount()):
                it = self.table.item(row, c)
                w = self.table.cellWidget(row, c)
                if it:
                    it.setBackground(bg)
                if w:
                    w.setStyleSheet(f"background: {bg.name()};")
