#include "manalink.h"

static int allosaurus_legacy(int player, int card, event_t event){
	attached_set_pt(player, card, event, 5, 5);
	attached_is_additional_subtype(player, card, event, SUBTYPE_DINOSAUR);
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_allosaurus_shepherd(int player, int card, event_t event){
	/* CARD_ID_ALLOSAURUS_SHEPHERD	21711
	Allosaurus Shepherd	|G
	Creature - Elf Shaman 1/1
	~ can't be countered.
	|SGreen spells you control can't be countered.
	|4|G|G: Until end of turn, each Elf creature you control has base power and toughness 5/5 and becomes a Dinosaur in addition to its other creature types.
	*/
	cannot_be_countered(player, card, event);
	test_definition_t test;
	default_test_definition(&test, TYPE_ANY);
	test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
	type_uncounterable(player, card, event, player, TYPE_NONE, &test);

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int c;
		for(c=0;c<active_cards_count[player];c++)
			if( is_what(player, c, TYPE_CREATURE) && has_subtype(player, c, SUBTYPE_ELF) )
				create_targetted_legacy_effect(player, card, &allosaurus_legacy, player, c);
	}
	return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XG(4, 2), 0, NULL, NULL);
}

int card_archaeomender(int player, int card, event_t event){
	/* CARD_ID_ARCHAEOMENDER	21712
	Archaeomender	|2|U
	Creature - Human Wizard 2/3
	When ~ enters the battlefield, return target artifact card from your graveyard to your hand.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT, "Select target artifact card.");
		if( count_graveyard_by_type(player, TYPE_ARTIFACT) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
		}
	}

	return 0;
}

int card_blessed_sanctuary(int player, int card, event_t event){
	/* CARD_ID_BLESSED_SANCTUARY	21713
	Blessed Sanctuary	|3|W|W
	Enchantment
	Prevent all noncombat damage that would be dealt to you and creatures you control.
	Whenever a nontoken creature enters the battlefield under your control, create a 2/2 |Swhite Unicorn creature token.
	*/
	card_instance_t* damage = noncombat_damage_being_prevented(event);
	if (damage && damage->damage_target_player == player ){
		int amount = damage->info_slot;
		prevent_damage(affected_card_controller, affected_card, amount);
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = F1_NO_TOKEN;
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY	, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_UNICORN);
	}

	return global_enchantment(player, card, event);
}

	/* CARD_ID_BRANCHING_EVOLUTION	21714
	Branching Evolution	|2|G
	Enchantment
	If one or more +1/+1 counters would be put on a creature you control, twice that many +1/+1 counters are put on that creature instead.
	*/

int card_brightmare(int player, int card, event_t event){
	/* CARD_ID_BRIGHTMARE	21715
	Brightmare	|2|W
	Creature - Unicorn 2/3
	When ~ enters the battlefield, tap up to one target creature. You gain life equal to that creature's power.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.preferred_controller = 1-player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) )
		{
			tap_card(instance->targets[0].player, instance->targets[0].card);
			gain_life(player, get_toughness(instance->targets[0].player, instance->targets[0].card));
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_bruvac_the_grandiloquent(int player, int card, event_t event){
	/* CARD_ID_BRUVAC_THE_GRANDILOQUENT	21716
	Bruvac the Grandiloquent	|2|U
	Legendary Creature - Human Advisor 1/4
	If an opponent would mill one or more cards, they mill twice that many cards instead. (To mill a card, a player puts the top card of their library into their graveyard.)
	*/
	check_legend_rule(player, card, event);
	enable_xtrigger_flags |= ENABLE_XTRIGGER_REPLACE_MILL;
	if( xtrigger_condition() == XTRIGGER_REPLACE_MILL_CARDS && affect_me(player, card) && reason_for_trigger_controller == player &&
			trigger_cause_controller == 1-player && replace_milled > 0  && !is_humiliated(player, card, AL_TRIG) ){
		if( event == EVENT_TRIGGER )
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if( event == EVENT_RESOLVE_TRIGGER )
			replace_milled *= 2;

	}

	return 0;
}

