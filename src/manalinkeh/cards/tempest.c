#include "manalink.h"

// ------------ General functions

int tempest_painland(int player, int card, event_t event){

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);

	return generic_painland(player, card, event);
}

int tempest_does_not_untap_land(int player, int card, event_t event){

 if (event == EVENT_CAN_ACTIVATE)
	{
	  if (IS_AI(player) && life[player] <= 1 && !(get_card_instance(player, card)->mana_color & COLOR_TEST_COLORLESS))
		return 0;
	}

  if (event == EVENT_ACTIVATE)
	{
	  color_test_t colors = (get_card_instance(player, card)->mana_color | mana_colors_added[player]);
	  if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
		produce_mana_tapped_all_one_color(player, card, (COLOR_TEST_COLORLESS | mana_colors_added[player]), 1);
	  else
		{
		  produce_mana_tapped_all_one_color(player, card, colors, 1);
		  if( check_special_flags2(player, card, SF2_CONTAMINATION) ){
			int ok_colors = 0;
			color_t c;
			for (c = COLOR_COLORLESS; c <= COLOR_ARTIFACT; ++c){
				if( (COLOR_TEST_COLORLESS | mana_colors_added[player]) & c ){
					ok_colors |= color_to_color_test(mana_color_override[player][c]);
					if (chosen_colors & ~ok_colors)
						does_not_untap_effect(player, card, player, card, EDNT_CHECK_ORIGINAL_CONTROLLER, 1);
				}
			}
		  }
		  else if (chosen_colors & ~(COLOR_TEST_COLORLESS|mana_colors_added[player]))
			//damage_player(player, 1, player, card);
			does_not_untap_effect(player, card, player, card, EDNT_CHECK_ORIGINAL_CONTROLLER, 1);
		}
	}
  else if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
			if (check_special_flags2(player, card, SF2_CONTAMINATION)){
				color_test_t colors = (get_card_instance(player, card)->mana_color|mana_colors_added[player]);
				if (IS_AI(player) && life[player] <= 1){
					if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, mana_color_override[player][COLOR_COLORLESS], mana_quantity_override[player][COLOR_COLORLESS] > -1 ? mana_quantity_override[player][COLOR_COLORLESS] : 1);
				}
				else{
					int mqo = 1;
					color_t c;
					for (c = COLOR_COLORLESS; c <= COLOR_ARTIFACT; ++c){
						if( colors & color_to_color_test(c) && mana_color_override[player][c] ){
							colors &= ~color_to_color_test(c);
							colors |= color_to_color_test(mana_color_override[player][c]);
							if( mana_quantity_override[player][c] > -1 )
								mqo = mana_quantity_override[player][c];
						}
					}
					declare_mana_available_hex(player, colors, mqo);
				}
			}
		  else
			{
			  color_test_t colors = (get_card_instance(player, card)->mana_color|mana_colors_added[player]);
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}
  else
	return mana_producer(player, card, event);

  return 0;
}

static int tempest_medallion(int player, int card, event_t event, int clr){
	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && (get_color(affected_card_controller, affected_card) & clr) ){
			COST_COLORLESS--;
		}
	}

   return 0;
}

int buyback(int player, int card, int colorless, int black, int blue, int green, int red, int white){
	if( ! is_token(player, card) ){
		int diff = 0;
		if( ! played_for_free(player, card) ){
			diff = MIN(0, cards_ptr[get_id(player, card)]->req.req_colorless+true_get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, -1));
		}
		diff-=(2*count_cards_by_id(player, CARD_ID_MEMORY_CRYSTAL));
		int cless = MAX(0, colorless+diff);
		if( has_mana_multi(player, cless, black, blue, green, red, white) ){
			int choice = do_dialog(player, player, card, -1, -1, " Buyback\n Play normally", 0);
			if( choice == 0 ){
				charge_mana_multi(player, cless, black, blue, green, red, white);
				if( spell_fizzled != 1 ){
					return 1;
				}
			}
		}
	}
	return 0;
}

int generic_licid(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white, int pow, int tou, int key, int s_key,
					int pref_controller
  ){
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && instance->dummy3 > 0 ){
		event_result = instance->dummy3;
	}

	if( ! is_what(player, card, TYPE_CREATURE) && instance->damage_target_player > -1 ){
		if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE ){
			return generic_activated_ability(player, card, event, 0, 0, black, blue, green, red, white, 0, 0, 0);
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
			parent->dummy3 = parent->damage_target_player = parent->damage_target_card = -1;
			parent->regen_status |= KEYWORD_RECALC_ALL ;
			get_abilities(instance->parent_controller, instance->parent_card, EVENT_CHANGE_TYPE, -1);
		}
		return generic_aura(player, card, event, player, pow, tou, key, s_key, 0, 0, 0);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = pref_controller;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED+GAA_NONSICK+GAA_CAN_TARGET, colorless, black, blue, green, red, white, 0,
										&td, "TARGET_CREATURE");
	}

	if( event == EVENT_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED+GAA_NONSICK+GAA_CAN_TARGET, colorless, black, blue, green, red, white, 0,
										&td, "TARGET_CREATURE");
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
			int newtype = create_a_card_type(parent->internal_card_id);
			cards_at_7c7000[newtype]->type = TYPE_ENCHANTMENT;
			cards_at_7c7000[newtype]->power = 0;
			cards_at_7c7000[newtype]->toughness = 0;
			parent->dummy3 = newtype;
			attach_aura_to_target(instance->parent_controller, instance->parent_card, event, instance->targets[0].player, instance->targets[0].card);
			parent->regen_status |= KEYWORD_RECALC_ALL ;
			get_abilities(instance->parent_controller, instance->parent_card, EVENT_CHANGE_TYPE, -1);
		}
	}

	return 0;
}

const char* activating_sliver(int who_chooses, int player, int card, int unused_source_player, int unused_source_card){
	if(	can_use_activated_abilities(player, card) ){
		return NULL;
	}
	return "this Sliver cannot use activated abilities.";
}

