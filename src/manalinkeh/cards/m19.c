#include "manalink.h"

	/* Abnormal Endurance	|1|B
	 * Instant
	 * Until end of turn, target creature gets +2/+0 and gains "When this creature dies, return it to the battlefield tapped under its owner's control." */

int card_aegis_of_the_heavens(int player, int card, event_t event){
	/* Aegis of the Heavens	|1|W
	 * Instant
	 * Target creature gets +1/+7 until end of turn. */

	return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 7, KEYWORD_0, SP_KEYWORD_0);
}

	/* Aerial Engineer	|2|W|U
	 * Creature - Human Artificer 2/4
	 * As long as you control an artifact, ~ gets +2/+0 and has flying. */

	/* Aether Tunnel	|1|U
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +1/+0 and can't be blocked. */

int card_aethershield_artificer(int player, int card, event_t event){
	/* Aethershield Artificer	|3|W
	 * Creature - Dwarf Artificer 3/3
	 * At the beginning of combat on your turn, target artifact creature you control gets +2/+2 and gains indestructible until end of turn. */
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_ARTIFACT_CREATURE;
	td.preferred_controller = td.allowed_controller = player;
	td.allow_cancel = 0;

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) && current_turn == player )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if ( event == EVENT_MUST_ATTACK && current_turn == player && !is_humiliated(player, card, AL_TRIG) && can_target(&td) && new_pick_target(&td, "Select target artifact creature you control", 0, GS_LITERAL_PROMPT) ){
		pump_ability_until_eot(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, 2, 2, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}

	return 0;
}

	/* Aggressive Mammoth	|3|G|G|G => 0x2010042 card_khenra_charioteer
	 * Creature - Elephant 8/8
	 * Trample
	 * Other creatures you control have trample. */

	/* Ajani's Influence	|2|W|W
	 * Sorcery
	 * Put two +1/+1 counters on target creature.
	 * Look at the top five cards of your library. You may reveal a |Swhite card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

	/* Ajani's Last Stand	|2|W|W
	 * Enchantment
	 * Whenever a creature or planeswalker you control dies, you may sacrifice ~. If you do, create a 4/4 |Swhite Avatar creature token with flying.
	 * When a spell or ability an opponent controls causes you to discard this card, if you control |Ha Plains, create a 4/4 |Swhite Avatar creature token with flying. */

int card_ajanis_welcome(int player, int card, event_t event){
	/* Ajani's Welcome	|W
	 * Enchantment
	 * Whenever a creature enters the battlefield under your control, you gain 1 life. */
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);

		if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) )
		{
			gain_life(player, 1);
		}
	}

	return global_enchantment(player, card, event);
}

int card_ajani_adversary_of_tyrants_emblem(int player, int card, event_t event){
	/* Ajani, Adversary of Tyrants Emblem	""
	 * Emblem - Ajani
	 * At the beginning of your end step, create three 1/1 |Swhite Cat creature tokens with lifelink. */
	if( !(is_humiliated(player, card, AL_TRIG)) && current_turn == player && eot_trigger(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CAT, &token);
		token.pow = token.tou = 1;
		token.color_forced = get_card_instance(player, card)->targets[1].card;
		token.qty = 3;
		token.s_key_plus = SP_KEYWORD_LIFELINK;
		generate_token(&token);
	}
	return 0;
}
int card_ajani_adversary_of_tyrants(int player, int card, event_t event){
	/* Ajani, Adversary of Tyrants	|2|W|W
	 * Legendary Planeswalker - Ajani (4)
	 * +1: Put a +1/+1 counter on each of up to two target creatures.
	 * -2: Return target creature card with converted mana cost 2 or less from your graveyard to the battlefield.
	 * -7: You get an emblem with "At the beginning of your end step, create three 1/1 |Swhite Cat creature tokens with lifelink." */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;
	td1.allow_cancel = 3;

	test_definition_t test_resurrect;
	default_test_definition(&test_resurrect, TYPE_CREATURE);
	test_resurrect.cmc = 3;
	test_resurrect.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	enum{
		CHOICE_COUNTERS = 1,
		CHOICE_REANIMATE,
		CHOICE_EMBLEM
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int ab2 = new_special_count_grave(player, &test_resurrect) > 0 && !graveyard_has_shroud(player);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Add counters", 			1, 					10, 	+1,
							"Reanimate a creature", 	ab2,					10, 	-2,
							"Create an emblem", 		1,					10, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_COUNTERS ){
			int trgs = 0;
			while( trgs < 2 && can_target(&td1) ){
				if( select_target(player, card, &td1, " Select target creature.", &(instance->targets[trgs])) ){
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

		if( choice == CHOICE_REANIMATE ){
			select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &test_resurrect, 0);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_COUNTERS ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
				add_1_1_counter(player, card, instance->targets[i].player, instance->targets[i].card);
			}
			instance->number_of_targets = 0;
		}

		if( choice == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected > -1 )
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}

		if( choice == CHOICE_EMBLEM ){
			int emblem = generate_token_by_id(player, card, CARD_ID_AJANI_ADVERSARY_OF_TYRANTS_EMBLEM);
			get_card_instance(player, emblem)->targets[1].card = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		}
	}

	return planeswalker(player, card, event, 4);
}

	/* Ajani, Wise Counselor	|3|W|W
	 * Legendary Planeswalker - Ajani (5)
	 * +2: You gain 1 life for each creature you control.
	 * -3: Creatures you control get +2/+2 until end of turn.
	 * -9: Put X +1/+1 counters on target creature, where X is your life total. */

	/* Alpine Moon	|R
	 * Enchantment
	 * As ~ enters the battlefield, choose a nonbasic land card name.
	 * Lands your opponents control with the chosen name lose all land types and abilities, and they gain "|T: Add one mana of any color." */

	/* Amulet of Safekeeping	|2
	 * Artifact
	 * Whenever you become the target of a spell or ability an opponent controls, counter that spell or ability unless its controller pays |1.
	 * Creature tokens get -1/-0. */

	/* Angel of the Dawn	|4|W --> Dawnfeather Eagle
	 * Creature - Angel 3/3
	 * Flying
	 * When ~ enters the battlefield, creatures you control get +1/+1 and gain vigilance until end of turn. */

int card_apex_of_power(int player, int card, event_t event){
	/* Apex of Power	|7|R|R|R
	 * Sorcery
	 * Exile the top seven cards of your library. Until end of turn, you may cast nonland cards exiled this way.
	 * If this spell was cast from your hand, add ten mana of any one color. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = DOESNT_MATCH;
		exile_top_x_card_you_may_play_them(player, card, 7, &this_test, player, MPCFE_UNTIL_EOT);
		if( ! not_played_from_hand(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) )
			produce_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 10);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_arcades_the_strategist(int player, int card, event_t event){
	/* Arcades, the Strategist	|1|G|W|U
	 * Legendary Creature - Elder Dragon 3/5
	 * Flying, vigilance
	 * Whenever a creature with defender enters the battlefield under your control, draw a card.
	 * Each creature you control with defender assigns combat damage equal to its toughness rather than its power and can attack as though it didn't have defender. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if(trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && reason_for_trigger_controller == player){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.keyword = KEYWORD_DEFENDER;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}

	if( event == EVENT_ABILITIES && affected_card_controller == player && check_for_ability(affected_card_controller, affected_card, KEYWORD_DEFENDER) && ! (is_humiliated(player, card, AL_STATIC)) ){
		get_card_instance(affected_card_controller, affected_card)->token_status |= STATUS_WALL_CAN_ATTACK;
	}

	return 0;
}

int card_arcane_encyclopedia(int player, int card, event_t event){
	/* Arcane Encyclopedia	|3
	 * Artifact
	 * |3, |T: Draw a card. */
	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		draw_a_card(player);

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
}

	/* Arisen Gorgon	|1|B|B
	 * Creature - Zombie Gorgon 3/3
	 * ~ has deathtouch as long as you control a Liliana planeswalker. */

	/* Aven Wind Mage	|2|U
	 * Creature - Bird Wizard 2/2
	 * Flying
	 * Whenever you cast an instant or sorcery spell, ~ gets +1/+1 until end of turn. */

	/* Aviation Pioneer	|2|U => 0x200dc89 card_aspiring_aeronaut
	 * Creature - Human Artificer 1/2
	 * When ~ enters the battlefield, create a 1/1 colorless Thopter artifact creature token with flying. */

	/* Blood Divination	|3|B => 0x2002c7b card_vivisection
	 * Sorcery
	 * As an additional cost to cast this spell, sacrifice a creature.
	 * Draw three cards. */

	/* Bogstomper	|4|B|B => 0x401000 vanilla
	 * Creature - Beast 6/5 */

	/* Bone Dragon	|3|B|B
	 * Creature - Dragon Skeleton 5/4
	 * Flying
	 * |3|B|B, Exile seven other cards from your graveyard: Return ~ from your graveyard to the battlefield tapped. */

	/* Brawl-Bash Ogre	|2|B|R
	 * Creature - Ogre Warrior 3/3
	 * Menace
	 * Whenever ~ attacks, you may sacrifice another creature. If you do, ~ gets +2/+2 until end of turn. */

	/* Bristling Boar	|3|G => Charging Rhino 0x200c66d
	 * Creature - Boar 4/3
	 * ~ can't be blocked by more than one creature. */

	/* Catalyst Elemental	|2|R
	 * Creature - Elemental 2/2
	 * Sacrifice ~: Add |R|R. */

	/* Cavalry Drillmaster	|1|W
	 * Creature - Human Knight 2/1
	 * When ~ enters the battlefield, target creature gets +2/+0 and gains first strike until end of turn. */

