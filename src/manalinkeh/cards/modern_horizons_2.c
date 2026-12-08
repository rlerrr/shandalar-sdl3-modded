#include "manalink.h"

// Functions
static int evoke_with_cards_in_hand(int player, int card, event_t event, int color_test){


	if(event == EVENT_MODIFY_COST ){
		card_instance_t *instance = get_card_instance(player, card);
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_hand(player, c) && c != card && (get_color(player, c) & color_test) ){
				found = 1;
				break;
			}
		}
		if( found ){
			null_casting_cost(player, card);
			instance->eot_toughness0 = 1;
		}
		else{
			instance->eot_toughness0 = 0;
		}
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->eot_toughness0 == 1){
			int choice = 1;
			if( has_mana_to_cast_id(player, event, get_id(player, card) ) ){
				choice = do_dialog(player, player, card, -1, -1, " Play normally\n Evoke\n Cancel", 0);
			}
			if( choice == 0 ){
				charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else if( choice == 1 ){
					int fake_hand[100][2];
					int fh_count = 0;
					int c;
					for(c=0; c<active_cards_count[player]; c++){
						if( in_hand(player, c) && c != card && (get_color(player, c) & color_test) ){
							fake_hand[0][fh_count] = get_card_instance(player, c)->internal_card_id;
							fake_hand[1][fh_count] = c;
							fh_count++;
						}
					}
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_ANY, "Select a card to exile.");
					int selected = select_card_from_zone(player, player, fake_hand[0], fh_count, 0, AI_MIN_VALUE, -1, &this_test);
					if( selected > -1 ){
						rfg_card_in_hand(player, fake_hand[1][selected]);
						instance->eot_toughness1 = 1;
					}
					else{
						spell_fizzled = 1;
					}
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}

int one_or_more_p1_p1_counters_are_putted_on_me(int player, int card, event_t event){
	enable_xtrigger_flags |= ENABLE_XTRIGGER_1_1_COUNTERS;
	if( xtrigger_condition() == XTRIGGER_1_1_COUNTERS && affect_me(player, card) && player == reason_for_trigger_controller &&
		trigger_cause_controller == player && trigger_cause == card && !is_humiliated(player, card, AL_TRIG) )
	{
		if (event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		if (event == EVENT_RESOLVE_TRIGGER){
			return 1;
		}
	}
	return 0;
}

int basic_landcycling(int player, int card, event_t event, int cless, int black, int blue, int green, int red, int white){
	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND )
		return cycling(player, card, event, cless, black, blue, green, red, white);

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND )
		tutor_basic_land(player, 0, 0);
	return 0;
}

/*
static int is_target_of_spell_or_ability(int player, int card, event_t event){
		if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller ){
			int trig = 0;
			if( trigger_cause_controller != player && ! is_what(trigger_cause_controller, trigger_cause, TYPE_LAND) ){
				card_instance_t *instance = get_card_instance(trigger_cause_controller, trigger_cause);
				int i;
				for(i=0; i<instance->number_of_targets; i++){
					if( instance->targets[i].card == card && instance->targets[i].player == player ){
						trig = 1;
						break;
					}
				}
			}

			if( trig > 0 ){
				if(event == EVENT_TRIGGER){
					event_result |= 2;
				}
				else if(event == EVENT_RESOLVE_TRIGGER){
						int result = 0;
						SET_BYTE0(result) |= trigger_cause_controller;
						SET_BYTE1(result) |= trigger_cause;
						SET_BYTE2(result) |= 1; // Spell
						return result;
				}
			}
		}

		if ( stack_size >= 1){
			if( stack_data[stack_size - 1].generating_event != EVENT_RESOLVE_TRIGGER &&
				cards_data[stack_data[stack_size - 1].internal_card_id].id != 904 &&
				stack_cards[stack_size - 1].player != player
			  ){
				int trig = 0;
				card_instance_t *instance = get_card_instance(stack_cards[stack_size - 1].player, stack_cards[stack_size - 1].card);
				int i;
				for(i=0; i<instance->number_of_targets; i++){
					if( instance->targets[i].card == card && instance->targets[i].player == player ){
						trig = 1;
						break;
					}
				}
				if( trig == 1 ){
					int result = 0;
					SET_BYTE0(result) |= stack_cards[stack_size - 1].player;
					SET_BYTE1(result) |= stack_cards[stack_size - 1].card;
					SET_BYTE2(result) |= 2; // Activated or triggered ability
					return result;
				}
			}
		}
	return 0;
}
*/

static void ward_action(int player, int card, event_t event, int tcp, int tcc, int mode, int flags, int cless, int black, int blue, int green, int red, int white, int life_to_pay){
	int ca = 1;
	if( (flags & WARD_DISCARD) && hand_count[tcp] >= BYTE3(mode) ){
		int old_cancel = cancel;
		if( BYTE3(mode) > 1 )
			new_multidiscard(tcp, BYTE3(mode), DISC_CAUSED | DISC_OPTIONAL, player);
		else
			discard(tcp, DISC_CAUSED | DISC_OPTIONAL, player);
		if( cancel != 1 )
			ca = 0;
		cancel = old_cancel;
	}
	if( life_to_pay && can_pay_life(tcp, life_to_pay) ){
		char buffer[100];
		scnprintf(buffer, 100, "Pay %d life", life_to_pay);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_WHO_CHOOSES(tcp),
							buffer, 1, life[tcp]-life_to_pay < 6 ? 5 : 20,
							"Decline", 1, 10);
		if( choice == 1 ){
			lose_life(tcp, life_to_pay);
			ca = 0;
		}
	}
	if( cless > 0 || black > 0 || blue > 0 || green > 0 || red > 0 || white > 0){
		if( has_mana_multi(tcp, cless, black, blue, green, red, white) && charge_mana_multi(tcp, cless, black, blue, green, red, white) )
			ca = 0;
	}

	if( ca && mode == 1 )
		real_counter_a_spell(player, card, tcp, tcc);
	if( ca && mode == 2 )
		raw_counter_activated_ability(tcp, tcc);
}

static int check_targets_for_ward(int player, int card, int ctc_player, int ctc_card, int t_player, int t_card, type_t type, subtype_t subtype, int flags){
	card_instance_t *instance = get_card_instance(ctc_player, ctc_card);
	int i;
	for(i=0; i<instance->number_of_targets; i++){
		if( instance->targets[i].player != t_player )
			continue;
		if( instance->targets[i].card == -1 )	// No cards yet that give Ward to a player
			continue;
		if( t_card != -1 && instance->targets[i].card != t_card )
			continue;
		if( (flags & WARD_GRANTED_EXLUDE_SOURCE) && instance->targets[i].player == player && instance->targets[i].card == card  )
			continue;
		if( type && ! is_what(instance->targets[i].player, instance->targets[i].card, type) )
			continue;
		if( subtype && ! has_subtype(instance->targets[i].player, instance->targets[i].card, subtype) )
			continue;
		return 1;
	}
	return 0;
}

void ward_granted(int player, int card, event_t event, int t_player, int t_card, type_t type, subtype_t subtype, int flags, int cless, int black, int blue, int green, int red, int white, int life_to_pay){
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller ){
		if(event == EVENT_TRIGGER){
			if( ! is_what(trigger_cause_controller, trigger_cause, TYPE_LAND) && trigger_cause_controller == 1-t_player ){
				int trig = check_targets_for_ward(player, card, trigger_cause_controller, trigger_cause, t_player, t_card, type, subtype, flags);
				event_result |= (trig > 0 ? RESOLVE_TRIGGER_MANDATORY : RESOLVE_TRIGGER_0);
			}
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				ward_action(player, card, event, trigger_cause_controller, trigger_cause, 1, flags, cless, black, blue, green, red, white, life_to_pay);
		}
	/*	if ( stack_size >= 1){
			if( stack_data[stack_size - 1].generating_event != EVENT_RESOLVE_TRIGGER &&
				cards_data[stack_data[stack_size - 1].internal_card_id].id != 904 &&
				stack_cards[stack_size - 1].player == 1-t_player
			  ){
				int trig = check_targets_for_ward(player, card, stack_cards[stack_size - 1].player, stack_cards[stack_size - 1].card, t_player, t_card, type, subtype, flags);
				if( trig == 1 ){
					ward_action(player, card, event, stack_cards[stack_size - 1].player, stack_cards[stack_size - 1].card, 2, flags, cless, black, blue, green, red, white, life_to_pay);
				}
			}
		} */
	}
}

void ward(int player, int card, event_t event, int flags, int cless, int black, int blue, int green, int red, int white, int life_to_pay){
	ward_granted(player, card, event, player, card, 0, 0, flags, cless, black, blue, green, red, white, life_to_pay);
}

void ward_mana(int player, int card, event_t event, int cless, int black, int blue, int green, int red, int white){
	return ward(player, card, event, 0, cless, black, blue, green, red, white, 0);
}

void ward_life(int player, int card, event_t event, int life_to_pay){
	return ward(player, card, event, 0, MANACOST0, life_to_pay);
}

void ward_discard(int player, int card, event_t event){
	return ward(player, card, event, WARD_DISCARD, MANACOST0, 0);
}

void ward_multidiscard(int player, int card, event_t event, int number_to_discard){
	return ward(player, card, event, WARD_DISCARD | number_to_discard<<24, MANACOST0, 0);
}

int enrage(int player, int card, event_t event){
// Whenever ~ is dealt damage, [do something]
	return damage_dealt_to_me_arbitrary(player, card, event, 0, player, card);
}
// Cards

int card_abiding_grace(int player, int card, event_t event){
/* CARD_ID_ABIDING_GRACE	22950 == 0x2012ac7
Abiding Grace	|2|W
Enchantment
At the beginning of your end step, choose one -
* You gain 1 life.
* Return target creature card with mana value 1 from your graveyard to the battlefield. */
	if( eot_trigger(player, card, event) && current_turn == player ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature with CMC 1 or less.");
		test.cmc = 2;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		int choice = 1;
		if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
			choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
						"Gain 1 life", 1, life[player] < 6 ? 30 : 10,
						"Reanimate", 1, 20);
		}
		if( choice == 1 )
			gain_life(player, 1);
		if( choice == 2 )
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &test);
	}

	return global_enchantment(player, card, event);
}

static int count_lands_in_play_and_in_hand(int player){
	int result = 0;
	int c;
	for(c=0; c<active_cards_count[player]; c++)
		if( is_what(player, c, TYPE_LAND) && (in_hand(player, c) || in_play(player, c)) )
			result++;
	return result;
}
int card_abundant_harvest(int player, int card, event_t event){
/* CARD_ID_ABUNDANT_HARVEST	22951 == 0x2012acc
Abundant Harvest	|G
Sorcery
Choose land or nonland. Reveal cards from the top of your library until you reveal a card of the chosen kind. Put that card into your hand and the rest on the bottom of your library in a random order. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 20;
		if( count_lands_in_play_and_in_hand(player) < 6 )
			ai_modifier += 30;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
							"Land", 1, count_lands_in_play_and_in_hand(player) < 6 ? 30 : 10,
							"Nonland", 1, 20);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		if( choice == 2 )
			this_test.type_flag = DOESNT_MATCH;
		reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_ADD_TEST_TO_HAND | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* CARD_ID_ACADEMY_MANUFACTOR	22952 == vanilla + the code inside "token_generation.c"
Academy Manufactor	|3
Artifact Creature - Assembly-Worker 1/3
If you would create a Clue, Food, or Treasure token, instead create one of each. */

/* CARD_ID_AEROMOEBA	22953 == 0x2008efa card_aquamoeba
Aeromoeba	|3|U
Creature - Elemental Beast 2/4
Flying
Discard a card: Switch ~'s power and toughness until end of turn. */

int card_aeve_progenitor_ooze(int player, int card, event_t event){
/* CARD_ID_AEVE_PROGENITOR_OOZE	22954 == 0x2012ad1
Aeve, Progenitor Ooze	|2|G|G|G
Legendary Creature - Ooze 2/2
Storm (When you cast this spell, copy it for each spell cast before it this turn. Copies become tokens.)
~ isn't legendary if it's a token.
~ enters the battlefield with a +1/+1 counter on it for each other Ooze you control. */

	if (QUERYING(QUERY_STORM))
		return 1;

	check_legend_rule(player, card, event);

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && is_token(player, card) ){
		remove_a_subtype(player, card, SUBTYPE_LEGEND);
	}

	// From enters_the_battlefield_with_counters(), but change the event so the original can see the copies in play.
	// Not ideal, but the alternative is rewriting put_card_on_stack3(), which we're not ready to do yet.
	if( (event == EVENT_THIS_SPELL_CAST || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && affect_me(player, card) &&
		! check_special_flags2(player, card, SF2_FACE_DOWN_DUE_TO_MANIFEST)
	  ){
		int number = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++)
			if( c != card && in_play(player, c) && has_subtype(player, c, SUBTYPE_OOZE) )
				number++;
		++hack_silent_counters;
		add_counters(player, card, player, card, COUNTER_P1_P1, number);
		--hack_silent_counters;
	}

	return 0;
}

int card_altar_of_the_goyf(int player, int card, event_t event){
/* CARD_ID_ALTAR_OF_THE_GOYF	22955 == 0x2012ad6
Altar of the Goyf	|5
Tribal Artifact - Lhurgoyf
Whenever a creature you control attacks alone, it gets +X/+X until end of turn, where X is the number of card types among cards in all graveyards.
Lhurgoyf creatures you control have trample. */

	store_attackers(player, card, event, DAT_ATTACKS_ALONE|DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int attacker = BYTE0(instance->targets[2].player);
		int pump = count_types_in_grave(ANYBODY);
		if (in_play(player, attacker))
			pump_until_eot(player, card, player, attacker, pump, pump);
	}
	boost_creature_type(player, card, event, SUBTYPE_LHURGOYF, 0, 0, KEYWORD_TRAMPLE, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	return 0;
}

int card_arcbound_javelineer(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_JAVELINEER	22956 == 0x2012adb
Arcbound Javelineer	|W
Artifact Creature - Soldier 0/1
|T, Remove X +1/+1 counters from ~: It deals X damage to target attacking or blocking creature.
Modular 1 (This creature enters the battlefield with a +1/+1 counter on it. When it dies, you may put its +1/+1 counters on target artifact creature.) */

	if( ! IS_GAA_EVENT(event) ){
		return modular(player, card, event, 1);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	DECL_INST();

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST0, 0, &td, NULL);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GS_LITERAL_PROMPT, MANACOST0, 0, &td, "Select target attacking or blocking creature.");
		if( spell_fizzled != 1 ){
			int acc_toughnes = get_toughness(inst->targets[0].player, inst->targets[0].card) - get_card_instance(inst->targets[0].player, inst->targets[0].card)->damage_on_card;
			int amount = MIN(count_counters(player, card, COUNTER_P1_P1), acc_toughnes);
			if( player == HUMAN )
				amount = choose_a_number(HUMAN, "How many +1/+1 counters you want to remove?", count_1_1_counters(player, card));
			if( amount < 0 || amount > count_counters(player, card, COUNTER_P1_P1) ){
				spell_fizzled = 1;
				return 0;
			}
			set_inst_info(inst, CARD_ID_ARCBOUND_JAVELINEER, amount, 0);
			remove_counters(player, card, player, card, COUNTER_P1_P1, amount);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, inst_info(inst, CARD_ID_ARCBOUND_JAVELINEER).data);
		}
	}

	return 0;
}

int card_arcbound_mouser(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_MOUSER	22957 == 0x2012ae0
Arcbound Mouser	|W
Artifact Creature - Cat 0/0
Lifelink
Modular 1 (This creature enters the battlefield with a +1/+1 counter on it. When it dies, you may put its +1/+1 counters on target artifact creature.) */
	lifelink(player, card, event);
	return modular(player, card, event, 1);
}

int card_arcbound_prototype(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_PROTOTYPE	22958 == 0x2012ae5
Arcbound Prototype	|1|W
Artifact Creature - Assembly-Worker 0/0
Modular 2 (This creature enters the battlefield with two +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.) */
	return modular(player, card, event, 2);
}

int card_arcbound_shikari(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_SHIKARI	22959 == 0x2012aea
Arcbound Shikari	|1|R|W
Artifact Creature - Cat Soldier 0/0
First strike
When ~ enters the battlefield, put a +1/+1 counter on each other artifact creature you control.
Modular 2 (This creature enters the battlefield with two +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.) */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int c;
		for(c=0; c<active_cards_count[player]; c++)
			if( c != card && in_play(player, c) && is_what(player, c, TYPE_ARTIFACT) && is_what(player, c, TYPE_CREATURE) )
				add_1_1_counter(player, card, player, c);
	}

	return modular(player, card, event, 2);
}

int card_arcbound_slasher(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_SLASHER	22960 == 0x2012aef
Arcbound Slasher	|4|R
Artifact Creature - Cat 0/0
Modular 4 (This creature enters the battlefield with four +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.)
Riot (This creature enters the battlefield with your choice of an additional +1/+1 counter or haste.) */
	riot(player, card, event);
	return modular(player, card, event, 4);
}

int card_arcbound_tracker(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_TRACKER	22961 == 0x2012af4
Arcbound Tracker	|2|R
Artifact Creature - Dog 0/0
Menace
Modular 2 (This creature enters the battlefield with two +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.)
Whenever you cast a spell other than your first spell each turn, put a +1/+1 counter on ~. */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "storm" section

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( event != EVENT_TRIGGER || get_spell_cast_ordinal(trigger_cause_controller, trigger_cause) > 1 ){
			sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);
		}
	}

	if( event == EVENT_SP_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	return modular(player, card, event, 2);
}

int card_arcbound_whelp(int player, int card, event_t event){
/* CARD_ID_ARCBOUND_WHELP	22962 == 0x2012af9
Arcbound Whelp	|3|R
Artifact Creature - Dragon 0/0
Flying
|R: ~ gets +1/+0 until end of turn.
Modular 2 (This creature enters the battlefield with two +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.) */
	return modular(player, card, event, 2) | generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1, 0);
}

int card_archfiend_of_sorrows(int player, int card, event_t event){
/* CARD_ID_ARCHFIEND_OF_SORROWS	22963 == 0x2012afe
Archfiend of Sorrows	|5|B|B
Creature - Demon 4/5
Flying
When ~ enters the battlefield, creatures your opponents control get -2/-2 until end of turn.
Unearth |3|B|B (|3|B|B: Return this card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of the next end step or if it would leave the battlefield. Unearth only as a sorcery.) */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "activated ability in grave" section
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		pump_creatures_until_eot(player, card, 1-player, 0, -2, -2, 0, 0, NULL);
	}

	return unearth(player, event, MANACOST_XB(3, 2));
}

static void archon_of_cruelty_effect(int player, int card){
	if( opponent_is_valid_target(player, card) ){
		player_sacrifices_a_permanent(player, card, 1-player, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, SAC_CAUSED);
		new_multidiscard(1-player, 1, player, DISC_CAUSED);
		lose_life(1-player, 3);
		draw_cards(player, 1);
		gain_life(player, 3);
	}
}
int card_archon_of_cruelty(int player, int card, event_t event){
/* CARD_ID_ARCHON_OF_CRUELTY	22964 == 0x2012b03
Archon of Cruelty	|6|B|B
Creature - Archon 6/6
Flying
Whenever ~ enters the battlefield or attacks, target opponent sacrifices a creature or planeswalker, discards a card, and loses 3 life. You draw a card and gain 3 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY || event == EVENT_ETB_ABILITY ){
		archon_of_cruelty_effect(player, card);
	}

	return 0;
}

static const char* doesnt_have_p1_p1_counter_and_can_be_activated(int who_chooses, int player, int card, int source_player, int source_card){

	if( count_1_1_counters(player, card) )
		return "must not have +1/+1 counters.";

	if( !can_use_activated_abilities(player, card) )
		return "this can't use activated abilities.";

	return NULL;
}
int card_arcus_acolyte(int player, int card, event_t event){
/* CARD_ID_ARCUS_ACOLYTE	22965 == 0x2012b08
Arcus Acolyte	|G|W
Creature - Human Cleric Archer 2/2
Reach, lifelink
Outlast |GW (|GW, |T: Put a +1/+1 counter on this creature. Outlast only as a sorcery.)
Each other creature you control without a +1/+1 counter on it has outlast |GW. */

	lifelink(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_state = TARGET_STATE_SUMMONING_SICK | TARGET_STATE_TAPPED;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION | TARGET_SPECIAL_NOT_ME;
    td.extra = target_predicate_extra(doesnt_have_p1_p1_counter_and_can_be_activated);
    td.illegal_abilities = 0;
	td.allowed_controller = td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		int result = 0;
		if( can_sorcery_be_played(player, event) ){
			int c1 = get_cost_mod_for_activated_abilities(player, card, MANACOST_G(1));
			if( has_mana_hybrid(player, 1, COLOR_GREEN, COLOR_WHITE, c1) ){
				result = generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
			}
			int c;
			for(c=0; c < active_cards_count[player]; c++)
				if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && ! check_state(player, c, STATE_TAPPED | STATE_SUMMON_SICK) && ! is_humiliated(player, c, AL_NM_ACT) ){
					c1 = get_cost_mod_for_activated_abilities(player, c, MANACOST_G(1));
					if( has_mana_hybrid(player, 1, COLOR_GREEN, COLOR_WHITE, c1) ){
						result |= 1;
						break;
					}
				}
		}
		return result;
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = instance->mode = 0;
		int abils[2] = { generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL), 0};
		int c;
		for(c=0; c < active_cards_count[player]; c++)
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && ! check_state(player, c, STATE_TAPPED | STATE_SUMMON_SICK) && ! is_humiliated(player, c, AL_NM_ACT) ){
				int c1 = get_cost_mod_for_activated_abilities(player, c, MANACOST_G(1));
				if( has_mana_hybrid(player, 1, COLOR_GREEN, COLOR_WHITE, c1) ){
					abils[1] = 1;
					break;
				}
			}
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
							"Outlast", abils[0], 10,
							"Another creature outlasts", abils[1], 20);
		if( choice == 1 ){
			int c1 = get_cost_mod_for_activated_abilities(player, card, MANACOST_G(1));
			if( charge_mana_hybrid(player, card, 1, COLOR_GREEN, COLOR_WHITE, c1) )
				generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
		}
		if( choice == 2 ){
			if( new_pick_target(&td, "Select anothe untapped, nonsick creature you control without +1/+1 counters.", 0, GS_LITERAL_PROMPT) ){
				int c1 = get_cost_mod_for_activated_abilities(instance->targets[0].player, instance->targets[0].card, MANACOST_G(1));
				if( charge_mana_hybrid(player, card, 1, COLOR_GREEN, COLOR_WHITE, c1) ){
					generic_activated_ability(instance->targets[0].player, instance->targets[0].card, event, GAA_UNTAPPED | GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
					instance->number_of_targets = 0;
				}
			}
		}
		if( spell_fizzled != 1 )
			instance->mode = choice;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->mode == 1 && in_play(instance->parent_controller, instance->parent_card) )
			add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
		if( instance->mode == 2 && in_play(instance->targets[0].player, instance->targets[0].card) )
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
	}

	return 0;
}

int card_asmoranomardicadaistinaculdacar(int player, int card, event_t event){
/* CARD_ID_ASMORANOMARDICADAISTINACULDACAR	22966 == 0x2012b0d
Asmoranomardicadaistinaculdacar	""
Legendary Creature - Human Wizard 3/3
As long as you've discarded a card this turn, you may pay |BR to cast this spell.
When ~ enters the battlefield, you may search your library for a card named The Underworld Cookbook, reveal it, put it into your hand, then shuffle.
Sacrifice two Foods: Target creature deals 6 damage to itself. */

	check_legend_rule(player, card, event);
	if( event == EVENT_MODIFY_COST && affect_me(player, card) ){
		int can_be_played = 0;
		if( get_trap_condition(player, TRAP_DISCARDED_CARDS) ){
			int c1 = get_updated_casting_cost(player, card, -1, event, 0);
			if( has_mana_hybrid(player, 1, COLOR_BLACK, COLOR_RED, c1) )
				can_be_played = get_card_instance(player, card)->info_slot = 1;
		}
		if( ! can_be_played ){
			infinite_casting_cost();
			get_card_instance(player, card)->info_slot = 0;
		}
		else{
			null_casting_cost(player, card);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) && ! is_token(player, card) &&
		! check_special_flags(player, card, SF_PLAYED_FOR_FREE) )
		{
			if( get_card_instance(player, card)->info_slot == 1 ){
				charge_mana_hybrid(player, card, 1, COLOR_BLACK, COLOR_RED, 0);
			}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card named The Underworld Cookbook.");
		test.id = CARD_ID_THE_UNDERWORLD_COOKBOOK;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		test_definition_t test2;
		default_test_definition(&test2, TYPE_PERMANENT);
		test2.subtype = SUBTYPE_FOOD;
		test2.qty = 2;
		if( new_can_sacrifice_as_cost(player, card, &test2) ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td2, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test2;
		new_default_test_definition(&test2, TYPE_PERMANENT, "Select a Food to sacrifice.");
		test2.subtype = SUBTYPE_FOOD;

		int sacs[2] = {-1};
		int i;
		for(i=0; i<2; i++){
			sacs[i] = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test2);
			if( ! sacs[i] ){
				break;
			}
		}
		for(i=0; i<2; i++){
			if( sacs[i] ){
				state_untargettable(BYTE2(sacs[i]), BYTE3(sacs[i]), 0);
			}
			else{
				spell_fizzled = 1;
			}
		}
		if( spell_fizzled != 1 )
			generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td2, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			for(i=0; i<2; i++){
				kill_card(BYTE2(sacs[i]), BYTE3(sacs[i]), KILL_SACRIFICE);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 6, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_bannerhide_krushok(int player, int card, event_t event){
/* CARD_ID_BANNERHIDE_KRUSHOK	22967 == 0x2012b12
Bannerhide Krushok	|3|G
Creature - Beast 4/4
Trample
Reinforce 2-|1|G (|1|G, Discard this card: Put two +1/+1 counters on target creature.)
Scavenge |5|G|G (|5|G|G, Exile this card from your graveyard: Put a number of +1/+1 counters equal to this card's power on target creature. Scavenge only as a sorcery.) */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "Cards with activated abilities in graveyard / hand" section

	if( IS_ACTIVATING_FROM_HAND(event)  ){
		return reinforce(player, card, event, 2, MANACOST_XG(1, 1));
	}

	return scavenge(player, card, event, MANACOST_XG(5, 2));
}

int card_barbed_spike(int player, int card, event_t event){
/* CARD_ID_BARBED_SPIKE	22968 == 0x2012b17
Barbed Spike	|1|W
Artifact - Equipment
When ~ enters the battlefield, create a 1/1 colorless Thopter artifact creature token with flying, then attach ~ to it.
Equipped creature gets +1/+0.
Equip |2 */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_THOPTER, &token);
		token.pow = token.tou = 1;
		token.key_plus = KEYWORD_FLYING;
		token.action = TOKEN_ACTION_EQUIP;
		generate_token(&token);
	}

	return vanilla_equipment(player, card, event, 2, 1, 0, 0, 0);
}

int card_batterbone(int player, int card, event_t event){
/* CARD_ID_BATTERBONE	22969 == 0x2012b1c
Batterbone	|2
Artifact - Equipment
Living weapon (When this Equipment enters the battlefield, create a 0/0 black Phyrexian Germ creature token, then attach this to it.)
Equipped creature gets +1/+1 and has vigilance and lifelink.
Equip |5 */

	if( is_equipping(player, card) ){
		return vanilla_equipment(player, card, event, 5, 1, 1, 0, SP_KEYWORD_VIGILANCE | SP_KEYWORD_LIFELINK);
	}

	return living_weapon(player, card, event, 5);
}

int card_battle_plan(int player, int card, event_t event){
/* CARD_ID_BATTLE_PLAN	22970 == 0x2012b21
Battle Plan	|3|R
Enchantment
At the beginning of combat on your turn, target creature you control gets +2/+0 until end of turn.
Basic landcycling |1|R (|1|R, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.) */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "Cards with activated abilities in graveyard / hand" section

	if( IS_ACTIVATING_FROM_HAND(event) )
		return basic_landcycling(player, card, event, MANACOST_XR(1, 1));

	if (beginning_of_combat(player, card, event, player))
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target creature you control.", 0, 1| GS_LITERAL_PROMPT) )
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0);
	}

	return global_enchantment(player, card, event);
}

