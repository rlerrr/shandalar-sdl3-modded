#include "manalink.h"
#include "../graveyard_deaths.h"

/* Canonical recovered helper declarations. */
void seek_grave_to_reanimate_this_turn(int player, int t_player, int selected_type,
                                            reanimate_mode_t mode);

#define TOKEN_FLAG (1<<31)

void increase_dead_count(int player, int iid, int is_tok)
{
  int card;
  card_instance_t *instance;
  target_t *dead_iid_slot;

  card = get_deadbox_card(player);
  if (-1 < card)
  {
    instance = get_card_instance(player, card);
    if (is_tok != 0)
    {
      iid = iid | 0x80000000;
    }
    dead_iid_slot = instance->targets;
    do
    {
      if (dead_iid_slot->player == -1)
      {
        dead_iid_slot->player = iid;
        break;
      }
      dead_iid_slot = (target_t *)&dead_iid_slot->card;
    } while (dead_iid_slot <= &instance->targets[0x11].card);
    hack_silent_counters = hack_silent_counters + 1;
    add_counters(player, card, player, card, COUNTER_DEATH, 1);
    if (is_tok == 0)
    {
      add_counters(player, card, player, card, COUNTER_CORPSE, 1);
      hack_silent_counters = hack_silent_counters + -1;
    }
    else
    {
      hack_silent_counters = hack_silent_counters + -1;
    }
  }
  return;
}

int get_dead_count(int player, int mode){
	// mode is the card_type to check plus the flags check "gdc_flags_t" in "manalink.h" for the detail of "mode"

	int amount = 0;

	int p, *q;
	for (p = 0; p < 2; ++p){
		if (p == player || player == 2){
			int dbc = get_deadbox_card(p);
			if (dbc > -1){
				if (mode == TYPE_PERMANENT || mode == TYPE_ANY){
					amount += count_counters(p, dbc, COUNTER_DEATH);
				} 
				else if (mode == (TYPE_PERMANENT|GDC_NONTOKEN) || mode == (TYPE_ANY|GDC_NONTOKEN)){
					amount += count_counters(p, dbc, COUNTER_CORPSE);
				} 
				else {
					card_instance_t* instance = get_card_instance(p, dbc);
					for (q = &instance->targets[0].player; q <= &instance->targets[17].card; ++q){
						if (*q != -1){
							int tok = (*q & TOKEN_FLAG) ? TARGET_TYPE_TOKEN : 0;
							int iid = *q & ~TOKEN_FLAG;
							int typ = get_type(-1, iid) | tok;
							/* Note that TYPE_ENCHANTMENT won't be set for planeswalkers here.  That turns out not to be a problem, since all valid combations
							 * of TYPE_PERMANENT/TYPE_ANY are checked for above - except for combinations of those with GDC_NONPLANESWALKER, which we want to
							 * fail anyway. */

							if ((mode & typ)
								&& !((mode & GDC_NONTOKEN) && tok)
								&& !((mode & GDC_NONPLANESWALKER) && (typ & TARGET_TYPE_PLANESWALKER))){
								++amount;
							}
						}
					}
				}
			}
		}
	}
	return amount;
}

void reset_dead_count(void)
{
  memset(graveyard_death_sources, -1, sizeof(graveyard_death_sources));
  graveyard_death_turn = turn_count;
  int card;
  card_instance_t *instance;
  target_t *dead_record;
  int player;

  player = 0;
  do
  {
    card = get_deadbox_card(player);
    if (card < 0)
    {
      return;
    }
    instance = get_card_instance(player, card);
    remove_all_counters(player, card, player, card, ~COUNTER_P1_P1);
    dead_record = instance->targets;
    do
    {
      dead_record->player = -1;
      dead_record->card = -1;
      dead_record = dead_record + 1;
    } while (dead_record != instance->targets + 0x12);
    player = player + 1;
  } while (player != 2);
  return;
}

