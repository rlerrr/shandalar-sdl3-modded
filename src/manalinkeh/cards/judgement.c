#include "manalink.h"
#include "../wish_pool.h"

extern int g_duel_mode_flags, g_duel_creature_type;
unsigned char manalinkeh_wish_collection_used[500];

int manalinkeh_wish_collection_slot(int iid)
{
  for (int slot = 0; slot < 500; ++slot)
    if (deck[slot] != -1 && (deck[slot] & ADVENTURE_DECK_AVAILABLE)
        && !manalinkeh_wish_collection_used[slot] && adventure_deck_card_id(deck[slot]) == iid)
      return slot;
  return -1;
}

static int campaign_wish_filter(int iid, intptr_t context, int player, int card)
{
  const test_definition_t* original = (const test_definition_t*)context;
  return manalinkeh_wish_collection_slot(iid) >= 0
    && (!original->special_selection_function
        || original->special_selection_function(iid, original->value_for_special_selection_function, player, card));
}

static void infectious_rage_attach(int source_player, int source_card, int p, int c){
 card_instance_t *effect = get_card_instance(source_player, source_card), *entry = get_card_instance(p, c);
 entry->damage_target_player = entry->targets[0].player = effect->targets[15].player;
 entry->damage_target_card = entry->targets[0].card = effect->targets[15].card;
 entry->number_of_targets = 1;
 set_special_flags3(p, c, SF3_IN_PLAY_DIRECTLY);
 set_special_flags(p, c, SF_TARGETS_ALREADY_SET);
}


static int serene_sunset_effect(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	card_instance_t *damage = combat_damage_being_prevented(event);
	if( damage && damage->damage_source_player == instance->damage_target_player && damage->damage_source_card == instance->damage_target_card ){
		damage->info_slot = 0;
	}
	if( event == EVENT_CLEANUP ){ kill_card(player, card, KILL_EXILE); }
	return 0;
}


static int trained_pronghorn_prevent_damage(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	card_instance_t *damage = damage_being_prevented(event);
	if( damage && damage->damage_target_player == instance->damage_target_player
		&& damage->damage_target_card == instance->damage_target_card ){
		prevent_damage(affected_card_controller, affected_card, -1);
	}
	if( event == EVENT_CLEANUP ){ kill_card(player, card, KILL_REMOVE); }
	return 0;
}

static const char* venomous_vines_target(int who_chooses, int player, int card, int source_player, int source_card){
	return is_enchanted(player, card) ? NULL : "Select an enchanted permanent.";
}


static int mirror_wall_attack_until_eot(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_ABILITIES && affect_me(instance->damage_target_player, instance->damage_target_card)
		&& in_play(instance->damage_target_player, instance->damage_target_card) ){
		add_status(instance->damage_target_player, instance->damage_target_card, STATUS_WALL_CAN_ATTACK);
	}
	if( event == EVENT_CLEANUP ){ kill_card(player, card, KILL_REMOVE); }
	return 0;
}

#include "magic/src/duel_host.h"

// Functions
void generic_wish_effect(int player, int card, test_definition_t *test, int ai_card){
	if( get_id(player, card) == CARD_ID_DEATH_WISH ){
		int amount = (life[player]+1)/2;
		lose_life(player, amount);
	}
	int iid = -1;
	if( player == HUMAN ){
		int campaign = (g_duel_mode_flags & 1) && g_duel_creature_type >= 0;
		test_definition_t owned = *test;
		if (campaign){
			owned.special_selection_function = campaign_wish_filter;
			owned.value_for_special_selection_function = (intptr_t)test;
		}
		/* Wishes say "may choose"; an empty collection must remain cancellable. */
		iid = new_card_from_list(player, 4, campaign ? &owned : test);
		if (iid >= 0){
			int slot = campaign ? manalinkeh_wish_collection_slot(iid) : -1;
			if (add_card_to_hand(player, iid) >= 0 && slot >= 0)
				manalinkeh_wish_collection_used[slot] = 1;
		}
	}
	else{
		int id = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_VALUE, -1, test);
		if( id > -1 ){
			iid = deck_ptr[player][id];
		}
		else{
			iid = get_internal_card_id_from_csv_id(ai_card);
		}
		int card_added = add_card_to_hand(player, iid);
		reveal_card(player, card, player, card_added);
	}
	if (iid != -1){
		update_rules_engine(check_card_for_rules_engine(iid));
	}
}

int generic_wish(int player, int card, event_t event, int type, int ai_card){
    /* You may choose a ... card you own from outside the game, reveal that card, and put it into your hand. Exile this. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_RESOLVE_SPELL){
		test_definition_t test;
		default_test_definition(&test, type);
		generic_wish_effect(player, card, &test, ai_card);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

// Cards

int card_ancestors_chosen(int player, int card, event_t event){
	/* CARD_ID_ANCESTORS_CHOSEN	1738
	Ancestor's Chosen	|5|W|W
	Creature - Human Cleric 4/4
	First strike (This creature deals combat damage before creatures without first strike.)
	When ~ enters the battlefield, you gain 1 life for each card in your graveyard. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, count_graveyard(player));
	}

	return 0;
}

int card_anger(int player, int card, event_t event){
	/* Anger	|3|R
	 * Creature - Incarnation 2/2
	 * Haste
	 * As long as ~ is in your graveyard and you control |Ha Mountain, creatures you control have haste. */

	haste(player, card, event);
	/*
		if( event == EVENT_GRAVEYARD_ABILITY ){
			if( affected_card_controller == player && in_play(affected_card_controller, affected_card) ){
				if( count_subtype(player, TYPE_LAND, SUBTYPE_MOUNTAIN) > 0 || count_cards_by_id(HUMAN, CARD_ID_SPAT) > 0 ) {
					give_haste( affected_card_controller, affected_card );
				}
			}
		}
	*/
	return 0;
}

int card_anurid_brushhopper(int player, int card, event_t event){
	/* CARD_ID_ANURID_BRUSHHOPPER	5902
	Anurid Brushhopper	|1|G|W
	Creature - Frog Beast 3/4
	Discard two cards: Exile ~. Return it to the battlefield under its owner's control at the beginning of the next end step. */

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 1 ){
		return generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			new_multidiscard(player, 2, 0, player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(instance->parent_controller, instance->parent_card) ){
			remove_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

int card_anurid_swarmsnapper(int player, int card, event_t event)
{
	/* CARD_ID_ANURID_SWARMSNAPPER	5903
	Anurid Swarmsnapper	|2|G
	Creature - Frog Beast 1/4
	Reach (This creature can block creatures with flying.)
	|1|G: ~ can block an additional creature this turn. */

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		card_instance_t* instance = get_card_instance(player, card);
		can_block_additional_until_eot(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 1);
	}

	return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XG(1,1), 0, NULL, NULL);
}

int card_arcane_teachings(int player, int card, event_t event){
	/* Arcane Teachings	|2|R	0x2003900
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+2 and has "|T: This creature deals 1 damage to any target." */
	if(	(event == EVENT_POWER || event == EVENT_TOUGHNESS) && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t* instance = in_play(player, card);
		if (instance && affect_me(instance->damage_target_player, instance->damage_target_card))
			event_result += 2;
	}

	return card_hermetic_study(player, card, event);
}

int card_aven_fogbringer(int player, int card, event_t event){
	/* CARD_ID_AVEN_FOGBRINGER	5905
	Aven Fogbringer	{3}{U}
	Creature — Bird Wizard
	Flying
	When this creature enters, return target land to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		card_instance_t *instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_LAND") ){ bounce_permanent(instance->targets[0].player, instance->targets[0].card); }
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_aven_warcraft(int player, int card, event_t event){
	/* CARD_ID_AVEN_WARCRAFT	5906
	Aven Warcraft	{2}{W}
	Instant
	Creatures you control get +0/+2 until end of turn.
	Threshold — If there are seven or more cards in your graveyard, choose a color. Creatures you control also gain protection from the chosen color until end of turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		int protection = has_threshold(player) ? select_a_protection(player) : 0;
		pump_subtype_until_eot(player, card, player, -1, 0, 2, protection, 0);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_balthor_the_defiled(int player, int card, event_t event){
	/* CARD_ID_BALTHOR_THE_DEFILED	5907
	Balthor the Defiled	|2|B|B
	Legendary Creature - Zombie Dwarf 2/2
	Minion creatures get +1/+1.
	|B|B|B, Exile ~: Each player returns all |Sblack and all |Sred creature cards from his or her graveyard to the battlefield. */

	check_legend_rule(player, card, event);

	boost_creature_type(player, card, event, SUBTYPE_MINION, 1, 1, 0, BCT_INCLUDE_SELF);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK) | get_sleighted_color_test(player, card, COLOR_TEST_RED);
		APNAP(p, {new_reanimate_all(p, -1, p, &this_test, REANIMATE_DEFAULT);};);
	}

	return generic_activated_ability(player, card, event, GAA_RFG_ME, MANACOST_B(3), 0, NULL, NULL);
}

