"""Điểm khởi động giao diện."""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .main_window import MainWindow
from .theme import STYLESHEET


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("RubikCFOP")
    app.setOrganizationName("RubikCFOP")
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    from ..solver.tables import DATA_DIR
    icon = DATA_DIR / "icon.png"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    from .. import i18n
    from . import settings
    lang = "en" if "--en" in sys.argv else ("vi" if "--vi" in sys.argv else settings.get("lang", "vi"))
    i18n.set_language(lang)
    i18n.install()
    if "--selftest" in sys.argv:
        return _selftest(app)
    w = MainWindow()
    i18n.translate_tree(w)
    w.show()
    return app.exec()


def _selftest(app) -> int:
    """Kiểm tra nhanh bản đóng gói: RubikCFOP.exe --selftest"""
    import tempfile
    from ..core.cube import Cube
    from ..scramble import generator
    from ..solver import kociemba_adapter
    from ..solver.cfop.solver import CFOPSolver
    from ..smartcube.link import available as smart_available
    smart_ok = smart_available() is None
    if smart_ok:
        from ..smartcube import gan
        enc = gan.Encrypter(*gan.KEYS["gan"], gan.mac_to_salt("00:11:22:33:44:55"))
        smart_ok = enc.decrypt(enc.encrypt(bytes(20))) == bytes(20)
    sc = generator.generate("state")
    sol = CFOPSolver("full").solve(Cube.from_scramble(sc))
    ok = Cube.from_scramble(sc).apply(sol.all_moves()).is_solved()
    w = MainWindow(Path(tempfile.gettempdir()) / "rubik_cfop_selftest.db")
    w.show()
    app.processEvents()
    msg = (f"CFOP: {'OK' if ok else 'LỖI'} ({sol.move_count} bước) · "
           f"kociemba: {'có' if kociemba_adapter.available() else 'không'} · "
           f"scramble {len(sc)} bước · bluetooth: {'có' if smart_ok else 'không'} · giao diện: OK")
    print(msg)
    import os
    if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(w, "Rubik CFOP – tự kiểm tra", msg)
    w.close()
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
