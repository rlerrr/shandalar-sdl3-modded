#pragma once

#include <SDL3/SDL_surface.h>

#include "facemaker/src/facemaker_types.h"

typedef struct SDL_Renderer SDL_Renderer;
struct DIBSurface;

void adventure_renderer_set(SDL_Renderer *renderer);
void adventure_menu_load(EncodedImage *const sprites[4],
                         const uint32_t palette[256]);
void adventure_menu_clear(void);
void adventure_menu_forget(int entry);
int adventure_menu_region(int entry, int state, const struct DIBSurface *page,
                          SDL_Rect src, SDL_Rect dst, int transparent);
// Surface constructors return owned pixels. Menu uploads borrow the surface.
void adventure_rgb_palette(const uint8_t *rgb, uint32_t palette[256]);
SDL_Surface *adventure_button_sprite(const EncodedImage *sprite, const uint32_t palette[256]);
SDL_Surface *adventure_page_region(const struct DIBSurface *page, SDL_Rect src,
                                   const uint32_t palette[256], int transparent);
int adventure_menu_button(int entry, int state, SDL_Surface *surface, SDL_Rect dst);
void adventure_menu_caret(int x, int y, int width, int color);
int adventure_menu_place(int entry, int state, int x, int y, int size);
int adventure_menu_select_row(int entry, int state);
int adventure_menu_cache_row(int entry, int state, const struct DIBSurface *page,
                             int x, int y, int width, int height);
// Only the opening menu retains the software layer across presentations.
void adventure_menu_invalidate(void);
void adventure_menu_device_reset(void);
int adventure_menu_frame_cached(void);
void adventure_menu_frame_uploaded(void);
void adventure_menu_render(void);

// Immediate SDL drawing on a borrowed top-down XRGB8888 target.
// A successful begin must be paired with end before accessing the pixels.
void adventure_canvas_reset(void);
int adventure_canvas_begin(void *pixels, int width, int height, int pitch,
                           const uint32_t palette[256], SDL_Rect clip);
int adventure_canvas_end(void);
SDL_Surface *adventure_canvas_capture(SDL_Rect area);
int adventure_canvas_store(const struct DIBSurface *page, SDL_Rect src, int x, int y);
int adventure_canvas_blit(SDL_Surface *source, SDL_Rect dst);
int adventure_canvas_fill(SDL_Rect rect, unsigned color);
int adventure_canvas_pen(int x, int y, int x2, int y2, COLORREF color);
int adventure_canvas_line(int x, int y, int x2, int y2, unsigned color);
int adventure_canvas_sprite(const EncodedImage *sprite, SDL_Rect dst);
// The snapshot belongs to the caller and survives host pumps between batches.
typedef struct AdventureReveal {
  SDL_Surface *image;
  int x, y, tile_w, tile_h;
  unsigned columns, count, drawn, cursor, mask;
} AdventureReveal;

int adventure_reveal_begin(AdventureReveal *reveal, const struct DIBSurface *page, SDL_Rect src,
                           int x, int y, int tile_w, int tile_h, unsigned seed);
int adventure_reveal_draw_to(AdventureReveal *reveal, unsigned target);
int adventure_canvas_copy(const struct DIBSurface *page, SDL_Rect src, int x, int y, int transparent);
typedef struct SDL_Texture SDL_Texture;
SDL_Texture *adventure_sprite_texture(SDL_Renderer *target, const EncodedImage *sprite,
                                      const uint32_t *palette, int opaque_raw);

// World pages store palette indices until the viewport reaches the screen.
int adventure_world_sprite(const struct DIBSurface *page, SDL_Rect clip, int x, int y,
                           const EncodedImage *sprite);
int adventure_world_copy(const struct DIBSurface *src, SDL_Rect area, const struct DIBSurface *dst, int x, int y);
void adventure_world_reset(void);

// A null destination selects the active screen canvas.
int adventure_page_scale(const struct DIBSurface *src, SDL_Rect area,
                         const struct DIBSurface *dst, SDL_Rect target);
int adventure_page_sprite_scaled(const struct DIBSurface *page, SDL_Rect clip,
                                 SDL_Rect target, const EncodedImage *sprite);

int adventure_page_line(const struct DIBSurface *page, int x1, int y1, int x2, int y2,
                        const uint32_t palette[256], COLORREF color);
int adventure_page_remap(const struct DIBSurface *page, SDL_Rect area, const uint8_t table[256]);
int adventure_page_fill(const struct DIBSurface *page, SDL_Rect area, unsigned color);
int adventure_page_tile(const struct DIBSurface *page, SDL_Rect area, const EncodedImage *sprite);
