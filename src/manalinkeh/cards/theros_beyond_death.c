#include "manalink.h"

extern int hack_allow_sorcery_if_rules_engine_is_only_effect;	//Underworld Breach will emulate the behavior of the Rules Engine
int escape(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white, int num_exile){
	/*
	702.137. Escape
	702.137a Escape represents a static ability that functions while the card with escape is in a player's graveyard. "Escape [cost]" means "You may cast this card from your graveyard by paying [cost] rather than paying its mana cost."
		Casting a spell using its escape ability follows the rules for paying alternative costs in rules 601.2b and 601.2f-h.
	702.137b A spell or permanent "escaped" if that spell or the spell that became that permanent as it resolved was cast from a graveyard with an escape ability.
	702.137c An ability that reads "[This permanent] escapes with . . ." means "If this permanent escaped, it enters the battlefield with . . ." That ability may have a triggered ability linked to it that triggers
		"When it enters the battlefield this way." (See rule 603.11.) Such a triggered ability triggers when that permanent enters the battlefield after its replacement effect was applied, even if that replacement effect had no effect.*/
	if(!IS_CASTING_FROM_GRAVE(event))
		return 0;

	if(event == EVENT_GRAVEYARD_ABILITY){
		int rv = 0;
		if( has_mana_multi( player, colorless, black, blue, green, red, white ) &&
				(count_graveyard(player) > num_exile) &&
				((rv = can_legally_play_csvid_now(player, get_id(player, card), event)) || (hack_allow_sorcery_if_rules_engine_is_only_effect == 1 && stack_size == 1))	//for Underworld Breach
		){
			if( rv == 99 )
				return GA_ESCAPE | GA_INTERRUPT_ABILITY;
			return GA_ESCAPE;
		}
	}
	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		card_instance_t *instance = get_card_instance(player, card);
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to exile for escape.");
		this_test.id = 904;
		this_test.id_flag = DOESNT_MATCH;
		if( charge_mana_multi( player, colorless, black, blue, green, red, white ) ){
			int src = instance->targets[3].card;
			int pos = validate_target_from_grave_source(player, card, player, 3);
			if( pos == -1 )
				return -1;
			int iid = turn_card_in_grave_face_down(player, pos);
			select_multiple_cards_from_graveyard(player, player, -1, AI_MIN_VALUE, &this_test, num_exile, &instance->targets[0]);
			int new_pos = find_in_graveyard_by_source(player, src, pos);
			turn_card_in_grave_face_up(player, new_pos, iid);
		}
		if( spell_fizzled != 1 ){
			int i;
			for(i=0; i<num_exile; i++){
				rfg_card_from_grave(player, instance->targets[i].player);
			}
			return GAPAID_REMOVE;
		}
	}
	return 0;
}

static int escape_with_counters(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white, int num_exile, int num_counters){
	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && affect_me(player, card) && check_special_flags3(player, card, SF3_ESCAPE) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, num_counters);
	}

	return escape(player, card, event, colorless, black, blue, green, red, white, num_exile) ;
}

static int thb_god(int player, int card, event_t event, int color1, int color2, int amount){

	if( (event == EVENT_CAN_CAST || event == EVENT_SHOULD_AI_PLAY) && (!is_what(player, card, TYPE_CREATURE) || in_hand(player, card)) )
		return global_enchantment(player, card, event);

	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE || event == EVENT_CHANGE_TYPE) && affect_me(player, card) && !(land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS) ){
		card_instance_t* inst = get_card_instance(player, card);

		if( event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE ){
			inst->targets[7].card = get_original_internal_card_id(player, card);
		}
		if( devotion(player, card, color1, color2) < amount ){
			int change_to, iid = inst->internal_card_id;

			type_t cur_typ = cards_data[iid].type;
			type_t new_typ = cur_typ;
			new_typ &= ~TYPE_CREATURE;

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
				inst->backup_internal_card_id = inst->internal_card_id = change_to;
			}
			if( event == EVENT_CHANGE_TYPE )
				event_result = change_to;
		}
		else if( event == EVENT_CHANGE_TYPE){
			event_result = inst->backup_internal_card_id = inst->internal_card_id = get_card_instance(player, card)->targets[7].player = get_card_instance(player, card)->targets[7].card;
		}
	}

	return 0;
}

	/*
	CARD_ID_ACOLYTE_OF_AFFLICTION	20804
	Acolyte of Affliction	|2|B|G
	Creature - Human Cleric 2/3
	When ~ enters the battlefield, put the top two cards of your library into your graveyard, then you may return a permanent card from your graveyard to your hand.
	*/

int card_agonizing_remorse(int player, int card, event_t event){
	/*
	CARD_ID_AGONIZING_REMORSE	20805
	Agonizing Remorse	|1|B
	Sorcery
	Target opponent reveals their hand. You choose a nonland card from it or a card from their graveyard. Exile that card. You lose 1 life.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int result = -1;
			try_again:
			if( hand_count[instance->targets[0].player] > 0 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Opponent's hand: Select a card to exile.");
				this_test.type_flag = 1;
				result = new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_HAND, TUTOR_RFG, 0, AI_MAX_VALUE, &this_test);
			}
			if( result <= -1 && get_grave(instance->targets[0].player)[0] != -1 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Opponent's graveyard: Select a card to exile.");
				this_test.type_flag = 1;
				result = new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MAX_VALUE, &this_test);
			}
			if( result > -1 ){
				lose_life(player, 1);
			}
			else if( hand_count[instance->targets[0].player] > 0 || get_grave(instance->targets[0].player)[0] != -1 ){
				goto try_again;
			}
			else{
				spell_fizzled = 1;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

	/*
	CARD_ID_ALIRIOS_ENRAPTURED	20806
	Alirios, Enraptured	|2|U
	Legendary Creature - Human 2/3
	~ enters the battlefield tapped.
	~ doesn't untap during your untap step if you control a Reflection.
	When ~ enters the battlefield, create a 3/2 |Sblue Reflection creature token.
	*/

	/*
	CARD_ID_ALLURE_OF_THE_UNKNOWN	20807
	Allure of the Unknown	|3|B|R
	Sorcery
	Reveal the top six cards of your library. An opponent exiles a nonland card from among them, then you put the rest into your hand. That opponent may cast the exiled card without paying its mana cost.
	*/

int card_alseid_of_lifes_bounty(int player, int card, event_t event){
	/*
	CARD_ID_ALSEID_OF_LIFES_BOUNTY	20808
	Alseid of Life's Bounty	|W
	Enchantment Creature - Nymph 1/1
	Lifelink
	|1, Sacrifice ~: Target creature or enchantment you control gains protection from the color of your choice until end of turn.
	*/
	lifelink(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);
	td.preferred_controller = player;
	td.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card,
									0, 0, select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td, "Select target creature or enchantment you control.");
}
	/*
	CARD_ID_ALTAR_OF_THE_PANTHEON	20809
	Altar of the Pantheon	|3
	Artifact
	Your devotion to each color and each combination of colors is increased by one.
	|T: Add one mana of any color. If you control a God, a Demigod, or a legendary enchantment, you gain 1 life.
	*/

