#include <SDL3/SDL.h>
#include <stddef.h>
#include "adventure_layers.h"
#include "drawcardlib/src/pic.h"

static SDL_Renderer *renderer;
// The largest screen has ten save slots and a cancel button.
enum { MENU_ENTRIES = 11, MENU_STATES = 4 };

// Scratch pages and sprite banks can be reused as soon as a menu opens.
// Keep the decoded pixels until the entry is forgotten or the menu closes.
typedef struct MenuImage {
  SDL_Surface *pixels;
  SDL_Texture *texture;
  bool transparent;
} MenuImage;

typedef struct MenuRegion {
  MenuImage image;
  SDL_FRect bounds;
} MenuRegion;

static struct {
  bool active;
  bool frame_cached;
  uint32_t palette[256];
  MenuImage icons[MENU_STATES];
  struct {
    MenuImage *icon;
    int x, y, size;
    MenuRegion states[MENU_STATES];
    MenuRegion *row;
  } entries[MENU_ENTRIES];
  SDL_FRect caret;
  uint32_t caret_color;
} menu;

static void release_texture(MenuImage *image)
{
  if (image->texture)
    SDL_DestroyTexture(image->texture);
  image->texture = NULL;
}

static void free_image(MenuImage *image)
{
  release_texture(image);
  SDL_DestroySurface(image->pixels);
  SDL_zero(*image);
}

void adventure_menu_device_reset(void)
{
  adventure_menu_invalidate();
  for (int state = 0; state < MENU_STATES; ++state)
  {
    release_texture(&menu.icons[state]);
    for (int i = 0; i < MENU_ENTRIES; ++i)
      release_texture(&menu.entries[i].states[state].image);
  }
}

void adventure_menu_forget(int entry)
{
  if ((unsigned)entry >= MENU_ENTRIES)
    return;
  for (int i = 0; i < MENU_STATES; ++i)
    free_image(&menu.entries[entry].states[i].image);
  SDL_zero(menu.entries[entry]);
}

void adventure_menu_clear(void)
{
  for (int i = 0; i < MENU_ENTRIES; ++i)
    adventure_menu_forget(i);
  for (int i = 0; i < MENU_STATES; ++i)
    free_image(&menu.icons[i]);
  SDL_zero(menu);
}

void adventure_renderer_set(SDL_Renderer *next)
{
  shandalar_set_text_layer_lookup(next ? adventure_text_layer : NULL);
  adventure_layers_reset();
  adventure_world_reset();
  adventure_canvas_reset();
  adventure_menu_clear();
  renderer = next;
}

// Raw runs on the primary page copy index zero. Offscreen icons skip it.
static SDL_Surface *decode_sprite(const EncodedImage *sprite, const uint32_t *palette, int opaque_raw,
                                  SDL_Surface **extra)
{
  if (!sprite || sprite->total_size < (int)offsetof(EncodedImage, spans) ||
      sprite->width <= 0 || sprite->height <= 0 ||
      sprite->first_row < 0 || sprite->row_count < 0 ||
      sprite->first_row + sprite->row_count > sprite->height)
    return NULL;

  SDL_Surface *surface = SDL_CreateSurface(sprite->width, sprite->height,
                                           palette ? SDL_PIXELFORMAT_ARGB8888 : SDL_PIXELFORMAT_INDEX8);
  if (!surface)
    return NULL;
  unsigned char used[256] = {0};
  int key = 0;
  SDL_Surface *first = NULL;
  const unsigned char *p;
  const unsigned char *end = (const unsigned char *)sprite + sprite->total_size;
retry:
  p = sprite->spans;
  SDL_memset(surface->pixels, key, surface->pitch * (size_t)surface->h);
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
    uint8_t *dst = (uint8_t *)surface->pixels + (sprite->first_row + row) * surface->pitch;
    for (int i = 0; i < length; ++i)
    {
      unsigned index = *p++;
      if (!index && !(raw && opaque_raw))
        continue;
      if (palette)
        ((uint32_t *)dst)[x + i] = palette[index];
      else
      {
        used[index] = 1;
        dst[x + i] = (uint8_t)index;
      }
    }
  }
  if (!palette)
  {
    // Raw spans may use opaque zero. If every index occurs, combine two
    // keyed passes. Both skip holes, and each covers the other's key.
    if (!first && used[key])
    {
      while (key < 256 && used[key])
        ++key;
      if (key == 256)
      {
        if (!extra || !SDL_SetSurfaceColorKey(surface, true, 0))
          goto done;
        first = surface;
        surface = SDL_CreateSurface(sprite->width, sprite->height, SDL_PIXELFORMAT_INDEX8);
        if (!surface)
          goto done;
        key = 1;
      }
      goto retry;
    }
    if (!SDL_SetSurfaceColorKey(surface, true, key))
      goto done;
    if (first)
    {
      *extra = surface;
      return first;
    }
  }
  return surface;
