"""Đa ngôn ngữ (Việt / Anh).

Chương trình viết bằng tiếng Việt; khi chọn tiếng Anh, mọi chữ hiển thị đi qua tr():
  1. trùng nguyên câu trong bảng → dùng bản dịch;
  2. nếu không, thay từng mảnh câu (dài trước, ngắn sau) — vì nhiều câu được ghép từ mảnh cố định + tên màu/bước.
install() gắn tr() vào các hàm đặt chữ của Qt, translate_tree() dịch chữ có sẵn khi dựng giao diện.
"""
from __future__ import annotations

import re
from functools import lru_cache

LANG = "vi"
_VIET = re.compile(r"[à-ỹÀ-ỸđĐ]|\bCam\b|Tự|Nhập|Hướng")


def set_language(lang: str) -> None:
    global LANG
    LANG = lang if lang in ("vi", "en") else "vi"
    _tr.cache_clear()


@lru_cache(maxsize=1)
def _tables():
    from .i18n_en import EN, EXACT_ONLY
    phrases = sorted(((k, v) for k, v in EN.items() if k not in EXACT_ONLY), key=lambda kv: -len(kv[0]))
    return EN, phrases


@lru_cache(maxsize=8192)
def _tr(text: str) -> str:
    exact, phrases = _tables()
    if text in exact:
        return exact[text]
    out = text
    for k, v in phrases:
        if k in out:
            out = out.replace(k, v)
    return out


def tr(text):
    if LANG == "vi" or not isinstance(text, str) or not text or not _VIET.search(text):
        return text
    return _tr(text)


# ---------------- gắn vào Qt ----------------
_installed = False


def install() -> None:
    """Bọc các hàm đặt chữ của Qt để chữ đặt về sau cũng được dịch."""
    global _installed
    if _installed or LANG == "vi":
        return
    _installed = True
    from PySide6 import QtWidgets as W
    from PySide6.QtGui import QAction

    def wrap(cls, name, idx=0):
        orig = getattr(cls, name)

        def f(self, *args):
            args = list(args)
            if len(args) > idx:
                args[idx] = tr(args[idx])
            return orig(self, *args)
        setattr(cls, name, f)

    for cls, name in ((W.QLabel, "setText"), (W.QAbstractButton, "setText"), (W.QGroupBox, "setTitle"),
                      (W.QLineEdit, "setPlaceholderText"), (W.QWidget, "setToolTip"),
                      (W.QWidget, "setWindowTitle"), (W.QTextEdit, "setHtml"), (W.QTextEdit, "setText"),
                      (W.QListWidgetItem, "setText"), (W.QTableWidgetItem, "setText"), (QAction, "setText")):
        wrap(cls, name)
    wrap(W.QTabWidget, "addTab", 1)
    wrap(W.QMenuBar, "addMenu", 0)
    wrap(W.QMenu, "addAction", 0)

    orig_hdr = W.QTableWidget.setHorizontalHeaderLabels
    W.QTableWidget.setHorizontalHeaderLabels = lambda self, labels: orig_hdr(self, [tr(x) for x in labels])
    orig_add = W.QListWidget.addItem

    def add_item(self, item):
        if isinstance(item, W.QListWidgetItem):
            item.setText(tr(item.text()))
            return orig_add(self, item)
        return orig_add(self, tr(item))
    W.QListWidget.addItem = add_item
    orig_set = W.QTableWidget.setItem

    def set_item(self, r, c, item):
        item.setText(tr(item.text()))
        return orig_set(self, r, c, item)
    W.QTableWidget.setItem = set_item

    MB = W.QMessageBox
    for name in ("question", "information", "warning", "critical"):
        orig = getattr(MB, name)

        def f(parent, title, text, *a, _o=orig):
            return _o(parent, tr(title), tr(text), *a)
        setattr(MB, name, staticmethod(f))
    orig_about = MB.about
    MB.about = staticmethod(lambda parent, title, text: orig_about(parent, tr(title), tr(text)))
    orig_get = W.QInputDialog.getText
    W.QInputDialog.getText = staticmethod(
        lambda parent, title, label, *a, **k: orig_get(parent, tr(title), tr(label), *a, **k))


def translate_tree(root) -> None:
    """Dịch chữ đã đặt sẵn lúc tạo widget (qua hàm khởi tạo, không đi qua setText)."""
    if LANG == "vi":
        return
    from PySide6 import QtWidgets as W
    widgets = [root] + root.findChildren(W.QWidget)
    for w in widgets:
        if w.property("no_tr"):
            continue
        if isinstance(w, (W.QLabel, W.QAbstractButton)):
            w.setText(w.text())
        if isinstance(w, W.QGroupBox):
            w.setTitle(w.title())
        if isinstance(w, W.QLineEdit):
            w.setPlaceholderText(w.placeholderText())
        if w.toolTip():
            w.setToolTip(w.toolTip())
        if isinstance(w, W.QComboBox):
            for i in range(w.count()):
                w.setItemText(i, tr(w.itemText(i)))
        if isinstance(w, W.QTabWidget):
            for i in range(w.count()):
                w.setTabText(i, tr(w.tabText(i)))
        if isinstance(w, W.QTableWidget):
            for c in range(w.columnCount()):
                it = w.horizontalHeaderItem(c)
                if it:
                    it.setText(tr(it.text()))
        if isinstance(w, W.QMenu):
            w.setTitle(tr(w.title()))
            for a in w.actions():
                a.setText(tr(a.text()))
    if isinstance(root, W.QMainWindow):
        for a in root.menuBar().actions():
            a.setText(tr(a.text()))
            if a.menu():
                for b in a.menu().actions():
                    b.setText(tr(b.text()))
