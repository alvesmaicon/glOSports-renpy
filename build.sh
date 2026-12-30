#!/usr/bin/env bash
# Ren'Py for goodluckOS: the engine's own 32-bit ARM build, cut to what a game needs, with a list of the player's games.
#   ./build.sh app           the App Installer's zip, out/RenPy-<version>.zip (APP_VERSION, or git's)
#   ./build.sh start [game]  runs a game (a folder in game/; the engine's demo without one) under qemu-arm on Xvfb;
#                            log and screenshots in out/start[-game]. KEYS="Return wait Down" presses keys once it is drawn
# Runs in the glosports-renpy image (Dockerfile); the download and the unpacked engine stay in the renpy-work volume.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
IMAGE=glosports-renpy

if [ ! -f /.dockerenv ]; then
    docker image inspect $IMAGE >/dev/null 2>&1 || docker build -t $IMAGE "$HERE"
    # the image has no git identity for this folder
    export APP_VERSION=${APP_VERSION:-$(git -C "$HERE" describe --tags --always --dirty)}
    exec docker run --rm -i -v "$HERE:/repo" -v renpy-work:/work -e APP_VERSION -e KEYS $IMAGE /repo/build.sh "$@"
fi

SRC=/work/src
OUT=/repo/out
A=$OUT/app/RenPy
ARMFLAGS="-O2 -march=armv7-a -mtune=cortex-a7 -mfpu=neon-vfpv4 -mfloat-abi=hard"
# the last release with 32-bit ARM
RENPY=8.3.7
RENPY_SHA=a6811605292545c6393b54ad3fdfce7b9d9a4e1dd4898ebbb49643016c5da34a

fetch() {
    [ -f "$SRC/renpy-$RENPY" ] && return
    mkdir -p "$SRC"
    curl -fsSL -o "$SRC/sdk.tar.bz2" https://www.renpy.org/dl/$RENPY/renpy-$RENPY-sdkarm.tar.bz2
    echo "$RENPY_SHA  $SRC/sdk.tar.bz2" | sha256sum -c --quiet
    rm -rf "$SRC/sdk"
    mkdir "$SRC/sdk"
    tar -xjf "$SRC/sdk.tar.bz2" -C "$SRC/sdk" --strip-components=1 --wildcards '*/lib/py3-linux-armv7l' \
        '*/lib/python3.9' '*/renpy' '*/renpy.py' '*/LICENSE.txt' '*/the_question'
    rm "$SRC/sdk.tar.bz2"
    touch "$SRC/renpy-$RENPY"
}

# what runs the engine here: Debian's armhf SDL2 in the place of the console's, and no more GLES than a Mali-400 has
arm_env() {
    env DISPLAY=:9 HOME=/tmp/home SDL_DYNAMIC_API=/usr/lib/arm-linux-gnueabihf/libSDL2-2.0.so.0 \
        SDL_OPENGL_ES_DRIVER=1 SDL_VIDEO_X11_FORCE_EGL=1 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
        MESA_GLES_VERSION_OVERRIDE=2.0 \
        LD_LIBRARY_PATH="$A/nogl" RENPY_RENDERER=gles2 RENPY_PLATFORM=linux-armv7l RENPY_LOG_TO_STDOUT=1 \
        RENPY_TOUCH_KEYBOARD=1 RENPY_VARIANT="small pc" RENPY_PATH_TO_SAVES=/tmp/saves "$@"
}

tools() {
    arm-linux-gnueabihf-gcc -shared -nostdlib -Wl,-soname,libGL.so.1 -x c /dev/null -o "$A/nogl/libGL.so.1" -s
    for t in setup picker; do
        arm-linux-gnueabihf-gcc $ARMFLAGS -Wall -D_REENTRANT $(arm-linux-gnueabihf-pkg-config --cflags sdl2) \
            /repo/native/$t.c -o "$A/$t" -lSDL2 -lSDL2_ttf -s
    done
}

