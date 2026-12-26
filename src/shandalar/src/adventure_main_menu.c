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

// FUNCTION: SHANDALAR 0x004be4c4
char *BuildResolutionSpritePath(char *sprite_filename)
{
  switch (global_screen_width)
  {
  case 0x280:
    strcpy(g_ui_message_buffer, "spr\\");
    break;
  case 800:
    strcpy(g_ui_message_buffer, "spr800\\");
    break;
  case 0x400:
    strcpy(g_ui_message_buffer, "spr1024\\");
    break;
  }
  strcat(g_ui_message_buffer, sprite_filename);
  return g_ui_message_buffer;
}

// FUNCTION: SHANDALAR 0x004bbc50
void LoadOpeningMenuSpriteResources(void)
{
  // GLOBAL: SHANDALAR 0x005892b0
  static int gender_map[] = {1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0};

  int iconb_entry_index;
  EncodedImage *iconb_entries[200];
  int dbox_entry_index;
  EncodedImage *dbox_entries[200];
  EncodedImage *sego_sprite_header_ptr; // ebp - 0x988
  EncodedImage *ego_sprite_header_ptr;  // ebp - 0x984
  int tsprite2_entry_index;             // ebp - 0x980
  EncodedImage *tsprite2_entries[200];  // ebp - 0x97c
  int ttsprite_entry_index;             // ebp - 0x65c
  int ttsprite_row_index;               // ebp - 0x658
  int ttsprite_col_index;               // ebp - 0x654
  EncodedImage *ttsprite_entries[200];  // ebp - 0x650
  int worlds_entry_index;               // ebp - 0x330
  EncodedImage *worlds_entries[200];    // ebp - 0x32c
  int location_block_start_index;       // ebp - 0xc
  int inner_index;                      // ebp - 0x8
  int entry_index;                      // ebp - 0x4

  BeginSpriteEncodeSession();
  LoadAdventurePage(1, "endtop.pic");
  g_endtop_banner_sprite = EncodeAdventureSprite(1, 0, 0, 0x95, 0x13);
  FinalizeSpriteEncodeSession();
  ReadSpriteEntryPointers(g_gsprite_sprite_entries, "gsprite.spr");
  ReadSpriteEntryPointers(g_questnew_sprite_entries, "questnew.spr");
  ReadSpriteEntryPointers(g_compnew_sprite_entries, "compnew.spr");
  worlds_entry_index = 0;
  ReadSpriteEntryPointers(worlds_entries, "worlds.spr");
  for (inner_index = 0; inner_index < 4; inner_index = inner_index + 1)
  {
    for (entry_index = 0; entry_index < 0xc; entry_index = entry_index + 1)
    {
      g_world_magic_choice_button_sprite_bank.by_group[inner_index][entry_index] = worlds_entries[worlds_entry_index];
      worlds_entry_index = worlds_entry_index + 1;
    }
  }
  for (entry_index = 0; entry_index < 4; entry_index = entry_index + 1)
  {
    g_main_menu_button_sprites_normal[entry_index] = worlds_entries[worlds_entry_index];
    worlds_entry_index = worlds_entry_index + 1;
    g_main_menu_button_sprites_highlight[entry_index] = worlds_entries[worlds_entry_index];
    worlds_entry_index = worlds_entry_index + 1;
  }
  for (entry_index = 0; entry_index < 4; entry_index = entry_index + 1)
  {
    g_worlds_extra_sprite_entries[entry_index] = worlds_entries[worlds_entry_index];
    worlds_entry_index = worlds_entry_index + 1;
  }
  ReadSpriteEntryPointers(g_asprite_sprite_entries, "asprite.spr");
  ttsprite_entry_index = 0;
  ReadSpriteEntryPointers(ttsprite_entries, "ttsprite.spr");
  for (ttsprite_row_index = 0; ttsprite_row_index < 3; ttsprite_row_index = ttsprite_row_index + 1)
  {
    for (ttsprite_col_index = 0; ttsprite_col_index < 0x10; ttsprite_col_index = ttsprite_col_index + 1)
    {
      g_ttsprite_grid_sprite_entries[ttsprite_row_index * 0x10 + ttsprite_col_index] = ttsprite_entries[ttsprite_entry_index];
      ttsprite_entry_index = ttsprite_entry_index + 1;
    }
  }
  for (ttsprite_col_index = 0; ttsprite_col_index < 6; ttsprite_col_index = ttsprite_col_index + 1)
  {
    g_ttsprite_aux_sprite_entries[ttsprite_col_index] = ttsprite_entries[ttsprite_entry_index];
    ttsprite_entry_index = ttsprite_entry_index + 1;
  }
  for (ttsprite_col_index = 0; ttsprite_col_index < 8; ttsprite_col_index = ttsprite_col_index + 1)
  {
    g_ttsprite_alt_sprite_entries[ttsprite_col_index] = ttsprite_entries[ttsprite_entry_index];
    ttsprite_entry_index = ttsprite_entry_index + 1;
  }
  for (ttsprite_col_index = 0; ttsprite_col_index < 10; ttsprite_col_index = ttsprite_col_index + 1)
  {
    g_ttsprite_extra_sprite_entries[ttsprite_col_index] = ttsprite_entries[ttsprite_entry_index];
    ttsprite_entry_index = ttsprite_entry_index + 1;
  }
  g_ttsprite_special_sprite_a = ttsprite_entries[ttsprite_entry_index];
  ttsprite_entry_index = ttsprite_entry_index + 1;
  g_ttsprite_special_sprite_b = ttsprite_entries[ttsprite_entry_index];
  ttsprite_entry_index = ttsprite_entry_index + 1;
  g_ttsprite_special_sprite_c = ttsprite_entries[ttsprite_entry_index];
  ttsprite_entry_index = ttsprite_entry_index + 1;
  ReadSpriteEntryPointers(g_world_magic_avatar_sprites, "amsprite.spr");

  entry_index = ReadSpriteEntryPointersWithLimit(&g_cstline1_sprite_entries[0][0], BuildResolutionSpritePath("cstline1.spr"), 0x54);
  entry_index = ReadSpriteEntryPointersWithLimit(g_land_tile_sprite_entries, BuildResolutionSpritePath("landtile.spr"), 0x10);
  entry_index = ReadSpriteEntryPointersWithLimit(&g_land_sprite_entries[0][0], BuildResolutionSpritePath("land.spr"), 55);
  entry_index = ReadSpriteEntryPointersWithLimit(&g_sland_sprite_entries[0][0], BuildResolutionSpritePath("sland.spr"), 55);
  entry_index = ReadSpriteEntryPointersWithLimit(&g_land_sprite_entries[11][0], BuildResolutionSpritePath("land2.spr"), 55);
  entry_index = ReadSpriteEntryPointersWithLimit(&g_sland_sprite_entries[11][0], BuildResolutionSpritePath("sland2.spr"), 55);
  entry_index = ReadSpriteEntryPointersWithLimit(g_road_sprite_entries, BuildResolutionSpritePath("roads.spr"), 0xc);

  entry_index = ReadSpriteEntryPointers(&g_location_marker_sprite_entries[0], BuildResolutionSpritePath("locatn01.spr"));
  entry_index += ReadSpriteEntryPointers(&g_location_marker_sprite_entries[entry_index], BuildResolutionSpritePath("locatn02.spr"));
  entry_index += ReadSpriteEntryPointers(&g_location_marker_sprite_entries[entry_index], BuildResolutionSpritePath("locatn03.spr"));
  location_block_start_index = entry_index;
  entry_index += ReadSpriteEntryPointers(&g_location_marker_sprite_entries[entry_index], BuildResolutionSpritePath("locatn04.spr"));

  g_wizard_controlled_town_sprite_entries[1] = g_location_marker_sprite_entries[location_block_start_index + 2];
  g_wizard_controlled_town_sprite_entries[4] = g_location_marker_sprite_entries[location_block_start_index + 3];
  g_wizard_controlled_town_sprite_entries[2] = g_location_marker_sprite_entries[location_block_start_index + 8];
  g_wizard_controlled_town_sprite_entries[0] = g_location_marker_sprite_entries[location_block_start_index + 10];
  g_current_location_marker_sprite = g_location_marker_sprite_entries[location_block_start_index + 6];
  entry_index += ReadSpriteEntryPointers(&g_location_marker_sprite_entries[entry_index], BuildResolutionSpritePath("locatn05.spr"));
  location_block_start_index = entry_index;
  entry_index += ReadSpriteEntryPointers(&g_location_marker_sprite_entries[entry_index], BuildResolutionSpritePath("locatn06.spr"));

  g_wizard_controlled_town_sprite_entries[3] = g_location_marker_sprite_entries[location_block_start_index];

  tsprite2_entry_index = 0;
  ReadSpriteEntryPointers(tsprite2_entries, "tsprite2.spr");
  for (entry_index = 0; entry_index < 6; entry_index = entry_index + 1)
  {
    for (inner_index = 0; inner_index < 2; inner_index = inner_index + 1)
    {
      g_tsprite2_grid_sprite_entries[entry_index * 2 + inner_index] = tsprite2_entries[tsprite2_entry_index];
      tsprite2_entry_index = tsprite2_entry_index + 1;
    }
  }
  memcpy(g_tsprite2_extra_sprite_entries, &tsprite2_entries[tsprite2_entry_index],
         sizeof(g_tsprite2_extra_sprite_entries));
  memcpy(g_tsprite2_overlay_sprite_entries, &tsprite2_entries[tsprite2_entry_index + 13],
         6 * sizeof(g_tsprite2_overlay_sprite_entries[0]));

  for (entry_index = 0; entry_index < 0x20; entry_index = entry_index + 1)
  {
    g_opening_menu_sprite_work_buffer[entry_index].sprites[0] = (EncodedImage *)0;
  }

  entry_index = ReadSpriteEntryPointers(&g_opening_menu_sprite_work_buffer[0x10].sprites[0], BuildResolutionSpritePath((gender_map[g_player_is_male] != 0) ? "ego_f.spr" : "ego_m.spr"));
  ego_sprite_header_ptr = g_opening_menu_sprite_work_buffer[0x10].sprites[0];
  g_ego_sprite_width = ego_sprite_header_ptr->width;
  g_ego_sprite_height = ego_sprite_header_ptr->height;
  g_ego_sprite_draw_height = ego_sprite_header_ptr->top_clip;
  if (g_ego_sprite_height < g_ego_sprite_draw_height)
  {
    g_ego_sprite_draw_height = (g_ego_sprite_height * 2) / 3;
  }

  entry_index = ReadSpriteEntryPointers(&g_opening_menu_sprite_work_buffer[0x11].sprites[0], BuildResolutionSpritePath("sego_f.spr"));
  sego_sprite_header_ptr = g_opening_menu_sprite_work_buffer[0x11].sprites[0];
  g_sego_sprite_width = sego_sprite_header_ptr->width;
  g_sego_sprite_height = sego_sprite_header_ptr->height;
  g_sego_sprite_draw_height = sego_sprite_header_ptr->top_clip;
  if (g_sego_sprite_height < g_sego_sprite_draw_height)
  {
    g_sego_sprite_draw_height = (g_sego_sprite_height * 2) / 3;
  }

  entry_index = ReadSpriteEntryPointers(g_castles_sprite_entries, BuildResolutionSpritePath("castles1.spr"));
  entry_index = ReadSpriteEntryPointersWithLimit(&g_castles_sprite_entries[12], BuildResolutionSpritePath("castles2.spr"), 8);
  entry_index = ReadSpriteEntryPointersWithLimit(g_location07_sprite_entries, BuildResolutionSpritePath("locatn07.spr"), 12);

  dbox_entry_index = 0;
  ReadSpriteEntryPointers(dbox_entries, "dbox.spr");
  for (entry_index = 0; entry_index < 4; entry_index = entry_index + 1)
  {
    for (inner_index = 0; inner_index < 9; inner_index = inner_index + 1)
    {
      g_dialog_box_sprite_bank.frame[entry_index][inner_index] = dbox_entries[dbox_entry_index];
      dbox_entry_index = dbox_entry_index + 1;
    }
  }
  ReadSpriteEntryPointers(g_icons_sprite_entries, "icons.spr");

  iconb_entry_index = 0;
  ReadSpriteEntryPointers(iconb_entries, "iconb.spr");
  for (entry_index = 0; entry_index < 4; entry_index = entry_index + 1)
  {
    g_dialog_box_sprite_bank.icon_rows[entry_index][0] = iconb_entries[iconb_entry_index++];
    g_dialog_box_sprite_bank.icon_rows[entry_index][1] = iconb_entries[iconb_entry_index++];

    for (inner_index = 0; inner_index < 2; inner_index = inner_index + 1)
    {
      g_dialog_box_sprite_bank.icon_rows[entry_index][inner_index + 2] = iconb_entries[iconb_entry_index++];
    }
  }
  if (g_skip_world_sfx_preload == 0)
  {
    ReadSpriteEntryPointers(g_clocknew_sprite_entries, "clocknew.spr");
    ReadSpriteEntryPointers(g_daysnew_sprite_entries, "daysnew.spr");
    ReadSpriteEntryPointers(g_sunmoon_sprite_entries, "Sunmoon.spr");
  }

  LoadAdventurePage(1, "tips.pic");
  BeginSpriteEncodeSession();
  switch (global_screen_width)
  {
  case 640:
    g_tips_frame_sprite = EncodeAdventureSprite(1, 1, 1, 5, 0x10);
    g_tips_icon_sprite = EncodeAdventureSprite(1, 10, 1, 3, 2);
    break;
  case 800:
    g_tips_frame_sprite = EncodeAdventureSprite(1, 1, 0x1d, 6, 0x14);
    g_tips_icon_sprite = EncodeAdventureSprite(1, 10, 0x1d, 5, 3);
    break;
  case 1024:
    g_tips_frame_sprite = EncodeAdventureSprite(1, 1, 0x39, 8, 0x1b);
    g_tips_icon_sprite = EncodeAdventureSprite(1, 10, 0x39, 6, 9);
    break;
  }
  FinalizeSpriteEncodeSession();
}