int sliver_shared_shade_ability(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( instance->targets[1].player > -1 ){
		int p = instance->targets[1].player;
		int c = instance->targets[1].card;

		leaves_play(p, c, event, 0, 0);

		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			add_status(player, card, STATUS_INVISIBLE_FX);
		}

		if( ! in_play(p, c) ){
			if( event == EVENT_CAN_ACTIVATE ){
				return 0;
			}

			if( event == EVENT_CLEANUP ){
				kill_card(player, card, KILL_EXILE);
			}
		}

		if( is_humiliated(p, c, AL_NM_NL_ACT) ){
			return 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.required_subtype = SUBTYPE_SLIVER;
		td.extra = target_predicate_extra(activating_sliver);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.illegal_abilities = 0;

		if( event == EVENT_CAN_ACTIVATE ){
			int cc;
			for(cc=0; cc < active_cards_count[player]; cc++){
				if( in_play(player, cc) && is_what(player, cc, TYPE_PERMANENT) && has_subtype(player, cc, SUBTYPE_SLIVER) ){
					if( generic_activated_ability(player, cc, EVENT_CAN_ACTIVATE, 0, MANACOST_X(2), 0, NULL, NULL) ){
						return 1;
					}
				}
			}
		}

		if( event == EVENT_ACTIVATE ){
			char buffer[100];
			scnprintf(buffer, 100, "%s: select a Sliver to activate.", cards_ptr[get_id(p, c)]->name);
			if( new_pick_target(&td, buffer, 0, 1 | GS_LITERAL_PROMPT) ){
				instance->number_of_targets = 1;
				if( can_use_activated_abilities(instance->targets[0].player, instance->targets[0].card) ){
					charge_mana_for_activated_ability(instance->targets[0].player, instance->targets[0].card, MANACOST_X(2));
				}
				else{
					spell_fizzled = 1;
				}
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int pow = instance->targets[2].player > 0 ? instance->targets[2].player : 0;
			int tou = instance->targets[2].card > 0 ? instance->targets[2].card : 0;
			int key = instance->targets[3].player > 0 ? instance->targets[3].player : 0;
			int s_key = instance->targets[3].card > 0 ? instance->targets[3].card : 0;
			if( ! key && ! s_key ){
				pump_until_eot(instance->targets[0].player, instance->targets[0].card, instance->targets[0].player, instance->targets[0].card, pow, tou);
			}
			else{
				pump_ability_until_eot(instance->targets[0].player, instance->targets[0].card, instance->targets[0].player, instance->targets[0].card,
										pow, tou, key, s_key);
			}
		}
	}

	return 0;
}

int sliver_with_shared_shade_ability(int player, int card, event_t event, int pow, int tou, int key, int s_key){

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &sliver_shared_shade_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->targets[2].player = pow;
		instance->targets[2].card = tou;
		instance->targets[3].player = key;
		instance->targets[3].card = s_key;
		instance->number_of_targets = 1;
		int fake = add_card_to_hand(1-player, get_card_instance(player, card)->internal_card_id);
		legacy = create_legacy_activate(1-player, fake, &sliver_shared_shade_ability);
		instance = get_card_instance(1-player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->targets[2].player = pow;
		instance->targets[2].card = tou;
		instance->targets[3].player = key;
		instance->targets[3].card = s_key;
		instance->number_of_targets = 1;
		obliterate_card(1-player, fake);
	}

	return slivercycling(player, card, event);
}

int shared_sliver_activated_ability(int player, int card, event_t event, int mode, int cless, int black, int blue, int green, int red, int white,
									uint32_t variable_costs, target_definition_t *td2, const char *prompt){

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.required_subtype = SUBTYPE_SLIVER;
	td.extra = target_predicate_extra(activating_sliver);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.illegal_state = (mode & GAA_UNTAPPED) ? TARGET_STATE_TAPPED | TARGET_STATE_SUMMONSICK_NOTAP : 0;
	td.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && in_play(player, card) ){
		int cc;
		for(cc=0; cc < active_cards_count[player]; cc++){
			if( in_play(player, cc) && is_what(player, cc, TYPE_PERMANENT) && has_subtype(player, cc, SUBTYPE_SLIVER) ){
				int result = generic_activated_ability(player, cc, EVENT_CAN_ACTIVATE, mode, cless, black, blue, green, red, white, variable_costs, td2, prompt);
				if( result ){
					return result;
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( new_pick_target(&td, "Select a Sliver to activate", 0, 1 | GS_LITERAL_PROMPT) ){
			instance->number_of_targets = 1;
			if( can_use_activated_abilities(instance->targets[0].player, instance->targets[0].card) ){
				generic_activated_ability(instance->targets[0].player, instance->targets[0].card, event,
											mode, cless, black, blue, green, red, white, variable_costs, td2, prompt);
				if( spell_fizzled != 1 ){
					instance->targets[2] = get_card_instance(instance->targets[0].player, instance->targets[0].card)->targets[0];
				}
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}

//--------------- Cards

int card_abandon_hope(int player, int card, event_t event){

	/* Abandon Hope	|X|1|B
	 * Sorcery
	 * As an additional cost to cast ~, discard X cards.
	 * Look at target opponent's hand and choose X cards from it. That player discards those cards. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( (played_for_free(player, card) || is_token(player, card)) && ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			return 0;
		}
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int original_hand[2][hand_count[player]];
			int ohc = 0;
			int i;
			for(i=0; i<active_cards_count[player]; i++){
				if( in_hand(player, i) ){
					original_hand[0][ohc] = get_original_internal_card_id(player, i);
					original_hand[1][ohc] = i;
					ohc++;
				}
			}
			int to_discard[hand_count[player]];
			int tdc = 0;
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
			while( ohc && has_mana(player, COLOR_COLORLESS, tdc+1) ){
					int selected = select_card_from_zone(player, player, original_hand[0], ohc, 0, AI_MIN_VALUE, -1, &this_test);
					if( selected != -1 ){
						to_discard[tdc] = original_hand[1][selected];
						tdc++;
						for(i=selected; i<ohc; i++){
							original_hand[0][i] = original_hand[0][i+1];
							original_hand[1][i] = original_hand[1][i+1];
						}
						ohc--;
					}
					else{
						break;
					}
			}
			if( tdc ){
				charge_mana(player, COLOR_COLORLESS, tdc);
				if( spell_fizzled != 1 ){
					for(i=0; i<tdc; i++){
						discard_card(player, to_discard[i]);
					}
					instance->info_slot = tdc;
				}
			}
		}
		instance->targets[0].player = 1-player;
		instance->targets[0].card = -1;
		instance->number_of_targets = 1;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			this_definition.qty = instance->info_slot;

			new_effect_coercion(&this_definition, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}


int card_advance_scout(int player, int card, event_t event){
	/* CARD_ID_ADVANCE_SCOUT	3073
	Advance Scout	|1|W
	Creature - Human Soldier Scout 1/1
	First strike
	|W: Target creature gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player && card_advance_scout(player, card, EVENT_CAN_ACTIVATE) ){
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
									0, 0, KEYWORD_FIRST_STRIKE, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_CREATURE");
}

int card_aftershock(int player, int card, event_t event){
	/* CARD_ID_AFTERSHOCK	3074
	Aftershock	|2|R|R
	Sorcery
	Destroy target artifact, creature, or land. ~ deals 3 damage to you. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT|TYPE_CREATURE|TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			damage_player(player, 3, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact, creature or land.", 1, NULL);
}

int card_altar_of_dementia(int player, int card, event_t event){

	/* Altar of Dementia	|2
	 * Artifact
	 * Sacrifice a creature: Target player puts a number of cards equal to the sacrificed creature's power from the top of his or her library into his or her
	 *   graveyard. */

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE, MANACOST0, 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_PLAYER") ){
			instance->info_slot = get_power(BYTE2(sac), BYTE3(sac));
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			mill(instance->targets[0].player, instance->info_slot);
		}
	}

	return 0;
}

static int aluren_effect(int player, int card, event_t event){

	if( is_what(player, card, TYPE_EFFECT) && get_card_instance(player, card)->targets[0].player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( is_humiliated(instance->targets[0].player, instance->targets[0].card, AL_STATIC) ){
			return 0;
		}
		other_leaves_play(player, card, instance->targets[0].player, instance->targets[0].card, event, 0, 0);
		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int i;
		for(i=0; i<active_cards_count[player]; i++){
			if( in_hand(player, i) && is_what(player, i, TYPE_CREATURE) && get_cmc(player, i) <= 3 ){
				return 1;
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card with CMC <= 3 to play.");
		this_test.cmc = 4;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_VALUE, -1, &this_test);
		if( selected != -1 ){
			play_card_in_hand_for_free(player, selected);
			cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
		}
		else{
			spell_fizzled = 1;
		}
	}
	return 0;
}

int card_aluren(int player, int card, event_t event){
	/*
	  Aluren |2|G|G
	  Enchantment
	  Any player may play creature cards with converted mana cost 3 or less without paying their mana cost and as though they had flash.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		int fake = add_card_to_hand(1-player, get_card_instance(player, card)->internal_card_id);
		int legacy = create_legacy_activate(1-player, fake, &aluren_effect);
		card_instance_t *instance = get_card_instance(1-player, legacy);
		instance->targets[0].player = player;
		instance->targets[0].card = card;
		instance->number_of_targets = 1;
		obliterate_card(1-player, fake);
	}

	if( (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE) && ! is_humiliated(player, card, AL_STATIC) ){
		return aluren_effect(player, card, event);
	}

	return global_enchantment(player, card, event);
}

int card_ancient_runes(int player, int card, event_t event){
	/* CARD_ID_ANCIENT_RUNES	3077
	Ancient Runes	|2|R
	Enchantment
	At the beginning of each player's upkeep, ~ deals damage to that player equal to the number of artifacts he or she controls. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		damage_player(current_turn, count_subtype(current_turn, TYPE_ARTIFACT, -1), player, card);
	}

	return global_enchantment(player, card, event);
}

int card_ancient_tomb(int player, int card, event_t event){
	/* CARD_ID_ANCIENT_TOMB	3078
	Ancient Tomb	""
	Land
	|T: Add |C|C to your mana pool. ~ deals 2 damage to you. */
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( !(mana_colors_added[player] & color_to_color_test(tapped_for_mana_color)) )
			damage_player(player, 2, instance->parent_controller, instance->parent_card);
		return 0;
	}

	return two_mana_land(player, card, event, COLOR_COLORLESS, COLOR_COLORLESS);
}

int card_anoint(int player, int card, event_t event){
	/* CARD_ID_ANOINT	3080
	Anoint	|W
	Instant
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Prevent the next 3 damage that would be dealt to target creature this turn. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.extra = damage_card;
	td.special = TARGET_SPECIAL_DAMAGE_CREATURE;
	td.required_type = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_DAMAGE_PREVENTION, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET | GS_DAMAGE_PREVENTION, &td, "TARGET_DAMAGE", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, 3);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_apocalypse(int player, int card, event_t event){
	/* CARD_ID_APOCALYPSE	3082
	Apocalypse	|2|R|R|R
	Sorcery
	Exile all permanents. You discard your hand. */

	if( event == EVENT_RESOLVE_SPELL){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		new_manipulate_all(player, card, 2, &this_test, ACT_KILL_EXILE);
		discard_all(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_armord_sliver(int player, int card, event_t event){
	/*
	  Armor Sliver |2|W
	  Creature - Sliver 2/2
	  All Sliver creatures have "{2}: This creature gets +0/+1 until end of turn."
	*/
	return sliver_with_shared_shade_ability(player, card, event, 0, 1, 0, 0);
}

int card_auratog(int player, int card, event_t event){
	/*
	  Auratog English |1|W
	  Creature - Atog 1/2
	  Sacrifice an enchantment: ~ gets +2/+2 until end of turn.
	*/
	return generic_husk(player, card, event, TYPE_ENCHANTMENT, 2, 2, 0, 0);
}

int card_barbed_sliver(int player, int card, event_t event){
	/*
	  Barbed Sliver |2|R
	  Creature - Sliver 2/2
	  All Sliver creatures have "{2}: This creature gets +1/+0 until end of turn."
	*/
	return sliver_with_shared_shade_ability(player, card, event, 1, 0, 0, 0);
}

int card_blood_frenzy(int player, int card, event_t event){
	/* CARD_ID_BLOOD_FRENZY	3090
	Blood Frenzy	|1|R
	Instant
	Cast ~ only before the combat damage step.
	Target attacking or blocking creature gets +4/+0 until end of turn. Destroy that creature at the beginning of the next end step. */

	if (event == EVENT_CHECK_PUMP ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.required_state = TARGET_STATE_IN_COMBAT;
		if( current_phase == PHASE_AFTER_BLOCKING && generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL) ){
			return vanilla_instant_pump(player, card, event, ANYBODY, player, 4, 0, 0, 0);
		}
	}

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_IN_COMBAT;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && current_phase == PHASE_AFTER_BLOCKING ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target attacking or blocking creature", 1, NULL);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_t pump;
			default_pump_ability_definition(player, card, &pump, 4, 0, 0, 0);
			pump.paue_flags = PAUE_END_AT_EOT | PAUE_REMOVE_TARGET_AT_EOT;
			pump.eot_removal_method = KILL_DESTROY;
			pump_ability(player, card, instance->targets[0].player, instance->targets[0].card, &pump);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_booby_trap(int player, int card, event_t event){
	/*CARD_ID_BOOBY_TRAP
	Booby Trap	|6
	As ~ enters the battlefield, choose an opponent and a card name other than a basic land card name.
	The chosen player reveals each card they draw.
	When the chosen player draws a card with the chosen name, sacrifice ~. If you do, ~ deals 10 damage to that player.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int csvid = -1;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card other than a basic land.");
		test.subtype = SUBTYPE_BASIC;
		test.subtype_flag = DOESNT_MATCH;

		if( IS_AI(player) ){
			csvid = ai_name_a_random_csvid(player, card, 1-player, 0, &test);
		}
		else{
			csvid = new_card_from_list(player, 3, &test);
		}
		if( csvid > -1 ){
			instance->info_slot = csvid;
			create_card_name_legacy(player, card, instance->info_slot);
		}
	}
	if( trigger_condition == TRIGGER_CARD_DRAWN && affect_me(player, card) && reason_for_trigger_controller != player && trigger_cause_controller != player && !suppress_draw && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);

		if(event == EVENT_TRIGGER){
			event_result |= 2u;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			int iid = get_original_internal_card_id(trigger_cause_controller, trigger_cause);
			int trap = get_internal_card_id_from_csv_id(instance->info_slot);
			reveal_card_iid(player, card, iid);
			if ( iid == trap ){
				damage_player(1-player, 10, player, card);
				kill_card(player, card, KILL_SACRIFICE);
			}
		}
	}
	return 0;
}

int card_bottle_gnomes(int player, int card, event_t event){
	/* CARD_ID_BOTTLE_GNOMES	1705
	Bottle Gnomes	|3
	Artifact Creature - Gnome 1/3
	Sacrifice ~: You gain 3 life. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		gain_life(player, 3);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_broken_fall(int player, int card, event_t event){
	/* CARD_ID_BROKEN_FALL	3094
	Broken Fall	|2|G
	Enchantment
	Return ~ to its owner's hand: Regenerate target creature. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	regeneration_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			regenerate_or_shield(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		return 0;
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | regeneration_mode() | GAA_BOUNCE_ME | GAA_LITERAL_PROMPT,
										MANACOST0, 0, &td, "Select target creature to regenerate.");
}

int card_capsize(int player, int card, event_t event){
	/* CARD_ID_CAPSIZE	1396
	Capsize	|1|U|U
	Instant
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Return target permanent to its owner's hand. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_carrionette(int player, int card, event_t event){
	/* Carrionette	|1|B
	 * Creature - Skeleton 1/1
	 * |2|B|B: Exile ~ and target creature unless that creature's controller pays |2. Activate this ability only if ~ is in your graveyard. */

	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XB(2, 2)) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );

		if( can_target(&td) ){
			return GA_BASIC;
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi(player, MANACOST_XB(2, 2));
		if( spell_fizzled != 1){
			return GAPAID_EXILE;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allow_cancel = 0;

		card_instance_t *instance= get_card_instance(player, card);
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			charge_mana(instance->targets[0].player, COLOR_COLORLESS, 2);
			if( spell_fizzled == 1 ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			}
		}
	}

	return 0;
}

int card_choke(int player, int card, event_t event){
	/*
	  Choke |2|G
	  Enchantment
	  Islands don't untap during their controllers' untap steps.
	*/

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier+=5*(count_subtype(1-player, TYPE_LAND, SUBTYPE_ISLAND)-count_subtype(player, TYPE_LAND, SUBTYPE_ISLAND));
	}

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP ){
		if( has_subtype(affected_card_controller, affected_card, get_hacked_subtype(player, card, SUBTYPE_ISLAND)) ){
			does_not_untap(affected_card_controller, affected_card, event);
		}
	}

	return 0;
}

const char* sliver_to_regenerate(int who_chooses, int player, int card, int unused_source_player, int unused_source_card){
	if(	can_use_activated_abilities(player, card) ){
		if( who_chooses == HUMAN || (who_chooses == AI && can_regenerate(player, card)) ){
			return NULL;
		}
	}
	return "this Sliver cannot regenerate.";
}

int clot_sliver_shared_ability(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( instance->targets[1].player > -1 ){
		int p = instance->targets[1].player;
		int c = instance->targets[1].card;

		leaves_play(p, c, event, 0, 0);

		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(player, card, KILL_EXILE);
		}

		if( is_humiliated(p, c, AL_NM_NL_ACT) ){
			return 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_state = TARGET_STATE_DESTROYED;
		td.preferred_controller = player;
		td.required_subtype = SUBTYPE_SLIVER;
		td.extra = target_predicate_extra(sliver_to_regenerate);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.illegal_abilities = 0;

		if( event == EVENT_CAN_ACTIVATE && in_play(p, c) ){
			if( land_can_be_played & LCBP_REGENERATION ){
				int pp, cc;
				for(pp = 0; pp<2; pp++){
					for(cc=0; cc < active_cards_count[pp]; cc++){
						if( in_play(pp, cc) && is_what(pp, cc, TYPE_PERMANENT) && has_subtype(pp, cc, SUBTYPE_SLIVER) ){
							int result = regeneration(pp, cc, EVENT_CAN_ACTIVATE, MANACOST_X(2));
							if( result ){
								return result;
							}
						}
					}
				}
			}
		}

		if( event == EVENT_ACTIVATE ){
			if( new_pick_target(&td, "Select a Sliver to regenerate.", 0, 1 | GS_LITERAL_PROMPT) ){
				instance->number_of_targets = 1;
				if( can_use_activated_abilities(instance->targets[0].player, instance->targets[0].card) ){
					charge_mana_for_activated_ability(instance->targets[0].player, instance->targets[0].card, MANACOST_X(2));
				}
				else{
					spell_fizzled = 1;
				}
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) && can_regenerate(instance->targets[0].player, instance->targets[0].card) ){
			regenerate_target(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_clot_sliver(int player, int card, event_t event){
	/*
	  Clot Sliver |1|B
	  Creature - Sliver 1/1
	  All Slivers have "{2}: Regenerate this permanent."
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &clot_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		int fake = add_card_to_hand(1-player, get_card_instance(player, card)->internal_card_id);
		legacy = create_legacy_activate(1-player, fake, &clot_sliver_shared_ability);
		instance = get_card_instance(1-player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		obliterate_card(1-player, fake);
	}
	return slivercycling(player, card, event);
}

int card_cloudchaser_eagle(int player, int card, event_t event){
	/*
	  Cloudchaser Eagle |3|W
	  Creature - Bird 2/2
	  Flying
	  When ~ enters the battlefield, destroy target enchantment.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "TARGET_ENCHANTMENT", 0, 0) ){
			action_on_target(player, card, 0, ACT_KILL_DESTROY);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return 0;
}

int cq_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->targets[0].player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int cq_player = instance->targets[0].player;
		int cq_card = instance->targets[0].card;
		other_leaves_play(player, card, cq_player, cq_card, event, 0, 0);
		if( (event == EVENT_STATIC_EFFECTS && ! is_tapped(cq_player, cq_card)) || event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
	}

	return 0;
}

int card_coffin_queen(int player, int card, event_t event){
	/* CARD_ID_COFFIN_QUEEN	3106
	Coffin Queen	|2|B
	Creature - Zombie Wizard 1/1
	You may choose not to untap ~ during your untap step.
	|2|B, |T: Put target creature card from a graveyard onto the battlefield under your control. When ~ becomes untapped or you lose control of ~, exile that creature.*/

	choose_to_untap(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	if (event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t* instance = get_card_instance(player, card);
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if (selected != -1){
			int zombie = reanimate_permanent(player, card, instance->targets[2].player, selected, REANIMATE_DEFAULT | REANIMATE_NO_CONTROL_LEGACY);

			if( zombie > -1 ){
				int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &cq_effect, player, zombie);
				card_instance_t *leg = get_card_instance(player, legacy);
				leg->targets[0].player = instance->parent_controller;
				leg->targets[0].card = instance->parent_card;
				leg->number_of_targets = 1;
				card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
				parent->targets[1] = instance->targets[0];
			}
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_XB(2,1), 0, NULL, NULL,
															0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);
}

int card_cold_storage(int player, int card, event_t event){
	/*
	  Cold Storage |4
	  Artifact
	  {3}: Exile target creature you control.
	  Sacrifice ~: Return each creature card exiled with ~ to the battlefield under your control.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.allowed_controller = player;
	td.preferred_controller = player;
	if( player == AI ){
		td.required_state = TARGET_STATE_DESTROYED;
	}

	enum{
		CHOICE_EXILE = 1,
		CHOICE_RETURN,
		CHOICE_SHOW_EXILED
	};

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE ){
		if( player == AI ){
			if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_REGENERATION, MANACOST_X(3), 0, &td, "TARGET_CREATURE") ){
				return 0x63;
			}
		}
		if( player == HUMAN ){
			if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE") ){
				return 1;
			}
			if( exiledby_count(player, card, ANYBODY) ){
				return 1;
			}
		}
		if( generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		int abils[3] = {
						(player == AI ? generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_REGENERATION, MANACOST_X(3), 0, &td, NULL) :
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL)),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL),
						player == HUMAN && exiledby_count(player, card, ANYBODY)
						};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Exile creature", abils[0], 10,
							"Sac & return creature", abils[1], (instance->targets[1].player > -1 ? instance->targets[1].player*5 : 0),
							"Show exiled creatures", abils[2], 1);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EXILE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(3)) ){
				pick_target(&td, "TARGET_CREATURE");
			}
		}
		if( choice == CHOICE_RETURN ){
			if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
				instance->targets[1].card = exiledby_detach(player, card);
				kill_card(player, card, KILL_SACRIFICE);
			}
		}
		if( choice == CHOICE_SHOW_EXILED ){
			exiledby_choose(player, card, CARD_ID_COLD_STORAGE, EXBY_CHOOSE, 0, "Creature", 0);
			spell_fizzled = 1;
		}
		if( spell_fizzled != 1 ){
			instance->info_slot = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		if( instance->info_slot == CHOICE_EXILE ){
			if( valid_target(&td) ){
				if( player == AI ){
					regenerate_target(instance->targets[0].player, instance->targets[0].card);
				}
				exile_card_and_remember_it_on_exiledby(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
				int prev = get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player;
				get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player = (prev != -1 ? prev+1 : 1);
			}
		}

		if( instance->info_slot == CHOICE_RETURN ){
			int leg = 0;
			int idx = 0;
			int* loc;

			while ((loc = exiledby_find_any(player-2, instance->targets[1].card, &leg, &idx)) != NULL){
					int owner = (*loc & 0x80000000) ? 1 : 0;
					int iid = *loc & ~0x80000000;
					*loc = -1;
					if( check_rfg(owner, cards_data[iid].id) ){
						int card_added = add_card_to_hand(player, iid);
						remove_card_from_rfg(owner, cards_data[iid].id);
						if( owner != player ){
							if( player == AI ){
								remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
							}
							else{
								add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
							}
						}
						put_into_play(player, card_added);
						if( owner != player ){
							create_targetted_legacy_effect(player, card, &empty, player, card_added);
						}
					}
			}
		}
	}

	return 0;
}

int card_commander_greven_il_vec(int player, int card, event_t event){
	/* CARD_ID_COMMANDER_GREVEN_IL_VEC	3109
	Commander Greven il-Vec	|3|B|B|B
	Legendary Creature - Human Warrior 7/5
	Fear (This creature can't be blocked except by artifact creatures and/or black creatures.)
	When ~ enters the battlefield, sacrifice a creature. */

	check_legend_rule(player, card, event);

	fear(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( count_permanents_by_type(player, TYPE_CREATURE) < 1 ){
			ai_modifier-=128;
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		new_sacrifice(player, card, player, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}
	return 0;
}

int card_corpse_dance(int player, int card, event_t event){
	/* CARD_ID_CORPSE_DANCE	3110
	Corpse Dance	|2|B
	Instant
	Buyback |2 (You may pay an additional |2 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Return the top creature card of your graveyard to the battlefield. That creature gains haste until end of turn. Exile it at the beginning of the next end step.*/

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = buyback(player, card, MANACOST_X(2));
		}
		if( ! count_graveyard_by_type(player, TYPE_CREATURE) ){
			ai_modifier -= 96;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		const int *grave = get_grave(player);
		int count = count_graveyard(player)-1;
		while( count > -1 ){
				if( is_what(-1, grave[count], TYPE_CREATURE) ){
					reanimate_permanent(player, card, player, count, REANIMATE_HASTE_AND_EXILE_AT_EOT);
					break;
				}
				count--;
		}
		if( get_card_instance(player, card)->info_slot == 1 ){
			bounce_permanent(player, card);
			return 0;
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_crazed_armodon(int player, int card, event_t event){
	/* CARD_ID_CRAZED_ARMODON	3111
	Crazed Armodon	|2|G|G
	Creature - Elephant 3/3
	|G: ~ gets +3/+0 and gains trample until end of turn. Destroy ~ at the beginning of the next end step. Activate this ability only once each turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && card_crazed_armodon(player, card, EVENT_CAN_ACTIVATE) ){
		check_abilities_keywords |= KEYWORD_TRAMPLE;
		check_abilities_power += 3;
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_t pump;
		default_pump_ability_definition(instance->parent_controller, instance->parent_card, &pump, 3, 0, KEYWORD_TRAMPLE, 0);
		pump.paue_flags = PAUE_END_AT_EOT | PAUE_REMOVE_TARGET_AT_EOT;
		pump.eot_removal_method = KILL_DESTROY;
		pump_ability(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, &pump);
	}

	return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST_G(1), 0, NULL, NULL);
}

int card_magus_of_the_scroll(int player, int card, event_t event);

int card_cursed_scroll(int player, int card, event_t event){
	/* Cursed Scroll	|1	0x2001812
	 * Artifact
	 * |3, |T: Choose a card name, then reveal a card at random from your hand. If that card has the chosen name, ~ deals 2 damage to any target. */
	if( ! is_unlocked(player, card, event, 6) ){ return 0; }

	return card_magus_of_the_scroll(player, card, event);
}

int card_darkling_stalker(int player, int card, event_t event){
	/* CARD_ID_DARKLING_STALKER	3114
	Darkling Stalker	|3|B
	Creature - Shade Spirit 1/1
	|B: Regenerate ~.
	|B: ~ gets +1/+1 until end of turn. */

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		return generic_shade(player, card, event, 0, MANACOST_B(1), 1, 1, 0, 0);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_PUMP = 1,
		CHOICE_REGENERATE
	};


	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL) ){
			if( ( land_can_be_played & LCBP_REGENERATION) && (! IS_AI(player) || can_regenerate(player, card)) ){
				return 0x63;
			}
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = CHOICE_PUMP;
		if( ( land_can_be_played & LCBP_REGENERATION) && (! IS_AI(player) || can_regenerate(player, card)) ){
			instance->info_slot = CHOICE_REGENERATE;
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_PUMP ){
			return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
		}
		if( instance->info_slot == CHOICE_REGENERATE && can_regenerate(instance->parent_controller, instance->parent_card) ){
			regenerate_target(instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

int card_dauthi_embrace(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_EMBRACE	3115
	Dauthi Embrace	|2|B
	Enchantment
	|B|B: Target creature gains shadow until end of turn. (It can block or be blocked by only creatures with shadow.) */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	if( event == EVENT_ACTIVATE ){
		ai_modifier += (current_phase < PHASE_DECLARE_BLOCKERS ? 48 : -48);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_SHADOW);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_B(2), 0, &td, "TARGET_CREATURE");
}

int card_dauthi_ghoul(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_GHOUL	3116
	Dauthi Ghoul	|1|B
	Creature - Dauthi Zombie 1/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	Whenever a creature with shadow dies, put a +1/+1 counter on ~. */

	shadow(player, card, event);

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( in_play(affected_card_controller, affected_card) &&
			is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
			check_for_special_ability(affected_card_controller, affected_card, SP_KEYWORD_SHADOW) )
		{
			count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_1_1_counters(player, card, player, card, 1);
	}

	return 0;
}

int card_dauthi_horror(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_HORROR	3117
	Dauthi Horror	|1|B
	Creature - Dauthi Horror 2/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	~ can't be blocked by |Swhite creatures. */

	shadow(player, card, event);
	if(event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		if(player == attacking_card_controller && card == attacking_card ){
			if (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE) ){
				event_result = 1;
			}
		}
	}
	return 0;
}

int card_dauthi_marauder(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_MARAUDER	3118
	Dauthi Marauder	|2|B
	Creature - Dauthi Minion 3/1
	Shadow (This creature can block or be blocked by only creatures with shadow.) */

	shadow(player, card, event);
	return 0;
}

int card_dauthi_mercenary(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_MERCENARY	3119
	Dauthi Mercenary	|2|B
	Creature - Dauthi Knight Mercenary 2/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	|1|B: ~ gets +1/+0 until end of turn. */

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		return generic_shade(player, card, event, 0, MANACOST_XB(1, 1), 1, 0, 0, 0);
	}

	shadow(player, card, event);
	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XB(1, 1), 1, 0);
}

int card_dauthi_mindripper(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_MINDRIPPER	3120
	Dauthi Mindripper	|3|B
	Creature - Dauthi Minion 2/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	Whenever ~ attacks and isn't blocked, you may sacrifice it. If you do, defending player discards three cards. */

	extern int card_mindstab_thrull(int, int, event_t);
	shadow(player, card, event);
	return card_mindstab_thrull(player, card, event);
}


int card_dauthi_slayer(int player, int card, event_t event){
	/* CARD_ID_DAUTHI_SLAYER	3121
	Dauthi Slayer	|B|B
	Creature - Dauthi Soldier 2/2
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	~ attacks each combat if able. */

	shadow(player, card, event);
	return attack_if_able(player, card, event);
}

int card_death_pits_of_rath(int player, int card, event_t event){
	/*
	  Death Pits of Rath |3|B|B
	  Enchantment
	  Whenever a creature is dealt damage, destroy it. It can't be regenerated.
	*/

	if( ! is_humiliated(player, card, AL_TRIG) ){
		if( event == EVENT_DEAL_DAMAGE ){
			card_instance_t *instance = get_card_instance(player, card);
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
			if( damage->internal_card_id == damage_card ){
				if( damage->damage_target_card != -1 ){
					if( is_what(damage->damage_target_player, damage->damage_target_card, TYPE_CREATURE) ){
						int good = 0;
						if( damage->info_slot > 0 ){
							good = 1;
						}
						else{
							card_instance_t *trg = get_card_instance(damage->damage_source_player, damage->damage_source_card);
							if( trg->targets[16].player > 0 ){
								good = 1;
							}
						}

						if( good == 1 ){
							if( instance->info_slot < 0 ){
								instance->info_slot = 0;
							}
							instance->targets[instance->info_slot].player = damage->damage_target_player;
							instance->targets[instance->info_slot].card = damage->damage_target_card;
							instance->info_slot++;
						}
					}
				}
			}
		}

		if( get_card_instance(player, card)->info_slot > 0 && trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) &&
			reason_for_trigger_controller == player ){
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					card_instance_t *instance = get_card_instance(player, card);
					int i;
					for(i=0;i<instance->info_slot;i++){
						if( in_play(instance->targets[i].player, instance->targets[i].card) ){
							kill_card(instance->targets[i].player, instance->targets[i].card, KILL_BURY);
						}
					}
					instance->info_slot = 0;
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_diabolic_edict(int player, int card, event_t event){
	/* CARD_ID_DIABOLIC_EDICT	1483
	Diabolic Edict	|1|B
	Instant
	Target player sacrifices a creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);

			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
			new_sacrifice(player, card, instance->targets[0].player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);

}

int card_dirtcowl_wurm(int player, int card, event_t event){
	/* CARD_ID_DIRTCOWL_WURM	3123
	Dirtcowl Wurm	|4|G
	Creature - Wurm 3/4
	Whenever an opponent plays a land, put a +1/+1 counter on ~. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		if( whenever_a_player_plays_a_land(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY) ){
			add_1_1_counter(player, card, player, card);
		}
	}

	return 0;
}

int card_dismiss2(int player, int card, event_t event){
	/*
	  Dismiss |2|U|U
	  Instant
	  Counter target spell.
	  Draw a card.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t* instance = get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return counterspell(player, card, event, NULL, 0);
}

int card_disturbed_burial(int player, int card, event_t event)
{
	/* CARD_ID_DISTURBED_BURIAL
	Disturbed Burial	|1|B
	Sorcery
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Return target creature card from your graveyard to your hand. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
			if( get_card_instance(player, card)->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dracoplasm(int player, int card, event_t event){
	/* CARD_ID_DRACOPLASM	3124
	Dracoplasm	|U|R
	Creature - Shapeshifter 0/0
	Flying
	As ~ enters the battlefield, sacrifice any number of creatures. ~'s power becomes the total power of those creatures and its toughness becomes their total toughness.
	|R: ~ gets +1/+0 until end of turn. */

   if( event == EVENT_RESOLVE_SPELL ){
	   card_instance_t *instance = get_card_instance(player, card);

	   target_definition_t td;
	   default_target_definition(player, card, &td, TYPE_CREATURE);
	   td.preferred_controller = player;
	   td.allowed_controller = player;
	   td.illegal_abilities = 0;

	   add_state(player, card, STATE_OUBLIETTED);
	   instance->targets[1].player = 0;
	   instance->targets[1].card = 0;

	   test_definition_t test;
	   new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
	   while( can_target(&td) ){
		   int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		   if (!sac){
			   break;
		   }
		   instance->targets[1].player += get_power(BYTE2(sac), BYTE3(sac));
		   instance->targets[1].card += get_toughness(BYTE2(sac), BYTE3(sac));
		   kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
	   }
	   remove_state(player, card, STATE_OUBLIETTED);
   }

   if( event == EVENT_POWER && affect_me(player, card) ){
	   card_instance_t *instance = get_card_instance(player, card);
	   event_result += (instance->targets[1].player > -1 ? instance->targets[1].player : 0);
   }

   if( event == EVENT_TOUGHNESS && affect_me(player, card) ){
	   card_instance_t *instance = get_card_instance(player, card);
	   event_result += (instance->targets[1].card > -1 ? instance->targets[1].card : 0);
   }

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1, 0);
}

int card_dregs_of_sorrow(int player, int card, event_t event){
	/* CARD_ID_DREGS_OF_SORROW	3126
	Dregs of Sorrow	|X|4|B
	Sorcery
	Destroy X target non|Sblack creatures. Draw X cards. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return can_target(&td);
	}
	else if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			int trgs = 0;
			instance->number_of_targets = 0;
			while( can_target(&td) && has_mana(player, COLOR_COLORLESS, trgs+1) ){
					if( new_pick_target(&td, get_sleighted_color_text(player, card, "Select target non%s creature", COLOR_BLACK), trgs, GS_LITERAL_PROMPT) ){
						state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
						trgs++;
					}
					else{
						break;
					}
			}

			if( trgs > 0 ){
				int k;
				for(k=0; k<trgs; k++){
					state_untargettable(instance->targets[k].player, instance->targets[k].card, 0);
				}
				charge_mana(player, COLOR_COLORLESS, trgs);
				if( spell_fizzled != 1 ){
					instance->info_slot = trgs;
				}
			}
			else{
				spell_fizzled = 1;
			}
	}
	else if( event == EVENT_RESOLVE_SPELL ){
			int k;
			int good = 0;
			for(k=0; k<instance->info_slot; k++){
				if( validate_target(player, card, &td, k) ){
					kill_card(instance->targets[k].player, instance->targets[k].card, KILL_DESTROY);
					good++;
				}
			}
			if( good > 0 ){
				draw_cards(player, instance->info_slot);
			}
			kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_earthcraft(int player, int card, event_t event){
	/* CARD_ID_EARTHCRAFT	3128
	Earthcraft	|1|G
	Enchantment
	Tap an untapped creature you control: Untap target basic land. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_LAND);
	td1.preferred_controller = player;
	td1.required_subtype = SUBTYPE_BASIC;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
		return can_target(&td1);
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int creature_to_tap = -1;
			if( new_pick_target(&td, "Select a creature to tap.", 0, 1 | GS_LITERAL_PROMPT) ){
				add_state(instance->targets[0].player, instance->targets[0].card, STATE_TARGETTED);
				creature_to_tap = instance->targets[0].card;
				instance->number_of_targets = 0;
				if( new_pick_target(&td1, "Select a basic land to untap.", 0, 1 | GS_LITERAL_PROMPT) ){
					tap_card(player, creature_to_tap);
				}
				remove_state(player, creature_to_tap, STATE_TARGETTED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			untap_card( instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_echo_chamber(int player, int card, event_t event){
	/* CARD_ID_ECHO_CHAMBER	3129
	Echo Chamber	|4
	Artifact
	|4, |T: An opponent chooses target creature they control. Create a token that's a copy of that creature.
	That token gains haste until end of turn. Exile the token at the beginning of the next end step. Activate this ability only any time you could cast a sorcery.*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;
	td.allowed_controller = 1-player;
	td.who_chooses = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			token_generation_t token;
			copy_token_definition(player, card, &token, instance->targets[0].player, instance->targets[0].card);
			token.legacy = 1;
			token.special_code_for_legacy = &haste_and_remove_eot;
			generate_token(&token);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(4), 0,
									&td, "TARGET_CREATURE");
}

int vineyard_effect(int player, int card, event_t event){

	if (event == EVENT_PHASE_CHANGED && current_phase == PHASE_MAIN1 ){
		if( get_card_instance(player, card)->targets[1].player != 1 ){
			produce_mana(current_turn, COLOR_GREEN, 2);
			get_card_instance(player, card)->targets[1].player = 1;
		}
	}

	if(event == EVENT_PHASE_CHANGED && current_phase != PHASE_MAIN1){
		get_card_instance(player, card)->targets[1].player = 0;
	}

	return 0;
}

int card_eladamris_vineyard(int player, int card, event_t event){
	/* CARD_ID_ELADAMRIS_VINEYARD	3130
	Eladamri's Vineyard	|G
	Enchantment
	At the beginning of each player's precombat main phase, that player adds |G|G. */

	vineyard_effect(player, card, event);

	return global_enchantment(player, card, event);
}

int card_eladamri_lord_of_leaves(int player, int card, event_t event){
	/* CARD_ID_ELADAMRI_LORD_OF_LEAVES	1463
	Eladamri, Lord of Leaves	|G|G
	Legendary Creature - Elf Warrior 2/2
	Other Elf creatures have |H2forestwalk. (They can't be blocked as long as defending player controls |Ha Forest.)
	Other Elves have shroud. (They can't be the targets of spells or abilities.) */

	check_legend_rule(player, card, event);

	boost_creature_type(player, card, event, SUBTYPE_ELF, 0, 0, KEYWORD_SHROUD | get_hacked_walk(player, card, KEYWORD_FORESTWALK), 0);

	return 0;
}

int card_elite_javelineers(int player, int card, event_t event){
	/*
	  Elite Javelineer |2|W
	  Creature - Human Soldier 2/2
	  Whenever ~ blocks, it deals 1 damage to target attacking creature.
	*/

	if( blocking(player, card, event) && ! is_humiliated(player, card, AL_TRIG) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_state = TARGET_STATE_ATTACKING;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "Select target attacking creature.", 0, GS_LITERAL_PROMPT) ){
			damage_target0(player, card, 1);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return 0;
}


int card_elven_warhounds(int player, int card, event_t event)
{
	/* CARD_ID_ELVEN_WARHOUNDS	3131
	Elven Warhounds	|3|G
	Creature - Hound 2/2
	Whenever ~ becomes blocked by a creature, put that creature on top of its owner's library. */

  if (event == EVENT_CHANGE_TYPE && affect_me(player, card) && current_turn == player && !is_humiliated(player, card, AL_TRIG))
	get_card_instance(player, card)->destroys_if_blocked |= DIFB_DESTROYS_ALL;

  if (event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && !is_humiliated(player, card, AL_TRIG))
	{
	  char marked[2][151] = {{0}};
	  mark_each_creature_blocking_me(player, card, marked);
	  int c;
	  for (c = 0; c < active_cards_count[1-current_turn]; ++c)
		if (marked[1-current_turn][c] && in_play(1-current_turn, c))
		  put_on_top_of_deck(1-current_turn, c);
	}

  return 0;
}

int card_elvish_fury(int player, int card, event_t event){
	/* CARD_ID_ELVISH_FURY	1428
	Elvish Fury	|G
	Instant
	Buyback |4 (You may pay an additional |4 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Target creature gets +2/+2 until end of turn. */

	if( !IS_GS_EVENT(player, card, event)){
		return vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 2, 0, 0);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(4));
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_emerald_medallion(int player, int card, event_t event){
	/* CARD_ID_EMERALD_MEDALLION	3132
	Emerald Medallion	|2
	Artifact
	|SGreen spells you cast cost |1 less to cast. */

	return tempest_medallion(player, card, event, get_sleighted_color_test(player, card, COLOR_TEST_GREEN));
}

int card_emessi_tome(int player, int card, event_t event){
	/* CARD_ID_EMMESSI_TOME	3133
	Emmessi Tome	|4
	Artifact
	|5, |T: Draw two cards, then discard a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 2);
		discard(player, 0, player);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL);
}

int card_essence_bottle(int player, int card, event_t event)
{
  /* Essence Bottle	|2
   * Artifact
   * |3, |T: Put an elixir counter on ~.
   * |T, Remove all elixir counters from ~: You gain 2 life for each elixir counter removed this way. */

  if (IS_ACTIVATING(event))
	{
	  if (event == EVENT_CAN_ACTIVATE && !(CAN_TAP(player, card) && can_use_activated_abilities(player, card)))
		return 0;

	  enum
	  {
		CHOICE_COUNTER = 1,
		CHOICE_LIFE
	  } choice = DIALOG(player, card, event,
						DLG_RANDOM,
						"Add a counter", 1, 3, DLG_MANA(MANACOST_X(3)),
						"Gain life", 1, count_counters(player, card, COUNTER_ELIXIR), DLG_MANA(MANACOST_X(0)));

	  if (event == EVENT_CAN_ACTIVATE)
		return choice;
	  else if (event == EVENT_ACTIVATE)
		{
		  card_instance_t* instance = get_card_instance(player, card);
		  switch (choice)
			{
			  case CHOICE_LIFE:
				instance->state |= STATE_TAPPED;
				instance->eot_toughness = count_counters(player, card, COUNTER_ELIXIR);
				remove_all_counters(player, card, player, card, COUNTER_ELIXIR);
				ai_modifier -= 32 + 2 * life[player];
				break;

			  case CHOICE_COUNTER:
				instance->state |= STATE_TAPPED;
				if (current_turn != player && current_phase == PHASE_DISCARD)
				  ai_modifier += 64;
				break;
			}
			tapped_for_mana_color = -1;
		}
	  else	// EVENT_RESOLVE_ACTIVATION
		switch (choice)
		  {
			case CHOICE_COUNTER:
			  add_counter(player, card, player, card, COUNTER_ELIXIR);
			  break;

			case CHOICE_LIFE:
			  gain_life(player, 2 * get_card_instance(player, card)->eot_toughness);
			  break;
		  }
	}

  return 0;
}

int card_energizer(int player, int card, event_t event){
	/* CARD_ID_ENERGIZER	3135
	Energizer	|4
	Artifact Creature - Juggernaut 2/2
	|2, |T: Put a +1/+1 counter on ~. */

	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

int card_escaped_shapeshifter(int player, int card, event_t event){
	/* CARD_ID_ESCAPED_SHAPESHIFTER	3138
	Escaped Shapeshifter	|3|U|U
	Creature - Shapeshifter 3/4
	As long as an opponent controls a creature with flying not named ~, ~ has flying. The same is true for first strike, trample, and protection from any color. */

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		int keyword_mask = 	KEYWORD_FLYING | KEYWORD_FIRST_STRIKE | KEYWORD_TRAMPLE | KEYWORD_PROT_BLACK | KEYWORD_PROT_BLUE |
							KEYWORD_PROT_GREEN | KEYWORD_PROT_RED | KEYWORD_PROT_RED;
		int i;
		int keyword = 0;
		for(i=0; i<active_cards_count[1-player]; i++){
			if( in_play(1-player, i) && is_what(1-player, i, TYPE_CREATURE) && get_id(1-player, i) != get_id(player, card) ){
				int opp_key = get_abilities(1-player, i, EVENT_ABILITIES, -1);
				keyword |= (opp_key & keyword_mask);
			}
			if( keyword == keyword_mask ){
				break;
			}
		}
		event_result |= keyword;
	}

	return 0;
}

int card_evincars_justice(int player, int card, event_t event){
	/* CARD_ID_EVINCARS_JUSTICE	1429
	Evincar's Justice	|2|B|B
	Sorcery
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	~ deals 2 damage to each creature and each player. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}
	if( event == EVENT_RESOLVE_SPELL ){
		new_damage_all(player, card, ANYBODY, 2, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
		if( get_card_instance(player, card)->info_slot == 1 ){
			bounce_permanent(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_extinction(int player, int card, event_t event){
	/* CARD_ID_EXTINCTION	3141
	Extinction	|4|B
	Sorcery
	Destroy all creatures of the creature type of your choice. */

	if(event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = select_a_subtype(player, card);

		new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_feverd_convulsion(int player, int card, event_t event){
	/* CARD_ID_FEVERED_CONVULSIONS	3142
	Fevered Convulsions	|B|B
	Enchantment
	|2|B|B: Put a -1/-1 counter on target creature. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XB(2, 2), 0, &td, "TARGET_CREATURE");
}

static int field_of_souls_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_FIELD_OF_SOULS ){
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
						SET_BYTE1(instance->targets[11].player) = 1;
					}
				}
				if( ! is_token(affected_card_controller, affected_card) && get_owner(affected_card_controller, affected_card) == player ){
					count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		token.qty = BYTE0(result);
		generate_token(&token);

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_field_of_souls(int player, int card, event_t event){
	/* Field of Souls	|2|W|W
	 * Enchantment
	 * Whenever a nontoken creature is put into your graveyard from the battlefield, put a 1/1 |Swhite Spirit creature token with flying onto the battlefield. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == field_of_souls_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &field_of_souls_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && ! is_token(affected_card_controller, affected_card) &&
		get_owner(affected_card_controller, affected_card) == player )
	{
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SPIRIT, &token);
			token.color_forced = COLOR_TEST_WHITE;
			token.key_plus = KEYWORD_FLYING;
			token.qty = BYTE0(result);
			generate_token(&token);
		}
	}

	return global_enchantment(player, card, event);
}

int card_fireslinger(int player, int card, event_t event){
	/* CARD_ID_FIRESLINGER	3145
	Fireslinger	|1|R
	Creature - Human Wizard 1/1
	|T: ~ deals 1 damage to any target and 1 damage to you. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		damage_target0(player, card, 1);
		damage_player(instance->parent_controller, 1, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ANY");
}

int card_flickering_ward(int player, int card, event_t event){
	/* CARD_ID_FLICKERING_WARD	3147
	Flickering Ward	|W
	Enchantment - Aura
	Enchant creature
	As ~ enters the battlefield, choose a color.
	Enchanted creature has protection from the chosen color. This effect doesn't remove ~.
	|W: Return ~ to its owner's hand. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		get_card_instance(player, card)->info_slot = select_a_protection(player);

	if( this_effect_doesnt_remove_this(player, card, event) )
		return 0;

	if( event == EVENT_ABILITIES ){
		card_instance_t* inst = in_play(player, card);

		if( inst && inst->damage_target_card >= 0 && !is_humiliated(player, card, AL_STATIC) ){

			int p = inst->damage_target_player, c = inst->damage_target_card;

			if( affect_me(p, c) ){
				event_result |= inst->info_slot;	// Don't sleight protection
			}
		}
	}

	if( IS_GAA_EVENT(event) ){
		if( event == EVENT_RESOLVE_ACTIVATION ){
			card_instance_t *instance = get_card_instance(player, card);
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
	}


	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return aura(player, card, event, NULL, NULL);
}

int card_flowstone_sculpture(int player, int card, event_t event){
	/* CARD_ID_FLOWSTONE_SCULPTURE	3150
	Flowstone Sculpture	|6
	Artifact Creature - Shapeshifter 4/4
	|2, Discard a card: Put a +1/+1 counter on ~ or ~ gains flying, first strike, or trample. (This effect lasts indefinitely.) */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && card_flowstone_sculpture(player, card, EVENT_CAN_ACTIVATE) ){
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE | KEYWORD_TRAMPLE;
		int times = has_mana(player, COLOR_ANY, 2);
	    check_abilities_power = MIN(times, hand_count[player]);
		check_abilities_toughness = MIN(times, hand_count[player]);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && get_card_instance(player, card)->targets[1].card > 0 &&
		! is_humiliated(player, card, AL_STATIC) )
	{
		event_result |= get_card_instance(player, card)->targets[1].card;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_X(2), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int ai_choice = 0;
		if( current_phase < PHASE_DECLARE_BLOCKERS ){
			ai_choice = 1;
		}
		if( current_phase == PHASE_AFTER_BLOCKING ){
			int my_pow = get_power(player, card);
			int my_tou = get_toughness(player, card);
			if( is_attacking(player, card) && ! is_unblocked(player, card) ){
				int count = 0;
				int opp_pow = 0;
				int opp_tou = 0;
				while( count < active_cards_count[1-player] ){
						if( in_play(1-player, count) && is_what(1-player, count, TYPE_CREATURE) ){
							card_instance_t *this = get_card_instance(1-player, count);
							if( this->blocking == card ){
								opp_pow = get_power(1-player, count);
								opp_tou = get_toughness(1-player, count);
							}
						}
						count++;
				}
				if( my_tou > opp_pow && my_pow > opp_tou && ! check_for_ability(player, card, KEYWORD_TRAMPLE) ){
					ai_choice = 3;
				}
				if( my_tou <= opp_pow && my_pow >= opp_tou && ! check_for_ability(player, card, KEYWORD_FIRST_STRIKE) ){
					ai_choice = 2;
				}
			}
			if( current_turn != player && instance->blocking < 255 ){
				if( get_toughness(1-player, instance->blocking) <= my_pow && ! check_for_ability(player, card, KEYWORD_FIRST_STRIKE) ){
					ai_choice = 2;
				}
			}
		}
		int choice = do_dialog(player, player, card, -1, -1, " Add +1/+1 counter\n Gains flying\n Gains first strike\n Gains trample\n Cancel", ai_choice);
		if( choice != 4 ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(2)) ){
				discard(player, 0, player);
				instance->info_slot = 66+choice;
			}
		}
		else{
			spell_fizzled = 1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *par = get_card_instance(instance->parent_controller, instance->parent_card);
		if( par->targets[1].card < 0 ){
			par->targets[1].card = 0;
		}
		if( instance->info_slot == 66 ){
			add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
		}
		if( instance->info_slot == 67 ){
			par->targets[1].card |= KEYWORD_FLYING;
		}
		if( instance->info_slot == 68 ){
			par->targets[1].card |= KEYWORD_FIRST_STRIKE;
		}
		if( instance->info_slot == 69 ){
			par->targets[1].card |= KEYWORD_TRAMPLE;
		}
	}

	return 0;
}

int card_fools_tome(int player, int card, event_t event){
	/* CARD_ID_FOOLS_TOME	3152
	Fool's Tome	|4
	Artifact
	|2, |T: Draw a card. Activate this ability only if you have no cards in hand. */

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

int card_furnace_of_rath(int player, int card, event_t event)
{
	/* Bitter Feud	|4|R	0x2001da8
	 * Enchantment
	 * As ~ enters the battlefield, choose two players.
	 * If a source controlled by one of the chosen players would deal damage to the other chosen player or a permanent that player controls, that source deals double that damage to that player or permanent instead. */
	/* Furnace of Rath	|1|R|R|R	0x2001DA8
	 * Enchantment
	 * If a source would deal damage to a permanent or player, it deals double that damage to that permanent or player instead. */
	card_instance_t* damage = damage_being_dealt(event);
	if( damage && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		damage->info_slot *= 2;
	}

	return global_enchantment(player, card, event);
}

int card_gerrards_battle_cry(int player, int card, event_t event){
	/* CARD_ID_GERRARDS_BATTLE_CRY	3157
	Gerrard's Battle Cry	|W
	Enchantment
	|2|W: Creatures you control get +1/+1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_subtype_until_eot(instance->parent_controller, instance->parent_card, player, -1, 1, 1, 0, 0);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XW(2, 1), 0, NULL, NULL);
}

int card_goblin_bombardment(int player, int card, event_t event){
	/* Goblin Bombardment	|1|R	0x2003478
	 * Enchantment
	 * Sacrifice a creature: ~ deals 1 damage to any target. */
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE, MANACOST0, 0,
									&td1, "TARGET_ANY");
}

int card_grindstone(int player, int card, event_t event){
	/* CARD_ID_GRINDSTONE	3161
	Grindstone	|1
	Artifact
	|3, |T: Target player puts the top two cards of their library into their graveyard. If both cards share a color, repeat this process. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){

			//find which card is changing colors of cards in GY
			int z, i, changer = -1, result = 0;
			unsigned int timestamp = 0;
			for(z=0; z<2; z++){
				for(i=0; i < active_cards_count[z]; i++){
					if( in_play(z,i) ){
						if( get_id(z,i) == CARD_ID_PAINTERS_SERVANT ){
							card_instance_t *inst = get_card_instance(z,i);
							if( inst->targets[1].card > -1 && inst->timestamp > timestamp ){
								timestamp = inst->timestamp;
								changer = CARD_ID_PAINTERS_SERVANT;
								result |= inst->targets[1].card;
							}
						}
						if( z == player && get_id(z,i) == CARD_ID_CELESTIAL_DAWN ){
							card_instance_t *inst = get_card_instance(z,i);
							if( inst->timestamp > timestamp ){
								timestamp = inst->timestamp;
								changer = CARD_ID_CELESTIAL_DAWN;
								result = get_sleighted_color_test(z, i, COLOR_TEST_WHITE);
							}
						}
						if( get_id(z,i) == CARD_ID_MYCOSYNTH_LATTICE ){
							card_instance_t *inst = get_card_instance(z,i);
							if( inst->timestamp > timestamp ){
								timestamp = inst->timestamp;
								changer = CARD_ID_MYCOSYNTH_LATTICE;
								result = COLOR_TEST_COLORLESS;
							}
						}
					}
				}
			}
			int *deck = deck_ptr[instance->targets[0].player];
			int to_mill = 2, count = 0;

			switch (changer){

				case CARD_ID_PAINTERS_SERVANT:
					to_mill = count_deck(instance->targets[0].player);
					break;

				case CARD_ID_CELESTIAL_DAWN:
					while( deck[count] != -1 ){
						int c1 = cards_data[deck[count]].type & TYPE_LAND ? COLOR_TEST_COLORLESS : result;
						int c2 = cards_data[deck[count+1]].type & TYPE_LAND ? COLOR_TEST_COLORLESS : result;
						if(  (c1 & c2) && (c1 != COLOR_TEST_COLORLESS && c2 != COLOR_TEST_COLORLESS) ){
							to_mill +=2;
						}
						else{
							break;;
						}
						count +=2;
					}
					if( to_mill > count_deck(instance->targets[0].player) ){
						to_mill = count_deck(instance->targets[0].player);
					}
					break;

				case CARD_ID_MYCOSYNTH_LATTICE:
					break;

				default:
					while( deck[count] != -1 ){
						int c1 = get_color_by_internal_id_no_hack( deck[count] );
						int c2 = get_color_by_internal_id_no_hack( deck[count+1] );
						if(  (c1 & c2) && (c1 != COLOR_TEST_COLORLESS && c2 != COLOR_TEST_COLORLESS) ){
							to_mill +=2;
						}
						else{
							break;;
						}
						count +=2;
					}
					if( to_mill > count_deck(instance->targets[0].player) ){
						to_mill = count_deck(instance->targets[0].player);
					}
					break;
			}

			mill(instance->targets[0].player, to_mill);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_PLAYER");
}

int card_hannas_custody(int player, int card, event_t event){
	/* CARD_ID_HANNAS_CUSTODY	3163
	Hanna's Custody	|2|W
	Enchantment
	All artifacts have shroud. (They can't be the targets of spells or abilities.) */

	if( event == EVENT_ABILITIES && ! is_humiliated(player, card, AL_STATIC) && in_play(player, card) ){
		if( is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
			event_result |= KEYWORD_SHROUD;
		}
	}

	return global_enchantment(player, card, event);
}

int card_heart_sliver(int player, int card, event_t event)
{
	/* CARD_ID_HEART_SLIVER	3166
	Heart Sliver	|1|R
	Creature - Sliver 1/1
	All Sliver creatures have haste. */

  boost_subtype(player, card, event, SUBTYPE_SLIVER, 0,0, 0,SP_KEYWORD_HASTE, BCT_INCLUDE_SELF);

  return slivercycling(player, card, event);
}

int card_heartwood_giant(int player, int card, event_t event){
	/* Heartwood Giant	|3|G|G	0x200a048
	 * Creature - Giant 4/4
	 * |T, Sacrifice |Ha Forest: ~ deals 2 damage to target player or planeswalker. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_LAND);
	test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_ACTIVATE ){
		scnprintf(test.message, 100, "%s", get_hacked_land_text(player, card, "Select a %s to sacrifice", SUBTYPE_FOREST));
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 2);
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0,
															&td, "TARGET_PLAYER_OR_PLANESWALKER", 0, &test, 0);
}

int card_helm_of_possession(int player, int card, event_t event){

	/* Helm of Possession	|4
	 * Artifact
	 * You may choose not to untap ~ during your untap step.
	 * |2, |T, Sacrifice a creature: Gain control of target creature for as long as you control ~ and ~ remains tapped. */

	choose_to_untap(player, card, event);

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		card_instance_t* instance = get_card_instance(player, card);
		gain_control_until_source_is_in_play_and_tapped(player, card, instance->targets[0].player, instance->targets[0].card,
														GCUS_CONTROLLED | GCUS_TAPPED | GCUS_SOURCE_IN_PLAY);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_SACRIFICE_CREATURE, MANACOST_X(2), 0,
									&td, "TARGET_CREATURE");
}

int card_horned_sliver(int player, int card, event_t event){
	/* CARD_ID_HORNED_SLIVER	1383
	Horned Sliver	|2|G
	Creature - Sliver 2/2
	All Sliver creatures have trample. */

	boost_creature_type(player, card, event, SUBTYPE_SLIVER, 0, 0, KEYWORD_TRAMPLE, BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_humility(int player, int card, event_t event){
	/* CARD_ID_HUMILITY	3173
	Humility	|2|W|W
	Enchantment
	All creatures lose all abilities and have base power and toughness 1/1. */

	// See also abilities.c:humility_legacy()

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
		if( !in_play(player, card) || ! in_play(affected_card_controller, affected_card) )
			return 0;

		if (!is_what(affected_card_controller, affected_card, TYPE_CREATURE))
			return 0;

		if (is_humiliated(player, card, AL_STATIC))
			return 0;

		if (event == EVENT_POWER || event == EVENT_TOUGHNESS){
			set_base_pt(1);
		}
		else if (event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
		//	event_result |= (KEYWORD_RECALC_CHANGE_TYPE|KEYWORD_RECALC_TOUGHNESS|KEYWORD_RECALC_POWER|KEYWORD_RECALC_ABILITIES|KEYWORD_RECALC_SET_COLOR);
			DECL_AFF();
			aff->state &= ~STATE_VIGILANCE;
			event_result &= ~KEYWORD_REAL_KEYWORDS;
			aff->ext->sp_keywords &= ~(SP_KEYWORD_REAL_KEYWORDS|SP_KEYWORD_UNBLOCKABLE|SP_KEYWORD_CANNOT_BLOCK|SP_KEYWORD_MUST_ATTACK|SP_KEYWORD_MUST_BE_BLOCKED|SP_KEYWORD_LURE|SP_KEYWORD_MUST_BLOCK);
			humiliate(player, card, affected_card_controller, affected_card, 1);
		}
	}

	return global_enchantment(player, card, event);
}

int card_intuition(int player, int card, event_t event){
	/* CARD_ID_INTUITION	3177
	Intuition	|2|U
	Instant
	Search your library for three cards and reveal them. Target opponent chooses one. Put that card into your hand and the rest into your graveyard.
	Then shuffle your library. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 96;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_SPELL ){
		if( !valid_target(&td) ){
			kill_card(player, card, KILL_DESTROY);
			return 0;
		}
		int cards = MIN(count_deck(player), 3);
		if( cards > 0 ){
			int i;
			int chosen[3] = {-1, -1, -1};
			int *deck = deck_ptr[player];
			for(i=0; i<cards; i++){
				int selected = pick_card_from_deck(player);
				chosen[i] = deck[selected];
				remove_card_from_deck(player, selected);
			}

			int card_to_add = -1;
			if( !IS_AI(1-player) ){
				while( card_to_add == -1 ){
						card_to_add = show_deck(1-player, chosen, cards, "Choose a card", 0, str_Done );
				}
			}
			else{
				i=0;
				int max_value = 1000;
				for(i=0; i<cards; i++){
					card_ptr_t* c = cards_ptr[ cards_data[chosen[i]].id ];
					if( c->ai_base_value < max_value ){
						max_value = c->ai_base_value;
						card_to_add = i;
					}
				}
			}

			add_card_to_hand(player, chosen[card_to_add]);
			chosen[card_to_add] = -1;
			int num_unchosen = 0;
			for (i = 0; i < cards; ++i){
				if( chosen[i] != -1 ){
					raw_put_iid_on_top_of_deck(player, chosen[i]);
					++num_unchosen;
				}
			}
			mill(player, num_unchosen);
		}
		shuffle(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

static const char* not_effect_from_monotype_planeswalker(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
  /* This is the first card I've seen that can target all of artifact, creature, enchantment, and land, but not planeswalker.  Putting TARGET_TYPE_PLANESWALKER
   * into td.illegal_type is tempting, but won't work - it'll fail for an animated Gideon Jura, a planeswalker-artifact (by Memnarch), or planeswalker-
   * enchantment (by Enchanted Evening). */
  card_instance_t* eff = get_card_instance(player, card);
  if (!is_what(-1, eff->original_internal_card_id, TYPE_ARTIFACT|TYPE_CREATURE|TYPE_LAND)
	  && is_planeswalker(-1, eff->original_internal_card_id)
	  && !check_special_flags2(eff->parent_controller, eff->parent_card, SF2_ENCHANTED_EVENING))	// works properly even if parent card has left play by now
	return "type";

  return NULL;
}

static int interdict_legacy(int player, int card, event_t event){
	disable_attached(player, card, event, AL_ALL_ACT);
	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_interdict(int player, int card, event_t event)
{
  /* Interdict	|1|U
   * Instant
   * Counter target activated ability from an artifact, creature, enchantment, or land. That permanent's activated abilities can't be activated this turn. (Mana abilities can't be targeted.)
   * Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

  target_definition_t td;
  int squelch = get_id(player, card) == CARD_ID_SQUELCH;
  counter_activated_target_definition(player, card, &td, squelch ? TYPE_ANY : TYPE_ARTIFACT|TYPE_CREATURE|TYPE_ENCHANTMENT|TYPE_LAND);
  if (!squelch){
    td.extra = target_predicate_extra(not_effect_from_monotype_planeswalker);
    td.special |= TARGET_SPECIAL_EXTRA_FUNCTION;
  }

  card_instance_t *instance = get_card_instance( player, card );

  if (event == EVENT_CAN_CAST)
	return can_counter_activated_ability(player, card, event, &td);

  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  instance->number_of_targets = 0;
	  return cast_counter_activated_ability(player, card, 0);
	}

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (validate_counter_activated_ability(player, card, &td, 0))
		{
		  card_instance_t* tgt = get_card_instance(instance->targets[0].player, instance->targets[0].card);
		  int p = tgt->parent_controller;
		  int c = tgt->parent_card;
		  raw_counter_activated_ability(instance->targets[0].player, instance->targets[0].card);
		  if (!squelch && p >= 0 && c >= 0 && in_play(p, c)){
			  create_targetted_legacy_effect(player, card, &interdict_legacy, p, c);
		  }
		  draw_cards(player, 1);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_invulnerability(int player, int card, event_t event){
	/* CARD_ID_INVULNERABILITY	3178
	Invulnerability	|1|W
	Instant
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	The next time a source of your choice would deal damage to you this turn, prevent that damage. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.special = TARGET_SPECIAL_DAMAGE_PLAYER;
	td.extra = damage_card;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_DAMAGE_PREVENTION | GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_DAMAGE_PREVENTION | GS_CAN_TARGET, &td, "TARGET_DAMAGE", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, -1);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_jackal_pup(int player, int card, event_t event){
	/* CARD_ID_JACKAL_PUP	3179
	Jackal Pup	|R
	Creature - Jackal 2/1
	Whenever ~ is dealt damage, it deals that much damage to you. */

	if ( ! is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card)){
		card_instance_t* instance = get_card_instance(player, card);
		damage_player(player, instance->targets[7].card, player, card);
	}
	return 0;
}

int card_jet_medallion(int player, int card, event_t event){
	/* CARD_ID_JET_MEDALLION	3180
	Jet Medallion	|2
	Artifact
	|SBlack spells you cast cost |1 less to cast. */

	return tempest_medallion(player, card, event, get_sleighted_color_test(player, card, COLOR_TEST_BLACK));
}

int card_kezzerdrix(int player, int card, event_t event){
	/* CARD_ID_KEZZERDRIX	3182
	Kezzerdrix	|2|B|B
	Creature - Rabbit Beast 4/4
	First strike
	At the beginning of your upkeep, if your opponents control no creatures, ~ deals 4 damage to you. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( count_subtype(1-player, TYPE_CREATURE, -1) < 1 ){
			damage_player(player, 4, player, card);
		}
	}

	return 0;
}

int card_kindle(int player, int card, event_t event){
	/* Flame Burst	|1|R	0x200349b
	 * Instant
	 * ~ deals X damage to any target, where X is 2 plus the number of cards named ~ in all graveyards. */
	/* Kindle	|1|R	0x200349b
	 * Instant
	 * ~ deals X damage to any target, where X is 2 plus the number of cards named ~ in all graveyards. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = 2;
			amount+= count_graveyard_by_id( player, get_id(player, card) );
			amount+= count_graveyard_by_id( 1-player, get_id(player, card) );
			damage_target0(player, card, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_knight_of_dawn(int player, int card, event_t event){
	/* CARD_ID_KNIGHT_OF_DAWN	3184
	Knight of Dawn	|1|W|W
	Creature - Human Knight 2/2
	First strike
	|W|W: ~ gains protection from the color of your choice until end of turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_W(2), 0, NULL, NULL);
}

static const char* is_blocking_kod(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(card, targeting_card))
	return NULL;
  else
	return "must be blocking Knight of Dusk";
}

int card_knight_of_dusk(int player, int card, event_t event){
  /* Knight of Dusk	|1|B|B
   * Creature - Human Knight 2/2
   * |B|B: Destroy target creature blocking this creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller =  1-player;
	td2.preferred_controller = 1-player;
	td2.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td2.extra = target_predicate_extra(is_blocking_kod);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_B(2), 0,
									&td2, "Select target creature blocking Knight of Dusk.");
}

int card_krakilin(int player, int card, event_t event){
	/* CARD_ID_KRAKILIN	3186
	Krakilin	|X|G|G
	Creature - Beast 0/0
	~ enters the battlefield with X +1/+1 counters on it.
	|1|G: Regenerate ~. */


	if( IS_GAA_EVENT(event) ){
		return regeneration(player, card, event, MANACOST_XG(1, 1));
	}

	return card_ivy_elemental(player, card, event);
}

int card_legacys_allure(int player, int card, event_t event){

	/* Legacy's Allure	|U|U
	 * Enchantment
	 * At the beginning of your upkeep, you may put a treasure counter on ~.
	 * Sacrifice ~: Gain control of target creature with power less than or equal to the number of treasure counters on ~. */

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		add_counter(player, card, player, card, COUNTER_TREASURE);
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;
	td.allowed_controller = ANYBODY;
	td.power_requirement = count_counters(player, card, COUNTER_TREASURE) | TARGET_PT_LESSER_OR_EQUAL;

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_lightning_blast(int player, int card, event_t event){
	/* Flame Lash	|3|R	0x200cce4
	 * Instant
	 * ~ deals 4 damage to any target. */
	/* Lightning Blast	|3|R	0x200cce4
	 * Instant
	 * ~ deals 4 damage to any target. */
	/* Unfriendly Fire	|4|R	0x200cce4
	 * Instant
	 * ~ deals 4 damage to any target. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_living_death(int player, int card, event_t event){
	/* CARD_ID_LIVING_DEATH	3191
	Living Death	|3|B|B
	Sorcery
	Each player exiles all creature cards from their graveyard, then sacrifices all creatures they control, then puts all cards they exiled this way onto the battlefield.*/

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_reanimate_all(player, card, ANYBODY, &this_test, REANIMATE_SPECIAL_LIVING_DEAD);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_lobotomy(int player, int card, event_t event){

	/* Lobotomy	|2|U|B
	 * Sorcery
	 * Target player reveals his or her hand, then you choose a card other than a basic land card from it. Search that player's graveyard, hand, and library for
	 * 	all cards with the same name as the chosen card and exile them. Then that player shuffles his or her library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int opponent = get_card_instance(player, card)->targets[0].player;
			if(hand_count[opponent] > 0){
				int cards_array[ 500 ];
				int i=0;
				int hand_index = 0;
				int AI_pick = -1;
				int min_value = 0;
				int id = -1;
				for(i=0;i<active_cards_count[opponent]; i++){
					card_instance_t *instance = in_hand(opponent, i);
					if( instance ){
						if( ! is_basic_land(opponent, i) ){
							card_ptr_t* c = cards_ptr[ get_id(opponent, i) ];
							if( c->ai_base_value > min_value ){
								min_value = c->ai_base_value;
								AI_pick = hand_index;
								id = get_id(opponent, i);
							}
							cards_array[hand_index] = instance->internal_card_id;
							hand_index++;
						}
					}
				}

				// pick a card
				int selected = AI_pick;
				int valid_choice = 1;
				retry:
				if( player == HUMAN ){
					selected = show_deck( player, cards_array, hand_index, "Pick a card", AI_pick != -1, str_Done );
					if( selected == -1 || is_basic_land_by_id(cards_data[cards_array[selected]].id) ){
						if( AI_pick != -1 ){
							goto retry;
						}
						else{
							valid_choice = 0;
						}
					}
					else{
						id = cards_data[cards_array[selected]].id;
					}
				}

				if( valid_choice && id > -1 ){
					lobotomy_effect(player, get_card_instance(player, card)->targets[0].player, id, -1, LOBOTOMY_MUST_FIND_ALL_COPIES);
				} else {
					shuffle(opponent);
				}
			} else {
				shuffle(opponent);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_lotus_petal(int player, int card, event_t event)
{
	/* CARD_ID_LOTUS_PETAL	1423
	Lotus Petal	|0
	Artifact
	|T, Sacrifice ~: Add one mana of any color. */

  // 0x4dd5d1
  return artifact_mana_all_one_color(player, card, event, 1, 1);
}

int card_mana_severance(int player, int card, event_t event){
	/* CARD_ID_MANA_SEVERANCE	3197
	Mana Severance	|1|U
	Sorcery
	Search your library for any number of land cards and exile them. Then shuffle your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = do_dialog(player, player, card, -1, -1, " Auto mode\n Manual mode", 0);
		if( choice == 0 ){
			int count = count_deck(player)-1;
			int *deck = deck_ptr[player];
			while( count > -1 ){
					if( cards_data[deck[count]].type & TYPE_LAND ){
						rfg_card_in_deck(player, count);
					}
					count--;
			}
		}
		else if( choice == 1 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to exile.");
				while( new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) > -1 ){
				}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_marble_titan(int player, int card, event_t event){
	/* CARD_ID_MARBLE_TITAN	3199
	Marble Titan	|3|W
	Creature - Giant 3/3
	Creatures with power 3 or greater don't untap during their controllers' untap steps. */

	if( event == EVENT_UNTAP && current_phase == PHASE_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
			get_power(affected_card_controller, affected_card) > 2 ){
			card_instance_t *instance= get_card_instance(affected_card_controller, affected_card);
			instance->untap_status &= ~3;
		}
	}

	return 0;
}

int card_meditate(int player, int card, event_t event)
{
	/* Meditate	|2|U
	* Instant
	* Draw four cards. You skip your next turn. */

	if (event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 4);
		skip_next_turn(player, card, player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int mindwhip_sliver_shared_ability(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( instance->targets[1].player > -1 ){
		int p = instance->targets[1].player;
		int c = instance->targets[1].card;

		leaves_play(p, c, event, 0, 0);

		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			add_status(player, card, STATUS_INVISIBLE_FX);
		}

		if( ! in_play(p, c) ){
			if( event == EVENT_CAN_ACTIVATE ){
				return 0;
			}

			if( event == EVENT_CLEANUP ){
				kill_card(player, card, KILL_EXILE);
			}
		}

		if( is_humiliated(p, c, AL_NM_NL_ACT) ){
			return 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td2;
		default_target_definition(player, card, &td2, 0);
		td2.zone = TARGET_ZONE_PLAYERS;

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( would_validate_arbitrary_target(&td2, instance->targets[2].player, instance->targets[2].card) ){
				discard(instance->targets[2].player, DISC_RANDOM, player);
			}
		}

		return shared_sliver_activated_ability(player, card, event, GAA_CAN_SORCERY_BE_PLAYED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_X(2), 0,
												&td2, "TARGET_PLAYER");
	}

	return 0;
}

int card_mindwhip_sliver(int player, int card, event_t event){
	/*
	  Mindwhip Sliver |2|B
	  Creature - Sliver 2/2, 2B (3)
	  All Slivers have "{2}, Sacrifice this permanent: Target player discards a card at random. Activate this ability only any time you could cast a sorcery."
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &mindwhip_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		int fake = add_card_to_hand(1-player, get_card_instance(player, card)->internal_card_id);
		legacy = create_legacy_activate(1-player, fake, &mindwhip_sliver_shared_ability);
		instance = get_card_instance(1-player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		obliterate_card(1-player, fake);
	}
	return slivercycling(player, card, event);
}

int card_minion_of_the_wastes(int player, int card, event_t event){
	/* Minion of the Wastes	|3|B|B|B
	 * Creature - Minion 100/100
	 * Trample
	 * As ~ enters the battlefield, pay any amount of life.
	 * ~'s power and toughness are each equal to the life paid as it entered the battlefield. */

	if (card == -1){
		return 0;	// no life was paid if this isn't on the bf
	}

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int to_pay = life[player];
		if( player == AI ){
			to_pay = life[player]-7;
		}

		int amount = choose_a_number(player, "Pay how much life?", to_pay);
		if( amount > life[player] ){
			amount = life[player]-1;
		}
		if( amount < 0 ){
			amount = 0;
		}
		lose_life(player, amount);
		instance->targets[1].player = amount;
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		set_characteristic_pt(instance->targets[1].player);
	}

	return 0;
}

int card_mirris_guile(int player, int card, event_t event){
	/* CARD_ID_MIRRIS_GUILE	3204
	Mirri's Guile	|G
	Enchantment
	At the beginning of your upkeep, you may look at the top three cards of your library, then put them back in any order. */

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		rearrange_top_x(player, player, 3);
	}

	return global_enchantment(player, card, event);
}

int mnemonic_sliver_shared_ability(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( instance->targets[1].player > -1 ){
		int p = instance->targets[1].player;
		int c = instance->targets[1].card;

		leaves_play(p, c, event, 0, 0);

		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			add_status(player, card, STATUS_INVISIBLE_FX);
		}

		if( ! in_play(p, c) ){
			if( event == EVENT_CAN_ACTIVATE ){
				return 0;
			}

			if( event == EVENT_CLEANUP ){
				kill_card(player, card, KILL_EXILE);
			}
		}

		if( is_humiliated(p, c, AL_NM_NL_ACT) ){
			return 0;
		}

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		if( event == EVENT_CAN_ACTIVATE && in_play(p, c) ){
			int pp = player;
			int cc;
			for(cc=0; cc < active_cards_count[pp]; cc++){
				if( in_play(pp, cc) && is_what(pp, cc, TYPE_PERMANENT) && has_subtype(pp, cc, SUBTYPE_SLIVER) ){
					if( generic_activated_ability(pp, cc, event, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL) ){
						return 1;
					}
				}
			}
		}

		if( event == EVENT_ACTIVATE ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_PERMANENT, "Select a Sliver to sacrifice.");
			test.subtype = SUBTYPE_SLIVER;
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac){
				cancel = 1;
				return 0;
			}
			if( charge_mana_for_activated_ability(BYTE2(sac), BYTE3(sac), MANACOST_X(2)) ){
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			}
			else{
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			draw_cards(player, 1);
		}
	}

	return 0;
}

int card_mnemonic_sliver(int player, int card, event_t event){
	/*
	  Mnemonic Sliver |2|U
	  Creature - Sliver 2/2
	  All Slivers have "{2}, Sacrifice this permanent: Draw a card."
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &mnemonic_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		int fake = add_card_to_hand(1-player, get_card_instance(player, card)->internal_card_id);
		legacy = create_legacy_activate(1-player, fake, &mnemonic_sliver_shared_ability);
		instance = get_card_instance(1-player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
		obliterate_card(1-player, fake);
	}
	return slivercycling(player, card, event);
}

int card_mogg_conscripts(int player, int card, event_t event){
	/* CARD_ID_MOGG_CONSCRIPTS	3207
	Mogg Conscripts	|R
	Creature - Goblin 2/2
	~ can't attack unless you've cast a creature spell this turn. */

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && get_stormcreature_count(player) < 1 &&
		! is_humiliated(player, card, AL_STATIC) )
	{
		event_result = 1;
	}

	return 0;
}

int card_mogg_fanatic(int player, int card, event_t event){
	/* Mogg Fanatic	|R	0x200cd11
	 * Creature - Goblin 1/1
	 * Sacrifice ~: It deals 1 damage to any target. */
	/* Triskelavite	""(token)	0x200cd11
	 * Artifact Creature - Triskelavite 1/1
	 * Flying
	 * Sacrifice this creature: This creature deals 1 damage to any target. */
	// Used externally
	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
		damage_target0(player, card, 1);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ANY");
}

int card_mogg_raider(int player, int card, event_t event){
	/* CARD_ID_MOGG_RAIDER	3209
	Mogg Raider	|R
	Creature - Goblin 1/1
	Sacrifice a Goblin: Target creature gets +1/+1 until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player && card_mogg_raider(player, card, EVENT_CAN_ACTIVATE) ){
		int times = has_mana(player, COLOR_ANY, 0);
		times = MIN(times, count_subtype(player, TYPE_CREATURE, SUBTYPE_GOBLIN));
		check_abilities_power += times;
		check_abilities_toughness += times;
    }
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Goblin to sacrifice.");
	test.subtype = SUBTYPE_GOBLIN;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 1);
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE",
															0, &test, 0);
}

int card_mongrel_pack(int player, int card, event_t event){
	/* Mongrel Pack	|3|G
	 * Creature - Hound 4/1
	 * When ~ dies during combat, put four 1/1 |Sgreen Hound creature tokens onto the battlefield. */

	if (current_phase > PHASE_MAIN1 && current_phase < PHASE_MAIN2 && this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DOG, &token);
		token.qty = 4;
		token.pow = 1;
		token.tou = 1;
		token.color_forced = COLOR_TEST_GREEN;
		generate_token(&token);
	}

	return 0;
}

int card_mounted_archers(int player, int card, event_t event)
{
	/* CARD_ID_MOUNTED_ARCHERS	3212
	Mounted Archers	|3|W
	Creature - Human Soldier Archer 2/3
	Reach (This creature can block creatures with flying.)
	|W: ~ can block an additional creature this turn. */

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		card_instance_t* instance = get_card_instance(player, card);
		can_block_additional_until_eot(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 1);
	}

  return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_W(1), 0, NULL, NULL);
}

int card_muscle_sliver(int player, int card, event_t event){
	/* CARD_ID_MUSCLE_SLIVER	1377
	Muscle Sliver	|1|G
	Creature - Sliver 1/1
	All Sliver creatures get +1/+1. */

	boost_creature_type(player, card, event, SUBTYPE_SLIVER, 1, 1, 0, BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_natures_revolt(int player, int card, event_t event){
	/* CARD_ID_NATURES_REVOLT	3214
	Nature's Revolt	|3|G|G
	Enchantment
	All lands are 2/2 creatures that are still lands. */

	if( event == EVENT_CHANGE_TYPE ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);

		global_type_change(player, card, event, ANYBODY, TYPE_CREATURE, &this_test, 2, 2, 0, 0, 0);
	}

	return global_enchantment(player, card, event);
}

int card_orims_prayer(int player, int card, event_t event)
{
  /* Orim's Prayer	|1|W|W
   * Enchantment
   * Whenever one or more creatures attack you, you gain 1 life for each attacking creature. */

	store_attackers(player, card, event, DAT_ATTACKS_PLAYER, 1-player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
		gain_life(player, get_card_instance(player, card)->info_slot);

  return global_enchantment(player, card, event);
}

int card_orim_samite_healer(int player, int card, event_t event){
	/* Orim, Samite Healer	|1|W|W	0x20034dc
	 * Legendary Creature - Human Cleric 1/3
	 * |T: Prevent the next 3 damage that would be dealt to any target this turn. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.extra = damage_card;

	card_instance_t *instance = get_card_instance(player, card);

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, 3);
		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST0, 0,
									&td, "TARGET_DAMAGE");
}

int card_overrun(int player, int card, event_t event){
	/* CARD_ID_OVERRUN	3222
	Overrun	|2|G|G|G
	Sorcery
	Creatures you control get +3/+3 and gain trample until end of turn. */

	if(event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 3, 3, KEYWORD_TRAMPLE, 0);
		kill_card(player, card, KILL_DESTROY );
	}

	return basic_spell(player, card, event);
}

int card_patchwork_gnomes(int player, int card, event_t event){
  /* Patchwork Gnomes	|3
   * Artifact Creature - Gnome 2/1
   * Discard a card: Regenerate this creature. (The next time this creature would be destroyed this turn, instead tap it, remove it from combat, and heal all damage on it.) */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(player, instance->parent_card) ){
			regenerate_or_shield(player, card, player, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD | regeneration_mode(), MANACOST0, 0, NULL, NULL);
}

int card_pearl_medallion(int player, int card, event_t event){
	/* CARD_ID_PEARL_MEDALLION	3225
	Pearl Medallion	|2
	Artifact
	|SWhite spells you cast cost |1 less to cast. */

	return tempest_medallion(player, card, event, get_sleighted_color_test(player, card, COLOR_TEST_WHITE));
}

int card_pegasus_refuge(int player, int card, event_t event){
	/* Pegasus Refuge	|3|W
	 * Enchantment
	 * |2, Discard a card: Put a 1/1 |Swhite Pegasus creature token with flying onto the battlefield. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_PEGASUS, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_X(2), 0, NULL, NULL);
}

int card_perish(int player, int card, event_t event){
	/* CARD_ID_PERISH	3227
	Perish	|2|B
	Sorcery
	Destroy all |Sgreen creatures. They can't be regenerated. */

	if(event == EVENT_RESOLVE_SPELL){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_BURY);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_precognition(int player, int card, event_t event){
	/* CARD_ID_PRECOGNITION	3232
	Precognition	|4|U
	Enchantment
	At the beginning of your upkeep, you may look at the top card of target opponent's library. If you do, you may put that card on the bottom of that player's library.*/

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		if( would_validate_arbitrary_target(&td, 1-player, -1) ){
			int *deck = deck_ptr[1-player];
			if( deck[0] != -1 ){
				int selected = -1;
				if( player == HUMAN ){
					selected = show_deck( player, deck, 1, "Choose a card to put on the bottom", 0, str_Done );
				}
				else{
					 selected = 0;
				}
				if( selected != -1 ){
					put_top_card_of_deck_to_bottom(1-player);
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_propaganda(int player, int card, event_t event){
	/* CARD_ID_PROPAGANDA	3233
	Propaganda	|2|U
	Enchantment
	Creatures can't attack you unless their controller pays |2 for each creature they control that's attacking you. */

	tax_attack(player, card, event);
	return global_enchantment(player, card, event);
}

int card_puppet_strings(int player, int card, event_t event){
	/* CARD_ID_PUPPET_STRINGS	3234
	Puppet Strings	|3
	Artifact
	|2, |T: You may tap or untap target creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			ai_modifier_twiddle(player, card, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			twiddle(player, card, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
}

int card_rathi_dragon(int player, int card, event_t event){
	/* CARD_ID_RATHI_DRAGON	3237
	Rathi Dragon	|2|R|R
	Creature - Dragon 5/5
	Flying (This creature can't be blocked except by creatures with flying or reach.)
	When ~ enters the battlefield, sacrifice it unless you sacrifice two |H1Mountains. */

	if( player == AI && event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( count_subtype(player, TYPE_LAND, SUBTYPE_MOUNTAIN) < 2 ){
			ai_modifier-=500;
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a Mountain to sacrifice.");
		test.subtype = SUBTYPE_MOUNTAIN;
		int sac[2] = {0, 0};
		int i;
		for(i=0; i<2; i++){
			sac[i] = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac[i]){
				break;
			}
		}
		if( !sac[0] || ! sac[1] ){
			for(i=0; i<2; i++){
				if( sac[i] ){
					state_untargettable(BYTE2(sac[i]), BYTE3(sac[i]), 0);
				}
			}
			kill_card(player, card, KILL_SACRIFICE);
		}
		else{
			for(i=0; i<2; i++){
				kill_card(BYTE2(sac[i]), BYTE3(sac[i]), KILL_SACRIFICE);
			}
		}
	}

	return 0;
}

int card_reanimate(int player, int card, event_t event){
	/* CARD_ID_REANIMATE	3240
	Reanimate	|B
	Sorcery
	Put target creature card from a graveyard onto the battlefield under your control. You lose life equal to its converted mana cost. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
	this_test.ai_selection_mode = AI_MAX_CMC;
	

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 ){
			card_instance_t *instance = get_card_instance(player, card);
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 0);
      if (selected >= 0) {
        int iid = get_grave(instance->targets[0].player)[selected];
        ai_modifier += cards_ptr[cards_data[iid].id]->ai_base_value;
      }
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if( selected != -1 ){
			int zombo = reanimate_permanent(player, card, instance->targets[0].player, selected, REANIMATE_DEFAULT);
			lose_life(player, get_cmc(player, zombo));
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);
}

int card_reckless_spite(int player, int card, event_t event){
	/* CARD_ID_RECKLESS_SPITE	3242
	Reckless Spite	|1|B|B
	Instant
	Destroy two target non|Sblack creatures. You lose 5 life. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		int resolved = 0;
		int i;
		for(i=0; i<2; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
				resolved++;
			}
		}
		if( resolved > 0 ){
			lose_life(player, 5);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
						get_sleighted_color_text(player, card, "Select target non%s creature.", COLOR_BLACK), 2, NULL);
}

int card_recycle(int player, int card, event_t event){
	/* CARD_ID_RECYCLE	3243
	Recycle	|4|G|G
	Enchantment
	Skip your draw step.
	Whenever you play a card, draw a card.
	Your maximum hand size is two. */

	if( ! is_humiliated(player, card, AL_STATIC) ){
		skip_your_draw_step(player, event);

		if( current_turn == player && event == EVENT_MAX_HAND_SIZE){
		   event_result = 2;
		}
	}
	if( ! is_humiliated(player, card, AL_TRIG) ){
		if(trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == trigger_cause_controller
		   && player == reason_for_trigger_controller ){
		   if(event == EVENT_TRIGGER){
			  event_result |= RESOLVE_TRIGGER_MANDATORY;
		   }
		   else if(event == EVENT_RESOLVE_TRIGGER){
				   draw_a_card(player);
		   }
		}
	}

	return global_enchantment(player, card, event);
}

int card_reflecting_pool(int player, int card, event_t event){
	/* CARD_ID_REFLECTING_POOL	3244
	Reflecting Pool	""
	Land
	|T: Add one mana of any type that a land you control could produce. */

	if( event == EVENT_RESOLVE_SPELL ){
		int colors = get_color_of_mana_produced_by_id(get_id(player, card), COLOR_TEST_ANY_COLORED, player);
		if (colors < 0){
			colors = 0;
		}
		play_land_sound_effect_force_color(player, card, colors);
		return 0;	// so mana_producer() doesn't play the colorless sound
	}

	return mana_producer(player, card, event);
}

int card_repentance(int player, int card, event_t event){
	/* CARD_ID_REPENTANCE	3246
	Repentance	|2|W
	Sorcery
	Target creature deals damage to itself equal to its power. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card,
							get_power(instance->targets[0].player, instance->targets[0].card),
							instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_respite(int player, int card, event_t event){
	/* CARD_ID_RESPITE	3247
	Respite	|1|G
	Instant
	Prevent all combat damage that would be dealt this turn. You gain 1 life for each attacking creature. */

	if( event == EVENT_RESOLVE_SPELL ){
		gain_life(player, count_attackers(current_turn));
		fog_effect(player, card);
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return card_fog(player, card, event);
}

int card_rolling_thunder(int player, int card, event_t event){
	/* Rolling Thunder	|X|R|R	0x2003504
	 * Sorcery
	 * ~ deals X damage divided as you choose among any number of targets. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 3;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( (played_for_free(player, card) || is_token(player, card)) && ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			return 0;
		}
		instance->number_of_targets = 0;
		int trgs = 0;
		while( 1 ){
				if( check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
					if( trgs >= instance->info_slot ){
						break;
					}
				}
				else{
					if( ! has_mana(player, COLOR_COLORLESS, trgs+1) ){
						break;
					}
				}
				if( new_pick_target(&td, "TARGET_ANY", trgs, 0) ){
					if( instance->targets[trgs].card != -1 ){
						add_state(instance->targets[trgs].player, instance->targets[trgs].card, STATE_TARGETTED);
					}
					trgs++;
				}
				else{
					break;
				}
		}
		if( ! trgs ){
			// X may be zero, with no targets to divide damage among.
			instance->info_slot = 0;
			return 0;
		}
		int i;
		for(i=0; i<trgs; i++){
			if( instance->targets[i].card != -1 ){
				remove_state(instance->targets[i].player, instance->targets[i].card, STATE_TARGETTED);
			}
		}
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			charge_mana(player, COLOR_COLORLESS, trgs);
			if( spell_fizzled != 1 ){
				instance->info_slot = trgs;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		divide_damage(player, card, &td);
		kill_card(player, card, KILL_DESTROY);
	}

   return 0;
}

int card_root_maze(int player, int card, event_t event){

	/* Root Maze	|G
	 * Enchantment
	 * Artifacts and lands enter the battlefield tapped. */

	permanents_enters_battlefield_tapped(player, card, event, ANYBODY, TYPE_ARTIFACT | TYPE_LAND, NULL);

	return global_enchantment(player, card, event);
}

int card_ruby_medallion(int player, int card, event_t event){
	/* CARD_ID_RUBY_MEDALLION	3256
	Ruby Medallion	|2
	Artifact
	|SRed spells you cast cost |1 less to cast. */

	return tempest_medallion(player, card, event, get_sleighted_color_test(player, card, COLOR_TEST_RED));
}

int card_sacred_guide(int player, int card, event_t event){
	/* CARD_ID_SACRED_GUIDE	3257
	Sacred Guide	|W
	Creature - Human Cleric 1/1
	|1|W, Sacrifice ~: Reveal cards from the top of your library until you reveal a |Swhite card. Put that card into your hand and exile all other cards revealed this way.*/

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

		reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_ADD_TEST_TO_HAND | RCUYRT_EXILE_REST);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_XW(1, 1), 0, NULL, NULL);
}

static int sadistic_glee_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SADISTIC_GLEE ){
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
			}
			count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *eff = get_card_instance(player, card);
		card_instance_t *ench = get_card_instance(eff->targets[0].player, eff->targets[0].card);

		int p = ench->damage_target_player;
		int c = ench->damage_target_card;

		if( p > -1 && c > -1 && in_play(p, c) ){
			int amount = BYTE0(result);
			for(;amount>0;amount--)
				add_1_1_counters(player, card, p, c, 1);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_sadistic_glee(int player, int card, event_t event){
	/* CARD_ID_SADISTIC_GLEE	3258
	Sadistic Glee	|B
	Enchantment - Aura
	Enchant creature
	Whenever a creature dies, put a +1/+1 counter on enchanted creature. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == sadistic_glee_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &sadistic_glee_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( ! is_humiliated(player, card, AL_TRIG) && get_card_instance(player, card)->damage_target_player > -1 ){
		if( event == EVENT_GRAVEYARD_FROM_PLAY ){
			count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, 0);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_1_1_counters(player, card, instance->damage_target_player, instance->damage_target_card, 1);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return vanilla_aura(player, card, event, player);
}

int card_safeguard(int player, int card, event_t event){
	/* CARD_ID_SAFEGUARD	3259
	Safeguard	|3|W|W
	Enchantment
	|2|W: Prevent all combat damage that would be dealt by target creature this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			negate_combat_damage_this_turn(instance->parent_controller, instance->parent_card,
											instance->targets[0].player, instance->targets[0].card, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(2, 1), 0, &td, "TARGET_CREATURE");
}


int card_sapphire_medallion(int player, int card, event_t event){
	/* CARD_ID_SAPPHIRE_MEDALLION	3261
	Sapphire Medallion	|2
	Artifact
	|SBlue spells you cast cost |1 less to cast. */

	return tempest_medallion(player, card, event, get_sleighted_color_test(player, card, COLOR_TEST_BLUE));
}

int card_scalding_tongs(int player, int card, event_t event){
	/* Scalding Tongs	|2	0x2003531
	 * Artifact
	 * At the beginning of your upkeep, if you have three or fewer cards in hand, ~ deals 1 damage to target opponent or planeswalker. */
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && hand_count[player] <= 3 ){
		target_definition_t td_opw;
		opponent_or_pw_target_definition(player, card, &td_opw);
		td_opw.allow_cancel = 0;
		if (can_target(&td_opw) && pick_target(&td_opw, "TARGET_OPPONENT_OR_PLANESWALKER")){
			damage_target0(player, card, 1);
			get_card_instance(player, card)->number_of_targets = 0;
		}
	}

	return 0;
}

int card_sarcomancy (int player, int card, event_t event){
	/* Sarcomancy	|B
	 * Enchantment
	 * When ~ enters the battlefield, put a 2/2 |Sblack Zombie creature token onto the battlefield.
	 * At the beginning of your upkeep, if there are no Zombies on the battlefield, ~ deals 1 damage to you. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_ZOMBIE);
	}

	if( trigger_condition == TRIGGER_UPKEEP && !count_subtype(ANYBODY, TYPE_PERMANENT, SUBTYPE_ZOMBIE) ){
		upkeep_trigger_ability(player, card, event, player);
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( ! count_subtype(ANYBODY, TYPE_PERMANENT, SUBTYPE_ZOMBIE) ){
			damage_player(player, 1, player, card);
		}
	}

	return global_enchantment(player, card, event);
}

int card_scorched_earth(int player, int card, event_t event){
	/* CARD_ID_SCORCHED_EARTH	3265
	Scorched Earth	|X|R
	Sorcery
	As an additional cost to cast this spell, discard X land cards.
	Destroy X target lands. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND );
	td.allow_cancel = 2; // Done, including X = 0

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to discard.");
	this_test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(player, card, SF2_X_SPELL);
		instance->number_of_targets = 0;
		if( (played_for_free(player, card) || is_token(player, card)) && ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			return 0;
		}
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test);
		}
		int trgs = 0;
		while( trgs < instance->info_slot && trgs < 19 && can_target(&td) ){
				if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) && ! has_mana(player, COLOR_COLORLESS, trgs+1) ){
					break;
				}
				if( new_pick_target(&td, "TARGET_LAND", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = instance->number_of_targets;
			if( !instance->number_of_targets ){
				return 0;
			}
			int original_hand[2][hand_count[player]];
			int ohc = 0;
			for(i=0; i<active_cards_count[player]; i++){
				if( in_hand(player, i) ){
					original_hand[0][ohc] = get_original_internal_card_id(player, i);
					original_hand[1][ohc] = i;
					ohc++;
				}
			}
			int to_discard[hand_count[player]];
			int tdc = 0;
			while( tdc < instance->number_of_targets ){
					int selected = select_card_from_zone(player, player, original_hand[0], ohc, 0, AI_MIN_VALUE, -1, &this_test);
					if( selected != -1 ){
						to_discard[tdc] = original_hand[1][selected];
						tdc++;
						for(i=selected; i+1<ohc; i++){
							original_hand[0][i] = original_hand[0][i+1];
							original_hand[1][i] = original_hand[1][i+1];
						}
						ohc--;
					}
					else{
						break;
					}
			}
			if( tdc < instance->number_of_targets ){
				spell_fizzled = 1;
				return 0;
			}
			charge_mana(player, COLOR_COLORLESS, instance->number_of_targets);
			if( spell_fizzled != 1 ){
				for(i=0; i<instance->number_of_targets; i++){
					discard_card(player, to_discard[i]);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_scroll_rack(int player, int card, event_t event){
	/* CARD_ID_SCROLL_RACK	3268
	Scroll Rack	|2
	Artifact
	|1, |T: Exile any number of cards from your hand face down. Put that many cards from the top of your library into your hand.
	Then look at the exiled cards and put them on top of your library in any order. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		char msg[100] = "Select a card to put on top.";
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, msg);

		int my_hand[150];
		int mhc = 0;
		while( hand_count[player] > 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected != -1 ){
					card_instance_t *this = get_card_instance( player, selected );
					my_hand[mhc] = this->internal_card_id;
					mhc++;
					obliterate_card(player, selected);
				}
				else{
					break;
				}
		}
		if( mhc > 0 ){
			// Moving cards directly into hand does not trigger draw effects.
			for( int n = 0; n < mhc && deck_ptr[player][0] != -1; ++n ){
				if( add_card_to_hand(player, deck_ptr[player][0]) < 0 ) break;
				remove_card_from_deck(player, 0);
			}
			int i;
			for(i = 0; i < mhc; i++){
				int card_added = add_card_to_hand(player, my_hand[i]);
				put_on_top_of_deck(player, card_added);
			}
			rearrange_top_x(player, player, mhc);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
}

int card_searing_touch(int player, int card, event_t event){
	/* Searing Touch	|R	0x200a0c0
	 * Instant
	 * Buyback |4
	 * ~ deals 1 damage to any target. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(4));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_seeker_of_skybreak(int player, int card, event_t event){
	/* CARD_ID_SEEKER_OF_SKYBREAK	3269
	Seeker of Skybreak	|1|G
	Creature - Elf 2/1
	|T: Untap target creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			ai_mod_for_untap_effects(player, card, 0, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_selenia_dark_angel(int player, int card, event_t event){
	/* CARD_ID_SELENIA_DARK_ANGEL	3271
	Selenia, Dark Angel	|3|W|B
	Legendary Creature - Angel 3/3
	Flying
	Pay 2 life: Return ~ to its owner's hand. */

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(instance->parent_controller, instance->parent_card) ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST0, 2, NULL, NULL);
}

int card_serene_offering(int player, int card, event_t event){
	/* CARD_ID_SERENE_OFFERING	3272
	Serene Offering	|1|W
	Instant
	Destroy target enchantment. You gain life equal to its converted mana cost. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = get_cmc(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			gain_life(player, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ENCHANTMENT", 1, NULL);
}

int card_shadow_rift(int player, int card, event_t event){
	/* Shadow Rift	|U
	 * Instant
	 * Target creature gains shadow until end of turn.
	 * Draw a card. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = ANYBODY;
	return vanilla_pump(player, card, event, &td, 0, 0, VANILLA_PUMP_DRAW_A_CARD, SP_KEYWORD_SHADOW);
}

int card_shocker(int player, int card, event_t event){
	/*CARD_ID_SHOCKER	3277
	Shocker	|1|R
	Creature - Insect 1/1
	Whenever ~ deals damage to a player, that player discards all the cards in his or her hand, then draws that many cards.*/

	int result = whenever_i_deal_damage_to_a_player(player, card, event, 0);
	if( result ){
		int times_damaged[2] = {BYTE0(result), BYTE1(result)};
		APNAP(p,{
					while( times_damaged[p] ){
							int amount = hand_count[p];
							new_discard_all(p, player);
							draw_cards(p, amount);
							times_damaged[p]--;
					}
				}
		);
	}

	return 0;
}

int card_skyshroud_ranger(int player, int card, event_t event){
	/* CARD_ID_SKYSHROUD_RANGER	3282
	Skyshroud Ranger	|G
	Creature - Elf 1/1
	|T: You may put a land card from your hand onto the battlefield. Activate this ability only any time you could cast a sorcery. */

	if (event == EVENT_RESOLVE_ACTIVATION){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a land to put into play.");
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(0), 0, NULL, NULL);
}

int card_skyshroud_elves(int player, int card, event_t event){
	/* CARD_ID_SKYSHROUD_ELF	3280
	Skyshroud Elf	|1|G
	Creature - Elf Druid 1/1
	|T: Add |G.
	|1: Add |R or |W. */

	if (event == EVENT_COUNT_MANA){
		if (affect_me(player, card) && can_produce_mana(player, card)){
			if( CAN_TAP_FOR_MANA(player, card) ){
				declare_mana_available(player, COLOR_GREEN, 1);
			}
			int amount = has_mana(player, COLOR_ANY, 1);
			if( amount > 0 ){
				declare_mana_available(player, COLOR_COLORLESS, -amount);
				declare_mana_available_hex(player, COLOR_TEST_WHITE | COLOR_TEST_RED, amount);
			}
		}
	} else if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE){
		if (!can_produce_mana(player, card)){
			return 0;
		}

		int can_produce_g = !is_tapped(player, card) && !is_sick(player, card);

		card_instance_t *instance = get_card_instance(player, card);
		int can_produce_rw = has_mana(player, COLOR_ANY, 1);

		if (event == EVENT_CAN_ACTIVATE){
			return can_produce_g || can_produce_rw;
		}

		int choice;
		if (can_produce_rw){
			choice = COLOR_TEST_RED|COLOR_TEST_WHITE;
			if (can_produce_g){
				choice = COLOR_TEST_RED|COLOR_TEST_WHITE|COLOR_TEST_GREEN;
			}
			choice = choose_mana_all_one_color(player, choice, 1, "What kind of mana?", COLOR_TEST_COLORLESS);
			if (choice == -1){
				cancel = 1;
				return 0;
			}
		} else {
				choice = COLOR_GREEN;
		}

		if (choice == COLOR_GREEN){
			produce_mana_tapped(player, card, COLOR_GREEN, 1);
		} else {
			instance->info_slot = 1;
			charge_mana(player, COLOR_COLORLESS, 1);
			instance->info_slot = 0;
			if (cancel == 1){
				return 0;
			}
			produce_mana(player, choice, 1);
			tapped_for_mana_color = -2;
		}
	}
	return 0;
}

int card_skyshroud_vampire(int player, int card, event_t event){
	/* CARD_ID_SKYSHROUD_VAMPIRE	3284
	Skyshroud Vampire	|3|B|B
	Creature - Vampire 3/3
	Flying
	Discard a creature card: ~ gets +2/+2 until end of turn. */

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.zone = TARGET_ZONE_HAND;
		return generic_shade_amt_can_pump(player, card, 2, 0, MANACOST0,
										check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test));
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
	this_test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL) ){
			return check_battlefield_for_special_card(player, card, player, 0, &this_test);
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected != -1 ){
				discard_card(player, selected);
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 2, 2);
	}


	return 0;
}

int card_soltari_crusader(int player, int card, event_t event){
	/* CARD_ID_SOLTARI_CRUSADER	3285
	Soltari Crusader	|2|W
	Creature - Soltari Knight 2/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	|1|W: ~ gets +1/+0 until end of turn. */

	shadow(player, card, event);

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		return generic_shade(player, card, event, 0, MANACOST_XW(1, 1), 1, 0, 0, 0);
	}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XW(1, 1), 1, 0);
}

