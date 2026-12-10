#include "manalink.h"

static int mangara_equity_damage(int player, int card, event_t event){
 card_instance_t *instance = get_card_instance(player, card);
 if( trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) ){
  if( event == EVENT_TRIGGER ){ event_result |= RESOLVE_TRIGGER_MANDATORY; }
  if( event == EVENT_RESOLVE_TRIGGER ){
   int p = instance->targets[0].player, c = instance->targets[0].card;
   if( in_play(p, c) && get_card_instance(p, c)->timestamp == instance->targets[1].card ){
    damage_creature(p, c, instance->targets[1].player, player, card);
   }
   kill_card(player, card, KILL_EXILE);
  }
 }
 return 0;
}


// ----- GENERAL FUNCTIONS ----

static int check_unattach_from_phasing(int player, int card, int mode){
	card_instance_t* instance = get_card_instance(player, card);
	if (instance->damage_target_player < 0 || instance->damage_target_card < 0){
		return 0;	// not attached
	}
	card_instance_t* attached_to = get_card_instance(instance->damage_target_player, instance->damage_target_card);
	if (attached_to->internal_card_id < 0){
		return 1;	// attachment neither in play nor phased
	}
	if ((attached_to->state & STATE_INVISIBLE) || !(attached_to->state & STATE_IN_PLAY)){
		return 1;	// attachment neither in play nor phased
	}

	int attached_to_is_phased;
	if (mode == 0){	// phasing immediately, so either attachment is phasing after what it's attached to, or attachment is phasing alone
		attached_to_is_phased = attached_to->state & STATE_OUBLIETTED;
	} else {	// mode == 2 - second pass of two-pass phasing
		if (attached_to->state & STATE_OUBLIETTED){
			if (check_special_flags(instance->damage_target_player, instance->damage_target_card, SF_PHASED_OUT|SF_PHASED_OUT_INDIRECTLY) == (SF_PHASED_OUT|SF_PHASED_OUT_INDIRECTLY)){
				attached_to_is_phased = 0;	// attached_to will be phasing in, but hasn't yet
			} else {
				attached_to_is_phased = 1;	// attached_to has already phased out
			}
		} else {
			if (check_special_flags(instance->damage_target_player, instance->damage_target_card, SF_PHASED_OUT|SF_PHASED_OUT_INDIRECTLY) == 0){
				attached_to_is_phased = 0;	// attached_to has already phased in, or isn't phasing at all
			} else {
				attached_to_is_phased = 1;	// attached_to will be phasing out, but hasn't yet
			}
		}
	}

	if (attached_to_is_phased){
		int this_is_phased = instance->state & STATE_OUBLIETTED;
		return (is_token(instance->damage_target_player, instance->damage_target_card)
				|| !this_is_phased);
	} else {
		return 0;
	}
}

static void maybe_unattach_from_phasing(int player, int card, int mode){
	if (check_unattach_from_phasing(player, card, mode)){
		card_instance_t* instance = get_card_instance(player, card);
		instance->damage_target_player = instance->damage_target_card = -1;
	}
}

void phase_in_impl(int player, int card, int sf2, int mode){
	// mode = 0: phase in now with all attachments
	// mode = 1: set both SF_PHASED_OUT and SF_PHASED_OUT_INDIRECTLY on this and all phased-out attachments
	// mode = 2: phase this in now by itself
	card_instance_t *instance = get_card_instance(player, card);
	if (instance->internal_card_id > 0
		&& (instance->state & (STATE_OUBLIETTED|STATE_INVISIBLE|STATE_IN_PLAY)) == (STATE_OUBLIETTED|STATE_IN_PLAY)
		&& check_special_flags(player, card, sf2) == sf2
		&& ! check_special_flags3(player, card, SF3_CANNOT_PHASE_IN) )
	{

		if (mode == 1){
			set_special_flags(player, card, SF_PHASED_OUT | SF_PHASED_OUT_INDIRECTLY);
		} else {
			play_sound_effect(WAV_DESTROY);	// the exile sound, despite its name
			instance->state &= ~STATE_OUBLIETTED;
			remove_special_flags(player, card, SF_PHASED_OUT | SF_PHASED_OUT_INDIRECTLY);
			if (get_id(player, card) == CARD_ID_TEFERIS_IMP){
				draw_cards(player, 1);
			}
			if (get_id(player, card) == CARD_ID_WARPING_WURM){
				add_1_1_counter(player, card, player, card);
			}
			if (get_id(player, card) == CARD_ID_SHIMMERING_EFREET){
				target_definition_t td;
				default_target_definition(player, card, &td, TYPE_CREATURE);
				td.allow_cancel = 0;

				if (can_target(&td) && pick_target(&td, "TARGET_CREATURE_PHASEOUT")){
					phase_out(instance->targets[0].player, instance->targets[0].card);
				}
			}
		}

		// attached auras, equipment, fortifications
		if (mode != 2){
			int p, c;
			for (p = 0; p < 2; ++p){
				for (c = 0; c < active_cards_count[p]; ++c){
					instance = get_card_instance(p, c);
					if (instance->internal_card_id > 0
						&& (instance->state & (STATE_OUBLIETTED|STATE_INVISIBLE|STATE_IN_PLAY)) == (STATE_OUBLIETTED|STATE_IN_PLAY)
						&& check_special_flags(p, c, SF_PHASED_OUT_INDIRECTLY)
						&& instance->damage_target_player == player && instance->damage_target_card == card){
						phase_in_impl(p, c, SF_PHASED_OUT_INDIRECTLY, mode);
					}
				}
			}
		}

		if (mode != 1){
			maybe_unattach_from_phasing(player, card, mode);
		}
	}
}

void phase_in(int player, int card){
	phase_in_impl(player, card, SF_PHASED_OUT, 0);
}

int phase_out_impl(int player, int card, int sf2, int mode){
	// mode = 0: phase out now with all attachments
	// mode = 1: set sf2 on this and SF_PHASED_OUT_INDIRECTLY on all phased-in attachments
	// mode = 2: phase this out now by itself, removing SF_PHASED_OUT_INDIRECTLY if both it and SF_PHASED_OUT are set
	if (in_play(player, card) && !check_special_flags(player, card, SF_CANNOT_PHASE_OUT)){
		card_instance_t* instance = get_card_instance(player, card);

		if (mode != 1){
			play_sound_effect(WAV_DESTROY);	// the exile sound, despite its name
			instance->state |= STATE_OUBLIETTED;
			if (get_id(player, card) == CARD_ID_TEFERIS_IMP){
				discard(player, 0, player);
			}
			if (get_id(player, card) == CARD_ID_ERTAIS_FAMILIAR){
				mill(player, 3);
			}
		}

		if ((sf2 & SF_PHASED_OUT) && (sf2 & SF_PHASED_OUT_INDIRECTLY)){
			sf2 &= ~SF_PHASED_OUT;
		}

		set_special_flags(player, card, sf2);

		if (mode != 2){
			// attached auras, equipment, fortifications
			int p, c;
			for (p = 0; p < 2; ++p){
				for (c = 0; c < active_cards_count[p]; ++c){
					if (in_play(p, c)){
						card_instance_t* attachment = get_card_instance(p, c);
						if (attachment->damage_target_player == player && attachment->damage_target_card == card){
							if (!(cards_data[attachment->internal_card_id].type & TYPE_EFFECT)){
								phase_out_impl(p, c, SF_PHASED_OUT_INDIRECTLY, mode);
							}
						}
					}
				}
			}
		}

		return 1;
	} else {
		return 0;
	}
}

int phase_out(int player, int card){
	return phase_out_impl(player, card, SF_PHASED_OUT, 0);
}

// There's some mild risk in checking results of new events; picking an unlikely number mitigates it some.
#define RESULT_PHASED_OUT	0x3a962ca
int phasing(int player, int card, event_t event){

	if (event == EVENT_PHASING){
		return phase_out_impl(player, card, SF_PHASED_OUT, 1) ? RESULT_PHASED_OUT : 0;
	}

	return 0;
}

void untap_phasing(int player, int shimmering_lands, int curse_flag){
	/* This needs to be done in two passes to deal with the pathological case of a directly-phased-out equipment attached to a creature with phasing always
	 * phases in.  Otherwise it could phase in itself, and then immediately phase back out with the creature. */

	// First pass - just mark cards to phase in or out, so they really do happen simultaneously, and only once
	int c, any_phasing = 0;
	for (c = 0; c < active_cards_count[player]; ++c){
		card_instance_t* instance = get_card_instance(player, c);
		if (instance->internal_card_id >= 0){
			int state = instance->state & (STATE_OUBLIETTED | STATE_INVISIBLE | STATE_IN_PLAY);
			if (state == (STATE_OUBLIETTED | STATE_IN_PLAY)){
				phase_in_impl(player, c, SF_PHASED_OUT, 1);
				any_phasing = 1;
				continue;
			}

			if (shimmering_lands && is_what(player, c, TYPE_LAND)){
				static int shimmer_subtypes[] = {
					SUBTYPE_FOREST,
					SUBTYPE_ISLAND,
					SUBTYPE_MOUNTAIN,
					SUBTYPE_PLAINS,
					SUBTYPE_SWAMP,
					SUBTYPE_DESERT,
					SUBTYPE_GATE,
					SUBTYPE_LAIR,
					SUBTYPE_LOCUS,
					SUBTYPE_MINE,
					SUBTYPE_POWER_PLANT,
					SUBTYPE_TOWER,
					SUBTYPE_URZAS,
					-1,
				};
				int i;
				for (i = 0; shimmer_subtypes[i] >= 0; ++i){
					if ((shimmering_lands & (1<<i)) && has_subtype(player, c, shimmer_subtypes[i])){
						phase_out_impl(player, c, SF_PHASED_OUT, 1);
						any_phasing = 1;
						continue;
					}
				}
			}

			if (curse_flag && state == STATE_IN_PLAY && is_what(player, c, TYPE_PERMANENT)){
				int k;
				for (k = 0; k < active_cards_count[1-player]; ++k){
					if (in_play(1-player, k)){
						card_instance_t* attachment = get_card_instance(1-player, k);
						if (attachment->damage_target_player == player && attachment->damage_target_card == c){
							if ((cards_data[attachment->internal_card_id].id == CARD_ID_TEFERIS_CURSE ||
							      cards_data[attachment->internal_card_id].id == CARD_ID_CLOAK_OF_INVISIBILITY)){
								if(call_card_function(1-player, k, EVENT_PHASING) == RESULT_PHASED_OUT)
									any_phasing = 1;
								continue;
							}
						}
					}
				}
			}

			if (state == STATE_IN_PLAY	// the same as normal in_play(), when combined with the checks for internal_card_id, STATE_OUBLIETTED, STATE_INVISIBLE
				&& call_card_function(player, c, EVENT_PHASING) == RESULT_PHASED_OUT){
				any_phasing = 1;
			}
		}
	}

	if (any_phasing){
		// Second pass - phase all marked cards
		for (c = 0; c < active_cards_count[player]; ++c){
			card_instance_t* instance = get_card_instance(player, c);
			if (instance->internal_card_id >= 0){
				int state = instance->state & (STATE_OUBLIETTED | STATE_INVISIBLE | STATE_IN_PLAY);

				// Phase in only if phased out and marked both (from before)
				if (state == (STATE_OUBLIETTED | STATE_IN_PLAY)){
					phase_in_impl(player, c, SF_PHASED_OUT|SF_PHASED_OUT_INDIRECTLY, 0);
					continue;
				}

				// Phase out only if phased in and marked either or both (from before)
				if (state == STATE_IN_PLAY){
					int flags = check_special_flags(player, c, SF_PHASED_OUT|SF_PHASED_OUT_INDIRECTLY);
					if (flags){
						phase_out_impl(player, c, flags, 0);
					}
				}
			}
		}
	}
}

static int old_fetch(int player, int card, event_t event, subtype_t sub1, subtype_t sub2){
	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return fetchland(player, card, event, sub1, sub2, 0);
}

static int generic_mirage_knight(int player, int card, event_t event, int manacolor){

	flanking(player, card, event);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card)  && has_mana(player, manacolor, 2) ){
		return 1;
	}
	else if( event == EVENT_ACTIVATE){
			charge_mana(player, manacolor, 2);
	}

	else if( event == EVENT_RESOLVE_ACTIVATION ){
			pump_ability_until_eot(player, card, player, instance->parent_card, 0, 0, KEYWORD_FIRST_STRIKE, 0);
	}

	return 0;
}

int mirage_guildmage(int player, int card, event_t event, int color1, int color2){
	/*Armorer Guildmage	|R
	|B, |T: Target creature gets +1/+0 until end of turn.
	|G, |T: Target creature gets +0/+1 until end of turn.
	Civic Guildmage	|W
	|G, |T: Target creature gets +0/+1 until end of turn.
	|U, |T: Put target creature you control on top of its owner's library.
	Granger Guildmage	|G	0x2003149
	|R, |T: ~ deals 1 damage to any target and 1 damage to you.
	|W, |T: Target creature gains first strike until end of turn.
	Shadow Guildmage	|B	0x200314e
	|U, |T: Put target creature you control on top of its owner's library.
	|R, |T: ~ deals 1 damage to any target and 1 damage to you.
	Shaper Guildmage	|U
	|W, |T: Target creature gains first strike until end of turn.
	|B, |T: Target creature gets +1/+0 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;
	td1.allowed_controller = player;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td3.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	enum{
		CHOICE_PUMP_P = 1,
		CHOICE_TOP_DECK,
		CHOICE_PUMP_T,
		CHOICE_DAMAGE,
		CHOICE_FIRST_STRIKE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( color1 == COLOR_BLACK || color2 == COLOR_BLACK ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, NULL) ){
				return 1;
			}
		}
		if( color1 == COLOR_BLUE || color2 == COLOR_BLUE ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, NULL) ){
				return 1;
			}
		}
		if( color1 == COLOR_GREEN || color2 == COLOR_GREEN ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_G(1), 0, &td, NULL) ){
				return 1;
			}
		}
		if( color1 == COLOR_RED || color2 == COLOR_RED ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(1), 0, &td3, NULL) ){
				return 1;
			}
		}
		if( color1 == COLOR_WHITE || color2 == COLOR_WHITE ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(1), 0, &td, NULL) ){
				return 1;
			}
		}
	}

	if(event == EVENT_ACTIVATE ){
		int abilities[5] ={ (( color1 == COLOR_BLACK || color2 == COLOR_BLACK ) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, NULL)) ? 1 : 0,
							(( color1 == COLOR_BLUE || color2 == COLOR_BLUE ) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, NULL)) ? 1 : 0,
							(( color1 == COLOR_GREEN || color2 == COLOR_GREEN ) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_G(1), 0, &td, NULL)) ? 1 : 0,
							(( color1 == COLOR_RED || color2 == COLOR_RED ) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(1), 0, &td3, NULL)) ? 1 : 0,
							(( color1 == COLOR_WHITE || color2 == COLOR_WHITE ) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(1), 0, &td, NULL)) ? 1 : 0,
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL,
							"Pump power", abilities[0], current_phase == PHASE_AFTER_BLOCKING ? 8 : 1,
							"Put on top of deck", abilities[1], 5,
							"Pump toughness", abilities[2], 5,
							"Damage target & yourself", abilities[3], 10,
							"Give First Strike", abilities[4], current_phase == PHASE_AFTER_BLOCKING ? 8 : 1);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		instance->number_of_targets = instance->info_slot = 0;
		if( charge_mana_for_activated_ability(player, card, 0,
															(choice == CHOICE_PUMP_P ? 1 : 0),
															(choice == CHOICE_TOP_DECK ? 1 : 0),
															(choice == CHOICE_PUMP_T ? 1 : 0),
															(choice == CHOICE_DAMAGE ? 1 : 0),
															(choice == CHOICE_FIRST_STRIKE ? 1 : 0))
		  ){
			if( choice == CHOICE_PUMP_P ){
				if( pick_target(&td, "TARGET_CREATURE") ){
					add_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_TOP_DECK ){
				if( new_pick_target(&td1, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
					add_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_PUMP_T ){
				if( pick_target(&td, "TARGET_CREATURE") ){
					add_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_DAMAGE ){
				if( pick_target(&td3, "TARGET_ANY") ){
					add_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_FIRST_STRIKE ){
				if( pick_target(&td, "TARGET_CREATURE") ){
					add_state(player, card, STATE_TAPPED);
				}
			}
			tapped_for_mana_color = -1;
			instance->info_slot = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_PUMP_P && valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 0);
		}
		if( instance->info_slot == CHOICE_TOP_DECK && valid_target(&td1) ){
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		if( instance->info_slot == CHOICE_PUMP_T && valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 1);
		}
		if( instance->info_slot == CHOICE_DAMAGE && valid_target(&td3) ){
			damage_target0(player, card, 1);
			damage_player(instance->parent_controller, 1, instance->parent_controller, instance->parent_card);
		}
		if( instance->info_slot == CHOICE_FIRST_STRIKE && valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
									0, 0, KEYWORD_FIRST_STRIKE, 0);
		}
	}

	return 0;
}

// ---- CARDS ----
int card_abyssal_hunter(int player, int card, event_t event){
	/* CARD_ID_ABYSSAL_HUNTER	2386
	Abyssal Hunter	|3|B
	Creature - Human Assassin 1/1
	|B, |T: Tap target creature. ~ deals damage equal to ~'s power to that creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			damage_target0(player, card, get_power(player, instance->parent_card));
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, "TARGET_CREATURE");
}

static int acidic_dagger_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_CHANGE_TYPE && affect_me(p, c) )
			get_card_instance(p, c)->destroys_if_blocked |= DIFB_DESTROYS_ALL;

		card_instance_t *damage= get_card_instance(affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_card != -1 && damage->damage_source_player == p && damage->damage_source_card == c &&
				damage->info_slot > 0 &&! has_subtype(damage->damage_target_player, damage->damage_target_card, SUBTYPE_WALL) )
			{
				if( instance->targets[1].player < 2 ){
					instance->targets[1].player = 2;
				}
				int pos = instance->targets[1].player;
				if( pos < 10 ){
					instance->targets[pos].player = damage->damage_target_player;
					instance->targets[pos].card = damage->damage_target_card;
					instance->targets[2].player++;
				}
			}
		}
		if( instance->targets[1].player > 2 && trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) &&
			reason_for_trigger_controller == player )
		{
			if(event == EVENT_TRIGGER ){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					int i;
					for(i=2;i<instance->targets[1].player;i++){
						if( in_play(instance->targets[i].player, instance->targets[i].card) &&
							! has_subtype(instance->targets[i].player, instance->targets[i].card, SUBTYPE_WALL) )
						{
							kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
						}
					}
					instance->targets[1].player = 2;
			}
		}

		other_leaves_play(player, card, p, c, event, 1, 0);
		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
		}
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

static void ai_helper_for_acidic_dagger(int player, int card, int target_pos){
	card_instance_t *instance = get_card_instance(player, card);
	int csvid = get_id(instance->targets[target_pos].player,  instance->targets[target_pos].card);
	switch( csvid ){
			// Creatures that allow you to draw a card when they damage a player
			case CARD_ID_THIEVING_MAGPIE:
			case CARD_ID_SHADOWMAGE_INFILTRATOR:
			case CARD_ID_HYSTRODON:
			case CARD_ID_JESKAI_ELDER:
			case CARD_ID_NINJA_OF_THE_DEEP_HOURS:
			case CARD_ID_OHRAN_VIPER:
			case CARD_ID_GLINT_EYE_NEPHILIM:
			case CARD_ID_JHESSIAN_THIEF:
			case CARD_ID_MARCHESAS_INFILTRATOR:
			case CARD_ID_SCROLL_THIEF:
			case CARD_ID_SILVERPELT_WEREWOLF:
			case CARD_ID_STEALER_OF_SECRETS:
			case CARD_ID_THASSAS_EMISSARY:
				ai_modifier += 48;
			default:
				break;
	}

	if( check_for_ability(instance->targets[target_pos].player, instance->targets[target_pos].card, KEYWORD_INFECT) ){
		ai_modifier += 48;
	}
}

int card_acidic_dagger(int player, int card, event_t event){
	/*
	Acidic Dagger |4
	Artifact
	{4}, {T}: Whenever target creature deals combat damage to a non-Wall creature this turn, destroy that non-Wall creature.
			When the targeted creature leaves the battlefield this turn, sacrifice ~.
			Activate this ability only before blockers are declared.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( current_phase > PHASE_BEFORE_BLOCKING ){
			return 0;
		}
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(4), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			ai_helper_for_acidic_dagger(player, card, 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &acidic_dagger_effect,
														instance->targets[0].player,  instance->targets[0].card);
			card_instance_t *leg = get_card_instance(instance->parent_controller, legacy);
			leg->targets[0].player = instance->parent_controller;
			leg->targets[0].card = instance->parent_card;
			leg->number_of_targets = 1;
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(4), 0, &td, "TARGET_CREATURE");
}

int card_afiya_grove(int player, int card, event_t event){
	/*
	Afiya Grove |1|G
	Enchantment, 1G (2)
	~ enters the battlefield with three +1/+1 counters on it.
	At the beginning of your upkeep, move a +1/+1 counter from ~ onto target creature.
	When ~ has no +1/+1 counters on it, sacrifice it.
	*/

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 3);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( count_1_1_counters(player, card) ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;
			td.allow_cancel = 0;

			card_instance_t *instance = get_card_instance(player, card);

			if( pick_target(&td, "TARGET_CREATURE") ){
				move_counters(player, card, instance->targets[0].player,  instance->targets[0].card, player, card, COUNTER_P1_P1, 1);
			}
			instance->number_of_targets = 0;
		}
	}

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && count_1_1_counters(player, card) < 1 ){
		kill_card(player, card, KILL_SACRIFICE);
	}

	return global_enchantment(player, card, event);
}

int card_aleatory(int player, int card, event_t event){
	/* CARD_ID_ALEATORY	2392
	Aleatory	|1|R
	Instant
	Cast ~ only during combat after blockers are declared.
	Flip a coin. If you win the flip, target creature gets +1/+1 until end of turn.
	Draw a card at the beginning of the next turn's upkeep. */

  // Cast ~ only during combat after blockers are declared.
  if (event == EVENT_CAN_CAST)
	return current_phase >= PHASE_AFTER_BLOCKING && current_phase < PHASE_MAIN2;

  // Flip a coin. If you win the flip, target creature gets +1/+1 until end of turn.
  // Draw a card at the beginning of the next turn's upkeep.
  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.preferred_controller = player;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  if (flip_a_coin(player, card))
			{
			  card_instance_t* instance = get_card_instance(player, card);
			  alternate_legacy_text(2, player, pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 1,1));
			}
		  alternate_legacy_text(1, player, cantrip(player, card, 1));
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_amber_prison(int player, int card, event_t event)
{
  /* Amber Prison	|4
   * Artifact
   * You may choose not to untap ~ during your untap step.
   * |4, |T: Tap target artifact, creature, or land. That permanent doesn't untap during its controller's untap step for as long
   * 		as ~ remains tapped. */

  choose_to_untap(player, card, event);

  if (!IS_GAA_EVENT(event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_LAND);

  if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int pp = instance->parent_controller, pc = instance->parent_card;

	  tap_card(instance->targets[0].player, instance->targets[0].card);
	  does_not_untap_until_im_tapped(pp, pc, instance->targets[0].player, instance->targets[0].card);

	  card_instance_t* parent = get_card_instance(pp, pc);
	  parent->targets[1].player = instance->targets[0].player;
	  parent->targets[1].card = instance->targets[0].card;
	}

  return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(4), 0, &td, "ICY_MANIPULATOR");	//"Select target artifact, creature, or land."
}

int card_amulet_of_unmaking(int player, int card, event_t event){
	/* CARD_ID_AMULET_OF_UNMAKING	2394
	Amulet of Unmaking	|5
	Artifact
	|5, |T, Exile ~: Exile target artifact, creature, or land. Activate this ability only any time you could cast a sorcery. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED | GAA_CAN_TARGET | GAA_RFG_ME |
									GAA_LITERAL_PROMPT, MANACOST_X(5), 0, &td, "Select target artifact, creature or land.");
}

int card_afterlife(int player, int card, event_t event){
	/* Afterlife	|2|W
	 * Instant
	 * Destroy target creature. It can't be regenerated. Its controller puts a 1/1 |Swhite Spirit creature token with flying onto the battlefield. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SPIRIT, &token);
			token.t_player = instance->targets[0].player;
			token.key_plus = KEYWORD_FLYING;
			token.color_forced = COLOR_TEST_WHITE;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
   }

   return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_armorer_guildmage(int player, int card, event_t event){
	/* CARD_ID_ARMORER_GUILDMAGE	2397
	Armorer Guildmage	|R
	Creature - Human Wizard 1/1
	|B, |T: Target creature gets +1/+0 until end of turn.
	|G, |T: Target creature gets +0/+1 until end of turn. */

	return mirage_guildmage(player, card, event, COLOR_BLACK, COLOR_GREEN);
}

int card_ashen_powder(int player, int card, event_t event){
	/* CARD_ID_ASHEN_POWDER	2398
	Ashen Powder	|2|B|B
	Sorcery
	Put target creature card from an opponent's graveyard onto the battlefield under your control. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	char msg[100] = "Select a creature card.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, msg);

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, 1-player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, 1-player, selected, REANIMATE_DEFAULT);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_OPP_GRAVE, NULL, NULL, 1, &this_test);
}

int card_asmira_holy_avenger(int player, int card, event_t event){
	// original code : 0x453CE0

	/* Asmira, Holy Avenger	|2|G|W
	 * Legendary Creature - Human Cleric 2/3
	 * Flying
	 * At the beginning of each end step, put a +1/+1 counter on ~ for each creature put into your graveyard from the battlefield this turn. */

	check_legend_rule(player, card, event);

	if( eot_trigger(player, card, event) ){
		add_1_1_counters(player, card, player, card, get_dead_count(player, TYPE_CREATURE));
	}

	return 0;
}

int card_auspicious_ancestor(int player, int card, event_t event){
	/* CARD_ID_AUSPICIOUS_ANCESTOR	2399
	Auspicious Ancestor	|3|W
	Creature - Human Cleric 2/3
	When ~ dies, you gain 3 life.
	Whenever a player casts a |Swhite spell, you may pay |1. If you do, you gain 1 life. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		if( has_mana(player, COLOR_ANY, 1) && charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_ANY, 1) ){
			gain_life(player, 1);
		}
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		gain_life(player, 3);
	}

	return 0;
}

int card_bad_river(int player, int card, event_t event){
	/* Bad River	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T, Sacrifice ~: Search your library for |Han Island or |H2Swamp card and put it onto the battlefield. Then shuffle your library. */
	return old_fetch(player, card, event, SUBTYPE_ISLAND, SUBTYPE_SWAMP);
}

static int barbed_foliage_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_ABILITIES && affect_me(p, c) ){
			remove_special_ability(p, c, SP_KEYWORD_FLANKING);
		}
	}

	if( current_phase == PHASE_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_barbed_foliage(int player, int card, event_t event)
{
	/* CARD_ID_BARBED_FOLIAGE	2402
	Barbed Foliage	|2|G|G
	Enchantment
	Whenever a creature attacks you, it loses flanking until end of turn.
	Whenever a creature without flying attacks you, ~ deals 1 damage to it. */

	if( event == EVENT_DECLARE_ATTACKERS ){
		store_attackers(player, card, event, DAT_ATTACKS_PLAYER | DAT_TRACK, 1-player, -1, NULL);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		for (--amt; amt >= 0; --amt){
			if (in_play(current_turn, attackers[amt]) )
			{
				if (check_for_special_ability(current_turn, attackers[amt], SP_KEYWORD_FLANKING))
				{
					create_targetted_legacy_effect(player, card, &barbed_foliage_effect, current_turn, attackers[amt]);
				}

				if (!check_for_ability(current_turn, attackers[amt], KEYWORD_FLYING) )
				{
					damage_creature(current_turn, attackers[amt], 1, player, card);
				}
			}
		}
	}

  return global_enchantment(player, card, event);
}

// wall token --> vanilla

static int basalt_golem_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( end_of_combat_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
			if( can_cause_sacrifice(player, p) ){
				int enc_p = p;
				int enc_c = c;
				instance->damage_target_player = instance->damage_target_card = -1;
				kill_card(enc_p, enc_c, KILL_SACRIFICE);
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_WALL, &token);
				token.t_player = enc_p;
				token.pow = 0;
				token.tou = 2;
				token.action = TOKEN_ACTION_CONVERT_INTO_ARTIFACT;
				generate_token(&token);
			}
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

static void stoning_at_end_of_combat(intptr_t player, intptr_t card, int t_player, int t_card)
{
	create_targetted_legacy_effect(player, card, &basalt_golem_legacy, t_player, t_card);
}

int card_basalt_golem(int player, int card, event_t event){
	/* CARD_ID_BASALT_GOLEM	2405
	Basalt Golem	|5
	Artifact Creature - Golem 2/4
	~ can't be blocked by artifact creatures.
	Whenever ~ becomes blocked by a creature, that creature's controller sacrifices it at end of combat.
	 If the player does, he or she creates a 0/2 colorless Wall artifact creature token with defender. */

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) )
		get_card_instance(player, card)->destroys_if_blocked |= DIFB_DESTROYS_ALL;

	if( event == EVENT_BLOCK_LEGALITY && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		if( player == attacking_card_controller && card == attacking_card ){
			if( is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
				event_result = 1;
			}
		}
	}

	if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG))
	{
		if( player == current_turn && is_attacking(player, card) )
			for_each_creature_blocking_me(player, card, stoning_at_end_of_combat, player, card);
	}

	return 0;
}

int card_bazaar_of_wonders(int player, int card, event_t event){
	/*
	Bazaar of Wonders |3|U|U
	World Enchantment
	When ~ enters the battlefield, exile all cards from all graveyards.
	Whenever a player casts a spell, counter it if a card with the same name is in a graveyard or a nontoken permanent with the same name
		is on the battlefield.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		APNAP(p, { rfg_whole_graveyard(p); };);
	}

	sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		int id = get_id(trigger_cause_controller, trigger_cause);
		int found = 0;
		int i;
		for(i=0; i<2 && ! found; i++){
			int count = count_graveyard(i)-1;
			while( count > -1 && ! found){
					if( cards_data[get_grave(i)[count]].id == id ){
						found = 1;
						break;
					}
					count--;
			}
		}
		if( ! found ){
			for(i=0; i<2 && ! found; i++){
				int count = active_cards_count[i]-1;
				while( count > -1 && ! found){
						if( in_play(i, count) && is_what(i, count, TYPE_PERMANENT) && ! is_token(i, count) ){
							if( get_card_name(i, count) == id ){
								found = 1;
								break;
							}
						}
						count--;
				}
			}
		}
		if( found == 1 ){
			real_counter_a_spell(player, card, trigger_cause_controller, trigger_cause);
		}
	}

	return enchant_world(player, card, event);
}

int card_benevolent_unicorn(int player, int card, event_t event){
	/* Benevolent Unicorn	|1|W	0x2003013
	 * Creature - Unicorn 1/2
	 * If a spell would deal damage to a permanent or player, it deals that much damage minus 1 to that permanent or player instead. */
	// Used externally
	card_instance_t* damage = damage_being_dealt(event);
	if( damage && (damage->targets[3].player & TYPE_SPELL) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && damage->info_slot > 0 ){
		damage->info_slot -= 1;
	}
	return 0;
}

