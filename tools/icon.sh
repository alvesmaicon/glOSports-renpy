# The app's launcher icon (240 x 160): Ren'Py's logo from its launcher, on the setup screen's sky. Run in the build
# image, with the launcher's logo.png as the argument.
set -e
convert -size 240x160 gradient:'#4078de'-'#7ebaf2' \
  \( "$1" -trim +repage -resize 212x140 \) -gravity center -composite \
  -strip -depth 8 PNG24:/repo/app/icon.png
