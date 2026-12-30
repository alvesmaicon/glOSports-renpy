# goodluckOS's settings for every game, after the game's own (build.sh puts this in renpy/common).
init 1900 python hide:
    # the default is 400 MB of decoded images, and the console has 512 MB in all
    config.image_cache_size = None
    config.image_cache_size_mb = min(config.image_cache_size_mb or 48, 48)
    config.cache_surfaces = False

    # the off-screen buffer has this size (64 MB at the default 4096 x 4096), or the game's own when that is larger
    config.max_texture_size = (1024, 1024)
    config.fbo_size = config.max_texture_size

    # the engine asks for GLES 3 and the Mali-400 has GLES 2, which is all that its shaders use
    def gles2(before=config.gl_set_attributes):
        import pygame_sdl2 as pygame
        if before is not None:
            before()
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 2)
    config.gl_set_attributes = gles2

    # there is no window manager
    _preferences.fullscreen = True

    # the small buttons under the dialogue take the d-pad's focus, and then A presses them: R2 skips, B has the rest
    if "quick_menu" in config.overlay_screens:
        config.overlay_screens.remove("quick_menu")
    config.pad_bindings["pad_righttrigger_pos"] = ["toggle_skip"]

    config.always_shown_screens.append("_goodluck_focus")
    config.periodic_callbacks.append(_goodluck_focus.check)

# A frame around the selected item: games show it with a colour of the text, made for a mouse and a big screen.
init -1 python:
    class _GoodluckFocus(renpy.Displayable):
        box = None
        last = (0, 0)

        # 20 times a second: follow the focus, and in a menu never leave it empty: a new page starts at the item
        # nearest to the last one, a menu at the top left
        def check(self):
            focus = renpy.display.focus
            if not (main_menu or _menu or renpy.get_screen(["choice", "confirm"])):
                self.last = (0, 0)
            elif focus.get_focused() is None:
                items = [f for f in focus.focus_list if f.x is not None]
                if items:
                    lx, ly = self.last
                    focus.change_focus(min(items, key=lambda f: abs(f.x - lx) + abs(f.y - ly)), True)
            x, y, w, h = renpy.focus_coordinates()
            box = None
            if x is not None and w * h < config.screen_width * config.screen_height * .6:
                box = (int(x), int(y), int(w), int(h), focus.get_grab() is not None)
                self.last = (x, y)
            if box != self.box:
                self.box = box
                renpy.redraw(self, 0)

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if self.box is None:
                return rv
            x, y, w, h, grabbed = self.box
            px = max(config.screen_width / 640.0, 1)
            # a slider that A took hold of is green until A lets it go
            colour = "#6f6" if grabbed else "#ffd21f"
            for out, thick, c in ((5, 5, "#000"), (4, 3, colour)):
                l, t = max(x - out * px, 0), max(y - out * px, 0)
                r, b = min(x + w + out * px, width), min(y + h + out * px, height)
                e = thick * px
                for bx, by, bw, bh in ((l, t, r - l, e), (l, b - e, r - l, e), (l, t, e, b - t), (r - e, t, e, b - t)):
                    rv.blit(renpy.render(Solid(c, xysize=(int(bw), int(bh))), width, height, st, at), (int(bx), int(by)))
            return rv

    _goodluck_focus = _GoodluckFocus()

screen _goodluck_focus():
    zorder 100000
    add _goodluck_focus