int card_chained_brute(int player, int card, event_t event){
	/* CARD_ID_CHAINED_BRUTE	21717
	Chained Brute	|1|R
	Creature - Devil 4/3
	~ doesn't untap during your untap step.
	|1, Sacrifice another creature: Untap ~. Activate this ability only during your turn.
	*/
	does_not_untap(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *inst = get_card_instance(player, card);
		untap_card(inst->parent_controller, inst->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET | GAA_IN_YOUR_TURN, MANACOST_X(1), 0, NULL, NULL);
}

int card_corsair_captain(int player, int card, event_t event){
	/* CARD_ID_CORSAIR_CAPTAIN	21718
	Corsair Captain	|2|U
	Creature - Human Pirate 2/2
	When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
	Other Pirates you control get +1/+1.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}
	boost_subtype(player, card, event, SUBTYPE_PIRATE, 1, 1, KEYWORD_0, SP_KEYWORD_0, BCT_CONTROLLER_ONLY);
	return 0;
}

int card_emiel_the_blessed(int player, int card, event_t event){
	/* CARD_ID_EMIEL_THE_BLESSED	21719
	Emiel the Blessed	|2|W|W
	Legendary Creature - Unicorn 4/4
	|3: Exile another target creature you control, then return it to the battlefield under its owner's control.
	Whenever another creature enters the battlefield under your control, you may pay |GW. If you do, put a +1/+1 counter on it. If it's a Unicorn, put two +1/+1 counters on it instead. (|GW can be paid with either |G or |W.)
	*/
	check_legend_rule(player, card, event);
	if(	trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && player == reason_for_trigger_controller ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		if( has_mana_hybrid(player, 1, COLOR_GREEN, COLOR_WHITE, 0) &&
			charge_mana_hybrid_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, 1, COLOR_GREEN, COLOR_WHITE, 0) )
		{
			add_1_1_counters(player, card, trigger_cause_controller, trigger_cause, has_subtype(trigger_cause_controller, trigger_cause, SUBTYPE_UNICORN) ? 2 : 1 );
		}
	}
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.special = TARGET_SPECIAL_NOT_ME;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *inst = get_card_instance( player, card );
		if(valid_target(&td))
			blink_effect(inst->targets[0].player, inst->targets[0].card, 0);
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "ASHNODS_BATTLEGEAR");
}

