#include "campaign_catalog.h"
#include "shandalar_internal.h"
#include <SDL3/SDL.h>
#include <string.h>

int Palette_FindNearestEntryIndex(int r, int g, int b, unsigned char *palette);

enum { Rows = 11 };

typedef struct {
  int x, y, width, height, split, top, row, pad, buttons;
  int background, highlight, accent, rule;
} Picker;

static int Color(int r, int g, int b)
{
  return Palette_FindNearestEntryIndex(r, g, b, g_palette_data_words.entry_data);
}

/* Fit a label or paragraph to the current font, breaking at spaces when
 * possible. Bound long names and descriptions to their own part of the box. */
static int DrawLines(const char *text, int x, int y, int width, int lines, int color)
{
  int font = g_page0_window_bounds->font_slot;
  while (*text && lines-- > 0) {
    char line[256];
    int n = 0, space = 0, pixels = 0;
    while (text[n] && n < (int)sizeof(line) - 4) {
      pixels += GetFontCharWidth(font, (unsigned char)text[n]);
      if (pixels > width) break;
      if (text[n] == ' ') space = n;
      ++n;
    }
    if (text[n] && space && lines) n = space;
    memcpy(line, text, n);
    line[n] = 0;
    text += n;
    while (*text == ' ') ++text;
    if (*text && !lines) {
      while (n && MeasureTextLineWidth(line) + MeasureTextLineWidth("...") > width)
        line[--n] = 0;
      strcat(line, "...");
    }
    DrawTextLineNoShadow(line, x, y, color);
    y += GetFontLineHeight(font) + ScaleUiCoordinate(2);
  }
  return y;
}

static void DrawButton(int x, int y, int w, int h, char *label, int color, int fill)
{
  FillAdventureRect(g_page0_window_bounds, x, y, w, h, fill);
  DrawCenteredTextLineClamped(label, x + w / 2, y + (h - GetFontLineHeight(7)) / 2, color);
}

static void DrawPicker(const Picker *p, Campaign *items, int count, int selected, int first)
{
  int left = p->x + p->pad, right = p->x + p->width - p->pad;
  int detail = p->split + p->pad, bottom = p->buttons - p->pad;
  FillAdventureRect(g_page0_window_bounds, p->x, p->y, p->width, p->height, p->background);
  g_page0_window_bounds->font_slot = 5;
  DrawCenteredTextLineClamped("Choose a campaign", p->x + p->width / 2, p->y + p->pad, p->accent);
  FillAdventureRect(g_page0_window_bounds, left, p->top - p->pad / 2, right - left, 1, p->rule);
  FillAdventureRect(g_page0_window_bounds, p->split, p->top, 1, bottom - p->top, p->rule);
  g_page0_window_bounds->font_slot = 7;
  int line = GetFontLineHeight(7);
  for (int i = first; i < count && i < first + Rows; ++i) {
    int y = p->top + (i - first) * p->row;
    if (i == selected) {
      FillAdventureRect(g_page0_window_bounds, left, y, p->split - left - p->pad, p->row, p->highlight);
      FillAdventureRect(g_page0_window_bounds, left, y, ScaleUiCoordinate(2), p->row, p->accent);
    }
    DrawLines(items[i].title, left + p->pad / 2, y + (p->row - line) / 2,
              p->split - left - 2 * p->pad, 1, i == selected ? p->accent : 0xff);
  }
  int y = DrawLines(items[selected].title, detail, p->top + (p->row - line) / 2, right - detail, 3, p->accent);
  y += p->pad;
  DrawLines(items[selected].description, detail, y, right - detail,
            (bottom - y) / (line + ScaleUiCoordinate(2)), 0xff);

  int button = (right - detail - p->pad) / 2;
  DrawButton(detail, p->buttons, button, p->row, "Cancel", 0xff, p->highlight);
  DrawButton(right - button, p->buttons, button, p->row, "Select", p->background, p->accent);
  if (count > Rows) {
    int w = (p->split - left - 2 * p->pad) / 2;
    if (first) DrawButton(left, p->buttons, w, p->row, "Previous", 0xff, p->highlight);
    if (first + Rows < count) DrawButton(left + w + p->pad, p->buttons, w, p->row, "Next", 0xff, p->highlight);
  }
}

int PickCampaign(Campaign *items, int count, int current)
{
  Picker p;
  p.width = ScaleUiCoordinate(588);
  p.height = ScaleUiCoordinate(380);
  p.x = (global_screen_width - p.width) / 2;
  p.y = (global_screen_height - p.height) / 2;
  p.pad = ScaleUiCoordinate(12);
  p.split = p.x + ScaleUiCoordinate(314);
  p.top = p.y + ScaleUiCoordinate(49);
  p.row = ScaleUiCoordinate(25);
  p.buttons = p.y + p.height - p.pad - p.row;
  p.background = Color(40, 32, 58);
  p.highlight = Color(78, 63, 100);
  p.accent = Color(255, 222, 148);
  p.rule = Color(140, 119, 151);

  int selected = current, drawn = -1, result = -1;
  int saved_font = g_page0_window_bounds->font_slot;
  ClearInputAndWaitForMouseRelease();
  DrawDialogBoxFrameAutoStyle(p.x, p.y, p.width, p.height, 0xe3);
  for (;;) {
    int first = selected / Rows * Rows;
    if (drawn != selected) {
      HideMouseCursorNested();
      DrawPicker(&p, items, count, selected, first);
      ShowMouseCursorNested();
      drawn = selected;
    }
    UpdateMouseSnapshot();
    if (HasQueuedKeyInput()) {
      int key = PopNormalizedQueuedKeyInput();
      if (key == 27) break;
      if (key == 13 || key == ' ') { result = selected; break; }
      if (key == 0x4800 && selected > 0) --selected;
      if (key == 0x5000 && selected + 1 < count) ++selected;
      continue;
    }
    if (!(g_mouse_button_mask_snapshot & 1) || (g_mouse_button_down_mask & 1)) continue;
    int x = g_mouse_x_snapshot, y = g_mouse_y_snapshot;
    int left = p.x + p.pad, right = p.x + p.width - p.pad;
    if (x < left || x > right) continue;
    if (y >= p.top && y < p.top + Rows * p.row && x < p.split - p.pad) {
      int index = first + (y - p.top) / p.row;
      if (index < count) selected = index;
    } else if (y >= p.buttons && y <= p.buttons + p.row) {
      int detail = p.split + p.pad;
      int button = (right - detail - p.pad) / 2;
      if (x >= right - button) { result = selected; break; }
      if (x >= detail && x <= detail + button) break;
      int w = (p.split - left - 2 * p.pad) / 2;
      if (first && x <= left + w) selected = first - Rows;
      if (first + Rows < count && x >= left + w + p.pad && x <= p.split - p.pad)
        selected = first + Rows;
    }
  }
  g_page0_window_bounds->font_slot = saved_font;
  return result;
}
