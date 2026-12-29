#include "manalink.h"

// Functions
static int control_an_untapped_land(int player){
	int i;
	for(i=0; i<2; i++){
		if( player == i || player == 2 ){
			int count = 0;
			while( count < active_cards_count[i] ){
					if( in_play(i, count) && is_what(i, count, TYPE_LAND) && ! is_tapped(i, count) ){
						return 1;
					}
					count++;
			}
		}
	}
	return 0;
}


// Cards
int card_abolish(int player, int card, event_t event){
	/*
	  Abolish |1|W|W
	  Instant
	  You may discard a Plains card rather than pay ~'s mana cost.
	  Destroy target artifact or enchantment.
	*/

	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a Plains card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_PLAINS;	// can't hack in time
		if( check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else{
			get_card_instance(player, card)->info_slot = 0;
		}
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, "Select a Plains card.");
	this_test.zone = TARGET_ZONE_HAND;
	this_test.subtype = SUBTYPE_PLAINS;	// can't hack in time

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->info_slot == 1 ){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				choice = do_dialog(player, player, card, -1, -1, " Discard a Plains card\n Play normally\n Cancel", 1);
			}

			if( choice == 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
					td.allow_cancel = 0;
				}
				else{
					spell_fizzled = 1;
				}
			}
			else if( choice == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				spell_fizzled = 1;
			}
			if( spell_fizzled == 1 ){
				return 0;
			}
		}
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_alexi_zephyr_mage(int player, int card, event_t event){
	/*
	Alexi, Zephyr Mage |3|U|U
	Legendary Creature - Human Spellshaper 3/3, 3UU (5)
	{X}{U}, {T}, Discard two cards: Return X target creatures to their owners' hands.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 1 ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(1), 0, &td, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		int trgs = 0;
		while( has_mana_for_activated_ability(player, card, MANACOST_XU(trgs, 1)) && can_target(&td) ){
				if( new_pick_target(&td, "TARGET_CREATURE", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		if( trgs == 0 ){
			spell_fizzled = 1;
		}
		else{
			int i;
			for(i=0; i<trgs; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
			instance->number_of_targets = trgs;
			charge_mana_for_activated_ability(player, card, MANACOST_XU(trgs, 1));
			if( spell_fizzled != 1 ){
				tap_card(player, card);
				multidiscard(player, 2, 0);
				instance->info_slot = trgs;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i;
		for(i=0; i<instance->info_slot; i++){
			if( validate_target(player, card, &td, i) ){
				bounce_permanent(instance->targets[i].player, instance->targets[i].card);
			}
		}
	}

	return 0;
}

int card_aura_fracture(int player, int card, event_t event){
	/*
	Aura Fracture |2|W
	Enchantment
	Sacrifice a land: Destroy target enchantment.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ENCHANTMENT",
															0, &test, 0);
}

int card_avatar_of_hope(int player, int card, event_t event)
{
	/* CARD_ID_AVATAR_OF_HOPE	975
	Avatar of Hope	|6|W|W
	Creature - Avatar 4/9
	If you have 3 or less life, ~ costs |6 less to cast.
	Flying
	~ can block any number of creatures. */

	// 415910
	if (event == EVENT_MODIFY_COST && life[player] <= 3){
		COST_COLORLESS -= 6;
	}

	creature_can_block_additional(player, card, event, 255);

	return 0;
}

int card_avatar_of_fury(int player, int card, event_t event){
	/* CARD_ID_AVATAR_OF_FURY	4796
	Avatar of Fury	|6|R|R
	Creature - Avatar 6/6
	If an opponent controls seven or more lands, ~ costs |6 less to cast.
	Flying
	|R: ~ gets +1/+0 until end of turn. */

	if( event == EVENT_MODIFY_COST ){
		if( count_subtype(1-player, TYPE_LAND, -1) > 6 ){
			COST_COLORLESS-=6;
		}
	}

	return generic_shade(player, card, event, 0, MANACOST_R(1), 1, 0, 0, 0);
}

int card_avatar_of_might(int player, int card, event_t event){
	/* CARD_ID_AVATAR_OF_MIGHT	4797
	Avatar of Might	|6|G|G
	Creature - Avatar 8/8
	If an opponent controls at least four more creatures than you, ~ costs |6 less to cast.
	Trample (This creature can deal excess combat damage to defending player or planeswalker while attacking.) */

	if( event == EVENT_MODIFY_COST ){
		if( count_subtype(1-player, TYPE_CREATURE, -1)-count_subtype(player, TYPE_CREATURE, -1) > 3){
			COST_COLORLESS-=6;
		}
	}

	return 0;
}

int card_avatar_of_will(int player, int card, event_t event){
	/* CARD_ID_AVATAR_OF_WILL	4798
	Avatar of Will	|6|U|U
	Creature - Avatar 5/6
	If an opponent has no cards in hand, ~ costs |6 less to cast.
	Flying */

	if( event == EVENT_MODIFY_COST ){
		if( hand_count[1-player] < 1 ){
			COST_COLORLESS-=6;
		}
	}

	return 0;
}

int card_avatar_of_wOE(int player, int card, event_t event){
	/* CARD_ID_AVATAR_OF_WOE	4799
	Avatar of Woe	|6|B|B
	Creature - Avatar 6/5
	If there are ten or more creature cards total in all graveyards, ~ costs |6 less to cast.
	Fear (This creature can't be blocked except by artifact creatures and/or black creatures.)
	|T: Destroy target creature. It can't be regenerated. */

	fear(player, card, event);

	if( event == EVENT_MODIFY_COST ){
		if( count_graveyard_by_type(1-player, TYPE_CREATURE)+count_graveyard_by_type(player, TYPE_CREATURE) > 9){
			COST_COLORLESS-=6;
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_blessed_wind(int player, int card, event_t event){
	/* CARD_ID_BLESSED_WIND	4801
	Blessed Wind	|7|W|W
	Sorcery
	Target player's life total becomes 20. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = ANYBODY;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
		if( spell_fizzled != 1 ){
			if( instance->targets[0].player == player ){
				ai_modifier += ((20-life[player]) * 8);
			}
			if( instance->targets[0].player == 1-player ){
				ai_modifier += ((life[1-player]-20) * 8);
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			set_life_total(instance->targets[0].player, 20);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_branded_brawlers(int player, int card, event_t event){
	/* CARD_ID_BRANDED_BRAWLERS	4804
	Branded Brawlers	|R
	Creature - Human Soldier 2/2
	~ can't attack if defending player controls an untapped land.
	~ can't block if you control an untapped land. */

	if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && control_an_untapped_land(1-player))
		event_result = 1;

	if (event == EVENT_BLOCK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && control_an_untapped_land(player))
		event_result = 1;

	return 0;
}

int card_calming_verses(int player, int card, event_t event){
	/* CARD_ID_CALMING_VERSE	4806
	Calming Verse	|3|G
	Sorcery
	Destroy all enchantments you don't control. Then, if you control an untapped land, destroy all enchantments you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ENCHANTMENT);
		new_manipulate_all(player, card, 1-player, &this_test, ACT_KILL_DESTROY);
		if( control_an_untapped_land(player) ){
			new_manipulate_all(player, card, player, &this_test, ACT_KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_chimeric_idol(int player, int card, event_t event){
	/* CARD_ID_CHIMERIC_IDOL	4809
	Chimeric Idol	|3
	Artifact
	|0: Tap all lands you control. ~ becomes a 3/3 Turtle artifact creature until end of turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, player, &this_test, ACT_TAP);
		int legacy = artifact_animation(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
							1, 3, 3, 0, 0);
		get_card_instance(instance->parent_controller, legacy)->targets[9].card = SUBTYPE_TURTLE;
	}

	return generic_activated_ability(player, card, event, GAA_TYPE_CHANGE, MANACOST0, 0, NULL, NULL);
}

int card_citadel_of_pain(int player, int card, event_t event){
	/* CARD_ID_CITADEL_OF_PAIN	4810
	Citadel of Pain	|2|R
	Enchantment
	At the beginning of each player's end step, ~ deals X damage to that player, where X is the number of untapped lands he or she controls. */

	if( eot_trigger(player, card, event) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.state = STATE_TAPPED;
		this_test.state_flag = 1;
		int amount = check_battlefield_for_special_card(player, card, current_turn, 4, &this_test);
		if( amount > 0 ){
			damage_player(current_turn, amount, player, card);
		}
	}

	return global_enchantment(player, card, event);
}

int card_coastal_hornclaw(int player, int card, event_t event){
	/*
	  Coastal Hornclaw |4|U
	  Creature - Bird 3/3
	  Sacrifice a land: ~ gains flying until end of turn.
	*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, KEYWORD_FLYING, 0);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

int card_denying_wind(int player, int card, event_t event){
	/* CARD_ID_DENYING_WIND	4815
	Denying Wind	|7|U|U
	Sorcery
	Search target player's library for up to seven cards and exile them. Then that player shuffles his or her library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			this_test.no_shuffle = 1;

			int amount = MIN(7, count_deck(instance->targets[0].player));

			while( amount > 0 ){
					scnprintf(this_test.message, 100, "Select a card to exile (%d left)", amount);
					if( new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_DECK, TUTOR_RFG, 0, AI_MAX_VALUE, &this_test) > -1 ){
						amount--;
					}
					else{
						break;
					}
			}
			shuffle(instance->targets[0].player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

static int token_generated_by_me(int player, int card, int tok_player, int tok_card){
	if( ! is_token(tok_player, tok_card) ){
		return 0;
	}
	card_instance_t *instance = get_card_instance(tok_player, tok_card);
	if( instance->damage_source_player > -1 ){
		if( instance->damage_source_player == player && instance->damage_source_card == card ){
			return 1;
		}
	}
	return 0;
}

int card_dual_nature(int player, int card, event_t event){
	/*
	Dual Nature English |4|G|G
	Whenever a nontoken creature enters the battlefield, its controller puts a token that's a copy of that creature onto the battlefield.
	Whenever a nontoken creature leaves the battlefield, exile all tokens with the same name as that creature.
	When ~ leaves the battlefield, exile all tokens put onto the battlefield with ~.
	*/
	if( ! is_humiliated(player, card, AL_TRIG) ){
		test_definition_t this_test1;
		default_test_definition(&this_test1, TYPE_CREATURE);
		this_test1.type_flag = F1_NO_TOKEN;

		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test1, player, card);

		if( event == EVENT_ETB_ABILITY ){
			int id = get_id(trigger_cause_controller, trigger_cause);

			token_generation_t token;
			default_token_definition(player, card, id, &token);
			token.t_player = trigger_cause_controller;
			token.legacy = 1;
			token.special_code_for_legacy = &empty;
			generate_token(&token);
		}

		if( trigger_condition == TRIGGER_LEAVE_PLAY && affect_me( player, card ) &&
		   reason_for_trigger_controller == affected_card_controller )
		{
			int trig = 0;
			int id = get_card_name(trigger_cause_controller, trigger_cause);
			if( id != -1 ){ //If a face-down card leaves play, Double Nature will trigger but won't do nothing as it has no name
				if( is_what(trigger_cause_controller, trigger_cause, TYPE_CREATURE) && ! is_token(trigger_cause_controller, trigger_cause) ){
					trig = 1;
				}

				if( trig > 0 ){
					if(event == EVENT_TRIGGER){
						event_result |= RESOLVE_TRIGGER_MANDATORY;
					}
					else if(event == EVENT_RESOLVE_TRIGGER){
							test_definition_t this_test;
							default_test_definition(&this_test, TYPE_CREATURE);
							this_test.type_flag = F1_IS_TOKEN;
							this_test.id = id;
							new_manipulate_all(player, card, 2, &this_test, ACT_KILL_EXILE);
					}
				}
			}
		}

		leaves_play(player, card, event, 1, 0);

		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			int i;
			for(i=0; i<2; i++){
				int p = i == 0 ? player : 1-player;
				int c;
				for(c=active_cards_count[p]-1; c > -1; c--){
					if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
						if( token_generated_by_me(player, card, p, c) ){
							kill_card(p, c, KILL_EXILE);
						}
					}
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_entangler(int player, int card, event_t event)
{
	/* CARD_ID_ENTANGLER	4821
	Entangler	|2|W|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature can block any number of creatures. */

    attached_creature_can_block_additional(player, card, event, 255);

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

  return vanilla_aura(player, card, event, player);
}

int card_foil(int player, int card, event_t event){
	/* CARD_ID_FOIL	4830
	Foil	|2|U|U
	Instant
	You may discard |Han Island card and another card rather than pay ~'s mana cost.
	Counter target spell. */

	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select an Island card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_ISLAND;	// can't hack in time
		if( hand_count[player] > 1 && check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			get_card_instance( player, card )->info_slot = 1;
		}
		else{
			get_card_instance( player, card )->info_slot = 0;
		}
	}

	if( event == EVENT_CAN_CAST ){
		return counterspell(player, card, event, NULL, 0);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select an Island card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_ISLAND;	// can't hack in time
		if( ! played_for_free(player, card) && ! is_token(player, card) && get_card_instance( player, card )->info_slot == 1 ){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				choice = do_dialog(player, player, card, -1, -1, " Discard an Island + another card\n Play normally\n Cancel", 1);
			}

			if( choice == 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
					discard(player, 0, player);
				}
				else{
					spell_fizzled = 1;
				}
			}
			else if( choice == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				spell_fizzled = 1;
				return 0;
			}
		}
		if( spell_fizzled != 1 ){
			counterspell(player, card, event, NULL, 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		return counterspell(player, card, event, NULL, 0);
	}

	return 0;
}

int card_greel_mind_raker(int player, int card, event_t event){
	/* CARD_ID_GREEL_MIND_RAKER	4835
	Greel, Mind Raker	|3|B|B
	Legendary Creature - Horror Spellshaper 3/3
	|X|B, |T, Discard two cards: Target player discards X cards at random. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 1 ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_B(1), 0, &td, NULL);;
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier += (((hand_count[1-player]-hand_count[player])-2)*8);
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_XB(-1, 1), 0, &td, "TARGET_PLAYER");
		if( spell_fizzled != 1 ){
			multidiscard(player, 2, 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			new_multidiscard(instance->targets[0].player, instance->info_slot, DISC_RANDOM, player);
		}
	}

	return 0;
}

int card_gulf_squid(int player, int card, event_t event){
	/* CARD_ID_GULF_SQUID	4836
	Gulf Squid	|3|U
	Creature - Squid Beast 2/2
	When ~ enters the battlefield, tap all lands target player controls. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER", 0, 0) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_TAP);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_heightened_awareness(int player, int card, event_t event){
	/* CARD_ID_HEIGHTENED_AWARENESS	4838
	Heightened Awareness	|3|U|U
	Enchantment
	As ~ enters the battlefield, discard your hand.
	At the beginning of your draw step, draw an additional card. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (hand_count[player] < 2 ? 48 : -12);
	}

	if( current_turn == player && event == EVENT_DRAW_PHASE && ! is_humiliated(player, card, AL_TRIG) ){
		event_result++;
	}

	if( event == EVENT_RESOLVE_SPELL && ! is_humiliated(player, card, AL_TRIG) ){
		discard_all(player);
	}

	return basic_spell(player, card, event);
}

int card_lesser_gargadon(int player, int card, event_t event){
	/*
	  Lesser Gargadon |2|R|R
	  Creature - Beast 6/4
	  Whenever ~ attacks or blocks, sacrifice a land.
	*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY  || (blocking(player, card, event) && !is_humiliated(player, card, AL_TRIG)) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
		new_sacrifice(player, card, player, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}

	return 0;
}

int card_infernal_genesis(int player, int card, event_t event){
	/* CARD_ID_INFERNAL_GENESIS	4840
	Infernal Genesis	|4|B|B
	Enchantment
	At the beginning of each player's upkeep, that player puts the top card of his or her library into his or her graveyard.
	Then he or she creates X 1/1 |Sblack Minion creature tokens, where X is that card's converted mana cost. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int *deck = deck_ptr[current_turn];
		if( deck[0] != -1 ){
			int cmc = get_cmc_by_id(cards_data[deck[0]].id);
			mill(current_turn, 1);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_MINION, &token);
			token.t_player = current_turn;
			token.pow = token.tou = 1;
			token.qty = cmc;
			generate_token(&token);
		}
	}

	return global_enchantment(player, card, event);
}

int card_jolrael_empress_of_beasts(int player, int card, event_t event){
	/* CARD_ID_JOLRAEL_EMPRESS_OF_BEASTS	4844
	Jolrael, Empress of Beasts	|3|G|G
	Legendary Creature - Human Spellshaper 3/3
	|2|G, |T, Discard two cards: All lands target player controls become 3/3 creatures until end of turn. They're still lands. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] >= 2 ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XG(2, 1), 0, &td, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XG(2, 1), 0, &td, "TARGET_PLAYER");
		if( spell_fizzled != 1 ){
			multidiscard(player, 2, 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			land_animation2(instance->parent_controller, instance->parent_card, instance->targets[0].player, -1, 1, 3, 3, 0, 0, 0, &this_test);
		}
	}

	return 0;
}

int card_keldon_firebombers(int player, int card, event_t event){
	/*
	Keldon Firebombers |3|R|R
	Creature - Human Soldier 3/3
	When ~ enters the battlefield, each player sacrifices all lands he or she controls except for three.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int lands_to_sacrifice[2] = {count_subtype(0, TYPE_LAND, -1)-3, count_subtype(1, TYPE_LAND, -1)-3};
		APNAP(p,{
					if( lands_to_sacrifice[p] > 0 ){
						test_definition_t test;
						default_test_definition(&test, TYPE_LAND);
						test.qty = lands_to_sacrifice[p];
						scnprintf(test.message, 100, "Select %d land%s to sacrifice.", lands_to_sacrifice[p],
									lands_to_sacrifice[p] > 1 ? "s" : "");
						new_sacrifice(player, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test);
					}
				}
		);
	}

	return 0;
}

int card_latulla_keldon_overseer(int player, int card, event_t event){
	/* Latulla, Keldon Overseer	|3|R|R	0x20087f7
	 * Legendary Creature - Human Spellshaper 3/3
	 * |X|R, |T, Discard two cards: ~ deals X damage to any target. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] >= 2 ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(-1, 1), 0, &td, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(-1, 1), 0, &td, "TARGET_ANY");
		if( spell_fizzled != 1 ){
			multidiscard(player, 2, 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, instance->info_slot);
		}
	}

	return 0;
}

int card_mageta_the_lion(int player, int card, event_t event){
	/* CARD_ID_MAGETA_THE_LION	4851
	Mageta the Lion	|3|W|W
	Legendary Creature - Human Spellshaper 3/3
	|2|W|W, |T, Discard two cards: Destroy all creatures except for ~. Those creatures can't be regenerated. */

	check_legend_rule(player, card, event);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] >= 2 ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2, 2), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2, 2), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			multidiscard(player, 2, 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		new_manipulate_all(instance->parent_controller, instance->parent_card, 2, &this_test, ACT_KILL_BURY);
	}

	return 0;
}