int card_chaos_wand(int player, int card, event_t event){
	/* Chaos Wand	|3
	 * Artifact
	 * |4, |T: Target opponent exiles cards from the top of their library until they exile an instant or sorcery card. You may cast that card without paying its mana cost. Then put the exiled cards that weren't cast this way on the bottom of that library in a random order. */
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
    td.allowed_controller = 1-player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int t_player = 1-player;
		int *deck = deck_ptr[t_player];
		int count = 0;
		if( deck[0] != -1 ){
			int good = 0;
			while( deck[count] != -1 ){
					if( is_what(-1, deck[count], TYPE_SPELL)){
						good = 1;
						break;
					}
					count++;
			}
			show_deck(HUMAN, deck, count+1, "Cards revealed by Chaos Wand", 0, str_Done );
			if( good == 1 && can_legally_play_iid(player, deck[count]) ){
				int csvid = cards_data[deck[count]].id;
				card_ptr_t* c = cards_ptr[ csvid ];
				char buffer[100];
				scnprintf(buffer, 100, " Play %s\n Decline", c->name);
				int choice = do_dialog(player, player, card, -1, -1, buffer, 0);
				if( choice == 0 ){
					rfg_card_in_deck(t_player, count);
					play_card_in_exile_for_free(player, t_player, csvid);
				}
				else{
					count++;
				}
			}
		}
		put_top_x_on_bottom_in_random_order(t_player, count);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, &td, "TARGET_OPPONENT");
}

int card_chromium_the_mutable(int player, int card, event_t event){
	/* Chromium, the Mutable	|4|W|U|B
	 * Legendary Creature - Elder Dragon 7/7
	 * Flash
	 * This spell can't be countered.
	 * Flying
	 * Discard a card: Until end of turn, ~ becomes a Human with base power and toughness 1/1, loses all abilities, and gains hexproof. It can't be blocked this turn. */
	check_legend_rule(player, card, event);
	cannot_be_countered(player, card, event);
	card_instance_t* instance = get_card_instance(player, card);

	if( !IS_GAA_EVENT(event) )
		return flash(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_HUMAN;
		test.power = test.toughness = 1;
		int legacy = humiliate_and_set_pt_abilities(player, card, instance->parent_controller, instance->parent_card, HUMILIATE_UNTIL_EOT, &test);
		card_instance_t *leg = get_card_instance( player, legacy );
		leg->targets[4].player = SP_KEYWORD_HEXPROOF | SP_KEYWORD_UNBLOCKABLE;
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_cleansing_nova(int player, int card, event_t event){
	/* Cleansing Nova	|3|W|W
	 * Sorcery
	 * Choose one -
	 * * Destroy all creatures.
	 * * Destroy all artifacts and enchantments. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL ){
		int p1 = count_subtype(1-player, TYPE_CREATURE, -1) - count_subtype(player, TYPE_CREATURE, -1);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
		this_test.type_flag = F1_NO_PWALKER;
		int p2 = check_battlefield_for_special_card(player, card, 1-player, 4, &this_test) - check_battlefield_for_special_card(player, card, player, 4, &this_test);

		DIALOG(player, card, event, DLG_RANDOM,
					"Destroy all creatures", 1, p1,
					"Destroy all artifacts and enchantments", 1, p2);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int types[2] = {TYPE_CREATURE, TYPE_ARTIFACT | TYPE_ENCHANTMENT};
		int choice = get_card_instance(player, card)->info_slot - 1;
		test_definition_t this_test2;
		default_test_definition(&this_test2, types[choice]);
		new_manipulate_all(player, card, 2, &this_test2, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_colossal_majesty (int player, int card, event_t event){
	/* Colossal Majesty	|2|G
	 * Enchantment
	 * At the beginning of your upkeep, if you control a creature with power 4 or greater, draw a card. */
	upkeep_trigger_ability(player, card, event, player);
	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && ferocious(player, card) )
		draw_a_card(player);

	return global_enchantment(player, card, event);
}

	/* Court Cleric	|W
	 * Creature - Human Cleric 1/1
	 * Lifelink
	 * ~ gets +1/+1 as long as you control an Ajani planeswalker. */

	/* Dark-Dweller Oracle	|1|R
	 * Creature - Goblin Shaman 2/2
	 * |1, Sacrifice a creature: Exile the top card of your library. You may play that card this turn. */

	/* Daybreak Chaplain	|1|W => 0x200415c card_child_of_night
	 * Creature - Human Cleric 1/3
	 * Lifelink */

	/* Declare Dominance	|3|G|G
	 * Sorcery
	 * Target creature gets +3/+3 until end of turn. All creatures able to block it this turn do so. */

	/* Demanding Dragon	|3|R|R
	 * Creature - Dragon 5/5
	 * Flying
	 * When ~ enters the battlefield, it deals 5 damage to target opponent unless that player sacrifices a creature. */

int card_demon_of_catastrophes(int player, int card, event_t event){
	/* Demon of Catastrophes	|2|B|B
	 * Creature - Demon 6/6
	 * As an additional cost to cast this spell, sacrifice a creature.
	 * Flying, trample */
	if(event == EVENT_CAN_CAST)
		return can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		if( ! new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
			cancel = 1;
		}
	}

	return 0;
}

	/* Departed Deckhand	|1|U
	 * Creature - Spirit Pirate 2/2
	 * When ~ becomes the target of a spell, sacrifice it.
	 * ~ can't be blocked except by Spirits.
	 * |3|U: Another target creature you control can't be blocked this turn except by Spirits. */

int card_desecrated_tomb(int player, int card, event_t event){
	/* Desecrated Tomb	|3
	 * Artifact
	 * Whenever one or more creature cards leave your graveyard, create a 1/1 |Sblack Bat creature token with flying. */
	card_instance_t* instance = get_card_instance(player, card);
	if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player && instance->info_slot != 66 ){
		if( BYTE2(event_result) > 0 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_BAT, &token);
			token.pow = token.tou = 1;
			generate_token(&token);
			instance->info_slot = 66;
		}
	}
	if( event == EVENT_STATIC_EFFECTS && instance->info_slot == 66)
		instance->info_slot = 0;

	return 0;
}

	/* Detection Tower	""
	 * Land
	 * |T: Add |C.
	 * |1, |T: Until end of turn, your opponents and creatures your opponents control with hexproof can be the targets of spells and abilities you control as though they didn't have hexproof. */

	/* Diamond Mare	|2
	 * Artifact Creature - Horse 1/3
	 * As ~ enters the battlefield, choose a color.
	 * Whenever you cast a spell of the chosen color, you gain 1 life. */

