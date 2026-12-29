#pragma once

#ifdef __cplusplus
extern "C" {
#endif

// In a two-seat duel, either seat can control the other's next non-skipped
// turn. Only input ownership changes. All game actions use the original seat.
typedef struct {
  unsigned pending;
  unsigned active;
} TurnControl;
extern TurnControl duel_turn_control;

static inline void control_next_turn(int target)
{
  duel_turn_control.pending |= 1u << target;
}

static inline int decision_player(int seat)
{
  return (unsigned)seat < 2 && (duel_turn_control.active & (1u << seat)) ? 1 - seat : seat;
}

#ifdef __cplusplus
}
#endif