// FUNCTION: SHANDALAR 0x004ffcb4
int RenderAdvMenuControlDisabled(AdvMenuControl *control)
{
  int previous_state;

  previous_state = control->state;
  g_menu_render_guard = 1;
  control->state = 0;
  control->on_render(control, 3);
  g_menu_render_guard = 0;
  control->state = 3;
  return previous_state;
}

static int ShouldRenderToolbarControl(const AdvMenuControl *control)
{
  return control->state != 3 &&
         (g_menu_render_guard || (g_mouse_x >= control->x && g_mouse_x <= control->x + control->width &&
                                  g_mouse_y >= control->y && g_mouse_y <= control->y + control->height));
}

static void DrawToolbarSprite(int event_type, EncodedImage *sprite,
                              int x, int y, int width, int height)
{
  if (event_type != 2)
  {
    DrawAdventureSprite(g_menu_control_draw_target_page, x, y, width, height, sprite);
    return;
  }

  // Restore the clean sidebar behind the inset pressed image.
  int inset = ScaleUiCoordinate(4);
  int shrink = ScaleUiCoordinate(8);
  BlitAdventureRect(g_page5_window_bounds, x, y, width, height, g_page1_window_bounds, x, y);
  DrawAdventureSprite(g_page1_window_bounds, x + inset, y + inset, width - shrink, height - shrink, sprite);
  BlitAdventureRect(g_page1_window_bounds, x, y, width, height, g_page0_window_bounds, x, y);
}