int card_mungha_wurm(int player, int card, event_t event){
	/* CARD_ID_MUNGHA_WURM	4858
	Mungha Wurm	|2|G|G
	Creature - Wurm 6/5
	You can't untap more than one land during your untap step. */

	if( current_turn == player ){
		untap_only_one_permanent_type(player, card, event, ANYBODY, TYPE_LAND);
	}

	return 0;
}

int card_overburden(int player, int card, event_t event){
	/* CARD_ID_OVERBURDEN	4862
	Overburden	|1|U
	Enchantment
	Whenever a player puts a nontoken creature onto the battlefield, that player returns a land he or she controls to its owner's hand. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;

		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		td.illegal_abilities = 0;
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = trigger_cause_controller;
		td.who_chooses = trigger_cause_controller;

		card_instance_t *instance = get_card_instance(player, card);

		if( new_pick_target(&td, "Select a land you control to bounce.", 0, 0 | GS_LITERAL_PROMPT)  ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

// pigmy razorback -> vanilla

int card_panic_attack(int player, int card, event_t event){
	/*
	  Panic Attack |2|R
	  Sorcery
	  Up to three target creatures can't block this turn.
	*/

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int i;
		for(i = 0; i < instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				pump_ability_until_eot(player, card, instance->targets[i].player, instance->targets[i].card, 0,0, 0,SP_KEYWORD_CANNOT_BLOCK);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 3, NULL);
}

int card_plague_wind(int player, int card, event_t event){
	/*
	  Plague Wind |7|B|B
	  Sorcery
	  Destroy all creatures you don't control. They can't be regenerated.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_manipulate_all(player, card, 1-player, &this_test, ACT_KILL_BURY);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_rethink(int player, int card, event_t event){
	/* Rethink	|2|U
	 * Instant
	 * Counter target spell unless its controller pays |X, where X is its converted mana cost. */

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, get_cmc(instance->targets[0].player, instance->targets[0].card));
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

int card_reveille_squad(int player, int card, event_t event){
	/*
	Reveille Squad |2|W|W
	Creature - Human Rebel 3/3
	Whenever one or more creatures attack you, if ~ is untapped, you may untap all creatures you control.
	*/
	if( ! is_tapped(player, card) ){
		store_attackers(player, card, event, DAT_ATTACKS_PLAYER, 1-player, -1, NULL);
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 1);
	}
	
	if ( event == EVENT_DAT_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &test, ACT_UNTAP);
	}
	
	return 0;
}

int card_rhystic_circle(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_CIRCLE	4872
	Rhystic Circle	|2|W|W
	Enchantment
	|1: Any player may pay |1. If no one does, the next time a source of your choice would deal damage to you this turn, prevent that damage.*/

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( !(land_can_be_played & LCBP_DAMAGE_PREVENTION) ){
		return activate_next_damage_shield(player, card, event, CARD_ID_RHYSTIC_CIRCLE);
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.extra = damage_card;
	td1.required_type = 0;
	td1.special = TARGET_SPECIAL_DAMAGE_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			int prevent = 1;
			if( has_mana(1-player, COLOR_ANY, 1) ){
				charge_mana(1-player, COLOR_ANY, 1);
				if( spell_fizzled != 1 ){
					prevent = 0;
				}
			}
			if( prevent ){
				prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION | GAA_LITERAL_PROMPT, MANACOST_X(1), 0,
									&td1, "Select target damage card attached to a player.");
}

int card_rhystic_deluge(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_DELUGE	4873
	Rhystic Deluge	|2|U
	Enchantment
	|U: Tap target creature unless its controller pays |1. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			int tap = 1;
			if( has_mana(instance->targets[0].player, COLOR_COLORLESS, 1) ){
				int ai_choice = instance->targets[0].player != player ? 0 : 1;
				int choice = do_dialog(instance->targets[0].player, player, card, -1, -1, " Pay 1\n Pass", ai_choice);
				if( ! choice ){
					charge_mana(instance->targets[0].player, COLOR_COLORLESS, 1);
					if( spell_fizzled != 1 ){
						tap = 0;
					}
				}
			}
			if( tap == 1 ){
				tap_card(instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_U(1), 0, &td1, "TARGET_CREATURE");
}

int card_rhystic_study(int player, int card, event_t event){
	/*CARD_ID_RHYSTIC_STUDY	4877
	Rhystic Study	|2|U
	Enchantment
	Whenever an opponent casts a spell, you may draw a card unless that player pays |1. */

	sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_AI(player), TYPE_ANY, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		charge_mana(1-player, COLOR_ANY, 1);
		if( spell_fizzled == 1 ){
			draw_cards(player, 1);
		}
	}

	return global_enchantment(player, card, event);
}

int card_rhystic_tutor(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_TUTOR	4879
	Rhystic Tutor	|2|B
	Sorcery
	Unless any player pays |2, search your library for a card, put that card into your hand, then shuffle your library. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier +=(has_mana(1-player, COLOR_COLORLESS, 2) ? -96 : 96);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		charge_mana(1-player, COLOR_COLORLESS, 2);
		if( spell_fizzled == 1 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card.");
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_searing_wind(int player, int card, event_t event){
	/* Searing Wind	|8|R	0x2008824
	 * Instant
	 * ~ deals 10 damage to any target. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 10);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

static int shield_dancer_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_PREVENT_DAMAGE ){
			card_instance_t *source = get_card_instance(affected_card_controller, affected_card);
			if( damage_card == source->internal_card_id && source->info_slot > 0 ){
				if( (source->token_status & (STATUS_COMBAT_DAMAGE | STATUS_FIRST_STRIKE_DAMAGE)) &&
					source->damage_target_player == instance->targets[1].player &&
					source->damage_target_card == instance->targets[1].card &&
					source->damage_source_player == p &&
					source->damage_source_card == c )
				{
					source->damage_target_player = p;
					source->damage_target_card = c;
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_shield_dancer(int player, int card, event_t event){
	/*
	Shield Dancer |2|W
	Creature - Human Rebel 1/3
	{2}{W}: The next time target attacking creature would deal combat damage to Shield Dancer this turn, that creature deals that damage
		to itself instead.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(2, 1), 0, &td, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_XW(2, 1), 0,
		                           &td, "Select target attacking creature.");
		if( spell_fizzled != 1 ){
			if( instance->targets[0].player == 1-player && instance->targets[0].card == instance->blocking ){
				ai_modifier += 48;
			}
			else{
				ai_modifier -= 48;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &shield_dancer_effect,
														instance->targets[0].player, instance->targets[0].card);
			card_instance_t *trg = get_card_instance(player, legacy);
			trg->targets[1].player = instance->parent_controller;
			trg->targets[1].card = instance->parent_card;
			trg->number_of_targets = 2;
		}
	}

	return 0;
}

int card_snag(int player, int card, event_t event){
	/* CARD_ID_SNAG	4890
	Snag	|3|G
	Instant
	You may discard |Ha Forest card rather than pay ~'s mana cost.
	Prevent all combat damage that would be dealt by unblocked creatures this turn. */

	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a Forest card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_FOREST;	// can't hack in time

		if( check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			get_card_instance( player, card )->info_slot = 1;
		}
		else{
			get_card_instance( player, card )->info_slot = 0;
		}
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! played_for_free(player, card) && ! is_token(player, card) && get_card_instance( player, card )->info_slot == 1 ){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				choice = do_dialog(player, player, card, -1, -1, " Discard a Forest\n Play normally\n Cancel", 1);
			}

			if( choice == 0 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Select a Forest card.");
				this_test.zone = TARGET_ZONE_HAND;
				this_test.subtype = SUBTYPE_FOREST;	// can't hack in time

				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
				}
				else{
					spell_fizzled = 1;
				}
			}
			else if( choice == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		fog_special(player, card, ANYBODY, FOG_COMBAT_DAMAGE_ONLY | FOG_UNBLOCKED_CREATURES_ONLY);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_spiketail_drake2(int player, int card, event_t event){
	/* Spiketail Drake	|3|U|U
	 * Creature - Drake 3/3
	 * Flying
	 * Sacrifice ~: Counter target spell unless its controller pays |3. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, 0);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		counterspell_resolve_unless_pay_x(player, card, &td, 0, 3);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_SPELL_ON_STACK, MANACOST0, 0, &td, NULL);
}

int card_spiketail_hatchling(int player, int card, event_t event){
	/* Spiketail Hatchling	|1|U
	 * Creature - Drake 1/1
	 * Flying
	 * Sacrifice ~: Counter target spell unless its controller pays |1. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, 0);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		counterspell_resolve_unless_pay_x(player, card, &td, 0, 1);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_SPELL_ON_STACK, MANACOST0, 0, &td, NULL);
}

int card_spitting_spider(int player, int card, event_t event){
	/*
	  Spitting Spider English |3|G|G
	  Creature - Spider 3/5
	  Reach (This creature can block creatures with flying.)
	  Sacrifice a land: ~ deals 1 damage to each creature with flying.
	*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test2;
		default_test_definition(&test2, TYPE_CREATURE);
		test2.keyword = KEYWORD_FLYING;
		new_damage_all(instance->parent_controller, instance->parent_card, ANYBODY, 1, 0, &test2);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

int card_spore_frog(int player, int card, event_t event){
	/* CARD_ID_SPORE_FROG	4894
	Spore Frog	|G
	Creature - Frog 1/1
	Sacrifice ~: Prevent all combat damage that would be dealt this turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		fog_effect(player, card);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_squirrel_wrangler(int player, int card, event_t event){
	/* Squirrel Wrangler	|2|G|G
	 * Creature - Human Druid 2/2
	 * |1|G, Sacrifice a land: Put two 1/1 |Sgreen Squirrel creature tokens onto the battlefield.
	 * |1|G, Sacrifice a land: Squirrel creatures get +1/+1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XG(1, 1), 0, NULL, NULL, 0, &test, 0);
	}

	if(event == EVENT_ACTIVATE ){
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Generate 2 Squirrels", 1, 5,
							"Pump your Squirrels", count_subtype(player, TYPE_CREATURE, SUBTYPE_SQUIRREL)*2, 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XG(1, 1), 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			generate_tokens_by_id(instance->parent_controller, instance->parent_card, CARD_ID_SQUIRREL, 2);
		}
		if( instance->info_slot == 2 ){
			pump_subtype_until_eot(instance->parent_controller, instance->parent_card, 2, SUBTYPE_SQUIRREL, 1, 1, 0, 0);
		}
	}

	return 0;
}

int card_sword_dancer(int player, int card, event_t event){
	/*
	  Sword Dancer |1|W
	  Creature - Human Rebel 1/2
	  {W}{W}: Target attacking creature gets -1/-0 until end of turn.
	*/
	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, -1, 0);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_W(2), 0,
									&td, "Select target attacking creature.");
}

int card_thrive(int player, int card, event_t event){
	/*
	Thrive |X|G
	Sorcery
	Put a +1/+1 counter on each of X target creatures.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.allow_cancel = 2; //"Done" button

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( (played_for_free(player, card) || is_token(player, card)) && ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			return 0;
		}
		int diff = true_get_updated_casting_cost(player, card, -1, event, -1);
		int max = has_mana(player, COLOR_ANY, 1) - diff;
		if( check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			max = instance->info_slot;
		}
		int trgs = 0;
		while( can_target(&td) && trgs < max ){
				if( new_pick_target(&td, "TARGET_CREATURE", trgs, 0) ){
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
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			charge_mana(player, COLOR_COLORLESS, trgs + diff);
			if( spell_fizzled != 1 ){
				instance->info_slot = trgs;
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->info_slot; i++){
			if( validate_target(player, card, &td, i) ){
				add_1_1_counter(player, card, instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_troublesome_spirit(int player, int card, event_t event){
	/* CARD_ID_TROUBLESOME_SPIRIT	4905
	Troublesome Spirit	|2|U|U
	Creature - Spirit 3/4
	Flying
	At the beginning of your end step, tap all lands you control. */

	if( current_turn == player && eot_trigger(player, card, event) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, player, &this_test, ACT_TAP);
	}

	return 0;
}

