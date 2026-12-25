// Optimized helpers from the 0x0057xxxx region that are implemented only in
// SHANDALAR, but were originally scattered across multiple UI modules.

#include "platform/winuser_compat.h"
#include <SDL3/SDL_timer.h>
#include <stdlib.h>
#include <stdarg.h>

#include "facemaker/src/facemaker_types.h"
#include "shandalar_internal.h"
#include "adventure_renderer.h"

int DrawTextFormattedVa(FacemakerWindowBounds *dst, int text_color, int draw_shadow,
                        int scale_to_screen, int center_x, int center_y,
                        int x, int y, char *format, va_list args);


TrueColorSprite *CaptureTrueColorSprite(FacemakerWindowBounds *src, int x, int y, int width, int height,
                                        const unsigned char *palette_rgb)
{
  TrueColorSprite *sprite;
  unsigned char *scanline;
  int src_y;
  int src_x;

  if (!src || !palette_rgb || width <= 0 || height <= 0)
    return NULL;
  sprite = (TrueColorSprite *)calloc(1, sizeof(*sprite));
  scanline = (unsigned char *)malloc((size_t)width);
  if (!sprite || !scanline)
  {
    free(scanline);
    free(sprite);
    return NULL;
  }
  sprite->pixels = (COLORREF *)malloc((size_t)width * (size_t)height * sizeof(*sprite->pixels));
  if (!sprite->pixels)
  {
    free(scanline);
    free(sprite);
    return NULL;
  }
  sprite->width = width;
  sprite->height = height;
  for (src_y = 0; src_y < height; src_y++)
  {
    ReadGraphicsScanline((unsigned int *)scanline, src->page_number, x, y + src_y, (unsigned int)width);
    for (src_x = 0; src_x < width; src_x++)
    {
      unsigned int palette_index = scanline[src_x];
      sprite->pixels[src_y * width + src_x] = palette_index == 0
          ? (COLORREF)-1
          : RGB(palette_rgb[palette_index * 3], palette_rgb[palette_index * 3 + 1],
                palette_rgb[palette_index * 3 + 2]);
    }
  }
  free(scanline);
  return sprite;
}

void DrawTrueColorSpriteResampled(FacemakerWindowBounds *dst, int x, int y, int width, int height,
                                  const TrueColorSprite *sprite)
{
  DIBSurface *page;
  int draw_y;
  int draw_x;

  if (!dst || !sprite || width <= 0 || height <= 0)
    return;
  if (BeginAdventureCanvas(dst))
  {
    SDL_Surface *button = adventure_button_surface(sprite->pixels, sprite->width, sprite->height);
    int ok = adventure_canvas_blit(button, (SDL_Rect){x, y, width, height});
    SDL_DestroySurface(button);
    if (adventure_canvas_end() && ok)
      return;
  }
  page = g_graphics_pages[dst->page_number];
  if (!page)
    return;
  for (draw_y = 0; draw_y < height; draw_y++)
  {
    int target_y = y + draw_y;
    int source_y = draw_y * sprite->height / height;
    if (target_y < dst->clip_top || target_y < 0 || target_y > dst->max_y)
      continue;
    for (draw_x = 0; draw_x < width; draw_x++)
    {
      int target_x = x + draw_x;
      int source_x = draw_x * sprite->width / width;
      COLORREF color = sprite->pixels[source_y * sprite->width + source_x];
      if (color != (COLORREF)-1 && target_x >= dst->clip_left && target_x >= 0 && target_x <= dst->max_x)
        SetPixelV(page->hTempDC, target_x, target_y, color);
    }
  }
}

void FreeTrueColorSprite(TrueColorSprite *sprite)
{
  if (sprite)
  {
    free(sprite->pixels);
    free(sprite);
  }
}


// FUNCTION: SHANDALAR 0x0057ae30
#pragma optimize("gy", on)
int GetFontStyleSize(int font_slot)
{
  return g_font_slots[font_slot].point_size;
}

// FUNCTION: SHANDALAR 0x0057b440
void __cdecl DrawFormattedTextNoShadow(FacemakerWindowBounds *dst, int text_color, int x, int y, char *format, ...)
{
  va_list args;
  va_start(args, format);
  DrawTextFormattedVa(dst, text_color, 0, 0, 0, 0, x, y, format, args);
  va_end(args);
}

// FUNCTION: SHANDALAR 0x0057b470
void DrawLoadSaveButtonText(FacemakerWindowBounds *window, int color, int x, int y, ...)
{
  va_list args;
  va_start(args, y);
  DrawTextFormattedVa(window, color, 0, 0, 0, 1, x, y, "%s", args);
  va_end(args);
}

