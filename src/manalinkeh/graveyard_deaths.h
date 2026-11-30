#ifndef SHANDALAR_GRAVEYARD_DEATHS_H
#define SHANDALAR_GRAVEYARD_DEATHS_H

/* Canonical identities of cards that entered a graveyard from play this turn.
   Reuse vacated slots: at most 500 such identities can still be in either grave. */
extern int graveyard_death_sources[2][500];
extern int graveyard_death_turn;
void manalinkeh_record_graveyard_death(int player, int source);

#endif
