#ifndef SHANDALAR_INSPIRED_TRIGGER_H
#define SHANDALAR_INSPIRED_TRIGGER_H

/* Flush deferred, non-targeting Inspired abilities at a normal priority boundary.
   Untap-step abilities join the ordinary beginning-of-upkeep trigger window. */
void manalinkeh_dispatch_pending_inspired(void);

/* Execution context, not pending game state. Balanced across nested stack
   resolutions and cleared when starting a duel. */
extern int duel_stack_resolution_depth;

#endif
