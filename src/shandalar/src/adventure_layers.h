#pragma once

#include "adventure_renderer.h"
#include "drawcardlib/src/pic.h"

void adventure_layers_reset(void);
bool adventure_original_palette(const char *path, RpBitsPalettePacket *palette);
void adventure_layer_forget(const DIBSurface *page);
SDL_Surface *adventure_text_layer(const void *bits, uint8_t *marker);
SDL_Surface *adventure_layer(const DIBSurface *page);
void adventure_layer_key_swatches(const DIBSurface *page, int width, int height);
int adventure_layer_put(const DIBSurface *page, int x, int y, SDL_Surface *image);
int adventure_layer_has_art(const DIBSurface *page, SDL_Rect area);
int adventure_layer_draw(const DIBSurface *page, SDL_Rect clip, SDL_Rect target,
                         SDL_Surface *sprite, const uint32_t palette[256]);
void adventure_layer_clear(const DIBSurface *page, SDL_Rect rect);
void adventure_layer_copy(const DIBSurface *src, SDL_Rect area, const DIBSurface *dst, SDL_Rect target);
void adventure_layer_tint(const DIBSurface *page, SDL_Rect area, unsigned tint);
void adventure_sprite_attach(const EncodedImage *sprite, const void *owner, SDL_Surface *image);
void adventure_sprite_release(const void *owner);
SDL_Surface *adventure_sprite_image(const EncodedImage *sprite);

// Artwork stays in an ARGB layer while legacy text and graphics continue
// writing indices. This byte alone never denotes a replacement pixel.
enum { ART_INDEX = 253 };
