#include "manalink.h"

static int tidal_control_activation(int player, int card, event_t event){
 target_definition_t td;
 counterspell_target_definition(player, card, &td, 0);
 td.required_color = COLOR_TEST_RED | COLOR_TEST_GREEN;
 if( event == EVENT_CAN_ACTIVATE ){
  return can_use_activated_abilities(player, card) && (can_pay_life(player, 2) || has_mana(player, COLOR_COLORLESS, 2))
   && counterspell(player, card, EVENT_CAN_CAST, &td, 0);
 }
 if( event == EVENT_ACTIVATE ){
  int choice = DIALOG(player, card, event, DLG_NO_STORAGE,
   "Pay 2 life", can_pay_life(player, 2), 1, "Pay 2 mana", has_mana(player, COLOR_COLORLESS, 2), 1);
  if( !choice ){ spell_fizzled = 1; return 0; }
  if( choice == 1 ){ lose_life(player, 2); } else{ charge_mana(player, COLOR_COLORLESS, 2); }
  if( spell_fizzled != 1 ){ counterspell(player, card, EVENT_CAST_SPELL, &td, 0); }
 }
 if( event == EVENT_RESOLVE_ACTIVATION && counterspell_validate(player, card, &td, 0) ){
  card_instance_t *instance = get_card_instance(player, card);
  real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
 }
 return 0;
}

static int tidal_control_opponent(int player, int card, event_t event){
 card_instance_t *instance = get_card_instance(player, card);
 int p = instance->damage_source_player, c = instance->damage_source_card;
 if( !in_play(p, c) || get_card_instance(p, c)->timestamp != instance->targets[10].card || is_humiliated(p, c, AL_NM_NL_ACT) ){
  if( event == EVENT_STATIC_EFFECTS ){ kill_card(player, card, KILL_EXILE); }
  if( event != EVENT_RESOLVE_ACTIVATION ){ return 0; }
 }
 return tidal_control_activation(player, card, event);
}


static void al_lands(int player, int card, event_t event, int subtype, int untapped)
{
	if (event == EVENT_CAST_SPELL && affect_me(player, card) && IS_AI(player) && !(is_humiliated(player, card, AL_TRIG)) )
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "");
		if (untapped)
		{
			test.state = STATE_TAPPED;
			test.state_flag = DOESNT_MATCH;
			}
		test.subtype = subtype;
		test.not_me = 1;

		if( !check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test) ){
			ai_modifier -= 512;
		}
		else{
			mana_producer(player, card, event);
		}
	}

	if (event == EVENT_RESOLVE_SPELL)
	{
		play_land_sound_effect(player, card);
		if( !(is_humiliated(player, card, AL_TRIG)) ){

			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND,
										get_hacked_land_text(-1, -1,
														   untapped ? "Select an untapped %s to sacrifice."
														   : "Select %a to sacrifice.",
														   subtype));
			if (untapped)
			{
				test.state = STATE_TAPPED;
				test.state_flag = DOESNT_MATCH;
			}
			test.subtype = subtype;

			if (!new_sacrifice(player, card, player, SAC_NO_CANCEL, &test))
				kill_card(player, card, KILL_STATE_BASED_ACTION);
		}
	}

}

int card_multi_purpose_al_token(int player, int card, event_t event){
	// 66 --> Graveborn (Kjeldoran Dead)
	// 67 --> Survivor (Kjeldoran Home Guard)
	// 68 --> Hippo (Pheldagriff)
	// 69 --> Starfish (Spiny Starfish)

	if( get_special_infos(player, card) == 66 || get_special_infos(player, card) == 70){
		haste(player, card, event);
	}

	if( event == EVENT_SET_COLOR && affect_me(player, card) ){
		if( get_special_infos(player, card) == 66 || get_special_infos(player, card) == 70 ){
			event_result = COLOR_TEST_RED;
			event_result |= COLOR_TEST_BLACK;
		}
		else if( get_special_infos(player, card) == 67 ){
			event_result = COLOR_TEST_WHITE;
		}
		else if( get_special_infos(player, card) == 68 ){
			event_result = COLOR_TEST_GREEN;
		}
		else if( get_special_infos(player, card) == 69 ){
			event_result = COLOR_TEST_BLUE;
		}
	}
	else if( event == EVENT_POWER && affect_me(player, card) ){
		if( get_special_infos(player, card) == 68 ){
			event_result++;
		}
		else if( get_special_infos(player, card) == 66 || get_special_infos(player, card) == 70){
			event_result+=3;
		}
	}

	else if( get_special_infos(player, card) == 66 && eot_trigger(player, card, event) ){
		kill_card(player, card, KILL_SACRIFICE);
	}


	return 0;
}

void al_pitchspell(int player, int card, event_t event, int clr, int life_to_pay){
	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color = 1<<clr;
		this_test.zone = TARGET_ZONE_HAND;
		card_instance_t *instance= get_card_instance(player, card);
		if( check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test) > 1 ){
			int good = 1;
			int c1 = get_updated_casting_cost(player, card, -1, event, 0);
			if( ! has_mana(player, COLOR_COLORLESS, c1) ){
				good = 0;
			}
			if( good && life_to_pay > 0 && ! can_pay_life(player, life_to_pay) ){
				good = 0;
			}
			if( good == 1 ){
				null_casting_cost(player, card);
				instance->info_slot = 1;
			}
			else{
				instance->info_slot = 0;
			}
		}
		else{
			instance->info_slot = 0;
		}
	}
}

int casting_al_pitchspell(int player, int card, event_t event, int clr, int life_to_pay){
	int result = 1;
	if( ! played_for_free(player, card) && ! is_token(player, card) && get_card_instance(player, card)->info_slot == 1 ){
		result = 0;

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color = 1<<clr;
		this_test.zone = TARGET_ZONE_HAND;

		card_instance_t *instance= get_card_instance(player, card);

		enum{
			CHOICE_PITCH = 1,
			CHOICE_PLAY_NORMALLY
		};

		int c1 = get_updated_casting_cost(player, card, -1, event, 0);
		int can_pitch = ( check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &this_test) &&
						has_mana(player, COLOR_ANY, c1) )|| can_pay_life(player, life_to_pay) ? 1 : 0;
		int can_play_normally = has_mana_to_cast_iid(player, event, instance->internal_card_id);

		int choice = can_pitch ? CHOICE_PITCH : CHOICE_PLAY_NORMALLY;
		if( can_pitch && can_play_normally ){
			char buffer2[100];
			int pos = scnprintf(buffer2, 100, get_sleighted_color_text(player, card, "Exile a %s card", clr));
			if( life_to_pay ){
				scnprintf(buffer2 + pos, 100-pos, " & pay %d life", life_to_pay);
			}
			choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM,
							buffer2, 			1, life[player]-life_to_pay > 6 ? 10 : 1,
							"Play normally", 	1, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_PITCH ){
			charge_mana(player, COLOR_ANY, c1);
			if( spell_fizzled != 1 ){
				state_untargettable(player, card, 1);
				scnprintf(this_test.message, 100, "%s", get_sleighted_color_text(player, card, "Select a %s card to exile.", clr));
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_CMC, -1, &this_test);
				if( selected != -1 ){
					rfg_card_in_hand(player, selected);
					state_untargettable(player, card, 0);
					if( life_to_pay > 0 ){
						lose_life(player, 1);
					}
					return 1;
				}
				else{
					state_untargettable(player, card, 0);
					return 0;
				}
			}
		}

		if( choice == CHOICE_PLAY_NORMALLY ){
			charge_mana_from_id(player, card, event, get_id(player, card));
			if( spell_fizzled != 1 ){
				return 1;
			}
		}
	}
	return result;
}

static int ad_cantrip(int player, int card, event_t event){

	card_instance_t *instance = get_card_instance(player, card);

	if( upkeep_trigger(player, card, event) ){
		int ai_choice = do_dialog(instance->targets[1].player, player, card, -1, -1, " Draw 2 cards\n Draw 1 card\n Pass", 0);
		if( 1-player == AI && count_deck(1-player) < 5 ){
			ai_choice = 2;
		}
		else if( 1-player == AI && count_deck(1-player) < 10 ){
			ai_choice = 1;
		}

		if( ai_choice < 2 ){
			draw_cards(instance->targets[1].player, 2-ai_choice);
		}

		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

// Cards

int card_arcane_denial(int player, int card, event_t event){
	/* CARD_ID_ARCANE_DENIAL	2255
	Arcane Denial	|1|U
	Instant
	Counter target spell. Its controller may draw up to two cards at the beginning of the next turn's upkeep.
	You draw a card at the beginning of the next turn's upkeep. */

	if( event == EVENT_RESOLVE_SPELL){
		card_instance_t *instance = get_card_instance(player, card);
		cantrip(player, card, 1);
		int legacy2 = create_legacy_effect(player, card, &ad_cantrip );
		card_instance_t *leg2 = get_card_instance(player, legacy2);
		leg2->targets[1].player = instance->targets[0].player;
		return counterspell(player, card, event, NULL, 0);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 0, NULL);
}

int card_ashnods_cylix(int player, int card, event_t event)
{
	/*
	Ashnod's Cylix |2
	Artifact
	{3}, {T}: Target player looks at the top three cards of his or her library, puts one of them back on top of his or her library,
		then exiles the rest.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		card_instance_t* instance = get_card_instance(player, card);

		int max = MIN(3, count_deck(instance->targets[0].player));
		if( max ){
			test_definition_t test;
			new_default_test_definition(&test, 0, "Select a card to put on top.");
			test.create_minideck = max;
			test.no_shuffle = 1;
			int selected = new_select_a_card(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_DECK, 1, AI_MAX_VALUE, -1, &test);
			int card_added = deck_ptr[instance->targets[0].player][selected];
			remove_card_from_deck(instance->targets[0].player, selected);
			max--;
			if( max ){
				int i;
				for(i=0; i<max; i++){
					rfg_top_card_of_deck(instance->targets[0].player);
				}
			}
			raw_put_iid_on_top_of_deck(instance->targets[0].player, card_added);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_PLAYER");
}

int card_balduvian_dead(int player, int card, event_t event){
	/* CARD_ID_BALDUVIAN_DEAD	2259
	Balduvian Dead	|3|B
	Creature - Zombie 2/3
	|2|R, Exile a creature card from your graveyard: Create a 3/1 |Sblack and |Sred Graveborn creature token with haste.
	Sacrifice it at the beginning of the next end step. */

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_XR(2, 1), 0, NULL, NULL) ){
			return count_graveyard_by_type(player, TYPE_CREATURE) > 0;
		}
	}

	if( event == EVENT_ACTIVATE){
		if( charge_mana_for_activated_ability(player, card, MANACOST_XR(2, 1)) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card to exile.");
			if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) < 0 ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_GRAVEBORN, &token);
		token.pow = 3;
		token.tou = 1;
		token.special_code_on_generation = &haste_and_sacrifice_token_at_end_of_next_turn;
		generate_token(&token);
	}

	return 0;
}

