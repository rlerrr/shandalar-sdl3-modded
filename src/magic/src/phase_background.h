#ifndef MAGIC_PHASE_BACKGROUND_H
#define MAGIC_PHASE_BACKGROUND_H

#include "cardartlib/src/palette.h"
#include "magic/src/shared_startup.h"

/* One entry per immutable strip of the phase artwork. The destination clip
 * selects the highlighted portion at copy time. Never cache status markers. */
typedef struct PhaseBackground {
  HDC dc;
  HBITMAP bitmap, picture;
  int width, height, scale, source_x, source_width;
} PhaseBackground;

static void release_phase_background(PhaseBackground *entry)
{
  if (entry->dc) DeleteDC(entry->dc);
  if (entry->bitmap) DeleteObject(entry->bitmap);
  *entry = (PhaseBackground){0};
}

static void draw_phase_background(PhaseBackground *entry, HDC dst, const RECT *rect,
                                  HBITMAP picture, const BITMAP *info, int sx, int sw)
{
  int width = rect->right - rect->left, height = rect->bottom - rect->top;
  int scale = shandalar_bitmap_scale(g_shared_offscreen_bitmap);
  /* Indexed artwork depends on the current palette. */
  if (width > 0 && height > 0 && sw > 0 && sx >= 0 && sx + sw <= info->bmWidth &&
      (info->bmBitsPixel == 24 || info->bmBitsPixel == 32)) {
    if (entry->picture != picture || entry->width != width || entry->height != height ||
        entry->scale != scale || entry->source_x != sx || entry->source_width != sw) {
      RECT full = {0, 0, width, height};
      release_phase_background(entry);
      entry->dc = CreateCompatibleDC(dst);
      entry->bitmap = CreateCompatibleBitmap(dst, width, height);
      if (entry->dc && entry->bitmap) {
        SelectObject(entry->dc, entry->bitmap);
        DrawBitmapSubrectToRect(entry->dc, &full, picture, sx, 0, sw, info->bmHeight);
        entry->picture = picture;
        entry->width = width;
        entry->height = height;
        entry->scale = scale;
        entry->source_x = sx;
        entry->source_width = sw;
      } else {
        release_phase_background(entry);
      }
    }
    if (entry->dc && BitBlt(dst, rect->left, rect->top, width, height, entry->dc, 0, 0, SRCCOPY))
      return;
  }
  DrawBitmapSubrectToRect(dst, rect, picture, sx, 0, sw, info->bmHeight);
}

#endif
