#include "platform/gdi_compat.h"

#include <stdio.h>
#include <string.h>

#define CHECK(expression) do { if (!(expression)) { \
  fprintf(stderr, "check failed at line %d: %s\n", __LINE__, #expression); \
  return __LINE__; \
} } while (0)

/* An exclusion outside the bitmap forces the pixel-by-pixel reference paths
 * without changing the visible region. Compare padding and alpha as well. */
static int check_true_color_blits(int src_depth, int dst_depth, int scale)
{
  BITMAPINFO info = {0};
  HDC src = CreateCompatibleDC(NULL);
  HDC dst[2] = {CreateCompatibleDC(NULL), CreateCompatibleDC(NULL)};
  HBITMAP source, target[2];
  void *bits[2], *source_bits;
  unsigned char bgra[5 * 3 * 4];
  int pitch = (7 * scale * (dst_depth / 8) + 3) & ~3;
  int size = pitch * 5 * scale;
  HRGN clip = CreateRectRgn(1, 1, 6, 5);
  CHECK(src && dst[0] && dst[1] && clip);
  info.bmiHeader.biWidth = 5;
  info.bmiHeader.biHeight = -3;
  info.bmiHeader.biBitCount = src_depth;
  source = CreateDIBSection(NULL, &info, DIB_RGB_COLORS, &source_bits, NULL, 0);
  CHECK(source);
  SelectObject(src, source);
  for (int i = 0; i < 15; ++i) {
    SetPixel(src, i % 5, i / 5, RGB(i * 13, i * 7, 255 - i));
    bgra[i * 4] = i * 9;
    bgra[i * 4 + 1] = 210 - i;
    bgra[i * 4 + 2] = 127;
    bgra[i * 4 + 3] = i % 3 == 0 ? 0 : i % 3 == 1 ? 128 : 255;
  }
  info.bmiHeader.biWidth = 7;
  info.bmiHeader.biHeight = 5;
  info.bmiHeader.biBitCount = dst_depth;
  for (int i = 0; i < 2; ++i) {
    target[i] = shandalar_create_scaled_dib_section(&info, &bits[i], scale);
    CHECK(target[i]);
    SelectObject(dst[i], target[i]);
    CHECK(SelectClipRgn(dst[i], clip));
    if (i) CHECK(ExcludeClipRect(dst[i], 10, 10, 11, 11));
    memset(bits[i], 0x31, size);
    CHECK(StretchBlt(dst[i], -1, 0, 9, 5, src, -1, 0, 7, 3, SRCCOPY));
  }
  CHECK(memcmp(bits[0], bits[1], size) == 0);
  for (int i = 0; i < 2; ++i)
    CHECK(BitBlt(dst[i], 0, 2, 7, 4, src, -1, 0, SRCCOPY));
  CHECK(memcmp(bits[0], bits[1], size) == 0);
  for (int i = 0; i < 2; ++i)
    CHECK(shandalar_dc_blit_bgra32(dst[i], -1, 0, 8, 6, bgra, 20,
                                   5, 3, 0, 0, 5, 3, 255));
  CHECK(memcmp(bits[0], bits[1], size) == 0);
  for (int i = 0; i < 2; ++i) {
    DeleteDC(dst[i]);
    DeleteObject(target[i]);
  }
  DeleteDC(src);
  DeleteObject(source);
  DeleteObject(clip);
  return 0;
}