int card_balduvian_horde(int player, int card, event_t event){
	/* CARD_ID_BALDUVIAN_HORDE	1686
	Balduvian Horde	|2|R|R
	Creature - Human Barbarian 5/5
	When ~ enters the battlefield, sacrifice it unless you discard a card at random. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int did_discard = 0;
		if(hand_count[player] > 0){
			char buffer[50];
			load_text(0, "BALDUVIAN_HORDE");
			snprintf(buffer, 50, " %s\n %s", text_lines[0], text_lines[1]);
			int choice = do_dialog(player, player, card, -1, -1, buffer, 0);
			if(choice == 0){
				discard(player, DISC_RANDOM, player);
				did_discard = 1;
			}
		}
		if(!did_discard){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_balduvian_trading_post(int player, int card, event_t event){
	/* CARD_ID_BALDUVIAN_TRADING_POST	2260
	Balduvian Trading Post	""
	Land
	If ~ would enter the battlefield, sacrifice an untapped |H2Mountain instead. If you do, put ~ onto the battlefield. If you don't, put it into its owner's graveyard.
	|T: Add |C|R to your mana pool.
	|1, |T: ~ deals 1 damage to target attacking creature. */

	al_lands(player, card, event, SUBTYPE_MOUNTAIN, TARGET_STATE_TAPPED);

	if (event == EVENT_COUNT_MANA){
		if (affect_me(player, card) && mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available(player, COLOR_COLORLESS, 1);
			declare_mana_available(player, COLOR_RED, 1);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE){
		return mana_producer(player, card, event);
	}

	if (event == EVENT_ACTIVATE){
		if( (is_humiliated(player, card, AL_TRIG)) ){
			return mana_producer(player, card, event);
		}
		int choice = instance->number_of_targets = instance->info_slot = 0;
		int can_damage = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0,
													&td, NULL);
		if( !paying_mana() && can_damage){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Damage an attacker\n Cancel", 1);
		}
		instance->info_slot = choice;

		if( choice == 0){
			produce_mana_tapped2(player, card, COLOR_COLORLESS, 1, COLOR_RED, 1);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(1), 0,
										&td, "Select target attacking creature.");
			if( spell_fizzled == 1 ){
				untap_card_no_event(player, card);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 && valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return 0;
}

int card_balduvian_war_makers(int player, int card, event_t event)
{
  // 0x1202759

  /* Balduvian War-Makers	|4|R
   * Creature - Human Barbarian 3/3
   * Haste
   * Rampage 1 */

  haste(player, card, event);
  rampage(player, card, event, 1);
  return 0;
}

int card_bestial_fury(int player, int card, event_t event){

	/* Bestial Fury	|2|R
	 * Enchantment - Aura
	 * Enchant creature
	 * When ~ enters the battlefield, draw a card at the beginning of the next turn's upkeep.
	 * Whenever enchanted creature becomes blocked, it gets +4/+0 and gains trample until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		cantrip(player, card, 1);
	}

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( event == EVENT_ATTACK_RATING && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			ai_defensive_modifier -= 48;
		}
		if( event == EVENT_DECLARE_BLOCKERS && is_attacking(instance->damage_target_player, instance->damage_target_card) &&
			! is_unblocked(instance->damage_target_player, instance->damage_target_card)
		  ){
			pump_ability_until_eot(player, card, instance->damage_target_player, instance->damage_target_card, 4, 0, KEYWORD_TRAMPLE, 0);
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	return targeted_aura(player, card, event, &td, "TARGET_CREATURE");
}

static int effect_hunt(int player, int card, event_t event){

	if( eot_trigger(player, card, event) ){
		card_instance_t *instance = get_card_instance(player, card);
		remove_1_1_counter(player, card, instance->damage_target_player, instance->damage_target_card);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_bounty_of_the_hunt(int player, int card, event_t event){
	/* CARD_ID_BOUNTY_OF_THE_HUNT	2263
	Bounty of the Hunt	|3|G|G
	Instant
	You may exile a |Sgreen card from your hand rather than pay ~'s mana cost.
	Distribute three +1/+1 counters among one, two, or three target creatures.
	For each +1/+1 counter you put on a creature this way, remove a +1/+1 counter from that creature at the beginning of the next cleanup step. */

	al_pitchspell(player, card, event, COLOR_GREEN, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);


	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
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
			else if( check_special_flags2(player, card, SF2_QUICKSILVER_DRAGON) ){
					td1.zone = TARGET_ZONE_IN_PLAY;
					td1.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td1.allow_cancel = 0;
			td1.who_chooses = attacking_card_controller;
		}

		instance->number_of_targets = 0;
		int x;
		for(x = 0; x < 3; x++){
			// Maybe the only creature on the bf is a Maro.
			if (can_target(&td1) && new_pick_target(&td1, "TARGET_CREATURE", x, 1)){
				add_state(instance->targets[x].player, instance->targets[x].card, STATE_TARGETTED);
			}
		}
		for(x = 0; x < 3; x++){
			if (instance->targets[x].player != -1 && instance->targets[x].card != -1){
				remove_state(instance->targets[x].player, instance->targets[x].card, STATE_TARGETTED);
			}
		}
		if( ! casting_al_pitchspell(player, card, event, COLOR_GREEN, 0) ){
			spell_fizzled = 1;
		}

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int x;
		for(x = 0; x < 3; x++){
			if( validate_target(player, card, &td1, x)){
				add_1_1_counter(player, card, instance->targets[x].player, instance->targets[x].card);
				create_targetted_legacy_effect(player, card, &effect_hunt, instance->targets[x].player, instance->targets[x].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_browse(int player, int card, event_t event){
	/* CARD_ID_BROWSE	2264
	Browse	|2|U|U
	Enchantment
	|2|U|U: Look at the top five cards of your library, put one of them into your hand, and exile the rest. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int number = MIN(5, count_deck(player));
		if( number ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to add to your hand.");
			test.create_minideck = number;
			test.no_shuffle = 1;

			if( new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_VALUE, &test) >= 0 ){
				number--;
			}
			if( number ){
				int i;
				for(i=0; i<number; i++ ){
					rfg_top_card_of_deck(player);
				}
			}
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 2), 0, NULL, NULL);
}

int card_chaos_harlequin(int player, int card, event_t event)
{
	/* CARD_ID_CHAOS_HARLEQUIN	2268
	Chaos Harlequin	|2|R|R
	Creature - Human 2/4
	|R: Exile the top card of your library. If that card is a land card, ~ gets -4/-0 until end of turn. Otherwise, ~ gets +2/+0 until end of turn. */

  if (event == EVENT_RESOLVE_ACTIVATION)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int pp = instance->parent_controller;
	  int pc = instance->parent_card;
	  if (in_play(pp, pc))
		{
		  int is_land = deck_ptr[pp][0] != -1 && is_what(-1, deck_ptr[pp][0], TYPE_LAND);

		  if (deck_ptr[pp][0] != -1)
			rfg_top_card_of_deck(pp);

		  if (is_land)
			pump_until_eot_merge_previous_alt(player, card, pp, pc, -4,0, 1);
		  else
			pump_until_eot_merge_previous_alt(player, card, pp, pc, 2,0, 2);
		}
	  else if (deck_ptr[pp][0] != -1)
		rfg_top_card_of_deck(pp);
	}

  if (event == EVENT_POW_BOOST)
	return has_mana(player, COLOR_RED, 1);	// Assume it gets +1/+0 on average.

  return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
}

int card_contagion(int player, int card, event_t event){

	/* Contagion	|3|B|B
	 * Instant
	 * You may pay 1 life and exile a |Sblack card from your hand rather than pay ~'s mana cost.
	 * Distribute two -2/-1 counters among one or two target creatures. */

	al_pitchspell(player, card, event, COLOR_BLACK, 1);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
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
			else if( check_special_flags2(player, card, SF2_QUICKSILVER_DRAGON) ){
					td1.zone = TARGET_ZONE_IN_PLAY;
					td1.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td1.allow_cancel = 0;
			td1.who_chooses = attacking_card_controller;
		}

		instance->number_of_targets = 0;
		int x;
		for(x = 0; x < 2; x++){
			// Maybe the only creature on the bf is a Maro.
			if (can_target(&td1) && new_pick_target(&td1, "TARGET_CREATURE", x, 1)){
				add_state(instance->targets[x].player, instance->targets[x].card, STATE_TARGETTED);
			}
		}
		for(x = 0; x < 2; x++){
			if (instance->targets[x].player != -1 && instance->targets[x].card != -1){
				remove_state(instance->targets[x].player, instance->targets[x].card, STATE_TARGETTED);
			}
		}
		if( spell_fizzled != 1 ){
			if( casting_al_pitchspell(player, card, event, COLOR_BLACK, 1) == 0 ){
				spell_fizzled = 1;
			}
		}

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int x;
		for(x = 0; x < 2; x++){
			if( validate_target(player, card, &td1, x)){
				add_counter(player, card, instance->targets[x].player, instance->targets[x].card, COUNTER_M2_M1);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_death_spark(int player, int card, event_t event){
	/* Death Spark	|R	0x2002ec9
	 * Instant
	 * ~ deals 1 damage to any target.
	 * At the beginning of your upkeep, if ~ is in your graveyard with a creature card directly above it, you may pay |1. If you do, return ~ to your hand. */
	if( event == EVENT_GRAVEYARD_ABILITY_UPKEEP && has_mana(player, COLOR_COLORLESS, 1) ){
		int choice = do_dialog(player, player, card, -1, -1," Return Death Spark to your hand\n Decline", 0);
		if( choice == 0 ){
			charge_mana(player, COLOR_COLORLESS, 1);
			if( spell_fizzled != 1){
				remove_state(player, card, STATE_INVISIBLE);
				hand_count[player]++;
				return -1;
			}
		}
		return -2;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_dimishing_returns(int player, int card, event_t event){
	/* CARD_ID_DIMINISHING_RETURNS	2271
	Diminishing Returns	|2|U|U
	Sorcery
	Each player shuffles his or her hand and graveyard into his or her library. You exile the top ten cards of your library. Then each player draws up to seven cards. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hand_count[player] + count_graveyard(player) + count_deck(player) < 10 ){
			ai_modifier-=200;
		}
		else{
			ai_modifier+=(140-(hand_count[player]*20));
			ai_modifier+=((count_subtype(player, TYPE_LAND, -1)*10)-60);
			ai_modifier+=((hand_count[1-player]*20)-140);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					int count = active_cards_count[p]-1;
					while( count > -1 ){
							if( in_hand(p, count) ){
								put_on_top_of_deck(p, count);
							}
							count--;
					}
					reshuffle_grave_into_deck(p, 0);
				};
		);
		int x;
		for(x = 0; x < 10; x++){
			rfg_top_card_of_deck(player);
		}
		APNAP(p,{draw_some_cards_if_you_want(player, card, p, 7);};);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_diseased_vermin(int player, int card, event_t event){
	/*
	Diseased Vermin	|2|B
	Creature - Rat 1/1
	Whenever ~ deals combat damage to a player, put an infection counter on it.
	At the beginning of your upkeep, ~ deals X damage to target opponent previously dealt damage by it,
	where X is the number of infection counters on it.
	*/

	if( trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		int will_damage = would_validate_arbitrary_target(&td, 1-player, -1) && count_counters(player, card, COUNTER_INFECTION) &&
							get_card_instance(player, card)->targets[0].player == 1-player ? 1 : 0;

		upkeep_trigger_ability_mode(player, card, event, player, will_damage ? RESOLVE_TRIGGER_MANDATORY : 0);
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		int will_damage = would_validate_arbitrary_target(&td, 1-player, -1) && count_counters(player, card, COUNTER_INFECTION) &&
							get_card_instance(player, card)->targets[0].player == 1-player ? 1 : 0;

		if( will_damage ){
			damage_player(1-player, count_counters(player, card, COUNTER_INFECTION), player, card);
		}
	}

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		if( times_damaged[1-player] ){
			instance->targets[0].player = 1-player;
		}
		add_counter(player, card, player, card, COUNTER_INFECTION);
	}

	return 0;
}

int card_elvish_spirit_guide(int player, int card, event_t event){
	/* Elvish Spirit Guide	|2|G
	 * Creature - Elf Spirit 2/2
	 * Exile ~ from your hand: Add |G to your mana pool. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_COUNT_MANA ){
		if( can_produce_mana(player, card) ){
		    declare_mana_available(player, COLOR_GREEN, 1);
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE_FROM_HAND ){
		kill_card(player, card, KILL_EXILE);
		return 1;
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND ){
		produce_mana(player, COLOR_GREEN, 1);
	}

	return 0;
}

int card_energy_arc(int player, int card, event_t event){
	/* CARD_ID_ENERGY_ARC	2276
	Energy Arc	|W|U
	Instant
	Untap any number of target creatures. Prevent all combat damage that would be dealt to and dealt by those creatures this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	if( player == AI ){
		td.preferred_controller = current_turn == player ? player : 1-player;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST  ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 1, NULL);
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
			else if( check_special_flags2(player, card, SF2_QUICKSILVER_DRAGON) ){
					td.zone = TARGET_ZONE_IN_PLAY;
					td.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td.allow_cancel = 0;
			td.who_chooses = attacking_card_controller;
		}

		instance->number_of_targets = 0;
		int trgs = 0;
		while( can_target(&td) ){
				if( new_pick_target(&td, "TARGET_CREATURE", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		if( trgs > 0 ){
			int i;
			for(i=0; i<trgs; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
		}

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				untap_card(instance->targets[i].player, instance->targets[i].card);
				maze_of_ith_effect(player, card, instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_exile(int player, int card, event_t event){
	/* CARD_ID_EXILE	2279
	Exile	|2|W
	Instant
	~ target non|Swhite attacking creature. You gain life equal to its toughness. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			gain_life(player, get_toughness(instance->targets[0].player, instance->targets[0].card));
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT,
						&td, get_sleighted_color_text(player, card, "Select target non%s attacking creature.", COLOR_WHITE), 1, NULL);
}

int card_fatal_lore(int player, int card, event_t event){
	/*
	Fatal Lore |2|B|B
	Sorcery
	An opponent chooses one -
	* You draw three cards.
	* You destroy up to two target creatures that player controls. They can't be regenerated. That player draws up to three cards.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;

		enum{
			CHOICE_DRAW_3 = 1,
			CHOICE_KILL_2
		};

		int priority_draw = hand_count[player]*5;
		int priority_kill = count_subtype(player, TYPE_CREATURE, -1)*5;
		if( ! can_target(&td) ){
			priority_draw = 0;
			priority_kill = 20;
		}

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_WHO_CHOOSES(1-player),
							"Opponent draws 3 cards", 1, priority_draw,
							"Opp. kills and you draw 3", 1, priority_kill);

		if( choice == CHOICE_DRAW_3 ){
			draw_cards(player, 3);
		}
		if( choice == CHOICE_KILL_2 ){
			int to_kill[2] = {-1, -1};
			int i;
			for(i=0; i<2; i++){
				if( new_pick_target(&td, "Select target creature your opponent controls.", 0, GS_LITERAL_PROMPT) ){
					to_kill[i] = get_card_instance(player, card)->targets[0].card;
					state_untargettable(1-player, to_kill[i], 1);
				}
			}
			for(i=0; i<2; i++){
				state_untargettable(1-player, to_kill[i], 0);
				kill_card(1-player, to_kill[i], KILL_SACRIFICE);
			}
			get_card_instance(player, card)->number_of_targets = 0;
			draw_some_cards_if_you_want(player, card, player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_feast_or_famine(int player, int card, event_t event){
	/* Feast or Famine	|3|B
	 * Instant
	 * Choose one -
	 * * Put a 2/2 |Sblack Zombie creature token onto the battlefield.
	 * * Destroy target nonartifact, non|Sblack creature. It can't be regenerated. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_ZOMBIE = 1,
		CHOICE_TERROR
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_type = TYPE_ARTIFACT;
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = 0;
			int priority_zombie = 15-(count_subtype(player, TYPE_CREATURE, -1)*5);
			int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM,
								"Generate a Zombie", 1, priority_zombie,
								"Terror", can_target(&td), 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_TERROR ){
			new_pick_target(&td, get_sleighted_color_text(player, card, "Select target non%s, nonartifact creature.", COLOR_BLACK),
							0, 1 | GS_LITERAL_PROMPT);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_ZOMBIE ){
			generate_token_by_id(player, card, CARD_ID_ZOMBIE);
		}
		if( instance->info_slot == CHOICE_TERROR && valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_force_of_will(int player, int card, event_t event){
	/* CARD_ID_FORCE_OF_WILL	2285
	Force of Will	|3|U|U
	Instant
	You may pay 1 life and exile a |Sblue card from your hand rather than pay ~'s mana cost.
	Counter target spell. */

	al_pitchspell(player, card, event, COLOR_BLUE, 1);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 0, NULL);
	}

	if((event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET){
		if( casting_al_pitchspell(player, card, event, COLOR_BLUE, 1) ){
			return counterspell(player, card, event, NULL, 0);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		return counterspell(player, card, event, NULL, 0);
	}

	return 0;
}

int card_gargantuan_gorilla(int player, int card, event_t event){
	/* Gargantuan Gorilla	|4|G|G|G
	 * Creature - Ape 7/7
	 * At the beginning of your upkeep, you may sacrifice |Ha Forest.
	 * If you sacrifice a snow |H2Forest this way, ~ gains trample until end of turn.
	 * If you don't sacrifice |Ha Forest, sacrifice ~ and it deals 7 damage to you.
	 * |T: ~ deals damage equal to its power to another target creature. That creature deals damage equal to its power to ~. */


	card_instance_t *instance = get_card_instance(player, card);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_FOREST));
		test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);

		test_definition_t test2;
		default_test_definition(&test2, TYPE_LAND);
		test2.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		test2.sub2 = SUBTYPE_SNOW;
		test2.subtype_flag = F2_MULTISUBTYPE_ALL;

		int kill = 1;
		if( new_can_sacrifice(player, card, player, &test) ){
			int sac = 0;
			if( player == AI ){
				if( new_can_sacrifice(player, card, player, &test2) ){
					sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE, &test2);
				}
			}
			if( ! sac ){
				sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE, &test);
			}
			if( sac ){
				if( is_snow_permanent(player, BYTE3(sac)) ){
					pump_ability_until_eot(player, card, player, card, 0, 0, KEYWORD_TRAMPLE, 0);
				}
				kill_card(player, BYTE3(sac), KILL_SACRIFICE);
				kill = 0;
			}
		}

		if( kill ){
			damage_player(player, 7, player, card);
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			// Not a fight.  Stop replacing this with fight().
			get_card_instance(instance->parent_controller, instance->parent_card)->regen_status |= KEYWORD_RECALC_POWER;
			int mypow = get_power(instance->parent_controller, instance->parent_card);
			damage_creature(instance->targets[0].player, instance->targets[0].card, mypow, instance->parent_controller, instance->parent_card);
			if (in_play(instance->parent_controller, instance->parent_card)){
				get_card_instance(instance->targets[0].player, instance->targets[0].card)->regen_status |= KEYWORD_RECALC_POWER;
				int hispow = get_power(instance->targets[0].player, instance->targets[0].card);
				damage_creature(instance->parent_controller, instance->parent_card, hispow, instance->targets[0].player, instance->targets[0].card);
			}
       }
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_gorilla_chieftain(int player, int card, event_t event){
	/* CARD_ID_GORILLA_CHIEFTAIN	2291
	Gorilla Chieftain	|2|G|G
	Creature - Ape 3/3
	|1|G: Regenerate ~. */

	return regeneration(player, card, event, MANACOST_XG(1, 1));
}

static int target_for_gorilla_shaman(int player, int card, int mode){
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT );
	td.illegal_type = TYPE_CREATURE;

	card_instance_t *instance= get_card_instance(player, card);

	int i;
	int trg = -1;
	int par = -1;
	for(i=0; i<2; i++){
		if( i == 1-player || player == HUMAN ){
			int count = 0;
			while( count < active_cards_count[i] ){
					if( in_play(i, count) && is_what(i, count, TYPE_ARTIFACT) && ! is_what(i, count, TYPE_CREATURE) ){
						int cost = (get_cmc(i, count)*2)+1;
						if( has_mana_for_activated_ability(player, card, MANACOST_X(cost)) ){
							instance->targets[0].player = i;
							instance->targets[0].card = count;
							instance->number_of_targets = 1;
							if( would_validate_target(player, card, &td, 0) ){
								if( mode == 0 || player == HUMAN ){
									return 1;
								}
								if( mode == 1 && get_base_value(i, count) > par ){
									par = get_base_value(i, count);
									trg = count;
								}
							}
						}
					}
					count++;
			}
		}
	}
	if( mode == 1 ){
		return trg;
	}
	return 0;
}

int card_gorilla_shaman(int player, int card, event_t event){
	/* CARD_ID_GORILLA_SHAMAN	2292
	Gorilla Shaman	|R
	Creature - Ape Shaman 1/1
	|X|X|1: Destroy target noncreature artifact with converted mana cost X. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT );
	td.illegal_type = TYPE_CREATURE;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL) ){
		return target_for_gorilla_shaman(player, card, 0);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		int op = -1;
		int oc = -1;
		if( player == HUMAN ){
			if( select_target(player, card, &td, "Select a non-creature artifact", NULL) ){
				op = instance->targets[0].player;
				oc = instance->targets[0].card;
				int cost = (2*get_cmc( instance->targets[0].player, instance->targets[0].card ))+1;
				if( ! has_mana_for_activated_ability(player, card, MANACOST_X(cost)) ){
					spell_fizzled = 1;
					return 0;
				}
				if( charge_mana_for_activated_ability(player, card, MANACOST_X(cost)) ){
					instance->targets[0].player = op;
					instance->targets[0].card = oc;
					instance->number_of_targets = 1;
				}
			}
			else{
				spell_fizzled = 1;
				return 0;
			}
		}
		else if( player == AI ){
				int result = target_for_gorilla_shaman(player, card, 1);
				if( result != -1 ){
					int cost = (2*get_cmc( instance->targets[0].player, instance->targets[0].card ))+1;
					if( charge_mana_for_activated_ability(player, card, MANACOST_X(cost)) ){
					      instance->targets[0].player = 1-player;
					      instance->targets[0].card = result;
					      instance->number_of_targets = 1;
					}
				}
				else{
					spell_fizzled = 1;
					return 0;
				}
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card( instance->targets[0].player, instance->targets[0].card, KILL_DESTROY );
		}
	}
	return 0;
}

int card_gorilla_war_cry(int player, int card, event_t event){
	/* CARD_ID_GORILLA_WAR_CRY	2293
	Gorilla War Cry	|1|R
	Instant
	Cast ~ only during combat before blockers are declared.
	All creatures gain menace until end of turn. (They can't be blocked except by two or more creatures.)
	Draw a card at the beginning of the next turn's upkeep. */

	if( event == EVENT_CAN_CAST && current_phase == PHASE_BEFORE_BLOCKING ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		add_legacy_effect_to_all(player, card, &fx_menace, current_turn, &this_test);
		cantrip(player, card, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

// guerrilla tactics --> shock

int card_gusthas_scepter(int player, int card, event_t event){
	/* CARD_ID_GUSTHAS_SCEPTER	2294
	Gustha's Scepter	|0
	Artifact
	|T: Exile a card from your hand face down. You may look at it for as long as it remains exiled.
	|T: Return a card you own exiled with ~ to your hand.
	When you lose control of ~, put all cards exiled with ~ into their owner's graveyard.*/

	card_instance_t *instance = get_card_instance(player, card);

	leaves_play(player, card, event, 1, 0);

	if( (event == EVENT_CARDCONTROLLED && affect_me(2, card)) || event == EVENT_LEAVES_PLAY_ABILITY ){
		int leg = 0, idx = 0, *loc;
		while ((loc = exiledby_find_any(player, card, &leg, &idx))){
			int owner = (*loc & 0x80000000) ? 1 : 0;
			int iid = *loc & ~0x80000000;
			*loc = -1;
			int pos = add_card_to_rfg(owner, iid);
			from_exile_to_graveyard(player, pos);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_EXILE = 1,
		CHOICE_RETURN_EXILED,
		CHOICE_SHOW_EXILED
	};


	if( event == EVENT_CAN_ACTIVATE ){
		if( player == HUMAN && exiledby_choose(player, card, CARD_ID_GUSTHAS_SCEPTER, EXBY_FIRST_FOUND, 0, "Card", 0) ){
			 return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		int check_exile = (exiledby_count(player, card, player) > 0) ;
		int abilities[4] = {
							0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) && hand_count[player] > 0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) && check_exile,
							player == HUMAN && check_exile
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Exile a card", abilities[1], 5,
							"Pick a card from exile", abilities[2], 10,
							"Show exiled cards", abilities[3], 0);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SHOW_EXILED ){
			exiledby_choose(player, card, CARD_ID_GUSTHAS_SCEPTER, EXBY_CHOOSE, 0, "Card", 0);
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EXILE )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);

		if( choice == CHOICE_RETURN_EXILED ){
			intptr_t rval = exiledby_choose(player, card, CARD_ID_GUSTHAS_SCEPTER, EXBY_CHOOSE, 0, "Card", 0);
			int* loc = (int*)rval;
			if (!loc)
				spell_fizzled = 1;
			else{
					instance->targets[6].player = -1;
					instance->targets[6].card = *loc;
			}
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_EXILE ){
			if( hand_count[player] > 0 ){
				int leg = 0, idx = 0;
				char buffer[100];
				scnprintf(buffer, 100, "Select a card to exile");
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, buffer);
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				exiledby_remember(player, instance->parent_card, player, get_original_internal_card_id(player, selected), &leg, &idx);
				play_sound_effect(WAV_DESTROY);
                //				rfg_card_in_hand(player, selected);

				obliterate_card(player, selected);
			}
		}
		if( choice == CHOICE_RETURN_EXILED ){
			int* loc = exiledby_find(player, instance->parent_card, instance->targets[6].card, NULL, NULL);
			if (!loc)
				spell_fizzled = 1;
			else{
				*loc = -1;
				int iid = instance->targets[6].card & ~0x80000000;
				add_card_to_hand(player, iid);
			}
		}
	}

	return 0;
}

int card_heart_of_yavimaya(int player, int card, event_t event){
	/*
	Heart of Yavimaya
	Land
	If ~ would enter the battlefield, sacrifice a Forest instead.
		If you do, put ~ onto the battlefield. If you don't, put it into its owner's graveyard.
	{T}: Add {G} to your mana pool.
	{T}: Target creature gets +1/+1 until end of turn.
	*/

	al_lands(player, card, event, SUBTYPE_FOREST, 0);

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		return mana_producer(player, card, event);
	}

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		if( (is_humiliated(player, card, AL_TRIG)) ){
			return mana_producer(player, card, event);
		}
		instance->info_slot = instance->number_of_targets = 0;
		int choice = 0;
		int can_pump = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		if( !paying_mana() && can_pump ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Pump a creature\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			if (charge_mana_for_activated_ability(player, card, MANACOST0) && pick_target(&td, "TARGET_CREATURE")){
				instance->info_slot = 1;
				tap_card(player, card);
			}
		}

		if( choice == 2){
			spell_fizzled = 1;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		if( instance->info_slot == 1 && valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 1);
		}
	}

	return 0;
}

int card_helm_of_obedience(int player, int card, event_t event){
	/*
	Helm of Obedience |4
	Artifact
	{X}, {T}: Target opponent puts cards from the top of his or her library into his or her graveyard until a creature card or
	X cards are put into that graveyard this way, whichever comes first. If a creature card is put into that graveyard this way,
	sacrifice ~ and put that card onto the battlefield under your control. X can't be 0.
	*/
	if( ! is_unlocked(player, card, event, 35) ){ return 0; }

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST_X(-1), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			charge_mana(player, COLOR_ANY, -1);
			if( spell_fizzled != 1 ){
				if( x_value > 0 ){ //Can't activate this for 0
					instance->targets[0].player = 1-player;
					instance->targets[0].card = -1;
					instance->number_of_targets = 1;
					instance->info_slot = x_value;
					tap_card(player, card);
				}
				else{
					spell_fizzled = 1;
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			x_value = 0;
			special_mill(instance->parent_controller, instance->parent_card, CARD_ID_HELM_OF_OBEDIENCE, 1-player, instance->info_slot);
		}
	}

	return 0;
}

int card_hail_storm(int player, int card, event_t event){
	/* CARD_ID_HAIL_STORM	2295
	Hail Storm	|1|G|G
	Instant
	~ deals 2 damage to each attacking creature and 1 damage to you and each creature you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		new_damage_all(player, card, current_turn, 2, 0, &this_test);
		new_damage_all(player, card, player, 1, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

static int inheritance_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_INHERITANCE ){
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
				count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while( amount && has_mana(player, COLOR_ANY, 3) ){
				charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 3);
				if( spell_fizzled != 1 ){
					draw_cards(player, 1);
				}
				else{
					break;
				}
				amount--;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_inheritance(int player, int card, event_t event){
	/*
	Inheritance |W
	Enchantment
	Whenever a creature dies, you may pay {3}. If you do, draw a card.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == inheritance_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &inheritance_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			while( amount && has_mana(player, COLOR_ANY, 3) ){
					charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 3);
					if( spell_fizzled != 1 ){
						draw_cards(player, 1);
					}
					else{
						break;
					}
					amount--;
			}
		}
	}

    return global_enchantment(player, card, event);
}

static int skip_draw_legacy(int player, int card, event_t event){

	card_instance_t *instance= get_card_instance(player, card);

	int p = instance->targets[0].player;

	if( p > -1 && current_turn == p && event == EVENT_DRAW_PHASE ){
		event_result-=99;
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

static int effect_gargoyle(int player, int card, event_t event){

	if( eot_trigger(player, card, event) ){
		card_instance_t *instance= get_card_instance(player, card);
		int owner = instance->targets[0].player;
		int id = instance->targets[0].card;
		seek_grave_for_id_to_reanimate(owner, card, owner, id, REANIMATE_DEFAULT);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int ivory_gargoyle_impl(int player, int card, event_t event, int x, int b, int u, int g, int r, int w){

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t* inst = get_card_instance(player, card);
		int p = inst->parent_controller, c = inst->parent_card;
		int legacy = create_legacy_effect(player, card, &effect_gargoyle);
		get_card_instance(player, legacy)->targets[0].player = get_owner(p, c);
		get_card_instance(player, legacy)->targets[0].card = get_id(p, c);

		int legacy2 = create_legacy_effect(player, card, &skip_draw_legacy);
		get_card_instance(player, legacy2)->targets[0].player = p;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance= get_card_instance(player, card);
		kill_card(instance->parent_controller, instance->parent_card, KILL_EXILE);
	}

	return generic_activated_ability(player, card, event, 0, x, b, u, g, r, w, 0, 0, 0);
}

int card_ivory_gargoyle(int player, int card, event_t event)
{
	/*
	Ivory Gargoyle |4|W
	Creature - Gargoyle 2/2, 4W (5)
	Flying
	When ~ dies, return it to the battlefield under its owner's control at the beginning of the next end step and
		you skip your next draw step.
	{4}{W}: Exile ~.
	*/
	return ivory_gargoyle_impl(player, card, event, MANACOST_XW(4,1));
}

int card_juniper_order_advocate(int player, int card, event_t event){
	/* CARD_ID_JUNIPER_ORDER_ADVOCATE	2301
	Juniper Order Advocate	|2|W
	Creature - Human Knight 1/2
	As long as ~ is untapped, |Sgreen creatures you control get +1/+1. */

	if( in_play(player, card) && ! (is_humiliated(player, card, AL_STATIC)) ){
		if( ! is_tapped(player, card) && (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player ){
			if( get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_GREEN) ){
				event_result++;
			}
		}
	}

	return 0;
}

int card_kaysa(int player, int card, event_t event)
{
  /* Kaysa	|3|G|G
   * Legendary Creature - Elf Druid 2/3
   * |SGreen creatures you control get +1/+1. */

  check_legend_rule(player, card, event);

  if ((event == EVENT_TOUGHNESS || event == EVENT_POWER)
	  && affected_card_controller == player
	  && (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_GREEN))
	  && in_play(player, card) && in_play(affected_card_controller, affected_card)
	  && is_what(affected_card_controller, affected_card, TYPE_CREATURE)
	  && !(is_humiliated(player, card, AL_STATIC)))
	++event_result;

  return 0;
}

int card_keeper_of_tresserhorn(int player, int card, event_t event){
	/* CARD_ID_KEEPER_OF_TRESSERHORN	2302
	Keeper of Tresserhorn	|5|B
	Creature - Avatar 6/6
	Whenever ~ attacks and isn't blocked, it assigns no combat damage this turn and defending player loses 2 life. */

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && is_unblocked(player, card) &&
		! (is_humiliated(player, card, AL_TRIG)) )
	{
		lose_life(1-player, 2);
		negate_combat_damage_this_turn(player, card, player, card, 0);
	}
	return 0;
}

