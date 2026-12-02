"""Lưu / khôi phục cài đặt giữa các lần mở chương trình (QSettings: registry trên Windows)."""
from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QCheckBox, QComboBox, QSlider

_store: QSettings | None = None


def store() -> QSettings:
    global _store
    if _store is None:
        _store = QSettings("RubikCFOP", "RubikCFOP")
    return _store


def use_memory_store() -> None:
    """Dùng cho kiểm thử: không ghi vào máy thật."""
    global _store
    _store = QSettings("RubikCFOP-test", "RubikCFOP-test")
    _store.clear()


def get(key: str, default=None, typ=None):
    v = store().value(key, default)
    if typ is bool:
        return v in (True, "true", "1", 1)
    if typ is int:
        try:
            return int(v)
        except (TypeError, ValueError):
            return default
    return v


def put(key: str, value) -> None:
    store().setValue(key, value)


def bind(widget, key: str) -> None:
    """Khôi phục giá trị đã lưu cho widget rồi tự lưu mỗi khi người dùng đổi."""
    if isinstance(widget, QComboBox):
        idx = get(key, widget.currentIndex(), int)
        if 0 <= idx < widget.count():
            widget.setCurrentIndex(idx)
        widget.currentIndexChanged.connect(lambda i: put(key, i))
    elif isinstance(widget, QCheckBox):
        widget.setChecked(get(key, widget.isChecked(), bool))
        widget.toggled.connect(lambda v: put(key, v))
    elif isinstance(widget, QSlider):
        widget.setValue(get(key, widget.value(), int))
        widget.valueChanged.connect(lambda v: put(key, v))
    else:
        raise TypeError(type(widget))
