#include "manalink.h"
#include <windows.h>

int is_legendary(int player, int card){
	// use player = -1 if is a value from deck/graveyard/rfg

	int value = 0;
	if( player != -1 ){
		if (check_special_flags3(player, card, SF3_LEGEND_RULE_DISABLED))
			return 0;
		if (player != -1 && check_status(player, card, STATUS_TRIGGER_CARD))
			return 0;
		if (get_original_id(player, card) == CARD_ID_SPARK_DOUBLE){
			return 0;
		}
		if (get_original_id(player, card) == CARD_ID_SAKASHIMA_THE_IMPOSTOR){
			return 1;
		}
		// Continuous effects can add legendary without changing the printed card.
		return has_subtype(player, card, SUBTYPE_LEGEND);
	}
	else{
		if( !has_subtype_by_id(-1, cards_data[card].id, SUBTYPE_LEGEND) ){
			return 0;
		}
		 value = cards_data[card].subtype;
	}

	if( value == 0x0e || value == 0x0f ){
		return 1;
	}

	return 0;
}

int suppress_legend_rule = 0;	// temporarily disables
void check_legend_rule(int player, int card, event_t event){
	if (suppress_legend_rule || player < 0 || card < 0)
		return;
	if (!is_legendary(player, card) || (player_bits[player] & PB_LEGEND_RULE_DISABLED))
		return;
#if 0
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me( player, card ) && reason_for_trigger_controller == player ){
		if( trigger_cause_controller == player && trigger_cause == card && !( player_bits[player] & PB_LEGEND_RULE_DISABLED) ){
			if( event == EVENT_END_TRIGGER ){
					int id = get_card_name(player, card);
					verify_legend_rule(player, card, id);
#pragma message "'Temporary' hack so the legend's other come-into-play triggers work right, though this should really be checked in EVENT_STATIC_EFFECTS instead - http://www.slightlymagic.net/forum/viewtopic.php?t=13661"
					/* The kill_card() call in true_verify_legend_rule() overwrites at least affected_card_controller/affected_card and trigger_condition, and
					 * they don't get restored in time for other come-into-play triggers on this card to recognize them.  We know what almost all the conditions
					 * for etb_ability() were at the start of this call, though, so restore them all. */
					if (in_play(player, card)){
						trigger_condition = TRIGGER_COMES_INTO_PLAY;
						affected_card_controller = player;
						affected_card = card;
						reason_for_trigger_controller = player;
						trigger_cause_controller = player;
						trigger_cause = card;
					} else {
						trigger_condition = -1;	// Note that this will only last until the containing function returns; resolve_trigger() restores it.
					}
					// end hack
			}
		}
	}
#endif

	if (event == EVENT_STATIC_EFFECTS){
		true_verify_legend_rule(player, card, get_card_name(player, card));
	}
}

int true_verify_legend_rule(int player, int card, int id){
	if( id == -1 ){ //Checking for a card with no name (a face-down card, maybe)
		return 0;
	}

	card_instance_t* inst;
	uint32_t sakashima = get_internal_card_id_from_csv_id(CARD_ID_SAKASHIMA_OF_A_THOUSAND_FACES);
	if( (inst = get_card_instance(player, card)) != NULL && inst->original_internal_card_id == sakashima && !is_humiliated(player, card, AL_STATIC) )
		return 0;

	int l_count = 0, c = 0;
	for (c = 0; c < active_cards_count[player]; ++c){
		if( (inst = in_play(player, c)) && !is_what(player, c, TYPE_EFFECT) ){
			if( get_card_name(player, c) == id && !is_this_dying(player, c) && (is_legendary(player, c) && !(inst->original_internal_card_id == sakashima && !is_humiliated(player, c, AL_STATIC))) ){
				++l_count;
			}
			else{
				state_untargettable(player, c, 1);
			}
		}
	}
	if( l_count > 1 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		instance->number_of_targets = 0;

		if( select_target(player, card, &td, "Legend Rule: choose a permanent to sacrifice.", &(instance->targets[0])) ){
			remove_state(player, -1, STATE_CANNOT_TARGET);	// before killing, in case it causes a trigger that targets something
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_STATE_BASED_ACTION);
		}
	}
	remove_state(player, -1, STATE_CANNOT_TARGET);
	if( l_count > 1 ){
		return 1;
	}
	return 0;
}

