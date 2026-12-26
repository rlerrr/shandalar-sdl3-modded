#include <SDL3/SDL.h>
#include "adventure_layers.h"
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

int adventure_canvas_pen(int x, int y, int x2, int y2, COLORREF color)
{
  return SDL_SetRenderDrawColor(canvas.renderer, color & 255, (color >> 8) & 255, (color >> 16) & 255, 255) &&
         SDL_RenderLine(canvas.renderer, (float)x, (float)y, (float)x2, (float)y2);
}

int adventure_canvas_line(int x, int y, int x2, int y2, unsigned color)
{
  return set_color(color) && SDL_RenderLine(canvas.renderer, (float)x, (float)y, (float)x2, (float)y2);
}

int adventure_canvas_fill(SDL_Rect rect, unsigned color)
{
  if (rect.w <= 0 || rect.h <= 0)
    return 1;
  // Index 255 denotes literal white even on a tinted map.
  if (color == 255)
  {
    SDL_FRect bounds;
    SDL_RectToFRect(&rect, &bounds);
    return SDL_SetRenderDrawColor(canvas.renderer, 255, 255, 255, 255) &&
           SDL_RenderFillRect(canvas.renderer, &bounds);
  }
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
  SDL_Surface *image = adventure_sprite_image(sprite);
  if (image)
    return adventure_canvas_blit(image, dst);
  SDL_Texture *texture = cached_sprite(sprite);
  SDL_FRect bounds;
  SDL_RectToFRect(&dst, &bounds);
  return texture && SDL_RenderTexture(canvas.renderer, texture, NULL, &bounds);
}

static int set_strip_palette(SDL_Surface *strip)
{
  SDL_Palette *palette = SDL_CreateSurfacePalette(strip);
  SDL_Color colors[256];
  for (int i = 0; i < 256; ++i)
  {
    uint32_t c = canvas.palette[i];
    colors[i] = (SDL_Color){(c >> 16) & 255, (c >> 8) & 255, c & 255, 255};
  }
  return palette && SDL_SetPaletteColors(palette, colors, 0, 256);
}

SDL_Surface *adventure_canvas_capture(SDL_Rect area)
{
  SDL_Rect bounds = {0, 0, canvas.screen->w, canvas.screen->h};
  SDL_Rect clipped;
  if (!SDL_GetRectIntersection(&area, &bounds, &clipped) || !SDL_RectsEqual(&area, &clipped) ||
      !SDL_FlushRenderer(canvas.renderer))
    return NULL;
  SDL_Surface *copy = SDL_CreateSurface(area.w, area.h, canvas.screen->format);
  if (copy && !SDL_BlitSurface(canvas.screen, &area, copy, NULL))
  {
    SDL_DestroySurface(copy);
    return NULL;
  }
  return copy;
}

// Dungeon movement restores strips of the completed board, including
// card art and text that cannot be represented by the terrain palette.
int adventure_canvas_store(const DIBSurface *page, SDL_Rect src, int x, int y)
{
  if (!SDL_FlushRenderer(canvas.renderer))
    return 0;
  SDL_Rect bounds = {0, 0, canvas.screen->w, canvas.screen->h}, clipped;
  if (!SDL_GetRectIntersection(&src, &bounds, &clipped))
    return 1;
  uint8_t *start = (uint8_t *)canvas.screen->pixels + clipped.y * canvas.screen->pitch + clipped.x * 4;
  SDL_Surface *view = SDL_CreateSurfaceFrom(clipped.w, clipped.h, canvas.screen->format, start, canvas.screen->pitch);
  int ok = view && adventure_layer_put(page, x + clipped.x - src.x, y + clipped.y - src.y, view);
  SDL_DestroySurface(view);
  return ok;
}

int adventure_canvas_blit(SDL_Surface *source, SDL_Rect dst)
{
  SDL_Rect clip;
  if (!source || !SDL_FlushRenderer(canvas.renderer) || !SDL_GetRenderClipRect(canvas.renderer, &clip))
    return 0;
  int ok = 1;
  if (SDL_SetSurfaceClipRect(canvas.screen, &clip))
    ok = SDL_BlitSurfaceScaled(source, NULL, canvas.screen, &dst, SDL_SCALEMODE_NEAREST);
  SDL_SetSurfaceClipRect(canvas.screen, NULL);
  return ok;
}

static SDL_Surface *page_strip(const DIBSurface *page, SDL_Rect src)
{
  if (!page || !page->pBits || page->bitsPerPixel != 8 || src.w <= 0 || src.h <= 0 ||
      src.x < 0 || src.y < 0 || src.x > page->width - src.w || src.y > page->height - src.h)
    return NULL;

  // Only convert the requested strip, never the whole scratch page.
  int pitch = page->width + page->rowPadding;
  uint8_t *bits = (uint8_t *)page->pBits + src.y * pitch + src.x;
  SDL_Surface *strip = SDL_CreateSurfaceFrom(src.w, src.h, SDL_PIXELFORMAT_INDEX8, bits, pitch);
  if (strip && !set_strip_palette(strip))
  {
    SDL_DestroySurface(strip);
    return NULL;
  }
  return strip;
}