int card_blacksmiths_skill(int player, int card, event_t event){
/* CARD_ID_BLACKSMITHS_SKILL	22971 == 0x2012b26
Blacksmith's Skill	|W
Instant
Target permanent gains hexproof and indestructible until end of turn. If it's an artifact creature, it gets +2/+2 until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			int pump = 0;
			if( is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) && is_what(instance->targets[0].player, instance->targets[0].card, TYPE_ARTIFACT) )
				pump = 2;
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, pump, pump, 0, SP_KEYWORD_HEXPROOF | SP_KEYWORD_INDESTRUCTIBLE);
		}
		kill_card(player, card, KILL_BURY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
}

int card_blazing_rootwalla(int player, int card, event_t event){
/* CARD_ID_BLAZING_ROOTWALLA	22972 == 0x2012b2b
Blazing Rootwalla	|R
Creature - Lizard 1/1
|R: ~ gets +2/+0 until end of turn. Activate only once each turn.
Madness |0 (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */

	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST0);
	}

	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_ONCE_PER_TURN, MANACOST_R(1), 0, NULL, NULL) ){
			return 2;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		return generic_shade(player, card, event, 0, MANACOST_R(1), 2, 0, 0, 0);
	}

	return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST_R(1), 0, NULL, NULL);
}

int card_blessed_respite(int player, int card, event_t event){
/* CARD_ID_BLESSED_RESPITE	22973 == 0x2012b30
Blessed Respite	|1|G
Instant
Target player shuffles their graveyard into their library. Prevent all combat damage that would be dealt this turn. */
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( current_turn == player ){
			td.preferred_controller = player;
			if( current_phase >= PHASE_MAIN2 )
				ai_modifier += count_graveyard(player)*5;
			else
				ai_modifier -= 50;
		}
		else{
			td.preferred_controller = 1-player;
			if( current_phase <= PHASE_AFTER_BLOCKING ){
				ai_modifier += count_graveyard(player)*5;
				int c;
				for(c=0; c<active_cards_count[1-player]; c++)
					if( in_play(1-player, c) && is_attacking(1-player, c) )
						ai_modifier += 10;
			}
			else
				ai_modifier -= 50;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			reshuffle_grave_into_deck(instance->targets[0].player, 0);
			return card_fog(player, card, event);
		}
		kill_card(player, card, KILL_BURY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_bloodbraid_marauder(int player, int card, event_t event){
/* CARD_ID_BLOODBRAID_MARAUDER	22974 == 0x2012b35
Bloodbraid Marauder	|1|R
Creature - Human Berserker 3/1
~ can't block.
Delirium - This spell has cascade as long as there are four or more card types among cards in your graveyard. (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.) */

	cannot_block(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) && delirium(player) )
		cascade(player, card, event);

	return 0;
}

int blossoming_calm_effect(int player, int card, event_t event){
	if( event == EVENT_ABILITIES && affect_me(player, card) )
		player_bits[player] |= PB_PLAYER_HAS_HEXPROOF;
	if( event == EVENT_CAN_SKIP_TURN && current_turn == player )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_blossoming_calm(int player, int card, event_t event){
/* CARD_ID_BLOSSOMING_CALM	22975 == 0x2012b3a
Blossoming Calm	|W
Instant
You gain hexproof until your next turn. You gain 2 life.
Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.) */

	if( event == EVENT_RESOLVE_SPELL ){
		create_legacy_effect(player, card, &blossoming_calm_effect);
		gain_life(player, 2);
		rebound(player, card);
	}

	return basic_spell(player, card, event);
}

int card_bone_shards(int player, int card, event_t event){
/* CARD_ID_BONE_SHARDS	22976 == 0x2012b3f
Bone Shards	|B
Sorcery
As an additional cost to cast this spell, sacrifice a creature or discard a card.
Destroy target creature or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_CAST && (hand_count[player] > 1 || new_can_sacrifice_as_cost(player, card, &test)) )
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
								"Sac a creature", 1, count_subtype(player, TYPE_CREATURE, -1) * 10,
								"Discard a card", 1, 30);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		int sac = -1;
		if( choice == 1 ){
			sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac){
				cancel = 1;
				return 0;
			}
		}
		if( choice == 2 ){
			discard(player, 0, 0);
		}
		generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);
		if( sac > - 1 ){
			if( spell_fizzled != 1 )
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			else
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_bottle_golems(int player, int card, event_t event){
/* CARD_ID_BOTTLE_GOLEMS	22977 == 0x2012b44
Bottle Golems	|4
Artifact Creature - Golem 3/3
Trample
When ~ dies, you gain life equal to its power. */
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		gain_life(player, get_power(player, card));
	return 0;
}

int card_brainstone(int player, int card, event_t event){
/* CARD_ID_BRAINSTONE	22978 == 0x2012b49
Brainstone	|1
Artifact
|2, |T, Sacrifice ~: Draw three cards, then put two cards from your hand on top of your library in any order. */

	if( event == EVENT_ACTIVATE )
		ai_modifier += 70-(hand_count[player]*10);

	if( event == EVENT_RESOLVE_ACTIVATION){
		draw_cards(player, 3);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on top.");

		int tpb = MIN(2, hand_count[player]);
		while( tpb > 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				if( selected != -1 ){
					put_on_top_of_deck(player, selected);
					tpb--;
				}
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

int card_break_ties(int player, int card, event_t event){
/* CARD_ID_BREAK_TIES	22979 == 0x2012b4e
Break Ties	|2|W
Instant
Choose one -
* Destroy target artifact.
* Destroy target enchantment.
* Exile target card from a graveyard.
Reinforce 1-|W (|W, Discard this card: Put a +1/+1 counter on target creature.) */
	if( IS_ACTIVATING_FROM_HAND(event)  ){
		return reinforce(player, card, event, 1, MANACOST_W(1));
	}

	return card_return_to_nature(player, card, event);
}

static int can_produce_colorless(int player, int card){
	return (get_card_instance(player, card)->card_color & (COLOR_TEST_ARTIFACT|COLOR_TEST_COLORLESS));
}
static int is_snow_or_can_produce_colorless(int iid, intptr_t val, int player, int card){
	if( has_subtype(player, card, SUBTYPE_SNOW) )
		return 1;
	if( can_produce_colorless(player, card) )
		return 1;
	return 0;
}
static const char* target_is_snow_or_can_produce_colorless(int who_chooses, int player, int card, int source_player, int source_card){
	if( is_snow_or_can_produce_colorless(-1, -1, player, card) )
		return NULL;
	return "must be snow or should produce |C";
}
int card_break_the_ice(int player, int card, event_t event){
/* CARD_ID_BREAK_THE_ICE	22980 == 0x2012b53
Break the Ice	|B|B
Sorcery
Destroy target land that is snow or could produce |C.
Overload |4|B|B (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.") */
	if( IS_GS_EVENT(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(target_is_snow_or_can_produce_colorless);

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_CAST ){
			if( basic_spell(player, card, event) ){
				if( instance->info_slot == 1 ){
					return 1;
				}
				return can_target(&td);
			}
		}

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			int result = 1;
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				result = pay_overload(player, card, MANACOST_XB(4, 2));
			}
			if( result == 1 ){
				new_pick_target(&td, "Select land that is snow or could produce |C.", 0, 1 | GS_LITERAL_PROMPT);
				if(	spell_fizzled == 1 ){
					return 0;
				}
			}
			instance->info_slot |= result;
		}

		if( event == EVENT_RESOLVE_SPELL ){
			if( instance->info_slot & 2 ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_LAND);
				this_test.special_selection_function = &is_snow_or_can_produce_colorless;
				new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
			}
			else{
				if( valid_target(&td) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return overload(player, card, event, MANACOST_XB(4, 2));
}

int card_breathless_knight(int player, int card, event_t event){
/* CARD_ID_BREATHLESS_KNIGHT	22981 == 0x2012b58
Breathless Knight	|1|W|B
Creature - Spirit Knight 2/2
Flying, lifelink
Whenever ~ or another creature enters the battlefield under your control, if that creature entered from a graveyard or you cast it from a graveyard, put a +1/+1 counter on ~. */

	lifelink(player, card, event);
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) )
		if( check_special_flags(trigger_cause_controller, trigger_cause, SF_PLAYED_FROM_GRAVE) || check_special_flags3(trigger_cause_controller, trigger_cause, SF3_REANIMATED) )
			etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_ETB_ABILITY )
		add_1_1_counter(player, card, player, card);

	return 0;
}

int card_breyas_apprentice(int player, int card, event_t event){
/* CARD_ID_BREYAS_APPRENTICE	22982 == 0x2012b5d
Breya's Apprentice	|2|R
Artifact Creature - Human Artificer 2/3
When ~ enters the battlefield, create a 1/1 colorless Thopter artifact creature token with flying.
|T, Sacrifice an artifact: Choose one -
* Exile the top card of your library. Until the end of your next turn, you may play that card.
* Target creature gets +2/+0 until end of turn. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_THOPTER, &token);
		token.pow = token.tou = 1;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
	}

	if (!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ARTIFACT, "Select an artifact to sacrifice.");

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, TYPE_ARTIFACT, &test, SARV_0);
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int abils[3] = {0, can_target(&td), 1};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
						"+2/+0 to target creature", abils[1], current_phase >= PHASE_DECLARE_ATTACKERS && current_phase <= PHASE_AFTER_BLOCKING ? 20 : 0,
						"Play from library", abils[2], 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		if( choice == 1 )
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		if( spell_fizzled != 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				if( choice == 1 ){
					if( is_attacking(instance->targets[0].player, instance->targets[0].card) || is_blocking(instance->targets[0].player, instance->targets[0].card) )
						ai_modifier += 40;
				}
				if( choice == 2 ){
					ai_modifier += 70-(hand_count[player]+1)*10 ;
				}
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;
				instance->mode = choice;
			}
			else{
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
				spell_fizzled = 1;
			}
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			spell_fizzled = 1;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 && valid_target(&td) )
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 2, 0);
		if( choice == 2 )
			exile_top_x_card_you_may_play_them(player, card, 1, NULL, player, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);
	}
	return 0;
}

int card_burdened_aerialist(int player, int card, event_t event){
/* CARD_ID_BURDENED_AERIALIST	22983 == 0x2012b62
Burdened Aerialist	|2|U
Creature - Human Pirate 3/1
When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Whenever you sacrifice a token, ~ gains flying until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t* affected = in_play(affected_card_controller, affected_card);
		if( affected && affected_card_controller == player && affected_card != card &&
			is_what(affected_card_controller, affected_card, TYPE_PERMANENT) &&
			affected->kill_code == KILL_SACRIFICE && is_token(affected_card_controller, affected_card) &&
			!check_special_flags(affected_card_controller, affected_card, SF_KILL_STATE_BASED_ACTION) )
		{
			card_instance_t *instance = get_card_instance(player, card);
			if( instance->targets[11].player < 0 ){
				instance->targets[11].player = 0;
			}
			SET_BYTE0(instance->targets[11].player)++;
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result ){
		pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_FLYING, SP_KEYWORD_0);
	}

	return 0;
}

int card_cabal_initiate(int player, int card, event_t event){
/* CARD_ID_CABAL_INITIATE	22984 == 0x2012b67
Cabal Initiate	|1|B
Creature - Human Warlock 2/1
Discard a card: ~ gains lifelink until end of turn.
Threshold - ~ gets +1/+2 as long as seven or more cards are in your graveyard. */

	if( event == EVENT_POWER && affect_me(player, card) && has_threshold(player) && ! is_humiliated(player, card, AL_STATIC) )
		event_result++;
	if( event == EVENT_TOUGHNESS && affect_me(player, card) && has_threshold(player) && ! is_humiliated(player, card, AL_STATIC) )
		event_result+=2;

	if( ! IS_GAA_EVENT(event) )
		return 0;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			if( check_for_special_ability(player, card, SP_KEYWORD_LIFELINK) )
				ai_modifier -= 12;
			else if( is_attacking(player, card) || is_blocking(player, card) )
				ai_modifier += 100-(life[player] * 5);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, KEYWORD_0, SP_KEYWORD_LIFELINK);
	}

	return 0;
}

int card_calibrated_blast(int player, int card, event_t event){
/* CARD_ID_CALIBRATED_BLAST	22985 == 0x2012b6c
Calibrated Blast	|2|R
Instant
Reveal cards from the top of your library until you reveal a nonland card. Put the revealed cards on the bottom of your library in a random order. When you reveal a nonland card this way,
	~ deals damage equal to that card's mana value to any target.
Flashback |3|R|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return do_flashback(player, card, event, MANACOST_XR(3, 2));
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.type_flag = DOESNT_MATCH;
			int iid = reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_PUT_REST_ON_BOTTOM_RANDOM | RCUYRT_RETURN_ADDED_CARD);
			if( iid > -1 ){
				damage_target0(player, card, get_cmc_by_internal_id(iid));
			}
		}
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature, planeswalker or player.", 1, NULL);

}

static int devouring_type(int player, int card, int type){
	target_definition_t td;
	base_target_definition(player, card, &td, type);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_abilities = 0;

	char msg[100];

	test_definition_t test;
	default_test_definition(&test, type);
	sprintf(test.message, "Select a%s %s to sacrifice.", (test.type == TYPE_ENCHANTMENT || test.type == TYPE_ARTIFACT) ? "n" : "", type_text(msg, 100, test.type, 0));

	card_instance_t *instance = get_card_instance( player, card );

	int devoured[151];
	int dc = 0;
	int to_devour = IS_AI(player) ? count_subtype(player, type, -1) / 3 : -1;
	instance->targets[1].player = 0;
	instance->targets[1].card = 0;
	int count_goblins = get_id(player, card) == CARD_ID_VORACIOUS_DRAGON;
	while( instance && can_target(&td) ){
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if( !sac ){
				break;
			}
			else{
				instance->targets[1].card++;
				if( count_goblins && has_subtype(player, BYTE3(sac), SUBTYPE_GOBLIN) ){
					instance->targets[1].player++;
				}
				devoured[dc] = BYTE3(sac);
				dc++;
				if( dc == to_devour ){
					break;
				}
			}
	}
	int count = dc-1;
	while( count > -1 ){
			kill_card(player, devoured[count], KILL_SACRIFICE);
			count--;
	}
	return dc;
}
void devour_type(int player, int card, event_t event, int type, int number){
	/* 702.81. Devour
	 *
	 * 702.81a Devour is a static ability. "Devour N" means "As this object enters the battlefield, you may sacrifice any number of creatures. This permanent
	 * enters the battlefield with N +1/+1 counters on it for each creature sacrificed this way."
	 *
	 * 702.81b Some objects have abilities that refer to the number of creatures the permanent devoured. "It devoured" means "sacrificed as a result of its
	 * devour ability as it entered the battlefield." */

	if( event == EVENT_RESOLVE_SPELL && can_sacrifice_type_as_cost(player, 1, type) ){
		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_OUBLIETTED;
		int result = devouring_type(player, card, type);
		instance->state &= ~STATE_OUBLIETTED;
		add_1_1_counters(player, card, player, card, number * result);

		if( result > 0 ){
		   get_card_instance(player, card)->targets[2].player = 66; // set if a creature was devoured.
		}
	}
}
int card_caprichrome(int player, int card, event_t event){
/* CARD_ID_CAPRICHROME	22986 == 0x2012b71
Caprichrome	|3|W
Artifact Creature - Goat 2/2
Flash
Vigilance
Devour artifact 1 (As this enters the battlefield, you may sacrifice any number of artifacts. This creature enters the battlefield with that many +1/+1 counters on it.) */
	vigilance(player, card, event);
	devour_type(player, card, event, TYPE_ARTIFACT, 1);
	return flash(player, card, event);
}

int card_captain_ripley_vance(int player, int card, event_t event){
/* CARD_ID_CAPTAIN_RIPLEY_VANCE	22987 == 0x2012b76
Captain Ripley Vance	|2|R
Legendary Creature - Human Pirate 3/2
Whenever you cast your third spell each turn, put a +1/+1 counter on ~, then it deals damage equal to its power to any target. */

	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_SPELL_CAST && trigger_cause_controller == player && (event != EVENT_TRIGGER || get_spell_cast_ordinal(trigger_cause_controller, trigger_cause) == 3) ){
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		add_1_1_counter(player, card, player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		if( can_target(&td) && new_pick_target(&td, "Select target creature, planeswalker or player.", 0, GS_LITERAL_PROMPT) )
			damage_target0(player, card, get_power(player, card));
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return 0;
}

int card_captured_by_lagacs(int player, int card, event_t event){
/* CARD_ID_CAPTURED_BY_LAGACS	22988 == 0x2012b7b
Captured by Lagacs	|1|G|W
Enchantment - Aura
Enchant creature
Enchanted creature can't attack or block.
When ~ enters the battlefield, support 2. (Put a +1/+1 counter on each of up to two target creatures.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		support(player, card, 2);
	}
	return card_pacifism(player, card, event);
}

static void carth_ability(int player, int card){
	test_definition_t test;
	new_default_test_definition(&test, TARGET_TYPE_PLANESWALKER, "Select a planeswalker card.");
	reveal_top_cards_of_library_and_choose(player, card, player, 7, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
}
static int carth_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_CARTH_THE_LION ){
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
					}
				}
				count_for_gfp_ability(player, card, event, player, TARGET_TYPE_PLANESWALKER, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){	// so things triggering on losing or gaining life see multiple instances
			carth_ability(player, card);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_carth_the_lion(int player, int card, event_t event){
/* CARD_ID_CARTH_THE_LION	22989 == 0x2012b80
Carth the Lion	|2|B|G
Legendary Creature - Human Warrior 3/5
Whenever ~ enters the battlefield or a planeswalker you control dies, look at the top seven cards of your library. You may reveal a planeswalker card from among them and put it into your hand.
	Put the rest on the bottom of your library in a random order.
Planeswalkers' loyalty abilities you activate cost an additional +1 to activate. */

	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		carth_ability(player, card);
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == carth_effect ){
					if( (inst->damage_target_player == player && inst->damage_target_card == card) ||
						(inst->targets[0].player == player && inst->targets[0].card == card) )
					{
						found = 1;
						break;
					}
				}
			}
		}
		if( ! found ){
			int legacy = create_targetted_legacy_effect(player, card, &carth_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		count_for_gfp_ability(player, card, event, player, TARGET_TYPE_PLANESWALKER, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){	// so things triggering on losing or gaining life see multiple instances
			carth_ability(player, card);
		}
	}

	return 0;
}

int card_chatterfang_squirrel_general(int player, int card, event_t event){
/* CARD_ID_CHATTERFANG_SQUIRREL_GENERAL	22990 == 0x2012b85
Chatterfang, Squirrel General	|2|G
Legendary Creature - Squirrel Warrior 3/3
|H2Forestwalk (This creature can't be blocked as long as defending player controls |Ha Forest.)
If one or more tokens would be created under your control, those tokens plus that many 1/1 |Sgreen Squirrel creature tokens are created instead.
|B, Sacrifice X Squirrels: Target creature gets +X/-X until end of turn. */

	check_legend_rule(player, card, event);

	if (!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Squirrel to sacrifice.");
	test.subtype = SUBTYPE_SQUIRREL;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		int pump = instance->info_slot;
		instance->info_slot = 0;
		if( valid_target(&td) )
			pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, pump, -pump);
	}
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_B(1), 0, &td, "TARGET_CREATURE", TYPE_NONE, &test, SAC_AS_COST | SARV_REPORT_COUNT);
}

int card_chatterstorm(int player, int card, event_t event){
/* CARD_ID_CHATTERSTORM	22991 == 0x2012b8a
Chatterstorm	|1|G
Sorcery
Create a 1/1 |Sgreen Squirrel creature token.
Storm (When you cast this spell, copy it for each spell cast before it this turn.) */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "storm" section

	if (QUERYING(QUERY_STORM))
		return 1;

	if(event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SQUIRREL, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_GREEN;
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_CHEFS_KISS	22992
Chef's Kiss	|1|R|R
Instant
Gain control of target spell that targets only a single permanent or player. Copy it, then reselect the targets at random for the spell and the copy. The new targets can't be you or a permanent you control. */

int card_chitterspitter(int player, int card, event_t event){
/* CARD_ID_CHITTERSPITTER	22993 == 0x2012b8f
Chitterspitter	|2|G
Artifact
At the beginning of your upkeep, you may sacrifice a token. If you do, put an acorn counter on ~.
Squirrels you control get +1/+1 for each acorn counter on ~.
|G, |T: Create a 1/1 |Sgreen Squirrel creature token. */

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a token to sacrifice.");
		test.type_flag = F1_IS_TOKEN;
		if( new_can_sacrifice(player, card, player, &test) ){
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_RETURN_CHOICE, &test);
			if(sac){
				add_counters(player, card, player, card, COUNTER_ACORN, 1);
				kill_card(player, BYTE3(sac), KILL_SACRIFICE);
			}
		}
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && has_subtype(affected_card_controller, affected_card, SUBTYPE_SQUIRREL) )
			event_result+=count_counters(player, card, COUNTER_ACORN);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_token_by_id(player, card, CARD_ID_SQUIRREL);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_G(1), 0, NULL, NULL);
}

int card_chrome_courier(int player, int card, event_t event){
/* CARD_ID_CHROME_COURIER	22994  == 0x2012b94
Chrome Courier	|1|W|U
Artifact Creature - Thopter 1/1
Flying
When ~ enters the battlefield, reveal the top two cards of your library. Put one of them into your hand and the other into your graveyard. If you put an artifact card into your hand this way, you gain 3 life. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card.");
		int result = reveal_top_cards_of_library_and_choose(player, card, player, 2, 1, TUTOR_HAND, 1, TUTOR_GRAVE, 0, &test);
		if( result > -1 && is_what(player, result, TYPE_ARTIFACT) )
			gain_life(player, 3);
	}
	return 0;
}

int card_clattering_augur(int player, int card, event_t event){
/* CARD_ID_CLATTERING_AUGUR	22995 == 0x2012b99
Clattering Augur	|1|B
Creature - Skeleton Shaman 1/1
~ can't block.
When ~ enters the battlefield, you draw a card and you lose 1 life.
|2|B|B: Return ~ from your graveyard to your hand. */

	cannot_block(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		draw_a_card(player);
		lose_life(player, 1);
	}

	if(event == EVENT_GRAVEYARD_ABILITY){
		if( has_mana_multi( player, MANACOST_XB(2, 2) ) ){
			return GA_RETURN_TO_HAND;
		}
	}
	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi( player, MANACOST_XB(2, 2) );
		if( spell_fizzled != 1){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

int card_combine_chrysalis(int player, int card, event_t event){
/* CARD_ID_COMBINE_CHRYSALIS	22996 == 0x2012b9e
Combine Chrysalis	|G|U
Artifact
Creature tokens you control have flying.
|2|G|U, |T, Sacrifice a token: Create a 4/4 |Sgreen Beast creature token. Activate only as a sorcery. */

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_token(affected_card_controller, affected_card) ){
			event_result |= KEYWORD_FLYING;
		}
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a token to sacrifice.");
	test.type_flag = F1_IS_TOKEN;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_BEAST, &token);
		token.pow = token.tou = 4;
		token.color_forced = COLOR_TEST_GREEN;
		generate_token(&token);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_XUG(2, 1, 1), 0, NULL, NULL, TYPE_NONE, &test, SARV_0);
}

int card_constable_of_the_realm(int player, int card, event_t event){
/* CARD_ID_CONSTABLE_OF_THE_REALM	22997 == 0x2012ba3
Constable of the Realm	|4|W
Creature - Giant Soldier 3/3
Renown 2 (When this creature deals combat damage to a player, if it isn't renowned, put two +1/+1 counters on it and it becomes renowned.)
Whenever one or more +1/+1 counters are put on ~, exile up to one other target nonland permanent until ~ leaves the battlefield. */

	return_from_oblivion(player, card, event);

	renown(player, card, event, 2);

	enable_xtrigger_flags |= ENABLE_XTRIGGER_1_1_COUNTERS;

	if( xtrigger_condition() == XTRIGGER_1_1_COUNTERS && affect_me(player, card) && player == reason_for_trigger_controller &&
		trigger_cause_controller == player && trigger_cause == card && !is_humiliated(player, card, AL_TRIG) )
	{
		if (event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_AI(player);
		}
		if (event == EVENT_RESOLVE_TRIGGER){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.illegal_type = TYPE_LAND;
			if( new_pick_target(&td, "TARGET_NONLAND_PERMANENT", 0, 0) ){
				card_instance_t* inst = get_card_instance(player, card);
				obliviation(player, card, inst->targets[0].player, inst->targets[0].card);
				inst->number_of_targets = 0;
			}
		}
	}

	return 0;
}

int card_crack_open(int player, int card, event_t event){
/* CARD_ID_CRACK_OPEN	22999 == 0x2012bad
Crack Open	|2|G
Sorcery
Destroy target artifact or enchantment. Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			generate_token_by_id(player, card, CARD_ID_TREASURE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

int card_dakkon_shadow_slayer(int player, int card, event_t event){
/* CARD_ID_DAKKON_SHADOW_SLAYER	23000 == 0x2012bb2
Dakkon, Shadow Slayer	|W|U|B
Legendary Planeswalker - Dakkon (0)
~ enters the battlefield with a number of loyalty counters on him equal to the number of lands you control.
+1: Surveil 2.
-3: Exile target creature.
-6: You may put an artifact card from your hand or graveyard onto the battlefield. */
	check_legend_rule(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) )
		enters_the_battlefield_with_counters(player, card, event, COUNTER_LOYALTY, count_permanents_by_type(player, TYPE_LAND));

	if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		enum {
			CHOICE_SURVEIL = 1,
			CHOICE_EXILE,
			CHOICE_TUTOR_ARTIFACT
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Surveil 2", 1, 10, 1,
						"Exile target creature", can_target(&td), 20, -3,
						"Tutor artifact from hand or graveyard", 1, 5, -6
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_EXILE ){
					new_pick_target(&td, "TARGET_CREATURE", 0, 1 );
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_SURVEIL ){
				surveil(player, 2);
			}
			else if( choice == CHOICE_EXILE ){
				if( validate_target(player, card, &td, 0) ){
					kill_target0(player, card, KILL_EXILE);
				}
			}
			else if( CHOICE_TUTOR_ARTIFACT ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card.");
				int result = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
				if( result < 0 )
					new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
			}
		}
	}
	return planeswalker(player, card, event, 0);
}

int card_damn2(int player, int card, event_t event){
/* CARD_ID_DAMN	23001 == 0x2012f3b
Damn	|B|B
Sorcery
Destroy target creature. A creature destroyed this way can't be regenerated.
Overload |2|W|W (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.") */
	if( IS_GS_EVENT(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_CAST ){
			if( basic_spell(player, card, event) ){
				if( instance->info_slot == 1 ){
					return 1;
				}
				return can_target(&td);
			}
		}

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			int result = 1;
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				result = pay_overload(player, card, MANACOST_XW(2, 2));
			}
			if( result == 1 ){
				new_pick_target(&td, "TARGET_CREATURE", 0, 1);
				if(	spell_fizzled == 1 ){
					return 0;
				}
			}
			instance->info_slot |= result;
		}

		if( event == EVENT_RESOLVE_SPELL ){
			if( instance->info_slot & 2 ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_BURY);
			}
			else{
				if( valid_target(&td) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return overload(player, card, event, MANACOST_XW(2, 2));
}

int etb_tapped_indestructible_land(int player, int card, event_t event){
/* CARD_ID_DARKMOSS_BRIDGE	23002 == 0x2012bb7
Darkmoss Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |B or |G. */
	comes_into_play_tapped(player, card, event);
	indestructible(player, card, event);
	return plain_mana_producer(player, card, event);
}

static int card_exiled_with_void_counter(int player, int card, event_t event){
// instance->targets[0].card = IID of the exiled card
	if (event == EVENT_SET_LEGACY_EFFECT_NAME && get_card_instance(player, card)->targets[0].card > -1 ){
		int iid = get_card_instance(player, card)->targets[0].card;
		scnprintf(set_legacy_effect_name_addr, 51, "%s", cards_ptr[cards_data[iid].id]->name);
	}
	if (event == EVENT_SET_LEGACY_EFFECT_TEXT){
		scnprintf(set_legacy_effect_name_addr, 51, "Exiled with a void counter.");
	}
	if( event == EVENT_STATIC_EFFECTS ){
		int iid = get_card_instance(player, card)->targets[0].card;
		int c, count = 0;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == card_exiled_with_void_counter && count_counters(player, c, COUNTER_VOID) && inst->targets[0].card == iid ){
					count++;
				}
			}
		}

		if( count > count_iid_in_rfg(player, iid) )
			kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
