#ifdef SHANDALAR_MOBILE
#include "mobile_host.h"
#endif
#include "platform/gdi_compat.h"
#include "platform/legacy_io.h"
#include "platform/mod_overlay.h"
#include "card_pool.h"
#include "campaign_catalog.h"
#include <SDL3/SDL_filesystem.h>
#include <stdio.h>
#include <string.h>

#include "defs.h"
#include "shandalar.h"
#include "adventure_renderer.h"
#include "shandalar_internal.h"
#include "shandalar/save/save.h"
#include <stdlib.h>
#include "magic/src/global_state.h"
#include "magic/src/global_strings.h"
#include "facemaker/src/face_assets.h"
#include "drawcardlib/src/pic.h"
#include "shandalar_build_version.h"

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif

#ifdef MODERN_FIXES
#endif

extern char *gs_loadsave_0077d1b0[3];
extern HWND g_main_window_hwnd;

static TrueColorSprite *g_name_entry_done_button_sprites[3];
static TrueColorSprite *g_loadsave_cancel_button_sprites[3];

int GetFontStyleSize(int font_id);
void ShandalarLoadPcxIntoPageNoPalette(char *path);
void set_global_base_directory(char *path);
void __cdecl DrawFormattedTextNoShadowCentered(FacemakerWindowBounds *dst, int text_color, int x, int y, char *format, ...);
int Palette_FindNearestEntryIndex(int target_r, int target_g, int target_b, unsigned char *palette_bytes);
void WriteGraphicsScanline(unsigned int *scanline_data, int page_number, int dst_x, int dst_y, unsigned int byte_count);
void DrawLoadSaveButtonText(FacemakerWindowBounds *window, int color, int x, int y, ...);
int RenderAdvMenuControlNormally(AdvMenuControl *control);
int ShowHallBackgroundScreen(void);
int RunNameEntryDialog(char *name_buffer);
int BlitTransparentRuns(FacemakerWindowBounds *src, int src_x, int src_y, unsigned int width, int height, FacemakerWindowBounds *dst, int dst_x, int dst_y);
int ApplyNameEntryKey(char *name_buffer, int key_code, int max_len);
int DrawBlinkingNameCaret(FacemakerWindowBounds *window, int color_index, int caret_x, int caret_y, char *name_buffer, int cursor_pos);
int ApplyPortraitPaletteMap(FacemakerWindowBounds *page, int src_x, int src_y, unsigned int width, int height, char *palette_source_path, char *portrait_path);
int ApplyPortraitTintMap(FacemakerWindowBounds *page, int src_x, int src_y, unsigned int width, int height, unsigned int tint_mask, int tint_mode);
int HandleLoadSaveEscControlEvent(AdvMenuControl *control, int event_type);
int ActivateLoadSaveEscControl(AdvMenuControl *control);
int RenderLoadSaveCancelButton(AdvMenuControl *control, int mode);
int DrawLoadSaveButton(FacemakerWindowBounds *window, EncodedImage **button_sprites, int button_width, int button_height, char *button_text,
                       int font_slot, int visual_state);
int HandleLoadSaveSlotControlEvent(AdvMenuControl *control, int event_type);
int ActivateLoadSaveSlotControl(AdvMenuControl *control);

int HandleOpeningMenuControlEvent(AdvMenuControl *control, int event_type);
int HandleOpeningMenuControlActivate(AdvMenuControl *control);

int SetSelectedMenuValue(AdvMenuControl *control, int event_type);
int ActivateSelectedMenuValue(AdvMenuControl *control);
int HandleEscControlEvent(AdvMenuControl *control, int event_type);
int HandleDifficultyMenuControlEvent(AdvMenuControl *control, int event_type);
int DrawDifficultyMenuEntry(int difficulty_index, int visual_state);
int HandleDifficultyMenuControlActivate(AdvMenuControl *control);
int DrawColorMenuEntry(int color_index, int visual_state);
int HandleColorMenuControlEvent(AdvMenuControl *control, int event_type);
int HandleColorMenuControlActivate(AdvMenuControl *control);
int shandalar_run_facemaker_flow(void);

static void ResetNameEntryDoneButtonSprites(void)
{
  if (g_name_entry_done_button_sprites[0] != 0)
  {
    int i;
    for (i = 0; i < 3; i++)
      FreeTrueColorSprite(g_name_entry_done_button_sprites[i]);
  }
  g_name_entry_done_button_sprites[0] = 0;
  g_name_entry_done_button_sprites[1] = 0;
  g_name_entry_done_button_sprites[2] = 0;
}

static void BuildLoadSaveCancelButtonSprites(void)
{
  EncodedImage *source_sprites[13];
  EncodedImage *source_sprite;
  RpBitsPalettePacket source_palette;
  RpBitsPalettePacket target_palette;
  int source_sprite_indices[3] = {3, 4, 4};
  int i;

  if (g_loadsave_cancel_button_sprites[0] != 0)
  {
    return;
  }

  ReadSpriteEntryPointers(&source_sprites[0], "BuyButtons.spr");
  LoadPcxResource(-1, 0, 0, "buycards.pic", &source_palette);
  for (i = 0; i < 3; i = i + 1)
  {
    source_sprite = source_sprites[source_sprite_indices[i]];
    FillGraphicsRect(g_page1_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height, 0);
    DrawEncodedImageResampled(g_page1_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height, source_sprite);
    g_loadsave_cancel_button_sprites[i] = CaptureTrueColorSprite(
        g_page1_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height,
        source_palette.entry_data);
  }
  LoadPcxResource(-1, 0, 0, "menopt.pic", &target_palette);
  FreeSpriteBlob((void *)source_sprites[0]);
}

static void BuildNameEntryDoneButtonSprites(void)
{
  // Uses page 2 as scratch, which is safe: only called from RunNameEntryDialog via
  // shandalar_run_facemaker_flow (character creation), before the world map exists.

  int i;
  int source_sprite_indices[3] = {3, 4, 4};
  EncodedImage *source_sprites[13];
  EncodedImage *source_sprite;
  RpBitsPalettePacket source_palette;
  RpBitsPalettePacket target_palette;

  if (g_name_entry_done_button_sprites[0] != 0)
  {
    return;
  }

  ReadSpriteEntryPointers(&source_sprites[0], "BuyButtons.spr");
  LoadPcxResource(-1, 0, 0, "buycards.pic", &source_palette);
  for (i = 0; i < 3; i = i + 1)
  {
    source_sprite = source_sprites[source_sprite_indices[i]];
    FillGraphicsRect(g_page2_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height, 0);
    DrawEncodedImageResampled(g_page2_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height, source_sprite);
    g_name_entry_done_button_sprites[i] = CaptureTrueColorSprite(
        g_page2_window_bounds, 0, 0, (int)source_sprite->width, (int)source_sprite->height,
        source_palette.entry_data);
  }
  LoadPcxResource(-1, 0, 0, "namepick.pic", &target_palette);
  FreeSpriteBlob((void *)source_sprites[0]);
}

static void GetNameEntryDoneButtonRect(int *out_x, int *out_y, int *out_w, int *out_h)
{
  TrueColorSprite *sprite;

  BuildNameEntryDoneButtonSprites();
  sprite = g_name_entry_done_button_sprites[0];
  *out_w = sprite ? sprite->width : 0x59;
  *out_h = sprite ? sprite->height : 0x23;
  *out_x = (global_screen_width - *out_w) / 2;
  *out_y = ScaleUiCoordinate(0x12c) + 0x6a + 6;
}

static int GetNameEntryDoneButtonState(void)
{
  int x;
  int y;
  int w;
  int h;

  GetNameEntryDoneButtonRect(&x, &y, &w, &h);
  if (x <= g_mouse_x && g_mouse_x <= x + w && y <= g_mouse_y && g_mouse_y <= y + h)
  {
    return (g_mouse_button_down_mask & 1) ? 2 : 1;
  }
  return 0;
}

static void BeginOpeningScreen(void)
{
  uint32_t palette[256];
  adventure_menu_load(NULL, shandalar_dc_copy_palette_argb(global_main_hdc, palette) ? palette : NULL);
}

static void DrawOpeningButton(int entry, int state, SDL_Rect dst, TrueColorSprite *sprite)
{
  if (!sprite || adventure_menu_button(entry, state, sprite->pixels, sprite->width, sprite->height, dst))
    return;
  DrawTrueColorSpriteResampled(g_page0_window_bounds, dst.x, dst.y, dst.w, dst.h, sprite);
  adventure_menu_invalidate();
}

static void DrawNameEntryDoneButton(void)
{
  int x;
  int y;
  int w;
  int h;
  int state;

  GetNameEntryDoneButtonRect(&x, &y, &w, &h);
  state = GetNameEntryDoneButtonState();
  DrawOpeningButton(1, state, (SDL_Rect){x, y, w, h}, g_name_entry_done_button_sprites[state]);
}

static int IsNameEntryDoneButtonPressed(void)
{
  int x;
  int y;
  int w;
  int h;

  GetNameEntryDoneButtonRect(&x, &y, &w, &h);
  return (g_mouse_button_mask_snapshot & 1) != 0 &&
         (g_mouse_button_down_mask & 1) == 0 &&
         x <= g_mouse_x_snapshot && g_mouse_x_snapshot <= x + w &&
         y <= g_mouse_y_snapshot && g_mouse_y_snapshot <= y + h;
}

#ifdef MODERN_FIXES
void PumpOpeningMenuWait(void)
{
  UpdateMouseSnapshot();
}
#else
void PumpOpeningMenuWait(void)
{
#ifdef __EMSCRIPTEN__
  emscripten_sleep(0);
#else
  SDL_Delay(1);
#endif
}
#endif

