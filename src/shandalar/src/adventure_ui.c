#include "platform/winuser_compat.h"
#include "platform/cheat_options.h"
#include "platform/asset_manager.h"

#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <setjmp.h>
#include <time.h>
#include <errno.h>

#include "platform/legacy_io.h"
#include "defs.h"
#include "shandalar.h"
#include "shandalar_internal.h"
#include "adventure_layers.h"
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

static unsigned int g_ui_tick_wall_base;
static int run_text_menu_core(char *menu_text, int clear_input_before_show, void (*refresh_art)(void));

// FUNCTION: SHANDALAR 0x005501fe
int ScaleUiCoordinate(int value)
{
  return (value * global_screen_width) / 0x280;
}

// FUNCTION: SHANDALAR 0x00412bff
int RunTextMenuAt(char *menu_text, int left_x, int top_y)
{
  g_text_menu_left = left_x;
  g_text_menu_top = top_y;
  g_text_menu_initial_selection = -1;
  return RunTextMenuCore(menu_text, 1);
}

// FUNCTION: SHANDALAR 0x00412bae
int RunTextMenuAtScaled(char *menu_text, int x_320_scale, unsigned int y_200_scale)
{
  return RunTextMenuAt(menu_text, (global_screen_width * x_320_scale) / 0x140,
                       (int)((y_200_scale - (y_200_scale & 1)) * global_screen_height) / 200 + (y_200_scale & 1));
}

int RunTextMenuAtScaledWithArtRefresh(char *menu_text, int x, unsigned int y,
                                    void (*refresh_art)(void))
{
  g_text_menu_left = (global_screen_width * x) / 0x140;
  g_text_menu_top = (int)((y - (y & 1)) * global_screen_height) / 200 + (y & 1);
  g_text_menu_initial_selection = -1;
  return run_text_menu_core(menu_text, 1, refresh_art);
}

// FUNCTION: SHANDALAR 0x00412c37
int RunTextMenuCore(char *menu_text, int clear_input_before_show)
{
  return run_text_menu_core(menu_text, clear_input_before_show, NULL);
}

