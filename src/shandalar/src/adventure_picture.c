#include "platform/gdi_compat.h"
#include "platform/file_io.h"
#include "cardartlib-modded/picture.h"
#include "adventure_layers.h"
#include "shandalar_internal.h"

// The shared legacy library still owns RPBits decoding and sprite storage.
extern void LoadPcxResource(int page, int x, int y, char *path, void *palette);
extern EncodedImage *EncodeSpriteFromPage(int page, int x, int y, unsigned width, int height);
extern void FreeSpriteBlob(void *memory);
extern int *g_sprite_blob_base;
extern int global_pcxw_image_width, global_pcxw_image_height;

void LoadAdventurePicture(int number, int x, int y, char *path, void *palette)
{
  DIBSurface *page = number >= 0 ? g_graphics_pages[number] : NULL;
  SDL_IOStream *io = shandalar_open_file_io(path, "rb");
  if (!io || !picture_has_image_header(io))
  {
    if (io)
      SDL_CloseIO(io);
    LoadPcxResource(number, x, y, path, palette);
    if (page && !x && !y && global_pcxw_image_width >= page->width && global_pcxw_image_height >= page->height)
      adventure_layer_forget(page);
    else if (page)
      adventure_layer_clear(page, (SDL_Rect){x, y, global_pcxw_image_width, global_pcxw_image_height});
    return;
  }

  // Match RpBits_ReadTables: NULL ignores the palette, 1 installs it,
  // and a packet pointer requests a copy without changing the display.
  if (palette)
  {
    RpBitsPalettePacket original;
    if (adventure_original_palette(path, &original))
    {
      if (palette == (void *)1)
        RpBits_ApplyPalette(&original);
      else
        SDL_memcpy(palette, &original, sizeof(original));
    }
    else if (palette != (void *)1 && palette != &g_palette_data_words)
      SDL_memcpy(palette, &g_palette_data_words, sizeof(g_palette_data_words));
  }
  if (!page)
  {
    SDL_CloseIO(io);
    return;
  }
  SDL_Surface *image = picture_decode_image(io);
  if (!image || !adventure_layer_put(page, x, y, image))
    SDL_Log("Cannot load Adventure image %s: %s", path, SDL_GetError());
  SDL_DestroySurface(image);
}

void LoadAdventurePage(int number, char *path)
{
  LoadAdventurePicture(number, 0, 0, path, (void *)1);
}

EncodedImage *EncodeAdventureSprite(int number, int x, int y, int width, int height)
{
  EncodedImage *sprite = EncodeSpriteFromPage(number, x, y, width, height);
  DIBSurface *page = g_graphics_pages[number];
  if (sprite && adventure_layer_has_art(page, (SDL_Rect){x, y, width, height}))
  {
    uint32_t palette[256];
    if (shandalar_dc_copy_palette_argb(global_main_hdc, palette))
      adventure_sprite_attach(sprite, g_sprite_blob_base,
                              adventure_page_region(page, (SDL_Rect){x, y, width, height}, palette, 1));
  }
  return sprite;
}

void FreeAdventureSprites(void *memory)
{
  if (memory)
    adventure_sprite_release(memory);
  FreeSpriteBlob(memory);
}