// GLOBAL: SHANDALAR 0x005aa424
int g_opening_menu_strings_loaded;
// GLOBAL: SHANDALAR 0x005aa430
EncodedImage *g_opening_menu_icon_state_sprites[4];
// GLOBAL: SHANDALAR 0x005a9d8c
char **g_opening_menu_text_table;
// GLOBAL: SHANDALAR 0x00587378
AdvMenuRect g_opening_menu_entry_rects[5] = {{0xb8, 0x121, 0x109, 0x29}, {0xb8, 0x14a, 0x109, 0x29}, {0xb8, 0x173, 0x109, 0x29}, {0xb8, 0x19c, 0x109, 0x29}, {0xb8, 0xf8, 0x109, 0x29}};
// GLOBAL: SHANDALAR 0x005873c8
int g_opening_menu_icon_size = 0x18;
// GLOBAL: SHANDALAR 0x005873cc
int g_opening_menu_entry_height = 0x29;
// GLOBAL: SHANDALAR 0x005873d0
int g_opening_menu_icon_label_spacing = 0x8c;
// GLOBAL: SHANDALAR 0x005873d8
int g_opening_menu_entry_enabled[5] = {1, 1, 1, 1, 1};
// GLOBAL: SHANDALAR 0x00587d30
char g_opening_menu_esc_hotkeys[] = "Ee\x1b";
// GLOBAL: SHANDALAR 0x00587d34
char g_opening_menu_esc_activate_hotkeys[4] = "\x1b";
// GLOBAL: SHANDALAR 0x00587d38
char g_difficulty_menu_esc_navigate_hotkeys[4] = "\x1b";
// GLOBAL: SHANDALAR 0x00587d3c
char g_difficulty_menu_esc_activate_hotkeys[4] = "\x1b";
// GLOBAL: SHANDALAR 0x00587d40
char g_color_menu_esc_navigate_hotkeys[4] = "\x1b";
// GLOBAL: SHANDALAR 0x00587d44
char g_color_menu_esc_activate_hotkeys[4] = "\x1b";
// GLOBAL: SHANDALAR 0x00781778
int g_name_entry_cursor;
// GLOBAL: SHANDALAR 0x00781774
int g_name_entry_insert_mode;
// GLOBAL: SHANDALAR 0x00789924
DIBSurface *g_facemaker_page4_dib;
// GLOBAL: SHANDALAR 0x00789928
HBITMAP g_facemaker_page4_bitmap;
extern char s_portrait_palette_map_empty_palette_path_0058d3bc[];
extern char s_portrait_palette_map_empty_portrait_path_0058d3c0[];
// GLOBAL: SHANDALAR 0x0058d3b4
char *g_portrait_palette_map_cached_palette_path = s_portrait_palette_map_empty_palette_path_0058d3bc;
// GLOBAL: SHANDALAR 0x0058d3b8
char *g_portrait_palette_map_cached_portrait_path = s_portrait_palette_map_empty_portrait_path_0058d3c0;
// GLOBAL: SHANDALAR 0x0058d3bc
char s_portrait_palette_map_empty_palette_path_0058d3bc[4] = "";
// GLOBAL: SHANDALAR 0x0058d3c0
char s_portrait_palette_map_empty_portrait_path_0058d3c0[4] = "";
// GLOBAL: SHANDALAR 0x00603ef8
RpBitsPalettePacket g_portrait_palette_source_palette;
// GLOBAL: SHANDALAR 0x00603bd0
RpBitsPalettePacket g_portrait_palette_target_palette;
// GLOBAL: SHANDALAR 0x00604218
unsigned char *g_portrait_palette_scan_cursor;
// GLOBAL: SHANDALAR 0x00604220
unsigned char g_portrait_palette_remap_table[0x100];
// GLOBAL: SHANDALAR 0x00604320
unsigned char g_portrait_tint_remap_table[0x100];
// GLOBAL: SHANDALAR 0x00587220
AdvMenuControl g_opening_menu_controls[5] = {
    {0xb8, 0x121, 0x115, 0x28, 0xb8, 0x121, 0x115, 0x28, 1, HandleOpeningMenuControlEvent, HandleOpeningMenuControlActivate, 1, 0, "Ss", (char *)0, 0, 0, {0, 0, 0, 0}},
    {0xb8, 0x14a, 0x115, 0x28, 0xb8, 0x14a, 0x115, 0x28, 1, HandleOpeningMenuControlEvent, HandleOpeningMenuControlActivate, 2, 0, "Ll", (char *)0, 0, 0, {0, 0, 0, 0}},
    {0xb8, 0x173, 0x115, 0x28, 0xb8, 0x173, 0x115, 0x28, 1, HandleOpeningMenuControlEvent, HandleOpeningMenuControlActivate, 3, 0, "rR", (char *)0, 0, 0, {0, 0, 0, 0}},
    {0xb8, 0x19c, 0x115, 0x28, 0xb8, 0x19c, 0x115, 0x28, 1, HandleOpeningMenuControlEvent, HandleOpeningMenuControlActivate, 5, 1, g_opening_menu_esc_hotkeys, g_opening_menu_esc_activate_hotkeys, 0, 0, {0, 0, 0, 0}},
    {0xb8, 0xf8, 0x115, 0x28, 0xb8, 0xf8, 0x115, 0x28, 1, HandleOpeningMenuControlEvent, HandleOpeningMenuControlActivate, 6, 0, "Cc", (char *)0, 0, 0, {0, 0, 0, 0}}};