static int run_text_menu_core(char *menu_text, int clear_input_before_show, void (*refresh_art)(void))
{
  unsigned int art_revision = shandalar_assets_revision();
  int selected_menu_entry;
  int key_code;
  int current_menu_entry;
  int next_menu_entry;
  int done;
  int line_height_copy;
  int previous_menu_entry;
  char timer_text[4];
  int line_height;
  int timer_seconds_left;
  int mouse_active;
  int mouse_drag_active;
  int last_timer_seconds;

  if ((clear_input_before_show != 0) && (g_text_menu_abort_requested == 0))
  {
    ClearInputAndWaitForMouseRelease();
  }

  previous_menu_entry = -1;
  selected_menu_entry = previous_menu_entry;
  g_text_menu_mouse_active = 0;
  g_text_menu_mouse_released = g_text_menu_mouse_active;
  if (g_legacy_mouse_active == 0)
  {
    if (selected_menu_entry == -1)
    {
      if (g_text_menu_ok_mode == 0)
      {
        if (g_text_menu_force_cancel == 0)
        {
          selected_menu_entry = 0;
        }
      }
    }
  }
  g_text_menu_finish_flash = 0;
  selected_menu_entry = g_text_menu_finish_flash;
  if (g_text_menu_initial_selection != -1)
  {
    selected_menu_entry = g_text_menu_initial_selection;
  }

  g_text_menu_first_option_line = -1;
  g_text_menu_needs_layout = 1;
  g_text_menu_hovered_selection = -1;
  g_text_menu_line_height = GetFontLineHeight(g_page0_window_bounds->font_slot);
  current_menu_entry = 3;
  line_height = 0x16;
  g_text_menu_color_base = 0xff;
  if (g_shandalar_state_00789934 == 0)
  {
    line_height = -1;
  }
  line_height_copy = g_text_menu_line_height;

  mouse_active = 0;
  mouse_drag_active = 0;
  done = mouse_active;
  HideMouseCursorNested();
  DrawTextMenu(menu_text, g_text_menu_initial_selection);
  ShowMouseCursorNested();

  if (g_text_menu_abort_requested != 0)
  {
    g_text_menu_abort_requested = 0;
    return -1;
  }

  if (g_text_menu_timeout_seconds != -1)
  {
    ConsumeUiTickCount();
    last_timer_seconds = -1;
  }

  do
  {
    g_text_menu_needs_layout = 0;
    g_mouse_button_mask_snapshot = 0;
    if (g_random_seed_initialized == 0)
    {
      SeedRandomFromTickCount();
    }

    if (g_text_menu_timeout_seconds != -1)
    {
      timer_seconds_left = g_text_menu_timeout_seconds - GetUiTickCount() / (g_game_time_scale * 0x3c);
      if (timer_seconds_left == 0)
      {
        selected_menu_entry = -1;
        done = 1;
      }
      if (timer_seconds_left != last_timer_seconds)
      {
        strcpy(timer_text, _itoa(timer_seconds_left, g_text_menu_timer_itoa_buffer, 10));
        FillAdventureRect(g_page0_window_bounds, g_text_menu_right - 0xe, g_text_menu_top + 4, 0xc, 7, 0xbc);
        DrawCenteredTextLineClamped(timer_text, g_text_menu_right - 8, g_text_menu_top + 5, 0xff);
        last_timer_seconds = timer_seconds_left;
      }
    }

    UpdateMouseSnapshot();
    if (refresh_art && art_revision != shandalar_assets_revision()) {
      art_revision = shandalar_assets_revision();
      refresh_art();
      DrawTextMenu(menu_text, selected_menu_entry);
    }
    if ((g_mouse_button_mask_snapshot != 0) || (mouse_active != 0))
    {
      g_text_menu_mouse_active = 1;
      mouse_active = g_text_menu_mouse_active;
      if (g_mouse_button_mask_snapshot == 2)
      {
        g_text_menu_mouse_released = 1;
      }

      if ((g_mouse_button_down_mask & 1U) != 0)
      {
        mouse_drag_active = 1;
      }

      selected_menu_entry = TextMenuOptionAtPoint(menu_text, g_mouse_x_snapshot, g_mouse_y_snapshot);

      if ((g_text_menu_disabled_option_mask & (1 << (unsigned char)selected_menu_entry)) != 0)
      {
        selected_menu_entry = previous_menu_entry;
      }

      if (mouse_drag_active != 0 && (g_mouse_button_down_mask & 1U) == 0)
      {
        if (selected_menu_entry != -1 || g_text_menu_option_count <= 1)
        {
          done = 1;
        }
        mouse_drag_active = 0;
      }
      else if ((g_mouse_button_mask_snapshot & 1U) != 0 && (g_mouse_button_down_mask & 1U) == 0)
      {
        if (selected_menu_entry != -1 || g_text_menu_option_count <= 1)
        {
          done = 1;
        }
      }
    }
    else
    {
      if (HasQueuedKeyInput() != 0)
      {
        key_code = PopNormalizedQueuedKeyInput();
        switch (key_code)
        {
        case 0x5000:
          if (g_text_menu_option_count - 1 > selected_menu_entry)
          {
            selected_menu_entry = selected_menu_entry + 1;
          }
          break;
        case 0x4800:
          if (0 < selected_menu_entry)
          {
            selected_menu_entry = selected_menu_entry - 1;
          }
          break;
        case 0xd:
        case 0x20:
          if ((g_text_menu_disabled_option_mask & (1 << (unsigned char)selected_menu_entry)) == 0)
          {
            done = 1;
          }
          break;
        case 0x1b:
          selected_menu_entry = -1;
          done = 1;
          break;
        default:
          for (next_menu_entry = selected_menu_entry + 1; next_menu_entry < 0x20; next_menu_entry = next_menu_entry + 1)
          {
            if ((g_text_menu_hotkey_by_option[next_menu_entry] != -1) &&
                ((((int)(char)g_text_menu_hotkey_by_option[next_menu_entry] ^ (key_code & 0x1f)) & 0x1f) == 0))
            {
              selected_menu_entry = next_menu_entry;
              break;
            }
          }
          break;
        }
      }
    }

    if ((selected_menu_entry < 0) || (g_text_menu_option_count <= selected_menu_entry) || (g_text_menu_ok_mode != 0) || (g_text_menu_force_cancel != 0))
    {
      selected_menu_entry = -1;
    }

    if (previous_menu_entry != selected_menu_entry)
    {
      DrawTextMenu(menu_text, selected_menu_entry);
      previous_menu_entry = selected_menu_entry;
      g_text_menu_hovered_selection = previous_menu_entry;
    }
  } while (!done);

  g_text_menu_finish_flash = 1;
  if (selected_menu_entry != -1)
  {
    HideMouseCursorNested();
    DrawTextMenu(menu_text, selected_menu_entry);
    ShowMouseCursorNested();
  }
  else
  {
    g_text_menu_mouse_released = 0;
  }
  g_text_menu_timeout_seconds = -1;
  g_text_menu_last_selection = g_text_menu_timeout_seconds;
  g_text_menu_initial_selection = g_text_menu_last_selection;
  g_text_menu_show_ok_button = 0;
  g_text_menu_force_cancel = g_text_menu_show_ok_button;
  g_text_menu_disabled_option_mask = g_text_menu_force_cancel;
  g_text_menu_caret_prefix_mask = g_text_menu_disabled_option_mask;
  return selected_menu_entry;
}

