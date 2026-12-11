; Inno Setup script for Signal Studio. Built on a Windows machine by .github/workflows/build-installer.yml.
; The staged folder (build\app) already holds the embedded Python with every dependency (SUMO included),
; the traffic_drl package, configs, models and checkpoints, so the target PC needs nothing installed first.
#define AppName "Signal Studio"
#define AppVersion "1.0"

[Setup]
AppId={{6F1B2D84-3A47-4C0E-9D55-5A1E7C2B9E10}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Shruti Gurung (2337686), University of Bedfordshire
DefaultDirName={localappdata}\SignalStudio
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
OutputDir=..\build
OutputBaseFilename=SignalStudio_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
UninstallDisplayName={#AppName}

[Files]
Source: "..\build\app\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\SignalStudio.bat"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\SignalStudio.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\SignalStudio.bat"; Description: "Start Signal Studio now"; Flags: postinstall nowait skipifsilent shellexec

[UninstallDelete]
Type: filesandordirs; Name: "{app}\projects"
Type: filesandordirs; Name: "{app}\runs"
