#include "platform/winuser_compat.h"
#include "platform/cheat_options.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#include <time.h>
#include <errno.h>

#include "platform/legacy_io.h"
#include "defs.h"
#include "shandalar/save/save.h"
#include "shandalar.h"
#include "shandalar_internal.h"
#include "magic/src/global_duel_ui_ids.h"
#include "magic/src/global_state.h"
#include "magic/src/global_strings.h"
#include "magic/src/global_other.h"
#include "magic/src/game_support.h"
#include "magic/src/duel_engine.h"
#include "magic/src/shared_startup.h"
#include "shandalar_global_strings.h"
#include "cardartlib/src/assert.h"
#include "cardartlib/src/palette.h"
#include "deckdll/src/card_db.h"
#include "deckdll/src/magsnd.h"
#include "deckdll/src/shared_resources.h"
#include "facemaker/src/facemaker_types.h"
#include "statwin/statwin.h"
#include <drawcardlib/src/pic.h>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif

// FUNCTION: SHANDALAR 0x005019ad
void SaveGameToSlot(int save_slot_index)
{
  int save_drive_index;
  g_save_errno = 0;
  global_saveload_loading = g_save_errno;
  HideMouseCursorNested();
  save_drive_index = GetSaveDriveIndex();
  if (save_drive_index != -1)
  {
    if (save_slot_index == -1)
    {
      ShowMouseCursorNested();
      save_slot_index = RunTextMenuAt(g_ui_message_buffer, 0x30, 0x20);
      HideMouseCursorNested();
    }

    if (save_slot_index != -1)
    {
      g_selected_save_slot_index = save_slot_index;
      g_save_file_path[7] = (char)int_to_hex_digit(save_slot_index);
      g_save_errno = SaveGameWithMessage(g_save_file_path) ? 0 : EIO;
    }
  }
  ShowMouseCursorNested();
}

// FUNCTION: SHANDALAR 0x005031a8
int RunLoadGameMenu(void)
{
  return RunLoadSaveMenu(0);
}

// FUNCTION: SHANDALAR 0x00501b7d
int GetSaveDriveIndex(void)
{
  char current_directory_buffer[0x104];

  if (g_save_path_needs_init == -1)
  {
    GetCurrentDirectoryA(0x100, current_directory_buffer);
    g_save_file_path[0] = current_directory_buffer[0];
  }

  return tolower(g_save_file_path[0]) - 0x61;
}

static int page_fits(const DIBSurface *page, int width, int height)
{
  return page && page->pBits && page->bitsPerPixel == 8 &&
         page->width >= width && page->height >= height;
}

static void copy_pixels(DIBSurface *page, unsigned char *pixels, int width, int height, int loading)
{
  unsigned char *row = page->pBits;
  for (int y = 0; y < height; ++y)
  {
    if (loading) memcpy(row, pixels, width);
    else memcpy(pixels, row, width);
    row += page->width + page->rowPadding;
    pixels += width;
  }
}

static int restore_pages(sve_Adventure *save, const int *ids)
{
  DIBSurface *portrait = g_facemaker_page4_dib;
  if (!page_fits(g_graphics_pages[2], 320, 200)) return 0;
  if (!portrait) portrait = CreateGraphicsPage(4, 276, 170, 8);
  if (!page_fits(portrait, 276, 170)) return 0;

  RestoreAdventure(save, ids);
  copy_pixels(g_graphics_pages[2], save->map.bytes, 320, 200, 1);
  g_graphics_pages[4] = portrait;
  FacemakerWindowBounds bounds = {0};
  AdvMenuRect clip;
  bounds.page_number = 4;
  bounds.max_x = 800;
  bounds.max_y = 600;
  bounds.draw_shadow_enabled = 1;
  bounds.text_color = 15;
  bounds.unk_1c = 4;
  PushGraphicsClipRect(&clip, &bounds, 0, 0, 276, 170);
  copy_pixels(portrait, save->portrait.bytes, 276, 170, 1);
  BuildFacemakerPortraitSprites(&bounds);
  copy_pixels(portrait, save->portrait.bytes, 276, 170, 1);
  g_facemaker_page4_bitmap = portrait->hBitmap;
  g_facemaker_page4_dib = portrait;
  SelectObject(portrait->hTempDC, portrait->hPreviousBitmap);
  g_graphics_pages[4] = NULL;
  return 1;
}

// FUNCTION: SHANDALAR 0x00501e44
int LoadGameFromPath(char *path)
{
  sve_Adventure *save = calloc(1, sizeof(*save));
  int *ids = malloc(SHANDALAR_CARD_DATABASE_CAPACITY * sizeof(*ids));
  int ok = save && ids && ReadAdventureSave(path, save) &&
           ValidateAdventure(save, ids) && restore_pages(save, ids);
  free(ids);
  free(save);
  if (!ok) RunTextMenuAt("Unsupported or damaged save file.\n", 100, 0x50);
  return ok;
}

// FUNCTION: SHANDALAR 0x005020fe
int SaveGameToPath(char *path)
{
  sve_Adventure *save = malloc(sizeof(*save));
  int *ids = malloc(SHANDALAR_CARD_DATABASE_CAPACITY * sizeof(*ids));
  int ok = 0;
  if (save && ids && page_fits(g_graphics_pages[2], 320, 200) &&
      page_fits(g_facemaker_page4_dib, 276, 170) && CaptureAdventure(save))
  {
    if (g_selected_save_slot_index >= 4 && g_selected_save_slot_index < 14)
      snprintf(save->description, sizeof(save->description), "%s",
               g_loadsave_slot_descriptions[g_selected_save_slot_index - 4]);
    save->map.size = sizeof(save->map.bytes);
    save->portrait.size = sizeof(save->portrait.bytes);
    copy_pixels(g_graphics_pages[2], save->map.bytes, 320, 200, 0);
    copy_pixels(g_facemaker_page4_dib, save->portrait.bytes, 276, 170, 0);
    ok = ValidateAdventure(save, ids) && WriteAdventureSave(path, save);
  }
  free(ids);
  free(save);
  if (!ok) RunTextMenuAt("Game NOT saved.\n", 100, 0x50);
  return ok;
}

// FUNCTION: SHANDALAR 0x00501aec
int SaveGameWithMessage(char *save_file_path)
{
  strcpy(g_ui_message_buffer, " ");
  strcat(g_ui_message_buffer, "\n ... save in progress.\n");
  return SaveGameToPath(save_file_path);
}

// FUNCTION: SHANDALAR 0x005226e0
int LoadStatWinDllExports(void)
{
  return 1;
}

// FUNCTION: SHANDALAR 0x004ed135
int RestoreAdventureUiPaletteAndFocus(void)
{
  SetFocus(g_main_window_hwnd);
  LoadPcxIntoPageNoPalette("advfac64.pic");
  ReadPalette("todpal.tr", (char *)0);
  SelectPalette(g_graphics_pages[0]->hTempDC, g_palette_handle, FALSE);
  RealizePalette(g_graphics_pages[0]->hTempDC);
  RecountDeckCardTotals();
  ClearInputAndWaitForMouseRelease();
  return 0;
}

// FUNCTION: SHANDALAR 0x0050318e
int RunSaveMenuAndSelectSlot(void)
{
  return RunLoadSaveMenu(1);
}

// FUNCTION: SHANDALAR 0x00522786
void UnloadStatWinDllExports(void)
{
  statwin_shutdown();
}