// GLOBAL: SHANDALAR 0x005873f0
AdvMenuControl g_difficulty_menu_controls[5] = {
    {0x118, 0x50, 0x10e, 0x54, 0x118, 0x50, 0x10e, 0x54, 1, HandleDifficultyMenuControlEvent, HandleDifficultyMenuControlActivate, 1, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x118, 0xb4, 0x10e, 0x54, 0x118, 0xb4, 0x10e, 0x54, 1, HandleDifficultyMenuControlEvent, HandleDifficultyMenuControlActivate, 2, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x118, 0x118, 0x10e, 0x54, 0x118, 0x118, 0x10e, 0x54, 1, HandleDifficultyMenuControlEvent, HandleDifficultyMenuControlActivate, 3, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x118, 0x17c, 0x10e, 0x54, 0x118, 0x17c, 0x10e, 0x54, 1, HandleDifficultyMenuControlEvent, HandleDifficultyMenuControlActivate, 4, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {-1, -1, -1, -1, -1, -1, -1, -1, 1, HandleEscControlEvent, ActivateSelectedMenuValue, 0, 0, g_difficulty_menu_esc_navigate_hotkeys, g_difficulty_menu_esc_activate_hotkeys, 0, 0, {0, 0, 0, 0}}};

// GLOBAL: SHANDALAR 0x005875d8
AdvMenuControl g_color_menu_controls[6] = {
    {0x33, 0x43, 0x10e, 0x4b, 0x33, 0x43, 0x10e, 0x4b, 1, HandleColorMenuControlEvent, HandleColorMenuControlActivate, 1, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x33, 0x8e, 0x10e, 0x4b, 0x33, 0x8e, 0x10e, 0x4b, 1, HandleColorMenuControlEvent, HandleColorMenuControlActivate, 2, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x33, 0xd9, 0x10e, 0x4b, 0x33, 0xd9, 0x10e, 0x4b, 1, HandleColorMenuControlEvent, HandleColorMenuControlActivate, 3, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x33, 0x124, 0x10e, 0x4b, 0x33, 0x124, 0x10e, 0x4b, 1, HandleColorMenuControlEvent, HandleColorMenuControlActivate, 4, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x33, 0x16f, 0x10e, 0x4b, 0x33, 0x16f, 0x10e, 0x4b, 1, HandleColorMenuControlEvent, HandleColorMenuControlActivate, 5, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {-1, -1, -1, -1, -1, -1, -1, -1, 1, HandleEscControlEvent, ActivateSelectedMenuValue, 0, 0, g_color_menu_esc_navigate_hotkeys, g_color_menu_esc_activate_hotkeys, 0, 0, {0, 0, 0, 0}}};

// GLOBAL: SHANDALAR 0x00587598
AdvMenuRect g_difficulty_menu_preview_rects[4] = {{0x1c7, 0x4b, 0x7a, 0x5c}, {0x1c7, 0xaf, 0x7a, 0x5c}, {0x1c7, 0x113, 0x7a, 0x5c}, {0x1c7, 0x177, 0x7a, 0x5c}};

// GLOBAL: SHANDALAR 0x00781710
EncodedImage *g_color_menu_normal_swatch_sprites[5];
// GLOBAL: SHANDALAR 0x007817d0
EncodedImage *g_color_menu_pressed_swatch_sprites[5];
// GLOBAL: SHANDALAR 0x005aa0c4
int g_difficulty_menu_strings_loaded;
// GLOBAL: SHANDALAR 0x005aa3f0
int g_color_menu_strings_loaded;
// GLOBAL: SHANDALAR 0x005aa420
char **g_difficulty_caption_table;
// GLOBAL: SHANDALAR 0x005aa428
char **g_color_menu_flavor_table;
// GLOBAL: SHANDALAR 0x005aa42c
char **g_color_menu_color_name_table;
// GLOBAL: SHANDALAR 0x005a9d88
char **g_difficulty_option_table;
// GLOBAL: SHANDALAR 0x005a9d98
char **g_color_caption_table;
// GLOBAL: SHANDALAR 0x00587370
int g_menu_selection_value = -1;

// GLOBAL: SHANDALAR 0x005877d0
AdvMenuRect g_color_menu_swatch_rects[5] = {{0x33, 0x43, 0x46, 0x4b}, {0x33, 0x8e, 0x46, 0x4b}, {0x33, 0xd9, 0x46, 0x4b}, {0x33, 0x124, 0x46, 0x4b}, {0x33, 0x16f, 0x46, 0x4b}};
// GLOBAL: SHANDALAR 0x00587820
int g_color_menu_selection_to_deck_color[5] = {4, 5, 1, 3, 2};

// GLOBAL: SHANDALAR 0x00588a18
int g_loadsave_insert_mode = 1;
// GLOBAL: SHANDALAR 0x005aa470
int g_loadsave_menu_selection;
// GLOBAL: SHANDALAR 0x005aa478
EncodedImage *g_loadsave_frame_sprites[9];
// GLOBAL: SHANDALAR 0x005aa4a0
int g_loadsave_slot_has_data[10];
// GLOBAL: SHANDALAR 0x005aa4c8
EncodedImage *g_loadsave_slot_button_state_sprites[2][3];
// GLOBAL: SHANDALAR 0x005aa4e0
int g_loadsave_cursor_index;
// GLOBAL: SHANDALAR 0x005aa4e4
int g_loadsave_edit_active;
// GLOBAL: SHANDALAR 0x0074ad20
#ifdef SHANDALAR
#else
int g_loadsave_skip_esc;
#endif
// GLOBAL: SHANDALAR 0x0074ad30
char g_loadsave_slot_descriptions[10][0x40];
// GLOBAL: SHANDALAR 0x00588dbc
char g_loadsave_esc_key[] = "\x1b";
// GLOBAL: SHANDALAR 0x00588dc0
char g_loadsave_esc_key_2[] = "\x1b";

// GLOBAL: SHANDALAR 0x00588a20
AdvMenuControl g_loadsave_menu_controls[11] = {
    {0x2c, 0x55, 0x168, 0x1b, 0x2c, 0x55, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 4, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x73, 0x168, 0x1b, 0x2c, 0x73, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 5, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x91, 0x168, 0x1b, 0x2c, 0x91, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 6, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0xaf, 0x168, 0x1b, 0x2c, 0xaf, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 7, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0xcd, 0x168, 0x1b, 0x2c, 0xcd, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 8, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0xeb, 0x168, 0x1b, 0x2c, 0xeb, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 9, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x109, 0x168, 0x1b, 0x2c, 0x109, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 0xa, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x127, 0x168, 0x1b, 0x2c, 0x127, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 0xb, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x145, 0x168, 0x1b, 0x2c, 0x145, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 0xc, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0x2c, 0x163, 0x168, 0x1b, 0x2c, 0x163, 0x168, 0x1b, 1, HandleLoadSaveSlotControlEvent, ActivateLoadSaveSlotControl, 0xd, 0, (char *)0, (char *)0, 0, 0, {0, 0, 0, 0}},
    {0xb4, 0x1a0, 0x59, 0x23, 0xb4, 0x1a0, 0x59, 0x23, 1, RenderLoadSaveCancelButton, ActivateLoadSaveEscControl, 0xe, 0, g_loadsave_esc_key, g_loadsave_esc_key_2, 0, 0, {0, 0, 0, 0}}};

// FUNCTION: SHANDALAR 0x004a04a0
int SetSelectedMenuValue(AdvMenuControl *control, int event_type)
{
  // This param is real but unused
  (void)event_type;

  g_menu_selection_value = control->selection_value;
  return 0;
}

int ActivateSelectedMenuValue(AdvMenuControl *control)
{
  return SetSelectedMenuValue(control, 2);
}

// FUNCTION: SHANDALAR 0x004a04bd
int HandleEscControlEvent(AdvMenuControl *control, int event_type)
{
  if (event_type == 2)
  {
    SetSelectedMenuValue(control, event_type);
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x004a04e9
int DrawOpeningMenuEntry(int entry_index, int visual_state)
{
  static const int label_colors[] = {0x9c, 0xbb, 0xbb, 0x40};
  if ((unsigned)entry_index >= SDL_arraysize(g_opening_menu_entry_rects) || (unsigned)visual_state >= 4)
    return 0;

  const AdvMenuRect *rect = &g_opening_menu_entry_rects[entry_index];
  const int width = global_screen_width - rect->x;
  // Adjacent entries share a background. Never cover the next entry's label.
  // Campaigns is stored last but appears above the first row.
  const int height = entry_index == 4 ? g_opening_menu_entry_rects[0].y - rect->y :
                     entry_index < 3 ? rect[1].y - rect->y : rect->height;
  const int inset = (g_opening_menu_entry_height - g_opening_menu_icon_size) / 2;
  const int icon_x = rect->x + inset;
  const int icon_y = rect->y + inset;
  const int offset = visual_state == 2 ? ScaleUiCoordinate(2) / 2 : 0;
  const int has_icon = adventure_menu_place(entry_index, visual_state, icon_x + offset,
                                             icon_y + offset, g_opening_menu_icon_size);
  if (adventure_menu_select_row(entry_index, visual_state))
    return 0;

  // Rasterize each label once using the existing font and shadow metrics.
  g_page0_window_bounds->page_number = 1;
  BlitGraphicsRect(g_page2_window_bounds, rect->x, rect->y, width, height,
                   g_page1_window_bounds, rect->x, rect->y);
  if (!has_icon)
    DrawEncodedImageResampled(g_page0_window_bounds, icon_x + offset, icon_y + offset,
                              g_opening_menu_icon_size, g_opening_menu_icon_size,
                              g_opening_menu_icon_state_sprites[visual_state]);

  g_page0_window_bounds->font_slot = 6;
  DrawFormattedTextShadowed(g_page0_window_bounds, label_colors[visual_state],
                            icon_x + ScaleUiCoordinate(0x24),
                            icon_y + g_opening_menu_icon_size / 2 - GetFontStyleSize(6) / 2,
                            "%s", entry_index == 4 ? "Campaigns" : g_opening_menu_text_table[entry_index == 3 ? 4 : entry_index]);
  g_page0_window_bounds->page_number = 0;

  if (!adventure_menu_cache_row(entry_index, visual_state, g_graphics_pages[1],
                                rect->x, rect->y, width, height))
  {
    BlitGraphicsRect(g_page1_window_bounds, rect->x, rect->y, width, height,
                     g_page0_window_bounds, rect->x, rect->y);
    adventure_menu_invalidate();
  }
  return 0;
}

/* The ZIP stem is also the stable save namespace. Only offer local files
 * with simple names, never paths supplied by an overlay. */
static char active_campaign[sizeof(((Campaign *)0)->file)];

static int PrepareCampaign(void)
{
  if (shandalar_mod_active() && !shandalar_mod_contains("Shandalar.ini"))
    return SDL_SetError("Campaign is missing Shandalar.ini");
  if (!ReloadCampaignText())
    return SDL_SetError("Could not read campaign text");
  return 1;
}

static int SwitchCampaign(const char *folder, const char *name)
{
  char path[2048], saves[1024] = "";
  if (!strcmp(active_campaign, name)) return 1;
  if (*name) {
    int length = (int)strlen(name) - 4;
    if (SDL_snprintf(path, sizeof(path), "%s/%s", folder, name) >= (int)sizeof(path) ||
        SDL_snprintf(saves, sizeof(saves), "%s/mods/%.*s", shandalar_user_data_root(),
                     length, name) >= (int)sizeof(saves) - 12 || !SDL_CreateDirectory(saves))
      return 0;
  }
  if (!shandalar_mod_switch(*name ? path : NULL, PrepareCampaign)) {
    SDL_Log("Campaign %s failed: %s", name, SDL_GetError());
    /* AdvStrings writes directly into legacy global buffers. */
    LoadAdvStringsFile("AdvStrings.txt");
    return 0;
  }
  shandalar_card_pool_reset();
  g_portrait_palette_map_cached_palette_path = "";
  g_portrait_palette_map_cached_portrait_path = "";
  SetAdventureSaveDirectory(saves);
  strcpy(active_campaign, name);
  return 1;
}

static void RememberCampaign(const char *file)
{
  HKEY key;
  if (RegCreateKeyExA(HKEY_CURRENT_USER, WORLD_SETTINGS_REGISTRY_PATH, 0, NULL, 0,
                      KEY_SET_VALUE, NULL, &key, NULL) != ERROR_SUCCESS)
    return;
  RegSetValueExA(key, "CampaignZip", 0, REG_SZ, (const BYTE *)file, (DWORD)strlen(file) + 1);
  RegCloseKey(key);
}

static void RestoreCampaign(const char *folder, const Campaign *items, int count)
{
  HKEY key;
  char file[sizeof(active_campaign)] = {0};
  DWORD type, size = sizeof(file);
  if (RegOpenKeyExA(HKEY_CURRENT_USER, WORLD_SETTINGS_REGISTRY_PATH, 0, KEY_QUERY_VALUE, &key) != ERROR_SUCCESS)
    return;
  LSTATUS status = RegQueryValueExA(key, "CampaignZip", NULL, &type, (BYTE *)file, &size);
  RegCloseKey(key);
  if (status != ERROR_SUCCESS || type != REG_SZ || !file[0]) return;

  /* Only mount a discovered filename, never a path supplied by the registry. */
  for (int i = 1; i < count; ++i) {
    if (size == strlen(items[i].file) + 1 && !memcmp(file, items[i].file, size) &&
        SwitchCampaign(folder, items[i].file))
      return;
  }
  RememberCampaign("");  /* Missing or unusable ZIP: stay on All Cards. */
}

static void DrawOpeningFooter(Campaign *current)
{
  const int margin = ScaleUiCoordinate(10);
  const int y = global_screen_height - GetFontLineHeight(1) - ScaleUiCoordinate(5);
  g_page0_window_bounds->font_slot = 1;
  int right = global_screen_width - margin - MeasureTextLineWidth(SHANDALAR_BUILD_VERSION);
  DrawFormattedTextShadowed(g_page0_window_bounds, 0xff, right, y, "%s", SHANDALAR_BUILD_VERSION);
  if (current) {
    char label[sizeof(current->title)];
    SDL_strlcpy(label, current->title, sizeof(label));
    size_t n = strlen(label);
    while (n > 3 && MeasureTextLineWidth(label) > right - margin * 2) {
      --n;
      strcpy(label + n - 3, "...");
    }
    DrawFormattedTextShadowed(g_page0_window_bounds, 0xff, margin, y, "%s", label);
  }
}

// FUNCTION: SHANDALAR 0x004a0834
int RunOpeningMenu(void)
{
  enum { FIRST_ICON = 14, ICON_COUNT = 4 };
  EncodedImage *sprites[FIRST_ICON + ICON_COUNT];
  unsigned char *sprite_blob;
  size_t blob_size;
  int menu_context;
  char save_name[] = "MAGIC3.SVE";
  int loop_index;

  const char *folder = "mods";
#ifndef _WIN32
  char absolute[1536];
  folder = shandalar_sdl_path(folder, absolute, sizeof(absolute));
#endif
  int count, current = 0;
  Campaign *campaigns = LoadCampaignCatalog(folder, &count);
  static int restored;
  if (campaigns && !restored) {
    RestoreCampaign(folder, campaigns, count);
    restored = 1;
  }
  for (int i = 1; i < count; ++i)
    if (!strcmp(active_campaign, campaigns[i].file)) current = i;
  int controls = count > 1 || (count && active_campaign[0]) ? 5 : 4;

  if (g_opening_menu_strings_loaded == 0)
  {
    g_opening_menu_text_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "openingMenu", g_ini_string_scratch);
    g_opening_menu_strings_loaded = 1;
  }

  SetFontStyleSize(6, ScaleUiCoordinate(0x14));

loop:
  save_name[5] = '3';
  g_menu_selection_value = -1;

  /* Campaign backgrounds without a palette expect the adventure colors
   * installed at session startup, before the original title replaced them. */
  if (shandalar_mod_contains("menubak.pic"))
    ShandalarLoadPcxIntoPageNoPalette("advfac64.pic");
  // Apply the embedded palette once, before the first frame is presented.
  LoadPcxResource(1, 0, 0, "menubak.pic", (RpBitsPalettePacket *)1);

  StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0x280, 0x1e0, g_page0_window_bounds, 0, 0, global_screen_width,
                          global_screen_height);
  StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0x280, 0x1e0, g_page2_window_bounds, 0, 0, global_screen_width,
                          global_screen_height);

  DrawOpeningFooter(campaigns ? &campaigns[current] : NULL);

  g_opening_menu_entry_enabled[2] = AdventureSaveExists(save_name);
  for (loop_index = 4; loop_index < 0xe; loop_index = loop_index + 1)
  {
    save_name[5] = (char)int_to_hex_digit(loop_index);
    if (AdventureSaveExists(save_name) != 0)
    {
      break;
    }
  }

  g_opening_menu_entry_enabled[1] = loop_index != 0xe;

  // begin.spr starts with fourteen legacy button frames, then the four icons.
  int sprite_count = facemaker_sprite_blob_load_entries("begin.spr", &sprite_blob, &blob_size,
                                                  sprites, FIRST_ICON + ICON_COUNT);
  for (int i = 0; i < ICON_COUNT; ++i)
    g_opening_menu_icon_state_sprites[i] = FIRST_ICON + i < sprite_count ? sprites[FIRST_ICON + i] : NULL;

  if (g_opening_menu_controls[0].x == g_opening_menu_controls[0].base_x)
  {
    for (loop_index = 0; loop_index < 5; loop_index = loop_index + 1)
    {
      g_opening_menu_entry_rects[loop_index].x = ScaleUiCoordinate(g_opening_menu_entry_rects[loop_index].x);
      g_opening_menu_entry_rects[loop_index].y = ScaleUiCoordinate(g_opening_menu_entry_rects[loop_index].y);
      g_opening_menu_entry_rects[loop_index].width = ScaleUiCoordinate(g_opening_menu_entry_rects[loop_index].width);
      g_opening_menu_entry_rects[loop_index].height = ScaleUiCoordinate(g_opening_menu_entry_rects[loop_index].height);
      g_opening_menu_controls[loop_index].x = ScaleUiCoordinate(g_opening_menu_controls[loop_index].x);
      g_opening_menu_controls[loop_index].y = ScaleUiCoordinate(g_opening_menu_controls[loop_index].y);
      g_opening_menu_controls[loop_index].width = ScaleUiCoordinate(g_opening_menu_controls[loop_index].width);
      g_opening_menu_controls[loop_index].height = ScaleUiCoordinate(g_opening_menu_controls[loop_index].height);
    }

    g_opening_menu_icon_size = ScaleUiCoordinate(g_opening_menu_icon_size);
    g_opening_menu_entry_height = ScaleUiCoordinate(g_opening_menu_entry_height);
    g_opening_menu_icon_label_spacing = ScaleUiCoordinate(g_opening_menu_icon_label_spacing);
  }

  // The opening palette stays fixed until menu exit.
  uint32_t palette[256];
  if (shandalar_dc_copy_palette_argb(global_main_hdc, palette))
    adventure_menu_load(g_opening_menu_icon_state_sprites, palette);

  menu_context = BeginMenuContext();
  ResetMenuContext(menu_context);
  AddMenuControlsToContext(g_opening_menu_controls, controls, menu_context);

  for (loop_index = 0; loop_index < controls; loop_index = loop_index + 1)
  {
    g_opening_menu_controls[loop_index].state = 1;
    DrawOpeningMenuEntry(loop_index, ((g_opening_menu_entry_enabled[loop_index] == 0) ? 3 : 0));
    if (g_opening_menu_entry_enabled[loop_index] == 0)
    {
      RenderAdvMenuControlDisabled(&g_opening_menu_controls[loop_index]);
    }
  }

  while (g_menu_selection_value == -1)
  {
    PumpOpeningMenuWait();
    UpdateMenuControlSelection(g_mouse_x_snapshot, g_mouse_y_snapshot, g_mouse_button_down_mask);
  }

  EndMenuContext();
  ResetMenuContext(menu_context);
  adventure_menu_clear();
  memset(g_opening_menu_icon_state_sprites, 0, sizeof(g_opening_menu_icon_state_sprites));
  FreeSpriteBlob(sprite_blob);
  g_page0_window_bounds->font_slot = 1;

  if (g_menu_selection_value == 6)
  {
    int choice = PickCampaign(campaigns, count, current);
    if (choice >= 0) {
      if (SwitchCampaign(folder, campaigns[choice].file)) {
        current = choice;
        RememberCampaign(active_campaign);
      } else {
        char message[] = "Could not load campaign.\n OK\n";
        RunTextMenuAt(message, global_screen_width / 3, global_screen_height / 3);
      }
    }
    goto loop;
  }
  if (g_menu_selection_value == 4)
  {
    ShowHallBackgroundScreen();

    // TODO: can you accomplish this w/o goto?
    goto loop;
  }
  else
  {
    SDL_free(campaigns);
    return g_menu_selection_value - 1;
  }
}

// FUNCTION: SHANDALAR 0x004a0eef
int HandleOpeningMenuControlEvent(AdvMenuControl *control, int event_type)
{
  int is_inside_control_bounds;

  if (g_menu_render_guard == 0)
  {
    if ((g_mouse_x < control->x) || (control->width + control->x < g_mouse_x))
    {
      is_inside_control_bounds = 0;
    }
    else if ((g_mouse_y < control->y) || (control->y + control->height < g_mouse_y))
    {
      is_inside_control_bounds = 0;
    }
    else
    {
      is_inside_control_bounds = 1;
    }

    if (is_inside_control_bounds == 0)
    {
      return 0;
    }
  }

  if (control->state == 3)
  {
    return 0;
  }

  DrawOpeningMenuEntry((int)(control - g_opening_menu_controls), event_type);
  if ((event_type == 2) && (control->on_activate != (AdvMenuActivateCallback)0))
  {
    control->on_activate(control);
  }
  return 1;
}

// FUNCTION: SHANDALAR 0x004a0fed
int HandleOpeningMenuControlActivate(AdvMenuControl *control)
{
  PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
  g_menu_selection_value = control->selection_value;
  return 0;
}

// Both selectors have a normal and highlighted sheet. The pressed state
// draws the highlight inset over the unmodified background.
static int CacheChoiceSheets(char *normal, char *highlight, const AdvMenuRect *rects,
                             int count, SDL_Rect first, int step, int inset, int transparent)
{
  BeginOpeningScreen();
  for (int sheet = 0; sheet < 2; ++sheet)
  {
    LoadPcxIntoPage(1, sheet ? highlight : normal);
    for (int i = 0; i < count; ++i)
    {
      SDL_Rect src = first;
      src.y += i * step;
      SDL_Rect dst = {rects[i].x, rects[i].y, rects[i].width, rects[i].height};
      if (!adventure_menu_region(i, sheet, g_graphics_pages[1], src, dst, transparent))
        return 0;
      if (sheet)
      {
        dst.x += inset;
        dst.y += inset;
        dst.w -= 4;
        dst.h -= 4;
        if (!adventure_menu_region(i, 2, g_graphics_pages[1], src, dst, transparent))
          return 0;
      }
    }
  }
  return 1;
}

// FUNCTION: SHANDALAR 0x004a101f
int DrawDifficultyMenuEntry(int difficulty_index, int visual_state)
{
  FacemakerWindowBounds *source_page;
  int preview_y;
  int preview_x;
  int preview_height;
  unsigned int preview_width;

  if (adventure_menu_select_row(difficulty_index, visual_state))
    return 0;

  switch (visual_state)
  {
  case 0:
    source_page = g_page1_window_bounds;
    break;
  case 1:
    source_page = g_page2_window_bounds;
    break;
  case 2:
    source_page = g_page2_window_bounds;
    break;
  default:
    return 0;
  }
  preview_x = g_difficulty_menu_preview_rects[difficulty_index].x;
  preview_y = g_difficulty_menu_preview_rects[difficulty_index].y;
  preview_width = (unsigned int)g_difficulty_menu_preview_rects[difficulty_index].width;
  preview_height = g_difficulty_menu_preview_rects[difficulty_index].height;

  if (visual_state == 2)
  {
    BlitGraphicsRect(g_page1_window_bounds, 200, preview_y - ScaleUiCoordinate(0x43), preview_width, preview_height, g_page1_window_bounds, 0, 0);
    StretchBlitGraphicsRect(source_page, preview_x, preview_y, preview_width, preview_height, g_page1_window_bounds, 4, 4, preview_width - 4,
                            preview_height - 4);
    BlitAdventureRect(g_page1_window_bounds, 0, 0, preview_width, preview_height, g_page0_window_bounds, preview_x, preview_y);
  }
  else
  {
    BlitAdventureRect(source_page, preview_x, preview_y, preview_width, preview_height, g_page0_window_bounds, preview_x, preview_y);
  }
  return 0;
}

// FUNCTION: SHANDALAR 0x004a1194
int RunDifficultyMenu(void)
{
  int menu_context;
  int difficulty_index;

  if (g_difficulty_menu_strings_loaded == 0)
  {
    g_difficulty_caption_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "diffCaption", g_ini_string_scratch);
    g_difficulty_option_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "diffs", g_ini_string_scratch);
    g_difficulty_menu_strings_loaded = 1;
  }

  LoadPcxIntoPageOpaque(1, "menu2.pic");
  StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0x280, 0x1e0, g_page0_window_bounds, 0, 0, global_screen_width,
                          global_screen_height);

  g_page0_window_bounds->font_slot = 7;
  SetFontStyleSize(7, ScaleUiCoordinate(0x1b));
  DrawFormattedTextShadowedCentered(g_page0_window_bounds, 0x76, ScaleUiCoordinate(0x140), ScaleUiCoordinate(0x2d), "%s",
                                    g_difficulty_caption_table[0]);

  SetFontStyleSize(7, ScaleUiCoordinate(0x16));
  {
    int text_width;

    for (difficulty_index = 0; difficulty_index < 4; difficulty_index = difficulty_index + 1)
    {
      text_width = MeasureMultilineTextWidth(g_page0_window_bounds, g_difficulty_option_table[difficulty_index]);
      DrawFormattedTextShadowedCenterY(g_page0_window_bounds, 0x7b, ScaleUiCoordinate(0x1b0) - text_width,
                                       ScaleUiCoordinate(difficulty_index * 100 + 0x75),
                                       "%s", g_difficulty_option_table[difficulty_index]);
    }
  }

  if (g_difficulty_menu_controls[0].x == g_difficulty_menu_controls[0].base_x)
  {
    for (difficulty_index = 0; difficulty_index < 4; difficulty_index = difficulty_index + 1)
    {
      g_difficulty_menu_preview_rects[difficulty_index].x = ScaleUiCoordinate(g_difficulty_menu_preview_rects[difficulty_index].x);
      g_difficulty_menu_preview_rects[difficulty_index].y = ScaleUiCoordinate(g_difficulty_menu_preview_rects[difficulty_index].y);
      g_difficulty_menu_preview_rects[difficulty_index].width = ScaleUiCoordinate(g_difficulty_menu_preview_rects[difficulty_index].width);
      g_difficulty_menu_preview_rects[difficulty_index].height = ScaleUiCoordinate(g_difficulty_menu_preview_rects[difficulty_index].height);
      g_difficulty_menu_controls[difficulty_index].x = ScaleUiCoordinate(g_difficulty_menu_controls[difficulty_index].x);
      g_difficulty_menu_controls[difficulty_index].y = ScaleUiCoordinate(g_difficulty_menu_controls[difficulty_index].y);
      g_difficulty_menu_controls[difficulty_index].width = ScaleUiCoordinate(g_difficulty_menu_controls[difficulty_index].width);
      g_difficulty_menu_controls[difficulty_index].height = ScaleUiCoordinate(g_difficulty_menu_controls[difficulty_index].height);
    }
  }

  // The two sheets begin at (433,67) in the original 640x480 layout.
  int ready = CacheChoiceSheets("menu2-norm.pic", "menu2-hi.pic",
                                g_difficulty_menu_preview_rects, 4, (SDL_Rect){22, 8, 122, 92},
                                100, 4, 0);
  if (!ready)
  {
    adventure_menu_clear();
    LoadPcxIntoPage(1, "menu2.pic");
    StretchBlitGraphicsRect(g_page1_window_bounds, 0x1b1, 0x43, 0xa4, 0x19d, g_page1_window_bounds, 200, 0, ScaleUiCoordinate(0xa4),
                            ScaleUiCoordinate(0x19d));

    LoadPcxIntoPage(1, "menu2-norm.pic");
    StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0xa4, 0x19d, g_page1_window_bounds, ScaleUiCoordinate(0x1b1),
                            ScaleUiCoordinate(0x43), ScaleUiCoordinate(0xa4), ScaleUiCoordinate(0x19d));

    LoadPcxIntoPage(2, "menu2-hi.pic");
    StretchBlitGraphicsRect(g_page2_window_bounds, 0, 0, 0xa4, 0x19d, g_page2_window_bounds, ScaleUiCoordinate(0x1b1),
                            ScaleUiCoordinate(0x43), ScaleUiCoordinate(0xa4), ScaleUiCoordinate(0x19d));
  }

  menu_context = BeginMenuContext();
  ResetMenuContext(menu_context);
  AddMenuControlsToContext(g_difficulty_menu_controls, 5, menu_context);

  for (difficulty_index = 0; difficulty_index < 4; difficulty_index = difficulty_index + 1)
  {
    DrawDifficultyMenuEntry(difficulty_index, 0);
  }

  g_menu_selection_value = -1;
  while (g_menu_selection_value == -1)
  {
    PumpOpeningMenuWait();
    UpdateMenuControlSelection(g_mouse_x_snapshot, g_mouse_y_snapshot, g_mouse_button_down_mask);
  }

  EndMenuContext();
  ResetMenuContext(menu_context);
  adventure_menu_clear();
  return g_menu_selection_value - 1;
}