int card_immolating_gyre(int player, int card, event_t event){
	/* CARD_ID_IMMOLATING_GYRE	21720
	Immolating Gyre	|4|R|R
	Sorcery
	~ deals X damage to each creature and planeswalker you don't control, where X is the number of instant and sorcery cards in your graveyard.
	*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		new_damage_all(player, card, 1-player, count_graveyard_by_type(player, TYPE_SPELL), NDA_ALL_CREATURES | NDA_ALL_PWS, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_inniaz_the_gale_force(int player, int card, event_t event){
	/* CARD_ID_INNIAZ_THE_GALE_FORCE	21721
	Inniaz, the Gale Force	|3|U|U
	Legendary Creature - Djinn 4/4
	Flying
	|2|WU: Attacking creatures with flying get +1/+1 until end of turn. (|WU can be paid with either |W or |U.)
	Whenever three or more creatures you control with flying attack, each player gains control of a nonland permanent of your choice controlled by the player to their right.
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.keyword = KEYWORD_FLYING;
		test.qty = 3;
		store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.illegal_abilities = 0;

		DECL_INST();

		APNAP(p,{
			td.allowed_controller = p;
			td.allow_cancel = 0;
			char buffer[150];
			if (ai_is_speculating == 1)
				buffer[0] = 0;
			else{
				if( p == player )
					scnprintf(buffer, 150, "Select a nonland permanent you control");
				else
					scnprintf(buffer, 150, "Select a nonland permanent controlled by %s", opponent_name);
			}
			if( can_target(&td) && new_pick_target(&td, buffer, p, GS_LITERAL_PROMPT) ){}
		});
		APNAP(p,{
			td.allowed_controller = 1-p;
			if( validate_target(player, card, &td, 1-p) )
				give_control(player, card, inst->targets[1-p].player, inst->targets[1-p].card);
		});
		inst->number_of_targets = 0;
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 2, 0, 0, 0, 0, 1);
		if( has_mana_hybrid(player, 1, COLOR_WHITE, COLOR_BLUE, c1) ){
			return generic_activated_ability(player, card, event,
											GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
		}
	}

	if(event == EVENT_ACTIVATE ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 2, 0, 0, 0, 0, 1);
		charge_mana_hybrid(player, card, 1, COLOR_WHITE, COLOR_BLUE, c1);
		if( spell_fizzled != 1 ){
			return generic_activated_ability(player, card, event,
											GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.keyword = KEYWORD_FLYING;
		test.state = STATE_ATTACKING;
		pump_creatures_until_eot_merge_pt(player, card, current_turn, 1, 1, &test);
	}

	return 0;
}

static int kels_fight_fixer_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_KELS_FIGHT_FIXER ){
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
			if( get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE ){
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				count_for_gfp_ability(player, card, event, player, 0, &test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while( amount && has_mana_hybrid(player, 1, COLOR_BLUE, COLOR_BLACK, 0) ){
			if( charge_mana_hybrid_while_resolving(player, card, event, 1, COLOR_BLUE, COLOR_BLACK, 0) ){
				draw_a_card(player);
				amount--;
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
int card_kels_fight_fixer(int player, int card, event_t event){
	/* CARD_ID_KELS_FIGHT_FIXER	21722
	Kels, Fight Fixer	|2|B|B
	Legendary Creature - Azra Warlock 4/3
	Menace
	Whenever you sacrifice a creature, you may pay |UB. If you do, draw a card. (|UB can be paid with either |U or |B.)
	|1, Sacrifice a creature: ~ gains indestructible until end of turn.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == kels_fight_fixer_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &kels_fight_fixer_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY
			&& get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		count_for_gfp_ability(player, card, event, player, 0, &test);
	}

	card_instance_t *instance = get_card_instance(player, card);
	if( instance->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
		int amount = BYTE0(result);
		while( amount && has_mana_hybrid(player, 1, COLOR_BLUE, COLOR_BLACK, 0) ){
			if( charge_mana_hybrid_while_resolving(player, card, event, 1, COLOR_BLUE, COLOR_BLACK, 0) ){
				draw_a_card(player);
				amount--;
			}
			else{
				break;
			}
		}
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								KEYWORD_0, SP_KEYWORD_INDESTRUCTIBLE);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE, MANACOST_X(1), 0, NULL, NULL);
}

int card_lightning_phoenix(int player, int card, event_t event){
	/* CARD_ID_LIGHTNING_PHOENIX	21723	-> CARD_ID_IRON_BARB_HELLION
	Lightning Phoenix	|2|R
	Creature - Phoenix 2/2
	Flying, haste
	~ can't block.
	At the beginning of your end step, if an opponent was dealt 3 or more damage this turn, you may pay |R. If you do, return ~ from your graveyard to the battlefield.
	*/

	haste(player, card, event);
	cannot_block(player, card, event);

	if( event == EVENT_GRAVEYARD_ABILITY_EOT ){
		if( get_trap_condition(1-player, TRAP_DAMAGE_TAKEN) >= 3 && has_mana(player, COLOR_RED, 1) ){
			int choice = do_dialog(player, player, card, -1, -1," Return Lightning Phoenix\n Do not return Lightning Phoenix", 0);
			if( choice == 0 ){
				charge_mana(player, COLOR_RED, 1);
				if( spell_fizzled != 1 && ! grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_GRAVE) ){
					remove_state(player, card, STATE_INVISIBLE);
					put_into_play(player, card);
					return -1;
				}
			}
		}
	}
	return 0;
}

	/* CARD_ID_LIGHTNING_VISIONARY	21724 -> 0x200ce74 card_jeskai_windscout
	Lightning Visionary	|1|R
	Creature - Minotaur Shaman 2/1
	Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
	*/