// FUNCTION: SHANDALAR 0x004ff456
int HandleMainMenuButtonControlEvent(AdvMenuControl *control, int event_type)
{
  if (!ShouldRenderToolbarControl(control))
    return 0;
  DrawToolbarSprite(event_type, control->mode_data[event_type],
                    control->x, control->y, control->width, control->height);
  if (event_type == 2 && control->on_activate)
    control->on_activate(control);
  return 1;
}

// FUNCTION: SHANDALAR 0x004ff652
int HandlePortraitMainMenuControlEvent(AdvMenuControl *control, int event_type)
{
  if (!ShouldRenderToolbarControl(control))
    return 0;
  EncodedImage *sprite = event_type == 0 ? g_face_preview_sprite_selected : g_face_preview_sprite_group[0];
  if (sprite && sprite->width > 0 && sprite->height > 0)
  {
    int height = ScaleUiCoordinate(48);
    int width = ScaleUiCoordinate(sprite->width * 48 / sprite->height);
    DrawToolbarSprite(event_type, sprite, ScaleUiCoordinate(32) - width / 2,
                      ScaleUiCoordinate(262) - height / 2, width, height);
  }
  if (event_type == 2 && control->on_activate)
    control->on_activate(control);
  return 1;
}

// FUNCTION: SHANDALAR 0x004ff888
int HandleWorldMagicChoiceControlEvent(AdvMenuControl *control, int event_type)
{
  static const int avatar_x[] = {108, 191, 270, 350, 433};
  static const int avatar_order[] = {2, 1, 4, 3, 0};
  int choice = control->selection_value - '1';
  if ((unsigned)choice >= 5 || !ShouldRenderToolbarControl(control))
    return 0;

  int slot = 2 * (choice + 1);
  if (!(g_world_magic_bitmap & (1 << slot)) || !g_amulet_inventory[choice])
    return 1;

  const AdvMenuRect *icon = &g_world_magic_icon_rects[slot];
  EncodedImage *sprite = g_world_magic_choice_controls[choice].mode_data[event_type];
  if (event_type != 2)
  {
    DrawAdventureSpriteScaled(g_page0_window_bounds, icon->x, icon->y, sprite, icon->width, icon->height);
    return 1;
  }

  int x = ScaleUiCoordinate(icon->x);
  int y = ScaleUiCoordinate(icon->y);
  int width = ScaleUiCoordinate(icon->width);
  int height = ScaleUiCoordinate(icon->height);
  int inset = ScaleUiCoordinate(4);
  BlitAdventureRect(g_page3_window_bounds, x, y - ScaleUiCoordinate(328), width, height, g_page1_window_bounds, x, y);
  DrawAdventureSpriteScaled(g_page1_window_bounds, icon->x, icon->y,
                            (EncodedImage *)g_world_magic_choice_button_sprite_bank.named.icon[slot],
                            icon->width, icon->height);
  DrawAdventureSprite(g_page1_window_bounds, x + inset, y + inset, width - inset * 2, height - inset * 2, sprite);

  EncodedImage *avatar = g_world_magic_avatar_sprites[0];
  g_page0_window_bounds->font_slot = 4;
  DrawAdventureSpriteScaled(g_page1_window_bounds, avatar_x[choice] - 30, 400 - avatar->height / 2,
                            g_world_magic_avatar_sprites[avatar_order[choice]], avatar->width, avatar->height);
  BlitAdventureRect(g_page1_window_bounds, x, y, width, height, g_page0_window_bounds, x, y);
  if (control->on_activate)
    control->on_activate(control);
  return 1;
}