static int create_dauthi_voidwalker_legacy(int player, int card, int iid){
	int legacy = create_legacy_effect_for_opponent(player, card, &card_exiled_with_void_counter, -1, -1);
	if( legacy != -1 ){
		add_counters(player, card, 1-player, legacy, COUNTER_VOID, 1);
		card_instance_t* leg = get_card_instance(1-player, legacy);
		int csvid = cards_data[iid].id;
		leg->targets[0].card = iid;
		leg->targets[0].player = 1-player;
		leg->eot_toughness = EVENT_SET_LEGACY_EFFECT_NAME | EVENT_SET_LEGACY_EFFECT_TEXT;
		leg->display_pic_csv_id = csvid;
		leg->display_pic_num = get_card_image_number(csvid, leg->damage_source_player, leg->damage_source_card);
	}
	return legacy;
}
int card_dauthi_voidwalker(int player, int card, event_t event){
/* CARD_ID_DAUTHI_VOIDWALKER	23003 == 0x2012bbc
Dauthi Voidwalker	|B|B
Creature - Dauthi Rogue 3/2
Shadow (This creature can block or be blocked by only creatures with shadow.)
If a card would be put into an opponent's graveyard from anywhere, instead exile it with a void counter on it.
|T, Sacrifice ~: Choose an exiled card an opponent owns with a void counter on it. You may play it this turn without paying its mana cost. */

	shadow(player, card, event);

	if (if_a_card_would_be_put_into_graveyard_from_library_do_something_instead(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY, NULL))
	{
		create_dauthi_voidwalker_legacy(player, card, deck_ptr[trigger_cause_controller][trigger_cause]);
		rfg_card_in_deck(trigger_cause_controller, trigger_cause /*In this case, trigger_cause is deck position*/);
		replace_milled = 1;
	}

	if (if_a_card_would_be_put_into_graveyard_from_anywhere_but_library_do_something_instead(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY, NULL))
	{
		create_dauthi_voidwalker_legacy(player, card, trigger_cause);
		add_card_to_rfg(trigger_cause_controller, trigger_cause);
		play_sound_effect(WAV_DESTROY);
		replace_milled = 1;
	}

	if( event == EVENT_ACTIVATE ){
		int c;
		int count = 0;
		for(c=0; c<active_cards_count[1-player]; c++){
			if( in_play(1-player, c) && is_what(1-player, c, TYPE_EFFECT) && count_counters(1-player, c, COUNTER_VOID) )
				count++;
		}
		ai_modifier += 10*count;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int exiled[31][3];
		memset(exiled, 0, sizeof(exiled));
		int ec = 0, curr_ai_value, max_ai_value = -99, max_ai_ec = -1;
		int c;
		for(c=0; c<active_cards_count[1-player] && ec<31; c++){
			if( in_play(1-player, c) && is_what(1-player, c, TYPE_EFFECT) && count_counters(1-player, c, COUNTER_VOID) ){
				card_instance_t *leg = get_card_instance(1-player, c);
				int owner = leg->targets[0].player;
				int iid = leg->targets[0].card;
				if( check_rfg(owner, cards_data[iid].id) ){

					int d, found = 0;
					for(d=0;d<=ec;d++){
						if( exiled[d][1] == iid ){
							found = 1;
							break;
						}
					}
					if( found ){
						continue;
					}

					ec++;
					exiled[ec][0] = owner;
					exiled[ec][1] = iid;
					exiled[ec][2] = c;
					if( (curr_ai_value = my_base_value_by_id(cards_data[iid].id)) > max_ai_value ){
						max_ai_value = curr_ai_value;
						max_ai_ec = ec;
					}
				}
			}
		}
		if( ec ){
			retry:;
			int choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_NO_CANCEL,
						ec>=1 ? cards_data[exiled[1][1]].name : " ", ec>=1, my_base_value_by_id(cards_data[exiled[1][1]].id),
						ec>=2 ? cards_data[exiled[2][1]].name : " ", ec>=2, my_base_value_by_id(cards_data[exiled[2][1]].id),
						ec>=3 ? cards_data[exiled[3][1]].name : " ", ec>=3, my_base_value_by_id(cards_data[exiled[3][1]].id),
						ec>=4 ? cards_data[exiled[4][1]].name : " ", ec>=4, my_base_value_by_id(cards_data[exiled[4][1]].id),
						ec>=5 ? cards_data[exiled[5][1]].name : " ", ec>=5, my_base_value_by_id(cards_data[exiled[5][1]].id),
						ec>=6 ? cards_data[exiled[6][1]].name : " ", ec>=6, my_base_value_by_id(cards_data[exiled[6][1]].id),
						ec>=7 ? cards_data[exiled[7][1]].name : " ", ec>=7, my_base_value_by_id(cards_data[exiled[7][1]].id),
						ec>=8 ? cards_data[exiled[8][1]].name : " ", ec>=8, my_base_value_by_id(cards_data[exiled[8][1]].id),
						ec>=9 ? cards_data[exiled[9][1]].name : " ", ec>=9, my_base_value_by_id(cards_data[exiled[9][1]].id),
						ec>=10 ? cards_data[exiled[10][1]].name : " ", ec>=10, my_base_value_by_id(cards_data[exiled[10][1]].id),
						ec>=11 ? cards_data[exiled[11][1]].name : " ", ec>=11, my_base_value_by_id(cards_data[exiled[11][1]].id),
						ec>=12 ? cards_data[exiled[12][1]].name : " ", ec>=12, my_base_value_by_id(cards_data[exiled[12][1]].id),
						ec>=13 ? cards_data[exiled[13][1]].name : " ", ec>=13, my_base_value_by_id(cards_data[exiled[13][1]].id),
						ec>=14 ? cards_data[exiled[14][1]].name : " ", ec>=14, my_base_value_by_id(cards_data[exiled[14][1]].id),
						ec>=15 ? cards_data[exiled[15][1]].name : " ", ec>=15, my_base_value_by_id(cards_data[exiled[15][1]].id),
						"Continue >>", ec>=16, max_ai_ec>=16 ? 999 : 0);
			if( choice == 16 ){
				int choice2 = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_NO_CANCEL,
						ec>=16 ? cards_data[exiled[16][1]].name : " ", ec>=16, my_base_value_by_id(cards_data[exiled[16][1]].id),
						ec>=17 ? cards_data[exiled[17][1]].name : " ", ec>=17, my_base_value_by_id(cards_data[exiled[17][1]].id),
						ec>=18 ? cards_data[exiled[18][1]].name : " ", ec>=18, my_base_value_by_id(cards_data[exiled[18][1]].id),
						ec>=19 ? cards_data[exiled[19][1]].name : " ", ec>=19, my_base_value_by_id(cards_data[exiled[19][1]].id),
						ec>=20 ? cards_data[exiled[20][1]].name : " ", ec>=20, my_base_value_by_id(cards_data[exiled[20][1]].id),
						ec>=21 ? cards_data[exiled[21][1]].name : " ", ec>=21, my_base_value_by_id(cards_data[exiled[21][1]].id),
						ec>=22 ? cards_data[exiled[22][1]].name : " ", ec>=22, my_base_value_by_id(cards_data[exiled[22][1]].id),
						ec>=23 ? cards_data[exiled[23][1]].name : " ", ec>=23, my_base_value_by_id(cards_data[exiled[23][1]].id),
						ec>=24 ? cards_data[exiled[24][1]].name : " ", ec>=24, my_base_value_by_id(cards_data[exiled[24][1]].id),
						ec>=25 ? cards_data[exiled[25][1]].name : " ", ec>=25, my_base_value_by_id(cards_data[exiled[25][1]].id),
						ec>=26 ? cards_data[exiled[26][1]].name : " ", ec>=26, my_base_value_by_id(cards_data[exiled[26][1]].id),
						ec>=27 ? cards_data[exiled[27][1]].name : " ", ec>=27, my_base_value_by_id(cards_data[exiled[27][1]].id),
						ec>=28 ? cards_data[exiled[28][1]].name : " ", ec>=28, my_base_value_by_id(cards_data[exiled[28][1]].id),
						ec>=29 ? cards_data[exiled[29][1]].name : " ", ec>=29, my_base_value_by_id(cards_data[exiled[29][1]].id),
						ec>=30 ? cards_data[exiled[30][1]].name : " ", ec>=30, my_base_value_by_id(cards_data[exiled[30][1]].id),
						"<<Back", !IS_AI(player), -999);
				if( choice2 == 16 ){
					goto retry;
				}
				create_may_play_card_from_exile_effect(player, card, exiled[choice2+15][0], cards_data[exiled[choice2+15][1]].id, MPCFE_FOR_FREE | MPCFE_UNTIL_EOT);
			}
			else{
				create_may_play_card_from_exile_effect(player, card, exiled[choice][0], cards_data[exiled[choice][1]].id, MPCFE_FOR_FREE | MPCFE_UNTIL_EOT);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_deepwood_denizen(int player, int card, event_t event){
/* CARD_ID_DEEPWOOD_DENIZEN	23004 == 0x2012bc1
Deepwood Denizen	|2|G
Creature - Elf Warrior 3/2
Vigilance
|5|G, |T: Draw a card. This ability costs |1 less to activate for each +1/+1 counter on creatures you control. */

	vigilance(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_a_card(player);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XG(MAX(0, 5-count_counters_by_counter_and_card_type(player, COUNTER_P1_P1, TYPE_CREATURE)), 1), 0, NULL, NULL);
}

int dermotaxi_legacy(int player, int card, event_t event){

	if( event == EVENT_CHANGE_TYPE && get_card_instance(player, card)->damage_target_player > -1 ){
		DECL_INST();
		DECL_ATT();
		int t_player = inst->damage_target_player, t_card = inst->damage_target_card;

		int iid = inst_info(inst, CARD_ID_DERMOTAXI).data;

		if ( affect_me(t_player, t_card) && iid != -1 && !(land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS))
		{
			int change_to;

			type_t cur_typ = cards_data[iid].type;
			type_t new_typ = cur_typ | TYPE_ARTIFACT;

			if (cur_typ == new_typ ){
				change_to = iid;
				inst->targets[7].player = iid;
				inst->dummy3 = change_to;
				att->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
				goto out;
			}

			if (iid == inst->targets[7].player && cards_data[inst->dummy3].type == new_typ)
				change_to = inst->dummy3;
			else{
				change_to = create_a_card_type(iid);
				if (change_to == -1)
					return 0;

				card_data_t* cd = &cards_data[change_to];
				cd->type = new_typ;

				inst->targets[7].player = iid;
				inst->dummy3 = change_to;
				att->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
			}
			out:;
			event_result = change_to;
		}
	}
		attached_is_additional_subtype(player, card, event, SUBTYPE_VEHICLE);

		if( event == EVENT_CLEANUP ){
			kill_card(player, card, KILL_EXILE);
		}


	return 0;
}
int card_dermotaxi(int player, int card, event_t event){
/* CARD_ID_DERMOTAXI	23005 == 0x2012bc6
Dermotaxi	|2
Artifact - Vehicle 0/0
Imprint - As ~ enters the battlefield, exile a creature card from a graveyard.
Tap two untapped creatures you control: Until end of turn, ~ becomes a copy of the exiled card, except it's a Vehicle artifact in addition to its other types. */
	if( event == EVENT_RESOLVE_SPELL ){	// "The choice of what card is exiled is a replacement effect, not a triggered ability. Players can't respond to the card being exiled."
		int tgs[2] = {count_graveyard_by_type(player, TYPE_CREATURE), count_graveyard_by_type(1-player, TYPE_CREATURE)};
		int t_player = 1-player;
		DECL_INST();
		if( tgs[1] ){
			if( tgs[0] ){
				target_definition_t td;
				default_target_definition(player, card, &td, TYPE_ANY);
				td.zone = TARGET_ZONE_PLAYERS;
				td.allow_cancel = 0;
				td.illegal_abilities = 0;

				if( new_pick_target(&td, "Select the owner of the graveyard you want to search.", 0, GS_LITERAL_PROMPT) ){
					t_player = inst->targets[0].player;
					inst->number_of_targets = 0;
				}
			}
		}
		else if( tgs[0] )
			t_player = player;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to imprint on Dermotaxi.");
		int selected = new_select_a_card(player, t_player, TUTOR_FROM_GRAVE, 1, AI_MAX_CMC, -1, &test);
		int iid = get_grave(t_player)[selected];
		rfg_card_from_grave(t_player, selected);
		set_inst_info(inst, CARD_ID_DERMOTAXI, iid, t_player);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	DECL_INST();

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_abilities = 0;
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL)  ){
			return target_available(player, card, &td) > 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		inst->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int tapped[2] = {-1, -1};
			int tc = 0;
			while( tc < 2 ){
				if( select_target(player, card, &td, "Select a creature to tap.", &(inst->targets[tc])) ){
					state_untargettable(inst->targets[tc].player, inst->targets[tc].card, 1);
					tapped[tc] = inst->targets[tc].card;
					tc++;
				}
				else{
					break;
				}
			}
			int i;
			for(i=0; i<tc; i++){
				state_untargettable(inst->targets[i].player, inst->targets[i].card, 0);
			}
			if( tc < 2 ){
				spell_fizzled = 1;
				return 0;
			}
			inst->number_of_targets = 0;
			for(i=0; i<2; i++){
				tap_card(player, tapped[i]);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		if( inst_info(inst, CARD_ID_DERMOTAXI).data && check_rfg(inst_info(inst, CARD_ID_DERMOTAXI).data2, cards_data[inst_info(inst, CARD_ID_DERMOTAXI).data].id) ){
			int legacy = create_targetted_legacy_effect(player, card, &dermotaxi_legacy, inst->parent_controller, inst->parent_card);
			card_instance_t* leg = get_card_instance(player, legacy);
			set_inst_info(leg, CARD_ID_DERMOTAXI, inst_info(inst, CARD_ID_DERMOTAXI).data, 0);
		}
	}

	return 0;
}

/* CARD_ID_DIAMOND_LION	23006 == 0x20016c8 CARD_ID_LIONS_EYE_DIAMOND
Diamond Lion	|2
Artifact Creature - Cat 2/2
|T, Discard your hand, Sacrifice ~: Add three mana of any one color. Activate only as an instant. */

int card_dihadas_ploy(int player, int card, event_t event){
/* CARD_ID_DIHADAS_PLOY	23007 == 0x2012bcb
Dihada's Ploy	|1|U|B
Instant
Draw two cards, then discard a card. You gain life equal to the number of cards you've discarded this turn.
Jump-start (You may cast this card from your graveyard by discarding a card in addition to paying its other costs. Then exile this card.) */

	if( event == EVENT_CAN_CAST )
		return basic_spell(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		discard(player, 0, player);
		gain_life(player, get_trap_condition(player, TRAP_DISCARDED_CARDS));
		kill_card(player, card, KILL_DESTROY);
	}

	return jumpstart(player, card, event, CARD_ID_DIHADAS_PLOY);
}

/* CARD_ID_DISCERNING_TASTE	23008
Discerning Taste	|2|B
Sorcery
Look at the top four cards of your library. Put one of them into your hand and the rest into your graveyard.
	You gain life equal to the greatest power among creature cards put into your graveyard this way. */

int card_disciple_of_the_sun(int player, int card, event_t event){
/* CARD_ID_DISCIPLE_OF_THE_SUN	23009 == 0x2012bd0
Disciple of the Sun	|4|W
Creature - Human Cleric 3/3
Lifelink
When ~ enters the battlefield, return target permanent card with mana value 3 or less from your graveyard to your hand. */

	lifelink(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select target target permanent card with mana value 3 or less.");
		test.cmc = 4;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
		}
	}

	return 0;
}

int card_dragons_rage_channeler(int player, int card, event_t event){
/* CARD_ID_DRAGONS_RAGE_CHANNELER	23011 == 0x2012bd5
Dragon's Rage Channeler	|R
Creature - Human Shaman 1/1
Whenever you cast a noncreature spell, surveil 1. (Look at the top card of your library. You may put that card into your graveyard.)
Delirium - As long as there are four or more card types among cards in your graveyard, ~ gets +2/+2, has flying, and attacks each combat if able. */

	if( trigger_condition == TRIGGER_SPELL_CAST && trigger_cause_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = DOESNT_MATCH;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, &this_test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		surveil(player, 1);
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES || event == EVENT_MUST_ATTACK) && ! is_humiliated(player, card, AL_STATIC) && delirium(player) ){
		if( affect_me(player, card) ){
			if( event == EVENT_POWER )
				event_result+=2;
			if( event == EVENT_TOUGHNESS )
				event_result+=2;
			if( event == EVENT_ABILITIES )
				event_result |= KEYWORD_FLYING;
		}
		attack_if_able(player, card, event);
	}

	return 0;
}

int card_dress_down(int player, int card, event_t event){
/* CARD_ID_DRESS_DOWN	23012 == 0x2012bda
Dress Down	|1|U
Enchantment
Flash
When ~ enters the battlefield, draw a card.
Creatures lose all abilities.
At the beginning of the end step, sacrifice ~. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_SACRIFICE);

	if( event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
		if( !in_play(player, card) || ! in_play(affected_card_controller, affected_card) )
			return 0;

		if (!is_what(affected_card_controller, affected_card, TYPE_CREATURE))
			return 0;

		if (event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
			DECL_AFF();
			aff->state &= ~STATE_VIGILANCE;
			event_result &= ~KEYWORD_REAL_KEYWORDS;
			aff->ext->sp_keywords &= ~(SP_KEYWORD_REAL_KEYWORDS|SP_KEYWORD_UNBLOCKABLE|SP_KEYWORD_CANNOT_BLOCK|SP_KEYWORD_MUST_ATTACK|SP_KEYWORD_MUST_BE_BLOCKED|SP_KEYWORD_LURE|SP_KEYWORD_MUST_BLOCK);
			humiliate(player, card, affected_card_controller, affected_card, 1);
		}
	}

	return flash(player, card, event);
}

int card_drey_keeper(int player, int card, event_t event){
/* CARD_ID_DREY_KEEPER	23013 == 0x2012bdf
Drey Keeper	|3|B|G
Creature - Elf Druid 2/2
When ~ enters the battlefield, create two 1/1 |Sgreen Squirrel creature tokens.
|3|B: Squirrels you control get +1/+0 and gain menace until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_SQUIRREL, 2);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_SQUIRREL;
		pump_creatures_until_eot(player, card, player, 0, 1, 0, KEYWORD_0, SP_KEYWORD_MENACE, &this_test);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XB(3, 1), 0, NULL, NULL);
}

/* CARD_ID_DROSSFORGE_BRIDGE	23014 == 0x2012bb7
Drossforge Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |B or |R. */

int card_duskshell_crawler(int player, int card, event_t event){
/* CARD_ID_DUSKSHELL_CRAWLER	23015 == 0x2012be4
Duskshell Crawler	|1|G
Creature - Insect 0/3
When ~ enters the battlefield, put a +1/+1 counter on target creature.
Each creature you control with a +1/+1 counter on it has trample. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	if( event == EVENT_ABILITIES && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && ! is_humiliated(player, card, AL_STATIC) ){
		if( count_1_1_counters(affected_card_controller, affected_card) > 0 ){
			event_result |= KEYWORD_TRAMPLE;
		}
	}

	return 0;
}

int card_echoing_return(int player, int card, event_t event){
/* CARD_ID_ECHOING_RETURN	23016 == 0x2012be9
Echoing Return	|B
Sorcery
Return target creature card and all other cards with the same name as that card from your graveyard to your hand. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 && ai_is_speculating == 1 ){
			int iid =  get_grave(player)[validate_target_from_grave_source(player, card, player, 0)];
			this_test.id = cards_data[iid].id;

			ai_modifier += (cards_ptr[iid]->ai_base_value) * new_special_count_grave(player, &this_test);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			int iid = get_grave(player)[selected];
			int count = count_graveyard(player)-1;
			while( count > -1 ){
					if( get_grave(player)[count] == iid )
						from_grave_to_hand(player, count, TUTOR_HAND);
					count--;

			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

int card_endurance(int player, int card, event_t event){
/* CARD_ID_ENDURANCE	23017 == 0x2012bee
Endurance	|1|G|G
Creature - Elemental Incarnation 3/4
Flash
Reach
When ~ enters the battlefield, up to one target player puts all the cards from their graveyard on the bottom of their library in a random order.
Evoke-Exile a |Sgreen card from your hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	evoke_with_cards_in_hand(player, card, event, COLOR_TEST_GREEN);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER") ){
			int t_player = instance->targets[0].player;
			int count = count_graveyard(t_player)-1;
			int added = 0;
			while( count > -1 ){
					int iid = get_grave(t_player)[count];
					remove_card_from_grave(t_player, count);
					raw_put_iid_on_top_of_deck(t_player, iid);
					added++;
					count--;
			}
			put_top_x_on_bottom_in_random_order(t_player, added);
		}
		instance->number_of_targets = 0;
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return flash(player, card, event);
}

int card_esper_sentinel(int player, int card, event_t event)
{
  /* Esper Sentinel	|W
   * Artifact Creature - Human Soldier 1/1
   * Whenever an opponent casts their first noncreature spell each turn, draw a card unless that player pays |X, where X is this creature's power. */

  int storm_count_or_power;
  int creature_spells_or_payment;
  int opponent;
  test_definition_t test;

  if ((trigger_condition == TRIGGER_SPELL_CAST) && (reason_for_trigger_controller == player))
  {
    opponent = 1 - player;
    storm_count_or_power = get_specific_storm_count(opponent);
    creature_spells_or_payment = get_stormcreature_count(opponent);
    if (event != EVENT_TRIGGER || storm_count_or_power == creature_spells_or_payment + 1)
    {
      default_test_definition(&test, 2);
      test.type_flag = 1;
      sp_ability_trigger(opponent, event, 2, TYPE_NONE, &test, player, card);
    }
  }
  if (event == EVENT_SPA)
  {

    storm_count_or_power = get_power(player, card);
    creature_spells_or_payment = has_mana(1 - player, 0, storm_count_or_power);
    if ((creature_spells_or_payment != 0) &&
        (storm_count_or_power = charge_mana(1 - player, COLOR_COLORLESS, storm_count_or_power),
         storm_count_or_power != 0))
    {
      return 0;
    }
    draw_cards(player, 1);
    return 0;
  }
  return 0;
}

int card_etherium_spinner(int player, int card, event_t event){
/* CARD_ID_ETHERIUM_SPINNER	23019 == 0x2012bf8
Etherium Spinner	|2|U
Artifact Creature - Human Wizard 2/1
Whenever you cast a spell with mana value 4 or greater, create a 1/1 colorless Thopter artifact creature token with flying. */

	if( trigger_condition == TRIGGER_SPELL_CAST && trigger_cause_controller == player ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.cmc = 3;
		test.cmc_flag = F5_CMC_GREATER_THAN_VALUE;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_THOPTER);
	}

	return 0;
}

int card_ethersworn_sphinx(int player, int card, event_t event){
/* CARD_ID_ETHERSWORN_SPHINX	23020 == 0x2012bfd
Ethersworn Sphinx	|7|W|U
Artifact Creature - Sphinx 4/4
Affinity for artifacts (This spell costs |1 less to cast for each artifact you control.)
Flying
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card with lesser mana value. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.) */
	affinity(player, card, event, TYPE_ARTIFACT, -1);
	cascade(player, card, event);
	return 0;
}

int card_fae_offering(int player, int card, event_t event){
/* CARD_ID_FAE_OFFERING	23021 == 0x2012c02
Fae Offering	|2|G
Enchantment
At the beginning of each end step, if you've cast both a creature spell and a noncreature spell this turn, create a Clue token, a Food token, and a Treasure token. */

	if( eot_trigger(player, card, event) ){
		int c;
		if( (c = get_stormcreature_count(player)) && get_specific_storm_count(player) > c ){
			generate_token_by_id(player, card, CARD_ID_CLUE);
			generate_token_by_id(player, card, CARD_ID_FOOD);
			generate_token_by_id(player, card, CARD_ID_TREASURE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_fairgrounds_patrol(int player, int card, event_t event){
/* CARD_ID_FAIRGROUNDS_PATROL	23022 == 0x2012c07
Fairgrounds Patrol	|1|W
Creature - Human Soldier 2/1
|1|W, Exile ~ from your graveyard: Create a 1/1 colorless Thopter artifact creature token with flying. Activate only as a sorcery. */
	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XW(1, 1)) && can_sorcery_be_played(player, event) ){
		return GA_BASIC;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi(player, MANACOST_XW(1, 1));
		if( spell_fizzled != 1){
			return GAPAID_EXILE;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_THOPTER, &token);
		token.pow = token.tou = 1;
		token.key_plus = KEYWORD_FLYING;
		token.action = TOKEN_ACTION_EQUIP;
		generate_token(&token);
	}

	return 0;
}

int card_faithless_salvaging(int player, int card, event_t event){
/* CARD_ID_FAITHLESS_SALVAGING	23023 == 0x2012c0c
Faithless Salvaging	|1|R
Instant
Discard a card, then draw a card.
Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.) */
	if( event == EVENT_RESOLVE_SPELL ){
		discard(player, 0, 0);
		draw_a_card(player);
		rebound(player, card);
	}

	return basic_spell(player, card, event);
}

int card_fast_furious(int player, int card, event_t event){
/* CARD_ID_FAST_FURIOUS	23025 == 0x2012c11
Fast // Furious	|2|R|/|3|R|R
Instant // Sorcery
Discard a card, then draw two cards.
//
Furious deals 3 damage to each creature without flying. */
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_MODIFY_COST ){
		generic_split_card(player, card, event, CARD_ID_FAST, 1, 10, CARD_ID_FURIOUS, 1, 20);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	int priority_fast = 10;
	int priority_furious = 20;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		priority_fast = 70-(hand_count[player]*10);
		int totals[2] = {0, 0};
		CYCLE_ALL_CARDS(p, c, 	{
									if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && get_toughness(p, c) <= 3 ){
										if( ! check_for_ability(p, c, KEYWORD_PROT_RED) && ! check_for_ability(p, c, KEYWORD_FLYING) )
											totals[p]++;
									}
								};
		);
		priority_furious -= (totals[player]*10);
		priority_furious += (totals[1-player]*10);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot & 1 ){
			discard(player, 0, 0);
			draw_cards(player, 2);
		}
		if( instance->info_slot & 2 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.keyword = KEYWORD_FLYING;
			this_test.keyword_flag = DOESNT_MATCH;
			new_damage_all(player, card, ANYBODY, 3, 0, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return	generic_split_card(player, card, event, CARD_ID_FAST, 1, priority_fast, CARD_ID_FURIOUS, 1, priority_furious);
}

int card_feast_of_sanity(int player, int card, event_t event){
/* CARD_ID_FEAST_OF_SANITY	23026 == 0x2012c16
Feast of Sanity	|3|B
Enchantment
Whenever you discard a card, ~ deals 1 damage to any target and you gain 1 life. */

	if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target creature, planeswalker or player.", 0, GS_LITERAL_PROMPT) ){
			damage_target0(player, card, 1);
			gain_life(player, 1);
		}
		get_card_instance(player, card)->number_of_targets = 0;

	}

	return global_enchantment(player, card, event);
}

