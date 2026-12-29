#ifndef SHANDALAR_GRAVEYARD_DEATHS_H
#define SHANDALAR_GRAVEYARD_DEATHS_H

// Per-turn bit in the rules engine, cleared with the other trap conditions.
#define TRAP_OPPONENT_DESTROYED_NONCREATURE 0x60e

/* Canonical identities of cards that entered a graveyard from play this turn.
   Reuse vacated slots: at most 500 such identities can still be in either grave. */
extern int graveyard_death_sources[2][500];
extern int graveyard_death_turn;
extern int first_graveyard_source_this_turn;
int entered_graveyard_this_turn(int player, int position);
void manalinkeh_record_graveyard_death(int player, int source);

#endif