int card_lightning_core_excavator(int player, int card, event_t event){
	/* CARD_ID_LIGHTNING_CORE_EXCAVATOR	21725
	Lightning-Core Excavator	|1
	Artifact Creature - Golem 0/3
	|5, |T, Sacrifice ~: It deals 3 damage to any target.
	*/
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if(valid_target(&td))
			damage_target0(player, card, 3);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(5), 0, &td, "TARGET_ANY");
}

int card_living_lightning(int player, int card, event_t event){
	/* CARD_ID_LIVING_LIGHTNING	21726
	Living Lightning	|3|R
	Creature - Elemental Shaman 3/2
	When ~ dies, return target instant or sorcery card from your graveyard to your hand.
	*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		if( count_graveyard_by_type(player, TYPE_SPELL) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		}
	}
	return 0;
}

int card_muxus_goblin_grandee(int player, int card, event_t event){
	/* CARD_ID_MUXUS_GOBLIN_GRANDEE	21727
	Muxus, Goblin Grandee	|4|R|R
	Legendary Creature - Goblin Noble 4/4
	When ~ enters the battlefield, reveal the top six cards of your library. Put all Goblin creature cards with converted mana cost 5 or less from among them onto the battlefield and the rest on the bottom of your library in a random order.
	Whenever ~ attacks, it gets +1/+1 until end of turn for each other Goblin you control.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int *deck = deck_ptr[player];
		int amount = MIN(6, count_deck(player));
		if( amount > 0 ){
			show_deck( HUMAN, deck, amount, "Here's the first 6 card of your deck", 0, str_Done );
			int i, to_look = amount;
			for(i=to_look-1; i>=0; i--){
				int iid = deck[i];
				if( is_what( -1, iid, TYPE_CREATURE) && has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_GOBLIN) && get_cmc_by_internal_id(iid) <= 5 ){
					int card_added = add_card_to_hand(player, iid);
					put_into_play(player, card_added);
					remove_card_from_deck(player, i);
					amount--;
				}
			}
			put_top_x_on_bottom_in_random_order(player, amount);
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.subtype = SUBTYPE_GOBLIN;
		test.not_me = 1;

		int n = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
		pump_until_eot(player, card, player, card, n, n);
	}
	return 0;
}

int card_neyith_of_the_dire_hunt(int player, int card, event_t event){
	/* CARD_ID_NEYITH_OF_THE_DIRE_HUNT	21728
	Neyith of the Dire Hunt	|2|G|G
	Legendary Creature - Human Warrior 3/3
	Whenever one or more creatures you control fight or become blocked, draw a card.
	At the beginning of combat on your turn, you may pay |2|RG. If you do, double target creature's power until end of turn. That creature must be blocked this combat if able. (|RG can be paid with either |R or |G.)
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_FIGHT && affected_card_controller == player )
		draw_a_card(player);

	if( event == EVENT_DECLARE_BLOCKERS && current_turn == player ){
		int count;
		for(count = active_cards_count[player]-1; count > -1; count--){
			if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) && is_attacking(player, count) )
			{
				int amount = count_my_blockers(player, count);
				if( amount > 0 ){
					draw_cards(player, amount);
				}
			}
		}
	}

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && !is_humiliated(player, card, AL_TRIG) && current_turn == player){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		if( can_target(&td) ){
			int c1 = get_cost_mod_for_activated_abilities(player, card, MANACOST_XG(2, 1));
			if( has_mana_hybrid(player, 1, COLOR_RED, COLOR_GREEN, c1) ){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_DISPLAY_FOR_AI, DLG_NO_CANCEL,
									"Double a creature's power", 1, 15*(player_has_legal_attacker(player)+1),
									"Pass", 1, 1);
				if( choice == 1 ){
					charge_mana_hybrid(player, card, 1, COLOR_RED, COLOR_GREEN, c1);
					if( spell_fizzled != 1 ){
						new_pick_target(&td, "TARGET_CREATURE", 0, 1);
						if( spell_fizzled != 1 ){
							card_instance_t* inst = get_card_instance(player, card);
							pump_ability_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, get_power(inst->targets[0].player, inst->targets[0].card), 0, KEYWORD_0, SP_KEYWORD_MUST_BE_BLOCKED);
						}
					}
				}
			}
		}
	}
	return 0;
}

int card_nocturnal_feeder(int player, int card, event_t event){
	/* CARD_ID_NOCTURNAL_FEEDER	21729
	Nocturnal Feeder	|2|B
	Creature - Vampire Rogue 2/1
	Flying
	When ~ dies, each opponent loses 2 life and you gain 2 life.
	*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		lose_life(1-player, 2);
		gain_life(player, 2);
	}
	return 0;
}

int card_ormos_archive_keeper(int player, int card, event_t event){
	/* CARD_ID_ORMOS_ARCHIVE_KEEPER	21730
	Ormos, Archive Keeper	|4|U|U
	Legendary Creature - Sphinx 5/5
	Flying
	If you would draw a card while your library has no cards in it, instead put five +1/+1 counters on ~.
	|1|U|U, Discard three cards with different names: Draw five cards.
	*/
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_REPLACE_CARD_DRAW && affect_me(player, card) &&
		reason_for_trigger_controller == player && !suppress_draw && ! is_humiliated(player, card, AL_STATIC) )
	{
		int trig = 0;
		int * deck = deck_ptr[player];
		if( deck[0] == -1 ){
			trig = 1;
		}
		if( trig == 1 ){
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					add_1_1_counters(player, card, player, card, 5);
					suppress_draw = 1;
			}
		}
	}
	if( !IS_GAA_EVENT(event) )
		return 0;

	iid_t searched[2][3] = {{-1, -1, -1}, {-1, -1, -1}};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XU(1, 2), 0, NULL, NULL) ){
			int i, count = 0;
			for(i=0;i<active_cards_count[player];i++){
				if( in_hand(player, i) && test_not_in_array(get_original_internal_card_id(player, i), (intptr_t)searched[0], -1, -1) ){
					count++;
					if( count == 3 )
						return 1;
					searched[0][count] = get_original_internal_card_id(player, i);
				}
			}
		}
		return 0;
	}

	if( event == EVENT_ACTIVATE ){

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		test.value_for_special_selection_function = (intptr_t)searched[0];
		test.special_selection_function = test_not_in_array;
		test.zone = TARGET_ZONE_HAND;
		test.id = cards_data[iid_draw_a_card].id;
		test.id_flag = DOESNT_MATCH;


		int i, selected, num_chosen = 0;

		int hand_copy[2][hand_count[player]];
		int hc = 0;

		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && in_hand(p, c) ){
										hand_copy[0][hc] = get_original_internal_card_id(p, c);
										hand_copy[1][hc] = c;
										hc++;
									}
								}
		);

		if( ! hc ){
			return 0;
		}

		for(i = 0; i < 3; i++){
			selected = select_card_from_zone(player, player, hand_copy[0], hc, 0, AI_FIRST_FOUND, -1, &test);
			if( selected > -1 && searched[1][0] != selected && searched[1][1] != selected ){
				searched[0][i] = hand_copy[0][selected];
				searched[1][i] = hand_copy[1][selected];
				hand_copy[0][selected] = iid_draw_a_card;
				num_chosen++;
			}
			else break;
		}
		if( num_chosen < 3 ){
			spell_fizzled = 1;
			return 0;
		}
		generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XU(1, 2), 0, NULL, NULL);
		if( spell_fizzled != 1 )
			for(i = 0; i < 3; i++)
				discard_card(player, searched[1][i]);
		else
			return 0;

		return 1;
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		draw_cards(player, 5);

	return 0;
}