int card_dismissive_pyromancer(int player, int card, event_t event){
	/* Dismissive Pyromancer	|1|R
	 * Creature - Human Wizard 2/2
	 * |R, |T, Discard a card: Draw a card.
	 * |2|R, |T, Sacrifice ~: It deals 4 damage to target creature. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT|TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_LOOT = 1,
		CHOICE_DAMAGE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST_R(1), 0, NULL, NULL) )
			return 1;
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td, "TARGET_CREATURE");
	}

	if(event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DISCARD, MANACOST_R(1), 0, NULL, NULL),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td, "TARGET_CREATURE"),
						};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Loot",					abils[1],	10,
							"Damage creature",		abils[2],	10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		else if( choice == CHOICE_LOOT )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST_R(1), 0, NULL, NULL);

		else if( choice == CHOICE_DAMAGE )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td, "TARGET_CREATURE");
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_LOOT )
			draw_a_card(player);

		if( instance->info_slot == CHOICE_DAMAGE )
			damage_target0(player, card, 4);
	}

	return 0;
}

int doublecast_legacy(int player, int card, event_t event){	//ref: zendikar_rising.c::doublecast_legacy_mana_value_2_or_less()
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && ! check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST)){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);

		if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_doublecast(int player, int card, event_t event){
	/* Doublecast	|R|R
	 * Sorcery
	 * When you cast your next instant or sorcery spell this turn, copy that spell. You may choose new targets for the copy. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_effect(player, card, &doublecast_legacy);
		// A copy may resolve during cast-trigger dispatch. Its new effect
		// starts with the next spell, not another pass over the current cast.
		if( legacy >= 0 && g_nested_trigger_depth > 0 ){
			add_state(player, legacy, STATE_PROCESSING);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Draconic Disciple	|1|R|G
	 * Creature - Human Shaman 2/2
	 * |T: Add one mana of any color.
	 * |7, |T, Sacrifice ~: Create a 5/5 |Sred Dragon creature token with flying. */

int card_dragons_hoard(int player, int card, event_t event){
	/* Dragon's Hoard	|3
	 * Artifact
	 * Whenever a Dragon enters the battlefield under your control, put a gold counter on ~.
	 * |T, Remove a gold counter from ~: Draw a card.
	 * |T: Add one mana of any color. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_DRAGON;

		if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) )
		{
			add_counter(player, card, player, card, COUNTER_GOLD);
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_DRAW = 1,
		CHOICE_MANA
	};

	if( event == EVENT_ACTIVATE ){
		int can_draw = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, GVC_COUNTER(COUNTER_GOLD), NULL, NULL);
		int choice = CHOICE_MANA;
		instance->info_slot = choice;
		if( ! paying_mana() && can_draw ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Draw a card", 	can_draw, 	10,
							"Add mana", 	1, 			5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_DRAW )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, GVC_COUNTER(COUNTER_GOLD), NULL, NULL);

		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DRAW ){
			draw_a_card(player);
		}
	}

	return 0;
}

	/* Druid of Horns	|3|G
	 * Creature - Human Druid 2/3
	 * Whenever you cast an Aura spell that targets ~, create a 3/3 |Sgreen Beast creature token. */

	/* Dryad Greenseeker	|1|G
	 * Creature - Dryad 1/3
	 * |T: Look at the top card of your library. If it's a land card, you may reveal it and put it into your hand. */

	/* Dwarven Priest	|3|W => 0x200de96 card_angel_of_renewal
	 * Creature - Dwarf Cleric 2/4
	 * When ~ enters the battlefield, you gain 1 life for each creature you control. */

	/* Dwindle	|2|U
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets -6/-0.
	 * When enchanted creature blocks, destroy it. */

	/* Elvish Clancaller	|G|G
	 * Creature - Elf Druid 1/1
	 * Other Elves you control get +1/+1.
	 * |4|G|G, |T: Search your library for a card named ~, put it onto the battlefield, then shuffle your library. */

int card_elvish_rejuvenator(int player, int card, event_t event){
	/* Elvish Rejuvenator	|2|G
	 * Creature - Elf Druid 1/1
	 * When ~ enters the battlefield, look at the top five cards of your library. You may put a land card from among them onto the battlefield tapped. Put the rest on the bottom of your library in a random order. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && !(is_humiliated(player, card, AL_TRIG)) ){
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
	  reveal_top_cards_of_library_and_choose(player, card, player, 5, 0, TUTOR_PLAY_TAPPED, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
	}

	return 0;
}

	/* Epicure of Blood	|4|B => 0x200e6ca card_cliffhaven_vampire
	 * Creature - Vampire 4/4
	 * Whenever you gain life, each opponent loses 1 life. */

int card_exclusion_mage(int player, int card, event_t event){
	/* Exclusion Mage	|2|U
	 * Creature - Human Wizard 2/2
	 * When ~ enters the battlefield, return target creature an opponent controls to its owner's hand. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, 0) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_megrim(int player, int card, event_t event);

int card_fell_specter(int player, int card, event_t event){
	/* Fell Specter	|3|B
	 * Creature - Specter 1/3
	 * Flying
	 * When ~ enters the battlefield, target opponent discards a card.
	 * Whenever an opponent discards a card, that player loses 2 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY && hand_count[1-player] > 0 && target_opponent(player, card)){
		discard(1-player, 0, player);
		get_card_instance(player, card)->number_of_targets = 0;
	}

	if( !is_humiliated(player, card, AL_TRIG) && discard_trigger(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		lose_life(1-player, 2);
	}
	return 0;
}

int card_fiery_finish(int player, int card, event_t event){
	/* Fiery Finish	|4|R|R
	 * Sorcery
	 * ~ deals 7 damage to target creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 7);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/* Fountain of Renewal	|1
	 * Artifact
	 * At the beginning of your upkeep, you gain 1 life.
	 * |3, Sacrifice ~: Draw a card. */

int card_fraying_omnipotence(int player, int card, event_t event){
	/* Fraying Omnipotence	|3|B|B
	 * Sorcery
	 * Each player loses half their life, then discards half the cards in their hand, then sacrifices half the creatures they control. Round up each time. */
  if (event == EVENT_RESOLVE_SPELL)
	{
		test_definition_t test;

	  APNAP(p, { lose_life(p, round_up_value(life[p])); });
	  APNAP(p, { new_multidiscard(p, round_up_value(hand_count[p]), 0, player); });
	  APNAP(p,
			{
				int count = round_up_value(count_subtype(p, TYPE_CREATURE, -1));
				new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
				test.qty = count;
				new_sacrifice(player, card, p, SAC_NO_CANCEL | SAC_CAUSED, &test);
			});

	  kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}


int card_frilled_sea_serpent(int player, int card, event_t event){
	/* Frilled Sea Serpent	|4|U|U
	 * Creature - Serpent 4/6
	 * |5|U|U: ~ can't be blocked this turn. */

	return generic_shade(player, card, event, 0, MANACOST_XU(5, 2), 0, 0, 0, SP_KEYWORD_UNBLOCKABLE);
}

	/* Gallant Cavalry	|3|W
	 * Creature - Human Knight 2/2
	 * Vigilance
	 * When ~ enters the battlefield, create a 2/2 |Swhite Knight creature token with vigilance. */

	/* Gearsmith Guardian	|5
	 * Artifact Creature - Construct 3/5
	 * ~ gets +2/+0 as long as you control a |Sblue creature. */

	/* Gearsmith Prodigy	|U => 0x200f241 card_foundry_screecher
	 * Creature - Human Artificer 1/2
	 * ~ gets +1/+0 as long as you control an artifact. */

	/* Ghastbark Twins	|5|G|G => 0x200b263 card_two_headed_giant_of_foriys
	 * Creature - Treefolk 7/7
	 * Trample
	 * ~ can block an additional creature each combat. */

	/* Gigantosaurus	|G|G|G|G|G
	 * Creature - Dinosaur 10/10 */

int card_goblin_instigator(int player, int card, event_t event){
	/* Goblin Instigator	|1|R
	 * Creature - Goblin Rogue 1/1
	 * When ~ enters the battlefield, create a 1/1 |Sred Goblin creature token. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_GOBLIN);
	}
	return 0;
}

	/* Goblin Motivator	|R => 0x2006330 card_akki_drillmaster
	 * Creature - Goblin Warrior 1/1
	 * |T: Target creature gains haste until end of turn. */

int card_goblin_trashmaster(int player, int card, event_t event){
	/* Goblin Trashmaster	|2|R|R
	 * Creature - Goblin Warrior 3/3
	 * Other Goblins you control get +1/+1.
	 * Sacrifice a Goblin: Destroy target artifact. */
	if (!IS_GAA_EVENT(event))
		return boost_creature_type(player, card, event, SUBTYPE_GOBLIN, 1, 1, 0, BCT_CONTROLLER_ONLY);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Goblin to sacrifice.");
	test.subtype = SUBTYPE_GOBLIN;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ARTIFACT", 0, &test, 0);
}

int card_goreclaw_terror_of_qal_sisma(int player, int card, event_t event){
	/* Goreclaw, Terror of Qal Sisma	|3|G
	 * Legendary Creature - Bear 4/3
	 * Creature spells you cast with power 4 or greater cost |2 less to cast.
	 * Whenever ~ attacks, each creature you control with power 4 or greater gets +1/+1 and gains trample until end of turn. */
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].power > 3 )	//rather than filtered through get_power
		{
			COST_COLORLESS -= 2;
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.power = 3;
		this_test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		pump_creatures_until_eot(player, card, player, 0, 1, 1, KEYWORD_TRAMPLE, 0, &this_test);
	}

	return 0;
}

int card_gravewaker(int player, int card, event_t event){
	/* Gravewaker	|4|B|B
	 * Creature - Bird Spirit 5/5
	 * Flying
	 * |5|B|B: Return target creature card from your graveyard to the battlefield tapped. */

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	if (event == EVENT_RESOLVE_ACTIVATION){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if (selected >= 0){
			reanimate_permanent(player, card, player, selected, REANIMATE_TAP);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_NONE, MANACOST_XB(5, 2), 0,
														  NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
}

	/* Graveyard Marshal	|B|B
	 * Creature - Zombie Soldier 3/2
	 * |2|B, Exile a creature card from your graveyard: Create a tapped 2/2 |Sblack Zombie creature token. */

	/* Greenwood Sentinel	|1|G => 0x200c122 card_serra_angel
	 * Creature - Elf Scout 2/2
	 * Vigilance */

	/* Havoc Devils	|2|R|R => 0x401000 vanilla
	 * Creature - Devil 4/3
	 * Trample */

	/* Herald of Faith	|3|W|W
	 * Creature - Angel 4/3
	 * Flying
	 * Whenever ~ attacks, you gain 2 life. */

	/* Heroic Reinforcements	|2|R|W
	 * Sorcery
	 * Create two 1/1 |Swhite Soldier creature tokens. Until end of turn, creatures you control get +1/+1 and gain haste. */

	/* Hieromancer's Cage	|3|W => 0x200bc86 card_banishing_light
	 * Enchantment
	 * When ~ enters the battlefield, exile target nonland permanent an opponent controls until ~ leaves the battlefield. */

	/* Hired Blade	|2|B => 0x200cb63 card_ashcoat_bear
	 * Creature - Human Assassin 3/2
	 * Flash */

	/* Hostile Minotaur	|3|R => 0x200bb46 card_ambush_party
	 * Creature - Minotaur 3/3
	 * Haste */

int card_hungering_hydra(int player, int card, event_t event){
	/* Hungering Hydra	|X|G
	 * Creature - Hydra 0/0
	 * ~ enters the battlefield with X +1/+1 counters on it.
	 * ~ can't be blocked by more than one creature.
	 * Whenever ~ is dealt damage, put that many +1/+1 counters on it. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, x_value);

	// ~ can't be blocked by more than one creature.
	if( event == EVENT_DECLARE_BLOCKERS && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		int block_count = 0;
		int count = 0;
		while(count < active_cards_count[1-player]){
			if(in_play(1-player, count) ){
				card_instance_t *inst = get_card_instance( 1-player, count);
				if( inst->blocking == card ){
					block_count++;
				}
			}
			count++;
		}

		if( block_count > 1 ){
			remove_state(player, card, STATE_ISBLOCKED);
			count = 0;
			while(count < active_cards_count[1-player]){
				if(in_play(1-player, count) ){
					card_instance_t *inst = get_card_instance( 1-player, count);
					if( inst->blocking == card ){
						inst->blocking = 255;
						inst->state &= ~(STATE_BLOCKED|STATE_BLOCKING);
					}
				}
				count++;
			}
		}
	}
	// Whenever ~ is dealt damage, put that many +1/+1 counters on it. (code might be a little overkill; adapted from Spitemare)
	if( ! is_humiliated(player, card, AL_TRIG) ){
	  card_instance_t* damage = damage_being_dealt(event);
	  if (damage
		  && damage->damage_target_card == card && damage->damage_target_player == player)
		{
		  card_instance_t* instance = get_card_instance(player, card);
		  if (instance->info_slot < 10)
			{
			  if (instance->info_slot < 1)
				instance->info_slot = 1;

			  instance->targets[instance->info_slot++].player = damage->info_slot;
			}
		}

	  if (trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && reason_for_trigger_controller == player)
		{
		  card_instance_t* instance = get_card_instance(player, card);
		  if (instance->info_slot > 1)
			{
			  if (event == EVENT_TRIGGER)
				event_result |= RESOLVE_TRIGGER_MANDATORY;

			  if (event == EVENT_RESOLVE_TRIGGER)
				{

				  // Free up info_slot and targets, just in case something triggers instantly (and improperly) which eventually results in dealing damage back.
				  int i, dam[10];
				  for (i = 1; i < instance->info_slot; ++i)
					dam[i] = instance->targets[i].player;

				  int numdam = instance->info_slot;
				  instance->info_slot = 1;

				  for (i = 1; i < numdam; ++i)
					{
					  instance->number_of_targets = 0;
					  add_1_1_counters(player, card, player, card, dam[i]);
					}
				}
			}
		}
	}

	return 0;
}

	/* Infernal Reckoning	|B
	 * Instant
	 * Exile target colorless creature. You gain life equal to its power. */

int card_inferno_hellion(int player, int card, event_t event){
	/* Inferno Hellion	|3|R
	 * Creature - Hellion 7/3
	 * Trample
	 * At the beginning of each end step, if ~ attacked or blocked this turn, its owner shuffles it into their library. */
	if(trigger_condition == TRIGGER_EOT && (event == EVENT_TRIGGER || event == EVENT_RESOLVE_TRIGGER)
	   && (get_card_instance(player, card)->state & (STATE_ATTACKED | STATE_BLOCKED))
	   && eot_trigger(player, card, event)){
		shuffle_into_library(player, card);
	}
	return 0;
}

int isareth_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	int p = instance->targets[0].player;
	int c = instance->targets[0].card;

	if (instance->targets[1].player < 0 && in_play(p, c)){
		instance->targets[1].player = 0;
		set_special_flags(p, c, SF_UNEARTH);	// In case it was missed by the caller, or caller couldn't access the legacy directly (as in token generation).
	}

	leaves_play(p, c, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		add_card_to_rfg(get_owner(p, c), get_original_internal_card_id(p, c));
		play_sound_effect(WAV_DESTROY);
	}
	return 0;
}
int card_isareth_the_awakener(int player, int card, event_t event){
	/* Isareth the Awakener	|1|B|B
	 * Legendary Creature - Human Wizard 3/3
	 * Deathtouch
	 * Whenever ~ attacks, you may pay |X. When you do, return target creature card with converted mana cost X from your graveyard to the battlefield with a corpse counter on it. 
		If that creature would leave the battlefield, exile it instead of putting it anywhere else. */

	store_attackers(player, card, event, 0, player, card, NULL);

	if( (xtrigger_condition() == XTRIGGER_ATTACKING || event == EVENT_DECLARE_ATTACKERS) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.cmc = has_mana(player, COLOR_ANY, 1) + 1;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		int can_resurrect = !graveyard_has_shroud(player) && new_special_count_grave(player, &test) > 0;
		if( ! can_resurrect )
			return 0;
		// AI only activates if X can be at least 1.
		declare_attackers_trigger_t trig_mode = 0;
		if (player == HUMAN && ai_is_speculating != 1)
			trig_mode = DAT_RESOLVE_TRIGGER_OPTIONAL;
		else{
			if (has_mana(player, COLOR_COLORLESS, 1))
				trig_mode = DAT_RESOLVE_TRIGGER_MANDATORY;
		}
		dat_ability(player, card, event, trig_mode, 1);
	}
		
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.cmc = has_mana(player, COLOR_ANY, 1) + 1;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		if (ai_is_speculating != 1)
			sprintf(test.message, "Select target creature card with converted mana cost %d or less.", has_mana(player, COLOR_ANY, 1));
		int iid;
		if ((iid = select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &test, 0)) != -1){
			if( ! charge_mana_while_resolving(player, card, event, player, COLOR_ANY, get_cmc_by_internal_id(iid)) )
				spell_fizzled = 1;
		}

		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			int result = reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			int legacy = create_targetted_legacy_effect(player, card, &isareth_legacy, player, result);
			add_status(player, legacy, STATUS_INVISIBLE_FX);
			add_counter(player, card, player, result, COUNTER_CORPSE);
			convert_to_token(player, result);
			set_special_flags(player, result, SF_UNEARTH);
			set_special_flags2(player, result, SF2_WILL_BE_EXILED_IF_PUTTED_IN_GRAVE);
		}
	}
	
	return 0;
}

	/* Isolate	|W
	 * Instant
	 * Exile target permanent with converted mana cost 1. */

	/* Kargan Dragonrider	|1|R
	 * Creature - Human Warrior 2/2
	 * As long as you control a Dragon, ~ has flying. */

	/* Knight of the Tusk	|4|W|W => 0x200c122 card_serra_angel
	 * Creature - Human Knight 3/7
	 * Vigilance */

	/* Knight's Pledge	|1|W => 0x200c44c card_giant_strength
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+2. */

int card_lathliss_dragon_queen(int player, int card, event_t event){
	/* Lathliss, Dragon Queen	|4|R|R
	 * Legendary Creature - Dragon 6/6
	 * Flying
	 * Whenever another nontoken Dragon enters the battlefield under your control, create a 5/5 |Sred Dragon creature token with flying.
	 * |1|R: Dragons you control get +1/+0 until end of turn. */
	check_legend_rule(player, card, event);
	if(	trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_DRAGON;
		test.not_me = 1;
		test.type_flag = F1_NO_TOKEN;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DRAGON, &token);
		token.pow = token.tou = 5;
		token.color_forced = COLOR_TEST_RED;
		generate_token(&token);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		pump_subtype_until_eot(player, card, player, SUBTYPE_DRAGON, 1, 0, 0, 0);

	return generic_activated_ability(player, card, event, 0, MANACOST_XR(1,1), 0, NULL, NULL);
}

	/* Lena, Selfless Champion	|4|W|W
	 * Legendary Creature - Human Knight 3/3
	 * When ~ enters the battlefield, create a 1/1 |Swhite Soldier creature token for each nontoken creature you control.
	 * Sacrifice ~: Creatures you control with power less than ~'s power gain indestructible until end of turn. */

	/* Leonin Vanguard	|W
	 * Creature - Cat Soldier 1/1
	 * At the beginning of combat on your turn, if you control three or more creatures, ~ gets +1/+1 until end of turn and you gain 1 life. */

int card_leonin_warleader(int player, int card, event_t event){
	/* Leonin Warleader	|2|W|W
	 * Creature - Cat Soldier 4/4
	 * Whenever ~ attacks, create two 1/1 |Swhite Cat creature tokens with lifelink that are tapped and attacking. */
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CAT, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.qty = 2;
		token.s_key_plus = SP_KEYWORD_LIFELINK;
		token.action = TOKEN_ACTION_ATTACKING;
		generate_token(&token);
	}

	return 0;
}

	/* Lich's Caress	|3|B|B
	 * Sorcery
	 * Destroy target creature. You gain 3 life. */

int card_lightning_mare(int player, int card, event_t event){
	/* Lightning Mare	|R|R
	 * Creature - Elemental Horse 3/1
	 * This spell can't be countered.
	 * ~ can't be blocked by |Sblue creatures.
	 * |1|R: ~ gets +1/+0 until end of turn. */
	cannot_be_countered(player, card, event);

	if (event == EVENT_BLOCK_LEGALITY && attacking_card_controller== player && attacking_card == card
			&& (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLUE)))
		event_result = 1;

	if (event == EVENT_POW_BOOST ){
		int amt = 0;
		if( ! has_mana_for_activated_ability(player, card, MANACOST_XR(1,1)) ){
			return 0;
		}
		int cless = get_cost_mod_for_activated_abilities(player, card, MANACOST_X(1));
		while( has_mana_for_activated_ability(player, card, MANACOST_XR(cless * amt, 1)) ){
				amt++;
		}
		return amt;
	}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XR(1,1), 1, 0);
}