// FUNCTION: SHANDALAR 0x00430e00
void DrawAdventureLine(FacemakerWindowBounds *dst, int x1, int y1, int x2, int y2, int color)
{
  if (dst->page_number != 0)
  {
    DIBSurface *page = g_graphics_pages[dst->page_number];
    uint32_t palette[256];
    if (page && shandalar_dc_copy_palette_argb(page->hTempDC, palette) &&
        adventure_page_line(page, x1, y1, x2, y2, palette, AdventurePenColor(color)))
      return;
  }
  else if (BeginAdventureCanvas(dst))
  {
    int ok = color < 0 ? adventure_canvas_pen(x1, y1, x2, y2, AdventurePenColor(color))
                       : adventure_canvas_line(x1, y1, x2, y2, color);
    if (adventure_canvas_end() && ok)
      return;
  }
  SDL_Log("Adventure line failed: %s", SDL_GetError());
}

// The original frame uses a fixed 16-pixel grid, even for custom sprite banks.
static void TileDialogPiece(FacemakerWindowBounds *dst, int x, int y, int columns, int rows, EncodedImage *piece)
{
  if (!piece || columns <= 0 || rows <= 0)
    return;
  SDL_Rect area = {x, y, columns * 16, rows * 16};
  if (piece->width == 16 && piece->height == 16 && !adventure_sprite_image(piece) &&
      adventure_page_tile(g_graphics_pages[dst->page_number], area, piece))
    return;
  for (int row = 0; row < rows; ++row)
    for (int col = 0; col < columns; ++col)
      DrawAdventureSpriteUnscaled(dst, x + col * 16, y + row * 16, piece);
}

// FUNCTION: SHANDALAR 0x004138bd
int DrawTiledDialogBoxFrame(int x, int y, int width, int height, int frame_style)
{
  int tile_columns;
  int tile_rows;

  x -= 4;
  y -= 4;
  width += 8;
  height += 8;

  tile_columns = (width + 0xf) / 0x10;
  tile_rows = (height + 0xf) / 0x10;
  x -= ((tile_columns << 4) - width) / 2;
  y -= ((tile_rows << 4) - height) / 2;

  FacemakerWindowBounds scratch = *g_page1_window_bounds;
  scratch.page_number = 1;
  EncodedImage **pieces = g_dialog_box_sprite_bank.frame[frame_style];
  int right = x + tile_columns * 16 - 6;
  int bottom = y + tile_rows * 16 - 6;
  FillAdventureRect(&scratch, x, y, tile_columns * 16, tile_rows * 16, 0xe3);
  TileDialogPiece(&scratch, x, y, tile_columns, tile_rows, pieces[0]);
  TileDialogPiece(&scratch, x, y - 10, tile_columns, 1, pieces[5]);
  TileDialogPiece(&scratch, x, bottom, tile_columns, 1, pieces[7]);
  TileDialogPiece(&scratch, x - 10, y, 1, tile_rows, pieces[8]);
  TileDialogPiece(&scratch, right, y, 1, tile_rows, pieces[6]);
  DrawAdventureSpriteUnscaled(&scratch, x - 10, y - 10, pieces[1]);
  DrawAdventureSpriteUnscaled(&scratch, right, y - 10, pieces[2]);
  DrawAdventureSpriteUnscaled(&scratch, x - 10, bottom, pieces[3]);
  DrawAdventureSpriteUnscaled(&scratch, right, bottom, pieces[4]);

  g_page0_window_bounds->page_number = 0;
  BlitAdventureRect(&scratch, x - 10, y - 10, tile_columns * 16 + 20, tile_rows * 16 + 20,
                    g_page0_window_bounds, x - 10, y - 10);
  return 0;
}

// FUNCTION: SHANDALAR 0x004136ab
void DrawDialogBoxFrameAutoStyle(int x, int y, int width, int height, int unk1)
{
  if (g_text_box_frame_color_override != 0)
  {
    g_town_dialog_callback(x, y, width, height, g_text_box_frame_color_override);
    g_text_box_frame_color_override = 0;
  }
  else
  {
    g_town_dialog_callback(x, y, width, height, (y / 8) & 3);
  }
}