int card_battle_screech(int player, int card, event_t event){
	/* Battle Screech	|2|W|W
	 * Sorcery
	 * Put two 1/1 |Swhite Bird creature tokens with flying onto the battlefield.
	 * Flashback-Tap three untapped |Swhite creatures you control. */

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_GRAVEYARD_ABILITY){
		if( can_pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    target_definition_t td;
		    default_target_definition(player, card, &td, TYPE_CREATURE);
		    td.allowed_controller = player;
		    td.preferred_controller = player;
		    td.illegal_abilities = 0;
		    td.illegal_state = TARGET_STATE_TAPPED;
		    td.required_color = COLOR_TEST_WHITE;
		    if( target_available(player, card, &td) >= 3 && can_sorcery_be_played(player, event) ){
			    return GA_PLAYABLE_FROM_GRAVE;
		    }
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		if( pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    target_definition_t td;
		    default_target_definition(player, card, &td, TYPE_CREATURE);
		    td.allowed_controller = player;
		    td.preferred_controller = player;
		    td.illegal_abilities = 0;
		    td.illegal_state = TARGET_STATE_TAPPED;
		    td.required_color = COLOR_TEST_WHITE;

		   int tapped[3];
		   int tc = 0;
		   while( tc < 3 ){
				  if( new_pick_target(&td, "Select an untapped white creature you control.", tc, GS_LITERAL_PROMPT) ){
					  state_untargettable(instance->targets[tc].player, instance->targets[tc].card, 1);
					  tapped[tc] = instance->targets[tc].card;
					  tc++;
				  }
				  else{
					   break;
				 }
		  }
		   int i;
		   for(i=0; i<3; i++){
			   state_untargettable(player, tapped[i], 0);
			   if( tc == 3 ){
				   tap_card(player, tapped[i]);
			   }
		   }
		   if( tc < 3 ){
			   spell_fizzled = 1;
			   return 0;
		   }
		   return GAPAID_EXILE;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		generate_tokens_by_id(player, card, CARD_ID_BIRD, 2);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return basic_spell(player, card, event);
}

int card_battlefield_scrounger(int player, int card, event_t event){
	/*
	Battlefield Scrounger |3|G|G|
	Creature - Centaur 3/3
	Threshold - Put three cards from your graveyard on the bottom of your library: ~ gets +3/+3 until end of turn.
		Activate this ability only once each turn, and only if seven or more cards are in your graveyard.
	*/

	if( (event == EVENT_CAN_ACTIVATE && has_threshold(player)) || event == EVENT_CLEANUP ){
		return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			card_instance_t *instance = get_card_instance(player, card);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on bottom of your library.");
			int result = select_multiple_cards_from_graveyard(player, player, 0, AI_MIN_VALUE, &this_test, 3, &instance->targets[0]);
			if( result == 3 ){
				int i;
				for(i = 2; i > -1; i--){
					from_graveyard_to_deck(player, instance->targets[i].player, 2);
				}
				instance->targets[2].player = 1 << player;
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 3, 3);
	}

	return 0;
}

int card_battlewise_aven(int player, int card, event_t event){
	/* CARD_ID_BATTLEWISE_AVEN	5911
	Battlewise Aven	{3}{W}
	Creature — Bird Soldier
	Flying
	Threshold — As long as there are seven or more cards in your graveyard, this creature gets +1/+1 and has first strike. */
	if( !in_play(player, card) || is_humiliated(player, card, AL_STATIC) ){ return 0; }

	if( has_threshold(player) ){ modify_pt_and_abilities(player, card, event, 1, 1, KEYWORD_FIRST_STRIKE); }
	return 0;
}

int card_benevolent_bodyguard(int player, int card, event_t event){
	/* CARD_ID_BENEVOLENT_BODYGUARD	5912
	Benevolent Bodyguard	|W
	Creature - Human Cleric 1/1
	Sacrifice ~: Target creature you control gains protection from the color of your choice until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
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

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_book_burning(int player, int card, event_t event){
	/* CARD_ID_BOOK_BURNING	5913
	Book Burning	|1|R
	Sorcery
	Any player may have ~ deal 6 damage to him or her. If no one does, target player puts the top six cards of his or her library into his or her graveyard. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int i;
			int dmg = 0;
			for(i=0; i<2; i++){
				int ai_choice = 0;
				if( life[i] - 6 < 6 ){
					ai_choice = 1;
				}
				int choice = do_dialog(i, player, card, -1, -1, " Take 6 damage\n No thanks", ai_choice);
				if( choice == 0 ){
					damage_player(i, 6, player, card);
					dmg = 1;
					break;
				}
			}
			if( dmg != 1 ){
				mill(instance->targets[0].player, 6);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

// brawn --> vanilla

int card_breaking_point(int player, int card, event_t event){
	/* CARD_ID_BREAKING_POINT	5916
	Breaking Point	|1|R|R
	Sorcery
	Any player may have ~ deal 6 damage to him or her. If no one does, destroy all creatures. Creatures destroyed this way can't be regenerated. */

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		int dmg = 0;
		for(i=0; i<2; i++){
			int ai_choice = 0;
			if( life[i] - 6 < 6 ){
				ai_choice = 1;
			}
			int choice = do_dialog(i, player, card, -1, -1, " Take 6 damage\n No thanks", ai_choice);
			if( choice == 0 ){
				damage_player(i, 6, player, card);
				dmg = 1;
				break;
			}
		}
		if( dmg != 1 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			new_manipulate_all(player, card, 2, &this_test, ACT_KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_browbeat(int player, int card, event_t event){

	/* Browbeat	|2|R
	 * Sorcery
	 * Any player may have ~ deal 5 damage to him or her. If no one does, target player draws three cards. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	if(event == EVENT_RESOLVE_SPELL ){
		if (valid_target(&td)){
			int AI_choice = 1;
			if(life[AI] > 9 && player != AI ){
				AI_choice = 0;
			}
			int took_damage = 0;
			APNAP(p,
				  if (!took_damage && do_dialog(p, player, card, -1, -1, " Take 5\n No Thanks", AI_choice) == 0){
					took_damage = 1;
					damage_player(p, 5, player, card);
				  });
			if( !took_damage ){
				draw_cards(instance->targets[0].player, 3);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_burning_wish(int player, int card, event_t event){
	/* CARD_ID_BURNING_WISH	5918
	Burning Wish	|1|R
	Sorcery
	You may choose a sorcery card you own from outside the game, reveal that card, and put it into your hand. Exile ~. */

	return generic_wish(player, card, event, TYPE_SORCERY, CARD_ID_FIREBALL );
}

int card_cabal_therapy(int player, int card, event_t event){

	/* Cabal Therapy	|B
	 * Sorcery
	 * Name a nonland card. Target player reveals his or her hand and discards all cards with that name.
	 * Flashback-Sacrifice a creature. */

	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_GRAVEYARD_ABILITY && event != EVENT_PAY_FLASHBACK_COSTS ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if(event == EVENT_GRAVEYARD_ABILITY){
		card_instance_t *instance = get_card_instance(player, card);
		if( can_pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    test_definition_t test;
		    new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		    if( new_can_sacrifice_as_cost(player, card, &test) && can_sorcery_be_played(player, event) ){
			    return GA_PLAYABLE_FROM_GRAVE;
		    }
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		card_instance_t *instance = get_card_instance(player, card);
		if( pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    test_definition_t test;
		    new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		    if( new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
			    return GAPAID_EXILE;
		    }
		}
	}

	if (event == EVENT_RESOLVE_SPELL){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) && hand_count[instance->targets[0].player] > 0){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a nonland card.");
			this_test.type_flag = DOESNT_MATCH;
			int result = name_a_card(player, instance->targets[0].player, &this_test, 3);
			if( result > -1 ){
				test_definition_t this_test2;
				default_test_definition(&this_test2, TYPE_ANY);
				this_test2.id = result;

				ec_definition_t this_definition;
				default_ec_definition(instance->targets[0].player, instance->targets[0].player, &this_definition);
				this_definition.effect = EC_DISCARD | EC_ALL_WHICH_MATCH_CRITERIA;
				new_effect_coercion(&this_definition, &this_test2);
			}
		}
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_cabal_trainee(int player, int card, event_t event){
	/* CARD_ID_CABAL_TRAINEE	5920
	Cabal Trainee	{B}
	Creature — Human Minion
	Sacrifice this creature: Target creature gets -2/-0 until end of turn. */

	if( !IS_GAA_EVENT(event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, -2, 0);
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_centaur_rootcaster(int player, int card, event_t event){
	/* CARD_ID_CENTAUR_ROOTCASTER	5923
	Centaur Rootcaster	{3}{G}
	Creature — Centaur Druid
	Whenever this creature deals combat damage to a player, you may search your library for a basic land card, put that card onto the battlefield tapped, then shuffle. */

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRIGGER_OPTIONAL) ){
		tutor_basic_land(player, 1, 1);
	}
	return 0;
}

int card_cephalid_constable(int player, int card, event_t event){

	/* Cephalid Constable	|1|U|U
	 * Creature - Cephalid Wizard 1/1
	 * Whenever ~ deals combat damage to a player, return up to that many target permanents that player controls to their owners' hands. */

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE |
							DDBM_REPORT_DAMAGE_DEALT))
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		int damages[2] = { BYTE0(instance->targets[16].player), BYTE1(instance->targets[16].player) };
		instance->targets[1].player = instance->targets[16].player = 0;
		APNAP(p,{
					if( times_damaged[p] ){
						int i;
						for(i=0; i<damages[p]; i++){
							target_definition_t td;
							default_target_definition(player, card, &td, TYPE_PERMANENT);
							td.allowed_controller = p;
							td.preferred_controller = p;

							if( can_target(&td) ){
									if( new_pick_target(&td, "Select target permanent damaged player controls.", i, GS_LITERAL_PROMPT) ){
										state_untargettable(instance->targets[i].player, instance->targets[i].card, 1);
									}

							}
							else{
								break;
							}
						}
					}
				}
		);
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			bounce_permanent(instance->targets[i].player, instance->targets[i].card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_cephalid_inkshrouder(int player, int card, event_t event){
	/* CARD_ID_CEPHALID_INKSHROUDER	5925
	Cephalid Inkshrouder	|2|U
	Creature - Cephalid 2/1
	Discard a card: ~ gains shroud until end of turn and can't be blocked this turn. (A creature with shroud can't be the target of spells or abilities.) */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, KEYWORD_SHROUD, SP_KEYWORD_UNBLOCKABLE);
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_chastise(int player, int card, event_t event){
	/* CARD_ID_CHASTISE	991
	Chastise	|3|W
	Instant
	Destroy target attacking creature. You gain life equal to its power. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = get_power(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			gain_life(player, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target attacking creature.", 1, NULL);
}

	/* CARD_ID_COMMANDER_EESHA	5926	-> Vanilla legendary
	Commander Eesha	|2|W|W
	Legendary Creature - Bird Soldier 2/4
	Flying, protection from creatures */

int card_crush_of_wurms(int player, int card, event_t event){
	/* CARD_ID_CRUSH_OF_WURMS	5927
	Crush of Wurms	|6|G|G|G
	Sorcery
	Create three 6/6 |Sgreen Wurm creature tokens.
	Flashback |9|G|G|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_WURM, &token);
		token.qty = 3;
		token.pow = 6;
		token.tou = 6;
		generate_token(&token);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return do_flashback(player, card, event, MANACOST_XG(6, 3));
}

int card_cunning_wish(int player, int card, event_t event){
	/* CARD_ID_CUNNING_WISH	5928
	Cunning Wish	|2|U
	Instant
	You may choose an instant card you own from outside the game, reveal that card, and put it into your hand. Exile ~. */

	return generic_wish(player, card, event, TYPE_INSTANT | TYPE_INTERRUPT, CARD_ID_ANCESTRAL_RECALL );
}

int card_death_wish(int player, int card, event_t event){
	/* CARD_ID_DEATH_WISH	5929
	Death Wish	|1|B|B
	Sorcery
	You may choose a card you own from outside the game and put it into your hand. You lose half your life, rounded up. Exile ~. */

	return generic_wish(player, card, event, TYPE_ANY, CARD_ID_LILIANA_OF_THE_DARK_REALMS );
}

int card_dwarven_bloodboiler(int player, int card, event_t event){
	/*
	Dwarven Bloodboiler |R|R|R
	Creature - Dwarf 2/2
	Tap an untapped Dwarf you control: Target creature gets +2/+0 until end of turn.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;
	td1.preferred_controller = player;
	td1.illegal_state = TARGET_STATE_TAPPED;
	td1.illegal_abilities = 0;
	td1.required_subtype = SUBTYPE_DWARF;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return can_target(&td1);
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int tapped = -1;
			if( new_pick_target(&td, "Select an untapped Dwarf you control.", 0, 1 | GS_LITERAL_PROMPT) ){
				tapped = instance->targets[0].card;
				instance->number_of_targets = 0;
				if( pick_target(&td, "TARGET_CREATURE") ){
					tap_card(player, tapped);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
											instance->targets[0].player, instance->targets[0].card, 2, 0);
		}
	}

	return 0;
}

int card_dwarven_driller(int player, int card, event_t event){
	/* CARD_ID_DWARVEN_DRILLER	5932
	Dwarven Driller	|3|R
	Creature - Dwarf 2/2
	|T: Destroy target land unless its controller has ~ deal 2 damage to him or her. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int ai_choice = 0;
			if( life[instance->targets[0].player] - 2 < 6 ){
				ai_choice = 1;
			}
			int choice = do_dialog(instance->targets[0].player, player, card, -1, -1, " Take 2 damage\n No thanks", ai_choice);
			if( choice == 0 ){
				damage_player(instance->targets[0].player, 2, player, card);
			}
			else{
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_LAND");
}

int card_earsplitting_rats(int player, int card, event_t event){
	/* CARD_ID_EARSPLITTING_RATS	5934
	Earsplitting Rats	{3}{B}
	Creature — Rat
	When this creature enters, each player discards a card.
	Discard a card: Regenerate this creature. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		APNAP(p, { discard(p, 0, player); };);
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		regenerate_or_shield(player, instance->parent_card, instance->parent_controller, instance->parent_card);
	}
	return generic_activated_ability(player, card, event, GAA_DISCARD | GAA_REGENERATION, MANACOST0, 0, NULL, NULL);
}

int card_elephant_guide(int player, int card, event_t event)
{
  /* Elephant Guide	|2|G
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature gets +3/+3.
   * When enchanted creature dies, put a 3/3 |Sgreen Elephant creature token onto the battlefield. */

  if (attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY))
	generate_token_by_id(player, card, CARD_ID_ELEPHANT);

  return generic_aura(player, card, event, player, 3, 3, 0, 0, 0, 0, 0);
}

int card_ember_shot(int player, int card, event_t event){
	/* CARD_ID_EMBER_SHOT	5936
	Ember Shot	{6}{R}
	Instant
	Ember Shot deals 3 damage to any target.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
			draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_envelop(int player, int card, event_t event){
	/* CARD_ID_ENVELOP	5937
	Envelop	|U
	Instant
	Counter target sorcery spell. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SORCERY);

	return counterspell(player, card, event, &td, 0);
}

int card_epic_struggle(int player, int card, event_t event){

	/* Epic Struggle	|2|G|G
	 * Enchantment
	 * At the beginning of your upkeep, if you control twenty or more creatures, you win the game. */

	if( (event == EVENT_SHOULD_AI_PLAY ||
		 (current_turn == player && upkeep_trigger(player, card, event))) &&
		count_subtype(player, TYPE_CREATURE, -1) >= 20
	  ){
		lose_the_game(1-player);
	}

	if (event == EVENT_SHOULD_AI_PLAY){
		int creatures = count_subtype(player, TYPE_CREATURE, -1) - 10;
		if (creatures > 10){
			if (player == AI){
				ai_modifier += creatures * creatures * creatures;
			} else if (creatures >= 5){
				ai_modifier -= creatures * creatures * creatures;
			}
		}
	}

	return global_enchantment(player, card, event);
}

// filth --> vanilla

// elemental card --> rhino token

int card_exoskeletal_armor(int player, int card, event_t event){
	/* CARD_ID_EXOSKELETAL_ARMOR	5939
	Exoskeletal Armor	{1}{G}
	Enchantment — Aura
	Enchant creature
	Enchanted creature gets +X/+X, where X is the number of creature cards in all graveyards. */

	int amount = count_graveyard_by_type(player, TYPE_CREATURE) + count_graveyard_by_type(1-player, TYPE_CREATURE);
	return generic_aura(player, card, event, player, amount, amount, 0, 0, 0, 0, 0);
}

int card_firecat_blitz(int player, int card, event_t event){
	/* CARD_ID_FIRECAT_BLITZ	5941
	Firecat Blitz	|X|R|R
	Sorcery
	Create X 1/1 |Sred Elemental Cat creature tokens with haste. Exile them at the beginning of the next end step.
	Flashback-|R|R, Sacrifice X |H1Mountains. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return do_flashback(player, card, event, MANACOST_R(2));
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( get_flashback(player, card) ){
			set_special_flags2(player, card, SF2_X_SPELL);
			int sn = 0;
			if( can_sacrifice_type_as_cost(player, 1, TYPE_LAND) ){
				int mountain_number = count_subtype(player, TYPE_LAND, SUBTYPE_MOUNTAIN);
				int sacced[mountain_number];
				test_definition_t test;
				new_default_test_definition(&test, TYPE_LAND, "Select a Mountain to sacrifice.");
				test.subtype = SUBTYPE_MOUNTAIN;
				while( sn < mountain_number ){
						int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
						if (!sac){
							break;
						}
						state_untargettable(BYTE2(sac), BYTE3(sac), 1);
						sacced[sn] = BYTE3(sac);
						sn++;
				}
				int i;
				for(i=(sn-1); i>-1; i--){
					kill_card(player, sacced[i], KILL_SACRIFICE);
				}
			}
			instance->info_slot = sn;
		}
		else{
			if( check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				return 0;
			}
			if( (played_for_free(player, card) || is_token(player, card)) && ! get_flashback(player, card) ){
				instance->info_slot = 0;
				return 0;
			}
			return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ELEMENTAL_CAT, &token);
		token.qty = instance->info_slot;
		token.pow = token.tou = 1;
		token.legacy = 1;
		token.special_code_for_legacy = &haste_and_remove_eot;
		generate_token(&token);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_flaring_pain(int player, int card, event_t event){
	/* CARD_ID_FLARING_PAIN	5942
	Flaring Pain	|1|R
	Instant
	Damage can't be prevented this turn.
	Flashback |R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		damage_cannot_be_prevented_until_eot(player, card);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}
	return do_flashback(player, card, event, MANACOST_R(1));
}

int card_flash_of_insight(int player, int card, event_t event){
	/* CARD_ID_FLASH_OF_INSIGHT	5943
	Flash of Insight	|X|1|U
	Instant
	Look at the top X cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order.
	Flashback-|1|U, Exile X |Sblue cards from your graveyard. (You may cast this card from your graveyard for its flashback cost, then exile it.
	You can't exile ~ to pay for its own flashback cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return do_flashback(player, card, event, MANACOST_XU(1, 1));
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( get_flashback(player, card) ){
			set_special_flags2(player, card, SF2_X_SPELL);
			instance->info_slot = 0;
			char msg[100] = "Select a blue card to exile.";
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, msg);
			this_test.color = COLOR_TEST_BLUE;
			while( new_special_count_grave(player, &this_test) > 0 ){
					if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) > -1 ){
						instance->info_slot++;
					}
					else{
						break;
					}
			}
		}
		else{
			if( check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				return 0;
			}
			if( (played_for_free(player, card) || is_token(player, card)) && ! get_flashback(player, card) ){
				instance->info_slot = 0;
				return 0;
			}
			charge_mana(player, COLOR_ANY, -1);
			return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot > 0 ){
			impulse_effect(player, instance->info_slot, 0);
		}
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

int card_fledgling_dragon(int player, int card, event_t event){
	/* CARD_ID_FLEDGLING_DRAGON	5944
	Fledgling Dragon	|2|R|R
	Creature - Dragon 2/2
	Flying
	Threshold - As long as seven or more cards are in your graveyard, ~ gets +3/+3 and has "|R: ~ gets +1/+0 until end of turn." */

	if( has_threshold(player) && ! is_humiliated(player, card, AL_STATIC) ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
			event_result += 3;
		}
		return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1, 0);
	}
	return 0;
}

int card_forcemage_advocate(int player, int card, event_t event){
	/*
	Forcemage Advocate |1|G
	Creature - Centaur Shaman 2/1
	{T}: Return target card from an opponent's graveyard to his or her hand. Put a +1/+1 counter on target creature.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_ANY);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_target(&td) ){
			return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL,
																	TYPE_ANY, &this_test, GS_GRAVE_RECYCLER_OPP_GRAVE);
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) && pick_target(&td, "TARGET_CREATURE") ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select target card.");
			if( select_target_from_grave_source(player, card, 1 - player, 0, AI_MIN_VALUE, &test, 1) == -1){
				spell_fizzled = 1;
			}
			else{
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}

		int selected = validate_target_from_grave_source(player, card, 1 - player, 1);
		if (selected != -1){
			from_grave_to_hand(1 - player, selected, TUTOR_HAND);
		}
	}

	return 0;
}

int card_funeral_pyre(int player, int card, event_t event){
	/* CARD_ID_FUNERAL_PYRE	5947
	Funeral Pyre	{W}
	Instant
	Exile target card from a graveyard. Its owner creates a 1/1 white Spirit creature token with flying. */

	if( !IS_GS_EVENT(player, card, event) ){ return 0; }
	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");
	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int owner = instance->targets[0].player;
		int selected = validate_target_from_grave_source(player, card, owner, 1);
		if( selected >= 0 ){
			rfg_card_from_grave(owner, selected);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SPIRIT, &token);
			token.t_player = owner;
			token.pow = token.tou = 1;
			token.color_forced = COLOR_TEST_WHITE;
			token.key_plus = KEYWORD_FLYING;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test);
}

int card_genesis(int player, int card, event_t event){
	/* CARD_ID_GENESIS	5948
	Genesis	|4|G
	Creature - Incarnation 4/4
	At the beginning of your upkeep, if ~ is in your graveyard, you may pay |2|G. If you do, return target creature card from your graveyard to your hand. */

	if( event == EVENT_GRAVEYARD_ABILITY_UPKEEP ){
		if( has_mana_multi(player, MANACOST_XG(2, 1)) && ! graveyard_has_shroud(2) ){
			int choice = do_dialog(player, player, card, -1, -1," Return a creature\n Pass", 0);
			if( choice == 0 ){
				charge_mana_multi(player, MANACOST_XG(2, 1));
				if( spell_fizzled != 1 ){
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
					if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test) <= -1 ){
						spell_fizzled = 1;
					}
				}
			}
		}
		return -2;
	}
	return 0;
}

int card_glory(int player, int card, event_t event){
	/* Glory	|3|W|W
	 * Creature - Incarnation 3/3
	 * Flying
	 * |2|W: Choose a color. Creatures you control gain protection from the chosen color until end of turn. Activate this ability only if ~ is in your graveyard. */

	if(event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XW(2, 1))){
		return GA_BASIC;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi(player, MANACOST_XW(2, 1));
		if( spell_fizzled != 1 ){
			return GAPAID_REMAIN_IN_GRAVE;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY ){
		pump_subtype_until_eot(player, card, player, -1, 0, 0, select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0);
	}
	return 0;
}

int card_golden_wish(int player, int card, event_t event){
	/* Golden Wish	|3|W|W
	 * Sorcery
	 * You may choose an artifact or enchantment card you own from outside the game, reveal that card, and put it into your hand. Exile ~. */

	return generic_wish(player, card, event, TYPE_ARTIFACT | TYPE_ENCHANTMENT, CARD_ID_MOAT );
}

int card_goretusk_firebeast(int player, int card, event_t event){
	/* CARD_ID_GORETUSK_FIREBEAST	5952
	Goretusk Firebeast	{5}{R}
	Creature — Elemental Boar Beast
	When this creature enters, it deals 4 damage to target player or planeswalker. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER") ){
			damage_target0(player, card, 4);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_grip_of_amnesia(int player, int card, event_t event){
	/*
	Grip of Amnesia |1|U  0x201250e
	Instant
	Counter target spell unless its controller exiles all cards from his or her graveyard.
	Draw a card.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += count_graveyard(1-player);
	}
	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			int choice = 0;
			int ai_choice = 1;
			if( count_graveyard(instance->targets[0].player) <= 5 ){
				ai_choice = 0;
			}
			choice = do_dialog(instance->targets[0].player, player, card, -1, -1, " Exile your graveyard\n Spell gets countered", ai_choice);
			if( choice == 0 ){
				rfg_whole_graveyard(instance->targets[0].player);
			}
			if( choice == 1 ){
				real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			}
			draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

int card_grizzly_fate(int player, int card, event_t event){
	/* Grizzly Fate	|3|G|G
	 * Sorcery
	 * Put two 2/2 |Sgreen Bear creature tokens onto the battlefield.
	 * Threshold - Put four 2/2 |Sgreen Bear creature tokens onto the battlefield instead if seven or more cards are in your graveyard.
	 * Flashback |5|G|G */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = 2;
		if( has_threshold(player) ){
			amount = 4;
		}
		generate_tokens_by_id(player, card, CARD_ID_BEAR, amount);
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return do_flashback(player, card, event, MANACOST_XG(5, 2));
}

int card_guiltfeeder(int player, int card, event_t event){
	/* CARD_ID_GUILTFEEDER	5956
	Guiltfeeder	|3|B|B
	Creature - Horror 0/4
	Fear (This creature can't be blocked except by artifact creatures and/or black creatures.)
	Whenever ~ attacks and isn't blocked, defending player loses 1 life for each card in his or her graveyard. */

	fear(player, card, event);

	if( ! is_humiliated(player, card, AL_TRIG) && is_attacking(player, card) && event == EVENT_DECLARE_BLOCKERS && is_unblocked(player, card) ){
		lose_life(1-player, count_graveyard(1-player));
	}

	return 0;
}

int card_hapless_researcher(int player, int card, event_t event){
	/* CARD_ID_HAPLESS_RESEARCHER	5957
	Hapless Researcher	|U
	Creature - Human Wizard 1/1
	Sacrifice ~: Draw a card, then discard a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
		discard(player, 0, player);
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_harvester_druid(int player, int card, event_t event){
	/* CARD_ID_HARVESTER_DRUID	5958
	Harvester Druid	{1}{G}
	Creature — Human Druid
	{T}: Add one mana of any color that a land you control could produce. */

	int colors = 0;
	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_COUNT_MANA ){
		for( int c = 0; c < active_cards_count[player]; ++c ){
			if( in_play(player, c) && is_what(player, c, TYPE_LAND) ){
				colors |= get_colors_of_mana_land_could_produce_ignoring_costs(player, c) & COLOR_TEST_ANY_COLORED;
			}
		}
		if( colors == 0 ){
			if( event == EVENT_COUNT_MANA ){ return 0; }
			if( event == EVENT_ACTIVATE ){ produce_mana_tapped(player, card, COLOR_COLORLESS, 0); return 0; }
		}
	}
	return mana_producing_creature_all_one_color(player, card, event, 24, colors, colors ? 1 : 0);
}