int card_benthic_djinn(int player, int card, event_t event){
	/* CARD_ID_BENTHIC_DJINN	2409
	Benthic Djinn	|2|U|B
	Creature - Djinn 5/3
	|H2Islandwalk (This creature can't be blocked as long as defending player controls |Han Island.)
	At the beginning of your upkeep, you lose 2 life. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		lose_life(player, 2);
	}

	return 0;
}

int bone_harvest_impl(int player, int card, event_t event, int draw_else_slowtrip){

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select any target creature cards.");

	card_instance_t* instance = get_card_instance(player, card);

	if (event == EVENT_CAN_CAST){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test);
	}

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		int max_targ = MIN(count_graveyard_by_type(player, TYPE_CREATURE), 18);
		instance->info_slot = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &test, max_targ, &instance->targets[0]);
	}

	if (event == EVENT_RESOLVE_SPELL){
		int i, num_validated = 0, selected, num_targets = 0;
		for (i = 0; i < instance->info_slot; ++i){
			++num_targets;
			if( (selected = validate_target_from_grave(player, card, player, i)) != -1){
				int card_added = add_card_to_hand(player, get_grave(player)[selected]);
				remove_card_from_grave(player, selected);
				put_on_top_of_deck(player, card_added);
				++num_validated;
			}
		}

		if (num_validated > 1){
			rearrange_top_x(player, player, num_validated);
		}
		if (num_validated == 0 && num_targets > 0){
			spell_fizzled = 1;
		}
		else{
			 if( draw_else_slowtrip ){
				 draw_a_card(player);
			 }
			 else{
				  cantrip(player, card, 1);
			 }
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_bone_harvest(int player, int card, event_t event)
{
  /* Bone Harvest	|2|B
   * Instant
   * Put any number of target creature cards from your graveyard on top of your library.
   * Draw a card at the beginning of the next turn's upkeep. */
  return bone_harvest_impl(player, card, event, 0);
}

int card_bone_mask(int player, int card, event_t event){
	/*
	Bone Mask |4
	Artifact
	{2}, {T}: The next time a source of your choice would deal damage to you this turn, prevent that damage.
			Exile cards from the top of your library equal to the damage prevented this way.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;
	td.special = TARGET_SPECIAL_DAMAGE_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *target = get_card_instance(instance->targets[0].player, instance->targets[0].card);
			int amount = target->info_slot;
			prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
			while( amount && deck_ptr[player][0] != -1 ){
					rfg_top_card_of_deck(player);
					amount--;
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_X(2), 0,
									&td, "TARGET_DAMAGE");
}

int card_burning_palm_efreet(int player, int card, event_t event){
	/* CARD_ID_BURNING_PALM_EFREET	2420
	Burning Palm Efreet	|2|R|R
	Creature - Efreet 2/2
	|1|R|R: ~ deals 2 damage to target creature with flying and that creature loses flying until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 2);
			negate_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card, KEYWORD_FLYING);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XR(1, 2), 0,
									&td, "Select target creature with flying.");
}

int card_burning_shield_askari(int player, int card, event_t event){
	/* CARD_ID_BURNING_SHIELD_ASKARI	2421
	Burning Shield Askari	|2|R
	Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|R|R: ~ gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_R(2), 0, NULL, NULL) )
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;

	return generic_mirage_knight(player, card, event, COLOR_RED);
}

int card_cadaverous_bloom(int player, int card, event_t event){
	/* CARD_ID_CADAVEROUS_BLOOM	1586
	Cadaverous Bloom	|3|B|G
	Enchantment
	Exile a card from your hand: Add |B|B or |G|G to your mana pool. */

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 0){
		return can_produce_mana(player, card);
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
		if( selected > -1 ){
			put_on_top_of_deck(player, selected);
			rfg_top_card_of_deck(player);

			produce_mana_all_one_color(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, 2);
			tapped_for_mana_color = -2;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && hand_count[player] > 0 && can_produce_mana(player, card) ){
		/* The usual problems with lots of calls to declare_mana_available_hex, detailed in card_axebane_guardian() in return_to_ravnica.c, apply here.  This is
		 * a slightly different case, since the mana is produced in packets of 2.  The approximation I'm going with here declares mana individually for the
		 * first three cards (up to 6 mana), then all in one packet for any remaining, so you don't run out of declaration slots after a 30-card Prosperity. */
		switch (hand_count[player]){
			default:declare_mana_available_hex(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, 2 * (hand_count[player] - 3));	// intentionally fall through
			case 3: declare_mana_available_hex(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, 2);	// intentionally fall through
			case 2: declare_mana_available_hex(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, 2);	// intentionally fall through
			case 1: declare_mana_available_hex(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, 2);	break;
		}
	}
	return global_enchantment(player, card, event);
}

int card_cadaverous_knight(int player, int card, event_t event){
	/* CARD_ID_CADAVEROUS_KNIGHT	2422
	Cadaverous Knight	|2|B
	Creature - Zombie Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|1|B|B: Regenerate ~. */

	flanking(player, card, event);

	return regeneration(player, card, event, MANACOST_XB(1, 2));
}

static void canopy_dragon_ai_helper(int player, int card){
	int def_power = 0;
	int def_toughness = 0;
	CYCLE_ALL_CARDS(p, c, 	{
								if( p == player && in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
									if( ! check_for_ability(p, c, KEYWORD_FLYING) ||
										(check_for_ability(p, c, KEYWORD_FLYING) && check_for_special_ability(p, c, SP_KEYWORD_CANNOT_BLOCK)))
									{
										def_power += get_power(p, c);
										def_toughness += get_toughness(p, c);
									}
								}
							}
	);
	if( def_power < get_toughness(player, card) && def_toughness < get_power(player, card) ){
		ai_modifier += 48;
	}
}

int card_canopy_dragon(int player, int card, event_t event){
	/*
	Canopy Dragon |4|G|G
	Creature - Dragon 4/4
	Trample
	{1}{G}: ~ gains flying and loses trample until end of turn.
	*/
	if( event == EVENT_ABILITIES && affect_me(player, card) && get_card_instance( player, card )->info_slot == 66 ){
		if( event_result & KEYWORD_TRAMPLE ){
			event_result &= ~KEYWORD_TRAMPLE;
		}
		event_result |= KEYWORD_FLYING;
	}

	if( event == EVENT_ACTIVATE ){
		if( current_phase < PHASE_DECLARE_BLOCKERS && get_card_instance( player, card )->info_slot != 66 ){
			canopy_dragon_ai_helper(player, card);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance( player, card );
		card_instance_t *parent = get_card_instance( instance->parent_controller, instance->parent_card );
		parent->info_slot = 66;
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance( player, card )->info_slot = 0;
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XG(1, 1), 0, NULL, NULL);
}

/*
static int check_for_carrion_target_for_ai(int player, int card){
	if( land_can_be_played & LCBP_REGENERATION ){
		int p = player;
		int c;
		for(c=0; c<active_cards_count[c]; c++){
			if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && ! check_special_flags2(p, c, SF2_CANNOT_BE_SACRIFICED) ){
				int kill_code = get_card_instance(p, c)->kill_code;
				if( kill_code >= KILL_DESTROY && kill_code < KILL_EXILE ){
					return 99;
				}
			}
		}
	}
	return 0;
}
*/

int helper_for_carrion_like_effects(int p, int c, int mode, int modifier_for_instant_sorceries){
	int result = 0;
	if( mode == 0 )
		result = get_power(p, c);
	if( mode == 1 )
		result = get_toughness(p, c);
	if( mode == 2 )
		result = get_cmc(p, c);
	if( result <= (modifier_for_instant_sorceries+1) ) // We'll lose "1+modifier_for_instant_sorceries" cards, so we should at least get one token more
		return -128;
	int c2;
	int upkeep_eaters = 0;
	int crit_boosters = 0;
	for(c2=0; c2<active_cards_count[p]; c2++){
		if( in_play(p, c2) && ! is_humiliated(p, c2, AL_STATIC) ){
			int csvid = get_id(p, c2);
			switch( csvid ){
					case CARD_ID_LORD_OF_THE_PIT:
					case CARD_ID_ABHORRENT_OVERLORD:
					case CARD_ID_DEVOURING_STROSSUS:
					case CARD_ID_DOOMGAPE:
					case CARD_ID_ELDRAZI_MONUMENT:
					case CARD_ID_LIEGE_OF_THE_PIT:
					case CARD_ID_SMOTHERING_ABOMINATION:
					case CARD_ID_XATHRID_DEMON:
						upkeep_eaters++;
						break;
					case CARD_ID_ASCENDANT_EVINCAR:
					case CARD_ID_BAD_MOON:
					case CARD_ID_ASHENMOOR_LIEGE:
					case CARD_ID_CREAKWOOD_LIEGE:
					case CARD_ID_DEATHBRINGER_LIEGE:
					case CARD_ID_GLEN_ELENDRA_LIEGE:
					case CARD_ID_PARAGON_OF_OPEN_GRAVES:
					case CARD_ID_BEASTMASTER_ASCENSION:
					case CARD_ID_COLLECTIVE_BLESSING:
					case CARD_ID_DEATH_PIT_OFFERING:
					case CARD_ID_DICTATE_OF_HELIOD:
					case CARD_ID_GAEAS_ANTHEM:
					case CARD_ID_GLORIOUS_ANTHEM:
					case CARD_ID_GLORY_OF_WARFARE:
					case CARD_ID_GRUUL_WAR_CHANT:
					case CARD_ID_HOMURAS_ESSENCE:
					case CARD_ID_MARSHALS_ANTHEM:
					case CARD_ID_MIRARIS_WAKE:
					case CARD_ID_ORCISH_ORIFLAMME:
					case CARD_ID_SPEAR_OF_HELIOD:
						crit_boosters++;
						break;
			}
		}
	}
	
	result = result * 4;
	result += (upkeep_eaters * 8); 
	result += (crit_boosters * 10); 
	return result;
}

int card_carrion(int player, int card, event_t event){
	/* Carrion	|1|B|B
	 * Instant
	 * As an additional cost to cast ~, sacrifice a creature.
	 * Put X 0/1 |Sblack Insect creature tokens onto the battlefield, where X is the sacrificed creature's power. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( basic_spell(player, card, event) && new_can_sacrifice_as_cost(player, card, &test) ){
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (sac){
			ai_modifier += helper_for_carrion_like_effects(BYTE2(sac), BYTE3(sac), 0, 1);
			instance->info_slot = get_power(BYTE2(sac), BYTE3(sac));
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else{
				spell_fizzled = 1;
				return 0;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_INSECT, &token);
		token.qty = instance->info_slot;
		token.pow = 0;
		token.color_forced = COLOR_TEST_BLACK;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

static void weaken_nondragon_nonartifact(intptr_t player, intptr_t card, int t_player, int t_card)
{
	if( ! has_subtype(t_player, t_card, SUBTYPE_DRAGON) && ! is_what(t_player, t_card, TYPE_ARTIFACT) ){
		int minus = round_down_value(get_power(t_player, t_card));
		pump_until_eot(player, card, t_player, t_card, -minus, 0);
	}
}

int card_catacomb_dragon(int player, int card, event_t event){
	/* CARD_ID_CATACOMB_DRAGON	2425
	Catacomb Dragon	|4|B|B
	Creature - Dragon 4/4
	Flying
	Whenever ~ becomes blocked by a nonartifact, non-Dragon creature, that creature gets -X/-0 until end of turn, where X is half the creature's power, rounded down. */

	if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG))
	{
		if (player == current_turn && is_attacking(player, card) )
			for_each_creature_blocking_me(player, card, weaken_nondragon_nonartifact, player, card);
	}

	return 0;
}

int card_celestial_dawn(int player, int card, event_t event){
	/*
	Celestial Dawn |1|W|W
	Enchantment
	Lands you control are Plains.
	Nonland cards you own that aren't on the battlefield, spells you control, and nonland permanents you control are white.
	You may spend white mana as though it were mana of any color. You may spend other mana only as though it were colorless mana.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		int count = 0;
		while( count < active_cards_count[player] ){
				if( in_play(player, count) && count != card && is_what(player, count, TYPE_PERMANENT) ){
					set_special_flags2(player, count, SF2_CELESTIAL_DAWN);
				}
				count++;
		}
	}

	leaves_play(player, card, event, 0, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.id = get_id(player, card);
		this_test.not_me = 1;
		if( ! check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			remove_special_flags2(player, -1, SF2_CELESTIAL_DAWN);
		}
	}

	if( event == EVENT_CAST_SPELL && ! affect_me(player, card) && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
		set_special_flags2(affected_card_controller, affected_card, SF2_CELESTIAL_DAWN);
	}

	//	if( event == EVENT_RESOLVE_SPELL ){
	//		instance->targets[1].card = get_internal_card_id_from_csv_id(CARD_ID_PLAINS);
	//	}

	if( event == EVENT_CHANGE_TYPE /*&& instance->targets[1].card > -1 */){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_LAND) ){
			if( get_hacked_subtype(player, card, SUBTYPE_PLAINS) == SUBTYPE_SWAMP)
				event_result = 0;
			else if( get_hacked_subtype(player, card, SUBTYPE_PLAINS) == SUBTYPE_ISLAND)
				event_result = 1;
			else if( get_hacked_subtype(player, card, SUBTYPE_PLAINS) == SUBTYPE_FOREST)
				event_result = 2;
			else if( get_hacked_subtype(player, card, SUBTYPE_PLAINS) == SUBTYPE_MOUNTAIN)
				event_result = 3;
			else if( get_hacked_subtype(player, card, SUBTYPE_PLAINS) == SUBTYPE_PLAINS)
				event_result = 4;
		}
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player ){
		card_ptr_t* c = cards_ptr[ get_id(affected_card_controller, affected_card)  ];
		int amount = 0;
		if( c->req.req_black < 16 ){
			amount+=c->req.req_black;
			COST_BLACK-=c->req.req_black;
		}
		if( c->req.req_blue < 16 ){
			amount+=c->req.req_blue;
			COST_BLUE-=c->req.req_blue;
		}
		if( c->req.req_green < 16 ){
			amount+=c->req.req_green;
			COST_GREEN-=c->req.req_green;
		}
		if( c->req.req_red < 16 ){
			amount+=c->req.req_red;
			COST_RED-=c->req.req_red;
		}
		if( get_sleighted_color_test(player, card, COLOR_TEST_WHITE) == COLOR_TEST_WHITE )
			COST_WHITE+=amount;
		else if( get_sleighted_color_test(player, card, COLOR_TEST_WHITE) == COLOR_TEST_BLUE )
			COST_BLUE+=amount;
		else if( get_sleighted_color_test(player, card, COLOR_TEST_WHITE) == COLOR_TEST_BLACK )
			COST_BLACK+=amount;
		else if( get_sleighted_color_test(player, card, COLOR_TEST_WHITE) == COLOR_TEST_RED )
			COST_RED+=amount;
		else if( get_sleighted_color_test(player, card, COLOR_TEST_WHITE) == COLOR_TEST_GREEN )
			COST_GREEN+=amount;
	}

	if( event == EVENT_SET_COLOR && affected_card_controller == player  && !is_what(affected_card_controller, affected_card, TYPE_EFFECT) && !is_what(affected_card_controller, affected_card, TYPE_LAND)){
		set_special_flags2(affected_card_controller, affected_card, SF2_CELESTIAL_DAWN);
		event_result = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
	}

	leaves_play(player, card, event, 0, 0);

	if ((event == EVENT_STATIC_EFFECTS && ai_is_speculating != 1) || event == EVENT_LEAVES_PLAY_ABILITY){
		// Eye candy only.  Primarily aimed at cards in hand, but will also hit phased/oublietted ones.
		int col = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

		card_instance_t* inst;
		int p, c;
		for (p = 0; p <= 1; ++p)
			for (c = 0; c < active_cards_count[p]; ++c)
				if (!(get_color(p, c) & col) && !in_play(p, c) && (inst = get_card_instance(p, c)) && inst->internal_card_id != -1){
					inst->regen_status |= KEYWORD_RECALC_SET_COLOR;
					get_color(p, c);
				}
	}

	return global_enchantment(player, card, event);
}

int card_chaosphere(int player, int card, event_t event){
	/* CARD_ID_CHAOSPHERE	2428
	Chaosphere	|2|R
	World Enchantment
	Creatures with flying can block only creatures with flying.
	Creatures without flying have reach. (They can block creatures with flying.) */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_ABILITIES && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
			if( !(event_result & KEYWORD_FLYING) ){
				event_result |= KEYWORD_REACH;
			}
		}

		if( event == EVENT_BLOCK_LEGALITY && ! check_for_ability(attacking_card_controller, attacking_card, KEYWORD_FLYING) ){
			if( check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) ){
				event_result = 1;
			}
		}
	}

	return enchant_world(player, card, event);
}

	/* CARD_ID_CHARCOAL_DIAMOND	2429	plain_mana_producer_tapped()
	Charcoal Diamond	|2
	Artifact
	~ enters the battlefield tapped.
	|T: Add |B to your mana pool. */

int card_chariot_of_the_sun(int player, int card, event_t event){
	/* CARD_ID_CHARIOT_OF_THE_SUN	2430
	Chariot of the Sun	|3
	Artifact
	|2, |T: Until end of turn, target creature you control gains flying and has base toughness 1. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			set_pt_and_abilities_until_eot(instance->parent_controller, instance->parent_card,
											instance->targets[0].player,  instance->targets[0].card, -1, 1, KEYWORD_FLYING, 0, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0,
									&td, "Select target creature you control.");
}

int card_choking_sands(int player, int card, event_t event)
{
  /* Choking Sands	|1|B|B
   * Sorcery
   * Destroy target non-|H2Swamp land. If that land was nonbasic, ~ deals 2 damage to the land's controller. */

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_LAND);
  td.required_subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
  td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  card_instance_t* instance = get_card_instance(player, card);

		  int was_nonbasic = !is_basic_land(instance->targets[0].player, instance->targets[0].card);

		  kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		  if (was_nonbasic)
			damage_player(instance->targets[0].player, 2, player, card);
		}

	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td,
					   get_hacked_land_text(player, card, "Select target non-%s land.", SUBTYPE_SWAMP), 1, NULL);
}

int card_circle_of_despair(int player, int card, event_t event){
	/* Circle of Despair	|1|W|B	0x200303b
	 * Enchantment
	 * |1, Sacrifice a creature: The next time a source of your choice would deal damage to any target this turn, prevent that damage. */
	return prevent_damage_sacrificing_a_creature(player, card, event, 1);
}

int card_civic_guildmage(int player, int card, event_t event){
	/* CARD_ID_CIVIC_GUILDMAGE	2434
	Civic Guildmage	|W
	Creature - Human Wizard 1/1
	|G, |T: Target creature gets +0/+1 until end of turn.
	|U, |T: Put target creature you control on top of its owner's library. */

	return mirage_guildmage(player, card, event, COLOR_BLUE, COLOR_GREEN);
}

int card_crimson_hellkite(int player, int card, event_t event){
	/* CARD_ID_CRIMSON_HELLKITE	2439
	Crimson Hellkite	|6|R|R|R
	Creature - Dragon 6/6
	Flying
	|X, |T: ~ deals X damage to target creature. Spend only |Sred mana on X. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		damage_target0(player, card, instance->info_slot);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(-1), 0, &td, "TARGET_CREATURE");
}

int card_crystal_vein(int player, int card, event_t event)
{
	/* CARD_ID_CRYSTAL_VEIN	2443
	Crystal Vein	""
	Land
	|T: Add |C to your mana pool.
	|T, Sacrifice ~: Add |C|C to your mana pool. */

  return sac_land(player, card, event, COLOR_COLORLESS, COLOR_COLORLESS, COLOR_COLORLESS);
}

int card_crystal_golem(int player, int card, event_t event){
	/* CARD_ID_CRYSTAL_GOLEM	2442
	Crystal Golem	|4
	Artifact Creature - Golem 3/3
	At the beginning of your end step, ~ phases out.
	(While it's phased out, it's treated as though it doesn't exist. It phases in before you untap during your next untap step.) */

	if( current_turn == player && eot_trigger(player, card, event) ){
		phase_out(player, card);
	}

	return 0;
}

int card_cursed_totem(int player, int card, event_t event){
	/*
	Cursed Totem |2
	Artifact
	Activated abilities of creatures can't be activated.
	*/
	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		remove_abilities_by_test(2, event, &test, AL_ALL_ACT);
	}

	return 0;
}

int card_daring_apprentice(int player, int card, event_t event){
	/*
	  Daring Apprentice |1|U|U
	  Creature - Human Wizard 1/1
	  {T}, Sacrifice ~: Counter target spell.
	*/

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( counterspell_validate(player, card, NULL, 0) ){
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_discordant_spirit(int player, int card, event_t event){
	/*
	Discordant Spirit |2|B|R
	Creature - Spirit 2/2
	At the beginning of each end step, if it's an opponent's turn, put a +1/+1 counter on ~ for each 1 damage dealt
		to you this turn.
	At the beginning of your end step, remove all +1/+1 counters from ~.
	*/
	if( current_turn != player ){
		check_damage_test(ANYBODY, -1, event, DDBM_MUST_DAMAGE_TRIGGERING_PLAYER | DDBM_MUST_DAMAGE_PLAYER | DDBM_REPORT_DAMAGE_DEALT,
							player, card, 0, NULL);
		if( resolve_damage_trigger(player, card, event, DDBM_MUST_DAMAGE_TRIGGERING_PLAYER | DDBM_MUST_DAMAGE_PLAYER |
									DDBM_REPORT_DAMAGE_DEALT, player, card) )
		{
			int amount = get_card_instance(player, card)->targets[16].player;
			get_card_instance(player, card)->targets[16].player = 0;
			add_1_1_counters(player, card, player, card, amount);
		}
	}

	if( current_turn == player && eot_trigger(player, card, event) ){
		remove_all_counters(player, card, player, card, COUNTER_P1_P1);
	}

	return 0;
}

int card_dissipate(int player, int card, event_t event){
	/* CARD_ID_DISSIPATE	2452
	Dissipate	|1|U|U
	Instant
	Counter target spell. If that spell is countered this way, exile it instead of putting it into its owner's graveyard. */

	// Used externally
	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			if( pre_counterspell(player, card, instance->targets[0].player, instance->targets[0].card) ){
				put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
				rfg_top_card_of_deck(instance->targets[0].player);
			}
			else{
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

int card_divine_retribution(int player, int card, event_t event){
	/* CARD_ID_DIVINE_RETRIBUTION	2453
	Divine Retribution	|1|W
	Instant
	~ deals damage to target attacking creature equal to the number of attacking creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, count_attackers(current_turn), player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target attacking creature.", 1, NULL);
}

int card_dream_cache(int player, int card, event_t event){
	/* CARD_ID_DREAM_CACHE	2455
	Dream Cache	|2|U
	Sorcery
	Draw three cards, then put two cards from your hand both on top of your library or both on the bottom of your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 3);
		int max = MIN(2, hand_count[player]);
		if( max ){
			int choice = do_dialog(player, player, card, -1, -1, " Put 2 cards on top\n Put 2 cards on bottom", 1);
			test_definition_t this_test;
			if( choice == 0 ){
				new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on top.");
			}
			else{
				new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on bottom.");
			}
			int mode = choice == 0 ? TUTOR_DECK : TUTOR_BOTTOM_OF_DECK;
			while( max ){
					new_global_tutor(player, player, TUTOR_FROM_HAND, mode, 1, AI_MIN_VALUE, &this_test);
					max--;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static void phase_out_me_and_blocker(intptr_t player, intptr_t card, int t_player, int t_card)
{
	if( ! check_state(player, card, STATE_OUBLIETTED) ){
		phase_out(player, card);
	}
	if( ! check_state(t_player, t_card, STATE_OUBLIETTED) ){
		phase_out(t_player, t_card);
	}
}

int card_dream_fighter(int player, int card, event_t event){
	/*
	Dream Fighter |2|U
	Creature - Human Soldier 1/1
	Whenever ~ blocks or becomes blocked by a creature, ~ and that creature phase out.
		(While they're phased out, they're treated as though they don't exist. Each one phases in before its controller untaps during his or
		her next untap step.)
	*/

	if (event == EVENT_CHANGE_TYPE && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG))
		get_card_instance(player, card)->destroys_if_blocked |= DIFB_DESTROYS_ALL;

	if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG))
	{
		if (player == current_turn && (get_card_instance(player, card)->state & STATE_ATTACKING))
			for_each_creature_blocking_me(player, card, phase_out_me_and_blocker, player, card);

		if (player == 1-current_turn && (get_card_instance(player, card)->state & STATE_BLOCKING))
			for_each_creature_blocked_by_me(player, card, phase_out_me_and_blocker, player, card);
	}

	return 0;
}

static void ai_helper_of_land_destroyer(int player, int card, int target_pos){
	if( count_subtype(player, TYPE_LAND, -1) <= 3 ){
		ai_modifier += 24;
	}
	card_instance_t *instance = get_card_instance(player, card);
	int csvid = get_id(instance->targets[target_pos].player, instance->targets[target_pos].card);
	switch( csvid ){
			case CARD_ID_MAZE_OF_ITH:
			case CARD_ID_LIBRARY_OF_ALEXANDRIA:
				ai_modifier += 128;
				break;
			default:
				break;
	}
}

int card_dwarven_miner(int player, int card, event_t event){
	/*
	  Dwarven Miner |1|R
	  Creature - Dwarf 1/2
	  {2}{R}, {T}: Destroy target nonbasic land.
	*/
	// Used externally
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.required_subtype = SUBTYPE_BASIC;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XR(2, 1), 0,
									&td, "Select target nonbasic land.");
		if( spell_fizzled != 1 ){
			ai_helper_of_land_destroyer(player, card, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XR(2, 1), 0,
									&td, "Select target nonbasic land.");
}

int card_early_harvest(int player, int card, event_t event){
	/* CARD_ID_EARLY_HARVEST	2459
	Early Harvest	|1|G|G
	Instant
	Target player untaps all basic lands he or she controls. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
		if( spell_fizzled != 1 ){
			int p = instance->targets[0].player;
			if( p == player ){
				test_definition_t test;
				default_test_definition(&test, TYPE_LAND);
				test.subtype = SUBTYPE_LAND;
				test.state = STATE_TAPPED;
				ai_modifier += (check_battlefield_for_special_card(player, card, p, CBFSC_GET_COUNT, &test)*8);
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.subtype = SUBTYPE_BASIC;
			new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_UNTAP);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_elixir_of_vitality(int player, int card, event_t event){
	/* CARD_ID_ELIXIR_OF_VITALITY	2462
	Elixir of Vitality	|4
	Artifact
	~ enters the battlefield tapped.
	|T, Sacrifice ~: You gain 4 life.
	|8, |T, Sacrifice ~: You gain 8 life. */

	comes_into_play_tapped(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		int choice = 0;
		if( has_mana_for_activated_ability(player, card, MANACOST_X(8)) ){
			choice = do_dialog(player, player, card, -1, -1, " Gain 4 life\n Gain 8 life\n Cancel", 1);
		}
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		charge_mana_for_activated_ability(player, card, MANACOST_X(8*choice));
		if( spell_fizzled != 1 ){
			tap_card(player, card);
			instance->info_slot = choice+1;
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		gain_life(player, 4+((instance->info_slot-1)*4));
	}

	return 0;
}

int card_emberwilde_djinn(int player, int card, event_t event){
	/* CARD_ID_EMBERWILDE_DJINN	2464
	Emberwilde Djinn	|2|R|R
	Creature - Djinn 5/4
	Flying
	At the beginning of each player's upkeep, that player may pay |R|R or 2 life. If he or she does, the player gains control of ~. */

	if( current_turn != player && upkeep_trigger(player, card, event) ){
		int can_choose_life = can_pay_life(1-player, 2);
		int can_choose_mana = has_mana(1-player, COLOR_RED, 2);
		int choice;
		if (can_choose_life){
			if (can_choose_mana){
				choice = do_dialog(1-player, player, card, -1, -1, " Pay 2 life and gain control\n Pay RR and gain control\n Pass", 1);
			} else {
				choice = do_dialog(1-player, player, card, -1, -1, " Pay 2 life and gain control\n _Pay RR and gain control\n Pass", life[1-player] >= 3 ? 0 : 2);
			}
		} else if (can_choose_mana){
			choice = do_dialog(1-player, player, card, -1, -1, " _Pay 2 life and gain control\n Pay RR and gain control\n Pass", 1);
		} else {
			choice = 2;
		}

		if( choice != 2 ){
			if (choice == 0){
				lose_life(1-player, 2);
			} else {
				charge_mana(1-player, COLOR_RED, 2);
			}
			if( spell_fizzled != 1 ){
				give_control_of_self(player, card);
			}
		}
	}
	return 0;
}

int card_emberwilde_caliph(int player, int card, event_t event){
	/* CARD_ID_EMBERWILDE_CALIPH	2463
	Emberwilde Caliph	|2|U|R
	Creature - Djinn 4/4
	Flying, trample
	~ attacks each turn if able.
	Whenever ~ deals damage, you lose that much life. */

	attack_if_able(player, card, event);

	check_damage_test(player, card, event, DDBM_REPORT_DAMAGE_DEALT|DDBM_MAY_DAMAGE_PLANESWALKER, player, card, 0, NULL);

	if( resolve_damage_trigger(player, card, event, DDBM_REPORT_DAMAGE_DEALT|DDBM_MAY_DAMAGE_PLANESWALKER, player, card) ){
		int amount = get_card_instance(player, card)->targets[16].player;
		get_card_instance(player, card)->targets[16].player = 0;

		lose_life(player, amount);
	}

	return 0;
}

int card_energy_bolt(int player, int card, event_t event){
	/* Energy Bolt	|X|R|W	0x2003054
	 * Sorcery
	 * Choose one -
	 * * ~ deals X damage to target player or planeswalker.
	 * * Target player gains X life. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.preferred_controller = ANYBODY;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_DAMAGE = 1,
		CHOICE_GAIN_LIFE,
	};

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL, &td, NULL, 1, NULL);
		if( spell_fizzled != 1 ){
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				instance->targets[1].player = 0;
				int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
									"Damage target", 1, 5,
									"Target gain life", 1, life[player] < 6 ? 10 : 1);
				if( ! choice ){
					spell_fizzled = 1;
					return 0;
				}
				instance->targets[1].player = choice;
			}
			if( pick_target(&td, instance->targets[1].player == CHOICE_DAMAGE ? "TARGET_PLAYER_OR_PLANESWALKER" : "TARGET_PLAYER") ){
				if( instance->targets[1].player == CHOICE_DAMAGE ){
					ai_modifier += (instance->targets[0].player != player ? 48 : -48);
				}
				if( instance->targets[1].player == CHOICE_GAIN_LIFE ){
					ai_modifier += (instance->targets[0].player == player ? 48 : -48);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( instance->targets[1].player == CHOICE_DAMAGE ){
				damage_target0(player, card, instance->info_slot);
			}
			if( instance->targets[1].player == CHOICE_GAIN_LIFE ){
				gain_life(instance->targets[0].player, instance->info_slot);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_enlightened_tutor(int player, int card, event_t event){
	/* CARD_ID_ENLIGHTENED_TUTOR	1525
	Enlightened Tutor	|W
	Instant
	Search your library for an artifact or enchantment card and reveal that card. Shuffle your library, then put the card on top of it. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT | TYPE_ENCHANTMENT, "Select an artifact or enchantment card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ersatz_gnomes(int player, int card, event_t event){
	/* CARD_ID_ERSATZ_GNOMES	2468
	Ersatz Gnomes	|3
	Artifact Creature - Gnome 1/1
	|T: Target spell becomes colorless.
	|T: Target permanent becomes colorless until end of turn. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t tds;
	counterspell_target_definition(player, card, &tds, TYPE_ANY);

	target_definition_t tdp;
	default_target_definition(player, card, &tdp, TYPE_PERMANENT);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE ){
		int result = generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SPELL_ON_STACK, MANACOST0, 0, &tds, NULL);
		if( result ){
			return result;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &tdp, NULL);
	}

	if( event == EVENT_ACTIVATE){
		instance->number_of_targets = instance->info_slot = 0;
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SPELL_ON_STACK, MANACOST0, 0, &tds, NULL);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &tdp, NULL);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1,
			"Make a spell colorless", ab1, 1,
			"Make a permanent colorless", ab2, 1);

		if( choice == 1 ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SPELL_ON_STACK, MANACOST0, 0, &tds, NULL);
		}
		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &tdp, "TARGET_PERMANENT");
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1){
			if( counterspell_validate(player, card, &tds, 0) ){
			change_color(player, card,
						 instance->targets[0].player, instance->targets[0].card,
						 COLOR_TEST_COLORLESS, CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT);
			}
		}
		if( instance->info_slot == 2 && validate_target(player, card, &tdp, 0) ){
			change_color(instance->parent_controller, instance->parent_card,
						 instance->targets[0].player, instance->targets[0].card,
						 COLOR_TEST_COLORLESS, CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT);
		}
	}

	return 0;
}

int card_femeref_archers(int player, int card, event_t event){
	/* CARD_ID_FEMEREF_ARCHERS	2473
	Femeref Archers	|2|G
	Creature - Human Archer 2/2
	|T: ~ deals 4 damage to target attacking creature with flying. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;
	td.required_state = TARGET_STATE_ATTACKING;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 4);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0,
									&td, "Select target attacking creature with flying.");
}

int card_femeref_knight(int player, int card, event_t event){
	/* CARD_ID_FEMEREF_KNIGHT	2475
	Femeref Knight	|2|W
	Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|W: ~ gains vigilance until end of turn. */

	flanking(player, card, event);
	return generic_shade(player, card, event, 0, MANACOST_W(1), 0, 0, 0, SP_KEYWORD_VIGILANCE);
}

	/* CARD_ID_FIRE_DIAMOND	2480	plain_mana_producer_tapped()
	Fire Diamond	|2
	Artifact
	~ enters the battlefield tapped.
	|T: Add |R to your mana pool. */

int card_flash(int player, int card, event_t event){
	/*
	Flash |1|U
	Instant
	You may put a creature card from your hand onto the battlefield. If you do, sacrifice it unless you pay its mana cost reduced by up to {2}.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card to put into play.");
		int result = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		if( result > -1 ){
			card_ptr_t* c = cards_ptr[ get_id( player, result ) ];
			int colorless = c->req.req_colorless-2;
			if(colorless < 0 ){ colorless = 0; }
			charge_mana_multi(player, colorless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white );
			if( spell_fizzled == 1 ){
				kill_card(player, result, KILL_SACRIFICE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_flood_plain(int player, int card, event_t event){
	/* Flood Plain	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T, Sacrifice ~: Search your library for |Ha Plains or |H2Island card and put it onto the battlefield. Then shuffle your library. */
	return old_fetch(player, card, event, SUBTYPE_PLAINS, SUBTYPE_ISLAND);
}

int card_floodgate(int player, int card, event_t event){
	/* CARD_ID_FLOODGATE	2484
	Floodgate	|3|U
	Creature - Wall 0/5
	Defender (This creature can't attack.)
	When ~ has flying, sacrifice it.
	When ~ leaves the battlefield, it deals damage equal to half the number of |H1Islands you control, rounded down, to each non|Sblue creature without flying.*/

	if( event == EVENT_ABILITIES && affect_me(player, card) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( event_result & KEYWORD_FLYING ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		int amount = count_subtype(player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_ISLAND))/2;
		if( amount ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.keyword = KEYWORD_FLYING;
			new_damage_all(player, card, ANYBODY, amount, 0, &test);
		}
	}

	return 0;
}

int card_foratog(int player, int card, event_t event){
	/*
	  Foratog |2|G
	  Creature - Atog 1/2
	  {G}, Sacrifice a Forest: ~ gets +2/+2 until end of turn.
	*/
	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		int num_can_sac = max_can_sacrifice_as_cost(player, card, &test);
		if (num_can_sac <= 0)
			return 0;

		return generic_shade_amt_can_pump(player, card, 2, 0, MANACOST_G(1), num_can_sac);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_PERMANENT);
	test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_G(1), 0, NULL, NULL) ){
			return new_can_sacrifice_as_cost(player, card, &test);
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_G(1)) ){
			scnprintf(test.message, 100, "%s", get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_FOREST));
			if( ! new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return generic_shade(player, card, event, 0, MANACOST_G(1), 2, 2, 0, 0);
	}

	return 0;
}