int card_filigree_attendant(int player, int card, event_t event){
/* CARD_ID_FILIGREE_ATTENDANT	23027 == 0x2012c1b
Filigree Attendant	|2|U|U
Artifact Creature - Homunculus 100/3
Flying
~'s power is equal to the number of artifacts you control. */

	if( event == EVENT_POWER && affect_me(player, card) )
		set_base_pt(count_permanents_by_type(player, TYPE_ARTIFACT));

	return 0;
}

int card_flame_blitz(int player, int card, event_t event){
/* CARD_ID_FLAME_BLITZ	23028 == 0x2012c20
Flame Blitz	|R
Enchantment
At the beginning of your end step, ~ deals 5 damage to each planeswalker.
Cycling |2 (|2, Discard this card: Draw a card.) */

	  if (IS_ACTIVATING_FROM_HAND(event))
			return cycling(player, card, event, MANACOST_X(2));

	if( current_turn == player && eot_trigger(player, card, event) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TARGET_TYPE_PLANESWALKER);
		new_damage_all(player, card, ANYBODY, 5, 0, &this_test);

	}

	return global_enchantment(player, card, event);
}

int card_flametongue_yearling(int player, int card, event_t event){
/* CARD_ID_FLAMETONGUE_YEARLING	23029 == 0x2012c25
Flametongue Yearling	|R|R
Creature - Kavu 2/1
Multikicker |2 (You may pay an additional |2 any number of times as you cast this spell.)
~ enters the battlefield with a +1/+1 counter on it for each time it was kicked.
When ~ enters the battlefield, it deals damage equal to its power to target creature. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->info_slot = 0;
		if( ! is_token(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) ){
			if( spell_fizzled != 1 ){
				instance->info_slot = do_multikicker(player, card, event, MANACOST_X(2));
			}
		}
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, get_card_instance(player, card)->info_slot);


	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			damage_target0(player, card, get_power(player, card));
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return 0;
}

int card_flay_essence(int player, int card, event_t event){
/* CARD_ID_FLAY_ESSENCE	23030 == 0x2012c2a
Flay Essence	|1|B|B
Sorcery
Exile target creature or planeswalker. You gain life equal to the number of counters on it. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_STATE_TAPPED);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = count_counters(instance->targets[0].player, instance->targets[0].card, -1);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			gain_life(player, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);
}

int card_floodhound(int player, int card, event_t event){
/* CARD_ID_FLOODHOUND	23031 == 0x2012c2f
Floodhound	|U
Creature - Elemental Dog 1/2
|3, |T: Investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

	if( event == EVENT_RESOLVE_ACTIVATION){
		ai_modifier += 70-(hand_count[player]*10);
		investigate(player, card, player);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
}

int card_flourishing_strike(int player, int card, event_t event){
/* CARD_ID_FLOURISHING_STRIKE	23032 == 0x2012c34
Flourishing Strike	|1|G
Instant
Choose one -
* ~ deals 5 damage to target creature with flying.
* Target creature gets +3/+3 until end of turn.
Entwine |2|G (Choose both if you pay the entwine cost.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) ){
			return 1;
		}
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->mode = 0;
			int abilities[2] = {can_target(&td), can_target(&td2)};
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
								"5 damage to target creature with flying", abilities[0], 10,
								"Target creature gets +3/+3 until end of turn", abilities[1], 5,
								"Entwine", abilities[0] && abilities[1] && has_mana_multi(player, MANACOST_XG(2, 1)), 15);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == 3 ){
				charge_mana_multi(player, MANACOST_XG(2, 1));
			    if( spell_fizzled == 1 ){
				    return 0;
			    }
			}
		}
		int base_target = 0;
		if( instance->mode & 1 ){
			if( new_pick_target(&td, "Select target creature with flying.", 0, 1 | GS_LITERAL_PROMPT) ){
				base_target++;
			}
			if( spell_fizzled == 1 ){
				return 0;
			}
		}
		if( instance->mode & 2 ){
			new_pick_target(&td2, "Select target creature to get +3/+3", base_target, 1 | GS_LITERAL_PROMPT);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int base_target = 0;
		if( instance->mode & 1 ){
			if( validate_target(player, card, &td, 0) ){
				damage_target0(player, card, 5);
			}
			base_target ++;
		}
		if( instance->mode & 2 ){
			if( validate_target(player, card, &td2, base_target) ){
				pump_until_eot(player, card, instance->targets[base_target].player, instance->targets[base_target].card, 3, 3);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_fodder_tosser(int player, int card, event_t event){
/* CARD_ID_FODDER_TOSSER	23033 == 0x2012c39
Fodder Tosser	|3
Artifact
|T, Discard a card: ~ deals 2 damage to target player or planeswalker. */
	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION){
		damage_target0(player, card, 2);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_PLAYER_OR_PLANESWALKER");
}

int card_foul_watcher(int player, int card, event_t event){
/* CARD_ID_FOUL_WATCHER	23034 == 0x2012c3e
Foul Watcher	|1|U
Creature - Nightmare Bird 1/2
Flying
When ~ enters the battlefield, surveil 1. (Look at the top card of your library. You may put that card into your graveyard.)
Delirium - ~ gets +1/+0 as long as there are four or more card types among cards in your graveyard. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		surveil(player, 1);
	}

	if( event == EVENT_POWER && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && delirium(player) ){
		event_result++;
	}
	return 0;
}

int card_foundation_breaker(int player, int card, event_t event){
/* CARD_ID_FOUNDATION_BREAKER	23035 == 0x2012c43
Foundation Breaker	|3|G
Creature - Elemental 2/2
When ~ enters the battlefield, you may destroy target artifact or enchantment.
Evoke |1|G (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters the battlefield.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "DISENCHANT", 0, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke(player, card, event, MANACOST_XG(1, 1));
}

int card_foundry_helix(int player, int card, event_t event){
/* CARD_ID_FOUNDRY_HELIX	23036 == 0x2012c48
Foundry Helix	|1|R|W
Instant
As an additional cost to cast this spell, sacrifice a permanent.
~ deals 4 damage to any target. If the sacrificed permanent was an artifact, you gain 4 life. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL) )
			return new_can_sacrifice_as_cost(player, card, &test);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if( ! sac ){
			spell_fizzled = 1;
			return 0;
		}
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
		if( spell_fizzled !=1 ){
			instance->info_slot = is_what(BYTE2(sac), BYTE3(sac), TYPE_ARTIFACT);
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 4);
			if( instance->info_slot == 1 )
				gain_life(player, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_fractured_sanity(int player, int card, event_t event){
/* CARD_ID_FRACTURED_SANITY	23037 == 0x2012c4d
Fractured Sanity	|U|U|U
Sorcery
Each opponent mills fourteen cards.
Cycling |1|U (|1|U, Discard this card: Draw a card.)
When you cycle ~, each opponent mills four cards. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XU(1, 1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1  ){
		mill(1-player, 4);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		mill(1-player, 14);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_funnel_web_recluse(int player, int card, event_t event){
/* CARD_ID_FUNNEL_WEB_RECLUSE	23038 == 0x2012c52
Funnel-Web Recluse	|4|G
Creature - Spider 3/5
Reach
Morbid - When ~ enters the battlefield, if a creature died this turn, investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( morbid() )
			investigate(player, card, player);
	}

	return 0;
}

int card_fury2(int player, int card, event_t event){
/* CARD_ID_FURY	23040 == 0x2012f27
Fury	|3|R|R
Creature - Elemental Incarnation 3/3
Double strike
When ~ enters the battlefield, it deals 4 damage divided as you choose among any number of target creatures and/or planeswalkers.
Evoke-Exile a |Sred card from your hand. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.allow_cancel = 0;

		target_and_divide_damage(player, card, &td, "TARGET_CREATURE_OR_PLANESWALKER", 4);
		get_card_instance(player, card)->number_of_targets = 0;
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke_with_cards_in_hand(player, card, event, COLOR_TEST_RED);
}

int card_gaeas_will(int player, int card, event_t event){
/* CARD_ID_GAEAS_WILL	23041 == 0x2012c57
Gaea's Will	""
Sorcery
Suspend 4-|G
Until end of turn, you may play lands and cast spells from your graveyard.
If a card would be put into your graveyard from anywhere this turn, exile that card instead. */
	if (event == EVENT_RESOLVE_SPELL)
	{
		create_legacy_activate(player, card, &effect_yawgmoths_will);
		kill_card(player, card, KILL_DESTROY);
	}

  return suspend_only(player, card, event, 4, MANACOST_G(1));
}

int card_galvanic_relay(int player, int card, event_t event){
/* CARD_ID_GALVANIC_RELAY	23042 == 0x2012c5c
Galvanic Relay	|2|R
Sorcery
Exile the top card of your library. During your next turn, you may play that card.
Storm (When you cast this spell, copy it for each spell cast before it this turn.) */
	if (QUERYING(QUERY_STORM))
		return 1;

	if(event == EVENT_RESOLVE_SPELL ){
		int legacy = exile_top_x_card_you_may_play_them(player, card, 1, NULL, player, MPCFE_DURING_YOUR_NEXT_TURN | MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);
		get_card_instance(player, legacy)->targets[1].card = current_turn == player ? 1 : 0;
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_gargadon(int player, int card, event_t event){
/* CARD_ID_GARGADON	23043 == 0x2012c61
Gargadon	|5|R|R
Creature - Beast 7/5
Trample
Suspend 4-|1|R (Rather than cast this card from your hand, you may pay |1|R and exile it with four time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost. It has haste.) */
	return suspend(player, card, event, 4, MANACOST_XR(1, 1), NULL, NULL);
}

int card_garth_one_eye(int player, int card, event_t event){
/* CARD_ID_GARTH_ONE_EYE	23044 == 0x2012c66
Garth One-Eye	|W|U|B|R|G
Legendary Creature - Human Wizard 5/5
|T: Choose a card name that hasn't been chosen from among Disenchant, Braingeyser, Terror, Shivan Dragon, Regrowth, and Black Lotus. Create a copy of the card with the chosen name. You may cast the copy. (You still pay its costs.) */

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		DECL_PARENT();
		int dta2 = inst_info(inst, CARD_ID_GARTH_ONE_EYE).data2;
		if( (dta2 & 0x3F) == 0x3f )
			return 0;

		int csvids[7] = {-1, CARD_ID_DISENCHANT , CARD_ID_BRAINGEYSER , CARD_ID_TERROR , CARD_ID_SHIVAN_DRAGON , CARD_ID_REGROWTH , CARD_ID_BLACK_LOTUS};
		int abils[7] = {	0,
						!(dta2 & (1<<1)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[1])),
						!(dta2 & (1<<2)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[2])),
						!(dta2 & (1<<3)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[3])),
						!(dta2 & (1<<4)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[4])),
						!(dta2 & (1<<5)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[5])),
						!(dta2 & (1<<6)) && (player == HUMAN || has_mana_to_cast_id(player, event, csvids[6]))
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL, DLG_NO_CANCEL,
							"Disenchant", abils[1], 5,
							"Braingeyser", abils[2], 70-(hand_count[player]*10),
							"Terror", abils[3], 15,
							"Shivan Dragon", abils[4], 20,
							"Regrowth", abils[5], count_graveyard(player),
							"Black Lotus", abils[6], 50);
		dta2 |= (1<<choice);
		set_inst_info(parent, CARD_ID_GARTH_ONE_EYE, 0, dta2);
		if( charge_mana_from_id(player, -1, event, csvids[choice]) ){
			copy_spell(player, csvids[choice]);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_general_ferrous_rokiric(int player, int card, event_t event){
/* CARD_ID_GENERAL_FERROUS_ROKIRIC	23045 == 0x2012c6b
General Ferrous Rokiric	|1|R|W
Legendary Creature - Human Soldier 3/1
Hexproof from monocolored
Whenever you cast a multicolored spell, create a 4/4 |Sred and |Swhite Golem artifact creature token. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( count_colors(trigger_cause_controller, trigger_cause) > 1 ){
			sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);
		}
	}

	if( event == EVENT_SP_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_GOLEM, &token);
		token.pow = token.tou = 4;
		token.color_forced = COLOR_TEST_RED | COLOR_TEST_WHITE;
		generate_token(&token);
	}

	misc_hexproof(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) ){
		if( count_colors(attacking_card_controller, attacking_card) == 1 )
			event_result |= 1;
	}

	return 0;
}

void get_protection_source(int8_t can_return_dmg, int* eff_acc, int* eff_ac);
int card_geyadrone_dihada(int player, int card, event_t event){
/* CARD_ID_GEYADRONE_DIHADA	23046 == 0x2012c70
Geyadrone Dihada	|1|U|B|R
Legendary Planeswalker - Dihada (4)
Protection from permanents with corruption counters on them
+1: Each opponent loses 2 life and you gain 2 life. Put a corruption counter on up to one other target creature or planeswalker.
-3: Gain control of target creature or planeswalker until end of turn. Untap it and put a corruption counter on it. It gains haste until end of turn.
-7: Gain control of each permanent with a corruption counter on it. */
	check_legend_rule(player, card, event);

	misc_protection(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) ){
		if( BYTE3(event_result) == IPF_QUERY ){
			event_result |= 1;
			return 0;
		}
		int p, c;
		get_protection_source(0, &p, &c);
		if( p > -1 && c > -1 ){
			if( is_what(p, c, TYPE_PERMANENT) && count_counters(p, c, COUNTER_CORRUPTION) )
				event_result |= 1;
		}
	}

	if ( IS_GAA_EVENT(event) ){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.special = TARGET_SPECIAL_NOT_ME;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

		enum {
			CHOICE_OPP_LOSES_2_LIFE = 1,
			CHOICE_STEAL_PERMANENT_UNTIL_EOT,
			CHOICE_STEAL_ALL_PERMANENTS,
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Drain 2 and corrupt", 1, 20-life[player], 1,
						"Borrow target", can_target(&td2), 10, -3,
						"Steal all corrupted", 1, 30, -7
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_OPP_LOSES_2_LIFE ){
					td.allow_cancel = 2; //"Done" button
					new_pick_target(&td, "Select another target creature or planeswalker.", 0, GS_LITERAL_PROMPT);
				}
				if( choice == CHOICE_STEAL_PERMANENT_UNTIL_EOT ){
					new_pick_target(&td2, "Select target creature or planeswalker.", 0, 1 | GS_LITERAL_PROMPT);
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_OPP_LOSES_2_LIFE ){
				lose_life(1-player, 2);
				gain_life(player, 2);
				if( validate_target(player, card, &td, 0) ){
					add_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_CORRUPTION);
				}
			}
			else if(  choice == CHOICE_STEAL_PERMANENT_UNTIL_EOT ){
				if( validate_target(player, card, &td2, 0) ){
					add_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_CORRUPTION);
					effect_act_of_treason(player, card, instance->targets[0].player, instance->targets[0].card);
				}
			}
			else if(  choice == CHOICE_STEAL_ALL_PERMANENTS ){
					int marked[151][2];
					int mc = 0;
					CYCLE_ALL_CARDS(p, c, 	{
												if( in_play(p, c)&& is_what(p, c, TYPE_PERMANENT) && count_counters(p, c, COUNTER_CORRUPTION) ){
													marked[mc][0] = p;
													marked[mc][1] = c;
													mc++;
												}
											};
					);
					mc--;
					while( mc > -1 ){
						gain_control_permanently(player, marked[mc][0], marked[mc][1]);
						mc--;
					}
			}
		}
	}
	return planeswalker(player, card, event, 4);
}

int card_ghost_lit_drifter(int player, int card, event_t event){
/* CARD_ID_GHOST_LIT_DRIFTER	23047 == 0x2012c75
Ghost-Lit Drifter	|2|U
Creature - Spirit 2/2
Flying
|2|U: Another target creature gains flying until end of turn.
Channel - |X|U, Discard ~: X target creatures gain flying until end of turn. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND  ){
		if( has_mana_multi(player, MANACOST_U(1)) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE_FROM_HAND ){
		charge_mana_multi(player, MANACOST_XU(-1, 1));
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->targets[0].player = x_value;
			discard_card(player, card);
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		int card_added = add_card_to_hand(player, get_internal_card_id_from_csv_id(CARD_ID_GHOST_LIT_DRIFTER));
		card_instance_t* added = get_card_instance(player, card_added);
		added->state |= STATE_INVISIBLE;
		--hand_count[player];

		target_definition_t td;
		default_target_definition(player, card_added, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		int amount = get_card_instance(player, card)->targets[0].player;
		while( amount ){
				if( new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
					pump_ability_until_eot(player, card_added, added->targets[0].player, added->targets[0].card, 0, 0, KEYWORD_FLYING, 0);
					added->number_of_targets = 0;
				}
				else
					break;
				amount--;
		}
		obliterate_card(player, card_added);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.special = TARGET_SPECIAL_NOT_ME;

	card_instance_t *added = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, added->targets[0].player, added->targets[0].card, 0, 0, KEYWORD_FLYING, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(2, 1), 0,
									&td, "Select another target creature.");
}

int card_gilt_blade_prowler(int player, int card, event_t event){
/* CARD_ID_GILT_BLADE_PROWLER	23048 == 0x2012c7a
Gilt-Blade Prowler	|2|B
Creature - Human Rogue 2/3
|1, |T, Pay 1 life: Draw a card. Activate only if you've discarded a card this turn. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( ! get_trap_condition(player, TRAP_DISCARDED_CARDS) ){
			return 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 1, NULL, NULL);
}

int card_glimmer_bairn(int player, int card, event_t event){
/* CARD_ID_GLIMMER_BAIRN	23049 == 0x2012c7f
Glimmer Bairn	|G
Creature - Ouphe 1/2
Sacrifice a token: ~ gets +2/+2 until end of turn. */
	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a token to sacrifice.");
	test.type_flag = F1_IS_TOKEN;

	if (event == EVENT_CHECK_PUMP){
		if( generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, TYPE_NONE, &test, SARV_0) )
		{
			pumpable_power[player]+=2;
			pumpable_toughness[player]+=2;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		pump_until_eot_merge_previous(inst->parent_controller, inst->parent_card,
										inst->parent_controller, inst->parent_card, 2, 2);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, TYPE_NONE, &test, SARV_0);
}

int card_glimpse_of_tomorrow(int player, int card, event_t event){
/* CARD_ID_GLIMPSE_OF_TOMORROW	23050 == 0x2012c84
Glimpse of Tomorrow	""
Sorcery
Suspend 3-|R|R
Shuffle all permanents you own into your library, then reveal that many cards from the top of your library. Put all non-Aura permanent cards revealed this way onto the battlefield,
	then do the same for Aura cards, then put the rest on the bottom of your library in a random order. */
	if( event == EVENT_RESOLVE_SPELL ){
		warp_world_effect(player, card, player, TUTOR_BOTTOM_OF_DECK_RANDOM);
		kill_card(player, card, KILL_DESTROY);
	}
	return suspend_only(player, card, event, 3, MANACOST_R(2));
}

int card_glinting_creeper(int player, int card, event_t event){
/* CARD_ID_GLINTING_CREEPER	23051 == 0x2012c89
Glinting Creeper	|4|G
Creature - Plant 0/0
Converge - ~ enters the battlefield with two +1/+1 counters on it for each color of mana spent to cast it.
~ can't be blocked by creatures with power 2 or less. */

	converge(player, card, event);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, get_card_instance(player, card)->info_slot);
	if (event == EVENT_BLOCK_LEGALITY && current_turn == player && card == attacking_card && ! is_humiliated(player, card, AL_STATIC) )
	{
		if( get_power(affected_card_controller, affected_card) <= 2)
			event_result |= 1;
	}

  return 0;
}

int card_glorious_enforcer(int player, int card, event_t event){
/* CARD_ID_GLORIOUS_ENFORCER	23052 == 0x2012c8e
Glorious Enforcer	|5|W|W
Creature - Angel 5/5
Flying, lifelink
At the beginning of each combat, if you have more life than an opponent, ~ gains double strike until end of turn. */
	lifelink(player, card, event);

	if( beginning_of_combat(player, card, event, ANYBODY) )
		if( life[player] > life[1-player] )
			pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_DOUBLE_STRIKE, 0);

	return 0;
}

int card_goblin_anarchomancer(int player, int card, event_t event){
/* CARD_ID_GOBLIN_ANARCHOMANCER	23053 == 0x2012c93
Goblin Anarchomancer	|R|G
Creature - Goblin Shaman 2/2
Each spell you cast that's |Sred or |Sgreen costs |1 less to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_RED) )
			COST_COLORLESS--;
	}

	return 0;
}

int card_goblin_traprunner(int player, int card, event_t event){
/* CARD_ID_GOBLIN_TRAPRUNNER	23054 == 0x2012c98
Goblin Traprunner	|3|R
Creature - Goblin 4/2
Whenever ~ attacks, flip three coins. For each flip you win, create a 1/1 |Sred Goblin creature token that's tapped and attacking. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int qty = 0;
		int i;
		for(i=0; i<3; i++)
			qty += flip_a_coin(player, card);

		if( qty ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_GOBLIN, &token);
			token.pow = token.tou = 1;
			token.color_forced = COLOR_TEST_RED;
			token.action = TOKEN_ACTION_ATTACKING;
			token.qty = qty;
			generate_token(&token);
		}
	}

	return 0;
}

/* CARD_ID_GOLDMIRE_BRIDGE	23055 == 0x2012bb7
Goldmire Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |W or |B. */

int card_gouged_zealot(int player, int card, event_t event){
/* CARD_ID_GOUGED_ZEALOT	23056 == 0x2012c9d
Gouged Zealot	|3|R
Creature - Cyclops Berserker 4/3
Reach
Delirium - Whenever ~ attacks, if there are four or more card types among cards in your graveyard, ~ deals 1 damage to each creature defending player controls. */

	if( (xtrigger_condition() == XTRIGGER_ATTACKING || event == EVENT_DECLARE_ATTACKERS) ){
		if(	delirium(player) ){
			dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
		}
	}

	if ( event == EVENT_DAT_ABILITY )
		new_damage_all(player, card, 1-player, 1, NDA_ALL_CREATURES, NULL);

	return 0;
}

int card_graceful_restoration(int player, int card, event_t event){
/* CARD_ID_GRACEFUL_RESTORATION	23057 == 0x2012ca2
Graceful Restoration	|3|W|B
Sorcery
Choose one -
* Return target creature card from your graveyard to the battlefield with an additional +1/+1 counter on it.
* Return up to two target creature cards with power 2 or less from your graveyard to the battlefield. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	enum{
		CHOICE_REANIMATE_P1_P1 = 1,
		CHOICE_REANIMATE_2 = 2
	};

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
	this_test.ai_selection_mode = AI_MAX_CMC;

	test_definition_t this_test2;
	new_default_test_definition(&this_test2, TYPE_CREATURE, "Select target creature card with power 2 or less.");
	this_test2.power = 3;
	this_test2.power_flag = F5_POWER_LESSER_THAN_VALUE;
	this_test2.ai_selection_mode = AI_MAX_VALUE;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
						"Reanimate one", count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player), 10,
						"Reanimate two", new_special_count_grave(player, &this_test2), 20
						);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_REANIMATE_P1_P1 )
			return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
		if( choice == CHOICE_REANIMATE_2 )
			return generic_spell(player, card, event, GS_GRAVE_RECYCLER | GS_OPTIONAL_TARGET, NULL, NULL, 2, &this_test2);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->mode == CHOICE_REANIMATE_P1_P1 ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_PLUS1_PLUS1_COUNTER);
			}
		}
		if( instance->mode == CHOICE_REANIMATE_2 ){
			int i;
			for(i=0; i<get_card_instance(player, card)->info_slot; i++){
				int selected = validate_target_from_grave(player, card, player, i);
				if( selected != -1 ){
					reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
				}
			}
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return 0;
}

int card_grief2(int player, int card, event_t event){
/* CARD_ID_GRIEF	23058 == 0x2012f2c
Grief	|2|B|B
Creature - Elemental Incarnation 3/2
Menace
When ~ enters the battlefield, target opponent reveals their hand. You choose a nonland card from it. That player discards that card.
Evoke-Exile a |Sblack card from your hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER", 0, 0) ){
			int t_player = get_card_instance(player, card)->targets[0].player;

			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a nonland card.");
			test.type_flag = DOESNT_MATCH;
			int selected = new_select_a_card(player, t_player, TUTOR_FROM_HAND, 1, AI_MAX_VALUE, -1, &test);
			if( selected != -1 ){
				new_discard_card(t_player, selected, player, DISC_CAUSED);
			}
		}
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke_with_cards_in_hand(player, card, event, COLOR_TEST_BLACK);
}

int card_grist_the_hunger_tide(int player, int card, event_t event){
/* CARD_ID_GRIST_THE_HUNGER_TIDE	23059 == 0x2012ca7
Grist, the Hunger Tide	|1|B|G
Legendary Planeswalker - Grist (3)
As long as ~ isn't on the battlefield, it's a 1/1 Insect creature in addition to its other types.
+1: Create a 1/1 |Sblack and |Sgreen Insect creature token, then mill a card. If an Insect card was milled this way, put a loyalty counter on ~ and repeat this process.
-2: You may sacrifice a creature. When you do, destroy target creature or planeswalker.
-5: Each opponent loses life equal to the number of creature cards in your graveyard. */
	check_legend_rule(player, card, event);

	if (IS_GAA_EVENT(event)){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

		enum {
			CHOICE_INSECT = 1,
			CHOICE_SAC_AND_KILL,
			CHOICE_OPP_LOSE_LIFE,
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Insect and mill a card", 1, 10, 1,
						"Destroy creature or PW", can_target(&td), 20, -2,
						"Opponent loses life", 1, life[1-player] - count_graveyard_by_type(1-player, TYPE_CREATURE) <= 5 ? 100 : 10, -5
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_SAC_AND_KILL ){
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature to sacrifice.");
					int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &this_test);
					if( sac){
						if( new_pick_target(&td, "Select target creature or planeswalker.", 0, 1 | GS_LITERAL_PROMPT) ){
							kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
						}
						else
							state_untargettable(BYTE2(sac), BYTE3(sac), 0);
					}
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_INSECT ){
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_INSECT, &token);
				token.color_forced = COLOR_TEST_GREEN|COLOR_TEST_BLACK;
				generate_token(&token);
				while( 1 ){
						card_instance_t *source = get_card_instance(instance->parent_controller, instance->parent_card);
						source->info_slot = 0;
						special_mill(instance->parent_controller, instance->parent_card, CARD_ID_GRIST_THE_HUNGER_TIDE, player, 1);
						if( inst_info(source, CARD_ID_GRIST_THE_HUNGER_TIDE).data2 != 66 )
							break;
						else
							add_counters(player, card, instance->parent_controller, instance->parent_card, COUNTER_LOYALTY, 1);
				}
			}
			else if( choice == CHOICE_SAC_AND_KILL ){
				if( validate_target(player, card, &td, 0) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				}
			}
			else if( choice == CHOICE_OPP_LOSE_LIFE ){
					lose_life(1-player, count_graveyard_by_type(player, TYPE_CREATURE));
			}
		}
	}
	return planeswalker(player, card, event, 3);
}

/* CARD_ID_GUARDIAN_KIRIN	23060 == 0x2004aad card_unruly_mob
Guardian Kirin	|3|W
Creature - Kirin 2/3
Flying
Whenever another creature you control dies, put a +1/+1 counter on ~. */

