#ifndef SHANDALAR_BLOCKED_TRIGGER_H
#define SHANDALAR_BLOCKED_TRIGGER_H

/* Deferred targeted becomes-blocked abilities use the ordinary trigger stack.
   Prepare targets only when the selected ability is actually announced. */
void manalinkeh_dispatch_pending_blocked(void);
int manalinkeh_prepare_blocked_trigger(int player, int card);
int manalinkeh_assigns_as_unblocked(int player, int card);
int manalinkeh_assigns_no_combat_damage(int player, int card);

#endif
