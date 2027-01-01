#include <SDL3/SDL.h>
#include "adventure_layers.h"
#include "cardartlib-modded/picture.h"
#include "drawcardlib/src/pic.h"
#include "platform/file_io.h"
#include "platform/mod_overlay.h"
#include <miniz.h>
#include <stddef.h>
#include <stdio.h>

#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "%d: %s (%s)\n", __LINE__, #expr, SDL_GetError()); return 1; } } while (0)

static int test_original_palette(void)
{
  const char *path = "renderer-palette-test.pic";
  const char *archive = "renderer-palette-test.zip";
  const Uint8 jpeg[] = {0xff, 0xd8, 0xff, 0xe0};
  Uint8 pic[774] = {'M', '1', 2, 3, 0, 255};
  pic[6] = 12;
  pic[773] = 87;
  CHECK(SDL_SaveFile(path, pic, sizeof(pic)));
  mz_zip_archive zip = {0};
  void *bytes = NULL;
  size_t size = 0;
  CHECK(mz_zip_writer_init_heap(&zip, 0, 0));
  CHECK(mz_zip_writer_add_mem(&zip, path, jpeg, sizeof(jpeg), 0));
  CHECK(mz_zip_writer_finalize_heap_archive(&zip, &bytes, &size) && mz_zip_writer_end(&zip));
  CHECK(SDL_SaveFile(archive, bytes, size));
  mz_free(bytes);
  CHECK(shandalar_mod_load(archive));
  RpBitsPalettePacket palette = {0};
  CHECK(adventure_original_palette(path, &palette));
  CHECK(palette.signature == 0x314d && palette.entry_data[0] == 12 && palette.entry_data[767] == 87);
  SDL_IOStream *io = shandalar_open_file_io(path, "rb");
  CHECK(io && picture_has_image_header(io) && SDL_CloseIO(io));
  CHECK(SDL_SaveFile(path, pic, sizeof(pic) - 1));
  CHECK(!adventure_original_palette(path, &palette));
  pic[0] = 'X';
  CHECK(SDL_SaveFile(path, pic, sizeof(pic)));
  CHECK(!adventure_original_palette(path, &palette) && palette.entry_data[767] == 87);
  shandalar_mod_unload();
  CHECK(SDL_RemovePath(archive) && SDL_RemovePath(path));
  return 0;
}