// FUNCTION: SHANDALAR 0x004a168a
int HandleDifficultyMenuControlEvent(AdvMenuControl *control, int event_type)
{
  int is_inside_control_bounds;

  if (g_menu_render_guard == 0)
  {
    if ((g_mouse_x < control->x) || (control->x + control->width < g_mouse_x))
    {
      is_inside_control_bounds = 0;
    }
    else if ((g_mouse_y < control->y) || (control->y + control->height < g_mouse_y))
    {
      is_inside_control_bounds = 0;
    }
    else
    {
      is_inside_control_bounds = 1;
    }

    if (is_inside_control_bounds == 0)
    {
      return 0;
    }
  }

  if (control->state == 3)
  {
    return 0;
  }

  DrawDifficultyMenuEntry(control->selection_value - 1, event_type);
  if ((event_type == 2) && (control->on_activate != (AdvMenuActivateCallback)0))
  {
    control->on_activate(control);
  }
  return 1;
}

// FUNCTION: SHANDALAR 0x004a177f
int HandleDifficultyMenuControlActivate(AdvMenuControl *control)
{
  PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
  g_menu_selection_value = control->selection_value;
  return 0;
}

// FUNCTION: SHANDALAR 0x004a17b1
int DrawColorMenuEntry(int color_index, int visual_state)
{
  int swatch_y;
  unsigned int swatch_x;
  unsigned int swatch_height;
  unsigned int swatch_width;
  EncodedImage **swatch_sprite_table;

  if (adventure_menu_select_row(color_index, visual_state))
    return 0;
  switch (visual_state)
  {
  case 0:
    swatch_sprite_table = g_color_menu_normal_swatch_sprites;
    break;
  case 1:
    swatch_sprite_table = g_color_menu_pressed_swatch_sprites;
    break;
  case 2:
    swatch_sprite_table = g_color_menu_pressed_swatch_sprites;
    break;
  }

  swatch_x = (unsigned int)g_color_menu_swatch_rects[color_index].x;
  swatch_y = g_color_menu_swatch_rects[color_index].y;
  swatch_width = (unsigned int)g_color_menu_swatch_rects[color_index].width;
  swatch_height = (unsigned int)g_color_menu_swatch_rects[color_index].height;

  if (visual_state == 2)
  {
    DrawEncodedImageResampled(g_page2_window_bounds, swatch_x + 2, swatch_y + 2, swatch_width - 4, swatch_height - 4,
                              *(swatch_sprite_table + color_index));
    BlitGraphicsRect(g_page2_window_bounds, swatch_x, swatch_y, swatch_width, swatch_height, g_page0_window_bounds, swatch_x, swatch_y);
  }
  else
  {
    DrawEncodedImageResampled(g_page0_window_bounds, swatch_x, swatch_y, swatch_width, swatch_height, *(swatch_sprite_table + color_index));
  }
  return 0;
}

