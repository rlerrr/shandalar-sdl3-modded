#include "manalink.h"

// Functions
static int assist(int player, int card, event_t event){	//a lot of code for a mechanic that will rarely if ever be used
	int max = MAX(get_updated_casting_cost(player, card, -1, event, -1), has_mana(1-player, COLOR_ANY, 1));
	int chosen = 0;
	int cless = get_updated_casting_cost(player, card, -1, event, -1);
	card_instance_t* instance = get_card_instance(player, card);
	if( event == EVENT_MODIFY_COST ){
		if( player == AI && ai_is_speculating == 1 )
			return 0;	//don't want AI to try casting this over & over thinking the player will help them out.
		card_ptr_t* c = cards_ptr[ get_id(player, card) ];
		cless-=has_mana(1-player, COLOR_ANY, 1);
		if( cless < 0 ){
			cless = 0;
		}
		if( has_mana_multi(player, cless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white) ){
			instance->eot_toughness = 1;
			null_casting_cost(player, card);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! played_for_free(player, card) && ! is_token(player, card) && instance->eot_toughness == 1){
			char buffer [50];
			scnprintf(buffer, 50, "Pay how much for %c?", get_card_name(player, card));
			chosen = choose_a_number(1-player, buffer, max );
			charge_mana(1-player, COLOR_ANY, chosen);
			card_ptr_t* c = cards_ptr[ get_id(player, card) ];
			charge_mana_multi(player, cless - chosen, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white);
			if( spell_fizzled != 1 )
				return 1;
			else
				return 0;
		}
	}
	return 0;
}

static void partner_with(int player, int card, event_t event, int id){
	//Commander rules are handled in vanguard.c
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		td.preferred_controller = player;
		td.allow_cancel = 0;
		target_t target;
		if( !can_target(&td) || !select_target(player, card, &td, "Choose a player to search for the partner.", &target) ){
			return;
		}
		if( do_dialog(target.player, player, card, -1, -1, " Search for partner\n Decline", 0) != 0 ){
			return;
		}
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.id = id;
		scnprintf(this_test.message, 100, "Select a card named %s.", get_card_name_by_id(id));
		new_global_tutor(target.player, target.player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
	}
}

