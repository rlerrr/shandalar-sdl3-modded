#include "manalink.h"
#include "../graveyard_deaths.h"

static int is_historic_by_internal_id(int iid, intptr_t unused, int player, int card){
	return ((cards_data[iid].type & TYPE_ARTIFACT) || (is_legendary(-1, iid) || has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_SAGA)));
}

static int is_historic(int iid, intptr_t unused, int player, int card){
	return is_what(player, card, TYPE_ARTIFACT) || is_legendary(player, card) || has_subtype(player, card, SUBTYPE_SAGA);
}

static void cast_historic_spell(int player, int card, event_t event, int trigger_mode){
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller &&
		(is_what(trigger_cause_controller, trigger_cause, TYPE_ARTIFACT) || is_legendary(trigger_cause_controller, trigger_cause) || has_subtype(trigger_cause_controller, trigger_cause, SUBTYPE_SAGA))
	  ){
		sp_ability_trigger(player, event, trigger_mode, TYPE_ANY, NULL, player, card);	
	}
}

static int dominaria_memorial(int player, int card, event_t event,
						 int x, int b, int u, int g, int r, int w,
						 int target_in_grave,
						 const char* label, int ai,
						 target_definition_t* td, const char* prompt,
						 void (*impl)(int, int, target_definition_t*)){	//appropriated from battle_for_zendikar.c > blighted_land()

  if (IS_ACTIVATING(event))
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");
	  enum
	  {
		CHOICE_MANA = 1,
		CHOICE_SACRIFICE_FOR_EFFECT
	  } choice = DIALOG(player, card, event,
						DLG_AUTOCHOOSE_IF_1, paying_mana() ? DLG_NO_DISPLAY_FOR_AI : DLG_NO_OP,
						"Produce mana",
							mana_producer(player, card, EVENT_CAN_ACTIVATE),
							paying_mana(),
						label,
							/* This calls generic_activated_ability() and charges mana manually instead of using a DLG_MANA() clause because both this and its
							 * mana ability have T in their costs */
							!paying_mana() && ( target_in_grave ? 	generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE,
																		GAA_UNTAPPED|GAA_SACRIFICE_ME, x+1,b,u,g,r,w, 0, NULL, prompt, 0, &test, GS_GRAVE_RECYCLER) :
																	generic_activated_ability(player, card, EVENT_CAN_ACTIVATE,
																		GAA_UNTAPPED|GAA_SACRIFICE_ME|(td ? GAA_CAN_TARGET : 0),
																		x+1,b,u,g,r,w, 0, td, prompt) ),
							landsofcolor_controlled[player][COLOR_ANY] - 6);
	  if (event == EVENT_CAN_ACTIVATE)
		return choice;
	  else if (choice == 0)	// cancelled
		return 0;
	  else if (choice == CHOICE_SACRIFICE_FOR_EFFECT)
		{
		  if (event == EVENT_ACTIVATE)
			{
			  add_state(player, card, STATE_TAPPED);
			  charge_mana_for_activated_ability(player, card, x,b,u,g,r,w);
			  if( target_in_grave && cancel != 1)
				{
				  if( ! select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &test, 0) ){
						spell_fizzled = 1;
						return 0;
					}
				}
			  else if (td && cancel != 1)
				{
				  card_instance_t* inst = get_card_instance(player, card);
				  if (td->zone == TARGET_ZONE_PLAYERS && td->allowed_controller == 1-player)
					{	// As usual, don't prompt for "target opponent", just do it.
					  inst->targets[0].player = 1-player;
					  inst->targets[0].card = -1;
					  inst->number_of_targets = 1;
					}
				  else
					{
					  inst->number_of_targets = 0;
					  pick_target(td, prompt);
					}
				}

			  if (cancel != 1)
				kill_card(player, card, KILL_SACRIFICE);
			  else
				remove_state(player, card, STATE_TAPPED);
			  tapped_for_mana_color = -1;
			}
		  else if (event == EVENT_RESOLVE_ACTIVATION)
			(*impl)(player, card, td);

		  return 0;
		}
	  // else fall through to mana_producer below
	}

  return mana_producer_tapped(player, card, event);
}

int saga(int player, int card, event_t event, int chapters){
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		++hack_silent_counters;
		add_counters(player, card, player, card, COUNTER_LORE, 1);
		--hack_silent_counters;
		get_card_instance(player, card)->eot_toughness = 1;//for beginning_of_phase, also why we're not using enters_the_battlefield_with_counters()
	}

	if(event == EVENT_PHASE_CHANGED && current_phase != PHASE_MAIN1){
		get_card_instance(player, card)->eot_toughness = 0;
	}

	if( is_humiliated(player, card, AL_STATIC) )
		chapters = 0;

	if( event == EVENT_STATIC_EFFECTS && count_counters(player, card, COUNTER_LORE) >= chapters )
		kill_card(player, card, KILL_SACRIFICE);

	if( player != -1 && card != -1 && beginning_of_phase(player, card, event, player, card, PHASE_MAIN1) ){
		add_counter(player, card, player, card, COUNTER_LORE);
		if( count_counters(player, card, COUNTER_LORE) >= chapters )
			kill_card(player, card, KILL_SACRIFICE);
	}

	if( event == EVENT_COUNTERS && counters_added_type == COUNTER_LORE && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		int to_trigger = 0;
		if( counters_added == 1 )//skip calculations for the most common case
			to_trigger |= 1<<(count_counters(player, card, COUNTER_LORE));
		else{
			int i;
			for(i = count_counters(player, card, COUNTER_LORE); i > (count_counters(player, card, COUNTER_LORE) - counters_added); i--)
				to_trigger |= 1<<(i);
		}

		if( to_trigger & 1<<1)//skip <<0 to make the bit shift line up with the chapter for simplicity
			call_card_function(player, card, EVENT_CHAPTER1);
		if( to_trigger & 1<<2)
			call_card_function(player, card, EVENT_CHAPTER2);
		if( to_trigger & 1<<3 && chapters >= 3)
			call_card_function(player, card, EVENT_CHAPTER3);
		if( to_trigger & 1<<4 && chapters >= 4)
			call_card_function(player, card, EVENT_CHAPTER4);
	}

	return global_enchantment(player, card, event);
}

	/* Academy Drake	|2|U
	* Creature - Drake 2/2
	* Kicker |4
	* Flying
	* If ~ was kicked, it enters the battlefield with two +1/+1 counters on it. */

	/* Academy Journeymage	|4|U
	* Creature - Human Wizard 3/2
	* This spell costs |1 less to cast if you control a Wizard.
	* When ~ enters the battlefield, return target creature an opponent controls to its owner's hand. */

	/* Adamant Will	|1|W
	* Instant
	* Target creature gets +2/+2 and gains indestructible until end of turn. */

int card_adeliz_the_cinder_wind(int player, int card, event_t event){
	/* Adeliz, the Cinder Wind	|1|U|R
	 * Legendary Creature - Human Wizard 2/2
	 * Flying, haste
	 * Whenever you cast an instant or sorcery spell, Wizards you control get +1/+1 until end of turn. */

	check_legend_rule(player, card, event);
	haste(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ) 
	{
		test_definition_t wiz_test;
		default_test_definition(&wiz_test, TYPE_CREATURE);
		wiz_test.subtype = SUBTYPE_WIZARD;
		pump_creatures_until_eot_merge_pt(player, card, player, 1, 1, &wiz_test);
	}

	return 0;
}

	/* Adventurous Impulse	|G
	* Sorcery
	* Look at the top three cards of your library. You may reveal a creature or land card from among them and put it into your hand. Put the rest on the bottom of your library in any order. */

	/* Amaranthine Wall	|4
	* Artifact Creature - Wall 0/6
	* Defender
	* |2: ~ gains indestructible until end of turn. */

	/* Ancient Animus	|1|G
	* Instant
	* Put a +1/+1 counter on target creature you control if it's legendary. Then it fights target creature an opponent controls. */

int card_arbor_armament(int player, int card, event_t event){
	/* Arbor Armament	|G
	 * Instant
	 * Put a +1/+1 counter on target creature. That creature gains reach until end of turn. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			card_instance_t* inst = get_card_instance(player, card);
			pump_ability_until_eot(player, card, inst->targets[0].player, inst->targets[0].card,
								   0, 0, KEYWORD_REACH, SP_KEYWORD_0);
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/* Arcane Flight	|U
	* Enchantment - Aura
	* Enchant creature
	* Enchanted creature gets +1/+1 and has flying. */

int card_artificers_assistant(int player, int card, event_t event){
	/* Artificer's 	|U
	 * Creature - Bird 1/1
	 * Flying
	 * Whenever you cast a historic spell, scry 1. */
	cast_historic_spell(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_SP_ABILITY )
		scry(player, 1);

	return 0;
}

int card_arvad_the_cursed(int player, int card, event_t event){
	/* Arvad the Cursed	|3|W|B
	 * Legendary Creature - Vampire Knight 3/3
	 * Deathtouch, lifelink
	 * Other legendary creatures you control get +2/+2. */
	check_legend_rule(player, card, event);
	deathtouch(player, card, event);
	lifelink(player, card, event);

	boost_creature_type(player, card, event, SUBTYPE_LEGEND, 2, 2, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

int card_aryel_knight_of_windgrace(int player, int card, event_t event){
	/* Aryel, Knight of Windgrace	|2|W|B
	 * Legendary Creature - Human Knight 4/4
	 * Vigilance
	 * |2|W, |T: Create a 2/2 |Swhite Knight creature token with vigilance.
	 * |B, |T, Tap X untapped Knights you control: Destroy target creature with power X or less. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;
	td1.preferred_controller = player;
	td1.special = TARGET_SPECIAL_NOT_ME;
	td1.illegal_abilities = 0;
	td1.illegal_state = TARGET_STATE_TAPPED;
	td1.allow_cancel = 3;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_DESTROY
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		td.power_requirement = target_available(player, card, &td1) | TARGET_PT_LESSER_OR_EQUAL;

		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2,1), 0, NULL, NULL) ){
				return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, NULL) ){
				return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		td.power_requirement = target_available(player, card, &td1) | TARGET_PT_LESSER_OR_EQUAL;

		instance->info_slot = 0;
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(2,1), 0, NULL, NULL);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Knight token", ab1, 5,
							"Destroy a creature", ab2, 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_TOKEN )
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2,1), 0, NULL, NULL);

		if( choice == CHOICE_DESTROY ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_B(1)) ){
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;

				int to_tap[target_available(player, card, &td1)];
				int ttc = 0;
				while( ttc < target_available(player, card, &td1) && can_target(&td1) ){
						instance->number_of_targets = 0;
						if( new_pick_target(&td1, "Select a Knight you control to tap.", 0, GS_LITERAL_PROMPT) ){
							to_tap[ttc] = instance->targets[0].card;
							ttc++;
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							instance->number_of_targets = 0;
						}
						else{
							break;
						}
				}

				int i;
				for(i=0; i<ttc; i++){
					state_untargettable(player, to_tap[i], 0);
					if( spell_fizzled != 1 ){
						tap_card(player, to_tap[i]);
					}
					else{
						remove_state(player, card, STATE_TAPPED);
					}
				}
				instance->number_of_targets = 0;
				td.power_requirement = ttc | TARGET_PT_LESSER_OR_EQUAL;
				char buffer[75];
				scnprintf(buffer, 75, "Select target creature with power less than or equal to %d", ttc);
				new_pick_target(&td, buffer, 0, 1 | GS_LITERAL_PROMPT );
				instance->eot_toughness = ttc;
				if( cancel == 1 ){
					for(i=0; i<ttc; i++){
						remove_state(player, to_tap[i], STATE_TAPPED);
					}
					remove_state(player, card, STATE_TAPPED);
					return 0;
				}
			}
			else{
				remove_state(player, card, STATE_TAPPED);
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_KNIGHT, &token);
			// token.pow = token.tou = 2;
		    // token.color_forced = COLOR_TEST_WHITE;
			token.s_key_plus = SP_KEYWORD_VIGILANCE;
			generate_token(&token);
		}
		if( instance->info_slot == CHOICE_DESTROY ){
			td.power_requirement = instance->eot_toughness | TARGET_PT_LESSER_OR_EQUAL;
			if( validate_target(player, card, &td, 0) )
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->eot_toughness = -1;
	}

	return 0;
}

	/* Aven Sentry	|3|W => 0x401000 vanilla
	* Creature - Bird Soldier 3/2
	* Flying */

int card_baird_steward_of_argive(int player, int card, event_t event){
	/* Baird, Steward of Argive	|2|W|W
	 * Legendary Creature - Human Soldier 2/4
	 * Vigilance
	 * Creatures can't attack you or a planeswalker you control unless their controller pays |1 for each of those creatures. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	tax_attack(player, card, event);
	return 0;
}

	/* Baloth Gorger	|2|G|G
	* Creature - Beast 4/4
	* Kicker |4
	* If ~ was kicked, it enters the battlefield with three +1/+1 counters on it. */

int card_befuddle(int player, int card, event_t event){
	/* Befuddle	|2|U
	 * Instant
	 * Target creature gets -4/-0 until end of turn.
	 * Draw a card. */

	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -4, -0,
								VANILLA_PUMP_DRAW_A_CARD, SP_KEYWORD_0);
}

	/* Benalish Honor Guard	|1|W
	* Creature - Human Knight 2/2
	* ~ gets +1/+0 for each legendary creature you control. */

int card_benalish_marshal(int player, int card, event_t event){
	/* Benalish Marshal	|W|W|W
	 * Creature - Human Knight 3/3
	 * Other creatures you control get +1/+1. */
	boost_subtype(player, card, event, -1, 1,1, 0,0, BCT_CONTROLLER_ONLY);
	return 0;
}

int card_blackblade_reforged(int player, int card, event_t event){
	/* Blackblade Reforged	|2
	 * Legendary Artifact - Equipment
	 * Equipped creature gets +1/+1 for each land you control.
	 * Equip legendary creature |3
	 * Equip |7 */
	check_legend_rule(player, card, event);
	card_instance_t *instance = get_card_instance(player, card);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) && is_equipping(player, card) ){
		modify_pt_and_abilities(instance->damage_target_player, instance->damage_target_card, event, count_subtype(player, TYPE_LAND, -1), count_subtype(player, TYPE_LAND, -1), 0);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.required_subtype = SUBTYPE_LEGEND;
	td1.allowed_controller = player;
	td1.preferred_controller = player;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(7), 0, &td, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(3), 0, &td1, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(7), 0, &td, NULL) && can_sorcery_be_played(player, event);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td1, NULL) && can_sorcery_be_played(player, event);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Normal equip", 	ab1, 1,
							"Legendary equip", 	ab2, 5);
		if( ! choice ){
			cancel = 1;
			return 0;
		}

		if( choice == 1 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(7), 0, &td, "Select target creature you control.");
		}

		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td1, "Select target legendary creature you control.");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( (instance->info_slot == 1 && validate_target(player, card, &td, 0)) || (instance->info_slot == 2 && validate_target(player, card, &td1, 0)) ){
			equip_target_creature(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(7), 0, &td, "Select target creature you control.");
}

	/* Blessed Light	|4|W => 0x20097c9 card_angelic_edict
	* Instant
	* Exile target creature or enchantment. */

	/* Blessing of Belzenlok	|B
	* Instant
	* Target creature gets +2/+1 until end of turn. If it's legendary, it also gains lifelink until end of turn. */

	/* Blink of an Eye	|1|U => 0x2001c4a card_into_the_roil
	* Instant
	* Kicker |1|U
	* Return target nonland permanent to its owner's hand. If this spell was kicked, draw a card. */

	/* Bloodstone Goblin	|1|R
	* Creature - Goblin Warrior 2/2
	* Whenever you cast a spell, if that spell was kicked, ~ gets +1/+1 and gains menace until end of turn. */

	/* Bloodtallow Candle	|1
	* Artifact
	* |6, |T, Sacrifice ~: Target creature gets -5/-5 until end of turn. */

