#ifndef SHANDALAR_CAST_UNTAP_TRIGGER_H
#define SHANDALAR_CAST_UNTAP_TRIGGER_H

/* Materialize one selected Talisman trigger and announce its independent target.
   Returns its stack source, the unchanged source, or -1 if no target exists. */
int manalinkeh_prepare_cast_untap_trigger(int player, int card);

#endif
