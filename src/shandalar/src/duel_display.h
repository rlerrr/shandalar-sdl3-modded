/*
 * How a duel takes the screen, in Magic Duel and in the adventure.
 */
#ifndef SHANDALAR_DUEL_DISPLAY_H
#define SHANDALAR_DUEL_DISPLAY_H

#include <SDL3/SDL.h>

#ifdef __cplusplus
extern "C" {
#endif

SDL_Window *shandalar_host_sdl_window(void);
SDL_Renderer *shandalar_host_sdl_renderer(void);

/* Magic Duel, once: its menus are width x height, and a duel may be wider. */
void shandalar_duel_display_start(SDL_Window *window, int width, int height);
/* The adventure, once: its own screens stay as they are, and the duels get the
 * settings screen, sharper drawing, the whole screen and Manalink's cards. */
void shandalar_adventure_display_start(void);
/* Forget either, for what runs next in the same process. */
void shandalar_duel_display_stop(void);

/* The width a duel can take, or 0 when that is no wider than its screen. */
int shandalar_host_wide_duel_width(void);
/* The setting changed during a duel. */
void shandalar_host_apply_duel_screen(void);
/* Around a change that lays the duel out again: note where the hands are, and
 * put them back in the same place against the board's edges. */
void shandalar_host_remember_hands(void);
void shandalar_host_restore_hands(void);

/* The settings screen (settings_ui.cpp). */
void shandalar_settings_ui_install(int in_adventure);
void shandalar_settings_ui_remove(void);
void shandalar_settings_duel_ended(void);

#ifdef __cplusplus
}
#endif

#endif