static int test_not_in_array4(int iid, intptr_t arrptr, int player, int card){
  int* arr = (int*)arrptr;
  return iid != arr[0] && iid != arr[1] && iid != arr[2] && iid != arr[3];
}
int card_lilianas_contract(int player, int card, event_t event){
	/* Liliana's Contract	|3|B|B
	 * Enchantment
	 * When ~ enters the battlefield, you draw four cards and you lose 4 life.
	 * At the beginning of your upkeep, if you control four or more Demons with different names, you win the game. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 4);
		lose_life(player, 4);
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int hell[4] = {-1, -1, -1, -1};
		int demons = 0;
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_DEMON;
		test.value_for_special_selection_function = (intptr_t)hell;
		test.special_selection_function = test_not_in_array4;

		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && in_play(p, c) && new_make_test_in_play(p, c, -1, &test) ){
										hell[demons] = get_card_instance(p, c)->internal_card_id;
										demons++;
									}
								}
		);
		if( demons >= 4 )
			lose_the_game(1-player);
	}

	return global_enchantment(player, card, event);
}

	/* Liliana's Spoils	|3|B
	 * Sorcery
	 * Target opponent discards a card.
	 * Look at the top five cards of your library. You may reveal a |Sblack card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

static int liliana_mill_legacy(int player, int card, event_t event){
	enable_xtrigger_flags |= ENABLE_XTRIGGER_MILLED;
	if( xtrigger_condition() == XTRIGGER_MILLED && affect_me(player, card) && reason_for_trigger_controller == player ){
		if( trigger_cause_controller == get_card_instance(player, card)->targets[0].player ){
			if (event == EVENT_TRIGGER)
				event_result |= RESOLVE_TRIGGER_MANDATORY;

			if (event == EVENT_RESOLVE_TRIGGER){
				int zombo = 0;
				int i;
				for (i = 0; i< num_cards_milled; i++){
				if( cards_milled[i].source != -1 && has_subtype_by_id(player, cards_data[cards_milled[i].internal_card_id].id, SUBTYPE_ZOMBIE) ){
						zombo =1;
					}
				}
				if( zombo ){
					lose_life(1-player, 2);
					gain_life(player, 2);
				}
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	return 0;
}
static int liliana_reanimation_legacy(int player, int card, event_t event){
	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){

		if( event == EVENT_CAN_ACTIVATE )
		{
			int i = 0;
			while( get_grave(player)[i] != -1 ){
					if( has_subtype_by_id(player, cards_data[get_grave(player)[i]].id, SUBTYPE_ZOMBIE) &&
						is_what(-1, get_grave(player)[i], TYPE_CREATURE) )
					{
						int tr = can_legally_play_iid(player, get_grave(player)[i]);
						if( tr && has_mana_to_cast_iid(player, event, get_grave(player)[i]) ){
							if( tr == 99 ){
								return 99;
							}
							if( can_sorcery_be_played(player, event) ||
								(cards_data[get_grave(player)[i]].type & (TYPE_INSTANT | TYPE_INTERRUPT)) )
							{
								return 1;
							}
						}
					}
					i++;
			}
		}

		if( event == EVENT_ACTIVATE ){
			int playable[2][count_graveyard(player)];
			int pc = 0;
			int i = 0;
			while( get_grave(player)[i] != -1 ){
					if( has_subtype_by_id(player, cards_data[get_grave(player)[i]].id, SUBTYPE_ZOMBIE) &&
						is_what(-1, get_grave(player)[i], TYPE_CREATURE) )
					{
						int tr = can_legally_play_iid(player, get_grave(player)[i]);
						if( tr && has_mana_to_cast_iid(player, event, get_grave(player)[i]) ){
							if( can_sorcery_be_played(player, event) ||
								(cards_data[get_grave(player)[i]].type & (TYPE_INSTANT | TYPE_INTERRUPT)) )
							{
								playable[0][pc] = get_grave(player)[i];
								playable[1][pc] = i;
								pc++;
							}
						}
					}
					i++;
			}

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a Zombie card to play.");

			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
			if( selected != -1 ){
				if( charge_mana_from_id(player, -1, event, cards_data[playable[0][selected]].id) ){
					play_card_in_grave_for_free(player, selected, 1);
					cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
				}
				else{
					spell_fizzled = 1;
					return 0;
				}
			}
			else{
				spell_fizzled = 1;
				return 0;
			}
		}

		if( event == EVENT_CLEANUP ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}
int card_liliana_untouched_by_death(int player, int card, event_t event){
	/* Liliana, Untouched by Death	|2|B|B
	 * Legendary Planeswalker - Liliana (4)
	 * +1: Put the top three cards of your library into your graveyard. If at least one of them is a Zombie card, each opponent loses 2 life and you gain 2 life.
	 * -2: Target creature gets -X/-X until end of turn, where X is the number of Zombies you control.
	 * -3: You may cast Zombie cards from your graveyard this turn. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = 1-player;

	enum{
		CHOICE_MILL = 1,
		CHOICE_DEBUFF,
		CHOICE_GRAVEYARD
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int p2 = count_subtype(player, TYPE_PERMANENT, SUBTYPE_ZOMBIE)*5;
		int p3 = count_graveyard_by_subtype(player, SUBTYPE_ZOMBIE)*5;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Mill yourself", 					1,					5, 		+1,
							"Target creature gets -X/-X", 		can_target(&td),	p2, 	-2,
							"Cast Zombies from your graveyard",	1,					p3, 	-3);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DEBUFF ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_MILL ){
			int legacy = create_legacy_effect(player, card, &liliana_mill_legacy);
			get_card_instance(player, legacy)->targets[0].player = instance->parent_controller;
			mill(player, 3);
		}

		if( choice == CHOICE_DEBUFF ){
			if( valid_target(&td) ){
				int amount = count_subtype(player, -1, SUBTYPE_ZOMBIE);
				pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
												instance->targets[0].player, instance->targets[0].card, -amount, -amount);
			}
		}

		if( choice == CHOICE_GRAVEYARD )
			create_legacy_activate(player, card, &liliana_reanimation_legacy);
	}

	return planeswalker(player, card, event, 4);
}

	/* Liliana, the Necromancer	|3|B|B
	 * Legendary Planeswalker - Liliana (4)
	 * +1: Target player loses 2 life.
	 * -1: Return target creature card from your graveyard to your hand.
	 * -7: Destroy up to two target creatures. Put up to two creature cards from graveyards onto the battlefield under your control. */

	/* Loxodon Line Breaker	|2|W => 0x401000 vanilla
	 * Creature - Elephant Soldier 3/2 */

	/* Marauder's Axe	|2 => 0x200f4d0 card_torch_gauntlet
	 * Artifact - Equipment
	 * Equipped creature gets +2/+0.
	 * Equip |2 */

	/* Metamorphic Alteration	|1|U
	 * Enchantment - Aura
	 * Enchant creature
	 * As ~ enters the battlefield, choose a creature.
	 * Enchanted creature is a copy of the chosen creature. */

int card_meteor_golem(int player, int card, event_t event){
	/* Meteor Golem	|7
	 * Artifact Creature - Golem 3/3
	 * When ~ enters the battlefield, destroy target nonland permanent an opponent controls. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "Select target nonland permanent an opponent controls.", 0, 1 | GS_LITERAL_PROMPT) ){
			action_on_target(player, card, 0, ACT_KILL_DESTROY);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return 0;
}

	/* Militia Bugler	|2|W
	 * Creature - Human Soldier 2/3
	 * Vigilance
	 * When ~ enters the battlefield, look at the top four cards of your library. You may reveal a creature card with power 2 or less from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

int card_mirror_image(int player, int card, event_t event){
	/* Mirror Image	|2|U
	 * Creature - Shapeshifter 0/0
	 * You may have ~ enter the battlefield as a copy of any creature you control. */
	target_definition_t td;
	if (event == EVENT_RESOLVE_SPELL){
	  base_target_definition(player, card, &td, TYPE_CREATURE);
	  td.allowed_controller = player;
	}
	return enters_the_battlefield_as_copy_of_any(player, card, event, &td, "SELECT_A_CREATURE_YOU_CONTROL");
}

	/* Mistcaller	|U
	 * Creature - Merfolk Wizard 1/1
	 * Sacrifice ~: Until end of turn, if a nontoken creature would enter the battlefield and it wasn't cast, exile it instead. */

int card_mystic_archaeologist(int player, int card, event_t event){
	/* Mystic Archaeologist	|1|U
	 * Creature - Human Wizard 2/1
	 * |3|U|U: Draw two cards. */

	if (event == EVENT_RESOLVE_ACTIVATION){
		draw_cards(player, 2);
	}

	return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XU(3, 2), 0, NULL, NULL);
}

	/* Nexus of Fate	|5|U|U -> Time Walk + handled in deck.c & rules_engine.c
	 * Instant
	 * Take an extra turn after this one.
	 * If ~ would be put into a graveyard from anywhere, reveal ~ and shuffle it into its owner's library instead. */

