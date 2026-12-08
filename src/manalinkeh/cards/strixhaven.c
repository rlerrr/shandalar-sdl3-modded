#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * Please change the comment if they're enabled. */
// Stumps - unused; reclaim code addresses

// Functions
static void make_pest(int player, int card, int amount){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_PEST, &token);
	token.color_forced = COLOR_TEST_BLACK | COLOR_TEST_GREEN;
	token.pow = token.tou = 1;
	token.qty = amount;
	token.special_infos = 66;
	generate_token(&token);
}

static void make_fractal(int player, int card, int amount, int number_of_p1_p1_counters){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_FRACTAL, &token);
	token.color_forced = COLOR_TEST_BLUE | COLOR_TEST_GREEN;
	token.qty = amount;
	token.action = TOKEN_ACTION_ADD_COUNTERS;
	token.action_argument = number_of_p1_p1_counters;
	SET_HIWORD(token.action_argument) = COUNTER_P1_P1;
	generate_token(&token);
}

static void make_inkling(int player, int card, int amount, int action){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_INKLING, &token);
	token.pow = 2;
	token.tou = 1;
	token.key_plus = KEYWORD_FLYING;
	token.color_forced = COLOR_TEST_BLACK | COLOR_TEST_WHITE;
	token.qty = amount;
	token.action = action;
	generate_token(&token);
}

static void make_elemental(int player, int card, int amount){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
	token.pow = token.tou = 4;
	token.color_forced = COLOR_TEST_BLUE | COLOR_TEST_RED;
	token.qty = amount;
	generate_token(&token);
}

static void make_spirit_strixhaven(int player, int card, int amount){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_SPIRIT, &token);
	token.pow = 3;
	token.tou = 2;
	token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_RED;
	token.qty = amount;
	generate_token(&token);
}

static void learn(int player, int card){
// You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.

	int skip = 0;
	if( ! (player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
		const int *grave = get_grave(player);
		int i = 0;
		while( grave[i] != -1 ){
				if( cards_data[get_grave(player)[i]].id == CARD_ID_RETRIEVER_PHOENIX  ){
					int choice = DIALOG(player, card, EVENT_RESOLVE_SPELL, DLG_RANDOM, DLG_NO_STORAGE,
											"Retrieve Retriever Phoenix", 1, 20,
											"Learn as normal", 1, 5);
					if( choice == 1 ){
						int iid = get_grave(player)[i];
						add_card_to_hand(player, iid);
						remove_card_from_grave(player, i);
						skip = 1;
					}
				}
				i++;
		}
	}

	if( skip )
		return;

	int choice = DIALOG(player, card, EVENT_RESOLVE_SPELL, DLG_RANDOM, DLG_NO_STORAGE,
							"Get a Lesson", 1, 10,
							"Discard & Draw", hand_count[player], 10,
							"Do nothing", 1, 1);
	if( choice == 1 ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Choose a Lesson card.");
		test.subtype = SUBTYPE_LESSON;
		int iid = new_card_from_list(player, 5, &test);
		int card_added = add_card_to_hand(player, iid);
		reveal_card(player, card, player, card_added);
		update_rules_engine(check_card_for_rules_engine(iid));
	}
	if( choice == 2 ){
		discard(player, 0, player);
		draw_cards(player, 1);
	}
}

// Cards

/* CARD_ID_ACADEMIC_DISPUTE	22574
Academic Dispute	|R
Instant
Target creature blocks this turn if able. You may have it gain reach until end of turn.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

static int academic_probation_legacy(int player, int card, event_t event){
	card_instance_t* inst;
	if( event == EVENT_ABILITIES && (inst = get_card_instance( player, card ))->damage_target_player > -1 && affect_me(inst->damage_target_player, inst->damage_target_card) ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		disable_all_activated_abilities(p, c, 1);
		cannot_attack(p, c, event);
		cannot_block(p, c, event);
	}
	if( event == EVENT_CAN_SKIP_TURN && current_turn == player ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int card_academic_probation(int player, int card, event_t event){
/* CARD_ID_ACADEMIC_PROBATION	22575
Academic Probation	|1|W
Sorcery - Lesson
Choose one -
* Choose a nonland card name. Opponents can't cast spells with the chosen name until your next turn.
* Choose target nonland permanent. Until your next turn, it can't attack or block, and its activated abilities can't be activated. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
								"Name a card", 1, 10,
								"Target a permanent", can_target(&td), 20);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->mode & 2 ){
			new_pick_target(&td, "Select target nonland permanent.", 0, 1 | GS_LITERAL_PROMPT);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( instance->mode & 1 ){
			int csvid = -1;
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select nonland card name.");
			this_test.type_flag = DOESNT_MATCH;
			while( csvid == -1 )
				csvid = name_a_card(player, 1-player, &this_test, 3);
			int se_card = target_player_cant_cast_csvid(player, card, 1-player, csvid);
			if( se_card > -1 ){
				card_instance_t *se = get_card_instance(player, se_card);
				add_flag_to_special_effect(player, se_card, SE_UNTIL_YOUR_NEXT_TURN);
				se->targets[0].card &= ~SE_END_AT_EOT;
			}
		}
		if( instance->mode & 2 ){
			if( valid_target(&td) ){
				disable_all_activated_abilities(instance->targets[0].player, instance->targets[0].card, 1);
				create_targetted_legacy_effect(player, card, &academic_probation_legacy, instance->targets[0].player, instance->targets[0].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_access_tunnel(int player, int card, event_t event){
/* CARD_ID_ACCESS_TUNNEL	22576
Access Tunnel	""
Land
|T: Add |C.
|3, |T: Target creature with power 3 or less can't be blocked this turn. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.power_requirement = 3 | TARGET_PT_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_GIVE_UNBLOCKABLE
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(4), 0, &td, NULL) )
		{
			choice = CHOICE_GIVE_UNBLOCKABLE;
		}
		instance->mode = choice;
		if( choice == CHOICE_GIVE_UNBLOCKABLE && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Give 'Unblockable' to a creature with power 3 or less", 1, 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		if( choice == CHOICE_GIVE_UNBLOCKABLE ){
			ai_modifier += (current_turn == player && current_phase < PHASE_DECLARE_BLOCKERS ? 48 : -48);
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td, "Select target creature with power 3 or less.");
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->mode == CHOICE_GIVE_UNBLOCKABLE && valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_UNBLOCKABLE);
		}
	}

	return 0;
}

int card_accomplished_alchemist(int player, int card, event_t event){
/* CARD_ID_ACCOMPLISHED_ALCHEMIST	22577
Accomplished Alchemist	|3|G
Creature - Elf Druid 2/5
|T: Add one mana of any color.
|T: Add X mana of any one color, where X is the amount of life you gained this turn. */

	if( !IS_GAA_EVENT(event) && ! (event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return mana_producing_creature_all_one_color(player, card, event, 12, COLOR_TEST_ANY_COLORED, 1);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		int num = get_trap_condition(player, TRAP_LIFE_GAINED) ? get_trap_condition(player, TRAP_LIFE_GAINED) : 1;
		return mana_producing_creature_all_one_color(player, card, event, 12, COLOR_TEST_ANY_COLORED, num);
	}

	int num = get_trap_condition(player, TRAP_LIFE_GAINED);

	enum{
		CHOICE_MANA = 1,
		CHOICE_MANA_AS_LIFEGAIN
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producing_creature_all_one_color(player, card, event, 12, COLOR_TEST_ANY_COLORED, num) )
			return 1;
	}


	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( num > 1 )
			choice = CHOICE_MANA_AS_LIFEGAIN;
		if( choice == CHOICE_MANA_AS_LIFEGAIN && player != AI ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Get mana", 1, 1,
							"Add X mana", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			return mana_producing_creature_all_one_color(player, card, event, 12, COLOR_TEST_ANY_COLORED, 1);
		}
		if( choice == CHOICE_MANA_AS_LIFEGAIN ){
			return mana_producing_creature_all_one_color(player, card, event, 12, COLOR_TEST_ANY_COLORED, num);
		}
	}

	return 0;
}

/* CARD_ID_AETHER_HELIX	22578
Aether Helix	|3|G|U
Sorcery
Return target permanent to its owner's hand. Return target permanent card from your graveyard to your hand. */

/* CARD_ID_AGELESS_GUARDIAN	22579 == 0x401000 vanilla
Ageless Guardian	|1|W
Creature - Spirit Soldier 1/4 */

int card_arcane_subtraction(int player, int card, event_t event){
/* CARD_ID_ARCANE_SUBTRACTION	22580
Arcane Subtraction	|1|U
Instant
Target creature gets -4/-0 until end of turn.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -4, 0);
			learn(player, card);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}
	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -4, 0, 0, 0);
}

int card_archmage_emeritus(int player, int card, event_t event){
/* CARD_ID_ARCHMAGE_EMERITUS	22581
Archmage Emeritus	|2|U|U
Creature - Human Wizard 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, draw a card. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		draw_a_card(player);
	}

	return 0;
}

/* CARD_ID_ARCHWAY_COMMONS	22582 == 0x2007893 card_transguild_promenade
Archway Commons	""
Land
~ enters the battlefield tapped.
When ~ enters the battlefield, sacrifice it unless you pay |1.
|T: Add one mana of any color. */

/* CARD_ID_ARDENT_DUSTSPEAKER	22583
Ardent Dustspeaker	|4|R
Creature - Minotaur Shaman 3/4
Whenever ~ attacks, you may put an instant or sorcery card from your graveyard on the bottom of your library. If you do, exile the top two cards of your library. You may play those cards this turn. */

/* CARD_ID_ARROGANT_POET	22584
Arrogant Poet	|1|B
Creature - Human Warlock 2/1
Whenever ~ attacks, you may pay 2 life. If you do, it gains flying until end of turn. */

int card_augmenter_pugilist(int player, int card, event_t event){
/* CARD_ID_AUGMENTER_PUGILIST	22585
Augmenter Pugilist	|1|G|G	(modal front)
Creature - Troll Druid 3/3
Trample
As long as you control eight or more lands, ~ gets +5/+5. */

	mdfc_front(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( count_subtype(player, TYPE_LAND, -1) >= 8 )
			event_result += 5;
	}

	return 0;
}
int card_echoing_equation(int player, int card, event_t event){
/* CARD_ID_ECHOING_EQUATION	22586
Echoing Equation	|3|U|U	(modal back)
Sorcery
Choose target creature you control. Each other creature you control becomes a copy of it until end of turn, except those creatures aren't legendary if the chosen creature is legendary. */

	mdfc_back(player, card, event);
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;

	if( event == EVENT_RESOLVE_SPELL ){
		if (valid_target(&td))
		{
			card_instance_t* instance = get_card_instance(player, card);

			int marked[151];
			int mc = 0;
			int c;
			for(c=0; c<active_cards_count[player]; c++){
				if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && c != instance->targets[0].card ){
					marked[mc] = c;
					mc++;
				}
			}
			mc--;
			while( mc > -1 ){
					set_special_flags3(player, marked[mc], SF3_LEGEND_RULE_DISABLED);
					real_shapeshift_target(player, card, player, marked[mc], instance->targets[0].player, instance->targets[0].card, SHAPESHIFT_UNTIL_EOT | SHAPESHIFT_RESET_DLR_AT_EOE);
					mc--;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
}

int card_baleful_mastery(int player, int card, event_t event){
/* CARD_ID_BALEFUL_MASTERY	22587
Baleful Mastery	|3|B
Instant
You may pay |1|B rather than pay this spell's mana cost.
If the |1|B cost was paid, an opponent draws a card.
Exile target creature or planeswalker. */
	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XB(1, 1)) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else
			get_card_instance(player, card)->info_slot = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->targets[1].player = 0;
		if( get_card_instance(player, card)->info_slot == 1 && ! is_token(player, card) ){
			int choice = 1;
			if( has_mana_to_cast_id(player, event, CARD_ID_BALEFUL_MASTERY) ){
				choice = DIALOG(player, card, event,
								DLG_RANDOM, DLG_NO_STORAGE,
								"Pay alternate mana cost", 1, 20,
								"Pay full mana cost", 1, 10);
				if( ! choice )
					spell_fizzled = 1;
			}
			if( choice == 1 ){
				int cless = get_updated_casting_cost(player, card, -1, event, 1);
				charge_mana_multi(player, MANACOST_XB(cless, 1));
				if( spell_fizzled != 1 ){
					instance->targets[1].player = 66;
				}
			}
			if( choice == 2 ){
				charge_mana_from_id(player, -1, event, CARD_ID_BALEFUL_MASTERY);
			}
			if( spell_fizzled )
				return 0;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( instance->targets[1].player == 66 )
				draw_cards(1-player, 1);
			action_on_target(player, card, 0, ACT_KILL_EXILE);

		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);
}

int card_basic_conjuration(int player, int card, event_t event){
/* CARD_ID_BASIC_CONJURATION	22588
Basic Conjuration	|1|G|G
Sorcery - Lesson
Look at the top six cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. You gain 3 life. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_CREATURE, "Select a creature card to reveal.");;
		reveal_top_cards_of_library_and_choose(player, card, player, 6, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test3);
		gain_life(player, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_bayou_groff(int player, int card, event_t event){
/* CARD_ID_BAYOU_GROFF	22589
Bayou Groff	|1|G
Creature - Plant Dog 5/4
As an additional cost to cast this spell, sacrifice a creature or pay |3. */

	if( event == EVENT_MODIFY_COST ){
		int cless = get_updated_casting_cost(player, card, -1, event, 1);
		if( has_mana_multi(player, MANACOST_XG(1, cless)) || can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else{
			infinite_casting_cost();
			get_card_instance(player, card)->info_slot = 0;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( get_card_instance(player, card)->info_slot == 1 && ! is_token(player, card) ){
			int choice = 1;
			if( can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE) ){
				choice = DIALOG(player, card, event,
								DLG_RANDOM, DLG_NO_STORAGE,
								"Sacrifice a creature", 1, 20,
								"Pay 3", 1, count_subtype(player, TYPE_CREATURE, -1)*10);
				if( ! choice )
					spell_fizzled = 1;
			}
			else
				choice = 2;
			if( choice == 1 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature to sacrifice.");
				int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &this_test);
				if (!sac){
					cancel = 1;
					return 0;
				}
				charge_mana_from_id(player, -1, event, CARD_ID_BAYOU_GROFF);
				if( spell_fizzled != 1)
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				else
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			}
			if( choice == 2 ){
				int cless = get_updated_casting_cost(player, card, -1, event, 3);
				charge_mana_multi(player, MANACOST_XG(1, cless));
			}
		}
	}

	return 0;
}

/* CARD_ID_BEAMING_DEFIANCE	22590 == 0x200f34f card_blossoming_defense
Beaming Defiance	|1|W
Instant
Target creature you control gets +2/+2 and gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.) */

int card_beledros_witherbloom(int player, int card, event_t event){
/* CARD_ID_BELEDROS_WITHERBLOOM	22591
Beledros Witherbloom	|5|B|G
Legendary Creature - Elder Dragon 4/4
Flying
At the beginning of each upkeep, create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life."
Pay 10 life: Untap all lands you control. Activate only once each turn. */

	check_legend_rule(player, card, event);

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		make_pest(player, card, 1);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int c;
		for(c=0;c<active_cards_count[player];c++)
			if( is_what(player, c, TYPE_LAND) && in_play(player, c) )
				action_on_card(player, card, player, c, ACT_UNTAP);
	}

	return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST0, 10, NULL, NULL);
}

/* CARD_ID_BIBLIOPLEX_ASSISTANT	22592
Biblioplex Assistant	|4
Artifact Creature - Gargoyle 2/1
Flying
When ~ enters the battlefield, put up to one target instant or sorcery card from your graveyard on top of your library. */

/* CARD_ID_BIG_PLAY	22593
Big Play	|1|G
Instant
Target creature gets +2/+2 and gains reach until end of turn. Put a +1/+1 counter on it. */

int card_biomathematician(int player, int card, event_t event){
/* CARD_ID_BIOMATHEMATICIAN	22594
Biomathematician	|1|G|U
Creature - Human Wizard 2/2
When ~ enters the battlefield, create a 0/0 |Sgreen and |Sblue Fractal creature token. Put a +1/+1 counter on each Fractal you control. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		make_fractal(player, card, 1, 0);

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_FRACTAL;
		new_manipulate_all(player, card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}
	return 0;
}

int card_blade_historian(int player, int card, event_t event){
/* CARD_ID_BLADE_HISTORIAN	22595
Blade Historian	|RW|RW|RW|RW
Creature - Human Cleric 2/3
Attacking creatures you control have double strike. */

	if( event == EVENT_ABILITIES && affected_card_controller == player && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
			is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_attacking(affected_card_controller, affected_card) )
		event_result |= KEYWORD_DOUBLE_STRIKE;

	return hybrid(player, card, event);
}

int card_blex_vexing_pest(int player, int card, event_t event){
/* CARD_ID_BLEX_VEXING_PEST	22596
Blex, Vexing Pest	|2|G	(modal front)
Legendary Creature - Pest 3/2
Other Pests, Bats, Insects, Snakes, and Spiders you control get +1/+1.
When ~ dies, you gain 4 life. */

	check_legend_rule(player, card, event);
	mdfc_front(player, card, event);

	if( ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( has_subtype(affected_card_controller, affected_card, SUBTYPE_PEST) ||
			has_subtype(affected_card_controller, affected_card, SUBTYPE_BAT) ||
			has_subtype(affected_card_controller, affected_card, SUBTYPE_INSECT) ||
			has_subtype(affected_card_controller, affected_card, SUBTYPE_SNAKE) ||
			has_subtype(affected_card_controller, affected_card, SUBTYPE_SPIDER))
			event_result ++;
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		gain_life(player, 4);

	return 0;
}
int card_search_for_blex(int player, int card, event_t event){
/* CARD_ID_SEARCH_FOR_BLEX	22597
Search for Blex	|2|B|B	(modal back)
Sorcery
Look at the top five cards of your library. You may put any number of them into your hand and the rest into your graveyard. You lose 3 life for each card you put into your hand this way. */
	mdfc_back(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		int max = MIN(5, count_deck(player));
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_ANY, "Select a card to add to your hand.");
		test3.create_minideck = max;
		test3.no_shuffle = 1;

		int added = 0;
		while( max ){
				if( IS_AI(player) && life[player]-((added+1)*3) < 6 )
					break;
				int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test3);
				if( selected <= -1 )
					break;
				max--;
				added++;
		}
		mill(player, max);
		lose_life(player, added * 3);
		kill_card(player, card, KILL_DESTROY);
	}


	return basic_spell(player, card, event);
}