// veteran brawlers --> branded brawlers

int card_vitalizing_wind(int player, int card, event_t event){
	/* CARD_ID_VITALIZING_WIND	4910
	Vitalizing Wind	|8|G
	Instant
	Creatures you control get +7/+7 until end of turn. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (count_subtype(player, TYPE_CREATURE, -1) * 16);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 7, 7, 0, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_well_of_discovery(int player, int card, event_t event){
	/* CARD_ID_WELL_OF_DISCOVERY	4912
	Well of Discovery	|6
	Artifact
	At the beginning of your end step, if you control no untapped lands, draw a card. */

	if(current_turn == player && trigger_condition == TRIGGER_EOT &&  affect_me(player, card ) && reason_for_trigger_controller == player){
		if( ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_TRIG) ){
			if(event == EVENT_TRIGGER){
				event_result |= 2;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					draw_cards(player, 1);
			}
		}
	}
	return 0;
}

int card_well_of_life(int player, int card, event_t event){
	/* CARD_ID_WELL_OF_LIFE	4913
	Well of Life	|4
	Artifact
	At the beginning of your end step, if you control no untapped lands, you gain 2 life. */

	if( current_turn == player && trigger_condition == TRIGGER_EOT &&  affect_me(player, card ) && reason_for_trigger_controller == player){
		if( ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_TRIG) ){
			if(event == EVENT_TRIGGER){
				event_result |= 2;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					gain_life(player, 2);
			}
		}
	}

	return 0;
}

int card_whip_sergeant(int player, int card, event_t event){
	/* CARD_ID_WHIP_SERGEANT	4914
	Whip Sergeant	|2|R
	Creature - Human Soldier 2/1
	|R: Target creature gains haste until end of turn. (It can attack this turn.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			ai_modifier_for_haste_granting_effects(player, card);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player,  instance->targets[0].card, 0, 0, 0, SP_KEYWORD_HASTE);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_CREATURE");
}

int card_wild_might(int player, int card, event_t event){
	/* CARD_ID_WILD_MIGHT	4916
	Wild Might	|1|G
	Instant
	Target creature gets +1/+1 until end of turn. That creature gets an additional +4/+4 until end of turn unless any player pays |2. */

	if(event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player,  instance->targets[0].card, 1, 1);
			charge_mana(1-instance->targets[0].player, COLOR_COLORLESS, 2);
			if( spell_fizzled == 1 ){
				pump_until_eot_merge_previous(player, card, instance->targets[0].player,  instance->targets[0].card, 4, 4);
			}
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}
	int pump = ! has_mana(1-player, COLOR_ANY, 1) ? 5 : 1;
	return vanilla_instant_pump(player, card, event, ANYBODY, player, pump, pump, 0, 0);
}

int card_withdraw(int player, int card, event_t event){
	/* CARD_ID_WITHDRAW	4920
	Withdraw	|U|U
	Instant
	Return target creature to its owner's hand. Then return another target creature to its owner's hand unless its controller pays |1. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			bounce_permanent(instance->targets[0].player,  instance->targets[0].card);
		}
		if( validate_target(player, card, &td, 1) ){
			charge_mana(instance->targets[1].player, COLOR_ANY, 1);
			if( spell_fizzled == 1 ){
				bounce_permanent(instance->targets[1].player,  instance->targets[1].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 2, NULL);
}

// Continue to code the rest Prophesy cards

int card_living_terrain(int player, int card, event_t event){
	/* CARD_ID_LIVING_TERRAIN	1072
	Living Terrain	|2|G|G
	Enchantment - Aura
	Enchant land
	Enchanted land is a 5/6 |Sgreen Treefolk creature that's still a land. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	attached_is_additional_subtype(player, card, event, SUBTYPE_TREEFOLK);
	attached_is_additional_color(player, card, event, COLOR_TEST_GREEN);

	return generic_animating_aura(player, card, event, &td, "TARGET_LAND", 5, 6, 0, 0);
}

int card_agent_of_shauku(int player, int card, event_t event){
	/* CARD_ID_AGENT_OF_SHAUKU	4792
	Agent of Shauku	|1|B
	Creature - Human Mercenary 1/1
	|1|B, Sacrifice a land: Target creature gets +2/+0 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_sacrifice_type_as_cost(player, 1, TYPE_LAND) ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XB(1, 1), 0, &td, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XB(1, 1), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			if( current_phase == PHASE_DECLARE_BLOCKERS ){
				ai_modifier += 24;
			}
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td)  ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, 0);
		}
	}

	return 0;
}

int card_barbed_field(int player, int card, event_t event){
	/* CARD_ID_BARBED_FIELD	4800
	Barbed Field	|2|R|R
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: This land deals 1 damage to any target." */

	if( ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		target_definition_t td;
		default_target_definition(p, c, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.preferred_controller = 1-player;

		if( event == EVENT_CAN_ACTIVATE ){
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 0;
			if( pick_target(&td, "TARGET_ANY") ){
				return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(p, c, &td, 0) ){
				card_instance_t *land = get_card_instance(p, c);
				damage_creature(land->targets[0].player, land->targets[0].card, 1, player, card);
			}
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	return aura_literal_prompt(player, card, event, &td, "Select target land.");
}

int card_bog_elemental(int player, int card, event_t event){
	/* CARD_ID_BOG_ELEMENTAL	4802
	Bog Elemental	|3|B|B
	Creature - Elemental 5/4
	Protection from |Swhite
	At the beginning of your upkeep, sacrifice ~ unless you sacrifice a land. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test2;
		new_default_test_definition(&test2, TYPE_LAND, "Select a land to sacrifice.");

		int sac = 1;
		if( new_sacrifice(player, card, player, 0, &test2) ){
			sac = 0;
		}
		if( sac ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}
	return 0;
}

int card_bog_glider(int player, int card, event_t event){
	/* CARD_ID_BOG_GLIDER	4803
	Bog Glider	|2|B
	Creature - Human Mercenary 1/1
	Flying
	|T, Sacrifice a land: Search your library for a Mercenary permanent card with mana value 2 or less, put it onto the battlefield, then shuffle. */

	if( !IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Mercenary card");
	test.subtype = SUBTYPE_MERCENARY;
	test.cmc = 3;
	test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &test);
	}
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, TYPE_LAND, NULL, 0);
}

/* CARD_ID_BRUTAL_SUPPRESSION	4805
Brutal Suppression	|R
Enchantment
Activated abilities of nontoken Rebels cost an additional "Sacrifice a land" to activate. */

int card_celestial_convergence(int player, int card, event_t event){
	/* CARD_ID_CELESTIAL_CONVERGENCE	4807
	Celestial Convergence	|2|W|W
	Enchantment
	~ enters the battlefield with seven omen counters on it.
	At the beginning of your upkeep, remove an omen counter from ~. If there are no omen counters on ~, the player with the highest life total wins the game.
	 If two or more players are tied for highest life total, the game is a draw. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_OMEN, 7);
	upkeep_trigger_ability(player, card, event, player);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
		remove_counter(player, card, player, card, COUNTER_OMEN);

	if (event == EVENT_STATIC_EFFECTS && in_play(player, card))
	{
	  card_instance_t* inst = get_card_instance(player, card);
	  if (count_counters(player, card, COUNTER_OMEN) > 0)
		inst->info_slot = CARD_ID_CELESTIAL_CONVERGENCE;
	  else if (inst->info_slot == CARD_ID_CELESTIAL_CONVERGENCE)	// had counters previously; doesn't anymore
		{
		  if (is_humiliated(player, card, AL_STATIC))
			inst->info_slot = 0;	// so it doesn't trigger later when it stops being humiliated
		  else if( life[player] > life[1-player] ){
				lose_the_game(1-player);
		  }
		  else if( life[player] < life[1-player] ){
			  lose_the_game(player);
		  }
		  else if( life[player] == life[1-player] ){
			  lose_the_game(ANYBODY);
		  }
		}
	}

	if( event == EVENT_SHOULD_AI_PLAY ){
		if( life[HUMAN] < life[IS_AI(player)] )
			ai_modifier += 24;
	}

	return global_enchantment(player, card, event);
}

int card_chilling_apparition(int player, int card, event_t event){
	/* CARD_ID_CHILLING_APPARITION	4808
	Chilling Apparition	|2|B
	Creature - Spirit 1/1
	|B: Regenerate ~.
	Whenever ~ deals combat damage to a player, that player discards a card. */

	whenever_i_deal_damage_to_a_player_he_discards_a_card(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE, 0);
	return regeneration(player, card, event, MANACOST_B(1));
}

int card_coffin_puppets(int player, int card, event_t event){
	/* CARD_ID_COFFIN_PUPPETS	4811
	Coffin Puppets	|3|B|B
	Creature - Zombie 3/3
	Sacrifice two lands: Return ~ from your graveyard to the battlefield. Activate only during your upkeep and only if you control |Ha Swamp. */

	test_definition_t test_food;
	new_default_test_definition(&test_food, TYPE_LAND, "Select a land to sacrifice");
	test_food.qty = 2;

	if( event == EVENT_GRAVEYARD_ABILITY && check_battlefield_for_subtype(player, TYPE_LAND, SUBTYPE_SWAMP) &&
		generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE,
														  GAA_ONLY_ON_UPKEEP|GAA_IN_YOUR_TURN, MANACOST0, 0, NULL, NULL, 0, &test_food, 0) )
	{
		return GA_RETURN_TO_PLAY;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_ACTIVATE, GAA_IN_YOUR_TURN, MANACOST0, 0, NULL, NULL, 0, &test_food, 0);
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

int card_copper_leaf_angel(int player, int card, event_t event){
	/* CARD_ID_COPPER_LEAF_ANGEL	4812
	Copper-Leaf Angel	|5
	Artifact Creature - Angel 2/2
	Flying
	|T, Sacrifice X lands: Put X +1/+1 counters on ~. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test2;
	new_default_test_definition(&test2, TYPE_LAND, "");

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( new_can_sacrifice_as_cost(player, card, &test2) )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int devoured[151];
		int dc = 0;
		int to_devour = IS_AI(player) ? 3 + internal_rand(10) : 151;
		while( new_can_sacrifice_as_cost(player, card, &test2) ){
				int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test2);
				if( !sac ){
					break;
					return 0;
				}
				else{
					devoured[dc] = BYTE3(sac);
					dc++;
					if( dc == to_devour ){
						break;
					}
				}
		}
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		int count = dc-1;
		while( count > -1 ){
				if( spell_fizzled != 1 ){
					kill_card(player, devoured[count], KILL_SACRIFICE);
					instance->info_slot++;
				}
				else
					state_untargettable(player, devoured[count],0);
				count--;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		add_1_1_counters(player, card, instance->parent_controller, instance->parent_card, instance->info_slot);
	}

	return 0;
}

int lose_2_life_unless_pay_2(int player, int card, event_t event){ // works but charge_mana_while_resolving() doesn't show the correct card.
	if( event == EVENT_RESOLVE_TRIGGER ){
		card_instance_t *dmg = get_card_instance(player, card);

		if( has_mana(dmg->damage_target_player, COLOR_ANY, 2) ){
			if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, dmg->damage_target_player, COLOR_ANY, 2) )
			{
				kill_card(player, card, KILL_EXILE);
				return 0;
			}
			else{
				lose_life(dmg->damage_target_player, 2);
			}
		}
		else{
			lose_life(dmg->damage_target_player, 2);
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

void death_charmer_effect(intptr_t player, intptr_t card, int t_player, int t_card){
	create_targetted_legacy_effect(player, card, &lose_2_life_unless_pay_2, t_player, t_card);
}

int card_death_charmer(int player, int card, event_t event){
	/* CARD_ID_DEATH_CHARMER	4814
	Death Charmer	|2|B
	Creature - Worm Mercenary 2/2
	Whenever ~ deals combat damage to a creature, that creature's controller loses 2 life unless they pay |2. */

	if( ! is_humiliated(player, card, AL_TRIG) ){
		for_each_creature_damaged_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE, &death_charmer_effect, player, card);
	}
	return 0;
}

