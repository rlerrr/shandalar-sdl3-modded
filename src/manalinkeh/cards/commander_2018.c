#include "manalink.h"

static int amaug_leg(int player, int card, event_t event){
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_DESTROY);

	if( IS_GAA_EVENT(event) ){
		card_instance_t* leg = get_card_instance(player, card);
		if( event == EVENT_CAN_ACTIVATE ){
			if( leg->targets[0].player == -1 )
				leg->targets[0].player = 0;
			int i, tr = 0, used_types = leg->targets[0].player;
			for(i=0;i<7;i++){
				int iid = leg->targets[i].card;
				if( iid != -1 ){
					int types = get_type_with_iid(-1, -1, iid);
					types &= (TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT | TYPE_SPELL | TARGET_TYPE_PLANESWALKER);
					if( types & TYPE_INTERRUPT )
						types |= TYPE_INSTANT;
					if( is_tribal(-1, iid) )
						types |= TYPE_EFFECT;
					if( types && ( types | used_types) != used_types ){
						int z;
						if( (z = can_legally_play_iid_now(player, iid, event)) ){
							tr = 1;
							if( z == 99)
								return 99;
						}
					}
				}
			}
			return tr;
		}

		if( event == EVENT_ACTIVATE ){
			int pc = 0, i, used_types = leg->targets[0].player, playable[2][8];
			for( i=0;i<7;i++ ){
				int iid = leg->targets[i].card;
				if(iid != -1 && check_rfg(player, cards_data[iid].id)){
					int types = get_type_with_iid(-1, -1, iid);
					types &= (TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT | TYPE_SPELL | TARGET_TYPE_PLANESWALKER);
					if( types & TYPE_INTERRUPT )
						types |= TYPE_INSTANT;
					if( is_tribal(-1, iid) )
						types |= TYPE_EFFECT;
					if( types &&
						(types | used_types) != used_types &&
						can_legally_play_iid_now(player, iid, event)
					){
							playable[0][pc] = iid;
							playable[1][pc] = i;
							pc++;
					}
				}
			}

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to cast.");

			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
			if( selected != -1 ){
				int types = get_type_with_iid(-1, -1, playable[0][selected]);
				if( num_bits_set(types) > 1 || (is_tribal(-1, playable[0][selected]) && !(used_types & TYPE_EFFECT)) ){
					int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1,
										"Artifact",		types & TYPE_ARTIFACT && !(used_types & TYPE_ARTIFACT),							1,
										"Creature",		types & TYPE_CREATURE && !(used_types & TYPE_CREATURE),							1,
										"Enchantment", 	types & TYPE_ENCHANTMENT && !(used_types & TYPE_ENCHANTMENT),					1,
										"Instant",		types & TYPE_INSTANT && !(used_types & TYPE_INSTANT),							1,
										"Planeswalker",	types & TARGET_TYPE_PLANESWALKER && !(used_types & TARGET_TYPE_PLANESWALKER),	1,
										"Sorcery",		types & TYPE_SORCERY && !(used_types & TYPE_SORCERY),							1,
										"Tribal",		types & TYPE_EFFECT && !(used_types & TYPE_EFFECT),								1);
					switch( choice ){
						case 1:{
							leg->targets[0].player |= TYPE_ARTIFACT;
							break;
						}
						case 2:{
							leg->targets[0].player |= TYPE_CREATURE;
							break;
						}
						case 3:{
							leg->targets[0].player |= TYPE_ENCHANTMENT;
							break;
						}
						case 4:{
							leg->targets[0].player |= TYPE_INSTANT;
							break;
						}
						case 5:{
							leg->targets[0].player |= TARGET_TYPE_PLANESWALKER;
							break;
						}
						case 6:{
							leg->targets[0].player |= TYPE_SORCERY;
							break;
						}
						case 7:{
							leg->targets[0].player |= TYPE_EFFECT;
							break;
						}
						default:{
							spell_fizzled = 1;
							return 0;
						}
					}
				}
				else{
					leg->targets[0].player |= types;
				}
				play_card_in_exile_for_free(player, player, cards_data[playable[0][selected]].id);
				cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
			}
			else{
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	return 0;
}

int card_aminatous_augury(int player, int card, event_t event){	// inline of tutors.c::reveal_top_cards_of_library_and_choose()
	/* Aminatou's Augury	|6|U|U
	 * Sorcery
	 * Exile the top eight cards of your library. You may put a land card from among them onto the battlefield. Until end of turn, for each nonland card type, you may cast a card of that type from among the exiled cards without paying its mana cost. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){

		int num_cards = MIN(count_deck(player), 8);
		if (num_cards <= 0)
			return 0;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land card to put onto the battlefield.");
		test.create_minideck = num_cards;

		int i, iid = -1, num_chosen = 0;

		int selected = select_card_from_zone(player, player, deck_ptr[player], num_cards, 0, AI_MAX_VALUE, -1, &test);

		if( selected != -1 ){
			iid = deck_ptr[player][selected];
			reveal_card_iid(player, card, iid);

			if (!(grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_DECK) && is_what(-1, deck_ptr[player][selected], TYPE_CREATURE))){
				remove_card_from_deck(player, selected);
				--num_cards;
				++num_chosen;
			}
		}

		if( num_cards ){
			int legacy = create_legacy_activate(player, card, &amaug_leg);
			card_instance_t* leg = get_card_instance(player, legacy);
			for(i=0;i<num_cards;i++){
				leg->targets[i].card = deck_ptr[player][i];
			}
			rfg_top_n_cards_of_deck(player, num_cards);

		}

		if( num_chosen && iid != -1){
			for (i = 0; i < num_chosen; ++i)
			{
				int c = add_card_to_hand(player, iid);
				set_special_flags(player, c, SF_PLAYED_FROM_DECK);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_aminatou_the_fateshifter(int player, int card, event_t event){
	/* Aminatou, the Fateshifter	|W|U|B
	 * Legendary Planeswalker - Aminatou (3)
	 * +1: Draw a card, then put a card from your hand on top of your library.
	 * -1: Exile another target permanent you own, then return it to the battlefield under your control.
	 * -6: Choose left or right. Each player gains control of all nonland permanents other than ~ controlled by the next player in the chosen direction.
	 * ~ can be your commander. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = player | TARGET_PLAYER_OWNER;
	td.special = TARGET_SPECIAL_NOT_ME;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_PERMANENT);
	this_test.type = TYPE_LAND;
	this_test.type_flag = DOESNT_MATCH;
	this_test.not_me = 1;

	enum{
		CHOICE_DRAW = 1,
		CHOICE_BLINK,
		CHOICE_TRADE
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int p3 = check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &this_test) - check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Draw and put a card on your library", 		1,					1, 		+1,
							"Blink", 									can_target(&td),	4, 		-1,
							"Trade permanents",							1,					p3, 	-6);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_BLINK ){
			new_pick_target(&td, "Select a permanent you own.", 0, 1 | GS_LITERAL_PROMPT);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DRAW ){
			draw_a_card(player);
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to put on top.");

			int tpb = MIN(1, hand_count[player]);
			if( tpb ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &test);
				if( selected != -1 ){
					put_on_top_of_deck(player, selected);
				}
			}
		}

		if( choice == CHOICE_BLINK ){
			if( valid_target(&td) ){
				blink_effect(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}

		if( choice == CHOICE_TRADE ){
			int marked[2][100];
			int mc[2] = {0, 0};

			int i, c;
			for (i = 0; i < 2; i++){
				int p = i == 0 ? current_turn : 1-current_turn;
					for (c = active_cards_count[p] - 1; c >= 0; --c){
						if( in_play(p, c) && !check_state(p, c, STATE_CANNOT_TARGET) && is_what(p, c, TYPE_PERMANENT) && new_make_test_in_play(p, c, -1, &this_test) && !(instance->parent_controller == p && instance->parent_card == c) ){
							marked[p][mc[p]] = c;
							mc[p]++;
						}
					}
			}

			for (i = 0; i < 2; i++){
				int p = i == 0 ? current_turn : 1-current_turn;
					for(c=0; c<mc[p]; c++){
						if( p == instance->parent_controller )
							give_control(instance->parent_controller, instance->parent_card, p, marked[p][c]);
						else
							gain_control_permanently(instance->parent_controller, p, marked[p][c]);
					}
			}
		}
	}

	return planeswalker(player, card, event, 3);
}

int card_ancient_stone_idol(int player, int card, event_t event){
	/* Ancient Stone Idol	|10
	 * Artifact Creature - Golem 12/12
	 * Flash
	 * This spell costs |1 less to cast for each attacking creature.
	 * Trample
	 * When ~ dies, create a 6/12 colorless Construct artifact creature token with trample. */
	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_attackers(current_turn);

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CONSTRUCT, &token);
		token.pow = 6;
		token.tou = 12;
		token.key_plus = KEYWORD_TRAMPLE;
		generate_token(&token);
	}

	return flash(player, card, event);
}