static int anax_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_ANAX_HARDENED_IN_THE_FORGE ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( in_play(affected_card_controller, affected_card) && affected_card_controller == player){
			int kill_code = get_card_instance(affected_card_controller, affected_card)->kill_code;
			if( kill_code ){
				card_instance_t *instance = get_card_instance(player, card);
				if( instance->damage_target_player > -1 ){
					int p = instance->damage_target_player;
					int c = instance->damage_target_card;
					if( affect_me(p, c) ){
						//Will trigger also if Anax is not a creature when it goes into the graveyard;
						if( ! is_what(p, c, TYPE_CREATURE) && !is_this_dying(p, c) && !is_token(p, c) ){
							if( instance->targets[11].player < 0 ){
								instance->targets[11].player = 0;
							}
							SET_BYTE0(instance->targets[11].player)+=1+card_counts[player][CCOUNTS_TEYSA_KARLOV];
						}
						instance->damage_target_player = instance->damage_target_card = -1;
						remove_status(player, card, STATUS_INVISIBLE_FX);
					}
				}
				if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_this_dying(affected_card_controller, affected_card) && !is_token(affected_card_controller, affected_card)){
					test_definition_t test;
					default_test_definition(&test, TYPE_CREATURE);
					test.type_flag = F1_NO_TOKEN;
					count_for_gfp_ability(player, card, event, player, -1, &test);
					if( get_power(affected_card_controller, affected_card) >= 4 )
						get_card_instance(player, card)->targets[11].player += 1+card_counts[player][CCOUNTS_TEYSA_KARLOV];
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SATYR, &token);
		token.special_infos = 66;
		token.pow = token.tou = 1;
		token.qty = BYTE0(result);
		generate_token(&token);

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && get_card_instance(player, card)->damage_target_player == -1 ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_anax_hardened_in_the_forge(int player, int card, event_t event){
  if (card == -1) {
    if (player >= 0 && event == EVENT_POWER)
      set_characteristic_pt(devotion(player, -1, COLOR_RED, 0));
    return 0;
  }

	/*
	CARD_ID_ANAX_HARDENED_IN_THE_FORGE	20810
	Anax, Hardened in the Forge	|1|R|R
	Legendary Enchantment Creature - Demigod 100/3
	~'s power is equal to your devotion to |Sred. (Each |R in the mana costs of permanents you control counts toward your devotion to |Sred.)
	Whenever ~ or another nontoken creature you control dies, create a 1/1 |Sred Satyr creature token with "This creature can't block." If the creature had power 4 or greater, create two of those tokens instead.
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_POWER && affect_me(player, card) && player != -1 )
		set_characteristic_pt(devotion(player, card, COLOR_RED, 0));


	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == anax_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &anax_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && in_play(affected_card_controller, affected_card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;
		count_for_gfp_ability(player, card, event, player, -1, &test);
		if( get_power(affected_card_controller, affected_card) >= 4 )
			get_card_instance(player, card)->targets[11].player += 1+card_counts[player][CCOUNTS_TEYSA_KARLOV];
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result && in_play(player, card) ){
			if(in_play(player, card)->kill_code <= 0){
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_SATYR, &token);
				token.special_infos = 66;
				token.pow = token.tou = 1;
				token.qty = BYTE0(result);
				generate_token(&token);
			}
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_APHEMIA_THE_CACOPHONY	20811
	Aphemia, the Cacophony	|1|B
	Legendary Enchantment Creature - Harpy 2/1
	Flying
	At the beginning of your end step, you may exile an enchantment card from your graveyard. If you do, create a 2/2 |Sblack Zombie creature token.
	*/

	/*
	CARD_ID_ARASTA_OF_THE_ENDLESS_WEB	20812
	Arasta of the Endless Web	|2|G|G
	Legendary Enchantment Creature - Spider 3/5
	Reach
	Whenever an opponent casts an instant or sorcery spell, create a 1/2 |Sgreen Spider creature token with reach.
	*/

	/*
	CARD_ID_ARCHON_OF_FALLING_STARS	20813
	Archon of Falling Stars	|4|W|W
	Creature - Archon 4/4
	Flying
	When ~ dies, you may return target enchantment card from your graveyard to the battlefield.
	*/

	/*
	CARD_ID_ARCHON_OF_SUNS_GRACE	20814
	Archon of Sun's Grace	|2|W|W
	Creature - Archon 3/4
	Flying, lifelink
	Pegasus creatures you control have lifelink.
	Constellation - Whenever an enchantment enters the battlefield under your control, create a 2/2 |Swhite Pegasus creature token with flying.
	*/

	/*
	CARD_ID_ARENA_TRICKSTER	20815
	Arena Trickster	|3|R
	Creature - Human Shaman 3/3
	Whenever you cast your first spell during each opponent's turn, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_ASHIOKS_ERASURE	20816
	Ashiok's Erasure	|2|U|U
	Enchantment
	Flash
	When ~ enters the battlefield, exile target spell.
	Your opponents can't cast spells with the same name as the exiled card.
	When ~ leaves the battlefield, return the exiled card to its owner's hand.
	*/

	/*
	CARD_ID_ASHIOKS_FORERUNNER	20817
	Ashiok's Forerunner	|3|U|B
	Creature - Human Wizard 3/3
	Flash
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Ashiok, Sculptor of Fears, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

int card_ashiok_nightmare_muse(int player, int card, event_t event){
	/*
	CARD_ID_ASHIOK_NIGHTMARE_MUSE	20818
	Ashiok, Nightmare Muse	|3|U|B
	Legendary Planeswalker - Ashiok (5)
	+1: Create a 2/3 |Sblue and |Sblack Nightmare creature token with "Whenever this creature attacks or blocks, each opponent exiles the top two cards of their library."
	-3: Return target nonland permanent to its owner's hand, then that player exiles a card from their hand.
	-7: You may cast up to three face-up cards your opponents own from exile without paying their mana costs.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_BOUNCE,
		CHOICE_ULTIMATE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->mode = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
							"Nightmare token", 				1, 					5, 		+1,
							"Bounce & exile from hand", 	can_target(&td), 	10, 	-3,
							"Cast from exile", 				1, 					20, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_BOUNCE ){
			new_pick_target(&td, "TARGET_NONLAND_PERMANENT", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;

		if( choice == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_NIGHTMARE_TOKEN, &token);
			token.pow = 2;
			token.tou = 3;
			token.special_infos = 66;
			generate_token(&token);
		}

		if( choice == CHOICE_BOUNCE && valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			if( hand_count[instance->targets[0].player] ){
				int selected = -1;
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ANY);
				selected = new_select_a_card(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				rfg_card_in_hand(instance->targets[0].player, selected);
			}
		}

		if( choice == CHOICE_ULTIMATE ){
			if(count_rfg(1-player)){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_LAND, "Select a card to cast for free.");
				test.type_flag = DOESNT_MATCH;
				int i, max = MIN(3, special_count_zone(player, rfg_ptr[1-player], &test));
				for(i=0;i<max;i++){
					int retries = 1;
					retry:
					{int selected = new_select_a_card(player, 1-player, TUTOR_FROM_RFG, 0, AI_MAX_CMC, 0, &test);
					if(selected != -1){
						play_card_in_exile_for_free(player, 1-player, cards_data[rfg_ptr[1-player][selected]].id);
					}
					else if(retries){
						retries--;
						goto retry;
					}
					else{
						break;
					}}
				}
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

	/*
	CARD_ID_ASHIOK_SCULPTOR_OF_FEARS	20819
	Ashiok, Sculptor of Fears	|4|U|B
	Legendary Planeswalker - Ashiok (4)
	+2: Draw a card. Each player puts the top two cards of their library into their graveyard.
	-5: Put target creature card from a graveyard onto the battlefield under your control.
	-11: Gain control of all creatures target opponent controls.
	*/

	/*
	CARD_ID_ASPECT_OF_LAMPREY	20820
	Aspect of Lamprey	|3|B
	Enchantment - Aura
	Enchant creature you control
	When ~ enters the battlefield, target opponent discards two cards.
	Enchanted creature has lifelink.
	*/

	/*
	CARD_ID_ASPECT_OF_MANTICORE	20821
	Aspect of Manticore	|2|R
	Enchantment - Aura
	Flash
	Enchant creature
	When ~ enters the battlefield, enchanted creature gains first strike until end of turn.
	Enchanted creature gets +2/+0.
	*/

static int athreos_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_ATHREOS_SHROUD_VEILED ){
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
				if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && count_counters(affected_card_controller, affected_card, COUNTER_COIN) && !is_token(affected_card_controller, affected_card)){
					if( is_this_dying(affected_card_controller, affected_card) && check_for_death_trigger_removal(affected_card_controller, affected_card) )
						return 0;
					if( instance->targets[11].player < 0 ){
						instance->targets[11].player = 0;
					}
					int pos = BYTE0(instance->targets[11].player);
					int max = 10;
					if( pos < max ){
						SET_BYTE0(instance->targets[pos].player) = get_owner(affected_card_controller, affected_card);
						if( !is_this_dying(affected_card_controller, affected_card) )
							SET_BYTE1(instance->targets[pos].player) = KILL_EXILE;
						instance->targets[pos].card = get_original_internal_card_id(affected_card_controller, affected_card);
					}
					SET_BYTE0(instance->targets[11].player)++;
				}
			}
		}
	}

	int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *instance = get_card_instance(player, card);
		int i;
		for(i=1; i<amount; i++){
			int owner = BYTE0(instance->targets[i].player);
			int exile = BYTE1(instance->targets[i].player) == KILL_EXILE;
			int iid = instance->targets[i].card;
			if( exile ){
				if( check_rfg(player, cards_data[iid].id) ){
					int card_added = add_card_to_hand(player, iid);
					put_into_play(player, card_added);
				}
			}
			else{
				seek_grave_for_id_to_reanimate(player, -1, owner, cards_data[iid].id, REANIMATE_DEFAULT);
			}
			instance->targets[i].player = instance->targets[i].card = -1;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_athreos_shroud_veiled(int player, int card, event_t event){
	/*
	CARD_ID_ATHREOS_SHROUD_VEILED	20822
	Athreos, Shroud-Veiled	|4|W|B
	Legendary Enchantment Creature - God 4/7
	Indestructible
	As long as your devotion to |Swhite and |Sblack is less than seven, ~ isn't a creature.
	At the beginning of your end step, put a coin counter on another target creature.
	Whenever a creature with a coin counter on it dies or is put into exile, return that card to the battlefield under your control.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( eot_trigger(player, card, event) && current_turn == player ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.special = TARGET_SPECIAL_NOT_ME;
		if( can_target(&td) && pick_target(&td, "TARGET_ANOTHER_CREATURE") ){
			card_instance_t* inst = get_card_instance(player, card);
			add_counter(player, card, inst->targets[0].player, inst->targets[0].card, COUNTER_COIN);
			inst->number_of_targets = 0;
		}
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == athreos_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &athreos_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && count_counters(affected_card_controller, affected_card, COUNTER_COIN) && !is_token(affected_card_controller, affected_card)){
			if( is_this_dying(affected_card_controller, affected_card) && check_for_death_trigger_removal(affected_card_controller, affected_card) )
				return 0;

			card_instance_t* instance = get_card_instance(player, card);
			if( instance->targets[11].player < 0 ){
				instance->targets[11].player = 0;
			}
			int pos = BYTE0(instance->targets[11].player);
			int max = 10;
			if( pos < max ){
				SET_BYTE0(instance->targets[pos].player) = get_owner(affected_card_controller, affected_card);
				if( !is_this_dying(affected_card_controller, affected_card) )
					SET_BYTE1(instance->targets[pos].player) = KILL_EXILE;
				instance->targets[pos].card = get_original_internal_card_id(affected_card_controller, affected_card);
			}
			SET_BYTE0(instance->targets[11].player)++;
		}
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		card_instance_t *instance = get_card_instance(player, card);
		int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( amount ){
			int i;
			for(i=0; i<amount; i++){
				int owner = BYTE0(instance->targets[i].player);
				int exile = BYTE1(instance->targets[i].player) == KILL_EXILE;
				int iid = instance->targets[i].card;
				if( exile ){
					if( check_rfg(player, cards_data[iid].id) ){
						int card_added = add_card_to_hand(player, iid);
						put_into_play(player, card_added);
					}
				}
				else{
					seek_grave_for_id_to_reanimate(player, -1, owner, cards_data[iid].id, REANIMATE_DEFAULT);
				}
				instance->targets[i].player = instance->targets[i].card = -1;
			}
		}
	}

	return thb_god(player, card, event, COLOR_WHITE, COLOR_BLACK, 7);
}

	/*
	CARD_ID_ATRIS_ORACLE_OF_HALF_TRUTHS	20823
	Atris, Oracle of Half-Truths	|2|U|B
	Legendary Creature - Human Advisor 3/2
	Menace
	When ~ enters the battlefield, target opponent looks at the top three cards of your library and separates them into a face-down pile and a face-up pile. Put one pile into your hand and the other into your graveyard.
	*/

	/*
	CARD_ID_BLIGHT_BREATH_CATOBLEPAS	20824
	Blight-Breath Catoblepas	|4|B|B
	Creature - Beast 3/2
	When ~ enters the battlefield, target creature an opponent controls gets -X/-X until end of turn, where X is your devotion to |Sblack. (Each |B in the mana costs of permanents you control counts toward your devotion to |Sblack.)
	*/

	/*
	CARD_ID_BLOOD_ASPIRANT	20825
	Blood Aspirant	|1|R
	Creature - Satyr Berserker 1/1
	Whenever you sacrifice a permanent, put a +1/+1 counter on ~.
	|1|R, |T, Sacrifice a creature or enchantment: ~ deals 1 damage to target creature. That creature can't block this turn.
	*/

	/*
	CARD_ID_BRINE_GIANT	20826
	Brine Giant	|6|U
	Creature - Giant 5/6
	This spell costs |1 less to cast for each enchantment you control.
	*/

	/*
	CARD_ID_BRONZE_SWORD	20827
	Bronze Sword	|1
	Artifact - Equipment
	Equipped creature gets +2/+0.
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_BRONZEHIDE_LION	20828
	Bronzehide Lion	|G|W
	Creature - Cat 3/3
	|G|W: ~ gains indestructible until end of turn.
	When ~ dies, return it to the battlefield. It's an Aura enchantment with enchant creature you control and "|G|W: Enchanted creature gains indestructible until end of turn," and it loses all other abilities.
	*/

static int calix_obliviation_legacy(int player, int card, event_t event){
	card_instance_t* inst = get_card_instance(player, card);
	other_leaves_play(player, card, inst->damage_target_player, inst->damage_target_card, event, 0, 0);
	if (event == EVENT_LEAVES_PLAY_ABILITY){
		int i;
		for (i=0;i<18;i++){
			if( inst->targets[i].player != -1 ){
				int owner = inst->targets[i].player;
				int iid = inst->targets[i].card;
				if( check_rfg(owner, cards_data[iid].id) ){
					int card_added = add_card_to_hand(owner, iid);
					int good = 1;
					if( has_subtype(owner, card_added, SUBTYPE_AURA) ){
						good = call_card_function(owner, card_added, EVENT_CAN_CAST);
						if( good ){
							set_special_flags3(owner, card_added, SF3_IN_PLAY_DIRECTLY);
						}
					}
					if( good ){
						remove_card_from_rfg(owner, cards_data[iid].id);
						put_into_play(owner, card_added);
					}
					else{
						obliterate_card(owner, card_added);
					}
				}
			}
			else{
				break;
			}
		}
	}
	return 0;
}
int find_attached_legacy_effect_not_full(int player, int card, int (*func_ptr)(int, int, event_t), int target_player_id, int target_card){
	card_instance_t* inst;
	int eff;
	for (eff = 0; eff < active_cards_count[player]; ++eff){
		if( (inst = in_play(player, eff))
			&& inst->internal_card_id == LEGACY_EFFECT_CUSTOM && inst->info_slot_fn == func_ptr
			&& inst->damage_source_player == player && inst->damage_source_card == card
			&& inst->damage_target_player == target_player_id && inst->damage_target_card == target_card
			&& inst->targets[18].player == -1
		  ){
			return eff;
		}
	}
	return -1;
}
int card_calix_destinys_hand(int player, int card, event_t event){
	/*
	CARD_ID_CALIX_DESTINYS_HAND	20829
	Calix, Destiny's Hand	|2|G|W
	Legendary Planeswalker - Calix (4)
	+1: Look at the top four cards of your library. You may reveal an enchantment card from among them and put that card into your hand. Put the rest on the bottom of your library in a random order.
	-3: Exile target creature or enchantment you don't control until target enchantment you control leaves the battlefield.
	-7: Return all enchantment cards from your graveyard to the battlefield.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_OBLIVIATE,
		CHOICE_REPLENISH
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);
	td.allowed_controller = 1-player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_ENCHANTMENT);
	td1.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Reveal top 4", 	1,					 					5, 		+1,
							"Obliviate", 		can_target(&td) && can_target(&td1), 	10, 	-3,
							"Replenish", 		1, 										20, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_OBLIVIATE ){
			if( new_pick_target(&td, "Select target creature or enchantment you don't control.", 0, 1 | GS_LITERAL_PROMPT) )
				new_pick_target(&td1, "Select target enchantment you control.", 1, 1 | GS_LITERAL_PROMPT);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_REVEAL ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ENCHANTMENT, "Select an enchantment card");
			reveal_top_cards_of_library_and_choose(player, card, player, 4, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		}

		if( choice == CHOICE_OBLIVIATE && valid_target(&td) && validate_target(player, card, &td1, 1) ){
			int pp = instance->parent_controller, pc = instance->parent_card, tp0 = instance->targets[0].player, tc0 = instance->targets[0].card, tpe = instance->targets[1].player, tce = instance->targets[1].card;
			if (!is_token(tp0, tc0) && in_play(tp0, tc0)){
				int iid = get_original_internal_card_id(tp0, tc0);
				int csvid = cards_data[iid].id, csvids[2], meld;
				if( (meld = IS_MELDED(csvid)) ){
					unmeld(csvid, &csvids[0], &csvids[1]);
					iid = get_internal_card_id_from_csv_id(csvids[0]);
				}
				again:;
				int legacy = find_attached_legacy_effect_not_full(pp, pc, &calix_obliviation_legacy, tpe, tce);
				card_instance_t* leg;
				if( legacy != -1 ){
					leg = get_card_instance(player, legacy);
					int i;
					for(i=1;i<18;i++){
						if( leg->targets[i].player == -1 ){
							leg->targets[i].player = get_owner(tp0, tc0);
							leg->targets[i].card = iid;
							break;
						}
					}
				}
				else{
					leg = get_card_instance(player, create_targetted_legacy_effect(pp, pc, &calix_obliviation_legacy, tpe, tce));
					leg->targets[0].player = get_owner(tp0, tc0);
					leg->targets[0].card = iid;
				}
				if( meld ){
					iid = get_internal_card_id_from_csv_id(csvids[0]);
					meld = 0;
					goto again;
				}
			}
			kill_card(tp0, tc0, KILL_EXILE);
		}

		if( choice == CHOICE_REPLENISH ){
			test_definition_t test;
			default_test_definition(&test, TYPE_ENCHANTMENT);
			new_reanimate_all(player, card, player, &test, REANIMATE_DEFAULT);
		}
	}

	return planeswalker(player, card, event, 4);
}

	/*
	CARD_ID_CALLAPHE_BELOVED_OF_THE_SEA	20830
	Callaphe, Beloved of the Sea	|1|U|U
	Legendary Enchantment Creature - Demigod 100/3
	~'s power is equal to your devotion to |Sblue. (Each |U in the mana costs of permanents you control counts toward your devotion to |Sblue.)
	Creatures and enchantments you control have "Spells your opponents cast that target this permanent cost |1 more to cast."
	*/

	/*
	CARD_ID_CAPTIVATING_UNICORN	20831
	Captivating Unicorn	|4|W
	Creature - Unicorn 4/4
	Constellation - Whenever an enchantment enters the battlefield under your control, tap target creature an opponent controls.
	*/

	/*
	CARD_ID_CARELESS_CELEBRANT	20832
	Careless Celebrant	|1|R
	Creature - Satyr Shaman 2/1
	When ~ dies, it deals 2 damage to target creature or planeswalker an opponent controls.
	*/

	/*
	CARD_ID_CHAIN_TO_MEMORY	20833
	Chain to Memory	|U
	Instant
	Target creature gets -4/-0 until end of turn. Scry 2.
	*/

	/*
	CARD_ID_CHAINWEB_ARACNIR	20834
	Chainweb Aracnir	|G
	Creature - Spider 1/2
	Reach
	When ~ enters the battlefield, it deals damage equal to its power to target creature with flying an opponent controls.
	Escape-|3|G|G, Exile four other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with three +1/+1 counters on it.
	*/

int card_cling_to_dust(int player, int card, event_t event){
	/*
	CARD_ID_CLING_TO_DUST	20835
	Cling to Dust	|B
	Instant
	Exile target card from a graveyard. If it was a creature card, you gain 3 life. Otherwise, you draw a card.
	Escape-|3|B, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/
	if(IS_CASTING_FROM_GRAVE(event))
		return escape(player, card, event, MANACOST_XB(3,1), 5);

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, 1-player, 1);
		if( selected != -1 ){
			int crit = is_what(-1, get_grave(1-player)[selected], TYPE_CREATURE);
			rfg_card_from_grave(1-player, selected);
			if( crit ){
				gain_life(player, 3);
			}
			else{
				draw_a_card(player);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test);
}

	/*
	CARD_ID_COMMANDING_PRESENCE	20836
	Commanding Presence	|3|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2 and has first strike and "Whenever this creature deals combat damage to a player, create a 1/1 |Swhite Human Soldier creature token."
	*/

	/*
	CARD_ID_DALAKOS_CRAFTER_OF_WONDERS	20837
	Dalakos, Crafter of Wonders	|1|U|R
	Legendary Creature - Merfolk Artificer 2/4
	|T: Add |C|C. Spend this mana only to cast artifact spells or activate abilities of artifacts.
	Equipped creatures you control have flying and haste.
	*/

	/*
	CARD_ID_DAWN_EVANGEL	20838
	Dawn Evangel	|2|W
	Enchantment Creature - Human Cleric 2/3
	Whenever a creature dies, if an Aura you controlled was attached to it, return target creature card with converted mana cost 2 or less from your graveyard to your hand.
	*/

static int daxos_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_DAXOS_BLESSED_BY_THE_SUN ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t *instance= get_card_instance(player, card);
		if( in_play(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) )
		{
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			if( affect_me(p, c) ){
				instance->damage_target_player = instance->damage_target_card = -1;
				remove_status(player, card, STATUS_INVISIBLE_FX);
				if( instance->targets[11].player < 0 ){
					instance->targets[11].player = 0;
				}
				SET_BYTE2(instance->targets[11].player) = 1;
				return 0;
			}
			count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--){
			gain_life(player, 1);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_daxos_blessed_by_the_sun(int player, int card, event_t event){
	/*
	CARD_ID_DAXOS_BLESSED_BY_THE_SUN	20839
	Daxos, Blessed by the Sun	|W|W
	Legendary Enchantment Creature - Demigod 2/100
	~'s toughness is equal to your devotion to |Swhite. (Each |W in the mana costs of permanents you control counts toward your devotion to |Swhite.)
	Whenever another creature you control enters the battlefield or dies, you gain 1 life.
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_TOUGHNESS && affect_me(player, card) )
		set_characteristic_pt(devotion(player, card, COLOR_WHITE, 0));

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.not_me = 1;

	etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);

	if( event == EVENT_ETB_ABILITY )
		gain_life(player, 1);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == daxos_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &daxos_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY )
		count_for_gfp_ability(player, card, event, player, 0, &test);

	int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( amount )
		for(;amount>0;amount--)
			gain_life(player, 1);

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_DAYBREAK_CHIMERA	20840
	Daybreak Chimera	|3|W|W
	Creature - Chimera 3/3
	This spell costs |X less to cast, where X is your devotion to |Swhite. (Each |W in the mana costs of permanents you control counts toward your devotion to |Swhite.)
	Flying
	*/

	/*
	CARD_ID_DEATHBELLOW_WAR_CRY	20841
	Deathbellow War Cry	|5|R|R|R
	Sorcery
	Search your library for up to four Minotaur creature cards with different names, put them onto the battlefield, then shuffle your library.
	*/

	/*
	CARD_ID_DEMON_OF_LOATHING	20842
	Demon of Loathing	|5|B|B
	Creature - Demon 7/7
	Flying, trample
	Whenever ~ deals combat damage to a player, that player sacrifices a creature.
	*/

	/*
	CARD_ID_DENY_THE_DIVINE	20843
	Deny the Divine	|2|U
	Instant
	Counter target creature or enchantment spell. If that spell is countered this way, exile it instead of putting it into its owner's graveyard.
	*/

int card_destiny_spinner(int player, int card, event_t event){
	/*
	CARD_ID_DESTINY_SPINNER	20844
	Destiny Spinner	|1|G
	Enchantment Creature - Human 2/3
	Creature and enchantment spells you control can't be countered.
	|3|G: Target land you control becomes an X/X Elemental creature with trample and haste until end of turn, where X is the number of enchantments you control. It's still a land.
	*/
	if( !(is_humiliated(player, card, AL_STATIC)) ){
		type_uncounterable(player, card, event, player, TYPE_CREATURE | TYPE_ENCHANTMENT, NULL);
	}
	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			int pt = count_permanents_by_type(player, TYPE_ENCHANTMENT);
			int legacy = land_animation2(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
							1, pt, pt, KEYWORD_TRAMPLE, SP_KEYWORD_HASTE, 0, 0);
			get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XG(3, 1), 0, &td, "Select target land you control.");
}

	/*
	CARD_ID_DEVOURER_OF_MEMORY	20845
	Devourer of Memory	|U|B
	Creature - Nightmare 2/1
	Whenever one or more cards are put into your graveyard from your library, ~ gets +1/+1 until end of turn and can't be blocked this turn.
	|1|U|B: Put the top card of your library into your graveyard.
	*/

	/*
	CARD_ID_DISCORDANT_PIPER	20846
	Discordant Piper	|1|B
	Creature - Zombie Satyr 2/1
	When ~ dies, create a 0/1 |Swhite Goat creature token.
	*/

	/*
	CARD_ID_DRAG_TO_THE_UNDERWORLD	20847
	Drag to the Underworld	|2|B|B
	Instant
	This spell costs |X less to cast, where X is your devotion to |Sblack. (Each |B in the mana costs of permanents you control counts toward your devotion to |Sblack.)
	Destroy target creature.
	*/

	/*
	CARD_ID_DREADFUL_APATHY	20848
	Dreadful Apathy	|2|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature can't attack or block.
	|2|W: Exile enchanted creature.
	*/

int card_dream_trawler(int player, int card, event_t event){
	/*
	CARD_ID_DREAM_TRAWLER	20849
	Dream Trawler	|2|W|W|U|U
	Creature - Sphinx 3/5
	Flying, lifelink
	Whenever you draw a card, ~ gets +1/+0 until end of turn.
	Whenever ~ attacks, draw a card.
	Discard a card: ~ gains hexproof until end of turn. Tap it.
	*/
	lifelink(player, card, event);

	if( card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) )
		pump_until_eot_merge_previous(player, card, player, card, 1, 0);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
		draw_a_card(player);

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_ACTIVATE ){
		get_card_instance(player, card)->info_slot = 66;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* inst = get_card_instance(player, card);
		int p = inst->parent_controller, c = inst->parent_card;
		pump_ability_until_eot_no_repeat(player, card, p, c, 0, SP_KEYWORD_HEXPROOF);
		tap_card(p, c);
		if(get_card_instance(p, c)->info_slot == 66){
			ai_modifier -= 20;
		}
		if(check_for_special_ability(p, c, SP_KEYWORD_HEXPROOF))
			ai_modifier -= 50;
		get_card_instance(p, c)->info_slot = 0;
	}

	if( event == EVENT_STATIC_EFFECTS && get_card_instance(player, card)->info_slot == 66 && stack_size == 0 )
		get_card_instance(player, card)->info_slot = 0;

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

	/*
	CARD_ID_DREAMSHAPER_SHAMAN	20850
	Dreamshaper Shaman	|5|R
	Enchantment Creature - Minotaur Shaman 5/4
	At the beginning of your end step, you may pay |2|R and sacrifice a nonland permanent. If you do, reveal cards from the top of your library until you reveal a nonland permanent card. Put that card onto the battlefield and the rest on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_DREAMSTALKER_MANTICORE	20851
	Dreamstalker Manticore	|2|R
	Enchantment Creature - Manticore 4/2
	Whenever you cast your first spell during each opponent's turn, ~ deals 1 damage to any target.
	*/

int card_dryad_of_the_ilysian_grove(int player, int card, event_t event){
	/*
	CARD_ID_DRYAD_OF_THE_ILYSIAN_GROVE	20852
	Dryad of the Ilysian Grove	|2|G
	Enchantment Creature - Nymph 2/4
	You may play an additional land on each of your turns.
	Lands you control are every basic land type in addition to their other types.
	*/
	check_playable_lands(player);
	all_lands_are_basiclandtype(player, card, event, player, COLOR_BLACK, SUBTYPE_SWAMP);
	all_lands_are_basiclandtype(player, card, event, player, COLOR_BLUE, SUBTYPE_ISLAND);
	all_lands_are_basiclandtype(player, card, event, player, COLOR_GREEN, SUBTYPE_FOREST);
	all_lands_are_basiclandtype(player, card, event, player, COLOR_RED, SUBTYPE_MOUNTAIN);
	all_lands_are_basiclandtype(player, card, event, player, COLOR_WHITE, SUBTYPE_PLAINS);
	if(event == EVENT_RESOLVE_SPELL)
		recalculate_all_cards_in_play();
	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_EAT_TO_EXTINCTION	20853
	Eat to Extinction	|3|B
	Instant
	Exile target creature or planeswalker. Look at the top card of your library. You may put that card into your graveyard.
	*/

	/*
	CARD_ID_EIDOLON_OF_INSPIRATION	20854
	Eidolon of Inspiration	|1|W|W
	Enchantment Creature - Spirit 2/2
	At the beginning of combat on your turn, target creature you control gets +2/+0 until end of turn.
	*/

	/*
	CARD_ID_EIDOLON_OF_OBSTRUCTION	20855
	Eidolon of Obstruction	|1|W
	Enchantment Creature - Spirit 2/1
	First strike
	Loyalty abilities of planeswalkers your opponents control cost |1 more to activate.
	*/

	/*
	CARD_ID_EIDOLON_OF_PHILOSOPHY	20856
	Eidolon of Philosophy	|U
	Enchantment Creature - Spirit 1/2
	|6|U, Sacrifice ~: Draw three cards.
	*/

	/*
	CARD_ID_ELITE_INSTRUCTOR	20857 => 0x20033b5 card_merfolk_traders
	Elite Instructor	|2|U
	Creature - Human Wizard 2/2
	When ~ enters the battlefield, draw a card, then discard a card.
	*/

static void elspeth_counters(int s_player, int s_card, int t_player, int t_card){
	if( is_planeswalker(t_player, t_card) ){
		hack_silent_counters = 1;
		add_counters(s_player, s_card, t_player, t_card, COUNTER_LOYALTY, 1);
		hack_silent_counters = 0;
	}
	else if( is_what(t_player, t_card, TYPE_CREATURE) ){
		hack_silent_counters = 1;
		add_1_1_counters(s_player, s_card, t_player, t_card, 1);
		hack_silent_counters = 0;
	}
}
int card_elspeth_conquers_death(int player, int card, event_t event){
	/*
	CARD_ID_ELSPETH_CONQUERS_DEATH	20858
	Elspeth Conquers Death	|3|W|W
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Exile target permanent an opponent controls with converted mana cost 3 or greater.
	II - Noncreature spells your opponents cast cost |2 more to cast until your next turn.
	III - Return target creature or planeswalker card from your graveyard to the battlefield. Put a +1/+1 counter or a loyalty counter on it.
	*/
	if( event == EVENT_CAN_SKIP_TURN && current_turn == player )
		get_card_instance(player, card)->info_slot = 0;

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == 1-player && get_card_instance(player, card)->info_slot == 66 ){
		if( ! is_what(affected_card_controller, affected_card, TYPE_LAND) && ! is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
			COST_COLORLESS += 2;
		}
	}

	if( event == EVENT_CHAPTER1 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = 1-player;
		td.special = TARGET_SPECIAL_CMC_GREATER_OR_EQUAL;
		td.extra = 3;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target permanent an opponent controls with converted mana cost 3 or greater.", 0, 1 | GS_LITERAL_PROMPT ) ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
	}

	if( event == EVENT_CHAPTER2 )
		get_card_instance(player, card)->info_slot = 66;

	if( event == EVENT_CHAPTER3 ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select target creature or planeswalker card.");
		if( select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &test, 0) ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent_with_function(player, card, player, selected, REANIMATE_DEFAULT, &elspeth_counters);
			}
		}
	}
	return saga(player, card, event, 3);
}

	/*
	CARD_ID_ELSPETHS_DEVOTEE	20859
	Elspeth's Devotee	|2|W|W
	Creature - Human Soldier 3/3
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Elspeth, Undaunted Hero, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

int card_elspeths_nightmare(int player, int card, event_t event){
	/*
	CARD_ID_ELSPETHS_NIGHTMARE	20860
	Elspeth's Nightmare	|2|B
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Destroy target creature an opponent controls with power 2 or less.
	II - Target opponent reveals their hand. You choose a noncreature, nonland card from it. That player discards that card.
	III - Exile target opponent's graveyard.
	*/
	if( event == EVENT_CHAPTER1 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.power_requirement = 2 | TARGET_PT_LESSER_OR_EQUAL;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target creature an opponent controls with power 2 or less.", 0, 1 | GS_LITERAL_PROMPT ) ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	if( event == EVENT_CHAPTER2 ){
		if( target_opponent(player, card) ){
			ec_definition_t ec;
			default_ec_definition(1-player, player, &ec);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_LAND, "Select a nonland, noncreature card.");
			this_test.type_flag = DOESNT_MATCH;
			new_effect_coercion(&ec, &this_test);
		}
	}

	if( event == EVENT_CHAPTER3 ){
		if( target_opponent(player, card) )
			rfg_whole_graveyard(1-player);
	}

	return saga(player, card, event, 3);
}