int card_nicol_bolas_the_ravager(int player, int card, event_t event){
	/* Nicol Bolas, the Ravager	|1|U|B|R
	 * Legendary Creature - Elder Dragon 4/4
	 * Flying
	 * When ~ enters the battlefield, each opponent discards a card.
	 * |4|U|B|R: Exile ~, then return him to the battlefield transformed under his owner's control. Activate this ability only any time you could cast a sorcery. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		discard(1-player, 0, player);

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		exile_and_return_to_bf_transformed(get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card);

	return generic_activated_ability(player, card, event, GAA_CAN_SORCERY_BE_PLAYED, MANACOST_XUBR(4,1,1,1), 0, NULL, NULL);
}
//--TRANSFORM--
int card_nicol_bolas_the_arisen(int player, int card, event_t event){
	/* Nicol Bolas, the Arisen	""
	 * Legendary Planeswalker - Bolas (7)
	 * +2: Draw two cards.
	 * -3: ~ deals 10 damage to target creature or planeswalker.
	 * -4: Put target creature or planeswalker card from a graveyard onto the battlefield under your control.
	 * -12: Exile all but the bottom card of target player's library. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 7);
	}

	enum{
		CHOICE_DRAW = 1,
		CHOICE_DAMAGE,
		CHOICE_REANIMATE,
		CHOICE_ULTIMATE
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select a creature or planeswalker card");

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, TYPE_CREATURE );
	td_player.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int ab3 = generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Draw 2 cards",								1,										3,		+2,
							"Deal 10 damage",							can_target(&td),						5,		-3,
							"Resurrect a Creature or PW", 				ab3,									5,		-4,
							"Exile a Library",							can_target(&td_player),					10, 	-12);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_DAMAGE )
			new_pick_target(&td, "TARGET_CREATURE_OR_PLANESWALKER", 0, 1);
		if( choice == CHOICE_REANIMATE )
			generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);
		if( choice == CHOICE_ULTIMATE )
			new_pick_target(&td_player, "TARGET_PLAYER", 0, 1);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DRAW )
			draw_cards(player, 2);

		if( choice == CHOICE_DAMAGE )
			if( valid_target(&td) )
				damage_target0(player, card, 10);

		if( choice == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				reanimate_permanent(player, card, instance->targets[0].player, selected, REANIMATE_DEFAULT);
			}
		}

		if( choice == CHOICE_ULTIMATE ){
			if( validate_target(player, card, &td_player, 0) ){
				int deck = count_deck(instance->targets[0].player);
				rfg_top_n_cards_of_deck(instance->targets[0].player, deck-1);
			}
		}
	}

	return planeswalker(player, card, event, 7);
}

	/* Nightmare's Thirst	|B
	 * Instant
	 * You gain 1 life. Target creature gets -X/-X until end of turn, where X is the amount of life you gained this turn. */

	/* Novice Knight	|W
	 * Creature - Human Knight 2/3
	 * Defender
	 * As long as ~ is enchanted or equipped, it can attack as though it didn't have defender. */

	/* Onakke Ogre	|2|R => 0x401000 vanilla
	 * Creature - Ogre Warrior 4/2 */

int card_one_with_the_machine(int player, int card, event_t event){
	/* One with the Machine	|3|U
	 * Sorcery
	 * Draw cards equal to the highest converted mana cost among artifacts you control. */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (get_highest_cmc(player, TYPE_ARTIFACT) * 12);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, get_highest_cmc(player, TYPE_ARTIFACT));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int open_the_graves_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_OPEN_THE_GRAVES ){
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
		int amount = BYTE0(result);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.qty = amount;
		generate_token(&token);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_open_the_graves(int player, int card, event_t event){
	/* Open the Graves	|3|B|B
	 * Enchantment
	 * Whenever a nontoken creature you control dies, create a 2/2 |Sblack Zombie creature token. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == open_the_graves_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &open_the_graves_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && get_card_instance(player, card)->kill_code <= 0 ){
		int amount = BYTE0(result);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.qty = amount;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

	/* Ox	""(token)
	 * Creature - Ox 2/4 */

int palladia_mors_legacy(int player, int card, event_t event){
	card_instance_t* instance = get_card_instance(player, card);
	special_abilities(instance->damage_target_player, instance->damage_target_card, event, SP_KEYWORD_HEXPROOF, player, card);
	if( damage_dealt_by_me_arbitrary(instance->targets[0].player, instance->targets[0].card, event, 0, player, card) )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_palladia_mors_the_ruiner(int player, int card, event_t event){
	/* Palladia-Mors, the Ruiner	|3|R|G|W
	 * Legendary Creature - Elder Dragon 6/6
	 * Flying, vigilance, trample
	 * ~ has hexproof if it hasn't dealt damage yet. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		create_targetted_legacy_effect_no_repeat(player, card, &palladia_mors_legacy, player, card);
	}

	return 0;
}

static int patient_rebuilding_legacy(int player, int card, event_t event){
	enable_xtrigger_flags |= ENABLE_XTRIGGER_MILLED;
	if( xtrigger_condition() == XTRIGGER_MILLED && affect_me(player, card) && reason_for_trigger_controller == player ){
		card_instance_t *instance = get_card_instance(player, card);
		if( trigger_cause_controller == instance->targets[0].player ){
			if (event == EVENT_TRIGGER)
				event_result |= RESOLVE_TRIGGER_MANDATORY;

			if (event == EVENT_RESOLVE_TRIGGER){
				int zombo = 0;
				int i;
				for (i = 0; i< num_cards_milled; i++){
					if( cards_milled[i].source != -1 && is_what(-1,  cards_milled[i].internal_card_id, TYPE_LAND) ){
						zombo++;
					}
				}
				if( zombo ){
					draw_cards(player, zombo);
				}
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	return 0;
}
int card_patient_rebuilding(int player, int card, event_t event){
	/* Patient Rebuilding	|3|U|U
	 * Enchantment
	 * At the beginning of your upkeep, target opponent puts the top three cards of their library into their graveyard, then you draw a card for each land card put into that graveyard this way. */
	upkeep_trigger_ability(player, card, event, player);
	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allowed_controller = 1-player;
		if( can_target(&td) && new_pick_target(&td, "TARGET_OPPONENT", 0, 1) ){
			card_instance_t* instance = get_card_instance(player, card);
			int legacy = create_legacy_effect(player, card, &patient_rebuilding_legacy);
			get_card_instance(player, legacy)->targets[0].player = instance->targets[0].player;
			mill(instance->targets[0].player, 3);
		}
	}

	return global_enchantment(player, card, event);
}

int card_plague_mare(int player, int card, event_t event){
	/* Plague Mare	|1|B|B
	 * Creature - Nightmare Horse 2/2
	 * ~ can't be blocked by |Swhite creatures.
	 * When ~ enters the battlefield, creatures your opponents control get -1/-1 until end of turn. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		pump_subtype_until_eot(player, card, 1-player, -1, -1, -1, 0, 0);
	}

	if (event == EVENT_BLOCK_LEGALITY && attacking_card_controller== player && attacking_card == card
			&& (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)))
		event_result = 1;

	return 0;
}

static int pta_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_POISON_TIP_ARCHER ){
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
				count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for (; amount > 0; --amount){	// so things triggering see multiple instances
			lose_life(1-player,  1);
		}
			kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

	int card_poison_tip_archer(int player, int card, event_t event){
	/* Poison-Tip Archer	|2|B|G
	 * Creature - Elf Archer 2/3
	 * Reach
	 * Deathtouch
	 * Whenever another creature dies, each opponent loses 1 life. */

	deathtouch(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == pta_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &pta_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && ! affect_me(player, card) ){
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			for (; amount > 0; --amount){	// so things triggering see multiple instances
				lose_life(1-player,  1);
			}
		}
	}

	return 0;
}

	/* Prodigious Growth	|4|G|G
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +7/+7 and has trample. */

int card_psychic_corrosion(int player, int card, event_t event){
	/* Psychic Corrosion	|2|U
	 * Enchantment
	 * Whenever you draw a card, each opponent puts the top two cards of their library into their graveyard. */
	if( card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) )
		mill(1-player, 2);
	return global_enchantment(player, card, event);
}

	/* Psychic Symbiont	|4|U|B
	 * Creature - Nightmare Horror 3/3
	 * Flying
	 * When ~ enters the battlefield, target opponent discards a card and you draw a card. */

	/* Ravenous Harpy	|2|B
	 * Creature - Harpy 1/2
	 * Flying
	 * |1, Sacrifice another creature: Put a +1/+1 counter on ~. */