int card_arixmethes_slumbering_isle(int player, int card, event_t event){
	/* Arixmethes, Slumbering Isle	|2|G|U
	 * Legendary Creature - Kraken 12/12
	 * ~ enters the battlefield tapped with five slumber counters on it.
	 * As long as ~ has a slumber counter on it, it's a land. (It's not a creature.)
	 * Whenever you cast a spell, you may remove a slumber counter from ~.
	 * |T: Add |G|U. */
	check_legend_rule(player, card, event);
	comes_into_play_tapped(player, card, event);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_SLUMBER, 5);
	card_instance_t* inst;
	if( event == EVENT_CHANGE_TYPE && (inst = in_play(player, card)) && affect_me(player, card) && !(land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS) && count_counters(player, card, COUNTER_SLUMBER) ){
		int change_to, iid = inst->internal_card_id;

		type_t cur_typ = cards_data[iid].type;
		type_t new_typ = cur_typ;
		new_typ &= ~TYPE_CREATURE;
		new_typ |= TYPE_LAND;

		if (cur_typ == new_typ )
			return 0;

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
			inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
		}

		event_result = change_to;
	}

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && trigger_cause != card && count_counters(player, card, COUNTER_SLUMBER) ){
		if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_AI(player), NULL) ){
			inst = in_play(player, card);
			remove_counters(player, card, player, card, COUNTER_SLUMBER, 1);
			inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
			get_abilities(player, card, EVENT_CHANGE_TYPE, -1);
			if( !is_what(player, card, TYPE_LAND) )
				play_sound_effect(WAV_CHANGET);
		}
	}

	if( is_what(player, card, TYPE_LAND) )
		return two_mana_land(player,card, event, COLOR_GREEN, COLOR_BLUE);

	return mana_producing_creature_multi(player, card, event, 0, MANACOST_GU(1,1));
}

	/* Bloodtracker	|3|B
	 * Creature - Vampire Wizard 2/2
	 * Flying
	 * |B, Pay 2 life: Put a +1/+1 counter on ~.
	 * When ~ leaves the battlefield, draw a card for each +1/+1 counter on it. */

	/* Boreas Charger	|2|W
	 * Creature - Pegasus 2/1
	 * Flying
	 * When ~ leaves the battlefield, choose an opponent who controls more lands than you. Search your library for a number of |H1Plains cards equal to the difference and reveal them. Put one of them onto the battlefield tapped and the rest into your hand. Then shuffle your library. */

static const char* is_token_targ(int who_chooses, int player, int card, int source_player, int source_card){

	if( is_token(player, card) )
		return NULL;

	return "must be a token.";
}
static int is_token_test(int unused1, intptr_t unused2, int player, int card){

	if( is_token(player, card) ){
		return 1;
	}

	return 0;
}
int card_brudiclad_telchor_engineer(int player, int card, event_t event){
	/* Brudiclad, Telchor Engineer	|4|U|R
	 * Legendary Artifact Creature - Artificer 4/4
	 * Creature tokens you control have haste.
	 * At the beginning of combat on your turn, create a 2/1 |Sblue Myr artifact creature token. Then you may choose a token you control. If you do, each other token you control becomes a copy of that token. */
	check_legend_rule(player, card, event);

	if( !(is_humiliated(player, card, AL_STATIC)) && in_play(player, card) ){
		if( event == EVENT_ABILITIES ){
			if( affected_card_controller == player && is_token(affected_card_controller, affected_card) ){
				haste(affected_card_controller, affected_card, event);
			}
		}
	}

	if( beginning_of_combat(player, card, event, player) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_MYR, &token);
		token.pow = 2;
		token.tou = 1;
		token.color_forced = COLOR_TEST_BLUE;
		generate_token(&token);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.illegal_abilities = 0;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(is_token_targ);

		if( can_target(&td) && new_pick_target(&td, "Choose a token you control.", 0, 0 | GS_LITERAL_PROMPT) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_PERMANENT);
			test.special_selection_function = &is_token_test;

			shapeshift_all(player, card, player, &test, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, 0);
		}
	}

	return 0;
}