// FUNCTION: SHANDALAR 0x00430e2d
void DrawTextLineClamped(char *text, int x, int y, int color_index)
{
  if (x < 0)
  {
    x = 0;
  }
  if (y < 0)
  {
    y = 0;
  }

  if (global_screen_width <= x + MeasureTextLineWidth(text))
  {
    x = global_screen_width - 1 - MeasureTextLineWidth(text);
  }

  if (global_screen_height <= y + GetFontLineHeight(g_page0_window_bounds->font_slot))
  {
    y = global_screen_height - 1 - GetFontLineHeight(g_page0_window_bounds->font_slot);
  }

  g_page0_window_bounds->text_color = color_index;
  DrawTextLine(g_page0_window_bounds, x, y, text);
}

// FUNCTION: SHANDALAR 0x00413796
static void DrawRectangleBorder(int x, int y, int width, int height, int color_index)
{
  DrawAdventureLine(g_page0_window_bounds, x, y, width + x, y, color_index);
  DrawAdventureLine(g_page0_window_bounds, x, height + y, width + x, height + y, color_index);
  DrawAdventureLine(g_page0_window_bounds, width + x, y, width + x, height + y, color_index);
  DrawAdventureLine(g_page0_window_bounds, x, y, x, height + y, color_index);
}

// FUNCTION: SHANDALAR 0x00430ef4
void DrawTextLineNoShadow(char *text, int x, int y, int color_index)
{
  g_page0_window_bounds->draw_shadow_enabled = 0;
  DrawTextLineClamped(text, x, y, color_index);
  g_page0_window_bounds->draw_shadow_enabled = 1;
}

// FUNCTION: SHANDALAR 0x004310e8
int MeasureTextLineWidth(char *text)
{
  unsigned char *cursor = text;
  int font_slot = g_page0_window_bounds->font_slot;
  int result = 0;
  while (*cursor)
  {
    result += GetFontCharWidth(font_slot, *cursor++);
  }
  return result;
}

// FUNCTION: SHANDALAR 0x0043104f
void DrawCenteredTextLineClamped(char *text, int center_x, int y, int color_index)
{
  center_x -= MeasureTextLineWidth(text) / 2;
  g_page0_window_bounds->draw_shadow_enabled = 0;
  DrawTextLineClamped(text, center_x, y, color_index);
  g_page0_window_bounds->draw_shadow_enabled = 1;
}

// FUNCTION: SHANDALAR 0x004ce97d
int GetUiTickCount(void)
{
  /* SDL compatibility timers fire while pumping messages.  The duel engine
     can run CPU-bound searches without pumping, so use elapsed wall time. */
  return (int)((GetTickCount() / g_timer_period_ms) - g_ui_tick_wall_base);
}

// FUNCTION: SHANDALAR 0x004ce955
int ConsumeUiTickCount(void)
{
  int queued_ticks;

  queued_ticks = (int)((GetTickCount() / g_timer_period_ms) - g_ui_tick_wall_base);
  g_ui_tick_wall_base = GetTickCount() / g_timer_period_ms;
  return queued_ticks;
}

