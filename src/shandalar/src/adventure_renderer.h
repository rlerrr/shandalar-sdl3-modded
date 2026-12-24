#pragma once

#include "facemaker/src/facemaker_types.h"

typedef struct SDL_Renderer SDL_Renderer;
typedef struct SDL_Texture SDL_Texture;

void adventure_renderer_set(SDL_Renderer *renderer);
void adventure_menu_load(EncodedImage *const sprites[4],
                         const uint32_t palette[256]);
void adventure_menu_clear(void);
int adventure_menu_place(int entry, int state, int x, int y, int size);
void adventure_menu_render(void);