// FUNCTION: SHANDALAR 0x0057b4a0
void __cdecl DrawFormattedTextNoShadowCentered(FacemakerWindowBounds *dst, int text_color, int x, int y, char *format, ...)
{
  va_list args;
  va_start(args, format);
  DrawTextFormattedVa(dst, text_color, 0, 0, 1, 1, x, y, format, args);
  va_end(args);
}

// FUNCTION: SHANDALAR 0x0057b500
void DrawWorldUiFormattedText(FacemakerWindowBounds *window, int color_index, int x, int y, char *format, ...)
{
  va_list args;
  va_start(args, format);
  DrawTextFormattedVa(window, color_index, 1, 0, 1, 0, x, y, format, args);
  va_end(args);
}

// FUNCTION: SHANDALAR 0x0057b5c0
void __cdecl DrawUiScaledCenteredTextWithShadow(FacemakerWindowBounds *window, int color, int x, int y, char *format, ...)
{
  va_list args;
  va_start(args, format);
  DrawTextFormattedVa(window, color, 1, 1, 1, 0, x, y, format, args);
  va_end(args);
}
// FUNCTION: SHANDALAR 0x0057c450
void __cdecl GetEncodedImageSpanXExtents(EncodedImage *image, unsigned int *out_min_x, int *out_max_x)
{
  int rows;
  unsigned char *cursor;

  *out_min_x = 0x7fffffff;
  *out_max_x = 0;

  if (image == (EncodedImage *)0)
  {
    return;
  }

  rows = (int)image->row_count;
  cursor = (unsigned char *)image->spans;
  while (rows > 0)
  {
    unsigned int span_x = (unsigned int)*cursor;
    unsigned int span_len;

    cursor++;
    if (span_x != 0xff)
    {
      span_len = (unsigned int)*cursor;
      cursor++;
      if (span_len == 0xfe)
      {
        span_len = (unsigned int)*cursor;
        cursor++;
      }

      if ((int)span_x < (int)*out_min_x)
      {
        *out_min_x = span_x;
      }
      if (*out_max_x < (int)(span_x + span_len))
      {
        *out_max_x = (int)(span_x + span_len);
      }

      cursor += span_len;
    }

    rows--;
  }
}

// FUNCTION: SHANDALAR 0x0057c4c0
int __cdecl DrawEncodedImageResampledFitBoxCentered(FacemakerWindowBounds *dst, int x, int y, int box_w, int box_h,
                                                    EncodedImage *image)
{
  int src_w;
  int src_h;
  int draw_w;
  int draw_h;

  if (image == (EncodedImage *)0)
  {
    return 0;
  }

  src_w = (int)image->width;
  src_h = (int)image->height;

  if (((box_h << 8) / src_h) < ((box_w << 8) / src_w))
  {
    draw_w = (src_w * box_h) / src_h;
    DrawAdventureSprite(dst, x + (box_w - draw_w) / 2, y, draw_w, box_h, image);
    return 0;
  }

  draw_h = (src_h * box_w) / src_w;
  DrawAdventureSprite(dst, x, y + (box_h - draw_h) / 2, box_w, draw_h, image);
  return 0;
}

// Random tile transitions always reveal page one on the Adventure screen.
void RevealAdventureRect(int sx, int sy, int width, int height, int x, int y, int tile_w, int tile_h)
{
  enum { REVEAL_MS = 1000 };
  AdventureReveal reveal = {0};
  unsigned seed = rand();
  int ok = BeginAdventureCanvas(g_page0_window_bounds);
  if (ok)
  {
    ok = adventure_reveal_begin(&reveal, g_graphics_pages[g_page1_window_bounds->page_number],
                                (SDL_Rect){sx, sy, width, height}, x, y, tile_w, tile_h, seed);
    ok = adventure_canvas_end() && ok;
  }

  // Use elapsed time so slow frames catch up and fast frames never repeat
  // tiles. Release the canvas before the host presents and processes events.
  Uint64 start = SDL_GetTicks();
  while (ok && reveal.drawn < reveal.count)
  {
    Uint64 elapsed = SDL_GetTicks() - start;
    unsigned target = elapsed >= REVEAL_MS ? reveal.count : 1 + elapsed * reveal.count / REVEAL_MS;
    if (target > reveal.drawn)
    {
      ok = BeginAdventureCanvas(g_page0_window_bounds);
      if (!ok)
        break;
      ok = adventure_reveal_draw_to(&reveal, target);
      ok = adventure_canvas_end() && ok;
    }
    if (ok)
      shandalar_host_pump();
  }
  SDL_DestroySurface(reveal.image);
  if (!ok)
    BlitAdventureRect(g_page1_window_bounds, sx, sy, width, height, g_page0_window_bounds, x, y);
}
#pragma optimize("", on)