// FUNCTION: SHANDALAR 0x004a18f0
int RunColorMenu(void)
{
  int restore_rect_buffer[4];
  int temp_rect_buffer[4];
  AdvMenuRect restore_rect;
  int menu_context;
  int color_index;

  if (g_color_menu_strings_loaded == 0)
  {
    g_color_caption_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "colorCaption", g_ini_string_scratch);
    g_color_menu_color_name_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "colorMenuColors", g_ini_string_scratch);
    g_color_menu_flavor_table = LoadIniEscapedStringTable(g_advbuttons_ini_file, "colorMenuFlavor", g_ini_string_scratch);
    g_color_menu_strings_loaded = 1;
  }

  LoadPcxIntoPageOpaque(1, "menu3.pic");
  StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0x280, 0x1e0, g_page2_window_bounds, 0, 0, global_screen_width, global_screen_height);
  BlitGraphicsRect(g_page2_window_bounds, 0, 0, global_screen_width, global_screen_height, g_page1_window_bounds, 0, 0);

  g_page1_window_bounds->font_slot = 7;
  SetFontStyleSize(7, ScaleUiCoordinate(0x1b));
  DrawFormattedTextShadowedCentered(g_page1_window_bounds, 0x9b, ScaleUiCoordinate(0x140), ScaleUiCoordinate(0x22), "%s",
                                    g_color_caption_table[0]);

  SetFontStyleSize(7, ScaleUiCoordinate(0x12));
  for (color_index = 0; color_index < 5; color_index = color_index + 1)
  {
    DrawFormattedTextShadowed(g_page1_window_bounds, 0xa3, ScaleUiCoordinate(0x7d), ScaleUiCoordinate(color_index * 0x4c + 0x4c), "%s",
                              g_color_menu_color_name_table[color_index]);
  }

  SetFontStyleSize(7, ScaleUiCoordinate(10));
  for (color_index = 0; color_index < 5; color_index = color_index + 1)
  {
    DrawFormattedTextShadowed(g_page1_window_bounds, 0x71, ScaleUiCoordinate(0x85), ScaleUiCoordinate(color_index * 0x4c + 100), "%s",
                              g_color_menu_flavor_table[color_index]);
  }

  BlitGraphicsRect(g_page1_window_bounds, 0, 0, global_screen_width, global_screen_height, g_page0_window_bounds, 0, 0);

  restore_rect = *PushGraphicsClipRect((AdvMenuRect *)temp_rect_buffer, g_page2_window_bounds, 0, 0, global_screen_width, global_screen_height);

  if (g_color_menu_controls[0].x == g_color_menu_controls[0].base_x)
  {
    for (color_index = 0; color_index < 5; color_index = color_index + 1)
    {
      g_color_menu_swatch_rects[color_index].x = ScaleUiCoordinate(g_color_menu_swatch_rects[color_index].x);
      g_color_menu_swatch_rects[color_index].y = ScaleUiCoordinate(g_color_menu_swatch_rects[color_index].y);
      g_color_menu_swatch_rects[color_index].width = ScaleUiCoordinate(g_color_menu_swatch_rects[color_index].width);
      g_color_menu_swatch_rects[color_index].height = ScaleUiCoordinate(g_color_menu_swatch_rects[color_index].height);
      g_color_menu_controls[color_index].x = ScaleUiCoordinate(g_color_menu_controls[color_index].x);
      g_color_menu_controls[color_index].y = ScaleUiCoordinate(g_color_menu_controls[color_index].y);
      g_color_menu_controls[color_index].width = ScaleUiCoordinate(g_color_menu_controls[color_index].width);
      g_color_menu_controls[color_index].height = ScaleUiCoordinate(g_color_menu_controls[color_index].height);
    }
  }

  int ready = CacheChoiceSheets("menu3-but1.pic", "menu3but.pic",
                                g_color_menu_swatch_rects, 5, (SDL_Rect){0, 0, 70, 75},
                                75, 2, 1);
  if (!ready)
  {
    adventure_menu_clear();
    BeginSpriteEncodeSession();
    LoadPcxIntoPage(1, "menu3-but1.pic");
    for (color_index = 0; color_index < 5; color_index = color_index + 1)
    {
      g_color_menu_normal_swatch_sprites[color_index] = EncodeSpriteFromPage(1, 0, color_index * 0x4b, 0x46, 0x4b);
    }

    LoadPcxIntoPage(1, "menu3but.pic");
    for (color_index = 0; color_index < 5; color_index = color_index + 1)
    {
      g_color_menu_pressed_swatch_sprites[color_index] = EncodeSpriteFromPage(1, 0, color_index * 0x4b, 0x46, 0x4b);
    }
    FinalizeSpriteEncodeSession();
  }

  menu_context = BeginMenuContext();
  ResetMenuContext(menu_context);
  AddMenuControlsToContext(g_color_menu_controls, 6, menu_context);
  for (color_index = 0; color_index < 5; color_index = color_index + 1)
  {
    DrawColorMenuEntry(color_index, 0);
  }

  g_menu_selection_value = -1;
  while (g_menu_selection_value == -1)
  {
    PumpOpeningMenuWait();
    UpdateMenuControlSelection(g_mouse_x_snapshot, g_mouse_y_snapshot, g_mouse_button_down_mask);
  }

  EndMenuContext();
  ResetMenuContext(menu_context);
  adventure_menu_clear();
  if (!ready)
    FreeSpriteBlob(g_color_menu_normal_swatch_sprites[0]);
  PushGraphicsClipRect((AdvMenuRect *)restore_rect_buffer, g_page2_window_bounds, restore_rect.x, restore_rect.y, restore_rect.width, restore_rect.height);

  if (g_menu_selection_value == 0)
  {
    return -1;
  }
  else
  {
    return g_color_menu_selection_to_deck_color[g_menu_selection_value - 1];
  }
}

// FUNCTION: SHANDALAR 0x004a1f2a
int HandleColorMenuControlEvent(AdvMenuControl *control, int event_type)
{
  int is_inside_control_bounds;

  if (g_menu_render_guard == 0)
  {
    if ((g_mouse_x < control->x) || (control->x + control->width < g_mouse_x))
    {
      is_inside_control_bounds = 0;
    }
    else if ((g_mouse_y < control->y) || (control->y + control->height < g_mouse_y))
    {
      is_inside_control_bounds = 0;
    }
    else
    {
      is_inside_control_bounds = 1;
    }

    if (is_inside_control_bounds == 0)
    {
      return 0;
    }
  }

  if (control->state == 3)
  {
    return 0;
  }

  DrawColorMenuEntry(control->selection_value - 1, event_type);
  if ((event_type == 2) && (control->on_activate != (AdvMenuActivateCallback)0))
  {
    control->on_activate(control);
  }
  return 1;
}

// FUNCTION: SHANDALAR 0x004a201f
int HandleColorMenuControlActivate(AdvMenuControl *control)
{
  PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
  g_menu_selection_value = control->selection_value;
  return 0;
}

// FUNCTION: SHANDALAR 0x004a21ad
int RunFacemakerFlow(void)
{
  return shandalar_run_facemaker_flow();
}

// FUNCTION: SHANDALAR 0x004a288d
int RunNameEntryDialog(char *name_buffer)
{
  int result = 0;
  int changed = 1;
  int first_frame = 1;
  int text_width = 0;
  SDL_Rect panel = {(global_screen_width - 276) / 2, ScaleUiCoordinate(300), 276, 106};
  LoadPcxIntoPageOpaque(1, "namepick.pic");
  g_page1_window_bounds->font_slot = g_page0_window_bounds->font_slot;
  ResetNameEntryDoneButtonSprites();
  BuildNameEntryDoneButtonSprites();
  LoadTextSectionLines("ADVstrings.txt", "STARTUP");
  DrawFormattedTextNoShadowCentered(g_page1_window_bounds, 0xed, 0x8b, 0x19, &g_text_lines[2][0]);
  DrawFormattedTextNoShadowCentered(g_page1_window_bounds, 0xb4, 0x8a, 0x18, &g_text_lines[2][0]);
  BeginOpeningScreen();
  for (;;)
  {
    if (changed)
    {
      adventure_menu_forget(0);
      BlitGraphicsRect(g_page1_window_bounds, 0, 0, panel.w, panel.h, g_page1_window_bounds, 0, 200);
      DrawFormattedTextNoShadowCentered(g_page1_window_bounds, 0xb4, 138, 256, "%s", name_buffer);
      text_width = MeasureMultilineTextWidth(g_page1_window_bounds, name_buffer);
      SDL_Rect src = {0, 200, panel.w, panel.h};
      if (!adventure_menu_region(0, 0, g_graphics_pages[1], src, panel, 1))
      {
        BlitTransparentRuns(g_page1_window_bounds, 0, 200, panel.w, panel.h,
                            g_page0_window_bounds, panel.x, panel.y);
        adventure_menu_invalidate();
      }
    }
    DrawNameEntryDoneButton();
    if (first_frame)
    {
      ClearInputAndWaitForMouseRelease();
#ifdef SHANDALAR_MOBILE
      shandalar_mobile_show_keyboard(panel.x, panel.y, panel.w, panel.h);
#endif
      first_frame = 0;
    }
    changed = 0;
    int caret_x = ScaleUiCoordinate(320) - text_width / 2;
    if (adventure_menu_select_row(0, 0))
      adventure_menu_caret(caret_x + 8 * g_name_entry_cursor, panel.y + 53,
                           (GetUiTickCount() & 7) ? 8 : 0, 0xb4);
    else
    {
      DrawBlinkingNameCaret(g_page0_window_bounds, 0xb4, caret_x, panel.y + 48,
                            name_buffer, g_name_entry_cursor);
      adventure_menu_invalidate();
    }
    DelayUiTicks(1);
    if (IsNameEntryDoneButtonPressed())
      break;
    int key = PopQueuedKeyInput();
    if (key == 0x1c0d)
      break;
    if (key == 0x11b)
    {
      result = -1;
      break;
    }
    if (key)
    {
      char previous[sizeof(g_name_entry_buffer)];
      snprintf(previous, sizeof(previous), "%s", name_buffer);
      ApplyNameEntryKey(name_buffer, key, 0x19);
      changed = strcmp(previous, name_buffer) != 0;
    }
  }
#ifdef SHANDALAR_MOBILE
  shandalar_mobile_hide_keyboard();
#endif
  adventure_menu_clear();
  ResetNameEntryDoneButtonSprites();
  return result;
}

