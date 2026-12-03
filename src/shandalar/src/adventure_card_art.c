#include "adventure_card_art.h"
#include "platform/asset_manager.h"
#include <string.h>

static AdventureCardArtScene *current_scene;
static int drawing;

void adventure_card_art_begin(AdventureCardArtScene *scene)
{
  scene->previous = current_scene;
  scene->revision = shandalar_assets_revision();
  scene->count = 0;
  current_scene = scene;
}

void adventure_card_art_end(AdventureCardArtScene *scene)
{
  if (current_scene == scene)
    current_scene = scene->previous;
}

static void paint_view(const AdventureCardArtView *view)
{
  RECT rect = view->rect;
  int saved = SaveDC(view->dc);
  IntersectClipRect(view->dc, rect.left, rect.top, rect.right, rect.bottom);
  if (view->full_card)
    DrawFullCard(view->dc, &rect, view->card, 0, 1, 1, view->artist_format);
  else
    DrawSmallCard(view->dc, &rect, view->card, 0, 1);
  RestoreDC(view->dc, saved);
}

void adventure_card_art_draw(HDC dc, const RECT *rect, card_ptr_t *card,
                             int full_card, const char *artist_format)
{
  AdventureCardArtView view = {dc, *rect, card, full_card, artist_format};
  unsigned int i;
  ++drawing;
  paint_view(&view);
  --drawing;
  if (!current_scene)
    return;
  /* A changed ante/preview at the same position replaces its old record.
   * Append it last to preserve the screen's drawing order and overlap. */
  for (i = 0; i < current_scene->count; ++i) {
    AdventureCardArtView *old = &current_scene->views[i];
    if (old->dc == dc && old->rect.left == rect->left && old->rect.top == rect->top &&
        old->rect.right == rect->right && old->rect.bottom == rect->bottom) {
      memmove(old, old + 1, (current_scene->count - i - 1) * sizeof(*old));
      --current_scene->count;
      break;
    }
  }
  if (current_scene->count < SDL_arraysize(current_scene->views))
    current_scene->views[current_scene->count++] = view;
}

void adventure_card_art_refresh(void)
{
  unsigned int i;
  unsigned int revision = shandalar_assets_revision();
  AdventureCardArtScene *scene = current_scene;
  if (!scene || drawing || scene->revision == revision)
    return;
  scene->revision = revision;
  ++drawing;
  for (i = 0; i < scene->count; ++i)
    paint_view(&scene->views[i]);
  --drawing;
}