static int test_replacement_art(void)
{
  SDL_IOStream *io = SDL_IOFromConstMem("M1legacy", 8);
  CHECK(io && !picture_has_image_header(io) && SDL_TellIO(io) == 0);
  SDL_CloseIO(io);
  io = SDL_IOFromConstMem("\x89PNG\r\n\x1a\n", 8);
  CHECK(io && picture_has_image_header(io) && !picture_decode_image(io));

  SDL_Surface *art = SDL_CreateSurface(3, 1, SDL_PIXELFORMAT_ARGB8888);
  CHECK(art && SDL_FillSurfaceRect(art, NULL, 0xff123457));
  // A solid 3x1 JPEG. The build only needs a JPEG decoder.
  static const Uint8 jpeg[] = {
    0xff, 0xd8, 0xff, 0xe0, 0x00, 0x10, 0x4a, 0x46, 0x49, 0x46, 0x00, 0x01, 0x01, 0x00, 0x00, 0x01,
    0x00, 0x01, 0x00, 0x00, 0xff, 0xdb, 0x00, 0x43, 0x00, 0x02, 0x01, 0x01, 0x01, 0x01, 0x01, 0x02,
    0x01, 0x01, 0x01, 0x02, 0x02, 0x02, 0x02, 0x02, 0x04, 0x03, 0x02, 0x02, 0x02, 0x02, 0x05, 0x04,
    0x04, 0x03, 0x04, 0x06, 0x05, 0x06, 0x06, 0x06, 0x05, 0x06, 0x06, 0x06, 0x07, 0x09, 0x08, 0x06,
    0x07, 0x09, 0x07, 0x06, 0x06, 0x08, 0x0b, 0x08, 0x09, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x06, 0x08,
    0x0b, 0x0c, 0x0b, 0x0a, 0x0c, 0x09, 0x0a, 0x0a, 0x0a, 0xff, 0xdb, 0x00, 0x43, 0x01, 0x02, 0x02,
    0x02, 0x02, 0x02, 0x02, 0x05, 0x03, 0x03, 0x05, 0x0a, 0x07, 0x06, 0x07, 0x0a, 0x0a, 0x0a, 0x0a,
    0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a,
    0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a,
    0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0xff, 0xc0,
    0x00, 0x11, 0x08, 0x00, 0x01, 0x00, 0x03, 0x03, 0x01, 0x22, 0x00, 0x02, 0x11, 0x01, 0x03, 0x11,
    0x01, 0xff, 0xc4, 0x00, 0x15, 0x00, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x09, 0xff, 0xc4, 0x00, 0x14, 0x10, 0x01, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xc4,
    0x00, 0x14, 0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x07, 0xff, 0xc4, 0x00, 0x14, 0x11, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xff, 0xda, 0x00, 0x0c, 0x03, 0x01,
    0x00, 0x02, 0x11, 0x03, 0x11, 0x00, 0x3f, 0x00, 0x96, 0xe0, 0x17, 0x05, 0xef, 0xff, 0xd9,
  };
  for (int format = 0; format < 3; ++format)
  {
    io = SDL_IOFromDynamicMem();
    CHECK(io);
    if (format == 0)
      CHECK(SDL_SavePNG_IO(art, io, false));
    else if (format == 1)
      CHECK(SDL_WriteIO(io, jpeg, sizeof(jpeg)) == sizeof(jpeg));
    else
      CHECK(SDL_SaveBMP_IO(art, io, false));
    CHECK(SDL_SeekIO(io, 0, SDL_IO_SEEK_SET) == 0 && picture_has_image_header(io));
    SDL_Surface *decoded = picture_decode_image(io);
    CHECK(decoded && decoded->w == 3 && decoded->h == 1);
    Uint8 r, g, b, a;
    CHECK(SDL_ReadSurfacePixel(decoded, 0, 0, &r, &g, &b, &a));
    CHECK(SDL_abs(r - 18) <= 3 && SDL_abs(g - 52) <= 3 && SDL_abs(b - 87) <= 3 && a == 255);
    SDL_DestroySurface(decoded);
  }

  uint32_t palette[256] = {0xff000000, 0xff00ff00};
  palette[ART_INDEX] = 0xffabcdef;
  uint8_t indices[4][8] = {0};
  DIBSurface page = {0};
  page.width = 6;
  page.height = 4;
  page.rowPadding = 2;
  page.bitsPerPixel = 8;
  page.pBits = indices;
  SDL_Rect row = {0, 0, 3, 1}, bounds = {0, 0, 6, 4};
  ((uint32_t *)art->pixels)[1] = 0;
  ((uint32_t *)art->pixels)[2] = 0x80ff0000;
  CHECK(adventure_layer_put(&page, 0, 0, art));
  CHECK(adventure_layer_has_art(&page, row));
  CHECK(adventure_world_copy(&page, row, &page, 0, 1));
  CHECK(adventure_page_scale(&page, (SDL_Rect){0, 1, 3, 1}, &page, (SDL_Rect){0, 1, 6, 2}));
  CHECK(adventure_page_fill(&page, (SDL_Rect){0, 3, 6, 1}, 1));
  CHECK(adventure_layer_draw(&page, (SDL_Rect){1, 3, 5, 1}, (SDL_Rect){0, 3, 6, 1}, art, palette));
  CHECK(indices[3][0] == 1 && indices[3][2] == 1 && indices[3][6] == 0);
  indices[1][0] = 1;
  CHECK(adventure_page_fill(&page, (SDL_Rect){0, 2, 1, 1}, ART_INDEX));
  uint32_t frame[4][6] = {0};
  CHECK(adventure_canvas_begin(frame, 6, 4, sizeof(frame[0]), palette, bounds));
  CHECK(adventure_canvas_copy(&page, bounds, 0, 0, 1));
  CHECK(adventure_canvas_end());
  CHECK((frame[0][0] & 0xffffff) == 0x123457 && !(frame[0][1] & 0xffffff));
  CHECK((frame[1][0] & 0xffffff) == 0x00ff00 && (frame[1][1] & 0xffffff) == 0x123457);
  CHECK((frame[2][0] & 0xffffff) == 0xabcdef && (frame[3][1] & 0xffffff) == 0x123457);
  CHECK((frame[3][4] & 0xff0000) && (frame[3][4] & 0xff00));
  AdventureReveal reveal;
  CHECK(adventure_reveal_begin(&reveal, &page, row, 0, 1, 1, 1, 42));
  CHECK(adventure_reveal_draw_to(&reveal, reveal.count) && adventure_canvas_end());
  CHECK((frame[1][0] & 0xffffff) == 0x123457);
  SDL_DestroySurface(reveal.image);
  // Index 253 is still a valid sprite color, even over replacement art.
  union { EncodedImage header; Uint8 bytes[64]; } marker = {0};
  marker.header.total_size = offsetof(EncodedImage, spans) + 3;
  marker.header.width = 2;
  marker.header.height = marker.header.row_count = 1;
  const Uint8 run[] = {1, 1, ART_INDEX};
  SDL_memcpy(marker.bytes + offsetof(EncodedImage, spans), run, sizeof(run));
  CHECK(adventure_world_sprite(&page, bounds, 0, 3, &marker.header));
  CHECK(!adventure_layer_has_art(&page, (SDL_Rect){1, 3, 1, 1}));
  uint32_t *colors = art->pixels;
  colors[0] = 0xff000000;
  colors[1] = 0xff010101;
  CHECK(adventure_layer_put(&page, 0, 0, art));
  adventure_layer_key_swatches(&page, 3, 1);
  CHECK(indices[0][0] == ART_INDEX); // Preserve black when alpha is supplied.
  colors[2] = 0xff000000;
  CHECK(adventure_layer_put(&page, 0, 0, art));
  adventure_layer_key_swatches(&page, 3, 1);
  CHECK(!indices[0][0] && indices[0][1] == ART_INDEX && !indices[0][2]);
  SDL_DestroySurface(art);
  adventure_canvas_reset();
  adventure_world_reset();
  adventure_layers_reset();
  return 0;
}