int card_regal_bloodlord(int player, int card, event_t event){
	/* Regal Bloodlord	|3|W|B
	 * Creature - Vampire Soldier 2/4
	 * Flying
	 * At the beginning of each end step, if you gained life this turn, create a 1/1 |Sblack Bat creature token with flying. */
	if( get_trap_condition(player, TRAP_LIFE_GAINED) && eot_trigger(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_BAT, &token);
		token.pow = token.tou = 1;
		generate_token(&token);
	}

	return 0;
}

int card_remorseful_cleric(int player, int card, event_t event){
	/* Remorseful Cleric	|1|W
	 * Creature - Spirit Cleric 2/1
	 * Flying
	 * Sacrifice ~: Exile all cards from target player's graveyard. */
	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t* instance = get_card_instance(player, card);

	int rval = generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_PLAYER");
	if (event == EVENT_ACTIVATE && IS_AI(player)){
		int tgt = instance->targets[0].player;
		int mod = 2 * count_graveyard_by_type(tgt, TYPE_ARTIFACT | TYPE_SORCERY | TYPE_CREATURE) + count_graveyard(tgt) - 30;
		if (tgt == player)
			mod -= 128;

		if (player == 1)
			ai_modifier += mod;
		else
			ai_modifier -= mod;
	}

	if (event == EVENT_RESOLVE_ACTIVATION)
		rfg_whole_graveyard(instance->targets[0].player);

  return rval;
}

int card_resplendent_angel(int player, int card, event_t event){
	/* Resplendent Angel	|1|W|W
	 * Creature - Angel 3/3
	 * Flying
	 * At the beginning of each end step, if you gained 5 or more life this turn, create a 4/4 |Swhite Angel creature token with flying and vigilance.
	 * |3|W|W|W: Until end of turn, ~ gets +2/+2 and gains lifelink. */
	if( get_trap_condition(player, TRAP_LIFE_GAINED) > 4 && eot_trigger(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ANGEL, &token);
		token.s_key_plus = SP_KEYWORD_VIGILANCE;
		generate_token(&token);
	}
	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		pump_ability_until_eot(player, card, get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card, 2, 2, 0, SP_KEYWORD_LIFELINK);

	return generic_activated_ability(player, card, event, 0, MANACOST_XW(3, 3), 0, NULL, NULL);
}

int card_revitalize(int player, int card, event_t event){
	/* Revitalize	|1|W
	 * Instant
	 * You gain 3 life.
	 * Draw a card. */
	if( event == EVENT_RESOLVE_SPELL ){
		gain_life(player, 3);
		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/* Rhox Oracle	|4|G => 0x2003c4d card_carven_caryatid
	 * Creature - Rhino Monk 4/2
	 * When ~ enters the battlefield, draw a card. */

	/* Riddlemaster Sphinx	|4|U|U
	 * Creature - Sphinx 5/5
	 * Flying
	 * When ~ enters the battlefield, you may return target creature an opponent controls to its owner's hand. */

	/* Root Snare	|1|G
	 * Instant
	 * Prevent all combat damage that would be dealt this turn. */

int card_runic_armasaur(int player, int card, event_t event){
	/* Runic Armasaur	|1|G|G
	 * Creature - Dinosaur 2/5
	 * Whenever an opponent activates an ability of a creature or land that isn't a mana ability, you may draw a card. */
	if( (event == EVENT_PLAY_ABILITY || event == EVENT_TAPPED_TO_PLAY_ABILITY) &&
		affected_card_controller == 1-player &&
		is_what(affected_card_controller, affected_card, TYPE_LAND | TYPE_CREATURE) &&
		(!(cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].extra_ability & EA_MANA_SOURCE) ||
			(tapped_for_mana_color < 0))
		){
		if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
				draw_some_cards_if_you_want(player, card, player, 1);
		}
	}

	return 0;
}

	/* Rustwing Falcon	|W => 0x401000 vanilla
	 * Creature - Bird 1/2
	 * Flying */

int card_sai_master_thopterist(int player, int card, event_t event){
	/* Sai, Master Thopterist	|2|U
	 * Legendary Creature - Human Artificer 1/4
	 * Whenever you cast an artifact spell, create a 1/1 colorless Thopter artifact creature token with flying.
	 * |1|U, Sacrifice two artifacts: Draw a card. */
	check_legend_rule(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ARTIFACT, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_THOPTER, &token);
		token.pow = token.tou = 1;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test;
	default_test_definition(&test, TYPE_ARTIFACT);
	test.qty = 2;

	if( event == EVENT_RESOLVE_ACTIVATION )
		draw_a_card(player);

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XU(1,1), 0, NULL, "SACRIFICE_ARTIFACT", 0, &test, 0);
}

	/* Salvager of Secrets	|3|U|U => 0x2006614 card_archaeomancer
	 * Creature - Merfolk Wizard 2/2
	 * When ~ enters the battlefield, return target instant or sorcery card from your graveyard to your hand. */

	/* Sarkhan's Dragonfire	|3|R|R
	 * Sorcery
	 * ~ deals 3 damage to any target.
	 * Look at the top five cards of your library. You may reveal a |Sred card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

int card_sarkhans_unsealing(int player, int card, event_t event){
	/* Sarkhan's Unsealing	|3|R
	 * Enchantment
	 * Whenever you cast a creature spell with power 4, 5, or 6, ~ deals 4 damage to any target.
	 * Whenever you cast a creature spell with power 7 or greater, ~ deals 4 damage to each opponent and each creature and planeswalker they control. */
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.power = 3;
		test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){
		int pow = get_power(trigger_cause_controller, trigger_cause);
		if( pow < 7 ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
			td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
			td.allow_cancel = 0;
			if( can_target(&td) && new_pick_target(&td, "TARGET_ANY", 0, 0) )
				damage_target0(player, card, 4);
			get_card_instance(player, card)->number_of_targets = 0;
		}
		else{
			new_damage_all(player, card, 1-player, 4, NDA_ALL_CREATURES | NDA_PLAYER_TOO | NDA_ALL_PWS, NULL);
		}
	}

	return global_enchantment(player, card, event);
}

	/* Sarkhan's Whelp	|2|R
	 * Creature - Dragon 2/2
	 * Flying
	 * Whenever you activate an ability of a Sarkhan planeswalker, ~ deals 1 damage to any target. */

	/* Sarkhan, Dragonsoul	|4|R|R
	 * Legendary Planeswalker - Sarkhan (5)
	 * +2: ~ deals 1 damage to each opponent and each creature your opponents control.
	 * -3: ~ deals 4 damage to target player or planeswalker.
	 * -9: Search your library for any number of Dragon creature cards, put them onto the battlefield, then shuffle your library. */

	/* Sarkhan, Fireblood	|1|R|R
	 * Legendary Planeswalker - Sarkhan (3)
	 * +1: You may discard a card. If you do, draw a card.
	 * +1: Add two mana in any combination of colors. Spend this mana only to cast Dragon spells.
	 * -7: Create four 5/5 |Sred Dragon creature tokens with flying. */

	/* Satyr Enchanter	|1|G|W -> Argothian Enchantress
	 * Creature - Satyr Druid 2/2
	 * Whenever you cast an enchantment spell, draw a card. */

	/* Scholar of Stars	|3|U
	 * Creature - Human Artificer 3/2
	 * When ~ enters the battlefield, if you control an artifact, draw a card. */

	/* Serra's Guardian	|4|W|W (== Gnarled Grovestrider from Crimson Vow, but that's not in)
	 * Creature - Angel 5/5
	 * Flying
	 * Vigilance
	 * Other creatures you control have vigilance. */

