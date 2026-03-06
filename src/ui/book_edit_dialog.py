from pathlib import Path
import shutil
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QPushButton, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from ..models import get_book_by_id, get_genres, get_authors, get_publishers, insert_book, update_book, get_max_book_id
from ..config import PLACEHOLDER_IMAGE, COVERS_DIR, ROOT, IMG_W, IMG_H

class BookEditDialog(QDialog):
    def __init__(self, parent, book_id):
        super().__init__(parent)
        self.book_id = book_id
        self.cover_path = ""
        self.old_cover = ""
        self.setWindowTitle("Редактировать" if book_id else "Добавить")
        self.setMinimumSize(500, 550)
        self.setup_ui()
        if book_id:
            self.load()
        else:
            self.id_label.setText(str(get_max_book_id() + 1))

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.id_label = QLabel()
        self.id_label.setVisible(bool(self.book_id))
        form.addRow("ID:", self.id_label)
        photo_box = QHBoxLayout()
        self.photo = QLabel()
        self.photo.setFixedSize(IMG_W, IMG_H)
        self.photo.setStyleSheet("border: 1px solid #ccc; background: #f0f0f0")
        self.show_photo()
        photo_box.addWidget(self.photo)
        chg = QPushButton("Изменить фото")
        chg.clicked.connect(self.change_photo)
        photo_box.addWidget(chg)
        form.addRow("Фото:", photo_box)
        self.title_edit = QLineEdit()
        form.addRow("Название:", self.title_edit)
        self.genre_combo = QComboBox()
        form.addRow("Категория:", self.genre_combo)
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        form.addRow("Описание:", self.desc_edit)
        self.author_combo = QComboBox()
        form.addRow("Автор:", self.author_combo)
        self.pub_combo = QComboBox()
        form.addRow("Поставщик:", self.pub_combo)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setSuffix(" ₽")
        form.addRow("Цена:", self.price_spin)
        self.year_spin = QSpinBox()
        self.year_spin.setRange(0, 2100)
        form.addRow("Год:", self.year_spin)
        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 999999)
        form.addRow("На складе:", self.stock_spin)
        self.disc_spin = QDoubleSpinBox()
        self.disc_spin.setRange(0, 100)
        self.disc_spin.setDecimals(1)
        self.disc_spin.setSuffix(" %")
        form.addRow("Скидка:", self.disc_spin)
        layout.addLayout(form)
        btns = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save)
        del_btn = QPushButton("Удалить")
        del_btn.clicked.connect(self.delete_book)
        del_btn.setVisible(bool(self.book_id))
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.reject)
        btns.addWidget(save_btn)
        btns.addWidget(del_btn)
        btns.addStretch()
        btns.addWidget(cancel)
        layout.addLayout(btns)
        for g in get_genres():
            self.genre_combo.addItem(g["name"], g["genre_id"])
        for a in get_authors():
            self.author_combo.addItem(a["full_name"], a["author_id"])
        for p in get_publishers():
            self.pub_combo.addItem(p["name"], p["publisher_id"])

    def show_photo(self):
        if self.cover_path:
            p = ROOT / self.cover_path
            if p.exists():
                pix = QPixmap(str(p))
                if not pix.isNull():
                    self.photo.setPixmap(pix.scaled(IMG_W, IMG_H, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                    return
        if PLACEHOLDER_IMAGE.exists():
            self.photo.setPixmap(QPixmap(str(PLACEHOLDER_IMAGE)).scaled(IMG_W, IMG_H, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.photo.setText("нет")

    def load(self):
        b = get_book_by_id(self.book_id)
        if not b:
            QMessageBox.critical(self, "Ошибка", "Не найдено")
            self.reject()
            return
        self.id_label.setText(str(b["book_id"]))
        self.title_edit.setText(b["title"] or "")
        self.desc_edit.setPlainText(b["description"] or "")
        for combo, key in [(self.genre_combo, "genre_id"), (self.author_combo, "author_id"), (self.pub_combo, "publisher_id")]:
            i = combo.findData(b[key])
            if i >= 0:
                combo.setCurrentIndex(i)
        self.price_spin.setValue(b["price"] or 0)
        self.year_spin.setValue(b["year"] or 0)
        self.stock_spin.setValue(b["stock_quantity"] or 0)
        self.disc_spin.setValue(b["discount"] or 0)
        self.cover_path = b.get("cover_path") or ""
        self.old_cover = self.cover_path
        self.show_photo()

    def change_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выберите картинку", "", "Картинки (*.png *.jpg *.jpeg)")
        if not path:
            return
        try:
            COVERS_DIR.mkdir(parents=True, exist_ok=True)
            name = f"book_{self.book_id or get_max_book_id() + 1}_{Path(path).name}"
            save_to = COVERS_DIR / name
            shutil.copy2(path, save_to)
            self.cover_path = f"covers/{name}"
            if self.old_cover:
                old = ROOT / self.old_cover
                if old.exists() and str(old) != str(save_to):
                    old.unlink()
            self.old_cover = self.cover_path
            self.show_photo()
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def save(self):
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите название")
            return
        gid = self.genre_combo.currentData()
        aid = self.author_combo.currentData()
        pid = self.pub_combo.currentData()
        if gid is None or aid is None or pid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите категорию, автора и поставщика")
            return
        data = {"title": self.title_edit.text().strip(), "genre_id": gid, "description": self.desc_edit.toPlainText().strip(), "author_id": aid, "publisher_id": pid, "price": self.price_spin.value(), "year": self.year_spin.value() if self.year_spin.value() > 0 else None, "stock_quantity": self.stock_spin.value(), "discount": self.disc_spin.value(), "cover_path": self.cover_path}
        try:
            if self.book_id:
                update_book(self.book_id, data)
            else:
                insert_book(data)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def delete_book(self):
        from ..models import delete_book
        if QMessageBox.question(self, "Удалить?", "Удалить книгу?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        ok, msg = delete_book(self.book_id)
        if ok:
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", msg)