int card_hunting_grounds(int player, int card, event_t event){
	/* CARD_ID_HUNTING_GROUNDS	5959
	Hunting Grounds	|G|W
	Enchantment
	Threshold - As long as seven or more cards are in your graveyard, ~ has "Whenever an opponent casts a spell,
	you may put a creature card from your hand onto the battlefield." */

	if( has_threshold(player) )
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_AI(player), TYPE_ANY, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
	}

	return global_enchantment(player, card, event);
}

int card_infectious_rage(int player, int card, event_t event){
	/* CARD_ID_INFECTIOUS_RAGE	5960
	Infectious Rage	{1}{R}
	Enchantment — Aura
	Enchant creature
	Enchanted creature gets +2/-1.
	When enchanted creature dies, choose a creature at random this Aura can enchant. Return this card to the battlefield attached to that creature. */

 if( attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
  int owner, index;
  if( find_in_owners_graveyard(player, card, &owner, &index) ){
   target_definition_t td;
   default_target_definition(player, card, &td, TYPE_CREATURE);
   td.flags |= TARGET_FLAG_IGNORE_SHROUD | TARGET_FLAG_FROM_AURA;
   target_t eligible[302]; int count = 0;
   for( int p = 0; p < 2; ++p ){
    for( int c = 0; c < active_cards_count[p]; ++c ){
     if( in_play(p, c) && would_validate_arbitrary_target(&td, p, c) ){
      eligible[count].player = p; eligible[count++].card = c;
     }
    }
   }
   if( count ){
    get_card_instance(player, card)->targets[15] = eligible[internal_rand(count)];
    reanimate_permanent_with_function(player, card, owner, index, REANIMATE_DEFAULT, infectious_rage_attach);
   }
  }
 }
 return generic_aura(player, card, event, player, 2, -1, 0, 0, 0, 0, 0);
}