int card_shield_mare(int player, int card, event_t event){
	/* Shield Mare	|1|W|W
	 * Creature - Horse 2/3
	 * ~ can't be blocked by |Sred creatures.
	 * When ~ enters the battlefield or becomes the target of a spell or ability an opponent controls, you gain 3 life. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		gain_life(player, 3);

	if (in_play(player, card) && !is_humiliated(player, card, AL_TRIG) &&
		becomes_target_of_spell_or_effect(player, card, event, player, card, 1-player)){
		gain_life(player, 3);
	}
	if (event == EVENT_BLOCK_LEGALITY && attacking_card_controller== player && attacking_card == card
			&& (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_RED)))
		event_result = 1;
	return 0;
}

	/* Siegebreaker Giant	|3|R|R (== Chainwhip Cyclops from War of the Spark and Lambholt Harrier from Midnight Hunt, but neither of those are in)
	 * Creature - Giant Warrior 6/3
	 * Trample
	 * |3|R: Target creature can't block this turn. */

	/* Sigiled Sword of Valeron	|3
	 * Artifact - Equipment
	 * Equipped creature gets +2/+0, has vigilance, and is a Knight in addition to its other types.
	 * Whenever equipped creature attacks, create a 2/2 |Swhite Knight creature token with vigilance that's attacking.
	 * Equip |3 */

	/* Silverbeak Griffin	|W|W => 0x401000 vanilla
	 * Creature - Griffin 2/2
	 * Flying */

	/* Skalla Wolf	|3|G|G
	 * Creature - Wolf Spirit 3/3
	 * When ~ enters the battlefield, look at the top five cards of your library. You may reveal a |Sgreen card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

	/* Skeleton Archer	|3|B => 0x2006a79 card_sparkmage_apprentice
	 * Creature - Skeleton Archer 3/3
	 * When ~ enters the battlefield, it deals 1 damage to any target. */

	/* Skilled Animator	|2|U
	 * Creature - Human Artificer 1/3
	 * When ~ enters the battlefield, target artifact you control becomes an artifact creature with base power and toughness 5/5 for as long as ~ remains on the battlefield. */

	/* Skyrider Patrol	|2|G|U
	 * Creature - Elf Scout 2/3
	 * Flying
	 * At the beginning of combat on your turn, you may pay |G|U. When you do, put a +1/+1 counter on another target creature you control, and that creature gains flying until end of turn. */

	/* Skyscanner	|3 -> Carven Caryatid
	 * Artifact Creature - Thopter 1/1
	 * Flying
	 * When ~ enters the battlefield, draw a card. */

	/* Sovereign's Bite	|1|B
	 * Sorcery
	 * Target player loses 3 life and you gain 3 life. */

	/* Sparktongue Dragon	|3|R|R
	 * Creature - Dragon 3/3
	 * Flying
	 * When ~ enters the battlefield, you may pay |2|R. When you do, it deals 3 damage to any target. */

	/* Spit Flame	|2|R
	 * Instant
	 * ~ deals 4 damage to target creature.
	 * Whenever a Dragon enters the battlefield under your control, you may pay |R. If you do, return ~ from your graveyard to your hand. */

	/* Star-Crowned Stag	|3|W => 0x200aa8e card_master_of_diversion
	 * Creature - Elk 3/3
	 * Whenever ~ attacks, tap target creature defending player controls. */

int card_stitchers_supplier(int player, int card, event_t event){
	/* Stitcher's Supplier	|B
	 * Creature - Zombie 1/1
	 * When ~ enters the battlefield or dies, put the top three cards of your library into your graveyard. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		mill(player, 3);
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		mill(player, 3);

	return 0;
}

	/* Strangling Spores	|3|B => 0x200cccb card_last_gasp
	 * Instant
	 * Target creature gets -3/-3 until end of turn. */

	/* Suncleanser	|1|W
	 * Creature - Human Cleric 1/4
	 * When ~ enters the battlefield, choose one -
	 * * Remove all counters from target creature. It can't have counters put on it for as long as ~ remains on the battlefield.
	 * * Target opponent loses all counters. That player can't get counters for as long as ~ remains on the battlefield. */

	/* Supreme Phantom	|1|U
	 * Creature - Spirit 1/3
	 * Flying
	 * Other Spirits you control get +1/+1. */

int card_surge_mare(int player, int card, event_t event){
	/* Surge Mare	|U|U
	 * Creature - Horse Fish 0/5
	 * ~ can't be blocked by |Sgreen creatures.
	 * Whenever ~ deals damage to an opponent, you may draw a card. If you do, discard a card.
	 * |1|U: ~ gets +2/-2 until end of turn. */
	if (damage_dealt_by_me(player, card, event, DDBM_TRIGGER_OPTIONAL | DDBM_MUST_DAMAGE_OPPONENT)
				&& can_draw_cards_as_cost(player, 1)){
		draw_a_card(player);
		discard(player, 0, player);
	}

	if (event == EVENT_BLOCK_LEGALITY && attacking_card_controller== player && attacking_card == card
			&& (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_GREEN)))
		event_result = 1;

	if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST){
		int amt = 0;
		if( ! has_mana_for_activated_ability(player, card, MANACOST_XU(1,1)) ){
			return 0;
		}
		int cless = get_cost_mod_for_activated_abilities(player, card, MANACOST_X(1));
		while( has_mana_for_activated_ability(player, card, MANACOST_XU(cless * amt, 1)) ){
				amt++;
		}
		return event == EVENT_POW_BOOST ? amt*2 : amt*-2;
	}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XU(1,1), 2, -2);
}

int card_suspicious_bookcase(int player, int card, event_t event){
	/* Suspicious Bookcase	|2
	 * Artifact Creature - Wall 0/4
	 * Defender
	 * |3, |T: Target creature can't be blocked this turn. */

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		target_t t0 = get_card_instance(player, card)->targets[0];
		pump_ability_until_eot(player, card, t0.player, t0.card, 0,0, KEYWORD_0, SP_KEYWORD_UNBLOCKABLE);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(3), 0,
									 &td, "TARGET_CREATURE");
}

	/* Take Vengeance	|1|W --> Assassinate
	 * Sorcery
	 * Destroy target tapped creature. */

	/* Talons of Wildwood	|1|G
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +1/+1 and has trample.
	 * |2|G: Return ~ from your graveyard to your hand. */

	/* Tezzeret's Gatebreaker	|4
	 * Artifact
	 * When ~ enters the battlefield, look at the top five cards of your library. You may reveal a |Sblue or artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	 * |5|U, |T, Sacrifice ~: Creatures you control can't be blocked this turn. */

	/* Tezzeret's Strider	|3
	 * Artifact Creature - Golem 3/1
	 * As long as you control a Tezzeret planeswalker, ~ has menace. */

int card_tezzeret_artifice_master_emblem(int player, int card, event_t event){
	/* Tezzeret, Artifice Master Emblem	""
	 * Emblem - Tezzeret
	 * At the beginning of your end step, search your library for a permanent card, put it onto the battlefield, then shuffle your library. */
	if( current_turn == player && ! is_humiliated(player, card, AL_TRIG) && eot_trigger(player, card, event) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, "Select a permanent card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
	}
	return 0;
}
int card_tezzeret_artifice_master(int player, int card, event_t event){
	/* Tezzeret, Artifice Master	|3|U|U
	 * Legendary Planeswalker - Tezzeret (5)
	 * +1: Create a 1/1 colorless Thopter artifact creature token with flying.
	 * 0: Draw a card. If you control three or more artifacts, draw two cards instead.
	 * -9: You get an emblem with "At the beginning of your end step, search your library for a permanent card, put it onto the battlefield, then shuffle your library." */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_THOPTER = 1,
		CHOICE_DRAW,
		CHOICE_EMBLEM
	};


	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Create a Thopter", 	1,	10, 	+1,
							"Draw", 				1,	10, 	0,
							"Emblem", 				1,	100, 	-9);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_THOPTER ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_THOPTER, &token);
			token.pow = token.tou = 1;
			token.key_plus = KEYWORD_FLYING;
			generate_token(&token);
		}

		if( choice == CHOICE_DRAW ){
			draw_cards(player, metalcraft(player, card) ? 2 : 1);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_TEZZERET_ARTIFICE_MASTER_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 5);
}

	/* Tezzeret, Cruel Machinist	|4|U|U
	 * Legendary Planeswalker - Tezzeret (4)
	 * +1: Draw a card.
	 * 0: Until your next turn, target artifact you control becomes a 5/5 creature in addition to its other types.
	 * -7: Put any number of cards from your hand onto the battlefield face down. They're 5/5 artifact creatures. */

	/* Thorn Lieutenant	|1|G
	 * Creature - Elf Warrior 2/3
	 * Whenever ~ becomes the target of a spell or ability an opponent controls, create a 1/1 |Sgreen Elf Warrior creature token.
	 * |5|G: ~ gets +4/+4 until end of turn. */

	/* Thud	|R => 0x2002654 card_fling
	 * Sorcery
	 * As an additional cost to cast this spell, sacrifice a creature.
	 * ~ deals damage equal to the sacrificed creature's power to any target. */