int card_despoil(int player, int card, event_t event){ // also code for Spreading Rot
	/* CARD_ID_DESPOIL	4816
	Despoil	|3|B
	Sorcery
	Destroy target land. Its controller loses 2 life. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			lose_life(instance->targets[0].player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

int card_devastate(int player, int card, event_t event){
	/* CARD_ID_DEVASTATE	4817
	Devastate	|3|R|R
	Sorcery
	Destroy target land. ~ deals 1 damage to each creature and each player. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			new_damage_all(player, card, ANYBODY, 1, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

int card_elephant_token(int player, int card, event_t event){
	/* CARD_ID_ELEPHANT
	Elephant	""(token)
	Creature - Elephant 100/100
	"This creature's power and toughness are each equal to the number of creature cards in its controller's graveyard."*/

	if (card == -1){
		return 0;
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) &&
		get_special_infos(player, card) == 66)
	{
		set_characteristic_pt(count_graveyard_by_type(player, TYPE_CREATURE));
	}

	return generic_token(player, card, event);
}

int card_elephant_resurgence(int player, int card, event_t event){
	/* CARD_ID_ELEPHANT_RESURGENCE	4819
	Elephant Resurgence	|1|G
	Sorcery
	Each player creates a |Sgreen Elephant creature token.
	 Those creatures have "This creature's power and toughness are each equal to the number of creature cards in its controller's graveyard." */

	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p, {
					token_generation_t token;
					default_token_definition(player, card, CARD_ID_ELEPHANT, &token);
					token.special_infos = 66;
					token.pow = token.tou = 16384;
					token.t_player = p;
					generate_token(&token);
		};);

		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

static int endbringers_revel_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_ENDBRINGERS_REVEL ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

		if( event == EVENT_CAN_ACTIVATE ){
			if( any_in_graveyard_by_type(ANYBODY, TYPE_CREATURE) && ! graveyard_has_shroud(ANYBODY) &&
				granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(4), 0, NULL, NULL) )
			{
				return 1;
			}
		}

		if( event == EVENT_ACTIVATE ){
			granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				select_target_from_either_grave(player, card, 0, AI_MAX_CMC, AI_MAX_CMC, &test, 1, 2);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int selected = validate_target_from_grave_source(player, card, instance->targets[1].player, 2);
			if( selected != -1 ){
				from_grave_to_hand(instance->targets[1].player, selected, TUTOR_HAND);
			}
		}

	}

	return 0;
}

int card_endbringers_revel(int player, int card, event_t event){
	/* CARD_ID_ENDBRINGERS_REVEL	4820
	Endbringer's Revel	|2|B
	Enchantment
	|4: Return target creature card from a graveyard to its owner's hand. Any player may activate this ability but only as a sorcery. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == endbringers_revel_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &endbringers_revel_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if( selected != -1 ){
			from_grave_to_hand(instance->targets[0].player, selected, TUTOR_HAND);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(4), 0, NULL, NULL,
														  0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);
}

static int excavation_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_EXCAVATION ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_CAN_ACTIVATE ){
			if( can_sacrifice_type_as_cost(player, 1, TYPE_LAND) ){
			   if( granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(1), 0, NULL, NULL) ){
				   return 1;
			   }
			}
		}
		if( event == EVENT_ACTIVATE ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
			int sac = new_sacrifice(p, c, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac){
				cancel = 1;
				return 0;
			}
			granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			}
			else{
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			draw_a_card(player);
		}
	}

	return 0;
}

int card_excavation(int player, int card, event_t event){
	/* CARD_ID_EXCAVATION	4822
	Excavation	|1|U
	Enchantment
	|1, Sacrifice a land: Draw a card. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == excavation_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &excavation_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_sacrifice_type_as_cost(player, 1, TYPE_LAND) ){
			return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_X(1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		generic_activated_ability(player, card, event, GAA_NONE, MANACOST_X(1), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_a_card(player);
	}

	return 0;
}

int card_excise(int player, int card, event_t event){
	/* CARD_ID_EXCISE	4823
	Excise	|X|W
	Instant
	Exile target attacking creature unless its controller pays |X. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( has_mana(instance->targets[0].player, COLOR_ANY, instance->info_slot) ){
				if( charge_mana_while_resolving(player, card, event, instance->targets[0].player, COLOR_ANY, instance->info_slot) )
				{

				}
				else{
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
				}
			}
			else{
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target attacking creature.", 1, NULL);
}

int card_fault_riders(int player, int card, event_t event){
	/* CARD_ID_FAULT_RIDERS	4824
	Fault Riders	|2|R
	Creature - Human Soldier 2/2
	Sacrifice a land: ~ gets +2/+0 and gains first strike until end of turn. Activate only once each turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && card_fault_riders(player, card, EVENT_CAN_ACTIVATE) && !is_humiliated(player, card, AL_STATIC) ){
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
		check_abilities_power += 2;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								2, 0, KEYWORD_FIRST_STRIKE, 0);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_ONCE_PER_TURN, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

int card_fen_stalker(int player, int card, event_t event){
	/* CARD_ID_FEN_STALKER	4825
	Fen Stalker	|3|B
	Creature - Nightstalker 3/2
	~ has fear as long as you control no untapped lands. (It can't be blocked except by artifact creatures and/or black creatures.) */

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_STATIC) ){
		fear(player, card, event);
	}
	return 0;
}

int card_fickle_efreet(int player, int card, event_t event){
	/* CARD_ID_FICKLE_EFREET	4826
	Fickle Efreet	|3|R
	Creature - Efreet 5/2
	Whenever ~ attacks or blocks, flip a coin at end of combat. If you lose the flip, an opponent gains control of ~. */

	if( (event == EVENT_DECLARE_ATTACKERS && is_attacking(player, card)) || (blocking(player, card, event) && !is_humiliated(player, card, AL_TRIG)) ){
		get_card_instance(player, card)->targets[1].card = 66;
	}

	if( get_card_instance(player, card)->targets[1].card == 66 && end_of_combat_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		if( ! flip_a_coin(player, card) ){
			get_card_instance(player, card)->targets[1].card = 0; // so it doesn't retrigger the coin flip for opponent if you lose the coin flip
			give_control_of_self(player, card);
		}
		get_card_instance(player, card)->targets[1].card = 0;
	}

	return 0;
}

int card_flameshot(int player, int card, event_t event){
	/* CARD_ID_FLAMESHOT	4827
	Flameshot	|3|R
	Sorcery
	You may discard |Ha Mountain card rather than pay this spell's mana cost.
	~ deals 3 damage divided as you choose among one, two, or three target creatures. */

	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a Mountain card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_MOUNTAIN;	// can't hack in time
		if( check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else{
			get_card_instance(player, card)->info_slot = 0;
		}
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, "Select a Mountain card.");
	this_test.zone = TARGET_ZONE_HAND;
	this_test.subtype = SUBTYPE_MOUNTAIN;	// can't hack in time

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->info_slot == 1 ){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				choice = do_dialog(player, player, card, -1, -1, " Discard a Mountain card\n Play normally\n Cancel", 1);
			}

			if( choice == 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
					td.allow_cancel = 0;
				}
				else{
					spell_fizzled = 1;
				}
			}
			else if( choice == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				spell_fizzled = 1;
			}
			if( spell_fizzled == 1 ){
				return 0;
			}
		}
		int total = 0;
		while( total < 3 ){
				if( select_target(player, card, &td, "Select target creature.", &(instance->targets[total])) ){
					total++;
				}
				else{
					break;
				}
		}
		if( total != 3 ){
			spell_fizzled = 1;
		}
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		divide_damage(player, card, &td);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_flay(int player, int card, event_t event){
	/* CARD_ID_FLAY	4828
	Flay	|3|B
	Sorcery
	Target player discards a card at random. Then that player discards another card at random unless they pay |1. */

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
	}
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			discard(instance->targets[0].player, DISC_RANDOM, player);
			if( !has_mana(instance->targets[0].player, COLOR_ANY, 1) || !charge_mana(instance->targets[0].player, COLOR_ANY, 1) ){
				discard(instance->targets[0].player, DISC_RANDOM, player);
			}
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_flowering_field(int player, int card, event_t event){
	/* CARD_ID_FLOWERING_FIELD	4829
	Flowering Field	|1|W
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: Prevent the next 1 damage that would be dealt to any target this turn." */

	if( ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		target_definition_t td1;
		default_target_definition(p, c, &td1, TYPE_ANY);
		td1.extra = damage_card;
		td1.special = TARGET_SPECIAL_DAMAGE_PLAYER;
		td1.illegal_abilities = 0;

		if( event == EVENT_CAN_ACTIVATE ){
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION,
													MANACOST0, 0, &td1, "TARGET_DAMAGE");
		}

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 0;
			if( pick_target(&td1, "TARGET_DAMAGE") ){
				return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(p, c, &td1, 0) ){
				card_instance_t *land = get_card_instance( p, c );
				prevent_damage(land->targets[0].player, land->targets[0].card, 1);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( IS_AI(player) ) // so AI doesn't tap opponent's land if AI enchants one
	td.allowed_controller = td.preferred_controller = player;

	return aura(player, card, event, &td, "TARGET_LAND");
}

int card_forgotten_harvest(int player, int card, event_t event){
	/* CARD_ID_FORGOTTEN_HARVEST	4831
	Forgotten Harvest	|1|G
	Enchantment
	At the beginning of your upkeep, you may exile a land card from your graveyard. If you do, put a +1/+1 counter on target creature. */

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);

		char msg[100] = "Select a land card to exile.";
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, msg);
		if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) > -1){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;

			if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") )
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

static int glittering_lion_legacy(int player, int card, event_t event ){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_GLITTERING_LION ){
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

		if( event == EVENT_CHECK_ABILITIES && affect_me(p, c) && current_phase <= PHASE_DECLARE_BLOCKERS && !is_humiliated(p, c, AL_STATIC)
			&& get_card_instance(p, c)->targets[1].player != 66 )
		{
			check_abilities_toughness += 16383;
		}

		if( get_card_instance(p, c)->targets[1].player != 66 && ! is_humiliated(p, c, AL_KEY) ){
			prevent_all_damage(p, c, event);
		}

		if( event == EVENT_CLEANUP ){
			get_card_instance(p, c)->targets[1].player = 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_CAN_ACTIVATE ){
           if( granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(3), 0, NULL, NULL) ){
			   return 1;
		   }
		}
		if( event == EVENT_ACTIVATE ){
			int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
			return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(3), 0, NULL, NULL);
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			get_card_instance(p, c)->targets[1].player = 66;
		}
	}

	return 0;
}

