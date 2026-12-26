<div align="center">

<img src="docs/icon.png" width="112" alt="Zikit icon">

# Zikit · זיקית

**One click, and Windows 11 looks like something else.**

99 looks: macOS, Ubuntu, Fedora, KDE, Windows 10, Dracula, Nord, Catppuccin, cyberpunk, cherry blossom and many more.

[עברית](README.he.md) · [Download](https://github.com/dor2500/zikit/releases/latest) · [Terms](TERMS.md) · [Privacy](PRIVACY.md)

</div>

![Some of the looks](docs/gallery.jpg)

*Zikit* is the Hebrew word for chameleon.

## What changes

Every look changes the whole desktop, not only the wallpaper:

- a taskbar, dock or top bar of its own, with a matching app menu
- window title bars: color, side and shape of the buttons
- folder and desktop icons, pointer, light or dark mode
- wallpaper and lock screen (all original, drawn by the code in this repository)
- Word, Excel and PowerPoint switch between light and dark together with the look

**"Back to my own look" puts everything back.** Before the first change Zikit saves your settings, and every switch starts from that copy.

## Install

1. You need Windows 11 version 24H2 or later, 64-bit, and administrator rights.
2. Download `Zikit.zip` from the [latest release](https://github.com/dor2500/zikit/releases/latest) and unpack it anywhere.
3. Run `Zikit.exe`, pick a look and press **Apply this look**.

The first look takes a few minutes: Zikit installs [Windhawk](https://windhawk.net) and compiles the parts it needs. After that a switch takes about half a minute.

## Good to know

- Make a restore point first. Zikit changes Explorer and the taskbar while they run, and a big Windows update can break a part until it is adapted.
- Save open work before a switch. Explorer restarts and the screen flickers.
- The program is not signed, so Windows SmartScreen may ask before the first start.
- The looks were tested on Windows 11 26H2 in a virtual machine, in Hebrew. Other versions, languages and several screens have been tested less.
- Zikit does not contain files of Microsoft, Apple or anyone else whose system a look was inspired by, and is not connected to them.

## Build it yourself

You need the .NET SDK, Python 3 with `pillow`, `numpy` and `pyyaml`, and PowerShell 7.

```powershell
./build.ps1            # downloads the three helper programs, checks their hashes, builds dist\Zikit
```

A new look is one line in [`build/more.py`](build/more.py): name, five colors, layout, wallpaper kind. `python build/moredraw.py <id>` draws its wallpaper and buttons.

| Folder | What is in it |
|---|---|
| `gui` | the window (WPF) |
| `shell` | bars, docks and app menus |
| `engine` | scripts that apply and undo a look, assets, Windhawk mods |
| `build` | the catalogue and everything that draws |

## Thanks

Zikit stands on [Windhawk](https://github.com/ramensoftware/windhawk) and its mod authors, [Open-Shell](https://github.com/Open-Shell/Open-Shell-Menu), [RetroBar](https://github.com/dremin/RetroBar), [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme), [WhiteSur](https://github.com/vinceliuice/WhiteSur-icon-theme) and [Simple Icons](https://simpleicons.org). Details are in [THIRD-PARTY.txt](THIRD-PARTY.txt).

License: [GPL-3.0](LICENSE).