int card_hard_evidence(int player, int card, event_t event){
/* CARD_ID_HARD_EVIDENCE	23061 == 0x2012cac
Hard Evidence	|U
Sorcery
Create a 0/3 |Sblue Crab creature token.
Investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

	if( event == EVENT_RESOLVE_SPELL ){
		generate_token_by_id(player, card, CARD_ID_CRAB);

		investigate(player, card, player);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_HARMONIC_PRODIGY	23062 == 0x200ce74 card_jeskai_windscout + the code inside "etb_ability" family functions and "sp_ebility_trigger" in "functions.c"
Harmonic Prodigy	|1|R
Creature - Human Wizard 1/3
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
If an ability of a Shaman or another Wizard you control triggers, that ability triggers an additional time. */

/* CARD_ID_HEALERS_FLOCK	23063 == 0x200415c card_child_of_night
Healer's Flock	|W|W|W
Creature - Bird 3/3
Flying, lifelink */

int card_hell_mongrel(int player, int card, event_t event){
/* CARD_ID_HELL_MONGREL	23064 == 0x2012cb1
Hell Mongrel	|3|B
Creature - Nightmare Dog 4/3
Discard a card: ~ gets +1/+1 until end of turn.
Madness |2|B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "madness" section

	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_XB(2, 1));
	}

	return card_noose_constrictor(player, card, event);
}

int card_herd_baloth(int player, int card, event_t event){
/* CARD_ID_HERD_BALOTH	23065 == 0x2012cb6
Herd Baloth	|3|G|G
Creature - Beast 4/4
Whenever one or more +1/+1 counters are put on ~, you may create a 4/4 |Sgreen Beast creature token. */

	if( one_or_more_p1_p1_counters_are_putted_on_me(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_BEAST, &token);
		token.pow = token.tou = 4;
		generate_token(&token);
	}
	return 0;
}

/* CARD_ID_IGNOBLE_HIERARCH	23066 == 0x20013e4 card_noble_hierarch
Ignoble Hierarch	|G
Creature - Goblin Shaman 0/1
Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
|T: Add |B, |R, or |G. */

int card_inevitable_betrayal(int player, int card, event_t event){
/* CARD_ID_INEVITABLE_BETRAYAL	23067 == 0x2012cbb
Inevitable Betrayal	""
Sorcery
Suspend 3-|1|U|U (Rather than cast this card from your hand, pay |1|U|U and exile it with three time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
Search target opponent's library for a creature card and put that card onto the battlefield under your control. Then that player shuffles. */

	if( !(IS_GS_EVENT(player, card, event) || event == EVENT_MODIFY_COST) )
		return 0;

	if( event == EVENT_CAN_CAST ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot == 1 )
			return basic_spell(player, card, event);
		else
			return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
		return 0;
	}

	if (event == EVENT_CAST_SPELL && affect_me(player, card) && ( played_for_free(player, card) || is_token(player, card)) )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
	}

	if (event == EVENT_RESOLVE_SPELL )
	{
		return card_bribery(player, card, event);
	}

	return suspend_only(player, card, event, 3, MANACOST_XU(1, 2));
}

/* CARD_ID_JADE_AVENGER	23068 == 0x20060dd card_samurai_enforcers
Jade Avenger	|1|G
Creature - Frog Samurai 2/2
Bushido 2 (Whenever this creature blocks or becomes blocked, it gets +2/+2 until end of turn.) */

int card_jewel_eyed_cobra(int player, int card, event_t event){
/* CARD_ID_JEWEL_EYED_COBRA	23069 == 0x2012cc0
Jewel-Eyed Cobra	|2|G
Creature - Snake 3/1
Deathtouch
When ~ dies, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

	deathtouch(player, card, event);

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}

	return 0;
}

int card_junk_winder(int player, int card, event_t event){
/* CARD_ID_JUNK_WINDER	23070 == 0x2012cc5
Junk Winder	|5|U|U
Creature - Serpent 5/6
Affinity for tokens (This spell costs |1 less to cast for each token you control.)
Whenever a token enters the battlefield under your control, tap target nonland permanent an opponent controls. It doesn't untap during its controller's next untap step. */

	if( event == EVENT_MODIFY_COST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.type_flag = F1_IS_TOKEN;
		COST_COLORLESS -= check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.type_flag = F1_IS_TOKEN;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.allowed_controller = 1-player;
		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && new_pick_target(&td, "Select target nonland permanent an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			effect_frost_titan(player, card, instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

int card_kaldra_compleat(int player, int card, event_t event){
/* CARD_ID_KALDRA_COMPLEAT	23071 == 0x2012cca
Kaldra Compleat	|7
Legendary Artifact - Equipment
Living weapon
Indestructible
Equipped creature gets +5/+5 and has first strike, trample, indestructible, haste, and "Whenever this creature deals combat damage to a creature, exile that creature."
Equip |7 */

	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( is_equipping(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		rfg_when_damage(p, c, event);

		if( event == EVENT_CHANGE_TYPE && affect_me(p, c) && ! is_humiliated(player, card, AL_TRIG) ){
			get_card_instance(p, c)->destroys_if_blocked |= DIFB_DESTROYS_ALL;
		}
		return vanilla_equipment(player, card, event, 7, 5, 5, KEYWORD_FIRST_STRIKE | KEYWORD_TRAMPLE, SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HASTE);
	}


	return living_weapon(player, card, event, 7);
}

int card_kaleidoscorch(int player, int card, event_t event){
/* CARD_ID_KALEIDOSCORCH	23072 == 0x2012ccf
Kaleidoscorch	|1|R
Sorcery
Converge - ~ deals X damage to any target, where X is the number of colors of mana spent to cast this spell.
Flashback |4|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */
	store_num_colors_paid_in_eot_toughness0(player, card, event);
	if( trigger_condition == TRIGGER_SPELL_CAST && reason_for_trigger_controller == player && trigger_cause_controller == player && trigger_cause == card && event == EVENT_TRIGGER ){
		int colors = 0, col;
		for (col = COLOR_BLACK; col <= COLOR_WHITE; ++col)
			if (mana_paid[col] > 0)
				++colors;
		get_card_instance(player, card)->eot_toughness0 = colors;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return do_flashback(player, card, event, MANACOST_XR(4, 1));
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, get_card_instance(player, card)->eot_toughness0);
		}
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_kitchen_imp(int player, int card, event_t event){
/* CARD_ID_KITCHEN_IMP	23073 == 0x2012cd4
Kitchen Imp	|3|B
Creature - Imp 2/2
Flying, haste
Madness |B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */

	haste(player, card, event);

	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_B(1));
	}

	return 0;
}

int card_knighted_myr(int player, int card, event_t event){
/* CARD_ID_KNIGHTED_MYR	23074 == 0x2012cd9
Knighted Myr	|2|W
Artifact Creature - Myr Knight 2/2
|2|W: Adapt 1. (If this creature has no +1/+1 counters on it, put a +1/+1 counter on it.)
Whenever one or more +1/+1 counters are put on ~, it gains double strike until end of turn. */

	if( one_or_more_p1_p1_counters_are_putted_on_me(player, card, event) ){
		pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_DOUBLE_STRIKE, 0);
	}

	return adapt(player, card, event, 1, MANACOST_XW(2, 1));
}

int card_landscaper_colos(int player, int card, event_t event){
/* CARD_ID_LANDSCAPER_COLOS	23075 == 0x2012cde
Landscaper Colos	|5|W
Creature - Goat Beast 4/6
When ~ enters the battlefield, put target card from an opponent's graveyard on the bottom of their library.
Basic landcycling |1|W (|1|W, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.) */
	if( IS_ACTIVATING_FROM_HAND(event) )
		return basic_landcycling(player, card, event, MANACOST_XW(1, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( count_graveyard(1-player) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on the bottom of opponent's library.");
			new_global_tutor(player, 1-player, TUTOR_FROM_GRAVE, TUTOR_BOTTOM_OF_DECK, 1, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_late_to_dinner(int player, int card, event_t event){
/* CARD_ID_LATE_TO_DINNER	23076 == 0x2012ce3
Late to Dinner	|3|W
Sorcery
Return target creature card from your graveyard to the battlefield. Create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.") */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
	this_test.ai_selection_mode = AI_MAX_CMC;

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			generate_token_by_id(player, card, CARD_ID_FOOD);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
}

int card_lazotep_chancellor(int player, int card, event_t event){
/* CARD_ID_LAZOTEP_CHANCELLOR	23077 == 0x2012ce8
Lazotep Chancellor	|U|B
Creature - Zombie Wizard 1/3
Whenever you discard a card, you may pay |1. If you do, amass 2. (Put two +1/+1 counters on an Army you control. If you don't control one, create a 0/0 black Zombie Army creature token first.) */

  if (trigger_condition == TRIGGER_DISCARD && affect_me(player, card)
	  && discard_trigger(player, card, event, player, RESOLVE_TRIGGER_AI(player), 0)
	  && charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 1))
	amass(player, card, 2);

  return 0;
}

int card_legion_vanguard(int player, int card, event_t event){
/* CARD_ID_LEGION_VANGUARD	23078 == 0x2012ced
Legion Vanguard	|1|B
Creature - Vampire Soldier 2/2
|1, Sacrifice another creature: ~ explores. (Reveal the top card of your library. Put that card into your hand if it's a land. Otherwise, put a +1/+1 counter on this creature, then put the card back or put it into your graveyard.) */

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		explore(player, card, event);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
	test.not_me = 1;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_NONE, MANACOST_X(1), 0, NULL, NULL, 0, &test, 0);
}

int card_lens_flare(int player, int card, event_t event){
/* CARD_ID_LENS_FLARE	23079 == 0x2012cf2
Lens Flare	|4|W
Instant
Affinity for artifacts (This spell costs |1 less to cast for each artifact you control.)
~ deals 5 damage to target attacking or blocking creature. */
	affinity(player, card, event, TYPE_ARTIFACT, -1);
	return card_sandblast(player, card, event);
}

int card_lightning_spear(int player, int card, event_t event){

/* CARD_ID_LIGHTNING_SPEAR	23080 == 0x2012cf7
Lightning Spear	|1|R
Artifact - Equipment
Equipped creature gets +1/+0 and has trample.
|2|R, Sacrifice ~: It deals 3 damage to any target.
Equip |1 */

	attached_gets_pt(player, card, event, 1, 0);
	attached_gets_kw(player, card, event, KEYWORD_TRAMPLE, SP_KEYWORD_0);
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_EQUIP = 1,
		CHOICE_SAC_DAMAGE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		int result = basic_equipment(player, card, event, 1);
		if( ! result ){
			result = generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2, 1), 0, &td, NULL);
		}
		return result;
	}

    if( event == EVENT_ACTIVATE ){
		int abils[3] = {0, can_activate_basic_equipment(player, card, event, 1),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2, 1), 0, &td, NULL)};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
							"Equip", abils[1], 5,
							"Sac & damage", abils[2], 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 1);
		}
		if( choice == CHOICE_SAC_DAMAGE ){
			generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2, 1), 0, &td, "TARGET_ANY");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->mode == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 1);
		}
		if( instance->mode == CHOICE_SAC_DAMAGE ){
			td.illegal_abilities = instance->targets[1].player;
			if( valid_target(&td) ){
				damage_target0(player, card, 3);
			}
		}
	}

	return 0;
}

int card_liquimetal_torque(int player, int card, event_t event){
/* CARD_ID_LIQUIMETAL_TORQUE	23081 == 0x2012cfc
Liquimetal Torque	|2
Artifact
|T: Add |C.
|T: Target nonland permanent becomes an artifact in addition to its other types until end of turn. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );
	td.illegal_type = TYPE_LAND;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_ACTIVATE ){
		int choice = instance->mode = instance->number_of_targets = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, NULL) )
		{
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Turn nonland permanent into artifact\n Cancel", 1);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td, "Select target nonland permanent.");
			if( spell_fizzled != 1 ){
				if( is_what(instance->targets[0].player, instance->targets[0].card, TYPE_ARTIFACT) )
					ai_modifier -= 100;
				instance->mode = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
		}
		if( choice == 2 ){
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION && instance->mode == 1 ){
		if( valid_target(&td) ){
			turn_into_artifact(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	return 0;
}

int card_loathsome_curator(int player, int card, event_t event){
/* CARD_ID_LOATHSOME_CURATOR	23082 == 0x2012d01
Loathsome Curator	|4|B
Creature - Gorgon Wizard 5/4
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
Menace
When ~ exploits a creature, destroy target creature you don't control with mana value 3 or less. */

	menace(player, card, event);

	if( exploit(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = 1-player;
		td.extra = 3;
		td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target creature you don't control with mana value 3 or less.", 0, GS_LITERAL_PROMPT) ){
			kill_target0(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_lonis_cryptozoologist(int player, int card, event_t event){
/* CARD_ID_LONIS_CRYPTOZOOLOGIST	23083 == 0x2012d06
Lonis, Cryptozoologist	|G|U
Legendary Creature - Snake Elf Scout 1/2
Whenever another nontoken creature enters the battlefield under your control, investigate.
|T, Sacrifice X Clues: Target opponent reveals the top X cards of their library. You may put a nonland permanent card with mana value X or less from among them onto the battlefield under your control.
	That player puts the rest on the bottom of their library in a random order. */

	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && !(trigger_cause_controller == player && trigger_cause == card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		investigate(player, card, player);
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test2;
	new_default_test_definition(&test2, TYPE_PERMANENT, "Select a Clue to sacrifice,");
	test2.subtype = SUBTYPE_CLUE;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, NULL, NULL, TYPE_NONE, &test2, SARV_REPORT_COUNT);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, NULL, NULL, TYPE_NONE, &test2, SARV_REPORT_COUNT);
		set_inst_info(instance, CARD_ID_LONIS_CRYPTOZOOLOGIST, instance->info_slot, 0);
		instance->info_slot = 0;
	}


	if( event == EVENT_RESOLVE_ACTIVATION ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_NONE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allowed_controller = 1-player;
		if( valid_target(&td) ){
			int amt = inst_info(instance, CARD_ID_LONIS_CRYPTOZOOLOGIST).data;
			clear_info(instance, CARD_ID_LONIS_CRYPTOZOOLOGIST);
			char buffer[100];
			scnprintf(buffer, 100, "Select a nonland permanent with mana value %d or less.", amt);
			test_definition_t test3;
			new_default_test_definition(&test3, TYPE_SPELL | TYPE_LAND, buffer);
			test3.type_flag = DOESNT_MATCH;
			test3.cmc = amt+1;
			test3.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			reveal_top_cards_of_library_and_choose(player, card, 1-player, amt, 0, TUTOR_PLAY, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 1, &test3);
		}
	}

	return 0;
}

/* CARD_ID_LOSE_FOCUS	23084
Lose Focus	|1|U
Instant
Replicate |U (When you cast this spell, copy it for each time you paid its replicate cost. You may choose new targets for the copies.)
Counter target spell unless its controller pays |2. */

int card_lucid_dreams(int player, int card, event_t event){
/* CARD_ID_LUCID_DREAMS	23085 == 0x2012d0b
Lucid Dreams	|3|U|U
Sorcery
Draw X cards, where X is the number of card types among cards in your graveyard. */

	if( event == EVENT_RESOLVE_SPELL){
		draw_cards(player, count_types_in_grave(player));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int magus_of_the_bridge_effect(int player, int card, event_t event){

	//In case something is copying Miara and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_MAGUS_OF_THE_BRIDGE ){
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
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				this_test.type_flag = F1_NO_TOKEN;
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
				count_for_gfp_ability(player, card, event, player, 0, &this_test);
			}
		}
	}


	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			token.pow = token.tou = 2;
			token.color_forced = COLOR_TEST_BLACK;
			token.qty = amount;
			generate_token(&token);
			kill_card(player, card, KILL_EXILE);
		}
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_magus_of_the_bridge(int player, int card, event_t event){
/* CARD_ID_MAGUS_OF_THE_BRIDGE	23086 == 0x2012d10
Magus of the Bridge	|B|B|B
Creature - Human Wizard 4/4
Whenever a nontoken creature is put into your graveyard from the battlefield, create a 2/2 |Sblack Zombie creature token.
When a creature is put into an opponent's graveyard from the battlefield, exile ~. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == magus_of_the_bridge_effect ){
					if( (inst->damage_target_player == player && inst->damage_target_card == card) ||
						(inst->targets[0].player == player && inst->targets[0].card == card) )
					{
						found = 1;
						break;
					}
				}
			}
		}
		if( ! found ){
			int legacy = create_targetted_legacy_effect(player, card, &magus_of_the_bridge_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = F1_NO_TOKEN;
		count_for_gfp_ability_and_store_values(player, card, event, ANYBODY, 0, &this_test, GFPC_TRACK_CONTROLLER, 0);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			token.pow = token.tou = 2;
			token.color_forced = COLOR_TEST_BLACK;
			token.qty = amount;
			generate_token(&token);

			if( BYTE1(result) )
				kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

/* CARD_ID_MARBLE_GARGOYLE	23087 == 0x200cb81 card_aven_flock
Marble Gargoyle	|2|W
Artifact Creature - Gargoyle 2/2
Flying
|W: ~ gets +0/+1 until end of turn. */

int card_master_of_death(int player, int card, event_t event){
/* CARD_ID_MASTER_OF_DEATH	23088 == 0x2012d15
Master of Death	|1|U|B
Creature - Zombie Wizard 3/1
When ~ enters the battlefield, surveil 2.
At the beginning of your upkeep, if ~ is in your graveyard, you may pay 1 life. If you do, return it to your hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		surveil(player, 2);
	}

	if( event == EVENT_GRAVEYARD_ABILITY_UPKEEP ){
		int choice = 1;
		if( can_pay_life_as_cost_for_spells_or_activated_abilities(player, 1) )
			choice = do_dialog(player, player, card, -1, -1," Return Master of Death to your hand\n decline", life[player]-1 > 5 ? 0 : 1);
		if( choice == 0 ){
			lose_life(player, 1);
			card_instance_t *instance = get_card_instance(player, card);
			instance->state &= ~STATE_INVISIBLE;
			++hand_count[player];
			return -1;
		}
		return -2;
	}

	return 0;
}

int card_mental_journey(int player, int card, event_t event){
/* CARD_ID_MENTAL_JOURNEY	23089 == 0x2012d1a
Mental Journey	|4|U|U
Instant
Draw three cards.
Basic landcycling |1|U (|1|U, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.) */
	if( IS_ACTIVATING_FROM_HAND(event) )
		return basic_landcycling(player, card, event, MANACOST_XU(1, 1));

	if( event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_mine_collapse(int player, int card, event_t event){
/* CARD_ID_MINE_COLLAPSE	23090 == 0x2012d1f
Mine Collapse	|3|R
Instant
If it's your turn, you may sacrifice |Ha Mountain rather than pay this spell's mana cost.
~ deals 5 damage to target creature or planeswalker. */

	if( event == EVENT_MODIFY_COST ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_MOUNTAIN;
		if( current_turn == player && new_can_sacrifice_as_cost(player, card, &test) ){
			get_card_instance(player, card)->info_slot = 1;
			null_casting_cost(player, card);
		}
		else{
			get_card_instance(player, card)->info_slot = 0;
		}
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->info_slot == 1 ){
			int choice = 1;
			if( has_mana_to_cast_iid(player, event, instance->internal_card_id) ){
				choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
								"Sacrifice a mountain", 1, count_subtype(player, TYPE_LAND, -1) * 2,
								"Cast normally", 1, 5);
			}

			if( choice == 1 ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_PERMANENT, "Select a Mountain to sacrifice.");
			    test.subtype = SUBTYPE_MOUNTAIN;

				new_sacrifice(player, card, player, SAC_AS_COST, &test);
				td.allow_cancel = 0;
			}
			else if( choice == 2 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				 spell_fizzled = 1;
			 }
		}
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 5);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_MISTVAULT_BRIDGE	23091 == 0x2012bb7
Mistvault Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |U or |B. */

int card_moderation(int player, int card, event_t event){
/* CARD_ID_MODERATION	23092 == 0x2012d24
Moderation	|1|W|U
Enchantment
You can't cast more than one spell each turn.
Whenever you cast a spell, draw a card. */

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && ! is_what(affected_card_controller, affected_card, TYPE_LAND) && get_specific_storm_count(affected_card_controller) > 0 ){
			infinite_casting_cost();
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		draw_cards(player, 1);
	}

	if( event == EVENT_SHOULD_AI_PLAY ){
		int value = hand_count[player] < 3 ? 8 : -8;
		ai_modifier += (player == HUMAN) ? -8 : value;
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	return 0;
}

int card_monoskelion(int player, int card, event_t event){
/* CARD_ID_MONOSKELION	23093 == 0x2012d29
Monoskelion	|2
Artifact Creature - Construct 1/1
~ enters the battlefield with a +1/+1 counter on it.
|1, Remove a +1/+1 counter from ~: It deals 1 damage to any target. */
	return triskelion_like_creature(player, card, event, 1, MANACOST_X(1));
}

int card_mount_velus_manticore(int player, int card, event_t event){
/* CARD_ID_MOUNT_VELUS_MANTICORE	23094 == 0x2012d2e
Mount Velus Manticore	|2|R|R
Enchantment Creature - Manticore 3/4
At the beginning of combat on your turn, you may discard a card. When you do, ~ deals X damage to any target, where X is the number of card types the discarded card has. */

	if( beginning_of_combat(player, card, event, player) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
		if( selected > -1 ){
			int amount = num_bits_set((get_type(player, selected) & ~TYPE_INTERRUPT));
			if( is_tribal(player, selected) )
				amount++;
			discard_card(player, selected);
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
			td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
			td.allow_cancel = 0;
			if( can_target(&td) && new_pick_target(&td, "TARGET_ANY", 0, 0) ){
				damage_target0(player, card, amount);
				get_card_instance(player, card)->number_of_targets = 0;
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_murktide_regent(int player, int card, event_t event){
/* CARD_ID_MURKTIDE_REGENT	23095 == 0x2012d33
Murktide Regent	|5|U|U
Creature - Dragon 3/3
Delve (Each card you exile from your graveyard while casting this spell pays for |1.)
Flying
~ enters the battlefield with a +1/+1 counter on it for each instant and sorcery card exiled with it.
Whenever an instant or sorcery card leaves your graveyard, put a +1/+1 counter on ~. */

	delve(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		DECL_INST();
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, inst_info(inst, CARD_ID_MURKTIDE_REGENT).data); // See "delve" and "cast_spell_with_delve" in "future_sight.c"
		clear_info(inst, CARD_ID_MURKTIDE_REGENT);
	}

	if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player ){
		if( in_play(player, card) ){
			add_1_1_counters(player, card, player, card, BYTE1(event_result));
		}
	}

	return 0;
}

int card_myr_scrapling(int player, int card, event_t event){
/* CARD_ID_MYR_SCRAPLING	23096 == 0x2012d38
Myr Scrapling	|1
Artifact Creature - Myr 1/1
Sacrifice ~: Put a +1/+1 counter on target creature. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_mystic_redaction(int player, int card, event_t event){
/* CARD_ID_MYSTIC_REDACTION	23097 == 0x2012d3d
Mystic Redaction	|2|U
Enchantment
At the beginning of your upkeep, scry 1.
Whenever you discard a card, each opponent mills two cards. (They put the top two cards of their library into their graveyard.) */
	upkeep_trigger_ability(player, card, event, player);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
		scry(player, 1);

	if (discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0))
		mill(1-player, 2);

	return global_enchantment(player, card, event);
}

int card_necrogoyf(int player, int card, event_t event){
/* CARD_ID_NECROGOYF	23098 == 0x2012d42
Necrogoyf	|3|B|B
Creature - Lhurgoyf 100/4
~'s power is equal to the number of creature cards in all graveyards.
At the beginning of each player's upkeep, that player discards a card.
Madness |1|B|B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */

	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_XB(1, 2));
	}

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
		new_multidiscard(current_turn, 1, DISC_CAUSED, player);

	if ( event == EVENT_POWER && affect_me(player, card) )
		set_base_pt(count_graveyard_by_type(player, TYPE_CREATURE) + count_graveyard_by_type(1-player, TYPE_CREATURE));

	return 0;
}

int card_necromancers_familiar(int player, int card, event_t event){
/* CARD_ID_NECROMANCERS_FAMILIAR	23099 == 0x2012d47
Necromancer's Familiar	|3|B
Creature - Bird Spirit 3/1
Flying
Hellbent - ~ has lifelink as long as you have no cards in hand.
|B, Discard a card: ~ gains indestructible until end of turn. Tap it. */
	if ( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && ! hand_count[player] )
		lifelink(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, KEYWORD_0, SP_KEYWORD_INDESTRUCTIBLE);
		tap_card(instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_B(1), 0, NULL, NULL);
}

int card_nested_shambler(int player, int card, event_t event){
/* CARD_ID_NESTED_SHAMBLER	23100 == 0x2012d4c
Nested Shambler	|B
Creature - Zombie 1/1
When ~ dies, create X tapped 1/1 |Sgreen Squirrel creature tokens, where X is ~'s power. */
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SQUIRREL, &token);
		token.action = TOKEN_ACTION_TAPPED;
		token.qty = get_power(player, card);
		generate_token(&token);
	}

	return 0;
}

int card_nettlecyst(int player, int card, event_t event){
/* CARD_ID_NETTLECYST	23101 == 0x2012d51
Nettlecyst	|3
Artifact - Equipment
Living weapon (When this Equipment enters the battlefield, create a 0/0 black Phyrexian Germ creature token, then attach this to it.)
Equipped creature gets +1/+1 for each artifact and/or enchantment you control.
Equip |2 */

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS )
		attached_gets_pt(player, card, event, count_permanents_by_type(player, TYPE_ARTIFACT | TYPE_ENCHANTMENT), count_permanents_by_type(player, TYPE_ARTIFACT | TYPE_ENCHANTMENT));

	return living_weapon(player, card, event, 2);
}

int card_nykthos_paragon(int player, int card, event_t event){
/* CARD_ID_NYKTHOS_PARAGON	23102 == 0x2012d56
Nykthos Paragon	|4|W|W
Enchantment Creature - Human Soldier 4/6
Whenever you gain life, you may put that many +1/+1 counters on each creature you control. Do this only once each turn. */
	int amount;
	if( (amount = trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_AI(player))) && get_card_instance(player, card)->info_slot != 66 && in_play(player, card) ){
		manipulate_type(player, card, ANYBODY, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_P1_P1, amount));
		set_inst_info(get_card_instance(player, card), CARD_ID_NYKTHOS_PARAGON, 0, 66);
	}

	if( event == EVENT_CLEANUP )
		clear_info(get_card_instance(player, card), CARD_ID_NYKTHOS_PARAGON);

	return global_enchantment(player, card, event);
}

int card_obsidian_charmaw(int player, int card, event_t event){
/* CARD_ID_OBSIDIAN_CHARMAW	23103 == 0x2012d5b
Obsidian Charmaw	|3|R|R
Creature - Dragon 4/4
This spell costs |1 less to cast for each land your opponents control that could produce |C.
Flying
When ~ enters the battlefield, destroy target nonbasic land an opponent controls. */

	if( event == EVENT_MODIFY_COST && affect_me(player, card) ){
		int amount = 0;
		int c;
		for(c=0; c<active_cards_count[1-player]; c++){
			if( in_play(1-player, c) && is_what(1-player, c, TYPE_LAND) && can_produce_colorless(1-player, c) )
				amount++;
		}
		COST_COLORLESS -= amount;
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_LAND);
		td1.required_subtype = SUBTYPE_BASIC;
		td1.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
		td1.allowed_controller = td1.preferred_controller = 1-player;
		td1.allow_cancel = 0;

		card_instance_t *instance= get_card_instance(player, card);

		if( can_target(&td1) && new_pick_target(&td1, "Select target nonbasic land an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			action_on_target(player, card, 0, ACT_KILL_DESTROY);
			instance->number_of_targets = 0;
		}
	}
	return 0;
}

int card_orchard_strider(int player, int card, event_t event){
/* CARD_ID_ORCHARD_STRIDER	23104 == 0x2012d60
Orchard Strider	|4|G|G
Creature - Treefolk 6/4
When ~ enters the battlefield, create two Food tokens. (They're artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
Basic landcycling |1|G (|1|G, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.) */
	if( IS_ACTIVATING_FROM_HAND(event) )
		return basic_landcycling(player, card, event, MANACOST_XG(1, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_FOOD, 2);
	}

	return 0;
}

/* CARD_ID_ORNITHOPTER_OF_PARADISE	23105 == 0x200b164 card_generic_noncombat_1_mana_producing_creature
Ornithopter of Paradise	|2
Artifact Creature - Thopter 0/2
Flying
|T: Add one mana of any color. */