int card_elspeth_suns_nemesis(int player, int card, event_t event){
	/*
	CARD_ID_ELSPETH_SUNS_NEMESIS	20861
	Elspeth, Sun's Nemesis	|2|W|W
	Legendary Planeswalker - Elspeth (5)
	-1: Up to two target creatures you control each get +2/+1 until end of turn.
	-2: Create two 1/1 |Swhite Human Soldier creature tokens.
	-3: You gain 5 life.
	Escape-|4|W|W, Exile four other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/
	check_legend_rule(player, card, event);

	if( IS_CASTING_FROM_GRAVE(event) ){
		return escape(player, card, event, MANACOST_XW(4, 2), 4);
	}

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}
	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.allow_cancel = 3;

	enum{
		CHOICE_PUMP = 1,
		CHOICE_TOKENS,
		CHOICE_LIFE
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Pump creatures", 	1, 					10, 	-1,
							"Create tokens", 	1,					10, 	-2,
							"Gain life", 		1,					10, 	-3);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_PUMP ){
			int trgs = 0;
			while( trgs < 2 && can_target(&td) ){
				if( select_target(player, card, &td, " Select target creature.", &(instance->targets[trgs])) ){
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
		int choice = instance->info_slot;

		if( choice == CHOICE_PUMP ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				pump_until_eot_merge_previous(player, card, instance->targets[i].player, instance->targets[i].card, 2, 1);
			}
			instance->number_of_targets = 0;
		}

		if( choice == CHOICE_TOKENS ){
			generate_tokens_by_id(player, card, CARD_ID_SOLDIER, 2);
		}

		if( choice == CHOICE_LIFE ){
			gain_life(player, 5);
		}
	}

	return planeswalker(player, card, event, 5);
}

	/*
	CARD_ID_ELSPETH_UNDAUNTED_HERO	20862
	Elspeth, Undaunted Hero	|2|W|W|W
	Legendary Planeswalker - Elspeth (5)
	+2: Put a +1/+1 counter on each of up to two target creatures.
	-2: Search your library and/or graveyard for a card named Sunlit Hoplite and put it onto the battlefield. If you search your library this way, shuffle it.
	-8: Until end of turn, creatures you control gain flying and get +X/+X, where X is your devotion to |Swhite.
	*/

	/*
	CARD_ID_ENEMY_OF_ENLIGHTENMENT	20863
	Enemy of Enlightenment	|5|B
	Enchantment Creature - Demon 5/5
	Flying
	~ gets -1/-1 for each card in your opponents' hands.
	At the beginning of your upkeep, each player discards a card.
	*/

	/*
	CARD_ID_ENIGMATIC_INCARNATION	20864
	Enigmatic Incarnation	|2|G|U
	Enchantment
	At the beginning of your end step, you may sacrifice another enchantment. If you do, search your library for a creature card with converted mana cost equal to 1 plus the sacrificed enchantment's converted mana cost, put that card onto the battlefield, then shuffle your library.
	*/

	/*
	CARD_ID_ENTRANCING_LYRE	20865
	Entrancing Lyre	|3
	Artifact
	You may choose not to untap ~ during your untap step.
	|X, |T: Tap target creature with power X or less. It doesn't untap during its controller's untap step for as long as ~ remains tapped.
	*/

int card_ereboss_intervention(int player, int card, event_t event){
	/*
	CARD_ID_EREBOSS_INTERVENTION	20866
	Erebos's Intervention	|X|B
	Instant
	Choose one -
	* Target creature gets -X/-X until end of turn. You gain X life.
	* Exile up to twice X target cards from graveyards.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)){
		int ab2 = (count_graveyard(player) && graveyard_has_shroud(player)) || (count_graveyard(1-player) && !graveyard_has_shroud(1-player));

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE,
							"Debuff creature & gain life", can_target(&td), 5,
							"Exile cards from graveyards", ab2, 			5);
		if(!choice){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_CREATURE", 1, NULL);
		}
		if( choice == 2 ){
			int old_max = max_x_value;
			max_x_value = 9;
			if(generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL) ){
				select_multiple_cards_from_either_graveyard(player, card, 0, AI_MIN_VALUE, AI_MAX_VALUE, NULL, 2*inst->info_slot, &inst->targets[0]);
			}
			max_x_value = old_max;
		}
		inst->eot_toughness = choice;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = inst->eot_toughness, x = inst->info_slot;
		if( choice == 1 ){
			pump_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, -x, -x);
			gain_life(player, x);
		}
		if( choice == 2 ){
			int i;
			for(i=0;i<2*x;i++){
				int selected;
				if( (selected = validate_target_from_grave_source(player, card, inst->targets[i].player>>16, i)) != -1 ){
					rfg_card_from_grave(inst->targets[i].player>>16, selected);
				}
				else{
					break;
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

static int erebos_thb_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_EREBOS_BLEAK_HEARTED ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t *instance= get_card_instance(player, card);
		if( in_play(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) )
		{
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			if( affect_me(p, c) ){
				instance->damage_target_player = instance->damage_target_card = -1;
				remove_status(player, card, STATUS_INVISIBLE_FX);
				if( instance->targets[11].player < 0 ){
					instance->targets[11].player = 0;
				}
				SET_BYTE2(instance->targets[11].player) = 1;
				return 0;
			}
			count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while(amount){
			if( can_pay_life(player, 2) ){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
									"Pay 2 life", 1, life[player],
									"Decline", 1, 5,
									"Done", 1, 5);
				if( choice == 1){
					lose_life(player, 2);
					draw_a_card(player);
				}
				else if( choice == 3 ){
					break;
				}
				result--;
			}
			else{
				break;
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_erebos_bleak_hearted(int player, int card, event_t event){
	/*
	CARD_ID_EREBOS_BLEAK_HEARTED	20867
	Erebos, Bleak-Hearted	|3|B
	Legendary Enchantment Creature - God 5/6
	Indestructible
	As long as your devotion to |Sblack is less than five, ~ isn't a creature.
	Whenever another creature you control dies, you may pay 2 life. If you do, draw a card.
	|1|B, Sacrifice another creature: Target creature gets -2/-1 until end of turn.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == erebos_thb_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &erebos_thb_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		count_for_gfp_ability(player, card, event, player, 0, &test);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( result && get_card_instance(player, card)->kill_code <= 0 ){
		int amount = BYTE0(result);
		while(amount){
			if( can_pay_life(player, 2) ){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
									"Pay 2 life", 1, life[player],
									"Decline", 1, 5,
									"Done", 1, 5);
				if( choice == 1){
					lose_life(player, 2);
					draw_a_card(player);
				}
				else if( choice == 3 ){
					break;
				}
				result--;
			}
			else{
				break;
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return thb_god(player, card, event, COLOR_BLACK, 0, 5);

	card_instance_t* inst = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_until_eot_merge_previous(inst->parent_controller, inst->parent_card, inst->targets[0].player, inst->targets[0].card, -2, -1);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
	test.not_me = 1;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_XB(1, 1), 0, &td, "TARGET_CREATURE", 0, &test, 0);
}

	/*
	CARD_ID_ESCAPE_VELOCITY	20868
	Escape Velocity	|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+0 and has haste.
	Escape-|1|R, Exile two other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_EUTROPIA_THE_TWICE_FAVORED	20869
	Eutropia the Twice-Favored	|1|G|U
	Legendary Creature - Human Wizard 2/2
	Constellation - Whenever an enchantment enters the battlefield under your control, put a +1/+1 counter on target creature. That creature gains flying until end of turn.
	*/

	/*
	CARD_ID_FATEFUL_END	20870 => 0x200b867 card_bolt_of_keranos
	Fateful End	|2|R
	Instant
	~ deals 3 damage to any target. Scry 1.
	*/

	/*
	CARD_ID_FAVORED_OF_IROAS	20871
	Favored of Iroas	|2|W
	Creature - Human Soldier 2/2
	Constellation - Whenever an enchantment enters the battlefield under your control, ~ gains double strike until end of turn.
	*/

	/*
	CARD_ID_FINAL_DEATH	20872 => 0x200e56c card_oblivion_strike
	Final Death	|4|B
	Instant
	Exile target creature.
	*/

	/*
	CARD_ID_FINAL_FLARE	20873
	Final Flare	|2|R
	Instant
	As an additional cost to cast this spell, sacrifice a creature or enchantment.
	~ deals 5 damage to target creature.
	*/

	/*
	CARD_ID_FLICKER_OF_FATE	20874
	Flicker of Fate	|1|W
	Instant
	Exile target creature or enchantment, then return it to the battlefield under its owner's control.
	*/

	/*
	CARD_ID_FLUMMOXED_CYCLOPS	20875
	Flummoxed Cyclops	|3|R
	Creature - Cyclops 4/4
	Reach
	Whenever two or more creatures your opponents control attack, ~ can't block this combat.
	*/

	/*
	CARD_ID_FRUIT_OF_TIZERUS	20876
	Fruit of Tizerus	|B
	Sorcery
	Target player loses 2 life.
	Escape-|3|B, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

int card_funeral_rites(int player, int card, event_t event){
	/*
	CARD_ID_FUNERAL_RITES	20877
	Funeral Rites	|2|B
	Sorcery
	You draw two cards, lose 2 life, then mill two cards.
	*/
	if (event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 2);
		lose_life(player, 2);
		mill(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

	/*
	CARD_ID_FURIOUS_RISE	20878
	Furious Rise	|2|R
	Enchantment
	At the beginning of your end step, if you control a creature with power 4 or greater, exile the top card of your library. You may play that card until you exile another card with ~.
	*/

	/*
	CARD_ID_GALLIA_OF_THE_ENDLESS_DANCE	20879
	Gallia of the Endless Dance	|R|G
	Legendary Creature - Satyr 2/2
	Haste
	Other Satyrs you control get +1/+1 and have haste.
	Whenever you attack with three or more creatures, you may discard a card at random. If you do, draw two cards.
	*/

	/*
	CARD_ID_GLIMPSE_OF_FREEDOM	20880
	Glimpse of Freedom	|1|U
	Instant
	Draw a card.
	Escape-|2|U, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_GLORY_BEARERS	20881
	Glory Bearers	|3|W
	Enchantment Creature - Human Cleric 3/4
	Whenever another creature you control attacks, it gets +0/+1 until end of turn.
	*/

	/*
	CARD_ID_GRASPING_GIANT	20882
	Grasping Giant	|5|W
	Creature - Giant 5/7
	Vigilance
	Whenever ~ becomes blocked by a creature, exile that creature until ~ leaves the battlefield.
	*/

	/*
	CARD_ID_GRAVEBREAKER_LAMIA	20883
	Gravebreaker Lamia	|4|B
	Enchantment Creature - Snake Lamia 4/4
	Lifelink
	When ~ enters the battlefield, search your library for a card, put it into your graveyard, then shuffle your library.
	Spells you cast from your graveyard cost |1 less to cast.
	*/

	/*
	CARD_ID_GRIM_PHYSICIAN	20884 => 0x200dadb card_shambling_goblin
	Grim Physician	|B
	Creature - Zombie 1/1
	When ~ dies, target creature an opponent controls gets -1/-1 until end of turn.
	*/

int card_haktos_the_unscarred(int player, int card, event_t event){
	/*
	CARD_ID_HAKTOS_THE_UNSCARRED	20885
	Haktos the Unscarred	|R|R|W|W
	Legendary Creature - Human Warrior 6/1
	~ attacks each combat if able.
	As ~ enters the battlefield, choose 2, 3, or 4 at random.
	~ has protection from each converted mana cost other than the chosen number.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		card_instance_t* inst = get_card_instance(player, card);
		inst->info_slot = 2+internal_rand(2);
		char buffer[100];
		sprintf(buffer, " Haktos is susceptible\n to mana cost: %d ", inst->info_slot);
		do_dialog(player, player, card, -1, -1, buffer, 0);
	}
	if( ! is_humiliated(player, card, AL_STATIC) )
		attack_if_able(player, card, event);

	special_abilities2(player, card, event, SP_KEYWORD2_PROT_MISC);
	if( event == EVENT_PROT_MISC && affect_me(player, card)
			&& (BYTE3(event_result) == IPF_QUERY ||
				get_cmc(attacking_card_controller, attacking_card) != get_card_instance(player, card)->info_slot) ){
		event_result |= 1;
	}

	return 0;
}


	/*
	CARD_ID_HATEFUL_EIDOLON	20886
	Hateful Eidolon	|B
	Enchantment Creature - Spirit 1/2
	Lifelink
	Whenever an enchanted creature dies, draw a card for each Aura you controlled that was attached to it.
	*/

int card_heliods_intervention(int player, int card, event_t event){
	/*
	CARD_ID_HELIODS_INTERVENTION	20887
	Heliod's Intervention	|X|W|W
	Instant
	Choose one -
	* Destroy X target artifacts and/or enchantments.
	* Target player gains twice X life.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	target_definition_t td1;
	default_target_definition(player, card, &td1, 0);
	td1.zone = TARGET_ZONE_PLAYERS;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( can_target(&td) || can_target(&td1) )
			return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)){

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE,
							"Destroy artifacts & enchantments", can_target(&td), 5,
							"Gain life", can_target(&td1), 5);
		if(!choice){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			int old_max = max_x_value;
			max_x_value = target_available(player, card, &td);
			generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_ARTIFACT_ENCHANTMENT", x_value, NULL);
			max_x_value = old_max;
		}
		if( choice == 2 ){
			generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td1, "TARGET_PLAYER", 1, NULL);
		}
		inst->eot_toughness = choice;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = inst->eot_toughness, x = inst->info_slot;
		if( choice == 1 ){
			int i;
			for(i=0;i<x;i++){
				if( validate_target(player, card, &td, i) ){
					kill_card(inst->targets[i].player, inst->targets[i].card, KILL_DESTROY);
				}
			}
		}
		if( choice == 2 ){
			if( valid_target(&td1) )
				gain_life(inst->targets[0].player, 2*x);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

	/*
	CARD_ID_HELIODS_PUNISHMENT	20888
	Heliod's Punishment	|1|W
	Enchantment - Aura
	Enchant creature
	~ enters the battlefield with four task counters on it.
	Enchanted creature can't attack or block. It loses all abilities and has "|T: Remove a task counter from ~. Then if it has no task counters on it, destroy ~."
	*/

int card_heliod_sun_crowned(int player, int card, event_t event){
	/*
	CARD_ID_HELIOD_SUN_CROWNED	20889
	Heliod, Sun-Crowned	|2|W
	Legendary Enchantment Creature - God 5/5
	Indestructible
	As long as your devotion to |Swhite is less than five, ~ isn't a creature.
	Whenever you gain life, put a +1/+1 counter on target creature or enchantment you control.
	|1|W: Another target creature gains lifelink until end of turn.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t* inst = get_card_instance(player, card);
		inst->number_of_targets = 0;
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_ENCHANTMENT", 0, 1) ){
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
	}

	if(!IS_GAA_EVENT(event))
		return thb_god(player, card, event, COLOR_WHITE, 0, 5);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_NOT_ME;
	td.preferred_controller = player;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		card_instance_t* act;
		if( check_for_special_ability(inst->targets[0].player, inst->targets[0].card, SP_KEYWORD_LIFELINK) ||
				((act = has_activation_on_stack(player, card)) && act->targets[0].player == inst->targets[0].player && act->targets[0].card == inst->targets[0].card) ){
			ai_modifier -= 40;
		}
		else{
			ai_modifier += 40;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot_no_repeat(inst->parent_controller, inst->parent_card, inst->targets[0].player, inst->targets[0].card, 0, SP_KEYWORD_LIFELINK);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1,1), 0, &td, "TARGET_ANOTHER_CREATURE");
}

	/*
	CARD_ID_HERO_OF_THE_GAMES	20890
	Hero of the Games	|2|R
	Creature - Human Soldier 3/2
	Whenever you cast a spell that targets ~, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_HERO_OF_THE_NYXBORN	20891
	Hero of the Nyxborn	|1|R|W
	Enchantment Creature - Human Soldier 2/2
	When ~ enters the battlefield, create a 1/1 |Swhite Human Soldier creature token.
	Whenever you cast a spell that targets ~, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_HERO_OF_THE_PRIDE	20892
	Hero of the Pride	|1|W
	Creature - Cat Soldier 2/2
	Whenever you cast a spell that targets ~, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_HERO_OF_THE_WINDS	20893
	Hero of the Winds	|3|W
	Creature - Human Soldier 1/4
	Flying
	Whenever you cast a spell that targets ~, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_HEROES_OF_THE_REVEL	20894
	Heroes of the Revel	|4|R
	Creature - Satyr Soldier 4/4
	When ~ enters the battlefield, create a 1/1 |Sred Satyr creature token with "This creature can't block."
	Whenever you cast a spell that targets ~, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_HYDRAS_GROWTH	20895
	Hydra's Growth	|2|G
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, put a +1/+1 counter on enchanted creature.
	At the beginning of your upkeep, double the number of +1/+1 counters on enchanted creature.
	*/

	/*
	CARD_ID_HYRAX_TOWER_SCOUT	20896 => 0x200facf card_sparring_mummy
	Hyrax Tower Scout	|2|G
	Creature - Human Scout 3/3
	When ~ enters the battlefield, untap target creature.
	*/

	/*
	CARD_ID_ICHTHYOMORPHOSIS	20897
	Ichthyomorphosis	|2|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature loses all abilities and is a |Sblue Fish with base power and toughness 0/1.
	*/

	/*
	CARD_ID_ILYSIAN_CARYATID	20898
	Ilysian Caryatid	|1|G
	Creature - Plant 1/1
	|T: Add one mana of any color. If you control a creature with power 4 or greater, add two mana of any one color instead.
	*/

	/*
	CARD_ID_IMPENDING_DOOM	20899
	Impending Doom	|2|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +3/+3 and attacks each combat if able.
	When enchanted creature dies, ~ deals 3 damage to that creature's controller.
	*/

	/*
	CARD_ID_INCENDIARY_ORACLE	20900
	Incendiary Oracle	|1|R
	Creature - Human Shaman 2/2
	|1|R: ~ gets +1/+0 until end of turn.
	If a creature dealt damage by ~ this turn would die, exile it instead.
	*/

	/*
	CARD_ID_INEVITABLE_END	20901
	Inevitable End	|2|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature has "At the beginning of your upkeep, sacrifice a creature."
	*/

	/*
	CARD_ID_INSPIRE_AWE	20902
	Inspire Awe	|3|G
	Instant
	Prevent all combat damage that would be dealt this turn except combat damage that would be dealt by enchanted creatures and enchantment creatures. Scry 2.
	*/

	/*
	CARD_ID_IROASS_BLESSING	20903
	Iroas's Blessing	|3|R
	Enchantment - Aura
	Enchant creature you control
	When ~ enters the battlefield, it deals 4 damage to target creature or planeswalker an opponent controls.
	Enchanted creature gets +1/+1.
	*/

	/*
	CARD_ID_IRONSCALE_HYDRA	20904
	Ironscale Hydra	|3|G|G
	Creature - Hydra 5/5
	If a creature would deal combat damage to ~, prevent that damage and put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_IRREVERENT_REVELERS	20905
	Irreverent Revelers	|2|R
	Creature - Satyr 2/2
	When ~ enters the battlefield, choose one -
	* Destroy target artifact.
	* ~ gains haste until end of turn.
	*/

	/*
	CARD_ID_KARAMETRAS_BLESSING	20906
	Karametra's Blessing	|W
	Instant
	Target creature gets +2/+2 until end of turn. If it's an enchanted creature or enchantment creature, it also gains hexproof and indestructible until end of turn. (It can't be the target of spells or abilities your opponents control. Damage and effects that say "destroy" don't destroy it.)
	*/

int card_kiora_bests_the_sea_god(int player, int card, event_t event){
	/*
	CARD_ID_KIORA_BESTS_THE_SEA_GOD	20907
	Kiora Bests the Sea God	|5|U|U
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Create an 8/8 |Sblue Kraken creature token with hexproof.
	II - Tap all nonland permanents target opponent controls. They don't untap during their controller's next untap step.
	III - Gain control of target permanent an opponent controls. Untap it.
	*/
	if( event == EVENT_CHAPTER1 ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_KRAKEN, &token);
		token.pow = token.tou = 8;
		token.s_key_plus = SP_KEYWORD_HEXPROOF;
		generate_token(&token);
	}

	if( event == EVENT_CHAPTER2 ){
		int c;
		for(c = 0;c < active_cards_count[1-player];c++){
			if( in_play(1-player, c) && is_what(1-player, c, TYPE_PERMANENT) && !is_what(1-player, c, TYPE_LAND) )
				effect_frost_titan(player, card, 1-player, c);
		}
	}

	if( event == EVENT_CHAPTER3 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target permanent an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			gain_control_permanently(player, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
			untap_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
		}
	}

	return saga(player, card, event, 3);
}

	/*
	CARD_ID_KLOTHYSS_DESIGN	20908
	Klothys's Design	|5|G
	Sorcery
	Creatures you control get +X/+X until end of turn, where X is your devotion to |Sgreen. (Each |G in the mana costs of permanents you control counts toward your devotion to |Sgreen.)
	*/

int card_klothys_god_of_destiny(int player, int card, event_t event){
	/*
	CARD_ID_KLOTHYS_GOD_OF_DESTINY	20909
	Klothys, God of Destiny	|1|R|G
	Legendary Enchantment Creature - God 4/5
	Indestructible
	As long as your devotion to |Sred and |Sgreen is less than seven, ~ isn't a creature.
	At the beginning of your precombat main phase, exile target card from a graveyard. If it was a land card, add |R or |G. Otherwise, you gain 2 life and ~ deals 2 damage to each opponent.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( beginning_of_phase(player, card, event, player, card, PHASE_MAIN1) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");
		if( select_target_from_either_grave(player, card, 0, AI_MIN_VALUE, AI_MAX_VALUE, &test, 0, 1) != -1){
			card_instance_t* instance = get_card_instance(player, card);
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				int land = cards_data[get_grave(instance->targets[0].player)[selected]].type & TYPE_LAND;
				rfg_card_from_grave(instance->targets[0].player, selected);
				if( land ){
					produce_mana_all_one_color(player, COLOR_TEST_GREEN | COLOR_TEST_RED, 1);
				}
				else{
					gain_life(player, 2);
					damage_player(1-player, 2, player, card);
				}
			}
		}
	}

	return thb_god(player, card, event, COLOR_RED, COLOR_GREEN, 7);
}

int card_kroxa_titan_of_deaths_hunger(int player, int card, event_t event){
	/*
	CARD_ID_KROXA_TITAN_OF_DEATHS_HUNGER	20910
	Kroxa, Titan of Death's Hunger	|B|R
	Legendary Creature - Elder Giant 6/6
	When ~ enters the battlefield, sacrifice it unless it escaped.
	Whenever ~ enters the battlefield or attacks, each opponent discards a card, then each opponent who didn't discard a nonland card this way loses 3 life.
	Escape-|B|B|R|R, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	test_definition_t test_land;
	new_default_test_definition(&test_land, TYPE_LAND, "Select a land card.");
	test_land.zone = TARGET_ZONE_HAND;

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
		int selected = new_select_a_card(1-player, 1-player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
		if( selected != -1 )
			new_discard_card(1-player, selected, player, DISC_CAUSED);
		if( selected == -1 || is_what(1-player, selected, TYPE_LAND) )
			lose_life(1-player, 3);
		if ( ! check_special_flags3(player, card, SF3_ESCAPE) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
		int selected = new_select_a_card(1-player, 1-player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
		if( selected != -1 )
			new_discard_card(1-player, selected, player, DISC_CAUSED);
		if( selected == -1 || is_what(1-player, selected, TYPE_LAND) )
			lose_life(1-player, 3);
	}

	return escape(player, card, event, MANACOST_BR(2, 2), 5);
}

int card_kunoros_hound_of_athreos(int player, int card, event_t event){
	/*
	CARD_ID_KUNOROS_HOUND_OF_ATHREOS	20911
	Kunoros, Hound of Athreos	|1|W|B
	Legendary Creature - Hound 3/3
	Vigilance, menace, lifelink
	Creature cards in graveyards can't enter the battlefield.
	Players can't cast spells from graveyards.
	*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	menace(player, card, event);
	lifelink(player, card, event);

	return 0;
}

	/*
	CARD_ID_LABYRINTH_OF_SKOPHOS	20912
	Labyrinth of Skophos	""
	Land
	|T: Add |C.
	|4, |T: Remove target attacking or blocking creature from combat.
	*/

	/*
	CARD_ID_LAGONNA_BAND_STORYTELLER	20913
	Lagonna-Band Storyteller	|3|W
	Creature - Centaur Advisor 3/4
	When ~ enters the battlefield, you may put target enchantment card from your graveyard on top of your library. If you do, you gain life equal to its converted mana cost.
	*/

	/*
	CARD_ID_LAMPAD_OF_DEATHS_VIGIL	20914
	Lampad of Death's Vigil	|1|B
	Enchantment Creature - Nymph 1/3
	|1, Sacrifice a creature: Each opponent loses 1 life and you gain 1 life.
	*/

	/*
	CARD_ID_LEONIN_OF_THE_LOST_PRIDE	20915
	Leonin of the Lost Pride	|1|W
	Creature - Cat Warrior 3/1
	When ~ dies, exile target card from an opponent's graveyard.
	*/

int card_loathsome_chimera(int player, int card, event_t event){
	/*
	CARD_ID_LOATHSOME_CHIMERA	20916
	Loathsome Chimera	|2|G
	Creature - Chimera 4/1
	Escape-|4|G, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with a +1/+1 counter on it.
	*/
	return escape_with_counters(player, card, event, MANACOST_XG(4, 1), 3, 1);
}

	/*
	CARD_ID_MANTLE_OF_THE_WOLF	20917
	Mantle of the Wolf	|3|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +4/+4.
	When ~ is put into a graveyard from the battlefield, create two 2/2 |Sgreen Wolf creature tokens.
	*/

static int medomais_prophecy_legacy(int player, int card, event_t event){

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.id = get_card_instance(player, card)->targets[0].card;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		draw_cards(player, 2);
		kill_card(player, card, KILL_EXILE);
	}

	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_medomais_prophecy(int player, int card, event_t event){
	/*
	CARD_ID_MEDOMAIS_PROPHECY	20918
	Medomai's Prophecy	|1|U
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after IV.)
	I - Scry 2.
	II - Choose a card name.
	III - When you cast a spell with the chosen name for the first time this turn, draw two cards.
	IV - Look at the top card of each player's library.
	*/
	if( event == EVENT_CHAPTER1 )
		scry(player, 2);

	if( event == EVENT_CHAPTER2 ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		get_card_instance(player, card)->targets[0].card = new_card_from_list(player, 3, &test);
	}

	if( event == EVENT_CHAPTER3 ){
		int legacy = create_legacy_effect(player, card, &medomais_prophecy_legacy);
		get_card_instance(player, legacy)->targets[0].card = get_card_instance(player, card)->targets[0].card;
		get_card_instance(player, card)->targets[0].card = -1;
	}

	if( event == EVENT_CHAPTER4 ){
		show_deck( player, deck_ptr[player], 1, "Here's the top card of your library.", 0, str_Done );
		show_deck( player, deck_ptr[1-player], 1, "Here's the top card of your opponent's library.", 0, str_Done );
	}

	return saga(player, card, event, 4);
}

	/*
	CARD_ID_MEMORY_DRAIN	20919
	Memory Drain	|2|U|U
	Instant
	Counter target spell. Scry 2.
	*/

	/*
	CARD_ID_MINDWRACK_HARPY	20920
	Mindwrack Harpy	|3|B
	Enchantment Creature - Harpy 3/2
	Flying
	At the beginning of combat on your turn, each player puts the top three cards of their library into their graveyard.
	*/

	/*
	CARD_ID_MINIONS_RETURN	20921 => 0x2005dcc card_unhallowed_pact
	Minion's Return	|2|B
	Enchantment - Aura
	Flash
	Enchant creature
	When enchanted creature dies, return that card to the battlefield under your control.
	*/

int card_mire_triton(int player, int card, event_t event){
	/*
	CARD_ID_MIRE_TRITON	21064
	Mire Triton	|1|B
	Creature - Zombie Merfolk 2/1
	Deathtouch
	When ~ enters the battlefield, mill two cards and you gain 2 life.
	*/
	deathtouch(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		mill(player, 2);
		gain_life(player, 2);
	}
	return 0;
}

	/*
	CARD_ID_MIRES_GRASP	20923
	Mire's Grasp	|1|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets -3/-3.
	*/

	/*
	CARD_ID_MIRROR_SHIELD	20924
	Mirror Shield	|2
	Artifact - Equipment
	Equipped creature gets +0/+2 and has hexproof and "Whenever a creature with deathtouch blocks or becomes blocked by this creature, destroy that creature."
	Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_MISCHIEVOUS_CHIMERA	20925
	Mischievous Chimera	|U|R
	Enchantment Creature - Chimera 2/2
	Flying
	Whenever you cast your first spell during each opponent's turn, ~ deals 1 damage to each opponent. Scry 1.
	*/

	/*
	CARD_ID_MOGISS_FAVOR	20926
	Mogis's Favor	|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/-1.
	Escape-|2|B, Exile two other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_MOSS_VIPER	20927 => 0x2005bdd card_deadly_recluse
	Moss Viper	|G
	Creature - Snake 1/1
	Deathtouch
	*/

	/*
	CARD_ID_MYSTIC_REPEAL	20928
	Mystic Repeal	|G
	Instant
	Put target enchantment on the bottom of its owner's library.
	*/

	/*
	CARD_ID_NADIR_KRAKEN	20929
	Nadir Kraken	|1|U|U
	Creature - Kraken 2/3
	Whenever you draw a card, you may pay |1. If you do, put a +1/+1 counter on ~ and create a 1/1 |Sblue Tentacle creature token.
	*/

	/*
	CARD_ID_NAIAD_OF_HIDDEN_COVES	20930
	Naiad of Hidden Coves	|2|U
	Enchantment Creature - Nymph 2/3
	As long as it's not your turn, spells you cast cost |1 less to cast.
	*/

	/*
	CARD_ID_NESSIAN_BOAR	20931
	Nessian Boar	|3|G|G
	Creature - Boar 10/6
	All creatures able to block ~ do so.
	Whenever ~ becomes blocked by a creature, that creature's controller draws a card.
	*/

	/*
	CARD_ID_NESSIAN_HORNBEETLE	20932
	Nessian Hornbeetle	|1|G
	Creature - Insect 2/2
	At the beginning of combat on your turn, if you control another creature with power 4 or greater, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_NESSIAN_WANDERER	20933
	Nessian Wanderer	|1|G
	Creature - Satyr Scout 1/3
	Constellation - Whenever an enchantment enters the battlefield under your control, look at the top three cards of your library. You may reveal a land card from among them and put that card into your hand. Put the rest on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_NEXUS_WARDENS	20934
	Nexus Wardens	|2|G
	Creature - Satyr Archer 1/4
	Reach
	Constellation - Whenever an enchantment enters the battlefield under your control, you gain 2 life.
	*/

	/*
	CARD_ID_NIGHTMARE_SHEPHERD	20935
	Nightmare Shepherd	|2|B|B
	Enchantment Creature - Demon 4/4
	Flying
	Whenever another nontoken creature you control dies, you may exile it. If you do, create a token that's a copy of that creature, except it's 1/1 and it's a Nightmare in addition to its other types.
	*/

	/*
	CARD_ID_NYLEAS_FORERUNNER	20936 => 0x2010042 card_khenra_charioteer
	Nylea's Forerunner	|4|G
	Enchantment Creature - Beast 5/3
	Trample
	Other creatures you control have trample.
	*/

	/*
	CARD_ID_NYLEAS_HUNTMASTER	20937
	Nylea's Huntmaster	|3|G
	Creature - Centaur Shaman 4/3
	When ~ enters the battlefield, target creature you control gets +X/+0 until end of turn, where X is your devotion to |Sgreen. (Each |G in the mana costs of permanents you control counts toward your devotion to |Sgreen.)
	*/

int card_nyleas_intervention(int player, int card, event_t event){
	/*
	CARD_ID_NYLEAS_INTERVENTION	20938
	Nylea's Intervention	|X|G|G
	Sorcery
	Choose one -
	* Search your library for up to X land cards, reveal them, put them into your hand, then shuffle your library.
	* ~ deals twice X damage to each creature with flying.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)){

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Search for lands", 1, 5,
							"Damage flyers", 1, 5);
		if(!choice){
			spell_fizzled = 1;
			return 0;
		}
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		inst->eot_toughness = choice;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = inst->eot_toughness, x = inst->info_slot;
		if( choice == 1 && x>0 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a land card");
			test.qty = x;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, 1, &test);
		}
		if( choice == 2 && x>0){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.keyword = KEYWORD_FLYING;
			new_damage_all(player, card, ANYBODY, 2*x, 0, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_nylea_keen_eyed(int player, int card, event_t event){
	/*
	CARD_ID_NYLEA_KEEN_EYED	20939
	Nylea, Keen-Eyed	|3|G
	Legendary Enchantment Creature - God 5/6
	Indestructible
	As long as your devotion to |Sgreen is less than five, ~ isn't a creature.
	Creature spells you cast cost |1 less to cast.
	|2|G: Reveal the top card of your library. If it's a creature card, put it into your hand. Otherwise, you may put it into your graveyard.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL )
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
			COST_COLORLESS--;

	if(!IS_GAA_EVENT(event))
		return thb_god(player, card, event, COLOR_GREEN, 0, 5);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int *deck = deck_ptr[player];
		if( deck[0] != -1 ){
			APNAP(p, {show_deck(p, deck, 1, "Here's the first card of deck.", 0, str_Done);};);
			if( is_what(-1, deck[0], TYPE_CREATURE) ){
				add_card_to_hand(player, deck[0] );
				remove_card_from_deck( player, 0 );
			}
			else{
				if( DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_SMALLCARD_ID(deck[0]),
										"Put the card in your graveyard,", 1, 5,
										"Pass", 1, 5) == 1){
					mill(player, 1);
				}
			}
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XG(2,1), 0, NULL, NULL);
}

	/*
	CARD_ID_NYX_HERALD	20940
	Nyx Herald	|2|G
	Enchantment Creature - Centaur Shaman 2/3
	At the beginning of combat on your turn, target enchanted creature or enchantment creature you control gets +1/+1 and gains trample until end of turn.
	*/

int card_nyx_lotus(int player, int card, event_t event){
	/*
	CARD_ID_NYX_LOTUS	20941
	Nyx Lotus	|4
	Legendary Artifact
	~ enters the battlefield tapped.
	|T: Choose a color. Add an amount of mana of that color equal to your devotion to that color. (Your devotion to a color is the number of mana symbols of that color in the mana costs of permanents you control.)
	*/
	comes_into_play_tapped(player, card, event);
	if( event == EVENT_COUNT_MANA ){
		int amt = 0, c, d;
		for(c=COLOR_BLACK;c<=COLOR_WHITE;c++){
			if((d = devotion(player, -1, c, 0)) > amt)
				amt = d;
		}
		get_card_instance(player, card)->info_slot = amt;
	}

	return artifact_mana_all_one_color(player, card, event, get_card_instance(player, card)->info_slot, 0);	// special-cased int generate_mana.c
}

int card_nyxbloom_ancient(int player, int card, event_t event){
	/*
	CARD_ID_NYXBLOOM_ANCIENT	20942
	Nyxbloom Ancient	|4|G|G|G
	Enchantment Creature - Elemental 5/5
	Trample
	If you tap a permanent for mana, it produces three times as much of that mana instead.
	*/
	if( in_play(player, card) && is_humiliated(player, card, AL_STATIC) ){
		return 0;
	}

	if (event == EVENT_TAP_CARD && affected_card_controller == player){
		if( is_what(affected_card_controller, affected_card, TYPE_LAND) && multi_mana_transmutation[player][0] )
			return 0;
		color_t c;
		switch (tapped_for_mana_color){
			case 0x100:
				for (c = COLOR_COLORLESS; c <= COLOR_ARTIFACT; ++c){
					if (tapped_for_mana[c] > 0){
						produce_mana(affected_card_controller, c, 2*tapped_for_mana[c]);
						tapped_for_mana[c] *= 3;
					}
				}
				break;

			case COLOR_COLORLESS ... COLOR_ARTIFACT:
				produce_mana(affected_card_controller, tapped_for_mana_color, 2);
				for (c = COLOR_COLORLESS; c <= COLOR_ARTIFACT; ++c){
					tapped_for_mana[c] = 0;
				}
				tapped_for_mana[tapped_for_mana_color] = 3;
				tapped_for_mana_color = 0x100;
				break;
		}
		return 0;
	}

	if (event == EVENT_COUNT_MANA && affected_card_controller == player && !is_tapped(affected_card_controller, affected_card)
		&& !is_animated_and_sick(affected_card_controller, affected_card) && can_produce_mana(affected_card_controller, affected_card)){

		if( is_what(affected_card_controller, affected_card, TYPE_LAND) && multi_mana_transmutation[player][0] )
			return 0;

		/* Count an extra two times.  This is an approximation; it'll give somewhat incorrect results for sources that can produce different colors (e.g. Badlands -
		 * it'll say BR is produceable, when only BB or RR is), and very incorrect results for multiple Nyxbloom Ancients (two copies should nonuple mana; this
		 * will say it's quadrupled).  This will also claim to increase mana from permanents flagged as mana sources that produce mana without tapping, like
		 * Cadaverous Bloom, and that don't trigger tapped-for-mana effects despite tapping and producing mana, like Heritage Druid and Seton, Krosan Protector.
		 * The actual mana produced is correct in all cases.
		 *
		 * Tappedness, summoning sickness, and can_produce_mana() will all be checked by the called card's function, too, for cases where Mana Reflection
		 * eventually will produce mana; the extra checks above help weed out a couple of the cases where it won't. */
		card_instance_t* instance = get_card_instance(affected_card_controller, affected_card);
		card_data_t* cd = cards_at_7c7000[instance->internal_card_id];
		if (cd->extra_ability & EA_MANA_SOURCE){
			call_card_function(affected_card_controller, affected_card, EVENT_COUNT_MANA);
			call_card_function(affected_card_controller, affected_card, EVENT_COUNT_MANA);
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_NYXBORN_BRUTE	20943
	Nyxborn Brute	|3|R|R
	Enchantment Creature - Cyclops 7/3
	*/

	/*
	CARD_ID_NYXBORN_COLOSSUS	20944
	Nyxborn Colossus	|3|G|G|G
	Enchantment Creature - Giant 6/7
	*/

	/*
	CARD_ID_NYXBORN_COURSER	20945
	Nyxborn Courser	|1|W|W
	Enchantment Creature - Centaur Scout 2/4
	*/

	/*
	CARD_ID_NYXBORN_MARAUDER	20946
	Nyxborn Marauder	|2|B|B
	Enchantment Creature - Minotaur 4/3
	*/

	/*
	CARD_ID_NYXBORN_SEAGUARD	20947
	Nyxborn Seaguard	|2|U|U
	Enchantment Creature - Merfolk Soldier 2/5
	*/

	/*
	CARD_ID_OMEN_OF_THE_DEAD	20948
	Omen of the Dead	|B
	Enchantment
	Flash
	When ~ enters the battlefield, return target creature card from your graveyard to your hand.
	|2|B, Sacrifice ~: Scry 2.
	*/

	/*
	CARD_ID_OMEN_OF_THE_FORGE	20949
	Omen of the Forge	|1|R
	Enchantment
	Flash
	When ~ enters the battlefield, it deals 2 damage to any target.
	|2|R, Sacrifice ~: Scry 2.
	*/

	/*
	CARD_ID_OMEN_OF_THE_HUNT	20950
	Omen of the Hunt	|2|G
	Enchantment
	Flash
	When ~ enters the battlefield, you may search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library.
	|2|G, Sacrifice ~: Scry 2.
	*/

	/*
	CARD_ID_OMEN_OF_THE_SEA	20951
	Omen of the Sea	|1|U
	Enchantment
	Flash
	When ~ enters the battlefield, scry 2, then draw a card.
	|2|U, Sacrifice ~: Scry 2.
	*/

	/*
	CARD_ID_OMEN_OF_THE_SUN	20952
	Omen of the Sun	|2|W
	Enchantment
	Flash
	When ~ enters the battlefield, create two 1/1 |Swhite Human Soldier creature tokens and you gain 2 life.
	|2|W, Sacrifice ~: Scry 2.
	*/

int card_one_with_the_stars(int player, int card, event_t event){
	/*
	CARD_ID_ONE_WITH_THE_STARS	20953
	One with the Stars	|3|U
	Enchantment - Aura
	Enchant creature or enchantment
	Enchanted permanent is an enchantment and loses all other card types. (It still has its abilities, but it's no longer a creature.)
	*/
	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && !is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		card_instance_t *inst = get_card_instance(p, c);

		if( event == EVENT_CHANGE_TYPE && in_play(player, card) && affect_me(p, c) && !(land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS) ){
			int change_to, pw_flag = 0, iid = inst->internal_card_id;

			type_t cur_typ = cards_data[iid].type;
			type_t new_typ = cur_typ;
			new_typ &= ~TYPE_PERMANENT;
			new_typ |= TYPE_ENCHANTMENT;
			if(is_planeswalker(p, c))
				pw_flag = 1;

			if (cur_typ == new_typ && !pw_flag)
				return 0;

			if (iid == inst->targets[7].player && cards_data[inst->dummy3].type == new_typ)
				change_to = inst->dummy3;
			else{
				change_to = create_a_card_type(iid);
				if (change_to == -1)
					return 0;

				cards_at_7c7000[change_to]->type = new_typ;
				if(pw_flag)
					cards_at_7c7000[change_to]->cc[2] = 0;

				inst->targets[7].player = iid;
				inst->dummy3 = change_to;
				inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
			}

			event_result = change_to;
		}
		if( event == EVENT_RESOLVE_SPELL )
			inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE;
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);

	return disabling_targeted_aura(player, card, event, &td, "Select target creature or enchantment.", 0);
}

	/*
	CARD_ID_OREAD_OF_MOUNTAINS_BLAZE	20954
	Oread of Mountain's Blaze	|1|R
	Enchantment Creature - Nymph 1/3
	|2|R, Discard a card: Draw a card.
	*/

int card_ox_of_agonas(int player, int card, event_t event){
	/*
	CARD_ID_OX_OF_AGONAS	20955
	Ox of Agonas	|3|R|R
	Creature - Ox 4/2
	When ~ enters the battlefield, discard your hand, then draw three cards.
	Escape-|R|R, Exile eight other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with a +1/+1 counter on it.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		discard_all(player);
		draw_cards(player, 3);
	}

	return escape_with_counters(player, card, event, MANACOST_R(2), 8, 1);
}

	/*
	CARD_ID_PHALANX_TACTICS	20956
	Phalanx Tactics	|1|W
	Instant
	Target creature you control gets +2/+1 until end of turn. Each other creature you control gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_PHARIKAS_LIBATION	20957
	Pharika's Libation	|2|B
	Instant
	Choose one -
	* Target opponent sacrifices a creature.
	* Target opponent sacrifices an enchantment.
	*/

	/*
	CARD_ID_PHARIKAS_SPAWN	20958
	Pharika's Spawn	|3|B
	Creature - Gorgon 3/4
	Escape-|5|B, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with two +1/+1 counters on it. When it enters the battlefield this way, each opponent sacrifices a non-Gorgon creature.
	*/

	/*
	CARD_ID_PHERES_BAND_BRAWLER	20959
	Pheres-Band Brawler	|4|G|G
	Creature - Centaur Warrior 4/4
	When ~ enters the battlefield, it fights up to one target creature you don't control. (Each deals damage equal to its power to the other.)
	*/

	/*
	CARD_ID_PHOENIX_OF_ASH	20960
	Phoenix of Ash	|1|R|R
	Creature - Phoenix 2/2
	Flying, haste
	|2|R: ~ gets +2/+0 until end of turn.
	Escape-|2|R|R, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_PIOUS_WAYFARER	20961
	Pious Wayfarer	|W
	Creature - Human Scout 1/2
	Constellation - Whenever an enchantment enters the battlefield under your control, target creature gets +1/+1 until end of turn.
	*/

int card_polukranos_unchained(int player, int card, event_t event){
	/*
	CARD_ID_POLUKRANOS_UNCHAINED	20962
	Polukranos, Unchained	|2|B|G
	Legendary Creature - Zombie Hydra 0/0
	~ enters the battlefield with six +1/+1 counters on it. It escapes with twelve +1/+1 counters on it instead.
	If damage would be dealt to ~ while it has a +1/+1 counter on it, prevent that damage and remove that many +1/+1 counters from it.
	|1|B|G: ~ fights another target creature.
	Escape-|4|B|G, Exile six other cards from your graveyard.
	*/
	check_legend_rule(player, card, event);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, check_special_flags3(player, card, SF3_ESCAPE) ? 12 : 6);

	if( event == EVENT_DEAL_DAMAGE && ! is_humiliated(player, card, AL_STATIC) && count_counters(player, card, COUNTER_P1_P1)){
		card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_card == card && damage->damage_target_player == player && damage->info_slot > 0 ){
				int counters = count_counters(player, card, COUNTER_P1_P1);
				int prevented = prevent_damage(affected_card_controller, affected_card, counters);
				remove_1_1_counters(player, card, player, card, prevented);
			}
		}
	}

	if(IS_CASTING_FROM_GRAVE(event))
		return escape(player, card, event, MANACOST_XBG(4, 1, 1), 6);

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_NOT_ME;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		fight(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XBG(1, 1, 1), 0, &td, "SELECT_ANOTHER_CREATURE");
}

	/*
	CARD_ID_PROTEAN_THAUMATURGE	20963
	Protean Thaumaturge	|1|U
	Creature - Human Wizard 1/1
	Constellation - Whenever an enchantment enters the battlefield under your control, you may have ~ become a copy of another target creature, except it has this ability.
	*/

int card_purphoross_intervention(int player, int card, event_t event){
	/*
	CARD_ID_PURPHOROSS_INTERVENTION	20964
	Purphoros's Intervention	|X|R
	Sorcery
	Choose one -
	* Create an X/1 |Sred Elemental creature token with trample and haste. Sacrifice it at the beginning of the next end step.
	* ~ deals twice X damage to target creature or planeswalker.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)){

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE,
							"Create a token", 1, 5,
							"Damage target", can_target(&td), 5);
		if(!choice){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1)
			generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		if( choice == 2)
			generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);

		inst->eot_toughness = choice;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = inst->eot_toughness, x = inst->info_slot;
		if( choice == 1 && x>0 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
			token.pow = x;
			token.tou = 1;
			token.key_plus = KEYWORD_TRAMPLE;
			token.special_code_on_generation = &haste_and_sacrifice_token_at_end_of_next_turn;
			generate_token(&token);
		}
		if( choice == 2 && x>0){
			if(valid_target(&td))
				damage_target0(player, card, 2*x);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

static int sacrifice_eot(int player, int card, event_t event){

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
							if( p == instance->targets[0].player ){
								kill_card(p, c, KILL_SACRIFICE);
							}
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
static int sac_at_beginning_of_next_end_step(int player, int card, int t_player, int t_card){
	int legacy = create_targetted_legacy_effect(player, card, &sacrifice_eot, t_player, t_card);
	/* Only the controller at the time that the legacy is created could sacrifice this permanent, except for an handful of
	 * cases. Disabling the automatic re-alignment of "targets[0]" done by "gain_control" effects, we could used it to
	 * check if the permanent changed control
	 */
	get_card_instance(player, legacy)->number_of_targets = 0;
	if( current_phase == PHASE_DISCARD && legacy > -1 ){
		get_card_instance(player, legacy)->targets[1].player = 1;
	}
	return legacy;
}
static int purphoros_test(int iid, intptr_t color, int player, int card){
	if( get_color_by_internal_id(player, iid) & color || is_artifact_creature_by_internal_id(iid, 0,0,0)
	){
		return 1;
	}

	return 0;
}
int card_purphoros_bronze_blooded(int player, int card, event_t event){
	/*
	CARD_ID_PURPHOROS_BRONZE_BLOODED	20965
	Purphoros, Bronze-Blooded	|4|R
	Legendary Enchantment Creature - God 7/6
	Indestructible
	As long as your devotion to |Sred is less than five, ~ isn't a creature.
	Other creatures you control have haste.
	|2|R: You may put a |Sred creature card or an artifact creature card from your hand onto the battlefield. Sacrifice it at the beginning of the next end step.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);

	boost_subtype(player, card, event, -1, 0,0, 0, SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY);

	if(!IS_GAA_EVENT(event))
		return thb_god(player, card, event, COLOR_RED, 0, 5);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, get_sleighted_color_text(player, card, "Select a %s creature card or artifact creature card", COLOR_RED));
		test.special_selection_function = &purphoros_test;
		test.value_for_special_selection_function = get_sleighted_color_test(player, card, COLOR_TEST_RED);
		int result = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		if( result > -1 ){
			card_instance_t* instance = get_card_instance(player, card);
			sac_at_beginning_of_next_end_step(instance->parent_controller, instance->parent_card,
												instance->parent_controller, result);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XR(2, 1), 0, NULL, NULL);
}

	/*
	CARD_ID_RAGE_SCARRED_BERSERKER	20966
	Rage-Scarred Berserker	|4|B
	Creature - Minotaur Berserker 5/4
	When ~ enters the battlefield, target creature you control gets +1/+0 and gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.)
	*/

	/*
	CARD_ID_RELENTLESS_PURSUIT	20967
	Relentless Pursuit	|2|G
	Sorcery
	Reveal the top four cards of your library. You may put a creature card and/or a land card from among them into your hand. Put the rest into your graveyard.
	*/

void test_enters_the_battlefield_with_counters(int player, int card, event_t event, int t_player, test_definition_t *test, counter_t type, int number);	// in morningtide.c
int card_renata_called_to_the_hunt(int player, int card, event_t event){
	/*
	CARD_ID_RENATA_CALLED_TO_THE_HUNT	20968
	Renata, Called to the Hunt	|2|G|G
	Legendary Enchantment Creature - Demigod 100/3
	~'s power is equal to your devotion to |Sgreen. (Each |G in the mana costs of permanents you control counts toward your devotion to |Sgreen.)
	Each other creature you control enters the battlefield with an additional +1/+1 counter on it.
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_POWER && affect_me(player, card) )
		set_characteristic_pt(devotion(player, card, COLOR_GREEN, 0));
	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && in_play(player, card) &&
		! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		test_enters_the_battlefield_with_counters(player, card, event, player, &test, COUNTER_P1_P1, 1);
	}
	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_REVERENT_HOPLITE	20969
	Reverent Hoplite	|4|W
	Creature - Human Soldier 1/2
	When ~ enters the battlefield, create a number of 1/1 |Swhite Human Soldier creature tokens equal to your devotion to |Swhite. (Each |W in the mana costs of permanents you control counts toward your devotion to |Swhite.)
	*/

	/*
	CARD_ID_RIPTIDE_TURTLE	20970 => 0x200cb63 card_ashcoat_bear
	Riptide Turtle	|1|U
	Creature - Turtle 0/5
	Flash
	Defender
	*/

	/*
	CARD_ID_RISE_TO_GLORY	20971
	Rise to Glory	|3|W|B
	Sorcery
	Choose one or both -
	* Return target creature card from your graveyard to the battlefield.
	* Return target Aura card from your graveyard to the battlefield.
	*/

	/*
	CARD_ID_RUMBLING_SENTRY	20972 => 0x2002703 card_wall_of_runes
	Rumbling Sentry	|3|W|W
	Creature - Giant 3/6
	When ~ enters the battlefield, scry 1.
	*/

	/*
	CARD_ID_SAGE_OF_MYSTERIES	20973
	Sage of Mysteries	|U
	Creature - Human Wizard 0/2
	Constellation - Whenever an enchantment enters the battlefield under your control, target player puts the top two cards of their library into their graveyard.
	*/

	/*
	CARD_ID_SATYRS_CUNNING	20974
	Satyr's Cunning	|R
	Sorcery
	Create a 1/1 |Sred Satyr creature token with "This creature can't block."
	Escape-|2|R, Exile two other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_SCAVENGING_HARPY	20975
	Scavenging Harpy	|2|B
	Creature - Harpy 2/1
	Flying
	When ~ enters the battlefield, exile target card from an opponent's graveyard.
	*/

	/*
	CARD_ID_SEA_GODS_SCORN	20976
	Sea God's Scorn	|4|U|U
	Sorcery
	Return up to three target creatures and/or enchantments to their owners' hands.
	*/

	/*
	CARD_ID_SENTINELS_EYES	20977
	Sentinel's Eyes	|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and has vigilance.
	Escape-|W, Exile two other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_SERPENT_OF_YAWNING_DEPTHS	20978
	Serpent of Yawning Depths	|4|U|U
	Enchantment Creature - Serpent 6/6
	Krakens, Leviathans, Octopuses, and Serpents you control can't be blocked except by Krakens, Leviathans, Octopuses, and Serpents.
	*/

	/*
	CARD_ID_SETESSAN_CHAMPION	20979
	Setessan Champion	|2|G
	Creature - Human Warrior 1/3
	Constellation - Whenever an enchantment enters the battlefield under your control, put a +1/+1 counter on ~ and draw a card.
	*/

	/*
	CARD_ID_SETESSAN_PETITIONER	20980 => 0x200b033 card_nyleas_disciple
	Setessan Petitioner	|1|G|G
	Creature - Human Druid 2/2
	When ~ enters the battlefield, you gain life equal to your devotion to |Sgreen. (Each |G in the mana costs of permanents you control counts toward your devotion to |Sgreen.)
	*/

	/*
	CARD_ID_SETESSAN_SKIRMISHER	20981
	Setessan Skirmisher	|1|G
	Creature - Human Warrior 2/1
	Constellation - Whenever an enchantment enters the battlefield under your control, ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_SETESSAN_TRAINING	20982
	Setessan Training	|1|G
	Enchantment - Aura
	Enchant creature you control
	When ~ enters the battlefield, draw a card.
	Enchanted creature gets +1/+0 and has trample.
	*/

int card_shadowspear(int player, int card, event_t event){
	/*
	CARD_ID_SHADOWSPEAR	20983
	Shadowspear	|1
	Legendary Artifact - Equipment
	Equipped creature gets +1/+1 and has trample and lifelink.
	|1: Permanents your opponents control lose hexproof and indestructible until end of turn.
	Equip |2
	*/
	check_legend_rule(player, card, event);
	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && is_equipping(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( (event == EVENT_ABILITIES || event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(p, c) ){
			return vanilla_equipment(player, card, event, 2, 1, 1, KEYWORD_TRAMPLE, SP_KEYWORD_LIFELINK);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_EQUIP = 1,
		CHOICE_CRIPPLE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL) ){
			return 1;
		}
		return basic_equipment(player, card, event, 2);
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						can_activate_basic_equipment(player, card, event, 2),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(1), 0, NULL, NULL)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Equip", abils[1], 5,
							"Cripple opponent's creatures", abils[2], 8);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 2);
		}
		if( choice == CHOICE_CRIPPLE ){
			ai_modifier += (current_turn == 1-player ? 48 : 24);
			return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 2);
		}
		if( instance->info_slot == CHOICE_CRIPPLE ){
			negate_ability_and_special_ability_until_eot(instance->parent_controller, instance->parent_card, 1-instance->parent_controller, -1,
													0, SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HEXPROOF);
		}
	}

	return 0;
}

	/*
	CARD_ID_SHATTER_THE_SKY	20984
	Shatter the Sky	|2|W|W
	Sorcery
	Each player who controls a creature with power 4 or greater draws a card. Then destroy all creatures.
	*/

	/*
	CARD_ID_SHIMMERWING_CHIMERA	20985
	Shimmerwing Chimera	|3|U
	Enchantment Creature - Chimera 3/2
	Flying
	At the beginning of your upkeep, return up to one other target enchantment you control to its owner's hand.
	*/

	/*
	CARD_ID_SHOAL_KRAKEN	20986
	Shoal Kraken	|4|U
	Creature - Kraken 3/5
	Constellation - Whenever an enchantment enters the battlefield under your control, you may draw a card. If you do, discard a card.
	*/

	/*
	CARD_ID_SIONA_CAPTAIN_OF_THE_PYLEAS	20987
	Siona, Captain of the Pyleas	|1|G|W
	Legendary Creature - Human Soldier 2/2
	When ~ enters the battlefield, look at the top seven cards of your library. You may reveal an Aura card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	Whenever an Aura you control becomes attached to a creature you control, create a 1/1 |Swhite Human Soldier creature token.
	*/

	/*
	CARD_ID_SKOLA_GROVEDANCER	20988
	Skola Grovedancer	|1|G
	Enchantment Creature - Satyr Druid 2/2
	Whenever a land card is put into your graveyard from anywhere, you gain 1 life.
	|2|G: Put the top card of your library into your graveyard.
	*/

	/*
	CARD_ID_SKOPHOS_MAZE_WARDEN	20989
	Skophos Maze-Warden	|3|R
	Creature - Minotaur Warrior 3/4
	|1: ~ gets +1/-1 until end of turn.
	Whenever another creature becomes the target of an ability of a land you control named Labyrinth of Skophos, you may have ~ fight that creature. (Each deals damage equal to its power to the other.)
	*/

	/*
	CARD_ID_SKOPHOS_WARLEADER	20990
	Skophos Warleader	|4|R
	Creature - Minotaur Warrior 4/5
	|R, Sacrifice another creature or an enchantment: ~ gets +1/+0 and gains menace until end of turn. (It can't be blocked except by two or more creatures.)
	*/

	/*
	CARD_ID_SLAUGHTER_PRIEST_OF_MOGIS	20991
	Slaughter-Priest of Mogis	|B|R
	Creature - Minotaur Shaman 2/2
	Whenever you sacrifice a permanent, ~ gets +2/+0 until end of turn.
	|2, Sacrifice another creature or an enchantment: ~ gains first strike until end of turn.
	*/

	/*
	CARD_ID_SLEEP_OF_THE_DEAD	20992
	Sleep of the Dead	|U
	Sorcery
	Tap target creature. It doesn't untap during its controller's next untap step.
	Escape-|2|U, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

int card_soul_guide_lantern(int player, int card, event_t event){
	/*
	CARD_ID_SOUL_GUIDE_LANTERN	20993
	Soul-Guide Lantern	|1
	Artifact
	When ~ enters the battlefield, exile target card from a graveyard.
	|T, Sacrifice ~: Exile each opponent's graveyard.
	|1, |T, Sacrifice ~: Draw a card.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( (get_grave(player)[0] != -1 && ! graveyard_has_shroud(player)) ||
			(count_graveyard_by_type(1-player, TYPE_CREATURE) && ! graveyard_has_shroud(1-player)) )
		{
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select target card.");
			if( select_target_from_either_grave(player, card, SFG_CANNOT_CANCEL, AI_MIN_VALUE, AI_MAX_VALUE, &test, 0, 1) != -1){
				card_instance_t *instance = get_card_instance( player, card );
				int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
				if( selected != -1 ){
					rfg_card_from_grave(instance->targets[0].player, selected);
				}
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_EXILE = 1,
		CHOICE_DRAW
	};

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL) || generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);

	int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
	int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);

	if( event == EVENT_ACTIVATE ){
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Exile opponent's grave", 	ab1, 	5,
							"Draw a card", 				ab2, 	5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EXILE ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
		}
		if( choice == CHOICE_DRAW ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_EXILE ){
			rfg_whole_graveyard(1-player);
		}
		if( instance->info_slot == CHOICE_DRAW ){
			draw_a_card(player);
		}
	}

	return 0;
}

	/*
	CARD_ID_SOULREAPER_OF_MOGIS	20994
	Soulreaper of Mogis	|2|B
	Enchantment Creature - Minotaur Shaman 2/3
	|2|B, Sacrifice a creature: Draw a card.
	*/

	/*
	CARD_ID_SPHINX_MINDBREAKER	20995
	Sphinx Mindbreaker	|5|U|U
	Creature - Sphinx 6/6
	Flying
	When ~ enters the battlefield, each opponent puts the top ten cards of their library into their graveyard.
	*/

	/*
	CARD_ID_STAGGERING_INSIGHT	20996
	Staggering Insight	|W|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and has lifelink and "Whenever this creature deals combat damage to a player, draw a card."
	*/

	/*
	CARD_ID_STAMPEDE_RIDER	20997
	Stampede Rider	|2|R
	Creature - Satyr 2/3
	Trample
	At the beginning of each combat, if you control a creature with power 4 or greater, ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_STARLIT_MANTLE	20998 (== Cradle of Safety from Crimson Vow, but that's not in)
	Starlit Mantle	|1|U
	Enchantment - Aura
	Flash
	Enchant creature you control
	When ~ enters the battlefield, enchanted creature gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.)
	Enchanted creature gets +1/+1.
	*/

	/*
	CARD_ID_STERN_DISMISSAL	20999
	Stern Dismissal	|U
	Instant
	Return target creature or enchantment an opponent controls to its owner's hand.
	*/

	/*
	CARD_ID_STINGING_LIONFISH	21000
	Stinging Lionfish	|1|U
	Enchantment Creature - Fish 2/1
	Whenever you cast your first spell during each opponent's turn, you may tap or untap target nonland permanent.
	*/

	/*
	CARD_ID_STORM_HERALD	21001
	Storm Herald	|2|R
	Creature - Human Shaman 3/2
	Haste
	When ~ enters the battlefield, return any number of Aura cards from your graveyard to the battlefield attached to creatures you control. Exile those Auras at the beginning of your next end step. If those Auras would leave the battlefield, exile them instead of putting them anywhere else.
	*/

	/*
	CARD_ID_STORMS_WRATH	21002
	Storm's Wrath	|2|R|R
	Sorcery
	~ deals 4 damage to each creature and each planeswalker.
	*/

	/*
	CARD_ID_SUNLIT_HOPLITE	21003
	Sunlit Hoplite	|1|W
	Creature - Human Soldier 2/1
	As long as it's your turn, ~ has first strike.
	~ gets +1/+0 as long as you control an Elspeth planeswalker.
	*/

	/*
	CARD_ID_SUNMANE_PEGASUS	21004
	Sunmane Pegasus	|3|W
	Creature - Pegasus 2/3
	Flying
	|1|W: ~ gains vigilance and lifelink until end of turn.
	*/

	/*
	CARD_ID_SWEET_OBLIVION	21005
	Sweet Oblivion	|1|U
	Sorcery
	Target player puts the top four cards of their library into their graveyard.
	Escape-|3|U, Exile four other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/

	/*
	CARD_ID_SWIMMER_IN_NIGHTMARES	21006
	Swimmer in Nightmares	|2|U
	Creature - Nightmare Merfolk 1/4
	~ gets +3/+0 as long as there are ten or more cards in a single graveyard.
	~ can't be blocked as long as you control an Ashiok planeswalker.
	*/

	/*
	CARD_ID_TARANIKA_AKROAN_VETERAN	21007
	Taranika, Akroan Veteran	|1|W|W
	Legendary Creature - Human Soldier 3/3
	Vigilance
	Whenever ~ attacks, untap another target creature you control. Until end of turn, that creature has base power and toughness 4/4 and gains indestructible.
	*/

	/*
	CARD_ID_TECTONIC_GIANT	21008
	Tectonic Giant	|2|R|R
	Creature - Elemental Giant 3/4
	Whenever ~ attacks or becomes the target of a spell an opponent controls, choose one -
	* ~ deals 3 damage to each opponent.
	* Exile the top two cards of your library. Choose one of them. Until the end of your next turn, you may play that card.
	*/

	/*
	CARD_ID_TEMPLE_THIEF	21009
	Temple Thief	|1|B
	Creature - Human Rogue 2/2
	~ can't be blocked by enchanted creatures or enchantment creatures.
	*/

	/*
	CARD_ID_TERROR_OF_MOUNT_VELUS	21010
	Terror of Mount Velus	|5|R|R
	Creature - Dragon 5/5
	Flying, double strike
	When ~ enters the battlefield, creatures you control gain double strike until end of turn.
	*/

int card_thassas_intervention(int player, int card, event_t event){
	/*
	CARD_ID_THASSAS_INTERVENTION	21011
	Thassa's Intervention	|X|U|U
	Instant
	Choose one -
	* Look at the top X cards of your library. Put up to two of them into your hand and the rest on the bottom of your library in a random order.
	* Counter target spell unless its controller pays twice |X.
	*/
	if (event == EVENT_CAN_COUNTER && raw_mana_available[player][COLOR_BLUE] >= 2){
		ai_modifier += 24;
	}

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, 0);

	card_instance_t* instance = get_card_instance(player, card);

	int can_counter_spell = counterspell(player, card, EVENT_CAN_CAST, &td_spell, -1);

	if (event == EVENT_CAN_CAST && player == HUMAN){
		return can_counter_spell ? 99 : 1;
	}

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		if( spell_fizzled != 1 ){
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
									"Counter a spell",			can_counter_spell,	1000000,
									"Browse top of library",	1,					1);
				if(!choice){
					spell_fizzled = 1;
					return 0;
				}
				if(choice == 1)
					counterspell(player, card, event, &td_spell, 0);
				instance->eot_toughness = choice;
			}
		}
	}

	if (event == EVENT_RESOLVE_SPELL){
		if( instance->eot_toughness == 1 )
			counterspell_resolve_unless_pay_x(player, card, &td_spell, 0, 2*instance->info_slot);
		if( instance->eot_toughness == 2 ){
			int to_look = MIN(count_deck(player), instance->info_slot);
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
					put_top_x_on_bottom_in_random_order(player, to_look-amount);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_thassas_oracle(int player, int card, event_t event){
	/*
	CARD_ID_THASSAS_ORACLE	21012
	Thassa's Oracle	|U|U
	Creature - Merfolk Wizard 1/3
	When ~ enters the battlefield, look at the top X cards of your library, where X is your devotion to |Sblue. Put up to one of them on top of your library and the rest on the bottom of your library in a random order. If X is greater than or equal to the number of cards in your library, you win the game. (Each |U in the mana costs of permanents you control counts toward your devotion to |Sblue.)
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int dev = devotion(player, card, COLOR_BLUE, 0);
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		reveal_top_cards_of_library_and_choose(player, card, player, dev, 1, TUTOR_DECK, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		if( dev >= count_deck(player) )
			lose_the_game(1-player);
	}
	return 0;
}

int card_thassa_deep_dwelling(int player, int card, event_t event){
	/*
	CARD_ID_THASSA_DEEP_DWELLING	21013
	Thassa, Deep-Dwelling	|3|U
	Legendary Enchantment Creature - God 6/5
	Indestructible
	As long as your devotion to |Sblue is less than five, ~ isn't a creature.
	At the beginning of your end step, exile up to one other target creature you control, then return that card to the battlefield under your control.
	|3|U: Tap another target creature.
	*/
	check_legend_rule(player, card, event);
	indestructible(player, card, event);
	if( trigger_condition == TRIGGER_EOT && affect_me(player, card) && current_turn == player){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;

		card_instance_t *instance = get_card_instance( player, card );

		instance->number_of_targets = 0;

		if( eot_trigger_mode(player, card, event, player, can_target(&td) ? RESOLVE_TRIGGER_AI(player) : 0) ){
			if( pick_target(&td, "ASHNODS_BATTLEGEAR") ){	// "Select target creature you control."
				blink_effect_controller(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return thb_god(player, card, event, COLOR_BLUE, 0, 5);


	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* inst = get_card_instance(player, card);
		tap_card(inst->targets[0].player, inst->targets[0].card);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_NOT_ME;

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(3,1), 0, &td, "TARGET_ANOTHER_CREATURE");
}

	/*
	CARD_ID_THAUMATURGES_FAMILIAR	21014 => 0x2002703 card_wall_of_runes
	Thaumaturge's Familiar	|3
	Artifact Creature - Bird 1/3
	Flying
	When ~ enters the battlefield, scry 1.
	*/

static int akroan_war_legacy(int player, int card, event_t event){
	all_must_attack_if_able(1-player, event, -1);
	if( event == EVENT_CAN_SKIP_TURN && current_turn == player )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_the_akroan_war(int player, int card, event_t event){
	/*
	CARD_ID_THE_AKROAN_WAR	21015
	The Akroan War	|3|R
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Gain control of target creature for as long as ~ remains on the battlefield.
	II - Until your next turn, creatures your opponents control attack each combat if able.
	III - Each tapped creature deals damage to itself equal to its power.
	*/
	if( event == EVENT_CHAPTER1 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_CREATURE") ){
				gain_control_until_source_is_in_play_and_tapped(player, card, instance->targets[0].player, instance->targets[0].card,
																GCUS_SOURCE_IN_PLAY);
			}
		}
		instance->number_of_targets = 0;
	}

	if( event == EVENT_CHAPTER2 ){
		alternate_legacy_text(2, player, create_legacy_effect(player, card, &akroan_war_legacy));
	}

	if( event == EVENT_CHAPTER3 ){
		int p, c;
		for(p=0;p<2;p++){
			for(c=0;c<active_cards_count[p];c++){
				if( is_what(p, c, TYPE_CREATURE) && is_tapped(p, c) )
					damage_creature(p, c, get_power(p, c), p, c);
			}
		}
	}

	return saga(player, card, event, 3);
}

int card_the_binding_of_the_titans(int player, int card, event_t event){
	/*
	CARD_ID_THE_BINDING_OF_THE_TITANS	21016
	The Binding of the Titans	|1|G
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Each player puts the top three cards of their library into their graveyard.
	II - Exile up to two target cards from graveyards. For each creature card exiled this way, you gain 1 life.
	III - Return target creature or land card from your graveyard to your hand.
	*/
	if( event == EVENT_CHAPTER1 )
		APNAP(p, {mill(p, 3);};);

	if( event == EVENT_CHAPTER2 ){
		card_instance_t *inst = get_card_instance(player, card);
		int i, crit = 0;
		int num_selected = select_multiple_cards_from_either_graveyard(player, card, 0, AI_MIN_VALUE, AI_MAX_VALUE, NULL, 2, &inst->targets[0]);
		for(i=0;i<num_selected;i++){
			int selected;
			if( (selected = validate_target_from_grave_source(player, card, inst->targets[i].player>>16, i)) != -1 ){
				if(is_what(-1, get_grave(inst->targets[i].player>>16)[selected], TYPE_CREATURE))
					crit++;
				rfg_card_from_grave(inst->targets[i].player>>16, selected);
			}
		}
		gain_life(player, crit);
	}

	if( event == EVENT_CHAPTER3 ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE | TYPE_LAND, "Select target creature or land card.");
		if (new_special_count_grave(player, &test) && !graveyard_has_shroud(player))
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
	}

	return saga(player, card, event, 3);
}

static int is_basic_land_by_internal_id(int iid, intptr_t unused, int unused1, int unused2){
	return is_basic_land_by_id(cards_data[iid].id);
}
int card_the_birth_of_meletis(int player, int card, event_t event){
	/*
	CARD_ID_THE_BIRTH_OF_MELETIS	21017
	The Birth of Meletis	|1|W
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I - Search your library for a basic |H1Plains card, reveal it, put it into your hand, then shuffle your library.
	II - Create a 0/4 colorless Wall artifact creature token with defender.
	III - You gain 2 life.
	*/
	if( event == EVENT_CHAPTER1 ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND,
									get_hacked_land_text(player, card, "Select a basic %s card.", SUBTYPE_PLAINS));
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_PLAINS);
		this_test.special_selection_function = &is_basic_land_by_internal_id;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
	}
	if( event == EVENT_CHAPTER2 ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_WALL, &token);
		token.pow = 0;
		token.tou = 4;
		generate_token(&token);
	}

	if( event == EVENT_CHAPTER3 ){
		gain_life(player, 2);
	}

	return saga(player, card, event, 3);
}

int card_the_first_iroan_games(int player, int card, event_t event){
	/*
	CARD_ID_THE_FIRST_IROAN_GAMES	21018
	The First Iroan Games	|2|G
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after IV.)
	I - Create a 1/1 |Swhite Human Soldier creature token.
	II - Put three +1/+1 counters on target creature you control.
	III - If you control a creature with power 4 or greater, draw two cards.
	IV - Create a Gold token. (It's an artifact with "Sacrifice this artifact: Add one mana of any color.")
	*/
	if( event == EVENT_CHAPTER1 ){
		generate_token_by_id(player, card, CARD_ID_HUMAN_SOLDIER);
	}

	if( event == EVENT_CHAPTER2 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 1) ){
			card_instance_t* inst = get_card_instance(player, card);
			add_1_1_counters(player, card, inst->targets[0].player, inst->targets[0].card, 3);
		}
	}

	if( event == EVENT_CHAPTER3 ){
		if( ferocious(player, card) ){
			draw_cards(player, 2);
		}
	}

	if( event == EVENT_CHAPTER4 ){
		generate_token_by_id(player, card, CARD_ID_GOLD);
	}

	return saga(player, card, event, 4);
}

