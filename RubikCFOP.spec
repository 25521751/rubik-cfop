# -*- mode: python ; coding: utf-8 -*-
# Đóng gói:  pyinstaller RubikCFOP.spec
#   mặc định → dist/RubikCFOP/RubikCFOP.exe (dạng thư mục: mở gần như tức thì, dùng cho bộ cài)
#   đặt biến môi trường RUBIK_ONEFILE=1 → dist/RubikCFOP.exe (một file, mở chậm hơn vài giây)
import os
from PyInstaller.utils.hooks import collect_all

ONEFILE = os.environ.get("RUBIK_ONEFILE") == "1"

datas = [("rubik_cfop/data", "rubik_cfop/data")]
binaries, hiddenimports = [], []
try:  # kociemba là tùy chọn
    d, b, h = collect_all("kociemba")
    datas += d; binaries += b; hiddenimports += h + ["_cffi_backend"]
except Exception:
    pass

for pkg in ("bleak", "cryptography", "winrt"):   # khối Bluetooth (tùy chọn)
    try:
        d, b, h = collect_all(pkg)
        datas += d; binaries += b; hiddenimports += h
    except Exception:
        pass

EXCLUDES = [
    "tkinter", "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick",
    "PySide6.Qt3DCore", "PySide6.Qt3DRender", "PySide6.QtMultimedia", "PySide6.QtQuick",
    "PySide6.QtQml", "PySide6.QtCharts", "PySide6.QtDataVisualization", "PySide6.QtPdf",
    "PySide6.QtBluetooth", "PySide6.QtPositioning", "PySide6.QtSql", "PySide6.QtNetwork",
    "pytest", "numpy",
]

a = Analysis(
    ["run_gui.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=EXCLUDES,
    noarchive=False,
)
pyz = PYZ(a.pure)
if ONEFILE:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="RubikCFOP",
              icon="rubik_cfop/data/icon.ico", console=False, upx=False)
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="RubikCFOP",
              icon="rubik_cfop/data/icon.ico", console=False, upx=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="RubikCFOP", upx=False)
