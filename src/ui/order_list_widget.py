from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QAbstractItemView
from PyQt5.QtCore import Qt
from ..models import get_all_orders

class OrderListWidget(QWidget):
    def __init__(self, main_win):
        super().__init__()
        self.main_win = main_win
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        add_btn = QPushButton("Добавить заказ")
        add_btn.clicked.connect(self.add_order)
        top.addWidget(add_btn)
        self.add_btn = add_btn
        top.addStretch()
        layout.addLayout(top)
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["№", "Статус", "Адрес", "Дата заказа", "Дата выдачи", "Клиент"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.cellDoubleClicked.connect(self.edit_order)
        layout.addWidget(self.table)

    def add_order(self):
        from .order_edit_dialog import OrderEditDialog
        if OrderEditDialog(self, None).exec_():
            self.refresh()

    def edit_order(self, row, col):
        if not (self.main_win.user and self.main_win.user["role"] == "admin"):
            return
        it = self.table.item(row, 0)
        oid = it.data(Qt.UserRole) if it else None
        if oid:
            from .order_edit_dialog import OrderEditDialog
            if OrderEditDialog(self, oid).exec_():
                self.refresh()

    def refresh(self):
        self.add_btn.setVisible(self.main_win.user and self.main_win.user["role"] == "admin")
        orders = get_all_orders()
        self.table.setRowCount(len(orders))
        for i, o in enumerate(orders):
            self.table.setItem(i, 0, self.cell(str(o["order_id"]), o["order_id"]))
            self.table.setItem(i, 1, self.cell(o["status"]))
            self.table.setItem(i, 2, self.cell(o.get("delivery_address") or ""))
            self.table.setItem(i, 3, self.cell(o.get("order_date") or ""))
            self.table.setItem(i, 4, self.cell(o.get("issue_date") or ""))
            self.table.setItem(i, 5, self.cell(o.get("fio") or ""))

    def cell(self, text, data=None):
        it = QTableWidgetItem(str(text))
        if data is not None:
            it.setData(Qt.UserRole, data)
        return it