int card_deadbox(int player, int card, event_t event){

	if (IS_AI(player)){
		return 0;
	}

	if(event == EVENT_GRAVEYARD_FROM_PLAY){
		if( affected_card_controller == -1 || affected_card == -1 ){ return 0; }
		if( ! in_play(affected_card_controller, affected_card) ){ return 0; }
		card_instance_t *dead = get_card_instance( affected_card_controller, affected_card );
		if( dead->kill_code > 0 && dead->kill_code != KILL_EXILE ){
			if( is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
				int t_player = is_stolen(affected_card_controller, affected_card) ? 1-affected_card_controller : affected_card_controller;
				/* Roughly half the deadbox uses want the state of the card as it left play (i.e., internal_card_id - for example, the Innistrad block morbid
				 * ability should activate for a Sculpting Steel destroyed while copying an artifact creature) and half want it as it is in the graveyard (i.e.,
				 * original_internal_card_id - for example, Grim Return should not be able to target a Sculpting Steel destroyed while copying an artifact
				 * creature).
				 *
				 * I'm not even going to try to sort them out.  For now, store original_internal_card_id mainly because internal_card_id's of dynamically-
				 * created card types stop being valid at end of turn if there's no card in play still using them.
				 *
				 * Probably the way forward is to store the card's type as it dies in the high word of each half-target - only 14 bits are needed for an
				 * internal_card_id.  We'd want to juggle everything in type_t to fit into a word first; currently TARGET_TYPE_PLANESWALKER does not. */
				increase_dead_count(t_player, get_original_internal_card_id(affected_card_controller, affected_card), is_token(affected_card_controller, affected_card));
			}
		}
	}

	if (event == EVENT_CAN_ACTIVATE){
		return !IS_AI(player) && (count_counters(player, card, COUNTER_CORPSE) || count_counters(1-player, get_deadbox_card(1-player), COUNTER_CORPSE));
	}

	if( event == EVENT_ACTIVATE ){
		char buffer[600];
		int i;
		for(i=0; i<2; i++){
			int dbc = get_deadbox_card(i);
			if( dbc > -1 ){
				int pos = 0;
				if( i == player ){
					pos += scnprintf(buffer, 600, "Your");
				}
				else{
					pos += scnprintf(buffer, 600, "Your opponent's");
				}
				pos += scnprintf(buffer+pos, 600-pos, " Deadbox contains:\n");
				card_instance_t* instance = get_card_instance(i, dbc);
				int q;
				int amount = 0;
				for (q = 0; q < 18; ++q){
					if( instance->targets[q].player != -1 ){
						int iid = instance->targets[q].player;
						if( iid & TOKEN_FLAG ){
							iid &= ~TOKEN_FLAG;
						}
						card_ptr_t* c = cards_ptr[ cards_data[iid].id ];
						pos += scnprintf(buffer + pos, 600-pos, " %s\n", c->name);
						amount++;
					}
					if( instance->targets[q].card != -1 ){
						int iid = instance->targets[q].card;
						if( iid & TOKEN_FLAG ){
							iid &= ~TOKEN_FLAG;
						}
						card_ptr_t* c = cards_ptr[ cards_data[iid].id ];
						pos += scnprintf(buffer + pos, 600-pos, " %s\n", c->name);
						amount++;
					}
				}
				if( amount > 0 ){
					do_dialog(player, player, card, -1, -1, buffer, 0);
				}
			}
		}
		cancel = 1;
	}

	if( event == EVENT_CAN_SKIP_TURN && player == 0 ){
		reset_dead_count();
	}

	return 0;
}

void reanimate_all_dead_this_turn(int player, int selected_type){
	return seek_grave_to_reanimate_this_turn(player, player, selected_type, REANIMATE_DEFAULT);
}

void return_all_dead_this_turn_to_hand(int player, int selected_type){
	return seek_grave_to_reanimate_this_turn(player, player, selected_type, REANIMATE_RETURN_TO_HAND);
}

/* Keep the canonical graveyard identity, rather than an IID or a filtered
   chooser index. An older copy, a discarded copy, and a later re-entry are
   different objects even when they have the same printed name. */
int graveyard_death_sources[2][500];
int graveyard_death_turn = -1;