int card_the_triumph_of_anax(int player, int card, event_t event){
	/*
	CARD_ID_THE_TRIUMPH_OF_ANAX	21019
	The Triumph of Anax	|2|R
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after IV.)
	I, II, III - Until end of turn, target creature gains trample and gets +X/+0, where X is the number of lore counters on ~.
	IV - Target creature you control fights up to one target creature you don't control. (Each deals damage equal to its power to the other.)
	*/
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 || event == EVENT_CHAPTER3 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			card_instance_t* inst = get_card_instance(player, card);
			pump_ability_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, count_counters(player, card, COUNTER_LORE), 0, KEYWORD_TRAMPLE, 0);
		}
	}

	if( event == EVENT_CHAPTER4 ){
		target_definition_t td0;
		default_target_definition(player, card, &td0, TYPE_CREATURE);
		td0.allowed_controller = player;

		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.allowed_controller = 1-player;
		td1.allow_cancel = 1;

		card_instance_t* instance = get_card_instance(player, card);

		instance->number_of_targets = 0;

		if( new_pick_target(&td0, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td1, "Select target creature opponent controls.", 1, 1 | GS_LITERAL_PROMPT);
		}
		if( valid_target(&td0) && validate_target(player, card, &td1, 1) ){
			fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		}
	}

	return saga(player, card, event, 4);
}

	/*
	CARD_ID_THIRST_FOR_MEANING	21020
	Thirst for Meaning	|2|U
	Instant
	Draw three cards. Then discard two cards unless you discard an enchantment card.
	*/

	/*
	CARD_ID_THRENODY_SINGER	21021
	Threnody Singer	|1|U
	Creature - Siren 1/3
	Flash
	Flying
	When ~ enters the battlefield, target creature an opponent controls gets -X/-0 until end of turn, where X is your devotion to |Sblue. (Each |U in the mana costs of permanents you control counts toward your devotion to |Sblue.)
	*/

	/*
	CARD_ID_THRYX_THE_SUDDEN_STORM	21022
	Thryx, the Sudden Storm	|3|U|U
	Legendary Creature - Elemental Giant 4/5
	Flash
	Flying
	Spells you cast with converted mana cost 5 or greater cost |1 less to cast and can't be countered.
	*/

	/*
	CARD_ID_THUNDERING_CHARIOT	21023 => 0x200f4a3 card_ovalchase_dragster
	Thundering Chariot	|4
	Artifact - Vehicle 3/3
	First strike, trample, haste
	Crew 1 (Tap any number of creatures you control with total power 1 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/

int card_towering_wave_mystic(int player, int card, event_t event){
	/*
	CARD_ID_TOWERING_WAVE_MYSTIC	21024
	Towering-Wave Mystic	|1|U
	Creature - Merfolk Wizard 2/1
	Whenever ~ deals damage, target player puts that many cards from the top of their library into their graveyard.
	*/
	check_damage(player, card, event, DDBM_REPORT_DAMAGE_DEALT|DDBM_MAY_DAMAGE_PLANESWALKER, player, card);

	if (resolve_damage_trigger(player, card, event, DDBM_REPORT_DAMAGE_DEALT|DDBM_MAY_DAMAGE_PLANESWALKER,
							   player, card)){
		card_instance_t* inst = get_card_instance(player, card);
		int amt_dealt = inst->targets[16].player;	// what a ridiculous interface.
		inst->targets[16].player = 0;

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_NONE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		if (can_target(&td) && new_pick_target(&td, "TARGET_PLAYER", 0, 0)){
			mill(inst->targets[0].player, amt_dealt);
		}
		inst->number_of_targets = 0;
	}
	return 0;
}

	/*
	CARD_ID_TRANSCENDENT_ENVOY	21025
	Transcendent Envoy	|1|W
	Enchantment Creature - Griffin 1/2
	Flying
	Aura spells you cast cost |1 less to cast.
	*/

	/*
	CARD_ID_TREACHEROUS_BLESSING	21026
	Treacherous Blessing	|2|B
	Enchantment
	When ~ enters the battlefield, draw three cards.
	Whenever you cast a spell, you lose 1 life.
	When ~ becomes the target of a spell or ability, sacrifice it.
	*/

	/*
	CARD_ID_TREESHAKER_CHIMERA	21027
	Treeshaker Chimera	|5|G|G
	Creature - Chimera 8/5
	All creatures able to block ~ do so.
	When ~ dies, draw three cards.
	*/

	/*
	CARD_ID_TRITON_WAVERIDER	21028
	Triton Waverider	|3|U
	Creature - Merfolk Wizard 3/3
	Constellation - Whenever an enchantment enters the battlefield under your control, ~ gains flying until end of turn.
	*/

	/*
	CARD_ID_TRIUMPHANT_SURGE	21029
	Triumphant Surge	|3|W
	Instant
	Destroy target creature with power 4 or greater. You gain 3 life.
	*/