int card_out_of_time(int player, int card, event_t event){
/* CARD_ID_OUT_OF_TIME	23106 == 0x2012d65
Out of Time	|1|W|W
Enchantment
When ~ enters the battlefield, untap all creatures, then phase them out until ~ leaves the battlefield. Put a time counter on ~ for each creature phased out this way.
Vanishing (At the beginning of your upkeep, remove a time counter from this enchantment. When the last is removed, sacrifice it.) */
	if( event == EVENT_CAN_CAST ){
		return 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += count_subtype(1-player, TYPE_CREATURE, -1) * 5;
		ai_modifier -= count_subtype(player, TYPE_CREATURE, -1) * 5;
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int marked[151][2];
		int mc = 0;
		int amount = 0;
		CYCLE_ALL_CARDS(p, c, 	{
									if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
										marked[mc][0] = p;
										marked[mc][1] = c;
										mc++;
									}
								};
		);
		mc--;
		while( mc > -1 ){
				untap_card(marked[mc][0], marked[mc][1]);
				phase_out_target_until_source_leaves_play(player, card, marked[mc][0], marked[mc][1]);
				amount++;
				mc--;
		}
		add_counters(player, card, player, card, COUNTER_TIME, amount);
	}

	vanishing(player, card, event, 0);

	return 0;
}

/* CARD_ID_PARCEL_MYR	23107 == 0x200e84b card_clue
Parcel Myr	|1|U
Artifact Creature - Clue Myr 2/1
|2, Sacrifice ~: Draw a card. */

int card_persist2(int player, int card, event_t event){
/* CARD_ID_PERSIST	23108 == 0x2012f31
Persist	|1|B
Sorcery
Return target nonlegendary creature card from your graveyard to the battlefield with a -1/-1 counter on it. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select target nonlegendary creature card.");
	this_test.ai_selection_mode = AI_MAX_CMC;
	this_test.subtype = SUBTYPE_LEGEND;
	this_test.subtype_flag = DOESNT_MATCH;


	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_MINUS1_MINUS1_COUNTER);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
}

/* CARD_ID_PHANTASMAL_DREADMAW	23109 == 0x2003167 card_skulking_ghost
Phantasmal Dreadmaw	|2|U|U
Creature - Dinosaur Illusion 6/6
Trample
When ~ becomes the target of a spell or ability, sacrifice it. */

int card_piercing_rays(int player, int card, event_t event){
/* CARD_ID_PIERCING_RAYS	23110 == 0x2012d6a
Piercing Rays	|1|W
Sorcery
Exile target tapped creature.
Forecast - |2|W, Reveal ~ from your hand: Tap target untapped creature. (Activate this ability only during your upkeep and only once each turn.) */

	if( ! IS_ACTIVATING_FROM_HAND(event) ){
		return card_excoriate(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND ){
		if( has_mana_multi(player, MANACOST_XW(2, 1)) && can_target(&td) && instance->info_slot != 1 && current_phase == PHASE_UPKEEP){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE_FROM_HAND ){
		instance->number_of_targets = 0;
		charge_mana_multi(player, MANACOST_XW(2, 1));
		if( spell_fizzled != 1 && new_pick_target(&td, "Select target untapped creature.", 0, GS_LITERAL_PROMPT) ){
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_piru_the_volatile(int player, int card, event_t event){
/* CARD_ID_PIRU_THE_VOLATILE	23111 == 0x2012d6f
Piru, the Volatile	|2|R|R|W|W|B|B
Legendary Creature - Elder Dragon 7/7
Flying, lifelink
At the beginning of your upkeep, sacrifice ~ unless you pay |R|W|B.
When ~ dies, it deals 7 damage to each nonlegendary creature. */

	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	if( trigger_condition == TRIGGER_UPKEEP && current_turn == player )
		upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		charge_mana_multi(player, MANACOST_RWB(1, 1, 1));
		if( spell_fizzled == 1 ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_LEGEND;
		this_test.subtype_flag = DOESNT_MATCH;
		new_damage_all(player, card, ANYBODY, 7, 0, &this_test);
	}

	return 0;
}

/* CARD_ID_POWER_DEPOT	23112
Power Depot	""
Artifact Land
~ enters the battlefield tapped.
|T: Add |C.
|T: Add one mana of any color. Spend this mana only to cast artifact spells or activate abilities of artifacts.
Modular 1 */

int card_priest_of_fell_rites(int player, int card, event_t event){
/* CARD_ID_PRIEST_OF_FELL_RITES	23113 == 0x2012d74
Priest of Fell Rites	|W|B
Creature - Human Warlock 2/2
|T, Pay 3 life, Sacrifice ~: Return target creature card from your graveyard to the battlefield. Activate only as a sorcery.
Unearth |3|W|B (|3|W|B: Return this card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of the next end step or if it would leave the battlefield. Unearth only as a sorcery.) */

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_graveyard_by_type(player, TYPE_CREATURE) > 0 && ! graveyard_has_shroud(player)){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED | GAA_SACRIFICE_ME, MANACOST0, 3, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");

		get_card_instance(player, card)->number_of_targets = 0;
		int selected = select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &this_test, 0);
		if( selected == -1 ){
			spell_fizzled = 1;
			return 0;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED | GAA_SACRIFICE_ME, MANACOST0, 3, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
	}

	return unearth(player, event, MANACOST_XWB(3, 1, 1));
}

int card_prismatic_ending(int player, int card, event_t event){
/* CARD_ID_PRISMATIC_ENDING	23114 == 0x2012d79
Prismatic Ending	|X|W
Sorcery
Converge - Exile target nonland permanent if its mana value is less than or equal to the number of colors of mana spent to cast this spell. */
	store_num_colors_paid_in_eot_toughness0(player, card, event);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			if( get_cmc(instance->targets[0].player, instance->targets[0].card) <= instance->eot_toughness0 )
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);
}

int card_profane_tutor(int player, int card, event_t event){
/* CARD_ID_PROFANE_TUTOR	23115 == 0x2012d7e
Profane Tutor	""
Sorcery
Suspend 2-|1|B (Rather than cast this card from your hand, pay |1|B and exile it with two time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
Search your library for a card, put that card into your hand, then shuffle. */
	if (event == EVENT_RESOLVE_SPELL)
	{
		return card_demonic_tutor(player, card, event);
	}

  return suspend_only(player, card, event, 2, MANACOST_XB(1,1));
}

int card_prophetic_titan(int player, int card, event_t event){
/* CARD_ID_PROPHETIC_TITAN	23116 == 0x2012d83
Prophetic Titan	|4|U|R
Creature - Giant Wizard 4/4
Delirium - When ~ enters the battlefield, choose one. If there are four or more card types among cards in your graveyard, choose both instead.
* ~ deals 4 damage to any target.
* Look at the top four cards of your library. Put one of them into your hand and the rest on the bottom of your library in a random order. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);
		int choice;
		if( ! delirium(player) && can_target(&td) ){
			choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_AUTOCHOOSE_IF_1,
							"4 damage to any target", can_target(&td), 3,
							"Look at top four of library", 1, 7-hand_count[player]);
		}
		else{
			choice = 3;
		}
		if( (choice & 1) && new_pick_target(&td, "TARGET_ANY", 0, 1) ){
			damage_target0(player, card, 4);
			instance->number_of_targets = 0;
		}
		if( choice & 2 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to add to your hand.");
			reveal_top_cards_of_library_and_choose(player, card, player, 4, 1, TUTOR_HAND, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		}
	}

	return 0;
}

int card_radiant_epicure(int player, int card, event_t event){
/* CARD_ID_RADIANT_EPICURE	23117 == 0x2012d88
Radiant Epicure	|4|B
Creature - Vampire Wizard 5/5
Converge - When ~ enters the battlefield, each opponent loses X life and you gain X life, where X is the number of colors of mana spent to cast this spell. */

	converge(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int amount = get_card_instance(player, card)->info_slot;
		lose_life(1-player, amount);
		gain_life(player, amount);
	}

	return 0;
}

int card_ragavan_nimble_pilferer(int player, int card, event_t event){
/* CARD_ID_RAGAVAN_NIMBLE_PILFERER	23118 == 0x2012d8d
Ragavan, Nimble Pilferer	|R
Legendary Creature - Monkey Pirate 2/1
Whenever ~ deals combat damage to a player, create a Treasure token and exile the top card of that player's library. Until end of turn, you may cast that card.
Dash |1|R (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.) */

	check_legend_rule(player, card, event);

	dash(player, card, event, MANACOST_XR(1, 1));

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int p;
		for(p=0; p<2; p++){
			while( times_damaged[p] ){
				generate_token_by_id(player, card, CARD_ID_TREASURE);
				exile_top_x_card_you_may_play_them(player, card, 1, NULL, p, MPCFE_UNTIL_EOT);
				times_damaged[p]--;
			}
		}
	}
	return 0;
}

/* CARD_ID_RAKDOS_HEADLINER	23119 == 0x200a98a card_deepcavern_imp
Rakdos Headliner	|B|R
Creature - Devil 3/3
Haste
Echo-Discard a card. (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.) */

int card_ravenous_squirrel(int player, int card, event_t event){
/* CARD_ID_RAVENOUS_SQUIRREL	23120 == 0x2012d92
Ravenous Squirrel	|BG
Creature - Squirrel 1/1
Whenever you sacrifice an artifact or creature, put a +1/+1 counter on ~.
|1|B|G, Sacrifice an artifact or creature: You gain 1 life and draw a card. */
	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t* affected = in_play(affected_card_controller, affected_card);
		if( affected && affected_card_controller == player &&
			is_what(affected_card_controller, affected_card, TYPE_CREATURE | TYPE_ARTIFACT) &&
			affected->kill_code == KILL_SACRIFICE &&
			!check_special_flags(affected_card_controller, affected_card, SF_KILL_STATE_BASED_ACTION) )
		{
			card_instance_t *instance = get_card_instance(player, card);
			if( instance->targets[11].player < 0 ){
				instance->targets[11].player = 0;
			}
			SET_BYTE0(instance->targets[11].player)++;
		}
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			add_1_1_counters(player, card, player, card, amount);
		}
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_ARTIFACT, "Select a creature or an artifact to sacrifice.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
		gain_life(player, 1);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XBG(1, 1, 1), 0, NULL, NULL, TYPE_NONE, &this_test, SARV_0);
}

int card_raving_visionary(int player, int card, event_t event){
/* CARD_ID_RAVING_VISIONARY	23121 == 0x2012d97
Raving Visionary	|1|U
Creature - Merfolk Wizard 1/1
|U, |T: Draw a card, then discard a card.
Delirium - |2|U, |T: Draw a card. Activate only if there are four or more card types among cards in your graveyard. */
	if (!IS_GAA_EVENT(event))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( delirium(player) && generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(2, 1), 0, NULL, NULL) )
			return 1;
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_U(1), 0, NULL, NULL);
	}

	if (event == EVENT_ACTIVATE )
	{
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
							"Draw & discard", generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_U(1), 0, NULL, NULL), 5,
							"Draw a card", delirium(player) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XU(2, 1), 0, NULL, NULL), 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		// Same logic as Jalum Tome.
		int c, total_lands = 0;
		for (c = 0; c < active_cards_count[player]; ++c)
			if ((in_play(player, c) || in_hand(player, c)) && is_what(player, c, TYPE_LAND))
				++total_lands;

		if (total_lands <= 2 || total_lands >= 8)
			ai_modifier += 48;

		if( instance->mode == 1 )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_U(1), 0, NULL, NULL);
		if( instance->mode == 2 )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(2, 1), 0, NULL, NULL);
	}

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		draw_a_card(player);
		if( instance->mode == 1 )
			discard(player, 0, player);
	}

	return 0;
}

/* CARD_ID_RAZORTIDE_BRIDGE	23122 == 0x2012bb7
Razortide Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |W or |U. */

int card_recalibrate(int player, int card, event_t event){
/* CARD_ID_RECALIBRATE	23123 == 0x2012d9c
Recalibrate	|1|U
Instant
Return target creature to its owner's hand. If you've discarded a card this turn, draw a card. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			if( get_trap_condition(player, TRAP_DISCARDED_CARDS) )
				draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_resurgent_belief(int player, int card, event_t event){
/* CARD_ID_RESURGENT_BELIEF	23124 == 0x2012da1
Resurgent Belief	""
Sorcery
Suspend 2-|1|W (Rather than cast this card from your hand, pay |1|W and exile it with two time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
Return all enchantment cards from your graveyard to the battlefield. (Auras with nothing to enchant remain in your graveyard.) */

	if( event == EVENT_RESOLVE_SPELL )
		return card_replenish(player, card, event);

	return suspend_only(player, card, event, 2, MANACOST_XW(1, 1));
}

int card_revolutionist(int player, int card, event_t event){
/* CARD_ID_REVOLUTIONIST	23125 == 0x2012da6
Revolutionist	|5|R
Creature - Human Wizard 3/3
When ~ enters the battlefield, return target instant or sorcery card from your graveyard to your hand.
Madness |3|R (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */
	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_XR(3, 1));
	}
	return card_archaeomancer(player, card, event);
}

int card_rift_sower(int player, int card, event_t event){
/* CARD_ID_RIFT_SOWER	23126 == 0x2012dab
Rift Sower	|2|G
Creature - Elf Druid 1/3
|T: Add one mana of any color.
Suspend 2-|G (Rather than cast this card from your hand, you may pay |G and exile it with two time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost. It has haste.) */
	if( event == EVENT_MODIFY_COST || IS_GS_EVENT(player, card, event) )
		return suspend(player, card, event, 2, MANACOST_G(1), NULL, NULL);
	return card_generic_noncombat_1_mana_producing_creature(player, card, event);
}

int card_rise_and_shine(int player, int card, event_t event){
/* CARD_ID_RISE_AND_SHINE	23127 == 0x2012db0
Rise and Shine	|1|U
Sorcery
Target noncreature artifact you control becomes a 0/0 artifact creature. Put four +1/+1 counters on each artifact that became a creature this way.
Overload |4|U|U (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.") */
	if( IS_GS_EVENT(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.illegal_type = TYPE_CREATURE;
		td.allowed_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_CAST ){
			if( basic_spell(player, card, event) ){
				if( instance->info_slot == 1 ){
					return 1;
				}
				return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
			}
		}

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			int result = 1;
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				result = pay_overload(player, card, MANACOST_XU(4, 2));
			}
			if( result == 1 ){
				new_pick_target(&td, "Select targer noncreature artifact", 0, 1 | GS_LITERAL_PROMPT);
				if(	spell_fizzled == 1 ){
					return 0;
				}
			}
			instance->info_slot |= result;
			ai_modifier += 0;
		}

		if( event == EVENT_RESOLVE_SPELL ){
			if( instance->info_slot & 2 ){
				int marked[151];
				int mc = 0;
				int c;
				for(c=0; c<active_cards_count[player]; c++){
					if( in_play(player, c) && is_what(player, c, TYPE_ARTIFACT) && ! is_what(player, c, TYPE_CREATURE) ){
						marked[mc] = c;
						mc++;
					}
				}
				mc--;
				while( mc > -1 ){
					add_1_1_counters(player, card, player, marked[mc], 4);
					artifact_animation(player, card, player, marked[mc], 0, 0, 0, 0, 0);
					mc--;
				}
			}
			else{
				if( valid_target(&td) ){
					add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 4);
					artifact_animation(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, 0, 0);
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return overload(player, card, event, MANACOST_XU(4, 2));
}

int card_rishadan_dockhand(int player, int card, event_t event){
/* CARD_ID_RISHADAN_DOCKHAND	23128 == 0x2012db5
Rishadan Dockhand	|U
Creature - Merfolk 1/2
|H2Islandwalk (This creature can't be blocked as long as defending player controls |Han Island.)
|1, |T: Tap target land. */
	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	if( event == EVENT_ACTIVATE  ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_LAND");
		if( spell_fizzled != 1){
			ai_mod_for_tap_effects(player, card, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		tap_card(instance->targets[0].player, instance->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_LAND");
}

int card_road_ruin(int player, int card, event_t event){
/* CARD_ID_ROAD_RUIN	23130 == 0x2012dba
Road // Ruin	|2|G|/|1|R|R
Instant // Sorcery
Search your library for a basic land card, put it onto the battlefield tapped, then shuffle.
//
Aftermath (Cast this spell only from your graveyard. Then exile it.)
Ruin deals damage to target creature equal to the number of lands you control. */

	target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL)){
			return aftermath(player, card, event, MANACOST_XR(1, 2), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return basic_spell(player, card, EVENT_CAST_SPELL);
	if( event == EVENT_PLAY_SECOND_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			return card_rampant_growth(player, card, event);
		}
		if( get_aftermath(player, card) ){
		    if( valid_target(&td) ){
				damage_target0(player, card, count_subtype(player, TYPE_LAND, -1));
		    }
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(1, 2), 0);
}

/* CARD_ID_RUSTVALE_BRIDGE	23132 == 0x2012bb7
Rustvale Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |R or |W. */

int card_said_done(int player, int card, event_t event){
/* CARD_ID_SAID_DONE	23134 == 0x2012dbf
Said // Done	|2|U|/|3|U
Sorcery // Instant
Return target instant or sorcery card from your graveyard to your hand.
//
Tap up to two target creatures. Those creatures don't untap during their controller's next untap step. */
	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_SPELL);
		int can_play_said = new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) && can_sorcery_be_played(player, event);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		generic_split_card(player, card, event, CARD_ID_SAID, can_play_said, 10, CARD_ID_DONE, can_target(&td), 8);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		get_card_instance(player, card)->number_of_targets = 0;
		return card_call_to_mind(player, card, EVENT_CAST_SPELL);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		get_card_instance(player, card)->number_of_targets = 0;
		return card_frost_breath(player, card, EVENT_CAST_SPELL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t *instance= get_card_instance(player, card);

	int priority_said = 5;
	int priority_done = 10;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_SPELL);
	int can_play_said = new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) && can_sorcery_be_played(player, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		priority_said = current_turn == player && current_phase > PHASE_DECLARE_BLOCKERS ? 15 : 5;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot & 1 ){
			return card_call_to_mind(player, card, event);
		}
		if( instance->info_slot & 2 ){
			return card_frost_breath(player, card, event);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_split_card(player, card, event, CARD_ID_SAID, can_play_said, priority_said, CARD_ID_DONE, can_target(&td), priority_done);
}

int card_sanctifier_en_vec(int player, int card, event_t event){
/* CARD_ID_SANCTIFIER_EN_VEC	23135 == 0x2012dc4
Sanctifier en-Vec	|W|W
Creature - Human Cleric 2/2
Protection from |Sblack and from |Sred
When ~ enters the battlefield, exile all cards that are |Sblack or |Sred from all graveyards.
If a |Sblack or |Sred permanent, spell, or card not on the battlefield would be put into a graveyard, exile it instead. */

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_ANY);
	this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK | COLOR_TEST_RED);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int p;
		for(p=0; p<2; p++){
			int count = count_graveyard(p)-1;
			while( count > -1 ){
					if( new_make_test(p, get_grave(p)[count], -1, &this_test) )
						rfg_card_from_grave(p, count);
					count--;
			}
		}
	}

	if (if_a_card_would_be_put_into_graveyard_from_library_do_something_instead(player, card, event, ANYBODY, RESOLVE_TRIGGER_MANDATORY, &this_test))
	{
		rfg_top_card_of_deck(trigger_cause_controller);
		replace_milled = 1;
	}

	if (if_a_card_would_be_put_into_graveyard_from_anywhere_but_library_do_something_instead(player, card, event, ANYBODY, RESOLVE_TRIGGER_MANDATORY, &this_test))
	{
		add_card_to_rfg(trigger_cause_controller, trigger_cause);
		play_sound_effect(WAV_DESTROY);
		replace_milled = 1;
	}
	return 0;
}

int card_sanctuary_raptor(int player, int card, event_t event){
/* CARD_ID_SANCTUARY_RAPTOR	23136 == 0x2012dc9
Sanctuary Raptor	|3
Artifact Creature - Bird 2/1
Flying
Whenever ~ attacks, if you control three or more tokens, ~ gets +2/+0 and gains first strike until end of turn. */
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.type_flag = F1_IS_TOKEN;
		if( check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test) >= 3 )
			pump_ability_until_eot(player, card, player, card, 2, 0, KEYWORD_FIRST_STRIKE, 0);
	}
	return 0;
}

int card_sanctum_weaver(int player, int card, event_t event){
/* CARD_ID_SANCTUM_WEAVER	23137 == 0x2012dce
Sanctum Weaver	|1|G
Enchantment Creature - Dryad 0/2
|T: Add X mana of any one color, where X is the number of enchantments you control. */

	if( event == EVENT_CAN_CAST || event == EVENT_SHOULD_AI_PLAY)
		return global_enchantment(player, card, event);

	return mana_producing_creature_all_one_color(player, card, event, 24, COLOR_TEST_ANY_COLORED, count_permanents_by_type(player, TYPE_ENCHANTMENT));
}

int card_scion_of_draco(int player, int card, event_t event){
/* CARD_ID_SCION_OF_DRACO	23138 == 0x2012dd3
Scion of Draco	|12
Artifact Creature - Dragon 4/4
Domain - This spell costs |2 less to cast for each basic land type among lands you control.
Flying
Each creature you control has vigilance if it's |Swhite, hexproof if it's |Sblue, lifelink if it's |Sblack, first strike if it's |Sred, and trample if it's |Sgreen. */

	if(event == EVENT_MODIFY_COST ){
		COST_COLORLESS -= 2*count_domain(player, card);
	}

	if( event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && ! is_humiliated(player, card, AL_STATIC) ){
		int clr = get_color(affected_card_controller, affected_card);
		if( clr & get_sleighted_color_test(player, card, COLOR_TEST_WHITE) )
			vigilance(affected_card_controller, affected_card, event);
		if( clr & get_sleighted_color_test(player, card, COLOR_TEST_BLUE) )
			hexproof(affected_card_controller, affected_card, event);
		if( clr & get_sleighted_color_test(player, card, COLOR_TEST_BLACK) )
			lifelink(affected_card_controller, affected_card, event);
		if( clr & get_sleighted_color_test(player, card, COLOR_TEST_RED) )
			event_result |= KEYWORD_FIRST_STRIKE;
		if( clr & get_sleighted_color_test(player, card, COLOR_TEST_GREEN) )
			event_result |= KEYWORD_TRAMPLE;
	}

	return 0;
}

int card_scour_the_desert(int player, int card, event_t event){
/* CARD_ID_SCOUR_THE_DESERT	23139 == 0x2012dd8
Scour the Desert	|3|W|W
Sorcery
Exile target creature card from your graveyard. Create X 1/1 |Swhite Bird creature tokens with flying, where X is the exiled card's toughness. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
	this_test.ai_selection_mode = AI_MAX_CMC;

	if( event == EVENT_RESOLVE_SPELL  ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_BIRD, &token);
			token.pow = token.tou = 1;
			token.color_forced = COLOR_TEST_WHITE;
			token.qty = get_base_toughness_iid(player, get_grave(player)[selected]);
			rfg_card_from_grave(player, selected);
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
}

int card_scurry_oak(int player, int card, event_t event){
/* CARD_ID_SCURRY_OAK	23140 == 0x2012ddd
Scurry Oak	|2|G
Creature - Treefolk 1/2
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature, put a +1/+1 counter on this creature.)
Whenever one or more +1/+1 counters are put on ~, you may create a 1/1 |Sgreen Squirrel creature token. */

	evolve(player, card, event);

	if( one_or_more_p1_p1_counters_are_putted_on_me(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SQUIRREL, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_GREEN;
		generate_token(&token);
	}

	return 0;
}

int card_scuttletide(int player, int card, event_t event){
/* CARD_ID_SCUTTLETIDE	23141 == 0x2012de2
Scuttletide	|1|U
Enchantment
|1, Discard a card: Create a 0/3 |Sblue Crab creature token.
Delirium - Crabs you control get +1/+1 as long as there are four or more card types among cards in your graveyard. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC)
		&& has_subtype(affected_card_controller, affected_card, SUBTYPE_CRAB) && delirium(player) )
	{
		event_result++;
	}

	if( ! IS_GAA_EVENT(event) )
		return global_enchantment(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CRAB, &token);
		token.pow = 0;
		token.tou = 3;
		token.color_forced = COLOR_TEST_BLUE;
		generate_token(&token);
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_X(1), 0, NULL, NULL);
}

int card_search_the_premises(int player, int card, event_t event){
	/* CARD_ID_SEARCH_THE_PREMISES	23142 == 0x2012de7
	Search the Premises	|3|W
	Enchantment
	Whenever a creature attacks you or a planeswalker you control, investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

	store_attackers(player, card, event, 0, 1-player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, 1);

	if ( event == EVENT_DAT_ABILITY )
	{
		/*int result = get_card_instance(player, card)->info_slot;
		int i;
		for(i=0; i<result; i++)*/
			investigate(player, card, player);
	}

	return global_enchantment(player, card, event);
}

int card_serras_emissary(int player, int card, event_t event){
/* CARD_ID_SERRAS_EMISSARY	23143 == 0x2012dec
Serra's Emissary	|4|W|W|W
Creature - Angel 7/7
Flying
As ~ enters the battlefield, choose a card type.
You and creatures you control have protection from the chosen card type. */

	if( event == EVENT_RESOLVE_SPELL ){
		int type_array[9] = {
							0,
							TYPE_CREATURE,
							TYPE_ARTIFACT,
							TYPE_ENCHANTMENT,
							TYPE_LAND,
							TARGET_TYPE_PLANESWALKER,
							TYPE_INSTANT,
							TYPE_SORCERY,
							SUBTYPE_TRIBAL
		};
		int priorities[9] = {0, 10, 10, 10, 5, 10, 10, 10, 1};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
							"Creature", 1, priorities[1],
							"Artifact", 1, priorities[2],
							"Enchantment", 1, priorities[3],
							"Land", 1, priorities[4],
							"Planeswalker", 1, priorities[5],
							"Instant", 1, priorities[6],
							"Sorcery", 1, priorities[7],
							"Tribal", 1, priorities[8]);
		set_inst_info(get_card_instance(player, card), CARD_ID_SERRAS_EMISSARY, type_array[choice], 0);
	}

	if( event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE)){
		DECL_INST();
		int typ = inst_info(inst, CARD_ID_SERRAS_EMISSARY).data;
		if( typ == TYPE_CREATURE )
			event_result |= KEYWORD_PROT_CREATURES;
		else if( typ == TYPE_ARTIFACT )
			event_result |= KEYWORD_PROT_ARTIFACTS;
		else if( typ == TYPE_LAND )
			event_result |= KEYWORD_PROT_LANDS;
		else if( typ == TYPE_INSTANT )
			event_result |= KEYWORD_PROT_INSTANTS;
		else if( typ == TYPE_SORCERY )
			event_result |= KEYWORD_PROT_SORCERIES;
		else
			get_card_instance(affected_card_controller, affected_card)->ext->sp_keywords2 |= SP_KEYWORD2_GRANTED_PROT_MISC;
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) )
		player_bits[player] |= PB_PROTECTION;

	if( event == EVENT_PROT_MISC ){
		card_instance_t* inst;
		if( (inst = in_play(player, card)) && ! is_humiliated(player, card, AL_STATIC) && affected_card_controller == player){
			int typ = inst_info(inst, CARD_ID_SERRAS_EMISSARY).data;
			if( affected_card > -1 && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
				if( BYTE3(event_result) == IPF_QUERY )
					event_result |= 1;
				if( typ != SUBTYPE_TRIBAL && is_what(attacking_card_controller, attacking_card, typ) )
					event_result |= 1;
				if( typ == SUBTYPE_TRIBAL && is_tribal(attacking_card_controller, attacking_card) )
					event_result |= 1;
			}
			else if( affected_card == -1 ){
				if( BYTE3(event_result) == IPF_QUERY )
					event_result |= 1;
				if( typ != SUBTYPE_TRIBAL && is_what(attacking_card_controller, attacking_card, typ) )
					event_result |= 1;
				if( typ == SUBTYPE_TRIBAL && is_tribal(attacking_card_controller, attacking_card) )
					event_result |= 1;
			}
		}
	}

	return 0;
}