int card_soltari_emissary(int player, int card, event_t event){
	/* CARD_ID_SOLTARI_EMISSARY	3286
	Soltari Emissary	|1|W
	Creature - Soltari Soldier 2/1
	|W: ~ gains shadow until end of turn. (It can block or be blocked by only creatures with shadow.) */

	return generic_shade(player, card, event, 0, MANACOST_W(1), 0, 0, 0, SP_KEYWORD_SHADOW);
}

int soltari_guerrillas_effect(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	card_instance_t* damage = combat_damage_being_prevented(event);
	if( damage && instance->targets[1].player > -1 &&
		damage->damage_source_player == instance->damage_target_player && damage->damage_source_card == instance->damage_target_card &&
		damage->damage_target_card == -1 && !check_special_flags(damage->damage_source_player, damage->damage_source_card, SF_ATTACKING_PWALKER) &&
		damage->damage_target_player != player &&
		in_play(instance->targets[0].player, instance->targets[0].card)
	  ){
		int dam = damage->info_slot;
		damage->info_slot = 0;
		damage_creature(instance->targets[1].player, instance->targets[1].card, dam, instance->damage_target_player, instance->damage_target_card);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_soltari_guerrillas(int player, int card, event_t event){
	/* CARD_ID_SOLTARI_GUERRILLAS	3288
	Soltari Guerrillas	|2|W|R
	Creature - Soltari Soldier 3/2
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	|0: The next time ~ would deal combat damage to an opponent this turn, it deals that damage to target creature instead. */

	shadow(player, card, event);

	if( ! IS_GAA_EVENT(event) || is_humiliated(player, card, AL_NM_NL_ACT) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( is_attacking(player, card) && is_unblocked(player, card) && current_phase == PHASE_AFTER_BLOCKING && instance->info_slot != 66 ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		}
	}

	if( event == EVENT_ACTIVATE){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = 66;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &soltari_guerrillas_effect,
													instance->parent_controller, instance->parent_card);
		card_instance_t *leg = get_card_instance(player, legacy);
		leg->targets[1] = instance->targets[0];
		leg->number_of_targets = 2;
	}

	if( event == EVENT_CLEANUP ){
		instance->info_slot = 0;
	}

	return 0;
}

int card_soltari_lancer(int player, int card, event_t event){
	/* CARD_ID_SOLTARI_LANCER	3289
	Soltari Lancer	|2|W
	Creature - Soltari Knight 2/2
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	~ has first strike as long as it's attacking. */

	shadow(player, card, event);
	if( event == EVENT_ABILITIES && affect_me(player, card) && is_attacking(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result |= KEYWORD_FIRST_STRIKE;
	}
	return 0;
}

int card_soltari_trooper(int player, int card, event_t event)
{
	/* Soltari Trooper	|1|W
	 * Creature - Soltari Soldier 1/1
	 * Shadow
	 * Whenever ~ attacks, it gets +1/+1 until end of turn. */

	shadow(player, card, event);

	return when_attacks_pump_self(player, card, event, 1,1);
}

int card_spike_drone(int player, int card, event_t event){
	/* CARD_ID_SPIKE_DRONE	3294
	Spike Drone	|G
	Creature - Spike Drone 0/0
	~ enters the battlefield with a +1/+1 counter on it.
	|2, Remove a +1/+1 counter from ~: Put a +1/+1 counter on target creature. */

	return generic_spike(player, card, event, 1);
}

int card_spirit_mirror(int player, int card, event_t event){
	/* Spirit Mirror	|2|W|W
	 * Enchantment
	 * At the beginning of your upkeep, if there are no Reflection tokens on the battlefield, put a 2/2 |Swhite Reflection creature token onto the battlefield.
	 * |0: Destroy target Reflection. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.type_flag = F1_IS_TOKEN;
		this_test.subtype = SUBTYPE_REFLECTION;

		if( ! check_battlefield_for_special_card(player, card, ANYBODY, 0, &this_test) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_REFLECTION, &token);
			token.pow = token.tou = 2;
			token.color_forced = COLOR_TEST_WHITE;
			generate_token(&token);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.required_subtype = SUBTYPE_REFLECTION;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0,
									&td, "Select target Reflection.");
}

int card_starke_of_rath(int player, int card, event_t event)
{
  /* Starke of Rath	|1|R|R
   * Legendary Creature - Human Rogue 2/2
   * |T: Destroy target artifact or creature. That permanent's controller gains control of ~. */

  check_legend_rule(player, card, event);

  if (!IS_GAA_EVENT(event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE);

  if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int pp = instance->parent_controller, pc = instance->parent_card;

	  kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

	  if (pp != instance->targets[0].player)
		give_control_of_self(pp, pc);
	}

  return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td, "PUTREFY");	// Select target artifact or creature
}

static const char* can_be_untapped(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
	if( ! check_special_flags2(player, card, SF2_COULD_NOT_UNTAP) ){
		return NULL;
	}
	return "this permanent couldn't be untapped";
}

int card_static_orb(int player, int card, event_t event){
  /* Static Orb	|3
   * Artifact
   * As long as this artifact is untapped, players can't untap more than two permanents during their untap steps. */

	// Used externally
	card_instance_t *instance = get_card_instance(player, card);

	if( ! is_tapped(player, card) && current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
		// This block avoid that multiple Static Orbs allow to untap more than 2 permanentes per untap
		int i;
		for(i=0; i<2; i++){
			int count = active_cards_count[i]-1;
			while( count > -1 ){
					if( in_play(i, count) && get_id(i, count) == get_id(player, card) && !(i == player && count == card) ){
						get_card_instance(i, count)->info_slot = 2;
					}
					count--;
			}
		}

		if( instance->info_slot == 0 ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.illegal_type = TYPE_ENCHANTMENT | TARGET_TYPE_PLANESWALKER;
			td.allowed_controller = current_turn;
			td.preferred_controller = current_turn;
			td.required_state = TARGET_STATE_TAPPED;
			td.who_chooses = current_turn;
			td.illegal_abilities = 0;
			td.allow_cancel = 0;
			td.extra = target_predicate_extra(can_be_untapped);
			td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
			while( instance->info_slot < 2 && can_target(&td) ){
					if( select_target(player, card, &td, "Select a permanent to untap", &(instance->targets[0])) ){
						instance->number_of_targets = 1;
						untap_card(instance->targets[0].player, instance->targets[0].card);
						instance->info_slot++;
					}
			}
		}

		get_card_instance(affected_card_controller, affected_card)->untap_status &= ~3;
	}

	if( event == EVENT_CLEANUP ){
		instance->info_slot = 0;
	}

	return 0;
}

int card_staunch_defenders(int player, int card, event_t event){
	/* CARD_ID_STAUNCH_DEFENDERS	1161
	Staunch Defenders	|3|W|W
	Creature - Human Soldier 3/4
	When ~ enters the battlefield, you gain 4 life. */
	// original code : 0x413EE0

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 4);
	}

	return 0;
}