void manalinkeh_record_graveyard_death(int player, int source)
{
  if (graveyard_death_turn != turn_count){
    memset(graveyard_death_sources, -1, sizeof(graveyard_death_sources));
    graveyard_death_turn = turn_count;
  }
  for (int i = 0; i < 500; ++i)
    if (graveyard_death_sources[player][i] == -1 ||
        find_in_graveyard_by_source(player, graveyard_death_sources[player][i], -1) == -1){
      graveyard_death_sources[player][i] = source;
      return;
    }
}

static int graveyard_card_died_this_turn(int player, int pos)
{
  if (graveyard_death_turn != turn_count) return 0;
  for (int i = 0; i < 500; ++i)
    if (graveyard_death_sources[player][i] == graveyard_source[player][pos]) return 1;
  return 0;
}

int choose_a_dead_this_turn(int player, int card, int t_player, int can_cancel,
                           int ai_selection_mode, test_definition_t *test, int target_pos)
{
  int candidates[2][500], positions[2][500], count[2] = {0, 0};
  for (int p = 0; p < 2; ++p){
    if ((t_player != p && t_player != ANYBODY) || graveyard_has_shroud(p)) continue;
    const int *grave = get_grave(p);
    for (int i = 0; i < 500 && grave[i] != -1; ++i)
      if (graveyard_card_died_this_turn(p, i) && new_make_test(p, grave[i], -1, test)){
        positions[p][count[p]] = i;
        candidates[p][count[p]++] = grave[i];
      }
  }
  if (!count[0] && !count[1]) return -1;
  int p = count[0] ? 0 : 1;
  if (count[0] && count[1]){
    target_definition_t td;
    base_target_definition(player, card, &td, 0);
    td.zone = TARGET_ZONE_PLAYERS;
    td.allow_cancel = can_cancel;
    target_t chosen;
    load_text(NULL, "TARGET_GRAVEYARD");
    if (!select_target(player, card - 1000, &td, text_lines[0], &chosen)) return -1;
    p = chosen.player;
  }
  int selected = select_card_from_zone(player, p, candidates[p], count[p], can_cancel,
                                      ai_selection_mode, -1, test);
  if (selected < 0) return -1;
  int pos = positions[p][selected];
  card_instance_t *instance = get_card_instance(player, card);
  instance->targets[target_pos].player = p;
  instance->targets[target_pos + 1].player = pos;
  instance->targets[target_pos + 1].card = graveyard_source[p][pos];
  return pos;
}

int has_type_dead_this_turn_in_grave(int player, test_definition_t *test)
{
  for (int p = 0; p < 2; ++p){
    if (player != p && player != ANYBODY) continue;
    const int *grave = get_grave(p);
    for (int i = 0; i < 500 && grave[i] != -1; ++i)
      if (graveyard_card_died_this_turn(p, i) && new_make_test(p, grave[i], -1, test)) return 1;
  }
  return 0;
}

#ifndef SHANDALAR
/* ManalinkEh 2022: 0x2671e30; original functions/deadbox.c:179. */
void seek_grave_to_reanimate_this_turn(int player, int t_player, int selected_type,
                                       reanimate_mode_t mode)
{
  int non_pw = selected_type & 0x40000000U;
  for (int p = 0; p < 2; ++p)
  {
    if (t_player != p && t_player != 2)
      continue;
    int dbc = get_deadbox_card(p);
    if (dbc < 0)
      continue;
    card_instance_t *instance = get_card_instance(p, dbc);
    for (int dead_slot = 0; dead_slot < 36; ++dead_slot)
    {
      int iid = dead_slot & 1 ? instance->targets[dead_slot / 2].card
                              : instance->targets[dead_slot / 2].player;
      if (iid < 0 || !is_what(-1, iid, selected_type & 0x3fffffff))
        continue;
      iid = dead_slot & 1 ? instance->targets[dead_slot / 2].card
                          : instance->targets[dead_slot / 2].player;
      if (non_pw)
      {
        if (is_planeswalker(-1, iid))
          continue;
        iid = dead_slot & 1 ? instance->targets[dead_slot / 2].card
                            : instance->targets[dead_slot / 2].player;
      }
      seek_grave_for_id_to_reanimate(player, -1, p, (unsigned int)cards_data[iid].id, mode);
    }
  }
}

#endif