// Cards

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
int card_arcane_artisan(int player, int card, event_t event){
	/* Arcane Artisan	|2|U
	 * Creature - Human Wizard 0/3
	 * |2|U, |T: Target player draws a card, then exiles a card from their hand. If a creature card is exiled this way, that player creates a token that's a copy of that card.
	 * When ~ leaves the battlefield, exile all tokens created with it at the beginning of the next end step. */
	leaves_play(player, card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		int i;
		for(i=0; i<2; i++){
			int p = i == 0 ? player : 1-player;
			int c;
			for(c=active_cards_count[p]-1; c > -1; c--){
				if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
					if( token_generated_by_me(player, card, p, c) ){
						create_targetted_legacy_effect(player, card, &remove_at_eot, p, c);
					}
				}
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		test_definition_t this_test;
		new_default_test_definition(&this_test, 0, "Select a card to exile.");

		draw_a_card(instance->targets[0].player);
		int selected = new_select_a_card(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
		if( selected > -1 ){
			int crit = is_what(instance->targets[0].player, selected, TYPE_CREATURE);
			int csvid = get_original_id(instance->targets[0].player, selected);
			rfg_card_in_hand(instance->targets[0].player, selected);
			if( crit ){
				token_generation_t token;
				default_token_definition(player, card, csvid, &token);
				token.t_player = instance->targets[0].player;
				generate_token(&token);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XU(2,1), 0, &td, "TARGET_PLAYER");
}

int card_archfiend_of_despair(int player, int card, event_t event){
	/* Archfiend of Despair	|6|B|B
	 * Creature - Demon 6/6
	 * Flying
	 * Your opponents can't gain life.
	 * At the beginning of each end step, each opponent loses life equal to the life that player lost this turn. */

	if( eot_trigger(player, card, event) )
		lose_life( 1-player, get_trap_condition(1-player, TRAP_LIFE_LOST) );

	if( in_play(player, card) && event == EVENT_STATIC_EFFECTS && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) )
		player_bits[1-player] |= PB_CANT_GAIN_LIFE;

	return 0;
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
static int archon_of_valors_reach_legacy(int player, int card, event_t event){
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player < 0 ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}
int card_archon_of_valors_reach(int player, int card, event_t event){	//need to make Panharmonicon-friendly
	/* Archon of Valor's Reach	|4|G|W
	 * Creature - Archon 5/6
	 * Flying, vigilance, trample
	 * As ~ enters the battlefield, choose artifact, enchantment, instant, sorcery, or planeswalker.
	 * Players can't cast spells of the chosen type. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	card_instance_t *instance = get_card_instance(player, card);
	vigilance(player, card, event);

	if( event == EVENT_ETB_ABILITY && !(is_humiliated(player, card, AL_TRIG)) ){
		type_t types[5] = {TYPE_ARTIFACT, TYPE_ENCHANTMENT, (TYPE_INSTANT | TYPE_INTERRUPT), TYPE_SORCERY, TARGET_TYPE_PLANESWALKER};
		int choice = do_dialog(player, player, card, -1, -1, " Artifact\n Enchantment\n Instant\n Sorcery\n Planeswalker", internal_rand(4));
		int create_legacy = create_targetted_legacy_effect_no_repeat(player, card, &archon_of_valors_reach_legacy, player, card);
		add_status(player, create_legacy, STATUS_INVISIBLE_FX);
		alternate_legacy_text(choice + 1, player, create_targetted_legacy_effect(player, card, &empty, player, card));
		card_instance_t *inst = get_card_instance(player, create_legacy);
		if( inst->targets[1].player < 0 )
			inst->targets[1].player = 0;
		if( instance->targets[1].player < 0 )
			instance->targets[1].player = 0;
		inst->targets[1].player |= types[choice];
		instance->targets[1].player |= types[choice];
	}

	if( event == EVENT_MODIFY_COST_GLOBAL ){
		int legacy = find_attached_legacy_effect(player, card, archon_of_valors_reach_legacy, player, card);
		card_instance_t *leg = (legacy > -1) ? get_card_instance(player, legacy) : instance; //avoid unnecessary error if legacy momentarily can't be found
		if( leg->targets[1].player > -1 ){
			if( (get_type(affected_card_controller, affected_card) & leg->targets[1].player) )
				infinite_casting_cost();
		}
		if( instance->targets[1].player > -1 ){
			if( (get_type(affected_card_controller, affected_card) & leg->targets[1].player) )
				infinite_casting_cost();
		}
	}

	return 0;
}

int card_arena_rector(int player, int card, event_t event){
	/* Arena Rector	|3|W
	* Creature - Human Cleric 1/2
	* When ~ dies, you may exile it. If you do, search your library for a planeswalker card, put it onto the battlefield, then shuffle your library. */
  if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) && !(is_humiliated(player, card, AL_TRIG)) && exile_from_owners_graveyard(player, card)){
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_ANY, "Select a Planeswalker card.");
	  test.subtype = SUBTYPE_PLANESWALKER;
	  new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
	}

  return 0;
}

	/* Aurora Champion	|2|W
	 * Creature - Elf Warrior 3/2
	 * Whenever ~ attacks, if your team controls another Warrior, tap target creature. */

	/* Azra Bladeseeker	|2|R => 0x2007663 card_viashino_racketeer
	 * Creature - Azra Warrior 3/2
	 * When ~ enters the battlefield, each player on your team may discard a card, then each player who discarded a card this way draws a card. */

	/* Azra Oddsmaker	|1|B|R
	 * Creature - Azra Warrior 3/3
	 * At the beginning of combat on your turn, you may discard a card. If you do, choose a creature. Whenever that creature deals combat damage to a player this turn, you draw two cards. */

	/* Blaring Captain	|3|B
	 * Creature - Azra Warrior 2/2
	 * Partner with Blaring Recruiter
	 * Whenever ~ attacks, attacking Warriors get +1/+1 until end of turn. */

	/* Blaring Recruiter	|3|W
	 * Creature - Elf Warrior 2/2
	 * Partner with Blaring Captain
	 * |2|W: Create a 1/1 |Swhite Warrior creature token. */

	/* Bloodborn Scoundrels	|5|B
	 * Creature - Vampire Rogue 4/4
	 * Assist
	 * When ~ enters the battlefield, target opponent loses 2 life and you gain 2 life. */

int bonus_round_legacy(int player, int card, event_t event){
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && ! is_token(trigger_cause_controller, trigger_cause)){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);
		test.type_flag = F1_NO_CREATURE;

		if( new_specific_spell_played(player, card, event, ANYBODY, RESOLVE_TRIGGER_MANDATORY, &test) ){
			copy_spell_from_stack(trigger_cause_controller, trigger_cause_controller, trigger_cause);
		}
	}

	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_bonus_round(int player, int card, event_t event){
	/* Bonus Round	|1|R|R
	 * Sorcery
	 * Until end of turn, whenever a player casts an instant or sorcery spell, that player copies it and may choose new targets for the copy. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_effect(player, card, &bonus_round_legacy);
		// A copy may resolve during cast-trigger dispatch. Its new effect
		// starts with the next spell, not another pass over the current cast.
		if( legacy >= 0 && g_nested_trigger_depth > 0 ){
			add_state(player, legacy, STATE_PROCESSING);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/* Bountiful Promenade	"" => 0x2008a13 plain_mana_producer_tapped
	 * Land
	 * ~ enters the battlefield tapped unless you have two or more opponents.
	 * |T: Add |G or |W. */

int card_bramble_sovereign(int player, int card, event_t event){
	/* Bramble Sovereign	|2|G|G
	 * Creature - Dryad 4/4
	 * Whenever another nontoken creature enters the battlefield, you may pay |1|G. If you do, that creature's controller creates a token that's a copy of that creature. */
	if(	trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && has_mana_multi(player, MANACOST_XG(1,1)) && !(is_humiliated(player, card, AL_TRIG)) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		test.type_flag = F1_NO_TOKEN;

		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY && has_mana_multi(player, MANACOST_XG(1, 1)) ){
		if( charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XG(1,1)))
		{
			token_generation_t token;
			copy_token_definition(player, card, &token, trigger_cause_controller, trigger_cause);
			token.t_player = trigger_cause_controller;
			generate_token(&token);
		}
	}

	return 0;
}

