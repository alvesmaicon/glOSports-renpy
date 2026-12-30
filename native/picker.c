// The list of the player's games, on the setup screen's sky. It reads "<path>\t<name>" lines and prints the path of
// the one chosen with A; B leaves with nothing (exit 1). Up and down move, left and right jump a page.
//   printf '/a\tA game\n' | picker <font.ttf> <title> <help>       PICKER_SHOT=<bmp> saves the first frame and ends
#include <SDL2/SDL.h>
#include <SDL2/SDL_ttf.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 640
#define H 480
#define MAXG 512
#define ROWS 9
#define ROW_H 34
#define TOP 96

typedef struct { char path[512], name[128]; } Game;

static Game games[MAXG];
static int ngames, sel, first;
static TTF_Font *big, *mid, *small;
static SDL_Renderer *ren;

static void read_games(void)
{
    char buf[700];
    while (ngames < MAXG && fgets(buf, sizeof buf, stdin)) {
        buf[strcspn(buf, "\r\n")] = 0;
        char *tab = strchr(buf, '\t');
        if (!tab)
            continue;
        *tab = 0;
        snprintf(games[ngames].path, sizeof games[0].path, "%s", buf);
        snprintf(games[ngames++].name, sizeof games[0].name, "%s", tab + 1);
    }
}

// text at x (centred, x < 0), cut at wide px, with a shadow when asked
static void text(TTF_Font *f, const char *s, int x, int y, SDL_Color c, int wide, int shadow)
{
    static const SDL_Color shade = {20, 30, 50, 255};
    for (int pass = shadow ? 0 : 1; pass < 2; pass++) {
        SDL_Surface *sf = TTF_RenderUTF8_Blended(f, s, pass ? c : shade);
        if (!sf)
            return;
        int w = sf->w > wide ? wide : sf->w, off = pass ? 0 : 2;
        SDL_Rect from = {0, 0, w, sf->h}, to = {(x < 0 ? (W - w) / 2 : x) + off, y + off, w, sf->h};
        SDL_Texture *t = SDL_CreateTextureFromSurface(ren, sf);
        SDL_RenderCopy(ren, t, &from, &to);
        SDL_DestroyTexture(t);
        SDL_FreeSurface(sf);
    }
}

static void draw(const char *title, const char *help)
{
    static const SDL_Color white = {255, 255, 255, 255}, dark = {16, 28, 52, 255};
    for (int y = 0; y < H; y++) {
        float t = (float)y / (H - 1);
        SDL_SetRenderDrawColor(ren, 64 + t * 62, 120 + t * 66, 222 + t * 20, 255);
        SDL_RenderDrawLine(ren, 0, y, W, y);
    }
    text(big, title, -1, 28, white, W - 56, 1);
    SDL_SetRenderDrawBlendMode(ren, SDL_BLENDMODE_BLEND);
    SDL_SetRenderDrawColor(ren, 16, 28, 52, 150);
    SDL_Rect box = {28, TOP - 12, W - 56, ROWS * ROW_H + 24};
    SDL_RenderFillRect(ren, &box);
    if (sel < first)
        first = sel;
    if (sel >= first + ROWS)
        first = sel - ROWS + 1;
    for (int i = first; i < ngames && i < first + ROWS; i++) {
        SDL_Rect row = {36, TOP + (i - first) * ROW_H, W - 80, ROW_H};
        if (i == sel) {
            SDL_SetRenderDrawColor(ren, 255, 214, 96, 255);
            SDL_RenderFillRect(ren, &row);
        }
        text(mid, games[i].name, 48, row.y + 3, i == sel ? dark : white, W - 108, i != sel);
    }
    if (ngames > ROWS) { // where the view is in the list
        SDL_Rect bar = {W - 38, TOP + ROWS * ROW_H * first / ngames, 4, ROWS * ROW_H * ROWS / ngames};
        SDL_SetRenderDrawColor(ren, 226, 234, 246, 160);
        SDL_RenderFillRect(ren, &bar);
    }
    text(small, help, -1, H - 42, white, W - 56, 1);
    SDL_RenderPresent(ren);
}

static int clamp(int v) { return v < 0 ? 0 : v >= ngames ? ngames - 1 : v; }

