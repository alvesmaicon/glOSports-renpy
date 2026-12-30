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

    # a mouse pointer in place of the selection: many screens are made for a mouse, and the selection can't reach all
    # their items. The right stick is the wheel
    for i in list(config.pad_bindings):
        if any(j.startswith("focus_") for j in config.pad_bindings[i]):
            del config.pad_bindings[i]
    for i, wheel in (("pad_righty_neg", "viewport_wheelup"), ("pad_righty_pos", "viewport_wheeldown")):
        config.pad_bindings[i] = config.pad_bindings["repeat_" + i] = [wheel]

    # a stick sends more of these than the engine has time for: it throws each one away, and draws nothing while any
    # is waiting
    def event(ev, before=renpy.display.controller.event):
        import pygame_sdl2 as pygame
        if ev.type == pygame.JOYAXISMOTION:
            pygame.event.get([pygame.JOYAXISMOTION])
        return before(ev)
    renpy.display.controller.event = event

    config.always_shown_screens.append("_goodluck_mouse")
    config.periodic_callbacks.append(_goodluck_pointer.check)

# The mouse pointer: the left stick and the d-pad move it, and A clicks.
init -1 python:
    import pygame_sdl2 as _goodluck_pygame

    class _GoodluckPointer(renpy.Displayable):
        pos = None
        told = None
        shown = False
        moved = 0
        held = None

        # 20 times a second. The pointer is there while the screen has something to click; over the text it goes away
        # 3 seconds after its last move, and A goes on to the next line
        def check(self):
            focus = renpy.display.focus
            now = renpy.display.core.get_time()
            if self.pos is None:
                self.pos = (config.screen_width / 2, config.screen_height / 2)
            moving = self.stick(now) != (0, 0)
            reading = (renpy.get_screen("say") and not renpy.get_screen("choice")) or all(f.x is None for f in focus.focus_list)
            shown = moving or not reading or (self.shown and now - self.moved < 3)
            if shown != self.shown or moving:
                if not self.shown:
                    self.moved = now
                self.shown = shown
                renpy.redraw(self, 0)
                if not shown:
                    self.told = None
                    focus.mouse_handler(None, -1, -1)
            if shown:
                # each move goes to every item on the screen, so not at each frame; and the engine drops some
                if self.pos != self.told:
                    self.told = self.pos
                    renpy.set_mouse_pos(*self.pos)
                focus.mouse_handler(None, *self.pos)

        # -1 to 1: the left stick is slow near the middle, the d-pad starts slowly
        def stick(self, now):
            for c in renpy.display.controller.controllers.values():
                x, y = c.get_axis(0) / 32768.0, c.get_axis(1) / 32768.0
                size = (x * x + y * y) ** .5
                if size > .25:
                    speed = min((size - .25) / .7, 1) ** 2 / size
                    return x * speed, y * speed
                # SDL's order: up, down, left, right
                up, down, left, right = [c.get_button(i) for i in (11, 12, 13, 14)]
                if up != down or left != right:
                    if self.held is None:
                        self.held = now
                    speed = min(.15 + (now - self.held) * .8, 1)
                    return (right - left) * speed, (down - up) * speed
            self.held = None
            return 0, 0

        def event(self, ev, x, y, st):
            if not self.shown:
                return
            names = getattr(ev, "eventnames", ())
            for name, kind in (("pad_a_press", _goodluck_pygame.MOUSEBUTTONDOWN), ("pad_a_release", _goodluck_pygame.MOUSEBUTTONUP)):
                if name in names:
                    # pygame's own position is that of the last move the game heard of
                    pos = renpy.display.draw.untranslate_point(*self.pos)
                    _goodluck_pygame.event.post(_goodluck_pygame.event.Event(kind, pos=pos, button=1))
                    raise renpy.IgnoreEvent()

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            if self.shown:
                now = renpy.display.core.get_time()
                dx, dy = self.stick(now)
                if (dx, dy) != (0, 0):
                    step = min(now - self.moved, .1) * config.screen_width * .6
                    self.pos = (min(max(self.pos[0] + dx * step, 0), config.screen_width - 1),
                                min(max(self.pos[1] + dy * step, 0), config.screen_height - 1))
                    self.moved = now
                    renpy.redraw(self, 0)
                px = max(config.screen_width / 640.0, 1)
                arrow = renpy.render(Transform("_goodluck_pointer.png", zoom=px / 3), width, height, st, at)
                rv.blit(arrow, (int(self.pos[0] - 2 * px), int(self.pos[1] - 2 * px)))
            return rv

    _goodluck_pointer = _GoodluckPointer()

screen _goodluck_mouse():
    zorder 100000
    add _goodluck_pointer