int card_board_the_weatherlight(int player, int card, event_t event){
	/* Board the Weatherlight	|1|W
	 * Sorcery
	 * Look at the top five cards of your library. You may reveal a historic card from among them and put it into your hand.
	   Put the rest on the bottom of your library in a random order. */

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL){
		int amount = MIN(5, count_deck(player));
		if( amount ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select an historic card.");
			this_test.special_selection_function = &is_historic_by_internal_id;
			this_test.create_minideck = amount;
			this_test.no_shuffle = 1;
			int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			if( IS_AI(player) && selected <= -1 ){
				this_test.type = TYPE_ANY;
				selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			}
			if( selected > -1 ){
				reveal_card(player, card, player, selected);
				amount--;
			}
			if( amount > 0 ){
				put_top_x_on_bottom_in_random_order(player, amount);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_broken_bond(int player, int card, event_t event){
	/* Broken Bond	|1|G
	 * Sorcery
	 * Destroy target artifact or enchantment. You may put a land card from your hand onto the battlefield. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

	/* Cabal Evangel	|1|B
	* Creature - Human Cleric 2/2 */

	/* Cabal Paladin	|3|B
	* Creature - Human Knight 4/2
	* Whenever you cast a historic spell, ~ deals 2 damage to each opponent. */

int card_cabal_stronghold(int player, int card, event_t event){
	/* Cabal Stronghold	""
	 * Land
	 * |T: Add |C.
	 * |3, |T: Add |B for each basic |H2Swamp you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = COLOR_TEST_COLORLESS;
		play_land_sound_effect_force_color(player, card, COLOR_TEST_BLACK);
		count_mana();	// So it immediately goes back to ANY_COLORED if ther's not enough mana to activate it
	}

	if (event == EVENT_CHANGE_TYPE){
		if( has_mana(player, COLOR_COLORLESS, 4) ){
			get_card_instance(player, card)->info_slot = COLOR_TEST_BLACK;
		}
		else{
			get_card_instance(player, card)->info_slot = COLOR_TEST_COLORLESS;
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_COLORLESS = 1,
		CHOICE_SWAMPS
	};

	if(event == EVENT_ACTIVATE ){
		int choice = CHOICE_COLORLESS;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL) )
		{
			choice = CHOICE_SWAMPS;
		}
		instance->info_slot = choice;
		if( ! IS_AI(player) && choice == CHOICE_SWAMPS ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
							"Produce colorless mana", CAN_TAP_FOR_MANA(player, card), 5,
							"Raid the Coffers", CAN_TAP_FOR_MANA(player, card) && has_mana(player, COLOR_COLORLESS, 4), count_basic_lands(player, get_hacked_subtype(player, card, SUBTYPE_SWAMP)) > 3 ? 10 : 0);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_COLORLESS ){
			produce_mana_tapped(player, card, COLOR_COLORLESS, 1);
		}

		if( choice == CHOICE_SWAMPS ){
			add_state(player, card, STATE_TAPPED);
			charge_mana(player, COLOR_ANY, 3);
			if( spell_fizzled != 1 ){
				int cc_mana = count_basic_lands(player, get_hacked_subtype(player, card, SUBTYPE_SWAMP));
				produce_mana_tapped_impl(player, card, COLOR_BLACK, cc_mana, 0, 1);
				ai_modifier += (cc_mana <4  ? -96 : 48);
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}
	return 0;
}

	/* Caligo Skin-Witch	|1|B
	* Creature - Human Wizard 1/3
	* Kicker |3|B
	* When ~ enters the battlefield, if it was kicked, each opponent discards two cards. */

	/* Call the Cavalry	|3|W => 0x2009819 card_knight_watch
	* Sorcery
	* Create two 2/2 |Swhite Knight creature tokens with vigilance. */

int card_cast_down(int player, int card, event_t event){
	/* Cast Down	|1|B
	 * Instant
	 * Destroy target nonlegendary creature. */
	if (!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_LEGEND;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

	if (event == EVENT_RESOLVE_SPELL){
		card_instance_t* instance = get_card_instance(player, card);
		if (validate_target(player, card, &td, 0))
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target non-Legendary creature.", 1, NULL);
}

int card_chainers_torment(int player, int card, event_t event){
	/* Chainer's Torment	|3|B
	* Enchantment - Saga
	* I, II - ~ deals 2 damage to each opponent and you gain 2 life.
	* III - Create an X/X |Sblack Nightmare Horror creature token, where X is half your life total, rounded up. It deals X damage to you. */
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		damage_player(1-player, 2, player, card);
		gain_life(player, 2);
	}
	if( event == EVENT_CHAPTER3 ){
		int x = round_up_value(life[player]);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_NIGHTMARE_HORROR, &token);
		token.pow = token.tou = x;
		token.keep_track_of_tokens_generated = 10;
		generate_token(&token);
		int i;
		for(i=0;i<9;i++){	//in case more than one token is generated
			card_instance_t* instance = in_play(player, card);
			if( instance && instance->targets[i].player != -1 && instance->targets[i].card != -1 )
				damage_player(player, x, instance->targets[i].player, instance->targets[i].card);
		}
	}

	return saga(player, card, event, 3);
}

	/* Nightmare Horror	""(token) --> Beast token 2001d0d
	* Creature - Nightmare Horror 100/100 */

	/* Champion of the Flame	|1|R
	* Creature - Human Warrior 1/1
	* Trample
	* ~ gets +2/+2 for each Aura and Equipment attached to it. */

	/* Chandra's Outburst	|3|R|R
	* Sorcery
	* ~ deals 4 damage to target player or planeswalker.
	* Search your library and/or graveyard for a card named Chandra, Bold Pyromancer, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

	/* Chandra, Bold Pyromancer	|4|R|R
	* Legendary Planeswalker - Chandra (5)
	* +1: Add |R|R. ~ deals 2 damage to target player.
	* -3: ~ deals 3 damage to target creature or planeswalker.
	* -7: ~ deals 10 damage to target player and each creature and planeswalker they control. */

	/* Charge	|W => 0x200cc8f card_warriors_honor
	* Instant
	* Creatures you control get +1/+1 until end of turn. */

	/* Cloudreader Sphinx	|4|U => 0x200ae58 card_horizon_scholar
	* Creature - Sphinx 3/4
	* Flying
	* When ~ enters the battlefield, scry 2. */

	/* Cold-Water Snapper	|5|U => 0x2004021 card_aven_fleetwing
	* Creature - Turtle 4/5
	* Hexproof */

	/* Corrosive Ooze	|1|G
	* Creature - Ooze 2/2
	* Whenever ~ blocks or becomes blocked by an equipped creature, destroy all Equipment attached to that creature at end of combat. */

int card_curators_ward(int player, int card, event_t event){
	/* Curator's Ward	|2|U
	 * Enchantment - Aura
	 * Enchant permanent
	 * Enchanted permanent has hexproof.
	 * When enchanted permanent leaves the battlefield, if it was historic, draw two cards. */
	card_instance_t* inst = get_card_instance(player, card);
	other_leaves_play( player, card, inst->damage_target_player, inst->damage_target_card, event, 1, 1 );
	if( event == EVENT_LEAVES_PLAY_ABILITY && (is_what(inst->damage_target_player, inst->damage_target_card, TYPE_ARTIFACT) || is_legendary(inst->damage_target_player, inst->damage_target_card) || has_subtype(inst->damage_target_player, inst->damage_target_card, SUBTYPE_SAGA)) ){
		draw_cards(player, 2);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	if(  event == EVENT_ABILITIES && affect_me(inst->damage_target_player, inst->damage_target_card) && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) )
		hexproof(inst->damage_target_player, inst->damage_target_card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );
	td.preferred_controller = player;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier += (get_cmc(inst->targets[0].player, inst->targets[0].card)*8);
		}
		return 0;
	}

	return targeted_aura(player, card, event, &td, "TARGET_PERMANENT");
}

	/* D'Avenant Trapper	|2|W
	* Creature - Human Archer 3/2
	* Whenever you cast a historic spell, tap target creature an opponent controls. */

int card_damping_sphere(int player, int card, event_t event){
	/* Damping Sphere	|2
	 * Artifact
	 * If a land is tapped for two or more mana, it produces |C instead of any other type and amount.
	 * Each spell a player casts costs |1 more to cast for each other spell that player has cast this turn. */

	if( event == EVENT_MODIFY_MANA_PROD && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		multi_mana_transmutation[0][0] = multi_mana_transmutation[1][0] = COLOR_TEST_COLORLESS;
		multi_mana_transmutation[0][1] = multi_mana_transmutation[1][1] = 1;
	}

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) )
		if( event == EVENT_MODIFY_COST_GLOBAL && ! is_what(affected_card_controller, affected_card, TYPE_LAND) )
			COST_COLORLESS += get_specific_storm_count(affected_card_controller);

	return 0;
}

int card_danitha_capashen_paragon(int player, int card, event_t event){
	/* Danitha Capashen, Paragon	|2|W
	 * Legendary Creature - Human Knight 2/2
	 * First strike, vigilance, lifelink
	 * Aura and Equipment spells you cast cost |1 less to cast. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	lifelink(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( has_subtype(affected_card_controller, affected_card, SUBTYPE_EQUIPMENT) || has_subtype(affected_card_controller, affected_card, SUBTYPE_AURA) )
		{
			COST_COLORLESS--;
		}
	}

	return 0;
}

	/* Darigaaz Reincarnated	|4|B|R|G
	* Legendary Creature - Dragon 7/7
	* Flying, trample, haste
	* If ~ would die, instead exile it with three egg counters on it.
	* At the beginning of your upkeep, if ~ is exiled with an egg counter on it, remove an egg counter from it. Then if ~ has no egg counters on it, return it to the battlefield. */

	/* Daring Archaeologist	|3|W
	* Creature - Human Artificer 3/3
	* When ~ enters the battlefield, you may return target artifact card from your graveyard to your hand.
	* Whenever you cast a historic spell, put a +1/+1 counter on ~. */

	/* Dark Bargain	|3|B
	* Instant
	* Look at the top three cards of your library. Put two of them into your hand and the other into your graveyard. ~ deals 2 damage to you. */

int card_dauntless_bodyguard(int player, int card, event_t event){
	/* Dauntless Bodyguard	|W
	 * Creature - Human Knight 2/1
	 * As ~ enters the battlefield, choose another creature you control.
	 * Sacrifice ~: The chosen creature gains indestructible until end of turn. */

	/* Dauntless Bodyguard's first ability isn't a triggered ability and doesn't use the stack.
	 * Players can't respond to your choice of which creature it's protecting.
	 * (2018-04-27) So, not etb_ability() */

	if (event == EVENT_RESOLVE_SPELL){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;
		td.allow_cancel = 0;
		td.illegal_abilities = 0;
		if( can_target(&td) )
			new_pick_target(&td, "TARGET_ANOTHER_CREATURE_CONTROL", 9, 1);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int p = get_card_instance(player, card)->targets[9].player;
		int c = get_card_instance(player, card)->targets[9].card;
		if( in_play(p, c) )
			pump_ability_until_eot(player, card, p, c, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

	/* Deathbloom Thallid	|2|B => 0x2008388 card_tukatongue_thallid
	* Creature - Fungus 3/2
	* When ~ dies, create a 1/1 |Sgreen Saproling creature token. */

int card_deep_freeze(int player, int card, event_t event){
	/* Deep Freeze	|2|U
	* Enchantment - Aura
	* Enchant creature
	* Enchanted creature has base power and toughness 0/4, has defender, loses all other abilities, and is a |Sblue Wall in addition to its other colors and types. */
	attached_set_pt(player, card, event, 0, 4);
	attached_is_additional_color(player, card, event, COLOR_TEST_BLUE);
	attached_is_additional_subtype(player, card, event, SUBTYPE_WALL);
	disable_attached(player, card, event, AL_ALL | AL_DEFENDER);

	int rv = aura(player, card, event, NULL, NULL);
	disabling_aura_ai(player, card, event);

	return rv;
}

	/* Demonic Vigor	|B
	* Enchantment - Aura
	* Enchant creature
	* Enchanted creature gets +1/+1.
	* When enchanted creature dies, return that card to its owner's hand. */

int card_demonlord_belzenlok(int player, int card, event_t event){
	/* Demonlord Belzenlok	|4|B|B
	 * Legendary Creature - Elder Demon 6/6
	 * Flying, trample
	 * When ~ enters the battlefield, exile cards from the top of your library until you exile a nonland card, then put that card into your hand.
	   If the card's converted mana cost is 4 or greater, repeat this process. ~ deals 1 damage to you for each card put into your hand this way. */
	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.type_flag = DOESNT_MATCH;
		int dmg = 0;
		int cont = 1;
		while( cont ){
			int c = reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_EXILE_REST | RCUYRT_ADD_TEST_TO_HAND | RCUYRT_RETURN_ADDED_CARD);
			if( c > -1 ){
				dmg++;
				if( get_cmc(player, c) < 4){
					cont = 0;
				}
			}
			else{
				cont = 0;
			}
		}
		damage_player(player, dmg, player, card);
	}

	return 0;
}

	/* Diligent Excavator	|1|U
	* Creature - Human Artificer 1/3
	* Whenever you cast a historic spell, target player puts the top two cards of their library into their graveyard. */

int card_divest(int player, int card, event_t event){
	/* Divest	|B
	* Sorcery
	* Target player reveals their hand. You choose an artifact or creature card from it. That player discards that card. */

	if (!IS_CASTING(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_ARTIFACT, "Select target artifact or creature.");

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			new_effect_coercion(&this_definition, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

	/* Dread Shade	|B|B|B -> Nantuko Shade 0x200a944
	* Creature - Shade 3/3
	* |B: ~ gets +1/+1 until end of turn. */

	/* Drudge Sentinel	|2|B
	* Creature - Skeleton Warrior 2/1
	* |3: Tap ~. It gains indestructible until end of turn. */

	/* Dub	|2|W
	* Enchantment - Aura
	* Enchant creature
	* Enchanted creature gets +2/+2, has first strike, and is a Knight in addition to its other types. */

	/* Elfhame Druid	|1|G
	* Creature - Elf Druid 0/2
	* |T: Add |G.
	* |T: Add |G|G. Spend this mana only to cast kicked spells. */

	/* Eviscerate	|3|B => 0x20067ea card_murder2
	* Sorcery
	* Destroy target creature. */

int card_evra_halcyon_witness(int player, int card, event_t event){
	/* Evra, Halcyon Witness	|4|W|W
	 * Legendary Creature - Avatar 4/4
	 * Lifelink
	 * |4: Exchange your life total with ~'s power. */
	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	if( event == EVENT_POWER && affect_me(player, card) && get_card_instance(player, card)->targets[1].card > -1 ){
		event_result = get_card_instance(player, card)->targets[1].card;
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if(event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t *instance = get_card_instance(player, card);
		card_instance_t* parent = in_play(instance->parent_controller, instance->parent_card);
		if( parent ){
			int pow = get_power(instance->parent_controller, instance->parent_card);
			parent->targets[1].card = life[player];
			set_life_total(player, pow);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
}

	/* Excavation Elephant	|4|W
	* Creature - Elephant 3/5
	* Kicker |1|W
	* When ~ enters the battlefield, if it was kicked, return target artifact card from your graveyard to your hand. */

int card_fall_of_the_thran(int player, int card, event_t event){
	/* Fall of the Thran	|5|W
	* Enchantment - Saga
	* I - Destroy all lands.
	* II, III - Each player returns two land cards from their graveyard to the battlefield. */
	if( event == EVENT_CHAPTER1 ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
	}

	if( event == EVENT_CHAPTER2 || event == EVENT_CHAPTER3 ){
		APNAP(p,{
		if( ! graveyard_has_shroud(p) )
		{
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select target land card.");
			test.qty = 2;
			new_global_tutor(p, p, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MAX_VALUE, &test);
		}
		};);
	}

	return saga(player, card, event, 3);
}

	/* Feral Abomination	|5|B => 0x2005bdd card_deadly_recluse
	* Creature - Thrull 5/5
	* Deathtouch */

	/* Fervent Strike	|R
	* Instant
	* Target creature gets +1/+0 and gains first strike and haste until end of turn. */

	/* Fiery Intervention	|4|R
	* Sorcery
	* Choose one -
	* * ~ deals 5 damage to target creature.
	* * Destroy target artifact. */

int card_fight_with_fire(int player, int card, event_t event){
	/* Fight with Fire	|2|R
	* Sorcery
	* Kicker |5|R
	* ~ deals 5 damage to target creature. If this spell was kicked, it deals 10 damage divided as you choose among any number of targets instead. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = ANYBODY;

	target_definition_t tdk;
	default_target_definition(player, card, &tdk, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	tdk.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( has_mana_multi(player, MANACOST_XR(7, 2)) && generic_spell(player, card, event, GS_CAN_TARGET, &tdk, "TARGET_ANY", 1, NULL) )
			return 1;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( do_kicker(player, card, MANACOST_XR(5,1)) ){
			instance->number_of_targets = 0;
			int trgs;
			for (trgs = 0; trgs < 10; ++trgs){
				if (!new_pick_target(&tdk, "TARGET_ANY", trgs, 1)){
					return 0;
				}
				if( instance->targets[trgs].card != -1 ){
					get_card_instance(instance->targets[trgs].player, instance->targets[trgs].card)->state |= STATE_TARGETTED;
				}
			}
			for (trgs = 0; trgs < 10; ++trgs){
				if( instance->targets[trgs].card != -1 ){
					get_card_instance(instance->targets[trgs].player, instance->targets[trgs].card)->state &= ~STATE_TARGETTED;
				}
			}
			return basic_spell(player, card, event);
		}
		else{
			generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		}
	}
	if( event == EVENT_RESOLVE_SPELL ){
		if( kicked(player, card) ){
			divide_damage(player, card, &tdk);
		}
		else{
			if( valid_target(&td) )
				damage_target0(player, card, 5);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_final_parting(int player, int card, event_t event)
{
  /* Final Parting	|3|B|B
   * Sorcery
   * Search your library for two cards. Put one into your hand and the other into your graveyard. Then shuffle your library. */

  int result;
  test_definition_t this_test;
  if (event == EVENT_RESOLVE_SPELL)
  {
    new_default_test_definition(&this_test, 0xff, "Select a card to put into your hand.");
    this_test.no_shuffle = 1;
    // With one card, either destination is legal. With two or more, both
    // unrestricted selections are required; a failed search is not optional.
    new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, count_deck(player) > 1, AI_MAX_VALUE, &this_test);
    new_default_test_definition(&this_test, 0xff, "Select a card to put into your graveyard.");
    new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 1, AI_MIN_VALUE, &this_test);
    kill_card(player, card, KILL_DESTROY);
  }
  result = basic_spell(player, card, event);
  return result;
}

	/* Firefist Adept	|4|R
	* Creature - Human Wizard 3/3
	* When ~ enters the battlefield, it deals X damage to target creature an opponent controls, where X is the number of Wizards you control. */

int card_firesong_and_sunspeaker(int player, int card, event_t event){
	/* Firesong and Sunspeaker	|4|R|W
	* Legendary Creature - Minotaur Cleric 4/6
	* |SRed instant and sorcery spells you control have lifelink.
	* Whenever a |Swhite instant or sorcery spell causes you to gain life, ~ deals 3 damage to target creature or player. */
	check_legend_rule(player, card, event);

	//first ability handled in damage_effects.c
	card_instance_t *instance = in_play(player, card);

	if( event == EVENT_CAST_SPELL && is_what(affected_card_controller, affected_card, TYPE_SPELL) && (get_color(affected_card_controller, affected_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) ){
		instance->targets[9].player = affected_card_controller;
		instance->targets[9].card = affected_card;
	}

	if( trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		if( instance->targets[9].player > -1 && instance->targets[9].card != -1){
			card_instance_t *spell_in_play = in_play(instance->targets[9].player, instance->targets[9].card);
			if( spell_in_play && spell_in_play->state & STATE_IN_PLAY ){
				target_definition_t td;
				default_target_definition(player, card, &td, TYPE_ANY);
				td.illegal_type = TARGET_TYPE_PLANESWALKER;
				td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
				td.allow_cancel = 0;

				if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_OR_PLAYER")){
					damage_target0(player, card, 3);
				}
				instance->targets[9].player = -1;
				instance->targets[9].card = -1;
			}
		}
	}

	if( event == EVENT_STATIC_EFFECTS && stack_size == 0 ){
		instance->targets[9].player = -1;
		instance->targets[9].card = -1;
	}

	return 0;
}

	/* Forebear's Blade	|3
	* Artifact - Equipment
	* Equipped creature gets +3/+0 and has vigilance and trample.
	* Whenever equipped creature dies, attach ~ to target creature you control.
	* Equip |3 */

	/* Frenzied Rage	|1|R => 0x200f2cd card_giant_spectacle
	* Enchantment - Aura
	* Enchant creature
	* Enchanted creature gets +2/+1 and has menace. */

	/* Fungal Infection	|B
	* Instant
	* Target creature gets -1/-1 until end of turn. Create a 1/1 |Sgreen Saproling creature token. */

	/* Fungal Plots	|1|G
	* Enchantment
	* |1|G, Exile a creature card from your graveyard: Create a 1/1 |Sgreen Saproling creature token.
	* Sacrifice two Saprolings: You gain 2 life and draw a card. */

	/* Gaea's Protector	|3|G
	* Creature - Elemental Warrior 4/2
	* ~ must be blocked if able. */

int card_garna_the_bloodflame(int player, int card, event_t event){
	/* Garna, the Bloodflame	|3|B|R
	 * Legendary Creature - Human Warrior 3/3
	 * Flash
	 * When ~ enters the battlefield, return to your hand all creature cards in your graveyard that were put there from anywhere this turn.
	 * Other creatures you control have haste. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	boost_subtype(player, card, event, -1, 0,0, 0,SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY);

	if( event == EVENT_ETB_ABILITY ){
		const int* grave = get_grave(player);
		for( int pos = count_graveyard(player) - 1; pos >= 0; --pos ){
			if( entered_graveyard_this_turn(player, pos) && is_what(-1, grave[pos], TYPE_CREATURE) ){
				from_grave_to_hand(player, pos, 0);
			}
		}
	}

	return flash(player, card, event);
}

	/* Ghitu Chronicler	|1|R
	* Creature - Human Wizard 1/3
	* Kicker |3|R
	* When ~ enters the battlefield, if it was kicked, return target instant or sorcery card from your graveyard to your hand. */

	/* Ghitu Journeymage	|2|R
	* Creature - Human Wizard 3/2
	* When ~ enters the battlefield, if you control another Wizard, ~ deals 2 damage to each opponent. */

int card_ghitu_lavarunner(int player, int card, event_t event){
	/* Ghitu Lavarunner	|R
	* Creature - Human Wizard 1/2
	* As long as there are two or more instant and/or sorcery cards in your graveyard, ~ gets +1/+0 and has haste. */
	if( (event == EVENT_POWER || event == EVENT_ABILITIES) && in_play(player, card) && affect_me(player, card) )
		if( count_graveyard_by_type(player, TYPE_SPELL) >= 2 ){
			if( event == EVENT_POWER )
				event_result += 1;
			if( event == EVENT_ABILITIES )
				haste(player, card, event);
		}

	return 0;
}

	/* Gift of Growth	|1|G
	* Instant
	* Kicker |2
	* Untap target creature. It gets +2/+2 until end of turn. If this spell was kicked, that creature gets +4/+4 until end of turn instead. */

	/* Goblin Barrage	|3|R
	* Sorcery
	* Kicker-Sacrifice an artifact or Goblin.
	* ~ deals 4 damage to target creature. If this spell was kicked, it also deals 4 damage to target player or planeswalker. */

int card_goblin_chainwhirler(int player, int card, event_t event){
	/* Goblin Chainwhirler	|R|R|R
	 * Creature - Goblin Warrior 3/3
	 * First strike
	 * When ~ enters the battlefield, it deals 1 damage to each opponent and each creature and planeswalker they control. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		new_damage_all(player, card, 1-player, 1, NDA_ALL_CREATURES | NDA_ALL_PWS | NDA_PLAYER_TOO, NULL);
	}

	return 0;
}

	/* Grand Warlord Radha	|2|R|G
	* Legendary Creature - Elf Warrior 3/4
	* Haste
	* Whenever one or more creatures you control attack, add that much mana in any combination of |R and/or |G. Until end of turn, you don't lose this mana as steps and phases end. */

int card_grow_from_the_ashes(int player, int card, event_t event){
	/* Grow from the Ashes	|2|G
	 * Sorcery
	 * Kicker |2
	 * Search your library for a basic land card, put it onto the battlefield, then shuffle your library.
	   If this spell was kicked, instead search your library for two basic land cards, put them onto the battlefield, then shuffle your library. */

	kicker(player, card, event, MANACOST_X(2));

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
		this_test.subtype = SUBTYPE_BASIC;
		if( kicked(player, card) ){
			this_test.qty = 2;
		}
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
		kill_card(player, card, KILL_DESTROY );
	}
	return basic_spell(player, card, event);
}

int card_grunn_the_lonely_king(int player, int card, event_t event){
	/* Grunn, the Lonely King	|4|G|G
	 * Legendary Creature - Ape Warrior 5/5
	 * Kicker |3
	 * If ~ was kicked, it enters the battlefield with five +1/+1 counters on it.
	 * Whenever ~ attacks alone, double its power and toughness until end of turn. */
	check_legend_rule(player, card, event);
	kicker(player, card, event, MANACOST_X(3));
	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 5);
	}
	dat_ability(player, card, event, DAT_ATTACKS_ALONE | RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ){
		pump_until_eot_merge_previous(player, card, player, card, get_power(player, card), get_toughness(player, card));
	}

	return 0;
}

	/* Guardians of Koilos	|5
	* Artifact Creature - Construct 4/4
	* When ~ enters the battlefield, you may return another target historic permanent you control to its owner's hand. */

	/* Hallar, the Firefletcher	|1|R|G
	* Legendary Creature - Elf Archer 3/3
	
	* Trample
	* Whenever you cast a spell, if that spell was kicked, put a +1/+1 counter on ~, then ~ deals damage equal to the number of +1/+1 counters on it to each opponent. */

	/* Haphazard Bombardment	|5|R
	* Enchantment
	* When ~ enters the battlefield, choose four nonenchantment permanents you don't control and put an aim counter on each of them.
	* At the beginning of your end step, if two or more permanents you don't control have an aim counter on them, destroy one of those permanents at random. */

	/* Healing Grace	|W
	* Instant
	* Prevent the next 3 damage that would be dealt to any target this turn by a source of your choice. You gain 3 life. */

static int give_token_haste_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		haste(p, c, event);
	}

	return 0;
}
static void give_token_haste(token_generation_t* token, int beast, int number){
	int legacy = create_targetted_legacy_effect(token->s_player, token->s_card, &give_token_haste_legacy, token->t_player, beast);
	add_status(token->t_player, legacy, STATUS_INVISIBLE_FX);
}
int card_helm_of_the_host(int player, int card, event_t event){
	/* Helm of the Host	|4
	* Legendary Artifact - Equipment
	* At the beginning of combat on your turn, create a token that's a copy of equipped creature, except the token isn't legendary if equipped creature is legendary. That token gains haste.
	* Equip |5 */

	card_instance_t *instance;
	if(  beginning_of_combat(player, card, event, player) && (instance = is_equipping(player, card)) ){
		token_generation_t token;
		copy_token_definition(player, card, &token, instance->damage_target_player, instance->damage_target_card);
		token.special_code_on_generation = &give_token_haste;	//token.s_key_plus = SP_KEYWORD_HASTE doesn't seem to work for copy_token_definition()
		token.action = TOKEN_ACTION_ISNT_LEGENDARY;
		generate_token(&token);
	}

	return basic_equipment(player, card, event, 5);
}

int card_history_of_benalia(int player, int card, event_t event){
	/* History of Benalia	|1|W|W
	* Enchantment - Saga
	* I, II - Create a 2/2 |Swhite Knight creature token with vigilance.
	* III - Knights you control get +2/+1 until end of turn. */
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		generate_token_by_id(player, card, CARD_ID_KNIGHT);
	}
	if( event == EVENT_CHAPTER3 ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.subtype = SUBTYPE_KNIGHT;
		pump_creatures_until_eot_merge_pt(player, card, player, 2, 1, &test);
	}

	return saga(player, card, event, 3);
}

	/* Homarid Explorer	|3|U => 0x200af2f card_returned_centaur
	* Creature - Homarid Scout 3/3
	* When ~ enters the battlefield, target player puts the top four cards of their library into their graveyard. */

	/* Howling Golem	|3
	* Artifact Creature - Golem 2/3
	* Whenever ~ attacks or blocks, each player draws a card. */

int card_in_bolass_clutches(int player, int card, event_t event){
	/* In Bolas's Clutches	|4|U|U
	 * Legendary Enchantment - Aura
	 * Enchant permanent
	 * You control enchanted permanent.
	 * Enchanted permanent is legendary. */
	check_legend_rule(player, card, event);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	attached_is_additional_subtype(player, card, event, SUBTYPE_LEGEND);

	return generic_stealing_aura(player, card, event, &td, "TARGET_PERMANENT");
}

int card_invoke_the_divine(int player, int card, event_t event){
	/* Invoke the Divine	|2|W
	* Instant
	* Destroy target artifact or enchantment. You gain 4 life. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			gain_life(player, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

	/* Jaya Ballard	|2|R|R|R
	* Legendary Planeswalker - Jaya (5)
	* +1: Add |R|R|R. Spend this mana only to cast instant or sorcery spells.
	* +1: Discard up to three cards, then draw that many cards.
	* -8: You get an emblem with "You may cast instant and sorcery cards from your graveyard. If a card cast this way would be put into your graveyard, exile it instead." */

	/* Jaya Ballard Emblem	""
	* Emblem - Jaya
	* You may cast instant and sorcery cards from your graveyard. If a card cast this way would be put into your graveyard, exile it instead. */

int card_jayas_immolating_inferno(int player, int card, event_t event){
	/* Jaya's Immolating Inferno	|X|R|R
	* Legendary Sorcery
	* ~ deals X damage to each of up to three targets. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_CAN_CAST && !check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND)
		&& !check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0;i<instance->number_of_targets;i++){
			if( validate_target(player, card, &td, i) ){
				damage_creature(instance->targets[i].player, instance->targets[i].card, instance->info_slot, player, card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL | GS_OPTIONAL_TARGET, &td, "TARGET_ANY", 3, NULL);
}

int card_jhoiras_familiar(int player, int card, event_t event){
	/* Jhoira's Familiar	|4
	 * Artifact Creature - Bird 2/2
	 * Flying
	 * Historic spells you cast cost |1 less to cast. */
	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) || is_legendary(affected_card_controller, affected_card) || has_subtype(affected_card_controller, affected_card, SUBTYPE_SAGA) )
		{
			COST_COLORLESS--;
		}
	}

	return 0;
}

int card_jhoira_weatherlight_captain(int player, int card, event_t event){
	/* Jhoira, Weatherlight Captain	|2|U|R
	 * Legendary Creature - Human Artificer 3/3
	 * Whenever you cast a historic spell, draw a card. */

	check_legend_rule(player, card, event);

	cast_historic_spell(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_SP_ABILITY )
		draw_a_card(player);

	return 0;
}

int card_jodah_archmage_eternal(int player, int card, event_t event){
	/* Jodah, Archmage Eternal	|1|U|R|W
	 * Legendary Creature - Human Wizard 4/3
	 * Flying
	 * You may pay |W|U|B|R|G rather than pay the mana cost for spells that you cast. */
	check_legend_rule(player, card, event);

	if( event == EVENT_CAN_ACTIVATE && has_mana_multi(player, 0, 1, 1, 1, 1, 1) ){
		int c;
		int result = 0;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_hand(player, c) && ! is_what(player, c, TYPE_LAND) ){
				int this_result = can_legally_play_iid(player, get_original_internal_card_id(player, c));
				if( this_result && (player == HUMAN || (player == AI && ! has_mana_to_cast_id(player, EVENT_CAN_CAST, get_id(player, c)))) ){
					if( this_result == 99 ){
						return 99;
					}
					result = this_result;
				}
			}
		}
		return result;
	}

	if( event == EVENT_ACTIVATE ){
		charge_mana_multi(player, 0, 1, 1, 1, 1, 1);
		if( spell_fizzled != 1 ){
			int playable[2][hand_count[player]];
			int pc = 0;
			int c;
			for(c=0; c<active_cards_count[player]; c++){
				if( in_hand(player, c) && ! is_what(player, c, TYPE_LAND) ){
					int this_result = can_legally_play_iid(player, get_original_internal_card_id(player, c));
					if( this_result && (player == HUMAN || (player == AI && ! has_mana_to_cast_id(player, EVENT_CAN_CAST, get_id(player, c)))) ){
						playable[0][pc] = get_original_internal_card_id(player, c);
						playable[1][pc] = c;
						pc++;
					}
				}
			}
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to play.");
			this_test.zone = TARGET_ZONE_HAND;
			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_CMC, -1, &this_test);
			if( selected != -1 ){
				play_card_in_hand_for_free(player, playable[1][selected]);
				cant_be_responded_to = 1;
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}

int card_josu_vess_lich_knight(int player, int card, event_t event){
	/* Josu Vess, Lich Knight	|2|B|B
	 * Legendary Creature - Zombie Knight 4/5
	 * Kicker |5|B
	 * Menace
	 * When ~ enters the battlefield, if it was kicked, create eight 2/2 |Sblack Zombie Knight creature tokens with menace. */
	check_legend_rule(player, card, event);
	kicker(player, card, event, MANACOST_XB(5, 1));
	menace(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card)){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE_KNIGHT, &token);
		token.s_key_plus = SP_KEYWORD_MENACE;
		token.qty = 8;
		generate_token(&token);
	}

	return 0;
}

	/* Zombie Knight	""(token)
	* Creature - Zombie Knight 2/2
	* Menace */

	/* Jousting Lance	|2
	* Artifact - Equipment
	* Equipped creature gets +2/+0.
	* As long as it's your turn, equipped creature has first strike.
	* Equip |3 */