// With a local font, compare the scratch page against direct screen drawing.
// A padded page, clipped glyphs and a second pass exercise both text APIs.
static int test_art_text(const char *font_root)
{
  enum { W = 93, H = 40 };
  shandalar_set_default_font_root(font_root);
  LOGFONTA desc = {0};
  desc.lfHeight = 22;
  HFONT font = CreateFontIndirectA(&desc);
  HDC screen = shandalar_create_screen_dc(W, H);
  HDC scratch = CreateCompatibleDC(NULL);
  CHECK(font && screen && scratch);

  BITMAPINFO info = {0};
  info.bmiHeader.biWidth = W;
  info.bmiHeader.biHeight = -H;
  info.bmiHeader.biPlanes = 1;
  info.bmiHeader.biBitCount = 8;
  DIBSurface page = {0};
  page.width = W;
  page.height = H;
  page.bitsPerPixel = 8;
  page.rowPadding = 3;
  HBITMAP bitmap = CreateDIBSection(scratch, &info, DIB_RGB_COLORS, &page.pBits, NULL, 0);
  CHECK(bitmap);
  SelectObject(scratch, bitmap);
  SDL_Surface *art = SDL_CreateSurface(W, H, SDL_PIXELFORMAT_ARGB8888);
  CHECK(art && SDL_FillSurfaceRect(art, NULL, 0xff17395b));
  CHECK(adventure_layer_put(&page, 0, 0, art));
  SDL_DestroySurface(art);
  for (int y = 0; y < H; ++y)
    for (int x = 0; x < W; ++x)
      SetPixel(screen, x, y, RGB(23, 57, 91));

  HDC targets[] = {screen, scratch};
  for (int i = 0; i < 2; ++i)
  {
    HDC dc = targets[i];
    SelectObject(dc, font);
    SetBkMode(dc, TRANSPARENT);
    IntersectClipRect(dc, 6, 0, W - 5, H);
    SetTextColor(dc, RGB(0, 0, 0));
    CHECK(TextOutA(dc, 2, 3, "Adventure", 9));
    SetTextColor(dc, RGB(255, 212, 50));
    RECT rect = {1, 2, W, H};
    CHECK(DrawTextA(dc, "Adventure", 9, &rect, DT_SINGLELINE));
  }
  uint32_t palette[256] = {0};
  SDL_Surface *result = adventure_page_region(&page, (SDL_Rect){0, 0, W, H}, palette, 0);
  CHECK(result);
  int edges = 0;
  for (int y = 0; y < H; ++y)
  {
    const uint32_t *row = (uint32_t *)((uint8_t *)result->pixels + y * result->pitch);
    for (int x = 0; x < W; ++x)
    {
      uint32_t c = row[x];
      CHECK(GetPixel(screen, x, y) == RGB(c >> 16, c >> 8, c));
      if (x < 6 || x >= W - 5)
        CHECK(c == 0xff17395b);
      if (c != 0xff17395b && c != 0xff000000 && c != 0xffffd432)
        ++edges;
    }
  }
  CHECK(edges > 0);
  SDL_DestroySurface(result);
  adventure_layer_forget(&page);
  shandalar_destroy_screen_dc(screen);
  DeleteDC(scratch);
  DeleteObject(bitmap);
  DeleteObject(font);
  return 0;
}