int card_forbidden_crypt(int player, int card, event_t event)
{
    /* Forbidden Crypt	|3|B|B
     * Enchantment
     * If you would draw a card, return a card from your graveyard to your hand instead. If you can't, you lose the game.
     * If a card would be put into your graveyard from anywhere, exile that card instead. */

	if (trigger_condition == TRIGGER_REPLACE_CARD_DRAW && affect_me(player, card) && reason_for_trigger_controller == player &&
		!suppress_draw && ! is_humiliated(player, card, AL_STATIC) )
	{
		if (event == EVENT_TRIGGER)
			event_result |= RESOLVE_TRIGGER_MANDATORY;

		if (event == EVENT_RESOLVE_TRIGGER)
		{
			if (get_grave(player)[0] == -1)
				lose_the_game(player);
			else
			{
				test_definition_t this_test;
				new_default_test_definition(&this_test, 0, "Select a card to return to hand.");
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
				suppress_draw = 1;
			}
		}
	}

	if_a_card_would_be_put_into_graveyard_from_anywhere_exile_it_instead(player, card, event, player, NULL);

	if (event == EVENT_SHOULD_AI_PLAY)
	{
		ai_modifier += (player == AI ? 12 : -12) * count_graveyard(player);
		if (player == AI)
			ai_modifier -= count_deck(player) * 48;
	}

	return global_enchantment(player, card, event);
}

int card_forsaken_wastes(int player, int card, event_t event)
{
    /* Forsaken Wastes	|2|B
     * World Enchantment
     * Players can't gain life.
     * At the beginning of each player's upkeep, that player loses 1 life.
     * Whenever ~ becomes the target of a spell, that spell's controller loses 5 life. */

	enchant_world(player, card, event);

	const target_t* targeter = becomes_target_of_spell(player, card, event, player, card, ANYBODY, RESOLVE_TRIGGER_MANDATORY);
	if (targeter)
		lose_life(targeter->player, 5);

	upkeep_trigger_ability(player, card, event, 2);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
		lose_life(current_turn, 1);

	if( in_play(player, card) && event == EVENT_STATIC_EFFECTS && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) )
	{
		player_bits[0] |= PB_CANT_GAIN_LIFE;
		player_bits[1] |= PB_CANT_GAIN_LIFE;
	}

	return global_enchantment(player, card, event);
}

int card_frenetic_efreet(int player, int card, event_t event){
	/* CARD_ID_FRENETIC_EFREET	2487
	Frenetic Efreet	|1|U|R
	Creature - Efreet 2/1
	Flying
	|0: Flip a coin. If you win the flip, ~ phases out. If you lose the flip, sacrifice ~.
	(While it's phased out, it's treated as though it doesn't exist. It phases in before you untap during your next untap step.)*/

	if( event == EVENT_ACTIVATE ){
		ai_modifier += (current_turn != player ? 48 : -48);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		int flip = flip_a_coin(instance->parent_controller, instance->parent_card);
		if( flip == 1 ){
			phase_out(instance->parent_controller, instance->parent_card);
		}
		else{
			kill_card(instance->parent_controller, instance->parent_card, KILL_SACRIFICE);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
}

int card_goblin_elite_infantry(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_ELITE_INFANTRY	2490
	Goblin Elite Infantry	|1|R
	Creature - Goblin Warrior 2/2
	Whenever ~ blocks or becomes blocked, it gets -1/-1 until end of turn. */

	if( event == EVENT_DECLARE_BLOCKERS && ! is_humiliated(player, card, AL_TRIG) ){
		if( current_turn == player ){
			if( is_attacking(player, card) && ! is_unblocked(player, card) ){
				pump_until_eot(player, card, player, card, -1, -1);
			}
		}
		else{
			card_instance_t *instance = get_card_instance(player, card);
			if( instance->blocking < 255 ){
				pump_until_eot(player, card, player, card, -1, -1);
			}
		}
	}

	return 0;
}

// goblin scout --> vanilla

int card_goblin_scouts(int player, int card, event_t event){
	/* Goblin Scouts	|3|R|R
	 * Sorcery
	 * Put three 1/1 |Sred Goblin Scout creature tokens with |H2mountainwalk onto the battlefield. */

	if(event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_GOBLIN_SCOUT, &token);
		token.pow = token.tou = 1;
		token.qty = 3;
		token.color_forced = COLOR_TEST_RED;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_goblin_soothsayer(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_SOOTHSAYER	2492
	Goblin Soothsayer	|R
	Creature - Goblin Shaman 1/1
	|R, |T, Sacrifice a Goblin: |SRed creatures get +1/+1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Goblin to sacrifice.");
	test.subtype = SUBTYPE_GOBLIN;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE){
		if( current_turn == player ){
			test_definition_t test2;
			default_test_definition(&test2, TYPE_CREATURE);
			test2.color = COLOR_TEST_RED;
			test2.state = STATE_ATTACKING;
			ai_modifier += (check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test2)*8);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int z;
		for(z=0; z < 2; z++){
		       int count = 0;
		       while(count < active_cards_count[z]){
			          if( in_play(z, count) && is_what(z, count, TYPE_CREATURE) &&
				         (get_color(z, count) & get_sleighted_color_test(player, card, COLOR_TEST_RED)) )
			          {
				          pump_until_eot(player, instance->parent_card, z, count, 1, 1);
			          }
			          count++;
		       }
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL, 0, &test, 0);
}

int card_goblin_tinkerer(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_TINKERER	2493
	Goblin Tinkerer	|1|R
	Creature - Goblin Artificer 1/2
	|R, |T: Destroy target artifact. That artifact deals damage equal to its converted mana cost to ~. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int cmc = get_cmc(instance->targets[0].player, instance->targets[0].card);
			damage_creature(instance->parent_controller, instance->parent_card, cmc,
							instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_ARTIFACT");
}

int card_granger_guildmage(int player, int card, event_t event){
	/* Granger Guildmage	|G	0x2003149
	 * Creature - Human Wizard 1/1
	 * |R, |T: ~ deals 1 damage to any target and 1 damage to you.
	 * |W, |T: Target creature gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player &&
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_W(1), 0, NULL, NULL) )
	{
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	return mirage_guildmage(player, card, event, COLOR_RED, COLOR_WHITE);
}

int card_grasslands(int player, int card, event_t event){
	/* Grasslands	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T, Sacrifice ~: Search your library for |Ha Forest or |H2Plains card and put it onto the battlefield. Then shuffle your library. */
	return old_fetch(player, card, event, SUBTYPE_FOREST, SUBTYPE_PLAINS);
}

static int grim_feast_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_GRIM_FEAST ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(affected_card_controller, affected_card) ){
			int kill_code = get_card_instance(affected_card_controller, affected_card)->kill_code;
			if( kill_code ){
				if( instance->damage_target_player > -1 ){
					int p = instance->damage_target_player;
					int c = instance->damage_target_card;
					if( affect_me(p, c) ){
						instance->damage_target_player = instance->damage_target_card = -1;
						remove_status(player, card, STATUS_INVISIBLE_FX);
						if( instance->targets[11].player < 0 ){
							instance->targets[11].player = 0;
						}
						SET_BYTE2(instance->targets[11].player) = 1;
					}
				}
				count_for_gfp_ability_and_store_values(player, card, event, 1-player, TYPE_CREATURE, NULL, GFPC_INTO_WHOSE_GRAVE | GFPC_STORE_TOUGHNESS, 1);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *instance = get_card_instance(player, card);
		int amount = instance->targets[1].player;
		instance->targets[1].player = 0;
		gain_life(player, amount);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}


int card_grim_feast(int player, int card, event_t event){
	/*
	Grim Feast |1|B|G
	Enchantment
	At the beginning of your upkeep, ~ deals 1 damage to you.
	Whenever a creature is put into an opponent's graveyard from the battlefield, you gain life equal to its toughness.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if(inst->info_slot_fn == grim_feast_effect)
        {
          if ( (inst->damage_target_player == player && inst->damage_target_card == card) ||
						(inst->targets[0].player == player && inst->targets[0].card == card) )
					{
						found = 1;
						break;
					}
				}
			}
		}
		if( ! found ){
			int legacy = create_targetted_legacy_effect(player, card, &grim_feast_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		count_for_gfp_ability_and_store_values(player, card, event, 1-player, TYPE_CREATURE, NULL, GFPC_INTO_WHOSE_GRAVE | GFPC_STORE_TOUGHNESS, 0);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			card_instance_t *instance = get_card_instance(player, card);
			int amount = instance->targets[0].player;
			instance->targets[0].player = 0;
			gain_life(player, amount);
		}
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		damage_player(player, 1, player, card);
	}

	return global_enchantment(player, card, event);
}

int card_hakim_loreweaver(int player, int card, event_t event){
	/* Hakim, Loreweaver	|3|U|U
	 * Legendary Creature - Human Wizard 2/4
	 * Flying
	 * |U|U: Return target Aura card from your graveyard to the battlefield attached to ~. Activate this ability only during your upkeep and
	 * 		only if ~ isn't enchanted.
	 * |U|U, |T: Destroy all Auras attached to ~. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ENCHANTMENT, "Select target Aura card.");
	test.subtype = SUBTYPE_AURA_CREATURE;
	test.sub2 = SUBTYPE_AURA_PERMANENT;
	test.subtype_flag = F2_MULTISUBTYPE;

	enum{
		CHOICE_REANIMATE_AURA = 1,
		CHOICE_KILL_AURAS
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability_with_target_in_grave(player, card, event, GAA_ONLY_ON_UPKEEP | GAA_IN_YOUR_TURN, MANACOST_U(2), 0, NULL, NULL,
			0, &test, GS_GRAVE_RECYCLER) && !is_enchanted(player, card) )
		{
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_U(2), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_ONLY_ON_UPKEEP | GAA_IN_YOUR_TURN,
																		MANACOST_U(2), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER) &&
						!is_enchanted(player, card),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_U(2), 0, NULL, NULL)
		};
		int priorities[3] = {0};
		CYCLE_ALL_CARDS(p, c, 	{
									if( in_play(p, c) && is_what(p, c, TYPE_ENCHANTMENT) && has_subtype(p, c, SUBTYPE_AURA) ){
										int cmc = get_cmc(p, c);
										priorities[CHOICE_KILL_AURAS] += (p == player ? -(cmc*8) : (cmc*8));
									}
								};
		);
		int i = 0;
		int max_cmc = -1;
		while( get_grave(player)[i] > -1 ){
				int iid = get_grave(player)[i];
				if( is_what(-1, iid, TYPE_ENCHANTMENT) && has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_AURA_CREATURE) ){
					int cmc = get_cmc_by_internal_id(iid);
					if( cmc > max_cmc ){
						max_cmc = cmc;
						priorities[CHOICE_REANIMATE_AURA] = cmc *8;
					}
				}
				i++;
		}
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Reanimate aura", 					abils[1], priorities[1],
							"Destroy aura attached to Hakim", 	abils[2], priorities[2]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_REANIMATE_AURA ){
			return generic_activated_ability_with_target_in_grave(player, card, event, GAA_ONLY_ON_UPKEEP | GAA_IN_YOUR_TURN, MANACOST_U(2), 0, NULL, NULL,
																	0, &test, GS_GRAVE_RECYCLER);
		}
		if( choice == CHOICE_KILL_AURAS ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_U(2), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_REANIMATE_AURA ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(instance->parent_controller, instance->parent_card, instance->parent_controller, selected,
									REANIMATE_ATTACH_AURA_TO_REANIMATOR);
			}
		}
		if( instance->info_slot == CHOICE_KILL_AURAS ){
			int i;
			for(i=0; i<2; i++){
				int count = active_cards_count[i]-1;
				while(count > -1 ){
						if( in_play(i, count) && is_what(i, count, TYPE_ENCHANTMENT) && has_subtype(i, count, SUBTYPE_AURA) ){
							card_instance_t *aura = get_card_instance(i, count);
							if( aura->damage_target_player == instance->parent_controller &&
								aura->damage_target_card == instance->parent_card )
							{
								kill_card(i, count, KILL_DESTROY);
							}
						}
						count--;
				}
			}
		}
	}

	return 0;
}

int card_hall_of_gemstone(int player, int card, event_t event){
	/* Hall of Gemstone	|1|G|G
	* World Enchantment
	* At the beginning of each player's upkeep, that
	* player chooses a color. Until end of turn,
	* lands tapped for mana produce mana of the
	* chosen color instead of any other color. */
	enchant_world(player, card, event);
	upkeep_trigger_ability(player, card, event, 2);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		get_card_instance(player, card)->info_slot = choose_a_color(current_turn, get_deck_color(current_turn, current_turn));
	}

	if( event == EVENT_CAST_SPELL && is_what(affected_card_controller, affected_card, TYPE_LAND) ){
		set_special_flags2(affected_card_controller, affected_card, SF2_CONTAMINATION);
	}

	if( event == EVENT_MODIFY_MANA_PROD || event == EVENT_RESOLVE_SPELL){
		int p;
		for(p=0;p<=1;p++){
			color_t clr;
			for (clr = COLOR_COLORLESS; clr <= COLOR_ARTIFACT; ++clr){
				mana_color_override[p][clr] = get_card_instance(player, card)->info_slot;
			}
			int c;
			for(c=0; c<active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_LAND) ){
					set_special_flags2(p, c, SF2_CONTAMINATION);
				}
			}
		}
	}
	return global_enchantment(player, card, event);
}

int card_hammer_of_bogardan(int player, int card, event_t event){
	/* Hammer of Bogardan	|1|R|R	0x2001db2
	 * Sorcery
	 * ~ deals 3 damage to any target.
	 * |2|R|R|R: Return ~ from your graveyard to your hand. Activate this ability only during your upkeep. */
	if( event == EVENT_GRAVEYARD_ABILITY_UPKEEP ){
		if( has_mana_multi(player, MANACOST_XR(2, 3)) ){
			int choice = do_dialog(player, player, card, -1, -1," Return Hammer to hand\n Leave Hammer be\n", 0);
			if( choice == 0 ){
				charge_mana_multi(player, MANACOST_XR(2, 3));
				if( spell_fizzled != 1 ){
					card_instance_t* instance = get_card_instance(player, card);
					instance->state &= ~STATE_INVISIBLE;
					hand_count[player]++;
					return -1;
				}
			}
		}
		return -2;
	}

	return card_lightning_bolt(player, card, event);
}

int card_harbinger_of_night(int player, int card, event_t event){

	/* Harbinger of Night	|2|B|B
	 * Creature - Spirit 2/3
	 * At the beginning of your upkeep, put a -1/-1 counter on each creature. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		manipulate_type(player, card, ANYBODY, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_M1_M1, 1));
	}

	return 0;
}

int card_harmattan_efreet(int player, int card, event_t event){
	/* CARD_ID_HARMATTAN_EFREET	2504
	Harmattan Efreet	|2|U|U
	Creature - Efreet 2/2
	Flying
	|1|U|U: Target creature gains flying until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	return vanilla_creature_pumper(player, card, event, MANACOST_XU(1, 2), 0, 0, 0, KEYWORD_FLYING, 0, &td);
}

int card_hivis_of_the_scale(int player, int card, event_t event){
	/* CARD_ID_HIVIS_OF_THE_SCALE	2507
	Hivis of the Scale	|3|R|R
	Legendary Creature - Viashino Shaman 3/4
	You may choose not to untap ~ during your untap step.
	|T: Gain control of target Dragon for as long as you control ~ and ~ remains tapped. */

	check_legend_rule(player, card, event);

	choose_to_untap(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);
	td1.required_subtype = SUBTYPE_DRAGON;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			gain_control_until_source_is_in_play_and_tapped(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
															GCUS_CONTROLLED | GCUS_TAPPED | GCUS_SOURCE_IN_PLAY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0,
									&td1, "Select target Dragon permanent.");
}

int card_illumination(int player, int card, event_t event){
	/* CARD_ID_ILLUMINATION	2511
	Illumination	|W|W
	Instant
	Counter target artifact or enchantment spell. Its controller gains life equal to its converted mana cost. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, &td, 0) ){
			int amount = get_cmc(instance->targets[0].player, instance->targets[0].card);
			gain_life(instance->targets[0].player, amount);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

   return generic_spell(player, card, event, GS_COUNTERSPELL, &td, NULL, 1, NULL);
}

int card_infernal_contract(int player, int card, event_t event){
	/* CARD_ID_INFERNAL_CONTRACT	1501
	Infernal Contract	|B|B|B
	Sorcery
	Draw four cards. You lose half your life, rounded up. */

	if( event == EVENT_CAN_CAST && basic_spell(player, card, event) ){
		return can_pay_life(player, 1);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = (life[player]+1)/2;
		lose_life(player, amount);
		draw_cards(player, 4);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_jolraels_centaur(int player, int card, event_t event){
	/* CARD_ID_JOLRAELS_CENTAUR	2515
	Jolrael's Centaur	|1|G|G
	Creature - Centaur Archer 2/2
	Shroud (This creature can't be the target of spells or abilities.)
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.) */

	flanking(player, card, event);

	return 0;
}

int card_jolt(int player, int card, event_t event){
	/* CARD_ID_JOLT	2516
	Jolt	|2|U
	Instant
	You may tap or untap target artifact, creature, or land.
	Draw a card at the beginning of the next turn's upkeep. */

	if (!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_LAND);
	td.preferred_controller = ANYBODY;
	td.illegal_abilities = 0;

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			twiddle(player, card, 0);
			cantrip(player, card, 1);
		 }
		 kill_card(player, card, KILL_DESTROY);
	}

	int rval = generic_spell(player, card, event, GS_CAN_TARGET, &td, "TWIDDLE", 1, NULL);

	if (event == EVENT_CAST_SPELL && affect_me(player, card) && player == AI && cancel != 1)
		ai_modifier_twiddle(player, card, 0);

	return rval;
}

int card_mangara_s_equity(int player, int card, event_t event){
	/* CARD_ID_MANGARAS_EQUITY	2535
	Mangara's Equity	{1}{W}{W}
	Enchantment
	As this enchantment enters, choose black or red.
	At the beginning of your upkeep, sacrifice this enchantment unless you pay {1}{W}.
	Whenever a creature of the chosen color deals damage to you or a white creature you control, this enchantment deals that much damage to that creature. */

 card_instance_t *instance = get_card_instance(player, card);
 if( event == EVENT_RESOLVE_SPELL ){
  int chosen = do_dialog(player, player, card, -1, -1, " Black\n Red", 0);
  instance->targets[16].player = get_sleighted_color_test(player, card, chosen == 0 ? COLOR_TEST_BLACK : COLOR_TEST_RED);
 }
 upkeep_trigger_ability(player, card, event, player);
 if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
  if( !has_mana_multi(player, MANACOST_XW(1, 1))
    || do_dialog(player, player, card, -1, -1, " Pay 1W\n Sacrifice", 0) != 0 ){
   kill_card(player, card, KILL_SACRIFICE);
  } else{
   charge_mana_multi(player, MANACOST_XW(1, 1));
   if( spell_fizzled == 1 ){ kill_card(player, card, KILL_SACRIFICE); }
  }
 }
 if( event == EVENT_DEAL_DAMAGE && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
  card_instance_t *damage = get_card_instance(affected_card_controller, affected_card);
  if( damage->internal_card_id == damage_card && damage->info_slot > 0
    && (damage->targets[3].player & TYPE_CREATURE) && (damage->initial_color & instance->targets[16].player)
    && damage->damage_target_player == player
    && (damage->damage_target_card == -1 || (in_play(player, damage->damage_target_card)
      && is_what(player, damage->damage_target_card, TYPE_CREATURE)
      && (get_color(player, damage->damage_target_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)))) ){
   int legacy = create_legacy_effect(player, card, mangara_equity_damage);
   card_instance_t *effect = get_card_instance(player, legacy);
   effect->targets[0].player = damage->damage_source_player;
   effect->targets[0].card = damage->damage_source_card;
   effect->targets[1].player = damage->info_slot;
   effect->targets[1].card = get_card_instance(damage->damage_source_player, damage->damage_source_card)->timestamp;
  }
 }
 return global_enchantment(player, card, event);
}

int card_wood2(int player, int card, event_t event){

	if( event == EVENT_CAN_ACTIVATE && can_sacrifice_this_as_cost(player, card)  ){
		return can_produce_mana(player, card);
	}

	if( event == EVENT_ACTIVATE){
		produce_mana(player, COLOR_RED, 1);
		kill_card(player, card, KILL_SACRIFICE);
	}

	if( event == EVENT_COUNT_MANA && can_sacrifice_this_as_cost(player, card) && can_produce_mana(player, card) ){
		declare_mana_available(player, COLOR_RED, 1);
	}

	return 0;
}

int card_jungle_patrol(int player, int card, event_t event){
	/* Jungle Patrol	|3|G
	 * Creature - Human Soldier 3/2
	 * |1|G, |T: Put a 0/1 |Sgreen Wall creature token with defender named Wood onto the battlefield.
	 * Sacrifice a token named Wood: Add |R to your mana pool. */

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a Wood to sacrifice.");
		test.id = CARD_ID_WOOD;
		if( can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test) ){
			declare_mana_available(player, COLOR_RED, 1);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Wood to sacrifice.");
	test.id = CARD_ID_WOOD;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_MANA
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XG(1, 1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XG(1, 1), 0, NULL, NULL),
						can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test) ? 1 : 0
		};
		int choice = CHOICE_TOKEN;
		if( ! abils[1] || (paying_mana() && abils[2]) ){
			choice = CHOICE_MANA;
		}
		instance->info_slot = choice;
		if( ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Create Wood", 			abils[1], 1,
							"Get mana from Wood", 	abils[2], 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_TOKEN ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XG(1, 1), 0, NULL, NULL);
		}

		if( choice == CHOICE_MANA ){
			if( new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
				produce_mana(player, COLOR_RED, 1);
				tapped_for_mana_color = -2;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_TOKEN ){
			generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_WOOD);
		}
	}


	return 0;
}

int card_jungle_wurm(int player, int card, event_t event){
	/* CARD_ID_JUNGLE_WURM	2519
	Jungle Wurm	|3|G|G
	Creature - Wurm 5/5
	Whenever ~ becomes blocked, it gets -1/-1 until end of turn for each creature blocking it beyond the first. */

	if( in_play(player, card) && current_turn == player && ! is_humiliated(player, card, AL_TRIG) && event == EVENT_DECLARE_BLOCKERS){
		int blockers = count_my_blockers(player, card);
		if (blockers > 1){
			int number = -(blockers - 1);
			pump_until_eot(player, card, player, card, number, number);
		}
	}

	return 0;
}

int card_kukemssa_pirates(int player, int card, event_t event){
	/* CARD_ID_KUKEMSSA_PIRATES	2524
	Kukemssa Pirates	|3|U
	Creature - Human Pirate 2/2
	Whenever ~ attacks and isn't blocked, you may gain control of target artifact defending player controls. If you do, ~ assigns no combat damage this turn.*/

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && is_unblocked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allowed_controller =  1-player;
		td.preferred_controller = 1-player;
		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && pick_target(&td, "TARGET_ARTIFACT") ){
			gain_control(player, card, instance->targets[0].player, instance->targets[0].card); // use only if it targets only an opponent's creature
			instance->info_slot = 66;
		}
	}

	card_instance_t* damage;
	if( get_card_instance(player, card)->info_slot == 66 &&
		(damage = combat_damage_being_prevented(event)) &&
		damage->damage_source_player == player && damage->damage_source_card == card )
	{
		prevent_damage(affected_card_controller, affected_card, -1);
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->info_slot = 0;
	}

	return 0;
}

int card_lions_eye_diamond(int player, int card, event_t event){
	/* Lion's Eye Diamond	|0
	 * Artifact
	 * Sacrifice ~, Discard your hand: Add three mana of any one color to your mana pool. Activate this ability only any time you could cast an instant. */

	if (event == EVENT_ACTIVATE){
		get_card_instance(player, card)->mana_color = COLOR_TEST_ANY_COLORED;
		artifact_mana_all_one_color(player, card, event, 3, 1);
		tapped_for_mana_color = -2;
		if (cancel != 1){
			discard_all(player);
		}
		return 0;
	}
	else {
		return artifact_mana_all_one_color(player, card, event, 3, 1);
	}
}

