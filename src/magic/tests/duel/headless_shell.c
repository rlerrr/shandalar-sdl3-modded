/* SDL shell entry points are presentation, never gameplay mocks. */
#include "magic/src/duel_host.h"
#include "shandalar/src/adventure_imgui.h"
void adventure_run_dialog(AdventureDialogDraw draw, void *state)
{ (void)draw; (void)state; duel_host_fail("unexpected adventure dialog request"); }
int adventure_draw_debug(void *state)
{ (void)state; duel_host_fail("unexpected adventure debug menu request"); return 0; }
int shandalar_host_run_facemaker(const char *assets, const char *userdata)
{ (void)assets; (void)userdata; duel_host_fail("unexpected Facemaker request"); return 0; }
void shandalar_host_begin_deckbuilder(void) { duel_host_fail("unexpected deckbuilder request"); }
void shandalar_host_end_deckbuilder(void) { }
void shandalar_host_begin_duel(void) { duel_host_fail("unexpected duel window request"); }
void shandalar_host_end_duel(void) { }
void shandalar_host_pump(void) { duel_host_checkpoint("execution budget exhausted during host pump"); }