int card_kjeldoran_home_guard(int player, int card, event_t event)
{
  /* Kjeldoran Home Guard	|3|W
   * Creature - Human Soldier 1/6
   * At end of combat, if ~ attacked or blocked this combat, put a -0/-1 counter on ~ and put a 0/1 |Swhite Deserter creature token onto the battlefield. */

  if (trigger_condition == TRIGGER_END_COMBAT && !(is_humiliated(player, card, AL_TRIG))
	  && (get_card_instance(player, card)->state & (STATE_ATTACKING|STATE_ATTACKED|STATE_BLOCKING|STATE_BLOCKED))
	  && end_of_combat_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY))
	{
		add_counter(player, card, player, card, COUNTER_M0_M1);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DESERTER, &token);
		token.pow = 0;
		token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		generate_token(&token);

	}

  return 0;
}

int card_kjeldoran_outpost(int player, int card, event_t event){
	/* Kjeldoran Outpost	""
	 * Land
	 * If ~ would enter the battlefield, sacrifice |Ha Plains instead. If you do, put ~ onto the battlefield. If you don't, put it into its owner's graveyard.
	 * |T: Add |W to your mana pool.
	 * |1|W, |T: Put a 1/1 |Swhite Soldier creature token onto the battlefield. */

	al_lands(player, card, event, SUBTYPE_PLAINS, 0);

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		return mana_producer(player, card, event);
	}

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	if(event == EVENT_ACTIVATE ){
		if( (is_humiliated(player, card, AL_TRIG)) ){
			return mana_producer(player, card, event);
		}
		int choice = 0;
		int can_make_token = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(1, 2), 0, NULL, NULL);
		if( !paying_mana() && can_make_token ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Generate a Soldier\n Cancel", 1);
		}

		instance->info_slot = choice;

		if (choice == 0){
			return mana_producer(player, card, event);
		}
		if (choice == 1){
			tapped_for_mana_color = -1;
			add_state(player, card, STATE_TAPPED);
			if (!charge_mana_for_activated_ability(player, card, MANACOST_XW(1,1))){
				untap_card_no_event(player, card);
			}
			tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_SOLDIER);
		}
	}

	return 0;
}

int krovikan_horror(int player, int card, event_t event){
	/*
	At the beginning of the end step, if ~ is in your graveyard with a creature card directly above it,
	you may return ~ to your hand.
	*/

	if( trigger_condition == TRIGGER_EOT && affect_me(player, card) ){
		int cnt = count_graveyard_by_id(player, CARD_ID_KROVIKAN_HORROR);
		if( cnt && eot_trigger(player, card, event) ){
			int horrors[count_graveyard(player)];
			int i;
			for(i=0; i<count_graveyard(player); i++){
				horrors[i] = 0;
			}
			for(i=0; i<count_graveyard(player); i++){
				if( cards_data[get_grave(player)[i]].id == CARD_ID_KROVIKAN_HORROR ){
					if( get_grave(player)[i+1] != -1 && is_what(-1, get_grave(player)[i+1], TYPE_CREATURE) ){
						horrors[i] = 1;
					}
				}
			}
			for(i=count_graveyard(player)-1; i > -1; i--){
				if( horrors[i] ){
					int choice	= do_dialog(player, player, card, -1, -1," Return Krovikan Horror\n Decline", 1);
					if( choice == 0 ){
						from_grave_to_hand(player, i, TUTOR_HAND);
					}
				}
			}
		}
	}

	return 0;
}

int card_krovikan_horror(int player, int card, event_t event){
	/* Krovikan Horror	|3|B	0x2002109
	 * Creature - Horror Spirit 2/2
	 * At the beginning of the end step, if ~ is in your graveyard with a creature card directly above it, you may return ~ to your hand.
	 * |1, Sacrifice a creature: ~ deals 1 damage to any target. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE+GAA_CAN_TARGET, MANACOST_X(1), 0,
									&td1, "TARGET_ANY");
}

int card_lake_of_the_dead(int player, int card, event_t event)
{
	/* CARD_ID_LAKE_OF_THE_DEAD	2309
	Lake of the Dead	""
	Land
	If ~ would enter the battlefield, sacrifice |Ha Swamp instead. If you do, put ~ onto the battlefield. If you don't, put it into its owner's graveyard.
	|T: Add |B to your mana pool.
	|T, Sacrifice |Ha Swamp: Add |B|B|B|B to your mana pool. */

	al_lands(player, card, event, SUBTYPE_SWAMP, 0);

#define CAN_SAC can_sacrifice_as_cost(player, 1, TYPE_LAND, MATCH, get_hacked_subtype(player, card, SUBTYPE_SWAMP), MATCH, 0,0,0,0,-1,0)

  if (event == EVENT_COUNT_MANA)
	{
	  if (affect_me(player, card) && !is_tapped(player, card) && !is_animated_and_sick(player, card) && can_produce_mana(player, card))
		declare_mana_available(player, COLOR_BLACK, CAN_SAC ? 4 : 1);
	}
  else if (event == EVENT_ACTIVATE)
	{
	  int choice = 1;

	  if (CAN_SAC)
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_NO_STORAGE,
						"Generate B", 1, 1,
						"Sacrifice a Swamp for BBBB", 1, 1);

	  if (choice == 1)
		produce_mana_tapped(player, card, COLOR_BLACK, 1);
	  else if (choice == 2 && sacrifice(player, card, player, 0, TYPE_LAND, MATCH, get_hacked_subtype(player, card, SUBTYPE_SWAMP), MATCH, 0,0,0,0,-1,0))
		produce_mana_tapped(player, card, COLOR_BLACK, 4);
	  else
		spell_fizzled = 1;
	}
  else
	return mana_producer(player, card, event);

  return 0;
#undef CAN_SAC
}