int card_shattered_ego(int player, int card, event_t event){
/* CARD_ID_SHATTERED_EGO	23144 == 0x2012df1
Shattered Ego	|U
Enchantment - Aura
Enchant creature
Enchanted creature gets -3/-0.
|3|U|U: Put enchanted creature into its owner's library third from the top. */

	attached_gets_pt(player, card, event, -3, 0);

	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE )
		return generic_activated_ability(player, card, event, 0, MANACOST_XU(3, 2), 0, NULL, NULL);
	if( event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		int p = inst->damage_target_player, c = inst->damage_target_card;
		put_permanent_under_the_first_x_card_of_its_owners_library(p, c, 3);
	}

	int rv = aura(player, card, event, NULL, NULL);
	disabling_aura_ai(player, card, event);

	return rv;
}

/* CARD_ID_SILVERBLUFF_BRIDGE	23145 == 0x2012bb7
Silverbluff Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |U or |R. */

int card_sinister_starfish(int player, int card, event_t event){
/* CARD_ID_SINISTER_STARFISH	23146 == 0x2012df6
Sinister Starfish	|1|B
Creature - Starfish 0/3
|T: Surveil 1. (Look at the top card of your library. You may put that card into your graveyard.) */

	if (event == EVENT_RESOLVE_ACTIVATION)
		surveil(player, 1);

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_skophos_reaver(int player, int card, event_t event){
/* CARD_ID_SKOPHOS_REAVER	23147 == 0x2012dfb
Skophos Reaver	|2|R
Creature - Minotaur Warrior 2/3
As long as it's your turn, ~ gets +2/+0.
Madness |1|R (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */

	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_XR(1, 1));
	}

	if( event == EVENT_POWER && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && current_turn == player )
		event_result += 2;

	return 0;
}

int card_skyblades_boon(int player, int card, event_t event){
/* CARD_ID_SKYBLADES_BOON	23148 == 0x2012e00
Skyblade's Boon	|1|W
Enchantment - Aura
Enchant creature
Enchanted creature gets +1/+1 and has flying.
|2|W: Return ~ to its owner's hand. Activate only if ~ is on the battlefield or in your graveyard. */
	if(event == EVENT_GRAVEYARD_ABILITY){
		if( has_mana_multi( player, MANACOST_XW(2, 1) ) ){
			return GA_RETURN_TO_HAND;
		}
	}
	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi( player, MANACOST_XW(2, 1) );
		if( spell_fizzled != 1){
			return GAPAID_REMOVE;
		}
	}

	if( IS_GAA_EVENT(event) ){

		if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE )
			return generic_activated_ability(player, card, event, 0, MANACOST_XW(2, 1), 0, NULL, NULL);

		if( event == EVENT_RESOLVE_ACTIVATION ){
			DECL_INST();
			bounce_permanent(inst->parent_controller, inst->parent_card);
		}
	}

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, KEYWORD_FLYING, SP_KEYWORD_0);

	return aura(player, card, event, NULL, NULL);
}

int card_slag_strider(int player, int card, event_t event){
/* CARD_ID_SLAG_STRIDER	23149 == 0x2012e05
Slag Strider	|5|R|R
Creature - Elemental 3/3
Affinity for artifacts (This spell costs |1 less to cast for each artifact you control.)
|1, Sacrifice an artifact: ~ deals 1 damage to any target. */

	affinity(player, card, event, TYPE_ARTIFACT, -1);

  if (!IS_GAA_EVENT(event))
	return 0;

  target_definition_t td_creature_or_player;
  default_target_definition(player, card, &td_creature_or_player, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
  td_creature_or_player.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

  if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td_creature_or_player))
	damage_target0(player, card, 1);

  return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_X(1), 0, &td_creature_or_player, "TARGET_ANY", TYPE_ARTIFACT, NULL, SARV_0);
}

/* CARD_ID_SLAGWOODS_BRIDGE	23150 == 0x2012bb7
Slagwoods Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |R or |G. */

int card_smell_fear(int player, int card, event_t event){
/* CARD_ID_SMELL_FEAR	23151 == 0x2012e0a
Smell Fear	|1|G
Sorcery
Proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.)
Target creature you control fights up to one target creature you don't control. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = 1-player;
	td1.preferred_controller = 1-player;
	td1.allow_cancel = 2; // "Done" button

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) ){
		return can_target(&td1);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( new_pick_target(&td, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td1, "Select target creature opponent controls.", 1, 0 | GS_LITERAL_PROMPT);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			proliferate(player, card);
			if( validate_target(player, card, &td1, 1) )
				fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_so_shiny(int player, int card, event_t event){
/* CARD_ID_SO_SHINY	23152 == 0x2012e0f
So Shiny	|2|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, if you control a token, tap enchanted creature, then scry 2.
Enchanted creature doesn't untap during its controller's untap step. */

	if( event == EVENT_UNTAP && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		card_instance_t* instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( p > -1 && c >-1 )
			does_not_untap(p, c, event);
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.type_flag = F1_IS_TOKEN;
		if( check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test) ){
			card_instance_t* instance = get_card_instance(player, card);
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			if( p > -1 && c >-1 )
				tap_card(p, c);
			scry(player, 2);
		}
	}

	return disabling_aura(player, card, event);
}

static int is_artifact_land(int iid, intptr_t unused, int unused2, int unused3){

	if( is_what(-1, iid, TYPE_ARTIFACT) && is_what(-1, iid, TYPE_LAND) )
		return 1;

	return 0;
}
int card_sojourners_companion(int player, int card, event_t event){
/* CARD_ID_SOJOURNERS_COMPANION	23153 == 0x2012e14
Sojourner's Companion	|7
Artifact Creature - Salamander 4/4
Affinity for artifacts
Artifact landcycling |2 (|2, Discard this card: Search your library for an artifact land card, reveal it, put it into your hand, then shuffle.) */

	affinity(player, card, event, TYPE_ARTIFACT, -1);

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND )
		return cycling(player, card, event, MANACOST_X(2));

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select an artifact land card.");
		test.special_selection_function = &is_artifact_land;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
	}

	return 0;
}

int card_sol_talisman(int player, int card, event_t event){
/* CARD_ID_SOL_TALISMAN	23154 == 0x2012e19
Sol Talisman	""
Artifact
Suspend 3-|1 (Rather than cast this card from your hand, pay |1 and exile it with three time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
|T: Add |C|C. */

	if( IS_GAA_EVENT(event) || event == EVENT_COUNT_MANA )
		return card_sol_ring(player, card, event);

	return suspend_only(player, card, event, 3, MANACOST_X(1));
}

int card_solitude(int player, int card, event_t event){
/* CARD_ID_SOLITUDE	23155 == 0x2012e1e
Solitude	|3|W|W
Creature - Elemental Incarnation 3/2
Flash
Lifelink
When ~ enters the battlefield, exile up to one other target creature. That creature's controller gains life equal to its power.
Evoke-Exile a |Swhite card from your hand. */

	if( event == EVENT_CAN_CAST )
		return flash(player, card, event);

	lifelink(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 2; // "done" button

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			int amount = get_power(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			gain_life(instance->targets[0].player, amount);
		}
		instance->number_of_targets = 0;
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke_with_cards_in_hand(player, card, event, COLOR_TEST_WHITE);
}

int card_soul_of_migration(int player, int card, event_t event){
/* CARD_ID_SOUL_OF_MIGRATION	23156 == 0x2012e23
Soul of Migration	|5|W|W
Creature - Elemental 2/4
Flying
When ~ enters the battlefield, create two 1/1 |Swhite Bird creature tokens with flying.
Evoke |3|W (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters the battlefield.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_BIRD, 2);
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke(player, card, event, MANACOST_XW(3, 1));
}

int card_specimen_collector(int player, int card, event_t event){
/* CARD_ID_SPECIMEN_COLLECTOR	23157 == 0x2012e28
Specimen Collector	|4|U
Creature - Vedalken Wizard 2/1
When ~ enters the battlefield, create a 1/1 |Sgreen Squirrel creature token and a 0/3 |Sblue Crab creature token.
When ~ dies, create a token that's a copy of target token you control. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_SQUIRREL);
		generate_token_by_id(player, card, CARD_ID_CRAB);
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_TOKEN);
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		target_t tgt;
		if( can_target(&td) && select_target(player, card-1000, &td, "Select target token you control.", &tgt))
			copy_token(player, card, tgt.player, tgt.card);
	}
	return 0;
}

/* CARD_ID_SPREADING_INSURRECTION	23158
Spreading Insurrection	|4|R
Sorcery
Gain control of target creature you don't control until end of turn. Untap that creature. It gains haste until end of turn.
Storm (When you cast this spell, copy it for each spell cast before it this turn. You may choose new targets for the copies.) */

int card_squirrel_sanctuary(int player, int card, event_t event){
/* CARD_ID_SQUIRREL_SANCTUARY	23159 == 0x2012e2d
Squirrel Sanctuary	|G
Enchantment
When ~ enters the battlefield, create a 1/1 |Sgreen Squirrel creature token.
Whenever a nontoken creature you control dies, you may pay |1. If you do, return ~ to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_SQUIRREL);
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && affected_card_controller == player && ! is_token(affected_card_controller, affected_card) ){
		count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( result ){
		int amount = BYTE0(result);
		while( amount && has_mana(player, COLOR_ANY, 1) ){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
									"Return Squirrel Sanctuary to its owner's hand", 1, 10,
									"Decline", 1, 5);
				if( choice == 1 ){
					if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_ANY, 1) ){
						bounce_permanent(player, card);
						break;
					}
				}
				else{
					break;
				}
				amount--;
		}
	}

	return global_enchantment(player, card, event);
}

int card_squirrel_sovereign(int player, int card, event_t event){
/* CARD_ID_SQUIRREL_SOVEREIGN	23160 == 0x2012e32
Squirrel Sovereign	|1|G
Creature - Squirrel Noble 2/2
Other Squirrels you control get +1/+1. */

	boost_creature_type(player, card, event, SUBTYPE_SQUIRREL, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

int card_steel_dromedary(int player, int card, event_t event){
/* CARD_ID_STEEL_DROMEDARY	23161 == 0x2012e37
Steel Dromedary	|3
Artifact Creature - Camel 2/2
~ enters the battlefield tapped with two +1/+1 counters on it.
~ doesn't untap during your untap step if it has a +1/+1 counter on it.
At the beginning of combat on your turn, you may move a +1/+1 counter from ~ onto target creature. */

	comes_into_play_tapped(player, card, event);

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);

	if( ((event == EVENT_UNTAP && affect_me(player, card)) || event == EVENT_CHANGE_TYPE || event == EVENT_MUST_ATTACK) && count_1_1_counters(player, card ) ){
		does_not_untap(player, card, event);
		if (beginning_of_combat(player, card, event, player))
		{
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;
			if( can_target(&td) && new_pick_target(&td, "Select target creature which will get a +1/+1 counter.", 0, GS_LITERAL_PROMPT) ){
				card_instance_t *instance = get_card_instance(player, card);
				move_counters(player, card, instance->targets[0].player, instance->targets[0].card, player, card, COUNTER_P1_P1, 1);
				instance->number_of_targets = 0;
			}
		}
	}

	return 0;
}

int card_steelfin_whale(int player, int card, event_t event){
/* CARD_ID_STEELFIN_WHALE	23162 == 0x2012e3c
Steelfin Whale	|5|U
Creature - Whale 3/4
Affinity for artifacts (This spell costs |1 less to cast for each artifact you control.)
Whenever an artifact enters the battlefield under your control, untap ~. */
	affinity(player, card, event, TYPE_ARTIFACT, -1);

	etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ARTIFACT, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		untap_card(player, card);
	}
	return 0;
}

int card_step_through(int player, int card, event_t event){
/* CARD_ID_STEP_THROUGH	23163 == 0x2012e41
Step Through	|3|U|U
Sorcery
Return two target creatures to their owners' hands.
Wizardcycling |2 (|2, Discard this card: Search your library for a Wizard card, reveal it, put it into your hand, then shuffle.) */
	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND )
		return cycling(player, card, event, MANACOST_X(2));

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a Wizard card.");
		test.subtype = SUBTYPE_WIZARD;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
	}

	return card_undo(player, card, event);
}

int card_storm_gods_oracle(int player, int card, event_t event){
/* CARD_ID_STORM_GODS_ORACLE	23164 == 0x2012e46
Storm God's Oracle	|1|U|R
Enchantment Creature - Human Shaman 1/3
|1: ~ gets +1/-1 until end of turn.
When ~ dies, it deals 3 damage to any target. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "TARGET_ANY", 0, 0) )
			damage_target0(player, card, 3);
	}

	if( ! IS_GAA_EVENT(event) )
		return global_enchantment(player, card, event);

	return generic_shade(player, card, event, 0, MANACOST_X(1), 1, -1, 0, 0);
}

int card_strike_it_rich(int player, int card, event_t event){
/* CARD_ID_STRIKE_IT_RICH	23165 == 0x2012e4b
Strike It Rich	|R
Sorcery
Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Flashback |2|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

	if( ! IS_GS_EVENT(player, card, event) )
		return do_flashback(player, card, event, MANACOST_XR(2, 1));

	if( event == EVENT_RESOLVE_SPELL ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return basic_spell(player, card, event);

}

int card_subtlety(int player, int card, event_t event){
/* CARD_ID_SUBTLETY	23166 == 0x2012e50
Subtlety	|2|U|U
Creature - Elemental Incarnation 3/3
Flash
Flying
When ~ enters the battlefield, choose up to one target creature spell or planeswalker spell. Its owner puts it on the top or bottom of their library.
Evoke-Exile a |Sblue card from your hand. */


	if( event == EVENT_CAN_CAST ){
		target_definition_t td;
		counterspell_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		if( counterspell(player, card, event, &td, 1) ){
			get_card_instance( player, card )->info_slot = 1;
			return 99;
		}
		else{
			get_card_instance( player, card )->info_slot = 0;
			return flash(player, card, event);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( current_turn == player )
			ai_modifier -= 10;
		card_instance_t *instance = get_card_instance( player, card );
		if( instance->info_slot == 1 ){
			instance->targets[0].player = card_on_stack_controller;
			instance->targets[0].card = card_on_stack;
			instance->number_of_targets = 1;
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && get_card_instance(player, card)->info_slot == 1 ){
		target_definition_t td;
		counterspell_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

		card_instance_t *instance = get_card_instance(player, card);
		if( counterspell_validate(player, card, &td, 0) ){
			int p = instance->targets[0].player, c = instance->targets[0].card;
			if( pre_counterspell(player, card, p, c) ){
				int choice = do_dialog(p, p, c, -1, -1, " Put on top of deck\n Put on bottom of deck", 0);
				action_on_card(player, card, p, c, choice == 0 ? ACT_PUT_ON_TOP : ACT_PUT_ON_BOTTOM);
			}
		}
		instance->number_of_targets = 0;
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}
	return evoke_with_cards_in_hand(player, card, event, COLOR_TEST_BLUE);
}

int card_sudden_edict(int player, int card, event_t event){
/* CARD_ID_SUDDEN_EDICT	23167 == 0x2012e55
Sudden Edict	|1|B
Instant
Split second (As long as this spell is on the stack, players can't cast spells or activate abilities that aren't mana abilities.)
Target player sacrifices a creature. */
	if( event == EVENT_CAN_CAST )
		return card_diabolic_edict(player, card, event);

	if( event == EVENT_CAST_SPELL ){
		add_state(player, card, STATE_CANNOT_TARGET);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ANY );
		td.zone = TARGET_ZONE_PLAYERS;
		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER", 0, 1) )
			card_diabolic_edict(player, card, EVENT_RESOLVE_SPELL);
	}

	return 0;
}

int card_suspend(int player, int card, event_t event){
/* CARD_ID_SUSPEND	23168 == 0x2012e5a
Suspend	|U
Instant
Exile target creature and put two time counters on it. If it doesn't have suspend, it gains suspend. (At the beginning of its owner's upkeep, they remove a time counter. When the last is removed, they play it without paying its mana cost. If it's a creature, it has haste.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			suspend_a_card(player, card, instance->targets[0].player, instance->targets[0].card, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_svyelun_of_sea_and_sky(int player, int card, event_t event){
/* CARD_ID_SVYELUN_OF_SEA_AND_SKY	23169 == 0x2012e5f
Svyelun of Sea and Sky	|1|U|U
Legendary Creature - Merfolk God 3/4
~ has indestructible as long as you control at least two other Merfolk.
Whenever ~ attacks, draw a card.
Other Merfolk you control have ward |1. (Whenever another Merfolk you control becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.) */

	check_legend_rule(player, card, event);


	if( event == EVENT_ABILITIES && affect_me(player, card) && count_subtype(player, TYPE_PERMANENT, SUBTYPE_MERFOLK) >= (has_subtype(player, card, SUBTYPE_MERFOLK) ? 3 : 2) && !is_humiliated(player, card, AL_STATIC) )
		indestructible(player, card, event);

	ward_granted(player, card, event, player, -1, TYPE_PERMANENT, SUBTYPE_MERFOLK, WARD_GRANTED_EXLUDE_SOURCE, MANACOST_X(1), 0);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
		draw_cards(player, 1);

	return 0;
}

int card_sweep_the_skies(int player, int card, event_t event){
/* CARD_ID_SWEEP_THE_SKIES	23170 == 0x2012e64
Sweep the Skies	|X|U|U
Sorcery
Converge - Create a 1/1 colorless Thopter artifact creature token with flying for each color of mana spent to cast this spell. */
	store_num_colors_paid_in_eot_toughness0(player, card, event);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t* instance = get_card_instance(player, card);
		generate_tokens_by_id(player, card, CARD_ID_THOPTER, instance->eot_toughness0);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

static const char* target_you_own(int who_chooses, int player, int card, int targeting_player, int targeting_card){
  return get_owner(player, card) == targeting_player ? NULL : "owner";
}
int card_sword_of_hearth_and_home(int player, int card, event_t event){
/* CARD_ID_SWORD_OF_HEARTH_AND_HOME	23171 == 0x2012e69
Sword of Hearth and Home	|3
Artifact - Equipment
Equipped creature gets +2/+2 and has protection from |Sgreen and from |Swhite.
Whenever equipped creature deals combat damage to a player, exile up to one target creature you own, then search your library for a basic land card. Put both cards onto the battlefield under your control, then shuffle.
Equip |2 */
	int packets;
	if ((packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER)))
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(target_you_own);
		td.allow_cancel = 2; // "done" button

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
		this_test.subtype = SUBTYPE_BASIC;

		card_instance_t* instance = get_card_instance(player, card);

		for (; packets > 0; --packets)
		{
			instance->number_of_targets = 0;
			int iid = -1;
			if (can_target(&td) && new_pick_target(&td, "Select up to one target creature you own.", 0, GS_LITERAL_PROMPT) ){
				iid = get_original_internal_card_id(instance->targets[0].player, instance->targets[0].card);
				action_on_target(player, card, 0, ACT_KILL_EXILE);
			}
			int card_added = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
			int card_added2 = -1;
			if( iid > -1 ){
				card_added2 = add_card_to_hand(player, iid);
				remove_card_from_rfg(player, iid);
				set_special_flags(player, card_added2, SF_PLAYED_FROM_EXILE);
			}
			if( card_added2 > -1 ) // Fist, put into play the creature, so all Landfall triggers will work as intended
				put_into_play(player, card_added2);
			if( card_added > -1 )
				put_into_play(player, card_added); // Then, the land.
		}

	}

	return vanilla_equipment(player, card, event, 2, 2, 2, (get_sleighted_protection(player, card, KEYWORD_PROT_WHITE) |
							get_sleighted_protection(player, card, KEYWORD_PROT_GREEN)), 0);
}

int card_sylvan_anthem(int player, int card, event_t event){
/* CARD_ID_SYLVAN_ANTHEM	23172 == 0x2012e6e
Sylvan Anthem	|G|G
Enchantment
|SGreen creatures you control get +1/+1.
Whenever a |Sgreen creature enters the battlefield under your control, scry 1. */
	boost_creature_by_color(player, card, event, COLOR_TEST_GREEN, 1, 1, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		scry(player, 1);
	}

	return global_enchantment(player, card, event);
}

int card_sythis_harvests_hand(int player, int card, event_t event){
/* CARD_ID_SYTHIS_HARVESTS_HAND	23173 == 0x2012e73
Sythis, Harvest's Hand	|G|W
Legendary Enchantment Creature - Nymph 1/2
Whenever you cast an enchantment spell, you gain 1 life and draw a card. */

	check_legend_rule(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ENCHANTMENT, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		draw_cards(player, 1);
		gain_life(player, 1);
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_TANGLEPOOL_BRIDGE	23174 == 0x2012bb7
Tanglepool Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |G or |U. */

int card_tavern_scoundrel(int player, int card, event_t event){
/* CARD_ID_TAVERN_SCOUNDREL	23175 == 0x2012e78
Tavern Scoundrel	|1|R
Creature - Human Rogue 1/3
Whenever you win a coin flip, create two Treasure tokens. (They're artifacts with "|T, Sacrifice this artifact: Add one mana of any color.")
|1, |T, Sacrifice another permanent: Flip a coin. */

	if( event == EVENT_COIN_FLIP_WON_OR_LOST && affected_card == 1 ){
		generate_tokens_by_id(player, card, CARD_ID_TREASURE, 2);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select another permanent to sacrifice.");
	test.not_me = 1;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		flip_a_coin(instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL, TYPE_NONE, &test, SARV_0);
}

int card_terminal_agony(int player, int card, event_t event){
/* CARD_ID_TERMINAL_AGONY	23176 == 0x2012e7d
Terminal Agony	|2|B|R
Sorcery
Destroy target creature.
Madness |B|R (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */
	if( event == EVENT_CAN_PAY_MADNESS_COST || event == EVENT_PAY_MADNESS_COST ){
		return madness(player, card, event, MANACOST_BR(1, 1));
	}
	return card_murder2(player, card, event);
}

int card_terramorph2(int player, int card, event_t event){
/* CARD_ID_TERRAMORPH	23177 == 0x2012f36
Terramorph	|3|G
Sorcery
Search your library for a basic land card, put it onto the battlefield, then shuffle.
Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.) */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (48 -(count_subtype(player, TYPE_LAND, -1)*8));
	}

	if( event == EVENT_RESOLVE_SPELL ){
		tutor_basic_land(player, 1, 0);
		rebound(player, card);
	}

	return basic_spell(player, card, event);
}

int card_territorial_kavu(int player, int card, event_t event){
/* CARD_ID_TERRITORIAL_KAVU	23178 == 0x2012e82
Territorial Kavu	|R|G
Creature - Kavu 100/100
Domain - ~'s power and toughness are each equal to the number of basic land types among lands you control.
Whenever ~ attacks, choose one -
* Discard a card. If you do, draw a card.
* Exile up to one target card from a graveyard. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) )
		set_base_pt(count_domain(player, card));

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int abils[3] = {	0,
							hand_count[player] > 0 ? 1 : 0, 
							(count_graveyard(player) && ! graveyard_has_shroud(player)) || (count_graveyard(1-player) && ! graveyard_has_shroud(1-player)) ? 1 : 0};
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1, DLG_NO_CANCEL,
							"Discard & draw", abils[1], 10,
							"Exile a card in a graveyard", abils[2], (count_graveyard(1-player) >= 20 ? 15 : 5));
		if( choice == 1 ){
			if( hand_count[player] > 0 ){
				discard(player, 0, player);
				draw_cards(player, 1);
			}
		}
		if( choice == 2 ){
			int tgy = 0;
			tgy |= (count_graveyard(0) && ! graveyard_has_shroud(0)) ? 1<<0 : 0;
			tgy |= (count_graveyard(1) && ! graveyard_has_shroud(1)) ? 1<<1 : 0;
			if( tgy == 3 ){
				target_definition_t td1;
				default_target_definition(player, card, &td1, TYPE_CREATURE);
				td1.zone = TARGET_ZONE_PLAYERS;

				card_instance_t *instance= get_card_instance(player, card);

				if( new_pick_target(&td1, "Select the owner of the graveyard you want to look.", 0, GS_LITERAL_PROMPT) ){
					tgy = instance->targets[0].player;
					instance->number_of_targets = 0;
				}
				else
					return 0;
			}
			else
				tgy = tgy & 2 ? 1 : 0;

			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
			int selected = new_select_a_card(player, tgy, TUTOR_FROM_GRAVE, 0, AI_MAX_VALUE, -1, &test);
			if( selected != -1 )
				rfg_card_from_grave(tgy, selected);
		}
	}

	return 0;
}

int card_the_underworld_cookbook(int player, int card, event_t event){
/* CARD_ID_THE_UNDERWORLD_COOKBOOK	23179 == 0x2012e87
The Underworld Cookbook	|1
Artifact
|T, Discard a card: Create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
|4, |T, Sacrifice ~: Return target creature card from your graveyard to your hand. */
	if( ! IS_GAA_EVENT(event) )
		return 0;

	card_instance_t *instance = get_card_instance(player, card);
	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);

	if( event == EVENT_CAN_ACTIVATE ){
		return 	generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL) |
				generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(4), 0, NULL, NULL, TYPE_CREATURE, &test, GS_GRAVE_RECYCLER);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = instance->mode = 0;
		int abils[3] = {	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL),
							generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(4), 0, NULL, NULL, TYPE_CREATURE, &test, GS_GRAVE_RECYCLER)};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
				"Create a Food token", abils[1], 2,
				"Creature from grave to hand", abils[2], 1);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 )
				ai_modifier += (life[player] < 6 ? 24 : 10);
		}
		if( choice == 2 ){
			generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(4), 0, NULL, NULL, TYPE_CREATURE, &test, GS_GRAVE_RECYCLER);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION  ){
		int choice = instance->mode;
		if( choice == 1 ){
			generate_token_by_id(player, card, CARD_ID_FOOD);
		}
		if( choice == 2 ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				int iid = get_grave(player)[selected];
				add_card_to_hand(player, iid);
				remove_card_from_grave(player, selected);
			}
		}
	}

	return 0;
}

/* CARD_ID_THORNGLINT_BRIDGE	23180 == 0x2012bb7
Thornglint Bridge	""
Artifact Land
~ enters the battlefield tapped.
Indestructible
|T: Add |G or |W. */

int card_thought_monitor(int player, int card, event_t event){
/* CARD_ID_THOUGHT_MONITOR	23181 == 0x2012e8c
Thought Monitor	|6|U
Artifact Creature - Construct 2/2
Affinity for artifacts
Flying
When ~ enters the battlefield, draw two cards. */

	affinity(player, card, event, TYPE_ARTIFACT, -1);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 2);
	}

	return 0;
}

int card_thraben_watcher(int player, int card, event_t event){
/* CARD_ID_THRABEN_WATCHER	23182 == 0x2012e91
Thraben Watcher	|2|W|W
Creature - Angel 2/2
Flying, vigilance
Other nontoken creatures you control get +1/+1 and have vigilance. */

	vigilance(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES) && in_play(player, card) && affected_card_controller == player &&
				! is_humiliated(player, card, AL_STATIC) && !is_token(affected_card_controller, affected_card) ){
		if( event == EVENT_POWER )
			event_result++;
		if( event == EVENT_TOUGHNESS )
			event_result++;
		if( event == EVENT_ABILITIES )
			vigilance(affected_card_controller, affected_card, event);
	}

	return 0;
}

int card_thrasta_tempests_roar(int player, int card, event_t event){
/* CARD_ID_THRASTA_TEMPESTS_ROAR	23183 == 0x2012e96
Thrasta, Tempest's Roar	|10|G|G
Legendary Creature - Dinosaur 7/7
This spell costs |3 less to cast for each other spell cast this turn.
Trample, haste
Trample over planeswalkers (This creature can deal excess combat damage to the controller of the planeswalker it's attacking.)
~ has hexproof as long as it entered the battlefield this turn. */

	check_legend_rule(player, card, event);

	haste(player, card, event);

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= (3*get_storm_count());

	trample_over_planeswalkers(player, card, event);

	if( event == EVENT_RESOLVE_SPELL )
		set_inst_info(get_card_instance(player, card), CARD_ID_THRASTA_TEMPESTS_ROAR, 0, 66);

	if( event == EVENT_ABILITIES && affect_me(player, card) && inst_info(get_card_instance(player, card), CARD_ID_THRASTA_TEMPESTS_ROAR).data2 == 66 )
		hexproof(player, card, event);

	if( event == EVENT_CLEANUP )
		clear_info(get_card_instance(player, card), CARD_ID_THRASTA_TEMPESTS_ROAR);

	return 0;
}