int card_brightling(int player, int card, event_t event){
	/* Brightling	|1|W|W
	 * Creature - Shapeshifter 3/3
	 * |W: ~ gains vigilance until end of turn.
	 * |W: ~ gains lifelink until end of turn.
	 * |W: Return ~ to its owner's hand.
	 * |1: ~ gets +1/-1 or -1/+1 until end of turn. */
	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		if( current_turn == player ){
			return generic_shade(player, card, event, 0, MANACOST_X(1), 1, -1, 0, 0);
		}
		else{
			return generic_shade(player, card, event, 0, MANACOST_X(1), -1, 1, 0, 0);
		}
	}

	if( event == EVENT_CLEANUP ){
		card_instance_t *instance = get_card_instance( player, card);
		instance->targets[1].player = instance->targets[1].card = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_VIGILANCE = 1,
		CHOICE_LIFELINK,
		CHOICE_BOUNCE,
		CHOICE_P1_M1,
		CHOICE_M1_P1
	};

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int white_ability = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_W(1), 0, NULL, NULL);
		int cless_ability = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(1), 0, NULL, NULL);
		int actual_skey = get_special_abilities(player, card);
		actual_skey |= (instance->targets[1].card > -1 ? instance->targets[1].card : 0);

		int priorities[6] = {0};
		priorities[CHOICE_VIGILANCE] = !(actual_skey & SP_KEYWORD_VIGILANCE) && current_phase < PHASE_DECLARE_ATTACKERS &&
									current_turn == player && !is_sick(player, card) ? 10 : 1;
		priorities[CHOICE_LIFELINK] = !(actual_skey & SP_KEYWORD_LIFELINK) && current_phase <= PHASE_AFTER_BLOCKING ? 10 : 1;
		priorities[CHOICE_BOUNCE] = is_this_dying(player, card) ? 10 : 1;
		priorities[CHOICE_P1_M1] = current_turn == player && current_phase == PHASE_AFTER_BLOCKING ? 8 : 1;
		priorities[CHOICE_M1_P1] = current_turn != player && current_phase == PHASE_AFTER_BLOCKING ? 8 : 1;

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Vigilance",		white_ability, priorities[1],
							"Lifelink", 		white_ability, priorities[2],
							"Bounce",			white_ability, priorities[3],
							"+1/-1", 			cless_ability, priorities[4],
							"-1/+1", 			cless_ability, priorities[5]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_VIGILANCE || choice == CHOICE_LIFELINK || choice == CHOICE_BOUNCE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_W(1)) ){
				if( instance->targets[1].card < -1 ){
					instance->targets[1].card = 0;
				}
				instance->targets[1].card |= (choice == CHOICE_VIGILANCE ? SP_KEYWORD_VIGILANCE : 0);
				instance->targets[1].card |= (choice == CHOICE_LIFELINK ? SP_KEYWORD_LIFELINK : 0);
			}
		}
		if( choice == CHOICE_P1_M1 || choice == CHOICE_M1_P1 ){
			charge_mana_for_activated_ability(player, card, MANACOST_X(1));
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_VIGILANCE ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
									0, 0, 0, SP_KEYWORD_VIGILANCE );
		}
		if( choice == CHOICE_LIFELINK ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
									0, 0, 0, SP_KEYWORD_LIFELINK );
		}
		if( choice == CHOICE_BOUNCE ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
		if (choice == CHOICE_P1_M1 ){
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, 1, -1);
		}
		if (choice == CHOICE_M1_P1 ){
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
										instance->parent_controller, instance->parent_card, -1, 1);
		}
	}

	return 0;
}

	/* Bring Down	|3|W
	 * Sorcery
	 * Assist
	 * Destroy target creature with power 4 or greater. */

	/* Bull-Rush Bruiser	|3|R
	 * Creature - Minotaur Warrior 4/3
	 * Whenever ~ attacks, if your team controls another Warrior, ~ gains first strike until end of turn. */

	/* Chakram Retriever	|4|U
	 * Creature - Elemental Hound 2/4
	 * Partner with Chakram Slinger
	 * Whenever you cast a spell during your turn, untap target creature. */

	/* Chakram Slinger	|4|R
	 * Creature - Human Warrior 2/4
	 * Partner with Chakram Retriever
	 * |R, |T: ~ deals 2 damage to target player or planeswalker. */

	/* Charging Binox	|7|G
	 * Creature - Beast 7/5
	 * Assist
	 * Trample */

	/* Cheering Fanatic	|1|R
	 * Creature - Goblin 2/2
	 * Whenever ~ attacks, choose a card name. Spells with the chosen name cost |1 less to cast this turn. */

	/* Combo Attack	|2|G
	 * Sorcery
	 * Two target creatures your team controls each deal damage equal to their power to target creature. */

	/* Decorated Champion	|1|G
	 * Creature - Elf Warrior 2/2
	 * Whenever another Warrior enters the battlefield under your team's control, put a +1/+1 counter on ~. */

	/* Dwarven Lightsmith	|5|W
	 * Creature - Dwarf Cleric 3/4
	 * Assist
	 * When ~ enters the battlefield, creatures your team controls get +1/+1 until end of turn. */

	/* Fan Favorite	|3|B
	 * Creature - Human Rogue 2/2
	 * Assist
	 * |2: ~ gets +1/+1 until end of turn. Any player may activate this ability. */

	/* Fumble	|1|U
	 * Instant
	 * Return target creature to its owner's hand. Gain control of all Auras and Equipment that were attached to it, then attach them to another creature. */