int card_lat_nam_legacy(int player, int card, event_t event){
/* CARD_ID_LAT_NAMS_LEGACY	2310
Lat-Nam's Legacy	|1|U
Instant
Shuffle a card from your hand into your library. If you do, draw two cards at the beginning of the next turn's upkeep. */

	if( event == EVENT_RESOLVE_SPELL){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to shuffle into deck.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
		if( selected > -1 ){
			shuffle_into_library(player, selected);
			cantrip(player, card, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_library_of_lat_nam(int player, int card, event_t event){
	/*
	Library of Lat-Nam |4|U
	Sorcery
	An opponent chooses one -
	* You draw three cards at the beginning of the next turn's upkeep.
	* You search your library for a card, put that card into your hand, then shuffle your library.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int priority_cantrip = hand_count[player]*5;
		int priority_tutor = has_mana(player, COLOR_ANY, -1)*5;
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_WHO_CHOOSES(1-player),
							"Cantrip for 3", 1, priority_cantrip,
							"Demonic Tutor", 1, priority_tutor);
		if( choice == 1 ){
			cantrip(player, card, 3);
		}
		else{
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to tutor.");
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_lim_duls_paladin(int player, int card, event_t event){
	/* Lim-Dul's Paladin	|2|B|R	0x2009d3c
	 * Creature - Human Knight 0/3
	 * Trample
	 * At the beginning of your upkeep, you may discard a card. If you don't, sacrifice ~ and draw a card.
	 * Whenever ~ becomes blocked, it gets +6/+3 until end of turn.
	 * Whenever ~ attacks and isn't blocked, it assigns no combat damage this turn and defending player loses 4 life. */
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t this_test;
		char buffer[100] = "Select a card to discard.";
		new_default_test_definition(&this_test, TYPE_ANY, buffer);

		int kill = 1;
		if( hand_count[player] ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected != -1 ){
				discard_card(player, selected);
				kill = 0;
			}
		}
		if( kill ){
			draw_cards(player, 1);
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( is_unblocked(player, card) ){
			lose_life(1-player, 4);
			negate_combat_damage_this_turn(player, card, player, card, 0);
		}
		else{
			pump_until_eot(player, card, player, card, 6, 3);
		}
	}
	return 0;
}

int card_lim_dul_vault(int player, int card, event_t event){
	/* CARD_ID_LIM_DULS_VAULT	2313
	Lim-Dul's Vault	|U|B
	Instant
	Look at the top five cards of your library. As many times as you choose, you may pay 1 life, put those cards on the bottom of your library in any order,
	then look at the top five cards of your library. Then shuffle your library and put the last cards you looked at this way on top of it in any order. */

	if( event == EVENT_RESOLVE_SPELL ){
		int *deck = deck_ptr[player];
		int max = 5;
		while( max > 0 && deck[max-1] == -1 ){
				max--;
		}
		if( max > 0 ){
			if( player == AI ){
				rearrange_top_x(player, player, max);
			}
			else{
				while( 1 ){
						show_deck( player, deck_ptr[player], max, "Here are the top 5 cards of your library", 0, str_Done );
						int choice = 0;
						if( can_pay_life(player, 1) ){
							choice = do_dialog(player, player, card, -1, -1, " Rearrange\n Pay 1 life and continue", 0);
						}
						if(choice == 0){
							rearrange_top_x(player, player, max);
							break;
						}
						else{
							lose_life(player, 1);
							int i;
							for(i = 0; i < max; i++){
								deck[count_deck(player)] = deck[0];
								remove_card_from_deck(player, 0);
							}
						}
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_lodestone_bauble(int player, int card, event_t event){
	/*
	Lodestone Bauble	|0	0x200f511
	Artifact
	|1, |T, Sacrifice ~: Put up to four target basic land cards from a player's graveyard on top of his or her library in any order.
		That player draws a card at the beginning of the next turn's upkeep.
	*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select target basic land card.");
	test.subtype = SUBTYPE_BASIC;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.illegal_abilities = 0;
	td.preferred_controller = count_subtype(player, TYPE_LAND, -1) >= 6 ? 1-player : player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL) ){
			if( (new_special_count_grave(player, &test) >= 0) && ! graveyard_has_shroud(player) ){
				return 1;
			}
			if( (new_special_count_grave(1-player, &test) >=0) && ! graveyard_has_shroud(1-player) ){
				return 1;
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( (new_special_count_grave(player, &test) >= 0) && ! graveyard_has_shroud(player) ){
			if( (new_special_count_grave(1-player, &test) >=0) && ! graveyard_has_shroud(1-player) ){
				new_pick_target(&td, "Select target graveyard.", 0, 1 | GS_LITERAL_PROMPT);
			}
		}
		if( spell_fizzled != 1 ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(1)) ){
				select_multiple_cards_from_graveyard(player, instance->targets[0].player, 0, AI_FIRST_FOUND, &test, 4, &instance->targets[1]);
				if( spell_fizzled != 1 ){
					add_state(player, card, STATE_TAPPED);
					tapped_for_mana_color = -1;
					kill_card(player, card, KILL_SACRIFICE);
				}
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		int i, num_validated = 0, num_targets = 0;
		for (i = 1; i <= 4; ++i){
			if (instance->targets[i].player != -1){
				++num_targets;
				int selected = validate_target_from_grave(player, card, instance->targets[0].player, i);
				if (selected != -1){
					from_graveyard_to_deck(instance->targets[0].player, selected, 1);
					++num_validated;
				}
			}
		}
		if (num_validated > 1){
			rearrange_top_x(player, instance->targets[0].player, num_validated);
		}
		if (num_validated == 0 && num_targets > 0){
			spell_fizzled = 1;
		}
		else{
			int result = cantrip(player, card, 1);
			card_instance_t *leg = get_card_instance(player, result);
			leg->targets[1].player = instance->targets[0].player;
		}
	}

	return 0;
}

int card_lord_of_tresserhorn(int player, int card, event_t event){
	/* CARD_ID_LORD_OF_TRESSERHORN	2315
	Lord of Tresserhorn	|1|U|B|R
	Legendary Creature - Zombie 10/4
	When ~ enters the battlefield, you lose 2 life, you sacrifice two creatures, and target opponent draws two cards.
	|B: Regenerate ~. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice");
		test.qty = 2;

		int kill_me = 1;
		if( new_can_sacrifice(player, card, player, &test) ){
			new_sacrifice(player, card, player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		    lose_life(player, 2);
		    draw_cards(1-player, 2);
			kill_me = 0;

	    }
		if( kill_me ){
			kill_card(player, card, KILL_SACRIFICE);
			lose_life(player, 2);
		    draw_cards(1-player, 2);
		}
	}
	return card_drudge_skeletons(player, card, event);
}

int card_misfortune(int player, int card, event_t event){
	/* Misfortune	|1|B|R|G
	 * Sorcery
	 * An opponent chooses one -
	 * You put a +1/+1 counter on each creature you control and gain 4 life;
	 * Or you put a -1/-1 counter on each creature that player controls and ~ deals 4 damage to him or her. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.toughness = 2;
		test.toughness_flag = F5_TOUGHNESS_LESSER_THAN_VALUE;

		test_definition_t test2;
		default_test_definition(&test2, TYPE_CREATURE);
		test2.toughness = 1;

		int priority_opp = life[player] + (check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test2)*2);
		int priority_you = life[1-player] - (check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &test)*2);

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_WHO_CHOOSES(1-player),
							"Opp: +1/+1 counters + 4 life", 	1, priority_opp,
							"You: -1/-1 counters + 4 damages", 	1, priority_you);

		if( choice == 1 ){
			manipulate_type(player, card, player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
			gain_life(player, 4);
		}
		else{
			manipulate_type(player, card, 1-player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_M1_M1, 1));
			damage_player(1-player, 4, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int natures_blessing_effect(int player, int card, event_t event){

	if( event == EVENT_ABILITIES && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( affect_me(instance->damage_target_player, instance->damage_target_card) ){
			event_result |= instance->targets[1].card;
		}
	}

	return 0;
}

int card_natures_blessing(int player, int card, event_t event){
	/* CARD_ID_NATURES_BLESSING	2321
	Nature's Blessing	|2|G|W
	Enchantment
	|G|W, Discard a card: Put a +1/+1 counter on target creature or that creature gains banding, first strike, or trample.
	(This effect lasts indefinitely. Any creatures with banding, and up to one without, can attack in a band. Bands are blocked as a group.
	If any creatures with banding a player controls are blocking or being blocked by a creature, that player divides that creature's combat damage,
	not its controller, among any of the creatures it's being blocked by or is blocking.) */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int keyword = 0;
			int ai_choice = 2;
			if( check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_TRAMPLE) ){
				ai_choice = 1;
			}
			if( check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_FIRST_STRIKE) ){
				ai_choice = 0;
			}
			int choice = do_dialog(player, player, card, -1, -1," Add +1/+1 counter\n Give First Strike\n Give Trample\n Give Banding",
									ai_choice);
			if( choice == 0 ){
				add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			}
			else  if( choice == 1 ){
					keyword = KEYWORD_FIRST_STRIKE;
			}
			else  if( choice == 2 ){
					keyword = KEYWORD_TRAMPLE;
			}
			else  if( choice == 3 ){
					keyword = KEYWORD_BANDING;
			}

			if( keyword > 0 ){
				// Search for another legacies of this card attached to the same creature
				int found_p = -1;
				int found_c = -1;
				CYCLE_ALL_CARDS(p, c, 	{
											if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
												card_instance_t *inst = get_card_instance(p, c);
												if( inst->info_slot_fn == natures_blessing_effect ){
													if( inst->damage_target_player == instance->targets[0].player &&
														inst->damage_target_card == instance->targets[0].card &&
														inst->targets[0].player == instance->parent_controller &&
														inst->targets[0].card == instance->parent_card )
													{
														found_p = p;
														found_c = c;
														goto end;
													}
												}
											}
										};
				);
				end:
				if( found_p == -1 ){
					found_p = player;
					found_c = create_targetted_legacy_effect(player, card, &natures_blessing_effect,
															instance->targets[0].player, instance->targets[0].card);
					card_instance_t *tok = get_card_instance(found_p, found_c);
					tok->targets[0].player = instance->parent_controller;
					tok->targets[0].card = instance->parent_card;
					tok->number_of_targets = 1;
				}
				card_instance_t *tok = get_card_instance(found_p, found_c);
				if( tok->targets[1].card < 0 ){
					tok->targets[1].card = 0;
				}
				tok->targets[1].card |= keyword;
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_DISCARD, MANACOST_GW(1, 1), 0, &td, "TARGET_CREATURE");
}

int card_natures_chosen(int player, int card, event_t event){
	/*
	  Nature's Chosen |G
	  Enchantment - Aura
	  Enchant creature you control
	  {0}: Untap enchanted creature. Activate this ability only during your turn and only once each turn.
	  Tap enchanted creature: Untap target artifact, creature, or land. Activate this ability only if enchanted creature is white and
	  is untapped and only once each turn.
	*/

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CLEANUP ){
		instance->targets[1].player = 0;
	}

	if( ! IS_AURA_EVENT(player, card, event) && ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	if( in_play(player, card) && instance->damage_target_player > -1 ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_ARTIFACT|TYPE_CREATURE|TYPE_LAND);
		td1.preferred_controller = player;

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		enum{
			CHOICE_UNTAP_ENCHANTED_CRIT = 1,
			CHOICE_UNTAP_PERMANENT
		};

		if( event == EVENT_CAN_ACTIVATE ){
			int abil1 = (instance->targets[1].player < 0 ||  (instance->targets[1].player > -1 && !(instance->targets[1].player & CHOICE_UNTAP_ENCHANTED_CRIT))) ? 1 : 0;
			if( current_turn == player && abil1 && generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL) ){
				return 1;
			}
			int abil2 = (instance->targets[1].player < 0 || (instance->targets[1].player > -1 && !(instance->targets[1].player & CHOICE_UNTAP_PERMANENT))) ? 1 : 0;
			if( abil2 && ! is_tapped(p, c) && (get_color(p, c) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) &&
				generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td1, NULL)
			  ){
				return 1;
			}
		}
		if( event == EVENT_ACTIVATE ){
			instance->info_slot = instance->number_of_targets = 0;
			int abils[2] = {0, 0};
			int abil1 = (instance->targets[1].player < 0 ||  (instance->targets[1].player > -1 && !(instance->targets[1].player & CHOICE_UNTAP_ENCHANTED_CRIT))) ? 1 : 0;
			if( current_turn == player && abil1 && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL) ){
				abils[0] = 1;
			}
			int abil2 = (instance->targets[1].player < 0 || (instance->targets[1].player > -1 && !(instance->targets[1].player & CHOICE_UNTAP_PERMANENT))) ? 1 : 0;
			if( abil2 && ! is_tapped(p, c) && (get_color(p, c) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) &&
				generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST0, 0, &td1, NULL)
			  ){
				abils[1] = 1;
			}
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Untap enchanted creature", abils[0], is_tapped(p, c) ? 10 : 0,
							"Untap permanent", abils[1], 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
				instance->info_slot = choice;
				if( choice == CHOICE_UNTAP_ENCHANTED_CRIT ){
					if( instance->targets[1].player < 0 ){
						instance->targets[1].player = 0;
					}
					instance->targets[1].player |= CHOICE_UNTAP_ENCHANTED_CRIT;
				}
				if( choice == CHOICE_UNTAP_PERMANENT ){
					if( new_pick_target(&td1, "Select target artifact, creature, or land.", 0, 1 | GS_LITERAL_PROMPT) ){
						tap_card(p, c);
						if( instance->targets[1].player < 0 ){
							instance->targets[1].player = 0;
						}
						instance->targets[1].player |= CHOICE_UNTAP_PERMANENT;
					}
				}
			}
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( instance->info_slot == CHOICE_UNTAP_ENCHANTED_CRIT ){
				untap_card(p, c);
			}
			if( instance->info_slot == CHOICE_UNTAP_PERMANENT && valid_target(&td1) ){
				untap_card(instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return targeted_aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_noble_steeds(int player, int card, event_t event){
	/* CARD_ID_NOBLE_STEEDS	2324
	Noble Steeds	|2|W
	Enchantment
	|1|W: Target creature gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player && card_noble_steeds(player, card, EVENT_CAN_ACTIVATE) ){
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	return vanilla_creature_pumper(player, card, event, MANACOST_XW(1, 1), 0, 0, 0, KEYWORD_FIRST_STRIKE, 0, &td);
}

int card_phantasmal_fiend(int player, int card, event_t event)
{
	/* CARD_ID_PHANTASMAL_FIEND	2326
	Phantasmal Fiend	|3|B
	Creature - Illusion 1/5
	|B: ~ gets +1/-1 until end of turn.
	|1|U: Switch ~'s power and toughness until end of turn. */

  card_instance_t *instance = get_card_instance(player, card);

  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION)
	{
	  // |B: ~ gets +1/-1 until end of turn.
	  // |1|U: Switch ~'s power and toughness until end of turn.
	  enum
	  {
		CHOICE_PUMP = 1,
		CHOICE_SWITCH
	  } choice = DIALOG(player, card, event,
						"+1/-1", 1, 1, DLG_MANA(MANACOST_B(1)),
						"Switch power and toughness", 1, 2, DLG_MANA(MANACOST_XU(1,1)));

	  if (event == EVENT_CAN_ACTIVATE)
		return choice && can_use_activated_abilities(player, card);
	  else if (event == EVENT_RESOLVE_ACTIVATION)
		switch (choice)
		  {
			case CHOICE_PUMP:
			  pump_until_eot_merge_previous_alt(player, card, instance->parent_controller, instance->parent_card, 1,-1, 1);
			  break;

			case CHOICE_SWITCH:
			  alternate_legacy_text(2, player, switch_power_and_toughness_until_eot(player, card, instance->parent_controller, instance->parent_card));
			  break;
		  }
	}

	return 0;
}

int card_phelddagrif(int player, int card, event_t event){
	/* Phelddagrif	|1|G|W|U
	 * Legendary Creature - Phelddagrif 4/4
	 * |G: ~ gains trample until end of turn. Target opponent puts a 1/1 |Sgreen Hippo creature token onto the battlefield.
	 * |W: ~ gains flying until end of turn. Target opponent gains 2 life.
	 * |U: Return ~ to its owner's hand. Target opponent may draw a card. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_TRAMPLE = 1,
		CHOICE_FLYING,
		CHOICE_BOUNCE
	};

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, &td, NULL) ){
			if( has_mana_for_activated_ability(player, card, MANACOST_G(1)) ||
				has_mana_for_activated_ability(player, card, MANACOST_W(1)) ||
				has_mana_for_activated_ability(player, card, MANACOST_U(1))
			  ){
				return 1;
			}
		}
	}

	if( event == EVENT_ACTIVATE){
		int priorities[3] = {	is_attacking(player, card) && current_phase == PHASE_AFTER_BLOCKING && ! is_unblocked(player, card) ? 10 : 1,
								current_phase < PHASE_DECLARE_BLOCKERS ? 10 : 1,
								5
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Gains Trample.", has_mana_for_activated_ability(player, card, MANACOST_G(1)), priorities[0],
							"Gains Flying.", has_mana_for_activated_ability(player, card, MANACOST_W(1)), priorities[1],
							"Gains Bounce.", has_mana_for_activated_ability(player, card, MANACOST_U(1)), priorities[2]);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, 0,
															0,
															(choice == CHOICE_BOUNCE ? 1 : 0),
															(choice == CHOICE_TRAMPLE ? 1 : 0),
															0,
															(choice == CHOICE_FLYING ? 1 : 0))
			){
				instance->info_slot = choice;
				instance->targets[0].player = 1-player;
				instance->targets[0].card = -1;
				instance->number_of_targets = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			if( instance->info_slot == CHOICE_TRAMPLE ){
				alternate_legacy_text(1, player, pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
										                                  0, 0, KEYWORD_TRAMPLE, 0));
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_HIPPO, &token);
				token.t_player = instance->targets[0].player;
				token.pow = token.tou = 1;
				token.color_forced = COLOR_TEST_GREEN;
				generate_token(&token);
			}

			if( instance->info_slot == CHOICE_FLYING ){
				alternate_legacy_text(2, player, pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
										                                  0, 0, KEYWORD_FLYING, 0));
				gain_life(instance->targets[0].player, 2);
			}

			if( instance->info_slot == CHOICE_BOUNCE ){
				draw_some_cards_if_you_want(instance->parent_controller, instance->parent_card, instance->targets[0].player, 1);
				if( in_play(instance->parent_controller, instance->parent_card) ){
					bounce_permanent(instance->parent_controller, instance->parent_card);
				}
			}
		}
	}

	return 0;
}

int card_phyrexian_boon(int player, int card, event_t event)
{
  /* Phyrexian Boon	|2|B
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature gets +2/+1 as long as it's |Sblack. Otherwise, it gets -1/-2. */

  if (event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_SHOULD_AI_PLAY)
	{
	  card_instance_t* instance;
	  if (!(instance = in_play(player, card))
		  || instance->damage_target_player < 0
		  || (event != EVENT_SHOULD_AI_PLAY && !affect_me(instance->damage_target_player, instance->damage_target_card)))
		return 0;

	  int black = get_color(instance->damage_target_player, instance->damage_target_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	  switch (event)
		{
		  case EVENT_SHOULD_AI_PLAY:
			ai_modifier += (!black == !(instance->damage_target_player == AI)) ? 24 : -24;
			break;

		  case EVENT_POWER:
			event_result += black ? 2 : -1;
			break;

		  case EVENT_TOUGHNESS:
			event_result += black ? 1 : -2;
			break;

		  default:
			break;
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

  return vanilla_aura(player, card, event, ANYBODY);
}

int card_phyrexian_devourer(int player, int card, event_t event){

	/* Phyrexian Devourer	|6
	 * Artifact Creature - Construct 1/1
	 * When ~'s power is 7 or greater, sacrifice it.
	 * Exile the top card of your library: Put X +1/+1 counters on ~, where X is the exiled card's converted mana cost. */

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) && get_power(player, card) >= 7 ){
		kill_card(player, card, KILL_SACRIFICE);
	}

	if( event == EVENT_CAN_ACTIVATE && CAN_ACTIVATE0(player, card) && deck_ptr[player][0] != -1 ){
		return 1;
	}

	if( event == EVENT_ACTIVATE){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int *deck = deck_ptr[player];
			int amount = get_cmc_by_id(cards_data[deck[0]].id);

			show_deck( player, deck, 1, "You will remove this card", 0, str_Done );

			rfg_top_card_of_deck(player);
			instance->info_slot = amount;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int amount = instance->info_slot;
		if( amount > 0 ){
			add_1_1_counters(player, card, instance->parent_controller, instance->parent_card, amount);
		}
	}

	return 0;
}

int card_phyrexian_war_beast(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_WAR_BEAST	2332
	Phyrexian War Beast	|3
	Artifact Creature - Beast 3/4
	When ~ leaves the battlefield, sacrifice a land and ~ deals 1 damage to you. */

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		impose_sacrifice(player, card, player, 1, TYPE_LAND, 0, 0, 0, 0, 0, 0, 0, -1, 0);
		damage_player(player, 1, player, card);
	}

	return 0;
}

int card_pillage(int player, int card, event_t event){
	/*
	  Pillage |1|R|R
	  Sorcery
	  Destroy target artifact or land. It can't be regenerated.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_LAND);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target target artifact or land.", 1, NULL);
}

int card_primitive_justice(int player, int card, event_t event){
	/* CARD_ID_PRIMITIVE_JUSTICE	2333
	Primitive Justice	|1|R
	Sorcery
	As an additional cost to cast ~, you may pay |1|R and/or |1|G any number of times.
	Destroy target artifact. For each additional |1|R you paid, destroy another target artifact.
	For each additional |1|G you paid, destroy another target artifact, and you gain 1 life. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_ARTIFACT")  ){
			state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
			int trgs = 1;
			while( can_target(&td) && (has_mana_multi(player, MANACOST_XR(1, 1)) || has_mana_multi(player, MANACOST_XG(1, 1))) ){
					int choice = 0;
					if( has_mana_multi(player, MANACOST_XR(1, 1)) || has_mana_multi(player, MANACOST_XG(1, 1)) ){
							choice = do_dialog(player, player, card, -1, -1, " Continue (pay 1R)\n  Continue (pay 1G)\n Stop", 1);
					}

					if( choice == 0 ){
						charge_mana_multi(player, MANACOST_XR(1, 1));
						if( spell_fizzled != 1 && new_pick_target(&td, "TARGET_ARTIFACT", trgs, 0) ){
							state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
							trgs++;
						}
						else{
							break;
						}
					}
					else if( choice == 1 ){
							charge_mana_multi(player, MANACOST_XG(1, 1));
							if( spell_fizzled != 1 && new_pick_target(&td, "TARGET_ARTIFACT", trgs, 0) ){
								state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
								instance->info_slot |= (1<<trgs);
								trgs++;
							}
							else{
								break;
							}
					}
					else{
						break;
					}
			}
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
				if( instance->info_slot & (1<<i) ){
					gain_life(player, 1);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_pyrokinesis(int player, int card, event_t event){
	/* CARD_ID_PYROKINESIS	2334
	Pyrokinesis	|4|R|R
	Instant
	You may exile a |Sred card from your hand rather than pay ~'s mana cost.
	~ deals 4 damage divided as you choose among any number of target creatures. */

	al_pitchspell(player, card, event, COLOR_RED, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		card_instance_t* instance = get_card_instance(player, card);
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
			else if( check_special_flags2(player, card, SF2_QUICKSILVER_DRAGON) ){
					td1.zone = TARGET_ZONE_IN_PLAY;
					td1.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td1.allow_cancel = 0;
			td1.who_chooses = attacking_card_controller;
		}

		get_card_instance(player, card)->number_of_targets = 0;
		int x;
		for(x = 0; x < 4; x++){
			new_pick_target(&td1, "TARGET_CREATURE", x, 1);
		}
		if( spell_fizzled != 1 && ! casting_al_pitchspell(player, card, event, COLOR_RED, 0) ){
			spell_fizzled = 1;
		}

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		divide_damage(player, card, &td1);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_reinforcements(int player, int card, event_t event){
	/* CARD_ID_REINFORCEMENTS	2335
	Reinforcements	|W
	Instant
	Put up to three target creature cards from your graveyard on top of your library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select up to 3 creature cards.");

	card_instance_t* instance = get_card_instance(player, card);

	if (event == EVENT_CAN_CAST){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
	}
	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		if (count_graveyard_by_type(player, TYPE_CREATURE) <= 0 || graveyard_has_shroud(player)){
			ai_modifier -= 48;
		}
		select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &this_test, 3, &instance->targets[0]);
	}

	if (event == EVENT_RESOLVE_SPELL){
		int i, num_validated = 0;
		for (i = 0; i < 3; ++i){
			int selected = validate_target_from_grave(player, card, player, i);
			if (selected != -1){
				from_graveyard_to_deck(player, selected, 1);
				++num_validated;
			}
		}
		if (num_validated > 1){
			rearrange_top_x(player, player, num_validated);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_reprisal(int player, int card, event_t event){

	/* Reprisal	|1|W
	 * Instant
	 * Destroy target creature with power 4 or greater. It can't be regenerated. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.power_requirement = 4 | TARGET_PT_GREATER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td1, "Select target creature with power 4 or greater.",
						1, NULL);
}

int card_ritual_of_the_machine(int player, int card, event_t event){
	/* CARD_ID_RITUAL_OF_THE_MACHINE	2337
	Ritual of the Machine	|2|B|B
	Sorcery
	As an additional cost to cast ~, sacrifice a creature.
	Gain control of target nonartifact, non|Sblack creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	td1.illegal_type = TYPE_ARTIFACT;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_SAC_CREATURE_AS_COST | GS_LITERAL_PROMPT,
						&td1, get_sleighted_color_text(player, card, "Select target nonartifact, non%s creature.", COLOR_BLACK),
						1, NULL);
}

int card_rogue_skycaptain(int player, int card, event_t event){
	/* CARD_ID_ROGUE_SKYCAPTAIN	2338
	Rogue Skycaptain	|2|R
	Creature - Human Rogue Mercenary 3/4
	Flying
	At the beginning of your upkeep, put a wage counter on ~. You may pay |2 for each wage counter on it.
	If you don't, remove all wage counters from ~ and an opponent gains control of it. */

	if( current_turn == player && !(is_humiliated(player, card, AL_TRIG)) && trigger_condition == TRIGGER_UPKEEP && affect_me(player, card)
	    && reason_for_trigger_controller == player){
		int count = count_upkeeps(player);
		if(event == EVENT_TRIGGER && count > 0){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				int swap = 0;
				while( count > 0 ){
						add_counter(player, card, player, card, COUNTER_WAGE);
						swap = 1;
						int amount = 2*count_counters(player, card, COUNTER_WAGE);
						if( has_mana(player, COLOR_COLORLESS, amount) ){
							int choice = do_dialog(player, player, card, -1, -1, " Pay Skycaptain's wager\n Pass", 0);
							if( choice == 0 ){
								charge_mana(player, COLOR_COLORLESS, amount);
								if( spell_fizzled != 1 ){
									swap = 0;
								}
							}
						}
						if( swap == 1 ){
							break;
						}
						count--;
				}
				if( swap == 1 ){
					remove_all_counters(player, card, player, card, COUNTER_WAGE);
					give_control(player, card, player, card);
				}
		}
	}

	return 0;
}

int effect_scars_of_the_veteran(int player, int card, event_t event){

	if( event == EVENT_PREVENT_DAMAGE ){
		card_instance_t* instance = get_card_instance(player, card);
		if( instance->counter_toughness <= 0 ){
			return 0;
		}
		card_instance_t* damage = get_card_instance(affected_card_controller, affected_card);
		if( damage_card == damage->internal_card_id && damage->damage_target_player == instance->damage_target_player &&
			damage->damage_target_card == instance->damage_target_card &&
			damage->info_slot > 0
		  ){
			int prevention = CLAMP(instance->counter_toughness, 0, damage->info_slot);
			prevent_damage(affected_card_controller, affected_card, prevention);
			instance->counter_toughness -= prevention;
		}
	}

	if( eot_trigger(player, card, event) ){
		card_instance_t* instance = get_card_instance(player, card);
		int counters = instance->targets[1].card - instance->counter_toughness;
		if( counters > 0 && instance->damage_target_card >= 0 && is_what(instance->damage_target_player, instance->damage_target_card, TYPE_CREATURE) ){
			add_counters(player, card, instance->damage_target_player, instance->damage_target_card, COUNTER_P0_P1, counters);
		}
		kill_card(player, card, KILL_EXILE);
	}

  return 0;
}


int card_scars_of_the_veteran(int player, int card, event_t event){
	/* Scars of the Veteran	|4|W	0x2002f23
	 * Instant
	 * You may exile a |Swhite card from your hand rather than pay this spell's mana cost.
	 * Prevent the next 7 damage that would be dealt to any target this turn.
	   If it's a creature, put a +0/+1 counter on it for each 1 damage prevented this way at the beginning of the next end step. */
	al_pitchspell(player, card, event, COLOR_WHITE, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_ANY", 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->number_of_targets = 0;
		if( casting_al_pitchspell(player, card, event, COLOR_WHITE, 0) ){
			return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_ANY", 1, NULL);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			int leg = create_targetted_legacy_effect(player, card, &effect_scars_of_the_veteran,
													instance->targets[0].player, instance->targets[0].card);
			card_instance_t *tok = get_card_instance(player, leg);
			tok->targets[1].card = tok->counter_toughness = 7;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_sheltered_valley(int player, int card, event_t event){

	/* Sheltered Valley	""
	 * Land
	 * If ~ would enter the battlefield, instead sacrifice each other permanent named ~ you control, then put ~ onto the battlefield.
	 * At the beginning of your upkeep, if you control three or fewer lands, you gain 1 life.
	 * |T: Add |1 to your mana pool. */

	if( event == EVENT_RESOLVE_SPELL && !(is_humiliated(player, card, AL_TRIG)) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.id = get_id(player, card);
		this_test.not_me = 1;
		new_manipulate_all(player, card, player, &this_test, ACT_KILL_SACRIFICE);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && !(is_humiliated(player, card, AL_TRIG)) ){
		if( count_subtype(player, TYPE_LAND, -1) <= 3 ){
			gain_life(player, 1);
		}
	}

	return mana_producer(player, card, event);
}

int card_shield_sphere(int player, int card, event_t event){

	/* Shield Sphere	|0
	 * Artifact Creature - Wall 0/6
	 * Defender
	 * Whenever ~ blocks, put a -0/-1 counter on it. */

	if( current_turn == 1-player && !(is_humiliated(player, card, AL_TRIG)) && blocking(player, card, event) ){
		add_counter(player, card, player, card, COUNTER_M0_M1);
	}

	return 0;
}

int card_sol_grail(int player, int card, event_t event){
	/* CARD_ID_SOL_GRAIL	2347
	Sol Grail	|3
	Artifact
	As ~ enters the battlefield, choose a color.
	|T: Add one mana of the chosen color to your mana pool. */

	if( event == EVENT_RESOLVE_SPELL ){
		int ai_choice = 0;
		if( player == AI ){
			ai_choice = get_deck_color(player, player);
		}
		card_instance_t *instance = get_card_instance( player, card );
		instance->info_slot = 1<<choose_a_color(player, ai_choice);
	}

	return mana_producer(player, card, event);
}

int card_soldevi_digger(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_DIGGER	2349
	Soldevi Digger	|2
	Artifact
	|2: Put the top card of your graveyard on the bottom of your library. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int top_grave = count_graveyard(player)-1;
		deck_ptr[player][count_deck(player)] = get_grave(player)[top_grave];
		remove_card_from_grave(player, top_grave);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
}

int card_soldevi_excavations(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_EXCAVATIONS	2350
	Soldevi Excavations	""
	Land
	If ~ would enter the battlefield, sacrifice an untapped |H2Island instead. If you do, put ~ onto the battlefield. If you don't, put it into its owner's graveyard.
	|T: Add |C|U to your mana pool.
	|1, |T: Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

	al_lands(player, card, event, SUBTYPE_ISLAND, TARGET_STATE_TAPPED);

	if(event == EVENT_COUNT_MANA){
		if (affect_me(player, card) && mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available(player, COLOR_COLORLESS, 1);
			declare_mana_available(player, COLOR_BLUE, 1);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	if (event == EVENT_ACTIVATE){
		if( (is_humiliated(player, card, AL_TRIG)) ){
			return mana_producer(player, card, event);
		}
		int choice = 0;
		if (!paying_mana() && has_mana_for_activated_ability(player, card, MANACOST_X(3))){
			choice = do_dialog(player, player, card, -1, -1, " Add 1U\n Scry 1 \n Cancel", 0);
		}

		card_instance_t* instance = get_card_instance(player, card);
		instance->info_slot = choice;

		if( choice == 0 ){
			produce_mana_tapped2(player, card, COLOR_COLORLESS, 1, COLOR_BLUE, 1);
		}
		else if (choice == 1){
				add_state(player, card, STATE_TAPPED);
				if (!charge_mana_for_activated_ability(player, card, MANACOST_X(1))){
					untap_card_no_event(player, card);
				}
				tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->info_slot == 1){
			scry(player, 1);
		}
	}

	return 0;
}

int card_soldier_of_fortune(int player, int card, event_t event){
	/* CARD_ID_SOLDIER_OF_FORTUNE	2355
	Soldier of Fortune	|R
	Creature - Human Mercenary 1/1
	|R, |T: Target player shuffles his or her library. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			shuffle(instance->targets[0].player);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_PLAYER");
}

static int spiny_starfish_legacy(int player, int card, event_t event){
	if( eot_trigger(player, card, event) ){
		card_instance_t *instance = get_card_instance(player, card);

		token_generation_t token;
		default_token_definition(instance->targets[0].player, instance->targets[0].card, CARD_ID_STARFISH, &token);
		token.pow = 0;
		token.tou = 1;
		token.qty = instance->targets[1].player;
		token.color_forced = COLOR_TEST_BLUE;
		generate_token(&token);

		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

void spiny_starfish_splitting_ability(int player, int card)
{
  int found_p = -1;
  int found_c = -1;
  CYCLE_ALL_CARDS(p, c, {
    if (in_play(p, c) && is_what(p, c, TYPE_EFFECT))
    {
      card_instance_t *inst = get_card_instance(p, c);
      if (inst->info_slot_fn == spiny_starfish_legacy)
      {
        if (inst->targets[0].player == player && inst->targets[0].card == card)
        {
          found_p = p;
          found_c = c;
          goto end;
        }
      }
    }
  };);
end:
  if (found_p == -1)
  {
    found_p = player;
    found_c = create_legacy_effect(player, card, &spiny_starfish_legacy);
    card_instance_t *tok = get_card_instance(found_p, found_c);
    tok->targets[0].player = player;
    tok->targets[0].card = card;
    tok->number_of_targets = 1;
  }
  card_instance_t *tok = get_card_instance(found_p, found_c);
  if (tok->targets[1].player < 0)
  {
    tok->targets[1].player = 0;
  }
  tok->targets[1].player++;
}

int card_spiny_starfish(int player, int card, event_t event){
	/* Spiny Starfish	|2|U
	 * Creature - Starfish 0/1
	 * |U: Regenerate ~.
	 * At the beginning of each end step, if ~ regenerated this turn, put a 0/1 |Sblue Starfish creature token onto
	 * 		the battlefield for each time it regenerated this turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( can_regenerate(instance->parent_controller, instance->parent_card) ){
			regenerate_target(instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_REGENERATION, MANACOST_U(1), 0, NULL, NULL);
}

int card_splinter_token(int player, int card, event_t event)
{
	/*
	Cumulative upkeep |G.
	When Splinter leaves the battlefield, it deals 1 damage to you and each creature you control.
	*/
	cumulative_upkeep(player, card, event, MANACOST_G(1));

	card_instance_t* instance;
	leaves_play(player, card, event, 1, 1);
	if(event == EVENT_LEAVES_PLAY_ABILITY && (instance = get_card_instance(player, card)) &&
		instance->damage_source_player >= 0 && instance->damage_source_card >= 0 &&
		in_play(instance->damage_source_player, instance->damage_source_card))
	{
		new_damage_all(player, card, instance->damage_source_player, 1, NDA_PLAYER_TOO, NULL);
	}
	return 0;
}

int card_splintering_wind(int player, int card, event_t event)
{
  /* Splintering Wind	|2|G|G
   * Enchantment
   * |2|G: ~ deals 1 damage to target creature. Put a 1/1 |Sgreen Splinter creature token onto the battlefield.
   * It has flying and "Cumulative upkeep |G." When it leaves the battlefield, it deals 1 damage to you and each creature you control. */

	if( !IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		damage_target0(player, card, 1);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPLINTER_TOKEN, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_GREEN;
		token.key_plus = KEYWORD_FLYING;
		token.action = TOKEN_ACTION_DONT_COPY_TOKEN_SOURCE;
		generate_token(&token);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(2,1), 0, &td, "TARGET_CREATURE");
}

int card_surge_of_strength(int player, int card, event_t event){
	/* CARD_ID_SURGE_OF_STRENGTH	2363
	Surge of Strength	|R|G
	Instant
	As an additional cost to cast ~, discard a |Sred or |Sgreen card.
	Target creature gains trample and gets +X/+0 until end of turn, where X is that creature's converted mana cost. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	char msg[100] = "Select a green or red card.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ANY, msg);
	this_test.color = COLOR_TEST_GREEN | COLOR_TEST_RED;
	this_test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST &&  generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) ){
		return check_battlefield_for_special_card(player, card, player, 0, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_CREATURE") ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected != -1 ){
				discard_card(player, selected);
			}
			else{
				spell_fizzled = 1;
			}
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int cmc = get_cmc(instance->targets[0].player, instance->targets[0].card);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, cmc, 0, KEYWORD_TRAMPLE, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ali_from_cairo(int player, int card, event_t event);
int card_sustaining_spirit(int player, int card, event_t event)
{
  /* Sustaining Spirit	|1|W
   * Creature - Angel Spirit 0/3
   * Cumulative upkeep |1|W
   * Damage that would reduce your life total to less than 1 reduces it to 1 instead. */

  cumulative_upkeep(player, card, event, MANACOST_XW(1,1));

  return card_ali_from_cairo(player, card, event);
}

int card_swamp_mosquito(int player, int card, event_t event){
	/* CARD_ID_SWAMP_MOSQUITO	2365
	Swamp Mosquito	|1|B
	Creature - Insect 0/1
	Flying
	Whenever ~ attacks and isn't blocked, defending player gets a poison counter. (A player with ten or more poison counters loses the game.) */

	if( event == EVENT_DECLARE_BLOCKERS ){
		if( is_unblocked(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
			poison(1-player, 1);
		}
	}
	return 0;
}

int card_taste_of_paradise(int player, int card, event_t event){
	/* CARD_ID_TASTE_OF_PARADISE	2367
	Taste of Paradise	|3|G
	Sorcery
	As an additional cost to cast ~, you may pay |1|G any number of times.
	You gain 3 life plus an additional 3 life for each additional |1|G you paid. */

	multikicker(player, card, event, MANACOST_XG(1, 1));

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		gain_life(player, (instance->info_slot+1)*3);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_thawing_glaciers(int player, int card, event_t event){
	/* Thawing Glaciers	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |1, |T: Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle your library.
			Return ~ to its owner's hand at the beginning of the next cleanup step. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (50-count_subtype(player, TYPE_LAND, -1)*5);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);

	if( get_card_instance(player, card)->info_slot == 66 && eot_trigger(player, card, event) ){
		bounce_permanent(player, card);
	}

	if( ! IS_GAA_EVENT(event) ){
		if( mana_colors_added[player] > 0 )
			return mana_producer(player, card, event);
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE && mana_colors_added[player] )
		return mana_producer(player, card, event);

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_ABILITY
	};

	if( event == EVENT_ACTIVATE ){
		if( mana_colors_added[player] ){
			int choice = CHOICE_MANA;
			if( ! paying_mana() &&
				generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) )
			{
				choice = CHOICE_ABILITY;
			}
			instance->info_slot = choice;
			if( choice == CHOICE_ABILITY && ! IS_AI(player) ){
				int ab2 = (50-count_subtype(player, TYPE_LAND, -1)*5);
				choice = DIALOG(player, card, event, DLG_RANDOM,
								"Get mana", 1, 1,
								"Use Ability", 1, ab2);
				if( ! choice ){
					spell_fizzled = 1;
					return 0;
				}
			}
			if( choice == CHOICE_MANA ){
				mana_producer(player, card, event);
			}
			if( choice == CHOICE_ABILITY ){
				generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
			}
		}
		else{
			ai_modifier += (50-count_subtype(player, TYPE_LAND, -1)*5);
			instance->info_slot = CHOICE_ABILITY;
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_ABILITY ){
			get_card_instance(instance->parent_controller, instance->parent_card)->info_slot = 66;
			tutor_basic_land(player, 1, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
}

static int can_rfg_top_n_cards_of_deck(int player, int card, int number_of_age_counters)
{
  return count_deck(player) >= number_of_age_counters;
}
static int rfg_top_n_cards_of_deck_thunk(int player, int card, int number_of_age_counters)
{
  rfg_top_n_cards_of_deck(player, number_of_age_counters);
  return 1;
}
int card_thought_lash(int player, int card, event_t event)
{
	/* Cumulative upkeep-Exile the top card of your library.
	 * When a player doesn't pay ~'s cumulative upkeep, that player exiles all cards from his or her library.
	 * Exile the top card of your library: Prevent the next 1 damage that would be dealt to you this turn. */

	if( cumulative_upkeep_general(player, card, event, can_rfg_top_n_cards_of_deck, rfg_top_n_cards_of_deck_thunk) ){
		rfg_whole_library(player);
	}

	if( !IS_ACTIVATING(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;
	td.special = TARGET_SPECIAL_DAMAGE_PLAYER;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( deck_ptr[player][0] != -1 ){
			return generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET | GAA_LITERAL_PROMPT,
									MANACOST0, 0, &td, "Select target damage card attached to you");
		if( spell_fizzled != 1 ){
			rfg_top_card_of_deck(player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	return 0;
}

int card_tornado(int player, int card, event_t event)
{
	/* Tornado	|4|G
	 * Enchantment
	 * Cumulative upkeep |G
	 * |2|G, Pay 3 life for each velocity counter on ~: Destroy target permanent and put a velocity counter on ~.
	 * 		Activate this ability only once each turn. */

	cumulative_upkeep(player, card, event, MANACOST_G(1));

	if( !IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
		card_instance_t* instance = get_card_instance(player, card);
		kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		add_counter(player, card, instance->parent_controller, instance->parent_card, COUNTER_VELOCITY);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_ONCE_PER_TURN, MANACOST_XG(2,1),
									3 * count_counters(player, card, COUNTER_VELOCITY), &td, "TARGET_PERMANENT");
}

int card_unlikely_alliance(int player, int card, event_t event){
	/*
	Unlikely Alliance |1|W
	Enchantment, 1W
	{1}{W}: Target nonattacking, nonblocking creature gets +0/+2 until end of turn.
	*/
	if( !IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_IN_COMBAT;

	return vanilla_creature_pumper(player, card, event, MANACOST_XW(1, 1), 0, 0, 2, 0, 0, &td);
}

static int rtrue(int player, int card, int number_of_age_counters)
{
  return 1;
}

static int generate_survivors(int player, int card, int number_of_age_counters)
{
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_SURVIVOR, &token);
	token.t_player = 1-player;
	token.pow = token.tou = 1;
	token.color_forced = COLOR_TEST_RED;
	token.qty = number_of_age_counters;
	generate_token(&token);
	return 1;
}

int card_varchilds_war_riders(int player, int card, event_t event)
{
  /* Varchild's War-Riders	|1|R
   * Creature - Human Warrior 3/4
   * Cumulative upkeep-Put a 1/1 |Sred Survivor creature token onto the battlefield under an opponent's control.
   * Trample; rampage 1 */

  cumulative_upkeep_general(player, card, event, rtrue, generate_survivors);

  rampage(player, card, event, 1);

  return 0;
}

static const char* whip_vine_is_blocking_him(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(targeting_card, card))
	return NULL;
  else
	return "must be blocked by Whip Vine";
}


int card_whip_vine(int player, int card, event_t event){
  /* Whip Vine |2|G
   * Creature — Plant Wall 1/4
   * Defender; reach (This creature can block creatures with flying.)
   * You may choose not to untap Whip Vine during your untap step.
   * {T}: Tap target creature with flying blocked by Whip Vine. That creature doesn't untap during its controller's untap step for
   * 	as long as Whip Vine remains tapped. */

	choose_to_untap(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;
	td.required_abilities = KEYWORD_FLYING;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(whip_vine_is_blocking_him);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			does_not_untap_until_im_tapped(instance->parent_controller, instance->parent_card,
											instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0,
									&td, "Select target creature with flying blocked by Whip Vine.");
}

int card_wild_aesthir(int player, int card, event_t event)
{
  // 0x1202070

  /* Wild Aesthir	|2|W
   * Creature - Bird 1/1
   * Flying, first strike
   * |W|W: ~ gets +2/+0 until end of turn. Activate this ability only once each turn. */

#define GAA(event)	generic_activated_ability(player, card, (event), GAA_ONCE_PER_TURN, MANACOST_W(2), 0, NULL, NULL)

  if (event == EVENT_POW_BOOST && GAA(EVENT_CAN_ACTIVATE))
	return 2;

  if (!IS_GAA_EVENT(event))
	return 0;

  if (event == EVENT_RESOLVE_ACTIVATION)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int p = instance->parent_controller, c = instance->parent_card;
	  if (in_play(p, c))
		pump_until_eot(p, c, p, c, 2,0);
	}

  return GAA(event);
#undef GAA
}

int card_whirling_catapult(int player, int card, event_t event){
	/*
	Whirling Catapult |4
	Artifact
	{2}, Exile the top two cards of your library: ~ deals 1 damage to each creature with flying and each player.
	*/
	if( event == EVENT_CAN_ACTIVATE && count_deck(player) > 1 ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		charge_mana_for_activated_ability(player, card, MANACOST_X(2));
		if( spell_fizzled != 1 ){
			rfg_top_card_of_deck(player);
			rfg_top_card_of_deck(player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		card_instance_t *instance = get_card_instance( player, card );
		new_damage_all(instance->parent_controller, instance->parent_card, 2, 1, NDA_PLAYER_TOO, &this_test);
	}

	return 0;
}

int card_yavimaya_ancients(int player, int card, event_t event){
	/*CARD_ID_YAVIMAYA_ANCIENTS	2384
	Yavimaya Ancients	|3|G|G
	Creature - Treefolk 2/7
	|G: ~ gets +1/-2 until end of turn.*/

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_G(1), 1, -2);
}


int card_yavimaya_ants(int player, int card, event_t event){

	/* Yavimaya Ants	|2|G|G
	 * Creature - Insect 5/1
	 * Trample, haste
	 * Cumulative upkeep |G|G */

	haste(player, card, event);

	cumulative_upkeep(player, card, event, MANACOST_G(2));

	return 0;
}

int card_agent_of_stromgald(int player, int card, event_t event){
	/* CARD_ID_AGENT_OF_STROMGALD	2254
	Agent of Stromgald	|R
	Creature - Human Knight 1/1
	|R: Add |B. */

	if( event == EVENT_CAN_ACTIVATE && has_mana_for_activated_ability(player, card, MANACOST_R(1)) ){
	   return can_produce_mana(player, card);
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_R(1)) ){
		    produce_mana(player, COLOR_BLACK, 1);
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( can_produce_mana(player, card) && has_mana(player, COLOR_RED, 1) ){
			declare_mana_available(player, COLOR_BLACK |(has_mana(player, COLOR_COLORLESS, 1) ? COLOR_TEST_COLORLESS : COLOR_TEST_0), has_mana(player, COLOR_RED, 1));
			declare_mana_available(player, COLOR_COLORLESS, -has_mana(player, COLOR_RED, 1));
		}
	}

	return 0;
}

int card_astrolabe(int player, int card, event_t event){
	/* CARD_ID_ASTROLABE	2257
	Astrolabe	|3
	Artifact
	|1, |T, Sacrifice ~: Add two mana of any one color. Draw a card at the beginning of the next turn's upkeep. */

  if (event == EVENT_CAN_ACTIVATE){
	  if( can_sacrifice_this_as_cost(player, card) && has_mana_for_activated_ability(player, card, MANACOST_X(1)) ){
		  return mana_producer(player, card, event);
	  }
  }

  if (event == EVENT_ACTIVATE){
	  if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL) ){
		  produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 2);
	  }
  }

   if (event == EVENT_RESOLVE_ACTIVATION){
	   cantrip(player, card, 1);
   }

   if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
	  if( mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
		if( can_sacrifice_this_as_cost(player, card) && has_mana(player, COLOR_ANY, 1) ){
			declare_mana_available_hex(player, COLOR_TEST_ANY_COLORED, 2);
			declare_mana_available(player, COLOR_COLORLESS, -1);
		}
	  }
   }

  return 0;
}

/* CARD_ID_AWESOME_PRESENCE	2258
Awesome Presence	|U
Enchantment - Aura
Enchant creature
Enchanted creature can't be blocked unless defending player pays |3 for each creature they control that's blocking it. */

int card_benthic_explorers(int player, int card, event_t event){// no count mana
	/* CARD_ID_BENTHIC_EXPLORERS	2261
	Benthic Explorers	|3|U
	Creature - Merfolk Scout 2/4
	|T, Untap a tapped land an opponent controls: Add one mana of any type that land could produce. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = td.preferred_controller = 1-player;
	td.required_state = TARGET_STATE_TAPPED;
	td.illegal_abilities = 0;

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
        if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		card_instance_t* instance = get_card_instance(player, card);
		int good = 0;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_LITERAL_PROMPT | GAA_CAN_TARGET, MANACOST0, 0,
										&td, "Select a tapped land an opponent controls.") )
		{
		    untap_card(instance->targets[0].player, instance->targets[0].card);
			good = 1;
		}
		if( good == 1 ){
			int color = get_colors_of_mana_land_could_produce_ignoring_costs(instance->targets[0].player, instance->targets[0].card);
			if (color & COLOR_TEST_ARTIFACT){
				// by analogy with the Mana Flare ruling on restricted-use mana, this shouldn't copy the restrictions
				color &= ~COLOR_TEST_ARTIFACT;
				color |= COLOR_TEST_COLORLESS;
			}
			if (color){
				produce_mana_all_one_color(player, color, 1);
			}
		}
	}

	return 0;
}

int card_burnout(int player, int card, event_t event){
	/* CARD_ID_BURNOUT	2265
	Burnout	|1|R
	Instant
	Counter target instant spell if it's |Sblue.
	Draw a card at the beginning of the next turn's upkeep. */

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td_spell;
  counterspell_target_definition(player, card, &td_spell, TYPE_INSTANT | TYPE_INTERRUPT);

  if (event == EVENT_CAN_CAST){
	  if (counterspell(player, card, event, &td_spell, 0))
		return 99;
  }

  if (event == EVENT_CAST_SPELL && affect_me(player, card)){
	  if (counterspell(player, card, EVENT_CAN_CAST, &td_spell, 0)){
		  return counterspell(player, card, event, &td_spell, 0);
		}
  }

  if (event == EVENT_RESOLVE_SPELL){
	  card_instance_t* inst = get_card_instance(player, card);
	  td_spell.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);

	  if (counterspell_validate(player, card, &td_spell, 0)){
		  real_counter_a_spell(player, card, inst->targets[0].player, inst->targets[0].card);
		  cantrip(player, card, 1);
	  }
	  kill_card(player, card, KILL_DESTROY);
  }

  return 0;
}

int card_casting_of_bones(int player, int card, event_t event){
	/* CARD_ID_CASTING_OF_BONES	2267
	Casting of Bones	|2|B
	Enchantment - Aura
	Enchant creature
	When enchanted creature dies, draw three cards, then discard one of them. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && !(is_humiliated(player, card, AL_TRIG)) ){
		if( attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
			int i;
			int dtt[2][100];
			memset(dtt, 0, sizeof dtt);
			int dtt_count = -1;
			for(i=0;i<3;i++){
				int card_added = draw_a_card(player);
				if( card_added > -1 ){
				   if( in_hand(player, card_added) ){
					  if( dtt_count < 0 ){
						  dtt_count = 0;
						}
					  dtt[0][dtt_count] = get_card_instance(player, card_added)->internal_card_id;
					  dtt[1][dtt_count] = card_added;
					  dtt_count++;
				   }
				}
			}

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");

			while( dtt_count > -1){
				   int selected = select_card_from_zone(player, player, dtt[0], dtt_count, 1, AI_MIN_VALUE, -1, &this_test);
				   if( selected != -1 ){
					  discard_card(player, dtt[1][selected]);
				   }
				   dtt_count--;
				   break;
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return vanilla_aura(player, card, event, player);
}

int can_pay_1_life_thunk(int player, int card, int number_of_age_counters);	// weatherlight.c
int lose_1_life_thunk(int player, int card, int number_of_age_counters);	// weatherlight.c
int card_dystopia(int player, int card, event_t event){
	/* CARD_ID_DYSTOPIA	2273
	Dystopia	|1|B|B
	Enchantment
	Cumulative upkeep-Pay 1 life. (At the beginning of your upkeep, put an age counter on this permanent, then sacrifice it unless you pay its upkeep cost
	 for each age counter on it.)
	At the beginning of each player's upkeep, that player sacrifices a |Sgreen or |Swhite permanent. */

	if( event == EVENT_CAST_SPELL ){
	   if( count_permanents_by_color(1-player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_WHITE)) > 0 ){
		   ai_modifier += count_permanents_by_color(1-player, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_WHITE))*8;
	   }
        else{
			 ai_modifier -= 24;
		}
	}

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		 if( current_turn == player ){
			 cumulative_upkeep_general(player, card, event, can_pay_1_life_thunk, lose_1_life_thunk);
		 }
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT,
									get_sleighted_color_text2(player, card, "Select a %s or %s permanent to sacrifice.", COLOR_GREEN, COLOR_WHITE));
	    test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN|COLOR_TEST_WHITE);

		new_sacrifice(current_turn, card, current_turn, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}

    return global_enchantment(player, card, event);
}

int card_enslaved_scout(int player, int card, event_t event){
	/* CARD_ID_ENSLAVED_SCOUT	2277
	Enslaved Scout	|2|R
	Creature - Goblin Scout 2/2
	|2: ~ gains |H2mountainwalk until end of turn. (It can't be blocked as long as defending player controls |Ha Mountain.) */

	return generic_shade(player, card, event, 0, MANACOST_X(2), 0, 0, get_hacked_walk(player, card, KEYWORD_MOUNTAINWALK), 0);
}

int card_errand_of_duty(int player, int card, event_t event){
	/* CARD_ID_ERRAND_OF_DUTY	2278
	Errand of Duty	|1|W
	Instant
	Create a 1/1 |Swhite Knight creature token with banding. */

	if(event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_KNIGHT, &token);
		token.key_plus = KEYWORD_BANDING;
		token.pow = 1;
		token.tou = 1;
		token.qty = 1;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_fevered_strength(int player, int card, event_t event){
	/* CARD_ID_FEVERED_STRENGTH	2283
	Fevered Strength	|2|B
	Instant
	Target creature gets +2/+0 until end of turn.
	Draw a card at the beginning of the next turn's upkeep. */

	int rval = vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 0, VANILLA_PUMP_DONT_KILL_CARD, 0);
	if (rval && event == EVENT_RESOLVE_SPELL){
		alternate_legacy_text(2, player, cantrip(player, card, 1));
		kill_card(player, card, KILL_DESTROY);
	}
	return rval;
}

int card_floodwater_dam(int player, int card, event_t event){
	/* CARD_ID_FLOODWATER_DAM	2284
	Floodwater Dam	|3
	Artifact
	|X|X|1, |T: Tap X target lands. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( has_mana_for_activated_ability(player, card, MANACOST_X(3)) )
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(-1), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE  ){
		instance->number_of_targets = 0;
		int trgs = 0;
		while( can_target(&td) && has_mana_for_activated_ability(player, card, MANACOST_X((trgs*2)+1)) ){
				if( new_pick_target(&td, "TARGET_LAND", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<trgs; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		if( trgs > 0 ){
			int cost = (trgs*2)+1;
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(cost)) ){
				tap_card(player, card);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				tap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
	}

	return 0;
}

int card_foresight(int player, int card, event_t event){
	/* CARD_ID_FORESIGHT	2286
	Foresight	|1|U
	Sorcery
	Search your library for three cards, exile them, then shuffle your library.
	Draw a card at the beginning of the next turn's upkeep. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		if( IS_AI(player) ){
			if( count_subtype(player, TYPE_LAND, -1) > 4 && count_deck_by_type(player, TYPE_LAND) > 0){
				new_default_test_definition(&test, TYPE_LAND, "Select a card to exile.");
				ai_modifier += 64;
			}
			else{
				 new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
				 ai_modifier += 32;
			}
		}
		else{
			 new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
		}
		test.qty = 3;
	    new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_RFG, 0, AI_MIN_VALUE, &test);

		cantrip(player, card, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int fyndhorn_druid_dies_legacy(int player, int card, event_t event){

  if( event == EVENT_GRAVEYARD_FROM_PLAY && affect_me(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card) ){
	   card_instance_t* inst = get_card_instance(player, card);
	   int p = inst->targets[0].player, c = inst->targets[0].card;
      if( is_this_dying(p, c) && check_for_death_trigger_removal(p, c) ){
		  gain_life(p, 4*(1 + (is_what(p, c, TYPE_CREATURE) ? card_counts[p][CCOUNTS_TEYSA_KARLOV] : 0)));
		  kill_card(player, card, KILL_EXILE);
	  }
  }

  if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
  }

   return 0;
}

int card_fyndhorn_druid(int player, int card, event_t event){
	/* CARD_ID_FYNDHORN_DRUID	2287
	Fyndhorn Druid	|2|G
	Creature - Elf Druid 2/2
	When ~ dies, if it was blocked this turn, you gain 4 life. */

   if( event == EVENT_PHASE_CHANGED && current_phase == PHASE_AFTER_BLOCKING && current_turn == player ){
	  card_instance_t* inst = get_card_instance(player, card);
	  if (inst->state & STATE_ISBLOCKED){
		   int leg = create_legacy_effect(player, card, &fyndhorn_druid_dies_legacy);
		   get_card_instance(player, leg)->targets[0].player = player;
		   get_card_instance(player, leg)->targets[0].card = card;
	  }
   }

   return 0;
}

static void boost_tough_gain_1_life(intptr_t player, intptr_t card, int t_player, int t_card)
{
  card_instance_t *instance = get_card_instance(player, card);

  t_player = instance->damage_target_player;
  t_card = instance->damage_target_card;
  pump_ability_until_eot(player, card, t_player, t_card, 0, 3, 0, 0);
  gain_life(player, 1);
}

int card_gift_of_the_woods(int player, int card, event_t event){
	/* CARD_ID_GIFT_OF_THE_WOODS	2289
	Gift of the Woods	|G
	Enchantment - Aura
	Enchant creature
	Whenever enchanted creature blocks or becomes blocked, it gets +0/+3 until end of turn and you gain 1 life. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( event == EVENT_DECLARE_BLOCKERS && !(is_humiliated(player, card, AL_TRIG)) ){
			if( current_turn == player && is_attacking(p, c) ){
				for_each_creature_blocking_me(p, c, boost_tough_gain_1_life, player, card);
			}
			if( current_turn != player && blocking(p, c, event) ){
				for_each_creature_blocked_by_me(p, c, boost_tough_gain_1_life, player, card);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return vanilla_aura(player, card, event, player);
}

int card_gorilla_berserkers(int player, int card, event_t event){
	/* CARD_ID_GORILLA_BERSERKERS	2290
	Gorilla Berserkers	|3|G|G
	Creature - Ape Berserker 2/3
	Trample; rampage 2 (Whenever this creature becomes blocked, it gets +2/+2 until end of turn for each creature blocking it beyond the first.)
	~ can't be blocked except by three or more creatures. */

	rampage(player, card, event, 2);
	minblockers_3(player, card, event);

	return 0;
}

int card_insidious_bookworms(int player, int card, event_t event){
	/* CARD_ID_INSIDIOUS_BOOKWORMS	2299
	Insidious Bookworms	|B
	Creature - Worm 1/1
	When ~ dies, you may pay |1|B. If you do, target player discards a card at random. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player) && has_mana_multi(player, MANACOST_XB(1, 1))) ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		if( can_target(&td) ){
			if( charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XB(1, 1)) ){
				if( pick_target(&td, "TARGET_PLAYER") ){
					discard(get_card_instance(player, card)->targets[0].player, DISC_RANDOM, player);
				}
			}
		}
	}

	return 0;
}

static const char* not_the_enchanted(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  card_instance_t* kp = get_card_instance(targeting_player, targeting_card);
  if ( !(kp->damage_target_player == player && kp->damage_target_card == card) ){
   return NULL;
  }

   return "can't be this enchanted creature.";
}

int card_kjeldoran_pride(int player, int card, event_t event){
	/* CARD_ID_KJELDORAN_PRIDE	2306
	Kjeldoran Pride	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+2.
	|2|U: Attach ~ to target creature other than enchanted creature. */

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(not_the_enchanted);

		if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE ){
		    return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XU(2, 1), 0,
		                                     &td, "Select another target creature to attach this.");
		}

	    if( event == EVENT_RESOLVE_ACTIVATION ){
		    if( valid_target(&td) ){
			    attach_aura_to_target(player, instance->parent_card, event, instance->targets[0].player, instance->targets[0].card);
		    }
	    }
	}

	if (event == EVENT_CHECK_PUMP)	// will only be sent to this card if it has flash, e.g. for Mageta's Boon
      return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 2, 0, 0);

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return generic_aura(player, card, event, player, 1, 2, 0, 0, 0, 0, 0);
}

int card_krovikan_plague(int player, int card, event_t event){
	/* CARD_ID_KROVIKAN_PLAGUE	2308
	Krovikan Plague	|2|B
	Enchantment - Aura
	Enchant non-Wall creature you control
	When ~ enters the battlefield, draw a card at the beginning of the next turn's upkeep.
	Tap enchanted creature: ~ deals 1 damage to any target. Put a -0/-1 counter on enchanted creature. Activate this ability only if enchanted creature is untapped. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		cantrip(player, card, 1);
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && !is_humiliated(player, card, AL_NM_NL_ACT) ){
		card_instance_t *instance = get_card_instance(player, card);

		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		target_definition_t td1;
		default_target_definition(t_player, t_card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

		if( event == EVENT_CAN_ACTIVATE ){
			if( !is_tapped(t_player, t_card) && can_target(&td1) && CAN_ACTIVATE0(player, card) ){
				return 1;
			}
		}
		if( event == EVENT_ACTIVATE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
				if( !is_tapped(t_player, t_card) && can_target(&td1) ){
					if( pick_target(&td1, "TARGET_ANY") ){
						tap_card(t_player, t_card);
					}
				}
			}
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(player, card, &td1, 0) ){
				damage_target0(instance->targets[0].player, instance->targets[0].card, 1);
				add_counter(player, card, t_player, t_card, COUNTER_M0_M1);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;
	td.required_subtype = SUBTYPE_WALL;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

	return targeted_aura_custom_prompt(player, card, event, &td, "Select target non-Wall creature you control.");
}

/* CARD_ID_MARTYRDOM	2316
Martyrdom	|1|W|W
Instant
Until end of turn, target creature you control gains "|0: The next 1 damage that would be dealt to target creature, planeswalker, or player this turn is dealt
 to this creature instead." Only you may activate this ability. */

int card_mishras_groundbreaker(int player, int card, event_t event){
	/* CARD_ID_MISHRAS_GROUNDBREAKER	2318
	Mishra's Groundbreaker	|4
	Artifact
	|T, Sacrifice ~: Target land becomes a 3/3 artifact creature that's still a land. (This effect lasts indefinitely.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.illegal_type = TYPE_CREATURE;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int landanim = 0;
		land_animation2(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
										0, 3, 3, 0, 0, 0, 0);
		recalculate_all_cards_in_play();
		landanim = 1;
		if( landanim == 1 ){
			turn_into_artifact(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0);
		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME | GAA_LITERAL_PROMPT, MANACOST0, 0,
		                                 &td, "Select target land it becomes a 3/3 artifact creature.");
}

int card_misinformation(int player, int card, event_t event){
	/* CARD_ID_MISINFORMATION	2319
	Misinformation	|B
	Instant
	Put up to three target cards from an opponent's graveyard on top of their library in any order. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ANY, "Select up to 3 cards to put on top off opponent's library.");

	return spell_puts_up_to_x_target_cards_from_graveyard_on_top_of_deck(player, card, event, 1-player, 3, &this_test, 0);
}

int card_mystic_compass(int player, int card, event_t event){
	/* CARD_ID_MYSTIC_COMPASS	2320
	Mystic Compass	|2
	Artifact
	|1, |T: Target land becomes the basic land type of your choice until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
    card_instance_t *inst = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
		    int color = choose_a_land(player, COLOR_BLACK + recorded_rand(player, COLOR_WHITE - COLOR_BLACK + 1));
		    int leg = create_targetted_legacy_effect(player, card, &fx_change_landtype, inst->targets[0].player, inst->targets[0].card);
		    card_instance_t* legacy = get_card_instance(player, leg);
		    legacy->targets[1].player = color;
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td,
	                                  "Select target land it becomes the basic land type of your choice.");
}

int card_natures_wrath(int player, int card, event_t event){
	/* CARD_ID_NATURES_WRATH	2323
	Nature's Wrath	|4|G|G
	Enchantment
	At the beginning of your upkeep, sacrifice ~ unless you pay |G.
	Whenever a player puts |Han Island or |Sblue permanent onto the battlefield, that player sacrifices |Han Island or |Sblue permanent.
	Whenever a player puts |Ha Swamp or |Sblack permanent onto the battlefield, that player sacrifices |Ha Swamp or |Sblack permanent. */

	basic_upkeep(player, card, event, MANACOST_G(1));

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){

		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);
		if( new_make_test_in_play(trigger_cause_controller, trigger_cause, -1, &test) ){
			get_card_instance(player, card)->info_slot = 1;
	        etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
		}

		test_definition_t test2;
		default_test_definition(&test2, TYPE_PERMANENT);
		test2.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
        if( new_make_test_in_play(trigger_cause_controller, trigger_cause, -1, &test2) ){
			get_card_instance(player, card)->info_slot = 2;
			etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test2, player, card);

	    }

		test_definition_t test3;
		default_test_definition(&test3, TYPE_LAND);
		test3.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
		if( new_make_test_in_play(trigger_cause_controller, trigger_cause, -1, &test3) ){
			get_card_instance(player, card)->info_slot = 3;
			etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test3, player, card);
		}

		test_definition_t test4;
		default_test_definition(&test4, TYPE_PERMANENT);
		test4.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
        if( new_make_test_in_play(trigger_cause_controller, trigger_cause, -1, &test4) ){
			get_card_instance(player, card)->info_slot = 4;
			etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test4, player, card);
		}
	}

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *inst = get_card_instance(player, card);
		int p = trigger_cause_controller;

		if( inst->info_slot == 1 || inst->info_slot == 2 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a land to sacrifice.", SUBTYPE_ISLAND));
			test.subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);

			test_definition_t test3;
			new_default_test_definition(&test3, TYPE_PERMANENT, get_sleighted_color_text(player, card, "Select a %s permanent card to sacrifice.", COLOR_BLUE));
			test3.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);

			int choice2 = DIALOG(p, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL,
								 "Sac Island", 	new_can_sacrifice(player, card, p, &test), 5,
								 "Sac Blue permanent", 	new_can_sacrifice(player, card, p, &test3), 5);

			if(	choice2 == 1 ){
				new_sacrifice(p, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test);
			}
			if(	choice2 == 2 ){
				new_sacrifice(p, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test3);
		    }
		}

		if( inst->info_slot == 3 || inst->info_slot == 4 ){
			test_definition_t test2;
			new_default_test_definition(&test2, TYPE_LAND, get_hacked_land_text(player, card, "Select %a land to sacrifice.", SUBTYPE_SWAMP));
			test2.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);

			test_definition_t test4;
			new_default_test_definition(&test4, TYPE_PERMANENT, get_sleighted_color_text(player, card, "Select a %s permanent card to sacrifice.", COLOR_BLACK));
			test4.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

			int choice3 = DIALOG(p, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL,
								  "Sac Swamp", 	new_can_sacrifice(player, card, p, &test2), 5,
								  "Sac Black permanent", new_can_sacrifice(player, card, p, &test4), 5);

			if(	choice3 == 1 ){
				new_sacrifice(p, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test2);
			}
			if(	choice3 == 2 ){
				new_sacrifice(p, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test4);
			}
		}
	}
	return global_enchantment(player, card, event);
}