int card_transmogrifying_wand(int player, int card, event_t event){
	/* Transmogrifying Wand	|3
	 * Artifact
	 * ~ enters the battlefield with three charge counters on it.
	 * |1, |T, Remove a charge counter from ~: Destroy target creature. Its controller creates a 2/4 |Swhite Ox creature token. Activate this ability only any time you could cast a sorcery. */
	enters_the_battlefield_with_counters(player, card, event, COUNTER_CHARGE, 3);

	if( ! IS_GAA_EVENT(event) )
	return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_OX, &token);
			token.t_player = instance->targets[0].player;
			generate_token(&token);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1)	, GVC_COUNTER(COUNTER_CHARGE), &td, "TARGET_CREATURE");
}

	/* Trusty Packbeast	|2|W
	 * Creature - Beast 2/3
	 * When ~ enters the battlefield, return target artifact card from your graveyard to your hand. */

	/* Two-Headed Zombie	|3|B   => Ripscale Predator 2009977
	 * Creature - Zombie 4/2
	 * Menace */

int card_uncomfortable_chill(int player, int card, event_t event){
	/* Uncomfortable Chill	|2|U
	 * Instant
	 * Creatures your opponents control get -2/-0 until end of turn.
	 * Draw a card. */
	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, 1-player, -1, -2, 0, 0, 0);
		draw_cards(player, 1);
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

	/* Ursine Champion	|1|G
	 * Creature - Human Berserker 2/2
	 * |5|G: ~ gets +3/+3 and becomes a Bear Berserker until end of turn. Activate this ability only once each turn. */

int card_vaevictis_asmadi_the_dire(int player, int card, event_t event){
	/* Vaevictis Asmadi, the Dire	|3|B|R|G
	 * Legendary Creature - Elder Dragon 6/6
	 * Flying
	 * Whenever ~ attacks, for each player, choose target permanent that player controls. Those players sacrifice those permanents. Each player who sacrificed a permanent this way reveals the top card of their library, then puts it onto the battlefield if it's a permanent card. */
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t *instance = get_card_instance( player, card);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allow_cancel = 0;
		APNAP(p,{
					td.allowed_controller = p;
					char buffer[75];
					scnprintf(buffer, 75, p == player ? "Select target permanent you control." : "Select target permanent your opponent controls.");
					if( can_target(&td) )
						new_pick_target(&td, buffer, p, GS_LITERAL_PROMPT);
				}
		);
		APNAP(p,{
					td.allowed_controller = p;
					if( validate_target(player, card, &td, p) ){
						kill_card(instance->targets[p].player, instance->targets[p].card, KILL_SACRIFICE);
						int *deck = deck_ptr[instance->targets[p].player];
						if( deck[0] != -1 ){
							reveal_card_iid(player, card, deck[0]);
							if( is_what(-1, deck[0], TYPE_PERMANENT) ){
								put_into_play_a_card_from_deck(instance->targets[p].player, instance->targets[p].player, 0);
							}
						}
					}
				}
		);
	}

	return 0;
}

	/* Valiant Knight	|3|W
	 * Creature - Human Knight 3/4
	 * Other Knights you control get +1/+1.
	 * |3|W|W: Knights you control gain double strike until end of turn. */

int card_vampire_neonate(int player, int card, event_t event){
	/* Vampire Neonate	|B
	 * Creature - Vampire 0/3
	 * |2, |T: Each opponent loses 1 life and you gain 1 life. */

	if (event == EVENT_RESOLVE_ACTIVATION){
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

	/* Vampire Sovereign	|3|B|B
	 * Creature - Vampire 3/4
	 * Flying
	 * When ~ enters the battlefield, target opponent loses 3 life and you gain 3 life. */

int card_viashino_pyromancer(int player, int card, event_t event){
	/* Viashino Pyromancer	|1|R
	 * Creature - Viashino Wizard 2/1
	 * When ~ enters the battlefield, it deals 2 damage to target player or planeswalker. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER", 0, 0) ){
			damage_target0(player, card, 2);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

	/* Vigilant Baloth	|3|G|G => 0x200c122 card_serra_angel
	 * Creature - Beast 5/5
	 * Vigilance */

int card_vine_mare(int player, int card, event_t event){
	/* Vine Mare	|2|G|G
	 * Creature - Elemental Horse 5/3
	 * Hexproof
	 * ~ can't be blocked by |Sblack creatures. */
	hexproof(player, card, event);
	if (event == EVENT_BLOCK_LEGALITY && attacking_card_controller== player && attacking_card == card
			&& (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK)))
		event_result = 1;

	return 0;
}

static const char* is_artifact_or_enchantment_or_flying_creature(int who_chooses, int player, int card, int unused_source_player, int unused_source_card){
	if( is_what(player, card, TYPE_ARTIFACT | TYPE_ENCHANTMENT) ){
		return NULL;
	}
	if( is_what(player, card, TYPE_CREATURE) && check_for_ability(player, card, KEYWORD_FLYING) ){
		return NULL;
	}
	return "must be an artifact, enchantment, or creature with flying.";
}
int card_vivien_reid_emblem(int player, int card, event_t event){
	/* Vivien Reid Emblem	""
	 * Emblem - Vivien
	 * Creatures you control get +2/+2 and have vigilance, trample, and indestructible. */
	boost_subtype(player, card, event, -1, 2, 2, KEYWORD_TRAMPLE, SP_KEYWORD_VIGILANCE | SP_KEYWORD_INDESTRUCTIBLE, BCT_CONTROLLER_ONLY);
	return 0;
}
int card_vivien_reid(int player, int card, event_t event){
	/* Vivien Reid	|3|G|G
	 * Legendary Planeswalker - Vivien (5)
	 * +1: Look at the top four cards of your library. You may reveal a creature or land card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	 * -3: Destroy target artifact, enchantment, or creature with flying.
	 * -8: You get an emblem with "Creatures you control get +2/+2 and have vigilance, trample, and indestructible." */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
    td.extra = target_predicate_extra(is_artifact_or_enchantment_or_flying_creature);
    td.special = TARGET_SPECIAL_EXTRA_FUNCTION;

	enum{
		CHOICE_LIBRARY = 1,
		CHOICE_DESTROY,
		CHOICE_EMBLEM
	};


	if( event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Look at the top cards of your library", 	1, 					5, 		+1,
							"Destroy target", 							can_target(&td), 	10, 	-3,
							"Create an Emblem", 						1,					15, 	-8);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DESTROY ){
			new_pick_target(&td, "Choose target artifact, enchantment, or creature with flying", -1, GS_LITERAL_PROMPT);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_LIBRARY ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND | TYPE_CREATURE, "Select a creature or land card.");
			reveal_top_cards_of_library_and_choose(player, card, player, 4, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		}

		if( choice == CHOICE_DESTROY ){
			if( valid_target(&td) )
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_VIVIEN_REID_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 5);
}
	/* Vivien of the Arkbow	|4|G|G
	 * Legendary Planeswalker - Vivien (5)
	 * +2: Put two +1/+1 counters on up to one target creature.
	 * -3: Target creature you control deals damage equal to its power to target creature you don't control.
	 * -9: Creatures you control get +4/+4 and gain trample until end of turn. */

	/* Vivien's Invocation	|5|G|G
	 * Sorcery
	 * Look at the top seven cards of your library. You may put a creature card from among them onto the battlefield. Put the rest on the bottom of your library in a random order. When a creature is put onto the battlefield this way, it deals damage equal to its power to target creature an opponent controls. */

	/* Vivien's Jaguar	|2|G
	 * Creature - Cat Spirit 3/2
	 * Reach
	 * |2|G: Return ~ from your graveyard to your hand. Activate this ability only if you control a Vivien planeswalker. */

int card_volley_veteran(int player, int card, event_t event){
	/* Volley Veteran	|3|R
	 * Creature - Goblin Warrior 4/2
	 * When ~ enters the battlefield, it deals damage to target creature an opponent controls equal to the number of Goblins you control. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		if (can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, 0)){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_PERMANENT, "");
			test.subtype = SUBTYPE_GOBLIN;

			damage_target0(player, card,
						   check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test));
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

	/* Wall of Mist	|1|U => 0x401000 vanilla
	 * Creature - Wall 0/5
	 * Defender */

	/****************************
	 * 2018 Christmas Gift Pack *
	 ****************************/

	/* Angelic Guardian	|4|W|W
	 * Creature - Angel 5/5
	 * Flying
	 * Whenever one or more creatures you control attack, they gain indestructible until end of turn. */

	/* Angler Turtle	|5|U|U
	 * Creature - Turtle 5/7
	 * Hexproof
	 * Creatures your opponents control attack each combat if able. */

int card_vengeant_vampire(int player, int card, event_t event){
	/* Vengeant Vampire	|4|B|B
	 * Creature - Vampire 4/4
	 * Lifelink
	 * When ~ dies, destroy target creature an opponent controls and you gain 4 life. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target creature an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			action_on_target(player, card, 0, ACT_KILL_DESTROY);
			gain_life(player, 4);
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

	/* Immortal Phoenix	|4|R|R => 0x2009602 card_endless_cockroaches
	 * Creature - Phoenix 5/3
	 * Flying
	 * When ~ dies, return it to its owner's hand. */

int card_rampaging_brontodon(int player, int card, event_t event){
	/* Rampaging Brontodon	|5|G|G
	 * Creature - Dinosaur 7/7
	 * Trample
	 * Whenever ~ attacks, it gets +1/+1 until end of turn for each land you control. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "");

		int n = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
		pump_until_eot(player, card, player, card, n, n);
	}
	return 0;
}