// An opaque raw span can contain every index, including zero. The border
// and empty row are still holes and must retain the underlying artwork.
static int test_full_palette_sprite(void)
{
  union { EncodedImage header; uint8_t bytes[320]; } data = {0};
  EncodedImage *sprite = &data.header;
  sprite->width = 130;
  sprite->height = sprite->row_count = 3;
  uint8_t *cursor = data.bytes + offsetof(EncodedImage, spans);
  *cursor++ = 0xff;
  for (int row = 0; row < 2; ++row)
  {
    *cursor++ = 1;
    *cursor++ = 0xfe;
    *cursor++ = 128;
    for (int x = 0; x < 128; ++x)
      *cursor++ = row * 128 + x;
  }
  sprite->total_size = (int)(cursor - data.bytes);
  uint8_t indices[3][132];
  DIBSurface page = {0};
  page.pBits = indices;
  page.width = 130;
  page.height = 3;
  page.bitsPerPixel = 8;
  page.rowPadding = 2;
  SDL_Rect bounds = {0, 0, 130, 3};
  SDL_Surface *art = SDL_CreateSurface(130, 3, SDL_PIXELFORMAT_ARGB8888);
  CHECK(art && SDL_FillSurfaceRect(art, NULL, 0xff356789));
  for (int tiled = 0; tiled < 2; ++tiled)
  {
    SDL_memset(indices, 42, sizeof(indices));
    CHECK(adventure_layer_put(&page, 0, 0, art));
    CHECK(tiled ? adventure_page_tile(&page, bounds, sprite) : adventure_world_sprite(&page, bounds, 0, 0, sprite));
    for (int i = 0; i < 256; ++i)
      CHECK(indices[1 + i / 128][1 + i % 128] == i);
    CHECK(!adventure_layer_has_art(&page, (SDL_Rect){1, 1, 128, 2}));
    CHECK(indices[0][1] == ART_INDEX && indices[1][0] == ART_INDEX && indices[2][129] == ART_INDEX);
    CHECK(indices[2][130] == 42 && indices[2][131] == 42);
  }
  SDL_DestroySurface(art);
  adventure_layer_forget(&page);
  adventure_world_reset();
  return 0;
}