static int is_land_or_legendary_by_internal_id(int iid, intptr_t unused, int unused1, int unused2){
	return ((cards_data[iid].type & TYPE_LAND) || (is_legendary(-1, iid) && cards_data[iid].type & TYPE_PERMANENT));
}
int card_kamahls_druidic_vow(int player, int card, event_t event){
	/* Kamahl's Druidic Vow	|X|G|G
	* Legendary Sorcery
	* Look at the top X cards of your library. You may put any number of land and/or legendary permanent cards with converted mana cost X or less from among them onto the battlefield. Put the rest into your graveyard. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_CAN_CAST ){
		if( check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND) || check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) )
			return 1;
		return 0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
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
			show_deck( player, deck_ptr[player], max, "Cards revealed by Kamahl's Druidic Vow", 0, str_Done );
			if( ! gc_flag ){
				int deck_copy[max];
				int i;
				for(i=0; i<max; i++){
					deck_copy[i] = deck_ptr[player][0];
					remove_card_from_deck(player, 0);
				}
				int amount = max;
				char msg[100];
				scnprintf(msg, 100, "Select a land and/or legendary permanent card with CMC <= %d.", max);
				test_definition_t test;
				new_default_test_definition(&test, TYPE_PERMANENT, msg);
				test.special_selection_function = &is_land_or_legendary_by_internal_id;
				test.cmc = max + 1;
				test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
				while( amount ){
						int selected = select_card_from_zone(player, player, deck_copy, amount, 0, AI_MAX_VALUE, -1, &test);
						if( selected == -1 ){
							break;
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

int card_karns_temporal_sundering(int player, int card, event_t event){
	/* Karn's Temporal Sundering	|4|U|U
	* Legendary Sorcery
	* Target player takes an extra turn after this one. Return up to one target nonland permanent to its owner's hand. Exile ~. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_CAN_CAST ){
		if( check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND) || check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) )
			return 1;
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);
	td1.illegal_type = TYPE_LAND;
	td1.allow_cancel = 1;

	if( event == EVENT_CAST_SPELL ){
		new_pick_target(&td, "TARGET_PLAYER", 0, 0);
		if( can_target(&td1) )
			new_pick_target(&td1, "TARGET_NONLAND_PERMANENT", 1, 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		time_walk_effect(get_card_instance(player, card)->targets[0].player, card);
		if( validate_target(player, card, &td1, 1) )
			bounce_permanent(get_card_instance(player, card)->targets[1].player, get_card_instance(player, card)->targets[1].card);
		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

int card_karn_scion_of_urza(int player, int card, event_t event){
	/* Karn, Scion of Urza	|4
	 * Legendary Planeswalker - Karn (5)
	 * +1: Reveal the top two cards of your library. An opponent chooses one of them. Put that card into your hand and exile the other with a silver counter on it.
	 * -1: Put a card you own with a silver counter on it from exile into your hand.
	 * -2: Create a 0/0 colorless Construct artifact creature token with "This creature gets +1/+1 for each artifact you control." */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_RETURN,
		CHOICE_CONSTRUCT,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Reveal top 2", 					1, 												5, 		+1,
							"Return a card from exile", 		(exiledby_count(player, card, player) > 0), 	10, 	-1,
							"Make a construct", 				1, 												10, 	-2);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_RETURN ){
			intptr_t rval = exiledby_choose(player, card, CARD_ID_KARN_SCION_OF_URZA, EXBY_CHOOSE, 0, "Card", 0);
			int* loc = (int*)rval;
			if (!loc)
				spell_fizzled = 1;
			else{
					instance->targets[6].player = -1;
					instance->targets[6].card = *loc;
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){

		int choice = instance->info_slot;
		if( choice == CHOICE_REVEAL ){
			int amount = MIN(2, count_deck(player));
			if( amount ){
				int leg = 0, idx = 0;
				show_deck(player, deck_ptr[player], amount, "Cards revealed by Karn", 0, str_Done );
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ANY, "Select a card.");
				test.create_minideck = amount;
				test.no_shuffle = 1;
				int selected = new_select_a_card(1-player, player, TUTOR_FROM_DECK, 1, AI_MIN_VALUE, -1, &test);
				exiledby_remember(player, instance->parent_card, player, deck_ptr[player][selected], &leg, &idx);
				play_sound_effect(WAV_DESTROY);
				rfg_card_in_deck(player, selected);
				amount--;
				while( amount ){
						add_card_to_hand(player, deck_ptr[player][0]);
						remove_card_from_deck(player, 0);
						amount--;
				}
			}
		}

		if( choice == CHOICE_RETURN ){
			int* loc = exiledby_find(player, instance->parent_card, instance->targets[6].card, NULL, NULL);
			if (!loc)
				spell_fizzled = 1;
			else{

				*loc = -1;
				int iid = instance->targets[6].card & ~0x80000000;
				add_card_to_hand(player, iid);
				remove_card_from_rfg(player, cards_data[iid].id);
			}
		}

		if( choice == CHOICE_CONSTRUCT ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_CONSTRUCT, &token);
			token.pow = token.tou = 0;
			token.special_infos = 66;
			generate_token(&token);
		}
	}

	return planeswalker(player, card, event, 5);
}

	/* Karplusan Hound	|3|R
	* Creature - Hound 3/3
	* Whenever ~ attacks, if you control a Chandra planeswalker, this creature deals 2 damage to any target. */

