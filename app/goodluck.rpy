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

    # the left stick is a mouse, for the screens made for one
    for i in ("pad_leftx_neg", "pad_leftx_pos", "pad_lefty_neg", "pad_lefty_pos"):
        config.pad_bindings.pop(i, None)
        config.pad_bindings.pop("repeat_" + i, None)

    # a stick sends more of these than the engine has time for: it throws each one away, and draws nothing while any
    # is waiting
    def event(ev, before=renpy.display.controller.event):
        import pygame_sdl2 as pygame
        if ev.type == pygame.JOYAXISMOTION:
            pygame.event.get([pygame.JOYAXISMOTION])
        return before(ev)
    renpy.display.controller.event = event

    config.always_shown_screens.append("_goodluck_focus")
    config.periodic_callbacks.append(_goodluck_focus.check)

# A frame around the selected item: games show it with a colour of the text, made for a mouse and a big screen.
init -1 python:
    import pygame_sdl2 as _goodluck_pygame

    class _GoodluckFocus(renpy.Displayable):
        box = None
        last = (0, 0)

        # 20 times a second: follow the focus, and in a menu never leave it empty: a new page starts at the item
        # nearest to the last one, a menu at the top left
        def check(self):
            focus = renpy.display.focus
            _goodluck_pointer.check()
            pointer = _goodluck_pointer.pos
            if pointer is not None:
                # the engine drops some of the mouse's moves
                focus.mouse_handler(None, *pointer)
            elif not (main_menu or _menu or renpy.get_screen(["choice", "confirm"])):
                self.last = (0, 0)
            elif focus.get_focused() is None:
                items = [f for f in focus.focus_list if f.x is not None]
                if items:
                    lx, ly = self.last
                    focus.change_focus(min(items, key=lambda f: abs(f.x - lx) + abs(f.y - ly)), True)
            x, y, w, h = renpy.focus_coordinates()
            box = None
            # some games' items reach the corner of the screen: the pointer shows where it is by itself
            limit = .9 if pointer is None else .6
            if x is not None and w * h < config.screen_width * config.screen_height * limit:
                box = (int(x), int(y), int(w), int(h), focus.get_grab() is not None)
                self.last = (x, y)
            if box != self.box:
                self.box = box
                renpy.redraw(self, 0)

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if self.box is None:
                return rv
            px = max(config.screen_width / 640.0, 1)
            x, y, w, h, grabbed = self.box
            # a slider that A took hold of is green until A lets it go
            colour = "#6f6" if grabbed else "#ffd21f"
            for out, thick, c in ((5, 5, "#000"), (4, 3, colour)):
                l, t = max(x - out * px, 0), max(y - out * px, 0)
                r, b = min(x + w + out * px, width), min(y + h + out * px, height)
                e = thick * px
                for bx, by, bw, bh in ((l, t, r - l, e), (l, b - e, r - l, e), (l, t, e, b - t), (r - e, t, e, b - t)):
                    rv.blit(renpy.render(Solid(c, xysize=(int(bw), int(bh))), width, height, st, at), (int(bx), int(by)))
            return rv

    # A mouse pointer: the left stick moves it and A clicks, until the d-pad takes over again.
    class _GoodluckPointer(renpy.Displayable):
        pos = None
        told = None
        moved = 0

        # 20 times a second: the pointer shows up, and the game hears of its moves (each one goes to every item)
        def check(self):
            if self.stick() != (0, 0):
                if self.pos is None:
                    x, y, w, h = renpy.focus_coordinates()
                    self.pos = (config.screen_width / 2, config.screen_height / 2) if x is None else (x + w / 2, y + h / 2)
                    self.moved = renpy.display.core.get_time()
                renpy.redraw(self, 0)
            if self.pos != self.told:
                self.told = self.pos
                if self.pos is not None:
                    renpy.set_mouse_pos(*self.pos)

        # the left stick, -1 to 1, slow near the middle
        def stick(self):
            for c in renpy.display.controller.controllers.values():
                x, y = c.get_axis(0) / 32768.0, c.get_axis(1) / 32768.0
                size = (x * x + y * y) ** .5
                if size > .25:
                    speed = min((size - .25) / .7, 1) ** 2 / size
                    return x * speed, y * speed
            return 0, 0

        def move(self):
            now = renpy.display.core.get_time()
            step = min(now - self.moved, .1) * config.screen_width * .6
            self.moved = now
            dx, dy = self.stick()
            if (dx, dy) != (0, 0):
                self.pos = (min(max(self.pos[0] + dx * step, 0), config.screen_width - 1),
                            min(max(self.pos[1] + dy * step, 0), config.screen_height - 1))
                renpy.redraw(self, 0)

        def event(self, ev, x, y, st):
            names = getattr(ev, "eventnames", ())
            if self.pos is None or not names:
                return
            if any(i.startswith("pad_dp") and i.endswith("_press") for i in names):
                self.pos = None
                renpy.redraw(self, 0)
                return
            for name, kind in (("pad_a_press", _goodluck_pygame.MOUSEBUTTONDOWN), ("pad_a_release", _goodluck_pygame.MOUSEBUTTONUP)):
                if name in names:
                    self.check()
                    _goodluck_pygame.event.post(_goodluck_pygame.event.Event(kind, pos=_goodluck_pygame.mouse.get_pos(), button=1))
                    raise renpy.IgnoreEvent()

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if self.pos is not None:
                self.move()
                px = max(config.screen_width / 640.0, 1)
                arrow = renpy.render(Transform("_goodluck_pointer.png", zoom=px / 3), width, height, st, at)
                rv.blit(arrow, (int(self.pos[0] - 2 * px), int(self.pos[1] - 2 * px)))
            return rv

    _goodluck_focus = _GoodluckFocus()
    _goodluck_pointer = _GoodluckPointer()

screen _goodluck_focus():
    zorder 100000
    add _goodluck_focus
    add _goodluck_pointer