int card_game_plan(int player, int card, event_t event){
	/* Game Plan	|5|U
	 * Sorcery
	 * Assist
	 * Each player shuffles their hand and graveyard into their library, then draws seven cards. Exile ~. */
	assist(player, card, event);

	int rval = resolve_timetwister(player, card, event);
	if (event == EVENT_RESOLVE_SPELL)
		kill_card(player, card, KILL_EXILE);

	return rval;
}

	/* Gang Up	|X|B
	 * Instant
	 * Assist
	 * Destroy target creature with power X or less. */

int card_generous_patron(int player, int card, event_t event){
	/* Generous Patron	|2|G
	 * Creature - Elf Advisor 1/4
	 * When ~ enters the battlefield, support 2.
	 * Whenever you put one or more counters on a creature you don't control, draw a card. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		support(player, card, 2);
	}

	if( event == EVENT_COUNTERS && attacking_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && affected_card_controller != player && !(is_humiliated(player, card, AL_TRIG)) )
			draw_a_card(player);

	return 0;
}

	/* Gorm the Great	|3|G
	 * Legendary Creature - Giant Warrior 2/7
	 * Partner with Virtus the Veiled
	 * Vigilance
	 * ~ must be blocked if able, and ~ must be blocked by two or more creatures if able. */

	/* Grothama, All-Devouring	|3|G|G
	 * Legendary Creature - Wurm 10/8
	 * Other creatures have "Whenever this creature attacks, you may have it fight ~."
	 * When ~ leaves the battlefield, each player draws cards equal to the amount of damage dealt to ~ this turn by sources they controlled. */

	/* Huddle Up	|2|U
	 * Sorcery
	 * Assist
	 * Two target players each draw a card. */

	/* Impetuous Protege	|2|R
	 * Creature - Human Warrior 0/4
	 * Partner with Proud Mentor
	 * Whenever ~ attacks, it gets +X/+0 until end of turn, where X is the greatest power among tapped creatures your opponents control. */

	/* Inner Demon	|2|B|B
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+2, has flying, and is a Demon in addition to its other types.
	 * When ~ enters the battlefield, all non-Demon creatures get -2/-2 until end of turn. */

	/* Jubilant Mascot	|2|W
	 * Creature - Homunculus 1/1
	 * At the beginning of combat on your turn, you may pay |3|W. If you do, support 2. */

	/* Jungle Wayfinder	|2|G
	 * Creature - Elf Warrior 3/3
	 * When ~ enters the battlefield, each player may search their library for a basic land card, reveal it, put it into their hand, then shuffle their library. */

int card_khorvath_brightflame(int player, int card, event_t event){
	/* Khorvath Brightflame	|5|R
	 * Legendary Creature - Dragon 3/4
	 * Partner with Sylvia Brightspear
	 * Flying, haste
	 * Knights your team controls have flying and haste. */
	check_legend_rule(player, card, event);
	haste(player, card, event);
	partner_with(player, card, event, CARD_ID_SYLVIA_BRIGHTSPEAR);

	boost_subtype(player, card, event, SUBTYPE_KNIGHT, 0, 0, KEYWORD_FLYING, SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY|BCT_INCLUDE_SELF);

	return 0;
}

	/* Khorvath's Fury	|4|R
	 * Sorcery
	 * For each player, choose friend or foe. Each friend discards all cards from their hand, then draws that many cards plus one. ~ deals damage to each foe equal to the number of cards in their hand. */

int card_krav_the_unredeemed(int player, int card, event_t event){
	/* Krav, the Unredeemed	|4|B
	 * Legendary Creature - Demon 3/3
	 * Partner with Regna, the Redeemer
	 * |B, Sacrifice X creatures: Target player draws X cards and gains X life. Put X +1/+1 counters on ~. */

	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_REGNA_THE_REDEEMER);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) && has_mana_for_activated_ability(player, card, MANACOST_B(1)) && target_available(player, card, &td) )	// Don't check bf for saccable creatures, since X can be 0
		return 1;

	if( event == EVENT_ACTIVATE && charge_mana_for_activated_ability(player, card, MANACOST_B(1)) && pick_target(&td, "TARGET_PLAYER") ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select creature to sacrifice.");

		instance->number_of_targets = 1;
		instance->info_slot = 0;

		int sacrifices[151];
		int sc = 0;


		while( new_can_sacrifice_as_cost(player, card, &test) ){
				int sac = new_sacrifice(player, card, player, SAC_AS_COST | SAC_JUST_MARK | SAC_RETURN_CHOICE | SAC_DONE | SAC_OPTIONAL, &test);
				if( sac ){
					sacrifices[sc] = BYTE3(sac);
					sc++;
				}
				else{
					break;
				}
		}

		int i;
		for(i=0; i<sc; i++){
			kill_card(player, sacrifices[i], KILL_SACRIFICE);
		}

		instance->info_slot = sc;
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		int pp = instance->parent_controller, pc = instance->parent_card;
		if( instance->info_slot <= 0 )
			return 0;
		draw_cards(instance->targets[0].player, instance->info_slot);
		gain_life(instance->targets[0].player, instance->info_slot);
		if( pp != -1 && pc != -1 && in_play(pp, pc) )
			add_1_1_counters(pp, pc, pp, pc, instance->info_slot);
	}


	return 0;
}