static int is_land_or_white_permanent(int unused, intptr_t unused2, int player, int card){
	if( (is_what(player, card, TYPE_LAND) && has_subtype(player, card, get_hacked_subtype(player, card, SUBTYPE_PLAINS))) ||
	      get_sleighted_color_test(player, card, COLOR_TEST_WHITE) )
	{
		return 1;
	}
	return 0;
}

int card_omen_of_fire(int player, int card, event_t event){
	/* CARD_ID_OMEN_OF_FIRE	2325
	Omen of Fire	|3|R|R
	Instant
	Return all |H1Islands to their owners' hands. Each player sacrifices |Ha Plains or a |Swhite permanent for each |Swhite permanent they control. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_ISLAND);

		new_manipulate_all(player, card, 2, &this_test, ACT_BOUNCE);

		test_definition_t this_test2;
		default_test_definition(&this_test2, TYPE_PERMANENT);
		this_test2.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		int result = 0;
		APNAP(p, {
					result = check_battlefield_for_special_card(player, card, p, CBFSC_GET_COUNT, &this_test2);

					char buffer[100];
					int pos = scnprintf(buffer, 100, get_hacked_land_text(player, card, "Select %a land", SUBTYPE_PLAINS));
					scnprintf(buffer + pos, 100-pos, get_sleighted_color_text(player, card, " or a %s permanent card to sacrifice.", COLOR_WHITE));

					test_definition_t this_test4;
					new_default_test_definition(&this_test4, TYPE_PERMANENT, buffer);
					this_test4.qty = result;
					this_test4.special_selection_function = &is_land_or_white_permanent;

					new_sacrifice(player, card, p, SAC_CAUSED | SAC_NO_CANCEL, &this_test4);
			};);

		kill_card(player, card, KILL_SACRIFICE);
	}

	return basic_spell(player, card, event);
}

int card_phantasmal_sphere(int player, int card, event_t event){
	/* CARD_ID_PHANTASMAL_SPHERE	2327
	Phantasmal Sphere	|1|U
	Creature - Illusion 0/1
	Flying
	At the beginning of your upkeep, put a +1/+1 counter on ~, then sacrifice ~ unless you pay |1 for each +1/+1 counter on it.
	When ~ leaves the battlefield, target opponent creates an X/X |Sblue Orb creature token with flying, where X is the number of +1/+1 counters on ~. */

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY){
		add_1_1_counter(player, card, player, card);
		int no_pay = 1;
		if( has_mana(player, COLOR_ANY, count_1_1_counters(player, card)) &&
			charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_ANY, count_1_1_counters(player, card)) )
		{
			no_pay = 0;
		}
		if( no_pay ){
            kill_card(player, card, KILL_SACRIFICE);
		}
	}

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		if( would_validate_arbitrary_target(&td, 1-player, -1) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ORB, &token);
			token.t_player = 1-player;
			token.pow = token.tou = count_counters(player, card, COUNTER_P1_P1);
			generate_token(&token);
		}
	}

	return 0;
}
/* CARD_ID_PHYREXIAN_PORTAL	2331
Phyrexian Portal	|3
Artifact
|3: If your library has ten or more cards in it, target opponent looks at the top ten cards of your library and separates them into two face-down piles.
Exile one of those piles. Search the other pile for a card, put it into your hand, then shuffle the rest of that pile into your library. */

