# The mouse pointer that the left stick moves (app/_goodluck_pointer.png), at 3 times its size on the console's screen.
# Run in the build image.
set -e
convert -size 66x96 xc:none -fill white -stroke black -strokewidth 6 -draw 'stroke-linejoin round polygon 5,5 5,75 21,60 33,88 46,82 34,55 57,55' \
  -strip PNG32:/repo/app/_goodluck_pointer.png