int verify_legend_rule(int player, int card, int id){
	if( is_legendary(player, card) && !suppress_legend_rule && !(player_bits[player] & PB_LEGEND_RULE_DISABLED) ){
		return true_verify_legend_rule(player, card, id);
	}
	return 0;
}

extern int timestamp_card[500];
extern int timestamp_player[500];

int backend_of_control_magic(int player, int card);

int gain_control_impl(int player, int card)
{
  // What this function do: 1-player gains control of (player, card)

  // And this fucking disaster is why decompilations shouldn't ever be publicly posted.

  card_instance_t* oldinst = get_card_instance(player, card);
  int old_ts = oldinst->timestamp;
  int new_card = add_card_to_hand_exe(1 - player, oldinst->internal_card_id);

  if (new_card != -1)
	{
	  card_instance_t* newinst = get_card_instance(1-player, new_card);

	  memcpy_inst_and_ext(newinst, oldinst);

	  newinst->ext->host_summoning_sickness = 1;
  newinst->ext->turn_etb = (int16_t)turn_count;
      newinst->regen_status |= KEYWORD_RECALC_ABILITIES;
      newinst->state |= STATE_SUMMONSICK_BOTH;
	  newinst->state &= ~(STATE_ATTACKING | STATE_BLOCKING);

	  timestamp_player[old_ts] = 1-player;
	  timestamp_card[old_ts] = new_card;

	  for (int p = 0; p < 2; ++p)
		for (int c = 0; c < active_cards_count[p]; ++c)
		  {
			card_instance_t* inst = get_card_instance(p, c);

			if (inst->damage_target_player == player && inst->damage_target_card == card)
			  {
				inst->damage_target_player = 1-player;
				inst->damage_target_card = new_card;
			  }

			if (inst->damage_source_player == player && inst->damage_source_card == card)
			  {
				inst->damage_source_player = 1-player;
				inst->damage_source_card = new_card;
			  }

			for (int i = 0; i < inst->number_of_targets; ++i)
			  if (inst->targets[i].player == player && inst->targets[i].card == card)
				{
				  inst->targets[i].player = 1-player;
				  inst->targets[i].card = new_card;
				}
		  }
	}

  type_t typ = cards_data[oldinst->internal_card_id].type;	// yes, raw, Manalink sloppiness has kept these globals
  if (typ & TYPE_CREATURE)									// from being anything like accurate for a very long time
	++creature_count[1-player];
  if (typ & TYPE_ARTIFACT)
	++artifact_count[1-player];
  if (typ & TYPE_ENCHANTMENT)
	++enchantment_count[1-player];
  types_of_cards_on_bf[1-player] |= typ;

  redraw_libraries();	// so ancient debugging data gets redrawn

  oldinst->token_status |= STATUS_CANNOT_LEAVE_PLAY | STATUS_OBLITERATED;

  kill_card_exe(player, card, KILL_EXILE);

  if (event_flags & EA_CONTROLLED)
	dispatch_event(1-player, new_card, EVENT_CARDCONTROLLED);

  // A control Aura's continuous effect follows its controller.
  if (new_card >= 0 && (typ & TYPE_ENCHANTMENT) &&
      check_special_flags3(1-player, new_card, SF3_IS_STEALING_AURA)){
    card_instance_t* aura = get_card_instance(1-player, new_card);
    int host = aura->damage_target_card;
    if (aura->damage_target_player == player && host >= 0 && in_play(player, host) &&
        gain_control_permanently_no_sound(1-player, player, host) >= 0){
      aura->state ^= STATE_POWER_STRUGGLE;
    }
  }

  return new_card;
}

int switch_control(int player, int card, int tar_player, int tar_card ){
	int legacy_card = create_legacy_effect_exe(player, card, LEGACY_EFFECT_ALADDIN, tar_player, tar_card );
	card_instance_t *legacy = get_card_instance(player, legacy_card);
	legacy->damage_source_player = -1;
	legacy->damage_source_card = -1;
	legacy->token_status |= STATUS_PERMANENT;
	legacy->targets[0].player = player;
	legacy->targets[0].card = card;
	legacy->number_of_targets = 1;
	backend_of_control_magic(player, legacy_card);
	legacy->token_status |= STATUS_CONTROLLED;
	play_sound_effect(WAV_CONTROL);
	int result = gain_control_impl(legacy->damage_target_player, legacy->damage_target_card);
	legacy->damage_target_player = 1-tar_player;
	legacy->damage_target_card = result;
	if( check_special_flags(1-tar_player, result, SF_ECHO_TO_PAY) ){
		remove_special_flags3(1-tar_player, result, SF3_ECHO_PAID);
	}
	//legacy->info_slot = 333;
	return legacy_card;
}