int main(int argc, char **argv)
{
    read_games();
    if (argc < 4 || !ngames || SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER) != 0 || TTF_Init() != 0 ||
            !(big = TTF_OpenFont(argv[1], 40)) || !(mid = TTF_OpenFont(argv[1], 24)) ||
            !(small = TTF_OpenFont(argv[1], 18))) {
        fprintf(stderr, "picker: %d games, %s\n", ngames, SDL_GetError());
        return 2;
    }
    SDL_Window *win = SDL_CreateWindow("Ren'Py", SDL_WINDOWPOS_UNDEFINED, SDL_WINDOWPOS_UNDEFINED, W, H,
                                       SDL_WINDOW_FULLSCREEN);
    ren = win ? SDL_CreateRenderer(win, -1, SDL_RENDERER_PRESENTVSYNC) : NULL;
    if (!ren) {
        fprintf(stderr, "picker: no screen: %s\n", SDL_GetError());
        return 2;
    }
    SDL_RenderSetLogicalSize(ren, W, H);
    SDL_ShowCursor(SDL_DISABLE);
    for (int i = 0; i < SDL_NumJoysticks(); i++)
        if (SDL_IsGameController(i))
            SDL_GameControllerOpen(i);

    const char *shot = getenv("PICKER_SHOT");
    int done = 0, held = 0, stick = 0;
    int changed = 2; // KMS makes the surface again at the first swap, and that frame is lost
    Uint32 next = 0;
    while (!done) {
        SDL_Event e;
        int move = 0;
        if (SDL_WaitEventTimeout(&e, held || changed ? 15 : 500))
            do {
                if (e.type == SDL_QUIT)
                    done = -1;
                else if (e.type == SDL_CONTROLLERBUTTONDOWN) {
                    switch (e.cbutton.button) {
                    case SDL_CONTROLLER_BUTTON_DPAD_UP: move = held = -1; break;
                    case SDL_CONTROLLER_BUTTON_DPAD_DOWN: move = held = 1; break;
                    case SDL_CONTROLLER_BUTTON_DPAD_LEFT: case SDL_CONTROLLER_BUTTON_LEFTSHOULDER: move = held = -ROWS; break;
                    case SDL_CONTROLLER_BUTTON_DPAD_RIGHT: case SDL_CONTROLLER_BUTTON_RIGHTSHOULDER: move = held = ROWS; break;
                    case SDL_CONTROLLER_BUTTON_A: case SDL_CONTROLLER_BUTTON_START: done = 1; break;
                    case SDL_CONTROLLER_BUTTON_B: done = -1; break;
                    }
                } else if (e.type == SDL_CONTROLLERBUTTONUP) {
                    held = 0;
                } else if (e.type == SDL_CONTROLLERAXISMOTION && e.caxis.axis == SDL_CONTROLLER_AXIS_LEFTY) {
                    int now = e.caxis.value > 16000 ? 1 : e.caxis.value < -16000 ? -1 : 0;
                    if (now != stick)
                        move = held = stick = now;
                } else if (e.type == SDL_KEYDOWN) {
                    switch (e.key.keysym.sym) {
                    case SDLK_UP: move = -1; break;
                    case SDLK_DOWN: move = 1; break;
                    case SDLK_RETURN: done = 1; break;
                    case SDLK_ESCAPE: done = -1; break;
                    }
                }
            } while (SDL_PollEvent(&e));
        if (move)
            next = SDL_GetTicks() + 350;
        else if (held && SDL_GetTicks() >= next) {
            move = held;
            next = SDL_GetTicks() + 80;
        }
        if (move) {
            sel = clamp(sel + move);
            changed = changed ? changed : 1;
        }
        if (changed) {
            draw(argv[2], argv[3]);
            changed--;
        }
        if (shot) {
            SDL_Surface *s = SDL_CreateRGBSurfaceWithFormat(0, W, H, 32, SDL_PIXELFORMAT_ARGB8888);
            draw(argv[2], argv[3]);
            if (SDL_RenderReadPixels(ren, NULL, SDL_PIXELFORMAT_ARGB8888, s->pixels, s->pitch) == 0)
                SDL_SaveBMP(s, shot);
            done = 1;
        }
    }
    SDL_Quit();
    if (done < 0)
        return 1;
    puts(games[sel].path);
    return 0;
}
