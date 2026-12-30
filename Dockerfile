# The build image: Debian with the armhf cross compiler, SDL2 and SDL2_ttf (armhf), qemu-arm and Xvfb to run games here.
# The same packages as glOSports-pvz: shared layers.
FROM debian:trixie

RUN dpkg --add-architecture armhf && apt-get update && apt-get install -y --no-install-recommends \
    crossbuild-essential-armhf pkg-config git ca-certificates curl file zip unzip cmake ninja-build \
    qemu-user xvfb imagemagick xdotool \
    libsdl2-dev:armhf libsdl2-ttf-dev:armhf libasound2-dev:armhf libmbedtls-dev:armhf \
    && rm -rf /var/lib/apt/lists/*

# Ren'Py's download is a .tar.bz2; openbox makes the window full screen
RUN apt-get update && apt-get install -y --no-install-recommends bzip2 matchbox-window-manager && rm -rf /var/lib/apt/lists/*

WORKDIR /repo