int card_glittering_lion(int player, int card, event_t event){
	/* CARD_ID_GLITTERING_LION	4832
	Glittering Lion	|2|W
	Creature - Cat 2/2
	Prevent all damage that would be dealt to ~.
	|3: Until end of turn, ~ loses "Prevent all damage that would be dealt to ~." Any player may activate this ability. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_phase <= PHASE_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_STATIC)
		&& get_card_instance(player, card)->targets[1].player != 66 )
	{
		check_abilities_toughness += 16383;
	}

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == glittering_lion_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &glittering_lion_legacy, player, card);
		}
	}

	if( get_card_instance(player, card)->targets[1].player != 66 && ! is_humiliated(player, card, AL_KEY) ){
		prevent_all_damage(player, card, event);
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->targets[1].player = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player = 66;
	}

	return generic_activated_ability(player, card, event, flags, MANACOST_X(3), 0, NULL, NULL);
}

static int glittering_lynx_legacy(int player, int card, event_t event ){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_GLITTERING_LYNX ){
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

		if( event == EVENT_CHECK_ABILITIES && affect_me(p, c) && current_phase <= PHASE_DECLARE_BLOCKERS && !is_humiliated(p, c, AL_STATIC)
			&& get_card_instance(p, c)->targets[1].player != 66 )
		{
			check_abilities_toughness += 16383;
		}

		if( get_card_instance(p, c)->targets[1].player != 66 && ! is_humiliated(p, c, AL_KEY) ){
			prevent_all_damage(p, c, event);
		}

		if( event == EVENT_CLEANUP ){
			get_card_instance(p, c)->targets[1].player = 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_CAN_ACTIVATE ){
           if( granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(2), 0, NULL, NULL) ){
			   return 1;
		   }
		}
		if( event == EVENT_ACTIVATE ){
			int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
			return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(2), 0, NULL, NULL);
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			get_card_instance(p, c)->targets[1].player = 66;
		}
	}

	return 0;
}

int card_glittering_lynx(int player, int card, event_t event){
	/* CARD_ID_GLITTERING_LYNX	4833
	Glittering Lynx	|W
	Creature - Cat 1/1
	Prevent all damage that would be dealt to ~.
	|2: Until end of turn, ~ loses "Prevent all damage that would be dealt to ~." Any player may activate this ability. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_phase <= PHASE_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_STATIC)
		&& get_card_instance(player, card)->targets[1].player != 66 )
	{
		check_abilities_toughness += 16383;
	}

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == glittering_lynx_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &glittering_lynx_legacy, player, card);
		}
	}

	if( get_card_instance(player, card)->targets[1].player != 66 && ! is_humiliated(player, card, AL_KEY) ){
		prevent_all_damage(player, card, event);
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->targets[1].player = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player = 66;
	}

	return generic_activated_ability(player, card, event, flags, MANACOST_X(2), 0, NULL, NULL);
}

int card_hazy_homunculus(int player, int card, event_t event){
	/* CARD_ID_HAZY_HOMUNCULUS	4837
	Hazy Homunculus	|1|U
	Creature - Homunculus Illusion 1/1
	~ can't be blocked as long as defending player controls an untapped land. */

	if( event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC)
		&& player == attacking_card_controller && card == attacking_card )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.state = STATE_TAPPED;
		test.state_flag = DOESNT_MATCH;
		if( check_battlefield_for_special_card(player, card, 1-current_turn, CBFSC_CHECK_ONLY, &test) ){
			event_result = 1;
		}
	}

	return 0;
}

int card_hollow_warrior(int player, int card, event_t event){
	/* CARD_ID_HOLLOW_WARRIOR	4839
	Hollow Warrior	|4
	Artifact Creature - Golem Warrior 4/4
	~ can't attack or block unless you tap an untapped creature you control not declared as an attacking or blocking creature this combat.
	 (This cost is paid as attackers or blockers are declared.) */

	if( trigger_condition == TRIGGER_PAY_TO_ATTACK && current_phase == PHASE_DECLARE_ATTACKERS && ! is_humiliated(player, card, AL_STATIC) &&
		affect_me( player, card ) && reason_for_trigger_controller == player && forbid_attack == 0 &&
		trigger_cause_controller == player && trigger_cause == card )
	{
		if(event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			target_definition_t td;
			base_target_definition(player, card, &td, TYPE_CREATURE);
			td.allowed_controller = player;
			td.preferred_controller = player;
			td.illegal_state = TARGET_STATE_TAPPED | TARGET_STATE_ATTACKING | TARGET_STATE_IN_COMBAT | TARGET_STATE_ATTACKED | TARGET_STATE_ISBLOCKED | TARGET_STATE_BLOCKING;
			td.special = TARGET_SPECIAL_NOT_ME;
			if( can_target(&td) && new_pick_target(&td, "Select an untapped creature you control not declared as an attacker.", 0, 0|GS_LITERAL_PROMPT) ){
				card_instance_t *instance = get_card_instance( player, card );
				tap_card(instance->targets[0].player, instance->targets[0].card);
				instance->number_of_targets = 0;
			}
			else{
				forbid_attack = 1;
			}
			if (forbid_attack)
			remove_state(trigger_cause_controller, trigger_cause, STATE_UNKNOWN8000);
		}
	}

	if( trigger_condition == TRIGGER_PAY_TO_BLOCK && current_phase == PHASE_DECLARE_BLOCKERS && affect_me(player, card)
		&& reason_for_trigger_controller == 1-current_turn && trigger_cause_controller == player && trigger_cause == card
		&& !forbid_attack  && !is_humiliated(player, card, AL_STATIC))
	{
		if(event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			target_definition_t td;
			base_target_definition(player, card, &td, TYPE_CREATURE);
			td.allowed_controller = player;
			td.preferred_controller = player;
			td.illegal_state = TARGET_STATE_TAPPED|TARGET_STATE_ATTACKING|TARGET_STATE_IN_COMBAT|TARGET_STATE_ATTACKED | TARGET_STATE_ISBLOCKED | TARGET_STATE_BLOCKING;
			td.special = TARGET_SPECIAL_NOT_ME;
			if( can_target(&td) && new_pick_target(&td, "Select an untapped creature you control not declared as a blocker.", 0, 0|GS_LITERAL_PROMPT) ){
				card_instance_t *instance = get_card_instance( player, card );
				tap_card(instance->targets[0].player, instance->targets[0].card);
				instance->number_of_targets = 0;
			}
			else{
				forbid_attack = 1;
			}
		}
		if (forbid_attack)
		remove_state(player, card, STATE_BLOCKING | STATE_UNKNOWN8000);
	}

	 return 0;
}

static int was_dealt_damage_this_turn(int unused, intptr_t unused2, int player, int card){
	if( is_what(player, card, TYPE_CREATURE) && get_card_instance(player, card)->damage_on_card > 0 )
	{
		return 1;
	}
	return 0;
}
int card_inflame(int player, int card, event_t event){
	/* CARD_ID_INFLAME	4841
	Inflame	|R
	Instant
	~ deals 2 damage to each creature dealt damage this turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.special_selection_function = &was_dealt_damage_this_turn;
		new_damage_all(player, card, ANYBODY, 2, 0, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_jeweled_spirit(int player, int card, event_t event){
	/* CARD_ID_JEWELED_SPIRIT	4842
	Jeweled Spirit	|3|W|W
	Creature - Spirit 3/3
	Flying
	Sacrifice two lands: ~ gains protection from artifacts or from the color of your choice until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land card to sacrifice.");
	test.qty = 2;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_NONE, MANACOST0, 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_NONE, MANACOST0, 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int choice = do_dialog(player, player, card, -1, -1,
								" Prot. from Black\n Prot. from Blue\n Prot. from Green\n Prot from Red\n Prot. from White\n Prot from Artifacts",
								get_deck_color(player, 1-player) - 1);
		int key = (1 << (11+choice)) | KEYWORD_RECALC_SET_COLOR;
		pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card, 0, 0, key, 0);
	}

	return 0;
}

int card_jolraels_favor(int player, int card, event_t event){
	/* CARD_ID_JOLRAELS_FAVOR	4843
	Jolrael's Favor	|1|G
	Enchantment - Aura
	Flash
	Enchant creature
	|1|G: Regenerate enchanted creature. */

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		if ( IS_GAA_EVENT(event) ){
			card_instance_t* instance = get_card_instance(player, card);
	        int p = instance->damage_target_player;
		    int c = instance->damage_target_card;

	        if( event == EVENT_RESOLVE_ACTIVATION ){
		        if( can_be_regenerated(p, c) ){
			        regenerate_target(p, c);
		        }
	        }

		    if (event == EVENT_CAN_ACTIVATE && (p < 0 || !(land_can_be_played & LCBP_REGENERATION)
		                                                              || !can_be_regenerated(p, c)))
		        return 0;

	      return generic_activated_ability(player, card, event, 0, MANACOST_XG(1,1), 0, NULL, NULL) ? 99 : 0;
		}
    }

	return aura_pref_controller(player, card, event, player, NULL);
}

int card_keldon_arsonist(int player, int card, event_t event){
	/* CARD_ID_KELDON_ARSONIST	4845
	Keldon Arsonist	|2|R
	Creature - Human Soldier 1/1
	|1, Sacrifice two lands: Destroy target land. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land card to sacrifice.");
	test.qty = 2;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td,
															"Select target land to destroy.", 0, &test, 0);
}

int get_power_sum_of_untapped_creatures(int player){

	int result = 0;
	int i;
	for(i=0; i<2; i++){
		if( i == player || player == 2 ){
			int count = 0;
			while( count < active_cards_count[i] ){
				   if( in_play(i, count) && is_what(i, count, TYPE_CREATURE) && ! is_tapped(i, count) ){
					   result+= get_power(i, count);
				   }
				   count++;
			}
		}
	}

	return result;
}

int card_keldon_battlewagon(int player, int card, event_t event){
	/* CARD_ID_KELDON_BATTLEWAGON	4846
	Keldon Battlewagon	|5
	Artifact Creature - Juggernaut 0/3
	Trample
	~ can't block.
	When ~ attacks, sacrifice it at end of combat.
	Tap an untapped creature you control: ~ gets +X/+0 until end of turn, where X is the power of the creature tapped this way. */

	cannot_block(player, card, event);
	if( declare_attackers_trigger(player, card, event, 0, player, card) ){
		create_targetted_legacy_effect(player, card, &sacrifice_at_end_of_combat, player, card);
	}

	if(event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST)
	{
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_state = TARGET_STATE_TAPPED;

		int num_can_tap = target_available(player, card, &td);

		if(num_can_tap <= 0)
			return 0;

		if( num_can_tap > 0 && CAN_ACTIVATE(player, card, MANACOST0) ){
			return get_power_sum_of_untapped_creatures(player);
		}
	}

	if( IS_GAA_EVENT(event) ){
		card_instance_t *instance = get_card_instance(player, card);
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_state = TARGET_STATE_TAPPED;

		if( event == EVENT_RESOLVE_ACTIVATION ){
			return generic_shade_merge_pt(player, card, event, 0, MANACOST0, get_power(instance->targets[9].player, instance->targets[9].card), 0);
		}

		return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td, 1);
	}

	return 0;
}

int card_keldon_berserker(int player, int card, event_t event){
	/* CARD_ID_KELDON_BERSERKER	4847
	Keldon Berserker	|3|R
	Creature - Human Soldier Berserker 2/3
	Whenever ~ attacks, if you control no untapped lands, it gets +3/+0 until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if( event == EVENT_DAT_ABILITY && ! control_an_untapped_land(player) ){
		pump_until_eot(player, card, player, card, 3, 0);
	}
	return 0;
}

int card_latullas_orders(int player, int card, event_t event){
	/* CARD_ID_LATULLAS_ORDERS	4849
	Latulla's Orders	|1|R
	Enchantment - Aura
	Flash
	Enchant creature
	Whenever enchanted creature deals combat damage to defending player, you may destroy target artifact that player controls. */

	if (attached_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_OPPONENT|DDBM_TRIGGER_OPTIONAL))
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT );
		td.allowed_controller = td.preferred_controller = 1-current_turn;
		instance->targets[0].player = 1-current_turn;
		if( times_damaged[1-current_turn] ){
			if( can_target(&td) && new_pick_target(&td, "Select target artifact defending player controls to destroy.", 0, GS_LITERAL_PROMPT) ){
				kill_card(1-current_turn, instance->targets[0].card, KILL_DESTROY);
			}
		}
		instance->number_of_targets = 0;
	}

	return aura_pref_controller(player, card, event, player, NULL);
}

