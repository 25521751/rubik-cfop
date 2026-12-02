; Bộ cài Windows cho Rubik CFOP — dùng Inno Setup 6 (https://jrsoftware.org/isinfo.php)
; Biên dịch:  iscc installer.iss   (sau khi đã chạy pyinstaller RubikCFOP.spec)
#define AppVersion "0.4.0"

[Setup]
AppId={{6C1C3C55-5B7E-4E43-9C51-2B4C1E5A9F01}
AppName=Rubik CFOP
AppVersion={#AppVersion}
AppPublisher=Rubik CFOP
DefaultDirName={autopf}\Rubik CFOP
DefaultGroupName=Rubik CFOP
OutputDir=dist
OutputBaseFilename=RubikCFOP-Setup-{#AppVersion}
SetupIconFile=rubik_cfop\data\icon.ico
UninstallDisplayIcon={app}\RubikCFOP.exe
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
WizardStyle=modern

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Tạo biểu tượng ngoài màn hình (Desktop)"; GroupDescription: "Biểu tượng:"

[Files]
Source: "dist\RubikCFOP\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Rubik CFOP"; Filename: "{app}\RubikCFOP.exe"
Name: "{group}\Gỡ cài đặt Rubik CFOP"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Rubik CFOP"; Filename: "{app}\RubikCFOP.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\RubikCFOP.exe"; Description: "Mở Rubik CFOP"; Flags: nowait postinstall skipifsilent