done:
  SDL_DestroySurface(first);
  SDL_DestroySurface(surface);
  return NULL;
}

void adventure_rgb_palette(const uint8_t *rgb, uint32_t palette[256])
{
  for (int i = 0; i < 256; ++i, rgb += 3)
    palette[i] = 0xff000000u | (rgb[0] << 16) | (rgb[1] << 8) | rgb[2];
}

SDL_Surface *adventure_button_sprite(const EncodedImage *sprite, const uint32_t palette[256])
{
  return decode_sprite(sprite, palette, 0, NULL);
}

static SDL_Texture *upload_texture(SDL_Renderer *target, SDL_Surface *surface, bool transparent)
{
  if (!surface)
    return NULL;
  SDL_Texture *texture = SDL_CreateTextureFromSurface(target, surface);
  if (texture && (!SDL_SetTextureScaleMode(texture, SDL_SCALEMODE_NEAREST) ||
                  !SDL_SetTextureBlendMode(texture, transparent ? SDL_BLENDMODE_BLEND : SDL_BLENDMODE_NONE)))
  {
    SDL_DestroyTexture(texture);
    texture = NULL;
  }
  return texture;
}

SDL_Texture *adventure_sprite_texture(SDL_Renderer *target, const EncodedImage *sprite,
                                      const uint32_t *palette, int opaque_raw)
{
  SDL_Surface *surface = decode_sprite(sprite, palette, opaque_raw, NULL);
  SDL_Texture *texture = upload_texture(target, surface, true);
  SDL_DestroySurface(surface);
  return texture;
}

// The terrain and composition pages are borrowed. Keep their SDL wrappers
// independent of the screen palette so a palette change needs no re-decoding.
enum { WORLD_CACHE_SETS = 64, WORLD_CACHE_WAYS = 4 };
enum { LINE_PAGE = 2, PAGE_COUNT = 3 };
static SDL_Surface *world_pages[PAGE_COUNT];
static SDL_Renderer *line_renderer;
static uint32_t line_palette[256];
typedef struct WorldSprite {
  EncodedImage *copy;
  SDL_Surface *surface;
  SDL_Surface *extra;
  int opaque_raw;
} WorldSprite;

static struct {
  WorldSprite entries[WORLD_CACHE_WAYS];
  unsigned next;
} world_cache[WORLD_CACHE_SETS];

static void free_world_sprite(WorldSprite *entry)
{
  SDL_free(entry->copy);
  SDL_DestroySurface(entry->surface);
  SDL_DestroySurface(entry->extra);
}

void adventure_world_reset(void)
{
  for (int i = 0; i < WORLD_CACHE_SETS; ++i)
    for (int j = 0; j < WORLD_CACHE_WAYS; ++j)
      free_world_sprite(&world_cache[i].entries[j]);
  SDL_zero(world_cache);
  if (line_renderer)
    SDL_DestroyRenderer(line_renderer);
  line_renderer = NULL;
  for (int i = 0; i < PAGE_COUNT; ++i)
    SDL_DestroySurface(world_pages[i]);
  SDL_zero(world_pages);
}

static SDL_Surface *world_page(const DIBSurface *page, int slot)
{
  if (!page || !page->pBits || page->bitsPerPixel != 8)
    return NULL;
  int pitch = page->width + page->rowPadding;
  SDL_Surface *surface = world_pages[slot];
  if (!surface || surface->pixels != page->pBits || surface->w != page->width ||
      surface->h != page->height || surface->pitch != pitch)
  {
    if (slot == LINE_PAGE && line_renderer)
    {
      SDL_DestroyRenderer(line_renderer);
      line_renderer = NULL;
    }
    SDL_DestroySurface(surface);
    world_pages[slot] = SDL_CreateSurfaceFrom(page->width, page->height, SDL_PIXELFORMAT_INDEX8,
                                              page->pBits, pitch);
  }
  return world_pages[slot];
}

int adventure_world_copy(const DIBSurface *src, SDL_Rect area, const DIBSurface *dst, int x, int y)
{
  SDL_Surface *from = world_page(src, 0);
  SDL_Surface *to = src == dst ? from : world_page(dst, 1);
  SDL_Rect at = {x, y, area.w, area.h};
  if (!from || !to)
    return 0;
  SDL_SetSurfaceClipRect(to, NULL);
  if (!SDL_BlitSurface(from, &area, to, &at))
    return 0;
  adventure_layer_copy(src, area, dst, at);
  return 1;
}