static int tide_shaper_effect(int player, int card, event_t event){
	if (event == EVENT_CHANGE_TYPE){
		card_instance_t* instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if (affect_me(p, c)){
			event_result = land_into_new_basic_land_type(event_result, get_hacked_subtype(player, card, SUBTYPE_ISLAND));
		}
	}
	if (event == EVENT_STATIC_EFFECTS){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->targets[0].player >= 0 && !in_play(instance->targets[0].player, instance->targets[0].card)){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}
int card_tide_shaper(int player, int card, event_t event){
/* CARD_ID_TIDE_SHAPER	23184 == 0x2012e9b
Tide Shaper	|U
Creature - Merfolk Wizard 1/1
Kicker |1 (You may pay an additional |1 as you cast this spell.)
When ~ enters the battlefield, if it was kicked, target land becomes |Han Island for as long as ~ remains on the battlefield.
~ gets +1/+1 as long as an opponent controls |Han Island. */

	kicker(player, card, event, MANACOST_X(1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		if( IS_AI(player) ){
			td.required_subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);
			td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
		}
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "TARGET_LAND", 0, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			int legacy = create_targetted_legacy_effect(player, card, &tide_shaper_effect,
														instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[0].player = player;
			leg->targets[0].card = card;
			leg->number_of_targets = 1;
		}
	}

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && check_battlefield_for_subtype(1-player, TYPE_PERMANENT, SUBTYPE_ISLAND) )
			event_result++;
	}

	return 0;
}

int card_timeless_dragon(int player, int card, event_t event){
/* CARD_ID_TIMELESS_DRAGON	23185 == 0x2012ea0
Timeless Dragon	|3|W|W
Creature - Dragon 5/5
Flying
|H2Plainscycling |2 (|2, Discard this card: Search your library for |Ha Plains card, reveal it, put it into your hand, then shuffle.)
Eternalize |2|W|W (|2|W|W, Exile this card from your graveyard: Create a token that's a copy of it, except it's a 4/4 black Zombie Dragon with no mana cost. Eternalize only as a sorcery.) */

	if( IS_ACTIVATING_FROM_HAND(event) )
		return landcycling(player, card, event, 2, SUBTYPE_PLAINS, -1);

	return eternalize(player, card, event, CARD_ID_TIMELESS_DRAGON, MANACOST_XW(2, 2));
}

int card_timeless_witness(int player, int card, event_t event){
/* CARD_ID_TIMELESS_WITNESS	23186 == 0x2012ea5
Timeless Witness	|2|G|G
Creature - Human Shaman 2/1
When ~ enters the battlefield, return target card from your graveyard to your hand.
Eternalize |5|G|G (|5|G|G, Exile this card from your graveyard: Create a token that's a copy of it, except it's a 4/4 black Zombie Human Shaman with no mana cost. Eternalize only as a sorcery.) */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, 0, "Select target card.");
	  new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
	}

	return eternalize(player, card, event, CARD_ID_TIMELESS_WITNESS, MANACOST_XG(5, 2));
}

int card_tireless_provisioner(int player, int card, event_t event){
/* CARD_ID_TIRELESS_PROVISIONER	23187 == 0x2012eaa
Tireless Provisioner	|2|G
Creature - Elf Scout 3/2
Landfall - Whenever a land enters the battlefield under your control, create a Food token or a Treasure token. (Food is an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life." Treasure is an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

	landfall(player, card, event);

	if (event == EVENT_ETB_ABILITY)
	{
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
						"Food token", 1, life[player] < 6 ? 30 : 10,
						"Treasure token", 1, 20);
		generate_token_by_id(player, card, choice == 1 ? CARD_ID_FOOD : CARD_ID_TREASURE);
	}

	return 0;
}

int card_tizerus_charger(int player, int card, event_t event){

/* CARD_ID_TIZERUS_CHARGER	23188 == 0x2012eaf
Tizerus Charger	|2|B
Creature - Pegasus 3/2
Escape-|4|B, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
~ escapes with your choice of a +1/+1 counter or a flying counter on it. */

	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && affect_me(player, card) && check_special_flags3(player, card, SF3_ESCAPE) ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
						"+1/+1 counter", 1, 10,
						"Flying counter", 1, 20);
		if( choice == 1)
			enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 1);
		if( choice == 2)
			enters_the_battlefield_with_counters(player, card, event, COUNTER_FLYING, 1);
	}

	return escape(player, card, event, MANACOST_XB(4, 1), 5) ;
}

int card_tormods_cryptkeeper(int player, int card, event_t event){
/* CARD_ID_TORMODS_CRYPTKEEPER	23189 == 0x2012eb4
Tormod's Cryptkeeper	|3
Artifact Creature - Golem 3/2
Vigilance
|T, Sacrifice ~: Exile target player's graveyard. */
	vigilance(player, card, event);
	if( IS_GAA_EVENT(event) ){
		return card_tormods_crypt(player, card, event);
	}
	return 0;
}

int card_tourachs_canticle(int player, int card, event_t event){
/* CARD_ID_TOURACHS_CANTICLE	23190 == 0x2012eb9
Tourach's Canticle	|3|B
Sorcery
Target opponent reveals their hand. You choose a card from it. That player discards that card, then discards a card at random. */
	if( ! IS_GS_EVENT(player, card, event) ){

		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			ec_definition_t ec;
			default_ec_definition(instance->targets[0].player, player, &ec);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
			new_effect_coercion(&ec, &this_test);
			discard(1-player, DISC_RANDOM | DISC_CAUSED, player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

int card_tourach_dread_cantor(int player, int card, event_t event){
/* CARD_ID_TOURACH_DREAD_CANTOR	23191 == 0x2012ebe
Tourach, Dread Cantor	|1|B
Legendary Creature - Human Cleric 2/1
Kicker |B|B (You may pay an additional |B|B as you cast this spell.)
Protection from |Swhite
Whenever an opponent discards a card, put a +1/+1 counter on ~.
When ~ enters the battlefield, if it was kicked, target opponent discards two cards at random. */
	check_legend_rule(player, card, event);

	kicker(player, card, event, MANACOST_B(2));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		if( opponent_is_valid_target(player, card) ){
			new_multidiscard(1-player, 2, DISC_CAUSED | DISC_RANDOM, player);
		}
	}

	if (trigger_condition == TRIGGER_DISCARD && affect_me(player, card) && discard_trigger(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY, 0) )
		add_1_1_counter(player, card, player, card);

	return 0;
}

int card_tragic_fall(int player, int card, event_t event){
/* CARD_ID_TRAGIC_FALL	23192 == 0x2012ec3
Tragic Fall	|1|B
Instant
Target creature gets -3/-3 until end of turn.
Hellbent - That creature gets -13/-13 until end of turn instead if you have no cards in hand. */

	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, !hand_count[player] ? -13 : -3, !hand_count[player] ? -13 : -3, 0, 0);
}

int card_unbounded_potential(int player, int card, event_t event){
/* CARD_ID_UNBOUNDED_POTENTIAL	23193 == 0x2012ec8
Unbounded Potential	|1|W
Instant
Choose one -
* Put a +1/+1 counter on each of up to two target creatures.
* Proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.)
Entwine |3|W (Choose both if you pay the entwine cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->mode = 0;
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
								"Put a +1/+1 counter on each of up to two target creatures", 1, 20,
								"Proliferate", 1, 10,
								"Entwine", has_mana_multi(player, MANACOST_XW(3, 1)), 30);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == 3 ){
				charge_mana_multi(player, MANACOST_XW(3, 1));
			    if( spell_fizzled == 1 ){
				    return 0;
			    }
			}
		}
		if( instance->mode & 1 ){
			if( new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				new_pick_target(&td, "TARGET_CREATURE", 1, 0);
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( instance->mode & 1 ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				if( validate_target(player, card, &td, i) ){
					add_1_1_counter(player, card, instance->targets[i].player, instance->targets[i].card);
				}
			}
		}
		if( instance->mode & 2 ){
			proliferate(player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_underworld_hermit(int player, int card, event_t event){
/* CARD_ID_UNDERWORLD_HERMIT	23194 == 0x2012ecd
Underworld Hermit	|4|B|B
Creature - Human Peasant 3/3
When ~ enters the battlefield, create a number of 1/1 |Sgreen Squirrel creature tokens equal to your devotion to |Sblack. (Each |B in the mana costs of permanents you control counts toward your devotion to |Sblack.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_SQUIRREL, devotion(player, card, COLOR_BLACK, 0));
	}
	return 0;
}

int card_unholy_heat(int player, int card, event_t event){
/* CARD_ID_UNHOLY_HEAT	23195 == 0x2012ed2
Unholy Heat	|R
Instant
~ deals 2 damage to target creature or planeswalker.
Delirium - ~ deals 6 damage instead if there are four or more card types among cards in your graveyard. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	if (event == EVENT_RESOLVE_SPELL)
	{
		if (valid_target(&td))
			damage_target0(player, card, delirium(player) ? 6 : 2);

	  kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
}

int card_unmarked_grave(int player, int card, event_t event){
/* CARD_ID_UNMARKED_GRAVE	23196 == 0x2012ed7
Unmarked Grave	|1|B
Sorcery
Search your library for a nonlegendary card, put that card into your graveyard, then shuffle. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 96;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a nonlegendary card to put into your graveyard.");
		this_test.subtype = SUBTYPE_LEGEND;
		this_test.subtype_flag = DOESNT_MATCH;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_GOOD_TO_PUT_IN_GRAVE, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_urban_daggertooth(int player, int card, event_t event){
/* CARD_ID_URBAN_DAGGERTOOTH	23197 == 0x2012edc
Urban Daggertooth	|2|G|G
Creature - Dinosaur 4/3
Vigilance
Enrage - Whenever ~ is dealt damage, proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.) */

	vigilance(player, card, event);
	if( enrage(player, card, event) )
		proliferate(player, card);

	return 0;
}

int has_no_mana_cost(int player, int card);
static int has_mana_cost_0_or_1(int iid, intptr_t val, int player, int card){
	int csvid = cards_data[iid].id;
	if( has_no_mana_cost(-1, iid) )
		return 0;
	if( is_what(-1, iid, TYPE_LAND) )
		return 0;
	if( cards_ptr[csvid]->req.req_colorless > 1 )
		return 0;
	if( cards_ptr[csvid]->req.req_black )
		return 0;
	if( cards_ptr[csvid]->req.req_blue )
		return 0;
	if( cards_ptr[csvid]->req.req_green )
		return 0;
	if( cards_ptr[csvid]->req.req_red )
		return 0;
	if( cards_ptr[csvid]->req.req_white )
		return 0;

  return 1;
}
int card_urzas_saga(int player, int card, event_t event){
/* CARD_ID_URZAS_SAGA	23198 == 0x2012ee1
Urza's Saga	""
Enchantment Land - Urza's Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - ~ gains "|T: Add |C."
II - ~ gains "|2, |T: Create a 0/0 colorless Construct artifact creature token with 'This creature gets +1/+1 for each artifact you control.'"
III - Search your library for an artifact card with mana cost |0 or |1, put it onto the battlefield, then shuffle. */

	if( event == EVENT_CHAPTER1 ){
		DECL_INST();
		int abils = inst_info(inst, CARD_ID_URZAS_SAGA).data2;
		abils |= 1;
		set_inst_info(inst, CARD_ID_URZAS_SAGA, 0, abils);
	}

	if( event == EVENT_CHAPTER2 ){
		DECL_INST();
		int abils = inst_info(inst, CARD_ID_URZAS_SAGA).data2;
		abils |= 2;
		set_inst_info(inst, CARD_ID_URZAS_SAGA, 0, abils);
	}

	if( event == EVENT_CHAPTER3 ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT, "Select an artifact card with mana cost |0 or |1.");
		test.special_selection_function = &has_mana_cost_0_or_1;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &test);
	}

	card_instance_t* inst;
	if( (event == EVENT_COUNT_MANA || event == EVENT_CAN_ACTIVATE) && affect_me(player, card) && (inst = in_play(player, card)) && (inst_info(inst, CARD_ID_URZAS_SAGA).data2 & 1) )
		return mana_producer(player, card, event);

	if( event == EVENT_ACTIVATE ){
		inst = in_play(player, card);
		inst->mode = 0;
		int added_abilities = inst_info(inst, CARD_ID_URZAS_SAGA).data2;
		int abils[3] = {0};
		abils[1] = (added_abilities & 1) && mana_producer(player, card, EVENT_CAN_ACTIVATE);
		abils[2] = ! paying_mana() && (added_abilities & 2) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
						"Produce mana", abils[1], 5,
						"Create a token", abils[2], 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( inst->mode == 1 )
			return mana_producer(player, card, event);

		if( inst->mode == 2 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
			if( spell_fizzled == 1 )
				remove_state(player, card, STATE_TAPPED);
			else
				ai_modifier += (((current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS) || (current_turn == 1-player && current_phase < PHASE_DECLARE_BLOCKERS)) ? 48 : -48);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION && get_card_instance(player, card)->mode == 2 ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CONSTRUCT, &token);
		token.pow = token.tou = 0;
		token.special_infos = 66;
		generate_token(&token);
	}

	return saga(player, card, event, 3);
}

int card_vectis_gloves(int player, int card, event_t event){
/* CARD_ID_VECTIS_GLOVES	23199 == 0x2012ee6
Vectis Gloves	|2
Artifact - Equipment
Equipped creature gets +2/+0 and has artifact landwalk. (It can't be blocked as long as defending player controls an artifact land.)
Equip |2 */

	if( event == EVENT_BLOCK_LEGALITY && is_equipping(player, card) && ! is_humiliated(player, card, AL_STATIC) && ! (player_bits[player] & PB_NONSTANDARD_LANDWALK_DISABLED) ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( attacking_card_controller == p && attacking_card == c ){
			int result = 0;
			int c2;
			for(c2=0; c2<active_cards_count[1-player]; c2++){
				if( in_play(1-player, c2) && is_what(1-player, c2, TYPE_LAND) && is_what(1-player, c2, TYPE_ARTIFACT) ){
					result = 1;
					break;
				}
			}
			event_result |= result;
		}
	}

	return vanilla_equipment(player, card, event, 2, 2, 0, 0, 0);
}

int card_vedalken_infiltrator(int player, int card, event_t event){
/* CARD_ID_VEDALKEN_INFILTRATOR	23200 == 0x2012eeb
Vedalken Infiltrator	|1|U
Creature - Vedalken Rogue 1/3
~ can't be blocked.
Metalcraft - ~ gets +1/+0 as long as you control three or more artifacts. */

	unblockable(player, card, event);

	if( event == EVENT_POWER && affect_me(player, card) && metalcraft(player, card) )
		if( in_play(player, card) ){
			event_result++;
	}
	return 0;
}

int card_verdant_command(int player, int card, event_t event){
/* CARD_ID_VERDANT_COMMAND	23201 == 0x2012ef0
Verdant Command	|1|G
Instant
Choose two -
* Target player creates two tapped 1/1 |Sgreen Squirrel creature tokens.
* Counter target loyalty ability of a planeswalker.
* Exile target card from a graveyard.
* Target player gains 3 life. */

	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td_spell;
		counter_activated_target_definition(player, card, &td_spell, TARGET_TYPE_PLANESWALKER);

		int can_counter_ability = can_counter_activated_ability(player, card, event, &td_spell);

		target_definition_t td_player;
		default_target_definition(player, card, &td_player, 0);
		td_player.zone = TARGET_ZONE_PLAYERS;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");

		card_instance_t* instance = get_card_instance(player, card);

		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_SQUIRREL = 1,
			CHOICE_COUNTER_PW_ABIL = 2,
			CHOICE_EXILE_CARD = 3,
			CHOICE_3_LIFE = 4
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5];
		int priority[5];
		if( event == EVENT_RESOLVE_SPELL ){
			memset(abils, 1, sizeof(abils));
			memset(priority, 1, sizeof(priority));
		}
		else{
			abils[CHOICE_SQUIRREL] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td_player, NULL, 1, NULL) ;
			abils[CHOICE_COUNTER_PW_ABIL] = can_counter_ability ? 1 : 0;
			abils[CHOICE_EXILE_CARD] = generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test);
			abils[CHOICE_3_LIFE] = abils[CHOICE_SQUIRREL];

			if( IS_AI(player) ){
				priority[CHOICE_SQUIRREL] = count_subtype(1-player, TYPE_CREATURE, -1) * 5;
				priority[CHOICE_COUNTER_PW_ABIL] = abils[CHOICE_COUNTER_PW_ABIL] ? 1000000 : 1;	// If this is being cast in the interrupt window, the AI's got to pick this.
				priority[CHOICE_EXILE_CARD] = ! graveyard_has_shroud(1-player) ? count_graveyard(1-player) : 5;
				priority[CHOICE_3_LIFE] = life[player] < 6 ? 50 : 10;
			}
		}
		choices[0] = DIALOG(player, card, event,
							DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM,
							"2 tapped Squirrels",			abils[CHOICE_SQUIRREL], 	priority[CHOICE_SQUIRREL],
							"Counter PW loyalty ability",	abils[CHOICE_COUNTER_PW_ABIL], 	priority[CHOICE_COUNTER_PW_ABIL],
							"Exile card in grave",			abils[CHOICE_EXILE_CARD], 	priority[CHOICE_EXILE_CARD],
							"Gain 3 life",					abils[CHOICE_3_LIFE], 	priority[CHOICE_3_LIFE]);
		if (event == EVENT_CAN_CAST ){
			if( can_counter_ability )
				return 99;
			else
				return choices[0];
		}
		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice, tgt = 0;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_SQUIRREL:
						td_player.preferred_controller = player;
						if ( ! new_pick_target(&td_player, "Select target player to get squirrels.", tgt, 1|GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_COUNTER_PW_ABIL:
						cast_counter_activated_ability(player, card, tgt);
						++tgt;
						break;

					case CHOICE_EXILE_CARD:
					{
						if( select_target_from_either_grave(player, card, 0, AI_MIN_VALUE, AI_MAX_VALUE, &test, tgt, tgt+1) == -1 ){
							spell_fizzled = 1;
							return 0;
						}
						tgt+=2;
						break;
					}

					case CHOICE_3_LIFE:
						td_player.preferred_controller = player;
						if ( ! new_pick_target(&td_player, "Select target player to gain life.", tgt, 1|GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_INVALID_TARGET:
						spell_fizzled = 1;
						break;
				}
			}
		}

		if (event == EVENT_RESOLVE_SPELL){
			int choice, tgt, selected;
				for (choice = tgt = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							++tgt;
							break;

						case CHOICE_SQUIRREL:
							if( validate_target(player, card, &td_player, tgt) ){
								token_generation_t token;
								default_token_definition(player, card, CARD_ID_SQUIRREL, &token);
								token.t_player = instance->targets[tgt].player;
								token.pow = token.tou = 1;
								token.color_forced = COLOR_TEST_GREEN;
								token.qty = 2;
								token.action = TOKEN_ACTION_TAPPED;
								generate_token(&token);
							}
							++tgt;
							break;

						case CHOICE_COUNTER_PW_ABIL:
							resolve_counter_activated_ability(player, card, &td_spell, tgt);
							++tgt;
							break;

						case CHOICE_EXILE_CARD:
							selected = validate_target_from_grave_source(player, card, instance->targets[tgt].player, tgt+1);
							if( selected != -1 ){
								rfg_card_from_grave(instance->targets[tgt].player, selected);
							}
							tgt+=2;
							break;

						case CHOICE_3_LIFE:
							if( validate_target(player, card, &td_player, tgt) ){
								gain_life(instance->targets[tgt].player, 3);
							}
							break;
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_vermin_gorger(int player, int card, event_t event){
/* CARD_ID_VERMIN_GORGER	23202 == 0x2012ef5
Vermin Gorger	|1|B
Creature - Vampire 2/2
|T, Sacrifice another creature: Each opponent loses 2 life and you gain 2 life. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		lose_life(1-player, 2);
		gain_life(player, 2);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_NOT_ME_AS_TARGET | GAA_SACRIFICE_CREATURE, MANACOST0, 0, NULL, NULL);
}

int card_viashino_lashclaw(int player, int card, event_t event){
/* CARD_ID_VIASHINO_LASHCLAW	23203 == 0x2012efa
Viashino Lashclaw	|1|R
Creature - Viashino Warrior 2/2
|T, Discard a card: Creatures you control gain haste until end of turn. */
	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_creatures_until_eot_no_repeat(player, card, player, 0, KEYWORD_0, SP_KEYWORD_HASTE, NULL);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_vile_entomber(int player, int card, event_t event){
/* CARD_ID_VILE_ENTOMBER	23204 == 0x2012eff
Vile Entomber	|2|B|B
Creature - Zombie Warlock 2/2
Deathtouch
When ~ enters the battlefield, search your library for a card, put that card into your graveyard, then shuffle. */

	deathtouch(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put into your graveyard.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_GOOD_TO_PUT_IN_GRAVE, &this_test);
	}

	return 0;
}

/* CARD_ID_VOID_MIRROR	23205
Void Mirror	|2
Artifact
Whenever a player casts a spell, if no colored mana was spent to cast it, counter that spell. */

int card_wavesifter(int player, int card, event_t event){
/* CARD_ID_WAVESIFTER	23206 == 0x2012f04
Wavesifter	|3|G|U
Creature - Elemental 3/2
Flying
When ~ enters the battlefield, investigate twice. (To investigate, create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
Evoke |G|U (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters the battlefield.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		investigate(player, card, player);
		investigate(player, card, player);
		if( evoked(player, card) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	return evoke(player, card, event, MANACOST_GU(1, 1));
}

int card_world_weary(int player, int card, event_t event){
/* CARD_ID_WORLD_WEARY	23207 == 0x2012f09
World-Weary	|3|B|B
Enchantment - Aura
Enchant creature
Enchanted creature gets -4/-4.
Basic landcycling |1|B (|1|B, Discard this card: Search your library for a basic land card, reveal it, put it into your hand, then shuffle.) */
	if( IS_ACTIVATING_FROM_HAND(event) )
		return basic_landcycling(player, card, event, MANACOST_XR(1, 1));
	attached_gets_pt(player, card, event, -4, -4);
	int rv = aura(player, card, event, NULL, NULL);
	disabling_aura_ai(player, card, event);
	return rv;
}

int card_wrens_run_hydra(int player, int card, event_t event){
/* CARD_ID_WRENS_RUN_HYDRA	23208 == 0x2012f0e
Wren's Run Hydra	|X|G
Creature - Hydra 0/0
Reach
~ enters the battlefield with X +1/+1 counters on it.
Reinforce X-|X|G|G (|X|G|G, Discard this card: Put X +1/+1 counters on target creature.) */
	if( ! IS_ACTIVATING_FROM_HAND(event)  ){
		return card_ivy_elemental(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND  ){
		if( has_mana_multi(player, MANACOST_G(2)) ){
			return can_target(&td);
		}
	}

	if( event == EVENT_ACTIVATE_FROM_HAND ){
		charge_mana_multi(player, MANACOST_XG(-1, 2));
		if( spell_fizzled != 1 && pick_target(&td, "TARGET_CREATURE") ){
			discard_card(player, card);
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, x_value);
	}

	return 0;
}

int card_yavimaya_cradle_of_growth(int player, int card, event_t event){
/* CARD_ID_YAVIMAYA_CRADLE_OF_GROWTH	23209 == 0x2012f13
Yavimaya, Cradle of Growth	""
Legendary Land
Each land is |Ha Forest in addition to its other land types. */
	check_legend_rule(player, card, event);

	if (event == EVENT_RESOLVE_SPELL){
		play_land_sound_effect(player, card);
	}

	all_lands_are_basiclandtype(player, card, event, 2, COLOR_GREEN, SUBTYPE_FOREST);

	return plain_mana_producer(player, card, event);
}

int card_young_necromancer(int player, int card, event_t event){
/* CARD_ID_YOUNG_NECROMANCER	23210 == 0x2012f18
Young Necromancer	|4|B
Creature - Human Warlock 2/3
When ~ enters the battlefield, you may exile two cards from your graveyard. When you do, return target creature card from your graveyard to the battlefield. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event  == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( count_graveyard(player) < 3 || ! count_graveyard_by_type(player, TYPE_CREATURE) || graveyard_has_shroud(player) )
			ai_modifier -= 48;
	}

	if( event == EVENT_ETB_ABILITY ){
		if( count_graveyard(player) < 3 && (player == AI || IS_AI(player)) )
			return 0;
		if( ! count_graveyard_by_type(player, TYPE_CREATURE) && (player == AI || IS_AI(player)) )
			return 0;
		if( graveyard_has_shroud(player) && (player == AI || IS_AI(player)) )
			return 0;
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to exile");
		target_t exiled[2];
		select_multiple_cards_from_graveyard_to_array(player, player, -1, AI_MIN_VALUE, &this_test, 2, &exiled[0]);
		if( spell_fizzled != 1 ){
			rfg_card_from_grave(player, exiled[0].player);
			rfg_card_from_grave(player, exiled[1].player);
			if( count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player) ){
				new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &this_test);
			}
		}
	}

	return 0;
}

int yusri_effect(int player, int card, event_t event){

	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return card_omniscience(player, card, event);
}
int card_yusri_fortunes_flame(int player, int card, event_t event){
/* CARD_ID_YUSRI_FORTUNES_FLAME	23211 == 0x2012f1d
Yusri, Fortune's Flame	|1|U|R
Legendary Creature - Efreet 2/3
Flying
Whenever ~ attacks, choose a number between 1 and 5. Flip that many coins. For each flip you win, draw a card. For each flip you lose, ~ deals 2 damage to you. If you won five flips this way, you may cast spells from your hand this turn without paying their mana costs. */
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int number = 5;
		while( life[player]-(2*number) < 6 )
				number--;
		number = MAX(number, 1);
		int coins = 0;
		while( coins < 1 || coins > 5 )
				coins = choose_a_number(player, "How many coins you'll flip?", number);
		int result = 0;
		while( coins ){
				if( flip_a_coin(player, card) ){
					draw_cards(player, 1);
					result++;
				}
				else
					damage_player(player, 2, player, card);
				coins--;
		}
		if( result == 5 )
			create_legacy_activate(player, card, &yusri_effect);
	}

	return 0;
}

int card_zabaz_the_glimmerwasp(int player, int card, event_t event){
/* CARD_ID_ZABAZ_THE_GLIMMERWASP	23212 == 0x2012f22
Zabaz, the Glimmerwasp	|1
Legendary Artifact Creature - Insect 0/0
Modular 1
If a modular triggered ability would put one or more +1/+1 counters on a creature you control, that many plus one +1/+1 counters are put on it instead.
|R: Destroy target artifact you control.
|W: ~ gains flying until end of turn. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return modular(player, card, event, 1);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_R(1), 0, &td, NULL) )
			return 1;
		return generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = instance->mode = 0;
		int abils[3] = {	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_R(1), 0, &td, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_W(1), 0, NULL, NULL)};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
				"Destroy your artifact", abils[1], 10,
				"Zabaz gains flying", abils[2], current_phase < PHASE_AFTER_BLOCKING ? 20 : 5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_R(1), 0, &td, "Select target artifact you control.");
			if( spell_fizzled != 1 ){
				ai_modifier += check_special_flags(instance->targets[0].player, instance->targets[0].card, SF_MODULAR) ? 24 : -24;
			}
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION  ){
		int choice = instance->mode;
		if( choice == 1 && valid_target(&td) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		if( choice == 2 )
			pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, KEYWORD_FLYING, SP_KEYWORD_0);
	}

	return modular(player, card, event, 1);
}
