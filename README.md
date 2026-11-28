# Lumen Monitor Control

A small Windows app that changes your monitor's own settings from the desktop.

## What it does

Lumen adjusts the settings that you usually change with the buttons on the monitor:
brightness, contrast, colour, volume, input source, picture mode, and more. You move a
slider in a window, and the monitor changes.

I made it for myself. The buttons on most monitors are small, hidden at the back, and slow to
use through their menus. I wanted to change brightness or the input source in a second,
without reaching behind the screen. Maybe it is useful for you too.

## How it works

Most monitors can receive commands from the computer over the same cable that carries the
picture. This is the same channel that the monitor's own buttons use. Lumen sends its changes
over that channel, so the monitor itself changes its settings. It is not a dimmed layer on
top of the screen.

When it starts, Lumen asks each connected monitor which settings it supports, and then
shows controls for those settings only. Two monitors from different brands can show
different controls.

## Where it stands

Lumen works and is ready to use. Version 1.0 is available as a Windows installer and as a
single portable file, on the
[Releases page](https://github.com/zhssnym/lumen/releases). It runs on Windows 10 and 11.

Technical docs: docs/