int card_storm_front(int player, int card, event_t event){
	/* CARD_ID_STORM_FRONT	3305
	Storm Front	|G
	Enchantment
	|G|G: Tap target creature with flying. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_G(2), 0,
									&td, "Select target creature with flying.");
}

int card_talon_sliver(int player, int card, event_t event){
	/* CARD_ID_TALON_SLIVER	1389
	Talon Sliver	|1|W
	Creature - Sliver 1/1
	All Sliver creatures have first strike. */

	boost_creature_type(player, card, event, SUBTYPE_SLIVER, 0, 0, KEYWORD_FIRST_STRIKE, BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_thalakos_seer(int player, int card, event_t event){
	/* CARD_ID_THALAKOS_SEER	3312
	Thalakos Seer	|U|U
	Creature - Thalakos Wizard 1/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	When ~ leaves the battlefield, draw a card. */

	shadow(player, card, event);
	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		draw_cards(player, 1);
	}
	return 0;
}

int card_thumbscrew(int player, int card, event_t event){
	/* Thumbscrews	|2	0x2003572
	 * Artifact
	 * At the beginning of your upkeep, if you have five or more cards in hand, ~ deals 1 damage to target opponent or planeswalker. */
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && hand_count[player] >= 5 ){
		target_definition_t td_opw;
		opponent_or_pw_target_definition(player, card, &td_opw);
		td_opw.allow_cancel = 0;
		if (can_target(&td_opw) && pick_target(&td_opw, "TARGET_OPPONENT_OR_PLANESWALKER")){
			damage_target0(player, card, 1);
			get_card_instance(player, card)->number_of_targets = 0;
		}
	}

	return 0;
}