int card_kazarov_sengir_pureblood(int player, int card, event_t event){
	/* Kazarov, Sengir Pureblood	|5|B|B
	 * Legendary Creature - Vampire 4/4
	 * Flying
	 * Whenever a creature an opponent controls is dealt damage, put a +1/+1 counter on ~.
	 * |3|R: ~ deals 2 damage to target creature. */

	if( ! is_humiliated(player, card, AL_TRIG) ){
		if( event == EVENT_DEAL_DAMAGE ){
			card_instance_t *instance = get_card_instance(player, card);
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card );
			if( damage->internal_card_id == damage_card ){
				if( damage->damage_target_card != -1 ){
					if( is_what(damage->damage_target_player, damage->damage_target_card, TYPE_CREATURE) && damage->damage_target_player == 1-player ){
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

		if( get_card_instance(player, card)->info_slot > 0 && trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) &&reason_for_trigger_controller == player ){
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
				card_instance_t *instance = get_card_instance(player, card);
				add_1_1_counters(player, card, player, card, instance->info_slot);
				instance->info_slot = 0;
			}
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( validate_target(player, card, &td, 0) ){
			damage_target0(player, card, 2);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(3, 1), 0, &td, "TARGET_CREATURE");
}

	/* Keldon Overseer	|2|R
	* Creature - Human Warrior 3/1
	* Kicker |3|R
	* Haste
	* When ~ enters the battlefield, if it was kicked, gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. */

	/* Keldon Raider	|2|R|R => 0x2007663 card_viashino_racketeer
	* Creature - Human Warrior 4/3
	* When ~ enters the battlefield, you may discard a card. If you do, draw a card. */

	/* Keldon Warcaller	|1|R
	* Creature - Human Warrior 2/2
	* Whenever ~ attacks, put a lore counter on target Saga you control. */

int card_knight_of_grace(int player, int card, event_t event){
	/* Knight of Grace	|1|W
	* Creature - Human Knight 2/2
	* First strike
	* Hexproof from |Sblack
	* ~ gets +1/+0 as long as any player controls a |Sblack permanent. */
	misc_hexproof(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) && (get_color(attacking_card_controller, attacking_card) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK)) )
		event_result |= 1;

	if( event == EVENT_POWER && affect_me(player, card) ){
		if( count_permanents_by_color(2, TYPE_PERMANENT, get_sleighted_color_test(player, card, COLOR_TEST_BLACK)) )
			event_result += 1;
	}

	return 0;
}

int card_knight_of_malice(int player, int card, event_t event){
	/* Knight of Malice	|1|B
	* Creature - Human Knight 2/2
	* First strike
	* Hexproof from |Swhite
	* ~ gets +1/+0 as long as any player controls a |Swhite permanent. */
	misc_hexproof(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) && (get_color(attacking_card_controller, attacking_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) )
		event_result |= 1;

	if( event == EVENT_POWER && affect_me(player, card) ){
		if( count_permanents_by_color(2, TYPE_PERMANENT, get_sleighted_color_test(player, card, COLOR_TEST_WHITE)) )
			event_result += 1;
	}

	return 0;
}

	/* Knight of New Benalia	|1|W
	* Creature - Human Knight 3/1 */

	/* Krosan Druid	|2|G
	* Creature - Centaur Druid 2/3
	* Kicker |4|G
	* When ~ enters the battlefield, if it was kicked, you gain 10 life. */

int card_kwende_pride_of_femeref(int player, int card, event_t event){
	/* Kwende, Pride of Femeref	|3|W
	 * Legendary Creature - Human Knight 2/2
	 * Double strike
	 * Creatures you control with first strike have double strike. */
	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) &&
		affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		check_for_ability(affected_card_controller, affected_card, KEYWORD_FIRST_STRIKE)
	){
		event_result |= KEYWORD_DOUBLE_STRIKE;
	}

	return 0;
}

static const char* target_only_permanents_unless_in_hand(int who_chooses, int player, int card, int source_player, int source_card){
  // If e.g. the player targeted himself with a lose-life spell like Soul Feast, it'll still be on the battlefield.  Don't let him sac it!
  return in_hand(player, card) || is_what(player, card, TYPE_PERMANENT) ? NULL : gs_target_error_type;	// ",type"
}
// Called from lose_life(); it's too long to inline there.
void lichs_mastery_lifeloss_trigger(int player, int card, int amount){
	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_HAND | TARGET_ZONE_IN_PLAY;
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_abilities = 0;
	td.allow_cancel = 0;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(target_only_permanents_unless_in_hand);

	int grave[amount];//0 = bf/hand; 1 = gy
	target_t tgts[amount + 1];
	int i, num_tgts = 0;
	card_instance_t* instance = get_card_instance(player, card);

	for (i = 0; (can_target(&td) || get_grave(player)[0] != -1) && i < amount; ++i){
		int choice = DIALOG(player, card, EVENT_RESOLVE_ACTIVATION, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_NO_DISPLAY_FOR_AI,
							"Exile from hand or play", can_target(&td), 5,
							"Exile from graveyard", get_grave(player)[0] != -1, 10);
		if( choice == 1){
			char buffer[100];
			scnprintf(buffer, 100, "Select a permanent you control or a card from your hand to exile. (%d of %d).", num_tgts + 1, amount);
			if (select_target(player, card, &td, buffer, &tgts[i])){
				instance->number_of_targets = 0;
				state_untargettable(tgts[i].player, tgts[i].card, 1);
				grave[i] = 0;
				++num_tgts;
			}
		}
		else{
			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			scnprintf(test.message, 100, "Select a card to exile (%d of %d).", num_tgts + 1, amount);
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 1, AI_MIN_VALUE, &test);
			grave[i] = 1;
			++num_tgts;
		}
	}

	for (i = 0; i < num_tgts; ++i)
		if( !grave[i] )
			state_untargettable(tgts[i].player, tgts[i].card, 0);	/* Though I can't think of anything that would actually suppress the sacrifice/discard instead of
																* just returning it to play or your hand. */

	for (i = 0; i < num_tgts; ++i){
		if(!grave[i]){
			if (in_hand(tgts[i].player, tgts[i].card)){
				put_on_top_of_deck(tgts[i].player, tgts[i].card);
				rfg_top_card_of_deck(tgts[i].player);
			}
			else
				kill_card(tgts[i].player, tgts[i].card, KILL_EXILE);
		}
	}
}
extern int suspend_cannot_lose_the_game;
int card_lichs_mastery(int player, int card, event_t event){
	/* Lich's Mastery	|3|B|B|B
	* Legendary Enchantment
	* Hexproof
	* You can't lose the game.
	* Whenever you gain life, draw that many cards.
	* Whenever you lose life, for each 1 life you lost, exile a permanent you control or a card from your hand or graveyard.
	* When ~ leaves the battlefield, you lose the game. */
	check_legend_rule(player, card, event);
	hexproof(player, card, event);
	cannot_lose_the_game(player, card, event, player);

	int amount;
	if( (amount = trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY)) && in_play(player, card) ){
		draw_cards(player, amount);
	}

	if( trigger_condition == TRIGGER_LEAVE_PLAY && !(is_humiliated(player, card, AL_TRIG)) ){
		if( affect_me( player, card) && trigger_cause == card && trigger_cause_controller == player
			&& reason_for_trigger_controller == player )
		{
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
				suspend_cannot_lose_the_game = 1;
				lose_the_game(player);
			}
			if(event == EVENT_END_TRIGGER){
				suspend_cannot_lose_the_game = 0;
			}
		}
	}
	return global_enchantment(player, card, event);
}

	/* Lingering Phantom	|5|B
	* Creature - Spirit 5/4
	* Whenever you cast a historic spell, you may pay |B. If you do, return ~ from your graveyard to your hand. */

	/* Llanowar Envoy	|2|G => Nomadic Elf
	* Creature - Elf Scout 3/2
	* |1|G: Add one mana of any color. */

	/* Llanowar Scout	|1|G -> Sakura Tribe Scout 200b939
	* Creature - Elf Scout 1/3
	* |T: You may put a land card from your hand onto the battlefield. */

int card_lyra_dawnbringer(int player, int card, event_t event){
	/* Lyra Dawnbringer	|3|W|W
	 * Legendary Creature - Angel 5/5
	 * Flying, first strike, lifelink
	 * Other Angels you control get +1/+1 and have lifelink. */
	check_legend_rule(player, card, event);
	lifelink(player, card, event);
	boost_subtype(player, card, event, SUBTYPE_ANGEL, 1, 1, 0, SP_KEYWORD_LIFELINK, BCT_CONTROLLER_ONLY);

	return 0;
}

	/* Mammoth Spider	|4|G => 0x401000 vanilla
	* Creature - Spider 3/5
	* Reach */

int card_marwyn_the_nurturer(int player, int card, event_t event){
	/* Marwyn, the Nurturer	|2|G
	 * Legendary Creature - Elf Druid 1/1
	 * Whenever another Elf enters the battlefield under your control, put a +1/+1 counter on ~.
	 * |T: Add an amount of |G equal to ~'s power. */

	check_legend_rule(player, card, event);
	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && player == reason_for_trigger_controller){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "");
		test.subtype = SUBTYPE_ELF;
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

  if (event == EVENT_ETB_ABILITY){
		add_1_1_counter(player, card, player, card);
	}

	int count = 0;
	if (event == EVENT_COUNT_MANA || event == EVENT_ACTIVATE || (event == EVENT_CAN_ACTIVATE && player == AI)){	// Only count if it'll actually be needed
		count = get_power(player, card);
	}

	return mana_producing_creature(player, card, event, 48, COLOR_GREEN, count);
}

static void memorial_to_folly_impl(int player, int card, target_definition_t* td){
	int selected = validate_target_from_grave_source(player, card, player, 0);
	if( selected != -1 ){
		from_grave_to_hand(player, selected, TUTOR_HAND);
	}
}
int card_memorial_to_folly(int player, int card, event_t event){
	/* Memorial to Folly	""
	* Land
	* ~ enters the battlefield tapped.
	* |T: Add |B.
	* |2|B, |T, Sacrifice ~: Return target creature card from your graveyard to your hand. */

	return dominaria_memorial(player, card, event, MANACOST_XB(2,1), 1, "Return a creature to your hand",( current_turn == 1-player && current_phase >= PHASE_MAIN2 ), NULL,"Select target creature card.", memorial_to_folly_impl);
}

static void memorial_to_genius_impl(int player, int card, target_definition_t* td){
  draw_cards(player, 2);
}
int card_memorial_to_genius(int player, int card, event_t event){
	/* Memorial to Genius	""
	* Land
	* ~ enters the battlefield tapped.
	* |T: Add |U.
	* |4|U, |T, Sacrifice ~: Draw two cards. */
	return dominaria_memorial(player, card, event, MANACOST_XU(4,1), 0, "Draw",1, NULL, NULL, memorial_to_genius_impl);
}

static void memorial_to_glory_impl(int player, int card, target_definition_t* td){
	generate_tokens_by_id(player, card, CARD_ID_SOLDIER, 2);
}
int card_memorial_to_glory(int player, int card, event_t event){
	/* Memorial to Glory	""
	* Land
	* ~ enters the battlefield tapped.
	* |T: Add |W.
	* |3|W, |T, Sacrifice ~: Create two 1/1 |Swhite Soldier creature tokens. */
	return dominaria_memorial(player, card, event, MANACOST_XW(3,1), 0, "Create tokens",1, NULL,NULL, memorial_to_glory_impl);
}

static void memorial_to_unity_impl(int player, int card, target_definition_t* td){
	int amount = MIN(5, count_deck(player));
	if( amount ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
		this_test.create_minideck = amount;
		this_test.no_shuffle = 1;
		int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		if( selected > -1 ){
			reveal_card(player, card, player, selected);
			amount--;
		}
		if( amount > 0 ){
			put_top_x_on_bottom_in_random_order(player, amount);
		}
	}
}
int card_memorial_to_unity(int player, int card, event_t event){
	/* Memorial to Unity	""
	* Land
	* ~ enters the battlefield tapped.
	* |T: Add |G.
	* |2|G, |T, Sacrifice ~: Look at the top five cards of your library. You may reveal a creature card from among them and put it into your hand. Then put the rest on the bottom of your library in a random order. */
  return dominaria_memorial(player, card, event, MANACOST_XG(2,1), 0, "Dig for a creature",1, NULL,NULL, memorial_to_unity_impl);
}

static void memorial_to_war_impl(int player, int card, target_definition_t* td){
  if (valid_target(td))
	kill_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, KILL_DESTROY);
}
int card_memorial_to_war(int player, int card, event_t event){
	/* Memorial to War	""
	* Land
	* ~ enters the battlefield tapped.
	* |T: Add |R.
	* |4|R, |T, Sacrifice ~: Destroy target land. */
	target_definition_t td;
	if (IS_ACTIVATING(event))
		default_target_definition(player, card, &td, TYPE_LAND);

	return dominaria_memorial(player, card, event, MANACOST_XR(4,1), 0, "Destroy a land",1, &td,"TARGET_LAND", memorial_to_war_impl);
}