int get_random_permanent(int player, test_definition_t *this_test/*optional*/){
  if (this_test == NULL){
	test_definition_t default_test;
	default_test_definition(&default_test, TYPE_PERMANENT);
	this_test = &default_test;
	}

	if( (active_cards_count[player] - hand_count[player]) <= 0 ){
		return -1;
	}

	if ((trace_mode & 2) && current_turn == 1){
		receive_network_packet(1, 24);
		return dblword_628C10;
	}

	int prm[151], prm_count = 0, c;
	prm[0] = -1;	// in case hand_count[] is wrong and none are found
	for (c = 0; c < active_cards_count[player]; ++c){
		if (in_play(player, c) && new_make_test_in_play(player, c, -1, this_test)){
			prm[prm_count++] = c;
		}
	}

	int rnd = prm_count > 1 ? internal_rand(prm_count) : 0;

	if (trace_mode & 2){	// current_turn will be 0
		dblword_628C10 = prm[rnd];
		byte_628C0C = 24;
		send_network_packet(0, 24);
	}

	return prm[rnd];
}
int card_last_one_standing(int player, int card, event_t event){
	/* Last One Standing	|1|B|R
	 * Sorcery
	 * Choose a creature at random, then destroy the rest. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);

		int crit_player = check_battlefield_for_subtype(player, TYPE_CREATURE, -1);
		int crit_opp = check_battlefield_for_subtype(1-player, TYPE_CREATURE, -1);

		int rnd_player = crit_player ? (crit_opp ? internal_rand(1) : player) : (crit_opp ? 1-player : -1);
		int rnd_crit = get_random_permanent(rnd_player, &this_test);

		if( rnd_player != -1 ){
			char buffer [100];
			scnprintf(buffer, 100, "Last One Standing chose %s at random", get_card_name_by_id(get_id(rnd_player, rnd_crit)));
			DIALOG(player, card, event, DLG_FULLCARD(rnd_player, rnd_crit), DLG_MSG(buffer));
			state_untargettable(rnd_player, rnd_crit, 1);
			new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
			state_untargettable(rnd_player, rnd_crit, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Lava-Field Overlord	|7|R|R
	 * Creature - Dragon 5/4
	 * Assist
	 * Flying
	 * When ~ enters the battlefield, it deals 4 damage to target creature an opponent controls. */

	/* Ley Weaver	|3|G
	 * Creature - Human Druid 2/2
	 * Partner with Lore Weaver
	 * |T: Untap two target lands. */

	/* Lore Weaver	|3|U
	 * Creature - Human Wizard 2/2
	 * Partner with Ley Weaver
	 * |5|U|U: Target player draws two cards. */

	/* Luxury Suite	"" => 0x2008a13 plain_mana_producer_tapped
	 * Land
	 * ~ enters the battlefield tapped unless you have two or more opponents.
	 * |T: Add |B or |R. */

	/* Magma Hellion	|6|R
	 * Creature - Hellion 5/4
	 * Assist
	 * Trample, haste */

	/* Mindblade Render	|1|B
	 * Creature - Azra Warrior 1/3
	 * Whenever your opponents are dealt combat damage, if any of that damage was dealt by a Warrior, you draw a card and you lose 1 life. */

	/* Morphic Pool	"" => 0x2008a13 plain_mana_producer_tapped
	 * Land
	 * ~ enters the battlefield tapped unless you have two or more opponents.
	 * |T: Add |U or |B. */

int card_najeela_the_blade_blossom(int player, int card, event_t event){
	/* Najeela, the Blade-Blossom	|2|R
	 * Legendary Creature - Human Warrior 3/2
	 * Whenever a Warrior attacks, you may have its controller create a 1/1 |Swhite Warrior creature token that's tapped and attacking.
	 * |W|U|B|R|G: Untap all attacking creatures. They gain trample, lifelink, and haste until end of turn. After this phase, there is an additional combat phase. Activate this ability only during combat. */
	check_legend_rule(player, card, event);

	if( xtrigger_condition() == XTRIGGER_ATTACKING || event == EVENT_DECLARE_ATTACKERS){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_WARRIOR;

		store_attackers(player, card, event, 0, ANYBODY, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 1);

	if ( event == EVENT_DAT_ABILITY) {
		int amt = get_card_instance(player, card)->info_slot;
		token_generation_t token;
		default_token_definition(current_turn, card, CARD_ID_WARRIOR, &token);
		token.action = TOKEN_ACTION_ATTACKING;
		token.color_forced = COLOR_TEST_WHITE;
		token.qty = amt;
		generate_token(&token);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		new_manipulate_all(player, card, 2, &this_test, ACT_UNTAP);
		pump_creatures_until_eot_no_repeat(player, card, 2, 1, KEYWORD_TRAMPLE, SP_KEYWORD_LIFELINK | SP_KEYWORD_HASTE, &this_test);
		extra_combat_effect(player, card, event, 0, NULL, 1);
	}

	return generic_activated_ability(player, card, event, GAA_DURING_COMBAT, 0, 1, 1, 1, 1, 1, 0, NULL, NULL);
}

	/* Nimbus Champion	|5|U
	 * Creature - Avatar Warrior 4/4
	 * Flying
	 * Whenever ~ attacks, you may return target creature to its owner's hand if that creature's power is less than or equal to the number of Warriors your team controls. */

int card_okaun_eye_of_chaos(int player, int card, event_t event){
	/* Okaun, Eye of Chaos	|4|R
	 * Legendary Creature - Cyclops Berserker 3/3
	 * Partner with Zndrsplt, Eye of Wisdom
	 * At the beginning of combat on your turn, flip a coin until you lose a flip.
	 * Whenever a player wins a coin flip, double ~'s power and toughness until end of turn. */

	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_ZNDRSPLT_EYE_OF_WISDOM);

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) && current_turn == player )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && current_turn == player ){
		int result = 1;
		while( result == 1 ){
			result = flip_a_coin(player, card);
			get_card_instance(player, card)->regen_status |= KEYWORD_RECALC_POWER|KEYWORD_RECALC_TOUGHNESS;
		}
	}

	if( event == EVENT_COIN_FLIP_WON_OR_LOST && affected_card == 1 ){
		pump_until_eot_merge_previous(player, card, player, card, get_power(player, card), get_toughness(player, card));
	}

	return 0;
}

	/* Out of Bounds	|3|U
	 * Instant
	 * Assist
	 * Counter target spell. */

