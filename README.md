# Ren'Py for goodluckOS

[Ren'Py](https://www.renpy.org) 8.3.7, the visual novel engine, as an app for goodluckOS's App Installer: it plays the PC, Linux and Mac versions of the games made with it. 8.3.7 is the last release with a 32-bit ARM build, which is what goodluckOS runs.

It was tried on a GA36-MB (Allwinner A33, 512 MB of RAM) with three games: the engine's demo (The Question), [Aprenda Libras](https://github.com/Anderson3/AprendaLibras) and [Learn to Code RPG](https://github.com/freeCodeCamp/LearnToCodeRPG), the last two made for 1920 x 1080. The pointer moves at about 54 frames a second in their menus, and changing pages takes half a second. No other console was tried.

The zip is in [Releases](https://github.com/alvesmaicon/glOSports-renpy/releases), whose notes also say how to install it without the App Installer.

## Playing

1. Copy `RenPy-*.zip` to the `apps` folder of HOME and install it with System > App Installer.
2. Download a game's PC, Linux or Mac version, unpack it on the computer and copy its folder to `roms/renpy` in HOME, or in the TF-2 card. What counts is the `game` folder in it; the rest (`lib`, `renpy`, the `.exe`) isn't used and can be deleted.
3. Open Ren'Py. With one game it starts right away, with more there is a list.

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

Everything is done with a mouse pointer, in every game, as on a computer. It is there while the screen has something to click; over the text it goes away 3 seconds after its last move, and then A only goes on to the next line. The small buttons that games put under the dialogue are hidden. The menu (B) has the same things.

Games that ask for a name get the engine's on-screen keyboard. Saves are in `HOME/.config/renpy`, a folder per game, and stay when the app is updated or uninstalled. The log is `HOME/logs/renpy.log`.

A game that asks for a font of the system, as some made on Windows do, gets DejaVu Sans, which has no Chinese, Japanese or Korean letters. The usual download of a game made with a newer Ren'Py doesn't open, because its compiled scripts (`.rpyc`) are for that version: whoever makes the game can build it with 8.3.7. Games from before Ren'Py 8 mostly open, unless they carry Python 2 code of their own.

## How it works

The app has the engine's own ARM release, cut to what a game needs (49 MB, 20 MB zipped), with nothing recompiled. Three things make it run without X11:

- Ren'Py carries an SDL2 that knows only X11 and Wayland. SDL's `SDL_DYNAMIC_API` puts the console's SDL2, which draws through KMS, in its place.
- It is linked to `libGL.so.1`, which goodluckOS doesn't have, and takes nothing from it: `nogl/` has an empty one. The drawing is GLES 2 (`RENPY_RENDERER=gles2`).
- `app/goodluck.rpy` sets every game for 512 MB of RAM: 48 MB of images in the cache instead of 400, each kept at the size it has on the screen, and an off-screen buffer of the game's size instead of 4096 x 4096.

The same file makes the engine fast enough for a Mali-400. Textures go to the driver without a pixel buffer, which Mesa's lima reads back very slowly (0.07 s for a 1920 x 1080 background, against 0.85), and while only the pointer moves the rest of the screen is a single texture.

`app/renpy.sh` finds the games, `native/picker.c` lists them, and `native/setup.c` says what to do when there are none.

## Building

```
./build.sh app            # the App Installer's zip, out/RenPy-<version>.zip
./build.sh start [game]   # runs game/<game>, or the engine's demo, under qemu-arm; log and screenshot in out/start
```

It needs Docker. Ren'Py's download is pinned by its hash at the top of `build.sh`.

## License

The scripts and the two screens here are MIT (`LICENSE`). Ren'Py is mostly MIT, with parts under the LGPL and other licenses: they are in the app's `licenses/RenPy.txt`. The font is Pixelify Sans (OFL, `licenses/`), and the icon has Ren'Py's logo.