int card_merfolk_trickster(int player, int card, event_t event){
	/* Merfolk Trickster	|U|U
	 * Creature - Merfolk Wizard 2/2
	 * Flash
	 * When ~ enters the battlefield, tap target creature an opponent controls. It loses all abilities until end of turn. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;
	td.allow_cancel = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ETB_ABILITY ){
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS") ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			humiliate_and_set_pt_abilities(player, card, instance->targets[0].player, instance->targets[0].card, HUMILIATE_UNTIL_EOT, NULL);
		}
	}

	return flash(player, card, event);
}

	/* Mesa Unicorn	|1|W => 0x200415c card_child_of_night
	* Creature - Unicorn 2/2
	* Lifelink */

	/* Mishra's Self-Replicator	|5
	* Artifact Creature - Assembly-Worker 2/2
	* Whenever you cast a historic spell, you may pay |1. If you do, create a token that's a copy of ~. */

int card_mox_amber(int player, int card, event_t event){
	/* Mox Amber	|0
	 * Legendary Artifact
	 * |T: Add one mana of any color among legendary creatures and planeswalkers you control. */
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

static int find_attached_legacy_effect(int player, int card, int (*func_ptr)(int, int, event_t), int target_player_id, int target_card){//same as find_repeat_legacy_effect(), but don't update timestamp
	card_instance_t* inst;
	int eff;
	for (eff = 0; eff < active_cards_count[player]; ++eff){
		if( (inst = in_play(player, eff))
			&& inst->internal_card_id == LEGACY_EFFECT_CUSTOM && inst->info_slot_fn == func_ptr
			&& inst->damage_source_player == player && inst->damage_source_card == card
			&& inst->damage_target_player == target_player_id && inst->damage_target_card == target_card
		  ){
			return eff;
		}
	}
	return -1;
}

static int muldrotha_legacy(int player, int card, event_t event){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player < 0 ){
			kill_card(player, card, KILL_EXILE);
		}
		if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
			add_status(player, card, STATUS_INVISIBLE_FX);
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->targets[1].player = 0;
	}

	return 0;
}

int card_muldrotha_the_gravetide(int player, int card, event_t event){
	/* Muldrotha, the Gravetide	|3|B|G|U
	 * Legendary Creature - Elemental Avatar 6/6
	 * During each of your turns, you may play up to one permanent card of each permanent type from your graveyard. */
	check_legend_rule(player, card, event);
	card_instance_t *instance = get_card_instance(player, card);
	int legacy = find_attached_legacy_effect(player, card, muldrotha_legacy, player, card);
	card_instance_t *leg = (legacy > -1) ? get_card_instance(player, legacy) : instance;//avoid unnecessary error if legacy momentarily can't be found

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == muldrotha_legacy ){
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
			int create_legacy = create_targetted_legacy_effect(player, card, &muldrotha_legacy, player, card);
			card_instance_t *inst = get_card_instance(player, create_legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, create_legacy, STATUS_INVISIBLE_FX);//why doesn't this work?
		}
	}

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_CAN_ACTIVATE ){
			if( current_turn == player ){
				if( leg->targets[1].player == -1 )
					leg->targets[1].player = 0;
				int i = 0, used_types = leg->targets[1].player;
				while( get_grave(player)[i] != -1 ){
					int types = get_type_with_iid(-1, -1, get_grave(player)[i]);
					if( types & (TYPE_PERMANENT | TARGET_TYPE_PLANESWALKER) && ( types | used_types) != used_types ){
						int tr = can_legally_play_iid_now(player, get_grave(player)[i], event);
						if( tr && has_mana_to_cast_iid(player, event, get_grave(player)[i]) ){
							return tr;
						}
					}
					i++;
				}
			}
		}

		if( event == EVENT_ACTIVATE ){
			int pc = 0, i = 0, used_types = leg->targets[1].player, playable[2][count_graveyard(player)];
			while( get_grave(player)[i] != -1 ){
				int types = get_type_with_iid(-1, -1, get_grave(player)[i]);
				if( types & (TYPE_PERMANENT | TARGET_TYPE_PLANESWALKER) &&
					(types | used_types) != used_types &&
					can_legally_play_iid_now(player, get_grave(player)[i], event) &&
					has_mana_to_cast_iid(player, event, get_grave(player)[i])
				){
						playable[0][pc] = get_grave(player)[i];
						playable[1][pc] = i;
						pc++;
				}
				i++;
			}

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a permanent card to play.");

			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
			if( selected != -1 ){
				if( charge_mana_from_id(player, -1, event, cards_data[playable[0][selected]].id) ){
					int types = get_type_with_iid(-1, -1, playable[0][selected]);
					if( num_bits_set(types) > 1 ){
						int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_OMIT_ILLEGAL, DLG_AUTOCHOOSE_IF_1,
											"Artifact",		types & TYPE_ARTIFACT && !(used_types & TYPE_ARTIFACT),							1,//doing these as 1 rather than a bunch of mostly unnecessary calls to counting GY by type
											"Creature",		types & TYPE_CREATURE && !(used_types & TYPE_CREATURE),							1,
											"Enchantment", 	types & TYPE_ENCHANTMENT && !(used_types & TYPE_ENCHANTMENT),					1,
											"Land",			types & TYPE_LAND && !(used_types & TYPE_LAND),									1,
											"Planeswalker",	types & TARGET_TYPE_PLANESWALKER && !(used_types & TARGET_TYPE_PLANESWALKER),	1);
						switch( choice ){
							case 1:{
								leg->targets[1].player |= TYPE_ARTIFACT;
								break;
							}
							case 2:{
								leg->targets[1].player |= TYPE_CREATURE;
								break;
							}
							case 3:{
								leg->targets[1].player |= TYPE_ENCHANTMENT;
								break;
							}
							case 4:{
								leg->targets[1].player |= TYPE_LAND;
								break;
							}
							case 5:{
								leg->targets[1].player |= TARGET_TYPE_PLANESWALKER;
								break;
							}
							default:{
								spell_fizzled = 1;
								return 0;
							}
						}
					}
					else{
						leg->targets[1].player |= types;
					}
					play_card_in_grave_for_free(player, player, playable[1][selected]);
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
	}

	return 0;
}

int card_multani_yavimayas_avatar(int player, int card, event_t event){
	/* Multani, Yavimaya's Avatar	|4|G|G
	 * Legendary Creature - Elemental Avatar 0/0
	 * Reach, trample
	 * ~ gets +1/+1 for each land you control and each land card in your graveyard.
	 * |1|G, Return two lands you control to their owner's hand: Return ~ from your graveyard to your hand. */
	check_legend_rule(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		if( player == -1 || (player > -1 && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC)) ){
			event_result += count_graveyard_by_type(player, TYPE_LAND)+landsofcolor_controlled[player][COLOR_ANY];
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_abilities = 0;
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XG(1,1), 0, NULL, NULL) && target_available(player, card, &td) >= 2 )
			return GA_RETURN_TO_HAND;
		return 0;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_for_activated_ability(player, card, MANACOST_XG(1, 1));
		int i, to_bounce[2];
		char msg[50];
		for(i=0; i<2; i++){
			scnprintf(msg, 50, " Select a land you control (%d of 2)", i+1);
			if( new_pick_target(&td, msg, i, GS_LITERAL_PROMPT) ){
				to_bounce[i] = instance->targets[i].card;
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 1);
			}
			else{
				break;
			}
		}
		for(i=0; i<instance->number_of_targets; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		if( instance->number_of_targets < 2 ){
			spell_fizzled = 1;
			return 0;
		}
		instance->number_of_targets = 0;
		if( spell_fizzled != 1 ){
			for(i=0; i<2; i++){
				bounce_permanent(player, to_bounce[i]);
			}
			return GAPAID_REMOVE;
		}
		else{
			return 0;
		}
	}

	return 0;
}

int card_naban_dean_of_iteration(int player, int card, event_t event){
	/* Naban, Dean of Iteration	|1|U
	* Legendary Creature - Human Wizard 2/1
	* If a Wizard entering the battlefield under your control causes a triggered ability of a permanent you control to trigger, that ability triggers an additional time. */
	check_legend_rule(player, card, event);
	if( event == EVENT_STATIC_EFFECTS )
		card_counts[player][CCOUNTS_NABAN_ITERATION]++;
	return 0;
}

int card_naru_meha_master_wizard(int player, int card, event_t event){
	/* Naru Meha, Master Wizard	|2|U|U
	 * Legendary Creature - Human Wizard 3/3
	 * Flash
	 * When ~ enters the battlefield, copy target instant or sorcery spell you control. You may choose new targets for the copy.
	 * Other Wizards you control get +1/+1. */
	check_legend_rule(player, card, event);
	boost_creature_type(player, card, event, SUBTYPE_WIZARD, 1, 1, 0, BCT_CONTROLLER_ONLY);
	card_instance_t *instance = get_card_instance( player, card );
	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_INSTANT | TYPE_SORCERY);
	td.allowed_controller = player;
	if( event == EVENT_CAN_CAST ){
		if( twincast(player, card, event, &td, NULL) ){
			instance->info_slot = 1;
			return 99;
		}
		else{
			instance->info_slot = 0;
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) && instance->info_slot == 1 )
		return counterspell(player, card, event, &td, 0);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		if( counterspell_validate(player, card, &td, 0) && instance->info_slot == 1 ){
			copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
		}
	}
	return 0;
}

	/* Navigator's Compass	|1
	* Artifact
	* When ~ enters the battlefield, you gain 3 life.
	* |T: Until end of turn, target land you control becomes the basic land type of your choice in addition to its other types. */

int card_niambi_faithful_healer(int player, int card, event_t event){
	/* Niambi, Faithful Healer	|1|W|U
	* Legendary Creature - Human Cleric 2/2
	* When ~ enters the battlefield, you may search your library and/or graveyard for a card named Teferi, Timebender, reveal it, and put it into your hand. If you search your library this way, shuffle it. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card named Teferi, Timebender.");
		test.id = CARD_ID_TEFERI_TIMEBENDER;

		int result = -1;
		if( new_special_count_grave(player, &test) )
			result = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
		if( result <= -1 )
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
	}

	return 0;
}

int card_oath_of_teferi(int player, int card, event_t event){
	/* Oath of Teferi	|3|W|U
	 * Legendary Enchantment
	 * When ~ enters the battlefield, exile another target permanent you control. Return it to the battlefield under its owner's control at the beginning of the next end step.
	 * You may activate the loyalty abilities of planeswalkers you control twice each turn rather than only once. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.allow_cancel = 0;
		td.special = TARGET_SPECIAL_NOT_ME;

		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && new_pick_target(&td, "Select another target permanent you control.", 0, GS_LITERAL_PROMPT) ){
			remove_until_eot(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( count_cards_by_id(player, get_id(player, card)) == 1){
			int i;
			for(i=0;i<active_cards_count[player];i++){
				if( in_play(player, i) && is_what(player, i, TARGET_TYPE_PLANESWALKER) )
					(get_card_instance(player, i)->targets[9].card)++;//Not exactly perfect; in particular if you activate a PW twice with one Oath of Teferi in play, then destroy the first Oath, then cast another, the PW will get another activation when it shouldn't. I can't think of a good way to check this, especially when The Chain Veil also exists
			}
		}
	}
	leaves_play(player, card, event, 0, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY && !is_humiliated(player, card, AL_STATIC) && !check_battlefield_for_id(player, CARD_ID_OATH_OF_TEFERI)){
		int i;
		for(i=0;i<active_cards_count[player];i++){
			if( in_play(player, i) && is_what(player, i, TARGET_TYPE_PLANESWALKER) )
				get_card_instance(player, i)->targets[9].card--;
		}
	}

	return global_enchantment(player, card, event);
}

int card_on_serras_wings(int player, int card, event_t event){
	/* On Serra's Wings	|3|W
	 * Legendary Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature is legendary, gets +1/+1, and has flying, vigilance, and lifelink. */

	return generic_aura(player, card, event, player, 1, 1, KEYWORD_FLYING, SP_KEYWORD_VIGILANCE | SP_KEYWORD_LIFELINK, SUBTYPE_LEGEND, 0, GA_ADD_SUBTYPE);

}

	/* Orcish Vandal	|1|R => 0x200c302 card_orcish_mechanic
	* Creature - Orc Warrior 1/1
	* |T, Sacrifice an artifact: ~ deals 2 damage to any target. */

	/* Pardic Wanderer	|6 => 0x401000 vanilla
	* Artifact Creature - Golem 5/5
	* Trample */

	/* Pegasus Courser	|2|W
	* Creature - Pegasus 1/3
	* Flying
	* Whenever ~ attacks, another target attacking creature gains flying until end of turn. */

int card_phyrexian_scriptures(int player, int card, event_t event){
	/* Phyrexian Scriptures	|2|B|B
	* Enchantment - Saga
	* I - Put a +1/+1 counter on up to one target creature. That creature becomes an artifact in addition to its other types.
	* II - Destroy all nonartifact creatures.
	* III - Exile all cards from all opponents' graveyards. */
	if( event == EVENT_CHAPTER1 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 1 ) ){
			card_instance_t* instance = get_card_instance(player, card);
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			turn_into_artifact(player, card, instance->targets[0].player, instance->targets[0].card, 0);
		}
	}
	if( event == EVENT_CHAPTER2 ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NONARTIFACT_CREATURE;
		new_manipulate_all(player, card, 2, &test, ACT_KILL_DESTROY);
	}
	if( event == EVENT_CHAPTER3 ){
		rfg_whole_graveyard(1-player);
	}

	return saga(player, card, event, 3);
}

	/* Pierce the Sky	|1|G => 0x200b060 card_shredding_winds
	* Instant
	* ~ deals 7 damage to target creature with flying. */

	/* Powerstone Shard	|3
	* Artifact
	* |T: Add |C for each artifact you control named ~. */

int card_precognition_field(int player, int card, event_t event){
	/* Precognition Field	|3|U
	 * Enchantment
	 * You may look at the top card of your library.
	 * You may cast the top card of your library if it's an instant or sorcery card.
	 * |3: Exile the top card of your library. */

	if( event == EVENT_CAN_ACTIVATE ){
		int iid = deck_ptr[player][0];
		if (iid != -1 && is_what(-1, iid, TYPE_SPELL) && has_mana_to_cast_iid(player, event, iid))
			return can_legally_play_iid_now(player, iid, event);

		return (deck_ptr[player][0] != -1 || generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL));
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_PLAY,
		CHOICE_EXILE
	};

	if( event == EVENT_ACTIVATE ){
		int ab1 = !IS_AI(player) && deck_ptr[player][0] != -1;
		int ab2 = deck_ptr[player][0] != -1 && is_what(-1, deck_ptr[player][0], TYPE_SPELL) && can_legally_play_iid_now(player, deck_ptr[player][0], event) && has_mana_to_cast_iid(player, event, deck_ptr[player][0]);
		int ab3 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(3), 0, NULL, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Check top card of deck", ab1, 0,
							"Play top card", ab2, 10,
							"Exile top card", ab3, ab2 ? -10 : 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_REVEAL ){
			show_deck( player, deck_ptr[player], 1, "Here's the top card of your deck", 0, str_Done );
			spell_fizzled = 1;
		}
		if( choice == CHOICE_PLAY ){
			if( charge_mana_from_id(player, -1, event, cards_data[deck_ptr[player][0]].id) ){
				play_card_in_deck_for_free(player, player, 0);
				cant_be_responded_to = 1;
			}
			else
				spell_fizzled = 1;
		}
		if( choice == CHOICE_EXILE )
			generic_activated_ability(player, card, event, 0, MANACOST_X(3), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		if( get_card_instance(player, card)->info_slot == CHOICE_EXILE )
			rfg_top_card_of_deck(player);

	return global_enchantment(player, card, event);
}

int card_primevals_glorious_rebirth(int player, int card, event_t event){
	/* Primevals' Glorious Rebirth	|5|W|B
	 * Legendary Sorcery
	 * Return all legendary permanent cards from your graveyard to the battlefield. */

	if( event == EVENT_CAN_CAST ){
		if( check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND) || check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) )
			return 1;
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_LEGEND;
		new_reanimate_all(player, -1, player, &test, REANIMATE_DEFAULT);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Primordial Wurm	|4|G|G
	* Creature - Wurm 7/6 */

	/* Pyromantic Pilgrim	|2|R => 0x200bb46 card_ambush_party
	* Creature - Human Wizard 3/1
	* Haste */

	/* Radiating Lightning	|3|R
	* Instant
	* ~ deals 3 damage to target player and 1 damage to each creature that player controls. */

static event_t hack_current_event = 0;	// There's a couple exe variables that look like they always hold the current event (or maybe trigger), but I'm not 100% certain of any of them.
static const char* can_cast_historic_spell(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	if( is_what(player, card, TYPE_ARTIFACT) || is_legendary(player, card) || has_subtype(player, card, SUBTYPE_SAGA) )//may need card_data[].type for cards with flash
		return has_mana_to_cast_id(who_chooses, hack_current_event, get_id(player, card)) ?
			(can_legally_play_csvid(who_chooses, get_id(player, card)) ?
				(is_what(player, card, TYPE_LAND) ? "not a spell" : NULL )
			: "can't play this card")
		: "not enough mana";

	return "must be historic";
}

