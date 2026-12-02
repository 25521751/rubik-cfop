@echo off
REM Dong goi Rubik CFOP cho Windows.
REM   build.bat          -> dist\RubikCFOP\RubikCFOP.exe (dang thu muc, mo nhanh)
REM                         + bo cai dist\RubikCFOP-Setup-x.y.z.exe neu da cai Inno Setup 6
REM   build.bat onefile  -> dist\RubikCFOP.exe (mot file, mo cham hon vai giay)
python -m pip install --upgrade PySide6 kociemba bleak cryptography pyinstaller pytest
set QT_QPA_PLATFORM=offscreen
python -m pytest -q
if errorlevel 1 (
    echo Kiem thu that bai - dung dong goi.
    exit /b 1
)
set QT_QPA_PLATFORM=
if /I "%1"=="onefile" (
    set RUBIK_ONEFILE=1
    python -m PyInstaller --noconfirm --clean RubikCFOP.spec
    set RUBIK_ONEFILE=
    echo Xong: dist\RubikCFOP.exe
    exit /b 0
)
python -m PyInstaller --noconfirm --clean RubikCFOP.spec
echo Xong: dist\RubikCFOP\RubikCFOP.exe
where iscc >nul 2>nul
if errorlevel 1 (
    if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" (
        "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" installer.iss
    ) else (
        echo Chua cai Inno Setup 6 - bo qua buoc tao bo cai. Tai tai https://jrsoftware.org/isinfo.php
    )
) else (
    iscc installer.iss
)
