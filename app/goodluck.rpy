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