int main(void)
{
  struct {
    WORD version;
    WORD count;
    PALETTEENTRY entries[256];
  } palette_data;
  PALETTEENTRY changed_entries[3];
  BITMAPINFO info;
  HPALETTE palette;
  HDC destination;
  HDC mapping;
  HDC source;
  HDC hatch_dc;
  HBRUSH hatch_brush;
  HBRUSH previous_brush;
  HPEN previous_pen;
  HBITMAP source_bitmap;
  HBITMAP temporary_bitmap;
  void *source_bits;
  unsigned char *bgr;
  uint32_t rgba[16];
  POINT mapped[2];

  for (int scale = 1; scale <= 2; ++scale)
    for (int src = 24; src <= 32; src += 8)
      for (int dst = 24; dst <= 32; dst += 8)
        CHECK(check_true_color_blits(src, dst, scale) == 0);
  memset(&palette_data, 0, sizeof(palette_data));
  palette_data.version = 0x300;
  palette_data.count = 256;
  palette_data.entries[42].peRed = 255;
  palette_data.entries[43].peGreen = 255;
  palette = CreatePalette((const LOGPALETTE *)&palette_data);
  destination = shandalar_create_screen_dc(4, 4);
  CHECK(palette && destination);
  {
    const unsigned char pixels[] = {
      7, 11, 19, 255,  1, 2, 3, 255,  0, 0, 200, 128,  1, 2, 3, 0
    };
    ExcludeClipRect(destination, 1, 0, 2, 1);
    CHECK(shandalar_dc_blit_bgra32(destination, 0, 0, 4, 1, pixels, 16,
                                   4, 1, 0, 0, 4, 1, 255));
    CHECK(GetPixel(destination, 0, 0) == RGB(19, 11, 7));
    CHECK(GetPixel(destination, 1, 0) == RGB(0, 0, 0));
    CHECK(GetPixel(destination, 2, 0) == RGB(100, 0, 0));
    CHECK(GetPixel(destination, 3, 0) == RGB(0, 0, 0));
    SelectClipRgn(destination, NULL);
    SetPixel(destination, 0, 0, RGB(0, 0, 0));
    SetPixel(destination, 2, 0, RGB(0, 0, 0));
  }
  CHECK(SelectPalette(destination, palette, FALSE) == NULL);

  mapping = CreateCompatibleDC(NULL);
  CHECK(mapping);
  CHECK(SetMapMode(mapping, MM_ISOTROPIC) == 0);
  CHECK(SetWindowExtEx(mapping, 800, 1200, NULL));
  CHECK(SetViewportExtEx(mapping, 400, 700, NULL));
  mapped[0].x = 0;
  mapped[0].y = 0;
  mapped[1].x = 800;
  mapped[1].y = 1200;
  CHECK(LPtoDP(mapping, mapped, 2));
  CHECK(mapped[0].x == 0 && mapped[0].y == 0);
  CHECK(mapped[1].x == 400 && mapped[1].y == 600);
  CHECK(DPtoLP(mapping, mapped, 2));
  CHECK(mapped[1].x == 800 && mapped[1].y == 1200);
  CHECK(SetViewportExtEx(mapping, -400, 700, NULL));
  mapped[0].x = 800;
  mapped[0].y = 1200;
  CHECK(LPtoDP(mapping, mapped, 1));
  CHECK(mapped[0].x == -400 && mapped[0].y == 600);
  CHECK(DeleteDC(mapping));

  memset(&info, 0, sizeof(info));
  info.bmiHeader.biSize = sizeof(info.bmiHeader);
  info.bmiHeader.biWidth = 2;
  info.bmiHeader.biHeight = -2;
  info.bmiHeader.biPlanes = 1;
  info.bmiHeader.biBitCount = 24;
  info.bmiHeader.biCompression = BI_RGB;
  source_bitmap = CreateDIBSection(NULL, &info, DIB_RGB_COLORS,
                                   &source_bits, NULL, 0);
  source = CreateCompatibleDC(NULL);
  CHECK(source_bitmap && source && source_bits);
  SelectObject(source, source_bitmap);

  CHECK(SaveDC(source) == 1);
  temporary_bitmap = CreateCompatibleBitmap(source, 1, 1);
  CHECK(temporary_bitmap);
  CHECK(SelectObject(source, temporary_bitmap) == source_bitmap);
  CHECK(DeleteObject(source_bitmap));
  CHECK(RestoreDC(source, -1));
  CHECK(DeleteObject(temporary_bitmap));

  bgr = (unsigned char *)source_bits;
  bgr[0] = 0; bgr[1] = 0; bgr[2] = 255;
  bgr[3] = 0; bgr[4] = 255; bgr[5] = 0;
  bgr[8] = 0; bgr[9] = 255; bgr[10] = 0;
  bgr[11] = 0; bgr[12] = 0; bgr[13] = 255;

  CHECK(IntersectClipRect(destination, 1, 0, 3, 4));
  CHECK(StretchBlt(destination, 0, 0, 4, 4, source, 0, 0, 2, 2,
                   SRCCOPY));
  CHECK(GetPixel(destination, 0, 0) == RGB(0, 0, 0));
  CHECK(GetPixel(destination, 1, 0) == RGB(255, 0, 0));
  CHECK(GetPixel(destination, 2, 0) == RGB(0, 255, 0));
  CHECK(GetPixel(destination, 3, 0) == RGB(0, 0, 0));
  CHECK(GetPixel(destination, 1, 3) == RGB(0, 255, 0));
  CHECK(GetPixel(destination, 2, 3) == RGB(255, 0, 0));

  CHECK(SelectClipRgn(destination, NULL));
  CHECK(SetPixelV(destination, 1, 1, RGB(0, 0, 255)));
  CHECK(SaveDC(destination) == 1);
  CHECK(ExcludeClipRect(destination, 1, 1, 3, 3));
  CHECK(SetPixelV(destination, 1, 1, RGB(255, 0, 0)));
  CHECK(SetPixelV(destination, 0, 0, RGB(255, 0, 0)));
  CHECK(GetPixel(destination, 1, 1) == RGB(0, 0, 255));
  CHECK(GetPixel(destination, 0, 0) == RGB(255, 0, 0));
  CHECK(RestoreDC(destination, -1));
  CHECK(SetPixelV(destination, 1, 1, RGB(0, 255, 0)));
  CHECK(GetPixel(destination, 1, 1) == RGB(0, 255, 0));

  changed_entries[0] = palette_data.entries[42];
  changed_entries[0].peRed = 0;
  changed_entries[1] = palette_data.entries[43];
  changed_entries[2] = palette_data.entries[44];
  changed_entries[2].peRed = 255;
  CHECK(SetPaletteEntries(palette, 42, 3, changed_entries) == 3);
  CHECK(StretchBlt(destination, 1, 0, 1, 1, source, 0, 0, 1, 1,
                   SRCCOPY));
  changed_entries[0].peBlue = 255;
  CHECK(SetPaletteEntries(palette, 42, 1, changed_entries) == 1);
  CHECK(GetPixel(destination, 1, 0) == RGB(255, 0, 0));
  CHECK(SetPixelV(destination, 0, 0, PALETTEINDEX(42)));
  CHECK(shandalar_dc_copy_rgba(destination, rgba, 4 * sizeof(rgba[0])));
  CHECK(rgba[0] == 0xff0000ffu);

  hatch_dc = shandalar_create_screen_dc(16, 16);
  hatch_brush = CreateHatchBrush(3, RGB(128, 128, 128));
  CHECK(hatch_dc && hatch_brush);
  {
    RECT hatch_rect = {0, 0, 16, 16};
    CHECK(FillRect(hatch_dc, &hatch_rect, GetStockObject(WHITE_BRUSH)));
  }
  previous_brush = SelectObject(hatch_dc, hatch_brush);
  previous_pen = SelectObject(hatch_dc, GetStockObject(NULL_PEN));
  CHECK(SetBkMode(hatch_dc, TRANSPARENT) == OPAQUE);
  CHECK(Rectangle(hatch_dc, 0, 0, 16, 16));
  CHECK(GetPixel(hatch_dc, 2, 6) == RGB(128, 128, 128));
  CHECK(GetPixel(hatch_dc, 3, 2) == RGB(255, 255, 255));
  CHECK(GetPixel(hatch_dc, 3, 3) == RGB(255, 255, 255));
  CHECK(SetBkMode(hatch_dc, OPAQUE) == TRANSPARENT);
  CHECK(SetBkColor(hatch_dc, RGB(255, 0, 0)) != (COLORREF)-1);
  CHECK(Rectangle(hatch_dc, 0, 0, 16, 16));
  CHECK(GetPixel(hatch_dc, 3, 2) == RGB(255, 0, 0));
  SelectObject(hatch_dc, previous_pen);
  SelectObject(hatch_dc, previous_brush);
  CHECK(DeleteObject(hatch_brush));
  shandalar_destroy_screen_dc(hatch_dc);

  CHECK(DeleteDC(source));
  shandalar_destroy_screen_dc(destination);
  CHECK(DeleteObject(palette));
  return 0;
}
