# Ren'Py for goodluckOS

[Ren'Py](https://www.renpy.org) 8.3.7, the visual novel engine, as an app for goodluckOS's App Installer: it plays the PC, Linux and Mac versions of the games made with it. 8.3.7 is the last release with a 32-bit ARM build, which is what goodluckOS runs.

**Not tested on a console yet**: so far it has run only under qemu-arm, on a virtual screen, with the engine's demo.

## Playing

1. Copy `RenPy-*.zip` to the `apps` folder of HOME and install it with System > App Installer.
2. Download a game's PC, Linux or Mac version, unpack it on the computer and copy its folder to `roms/renpy` in HOME, or in the TF-2 card. What counts is the `game` folder in it; the rest (`lib`, `renpy`, the `.exe`) isn't used and can be deleted.
3. Open Ren'Py. With one game it starts right away, with more there is a list.

| Button | Action |
| --- | --- |
| D-pad | Move through the choices and the menus |
| Left stick | A mouse pointer, for the screens made for one |
| A | Next line, choose, or a click where the pointer is; hold it to drag |
| R2 | Skip the text already read, on and off |
| B, Start | The game's menu |
| X | A button's second action, where it has one |
| Y | Hide the text |
| L1, L2, Select | Back a line |
| R1 | Forward again |

The selected item has a yellow frame, in every game; a slider's turns green once A takes hold of it, and A lets it go. The pointer shows up when the left stick moves and goes away with the d-pad; some games have screens where the d-pad doesn't reach every item, and the pointer does. The small buttons that games put under the dialogue are hidden: the d-pad would select them, and A would press them instead of going on. The menu (B) has the same things.

Games that ask for a name get the engine's on-screen keyboard. Saves are in `HOME/.config/renpy`, a folder per game, and stay when the app is updated or uninstalled. The log is `HOME/logs/renpy.log`.

A game made with Ren'Py 8.4 or later may not open. Games from before Ren'Py 8 mostly do, unless they carry Python 2 code of their own.

## How it works

The app has the engine's own ARM release, cut to what a game needs (49 MB, 20 MB zipped), with nothing recompiled. Three things make it run without X11:

- Ren'Py carries an SDL2 that knows only X11 and Wayland. SDL's `SDL_DYNAMIC_API` puts the console's SDL2, which draws through KMS, in its place.
- It is linked to `libGL.so.1`, which goodluckOS doesn't have, and takes nothing from it: `nogl/` has an empty one. The drawing is GLES 2 (`RENPY_RENDERER=gles2`).
- `app/goodluck.rpy` sets every game for 512 MB of RAM: 48 MB of images in the cache instead of 400, and an off-screen buffer of the game's size instead of 4096 x 4096.

`app/renpy.sh` finds the games, `native/picker.c` lists them, and `native/setup.c` says what to do when there are none.

## Building

```
./build.sh app            # the App Installer's zip, out/RenPy-<version>.zip
./build.sh start [game]   # runs game/<game>, or the engine's demo, under qemu-arm; log and screenshot in out/start
```

It needs Docker. Ren'Py's download is pinned by its hash at the top of `build.sh`.

## License

The scripts and the two screens here are MIT (`LICENSE`). Ren'Py is mostly MIT, with parts under the LGPL and other licenses: they are in the app's `licenses/RenPy.txt`. The font is Pixelify Sans (OFL, `licenses/`), and the icon has Ren'Py's logo.