int gain_control(int player, int card, int tar_player, int tar_card ){ // use only if it targets only an opponent's creature
	if( player == tar_player || check_for_guardian_beast_protection(tar_player, tar_card) ){
		return -1;
	}
	return switch_control(player, card, tar_player, tar_card);
}

static int generic_control_legacy(int player, int card, event_t event){

	/* Targets:
	 * card_instance_t::damage_target_player/card: permanent this is attached to
	 * 0: source of effect
	 * 1.player: sp_abilities
	 * 1.card: at end of turn, kill player/1.card in addition to player/card.
	 * 2.player: power modification
	 * 2.card: toughness modification
	 * 3.player: abilities
	 * 3.card: csvid of source of effect (also in card_instance_t::display_pic_csv_id)
	 * 4.player: added subtypes
	 * 4.card: &1: enable special handling for certain cards (by csvid) */

	if( player < 0 || card < 0 ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( instance->damage_target_player > -1 ){
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		int s_player = instance->targets[0].player;
		int s_card = instance->targets[0].card;

		int mode = instance->targets[1].card;

		if( instance->targets[1].player > 0 ){
			special_abilities(t_player, t_card, event, instance->targets[1].player, player, card);
		}

		if( instance->targets[2].player > 0 && event == EVENT_POWER && affect_me(t_player, t_card) ){
			event_result += instance->targets[2].player;
		}

		if( instance->targets[2].card > 0 && event == EVENT_TOUGHNESS && affect_me(t_player, t_card) ){
			event_result += instance->targets[2].card;
		}

		if( instance->targets[3].player > 0 && event == EVENT_ABILITIES && affect_me(t_player, t_card) ){
			event_result += instance->targets[3].player;
		}

		if( instance->targets[4].player >= 0 ){
			if( BYTE0(instance->targets[4].player) )
				attached_is_additional_subtype(player, card, event, BYTE0(instance->targets[4].player));
			if( BYTE2(instance->targets[4].player) )
				attached_is_forced_subtype(player, card, event, BYTE2(instance->targets[4].player));
		}

		if (instance->targets[4].card > 0 && (instance->targets[4].card & 1) && instance->targets[3].card == CARD_ID_FLASH_CONSCRIPTION){
			spirit_link_effect(t_player, t_card, event, instance->targets[0].player);
		}

		if( (event == EVENT_DECLARE_BLOCKERS || event == EVENT_ABILITIES) && instance->targets[3].card == CARD_ID_LOSE_CALM ){
			fx_menace(player, card, event);
		}

		if( mode && (mode & (GCUS_UNTIL_EOT | GCUS_EO_YOUR_T)) && eot_trigger(player, card, event) && ((mode & GCUS_EO_YOUR_T) ? current_turn == player : 1) ){
			if( instance->targets[3].card == CARD_ID_SLAVE_OF_BOLAS ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
				return 0;
			}
			if( instance->targets[3].card == CARD_ID_MAGUS_OF_THE_UNSEEN || instance->targets[3].card == CARD_ID_RAY_OF_COMMAND ){
				tap_card(t_player, t_card);
			}
			re_enable_the_other_most_recent_control_effect_attached_to_me(t_player, t_card, player, card);
			if( check_state(player, card, STATE_POWER_STRUGGLE) && check_status(player, card, STATUS_CONTROLLED) ){
				gain_control_impl(t_player, t_card);
			}
			kill_card(player, card, KILL_EXILE);
		}

		int mode_mask = GCUS_CONTROLLED | GCUS_TAPPED | GCUS_BURY_IF_TAPPED_OR_LEAVE_PLAY | GCUS_CHECK_POWER | GCUS_ENCHANTED |
						GCUS_SOURCE_IN_PLAY;
		if( mode && (mode & mode_mask) ){
			if(	event == EVENT_STATIC_EFFECTS || event == EVENT_CARDCONTROLLED || event == EVENT_LEAVES_PLAY_ABILITY ||
				(trigger_condition == TRIGGER_LEAVE_PLAY && affect_me(player, card)) )
			{
				if( instance->targets[5].player == -1 ){	// hasn't changed control for the first time yet
					instance->targets[5].player = 1;
					return 0;
				}

				int end_effect = 0;

				other_leaves_play(player, card, s_player, s_card, event, 0, 0);

				if (event == EVENT_LEAVES_PLAY_ABILITY)
				{
					if (mode & GCUS_BURY_IF_TAPPED_OR_LEAVE_PLAY){
						kill_card(t_player, t_card, KILL_BURY);
						end_effect = 1;
					}
					if (mode & GCUS_SOURCE_IN_PLAY){
						end_effect = 1;
					}
				}

				if (event == EVENT_CARDCONTROLLED && affect_me(s_player, s_card) && (mode & GCUS_CONTROLLED))
				{
					end_effect = 1;
				}

				if( event == EVENT_STATIC_EFFECTS && s_player >= 0 && instance->targets[5].player == 1 )
				{
					if(! is_tapped(s_player, s_card) ){
						if (mode & GCUS_BURY_IF_TAPPED_OR_LEAVE_PLAY)
							kill_card(t_player, t_card, KILL_BURY);

						if (mode & GCUS_TAPPED)
						{
							instance->targets[5].player = -1;
							end_effect = 1;
						}
					}

					if( (mode & GCUS_CHECK_POWER) && get_power(t_player, t_card) > get_power(s_player, s_card) ){
						instance->targets[5].player = -1;
						end_effect = 1;
					}

					if( (mode & GCUS_ENCHANTED) && ! is_enchanted(t_player, t_card) ){
						instance->targets[5].player = -1;
						end_effect = 1;
					}
				}
				if( end_effect ){
					if( in_play(t_player, t_card) ){
						re_enable_the_other_most_recent_control_effect_attached_to_me(t_player, t_card, player, card);
						if( check_state(player, card, STATE_POWER_STRUGGLE) && check_status(player, card, STATUS_CONTROLLED) ){
							gain_control_impl(t_player, t_card);
						}
					}
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
	}

	return 0;
}

static int effect_on_all_control_effects_attached_to_me(int player, int card, int this_legacy_player, int this_legacy_card, int effect){
// effect = 0 --> check only
// effect = 1 -> enable the "control legacy" with the highest timestamp (AKA the most recent)
// effect = -1 -> disable all "control legacies"
	int result = 0;
	int legacies[100][3];
	int lc = 0;
	card_instance_t* inst;
	int p, c;
	for (p = 0; p <= 1; ++p){
		for (c = active_cards_count[p]; c > -1; c--){
			if ( (inst = in_play(p, c)) && inst->damage_target_player == player && inst->damage_target_card == card ){
				if( is_what(p, c, TYPE_EFFECT) && inst->info_slot == (intptr_t)generic_control_legacy ){
					//STATE_POWER_STRUGGLE = This "control legacy" has stolen a permanent from someone, so it needs to be processed.
					if( check_state(p, c, STATE_POWER_STRUGGLE) ){
						if( effect == 1 ){
							if( ! check_status(p, c, STATUS_CONTROLLED) ){
								if( this_legacy_player == -1 || 
									(this_legacy_player != -1 && this_legacy_card != -1 && !(p == this_legacy_player && c == this_legacy_card)))
								{
									legacies[lc][0] = inst->timestamp;
									legacies[lc][1] = p;
									legacies[lc][2] = c;
									lc++;
									result = 1;
								}
							}
						}
						//STATUS_CONTROLLED = This "control legacy" is active and the enchanted permanent will return to its previous controller if this legacy leaves play
						if( effect == -1 ){
							remove_status(p, c, STATUS_CONTROLLED);
							result = 1;
						}
					}
				}
			}
		}
	}
	if( lc ){
		int max_timestamp = 0;
		int id_of_legacy_to_activate = 0;
		int i;
		for(i=0; i<lc; i++){
			if( legacies[i][0] > max_timestamp ){
				max_timestamp = legacies[i][0];
			}
			id_of_legacy_to_activate = i;
		}
		add_status(legacies[id_of_legacy_to_activate][1], legacies[id_of_legacy_to_activate][2], STATUS_CONTROLLED);
	}
	return result;
}

int disable_all_control_effects_attached_to_me(int player, int card){
	return effect_on_all_control_effects_attached_to_me(player, card, -1, -1, -1);
}

int re_enable_the_most_recent_control_effect_attached_to_me(int player, int card){
	return effect_on_all_control_effects_attached_to_me(player, card, -1, -1, 1);
}

int re_enable_the_other_most_recent_control_effect_attached_to_me(int player, int card, int legacy_p, int legacy_c){
	return effect_on_all_control_effects_attached_to_me(player, card, legacy_p, legacy_c, 1);
}

int gain_control_permanently_impl(int player, int t_player, int t_card, int sound){
	int result = -1;
	disable_all_control_effects_attached_to_me(t_player, t_card);
	if( player == t_player ){
		result = t_card;
	}
	else{
		if( check_for_guardian_beast_protection(t_player, t_card) ){
			return -1;
		}
		result = gain_control_impl(t_player, t_card);
		if( result > -1 ){
			if( check_special_flags(player, result, SF_ECHO_TO_PAY) ){
				remove_special_flags3(player, result, SF3_ECHO_PAID);
			}
			if( sound ){
				play_sound_effect(WAV_CONTROL);
			}
		}
	}
	return result;
}

int gain_control_permanently(int player, int t_player, int t_card){
	return gain_control_permanently_impl(player, t_player, t_card, 1);
}

int gain_control_permanently_no_sound(int player, int t_player, int t_card){
	return gain_control_permanently_impl(player, t_player, t_card, 0);
}

void exchange_control_of_target_permanents(int player, int card, int player1, int card1, int player2, int card2)
{
  if (player1 != player2)
	{
	  suppress_legend_rule = 1;

	  int new_card1 = gain_control_permanently_no_sound(player1, player2, card2);
	  int new_card2 = gain_control_permanently_no_sound(player2, player1, card1);

	  suppress_legend_rule = 0;

	  play_sound_effect(WAV_CONTROL);

	  dispatch_event(player1, new_card1, EVENT_CARDCONTROLLED);
	  dispatch_event(player2, new_card2, EVENT_CARDCONTROLLED);
	}
}

static int gain_control_until_clause(int player, int card, int t_player, int t_card, int mode, int pow, int tou, int key, int s_key){
	// Mode:	see 'gcus_t' in 'defs.h'.

	int legacy_card = -1;
	int result = gain_control_permanently(player, t_player, t_card);
	if( result > -1 ){
		legacy_card = create_targetted_legacy_effect(player, card, &generic_control_legacy, player, result);
		if( legacy_card > -1 ){
			card_instance_t* legacy_instance = get_card_instance(player, legacy_card);
			if( player != t_player ){
				//STATUS_POWER_STRUGGLE = this "control legacy" has stolen a permanent from someone
			    // Still completely wrong.
				add_state(player, legacy_card, STATE_POWER_STRUGGLE);
				//STATUS_CONTROLLED = this "control legacy" is active and will return the permanent to his previous controller when leave play
				add_status(player, legacy_card, STATUS_CONTROLLED);
			}
			legacy_instance->targets[0].player = player;
			legacy_instance->targets[0].card = card;
			legacy_instance->targets[1].player = s_key;
			legacy_instance->targets[1].card = mode;
			legacy_instance->targets[2].player = pow;
			legacy_instance->targets[2].card = tou;
			legacy_instance->targets[3].player = key;
			legacy_instance->targets[3].card = get_id(player, card);
		}
		recalculate_all_cards_in_play();
	}
	return legacy_card;
}

int give_control(int effect_source_player, int effect_source_card, int tar_player, int tar_card)
{
	disable_all_control_effects_attached_to_me(tar_player, tar_card);
	int result = gain_control_impl(tar_player, tar_card);
	play_sound_effect(WAV_CONTROL);	// Since removing control effects doesn't do this itself
	int legacy = create_targetted_legacy_effect(effect_source_player, effect_source_card, &empty, 1-tar_player, result);
	return legacy;
}

int give_control_until_eot(int effect_source_player, int effect_source_card, int tar_player, int tar_card)
{
	card_instance_t* instance = get_card_instance(effect_source_player, effect_source_card);

	int iid = instance->internal_card_id == -1 ? (int)instance->original_internal_card_id : instance->internal_card_id;
	int fake = add_card_to_hand(1-effect_source_player, iid);
	card_instance_t* temp = get_card_instance(1-effect_source_player, fake);
	temp->state |= STATE_INVISIBLE;
	--hand_count[1-effect_source_player];

	int legacy = gain_control_until_eot(1-effect_source_player, fake, tar_player, tar_card);

	obliterate_card(1-effect_source_player, fake);

	return legacy;
}

void give_control_of_self(int player, int card)
{
	disable_all_control_effects_attached_to_me(player, card);
	gain_control_impl(player, card);
	play_sound_effect(WAV_CONTROL);	// Since removing control effects doesn't do this itself
}

int effect_act_of_treason_and_modify_pt_or_abilities(int player, int card, int t_player, int t_card, int pow, int tou, int key, int s_key){
	int legacy_card = -1;
	if (in_play(t_player, t_card)){
		untap_card(t_player, t_card);
		if( player != t_player ){
			gain_control_until_clause(player, card, t_player, t_card, 1, pow, tou, key, s_key | SP_KEYWORD_HASTE);
		}
		else{
			legacy_card = pump_ability_until_eot(player, card, t_player, t_card, pow, tou, key, s_key | SP_KEYWORD_HASTE);
		}
	}
	return legacy_card;
}

int effect_act_of_treason(int player, int card, int t_player, int t_card)
{
	return effect_act_of_treason_and_modify_pt_or_abilities(player, card, t_player, t_card, 0, 0, 0, 0);
}

int gain_control_until_eot(int player, int card, int t_player, int t_card){
	return gain_control_until_clause(player, card, t_player, t_card, 1, 0, 0, 0, 0);
}

int gain_control_until_eot_haste(int player, int card, int t_player, int t_card){
	return gain_control_until_clause(player, card, t_player, t_card, 1, 0, 0, 0, SP_KEYWORD_HASTE);
}

void gain_control_until_source_is_in_play_and_tapped(int player, int card, int t_player, int t_card, gcus_t mode)
{
  if (in_play(t_player, t_card))
	{
	  int source_player, source_card;
	  card_instance_t* instance = get_card_instance(player, card);
	  if (instance->internal_card_id == activation_card)
		{
		  source_player = instance->parent_controller;
		  source_card = instance->parent_card;
		}
	  else
		{
		  source_player = player;
		  source_card = card;
		}

	  if (!in_play(player, card)
		  || ((mode & GCUS_CONTROLLED) && player != source_player)
		  || ((mode & GCUS_TAPPED) && !is_tapped(player, card)))
		return;

	  int leg = gain_control_until_clause(source_player, source_card, t_player, t_card, mode, 0, 0, 0, 0);
	  if (leg != -1)
	  {
	      alternate_legacy_text(1, player, leg);
	  }
	}
}

int gain_control_until_eoyt(int player, int card, int t_player, int t_card){
	return gain_control_until_clause(player, card, t_player, t_card, GCUS_EO_YOUR_T, 0, 0, 0, 0);
}

void get_back_your_permanents(int player, int card, type_t typ)
{
	// First, destroy any effect cards controlling permanents stolen from player.
	int marked[151];
	int mc = 0;
	int c;
	int p = 1-player;
	for(c=0; c<active_cards_count[p]; c++){
		if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
			card_instance_t *inst = get_card_instance(p, c);
			if( inst->info_slot == (intptr_t)generic_control_legacy ){
				if( is_stolen(inst->damage_target_player, inst->damage_target_card) && 
					is_what(inst->damage_target_player, inst->damage_target_card, typ) )
				{
					marked[mc] = c;
					mc++;
				}
			}
		}
	}

	for(c=0; c<mc; c++){
		kill_card(p, marked[c], KILL_EXILE);
	}

	// Anything left over.
	for(c=0; c<active_cards_count[p]; c++){
		if( in_play(p, c) && is_what(p, c, typ) ){
			if( is_stolen(p, c) ){
				gain_control_permanently(player, p, c);
			}
		}
	}
}