int card_time_warp(int player, int card, event_t event)
{
	/* Time Warp	|3|U|U
	 * Sorcery
	 * Target player takes an extra turn after this one. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 96;
	}

	if (event == EVENT_RESOLVE_SPELL){
		card_instance_t* instance = get_card_instance(player, card);
		if (valid_target(&td)){
			if( instance->targets[0].player == player ){
				time_walk_effect(player, card);
			}
			else{
				int fake = add_card_to_hand(instance->targets[0].player, get_original_internal_card_id(player, card));
				time_walk_effect(instance->targets[0].player, fake);
				obliterate_card(instance->targets[0].player, fake);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_tooth_and_claw(int player, int card, event_t event){
	/* Tooth and Claw	|3|R
	 * Enchantment
	 * Sacrifice two creatures: Put a 3/1 |Sred Beast creature token named Carnivore onto the battlefield. */

	if( event == EVENT_CAN_ACTIVATE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.qty = 2;
		return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, 0);
	}

	if( event == EVENT_ACTIVATE ){
		int sacs[2] = {-1};
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		int i;
		for(i=0; i<2; i++){
			sacs[i] = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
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
		generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			kill_card(BYTE2(sacs[0]), BYTE3(sacs[0]), KILL_SACRIFICE);
			kill_card(BYTE2(sacs[1]), BYTE3(sacs[1]), KILL_SACRIFICE);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		generate_token_by_id(instance->parent_controller, instance->parent_card, CARD_ID_CARNIVORE);
	}

	return global_enchantment(player, card, event);
}