// Cache scaled dungeon tiles as well as native-size world and dialog sprites.
// Scaled indexed sprites always skip zero, including in raw runs.
static WorldSprite *indexed_sprite(const EncodedImage *sprite, int opaque, int width, int height)
{
  if (!sprite || sprite->total_size < (int)offsetof(EncodedImage, spans))
    return NULL;
  uintptr_t address = (uintptr_t)sprite;
  int set = ((address >> 3) ^ (address >> 11) ^ opaque) % WORLD_CACHE_SETS;
  // Banks can reload at the same address. Check the contents and allow
  // several sprites per set so common terrain tiles don't evict each other.
  WorldSprite *entry = NULL;
  for (int i = 0; i < WORLD_CACHE_WAYS; ++i)
  {
    WorldSprite *candidate = &world_cache[set].entries[i];
    const EncodedImage *copy = candidate->copy;
    if (copy && candidate->surface->w == width && candidate->surface->h == height &&
        candidate->opaque_raw == opaque && copy->total_size == sprite->total_size &&
        !SDL_memcmp(copy, sprite, sprite->total_size))
    {
      entry = candidate;
      break;
    }
  }
  if (!entry)
  {
    SDL_Surface *extra = NULL;
    SDL_Surface *surface = decode_sprite(sprite, NULL, opaque, &extra);
    if (!surface)
      return NULL;
    if (!opaque && (width != surface->w || height != surface->h))
    {
      SDL_Surface *scaled = SDL_CreateSurface(width, height, SDL_PIXELFORMAT_INDEX8);
      int ok = scaled && SDL_StretchSurface(surface, NULL, scaled, NULL, SDL_SCALEMODE_NEAREST) &&
               SDL_SetSurfaceColorKey(scaled, true, 0);
      SDL_DestroySurface(surface);
      if (!ok)
      {
        SDL_DestroySurface(scaled);
        return NULL;
      }
      surface = scaled;
    }
    EncodedImage *next = SDL_malloc(sprite->total_size);
    if (!next)
    {
      SDL_DestroySurface(extra);
      SDL_DestroySurface(surface);
      return NULL;
    }
    SDL_memcpy(next, sprite, sprite->total_size);
    entry = &world_cache[set].entries[world_cache[set].next++ % WORLD_CACHE_WAYS];
    free_world_sprite(entry);
    *entry = (WorldSprite){next, surface, extra, opaque};
  }
  return entry;
}

int adventure_page_line(const DIBSurface *page, int x1, int y1, int x2, int y2,
                        const uint32_t palette[256], COLORREF color)
{
  SDL_Surface *dst = world_page(page, LINE_PAGE);
  if (!dst || !palette)
    return 0;
  // Only the line renderer needs RGB-to-index matching. Keep the palette
  // off the surfaces used for direct index copies and color-keyed sprites.
  if (!line_renderer || SDL_memcmp(line_palette, palette, sizeof(line_palette)))
  {
    SDL_Color colors[256];
    for (int i = 0; i < 256; ++i)
    {
      uint32_t c = palette[i];
      colors[i] = (SDL_Color){(c >> 16) & 255, (c >> 8) & 255, c & 255, 255};
    }
    SDL_Palette *target = SDL_GetSurfacePalette(dst);
    if (!target)
      target = SDL_CreateSurfacePalette(dst);
    if (!target || !SDL_SetPaletteColors(target, colors, 0, 256))
      return 0;
    SDL_memcpy(line_palette, palette, sizeof(line_palette));
  }
  if (!line_renderer)
    line_renderer = SDL_CreateSoftwareRenderer(dst);
  // Terrain and roads are interleaved with direct indexed blits.
  return line_renderer &&
         SDL_SetRenderDrawColor(line_renderer, color & 255, (color >> 8) & 255, (color >> 16) & 255, 255) &&
         SDL_RenderLine(line_renderer, (float)x1, (float)y1, (float)x2, (float)y2) &&
         SDL_FlushRenderer(line_renderer);
}