int card_mana_vapors(int player, int card, event_t event){
	/* CARD_ID_MANA_VAPORS	4853
	Mana Vapors	|1|U
	Sorcery
	Lands target player controls don't untap during their next untap step. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int c;
		for(c = 0; c < active_cards_count[1-player]; c++){
			if( in_play(1-player, c) && is_what(1-player, c, TYPE_LAND) && is_tapped(1-player, c) ){
				ai_modifier += (4*c);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int p = instance->targets[0].player;
			int count = active_cards_count[p]-1;
			while( count > -1 ){
				if( in_play(p, count) && is_what(p, count, TYPE_LAND) ){
					does_not_untap_effect(player, card, p, count, 0, 1);
				}
				count--;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_mercenary_informer(int player, int card, event_t event){
	/* CARD_ID_MERCENARY_INFORMER	4855
	Mercenary Informer	|2|W
	Creature - Human Rebel Mercenary 2/1
	~ can't be the target of |Sblack spells or abilities from |Sblack sources.
	|2|W: Put target nontoken Mercenary on the bottom of its owner's library. */

	special_abilities2(player, card, event, SP_KEYWORD2_PROT_MISC);

	if( event == EVENT_PROT_MISC && affect_me(player, card)
		&& BYTE3(event_result) == IPF_TARGET && (get_color(attacking_card_controller, attacking_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK)) )
	{
		event_result |= 1;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TARGET_TYPE_TOKEN;
	td.required_subtype = SUBTYPE_MERCENARY;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			put_on_bottom_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_XW(2, 1), 0, &td,
									 "Select target nontoken Mercenary card.");
}