// FUNCTION: SHANDALAR 0x0041318b
int DrawTextMenu(char *menu_text, int selected_option)
{
  int text_color;      // ebp - 0x14
  int highlight_color; // ebp - 0x18
  int line_idx;        // ebp - 0x10
  int menu_bottom;     // ebp - 0xc
  int menu_option_idx; // ebp - 0x8
  int line_width;      // ebp - 0x4

  g_text_menu_line_offsets[0] = 0;
  if (g_text_menu_needs_layout == 1)
  {
    g_text_menu_line_height = GetFontLineHeight(g_page0_window_bounds->font_slot);
    for (line_idx = 0; line_idx < 0x20; line_idx = line_idx + 1)
    {
      g_text_menu_hotkey_by_option[line_idx] = -1;
    }

    menu_option_idx = 0;
    g_text_menu_line_count = menu_option_idx;
    line_width = g_text_menu_line_count;
    g_text_menu_max_line_width = line_width;
    for (line_idx = 0; line_idx < (int)strlen(menu_text); line_idx = line_idx + 1)
    {
      if (menu_text[line_idx] == '\n')
      {
        if (g_text_menu_max_line_width < line_width)
        {
          g_text_menu_max_line_width = line_width;
        }
        line_width = 0;
        g_text_menu_line_count = g_text_menu_line_count + 1;
        g_text_menu_line_offsets[g_text_menu_line_count] = line_idx + 1;
      }
      else
      {
        if ((line_width == 0) && ((menu_text[line_idx] == ' ') || (menu_text[line_idx] == '_')))
        {
          if (menu_option_idx < 0x20)
          {
            g_text_menu_hotkey_by_option[menu_option_idx] = menu_text[line_idx + 1];
          }
          if (g_text_menu_first_option_line == -1)
          {
            g_text_menu_first_option_line = g_text_menu_line_count;
          }
          menu_option_idx = menu_option_idx + 1;
        }
        line_width = line_width + GetFontCharWidth(g_page0_window_bounds->font_slot, menu_text[line_idx]);
      }
    }

    g_text_menu_line_count = ClampIntToRange(g_text_menu_line_count, 0, (global_screen_height - g_text_menu_top) / (g_text_menu_line_height + 8));
    {
      int current_y = g_text_menu_top + 10;
      for (line_idx = 0; line_idx < g_text_menu_line_count; line_idx++)
      {
        g_text_menu_line_y[line_idx] = current_y;
        if ((menu_text[g_text_menu_line_offsets[line_idx]] == ' ') || (menu_text[g_text_menu_line_offsets[line_idx]] == '_'))
        {
          current_y += g_text_menu_line_height + 8;
        }
        else if ((line_idx + 1 < g_text_menu_line_count) &&
                 ((menu_text[g_text_menu_line_offsets[line_idx + 1]] == ' ') ||
                  (menu_text[g_text_menu_line_offsets[line_idx + 1]] == '_')))
        {
          current_y += g_text_menu_line_height + 8;
        }
        else
        {
          current_y += g_text_menu_line_height;
        }
      }
      menu_bottom = current_y + 4;
    }
    if (g_text_menu_left == -1)
    {
      g_text_menu_left = 0xa0 - (g_text_menu_max_line_width + 16) / 2;
    }
    g_text_menu_right = g_text_menu_max_line_width + g_text_menu_left + 16;
    if (g_text_menu_show_ok_button != 0)
    {
      menu_bottom = menu_bottom + 2;
    }
    if (menu_text[strlen(menu_text) - 1] != '\n')
    {
      menu_option_idx = menu_option_idx - 1;
    }
    g_text_menu_option_count = menu_option_idx;
    DrawDialogBoxFrameAutoStyle(g_text_menu_left, g_text_menu_top, g_text_menu_right - g_text_menu_left, menu_bottom - g_text_menu_top, 0xe3);
    if (g_text_menu_ok_mode != 0)
    {
      DrawTextLineClamped("OK", g_text_menu_right - 0x11, menu_bottom - 8, 0xfe);
      DrawRectangleBorder(g_text_menu_right - 0x14, menu_bottom - 10, 0x14, 10, 0xfe);
    }
  }

  if ((*menu_text == ' ') || (*menu_text == '_'))
  {
    menu_option_idx = 0;
  }
  else
  {
    menu_option_idx = -1;
  }

  g_text_menu_color_base = g_text_menu_color_normal;
  g_page0_window_bounds->text_color = g_text_menu_color_base;
  for (line_idx = 0; g_text_menu_line_count > line_idx; line_idx = line_idx + 1)
  {
    if ((g_text_menu_needs_layout != 0) || (menu_option_idx == g_text_menu_hovered_selection) || (menu_option_idx == selected_option))
    {
      menu_text[g_text_menu_line_offsets[line_idx + 1] - 1] = '\0';
      if ((menu_option_idx >= 0) && ((g_text_menu_caret_prefix_mask & (1 << ((unsigned char)menu_option_idx))) != 0))
      {
        menu_text[g_text_menu_line_offsets[line_idx]] = '^';
        if ((g_text_menu_finish_flash != 0) && (menu_option_idx == selected_option))
        {
          DrawTextLineNoShadow(menu_text + g_text_menu_line_offsets[line_idx], g_text_menu_left + 10, g_text_menu_line_y[line_idx], 0xff);
        }
        else
        {
          if (menu_option_idx >= 0)
          {
            if (menu_option_idx == selected_option)
            {
              highlight_color = g_text_menu_color_selected;
            }
            else
            {
              highlight_color = g_text_menu_color_normal;
            }
          }
          else
          {
            highlight_color = g_text_menu_color_base;
          }
          DrawTextLineNoShadow(menu_text + g_text_menu_line_offsets[line_idx], g_text_menu_left + 10, g_text_menu_line_y[line_idx], highlight_color);
        }
        menu_text[g_text_menu_line_offsets[line_idx]] = ' ';
      }
      else
      {
        if (menu_option_idx >= 0)
        {
          if (menu_option_idx == selected_option)
          {
            text_color = g_text_menu_color_selected;
          }
          else
          {
            text_color = g_text_menu_color_normal;
          }
        }
        else
        {
          text_color = g_text_menu_color_base;
        }
        DrawTextLineNoShadow(menu_text + g_text_menu_line_offsets[line_idx], g_text_menu_left + 10, g_text_menu_line_y[line_idx], text_color);
      }
      menu_text[g_text_menu_line_offsets[line_idx + 1] - 1] = '\n';
    }

    if ((menu_text[g_text_menu_line_offsets[line_idx + 1]] == ' ') || (menu_text[g_text_menu_line_offsets[line_idx + 1]] == '_'))
    {
      menu_option_idx = menu_option_idx + 1;
    }
  }
  return selected_option;
}

