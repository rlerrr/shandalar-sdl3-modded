#ifndef SHANDALAR_ADVENTURE_CARD_ART_H
#define SHANDALAR_ADVENTURE_CARD_ART_H

#include "drawcardlib/Drawcardlib.h"

typedef struct AdventureCardArtView {
  HDC dc;
  RECT rect;
  card_ptr_t *card;
  int full_card;
  const char *artist_format;
} AdventureCardArtView;

/* Stack-owned scope for a static card display. End it before replacing the
 * screen or entering another screen; scopes may nest for modal dialogs. */
typedef struct AdventureCardArtScene {
  struct AdventureCardArtScene *previous;
  unsigned int revision;
  unsigned int count;
  AdventureCardArtView views[64];
} AdventureCardArtScene;

#ifdef __cplusplus
extern "C" {
#endif
void adventure_card_art_begin(AdventureCardArtScene *scene);
void adventure_card_art_end(AdventureCardArtScene *scene);
void adventure_card_art_refresh(void);
void adventure_card_art_draw(HDC dc, const RECT *rect, card_ptr_t *card,
                             int full_card, const char *artist_format);
#ifdef __cplusplus
}
#endif

#endif