int card_jeska_warrior_adept(int player, int card, event_t event)
{
	/* Jeska, Warrior Adept	|2|R|R	0x200ba8d
	 * Legendary Creature - Human Barbarian Warrior 3/1
	 * First strike, haste
	 * |T: ~ deals 1 damage to any target. */

	check_legend_rule(player, card, event);

	haste(player, card, event);

	return card_prodigal_sorcerer(player, card, event);
}

int card_keep_watch(int player, int card, event_t event){
	/* CARD_ID_KEEP_WATCH	5962
	Keep Watch	|2|U
	Instant
	Draw a card for each attacking creature. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		draw_cards(player, check_battlefield_for_special_card(player, card, current_turn, CBFSC_GET_COUNT, &this_test));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_krosan_reclamation(int player, int card, event_t event){
	/* Krosan Reclamation	|1|G
	 * Instant
	 * Target player shuffles up to two target cards from his or her graveyard into his or her library.
	 * Flashback |1|G */

	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_GRAVEYARD_ABILITY && event != EVENT_PAY_FLASHBACK_COSTS ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int ai_mode = player == instance->targets[0].player ? AI_MAX_VALUE : AI_MIN_VALUE;
		if( pick_target(&td, "TARGET_PLAYER") ){
			select_multiple_cards_from_graveyard(player, instance->targets[0].player, 0, ai_mode, NULL, 2, &instance->targets[1]);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i, any_shuffled_in = 0, num_targets = 0;
		for (i = 1; i <= 2; ++i)
		     if (instance->targets[i].player != -1){
				++num_targets;
			    int selected = validate_target_from_grave(player, card, instance->targets[0].player, i);
			    if (selected != -1){
				    from_graveyard_to_deck(instance->targets[0].player, selected, 2);
				    any_shuffled_in = 1;
			    }
		}
		if (any_shuffled_in){
			shuffle(instance->targets[0].player);
		}
		if (!any_shuffled_in		// at least one card was targeted but none were still legal
			  && !valid_target(&td))	// the targeted player isn't still legal
			spell_fizzled = 1;

		kill_card(player, card, get_flashback(player, card) ? KILL_EXILE : KILL_DESTROY);
	}

	return do_flashback(player, card, event, MANACOST_XG(1, 1));
}