int card_coveted_jewel(int player, int card, event_t event){
	/* Coveted Jewel	|6
	 * Artifact
	 * When ~ enters the battlefield, draw three cards.
	 * |T: Add three mana of any one color.
	 * Whenever one or more creatures an opponent controls attack you and aren't blocked, that player draws three cards and gains control of ~. Untap it. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		draw_cards(player, 3);

	if( event == EVENT_PHASE_CHANGED && current_phase == PHASE_AFTER_BLOCKING && current_turn != player && !(is_humiliated(player, card, AL_TRIG)) ){
			CYCLE_ALL_CARDS(p, c,{
								if( p == 1-player && in_play(p, c) && is_what(p, c, TYPE_CREATURE) && get_card_instance(p, c)->state & STATE_ATTACKING && !(get_card_instance(p, c)->state & STATE_ISBLOCKED) && !check_special_flags(player, card, SF_ATTACKING_PWALKER) ){
									draw_cards(1-player, 3);
									untap_card(player, card);
									give_control_of_self(player, card);
								}
							};
			);
	}
	return artifact_mana_all_one_color(player, card, event, 3, 0);
}

int card_crash_of_rhino_beetles(int player, int card, event_t event){
	/* Crash of Rhino Beetles	|4|G
	 * Creature - Insect 5/5
	 * Trample
	 * ~ gets +10/+10 as long as you control ten or more lands. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && !is_humiliated(player, card, AL_STATIC) )
		if( count_permanents_by_type(player, TYPE_LAND) >= 10 )
			event_result += 10;

	return 0;
}

int card_echo_storm(int player, int card, event_t event){
	/* Echo Storm	|3|U|U
	 * Sorcery
	 * When you cast this spell, copy it for each time you've cast your commander from the command zone this game. You may choose new targets for the copies.
	 * Create a token that's a copy of target artifact. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t* instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
		if( spell_fizzled != 1 && ! check_special_flags(player, card, SF_NOT_CAST) && locate_edh_card(player) > -1 ){
			int i;
			for(i=0;i<get_commander_storm_count(player);i++){
				if( new_pick_target(&td, "TARGET_ARTIFACT", 1, 0) ){
					token_generation_t token;
					copy_token_definition(player, card, &token, instance->targets[0].player, instance->targets[0].card);
					generate_token(&token);
				}
			}
			instance->number_of_targets = 1;
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if (valid_target(&td)){
			token_generation_t token;
			copy_token_definition(player, card, &token, instance->targets[0].player, instance->targets[0].card);
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Emissary of Grudges	|5|R
	 * Creature - Efreet 6/5
	 * Flying, haste
	 * As ~ enters the battlefield, secretly choose an opponent.
	 * Reveal the player you chose: Choose new targets for target spell or ability if it's controlled by the chosen player and if it targets you or a permanent you control. Activate this ability only once. */

int card_empyrial_storm(int player, int card, event_t event){
	/* Empyrial Storm	|4|W|W
	 * Sorcery
	 * When you cast this spell, copy it for each time you've cast your commander from the command zone this game.
	 * Create a 4/4 |Swhite Angel creature token with flying. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 && ! check_special_flags(player, card, SF_NOT_CAST) && locate_edh_card(player) > -1 ){
			int i;
			for(i=0;i<get_commander_storm_count(player);i++){
				generate_token_by_id(player, card, CARD_ID_ANGEL);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		generate_token_by_id(player, card, CARD_ID_ANGEL);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Enchanter's Bane	|1|R
	 * Enchantment
	 * At the beginning of your end step, target enchantment deals damage equal to its converted mana cost to its controller unless that player sacrifices it. */

int card_endless_atlas(int player, int card, event_t event){
	/* Endless Atlas	|2
	 * Artifact
	 * |2, |T: Draw a card. Activate this ability only if you control three or more lands with the same name. */

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) ){
			CYCLE_ALL_CARDS(p, c,{
								if( p == player && in_play(p, c) && count_permanents_by_name(p, TYPE_LAND, get_card_name(p, c)) >= 3 ){
										return 1;
								}
							};
			);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		draw_a_card(player);

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

int card_entreat_the_dead(int player, int card, event_t event){
	/* Entreat the Dead	|X|X|B|B|B
	 * Sorcery
	 * Return X target creature cards from your graveyard to the battlefield.
	 * Miracle |X|B|B (You may cast this card for its miracle cost when you draw it if it's the first card you drew this turn.) */
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	card_instance_t* instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER | GS_X_SPELL, NULL, NULL, 1, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			get_card_instance(player, card)->info_slot = 0;
			if( check_special_flags2(player, card, SF2_MIRACLE) ){
				int max_cards = count_graveyard_by_type(player, TYPE_CREATURE);
				int generic_mana_available = has_mana(player, COLOR_ANY, 1);	// A useful trick from card_fireball().
				max_cards = MIN(max_cards, generic_mana_available);
				max_cards = MIN(max_cards, 19);

				if (max_cards <= 0 || graveyard_has_shroud(player)){
					ai_modifier -= 48;
					instance->info_slot = 0;
					return 0;
				}

				char buf[100];
				if (ai_is_speculating == 1){
					*buf = 0;
				} else if (max_cards == 1){
					strcpy(buf, "Select a creature card.");
				} else {
					sprintf(buf, "Select up to %d creature cards.", max_cards);
				}
				new_default_test_definition(&this_test, TYPE_CREATURE, buf);
				instance->info_slot = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &this_test, max_cards, &instance->targets[0]);

				if (instance->info_slot > 0){
					charge_mana(player, COLOR_COLORLESS, instance->info_slot);
				}
				if( spell_fizzled != 1 ){
					set_x_for_x_spells(player, card, event, instance->info_slot);
				}
			}
			else{
				if( ! played_for_free(player, card) && ! is_token(player, card) ){
					int max_cards = count_graveyard_by_type(player, TYPE_CREATURE);
					int generic_mana_available = has_mana(player, COLOR_ANY, 1);	// A useful trick from card_fireball().
					max_cards = MIN(max_cards, (int)round_down_value(generic_mana_available));
					max_cards = MIN(max_cards, 19);

					if (max_cards <= 0 || graveyard_has_shroud(player)){
						ai_modifier -= 48;
						instance->info_slot = 0;
						return 0;
					}

					char buf[100];
					if (ai_is_speculating == 1){
						*buf = 0;
					} else if (max_cards == 1){
						strcpy(buf, "Select a creature card.");
					} else {
						sprintf(buf, "Select up to %d creature cards.", max_cards);
					}
					new_default_test_definition(&this_test, TYPE_CREATURE, buf);
					instance->info_slot = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &this_test, max_cards, &instance->targets[0]);

					if (instance->info_slot > 0){
						int amount = charge_mana_for_double_x(player, COLOR_COLORLESS);
						set_x_for_x_spells(player, card, event, amount/2);
					}
				}
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for (i = 0; i < instance->info_slot; ++i){
			int selected = validate_target_from_grave(player, card, player, i);
			if (selected != -1){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

static int effect_estrids_invocation(int player, int card, event_t event){
	if (effect_follows_control_of_attachment(player, card, event))
		return 0;

	card_instance_t* instance = get_card_instance(player, card);
	int p = instance->damage_target_player, c = instance->damage_target_card;

	if( current_turn == player && upkeep_trigger_mode(p, c, event, RESOLVE_TRIGGER_AI(p)) )
		blink_effect(p, c, NULL);

	return 0;
}
int card_estrids_invocation(int player, int card, event_t event){
	/* Estrid's Invocation	|2|U
	 * Enchantment
	 * You may have ~ enter the battlefield as a copy of any enchantment you control, except it has "At the beginning of your upkeep, you may exile this enchantment. If you do, return it to the battlefield under its owner's control." */
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
	td.allowed_controller = player;
	if( enters_the_battlefield_as_copy_of_any(player, card, event, &td, "SELECT_AN_ENCHANTMENT_YOU_CONTROL") ){
		create_targetted_legacy_effect(player, card, effect_estrids_invocation, player, card);
	}

	return global_enchantment(player, card, event);
}

static int totem_armor_any(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	int t_player = instance->damage_target_player;
	int t_card = instance->damage_target_card;

	if( in_play(player, card) && t_player != -1 ){
		if( instance->targets[7].player == 1 ){
			return 0;
		}
		instance->targets[7].player = 1;
		if( is_this_dying(t_player, t_card) ){
			card_instance_t *enchanted = get_card_instance(t_player, t_card);
			if( enchanted->kill_code == KILL_DESTROY || enchanted->kill_code == KILL_BURY ){
				int is_tap = is_tapped(t_player, t_card);
				regenerate_target_exe(t_player, t_card);
				if( ! is_tap ){
					untap_card_no_event(t_player, t_card);
				}
				kill_card(player, card, KILL_SACRIFICE);
			}
		}
		instance->targets[7].player = 0;

	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.preferred_controller = player;
	return targeted_aura(player, card, event, &td, "TARGET_PERMANENT");
}
int card_mask(int player, int card, event_t event){
	return totem_armor_any(player, card, event);
}
static int is_enchanted_test(int unused1, intptr_t unused2, int player, int card){
	if( is_enchanted(player, card) ){
		return 1;
	}
	return 0;
}
int card_estrid_the_masked(int player, int card, event_t event){
	/* Estrid, the Masked	|1|G|W|U
	 * Legendary Planeswalker - Estrid (3)
	 * +2: Untap each enchanted permanent you control.
	 * -1: Create a |Swhite Aura enchantment token named Mask attached to another target permanent. The token has enchant permanent and totem armor.
	 * -7: Put the top seven cards of your library into your graveyard. Return all non-Aura enchantment cards from your graveyard to the battlefield, then do the same for Aura cards.
	 * ~ can be your commander. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t test;
	default_test_definition(&test, TYPE_PERMANENT);
	test.special_selection_function = &is_enchanted_test;

	test_definition_t test2;
	default_test_definition(&test2, TYPE_PERMANENT);

	enum{
		CHOICE_UNTAP = 1,
		CHOICE_MASK,
		CHOICE_REPLENISH
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		test.state = STATE_TAPPED;
		int p1 = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
		int p2 = (check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test2) - count_cards_by_id(player, CARD_ID_MASK))*3;
		int p3 = count_graveyard_by_type(player, TYPE_ENCHANTMENT) *5;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Untap all enchanted permanents", 		1,		p1, 		+2,
							"Create a Mask", 						1,		p2, 		-1,
							"Replenish enchantments",				1,		p3, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_UNTAP ){
			new_manipulate_all(player, card, player, &test, ACT_UNTAP);
		}

		if( choice == CHOICE_MASK ){
			generate_token_by_id(player, card, CARD_ID_MASK);
		}

		if( choice == CHOICE_REPLENISH ){
			mill(player, 7);

			test_definition_t test_ench;
			default_test_definition(&test_ench, TYPE_ENCHANTMENT);
			test_ench.subtype = SUBTYPE_AURA;
			test_ench.subtype_flag = DOESNT_MATCH;
			new_reanimate_all(player, card, player, &test_ench, REANIMATE_DEFAULT);

			test_ench.subtype_flag = MATCH;
			new_reanimate_all(player, card, player, &test_ench, REANIMATE_DEFAULT);
		}
	}

	return planeswalker(player, card, event, 3);
}

int card_ever_watching_threshold(int player, int card, event_t event){
	/* Ever-Watching Threshold	|2|U
	 * Enchantment
	 * Whenever an opponent attacks you and/or a planeswalker you control with one or more creatures, draw a card. */
	store_attackers(player, card, event, 0, 1-player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);

	if( event == EVENT_DAT_ABILITY ){
		draw_a_card(player);
	}

	return global_enchantment(player, card, event);
}

	/* Forge of Heroes	""
	 * Land
	 * |T: Add |C.
	 * |T: Choose target commander that entered the battlefield this turn. Put a +1/+1 counter on it if it's a creature and a loyalty counter on it if it's a planeswalker. */

int card_fury_storm(int player, int card, event_t event){
	/* Fury Storm	|2|R|R
	 * Instant
	 * When you cast this spell, copy it for each time you've cast your commander from the command zone this game. You may choose new targets for the copies.
	 * Copy target instant or sorcery spell. You may choose new targets for the copy. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		twincast(player, card, event, NULL, 0);	//I don't think there's currently a way to have this spell copy a different spell for each storm count; ie. this spell doesn't work exactly right
		if( counterspell_validate(player, card, NULL, 0) && ! check_special_flags(player, card, SF_NOT_CAST) && locate_edh_card(player) > -1 ){
			card_instance_t* instance = get_card_instance(player, card);
			int i;
			for(i=0;i<get_commander_storm_count(player);i++){
				copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if (counterspell_validate(player, card, NULL, 0)){
			card_instance_t* instance = get_card_instance(player, card);
			copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return twincast(player, card, event, NULL, 0);
}

int card_genesis_storm(int player, int card, event_t event){
	/* Genesis Storm	|4|G|G
	 * Sorcery
	 * When you cast this spell, copy it for each time you've cast your commander from the command zone this game.
	 * Reveal cards from the top of your library until you reveal a nonland permanent card. You may put that card onto the battlefield. Then put all cards revealed this way that weren't put onto the battlefield on the bottom of your library in a random order. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_LAND);
	test.type_flag = DOESNT_MATCH;

	card_instance_t* instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 && ! check_special_flags(player, card, SF_NOT_CAST) && locate_edh_card(player) > -1 ){
			int i;
			for(i=0;i<get_commander_storm_count(player);i++){
				reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
			}
			instance->number_of_targets = 1;
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Geode Golem	|5
	 * Artifact Creature - Golem 5/3
	 * Trample
	 * Whenever ~ deals combat damage to a player, you may cast your commander from the command zone without paying its mana cost. (You still pay any additional costs.) */

static int rfg_at_end_of_combat(int player, int card, event_t event){

	if( end_of_combat_trigger(player, card, event, ANYBODY) ){
		card_instance_t *instance = get_card_instance(player, card);
		kill_card(instance->damage_target_player, instance->damage_target_card, KILL_EXILE);
	}

	return 0;
}
int card_gyrus_waker_of_corpses(int player, int card, event_t event){
	/* Gyrus, Waker of Corpses	|X|B|R|G
	 * Legendary Creature - Hydra 0/0
	 * ~ enters the battlefield with a number of +1/+1 counters on it equal to the amount of mana spent to cast it.
	 * Whenever ~ attacks, you may exile target creature card with lesser power from your graveyard. If you do, create a token that's a copy of that card and that's tapped and attacking. 
	 * 	Exile the token at end of combat. */
	check_legend_rule(player, card, event);

	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && affect_me(player, card) &&
			!check_special_flags2(player, card, SF2_FACE_DOWN_DUE_TO_MANIFEST) && !played_for_free(player, card) && !is_token(player, card) ){
		int mp = 3 + x_value + get_updated_casting_cost(player, card, -1, event, 0);	//it looks like mana_paid[] is cleared before here, maybe by charging x
		++hack_silent_counters;
		add_counters(player, card, player, card, COUNTER_P1_P1, mp);
		--hack_silent_counters;
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_DAT_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		scnprintf(this_test.message, 100, "Select target creatrue card with power less than %d", get_power(player, card));
		this_test.power = get_power(player, card);
		this_test.power_flag = F5_POWER_LESSER_THAN_VALUE;

		if( new_special_count_grave(player, &this_test) && !graveyard_has_shroud(player) ){
			int playable[2][count_graveyard(player)];
			memset(playable, -1, sizeof(playable));
			int pc = 0;
			const int *grave = get_grave(player);
			int count = 0;
			while( grave[count] != -1 ){
				if( is_what(-1, grave[count], TYPE_CREATURE) && cards_data[grave[count]].power < get_power(player, card) ){
					playable[0][pc] = grave[count];
					playable[1][pc] = count;
					pc++;
				}
				count++;
			}
			if( count ){
				int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
				if( selected != -1 ){
					int csvid = cards_data[playable[0][selected]].id;
					rfg_card_from_grave(player, playable[1][selected]);

					token_generation_t token;
					default_token_definition(player, card, csvid, &token);
					token.no_sleight = 1;
					token.legacy = 1;
					token.special_code_for_legacy = &rfg_at_end_of_combat;
					token.action = TOKEN_ACTION_ATTACKING;
					generate_token(&token);
				}
				else{
					spell_fizzled = 1;
				}
			}
		}
	}

	return 0;
}

static const char* is_aura_or_equipment(int who_chooses, int player, int card, int source_player, int source_card){

	if( has_subtype(player, card, SUBTYPE_AURA) || has_subtype(player, card, SUBTYPE_EQUIPMENT) )
		return NULL;

	return "must be an aura or equipment.";
}
int card_heavenly_blademaster(int player, int card, event_t event){
	/* Heavenly Blademaster	|5|W
	 * Creature - Angel 3/6
	 * Flying, double strike
	 * When ~ enters the battlefield, you may attach any number of Auras and Equipment you control to it.
	 * Other creatures you control get +1/+1 for each Aura and Equipment attached to ~. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	card_instance_t* instance = get_card_instance(player, card);

	if (event == EVENT_ETB_ABILITY){
		instance->number_of_targets = 0;
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.illegal_abilities = 0;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td.extra = target_predicate_extra(is_aura_or_equipment);
  td.allow_cancel = 2;

		int i;
		for(i=0; i<10; i++){
			if( can_target(&td) && new_pick_target(&td, "Select target Aura or Equipment you control", i, 0 | GS_LITERAL_PROMPT) ){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 1);
			}
			else{
				break;
			}
		}
		for(i=0;i<instance->number_of_targets;i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			if( has_subtype(instance->targets[i].player, instance->targets[i].card, SUBTYPE_AURA) )
				attach_aura_to_target(instance->targets[i].player, instance->targets[i].card, event, player, card);
			else if( has_subtype(instance->targets[i].player, instance->targets[i].card, SUBTYPE_EQUIPMENT) )
				equip_target_creature(instance->targets[i].player, instance->targets[i].card, player, card);
		}
		instance->number_of_targets = 0;
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) && affected_card_controller == player && affected_card != card && !(is_humiliated(instance->targets[0].player, instance->targets[0].card, AL_STATIC)) )
		event_result += (count_auras_enchanting_me(player, card) + equipments_attached_to_me(player, card, EATM_REPORT_TOTAL));

	return 0;
}

	/* Isolated Watchtower	""
	 * Land
	 * |T: Add |C.
	 * |2, |T: Scry 1, then you may reveal the top card of your library. If a basic land card is revealed this way, put it onto the battlefield tapped. Activate this ability only if an opponent controls at least two more lands than you. */
static int is_enchanted_or_enchantment_creature(int unused1, intptr_t unused2, int player, int card){

	if( is_enchanted(player, card) || is_what(player, card, TYPE_ENCHANTMENT) ){
		return 1;
	}

	return 0;
}
int card_kestia_the_cultivator(int player, int card, event_t event){
	/* Kestia, the Cultivator	|1|G|W|U
	 * Legendary Enchantment Creature - Nymph 4/4
	 * Bestow |3|G|W|U (If you cast this card for its bestow cost, it's an Aura spell with enchant creature. It becomes a creature again if it's not attached to a creature.)
	 * Enchanted creature gets +4/+4.
	 * Whenever an enchanted creature or enchantment creature you control attacks, draw a card. */

	check_legend_rule(player, card, event);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.special_selection_function = &is_enchanted_or_enchantment_creature;
		store_attackers(player, card, event, DAT_SEPARATE_TRIGGERS, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, 1);

	if( event == EVENT_DAT_ABILITY ){
		draw_cards(player, 1);
	}

	return new_generic_creature_with_bestow(player, card, event, MANACOST_XGWU(3, 1, 1, 1), 4, 4, 0,0);
}

int card_lord_windgrace(int player, int card, event_t event){
	/* Lord Windgrace	|2|B|R|G
	 * Legendary Planeswalker - Windgrace (5)
	 * +2: Discard a card, then draw a card. If a land card is discarded this way, draw an additional card.
	 * -3: Return up to two target land cards from your graveyard to the battlefield.
	 * -11: Destroy up to six target nonland permanents, then create six 2/2 |Sgreen Cat Warrior creature tokens with |H2forestwalk.
	 * ~ can be your commander. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_ANY);
	this_test.zone = TARGET_ZONE_HAND;

	char msg[50] = "Select a land card.";
	test_definition_t land_test;
	new_default_test_definition(&land_test, TYPE_LAND, msg);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ANY);
	td.illegal_type = TYPE_LAND;
	td.allow_cancel = 3;

	enum{
		CHOICE_DISCARD_DRAW = 1,
		CHOICE_LANDS,
		CHOICE_HEX
	};


	if (event == EVENT_ACTIVATE){
		instance->mode = instance->number_of_targets = 0;
		clear_info(instance, CARD_ID_LORD_WINDGRACE);

		int gy_lands = count_graveyard_by_type(player, TYPE_LAND);
		int p2 = gy_lands > 0 ? (gy_lands > 1 ? 10 : 5) : 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
							"Discard and Draw", 		1,		1, 		+2,
							"Reanimate lands", 			1,							p2, 	-3,
							"Destroy and make cats",	1,							15, 	-11);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_LANDS ){
			instance->number_of_targets = 0;
			int num_selected = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &land_test, 2, &instance->targets[0]);
			set_inst_info(instance, CARD_ID_LORD_WINDGRACE, 0, num_selected);
		}

		if( choice == CHOICE_HEX ){
			int trgs = 0;
			while( can_target(&td) && trgs < 6 ){
					if( new_pick_target(&td, "TARGET_NONLAND_PERMANENT", trgs, 0) ){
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
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;

		if( choice == CHOICE_DISCARD_DRAW ){
			if( hand_count[player] > 0 ){
				if( player == AI ){
					this_test.type = TYPE_LAND;
				}
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				int land_card = is_what(player, selected, TYPE_LAND);
				discard_card(player, selected);
				draw_cards(player, land_card ? 2 : 1);
			} else {
				draw_a_card(player);
			}
		}

		if( choice == CHOICE_LANDS ){
			{
			  int num_selected = inst_info(instance, CARD_ID_LORD_WINDGRACE).data2;
			  if (num_selected <= 0 || graveyard_has_shroud(player))
				return 0;

			  // Move out of graveyard first, then animate one at a time, to prevent strange interactions with Gravedigger, Angel of Glory's Rise, etc.
			  int i, selected, dead[10];
			  for (i = 0; i < 2; ++i)
				if (i < num_selected && (selected = validate_target_from_grave(player, card, player, i)) != -1)
				  {
					dead[i] = get_grave(player)[selected];
					obliterate_card_in_grave(player, selected);
				  }
				else
				  dead[i] = -1;

			  for (i = 0; i < 2; ++i)
				if (dead[i] != -1)
				  {
					int pos = raw_put_iid_on_top_of_graveyard(player, dead[i]);
					increase_trap_condition(player, TRAP_CARDS_TO_GY_FROM_ANYWHERE, -1);	// Since not really putting in graveyard
					reanimate_permanent(player, card, player, pos, REANIMATE_DEFAULT);
				  }
			}
			instance->targets[9].card = -1;
		}

		if( choice == CHOICE_HEX ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_CAT, &token);
			token.qty = 6;
			token.action = TOKEN_ACTION_ADD_SUBTYPE;
			token.action_argument = SUBTYPE_WARRIOR;
			token.color_forced = COLOR_TEST_GREEN;
			token.key_plus = get_hacked_walk(player, card, KEYWORD_FORESTWALK);
			generate_token(&token);
		}
	}

	return planeswalker(player, card, event, 5);
}

int card_loyal_apprentice(int player, int card, event_t event){
	/* Loyal Apprentice	|1|R
	 * Creature - Human Artificer 2/1
	 * Haste
	 * Lieutenant - At the beginning of combat on your turn, if you control your commander, create a 1/1 colorless Thopter artifact creature token with flying. That token gains haste until end of turn. */
	if( (beginning_of_combat(player, card, event, player)) && liutenant(player) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_THOPTER, &token);
		token.action = TOKEN_ACTION_HASTE;
		generate_token(&token);
	}

	return 0;
}

int card_loyal_drake(int player, int card, event_t event){
	/* Loyal Drake	|2|U
	 * Creature - Drake 2/2
	 * Flying
	 * Lieutenant - At the beginning of combat on your turn, if you control your commander, draw a card. */

	if( beginning_of_combat(player, card, event, player) && liutenant(player) ){
		draw_a_card(player);
	}

	return 0;
}

int card_loyal_guardian(int player, int card, event_t event){
	/* Loyal Guardian	|4|G
	 * Creature - Rhino 4/4
	 * Trample
	 * Lieutenant - At the beginning of combat on your turn, if you control your commander, put a +1/+1 counter on each creature you control. */

	if( beginning_of_combat(player, card, event, player) && liutenant(player) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}

	return 0;
}

int card_loyal_subordinate(int player, int card, event_t event){
	/* Loyal Subordinate	|2|B
	 * Creature - Zombie 3/1
	 * Menace
	 * Lieutenant - At the beginning of combat on your turn, if you control your commander, each opponent loses 3 life. */

	menace (player, card, event);

	if( beginning_of_combat(player, card, event, player) && liutenant(player) )
	{
		lose_life(1-player, 3);
	}

	return 0;
}

static int loyal_unicorn_legacy(int player, int card, event_t event){
	card_instance_t* damage = combat_damage_being_prevented(event);
	if( damage && damage->damage_target_card != -1 && damage->damage_target_player == player )
		prevent_damage(affected_card_controller, affected_card, -1);

	card_instance_t* instance = get_card_instance(player, card);
	if( event == EVENT_ABILITIES && affected_card_controller == player && affected_card != instance->targets[0].card && !(is_humiliated(instance->targets[0].player, instance->targets[0].card, AL_STATIC)) )
		special_abilities(affected_card_controller, affected_card, event, SP_KEYWORD_VIGILANCE, instance->targets[0].player, instance->targets[0].card);

	if( eot_trigger(player, card, event) || event == EVENT_CAN_SKIP_TURN )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_loyal_unicorn(int player, int card, event_t event){
	/* Loyal Unicorn	|3|W
	 * Creature - Unicorn 3/4
	 * Vigilance
	 * Lieutenant - At the beginning of combat on your turn, if you control your commander, prevent all combat damage that would be dealt to creatures you control this turn. Other creatures you control gain vigilance until end of turn. */

	if( beginning_of_combat(player, card, event, player) && liutenant(player) ){

		int legacy = create_legacy_effect(player, card, &loyal_unicorn_legacy);
		alternate_legacy_text(1, player, legacy);
		get_card_instance(player, legacy)->targets[0].player = player;
		get_card_instance(player, legacy)->targets[0].card = card;

		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		pump_creatures_until_eot(player, card, player, 2, 0, 0, 0, SP_KEYWORD_VIGILANCE, &test);
	}

	return 0;
}

int card_magus_of_the_balance(int player, int card, event_t event){
	/* Magus of the Balance	|1|W
	 * Creature - Human Wizard 2/2
	 * |4|W, |T, Sacrifice ~: Each player chooses a number of lands they control equal to the number of lands controlled by the player who controls the fewest, then sacrifices the rest. Players discard cards and sacrifice creatures the same way. */

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
				int diff[2][3];
		APNAP(p, {diff[p][0] = count_subtype(p, TYPE_LAND, -1)-count_subtype(1-p, TYPE_LAND, -1);};);
		APNAP(p, {diff[p][1] = hand_count[p]-hand_count[1-p];};);
		APNAP(p, {diff[p][2] = count_subtype(p, TYPE_CREATURE, -1)-count_subtype(1-p, TYPE_CREATURE, -1);};);

		int land_to_sac = diff[player][0] > diff[1-player][0] ? diff[player][0] : diff[1-player][0];
		if( land_to_sac ){
			int sac_player = diff[player][0] > diff[1-player][0] ? player : 1-player;
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
			while( land_to_sac ){
					new_sacrifice(player, card, sac_player, SAC_JUST_MARK, &test);
					land_to_sac--;
			}
			int c;
			for(c=active_cards_count[sac_player]-1; c>-1; c--){
				if( in_play(sac_player, c) && is_what(sac_player, c, TYPE_LAND) && check_state(sac_player, c, STATE_CANNOT_TARGET) ){
					kill_card(sac_player, c, KILL_SACRIFICE);
				}
			}
		}

		int cards_to_discard = diff[player][1] > diff[1-player][1] ? diff[player][1] : diff[1-player][1];
		if( cards_to_discard ){
			int sac_player = diff[player][1] > diff[1-player][1] ? player : 1-player;
			new_multidiscard(sac_player, diff[sac_player][1], 0, player);
		}

		int crit_to_sac = diff[player][2] > diff[1-player][2] ? diff[player][2] : diff[1-player][2];
		if( crit_to_sac ){
			int sac_player = diff[player][2] > diff[1-player][2] ? player : 1-player;
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
			while( crit_to_sac ){
					new_sacrifice(player, card, sac_player, SAC_JUST_MARK, &test);
					crit_to_sac--;
			}
			int c;
			for(c=active_cards_count[sac_player]-1; c>-1; c--){
				if( in_play(sac_player, c) && is_what(sac_player, c, TYPE_CREATURE) && check_state(sac_player, c, STATE_CANNOT_TARGET) ){
					kill_card(sac_player, c, KILL_SACRIFICE);
				}
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_XW(4, 1), 0, NULL, NULL);
}

int card_myth_unbound(int player, int card, event_t event){
	/* Myth Unbound	|2|G
	 * Enchantment
	 * Your commander costs |1 less to cast for each time it's been cast from the command zone this game.
	 * Whenever your commander is put into the command zone from anywhere, draw a card. */
	if( event == EVENT_COMMANDER_TO_COMMAND_ZONE )
		draw_a_card(player);

	return global_enchantment(player, card, event);
}

int card_nesting_dragon(int player, int card, event_t event){
	/* Nesting Dragon	|3|R|R
	 * Creature - Dragon 5/4
	 * Flying
	 * Landfall - Whenever a land enters the battlefield under your control, create a 0/2 |Sred Dragon Egg creature token with defender and "When this creature dies, create a 2/2 |Sred Dragon creature token with flying and '|R: This creature gets +1/+0 until end of turn.'" */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY )
		generate_token_by_id(player, card, CARD_ID_DRAGON_EGG);

	return 0;
}

	/* Night Incarnate	|4|B
	 * Creature - Elemental 3/4
	 * Deathtouch
	 * When ~ leaves the battlefield, all creatures get -3/-3 until end of turn.
	 * Evoke |3|B (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters the battlefield.) */

	/* Nylea's Colossus	|6|G
	 * Enchantment Creature - Giant 6/6
	 * Constellation - Whenever ~ or another enchantment enters the battlefield under your control, double target creature's power and toughness until end of turn. */

int card_octopus_umbra(int player, int card, event_t event){
	/* Octopus Umbra	|3|U|U
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature has base power and toughness 8/8 and has "Whenever this creature attacks, you may tap target creature with power 8 or less."
	 * Totem armor (If enchanted creature would be destroyed, instead remove all damage from it and destroy this Aura.) */

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		store_attackers(player, card, event, 0, p, c, NULL);

		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 1);

		if( event == EVENT_DAT_ABILITY ){
			target_definition_t td;
			default_target_definition(p, c, &td, TYPE_CREATURE);
			td.power_requirement = 8 | TARGET_PT_LESSER_OR_EQUAL;

			get_card_instance(p, c)->number_of_targets = 0;

			if( new_pick_target(&td, "Select target creature with power 8 or less", 0, 1 | GS_LITERAL_PROMPT) ){
				tap_card(get_card_instance(p, c)->targets[0].player, get_card_instance(p, c)->targets[0].card);
			}
		}
	}

	if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( event == EVENT_POWER && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			set_base_pt(8);
		}
		if( event == EVENT_TOUGHNESS && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			set_base_pt(8);
		}
	}

	return totem_armor(player, card, event, 0, 0, 0, 0);
}

	/* Primordial Mist	|4|U
	 * Enchantment
	 * At the beginning of your end step, you may manifest the top card of your library. (Put it onto the battlefield face down as a 2/2 creature. Turn it face up any time for its mana cost if it's a creature card.)
	 * Exile a face-down permanent you control face up: You may play that card this turn. (You still pay its costs. Timing rules still apply.) */

	/* Ravenous Slime	|2|G
	 * Creature - Ooze 1/1
	 * ~ can't be blocked by creatures with power 2 or less.
	 * If a creature an opponent controls would die, instead exile it and put a number of +1/+1 counters equal to that creature's power on ~. */

	/* Reality Scramble	|2|R|R
	 * Sorcery
	 * Put target permanent you own on the bottom of your library. Reveal cards from the top of your library until you reveal a card that shares a card type with that permanent. Put that card onto the battlefield and the rest on the bottom of your library in a random order.
	 * Retrace (You may cast this card from your graveyard by discarding a land card in addition to paying its other costs.) */

int card_retrofitter_foundry(int player, int card, event_t event){
	/* Retrofitter Foundry	|1
	 * Artifact
	 * |3: Untap ~.
	 * |2, |T: Create a 1/1 colorless Servo artifact creature token.
	 * |1, |T, Sacrifice a Servo: Create a 1/1 colorless Thopter artifact creature token with flying.
	 * |T, Sacrifice a Thopter: Create a 4/4 colorless Construct artifact creature token. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_UNTAP = 1,
		CHOICE_SERVO,
		CHOICE_THOPTER,
		CHOICE_CONSTRUCT
	};

	test_definition_t test_servo;
	char servo_buffer[50];
	scnprintf(servo_buffer, 50, " Select a Servo to sacrifice");
	new_default_test_definition(&test_servo, TYPE_ANY, servo_buffer);
	test_servo.subtype = SUBTYPE_SERVO;

	test_definition_t test_thopter;
	char thopter_buffer[50];
	scnprintf(thopter_buffer, 50, " Select a Thopter to sacrifice");
	new_default_test_definition(&test_thopter, TYPE_ANY, thopter_buffer);
	test_thopter.subtype = SUBTYPE_THOPTER;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL) && new_can_sacrifice_as_cost(player, card, &test_servo) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) && new_can_sacrifice_as_cost(player, card, &test_thopter) )
			return 1;
		return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int legal[5] = { 0,
							player == AI ? generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_TAPPED, MANACOST_X(3), 0, NULL, NULL) : generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(3), 0, NULL, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL),
							generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL, 0, &test_servo, 0),
							generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test_thopter, 0)
						};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Untap Retrofitter Foundry", legal[1], is_tapped(player, card) ? 20 : 0,
							"Create a Servo", legal[2], 5,
							"Create a Thopter", legal[3], 10,
							"Create a Construct", legal[4], 15);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_UNTAP )
			return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
		if( choice == CHOICE_SERVO )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
		if( choice == CHOICE_THOPTER )
			return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, NULL, "Select a a Servo to sacrifice", 0, &test_servo, 0);
		if( choice == CHOICE_CONSTRUCT )
			return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_LITERAL_PROMPT, MANACOST0, 0, NULL, "Select a a Thopter to sacrifice", 0, &test_thopter, 0);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		switch( choice ){
				case( CHOICE_UNTAP ):
						untap_card(instance->parent_controller, instance->parent_card);
					break;
				case( CHOICE_SERVO ):
						generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_SERVO);
					break;
				case( CHOICE_THOPTER ):
						generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_THOPTER);
					break;
				case( CHOICE_CONSTRUCT ):
					{
						token_generation_t token;
						default_token_definition(instance->parent_controller, instance->parent_card, CARD_ID_CONSTRUCT, &token);
						token.pow = token.tou = 4;
						generate_token(&token);
					}
					break;
				default:
					break;
		}
	}

	return 0;
}

int card_saheelis_directive(int player, int card, event_t event){
	/* Saheeli's Directive	|X|R|R|R
	 * Sorcery
	 * Improvise (Each artifact you tap after you're done activating mana abilities pays for |1.)
	 * Reveal the top X cards of your library. You may put any number of artifact cards with converted mana cost X or less from among them onto the battlefield. Then put all cards revealed this way that weren't put onto the battlefield into your graveyard. */
	if( !IS_GS_EVENT(player, card, event) )
		return improvise(player, card, event);

	if( event == EVENT_CAN_CAST || (event == EVENT_CHANGE_TARGET) ){
		improvise(player, card, event);
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}


	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		improvise(player, card, event);
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		if( spell_fizzled != 1 ){
			card_instance_t *instance = get_card_instance( player, card );
			ai_modifier += (instance->info_slot < 6 ? -48 : (instance->info_slot * 12));
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL){
		card_instance_t *instance = get_card_instance( player, card );
		int max = MIN(count_deck(player), instance->info_slot);
		if( max ){
			int gc_flag = grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_DECK);
			show_deck( player, deck_ptr[player], max, "Cards revealed by Saheeli's Directive", 0, str_Done );
			if( ! gc_flag ){
				int deck_copy[max];
				int i;
				for(i=0; i<max; i++){
					deck_copy[i] = deck_ptr[player][0];
					remove_card_from_deck(player, 0);
				}
				int amount = max;
				char msg[100];
				scnprintf(msg, 100, "Select an artifact card with CMC <= %d.", max);
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ARTIFACT, msg);
				test.cmc = max + 1;
				test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
				while( amount ){
						int selected = select_card_from_zone(player, player, deck_copy, amount, 0, AI_MAX_VALUE, -1, &test);
						if( selected == -1 ){
							break;
						}
						if( is_what(-1, deck_copy[selected], TYPE_CREATURE) && gc_flag ){
							continue;
						}
						int card_added = add_card_to_hand(player, deck_copy[selected]);
						set_special_flags(player, card_added, SF_PLAYED_FROM_DECK);
						put_into_play(player, card_added);
						for(i=selected; i<(amount-1); i++){
							deck_copy[i] = deck_copy[i+1];
						}
						amount--;
				}
				if( amount ){
					for(i=0; i<amount; i++){
						raw_put_iid_on_top_of_deck(player, deck_copy[i]);
					}
					mill(player, amount);
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_saheeli_the_gifted(int player, int card, event_t event){
	/* Saheeli, the Gifted	|2|U|R
	 * Legendary Planeswalker - Saheeli (4)
	 * +1: Create a 1/1 colorless Servo artifact creature token.
	 * +1: The next spell you cast this turn costs |1 less to cast for each artifact you control as you cast it.
	 * -7: For each artifact you control, create a token that's a copy of it. Those tokens gain haste. Exile those tokens at the beginning of the next end step.
	 * ~ can be your commander. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t test;
	default_test_definition(&test, TYPE_ARTIFACT);

	enum{
		CHOICE_SERVO = 1,
		CHOICE_COST,
		CHOICE_COPIES
	};

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		test.state = STATE_TAPPED;
		int p = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Create a Servo", 				1,		3, 		+1,
							"Your next spell costs less", 	1,		p, 		+1,
							"Copy your artifacts",			1,		p*2, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_SERVO ){
			generate_token_by_id(player, card, CARD_ID_SERVO);
		}

		if( choice == CHOICE_COST ){
			int card_added = generate_reserved_token_by_id(player, CARD_ID_SPECIAL_EFFECT);
			card_instance_t* leg = get_card_instance(player, card_added);
			leg->targets[0].card = SE_MODIFY_NEXT_SPELL_COST | SE_END_AT_EOT;
			leg->targets[0].player = player;
			leg->targets[1].card = get_id(instance->parent_controller, instance->parent_card);
			put_into_play(player, card_added);
		}

		if( choice == CHOICE_COPIES ){
			int c;
			char marked[151];
			memset(marked, 0, sizeof(marked));
			for (c = 0; c < active_cards_count[player]; ++c)
				if (in_play(player, c) && is_what(player, c, TYPE_ARTIFACT))
					marked[c] = 1;

			for (c = 0; c < active_cards_count[player]; ++c)
				if (marked[c]){
					token_generation_t token;
					copy_token_definition(instance->parent_controller, instance->parent_card, &token, player, c);
					token.legacy = 1;
					token.special_code_for_legacy = &haste_and_remove_eot;
					generate_token(&token);
				}
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_skull_storm(int player, int card, event_t event){
	/* Skull Storm	|7|B|B
	 * Sorcery
	 * When you cast this spell, copy it for each time you've cast your commander from the command zone this game.
	 * Each opponent sacrifices a creature. Each opponent who can't loses half their life, rounded up. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 && ! check_special_flags(player, card, SF_NOT_CAST) && locate_edh_card(player) > -1 ){
			int i;
			for(i=0;i<get_commander_storm_count(player);i++){
				if( new_can_sacrifice(player, card, 1-player, &test) )
					new_sacrifice(player, card, 1-player, SAC_NO_CANCEL | SAC_CAUSED, &test);
				else{
					lose_life(1-player, round_up_value(life[1-player]));
				}
			}
			instance->number_of_targets = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( new_can_sacrifice(player, card, 1-player, &test) ){
			new_sacrifice(player, card, 1-player, SAC_NO_CANCEL | SAC_CAUSED, &test);
		}
		else{
			lose_life(1-player, round_up_value(life[1-player]));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Sower of Discord	|4|B|B
	 * Creature - Demon 6/6
	 * Flying
	 * As ~ enters the battlefield, choose two players.
	 * Whenever damage is dealt to one of the chosen players, the other chosen player also loses that much life. */

	/* Tawnos, Urza's Apprentice	|U|R
	 * Legendary Creature - Human Artificer 1/3
	 * Haste
	 * |U|R, |T: Copy target activated or triggered ability you control from an artifact source. You may choose new targets for the copy. (Mana abilities can't be targeted.) */

int card_thantis_the_warweaver(int player, int card, event_t event){
	/* Thantis, the Warweaver	|3|B|R|G
	 * Legendary Creature - Spider 5/5
	 * Vigilance, reach
	 * All creatures attack each combat if able.
	 * Whenever a creature attacks you or a planeswalker you control, put a +1/+1 counter on ~. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		all_must_attack_if_able(current_turn, event, -1);
	}
	
	store_attackers(player, card, event, DAT_SEPARATE_TRIGGERS, 1-player, -1, NULL);

	dat_ability(player, card, event, DAT_SEPARATE_TRIGGERS | RESOLVE_TRIGGER_MANDATORY, 1);

	if( event == EVENT_DAT_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	return 0;
}

int card_treasure_nabber(int player, int card, event_t event){
	/* Treasure Nabber	|2|R
	 * Creature - Goblin Rogue 3/2
	 * Whenever an opponent taps an artifact for mana, gain control of that artifact until the end of your next turn. */
	if( event == EVENT_TAP_CARD && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) && affected_card_controller == 1-player && tapped_for_mana_color > -1 && (cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].extra_ability & EA_MANA_SOURCE) && !(is_humiliated(player, card, AL_TRIG)) )
		gain_control_until_eoyt(player, card, affected_card_controller, affected_card);
	return 0;
	}

	/* Turntimber Sower	|2|G
	 * Creature - Elf Druid 3/3
	 * Whenever one or more land cards are put into your graveyard from anywhere, create a 0/1 |Sgreen Plant creature token.
	 * |G, Sacrifice three creatures: Return target land card from your graveyard to your hand. */

int card_tuvasa_the_sunlit(int player, int card, event_t event){
	/* Tuvasa the Sunlit	|G|W|U
	 * Legendary Creature - Merfolk Shaman 1/1
	 * ~ gets +1/+1 for each enchantment you control.
	 * Whenever you cast your first enchantment spell each turn, draw a card. */
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && get_stormenchantment_count(player) == 1 ){
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ENCHANTMENT, NULL, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		draw_a_card(player);
	}

	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) )
		event_result += count_subtype(player, TYPE_ENCHANTMENT, -1);

	return 0;
}

int card_varchild_betrayer_of_kjeldor(int player, int card, event_t event){
	/* Varchild, Betrayer of Kjeldor	|2|R
	 * Legendary Creature - Human Knight 3/3
	 * Whenever ~ deals combat damage to a player, that player creates that many 1/1 |Sred Survivor creature tokens.
	 * Survivors your opponents control can't block, and they can't attack you or a planeswalker you control.
	 * When ~ leaves the battlefield, gain control of all Survivors. */
	check_legend_rule(player, card, event);
	int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_REPORT_DAMAGE_DEALT);
	if( result ){
		card_instance_t *instance = get_card_instance(player, card);
		int amount = BYTE0(instance->targets[16].player) + BYTE1(instance->targets[16].player);
		instance->targets[16].player = 0;
		token_generation_t token;
		default_token_definition(instance->parent_controller, instance->parent_card, CARD_ID_SURVIVOR, &token);
		token.t_player = 1-player;
		token.qty = amount;
		generate_token(&token);
	}

	if( event == EVENT_ABILITIES && affected_card_controller == 1-player && has_subtype(affected_card_controller, affected_card, SUBTYPE_SURVIVOR) ){
			cannot_attack(affected_card_controller, affected_card, event);
			cannot_block(affected_card_controller, affected_card, event);
	}

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_SURVIVOR;
		new_manipulate_all(player, card, ANYBODY, &test, ACT_GAIN_CONTROL);
	}

	return 0;
}