int card_raff_capashen_ships_mage(int player, int card, event_t event){
	/* Raff Capashen, Ship's Mage	|2|W|U
	* Legendary Creature - Human Wizard 3/3
	* Flash
	* Flying
	* You may cast historic spells as though they had flash. */
	check_legend_rule(player, card, event);

	if (flash(player, card, event))
	return 1;

	if (!IS_ACTIVATING(event))
		return 0;

	target_definition_t td;
	base_target_definition(player, card, &td, TYPE_ANY);
	td.allowed_controller = td.preferred_controller = player;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(can_cast_historic_spell);
	td.zone = TARGET_ZONE_HAND;

	const char* prompt = (event == EVENT_ACTIVATE ? "Select an historic card." : NULL);
	return can_play_cards_as_though_they_had_flash(player, card, event, &td, prompt, 1);
}

	/* Rampaging Cyclops	|3|R
	* Creature - Cyclops 4/4
	* ~ gets -2/-0 as long as two or more creatures are blocking it. */

	/* Rat Colony	|1|B
	* Creature - Rat 2/1
	* ~ gets +1/+0 for each other Rat you control.
	* A deck can have any number of cards named ~. */

	/* Relic Runner	|1|U
	* Creature - Human Rogue 2/1
	* ~ can't be blocked if you've cast a historic spell this turn. */

int card_rite_of_belzenlok(int player, int card, event_t event){
	/* Rite of Belzenlok	|2|B|B
	* Enchantment - Saga
	* I, II - Create two 0/1 |Sblack Cleric creature tokens.
	* III - Create a 6/6 |Sblack Demon creature token with flying, trample, and "At the beginning of your upkeep, sacrifice another creature. If you can't, this creature deals 6 damage to you." */
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CLERIC, &token);
		token.pow = 0;
		token.color_forced = COLOR_TEST_BLACK;
		token.qty = 2;
		generate_token(&token);
	}
	if( event == EVENT_CHAPTER3 ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DEMON, &token);
		token.pow = token.tou = 6;
		token.key_plus = KEYWORD_FLYING | KEYWORD_TRAMPLE;
		token.special_infos = 66;
		generate_token(&token);
	}

	return saga(player, card, event, 3);
}

	/* Rona, Disciple of Gix	|1|U|B
	* Legendary Creature - Human Artificer 2/2
	* When ~ enters the battlefield, you may exile target historic card from your graveyard.
	* You may cast nonland cards exiled with ~.
	* |4, |T: Exile the top card of your library. */

int card_run_amok(int player, int card, event_t event){
	/* Run Amok	|1|R
	* Instant
	* Target attacking creature gets +3/+3 and gains trample until end of turn. */
	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_CHECK_PUMP ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_ATTACKING;

	if (event == EVENT_CHECK_PUMP )
	{
		if( ! has_mana_to_cast_iid(player, EVENT_CAN_CAST, get_card_instance(player, card)->internal_card_id) ||
			! can_target(&td) )
		{
			return 0;
		}
		pumpable_power[player] += 3;
		pumpable_toughness[player] +=3;
	}

	if (!IS_GS_EVENT(player, card, event))
		return 0;

	return vanilla_pump(player, card, event, &td, 3, 3, KEYWORD_TRAMPLE, SP_KEYWORD_0);
}

	/* Sanctum Spirit	|3|W
	* Creature - Spirit 3/2
	* Lifelink
	* Discard a historic card: ~ gains indestructible until end of turn. */

int card_saproling_migration(int player, int card, event_t event){
	/* Saproling Migration	|1|G
	 * Sorcery
	 * Kicker |4
	 * Create two 1/1 |Sgreen Saproling creature tokens. If this spell was kicked, create four of those tokens instead. */
	kicker(player, card, event, MANACOST_X(4));
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SAPROLING, &token);
		token.qty = kicked(player, card) ? 4 : 2;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_seal_away(int player, int card, event_t event){
	/* Seal Away	|1|W
	* Enchantment
	* Flash
	* When ~ enters the battlefield, exile target tapped creature an opponent controls until ~ leaves the battlefield. */
	return_from_oblivion(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;
		td.required_state = TARGET_STATE_TAPPED;

		if( can_target(&td) && new_pick_target(&td, "Select target tapped creature an opponent controls.", 0, 1 | GS_LITERAL_PROMPT) ){
			card_instance_t* instance = get_card_instance(player, card);
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		else if (player == AI) {
			ai_modifier -= 48;
		}
	}

	return flash(player, card, event);
}

	/* Seismic Shift	|3|R
	* Sorcery
	* Destroy target land. Up to two target creatures can't block this turn. */

	/* Sentinel of the Pearl Trident	|4|U
	* Creature - Merfolk Soldier 3/3
	* Flash
	* When ~ enters the battlefield, you may exile target historic permanent you control. If you do, return that card to the battlefield under its owner's control at the beginning of the next end step. */

	/* Sergeant-at-Arms	|2|W
	* Creature - Human Soldier 2/3
	* Kicker |2|W
	* When ~ enters the battlefield, if it was kicked, create two 1/1 |Swhite Soldier creature tokens. */

	/* Serra Disciple	|1|W
	* Creature - Bird Cleric 1/1
	* Flying, first strike
	* Whenever you cast a historic spell, ~ gets +1/+1 until end of turn. */

int card_settle_the_score(int player, int card, event_t event){
	/* Settle the Score	|2|B|B
	 * Sorcery
	 * Exile target creature. Put two loyalty counters on a planeswalker you control. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			target_t cr = get_card_instance(player, card)->targets[0];
			kill_card(cr.player, cr.card, KILL_EXILE);

			target_definition_t tdpw;
			base_target_definition(player, card, &tdpw, TARGET_TYPE_PLANESWALKER);
			tdpw.allowed_controller = tdpw.preferred_controller = player;
			tdpw.allow_cancel = 0;

			target_t pw;
			if (can_target(&tdpw) && select_target(player, card, &tdpw, "Select a planeswalker you control.", &pw)){
				add_counters(player, card, pw.player, pw.card, COUNTER_LOYALTY, 2);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_shalai_voice_of_plenty(int player, int card, event_t event){
	/* Shalai, Voice of Plenty	|3|W
	 * Legendary Creature - Angel 3/4
	 * Flying
	 * You, planeswalkers you control, and other creatures you control have hexproof.
	 * |4|G|G: Put a +1/+1 counter on each creature you control. */
	check_legend_rule(player, card, event);

	if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		give_hexproof_to_player(player, card, event);
	}

	if( event == EVENT_ABILITIES )
		if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC) &&
			is_what(affected_card_controller, affected_card, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER) &&
			affected_card_controller == player && affected_card != card
		){
			card_instance_t* aff = get_card_instance(affected_card_controller, affected_card);
			aff->ext->sp_keywords |= SP_KEYWORD_HEXPROOF;
		}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XG(4, 2), 0, NULL, NULL);
}

int card_shanna_sisays_legacy(int player, int card, event_t event){
	/* Shanna, Sisay's Legacy	|G|W
	* Legendary Creature - Human Warrior 0/0
	* ~ can't be the target of abilities your opponents control.
	* ~ gets +1/+1 for each creature you control. */
	check_legend_rule(player, card, event);
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) )
		event_result += count_permanents_by_type(player, TYPE_CREATURE);

	if( event == EVENT_PROT_MISC && affect_me(player, card) && BYTE3(event_result) == IPF_TARGET && attacking_card_controller != player )
		cannot_be_target_of_abilities(player, card, event);

	return 0;
}

	/* Shield of the Realm	|2
	* Artifact - Equipment
	* If a source would deal damage to equipped creature, prevent 2 of that damage.
	* Equip |1 */

int card_shivan_fire(int player, int card, event_t event){
	/* Shivan Fire	|R
	* Instant
	* Kicker |4
	* ~ deals 2 damage to target creature. If this spell was kicked, it deals 4 damage to that creature instead. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = 1-player;

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_X(4));
		}
	}
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, kicked(player, card) ? 4 : 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Short Sword	|1 => 0x200529b card_leonin_scimitar
	* Artifact - Equipment
	* Equipped creature gets +1/+1.
	* Equip |1 */

	/* Skittering Surveyor	|3 -->Pilgrim's Eye
	* Artifact Creature - Construct 1/2
	* When ~ enters the battlefield, you may search your library for a basic land card, reveal it, put it into your hand, then shuffle your library. */

static int slimefoot_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SLIMEFOOT_THE_STOWAWAY){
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
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.subtype = SUBTYPE_SAPROLING;
			count_for_gfp_ability(player, card, event, player, 0, &test);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){
			damage_player(1-player, 1, player, card);
			gain_life(player, 1);
		}

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_slimefoot_the_stowaway(int player, int card, event_t event){
	/* Slimefoot, the Stowaway	|1|B|G
	 * Legendary Creature - Fungus 2/3
	 * Whenever a Saproling you control dies, ~ deals 1 damage to each opponent and you gain 1 life.
	 * |4: Create a 1/1 |Sgreen Saproling creature token. */
	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == slimefoot_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &slimefoot_effect, player, card);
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
		test.subtype = SUBTYPE_SAPROLING;
		count_for_gfp_ability(player, card, event, player, 0, &test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int num = MAX(0, BYTE0(result));
			for (; num > 0; --num){
				damage_player(1-player, 1, player, card);
				gain_life(player, 1);
			}
		}
	}

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_token_by_id(player, card, CARD_ID_SAPROLING);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
}

int card_slinn_voda_the_rising_deep(int player, int card, event_t event){
	/* Slinn Voda, the Rising Deep	|6|U|U
	 * Legendary Creature - Leviathan 8/8
	 * Kicker |1|U
	 * When ~ enters the battlefield, if it was kicked, return all creatures to their owners' hands except for Merfolk, Krakens, Leviathans, Octopuses, and Serpents. */
	check_legend_rule(player, card, event);
	kicker(player, card, event, MANACOST_XU(1, 1));
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card)){

		int p, c;
		int marked[2][151] = {{0}};

		for (p = 0; p <= 1; ++p)
			for (c = 0; c < active_cards_count[p]; ++c)
			if (in_play(p, c) && is_what(p, c, TYPE_CREATURE)
				&& !has_subtype(p, c, SUBTYPE_MERFOLK)
				&& !has_subtype(p, c, SUBTYPE_KRAKEN)
				&& !has_subtype(p, c, SUBTYPE_LEVIATHAN)
				&& !has_subtype(p, c, SUBTYPE_OCTOPUS)
				&& !has_subtype(p, c, SUBTYPE_SERPENT))
					marked[p][c] = 1;

		for (p = 0; p <= 1; ++p)
			for (c = 0; c < active_cards_count[p]; ++c)
				if (marked[p][c])
					bounce_permanent(p, c);
	}

	return 0;
}

static int song_of_freyalise_legacy(int player, int card, event_t event){

	int result = permanents_you_control_can_tap_for_mana_all_one_color(player, card, event, TYPE_CREATURE, 0, COLOR_TEST_ANY_COLORED, 1);
	if (event == EVENT_CAN_ACTIVATE){
		return result;
	}

	if( event == EVENT_CLEANUP ){
		if( get_card_instance(player, card)->targets[2].player > 0){
			get_card_instance(player, card)->targets[2].player--;
		}
		else{
			kill_card(player, card, KILL_EXILE);
			cant_be_responded_to = 1;
		}
	}
	return 0;
}
int card_song_of_freyalise(int player, int card, event_t event){
	/* Song of Freyalise	|1|G
	* Enchantment - Saga
	* I, II - Until your next turn, creatures you control gain "|T: Add one mana of any color."
	* III - Put a +1/+1 counter on each creature you control. Those creatures gain vigilance, trample, and indestructible until end of turn. */

	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		int legacy = create_legacy_activate(player, card, &song_of_freyalise_legacy);
		if( current_turn == player )
			get_card_instance(player, legacy)->targets[2].player = 1;
	}

	if( event == EVENT_CHAPTER3 ){
		int c;
		for (c = 0; c < active_cards_count[player]; ++c){
			if (in_play(player, c) && is_what(player, c, TYPE_CREATURE)){
				add_1_1_counter(player, card, player, c);
				pump_ability_until_eot(player, card, player, c, 0, 0, KEYWORD_TRAMPLE, SP_KEYWORD_VIGILANCE | SP_KEYWORD_INDESTRUCTIBLE);
			}
		}
	}

	return saga(player, card, event, 3);
}

	/* Sorcerer's Wand	|1
	* Artifact - Equipment
	* Equipped creature has "|T: This creature deals 1 damage to target player or planeswalker. If this creature is a Wizard, it deals 2 damage to that player or planeswalker instead."
	* Equip |3 */

	/* Soul Salvage	|2|B => 0x2004553 card_morbid_plunder
	* Sorcery
	* Return up to two target creature cards from your graveyard to your hand. */

	/* Sparring Construct	|1 => 0x200f255 card_lawless_broker
	* Artifact Creature - Construct 1/1
	* When ~ dies, put a +1/+1 counter on target creature you control. */

	/* Spore Swarm	|3|G
	* Instant
	* Create three 1/1 |Sgreen Saproling creature tokens. */

int card_sporecrown_thallid(int player, int card, event_t event){
	/* Sporecrown Thallid	|1|G
	* Creature - Fungus 2/2
	* Each other creature you control that's a Fungus or Saproling gets +1/+1. */
  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS)
	  && affected_card_controller == player
	  && !affect_me(player, card)
	  && (has_subtype(affected_card_controller, affected_card, SUBTYPE_FUNGUS)
		  || has_subtype(affected_card_controller, affected_card, SUBTYPE_SAPROLING))
	  && !is_humiliated(player, card, AL_STATIC))
	{
		++event_result;
	}

	return 0;
}

int card_squee_the_immortal(int player, int card, event_t event){
	/* Squee, the Immortal	|1|R|R
	* Legendary Creature - Goblin 2/1
	* You may cast ~ from your graveyard or from exile. */

	check_legend_rule(player, card, event);

	if(event == EVENT_GRAVEYARD_ABILITY)
		if( can_sorcery_be_played(player, event) && has_mana_to_cast_iid(player, event, get_original_internal_card_id(player, card)) )
			return GA_PLAYABLE_FROM_GRAVE;

	if( event == EVENT_PAY_FLASHBACK_COSTS )
		if( charge_mana_from_id(player, -1, event, get_id(player, card)) )
			return GAPAID_REMOVE;

	return 0;
}

	/* Steel Leaf Champion	|G|G|G - aether_revolt.c - Outland Boar
	* Creature - Elf Knight 5/4
	* ~ can't be blocked by creatures with power 2 or less. */

	/* Stronghold Confessor	|B
	* Creature - Human Cleric 1/1
	* Kicker |3
	* Menace
	* If ~ was kicked, it enters the battlefield with two +1/+1 counters on it. */