int card_pirs_whim(int player, int card, event_t event){
	/* Pir's Whim	|3|G
	 * Sorcery
	 * For each player, choose friend or foe. Each friend searches their library for a land card, puts it onto the battlefield tapped, then shuffles their library. Each foe sacrifices an artifact or enchantment they control. */
	if( event == EVENT_RESOLVE_SPELL ){
		int foe[2] = {-1, -1};
		char buffer_caster [50], buffer_opp[50], buffer_player[50];
		scnprintf(buffer_caster, 50, "Which are you?");
		scnprintf(buffer_opp, 50, "Which is %s?", opponent_name);	//EXE_DWORD(0x628b70)
		scnprintf(buffer_player, 50, "Which is the player?");

		foe[player] = DIALOG(player, card, event, DLG_HEADER(buffer_caster), DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
				"Friend", 1, 10,
				"Foe", 1, -10) - 1;
		foe[1-player] = DIALOG(player, card, event, DLG_HEADER(player == HUMAN ? buffer_opp : buffer_player), DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
				"Friend", 1, -10,
				"Foe", 1, 10) - 1;

		APNAP(p,{
					if( foe[p] ){
						test_definition_t this_test;
						default_test_definition(&this_test, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
						new_sacrifice(player, card, p, SAC_NO_CANCEL | SAC_CAUSED, &this_test);
					}
					else{
						tutor_lands(p, TUTOR_PLAY_TAPPED, 1);
					}
				}
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_pir_imaginative_rascal(int player, int card, event_t event){
	/* Pir, Imaginative Rascal	|2|G
	 * Legendary Creature - Human 1/1
	 * Partner with Toothy, Imaginary Friend
	 * If one or more counters would be put on a permanent your team controls, that many plus one of each of those kinds of counters are put on that permanent instead. */
	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_TOOTHY_IMAGINARY_FRIEND);

	return 0;
}

	/* Play of the Game	|6|W|W
	 * Sorcery
	 * Assist
	 * Exile all nonland permanents. */

	/* Proud Mentor	|2|W
	 * Creature - Human Warrior 1/1
	 * Partner with Impetuous Protege
	 * |W, |T: Tap target creature. */

	/* Regna's Sanction	|3|W
	 * Sorcery
	 * For each player, choose friend or foe. Each friend puts a +1/+1 counter on each creature they control. Each foe chooses one untapped creature they control, then taps the rest. */

int card_regna_the_redeemer(int player, int card, event_t event){
	/* Regna, the Redeemer	|5|W
	 * Legendary Creature - Angel 4/4
	 * Partner with Krav, the Unredeemed
	 * Flying
	 * At the beginning of each end step, if your team gained life this turn, create two 1/1 |Swhite Warrior creature tokens. */

	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_KRAV_THE_UNREDEEMED);

	if( eot_trigger(player, card, event) && get_trap_condition(player, TRAP_LIFE_GAINED) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_WARRIOR, &token);
		token.qty = 2;
		token.color_forced = COLOR_TEST_WHITE;
		generate_token(&token);
	}

	return 0;
}

	/* Rowan Kenrith	|4|R|R
	 * Legendary Planeswalker - Rowan (4)
	 * +2: During target player's next turn, each creature that player controls attacks if able.
	 * -2: ~ deals 3 damage to each tapped creature target player controls.
	 * -8: Target player gets an emblem with "Whenever you activate an ability that isn't a mana ability, copy it. You may choose new targets for the copy."
	 * Partner with Will Kenrith
	 * ~ can be your commander. */

	/* Rowan Kenrith Emblem	""
	 * Emblem - Rowan
	 * Whenever you activate an ability that isn't a mana ability, copy it. You may choose new targets for the copy. */

int card_rushblade_commander(int player, int card, event_t event){
	/* Rushblade Commander	|B|R
	 * Creature - Azra Warrior 2/2
	 * Warriors your team controls have haste. */
	boost_subtype(player, card, event, SUBTYPE_WARRIOR, 0,0, 0,SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY|BCT_INCLUDE_SELF);

	return 0;
}

	/* Saltwater Stalwart	|3|U
	 * Creature - Merfolk Warrior 2/4
	 * Whenever ~ deals damage to an opponent, target player draws a card. */

	/* Sea of Clouds	"" => 0x2008a13 plain_mana_producer_tapped
	 * Land
	 * ~ enters the battlefield tapped unless you have two or more opponents.
	 * |T: Add |W or |U. */

	/* Sentinel Tower	|4
	 * Artifact
	 * Whenever an instant or sorcery spell is cast during your turn, ~ deals damage to any target equal to 1 plus the number of instant and sorcery spells cast before that spell this turn. */

	/* Sickle Dancer	|2|B
	 * Creature - Human Warrior 3/2
	 * Whenever ~ attacks, if your team controls another Warrior, ~ gets +1/+1 until end of turn. */

	/* Skystreamer	|4|W
	 * Creature - Griffin 3/2
	 * Assist
	 * Flying
	 * When ~ enters the battlefield, target player gains 4 life. */

	/* Soaring Show-Off	|2|U
	 * Creature - Bird Warrior 2/2
	 * Flying
	 * When ~ enters the battlefield, each player draws a card. */

	/* Soulblade Corrupter	|4|B
	 * Creature - Human Warrior 3/3
	 * Partner with Soulblade Renewer
	 * Deathtouch
	 * Whenever a creature with a +1/+1 counter on it attacks one of your opponents, that creature gains deathtouch until end of turn. */

	/* Soulblade Renewer	|4|G
	 * Creature - Elf Warrior 2/2
	 * Partner with Soulblade Corrupter
	 * When ~ enters the battlefield, support 2. */

int card_spellseeker(int player, int card, event_t event){
	/* Spellseeker	|2|U
	 * Creature - Human Wizard 1/1
	 * When ~ enters the battlefield, you may search your library for an instant or sorcery card with converted mana cost 2 or less, reveal it, put it into your hand, then shuffle your library. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card with converted mana cost 2 or less");
		this_test.cmc = 3;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return 0;
}

	/* Spellweaver Duo	|6|U
	 * Creature - Human Wizard 4/4
	 * Assist
	 * When ~ enters the battlefield, you may return target tapped creature to its owner's hand. */

	/* Spire Garden	"" => 0x2008a13 plain_mana_producer_tapped
	 * Land
	 * ~ enters the battlefield tapped unless you have two or more opponents.
	 * |T: Add |R or |G. */

	/* Stadium Vendors	|3|R
	 * Creature - Goblin 3/3
	 * When ~ enters the battlefield, choose a player. That player adds two mana of any one color they choose. */

int card_stolen_strategy(int player, int card, event_t event){
	/* Stolen Strategy	|4|R
	 * Enchantment
	 * At the beginning of your upkeep, exile the top card of each opponent's library. Until end of turn, you may cast nonland cards from among those exiled cards, and you may spend mana as though it were mana of any color to cast those spells. */
	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && !(is_humiliated(player, card, AL_TRIG)) ){
		int iid = deck_ptr[1-player][0];
		if( iid > -1 ){
			rfg_top_card_of_deck(1-player);
			if( !(cards_data[iid].type & TYPE_LAND) )
				create_may_play_card_from_exile_effect(player, card, 1-player, cards_data[iid].id, MPCFE_FOR_CMC | MPCFE_UNTIL_EOT);
		}
	}

	return global_enchantment(player, card, event);
}

	/* Stunning Reversal	|3|B
	 * Instant
	 * The next time you would lose the game this turn, instead draw seven cards and your life total becomes 1.
	 * Exile ~. */

int card_sylvia_brightspear(int player, int card, event_t event){
	/* Sylvia Brightspear	|2|W
	 * Legendary Creature - Human Knight 2/2
	 * Partner with Khorvath Brightflame
	 * Double strike
	 * Dragons your team controls have double strike. */
	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_KHORVATH_BRIGHTFLAME);

	boost_subtype(player, card, event, SUBTYPE_DRAGON, 0, 0, KEYWORD_DOUBLE_STRIKE, 0, BCT_CONTROLLER_ONLY|BCT_INCLUDE_SELF);

	return 0;
}

	/* The Crowd Goes Wild	|X|G
	 * Sorcery
	 * Assist
	 * Support X.
	 * Each creature with a +1/+1 counter on it gains trample until end of turn. */

	/* Thrasher Brute	|3|B
	 * Creature - Orc Warrior 4/3
	 * Whenever ~ or another Warrior enters the battlefield under your team's control, target opponent loses 1 life and you gain 1 life. */