// FUNCTION: SHANDALAR 0x0046ed03
void ShowMouseCursorNested(void)
{
  g_cursor_visibility_depth = g_cursor_visibility_depth + 1;
  if ((g_legacy_mouse_active != 0) && (g_cursor_visibility_depth == 1))
  {
    ShowMouseCursor();
  }
}

// FUNCTION: SHANDALAR 0x0046ed33
void HideMouseCursorNested(void)
{
  if ((g_legacy_mouse_active != 0) && (g_cursor_visibility_depth == 1))
  {
    HideMouseCursor();
  }
  g_cursor_visibility_depth = g_cursor_visibility_depth - 1;
}

// FUNCTION: SHANDALAR 0x00500321
int BeginMenuContext(void)
{
  g_menu_context_index = g_menu_context_index + 1;
  g_menu_current_control_index = -1;
  g_menu_prev_control_index = -1;
  ResetMenuContext(g_menu_context_index);
  return g_menu_context_index;
}

// FUNCTION: SHANDALAR 0x005000fb
int ResetMenuContext(int context_index)
{
  g_menu_control_count_by_context[context_index] = 0;
  g_menu_allow_arrow_nav_by_context[context_index] = 1;
  return 0;
}

// FUNCTION: SHANDALAR 0x0050014e
int AddMenuControlsToContext(AdvMenuControl *controls, int control_count, int context_index)
{
  int write_index;
  int i;

  g_menu_render_guard = 1;
  write_index = g_menu_control_count_by_context[context_index];
  for (i = 0; i < control_count; write_index++, i++)
  {
    g_menu_controls_by_context[context_index][write_index] = &controls[i];
  }
  g_menu_control_count_by_context[context_index] = g_menu_control_count_by_context[context_index] + control_count;
  g_menu_render_guard = 0;
  return g_menu_control_count_by_context[context_index];
}

// FUNCTION: SHANDALAR 0x0050027e
int RenderMenuControlRange(int first_index, int count)
{
  int i;
  int limit;

  limit = MIN(g_menu_control_count_by_context[g_menu_context_index], first_index + count);

  g_menu_render_guard = 1;
  for (i = first_index; i < limit; i = i + 1)
  {
    g_menu_controls_by_context[g_menu_context_index][i]->on_render(g_menu_controls_by_context[g_menu_context_index][i], 0);
  }
  g_menu_render_guard = 0;
  return 1;
}

// FUNCTION: SHANDALAR 0x0050035e
int EndMenuContext(void)
{
  ResetMenuContext(g_menu_context_index);
  if (g_menu_context_index == 0)
  {
    g_menu_context_index = 0;
  }
  else
  {
    g_menu_context_index = g_menu_context_index - 1;
  }
  g_menu_current_control_index = -1;
  g_menu_prev_control_index = -1;
  return g_menu_context_index;
}

// FUNCTION: SHANDALAR 0x004ce992
void DelayUiTicks(int delay)
{
  int start = GetUiTickCount();
  do
  {
    PumpOpeningMenuWait();
  } while ((GetUiTickCount() - start) < (delay / 2));
}

static SDL_Rect adventure_clip(const FacemakerWindowBounds *dst)
{
  return (SDL_Rect){dst->clip_left, dst->clip_top, dst->max_x - dst->clip_left + 1, dst->max_y - dst->clip_top + 1};
}

int BeginAdventureCanvas(FacemakerWindowBounds *dst)
{
  uint32_t palette[256];
  int pitch;
  if (dst->page_number != 0 || !g_graphics_pages[0] || g_graphics_pages[0]->hTempDC != global_main_hdc)
    return 0;
  void *pixels = shandalar_dc_screen_pixels(global_main_hdc, global_screen_width, global_screen_height, &pitch);
  SDL_Rect clip = adventure_clip(dst);
  return pixels && shandalar_dc_copy_palette_argb(global_main_hdc, palette) &&
         adventure_canvas_begin(pixels, global_screen_width, global_screen_height, pitch, palette, clip);
}