int card_royal_decree(int player, int card, event_t event){
	/* CARD_ID_ROYAL_DECREE	2339
	Royal Decree	|2|W|W
	Enchantment
	Cumulative upkeep |W (At the beginning of your upkeep, put an age counter on this permanent, then sacrifice it unless you pay its upkeep cost
		for each age counter on it.)
	Whenever |Ha Swamp, |H2Mountain, |Sblack permanent, or |Sred permanent becomes tapped, ~ deals 1 damage to that permanent's controller. */

	cumulative_upkeep(player, card, event, MANACOST_W(1));

	if( event == EVENT_TAP_CARD ){/*&& affect_me(affected_card_controller, affected_card)*/
		if( (is_what(affected_card_controller, affected_card, TYPE_LAND) && (has_subtype(affected_card_controller, affected_card, SUBTYPE_MOUNTAIN)
			|| has_subtype(affected_card_controller, affected_card, SUBTYPE_SWAMP))) ||
		(is_what(affected_card_controller, affected_card, TYPE_PERMANENT) &&
		 get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK | COLOR_TEST_RED)) )
		{
			damage_player(affected_card_controller, 1, player, card);
		}
	}
	return global_enchantment(player, card, event);
}

int card_royal_herbalist(int player, int card, event_t event){
	/* CARD_ID_ROYAL_HERBALIST	2340
	Royal Herbalist	|W
	Creature - Human Cleric 1/1
	|2, Exile the top card of your library: You gain 1 life. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) &&
		has_mana_for_activated_ability(player, card, MANACOST_X(2)) && deck_ptr[player][0] != -1 )
	{
		return 1;
	}

	if( event == EVENT_ACTIVATE){
		if( charge_mana_for_activated_ability(player, card, MANACOST_X(2)) ){
			rfg_top_card_of_deck(player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		gain_life(player, 1);
	}

	return 0;
}

int card_scarab_of_the_unseen(int player, int card, event_t event){
	/* CARD_ID_SCARAB_OF_THE_UNSEEN	2341
	Scarab of the Unseen	|2
	Artifact
	|T, Sacrifice ~: Return all Auras attached to target permanent you own to their owners' hands. Draw a card at the beginning of the next turn's upkeep. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = td.preferred_controller = player | TARGET_PLAYER_OWNER;

    if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		if( valid_target(&td) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ENCHANTMENT, "");
			this_test.owner = player | TARGET_PLAYER_OWNER;
			manipulate_auras_enchanting_target(player, card, instance->targets[0].player, instance->targets[0].card, NULL, ACT_BOUNCE);
			cantrip(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
										"Select target permanent you own, return all auras attached to it to their owners' hands.");
}

int card_school_of_the_unseen(int player, int card, event_t event){
	/* CARD_ID_SCHOOL_OF_THE_UNSEEN	2343 => also same code address for Henge of Ramos
	School of the Unseen	""
	Land
	|T: Add |C.
	|2, |T: Add one mana of any color. */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = COLOR_TEST_COLORLESS;
		play_land_sound_effect_force_color(player, card, COLOR_TEST_ANY_COLORED);
		count_mana();	// So it immediately goes back to ANY_COLORED when played with exactly one mana source
	}

	if (event == EVENT_CHANGE_TYPE){
		int m3 = has_mana(player, COLOR_COLORLESS, 3);
		get_card_instance(player, card)->info_slot = m3 ? COLOR_TEST_ANY : COLOR_TEST_COLORLESS | (is_what(player, card, TYPE_LAND) ? mana_colors_added[player] : 0);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && CAN_TAP_FOR_MANA(player, card) ){
		 if( has_mana(player, COLOR_ANY, 3) ){
			 declare_mana_available_hex(player, COLOR_TEST_ANY, 1);
		}
		else{
			 declare_mana_available(player, COLOR_COLORLESS, 1);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return get_card_instance(player, card)->targets[1].player != 66 && mana_producer(player, card, event);
	}

	if(event == EVENT_ACTIVATE ){
		if (get_card_instance(player, card)->targets[1].player == 66){
			return 0;
		}
		int choice = COLOR_COLORLESS;
		if( has_mana(player, COLOR_COLORLESS, 3) ){
			choice = choose_mana_all_one_color(player, COLOR_TEST_ANY, 1, "What kind of mana?", COLOR_TEST_COLORLESS);
		}
		else if( is_what(player, card, TYPE_LAND) && mana_colors_added[player] ){
			choice = choose_a_color_exe(player, "What kind of mana?", 1, 0, COLOR_TEST_COLORLESS | mana_colors_added[player]);
		}
		if( choice == -1 ){
			cancel = 1;
		} else {
			if( ! (color_to_color_test(choice) & (COLOR_TEST_COLORLESS | (is_what(player, card, TYPE_LAND) ? mana_colors_added[player] : 0))) ){
				get_card_instance(player, card)->targets[1].player = 66;
				charge_mana(player, COLOR_COLORLESS, 2);
				get_card_instance(player, card)->targets[1].player = 0;
				if( cancel == 1 ){
					return 0;
				}
			}
			produce_mana_tapped_impl(player, card, choice, 1, 0, 1);
		}
	}

	return 0;
}