int card_locust_swarm(int player, int card, event_t event){
	/* CARD_ID_LOCUST_SWARM	2530
	Locust Swarm	|3|G
	Creature - Insect 1/1
	Flying
	|G: Regenerate ~.
	|G: Untap ~. Activate this ability only once each turn. */

	if(event == EVENT_CLEANUP){
		get_card_instance(player, card)->targets[2].player = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_REGENERATE = 1,
		CHOICE_UNTAP
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_REGENERATION, MANACOST_G(1), 0, NULL, NULL) ){
			return 99;
		}
		if( generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST_G(1), 0, NULL, NULL) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int choice = CHOICE_UNTAP;
		int result = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_REGENERATION, MANACOST_G(1), 0, NULL, NULL);
		if( result ){
			if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_ONCE_PER_TURN, MANACOST_G(1), 0, NULL, NULL) ){
				choice = DIALOG(player, card, event, DLG_RANDOM,
								"Regenerate", result ? 1 : 0, 15,
								"Untap", 1, 5
								);
			}
			else{
				choice = CHOICE_REGENERATE;
			}
		}

		if( generic_activated_ability(player, card, event, choice == CHOICE_REGENERATE ? GAA_REGENERATION : GAA_ONCE_PER_TURN, MANACOST_G(1), 0, NULL, NULL) ){
			instance->info_slot = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_REGENERATE && can_regenerate(instance->parent_controller, instance->parent_card) ){
			regenerate_target(instance->parent_controller, instance->parent_card);
		}
		if( instance->info_slot == CHOICE_UNTAP ){
			untap_card(instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

int card_lure_of_prey(int player, int card, event_t event){
	/* CARD_ID_LURE_OF_PREY	2531
	Lure of Prey	|2|G|G
	Instant
	Cast ~ only if an opponent cast a creature spell this turn.
	You may put a |Sgreen creature card from your hand onto the battlefield. */

	if( event == EVENT_CAN_CAST && get_stormcreature_count(1-player) ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE,
									get_sleighted_color_text(player, card, "Select a %s creature card.", COLOR_GREEN));
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		this_test.zone = TARGET_ZONE_HAND;
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_malignant_growth(int player, int card, event_t event){
	/* Malignant Growth	|3|G|U
	 * Enchantment
	 * Cumulative upkeep |1
	 * At the beginning of your upkeep, put a growth counter on ~.
	 * At the beginning of each opponent's draw step, that player draws an additional card for each growth counter on ~,
	 *		then ~ deals damage to the player equal to the number of cards he or she drew this way. */

	cumulative_upkeep(player, card, event, MANACOST_X(1));

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY){	// in addition to cumulative upkeep
		add_counter(player, card, player, card, COUNTER_GROWTH);
	}

	if( current_turn != player && event == EVENT_DRAW_PHASE ){
		int growth_counters = count_counters(player, card, COUNTER_GROWTH);
		event_result += growth_counters;
		damage_player(1-player, growth_counters, player, card);
	}

	return global_enchantment(player, card, event);
}

	/* CARD_ID_MARBLE_DIAMOND	2537	plain_mana_producer_tapped()
	Marble Diamond	|2
	Artifact
	~ enters the battlefield tapped.
	|T: Add |W to your mana pool. */

int card_maro(int player, int card, event_t event)
{
  /* Maro	|2|G|G
   * Creature - Elemental 100/100
   * ~'s power and toughness are each equal to the number of cards in your hand. */

  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && player != -1)
	set_characteristic_pt(hand_count[player]);

  return 0;
}

int card_mind_bend(int player, int card, event_t event){
	/* CARD_ID_MIND_BEND	1086
	Mind Bend	|U
	Instant
	Change the text of target permanent by replacing all instances of one color word with another or one basic land type with another.
	(For example, you may change "nonblack creature" to "nongreen creature" or "forestwalk" to "islandwalk." This effect lasts indefinitely.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );
	if( IS_AI(player) ){
		td.illegal_type = TYPE_LAND;
	}

	card_instance_t *instance = get_card_instance( player, card);

	enum{
		CHOICE_SLEIGHT = 1,
		CHOICE_HACK
	};

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = 0;
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);

		int ai_mode[3] = {
							0,
							ai_can_sleight_card(instance->targets[0].player, instance->targets[0].card),
							ai_can_hack_card(instance->targets[0].player, instance->targets[0].card)
		};
		if( ! ai_mode[CHOICE_SLEIGHT] && ! ai_mode[CHOICE_HACK] )
		{
			ai_modifier -= 128;
		}
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Change color word", 	1, ai_mode[CHOICE_SLEIGHT] ? 10 : 1,
							"Change land word", 	1, ai_mode[CHOICE_HACK] ? 10 : 1);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		instance->info_slot = choice;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int t_player = -1;
		int t_card = -1;
		if( valid_target(&td) ){
				t_player = instance->targets[0].player;
				t_card = instance->targets[0].card;
		}
		if( t_player != -1 ){
			int change_mode = instance->info_slot;
			if( change_mode == CHOICE_SLEIGHT ){
				replace_all_instances_of_one_color_word_with_another(player, card, t_player, t_card);
			}
			if( change_mode == CHOICE_HACK ){
				replace_all_instances_of_one_basic_land_type_word_with_another(player, card, t_player, t_card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

static void add_fungus_counters(intptr_t player, intptr_t card, int blocked_controller, int blocked_card)
{
  add_counters(player, card, blocked_controller, blocked_card, COUNTER_FUNGUS, 4);
  gains_doesnt_untap_while_has_a_counter_and_remove_a_counter_at_upkeep(player, card, blocked_controller, blocked_card, COUNTER_FUNGUS);
}
int card_mindbender_spores(int player, int card, event_t event)
{
  /* Mindbender Spores	|2|G
   * Creature - Fungus Wall 0/1
   * Defender
   * Flying
   * Whenever ~ blocks a creature, put four fungus counters on that creature. The creature gains "This creature doesn't untap during your untap step if it has a
   * fungus counter on it" and "At the beginning of your upkeep, remove a fungus counter from this creature." */

  if (event == EVENT_DECLARE_BLOCKERS && blocking(player, card, event))
	for_each_creature_blocked_by_me(player, card, add_fungus_counters, player, card);

  return 0;
}

int card_misers_cage(int player, int card, event_t event){
	/* CARD_ID_MISERS_CAGE	2545
	Misers' Cage	|3
	Artifact
	At the beginning of each opponent's upkeep, if that player has five or more cards in hand, ~ deals 2 damage to him or her. */

	upkeep_trigger_ability(player, card, event, 1-player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( hand_count[1-player] > 4 ){
			damage_player(1-player, 2, player, card);
		}
	}

	return 0;
}

int card_mist_dragon(int player, int card, event_t event){
	/* CARD_ID_MIST_DRAGON	2546
	Mist Dragon	|4|U|U
	Creature - Dragon 4/4
	|0: ~ gains flying. (This effect lasts indefinitely.)
	|0: ~ loses flying. (This effect lasts indefinitely.)
	|3|U|U: ~ phases out. (While it's phased out, it's treated as though it doesn't exist. It phases in before you untap during your next untap step.)*/

	if( get_card_instance(player, card)->targets[1].player == 66 && event == EVENT_ABILITIES && affect_me(player, card) &&
		! is_humiliated(player, card, AL_STATIC) )
	{
		event_result |= KEYWORD_FLYING;
	}


	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	if (event == EVENT_CAN_ACTIVATE){
		return generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
	}

	if (event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION){
		int choice = DIALOG(player, card, event,
							"Gain flying", 1, 2,
							"Lose flying", 1, 1,
							"Phase out", has_mana_for_activated_ability(player, card, MANACOST_XU(3,2)), 3);

		if (event == EVENT_ACTIVATE){
			if (choice == 3)
				charge_mana_for_activated_ability(player, card, MANACOST_XU(3,2));
		} else {	// event == EVENT_RESOLVE_ACTIVATION
			if (!in_play(instance->parent_controller, instance->parent_card)){
				spell_fizzled = 1;
			} else {
				card_instance_t* parent = get_card_instance(player, instance->parent_card);
				switch (choice){
					case 1:	parent->targets[1].player = 66;	break;
					case 2:	parent->targets[1].player = 0;	break;
					case 3:	phase_out(instance->parent_controller, instance->parent_card);	break;
				}
			}
		}
	}

	return 0;
}

	/* CARD_ID_MOSS_DIAMOND	2547	plain_mana_producer_tapped()
	Moss Diamond	|2
	Artifact
	~ enters the battlefield tapped.
	|T: Add |G to your mana pool. */

int card_mountain_valley(int player, int card, event_t event){
	/* Mountain Valley	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T, Sacrifice ~: Search your library for |Ha Mountain or |H2Forest card and put it onto the battlefield. Then shuffle your library. */
	return old_fetch(player, card, event, SUBTYPE_MOUNTAIN, SUBTYPE_FOREST);
}

int card_mtenda_griffin(int player, int card, event_t event){
	/*
	Mtenda Griffin |3|W
	Creature - Griffin 2/2
	Flying
	{W}, {T}: Return ~ to its owner's hand and return target Griffin card from your graveyard to your hand.
			Activate this ability only during your upkeep.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_PERMANENT, "Select a Griffin card.");
	this_test.subtype = SUBTYPE_GRIFFIN;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave(player, card, player, 0);
		if( selected != -1 ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_W(1), 0, NULL, NULL,
															0, &this_test, GS_GRAVE_RECYCLER);
}

int card_mtenda_lion(int player, int card, event_t event)
{
	/* CARD_ID_MTENDA_LION	2551
	Mtenda Lion	|G
	Creature - Cat 2/1
	Whenever ~ attacks, defending player may pay |U. If that player does, prevent all combat damage that would be dealt by ~ this turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_turn == player
	    && !is_humiliated(player, card, AL_STATIC) && has_mana(1-current_turn, COLOR_BLUE, 1) )
	{
		check_abilities_power -= get_power(player, card);
	}
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
	  if( has_mana(1-current_turn, COLOR_BLUE, 1)
	  && do_dialog(1-current_turn, player, card, -1, -1, " Pay U\n Decline", 0) == 0
	  && charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, 1-current_turn, COLOR_BLUE, 1))
		negate_combat_damage_this_turn(player, card, player, card, 0);
	}

	return 0;
}

int card_mystical_tutor(int player, int card, event_t event){
	/* CARD_ID_MYSTICAL_TUTOR	1527
	Mystical Tutor	|U
	Instant
	Search your library for an instant or sorcery card and reveal that card. Shuffle your library, then put the card on top of it. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_natural_balance(int player, int card, event_t event){
	/* CARD_ID_NATURAL_BALANCE	2552
	Natural Balance	|2|G|G
	Sorcery
	Each player who controls six or more lands chooses five lands he or she controls and sacrifices the rest.
	Each player who controls four or fewer lands may search his or her library for up to X basic land cards and put them onto the battlefield,
	  where X is five minus the number of lands he or she controls. Then each player who searched his or her library this way shuffles it. */

	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					int amount = count_subtype(p, TYPE_LAND, -1);
					if( amount > 5 ){
						test_definition_t test;
						new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
						test.qty = amount-5;
						new_sacrifice(player, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test);
					}
					else if( amount < 5 ){
							test_definition_t this_test;
							new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
							this_test.subtype = SUBTYPE_BASIC;
							this_test.qty = 5-amount;
							new_global_tutor(p, p, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
					}
				};
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_null_chamber(int player, int card, event_t event){
	/*
	Null Chamber |3|W
	World Enchantment
	As ~ enters the battlefield, you and an opponent each name a card other than a basic land card.
	The named cards can't be played.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card);
		APNAP(p,{
					int csvid = -1;
					if( IS_AI(p) ){
						test_definition_t test;
						default_test_definition(&test, TYPE_LAND);
						test.type_flag = DOESNT_MATCH;
						csvid = ai_name_a_random_csvid(player, card, 1-p, 0, &test);
					}
					else{
						test_definition_t test;
						new_default_test_definition(&test, TYPE_ANY,
													"Choose a card name other than a basic land card name.");
						test.subtype = SUBTYPE_BASIC;
						test.subtype_flag = DOESNT_MATCH;
						csvid = new_card_from_list(p, 3, &test);
					}
					instance->targets[p].card = csvid;
				}
		);
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance( player, card);
		if( get_id(affected_card_controller, affected_card) == instance->targets[affected_card_controller].card ){
			infinite_casting_cost();
		}
	}

	return global_enchantment(player, card, event);
}

int card_paupers_cage(int player, int card, event_t event){
	/* CARD_ID_PAUPERS_CAGE	2557
	Paupers' Cage	|3
	Artifact
	At the beginning of each opponent's upkeep, if that player has two or fewer cards in hand, ~ deals 2 damage to him or her. */

	upkeep_trigger_ability(player, card, event, 1-player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( hand_count[1-player] < 3 ){
			damage_player(1-player, 2, player, card);
		}
	}

	return 0;
}

int card_pacifism(int player, int card, event_t event)
{
	/* CARD_ID_PACIFISM	968
	Pacifism	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature can't attack or block. */

	// Used externally
	if (event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->damage_target_player >= 0 && instance->damage_target_card >= 0)
		{
			cannot_attack(instance->damage_target_player, instance->damage_target_card, event);
			cannot_block(instance->damage_target_player, instance->damage_target_card, event);
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return disabling_aura(player, card, event);
}

int card_patagia_golem(int player, int card, event_t event){
	/*
	  Patagia Golem |4
	  Artifact Creature - Golem 2/3
	  {3}: ~ gains flying until end of turn.
	*/

	return generic_shade(player, card, event, 0, MANACOST_X(3), 0, 0, KEYWORD_FLYING, 0);
}

int card_pearl_dragon(int player, int card, event_t event){
	/* CARD_ID_PEARL_DRAGON	1670
	Pearl Dragon	|4|W|W
	Creature - Dragon 4/4
	Flying
	|1|W: ~ gets +0/+1 until end of turn. */

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XW(1, 1), 0,1);
}

int card_phyrexian_dreadnought(int player, int card, event_t event){
	/*
	Phyrexian Dreadnought |12
	Artifact Creature - Dreadnought
	Trample
	When ~ enters the battlefield, sacrifice it unless you sacrifice any number of creatures with total power 12 or greater.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

		state_untargettable(player, card, 1);

		int sac_power = 0;
		int sacced[151];
		int sc = 0;
		while( new_can_sacrifice(player, card, player, &test) ){
				int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE, &test);
				if( ! sac ){
					break;
				}
				else{
					sacced[sc] = sac;
					sac_power += get_power(BYTE2(sac), BYTE3(sac));
					sc++;
					if( sac_power >= 12 && IS_AI(player) ){
						break;
					}
				}
		}
		int i;
		for(i=0; i<sc; i++){
			state_untargettable(BYTE2(sacced[i]), BYTE3(sacced[i]), 0);
			kill_card(BYTE2(sacced[i]), BYTE3(sacced[i]), KILL_SACRIFICE);
		}
		if( sac_power < 12 ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_phyrexian_purge(int player, int card, event_t event){
	/*
	Phyrexian Purge |2|B|R
	Sorcery
	Destroy any number of target creatures.
	~ costs 3 life more to cast for each target.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allow_cancel = 2; //"Done" button.

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && can_pay_life(player, 3) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int life_to_pay = 0;
		int t = 0;
		while( can_target(&td) && can_pay_life(player, life_to_pay) ){
				if( new_pick_target(&td, "TARGET_CREATURE", t, 0) ){
					state_untargettable(instance->targets[t].player, instance->targets[t].card, 1);
					t++;
					life_to_pay += 3;
					if( life[player] - life_to_pay < 6 && IS_AI(player) ){
						break;
					}
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<t; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		lose_life(player, life_to_pay);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int k;
		for(k=0; k<instance->number_of_targets; k++){
			if( validate_target(player, card, &td, k) ){
				kill_card( instance->targets[k].player, instance->targets[k].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_phyrexian_tribute(int player, int card, event_t event){
	/*
	Phyrexian Tribute |2|B
	Sorcery
	As an additional cost to cast ~, sacrifice two creatures.
	Destroy target artifact.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		test.qty = 2;
		if( new_can_sacrifice_as_cost(player, card, &test) ){
			return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		int sacced[2] = {-1, -1};
		int i;
		for(i=0; i<2; i++){
			sacced[i] = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		}
		if( sacced[0] == -1 || sacced[1] == -1 ){
			spell_fizzled = 1;
			return 0;
		}
		if( pick_target(&td, "TARGET_ARTIFACT") ){
			for(i=0; i<2; i++){
				state_untargettable(BYTE2(sacced[i]), BYTE3(sacced[i]), 0);
				kill_card(BYTE2(sacced[i]), BYTE3(sacced[i]), KILL_SACRIFICE);
			}
		}
		else{
			for(i=0; i<2; i++){
				if( sacced[i] > -1 ){
					state_untargettable(BYTE2(sacced[i]), BYTE3(sacced[i]), 0);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}


int card_phyrexian_vault(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_VAULT	2561
	Phyrexian Vault	|3
	Artifact
	|2, |T, Sacrifice a creature: Draw a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE, MANACOST_X(2), 0, NULL, NULL);
}

int card_political_trickery(int player, int card, event_t event){
	/* CARD_ID_POLITICAL_TRICKERY	2562
	Political Trickery	|2|U
	Sorcery
	Exchange control of target land you control and target land an opponent controls. (This effect lasts indefinitely.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );
	td.preferred_controller = player;
	td.allowed_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_LAND );
	td1.preferred_controller = 1-player;
	td1.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && can_target(&td1) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( new_pick_target(&td, "Select target land you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td1, "Select target land opponent controls.", 1, 1 | GS_LITERAL_PROMPT);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td1, 1) ){
			exchange_control_of_target_permanents(player, card, instance->targets[0].player, instance->targets[0].card,
													instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_polymorph(int player, int card, event_t event){
	/* CARD_ID_POLYMORPH	2563
	Polymorph	|3|U
	Sorcery
	Destroy target creature. It can't be regenerated. Its controller reveals cards from the top of his or her library until he or she reveals a creature card.
	The player puts that card onto the battlefield, then shuffles all other cards revealed this way into his or her library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			metamorphosis(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE, KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_preferred_selection(int player, int card, event_t event){
	/*
	Preferred Selection |2|G|G
	Enchantment, 2GG (4)
	At the beginning of your upkeep, look at the top two cards of your library. You may sacrifice ~ and pay {2}{G}{G}.
	  If you do, put one of those cards into your hand. If you don't, put one of those cards on the bottom of your library.
	*/
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int amount = MIN(2, count_deck(player));
		if( amount ){
			char msg[100];
			int pos = scnprintf(msg, 100, "Here's the first ");
			if( amount > 1 ){
				pos += scnprintf(msg + pos, 100-pos, "2 cards");
			}
			else{
				pos += scnprintf(msg + pos, 100-pos, "card");
			}
			scnprintf(msg + pos, 100-pos, " of your deck.");
			show_deck(player, deck_ptr[player], amount, msg, 0, str_Done);

			int choice = 2;
			if( has_mana_multi(player, MANACOST_XG(2, 2)) && ! check_special_flags2(player, card, SF2_CANNOT_BE_SACRIFICED) ){
				choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
								"Sac Preferred Selection", 	1, hand_count[player] < 3 ? 10 : 1,
								"Decline", 					1, 5);
			}
			if( choice == 1 ){
				if( charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XG(2, 2)) ){
					test_definition_t test;
					new_default_test_definition(&test, TYPE_ANY, "Select a card to put into your hand.");
					test.create_minideck = amount;
					test.no_shuffle = 1;
					new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
					kill_card(player, card, KILL_SACRIFICE);
				}
			}
			if( choice == 2 ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ANY, "Select a card to put on the bottom of your library.");
				test.create_minideck = amount;
				test.no_shuffle = 1;
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_BOTTOM_OF_DECK, 1, AI_MAX_VALUE, &test);
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_prismatic_boon(int player, int card, event_t event){
	/*
	Prismatic Boon |X|W|U
	Instant
	Choose a color. X target creatures gain protection from the chosen color until end of turn.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		int diff = true_get_updated_casting_cost(player, card, -1, event, -1);
		int max_targ = has_mana(player, COLOR_ANY, 1) - diff;
		int t = 0;
		while( t < max_targ && can_target(&td) ){
				if( new_pick_target(&td, "TARGET_CREATURE", t, 0) ){
					state_untargettable(instance->targets[t].player, instance->targets[t].card, 1);
					t++;
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<t; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		charge_mana(player, COLOR_ANY, t + diff);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int keyword = select_a_protection(player) | KEYWORD_RECALC_SET_COLOR;
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				pump_ability_until_eot(player, card, instance->targets[i].player, instance->targets[i].card, 0, 0, keyword, 0);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_psychic_transfer(int player, int card, event_t event){
	/*
	Psychic Transfer |4|U
	Sorcery
	If the difference between your life total and target player's life total is 5 or less, exchange life totals with that player.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int min_life = life[player];
			int max_life = life[1-player];
			if( life[player] >  life[1-player] ){
				min_life = life[1-player];
				max_life = life[player];
			}
			if( max_life -  min_life <= 5 ){
				exchange_life_totals(player, instance->targets[0].player);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

int card_purgatory(int player, int card, event_t event){
	/* CARD_ID_PURGATORY	2569
	Purgatory	|2|W|B
	Enchantment
	Whenever a nontoken creature is put into your graveyard from the battlefield, exile that card.
	At the beginning of your upkeep, you may pay |4 and 2 life. If you do, return a card exiled with ~ to the battlefield. */

	if(event == EVENT_GRAVEYARD_FROM_PLAY && in_play(affected_card_controller, affected_card) ){
		if( get_owner(affected_card_controller, affected_card) == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
			! is_token(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card) )
		{
			card_instance_t *instance = get_card_instance(player, card);
			card_instance_t *dead = get_card_instance(affected_card_controller, affected_card);
			if( dead->kill_code > 0 && dead->kill_code != KILL_EXILE ){
				if( instance->targets[0].card < 1 ){
					instance->targets[0].card = 1;
				}
				int souls = instance->targets[0].card;
				if( souls < 10 ){
					instance->targets[souls].card = get_original_id(affected_card_controller, affected_card);
					instance->targets[0].card++;
				}
				exiledby_remember(player, card, player, get_original_internal_card_id(affected_card_controller, affected_card), NULL, NULL);
				dead->kill_code = KILL_EXILE;
			}
		}
	}

	if( current_turn == player && trigger_condition == TRIGGER_UPKEEP ){
		if( has_mana(player, COLOR_COLORLESS, 4) && can_pay_life(player, 2) &&
			exiledby_choose(player, card, CARD_ID_PURGATORY, EXBY_FIRST_FOUND, 0, "creature", 1) )
		{
			upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));
		}
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( has_mana(player, COLOR_COLORLESS, 4) && can_pay_life(player, 2) &&
			exiledby_choose(player, card, CARD_ID_PURGATORY, EXBY_FIRST_FOUND, 0, "creature", 1) )
		{
			intptr_t rval = exiledby_choose(player, card, CARD_ID_PURGATORY, EXBY_CHOOSE, 0, "Creature", 1);
			charge_mana(player, COLOR_COLORLESS, 4);
			if( spell_fizzled != -1 ){
				int* loc = (int*)rval;
				if( loc ){
					int *loc2 = exiledby_find(player, card, *loc, NULL, NULL);
					int owner = *loc2 & 0x80000000 ? 1 : 0;
					int iid = *loc2 & ~0x80000000;
					*loc2 = -1;
					if( check_rfg(owner, cards_data[iid].id) ){
						int card_added = add_card_to_hand(player, iid);
						remove_card_from_rfg(owner, cards_data[iid].id);
						put_into_play(player, card_added);
						lose_life(player, 2);
					}
				}
			}
		}
	}

   return global_enchantment(player, card, event);
}

int card_purraj_of_urborg(int player, int card, event_t event){
	/* CARD_ID_PURRAJ_OF_URBORG	2570
	Purraj of Urborg	|3|B|B
	Legendary Creature - Cat Warrior 2/3
	~ has first strike as long as it's attacking.
	Whenever a player casts a |Sblack spell, you may pay |B. If you do, put a +1/+1 counter on ~. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_BLACK, 1) ){
			add_1_1_counter(player, card, player, card);
		}
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && is_attacking(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result |= KEYWORD_FIRST_STRIKE;
	}

	return 0;
}

int card_quirion_elves(int player, int card, event_t event){

	/* Quirion Elves	|1|G
	 * Creature - Elf Druid 1/1
	 * As ~ enters the battlefield, choose a color.
	 * |T: Add |G to your mana pool.
	 * |T: Add one mana of the chosen color to your mana pool. */

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int clr = get_deck_color(player, player);	// best color in deck is non-green? use it.
		if (clr == COLOR_GREEN){
			clr = get_deck_color(-1, player);		// find two best colors and pick the non-green one
			clr &= ~COLOR_TEST_GREEN;
			clr = single_color_test_bit_to_color(clr);
		}
		instance->info_slot = COLOR_TEST_GREEN | (1 << choose_a_color(player, clr));
	}

	return mana_producing_creature_all_one_color(player, card, event, 24, instance->info_slot, 1);
}

int card_rampant_growth(int player, int card, event_t event){
	/*
	  Rampant Growth |1|G
	  Sorcery, 1G (2)
	  Search your library for a basic land card and put that card onto the battlefield tapped. Then shuffle your library.
	*/
	// Used externally
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (64 -(count_subtype(player, TYPE_LAND, -1)*8));
	}

	if( event == EVENT_RESOLVE_SPELL ){
		tutor_basic_land(player, 1, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_rashida_scalebane(int player, int card, event_t event){
	/* CARD_ID_RASHIDA_SCALEBANE	2575
	Rashida Scalebane	|3|W|W
	Legendary Creature - Human Soldier 3/4
	|T: Destroy target attacking or blocking Dragon. It can't be regenerated. You gain life equal to its power. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_DRAGON;
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			gain_life(player, get_power(instance->targets[0].player, instance->targets[0].card));
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0,
									&td, "Select target attacking Dragon creature.");
}

int card_razor_pendulum(int player, int card, event_t event){
	/* CARD_ID_RAZOR_PENDULUM	2577
	Razor Pendulum	|4
	Artifact
	At the beginning of each player's end step, if that player has 5 or less life, ~ deals 2 damage to him or her. */

	if( eot_trigger(player, card, event) ){
		if( life[current_turn] <= 5 ){
			damage_player(current_turn, 2, player, card);
		}
	}

	return 0;
}

int card_reflect_damage(int player, int card, event_t event){
	/* CARD_ID_REFLECT_DAMAGE	2580
	Reflect Damage	|3|R|W
	Instant
	The next time a source of your choice would deal damage this turn, that damage is dealt to that source's controller instead. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *target = get_card_instance(instance->targets[0].player, instance->targets[0].card);
			target->damage_target_player = target->damage_source_player;
			target->damage_target_card = -1;
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_DAMAGE_PREVENTION, &td, "TARGET_DAMAGE", 1, NULL);
}

int card_reign_of_chaos(int player, int card, event_t event)
{
  /* Reign of Chaos	|2|R|R
   * Sorcery
   * Choose one - Destroy target |H2Plains and target |Swhite creature; or destroy target |H2Island and target |Sblue creature. */

  if (!IS_CASTING(player, card, event))
	return 0;

  target_definition_t td_plains;
  default_target_definition(player, card, &td_plains, TYPE_LAND);
  td_plains.required_subtype = SUBTYPE_PLAINS;

  target_definition_t td_white_creature;
  default_target_definition(player, card, &td_white_creature, TYPE_CREATURE);
  td_white_creature.required_color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

  target_definition_t td_island;
  default_target_definition(player, card, &td_island, TYPE_LAND);
  td_island.required_subtype = SUBTYPE_ISLAND;

  target_definition_t td_blue_creature;
  default_target_definition(player, card, &td_blue_creature, TYPE_CREATURE);
  td_blue_creature.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);

  char prompt_w[200], prompt_u[200];
  if (ai_is_speculating == 1 || event != EVENT_CAST_SPELL)
	prompt_w[0] = prompt_u[0] = 0;
  else
	{
	  // Order is important here; get_sleighted_color_text can deal with the escaped %%, but get_hacked_land text can't.
	  strcpy(prompt_w, get_hacked_land_text(player, card, get_sleighted_color_text(player, card, "%%s and %s creature", COLOR_WHITE), SUBTYPE_PLAINS));
	  strcpy(prompt_u, get_hacked_land_text(player, card, get_sleighted_color_text(player, card, "%%s and %s creature", COLOR_BLUE), SUBTYPE_ISLAND));
	}

  enum
  {
	CHOICE_W = 1,
	CHOICE_U
  } choice = DIALOG(player, card, event,
					DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
					prompt_w, can_target(&td_plains) && can_target(&td_white_creature), 1,
					prompt_u, can_target(&td_island) && can_target(&td_blue_creature), 1);

  if (event == EVENT_CAN_CAST)
	return choice;
  else if (choice)
	{
	  target_definition_t *td_land, *td_creature;
	  if (choice == CHOICE_W)
		{
		  td_land = &td_plains;
		  td_creature = &td_white_creature;
		}
	  else
		{
		  td_land = &td_island;
		  td_creature = &td_blue_creature;
		}

	  card_instance_t* instance = get_card_instance(player, card);

	  if (event == EVENT_CAST_SPELL && affect_me(player, card))
		{
		  instance->number_of_targets = 0;
		  if (pick_next_target_noload(td_land, get_hacked_land_text(player, card, "Select target %s.",
																	choice == CHOICE_W ? SUBTYPE_PLAINS : SUBTYPE_ISLAND)))
			pick_next_target_noload(td_creature, get_sleighted_color_text(player, card, "Select target %s creature.",
																		  choice == CHOICE_W ? COLOR_WHITE : COLOR_BLUE));
		}

	  if (event == EVENT_RESOLVE_SPELL)
		{
		  if (validate_target(player, card, td_land, 0))
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		  if (validate_target(player, card, td_creature, 1))
			kill_card(instance->targets[1].player, instance->targets[1].card, KILL_DESTROY);

		  kill_card(player, card, KILL_DESTROY);
		}
	}

  return 0;
}

int card_reparations(int player, int card, event_t event){
	/* CARD_ID_REPARATIONS	2583
	Reparations	|1|W|U
	Enchantment
	Whenever an opponent casts a spell that targets you or a creature you control, you may draw a card. */

	if(trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller &&
	   1-player == trigger_cause_controller )
	{
		int trig = 0;
		int i;
		card_instance_t *target = get_card_instance( trigger_cause_controller, trigger_cause);
		for(i=0; i<target->number_of_targets; i++ ){
			if( target->targets[i].player == player ){
				trig = 1;
				break;
			}
		}

		if( trig ){
			sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_AI(player), TYPE_ANY, NULL, player, card);
		}
	}

	if( event == EVENT_SP_ABILITY ){
		if( player == IS_AI(player) ){
			draw_some_cards_if_you_want(player, card, player, 1);
		}
		else{
			draw_cards(player, 1);
		}
	}
	return global_enchantment(player, card, event);
}

int card_rocky_tar_pit(int player, int card, event_t event){
	/* Rocky Tar Pit	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T, Sacrifice ~: Search your library for |Ha Swamp or |H2Mountain card and put it onto the battlefield. Then shuffle your library. */
	return old_fetch(player, card, event, SUBTYPE_SWAMP, SUBTYPE_MOUNTAIN);
}

int card_reality_ripple(int player, int card, event_t event){
	/* CARD_ID_REALITY_RIPPLE	2578
	Reality Ripple	|1|U
	Instant
	Target artifact, creature, or land phases out. (While it's phased out, it's treated as though it doesn't exist.
	It phases in before its controller untaps during his or her next untap step.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT | TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			phase_out(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature, artifact or land", 1, NULL);
}

int card_sacred_mesa(int player, int card, event_t event){
	/* Sacred Mesa	|2|W
	 * Enchantment
	 * At the beginning of your upkeep, sacrifice ~ unless you sacrifice a Pegasus.
	 * |1|W: Put a 1/1 |Swhite Pegasus creature token with flying onto the battlefield. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a Pegasus to sacrifice.");
		test.subtype = SUBTYPE_PEGASUS;
		int kill = 1;
		if( new_can_sacrifice(player, card, player, &test) ){
			if( new_sacrifice(player, card, player, 0, &test) ){
				kill = 0;
			}
		}
		if( kill == 1 ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_PEGASUS);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XW(1, 1), 0, NULL, NULL);
}

int card_sandbar_crocodile(int player, int card, event_t event){
	/* CARD_ID_SANDBAR_CROCODILE	2592
	Sandbar Crocodile	|4|U
	Creature - Crocodile 6/5
	Phasing (This phases in or out before you untap during each of your untap steps. While it's phased out, it's treated as though it doesn't exist.) */

	return phasing(player, card, event);
}

