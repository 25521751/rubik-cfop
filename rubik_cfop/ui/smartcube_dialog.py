"""Hộp thoại tìm và kết nối khối Rubik Bluetooth."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QVBoxLayout

from ..smartcube import link as sc_link
from . import settings
from .widgets import Button, Card, role

HELP = ("Hỗ trợ: khối GAN dùng giao thức Gen2 / Gen3 / Gen4 (GAN356 i3, i Carry, i Carry 2, GAN12 ui, "
        "GAN14 ui…) và MoYu AI 2023. Dữ liệu của khối được mã hóa theo địa chỉ MAC: trên Windows MAC "
        "thường tự điền; nếu trống, xem MAC trong ứng dụng GAN Cube hoặc phần cài đặt Bluetooth.")


class SmartCubeDialog(QDialog):
    def __init__(self, link: sc_link.SmartCubeLink, parent=None):
        super().__init__(parent)
        self.link = link
        self.setWindowTitle("Khối Rubik Bluetooth")
        self.resize(560, 480)
        self.list = QListWidget()
        self.list.itemSelectionChanged.connect(self._selected)
        self.mac = QLineEdit()
        self.mac.setPlaceholderText("Địa chỉ MAC, vd. AB:CD:EF:12:34:56")
        self.status = QLabel()
        self.status.setWordWrap(True)
        b_scan = Button("Tìm khối", "bluetooth")
        b_scan.clicked.connect(self._scan)
        self.b_conn = Button("Kết nối", variant="primary")
        self.b_conn.clicked.connect(self._connect)
        b_disc = Button("Ngắt kết nối")
        b_disc.clicked.connect(link.disconnect_device)
        help_lbl = QLabel(HELP)
        help_lbl.setWordWrap(True)
        role(help_lbl, "small")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)
        lay.addWidget(help_lbl)
        lay.addWidget(b_scan)
        c_list = Card(margin=8)
        c_list.body.addWidget(self.list)
        lay.addWidget(c_list, 1)
        row = QHBoxLayout()
        row.addWidget(QLabel("MAC:"))
        row.addWidget(self.mac, 1)
        lay.addLayout(row)
        row = QHBoxLayout()
        row.addWidget(self.b_conn)
        row.addWidget(b_disc)
        lay.addLayout(row)
        lay.addWidget(self.status)
        link.devicesFound.connect(self._found)
        link.status.connect(self.status.setText)
        link.connectedChanged.connect(lambda on: on and self.accept())
        missing = sc_link.available() if not isinstance(link, sc_link.SimulatedLink) else None
        if missing:
            self.status.setText(missing)
            b_scan.setEnabled(False)
            self.b_conn.setEnabled(False)
        from ..i18n import translate_tree
        translate_tree(self)

    def _scan(self) -> None:
        self.list.clear()
        self.link.scan()

    def _found(self, devices) -> None:
        self.list.clear()
        for name, addr, mac in devices:
            it = QListWidgetItem(f"{name}   ({addr})")
            it.setData(Qt.UserRole, (name, addr, mac))
            self.list.addItem(it)
        if devices:
            self.list.setCurrentRow(0)

    def _selected(self) -> None:
        it = self.list.currentItem()
        if it:
            name, addr, mac = it.data(Qt.UserRole)
            self.mac.setText(mac or settings.get(f"smartcube/mac/{addr}", "") or "")

    def _connect(self) -> None:
        it = self.list.currentItem()
        if not it:
            self.status.setText("Hãy tìm và chọn một khối trước.")
            return
        name, addr, _ = it.data(Qt.UserRole)
        mac = self.mac.text().strip()
        settings.put(f"smartcube/mac/{addr}", mac)
        self.link.connect_device(addr, mac, name)