int card_blood_age_general(int player, int card, event_t event){
/* CARD_ID_BLOOD_AGE_GENERAL	22598
Blood Age General	|1|R
Creature - Spirit Warrior 2/2
|T: Attacking Spirits get +1/+0 until end of turn. */

	if( event == EVENT_ACTIVATE && IS_AI(player) ){
		test_definition_t test3;
		default_test_definition(&test3, TYPE_CREATURE);
		test3.state = STATE_ATTACKING;
		test3.subtype = SUBTYPE_SPIRIT;
		int amount = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test3);
		if( current_turn == player && current_phase <= PHASE_AFTER_BLOCKING )
			ai_modifier += (amount * 8);
		else
			ai_modifier -= (amount * 8);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test3;
		default_test_definition(&test3, TYPE_CREATURE);
		test3.state = STATE_ATTACKING;
		test3.subtype = SUBTYPE_SPIRIT;
		pump_creatures_until_eot(player, card, ANYBODY, 0, 1, 0, 0, 0, &test3);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_blood_researcher(int player, int card, event_t event){
/* CARD_ID_BLOOD_RESEARCHER	22599
Blood Researcher	|1|B|G
Creature - Vampire Druid 2/2
Menace (This creature can't be blocked except by two or more creatures.)
Whenever you gain life, put a +1/+1 counter on ~. */
	menace(player, card, event);
	return card_ajanis_pridemate(player, card, event);
}

int card_blot_out_the_sky(int player, int card, event_t event){
/* CARD_ID_BLOT_OUT_THE_SKY	22600
Blot Out the Sky	|X|W|B
Sorcery
Create X tapped 2/1 |Swhite and |Sblack Inkling creature tokens with flying. If X is 6 or more, destroy all noncreature, nonland permanents. */
	if(event == EVENT_RESOLVE_SPELL){
		card_instance_t *instance = get_card_instance( player, card);

		make_inkling(player, card, instance->info_slot, TOKEN_ACTION_TAPPED);

		if( instance->info_slot >= 6){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE | TYPE_LAND);
			this_test.type_flag = DOESNT_MATCH;
			new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_body_of_research(int player, int card, event_t event){
/* CARD_ID_BODY_OF_RESEARCH	22601
Body of Research	|G|G|G|U|U|U
Sorcery
Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it, where X is the number of cards in your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		make_fractal(player, card, 1, count_deck(player));
		kill_card(player, card, KILL_DESTROY);
	}


	return basic_spell(player, card, event);
}

/* CARD_ID_BOOKWURM	22602
Bookwurm	|7|G
Creature - Wurm 7/7
Trample
When ~ enters the battlefield, you gain 3 life and draw a card.
|2|G: Put ~ from your graveyard into your library third from the top. */

/* CARD_ID_BRACKISH_TRUDGE	22603
Brackish Trudge	|2|B
Creature - Fungus Beast 4/2
~ enters the battlefield tapped.
|1|B: Return ~ from your graveyard to your hand. Activate only if you gained life this turn. */

/* CARD_ID_BURROG_BEFUDDLER	22604
Burrog Befuddler	|1|U
Creature - Frog Wizard 2/1
Flash
When ~ enters the battlefield, target creature an opponent controls gets -1/-0 until end of turn. */

/* CARD_ID_BURY_IN_BOOKS	22605
Bury in Books	|4|U
Instant
This spell costs |2 less to cast if it targets an attacking creature.
Put target creature into its owner's library second from the top. */

int card_callous_bloodmage(int player, int card, event_t event){
/* CARD_ID_CALLOUS_BLOODMAGE	22606
Callous Bloodmage	|2|B
Creature - Vampire Warlock 2/1
When ~ enters the battlefield, choose one -
* Create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life."
* You draw a card and you lose 1 life.
* Exile target player's graveyard. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, 0);
		td1.zone = TARGET_ZONE_PLAYERS;
		td1.allow_cancel = 0;

		card_instance_t *instance= get_card_instance(player, card);

		enum{
			CHOICE_PEST = 1,
			CHOICE_DRAW,
			CHOICE_EXILE_GRAVE
		};

		int abils[4];
		abils[0] = 0; // Cancel option, disabled
		abils[CHOICE_PEST] = abils[CHOICE_DRAW] = 1; // First two choices, always available
		abils[CHOICE_EXILE_GRAVE] = can_target(&td1);

		int priorities[4]= {0};
		priorities[CHOICE_PEST] = (count_subtype(1-player, TYPE_CREATURE, -1) - count_subtype(player, TYPE_CREATURE, -1)) * 10;
		if( life[player]-1 > 5 )
			priorities[CHOICE_DRAW] = 70-(hand_count[player]*10);
		if( would_validate_arbitrary_target(&td1, 1-player, -1) )
			priorities[CHOICE_EXILE_GRAVE] = count_graveyard(1-player);

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
						"Create a Pest token", abils[CHOICE_PEST], priorities[CHOICE_PEST],
						"Draw a card and you lose 1 life", abils[CHOICE_DRAW], priorities[CHOICE_DRAW],
						"Exile target player's graveyard", abils[CHOICE_EXILE_GRAVE], priorities[CHOICE_EXILE_GRAVE]);

		if( choice == CHOICE_PEST ){
			make_pest(player, card, 1);
		}
		if( choice == CHOICE_DRAW){
			draw_cards(player, 1);
			lose_life(player, 1);
		}
		if( choice == CHOICE_EXILE_GRAVE ){
			if( can_target(&td1) && new_pick_target(&td1, "TARGET_PLAYER", 0, 0) )
				rfg_whole_graveyard(instance->targets[0].player);

		}
		instance->number_of_targets = 0;
	}
	return 0;
}

/* CARD_ID_CAMPUS_GUIDE	22607 == 0x200e67f card_loam_larva
Campus Guide	|2
Artifact Creature - Golem 2/1
When ~ enters the battlefield, you may search your library for a basic land card, reveal it, then shuffle and put that card on top. */

/* CARD_ID_CHARGE_THROUGH	22608
Charge Through	|G
Instant
Target creature gains trample until end of turn.
Draw a card. */

int card_clever_lumimancer(int player, int card, event_t event){
/* CARD_ID_CLEVER_LUMIMANCER	22609
Clever Lumimancer	|W
Creature - Human Wizard 0/1
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ gets +2/+2 until end of turn. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		pump_until_eot_merge_previous(player, card, player, card, 2, 2);
	}

	return 0;
}

/* CARD_ID_CLOSING_STATEMENT	22610
Closing Statement	|3|W|B
Instant
This spell costs |2 less to cast during your end step.
Destroy target creature or planeswalker you don't control. Put a +1/+1 counter on up to one target creature you control. */

static int codie_effect(int player, int card, event_t event){

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && ! check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST)){
		if( event == EVENT_TRIGGER )
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if( event == EVENT_RESOLVE_TRIGGER ){
			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
				default_test_definition(&test, TYPE_SPELL);
				test.cmc = get_cmc(trigger_cause_controller, trigger_cause);
				test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
				int iid = reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_EXILE_TEST | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM | RCUYRT_RETURN_ADDED_CARD);
				if( iid > -1 )
					create_may_play_card_from_exile_effect(player, card, player, cards_data[iid].id, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN | MPCFE_FOR_FREE);
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_codie_vociferous_codex(int player, int card, event_t event){
/* CARD_ID_CODIE_VOCIFEROUS_CODEX	22611
Codie, Vociferous Codex	|3
Legendary Artifact Creature - Construct 1/4
You can't cast permanent spells.
|4, |T: Add |W|U|B|R|G. When you cast your next spell this turn, exile cards from the top of your library until you exile an instant or sorcery card with lesser mana value.
	Until end of turn, you may cast that card without paying its mana cost. Put each other card exiled this way on the bottom of your library in a random order. */

	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE | TYPE_ENCHANTMENT | TARGET_TYPE_PLANESWALKER | TYPE_ARTIFACT) )
			infinite_casting_cost();
	}

	if( event == EVENT_CAN_ACTIVATE && can_produce_mana(player, card) && ! is_tapped(player, card) && ! is_animated_and_sick(player, card) &&
		get_card_instance(player, card)->targets[1].player != 66 && has_mana(player, COLOR_COLORLESS, 9)
	  ){
		if( can_produce_mana(player, card) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[1].player = 66;
		charge_mana(player, COLOR_COLORLESS, 4);
		instance->targets[1].player = 0;
		if( spell_fizzled != 1 ){
			add_state(player, card, STATE_TAPPED);
			produce_mana_multi(player, 0, 1, 1, 1, 1, 1);
			create_legacy_effect(instance->parent_controller, instance->parent_card, &codie_effect);
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( CAN_TAP_FOR_MANA(player, card) && !IS_ACTIVATING(event) && get_card_instance(player, card)->targets[1].player != 66 ){
			declare_mana_available(player, COLOR_BLACK, 1);
			declare_mana_available(player, COLOR_BLUE, 1);
			declare_mana_available(player, COLOR_GREEN, 1);
			declare_mana_available(player, COLOR_RED, 1);
			declare_mana_available(player, COLOR_WHITE, 1);
		}
	}

	return 0;
}

/* CARD_ID_COGWORK_ARCHIVIST	22612
Cogwork Archivist	|6
Artifact Creature - Construct 4/5
Reach
|2, |T: Put target card from a graveyard on the bottom of its owner's library. */

/* CARD_ID_COMBAT_PROFESSOR	22613
Combat Professor	|3|W
Creature - Bird Cleric 2/3
Flying
At the beginning of combat on your turn, target creature you control gets +1/+0 and gains vigilance until end of turn. */

int card_confront_the_past(int player, int card, event_t event){
/* CARD_ID_CONFRONT_THE_PAST	22614
Confront the Past	|X|B
Sorcery - Lesson
Choose one -
* Return target planeswalker card with mana value X or less from your graveyard to the battlefield.
* Remove twice X loyalty counters from target planeswalker an opponent controls. */

	if( ! IS_CASTING(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.allowed_controller = 1-player;

	enum{	CHOICE_REANIMATE = 1,
			CHOICE_REMOVE_LOYALTY
	};

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) ){
			return 1;
		}
		if( !graveyard_has_shroud(player) ){
			int i = 0;
			while( 1 ){
					int iid = get_grave(player)[i];
					if( iid == -1 )
						break;
					if( is_what(-1, iid, TARGET_TYPE_PLANESWALKER) && has_mana(player, COLOR_COLORLESS, get_cmc_by_internal_id(iid)) )
						return 1;
					i++;
			}
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->targets[1].player = instance->info_slot = instance->number_of_targets = 0;
			generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL); // Will store "x_value" in "instance->info_slot" and add the required special flags

			int abils[3] = {0};
			if( ! graveyard_has_shroud(player) ){
				test_definition_t test;
				default_test_definition(&test, TARGET_TYPE_PLANESWALKER);
				test.cmc = instance->info_slot+1;
				test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
				abils[CHOICE_REANIMATE] = new_special_count_grave(player, &test);
			}
			abils[CHOICE_REMOVE_LOYALTY] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL);

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
							"Reanimate a Planewalke with MV X or less", abils[CHOICE_REANIMATE], 5,
							"Remove 2*X loyalty from an oppoent's planeswalker", abils[CHOICE_REMOVE_LOYALTY], 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		int choice = instance->mode;
		if( choice == CHOICE_REANIMATE ){
			char buffer[100];
			scnprintf(buffer, 100, "Select a planeswalker card with mana value %d or less.", instance->info_slot);
			test_definition_t test3;
			new_default_test_definition(&test3, TARGET_TYPE_PLANESWALKER, buffer);
			test3.cmc = instance->info_slot+1;
			test3.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test3);
		}
		if( choice == CHOICE_REMOVE_LOYALTY ){
			return generic_spell(player, card, event, GS_LITERAL_PROMPT | GS_CAN_TARGET, &td, "Select target planeswalker an opponent controls.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;
		if( choice == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		if( choice == CHOICE_REMOVE_LOYALTY ){
			if( valid_target(&td) )
				remove_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_LOYALTY, 2*instance->info_slot);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_CONSPIRACY_THEORIST	22615
Conspiracy Theorist	|1|R
Creature - Human Shaman 2/2
Whenever ~ attacks, you may pay |1 and discard a card. If you do, draw a card.
Whenever you discard one or more nonland cards, you may exile one of them from your graveyard. If you do, you may cast it this turn. */

int card_containment_breach(int player, int card, event_t event){
/* CARD_ID_CONTAINMENT_BREACH	22616
Containment Breach	|2|G
Sorcery - Lesson
Destroy target artifact or enchantment. If its mana value is 2 or less, create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life." */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int do_pest = get_cmc(instance->targets[0].player, instance->targets[0].card) <= 2;
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			if( do_pest )
				make_pest(player, card, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

int card_crackle_with_power(int player, int card, event_t event){
// Must be defined with cc[1] = 0;
/* CARD_ID_CRACKLE_WITH_POWER	22617
Crackle with Power	|X|X|X|R|R
Sorcery
~ deals five times X damage to each of up to X targets. */
	if( ! IS_CASTING(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 3;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		multi_x_spell(player, card, event, 3);
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET | GS_OPTIONAL_TARGET, &td, "TARGET_ANY", x_value, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) )
				damage_creature(instance->targets[i].player, instance->targets[i].card, 5*instance->info_slot, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_cram_session(int player, int card, event_t event){
/* CARD_ID_CRAM_SESSION	22618
Cram Session	|1|BG
Sorcery
You gain 4 life.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( event == EVENT_RESOLVE_SPELL ){
		gain_life(player, 4);
		learn(player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_CREATIVE_OUTBURST	22619
Creative Outburst	|3|U|U|R|R
Instant
~ deals 5 damage to any target. Look at the top five cards of your library. Put one of them into your hand and the rest on the bottom of your library in a random order.
|UR|UR, Discard ~: Create a Treasure token. */

int card_crushing_disappointment(int player, int card, event_t event){
/* CARD_ID_CRUSHING_DISAPPOINTMENT	22620
Crushing Disappointment	|3|B
Instant
Each player loses 2 life. You draw two cards. */
	if( event == EVENT_RESOLVE_SPELL ){
		lose_life(player, 2);
		lose_life(1-player, 2);
		draw_cards(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_culling_ritual(int player, int card, event_t event){
/* CARD_ID_CULLING_RITUAL	22621
Culling Ritual	|2|B|G
Sorcery
Destroy each nonland permanent with mana value 2 or less. Add |B or |G for each permanent destroyed this way. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.type_flag = DOESNT_MATCH;
		test.cmc = 3;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		int plus = check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &test) * 8;
		plus -= check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test) * 10;
		ai_modifier += plus;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.type_flag = DOESNT_MATCH;
		test.cmc = 3;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		int result = new_manipulate_all(player, card, ANYBODY, &test, ACT_KILL_DESTROY);
		produce_mana_any_combination_of_colors(player, COLOR_TEST_BLACK | COLOR_TEST_GREEN, result, "Select any combination of B and/or G");
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_culmination_of_studies(int player, int card, event_t event){
/* CARD_ID_CULMINATION_OF_STUDIES	22622
Culmination of Studies	|X|U|R
Sorcery
Exile the top X cards of your library. For each land card exiled this way, create a Treasure token. For each |Sblue card exiled this way, draw a card.
	For each |Sred card exiled this way, ~ deals 1 damage to each opponent. */

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = get_card_instance(player, card)->info_slot;
		reveal_top_cards_of_library(player, amount);
		int treasures = 0;
		int cards = 0;
		int damages = 0;
		while( amount ){
				int iid = deck_ptr[player][0];
				rfg_top_card_of_deck(player);
				if( is_what(-1, iid, TYPE_LAND) )
					treasures++;
				if( get_color_by_internal_id(player, iid) & get_sleighted_color_test(player, card, COLOR_TEST_BLUE) )
					cards++;
				if( get_color_by_internal_id(player, iid) & get_sleighted_color_test(player, card, COLOR_TEST_RED) )
					damages++;
		}
		generate_tokens_by_id(player, card, CARD_ID_TREASURE, treasures);
		draw_cards(player, cards);
		damage_player(1-player, damages, player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_curate(int player, int card, event_t event){
/* CARD_ID_CURATE	22623
Curate	|1|U
Instant
Look at the top two cards of your library. Put any number of them into your graveyard and the rest back on top of your library in any order.
Draw a card. */
	if( event == EVENT_RESOLVE_SPELL ){	// Surveil without "Surveiling"
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_ANY, "Select a card to put into your graveyard.");
		int amount = MIN(count_deck(player), 1);
		while( amount ){
				test3.create_minideck = amount;
				int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_MIN_VALUE, &test3);
				if( result == -1 )
					break;
		}
		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_daemogoth_titan(int player, int card, event_t event){
/* CARD_ID_DAEMOGOTH_TITAN	22624
Daemogoth Titan	|BG|BG|BG|BG
Creature - Demon 11/10
Whenever ~ attacks or blocks, sacrifice a creature. */
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY || (blocking(player, card, event) && ! is_humiliated(player, card, AL_TRIG)) )
		player_sacrifices_a_permanent(player, card, player, TYPE_CREATURE, SAC_NO_CANCEL | SAC_CAUSED);

	return hybrid(player, card, event);
}

int card_daemogoth_woe_eater(int player, int card, event_t event){
/* CARD_ID_DAEMOGOTH_WOE_EATER	22625
Daemogoth Woe-Eater	|1|B|BG|G
Creature - Demon 7/6
At the beginning of your upkeep, sacrifice a creature.
When you sacrifice ~, each opponent discards a card, you draw a card, and you gain 2 life. */

	upkeep_trigger_ability(player, card, event, player);

	if (event == EVENT_UPKEEP_TRIGGER_ABILITY){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		new_sacrifice(player, card, player, SAC_AS_COST, &test);
	}

	if ( this_is_sacrificed_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		discard(1-player, 0, player);
		draw_a_card(player);
		gain_life(player, 2);
	}

	return hybrid(player, card, event);
}

int card_deadly_brew(int player, int card, event_t event){
/* CARD_ID_DEADLY_BREW	22626
Deadly Brew	|B|G
Sorcery
Each player sacrifices a creature or planeswalker. If you sacrificed a permanent this way, you may return another permanent card from your graveyard to your hand. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select a creature or planeswalker to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_CAUSED | SAC_RETURN_CHOICE, &test3);
		new_sacrifice(player, card, 1-player, SAC_CAUSED, &test3);
		if( sac ){
			new_default_test_definition(&test3, TYPE_PERMANENT, "Select a permanent card.");
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_decisive_denial(int player, int card, event_t event){
/* CARD_ID_DECISIVE_DENIAL	22627
Decisive Denial	|G|U
Instant
Choose one -
* Target creature you control fights target creature you don't control. (Each deals damage equal to its power to the other.)
* Counter target noncreature spell unless its controller pays |3. */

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

	target_definition_t td2;
	counterspell_target_definition(player, card, &td2, TYPE_ANY);
	td2.illegal_type = TYPE_CREATURE;

	card_instance_t *instance = get_card_instance(player, card);

	enum{	CHOICE_FIGHT = 1,
			CHOICE_COUNTERSPELL
	};

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td2, 0) )
			return 99;
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
			return can_target(&td1);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[3] = {	0,
								generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) && can_target(&td1),
								counterspell(player, card, EVENT_CAN_CAST, &td2, 0)
			};
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
							"Target creature you control fights target creature you don't control", abils[CHOICE_FIGHT], 5,
							"Counter target noncreature spell unless its controller pays |3", abils[CHOICE_COUNTERSPELL], 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		int choice = instance->mode;
		if( choice == CHOICE_FIGHT ){
			generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CRETURE_YOU_CONTROL", 1, NULL);
			if( spell_fizzled != 1 )
				new_pick_target(&td1, "Select target creature opponent controls.", 1, 1 | GS_LITERAL_PROMPT);
		}
		if( choice == CHOICE_COUNTERSPELL ){
			return counterspell(player, card, event, &td2, 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;
		if( choice == CHOICE_FIGHT ){
			if( validate_target(player, card, &td, 0) && validate_target(player, card, &td1, 1) ){
				fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
			}
		}
		if( choice == CHOICE_COUNTERSPELL ){
			counterspell_resolve_unless_pay_x(player, card, &td2, 0, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_DEFEND_THE_CAMPUS	22628
Defend the Campus	|3|W
Instant
Choose one -
* Creatures you control get +1/+1 until end of turn.
* Destroy target creature with power 4 or greater. */

/* CARD_ID_DETENTION_VORTEX	22629
Detention Vortex	|W
Enchantment - Aura
Enchant nonland permanent
Enchanted permanent can't attack or block, and its activated abilities can't be activated.
|3: Destroy ~. Only your opponents may activate this ability and only as a sorcery. */

int card_devastating_mastery(int player, int card, event_t event){
/* CARD_ID_DEVASTATING_MASTERY	22630
Devastating Mastery	|2|W|W|W|W
Sorcery
You may pay |2|W|W rather than pay this spell's mana cost.
If the |2|W|W cost was paid, an opponent chooses up to two nonland permanents they control and returns them to their owner's hand.
Destroy all nonland permanents. */

	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XW(2, 2)) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else
			get_card_instance(player, card)->info_slot = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->targets[1].player = 0;
		if( get_card_instance(player, card)->info_slot == 1 && ! is_token(player, card) ){
			int choice = 1;
			if( has_mana_to_cast_id(player, event, CARD_ID_DEVASTATING_MASTERY) ){
				choice = DIALOG(player, card, event,
								DLG_RANDOM, DLG_NO_STORAGE,
								"Pay alternate mana cost", 1, 20,
								"Pay full mana cost", 1, 10);
				if( ! choice )
					spell_fizzled = 1;
			}
			if( choice == 1 ){
				int cless = get_updated_casting_cost(player, card, -1, event, 2);
				charge_mana_multi(player, MANACOST_XW(cless, 2));
				if( spell_fizzled != 1 ){
					instance->targets[1].player = 66;
				}
			}
			if( choice == 2 ){
				charge_mana_from_id(player, -1, event, CARD_ID_DEVASTATING_MASTERY);
			}
			if( spell_fizzled )
				return 0;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->targets[1].player == 66 ){
			int amount = 0;
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.illegal_type = TYPE_LAND;
			td.illegal_abilities = 0;
			td.allowed_controller = 1-player;
			td.who_chooses = 1-player;
			td.allow_cancel = 3;
			while( amount < 2 && can_target(&td) ){
					if( new_pick_target(&td, "Select a nonland permanent you control.", 0, GS_LITERAL_PROMPT) ){
						action_on_target(player, card, 0, ACT_BOUNCE);
						amount++;
					}
					else
						break;
			}
		}
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_DEVOURING_TENDRILS	22631
Devouring Tendrils	|1|G
Sorcery
Target creature you control deals damage equal to its power to target creature or planeswalker you don't control. When the permanent you don't control dies this turn, you gain 2 life. */

int card_dina_soul_steeper(int player, int card, event_t event){
/* CARD_ID_DINA_SOUL_STEEPER	22632
Dina, Soul Steeper	|B|G
Legendary Creature - Dryad Druid 1/3
Whenever you gain life, each opponent loses 1 life.
|1, Sacrifice another creature: ~ gets +X/+0 until end of turn, where X is the sacrificed creature's power. */
	check_legend_rule(player, card, event);

	if( trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		if( in_play(player, card) ){
			if( check_battlefield_for_id(player, CARD_ID_EXQUISITE_BLOOD) )
				lose_the_game(1-player);
			else
				lose_life(1-player, 1);
		}
	}

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET, 0, MANACOST_X(1), NULL, NULL);

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
		test.not_me = 1;
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (sac){
			generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				set_inst_info(get_card_instance(player, card), CARD_ID_DINA_SOUL_STEEPER, get_power(BYTE2(sac), BYTE3(sac)), 0);
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			}
			else{
				state_untargettable(BYTE2(sac), BYTE3(sac), 0);
				return 0;
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		pump_until_eot(inst->parent_controller, inst->parent_card, inst->parent_controller, inst->parent_card, inst_info(inst, CARD_ID_DINA_SOUL_STEEPER).data, 0);
	}
	return 0;
}

int card_divide_by_zero(int player, int card, event_t event){
/* CARD_ID_DIVIDE_BY_ZERO	22633
Divide by Zero	|2|U
Instant
Return target spell or permanent with mana value 1 or greater to its owner's hand.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_ANY);
	td.extra = 1;
	td.special = TARGET_SPECIAL_CMC_GREATER_OR_EQUAL;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_PERMANENT);
	td2.extra = 1;
	td2.special = TARGET_SPECIAL_CMC_GREATER_OR_EQUAL;

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td, 0) ){
			get_card_instance( player, card )->mode = 1;
			return 99;
		}
		else{
			get_card_instance( player, card )->mode = 0;
			return generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( get_card_instance( player, card )->mode == 1 ){
			return counterspell(player, card, event, &td, 0);
		}
		else
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td2, "Select target spell or permanent with CMC 1 or greater.", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card );
		if( instance->mode == 1 ){
			if( counterspell_validate(player, card, &td, 0) ){
				if( pre_counterspell(player, card, instance->targets[0].player, instance->targets[0].card) ){
					bounce_permanent(instance->targets[0].player, instance->targets[0].card);
				}
				else{
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
				}
				learn(player, card);
			}
		}
		else{
			if( valid_target(&td2) ){
				bounce_permanent(instance->targets[0].player, instance->targets[0].card);
				learn(player, card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_double_major(int player, int card, event_t event){
/* CARD_ID_DOUBLE_MAJOR	22634
Double Major	|G|U
Instant
Copy target creature spell you control, except it isn't legendary if the spell is legendary. (A copy of a creature spell becomes a token.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td2;
	counterspell_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) )
		return counterspell(player, card, event, &td2, 0);

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, &td2, 0) ){
			int result = copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
			if( result > -1 )
				set_special_flags3(player, result, SF3_LEGEND_RULE_DISABLED);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_draconic_intervention(int player, int card, event_t event){
/* CARD_ID_DRACONIC_INTERVENTION	22635
Draconic Intervention	|2|R|R
Sorcery
As an additional cost to cast this spell, exile an instant or sorcery card from your graveyard.
~ deals X damage to each non-Dragon creature, where X is the exiled card's mana value. If a creature dealt damage this way would die this turn, exile it instead.
Exile ~. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery card.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( new_special_count_grave(player, &test) )
			return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = 0;
		int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &test);
		if( selected < 0 ){
			spell_fizzled = 1;
			return 0;
		}
		int iid = get_grave(player)[selected];
		rfg_card_from_grave(player, selected);
		set_inst_info(instance, CARD_ID_DRACONIC_INTERVENTION, get_cmc_by_internal_id(iid), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test2;
		default_test_definition(&test2, TYPE_CREATURE);
		test2.subtype = SUBTYPE_DRAGON;
		test2.subtype_flag = DOESNT_MATCH;
		new_damage_all(player, card, ANYBODY, inst_info(instance, CARD_ID_DRACONIC_INTERVENTION).data, NDA_EXILE_IF_FATALLY_DAMAGED, &test2);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_dragons_approach(int player, int card, event_t event){
/* CARD_ID_DRAGONS_APPROACH	22636
Dragon's Approach	|2|R
Sorcery
~ deals 3 damage to each opponent. You may exile ~ and four cards named ~ from your graveyard. If you do, search your library for a Dragon creature card, put it onto the battlefield, then shuffle.
A deck can have any number of cards named ~. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.id = get_id(player, card);
		if( new_special_count_grave(player, &test) >= 4 )
			ai_modifier += 96;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		damage_player(1-player, 3, player, card);

		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.id = CARD_ID_DRAGONS_APPROACH;
		if( new_special_count_grave(player, &test) >= 4 ){
			int choice = do_dialog(player, player, card, -1, -1, " Tutor a Dragon\n Decline", 0);
			if( choice == 0 ){
				int csvid = get_id(player, card);
				int count = count_graveyard(player)-1;
				int exiled = 0;
				while( count > -1 && exiled < 4 ){
						int iid = get_grave(player)[count];
						if( cards_data[iid].id == csvid ){
							rfg_card_from_grave(player, count);
							exiled++;
						}
						count--;
				}
				new_default_test_definition(&test, TYPE_CREATURE, "Select a Dragon creature card.");
				test.subtype = SUBTYPE_DRAGON;
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 1, AI_MAX_CMC, &test);
				kill_card(player, card, KILL_EXILE);
				return 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_dragonsguard_elite(int player, int card, event_t event){
/* CARD_ID_DRAGONSGUARD_ELITE	22637
Dragonsguard Elite	|1|G
Creature - Human Druid 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, put a +1/+1 counter on ~.
|4|G|G: Double the number of +1/+1 counters on ~. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		int amount = count_1_1_counters(instance->parent_controller, instance->parent_card);
		add_1_1_counters(player, card, instance->parent_controller, instance->parent_card, amount);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_XG(4, 2), 0, NULL, NULL);
}

static int dramatic_finale_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_DRAMATIC_FINALE ){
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
			count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		make_inkling(player, card, 1, 0);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_dramatic_finale(int player, int card, event_t event){
/* CARD_ID_DRAMATIC_FINALE	22638
Dramatic Finale	|WB|WB|WB|WB
Enchantment
Creature tokens you control get +1/+1.
Whenever one or more nontoken creatures you control die, create a 2/1 |Swhite and |Sblack Inkling creature token with flying. This ability triggers only once each turn. */
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player && is_token(affected_card_controller, affected_card) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result++;
	}

	if( event == EVENT_CAN_CAST || event == EVENT_SHOULD_AI_PLAY )
		return global_enchantment(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == dramatic_finale_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &dramatic_finale_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);

	int result = resolve_gfp_ability(player, card, event, inst_info(get_card_instance(player, card), CARD_ID_DRAMATIC_FINALE).data2 != 66 ? RESOLVE_TRIGGER_MANDATORY : RESOLVE_TRIGGER_0);
	if( result && get_card_instance(player, card)->kill_code <= 0 ){
		set_inst_info(get_card_instance(player, card),  CARD_ID_DRAMATIC_FINALE, 0, 66);
		make_inkling(player, card, 1, 0);
	}

	if( event == EVENT_CLEANUP )
		clear_info(get_card_instance(player, card), CARD_ID_DRAMATIC_FINALE);

	return hybrid(player, card, event);
}

int card_dream_strix(int player, int card, event_t event){
/* CARD_ID_DREAM_STRIX	22639
Dream Strix	|2|U
Creature - Bird Illusion 3/2
Flying
When ~ becomes the target of a spell, sacrifice it.
When ~ dies, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		learn(player, card);
	return card_skulking_ghost(player, card, event);
}

/* CARD_ID_DUELING_COACH	22640
Dueling Coach	|3|W
Creature - Human Monk 2/2
When ~ enters the battlefield, put a +1/+1 counter on target creature.
|4|W, |T: Put a +1/+1 counter on each creature you control with a +1/+1 counter on it. */

/* CARD_ID_EAGER_FIRST_YEAR	22641
Eager First-Year	|1|W
Creature - Human Wizard 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ gets +1/+0 until end of turn. */

int card_ecological_appreciation(int player, int card, event_t event){
/* CARD_ID_ECOLOGICAL_APPRECIATION	22642
Ecological Appreciation	|X|2|G
Sorcery
Search your library and graveyard for up to four creature cards with different names that each have mana value X or less and reveal them.
	An opponent chooses two of those cards. Shuffle the chosen cards into your library and put the rest onto the battlefield. Exile ~. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags(player, card, SF2_X_SPELL);
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				set_x_for_x_spells(player, card, event, x_value);
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = get_card_instance(player, card)->info_slot;
		int chosen[4];
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.no_shuffle = 1;
		this_test.cmc = amount+1;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		this_test.value_for_special_selection_function = (intptr_t)chosen;
		this_test.special_selection_function = test_not_in_array;
		int i;
		int found = 0;
		int cards[4];
		int iids[4];
		memset(chosen, -1, sizeof(chosen));
		memset(cards, -1, sizeof(cards));
		memset(iids, -1, sizeof(iids));
		for(i=0; i<4; i++){
			if (IS_AI(player) || ai_is_speculating == 1){
				*this_test.message = 0;
			} else {
				sprintf(this_test.message, "Select a creature card with CMC %d or less (%d of 4)", amount, found+1);
			}
			int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_CMC, &this_test);
			if( selected < 0 && new_special_count_grave(player, &this_test) )
				selected = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_CMC, &this_test);
			if( selected >= 0 ){
				chosen[found] = get_original_internal_card_id(player, selected);
				add_state(player, selected, STATE_INVISIBLE);
				cards[found] = selected;
				iids[found] = get_original_internal_card_id(player, selected);
				found++;
			}
			else
				break;
		}
		int limit = MIN(2, found);
		default_test_definition(&this_test, TYPE_ANY);
		this_test.id = 904; // Face down card
		this_test.id_flag = DOESNT_MATCH;
		*this_test.message = 0;
		for(i=0; i<limit; i++){
			if (!(IS_AI(1-player) || ai_is_speculating == 1)){
				sprintf(this_test.message, "Select a creature card (%d of %d)", i+1, limit);
			}
			int selected = select_card_from_zone(1-player, player, iids, found, 1, AI_MAX_CMC, TYPE_NONE, &this_test);
			if( selected >= 0 ){
				iids[selected] = get_internal_card_id_from_csv_id(904);
				put_on_top_of_deck(player, cards[selected]);
				cards[selected] = -1;
			}
		}
		shuffle(player);
		for(i=0; i<found; i++){
			if( cards[i] != -1 )
				put_into_play(player, cards[i]);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_efreet_flamepainter(int player, int card, event_t event){
/* CARD_ID_EFREET_FLAMEPAINTER	22643
Efreet Flamepainter	|3|R
Creature - Efreet Shaman 1/4
Double strike
Whenever ~ deals combat damage to a player, you may cast target instant or sorcery card from your graveyard without paying its mana cost. If that spell would be put into your graveyard, exile it instead. */

	if( damage_dealt_by_me(player, card, event, DDBM_TRIGGER_OPTIONAL | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER) )
	{
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
		if( ! new_special_count_grave(player, &this_test) )
			return 0;
		int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &this_test);
		if( selected == -1 )
			return 0;
		play_card_in_grave_for_free_and_exile_it(player, player, selected);
	}

	return 0;
}

int ee_legacy(int player, int card, event_t event ){

  if (trigger_condition == TRIGGER_LEAVE_PLAY
	  && affect_me(player, card)
	  && reason_for_trigger_controller == player)
	{
		DECL_INST();
		int p = inst->targets[0].player;
		int c = inst->targets[0].card;
		if( trigger_cause == c && trigger_cause_controller == p ){
			if( event == EVENT_TRIGGER ){
				card_instance_t* att;
				(att = get_card_instance(p, c))->kill_code = KILL_EXILE;
				inst->damage_target_player = inst->damage_target_card = -1;
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			if( event == EVENT_RESOLVE_TRIGGER ){
				make_elemental(player, card, 1);
			}
			if( event == EVENT_END_TRIGGER ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( event == EVENT_CLEANUP ){
		DECL_INST();
		int p = inst->targets[0].player;
		int c = inst->targets[0].card;

		remove_special_flags(p, c, SF_UNEARTH);
		remove_special_flags2(p, c, SF2_WILL_BE_EXILED_IF_PUTTED_IN_GRAVE);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_elemental_expressionist(int player, int card, event_t event){
/* CARD_ID_ELEMENTAL_EXPRESSIONIST	22644
Elemental Expressionist	|UR|UR|UR|UR
Creature - Orc Wizard 4/4
Magecraft - Whenever you cast or copy an instant or sorcery spell, choose target creature you control. Until end of turn,
	it gains "If this creature would leave the battlefield, exile it instead of putting it anywhere else"
	and "When this creature is put into exile, create a 4/4 |Sblue and |Sred Elemental creature token." (Each instance of that ability triggers separately.) */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;

		if( can_target(&td) && new_pick_target(&td, "Select target creature you control.", 0, GS_LITERAL_PROMPT) ){
			card_instance_t* instance = get_card_instance(player, card);
			set_special_flags2(instance->targets[0].player, instance->targets[0].card, SF2_WILL_BE_EXILED_IF_PUTTED_IN_GRAVE);
			set_special_flags(instance->targets[0].player, instance->targets[0].card, SF_UNEARTH);
			int legacy = create_targetted_legacy_effect(player, card, &ee_legacy, instance->targets[0].player, instance->targets[0].card);
			get_card_instance(player, legacy)->targets[0] = instance->targets[0];
			instance->number_of_targets = 0;
		}
	}

	return hybrid(player, card, event);
}

/* CARD_ID_ELEMENTAL_MASTERPIECE	22645
Elemental Masterpiece	|5|U|R
Sorcery
Create two 4/4 |Sblue and |Sred Elemental creature tokens.
|UR|UR, Discard ~: Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

int card_elemental_summoning(int player, int card, event_t event){
/* CARD_ID_ELEMENTAL_SUMMONING	22646
Elemental Summoning	|3|UR|UR
Sorcery - Lesson
Create a 4/4 |Sblue and |Sred Elemental creature token. */

	hybrid(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		make_elemental(player, card, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_ELITE_SPELLBINDER	22647
Elite Spellbinder	|2|W
Creature - Human Cleric 3/1
Flying
When ~ enters the battlefield, look at target opponent's hand. You may exile a nonland card from it. For as long as that card remains exiled, its owner may play it. A spell cast this way costs |2 more to cast. */

int card_emergent_sequence(int player, int card, event_t event){
/* CARD_ID_EMERGENT_SEQUENCE	22648
Emergent Sequence	|1|G
Sorcery
Search your library for a basic land card, put it onto the battlefield tapped, then shuffle. That land becomes a 0/0 |Sgreen and |Sblue Fractal creature that's still a land. Put a +1/+1 counter on it for each land you had enter the battlefield under your control this turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
		this_test.subtype = SUBTYPE_BASIC;
		int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 1, AI_FIRST_FOUND, &this_test);
		if( result > -1 ){
			add_1_1_counters(player, card, player, result, get_trap_condition(player, TRAP_LANDS_PLAYED));
			int legacy_card = turn_into_creature(player, card, player, result, 0, 0, 0);
			card_instance_t *legacy_instance = get_card_instance(player, legacy_card);
			legacy_instance->targets[2].card = get_id(player, card);
			legacy_instance->targets[6].card = get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_BLUE);
			legacy_instance->targets[9].card = SUBTYPE_FRACTAL;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_enthusiastic_study(int player, int card, event_t event){
/* CARD_ID_ENTHUSIASTIC_STUDY	22649
Enthusiastic Study	|2|R
Instant
Target creature gets +3/+1 and gains trample until end of turn.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_CHECK_PUMP){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 1, KEYWORD_TRAMPLE, 0);
			learn(player, card);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 3, 1, KEYWORD_TRAMPLE, SP_KEYWORD_0);
}

int card_environmental_sciences(int player, int card, event_t event){
/* CARD_ID_ENVIRONMENTAL_SCIENCES	22650
Environmental Sciences	|2
Sorcery - Lesson
Search your library for a basic land card, reveal it, put it into your hand, then shuffle. You gain 2 life. */

	if( event == EVENT_RESOLVE_SPELL ){
		tutor_basic_land(player, 0, 0);
		gain_life(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_ESSENCE_INFUSION	22651
Essence Infusion	|1|B
Sorcery
Put two +1/+1 counters on target creature. It gains lifelink until end of turn. */

int card_eureka_moment(int player, int card, event_t event){
/* CARD_ID_EUREKA_MOMENT	22652
Eureka Moment	|2|G|U
Instant
Draw two cards. You may put a land card from your hand onto the battlefield. */
	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a land card.");
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_EXCAVATED_WALL	22653
Excavated Wall	|1
Artifact Creature - Wall 0/4
Defender
|1, |T: Mill a card. (Put the top card of your library into your graveyard.) */

/* CARD_ID_EXHILARATING_ELOCUTION	22654
Exhilarating Elocution	|2|W|B
Sorcery
Put two +1/+1 counters on target creature you control. Other creatures you control get +1/+1 until end of turn. */

int card_expanded_anatomy(int player, int card, event_t event){
/* CARD_ID_EXPANDED_ANATOMY	22655
Expanded Anatomy	|3
Sorcery - Lesson
Put two +1/+1 counters on target creature. It gains vigilance until end of turn. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_0, SP_KEYWORD_VIGILANCE);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 2, KEYWORD_0, SP_KEYWORD_VIGILANCE);
}

/* CARD_ID_EXPEL	22656 == 0x200b803 card_excoriate
Expel	|2|W
Instant
Exile target tapped creature. */

/* CARD_ID_EXPLOSIVE_WELCOME	22657
Explosive Welcome	|7|R
Instant
~ deals 5 damage to any target and 3 damage to any other target. Add |R|R|R. */

int card_exponential_growth(int player, int card, event_t event){
/* CARD_ID_EXPONENTIAL_GROWTH	22658
Exponential Growth	|X|X|G|G
Sorcery
Until end of turn, double target creature's power X times. */
	if( ! IS_CASTING(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		multi_x_spell(player, card, event, 2);
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = instance->info_slot;
			while( amount ){
					int pow = get_power(instance->targets[0].player, instance->targets[0].card);
					pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, pow, 0);
					amount--;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_expressive_iteration(int player, int card, event_t event){
/* CARD_ID_EXPRESSIVE_ITERATION	22659
Expressive Iteration	|U|R
Sorcery
Look at the top three cards of your library. Put one of them into your hand, put one of them on the bottom of your library, and exile one of them. You may play the exiled card this turn. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) )
		ai_modifier += 96;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		int max = MIN(3, count_deck(player));
		int opts = 1;
		while( max ){
				if( opts == 1 ){
					new_default_test_definition(&test, TYPE_ANY, "Select a card to add to your hand.");
					test.create_minideck = max;
					test.no_shuffle = 1;
					new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, max==3, AI_MAX_VALUE, &test);
				}
				if( opts == 2 ){
					new_default_test_definition(&test, TYPE_ANY, "Select a card to put on the bottom of your library.");
					test.create_minideck = max;
					test.no_shuffle = 1;
					new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_BOTTOM_OF_DECK, max==3, AI_MAX_VALUE, &test);
				}
				if( opts == 3 ){
					exile_top_x_card_you_may_play_them(player, card, 1, NULL, player, MPCFE_UNTIL_EOT);
				}
				opts++;
				max--;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_extus_oriq_overlord(int player, int card, event_t event){
/* CARD_ID_EXTUS_ORIQ_OVERLORD	22660
Extus, Oriq Overlord	|1|W|B|B	(modal front)
Legendary Creature - Human Warlock 2/4
Double strike
Magecraft - Whenever you cast or copy an instant or sorcery spell, return target nonlegendary creature card from your graveyard to your hand. */

	mdfc_front_suppress_charging_mana(player, card, event);

	check_legend_rule(player, card, event);

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select target nonlegendary creature,");
		this_test.subtype = SUBTYPE_LEGEND;
		this_test.subtype_flag = DOESNT_MATCH;

		if( new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) )
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
	}

	return 0;
}
int card_awaken_the_blood_avatar(int player, int card, event_t event){
/* CARD_ID_AWAKEN_THE_BLOOD_AVATAR	22661
Awaken the Blood Avatar	|6|B|R	(modal back)
Sorcery
As an additional cost to cast this spell, you may sacrifice any number of creatures. This spell costs |2 less to cast for each creature sacrificed this way.
Each opponent sacrifices a creature. Create a 3/6 |Sblack and |Sred Avatar creature token with haste and "Whenever this creature attacks, it deals 3 damage to each opponent." */

	if( event == EVENT_CAN_CAST ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		int max_can_sac = max_can_sacrifice_as_cost(player, card, &test);
		int cless = MAX(0, get_updated_casting_cost(player, card, -1, event, -1) - (2*(max_can_sac)));

		if( has_mana_multi(player, MANACOST_XBR(cless, 1, 1)) ){
			return 1;
		}
		return 0;
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice");
		int max_can_sac = max_can_sacrifice_as_cost(player, card, &test);
		int cless = get_updated_casting_cost(player, card, -1, event, -1);

		enum{
			CHOICE_SAC = 1,
			CHOICE_NORMAL
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE,
							"Sacrifice creatures", max_can_sac, 5,
							"Cast Normally", has_mana_multi(player, MANACOST_XBR(cless, 1, 1)), 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SAC ){
			int mana = round_up_value(cless);

			int max = MIN(mana, max_can_sac);

			test.qty = max;
			char sac[151];
			int cts = mark_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST | SAC_DONE, &test, sac);

			if( spell_fizzled != 1 ){
				charge_mana_multi(player, MANACOST_XBR(MAX(0, cless-(2*cts)), 1, 1));
			}

			if (cancel != 1){
				int c;
				for( c = 0; c < active_cards_count[player]; ++c ){
					if( sac[c] ){
						get_card_instance(player, c)->state &= ~STATE_CANNOT_TARGET;
						kill_card(player, c, KILL_SACRIFICE);
					}
				}
			}
			else{
				ai_modifier -= 99;
				return 0;
			}

			return get_id(player, card);
		}
		else if( choice == CHOICE_NORMAL ){
			charge_mana_multi(player, MANACOST_XBR(cless, 1, 1));
		}
	}
	if( event == EVENT_RESOLVE_SPELL ){
		player_sacrifices_a_permanent(player, card, 1-player, TYPE_CREATURE, SAC_CAUSED);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_AVATAR, &token);
		token.pow = 3;
		token.tou = 6;
		token.color_forced = COLOR_TEST_BLACK | COLOR_TEST_RED;
		token.special_infos = 67;
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_eyetwitch(int player, int card, event_t event){
/* CARD_ID_EYETWITCH	22662
Eyetwitch	|B
Creature - Eye Bat 1/1
Flying
When ~ dies, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		learn(player, card);

	return 0;
}

int card_fervent_mastery(int player, int card, event_t event){
/* CARD_ID_FERVENT_MASTERY	22663
Fervent Mastery	|3|R|R
Sorcery
You may pay |2|R|R rather than pay this spell's mana cost.
If the |2|R|R cost was paid, an opponent discards any number of cards, then draws that many cards.
Search your library for up to three cards, put them into your hand, shuffle, then discard three cards at random. */
	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XR(2, 2)) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else
			get_card_instance(player, card)->info_slot = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->targets[1].player = 0;
		int alt_cost = get_card_instance(player, card)->info_slot == 1 && !played_for_free(player, card) && ! is_token(player, card);
		int choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
						"Pay alternate mana cost", alt_cost, 10,
						"Pay full mana cost", has_mana_to_cast_id(player, event, CARD_ID_FERVENT_MASTERY), 15);
			if( ! choice )
				spell_fizzled = 1;
			if( choice == 1 ){
			//	int cless = get_updated_casting_cost(player, card, -1, event, 1);
				charge_mana_multi(player, MANACOST_XR(2, 2));
				if( spell_fizzled != 1 ){
					instance->targets[1].player = 66;
				}
			}
			if( choice == 2 ){
				charge_mana_from_id(player, card, event, CARD_ID_FERVENT_MASTERY);
			}
			if( spell_fizzled )
				return 0;
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->targets[1].player == 66 ){
			int p = 1-player;
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
			int disc = 0;
			while( hand_count[p] ){
					int selected = new_select_a_card(p, p, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
					if( selected > -1 ){
						disc++;
						discard_card(p, selected);
						if( disc == 3 && IS_AI(p) ){
							break;
						}
					}
					else{
						break;
					}
			}
			draw_cards(p, disc);
		}
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card.");
		this_test.qty = 3;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		new_multidiscard(player, 3, DISC_RANDOM, player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_field_trip(int player, int card, event_t event){
/* CARD_ID_FIELD_TRIP	22664
Field Trip	|2|G
Sorcery
Search your library for a basic |H2Forest card, put that card onto the battlefield tapped, then shuffle.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, get_hacked_land_text(player, card, "Select a basic  %s card.", SUBTYPE_FOREST));
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		this_test.sub2 = SUBTYPE_BASIC;
		this_test.subtype_flag = F2_MULTISUBTYPE_ALL;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);
		learn(player, card);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int fdoc_legacy(int player, int card, event_t event){

	etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		add_1_1_counter(player, card, trigger_cause_controller, trigger_cause);
		pump_ability_until_eot(player, card, trigger_cause_controller, trigger_cause, 0, 0, 0, SP_KEYWORD_HASTE);
	}

	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_first_day_of_class(int player, int card, event_t event){
/* CARD_ID_FIRST_DAY_OF_CLASS	22665
First Day of Class	|1|R
Instant
Whenever a creature enters the battlefield under your control this turn, put a +1/+1 counter on it and it gains haste until end of turn.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int i;
		for(i=1; i<16; i++){
			if( has_mana(player, COLOR_ANY, i) )
				ai_modifier += 8;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		create_legacy_effect(player, card, &fdoc_legacy);

		learn(player, card);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_flamescroll_celebrant(int player, int card, event_t event){
/* CARD_ID_FLAMESCROLL_CELEBRANT	22666
Flamescroll Celebrant	|1|R	(modal front)
Creature - Human Shaman 2/1
Whenever an opponent activates an ability that isn't a mana ability, ~ deals 1 damage to that player.
|1|R: ~ gets +2/+0 until end of turn. */

	mdfc_front(player, card, event);

	if( (event == EVENT_PLAY_ABILITY || event == EVENT_TAPPED_TO_PLAY_ABILITY) &&
		affected_card_controller == 1-player &&
		(!(cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].extra_ability & EA_MANA_SOURCE) ||
			(tapped_for_mana_color < 0))
		){
		if( in_play(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
			damage_player(affected_card_controller, 1, player, card);
		}
	}

	return generic_shade(player, card, event, 0, MANACOST_XR(1, 1), 2, 0, KEYWORD_0, SP_KEYWORD_0);
}
int ris_legacy(int player, int card, event_t event){
	if( event == EVENT_ABILITIES || event == EVENT_CAST_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TARGET_TYPE_PLANESWALKER);
		remove_abilities_by_test(1-player, event, &test, AL_LOYALTY);
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE );
	}

	return 0;
}
int card_revel_in_silence(int player, int card, event_t event){
/* CARD_ID_REVEL_IN_SILENCE	22667
Revel in Silence	|W|W	(modal back)
Instant
Your opponents can't cast spells or activate planeswalkers' loyalty abilities this turn.
Exile ~. */
	mdfc_back(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		target_player_cant_cast_type(player, card, 1-player, TYPE_CREATURE|TYPE_ENCHANTMENT|TYPE_ARTIFACT|TARGET_TYPE_PLANESWALKER|TYPE_SPELL|TYPE_EFFECT);
		int legacy = create_legacy_effect(player, card, &ris_legacy);
		add_status(player, legacy, STATUS_INVISIBLE_FX);
		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_FLUNK	22668
Flunk	|1|B
Instant
Target creature gets -X/-X until end of turn, where X is 7 minus the number of cards in that creature's controller's hand. */

/* CARD_ID_FORTIFYING_DRAUGHT	22669
Fortifying Draught	|G
Instant
You gain 2 life. Target creature gets +X/+X until end of turn, where X is the amount of life you gained this turn. */

int card_fractal_summoning(int player, int card, event_t event){
/* CARD_ID_FRACTAL_SUMMONING	22671
Fractal Summoning	|X|GU|GU
Sorcery - Lesson
Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it. */
	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				set_x_for_x_spells(player, card, event, x_value);
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		make_fractal(player, card, 1, get_card_instance(player, card)->info_slot);
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_fracture2(int player, int card, event_t event){
/* CARD_ID_FRACTURE	22672
Fracture	|W|B
Instant
Destroy target artifact, enchantment, or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT | TYPE_ARTIFACT | TARGET_TYPE_PLANESWALKER);

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact, enchantment, or planeswalker.", 1, NULL);
}

/* CARD_ID_FROST_TRICKSTER	22673 == 0x200c8c0 card_frost_lynx
Frost Trickster	|2|U
Creature - Bird Wizard 2/2
Flying
When ~ enters the battlefield, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step. */

int card_frostboil_snarl(int player, int card, event_t event){
/* CARD_ID_FROSTBOIL_SNARL	22674
Frostboil Snarl	""
Land
As ~ enters the battlefield, you may reveal |Han Island or |H2Mountain card from your hand. If you don't, ~ enters the battlefield tapped.
|T: Add |U or |R. */
	soi_need_subtype_land(player, card, event, SUBTYPE_ISLAND, SUBTYPE_MOUNTAIN);
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_FUMING_EFFIGY	22675
Fuming Effigy	|3|R
Creature - Spirit 4/3
Whenever one or more cards leave your graveyard, ~ deals 1 damage to each opponent. */

int card_furycalm_snarl(int player, int card, event_t event){
/* CARD_ID_FURYCALM_SNARL	22676
Furycalm Snarl	""
Land
As ~ enters the battlefield, you may reveal |Ha Mountain or |H2Plains card from your hand. If you don't, ~ enters the battlefield tapped.
|T: Add |R or |W. */
	soi_need_subtype_land(player, card, event, SUBTYPE_PLAINS, SUBTYPE_MOUNTAIN);
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_GALAZETH_PRISMARI	22677
Galazeth Prismari	|2|U|R
Legendary Creature - Elder Dragon 3/4
Flying
When ~ enters the battlefield, create a Treasure token.
Artifacts you control have "|T: Add one mana of any color. Spend this mana only to cast an instant or sorcery spell." */

int card_gnarled_professor(int player, int card, event_t event){
/* CARD_ID_GNARLED_PROFESSOR	22678
Gnarled Professor	|2|G|G
Creature - Treefolk Druid 5/4
Trample
When ~ enters the battlefield, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		learn(player, card);
	}
	return 0;
}

/* CARD_ID_GO_BLANK	22679
Go Blank	|2|B
Sorcery
Target player discards two cards. Then exile that player's graveyard. */

int card_golden_ratio(int player, int card, event_t event){
/* CARD_ID_GOLDEN_RATIO	22680
Golden Ratio	|1|G|U
Sorcery
Draw a card for each different power among creatures you control. */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int8_t pws[255] = {0};
		int amount = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) ){
				int this_pw = get_power(player, c);
				if( ! pws[this_pw] ){
					amount++;
					pws[this_pw]++;
				}
			}
		}
		ai_modifier += (10*amount);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int8_t pws[255] = {0};
		int amount = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) ){
				int this_pw = get_power(player, c);
				if( ! pws[this_pw] ){
					amount++;
					pws[this_pw]++;
				}
			}
		}
		draw_cards(player, amount);
		kill_card(player, card, KILL_DESTROY );
	}

	return basic_spell(player, card, event);
}

int card_guiding_voice(int player, int card, event_t event){
/* CARD_ID_GUIDING_VOICE	22681
Guiding Voice	|W
Sorcery
Put a +1/+1 counter on target creature.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 1, 0, 0);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			learn(player, card);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 1, 0, 0);
}

int card_hall_monitor(int player, int card, event_t event){
/* CARD_ID_HALL_MONITOR	22682
Hall Monitor	|R
Creature - Lizard Shaman 1/1
Haste
|1|R, |T: Target creature can't block this turn. */

	haste(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(1, 1), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 )
			ai_modifier += 24;
		return 0;
	}

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, KEYWORD_0, SP_KEYWORD_CANNOT_BLOCK);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(1, 1), 0, &td, "TARGET_CREATURE");
}

/* CARD_ID_HALL_OF_ORACLES	22683
Hall of Oracles	""
Land
|T: Add |C.
|1, |T: Add one mana of any color.
|T: Put a +1/+1 counter on target creature. Activate only as a sorcery and only if you've cast an instant or sorcery spell this turn. */

int card_harness_infinity(int player, int card, event_t event){
/* CARD_ID_HARNESS_INFINITY	22684
Harness Infinity	|1|B|B|B|G|G|G
Instant
Exchange your hand and graveyard.
Exile ~. */
	if( event == EVENT_RESOLVE_SPELL ){
		int ids[151];
		int ids_c = 0;
		int c;
		for(c=active_cards_count[player]-1; c>-1; c--){
			if( in_hand(player, c) ){
				ids[ids_c] = get_original_internal_card_id(player, c);
				obliterate_card(player, c);
				ids_c++;
			}
		}
		for(c = count_graveyard(player)-1; c>-1; c--){
			int iid = get_grave(player)[c];
			add_card_to_hand(player, iid);
			remove_card_from_grave(player, c);
		}
		for(c = ids_c-1; c>-1; c--){
			raw_put_iid_on_top_of_graveyard(player, ids[c]);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_HEATED_DEBATE	22685
Heated Debate	|2|R
Instant
This spell can't be countered. (This includes by the ward ability.)
~ deals 4 damage to target creature or planeswalker. */

static int hofri_legacy(int player, int card, event_t event ){
	if( attached_leaves_play(player, card, event, 1, 0) ){
		DECL_INST();
		int pos, owner = inst->targets[1].player, iid = inst->targets[1].card;
		if( (pos = find_iid_in_rfg(owner, iid)) > -1 ){
			from_exile_to_graveyard(owner, pos);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
static void add_hofry_legacy(token_generation_t* token, int card_added, int number){
  int legacy = create_targetted_legacy_effect(token->s_player, token->s_card, &hofri_legacy, token->t_player, card_added);
  card_instance_t *instance = get_card_instance(token->s_player, legacy);
  instance->targets[1].player = (token->action_argument & 0xF); // Owner of the exiled card
  instance->targets[1].card = (token->action_argument)>>4; // Original internal card id
  add_a_subtype_permanently(token->s_player, token->s_card, token->t_player, card_added, SUBTYPE_SPIRIT);
}
static void create_hofri_token(int player, int card, int iid, int owner, int original_iid){
	token_generation_t token;
	default_token_definition(player, card, cards_data[iid].id, &token);
	token.action_argument = owner;
	token.action_argument |= original_iid << 4;
	token.special_code_on_generation = &add_hofry_legacy;
	generate_token(&token);
}
static int hofri_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_HOFRI_GHOSTFORGE ){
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
						return 0; // Don't fall to count_for_gfp_ability
					}
				}
				count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_TRACK_DEAD_CREATURES | GFPC_HOFRI_GHOSTFORGE | GFPC_EXTRA_SKIP_TOKENS | GFPC_STORE_OWNER, 0);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = BYTE0(result);
		DECL_INST();
		int i;
		for(i=0; i<num; i++){
			int owner = (inst->targets[i].player & 0xF);
			int iid = inst->targets[i].card;
			int original_iid = (inst->targets[i].player)>>4;
			inst->targets[i].player = inst->targets[i].card = 0;
			const int *grave = get_grave(owner);
			int j = 0;
			while( grave[j] != -1 ){
				if( get_grave(owner)[j] == iid  ){
					rfg_card_from_grave(owner, j);
					create_hofri_token(player, card, iid, owner, original_iid);
					break;
				}
				j++;
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_hofri_ghostforge(int player, int card, event_t event){
/* CARD_ID_HOFRI_GHOSTFORGE	22686
Hofri Ghostforge	|3|R|W
Legendary Creature - Dwarf Cleric 4/5
Spirits you control get +1/+1 and have trample and haste.
Whenever another nontoken creature you control dies, exile it. If you do, create a token that's a copy of that creature, except it's a Spirit in addition to
	its other types and it has "When this creature leaves the battlefield, return the exiled card to its owner's graveyard." */

	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == hofri_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &hofri_effect, player, card);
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
		count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, &test, GFPC_TRACK_DEAD_CREATURES | GFPC_HOFRI_GHOSTFORGE | GFPC_EXTRA_SKIP_TOKENS | GFPC_STORE_OWNER, 0);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->kill_code <= 0 ){
			int num = BYTE0(result);
			int i;
			for(i=0; i<num; i++){
				int owner = (instance->targets[i].player & 0xF);
				int iid = instance->targets[i].card;
				int original_iid = (instance->targets[i].player)>>4;
				instance->targets[i].player = instance->targets[i].card = 0;
				const int *grave = get_grave(owner);
				int j = 0;
				while( grave[j] != -1 ){
					if( get_grave(owner)[j] == iid  ){
						rfg_card_from_grave(owner, j);
						create_hofri_token(player, card, iid, owner, original_iid);
						break;
					}
					j++;
				}
			}
		}
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && affected_card != card && in_play(affected_card_controller, affected_card) && has_subtype(affected_card_controller, affected_card, SUBTYPE_SPIRIT) ){
			switch( event ){
					case EVENT_POWER:
					case EVENT_TOUGHNESS:
						event_result++;
						break;
					case EVENT_ABILITIES:
					{
						haste(affected_card_controller, affected_card, event);
						event_result |= KEYWORD_TRAMPLE;
						break;
					}
					default:
						break;
			}
		}
	}

	return 0;
}

int card_honor_troll(int player, int card, event_t event){
/* CARD_ID_HONOR_TROLL	22687
Honor Troll	|2|G
Creature - Troll Druid 2/3
Vigilance
If you would gain life, you gain that much life plus 1 instead.
~ gets +2/+1 as long as you have 25 or more life. */

	vigilance(player, card, event);

	if( xtrigger_condition() == XTRIGGER_REPLACE_GAIN_LIFE && affect_me(player, card) && reason_for_trigger_controller == player
			&& trigger_cause_controller == player && life_gained > 0 && !is_humiliated(player, card, AL_TRIG) ){
		if (event == EVENT_TRIGGER)
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if (event == EVENT_RESOLVE_TRIGGER)
			life_gained++;
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && life[player] >= 25 ){
		switch (event){
				case EVENT_POWER:
					event_result+=2;
					break;
				case EVENT_TOUGHNESS:
					event_result++;
					break;
				default:
					break;
		}
	}

	return 0;
}

/* CARD_ID_HUMILIATE	22688
Humiliate	|W|B
Sorcery
Target opponent reveals their hand. You choose a nonland card from it. That player discards that card. Put a +1/+1 counter on a creature you control. */

int card_hunt_for_specimens(int player, int card, event_t event){
/* CARD_ID_HUNT_FOR_SPECIMENS	22689
Hunt for Specimens	|1|B
Sorcery
Create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life."
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

	if( event == EVENT_RESOLVE_SPELL){
		make_pest(player, card, 1);
		learn(player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_igneous_inspiration(int player, int card, event_t event){
/* CARD_ID_IGNEOUS_INSPIRATION	22690
Igneous Inspiration	|2|R
Sorcery
~ deals 3 damage to any target.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
			learn(player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_illuminate_history(int player, int card, event_t event){
/* CARD_ID_ILLUMINATE_HISTORY	22691
Illuminate History	|2|R|R
Sorcery - Lesson
Discard any number of cards, then draw that many cards. Then if there are seven or more cards in your graveyard, create a 3/2 |Sred and |Swhite Spirit creature token. */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 24;
	}

	if( event == EVENT_RESOLVE_SPELL){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		int disc = 0;
		while( hand_count[player] ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
				if( selected > -1 ){
					disc++;
					discard_card(player, selected);
					if( disc == 3 && IS_AI(player) )
						break;
				}
				else
					break;
		}

		if( count_graveyard(player) >= 7 )
			make_spirit_strixhaven(player, card, 1);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_ILLUSTRIOUS_HISTORIAN	22692
Illustrious Historian	|1|R
Creature - Human Shaman 2/1
|5, Exile ~ from your graveyard: Create a tapped 3/2 |Sred and |Swhite Spirit creature token. */

/* CARD_ID_INFUSE_WITH_VITALITY	22693
Infuse with Vitality	|B|G
Instant
Until end of turn, target creature gains deathtouch and "When this creature dies, return it to the battlefield tapped under its owner's control."
You gain 2 life. */

int card_ingenious_mastery(int player, int card, event_t event){
/* CARD_ID_INGENIOUS_MASTERY	22694
Ingenious Mastery	|X|2|U
Sorcery
You may pay |2|U rather than pay this spell's mana cost.
If the |2|U cost was paid, you draw three cards, then an opponent creates two Treasure tokens and they scry 2. If that cost wasn't paid, you draw X cards. */

	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XU(2, 1)) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->info_slot = 1;
		}
		else
			get_card_instance(player, card)->info_slot = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->targets[1].player = 0;
		if( get_card_instance(player, card)->info_slot == 1 && ! is_token(player, card) ){
			int choice = 1;
			if( has_mana_to_cast_id(player, event, CARD_ID_INGENIOUS_MASTERY) ){
				choice = DIALOG(player, card, event,
								DLG_RANDOM, DLG_NO_STORAGE,
								"Pay alternate mana cost", 1, 20,
								"Pay full mana cost", 1, 10);
				if( ! choice )
					spell_fizzled = 1;
			}
			if( choice == 1 ){
				charge_mana_multi(player, MANACOST_XU(2, 1));
				if( spell_fizzled != 1 ){
					instance->targets[1].player = 66;
				}
			}
			if( choice == 2 ){
				charge_mana_from_id(player, -1, event, CARD_ID_INGENIOUS_MASTERY);
				if( spell_fizzled == 1)
					return 0;
				charge_mana(player, COLOR_COLORLESS, -1);
			}
			if( spell_fizzled )
				return 0;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->targets[1].player == 66 ){
			draw_cards(player, 3);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_TREASURE, &token);
			token.t_player = 1-player;
			token.qty = 2;
			generate_token(&token);

			scry(1-player, 2);
		}
		else
			draw_cards(player, instance->info_slot);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_inkling_summoning(int player, int card, event_t event){
/* CARD_ID_INKLING_SUMMONING	22696
Inkling Summoning	|1|WB|WB
Sorcery - Lesson
Create a 2/1 |Swhite and |Sblack Inkling creature token with flying. */
	

	if( event == EVENT_RESOLVE_SPELL ){
		make_inkling(player, card, 1, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid(player, card, event);
}

int card_introduction_to_annihilation(int player, int card, event_t event){
/* CARD_ID_INTRODUCTION_TO_ANNIHILATION	22697
Introduction to Annihilation	|5
Sorcery - Lesson
Exile target nonland permanent. Its controller draws a card. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			draw_cards(instance->targets[0].player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_NONLAND_PERMANENT", 1, NULL);
}

/* CARD_ID_INTRODUCTION_TO_PROPHECY	22698 == 0x200270d card_preordain
Introduction to Prophecy	|3
Sorcery - Lesson
Scry 2, then draw a card. */

int card_jadzi_oracle_of_arcavios(int player, int card, event_t event){
/* CARD_ID_JADZI_ORACLE_OF_ARCAVIOS	22699
Jadzi, Oracle of Arcavios	|6|U|U	(modal front)
Legendary Creature - Human Wizard 5/5
Discard a card: Return ~ to its owner's hand.
Magecraft - Whenever you cast or copy an instant or sorcery spell, reveal the top card of your library. If it's a nonland card, you may cast it by paying |1 rather than paying its mana cost. If it's a land card, put it onto the battlefield. */
	mdfc_front(player, card, event);

	check_legend_rule(player, card, event);

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
// Magecraft - Whenever you cast or copy an instant or sorcery spell, reveal the top card of your library. If it's a nonland card, you may cast it by paying |1
// rather than paying its mana cost. If it's a land card, put it onto the battlefield. */
		int iid = deck_ptr[player][0];
		reveal_card_iid(player, card, iid);
		if( is_what(-1, iid, TYPE_LAND) )
			put_into_play_a_card_from_deck(player, player, 0);
		else{
			if( ! can_legally_play_iid(player, iid))
				return 0;

			char buffer[100];
			scnprintf(buffer, 100, "Cast %s", cards_ptr[cards_data[iid].id]->name);
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
								buffer, has_mana(player, COLOR_COLORLESS, 1), 10,
								"Decline", 1, 1);
			if( choice == 2 )
				return 0;

			charge_mana(player, COLOR_COLORLESS, 1);
			if( spell_fizzled != 1 )
				play_card_in_deck_for_free(player, player, 0);
		}
	}

	if( !IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		if( in_play(inst->parent_controller, inst->parent_card) ){
			bounce_permanent(inst->parent_controller, inst->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}
int card_journey_to_the_oracle(int player, int card, event_t event){
/* CARD_ID_JOURNEY_TO_THE_ORACLE	22700
Journey to the Oracle	|2|G|G	(modal back)
Sorcery
You may put any number of land cards from your hand onto the battlefield. Then if you control eight or more lands, you may discard a card. If you do, return ~ to its owner's hand. */
	mdfc_back(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a Land card to put into play.");
		this_test.id = 904; // Face-down card
		this_test.id_flag = DOESNT_MATCH;
		int face_down_card_iid = get_internal_card_id_from_csv_id(904);
		int lands[151];
		int iids[151];
		int lc = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_hand(player, c) && is_what(player, c, TYPE_LAND) ){
				lands[lc] = c;
				iids[lc] = get_original_internal_card_id(player, c);
				lc++;
			}
		}
		int chosen = 0;
		while( chosen < lc ){
				int selected = select_card_from_zone(player, player, iids, lc, 0, AI_MAX_VALUE, -1, &this_test);
				if( selected == -1 )
					break;
				iids[selected] = face_down_card_iid;
				chosen++;
		}
		while( lc > -1 ){
				if( iids[lc] == face_down_card_iid )
					put_into_play(player, lands[lc]);
				lc--;
		}
		if( hand_count[player] && count_subtype(player, TYPE_LAND, -1) >= 8 ){
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected != -1 ){
				new_discard_card(player, selected, DISC_CAUSED, player);
				bounce_permanent(player, card);
				return 0;
			}
		}
		kill_card(player, card, KILL_BURY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_KAROK_WRANGLER	22701
Karok Wrangler	|4|G
Creature - Elf Druid 3/3
Magecraft - Whenever you cast or copy an instant or sorcery spell, put a +1/+1 counter on target creature you control. */

static int kasmina_effect(int player, int card, event_t event){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		DECL_INST();
		if( inst->damage_target_player > -1 ){
			if( get_id(inst->damage_target_player, inst->damage_target_card) != CARD_ID_KASMINA_ENIGMA_SAGE ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	DECL_INST();

	if( event == EVENT_CAN_ACTIVATE ){
		int i;
		for(i=0;i<active_cards_count[player];i++){
			card_instance_t* pw;
			int kc = inst->damage_target_card;
			if( (pw = in_play(player, i)) && is_planeswalker(player, i) && (i != kc) ){
				int iid = get_internal_card_id_from_csv_id(CARD_ID_KASMINA_ENIGMA_SAGE);
				CardFunction fn = cards_data[iid].code_pointer;
				if( call_card_fn(fn, pw, player, i, event) )
					return 1;
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.illegal_abilities = 0;
		td.allowed_controller = player;
		if( can_target(&td) && new_pick_target(&td, "Select a planeswalker to activate.", 1, 1|GS_LITERAL_PROMPT) ){
			int p = inst->targets[1].player, c = inst->targets[1].card;
			int kp = inst->damage_target_player, kc = inst->damage_target_card;
			if( p == kp && c == kc ){
				cancel = 1;
				return 0;
			}
			card_instance_t* pw = get_card_instance(p, c);
			int iid = get_internal_card_id_from_csv_id(CARD_ID_KASMINA_ENIGMA_SAGE);
			CardFunction fn = cards_data[iid].code_pointer;
			call_card_fn(fn, pw, p, c, event);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int iid = get_internal_card_id_from_csv_id(CARD_ID_KASMINA_ENIGMA_SAGE);
		CardFunction fn = cards_data[iid].code_pointer;
		int p = inst->targets[1].player, c = inst->targets[1].card;
		card_instance_t* pw = get_card_instance(p, c);
		call_card_fn(fn, pw, p, c, event);
	}
	return 0;
}
int card_kasmina_enigma_sage(int player, int card, event_t event){
/* CARD_ID_KASMINA_ENIGMA_SAGE	22702
Kasmina, Enigma Sage	|1|G|U
Legendary Planeswalker - Kasmina (2)
Each other planeswalker you control has the loyalty abilities of ~.
+2: Scry 1.
-X: Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it.
-8: Search your library for an instant or sorcery card that shares a color with this planeswalker, exile that card, then shuffle. You may cast that card without paying its mana cost. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == kasmina_effect ){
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
			int legacy = create_targetted_legacy_activate(player, card, &kasmina_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
		}
	}

	check_legend_rule(player, card, event);

	if (IS_GAA_EVENT(event)){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		enum {
			CHOICE_SCRY = 1,
			CHOICE_FRACTAL,
			CHOICE_EXILE_SPELL
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Scry 2", 1, 10, 2,
						"Create a Fractal", 1, 20, 0,
						"Exile a spell from your deck and you can cast it", 1, 50, -8
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_FRACTAL ){
					int amount = MAX(1, count_counters(player, card, COUNTER_LOYALTY));
					if( ! IS_AI(player) ){
						amount = -1;
						while( amount < 0 || amount > count_counters(player, card, COUNTER_LOYALTY) )
								amount = choose_a_number(player, "How many Loyalty you'll remove?", 1);
					}
					remove_counters(player, card, player, card, COUNTER_LOYALTY, amount);
					instance->targets[1].player = amount;
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_SCRY ){
				scry(player, 2);
			}
			else if( choice == CHOICE_FRACTAL ){
					make_fractal(player, card, 1, instance->targets[1].player);
			}
			else if( choice == CHOICE_EXILE_SPELL ){
					char buffer[100];
					char buffer3[100];
					int clr =  get_color(instance->parent_controller, instance->parent_card);
					scnprintf(buffer, 100, "Select a %s instant or sorcery card.", get_color_text(player, buffer3, clr));
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_SPELL, buffer);
					this_test.color = clr;
					int selected = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_CMC, -1, &this_test);
					if( selected > -1 ){
						int iid = deck_ptr[player][selected];
						rfg_card_in_deck(player, selected);
						if( can_legally_play_iid(player, iid) ){
							char buffer2[100];
							scnprintf(buffer2, 100, "Play %s", cards_ptr[cards_data[iid].id]->name);
							int choice2 = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
												buffer2, 1, 20,
												"Decline", 1, 10);
							if( choice2 == 1 ){
								play_card_in_exile_for_free(player, player, cards_data[iid].id);
							}
						}
					}
			}
		}
	}
	return planeswalker(player, card, event, 2);
}

int card_kelpie_guide(int player, int card, event_t event){
/* CARD_ID_KELPIE_GUIDE	22703
Kelpie Guide	|2|U
Creature - Beast 2/2
|T: Untap another target permanent you control.
|T: Tap target permanent. Activate only if you control eight or more lands. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.preferred_controller = player;
	td.special = TARGET_SPECIAL_NOT_ME;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_PERMANENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(0), 0, &td, NULL) )
			return 1;
		if( count_permanents_by_type(player, TYPE_LAND) >= 8 && generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(0), 0, &td2, NULL) )
			return 1;
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = instance->info_slot = 0;
		int abils[3] = {	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(0), 0, &td, NULL),
							count_subtype(player, TYPE_LAND, -1) >= 8 && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(0), 0, &td2, NULL)
		};


		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
						"Untap another target permanent", abils[1], current_turn == player ? 30 : 10,
						"Tap target permanent", abils[2], 20);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(0), 0, &td, "Select another target permanent you control.");
			if( spell_fizzled != 1 )
				ai_mod_for_untap_effects(player, card, 0, 0);
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(0), 0, &td2, "TARGET_PERMANENT");
			if( spell_fizzled != 1 ){
				int mod = get_cmc(instance->targets[0].player, instance->targets[0].card)*5;
				ai_modifier += (instance->targets[0].player == 1-player ? mod : -mod);
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 && valid_target(&td) )
			untap_card(instance->targets[0].player, instance->targets[0].card);
		if( choice == 2 && valid_target(&td2) )
			tap_card(instance->targets[0].player, instance->targets[0].card);
	}

	return 0;
}

static int card_exiled_with_study_counter(int player, int card, event_t event){
// instance->targets[0].card = IID of the exiled card
	if (event == EVENT_SET_LEGACY_EFFECT_NAME && get_card_instance(player, card)->targets[0].card > -1 ){
		int iid = get_card_instance(player, card)->targets[0].card;
		scnprintf(set_legacy_effect_name_addr, 51, "%s", cards_ptr[cards_data[iid].id]->name);
	}
	if (event == EVENT_SET_LEGACY_EFFECT_TEXT){
		scnprintf(set_legacy_effect_name_addr, 51, "Exiled with a study counter.");
	}
	if( event == EVENT_STATIC_EFFECTS ){
		int iid = get_card_instance(player, card)->targets[0].card;
		int owner = get_card_instance(player, card)->targets[0].player;
		int c, count = 0;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == card_exiled_with_study_counter && count_counters(player, c, COUNTER_STUDY) && inst->targets[0].card == iid ){
					count++;
				}
			}
		}

		if( count > count_iid_in_rfg(owner, iid) )
			kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
static void create_exile_with_study_counter_legacy(int player, int card, int iid, int owner){
	int legacy = create_legacy_effect(player, card, &card_exiled_with_study_counter);
	if( legacy != -1 ){
		add_counters(player, card, player, legacy, COUNTER_STUDY, 1);
		card_instance_t* leg = get_card_instance(player, legacy);
		int csvid = cards_data[iid].id;
		leg->targets[0].card = iid;
		leg->targets[0].player = owner;
		leg->eot_toughness = EVENT_SET_LEGACY_EFFECT_NAME | EVENT_SET_LEGACY_EFFECT_TEXT;
		leg->display_pic_csv_id = csvid;
		leg->display_pic_num = get_card_image_number(csvid, leg->damage_source_player, leg->damage_source_card);
	}
}
static int count_different_mana_values_among_card_exiled_with_study_counter(int player){
	int manacosts[20] = {0};
	int mc = 0;
	int c;
	for(c=0; c<active_cards_count[player]; c++){
		if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
			card_instance_t *inst = get_card_instance(player, c);
			if( inst->info_slot_fn == card_exiled_with_study_counter && count_counters(player, c, COUNTER_STUDY) ){
				int cmc = get_cmc_by_internal_id(inst->targets[0].card);
				if( ! manacosts[cmc] ){
					manacosts[cmc]++;
					mc++;
				}
			}
		}
	}
	return mc;
}
int card_kianne_dean_of_substance(int player, int card, event_t event){
/* CARD_ID_KIANNE_DEAN_OF_SUBSTANCE	22704
Kianne, Dean of Substance	|2|G	(modal front)
Legendary Creature - Elf Druid 2/2
|T: Exile the top card of your library. If it's a land card, put it into your hand. Otherwise, put a study counter on it.
|4|G: Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put a +1/+1 counter on it for each different mana value among nonland cards you own in exile with study counters on them. */

	check_legend_rule(player, card, event);

	mdfc_front(player, card, event);
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(0), 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, 0, MANACOST_XG(4, 1), 0, NULL, NULL) )
			return 1;
	}

	if( event == EVENT_ACTIVATE ){
		int value = count_different_mana_values_among_card_exiled_with_study_counter(player);
		instance->number_of_targets = instance->info_slot = 0;
		int abils[3] = {	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(0), 0, NULL, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XG(4, 1), 0, NULL, NULL)
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
						"Tap and exile top card", abils[1], 20,
						"Create a Fractal", abils[2], value * 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(0), 0, NULL, NULL);
			if( spell_fizzled != 1 )
				ai_modifier += 24;
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, 0, MANACOST_XG(4, 1), 0, NULL, NULL);
			if( spell_fizzled != 1 )
				ai_modifier += (value*10);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 ){
			int iid = deck_ptr[player][0];
			if( iid == -1 )
				return 0;
			if( is_what(-1, iid, TYPE_LAND) )
				put_into_play_a_card_from_deck(player, player, 0);
			else{
				create_exile_with_study_counter_legacy(player, card, iid, player);
				rfg_top_card_of_deck(player);
			}
		}
		if( choice == 2 )
			make_fractal(player, card, 1, count_different_mana_values_among_card_exiled_with_study_counter(player));
	}

	return 0;
}
int card_imbraham_dean_of_theory(int player, int card, event_t event){
/* CARD_ID_IMBRAHAM_DEAN_OF_THEORY	22705
Imbraham, Dean of Theory	|2|U|U	(modal back)
Legendary Creature - Bird Wizard 3/3
Flying
|X|U|U, |T: Exile the top X cards of your library and put a study counter on each of them. Then you may put a card you own in exile with a study counter on it into your hand. */

	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		int x = instance->info_slot;
		instance->info_slot = 0;
		while(x && deck_ptr[player][0] != -1){
			int iid = deck_ptr[player][0];
			create_exile_with_study_counter_legacy(player, card, iid, player);
			rfg_top_card_of_deck(player);
			x--;
		}

		int iids[151];
		int c, ic=0;
		card_instance_t* inst;
		for(c=0; c<active_cards_count[player]; c++){
			if( (inst = in_play(player, c)) && is_what(player, c, TYPE_EFFECT) ){
				if( inst->info_slot_fn == card_exiled_with_study_counter && count_counters(player, c, COUNTER_STUDY) ){
					iids[ic] = inst->targets[0].card;
					ic++;
				}
			}
		}

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to put into your hand.");
		int selected = select_card_from_zone(player, player, iids, ic, 0, AI_MAX_VALUE, -1, &test);
		if( selected == -1 ){
			return 0;
		}

		int pos, iid = iids[selected];
		if( (pos = find_iid_in_rfg(player, iid)) > -1 ){
			add_card_to_hand(player, iid);
			remove_card_from_rfg_by_position(player, pos);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(-1, 2), 0, NULL, NULL);
}

/* CARD_ID_KILLIAN_INK_DUELIST	22706
Killian, Ink Duelist	|W|B
Legendary Creature - Human Warlock 2/2
Lifelink
Menace (This creature can't be blocked except by two or more creatures.)
Spells you cast that target a creature cost |2 less to cast. */

/* CARD_ID_LASH_OF_MALICE	22707
Lash of Malice	|B
Instant
Target creature gets +2/-2 until end of turn. */

/* CARD_ID_LEECH_FANATIC	22708
Leech Fanatic	|1|B
Creature - Human Warlock 2/2
As long as it's your turn, ~ has lifelink. */

int card_leonin_lightscribe(int player, int card, event_t event){
/* CARD_ID_LEONIN_LIGHTSCRIBE	22709
Leonin Lightscribe	|1|W
Creature - Cat Cleric 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, creatures you control get +1/+1 until end of turn. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		pump_creatures_until_eot_merge_pt(player, card, player, 1, 1, NULL);
	}

	return 0;
}

int card_letter_of_acceptance(int player, int card, event_t event){
/* CARD_ID_LETTER_OF_ACCEPTANCE	22710
Letter of Acceptance	|3
Artifact
|T: Add one mana of any color.
|2, |T, Sacrifice ~: Draw a card. */

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producer(player, card, event) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(3), 0, NULL, NULL) )
			return 1;
	}

	if(event == EVENT_ACTIVATE ){
		int choice = instance->mode = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(3), 0, NULL, NULL) )
		{
			int ai_choice = count_permanents_by_type(player, TYPE_LAND) > 6 ? 1 : 0;
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Sac and draw 1\n Cancel", ai_choice);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				instance->mode = 1;
				ai_modifier += (70-(hand_count[player]*10));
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
		draw_cards(player, 1);
	}

	return 0;
}

int card_leyline_invocation(int player, int card, event_t event){
/* CARD_ID_LEYLINE_INVOCATION	22711
Leyline Invocation	|5|G
Sorcery
Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it, where X is the number of lands you control. */
	if(event == EVENT_RESOLVE_SPELL ){
		make_fractal(player, card, 1, count_subtype(player, TYPE_LAND, -1));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_lorehold_apprentice(int player, int card, event_t event){
/* CARD_ID_LOREHOLD_APPRENTICE	22712
Lorehold Apprentice	|R|W
Creature - Human Cleric 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, until end of turn, Spirit creatures you control gain "|T: This creature deals 1 damage to each opponent." */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		int c;
		card_instance_t* instance;
		for (c = 0; c < active_cards_count[player]; ++c){
			if ((instance = in_play(player, c))
					&& instance->internal_card_id == LEGACY_EFFECT_ACTIVATED && instance->info_slot_fn == effect_flame_fusillade
					&& instance->targets[2].player == TYPE_CREATURE && instance->targets[2].card == SUBTYPE_SPIRIT)
			{
				return 0;
			}
		}
		int legacy = create_legacy_activate(player, card, &effect_flame_fusillade);
		if (legacy >= 0){
			card_instance_t* leg = get_card_instance(player, legacy);
			leg->targets[2].player = TYPE_CREATURE;
			leg->targets[2].card = SUBTYPE_SPIRIT;
			leg->eot_toughness = EVENT_SET_LEGACY_EFFECT_NAME | EVENT_SET_LEGACY_EFFECT_TEXT;
		}
	}

	return 0;
}

int card_lorehold_campus(int player, int card, event_t event){
/* CARD_ID_LOREHOLD_CAMPUS	22713
Lorehold Campus	""
Land
~ enters the battlefield tapped.
|T: Add |R or |W.
|4, |T: Scry 1. */

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer_tapped(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producer(player, card, event) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL) )
			return 1;
	}

	if(event == EVENT_ACTIVATE ){
		int choice = instance->mode = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL) )
		{
			int ai_choice = (hand_count[player] <= 2 && current_turn != player) ? 1 : 0;
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Scry 1\n Cancel", ai_choice);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_NONE, MANACOST_X(4), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				instance->mode = 1;
				ai_modifier += (hand_count[player] <= 2 && current_turn != player) ? 48 : -48;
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
		scry(player, 1);
	}

	return 0;
}

int card_lorehold_command(int player, int card, event_t event){
/* CARD_ID_LOREHOLD_COMMAND	22714
Lorehold Command	|3|R|W
Instant
Choose two -
* Create a 3/2 |Sred and |Swhite Spirit creature token.
* Creatures you control get +1/+0 and gain indestructible and haste until end of turn.
* ~ deals 3 damage to any target. Target player gains 3 life.
* Sacrifice a permanent, then draw two cards. */
	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

		target_definition_t td2;
		default_target_definition(player, card, &td2, 0);
		td2.zone = TARGET_ZONE_PLAYERS;
		td2.preferred_controller = player;


		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent to sacrifice.");

		card_instance_t* instance = get_card_instance(player, card);

		if (event == EVENT_CAN_CAST ){
			return basic_spell(player, card, event); // As at least 3 effects on 4 are always available
		}

		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_SPIRIT = 1,
			CHOICE_P1_AND_INDESTRUCTIBLE = 2,
			CHOICE_DAMAGE_AND_GAIN = 3,
			CHOICE_SAC_AND_DRAW = 4
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5] = {0,0,0,0,0};
		int priority[5] = {1,1,1,1,1};

		if (!(!IS_AI(player) || event == EVENT_RESOLVE_SPELL)){
			int bonus = count_subtype(1-player, TYPE_CREATURE, -1) * 8;
			priority[CHOICE_SPIRIT] = 32-bonus;
			priority[CHOICE_P1_AND_INDESTRUCTIBLE] = ((current_turn == player && current_phase == PHASE_AFTER_BLOCKING) || current_turn != player) ? bonus : 5;
			priority[CHOICE_DAMAGE_AND_GAIN] = 20;
			priority[CHOICE_SAC_AND_DRAW] = 70-(hand_count[player]*10);
		}
		if (event != EVENT_RESOLVE_SPELL){
			abils[CHOICE_SPIRIT] = abils[CHOICE_P1_AND_INDESTRUCTIBLE] = abils[CHOICE_SAC_AND_DRAW] = 1;
			abils[CHOICE_DAMAGE_AND_GAIN] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, &test) && can_target(&td2);
		}

			choices[0] = DIALOG(player, card, event,
								DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM,
								"Create a 3/2 Spirit",			abils[CHOICE_SPIRIT], 	priority[CHOICE_SPIRIT],
								"Pump your creatures",			abils[CHOICE_P1_AND_INDESTRUCTIBLE], 	priority[CHOICE_P1_AND_INDESTRUCTIBLE],
								"Damage & gain life",			abils[CHOICE_DAMAGE_AND_GAIN], 	priority[CHOICE_DAMAGE_AND_GAIN],
								"Sac & draw",					abils[CHOICE_SAC_AND_DRAW], 	priority[CHOICE_SAC_AND_DRAW]);

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_DAMAGE_AND_GAIN:
						generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target to damage.", 1, NULL);
						if ( spell_fizzled != 1 )
							new_pick_target(&td2, "Select target player to gain life.", 1, 1 | GS_LITERAL_PROMPT);
						break;

					case CHOICE_P1_AND_INDESTRUCTIBLE:
					case CHOICE_SAC_AND_DRAW:
					case CHOICE_SPIRIT:
						break;

					case CHOICE_INVALID_TARGET:
						spell_fizzled = 1;
						break;
				}
			}
		}

		if (event == EVENT_RESOLVE_SPELL){
			int choice;
				for (choice = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							break;

						case CHOICE_SPIRIT:
							make_spirit_strixhaven(player, card, 1);
							break;

						case CHOICE_P1_AND_INDESTRUCTIBLE:
							pump_creatures_until_eot(player, card, player, 0, 1, 0, 0, SP_KEYWORD_INDESTRUCTIBLE, NULL);
							break;

						case CHOICE_DAMAGE_AND_GAIN:
							if( valid_target(&td) ){
								damage_target0(player, card, 3);
								if( validate_target(player, card, &td2, 1) )
									gain_life(instance->targets[1].player, 3);
							}
							break;

						case CHOICE_SAC_AND_DRAW:
							player_sacrifices_a_permanent(player, card, player, TYPE_PERMANENT, SAC_NO_CANCEL | SAC_CAUSED);
							draw_cards(player, 2);
							break;
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return basic_spell(player, card, event);
}

int card_lorehold_excavation(int player, int card, event_t event){
	/* CARD_ID_LOREHOLD_EXCAVATION	22715
	Lorehold Excavation	|R|W
	Enchantment
	At the beginning of your end step, mill a card. If a land card was milled this way, you gain 1 life. Otherwise, ~ deals 1 damage to each opponent.
		(To mill a card, put the top card of your library into your graveyard.)
	|5, Exile a creature card from your graveyard: Create a tapped 3/2 |Sred and |Swhite Spirit creature token.
	*/

	if( eot_trigger(player, card, event) && current_turn == player && ! is_humiliated(player, card, AL_TRIG) ){
		special_mill(player, card, CARD_ID_LOREHOLD_EXCAVATION, player, 1);
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to exile from your graveyard.");

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_X(5), 0, NULL, NULL) ){
			return new_special_count_grave(player, &test) ? 1 : 0;
		}
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, 0, MANACOST_X(5), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &test) <= -1 ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		token_generation_t token;
		default_token_definition(instance->parent_controller, instance->parent_card, CARD_ID_SPIRIT, &token);
		token.pow = 3;
		token.tou = 2;
		token.color_forced = COLOR_TEST_RED | COLOR_TEST_WHITE;
		token.action = TOKEN_ACTION_TAPPED;
		generate_token(&token);
	}

	return 0;
}

/* CARD_ID_LOREHOLD_PLEDGEMAGE	22716
Lorehold Pledgemage	|1|RW|RW
Creature - Kor Shaman 2/2
First strike
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ gets +1/+0 until end of turn. */

/* CARD_ID_LUKKA_WAYWARD_BONDER_EMBLEM	22717 == 0X20040c1	CARD_ID_WARSTORM_SURGE
Lukka, Wayward Bonder Emblem	""
Emblem - Lukka
Whenever a creature enters the battlefield under your control, it deals damage equal to its power to any target. */

/* CARD_ID_MAELSTROM_MUSE	22718
Maelstrom Muse	|1|U|UR|R
Creature - Djinn Wizard 2/4
Flying
Whenever ~ attacks, the next instant or sorcery spell you cast this turn costs |X less to cast, where X is ~'s power as this ability resolves. */

/* CARD_ID_MAGE_DUEL	22719
Mage Duel	|2|G
Sorcery
This spell costs |2 less to cast if you've cast another instant or sorcery spell this turn.
Target creature you control gets +1/+2 until end of turn. Then it fights target creature you don't control. (Each deals damage equal to its power to the other.) */

int card_mage_hunter(int player, int card, event_t event){
/* CARD_ID_MAGE_HUNTER	22720
Mage Hunter	|3|B
Creature - Horror 3/4
Whenever an opponent casts or copies an instant or sorcery spell, they lose 1 life. */
	magecraft_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		lose_life(1-player, 1);
	}

	return 0;
}

/* CARD_ID_MAGE_HUNTERS_ONSLAUGHT	22721
Mage Hunters' Onslaught	|2|B|B
Sorcery
Destroy target creature or planeswalker.
Whenever a creature blocks this turn, its controller loses 1 life. */

/* CARD_ID_MAGMA_OPUS	22722
Magma Opus	|6|U|R
Instant
~ deals 4 damage divided as you choose among any number of targets. Tap two target permanents. Create a 4/4 |Sblue and |Sred Elemental creature token. Draw two cards.
|UR|UR, Discard ~: Create a Treasure token. */

/* CARD_ID_MAKE_YOUR_MARK	22723
Make Your Mark	|RW
Instant
Target creature gets +1/+0 until end of turn. When that creature dies this turn, create a 3/2 |Sred and |Swhite Spirit creature token. */

int card_manifestation_sage(int player, int card, event_t event){
/* CARD_ID_MANIFESTATION_SAGE	22724
Manifestation Sage	|GU|GU|GU|GU
Creature - Human Wizard 2/2
When ~ enters the battlefield, create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it, where X is the number of cards in your hand. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		make_fractal(player, card, 1, hand_count[player]);
	}

	return hybrid(player, card, event);
}

int card_mascot_exhibition(int player, int card, event_t event){
/* CARD_ID_MASCOT_EXHIBITION	22725
Mascot Exhibition	|7
Sorcery - Lesson
Create a 2/1 |Swhite and |Sblack Inkling creature token with flying, a 3/2 |Sred and |Swhite Spirit creature token, and a 4/4 |Sblue and |Sred Elemental creature token. */

	if( event == EVENT_RESOLVE_SPELL ){
		make_inkling(player, card, 1, 0);
		make_spirit_strixhaven(player, card, 1);
		make_elemental(player, card, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_MASCOT_INTERCEPTION	22726
Mascot Interception	|3|R
Sorcery
This spell costs |3 less to cast if it targets a creature token.
Gain control of target creature until end of turn. Untap that creature. It gets +2/+0 and gains haste until end of turn. */

int card_master_symmetrist(int player, int card, event_t event){
/* CARD_ID_MASTER_SYMMETRIST	22727
Master Symmetrist	|2|G|G
Creature - Rhino Druid 4/4
Reach
Whenever a creature you control with power equal to its toughness attacks, it gains trample until end of turn. */
	store_attackers(player, card, event, DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		for (--amt; amt >= 0; --amt)
			if (in_play(current_turn, attackers[amt]) && get_power(current_turn, attackers[amt]) == get_toughness(current_turn, attackers[amt]) )
				pump_ability_until_eot_no_repeat(player, card, current_turn, attackers[amt], KEYWORD_TRAMPLE, SP_KEYWORD_0);
	}
	return 0;
}

/* CARD_ID_MAVINDA_STUDENTS_ADVOCATE	22728
Mavinda, Students' Advocate	|2|W
Legendary Creature - Bird Advisor 2/3
Flying
|0: You may cast target instant or sorcery card from your graveyard this turn. If that spell doesn't target a creature you control, it costs |8 more to cast this way. If that spell would be put into your graveyard, exile it instead. Activate only once each turn. (You still pay the spell's costs. Timing rules for the spell still apply.) */

/* CARD_ID_MENTORS_GUIDANCE	22729
Mentor's Guidance	|2|U
Sorcery
When you cast this spell, copy it if you control a planeswalker, Cleric, Druid, Shaman, Warlock, or Wizard.
Scry 1, then draw a card. */

int card_mercurial_transformation(int player, int card, event_t event){
/* CARD_ID_MERCURIAL_TRANSFORMATION	22730
Mercurial Transformation	|1|U
Sorcery - Lesson
Until end of turn, target nonland permanent loses all abilities and becomes your choice of a |Sblue Frog creature with base power and toughness 1/1 or
	a |Sblue Octopus creature with base power and toughness 4/4. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_NONLAND_PERMANENT", 1, NULL);
		if( spell_fizzled == 1 )
			return 0;
		DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
				"Frog", 1, 1,
				"Octopus", 1, 1);
		if( spell_fizzled == 1 )
			return 0;
		if( IS_AI(player) || ai_is_speculating == 1 ){ 
			int par = 0;
			if( instance->targets[0].player == 1-player ){
				par = get_power(instance->targets[0].player, instance->targets[0].card);
				if( ! is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) )
					par = get_cmc(instance->targets[0].player, instance->targets[0].card);
				ai_modifier += (par * 8);
			}
			else{
				par = get_power(instance->targets[0].player, instance->targets[0].card);
				if( ! is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) ){
					par = get_cmc(instance->targets[0].player, instance->targets[0].card);
					ai_modifier += (32-(par * 8));
				}
				else{
					if( par >= 4 )
						ai_modifier -= (par*8);
					else
						ai_modifier += (32-(par*8));
				}
			}
		}
		return 0;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int mode = instance->mode;
			if( ! is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) ){
				int pt = mode == 1 ? 1 : 4;
				int legacy = turn_into_creature(player, card, instance->targets[0].player, instance->targets[0].card, 1, pt, pt);
				card_instance_t *leg = get_card_instance(player, legacy);
				leg->targets[6].player = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
				leg->targets[9].player = 1; // Forced subtype
				leg->targets[9].card = (mode == 1 ? SUBTYPE_FROG : SUBTYPE_OCTOPUS);
			}
			else{
				test_definition_t test;
				default_test_definition(&test, 0);
				test.power = test.toughness = (mode == 1 ? 1 : 4);
				test.subtype = (mode == 1 ? SUBTYPE_FROG : SUBTYPE_OCTOPUS);
				test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
				humiliate_and_set_pt_abilities(player, card, instance->targets[0].player, instance->targets[0].card, 4, &test);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
}

int card_mila_crafty_companion(int player, int card, event_t event){
/* CARD_ID_MILA_CRAFTY_COMPANION	22731
Mila, Crafty Companion	|1|W|W	(modal front)
Legendary Creature - Fox 2/3
Whenever an opponent attacks one or more planeswalkers you control, put a loyalty counter on each planeswalker you control.
Whenever a permanent you control becomes the target of a spell or ability an opponent controls, you may draw a card. */
	check_legend_rule(player, card, event);

	mdfc_front(player, card, event);

	store_attackers(player, card, event, DAT_TRACK, 1-player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		int effect = 0;
		for (--amt; amt >= 0; --amt){
			if (in_play(current_turn, attackers[amt]) && planeswalker_its_attacking(current_turn, attackers[amt]) > -1 ){
				effect = 1;
				break;
			}
		}
		if( effect ){
			test_definition_t test;
			default_test_definition(&test, TARGET_TYPE_PLANESWALKER);
			new_manipulate_all(player, card, player, &test, ACT_ADD_COUNTERS(COUNTER_LOYALTY, 1));
		}
	}

	if( any_becomes_target(player, card, event, player, -1, TYPE_PERMANENT, -1, TYPE_ANY, 1-player, RESOLVE_TRIGGER_AI(player)) && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		draw_cards(player, 1);
	}

	return 0;
}
int lukka_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( instance->damage_target_player > -1 ){
		haste(instance->damage_target_player, instance->damage_target_card, event);
	}

	if( current_turn == instance->damage_target_player && upkeep_trigger(player, card, event) ){
		if( ! check_state(instance->damage_target_player, instance->damage_target_card, STATE_OUBLIETTED) )
			kill_card(instance->damage_target_player, instance->damage_target_card, KILL_EXILE);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_lukka_wayward_bonder(int player, int card, event_t event){
/* CARD_ID_LUKKA_WAYWARD_BONDER	22732
Lukka, Wayward Bonder	|4|R|R	(modal back)
Legendary Planeswalker - Lukka (5)
+1: You may discard a card. If you do, draw a card. If a creature card was discarded this way, draw two cards instead.
-2: Return target creature card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of your next upkeep.
-7: You get an emblem with "Whenever a creature enters the battlefield under your control, it deals damage equal to its power to any target." */

	check_legend_rule(player, card, event);
	mdfc_back(player, card, event);

	if (IS_GAA_EVENT(event)){
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");

		int can_reanimate = ! graveyard_has_shroud(player) && new_special_count_grave(player, &this_test);

		enum {
			CHOICE_DISCARD_DRAW = 1,
			CHOICE_REANIMATE,
			CHOICE_EMBLEM
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Discard & draw", 1, 10, 1,
						"Reanimate target creature", can_reanimate, 20, -2,
						"Emblem", 1, 5, -7
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_REANIMATE ){
					int result = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_CMC, &this_test, 1, &instance->targets[0]);
					if( result == -1 ){
						spell_fizzled = 1;
						return 0;
					}
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_DISCARD_DRAW ){
				test_definition_t this_test2;
				new_default_test_definition(&this_test2, TYPE_ANY, "Select a card to discard.");
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test2);
				if( selected == -1 )
					return 0;
				int ctd = 1 + is_what(player, selected, TYPE_CREATURE);
				new_discard_card(player, selected, DISC_CAUSED, player);
				draw_cards(player, ctd);
			}
			else if( choice == CHOICE_REANIMATE ){
					int selected = validate_target_from_grave_source(player, card, player, 0);
					if( selected != -1 ){
						int zombo = reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
						if( zombo > -1 )
							create_targetted_legacy_effect(player, card, &lukka_legacy, player, zombo);
					}
			}
			else if( choice == CHOICE_EMBLEM ){
					generate_token_by_id(player, card, CARD_ID_LUKKA_WAYWARD_BONDER_EMBLEM);
			}
		}
	}
	return planeswalker(player, card, event, 5);
}

/* CARD_ID_MOLDERING_KAROK	22733 == 0x200415c card_child_of_night
Moldering Karok	|2|B|G
Creature - Zombie Crocodile 3/3
Trample, lifelink */

int card_mortality_spear(int player, int card, event_t event){
/* CARD_ID_MORTALITY_SPEAR	22734
Mortality Spear	|2|B|G
Instant
This spell costs |2 less to cast if you gained life this turn.
Destroy target nonland permanent. */

	if( event == EVENT_MODIFY_COST ){
		if( get_trap_condition(player, TRAP_LIFE_GAINED) )
			COST_COLORLESS-=2;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_NONLAND_PERMANENT", 1, NULL);
}

int card_multiple_choice(int player, int card, event_t event){
/* CARD_ID_MULTIPLE_CHOICE	22735
Multiple Choice	|X|U
Sorcery
If X is 1, scry 1, then draw a card.
If X is 2, you may choose a player. They return a creature they control to its owner's hand.
If X is 3, create a 4/4 |Sblue and |Sred Elemental creature token.
If X is 4 or more, do all of the above. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int mode = instance->info_slot;
		CLAMP(mode, 0, 4);
		if( mode == 4 )
			mode = 7;
		else if( mode == 3 )
			mode++;
		if( (mode & (1<<0)) ){
			scry(player, 1);
			draw_cards(player, 1);
		}
		if( mode & (1<<1) ){
			target_definition_t td;
			default_target_definition(player, card, &td, 0);
			td.zone = TARGET_ZONE_PLAYERS;
			td.illegal_abilities = 0;
			if( new_pick_target(&td, "Select a player", 0, GS_LITERAL_PROMPT) ){
				target_definition_t td2;
				default_target_definition(player, card, &td2, TYPE_CREATURE);
				td2.allowed_controller = instance->targets[0].player;
				td2.who_chooses = instance->targets[0].player;
				td2.allow_cancel = 0;
				td2.illegal_abilities = 0;
				if( can_target(&td2) && new_pick_target(&td2, "Select a creature you control.", 1, GS_LITERAL_PROMPT) )
					action_on_target(player, card, 1, ACT_BOUNCE);

			}
		}
		if( mode & (1<<2) ){
			make_elemental(player, card, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
}

int card_necroblossom_snarl(int player, int card, event_t event){
/* CARD_ID_NECROBLOSSOM_SNARL	22736
Necroblossom Snarl	""
Land
As ~ enters the battlefield, you may reveal |Ha Swamp or |H2Forest card from your hand. If you don't, ~ enters the battlefield tapped.
|T: Add |B or |G. */
	soi_need_subtype_land(player, card, event, SUBTYPE_SWAMP, SUBTYPE_FOREST);
	return plain_mana_producer(player, card, event);
}

int card_necrotic_fumes(int player, int card, event_t event){
/* CARD_ID_NECROTIC_FUMES	22737
Necrotic Fumes	|1|B|B
Sorcery - Lesson
As an additional cost to cast this spell, exile a creature you control.
Exile target creature or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller = player;
	td2.illegal_abilities = 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST  ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
			return can_target(&td2);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		new_pick_target(&td2, "Select a creature you control", 0, 1 | GS_LITERAL_PROMPT);
		if( spell_fizzled == 1 )
			return 0;
		int tep = instance->targets[0].player;
		int tec = instance->targets[0].card;
		instance->number_of_targets = 0;
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
		if( spell_fizzled == 1 )
			return 0;
		kill_card(tep, tec, KILL_EXILE);
	}


	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_target0(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

/* CARD_ID_NEEDLETHORN_DRAKE	22738 == 0x2005bdd card_deadly_recluse
Needlethorn Drake	|G|U
Creature - Drake 1/1
Flying, deathtouch */

/* CARD_ID_NOVICE_DISSECTOR	22739
Novice Dissector	|3|B
Creature - Troll Warlock 3/3
|1, Sacrifice another creature: Put a +1/+1 counter on target creature. Activate only as a sorcery. */

/* CARD_ID_OGGYAR_BATTLE_SEER	22740
Oggyar Battle-Seer	|3|U|R
Creature - Ogre Shaman 3/4
Haste
|T: Scry 1. */

int card_oriq_loremage(int player, int card, event_t event){
/* CARD_ID_ORIQ_LOREMAGE	22741
Oriq Loremage	|2|B|B
Creature - Human Warlock 3/3
|T: Search your library for a card, put it into your graveyard, then shuffle. If it's an instant or sorcery card, put a +1/+1 counter on ~. */
	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE )
		ai_modifier += 48;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put into your graveyard.");
		int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_GOOD_TO_PUT_IN_GRAVE, &this_test);
		if( result > -1 && is_what(player, result, TYPE_SPELL) )
			add_1_1_counter(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_overgrown_arch(int player, int card, event_t event){
/* CARD_ID_OVERGROWN_ARCH	22742
Overgrown Arch	|1|G
Creature - Plant Wall 0/4
Defender
|T: You gain 1 life.
|2, Sacrifice ~: Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL) )
			return 1;
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = {0};
		abils[1] = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		abils[2] = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
				"Gain 1 life", abils[1], 30,
				"Learn", abils[2], (life[player] >= 6 ? 48-(hand_count[player]*8) : 5));
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				if( current_turn == 1-player && current_phase >= PHASE_AFTER_BLOCKING )
					ai_modifier += 48;
			}
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				ai_modifier += (life[player] >= 6 ? 48-(hand_count[player]*8) : -50);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 )
			gain_life(player, 1);
		if( choice == 2 )
			learn(player, card);
	}

	return 0;
}

int card_owlin_shieldmage(int player, int card, event_t event){
	/* CARD_ID_OWLIN_SHIELDMAGE	22743
Owlin Shieldmage	|3|W|B
Creature - Bird Warlock 3/3
Flying
Ward-Pay 3 life. (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays 3 life.) */
	ward_life(player, card, event, 3);
	return 0;
}

int card_pest_summoning(int player, int card, event_t event){
/* CARD_ID_PEST_SUMMONING	22744
Pest Summoning	|1|BG|BG
Sorcery - Lesson
Create two 1/1 |Sblack and |Sgreen Pest creature tokens with "When this creature dies, you gain 1 life." */
	if( event == EVENT_RESOLVE_SPELL ){
		make_pest(player, card, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_pestilent_cauldron(int player, int card, event_t event){
/* CARD_ID_PESTILENT_CAULDRON	22745
Pestilent Cauldron	|2|B	(modal front)
Artifact
|T, Discard a card: Create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life."
|1, |T: Each opponent mills cards equal to the amount of life you gained this turn.
|4, |T: Exile four target cards from a single graveyard. Draw a card. */

	mdfc_front(player, card, event);

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	int can_exile_4_cards = ((! graveyard_has_shroud(player) && count_graveyard(player) >= 4) ? 1<<0 : 0);
	can_exile_4_cards |= ((! graveyard_has_shroud(1-player) && count_graveyard(1-player) >= 4) ? 1<<1 : 0);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL) )
			return can_exile_4_cards ? 1 : 0;
	}

	if( event == EVENT_ACTIVATE ){
		int abils[4] = {0};
		abils[1] = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
		abils[2] = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
		abils[3] = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
		if( ! can_exile_4_cards )
			abils[3] = 0;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
								"Create a Pest", 						abils[1], 20,
								"Mill",	abils[2], get_trap_condition(player, TRAP_LIFE_GAINED) * 8,
								"Exile and draw",	abils[2], (can_exile_4_cards & (1<<1)) ? 30 : 5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				ai_modifier += (count_subtype(1-player, TYPE_CREATURE, -1) * 8);
			}
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				ai_modifier += (get_trap_condition(player, TRAP_LIFE_GAINED) * 8);
			}
		}
		if( choice == 3 ){
			select_multiple_cards_from_either_graveyard(player, card, SFG_CANNOT_CANCEL, AI_MIN_VALUE, AI_MAX_VALUE, NULL, 4, &instance->targets[1]);
			if( spell_fizzled == 1 )
				return 0;
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
			if( spell_fizzled != 1 )
				ai_modifier += 24;

		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 )
			make_pest(player, card, 1);
		if( choice == 2 ){
			mill(1-player, get_trap_condition(player, TRAP_LIFE_GAINED));
		}
		if( choice == 3 ){
			int exiled = 0;
			int i;
			for(i=1; i<=4; i++){
				int p = instance->targets[i].player>>16;
				int selected = validate_target_from_grave_source(player, card, p, i);
				if( selected != -1 ){
					rfg_card_from_grave(p, selected);
					exiled++;
				}
			}
			if( exiled )
				draw_cards(player, 1);
		}
	}

	return 0;
}
int card_restorative_burst(int player, int card, event_t event){
/* CARD_ID_RESTORATIVE_BURST	22746
Restorative Burst	|3|G|G	(modal back)
Sorcery
Return up to two target creature, land, and/or planeswalker cards from your graveyard to your hand. Each player gains 4 life. Exile ~. */

	mdfc_back(player, card, event);
	if( ! IS_CASTING(player, card, event) )
		return 0;

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER|TYPE_LAND, "Select a creature, land, and/or planeswalker card.");

	if( event == EVENT_RESOLVE_SPELL){
		int i, num_validated = 0;
		for (i = 0; i < 2; ++i){
			int selected = validate_target_from_grave(player, card, player, i);
			if (selected != -1){
				from_grave_to_hand(player, selected, TUTOR_HAND);
				++num_validated;
			}
		}
		if( num_validated ){
			gain_life(player, 4);
			gain_life(1-player, 4);
		}
		kill_card(player, card, KILL_EXILE);
	}
	return generic_spell(player, card, event, GS_GRAVE_RECYCLER | GS_OPTIONAL_TARGET, NULL, NULL, 2, &this_test);
}

/* CARD_ID_PIGMENT_STORM	22747
Pigment Storm	|3|R|R
Sorcery
~ deals 5 damage to target creature. Excess damage is dealt to that creature's controller instead. */

/* CARD_ID_PILGRIM_OF_THE_AGES	22748
Pilgrim of the Ages	|2|W
Creature - Spirit 2/1
When ~ enters the battlefield, you may search your library for a basic |H2Plains card, reveal it, put it into your hand, then shuffle.
|6: Return ~ from your graveyard to your hand. */

/* CARD_ID_PILLARDROP_RESCUER	22749
Pillardrop Rescuer	|4|W
Creature - Spirit Cleric 2/2
Flying
When ~ enters the battlefield, return target creature card with mana value 3 or less from your graveyard to your hand. */

/* CARD_ID_PILLARDROP_WARDEN	22750
Pillardrop Warden	|3|R
Creature - Spirit Dwarf 1/5
Reach
|2, |T, Sacrifice ~: Return target instant or sorcery card from your graveyard to your hand. Activate only as a sorcery. */

int card_plargg_dean_of_chaos(int player, int card, event_t event){
/* CARD_ID_PLARGG_DEAN_OF_CHAOS	22751
Plargg, Dean of Chaos	|1|R	(modal front)
Legendary Creature - Orc Shaman 2/2
|T, Discard a card: Draw a card.
|4|R, |T: Reveal cards from the top of your library until you reveal a nonlegendary, nonland card with mana value 3 or less. You may cast that card without paying its mana cost.
	Put all revealed cards not cast this way on the bottom of your library in a random order. */

	check_legend_rule(player, card, event);

	mdfc_front(player, card, event);

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL) )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XR(4, 1), 0, NULL, NULL) )
			return 1;
	}

	if( event == EVENT_ACTIVATE ){
		int abils[3] = 	{	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XR(4, 1), 0, NULL, NULL)
						};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
				"Discard & Draw", abils[1], 20,
				"Reveal cards", abils[2], count_deck(player));
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				if( (current_turn == 1-player && current_phase >= PHASE_AFTER_BLOCKING) )
					ai_modifier += (56-(hand_count[player]*8));
			}
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XR(4, 1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				ai_modifier += count_deck(player);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->mode;
		if( choice == 1 ){
			draw_a_card(player);
		}
		if( choice == 2 ){
			test_definition_t test;
			default_test_definition(&test, TYPE_LAND);
			test.type_flag = DOESNT_MATCH;
			test.subtype = SUBTYPE_LEGEND;
			test.subtype_flag = DOESNT_MATCH;
			test.cmc = 4;
			test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			int result = reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_RETURN_REVEALED_CARDS);
			if( ! result )
				return 0;
			int iid = deck_ptr[player][result-1];
			if( iid != -1 && new_make_test(player, iid, -1, &test) ){
				char buffer[100];
				scnprintf(buffer, 100, " Play %s\n Decline", cards_ptr[cards_data[iid].id]->name);
				int choice2 = do_dialog(player, player, card, -1, -1, buffer, 0);
				if( choice2 == 0 ){
					play_card_in_deck_for_free(player, player, result-1);
					result--;
				}
			}
			put_top_x_on_bottom_in_random_order(player, result);
		}
	}

	return 0;
}
int card_augusta_dean_of_order(int player, int card, event_t event){
/* CARD_ID_AUGUSTA_DEAN_OF_ORDER	22752
Augusta, Dean of Order	|2|W	(modal back)
Legendary Creature - Human Cleric 1/3
Other tapped creatures you control get +1/+0.
Other untapped creatures you control get +0/+1.
Whenever you attack, untap each creature you control, then tap any number of creatures you control. */

	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	if( ! in_play(player, card) && is_humiliated(player, card, AL_STATIC) )
		return 0;

	if( ! affect_me(player, card) && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
		switch( event ){
				case EVENT_POWER:
					if( is_tapped(affected_card_controller, affected_card) )
						event_result++;
					break;
				case EVENT_TOUGHNESS:
					if( ! is_tapped(affected_card_controller, affected_card) )
						event_result++;
					break;
				default:
					break;
		}
	}

	store_attackers(player, card, event, 0, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &test, ACT_UNTAP);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_abilities = 0;
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 3;

		card_instance_t *instance = get_card_instance(player, card);

		int marked[151];
		int mc = 0;
		while( can_target(&td) ){
				if( new_pick_target(&td, "Select a creature to tap.", 0, GS_LITERAL_PROMPT) ){
					marked[mc] = instance->targets[0].card;
					state_untargettable(player, marked[mc], 1);
					mc++;
				}
				else
					break;
		}
		int i;
		for(i=mc-1; i>-1; i--){
			state_untargettable(player, marked[i], 0);
			if( cancel != 1 ) 
				tap_card(player, marked[i]);
		}
	}

	return 0;
}

int card_plumb_the_forbidden(int player, int card, event_t event){
/* CARD_ID_PLUMB_THE_FORBIDDEN	22753
Plumb the Forbidden	|1|B
Instant
As an additional cost to cast this spell, you may sacrifice one or more creatures. When you do, copy this spell for each creature sacrificed this way.
You draw a card and you lose 1 life */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( is_token(player, card) )
			return 0;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		test.qty = 151;
		int sac = new_sacrifice(player, card, player, SAC_DONE | SAC_AS_COST | SAC_OPTIONAL, &test);
		if( cancel != 1 && sac > 0 )
			get_card_instance(player, card)->ext->times_replicate_paid = sac;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
		lose_life(player, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_poets_quill(int player, int card, event_t event){
/* CARD_ID_POETS_QUILL	22754
Poet's Quill	|1|B
Artifact - Equipment
When ~ enters the battlefield, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.)
Equipped creature gets +1/+1 and has lifelink.
Equip |1|B */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		learn(player, card);
	}

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, KEYWORD_0, SP_KEYWORD_LIFELINK);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	int ec = 0;
	SET_BYTE0(ec) = 1;
	SET_BYTE1(ec) = COLOR_BLACK;
	SET_BYTE2(ec) = 1;
	return basic_equipment(player, card, event, ec);
}

int card_pop_quiz(int player, int card, event_t event){
/* CARD_ID_POP_QUIZ	22755
Pop Quiz	|2|U
Instant
Draw a card.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
		learn(player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_practical_research(int player, int card, event_t event){
/* CARD_ID_PRACTICAL_RESEARCH	22756
Practical Research	|3|U|R
Instant
Draw four cards. Then discard two cards unless you discard an instant or sorcery card. */
	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 4);

		test_definition_t test;
		new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery card to discard");
		test.zone = TARGET_ZONE_HAND;
		int selected = -1;
		if( check_battlefield_for_special_card(player, card, player, 0, &test) ){
			selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
		}
		if( selected != -1 ){
			discard_card(player, selected);
		}
		else{
			multidiscard(player, 2, 0);
		}

		kill_card(player, card, KILL_SACRIFICE);
	}

	return basic_spell(player, card, event);
}

int card_prismari_apprentice(int player, int card, event_t event){
/* CARD_ID_PRISMARI_APPRENTICE	22757
Prismari Apprentice	|U|R
Creature - Human Shaman 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ can't be blocked this turn. If that spell has mana value 5 or greater, put a +1/+1 counter on ~. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_0, SP_KEYWORD_UNBLOCKABLE);
		if( get_cmc(trigger_cause_controller, trigger_cause) >= 5 )
			add_1_1_counter(player, card, player, card);
	}

	return 0;
}

/* CARD_ID_PRISMARI_CAMPUS	22758
Prismari Campus	"" == CARD_ID_LOREHOLD_CAMPUS
Land
~ enters the battlefield tapped.
|T: Add |U or |R.
|4, |T: Scry 1. */

int card_prismari_command(int player, int card, event_t event){
/* CARD_ID_PRISMARI_COMMAND	22759
Prismari Command	|1|U|R
Instant
Choose two -
* ~ deals 2 damage to any target.
* Target player draws two cards, then discards two cards.
* Target player creates a Treasure token.
* Destroy target artifact. */
	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

		target_definition_t td2;
		default_target_definition(player, card, &td2, 0);
		td2.zone = TARGET_ZONE_PLAYERS;
		td2.preferred_controller = player;

		target_definition_t td3;
		default_target_definition(player, card, &td3, TYPE_ARTIFACT);

		card_instance_t* instance = get_card_instance(player, card);

		if (event == EVENT_CAN_CAST ){
			int result = 0;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
				result++;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) )
				result+= 2;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
				result++;
			if( result >= 2 ){
				return basic_spell(player, card, event);
			}
			else
				return 0;
		}


		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_DAMAGE = 1,
			CHOICE_DRAW_DISCARD = 2,
			CHOICE_TREASURE = 3,
			CHOICE_KILL_ARTIFACT = 4,
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5] = {0,0,0,0,0};
		int priority[5] = {1,1,1,1,1};

		if (!(!IS_AI(player) || event == EVENT_RESOLVE_SPELL)){
			priority[CHOICE_DAMAGE] = 30;
			priority[CHOICE_DRAW_DISCARD] = 40;
			priority[CHOICE_TREASURE] = 10;
			priority[CHOICE_KILL_ARTIFACT] = 20;
		}
		if (event != EVENT_RESOLVE_SPELL){
			abils[CHOICE_DAMAGE] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL) ;
			abils[CHOICE_DRAW_DISCARD] = abils[CHOICE_TREASURE] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td2, NULL, 1, NULL);
			abils[CHOICE_KILL_ARTIFACT] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL);
		}

		choices[0] = DIALOG(player, card, event,
							DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM, DLG_MODE,
							"2 damage to any target",	abils[CHOICE_DAMAGE], 			priority[CHOICE_DAMAGE],
							"Draw 2 & discard 2",		abils[CHOICE_DRAW_DISCARD], 	priority[CHOICE_DRAW_DISCARD],
							"Create a Treasure",		abils[CHOICE_TREASURE], 		priority[CHOICE_TREASURE],
							"Destroy target artifact",	abils[CHOICE_KILL_ARTIFACT],	priority[CHOICE_KILL_ARTIFACT]);

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice, tgt = 0;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_DAMAGE:
						if ( ! new_pick_target(&td, "Select a target to damage", tgt, 1|GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_DRAW_DISCARD:
					case CHOICE_TREASURE:
						if ( ! new_pick_target(&td2,
								choices[choice] == CHOICE_DRAW_DISCARD ?
								"Select target player to draw & discard." :
								"Select target player to create a treasure.",
								tgt, 1|GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_KILL_ARTIFACT:
						if ( ! new_pick_target(&td3, "TARGET_ARTIFACT", tgt, 1) ){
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
			int choice, tgt;
				for (choice = tgt = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							++tgt;
							break;

						case CHOICE_DAMAGE:
							if( validate_target(player, card, &td, tgt) ){
								damage_creature(instance->targets[tgt].player, instance->targets[tgt].card, 2, player, card);
							}
							++tgt;
							break;

						case CHOICE_DRAW_DISCARD:
							if( validate_target(player, card, &td2, tgt) ){
								draw_cards(instance->targets[tgt].player, 2);
								new_multidiscard(instance->targets[tgt].player, 2, DISC_CAUSED, player);
							}
							++tgt;
							break;

						case CHOICE_TREASURE:
							if( validate_target(player, card, &td2, tgt) ){
								token_generation_t token;
								default_token_definition(player, card, CARD_ID_TREASURE, &token);
								token.t_player = instance->targets[tgt].player;
								generate_token(&token);
							}
							++tgt;
							break;

						case CHOICE_KILL_ARTIFACT:
							if( validate_target(player, card, &td3, tgt) ){
								action_on_target(player, card, tgt, ACT_KILL_DESTROY);
							}
							break;
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_prismari_pledgemage(int player, int card, event_t event){
/* CARD_ID_PRISMARI_PLEDGEMAGE	22760
Prismari Pledgemage	|UR|UR
Creature - Orc Wizard 3/3
Defender
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ can attack this turn as though it didn't have defender. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		create_targetted_legacy_effect(player, card, &effect_defender_can_attack_until_eot, player, card);
	}

	return hybrid(player, card, event);
}

int card_professor_onyx(int player, int card, event_t event){
/* CARD_ID_PROFESSOR_ONYX	22761
Professor Onyx	|4|B|B
Legendary Planeswalker - Liliana (5)
Magecraft - Whenever you cast or copy an instant or sorcery spell, each opponent loses 2 life and you gain 2 life.
+1: You lose 1 life. Look at the top three cards of your library. Put one of them into your hand and the rest into your graveyard.
-3: Each opponent sacrifices a creature with the greatest power among creatures that player controls.
-8: Each opponent may discard a card. If they don't, they lose 3 life. Repeat this process six more times. */
	check_legend_rule(player, card, event);

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		lose_life(1-player, 2);
		gain_life(player, 2);
	}

	if (IS_GAA_EVENT(event)){

		enum {
			CHOICE_REVEAL3 = 1,
			CHOICE_OPP_SAC,
			CHOICE_DISC_OR_LOSE3
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Lose 1 life and reval 3 cards", 1, life[player] > 6 ? 10 : 5, 1,
						"Opp. sac the biggest creature", 1, 20, -3,
						"Opp. discards or loses life", 1, 50, -8
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}
		else if(event == EVENT_RESOLVE_ACTIVATION){
			if( choice == CHOICE_REVEAL3 ){
				lose_life(player, 1);
				test_definition_t test3;
				new_default_test_definition(&test3, TYPE_ANY, "Select a card to add to your hand.");
				reveal_top_cards_of_library_and_choose(player, card, player, 3, 1, TUTOR_HAND, 0, TUTOR_GRAVE, 0, &test3);
			}
			else if( choice == CHOICE_OPP_SAC ){
				player_sacrifices_the_creature_with_highest_power(player, card, 1-player);
			}
			else if( choice == CHOICE_DISC_OR_LOSE3 ){
				int ltl = 21;
				int i;
				for(i=0; (i<7 && hand_count[1-player]); i++){
					int old_cancel = cancel;
					cancel = 0;
					discard(1-player, DISC_CAUSED | DISC_OPTIONAL, player);
					if( cancel == 1 ){
						cancel = old_cancel;
						break;
					}
					else{
						ltl -= 3;
					}
					cancel = old_cancel;
				}
				lose_life(1-player, ltl);
			}
		}
	}
	return planeswalker(player, card, event, 5);
}

int card_professor_of_symbology(int player, int card, event_t event){
/* CARD_ID_PROFESSOR_OF_SYMBOLOGY	22762
Professor of Symbology	|1|W
Creature - Kor Cleric 2/1
When ~ enters the battlefield, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		learn(player, card);
	}

	return 0;
}

int card_professor_of_zoomancy(int player, int card, event_t event){
/* CARD_ID_PROFESSOR_OF_ZOOMANCY	22763
Professor of Zoomancy	|3|G
Creature - Bear Druid 4/3
When ~ enters the battlefield, create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life." */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		make_pest(player, card, 1);
	}

	return 0;
}

/* CARD_ID_PROFESSORS_WARNING	22764
Professor's Warning	|B
Instant
Choose one -
* Put a +1/+1 counter on target creature.
* Target creature gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_PROMISING_DUSKMAGE	22765
Promising Duskmage	|2|B
Creature - Human Warlock 2/3
When ~ dies, if it had a +1/+1 counter on it, draw a card. */

int card_quandrix_apprentice(int player, int card, event_t event){
/* CARD_ID_QUANDRIX_APPRENTICE	22766
Quandrix Apprentice	|G|U
Creature - Human Wizard 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, look at the top three cards of your library. You may reveal a land card from among them and put that card into your hand.
	Put the rest on the bottom of your library in any order. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_LAND, "Select a land card to reveal.");
		reveal_top_cards_of_library_and_choose(player, card, player, 3, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK, 0, &test3);
	}

	return 0;
}

/* CARD_ID_QUANDRIX_CAMPUS	22767
Quandrix Campus	"" == CARD_ID_LOREHOLD_CAMPUS
Land
~ enters the battlefield tapped.
|T: Add |G or |U.
|4, |T: Scry 1. */

int card_quandrix_command(int player, int card, event_t event){
/* CARD_ID_QUANDRIX_COMMAND	22768
Quandrix Command	|1|G|U
Instant
Choose two -
* Return target creature or planeswalker to its owner's hand.
* Counter target artifact or enchantment spell.
* Put two +1/+1 counters on target creature.
* Target player shuffles up to three target cards from their graveyard into their library. */

	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

		target_definition_t td2;
		counterspell_target_definition(player, card, &td2, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

		target_definition_t td3;
		default_target_definition(player, card, &td3, TYPE_CREATURE);
		td3.preferred_controller = player;

		target_definition_t td4;
		default_target_definition(player, card, &td4, 0);
		td4.zone = TARGET_ZONE_PLAYERS;
		td4.preferred_controller = player;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select target card.");

		card_instance_t* instance = get_card_instance(player, card);

		if (event == EVENT_CAN_CAST ){
			int result = 0;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
				SET_BYTE0(result)++;
			if( counterspell(player, card, event, &td2, 0) )
				SET_BYTE1(result)++;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
				SET_BYTE0(result)++;
			if( generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 3, &test) )
				SET_BYTE0(result)++;
			if( BYTE0(result) > 1 || (BYTE1(result) && BYTE0(result)) ){
				if( BYTE1(result) )
					return 99;
				else
					return 1;
			}
			else
				return 0;
		}


		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_BOUNCE = 1,
			CHOICE_COUNTERSPELL = 2,
			CHOICE_P1_P1_COUNTERS = 3,
			CHOICE_RECYCLE = 4
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5] = {0,0,0,0,0};
		int priority[5] = {1,1,1,1,1};

		if (!(!IS_AI(player) || event == EVENT_RESOLVE_SPELL)){
			priority[CHOICE_BOUNCE] = 10;
			priority[CHOICE_COUNTERSPELL] = abils[CHOICE_COUNTERSPELL] ? 1000000 : 1;	// If this is being cast in the interrupt window, the AI's got to pick this.
			priority[CHOICE_P1_P1_COUNTERS] = 20;
			priority[CHOICE_RECYCLE] = count_graveyard(player)*2;
		}
		if (event != EVENT_RESOLVE_SPELL){
			abils[CHOICE_BOUNCE] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL) ;
			abils[CHOICE_COUNTERSPELL] = counterspell(player, card, EVENT_CAN_CAST, &td2, 0);
			abils[CHOICE_P1_P1_COUNTERS] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL);
			abils[CHOICE_RECYCLE] = generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 3, &test);
		}

		choices[0] = DIALOG(player, card, event,
							DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM, DLG_MODE,
							"Bounce target creature or planeswalker",			abils[CHOICE_BOUNCE], 			priority[CHOICE_BOUNCE],
							"Counter target artifact or enchantment spell",		abils[CHOICE_COUNTERSPELL], 	priority[CHOICE_COUNTERSPELL],
							"Target creature gets 2 +1/+1 counters",			abils[CHOICE_P1_P1_COUNTERS], 	priority[CHOICE_P1_P1_COUNTERS],
							"Recycle 3 target cards",							abils[CHOICE_RECYCLE], 			priority[CHOICE_RECYCLE]);

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice, tgt = 0;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_BOUNCE:
						if ( ! new_pick_target(&td, "Select target creature or planeswalker to bounce.", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_COUNTERSPELL:
						counterspell(player, card, event, &td2, tgt);
						++tgt;
						break;

					case CHOICE_P1_P1_COUNTERS:
					{
						if ( ! new_pick_target(&td, "Select target creature to get +1/+1 counters", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;
					}

					case CHOICE_RECYCLE:
					{
						select_multiple_cards_from_either_graveyard(player, card, SFG_NO_SPELL_FIZZLED, AI_MAX_VALUE, AI_MAX_VALUE, &test, 3, &instance->targets[tgt+1]);
						break;
					}

					case CHOICE_INVALID_TARGET:
						spell_fizzled = 1;
						break;
				}
			}
		}

		if (event == EVENT_RESOLVE_SPELL){
			int choice, tgt = 0, selected, i, recycled = 0;
				for (choice = tgt = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							++tgt;
							break;

						case CHOICE_BOUNCE:
							if( validate_target(player, card, &td, tgt) ){
								action_on_target(player, card, tgt, ACT_BOUNCE);
							}
							++tgt;
							break;

						case CHOICE_COUNTERSPELL:
							counterspell(player, card, event, &td2, tgt);
							++tgt;
							break;

						case CHOICE_P1_P1_COUNTERS:
							if( validate_target(player, card, &td3, tgt) ){
								action_on_target(player, card, tgt, ACT_ADD_COUNTERS(COUNTER_P1_P1, 2));
							}
							tgt++;
							break;

						case CHOICE_RECYCLE:
						{
							for(i=tgt+1; i<(tgt+4); i++){
								if( instance->targets[i].player == -1 )
									break;
								selected = validate_target_from_grave_source(player, card, instance->targets[i].player>>16, i);
								if( selected != -1 ){
									int iid = get_grave(instance->targets[tgt].player)[selected];
									int card_added = add_card_to_hand(instance->targets[tgt].player, iid);
									put_on_top_of_deck(instance->targets[tgt].player, card_added);
									recycled++;
								}
							}
							if( recycled )
								shuffle(instance->targets[tgt].player);
							break;
						}
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

static int is_basic_forest_or_island(int iid, intptr_t unused2, int player, int card){
	int sub1 = get_hacked_subtype(player, card, SUBTYPE_FOREST);
	int sub2 = get_hacked_subtype(player, card, SUBTYPE_ISLAND);
	if( ! has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_BASIC) )
		return 0;
	if( has_subtype_by_id(player, cards_data[iid].id, sub1) || has_subtype_by_id(player, cards_data[iid].id, sub2))
		return 1;
	return 0;
}
int card_quandrix_cultivator(int player, int card, event_t event){
/* CARD_ID_QUANDRIX_CULTIVATOR	22769
Quandrix Cultivator	|1|G|GU|U
Creature - Turtle Druid 3/4
When ~ enters the battlefield, you may search your library for a basic |H2Forest or |H2Island card, put it onto the battlefield, then shuffle. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		char buffer[100];
		int pos = scnprintf(buffer, 100, "%s", get_hacked_land_text(player, card, "Select a %s ", SUBTYPE_FOREST));
		scnprintf(buffer+pos, 100-pos, "%s", get_hacked_land_text(player, card, "or %s card.", SUBTYPE_ISLAND));
		test_definition_t test3;
		new_default_test_definition(&test3, TYPE_ANY, buffer);
		test3.special_selection_function = &is_basic_forest_or_island;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &test3);
	}

	return hybrid(player, card, event);
}

int card_quandrix_pledgemage(int player, int card, event_t event){
/* CARD_ID_QUANDRIX_PLEDGEMAGE	22770
Quandrix Pledgemage	|1|GU|GU
Creature - Merfolk Druid 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, put a +1/+1 counter on ~. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	return hybrid(player, card, event);
}

int card_quintorius_field_historian(int player, int card, event_t event){
/* CARD_ID_QUINTORIUS_FIELD_HISTORIAN	22771
Quintorius, Field Historian	|3|R|W
Legendary Creature - Elephant Cleric 2/4
Spirits you control get +1/+0.
Whenever one or more cards leave your graveyard, create a 3/2 |Sred and |Swhite Spirit creature token. */

	check_legend_rule(player, card, event);

	boost_creature_type(player, card, event, SUBTYPE_SPIRIT, 1, 0, KEYWORD_0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player && get_card_instance(player, card)->info_slot != 66 ){
		make_spirit_strixhaven(player, card, 1);
		get_card_instance(player, card)->info_slot = 66;
	}

	if( event == EVENT_STATIC_EFFECTS && get_card_instance(player, card)->info_slot == 66)
		get_card_instance(player, card)->info_slot = 0;

	return 0;
}

int card_radiant_scrollwielder(int player, int card, event_t event){
/* CARD_ID_RADIANT_SCROLLWIELDER	22772
Radiant Scrollwielder	|2|R|W
Creature - Dwarf Cleric 2/4
Instant and sorcery spells you control have lifelink.
At the beginning of your upkeep, exile an instant or sorcery card at random from your graveyard. You may cast it this turn.
	If a spell cast this way would be put into your graveyard, exile it instead. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int found[151];
		int fc = 0;
		const int *grave = get_grave(player);
		int i = 0;
		while( grave[i] != -1 ){
			if( is_what(-1, grave[i], TYPE_SPELL) ){
				found[fc] = i;
				fc++;
			}
			i++;
		}
		if( ! fc )
			return 0;
		int stp = internal_rand(fc);
		int csvid = cards_data[grave[found[stp]]].id;
		rfg_card_from_grave(player, found[stp]);
		create_may_play_card_from_exile_effect(player, card, player, csvid, MPCFE_UNTIL_EOT | MPCFE_EXILE_ON_RESOLUTION);
	}

	return 0;
}

/* CARD_ID_RECKLESS_AMPLIMANCER	22773
Reckless Amplimancer	|1|G
Creature - Elf Druid 2/2
|4|G: Double ~'s power and toughness until end of turn. */

int card_reconstruct_history(int player, int card, event_t event){
/* CARD_ID_RECONSTRUCT_HISTORY	22774
Reconstruct History	|2|R|W
Sorcery
Return up to one target artifact card, up to one target enchantment card, up to one target instant card, up to one target sorcery card,
and up to one target planeswalker card from your graveyard to your hand.
Exile ~. */

	if( event == EVENT_CAN_CAST )
		return basic_spell(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		DECL_INST();
		clear_info(inst, CARD_ID_RECONSTRUCT_HISTORY);
		test_definition_t test;
		int types[5] = {TYPE_ARTIFACT, TYPE_ENCHANTMENT, TYPE_INSTANT, TYPE_SORCERY, TARGET_TYPE_PLANESWALKER};
		int i;
		for(i=0; i<5; i++){
			default_test_definition(&test, types[i]);
			if( new_special_count_grave(player, &test) ){
				char msg[100];
				int pos = inst_info(inst, CARD_ID_RECONSTRUCT_HISTORY).data2;
				sprintf(test.message, "Select target %s card.", type_text(msg, 100, test.type, 0));
				int result = select_target_from_grave_source(player, card, player, SFG_0, AI_MAX_VALUE, &test, pos);
				if( result > -1 ){
					inst->targets[pos].card = turn_card_in_grave_face_down(player, inst->targets[pos].player);
					increment_data2(inst, CARD_ID_RECONSTRUCT_HISTORY);
				}
			}
		}
		for(i=0;i<inst_info(inst, CARD_ID_RECONSTRUCT_HISTORY).data2;i++){
			turn_card_in_grave_face_up(player, inst->targets[i].player, inst->targets[i].card);
			inst->targets[i].card = graveyard_source[player][inst->targets[i].player];
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		DECL_INST();
		int i;
		for (i = 0; i < inst_info(inst, CARD_ID_RECONSTRUCT_HISTORY).data2; ++i){
			int selected = validate_target_from_grave_source(player, card, player, i);
			if (selected != -1){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
		kill_card(player, card, KILL_EXILE);
  }

	return 0;
}

int card_reduce_to_memory(int player, int card, event_t event){
/* CARD_ID_REDUCE_TO_MEMORY	22775
Reduce to Memory	|1|W|W
Sorcery - Lesson
Exile target nonland permanent. Its controller creates a 3/2 |Sred and |Swhite Spirit creature token. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SPIRIT, &token);
			token.pow = 3;
			token.tou = 2;
			token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_RED;
			token.t_player = instance->targets[0].player;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_NONLAND_PERMANENT", 1, NULL);
}

/* CARD_ID_REFLECTIVE_GOLEM	22776
Reflective Golem	|3
Artifact Creature - Golem 2/3
Whenever you cast an instant or sorcery spell that targets only ~, you may pay |2. If you do, copy that spell. You may choose new targets for the copy. */

/* CARD_ID_REJECT	22777
Reject	|1|U
Instant
Counter target creature or planeswalker spell unless its controller pays |3. If that spell is countered this way, exile it instead of putting it into its owner's graveyard. */

/* CARD_ID_RELIC_SLOTH	22778
Relic Sloth	|3|R|W
Creature - Beast 4/4
Vigilance
Menace (This creature can't be blocked except by two or more creatures.) */

static void exile_and_give_elemental(int player, int card, int t_player, int t_card){
	kill_card(t_player, t_card, KILL_EXILE);
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
	token.pow = token.tou = 4;
	token.color_forced = COLOR_TEST_BLUE | COLOR_TEST_RED;
	token.t_player = t_player;
	generate_token(&token);
}
int card_resculpt(int player, int card, event_t event){
/* CARD_ID_RESCULPT	22779
Resculpt	|1|U
Instant
Exile target artifact or creature. Its controller creates a 4/4 |Sblue and |Sred Elemental creature token. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			exile_and_give_elemental(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact or creature.", 1, NULL);
}

int card_retriever_phoenix(int player, int card, event_t event){
/* CARD_ID_RETRIEVER_PHOENIX	22780
Retriever Phoenix	|3|R
Creature - Phoenix 2/2
Flying, haste
When ~ enters the battlefield, if you cast it, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.)
As long as ~ is in your graveyard, if you would learn, you may instead return ~ to the battlefield. */

	haste(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( ! check_special_flags(player, card, SF_NOT_CAST) )
			learn(player, card);
	}

	return 0;
}

/* CARD_ID_RETURNED_PASTCALLER	22781
Returned Pastcaller	|3|R|RW|W
Creature - Spirit Cleric 4/2
Flying
When ~ enters the battlefield, return target Spirit, instant, or sorcery card from your graveyard to your hand. */

int card_rip_apart(int player, int card, event_t event){
/* CARD_ID_RIP_APART	22782
Rip Apart	|R|W
Sorcery
Choose one -
* ~ deals 3 damage to target creature or planeswalker.
* Destroy target artifact or enchantment. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_DAMAGE = 1,
		CHOICE_ARTIFACT_ENCHANTMENT,
	};

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td1, NULL, 1, NULL) )
			return 1;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL);
	}

	if(	event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
								"Damage target creature or planeswalker", can_target(&td1), 5,
								"Destroy target artifact or enchantment", can_target(&td2), 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_DAMAGE )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
			if( choice == CHOICE_ARTIFACT_ENCHANTMENT )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "DISENCHANT", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;

		if( choice == CHOICE_DAMAGE && valid_target(&td1) )
			damage_target0(player, card, 3);
		if( choice == CHOICE_ARTIFACT_ENCHANTMENT && valid_target(&td2) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_RISE_OF_EXTUS	22783
Rise of Extus	|4|WB|WB
Sorcery
Exile target creature. Exile up to one target instant or sorcery card from a graveyard.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

int card_rootha_mercurial_artist(int player, int card, event_t event){
/* CARD_ID_ROOTHA_MERCURIAL_ARTIST	22784
Rootha, Mercurial Artist	|1|U|R
Legendary Creature - Orc Shaman 1/4
|2, Return ~ to its owner's hand: Copy target instant or sorcery spell you control. You may choose new targets for the copy. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SPELL);
	td.allowed_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( counterspell_validate(player, card, &td, 0) ){
			copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
		}
	}
	return generic_activated_ability(player, card, event, GAA_BOUNCE_ME | GAA_SPELL_ON_STACK, MANACOST_X(2), 0, &td, NULL);
}

int card_rowan_scholar_of_sparks(int player, int card, event_t event){
/* CARD_ID_ROWAN_SCHOLAR_OF_SPARKS	22785
Rowan, Scholar of Sparks	|2|R	(modal front)
Legendary Planeswalker - Rowan (2)
Instant and sorcery spells you cast cost |1 less to cast.
+1: ~ deals 1 damage to each opponent. If you've drawn three or more cards this turn, she deals 3 damage to each opponent instead.
-4: You get an emblem with "Whenever you cast an instant or sorcery spell, you may pay |2. If you do, copy that spell. You may choose new targets for the copy." */

	mdfc_front(player, card, event);
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_SPELL) )
			COST_COLORLESS--;
	}

	if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance(player, card);

		enum {
			CHOICE_DAMAGE = 1,
			CHOICE_EMBLEM,
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Damage opponent", 1, 10, 1,
						"Emblem", 1, 50, -4);

		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_DAMAGE ){
				int dmg = cards_drawn_this_turn[player] >= 3 ? 3 : 1;
				damage_player(1-player, dmg, player, card);
			}
			else if( CHOICE_EMBLEM ){
					generate_token_by_id(player, card, CARD_ID_ROWAN_SCHOLAR_OF_SPARKS_EMBLEM);
			}
		}
	}
	return planeswalker(player, card, event, 2);
}
int card_will_scholar_of_frost(int player, int card, event_t event){
/* CARD_ID_WILL_SCHOLAR_OF_FROST	22786
Will, Scholar of Frost	|4|U	(modal back)
Legendary Planeswalker - Will (4)
Instant and sorcery spells you cast cost |1 less to cast.
+1: Up to one target creature has base power and toughness 0/2 until your next turn.
-3: Draw two cards.
-7: Exile up to five target permanents. For each permanent exiled this way, its controller creates a 4/4 |Sblue and |Sred Elemental creature token. */

	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_SPELL) )
			COST_COLORLESS--;
	}

	if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 3;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_PERMANENT);

		enum {
				CHOICE_WEAKEN = 1,
				CHOICE_DRAW,
				CHOICE_EXILE
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Target creature is 0/2", can_target(&td), 10, 1,
						"Draw 2 cards", 1, 20, -3,
						"Exile 5 permanents", 1, 50, -7
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_WEAKEN ){
					new_pick_target(&td, "TARGET_CREATURE", 0, 1 );
				}
				if( choice == CHOICE_EXILE ){
					int i;
					for(i=0; i<5; i++){
						if( new_pick_target(&td2, "TARGET_PERMANENT", i, 0) ){
							state_untargettable(instance->targets[i].player, instance->targets[i].card, 1);
						}
					}
					for(i=0; i<instance->number_of_targets; i++){
						state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
					}
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_WEAKEN ){
				if( validate_target(player, card, &td, 0) ){
					set_pt_and_abilities_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 2, 0, 0, SET_PT_CULL_OTHERS_FROM_SAME_SOURCE);
				}
			}
			else if( choice == CHOICE_DRAW ){
					draw_cards(player, 2);
			}
			else if( CHOICE_EXILE ){
					int valid[5] = {0, 0, 0, 0, 0};
					int i;
					for(i=0; i<instance->number_of_targets; i++){
						if( validate_target(player, card, &td2, i) ){
							valid[i] = 1;
						}
					}
					for(i=0; i<instance->number_of_targets; i++){
						if( valid[i] ){ 
							token_generation_t token;
							default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
							token.pow = token.tou = 4;
							token.color_forced = COLOR_TEST_BLUE | COLOR_TEST_RED;
							token.t_player = instance->targets[i].player;
							generate_token(&token);
						}
						if( validate_target(player, card, &td2, i) ){
							kill_card(instance->targets[i].player, instance->targets[i].card, KILL_EXILE);
						}
					}
			}
		}
	}
	return planeswalker(player, card, event, 4);
}
int card_rowan_scholar_of_sparks_emblem(int player, int card, event_t event){
/* CARD_ID_ROWAN_SCHOLAR_OF_SPARKS_EMBLEM	22787
Rowan, Scholar of Sparks Emblem	""
Emblem - Rowan
Whenever you cast an instant or sorcery spell, you may pay |2. If you do, copy that spell. You may choose new targets for the copy. */
	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		if( ! has_mana(player, COLOR_COLORLESS, 2) )
			return 0;
		charge_mana(player, COLOR_COLORLESS, 2);
		if( spell_fizzled != 1 )
			copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
	}

	return 0;
}

