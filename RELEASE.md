[Ren'Py](https://www.renpy.org) 8.3.7, the visual novel engine, for goodluckOS, as an app for its App Installer or to install by hand. It plays the PC, Linux and Mac versions of the games made with it. The zip has the engine and no game.

**It is an early release, so expect bugs.** It was played on a GA36-MB (Allwinner A33, 512 MB of RAM) with three games: the engine's demo (The Question), [Aprenda Libras](https://github.com/Anderson3/AprendaLibras) and [Learn to Code RPG](https://github.com/freeCodeCamp/LearnToCodeRPG). No other console has been tried. If something breaks, please open an issue with your console, the game and the file `HOME/logs/renpy.log`.

### Which games run

- **Made with Ren'Py 8, up to 8.3.7:** these should run. 8.3.7 is the last Ren'Py with a 32-bit ARM build, which is what goodluckOS runs.
- **Made with Ren'Py 6 or 7:** most should run, unless they carry Python 2 code of their own.
- **Made with a newer Ren'Py:** the usual download doesn't open, because its compiled scripts (`.rpyc`) are for that version.

**If the game is yours** and you make it with a newer Ren'Py, build it with [Ren'Py 8.3.7](https://www.renpy.org/release/8.3.7), which also shows on the computer whatever your scripts use that it doesn't have.

### Installing

1. **The app.** Copy `RenPy-*.zip` to the `apps` folder of HOME (over USB, or with the card in a card reader) and install it with the App Installer. Without the App Installer, see below.
2. **The games.** Unpack each game's PC, Linux or Mac version on the computer and copy its folder to `roms/renpy` in HOME, or in the TF-2 card. What counts is the `game` folder in it; the rest (`lib`, `renpy`, the `.exe`) isn't used and can be deleted.
3. **Open Ren'Py** in the launcher, among the games. With one game it starts right away, with more there is a list. A game takes longer to open the first time.

**Without the App Installer** (goodluckOS 0.1.0 has none): unzip `RenPy-*.zip` into the `apps` folder of HOME, so that there is `HOME/apps/RenPy/renpy.sh` (some unzip tools add a folder named after the zip in between: move `RenPy` up if so). Open `HOME/apps.puppy` in a plain text editor, add these lines at the end, save it and restart the console, since the launcher reads that file when it starts.

```ini
[ENTRY]
CATEGORY=Games
NAME=Ren'Py
COMMAND=cd /home/player/apps/RenPy && exec sh renpy.sh
ICON=/home/player/apps/RenPy/icon.png
```

### Playing

| Button | Action |
| --- | --- |
| Left stick, D-pad | Move the mouse pointer |
| A | Next line, or a click where the pointer is; hold it to drag |
| Right stick | Scroll, up and down |
| R2 | Skip the text already read, on and off |
| B, Start | The game's menu |
| X | A button's second action, where it has one |
| Y | Hide the text |
| L1, L2, Select | Back a line |
| R1 | Forward again |

SELECT + START closes the game, as it does any app. The pointer is there while the screen has something to click. Games that ask for a name get an on-screen keyboard. Saves are in `HOME/.config/renpy`, a folder per game: updates and uninstalls of the app keep them.

A game that counts on a font of the system gets DejaVu Sans, which has no Chinese, Japanese or Korean letters.

How it works, how to build it, and the credits: [README](https://github.com/alvesmaicon/glOSports-renpy#readme).