// Remap indices in place. Converting through RGB would merge duplicate
// palette entries and could turn a visible pixel into transparent index zero.
int adventure_page_remap(const DIBSurface *page, SDL_Rect area, const uint8_t table[256])
{
  SDL_Surface *surface = world_page(page, 1);
  if (!surface || !table)
    return 0;
  SDL_Rect bounds = {0, 0, surface->w, surface->h};
  SDL_Rect clipped;
  if (!SDL_GetRectIntersection(&bounds, &area, &clipped))
    return 1;
  SDL_Surface *layer = adventure_layer(page);
  for (int y = clipped.y; y < clipped.y + clipped.h; ++y)
  {
    uint8_t *row = (uint8_t *)surface->pixels + y * surface->pitch + clipped.x;
    uint32_t *art = layer ? (uint32_t *)((uint8_t *)layer->pixels + y * layer->pitch) + clipped.x : NULL;
    for (int x = 0; x < clipped.w; ++x)
      if (row[x] != ART_INDEX || !art || !(art[x] >> 24))
      {
        if (art)
          art[x] = 0;
        row[x] = table[row[x]];
      }
  }
  return 1;
}

int adventure_page_fill(const DIBSurface *page, SDL_Rect area, unsigned color)
{
  SDL_Surface *dst = world_page(page, 1);
  if (!dst || color > 255)
    return 0;
  SDL_SetSurfaceClipRect(dst, NULL);
  adventure_layer_clear(page, area);
  return SDL_FillSurfaceRect(dst, &area, color);
}

// An indexed sprite can use all 256 colors, including the artwork marker.
// Remove covered artwork, preserving the original layer through keyed holes.
static void mask_sprite(const DIBSurface *page, SDL_Surface *image, SDL_Rect area, SDL_Rect clip)
{
  SDL_Surface *layer = adventure_layer(page);
  if (!layer)
    return;
  SDL_Rect bounds = {0, 0, page->width, page->height}, visible, rect;
  Uint32 key;
  if (!SDL_GetRectIntersection(&area, &clip, &visible) ||
      !SDL_GetRectIntersection(&visible, &bounds, &rect) || !SDL_GetSurfaceColorKey(image, &key))
    return;
  for (int y = rect.y; y < rect.y + rect.h; ++y)
  {
    uint32_t *pixels = (uint32_t *)((uint8_t *)layer->pixels + y * layer->pitch);
    const uint8_t *row = (uint8_t *)image->pixels + ((y - area.y) % image->h) * image->pitch;
    for (int x = rect.x; x < rect.x + rect.w; ++x)
      if (row[(x - area.x) % image->w] != key)
        pixels[x] = 0;
  }
}

static int blit_sprite(const DIBSurface *page, SDL_Rect clip, SDL_Rect area,
                       const EncodedImage *sprite, int opaque, int tiled)
{
  SDL_Surface *dst = world_page(page, 1);
  if (!dst || !sprite || area.w <= 0 || area.h <= 0)
    return 0;
  if (!SDL_SetSurfaceClipRect(dst, &clip))
    return 1;
  WorldSprite *entry = indexed_sprite(sprite, opaque, tiled ? sprite->width : area.w,
                                     tiled ? sprite->height : area.h);
  if (!entry)
    return 0;
  SDL_Surface *passes[] = {entry->surface, entry->extra};
  for (int i = 0; i < 2 && passes[i]; ++i)
  {
    SDL_Surface *image = passes[i];
    if (!(tiled ? SDL_BlitSurfaceTiled(image, NULL, dst, &area) : SDL_BlitSurface(image, NULL, dst, &area)))
      return 0;
    mask_sprite(page, image, area, clip);
  }
  return 1;
}

int adventure_page_tile(const DIBSurface *page, SDL_Rect area, const EncodedImage *sprite)
{
  return blit_sprite(page, area, area, sprite, 1, 1);
}

int adventure_world_sprite(const DIBSurface *page, SDL_Rect clip, int x, int y, const EncodedImage *sprite)
{
  if (!sprite || sprite->total_size < (int)offsetof(EncodedImage, spans))
    return 0;
  SDL_Rect at = {x, y, sprite->width, sprite->height};
  SDL_Rect visible;
  if (!SDL_GetRectIntersection(&at, &clip, &visible))
    return 1;
  // Clipped sprites skip zero even in raw runs.
  return blit_sprite(page, clip, at, sprite, SDL_RectsEqual(&visible, &at), 0);
}

int adventure_page_sprite_scaled(const DIBSurface *page, SDL_Rect clip,
                                 SDL_Rect target, const EncodedImage *sprite)
{
  return blit_sprite(page, clip, target, sprite, 0, 0);
}

// Takes ownership, including on failure so callers can use their fallback.
static bool store_image(MenuImage *image, SDL_Surface *pixels, bool transparent)
{
  SDL_Texture *texture = upload_texture(renderer, pixels, transparent);
  if (!texture)
  {
    SDL_DestroySurface(pixels);
    return false;
  }
  *image = (MenuImage){pixels, texture, transparent};
  return true;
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
      store_image(&menu.icons[i], adventure_button_sprite(sprites[i], palette), true);
}