int card_krosan_verge(int player, int card, event_t event)
{
	/* CARD_ID_KROSAN_VERGE	5964
	Krosan Verge	""
	Land
	~ enters the battlefield tapped.
	|T: Add |C to your mana pool.
	|2, |T, Sacrifice ~: Search your library for |Ha Forest card and |Ha Plains card and put them onto the battlefield tapped. Then shuffle your library. */

  if( !(is_humiliated(player, card, AL_TRIG)) )
	comes_into_play_tapped(player, card, event);

  // |T: Add |1 to your mana pool.
  // |2, |T, Sacrifice ~: Search your library for |Ha Forest card and |Ha Plains card and put them onto the battlefield tapped. Then shuffle your library.
  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION)
	{
	  if (paying_mana())
		return mana_producer(player, card, event);

	  int can_common = !is_tapped(player, card) && !is_animated_and_sick(player, card);
	  int can_mana = can_common && can_produce_mana(player, card);
	  int can_tutor = (can_common && can_sacrifice_this_as_cost(player, card)
					   && can_use_activated_abilities(player, card) && has_mana_for_activated_ability(player, card, MANACOST_X(3)));

	  enum
	  {
		CHOICE_MANA = 1,
		CHOICE_TUTOR
	  } choice = DIALOG(player, card, event,
						"Produce mana", can_mana, -1,	// AI only taps for mana if already paying mana for something
						"Search for lands", can_tutor, 1);

	  if (event == EVENT_CAN_ACTIVATE || choice == 0)
		return choice;
	  else if (choice == CHOICE_MANA)
		return mana_producer(player, card, event);
	  else if (event == EVENT_ACTIVATE)	// and CHOICE_TUTOR
		{
		  add_state(player, card, STATE_TAPPED);
		  if (charge_mana_for_activated_ability(player, card, MANACOST_X(2)))
			kill_card(player, card, KILL_SACRIFICE);
		  else
			remove_state(player, card, STATE_TAPPED);
		  tapped_for_mana_color = -1;
		}
	  else	// EVENT_RESOLVE_ACTIVATION, CHOICE_TUTOR
		{
		  test_definition_t test;
		  new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_FOREST));
		  test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		  test.no_shuffle = 1;
		  new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &test);
		  new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_PLAINS));
		  test.subtype = get_hacked_subtype(player, card, SUBTYPE_PLAINS);
		  new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &test);
		}

	  return 0;
	}
  else
	return mana_producer(player, card, event);
}

