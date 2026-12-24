#include <SDL3/SDL.h>
#include <stddef.h>
#include "adventure_renderer.h"

static SDL_Renderer *renderer;
/* One texture per state, shared by all four entries until the menu closes. */
typedef struct AdventureMenuSprites {
  bool active;
  bool frame_cached;
  SDL_Texture *textures[4];
  struct {
    SDL_Texture *texture;
    int x, y, size;
  } entries[4];
} AdventureMenuSprites;

static AdventureMenuSprites menu;

void adventure_menu_clear(void)
{
  for (int i = 0; i < 4; ++i)
    if (menu.textures[i])
      SDL_DestroyTexture(menu.textures[i]);
  SDL_zero(menu);
}

void adventure_renderer_set(SDL_Renderer *next)
{
  adventure_menu_clear();
  renderer = next;
}

/* Match page 1 transparency: even a raw span skips palette index zero.
 * Empty rows and pixels outside a span remain transparent. */
static SDL_Texture *upload_sprite(const EncodedImage *sprite, const uint32_t *palette)
{
  if (!sprite || sprite->total_size < (int)offsetof(EncodedImage, spans) ||
      sprite->width <= 0 || sprite->height <= 0 ||
      sprite->first_row < 0 || sprite->row_count < 0 ||
      sprite->first_row + sprite->row_count > sprite->height)
    return NULL;

  SDL_Surface *surface = SDL_CreateSurface(sprite->width, sprite->height, SDL_PIXELFORMAT_ARGB8888);
  if (!surface)
    return NULL;
  SDL_Texture *texture = NULL;
  const unsigned char *p = sprite->spans;
  const unsigned char *end = (const unsigned char *)sprite + sprite->total_size;
  SDL_memset(surface->pixels, 0, surface->pitch * (size_t)surface->h);
  for (int row = 0; row < sprite->row_count; ++row)
  {
    if (p == end)
      goto done;
    int x = *p++;
    if (x == 0xff)
      continue;
    if (p == end)
      goto done;
    int length = *p++;
    if (length == 0xfe)
    {
      if (p == end)
        goto done;
      length = *p++;
    }
    if (x + length > surface->w || length > end - p)
      goto done;
    uint32_t *dst = (uint32_t *)((unsigned char *)surface->pixels +
                                 (sprite->first_row + row) * surface->pitch);
    for (int i = 0; i < length; ++i)
    {
      unsigned index = *p++;
      if (index)
        dst[x + i] = palette[index];
    }
  }
  texture = SDL_CreateTextureFromSurface(renderer, surface);
  if (texture && (!SDL_SetTextureScaleMode(texture, SDL_SCALEMODE_NEAREST) ||
                  !SDL_SetTextureBlendMode(texture, SDL_BLENDMODE_BLEND)))
  {
    SDL_DestroyTexture(texture);
    texture = NULL;
  }
done:
  SDL_DestroySurface(surface);
  return texture;
}

void adventure_menu_load(EncodedImage *const sprites[4],
                         const uint32_t palette[256])
{
  adventure_menu_clear();
  if (!renderer || !palette)
    return;
  menu.active = true;
  for (int i = 0; i < 4; ++i)
    menu.textures[i] = upload_sprite(sprites[i], palette);
}

int adventure_menu_place(int entry, int state, int x, int y, int size)
{
  if ((unsigned)entry >= 4 || (unsigned)state >= 4)
    return 0;
  menu.entries[entry].texture = menu.textures[state];
  menu.entries[entry].x = x;
  menu.entries[entry].y = y;
  menu.entries[entry].size = size;
  return menu.textures[state] != NULL;
}

void adventure_menu_invalidate(void)
{
  menu.frame_cached = false;
}

int adventure_menu_frame_cached(void)
{
  return menu.frame_cached;
}

void adventure_menu_frame_uploaded(void)
{
  menu.frame_cached = menu.active;
}

void adventure_menu_render(void)
{
  for (int i = 0; i < 4; ++i)
  {
    if (!menu.entries[i].texture)
      continue;
    float size = (float)menu.entries[i].size;
    SDL_FRect dst = {(float)menu.entries[i].x, (float)menu.entries[i].y, size, size};
    SDL_RenderTexture(renderer, menu.entries[i].texture, NULL, &dst);
  }
}
