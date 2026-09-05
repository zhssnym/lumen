# Lumen Monitor Control

A friendly app for adjusting your monitor's hardware settings, such as brightness, contrast, 
colour, volume, input source, picture mode, and more, without having to press the buttons on 
your monitor. It communicates with the display over **DDC/CI** (the same channel used by the 
physical OSD buttons), so the changes are applied directly to the monitor's hardware rather 
than being a software overlay. I created this for myself, but maybe it's usefull for you too.

## Download

Head to the [Releases page](https://github.com/zhssnym/lumen/releases) and pick one:

- **`Lumen-Setup-vX.Y.exe`** (recommended): installer. Adds a Start Menu entry, an optional desktop 
  shortcut, and an uninstaller in *Apps & Features*. Installs per-user by default, so no admin prompt.
- **`Lumen.exe`**: portable single file. Nothing to install, put it anywhere and run it.

Windows 10/11 x64 only, since the app talks to the monitor through the Windows DDC/CI API (`dxva2`).

The executable is not code-signed, so Windows SmartScreen may show an "unrecognised app" warning 
the first time you run it. Click **More info** then **Run anyway**.

## Run from source

Requires Python 3.10+ (tkinter included, no third-party packages needed):

```
python Lumen.pyw
```

## Build the executable yourself

```
.\build.ps1
```

This installs PyInstaller, builds `dist\Lumen.exe` from `Lumen.spec`, zips it alongside the README, and, 
if [Inno Setup](https://jrsoftware.org/isinfo.php) is installed (`winget install JRSoftware.InnoSetup`), 
compiles `installer.iss` into `dist\Lumen-Setup-vX.Y.exe`.