int rushed_rebirth_legacy(int player, int card, event_t event){

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		DECL_INST();

		int p = inst->damage_target_player;
		int c = inst->damage_target_card;

		if( affect_me(p, c) && !check_for_death_trigger_removal(p, c)){
			card_instance_t *affected = get_card_instance(p, c);
			if( affected->kill_code > 0 && affected->kill_code < KILL_EXILE){
				inst->targets[11].player = 66;
				// Unattach
				inst->targets[0].player = inst->damage_target_player;
				inst->targets[0].card = inst->damage_target_card;
				inst->targets[1].player = get_cmc(inst->damage_target_player, inst->damage_target_card);
				inst->targets[11].player = 1+(is_what(inst->damage_target_player, inst->damage_target_card, TYPE_CREATURE) ? card_counts[player][CCOUNTS_TEYSA_KARLOV] : 0);
				inst->damage_target_player = -1;
				inst->damage_target_card = -1;
			}
		}
	}

	int result;
	if( (result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY)) ){
		int num = result;
		DECL_INST();
		int mv = inst->targets[1].player;
		char buffer[100];
		scnprintf(buffer, 100, "Select a creature card with mana value %d or less.", mv-1);
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, buffer);
		test.cmc = mv;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		while(num){
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &test);
			num--;
		}

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_rushed_rebirth(int player, int card, event_t event){
/* CARD_ID_RUSHED_REBIRTH	22788
Rushed Rebirth	|B|G
Instant
Choose target creature. When that creature dies this turn, search your library for a creature card with lesser mana value, put it onto the battlefield tapped, then shuffle. */

	if (event == EVENT_CHECK_PUMP )
	{
		card_instance_t* instance = in_hand(player, card);
		if (!instance)
			return 0;

		if (!has_mana_to_cast_iid(player, EVENT_CAN_CAST, instance->internal_card_id))
			return 0;

		pumpable_toughness[player] +=  99; // Not really, but we must force the AI to cast it at the appropriate time.

	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			create_targetted_legacy_effect(player, card, &rushed_rebirth_legacy, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

/* CARD_ID_SCURRID_COLONY	22789
Scurrid Colony	|1|G
Creature - Squirrel 2/2
Reach
~ gets +2/+2 as long as you control eight or more lands. */

int card_secret_rendezvous(int player, int card, event_t event){
/* CARD_ID_SECRET_RENDEZVOUS	22790
Secret Rendezvous	|1|W|W
Sorcery
You and target opponent each draw three cards. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		if( valid_target(&td) ){
			draw_cards(player, 3);
			draw_cards(1-player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, NULL, NULL, 1, NULL);
}

int card_sedgemoor_witch(int player, int card, event_t event){
/* CARD_ID_SEDGEMOOR_WITCH	22791
Sedgemoor Witch	|2|B
Creature - Human Warlock 3/2
Menace
Ward-Pay 3 life. (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays 3 life.)
Magecraft - Whenever you cast or copy an instant or sorcery spell, create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life." */
	ward_life(player, card, event, 3);
	menace(player, card, event);

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		make_pest(player, card, 1);
	}

	return 0;
}

int card_selfless_glyphweaver(int player, int card, event_t event){
/* CARD_ID_SELFLESS_GLYPHWEAVER	22792
Selfless Glyphweaver	|2|W	(modal front)
Creature - Human Cleric 2/3
Exile ~: Creatures you control gain indestructible until end of turn. */
	mdfc_front(player, card, event);

	if (event == EVENT_RESOLVE_ACTIVATION)
		pump_creatures_until_eot_no_repeat(player, card, player, 0, KEYWORD_0, SP_KEYWORD_INDESTRUCTIBLE, NULL);

	return generic_activated_ability(player, card, event, GAA_RFG_ME, MANACOST0, 0, NULL, NULL);
}
int card_deadly_vanity(int player, int card, event_t event){
/* CARD_ID_DEADLY_VANITY	22793
Deadly Vanity	|5|B|B|B	(modal back)
Sorcery
Choose a creature or planeswalker, then destroy all other creatures and planeswalkers. */

	mdfc_back(player, card, event);
	if( event == EVENT_RESOLVE_SPELL){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		td.illegal_abilities = 0;
		td.preferred_controller = player;
		td.allow_cancel = 0;

		DECL_INST();
		int chosen = 0;

		if( can_target(&td) ){
			new_pick_target(&td, "Select a creature or planeswalker.", 0, GS_LITERAL_PROMPT);
			chosen = 1;
			inst->number_of_targets = 0;
		}
		APNAP(p, {
					int c;
					for(c=0;c<active_cards_count[p];c++)
						if( is_what(p, c, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER) && (!chosen || !(p == inst->targets[0].player && c == inst->targets[0].card)) )
							kill_card(p, c, KILL_DESTROY);
		};);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_semesters_end(int player, int card, event_t event){
/* CARD_ID_SEMESTERS_END	22794
Semester's End	|3|W
Instant
Exile any number of target creatures and/or planeswalkers you control. At the beginning of the next end step, return each of them to the battlefield under its owner's control.
	Each of them enters the battlefield with an additional +1/+1 counter on it if it's a creature and an additional loyalty counter on it if it's a planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.allowed_controller = td.preferred_controller = player;
	td.allow_cancel = 3;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				remove_until_eot(player, card, instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	//Max 10 targets or they will overlap with the reserved spots in the targeting array.
	return generic_spell(player, card, event, GS_OPTIONAL_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker you control.", 10, NULL);
}

int card_serpentine_curve(int player, int card, event_t event){
/* CARD_ID_SERPENTINE_CURVE	22795
Serpentine Curve	|3|U
Sorcery
Create a 0/0 |Sgreen and |Sblue Fractal creature token. Put X +1/+1 counters on it, where X is one plus the total number of instant and sorcery cards you own in exile and in your graveyard. */

	if( event == EVENT_RESOLVE_SPELL ){
		int count = 1 + count_graveyard_by_type(player, TYPE_SPELL) + count_rfg_by_type(player, TYPE_SPELL);
		make_fractal(player, card, 1, count);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);

}

static int shadewing_laureate_effect(int player, int card, event_t event){

	//In case something is copying Pawn of Ulamog and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SHADEWING_LAUREATE ){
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
			if( kill_code && check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) ){
				if( instance->damage_target_player > -1 ){
					int p = instance->damage_target_player;
					int c = instance->damage_target_card;
					if( affect_me(p, c) ){
						instance->damage_target_player = instance->damage_target_card = -1;
						remove_status(player, card, STATUS_INVISIBLE_FX);
						return 0;
					}
				}
				count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allow_cancel = 0;
		card_instance_t *instance = get_card_instance(player, card);
		int num = MAX(0, BYTE0(result));
		for (; num > 0 && can_target(&td); --num){	// so things triggering on losing or gaining life see multiple instances
			if( new_pick_target(&td, "TARGET_CREATURE", 1, 0) )
				add_1_1_counter(player, card, instance->targets[1].player, instance->targets[1].card);
			instance->number_of_targets = 0;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_shadewing_laureate(int player, int card, event_t event){
/* CARD_ID_SHADEWING_LAUREATE	22796
Shadewing Laureate	|W|WB|B
Creature - Human Warlock 2/2
Flying
Whenever another creature you control with flying dies, put a +1/+1 counter on target creature you control. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == shadewing_laureate_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &shadewing_laureate_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) ){
		count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;
			td.allow_cancel = 0;
			card_instance_t *instance = get_card_instance(player, card);
			int num = MAX(0, BYTE0(result));
			for (; num > 0 && can_target(&td); --num){	// so things triggering on losing or gaining life see multiple instances
				if( new_pick_target(&td, "TARGET_CREATURE", 0 , 0) )
					add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
				instance->number_of_targets = 0;
			}
		}
	}

	return hybrid(player, card, event);
}

static int player_is_valid_target(int player, int card, int t_player){	// copied from targets.c::opponent_is_valid_target()

  card_instance_t* instance = get_card_instance(player, card);

  target_definition_t td;
  default_target_definition(player, card, &td, 0);
  td.zone = TARGET_ZONE_PLAYERS;
  td.preferred_controller = t_player;
  td.allow_cancel = 0;

  target_t old_t0 = instance->targets[0];	// struct copy
  int old_num_tgt = instance->number_of_targets;

  instance->targets[0].player = t_player;
  instance->targets[0].card = -1;
  instance->number_of_targets = 1;

  int rval = would_valid_target(&td);

  instance->targets[0] = old_t0;	// struct copy
  instance->number_of_targets = old_num_tgt;

  return rval;
}
int card_shadrix_silverquill(int player, int card, event_t event){
/* CARD_ID_SHADRIX_SILVERQUILL	22797
Shadrix Silverquill	|3|W|B
Legendary Creature - Elder Dragon 2/5
Flying, double strike
At the beginning of combat on your turn, you may choose two. Each mode must target a different player.
* Target player creates a 2/1 |Swhite and |Sblack Inkling creature token with flying.
* Target player draws a card and loses 1 life.
* Target player puts a +1/+1 counter on each creature they control. */

	check_legend_rule(player, card, event);

	if (beginning_of_combat(player, card, event, player))
	{
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		if( ! would_validate_arbitrary_target(&td, player, -1) && ! would_validate_arbitrary_target(&td, 1-player, -1) )
			return 0;

		int abils[4] = {-1, -1, -1, -1};
		APNAP(p,{
					int priorities[4] = {0};
					if( p == player ){
						priorities[1] = 10;
						priorities[2] = life[player] > 6 ? 30 : 5;
						priorities[3] = count_subtype(player, TYPE_CREATURE, -1)*10;
					}
					else{
						priorities[1] = -10;
						priorities[2] = 10*(2-(life[1-player]));
						priorities[3] = -5*(count_subtype(player, TYPE_CREATURE, -1));
					}
					char buffer1[100];
					scnprintf(buffer1, 100, "%s get token", p == player ? "You" : "Opponent");
					char buffer2[100];
					scnprintf(buffer2, 100, "%s draw and lose 1 life", p == player ? "You" : "Opponent");
					char buffer3[100];
					scnprintf(buffer3, 100, "%s get counters", p == player ? "You" : "Opponent");
					
					int choice = DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL,
										buffer1, abils[1] == -1 ? player_is_valid_target(player, card, p) : 0, priorities[1],
										buffer2, abils[2] == -1 ? player_is_valid_target(player, card, p) : 0, priorities[2],
										buffer3, abils[3] == -1 ? player_is_valid_target(player, card, p) : 0, priorities[3]);
					abils[choice] = p;
				}
		;);

		int i;
		for(i=1; i<4; i++){
			if( abils[i] > -1 ){
				if( i == 1 ){
					token_generation_t token;
					default_token_definition(player, card, CARD_ID_INKLING, &token);
					token.pow = 2;
					token.tou = 1;
					token.key_plus = KEYWORD_FLYING;
					token.color_forced = COLOR_TEST_BLACK | COLOR_TEST_WHITE;
					token.t_player = abils[i];
					generate_token(&token);
				}
				if( i == 2 ){
					draw_cards(abils[i], 1);
					lose_life(abils[i], 1);
				}
				if( i == 3 ){
					manipulate_type(player, card, abils[i], TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
				}
			}
		}
	}

	return 0;
}

int card_shaile_dean_of_radiance(int player, int card, event_t event){
/* CARD_ID_SHAILE_DEAN_OF_RADIANCE	22798
Shaile, Dean of Radiance	|1|W	(modal front)
Legendary Creature - Bird Cleric 1/1
Flying, vigilance
|T: Put a +1/+1 counter on each creature that entered the battlefield under your control this turn. */
	mdfc_front(player, card, event);

	check_legend_rule(player, card, event);

	vigilance(player, card, event);

	if( event == EVENT_ACTIVATE ){
		int p = player, c;
		for(c=active_cards_count[p]-1; c>-1; c--){
			if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && check_special_flags(p, c, SF_JUST_CAME_INTO_PLAY) ){
				ai_modifier += 10;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int p = player, c;
		for(c=active_cards_count[p]-1; c>-1; c--){
			if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && check_special_flags(p, c, SF_JUST_CAME_INTO_PLAY) ){
				add_1_1_counter(player, card, p, c);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}
static int embrose_dean_of_shadow_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_EMBROSE_DEAN_OF_SHADOW ){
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
				if( count_1_1_counters(affected_card_controller, affected_card) )
					count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = MAX(0, BYTE0(result));
		draw_cards(player, num);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_embrose_dean_of_shadow(int player, int card, event_t event){
/* CARD_ID_EMBROSE_DEAN_OF_SHADOW	22799
Embrose, Dean of Shadow	|2|B|B	(modal back)
Legendary Creature - Human Warlock 4/4
|T: Put a +1/+1 counter on another target creature, then ~ deals 2 damage to that creature.
Whenever a creature you control with a +1/+1 counter on it dies, draw a card. */
	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == embrose_dean_of_shadow_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &embrose_dean_of_shadow_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && count_1_1_counters(affected_card_controller, affected_card)){
		count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			draw_cards(player, amount);
		}
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = ANYBODY;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
		if( spell_fizzled == 1 )
			return 0;
		int tgt = 1+get_toughness(instance->targets[0].player, instance->targets[0].card)-get_card_instance(instance->targets[0].player, instance->targets[0].card)->damage_on_card;
		if( instance->targets[0].player == player )
			ai_modifier += (tgt <= 2 ? -48 : 48);
		else
			ai_modifier += (tgt <= 2 ? 48 : -48);
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			damage_target0(player, card, 2);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_shineshadow_snarl(int player, int card, event_t event){
/* CARD_ID_SHINESHADOW_SNARL	22800
Shineshadow Snarl	""
Land
As ~ enters the battlefield, you may reveal |Ha Plains or |H2Swamp card from your hand. If you don't, ~ enters the battlefield tapped.
|T: Add |W or |B. */
	soi_need_subtype_land(player, card, event, SUBTYPE_PLAINS, SUBTYPE_SWAMP);
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_SHOW_OF_CONFIDENCE	22801
Show of Confidence	|1|W
Instant
When you cast this spell, copy it for each other instant and sorcery spell you've cast this turn. You may choose new targets for the copies.
Put a +1/+1 counter on target creature. It gains vigilance until end of turn. */

int card_silverquill_apprentice(int player, int card, event_t event){
/* CARD_ID_SILVERQUILL_APPRENTICE	22802
Silverquill Apprentice	|W|B
Creature - Human Warlock 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, target creature gets +1/+0 until end of turn. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, 1, 0);
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

/* CARD_ID_SILVERQUILL_CAMPUS	22803
Silverquill Campus	"" == CARD_ID_LOREHOLD_CAMPUS
Land
~ enters the battlefield tapped.
|T: Add |W or |B.
|4, |T: Scry 1. */

int card_silverquill_command(int player, int card, event_t event){
/* CARD_ID_SILVERQUILL_COMMAND	22804
Silverquill Command	|2|W|B
Sorcery
Choose two -
* Target creature gets +3/+3 and gains flying until end of turn.
* Return target creature card with mana value 2 or less from your graveyard to the battlefield.
* Target player draws a card and loses 1 life.
* Target opponent sacrifices a creature. */

	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card with MV 2 or less.");
		test.cmc = 3;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		target_definition_t td3;
		default_target_definition(player, card, &td3, 0);
		td3.zone = TARGET_ZONE_PLAYERS;

		card_instance_t* instance = get_card_instance(player, card);

		if (event == EVENT_CAN_CAST ){
			int result = 0;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
				result++;
			if( generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test) )
				result++;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
				result++;
			if( would_validate_arbitrary_target(&td3, 1-player, -1) )
				result++;
			if( result >= 2 )
				return 1;
			else
				return 0;
		}


		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_PUMP = 1,
			CHOICE_REANIMATE = 2,
			CHOICE_DRAW1_LOSE1 = 3,
			CHOICE_OPP_SAC = 4
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5] = {0,0,0,0,0};
		int priority[5] = {1,1,1,1,1};

		if (!(!IS_AI(player) || event == EVENT_RESOLVE_SPELL)){
			priority[CHOICE_PUMP] = 10;
			priority[CHOICE_REANIMATE] = 20;
			priority[CHOICE_DRAW1_LOSE1] = life[player] >= 6 ? 40 : 5;
			priority[CHOICE_OPP_SAC] = count_subtype(1-player, TYPE_CREATURE, -1) ? 30 : 1;
		}
		if( event != EVENT_RESOLVE_SPELL ){
			abils[CHOICE_PUMP] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL) ;
			abils[CHOICE_REANIMATE] = generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test) ;
			abils[CHOICE_DRAW1_LOSE1] = generic_spell(player, card, EVENT_CAN_CAST,GS_CAN_TARGET, &td3, NULL, 1, NULL);
			abils[CHOICE_OPP_SAC] = would_validate_arbitrary_target(&td3, 1-player, -1);
		}
		choices[0] = DIALOG(player, card, event,
							DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM, DLG_MODE,
							"Pump a creature",				abils[CHOICE_PUMP], 	priority[CHOICE_PUMP],
							"Reanimate",					abils[CHOICE_REANIMATE], 	priority[CHOICE_REANIMATE],
							"Draw & lose 1 life",			abils[CHOICE_DRAW1_LOSE1], 	priority[CHOICE_DRAW1_LOSE1],
							"Opponent sacrifices",			abils[CHOICE_OPP_SAC], 	priority[CHOICE_OPP_SAC]);
		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice, tgt = 0;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_PUMP:
						if ( ! new_pick_target(&td, "Select target creature to get +3/+3 and flying.", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_REANIMATE:
						select_target_from_grave_source(player, card, player, SFG_0, AI_MAX_CMC, &test, tgt);
						if( spell_fizzled == 1 ){
							return 0;
						}
						tgt++;
						break;

					case CHOICE_DRAW1_LOSE1:
					{
						if( ! (life[1-player] == 1 && would_validate_arbitrary_target(&td3, 1-player, -1)) )
							td3.preferred_controller = player;
						if ( ! new_pick_target(&td3, "Select target player to draw a card and lose 1 life.", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						tgt++;
						break;
					}

					case CHOICE_OPP_SAC:
						instance->targets[tgt].player = 1-player;
						instance->targets[tgt].card = -1;
						instance->number_of_targets++;
						++tgt;
						break;

					case CHOICE_INVALID_TARGET:
						spell_fizzled = 1;
						break;
				}
			}
		}

		if (event == EVENT_RESOLVE_SPELL){
			int choice, tgt = 0, selected;
				for (choice = tgt = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							++tgt;
							break;

						case CHOICE_PUMP:
							if( validate_target(player, card, &td, tgt) ){
								pump_ability_until_eot(player, card, instance->targets[tgt].player, instance->targets[tgt].card, 3, 3, KEYWORD_FLYING, SP_KEYWORD_0);
							}
							++tgt;
							break;

						case CHOICE_REANIMATE:
							selected = validate_target_from_grave_source(player, card, player, tgt);
							if( selected != -1 ){
								reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
							}
							++tgt;
							break;

						case CHOICE_DRAW1_LOSE1:
							if( validate_target(player, card, &td3, tgt) ){
								draw_cards(instance->targets[tgt].player, 1);
								lose_life(instance->targets[tgt].player, 1);
							}
							tgt++;
							break;

						case CHOICE_OPP_SAC:
							if( validate_target(player, card, &td3, tgt) ){
								player_sacrifices_a_permanent(player, card, instance->targets[tgt].player, TYPE_CREATURE, SAC_CAUSED);
							}
							break;
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_silverquill_pledgemage(int player, int card, event_t event){
/* CARD_ID_SILVERQUILL_PLEDGEMAGE	22805
Silverquill Pledgemage	|1|WB|WB
Creature - Vampire Cleric 3/1
Magecraft - Whenever you cast or copy an instant or sorcery spell, ~ gains your choice of flying or lifelink until end of turn. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		int choice = do_dialog(player, player, card, -1, -1, " This gains flying\n This gains lifelink", life[player] > 6 && !check_for_ability(player, card, KEYWORD_FLYING) ? 0 : 1);
		int key = (choice == 0 ? KEYWORD_FLYING : 0);
		int s_key = (choice == 1 ? SP_KEYWORD_LIFELINK : 0);
		pump_ability_until_eot_no_repeat_alt(player, card, player, card, key, s_key, choice+1);
	}

	return hybrid(player, card, event);
}

int card_silverquill_silencer(int player, int card, event_t event){
/* CARD_ID_SILVERQUILL_SILENCER	22806
Silverquill Silencer	|W|B
Creature - Human Cleric 3/2
As ~ enters the battlefield, choose a nonland card name.
Whenever an opponent casts a spell with the chosen name, they lose 3 life and you draw a card. */

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card);
		int csvid = -1;

		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a nonland card.");
		test.type_flag = DOESNT_MATCH;
		if( IS_AI(player) ){
			csvid = ai_name_a_random_csvid(player, card, 1-player, 0, &test);
		}
		else{
			csvid = new_card_from_list(player, 3, &test);
		}
		if( csvid > -1 ){
			set_inst_info(instance, CARD_ID_SILVERQUILL_SILENCER, csvid, 0);
			create_card_name_legacy(player, card, csvid);
		}
	}

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.id = inst_info(get_card_instance( player, card), CARD_ID_SILVERQUILL_SILENCER).data;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, &test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		lose_life(1-player, 3);
		draw_a_card(player);
	}

	return 0;
}

/* CARD_ID_SNOW_DAY	22807
Snow Day	|4|U|U
Instant
Tap up to two target creatures. Those creatures don't untap during their controller's next untap step.
Draw two cards, then discard a card. */

int card_solve_the_equation(int player, int card, event_t event){
/* CARD_ID_SOLVE_THE_EQUATION	22808
Solve the Equation	|2|U
Sorcery
Search your library for an instant or sorcery card, reveal it, put it into your hand, then shuffle. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_SOOTHSAYER_ADEPT	22809 == 0x2001bdc card_erratic_visionary
Soothsayer Adept	|1|U
Creature - Merfolk Wizard 1/3
|1|U, |T: Draw a card, then discard a card. */

int card_sparring_regimen(int player, int card, event_t event){
/* CARD_ID_SPARRING_REGIMEN	22810
Sparring Regimen	|2|W
Enchantment
When ~ enters the battlefield, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.)
Whenever you attack, put a +1/+1 counter on target attacking creature and untap it. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		learn(player, card);
	}

	store_attackers(player, card, event, 0, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.required_state = TARGET_STATE_ATTACKING;
		td1.allow_cancel = 0;
		card_instance_t *instance= get_card_instance(player, card);
		if( can_target(&td1) && new_pick_target(&td1, "Select target attacking creature.", 0, GS_LITERAL_PROMPT) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

int card_spectacle_mage(int player, int card, event_t event){
/* CARD_ID_SPECTACLE_MAGE	22811
Spectacle Mage	|1|U|R
Creature - Bird Shaman 2/2
Flying
Instant and sorcery spells you cast with mana value 5 or greater cost |1 less to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && affected_card_controller == player ){
		if( is_what(affected_card_controller, affected_card, TYPE_SPELL) && get_cmc(affected_card_controller, affected_card) >= 5 )
			COST_COLORLESS--;
	}

	return 0;
}

/* CARD_ID_SPECTER_OF_THE_FENS	22812
Specter of the Fens	|3|B
Creature - Specter 2/3
Flying
|5|B: Target opponent loses 2 life and you gain 2 life. */

int card_spell_satchel(int player, int card, event_t event){
/* CARD_ID_SPELL_SATCHEL	22813
Spell Satchel	|2
Artifact
Magecraft - Whenever you cast or copy an instant or sorcery spell, put a book counter on ~.
|T, Remove a book counter from ~: Add |C.
|3, |T, Remove three book counters from ~: Draw a card. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		add_counter(player, card, player, card, COUNTER_BOOK);
	}

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_counters(player, card, COUNTER_BOOK) && mana_producer(player, card, event) )
			return 1;
		if( count_counters(player, card, COUNTER_BOOK) >= 3 && generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL) )
			return 1;
	}

	if(event == EVENT_ACTIVATE ){
		int choice = instance->mode = 0;
		if( ! paying_mana() &&
			count_counters(player, card, COUNTER_BOOK) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL) )
		{
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Draw a card\n Cancel", 1);
		}
		if( choice == 0 ){
			remove_counters(player, card, player, card, COUNTER_BOOK, 1);
			return mana_producer(player, card, event);
		}
		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				remove_counters(player, card, player, card, COUNTER_BOOK, 3);
				instance->mode = 1;
				ai_modifier += (70-(hand_count[player]*10));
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
		draw_a_card(player);
	}

	return 0;
}

/* CARD_ID_SPINED_KAROK	22814 == 0x401000 vanilla
Spined Karok	|2|G
Creature - Crocodile 2/4 */

int card_spirit_summoning(int player, int card, event_t event){
/* CARD_ID_SPIRIT_SUMMONING	22815
Spirit Summoning	|1|RW|RW
Sorcery - Lesson
Create a 3/2 |Sred and |Swhite Spirit creature token. */
	hybrid(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		make_spirit_strixhaven(player, card, 1);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* CARD_ID_SPITEFUL_SQUAD	22816
Spiteful Squad	|2|W|B
Creature - Human Warlock 0/0
Deathtouch
~ enters the battlefield with two +1/+1 counters on it.
When ~ dies, put its counters on target creature you control. */

/* CARD_ID_SPRINGMANE_CERVIN	22817 == 0x20056e7 card_venerable_monk
Springmane Cervin	|2|G
Creature - Elk 3/2
When ~ enters the battlefield, you gain 2 life. */

/* CARD_ID_SQUARE_UP	22818
Square Up	|1|GU
Instant
Target creature has base power and toughness 4/4 until end of turn. */

/* CARD_ID_STAR_PUPIL	22819
Star Pupil	|W
Creature - Human Wizard 0/0
~ enters the battlefield with a +1/+1 counter on it.
When ~ dies, put its counters on target creature you control. */

/* CARD_ID_START_FROM_SCRATCH	22820
Start from Scratch	|2|R
Sorcery - Lesson
Choose one -
* ~ deals 1 damage to any target.
* Destroy target artifact. */

/* CARD_ID_STONEBINDERS_FAMILIAR	22821
Stonebinder's Familiar	|W
Creature - Spirit Dog 1/1
Whenever one or more cards are put into exile during your turn, put a +1/+1 counter on ~. This ability triggers only once each turn. */

int card_stonebound_mentor(int player, int card, event_t event){
/* CARD_ID_STONEBOUND_MENTOR	22822
Stonebound Mentor	|1|R|W
Creature - Spirit Advisor 3/3
Whenever one or more cards leave your graveyard, scry 1. */

	if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player && get_card_instance(player, card)->info_slot != 66 ){
		scry(player, 1);
		get_card_instance(player, card)->info_slot = 66;
	}

	if( event == EVENT_STATIC_EFFECTS && get_card_instance(player, card)->info_slot == 66)
		get_card_instance(player, card)->info_slot = 0;

	return 0;
}

/* CARD_ID_STONERISE_SPIRIT	22823
Stonerise Spirit	|1|W
Creature - Spirit Bird 1/2
Flying
|4, Exile a card from your graveyard: Target creature gains flying until end of turn. */

int card_storm_kiln_artist(int player, int card, event_t event){
/* CARD_ID_STORM_KILN_ARTIST	22824
Storm-Kiln Artist	|3|R
Creature - Dwarf Shaman 2/2
~ gets +1/+0 for each artifact you control.
Magecraft - Whenever you cast or copy an instant or sorcery spell, create a Treasure token. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}

	if( event == EVENT_POWER && affect_me(player, card) )
		event_result += count_permanents_by_type(player, TYPE_ARTIFACT);

	return 0;
}

/* CARD_ID_STRICT_PROCTOR	22825
Strict Proctor	|1|W
Creature - Spirit Cleric 1/3
Flying
Whenever a permanent entering the battlefield causes a triggered ability to trigger, counter that ability unless its controller pays |2. */

int card_strixhaven_stadium(int player, int card, event_t event){
/* CARD_ID_STRIXHAVEN_STADIUM	22826
Strixhaven Stadium	|3
Artifact
|T: Add |C. Put a point counter on ~.
Whenever a creature deals combat damage to you, remove a point counter from ~.
Whenever a creature you control deals combat damage to an opponent, put a point counter on ~. Then if it has ten or more point counters on it, remove them all and that player loses the game. */

	int result = damage_dealt_to_me_arbitrary(ANYBODY, -1, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRACE_DAMAGED_PLAYERS, player, card);
	if( result )
	{
		int times_damaged[2] = { BYTE0(result), BYTE1(result) };
		int p;
		for(p=0; p<2; p++){
			if( times_damaged[p] ){
				if( p == 1-player ){
					add_counters(player, card, player, card, COUNTER_POINT, times_damaged[p]);
					if( count_counters(player, card, COUNTER_POINT) >= 10 )
						lose_the_game(1-player);
				}
				if( p == player ){
					remove_counters(player, card, player, card, COUNTER_POINT, times_damaged[p]);
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		add_counter(player, card, player, card, COUNTER_POINT);
		ai_modifier += 256;
	}

	return mana_producer(player, card, event);
}

/* CARD_ID_STUDY_BREAK	22827
Study Break	|1|W
Instant
Tap up to two target creatures.
Learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.) */

/* CARD_ID_SUDDEN_BREAKTHROUGH	22828
Sudden Breakthrough	|1|R
Instant
Target creature gets +2/+0 and gains first strike until end of turn.
Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

int card_symmetry_sage(int player, int card, event_t event){
/* CARD_ID_SYMMETRY_SAGE	22829
Symmetry Sage	|U
Creature - Human Wizard 0/2
Flying
Magecraft - Whenever you cast or copy an instant or sorcery spell, target creature you control has base power 2 until end of turn. */

	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			set_pt_and_abilities_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, -1, 0, 0, SET_PT_CULL_OTHERS_FROM_SAME_SOURCE);
			if( instance->targets[0].player == player ){
				int pw = get_power(instance->targets[0].player, instance->targets[0].card);
				ai_modifier += (pw >= 2 ? -48 : 48);
			}
			if( instance->targets[0].player == 1-player ){
				int pw = get_power(instance->targets[0].player, instance->targets[0].card);
				ai_modifier += (pw > 2 ? 48 : -48);
			}
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

int card_tanazir_quandrix(int player, int card, event_t event){
/* CARD_ID_TANAZIR_QUANDRIX	22830
Tanazir Quandrix	|3|G|U
Legendary Creature - Elder Dragon 4/4
Flying, trample
When ~ enters the battlefield, double the number of +1/+1 counters on target creature you control.
Whenever ~ attacks, you may have the base power and toughness of other creatures you control become equal to ~'s power and toughness until end of turn. */
	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		card_instance_t *instance = get_card_instance( player, card );
		if( new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			int amount = count_1_1_counters(instance->targets[0].player, instance->targets[0].card);
			if( ! amount )
				ai_modifier -= 96;
			add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, amount);
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int choice = DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
							"Set P/T of your creatures", 1, 10,
							"Decline", 1, 5);
		if( choice == 1 ){
			int marked[151];
			int mc = 0;
			int c;
			for (c = active_cards_count[player]-1; c > -1; c--){
				if (in_play(player, c) && is_what(player, c, TYPE_CREATURE)){
					marked[mc] = c;
					mc++;
				}
			}
			for (c = mc-1; c > -1; c--){
				set_pt_and_abilities_until_eot(player, card, player, marked[c], get_power(player, card), get_toughness(player, card), KEYWORD_0, SP_KEYWORD_0, SET_PT_CULL_OTHERS_FROM_SAME_SOURCE);
			}
		}
	}

	return 0;
}

/* CARD_ID_TANGLETRAP	22831
Tangletrap	|1|G
Instant
Choose one -
* ~ deals 5 damage to target creature with flying.
* Destroy target artifact. */

int card_teach_by_example(int player, int card, event_t event){
/* CARD_ID_TEACH_BY_EXAMPLE	22832
Teach by Example	|UR|UR
Instant
When you cast your next instant or sorcery spell this turn, copy that spell. You may choose new targets for the copy. */

	if( event == EVENT_CAN_CAST )
		return basic_spell(player, card, event);

	if( event == EVENT_RESOLVE_SPELL )
		return card_doublecast(player, card, event);

	return hybrid(player, card, event);
}

/* CARD_ID_TEACHINGS_OF_THE_ARCHAICS	22833
Teachings of the Archaics	|2|U
Sorcery - Lesson
If an opponent has more cards in hand than you, draw two cards. Draw three cards instead if an opponent has at least four more cards in hand than you. */

int card_team_pennant(int player, int card, event_t event){
/* CARD_ID_TEAM_PENNANT	22834
Team Pennant	|1
Artifact - Equipment
Equipped creature gets +1/+1 and has vigilance and trample.
Equip creature token |1
Equip |3 */

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, KEYWORD_TRAMPLE, SP_KEYWORD_VIGILANCE);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td1.extra = target_predicate_extra(target_is_token_too);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(3), 0, &td, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(1), 0, &td1, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL) && can_sorcery_be_played(player, event);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(1), 0, &td1, NULL) && can_sorcery_be_played(player, event);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
							"Normal equip", 	ab1, 1,
							"Token equip", 	ab2, 5);
		if( ! choice ){
			cancel = 1;
			return 0;
		}

		if( choice == 1 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td, "Select target creature you control.");
		}

		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td1, "Select target creature token you control.");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( (instance->mode == 1 && validate_target(player, card, &td, 0)) || (instance->mode == 2 && validate_target(player, card, &td1, 0)) ){
			equip_target_creature(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

/* CARD_ID_TEMPTED_BY_THE_ORIQ	22835
Tempted by the Oriq	|1|U|U|U
Sorcery
For each opponent, gain control of up to one target creature or planeswalker that player controls with mana value 3 or less. */

int card_tend_the_pests(int player, int card, event_t event){
/* CARD_ID_TEND_THE_PESTS	22836
Tend the Pests	|B|G
Instant
As an additional cost to cast this spell, sacrifice a creature.
Create X 1/1 |Sblack and |Sgreen Pest creature tokens with "When this creature dies, you gain 1 life," where X is the sacrificed creature's power. */

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		return card_carrion(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		make_pest(player, card, get_card_instance(player, card)->info_slot);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_tenured_inkcaster(int player, int card, event_t event){
/* CARD_ID_TENURED_INKCASTER	22837
Tenured Inkcaster	|4|B
Creature - Vampire Warlock 2/2
When ~ enters the battlefield, put a +1/+1 counter on target creature.
Whenever a creature you control with a +1/+1 counter on it attacks, each opponent loses 1 life and you gain 1 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card );

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}

		instance->number_of_targets = 0;
	}

	if (event == EVENT_DECLARE_ATTACKERS)
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.power = 0;
		test.power_flag = F5_POWER_1_1_COUNTERS_GREATER_THAN_VALUE;
		store_attackers(player, card, event, 0, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		int amt = get_card_instance(player, card)->info_slot;
		for (--amt; amt >= 0; --amt){
			lose_life(1-player, 1);
			gain_life(player, 1);
		}
	}

  return 0;
}

int card_test_of_talents(int player, int card, event_t event){
/* CARD_ID_TEST_OF_TALENTS	22838
Test of Talents	|1|U
Instant
Counter target instant or sorcery spell. Search its controller's graveyard, hand, and library for any number of cards with the same name as that spell and exile them.
	That player shuffles, then draws a card for each card exiled from their hand this way. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SPELL);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int id = get_id(instance->targets[0].player, instance->targets[0].card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			int result = lobotomy_effect(player, instance->targets[0].player, id, -1, 0);
			draw_cards(player, result);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, &td, NULL, 1, NULL);
}

int card_the_biblioplex(int player, int card, event_t event){
/* CARD_ID_THE_BIBLIOPLEX	22839
The Biblioplex	""
Land
|T: Add |C.
|2, |T: Look at the top card of your library. If it's an instant or sorcery card, you may reveal it and put it into your hand.
	If you don't put the card into your hand, you may put it into your graveyard. Activate only if you have exactly zero or seven cards in hand. */
	card_instance_t *instance = get_card_instance( player, card );

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( (hand_count[player] == 7 || ! hand_count[player]) && generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL) ){
			return 1;
		}
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		int ai_choice = instance->mode = 0;
		if( ! paying_mana() && (hand_count[player] == 7 || ! hand_count[player]) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL) ){
			ai_choice = 1;
		}
		int choice = 0;
		if( ai_choice == 1 ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Look at top card\n Cancel", ai_choice);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		else if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
			if( spell_fizzled == 1)
				remove_state(player, card, STATE_TAPPED);
			else{
				instance->mode = 1;
				ai_modifier += (current_turn != player ? 48 : -48);
			}
		}
		else{
			spell_fizzled = 1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->mode > 0 ){
			int iid = deck_ptr[player][0];
			if( iid == -1)
				return 0;
			int added = 0;
			if( is_what(-1, iid, TYPE_SPELL) ){
				char buffer[100];
				scnprintf(buffer, 100, " %s to hand\n Decline", cards_ptr[cards_data[iid].id]->name);
				int choice = do_dialog(player, player, card, -1, -1, buffer, 0);
				if( choice == 0 ){
					reveal_card_iid(player, card, iid);
					add_card_to_hand(player, iid);
					remove_card_from_deck(player, 0);
					added = 1;
				}
			}
			if( added )
				return 0;
			char buffer[100];
			scnprintf(buffer, 100, " %s to grave\n Leave it on top of deck", cards_ptr[cards_data[iid].id]->name);
			int choice = do_dialog(player, player, card, -1, -1, buffer, internal_rand(50) <= 25 ? 0 : 1);
			if( choice == 0 ){
				mill(player, 1);
			}
		}
		else{
			return mana_producer(player, card, event);
		}
	}

	return 0;
}

/* CARD_ID_THRILLING_DISCOVERY	22840
Thrilling Discovery	|R|W
Sorcery
You gain 2 life. Then you may discard two cards. If you do, draw three cards. */

/* CARD_ID_THUNDEROUS_ORATOR	22841
Thunderous Orator	|1|W
Creature - Kor Wizard 2/2
Vigilance
Whenever ~ attacks, it gains flying until end of turn if you control a creature with flying. The same is true for first strike, double strike, deathtouch, indestructible, lifelink, menace, and trample. */

/* CARD_ID_TOME_SHREDDER	22842
Tome Shredder	|2|R
Creature - Wolf 2/2
Haste
|T, Exile an instant or sorcery card from your graveyard: Put a +1/+1 counter on ~. */

/* CARD_ID_TORRENT_SCULPTOR	22843
Torrent Sculptor	|2|U|U	(modal front)
Creature - Merfolk Wizard 2/2
Ward |2 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |2.)
When ~ enters the battlefield, exile an instant or sorcery card from your graveyard. Put a number of +1/+1 counters on ~ equal to half that card's mana value, rounded up. */

/* CARD_ID_FLAMETHROWER_SONATA	22844
Flamethrower Sonata	|1|R	(modal back)
Sorcery
Discard a card, then draw a card. When you discard an instant or sorcery card this way, ~ deals damage equal to that card's mana value to target creature or planeswalker you don't control. */

/* CARD_ID_TWINSCROLL_SHAMAN	22845 == 0x401000 vanilla
Twinscroll Shaman	|2|R
Creature - Dwarf Shaman 1/2
Double strike */

int card_umbral_juke(int player, int card, event_t event){
/* CARD_ID_UMBRAL_JUKE	22846
Umbral Juke	|2|B
Instant
Choose one -
* Target player sacrifices a creature or planeswalker.
* Create a 2/1 |Swhite and |Sblack Inkling creature token with flying. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->mode = 0;
			int abilities[2] = {can_target(&td), 1};
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
								"Target player sac a creature or a planeswalker", abilities[0], 10,
								"Create a 2/1 Inkling", abilities[1], 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->mode & 1 ){
			new_pick_target(&td, "TARGET_PLAYER", 0, 1);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( instance->mode & 1 ){
			if( validate_target(player, card, &td, 0) ){
				player_sacrifices_a_permanent(player, card, instance->targets[0].player, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, SAC_CAUSED);
			}
		}
		if( instance->mode & 2 ){
			make_inkling(player, card, 1, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* CARD_ID_UNWILLING_INGREDIENT	22847
Unwilling Ingredient	|B
Creature - Frog 1/1
Menace (This creature can't be blocked except by two or more creatures.)
|2|B, Exile ~ from your graveyard: You draw a card and you lose 1 life. */

int uvilda_legacy(int player, int card, event_t event){

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY )
		remove_counter(player, card, player, card, COUNTER_HONE);

	if( event == EVENT_STATIC_EFFECTS && ! count_counters(player, card, COUNTER_HONE) ){
		int iid = get_card_instance(player, card)->targets[1].player;
		if( iid == -1 )
			return 0;
		int csvid = cards_data[iid].id;
		if( ! check_rfg(player, csvid) || ! can_legally_play_iid(player, iid) ){
			kill_card(player, card, KILL_EXILE);
			return 0;
		}
		if( charge_mana_from_id_with_cost_mod(player, card, event, csvid, -4) )
			play_card_in_exile_for_free(player, player, csvid);
	}

	return 0;
}
int card_uvilda_dean_of_perfection(int player, int card, event_t event){
/* CARD_ID_UVILDA_DEAN_OF_PERFECTION	22848
Uvilda, Dean of Perfection	|2|U	(modal front)
Legendary Creature - Djinn Wizard 2/2
|T: You may exile an instant or sorcery card from your hand and put three hone counters on it. It gains "At the beginning of your upkeep, if this card is exiled, remove a hone counter from it" and "When the last hone counter is removed from this card, if it's exiled, you may cast it. It costs |4 less to cast this way." */
	mdfc_front(player, card, event);

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery to exile.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_CMC, -1, &test);
		int iid = selected == -1 ? -1 : get_original_internal_card_id(player, selected);
		if( iid == -1 )
			return 0;
		rfg_card_in_hand(player, selected);
		int legacy = create_legacy_effect(player, card, &uvilda_legacy);
		add_counters(player, card, player, legacy, COUNTER_HONE, 3);
		get_card_instance(player, legacy)->targets[1].player = iid;
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}
int card_nassari_dean_of_expression(int player, int card, event_t event){
/* CARD_ID_NASSARI_DEAN_OF_EXPRESSION	22849
Nassari, Dean of Expression	|3|R|R	(modal back)
Legendary Creature - Efreet Shaman 4/4
At the beginning of your upkeep, exile the top card of each opponent's library. Until end of turn, you may cast spells from among those exiled cards,
	and you may spend mana as though it were mana of any color to cast those spells.
Whenever you cast a spell from exile, put a +1/+1 counter on ~. */

	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL | TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT);	// ie. not lands
		exile_top_x_card_you_may_play_them(player, card, 1, &test, 1-player, MPCFE_UNTIL_EOT | MPCFE_FOR_CMC);
	}


	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		if( check_special_flags(trigger_cause_controller, trigger_cause, SF_PLAYED_FROM_EXILE) )
			sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL | TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT, NULL, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	return 0;
}

static int valentin_effect(int player, int card, event_t event){

	//In case something is copying Kalitas and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_KALITAS_TRAITOR_OF_GHET ){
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
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				test.type_flag = F1_NO_TOKEN;
				count_for_gfp_ability_and_store_values(player, card, event, 1-player, 0, &test, GFPC_EXTRA_SKIP_TOKENS, 0);

				if( ! is_token(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) ){
					if( affected_card_controller == 1-player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
						get_card_instance(affected_card_controller, affected_card)->kill_code = KILL_EXILE;
						set_special_flags2(affected_card_controller, affected_card, SF2_WILL_BE_EXILED_IF_PUTTED_IN_GRAVE);
					}
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while( amount ){
				if( has_mana(player, COLOR_COLORLESS, 2) && charge_mana(player, COLOR_COLORLESS, 2) )
					make_pest(player, card, 1);
				else
					break;
				amount--;
		}
	}
	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_valentin_dean_of_the_vein(int player, int card, event_t event){
/* CARD_ID_VALENTIN_DEAN_OF_THE_VEIN	22850
Valentin, Dean of the Vein	|B	(modal front)
Legendary Creature - Vampire Warlock 1/1
Menace, lifelink
If a nontoken creature an opponent controls would die, exile it instead. When you do, you may pay |2. If you do, create a 1/1 |Sblack and |Sgreen Pest creature token with "When this creature dies, you gain 1 life." */
	mdfc_front(player, card, event);

	check_legend_rule(player, card, event);
	menace(player, card, event);
	lifelink(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == valentin_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &valentin_effect, player, card);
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
		count_for_gfp_ability_and_store_values(player, card, event, 1-player, 0, &test, GFPC_EXTRA_SKIP_TOKENS, 0);

		if( ! is_token(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) ){
			if( affected_card_controller == 1-player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
				get_card_instance(affected_card_controller, affected_card)->kill_code = KILL_EXILE;
				set_special_flags2(affected_card_controller, affected_card, SF2_WILL_BE_EXILED_IF_PUTTED_IN_GRAVE);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( get_card_instance(player, card)->kill_code <=0 && result ){
		int amount = BYTE0(result);
		while( amount ){
				if( has_mana(player, COLOR_COLORLESS, 2) && charge_mana(player, COLOR_COLORLESS, 2) )
					make_pest(player, card, 1);
				else
					break;
				amount--;
		}
	}

	return 0;
}
int card_lisette_dean_of_the_root(int player, int card, event_t event){
/* CARD_ID_LISETTE_DEAN_OF_THE_ROOT	22851
Lisette, Dean of the Root	|2|G|G	(modal back)
Legendary Creature - Human Druid 4/4
Whenever you gain life, you may pay |1. If you do, put a +1/+1 counter on each creature you control and those creatures gain trample until end of turn. */

	mdfc_back(player, card, event);
	check_legend_rule(player, card, event);

	if( trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		if( in_play(player, card) ){
			if( has_mana(player, COLOR_COLORLESS, 1) && charge_mana(player, COLOR_COLORLESS, 1) ){
				manipulate_type(player, card, player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
				pump_creatures_until_eot(player, card, player, 0, 0, 0, KEYWORD_TRAMPLE, 0, NULL);
			}
		}
	}

	return 0;
}

static const char* is_monocolored(int who_chooses, int player, int card, int targeting_player, int targeting_card){
	if( count_colors(player, card) == 1 )
		return NULL;
	return "must be monocolored.";
}
int card_vanishing_verse(int player, int card, event_t event){
/* CARD_ID_VANISHING_VERSE	22852
Vanishing Verse	|W|B
Instant
Exile target monocolored permanent. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(is_monocolored);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target monocolored permanent", 1, NULL);
}

int card_velomachus_lorehold(int player, int card, event_t event){
/* CARD_ID_VELOMACHUS_LOREHOLD	22853
Velomachus Lorehold	|5|R|W
Legendary Creature - Elder Dragon 5/5
Flying, vigilance, haste
Whenever ~ attacks, look at the top seven cards of your library. You may cast an instant or sorcery spell with mana value less than or equal to ~'s power from among them without paying its mana cost.
	Put the rest on the bottom of your library in a random order. */

	check_legend_rule(player, card, event);

	special_abilities(player, card, event, SP_KEYWORD_HASTE | SP_KEYWORD_VIGILANCE, player, card);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int pow = get_power(player, card);
		int max = MIN(7, count_deck(player));
		if( ! max )
			return 0;
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);
		test.cmc = pow+1;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		scnprintf(test.message, 100, "Choose an instant or sorcery card with MV %d or less", pow);
		test.create_minideck = max;
		int result = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_VALUE, -1, &test);
		if( result > -1 ){
			play_card_in_deck_for_free(player, player, result);
			max--;
		}
		put_top_x_on_bottom_in_random_order(player, max);
	}

	return 0;
}

int card_venerable_warsinger(int player, int card, event_t event){
/* CARD_ID_VENERABLE_WARSINGER	22854
Venerable Warsinger	|1|R|W
Creature - Spirit Cleric 3/3
Vigilance, trample
Whenever ~ deals combat damage to a player, you may return target creature card with mana value X or less from your graveyard to the battlefield, where X is the amount of damage ~ dealt to that player. */
	vigilance(player, card, event);

	if( damage_dealt_by_me(player, card, event, DDBM_REPORT_DAMAGE_DEALT|DDBM_MUST_DAMAGE_PLAYER|DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_TRIGGER_OPTIONAL) )
	{
		int dmg = get_card_instance( player, card )->targets[16].player;
		get_card_instance( player, card )->targets[16].player = 0;

		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.cmc = dmg+1;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		scnprintf(test.message, 100, "Choose a creature card with MV %d or less", dmg);
		new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MIN_VALUE, &test);
	}

	return 0;
}

int card_verdant_mastery(int player, int card, event_t event){
/* CARD_ID_VERDANT_MASTERY	22855
Verdant Mastery	|5|G
Sorcery
You may pay |3|G rather than pay this spell's mana cost.
Search your library for up to four basic land cards and reveal them. Put one of them onto the battlefield tapped under an opponent's control if the |3|G cost was paid.
	Put two of them onto the battlefield tapped under your control and the rest into your hand. Then shuffle. */
	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XG(3, 1)) ){
			null_casting_cost(player, card);
			get_card_instance(player, card)->mode = 1;
		}
		else
			get_card_instance(player, card)->mode = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->targets[1].player = 0;
		if( get_card_instance(player, card)->mode == 1 && ! is_token(player, card) ){
			int choice = DIALOG(player, card, event,
							DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
							"Pay alternate mana cost", 1, 20,
							"Pay full mana cost", has_mana_to_cast_id(player, event, CARD_ID_VERDANT_MASTERY), 10);
			if( ! choice ){
				spell_fizzled = 1;
			}
			if( choice == 1 ){
				charge_mana_multi(player, MANACOST_XG(3, 1));
			}
			if( choice == 2 ){
				charge_mana_from_id(player, -1, event, CARD_ID_VERDANT_MASTERY);
			}
			if( spell_fizzled )
				return 0;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		int chosen[4] = {-1, -1, -1, -1};

		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.subtype = SUBTYPE_BASIC;
		test.no_shuffle = 1;

		int num_chosen = 0;
		if (ai_is_speculating != 1){
			scnprintf(test.message, 100, "Select four basic land cards: #%d", num_chosen + 1);
		}
		while(num_chosen < 4)
		{
			int pos = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_VALUE, -1, &test);
			if(pos == -1)
				break;
			chosen[num_chosen] = deck_ptr[player][pos];
			remove_card_from_deck(player, pos);
			num_chosen++;
		}

		/* Shuffle library first, since Manalink triggers won't wait until this is done resolving; we don't want any weird sequence
		* of triggers caused by putting cards into the graveyard to have any chance of doing anything with the unshuffled top of
		* the library. */
		shuffle(player);

		if( instance->mode == 1 && num_chosen ){
			test_definition_t test2;
			new_default_test_definition(&test2, TYPE_ANY, "Select a land card to put into play under opponent's control.");
			int selected = select_card_from_zone(player, player, chosen, num_chosen, 1, AI_MAX_VALUE, -1, &test2);
			if( selected > -1 ){
				int card_added = add_card_to_hand(1-player, chosen[selected]);
				add_state(1-player, card_added, STATE_TAPPED);
				if( 1-player == AI )
					add_state(1-player, card_added, STATE_OWNED_BY_OPPONENT);
				else
					remove_state(1-player, card_added, STATE_OWNED_BY_OPPONENT);
				put_into_play(1-player, card_added);
				// Move later choices down
				for (; selected < num_chosen; ++selected)
						chosen[selected] = chosen[selected + 1];
				--num_chosen;
				chosen[num_chosen] = -1;
			}
		}
		new_default_test_definition(&test, TYPE_LAND, "Select a land card to put into play.");
		int i, max = MIN(2, num_chosen);
		for(i=0; i<max; i++){
			int selected = select_card_from_zone(player, player, chosen, num_chosen, 1, AI_MAX_VALUE, -1, &test);
			if( selected > -1 ){
				int card_added = add_card_to_hand(player, chosen[selected]);
				add_state(player, card_added, STATE_TAPPED);
				put_into_play(player, card_added);
				// Move later choices down
				for (; selected < 3; ++selected)
						chosen[selected] = chosen[selected + 1];
				--num_chosen;
				chosen[num_chosen] = -1;
			}
		}
		for(i=0; i<num_chosen; i++){
			if( chosen[i] != -1 ){
				add_card_to_hand(player, chosen[i]);
			}
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_vineglimmer_snarl(int player, int card, event_t event){
/* CARD_ID_VINEGLIMMER_SNARL	22856
Vineglimmer Snarl	""
Land
As ~ enters the battlefield, you may reveal |Ha Forest or |H2Island card from your hand. If you don't, ~ enters the battlefield tapped.
|T: Add |G or |U. */
	soi_need_subtype_land(player, card, event, SUBTYPE_ISLAND, SUBTYPE_FOREST);
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_VORTEX_RUNNER	22857
Vortex Runner	|2|U
Creature - Human Wizard 2/3
As long as you control eight or more lands, ~ gets +1/+0 and can't be blocked. */

int card_wandering_archaic(int player, int card, event_t event){
/* CARD_ID_WANDERING_ARCHAIC	22858
Wandering Archaic	|5	(modal front)
Creature - Avatar 4/4
Whenever an opponent casts an instant or sorcery spell, they may pay |2. If they don't, you may copy that spell. You may choose new targets for the copy. */

	mdfc_front(player, card, event);

	sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		int copy = 1;
		if( has_mana(1-player, COLOR_COLORLESS, 2) && charge_mana(1-player, COLOR_COLORLESS, 2) )
			copy = 0;
		if( copy )
			copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
	}

	return 0;
}
int card_explore_the_vastlands(int player, int card, event_t event){
/* CARD_ID_EXPLORE_THE_VASTLANDS	22859
Explore the Vastlands	|3	(modal back)
Sorcery
Each player looks at the top five cards of their library and may reveal a land card and/or an instant or sorcery card from among them.
	Each player puts the cards they revealed this way into their hand and the rest on the bottom of their library in a random order. Each player gains 3 life. */

	mdfc_back(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_SPELL | TYPE_LAND, "Select an instant, sorcery or land card.");
		test.ai_selection_mode = AI_MAX_VALUE;
		APNAP(p,{
					int selected = reveal_top_cards_of_library_and_choose_who_chooses(player, card, p, p, 5, 0, TUTOR_TPLAYER_HAND, 1, TUTOR_0, 0, &test);
					if( selected != -1 ){
						if( is_what(p, selected, TYPE_LAND) ){
							new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery card.");
							reveal_top_cards_of_library_and_choose_who_chooses(player, card, p, p, 4, 0, TUTOR_TPLAYER_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
						}
						else{
							new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
							reveal_top_cards_of_library_and_choose_who_chooses(player, card, p, p, 4, 0, TUTOR_TPLAYER_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
						}
					}
					else{
						put_top_x_on_bottom_in_random_order(p, 5);
					}
					gain_life(p, 3);
				};
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_WATERFALL_AERIALIST	22860
Waterfall Aerialist	|3|U
Creature - Djinn Wizard 3/1
Flying
Ward |2 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |2.) */

int card_witherbloom_apprentice(int player, int card, event_t event){
/* CARD_ID_WITHERBLOOM_APPRENTICE	22861
Witherbloom Apprentice	|B|G
Creature - Human Druid 2/2
Magecraft - Whenever you cast or copy an instant or sorcery spell, each opponent loses 1 life and you gain 1 life. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	return 0;
}

/* CARD_ID_WITHERBLOOM_CAMPUS	22862
Witherbloom Campus	"" == CARD_ID_LOREHOLD_CAMPUS
Land
~ enters the battlefield tapped.
|T: Add |B or |G.
|4, |T: Scry 1. */

int card_witherbloom_command(int player, int card, event_t event){
/* CARD_ID_WITHERBLOOM_COMMAND	22863
Witherbloom Command	|B|G
Sorcery
Choose two -
* Target player mills three cards, then you return a land card from your graveyard to your hand.
* Destroy target noncreature, nonland permanent with mana value 2 or less.
* Target creature gets -3/-1 until end of turn.
* Target opponent loses 2 life and you gain 2 life. */

	if (IS_GS_EVENT(player, card, event)){

		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_PERMANENT);
		td2.illegal_type = TYPE_CREATURE | TYPE_LAND;
		td2.extra = 2;
		td2.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;

		target_definition_t td3;
		default_target_definition(player, card, &td3, TYPE_CREATURE);
		td3.preferred_controller = 1-player;

		card_instance_t* instance = get_card_instance(player, card);

		if (event == EVENT_CAN_CAST ){
			int result = 0;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL) )
				result++;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) )
				result++;
			if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) )
				result++;
			if( opponent_is_valid_target(player, card) )
				result++;
			if( result >= 2 )
				return 1;
			else
				return 0;
		}


		typedef enum{
			CHOICE_INVALID_TARGET = 0,
			CHOICE_MILL = 1,
			CHOICE_KIL = 2,
			CHOICE_PUMP = 3,
			CHOICE_OPP_LOSE2 = 4,
		} CommandChoices;

		CommandChoices choices[2];
		int abils[5] = {0,0,0,0,0};
		int priority[5] = {1,1,1,1,1};

		if (!(!IS_AI(player) || event == EVENT_RESOLVE_SPELL)){
			priority[CHOICE_MILL] = 10;
			priority[CHOICE_KIL] = 30;
			priority[CHOICE_PUMP] = 20;
			priority[CHOICE_OPP_LOSE2] = abils[CHOICE_OPP_LOSE2] && life[1-player] <= 2 ? 100 : 5;
		}
		if (event != EVENT_RESOLVE_SPELL){
			abils[CHOICE_MILL] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL);
			abils[CHOICE_KIL] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td2, NULL, 1, NULL);
			abils[CHOICE_PUMP] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL);
			abils[CHOICE_OPP_LOSE2] = opponent_is_valid_target(player, card);
		}
		choices[0] = DIALOG(player, card, event,
							DLG_CHOOSE_TWO(&choices[1]), DLG_SORT_RESULTS, DLG_RANDOM,
							"Mill 3 & recycle land",	abils[CHOICE_MILL], 		priority[CHOICE_MILL],
							"Destroy a permanent",				abils[CHOICE_KIL], 			priority[CHOICE_KIL],
							"Shrink creature",			abils[CHOICE_PUMP], 		priority[CHOICE_PUMP],
							"Drain 2 life",				abils[CHOICE_OPP_LOSE2], 	priority[CHOICE_OPP_LOSE2]);
		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			instance->number_of_targets = 0;
			int choice, tgt = 0;
			for (choice = 0; choice < 2; ++choice){
				switch (choices[choice]){
					case CHOICE_MILL:
						if ( ! new_pick_target(&td, "Select target player to mill 3.", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_KIL:
						if ( ! new_pick_target(&td2, "Select target noncreature, nonland permanent with mana value 2 or less", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						++tgt;
						break;

					case CHOICE_PUMP:
					{
						if ( !new_pick_target(&td3, "Select target creature to get -3/-1.", tgt, 1 | GS_LITERAL_PROMPT) ){
							return 0;
						}
						tgt++;
						break;
					}

					case CHOICE_OPP_LOSE2:
						instance->targets[tgt].player = 1-player;
						instance->targets[tgt].card = -1;
						instance->number_of_targets++;
						++tgt;
						break;

					case CHOICE_INVALID_TARGET:
						spell_fizzled = 1;
						break;
				}
			}
		}

		if (event == EVENT_RESOLVE_SPELL){
			int choice, tgt = 0;
				for (choice = tgt = 0; choice < 2; ++choice){
					switch (choices[choice]){
						case CHOICE_INVALID_TARGET:
							++tgt;
							break;

						case CHOICE_MILL:
							if( validate_target(player, card, &td, tgt) ){
								mill(instance->targets[tgt].player, 3);
								test_definition_t this_test;
								new_default_test_definition(&this_test, TYPE_LAND, "Select a land card.");
								if( new_special_count_grave(player, &this_test) )
									new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
							}
							++tgt;
							break;

						case CHOICE_KIL:
							if( validate_target(player, card, &td2, tgt) ){
								action_on_target(player, card, tgt, ACT_KILL_DESTROY);
							}
							++tgt;
							break;

						case CHOICE_PUMP:
							if( validate_target(player, card, &td3, tgt) ){
								pump_until_eot(player, card, instance->targets[tgt].player, instance->targets[tgt].card, -3, -1);
							}
							tgt++;
							break;

						case CHOICE_OPP_LOSE2:
							td.allowed_controller = 1-player;
							if( validate_target(player, card, &td, tgt) ){
								lose_life(instance->targets[tgt].player, 2);
								gain_life(player, 2);
							}
							break;
					}
				}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_witherbloom_pledgemage(int player, int card, event_t event){
/* CARD_ID_WITHERBLOOM_PLEDGEMAGE	22864
Witherbloom Pledgemage	|3|BG|BG
Creature - Treefolk Warlock 5/5
Magecraft - Whenever you cast or copy an instant or sorcery spell, you gain 1 life. */
	magecraft_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		gain_life(player, 1);
	}

	return hybrid(player, card, event);
}

/* CARD_ID_WORMHOLE_SERPENT	22865
Wormhole Serpent	|4|U
Creature - Serpent 3/5
|3|U: Target creature can't be blocked this turn. */

int card_zephyr_boots(int player, int card, event_t event){
/* CARD_ID_ZEPHYR_BOOTS	22866
Zephyr Boots	|1
Artifact - Equipment
Equipped creature has flying.
Whenever equipped creature deals combat damage to a player, draw a card, then discard a card.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */
  int packets;
  if ((packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER)))
	for (; packets > 0; --packets)
	  {
		draw_a_card(player);
		discard(player, 0, player);
	  }

  return vanilla_equipment(player, card, event, 2, 0, 0, KEYWORD_FLYING, SP_KEYWORD_0);
}

int card_zimone_quandrix_prodigy(int player, int card, event_t event){
/* CARD_ID_ZIMONE_QUANDRIX_PRODIGY	22867
Zimone, Quandrix Prodigy	|G|U
Legendary Creature - Human Wizard 1/2
|1, |T: You may put a land card from your hand onto the battlefield tapped.
|4, |T: Draw a card. If you control eight or more lands, draw two cards instead. */

	check_legend_rule(player, card, event);

	if (!IS_GAA_EVENT(event))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
	}

	if (event == EVENT_ACTIVATE )
	{
		instance->mode = 0;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_MODE,
						"Put a land into play from hand", generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL), 5,
						"Draw a card", generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL), 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		int c;
		int lands_in_play = 0;
		int lands_in_hand = 0;
		for (c = 0; c < active_cards_count[player]; ++c){
			if ( is_what(player, c, TYPE_LAND) ){
				if( in_hand(player, c) )
					lands_in_hand++;
				if( in_play(player, c) )
					lands_in_play++;
			}
		}
		int total_lands = lands_in_hand + lands_in_play;

		// Same logic as Jalum Tome.
		if( choice == 2 && (total_lands <= 2 || total_lands >= 8) )
			ai_modifier += 48;

		if( choice == 1 && lands_in_hand )
			ai_modifier += 24;

		if( choice == 1 )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
		if( choice == 2 )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
	}

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		if( instance->mode == 1 ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to put into play.");
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &this_test);
		}
		if( instance->mode == 2 )
			draw_cards(player, (count_permanents_by_type(player, TYPE_LAND) >= 8 ? 2 : 1));
	}

	return 0;
}