// FUNCTION: SHANDALAR 0x004a2c10
void BuildFacemakerPortraitSprites(FacemakerWindowBounds *page)
{
  if (g_face_preview_sprite_group[0] != 0)
  {
    FreeSpriteBlob((void *)g_face_preview_sprite_group[0]);
  }
  ApplyPortraitPaletteMap(page, 0, 0, 0x89, 0xa9, "pedstls.pic", "advfac64.pic");
  ShandalarLoadPcxIntoPageNoPalette("advfac64.pic");
  BeginSpriteEncodeSession();
  g_face_preview_sprite_group[0] = EncodeSpriteFromPage(page->page_number, 0, 0, 0x89, 0xa9);
  ApplyPortraitTintMap(page, 0, 0, 0x89, 0xa9, 0, 1);
  g_face_preview_sprite_selected = EncodeSpriteFromPage(page->page_number, 0, 0, 0x89, 0xa9);
  FinalizeSpriteEncodeSession();
}

// FUNCTION: SHANDALAR 0x00521ffa
int ApplyPortraitPaletteMap(FacemakerWindowBounds *page, int src_x, int src_y, unsigned int width, int height, char *palette_source_path, char *portrait_path)
{
  unsigned int scanline_buffer[256];
  int y;
  int x;
  unsigned int green;
  unsigned int red;
  unsigned int blue;

  if ((strcmp(g_portrait_palette_map_cached_palette_path, palette_source_path) != 0) || (strcmp(g_portrait_palette_map_cached_portrait_path, portrait_path) != 0))
  {
    LoadPcxResource(-1, 0, 0, palette_source_path, &g_portrait_palette_source_palette);
    LoadPcxResource(-1, 0, 0, portrait_path, &g_portrait_palette_target_palette);
    g_portrait_palette_scan_cursor = g_portrait_palette_source_palette.entry_data;
    g_portrait_palette_map_cached_palette_path = palette_source_path;
    g_portrait_palette_map_cached_portrait_path = portrait_path;
    for (x = 0; x < 0x100; x = x + 1)
    {
      red = (unsigned int)*g_portrait_palette_scan_cursor;
      g_portrait_palette_scan_cursor = g_portrait_palette_scan_cursor + 1;
      green = (unsigned int)*g_portrait_palette_scan_cursor;
      g_portrait_palette_scan_cursor = g_portrait_palette_scan_cursor + 1;
      blue = (unsigned int)*g_portrait_palette_scan_cursor;
      g_portrait_palette_scan_cursor = g_portrait_palette_scan_cursor + 1;
      g_portrait_palette_remap_table[x] =
          (unsigned char)Palette_FindNearestEntryIndex((int)red, (int)green, (int)blue, g_portrait_palette_target_palette.entry_data);
    }
  }

  for (y = src_y; y < src_y + height; y = y + 1)
  {
    ReadGraphicsScanline(scanline_buffer, page->page_number, src_x, y, width);
    for (x = 0; x < (int)width; x = x + 1)
    {
      ((unsigned char *)scanline_buffer)[x] = g_portrait_palette_remap_table[((unsigned char *)scanline_buffer)[x]];
    }
    WriteGraphicsScanline(scanline_buffer, page->page_number, src_x, y, width);
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x00521e80
int ApplyPortraitTintMap(FacemakerWindowBounds *page, int src_x, int src_y, unsigned int width, int height, unsigned int tint_mask, int tint_mode)
{
  unsigned int scanline_buffer[256];
  unsigned int tint_green;
  unsigned int tint_red;
  unsigned int tint_blue;
  int y;
  int x;
  int mixed_green;
  unsigned char *palette_entry;
  int mixed_red;
  int mixed_blue;

  palette_entry = g_palette_data_words.entry_data;
  if (tint_mode != 0)
  {
    tint_red = tint_mask & 0xff;
    tint_green = *((unsigned char *)&tint_mask + 1);
    tint_blue = (tint_mask & 0xff0000) >> 0x10;
    for (x = 0; x < 0x100; x = x + 1)
    {
      mixed_red = ((int)*palette_entry + (int)tint_red) / 2;
      palette_entry = palette_entry + 1;
      mixed_green = ((int)*palette_entry + (int)tint_green) / 2;
      palette_entry = palette_entry + 1;
      mixed_blue = ((int)*palette_entry + (int)tint_blue) / 2;
      palette_entry = palette_entry + 1;
      g_portrait_tint_remap_table[x] =
          (unsigned char)Palette_FindNearestEntryIndex(mixed_red, mixed_green, mixed_blue, g_palette_data_words.entry_data);
    }
  }

  for (y = src_y; y < src_y + height; y = y + 1)
  {
    ReadGraphicsScanline(scanline_buffer, page->page_number, src_x, y, width);
    for (x = 0; x < (int)width; x = x + 1)
    {
      ((unsigned char *)scanline_buffer)[x] = g_portrait_tint_remap_table[((unsigned char *)scanline_buffer)[x]];
    }
    WriteGraphicsScanline(scanline_buffer, page->page_number, src_x, y, width);
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x004a2713
int BlitTransparentRuns(FacemakerWindowBounds *src, int src_x, int src_y, unsigned int width, int height, FacemakerWindowBounds *dst, int dst_x, int dst_y)
{
  int row;
  int x;
  unsigned int scanline_buffer[250];
  unsigned int *run_start;
  unsigned int run_length;

  for (row = 0; row < height; row = row + 1)
  {
    ReadGraphicsScanline(scanline_buffer, src->page_number, src_x, src_y + row, width);
    if ((unsigned char)scanline_buffer[0] != '\0')
    {
      run_start = scanline_buffer;
    }
    else
    {
      run_start = (unsigned int *)0;
    }

    run_length = 0;
    for (x = 0; x < (int)width; x = x + 1)
    {
      if (*((unsigned char *)scanline_buffer + x) == '\0')
      {
        if (run_length != 0)
        {
          WriteGraphicsScanline(run_start, dst->page_number,
                                (int)((char *)run_start - (char *)scanline_buffer) + dst_x,
                                dst_y + row, run_length);
          run_length = 0;
          run_start = (unsigned int *)((char *)scanline_buffer + x);
        }
        else
        {
          run_start = (unsigned int *)((char *)scanline_buffer + x);
        }
      }
      else
      {
        run_length = run_length + 1;
      }
    }

    if (run_length != 0)
    {
      WriteGraphicsScanline(run_start, dst->page_number,
                            (int)((char *)run_start - (char *)scanline_buffer) + dst_x,
                            dst_y + row, run_length);
    }
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x004a2e33
int ApplyNameEntryKey(char *name_buffer, int key_code, int max_len)
{
  switch (key_code)
  {

  case 0x4b00:
    if (g_name_entry_cursor > 0)
    {
      g_name_entry_cursor--;
    }
    break;

  case 0x4d00:
    if (max_len > g_name_entry_cursor)
    {
      if (strlen(name_buffer) == (size_t)g_name_entry_cursor)
      {
        strcat(name_buffer, " ");
      }
      g_name_entry_cursor++;
    }
    break;

  case 0x1c0d:
    return 1;
    break;

  case 0xf09:
    g_name_entry_cursor += 8;
    g_name_entry_cursor = MIN(g_name_entry_cursor, (int)strlen(name_buffer));
    break;

  case 0xf0f:
    g_name_entry_cursor -= 8;
    g_name_entry_cursor = MAX(g_name_entry_cursor, 0);
    break;

  case 0xe08:
    if (g_name_entry_cursor == 0)
    {
      break;
    }

    g_name_entry_cursor--;
    memmove(name_buffer + g_name_entry_cursor, name_buffer + g_name_entry_cursor + 1,
            strlen(name_buffer + g_name_entry_cursor + 1) + 1);
    break;

  case 0x5300:
    if (g_name_entry_cursor < (int)strlen(name_buffer))
    {
      memmove(name_buffer + g_name_entry_cursor, name_buffer + g_name_entry_cursor + 1,
            strlen(name_buffer + g_name_entry_cursor + 1) + 1);
    }
    break;

  case 0x5200:
    g_name_entry_insert_mode = g_name_entry_insert_mode ^ 1;
    break;

  case 0x4700:
    g_name_entry_cursor = 0;
    break;

  case 0x4f00:
    g_name_entry_cursor = (int)strlen(name_buffer);
    break;

  default:

    if (g_name_entry_cursor < max_len && (int)strlen(name_buffer) < max_len)
    {
      key_code = key_code & 0xff;
      if (((key_code >= 'A' && key_code <= 'Z') ||
           (key_code >= 'a' && key_code <= 'z') ||
           (key_code >= '0' && key_code <= '9') ||
           (key_code == ' ')))
      {
        if (g_name_entry_insert_mode != 0)
        {
          memmove(name_buffer + g_name_entry_cursor + 1, name_buffer + g_name_entry_cursor,
                  strlen(name_buffer + g_name_entry_cursor) + 1);
        }
        else if (!name_buffer[g_name_entry_cursor])
          name_buffer[g_name_entry_cursor + 1] = 0;
        name_buffer[g_name_entry_cursor++] = (char)key_code;
      }
    }
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x004a8470
int HandleLoadSaveEscControlEvent(AdvMenuControl *control, int event_type)
{
  (void)control;
  if (event_type == 2)
  {
    PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
    g_loadsave_menu_selection = 0xe;
  }
  return 0;
}

// FUNCTION: SHANDALAR 0x004a84ab
int ActivateLoadSaveEscControl(AdvMenuControl *control)
{
  (void)control;
  g_loadsave_menu_selection = 0xe;
  return 0;
}

int RenderLoadSaveCancelButton(AdvMenuControl *control, int mode)
{
  int mouse_inside;

  if (mode == 3)
  {
    return 0;
  }

  if (g_menu_render_guard == 0)
  {
    mouse_inside = (g_mouse_x >= control->x && g_mouse_x <= control->x + control->width &&
                    g_mouse_y >= control->y && g_mouse_y <= control->y + control->height);
    if (mouse_inside == 0)
    {
      return 0;
    }
  }

  if (control->state == 3)
  {
    return 0;
  }

  DrawOpeningButton(10, mode, (SDL_Rect){control->x, control->y, control->width, control->height},
                    g_loadsave_cancel_button_sprites[mode]);
  if ((mode == 2) && (control->on_activate != (AdvMenuActivateCallback)0))
  {
    control->on_activate(control);
  }
  return 1;
}

static int UpdateLoadSaveEditDoneButton(void)
{
  AdvMenuControl *control;
  int mouse_inside;
  int visual_state;

  control = &g_loadsave_menu_controls[10];
  mouse_inside = (g_mouse_x >= control->x && g_mouse_x <= control->x + control->width &&
                  g_mouse_y >= control->y && g_mouse_y <= control->y + control->height);
  visual_state = mouse_inside ? ((g_mouse_button_down_mask & 1) != 0 ? 2 : 1) : 0;
  DrawOpeningButton(10, visual_state, (SDL_Rect){control->x, control->y, control->width, control->height},
                    g_loadsave_cancel_button_sprites[visual_state]);

  return (g_mouse_button_mask_snapshot & 1) != 0 &&
         (g_mouse_button_down_mask & 1) == 0 &&
         g_mouse_x_snapshot >= control->x &&
         g_mouse_x_snapshot <= control->x + control->width &&
         g_mouse_y_snapshot >= control->y &&
         g_mouse_y_snapshot <= control->y + control->height;
}

// FUNCTION: SHANDALAR 0x004a84c7
int DrawBlinkingNameCaret(FacemakerWindowBounds *window, int color_index, int caret_x, int caret_y, char *name_buffer, int cursor_pos)
{
  int i;
  int caret_width;
  int line_height;

  if ((GetUiTickCount() & 7) == 0)
  {
    return 0;
  }

  if (cursor_pos < 0)
    cursor_pos = 0;
  if (cursor_pos > 0x19)
    cursor_pos = 0x19;
  for (i = 0; i < cursor_pos; i = i + 1)
  {
    caret_x = caret_x + 8;
    if (caret_x > window->max_x + 0x80)
      break;
  }

  caret_width = 8;

  line_height = 12;
  caret_y = caret_y + line_height / 2;
  caret_y = caret_y - 1;
  if (caret_x > window->max_x || caret_x + caret_width < window->clip_left ||
      caret_y > window->max_y || caret_y + 1 < window->clip_top)
    return 0;
  if (caret_x < window->clip_left)
    caret_x = window->clip_left;
  if (caret_x + caret_width > window->max_x)
    caret_width = window->max_x - caret_x;
  DrawGraphicsLine(window, caret_x, caret_y, caret_x + caret_width, caret_y, color_index);
  DrawGraphicsLine(window, caret_x, caret_y + 1, caret_x + caret_width, caret_y + 1, color_index);
  return 0;
}

// FUNCTION: SHANDALAR 0x004a85fc
int DrawLoadSaveButton(FacemakerWindowBounds *window, EncodedImage **button_sprites, int button_width, int button_height, char *button_text, int font_slot,
                       int visual_state)
{
  size_t text_len;
  int text_width;
  int text_y;
  int x_cursor;
  int text_color;
  EncodedImage *sprite;

  x_cursor = 0;
  button_width = ScaleUiCoordinate(button_width);
  button_height = ScaleUiCoordinate(button_height);

  sprite = button_sprites[0];
  DrawEncodedImageResampled(window, x_cursor, 0, ScaleUiCoordinate(sprite->width), ScaleUiCoordinate(sprite->height), sprite);
  x_cursor += ScaleUiCoordinate(sprite->width);

  sprite = button_sprites[1];
  while (x_cursor < button_width)
  {
    DrawEncodedImageResampled(window, x_cursor, 0, ScaleUiCoordinate(sprite->width), ScaleUiCoordinate(sprite->height), sprite);
    x_cursor += ScaleUiCoordinate(sprite->width);
  }

  sprite = button_sprites[2];
  x_cursor = button_width - ScaleUiCoordinate(sprite->width);
  DrawEncodedImageResampled(window, x_cursor, 0, ScaleUiCoordinate(sprite->width), ScaleUiCoordinate(sprite->height), sprite);

  window->font_slot = font_slot;
  text_width = MeasureMultilineTextWidth(window, button_text);
  while (text_width > button_width)
  {
    text_len = strlen(button_text);
    button_text[text_len - 1] = '\0';
    text_width = MeasureMultilineTextWidth(window, button_text);
  }

  x_cursor = 10;
  text_y = button_height / 2;
  text_color = 0x25;
  if (visual_state == 1)
  {
    text_color = 0x67;
  }
  if (visual_state == 2)
  {
    text_color = 0x67;
    text_y += 2;
    x_cursor -= 2;
  }
  if (visual_state == 3)
  {
    text_color = 0xf0;
  }

  DrawLoadSaveButtonText(window, text_color, x_cursor, text_y, button_text);
  if (g_loadsave_edit_active != 0)
  {
    DrawBlinkingNameCaret(window, text_color, x_cursor, text_y, button_text, g_loadsave_cursor_index);
  }
  return 0;
}

// FUNCTION: SHANDALAR 0x004a884f
int DrawLoadSaveSlotEntry(int slot_index, int visual_state)
{
  int slot_y;
  int slot_x;
  int slot_h;
  int slot_w;
  EncodedImage **slot_state_sprites;

  switch (visual_state)
  {
  case 0:
    slot_state_sprites = &g_loadsave_slot_button_state_sprites[0][0];
    break;
  case 1:
    slot_state_sprites = &g_loadsave_slot_button_state_sprites[0][0];
    break;
  case 2:
    slot_state_sprites = &g_loadsave_slot_button_state_sprites[1][0];
    break;
  case 3:
    slot_state_sprites = &g_loadsave_slot_button_state_sprites[0][0];
    break;
  }

  slot_x = g_loadsave_menu_controls[slot_index].x;
  slot_y = g_loadsave_menu_controls[slot_index].y;
  slot_w = g_loadsave_menu_controls[slot_index].width;
  slot_h = g_loadsave_menu_controls[slot_index].height;

  if (g_loadsave_edit_active)
    adventure_menu_forget(slot_index);
  else if (adventure_menu_select_row(slot_index, visual_state))
    return 0;

  DrawLoadSaveButton(g_page1_window_bounds, slot_state_sprites, 0x168, 0x1b, g_loadsave_slot_descriptions[slot_index], 4, visual_state);
  SDL_Rect src = {0, 0, ScaleUiCoordinate(0x168), ScaleUiCoordinate(0x1a)};
  SDL_Rect dst = {slot_x, slot_y, slot_w, slot_h};
  if (!adventure_menu_region(slot_index, visual_state, g_graphics_pages[1], src, dst, 0))
  {
    StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, src.w, src.h, g_page0_window_bounds,
                            slot_x, slot_y, slot_w, slot_h);
    adventure_menu_invalidate();
  }
  return 0;
}

// FUNCTION: SHANDALAR 0x004a898c
int DrawLoadSaveFrame(FacemakerWindowBounds *window, int x, int y, int width, int height)
{
  typedef struct
  {
    int total_size;
    short width;
    short height;
    short left_clip;
    short top_clip;
    short first_row;
    short row_count;
  } EncodedImageHeader;
  int cursor_y;
  int i;
  int right_span_x;
  EncodedImageHeader sprite_headers[9];
  int cursor_x;
  EncodedImage **sprite_table;

  sprite_table = g_loadsave_frame_sprites;
  for (i = 0; i < 9; i = i + 1)
  {
    sprite_headers[i] = *(EncodedImageHeader *)sprite_table[i];
    sprite_headers[i].width = (short)ScaleUiCoordinate((int)sprite_headers[i].width);
    sprite_headers[i].height = (short)ScaleUiCoordinate((int)sprite_headers[i].height);
  }

  x = ScaleUiCoordinate(x);
  y = ScaleUiCoordinate(y);
  width = ScaleUiCoordinate(width);
  height = ScaleUiCoordinate(height);

  DrawEncodedImageResampled(window, (x + width / 2) - (int)sprite_headers[0].width / 2,
                            y - ((int)sprite_headers[0].height - (int)sprite_headers[5].height),
                            (int)sprite_headers[0].width, (int)sprite_headers[0].height, sprite_table[0]);

  cursor_x = ((x + width / 2) - (int)sprite_headers[0].width / 2) - (int)sprite_headers[5].width;
  right_span_x = ((int)sprite_headers[0].width / 2) + (width / 2) + x;
  while (x < cursor_x)
  {
    DrawEncodedImageResampled(window, cursor_x, y, (int)sprite_headers[5].width, (int)sprite_headers[5].height, sprite_table[5]);
    DrawEncodedImageResampled(window, right_span_x, y, (int)sprite_headers[5].width, (int)sprite_headers[5].height, sprite_table[5]);
    cursor_x -= (int)sprite_headers[5].width;
    right_span_x += (int)sprite_headers[5].width;
  }

  DrawEncodedImageResampled(window, x, y, (int)sprite_headers[1].width, (int)sprite_headers[1].height, sprite_table[1]);
  DrawEncodedImageResampled(window, (width + x) - (int)sprite_headers[2].width, y, (int)sprite_headers[2].width,
                            (int)sprite_headers[2].height, sprite_table[2]);

  cursor_y = (int)sprite_headers[1].height + y;
  right_span_x = (width + x) - (int)sprite_headers[8].width;
  while (cursor_y < (height + y) - (int)sprite_headers[3].height)
  {
    DrawEncodedImageResampled(window, x, cursor_y, (int)sprite_headers[8].width, (int)sprite_headers[8].height, sprite_table[8]);
    DrawEncodedImageResampled(window, right_span_x, cursor_y,
                              (int)sprite_headers[6].width, (int)sprite_headers[6].height, sprite_table[6]);
    cursor_y += (int)sprite_headers[8].height;
  }

  DrawEncodedImageResampled(window, x, (height + y) - (int)sprite_headers[3].height, (int)sprite_headers[3].width,
                            (int)sprite_headers[3].height, sprite_table[3]);
  DrawEncodedImageResampled(window, (width + x) - (int)sprite_headers[4].width, (height + y) - (int)sprite_headers[4].height,
                            (int)sprite_headers[4].width, (int)sprite_headers[4].height, sprite_table[4]);

  cursor_x = (int)sprite_headers[3].width + x;
  right_span_x = ((width + x) - (int)sprite_headers[4].width) - (int)sprite_headers[7].width;
  y = y + (height - (int)sprite_headers[7].height);
  while (cursor_x < x + width / 2)
  {
    DrawEncodedImageResampled(window, cursor_x, y, (int)sprite_headers[7].width, (int)sprite_headers[7].height, sprite_table[7]);
    DrawEncodedImageResampled(window, right_span_x, y, (int)sprite_headers[7].width, (int)sprite_headers[7].height, sprite_table[7]);
    cursor_x += (int)sprite_headers[7].width;
    right_span_x -= (int)sprite_headers[7].width;
  }

  return 0;
}

// FUNCTION: SHANDALAR 0x004a8da8
int RunLoadSaveMenu(int save_mode)
{
  int menu_control_count;
  int key_code;
  char saved_slot_name[0xff];
  char edit_buffer[0x101];
  int selected_slot;
  int frame_y;
  int frame_x;
  int frame_height;
  int frame_width;
  int menu_context;
  int row;
  char save_path[] = "MAGIC4.SVE";
  int slot_index;
  sve_Adventure *preview;

  LoadPcxIntoPageOpaque(1, "menopt.pic");
  StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 0x280, 0x1e0, g_page0_window_bounds, 0, 0, global_screen_width, global_screen_height);
  LoadPcxIntoPage(1, "optbox.pic");
  BeginSpriteEncodeSession();
  g_loadsave_frame_sprites[0] = EncodeSpriteFromPage(1, 1, 1, 0x40, 0x19);
  g_loadsave_frame_sprites[1] = EncodeSpriteFromPage(1, 0x42, 1, 0xe, 0xe);
  g_loadsave_frame_sprites[2] = EncodeSpriteFromPage(1, 0x83, 1, 0xe, 0xe);
  g_loadsave_frame_sprites[3] = EncodeSpriteFromPage(1, 1, 0x1d, 0xe, 0xe);
  g_loadsave_frame_sprites[4] = EncodeSpriteFromPage(1, 0x42, 0x1d, 0xe, 0xe);
  g_loadsave_frame_sprites[5] = EncodeSpriteFromPage(1, 0x83, 0x1d, 8, 0xb);
  g_loadsave_frame_sprites[6] = EncodeSpriteFromPage(1, 1, 0x39, 0xb, 8);
  g_loadsave_frame_sprites[7] = EncodeSpriteFromPage(1, 0x42, 0x39, 8, 0xb);
  g_loadsave_frame_sprites[8] = EncodeSpriteFromPage(1, 0x83, 0x39, 0xb, 8);
  for (row = 0; row < 2; row = row + 1)
  {
    for (slot_index = 0; slot_index < 3; slot_index = slot_index + 1)
    {
      g_loadsave_slot_button_state_sprites[row][slot_index] =
          EncodeSpriteFromPage(1, slot_index * 0x41 + 1, row * 0x1c + 0x55, 0x1e, 0x1b);
    }
  }
  FinalizeSpriteEncodeSession();

  if ((save_mode != 0) || (g_loadsave_skip_esc != 0))
  {
    BuildLoadSaveCancelButtonSprites();
  }

  frame_x = 0x1c;
  frame_y = 0x45;
  frame_width = 0x1a4 - frame_x;
  frame_height = 0x18e - frame_y;
  DrawLoadSaveFrame(g_page0_window_bounds, frame_x, frame_y, frame_width, frame_height);

  if (save_mode != 0)
  {
    strcpy(g_ui_message_buffer, gs_loadsave_0077d1b0[0]);
  }
  else
  {
    strcpy(g_ui_message_buffer, gs_loadsave_0077d1b0[1]);
  }

  preview = calloc(1, sizeof(*preview));
  for (slot_index = 0; slot_index < 10; ++slot_index)
  {
    save_path[5] = (char)int_to_hex_digit(slot_index + 4);
    g_loadsave_slot_has_data[slot_index] = preview && ReadAdventureSave(save_path, preview);
    if (g_loadsave_slot_has_data[slot_index])
      snprintf(g_loadsave_slot_descriptions[slot_index], sizeof(g_loadsave_slot_descriptions[slot_index]),
               "%s", preview->description[0] ? preview->description : preview->player_name);
    if (g_loadsave_slot_has_data[slot_index] == 0)
    {
      strcpy(g_loadsave_slot_descriptions[slot_index], gs_loadsave_0077d1b0[2]);
    }
    if (save_mode != 0)
    {
      g_loadsave_slot_has_data[slot_index] = 1;
    }
  }

  free(preview);
  if (g_loadsave_menu_controls[0].base_x == g_loadsave_menu_controls[0].x)
  {
    for (slot_index = 0; slot_index < 11; slot_index = slot_index + 1)
    {
      g_loadsave_menu_controls[slot_index].x = ScaleUiCoordinate(g_loadsave_menu_controls[slot_index].x);
      g_loadsave_menu_controls[slot_index].y = ScaleUiCoordinate(g_loadsave_menu_controls[slot_index].y);
      g_loadsave_menu_controls[slot_index].width = ScaleUiCoordinate(g_loadsave_menu_controls[slot_index].width);
      g_loadsave_menu_controls[slot_index].height = ScaleUiCoordinate(g_loadsave_menu_controls[slot_index].height);
    }
  }

restart_menu_loop:
  BeginOpeningScreen();
  menu_context = BeginMenuContext();
  ResetMenuContext(menu_context);
  if ((save_mode != 0) || (g_loadsave_skip_esc != 0))
  {
    menu_control_count = 0xb;
  }
  else
  {
    menu_control_count = 10;
  }
  AddMenuControlsToContext(g_loadsave_menu_controls, menu_control_count, menu_context);
  for (slot_index = 0; slot_index < 10; slot_index = slot_index + 1)
  {
    if (g_loadsave_slot_has_data[slot_index] == 0)
    {
      RenderAdvMenuControlDisabled(&g_loadsave_menu_controls[slot_index]);
      DrawLoadSaveSlotEntry(slot_index, 3);
    }
    else
    {
      RenderAdvMenuControlNormally(&g_loadsave_menu_controls[slot_index]);
      DrawLoadSaveSlotEntry(slot_index, 0);
    }
  }

  if ((save_mode != 0) || (g_loadsave_skip_esc != 0))
  {
    RenderAdvMenuControlNormally(&g_loadsave_menu_controls[10]);
  }

  g_loadsave_menu_selection = -1;
  while (g_loadsave_menu_selection == -1)
  {
    PumpOpeningMenuWait();
    UpdateMenuControlSelection(g_mouse_x_snapshot, g_mouse_y_snapshot, g_mouse_button_down_mask);
  }
  EndMenuContext();
  ResetMenuContext(menu_context);
  if (g_loadsave_menu_selection != 0xe && save_mode != 0)
  {

    selected_slot = g_loadsave_menu_selection - 4;
    strcpy(saved_slot_name, g_loadsave_slot_descriptions[selected_slot]);
    g_loadsave_edit_active = 1;
    memset(edit_buffer + 1, 0, 0x100);
    strcpy(edit_buffer + 1, g_loadsave_slot_descriptions[selected_slot]);
    if (strcmp(edit_buffer + 1, gs_loadsave_0077d1b0[2]) == 0)
    {
      edit_buffer[1] = '\0';
    }
    g_loadsave_cursor_index = strlen(edit_buffer + 1);
    DrawLoadSaveSlotEntry(selected_slot, 2);

    while (1)
    {
      key_code = PopQueuedKeyInput();
      if (key_code == 0x1c0d)
      {
        break;
      }
      if (key_code == 0)
      {
        PumpOpeningMenuWait();
        if (UpdateLoadSaveEditDoneButton())
        {
          PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
          g_loadsave_menu_selection = selected_slot + 4;
          break;
        }
        continue;
      }

      switch (key_code)
      {
      case 0x4b00:
        if (g_loadsave_cursor_index > 0)
        {
          g_loadsave_cursor_index = g_loadsave_cursor_index - 1;
        }
        break;

      case 0x4d00:
        if (strlen(edit_buffer + 1) == g_loadsave_cursor_index)
        {
          strcat(edit_buffer + 1, " ");
        }
        g_loadsave_cursor_index++;
        break;

      case 0xf09:
        g_loadsave_cursor_index += 8;
        break;

      case 0xf0f:
        g_loadsave_cursor_index -= 8;
        g_loadsave_cursor_index = MAX(g_loadsave_cursor_index, 0);
        break;

      case 0xe08:
        if (g_loadsave_cursor_index == 0)
        {
          break;
        }

        g_loadsave_cursor_index--;
        memmove(edit_buffer + g_loadsave_cursor_index + 1, edit_buffer + g_loadsave_cursor_index + 2,
                  strlen(edit_buffer + g_loadsave_cursor_index + 2) + 1);
        break;

      case 0x5300:
        if (g_loadsave_cursor_index < (int)strlen(edit_buffer + 1))
        {
          memmove(edit_buffer + g_loadsave_cursor_index + 1, edit_buffer + g_loadsave_cursor_index + 2,
                  strlen(edit_buffer + g_loadsave_cursor_index + 2) + 1);
        }
        break;

      case 0x5200:
        g_loadsave_insert_mode = g_loadsave_insert_mode ^ 1;
        break;

      case 0x4700:
        g_loadsave_cursor_index = 0;
        break;

      case 0x4f00:
        g_loadsave_cursor_index = strlen(edit_buffer + 1);
        break;

      case 0x11b:
        g_loadsave_edit_active = 0;
        strcpy(g_loadsave_slot_descriptions[selected_slot], saved_slot_name);

      case 0x1c0d:
        goto restart_menu_loop;

      default:
        key_code = key_code & 0xff;
        if ((((key_code >= 0x41) && (key_code <= 0x5a)) || ((key_code >= 0x61) && (key_code <= 0x7a))) ||
            (((key_code >= 0x30) && (key_code <= 0x39)) || (key_code == 0x20)))
        {
          if (g_loadsave_insert_mode != 0)
          {
            memmove(edit_buffer + g_loadsave_cursor_index + 2, edit_buffer + g_loadsave_cursor_index + 1,
                    (0x100 - g_loadsave_cursor_index) - 1);
          }
          edit_buffer[g_loadsave_cursor_index + 1] = (char)key_code;
          g_loadsave_cursor_index = g_loadsave_cursor_index + 1;
        }
      }

      if (g_loadsave_cursor_index > 63) g_loadsave_cursor_index = 63;
      edit_buffer[64] = 0;
      strcpy(g_loadsave_slot_descriptions[selected_slot], edit_buffer + 1);
      DrawLoadSaveSlotEntry(selected_slot, 2);
    }

    g_loadsave_edit_active = 0;
    strcpy(g_loadsave_slot_descriptions[selected_slot], edit_buffer + 1);
    if (g_loadsave_slot_descriptions[selected_slot][0] == '\0')
    {
      snprintf(g_loadsave_slot_descriptions[selected_slot],
               sizeof(g_loadsave_slot_descriptions[selected_slot]),
               "Save Slot %d", selected_slot + 1);
    }
  }

  adventure_menu_clear();
  FreeSpriteBlob(g_loadsave_frame_sprites[0]);
  if (g_loadsave_cancel_button_sprites[0] != 0)
  {
    for (slot_index = 0; slot_index < 3; slot_index++)
      FreeTrueColorSprite(g_loadsave_cancel_button_sprites[slot_index]);
    g_loadsave_cancel_button_sprites[0] = 0;
    g_loadsave_cancel_button_sprites[1] = 0;
    g_loadsave_cancel_button_sprites[2] = 0;
  }
  return g_loadsave_menu_selection == 0xe ? -1 : g_loadsave_menu_selection;
}

// FUNCTION: SHANDALAR 0x004a97e7
int HandleLoadSaveSlotControlEvent(AdvMenuControl *control, int event_type)
{
  int is_inside_control_bounds;

  if (g_menu_render_guard == 0)
  {
    if ((g_mouse_x < control->x) || (control->x + control->width < g_mouse_x))
    {
      is_inside_control_bounds = 0;
    }
    else if ((g_mouse_y < control->y) || (control->y + control->height < g_mouse_y))
    {
      is_inside_control_bounds = 0;
    }
    else
    {
      is_inside_control_bounds = 1;
    }

    if (is_inside_control_bounds == 0)
    {
      return 0;
    }
  }

  if (control->state == 3)
  {
    return 0;
  }

  DrawLoadSaveSlotEntry(control->selection_value - 4, event_type);
  if ((event_type == 2) && (control->on_activate != (AdvMenuActivateCallback)0))
  {
    control->on_activate(control);
  }
  return 1;
}

// FUNCTION: SHANDALAR 0x004a98de
int ActivateLoadSaveSlotControl(AdvMenuControl *control)
{
  PlaySoundEffectOnChannel("x:sound\\button2.wav", 0xf, 100, 100, 0);
  g_loadsave_menu_selection = control->selection_value;
  return 0;
}

// FUNCTION: SHANDALAR 0x0056c9b0
int ShowHallBackgroundScreen(void)
{
  // Some installations omit this optional screen.
  if (!FileExists("hallback.pic"))
    return 0;
  LoadPcxIntoPageOpaque(1, "hallback.pic");
  BeginOpeningScreen();
  if (!adventure_menu_region(0, 0, g_graphics_pages[1], (SDL_Rect){0, 0, 640, 480},
                             (SDL_Rect){0, 0, global_screen_width, global_screen_height}, 0))
    StretchBlitGraphicsRect(g_page1_window_bounds, 0, 0, 640, 480, g_page0_window_bounds,
                            0, 0, global_screen_width, global_screen_height);
  WaitForInputEventUnlessBlocked();
  adventure_menu_clear();
  return 0;
}
