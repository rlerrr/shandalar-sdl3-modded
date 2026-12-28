#ifndef MANALINK_ZONE_ACTIONS_H
#define MANALINK_ZONE_ACTIONS_H

/* UI selections use an encoding outside the active card-slot range. */
#define DUEL_GRAVEYARD_ACTION_BASE 0x10000
#define DUEL_GRAVEYARD_ACTION_LIMIT (DUEL_GRAVEYARD_ACTION_BASE + 500)
#define DUEL_EXILE_ACTION_BASE 0x20000
#define DUEL_EXILE_ACTION_LIMIT (DUEL_EXILE_ACTION_BASE + 1000)

/* zone: 0 hand, 1 graveyard, 2 own exile, 3 opponent's exile. */
int manalinkeh_graveyard_action_modes(int player, int index);
int manalinkeh_zone_action_available(int player, int zone, int index);
int manalinkeh_prepare_zone_action(int player, int zone, int index);
void manalinkeh_release_zone_action(int player, int card);
const char* manalinkeh_hand_action_label(int player, int card);
void manalinkeh_zone_actions_cleanup(void);
int manalinkeh_has_zone_actions(int player);
int manalinkeh_is_zone_action(int player, int card);

/* Compatibility dispatcher for the existing all-cards menu. */
int zone_actions(int player, int card, event_t event, int zone, int index);

#endif