int card_torture_chamber(int player, int card, event_t event){

	/* Torture Chamber	|3
	 * Artifact
	 * At the beginning of your upkeep, put a pain counter on ~.
	 * At the beginning of your end step, ~ deals damage to you equal to the number of pain counters on it.
	 * |1, |T, Remove all pain counters from ~: ~ deals damage to target creature equal to the number of pain counters removed this way. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		add_counter(player, card, player, card, COUNTER_PAIN);
	}

	if( count_counters(player, card, COUNTER_PAIN) > 0 && current_turn == player && eot_trigger(player, card, event) ){
		int amount = count_counters(player, card, COUNTER_PAIN);
		damage_player(player, amount, player, card);
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(1), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST_X(1)) && pick_target(&td, "TARGET_CREATURE") ){
			instance->info_slot = count_counters(player, card, COUNTER_PAIN);
			remove_counters(player, card, player, card, COUNTER_PAIN, instance->info_slot);
			tap_card(player, card);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, instance->info_slot);
		}
	}

	return 0;
}

int card_tradewind_rider(int player, int card, event_t event){
	/* CARD_ID_TRADEWIND_RIDER	3318
	Tradewind Rider	|3|U
	Creature - Spirit 1/4
	Flying
	|T, Tap two untapped creatures you control: Return target permanent to its owner's hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_abilities = 0;
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.special = TARGET_SPECIAL_NOT_ME;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, &td1, NULL)  ){
			return target_available(player, card, &td) > 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int tapped[2] = {-1, -1};
			int tc = 0;
			while( tc < 2 ){
				if( select_target(player, card, &td, "Select a creature to tap.", &(instance->targets[tc])) ){
					state_untargettable(instance->targets[tc].player, instance->targets[tc].card, 1);
					tapped[tc] = instance->targets[tc].card;
					tc++;
				}
				else{
					break;
				}
			}
			int i;
			for(i=0; i<tc; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
			if( tc < 2 ){
				spell_fizzled = 1;
				return 0;
			}
			instance->number_of_targets = 0;
			if( pick_target(&td1, "TARGET_PERMANENT") ){
				for(i=0; i<2; i++){
					tap_card(player, tapped[i]);
				}
				tap_card(player, card);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		if(valid_target(&td1) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

static int effect_unstable_shapeshifter(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	if( instance->damage_target_player > -1 ){
		if( ! is_humiliated(instance->damage_target_player, instance->damage_target_card, AL_TRIG) ){
			if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		         if( new_specific_cip_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, 0, player, card) ){
				     cloning_and_verify_legend(instance->damage_target_player, instance->damage_target_card, instance->targets[1].player, instance->targets[1].card);
				 }
			}
		}
	}

  return 0;
}

int card_unstable_shapeshifter(int player, int card, event_t event)
{
	/* Unstable Shapeshifter	|3|U	0x200357c
	 * Creature - Shapeshifter 0/1
	 * Whenever another creature enters the battlefield, ~ becomes a copy of that creature, except it has this ability. */
  cloning_card(player, card, event);

  if (event == EVENT_RESOLVE_SPELL)
	create_targetted_legacy_effect(player, card, &effect_unstable_shapeshifter, player, card);

  return 0;
}

int card_verdant_force(int player, int card, event_t event){
	/* Verdant Force	|5|G|G|G
	 * Creature - Elemental 7/7
	 * At the beginning of each upkeep, put a 1/1 |Sgreen Saproling creature token onto the battlefield. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_SAPROLING);
	}

	return 0;
}

int card_vathi_il_dal(int player, int card, event_t event){
	/* CARD_ID_VHATI_IL_DAL	3325
	Vhati il-Dal	|2|B|G
	Legendary Creature - Human Warrior 3/3
	|T: Until end of turn, target creature has base power 1 or base toughness 1. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int ai_choice = 1;
			if( is_attacking(instance->targets[0].player, instance->targets[0].card) &&
				is_unblocked(instance->targets[0].player, instance->targets[0].card) )
			{
				ai_choice = 0;
			}
			int choice = do_dialog(player, player, card, -1, -1, " Turn power to 1\n Turn toughness to 1", ai_choice);
			if( choice == 0 ){
				real_set_pt(instance->parent_controller, instance->parent_card,
												instance->targets[0].player, instance->targets[0].card, 1, -1, SET_PT_END_AT_EOT);
			}
			else{
				real_set_pt(instance->parent_controller, instance->parent_card,
												instance->targets[0].player, instance->targets[0].card, -1, 1, SET_PT_END_AT_EOT);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_wasteland(int player, int card, event_t event){
	/* CARD_ID_WASTELAND	3329
	Wasteland	""
	Land
	|T: Add |C.
	|T, Sacrifice ~: Destroy target nonbasic land. */

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.required_subtype = SUBTYPE_NONBASIC;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = 0;
		int choice = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, NULL) ){
			choice = do_dialog(player, player, card, -1, -1, " Get mana\n Destroy a nonbasic land\n Cancel", 1);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
				add_state(player, card, STATE_TAPPED);
				if( charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) &&
					new_pick_target(&td, "TARGET_NONBASIC_LAND", 0, 1)
				  ){
					instance->info_slot = 1;
					kill_card(player, card, KILL_SACRIFICE);
				}
				else{
					remove_state(player, card, STATE_TAPPED);
				}
				tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 && validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_wild_wurm(int player, int card, event_t event){
	/* CARD_ID_WILD_WURM	3332
	Wild Wurm	|3|R
	Creature - Wurm 5/4
	When ~ enters the battlefield, flip a coin. If you lose the flip, return ~ to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( ! flip_a_coin(player, card) ){
			bounce_permanent(player, card);
		}
	}

	return 0;
}

int card_winged_sliver(int player, int card, event_t event){
	/* CARD_ID_WINGED_SLIVER	1392
	Winged Sliver	|1|U
	Creature - Sliver 1/1
	All Sliver creatures have flying. */

	boost_creature_type(player, card, event, SUBTYPE_SLIVER, 0, 0, KEYWORD_FLYING, BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_whispers_of_the_muse(int player, int card, event_t event){
	/* CARD_ID_WHISPERS_OF_THE_MUSE	1436
	Whispers of the Muse	|U
	Instant
	Buyback |5 (You may pay an additional |5 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Draw a card. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int total = get_total_available_lands(player);
		if( total <= 3 || total >= 6 ){
			ai_modifier += 24;
		}
		if( has_mana_multi(player, MANACOST_X(5)) ){
			ai_modifier += 24;
		}
		basic_spell(player, card, event);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = buyback(player, card, MANACOST_X(5));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
		if( get_card_instance(player, card)->info_slot == 1 ){
			bounce_permanent(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_worthy_cause(int player, int card, event_t event){
	/* CARD_ID_WORTHY_CAUSE	3336
	Worthy Cause	|W
	Instant
	Buyback |2 (You may pay an additional |2 as you cast this spell. If you do, put this card into your hand as it resolves.)
	As an additional cost to cast this spell, sacrifice a creature.
	You gain life equal to the sacrificed creature's toughness. */

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_SAC_CREATURE_AS_COST, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		instance->targets[1].player = get_toughness(BYTE2(sac), BYTE3(sac));
		instance->info_slot = buyback(player, card, MANACOST_X(2));
		if( spell_fizzled != 1 ){
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		gain_life(player, instance->targets[1].player);

		if( instance->info_slot == 1 ){
			bounce_permanent(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}


int card_winds_of_rath(int player, int card, event_t event)
{
	/* CARD_ID_WINDS_OF_RATH	3334
	Winds of Rath	|3|W|W
	Sorcery
	Destroy all creatures that aren't enchanted. They can't be regenerated. */

	if (event == EVENT_RESOLVE_SPELL){
		char enchanted[2][151] = {{0}};
		int p, c;
		card_instance_t* aura;
		for (p = 0; p <= 1; ++p){
			for (c = 0; c < active_cards_count[p]; ++c){
				if ((aura = in_play(p, c)) && is_what(p, c, TYPE_ENCHANTMENT) && has_subtype(p, c, SUBTYPE_AURA)
					&& aura->damage_target_player >= 0 && aura->damage_target_player <= 1
					&& aura->damage_target_card >= 0 && aura->damage_target_card <= 150
				  ){
					enchanted[aura->damage_target_player][aura->damage_target_card] = 1;
				}
			}
		}

		for (p = 0; p <= 1; ++p){
			for (c = 0; c < active_cards_count[p]; ++c){
				if (in_play(p, c) && is_what(p, c, TYPE_CREATURE) && !enchanted[p][c]){
					kill_card(p, c, KILL_BURY);
				}
			}
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_rootwater_matriarch(int player, int card, event_t event){
	/* CARD_ID_ROOTWATER_MATRIARCH	3254
	Rootwater Matriarch	|2|U|U
	Creature - Merfolk 2/3
	|T: Gain control of target creature for as long as that creature is enchanted. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;
	if( duh_mode(player) ){
		td.required_state = TARGET_STATE_ENCHANTED;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		if( is_enchanted(instance->targets[0].player, instance->targets[0].card) ){
			gain_control_until_source_is_in_play_and_tapped(instance->parent_controller, instance->parent_card,
															instance->targets[0].player, instance->targets[0].card,
															GCUS_ENCHANTED);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_enraging_licid(int player, int card, event_t event){
	/* CARD_ID_ENRAGING_LICID	3136
	Enraging Licid	|1|R
	Creature - Licid 1/1
	|R, |T: ~ loses this ability and becomes an Aura enchantment with enchant creature. Attach it to target creature. You may pay |R to end this effect.
	Enchanted creature has haste. */

	return generic_licid(player, card, event, MANACOST_R(1), 0, 0, 0, SP_KEYWORD_HASTE, player);
}

int card_leeching_licid(int player, int card, event_t event){
	/* CARD_ID_LEECHING_LICID	3187
	Leeching Licid	|1|B
	Creature - Licid 1/1
	|B, |T: ~ loses this ability and becomes an Aura enchantment with enchant creature. Attach it to target creature. You may pay |B to end this effect.
	At the beginning of the upkeep of enchanted creature's controller, ~ deals 1 damage to that player. */

	card_instance_t *instance = get_card_instance(player, card);

	if( ! is_what(player, card, TYPE_CREATURE) && instance->damage_target_player > -1 ){
		upkeep_trigger_ability(player, card, event, instance->damage_target_player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			damage_player(instance->damage_target_player, 1, player, card);
		}
	}

	return generic_licid(player, card, event, MANACOST_B(1), 0, 0, 0, 0, 1-player);
}

int card_nurturing_licid(int player, int card, event_t event){
	/* CARD_ID_NURTURING_LICID	3217
	Nurturing Licid	|1|G
	Creature - Licid 1/1
	|G, |T: ~ loses this ability and becomes an Aura enchantment with enchant creature. Attach it to target creature. You may pay |G to end this effect.
	|G: Regenerate enchanted creature. */


	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && get_card_instance(player, card)->targets[2].card != -1 ){
		event_result = get_card_instance(player, card)->targets[2].card;
	}

	if( ! is_what(player, card, TYPE_CREATURE) ){
		card_instance_t *instance = get_card_instance(player, card);
		leaves_play(player, card, event, 0, 0);
		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			if( instance->targets[3].card > -1 ){
				kill_card(instance->targets[3].player, instance->targets[3].card, KILL_EXILE);
			}
		}
		if( instance->damage_target_player > -1 ){
			if( ! IS_AURA_EVENT(player, card, event) && ! IS_GAA_EVENT(event) ){
				return 0;
			}
			if( event == EVENT_CAN_ACTIVATE ){
				if( generic_activated_ability(player, card, event, 0, MANACOST_G(1), 0, NULL, NULL) ){
					if( (land_can_be_played & LCBP_REGENERATION) &&
						get_card_instance(instance->damage_target_player, instance->damage_target_card)->kill_code == KILL_DESTROY
					  ){
						return 99;
					}
					return 1;
				}
			}

			if( event == EVENT_ACTIVATE ){
				if( charge_mana_for_activated_ability(player, card, MANACOST_G(1)) ){
					instance->info_slot = 2;
					if( (land_can_be_played & LCBP_REGENERATION) &&
						get_card_instance(instance->damage_target_player, instance->damage_target_card)->kill_code == KILL_DESTROY
					  ){
						instance->info_slot = can_be_regenerated(instance->damage_target_player, instance->damage_target_card) ? 1 : 2;
					}
				}
			}

			if( event == EVENT_RESOLVE_ACTIVATION ){
				if( instance->info_slot == 1 && can_be_regenerated(instance->damage_target_player, instance->damage_target_card) ){
					regenerate_target(instance->damage_target_player, instance->damage_target_card);
				}
				if( instance->info_slot == 2 ){
					card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
					purge_add_force_a_subtype_permanently_legacy(instance->parent_controller, instance->parent_card, 2);
					parent->targets[2].card = parent->damage_target_player = parent->damage_target_card = parent->targets[3].card = -1;
					if( instance->targets[3].card > -1 ){
						kill_card(instance->targets[3].player, instance->targets[3].card, KILL_EXILE);
					}
				}
			}
			return generic_aura(player, card, event, player, 0, 0, KEYWORD_REGENERATION, 0, 0, 0, 0);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_G(1), 0, &td, "TARGET_CREATURE");
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
			int newtype = create_a_card_type(parent->internal_card_id);
			cards_at_7c7000[newtype]->type = TYPE_ENCHANTMENT;
			cards_at_7c7000[newtype]->power = 0;
			cards_at_7c7000[newtype]->toughness = 0;
			parent->targets[2].card = newtype;
			add_a_subtype_permanently(player, card, instance->parent_controller, instance->parent_card, SUBTYPE_AURA_CREATURE);
			attach_aura_to_target(instance->parent_controller, instance->parent_card, event, instance->targets[0].player, instance->targets[0].card);
		}
	}
	return 0;
}

int card_quickening_licid(int player, int card, event_t event){
	/* CARD_ID_QUICKENING_LICID	3235
	Quickening Licid	|1|W
	Creature - Licid 1/1
	|1|W, |T: ~ loses this ability and becomes an Aura enchantment with enchant creature. Attach it to target creature. You may pay |W to end this effect.
	Enchanted creature has first strike. */

	return generic_licid(player, card, event, MANACOST_XW(1, 1), 0, 0, KEYWORD_FIRST_STRIKE, 0, player);
}

int card_stinging_licid(int player, int card, event_t event){
	/* CARD_ID_STINGING_LICID	3304
	Stinging Licid	|1|U
	Creature - Licid 1/1
	|1|U, |T: ~ loses this ability and becomes an Aura enchantment with enchant creature. Attach it to target creature. You may pay |U to end this effect.
	Whenever enchanted creature becomes tapped, ~ deals 2 damage to that creature's controller. */

	if( ! is_what(player, card, TYPE_CREATURE) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( event == EVENT_TAP_CARD && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			damage_player(instance->damage_target_player, 2, player, card);
		}
	}

	return generic_licid(player, card, event, MANACOST_XU(1, 1), 0, 0, 0, 0, 1-player);
}

int card_avenging_angel(int player, int card, event_t event){
	/* CARD_ID_AVENGING_ANGEL	3085
	Avenging Angel	|3|W|W
	Creature - Angel 3/3
	Flying
	When ~ dies, you may put it on top of its owner's library. */

  int owner, position;
  if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player))
	  && find_in_owners_graveyard(player, card, &owner, &position))
	{
	  int iid = get_grave(owner)[position];
	  obliterate_card_in_grave(owner, position);
	  put_iid_under_the_first_x_cards_of_library(owner, iid, 0);
	}

  return 0;
}

int damage_controller_and_you(int player, int card, event_t event){
	if( event == EVENT_RESOLVE_TRIGGER ){
		card_instance_t *dmg = get_card_instance(player, card);
		damage_player(dmg->damage_target_player, 3, player, card);
		damage_player(player, 3, player, card);

		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

void bellowing_fiend_effect(intptr_t player, intptr_t card, int t_player, int t_card){
	create_targetted_legacy_effect(player, card, &damage_controller_and_you, t_player, t_card);
}

int card_bellowing_fiend(int player, int card, event_t event){
	/* CARD_ID_BELLOWING_FIEND	3088
	Bellowing Fiend	|4|B
	Creature - Spirit 3/3
	Flying
	Whenever ~ deals damage to a creature, ~ deals 3 damage to that creature's controller and 3 damage to you. */

	if( ! is_humiliated(player, card, AL_TRIG) ){
		for_each_creature_damaged_by_me(player, card, event, 0, &bellowing_fiend_effect, player, card);
	}
	return 0;
}

int card_blood_pet(int player, int card, event_t event){
	/* CARD_ID_BLOOD_PET	3091
	Blood Pet	|B
	Creature - Thrull 1/1
	Sacrifice ~: Add |B. */

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		return can_sacrifice_this_as_cost(player, card);
	}
	if( event == EVENT_ACTIVATE ){
		produce_mana(player, COLOR_BLACK, 1);
		tapped_for_mana_color = -2;
		kill_card(player, card, KILL_SACRIFICE);
	}
	if( event == EVENT_COUNT_MANA && affect_me(player, card) && can_sacrifice_this_as_cost(player, card) &&
		can_use_activated_abilities(player, card) )
	{
		declare_mana_available(player, COLOR_BLACK, 1);
	}

	return 0;
}

int card_bounty_hunter(int player, int card, event_t event){
	/* CARD_ID_BOUNTY_HUNTER	3093
	Bounty Hunter	|2|B|B
	Creature - Human Archer Minion 2/2
	|T: Put a bounty counter on target non|Sblack creature.
	|T: Destroy target creature with a bounty counter on it. */

	if( !IS_GAA_EVENT(event) ){
	    return 0;
	}

	enum{
		CHOICE_ADD_COUNTER = 1,
		CHOICE_DESTROY
	};

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = 1-player;
	td2.special = TARGET_SPECIAL_REQUIRES_COUNTER;
	td2.extra = COUNTER_BOUNTY;

	if (event == EVENT_CAN_ACTIVATE){
		int result = generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		if( result ){
			if( can_target(&td) || can_target(&td2) ){
				return 1;
			}
		}
	}

	if (event == EVENT_ACTIVATE){
		instance->info_slot = 0;
		instance->number_of_targets = 0;

		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST0, 0, &td, NULL);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST0, 0, &td2, NULL);
		int ai_ab1 = !count_counters(1-player, card, COUNTER_BOUNTY) ? 1 : 0;
		//int ai_ab2 = count_counters(1-player, card, COUNTER_BOUNTY) > 0;
		int ai_ab2 = can_target(&td2) ? 1 : 0;
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Add Bounty counter", ab1, ai_ab1,
							"Destroy creature with bounty", ab2, ai_ab2);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_ADD_COUNTER ){
		    if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			    new_pick_target(&td, get_sleighted_color_text(player, card, "Select target non%s creature", COLOR_BLACK), 0, 1|GS_LITERAL_PROMPT);
				if( spell_fizzled == 1 ){
					remove_state(player, card, STATE_TAPPED);
				}
			}
			if( count_counters(instance->targets[0].player, instance->targets[0].card, COUNTER_BOUNTY) < 1 && can_target(&td) && current_turn != player && current_phase == PHASE_DISCARD ){
				ai_modifier += 48;
			}
			else{
				ai_modifier -= 48;
			}
		}
		if( choice == CHOICE_DESTROY ){
		    if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			    new_pick_target(&td2, "Select target creature with a bounty counter to destroy.", 1, 1|GS_LITERAL_PROMPT);
			    if( spell_fizzled == 1 ){
					remove_state(player, card, STATE_TAPPED);
				}
			}
			if( count_counters(instance->targets[1].player, instance->targets[1].card, COUNTER_BOUNTY) >= 1 )
				ai_modifier += 48;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_ADD_COUNTER ){
			if( valid_target(&td) ){
               add_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_BOUNTY);
			}
		}
		if( choice == CHOICE_DESTROY ){
			if( validate_target(player, card, &td2, 1) ){
                kill_card(instance->targets[1].player, instance->targets[1].card, KILL_DESTROY);
			}
		}
	}

	return 0;
}

