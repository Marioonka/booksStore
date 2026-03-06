from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLabel, QLineEdit, QComboBox, QDateEdit, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem
from PyQt5.QtCore import QDate
from ..models import get_order_by_id, get_order_items, get_users_for_order, insert_order, update_order, delete_order

class OrderEditDialog(QDialog):
    def __init__(self, parent, order_id):
        super().__init__(parent)
        self.order_id = order_id
        self.setWindowTitle("Редактировать заказ" if order_id else "Новый заказ")
        self.setMinimumSize(450, 400)
        self.setup_ui()
        if order_id:
            self.load()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.id_lbl = QLabel()
        self.id_lbl.setVisible(bool(self.order_id))
        form.addRow("№:", self.id_lbl)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Новый", "В обработке", "Выдан"])
        form.addRow("Статус:", self.status_combo)
        self.user_combo = QComboBox()
        form.addRow("Клиент:", self.user_combo)
        self.addr_edit = QLineEdit()
        self.addr_edit.setPlaceholderText("Адрес")
        form.addRow("Адрес:", self.addr_edit)
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        form.addRow("Дата заказа:", self.date_edit)
        self.issue_edit = QDateEdit()
        self.issue_edit.setCalendarPopup(True)
        self.issue_edit.setMinimumDate(QDate(2000, 1, 1))
        self.issue_edit.setSpecialValueText("—")
        form.addRow("Дата выдачи:", self.issue_edit)
        layout.addLayout(form)
        if self.order_id:
            layout.addWidget(QLabel("Состав:"))
            self.items_tbl = QTableWidget()
            self.items_tbl.setColumnCount(2)
            self.items_tbl.setHorizontalHeaderLabels(["Книга", "Кол-во"])
            layout.addWidget(self.items_tbl)
        btns = QHBoxLayout()
        save = QPushButton("Сохранить")
        save.clicked.connect(self.save)
        delete = QPushButton("Удалить")
        delete.clicked.connect(self.delete_order)
        delete.setVisible(bool(self.order_id))
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(delete)
        btns.addStretch()
        btns.addWidget(cancel)
        layout.addLayout(btns)
        for u in get_users_for_order():
            self.user_combo.addItem(u["fio"], u["user_id"])

    def load(self):
        o = get_order_by_id(self.order_id)
        if not o:
            QMessageBox.critical(self, "Ошибка", "Не найден")
            self.reject()
            return
        self.id_lbl.setText(str(o["order_id"]))
        self.addr_edit.setText(o.get("delivery_address") or "")
        i = self.status_combo.findText(o["status"])
        if i >= 0:
            self.status_combo.setCurrentIndex(i)
        i = self.user_combo.findData(o["user_id"])
        if i >= 0:
            self.user_combo.setCurrentIndex(i)
        if o.get("order_date"):
            d = QDate.fromString(o["order_date"], "yyyy-MM-dd")
            if d.isValid():
                self.date_edit.setDate(d)
        if o.get("issue_date"):
            d = QDate.fromString(o["issue_date"], "yyyy-MM-dd")
            if d.isValid():
                self.issue_edit.setDate(d)
                self.issue_edit.setSpecialValueText("")
        else:
            self.issue_edit.setDate(QDate(2000, 1, 1))
        items = get_order_items(self.order_id)
        self.items_tbl.setRowCount(len(items))
        for i, it in enumerate(items):
            self.items_tbl.setItem(i, 0, QTableWidgetItem(it["title"]))
            self.items_tbl.setItem(i, 1, QTableWidgetItem(str(it["quantity"])))

    def save(self):
        if not self.addr_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите адрес")
            return
        uid = self.user_combo.currentData()
        if uid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите клиента")
            return
        issue = None
        if self.issue_edit.date().year() > 2000:
            issue = self.issue_edit.date().toString("yyyy-MM-dd")
        data = {"user_id": uid, "status": self.status_combo.currentText(), "delivery_address": self.addr_edit.text().strip(), "order_date": self.date_edit.date().toString("yyyy-MM-dd"), "issue_date": issue}
        try:
            if self.order_id:
                update_order(self.order_id, data)
            else:
                insert_order(data)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def delete_order(self):
        if QMessageBox.question(self, "Удалить?", "Удалить заказ?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            delete_order(self.order_id)
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))
