#include <SDL3/SDL.h>
#include <stddef.h>
#include "adventure_renderer.h"
#include "drawcardlib/src/pic.h"

static SDL_Renderer *renderer;
// The largest screen has ten save slots and a cancel button.
enum { MENU_ENTRIES = 11, MENU_STATES = 4 };

typedef struct MenuRegion {
  SDL_Texture *texture;
  SDL_FRect bounds;
} MenuRegion;

static struct {
  bool active;
  bool frame_cached;
  uint32_t palette[256];
  SDL_Texture *textures[MENU_STATES];
  struct {
    SDL_Texture *texture;
    int x, y, size;
    MenuRegion states[MENU_STATES];
    MenuRegion *row;
  } entries[MENU_ENTRIES];
  SDL_FRect caret;
  uint32_t caret_color;
} menu;

void adventure_menu_forget(int entry)
{
  if ((unsigned)entry >= MENU_ENTRIES)
    return;
  for (int i = 0; i < MENU_STATES; ++i)
    if (menu.entries[entry].states[i].texture)
      SDL_DestroyTexture(menu.entries[entry].states[i].texture);
  SDL_zero(menu.entries[entry]);
}

void adventure_menu_clear(void)
{
  for (int i = 0; i < MENU_ENTRIES; ++i)
    adventure_menu_forget(i);
  for (int i = 0; i < MENU_STATES; ++i)
    if (menu.textures[i])
      SDL_DestroyTexture(menu.textures[i]);
  SDL_zero(menu);
}

void adventure_renderer_set(SDL_Renderer *next)
{
  adventure_canvas_reset();
  adventure_menu_clear();
  renderer = next;
}

// Raw runs on the primary page copy index zero. Offscreen icons skip it.
SDL_Texture *adventure_sprite_texture(SDL_Renderer *target, const EncodedImage *sprite,
                                      const uint32_t *palette, int opaque_raw)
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
    int raw = length == 0xfe;
    if (raw)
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
      if (index || (raw && opaque_raw))
        dst[x + i] = palette[index];
    }
  }
  texture = SDL_CreateTextureFromSurface(target, surface);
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
  SDL_memcpy(menu.palette, palette, sizeof(menu.palette));
  if (sprites)
    for (int i = 0; i < MENU_STATES; ++i)
      menu.textures[i] = adventure_sprite_texture(renderer, sprites[i], palette, 0);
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

static int valid_slot(int entry, int state)
{
  return menu.active && (unsigned)entry < MENU_ENTRIES && (unsigned)state < MENU_STATES;
}

int adventure_menu_select_row(int entry, int state)
{
  if (!valid_slot(entry, state))
    return 0;
  MenuRegion *row = &menu.entries[entry].states[state];
  menu.entries[entry].row = row->texture ? row : NULL;
  return row->texture != NULL;
}

static int store_region(int entry, int state, SDL_Surface *surface, SDL_Rect dst, int transparent)
{
  SDL_Texture *texture = SDL_CreateTextureFromSurface(renderer, surface);
  SDL_DestroySurface(surface);
  if (!texture)
    return 0;
  if (!SDL_SetTextureScaleMode(texture, SDL_SCALEMODE_NEAREST) ||
      !SDL_SetTextureBlendMode(texture, transparent ? SDL_BLENDMODE_BLEND : SDL_BLENDMODE_NONE))
  {
    SDL_DestroyTexture(texture);
    return 0;
  }
  MenuRegion *row = &menu.entries[entry].states[state];
  row->texture = texture;
  SDL_RectToFRect(&dst, &row->bounds);
  menu.entries[entry].row = row;
  return 1;
}

int adventure_menu_region(int entry, int state, const DIBSurface *page,
                          SDL_Rect src, SDL_Rect dst, int transparent)
{
  if (!valid_slot(entry, state))
    return 0;
  if (adventure_menu_select_row(entry, state))
    return 1;
  if (!page || !page->pBits || page->bitsPerPixel != 8 ||
      src.x < 0 || src.y < 0 || src.w <= 0 || src.h <= 0 ||
      src.x > page->width - src.w || src.y > page->height - src.h)
    return 0;
  SDL_Surface *surface = SDL_CreateSurface(src.w, src.h, SDL_PIXELFORMAT_ARGB8888);
  if (!surface)
    return 0;
  const int stride = page->width + page->rowPadding;
  for (int i = 0; i < src.h; ++i)
  {
    const uint8_t *line = (const uint8_t *)page->pBits + (src.y + i) * stride + src.x;
    uint32_t *pixels = (uint32_t *)((uint8_t *)surface->pixels + i * surface->pitch);
    for (int j = 0; j < src.w; ++j)
      pixels[j] = transparent && !line[j] ? 0 : menu.palette[line[j]];
  }
  return store_region(entry, state, surface, dst, transparent);
}

int adventure_menu_cache_row(int entry, int state, const DIBSurface *page,
                             int x, int y, int width, int height)
{
  SDL_Rect bounds = {x, y, width, height};
  return adventure_menu_region(entry, state, page, bounds, bounds, 0);
}

int adventure_menu_button(int entry, int state, const COLORREF *colors,
                          int width, int height, SDL_Rect dst)
{
  if (!valid_slot(entry, state))
    return 0;
  if (adventure_menu_select_row(entry, state))
    return 1;
  if (!colors)
    return 0;
  SDL_Surface *surface = SDL_CreateSurface(width, height, SDL_PIXELFORMAT_ARGB8888);
  if (!surface)
    return 0;
  for (int y = 0; y < height; ++y)
  {
    uint32_t *pixels = (uint32_t *)((uint8_t *)surface->pixels + y * surface->pitch);
    for (int x = 0; x < width; ++x)
    {
      COLORREF c = colors[y * width + x];
      pixels[x] = c == (COLORREF)-1 ? 0 : 0xff000000u | ((c & 255) << 16) |
                                            (c & 0xff00) | ((c >> 16) & 255);
    }
  }
  return store_region(entry, state, surface, dst, 1);
}

void adventure_menu_caret(int x, int y, int width, int color)
{
  menu.caret = (SDL_FRect){(float)x, (float)y, (float)width, 2};
  menu.caret_color = menu.palette[color];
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
  for (int i = 0; i < MENU_ENTRIES; ++i)
  {
    const MenuRegion *row = menu.entries[i].row;
    if (row)
      SDL_RenderTexture(renderer, row->texture, NULL, &row->bounds);
    if (!menu.entries[i].texture)
      continue;
    float size = (float)menu.entries[i].size;
    SDL_FRect dst = {(float)menu.entries[i].x, (float)menu.entries[i].y, size, size};
    SDL_RenderTexture(renderer, menu.entries[i].texture, NULL, &dst);
  }
  if (menu.caret.w > 0)
  {
    uint32_t c = menu.caret_color;
    SDL_SetRenderDrawColor(renderer, (c >> 16) & 255, (c >> 8) & 255, c & 255, 255);
    SDL_RenderFillRect(renderer, &menu.caret);
  }
}