int adventure_menu_place(int entry, int state, int x, int y, int size)
{
  if ((unsigned)entry >= MENU_ENTRIES || (unsigned)state >= MENU_STATES)
    return 0;
  menu.entries[entry].icon = menu.icons[state].pixels ? &menu.icons[state] : NULL;
  menu.entries[entry].x = x;
  menu.entries[entry].y = y;
  menu.entries[entry].size = size;
  return menu.entries[entry].icon != NULL;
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
  menu.entries[entry].row = row->image.pixels ? row : NULL;
  return row->image.pixels != NULL;
}

static int store_region(int entry, int state, SDL_Surface *surface, SDL_Rect dst, int transparent)
{
  MenuRegion *row = &menu.entries[entry].states[state];
  if (!store_image(&row->image, surface, transparent))
    return 0;
  SDL_RectToFRect(&dst, &row->bounds);
  menu.entries[entry].row = row;
  return 1;
}

SDL_Surface *adventure_page_region(const DIBSurface *page, SDL_Rect src,
                                   const uint32_t palette[256], int transparent)
{
  if (!page || !page->pBits || page->bitsPerPixel != 8 ||
      src.x < 0 || src.y < 0 || src.w <= 0 || src.h <= 0 ||
      src.x > page->width - src.w || src.y > page->height - src.h)
    return NULL;
  SDL_Surface *surface = SDL_CreateSurface(src.w, src.h, SDL_PIXELFORMAT_ARGB8888);
  if (!surface)
    return NULL;
  SDL_Surface *layer = adventure_layer(page);
  const int stride = page->width + page->rowPadding;
  for (int i = 0; i < src.h; ++i)
  {
    const uint8_t *line = (const uint8_t *)page->pBits + (src.y + i) * stride + src.x;
    uint32_t *pixels = (uint32_t *)((uint8_t *)surface->pixels + i * surface->pitch);
    const uint32_t *art = layer ? (uint32_t *)((uint8_t *)layer->pixels + (src.y + i) * layer->pitch) + src.x : NULL;
    for (int j = 0; j < src.w; ++j)
      if (line[j] == ART_INDEX && art && (art[j] >> 24))
        pixels[j] = art[j];
      else
        pixels[j] = transparent && !line[j] ? 0 : palette[line[j]];
  }
  return surface;
}

int adventure_menu_region(int entry, int state, const DIBSurface *page,
                          SDL_Rect src, SDL_Rect dst, int transparent)
{
  if (!valid_slot(entry, state))
    return 0;
  if (adventure_menu_select_row(entry, state))
    return 1;
  SDL_Surface *surface = adventure_page_region(page, src, menu.palette, transparent);
  if (!surface)
    return 0;
  return store_region(entry, state, surface, dst, transparent);
}

int adventure_menu_cache_row(int entry, int state, const DIBSurface *page,
                             int x, int y, int width, int height)
{
  SDL_Rect bounds = {x, y, width, height};
  return adventure_menu_region(entry, state, page, bounds, bounds, 0);
}

int adventure_menu_button(int entry, int state, SDL_Surface *surface, SDL_Rect dst)
{
  if (!valid_slot(entry, state) || !surface)
    return 0;
  return adventure_menu_select_row(entry, state) ||
         store_region(entry, state, SDL_DuplicateSurface(surface), dst, 1);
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

static void render_image(MenuImage *image, const SDL_FRect *bounds)
{
  // Re-upload only visible states. A transient failure retries next frame.
  if (!image->texture)
    image->texture = upload_texture(renderer, image->pixels, image->transparent);
  if (image->texture)
    SDL_RenderTexture(renderer, image->texture, NULL, bounds);
}

void adventure_menu_render(void)
{
  for (int i = 0; i < MENU_ENTRIES; ++i)
  {
    MenuRegion *row = menu.entries[i].row;
    if (row)
      render_image(&row->image, &row->bounds);
    if (!menu.entries[i].icon)
      continue;
    float size = (float)menu.entries[i].size;
    SDL_FRect dst = {(float)menu.entries[i].x, (float)menu.entries[i].y, size, size};
    render_image(menu.entries[i].icon, &dst);
  }
  if (menu.caret.w > 0)
  {
    uint32_t c = menu.caret_color;
    SDL_SetRenderDrawColor(renderer, (c >> 16) & 255, (c >> 8) & 255, c & 255, 255);
    SDL_RenderFillRect(renderer, &menu.caret);
  }
}
