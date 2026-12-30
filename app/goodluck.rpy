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

    # outside ANGLE the engine hands each texture over in a buffer, which lima reads back with no cache: 0.85 s for one
    # of 1920 x 1080, with the game stopped, against 0.07
    def direct():
        renpy.display.draw.angle = True
    config.display_start_callbacks.append(direct)
    config.periodic_callbacks.append(_goodluck_shrink)

    # a game made on Windows can count on a font of the system: the engine's own in its place, not an error that ends it
    import renpy.text.font as fonts
    from renpy.loader import loadable
    def load_face(fn, shaper, before=fonts.load_face, missing=set()):
        if fn not in missing:
            try:
                return before(fn, shaper)
            except Exception:
                if loadable(fn.split("@", 1)[-1], directory="fonts"):
                    raise
                renpy.display.log.write("No font %s: DejaVu Sans in its place", fn)
                missing.add(fn)
        return before("DejaVuSans.ttf", shaper)
    fonts.load_face = load_face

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

    config.mouse_displayable = _goodluck_pointer
    _preferences.system_cursor = False
    config.periodic_callbacks.append(_goodluck_pointer.check)

    # each frame of a moving pointer drew the whole screen again
    def render_screen(root, width, height, before=renpy.display.render.render_screen):
        return _goodluck_pointer.over(before(root, width, height))
    renpy.display.render.render_screen = render_screen
    def draw_screen(self, *args, before=renpy.display.core.Interface.draw_screen):
        before(self, *args)
        # what the game's own screenshots are taken from
        self.surftree = _goodluck_pointer.screen
    renpy.display.core.Interface.draw_screen = draw_screen

# Images stay in the cache at the size they have on the screen: five of 1920 x 1080 filled it, and the menus decoded
# their background again at each page.
init -1 python:
    def _goodluck_shrink():
        draw, cache = renpy.display.draw, renpy.display.im.cache
        if draw.draw_per_virt > .8:
            return
        for ce in list(cache.cache.values()):
            w, h = ce.bounds[2:]
            texture = ce.texture
            # an SVG already has the screen's size, and its oversample tells it
            if w * h < 100000 or not getattr(texture, "loaded", False) or texture.texture_width != w or ce.what.get_oversample() < 1:
                continue
            whole = renpy.Render(w, h)
            whole.blit(texture, (0, 0))
            texture = draw.render_to_texture(whole, True)
            size = int(texture.texture_width * texture.texture_height * 1.34)
            with cache.lock:
                if cache.cache.get(ce.what) is ce:
                    cache.cache_size += size - ce.size()
                    ce.size = lambda size=size: size
                    ce.texture = texture

# The mouse pointer: the left stick and the d-pad move it, and A clicks.
init -1 python:
    import pygame_sdl2 as _goodluck_pygame

    class _GoodluckPointer(renpy.Displayable):
        pos = None
        told = None
        shown = False
        moved = 0
        held = None
        arrow = screen = picture = None
        still = False
        rest = ()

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

        # while only the pointer changes, the rest is a picture taken once: two things to draw, not the 190 of a page
        # of settings. One that changes at each frame is drawn as always
        def over(self, screen):
            w, h = screen.get_size()
            rest = [c[:3] for c in screen.children[:-1]]
            still, was = rest == self.rest, self.still
            self.screen, self.rest, self.still = screen, rest, still
            if not self.shown or not (still or was) or screen.children[-1][0] is not self.arrow or not renpy.display.render.models:
                self.picture = None
                return screen
            if not still or not self.picture:
                whole = renpy.Render(w, h)
                for source, x, y in rest:
                    whole.blit(source, (x, y))
                renpy.display.draw.load_all_textures(whole)
                self.picture = renpy.display.draw.render_to_texture(whole, True, {"mipmap": False})
            rv = renpy.Render(w, h)
            rv.blit(self.picture, (0, 0))
            rv.blit(self.arrow, screen.children[-1][1:3])
            return rv

        def render(self, width, height, st, at):
            rv = self.arrow = renpy.Render(width, height)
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