// FUNCTION: SHANDALAR 0x004ffc5d
int ActivateWorldMagicChoiceControl(AdvMenuControl *control)
{
  ClearInputAndWaitForMouseRelease();
  if (g_pending_ui_action_code == 0)
  {
    g_pending_ui_action_code = control->selection_value;
  }
  g_mouse_button_down_mask = 0;
  PlaySoundEffectOnChannel(g_world_magic_sound_paths[control->selection_value - 0x31], 0xf, 100, 100, 0);
  return 0;
}

// FUNCTION: SHANDALAR 0x004ffd56
int ActivateMainMenuControl(AdvMenuControl *control)
{
  ClearInputAndWaitForMouseRelease();
  if (g_pending_ui_action_code == 0)
  {
    g_pending_ui_action_code = control->selection_value;
  }
  g_mouse_button_down_mask = 0;
  PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
  return 0;
}

// FUNCTION: SHANDALAR 0x004ffda4
int InitializeMainMenuAndWorldMagicChoiceControls(void)
{
  int i;
  int sprite_index;
  int scale_control_index;

  g_menu_saved_window_bounds = *g_page0_window_bounds;

  for (i = 0; i < 4; i = i + 1)
  {
    g_main_menu_controls[i].mode_data[0] = g_main_menu_button_sprites_normal[i];
    g_main_menu_controls[i].mode_data[1] = g_main_menu_button_sprites_highlight[i];
    g_main_menu_controls[i].mode_data[2] = g_main_menu_button_sprites_highlight[i];
    g_main_menu_controls[i].mode_data[3] = g_main_menu_button_sprites_normal[i];
  }

  for (i = 0; i < 5; i = i + 1)
  {
    sprite_index = i * 2 + 2;
    g_world_magic_choice_controls[i].mode_data[0] = g_world_magic_choice_button_sprite_bank.named.normal[sprite_index];
    g_world_magic_choice_controls[i].mode_data[1] = g_world_magic_choice_button_sprite_bank.named.highlight[sprite_index];
    g_world_magic_choice_controls[i].mode_data[2] = g_world_magic_choice_button_sprite_bank.named.highlight[sprite_index];
    g_world_magic_choice_controls[i].mode_data[3] = g_world_magic_choice_button_sprite_bank.named.pressed[sprite_index];
  }

  if (global_screen_width != 0x280)
  {
    for (scale_control_index = 0; scale_control_index < 4; scale_control_index = scale_control_index + 1)
    {
      g_main_menu_controls[scale_control_index].x = (g_main_menu_controls[scale_control_index].x * global_screen_width) / 0x280;
      g_main_menu_controls[scale_control_index].y = (g_main_menu_controls[scale_control_index].y * global_screen_width) / 0x280;
      g_main_menu_controls[scale_control_index].width = (g_main_menu_controls[scale_control_index].width * global_screen_width) / 0x280;
      g_main_menu_controls[scale_control_index].height = (g_main_menu_controls[scale_control_index].height * global_screen_width) / 0x280;
    }
    for (scale_control_index = 0; scale_control_index < 5; scale_control_index = scale_control_index + 1)
    {
      g_world_magic_choice_controls[scale_control_index].x = (g_world_magic_choice_controls[scale_control_index].x * global_screen_width) / 0x280;
      g_world_magic_choice_controls[scale_control_index].y = (g_world_magic_choice_controls[scale_control_index].y * global_screen_width) / 0x280;
      g_world_magic_choice_controls[scale_control_index].width = (g_world_magic_choice_controls[scale_control_index].width * global_screen_width) / 0x280;
      g_world_magic_choice_controls[scale_control_index].height = (g_world_magic_choice_controls[scale_control_index].height * global_screen_width) / 0x280;
    }
  }

  AddMenuControlsToContext(g_main_menu_controls, 4, 0);
  AddMenuControlsToContext(g_world_magic_choice_controls, 5, 0);
  return 1;
}