int adventure_canvas_copy(const DIBSurface *page, SDL_Rect src, int x, int y, int transparent)
{
  if (!page)
    return 0;
  SDL_Rect bounds = {0, 0, page->width, page->height}, clipped;
  if (!SDL_GetRectIntersection(&src, &bounds, &clipped))
    return 1;
  x += clipped.x - src.x;
  y += clipped.y - src.y;
  src = clipped;
  if (adventure_layer(page))
  {
    SDL_Surface *image = adventure_page_region(page, src, canvas.palette, transparent);
    int ok = image && adventure_canvas_blit(image, (SDL_Rect){x, y, src.w, src.h});
    SDL_DestroySurface(image);
    return ok;
  }
  SDL_Surface *strip = page_strip(page, src);
  int ok = strip && (!transparent || SDL_SetSurfaceColorKey(strip, true, 0)) &&
           adventure_canvas_blit(strip, (SDL_Rect){x, y, src.w, src.h});
  SDL_DestroySurface(strip);
  return ok;
}

int adventure_reveal_begin(AdventureReveal *reveal, const DIBSurface *page, SDL_Rect src,
                           int x, int y, int tile_w, int tile_h, unsigned seed)
{
  if (tile_w <= 0 || tile_h <= 0 || src.w <= 0 || src.h <= 0)
    return 0;
  unsigned columns = 1 + (src.w - 1) / tile_w;
  unsigned rows = 1 + (src.h - 1) / tile_h;
  // Preserve the original padded power-of-two permutation, but only draw
  // the real tiles. The generator visits every index once per period.
  Uint64 padded = (Uint64)(columns + 1) * (rows + 1);
  if (padded > 0x80000000u)
    return 0;
  unsigned period = 1;
  while (period < padded)
    period <<= 1;

  SDL_Surface *strip = adventure_layer(page) ? adventure_page_region(page, src, canvas.palette, 0)
                                              : page_strip(page, src);
  if (!strip)
    return 0;
  SDL_Surface *image = SDL_ConvertSurface(strip, canvas.screen->format);
  SDL_DestroySurface(strip);
  if (!image)
    return 0;
  *reveal = (AdventureReveal){image, x, y, tile_w, tile_h, columns, columns * rows, 0, seed, period - 1};
  return 1;
}

int adventure_reveal_draw_to(AdventureReveal *reveal, unsigned target)
{
  SDL_Rect clip;
  if (!SDL_FlushRenderer(canvas.renderer) || !SDL_GetRenderClipRect(canvas.renderer, &clip))
    return 0;
  SDL_SetSurfaceClipRect(canvas.screen, &clip);
  int ok = 1;
  while (ok && reveal->drawn < target && reveal->drawn < reveal->count)
  {
    reveal->cursor = (reveal->cursor * 33u + 1) & reveal->mask;
    if (reveal->cursor >= reveal->count)
      continue;
    int left = (reveal->cursor % reveal->columns) * reveal->tile_w;
    int top = (reveal->cursor / reveal->columns) * reveal->tile_h;
    SDL_Rect src = {left, top, SDL_min(reveal->tile_w, reveal->image->w - left),
                    SDL_min(reveal->tile_h, reveal->image->h - top)};
    SDL_Rect dst = {reveal->x + left, reveal->y + top, src.w, src.h};
    ok = SDL_BlitSurface(reveal->image, &src, canvas.screen, &dst);
    ++reveal->drawn;
  }
  SDL_SetSurfaceClipRect(canvas.screen, NULL);
  return ok;
}

int adventure_page_scale(const DIBSurface *src, SDL_Rect area, const DIBSurface *dst, SDL_Rect target)
{
  if (!src || !src->pBits || src->bitsPerPixel != 8 || target.w <= 0 || target.h <= 0 ||
      area.x < 0 || area.y < 0 || area.w <= 0 || area.h <= 0 ||
      area.x > src->width - area.w || area.y > src->height - area.h ||
      (dst && (!dst->pBits || dst->bitsPerPixel != 8)))
    return 0;

  if (!dst && adventure_layer(src))
  {
    SDL_Surface *image = adventure_page_region(src, area, canvas.palette, 0);
    int ok = image && adventure_canvas_blit(image, target);
    SDL_DestroySurface(image);
    return ok;
  }

  // A visit often expands a picture over its own source rows. Finish the
  // scale before touching the destination, keeping the palette indices intact.
  SDL_Surface *from = SDL_CreateSurfaceFrom(src->width, src->height, SDL_PIXELFORMAT_INDEX8,
                                             src->pBits, src->width + src->rowPadding);
  SDL_Surface *scaled = SDL_CreateSurface(target.w, target.h, SDL_PIXELFORMAT_INDEX8);
  int ok = from && scaled && SDL_StretchSurface(from, &area, scaled, NULL, SDL_SCALEMODE_NEAREST);
  if (ok && dst)
  {
    SDL_Surface *to = SDL_CreateSurfaceFrom(dst->width, dst->height, SDL_PIXELFORMAT_INDEX8,
                                            dst->pBits, dst->width + dst->rowPadding);
    ok = to && SDL_BlitSurface(scaled, NULL, to, &target);
    SDL_DestroySurface(to);
    if (ok)
      adventure_layer_copy(src, area, dst, target);
  }
  else if (ok)
    ok = set_strip_palette(scaled) && adventure_canvas_blit(scaled, target);
  SDL_DestroySurface(scaled);
  SDL_DestroySurface(from);
  return ok;
}