int card_canyon_drake(int player, int card, event_t event){
	/* CARD_ID_CANYON_DRAKE	3096
	Canyon Drake	|2|R|R
	Creature - Drake 1/2
	Flying
	|1, Discard a card at random: ~ gets +2/+0 until end of turn. */

	if (event == EVENT_POW_BOOST){
		if (hand_count[player] <= 0){
			return 0;
		}
		return generic_shade_amt_can_pump(player, card, 2, 0, MANACOST_X(1), hand_count[player]);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		generic_shade_merge_pt(player, card, event, 0, MANACOST_X(1), 0, 0);
		if( spell_fizzled != 1 ){
			discard(player, DISC_RANDOM, player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return generic_shade_merge_pt(player, card, event, 0, MANACOST0, 2, 0);
	}

	return 0;
}

int card_chaotic_goo(int player, int card, event_t event){
	/* CARD_ID_CHAOTIC_GOO	3098
	Chaotic Goo	|2|R|R
	Creature - Ooze 0/0
	~ enters the battlefield with three +1/+1 counters on it.
	At the beginning of your upkeep, you may flip a coin. If you win the flip, put a +1/+1 counter on ~. If you lose the flip, remove a +1/+1 counter from ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 3);

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
	{
	  if (flip_a_coin(player, card))
		add_counter(player, card, player, card, COUNTER_P1_P1);
	  else
		remove_counter(player, card, player, card, COUNTER_P1_P1);
	}
	return 0;
}

int card_chill(int player, int card, event_t event){
	/* CARD_ID_CHILL	3100
	Chill	|1|U
	Enchantment
	|SRed spells cost |2 more to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL ){
		if( get_color(affected_card_controller, affected_card) & COLOR_TEST_RED ){
			COST_COLORLESS += 2;
		}
	}
	return global_enchantment(player, card, event);
}

	/* CARD_ID_CINDER_MARSH	3101 // => tempest_does_not_untap_land 2011d3e
	Cinder Marsh	""
	Land
	|T: Add |C.
	|T: Add |B or |R. ~ doesn't untap during your next untap step. */

static const char* prevent_damage_from_shadow_creature(int who_chooses, int player, int card, int source_player, int source_card)
{
	card_instance_t *instance = get_card_instance(player, card);
	if( instance->internal_card_id == damage_card && instance->damage_target_player == player ){
		if( is_what(instance->damage_source_player, instance->damage_source_card, TYPE_CREATURE) &&
			check_for_special_ability(instance->damage_source_player, instance->damage_source_card, SP_KEYWORD_SHADOW) )
		{
			return NULL;
		}
	}
	return "must be combat damage from a creature with shadow";
}
int card_circle_of_protection_shadow(int player, int card, event_t event){ // better add shield, too in progress
	/* CARD_ID_CIRCLE_OF_PROTECTION_SHADOW	3102
	Circle of Protection: Shadow	|1|W
	Enchantment
	|1: The next time a creature of your choice with shadow would deal damage to you this turn, prevent that damage. */

	if( IS_GAA_EVENT(event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_EFFECT);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td.extra = target_predicate_extra(prevent_damage_from_shadow_creature);
  td.illegal_abilities = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( valid_target(&td) ){
				card_instance_t *dmg = get_card_instance(instance->targets[0].player, instance->targets[0].card);
				if( dmg->info_slot > 0 ){
					dmg->info_slot = 0;
				}
			}
		}
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION | GAA_LITERAL_PROMPT, MANACOST_X(1), 0,
										&td, "Select target damage from a creature with shadow.");
	}

	return global_enchantment(player, card, event);
}

int card_crown_of_flames(int player, int card, event_t event){
	/* CARD_ID_CROWN_OF_FLAMES	3112
	Crown of Flames	|R
	Enchantment - Aura
	Enchant creature
	|R: Enchanted creature gets +1/+0 until end of turn.
	|R: Return ~ to its owner's hand. */

	 if (event == EVENT_SHOULD_AI_PLAY)
	ai_modifier += (get_card_instance(player, card)->damage_target_player != player) ? 0 : (player == AI ? 12 : -12) * has_mana(player, COLOR_RED, 1);

	if( (event == EVENT_CHECK_ABILITIES && affect_me(get_card_instance(player, card)->damage_target_player, get_card_instance(player, card)->damage_target_card)
		  && get_card_instance(player, card)->damage_target_player == player && in_play(player,card)) && can_use_activated_abilities(player, card) )
	{
		int times = has_mana(player, COLOR_RED, 1);
		check_abilities_power += times;
	}

	if( ! is_humiliated(player, card, AL_NM_NL_ACT) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		if( IS_GAA_EVENT(event) ){

			enum{
				CHOICE_BOOST = 1,
				CHOICE_RETURN
			};

			if( event == EVENT_CAN_ACTIVATE ){
				return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
			}

			if( event == EVENT_ACTIVATE ){
				int choice = DIALOG(player, card, event, DLG_RANDOM,
									"Boost enchanted +1/0.", has_mana_for_activated_ability(player, card, MANACOST_R(1)), 20,
									"Bounce Crown of Flames.", has_mana_for_activated_ability(player, card, MANACOST_R(1)), 5);

				if( ! choice ){
					spell_fizzled = 1;
					return 0;
				}
				return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
			}
			if( event == EVENT_RESOLVE_ACTIVATION ){
				if( instance->info_slot == CHOICE_BOOST ){
					pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card, t_player, t_card,  1, 0);
				}
				if( instance->info_slot == CHOICE_RETURN ){
					bounce_permanent(instance->parent_controller, instance->parent_card);
				}
			}
		}
	}
	return vanilla_aura(player, card, event, player);
}

int card_deadshot(int player, int card, event_t event){
	/* CARD_ID_DEADSHOT	3122
	Deadshot	|3|R
	Sorcery
	Tap target creature. It deals damage equal to its power to another target creature. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 2, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_CREATURE") ){
			if( ! is_token(player, card) ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				if( can_target(&td) ){
					new_pick_target(&td, "TARGET_ANOTHER_CREATURE", 1, 1);
				}
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}
	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			int dmg = get_power(instance->targets[0].player, instance->targets[0].card);
			if( validate_target(player, card, &td, 1) ){
				damage_creature(instance->targets[1].player, instance->targets[1].card, dmg, player, card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dread_of_night(int player, int card, event_t event){
	/* CARD_ID_DREAD_OF_NIGHT	3125
	Dread of Night	|B
	Enchantment
	|SWhite creatures get -1/-1. */

  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS)
	  && !affect_me(player, card)
	  && in_play(player, card) && in_play(affected_card_controller, affected_card)
	  && !(is_humiliated(player, card, AL_STATIC)))
	{
	  if(get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE))
		 event_result--;
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_DUPLICITY	3127
Duplicity	|3|U|U
Enchantment
When ~ enters the battlefield, exile the top five cards of your library face down.
At the beginning of your upkeep, you may exile all cards from your hand face down. If you do, put all other cards you own exiled with ~ into your hand.
At the beginning of your end step, discard a card.
When you lose control of ~, put all cards exiled with ~ into their owner's graveyard. */

int card_endless_scream(int player, int card, event_t event){
	/* CARD_ID_ENDLESS_SCREAM	3134
	Endless Scream	|X|B
	Enchantment - Aura
	Enchant creature
	~ enters the battlefield with X scream counters on it.
	Enchanted creature gets +1/+0 for each scream counter on ~. */

  card_instance_t* instance = get_card_instance(player, card);
  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  instance->info_slot = x_value;
	  if (player == AI)
		ai_modifier += 24 * (x_value - 3);
	}

  enters_the_battlefield_with_counters(player, card, event, COUNTER_SCREAM, instance->info_slot);
  attached_gets_pt(player, card, event, instance->info_slot, 0);

  return aura(player, card, event, NULL, NULL);
}

/* CARD_ID_ERTAIS_MEDDLING	3137
Ertai's Meddling	|X|U
Instant
X can't be 0.
Target spell's controller exiles it with X delay counters on it.
At the beginning of each of that player's upkeeps, if that card is exiled, remove a delay counter from it. If the card has no delay counters on it,
 the player puts it onto the stack as a copy of the original spell. */

/* CARD_ID_EXCAVATOR	3140
Excavator	|2
Artifact
|T, Sacrifice a basic land: Target creature gains landwalk of each of the land types of the sacrificed land until end of turn.
 (It can't be blocked as long as defending player controls a land of any of those types.) */

static void blocked_by_me_or_my_blocker_gets_1_1(intptr_t player, intptr_t card, int t_player, int t_card)
{
	pump_ability_until_eot(player, card, t_player, t_card, 1, 1, 0, 0);
}

int card_flailing_drake(int player, int card, event_t event){
	/* CARD_ID_FLAILING_DRAKE	3146
	Flailing Drake	|3|G
	Creature - Drake 2/3
	Flying
	Whenever ~ blocks or becomes blocked by a creature, that creature gets +1/+1 until end of turn. */

	//No EVENT_CHECK_PUMP as AI gets it works for all attackers so will attack even with 0 power creatures.
	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_phase <= PHASE_DECLARE_BLOCKERS  ){
		check_abilities_power -= 1;
		check_abilities_toughness -= 1;
	}

	if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG)){
		card_instance_t *instance = get_card_instance(player, card);
		if (player == current_turn && (instance->state & STATE_ATTACKING))
			for_each_creature_blocking_me(player, card, blocked_by_me_or_my_blocker_gets_1_1, player, card);

		if (player == 1-current_turn && (instance->state & STATE_BLOCKING))
			for_each_creature_blocked_by_me(player, card, blocked_by_me_or_my_blocker_gets_1_1, player, card);
	}
	return 0;
}

int card_flowstone_giant(int player, int card, event_t event){
	/* CARD_ID_FLOWSTONE_GIANT	3148
	Flowstone Giant	|2|R|R
	Creature - Giant 3/3
	|R: ~ gets +2/-2 until end of turn. */

	/* CARD_ID_FLOWSTONE_WYVERN	3151
	Flowstone Wyvern	|3|R|R
	Creature - Drake 3/3
	Flying
	|R: ~ gets +2/-2 until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) ){
		// AI for negative toughness boost so AI doesn't think it can boost power more than it's toughness.
		int n = get_toughness(player, card);
		int even = n%2 == 0;
		int pump_limit = even ? (n/2)-1 : (n-1)/2;
		int pump = generic_shade_amt_can_pump(player, card, 2, 0, MANACOST_R(1), pump_limit);
	    check_abilities_power += pump;
		check_abilities_toughness -= pump;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 2, -2);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
}

static const char* is_blocking_flowstone_salamander(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  if (is_blocking(card, targeting_card))
	return NULL;
  else
	return "must be blocking this attacking creature";
}
int card_flowstone_salamander(int player, int card, event_t event){ //=> also Godo's Irregulars (Savior's of Kamigawa)
	/* CARD_ID_FLOWSTONE_SALAMANDER	3149
	Flowstone Salamander	|3|R|R
	Creature - Salamander 3/4
	|R: ~ deals 1 damage to target creature blocking it. */

	// no EVENT_CHECK_PUMP as AI thinks all attacking creatures can do that.
	if( event == EVENT_CHECK_ABILITIES && current_turn == player && affect_me(player, card) && current_phase <= PHASE_DECLARE_BLOCKERS && CAN_ACTIVATE0(player, card) ){
		int times = has_mana(player, COLOR_RED, 1);
		check_abilities_power += times;
		check_abilities_toughness += times;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td2.extra = target_predicate_extra(is_blocking_flowstone_salamander);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_R(1), 0, &td2,
									  "Select target creature blocking this deal 1 damage to it.");
}

int card_frog_tongue(int player, int card, event_t event){
	/* CARD_ID_FROG_TONGUE	3153
	Frog Tongue	|G
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, draw a card.
	Enchanted creature has reach. (It can block creatures with flying.) */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}

	attached_gets_kw(player, card, event, KEYWORD_REACH, 0);

	return aura(player, card, event, NULL, NULL);
}

int card_fugitive_druid(int player, int card, event_t event){
	/* CARD_ID_FUGITIVE_DRUID	3154
	Fugitive Druid	|3|G
	Creature - Human Druid 3/2
	Whenever ~ becomes the target of an Aura spell, you draw a card. */

	if( in_play(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( becomes_target_of_subtype_spell(player, card, event, player, card, ANYBODY, RESOLVE_TRIGGER_MANDATORY, SUBTYPE_AURA) ){
			draw_cards(player, 1);
		}
	}
	return 0;
}

int card_fylamarid(int player, int card, event_t event){
	/* CARD_ID_FYLAMARID	3155
	Fylamarid	|1|U|U
	Creature - Squid Beast 1/3
	Flying
	~ can't be blocked by |Sblue creatures.
	|U: Target creature becomes |Sblue until end of turn. */

	if( event == EVENT_BLOCK_LEGALITY && attacking_card_controller == player && attacking_card == card && ! is_humiliated(player, card, AL_STATIC) ){
		if( get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLUE) ){
			event_result = 1;
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			change_color(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
						 get_sleighted_color_test(player, card, COLOR_TEST_BLUE), CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_U(1), 0,
									 &td, get_sleighted_color_text(player, card, "Select target creature it becomes %s until end of turn.", COLOR_BLUE));
}

int card_gallantry(int player, int card, event_t event){
	/* CARD_ID_GALLANTRY	3156
	Gallantry	|1|W
	Instant
	Target blocking creature gets +4/+4 until end of turn.
	Draw a card. */

	if (event == EVENT_CHECK_PUMP ){
		if (!has_mana_to_cast_iid(player, EVENT_CAN_CAST, get_card_instance(player, card)->internal_card_id) || current_turn == player){
			return 0;
		}
		pumpable_power[player] += 4;
		pumpable_toughness[player] += 4;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_BLOCKING;

	return vanilla_pump(player, card, event, &td, 4, 4, VANILLA_PUMP_DRAW_A_CARD, 0);
}

int card_ghost_town(int player, int card, event_t event){
	/* CARD_ID_GHOST_TOWN	3158
	Ghost Town	""
	Land
	|T: Add |C.
	|0: Return ~ to its owner's hand. Activate only if it's not your turn. */

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_RETURN_TO_HAND
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_IN_OPPONENT_TURN, MANACOST0, 0, NULL, NULL) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			return mana_producer(player, card, event);
		}
	 }

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int choice = 0;
		int abils0 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		int abils1 = !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_IN_OPPONENT_TURN, MANACOST0, 0, NULL, NULL);
		if( abils0 ){
			choice = CHOICE_MANA;
		}

		if( !paying_mana() ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Get mana", abils0, 10,
								"Return this to hand", abils1, 5);
		}

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		instance->info_slot = choice;
		if( choice == CHOICE_RETURN_TO_HAND ){
			if( charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) ){
				instance->info_slot = 3;
			}
			tapped_for_mana_color = -1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 3 ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

/* CARD_ID_HAND_TO_HAND	3162
Hand to Hand	|2|R
Enchantment
During combat, players can't cast instant spells or activate abilities that aren't mana abilities. */

int card_havoc(int player, int card, event_t event){
	/* CARD_ID_HAVOC	3165
	Havoc	|1|R
	Enchantment
	Whenever an opponent casts a |Swhite spell, they lose 2 life. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY )
		lose_life(1-player, 2);

	return global_enchantment(player, card, event);
}

int card_heartwood_dryad(int player, int card, event_t event){
	/* CARD_ID_HEARTWOOD_DRYAD	3167
	Heartwood Dryad	|1|G
	Creature - Dryad 2/1
	~ can block creatures with shadow as though ~ had shadow. */

	/* CARD_ID_WALL_OF_DIFFUSION	3327
	Wall of Diffusion	|1|R
	Creature - Wall 0/5
	Defender (This creature can't attack.)
	~ can block creatures with shadow as though ~ had shadow. */
	if( event == EVENT_ABILITIES ){
		special_abilities(player, card, event, SP_KEYWORD_SHADOW_HOSER, player, card);
	}
	return 0;
}

int card_heros_resolve(int player, int card, event_t event){
	/* CARD_ID_HEROS_RESOLVE	3171
	Hero's Resolve	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+5. */

  attached_gets_pt(player, card, event, 1, 5);
  return aura(player, card, event, NULL, NULL);
}

int card_imps_taunt(int player, int card, event_t event){
	/* CARD_ID_IMPS_TAUNT	3174
	Imps' Taunt	|1|B
	Instant
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Target creature attacks this turn if able. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature it attacks this turn if able.", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->info_slot = buyback(player, card, MANACOST_X(3));
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_MUST_ATTACK);
			if( instance->info_slot == 1 ){
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_insight(int player, int card, event_t event){
	/* CARD_ID_INSIGHT	3175
	Insight	|2|U
	Enchantment
	Whenever an opponent casts a |Sgreen spell, you draw a card. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY )
		draw_cards(player, 1);

	return global_enchantment(player, card, event);
}

int card_legerdemain(int player, int card, event_t event){
	/* CARD_ID_LEGERDEMAIN	3189
	Legerdemain	|2|U|U
	Sorcery
	Exchange control of target artifact or creature and another target permanent that shares one of those types with it. (This effect lasts indefinitely.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT|TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT|TYPE_CREATURE);
	td2.allowed_controller = td.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_CAST ){
		return can_target(&td) && generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( new_pick_target(&td, "Select target artifact or creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td2, "Select target artifact or creature controlled by opponent.", 1, 1 | GS_LITERAL_PROMPT);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td2, 1) ){
			exchange_control_of_target_permanents(player, card, instance->targets[0].player, instance->targets[0].card,
													instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_light_of_day(int player, int card, event_t event){
	/* CARD_ID_LIGHT_OF_DAY	3190
	Light of Day	|3|W
	Enchantment
	|SBlack creatures can't attack or block. */

	if( event == EVENT_ABILITIES && !is_humiliated(player, card, AL_STATIC) && in_play(player, card) &&
		get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK) )
	{
		cannot_attack(affected_card_controller, affected_card, event);
		cannot_block(affected_card_controller, affected_card, event);
	}
	return global_enchantment(player, card, event);
}

