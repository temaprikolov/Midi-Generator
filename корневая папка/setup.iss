[Setup]
AppName=MidiGenerator by temaprikolov
AppVersion=1.0
DefaultDirName={pf}\MidiGenerator
DefaultGroupName=MidiGenerator
UninstallDisplayIcon={app}\MidiGenerator.exe
Compression=lzma2
SolidCompression=yes
OutputDir=installer
OutputBaseFilename=MidiGenerator_Setup

[Files]
Source: "dist\MidiGenerator.exe"; DestDir: "{app}"
Source: "README.md"; DestDir: "{app}"
Source: "requirements.txt"; DestDir: "{app}"

[Icons]
Name: "{group}\MidiGenerator"; Filename: "{app}\MidiGenerator.exe"
Name: "{group}\Uninstall"; Filename: "{uninstallexe}"
Name: "{commondesktop}\MidiGenerator"; Filename: "{app}\MidiGenerator.exe"

[Run]
Filename: "{app}\MidiGenerator.exe"; Description: "Запустить MidiGenerator"; Flags: postinstall nowait skipifsilent