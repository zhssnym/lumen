# Build

## Build the executable yourself

```
.\build.ps1
```

This installs PyInstaller, builds `dist\Lumen.exe` from `Lumen.spec`, zips it alongside the README, and, 
if [Inno Setup](https://jrsoftware.org/isinfo.php) is installed (`winget install JRSoftware.InnoSetup`), 
compiles `installer.iss` into `dist\Lumen-Setup-vX.Y.exe`.
