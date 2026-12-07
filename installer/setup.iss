; Inno Setup script (replace AppVersion and paths)
[Setup]
AppName=NTOU PPPoE
AppVersion=0.1.0
DefaultDirName={pf}\NTOU-PPPoE
DefaultGroupName=NTOU PPPoE
DisableProgramGroupPage=yes
OutputBaseFilename=ntou-pppoe-setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\ntou-pppoe.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "config\config.example.json"; DestDir: "{app}\config"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\NTOU PPPoE"; Filename: "{app}\ntou-pppoe.exe"

[Run]
; Optionally run installer in "create config" mode or run the app once
Filename: "{app}\ntou-pppoe.exe"; Description: "Run NTOU PPPoE"; Flags: nowait postinstall skipifsilent