// Card art can contain colors outside the active palette. Keep those pixels
// intact while a confirmation panel covers the screen.
AdventureBackground SaveAdventureBackground(int x, int y, int width, int height)
{
  SDL_Rect bounds = {0, 0, global_screen_width, global_screen_height};
  SDL_Rect area = {x, y, width, height}, visible;
  AdventureBackground saved = {0};
  if (SDL_GetRectIntersection(&bounds, &area, &visible) && BeginAdventureCanvas(g_page0_window_bounds))
  {
    saved = (AdventureBackground){adventure_canvas_capture(visible), visible.x, visible.y, visible.w, visible.h};
    adventure_canvas_end();
  }
  return saved;
}

void FinishAdventureBackground(AdventureBackground saved, int restore)
{
  if (restore && saved.pixels && BeginAdventureCanvas(g_page0_window_bounds))
  {
    adventure_canvas_blit(saved.pixels, (SDL_Rect){saved.x, saved.y, saved.width, saved.height});
    adventure_canvas_end();
  }
  SDL_DestroySurface(saved.pixels);
}

void ClearAdventureScreen(int color)
{
  // The viewport may be temporarily redirected to a scratch page.
  FacemakerWindowBounds screen = {0, 0, 0, global_screen_width - 1, global_screen_height - 1};
  FillAdventureRect(&screen, 0, 0, global_screen_width, global_screen_height, color);
}

void FillAdventureRect(FacemakerWindowBounds *dst, int x, int y, int width, int height, int color)
{
  SDL_Rect area = {x, y, width, height};
  if (dst->page_number != 0)
  {
    if (adventure_page_fill(g_graphics_pages[dst->page_number], area, color))
      return;
  }
  else if (BeginAdventureCanvas(dst))
  {
    int ok = adventure_canvas_fill(area, color);
    if (adventure_canvas_end() && ok)
      return;
  }
  SDL_Log("Adventure fill failed: %s", SDL_GetError());
}

void ScaleAdventureRect(FacemakerWindowBounds *src, int sx, int sy, int sw, int sh,
                        FacemakerWindowBounds *dst, int x, int y, int width, int height)
{
  DIBSurface *from = g_graphics_pages[src->page_number];
  SDL_Rect area = {sx, sy, sw, sh};
  SDL_Rect target = {x, y, width, height};
  if (dst->page_number != 0)
  {
    DIBSurface *to = g_graphics_pages[dst->page_number];
    if (to && adventure_page_scale(from, area, to, target))
      return;
  }
  else if (BeginAdventureCanvas(dst))
  {
    int ok = adventure_page_scale(from, area, NULL, target);
    if (adventure_canvas_end() && ok)
      return;
  }
  SDL_Log("Adventure scale failed: %s", SDL_GetError());
}

static int DrawPageArtwork(DIBSurface *page, SDL_Rect clip, SDL_Rect target, EncodedImage *sprite)
{
  SDL_Surface *image = adventure_sprite_image(sprite);
  uint32_t palette[256];
  return page && image && shandalar_dc_copy_palette_argb(global_main_hdc, palette) &&
         adventure_layer_draw(page, clip, target, image, palette);
}

void DrawAdventureSpriteUnscaled(FacemakerWindowBounds *dst, int x, int y, EncodedImage *sprite)
{
  if (!sprite)
    return;
  // Unscaled frame pieces extend beyond the visit's temporary clip.
  DIBSurface *page = g_graphics_pages[dst->page_number];
  if (dst->page_number == 0)
  {
    FacemakerWindowBounds screen = *dst;
    screen.clip_left = screen.clip_top = 0;
    screen.max_x = global_screen_width - 1;
    screen.max_y = global_screen_height - 1;
    DrawAdventureSprite(&screen, x, y, sprite->width, sprite->height, sprite);
    return;
  }
  if (!page)
    return;
  SDL_Rect bounds = {0, 0, page->width, page->height};
  if (!DrawPageArtwork(page, bounds, (SDL_Rect){x, y, sprite->width, sprite->height}, sprite) &&
      !adventure_world_sprite(page, bounds, x, y, sprite))
    SDL_Log("Adventure sprite failed: %s", SDL_GetError());
}

void DrawAdventureSprite(FacemakerWindowBounds *dst, int x, int y, int width, int height, EncodedImage *sprite)
{
  if (!sprite || width <= 0 || height <= 0)
    return;
  if (dst->page_number != 0)
  {
    DIBSurface *page = g_graphics_pages[dst->page_number];
    SDL_Rect target = {x, y, width, height};
    if (DrawPageArtwork(page, adventure_clip(dst), target, sprite) ||
        adventure_page_sprite_scaled(page, adventure_clip(dst), target, sprite))
      return;
  }
  else if (BeginAdventureCanvas(dst))
  {
    int ok = adventure_canvas_sprite(sprite, (SDL_Rect){x, y, width, height});
    if (adventure_canvas_end() && ok)
      return;
  }
  SDL_Log("Adventure scaled sprite failed: %s", SDL_GetError());
}