int card_varina_lich_queen(int player, int card, event_t event){
	/* Varina, Lich Queen	|1|W|U|B
	 * Legendary Creature - Zombie Wizard 4/4
	 * Whenever you attack with one or more Zombies, draw that many cards, then discard that many cards. You gain that much life.
	 * |2, Exile two cards from your graveyard: Create a tapped 2/2 |Sblack Zombie creature token. */
	check_legend_rule(player, card, event);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_ZOMBIE;

		store_attackers(player, card, event, 0, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);

	if( event == EVENT_DAT_ABILITY ){
		int att_zomb = get_card_instance(player, card)->info_slot;
		draw_cards(player, att_zomb);
		new_multidiscard(player, att_zomb, 0, player);
		gain_life(player, att_zomb);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE && count_graveyard(player) > 1 ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			char msg[100] = "Select a card to exile.";
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, msg);
			if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) > -1 ){
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 1, AI_MIN_VALUE, &this_test);
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		token_generation_t token;
		default_token_definition(instance->parent_controller, instance->parent_card, CARD_ID_ZOMBIE, &token);
		token.action = TOKEN_ACTION_TAPPED;
		generate_token(&token);
	}

	return 0;
}

static int vedalken_humiliation(int player, int card, event_t event){
	if( event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
		if( !in_play(player, card) || ! in_play(affected_card_controller, affected_card) )
			return 0;

		if (affected_card_controller == player || !is_what(affected_card_controller, affected_card, TYPE_CREATURE))
			return 0;

		if (event == EVENT_POWER){
			set_base_pt(1);
		}
		else if (event == EVENT_TOUGHNESS){
			set_base_pt(1);
		}
		else if (event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
			event_result |= (KEYWORD_RECALC_CHANGE_TYPE|KEYWORD_RECALC_TOUGHNESS|KEYWORD_RECALC_POWER|KEYWORD_RECALC_ABILITIES|KEYWORD_RECALC_SET_COLOR);
			card_instance_t* aff = get_card_instance(affected_card_controller, affected_card);
			aff->state &= ~STATE_VIGILANCE;
			event_result &= ~KEYWORD_REAL_KEYWORDS;
			aff->ext->sp_keywords &= ~(SP_KEYWORD_REAL_KEYWORDS|SP_KEYWORD_UNBLOCKABLE|SP_KEYWORD_CANNOT_BLOCK|SP_KEYWORD_MUST_ATTACK|SP_KEYWORD_MUST_BE_BLOCKED|SP_KEYWORD_LURE|SP_KEYWORD_MUST_BLOCK);
			humiliate(player, card, affected_card_controller, affected_card, 1);
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_vedalken_humiliator(int player, int card, event_t event){
	/* Vedalken Humiliator	|3|U
	 * Creature - Vedalken Wizard 3/4
	 * Metalcraft - Whenever ~ attacks, if you control three or more artifacts, creatures your opponents control lose all abilities and have base power and toughness 1/1 until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_DAT_ABILITY && metalcraft(player, card) ){
		create_legacy_effect(player, card, &vedalken_humiliation);
	}

	return 0;
}

int card_whiptongue_hydra(int player, int card, event_t event){
	/* Whiptongue Hydra	|5|G
	 * Creature - Lizard Hydra 4/4
	 * Reach
	 * When ~ enters the battlefield, destroy all creatures with flying. Put a +1/+1 counter on ~ for each creature destroyed this way. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		int result = new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
		add_1_1_counters(player, card, player, card, result);
	}

	return 0;
}

	/* Windgrace's Judgment	|3|B|G
	 * Instant
	 * For any number of opponents, destroy target nonland permanent that player controls. */

static int effect_xantcha(int player, int card, event_t event ){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_XANTCHA_SLEEPER_AGENT ){
				kill_card(player, card, KILL_EXILE);
			}
			if( ! in_play(instance->targets[0].player, instance->targets[0].card) ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->targets[0].player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->targets[0].player;
		int c = instance->targets[0].card;

		if( event == EVENT_CAN_ACTIVATE ){
			if( can_use_activated_abilities(p, c) ){
				int cless = get_cost_mod_for_activated_abilities(p, c, MANACOST_X(3));
				if( has_mana_multi(player, MANACOST_X(cless)) ){
					return 1;
				}
			}
		}

		if( event == EVENT_ACTIVATE ){
			int cless = get_cost_mod_for_activated_abilities(p, c, MANACOST_X(3));
			charge_mana_multi(player, MANACOST_X(cless));
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			lose_life(p, 2);
			draw_a_card(player);
		}
	}

	return 0;
}
int card_xantcha_sleeper_agent(int player, int card, event_t event){
	/* Xantcha, Sleeper Agent	|1|B|R
	 * Legendary Creature - Minion 5/5
	 * As ~ enters the battlefield, an opponent of your choice gains control of it.
	 * ~ attacks each combat if able and can't attack its owner or planeswalkers its owner controls.
	 * |3: ~'s controller loses 2 life and you draw a card. Any player may activate this ability. */
	check_legend_rule(player, card, event);
	if( event == EVENT_RESOLVE_SPELL )
		give_control_of_self(player, card);

	if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		if( player != get_owner(player, card) ){
			cannot_attack(player, card, event);
		}
	}

	if( !(is_humiliated(player, card, AL_STATIC)) )
		attack_if_able(player, card, event);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) && in_play(player, card)){
		int p;
		int c;
		int found = 0;
		for(p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == effect_xantcha ){
						if( (inst->targets[0].player == player && inst->targets[0].card == card) )
						{
							if( p == player ){
								kill_card(p, c, KILL_EXILE);
							}
							else{
								found = 1;
								if( p == 1 ){
									break;
								}
							}
						}
					}
				}
			}
		}
		if( ! found ){
			int fake = add_card_to_hand(1-player, instance->internal_card_id);
			int legacy = create_legacy_activate(1-player, fake, &effect_xantcha);
			card_instance_t *leg = get_card_instance(1-player, legacy);
			leg->targets[0].player = player;
			leg->targets[0].card = card;
			leg->number_of_targets = 1;
			obliterate_card(1-player, fake);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		lose_life(player, 2);
		draw_a_card(player);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
}

