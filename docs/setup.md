# Setup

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
