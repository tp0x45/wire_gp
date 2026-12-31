; Optional Windows installer. Build dist\wire_gp.exe first, then compile with Inno Setup 6.
[Setup]
AppId=WireGP.RetroRacing
AppName=WIRE GP
AppVersion=2.0.0-rc10-dev3
DefaultDirName={localappdata}\Programs\WIRE GP
DefaultGroupName=WIRE GP
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=wire_gp_v2.0.0-rc10-dev3_setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\wire_gp.exe
SetupIconFile=..\assets\wire_gp.ico
[Files]
Source: "..\dist\wire_gp.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\*.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\images\*.png"; DestDir: "{app}\docs\images"; Flags: ignoreversion
Source: "..\images\architecture\*.svg"; DestDir: "{app}\docs\images\architecture"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\WIRE GP"; Filename: "{app}\wire_gp.exe"
Name: "{group}\Uninstall WIRE GP"; Filename: "{uninstallexe}"
