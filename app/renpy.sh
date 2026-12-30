#!/bin/sh
# Ren'Py games, the App Installer's app. The games are folders in HOME/roms/renpy (or the TF-2 card's roms/renpy), each
# as its PC, Linux or Mac download unpacks: what counts is the game/ folder in it. One game starts by itself, more are
# listed. Saves: HOME/.config/renpy. Log: HOME/logs/renpy.log.
HOME=${HOME:-/home/player}
app=$(cd "$(dirname "$0")" && pwd)
conf=$HOME/.config/renpy
log=$HOME/logs/renpy.log
mkdir -p "$conf" "$HOME/logs" "$HOME/roms/renpy"

# the Portuguese is here, not in goodluckOS's pt-BR.lang, so that the app brings its messages' translation
LANGUAGE=$(sed -n 's/^language=//p' "$HOME/.config/puppy/settings" 2>/dev/null | tail -n 1)
translate() {
    [ "$LANGUAGE" = pt-BR ] || return 0
    awk -v key="$1" 'index($0, key " = ") == 1 { print substr($0, length(key) + 4); exit }' <<'LANG'
Visual novels = Visual novels
No games yet. = Nenhum jogo ainda.
Download a game's PC, Linux or Mac version, unpack it on the computer and copy its folder to roms/renpy in HOME. The folder must have the game's "game" folder in it. = Baixe a versão de PC, Linux ou Mac de um jogo, descompacte no computador e copie a pasta dele para roms/renpy na HOME. Dentro dela precisa estar a pasta "game" do jogo.
Then open this again. = Depois abra aqui de novo.
Press any button to go back = Aperte qualquer botão para voltar
A: play    B: back = A: jogar    B: voltar
B: play    A: back = B: jogar    A: voltar
LANG
}
tr_() {
    _t=$(translate "$1")
    printf '%s' "${_t:-$1}"
}

# is $1 the folder a game runs from?
is_game() {
    for _f in "$1"/game/*.rpa "$1"/game/*.rpyc "$1"/game/*.rpy "$1"/game/*.rpe; do
        [ -e "$_f" ] && return 0
    done
    return 1
}

# "<folder it runs from><tab><name>" for each game; a Mac app keeps it deeper, and some zips add a folder around it
list_games() {
    for d in "$HOME"/roms/renpy/*/ /media/external/roms/renpy/*/; do
        d=${d%/}
        for b in "$d" "$d/Contents/Resources/autorun" "$d"/*.app/Contents/Resources/autorun "$d"/*; do
            is_game "$b" || continue
            printf '%s\t%s\n' "$b" "$(basename "$d" .app | sed -E 's/-(pc|win|linux|market|mac)$//; s/_/ /g')"
            break
        done
    done | sort -f -t "$(printf '\t')" -k 2
}

date > "$log"
if [ -n "$1" ]; then
    game=$1
else
    games=$(list_games)
    case $(printf '%s' "$games" | grep -c .) in
        0)
            {
                echo "T Ren'Py"
                echo "U $(tr_ "Visual novels")"
                echo "E $(tr_ "No games yet.")"
                echo "I $(tr_ "Download a game's PC, Linux or Mac version, unpack it on the computer and copy its folder to roms/renpy in HOME. The folder must have the game's \"game\" folder in it.")"
                echo "I $(tr_ "Then open this again.")"
                echo "W $(tr_ "Press any button to go back")"
            } | "$app/setup" "$app/fonts/PixelifySans.ttf" >> "$log" 2>&1
            exit 1 ;;
        1) game=$(printf '%s' "$games" | cut -f 1) ;;
        *) help="A: play    B: back"
            # goodluckOS's Confirm button option, which SDL's mapping already follows
            grep -qx confirm=b "$HOME/.config/puppy/settings" 2>/dev/null && help="B: play    A: back"
            game=$(printf '%s\n' "$games" |
                "$app/picker" "$app/fonts/PixelifySans.ttf" "Ren'Py" "$(tr_ "$help")" 2>> "$log") || exit 0 ;;
    esac
fi
{
    echo "game: $game"
    grep -h '^version *=' "$game/renpy/vc_version.py" 2>/dev/null
} >> "$log"

# Ren'Py carries an SDL2 with X11 and Wayland only: the console's own, with KMS, takes its place
export SDL_DYNAMIC_API=/usr/lib/libSDL2-2.0.so.0
# nogl/ has an empty libGL.so.1: Ren'Py asks for the library and takes nothing from it
export LD_LIBRARY_PATH="$app/nogl${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export RENPY_RENDERER=gles2 RENPY_PLATFORM=linux-armv7l RENPY_TOUCH_KEYBOARD=1
# Mesa's lima keeps the buffers a frame frees for 6 s with no limit, 250 MB of them here
export LIMA_DEBUG=${LIMA_DEBUG-nobocache}
# the engine's interface for small screens, which has bigger letters; pc keeps the menu's Quit
export RENPY_VARIANT="small pc"
export RENPY_PATH_TO_SAVES="$conf" RENPY_LOG_TO_STDOUT=1
cd "$app/sdk" && exec lib/py3-linux-armv7l/renpy "$game" >> "$log" 2>&1