int card_seasoned_tactician(int player, int card, event_t event){//in progress better do it also or with shield.
	/* CARD_ID_SEASONED_TACTICIAN	2344
	Seasoned Tactician	|2|W
	Creature - Human Advisor 1/3
	|3, Exile the top four cards of your library: The next time a source of your choice would deal damage to you this turn, prevent that damage. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ANY);
	td.extra = damage_card;
	td.special = TARGET_SPECIAL_DAMAGE_PLAYER;

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) && can_target(&td) &&
		has_mana_for_activated_ability(player, card, MANACOST_X(3)) && count_deck(player) >= 4 )
	{
		return 99;
	}

	if( event == EVENT_ACTIVATE){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_DAMAGE_PREVENTION, MANACOST_X(3), 0, &td, "TARGET_DAMAGE") ){
			int i=0;
			for(i=0;i<4;i++){
				rfg_top_card_of_deck(player);
			}
		}
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
		}
	}

	return 0;
}

static int is_black_or_artifact_creature(int unused, intptr_t unused2, int player, int card){
	if( (is_what(player, card, TYPE_CREATURE) && get_sleighted_color_test(player, card, COLOR_TEST_BLACK)) ||
	       ( is_what(player, card, TYPE_CREATURE) && is_what(player, card, TYPE_ARTIFACT)) )
	{
		return 1;
	}
	return 0;
}

int card_soldevi_adnate(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_ADNATE	2348
	Soldevi Adnate	|1|B
	Creature - Human Cleric 1/2
	|T, Sacrifice a |Sblack or artifact creature: Add an amount of |B equal to the sacrificed creature's converted mana cost. */

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, get_sleighted_color_text(player, card, "Select a %s card or artifact to sacrifice.", COLOR_BLACK));
    test.special_selection_function = &is_black_or_artifact_creature;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			card_instance_t *instance = get_card_instance(player, card);
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac){
				cancel = 1;
				remove_state(player, card, STATE_TAPPED);
				return 0;
			}
			instance->info_slot = get_cmc(BYTE2(sac), BYTE3(sac));
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			ai_modifier += (hand_count[player] * 8);
		}
	}

	if ( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		produce_mana(player, COLOR_BLACK, instance->info_slot);
	}

	return 0;
}

int card_soldevi_heretic(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_HERETIC	2351
	Soldevi Heretic	|2|U
	Creature - Human Cleric 2/2
	|W, |T: Prevent the next 2 damage that would be dealt to target creature this turn. Target opponent may draw a card. */

	if(  IS_GAA_EVENT(event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.extra = damage_card;
		td.required_type = 0;
		td.special = TARGET_SPECIAL_DAMAGE_CREATURE;

		target_definition_t td2;
		default_target_definition(player, card, &td2, 0);
		td2.zone = TARGET_ZONE_PLAYERS;

		card_instance_t *instance = get_card_instance(player, card);

		instance->targets[1].player = 1-player;
		instance->targets[1].card = -1;
		instance->number_of_targets = 1;

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( valid_target(&td) ){
				prevent_damage(instance->targets[0].player, instance->targets[0].card, 2);
				if( would_validate_arbitrary_target(&td2, 1-player, -1) )
					draw_some_cards_if_you_want(instance->parent_controller, instance->parent_card, instance->targets[1].player, 1);
			}
		}

		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION_CREATURE, MANACOST_W(1), 0,
										  &td, "TARGET_DAMAGE");
	}
	return 0;
}

int card_soldevi_sage(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_SAGE	2352
	Soldevi Sage	|1|U
	Creature - Human Wizard 1/1
	|T, Sacrifice two lands: Draw three cards, then discard one of them. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_LAND);
	test.qty = 2;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			int sacs[2] = {-1, -1};
			test_definition_t sac_test;
			new_default_test_definition(&sac_test, TYPE_LAND, "Select a land card to sacrifice.");
			int i;
			for(i=0; i<2; i++){
				sacs[i] = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &sac_test);
				if (!sacs[i]){
					cancel = 1;
					break;
				}
			}
			for(i=0; i<2; i++){
				if( sacs[i] > -1 ){
					state_untargettable(BYTE2(sacs[i]), BYTE3(sacs[i]), 0);
				}
			}
			if( spell_fizzled != 1 ){
				kill_card(BYTE2(sacs[0]), BYTE3(sacs[0]), KILL_SACRIFICE);
				kill_card(BYTE2(sacs[1]), BYTE3(sacs[1]), KILL_SACRIFICE);
			}
			else{
				 remove_state(player, card, STATE_TAPPED);
			}
		}
		else{
		      remove_state(player, card, STATE_TAPPED);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i;
		int dtt[2][100];
		memset(dtt, 0, sizeof dtt);
		int dtt_count = -1;
		for(i=0;i<3;i++){
			int card_added = draw_a_card(player);
			if( card_added > -1 ){
			  if( in_hand(player, card_added) ){
				  if( dtt_count < 0 ){
					  dtt_count = 0;
					}
				  dtt[0][dtt_count] = get_card_instance(player, card_added)->internal_card_id;
				  dtt[1][dtt_count] = card_added;
				  dtt_count++;
				}
			}
		}

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");

		while( dtt_count > -1){
			   int selected = select_card_from_zone(player, player, dtt[0], dtt_count, 1, AI_MIN_VALUE, -1, &this_test);
			   if( selected != -1 ){
				  discard_card(player, dtt[1][selected]);
			   }
			   dtt_count--;
			   break;
		}
	}

	return 0;
}

int card_soldevi_sentry(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_SENTRY	2353
	Soldevi Sentry	|1
	Artifact Creature - Soldier 1/1
	|1: Choose target opponent. Regenerate ~. When it regenerates this way, that player may draw a card. */

	target_definition_t td;
	default_target_definition(player, card, &td, 0 );
	td.zone = TARGET_ZONE_PLAYERS;
	td.allowed_controller = 1-player;

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_target(&td) ){
			return generic_activated_ability(player, card, event, GAA_REGENERATION, MANACOST_X(1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		if( generic_activated_ability(player, card, event, GAA_REGENERATION|GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST_X(1), 0, &td, NULL) ){
			instance->targets[0].player = 1-player;
			instance->targets[0].card = -1;
			instance->number_of_targets = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		if( valid_target(&td) && can_regenerate(instance->parent_controller, instance->parent_card) ){
			regenerate_target(instance->parent_controller, instance->parent_card);
			draw_some_cards_if_you_want(instance->parent_controller, instance->parent_card, instance->targets[0].player, 1);
		}
	}
    return 0;
}

int card_soldevi_steam_beast(int player, int card, event_t event){
	/* CARD_ID_SOLDEVI_STEAM_BEAST	2354
	Soldevi Steam Beast	|5
	Artifact Creature - Beast 4/2
	Whenever ~ becomes tapped, target opponent gains 2 life.
	|2: Regenerate ~. */

	if( IS_GAA_EVENT(event) ){
		return regeneration(player, card, event, MANACOST_X(2));
	}

	if( event == EVENT_TAP_CARD && affect_me(player, card) && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		card_instance_t *instance = get_card_instance( player, card );

		instance->targets[0].player = 1-player;
		instance->targets[0].card = -1;
		instance->number_of_targets = 1;

		if( would_validate_arbitrary_target(&td, 1-player, -1) ){
			gain_life(1-player, 2);
		}
		instance->number_of_targets = 0;
	}

    return 0;
}

int card_stench_of_decay(int player, int card, event_t event){
	/* CARD_ID_STENCH_OF_DECAY	2358
	Stench of Decay	|1|B|B
	Instant
	Nonartifact creatures get -1/-1 until end of turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
        test.type_flag = F1_NONARTIFACT_CREATURE;

		pump_creatures_until_eot(player, card, ANYBODY, 0, -1, -1, 0, 0, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_storm_cauldron(int player, int card, event_t event){
	/* CARD_ID_STORM_CAULDRON	2359
	Storm Cauldron	|5
	Artifact
	Each player may play an additional land during each of their turns.
	Whenever a land is tapped for mana, return it to its owner's hand. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		check_playable_lands(current_turn);
	}

	if( ! is_humiliated(player, card, AL_TRIG) && in_play(player, card) ){
		if( event == EVENT_TAP_CARD && is_what(affected_card_controller, affected_card, TYPE_LAND) && tapped_for_mana_color != -1 ){
			bounce_permanent(affected_card_controller, affected_card);
		}
	}

	return 0;
}

int card_storm_elemental(int player, int card, event_t event){
	/* CARD_ID_STORM_ELEMENTAL	2360
	Storm Elemental	|5|U
	Creature - Elemental 3/4
	Flying
	|U, Exile the top card of your library: Tap target creature with flying.
	|U, Exile the top card of your library: If the exiled card is a snow land, ~ gets +1/+1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) &&
		has_mana_for_activated_ability(player, card, MANACOST_U(1)) && deck_ptr[player][0] != -1 )
	{
		return 1;
	}

	enum{
		CHOICE_TAP_TARGET = 1,
		CHOICE_SNOWLAND
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE){
		if( charge_mana_for_activated_ability(player, card, MANACOST_U(1)) ){
			instance->number_of_targets = 0;
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Tap target creature", can_target(&td), 10,
								"Snowland boost", 1, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice ==  CHOICE_TAP_TARGET ){
				rfg_top_card_of_deck(player);
				new_pick_target(&td, "Select target creature with flying.", 0, 0|GS_LITERAL_PROMPT);
			}
			if( choice ==  CHOICE_SNOWLAND ){
				int top = deck_ptr[player][0];
				rfg_top_card_of_deck(player);
				if( top != -1 && is_what(-1, top, TYPE_LAND) && is_snow_permanent(-1, top) ){
                    instance->targets[1].player = 1;
				}
				else{
					 instance->targets[1].player = 0;
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
        if( instance->info_slot == CHOICE_TAP_TARGET ){
			if( valid_target(&td) ){
				tap_card(instance->targets[0].player, instance->targets[0].card);
			}
		}
		if( instance->info_slot == CHOICE_SNOWLAND ){
			if( instance->targets[1].player == 1){
			    pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 1, 1);
			}
		}
	}

	return 0;
}

int card_stromgald_spy(int player, int card, event_t event){
	/* CARD_ID_STROMGALD_SPY	2361
	Stromgald Spy	|3|B
	Creature - Human Rogue 2/4
	Whenever ~ attacks and isn't blocked, you may have defending player play with their hand revealed for as long as ~ remains on the battlefield.
	If you do, ~ assigns no combat damage this turn. */

	if( event == EVENT_DECLARE_BLOCKERS ){
		if( is_attacking(player, card) && is_unblocked(player, card) ){
			int choice = do_dialog(player, player, card, -1, -1, " Reveal oppenent's hand\n Assign damage", 1);

			if( choice == 0 ){
				negate_combat_damage_this_turn(player, card, player, card, 2);
				get_card_instance(player, card)->targets[0].player = 1;
			}
		}
	}

	if (event == EVENT_STATIC_EFFECTS && in_play(player, card)){
		if( get_card_instance(player, card)->targets[0].player == 1 ){
		    player_bits[1-player] |= PB_HAND_REVEALED;
		}
	}

	return 0;
}

/* CARD_ID_SUFFOCATION	2362
Suffocation	|1|U
Instant
Cast this spell only if you were dealt damage this turn by a |Sred instant or sorcery spell.
~ deals 4 damage to the controller of the last |Sred instant or sorcery spell that dealt damage to you this turn.
Draw a card at the beginning of the next turn's upkeep. */

static const char* is_blocking_sd(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(card, targeting_card))
	return NULL;
  else
	return "must be blocking Sworn Defender";
}

static const char* sd_is_blocking_him(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(targeting_card, card))
	return NULL;
  else
	return "must be blocked by Sworn Defender";
}