int card_tymaret_calls_the_dead(int player, int card, event_t event){
	/*
	CARD_ID_TYMARET_CALLS_THE_DEAD	21030
	Tymaret Calls the Dead	|2|B
	Enchantment - Saga
	(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
	I, II - Put the top three cards of your library into your graveyard. Then you may exile a creature or enchantment card from your graveyard. If you do, create a 2/2 |Sblack Zombie creature token.
	III - You gain X life and scry X, where X is the number of Zombies you control.
	*/

	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2){
		mill(player, 3);
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE | TYPE_ENCHANTMENT, "Select a creature or enchantment card to exile.");
		if( select_target_from_grave_source(player, card, player, SFG_NOTARGET, AI_MIN_VALUE, &test, 0) != -1){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				rfg_card_from_grave(player, selected);
				generate_token_by_id(player, card, CARD_ID_ZOMBIE);
			}
		}
	}

	if( event == EVENT_CHAPTER3 ){
		int zombo = count_subtype(player, -1, SUBTYPE_ZOMBIE);
		gain_life(player, zombo);
		scry(player, zombo);
	}

	return saga(player, card, event, 3);
}

int card_tymaret_chosen_from_death(int player, int card, event_t event){
	/*
	CARD_ID_TYMARET_CHOSEN_FROM_DEATH	21031
	Tymaret, Chosen from Death	|B|B
	Legendary Enchantment Creature - Demigod 2/100
	~'s toughness is equal to your devotion to |Sblack. (Each |B in the mana costs of permanents you control counts toward your devotion to |Sblack.)
	|1|B: Exile up to two target cards from graveyards. You gain 1 life for each creature card exiled this way.
	*/
	check_legend_rule(player, card, event);
	if( (event == EVENT_TOUGHNESS) && affect_me(player, card) && player != -1){
		set_characteristic_pt(devotion(player, card, COLOR_BLACK, 0));
	}
	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	card_instance_t *inst = get_card_instance(player, card);
	test_definition_t test;
	default_test_definition(&test, TYPE_ANY);
	test.qty = 2;
	test.ai_selection_mode = AI_MIN_VALUE;
	test.ai_selection_mode |= AI_MAX_VALUE<<16;
	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XB(1,1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_FROM_GRAVEYARDS);
	if( event == EVENT_ACTIVATE ){
		memset(inst->targets, -1, sizeof(inst->targets));
		return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XB(1,1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_FROM_GRAVEYARDS);
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i, crit = 0;
		for(i=0;i<2;i++){
			int selected;
			if( (selected = validate_target_from_grave_source(player, card, inst->targets[i].player>>16, i)) != -1 ){
				if(is_what(-1, get_grave(inst->targets[i].player>>16)[selected], TYPE_CREATURE))
					crit++;
				rfg_card_from_grave(inst->targets[i].player>>16, selected);
			}
		}
		gain_life(player, crit);
	}
	return 0;
}

