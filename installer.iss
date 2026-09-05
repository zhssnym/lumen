; Inno Setup script for Lumen. Compiled by build.ps1, or manually with:
;   ISCC.exe /DAppVersion=1.0 installer.iss
; Expects dist\Lumen.exe to exist (built by Lumen.spec) and writes dist\Lumen-Setup-v<ver>.exe.

#ifndef AppVersion
  #define AppVersion "1.0"
#endif
#define AppName "Lumen"
#define AppExe "Lumen.exe"
#define AppPublisher "Hassan Shahir"
#define AppURL "https://github.com/zhssnym/lumen"

[Setup]
; Never change AppId between versions, it is what lets a new installer upgrade an old install.
AppId={{B3D6E1F4-6C3A-4A6E-9E0B-7C1F2A5D8E41}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/issues
AppUpdatesURL={#AppURL}/releases
VersionInfoVersion={#AppVersion}
VersionInfoDescription={#AppName} Setup
VersionInfoCopyright=Copyright (c) 2026 {#AppPublisher}

; The app needs no admin rights, so default to a per-user install (no UAC prompt) but let the
; user pick "Install for all users" from the dialog if they prefer Program Files.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
DisableWelcomePage=no
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\{#AppExe}
SetupIconFile=src\lumen.ico

ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

OutputDir=dist
OutputBaseFilename={#AppName}-Setup-v{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; AppUserModelID matches the one the app sets at runtime so taskbar pinning groups correctly.
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; AppUserModelID: "Lumen.MonitorControl"; Comment: "Adjust monitor brightness, contrast, colour and more over DDC/CI"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; AppUserModelID: "Lumen.MonitorControl"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#StringChange(AppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