int card_release_the_dogs(int player, int card, event_t event){
	/* CARD_ID_RELEASE_THE_DOGS	21731
	Release the Dogs	|3|W
	Sorcery
	Create four 1/1 |Swhite Dog creature tokens.
	*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DOG, &token);
		token.color_forced = COLOR_TEST_WHITE;
		token.qty = 4;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_scholar_of_the_lost_trove(int player, int card, event_t event){
	/* CARD_ID_SCHOLAR_OF_THE_LOST_TROVE	21732
	Scholar of the Lost Trove	|5|U|U
	Creature - Sphinx 5/5
	Flying
	When ~ enters the battlefield, you may cast target instant, sorcery, or artifact card from your graveyard without paying its mana cost. If an instant or sorcery spell cast this way would be put into your graveyard this turn, exile it instead.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL | TYPE_ARTIFACT);
		int selected;
		if( ( selected = new_select_target_from_grave(player, card, player, SFG_0, AI_MAX_CMC, &test, 0)) != -1 )
			play_card_in_grave_for_free_and_exile_it(player, player, selected);
	}
	return 0;
}

int card_sethron_hurloon_general(int player, int card, event_t event){
	/* CARD_ID_SETHRON_HURLOON_GENERAL	21733
	Sethron, Hurloon General	|3|R|R
	Legendary Creature - Minotaur Warrior 4/4
	Whenever ~ or another nontoken Minotaur enters the battlefield under your control, create a 2/3 |Sred Minotaur creature token.
	|2|BR: Minotaurs you control get +1/+0 and gain menace and haste until end of turn. (|BR can be paid with either |B or |R.)
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.subtype = SUBTYPE_MINOTAUR;
		test.type_flag = F1_NO_TOKEN;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_MINOTAUR);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 2, 1, 0, 0, 0, 0);
		if( has_mana_hybrid(player, 1, COLOR_BLACK, COLOR_RED, c1) ){
			return generic_activated_ability(player, card, event,
											GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 2, 1, 0, 0, 0, 0);
		charge_mana_hybrid(player, card, 1, COLOR_BLACK, COLOR_RED, c1);
		if( spell_fizzled != 1 ){
			return generic_activated_ability(player, card, event,
											GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		pump_subtype_until_eot(player, card, player, SUBTYPE_MINOTAUR, 1, 0, KEYWORD_0, SP_KEYWORD_MENACE | SP_KEYWORD_HASTE);

	return 0;
}

static int spiteful_prankster_legacy(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SPITEFUL_PRANKSTER ){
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
						return 0;
					}
				}
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				count_for_gfp_ability(player, card, event, ANYBODY, 0, &this_test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t *inst = get_card_instance(player, card);

		while( amount ){
			if( can_target(&td) && new_pick_target(&td, "TARGET_ANY", 1, 0) ){
				damage_creature(inst->targets[1].player, inst->targets[1].card, 1, player, card);
				inst->number_of_targets = 0;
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
int card_spiteful_prankster(int player, int card, event_t event){
	/* CARD_ID_SPITEFUL_PRANKSTER	21734
	Spiteful Prankster	|2|R
	Creature - Devil 3/2
	As long as it's your turn, ~ has first strike.
	Whenever another creature dies, ~ deals 1 damage to target player or planeswalker.
	*/

	if( event == EVENT_ABILITIES && affect_me(player, card) && current_turn == player )
		event_result |= KEYWORD_FIRST_STRIKE;

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == spiteful_prankster_legacy ){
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
			int legacy = create_targetted_legacy_effect(player, card, &spiteful_prankster_legacy, player, card);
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
		this_test.not_me = 1;
		count_for_gfp_ability(player, card, event, ANYBODY, 0, &this_test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
			td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
			td.allow_cancel = 0;

			card_instance_t *inst = get_card_instance(player, card);

			while( amount ){
					if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
						damage_target0(player, card, 1);
						inst->number_of_targets = 0;
					}
					amount--;
			}
		}
	}

	return 0;
}