int card_krosan_wayfarer(int player, int card, event_t event){
	/* CARD_ID_KROSAN_WAYFARER	5965
	Krosan Wayfarer	{G}
	Creature — Human Druid
	Sacrifice this creature: You may put a land card from your hand onto the battlefield. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land to put onto the battlefield.");
		test.zone = TARGET_ZONE_HAND;
		if( check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test) ){
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test);
		}
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_lava_dart(int player, int card, event_t event){
	/* Lava Dart	|R	0x20090c1
	 * Instant
	 * ~ deals 1 damage to any target.
	 * Flashback-Sacrifice |Ha Mountain. */
	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_GRAVEYARD_ABILITY && event != EVENT_PAY_FLASHBACK_COSTS ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
    card_instance_t* instance = get_card_instance(player, card);
	if( event == EVENT_GRAVEYARD_ABILITY && can_sacrifice_as_cost(player, 1, TYPE_LAND, 0, SUBTYPE_MOUNTAIN, 0, 0, 0, 0, 0, -1, 0) ){
		if( can_pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    return can_target(&td) ? GA_PLAYABLE_FROM_GRAVE : 0;
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		if( pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    test_definition_t test;
		    new_default_test_definition(&test, TYPE_LAND, "Select a Mountain to sacrifice.");
		    test.subtype = SUBTYPE_MOUNTAIN;	// can't Hack
		    test.subtype_flag = MATCH;
		    if (new_sacrifice(player, card, player, 0, &test)){
			        return GAPAID_EXILE;
		    } else {
			        cancel = 1;
		           }
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			damage_target0(player, card, 1);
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

int card_lead_astray(int player, int card, event_t event){
	/* CARD_ID_LEAD_ASTRAY	5968
	Lead Astray	{1}{W}
	Instant
	Tap up to two target creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allow_cancel = 3; /* Done selects zero, one, or two targets. */
	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		for( int i = 0; i < instance->number_of_targets; ++i ){
			if( validate_target(player, card, &td, i) ){
				tap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 2, NULL);
}

int card_liberated_dwarf(int player, int card, event_t event){
	/* CARD_ID_LIBERATED_DWARF	5969
	Liberated Dwarf	{R}
	Creature — Dwarf
	{R}, Sacrifice this creature: Target green creature gets +1/+0 and gains first strike until end of turn. */

	if( !IS_GAA_EVENT(event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
	td.preferred_controller = player;
	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 0, KEYWORD_FIRST_STRIKE, 0);
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_CREATURE");
}

int card_living_wish(int player, int card, event_t event){
	/* CARD_ID_LIVING_WISH	5971
	Living Wish	|1|G
	Sorcery
	You may choose a creature or land card you own from outside the game, reveal that card, and put it into your hand. Exile ~. */

	return generic_wish(player, card, event, TYPE_CREATURE | TYPE_LAND, CARD_ID_GAEAS_CRADLE);
}

int card_masked_gorgon(int player, int card, event_t event){
	/* CARD_ID_MASKED_GORGON	5973
	Masked Gorgon	{4}{B}
	Creature — Gorgon
	Green creatures and white creatures have protection from Gorgons.
	Threshold — This creature has protection from green and from white as long as there are seven or more cards in your graveyard. */

	if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		int colors = get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_WHITE);
		if( affected_card >= 0 && is_what(affected_card_controller, affected_card, TYPE_CREATURE)
			&& (get_color(affected_card_controller, affected_card) & colors) ){
			if( event == EVENT_ABILITIES ){ special_abilities2(affected_card_controller, affected_card, event, SP_KEYWORD2_GRANTED_PROT_MISC); }
			if( event == EVENT_PROT_MISC ){
				int p = -1, c = -1;
				/* IPF_QUERY and IPF_ATTACH_AURA share the legacy value 6.
				 * A real attachment still needs a Gorgon source. */
				if( BYTE3(event_result) == IPF_QUERY && attacking_card < 0 ){ event_result |= 1; }
				else{
					get_protection_source(0, &p, &c);
					if( p >= 0 && c >= 0 && has_subtype(p, c, SUBTYPE_GORGON) ){ event_result |= 1; }
				}
			}
		}
		if( has_threshold(player) && event == EVENT_ABILITIES && affect_me(player, card) ){
			event_result |= get_sleighted_protection(player, card, KEYWORD_PROT_GREEN | KEYWORD_PROT_WHITE);
		}
	}
	return 0;
}

int card_mental_note(int player, int card, event_t event){
	/* CARD_ID_MENTAL_NOTE	5974
	Mental Note	|U
	Instant
	Put the top two cards of your library into your graveyard.
	Draw a card. */

	if(event == EVENT_RESOLVE_SPELL ){
		mill( player,  2 );
		draw_a_card( player );
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_miraris_wake(int player, int card, event_t event){
	/* CARD_ID_MIRARIS_WAKE	5975
	Mirari's Wake	|3|G|W
	Enchantment
	Creatures you control get +1/+1.
	Whenever you tap a land for mana, add one mana to your mana pool of any type that land produced. */

	//if( ! is_unlocked(player, card, event, 9) ){ return 0; }

	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) && affected_card_controller == player ){
		boost_creature_type(player, card, event, -1, 1, 1, 0, BCT_CONTROLLER_ONLY);
		return card_mana_flare(player, card, event);
	}

	return global_enchantment(player, card, event);
}

int card_mirror_wall(int player, int card, event_t event){
	/* CARD_ID_MIRROR_WALL	5976
	Mirror Wall	{3}{U}
	Creature — Wall
	Defender (This creature can't attack.)
	{W}: This creature can attack this turn as though it didn't have defender. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		create_targetted_legacy_effect(player, instance->parent_card, &mirror_wall_attack_until_eot, instance->parent_controller, instance->parent_card);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
}

int card_mist_of_stagnation(int player, int card, event_t event){
	/* CARD_ID_MIST_OF_STAGNATION	5977
	Mist of Stagnation	|3|U|U
	Enchantment
	Permanents don't untap during their controllers' untap steps.
	At the beginning of each player's upkeep, that player chooses a permanent for each card in his or her graveyard, then untaps those permanents. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_abilities = 0;
		td.preferred_controller = current_turn;
		td.who_chooses = current_turn;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		int tc = 0;
		int max = count_graveyard(current_turn);
		instance->number_of_targets = 0;
		while( max && can_target(&td) ){
				if( new_pick_target(&td, "Select a permanent to untap.", tc, GS_LITERAL_PROMPT) ){
					state_untargettable(instance->targets[tc].player, instance->targets[tc].card, 1);
					tc++;
				}
				max--;
		}
		int i;
		for(i=0; i<tc; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			untap_card(instance->targets[i].player, instance->targets[i].card);
		}
		instance->number_of_targets = 0;
	}

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
			does_not_untap(affected_card_controller, affected_card, event);
		}
	}

	return global_enchantment(player, card, event);
}

int card_morality_shift(int player, int card, event_t event){
	/* CARD_ID_MORALITY_SHIFT	5978
	Morality Shift	|5|B|B
	Sorcery
	Exchange your graveyard and library. Then shuffle your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		int *deck = deck_ptr[player];
		const int *grave = get_grave(player);
		int cg = count_graveyard(player)-1;

		// 10/4/2004: You can choose the order of the cards being placed into the graveyard.
		// Since we can't actually rearrange the graveyard, we arrange our deck first and it will be copied "as is" as your graveyard;
		//rearrange_top_x(player, player, count_deck(player));
		//int new_deck[500] = {-1};
		//int new_grave[500] = {-1};

		// First step : making a copy of both deck (which we've rearranged now) and graveyard
		int count = 0;
		while( deck[0] != -1 ){
				mill(player, 1);
		}
		while( cg > -1 ){
				deck[count] = grave[cg];
				remove_card_from_grave(player, cg);
				cg--;
				count++;
		}
		/*while( deck_ptr[player][count] != -1 ){
				new_deck[count] = deck_ptr[player][count];
				count++;
		}
		count = 0;
		while( get_grave(player)[count] != -1 ){
				new_grave[count] = get_grave(player)[count];
				count++;
		}

		// Second step : cleaning both grave & deck, hopefully dodging any triggers which should not be generated
		while( deck_ptr[player][0] != -1 ){
				remove_card_from_deck(player, 0);
		}
		while( get_grave(player)[0] != -1 ){
				remove_card_from_grave(player, 0);
		}

		// Final step: reconstructing deck & grave
		count = 0;
		while( new_deck[count] != -1 ){
				deck_ptr[player][count] = new_deck[count];
				count++;
		}
		count = 0;
		while( new_grave[count] != -1 ){
				raw_put_iid_on_top_of_graveyard(player, new_grave[count]);
				count++;
		}*/
		shuffle(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_nantuko_monastery(int player, int card, event_t event){
	/* CARD_ID_NANTUKO_MONASTERY	5979
	Nantuko Monastery	""
	Land
	|T: Add |C to your mana pool.
	Threshold - |G|W: ~ becomes a 4/4 |Sgreen and |Swhite Insect Monk creature with first strike until end of turn. It's still a land.
	Activate this ability only if seven or more cards are in your graveyard. */

	return manland_normal(player, card, event, MANACOST_GW(1, 1));
}

int card_nantuko_monastery_animated(int player, int card, event_t event){
	return manland_animated(player, card, event, MANACOST_GW(1, 1));
}

int card_nantuko_tracer(int player, int card, event_t event){
	/* CARD_ID_NANTUKO_TRACER	5981
	Nantuko Tracer	{1}{G}
	Creature — Insect Druid
	When this creature enters, you may put target card from a graveyard on the bottom of its owner's library. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select target card to put on the bottom of its owner's library.");
		if( select_target_from_either_grave(player, card, SFG_NO_SPELL_FIZZLED, AI_MAX_VALUE, AI_MAX_VALUE, &test, 0, 1) >= 0 ){
			card_instance_t *instance = get_card_instance(player, card);
			int owner = instance->targets[0].player;
			int selected = validate_target_from_grave_source(player, card, owner, 1);
			if( selected >= 0 ){ from_graveyard_to_deck(owner, selected, 2); }
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_nomad_mythmaker(int player, int card, event_t event){
	/*
	Nomad Mythmaker |2|W
	Creature - Human Nomad Cleric 2/2
	{W}, {T}: Put target Aura card from a graveyard onto the battlefield under your control attached to a creature you control.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ENCHANTMENT, "Select target Aura card.");
	test.subtype = SUBTYPE_AURA_CREATURE;
	test.sub2 = SUBTYPE_AURA_PERMANENT;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int owner = instance->targets[0].player;
		int selected = validate_target_from_grave_source(player, card, owner, 1);
		if( selected == -1 ){
			return 0;
		}

		target_definition_t td1;
		base_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.allowed_controller = player;
		td1.preferred_controller = player;
		td1.allow_cancel = 0;

		if( can_target(&td1) && pick_target(&td1, "TARGET_CREATURE") ){
			int card_added = reanimate_permanent(player, card, owner, selected, REANIMATE_RETURN_TO_HAND);
			if( card_added == -1 ){
				return 0;
			}
			put_into_play_aura_attached_to_target(player, card_added, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_W(1), 0, NULL, NULL,
															0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);
}

int card_phantom_centaur(int player, int card, event_t event){
	/* Phantom Centaur	|2|G|G
	 * Creature - Centaur Spirit 2/0
	 * Protection from |Sblack
	 * ~ enters the battlefield with three +1/+1 counters on it.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~. */
	/* Phantom Flock	|3|W|W
	 * Creature - Bird Soldier Spirit 0/0
	 * Flying
	 * ~ enters the battlefield with three +1/+1 counters on it.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 3);
	phantom_effect(player, card, event, 0);
	return 0;
}

int card_phantom_nishoba(int player, int card, event_t event){
	/* Phantom Nishoba	|5|G|W
	 * Creature - Cat Beast Spirit 0/0
	 * Trample
	 * ~ enters the battlefield with seven +1/+1 counters on it.
	 * Whenever ~ deals damage, you gain that much life.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 7);

	spirit_link_effect(player, card, event, player);

	phantom_effect(player, card, event, 0);

	return 0;
}

int card_nullmage_advocate(int player, int card, event_t event){
	/*
	Nullmage Advocate |2|G
	Creature - Insect Druid 2/3
	{T}: Return two target cards from an opponent's graveyard to his or her hand. Destroy target artifact or enchantment.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to return to opponent's hand.");
	test.qty = 2;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_target(&td) ){
			return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL,
																	0, &test, GS_GRAVE_RECYCLER_OPP_GRAVE);
		}
	}

	if(event == EVENT_ACTIVATE ){
		if (charge_mana_for_activated_ability(player, card, MANACOST0) ){
			test.qty = 1;
			if( pick_target(&td, "DISENCHANT") &&
				select_multiple_cards_from_graveyard(player, 1 - player, -1, AI_MIN_VALUE, &test, 2, &instance->targets[1]) == 2 )
			{
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if (valid_target(&td)){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}

		int i;
		for (i = 1; i <= 2; ++i){
			int selected = validate_target_from_grave(player, card, 1 - player, i);
			if (selected != -1){
				from_grave_to_hand(1 - player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

int card_phantom_nantuko(int player, int card, event_t event){
	/* Phantom Nantuko	|2|G
	 * Creature - Insect Spirit 0/0
	 * Trample
	 * ~ enters the battlefield with two +1/+1 counters on it.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~.
	 * |T: Put a +1/+1 counter on ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);

	phantom_effect(player, card, event, 0);

	if( event == EVENT_CAN_ACTIVATE ){
		if( current_turn == player && current_phase != PHASE_AFTER_BLOCKING ){
			ai_modifier -= 24;
		}
		if( current_turn != player && current_phase >= PHASE_MAIN2 ){
			ai_modifier += 24;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_phantom_nomad(int player, int card, event_t event){
	/* Phantom Nomad	|1|W
	 * Creature - Spirit Nomad 0/0
	 * ~ enters the battlefield with two +1/+1 counters on it.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~. */
	/* Phantom Tiger	|2|G
	 * Creature - Cat Spirit 1/0
	 * ~ enters the battlefield with two +1/+1 counters on it.
	 * If damage would be dealt to ~, prevent that damage. Remove a +1/+1 counter from ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	phantom_effect(player, card, event, 0);
	return 0;
}

// phantom tiger --> phantom nomad

int prismatic_strands_legacy(int player, int card, event_t event){

	if (event == EVENT_PREVENT_DAMAGE){
		card_instance_t *instance = get_card_instance(player, card);
		card_instance_t* damage = get_card_instance(affected_card_controller, affected_card);
		if (damage_card == damage->internal_card_id && damage->info_slot > 0 && (damage->initial_color & (1<<instance->targets[1].card)) ){
			int amount = damage->info_slot;
			prevent_damage(affected_card_controller, affected_card, amount);
		}
	}

	if(event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_planar_chaos(int player, int card, event_t event){
	/* CARD_ID_PLANAR_CHAOS	5990
	Planar Chaos	{2}{R}
	Enchantment
	At the beginning of your upkeep, flip a coin. If you lose the flip, sacrifice this enchantment.
	Whenever a player casts a spell, that player flips a coin. If they lose the flip, counter that spell. */

 if( upkeep_trigger(player, card, event) && !flip_a_coin(player, card) ){ kill_card(player, card, KILL_SACRIFICE); }
 test_definition_t test;
 default_test_definition(&test, TYPE_LAND);
 test.type_flag = DOESNT_MATCH;
 if( new_specific_spell_played(player, card, event, ANYBODY, RESOLVE_TRIGGER_MANDATORY, &test) ){
  int p = trigger_cause_controller, c = trigger_cause;
  if( !flip_a_coin(p, card) && get_card_instance(p, c)->internal_card_id >= 0 ){
   real_counter_a_spell(player, card, p, c);
  }
 }
 return global_enchantment(player, card, event);
}

int card_prismatic_strands(int player, int card, event_t event){

	/* Prismatic Strands	|2|W
	 * Instant
	 * Prevent all damage that sources of the color of your choice would deal this turn.
	 * Flashback-Tap an untapped |Swhite creature you control. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_effect(player, card, &prismatic_strands_legacy);
		card_instance_t *leg = get_card_instance(player, legacy);
		leg->targets[1].card = choose_a_color(player, get_deck_color(player, 1-player));
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	if (!IS_CASTING_FROM_GRAVE(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_state = TARGET_STATE_TAPPED;
	td.illegal_abilities = 0;
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.required_color = COLOR_TEST_WHITE;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( can_pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    return can_target(&td) ? GA_PLAYABLE_FROM_GRAVE : 0;
		}
	}
	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		if( pay_flashback(player, instance->internal_card_id, event, MANACOST0) ){
		    if( new_pick_target(&td, "Select an untapped white creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			    tap_card(instance->targets[0].player, instance->targets[0].card);
			    return GAPAID_EXILE;
		    }
		}
	}
	return 0;
}

int card_pulsemage_advocate(int player, int card, event_t event){
	/*
	Pulsemage Advocate |2|W
	Creature - Human Cleric 1/3
	{T}: Return three target cards from an opponent's graveyard to his or her hand. Return target creature card from your graveyard to
		the battlefield.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card to return to the battlefield.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
			return count_graveyard(1-player) >= 3 && !graveyard_has_shroud(1-player) &&
				   generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		}
	}

	if(event == EVENT_ACTIVATE ){
		if (charge_mana_for_activated_ability(player, card, MANACOST0) ){
			if( select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &test, 0) != -1 ){
				test_definition_t test2;
				new_default_test_definition(&test2, TYPE_ANY, "Select target card to return to opponent's hand.");
				test2.qty = 3;
				if( select_multiple_cards_from_graveyard(player, 1 - player, -1, AI_MIN_VALUE, &test2, 3, &instance->targets[1]) == 3 ){
					add_state(player, card, STATE_TAPPED);
					tapped_for_mana_color = -1;
				} else {
					spell_fizzled = 1;
				}
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int sel = validate_target_from_grave_source(player, card, player, 0);
		if( sel != -1 ){
			reanimate_permanent(player, card, player, sel, REANIMATE_DEFAULT);
		}

		int i;
		for (i = 1; i <= 3; ++i){
			int selected = validate_target_from_grave(player, card, 1 - player, i);
			if (selected != -1){
				from_grave_to_hand(1 - player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

static int has_flashback_by_internal_id(int iid, intptr_t unused1, int unused2, int unsed3){
	// Approximation, until we find a better method
	return is_what(-1, iid, TYPE_SPELL) && !is_what(-1, iid, TYPE_PERMANENT) && cards_data[iid].cc[2] == 9 ? 1 : 0;
}

int card_quiet_speculation(int player, int card, event_t event){
	/* CARD_ID_QUIET_SPECULATION	5993
	Quiet Speculation	|1|U
	Sorcery
	Search target player's library for up to three cards with flashback and put them into that player's graveyard. Then the player shuffles his or her library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card with Flashback.");
			this_test.qty = 3;
			this_test.special_selection_function = &has_flashback_by_internal_id;
			new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_MAX_VALUE, &this_test);
			shuffle(instance->targets[0].player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_ray_of_revelation(int player, int card, event_t event){
	/* Ray of Revelation	|1|W
	 * Instant
	 * Destroy target enchantment.
	 * Flashback |G */

	if( event == EVENT_GRAVEYARD_ABILITY || event == EVENT_PAY_FLASHBACK_COSTS ){
		return do_flashback(player, card, event, MANACOST_G(1));
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ENCHANTMENT", 1, NULL);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		if( get_flashback(player, card) ){
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

static void scalpelexis_effect(int player, int t_player){
	/* "t_player" exiles the top four cards of his or her library.
		If two or more of those cards have the same name, repeat this process.
	*/
	if( deck_ptr[t_player][0] == -1 ){
		return;
	}
	int pos = 0;
	int this_block = 0;
	int stop = 1;
	int csvid_arr[4] = {-1};
	int cv = 0;
	while( deck_ptr[t_player][pos] != -1 ){
			int csvid = cards_data[deck_ptr[t_player][pos]].id;
			int i;
			for(i=0; i<cv; i++){
				if( csvid_arr[i] == csvid ){
					stop = 0;
				}
			}
			if( stop ){
				csvid_arr[cv] = csvid;
				cv++;
			}
			pos++;
			this_block++;
			if( this_block == 4 ){
				this_block = 0;
				for(i=0; i<4; i++){
					csvid_arr[i] = -1;
				}
				cv = 0;
				if( stop ){
					break;
				}
				stop = 1;
			}
	}
	if (!duel_host_is_headless() || duel_host_scripted_input()) {
		show_deck(player, deck_ptr[t_player], pos, "Scalpelexis will exile these cards.", 0, str_Done );
	show_deck(1-player, deck_ptr[t_player], pos, "Scalpelexis will exile these cards.", 0, str_Done );
	}
	int i;
	for(i=0; i<pos; i++){
		rfg_top_card_of_deck(t_player);
	}
}

int card_scalpelexis(int player, int card, event_t event){
	/*
	Scalpelexis
	Creature - Beast 1/5, 4U (5)
	Flying (This creature can't be blocked except by creatures with flying or reach.)
	Whenever ~ deals combat damage to a player, that player exiles the top four cards of his or her library.
		If two or more of those cards have the same name, repeat this process.
	*/
	int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE);
	if( result ){
		int times_damaged[2] = {BYTE0(result), BYTE1(result)};
		APNAP(p,{
					while( times_damaged[p] ){
							scalpelexis_effect(player, p);
							times_damaged[p]--;
					}
				};
		);
	}
	return 0;
}

int card_serene_sunset(int player, int card, event_t event){
	/* CARD_ID_SERENE_SUNSET	6000
	Serene Sunset	{X}{G}
	Instant
	Prevent all combat damage X target creatures would deal this turn. */

	if( !IS_GS_EVENT(player, card, event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_CAN_CAST ){ return 1; }
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		int amount = instance->info_slot;
		if( spell_fizzled != 1 && amount > 0 && pick_up_to_n_targets(&td, "TARGET_CREATURE", amount) != amount ){ spell_fizzled = 1; }
	}
	if( event == EVENT_RESOLVE_SPELL ){
		for( int i = 0; i < instance->number_of_targets; ++i ){
			if( validate_target(player, card, &td, i) ){
				create_targetted_legacy_effect(player, card, serene_sunset_effect, instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_silver_seraph(int player, int card, event_t event){
	/* CARD_ID_SILVER_SERAPH	6003
	Silver Seraph	|5|W|W|W
	Creature - Angel 6/6
	Flying
	Threshold - Other creatures you control get +2/+2 as long as seven or more cards are in your graveyard. */

	if( ! is_humiliated(player, card, AL_STATIC) && (event == EVENT_POWER || event == EVENT_TOUGHNESS) && has_threshold(player) ){
		boost_creature_type(player, card, event, -1, 2, 2, 0, BCT_CONTROLLER_ONLY);
	}
	return 0;
}

int card_solitary_confinement(int player, int card, event_t event){
	/* CARD_ID_SOLITARY_CONFINEMENT	6004
	Solitary Confinement	|2|W
	Enchantment
	At the beginning of your upkeep, sacrifice ~ unless you discard a card.
	Skip your draw step.
	You have shroud. (You can't be the target of spells or abilities.)
	Prevent all damage that would be dealt to you. */

	if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		give_shroud_to_player(player, card, event);

		skip_your_draw_step(player, event);

		// prevent any damage that would be dealt to me
		if( event == EVENT_PREVENT_DAMAGE ){
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
			if( damage->internal_card_id == damage_card && ! check_state(player, card, STATE_CANNOT_TARGET) ){
				if( damage->damage_target_player == player && damage->damage_target_card == -1 && damage->info_slot > 0 &&
					! damage_is_to_planeswalker(damage) )
				{
					prevent_damage(affected_card_controller, affected_card, -1);
				}
			}
		}
	}

	if( ! is_humiliated(player, card, AL_TRIG) ){


		upkeep_trigger_ability(player, card, event, player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			int kill = 1;
			if( hand_count[player] > 0 ){
				char msg[100] = "Select a card to discard.";
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, msg);
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected > -1 ){
					discard_card(player, selected);
					kill = 0;
					ai_modifier -= ((6*(7-hand_count[player])) - 3*(life[player]));
				}
			}
			if( kill == 1 ){
				kill_card(player, card, KILL_SACRIFICE);
			}
		}
	}

	return global_enchantment(player, card, event);
}

static int soulcatchers_aerie_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SOULCATCHERS_AERIE ){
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
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_PERMANENT);
			this_test.subtype = SUBTYPE_BIRD;
			count_for_gfp_ability_and_store_values(player, card, event, player, 0, &this_test, GFPC_INTO_WHOSE_GRAVE, 0);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_counters(player, card, player, card, COUNTER_FEATHER, 1);

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_soulcatchers_aerie(int player, int card, event_t event){

	/* Soulcatchers' Aerie	|1|W
	 * Enchantment
	 * Whenever a Bird is put into your graveyard from the battlefield, put a feather counter on ~.
	 * Bird creatures get +1/+1 for each feather counter on ~. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == soulcatchers_aerie_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &soulcatchers_aerie_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( ! is_humiliated(player, card, AL_STATIC) && (event == EVENT_POWER || event == EVENT_TOUGHNESS) ){
		int count = count_counters(player, card, COUNTER_FEATHER);
		boost_creature_type(player, card, event, SUBTYPE_BIRD, count, count, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	}

	if( ! is_humiliated(player, card, AL_TRIG) && event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_BIRD;
		count_for_gfp_ability(player, card, event, player, 0, &this_test);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if(	result ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_counters(player, card, player, card, COUNTER_FEATHER, 1);
	}

	return global_enchantment(player, card, event);
}

int card_spellgorger_barbarian(int player, int card, event_t event){
	/* CARD_ID_SPELLGORGER_BARBARIAN	6007
	Spellgorger Barbarian	{3}{R}
	Creature — Human Nightmare Barbarian
	When this creature enters, discard a card at random.
	When this creature leaves the battlefield, draw a card. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){ discard(player, DISC_RANDOM, player); }
	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){ draw_cards(player, 1); }
	return 0;
}

int card_spirit_cairn(int player, int card, event_t event)
{
	/* Spirit Cairn	|2|W
	 * Enchantment
	 * Whenever a player discards a card, you may pay |W. If you do, put a 1/1 |Swhite Spirit creature token with flying
	 * onto the battlefield. */

	if (discard_trigger(player, card, event, 2, RESOLVE_TRIGGER_AI(player), 0)
	  && charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_WHITE, 1))
	{
	  token_generation_t token;
	  default_token_definition(player, card, CARD_ID_SPIRIT, &token);
	  token.key_plus = KEYWORD_FLYING;
	  token.color_forced = COLOR_TEST_WHITE;
	  generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

int card_spurnmage_advocate(int player, int card, event_t event){
	/*
	Spurnmage Advocate |W
	Creature - Human Nomad 1/1
	{T}: Return two target cards from an opponent's graveyard to his or her hand. Destroy target attacking creature.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to return to opponent's hand.");
	test.qty = 2;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_target(&td) ){
			return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL,
																	0, &test, GS_GRAVE_RECYCLER_OPP_GRAVE);
		}
	}

	if(event == EVENT_ACTIVATE ){
		if (charge_mana_for_activated_ability(player, card, MANACOST0) ){
			test.qty = 1;
			if( new_pick_target(&td, "Select target attacking creature.", 0, 1 | GS_LITERAL_PROMPT) &&
				select_multiple_cards_from_graveyard(player, 1 - player, -1, AI_MIN_VALUE, &test, 2, &instance->targets[1]) == 2 )
			{
				add_state(player, card, STATE_TAPPED);
				tapped_for_mana_color = -1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if (valid_target(&td)){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}

		int i;
		for (i = 1; i <= 2; ++i){
			int selected = validate_target_from_grave(player, card, 1 - player, i);
			if (selected != -1){
				from_grave_to_hand(1 - player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

int card_stitch_together(int player, int card, event_t event){
	/* Stitch Together	|B|B
	 * Sorcery
	 * Return target creature card from your graveyard to your hand.
	 * Threshold - Return that card from your graveyard to the battlefield instead if seven or more cards are in your graveyard. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
	this_test.ai_selection_mode = has_threshold(player) ? AI_MAX_CMC : AI_MAX_VALUE;

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			if( has_threshold(player) ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
			else{
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

int card_sudden_strength(int player, int card, event_t event){
	/* CARD_ID_SUDDEN_STRENGTH	6012
	Sudden Strength	{3}{G}
	Instant
	Target creature gets +3/+3 until end of turn.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 3);
			draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_sutured_ghoul(int player, int card, event_t event){
	/* Sutured Ghoul	|4|B|B|B
	 * Creature - Zombie 100/100
	 * Trample
	 * As ~ enters the battlefield, exile any number of creature cards from your graveyard.
	 * ~'s power is equal to the total power of the exiled cards and its toughness is equal to their total toughness. */

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		add_state(player, card, STATE_OUBLIETTED); //Or it will be killed before ever entering in play.
		instance->targets[0].card = instance->targets[1].card = 0;
		const int *grave = get_grave(player);
		int tc = count_graveyard_by_type(player, TYPE_CREATURE);
		while( tc ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card to exile.");
				if( player == AI ){
					this_test.id = CARD_ID_ANGER;
					this_test.id_flag = DOESNT_MATCH;
				}
				int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &this_test);
				if( selected != -1 ){
					instance->targets[0].card += get_base_power_iid(player, grave[selected]);
					instance->targets[1].card += get_base_toughness_iid(player, grave[selected]);
					rfg_card_from_grave(player, selected);
					tc--;
				}
				else{
					break;
				}
		}
		remove_state(player, card, STATE_OUBLIETTED);
	}

	if( player >= 0 && card >= 0 && in_play(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( event == EVENT_POWER && affect_me(player,card) && instance->targets[0].card > 0 ){
			set_characteristic_pt(instance->targets[0].card);
		}

		if( event == EVENT_TOUGHNESS && affect_me(player, card) && instance->targets[1].card > 0 ){
			set_characteristic_pt(instance->targets[1].card);
		}
	}

	return 0;
}

int card_swelter(int player, int card, event_t event){
	/* CARD_ID_SWELTER	6014
	Swelter	{3}{R}
	Sorcery
	Swelter deals 2 damage to each of two target creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_SPELL ){
		for( int i = 0; i < instance->number_of_targets; ++i ){
			if( validate_target(player, card, &td, i) ){
				damage_creature(instance->targets[i].player, instance->targets[i].card, 2, player, card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 2, NULL);
}

int card_swirling_sandstorm(int player, int card, event_t event){
	/* CARD_ID_SWIRLING_SANDSTORM	6015
	Swirling Sandstorm	{3}{R}
	Sorcery
	Threshold — Swirling Sandstorm deals 5 damage to each creature without flying if there are seven or more cards in your graveyard. */

	if( event == EVENT_RESOLVE_SPELL ){
		if( has_threshold(player) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.keyword = KEYWORD_FLYING;
			test.keyword_flag = DOESNT_MATCH;
			new_damage_all(player, card, ANYBODY, 5, NDA_ALL_CREATURES, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_sylvan_safekeeper(int player, int card, event_t event){
	/* Sylvan Safekeeper	|G
	 * Creature - Human Wizard 1/1
	 * Sacrifice a land: Target creature you control gains shroud until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_SHROUD, 0);
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE",
															TYPE_LAND, NULL, 0);
}

int card_test_of_endurance(int player, int card, event_t event)
{
  /* Test of Endurance	|2|W|W
   * Enchantment
   * At the beginning of your upkeep, if you have 50 or more life, you win the game. */

  if (current_turn == player && life[player] >= 50 && upkeep_trigger(player, card, event))
	lose_the_game(1-player);

  if (event == EVENT_SHOULD_AI_PLAY)
	{
	  int l = life[player] - 30;
	  if (l > 0)
		ai_modifier += (player == AI ? 1 : -1) * life[player] * life[player] * life[player];
	}

  return global_enchantment(player, card, event);
}

int card_thriss_nantuko_primus(int player, int card, event_t event){
	/* CARD_ID_THRISS_NANTUKO_PRIMUS	6018
	Thriss, Nantuko Primus	|5|G|G
	Legendary Creature - Insect Druid 5/5
	|G, |T: Target creature gets +5/+5 until end of turn. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 5, 5);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_G(1), 0, &td, "TARGET_CREATURE");
}

// valor --> vanilla

int card_toxic_stench(int player, int card, event_t event){
	/* CARD_ID_TOXIC_STENCH	6019
	Toxic Stench	{1}{B}
	Instant
	Target nonblack creature gets -1/-1 until end of turn.
	Threshold â€” If there are seven or more cards in your graveyard, instead destroy that creature. It can't be regenerated. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( has_threshold(player) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			} else {
				pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -1, -1);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonblack creature.", 1, NULL);
}

int card_trained_pronghorn(int player, int card, event_t event){
	/* CARD_ID_TRAINED_PRONGHORN	6020
	Trained Pronghorn	{1}{W}
	Creature — Antelope
	Discard a card: Prevent all damage that would be dealt to this creature this turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		create_targetted_legacy_effect(player, instance->parent_card, &trained_pronghorn_prevent_damage, instance->parent_controller, instance->parent_card);
	}
	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_treacherous_werewolf(int player, int card, event_t event){
	/* CARD_ID_TREACHEROUS_WEREWOLF	6022
	Treacherous Werewolf	{2}{B}
	Creature — Werewolf Minion
	Threshold — As long as there are seven or more cards in your graveyard, this creature gets +2/+2 and has "When this creature dies, you lose 4 life." */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) && has_threshold(player) && !is_humiliated(player, card, AL_STATIC) ){
		modify_pt_and_abilities(player, card, event, 2, 2, 0);
	}
	/* The ability must exist immediately before death, before this card itself
	 * increases the graveyard count. Once triggered, it survives losing threshold. */
	if( (event != EVENT_GRAVEYARD_FROM_PLAY || !affect_me(player, card) || has_threshold(player))
		&& this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		lose_life(player, 4);
	}
	return 0;
}

int card_venomous_vines(int player, int card, event_t event){
	/* CARD_ID_VENOMOUS_VINES	6026
	Venomous Vines	{2}{G}{G}
	Sorcery
	Destroy target enchanted permanent. */

	if( !IS_GS_EVENT(player, card, event) ){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(venomous_vines_target);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
}

int card_vigilant_sentry(int player, int card, event_t event){
	/* CARD_ID_VIGILANT_SENTRY	6027
	Vigilant Sentry	|1|W|W
	Creature - Human Nomad 2/2
	Threshold - As long as seven or more cards are in your graveyard, ~ gets +1/+1 and has "|T: Target attacking or blocking creature gets +3/+3 until end of turn." */

	if( has_threshold(player) && ! is_humiliated(player, card, AL_STATIC) ){

		modify_pt_and_abilities(player, card, event, 1, 1, 0);

		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.required_state = TARGET_STATE_IN_COMBAT;

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( valid_target(&td) ){
				pump_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 3, 3);
			}
		}

		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
	}
	return 0;
}

int card_wormfang_behemoth(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_BEHEMOTH	6031
	Wormfang Behemoth	{3}{U}{U}
	Creature — Nightmare Fish Beast
	When this creature enters, exile all cards from your hand.
	When this creature leaves the battlefield, return the exiled cards to their owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		for( int c = active_cards_count[player]-1; c >= 0; --c ){
			if( in_hand(player, c) ){
				int legacy, index;
				exiledby_remember(player, card, player, get_original_internal_card_id(player, c), &legacy, &index);
				rfg_card_in_hand(player, c);
			}
		}
	}
	leaves_play(player, card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){ return_cards_exiled_by_me_to_hand(player, card); }
	return 0;
}

int card_wormfang_crab(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_CRAB	6032
	Wormfang Crab	{3}{U}
	Creature — Nightmare Crab
	This creature can't be blocked.
	When this creature enters, an opponent chooses a permanent you control other than this creature and exiles it.
	When this creature leaves the battlefield, return the exiled card to the battlefield under its owner's control. */

	unblockable(player, card, event);
	return_from_oblivion(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = td.preferred_controller = player;
		td.who_chooses = 1-player;
		td.illegal_abilities = 0;
		td.special = TARGET_SPECIAL_NOT_ME;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_PERMANENT") ){
			card_instance_t *instance = get_card_instance(player, card);
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_wormfang_drake(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_DRAKE	6033
	Wormfang Drake	{2}{U}
	Creature — Nightmare Drake
	Flying
	When this creature enters, sacrifice it unless you exile a creature you control other than this creature.
	When this creature leaves the battlefield, return the exiled card to the battlefield under its owner's control. */

	return_from_oblivion(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.special = TARGET_SPECIAL_NOT_ME;
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			card_instance_t *instance = get_card_instance(player, card);
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		else{ kill_card(player, card, KILL_SACRIFICE); }
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_wormfang_manta(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_MANTA	6034
	Wormfang Manta	{5}{U}{U}
	Creature — Nightmare Fish Beast
	Flying
	When this creature enters, you skip your next turn.
	When this creature leaves the battlefield, you take an extra turn after this one. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){ skip_next_turn(player, card, player); }
	leaves_play(player, card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){ time_walk_effect(player, card); }
	return 0;
}

int card_wormfang_newt(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_NEWT	6035
	Wormfang Newt	{1}{U}
	Creature — Nightmare Salamander Beast
	When this creature enters, exile a land you control.
	When this creature leaves the battlefield, return the exiled card to the battlefield under its owner's control. */

	return_from_oblivion(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_LAND);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_LAND") ){
			card_instance_t *instance = get_card_instance(player, card);
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}

int card_wormfang_turtle(int player, int card, event_t event){
	/* CARD_ID_WORMFANG_TURTLE	6036
	Wormfang Turtle	{2}{U}
	Creature — Nightmare Turtle Beast
	When this creature enters, exile a land you control.
	When this creature leaves the battlefield, return the exiled card to the battlefield under its owner's control. */

	return_from_oblivion(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_LAND);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_LAND") ){
			card_instance_t *instance = get_card_instance(player, card);
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}
	return 0;
}
