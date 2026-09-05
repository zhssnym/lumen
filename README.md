# Lumen Monitor Control

A friendly app for adjusting your monitor's hardware settings, such as brightness, contrast, 
colour, volume, input source, picture mode, and more, without having to press the buttons on 
your monitor. It communicates with the display over **DDC/CI** (the same channel used by the 
physical OSD buttons), so the changes are applied directly to the monitor's hardware rather 
than being a software overlay. I created this for myself, but maybe it's usefull for you too.

## Download

Grab the latest `Lumen.exe` from the [Releases page](https://github.com/zhssnym/lumen/releases). 
It is a single portable file, so there is nothing to install: put it anywhere and run it. 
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

This installs PyInstaller, builds `dist\Lumen.exe` from `Lumen.spec`, and zips it alongside the README.