void DrawAdventureSpriteScaled(FacemakerWindowBounds *dst, int x, int y, EncodedImage *sprite, int width, int height)
{
  DrawAdventureSprite(dst, x * global_screen_width / 640, y * global_screen_height / 480,
                width * global_screen_width / 640, height * global_screen_height / 480, sprite);
}

void BlitAdventureRect320(FacemakerWindowBounds *src, int sx, int sy, int width, int height,
                          FacemakerWindowBounds *dst, int x, int y)
{
  BlitAdventureRect(src, sx * global_screen_width / 320, sy * global_screen_height / 240,
                    width * global_screen_width / 320, height * global_screen_height / 240,
                    dst, x * global_screen_width / 320, y * global_screen_height / 240);
}

void BlitAdventureRect(FacemakerWindowBounds *src, int sx, int sy, int width, int height,
                 FacemakerWindowBounds *dst, int x, int y)
{
  SDL_Rect area = {sx, sy, width, height};
  DIBSurface *from = g_graphics_pages[src->page_number];
  DIBSurface *to = g_graphics_pages[dst->page_number];
  if (src->page_number && dst->page_number)
  {
    if (adventure_world_copy(from, area, to, x, y))
      return;
  }
  else if (BeginAdventureCanvas(dst->page_number ? src : dst))
  {
    int ok;
    if (src->page_number)
      ok = adventure_canvas_copy(from, area, x, y, 0);
    else if (dst->page_number)
      ok = adventure_canvas_store(to, area, x, y);
    else
    {
      SDL_Surface *copy = adventure_canvas_capture(area);
      ok = copy && adventure_canvas_blit(copy, (SDL_Rect){x, y, width, height});
      SDL_DestroySurface(copy);
    }
    if (adventure_canvas_end() && ok)
      return;
  }
  SDL_Log("Adventure copy failed: %s", SDL_GetError());
}

// FUNCTION: SHANDALAR 0x004cea4c
LONG ChangeDisplayResolution(DWORD width, DWORD height)
{
  DEVMODEA dev_mode;

  if (height == 0 && width == 0)
  {
    return ChangeDisplaySettingsA((DEVMODEA *)0, 0);
  }

  if (height == 0 || width == 0)
  {
    return -1;
  }

  dev_mode.dmSize = 0x9c;
  dev_mode.dmFields = 0x180000;
  dev_mode.dmPelsWidth = width;
  dev_mode.dmPelsHeight = height;
  return ChangeDisplaySettingsA(&dev_mode, 0);
}

// FUNCTION: SHANDALAR 0x004ceacb
void RestoreDisplayResolution(void)
{
  ChangeDisplayResolution(0, 0);
}

// FUNCTION: SHANDALAR 0x004cea02
unsigned int InitializeSoundPresenceState(void)
{
#ifdef MODERN_FIXES
  g_local_sound_missing = 0;
#else
  g_local_sound_missing = (unsigned int)(FileExists("sound\\locmus1.wav") == 0);
#endif
  g_local_sound_state = 0;
  return 0;
}

// FUNCTION: SHANDALAR 0x004ce9c6
void ShutdownUiTimer(void)
{
  timeKillEvent(g_timer_event_handle);
  timeEndPeriod(g_timer_resolution_ms);
}

// FUNCTION: SHANDALAR 0x004ce9e9
void RestoreSystemPaletteAtExit(void)
{
  SetSystemPaletteUse(global_main_hdc, 1);
}

// FUNCTION: SHANDALAR 0x004ce8cd
void CALLBACK UiTimerTickCallback(UINT uID, UINT uMsg, DWORD dwUser, DWORD dw1, DWORD dw2)
{
  (void)uID;
  (void)uMsg;
  (void)dwUser;
  (void)dw1;
  (void)dw2;

  if (g_timer_thread_handle_ready == 0)
  {
    g_timer_thread_handle_ready = 1;
    g_timer_thread_handle = GetCurrentThread();
    DuplicateHandle(GetCurrentProcess(), g_timer_thread_handle, GetCurrentProcess(), &g_timer_thread_handle, 0x1f03ff, FALSE, 0);
  }

  if (g_sound_loader_busy != 0)
  {
  }
  else
  {
    g_sound_loader_busy = 1;
    update_snd();
    g_sound_loader_busy = 0;
  }
}