static int breach_effect(int player, int card, event_t event){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_UNDERWORLD_BREACH ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	int i;
	if( event == EVENT_CAN_ACTIVATE ){
		const int *graveyard = get_grave(player);
		if( graveyard[0] != -1 && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) && !is_humiliated(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, AL_STATIC) ){
			int graveyard_count = count_graveyard(player);
			for (i = 0; i < graveyard_count; ++i){
				card_data_t* card_d = &cards_data[ graveyard[i] ];
				if( (!(card_d->type & TYPE_LAND)) ){
					int fake = add_card_to_hand(player, graveyard[i]);
					add_state(player, fake, STATE_INVISIBLE);
					--hand_count[player];
					card_ptr_t* c = cards_ptr[card_d->id];
					int result = escape(player, fake, EVENT_GRAVEYARD_ABILITY, c->req.req_colorless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white, 3);
					obliterate_card_and_recycle(player, fake);
					if( result ){
						if( result & GA_INTERRUPT_ABILITY){
							return 99;
						}
						return 1;
					}
				}
			}
		}
	}

	else if( event == EVENT_ACTIVATE ){
		unsigned int cb = 3000;
		char buffer[cb];
		int opts[100][2];
		int opts_count = 1;
		int pos = scnprintf(buffer, cb, " Cancel\n" );
		const int *graveyard = get_grave(player);
		int cage_c_flag = grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_GRAVE);
		int cage_s_flag = grafdiggers_cages(player, TYPE_SPELL, TUTOR_FROM_GRAVE);
		if( !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
			int graveyard_count = count_graveyard(player);
			hack_allow_sorcery_if_rules_engine_is_only_effect = 1;
			for (i = 0; i < graveyard_count; ++i){
					card_data_t* card_d = &cards_data[ graveyard[i] ];
					if( (!(card_d->type & TYPE_LAND) ) ){
						int fake = add_card_to_hand(player, graveyard[i]);
						add_state(player, fake, STATE_INVISIBLE);
						--hand_count[player];

						card_ptr_t* c = cards_ptr[card_d->id];
						int result = escape(player, fake, EVENT_GRAVEYARD_ABILITY, c->req.req_colorless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white, 3);
						if( result ){

							if( card_d->type & TYPE_CREATURE ){
								if( ! cage_c_flag ){
									if( result & GA_ESCAPE ){
										pos += scnprintf(buffer + pos, cb-pos, " Breach %s\n", c->name );
										opts[opts_count][0] = i;
										opts[opts_count][1] = result;
										opts_count++;
									}
								}
							}
							else if (!cage_s_flag || !(card_d->type & TYPE_SPELL)){
								if( result & GA_ESCAPE ){
									pos += scnprintf(buffer + pos, cb-pos, " Breach %s\n", c->name );
									opts[opts_count][0] = i;
									opts[opts_count][1] = result;
									opts_count++;
								}
							}
						}
						obliterate_card_and_recycle(player, fake);
					}
			}
		}

		int choice = do_dialog(player, player, card, -1, -1, buffer, 1);
		if( choice == 0 ){
			spell_fizzled = 1;
			hack_allow_sorcery_if_rules_engine_is_only_effect = 0;
			return 0;
		}

		// pay the costs for the selected card

		if( opts[choice][1] & GA_ESCAPE ){
			int fake = add_card_to_hand(player, graveyard[opts[choice][0]]);
			add_state(player, fake, STATE_INVISIBLE);
			--hand_count[player];

			int gs = get_card_instance(player, fake)->targets[3].card = graveyard_source[player][opts[choice][0]];	//record graveyard_source value and make it available to the card function at targets[3].card because the position of this card can shift during EVENT_PAY_FLASHBACK_COSTS
			int result;
			card_ptr_t* c = cards_ptr[get_id(player, fake)];
			result = escape(player, fake, EVENT_PAY_FLASHBACK_COSTS, c->req.req_colorless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white, 3);

			if ( ! result || spell_fizzled == 1){
				obliterate_card(player, fake);
				spell_fizzled = 1;
				hack_allow_sorcery_if_rules_engine_is_only_effect = 0;
				return 0;
			}

			int position = find_in_graveyard_by_source(player, gs, opts[choice][0]);
			if( result == GAPAID_REMOVE ){
				int spell = play_card_in_grave_for_free(player, player, position);
				set_special_flags3(player, spell, SF3_ESCAPE);
				cant_be_responded_to = 1; //This fake activation can't be responded, but you could interact with the spell
			}

			obliterate_card(player, fake);
		}
		hack_allow_sorcery_if_rules_engine_is_only_effect = 0;
	}
	return 0;
}
int card_underworld_breach(int player, int card, event_t event){
	/*
	CARD_ID_UNDERWORLD_BREACH	21032
	Underworld Breach	|1|R
	Enchantment
	Each nonland card in your graveyard has escape. The escape cost is equal to the card's mana cost plus exile three other cards from your graveyard. (You may cast cards from your graveyard for their escape cost.)
	At the beginning of the end step, sacrifice ~.
	*/
	// handled in Rules engine
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == breach_effect ){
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
			int legacy = create_targetted_legacy_activate(player, card, &breach_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
		}
	}
	if( ! is_humiliated(player, card, AL_TRIG) ){
		if( ! check_state(player, card, STATE_OUBLIETTED) && eot_trigger(player, card, event) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}
	return global_enchantment(player, card, event);
}