int card_thrilling_encore(int player, int card, event_t event){
	/* Thrilling Encore	|4|B
	 * Instant
	 * Put onto the battlefield under your control all creature cards in all graveyards that were put there from the battlefield this turn. */
	if( event == EVENT_RESOLVE_SPELL ){
		seek_grave_to_reanimate_this_turn(player, ANYBODY, TYPE_CREATURE | GDC_NONTOKEN, REANIMATE_DEFAULT);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Together Forever	|W|W
	 * Enchantment
	 * When ~ enters the battlefield, support 2.
	 * |1: Choose target creature with a counter on it. When that creature dies this turn, return that card to its owner's hand. */

int card_toothy_imaginary_friend(int player, int card, event_t event){
	/* Toothy, Imaginary Friend	|3|U
	 * Legendary Creature - Illusion 1/1
	 * Partner with Pir, Imaginative Rascal
	 * Whenever you draw a card, put a +1/+1 counter on ~.
	 * When ~ leaves the battlefield, draw a card for each +1/+1 counter on it. */
	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_PIR_IMAGINATIVE_RASCAL);

	if (card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY))
		add_1_1_counter(player, card, player, card);

	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_LEAVES_PLAY_ABILITY )
		draw_cards(player, count_1_1_counters(player, card));

	return 0;
}

	/* Vampire Charmseeker	|6|U|B
	 * Creature - Vampire Wizard 3/4
	 * Assist
	 * Flying
	 * When ~ enters the battlefield, return target instant, sorcery, or creature card from a graveyard to its owner's hand. */

	/* Victory Chimes	|3
	 * Artifact
	 * Untap ~ during each other player's untap step.
	 * |T: A player of your choice adds |C. */

	/* Virtus the Veiled	|2|B
	 * Legendary Creature - Azra Assassin 1/1
	 * Partner with Gorm the Great
	 * Deathtouch
	 * Whenever ~ deals combat damage to a player, that player loses half their life, rounded up. */

	/* Virtus's Maneuver	|2|B
	 * Sorcery
	 * For each player, choose friend or foe. Each friend returns a creature card from their graveyard to their hand. Each foe sacrifices a creature they control. */

	/* Will Kenrith	|4|U|U
	 * Legendary Planeswalker - Will (4)
	 * +2: Until your next turn, up to two target creatures each have base power and toughness 0/3 and lose all abilities.
	 * -2: Target player draws two cards. Until your next turn, instant, sorcery, and planeswalker spells that player casts cost |2 less to cast.
	 * -8: Target player gets an emblem with "Whenever you cast an instant or sorcery spell, copy it. You may choose new targets for the copy."
	 * Partner with Rowan Kenrith
	 * ~ can be your commander. */

	/* Will Kenrith Emblem	""
	 * Emblem - Will
	 * Whenever you cast an instant or sorcery spell, copy it. You may choose new targets for the copy. */

	/* Zndrsplt's Judgment	|4|U
	 * Sorcery
	 * For each player, choose friend or foe. Each friend creates a token that's a copy of a creature they control. Each foe returns a creature they control to its owner's hand. */

int card_zndrsplt_eye_of_wisdom(int player, int card, event_t event){
	/* Zndrsplt, Eye of Wisdom	|4|U
	 * Legendary Creature - Homunculus 1/4
	 * Partner with Okaun, Eye of Chaos
	 * At the beginning of combat on your turn, flip a coin until you lose a flip.
	 * Whenever a player wins a coin flip, draw a card. */
	check_legend_rule(player, card, event);
	partner_with(player, card, event, CARD_ID_OKAUN_EYE_OF_CHAOS);

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) && current_turn == player )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && current_turn == player ){
		int result = 1;
		while( result == 1 )
			result = flip_a_coin(player, card);
	}

	if( event == EVENT_COIN_FLIP_WON_OR_LOST && affected_card == 1 ){
		draw_a_card(player);
	}

	return 0;
}

