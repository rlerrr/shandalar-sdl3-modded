#include "drawcardlib-modded/drawcardlib.h"
#include "platform/asset_manager.h"
#include "platform/gdi_compat.h"
#include "shandalar/src/adventure_imgui.h"
#include <SDL3/SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "%d: %s\n", __LINE__, #expr); return 1; } } while (0)
BOOL WINAPI DrawCardModded_DllMain(HINSTANCE, DWORD, LPVOID);
BOOL WINAPI CardArtModded_DllMain(HINSTANCE, DWORD, LPVOID);
void make_frame(PicHandleNames);

/* This test renders resources without starting any application flow. */
int shandalar_host_run_facemaker(const char* assets, const char* writable) { abort(); }
void shandalar_host_begin_deckbuilder(void) { abort(); }
void shandalar_host_end_deckbuilder(void) { abort(); }
void shandalar_host_begin_duel(void) { abort(); }
void shandalar_host_end_duel(void) { abort(); }
void shandalar_host_pump(void) { }
void adventure_run_dialog(AdventureDialogDraw draw, void* state) { abort(); }
int adventure_draw_debug(void* state) { abort(); }
static void unexpected_popup(const char* message) { fprintf(stderr, "%s\n", message); abort(); }

int main(int argc, char** argv)
{
  setvbuf(stdout, NULL, _IONBF, 0);
  shandalar_set_presentation_guard(unexpected_popup);
  CHECK(argc == 2);
  CHECK(SetCurrentDirectoryA(argv[1]));
  shandalar_assets_set_root(argv[1]);
  shandalar_set_default_font_root(argv[1]);
  snprintf(base_dir, MAX_PATH + 1, "%s", argv[1]);
  CHECK(CardArtModded_DllMain(NULL, DLL_PROCESS_ATTACH, NULL));
  for (int pass = 0; pass < 2; ++pass)
    {
      Uint64 started = SDL_GetTicksNS();
      CHECK(DrawCardModded_DllMain(NULL, DLL_PROCESS_ATTACH, NULL));
      printf("Card graphics initialization: %.1f ms\n", (double)(SDL_GetTicksNS() - started) / 1000000.0);
      for (int i = 0; i <= FRAME_MAX_LOADED; ++i)
        CHECK(pics[i] == NULL);

      HANDLE mana = get_card_image(MANASYMBOLS);
      CHECK(mana != NULL);
      CHECK(get_card_image(MANASYMBOLS) == mana);
      CHECK(pics[CARDBACK] == NULL);
      CHECK(pics[WATERMARKS] == NULL && pics[DFC_SYMBOLS] == NULL);
      for (int i = 0; i <= FRAME_MAX_LOADED; ++i)
        CHECK(i == MANASYMBOLS || pics[i] == NULL);
      BITMAP bitmap;
      CHECK(GetObject(mana, sizeof(bitmap), &bitmap));
      CHECK(bitmap.bmWidth > 0 && bitmap.bmHeight > 0 && bitmap.bmBits != NULL);

      const PicHandleNames composed[] = {FRAME_CLASSIC_SPELL_GREEN, FRAME_MODERN_SPELL_GOLD_WHITE_BLUE};
      for (int i = 0; i < 2; ++i)
        {
          make_frame(composed[i]);
          CHECK(gpics[composed[i]] != NULL);
        }
      CHECK(pics[WATERMARKS] == NULL && pics[DFC_SYMBOLS] == NULL);

      /* Request later frames before earlier aliases; cleanup must free shared
         bitmaps once regardless of the order in which styles are drawn. */
      for (int fs = MAX_FRAMESET; fs >= 0; --fs)
        {
          int frame = configs[fs].cardbk_base;
          HANDLE image = get_card_image(frame);
          CHECK(image != NULL);
          CHECK(get_card_image(frame) == image);
          make_gpic_from_pic(frame);
          CHECK(gpics[frame] != NULL);
          CHECK(GetObject(image, sizeof(bitmap), &bitmap));
          UINT width, height;
          CHECK(GdipGetImageWidth(gpics[frame], &width) == Ok);
          CHECK(GdipGetImageHeight(gpics[frame], &height) == Ok);
          CHECK(width == bitmap.bmWidth && height == bitmap.bmHeight);
        }
      CHECK(get_card_image(WATERMARKS));
      CHECK(watermark_size_x > 0 && watermark_size_y > 0);
      CHECK(pics[DFC_SYMBOLS] == NULL);
      CHECK(DrawCardModded_DllMain(NULL, DLL_PROCESS_DETACH, NULL));
      for (int i = 0; i < MAX_PICHANDLES_PLUS_1; ++i)
        CHECK(pics[i] == NULL && gpics[i] == NULL);
    }
  CHECK(CardArtModded_DllMain(NULL, DLL_PROCESS_DETACH, NULL));
  return 0;
}