int card_steel_plume_marshal(int player, int card, event_t event){
	/* CARD_ID_STEEL_PLUME_MARSHAL	21735
	Steel-Plume Marshal	|3|W|W
	Creature - Bird Soldier 3/3
	Flying
	Whenever ~ attacks, other attacking creatures you control with flying get +2/+2 until end of turn.
	*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.keyword = KEYWORD_FLYING;
		test.state = STATE_ATTACKING;
		test.not_me = 1;

		pump_creatures_until_eot_merge_pt(player, card, player, 2, 2, &test);
	}
	return 0;
}

int card_stone_haven_pilgrim(int player, int card, event_t event){
	/* CARD_ID_STONE_HAVEN_PILGRIM	21736
	Stone Haven Pilgrim	|1|W
	Creature - Kor Cleric 2/2
	Whenever ~ attacks, if you control an artifact or enchantment, ~ gets +1/+1 and gains lifelink until end of turn.
	*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY && check_battlefield_for_subtype(player, TYPE_ARTIFACT | TYPE_ENCHANTMENT, -1))
		pump_ability_until_eot(player, card, player, card, 1, 1, KEYWORD_0, SP_KEYWORD_LIFELINK);

	if( (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST) && current_turn == player && current_phase <= PHASE_DECLARE_ATTACKERS
			&& check_battlefield_for_subtype(player, TYPE_ARTIFACT | TYPE_ENCHANTMENT, -1) && !is_humiliated(player, card, AL_TRIG) )
		return 1;

	return 0;
}

	/* CARD_ID_SUPPLY_RUNNERS	21737 -> 0x200f999 Ridgescale Tusker
	Supply Runners	|4|W
	Creature - Dog 2/2
	When ~ enters the battlefield, put a +1/+1 counter on each other creature you control.
	*/

int thriving_land(int player, int card, event_t event){
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		card_instance_t* inst = get_card_instance(player, card);
		color_t ai_clr = get_deck_color(player, player);
		color_test_t clrs = (COLOR_TEST_ANY_COLORED & ~get_sleighted_color_test(player, card, inst->card_color));	// This will never not be right, right?
		color_t chosen = choose_a_color_from(player, ai_clr, clrs);
		create_card_name_legacy(player, card, CARD_ID_BLACK+(chosen-1));
		inst->info_slot = color_to_color_test(chosen);
	}
	return plain_mana_producer_tapped(player, card, event);
}

	/* CARD_ID_THRIVING_BLUFF	21738
	Thriving Bluff	""
	Land
	~ enters the battlefield tapped.
	As ~ enters the battlefield, choose a color other than |Sred.
	|T: Add |R or one mana of the chosen color.
	*/

	/* CARD_ID_THRIVING_GROVE	21739
	Thriving Grove	""
	Land
	~ enters the battlefield tapped.
	As ~ enters the battlefield, choose a color other than |Sgreen.
	|T: Add |G or one mana of the chosen color.
	*/

	/* CARD_ID_THRIVING_HEATH	21740
	Thriving Heath	""
	Land
	~ enters the battlefield tapped.
	As ~ enters the battlefield, choose a color other than |Swhite.
	|T: Add |W or one mana of the chosen color.
	*/

	/* CARD_ID_THRIVING_ISLE	21741
	Thriving Isle	""
	Land
	~ enters the battlefield tapped.
	As ~ enters the battlefield, choose a color other than |Sblue.
	|T: Add |U or one mana of the chosen color.
	*/

	/* CARD_ID_THRIVING_MOOR	21742
	Thriving Moor	""
	Land
	~ enters the battlefield tapped.
	As ~ enters the battlefield, choose a color other than |Sblack.
	|T: Add |B or one mana of the chosen color.
	*/