engine() {
    local bin=lib/py3-linux-armv7l
    mkdir -p "$A/sdk/$bin" "$A/licenses"
    cp -r "$SRC/sdk/renpy" "$SRC/sdk/renpy.py" "$A/sdk/"
    cp -r "$SRC/sdk/lib/python3.9" "$A/sdk/lib/"
    cp "$SRC/sdk/$bin/renpy" "$SRC/sdk/$bin/librenpython.so" "$A/sdk/$bin/"
    cp "$SRC/sdk/LICENSE.txt" "$A/licenses/RenPy.txt"
    find "$A/sdk/renpy" \( -name '*.pyx' -o -name '*.pxd' -o -name '*.pxi' -o -name __pycache__ \) -prune -exec rm -r {} +
    mv "$A/goodluck.rpy" "$A/_goodluck_pointer.png" "$A/sdk/renpy/common/"
    # unzipping changes the files' times: bytecode that doesn't look at them
    (cd "$A/sdk" && qemu-arm -E LD_LIBRARY_PATH="$A/nogl" "$SRC/sdk/$bin/python" -m compileall -q \
        --invalidation-mode unchecked-hash renpy)
}

# The App Installer's zip: the engine, the list of games and app/, with the licenses, and no game
app() {
    local zip=$OUT/RenPy-$APP_VERSION.zip
    fetch
    rm -rf "$A"
    mkdir -p "$A/nogl"
    cp -r /repo/app/. "$A/"
    tools
    engine
    # the engine's own scripts, compiled with ours: the console would do it at the first game
    cp -r "$SRC/sdk/the_question" /tmp/demo
    (cd "$A/sdk" && arm_env SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy qemu-arm lib/py3-linux-armv7l/renpy /tmp/demo compile)
    [ -f "$A/sdk/renpy/common/goodluck.rpyc" ]
    cp /repo/licenses/OFL.PixelifySans.txt "$A/licenses/"
    sed -i "s/@VERSION@/$APP_VERSION/" "$A/app.puppy"
    echo "sdk/ is Ren'Py $RENPY's own ARM release, unmodified but for renpy/common/goodluck.rpy: https://www.renpy.org/release/$RENPY" \
        > "$A/licenses/SOURCES.txt"
    rm -f "$zip"
    (cd "$OUT/app" && zip -q -r -9 "$zip" RenPy)
    du -sh "$A"
    ls -l "$zip"
}

start() {
    local o=$OUT/start${1:+-$1} game pid n=0 k
    game=$SRC/sdk/the_question
    [ -n "${1:-}" ] && game=/repo/game/$1
    [ -d "$A/sdk" ] || { echo "run ./build.sh app first" >&2; exit 1; }
    rm -rf "$o"
    mkdir -p "$o" /tmp/home
    Xvfb :9 -screen 0 640x480x24 -nolisten tcp 2>/dev/null &
    sleep 1
    DISPLAY=:9 matchbox-window-manager >/dev/null 2>&1 &
    (cd "$A/sdk" && arm_env SDL_AUDIODRIVER=dummy qemu-arm lib/py3-linux-armv7l/renpy "$game" > "$o/game.log" 2>&1) &
    export DISPLAY=:9
    for _ in $(seq 40); do
        sleep 1
        import -window root "$o/screen.png"
        [ "$(identify -format %k "$o/screen.png")" -gt 200 ] && break
    done
    sleep 3
    import -window root "$o/screen.png"
    for k in ${KEYS:-}; do
        [ "$k" = wait ] || xdotool key "$k"
        sleep 4
        n=$((n + 1))
        import -window root "$o/screen-$n.png"
    done
    pid=$(pidof qemu-arm) && grep -E 'VmHWM|VmRSS' "/proc/${pid%% *}/status"
    [ -z "$pid" ] || kill $pid
    tail -n 12 "$o/game.log"
}

case "${1:-}" in
    app) app ;;
    start) start "${2:-}" ;;
    *) sed -n '2,7p' "$0"; exit 1 ;;
esac
