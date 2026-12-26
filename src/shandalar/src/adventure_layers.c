#include <SDL3/SDL.h>
#include "adventure_layers.h"

// Only allocate layers for pages that actually receive mod artwork. Pages
// are borrowed and their storage may be recreated on a resolution change.
static struct {
  const DIBSurface *page;
  const void *bits;
  SDL_Surface *image;
} layers[10];

typedef struct SpriteImage {
  const EncodedImage *sprite;
  const void *owner;
  SDL_Surface *image;
  struct SpriteImage *next;
} SpriteImage;

static SpriteImage *sprites;

void adventure_sprite_attach(const EncodedImage *sprite, const void *owner, SDL_Surface *image)
{
  if (!image)
    return;
  SpriteImage *entry = SDL_malloc(sizeof(*entry));
  if (entry)
  {
    *entry = (SpriteImage){sprite, owner, image, sprites};
    sprites = entry;
  }
  else
    SDL_DestroySurface(image);
}

SDL_Surface *adventure_sprite_image(const EncodedImage *sprite)
{
  for (SpriteImage *entry = sprites; entry; entry = entry->next)
    if (entry->sprite == sprite)
      return entry->image;
  return NULL;
}

void adventure_sprite_release(const void *owner)
{
  SpriteImage **link = &sprites;
  while (*link)
  {
    SpriteImage *entry = *link;
    if (!owner || entry->owner == owner)
    {
      *link = entry->next;
      SDL_DestroySurface(entry->image);
      SDL_free(entry);
    }
    else
      link = &entry->next;
  }
}

void adventure_layer_forget(const DIBSurface *page)
{
  for (int i = 0; i < SDL_arraysize(layers); ++i)
    if (layers[i].image && (!page || layers[i].page == page))
    {
      SDL_DestroySurface(layers[i].image);
      SDL_zero(layers[i]);
    }
}

void adventure_layers_reset(void)
{
  adventure_layer_forget(NULL);
  adventure_sprite_release(NULL);
}

SDL_Surface *adventure_text_layer(const void *bits, uint8_t *marker)
{
  for (int i = 0; i < SDL_arraysize(layers); ++i)
    if (layers[i].bits == bits)
    {
      *marker = ART_INDEX;
      return layers[i].image;
    }
  return NULL;
}

SDL_Surface *adventure_layer(const DIBSurface *page)
{
  if (!page)
    return NULL;
  for (int i = 0; i < SDL_arraysize(layers); ++i)
    if (layers[i].page == page)
    {
      SDL_Surface *image = layers[i].image;
      if (layers[i].bits == page->pBits && image->w == page->width && image->h == page->height)
        return image;
      adventure_layer_forget(page);
      break;
    }
  return NULL;
}

static SDL_Surface *ensure_layer(const DIBSurface *page)
{
  SDL_Surface *image = adventure_layer(page);
  if (image)
    return image;
  for (int i = 0; i < SDL_arraysize(layers); ++i)
    if (!layers[i].image)
    {
      image = SDL_CreateSurface(page->width, page->height, SDL_PIXELFORMAT_ARGB8888);
      if (!image)
        return NULL;
      SDL_SetSurfaceBlendMode(image, SDL_BLENDMODE_NONE);
      layers[i].page = page;
      layers[i].bits = page->pBits;
      layers[i].image = image;
      return image;
    }
  return NULL;
}

void adventure_layer_clear(const DIBSurface *page, SDL_Rect rect)
{
  SDL_Surface *image = adventure_layer(page);
  if (image)
    SDL_FillSurfaceRect(image, &rect, 0);
}

int adventure_layer_put(const DIBSurface *page, int x, int y, SDL_Surface *image)
{
  if (!page || !image || !page->pBits || page->bitsPerPixel != 8)
    return 0;
  SDL_Surface *layer = ensure_layer(page);
  SDL_Rect dst = {x, y, image->w, image->h};
  SDL_Rect bounds = {0, 0, page->width, page->height}, rect;
  if (!layer || !SDL_GetRectIntersection(&dst, &bounds, &rect))
    return 0;
  SDL_BlendMode blend;
  SDL_GetSurfaceBlendMode(image, &blend);
  SDL_SetSurfaceBlendMode(image, SDL_BLENDMODE_NONE);
  int ok = SDL_BlitSurface(image, NULL, layer, &dst);
  SDL_SetSurfaceBlendMode(image, blend);
  if (!ok)
    return 0;
  for (int row = rect.y; row < rect.y + rect.h; ++row)
  {
    uint8_t *indices = (uint8_t *)page->pBits + row * (page->width + page->rowPadding);
    uint32_t *pixels = (uint32_t *)((uint8_t *)layer->pixels + row * layer->pitch);
    for (int col = rect.x; col < rect.x + rect.w; ++col)
      indices[col] = (pixels[col] >> 24) ? ART_INDEX : 0;
  }
  return 1;
}