int card_tinybones_trinket_thief(int player, int card, event_t event){
	/* CARD_ID_TINYBONES_TRINKET_THIEF	21743
	Tinybones, Trinket Thief	|1|B
	Legendary Creature - Skeleton Rogue 1/2
	At the beginning of each end step, if an opponent discarded a card this turn, you draw a card and you lose 1 life.
	|4|B|B: Each opponent with no cards in hand loses 10 life.
	*/
	check_legend_rule(player, card, event);
	if( eot_trigger(player, card, event) && get_trap_condition(1-player, TRAP_DISCARDED_CARDS) ){
		draw_a_card(player);
		lose_life(player, 1);
	}
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION )
		if(hand_count[1-player] == 0)
			lose_life(1-player, 10);
	return generic_activated_ability(player, card, event, 0, MANACOST_XB(4, 2), 0, NULL, NULL);
}

int card_towering_titan(int player, int card, event_t event){
	/* CARD_ID_TOWERING_TITAN	21744
	Towering Titan	|4|G|G
	Creature - Giant 0/0
	~ enters the battlefield with X +1/+1 counters on it, where X is the total toughness of other creatures you control.
	Sacrifice a creature with defender: All creatures gain trample until end of turn.
	*/
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, get_toughness_sum(player));

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_creatures_until_eot_no_repeat(player, card, ANYBODY, 0, KEYWORD_TRAMPLE, SP_KEYWORD_0, NULL);
	}
	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.keyword = KEYWORD_DEFENDER;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_NONE,
													MANACOST0, 0, NULL, NULL, TYPE_CREATURE, &test, SARV_0);
}

