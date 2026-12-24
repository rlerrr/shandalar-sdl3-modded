#pragma once

#ifdef __cplusplus
extern "C" {
#endif

/* Draw once per frame. Return zero to resume Adventure after this frame. */
typedef int (*AdventureDialogDraw)(void *state);
void adventure_run_dialog(AdventureDialogDraw draw, void *state);

typedef struct AdventureDebugDialog {
  const char *lairs[19];
  const char *magic[12];
  struct {
    const char *article;
    const char *name;
    int tier;
  } creatures[57];
  int creature_count;
  int has_free_slot;
  int reveal;
  int magic_bits;
  int enabled_magic;
  int tier;
  int lair;
  int creature;
} AdventureDebugDialog;

int adventure_draw_debug(void *state);

#ifdef __cplusplus
}
#endif