int card_yennett_cryptic_sovereign(int player, int card, event_t event){
	/* Yennett, Cryptic Sovereign	|2|W|U|B
	 * Legendary Creature - Sphinx 3/5
	 * Flying, vigilance, menace
	 * Whenever ~ attacks, reveal the top card of your library. If that card's converted mana cost is odd, you may cast it without paying its mana cost. Otherwise, draw a card. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	menace(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_DAT_ABILITY ){
		int *deck = deck_ptr[player];
		show_deck( player, deck, 1, "Here's the first card of the deck", 0, str_Done );
		int cmc = get_cmc_by_internal_id(deck[0]);
		if( 2*(cmc/2) != cmc ){
			int id = cards_data[deck[0]].id;
			card_ptr_t* c_me = cards_ptr[ id ];
			char buffer[50];
			scnprintf(buffer, 50, " Play %s\n Pass", c_me->name);
			int choice = do_dialog(player, player, card, -1, -1, buffer, 0);
			if( choice == 0 ){
				play_card_in_deck_for_free(player, player, 0);
			}
			else{
				draw_a_card(player);
			}
		}
		else{
			draw_a_card(player);
		}
	}

	return 0;
}

int card_yuriko_the_tigers_shadow(int player, int card, event_t event){
	/* Yuriko, the Tiger's Shadow	|1|U|B
	 * Legendary Creature - Human Ninja 1/3
	 * Commander ninjutsu |U|B (|U|B, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand or the command zone tapped and attacking.)
	 * Whenever a Ninja you control deals combat damage to a player, reveal the top card of your library and put that card into your hand. Each opponent loses life equal to that card's converted mana cost. */
	check_legend_rule(player, card, event);
	if( event == EVENT_DEAL_DAMAGE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_NINJA;
		check_damage_test(player, -1, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRACE_DAMAGED_PLAYERS,
							player, card, 0, &test);
	}

	int i, result = resolve_damage_trigger(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE, player, card);
	for(i=0;i<result;i++){
		if( deck_ptr[player][0] != -1 ){
			int iid = deck_ptr[player][0];
			remove_card_from_deck(player, 0);
			reveal_card_iid(player, card, iid);
			add_card_to_hand(player, iid);
			lose_life(1-player, get_cmc_by_internal_id(iid));
		}
	}
	return ninjutsu(player, card, event, MANACOST_UB(1, 1), CARD_ID_YURIKO_THE_TIGERS_SHADOW);
}