int card_mine_bearer(int player, int card, event_t event){
	/* CARD_ID_MINE_BEARER	4856
	Mine Bearer	|2|W
	Creature - Human Soldier 1/1
	|T, Sacrifice ~: Destroy target attacking creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME | GAA_LITERAL_PROMPT,
									MANACOST0, 0, &td, "Select target attacking creature to destroy.");
}

static int mirror_strike_effect(int player, int card, event_t event){
	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		int aff_player = instance->targets[1].player;
		card_instance_t* damage = damage_being_dealt(event);

		if( damage ){
			if( damage->damage_source_player == p && damage->damage_source_card == c &&
				damage->damage_target_player == aff_player && damage->damage_target_card == -1 &&
				! damage_is_to_planeswalker(damage) && damage->token_status & (STATUS_COMBAT_DAMAGE|STATUS_FIRST_STRIKE_DAMAGE) )
			{
				damage->damage_target_player = p;
				damage->damage_target_card = -1;
			}
		}
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_mirror_strike(int player, int card, event_t event){
	/* CARD_ID_MIRROR_STRIKE	4857
	Mirror Strike	|3|W
	Instant
	All combat damage that would be dealt to you this turn by target unblocked creature is dealt to its controller instead. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;
	td.illegal_state = TARGET_STATE_ISBLOCKED;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && current_phase != PHASE_AFTER_BLOCKING && can_target(&td) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int leg = create_targetted_legacy_effect(player, card, &mirror_strike_effect, instance->targets[0].player, instance->targets[0].card);
			card_instance_t *hag = get_card_instance(player, leg);
			hag->targets[1].player = player;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target unblocked creature.", 1, NULL);
}

int card_nakaya_shade(int player, int card, event_t event){
	/* CARD_ID_NAKAYA_SHADE	4859
	Nakaya Shade	|1|B
	Creature - Shade 1/1
	|B: ~ gets +1/+1 until end of turn unless any player pays |2. */

	if( ! IS_GAA_EVENT(event) ){
		return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
	}

	if( event == EVENT_ACTIVATE ){
		return charge_mana_for_activated_ability(player, card, MANACOST_B(1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int bonus = 1;
		APNAP(p,{
					if( has_mana(p, COLOR_ANY, 2) && bonus ){
						int ai_choice = player == p ? 1 : 0;
						if( do_dialog(p, player, card, -1, -1, " Pay 2 stop boost\n Pass", ai_choice) == 0 ){
							charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 2);
							if( spell_fizzled != 1 ){
								bonus = 0;
							}
						}
					}
		});

		if( bonus ){
			generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
		}
	}

	return 0;
}

int card_noxious_field(int player, int card, event_t event){
	/* CARD_ID_NOXIOUS_FIELD	4860
	Noxious Field	|1|B|B
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: This land deals 1 damage to each creature and each player." */

	if( ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				new_damage_all(p, c, ANYBODY, 1, NDA_PLAYER_TOO, &this_test);
			}
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	return aura_literal_prompt(player, card, event, &td, "Select target land.");
}

int card_outbreak(int player, int card, event_t event){// in progress not correct type in legacy
	/* CARD_ID_OUTBREAK	4861
	Outbreak	|3|B
	Sorcery
	You may discard |Ha Swamp card rather than pay this spell's mana cost.
	Choose a creature type. All creatures of that type get -1/-1 until end of turn. */

	if( event == EVENT_MODIFY_COST ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a Swamp card.");
		this_test.zone = TARGET_ZONE_HAND;
		this_test.subtype = SUBTYPE_SWAMP;	// can't hack in time

		if( check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			get_card_instance( player, card )->info_slot = 1;
		}
		else{
			get_card_instance( player, card )->info_slot = 0;
		}
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! played_for_free(player, card) && ! is_token(player, card) && get_card_instance( player, card )->info_slot == 1 ){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				choice = do_dialog(player, player, card, -1, -1, " Discard a Swamp\n Play normally\n Cancel", 1);
			}

			if( choice == 0 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Select a Swamp card.");
				this_test.zone = TARGET_ZONE_HAND;
				this_test.subtype = SUBTYPE_SWAMP;	// can't hack in time

				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
				}
				else{
					spell_fizzled = 1;
				}
			}
			else if( choice == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		//get_card_instance(player, card)->info_slot = select_a_subtype(player, card) + 1;
		// + 1 so if nothing's chosen - perhaps something turned into a copy of this after entering the battlefield -
		// it's distinct from SUBTYPE_ADVISOR at 0
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = select_a_subtype(player, card);
		pump_creatures_until_eot(player, card, ANYBODY, 0, -1, -1, 0, 0, &test);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_pit_raptor(int player, int card, event_t event){
	/* CARD_ID_PIT_RAPTOR	4863
	Pit Raptor	|2|B|B
	Creature - Bird Mercenary 4/3
	Flying, first strike
	At the beginning of your upkeep, sacrifice ~ unless you pay |2|B|B. */

	basic_upkeep(player, card, event, MANACOST_XB(2,2));
	return 0;
}

int destroy_unless_pay_2(int player, int card, event_t event){
	if( event == EVENT_RESOLVE_TRIGGER ){
		card_instance_t *dmg = get_card_instance(player, card);

		if( has_mana(dmg->damage_target_player, COLOR_ANY, 2) ){
			if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, dmg->damage_target_player, COLOR_ANY, 2) )
			{
				kill_card(player, card, KILL_EXILE);
				return 0;
			}
			else{
				kill_card(dmg->targets[0].player, dmg->targets[0].card, KILL_DESTROY);

			}
		}
		else{
			kill_card(dmg->targets[0].player, dmg->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

void plague_fiend_effect(intptr_t player, intptr_t card, int t_player, int t_card){
	create_targetted_legacy_effect(player, card, &destroy_unless_pay_2, t_player, t_card);
}
int card_plague_fiend(int player, int card, event_t event){
	/* CARD_ID_PLAGUE_FIEND	4864
	Plague Fiend	|1|B
	Creature - Insect 1/1
	Whenever ~ deals combat damage to a creature, destroy that creature unless its controller pays |2. */

	if( !(is_humiliated(player, card, AL_TRIG)) ){
		if (event == EVENT_CHANGE_TYPE && affect_me(player, card) ){
			card_instance_t* instance = get_card_instance(player, card);
			instance->destroys_if_blocked |= DIFB_DESTROYS_UNPROTECTED;
		}
		for_each_creature_damaged_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE, &plague_fiend_effect, player, card);
	}

	return 0;
}

/* CARD_ID_PSYCHIC_THEFT	4865
Psychic Theft	|1|U
Sorcery
Target player reveals their hand. You choose an instant or sorcery card from it and exile that card. You may cast that card for as long as it remains exiled.
 At the beginning of the next end step, if you haven't cast the card, return it to its owner's hand. */

static int quicksilver_wall_legacy(int player, int card, event_t event ){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_QUICKSILVER_WALL ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if(event == EVENT_RESOLVE_ACTIVATION ){
			if( in_play(p, c) ){
				bounce_permanent(p, c);
			}
		}
		int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
		return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(4), 0, NULL, NULL);
	}

	return 0;
}

int card_quicksilver_wall(int player, int card, event_t event){
	/* CARD_ID_QUICKSILVER_WALL	4867
	Quicksilver Wall	|2|U
	Creature - Wall 1/6
	Defender (This creature can't attack.)
	|4: Return ~ to its owner's hand. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == quicksilver_wall_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &quicksilver_wall_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		if( in_play(instance->parent_controller, instance->parent_card) ){
			bounce_permanent( instance->parent_controller, instance->parent_card );
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
}

int card_rebel_informer(int player, int card, event_t event){
	/* CARD_ID_REBEL_INFORMER	4868
	Rebel Informer	|2|B
	Creature - Human Mercenary Rebel 1/2
	~ can't be the target of |Swhite spells or abilities from |Swhite sources.
	|3: Put target nontoken Rebel on the bottom of its owner's library. */

	special_abilities2(player, card, event, SP_KEYWORD2_PROT_MISC);

	if( event == EVENT_PROT_MISC && affect_me(player, card)
		&& BYTE3(event_result) == IPF_TARGET && (get_color(attacking_card_controller, attacking_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) )
	{
		event_result |= 1;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TARGET_TYPE_TOKEN;
	td.required_subtype = SUBTYPE_REBEL;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			put_on_bottom_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td,
									 "Select target nontoken Rebel card.");
}

int card_rhystic_cave(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_CAVE	4871
	Rhystic Cave	""
	Land
	|T: Choose a color. Add one mana of that color unless any player pays |1. Activate only as an instant. */

	if( IS_GAA_EVENT(event) || (event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		card_instance_t* instance = get_card_instance(player, card);
		if( event == EVENT_CAN_ACTIVATE && !(land_can_be_played & LCBP_CHARGING_MANA) ){
			return mana_producer(player, card, event);
		}
		if (event == EVENT_ACTIVATE){
			int ai_choice = 0;
			if( IS_AI(player) ){
				ai_choice = get_deck_color(player, player);
			}
			add_state(player, card, STATE_TAPPED);
			instance->info_slot = 1<<choose_a_color(player, ai_choice);
			int bonus = 1;
			APNAP(p,{
						if( has_mana(p, COLOR_ANY, 1) && bonus ){
							int ai_choice2 = player == p ? 1 : 0;
							if( do_dialog(p, player, card, -1, -1, " Pay 1 stop mana\n Pass", ai_choice2) == 0 ){
								charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 1);
								if( spell_fizzled != 1 ){
									bonus = 0;
									tapped_for_mana_color = -1;
								}
							}
						}
			});

			if( bonus ){
				produce_mana_all_one_color(player, instance->info_slot, 1);
			}
		}

		if (event == EVENT_COUNT_MANA){
			return 0;
		}
	}

	return 0;
}

int card_rhystic_lightning(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_LIGHTNING	4874
	Rhystic Lightning	|2|R
	Instant
	~ deals 4 damage to any target unless that permanent's controller or that player pays |2. If they do, ~ deals 2 damage to the permanent or player. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int bonus = 1;
			APNAP(p,{
						if( has_mana(p, COLOR_ANY, 2) && bonus ){
							int ai_choice = player == p ? 1 : 0;
							if( do_dialog(p, player, card, -1, -1, " Pay 2 less damage\n Pass", ai_choice) == 0 ){
								charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 2);
								if( spell_fizzled != 1 ){
									bonus = 0;
								}
							}
						}
			});
			if( bonus ){
				damage_target0(player, card, 4);
			}
			else{
				damage_target0(player, card, 2);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_rhystic_scrying(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_SCRYING	4875
	Rhystic Scrying	|2|U|U
	Sorcery
	Draw three cards. Then if any player pays |2, discard three cards. */

	if( ! IS_CASTING(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 3);
		int bonus = 0;
		APNAP(p,{
					if( has_mana(p, COLOR_ANY, 2) ){
						int ai_choice = player == p ? 1 : 0;
						if( do_dialog(p, player, card, -1, -1, " Pay 2 discard 3\n Pass", ai_choice) == 0 ){
							charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 2);
							if( spell_fizzled != 1 ){
								bonus = 1;
							}
						}
					}
		});
		if( bonus == 1 ){
			multidiscard(player, 3, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_rhystic_shield(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_SHIELD	4876
	Rhystic Shield	|1|W
	Instant
	Creatures you control get +0/+1 until end of turn. They get an additional +0/+2 until end of turn unless any player pays |2. */

	if( ! IS_CASTING(player, card, event) ){
		return 0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int i, p = IS_AI(player);
		if( current_phase == PHASE_AFTER_BLOCKING ){
			for(i=0;i<active_cards_count[p];i++){
				if( is_unblocked(p, i) && current_turn == p ){
					ai_modifier -= 64;
				}
				else{
					ai_modifier += 24;
				}
			}
		}
		else{
			ai_modifier -= 16;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 0, 1, 0, 0);
		int bonus = 1;
		APNAP(p,{
					if( has_mana(p, COLOR_ANY, 2) && bonus ){
						int ai_choice = player == p ? 1 : 0;
						if( do_dialog(p, player, card, -1, -1, " Pay 2 or extra tough\n Pass", ai_choice) == 0 ){
							charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 2);
							if( spell_fizzled != 1 ){
								bonus = 0;
							}
						}
					}
		});
		if( bonus ){
			pump_subtype_until_eot(player, card, player, -1, 0, 2, 0, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_rhystic_syphon(int player, int card, event_t event){
	/* CARD_ID_RHYSTIC_SYPHON	4878
	Rhystic Syphon	|3|B|B
	Sorcery
	Unless target player pays |3, that player loses 5 life and you gain 5 life. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = 1-player;

	card_instance_t* instance = get_card_instance(player, card);
	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int bonus = 1;
			int p = instance->targets[0].player;
			if( has_mana(p, COLOR_ANY, 3) && bonus ){
				int ai_choice = IS_AI(p) ? 0 : 1;
				if( do_dialog(p, player, card, -1, -1, " Pay 3 or lose life\n Pass", ai_choice) == 0 ){
					charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, 3);
					if( spell_fizzled != 1 ){
						bonus = 0;
					}
				}
			}
			if( bonus ){
				lose_life(p, 5);
				gain_life(player, 5);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

static int ribbon_snake_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_RIBBON_SNAKE ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_ACTIVATE ){
			ai_modifier += ((get_card_instance(p, c)->regen_status & KEYWORD_FLYING) ? 48 : -48);
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int leg = pump_ability_until_eot(p, c, p, c, 0, 0, KEYWORD_FLYING, 0);
			if (leg != -1){
				get_card_instance(p, leg)->targets[4].player = 0;	// remove keyword
			}
		}
		int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
		return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(2), 0, NULL, NULL);
	}

	return 0;
}

int card_ribbon_snake(int player, int card, event_t event){
	/* CARD_ID_RIBBON_SNAKE	4881
	Ribbon Snake	|1|U|U
	Creature - Snake 2/3
	Flying
	|2: ~ loses flying until end of turn. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == ribbon_snake_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &ribbon_snake_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_ACTIVATE ){
		ai_modifier += ((get_card_instance(player, card)->regen_status & KEYWORD_FLYING) ? 48 : -48);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int leg = pump_ability_until_eot(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 0, 0, KEYWORD_FLYING, 0);
		if (leg != -1){
			get_card_instance(instance->parent_controller, leg)->targets[4].player = 0;	// remove keyword
		}
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
}

int card_root_cage(int player, int card, event_t event){
	/* CARD_ID_ROOT_CAGE	4882
	Root Cage	|1|G
	Enchantment
	Mercenaries don't untap during their controllers' untap steps. */

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) &&
		is_what(affected_card_controller, affected_card, TYPE_CREATURE) && has_subtype(affected_card_controller, affected_card, SUBTYPE_MERCENARY) )
	{
		does_not_untap(affected_card_controller, affected_card, event);
	}

	return global_enchantment(player, card, event);
}

static int samite_sanctuary_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_SAMITE_SANCTUARY ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(p, c, &td, TYPE_ANY);
		td.extra = damage_card;
		td.special = TARGET_SPECIAL_DAMAGE_CREATURE;

		if( event == EVENT_CAN_ACTIVATE ){
			//return granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST_X(2), 0, &td, "TARGET_DAMAGE");
			if( generic_activated_ability(p, c, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION_CREATURE, MANACOST_X(2), 0, &td, "TARGET_DAMAGE") ){
				return 99;
			}
		}

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 1;
			if( new_pick_target(&td, "TARGET_DAMAGE", 0, 1) ){
				return granted_generic_activated_ability(p, c, player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			card_instance_t *prev = get_card_instance(p, c);
			if( validate_target(player, card, &td, 1) ){
				prevent_damage(prev->targets[0].player, prev->targets[0].card, 1);
			}
		}
		//return granted_generic_activated_ability(player, card, p, c, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST_X(2), 0, &td, "TARGET_DAMAGE");
	}

	return 0;
}

int card_samite_sanctuary(int player, int card, event_t event){
	/* CARD_ID_SAMITE_SANCTUARY	4883 // remain in progress legacy doesn't trigger prevention damage effects
	Samite Sanctuary	|2|W
	Enchantment
	|2: Prevent the next 1 damage that would be dealt to target creature this turn. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == samite_sanctuary_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &samite_sanctuary_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ANY );
	td.extra = damage_card;
	td.special = TARGET_SPECIAL_DAMAGE_CREATURE;

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( validate_target(player, card, &td, 0) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST_X(2), 0, &td, "TARGET_DAMAGE");
}

int card_scoria_cat(int player, int card, event_t event){
	/* CARD_ID_SCORIA_CAT	4884
	Scoria Cat	|3|R|R
	Creature - Cat 3/3
	~ gets +3/+3 as long as you control no untapped lands. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)
		&& ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_STATIC) )
	{
		event_result += 3;
	}
	return 0;
}

/* CARD_ID_SEARCH_FOR_SURVIVORS	4885
Search for Survivors	|2|R
Sorcery
Reorder your graveyard at random. An opponent chooses a card at random in your graveyard. If it's a creature card, put it onto the battlefield. Otherwise, exile it. */

int card_sheltering_prayers(int player, int card, event_t event){
	/* CARD_ID_SHELTERING_PRAYERS	4886
	Sheltering Prayers	|W
	Enchantment
	Basic lands each player controls have shroud as long as that player controls three or fewer lands. (They can't be the targets of spells or abilities.) */

	if( event == EVENT_ABILITIES &&
		in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) )
	{
		if( affected_card_controller == player && is_basic_land(affected_card_controller, affected_card)
			&& count_permanents_by_type(affected_card_controller, TYPE_LAND) < 4 )
		{
			event_result |= KEYWORD_SHROUD;
		}
		if( affected_card_controller == 1-player && is_basic_land(affected_card_controller, affected_card)
			&& count_permanents_by_type(affected_card_controller, TYPE_LAND) < 4 )
		{
			event_result |= KEYWORD_SHROUD;
		}
	}
	return global_enchantment(player, card, event);
}

int card_shrouded_serpent(int player, int card, event_t event){
	/* CARD_ID_SHROUDED_SERPENT	4888
	Shrouded Serpent	|4|U|U|U
	Creature - Serpent 4/4
	Whenever ~ attacks, defending player may pay |4. If that player doesn't, ~ can't be blocked this turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		if( has_mana(1-current_turn, COLOR_ANY, 4)
			&& do_dialog(1-current_turn, player, card, -1, -1, " Pay 4 or this ublocked\n Decline", 0) == 0
			&& charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, 1-current_turn, COLOR_ANY, 4) )
			{
				return 0;
			}
			else{
				pump_ability_until_eot_no_repeat_alt(player, card, player, card, 0, SP_KEYWORD_UNBLOCKABLE, 1);
			}
	}

	return 0;
}

int card_silt_crawler(int player, int card, event_t event){
	/* CARD_ID_SILT_CRAWLER	4889
	Silt Crawler	|2|G
	Creature - Beast 3/3
	When ~ enters the battlefield, tap all lands you control. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, player, &this_test, ACT_TAP);
	}

	return 0;
}

int gain_2_life_unless_they_pay_2(int player, int card, event_t event){ // works but charge_mana_while_resolving() text doesn't show any card - "NONE".
	if( event == EVENT_RESOLVE_TRIGGER ){
		card_instance_t *dmg = get_card_instance(player, card);
		if( has_mana(dmg->damage_target_player, COLOR_ANY, 2) ){
			if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, dmg->damage_target_player, COLOR_ANY, 2) ){

			}
			else{
				gain_life(player, 2);
			}
		}
		else{
			gain_life(player, 2);
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

void soul_charmer_effect(intptr_t player, intptr_t card, int t_player, int t_card){
	create_targetted_legacy_effect(player, card, &gain_2_life_unless_they_pay_2, t_player, t_card);
}
int card_soul_charmer(int player, int card, event_t event){
	/* CARD_ID_SOUL_CHARMER	4891
	Soul Charmer	|2|W
	Creature - Human Rebel 2/2
	Whenever ~ deals combat damage to a creature, you gain 2 life unless that creature's controller pays |2. */

	if( ! is_humiliated(player, card, AL_TRIG) ){
		for_each_creature_damaged_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE, &soul_charmer_effect, player, card);
	}
	return 0;
}

int card_soul_strings(int player, int card, event_t event){
	/* CARD_ID_SOUL_STRINGS	4892
	Soul Strings	|X|B
	Sorcery
	Return two target creature cards from your graveyard to your hand unless any player pays |X. */

  if (event == EVENT_CAN_CAST)
	return count_graveyard_by_type(player, TYPE_CREATURE) >= 2 && !graveyard_has_shroud(player);

  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "Select two target creature cards.");

	  card_instance_t* instance = get_card_instance(player, card);
	  select_multiple_cards_from_graveyard(player, player, -1, AI_MAX_VALUE, &test, 2, &instance->targets[0]);
	}

  if (event == EVENT_RESOLVE_SPELL)
	{
		card_instance_t* instance = get_card_instance(player, card);
		int bonus = 1;
		APNAP(p,{
					if( has_mana(p, COLOR_ANY, instance->info_slot) && bonus ){
						int ai_choice = player == p ? 1 : 0;
						if( do_dialog(p, player, card, -1, -1, " Pay x or cards back to hand\n Pass", ai_choice) == 0 ){
							charge_mana_while_resolving(player, card, event, p, COLOR_COLORLESS, instance->info_slot);
							if( spell_fizzled != 1 ){
								bonus = 0;
								kill_card(player, card, KILL_DESTROY);
							}
						}
					}
		});
		if( bonus ){
		  int i, num_validated = 0, selected;
		  for (i = 0; i < 2; ++i)
			if ((selected = validate_target_from_grave(player, card, player, i)) != -1)
			  {
				from_grave_to_hand(player, selected, TUTOR_HAND);
				++num_validated;
			  }

		  if (num_validated == 0)
			spell_fizzled = 1;

		  kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_spur_grappler(int player, int card, event_t event){
	/* CARD_ID_SPUR_GRAPPLER	4895
	Spur Grappler	|2|R
	Creature - Beast 2/1
	~ gets +2/+1 as long as you control no untapped lands. */

	if( event == EVENT_POWER && affect_me(player, card) && ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result += 2;
	}
	if( event == EVENT_TOUGHNESS && affect_me(player, card) && ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result += 1;
	}
	return 0;
}

int card_stormwatch_eagle(int player, int card, event_t event){
	/* CARD_ID_STORMWATCH_EAGLE	4898
	Stormwatch Eagle	|3|U
	Creature - Bird 2/1
	Flying
	Sacrifice a land: Return ~ to its owner's hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		bounce_permanent(instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, IS_AI(player) ? GAA_ONCE_PER_TURN : GAA_NONE, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

int card_sunken_field(int player, int card, event_t event){
	/* CARD_ID_SUNKEN_FIELD	4899
	Sunken Field	|1|U
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: Counter target spell unless its controller pays |1." */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( ! IS_GAA_EVENT(event)  ){
			return 0;
		}
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		target_definition_t td1;
		counterspell_target_definition(p, c, &td1, TYPE_ANY);;

		if( event == EVENT_CAN_ACTIVATE ){
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_SPELL_ON_STACK, MANACOST0, 0, &td1, NULL);
		}

		if( event == EVENT_ACTIVATE ){
			card_instance_t *enc = get_card_instance(p, c);
			enc->targets[0].player = card_on_stack_controller;
			enc->targets[0].card = card_on_stack;
			instance->number_of_targets = 1;
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_SPELL_ON_STACK, MANACOST0, 0, NULL, NULL);
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			//card_instance_t *enc = get_card_instance(p, c);
			counterspell_resolve_unless_pay_x(player, card, &td1, 0, 1);
			/*charge_mana_while_resolving(player, card, event, enc->targets[0].player, COLOR_ANY, 1);
			if( spell_fizzled == 1 ){
				if( validate_target(p, c, &td1, 0) && pre_counterspell(player, card, enc->targets[0].player, enc->targets[0].card) ){
					kill_card(enc->targets[0].player, enc->targets[0].card, KILL_BURY);
				}
			}*/
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	return targeted_aura(player, card, event, &td, "TARGET_LAND");
}

static int task_mage_assembly_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_TASK_MAGE_ASSEMBLY ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		if( event == EVENT_CAN_ACTIVATE ){
			return granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_TARGET | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
		}

		if( event == EVENT_ACTIVATE ){
			 // seems to work fine other than that the legacy is killed with activation and then recreated. Also if the target is cancelled you get a new legacy
			 // while the old one is still there (at least the old one can't be activated).
			instance->number_of_targets = 1;
			if( new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
				return granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(2), 0, NULL, NULL);
			}
			else{
				cancel = 1;
				return 0;
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(player, card, &td, 0) ){
				damage_target0(player, card, 1);
			}
		}
	}

	return 0;
}

int card_task_mage_assembly(int player, int card, event_t event){
	/* CARD_ID_TASK_MAGE_ASSEMBLY	4900 // in progress correct resolution for legacy activation? but recreates legacy
	Task Mage Assembly	|2|R
	Enchantment
	When there are no creatures on the battlefield, sacrifice ~.
	|2: ~ deals 1 damage to target creature. Any player may activate this ability but only as a sorcery. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		if( ! count_subtype(ANYBODY, TYPE_CREATURE, -1) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == task_mage_assembly_legacy ){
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
		if( count_subtype(ANYBODY, TYPE_CREATURE, -1) && ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &task_mage_assembly_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
}

int card_thresher_beast(int player, int card, event_t event){
	/* CARD_ID_THRESHER_BEAST	4901
	Thresher Beast	|3|G|G
	Creature - Beast 4/4
	Whenever ~ becomes blocked, defending player sacrifices a land. */

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && !is_unblocked(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		player_sacrifices_a_permanent(player, card, 1-current_turn, TYPE_LAND, SAC_CAUSED | SAC_NO_CANCEL);
	}
	return 0;
}

int card_trenching_steed(int player, int card, event_t event){
	/* CARD_ID_TRENCHING_STEED	4903
	Trenching Steed	|3|W
	Creature - Horse Rebel 2/3
	Sacrifice a land: ~ gets +0/+3 until end of turn. */

	/*if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && card_trenching_steed(player, card, EVENT_CAN_ACTIVATE) && !is_humiliated(player, card, AL_STATIC) ){
		check_abilities_toughness += 3;
	}*/

	/*if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot_(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 0, 3, 0, 0);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_NONE, MANACOST0, 0, NULL, NULL, 0, &test, 0); */
	return generic_husk(player, card, event, TYPE_LAND, 0, 3, 0, 0);
}

int card_troubled_healer(int player, int card, event_t event){
	/* CARD_ID_TROUBLED_HEALER	4904 // in progress better do as a shield
	Troubled Healer	|2|W
	Creature - Human Cleric 1/2
	Sacrifice a land: Prevent the next 2 damage that would be dealt to any target this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;
	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION ){
		prevent_damage(instance->targets[0].player, instance->targets[0].card, 2);
	}

	int sac_one = IS_AI(player) && count_subtype(player, TYPE_LAND, -1) < 5 ? GAA_ONCE_PER_TURN : 0;
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, sac_one | GAA_DAMAGE_PREVENTION | GAA_CAN_TARGET,
															MANACOST0, 0, &td, "TARGET_DAMAGE", 0, &test, 0);
}

int card_verdant_field(int player, int card, event_t event){
	/* CARD_ID_VERDANT_FIELD	4906
	Verdant Field	|2|G
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: Target creature gets +1/+1 until end of turn." */

	if( ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		target_definition_t td1;
		default_target_definition(p, c, &td1, TYPE_CREATURE);
		td1.preferred_controller = player;

		if( event == EVENT_CAN_ACTIVATE ){
			return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0,
													&td1, "TARGET_CREATURE");
		}

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 0;
			if( pick_target(&td1, "TARGET_CREATURE") ){
				return granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(p, c, &td1, 0) ){
				card_instance_t *land = get_card_instance( p, c );
				pump_ability_until_eot(instance->parent_controller, instance->parent_card, land->targets[0].player, land->targets[0].card, 1, 1, 0, 0);
			}
		}
	}

	target_definition_t td_la;
	default_target_definition(player, card, &td_la, TYPE_LAND);
	td_la.preferred_controller = player;

	return aura_literal_prompt(player, card, event, &td_la, "Select target land.");
}