// FUNCTION: SHANDALAR 0x005631ca
void UpdateWorldMagicUnlockProgress(void)
{
  int required_duel_wins;
  int mapped_world_magic_index;
  int world_magic_duel_win_count;
  int scan_index;
  int wizard_color_index;
  int original_required_duel_wins;
  StatWinData statwin_data = {0};
  int town_count_for_wizard_color;

  for (wizard_color_index = 0; wizard_color_index < 5; wizard_color_index = wizard_color_index + 1)
  {
    world_magic_duel_win_count = 0;
    town_count_for_wizard_color = 0;
    mapped_world_magic_index = MapWizardColorToDisplayIndex(wizard_color_index + 1);
    for (scan_index = 0; scan_index < 0x80; scan_index = scan_index + 1)
    {
      if ((g_town_slots[scan_index].status_and_ruling_wizard & 0xff00) &&
          (((int)g_town_slots[scan_index].status_and_ruling_wizard >> 8) - 1 == wizard_color_index))
      {
        town_count_for_wizard_color = town_count_for_wizard_color + 1;
      }
    }
    statwin_data.town_count_by_color[mapped_world_magic_index] = (unsigned char)town_count_for_wizard_color;
    if (g_world_magic_town_flags[wizard_color_index] != 0)
    {
      statwin_data.progress_by_color[mapped_world_magic_index] = 0;
    }
    else
    {
      required_duel_wins = town_count_for_wizard_color * g_shandalar_difficulty + g_shandalar_difficulty * 5 + 0x1e;
      original_required_duel_wins = required_duel_wins;
      for (scan_index = 0; scan_index < 1000; scan_index = scan_index + 1)
      {
        if ((char)g_duel_victory_log[scan_index] == '\0')
        {
          break;
        }

        if (((int)(char)g_duel_victory_log[scan_index] >> 4) == wizard_color_index + 1)
        {
          world_magic_duel_win_count = world_magic_duel_win_count + 1;
        }
      }
      statwin_data.duel_wins_by_color[mapped_world_magic_index] = world_magic_duel_win_count;
      required_duel_wins = MAX(g_shandalar_difficulty * 5 + 20, required_duel_wins - world_magic_duel_win_count);
      statwin_data.progress_by_color[mapped_world_magic_index] = 0x1e - (original_required_duel_wins - required_duel_wins);
    }
  }
  UpdateStatWindowProgress(&statwin_data);
}