int card_savage_twister(int player, int card, event_t event){
	/* CARD_ID_SAVAGE_TWISTER	2594
	Savage Twister	|X|R|G
	Sorcery
	~ deals X damage to each creature. */

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		new_damage_all(player, card, ANYBODY, instance->info_slot, NDA_ALL_CREATURES, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_sealed_fate(int player, int card, event_t event){
	/*
	Sealed Fate |X|U|B
	Sorcery
	Look at the top X cards of target opponent's library. Exile one of those cards and put the rest back on top of that player's library
		in any order.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL | GS_CAN_ONLY_TARGET_OPPONENT, &td, "TARGET_OPPONENT", 1, NULL);
		if( spell_fizzled != 1 ){
			int mod = 0;
			if( instance->targets[0].player == 1-player ){
				mod = count_subtype(player, TYPE_LAND, -1) >= 6 ? 48 : -48;
			}
			ai_modifier += mod;
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = get_card_instance(player, card)->info_slot;
			if( amount ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
				test.qty = 1;
				test.no_shuffle = 1;
				reveal_top_cards_of_library_and_choose(player, card, 1-player, amount, 1, TUTOR_RFG, 1, TUTOR_DECK, 0, &test);
				amount--;
				if( amount ){
					rearrange_top_x(instance->targets[0].player, player, amount);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_ONLY_TARGET_OPPONENT, &td, "TARGET_OPPONENT", 1, NULL);
}

int card_seeds_of_innocence(int player, int card, event_t event){
	/* CARD_ID_SEEDS_OF_INNOCENCE	2600
	Seeds of Innocence	|1|G|G
	Sorcery
	Destroy all artifacts. They can't be regenerated. The controller of each of those artifacts gains life equal to its converted mana cost. */

	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					int c;
					int life_to_gain = 0;
					for(c = active_cards_count[p]-1; c > -1; c--){
						if( in_play(p, c) && is_what(p, c, TYPE_ARTIFACT) ){
							life_to_gain += get_cmc(p, c);
							kill_card(p, c, KILL_BURY);
						}
					}
					gain_life(p, life_to_gain);
				}
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_serene_heart(int player, int card, event_t event)
{
	/* CARD_ID_SERENE_HEART	2601
	Serene Heart	|1|G
	Instant
	Destroy all Auras. */

	if (event == EVENT_RESOLVE_SPELL)
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ENCHANTMENT, "");
		test.subtype = SUBTYPE_AURA;
		test.subtype_flag = MATCH;
		new_manipulate_all(player, card, 2, &test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_sewer_rats(int player, int card, event_t event){
	/* CARD_ID_SEWER_RATS	2602
	Sewer Rats	|B
	Creature - Rat 1/1
	|B, Pay 1 life: ~ gets +1/+0 until end of turn. Activate this ability no more than three times each turn. */

	if( event == EVENT_CAN_ACTIVATE ){
		if( get_card_instance(player, card)->info_slot == 3 ){
			return 0;
		}
	}

	if( event == EVENT_ACTIVATE ){
		generic_shade_merge_pt(player, card, event, 1, MANACOST_B(1), 1, 0);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot++;
		}
		return 0;
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->info_slot = 0;
	}

	return generic_shade_merge_pt(player, card, event, 1, MANACOST_B(1), 1, 0);
}

int card_shadow_guildmage(int player, int card, event_t event){
	/* Shadow Guildmage	|B	0x200314e
	 * Creature - Human Wizard 1/1
	 * |U, |T: Put target creature you control on top of its owner's library.
	 * |R, |T: ~ deals 1 damage to any target and 1 damage to you. */
	return mirage_guildmage(player, card, event, COLOR_BLUE, COLOR_RED);
}

int card_shallow_grave(int player, int card, event_t event){
	/* CARD_ID_SHALLOW_GRAVE	2605
	Shallow Grave	|1|B
	Instant
	Return the top creature card of your graveyard to the battlefield. That creature gains haste until end of turn. Exile it at the beginning of the next end step.*/

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (current_turn == player ? (current_phase < PHASE_DECLARE_ATTACKERS ? 48 : -48) :
												(current_phase < PHASE_DECLARE_BLOCKERS ? 48 : -48));
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int count = count_graveyard(player)-1;
		const int *grave = get_grave(player);
		while( count > -1 && grave[count] != -1 ){
				if( cards_data[grave[count]].type & TYPE_CREATURE ){
					reanimate_permanent(player, card, player, count, REANIMATE_HASTE_AND_EXILE_AT_EOT);
					break;
				}
				count--;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_shaper_guildmage(int player, int card, event_t event){
	/* CARD_ID_SHAPER_GUILDMAGE	2606
	Shaper Guildmage	|U
	Creature - Human Wizard 1/1
	|W, |T: Target creature gains first strike until end of turn.
	|B, |T: Target creature gets +1/+0 until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player &&
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_W(1), 0, NULL, NULL) )
	{
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	return mirage_guildmage(player, card, event, COLOR_BLACK, COLOR_WHITE);
}

int card_shauku_endbringer(int player, int card, event_t event){
	/* CARD_ID_SHAUKU_ENDBRINGER	2608
	Shauku, Endbringer	|5|B|B
	Legendary Creature - Vampire 5/5
	Flying
	~ can't attack if there's another creature on the battlefield.
	At the beginning of your upkeep, you lose 3 life.
	|T: Exile target creature and put a +1/+1 counter on ~. */

	check_legend_rule(player, card, event);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		lose_life(player, 3);
	}

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && count_subtype(2, TYPE_CREATURE, -1) >= 2 &&
		! is_humiliated(player, card, AL_STATIC) )
	{
		event_result = 1;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_shimmer(int player, int card, event_t event){
	/* CARD_ID_SHIMMER	2609
	Shimmer	|2|U|U
	Enchantment
	As ~ enters the battlefield, choose a land type.
	Each land of the chosen type has phasing. (It phases in or out before its controller untaps during each of his or her untap steps.
	While it's phased out, it's treated as though it doesn't exist.) */

	if( event == EVENT_RESOLVE_SPELL ){
		// These are all the current land subtypes from rule 205.3i; this card can choose non-basic land types
		int choice = do_dialog(player, player, card, -1, -1,
							   " Forest\n Island\n Mountain\n Plains\n Swamp\n Desert\n Gate\n Lair\n Locus\n Mine\n Power-Plant\n Tower\n Urza's", 0);

		card_instance_t* instance = get_card_instance( player, card );

		instance->info_slot = 1 << choice;
	}

	// Main effect handled directly in untap_phasing.

	return global_enchantment(player, card, event);
}

int card_sidar_jabari(int player, int card, event_t event){
	/* CARD_ID_SIDAR_JABARI	2610
	Sidar Jabari	|3|W
	Legendary Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	Whenever ~ attacks, tap target creature defending player controls. */

	check_legend_rule(player, card, event);

	flanking(player, card, event);

	return card_master_of_diversion(player, card, event);
}

int card_skulking_ghost(int player, int card, event_t event){
	/* CARD_ID_SKULKING_GHOST	2612
	Skulking Ghost	|1|B
	Creature - Spirit 2/1
	Flying
	When ~ becomes the target of a spell or ability, sacrifice it. */

	// Used externally
	if( in_play(player, card) && !is_humiliated(player, card, AL_TRIG) &&
		becomes_target_of_spell_or_effect(player, card, event, player, card, ANYBODY) )
		kill_card(player, card, KILL_SACRIFICE);

	return 0;
}

	/* CARD_ID_SKY_DIAMOND	2613	plain_mana_producer_tapped()
	Sky Diamond	|2
	Artifact
	~ enters the battlefield tapped.
	|T: Add |U to your mana pool. */

int card_soulshriek(int player, int card, event_t event){
	/* CARD_ID_SOULSHRIEK	2617
	Soulshriek	|B
	Instant
	Target creature you control gets +X/+0 until end of turn, where X is the number of creature cards in your graveyard.
	Sacrifice that creature at the beginning of the next end step. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = count_graveyard_by_type(player, TYPE_CREATURE);
			pump_ability_t pump;
			default_pump_ability_definition(player, card, &pump, amount, 0, 0, 0);
			pump.paue_flags = PAUE_END_AT_EOT | PAUE_REMOVE_TARGET_AT_EOT;
			pump.eot_removal_method = KILL_SACRIFICE;
			pump_ability(player, card, instance->targets[0].player, instance->targets[0].card, &pump);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
}

int spatial_binding_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( current_turn == p && upkeep_trigger(player, card, event) && count_upkeeps(p) > 0){
			remove_special_flags(p, c, SF_CANNOT_PHASE_OUT);
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

int card_spatial_binding(int player, int card, event_t event){
	/* CARD_ID_SPATIAL_BINDING	2618
	Spatial Binding	|U|B
	Enchantment
	Pay 1 life: Until your next upkeep, target permanent can't phase out. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			set_special_flags(instance->targets[0].player, instance->targets[0].card, SF_CANNOT_PHASE_OUT);
			create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &spatial_binding_legacy, instance->targets[0].player, instance->targets[0].card);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 1, &td, "TARGET_PERMANENT");
}

int card_spectral_guardian(int player, int card, event_t event){
	/* CARD_ID_SPECTRAL_GUARDIAN	2619
	Spectral Guardian	|2|W|W
	Creature - Spirit 2/3
	As long as ~ is untapped, noncreature artifacts have shroud. (They can't be the targets of spells or abilities.) */

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) &&
			! is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
		{
			event_result |= KEYWORD_SHROUD;
		}
	}

	return 0;
}

int card_spirit_of_the_night(int player, int card, event_t event){
	/* CARD_ID_SPIRIT_OF_THE_NIGHT	1299
	Spirit of the Night	|6|B|B|B
	Legendary Creature - Demon Spirit 6/5
	Flying, trample, haste, protection from |Sblack
	~ has first strike as long as it's attacking. */

	check_legend_rule(player, card, event);

	haste(player, card, event);

	if( event == EVENT_ABILITIES && affect_me(player, card) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_attacking(player, card) ){
			event_result |= KEYWORD_FIRST_STRIKE;
		}
	}

	return 0;
}

int card_stupor(int player, int card, event_t event)
{
  /* Stupor	|2|B
   * Sorcery
   * Target opponent discards a card at random, then discards a card. */

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, 0);
  td.zone = TARGET_ZONE_PLAYERS;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  int t_player = get_card_instance(player, card)->targets[0].player;
		  discard(t_player, DISC_RANDOM, player);
		  discard(t_player, 0, player);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, "TARGET_PLAYER", 1, NULL);
}

int card_subterranean_spirit(int player, int card, event_t event){
	/* CARD_ID_SUBTERRANEAN_SPIRIT	2622
	Subterranean Spirit	|3|R|R
	Creature - Elemental Spirit 3/3
	Protection from |Sred
	|T: ~ deals 1 damage to each creature without flying. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		this_test.keyword_flag = 1;
		new_damage_all(instance->parent_controller, instance->parent_card, ANYBODY, 1, 0, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_sunweb(int player, int card, event_t event){
	/* CARD_ID_SUNWEB	1165
	Sunweb	|3|W
	Creature - Wall 5/6
	Defender (This creature can't attack.)
	Flying
	~ can't block creatures with power 2 or less. */

	if(event == EVENT_BLOCK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( get_power(attacking_card_controller, attacking_card) < 3 ){
			event_result = 1;
		}
	}

	return 0;
}

int card_superior_numbers(int player, int card, event_t event){
	/*
	Superior Numbers |G|G
	Sorcery
	~ deals damage to target creature equal to the number of creatures you control in excess of the number of creatures
		target opponent controls.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = count_subtype(player, TYPE_CREATURE, -1) - count_subtype(1-player, TYPE_CREATURE, -1);
		if( valid_target(&td) && amount > 0 ){
			damage_target0(player, card, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_suqata_firewalker(int player, int card, event_t event){
	/*CARD_ID_SUQATA_FIREWALKER	2624
	Suq'Ata Firewalker	|1|U|U
	Creature - Human Wizard 0/1
	~ can't be the target of |Sred spells or abilities from |Sred sources.
	|T: ~ deals 1 damage to any target.*/

	special_abilities2(player, card, event, SP_KEYWORD2_PROT_MISC);

	if( event == EVENT_PROT_MISC && affect_me(player, card)
			&& BYTE3(event_result) == IPF_TARGET && (get_color(attacking_card_controller, attacking_card) & get_sleighted_color_test(player, card, COLOR_TEST_RED)) ){

		event_result |= 1;
	}

	return card_prodigal_sorcerer(player, card, event);
}

int card_tainted_specter(int player, int card, event_t event){
	/*
	  Tainted Specter English |3|B
	  Creature - Specter 2/2
	  Flying
	  {1}{B}{B}, {T}: Target player discards a card unless he or she puts a card from his or her hand on top of his or her library.
	  If that player discards a card this way, ~ deals 1 damage to each creature and each player.
	  Activate this ability only any time you could cast a sorcery.
	*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			if( hand_count[instance->targets[0].player] > 0 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, "Select a card.");

				test_definition_t this_test2;
				default_test_definition(&this_test2, TYPE_CREATURE);
				this_test2.keyword = KEYWORD_PROT_BLACK;
				this_test2.keyword_flag = DOESNT_MATCH;
				this_test2.toughness = 1;

				int ai_choice = 0;
				if( check_battlefield_for_special_card(player, card, instance->targets[0].player, CBFSC_GET_COUNT, &this_test2) > 1 ){
					ai_choice = 1;
				}
				int selected = new_select_a_card(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				int choice = do_dialog(instance->targets[0].player, instance->targets[0].player, selected, -1, -1,
										" Discard this card\n Put it on top of deck", ai_choice);
				if( choice == 0 ){
					new_discard_card(instance->targets[0].player, selected, player, 0);
					new_damage_all(instance->parent_controller, instance->parent_card, 2, 1, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
				}
				else{
					put_on_top_of_deck(instance->targets[0].player, selected);
				}
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED | GAA_CAN_TARGET, MANACOST_XB(1, 2), 0, &td, "TARGET_PLAYER");
}

int card_taniwha(int player, int card, event_t event){
	/* CARD_ID_TANIWHA	2626
	Taniwha	|3|U|U
	Legendary Creature - Serpent 7/7
	Trample
	Phasing (This phases in or out before you untap during each of your untap steps. While it's phased out, it's treated as though it doesn't exist.)
	At the beginning of your upkeep, all lands you control phase out. (They phase in before you untap during your next untap step.) */

	int ph = phasing(player, card, event);
	if (ph){
		return ph;
	}

	check_legend_rule(player, card, event);

	if( current_turn == player && upkeep_trigger(player, card, event) ){
		int count = active_cards_count[player]-1;
		while( count > -1 ){
				if( in_play(player, count) && is_what(player, count, TYPE_LAND) ){
				   phase_out(player, count);
				}
				count--;
		}
	}

	return 0;
}

int card_teekas_dragon(int player, int card, event_t event){
	/* CARD_ID_TEEKAS_DRAGON	2627
	Teeka's Dragon	|9
	Artifact Creature - Dragon 5/5
	Flying; trample; rampage 4 (Whenever this creature becomes blocked, it gets +4/+4 until end of turn for each creature blocking it beyond the first.) */

	rampage(player, card, event, 4);

	return 0;
}

// teferi's drake --> sandbar crocodile

// teferi's imp --> sandbar crocodile

int card_teferis_isle(int player, int card, event_t event)
{
  /* Teferi's Isle	""
   * Legendary Land
   * Phasing
   * ~ enters the battlefield tapped.
   * |T: Add |U|U to your mana pool. */

  int ph = phasing(player, card, event);
  if (ph && !(is_humiliated(player, card, AL_STATIC)) )
	return ph;

  check_legend_rule(player, card, event);

  if( !(is_humiliated(player, card, AL_TRIG)) )
	comes_into_play_tapped(player, card, event);

  if (event == EVENT_ACTIVATE)
	produce_mana_tapped(player, card, COLOR_BLUE, 2);
  else if (event == EVENT_COUNT_MANA && affect_me(player, card) && CAN_TAP_FOR_MANA(player, card))
	declare_mana_available(player, COLOR_BLUE, 2);
  else
	return mana_producer(player, card, event);

  return 0;
}

int card_telim_tor(int player, int card, event_t event)
{
	/* CARD_ID_TELIMTOR	2632
	Telim'Tor	|4|R
	Legendary Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	Whenever ~ attacks, all attacking creatures with flanking get +1/+1 until end of turn. */

  check_legend_rule(player, card, event);

  flanking(player, card, event);

  // Whenever ~ attacks, all attacking creatures with flanking get +1/+1 until end of turn.
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "");
	  test.keyword = SP_KEYWORD_FLANKING;
	  test.keyword_flag = F0_HAS_SP_KEYWORD;
	  test.state = STATE_ATTACKING;
	  pump_creatures_until_eot(player, card, current_turn, 2, 1,1, 0,0, &test);
	}

  return 0;
}

int card_telim_tors_darts(int player, int card, event_t event){
	/* Telim'Tor's Darts	|2	0x2009e9f
	 * Artifact
	 * |2, |T: ~ deals 1 damage to target player or planeswalker. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_PLAYER_OR_PLANESWALKER");
}

int card_telimtors_edict(int player, int card, event_t event){//in progress - exile target only works for owner part not also controller.
	/* CARD_ID_TELIMTORS_EDICT	2634
	Telim'Tor's Edict	|R
	Instant
	Exile target permanent you own or control.
	Draw a card at the beginning of the next turn's upkeep. */

    if (!IS_GS_EVENT(player, card, event))
	    return 0;

    target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = player | TARGET_PLAYER_OWNER;
	td.preferred_controller = player | TARGET_PLAYER_OWNER;
	td.illegal_abilities = 0;

    if (event == EVENT_RESOLVE_SPELL){
	     if (valid_target(&td)){
		     card_instance_t* inst = get_card_instance(player, card);
		     kill_card(inst->targets[0].player, inst->targets[0].card, KILL_EXILE);
		     cantrip(player, card, 1);
	     }
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target permanent you own or control.", 1, NULL);
}

int thirst_impl(int player, int card, event_t event, int x, int b, int u, int g, int r, int w)
{
  card_instance_t* instance = get_card_instance(player, card);
  int p = instance->damage_target_player, c = instance->damage_target_card;

  if (p >= 0 && c >= 0)
	{
	  // When ~ enters the battlefield, tap enchanted creature.
	  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	  if (event == EVENT_ETB_ABILITY)
		tap_card(p, c);

	  // Enchanted creature doesn't untap during its controller's untap step.
	  does_not_untap(p, c, event);
	}

  // At the beginning of your upkeep, sacrifice ~ unless you pay ...
  basic_upkeep(player, card, event, x, b, u, g, r, w);

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

  // Enchant creature
  return disabling_aura(player, card, event);
}

int card_thirst(int player, int card, event_t event)
{
	/* CARD_ID_THIRST	2635
	Thirst	|2|U
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, tap enchanted creature.
	Enchanted creature doesn't untap during its controller's untap step.
	At the beginning of your upkeep, sacrifice ~ unless you pay |U. */

  return thirst_impl(player, card, event, MANACOST_U(1));
}

int card_tombstone_stairwell(int player, int card, event_t event)
{
  /* Tombstone Stairwell	|2|B|B
   * World Enchantment
   * Cumulative upkeep |1|B
   * At the beginning of each upkeep, if ~ is on the battlefield, each player puts a 2/2 |Sblack Zombie creature token with haste named Tombspawn onto the
   * battlefield for each creature card in his or her graveyard.
   * At the beginning of each end step or when ~ leaves the battlefield, destroy all tokens put onto the battlefield with ~. They can't be regenerated. */

  enchant_world(player, card, event);

  leaves_play(player, card, event, 1, 0);

  if (eot_trigger(player, card, event) || event == EVENT_LEAVES_PLAY_ABILITY)
	{
	  card_instance_t* inst;
	  int p, c;
	  for (p = 0; p <= 1; ++p)
		for (c = 0; c < active_cards_count[p]; ++c)
		  if ((inst = in_play(p, c)) && cards_data[inst->internal_card_id].id == CARD_ID_ZOMBIE
			  && get_special_infos(p, c) == 67 && inst->damage_source_player == player && inst->damage_source_card == card)
			kill_card(p, c, KILL_BURY);
	}

  upkeep_trigger_ability(player, card, event, ANYBODY);
  if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
	{
	  if (current_turn == player)
		cumulative_upkeep(player, card, event, MANACOST_XB(1,1));

	  if (!in_play(player, card))
		return 0;

	  int p;
	  for (p = 0; p <= 1; ++p)
		{
		  int dead = count_graveyard_by_type(p, TYPE_CREATURE);
		  token_generation_t token;
		  default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		  token.t_player = p;
		  token.qty = dead;
		  token.action = TOKEN_ACTION_DONT_COPY_TOKEN_SOURCE;
		  token.s_key_plus = SP_KEYWORD_HASTE;
		  token.special_infos = 67;
		  generate_token(&token);
		}
	}

  return global_enchantment(player, card, event);
}

int card_tranquil_domain(int player, int card, event_t event)
{
    /* Tranquil Domain	|1|G
     * Instant
     * Destroy all non-Aura enchantments. */

	if (event == EVENT_RESOLVE_SPELL){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ENCHANTMENT, "");
		test.subtype = SUBTYPE_AURA;
		test.subtype_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, ANYBODY, &test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_uktabi_faeries(int player, int card, event_t event){
	/* CARD_ID_UKTABI_FAERIE	2641
	Uktabi Faerie	|1|G
	Creature - Faerie 1/1
	Flying
	|3|G, Sacrifice ~: Destroy target artifact. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XG(3, 1), 0, &td, "TARGET_ARTIFACT");
}

int card_uktabi_wildcats(int player, int card, event_t event)
{
  /* Uktabi Wildcats	|4|G
   * Creature - Cat 100/100
   * ~'s power and toughness are each equal to the number of |H1Forests you control.
   * |G, Sacrifice |Ha Forest: Regenerate ~. */

  const char *msg;
  int result;
  test_definition_t test;
  if ((uint32_t)(event - EVENT_POWER) < 2)
  {
    if (((card == affected_card) && (affected_card_controller == player)) && (player != -1))
    {
      result = get_hacked_subtype(player, card, 0x5001);
      result = count_subtype(player, 1, result);
      set_characteristic_pt(result);
    }
  }
  else if ((card != -1) && (((event == EVENT_CAN_ACTIVATE || (event == EVENT_ACTIVATE)) ||
                             ((event == EVENT_RESOLVE_ACTIVATION || (event == EVENT_CLEANUP))))))
  {
    msg = get_hacked_land_text(player, card, "Select a %s to sacrifice", 0x5001);
    new_default_test_definition(&test, 0x47, msg);
    test.subtype = get_hacked_subtype(player, card, 0x5001);
    result = regeneration_with_sacrifice(player, card, event, MANACOST_G(1), &test);
    return result;
  }
  return 0;
}

int card_unerring_sling(int player, int card, event_t event){
	/*
	Unerring Sling |3
	Artifact
	{3}, {T}, Tap an untapped creature you control: ~ deals damage equal to the tapped creature's power to target attacking or blocking creature with flying.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;
	td.required_state = TARGET_STATE_IN_COMBAT;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;
	td1.preferred_controller = player;
	td1.illegal_state = TARGET_STATE_TAPPED;
	td1.illegal_abilities = 0;
    td1.special = TARGET_SPECIAL_NOT_ME;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && can_target(&td1) ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST_X(3)) ){
			int to_tap = -1;
			if( new_pick_target(&td1, "Select an untapped creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
				to_tap = instance->targets[0].player;
				instance->number_of_targets = 0;
				if( new_pick_target(&td, "Select target attacking or blocking creature.", 0, 1 | GS_LITERAL_PROMPT) ){
					tap_card(player, to_tap);
					instance->info_slot = get_power(player, to_tap);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, instance->info_slot);
		}
	}

	return 0;
}

int card_unfulfilled_desires(int player, int card, event_t event){
	/* CARD_ID_UNFULFILLED_DESIRES	2644
	Unfulfilled Desires	|1|U|B
	Enchantment
	|1, Pay 1 life: Draw a card, then discard a card. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
		discard(player, 0, player);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 1, NULL, NULL);
}

int card_vaporous_djinn(int player, int card, event_t event){
	/* CARD_ID_VAPOROUS_DJINN	2648
	Vaporous Djinn	|2|U|U
	Creature - Djinn 3/4
	Flying
	At the beginning of your upkeep, ~ phases out unless you pay |U|U. (While it's phased out, it's treated as though it doesn't exist.
	It phases in before you untap during your next untap step.) */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int go_out = 1;
		if( has_mana(player, COLOR_BLUE, 2) ){
			int choice = do_dialog(player, player, card, -1, -1, " Pay upkeep\n Pass", 0);
			if( choice == 0 ){
				charge_mana(player, COLOR_BLUE, 2);
				if( spell_fizzled != 1 ){
					go_out = 0;
				}
			}
		}
		if( go_out == 1 ){
			phase_out(player, card);
		}
	}

	return 0;
}

int card_ventifact_bottle(int player, int card, event_t event){
	/* Ventifact Bottle	|3
	* Artifact
	* |X|1, |T: Put X charge counters on ~. Activate this ability only any time you could cast a sorcery.
	* At the beginning of your precombat main phase, if ~ has a charge counter on it, tap it and remove all charge counters from it.
	* 		Add |1 to your mana pool for each charge counter removed this way. */

	if( beginning_of_phase(player, card, event, player, card, PHASE_MAIN1) ){
		if ( count_counters(player, card, COUNTER_CHARGE) ){
			produce_mana(player, COLOR_COLORLESS, count_counters(player, card, COUNTER_CHARGE));
			remove_all_counters(player, card, player, card, COUNTER_CHARGE);
			tap_card(player, card);
		}
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_X(1)) ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;
				instance->targets[0].player = x_value;
				ai_modifier += (instance->info_slot * 8);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		add_counters(player, card, instance->parent_controller, instance->parent_card, COUNTER_CHARGE, instance->targets[0].player);
	}

	return 0;
}

static const char* targets_an_enchantment_in_play(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
	card_instance_t *instance = get_card_instance(player, card);
	int i;
	for(i=0; i<instance->number_of_targets; i++){
		if( instance->targets[i].card != -1 && in_play(instance->targets[i].player, instance->targets[i].card) &&
			is_what(instance->targets[i].player, instance->targets[i].card, TYPE_ENCHANTMENT)
		  ){
			return NULL;
		}
	}
	return "must target an enchantment in play.";
}

int card_vigilant_martyr(int player, int card, event_t event){
  /* Sacrifice this creature: Regenerate target creature.
   * {W}{W}, {T}, Sacrifice this creature: Counter target spell that targets an enchantment. */
  if (!IS_GAA_EVENT(event))
    return 0;
  target_definition_t regen_td, counter_td;
  regeneration_target_definition(player, card, &regen_td, TYPE_CREATURE);
  counterspell_target_definition(player, card, &counter_td, TYPE_ANY);
  counter_td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  counter_td.extra = target_predicate_extra(targets_an_enchantment_in_play);
  card_instance_t* instance = get_card_instance(player, card);
  int regen_flags = GAA_SACRIFICE_ME | GAA_CAN_TARGET | regeneration_mode();
  int counter_flags = GAA_SACRIFICE_ME | GAA_SPELL_ON_STACK | GAA_UNTAPPED;
  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE){
    int regen = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, regen_flags,
        MANACOST0, 0, &regen_td, NULL);
    int counter = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, counter_flags,
        MANACOST_W(2), 0, &counter_td, NULL);
    if (event == EVENT_CAN_ACTIVATE)
      return regen || counter ? 99 : 0;
    int choice = regen && regeneration_mode() ? 1 :
        DIALOG(player, card, event, "Regenerate", regen, 1, "Counter a spell", counter, 10);
    if (!choice){
      spell_fizzled = 1;
      return 0;
    }
    instance->number_of_targets = 0;
    instance->info_slot = choice == 1 ? 66 : 67;
    if (choice == 1)
      return generic_activated_ability(player, card, event, regen_flags | GAA_LITERAL_PROMPT,
          MANACOST0, 0, &regen_td, "Select target creature to regenerate.");
    return generic_activated_ability(player, card, event, counter_flags,
        MANACOST_W(2), 0, &counter_td, NULL);
  }
  if (event == EVENT_RESOLVE_ACTIVATION){
    if (instance->info_slot == 66 && valid_target(&regen_td))
      regenerate_or_shield(player, card, instance->targets[0].player, instance->targets[0].card);
    if (instance->info_slot == 67 && counterspell_validate(player, card, &counter_td, 0))
      real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
  }
  return 0;
}

int card_village_elder(int player, int card, event_t event){
	/*
	Village Elder |G
	Creature - Human Druid 1/1
	{G}, {T}, Sacrifice a Forest: Regenerate target creature.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
    card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_DESTROYED;
	if( player == AI ){
		td.special = TARGET_SPECIAL_REGENERATION;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_FOREST));
	test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);

	if( event == EVENT_CAN_ACTIVATE ){
		if( land_can_be_played & LCBP_REGENERATION ){
			if( generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_G(1), 0,
																&td, "TARGET_CREATURE", 0, &test, 0) )
			{
				return 99;
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return regenerate_target( instance->targets[0].player, instance->targets[0].card );
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_G(1), 0,
															&td, "TARGET_CREATURE", 0, &test, 0);
}

int card_vitalizing_cascade(int player, int card, event_t event)
{
    // 0x120282f

    /* Vitalizing Cascade	|X|G|W
     * Instant
     * You gain X plus 3 life. */

	if (event == EVENT_RESOLVE_SPELL)
	{
		gain_life(player, get_card_instance(player, card)->info_slot + 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

// cat token --> rhino token

int card_waiting_in_the_weeds(int player, int card, event_t event){
	/* Waiting in the Weeds	|1|G|G
	 * Sorcery
	 * Each player puts a 1/1 |Sgreen Cat creature token onto the battlefield for each untapped |H2Forest he or she controls. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "");
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		this_test.state = STATE_TAPPED;
		this_test.state_flag = DOESNT_MATCH;

		APNAP(p,{
					token_generation_t token;
					default_token_definition(player, card, CARD_ID_CAT, &token);
					token.qty = check_battlefield_for_special_card(player, card, p, CBFSC_GET_COUNT, &this_test);
					token.t_player = p;
					token.pow = token.tou = 1;
					token.color_forced = COLOR_TEST_GREEN;
					generate_token(&token);
				}
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static const char* woc_is_blocking_him(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(targeting_card, card))
	return NULL;
  else
	return "must be blocked by Wall of Corpses";
}

int card_wall_of_corpses(int player, int card, event_t event){
  /* Wall of Corpses |1|B
   * Creature — Wall 0/2
   * Defender (This creature can't attack.)
   * {B}, Sacrifice Wall of Corpses: Destroy target creature Wall of Corpses is blocking. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = td1.preferred_controller = 1-player;
	if (event != EVENT_RESOLVE_ACTIVATION){
		td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td1.extra = target_predicate_extra(woc_is_blocking_him);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT | GAA_SACRIFICE_ME, MANACOST_B(1), 0,
									&td1, "Select target creature blocked by Wall of Corpses");
}

int card_wall_of_resistance(int player, int card, event_t event){

	/* Wall of Resistance	|1|W
	 * Creature - Wall 0/3
	 * Defender
	 * Flying
	 * At the beginning of each end step, if ~ was dealt damage this turn, put a +0/+1 counter on it. */

	if( get_card_instance(player, card)->info_slot != 66 && !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) ){
		get_card_instance(player, card)->info_slot = 66;
	}

	if( get_card_instance(player, card)->info_slot == 66 && eot_trigger(player, card, event) ){
		add_counter(player, card, player, card, COUNTER_P0_P1);
		get_card_instance(player, card)->info_slot = 0;
	}

	return 0;
}

int card_wall_of_roots(int player, int card, event_t event){

	/* Wall of Roots	|1|G
	 * Creature - Plant Wall 0/5
	 * Defender
	 * Put a -0/-1 counter on ~: Add |G to your mana pool. Activate this ability only once each turn. */

	if( event == EVENT_CAN_ACTIVATE ){
		return get_card_instance(player, card)->info_slot != 1 && can_produce_mana(player, card);
	}

	if(event == EVENT_ACTIVATE ){
		get_card_instance(player, card)->info_slot = 1;
		add_counter(player, card, player, card, COUNTER_M0_M1);
		produce_mana(player, COLOR_GREEN, 1);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && get_card_instance(player, card)->info_slot != 1 &&
		can_produce_mana(player, card) )
	{
		declare_mana_available(player, COLOR_GREEN, 1);
	}
	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->info_slot = 0;
	}

	return 0;
}

int card_warping_wurm(int player, int card, event_t event){
	/* CARD_ID_WARPING_WURM	2658
	Warping Wurm	|2|G|U
	Creature - Wurm 1/1
	Phasing (This phases in or out before you untap during each of your untap steps. While it's phased out, it's treated as though it doesn't exist.)
	At the beginning of your upkeep, ~ phases out unless you pay |2|G|U.
	When ~ phases in, put a +1/+1 counter on it. */

	int ph = phasing(player, card, event);
	if (ph){
		return ph;
	}


	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int go_out = 1;
		if( has_mana_multi(player, MANACOST_XUG(2, 1, 1)) ){
			int choice = do_dialog(player, player, card, -1, -1, " Pay upkeep\n Pass", 0);
			if( choice == 0 ){
				charge_mana_multi(player, MANACOST_XUG(2, 1, 1));
				if( spell_fizzled != 1 ){
					go_out = 0;
				}
			}
		}
		if( go_out == 1 ){
			phase_out(player, card);
		}
	}

	return 0;
}

int card_wildfire_emissary(int player, int card, event_t event)
{
  // 0x120240e

  /* Wildfire Emissary	|3|R
   * Creature - Efreet 2/4
   * Protection from |Swhite
   * |1|R: ~ gets +1/+0 until end of turn. */
  return generic_shade_merge_pt(player, card, event, 0, MANACOST_XR(1,1), 1,0);
}