// Some color selection sheets were exported with an opaque black matte
// in place of index zero. A sheet with any explicit alpha takes precedence.
void adventure_layer_key_swatches(const DIBSurface *page, int width, int height)
{
  SDL_Surface *image = adventure_layer(page);
  if (!image || width > image->w || height > image->h || *(uint32_t *)image->pixels != 0xff000000u)
    return;
  for (int y = 0; y < height; ++y)
  {
    const uint32_t *row = (uint32_t *)((uint8_t *)image->pixels + y * image->pitch);
    for (int x = 0; x < width; ++x)
      if ((row[x] >> 24) != 255)
        return;
  }
  for (int y = 0; y < height; ++y)
  {
    uint32_t *row = (uint32_t *)((uint8_t *)image->pixels + y * image->pitch);
    uint8_t *indices = (uint8_t *)page->pBits + y * (page->width + page->rowPadding);
    for (int x = 0; x < width; ++x)
      if (row[x] == 0xff000000u)
        row[x] = indices[x] = 0;
  }
}

void adventure_layer_copy(const DIBSurface *src, SDL_Rect area, const DIBSurface *dst, SDL_Rect target)
{
  SDL_Surface *from = adventure_layer(src);
  if (!from)
  {
    adventure_layer_clear(dst, target);
    return;
  }
  SDL_Surface *to = ensure_layer(dst);
  if (!to)
    return;
  if (area.w == target.w && area.h == target.h)
    SDL_BlitSurface(from, &area, to, &target);
  else
  {
    // Like the indexed scaler, finish reading before overwriting the source.
    SDL_Surface *scaled = SDL_CreateSurface(target.w, target.h, SDL_PIXELFORMAT_ARGB8888);
    if (scaled && SDL_StretchSurface(from, &area, scaled, NULL, SDL_SCALEMODE_NEAREST))
    {
      SDL_SetSurfaceBlendMode(scaled, SDL_BLENDMODE_NONE);
      SDL_BlitSurface(scaled, NULL, to, &target);
    }
    SDL_DestroySurface(scaled);
  }
}

int adventure_layer_has_art(const DIBSurface *page, SDL_Rect area)
{
  SDL_Surface *layer = adventure_layer(page);
  if (!layer)
    return 0;
  SDL_Rect bounds = {0, 0, layer->w, layer->h}, rect;
  if (!SDL_GetRectIntersection(&bounds, &area, &rect))
    return 0;
  for (int y = rect.y; y < rect.y + rect.h; ++y)
  {
    const uint8_t *indices = (uint8_t *)page->pBits + y * (page->width + page->rowPadding);
    const uint32_t *pixels = (uint32_t *)((uint8_t *)layer->pixels + y * layer->pitch);
    for (int x = rect.x; x < rect.x + rect.w; ++x)
      if (indices[x] == ART_INDEX && (pixels[x] >> 24))
        return 1;
  }
  return 0;
}

// Compose only the covered pixels. Transparent holes must leave the original
// indices live so later palette changes still affect the background.
int adventure_layer_draw(const DIBSurface *page, SDL_Rect clip, SDL_Rect target,
                         SDL_Surface *sprite, const uint32_t palette[256])
{
  SDL_Rect bounds = {0, 0, page->width, page->height}, visible, rect;
  if (!SDL_GetRectIntersection(&bounds, &clip, &visible) ||
      !SDL_GetRectIntersection(&visible, &target, &rect))
    return 1;
  SDL_Surface *layer = ensure_layer(page);
  if (!layer)
    return 0;
  SDL_Surface *scaled = NULL;
  if (target.w != sprite->w || target.h != sprite->h)
  {
    scaled = SDL_ScaleSurface(sprite, target.w, target.h, SDL_SCALEMODE_NEAREST);
    if (!scaled)
      return 0;
    sprite = scaled;
  }
  for (int y = rect.y; y < rect.y + rect.h; ++y)
  {
    uint8_t *indices = (uint8_t *)page->pBits + y * (page->width + page->rowPadding);
    uint32_t *pixels = (uint32_t *)((uint8_t *)layer->pixels + y * layer->pitch);
    const uint32_t *src = (uint32_t *)((uint8_t *)sprite->pixels + (y - target.y) * sprite->pitch);
    for (int x = rect.x; x < rect.x + rect.w; ++x)
    {
      uint32_t alpha = src[x - target.x] >> 24;
      if (!alpha)
        continue;
      if (alpha < 255 && (indices[x] != ART_INDEX || !(pixels[x] >> 24)))
        pixels[x] = palette[indices[x]];
      indices[x] = ART_INDEX;
    }
  }
  SDL_Rect from = {rect.x - target.x, rect.y - target.y, rect.w, rect.h};
  int ok = SDL_BlitSurface(sprite, &from, layer, &rect);
  SDL_DestroySurface(scaled);
  return ok;
}

void adventure_layer_tint(const DIBSurface *page, SDL_Rect area, unsigned tint)
{
  SDL_Surface *image = adventure_layer(page);
  if (!image)
    return;
  SDL_Rect bounds = {0, 0, image->w, image->h}, rect;
  if (!SDL_GetRectIntersection(&bounds, &area, &rect))
    return;
  uint32_t rgb = ((tint & 255) << 16) | (tint & 0xff00) | ((tint >> 16) & 255);
  for (int y = rect.y; y < rect.y + rect.h; ++y)
  {
    uint32_t *line = (uint32_t *)((uint8_t *)image->pixels + y * image->pitch);
    for (int x = rect.x; x < rect.x + rect.w; ++x)
    {
      uint32_t c = line[x];
      line[x] = (c & 0xff000000u) | ((c & rgb) + (((c ^ rgb) & 0xfefefe) >> 1));
    }
  }
}