// FUNCTION: SHANDALAR 0x0054cdbd
void RefreshAdventureInterfaceLayout(void)
{
  g_current_world_location = g_pending_world_location = -1;
  g_adventure_ui_layout_dirty = 1;
  if (g_duel_ai_mode_state == 0)
  {
    LoadAdventurePage(1, PTR_s_advinter800_pic_00589de8);
    BlitAdventureRect(g_page1_window_bounds, 0, 0, global_screen_width, global_screen_height, g_page0_window_bounds, 0, 0);
    RenderMenuControlRange(0, 4);
  }

  g_world_scroll_cache_ready = 0;
  if (g_adventure_ui_edge_pages_initialized == 0)
  {
    BlitAdventureRect(g_page1_window_bounds, 0, ScaleUiCoordinate(0x148), ScaleUiCoordinate(0x280), ScaleUiCoordinate(0x1e0) - ScaleUiCoordinate(0x148), g_page3_window_bounds, 0, 0);
    BlitAdventureRect(g_page1_window_bounds, 0, 0, ScaleUiCoordinate(0x40), ScaleUiCoordinate(0x148), g_page5_window_bounds, 0, 0);
    g_adventure_ui_edge_pages_initialized = 1;
  }
}

// FUNCTION: SHANDALAR 0x004bdaad
int FreeOpeningMenuSpriteWorkEntries(int work_entry_index_a, int work_entry_index_b)
{
  if (g_opening_menu_sprite_work_buffer[work_entry_index_a].sprites[0] == (EncodedImage *)0)
  {
    return 0;
  }

  FreeAdventureSprites(g_opening_menu_sprite_work_buffer[work_entry_index_a].sprites[0]);
  FreeAdventureSprites(g_opening_menu_sprite_work_buffer[work_entry_index_b].sprites[0]);
  g_opening_menu_sprite_work_buffer[work_entry_index_a].sprites[0] = (EncodedImage *)0;
  return 0;
}