int card_sylvan_awakening(int player, int card, event_t event){
	/* Sylvan Awakening	|2|G
	 * Sorcery
	 * Until your next turn, all lands you control become 2/2 Elemental creatures with reach, indestructible, and haste. They're still lands. */

	if(!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	if(event == EVENT_RESOLVE_SPELL){
		// test_definition_t test;
		// default_test_definition(test, TYPE_LAND);
		// land_animation2(player, card, player, -1, 32, 2, 2, KEYWORD_REACH, SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HASTE, int clr, &test);
		int i;
		for(i=0;i<active_cards_count[player];i++){
			if( in_play(player, i) && is_what(player, i, TYPE_LAND) ){
				int legacy = turn_into_creature(player, card, player, i, 32, 2, 2);
				get_card_instance(player, legacy)->targets[8].player = KEYWORD_REACH;
				get_card_instance(player, legacy)->targets[8].card = SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HASTE;
				get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

		return basic_spell(player, card, event);
}

int card_tatyova_benthic_druid(int player, int card, event_t event){
	/* Tatyova, Benthic Druid	|3|G|U
	 * Legendary Creature - Merfolk Druid 3/3
	 * Whenever a land enters the battlefield under your control, you gain 1 life and draw a card. */
	landfall(player, card, event);
	check_legend_rule(player, card, event);
	if( event == EVENT_ETB_ABILITY )
	{
		gain_life(player, 1);
		draw_a_card(player);
	}

	return 0;
}

/* Teferi's Sentinel	|5
 * Artifact Creature - Golem 2/6
 * As long as you control a Teferi planeswalker, ~ gets +4/+0. */

int card_teferi_hero_of_dominaria_emblem(int player, int card, event_t event){
	/* Teferi, Hero of Dominaria Emblem	""
	 * Emblem - Teferi
	 * Whenever you draw a card, exile target permanent an opponent controls. */
	if( card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_PERMANENT", 0, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		instance->number_of_targets = 0;
	}

  return 0;
}
static int teferi_hero_of_dominaria_legacy(int player, int card, event_t event){
    card_instance_t *instance = get_card_instance(player, card);
	if( current_turn == player && trigger_condition == TRIGGER_EOT &&  affect_me(player, card ) &&
			reason_for_trigger_controller == player )
		{
			if( instance->targets[1].player > 0 ){
				instance->targets[1].player--;
			}
			else{
				if( eot_trigger(player, card, event) ){
					untap_lands(player, card, 2);
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
	return 0;
}
int card_teferi_hero_of_dominaria(int player, int card, event_t event){
	/* Teferi, Hero of Dominaria	|3|W|U
	 * Legendary Planeswalker - Teferi (4)
	 * +1: Draw a card. At the beginning of the next end step, untap two lands.
	 * -3: Put target nonland permanent into its owner's library third from the top.
	 * -8: You get an emblem with "Whenever you draw a card, exile target permanent an opponent controls." */
	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){

		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;

		int priority_emblem = 0;

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 0;
			priority_emblem = 55+((count_counters(player, card, COUNTER_LOYALTY)*5)-40);
		}

		enum{
			CHOICE_DRAW_UNTAP = 1,
			CHOICE_TUCK,
			CHOICE_EMBLEM
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Draw & untap lands", 		1,										10,					1,
						"Tuck a nonland permanent",	target_available(player, card, &td),	10, 				-3,
						"Emblem",					1,										priority_emblem, 	-8);

	  if (event == EVENT_CAN_ACTIVATE)
		{
		  if (!choice)
			return 0;
		}
	  else if (event == EVENT_ACTIVATE)
		{
			instance->number_of_targets = 0;
			switch (choice)
			{
				case CHOICE_DRAW_UNTAP:
					break;

				case CHOICE_TUCK:
					new_pick_target(&td, "TARGET_NONLAND_PERMANENT", 0, 1);
					break;

				case CHOICE_EMBLEM:
					break;
			}
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		switch (choice)
		{
			case CHOICE_DRAW_UNTAP:
				draw_a_card(player);
				int legacy = create_legacy_effect(player, card, &teferi_hero_of_dominaria_legacy);
				if( current_turn == player && current_phase == PHASE_DISCARD ){
					get_card_instance(player, legacy)->targets[1].player = 1;
				}
				break;

			case CHOICE_TUCK:
				if( validate_target(player, card, &td, 0) )
					put_permanent_under_the_first_x_card_of_its_owners_library(instance->targets[0].player, instance->targets[0].card, 2);
				break;

			case CHOICE_EMBLEM:
				generate_token_by_id(player, card, CARD_ID_TEFERI_HERO_OF_DOMINARIA_EMBLEM );
				break;
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_teferi_timebender(int player, int card, event_t event){
	/* Teferi, Timebender	|4|W|U
	* Legendary Planeswalker - Teferi (5)
	* +2: Untap up to one target artifact or creature.
	* -3: You gain 2 life and draw two cards.
	* -9: Take an extra turn after this one. */
	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){

		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE);

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = 0;
		}

		enum{
			CHOICE_UNTAP = 1,
			CHOICE_LIFE_DRAW,
			CHOICE_TIME_WALK
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Untap an artifact or creature", 	1,		3,		2,
						"Gain 2 life & draw 2",				1,		8, 		-3,
						"Time Walk",						1,		10, 	-9);

	  if (event == EVENT_CAN_ACTIVATE)
		{
		  if (!choice)
			return 0;
		}
	  else if (event == EVENT_ACTIVATE)
		{
			instance->number_of_targets = 0;
			switch (choice)
			{
				case CHOICE_UNTAP:
					if( can_target(&td) )
						new_pick_target(&td, "PUTREFY", 0, 0);
					break;

				case CHOICE_LIFE_DRAW:
					break;

				case CHOICE_TIME_WALK:
					break;
			}
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		switch (choice)
		{
			case CHOICE_UNTAP:
				if( instance->number_of_targets == 1 && valid_target(&td))
					untap_card(instance->targets[0].player, instance->targets[0].card);
				break;

			case CHOICE_LIFE_DRAW:
				gain_life(player, 2);
				draw_cards(player, 2);
				break;

			case CHOICE_TIME_WALK:
				time_walk_effect(player, card);
				break;
		}
	}

	return planeswalker(player, card, event, 5);
}

int card_tempest_djinn(int player, int card, event_t event){
/* Tempest Djinn	|U|U|U
 * Creature - Djinn 0/4
 * Flying
 * ~ gets +1/+0 for each basic |H2Island you control. */
	if( event == EVENT_POWER && affect_me(player, card) && in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) )
		event_result += count_basic_lands(player, get_hacked_subtype(player, card, SUBTYPE_ISLAND));
	return 0;
}

/* Temporal Machinations	|2|U
 * Sorcery
 * Return target creature to its owner's hand. If you control an artifact, draw a card. */

/* Territorial Allosaurus	|2|G|G
 * Creature - Dinosaur 5/5
 * Kicker |2|G
 * When ~ enters the battlefield, if it was kicked, it fights another target creature. */

int card_teshar_ancestors_apostle(int player, int card, event_t event){
	/* Teshar, Ancestor's Apostle	|3|W
	 * Legendary Creature - Bird Cleric 2/2
	 * Flying
	 * Whenever you cast a historic spell, return target creature card with converted mana cost 3 or less from your graveyard to the battlefield. */
	check_legend_rule(player, card, event);

	cast_historic_spell(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_SP_ABILITY ){
		if( spell_fizzled != 1 ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card with CMC 3 or less.");
			this_test.cmc = 4;
			this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

			int can_tutor = new_special_count_grave(player, &this_test) > 0 && ! graveyard_has_shroud(player);

			if( can_tutor ){
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &this_test);
			}
		}
	}

	return 0;
}

int card_tetsuko_umezawa_fugitive(int player, int card, event_t event){
	/* Tetsuko Umezawa, Fugitive	|1|U
	 * Legendary Creature - Human Rogue 1/3
	 * Creatures you control with power or toughness 1 or less can't be blocked. */
	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && ( get_power(affected_card_controller, affected_card) <= 1 || get_toughness(affected_card_controller, affected_card) <= 1 ) ){
			special_abilities(affected_card_controller, affected_card, event, SP_KEYWORD_UNBLOCKABLE, player, card);
		}
	}

	return 0;
}

/* Thallid Omnivore	|3|B
 * Creature - Fungus 3/3
 * |1, Sacrifice another creature: ~ gets +2/+2 until end of turn. If a Saproling was sacrificed this way, you gain 2 life. */

int card_thallid_soothsayer(int player, int card, event_t event){
	/* Thallid Soothsayer	|3|B
	* Creature - Fungus 2/3
	* |2, Sacrifice a creature: Draw a card. */
	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_a_card(player);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE, MANACOST_X(2), 0, NULL, NULL);
}

static int the_antiquities_war_legacy(int player, int card, event_t event){
	if( event == EVENT_CHANGE_TYPE ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ARTIFACT);
		this_test.type_flag = F1_NO_CREATURE;
		global_type_change(player, card, event, player, TYPE_CREATURE, &this_test, 5, 5, 0, 0, 0);
	}
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
		set_base_pt(5);
	}
	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int card_the_antiquities_war(int player, int card, event_t event){
	/* The Antiquities War	|3|U
	* Enchantment - Saga
	* I, II - Look at the top five cards of your library. You may reveal an artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	* III - Artifacts you control become artifact creatures with base power and toughness 5/5 until end of turn. */

	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		int amount = MIN(5, count_deck(player));
		if( amount ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an Artifact card.");
			this_test.create_minideck = amount;
			this_test.no_shuffle = 1;
			int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			if( IS_AI(player) && selected <= -1 ){
				this_test.type = TYPE_ANY;
				selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			}
			if( selected > -1 ){
				reveal_card(player, card, player, selected);
				amount--;
			}
			if( amount > 0 ){
				put_top_x_on_bottom_in_random_order(player, amount);
			}
		}
	}
	if( event == EVENT_CHAPTER3 )
		create_legacy_effect(player, card, &the_antiquities_war_legacy);

	return saga(player, card, event, 3);
}

int card_the_eldest_reborn(int player, int card, event_t event){
	/* The Eldest Reborn	|4|B
	* Enchantment - Saga
	* I - Each opponent sacrifices a creature or planeswalker.
	* II - Each opponent discards a card.
	* III - Put target creature or planeswalker card from a graveyard onto the battlefield under your control. */
	char buffer[75];
	scnprintf(buffer, 75, "Select a creature or planeswalker to sacrifice");
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, buffer);

	if( event == EVENT_CHAPTER1 ){
		scnprintf(buffer, 75, "Select a creature or planeswalker to sacrifice");
		new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}
	if( event == EVENT_CHAPTER2 )
		discard(1-player, 0, player);

	if( event == EVENT_CHAPTER3 ){
		scnprintf(buffer, 75, "Select a creature or planeswalker card");
		if( (new_special_count_grave(player, &test) && ! graveyard_has_shroud(player)) || (new_special_count_grave(1-player, &test) && ! graveyard_has_shroud(1-player)) ){
			select_target_from_either_grave(player, card, 0, AI_MAX_CMC, AI_MAX_CMC, &test, 0, 1);
			card_instance_t* instance = get_card_instance(player, card);
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				reanimate_permanent(player, card, instance->targets[0].player, selected, REANIMATE_DEFAULT);
			}
		}
	}
	return saga(player, card, event, 3);
}

int card_the_first_eruption(int player, int card, event_t event){
	/* The First Eruption	|2|R
	* Enchantment - Saga
	* I - ~ deals 1 damage to each creature without flying.
	* II - Add |R|R.
	* III - Sacrifice |Ha Mountain. If you do, ~ deals 3 damage to each creature. */
	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);
	if( event == EVENT_CHAPTER1 ){
		this_test.keyword = KEYWORD_FLYING;
		this_test.keyword_flag = DOESNT_MATCH;
		new_damage_all(player, card, ANYBODY, 1, 0, &this_test);
	}
	if( event == EVENT_CHAPTER2 ){
		produce_mana(player, COLOR_RED, 2);
	}
	if( event == EVENT_CHAPTER3){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a mountain to sacrifice");
		test.subtype = SUBTYPE_MOUNTAIN;
		if( new_can_sacrifice(player, card, player, &test) && new_sacrifice(player, card, player, SAC_NO_CANCEL, &test) ){
			new_damage_all(player, card, ANYBODY, 3, 0, &this_test);
		}
	}

	return saga(player, card, event, 3);
}

static int flame_of_keld_legacy(int player, int card, event_t event){
	card_instance_t* damage = damage_being_dealt(event);
	card_instance_t* instance = get_card_instance(player, card);
	if ( damage && (get_color(damage->damage_source_player, damage->damage_source_card) & instance->targets[2].card) ){
		damage->info_slot += 2;
	}

	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_the_flame_of_keld(int player, int card, event_t event){
	/* The Flame of Keld	|1|R
	 * Enchantment - Saga
	 * I - Discard your hand.
	 * II - Draw two cards.
	 * III - If a |Sred source you control would deal damage to a permanent or player this turn, it deals that much damage plus 2 to that permanent or player instead. */
	if( event == EVENT_CHAPTER1 )
		discard_all(player);
	if( event == EVENT_CHAPTER2 )
		draw_cards(player, 2);
	if( event == EVENT_CHAPTER3 ){
		int legacy = create_legacy_effect(player, card, &flame_of_keld_legacy);
		get_card_instance(player, legacy)->targets[2].card = get_sleighted_color_test( player, card, COLOR_TEST_RED);
	}

	return saga(player, card, event, 3);
}

int card_the_mending_of_dominaria(int player, int card, event_t event){
/* The Mending of Dominaria	|3|G|G
 * Enchantment - Saga
 * I, II - Put the top two cards of your library into your graveyard, then you may return a creature card from your graveyard to your hand.
 * III - Return all land cards from your graveyard to the battlefield, then shuffle your graveyard into your library. */
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		mill(player, 2);
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");
		if( count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
	}
	if( event == EVENT_CHAPTER3 ){
		reanimate_all(player, card, player, TYPE_LAND,MATCH, 0,0, 0,0, 0,0, -1,0, REANIMATE_DEFAULT);
		reshuffle_grave_into_deck(player, 0);
	}

	return saga( player, card, event, 3);
}

int the_mirari_conjecture_legacy(int player, int card, event_t event){

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ) 
		copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);

	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_the_mirari_conjecture(int player, int card, event_t event){
/* The Mirari Conjecture	|4|U
 * Enchantment - Saga
 * I - Return target instant card from your graveyard to your hand.
 * II - Return target sorcery card from your graveyard to your hand.
 * III - Until end of turn, whenever you cast an instant or sorcery spell, copy it. You may choose new targets for the copy. */
	test_definition_t test;

	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		if( event == EVENT_CHAPTER1 ){
			default_test_definition(&test, TYPE_INSTANT | TYPE_INTERRUPT);
			test.type_flag = F1_NO_CREATURE;
		}
		else{
			default_test_definition(&test, TYPE_SORCERY);
		}
		if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
	}

	if( event == EVENT_CHAPTER3 )
		create_legacy_effect(player, card, &the_mirari_conjecture_legacy);

	return saga( player, card, event, 3);
}

int card_thran_temporal_gateway(int player, int card, event_t event){
	/* Thran Temporal Gateway	|4
	 * Legendary Artifact
	 * |4, |T: You may put a historic permanent card from your hand onto the battlefield. */

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		char msg[50] = "Select an historical permanent.";
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, msg);
		this_test.special_selection_function = &is_historic;
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
	}

  return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
}

static int tiana_reanimation_legacy(int player, int card, event_t event){

	card_instance_t *instance = get_card_instance(player, card);

	if( eot_trigger_mode(player, card, event, ANYBODY, RESOLVE_TRIGGER_AI(player) ) ){
		seek_grave_for_id_to_reanimate(player, card, instance->targets[0].player, cards_data[instance->targets[0].card].id, REANIMATEXTRA_RETURN_TO_HAND2);
		kill_card(player, card, KILL_EXILE);
	}
	if( event == EVENT_CAN_SKIP_TURN ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int tiana_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_TIANA_SHIPS_CARETAKER ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			card_instance_t *aff = get_card_instance(affected_card_controller, affected_card);
			if( aff->kill_code > 0 ){
				instance->damage_target_player = instance->damage_target_card = -1;
				remove_status(player, card, STATUS_INVISIBLE_FX);
				if( instance->targets[11].player < 0 ){
					instance->targets[11].player = 0;
				}
				SET_BYTE2(instance->targets[11].player) = 1;
			}
		}
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_AURA;
		test.sub2 = SUBTYPE_EQUIPMENT;
		test.subtype_flag = F2_MULTISUBTYPE;

		count_for_gfp_ability_and_store_values(player, card, event, player, 0, &test, GFPC_TRACK_DEAD_CREATURES | GFPC_STORE_OWNER | GFPC_EXTRA_SKIP_TOKENS, 1);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && !check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *instance = get_card_instance( player, card );
		int k;
		for(k=1; k<MIN(10, BYTE0(result)+1); k++){
			if( instance->targets[k].player != -1 ){
				card_instance_t *leg = get_card_instance(player, create_legacy_effect(player, card, &tiana_reanimation_legacy));
				leg->targets[0] = instance->targets[k];
				leg->display_pic_csv_id = cards_data[instance->targets[k].card].id;
			}
			instance->targets[k].player = instance->targets[k].card = -1;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_tiana_ships_caretaker(int player, int card, event_t event){
	/* Tiana, Ship's Caretaker	|3|R|W
	 * Legendary Creature - Angel Artificer 3/3
	 * Flying, first strike
	 * Whenever an Aura or Equipment you control is put into a graveyard from the battlefield, you may return that card to its owner's hand at the beginning of the next end step. */

	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == tiana_effect ){
					found = 1;
					break;
				}
			}
		}
		if( ! found ){
			int legacy = create_targetted_legacy_effect(player, card, &tiana_effect, player, card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->number_of_targets = 0;
			leg->targets[0].player = player;
			leg->targets[0].card = card;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_AURA;
		test.sub2 = SUBTYPE_EQUIPMENT;
		test.subtype_flag = F2_MULTISUBTYPE;

		count_for_gfp_ability_and_store_values(player, card, event, player, 0, &test, GFPC_TRACK_DEAD_CREATURES | GFPC_STORE_OWNER | GFPC_EXTRA_SKIP_TOKENS, 0);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			card_instance_t *instance = get_card_instance( player, card );
			int k;
			for(k=0; k<MIN(10, BYTE0(result)); k++){
				if( instance->targets[k].player != -1 ){
					card_instance_t *leg = get_card_instance(player, create_legacy_effect(player, card, &tiana_reanimation_legacy));
					leg->targets[0] = instance->targets[k];
					leg->display_pic_csv_id = cards_data[instance->targets[k].card].id;
				}
				instance->targets[k].player = instance->targets[k].card = -1;
			}
		}
	}

	return 0;
}

int time_of_ice_effect(int player, int card, event_t event){

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		does_not_untap(instance->damage_target_player, instance->damage_target_card, event);
		if( ! in_play(instance->targets[0].player, instance->targets[0].card) ){
			kill_card(player, card, KILL_EXILE);
		}
	    if( event == EVENT_CARDCONTROLLED && affect_me(instance->targets[0].player, instance->targets[0].card) ){
			kill_card(player, card, KILL_EXILE);
        }
	}

	return 0;
}
int card_time_of_ice(int player, int card, event_t event){
/* Time of Ice	|3|U
 * Enchantment - Saga
 * I, II - Tap target creature an opponent controls. It doesn't untap during its controller's untap step for as long as you control ~.
 * III - Return all tapped creatures to their owners' hands. */
	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td)){
			if( pick_target(&td, "TARGET_CREATURE") ){
				tap_card(instance->targets[0].player, instance->targets[0].card);
				int legacy = create_targetted_legacy_effect(player, card, &time_of_ice_effect,
															instance->targets[0].player, instance->targets[0].card);
				card_instance_t *leg = get_card_instance(player, legacy);
				leg->targets[0].player = player;
				leg->targets[0].card = card;
				leg->number_of_targets = 1;
			}
		}
		instance->number_of_targets = 0;
	}
	if( event == EVENT_CHAPTER3 ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_TAPPED;
		new_manipulate_all(player, card, 2, &this_test, ACT_BOUNCE);
	}

	return saga(player, card, event, 3);
}