int card_withering_boon(int player, int card, event_t event){
	/* CARD_ID_WITHERING_BOON	2662
	Withering Boon	|1|B
	Instant
	As an additional cost to cast ~, pay 3 life.
	Counter target creature spell. */

	if( event == EVENT_CAN_CAST){
		int result = card_remove_soul(player, card, event);
		if( result ){
			if( can_pay_life_as_cost_for_spells_or_activated_abilities(player, 3) ){
				return result;
			}
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_remove_soul(player, card, event);
		if( spell_fizzled != 1 ){
			lose_life(player, 3);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		 return card_remove_soul(player, card, event);
	}

	return 0;
}

int card_yare(int player, int card, event_t event)
{
	/* CARD_ID_YARE	2663
	Yare	|2|W
	Instant
	Target creature defending player controls gets +3/+0 until end of turn. That creature can block up to two additional creatures this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.allowed_controller = 1 - current_turn;
  td.preferred_controller = player;

  if (event == EVENT_CAN_CAST && current_phase > PHASE_MAIN1 && current_phase < PHASE_MAIN2)
	return can_target(&td);	// Unclear if "defending player controls" means this must be cast during combat.  I'm going to ignore it.

  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  if (pick_target(&td, "TARGET_CREATURE")
		  && player == AI && instance->targets[0].player != AI)
		ai_modifier -= 48;
	}

  if (event == EVENT_RESOLVE_SPELL )
	{
	  if( valid_target(&td) )
		{
		  int legacy = pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 0, 0, 0);
		  get_card_instance(player, legacy)->targets[5].player = 2;
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_zhalfirin_commander(int player, int card, event_t event){
	/* CARD_ID_ZHALFIRIN_COMMANDER	2665
	Zhalfirin Commander	|2|W
	Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|1|W|W: Target Knight creature gets +1/+1 until end of turn. */

	flanking(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;
	td1.preferred_controller = player;
	td1.required_subtype = SUBTYPE_KNIGHT;
	td1.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 1);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XW(1, 2), 0,
									&td1, "Select target Knight creature.");
}

int card_zhalfirin_knight(int player, int card, event_t event){
	/* CARD_ID_ZHALFIRIN_KNIGHT	2666
	Zhalfirin Knight	|2|W
	Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|W|W: ~ gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_W(2), 0, NULL, NULL) )
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;

	return generic_mirage_knight(player, card, event, COLOR_WHITE);
}

int card_zirilan_of_the_claw(int player, int card, event_t event){
	/* CARD_ID_ZIRILAN_OF_THE_CLAW	2667
	Zirilan of the Claw	|3|R|R
	Legendary Creature - Viashino Shaman 3/4
	|1|R|R, |T: Search your library for a Dragon permanent card and put that card onto the battlefield. Then shuffle your library.
	That Dragon gains haste until end of turn. Exile it at the beginning of the next end step. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a Dragon creature.");
	this_test.subtype = SUBTYPE_DRAGON;

	card_instance_t *instance = get_card_instance( player, card );

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
		parent->targets[2].card = 2+result;
		if( result > -1 ){
			create_targetted_legacy_effect(player, card, &haste_and_remove_eot, player, result);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DECK_SEARCHER, MANACOST_XR(1, 2), 0, NULL, NULL);
}

int card_zuberi_golden_feather(int player, int card, event_t event){
	/* CARD_ID_ZUBERI_GOLDEN_FEATHER	1677
	Zuberi, Golden Feather	|4|W
	Legendary Creature - Griffin 3/3
	Flying
	Other Griffin creatures get +1/+1. */

	check_legend_rule(player, card, event);
	return boost_creature_type(player, card, event, SUBTYPE_GRIFFIN, 1, 1, 0, 0);
}

// Be carefull not checked for reprints follows the uncoded card list from manalink.csv

int card_agility(int player, int card, event_t event){
	/* CARD_ID_AGILITY	2390
	Agility	|1|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and has flanking. (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.) */

  return generic_aura(player, card, event, player, 1, 1, 0, SP_KEYWORD_FLANKING, 0,0,0);
}

int card_alarum(int player, int card, event_t event){
	/* CARD_ID_ALARUM	2391
	Alarum	|1|W
	Instant
	Untap target nonattacking creature. It gets +1/+3 until end of turn. */

	if( event == EVENT_CHECK_PUMP ){
		if( current_turn != player || (current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS) )
		return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 3, 0, 0);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_ATTACKING;

	if (event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
		     card_instance_t *instance = get_card_instance(player, card);
		     untap_card(instance->targets[0].player, instance->targets[0].card);
			 pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 1, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target non-attacking creature.", 1, NULL);
}

int card_ancestral_memories(int player, int card, event_t event){
	/* CARD_ID_ANCESTRAL_MEMORIES	2395
	Ancestral Memories	|2|U|U|U
	Sorcery
	Look at the top seven cards of your library. Put two of them into your hand and the rest into your graveyard. */

	if( event == EVENT_RESOLVE_SPELL ){
		int to_look = MIN(count_deck(player), 7);
		if( to_look ){
			int amount = MIN(2, to_look);

			while( amount && to_look ){
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_ANY, "Select a card to add to your hand");
					this_test.create_minideck = to_look;
					this_test.no_shuffle = 1;
					new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
					amount--;
					to_look--;
			}
			if( to_look-amount > 0 ){
				mill(player, to_look-amount);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_armor_of_thorns(int player, int card, event_t event){
	/* CARD_ID_ARMOR_OF_THORNS	2396
	Armor of Thorns	|1|G
	Enchantment - Aura
	You may cast ~ as though it had flash. If you cast it any time a sorcery couldn't have been cast, the controller of the permanent it becomes sacrifices it
	 at the beginning of the next cleanup step.
	Enchant non|Sblack creature
	Enchanted creature gets +2/+2. */

	if( event == EVENT_MODIFY_COST ){
		if( ! can_sorcery_be_played(player, event) ){
			infinite_casting_cost();
		}
	}

	if( event == EVENT_SHOULD_AI_PLAY ){
		return should_ai_play(player, card);
	}

	if( event == EVENT_CAN_CAST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		return basic_spell(player, card, event) && can_target(&td);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! can_sorcery_be_played(player, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			instance->targets[3].player = 141;
			instance->targets[3].card = current_turn;
			if( current_phase == PHASE_DISCARD ){
				instance->targets[3].card = 1-current_turn;
			}
		}
	}

	if( get_card_instance(player, card)->targets[3].player == 141 && get_card_instance(player, card)->targets[3].card == current_turn &&
		current_phase == PHASE_CLEANUP )
	{
		kill_card(player, card, KILL_SACRIFICE);
	}

	if( !IS_AURA_EVENT(player, card, event) )
		return 0;

	attached_gets_pt(player, card, event, 2, 2);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color |= get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	return aura(player, card, event, &td, "CALL_TO_SERVE");
}

int card_azimaet_drake(int player, int card, event_t event){
	/* CARD_ID_AZIMAET_DRAKE	2400
	Azimaet Drake	|2|U
	Creature - Drake 1/3
	Flying
	|U: ~ gets +1/+0 until end of turn. Activate this ability only once each turn.

	CARD_ID_DRAKE_HATCHLING	4456
	Drake Hatchling	|2|U
	Creature - Drake 1/3
	Flying
	|U: ~ gets +1/+0 until end of turn. Activate this ability only once each turn. */

	if(event == EVENT_POW_BOOST ){
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_ONCE_PER_TURN, MANACOST_U(1), 0, NULL, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return generic_shade(player, card, event, 0, MANACOST_R(1), 1, 0, 0, 0);
	}

	return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST_U(1), 0, NULL, NULL);
}

static const char* is_blocking_kod(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(card, targeting_card))
	return NULL;
  else
	return "must be blocking Barbed-Back Wurm";
}

int card_barbed_back_wurm(int player, int card, event_t event){
	/* CARD_ID_BARBED_BACK_WURM	2403
	Barbed-Back Wurm	|4|B
	Creature - Wurm 4/3
	|B: Target |Sgreen creature blocking ~ gets -1/-1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller =  1-player;
	td2.preferred_controller = 1-player;
	td2.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
	td2.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td2.extra = target_predicate_extra(is_blocking_kod);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, -1, -1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_B(1), 0,
									 &td2, get_sleighted_color_text(player, card, "Select target %s creature blocking Barbed-Back Wurm.", COLOR_GREEN));
}

static int fx_barreling_attack(int player, int card, event_t event)
{
  card_instance_t* inst = get_card_instance(player, card);

  if( event == EVENT_DECLARE_BLOCKERS && is_attacking(inst->damage_target_player, inst->damage_target_card) &&
      !is_unblocked(inst->damage_target_player, inst->damage_target_card) && ! is_humiliated(inst->damage_target_player, inst->damage_target_card, AL_TRIG) )
    {
	  pump_when_blocked(inst->damage_target_player, inst->damage_target_card, event, 1, 1,0); // multi blocking?
	}

  if (event == EVENT_CLEANUP)
	kill_card(player, card, KILL_EXILE);

  return 0;
}

int card_barreling_attack(int player, int card, event_t event){
	/* CARD_ID_BARRELING_ATTACK	2404
	Barreling Attack	|2|R|R
	Instant
	Target creature gains trample until end of turn. When that creature becomes blocked this turn, it gets +1/+1 until end of turn for each creature blocking it. */

  if (event == EVENT_RESOLVE_SPELL)
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE);
	  td.preferred_controller = player;

	  if (valid_target(&td))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  create_targetted_legacy_effect(player, card, &fx_barreling_attack, inst->targets[0].player, inst->targets[0].card);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return vanilla_instant_pump(player, card, event, ANYBODY, player, 0, 0, KEYWORD_TRAMPLE,0);
}

int card_binding_agony(int player, int card, event_t event){
	/* CARD_ID_BINDING_AGONY	2410
	Binding Agony	|1|B
	Enchantment - Aura
	Enchant creature
	Whenever enchanted creature is dealt damage, ~ deals that much damage to that creature's controller. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_card != -1 && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( event == EVENT_DEAL_DAMAGE ){
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
			if( damage->internal_card_id == damage_card ){
				if( damage->damage_target_card == c && damage->damage_target_player == p ){
					int good = 0;
					if( damage->info_slot > 0 ){
						good = damage->info_slot;
					}
					else{
						card_instance_t *trg = get_card_instance(damage->damage_source_player, damage->damage_source_card);
						if( trg->targets[16].player > 0 ){
							good = trg->targets[16].player;
						}
					}
					instance->info_slot+=good;
				}
			}
		}

		if( instance->info_slot > 0 && trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) &&
			reason_for_trigger_controller == player )
		{
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
				damage_player(trigger_cause_controller, instance->info_slot, player, card);
				instance->info_slot = 0;
			}
		}

	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return vanilla_aura(player, card, event, 1-player);
}

int card_blighted_shaman(int player, int card, event_t event){
	/* CARD_ID_BLIGHTED_SHAMAN	2411
	Blighted Shaman	|1|B
	Creature - Human Cleric Shaman 1/1
	|T, Sacrifice |Ha Swamp: Target creature gets +1/+1 until end of turn.
	|T, Sacrifice a creature: Target creature gets +2/+2 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_SWAMP));
	this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	enum{
		CHOICE_SAC_SW = 1,
		CHOICE_SAC_CR
	};
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( new_can_sacrifice_as_cost(player, card, &this_test) ){
		    return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}
		if( player == HUMAN ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}
		else{
			if( count_subtype(player, TYPE_CREATURE, -1) > 1 ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
			}
		}
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			instance->number_of_targets = instance->info_slot = 0;
			int ab1 = new_can_sacrifice_as_cost(player, card, &this_test) &&
					  generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
			int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE, MANACOST0, 0, &td, NULL);

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1,
								"Sac Swamp target gets +1/+1", ab1, 1,
								"Sac crit target gets +2/+2", ab2, 1);

			instance->info_slot = choice;
			if( choice == CHOICE_SAC_SW){
				int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &this_test);
				if (!sac){
					cancel = 1;
					return 0;
				}
				instance->number_of_targets = 0;
				if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE") ){
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
					instance->number_of_targets = 1;
				}
				else{
					state_untargettable(BYTE2(sac), BYTE3(sac), 0);
				}
			}
			if( choice == CHOICE_SAC_CR ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE, MANACOST0, 0, &td, "TARGET_CREATURE");
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC_SW && valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 1);
		}
		if( instance->info_slot == CHOICE_SAC_CR && valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 2, 2);
		}
	}

	return 0;
}

static int effect_blind_fury(int player, int card, event_t event){
	card_instance_t* damage = combat_damage_being_dealt(event);
	if( damage && damage->damage_source_card >= 0){
		if( is_what(damage->damage_source_player, damage->damage_source_card, TYPE_CREATURE) &&
			is_what(damage->damage_target_player, damage->damage_target_card, TYPE_CREATURE) )
		{
			damage->info_slot *= 2;
		}
	}
	if (event == EVENT_CLEANUP){
		 kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_blind_fury(int player, int card, event_t event){
	/* CARD_ID_BLIND_FURY	2412
	Blind Fury	|2|R|R
	Instant
	All creatures lose trample until end of turn. If a creature would deal combat damage to a creature this turn, it deals double that damage to that creature instead. */

	if( event == EVENT_RESOLVE_SPELL ){
		 alternate_legacy_text(1, player, negate_ability_until_eot(player, card, ANYBODY, -1, KEYWORD_TRAMPLE));
		 alternate_legacy_text(2, player, create_legacy_effect(player, card, &effect_blind_fury));
		 kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_blinding_light(int player, int card, event_t event){
	/* CARD_ID_BLINDING_LIGHT	2413
	Blinding Light	|2|W
	Sorcery
	Tap all non|Swhite creatures. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		this_test.color_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_TAP);

	    kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_breathstealer(int player, int card, event_t event){
	/* CARD_ID_BREATHSTEALER	2417
	Breathstealer	|2|B
	Creature - Nightstalker 2/2
	|B: ~ gets +1/-1 until end of turn. */

	if (event == EVENT_POW_BOOST ){
		if( has_mana(player, COLOR_BLACK, 1) ){
			event_result+=1;
		}
	}

	if (event == EVENT_TOU_BOOST ){
		if( has_mana(player, COLOR_BLACK, 1) ){
			event_result-=1;
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 1, -1);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL);
}

int card_brushwagg(int player, int card, event_t event){
	/* CARD_ID_BRUSHWAGG	2418
	Brushwagg	|1|G|G
	Creature - Brushwagg 3/2
	Whenever ~ blocks or becomes blocked, it gets -2/+2 until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) ){
		check_abilities_power -= 2;
		check_abilities_toughness += 2;
	}

	if( event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG)){
		card_instance_t *instance = get_card_instance(player, card);
	   if( (instance->state & STATE_ATTACKING) && ! is_unblocked(player, card) ){
		  pump_until_eot(player, card, player, card, -2, 2);
	   }
	   else if( current_turn != player && blocking(player, card, event) ){
			   pump_until_eot(player, card, player, card, -2, 2);
	   }
	}
	return 0;
}

int card_builders_bane(int player, int card, event_t event){
	/* CARD_ID_BUILDERS_BANE	2419
	Builder's Bane	|X|X|R
	Sorcery
	Destroy X target artifacts. ~ deals damage to each player equal to the number of artifacts they controlled that were put into a graveyard this way. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allow_cancel = 0;
	if( player == AI ){
		td.illegal_abilities = get_protections_from(player, card);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(not_indestructible);
  }
  card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		if( event == EVENT_CHANGE_TARGET ){
			if( check_special_flags2(player, card, SF2_SPELLSKITE) ){
				int t_array[instance->number_of_targets];
				int tac = 0;
				int i;
				for(i=0; i<instance->number_of_targets; i++){
					if( instance->targets[i].card != -1 ){
						t_array[tac] = get_card_instance(instance->targets[i].player, instance->targets[i].card)->internal_card_id;
						tac++;
					}
					else{
						if( instance->targets[i].player == player ){
							t_array[tac] = get_internal_card_id_from_csv_id(CARD_ID_RULES_ENGINE);
							tac++;
						}
						else{
							t_array[tac] = get_internal_card_id_from_csv_id(CARD_ID_DEADBOX);
							tac++;
						}
					}
				}
				return show_deck( player, t_array, tac, " Select the target to change (Rules Engine = you, Deadbox = opponent)", 0, str_Done );
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td.allow_cancel = 0;
			td.who_chooses = attacking_card_controller;
		}
		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			instance->info_slot = 0;
			if( player == HUMAN ){
				int result = x_value;
				set_x_for_x_spells(player, card, event, result);
			}
			else{
				int mana_to_charge = target_available(1-player, card, &td)*2;
				while( ! has_mana(player, COLOR_ANY, mana_to_charge) ){
						mana_to_charge -= 2;
				}
				if( mana_to_charge == 0 ){
					ai_modifier-=50;
				}
				charge_mana(player, COLOR_ANY, mana_to_charge);
				if( spell_fizzled != 1 ){
					set_x_for_x_spells(player, card, event, mana_to_charge);
				}
			}
		}
		int max_targets = MIN((instance->info_slot/2), target_available(-1, card, &td));
		pick_up_to_n_targets(&td, "TARGET_ARTIFACT", max_targets);

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if (event == EVENT_RESOLVE_SPELL){
		int i;
		for (i = 0; i < (instance->number_of_targets); ++i){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
				int kill_code = get_card_instance(instance->targets[i].player, instance->targets[i].card)->kill_code/2;
				APNAP(p,{
						  if( instance->targets[i].player == p ){
							  lose_life(p, kill_code);
						  }
				}; );
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_chaos_charm(int player, int card, event_t event){
	/* CARD_ID_CHAOS_CHARM	2427
	Chaos Charm	|R
	Instant
	Choose one -
	* Destroy target Wall.
	* ~ deals 1 damage to target creature.
	* Target creature gains haste until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
    default_target_definition(player, card, &td, TYPE_PERMANENT);
    td.required_subtype = SUBTYPE_WALL;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = ANYBODY;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	enum
	{
		CHOICE_WALL = 1,
		CHOICE_DAMAGE,
		CHOICE_HASTE
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
			return 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[4] = {
							0,
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td2, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL)
			};
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Destroy Wall.", abils[1], 5,
								"Deal 1 damage.", abils[2], current_phase >= PHASE_AFTER_BLOCKING ? 10 : 1,
								"Give Haste.", abils[3], current_turn == player && current_phase == PHASE_MAIN1 ? 10 : 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_WALL ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target Wall to destroy.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_DAMAGE ){
			generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td2, "Select target creature to deal 1 damage.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_HASTE ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td3, "Select target creature to give haste.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;
		switch (choice)
		{
			case CHOICE_WALL:
			{
				if( valid_target(&td) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				}
				break;
			}

			case CHOICE_DAMAGE:
			{
				if( valid_target(&td2) ){
					damage_creature(instance->targets[0].player, instance->targets[0].card, 1, player, card);
				}
				break;
			}

			case CHOICE_HASTE:
			{
				if( valid_target(&td3) ){
					pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_HASTE);
				}
				break;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_cinder_cloud(int player, int card, event_t event){
	/* CARD_ID_CINDER_CLOUD	2432
	Cinder Cloud	|3|R|R
	Instant
	Destroy target creature. If a |Swhite creature dies this way, ~ deals damage to that creature's controller equal to the creature's power. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			int kill_code = get_card_instance(instance->targets[0].player, instance->targets[0].card)->kill_code;
			if( kill_code > 0 ){
				if( get_color(instance->targets[0].player, instance->targets[0].card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE) ){
					damage_player(instance->targets[0].player, get_power(instance->targets[0].player, instance->targets[0].card), player, card);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
   }

   return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature to destroy.", 1, NULL);
}

int card_cloak_of_invisibility(int player, int card, event_t event){
	/* CARD_ID_CLOAK_OF_INVISIBILITY	2435
	Cloak of Invisibility	|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature has phasing and can't be blocked except by Walls.
	 (It phases in or out before its controller untaps during each of their untap steps. While it's phased out, it's treated as though it doesn't exist.) */

    if(event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t* instance = get_card_instance(player, card);
		if( attacking_card_controller == instance->damage_target_player && attacking_card == instance->damage_target_card &&
			! has_subtype(affected_card_controller, affected_card, SUBTYPE_WALL) && in_play(player, card) )
		{
			event_result = 1;
		}
	}

    if( IS_AURA_EVENT(player, card, event) ){
		return vanilla_aura(player, card, event, player);
	}

	if (event == EVENT_PHASING){
		card_instance_t *instance = get_card_instance(player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		return current_turn == t_player ? phasing(t_player, t_card, event) : 0;
	}

	return 0;
}

int card_consuming_ferocity(int player, int card, event_t event){
	/* CARD_ID_CONSUMING_FEROCITY	2436
	Consuming Ferocity	|1|R
	Enchantment - Aura
	Enchant non-Wall creature
	Enchanted creature gets +1/+0.
	At the beginning of your upkeep, put a +1/+0 counter on enchanted creature. If that creature has three or more +1/+0 counters on it,
	 it deals damage equal to its power to its controller, then destroy that creature and it can't be regenerated. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance( player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		upkeep_trigger_ability(player, card, event, player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			add_counter(player, card, t_player, t_card, COUNTER_P1_P0);

			if( count_counters(t_player, t_card, COUNTER_P1_P0) > 2){
				damage_player(t_player, get_power(t_player, t_card), t_player, t_card);
				kill_card(t_player, t_card, KILL_BURY);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}
	attached_gets_pt(player, card, event, 1, 0);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_subtype = SUBTYPE_WALL;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

	return aura(player, card, event, &td, "CONSUMING_FEROCITY");
}

int card_coral_fighters(int player, int card, event_t event){
	/* CARD_ID_CORAL_FIGHTERS	2437
	Coral Fighters	|1|U
	Creature - Merfolk Soldier 1/1
	Whenever ~ attacks and isn't blocked, look at the top card of defending player's library. You may put that card on the bottom of that player's library. */

	if( event == EVENT_DECLARE_BLOCKERS ){
		if( is_unblocked(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
			show_deck(player, deck_ptr[1-current_turn], 1, "Coral Fighters Reveals...", 0, str_Done);
			int ai_choice = 1;
			if( is_what(-1, deck_ptr[1-current_turn][0], TYPE_LAND) && count_subtype(1-player, TYPE_LAND, -1) > 4 ){
				ai_choice = 0;
			}
			if( do_dialog(player, player, card, -1, -1, " Top\n Bottom", ai_choice) == 1 ){
				put_top_card_of_deck_to_bottom(1-current_turn);
			}
		}
	}
	return 0;
}

int card_crimson_roc(int player, int card, event_t event){// EVENT_CHECK_ABILITIES not working - in progress AI
	/* CARD_ID_CRIMSON_ROC	2440
	Crimson Roc	|4|R
	Creature - Bird 2/2
	Flying
	Whenever ~ blocks a creature without flying, ~ gets +1/+0 and gains first strike until end of turn. */

	/* if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_turn != player  ){
		int count = 0;
		while( count < active_cards_count[1-player] ){
				if( in_play(1-player, count) && is_what(1-player, count, TYPE_CREATURE) ){
					if( !check_for_ability(1-player, count, KEYWORD_FLYING) && is_attacking(1-player, count) ){
						check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
						check_abilities_power += 1;
					}
				}
		}
	}*/

	if( event == EVENT_DECLARE_BLOCKERS && current_turn != player && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance( player, card );
		if( instance->blocking < 255 ){
			if( !check_for_ability(1-player, instance->blocking, KEYWORD_FLYING) ){
				 pump_ability_until_eot(player, card, player, card, 1, 0, KEYWORD_FIRST_STRIKE, 0);
			}
		}
	}

	return 0;
}

static int cycle_of_life_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
        if( current_turn == player && upkeep_trigger(player, card, event) && count_upkeeps(player) > 0){
			add_1_1_counter(player, card, p, c);
			kill_card(player, card, KILL_EXILE);
		}
	}
    return 0;
}

/*static const char* target_creature_you_cast_this_turn(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{

	return "creature must have been cast this turn";
}*/

int card_cycle_of_life(int player, int card, event_t event){ // in progress missing target creature you cast this turn -uncoded
	/* CARD_ID_CYCLE_OF_LIFE	2445
	Cycle of Life	|1|G|G
	Enchantment
	Return ~ to its owner's hand: Target creature you cast this turn has base power and toughness 0/1 until your next upkeep.
	  At the beginning of your next upkeep, put a +1/+1 counter on that creature. */

	if( IS_GAA_EVENT(event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		//td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		//td.extra = target_predicate_extra(target_creature_you_cast_this_turn);
		td.required_state = TARGET_STATE_SUMMONING_SICK;
		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_ACTIVATE ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}

		if( event == EVENT_ACTIVATE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
				if( pick_target(&td, "TARGET_CREATURE") ){
					bounce_permanent(player, card);
				}
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( valid_target(&td) ){
				real_set_pt(player, card, instance->targets[0].player, instance->targets[0].card, 0, 1, SET_PT_END_AT_OWNERS_UPKEEP);
				create_targetted_legacy_effect(player, card, &cycle_of_life_legacy, instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_DAZZLING_BEAUTY	2446
Dazzling Beauty	|2|W
Instant
Cast this spell only during the declare blockers step.
Target unblocked attacking creature becomes blocked. (This spell works on creatures that can't be blocked.)
Draw a card at the beginning of the next turn's upkeep. */

int can_pay_1_life_thunk(int player, int card, int number_of_age_counters);
int lose_1_life_thunk(int player, int card, int number_of_age_counters);
int card_decomposition(int player, int card, event_t event){
	/* CARD_ID_DECOMPOSITION	2447
	Decomposition	|1|G
	Enchantment - Aura
	Enchant |Sblack creature
	Enchanted creature has "Cumulative upkeep-Pay 1 life." (At the beginning of its controller's upkeep, that player puts an age counter on it,
		then sacrifices it unless they pay its upkeep cost for each age counter on it.)
	When enchanted creature dies, its controller loses 2 life. */

	if( get_card_instance(player, card)->damage_target_player > -1 && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		upkeep_trigger_ability(player, card, event, get_card_instance(player, card)->damage_target_player);

	    if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		    if( current_turn == get_card_instance(player, card)->damage_target_player ){
				card_instance_t* inst = get_card_instance(player, card);
				cumulative_upkeep_general(inst->damage_target_player, inst->damage_target_card, event, can_pay_1_life_thunk, lose_1_life_thunk);
			}
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	td.preferred_controller = 1-player;

	if (attached_creature_dies_trigger_for_controller(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		lose_life(get_card_instance(player, card)->damage_target_player, 2);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return targeted_aura_custom_prompt(player, card, event, &td, get_sleighted_color_text(player, card, "Select target %s creature.", COLOR_BLACK));
}

int card_delirium(int player, int card, event_t event){
	/* CARD_ID_DELIRIUM	2448
	Delirium	|1|B|R
	Instant
	Cast this spell only during an opponent's turn.
	Tap target creature that player controls. That creature deals damage equal to its power to the player.
	 Prevent all combat damage that would be dealt to and dealt by the creature this turn. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;
	td.allowed_controller = 1-player;

	if( event == EVENT_CAN_CAST && current_turn == 1-player ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		new_pick_target(&td, "Select target creature your opponent controls, tap it.", 0, GS_LITERAL_PROMPT);
	}

    if (event == EVENT_RESOLVE_SPELL)
	{
	  if (validate_target(player, card, &td, 0))
		{
		  card_instance_t* instance = get_card_instance(player, card);
		  tap_card(instance->targets[0].player, instance->targets[0].card);
		  int t_damage = get_power(instance->targets[0].player, instance->targets[0].card);
		  damage_player(instance->targets[0].player, t_damage, instance->targets[0].player, instance->targets[0].card);
		  maze_of_ith_effect(player, card, instance->targets[0].player, instance->targets[0].card);
		}

	  kill_card(player, card, KILL_DESTROY);
	}

    return 0;
}

int card_dirtwater_wraith(int player, int card, event_t event){
	/* CARD_ID_DIRTWATER_WRAITH	2449
	Dirtwater Wraith	|3|B
	Creature - Wraith 1/3
	|H2Swampwalk (This creature can't be blocked as long as defending player controls |Ha Swamp.)
	|B: ~ gets +1/+0 until end of turn. */

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		return generic_shade(player, card, event, 0, MANACOST_B(1), 1, 0, 0, 0);
	}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 0);
}

int card_disempower(int player, int card, event_t event){
	/* CARD_ID_DISEMPOWER	2451
	Disempower	|1|W
	Instant
	Put target artifact or enchantment on top of its owner's library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
							"Select target artifact or enchantment to put on top of its owner's library.", 1, NULL);
}

int ability_decompose(int player, int card, event_t event);
int card_ebony_charm(int player, int card, event_t event){
	/* CARD_ID_EBONY_CHARM	2460
	Ebony Charm	|B
	Instant
	Choose one -
	* Target opponent loses 1 life and you gain 1 life.
	* Exile up to three target cards from a single graveyard.
	* Target creature gains fear until end of turn. (It can't be blocked except by artifact creatures and/or black creatures.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, 0);
	td2.zone = TARGET_ZONE_PLAYERS;
	td2.allowed_controller = 1-player;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	enum
	{
		CHOICE_LOSE_LIFE = 1,
		CHOICE_EXILE,
		CHOICE_FEAR
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td2, NULL, 1, NULL) )
			return 1;
		if( ability_decompose(player, card, EVENT_CAN_ACTIVATE) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
			return 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[4] = {
							0,
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_ONLY_TARGET_OPPONENT, &td2, NULL, 1, NULL),
							ability_decompose(player, card, EVENT_CAN_ACTIVATE),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL)
			};
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Suck 1 life.", abils[1], 5,
								"Exile from grave.", abils[2], 10,
								"Give Fear.", abils[3], current_turn == player && current_phase == PHASE_MAIN1 ? 10 : 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_LOSE_LIFE ){
			return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT | GS_LITERAL_PROMPT, &td2, "Select target opponent.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_EXILE ){
			ability_decompose(player, card, EVENT_ACTIVATE);
		}
		if( instance->info_slot == CHOICE_FEAR ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td3, "Select target creature to give fear.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;
		switch (choice)
		{
			case CHOICE_LOSE_LIFE:
			{
				if( valid_target(&td2) ){
					lose_life(instance->targets[0].player, 1);
					gain_life(player, 1);;
				}
				break;
			}

			case CHOICE_EXILE:
			{
				ability_decompose(player, card, EVENT_RESOLVE_ACTIVATION);
				break;
			}

			case CHOICE_FEAR:
			{
				if( valid_target(&td3) ){
					pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_FEAR);
				}
				break;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ekundu_cyclops(int player, int card, event_t event){
	/* CARD_ID_EKUNDU_CYCLOPS	2461
	Ekundu Cyclops	|3|R
	Creature - Cyclops 3/4
	If a creature you control attacks, ~ also attacks if able. */

	store_attackers(player, card, event, 0, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		int p = current_turn, c;
		for (c = 0; c < active_cards_count[p]; ++c){
			card_instance_t *inst = in_play(player, card);
			if( inst && can_attack(player, card) && !(inst->state & STATE_ATTACKING) ){
				inst->state |= STATE_ATTACKING;
			}
		}
	}
	return 0;
}

int card_energy_vortex(int player, int card, event_t event){
	/* CARD_ID_ENERGY_VORTEX	2466
	Energy Vortex	|3|U|U
	Enchantment
	As ~ enters the battlefield, choose an opponent.
	At the beginning of your upkeep, remove all vortex counters from ~.
	At the beginning of the chosen player's upkeep, ~ deals 3 damage to that player unless they pay |1 for each vortex counter on ~.
	|X: Put X vortex counters on ~. Activate this ability only during your upkeep. */

	upkeep_trigger_ability(player, card, event, player);
    upkeep_trigger_ability(player, card, event, 1-player);
	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( current_turn == player ){
			remove_all_counters(player, card, player, card, COUNTER_VORTEX);
		}
		else{
			int count = count_counters(player, card, COUNTER_VORTEX);
			if( IS_AI(player) == 1-current_turn && count > has_mana(1-current_turn, COLOR_ANY, count) ){
				damage_player(1-player, 3, player, card);
			}
			else{
				int paid = 0;
				while( count > 0 ){
						if( has_mana(1-player, COLOR_ANY, 1) ){
							charge_mana(1-player, COLOR_ANY, 1);
							if( spell_fizzled != 1 ){
								paid++;
							}
						}
						else{
							break;
						}
						count--;
				}
				int ltl = count_counters(player, card, COUNTER_VORTEX) - paid;
				if( ltl > 0 ){
					damage_player(1-player, 3, player, card);
				}
			}
		}
	}

	if (event == EVENT_CAN_ACTIVATE)
	//return CAN_ACTIVATE(player, card, MANACOST_X(IS_AI(player) ? 1 : 0));
	return generic_activated_ability(player, card, event, GAA_ONLY_ON_UPKEEP | GAA_IN_YOUR_TURN, MANACOST_X(-1), 0, NULL, NULL);

	if (event == EVENT_ACTIVATE && charge_mana_for_activated_ability(player, card, MANACOST_X(-1))){
	  get_card_instance(player, card)->info_slot = x_value;
	}

	if (event == EVENT_GET_SELECTED_CARD)
	load_recorded_action_code(0);	// retrieves that will be spent on x into displayed_x_value

	if (event == EVENT_RESOLVE_ACTIVATION)
	add_counters(player, card, player, card, COUNTER_VORTEX, get_card_instance(player, card)->info_slot);

	return global_enchantment(player, card, event);
}

int card_ether_well(int player, int card, event_t event){
	/* CARD_ID_ETHER_WELL	2469
	Ether Well	|3|U
	Instant
	Put target creature on top of its owner's library. If that creature is |Sred, you may put it on the bottom of its owner's library instead. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += get_base_value(instance->targets[0].player, instance->targets[0].card);
	}

	if(event == EVENT_RESOLVE_SPELL ){
	    if( valid_target(&td) ){
			int rt_player = instance->targets[0].player;
			int rt_card = instance->targets[0].card;

			if( is_what(rt_player, rt_card, TYPE_CREATURE) && (get_color(rt_player, rt_card) & get_sleighted_color_test(rt_player, rt_card, COLOR_TEST_RED)) ){
				int ai_choice = 0;
				if( get_base_value(instance->targets[0].player, instance->targets[0].card) > 49 ){
					ai_choice = 1;
				}
				int choice = do_dialog(player, player, card, -1, -1, " Put creature on top\n Put creature on bottom", ai_choice);

				if( choice == 0 ){
					put_on_top_of_deck(rt_player, rt_card);
				}
				if( choice == 1 ){
					put_on_bottom_of_deck(rt_player, rt_card);
				}
			}
			else{
				 put_on_top_of_deck(rt_player, rt_card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

static const char* target_must_be_damage_targeting_this_ethereal_champion(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	card_instance_t* instance = get_card_instance(player, card);
	if( instance->internal_card_id == damage_card && instance->damage_target_player == targeting_player &&
		instance->damage_target_card == targeting_card )
	{
		return NULL;
	}
	return "must be damaging Ethereal Champion";
}

int card_ethereal_champion(int player, int card, event_t event)
{
  /* Ethereal Champion	|2|W|W|W
   * Creature - Avatar 3/4
   * Pay 1 life: Prevent the next 1 damage that would be dealt to this creature this turn. */

  card_instance_t *instance;
  int result;
  target_definition_t td;
  if ((event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE))
  {
    default_target_definition(player, card, &td, 0);
    td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(target_must_be_damage_targeting_this_ethereal_champion);
    if (event == EVENT_CAN_ACTIVATE)
    {
      result = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0x1000004, 0, 0, 0, 0, 0,
                                         0, 1, &td, NULL);
      if (result == 0)
      {
        return 0;
      }
      return 99;
    }
    if (event == EVENT_ACTIVATE)
    {
      generic_activated_ability(player, card, EVENT_ACTIVATE, 0x1000006, 0, 0, 0, 0, 0, 0, 1, &td,
                                "Select damage made to Ethereal Champion.");
      return 0;
    }
  }
  else
  {
    if ((event != EVENT_RESOLVE_ACTIVATION) && (event != EVENT_CLEANUP))
    {
      return 0;
    }
    default_target_definition(player, card, &td, 0);
  }
  td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td.extra = target_predicate_extra(target_must_be_damage_targeting_this_ethereal_champion);
  if (event == EVENT_RESOLVE_ACTIVATION)
  {
    instance = get_card_instance(player, card);
    result = valid_target(&td);
    if (result != 0)
    {
      prevent_damage(instance->targets[0].player, instance->targets[0].card, 1);
    }
  }
  return 0;
}

int card_fallow_earth(int player, int card, event_t event){
	/* CARD_ID_FALLOW_EARTH	2471
	Fallow Earth	|2|G
	Sorcery
	Put target land on top of its owner's library. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );

	card_instance_t *instance= get_card_instance(player, card);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target land, put it on top of its owner's library.", 1, NULL);
}

int card_favorable_destiny(int player, int card, event_t event){
	/* CARD_ID_FAVORABLE_DESTINY	2472
	Favorable Destiny	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+2 as long as it's |Swhite.
	Enchanted creature has shroud as long as its controller controls another creature. (It can't be the target of spells or abilities.) */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
        if( get_color(p, c) & get_sleighted_color_test(p, c, COLOR_TEST_WHITE) ){
			if( event == EVENT_POWER && affect_me(p, c) )
				event_result += 1;

			if( event == EVENT_TOUGHNESS && affect_me(p, c) )
				event_result += 2;
		}

		if( event == EVENT_ABILITIES && affect_me(p, c) && count_subtype(p, TYPE_CREATURE, -1) > 1 ){
			event_result |= KEYWORD_SHROUD;
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return vanilla_aura(player, card, event, player);
}

int card_flame_elemental(int player, int card, event_t event){
	/* CARD_ID_FLAME_ELEMENTAL	2481
	Flame Elemental	|2|R|R
	Creature - Elemental 3/2
	|R, |T, Sacrifice ~: It deals damage equal to its power to target creature. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, get_power(player, card), player, card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_R(1), 0, &td, "TARGET_CREATURE");
}

int card_gibbering_hyenas(int player, int card, event_t event){
	/* CARD_ID_GIBBERING_HYENAS	2489
	Gibbering Hyenas	|2|G
	Creature - Hyena 3/2
	~ can't block |Sblack creatures. */

	if( event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		if( affect_me( player, card ) ){
			int color = 1 << get_sleighted_color(attacking_card_controller, attacking_card, COLOR_BLACK);
			if( get_color(attacking_card_controller, attacking_card) & color ){
				event_result = 1;
			}
		}
	}
	return 0;
}

int card_grave_servitude(int player, int card, event_t event){
	/* CARD_ID_GRAVE_SERVITUDE	2496
	Grave Servitude	|1|B
	Enchantment - Aura
	You may cast ~ as though it had flash. If you cast it any time a sorcery couldn't have been cast,
	 the controller of the permanent it becomes sacrifices it at the beginning of the next cleanup step.
	Enchant creature
	Enchanted creature gets +3/-1 and is |Sblack. */

	if( event == EVENT_MODIFY_COST ){
		if( ! can_sorcery_be_played(player, event) ){
			infinite_casting_cost();
		}
	}

	if( event == EVENT_SHOULD_AI_PLAY ){
		return should_ai_play(player, card);
	}

	if( event == EVENT_CAN_CAST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = ANYBODY;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! can_sorcery_be_played(player, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			instance->targets[3].player = 141;
			instance->targets[3].card = current_turn;
			if( current_phase == PHASE_DISCARD ){
				instance->targets[3].card = 1-current_turn;
			}
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = ANYBODY;

		card_instance_t *instance = get_card_instance(player, card);

		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			int tou = get_toughness(instance->targets[0].player, instance->targets[0].card);
			if( instance->targets[0].player == player ){
				if( tou == 1 ){
					ai_modifier -= 48;
				}
				else{
					ai_modifier += 12;
					int k_mask = KEYWORD_FIRST_STRIKE | KEYWORD_DOUBLE_STRIKE | KEYWORD_FLYING;
					if( check_for_ability(instance->targets[0].player, instance->targets[0].card, k_mask) ){
						ai_modifier += 24;
					}
					int sk_mask = SP_KEYWORD_UNBLOCKABLE | SP_KEYWORD_SHADOW;
					if( check_for_special_ability(instance->targets[0].player, instance->targets[0].card, sk_mask) ){
						ai_modifier += 24;
					}
				}
			}
			if( instance->targets[0].player == 1-player ){
				if( tou == 1 ){
					ai_modifier += 48;
				}
				else{
					ai_modifier -= 12;
					int k_mask = KEYWORD_FIRST_STRIKE | KEYWORD_DOUBLE_STRIKE | KEYWORD_FLYING;
					if( check_for_ability(instance->targets[0].player, instance->targets[0].card, k_mask) ){
						ai_modifier -= 24;
					}
					int sk_mask = SP_KEYWORD_UNBLOCKABLE | SP_KEYWORD_SHADOW;
					if( check_for_special_ability(instance->targets[0].player, instance->targets[0].card, sk_mask) ){
						ai_modifier -= 24;
					}
				}
			}
		}
		return 0;
	}

	if( get_card_instance(player, card)->targets[3].player == 141 && get_card_instance(player, card)->targets[3].card == current_turn &&
		current_phase == PHASE_CLEANUP )
	{
		kill_card(player, card, KILL_SACRIFICE);
	}

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_SET_COLOR && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			event_result = COLOR_TEST_BLACK;
		}
	}

	return generic_aura(player, card, event, player, 3, -1, 0, 0, 0, 0, 0);
}

int card_gravebane_zombie(int player, int card, event_t event){
	/* CARD_ID_GRAVEBANE_ZOMBIE	2497
	Gravebane Zombie	|3|B
	Creature - Zombie 3/2
	If ~ would die, put ~ on top of its owner's library instead. */

	//See text in Possessed Skaab for issue(death triggers) and solution of a proper replace trigger.
	int owner, position;
	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) && find_in_owners_graveyard(player, card, &owner, &position)){
			 int iid = get_grave(owner)[position];
		     obliterate_card_in_grave(owner, position);
			 raw_put_iid_on_top_of_deck(owner, iid);
	}

	return 0;
}

/* CARD_ID_GRINNING_TOTEM	2499
Grinning Totem	|4
Artifact
|2, |T, Sacrifice ~: Search target opponent's library for a card and exile it. Then that player shuffles their library.
 Until the beginning of your next upkeep, you may play that card. At the beginning of your next upkeep, if you haven't played it, put it into its owner's graveyard. */

int card_haunting_apparition(int player, int card, event_t event){
	/* CARD_ID_HAUNTING_APPARITION	2505
	Haunting Apparition	|1|U|B
	Creature - Spirit 101/2
	Flying
	As ~ enters the battlefield, choose an opponent.
	~'s power is equal to 1 plus the number of |Sgreen creature cards in the chosen player's graveyard. */

	if (card == -1){
		return 0;	// no player chosen if this isn't on the bf
	}

	if ( event == EVENT_POWER && affect_me(player, card)  ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		set_characteristic_pt(1+new_special_count_grave(1-player, &test));
	}
	return 0;
}

int card_horrible_hordes(int player, int card, event_t event){
	/* CARD_ID_HORRIBLE_HORDES	2508
	Horrible Hordes	|3
	Artifact Creature - Spirit 2/2
	Rampage 1 (Whenever this creature becomes blocked, it gets +1/+1 until end of turn for each creature blocking it beyond the first.) */

  rampage(player, card, event, 1);
  return 0;
}

int card_igneous_golem(int player, int card, event_t event){
	/* CARD_ID_IGNEOUS_GOLEM	2509
	Igneous Golem	|5
	Artifact Creature - Golem 3/4
	|2: ~ gains trample until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_X(2), 0, 0, KEYWORD_TRAMPLE, 0);
}

/* CARD_ID_ILLICIT_AUCTION	2510
Illicit Auction	|3|R|R
Sorcery
Each player may bid life for control of target creature. You start the bidding with a bid of 0. In turn order, each player may top the high bid.
 The bidding ends if the high bid stands. The high bidder loses life equal to the high bid and gains control of the creature. (This effect lasts indefinitely.) */

int card_jabaris_influence(int player, int card, event_t event){
	/* CARD_ID_JABARIS_INFLUENCE	2514
	Jabari's Influence	|3|W|W
	Instant
	Cast this spell only after combat.
	Gain control of target nonartifact, non|Sblack creature that attacked you this turn and put a -1/-0 counter on it. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	td1.illegal_type = TYPE_ARTIFACT;
    td1.required_state = TARGET_STATE_ATTACKED;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && current_phase >= PHASE_MAIN2 && current_turn == 1-player )
		return can_target(&td1);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
			add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M0, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT,
						 &td1, get_sleighted_color_text(player, card, "Select target nonartifact, non%s creature.", COLOR_BLACK), 1, NULL);
}

int card_jungle_troll(int player, int card, event_t event){
	/* CARD_ID_JUNGLE_TROLL	2518
	Jungle Troll	|1|R|G
	Creature - Troll 2/1
	|R: Regenerate ~.
	|G: Regenerate ~. */

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	enum
	{
		CHOICE_R = 1,
		CHOICE_G
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( has_mana_for_activated_ability(player, card, MANACOST_R(1)) || has_mana_for_activated_ability(player, card, MANACOST_G(1)) ){
			return generic_activated_ability(player, card, event, GAA_REGENERATION, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_REGENERATION, MANACOST0, 0, NULL, NULL) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1,
								"Pay R to regenerate.", has_mana_for_activated_ability(player, card, MANACOST_R(1)), 1,
								"Pay G to regenerate.", has_mana_for_activated_ability(player, card, MANACOST_G(1)), 1);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_R ){
				charge_mana_for_activated_ability(player, card, MANACOST_R(1));
			}
			if( choice == CHOICE_G ){
				charge_mana_for_activated_ability(player, card, MANACOST_G(1));
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		if( can_regenerate(instance->parent_controller, instance->parent_card) ){
			regenerate_target(instance->parent_controller, instance->parent_card);
		}
	}
	return 0;
}

int card_kaerveks_hex(int player, int card, event_t event){
	/* CARD_ID_KAERVEKS_HEX	2520
	Kaervek's Hex	|3|B
	Sorcery
	~ deals 1 damage to each non|Sblack creature and an additional 1 damage to each |Sgreen creature. */

    if (event == EVENT_RESOLVE_SPELL){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		this_test.color_flag = DOESNT_MATCH;

	    test_definition_t this_test2;
		default_test_definition(&this_test2, TYPE_CREATURE);
		this_test2.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

		new_damage_all(player, card, ANYBODY, 1, 0, &this_test2);
		new_damage_all(player, card, ANYBODY, 1, 0, &this_test);

	    kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

int card_kaerveks_purge(int player, int card, event_t event){
	/* CARD_ID_KAERVEKS_PURGE	2521
	Kaervek's Purge	|X|B|R
	Sorcery
	Destroy target creature with converted mana cost X. If that creature dies this way, ~ deals damage equal to the creature's power to the creature's controller. */

	if (event == EVENT_RESOLVE_GENERAL_EFFECT){
		card_instance_t *inst = get_card_instance(player, card);
		if(HIWORD(inst->eot_toughness) > 0)
		   damage_player(inst->counter_toughness, inst->counter_power, player, card);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td1, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		new_pick_target(&td1, "Select target creature to destroy.", 0, 1 | GS_LITERAL_PROMPT);
		if( spell_fizzled != 1 ){
		instance->info_slot = x_value;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *inst = get_card_instance(player, card);
		if( valid_target(&td1) && inst->info_slot == get_cmc(inst->targets[0].player, inst->targets[0].card)){
			card_instance_t* leg = legacy_permanents_destroyed_this_way_accumulate(player, card, NULL, inst->targets[0].player, inst->targets[0].card);
			leg->counter_power = get_base_power(inst->targets[0].player, inst->targets[0].card);
			leg->counter_toughness = inst->targets[0].player;
			kill_card(inst->targets[0].player, inst->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_KAERVEKS_TORCH	2522 //remain impossible???
Kaervek's Torch	|X|R
Sorcery
As long as ~ is on the stack, spells that target it cost |2 more to cast.
~ deals X damage to any target. */

static int kukemssa_serpent_effect(int player, int card, event_t event){
	if (event == EVENT_CHANGE_TYPE){
		card_instance_t* instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if (affect_me(p, c)){
			event_result = land_into_new_basic_land_type(event_result, get_hacked_subtype(player, card, SUBTYPE_ISLAND));
		}
	}
	if( event == EVENT_CLEANUP ){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->targets[0].player >= 0){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

int card_kukemssa_serpent(int player, int card, event_t event){
	/* CARD_ID_KUKEMSSA_SERPENT	2525
	Kukemssa Serpent	|3|U
	Creature - Serpent 4/3
	~ can't attack unless defending player controls |Han Island.
	|U, Sacrifice |Han Island: Target land an opponent controls becomes |Han Island until end of turn.
	When you control no |H1Islands, sacrifice ~. */

	landhome(player, card, event, get_hacked_subtype(player, card, SUBTYPE_ISLAND));

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, get_hacked_land_text(player, card, "Select an %s to sacrifice.", SUBTYPE_ISLAND));
	test.subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( IS_AI(player) && player == AI ){
		td.required_subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);
		td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_U(1), 0, &td,
															    get_hacked_land_text(player, card, "Select target land it becomes %s.", SUBTYPE_ISLAND), 0, &test, 0);
	}

	if( event == EVENT_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_U(1), 0, &td,
															    get_hacked_land_text(player, card, "Select target land it becomes %s.", SUBTYPE_ISLAND), 0, &test, 0);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &kukemssa_serpent_effect,
														instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[0].player = instance->parent_controller;
			leg->targets[0].card = instance->parent_card;
			leg->number_of_targets = 1;
		}
	}

	return 0;
}

int card_lead_golem(int player, int card, event_t event){
	/* CARD_ID_LEAD_GOLEM	2526
	Lead Golem	|5
	Artifact Creature - Golem 3/5
	Whenever ~ attacks, it doesn't untap during its controller's next untap step. */

	/* CARD_ID_APES_OF_RATH	3081 // Tempest
	Apes of Rath	|2|G|G
	Creature - Ape 5/4
	Whenever ~ attacks, it doesn't untap during its controller's next untap step. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		does_not_untap_effect(player, card, player, card, 0, 1);
	}
	return 0;
}

int card_leering_gargoyle(int player, int card, event_t event){
	/* CARD_ID_LEERING_GARGOYLE	2527
	Leering Gargoyle	|1|W|U
	Creature - Gargoyle 2/2
	Flying
	|T: ~ gets -2/+2 and loses flying until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_turn == 1-player &&
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) )
	{
		check_abilities_toughness += 2;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
	    alternate_legacy_text(1, player, pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card, -2, 2, 0, 0));
		alternate_legacy_text(2, player, negate_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, KEYWORD_FLYING));
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_lightning_reflexes(int player, int card, event_t event){
	/* CARD_ID_LIGHTNING_REFLEXES	2528
	Lightning Reflexes	|1|R
	Enchantment - Aura
	You may cast ~ as though it had flash. If you cast it any time a sorcery couldn't have been cast,
	 the controller of the permanent it becomes sacrifices it at the beginning of the next cleanup step.
	Enchant creature
	Enchanted creature gets +1/+0 and has first strike. */

	if( event == EVENT_MODIFY_COST && ! can_sorcery_be_played(player, event) ){
		infinite_casting_cost();
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! can_sorcery_be_played(player, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			instance->targets[3].player = 141;
			instance->targets[3].card = current_turn;
			if( current_phase == PHASE_DISCARD ){
				instance->targets[3].card = 1-current_turn;
			}
			ai_modifier -= 16;
		}
	}

	if( get_card_instance(player, card)->targets[3].player == 141 && get_card_instance(player, card)->targets[3].card == current_turn &&
		current_phase == PHASE_CLEANUP )
	{
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_aura(player, card, event, player, 1,0, KEYWORD_FIRST_STRIKE,0, 0,0,0);
}

/* CARD_ID_MANA_PRISM	2533 => prismatic_lens
Mana Prism	|3
Artifact
|T: Add |C.
|1, |T: Add one mana of any color. */

int card_mangaras_blessing(int player, int card, event_t event){
	/* CARD_ID_MANGARAS_BLESSING	2534
	Mangara's Blessing	|2|W
	Instant
	You gain 5 life.
	When a spell or ability an opponent controls causes you to discard ~, you gain 2 life,
	 and you return ~ from your graveyard to your hand at the beginning of the next end step. */

	 // rest code in discard_card_impl()
	if(event == EVENT_RESOLVE_SPELL){
		gain_life(player, 5);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_MANGARAS_EQUITY	2535
Mangara's Equity	|1|W|W
Enchantment
As ~ enters the battlefield, choose |Sblack or |Sred.
At the beginning of your upkeep, sacrifice ~ unless you pay |1|W.
Whenever a creature of the chosen color deals damage to you or a |Swhite creature you control, ~ deals that much damage to that creature. */

/* CARD_ID_MANGARAS_TOME	2536
Mangara's Tome	|5
Artifact
When ~ enters the battlefield, search your library for five cards, exile them in a face-down pile, and shuffle that pile. Then shuffle your library.
|2: The next time you would draw a card this turn, instead put the top card of the exiled pile into its owner's hand. */

int card_merfolk_seer(int player, int card, event_t event){
	/* CARD_ID_MERFOLK_SEER	2541
	Merfolk Seer	|2|U
	Creature - Merfolk Wizard 2/2
	When ~ dies, you may pay |1|U. If you do, draw a card. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) && has_mana_multi(player, MANACOST_XB(1, 1)) )
	{
		if( charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XU(1, 1)) ){
			draw_a_card(player);
		}
	}

	return 0;
}

int card_mind_harness(int player, int card, event_t event){
	/* CARD_ID_MIND_HARNESS	2542
	Mind Harness	|U
	Enchantment - Aura
	Enchant |Sred or |Sgreen creature
	Cumulative upkeep |1 (At the beginning of your upkeep, put an age counter on this permanent, then sacrifice it unless you pay its upkeep cost for each age counter on it.)
	You control enchanted creature. */

	cumulative_upkeep(player, card, event, MANACOST_X(1));

	if( in_play(player, card) ){
		card_instance_t* instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( event == EVENT_STATIC_EFFECTS && !(get_color(instance->damage_target_player, instance->damage_target_card) &
						get_sleighted_color_test(instance->damage_target_player, instance->damage_target_card, COLOR_TEST_RED|COLOR_TEST_GREEN)) )
			{
				kill_card(player, card, KILL_STATE_BASED_ACTION);
			}
		}
	}

	leaves_play(player, card, event, 0, 0);

	if( IS_AURA_EVENT(player, card, event) || (event == EVENT_CARDCONTROLLED) || (event == EVENT_LEAVES_PLAY_ABILITY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_RED|COLOR_TEST_GREEN);

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_AURA | GS_LITERAL_PROMPT,
								&td, get_sleighted_color_text2(player, card, "Select target %s or %s creature.", COLOR_RED, COLOR_GREEN), 1, NULL);
		}
		else{
			return generic_stealing_aura(player, card, event, &td, "TARGET_CREATURE");
		}
	}
	return 0;
}

int card_mire_shade(int player, int card, event_t event){
	/* CARD_ID_MIRE_SHADE	2544
	Mire Shade	|1|B
	Creature - Shade 1/1
	|B, Sacrifice |Ha Swamp: Put a +1/+1 counter on ~. Activate this ability only any time you could cast a sorcery. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_SWAMP));
	this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_SORCERY_BE_PLAYED, MANACOST_B(1), 0, NULL, NULL, 0, &this_test, 0);
}

int card_nocturnal_raid(int player, int card, event_t event){
	/* CARD_ID_NOCTURNAL_RAID	2554
	Nocturnal Raid	|2|B|B
	Instant
	|SBlack creatures get +2/+0 until end of turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		pump_color_until_eot(player, card, ANYBODY, get_sleighted_color_test(player, card, COLOR_TEST_BLACK), 2, 2, 0, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_painful_memories(int player, int card, event_t event){
	/* CARD_ID_PAINFUL_MEMORIES	2556
	Painful Memories	|1|B
	Sorcery
	Look at target opponent's hand and choose a card from it. Put that card on top of that player's library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			ec_definition_t ec;
			default_ec_definition(instance->targets[0].player, player, &ec);
			ec.effect = EC_PUT_ON_TOP;

			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			new_effect_coercion(&ec, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target opponent, put a card from his hand on top of his library.", 1, NULL);
}

const char* colored_damage_source_that_damages_me(int who_chooses, int player, int card, int targeting_player, int targeting_card);
int card_prismatic_circle(int player, int card, event_t event){
	/* CARD_ID_PRISMATIC_CIRCLE	2566
	Prismatic Circle	|2|W
	Enchantment
	Cumulative upkeep |1 (At the beginning of your upkeep, put an age counter on this permanent, then sacrifice it unless you pay its upkeep cost for each age counter on it.)
	As ~ enters the battlefield, choose a color.
	|1: The next time a source of your choice of the chosen color would deal damage to you this turn, prevent that damage. */

	cumulative_upkeep(player, card, event, MANACOST_X(1));

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = 1<<choose_a_color_and_show_legacy(player, card, 1-player, -1);
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_EFFECT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(colored_damage_source_that_damages_me);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST_X(1), 0, &td, "TARGET_DAMAGE");
}

static int prismatic_lace_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){

		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( instance->targets[1].card > -1 && event == EVENT_SET_COLOR && affect_me(p,c) ){
				event_result = instance->targets[1].card;
		}

		if( event == EVENT_CLEANUP ){
			instance->targets[2].player = 0;
		}
	}
	return 0;
}

int card_prismatic_lace(int player, int card, event_t event){
	/* CARD_ID_PRISMATIC_LACE	2567
	Prismatic Lace	|U
	Instant
	Target permanent becomes the color or colors of your choice. (This effect lasts indefinitely.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	if( event == EVENT_RESOLVE_SPELL ){
	    if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);

			int clr = 1<<get_deck_color(player, 1-player);

			if( player != AI ){
				clr = 0;
				while( 1 ){
						int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
											"Black", !(clr & COLOR_TEST_BLACK), 1,
											"Blue", !(clr & COLOR_TEST_BLUE), 1,
											"Green", !(clr & COLOR_TEST_GREEN), 1,
											"Red", !(clr & COLOR_TEST_RED), 1,
											"White", !(clr & COLOR_TEST_WHITE), 1);

						if( choice ){
							clr |= (1<<choice);
						}
						else{
							break;
						}
				}
			}
			get_card_instance(player, card)->targets[1].card = clr;

			int legacy = create_targetted_legacy_effect(player, card, &prismatic_lace_legacy, instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[1].player = player;
			leg->targets[1].card = clr;
			leg->number_of_targets = 1;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target permanent, becomes the color or colors of your choice.", 1, NULL);
}

int card_pyric_salamander(int player, int card, event_t event){
	/* CARD_ID_PYRIC_SALAMANDER	2571
	Pyric Salamander	|1|R
	Creature - Salamander 1/1
	|R: ~ gets +1/+0 until end of turn. Sacrifice ~ at the beginning of the next end step. */

	if( event == EVENT_ACTIVATE ){
		card_instance_t* instance = get_card_instance(player, card);
		generic_shade(player, card, event, 0, MANACOST_R(1), 1, 0, 0, 0);
		if( spell_fizzled != 1 ){
			instance->info_slot++;
			if( instance->info_slot < 3 ){
				ai_modifier -= 48;
			}
		}
		return 0;
	}

	if( trigger_condition == TRIGGER_EOT && affect_me(player, card) ){
		card_instance_t* instance = get_card_instance(player, card);
		if(eot_trigger(player, card, event)){
		      if( get_card_instance(player, card)->info_slot > 0 && ! check_state(player, card, STATE_OUBLIETTED) &&
			        ! is_humiliated(player, card, AL_STATIC) )
		     {
			  kill_card(player, card, KILL_SACRIFICE);
		     }
			 instance->info_slot = 0;
		}
	}
	return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1,0);
}

int card_radiant_essence(int player, int card, event_t event){
	/* CARD_ID_RADIANT_ESSENCE	2573
	Radiant Essence	|1|G|W
	Creature - Spirit 2/3
	~ gets +1/+2 as long as an opponent controls a |Sblack permanent. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

		if( check_battlefield_for_special_card(player, card, 1-player, 0, &this_test) ){
			if( event == EVENT_POWER && affect_me(player, card) ){
				event_result +=1;
			}
			if( event == EVENT_TOUGHNESS && affect_me(player, card) ){
				event_result +=2;
			}
		}
	}

	return 0;
}

int card_raging_spirit(int player, int card, event_t event){
	/* CARD_ID_RAGING_SPIRIT	2574
	Raging Spirit	|3|R
	Creature - Spirit 3/3
	|2: ~ becomes colorless until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		change_color(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
					 COLOR_TEST_COLORLESS, CHANGE_COLOR_SET | CHANGE_COLOR_END_AT_EOT);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
}

int card_ravenous_vampire(int player, int card, event_t event){
	/* CARD_ID_RAVENOUS_VAMPIRE	2576
	Ravenous Vampire	|3|B|B
	Creature - Vampire 3/3
	Flying
	At the beginning of your upkeep, you may sacrifice a nonartifact creature. If you do, put a +1/+1 counter on ~. If you don't, tap ~. */

  upkeep_trigger_ability(player, card, event, player);

  if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
	{
	  int ai_priority_sac = 0;
		  target_definition_t td;
		  default_target_definition(player, card, &td, TYPE_CREATURE);
		  td.allowed_controller = player;
		  td.preferred_controller = player;
		  td.illegal_abilities = 0;
		  td.illegal_type = TYPE_ARTIFACT;
	  if (player == AI || ai_is_speculating == 1)
		{
		  td.special = TARGET_SPECIAL_NOT_ME;
		  ai_priority_sac = can_target(&td) ? 3 : -1;
		}

	  if (DIALOG(player, card, EVENT_ACTIVATE,
				 DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_RANDOM,
				 "Sacrifice for Crovax", 1, ai_priority_sac,
				 "Pass", 1, 1) == 1 && can_target(&td)
		  && controller_sacrifices_a_permanent(player, card, TYPE_CREATURE, 0))
		{
		  if (in_play(player, card))	// might've sacced to himself, for some reason
			add_1_1_counter(player, card, player, card);
		}
	  else
		tap_card(player, card);

	  get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_reckless_embermage(int player, int card, event_t event){
	/* CARD_ID_RECKLESS_EMBERMAGE	2579
	Reckless Embermage	|3|R
	Creature - Human Wizard 2/2
	|1|R: ~ deals 1 damage to any target and 1 damage to itself. */

	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(1, 1), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(1, 1), 0, &td, "TARGET_ANY");
		if( spell_fizzled != 1 ){
			if( instance->targets[0].player == 1-player && instance->targets[0].card == -1 && life[1-player] < 4 ){
				ai_modifier += 24;
			}
			int actual_tou = get_toughness(player, card) - instance->damage_on_card;
			int actual_color = get_color(player, card);
			int has_prot_from_himself = 0;
			int i;
			for(i=1; i<=5; i++){
				int c_test = 1<<i;
				int key_prot = 1<<(10+i);
				if( (actual_color & c_test) && (instance->regen_status & key_prot) ){
					has_prot_from_himself = 1;
					break;
				}
			}
			if( actual_tou <= 1 && ! has_prot_from_himself ){
				ai_modifier -= 48;
			}
			else{
				ai_modifier += 48;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
			damage_creature(instance->parent_controller, instance->parent_card, 1, instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

int card_reign_of_terror(int player, int card, event_t event){
	/* CARD_ID_REIGN_OF_TERROR	2582
	Reign of Terror	|3|B|B
	Sorcery
	Destroy all |Sgreen creatures or all |Swhite creatures. They can't be regenerated. You lose 2 life for each creature that died this way. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int ai_choice = 0;
		if( count_permanents_by_color(1-player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_GREEN)) >
		    count_permanents_by_color(player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_GREEN)) )
		{
			ai_choice = 0;
	   }
	   if( count_permanents_by_color(1-player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) >
		    count_permanents_by_color(player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) )
	   {
			ai_choice = 1;
	   }
        else{
			 ai_choice = 2;
		}

		char buffer[100];
		int pos = scnprintf(buffer, 100, "%s", get_sleighted_color_text(player, card, " Destroy %s creatures\n", COLOR_GREEN));
		scnprintf(buffer+pos, 100-pos, "%s", get_sleighted_color_text(player, card, "Destroy %s creatures", COLOR_WHITE));

		int choice = do_dialog(player, player, card, -1, -1, buffer, ai_choice);
		instance->info_slot = choice;
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if(event == EVENT_RESOLVE_SPELL){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);

		card_instance_t *instance = get_card_instance(player, card);

		int choice = instance->info_slot;
		if( choice == 0 ){
			this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
			int amount = new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_BURY);
			lose_life(player, amount);
		}
		if( choice == 1 ){
			this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
			int amount2 = new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_BURY);
			lose_life(player, amount2);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ritual_of_steel(int player, int card, event_t event){
	/* CARD_ID_RITUAL_OF_STEEL	2585
	Ritual of Steel	|2|W
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, draw a card at the beginning of the next turn's upkeep.
	Enchanted creature gets +0/+2. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		cantrip(player, card, 1);

	return generic_aura(player, card, event, player, 0, 2, 0, 0, 0, 0, 0);
}

int card_roots_of_life(int player, int card, event_t event){
	/* CARD_ID_ROOTS_OF_LIFE	2588
	Roots of Life	|1|G|G
	Enchantment
	As ~ enters the battlefield, choose |H2Island or |H2Swamp.
	Whenever a land of the chosen type an opponent controls becomes tapped, you gain 1 life. */

	if( event == EVENT_RESOLVE_SPELL ){
		int blt[2] = {get_hacked_subtype(player, card, SUBTYPE_ISLAND), get_hacked_subtype(player, card, SUBTYPE_SWAMP)};
		char buffer[100];
		int pos = scnprintf(buffer, 100, "%s", get_hacked_land_text(player, card, " Select %s land\n", SUBTYPE_ISLAND));
		scnprintf(buffer+pos, 100-pos, "%s", get_hacked_land_text(player, card, " Select %s land.", SUBTYPE_SWAMP));

		int ai_choice = count_subtype(1-player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_ISLAND)) >=
						count_subtype(1-player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_SWAMP)) ? 0 : 1;

		get_card_instance(player, card)->targets[1].player = blt[do_dialog(player, player, card, -1, -1, buffer, ai_choice)];
	}

	if( get_card_instance(player, card)->targets[1].player > -1 )
		if( event == EVENT_TAP_CARD && affected_card_controller == 1-player && ! is_humiliated(player, card, AL_TRIG) ){
			if( has_subtype(affected_card_controller, affected_card, get_card_instance(player, card)->targets[1].player) ){
				gain_life(player, 1);
		}
	}
	return global_enchantment(player, card, event);
}

int sabertooth_cobra_legacy(int player, int card, event_t event){
   upkeep_trigger_ability(player, card, event, player);

   if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
	   if( player == AI && IS_AI(player) ){
		   if( has_mana(player, COLOR_COLORLESS, 2)){
			   charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 2);
				if( spell_fizzled != 1 ){
					cancel = 1;
				}
				else{
					  poison(player, 1);
					}
			}
			else{
				  poison(player, 1);
				}
		}
		else{
			 poison(player, 1);
		}
	  kill_card(player, card, KILL_EXILE);
   }
   if( event == EVENT_RESOLVE_ACTIVATION ){
	  card_instance_t* instance = get_card_instance(player, card);
	  kill_card(instance->parent_controller, instance->parent_card, KILL_EXILE);
   }

   return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
}

int card_sabertooth_cobra(int player, int card, event_t event){
	/* CARD_ID_SABERTOOTH_COBRA   2589
	Sabertooth Cobra   |2|G
	Creature - Snake 2/2
	Whenever ~ deals damage to a player, that player gets a poison counter. The player gets another poison counter at the beginning of their next upkeep unless
	 they pay |2 before that step. (A player with ten or more poison counters loses the game.) */

   if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS) ){
	  card_instance_t* instance = get_card_instance(player, card);
	  int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
	  instance->targets[1].player = 0;
	  int p;
	  for(p=0; p<2; p++){
		 while( times_damaged[p] ){
			poison(p, 1);

			if( player == p ){
			   create_legacy_activate(player, card, &sabertooth_cobra_legacy);
			}
			else{
			   create_legacy_activate_for_opponent(player, card, &sabertooth_cobra_legacy, player, card);
			}
			times_damaged[p]--;

		 }
	  }
   }

   return 0;
}

/* CARD_ID_SAND_GOLEM	2591 => code in discard_card_impl();
Sand Golem	|5
Artifact Creature - Golem 3/3
When a spell or ability an opponent controls causes you to discard ~, return ~ from your graveyard to the battlefield with a +1/+1 counter on it
 at the beginning of the next end step. */

int cantrip_legacy(int player, int card, event_t event);
int card_sapphire_charm(int player, int card, event_t event){
	/* CARD_ID_SAPPHIRE_CHARM	2593
	Sapphire Charm	|U
	Instant
	Choose one -
	* Target player draws a card at the beginning of the next turn's upkeep.
	* Target creature gains flying until end of turn.
	* Target creature an opponent controls phases out. (While it's phased out, it's treated as though it doesn't exist.
	 It phases in before its controller untaps during their next untap step.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = ANYBODY;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.allowed_controller = td3.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	enum
	{
		CHOICE_DRAW = 1,
		CHOICE_FLYING,
		CHOICE_PHASE_OUT
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
			return 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;

		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[4] = {
							0,
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td2, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL)
			};
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Draw a card.", abils[1], 5,
								"Give flying.", abils[2],
								    current_turn == player && current_phase == PHASE_MAIN1 ? 1 : current_turn == 1-player && current_phase >= PHASE_BEFORE_BLOCKING,
								"Target crit phase out.", abils[3], current_turn == 1-player && current_phase == PHASE_MAIN1 ? 10 : 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_DRAW ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
									"Target player draws a card at the beginning of the next turn's upkeep.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_FLYING ){
			generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td2, "Select target creature to give flying.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_PHASE_OUT ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td3, "Select target creature an opponent controls it phases out.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;
		switch (choice)
		{
			case CHOICE_DRAW:
			{
				if( valid_target(&td) ){
					int legacy = alternate_legacy_text(1, player, create_legacy_effect(player, card, &cantrip_legacy));
					card_instance_t *leg = get_card_instance(player, legacy);
					leg->targets[1].player = instance->targets[0].player;
					leg->targets[1].card = 1;
					if( current_phase == PHASE_UPKEEP ){
						remove_state(player, legacy, STATE_PROCESSING);
					}
				}
				break;
			}

			case CHOICE_FLYING:
			{
				if( valid_target(&td2) ){
					alternate_legacy_text(2, player, pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_FLYING, 0));
				}
				break;
			}

			case CHOICE_PHASE_OUT:
			{
				if( valid_target(&td3) ){
					phase_out(instance->targets[0].player, instance->targets[0].card);
				}
				break;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_sawback_manticore(int player, int card, event_t event){
	/* CARD_ID_SAWBACK_MANTICORE	2595
	Sawback Manticore	|3|R|G
	Creature - Manticore 2/4
	|4: ~ gains flying until end of turn.
	|1: ~ deals 2 damage to target attacking or blocking creature. Activate this ability only if ~ is attacking or blocking and only once each turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_FLYING = 1,
		CHOICE_DAMAGE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL) ){
			return 1;
		}
		if( is_attacking(player, card) || (current_phase == PHASE_AFTER_BLOCKING && current_turn != player && instance->blocking > 0 )  ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_ONCE_PER_TURN, MANACOST_X(1), 0, &td, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(4), 0, NULL, NULL),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_ONCE_PER_TURN, MANACOST_X(1), 0, &td, NULL)
		};
		int priorities[3] = {
							0,
							5,
							current_phase == PHASE_AFTER_BLOCKING ? 10 : 0,
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Gains flying", abils[1], priorities[1],
							"Deal damage",	abils[2], priorities[2]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_FLYING ){
			return generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
		}
		if( choice == CHOICE_DAMAGE ){
			return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td,
												"Select target attacking or blocking creature.");
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_FLYING ){
			pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card, 0, 0, KEYWORD_FLYING, 0);
		}
		if( instance->info_slot == CHOICE_DAMAGE ){
			if( valid_target(&td) ){
				damage_target0(player, card, 2);
			}
		}
	}

   if( event == EVENT_CLEANUP )
	   get_card_instance(player, card)->targets[2].player = 0;

	return 0;
}

int card_sea_scryer(int player, int card, event_t event){
	/* CARD_ID_SEA_SCRYER	2596
	Sea Scryer	|1|U
	Creature - Merfolk Wizard 1/1
	|T: Add |C.
	|1, |T: Add |U. */

	if (event == EVENT_COUNT_MANA){
		if (affect_me(player, card) && !is_tapped(player, card) && !is_sick(player, card) && can_produce_mana(player, card)){
			declare_mana_available(player, COLOR_COLORLESS, 1);
			if( has_mana(player, COLOR_ANY, 2) ){
				declare_mana_available(player, COLOR_BLUE, 1);
			}
		}
	} else if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE){
		if (!can_produce_mana(player, card)){
			return 0;
		}

		int can_produce_c = !is_tapped(player, card) && !is_sick(player, card);
		if (player == AI){
			if (event == EVENT_CAN_ACTIVATE){
				return can_produce_c;
			} else {
				produce_mana_tapped(player, card, COLOR_COLORLESS, 1);
				return 0;
			}
		}

		card_instance_t *instance = get_card_instance(player, card);
		int can_produce_u = has_mana(player, COLOR_ANY, 1) && !is_tapped(player, card) && !is_sick(player, card);
		if (event == EVENT_CAN_ACTIVATE){
			if( has_mana(player, COLOR_ANY, 2) ){
				return can_produce_u;
			}
			return can_produce_c;
		}

		int choice;
		if (can_produce_u){
			choice = COLOR_TEST_BLUE;
			if (can_produce_c){
				choice |= COLOR_TEST_COLORLESS;
			}
			choice = choose_a_color_exe(player, "What kind of mana?", 1, 0, choice);
			if (choice == -1){
				cancel = 1;
				return 0;
			}
		} else {
			choice = COLOR_COLORLESS;
		}

		if (choice == COLOR_COLORLESS){
			produce_mana_tapped(player, card, COLOR_COLORLESS, 1);
		} else {
				instance->info_slot = 1;
				charge_mana(player, COLOR_COLORLESS, 1);
				instance->info_slot = 0;
				if (cancel == 1){
					return 0;
				}
				produce_mana_tapped(player, card, choice, 1);
				tapped_for_mana_color = -2;
		}
	}
	return 0;
}

int card_searing_spear_askari(int player, int card, event_t event){
	/* CARD_ID_SEARING_SPEAR_ASKARI	2598
	Searing Spear Askari	|2|R
	Creature - Human Knight 2/2
	Flanking (Whenever a creature without flanking blocks this creature, the blocking creature gets -1/-1 until end of turn.)
	|1|R: ~ gains menace until end of turn. (It can't be blocked except by two or more creatures.) */

	flanking(player, card, event);
	return generic_shade(player, card, event, 0, MANACOST_XR(1, 1), 0, 0, 0, SP_KEYWORD_MENACE);
}

const char* target_is_attached_to_creature(int who_chooses, int player, int card, int targeting_player, int targeting_card);
int card_seedling_charm(int player, int card, event_t event){
	/* CARD_ID_SEEDLING_CHARM	2599
	Seedling Charm	|G
	Instant
	Choose one -
	* Return target Aura attached to a creature to its owner's hand.
	* Regenerate target |Sgreen creature.
	* Target creature gains trample until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
	td.required_subtype = SUBTYPE_AURA;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(target_is_attached_to_creature);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;
	td1.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
	td1.required_state = TARGET_STATE_DESTROYED;
	if( player == AI ){
		td1.special = TARGET_SPECIAL_REGENERATION;
	}

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	enum
	{
		CHOICE_AURA = 1,
		CHOICE_REGENERATE,
		CHOICE_TRAMPLE
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET | GS_REGENERATION, &td1, NULL, 1, NULL) )
			return 99;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
			return 1;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
			return 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;

		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[4] = {
							0,
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET | GS_REGENERATION, &td1, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL),
							generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL)
			};
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Bounce Aura.", abils[2], 5,
								"Regenerate target.", abils[1], 5,
								"Give Trample.", abils[3], current_turn == player && current_phase < PHASE_DECLARE_BLOCKERS ? 10 : 0);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_AURA ){
			 return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Return target Aura attached to a creature to its owner's hand.", 1, NULL);
		}
		if( instance->info_slot == CHOICE_REGENERATE ){
			return generic_spell(player, card, event, GS_LITERAL_PROMPT|GS_CAN_TARGET|GS_REGENERATION, &td1,
								 get_sleighted_color_text(player, card, "Select a %s creature card to regenerate.", COLOR_GREEN), 1, NULL);
		}
		if( instance->info_slot == CHOICE_TRAMPLE ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td3, "Select target creature it gains trample.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;
		switch (choice)
		{
			case CHOICE_AURA:
			{
				if( valid_target(&td) ){
					bounce_permanent(instance->targets[0].player, instance->targets[0].card);
				}
				break;
			}

			case CHOICE_REGENERATE:
			{
				if( valid_target(&td1) ){
					regenerate_target(instance->targets[0].player, instance->targets[0].card);
				}
				break;
			}

			case CHOICE_TRAMPLE:
			{
				if( valid_target(&td3) ){
					vanilla_instant_pump(player, card, event, player, player, 0, 0, KEYWORD_TRAMPLE, 0);
				}
				break;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_shadowbane(int player, int card, event_t event){
	/* CARD_ID_SHADOWBANE	2604
	Shadowbane	|1|W
	Instant
	The next time a source of your choice would deal damage to you and/or creatures you control this turn, prevent that damage.
	 If damage from a |Sblack source is prevented this way, you gain that much life. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
			card_instance_t* dmg = get_card_instance(instance->targets[0].player, instance->targets[0].card);
			if ( dmg->internal_card_id == damage_card ){
				int clr = dmg->initial_color;
				clr = get_color(dmg->damage_source_player, dmg->damage_source_card);
				if( clr & (get_sleighted_color_test(player, card, COLOR_TEST_BLACK)) ){
					gain_life(player, amount);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_DAMAGE_PREVENTION, &td, "TARGET_DAMAGE", 1, NULL);
}

int card_shaukus_minion(int player, int card, event_t event){
	/* CARD_ID_SHAUKUS_MINION	2607
	Shauku's Minion	|1|B|R
	Creature - Human Minion 2/2
	|B|R, |T: ~ deals 2 damage to target |Swhite creature. */

  if (!IS_GAA_EVENT(event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

  if( event == EVENT_RESOLVE_ACTIVATION ){
	 if( valid_target(&td)){
		damage_target0(player, card, 2);
	 }
  }

  return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_BR(1, 1), 0, &td,
									get_sleighted_color_text(player, card, "Select target %s creature.", COLOR_WHITE));
}

int card_sirocco(int player, int card, event_t event){// in progress ?? better in a big mess
	/* CARD_ID_SIROCCO	2611
	Sirocco	|1|R
	Instant
	Target player reveals their hand. For each |Sblue instant card revealed this way, that player discards that card unless they pay 4 life. */

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.preferred_controller = player;

		if( event == EVENT_RESOLVE_SPELL ){
			card_instance_t *instance = get_card_instance(player, card);
			if( valid_target(&td) ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_INSTANT|TYPE_INTERRUPT, get_sleighted_color_text(player, card, "Select a card to discard.", COLOR_BLUE));
				this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
				this_test.zone = TARGET_ZONE_HAND;
				//int amount = reveal_cards_from_your_hand(instance->targets[0].player, card, &this_test);

						ec_definition_t this_definition;
						default_ec_definition(instance->targets[0].player, instance->targets[0].player, &this_definition);
						//this_definition.effect = EC_DISCARD;
						this_definition.effect = EC_SELECT_CARD;

					    int amount = new_effect_coercion(&this_definition, &this_test);
					    while( amount > 0){
							 if( can_pay_life(instance->targets[0].player, 4) ){
								 lose_life(player, 4);
							}
							else{
								  new_discard_card(instance->targets[0].player, 0, player, 0);
							}
							amount--;
						}
				}
					 /* if( can_pay_life(instance->targets[0].player, 4) ){
						 int selected = new_select_a_card(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE,
															-1, &this_test);
							//int selected = select_a_card_from_zone(instance->targets[0].player, instance->targets[0].player, 0, 0,
																	//1-can_pay_life(instance->targets[0].player, 4), AI_MIN_VALUE, -1, &this_test);
							if( selected ){
								new_discard_card(instance->targets[0].player, selected, player, 0);
							}
							else{
								//new_discard_card(instance->targets[0].player, selected, player, 0);
								lose_life(player, 4);
							}
							new_discard_card(instance->targets[0].player, selected, player, 0);
						}
						else{
							new_multidiscard(instance->targets[0].player, amount, 0, player);
					  }
					amount--;
				}
			}*/
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_soar(int player, int card, event_t event){
	/* CARD_ID_SOAR	2614
	Soar	|1|U
	Enchantment - Aura
	You may cast ~ as though it had flash. If you cast it any time a sorcery couldn't have been cast,
	 the controller of the permanent it becomes sacrifices it at the beginning of the next cleanup step.
	Enchant creature
	Enchanted creature gets +0/+1 and has flying. */

	if( event == EVENT_MODIFY_COST && ! can_sorcery_be_played(player, event) ){
		infinite_casting_cost();
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! can_sorcery_be_played(player, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			instance->targets[3].player = 141;
			instance->targets[3].card = current_turn;
			if( current_phase == PHASE_DISCARD ){
				instance->targets[3].card = 1-current_turn;
			}
			ai_modifier -= 16;
		}
	}

	if( get_card_instance(player, card)->targets[3].player == 141 && get_card_instance(player, card)->targets[3].card == current_turn &&
		current_phase == PHASE_CLEANUP )
	{
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_aura(player, card, event, player, 0, 1, KEYWORD_FLYING,0, 0,0,0);
}

static int effect_soul_echo(int player, int card, event_t event){
  card_instance_t *instance = get_card_instance(player, card);

  int p = instance->targets[0].player;
  int c = instance->targets[0].card;
  card_instance_t* damage = damage_being_dealt(event);
  if( damage && damage->damage_target_player == p && damage->damage_target_card == -1 ){
	  int num_counters = count_counters(p, c, COUNTER_ECHO);
	  num_counters = MIN(num_counters, damage->info_slot);

	  if (num_counters > 0){
		  remove_counters(p, c, p, c, COUNTER_ECHO, num_counters);
		  damage->info_slot -= num_counters;
	  }
   }
	if( current_turn == player && upkeep_trigger(player, card, event) && instance->targets[1].player == 1 ){
		kill_card(player, card, KILL_EXILE);
	}

	if (event == EVENT_CLEANUP)
	instance->targets[1].player = 1;

	return 0;
}

int card_soul_echo(int player, int card, event_t event){
	/* CARD_ID_SOUL_ECHO	2615
	Soul Echo	|X|W|W
	Enchantment
	~ enters the battlefield with X echo counters on it.
	You don't lose the game for having 0 or less life.
	At the beginning of your upkeep, sacrifice ~ if there are no echo counters on it.
	 Otherwise, target opponent may choose that for each 1 damage that would be dealt to you until your next upkeep, you remove an echo counter from ~ instead. */

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
	  if (player == AI && x_value <= 2)
		ai_modifier -= 36;

	  get_card_instance(player, card)->info_slot = x_value;
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_ECHO, get_card_instance(player, card)->info_slot);
	cannot_lose_the_game_for_having_less_than_0_life(player, card, event, player);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if ( count_counters(player, card, COUNTER_ECHO) < 1 ){
			 kill_card(player, card, KILL_SACRIFICE);
		}
		else{
			  int ai_choice = life[player] < 2 ? 0 : 1;
			  int choice = do_dialog(1-player, player, card, -1, -1, " Remove a counter per 1 damage\n Pass", ai_choice);
			  if( choice == 0 ){
			   int leg = create_legacy_effect(player, card, &effect_soul_echo);
			   card_instance_t *legacy = get_card_instance(player, leg);
			   legacy->targets[0].player = player;
			   legacy->targets[0].card = card;
			   legacy->number_of_targets = 1;
			  }
		}
	}

	return global_enchantment(player, card, event);
}

int card_soul_rend(int player, int card, event_t event){
	/* CARD_ID_SOUL_REND	2616
	Soul Rend	|1|B
	Instant
	Destroy target creature if it's |Swhite. A creature destroyed this way can't be regenerated.
	Draw a card at the beginning of the next turn's upkeep. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( get_color(instance->targets[0].player, instance->targets[0].card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE) ){
			    kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			}
			cantrip(player, card, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
						 get_sleighted_color_text(player, card, "Select target creature if it is a %s creature destroy it.", COLOR_WHITE), 1, NULL);
}

/* CARD_ID_STALKING_TIGER	2621 -> Charging Rhino
Stalking Tiger	|3|G
Creature - Cat 3/3
~ can't be blocked by more than one creature. */

int card_teferis_curse(int player, int card, event_t event){
	/* CARD_ID_TEFERIS_CURSE	2628
	Teferi's Curse	|1|U
	Enchantment - Aura
	Enchant artifact or creature
	Enchanted permanent has phasing. (It phases in or out before its controller untaps during each of their untap steps.
	 While it's phased out, it's treated as though it doesn't exist.) */

	if( IS_AURA_EVENT(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);
		td.preferred_controller = 1-player;

		return disabling_targeted_aura(player, card, event, &td, "Select target artifact or creature.", 0);
	}

	if (event == EVENT_PHASING){
		card_instance_t *instance = get_card_instance(player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		return current_turn == t_player ? phasing(t_player, t_card, event) : 0;
	}

	return 0;
}

static int effect_sacrifice_at_next_eot(int player, int card, event_t event)
{

	if( get_card_instance(player, card)->damage_target_player > -1 ){

		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( trigger_condition == TRIGGER_EOT && affect_me(player, card) && reason_for_trigger_controller == player ){
			if( instance->targets[1].player > 0 ){
				instance->targets[1].player--;
			}
			else{
				if(event == EVENT_TRIGGER){
					event_result |= RESOLVE_TRIGGER_MANDATORY;
				}
				else if(event == EVENT_RESOLVE_TRIGGER){
						if( ! check_state(p, c, STATE_OUBLIETTED) ){
							kill_card(p, c, KILL_SACRIFICE);
						}
						else{
							kill_card(player, card, KILL_EXILE);
						}
				}
			}
		}
	}

	return 0;
}

static void sacrifice_token_at_next_eot(token_generation_t* token, int blue_wall, int number)
{
    int legacy = create_targetted_legacy_effect(token->s_player, token->s_card, &effect_sacrifice_at_next_eot, token->t_player, blue_wall);

	if( current_phase == PHASE_DISCARD && legacy > -1){
		get_card_instance(token->s_player, legacy)->targets[1].player = 1;
	}
}

int card_tidal_wave(int player, int card, event_t event){
	/* CARD_ID_TIDAL_WAVE	2636
	Tidal Wave	|2|U
	Instant
	Create a 5/5 |Sblue Wall creature token with defender. Sacrifice it at the beginning of the next end step. */

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_WALL, &token);
		token.pow = 5;
		token.tou = 5;
		token.color_forced = COLOR_TEST_BLUE;
		token.key_plus = KEYWORD_DEFENDER;
		token.special_code_on_generation = &sacrifice_token_at_next_eot;
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY );
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

/* CARD_ID_TORRENT_OF_LAVA	2638
Torrent of Lava	|X|R|R
Sorcery
~ deals X damage to each creature without flying.
As long as ~ is on the stack, each creature has "|T: Prevent the next 1 damage that would be dealt to this creature by ~ this turn." */

int card_tropical_storm(int player, int card, event_t event){
	/* CARD_ID_TROPICAL_STORM	2640
	Tropical Storm	|X|G
	Sorcery
	~ deals X damage to each creature with flying and 1 additional damage to each |Sblue creature. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		new_damage_all(player, card, ANYBODY, get_card_instance(player, card)->info_slot, 0, &this_test);

		test_definition_t this_test2;
		default_test_definition(&this_test2, TYPE_CREATURE);
		this_test2.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
		new_damage_all(player, card, ANYBODY, 1, 0, &this_test2);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
}

int card_unseen_walker(int player, int card, event_t event){
	/* CARD_ID_UNSEEN_WALKER	2645
	Unseen Walker	|1|G
	Creature - Dryad 1/1
	|H2Forestwalk (This creature can't be blocked as long as defending player controls |Ha Forest.)
	|1|G|G: Target creature gains |H2forestwalk until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		if( current_turn == player && current_phase < PHASE_DECLARE_BLOCKERS && can_target(&td) ){
			ai_modifier = (count_subtype(1-player, TYPE_PERMANENT, get_hacked_subtype(player, card, SUBTYPE_FOREST)) ? 48 : -48);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card,
									0, 0, get_hacked_walk(player, card, KEYWORD_FORESTWALK), 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XG(1, 2), 0, &td,
										get_hacked_land_text(player, card, "Select target creature it gains %swalk.", SUBTYPE_FOREST));
}

int card_unyaro_griffin(int player, int card, event_t event){
	/* CARD_ID_UNYARO_GRIFFIN	2646
	Unyaro Griffin	|3|W
	Creature - Griffin 2/2
	Flying
	Sacrifice ~: Counter target |Sred instant or sorcery spell. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SPELL);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_RED);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		real_counter_a_spell(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_SPELL_ON_STACK, MANACOST0, 0, &td, NULL);
}

static const char* is_blocking_urborg_panther(int who_chooses, int player, int card,
											  int targeting_player, int targeting_card){
	if (is_blocking(card, targeting_card))
		return NULL;
	else
		return "must be blocking Urborg Panther";
}

static int check_for_feral_shadow_and_breathstealer(int player){
	return (check_battlefield_for_id(player, CARD_ID_FERAL_SHADOW)
			&& check_battlefield_for_id(player, CARD_ID_BREATHSTEALER));
}

int card_urborg_panther(int player, int card, event_t event){
	/* CARD_ID_URBORG_PANTHER	2647
	Urborg Panther	|2|B
	Creature - Nightstalker Cat 2/2
	|B, Sacrifice ~: Destroy target creature blocking ~.
	Sacrifice a creature named Feral Shadow, a creature named Breathstealer, and ~:
	 Search your library for a card named Spirit of the Night and put that card onto the battlefield. Then shuffle your library. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td2.extra = target_predicate_extra(is_blocking_urborg_panther);

	enum{
			CHOICE_SAC_DESTROY = 1,
			CHOICE_SAC_FETCH
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_SACRIFICE_ME|GAA_CAN_TARGET |GAA_LITERAL_PROMPT, MANACOST_B(1), 0, &td2,
										"Select target creature blocking Urborg Panther.") )
		{
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL)
		    && check_for_feral_shadow_and_breathstealer(player) )
		{
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int destroy_my_bl = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_B(1), 0, &td2,
										"Select target creature blocking Urborg Panther.");
        int sac_creatures = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL) &&
							check_for_feral_shadow_and_breathstealer(player);
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Sac this destroy blocker", destroy_my_bl, 5,
							"Sac to fetch", sac_creatures, 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SAC_DESTROY ){
			return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_B(1), 0, &td2,
												"Select target creature blocking Urborg Panther.");
		}

		if( choice == CHOICE_SAC_FETCH ){
			if( generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL) ){
				int i, ids[2] = { CARD_ID_FERAL_SHADOW, CARD_ID_BREATHSTEALER };
				int sac[2] = {-1, -1};
				test_definition_t test;
				new_default_test_definition(&test, TYPE_PERMANENT, "Select a Feral Shadow & a Breathstealer to sacrifice.");
				for (i = 0; i < 2; ++i){
					test.id = ids[i];

					sac[i] = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST | SAC_RETURN_CHOICE, &test);
					if (!sac[i]){
						cancel = 1;
						return 0;
					}
				}
				for (i = 0; i < 2; ++i){
					kill_card(BYTE2(sac[i]), BYTE3(sac[i]), KILL_SACRIFICE);
				}
				if( sac[i] > -1 ){
					state_untargettable(BYTE2(sac[i]), BYTE3(sac[i]), 0);
				}

				if( spell_fizzled != 1 ){
					kill_card(BYTE2(sac[0]), BYTE3(sac[0]), KILL_SACRIFICE);
					kill_card(BYTE2(sac[1]), BYTE3(sac[1]), KILL_SACRIFICE);
					kill_card(player, card, KILL_SACRIFICE);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC_DESTROY ){
			if( valid_target(&td2) ){
			    kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
		if( instance->info_slot == CHOICE_SAC_FETCH ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, 0, "Select a card named Spirit of the Night.");
			this_test.id = CARD_ID_SPIRIT_OF_THE_NIGHT;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
		}
	}

	return 0;
}

int card_ward_of_lights(int player, int card, event_t event){
	/* CARD_ID_WARD_OF_LIGHTS	2657
	Ward of Lights	|W|W
	Enchantment - Aura
	You may cast ~ as though it had flash. If you cast it any time a sorcery couldn't have been cast,
	  the controller of the permanent it becomes sacrifices it at the beginning of the next cleanup step.
	Enchant creature
	As ~ enters the battlefield, choose a color.
	Enchanted creature has protection from the chosen color. This effect doesn't remove ~. */

	if( event == EVENT_MODIFY_COST && ! can_sorcery_be_played(player, event) ){
		infinite_casting_cost();
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! can_sorcery_be_played(player, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			instance->targets[3].player = 141;
			instance->targets[3].card = current_turn;
			if( current_phase == PHASE_DISCARD ){
				instance->targets[3].card = 1-current_turn;
			}
			ai_modifier -= 16;
		}
	}

	if( get_card_instance(player, card)->targets[3].player == 141 && get_card_instance(player, card)->targets[3].card == current_turn &&
		current_phase == PHASE_CLEANUP ){
		kill_card(player, card, KILL_SACRIFICE);
	}

	if( this_effect_doesnt_remove_this(player, card, event) )
		return 0;

	if( event == EVENT_ABILITIES ){
		card_instance_t* inst = in_play(player, card);

		if( inst && inst->damage_target_card >= 0 && !is_humiliated(player, card, AL_STATIC) ){

			int p = inst->damage_target_player, c = inst->damage_target_card;

			if( affect_me(p, c) ){
				event_result |= inst->targets[1].card;	// Don't sleight protection
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->targets[1].card = select_a_protection(player);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return aura(player, card, event, NULL, NULL);
}

int card_wave_elemental(int player, int card, event_t event){
	/* CARD_ID_WAVE_ELEMENTAL	2659
	Wave Elemental	|2|U|U
	Creature - Elemental 2/3
	|U, |T, Sacrifice ~: Tap up to three target creatures without flying. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.illegal_abilities |= KEYWORD_FLYING;
	td.allow_cancel = 3;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_U(1), 0, &td, "TARGET_CREATURE");
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( can_sacrifice_this_as_cost(player, card) &&
		    generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_U(1), 0, NULL, NULL) )
		{
			if( pick_up_to_n_targets_noload(&td, "Select target creature without flying to tap.", 3)){
				kill_card(player, card, KILL_SACRIFICE);
				return 1;
			}
			else{
				 remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				tap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
	}

	return 0;
}

int card_wellspring(int player, int card, event_t event){
	/* CARD_ID_WELLSPRING	2660
	Wellspring	|1|G|W
	Enchantment - Aura
	Enchant land
	When ~ enters the battlefield, gain control of enchanted land until end of turn.
	At the beginning of your upkeep, untap enchanted land. You gain control of that land until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);
		int ench_player = instance->damage_target_player;
		int ench_card = instance->damage_target_card;

		gain_control_until_eot(player, card, ench_player, ench_card);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);
		int ench_player = instance->damage_target_player;
		int ench_card = instance->damage_target_card;

		untap_card(ench_player, ench_card);
	    gain_control_until_eot(player, card, ench_player, ench_card);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = 1-player;

	return targeted_aura_custom_prompt(player, card, event, &td, "Select target land.");
}

int card_zombie_mob(int player, int card, event_t event){
	/* CARD_ID_ZOMBIE_MOB	2668
	Zombie Mob	|2|B|B
	Creature - Zombie 2/0
	~ enters the battlefield with a +1/+1 counter on it for each creature card in your graveyard.
	When ~ enters the battlefield, exile all creature cards from your graveyard. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, count_graveyard_by_type(player, TYPE_CREATURE));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		const int *grave = get_grave(player);
		int count = count_graveyard(player)-1;
		while( count > -1 ){
				if( is_what(-1, grave[count], TYPE_CREATURE) ){
					rfg_card_from_grave(player, count);
				}
				count--;
		}
	}
	return 0;
}