int main(int argc, char **argv)
{
  CHECK(!test_original_palette());
  CHECK(!test_replacement_art());
  CHECK(!test_full_palette_sprite());
  SDL_Surface *surface = SDL_CreateSurface(10, 10, SDL_PIXELFORMAT_ARGB8888);
  CHECK(surface);
  SDL_Renderer *renderer = SDL_CreateSoftwareRenderer(surface);
  CHECK(renderer);
  adventure_renderer_set(renderer);
  adventure_menu_frame_uploaded();
  CHECK(!adventure_menu_frame_cached());
  uint32_t palette[256] = {0xffffffff, 0xffff0000, 0xff00ff00};
  union { EncodedImage header; unsigned char bytes[64]; } data = {0};
  EncodedImage *sprite = &data.header;
  unsigned char rows[] = {0xff, 1, 2, 1, 0, 0, 0xfe, 2, 0, 2};
  sprite->total_size = offsetof(EncodedImage, spans) + sizeof(rows);
  sprite->width = sprite->height = 4;
  sprite->first_row = 1;
  sprite->row_count = 3;
  SDL_memcpy(data.bytes + offsetof(EncodedImage, spans), rows, sizeof(rows));
  EncodedImage *states[4] = {sprite};
  adventure_menu_load(states, palette);
  CHECK(!adventure_menu_frame_cached());
  adventure_menu_frame_uploaded();
  CHECK(adventure_menu_frame_cached());
  adventure_menu_invalidate();
  CHECK(!adventure_menu_frame_cached());
  adventure_menu_frame_uploaded();
  CHECK(adventure_menu_frame_cached());
  CHECK(adventure_menu_place(0, 0, 1, 1, 8));
  CHECK(SDL_SetRenderDrawColor(renderer, 0, 0, 255, 255));
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  for (int y = 0; y < 10; ++y)
  {
    uint32_t *line = (uint32_t *)((unsigned char *)surface->pixels + y * surface->pitch);
    for (int x = 0; x < 10; ++x)
    {
      uint32_t expected = 0xff0000ff;
      if (x >= 3 && x < 5 && y >= 5 && y < 9)
        expected = y < 7 ? palette[1] : palette[2];
      CHECK(line[x] == expected);
    }
  }
  CHECK(!adventure_menu_place(0, 1, 1, 1, 8));
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(((uint32_t *)surface->pixels)[5 * surface->pitch / 4 + 3] == 0xff0000ff);
  palette[1] = 0xff112233;
  adventure_menu_load(states, palette);
  CHECK(adventure_menu_place(0, 0, 0, 0, 4));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(((uint32_t *)surface->pixels)[2 * surface->pitch / 4 + 1] == palette[1]);
  // Use a padded page and a nonzero origin. The icon draws over the row.
  uint8_t indices[5][8] = {0};
  DIBSurface page = {0};
  page.width = 6;
  page.height = 5;
  page.rowPadding = 2;
  page.bitsPerPixel = 8;
  page.pBits = indices;
  indices[2][1] = 2;
  indices[3][3] = 1;
  adventure_menu_frame_uploaded();
  CHECK(!adventure_menu_cache_row(0, 0, &page, 1, 2, 6, 2));
  CHECK(adventure_menu_cache_row(0, 0, &page, 1, 2, 5, 2));
  indices[3][3] = 2;
  CHECK(adventure_menu_cache_row(0, 1, &page, 1, 2, 5, 2));
  CHECK(adventure_menu_frame_cached());
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  int stride = surface->pitch / 4;
  uint32_t *pixels = (uint32_t *)surface->pixels;
  CHECK(pixels[2 * stride + 1] == palette[1]);
  CHECK(pixels[3 * stride + 3] == palette[2]);
  CHECK(pixels[3 * stride + 4] == palette[0]);
  // Losing the device must not lose the current row, shared icons, or the
  // unselected state. The scratch page has already been reused.
  CHECK(adventure_menu_place(4, 0, 5, 0, 4));
  indices[3][3] = 0;
  adventure_menu_device_reset();
  CHECK(!adventure_menu_frame_cached());
  adventure_menu_frame_uploaded();
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[2 * stride + 1] == palette[1] && pixels[2 * stride + 6] == palette[1]);
  CHECK(pixels[3 * stride + 3] == palette[2]);
  adventure_menu_forget(4);
  indices[3][3] = 2;
  CHECK(adventure_menu_select_row(0, 0));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[3 * stride + 3] == palette[1]);
  CHECK(!adventure_menu_select_row(0, 3));
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[3 * stride + 3] == 0xff0000ff);
  CHECK(adventure_menu_frame_cached());

  // Borrow a padded screen. Legacy draws can read each completed HUD batch.
  uint32_t frame[6][10] = {0};
  SDL_Rect clip = {1, 0, 6, 6};
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_fill((SDL_Rect){0, 0, 8, 6}, 2));
  CHECK(adventure_canvas_fill((SDL_Rect){0, 0, 8, 1}, 1));
  CHECK(adventure_canvas_copy(&page, (SDL_Rect){1, 2, 3, 2}, 0, 1, 0));
  CHECK(adventure_canvas_sprite(sprite, (SDL_Rect){2, 2, 4, 4}));
  CHECK(adventure_canvas_end());
  CHECK(!frame[0][0] && !frame[0][7] && !frame[1][0] && !frame[5][8]);
  CHECK((frame[0][6] & 0xffffff) == 0x112233);
  CHECK((frame[1][1] & 0xffffff) == 0xffffff);
  CHECK((frame[2][2] & 0xffffff) == 0x00ff00);
  CHECK((frame[4][3] & 0xffffff) == 0x112233);
  CHECK((frame[4][4] & 0xffffff) == 0x00ff00);
  CHECK((frame[5][2] & 0xffffff) == 0xffffff);
  palette[1] = 0xffabcdef;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_sprite(sprite, (SDL_Rect){2, 2, 4, 4}));
  CHECK(adventure_canvas_end());
  CHECK((frame[4][3] & 0xffffff) == 0xabcdef);
  data.bytes[offsetof(EncodedImage, spans) + 3] = 2;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_sprite(sprite, (SDL_Rect){2, 2, 4, 4}));
  CHECK(adventure_canvas_end());
  CHECK((frame[4][3] & 0xffffff) == 0x00ff00);
  adventure_canvas_reset();
  palette[1] = 0xff112233;
  data.bytes[offsetof(EncodedImage, spans) + 3] = 1;

  // Terrain scrolling overlaps in both directions. Preserve indices, including
  // zero in fully visible raw spans, and leave row padding untouched.
  uint8_t terrain[5][8];
  SDL_memset(terrain, 9, sizeof(terrain));
  DIBSurface world = page;
  world.pBits = terrain;
  SDL_Rect bounds = {0, 0, 6, 5};
  CHECK(adventure_world_sprite(&world, bounds, 1, 0, sprite));
  CHECK(terrain[2][2] == 1 && terrain[2][3] == 9);
  CHECK(terrain[3][1] == 0 && terrain[3][2] == 2);
  CHECK(adventure_world_sprite(&world, (SDL_Rect){0, 0, 3, 5}, 0, 1, sprite));
  CHECK(terrain[4][0] == 9 && terrain[4][1] == 2);
  CHECK(adventure_world_copy(&world, (SDL_Rect){0, 0, 5, 4}, &world, 1, 1));
  CHECK(terrain[3][3] == 1 && terrain[4][3] == 2 && terrain[4][6] == 9);
  CHECK(adventure_world_copy(&world, (SDL_Rect){1, 1, 5, 4}, &world, 0, 0));
  CHECK(terrain[2][2] == 1 && terrain[3][2] == 2);
  CHECK(adventure_world_copy(&world, (SDL_Rect){2, 2, 2, 2}, &page, 4, 0));
  CHECK(indices[0][4] == 1 && indices[1][4] == 2 && indices[1][6] == 0);
  // A sprite bank can be replaced without changing its address.
  data.bytes[offsetof(EncodedImage, spans) + 3] = 2;
  CHECK(adventure_world_sprite(&world, bounds, 1, 0, sprite));
  CHECK(terrain[2][2] == 2);
  data.bytes[offsetof(EncodedImage, spans) + 3] = 1;
  CHECK(adventure_world_sprite(&world, bounds, -1, -2, sprite));
  CHECK(terrain[0][0] == 1 && terrain[1][0] == 2);
  // A backdrop can grow over its own source. The same index data must
  // reach both the scratch page and the clipped true-color canvas.
  SDL_memset(terrain, 9, sizeof(terrain));
  terrain[1][1] = terrain[2][2] = 1;
  terrain[1][2] = terrain[2][1] = 2;
  SDL_Rect source = {1, 1, 2, 2};
  SDL_Rect target = {0, 0, 4, 4};
  CHECK(adventure_page_scale(&world, source, &world, target));
  CHECK(terrain[0][0] == 1 && terrain[0][3] == 2 && terrain[3][0] == 2 && terrain[3][3] == 1);
  CHECK(terrain[3][4] == 9 && terrain[3][6] == 9);
  SDL_memset(frame, 0, sizeof(frame));
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_page_scale(&world, target, NULL, (SDL_Rect){0, 0, 8, 6}));
  CHECK(adventure_canvas_end());
  CHECK(frame[0][0] == 0 && (frame[0][1] & 0xffffff) == 0x112233);
  CHECK((frame[0][6] & 0xffffff) == 0x00ff00 && frame[5][7] == 0);
  CHECK(!adventure_page_scale(&world, (SDL_Rect){5, 1, 2, 2}, &world, target));
  SDL_memset(terrain, 9, sizeof(terrain));
  CHECK(adventure_page_sprite_scaled(&world, (SDL_Rect){0, 0, 3, 5}, (SDL_Rect){0, -3, 8, 8}, sprite));
  CHECK(terrain[1][2] == 1 && terrain[1][3] == 9);
  CHECK(terrain[3][0] == 9 && terrain[3][2] == 2);
  // The same dungeon art can be used at different scales, then as an
  // unscaled dialog tile. A previous sprite clip must not limit the fill.
  CHECK(adventure_page_fill(&world, bounds, 7));
  CHECK(!adventure_page_fill(&world, bounds, 256));
  CHECK(adventure_page_sprite_scaled(&world, bounds, target, sprite));
  CHECK(terrain[2][1] == 1 && terrain[3][0] == 7);
  CHECK(adventure_page_sprite_scaled(&world, bounds, (SDL_Rect){0, -3, 8, 8}, sprite));
  CHECK(terrain[1][3] == 1 && terrain[3][0] == 7);
  CHECK(adventure_page_fill(&world, bounds, 7));
  CHECK(adventure_page_tile(&world, bounds, sprite));
  CHECK(terrain[2][1] == 1 && terrain[2][5] == 1 && terrain[2][2] == 7);
  CHECK(terrain[3][0] == 0 && terrain[3][4] == 0 && terrain[3][6] == 9);
  // Roads are drawn between terrain blits, including clipped diagonals.
  CHECK(adventure_page_fill(&world, bounds, 7));
  uint32_t pen_palette[256] = {0};
  pen_palette[0xd2] = 0xff112233;
  CHECK(adventure_page_line(&world, -1, -1, 4, 4, pen_palette, RGB(17, 34, 51)));
  CHECK(terrain[0][0] == 0xd2 && terrain[4][4] == 0xd2 && terrain[3][4] == 7);
  CHECK(adventure_world_sprite(&world, bounds, 1, 0, sprite));
  CHECK(terrain[2][2] == 1 && terrain[1][1] == 0xd2);
  pen_palette[0xd2] = 0;
  pen_palette[0xbe] = 0xff112233;
  CHECK(adventure_page_line(&world, 7, 2, 0, 2, pen_palette, RGB(17, 34, 51)));
  CHECK(terrain[2][2] == 0xbe && terrain[2][5] == 0xbe && terrain[2][6] == 9);
  pen_palette[255] = 0xffffffff;
  CHECK(adventure_page_line(&page, 0, 0, 0, 4, pen_palette, RGB(255, 255, 255)));
  CHECK(indices[4][0] == 255 && terrain[4][0] == 7);
  CHECK(!adventure_page_line(&world, 0, 0, 2, 2, NULL, 0));

  // The flashing player marker uses literal white, independent of index 255.
  palette[255] = 0xff334455;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_fill((SDL_Rect){0, 0, 4, 4}, 255));
  CHECK(adventure_canvas_end());
  CHECK(frame[0][0] == 0 && (frame[1][1] & 0xffffff) == 0xffffff);
  // Confirmation overlays must preserve off-palette artwork and the pitch.
  frame[2][1] = 0x123456;
  frame[2][2] = 0x654321;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  // Cache an off-palette board on a padded scratch page, then restore the
  // strip underneath a moving player. The screen's X byte is not alpha.
  CHECK(adventure_canvas_store(&world, (SDL_Rect){1, 2, 2, 1}, 2, 3));
  CHECK(adventure_canvas_fill((SDL_Rect){1, 2, 2, 1}, 255));
  CHECK(adventure_canvas_copy(&world, (SDL_Rect){2, 3, 2, 1}, 1, 2, 0));
  CHECK(adventure_canvas_end());
  CHECK((frame[2][1] & 0xffffff) == 0x123456 && (frame[2][2] & 0xffffff) == 0x654321);
  adventure_layer_forget(&world);
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(!adventure_canvas_capture((SDL_Rect){7, 2, 2, 1}));
  SDL_Surface *saved = adventure_canvas_capture((SDL_Rect){1, 2, 2, 1});
  CHECK(saved);
  uint8_t rgb[256 * 3] = {0};
  rgb[3] = 17;
  rgb[4] = 34;
  rgb[5] = 51;
  uint32_t button_palette[256];
  adventure_rgb_palette(rgb, button_palette);
  indices[1][2] = 0;
  indices[1][3] = 1;
  SDL_Surface *button = adventure_page_region(&page, (SDL_Rect){2, 1, 2, 1}, button_palette, 1);
  CHECK(button && adventure_canvas_blit(button, (SDL_Rect){1, 2, 2, 1}));
  SDL_DestroySurface(button);
  CHECK(adventure_canvas_end());
  CHECK((frame[2][1] & 0xffffff) == 0x123456 && (frame[2][2] & 0xffffff) == 0x112233);
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_blit(saved, (SDL_Rect){1, 2, 2, 1}));
  SDL_DestroySurface(saved);
  CHECK(adventure_canvas_end());
  CHECK((frame[2][1] & 0xffffff) == 0x123456 && (frame[2][2] & 0xffffff) == 0x654321);

  // The uncached name panel uses index zero as a color key.
  frame[2][2] = 0x654321;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_canvas_copy(&page, (SDL_Rect){2, 1, 2, 1}, 1, 2, 1));
  CHECK(adventure_canvas_end());
  CHECK((frame[2][1] & 0xffffff) == 0x123456 && (frame[2][2] & 0xffffff) == 0x112233);

  // Remapping clips to the indexed page and preserves padding and index zero.
  uint8_t remap[256] = {0};
  remap[1] = 22;
  remap[22] = 42;
  SDL_memset(terrain, 1, sizeof(terrain));
  terrain[3][4] = 0;
  CHECK(adventure_page_remap(&world, (SDL_Rect){-2, 3, 10, 4}, remap));
  CHECK(terrain[2][1] == 1 && terrain[3][0] == 22 && terrain[3][4] == 0);
  CHECK(terrain[4][5] == 22 && terrain[4][6] == 1 && terrain[4][7] == 1);

  // Reveal a padded, offset source one tile at a time. The right and bottom
  // tiles are partial, and the screen clip cuts off the leftmost column.
  AdventureReveal reveal;
  SDL_Rect region = {1, 1, 5, 4};
  SDL_memset(terrain, 1, sizeof(terrain));
  terrain[4][5] = 2;
  SDL_memset(frame, 0, sizeof(frame));
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(!adventure_reveal_begin(&reveal, &world, region, 0, 1, 0, 3, 42));
  CHECK(!adventure_reveal_begin(&reveal, &world, (SDL_Rect){1, 1, 6, 4}, 0, 1, 2, 3, 42));
  CHECK(adventure_reveal_begin(&reveal, &world, region, 0, 1, 2, 3, 42));
  CHECK(adventure_canvas_end());
  CHECK(reveal.count == 6);
  SDL_memset(terrain, 0, sizeof(terrain));
  int previous = 0;
  for (unsigned step = 1; step <= reveal.count; ++step)
  {
    CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
    CHECK(adventure_reveal_draw_to(&reveal, step));
    CHECK(adventure_canvas_end());
    int visible = 0;
    for (int y = 0; y < 6; ++y)
      for (int x = 0; x < 10; ++x)
        if (frame[y][x])
        {
          CHECK(x >= 1 && x <= 4 && y >= 1 && y <= 4);
          CHECK((frame[y][x] & 0xffffff) == (x == 4 && y == 4 ? 0x00ff00 : 0x112233));
          ++visible;
        }
    CHECK(visible > previous);
    previous = visible;
  }
  CHECK(previous == 16);
  SDL_DestroySurface(reveal.image);

  // A one-pixel reveal still honors both origins and stops at the last tile.
  terrain[1][2] = 2;
  CHECK(adventure_canvas_begin(frame, 8, 6, sizeof(frame[0]), palette, clip));
  CHECK(adventure_reveal_begin(&reveal, &world, (SDL_Rect){2, 1, 1, 1}, 6, 5, 1, 1, 0));
  CHECK(adventure_reveal_draw_to(&reveal, 10));
  CHECK(adventure_canvas_end());
  CHECK(reveal.drawn == 1 && (frame[5][6] & 0xffffff) == 0x00ff00 && frame[0][0] == 0);
  SDL_DestroySurface(reveal.image);
  adventure_world_reset();

  sprite->total_size--;
  CHECK(!adventure_world_sprite(&world, bounds, 0, 0, sprite));
  adventure_menu_load(states, palette);
  CHECK(!adventure_menu_select_row(0, 0));
  CHECK(!adventure_menu_place(0, 0, 0, 0, 4));
  sprite->total_size++;

  // The fifth swatch scales with transparency and changes bounds when pressed.
  adventure_menu_load(NULL, palette);
  CHECK(SDL_RenderClear(renderer));
  SDL_Rect src = {1, 2, 2, 1};
  CHECK(adventure_menu_region(4, 0, &page, src, (SDL_Rect){0, 0, 4, 2}, 1));
  CHECK(adventure_menu_region(4, 2, &page, src, (SDL_Rect){2, 2, 2, 1}, 1));
  CHECK(adventure_menu_select_row(4, 0));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[stride + 1] == palette[2] && pixels[stride + 2] == 0xff0000ff);
  CHECK(adventure_menu_select_row(4, 2));
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[0] == 0xff0000ff && pixels[2 * stride + 2] == palette[2]);

  // Editing a save refreshes just the selected slot. Button colors come from their own palette.
  CHECK(adventure_menu_region(9, 2, &page, src, src, 0));
  adventure_menu_forget(9);
  CHECK(!adventure_menu_select_row(9, 2) && adventure_menu_select_row(4, 0));
  button = adventure_button_sprite(sprite, button_palette);
  CHECK(button && button->w == 4 && button->h == 4);
  CHECK(adventure_menu_button(10, 1, button, (SDL_Rect){-1, -2, 4, 4}));
  CHECK(!adventure_menu_button(11, 1, button, src));
  SDL_DestroySurface(button);
  adventure_menu_caret(3, 6, 4, 2);
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[0] == 0xff112233 && pixels[1] == palette[2]);
  CHECK(pixels[7 * stride + 6] == palette[2]);
  // The caller already destroyed its button surface. Reset twice before
  // presenting, then check button, keyed swatch and caret over fresh blue.
  adventure_menu_device_reset();
  adventure_menu_device_reset();
  CHECK(SDL_SetRenderDrawColor(renderer, 0, 0, 255, 255));
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[0] == 0xff112233 && pixels[1] == palette[2]);
  CHECK(pixels[stride + 2] == 0xff0000ff && pixels[7 * stride + 6] == palette[2]);
  adventure_menu_clear();
  CHECK(!adventure_menu_select_row(10, 1));
  SDL_SetRenderDrawColor(renderer, 0, 0, 255, 255);
  CHECK(SDL_RenderClear(renderer));
  adventure_menu_render();
  CHECK(SDL_FlushRenderer(renderer));
  CHECK(pixels[7 * stride + 6] == 0xff0000ff);

  // Optional smoke test with a local installation's begin.spr.
  if (argc >= 2)
  {
    size_t size, offset = 0;
    unsigned char *blob = SDL_LoadFile(argv[1], &size);
    CHECK(blob);
    for (int i = 0; i < 18; ++i)
    {
      CHECK(size - offset >= sizeof(EncodedImage));
      sprite = (EncodedImage *)(blob + offset);
      CHECK(sprite->total_size > 0 && (size_t)sprite->total_size <= size - offset);
      if (i >= 14)
        states[i - 14] = sprite;
      offset += sprite->total_size;
    }
    adventure_menu_load(states, palette);
    for (int i = 0; i < 4; ++i)
      CHECK(adventure_menu_place(i, i, 0, 0, 8));
    SDL_free(blob);
  }
  if (argc >= 3)
    CHECK(!test_art_text(argv[2]));
  adventure_renderer_set(NULL);
  CHECK(!adventure_menu_frame_cached());
  SDL_DestroyRenderer(renderer);
  SDL_DestroySurface(surface);
  return 0;
}