int card_trusty_retriever(int player, int card, event_t event){
	/* CARD_ID_TRUSTY_RETRIEVER	21745
	Trusty Retriever	|3|W
	Creature - Dog 2/3
	When ~ enters the battlefield, choose one -
	* Put a +1/+1 counter on ~.
	* Return target artifact or enchantment card from your graveyard to your hand.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_AUTOCHOOSE_IF_1,
							"Add a +1/+1 counter", 1, 5,
							"Retrieve a card", count_graveyard_by_type(player, TYPE_ARTIFACT | TYPE_ENCHANTMENT) && !graveyard_has_shroud(player), 5);
		if( choice == 1 ){
			add_1_1_counter(player, card, player, card);
		}
		if( choice == 2 ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ARTIFACT | TYPE_ENCHANTMENT,
										"Select target artifact or enchantment card.");
			if (new_special_count_grave(player, &this_test) > 0 && !graveyard_has_shroud(player)
			   ){
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
			}
		}
	}

	return 0;
}

	/* CARD_ID_UNICORN	21746
	Unicorn	""(token)
	Creature - Unicorn 2/2
	*/

int card_witch_of_the_moors(int player, int card, event_t event){
	/* CARD_ID_WITCH_OF_THE_MOORS	21747
	Witch of the Moors	|3|B|B
	Creature - Human Warlock 4/4
	Deathtouch
	At the beginning of your end step, if you gained life this turn, each opponent sacrifices a creature and you return up to one target creature card from your graveyard to your hand.
	*/
	deathtouch(player, card, event);
	if( eot_trigger(player, card, event) && current_turn == player && get_trap_condition(player, TRAP_LIFE_GAINED) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		if (any_in_graveyard_by_type(player, TYPE_CREATURE))
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
	}
	return 0;
}

void make_devil(int s_player, int s_card, int t_player, int qty, int sleight);
int card_zurzoth_chaos_rider(int player, int card, event_t event){
	/* CARD_ID_ZURZOTH_CHAOS_RIDER	21748
	Zurzoth, Chaos Rider	|2|R
	Legendary Creature - Devil 2/3
	Whenever an opponent draws their first card each turn, if it's not their turn, you create a 1/1 |Sred Devil creature token with "When this creature dies, it deals 1 damage to any target."
	Whenever one or more Devils you control attack one or more players, you and those players each draw a card, then discard a card at random.
	*/
	check_legend_rule(player, card, event);
	if( card_drawn_trigger(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY) && current_turn != 1-player && cards_drawn_this_turn[1-player] == 1 )
		make_devil(player, card, player, 1, 1);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_DEVIL;
		store_attackers(player, card, event, 0, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		APNAP(p,{	draw_cards(p, 1);
					discard(p, DISC_RANDOM, player);
				});
	}
	return 0;
}