int card_sworn_defender(int player, int card, event_t event){
	/* CARD_ID_SWORN_DEFENDER	2366
	Sworn Defender	|2|W|W
	Creature - Human Knight 1/3
	|1: ~'s power becomes the toughness of target creature blocking or being blocked by ~ minus 1 until end of turn,
	 and ~'s toughness becomes 1 plus the power of that creature until end of turn. */

	 if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller =  1-player;
	td.preferred_controller = 1-player;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(is_blocking_sd);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller =  1-player;
	td1.preferred_controller = 1-player;
	td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td1.extra = target_predicate_extra(sd_is_blocking_him);
  if (event == EVENT_CAN_ACTIVATE ){
		if( current_phase == PHASE_AFTER_BLOCKING && generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL) ){
			if( current_turn == player ){
				return can_target(&td);
			}
			else{
				return can_target(&td1);
			}
		}
	}
	if( event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance( player, card );
		instance->number_of_targets = 0;

		if( charge_mana_for_activated_ability(player, card, MANACOST_X(1)) ){
			if( current_turn == player ){
				if( select_target(player, card, &td, "Select target creature blocking Sworn Defender.", &(instance->targets[0])) ){
					if( instance->targets[1].player < 0 ){
						instance->targets[1].player = 0;
					}
					instance->targets[1].player++;
				}
				else{
					spell_fizzled = 1;
				}
			}
			else{
				if( select_target(player, card, &td1, "Select target creature blocked by Sworn Defender.", &(instance->targets[0])) ){
					if( instance->targets[1].player < 0 ){
						instance->targets[1].player = 0;
					}
					instance->targets[1].player++;
				}
				else{
					spell_fizzled = 1;
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );

		if( (current_turn == player && valid_target(&td)) || (current_turn != player && valid_target(&td1)) ){
			int pow = get_toughness(instance->targets[0].player, instance->targets[0].card)-1;
			int tough = get_power(instance->targets[0].player, instance->targets[0].card)+1;
			set_pt_and_abilities_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
											 pow, tough, 0, 0, 0);
		}
	}

	return 0;
}

int card_tidal_control(int player, int card, event_t event){
	/* CARD_ID_TIDAL_CONTROL	2370
	Tidal Control	{1}{U}{U}
	Enchantment
	Cumulative upkeep {2} (At the beginning of your upkeep, put an age counter on this permanent, then sacrifice it unless you pay its upkeep cost for each age counter on it.)
	Pay 2 life or {2}: Counter target red or green spell. Any player may activate this ability. */

 cumulative_upkeep(player, card, event, MANACOST_X(2));
 if( event == EVENT_STATIC_EFFECTS && in_play(player, card) ){
  int found = 0;
  for( int c = 0; c < active_cards_count[1-player]; ++c ){
   card_instance_t *e = in_play(1-player, c);
   if( e && e->info_slot_fn == tidal_control_opponent && e->damage_source_player == player
     && e->damage_source_card == card && e->targets[10].card == get_card_instance(player, card)->timestamp ){ found = 1; break; }
  }
  if( !found ){
   int legacy = create_legacy_activate_for_opponent(player, card, tidal_control_opponent, -1, -1);
   get_card_instance(1-player, legacy)->targets[10].card = get_card_instance(player, card)->timestamp;
  }
 }
 if( IS_GAA_EVENT(event) ){ return tidal_control_activation(player, card, event); }
 return global_enchantment(player, card, event);
}

int card_undergrowth(int player, int card, event_t event){
	/* CARD_ID_UNDERGROWTH	2372
	Undergrowth	|G
	Instant
	As an additional cost to cast this spell, you may pay |2|R.
	Prevent all combat damage that would be dealt this turn. If this spell's additional cost was paid, this effect doesn't affect combat damage that would be dealt
	 by |Sred creatures. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		 card_instance_t* instance = get_card_instance(player, card);

		if( current_turn == player || current_phase != PHASE_AFTER_BLOCKING || count_attackers(current_turn) < 1 ){
			ai_modifier -= 48;
		}
		 int choice = DIALOG( player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							  "Play normally", 	1, 5,
							  "Additional cost", has_mana_multi(player, MANACOST_XR(2,1)), 10 );

		 if( ! choice ){
				spell_fizzled = 1;
				return 0;
		}
        choice = instance->info_slot;
		if( choice == 2 ){
			charge_mana_multi(player, MANACOST_XR(2,1));
		}
	 }
     if( event == EVENT_RESOLVE_SPELL ){
		 card_instance_t* instance = get_card_instance(player, card);
		 if( instance->info_slot == 1 ){
			 alternate_legacy_text(1, player, fog_effect(player, card));
		 }
		 if( instance->info_slot == 2 ){
			 alternate_legacy_text(2, player, fog_special(player, card, ANYBODY, FOG_COMBAT_DAMAGE_ONLY | FOG_RED_CREATURES_ONLY | FOG_INVERSE_COLOR_CHECK));
		 }
		 kill_card(player, card, KILL_DESTROY);
	 }

	 return basic_spell(player, card, event);
}

int card_urzas_engine(int player, int card, event_t event){
	/* CARD_ID_URZAS_ENGINE	2374
	Urza's Engine	|5
	Artifact Creature - Juggernaut 1/5
	Trample
	|3: ~ gains banding until end of turn.
	|3: Attacking creatures banded with ~ gain trample until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(3), 0, NULL, NULL) ){
			int ai_choice = 0;
			if( check_for_ability(player, card, KEYWORD_BANDING) && current_phase < PHASE_DECLARE_ATTACKERS ){
				ai_choice = 1;
			}
			int choice = do_dialog(player, player, card, -1, -1, " Banding\n Band trample\n Cancel", ai_choice);
			if( choice == 2 ){
				spell_fizzled = 1;
				return 0;
			}
			if( generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL) ){
				instance->info_slot = choice+1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot == 1 ){
			alternate_legacy_text(1, player, pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller,
			                                                         instance->parent_card, 0, 0, KEYWORD_BANDING, 0));
		}
		if( instance->info_slot == 2 ){
		    card_instance_t* inst = in_play(player, card), *aff;
			if (!inst)
			return 0;

			int c, band = inst->blocking;
			if (band == 255)	// not banded
				return 0;

			for (c = 0; c < active_cards_count[player]-1; ++c)
				if ((aff = in_play_and_attacking(player, c)) && aff->blocking == band)
				  alternate_legacy_text(2, player, pump_ability_until_eot(player, card, player, c, 0,0, KEYWORD_TRAMPLE,0));
		}
	}

	return 0;
}

static int effect_cant_be_blocked_except_by_walls(int player, int card, event_t event){
  if (event == EVENT_BLOCK_LEGALITY)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  if (instance->damage_target_card >= 0
		  && attacking_card_controller == instance->damage_target_player && attacking_card == instance->damage_target_card
		  && !has_subtype(affected_card_controller, affected_card, SUBTYPE_WALL))
		event_result = 1;
	}

  if (event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY){
	  kill_card(player, card, KILL_EXILE);
  }

  return 0;
}

static int sac_next_endstep(int player, int card, event_t event){

  if (event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY){
	  card_instance_t* instance = get_card_instance(player, card);
	  kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
	  kill_card(player, card, KILL_EXILE);
  }

  return 0;
}

int card_varchilds_crusader(int player, int card, event_t event){
	/* CARD_ID_VARCHILDS_CRUSADER	2375
	Varchild's Crusader	|3|R
	Creature - Human Knight 3/2
	|0: ~ can't be blocked this turn except by Walls. Sacrifice ~ at the beginning of the next end step. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		alternate_legacy_text(1, player, create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &effect_cant_be_blocked_except_by_walls,
										instance->parent_controller, instance->parent_card));
		alternate_legacy_text(2, player, create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &sac_next_endstep,
										instance->parent_controller, instance->parent_card));
	}

	return generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
}

int card_veterans_voice(int player, int card, event_t event){
	/* CARD_ID_VETERANS_VOICE	2377
	Veteran's Voice	|R
	Enchantment - Aura
	Enchant creature you control
	Tap enchanted creature: Target creature other than the creature tapped this way gets +2/+1 until end of turn.
	Activate this ability only if enchanted creature is untapped. */

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.preferred_controller = player;
		td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td1.extra = target_predicate_extra(not_the_enchanted);

		if( event == EVENT_CAN_ACTIVATE ){
			if( CAN_TAP(t_player, t_card) && can_target(&td1) && CAN_ACTIVATE0(player, card) ){
				return 1;
			}
		}
		if( event == EVENT_ACTIVATE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
				instance->number_of_targets = 0;
				if( CAN_TAP(t_player, t_card) && can_target(&td1) ){
					if( new_pick_target(&td1, "Select target creature other than enchanted it gets +2/+1 until eot.", 0, 1 | GS_LITERAL_PROMPT) ){
						tap_card(t_player, t_card);
					}
				}
			}
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(player, card, &td1, 0) ){
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card,
										2, 1, 0, 0);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;

	return targeted_aura_custom_prompt(player, card, event, &td, "Select target creature you control.");
}

int card_viscerid_armor(int player, int card, event_t event){
	/* CARD_ID_VISCERID_ARMOR	2378
	Viscerid Armor	|1|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1.
	|1|U: Return ~ to its owner's hand. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				bounce_permanent(instance->parent_controller, instance->parent_card);
			}
			return generic_activated_ability(player, card, event, 0, MANACOST_XU(1, 1), 0, NULL, NULL);
		}
	}

    return generic_aura(player, card, event, player, 1, 1, 0, 0, 0, 0, 0);
}

int card_viscerid_drone(int player, int card, event_t event){
	/* CARD_ID_VISCERID_DRONE	2379
	Viscerid Drone	|1|U
	Creature - Homarid Drone 1/2
	|T, Sacrifice a creature and |Ha Swamp: Destroy target nonartifact creature. It can't be regenerated.
	|T, Sacrifice a creature and a snow |H2Swamp: Destroy target creature. It can't be regenerated. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_type = TYPE_ARTIFACT;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);

	enum{
			CHOICE_SAC_CRIT_SWAMP = 1,
			CHOICE_SAC_CRIT_SNOW
	};

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_SWAMP));
	test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);

	test_definition_t test1;
	new_default_test_definition(&test1, TYPE_LAND, get_hacked_land_text(player, card, "Select a snow %s to sacrifice.", SUBTYPE_SWAMP));
	test1.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
	test1.sub2 = SUBTYPE_SNOW;
	test1.subtype_flag = F2_MULTISUBTYPE_ALL;

	if( event == EVENT_CAN_ACTIVATE ){
		if( new_can_sacrifice(player, card, player, &test) ){
		    return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}
		if( new_can_sacrifice(player, card, player, &test1) ){
		    return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td2, NULL);
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		if(charge_mana_for_activated_ability(player, card, MANACOST0)){
			int abil = new_can_sacrifice(player, card, player, &test) &&
			           generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
			int abil2 =	new_can_sacrifice(player, card, player, &test1)	&&
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td2, NULL);
			int choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM,
								"Sac crit & Swamp", abil, 5,
								"Sac crit & snow", abil2, 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}

			if( choice == CHOICE_SAC_CRIT_SWAMP ){
				int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
				if (!sac){
					cancel = 1;
					return 0;
				}
				else if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0,
													&td, "Select target nonartifact creature to bury.") )
				{
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				}
			}

			if( choice == CHOICE_SAC_CRIT_SNOW ){
				int sac2 = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test1);
				if (!sac2){
					cancel = 1;
					return 0;
				}
				else if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td2,
													"Select target creature to bury.") )
				{
					kill_card(BYTE2(sac2), BYTE3(sac2), KILL_SACRIFICE);
				}
			}
			instance->info_slot = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC_CRIT_SWAMP ){
			if( valid_target(&td) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			}
		}
		if( instance->info_slot == CHOICE_SAC_CRIT_SNOW ){
			if( valid_target(&td2) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			}
		}
	}

	return 0;
}

static const char* is_damage_to_player_or_planeswalker(int who_chooses, int player, int card, int targeting_player, int targeting_card){
	card_instance_t* dmg = get_card_instance(player, card);
	if( dmg->internal_card_id != damage_card ){
		return ",damage";
	}
	if( dmg->damage_target_card >= 0 && !damage_is_to_planeswalker(dmg) ){
		return ",damage to a player or planeswalker";
	}
	return NULL;
}

static const char* damage_to_cleric_or_wizard(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	card_instance_t *instance = get_card_instance(player, card);
	if(	instance->internal_card_id == damage_card ){
		if( instance->damage_target_card != -1 &&
			is_what(instance->damage_target_player, instance->damage_target_card, TYPE_CREATURE) &&
			(has_subtype(instance->damage_target_player, instance->damage_target_card, SUBTYPE_CLERIC) ||
			 has_subtype(instance->damage_target_player, instance->damage_target_card, SUBTYPE_WIZARD)) )
		{
			return NULL;
		}
	}
	return "must be damage to a Cleric or Wizard creature";
}

int card_wandering_mage(int player, int card, event_t event){// in progress ai no using 3nd even to save itself.
	/* CARD_ID_WANDERING_MAGE	2380 //remain
	Wandering Mage	|W|U|B
	Creature - Human Cleric Wizard 0/3
	|W, Pay 1 life: Prevent the next 2 damage that would be dealt to target creature this turn.
	|U: Prevent the next 1 damage that would be dealt to target Cleric or Wizard creature this turn.
	|B, Put a -1/-1 counter on a creature you control: Prevent the next 2 damage that would be dealt to target player or planeswalker this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.extra = damage_card;
	td.required_type = 0;
	td.special = TARGET_SPECIAL_DAMAGE_CREATURE;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_NONE);
	td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td1.extra = target_predicate_extra(damage_to_cleric_or_wizard);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ANY);
	td2.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td2.extra = target_predicate_extra(is_damage_to_player_or_planeswalker);

	target_definition_t td3;
	base_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.preferred_controller = td3.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_DAMAGE") &&
			can_pay_life(player, 1) )
		{
			return 99;
		}
		if( generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, "TARGET_DAMAGE") ){
			return 99;
		}
		if( can_target(&td3) && generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET, MANACOST_B(1), 0, &td2, "TARGET_DAMAGE") ){
			return 99;
		}
	}

	if(event == EVENT_ACTIVATE ){
		int abils[3] = {
		                   generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_DAMAGE") &&
			                can_pay_life(player, 1),
						   generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, "TARGET_DAMAGE"),
						   can_target(&td3) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET, MANACOST_B(1), 0, &td2, "TARGET_DAMAGE")
						};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Prevent dam to crit.", abils[0], 5,
							"Prevent dam to cleric/wiz.", abils[1], 10,
							"Prevent dam to player/plansw.", abils[2], 5);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == 1 ){
			if( generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_DAMAGE") ){
			    lose_life(player, 1);
			}
		}
		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, "TARGET_DAMAGE");
		}
		if( choice == 3 ){
			if( generic_activated_ability(player, card, event, GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET, MANACOST_B(1), 0, &td2, "TARGET_DAMAGE") ){
			    if( new_pick_target(&td3, "TARGET_CREATURE_YOU_CONTROL", 1, 1) ){
					add_minus1_minus1_counters(player, card, instance->targets[1].player, instance->targets[1].card, 1);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			if( valid_target(&td) ){
				prevent_damage(instance->targets[0].player, instance->targets[0].card, 2);
			}
		}
		if( instance->info_slot == 2 ){
			if( valid_target(&td1) ){
				prevent_damage(instance->targets[0].player, instance->targets[0].card, 1);
			}
		}
		if( instance->info_slot == 3 ){
			if( valid_target(&td2) ){
				prevent_damage(instance->targets[0].player, instance->targets[0].card, 2);
			}
		}
	}

	return 0;
}

int card_winters_night(int player, int card, event_t event){
	/* CARD_ID_WINTERS_NIGHT	2383
	Winter's Night	|R|G|W
	World Enchantment
	Whenever a player taps a snow land for mana, that player adds one mana of any type that land produced. That land doesn't untap during its controller's next untap step.*/

	if( ! is_humiliated(player, card, AL_TRIG) ){
		switch (event){
			case EVENT_TAP_CARD:
				if (!is_what(affected_card_controller, affected_card, TYPE_LAND)){
					return 0;
				}

				if (!has_subtype(affected_card_controller, affected_card, SUBTYPE_SNOW)){
					return 0;
				}

				if (!in_play(player, card)){	// Seems unnecessary, but it's explicitly checked in the exe version, and is harmless
					return 0;
				}

				produce_mana_of_any_type_tapped_for(player, card, 1);
				does_not_untap_effect(player, card, affected_card_controller, affected_card, 0, 1);
				return 0;

			case EVENT_COUNT_MANA:
				if (!is_what(affected_card_controller, affected_card, TYPE_LAND)){
					return 0;
				}

				if (!has_subtype(affected_card_controller, affected_card, SUBTYPE_SNOW)){
					return 0;
				}

				if (!in_play(player, card)){	// Seems unnecessary, but it's explicitly checked in the exe version, and is harmless
					return 0;
				}

				// A check for EA_MANA_SOURCE is conspicuous by its absence in the exe version.
				if (is_tapped(affected_card_controller, affected_card) || is_animated_and_sick(affected_card_controller, affected_card)
					|| !can_produce_mana(affected_card_controller, affected_card) ){
					return 0;
				}

				int num_colors = 0;
				color_t col;
				card_instance_t* aff_instance = get_card_instance(affected_card_controller, affected_card);
				for (col = COLOR_COLORLESS; col <= COLOR_ARTIFACT; ++col){
					if (aff_instance->card_color & (1 << col)){
						++num_colors;
					}
				}

				if (num_colors > 0){
					declare_mana_available_hex(affected_card_controller, aff_instance->card_color, 1);
				} else {
					declare_mana_available(affected_card_controller, single_color_test_bit_to_color(aff_instance->card_color), 1);
				}

				return 0;

			case EVENT_CAN_CAST:
				return 1;

			case EVENT_CAST_SPELL:
				if (affect_me(player, card)){
					ai_modifier += 48;
				}
				return 0;

			default:
				return 0;
		}
	}
	return 0;
}