static int vintara_elephant_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_VINTARA_ELEPHANT ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_ACTIVATE ){
			ai_modifier += ((get_card_instance(p, c)->regen_status & KEYWORD_TRAMPLE) ? 48 : -48);
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int leg = pump_ability_until_eot(p, c, p, c, 0, 0, KEYWORD_TRAMPLE, 0);
			if (leg != -1){
				get_card_instance(p, leg)->targets[4].player = 0;	// remove keyword
			}
		}
		int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
		return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(3), 0, NULL, NULL);
	}

	return 0;
}

int card_vintara_elephant(int player, int card, event_t event){
	/* CARD_ID_VINTARA_ELEPHANT	4908
	Vintara Elephant	|4|G
	Creature - Elephant 4/3
	Trample
	|3: ~ loses trample until end of turn. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == vintara_elephant_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &vintara_elephant_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_ACTIVATE ){
		ai_modifier += ((get_card_instance(player, card)->regen_status & KEYWORD_TRAMPLE) ? 48 : -48);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int leg = pump_ability_until_eot(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 0, 0, KEYWORD_TRAMPLE, 0);
		if (leg != -1){
			get_card_instance(instance->parent_controller, leg)->targets[4].player = 0;	// remove keyword
		}
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
}

int card_vintara_snapper(int player, int card, event_t event){
	/* CARD_ID_VINTARA_SNAPPER	4909
	Vintara Snapper	|G|G
	Creature - Turtle 2/2
	~ has shroud as long as you control no untapped lands. (It can't be the target of spells or abilities.) */

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! control_an_untapped_land(player) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result |= KEYWORD_SHROUD;
	}
	return 0;
}

static int wall_of_vipers_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_WALL_OF_VIPERS ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		if( event == EVENT_CAN_ACTIVATE ){
			if( current_phase == PHASE_AFTER_BLOCKING &&
				current_turn != p && instance->blocking < 255 && would_validate_arbitrary_target(&td, 1-p, instance->blocking )  )
			{
				//return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
				return granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE");
			}
		}

		if( event == EVENT_ACTIVATE ){
			if( current_phase == PHASE_AFTER_BLOCKING &&
				current_turn != p && instance->blocking < 255 && would_validate_arbitrary_target(&td, 1-p, instance->blocking )  )
			{
				//if( charge_mana_for_activated_ability(player, card, MANACOST_X(3)) ){
				if( granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE") ){
					if( new_pick_target(&td, "Select target creature Wall of Vipers is blocking.", 0, 0|GS_LITERAL_PROMPT) ){
						instance->targets[0].player = 1-player;
						instance->targets[0].card = instance->blocking;
						instance->info_slot = 1;
						instance->number_of_targets = 1;
					}
				}
				if( spell_fizzled == 1){
					return 0;
				}
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			kill_card(player, card, KILL_DESTROY);
			if( instance->info_slot > 0 && valid_target(&td) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}

		//return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
		//return granted_generic_activated_ability(p, c, player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE");
	}

	return 0;
}

int card_wall_of_vipers(int player, int card, event_t event){
	/* CARD_ID_WALL_OF_VIPERS	4911 // remain not working for legacy
	Wall of Vipers	|2|B
	Creature - Snake Wall 2/4
	Defender (This creature can't attack.)
	|3: Destroy ~ and target creature it's blocking. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		if( ! count_subtype(ANYBODY, TYPE_CREATURE, -1) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == wall_of_vipers_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &wall_of_vipers_legacy, player, card);
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

    if( event == EVENT_CAN_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		if( current_phase == PHASE_AFTER_BLOCKING &&
			current_turn != player && instance->blocking < 255 && would_validate_arbitrary_target(&td, 1-player, instance->blocking )  ){
			return generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);

		if( current_phase == PHASE_AFTER_BLOCKING &&
			current_turn != player && instance->blocking < 255 && would_validate_arbitrary_target(&td, 1-player, instance->blocking )  )
		{
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(3)) ){
				if( new_pick_target(&td, "Select target creature Wall of Vipers is blocking.", 0, 0|GS_LITERAL_PROMPT) ){
					instance->targets[0].player = 1-player;
					instance->targets[0].card = instance->blocking;
					instance->info_slot = 1;
					instance->number_of_targets = 1;
				}
			}
			if( spell_fizzled == 1){
				return 0;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		kill_card(player, card, KILL_DESTROY);
		if( instance->info_slot > 0 && valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}
	return 0;
}

int card_whipstitched_zombie(int player, int card, event_t event){
	/* CARD_ID_WHIPSTITCHED_ZOMBIE	4915
	Whipstitched Zombie	|1|B
	Creature - Zombie 2/2
	At the beginning of your upkeep, sacrifice ~ unless you pay |B. */

	basic_upkeep(player, card, event, MANACOST_B(1));
	return 0;
}

int bounce_at_end_of_combat(int player, int card, event_t event)
{
	if (end_of_combat_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		card_instance_t* instance = get_card_instance(player, card);
		if( ! check_state(instance->damage_target_player, instance->damage_target_card, STATE_OUBLIETTED) ){
			bounce_permanent(instance->damage_target_player, instance->damage_target_card);
		}
	}

	if( trigger_condition == TRIGGER_END_COMBAT && affect_me(player, card) && reason_for_trigger_controller == player
		&& event == EVENT_END_TRIGGER )	// If trigger is countered, it doesn't repeat next combat
		kill_card(player, card, KILL_EXILE);

  return 0;
}
int card_windscouter(int player, int card, event_t event){ // also code for Phantom Whelp and Quicksilver Behemoth uses this
	/* CARD_ID_WINDSCOUTER	4917
	Windscouter	|3|U
	Creature - Human Scout 3/3
	Flying
	When ~ attacks or blocks, return it to its owner's hand at end of combat. (Return it only if it's on the battlefield.) */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if( event == EVENT_DAT_ABILITY || (blocking(player, card, event) && !is_humiliated(player, card, AL_TRIG)) ){
		create_targetted_legacy_effect(player, card, &bounce_at_end_of_combat, player, card);
	}
	return 0;
}

int card_wing_storm(int player, int card, event_t event){
	/* CARD_ID_WING_STORM	4918
	Wing Storm	|2|G
	Sorcery
	~ deals damage to each player equal to twice the number of creatures with flying that player controls. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		APNAP(p,
				{
					int amount = 2*check_battlefield_for_special_card(player, card, p, CBFSC_GET_COUNT, &this_test);
					if( amount ){
						damage_player(p, amount, player, card);
					}
				}
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_wintermoon_mesa(int player, int card, event_t event){
	/* CARD_ID_WINTERMOON_MESA	4919
	Wintermoon Mesa	""
	Land
	~ enters the battlefield tapped.
	|T: Add |C.
	|2, |T, Sacrifice ~: Tap two target lands. */

	comes_into_play_tapped(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_TAP_LANDS
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL) )
		{
			choice = CHOICE_TAP_LANDS;
		}
		instance->info_slot = choice;

		if( ! IS_AI(player) && choice == CHOICE_TAP_LANDS  ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Get mana", 1, 1,
							"Tap 2 target lands", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_TAP_LANDS ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_LAND");
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
			else{
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				if( ! new_pick_target(&td, "TARGET_LAND", 1, 1) ){
					state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
					remove_state(player, card, STATE_TAPPED);
					return 0;
				}
				kill_card(player, card, KILL_SACRIFICE);
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
				tapped_for_mana_color = -1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_TAP_LANDS ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				if( validate_target(player, card, &td, i) ){
					tap_card(instance->targets[i].player, instance->targets[i].card);
				}
			}
		}
	}

	return 0;
}

static int zerapa_minotaur_legacy(int player, int card, event_t event ){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->targets[0].player > -1 ){
			if( get_id(instance->targets[0].player, instance->targets[0].card) != CARD_ID_ZERAPA_MINOTAUR ){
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

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_ACTIVATE ){
			ai_modifier += ((get_card_instance(p, c)->regen_status & KEYWORD_FIRST_STRIKE) ? 24 : -24);
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int leg = pump_ability_until_eot(p, c, p, c, 0, 0, KEYWORD_FIRST_STRIKE, 0);
			if (leg != -1){
				get_card_instance(p, leg)->targets[4].player = 0;	// remove keyword
			}
		}
		int flags = 1-player == IS_AI(1-player) ? GAA_ONCE_PER_TURN : 0;
		return granted_generic_activated_ability(p, c, player, card, event, flags, MANACOST_X(2), 0, NULL, NULL);
	}

	return 0;
}

int card_zerapa_minotaur(int player, int card, event_t event){// in progres make ai get can loses first strike in combat
	/* CARD_ID_ZERAPA_MINOTAUR	4921
	Zerapa Minotaur	|2|R|R
	Creature - Minotaur 3/3
	First strike
	|2: ~ loses first strike until end of turn. Any player may activate this ability. */

	if( event == EVENT_STATIC_EFFECTS && in_play(player, card) && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		int c;
		int found = 0;
		for(int p=0; p<2; p++){
			for(c=0; c <= active_cards_count[p]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
					card_instance_t *inst = get_card_instance(p, c);
					if( inst->info_slot_fn == zerapa_minotaur_legacy ){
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
		if( ! found && instance->targets[9].card != 66 ){
			create_legacy_activate_for_opponent(player, card, &zerapa_minotaur_legacy, player, card);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_ACTIVATE ){
		ai_modifier += ((get_card_instance(player, card)->regen_status & KEYWORD_FIRST_STRIKE) ? 48 : -48);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int leg = pump_ability_until_eot(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 0, 0, KEYWORD_FIRST_STRIKE, 0);
		if (leg != -1){
			get_card_instance(instance->parent_controller, leg)->targets[4].player = 0;	// remove keyword
		}
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
}