static int effect_maddening_imp(int player, int card, event_t event)
{
  all_must_attack_if_able(player, event, -1);

	if (event == EVENT_CLEANUP && affect_me(player, card)){
		int c = active_cards_count[current_turn]-1;
		while( c > -1 ){
			if (in_play(current_turn, c) && is_what(current_turn, c, TYPE_CREATURE) && !has_subtype(current_turn, c, SUBTYPE_WALL)
				&& !(get_card_instance(current_turn, c)->state & (STATE_SUMMON_SICK | STATE_ATTACKED))
			  ){
				kill_card(current_turn, c, KILL_DESTROY);
			}
			c--;
		}
		kill_card(player, card, KILL_DESTROY);
	}
  return 0;
}

int card_maddening_imp(int player, int card, event_t event){
	/* CARD_ID_MADDENING_IMP	3194
	Maddening Imp	|2|B
	Creature - Imp 1/1
	Flying
	|T: Non-Wall creatures the active player controls attack this turn if able. At the beginning of the next end step,
	 destroy each of those creatures that didn't attack this turn. Activate only during an opponent's turn and only before combat. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	if( event == EVENT_CAN_ACTIVATE || EVENT_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_IN_OPPONENT_TURN, MANACOST0, 0, NULL, NULL) && current_phase <= PHASE_MAIN1 ){
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int fake = add_card_to_hand(1-player, get_original_internal_card_id(player, card));
		create_legacy_effect(1-player, fake, &effect_maddening_imp);
		obliterate_card(1-player, fake);
	}
	return 0;
}

int card_magmasaur(int player, int card, event_t event){ // in progress needs ai code
	/* CARD_ID_MAGMASAUR	3195
	Magmasaur	|3|R|R
	Creature - Elemental Dinosaur 0/0
	~ enters the battlefield with five +1/+1 counters on it.
	At the beginning of your upkeep, you may remove a +1/+1 counter from ~.
	 If you don't, sacrifice ~ and it deals damage equal to the number of +1/+1 counters on it to each creature without flying and each player. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 5);

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int amount = count_1_1_counters(player, card);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		this_test.keyword_flag = DOESNT_MATCH;

		int ai_chooice = 0;
		int choice = do_dialog(player, player, card, -1, -1, " Remove counter\n sacrifice & damage", ai_chooice);
		if( choice == 0 ){
			remove_counter(player, card, player, card, COUNTER_P1_P1);
		}
		else{
			kill_card(player, card, KILL_SACRIFICE);
			new_damage_all(player, card, ANYBODY, amount, NDA_PLAYER_TOO, &this_test);
		}
	}
	return 0;
}

/* CARD_ID_MAGNETIC_WEB	3196
Magnetic Web	|2
Artifact
If a creature with a magnet counter on it attacks, all creatures with magnet counters on them attack if able.
Whenever a creature with a magnet counter on it attacks, all creatures with magnet counters on them block that creature this turn if able.
|1, |T: Put a magnet counter on target creature. */

int card_marsh_lurker(int player, int card, event_t event){
	/* CARD_ID_MARSH_LURKER	3200
	Marsh Lurker	|3|B
	Creature - Beast 3/2
	Sacrifice |Ha Swamp: ~ gains fear until end of turn. (It can't be blocked except by artifact creatures and/or black creatures.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select a %s to sacrifice.", SUBTYPE_SWAMP));
	this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot(player, card, player, card, 0, 0, 0, SP_KEYWORD_FEAR);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL, 0, &this_test, 0);
}

const char *with_shadow(int who_chooses, int player, int card, int source_player, int source_card)
{
  card_instance_t *instance;
  int result;

  instance = in_play(player, card);
  if (((instance != NULL) && (result = is_what(player, card, 2), result != 0)) &&
      (result = check_for_special_ability(player, card, 0x100), result != 0))
  {
    return NULL;
  }
  return "illegal target doesn\'t have shadow.";
}

int card_maze_of_shadows(int player, int card, event_t event){
	/* CARD_ID_MAZE_OF_SHADOWS	3201
	Maze of Shadows	""
	Land
	|T: Add |C.
	|T: Untap target attacking creature with shadow. Prevent all combat damage that would be dealt to and dealt by that creature this turn. */

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE )
		return mana_producer(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;
      td.extra = target_predicate_extra(with_shadow);
      td.special = TARGET_SPECIAL_EXTRA_FUNCTION;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_ABILITY
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(1), 0, &td, NULL) )
		{
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Prevent damage", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		instance->info_slot = choice;
		if( choice == CHOICE_MANA ){
			mana_producer(player, card, event);
		}
		if( choice == CHOICE_ABILITY ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
									  "Select target attacking creature with shadow");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_ABILITY ){
			if( validate_target(player, card, &td, 0) ){
				untap_card(instance->targets[0].player, instance->targets[0].card);
				maze_of_ith_effect(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return 0;
}

int card_mogg_cannon(int player, int card, event_t event){
	/* CARD_ID_MOGG_CANNON	3206
	Mogg Cannon	|2
	Artifact
	|T: Target creature you control gets +1/+0 and gains flying until end of turn. Destroy that creature at the beginning of the next end step. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;
	td.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int legacy = pump_ability_until_eot(instance->parent_controller, instance->parent_card,
												instance->targets[0].player, instance->targets[0].card, 1, 0, KEYWORD_FLYING, SP_KEYWORD_DIE_AT_EOT);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[3].card = KILL_DESTROY;

		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

/* CARD_ID_MOGG_HOLLOWS	3208 // => tempest_does_not_untap_land 2011d3e see Pinecrest Ridge check the other sush lands, too.
Mogg Hollows	""
Land
|T: Add |C.
|T: Add |R or |G. ~ doesn't untap during your next untap step. */

int card_mogg_squad(int player, int card, event_t event){
	/* CARD_ID_MOGG_SQUAD	3210
	Mogg Squad	|1|R
	Creature - Goblin 3/3
	~ gets -1/-1 for each other creature on the battlefield. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		event_result -= check_battlefield_for_special_card(player, card, ANYBODY, CBFSC_GET_COUNT, &this_test);
	}

	return 0;
}

/* CARD_ID_NO_QUARTER	3216
No Quarter	|3|R
Enchantment
Whenever a creature becomes blocked by a creature with lesser power, destroy the blocking creature.
Whenever a creature blocks a creature with lesser power, destroy the attacking creature. */

static const char *is_already_damaged(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
  card_instance_t *instance;
  char *requirement_error;

  instance = get_card_instance(player, card);
  requirement_error = NULL;
  if (instance->damage_on_card == 0)
  {
    requirement_error = "must be a creature that was dealt damage this turn.";
  }
  return requirement_error;
}
int card_opportunist(int player, int card, event_t event){
	/* CARD_ID_OPPORTUNIST	3218
	Opportunist	|2|R
	Creature - Human Soldier 2/2
	|T: ~ deals 1 damage to target creature that was dealt damage this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
    td.extra = target_predicate_extra(is_already_damaged);
    td.special = TARGET_SPECIAL_EXTRA_FUNCTION;

	//card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
									 "Select target creature that was dealt damage this turn.");
}

/* CARD_ID_ORACLE_EN_VEC	3219
Oracle en-Vec	|1|W
Creature - Human Wizard 1/1
|T: Target opponent chooses any number of creatures they control. During that player's next turn, the chosen creatures attack if able, and other creatures can't attack.
 At the beginning of that turn's end step, destroy each of the chosen creatures that didn't attack this turn. Activate only during your turn. */

int card_pallimud(int player, int card, event_t event){
	/* CARD_ID_PALLIMUD	3223
	Pallimud	|2|R
	Creature - Beast 100/3
	As ~ enters the battlefield, choose an opponent.
	~'s power is equal to the number of tapped lands the chosen player controls. */

	if (event == EVENT_POWER && affect_me(player, card) && player != -1){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.state = STATE_TAPPED;
		set_characteristic_pt(check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &this_test));
	}
	return 0;
}

/* CARD_ID_PHYREXIAN_GRIMOIRE	3228
Phyrexian Grimoire	|3
Artifact
|4, |T: Target opponent chooses one of the top two cards of your graveyard. Exile that card and put the other one into your hand. */

/* CARD_ID_PHYREXIAN_SPLICER	3229
Phyrexian Splicer	|2
Artifact
|2, |T, Choose flying, first strike, trample, or shadow: Until end of turn, target creature with the chosen ability loses it and another target creature gains it. */

int card_rats_of_rath(int player, int card, event_t event){
	/* CARD_ID_RATS_OF_RATH	3238
	Rats of Rath	|1|B
	Creature - Rat 2/1
	|B: Destroy target artifact, creature, or land you control. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_LAND | TYPE_ARTIFACT);
	td.allowed_controller = player;
	td.preferred_controller = player;

	if( event == EVENT_ACTIVATE  ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_B(1), 0, &td,
									"Select target artifact, creature, or land you control.");
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_B(1), 0, &td, NULL);
}

int card_reality_anchor(int player, int card, event_t event){
	/* CARD_ID_REALITY_ANCHOR	3239
	Reality Anchor	|1|G
	Instant
	Target creature loses shadow until end of turn.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance( player, card );

		generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature it loses shadow until end of turn.", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier += check_for_special_ability(instance->targets[0].player, instance->targets[0].card, SP_KEYWORD_SHADOW) ? 24 : -12;
			ai_modifier += (instance->targets[0].player == 1-player ? 48 : -48);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card );
		if( valid_target(&td) ){
			negate_ability_and_special_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, SP_KEYWORD_SHADOW);
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature it loses shadow until end of turn.", 1, NULL);
}

int card_reap(int player, int card, event_t event){
	/* CARD_ID_REAP	3241
	Reap	|1|G
	Instant
	Return up to X target cards from your graveyard to your hand, where X is the number of |Sblack permanents target opponent controls as you cast this spell. */

	if (!IS_CASTING(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ANY);

	target_definition_t td_opp;
	default_target_definition(player, card, &td_opp, 0);
	td_opp.zone = TARGET_ZONE_PLAYERS;
	td_opp.allowed_controller = 1-player;

	int max_targ = count_permanents_by_color(1-player, TYPE_PERMANENT, get_sleighted_color_test(player, card, COLOR_TEST_BLACK));

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ANY, "Select a card to return from your graveyard to your hand.");

	int return_up_tox = spell_return_up_to_n_target_cards_from_your_graveyard_to_your_hand(player, card, event, max_targ, &this_test, 0);
	return can_target(&td_opp) ? return_up_tox : 0;
}

/* CARD_ID_ROOTWATER_DEPTHS	3252 // => tempest_does_not_untap_land 2011d3e
Rootwater Depths	""
Land
|T: Add |C.
|T: Add |U or |B. ~ doesn't untap during your next untap step. */

int card_rootwater_diver(int player, int card, event_t event){
	/* CARD_ID_ROOTWATER_DIVER	3253
	Rootwater Diver	|U
	Creature - Merfolk 1/1
	|T, Sacrifice ~: Return target artifact card from your graveyard to your hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
	}

    return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME,
	                                                      MANACOST0, 0, NULL, NULL, 0, &this_test, GS_GRAVE_RECYCLER);
}

int card_rootwater_shaman(int player, int card, event_t event){
	/* CARD_ID_ROOTWATER_SHAMAN	3255
	Rootwater Shaman	|2|U
	Creature - Merfolk Shaman 2/2
	You may cast Aura spells with enchant creature as though they had flash. */

  if (!IS_ACTIVATING(event))
	return 0;

  target_definition_t td;
  base_target_definition(player, card, &td, TYPE_ENCHANTMENT);
  td.required_subtype = SUBTYPE_AURA_CREATURE;
  td.allowed_controller = td.preferred_controller = player;
  td.zone = TARGET_ZONE_HAND;

  const char* prompt = (event == EVENT_ACTIVATE ? "Select an aura card with enchant creature." : NULL);
  return can_play_cards_as_though_they_had_flash(player, card, event, &td, prompt, 1);
}

int card_segmented_wurm(int player, int card, event_t event){
	/* CARD_ID_SEGMENTED_WURM	3270
	Segmented Wurm	|3|R|G
	Creature - Wurm 5/5
	Whenever ~ becomes the target of a spell or ability, put a -1/-1 counter on it. */

  if (in_play(player, card)
	  && !is_humiliated(player, card, AL_TRIG)
	  && becomes_target_of_spell_or_effect(player, card, event, player, card, ANYBODY))
	add_minus1_minus1_counters(player, card, player, card, 1);

  return 0;
}

int card_servant_of_volrath(int player, int card, event_t event){
	/* CARD_ID_SERVANT_OF_VOLRATH	3273
	Servant of Volrath	|2|B
	Creature - Minion 3/3
	When ~ leaves the battlefield, sacrifice a creature. */

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		impose_sacrifice(player, card, player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0);
	}
	return 0;
}

int card_shadowstorm(int player, int card, event_t event){
	/* CARD_ID_SHADOWSTORM	3275
	Shadowstorm	|R
	Sorcery
	~ deals 2 damage to each creature with shadow. */

  if (event == EVENT_RESOLVE_SPELL)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "");
	  test.keyword = SP_KEYWORD_SHADOW;
	  test.keyword_flag = F0_HAS_SP_KEYWORD;
	  new_damage_all(player, card, ANYBODY, 2, 0, &test);
	  kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

int card_shimmering_wings(int player, int card, event_t event){
	/* CARD_ID_SHIMMERING_WINGS	3276
	Shimmering Wings	|U
	Enchantment - Aura
	Enchant creature (Target a creature as you cast this. This card enters the battlefield attached to that creature.)
	Enchanted creature has flying. (It can't be blocked except by creatures with flying or reach.)
	|U: Return ~ to its owner's hand. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				bounce_permanent(instance->parent_controller, instance->parent_card);
			}
			return generic_activated_ability(player, card, event, 0, MANACOST_U(1), 0, NULL, NULL);
		}
	}

	attached_gets_kw(player, card, event, KEYWORD_FLYING, 0);
	return aura(player, card, event, NULL, NULL);
}

int card_souldrinker(int player, int card, event_t event){
	/* CARD_ID_SOULDRINKER	3293
	Souldrinker	|3|B
	Creature - Spirit 2/2
	Pay 3 life: Put a +1/+1 counter on ~. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		add_1_1_counter(player, card, player, card);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST0, 3, NULL, NULL);
}

int card_spinal_graft(int player, int card, event_t event){
	/* CARD_ID_SPINAL_GRAFT	3295
	Spinal Graft	|1|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +3/+3.
	When enchanted creature becomes the target of a spell or ability, destroy that creature. It can't be regenerated. */

	card_instance_t* instance = get_card_instance(player, card);
	if (in_play(player, card)
	  && instance->damage_target_card >= 0
	  && in_play(instance->damage_target_player, instance->damage_target_card)
	  && !(is_humiliated(player, card, AL_TRIG))
	  && becomes_target_of_spell_or_effect(player, card, event, instance->damage_target_player, instance->damage_target_card, ANYBODY))
	{
	  kill_card(instance->damage_target_player, instance->damage_target_card, KILL_BURY);
	  return 1;
	}
	attached_gets_pt(player, card, event, 3, 3);
	return aura(player, card, event, NULL, NULL);
}

int card_spontaneous_combustion(int player, int card, event_t event){
	/* CARD_ID_SPONTANEOUS_COMBUSTION	3297
	Spontaneous Combustion	|1|B|R
	Instant
	As an additional cost to cast this spell, sacrifice a creature.
	~ deals 3 damage to each creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		new_damage_all(player, card, ANYBODY, 3, NDA_ALL_CREATURES, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_SAC_CREATURE_AS_COST, NULL, NULL, 0, NULL);
}

int card_squees_toy(int player, int card, event_t event){
	/* CARD_ID_SQUEES_TOY	3298
	Squee's Toy	|1
	Artifact
	|T: Prevent the next 1 damage that would be dealt to target creature this turn. */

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

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_DAMAGE_PREVENTION, MANACOST0, 0, &td, "TARGET_DAMAGE");
}

int card_steal_enchantment(int player, int card, event_t event){
	/* CARD_ID_STEAL_ENCHANTMENT	3303
	Steal Enchantment	|U|U
	Enchantment - Aura
	Enchant enchantment
	You control enchanted enchantment. */

	leaves_play(player, card, event, 0, 0);

	if( IS_AURA_EVENT(player, card, event) || (event == EVENT_CARDCONTROLLED) || event == EVENT_LEAVES_PLAY_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
		return generic_stealing_aura(player, card, event, &td, "TARGET_ENCHANTMENT");
	}

	return 0;
}

int card_tahngarths_rage(int player, int card, event_t event){
	/* CARD_ID_TAHNGARTHS_RAGE	3307
	Tahngarth's Rage	|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +3/+0 as long as it's attacking. Otherwise, it gets -2/-1.  */

	card_instance_t* instance = get_card_instance(player, card);

	if( (event == EVENT_CHECK_ABILITIES && affect_me(instance->damage_target_player, instance->damage_target_card)
		  && instance->damage_target_player == player && in_play(player,card)) && current_phase <= PHASE_DECLARE_BLOCKERS )
	{
	    check_abilities_power += 5;          // 3+(-2)
		check_abilities_toughness += 1;      // 0+(-1)
	}

	if( ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		if( event == EVENT_POWER && affected_card == instance->damage_target_card && in_play(player, card) )
		{
			if( is_attacking(instance->damage_target_player, instance->damage_target_card) )
			event_result+=3;
			else
			event_result-=2;
		}
		if( event == EVENT_TOUGHNESS && affected_card == instance->damage_target_card && in_play(player, card) ){
			if( ! is_attacking(instance->damage_target_player, instance->damage_target_card) )
			event_result-=1;
		}
	}
	return aura(player, card, event, NULL, NULL);
}

int card_thalakos_dreamsower(int player, int card, event_t event){
	/* CARD_ID_THALAKOS_DREAMSOWER	3309
	Thalakos Dreamsower	|2|U
	Creature - Thalakos Wizard 1/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	You may choose not to untap ~ during your untap step.
	Whenever ~ deals damage to an opponent, tap target creature. That creature doesn't untap during its controller's untap step for as long as ~ remains tapped. */

	shadow(player, card, event);
	choose_to_untap(player, card, event);

	int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_DAMAGE_OPPONENT);
	if( result ){
		int times_damaged[2] = {BYTE0(result), BYTE1(result)};
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card );
		while( times_damaged[1-player] && can_target(&td) ){
			if( new_pick_target(&td, "Select target creature to tap.", 0, 0|GS_LITERAL_PROMPT) ){
				tap_card(instance->targets[0].player, instance->targets[0].card);
				does_not_untap_until_im_tapped(player, card, instance->targets[0].player, instance->targets[0].card);
				card_instance_t *parent = get_card_instance( player, card );
				parent->targets[1] = instance->targets[0];
			}
			else{
				break;
			}
			times_damaged[1-player]--;
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

/* CARD_ID_THALAKOS_LOWLANDS	3310 // => tempest_does_not_untap_land 2011d3e
Thalakos Lowlands	""
Land
|T: Add |C.
|T: Add |W or |U. ~ doesn't untap during your next untap step. */

int card_thalakos_mistfolk(int player, int card, event_t event){
	/* CARD_ID_THALAKOS_MISTFOLK	3311
	Thalakos Mistfolk	|2|U
	Creature - Thalakos Illusion 2/1
	Shadow (This creature can block or be blocked by only creatures with shadow.)
	|U: Put ~ on top of its owner's library. */

	shadow(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance( player, card );
		if( in_play(instance->parent_controller, instance->parent_card) ){
			put_on_top_of_deck(instance->parent_controller, instance->parent_card);
		}
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_U(1), 0, NULL, NULL);
}

int card_trumpeting_armodon(int player, int card, event_t event){
	/* CARD_ID_TRUMPETING_ARMODON	3319
	Trumpeting Armodon	|3|G
	Creature - Elephant 3/3
	|1|G: Target creature blocks ~ this turn if able. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			target_must_block_me(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_XG(1,1), 0, &td,
										"Select target creature that will be forced to block this.");
}

int card_twitch(int player, int card, event_t event){
	/* CARD_ID_TWITCH	3320
	Twitch	|2|U
	Instant
	You may tap or untap target artifact, creature, or land.
	Draw a card. */

	if (!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_LAND);
	td.preferred_controller = ANYBODY;

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			twiddle(player, card, 0);
			draw_a_card(player);
		 }
		 kill_card(player, card, KILL_DESTROY);
	}

	int rval = generic_spell(player, card, event, GS_CAN_TARGET, &td, "TWIDDLE", 1, NULL);

	if (event == EVENT_CAST_SPELL && affect_me(player, card) && player == AI && cancel != 1)
		ai_modifier_twiddle(player, card, 0);

	return rval;
}

/* CARD_ID_VEC_TOWNSHIPS	3322 // => tempest_does_not_untap_land 2011d3e
Vec Townships	""
Land
|T: Add |C.
|T: Add |G or |W. ~ doesn't untap during your next untap step. */

/* CARD_ID_VOLRATHS_CURSE	3326
Volrath's Curse	|1|U
Enchantment - Aura
Enchant creature
Enchanted creature can't attack or block, and its activated abilities can't be activated.
 That creature's controller may sacrifice a permanent for that player to ignore this effect until end of turn.
|1|U: Return ~ to its owner's hand. */

int card_warmth(int player, int card, event_t event){
	/* CARD_ID_WARMTH	3328
	Warmth	|1|W
	Enchantment
	Whenever an opponent casts a |Sred spell, you gain 2 life. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_RED);
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY )
		gain_life(player, 2);
	
	return global_enchantment(player, card, event);
}

int card_watchdog(int player, int card, event_t event){
	/* CARD_ID_WATCHDOG	3330
	Watchdog	|3
	Artifact Creature - Dog 1/2
	~ blocks each combat if able.
	As long as ~ is untapped, all creatures attacking you get -1/-0. */

	block_if_able(player, card, event);

	if( in_play(player, card) && ! is_tapped(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		if( event == EVENT_POWER && affected_card_controller == 1-player && is_attacking(affected_card_controller, affected_card) ){
			event_result--;
		}
	}
	return 0;
}

/* CARD_ID_WHIM_OF_VOLRATH	3331
Whim of Volrath	|U
Instant
Buyback |2 (You may pay an additional |2 as you cast this spell. If you do, put this card into your hand as it resolves.)
Change the text of target permanent by replacing all instances of one color word with another or one basic land type with another until end of turn.
(For example, you may change "nonred creature" to "nongreen creature" or "plainswalk" to "swampwalk.") */

int card_bandage(int player, int card, event_t event){ // prevention shield instant and Manalink way~
	/* CARD_ID_BANDAGE	3340
	Bandage	|W
	Instant
	Prevent the next 1 damage that would be dealt to any target this turn.
	Draw a card. */

	if (!IS_GS_EVENT(player, card, event))
	return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.preferred_controller = player;
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_CAST ){
	  int gaa_pre = generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
	  return ! gaa_pre ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t* instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select any target to prevent the next 1 damage to it", 1, NULL);
	}

	if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  prevent_the_next_n_damage(player, card, inst->targets[0].player, inst->targets[0].card, 1, 0, 0, 0);
		  draw_a_card(player);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}