int card_underworld_charger(int player, int card, event_t event){
	/*
	CARD_ID_UNDERWORLD_CHARGER	21033
	Underworld Charger	|2|B
	Creature - Nightmare Horse 3/3
	~ can't block.
	Escape-|4|B, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with two +1/+1 counters on it.
	*/
	cannot_block(player, card, event);

	return escape_with_counters(player, card, event, MANACOST_XB(4, 1), 3, 2);
}

	/*
	CARD_ID_UNDERWORLD_FIRES	21034
	Underworld Fires	|1|R
	Sorcery
	~ deals 1 damage to each creature and each planeswalker. If a permanent dealt damage this way would die this turn, exile it instead.
	*/

	/*
	CARD_ID_UNDERWORLD_RAGE_HOUND	21035
	Underworld Rage-Hound	|1|R
	Creature - Elemental Hound 3/1
	~ attacks each combat if able.
	Escape-|3|R, Exile three other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_UNDERWORLD_SENTINEL	21036
	Underworld Sentinel	|3|B|B
	Creature - Skeleton Soldier 4/5
	Whenever ~ attacks, exile target creature card from your graveyard.
	When ~ dies, put all cards exiled with it onto the battlefield.
	*/

int card_uro_titan_of_natures_wrath(int player, int card, event_t event){
	/*
	CARD_ID_URO_TITAN_OF_NATURES_WRATH	21037
	Uro, Titan of Nature's Wrath	|1|G|U
	Legendary Creature - Elder Giant 6/6
	When ~ enters the battlefield, sacrifice it unless it escaped.
	Whenever ~ enters the battlefield or attacks, you gain 3 life and draw a card, then you may put a land card from your hand onto the battlefield.
	Escape-|G|G|U|U, Exile five other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	test_definition_t test_land;
	new_default_test_definition(&test_land, TYPE_LAND, "Select a land card.");
	test_land.zone = TARGET_ZONE_HAND;

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 3);
		draw_a_card(player);
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test_land);
		if ( ! check_special_flags3(player, card, SF3_ESCAPE) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		gain_life(player, 3);
		draw_a_card(player);
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test_land);
	}

	return escape(player, card, event, MANACOST_GU(2, 2), 5);
}

	/*
	CARD_ID_VENOMOUS_HIEROPHANT	21038
	Venomous Hierophant	|3|B
	Creature - Gorgon Cleric 3/3
	Deathtouch
	When ~ enters the battlefield, put the top three cards of your library into your graveyard.
	*/

	/*
	CARD_ID_VEXING_GULL	21039 => 0x200cb63 card_ashcoat_bear
	Vexing Gull	|2|U
	Creature - Bird 2/2
	Flash
	Flying
	*/

	/*
	CARD_ID_VICTORYS_ENVOY	21040
	Victory's Envoy	|3|W|W
	Creature - Human Cleric 3/3
	At the beginning of your upkeep, put a +1/+1 counter on each other creature you control.
	#include "manalink.h"
	*/

int card_voracious_typhon(int player, int card, event_t event){
	/*
	CARD_ID_VORACIOUS_TYPHON	21041
	Voracious Typhon	|2|G|G
	Creature - Snake Beast 4/4
	Escape-|5|G|G, Exile four other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with three +1/+1 counters on it.
	*/
	return escape_with_counters(player, card, event, MANACOST_XG(5, 2), 4, 3);
}

	/*
	CARD_ID_WARBRIAR_BLESSING	21042
	Warbriar Blessing	|1|G
	Enchantment - Aura
	Enchant creature you control
	When ~ enters the battlefield, enchanted creature fights up to one target creature you don't control. (Each deals damage equal to its power to the other.)
	Enchanted creature gets +0/+2.
	*/

	/*
	CARD_ID_WARDEN_OF_THE_CHAINED	21043
	Warden of the Chained	|1|R|G
	Creature - Minotaur Warrior 4/4
	Trample
	~ can't attack unless you control another creature with power 4 or greater.
	*/

	/*
	CARD_ID_WAVEBREAK_HIPPOCAMP	21044
	Wavebreak Hippocamp	|2|U
	Enchantment Creature - Horse Fish 2/2
	Whenever you cast your first spell during each opponent's turn, draw a card.
	*/

int counter_activated_ability_resolve_unless_pay_x(int player, int card, target_definition_t* td /*optional*/, int target_num, int x){
	if (validate_counter_activated_ability(player, card, td, target_num)){
		if (x <= 0){
			return 1;
		}

		char options[40];
		sprintf(options, " Pay %d\n Decline", x);

		card_instance_t* instance = get_card_instance(player, card);

		if (has_mana(instance->targets[target_num].player, COLOR_ANY, x)
		  && do_dialog(instance->targets[target_num].player, player, card,
					   instance->targets[target_num].player, instance->targets[target_num].card, options, 0) == 0
		  && charge_mana_while_resolving(player, card, EVENT_RESOLVE_SPELL, instance->targets[target_num].player, COLOR_COLORLESS, x)
		  ){
			return 2;
		}
		else{
			raw_counter_activated_ability(instance->targets[target_num].player, instance->targets[target_num].card);
			return 1;
		}
	}

	return 0;
}

	/*
	CARD_ID_WINGS_OF_HUBRIS	21046
	Wings of Hubris	|2
	Artifact - Equipment
	Equipped creature has flying.
	Sacrifice ~: Equipped creature can't be blocked this turn. Sacrifice it at the beginning of the next end step.
	Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_WITNESS_OF_TOMORROWS	21047
	Witness of Tomorrows	|4|U
	Enchantment Creature - Sphinx 3/4
	Flying
	|3|U: Scry 1.

		if( event == EVENT_RESOLVE_ACTIVATION ){
			scry(player, 1);
		}

		return generic_activated_ability(player, card, event, 0, MANACOST_XU(3, 1), 0, NULL, NULL);
	}
	*/

int card_woe_strider(int player, int card, event_t event){
	/*
	CARD_ID_WOE_STRIDER	21048
	Woe Strider	|2|B
	Creature - Horror 3/2
	When ~ enters the battlefield, create a 0/1 |Swhite Goat creature token.
	Sacrifice another creature: Scry 1.
	Escape-|3|B|B, Exile four other cards from your graveyard. (You may cast this card from your graveyard for its escape cost.)
	~ escapes with two +1/+1 counters on it.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		generate_token_by_id(player, card, CARD_ID_GOAT);
	if( IS_CASTING_FROM_GRAVE(event) || ((event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && affect_me(player, card)) )
		return escape_with_counters(player, card, event, MANACOST_XB(3, 2), 4, 2);
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION )
		scry(player, 1);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
	test.not_me = 1;
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

	/*
	CARD_ID_WOLFWILLOW_HAVEN	21049
	Wolfwillow Haven	|1|G
	Enchantment - Aura
	Enchant land
	Whenever enchanted land is tapped for mana, its controller adds an additional |G.
	|4|G, Sacrifice ~: Create a 2/2 |Sgreen Wolf creature token. Activate this ability only during your turn.
	*/
