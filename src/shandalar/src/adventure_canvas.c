#include <SDL3/SDL.h>
#include "adventure_renderer.h"
#include "drawcardlib/src/pic.h"

// Adventure dialogs and effects read page zero between HUD draws. Wrap its
// existing pixels and finish each batch before legacy drawing resumes.
enum { SPRITE_CACHE_SIZE = 64 };
static struct {
  SDL_Surface *screen;
  SDL_Renderer *renderer;
  uint32_t palette[256];
  struct {
    EncodedImage *data;
    SDL_Texture *texture;
  } sprites[SPRITE_CACHE_SIZE];
  int next;
} canvas;

static void clear_sprites(void)
{
  for (int i = 0; i < SPRITE_CACHE_SIZE; ++i)
  {
    if (canvas.sprites[i].texture)
      SDL_DestroyTexture(canvas.sprites[i].texture);
    SDL_free(canvas.sprites[i].data);
  }
  SDL_zero(canvas.sprites);
  canvas.next = 0;
}

void adventure_canvas_reset(void)
{
  clear_sprites();
  if (canvas.renderer)
    SDL_DestroyRenderer(canvas.renderer);
  SDL_DestroySurface(canvas.screen);
  SDL_zero(canvas);
}

int adventure_canvas_begin(void *pixels, int width, int height, int pitch,
                           const uint32_t palette[256], SDL_Rect clip)
{
  if (!pixels || !palette || width <= 0 || height <= 0 || pitch < width * 4)
    return 0;
  if (!canvas.screen || canvas.screen->pixels != pixels || canvas.screen->w != width ||
      canvas.screen->h != height || canvas.screen->pitch != pitch)
  {
    adventure_canvas_reset();
    canvas.screen = SDL_CreateSurfaceFrom(width, height, SDL_PIXELFORMAT_XRGB8888, pixels, pitch);
    if (!canvas.screen)
      return 0;
    canvas.renderer = SDL_CreateSoftwareRenderer(canvas.screen);
    if (!canvas.renderer)
    {
      adventure_canvas_reset();
      return 0;
    }
  }
  if (SDL_memcmp(canvas.palette, palette, sizeof(canvas.palette)))
  {
    clear_sprites();
    SDL_memcpy(canvas.palette, palette, sizeof(canvas.palette));
  }
  return SDL_SetRenderClipRect(canvas.renderer, &clip);
}

int adventure_canvas_end(void)
{
  return SDL_FlushRenderer(canvas.renderer);
}

static bool set_color(unsigned index)
{
  if (index >= 256)
    return false;
  uint32_t rgb = canvas.palette[index];
  return SDL_SetRenderDrawColor(canvas.renderer, (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255, 255);
}

int adventure_canvas_line(int x, int y, int x2, int y2, unsigned color)
{
  return set_color(color) && SDL_RenderLine(canvas.renderer, (float)x, (float)y, (float)x2, (float)y2);
}

int adventure_canvas_fill(SDL_Rect rect, unsigned color)
{
  if (rect.w <= 0 || rect.h <= 0)
    return 1;
  if (rect.h == 1)
    return adventure_canvas_line(rect.x, rect.y, rect.x + rect.w - 1, rect.y, color);
  if (rect.w == 1)
    return adventure_canvas_line(rect.x, rect.y, rect.x, rect.y + rect.h - 1, color);
  SDL_FRect bounds;
  SDL_RectToFRect(&rect, &bounds);
  return set_color(color) && SDL_RenderFillRect(canvas.renderer, &bounds);
}

static SDL_Texture *cached_sprite(const EncodedImage *sprite)
{
  if (!sprite || sprite->total_size < (int)offsetof(EncodedImage, spans))
    return NULL;

  // Sprite banks can be replaced at the same address after a game load.
  for (int i = 0; i < SPRITE_CACHE_SIZE; ++i)
  {
    const EncodedImage *copy = canvas.sprites[i].data;
    if (copy && copy->total_size == sprite->total_size &&
        !SDL_memcmp(copy, sprite, sprite->total_size))
      return canvas.sprites[i].texture;
  }

  SDL_Texture *texture = adventure_sprite_texture(canvas.renderer, sprite, canvas.palette, 1);
  if (!texture)
    return NULL;
  EncodedImage *copy = SDL_malloc(sprite->total_size);
  if (!copy)
  {
    SDL_DestroyTexture(texture);
    return NULL;
  }
  SDL_memcpy(copy, sprite, sprite->total_size);
  int slot = canvas.next;
  canvas.next = (slot + 1) % SPRITE_CACHE_SIZE;
  if (canvas.sprites[slot].texture)
    SDL_DestroyTexture(canvas.sprites[slot].texture);
  SDL_free(canvas.sprites[slot].data);
  canvas.sprites[slot].data = copy;
  canvas.sprites[slot].texture = texture;
  return texture;
}

int adventure_canvas_sprite(const EncodedImage *sprite, SDL_Rect dst)
{
  SDL_Texture *texture = cached_sprite(sprite);
  SDL_FRect bounds;
  SDL_RectToFRect(&dst, &bounds);
  return texture && SDL_RenderTexture(canvas.renderer, texture, NULL, &bounds);
}

int adventure_canvas_copy(const DIBSurface *page, SDL_Rect src, int x, int y)
{
  if (!page || !page->pBits || page->bitsPerPixel != 8 || src.w <= 0 || src.h <= 0 ||
      src.x < 0 || src.y < 0 || src.x > page->width - src.w || src.y > page->height - src.h)
    return 0;

  // Only convert the requested strip, never the whole scratch page.
  int pitch = page->width + page->rowPadding;
  uint8_t *bits = (uint8_t *)page->pBits + src.y * pitch + src.x;
  SDL_Surface *strip = SDL_CreateSurfaceFrom(src.w, src.h, SDL_PIXELFORMAT_INDEX8, bits, pitch);
  if (!strip)
    return 0;
  SDL_Palette *palette = SDL_CreateSurfacePalette(strip);
  SDL_Color colors[256];
  for (int i = 0; i < 256; ++i)
  {
    uint32_t c = canvas.palette[i];
    colors[i] = (SDL_Color){(c >> 16) & 255, (c >> 8) & 255, c & 255, 255};
  }
  SDL_Rect dst = {x, y, src.w, src.h};
  SDL_Rect clip;
  int ok = palette && SDL_SetPaletteColors(palette, colors, 0, 256) &&
           SDL_FlushRenderer(canvas.renderer) && SDL_GetRenderClipRect(canvas.renderer, &clip);
  if (ok && SDL_SetSurfaceClipRect(canvas.screen, &clip))
    ok = SDL_BlitSurface(strip, NULL, canvas.screen, &dst);
  SDL_SetSurfaceClipRect(canvas.screen, NULL);
  SDL_DestroySurface(strip);
  return ok;
}