/* Tolarian Scholar	|2|U
 * Creature - Human Wizard 2/3 */

int card_torgaar_famine_incarnate(int player, int card, event_t event){
	/* Torgaar, Famine Incarnate	|6|B|B
	 * Legendary Creature - Avatar 7/6
	 * As an additional cost to cast this spell, you may sacrifice any number of creatures. This spell costs |2 less to cast for each creature sacrificed this way.
	 * When ~ enters the battlefield, up to one target player's life total becomes half their starting life total, rounded down. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if (event == EVENT_ETB_ABILITY){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER", 0, 0) )
			set_life_total(instance->targets[0].player, round_down_value(get_starting_life_total(instance->targets[0].player)));
	}

	if( event == EVENT_MODIFY_COST ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		int cless = get_updated_casting_cost(player, card, -1, event, -1);
		cless-=2*(max_can_sacrifice_as_cost(player, card, &test));
		if(cless <0)
			cless = 0;
		if( has_mana_multi(player, MANACOST_XB(cless, 2)) ){
			null_casting_cost(player, card);
			return 1;
		}
		return 0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){

		enum{
			CHOICE_SAC = 1,
			CHOICE_NORMAL
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Sacrifice creatures", card_torgaar_famine_incarnate(player, card, EVENT_MODIFY_COST), 5,
							"Cast Normally", has_mana_multi(player, MANACOST_XB(get_updated_casting_cost(player, card, -1, event, -1), 2)), 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		int cless = get_updated_casting_cost(player, card, -1, event, -1);
		if( choice == CHOICE_SAC ){
			int mana = round_up_value(cless);

			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

			int max = MIN(mana, max_can_sacrifice_as_cost(player, card, &test));
			test.qty = max;
			char sac[151];
			int cts = mark_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST, &test, sac);

			if( spell_fizzled != 1 ){
				charge_mana_multi(player, MANACOST_XB(MAX(0, cless-(2*cts)), 2));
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
			charge_mana_multi(player, MANACOST_XB(cless, 2));
		}
	}

	return 0;
}

int card_traxos_scourge_of_kroog(int player, int card, event_t event){
	    /* Traxos, Scourge of Kroog	|4
	     * Legendary Artifact Creature - Construct 7/7
	     * Trample
	     * ~ enters the battlefield tapped and doesn't untap during your untap step.
	     * Whenever you cast a historic spell, untap ~. */
	check_legend_rule(player, card, event);
	comes_into_play_tapped(player, card, event);
	does_not_untap(player, card, event);
	cast_historic_spell(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_SP_ABILITY ){
		untap_card(player, card);
	}

	return 0;
}

static const char* has_highest_power(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	if( get_power(player, card) == get_highest_power(player) )
		return NULL;

	return "must have the greatest power among creatures you control";
}
int card_triumph_of_gerrard(int player, int card, event_t event){
/* Triumph of Gerrard	|1|W
 * Enchantment - Saga
 * I, II - Put a +1/+1 counter on target creature you control with the greatest power.
 * III - Target creature you control with the greatest power gains flying, first strike, and lifelink until end of turn. */
	target_definition_t td;
	base_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(has_highest_power);
	td.allow_cancel = 0;

	if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 || event == EVENT_CHAPTER3){
		if( can_target(&td) ){
			char buffer[75];
			scnprintf(buffer, 75, "Select target creature with power %d", get_highest_power(player));
			new_pick_target(&td, buffer, 0, 1 | GS_LITERAL_PROMPT );
		}
		card_instance_t* instance = get_card_instance(player, card);
		if( event == EVENT_CHAPTER1 || event == EVENT_CHAPTER2 ){
			if( valid_target(&td) ){
				add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			}
		}
		else{
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_FLYING | KEYWORD_FIRST_STRIKE, SP_KEYWORD_LIFELINK);
		}
	}

	return saga(player, card, event, 3);
}

/* Two-Headed Giant	|2|R|R
 * Creature - Giant Warrior 4/4
 * Whenever ~ attacks, flip two coins. If both coins come up heads, ~ gains double strike until end of turn. If both coins come up tails, ~ gains menace until end of turn. */

/* Untamed Kavu	|1|G
 * Creature - Kavu 2/2
 * Kicker |3
 * Vigilance, trample
 * If ~ was kicked, it enters the battlefield with three +1/+1 counters on it. */

int card_unwind(int player, int card, event_t event){
	/* Unwind	|2|U
	 * Instant
	 * Counter target noncreature spell. Untap up to three lands. */
	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_ANY);
	td.illegal_type = TYPE_CREATURE;

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell(player, card, event, &td, 0);
		untap_lands(player, card, 3);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, &td, NULL, 1, NULL);
}

int card_urgoros_the_empty_one(int player, int card, event_t event){
	/* Urgoros, the Empty One	|4|B|B
	 * Legendary Creature - Specter 4/3
	 * Flying
	 * Whenever ~ deals combat damage to a player, that player discards a card at random. If the player can't, you draw a card. */
	check_legend_rule(player, card, event);

	if (damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS)){
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int i, to_discard0 = 0, to_discard1 = 0, to_draw = 0;
		int hc0 = hand_count[0];
		int hc1 = hand_count[1];
		for(i=0;i<times_damaged[0];i++){
			if( hc0 ){
				to_discard0++;
				hc0--;
			}
			else{
				to_draw++;
			}
		}
		for(i=0;i<times_damaged[1];i++){
			if( hc1 ){
				to_discard1++;
				hc1--;
			}
			else{
				to_draw++;
			}
		}
		new_multidiscard(0, to_discard0, 1, player);
		new_multidiscard(1, to_discard1, 1, player);
		draw_cards(player, to_draw);
	}

	return 0;
}

static int is_not_legendary_test(int unused1, intptr_t unused2, int player, int card){
	return (!is_legendary(player, card));
}
int card_urzas_ruinous_blast(int player, int card, event_t event){
/* Urza's Ruinous Blast	|4|W
 * Legendary Sorcery
 * Exile all nonland permanents that aren't legendary. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_CAN_CAST ){
		if( check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND) || check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) )
			return 1;
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = DOESNT_MATCH;
		this_test.special_selection_function = &is_not_legendary_test;
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_EXILE);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* Urza's Tome	|2
 * Artifact
 * |3, |T: Draw a card. Then discard a card unless you exile a historic card from your graveyard. */

int card_valduk_keeper_of_the_flame(int player, int card, event_t event){
	/* Valduk, Keeper of the Flame	|2|R
	 * Legendary Creature - Human Shaman 3/2
	 * At the beginning of combat on your turn, for each Aura and Equipment attached to ~, create a 3/1 |Sred Elemental creature token with trample and haste.
	   Exile those tokens at the beginning of the next end step. */
	check_legend_rule(player, card, event);

	if( beginning_of_combat(player, card, event, player) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
		token.pow = 3;
		token.tou = 1;
		token.color_forced = COLOR_TEST_RED;
		token.key_plus = KEYWORD_TRAMPLE;
		token.qty = (equipments_attached_to_me(player, card, EATM_REPORT_TOTAL) + count_auras_enchanting_me(player, card));
		token.special_code_on_generation = &haste_and_remove_token_at_end_of_next_turn;
		generate_token(&token);
	}

	return 0;
}

int card_verix_bladewing(int player, int card, event_t event){
	/* Verix Bladewing	|2|R|R
	 * Legendary Creature - Dragon 4/4
	 * Kicker |3
	 * Flying
	 * When ~ enters the battlefield, if it was kicked, create Karox Bladewing, a legendary 4/4 |Sred Dragon creature token with flying. */
	check_legend_rule(player, card, event);
	kicker(player, card, event, MANACOST_X(3));
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card))
		generate_token_by_id(player, card, CARD_ID_KAROX_BLADEWING);

	return 0;
}

/* Karox Bladewing	""(token)
 * Legendary Creature - Dragon 4/4
 * Flying */

/* Vicious Offering	|1|B
 * Instant
 * Kicker-Sacrifice a creature.
 * Target creature gets -2/-2 until end of turn. If this spell was kicked, that creature gets -5/-5 until end of turn instead. */

/* Vodalian Arcanist	|1|U
 * Creature - Merfolk Wizard 1/3
 * |T: Add |C. Spend this mana only to cast an instant or sorcery spell. */

/* Voltaic Servant	|2
 * Artifact Creature - Construct 1/3
 * At the beginning of your end step, untap target artifact. */

/* Warcry Phoenix	|3|R
 * Creature - Phoenix 2/2
 * Flying, haste
 * Whenever you attack with three or more creatures, you may pay |2|R. If you do, return ~ from your graveyard to the battlefield tapped and attacking. */

/* Warlord's Fury	|R
 * Sorcery
 * Creatures you control gain first strike until end of turn.
 * Draw a card. */

int card_weatherlight(int player, int card, event_t event){
/* Weatherlight	|4
 * Legendary Artifact - Vehicle 4/5
 * Flying
 * Whenever ~ deals combat damage to a player, look at the top five cards of your library. You may reveal a historic card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
 * Crew 3 */

	check_legend_rule(player, card, event);

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER) ){
		int amount = MIN(5, count_deck(player));
		if( amount ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select an historic card.");
			this_test.special_selection_function = &is_historic_by_internal_id;
			this_test.create_minideck = amount;
			this_test.no_shuffle = 1;
			int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			if( IS_AI(player) && selected <= -1 ){
				this_test.type = TYPE_ANY;
				selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
			}
			if( selected > -1 ){
				reveal_card(player, card, player, selected);
				amount--;
			}
			if( amount > 0 ){
				put_top_x_on_bottom_in_random_order(player, amount);
			}
		}
	}

	return vehicle(player, card, event, 3);
}

/* Weight of Memory	|3|U|U => 0x200ae9e card_thassas_bounty
 * Sorcery
 * Draw three cards. Target player puts the top three cards of their library into their graveyard. */

int card_whisper_blood_liturgist(int player, int card, event_t event){
	/* Whisper, Blood Liturgist	|3|B
	 * Legendary Creature - Human Cleric 2/2
	 * |T, Sacrifice two creatures: Return target creature card from your graveyard to the battlefield.
	 * Gatherer Rulings:
	 * 4/27/2018	Whisper can be one of the creatures sacrificed to activate its ability.
	 * 4/27/2018	Neither sacrificed creature can be the target of Whisper's ability. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card to reanimate.");

	if( event == EVENT_CAN_ACTIVATE ){
		return can_sacrifice_type_as_cost(player, 2, TYPE_CREATURE) && generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
	}

	if( event == EVENT_ACTIVATE ){
		int sacs[2] = {-1, -1};
		test_definition_t sac_test;
		new_default_test_definition(&sac_test, TYPE_CREATURE, "Select a creature to sacrifice.");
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
		generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		if( spell_fizzled != 1 ){
			kill_card(BYTE2(sacs[0]), BYTE3(sacs[0]), KILL_SACRIFICE);
			kill_card(BYTE2(sacs[1]), BYTE3(sacs[1]), KILL_SACRIFICE);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
	}

	return 0;
}

/* Wild Onslaught	|3|G
 * Instant
 * Kicker |4
 * Put a +1/+1 counter on each creature you control. If this spell was kicked, put two +1/+1 counters on each creature you control instead. */

/* Windgrace Acolyte	|4|B
 * Creature - Cat Warrior 3/2
 * Flying
 * When ~ enters the battlefield, put the top three cards of your library into your graveyard and you gain 3 life. */

int card_wizards_lightning(int player, int card, event_t event){
	/* Wizard's Lightning	|2|R
	 * Instant
	 * This spell costs |2 less to cast if you control a Wizard.
	 * ~ deals 3 damage to any target. */
	if( event == EVENT_MODIFY_COST){
		if( check_battlefield_for_subtype(player, -1, SUBTYPE_WIZARD) )
			COST_COLORLESS -= 2;
	}

	return card_lightning_bolt(player, card, event);
}

int card_wizards_retort(int player, int card, event_t event){
	/* Wizard's Retort	|1|U|U
	 * Instant
	 * This spell costs |1 less to cast if you control a Wizard.
	 * Counter target spell. */
	if( event == EVENT_MODIFY_COST){
		if( check_battlefield_for_subtype(player, -1, SUBTYPE_WIZARD) )
			COST_COLORLESS--;
	}

	return card_counterspell(player, card, event);
}

/* Yargle, Glutton of Urborg	|4|B
 * Legendary Creature - Frog Spirit 9/3 */

int card_yavimaya_sapherd(int player, int card, event_t event){
/* Yavimaya Sapherd	|2|G
 * Creature - Fungus 2/2
 * When ~ enters the battlefield, create a 1/1 |Sgreen Saproling creature token. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_SAPROLING);
	}

	return 0;
}

int card_yawgmoths_vile_offering(int player, int card, event_t event){
	/* Yawgmoth's Vile Offering	|4|B
	 * Legendary Sorcery
	 * Put up to one target creature or planeswalker card from a graveyard onto the battlefield under your control. Destroy up to one target creature or planeswalker. Exile ~. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_CAN_CAST ){
		if( check_battlefield_for_subtype(player, TYPE_CREATURE, SUBTYPE_LEGEND) || check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, -1) )
			return 1;
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select target creature or planeswalker card.");

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAST_SPELL ){
		if( (new_special_count_grave(player, &test) && ! graveyard_has_shroud(player)) || (new_special_count_grave(1-player, &test) && ! graveyard_has_shroud(1-player)) )
			select_target_from_either_grave(player, card, SFG_NO_SPELL_FIZZLED, AI_MAX_CMC, AI_MAX_CMC, &test, 1, 2);

		if( generic_spell(player, card, EVENT_CAN_CAST, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL) )
			generic_spell(player, card, event, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, instance->targets[1].player, 2);
		if( selected != -1 ){
			reanimate_permanent(player, card, instance->targets[1].player, selected, REANIMATE_DEFAULT);
		}
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

int card_zahid_djinn_of_the_lamp(int player, int card, event_t event){
	/* Zahid, Djinn of the Lamp	|4|U|U
	 * Legendary Creature - Djinn 5/6
	 * You may pay |3|U and tap an untapped artifact you control rather than pay this spell's mana cost.
	 * Flying */

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_ARTIFACT);
	this_test.state = STATE_TAPPED;
	this_test.state_flag = DOESNT_MATCH;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_MODIFY_COST ){
		if( has_mana_multi(player, MANACOST_XU(3, 1)) && check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			null_casting_cost(player, card);
			instance->info_slot = 1;
		}
		else{
			instance->info_slot = 0;
			int cless = get_updated_casting_cost(player, card, -1, event, 4);
			if( ! has_mana_multi(player, cless, 0, 1, 0, 0, 0) ){
				infinite_casting_cost();
			}
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->info_slot == 1){
			int choice = 0;
			if( has_mana_to_cast_id(player, event, get_id(player, card)) ){
				if( has_mana_multi(player, MANACOST_XU(3, 1)) && check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
					choice = do_dialog(player, player, card, -1, -1, " Play normally\n Pay 3U and tap an artifact\n Cancel", 1);
				}
			}
			else{
				choice = 1;
			}

			if( choice == 0 ){
				if( instance->info_slot == 1 ){
					charge_mana_from_id(player, card, event, get_id(player, card));
				}
			}
			else if( choice == 1 ){
					charge_mana_multi(player, MANACOST_XU(3, 1));
					if( spell_fizzled != 1 ){
						if( player != AI ){
							target_definition_t td;
							default_target_definition(player, card, &td, TYPE_ARTIFACT);
							td.allowed_controller = player;
							td.preferred_controller = player;
							td.illegal_abilities = 0;
							td.illegal_state = STATE_TAPPED;
							if( new_pick_target(&td, "Select an artifact to tap", 0, 1 | GS_LITERAL_PROMPT) ){
								tap_card(instance->targets[0].player, instance->targets[0].card);
							}
						}
						else{
							int result = check_battlefield_for_special_card(player, card, player, 2, &this_test);
							if( result != -1 ){
								tap_card(player, result);
							}
							else{
								spell_fizzled = 1;
							}
						}
					}
			}
			else{
				spell_fizzled = 1;
			}
			if (spell_fizzled == 1 && instance->targets[0].card != -1){
				untap_card_no_event(instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return 0;
}

int card_zhalfirin_void(int player, int card, event_t event){
	/* Zhalfirin Void	""
	 * Land
	 * When ~ enters the battlefield, scry 1.
	 * |T: Add |C. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		scry(player, 1);

	return plain_mana_producer(player, card, event);
}

