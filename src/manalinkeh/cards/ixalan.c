#include "manalink.h"

static int whenever_a_treasure_is_sacrificed(int player, int card, event_t event, int t_player, int trig_mode){

	if( event == EVENT_GRAVEYARD_FROM_PLAY && in_play(affected_card_controller, affected_card) ){
		if( get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE &&
			get_id(affected_card_controller, affected_card) == CARD_ID_TREASURE &&
			! check_special_flags(affected_card_controller, affected_card, SF_KILL_STATE_BASED_ACTION) )
		{
			count_for_gfp_ability(player, card, event, t_player, TYPE_PERMANENT, NULL);
		}
	}

	return resolve_gfp_ability(player, card, event, trig_mode);
}

int explore(int player, int card, event_t event){

	int *deck = deck_ptr[player];
	int iid = -1;
	if( deck[0] != -1 ){
		iid = deck_ptr[player][0];
		reveal_card_iid(player, card, iid);
		if( is_what(-1, deck[0], TYPE_LAND) ){
			add_card_to_hand(player, deck[0] );
			remove_card_from_deck( player, 0 );
		}
		else{
			add_1_1_counter(player, card, player, card);
			if( DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_FULLCARD_ID(deck[0]),
							"Put card on top of library", 			1, 	5,
							"Put card in graveyard", 				1, 	5) == 2)
				mill(player, 1);
		}
	}
	else{
		add_1_1_counter(player, card, player, card);
	}
	dispatch_event(player, card, EVENT_EXPLORE);

	return iid;
}

int card_adanto_vanguard(int player, int card, event_t event){
	/* Adanto Vanguard	|1|W
	 * Creature - Vampire Soldier 1/1
	 * As long as ~ is attacking, it gets +2/+0.
	 * Pay 4 life: ~ gains indestructible until end of turn. */
	if( event == EVENT_POWER && get_card_instance(player, card)->state & STATE_ATTACKING )
		event_result += 2;

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST0, 4, NULL, NULL);
}

	/* Ashes of the Abhorrent	|1|W
	 * Enchantment
	 * Players can't cast spells from graveyards or activate abilities of cards in graveyards.
	 * Whenever a creature dies, you gain 1 life. */

int card_axis_of_mortality(int player, int card, event_t event){
	/* Axis of Mortality	|4|W|W
	 * Enchantment
	 * At the beginning of your upkeep, you may have two target players exchange life totals. */
	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY )
		if( opponent_is_valid_target(player, card) && do_dialog(player, player, card, -1, -1, " Switch life totals\n Keep life totals as they are", 0) == 0 )
			exchange_life_totals(player, 1-player);

	return global_enchantment(player, card, event);
}

	/* Bellowing Aegisaur	|5|W
	 * Creature - Dinosaur 3/5
	 * Enrage - Whenever ~ is dealt damage, put a +1/+1 counter on each other creature you control. */

	/* Bishop of Rebirth	|3|W|W
	 * Creature - Vampire Cleric 3/4
	 * Vigilance
	 * Whenever ~ attacks, you may return target creature card with converted mana cost 3 or less from your graveyard to the battlefield. */

	/* Bishop's Soldier	|1|W	=>m10.c:card_child_of_night 0x200415c
	 * Creature - Vampire Soldier 2/2
	 * Lifelink */

	/* Bright Reprisal	|4|W
	 * Instant
	 * Destroy target attacking creature.
	 * Draw a card. */

	// Demystify: reprint from Onslaught

	/* Duskborne Skymarcher	|W
	 * Creature - Vampire Cleric 1/1
	 * Flying
	 * |W, |T: Target attacking Vampire gets +1/+1 until end of turn. */

	/* Emissary of Sunrise	|2|W => 0x2010e61 card_merfolk_branchwalker
	 * Creature - Human Cleric 2/1
	 * First strike
	 * When ~ enters the battlefield, it explores. */

	/* Encampment Keeper	|W
	 * Creature - Hound 1/1
	 * First strike
	 * |7|W, |T, Sacrifice ~: Creatures you control get +2/+2 until end of turn. */

	/* Glorifier of Dusk	|3|W|W
	 * Creature - Vampire Soldier 4/4
	 * Pay 2 life: ~ gains flying until end of turn.
	 * Pay 2 life: ~ gains vigilance until end of turn. */

	/* Goring Ceratops	|5|W|W
	 * Creature - Dinosaur 3/3
	 * Double strike
	 * Whenever ~ attacks, other creatures you control gain double strike until end of turn. */

	/* Imperial Aerosaur	|3|W
	 * Creature - Dinosaur 3/3
	 * Flying
	 * When ~ enters the battlefield, another target creature you control gets +1/+1 and gains flying until end of turn. */

	/* Imperial Lancer	|W
	 * Creature - Human Knight 1/1
	 * ~ has double strike as long as you control a Dinosaur. */

	/* Inspiring Cleric	|2|W	=>rise_of_the_eldrazi.c:card_lone_missionary 0x20056dd
	 * Creature - Vampire Cleric 3/2
	 * When ~ enters the battlefield, you gain 4 life. */

int card_ixalans_binding(int player, int card, event_t event){
	/* Ixalan's Binding	|3|W
	 * Enchantment
	 * When ~ enters the battlefield, exile target nonland permanent an opponent controls until ~ leaves the battlefield.
	 * Your opponents can't cast spells with the same name as the exiled card. */
	if (event == EVENT_CAN_CAST){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);
		int i;
		for(i=1; i<instance->info_slot; i++){
			if( has_same_name(affected_card_controller, affected_card, -1, get_internal_card_id_from_csv_id(instance->targets[i].card)) && affected_card_controller != player ){
				infinite_casting_cost();
			}
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	return_from_oblivion(player, card, event);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td)  ){
			if( new_pick_target(&td, "Select target nonland permanent an opponent controls.", 0, GS_LITERAL_PROMPT) ){
				int pos = MAX(1, instance->info_slot);
				instance->targets[pos].card = get_card_name(instance->targets[0].player, instance->targets[0].card);
				obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
				instance->info_slot = pos+1;
			}
		}
		else if (player == AI) {
			ai_modifier -= 48;
		}
	}

	return global_enchantment(player, card, event);
}

	/* Kinjalli's Caller	|W
	 * Creature - Human Cleric 0/3
	 * Dinosaur spells you cast cost |1 less to cast. */

	/* Kinjalli's Sunwing	|2|W	=>m14.c:card_imposing_sovereign 0x200aa84
	 * Creature - Dinosaur 2/3
	 * Flying
	 * Creatures your opponents control enter the battlefield tapped. */

	/* Legion Conquistador	|2|W
	 * Creature - Vampire Soldier 2/2
	 * When ~ enters the battlefield, you may search your library for any number of cards named ~, reveal them, put them into your hand, then shuffle your library. */

	/* Legion's Judgment	|2|W	=>innistrad.c:card_smite_the_monstrous 0x2004a44
	 * Sorcery
	 * Destroy target creature with power 4 or greater. */

int card_legions_landing(int player, int card, event_t event){
	/* Legion's Landing	|W
	 * Legendary Enchantment
	 * When ~ enters the battlefield, create a 1/1 |Swhite Vampire creature token with lifelink.
	 * When you attack with three or more creatures, transform ~. */
	check_legend_rule(player, card, event);
	double_faced_card(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_VAMPIRE, &token);
		token.color_forced = COLOR_TEST_WHITE;
		token.pow = token.tou = 1;
		token.s_key_plus = SP_KEYWORD_LIFELINK;
		generate_token(&token);
	}

	store_attackers(player, card, event, DAT_ATTACKS_WITH_3_OR_MORE, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
		transform(player, card);

	return global_enchantment(player, card, event);
}
//--TRANSFORM--
int card_adanto_the_first_fort(int player, int card, event_t event){
	/* Adanto, the First Fort	""
	 * Legendary Land
	 * |T: Add |W.
	 * |2|W, |T: Create a 1/1 |Swhite Vampire creature token with lifelink. */
	check_legend_rule(player, card, event);
	double_faced_card(player, card, event);

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		return mana_producer(player, card, event);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	if(event == EVENT_ACTIVATE ){
		int choice = 0;
		int can_make_token = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(2, 2), 0, NULL, NULL);
		if( !paying_mana() && can_make_token ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Generate a Vampire\n Cancel", 1);
		}

		instance->info_slot = choice;

		if (choice == 0){
			return mana_producer(player, card, event);
		}
		if (choice == 1){
			add_state(player, card, STATE_TAPPED);
			tapped_for_mana_color = -1;
			if (!charge_mana_for_activated_ability(player, card, MANACOST_XW(2,1))){
				untap_card_no_event(player, card);
			}
		}
		else{
			spell_fizzled = 1;
		}
		tapped_for_mana_color = -1;
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_VAMPIRE, &token);
			token.color_forced = COLOR_TEST_WHITE;
			token.pow = token.tou = 1;
			token.s_key_plus = SP_KEYWORD_LIFELINK;
			generate_token(&token);
		}
	}

	return 0;
}

	/* Looming Altisaur	|3|W	0x401000
	 * Creature - Dinosaur 1/7 */

	/* Mavren Fein, Dusk Apostle	|2|W
	 * Legendary Creature - Vampire Cleric 2/2
	 * Whenever one or more nontoken Vampires you control attack, create a 1/1 |Swhite Vampire creature token with lifelink. */

	/* Paladin of the Bloodstained	|3|W
	 * Creature - Vampire Knight 3/2
	 * When ~ enters the battlefield, create a 1/1 |Swhite Vampire creature token with lifelink. */

	/* Pious Interdiction	|3|W
	 * Enchantment - Aura
	 * Enchant creature
	 * When ~ enters the battlefield, you gain 2 life.
	 * Enchanted creature can't attack or block. */

	/* Priest of the Wakening Sun	|W
	 * Creature - Human Cleric 1/1
	 * At the beginning of your upkeep, you may reveal a Dinosaur card from your hand. If you do, you gain 2 life.
	 * |3|W|W, Sacrifice ~: Search your library for a Dinosaur card, reveal it, put it into your hand, then shuffle your library. */

	/* Pterodon Knight	|3|W
	 * Creature - Human Knight 3/3
	 * ~ has flying as long as you control a Dinosaur. */

	/* Queen's Commission	|2|W
	 * Sorcery
	 * Create two 1/1 |Swhite Vampire creature tokens with lifelink. */

	/* Rallying Roar	|2|W
	 * Instant
	 * Creatures you control get +1/+1 until end of turn. Untap them. */

	/* Raptor Companion	|1|W	0x401000
	 * Creature - Dinosaur 3/1 */

	/* Ritual of Rejuvenation	|2|W
	 * Instant
	 * You gain 4 life.
	 * Draw a card. */

	/* Sanguine Sacrament	|X|W|W
	 * Instant
	 * You gain twice X life. Put ~ on the bottom of its owner's library. */

int card_settle_the_wreckage(int player, int card, event_t event){
	/* Settle the Wreckage	|2|W|W
	 * Instant
	 * Exile all attacking creatures target player controls. That player may search their library for that many basic land cards,
	   put those cards onto the battlefield tapped, then shuffle their library. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_SPELL ){
		if( !valid_target(&td) ){
			kill_card(player, card, KILL_DESTROY);
			return 0;
		}
		test_definition_t this_test1;
		default_test_definition(&this_test1, TYPE_CREATURE);
		this_test1.state = STATE_ATTACKING;
		int amount = new_manipulate_all(player, card, get_card_instance(player, card)->targets[0].player, &this_test1, ACT_KILL_EXILE);

		if( amount > 0 ){
			test_definition_t this_test2;
			default_test_definition(&this_test2, TYPE_LAND);
			this_test2.subtype = SUBTYPE_BASIC;
			this_test2.qty = amount;
			new_global_tutor(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test2);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

	/* Sheltering Light	|W
	 * Instant
	 * Target creature gains indestructible until end of turn. Scry 1. */

	/* Shining Aerosaur	|4|W	0x401000
	 * Creature - Dinosaur 3/4
	 * Flying */

	/* Skyblade of the Legion	|1|W	0x401000
	 * Creature - Vampire Soldier 1/3
	 * Flying */

	/* Slash of Talons	|W	=>avacyn_restored.c:card_righteous_blow 0x2005cff
	 * Instant
	 * ~ deals 2 damage to target attacking or blocking creature. */

	/* Steadfast Armasaur	|3|W
	 * Creature - Dinosaur 2/3
	 * Vigilance
	 * |1|W, |T: ~ deals damage equal to its toughness to target creature blocking or blocked by it. */

	/* Sunrise Seeker	|4|W
	 * Creature - Human Scout 3/3
	 * Vigilance
	 * When ~ enters the battlefield, it explores. */

	/* Territorial Hammerskull	|2|W
	 * Creature - Dinosaur 2/3
	 * Whenever ~ attacks, tap target creature an opponent controls. */

	/* Tocatli Honor Guard	|1|W	=>0x401000; =CARD_ID_TORPOR_ORB
	 * Creature - Human Soldier 1/3
	 * Creatures entering the battlefield don't cause abilities to trigger. */

	/* Vampire's Zeal	|W
	 * Instant
	 * Target creature gets +2/+2 until end of turn. If it's a Vampire, it gains first strike until end of turn. */

	/* Wakening Sun's Avatar	|5|W|W|W
	 * Creature - Dinosaur Avatar 7/7
	 * When ~ enters the battlefield, if you cast it from your hand, destroy all non-Dinosaur creatures. */

	// Air Elemental: reprint from Alpha

int card_arcane_adaptation(int player, int card, event_t event){
	/* Arcane Adaptation	|2|U
	 * Enchantment
	 * As ~ enters the battlefield, choose a creature type.
	 * Creatures you control are the chosen type in addition to their other types. The same is true for creature spells you control and creature cards you own that aren't on the battlefield. */
	if( event == EVENT_RESOLVE_SPELL ){
		set_inst_info(get_card_instance(player, card), CARD_ID_ARCANE_ADAPTATION, select_a_subtype(player, card), 0);
	}
	if( event == EVENT_CHANGE_TYPE && in_play(player, card) && affected_card_controller == player && in_play(affected_card_controller, affected_card) && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && !is_humiliated(player, card, AL_STATIC) ){
		DECL_INST();
		add_a_subtype_not_in_play(player, event, inst_info(inst, CARD_ID_ARCANE_ADAPTATION).data);
		if( !has_subtype(affected_card_controller, affected_card, inst_info(inst, CARD_ID_ARCANE_ADAPTATION).data) )
			add_a_subtype(affected_card_controller, affected_card, inst_info(inst, CARD_ID_ARCANE_ADAPTATION).data);
	}

	return global_enchantment(player, card, event);
}
// Cancel: reprint from Time Spiral

int card_chart_a_course(int player, int card, event_t event){
	/* Chart a Course	|1|U
	 * Sorcery
	 * Draw two cards. Then discard a card unless you attacked with a creature this turn. */
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (current_turn == player ? -24 : 24);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		if( get_trap_condition(player, TRAP_RAID) < 1 )
			discard(player, 0, player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}


	/* Daring Saboteur	|1|U
	 * Creature - Human Pirate 2/1
	 * |2|U: ~ can't be blocked this turn.
	 * Whenever ~ deals combat damage to a player, you may draw a card. If you do, discard a card. */

	/* Deadeye Quartermaster	|3|U
	 * Creature - Human Pirate 2/2
	 * When ~ enters the battlefield, you may search your library for an Equipment or Vehicle card, reveal it, put it into your hand, then shuffle your library. */

	/* Deeproot Waters	|2|U
	 * Enchantment
	 * Whenever you cast a Merfolk spell, create a 1/1 |Sblue Merfolk creature token with hexproof. */

	/* Depths of Desire	|2|U
	 * Instant
	 * Return target creature to its owner's hand. Create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Dive Down	|U	=>dragons_of_tarkir.c:card_glint 0x200da27
	 * Instant
	 * Target creature you control gets +0/+3 and gains hexproof until end of turn. */

	/* Dreamcaller Siren	|2|U|U
	 * Creature - Siren Pirate 3/3
	 * Flash
	 * Flying
	 * ~ can block only creatures with flying.
	 * When ~ enters the battlefield, if you control another Pirate, tap up to two target nonland permanents. */

int card_entrancing_melody(int player, int card, event_t event){
	/* Entrancing Melody	|X|U|U
	 * Sorcery
	 * Gain control of target creature with converted mana cost X. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_CREATURE", 1, NULL);
}
	// Favorable Winds: reprint from Avacyn Restored

	/* Fleet Swallower	|5|U|U
	 * Creature - Fish 6/6
	 * Whenever ~ attacks, target player puts the top half of their library, rounded up, into their graveyard. */

	/* Headwater Sentries	|3|U	0x401000
	 * Creature - Merfolk Warrior 2/5 */

int card_herald_of_secret_streams(int player, int card, event_t event){
	/* Herald of Secret Streams	|3|U
	 * Creature - Merfolk Warrior 2/3
	 * Creatures you control with +1/+1 counters on them can't be blocked. */

	if( event == EVENT_ABILITIES && affected_card_controller == player && ! affect_me(player, card) &&
		in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
		in_play(affected_card_controller, affected_card) &&
		is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		count_1_1_counters(affected_card_controller, affected_card) > 0
	){
			unblockable(affected_card_controller, affected_card, event);
	}

	return 0;
}

	/*
	, Cunning Castaway	|1|U|U
	 * Legendary Planeswalker - Jace (3)
	 * +1: Whenever one or more creatures you control deal combat damage to a player this turn, draw a card, then discard a card.
	 * -2: Create a 2/2 |Sblue Illusion creature token with "When this creature becomes the target of a spell, sacrifice it."
	 * -5: Create two tokens that are copies of ~, except they're not legendary. */

	/* Kopala, Warden of Waves	|1|U|U
	 * Legendary Creature - Merfolk Wizard 2/2
	 * Spells your opponents cast that target a Merfolk you control cost |2 more to cast.
	 * Abilities your opponents activate that target a Merfolk you control cost |2 more to activate. */

	/* Lookout's Dispersal	|2|U
	 * Instant
	 * This spell costs |1 less to cast if you control a Pirate.
	 * Counter target spell unless its controller pays |4. */

	/* Navigator's Ruin	|2|U
	 * Enchantment
	 * Raid - At the beginning of your end step, if you attacked with a creature this turn, target opponent puts the top four cards of their library into their graveyard. */

	/* One With the Wind	|1|U	=>innistrad.c:card_spectral_flight 0x2004a4e
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+2 and has flying. */

	// Opt: reprint from Invasion

	/* Overflowing Insight	|4|U|U|U
	 * Sorcery
	 * Target player draws seven cards. */

	/* Perilous Voyage	|1|U
	 * Instant
	 * Return target nonland permanent you don't control to its owner's hand. If its converted mana cost was 2 or less, scry 2. */

	/* Pirate's Prize	|3|U
	 * Sorcery
	 * Draw two cards. Create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

int card_prosperous_pirates(int player, int card, event_t event){
	/* Prosperous Pirates	|4|U
	 * Creature - Human Pirate 3/4
	 * When ~ enters the battlefield, create two Treasure tokens. (They're artifacts with "|T, Sacrifice this artifact: Add one mana of any color.") */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY){
		generate_tokens_by_id(player, card, CARD_ID_TREASURE, 2);
	}
	return 0;
}

	/* River Sneak	|1|U
	 * Creature - Merfolk Warrior 1/1
	 * ~ can't be blocked.
	 * Whenever another Merfolk enters the battlefield under your control, ~ gets +1/+1 until end of turn. */

int card_rivers_rebuke(int player, int card, event_t event){
	/* River's Rebuke	|4|U|U
	 * Sorcery
	 * Return all nonland permanents target player controls to their owner's hand. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_RESOLVE_SPELL ){
		if( !valid_target(&td) ){
			kill_card(player, card, KILL_DESTROY);
			return 0;
		}
		test_definition_t this_test;

		default_test_definition(&this_test, TYPE_ENCHANTMENT);
		new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_BOUNCE);

		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_BOUNCE);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

	/* Run Aground	|3|U
	 * Instant
	 * Put target artifact or creature on top of its owner's library. */

int card_sailor_of_means(int player, int card, event_t event){
	/* Sailor of Means	|2|U
	 * Creature - Human Pirate 1/4
	 * When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}
	return 0;
}

int card_search_for_azcanta(int player, int card, event_t event){
	/* Search for Azcanta	|1|U
	 * Legendary Enchantment
	 * At the beginning of your upkeep, look at the top card of your library. You may put it into your graveyard.
	   Then if you have seven or more cards in your graveyard, you may transform ~. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( deck_ptr[player][0] != -1 )
			if( show_deck(player, deck_ptr[player], 1, "Top card of library", 0, "Into grave?") == -1 )
				mill(player, 1);
		if( count_graveyard(player) > 6 )
			transform(player, card);
	}


	return global_enchantment(player, card, event);
}
//--TRANSFORM--
int card_azcanta_the_sunken_ruin(int player, int card, event_t event){
	/* Azcanta, the Sunken Ruin	""
	 * Legendary Land
	 * |T: Add |U.
	 * |2|U, |T: Look at the top four cards of your library. You may reveal a noncreature, nonland card from among them and put it into your hand.
	   Put the rest on the bottom of your library in any order. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if(!IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		int ai_choice = 0;
		get_card_instance(player, card)->info_slot = 0;
		if( ! paying_mana() && has_mana_for_activated_ability(player, card, MANACOST_XU(2,2)) ){
			ai_choice = 1;
		}

		if( ai_choice == 1){
			choice = do_dialog(player, player, card, -1, -1, " Add mana\n Look at top four\n Cancel", ai_choice);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		else if( choice == 1 ){
			get_card_instance(player, card)->state |= STATE_TAPPED;
			if( !charge_mana_for_activated_ability(player, card, MANACOST_XU(2, 1)) ){
				spell_fizzled = 1;
				untap_card_no_event(player, card);
			}
			else{
				get_card_instance(player, card)->info_slot = choice;
			}
			tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}
	else if( event == EVENT_RESOLVE_ACTIVATION && get_card_instance(player, card)->info_slot == 1 ){
		int to_reveal = count_deck(player);
		to_reveal = MIN(4, to_reveal);
		if (to_reveal > 0){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE | TYPE_LAND, "Select a nonland, noncreature card.");
			test.type_flag = DOESNT_MATCH;
			test.create_minideck = to_reveal;
			test.no_shuffle = 1;

			int card_added = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
			if (card_added > -1)
				--to_reveal;
			if (to_reveal > 0)
				put_top_x_on_bottom(player, player, to_reveal);
		}
	}

	return 0;
}

	/* Shaper Apprentice	|1|U
	 * Creature - Merfolk Wizard 2/1
	 * ~ has flying as long as you control another Merfolk. */

	/* Shipwreck Looter	|1|U
	 * Creature - Human Pirate 2/1
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, you may draw a card. If you do, discard a card. */

	/* Shore Keeper	|U
	 * Creature - Trilobite 0/3
	 * |7|U, |T, Sacrifice ~: Draw three cards. */

	/* Siren Lookout	|2|U => 0x2010e61 card_merfolk_branchwalker
	 * Creature - Siren Pirate 1/2
	 * Flying
	 * When ~ enters the battlefield, it explores. */

int card_siren_stormtamer(int player, int card, event_t event){
	/* Siren Stormtamer	|U
	 * Creature - Siren Pirate Wizard 1/1
	 * Flying
	 * |U, Sacrifice ~: Counter target spell or ability that targets you or a creature you control. */

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_SACRIFICE_ME, MANACOST_U(1), 0, NULL, NULL) ){
			card_instance_t *spell = get_card_instance(card_on_stack_controller, card_on_stack);
			if( spell->number_of_targets > 0 ){
				int i;
				for(i=0; i<spell->number_of_targets; i++){
					if( (spell->targets[i].player == player && spell->targets[i].card == -1) || (spell->targets[i].card != -1 && is_what(spell->targets[i].player, spell->targets[i].card, TYPE_CREATURE) && spell->targets[i].player == player) ){
						return 99;
					}
				}
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( counterspell_validate(player, card, NULL, 0) ){
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_SACRIFICE_ME, MANACOST_U(1), 0, NULL, NULL);
}

	/* Siren's Ruse	|1|U
	 * Instant
	 * Exile target creature you control, then return that card to the battlefield under its owner's control. If a Pirate was exiled this way, draw a card. */

// Spell Pierce: reprint from Zendikar

int card_spell_swindle(int player, int card, event_t event){
	/* Spell Swindle	|3|U|U
	 * Instant
	 * Counter target spell. Create X colorless Treasure artifact tokens, where X is that spell's converted mana cost.
	   They have "|T, Sacrifice this artifact: Add one mana of any color." */

	if( event == EVENT_CAN_CAST || ( event == EVENT_CAST_SPELL && affect_me(player, card) )){
		return counterspell(player, card, event, NULL, 0);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance( player, card );
			int amount = get_cmc(instance->targets[0].player, instance->targets[0].card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_TREASURE, &token);
			token.qty = amount;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Storm Fleet Aerialist	|1|U
	 * Creature - Human Pirate 1/2
	 * Flying
	 * Raid - ~ enters the battlefield with a +1/+1 counter on it if you attacked with a creature this turn. */

	/* Storm Fleet Spy	|2|U
	 * Creature - Human Pirate 2/2
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, draw a card. */

	/* Storm Sculptor	|3|U => 0x2009869 card_keymaster_rogue
	 * Creature - Merfolk Wizard 3/2
	 * ~ can't be blocked.
	 * When ~ enters the battlefield, return a creature you control to its owner's hand. */

	/* Tempest Caller	|2|U|U
	 * Creature - Merfolk Wizard 2/3
	 * When ~ enters the battlefield, tap all creatures target opponent controls. */

	/* Watertrap Weaver	|2|U	=>m15.c:card_frost_lynx 0x200c8c0
	 * Creature - Merfolk Wizard 2/2
	 * When ~ enters the battlefield, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step. */

	/* Wind Strider	|4|U	=>time_spiral.c:card_ashcoat_bear 0x200cb63
	 * Creature - Merfolk Wizard 3/3
	 * Flash
	 * Flying */

	/* Anointed Deacon	|4|B
	 * Creature - Vampire Cleric 3/3
	 * At the beginning of combat on your turn, you may have target Vampire get +2/+0 until end of turn. */

int card_arguels_blood_fast(int player, int card, event_t event){
	/* Arguel's Blood Fast	|1|B
	 * Legendary Enchantment
	 * |1|B, Pay 2 life: Draw a card.
	 * At the beginning of your upkeep, if you have 5 or less life, you may transform ~. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && life[player]<6)
		transform(player, card);

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}
	if( event == EVENT_ACTIVATE ){
		ai_modifier += ((life[player]-14) + (count_subtype(player, TYPE_LAND, -1) * 2));
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_XB(1,1), 2, NULL, NULL);
}
//--TRANSFORM--
int card_temple_of_aclazotz(int player, int card, event_t event){
	/* Temple of Aclazotz	""
	 * Legendary Land
	 * |T: Add |B.
	 * |T, Sacrifice a creature: You gain life equal to the sacrificed creature's toughness. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

#define CAN_SAC	(!is_tapped(player, card) && !is_animated_and_sick(player, card) && can_use_activated_abilities(player, card) && can_sacrifice_as_cost(player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0))

	if (event == EVENT_CAN_ACTIVATE){
		int rval = mana_producer(player, card, event);
		if (rval){
			return rval;
		}
		return CAN_SAC;
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if (!paying_mana() && CAN_SAC){
			choice = do_dialog(player, player, card, -1, -1, " Add mana\n Sac and gain life\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		else if( choice == 1 ){
				add_state(player, card, STATE_TAPPED);
				if (charge_mana_for_activated_ability(player, card, MANACOST0) ){
					test_definition_t test;
					new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
					int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
					if (!sac){
						untap_card_no_event(player, card);
						cancel = 1;
						return 0;
					}
					instance->info_slot = get_toughness(BYTE2(sac), BYTE3(sac));
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				}
				else{
					untap_card_no_event(player, card);
					spell_fizzled = 1;
				}
				tapped_for_mana_color = -1;
		}
		else{
			untap_card_no_event(player, card);
			spell_fizzled = 1;
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			gain_life(player, instance->info_slot);
		}
	}

	return mana_producer(player, card, event);
#undef CAN_SAC
}
	/* Bishop of the Bloodstained	|3|B|B
	 * Creature - Vampire Cleric 3/3
	 * When ~ enters the battlefield, target opponent loses 1 life for each Vampire you control. */

	/* Blight Keeper	|B
	 * Creature - Bat Imp 1/1
	 * Flying
	 * |7|B, |T, Sacrifice ~: Target opponent loses 4 life and you gain 4 life. */

	/* Bloodcrazed Paladin	|1|B
	 * Creature - Vampire Knight 1/1
	 * Flash
	 * ~ enters the battlefield with a +1/+1 counter on it for each creature that died this turn. */

	/* Boneyard Parley	|5|B|B
	 * Sorcery
	 * Exile up to five target creature cards from graveyards. An opponent separates those cards into two piles. Put all cards from the pile of your choice onto the battlefield under your control and the rest into their owners' graveyards. */

	/* Contract Killing	|3|B|B
	 * Sorcery
	 * Destroy target creature. Create two colorless Treasure artifact tokens with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Costly Plunder	|1|B
	 * Instant
	 * As an additional cost to cast this spell, sacrifice an artifact or creature.
	 * Draw two cards. */

	/* Dark Nourishment	|4|B	=>darksteel.c:card_essence_drain 0x2006768
	 * Instant
	 * ~ deals 3 damage to any target. You gain 3 life. */

	/* Deadeye Tormentor	|2|B
	 * Creature - Human Pirate 2/2
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, target opponent discards a card. */

	/* Deadeye Tracker	|B
	 * Creature - Human Pirate 1/1
	 * |1|B, |T: Exile two target cards from an opponent's graveyard. ~ explores. */

	/* Deathless Ancient	|4|B|B
	 * Creature - Vampire Knight 4/4
	 * Flying
	 * Tap three untapped Vampires you control: Return ~ from your graveyard to your hand. */

	/* Desperate Castaways	|1|B
	 * Creature - Human Pirate 2/3
	 * ~ can't attack unless you control an artifact. */

	/* Dire Fleet Hoarder	|1|B
	 * Creature - Human Pirate 2/1
	 * When ~ dies, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Dire Fleet Interloper	|3|B
	 * Creature - Human Pirate 2/2
	 * Menace
	 * When ~ enters the battlefield, it explores. */

	/* Dire Fleet Ravager	|3|B|B
	 * Creature - Orc Pirate Wizard 4/4
	 * Menace, deathtouch
	 * When ~ enters the battlefield, each player loses a third of their life, rounded up. */

	// Duress: reprint from Urza's Saga

	/* Fathom Fleet Captain	|1|B
	 * Creature - Human Pirate 2/1
	 * Menace
	 * Whenever ~ attacks, if you control another nontoken Pirate, you may pay |2. If you do, create a 2/2 |Sblack Pirate creature token with menace. */

	/* Fathom Fleet Cutthroat	|3|B (== Manticore from Adventures in the Forgotten Realms, but that's not in)
	 * Creature - Human Pirate 3/3
	 * When ~ enters the battlefield, destroy target creature an opponent controls that was dealt damage this turn. */

	/* Grim Captain's Call	|2|B
	 * Sorcery
	 * Return a Pirate card from your graveyard to your hand, then do the same for Vampire, Dinosaur, and Merfolk. */

	/* Heartless Pillage	|2|B
	 * Sorcery
	 * Target opponent discards two cards.
	 * Raid - If you attacked with a creature this turn, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

int card_kitesail_freebooter(int player, int card, event_t event){
	/* Kitesail Freebooter	|1|B	200f84a
	 * Creature - Human Pirate 1/2
	 * Flying
	 * When ~ enters the battlefield, target opponent reveals their hand. You choose a noncreature, nonland card from it. Exile that card until ~ leaves the battlefield. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_ETB_ABILITY ){
		if( target_opponent(player, card) && hand_count[1-player] ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_LAND, "Select a nonland, noncreature card.");
			this_test.type_flag = DOESNT_MATCH;
			this_test.zone = TARGET_ZONE_HAND;

			int cannot_cancel = check_battlefield_for_special_card(player, card, instance->targets[0].player, CBFSC_CHECK_ONLY, &this_test);

			int selected = new_select_a_card(player, instance->targets[0].player, TUTOR_FROM_HAND, cannot_cancel, AI_MAX_VALUE, -1, &this_test);
			if( selected > -1 ){
				create_card_name_legacy(player, card, get_id(instance->targets[0].player, selected));
				exile_card_and_remember_it_on_exiledby(player, card, instance->targets[0].player, selected);
			}
		}
	}
	leaves_play(player, card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		return_cards_exiled_by_me_to_hand(player, card);
	}

	return 0;
}

	/* Lurking Chupacabra	|3|B
	 * Creature - Beast Horror 2/3
	 * Whenever a creature you control explores, target creature an opponent controls gets -2/-2 until end of turn. */

	/* March of the Drowned	|B
	 * Sorcery
	 * Choose one -
	 * * Return target creature card from your graveyard to your hand.
	 * * Return two target Pirate cards from your graveyard to your hand. */

	// Mark of the Vampire: reprint from Magic 2013

	/* Queen's Agent	|5|B
	 * Creature - Vampire Scout 3/3
	 * Lifelink
	 * When ~ enters the battlefield, it explores. */

	/* Queen's Bay Soldier	|1|B	0x401000
	 * Creature - Vampire Soldier 2/2 */

	/* Raiders' Wake	|3|B
	 * Enchantment
	 * Whenever an opponent discards a card, that player loses 2 life.
	 * Raid - At the beginning of your end step, if you attacked with a creature this turn, target opponent discards a card. */

static int revel_in_riches_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_REVEL_IN_RICHES ){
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
				count_for_gfp_ability(player, card, event, 1-player, TYPE_CREATURE, NULL);

			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for (; amount > 0; --amount){
			damage_player(player, 1, player, card);
			draw_a_card(player);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_revel_in_riches(int player, int card, event_t event){
	/* Revel in Riches	|4|B
	 * Enchantment
	 * Whenever a creature an opponent controls dies, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color."
	 * At the beginning of your upkeep, if you control ten or more Treasures, you win the game. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == revel_in_riches_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &revel_in_riches_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	count_for_gfp_ability(player, card, event, 1-player, TYPE_CREATURE, NULL);

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		generate_tokens_by_id(player, card, CARD_ID_TREASURE, BYTE0(result));
	}

	if( current_turn == player && upkeep_trigger(player, card, event) && !is_humiliated(player, card, AL_TRIG) )
		if( count_subtype(player, -1, SUBTYPE_TREASURE) > 9 )
			lose_the_game(1-player);

	return global_enchantment(player, card, event);
}

	/* Ruin Raider	|2|B
	 * Creature - Orc Pirate 3/2
	 * Raid - At the beginning of your end step, if you attacked with a creature this turn, reveal the top card of your library and put that card into your hand. You lose life equal to the card's converted mana cost. */

	/* Ruthless Knave	|2|B
	 * Creature - Orc Pirate 3/2
	 * |2|B, Sacrifice a creature: Create two colorless Treasure artifact tokens with "|T, Sacrifice this artifact: Add one mana of any color."
	 * Sacrifice three Treasures: Draw a card. */

	/* Sanctum Seeker	|2|B|B
	 * Creature - Vampire Knight 3/4
	 * Whenever a Vampire you control attacks, each opponent loses 1 life and you gain 1 life. */

	/* Seekers' Squire	|1|B
	 * Creature - Human Scout 1/2
	 * When ~ enters the battlefield, it explores. */

	/* Skittering Heartstopper	|B	=>morningtide.c:card_moonglove_changeling 0x2007b63
	 * Creature - Insect 1/2
	 * |B: ~ gains deathtouch until end of turn. */

	/* Skulduggery	|B
	 * Instant
	 * Until end of turn, target creature you control gets +1/+1 and target creature an opponent controls gets -1/-1. */

int card_skymarch_bloodletter(int player, int card, event_t event){
	/* Skymarch Bloodletter	|2|B
	 * Creature - Vampire Soldier 2/2
	 * Flying
	 * When ~ enters the battlefield, target opponent loses 1 life and you gain 1 life. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;

		if( would_validate_arbitrary_target(&td, 1-player, -1) ){
			lose_life(1-player, 1);
			gain_life(player, 1);
		}
	}

	return 0;
}

	/* Spreading Rot	|4|B => Despoil from prophecy
	 * Sorcery
	 * Destroy target land. Its controller loses 2 life. */

	/* Sword-Point Diplomacy	|2|B
	 * Sorcery
	 * Reveal the top three cards of your library. For each of those cards, put that card into your hand unless any opponent pays 3 life. Then exile the rest. */

	/* Vanquish the Weak	|2|B	=>origins.c:card_reave_soul 0x200dd01
	 * Instant
	 * Destroy target creature with power 3 or less. */

	/* Vicious Conquistador	|B	=>worldwake.c:card_pulse_tracker 0x200292e
	 * Creature - Vampire Soldier 1/2
	 * Whenever ~ attacks, each opponent loses 1 life. */

int card_vraskas_contempt(int player, int card, event_t event){
	/* Vraska's Contempt	|2|B|B
	 * Instant
	 * Exile target creature or planeswalker. You gain 2 life. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			gain_life(player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or planeswalker.", 1, NULL);
}

int card_walk_the_plank(int player, int card, event_t event){
	/* Walk the Plank	|B|B
	 * Sorcery
	 * Destroy target non-Merfolk creature. */
	if (!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_MERFOLK;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

	if (event == EVENT_RESOLVE_SPELL){
		card_instance_t* instance = get_card_instance(player, card);
		if (validate_target(player, card, &td, 0))
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target non-Merfolk creature.", 1, NULL);
}

	/* Wanted Scoundrels	|1|B
	 * Creature - Human Pirate 4/3
	 * When ~ dies, target opponent creates two colorless Treasure artifact tokens with "|T, Sacrifice this artifact: Add one mana of any color." */

int card_angraths_marauders(int player, int card, event_t event){
	/* Angrath's Marauders	|5|R|R
	 * Creature - Human Pirate 4/4
	 * If a source you control would deal damage to a permanent or player, it deals double that damage to that permanent or player instead. */

  card_instance_t* damage = damage_being_dealt(event);
  if (damage
	  && damage->damage_source_player == player)
	damage->info_slot *= 2;

  return 0;
}

	/* Bonded Horncrest	|3|R
	 * Creature - Dinosaur 5/5
	 * ~ can't attack or block alone. */

	/* Brazen Buccaneers	|3|R
	 * Creature - Human Pirate 2/2
	 * Haste
	 * When ~ enters the battlefield, it explores. */

	/* Burning Sun's Avatar	|3|R|R|R
	 * Creature - Dinosaur Avatar 6/6
	 * When ~ enters the battlefield, it deals 3 damage to target opponent or planeswalker and 3 damage to up to one target creature. */

int card_captain_lannery_storm(int player, int card, event_t event){
	/* Captain Lannery Storm	|2|R
	 * Legendary Creature - Human Pirate 2/2
	 * Haste
	 * Whenever ~ attacks, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color."
	 * Whenever you sacrifice a Treasure, ~ gets +1/+0 until end of turn. */

	check_legend_rule(player, card, event);
	haste(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
		generate_token_by_id(player, card, CARD_ID_TREASURE);


	int amount = whenever_a_treasure_is_sacrificed(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);
	if( amount ){
		pump_until_eot_merge_previous(player, card, player, card, amount, 0);
	}

	return 0;
}

	/* Captivating Crew	|3|R
	 * Creature - Human Pirate 4/3
	 * |3|R: Gain control of target creature an opponent controls until end of turn. Untap that creature. It gains haste until end of turn. Activate this ability only any time you could cast a sorcery. */

	/* Charging Monstrosaur	|4|R	=>homelands.c:card_ambush_party	0x200bb46
	 * Creature - Dinosaur 5/5
	 * Trample, haste */

	// Demolish: reprint from Odyssey

	/* Dinosaur Stampede	|2|R
	 * Instant
	 * Attacking creatures get +2/+0 until end of turn. Dinosaurs you control gain trample until end of turn. */

	// Dual Shot: reprint from Shadows over Innistrad

	/* Fathom Fleet Firebrand	|1|R	=> card_wildfire_emissary 200bb0a
	 * Creature - Human Pirate 2/2
	 * |1|R: ~ gets +1/+0 until end of turn. */

int card_fiery_cannonade(int player, int card, event_t event){
	/* Fiery Cannonade	|2|R
	 * Instant
	 * ~ deals 2 damage to each non-Pirate creature. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_PIRATE;
		this_test.subtype_flag = DOESNT_MATCH;
		new_damage_all(player, card, ANYBODY, 2, 0, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Fire Shrine Keeper	|R
	 * Creature - Elemental 1/1
	 * Menace
	 * |7|R, |T, Sacrifice ~: It deals 3 damage to each of up to two target creatures. */

	/* Firecannon Blast	|1|R|R
	 * Sorcery
	 * ~ deals 3 damage to target creature.
	 * Raid - ~ deals 6 damage to that creature instead if you attacked with a creature this turn. */

	/* Frenzied Raptor	|2|R
	 * Creature - Dinosaur 4/2 */

	/* Headstrong Brute	|2|R
	 * Creature - Orc Pirate 3/3
	 * ~ can't block.
	 * ~ has menace as long as you control another Pirate. */

	// Hijack: reprint from Kaladesh

	// Lightning Strike: reprint from Theros

	/* Lightning-Rig Crew	|2|R
	 * Creature - Goblin Pirate 0/5
	 * |T: ~ deals 1 damage to each opponent.
	 * Whenever you cast a Pirate spell, untap ~. */

int card_makeshift_munitions(int player, int card, event_t event){
	/* Makeshift Munitions	|1|R
	 * Enchantment
	 * |1, Sacrifice an artifact or creature: ~ deals 1 damage to any target. */

	if( event == EVENT_CAN_CAST ){
		return 1;
	}

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		damage_target0(player, card, 1);
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_X(1), 0,
															&td, "TARGET_ANY", TYPE_ARTIFACT|TYPE_CREATURE, NULL, 0);
}

	/* Nest Robber	|1|R	=>homelands.c:card_ambush_party	0x200bb46
	 * Creature - Dinosaur 2/1
	 * Haste */

	/* Otepec Huntmaster	|1|R
	 * Creature - Human Shaman 1/2
	 * Dinosaur spells you cast cost |1 less to cast.
	 * |T: Target Dinosaur gains haste until end of turn. */

int card_rampaging_ferocidon(int player, int card, event_t event){
	/* Rampaging Ferocidon	|2|R
	 * Creature - Dinosaur 3/3
	 * Menace
	 * Players can't gain life.
	 * Whenever another creature enters the battlefield, ~ deals 1 damage to that creature's controller. */

	menace(player, card, event);

	if( in_play(player, card) && event == EVENT_STATIC_EFFECTS && affect_me(player, card) )
	{
		player_bits[0] |= PB_CANT_GAIN_LIFE;
		player_bits[1] |= PB_CANT_GAIN_LIFE;
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;

		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		damage_player(trigger_cause_controller, 1, player, card);
	}

	return 0;
}

	/* Raptor Hatchling	|1|R
	 * Creature - Dinosaur 1/1
	 * Enrage - Whenever ~ is dealt damage, create a 3/3 |Sgreen Dinosaur creature token with trample. */

	/* Repeating Barrage	|1|R|R
	 * Sorcery
	 * ~ deals 3 damage to any target.
	 * Raid - |3|R|R: Return ~ from your graveyard to your hand. Activate this ability only if you attacked with a creature this turn. */

	/* Rigging Runner	|R
	 * Creature - Goblin Pirate 1/1
	 * First strike
	 * Raid - ~ enters the battlefield with a +1/+1 counter on it if you attacked with a creature this turn. */

	/* Rile	|R
	 * Sorcery
	 * ~ deals 1 damage to target creature you control. That creature gains trample until end of turn.
	 * Draw a card. */

	/* Rowdy Crew	|2|R|R
	 * Creature - Human Pirate 3/3
	 * Trample
	 * When ~ enters the battlefield, draw three cards, then discard two cards at random. If two cards that share a card type are discarded this way, put two +1/+1 counters on ~. */

// Rummaging Goblin: reprint from Magic 2013

int card_star_of_extinction(int player, int card, event_t event){
	/* Star of Extinction	|5|R|R
	 * Sorcery
	 * Destroy target land. ~ deals 20 damage to each creature and each planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !valid_target(&td) ){
			kill_card(player, card, KILL_DESTROY);
			return 0;
		}
		card_instance_t *instance = get_card_instance(player, card);
		kill_card( instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		int i, c;
		for (i = 0; i < 2; i++){
			int p = i == 0 ? current_turn : 1-current_turn;
			for (c = active_cards_count[p] - 1; c >= 0; --c){
				if( is_what(p, c, TYPE_CREATURE) ){
					damage_creature(p, c, 20, player, card);
				}
				if( is_what(p, c, TARGET_TYPE_PLANESWALKER) ){
					damage_creature(p, c, 20, player, card);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

	/* Storm Fleet Arsonist	|4|R
	 * Creature - Orc Pirate 4/4
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, target opponent sacrifices a permanent. */

	/* Storm Fleet Pyromancer	|4|R	=>khans_of_tarkir.c:card_mardu_heart_piercer 0x200cea6
	 * Creature - Human Pirate Wizard 3/2
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, ~ deals 2 damage to any target. */

	/* Sun-Crowned Hunters	|4|R|R
	 * Creature - Dinosaur 5/4
	 * Enrage - Whenever ~ is dealt damage, it deals 3 damage to target opponent or planeswalker. */

int card_sunbirds_invocation(int player, int card, event_t event){
	/* Sunbird's Invocation	|5|R
	 * Enchantment
	 * Whenever you cast a spell from your hand, reveal the top X cards of your library, where X is that spell's converted mana cost.
	   You may cast a card revealed this way with converted mana cost X or less without paying its mana cost.
	   Put the rest on the bottom of your library in a random order. */

	


	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && reason_for_trigger_controller == player &&
		!(not_played_from_hand(trigger_cause_controller, trigger_cause)) )
	{
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		int amount = MIN(get_cmc(trigger_cause_controller, trigger_cause), count_deck(player));
		if( ! amount ){
			return 0;
		}
		show_deck(player, deck_ptr[player], amount, "Cards revealed by Sunbird's Invocation.", 0, str_Done);
		int selection_array[2][amount];
		int pc = 0;
		int selected[2] = {-1, -1};
		int i;
		for(i=0; i<amount; i++){
			selection_array[0][i] = deck_ptr[player][i], selection_array[1][i] = deck_ptr[player][i];
			if( can_legally_play_iid(player, deck_ptr[player][i]) &&
				(get_cmc_by_internal_id(deck_ptr[player][i]) <= get_cmc(trigger_cause_controller, trigger_cause)) &&
				!(cards_data[deck_ptr[player][i]].type & TYPE_LAND)
			){
				pc++;
			}
			else{
				selection_array[1][i] = iid_draw_a_card;
			}
		}
		for(i=0; i<amount; i++){
			remove_card_from_deck(player, 0);
		}
		if( pc ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a spell to cast.");
			this_test.type_flag = DOESNT_MATCH;
			this_test.id = 904;
			this_test.id_flag = DOESNT_MATCH;
			for(i=0; i<1; i++){
				if( pc ){
					int s = select_card_from_zone(player, player, selection_array[1], amount, 0, AI_MAX_CMC, -1, &this_test);
					if( s != -1 ){
						selected[i] = selection_array[0][s];
						selection_array[0][s] = -1;
						selection_array[1][s] = iid_draw_a_card;
						pc--;
					}
				}
			}
		}
		for(i=amount-1; i > -1; i--){
			if( selection_array[0][i] != -1 ){
				raw_put_iid_on_top_of_deck(player, selection_array[0][i]);
			}
		}
		//We're not really playing the spells from opponent's deck, we're just "faking" it.
		for(i=0; i<1; i++){
			if( selected[i] != -1 ){
				amount--;
				fake_play_card_in_zone_for_free(player, player, selected[i], SF_PLAYED_FROM_DECK);
			}
		}
		put_top_x_on_bottom_in_random_order(player, amount);
	}

	return global_enchantment(player, card, event);
}

// Sure Strike: reprint from Battle for Zendikar

	/* Swashbuckling	|1|R	=>zendikar.c:card_goblin_war_paint 0x2001b2d
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+2 and has haste. */

	/* Thrash of Raptors	|3|R
	 * Creature - Dinosaur 3/3
	 * As long as you control another Dinosaur, ~ gets +2/+0 and has trample. */

	/* Tilonalli's Knight	|1|R
	 * Creature - Human Knight 2/2
	 * Whenever ~ attacks, if you control a Dinosaur, ~ gets +1/+1 until end of turn. */

	/* Tilonalli's Skinshifter	|2|R
	 * Creature - Human Shaman 0/1
	 * Haste
	 * Whenever ~ attacks, it becomes a copy of another target nonlegendary attacking creature until end of turn. */

	/* Trove of Temptation	|3|R
	 * Enchantment
	 * Each opponent must attack you or a planeswalker you control with at least one creature each combat if able.
	 * At the beginning of your end step, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Unfriendly Fire	|4|R	=>tempest.c:card_lightning_blast 0x200cce4
	 * Instant
	 * ~ deals 4 damage to any target. */

int card_vances_blasting_cannons(int player, int card, event_t event){
	/* Vance's Blasting Cannons	|3|R
	 * Legendary Enchantment
	 * At the beginning of your upkeep, exile the top card of your library. If it's a nonland card, you may cast that card this turn.
	 * Whenever you cast your third spell in a turn, you may transform ~. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int csvid = cards_data[deck_ptr[player][0]].id;
		rfg_top_card_of_deck(player);
		if( !is_what(-1, csvid, TYPE_LAND) )
			create_may_play_card_from_exile_effect(player, card, player, csvid, MPCFE_UNTIL_EOT);
	}
	if( event != EVENT_TRIGGER || get_spell_cast_ordinal(trigger_cause_controller, trigger_cause) == 3 && new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_AI(player), NULL) )
		transform(player, card);

	return global_enchantment(player, card, event);
}
// --TRANSFORM--
int card_spitfire_bastion(int player, int card, event_t event){
	/* Spitfire Bastion	""
	 * Legendary Land
	 * |T: Add |R.
	 * |2|R, |T: ~ deals 3 damage to any target. */
	double_faced_card(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		instance->number_of_targets = 0;
		instance->info_slot = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(3, 1), 0, &td, "TARGET_ANY") )
		{
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Deal damage\n Cancel", 1);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
			instance->state |= STATE_TAPPED;
			generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(2, 1), 0, &td, "TARGET_ANY");
			if( spell_fizzled )
				instance->state &= ~STATE_TAPPED;
			else{
				instance->info_slot = choice;
			}
			tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			damage_target0(player, card, 3);
		}
	}

	return 0;
}

	/* Wily Goblin	|R|R => 0x201207c card_sailor_of_means
	 * Creature - Goblin Pirate 1/1
	 * When ~ enters the battlefield, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Ancient Brontodon	|6|G|G	0x401000
	 * Creature - Dinosaur 9/9 */

	/* Atzocan Archer	|2|G
	 * Creature - Human Archer 1/4
	 * Reach
	 * When ~ enters the battlefield, you may have it fight another target creature. */

	/* Blinding Fog	|2|G
	 * Instant
	 * Prevent all damage that would be dealt to creatures this turn. Creatures you control gain hexproof until end of turn. */

	/* Blossom Dryad	|2|G	=>unlimited.c:card_ley_druid 0x2003c39
	 * Creature - Dryad 2/2
	 * |T: Untap target land. */

int card_carnage_tyrant(int player, int card, event_t event){
	/* Carnage Tyrant	|4|G|G
	 * Creature - Dinosaur 7/6
	 * This spell can't be countered.
	 * Trample, hexproof */
	cannot_be_countered(player, card, event);

	hexproof(player, card, event);

	return 0;
}

	/* Colossal Dreadmaw	|4|G|G	0x401000
	 * Creature - Dinosaur 6/6
	 * Trample */

static int test_dinosaur_or_land(int iid, intptr_t value, int player, int card){
	return is_what(-1, iid, TYPE_LAND) || has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_DINOSAUR);
}
int card_commune_with_dinosaurs(int player, int card, event_t event){
	/* Commune with Dinosaurs	|G
	 * Sorcery
	 * Look at the top five cards of your library. You may reveal a Dinosaur or land card from among them and put it into your hand. Put the rest on the bottom of your library in any order. */

	if (event == EVENT_RESOLVE_SPELL){
		int amount = MIN(5, count_deck(player));
		if (amount > 0){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_NONE, "Select a Dinosaur or land card.");
			test.special_selection_function = test_dinosaur_or_land;
			// wtf are these next two fields doing in this struct?
			test.create_minideck = amount;
			test.no_shuffle = 1;

			if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) >= 0){
				--amount;
			}
			if (amount > 0){
				put_top_x_on_bottom(player, player, amount);
			}
        }
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/* Crash the Ramparts	|2|G	=>mirrodin.c:card_predators_strike 0x200532c
	 * Instant
	 * Target creature gets +3/+3 and gains trample until end of turn. */

int card_crushing_canopy(int player, int card, event_t event){
	/* Crushing Canopy	|2|G
	 * Instant
	 * Choose one -
	 * * Destroy target creature with flying.
	 * * Destroy target enchantment. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_FLYER = 1,
		CHOICE_ENCHANTMENT,
	};

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.required_abilities = KEYWORD_FLYING;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_FLYING", 1, NULL) )
			return 1;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "TARGET_ENCHANTMENT", 1, NULL);
	}

	if(	event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Destroy a flying creature", can_target(&td1), 5,
								"Destroy an enchantment", can_target(&td2), 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_FLYER )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_FLYING", 1, NULL);
			if( choice == CHOICE_ENCHANTMENT )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "TARGET_ENCHANTMENT", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( (choice == CHOICE_FLYER && valid_target(&td1)) || (choice == CHOICE_ENCHANTMENT && valid_target(&td2)) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_deathgorge_scavenger(int player, int card, event_t event){
	/* Deathgorge Scavenger	|2|G
	 * Creature - Dinosaur 3/2
	 * Whenever ~ enters the battlefield or attacks, you may exile target card from a graveyard. If a creature card is exiled this way, you gain 2 life. If a noncreature card is exiled this way, ~ gets +1/+1 until end of turn. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_ETB_ABILITY || event == EVENT_DAT_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");
		if( select_target_from_either_grave(player, card, 0, AI_MIN_VALUE, AI_MAX_VALUE, &test, 0, 1) != -1){
			card_instance_t* instance = get_card_instance(player, card);
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				int crit = cards_data[get_grave(instance->targets[0].player)[selected]].type & TYPE_CREATURE;
				rfg_card_from_grave(instance->targets[0].player, selected);
				if( crit ){
					gain_life(player, 2);
				}
				else{
					pump_until_eot_merge_previous(player, card, player, card, 1, 1);
				}
			}
		}
	}

	return 0;
}

int card_deeproot_champion (int player, int card, event_t event){
	/* Deeproot Champion	|1|G
	 * Creature - Merfolk Shaman 1/1
	 * Whenever you cast a noncreature spell, put a +1/+1 counter on ~. */
	 
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = DOESNT_MATCH;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ) 
		add_1_1_counter(player, card, player, card);

	return 0;
}

	/* Deeproot Warrior	|1|G => Norwood Warrior
	 * Creature - Merfolk Warrior 2/2
	 * Whenever ~ becomes blocked, it gets +1/+1 until end of turn. */

int card_generic_combat_1_mana_producing_creature(int player, int card, event_t event);

int card_drover_of_the_mighty(int player, int card, event_t event){
	/* Drover of the Mighty	|1|G
	 * Creature - Human Druid 1/1
	 * ~ gets +2/+2 as long as you control a Dinosaur.
	 * |T: Add one mana of any color. */

	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && in_play(player, card) && !is_humiliated(player, card, AL_STATIC)){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_NONE, "");
		test.subtype = SUBTYPE_DINOSAUR;
		if (check_battlefield_for_special_card(player, card, player, 0, &test)){
			event_result += 2;
		}
	}

	return card_generic_combat_1_mana_producing_creature(player, card, event);
}

	/* Emergent Growth	|3|G
	 * Sorcery
	 * Target creature gets +5/+5 until end of turn and must be blocked this turn if able. */

	/* Emperor's Vanguard	|3|G
	 * Creature - Human Scout 4/3
	 * Whenever ~ deals combat damage to a player, it explores. */

	/* Grazing Whiptail	|2|G|G
	 * Creature - Dinosaur 3/4
	 * Reach */

int card_growing_rites_of_itlimoc(int player, int card, event_t event){
	/* Growing Rites of Itlimoc	|2|G
	 * Legendary Enchantment
	 * When ~ enters the battlefield, look at the top four cards of your library. You may reveal a creature card from among them and put it into your hand.
	   Put the rest on the bottom of your library in any order.
	 * At the beginning of your end step, if you control four or more creatures, transform ~. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int to_reveal = count_deck(player);
		to_reveal = MIN(4, to_reveal);

		if (to_reveal > 0){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");
			test.create_minideck = to_reveal;
			test.no_shuffle = 1;

			int card_added = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
			if (card_added > -1)
				--to_reveal;
			if (to_reveal > 0)
				put_top_x_on_bottom(player, player, to_reveal);
		}
	}

	if( current_turn == player && eot_trigger(player, card, event) )
		if( count_permanents_by_type(player, TYPE_CREATURE) > 3)
			transform(player, card);


	return global_enchantment(player, card, event);
}
// --TRANSFORM--
int card_itlimoc_cradle_of_the_sun(int player, int card, event_t event){
	/* Itlimoc, Cradle of the Sun	""
	 * Legendary Land
	 * |T: Add |G.
	 * |T: Add |G for each creature you control. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	if( ! IS_GAA_EVENT(event) && !(event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int result = mana_producer(player, card, event);
		if( result ){
			if( ! IS_AI(player) ){
				return 1;
			}
			else{
				if( count_subtype(player, 	TYPE_CREATURE, -1) ){
					return 1;
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		int ai_choice = 0;

		if( count_subtype(player, TYPE_CREATURE, -1) > 1 ){
			ai_choice = 1;
		}
		choice = do_dialog(player, player, card, -1, -1, " Produce G\n Gaea's Cradle\n Cancel", ai_choice);

		if( choice == 0){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
			produce_mana_tapped(player, card, COLOR_GREEN, count_subtype(player, TYPE_CREATURE, -1));
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( mana_producer(player, card, EVENT_CAN_ACTIVATE) && count_subtype(player, TYPE_CREATURE, -1) > 0 )
			declare_mana_available(player, COLOR_GREEN, count_subtype(player, TYPE_CREATURE, -1));
		else if( mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available(player, COLOR_GREEN, 1);
		}
	}

	return 0;
}

	/* Ixalli's Diviner	|1|G => 0x2010e61 card_merfolk_branchwalker
	 * Creature - Human Druid 0/3
	 * When ~ enters the battlefield, it explores. */

	/* Ixalli's Keeper	|1|G
	 * Creature - Human Shaman 2/2
	 * |7|G, |T, Sacrifice ~: Target creature gets +5/+5 and gains trample until end of turn. */

	/* Jade Guardian	|3|G
	 * Creature - Merfolk Shaman 2/2
	 * Hexproof
	 * When ~ enters the battlefield, put a +1/+1 counter on target Merfolk you control. */

	/* Jungle Delver	|G => 0x200f9da card_verdant_automaton
	 * Creature - Merfolk Warrior 1/1
	 * |3|G: Put a +1/+1 counter on ~. */

	/* Kumena's Speaker	|G
	 * Creature - Merfolk Shaman 1/1
	 * ~ gets +1/+1 as long as you control another Merfolk or |Han Island. */

int card_merfolk_branchwalker(int player, int card, event_t event){
	/* Merfolk Branchwalker	|1|G
	 * Creature - Merfolk Scout 2/1
	 * When ~ enters the battlefield, it explores. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		explore(player, card, event);
	return 0;
}

	/* New Horizons	|2|G
	 * Enchantment - Aura
	 * Enchant land
	 * When ~ enters the battlefield, put a +1/+1 counter on target creature you control.
	 * Enchanted land has "|T: Add two mana of any one color." */

	/* Old-Growth Dryads	|G
	 * Creature - Dryad 3/3
	 * When ~ enters the battlefield, each opponent may search their library for a basic land card, put it onto the battlefield tapped, then shuffle their library. */

	/* Pounce	|1|G	=>innistrad.c:card_prey_upon 0x20049db
	 * Instant
	 * Target creature you control fights target creature you don't control. */

	/* Ranging Raptors	|2|G
	 * Creature - Dinosaur 2/3
	 * Enrage - Whenever ~ is dealt damage, you may search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library. */

	/* Ravenous Daggertooth	|2|G
	 * Creature - Dinosaur 3/2
	 * Enrage - Whenever ~ is dealt damage, you gain 2 life. */

int card_ripjaw_raptor(int player, int card, event_t event){
	/* Ripjaw Raptor	|2|G|G
	 * Creature - Dinosaur 4/5
	 * Enrage - Whenever ~ is dealt damage, draw a card. */

	if( !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card))
		draw_a_card(player);

	return 0;
}

	/* River Heralds' Boon	|1|G
	 * Instant
	 * Put a +1/+1 counter on target creature and a +1/+1 counter on up to one target Merfolk. */

	/* Savage Stomp	|2|G
	 * Sorcery
	 * This spell costs |2 less to cast if it targets a Dinosaur you control.
	 * Put a +1/+1 counter on target creature you control. Then that creature fights target creature you don't control. */

	/* Shapers' Sanctuary	|G
	 * Enchantment
	 * Whenever a creature you control becomes the target of a spell or ability an opponent controls, you may draw a card. */

	// Slice in Twain: reprint from Scars of Mirrodin

	/* Snapping Sailback	|4|G => 0x200b97f card_fungusaur
	 * Creature - Dinosaur 4/4
	 * Flash
	 * Enrage - Whenever ~ is dealt damage, put a +1/+1 counter on it. */

	/* Spike-Tailed Ceratops	|4|G	=>unlimited.c:card_two_headed_giant_of_foriys 0x200b263
	 * Creature - Dinosaur 4/4
	 * ~ can block an additional creature each combat. */

int card_thundering_spineback(int player, int card, event_t event){
	/* Thundering Spineback	|5|G|G
	 * Creature - Dinosaur 5/5
	 * Other Dinosaurs you control get +1/+1.
	 * |5|G: Create a 3/3 |Sgreen Dinosaur creature token with trample. */

	boost_creature_type(player, card, event, SUBTYPE_DINOSAUR, 1, 1, KEYWORD_0, BCT_CONTROLLER_ONLY);

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		generate_token_by_id(player, card, CARD_ID_DINOSAUR);
	}

	return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XG(5, 1), 0, NULL, NULL);
}

	/* Tishana's Wayfinder	|2|G => 0x2010e61 card_merfolk_branchwalker
	 * Creature - Merfolk Scout 2/2
	 * When ~ enters the battlefield, it explores. */

	/* Verdant Rebirth	|1|G
	 * Instant
	 * Until end of turn, target creature gains "When this creature dies, return it to its owner's hand."
	 * Draw a card. */

int card_verdant_suns_avatar(int player, int card, event_t event){
	/* Verdant Sun's Avatar	|5|G|G
	 * Creature - Dinosaur Avatar 5/5
	 * Whenever ~ or another creature enters the battlefield under your control, you gain life equal to that creature's toughness. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! is_humiliated(player, card, AL_TRIG) && trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
        test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		get_card_instance(trigger_cause_controller, trigger_cause)->regen_status |= KEYWORD_RECALC_TOUGHNESS|KEYWORD_RECALC_POWER;
		gain_life(player, get_toughness(trigger_cause_controller, trigger_cause));
	}

	return 0;
}

	/* Vineshaper Mystic	|2|G
	 * Creature - Merfolk Shaman 1/3
	 * When ~ enters the battlefield, put a +1/+1 counter on each of up to two target Merfolk you control. */

	/* Waker of the Wilds	|2|G|G
	 * Creature - Merfolk Shaman 3/3
	 * |X|G|G: Put X +1/+1 counters on target land you control. That land becomes a 0/0 Elemental creature with haste. It's still a land. */

int card_wildgrowth_walker(int player, int card, event_t event){
	/* Wildgrowth Walker	|1|G
	 * Creature - Elemental 1/3
	 * Whenever a creature you control explores, put a +1/+1 counter on ~ and you gain 3 life. */
	if( event == EVENT_EXPLORE && affected_card_controller == player ){
		add_1_1_counter(player, card, player, card);
		gain_life(player, 3);
	}
	return 0;
}

int card_admiral_beckett_brass(int player, int card, event_t event){
	/* Admiral Beckett Brass	|1|U|B|R
	 * Legendary Creature - Human Pirate 3/3
	 * Other Pirates you control get +1/+1.
	 * At the beginning of your end step, gain control of target nonland permanent controlled by a player who was dealt combat damage by three or more Pirates this turn. */

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS)
		boost_creature_type(player, card, event, SUBTYPE_PIRATE, 1, 1, 0, BCT_CONTROLLER_ONLY);

	card_instance_t* instance = get_card_instance(player, card);

	if( get_trap_condition(player, TRAP_PROWL_PIRATE) > 2 )
		if( event == EVENT_PHASE_CHANGED && current_phase == PHASE_CLEANUP && current_turn == player && instance->info_slot == 0 && !is_humiliated(player, card, AL_TRIG) && in_play(player, card)){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.allowed_controller = 1-current_turn;
			td.illegal_type = TYPE_LAND;
			td.allow_cancel = 0;
			if( can_target(&td)
				&& new_pick_target(&td, "TARGET_NONLAND_PERMANENT", 0, 0) ){
				gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
				instance->info_slot = 1;
			}
	}

	if(event == EVENT_PHASE_CHANGED && current_phase != PHASE_CLEANUP){
		instance->info_slot = 0;
	}

	return 0;
}

	/* Belligerent Brontodon	|5|G|W
	 * Creature - Dinosaur 4/6
	 * Each creature you control assigns combat damage equal to its toughness rather than its power. */

	/* Call to the Feast	|2|W|B
	 * Sorcery
	 * Create three 1/1 |Swhite Vampire creature tokens with lifelink. */

	/* Deadeye Plunderers	|3|U|B
	 * Creature - Human Pirate 3/3
	 * ~ gets +1/+1 for each artifact you control.
	 * |2|U|B: Create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Dire Fleet Captain	|B|R
	 * Creature - Orc Pirate 2/2
	 * Whenever ~ attacks, it gets +1/+1 until end of turn for each other attacking Pirate. */

int card_gishath_suns_avatar(int player, int card, event_t event){
	/* Gishath, Sun's Avatar	|5|R|G|W
	 * Legendary Creature - Dinosaur Avatar 7/6
	 * Vigilance, trample, haste
	 * Whenever ~ deals combat damage to a player, reveal that many cards from the top of your library.
	   Put any number of Dinosaur creature cards from among them onto the battlefield and the rest on the bottom of your library in a random order. */
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	haste(player, card, event);

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_REPORT_DAMAGE_DEALT) ){
		int amount = get_card_instance(player, card)->targets[16].player;
		if( amount == -1 )
			return 0;
		int max = MIN(count_deck(player), amount);
		if( max ){
			int gc_flag = grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_DECK);
			show_deck( 0, deck_ptr[player], max, "Cards revealed by Gishath, Sun's Avatar", 0, str_Done );
			show_deck( 1, deck_ptr[player], max, "Cards revealed by Gishath, Sun's Avatar", 0, str_Done );
			if( ! gc_flag ){
				int deck_copy[max];
				int i;
				for(i=0; i<max; i++){
					deck_copy[i] = deck_ptr[player][0];
					remove_card_from_deck(player, 0);
				}
				amount = max;
				char msg[100];
				scnprintf(msg, 100, "Select a Dinosaur creature card.");
				test_definition_t test;
				new_default_test_definition(&test, TYPE_CREATURE, msg);
				test.subtype = SUBTYPE_DINOSAUR;
				while( amount ){
						int selected = select_card_from_zone(player, player, deck_copy, amount, 0, AI_MAX_VALUE, -1, &test);
						if( selected == -1 ){
							break;
						}
						if( deck_copy[selected] != -1 ){
							int iid = deck_copy[selected];
							fake_play_card_in_zone_for_free(player, player, iid, SF_PLAYED_FROM_DECK);
						}
						for(i=selected; i<(amount-1); i++){
							deck_copy[i] = deck_copy[i+1];
						}
						amount--;
				}
				if( amount ){
					for(i=0; i<amount; i++){
						raw_put_iid_on_top_of_deck(player, deck_copy[i]);
					}
					put_top_x_on_bottom_in_random_order(player, amount);
				}
			}
		}
	}

	if(event == EVENT_PHASE_CHANGED && current_phase == PHASE_CLEANUP)
		get_card_instance(player, card)->targets[16].player = 0;

	return 0;
}

int card_hostage_taker(int player, int card, event_t event){
	/* Hostage Taker	|2|U|B
	 * Creature - Human Pirate 2/3
	 * When ~ enters the battlefield, exile another target creature or artifact until ~ leaves the battlefield.
	   You may cast that card for as long as it remains exiled, and you may spend mana as though it were mana of any type to cast that spell. */
	return_from_oblivion(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TYPE_ARTIFACT);
		td.special = TARGET_SPECIAL_NOT_ME;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "PUTREFY", 0, 0)){
			int id = get_id(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
			obliviation(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
			create_may_play_card_from_exile_effect(player, card, get_card_instance(player, card)->targets[0].player, id, MPCFE_FOR_CMC);
		}
	}
	if( event == EVENT_CAN_CAST ){	// So it works with permanents with flash
		return basic_spell(player, card, event);
	}
	return 0;
}

int card_huatli_warrior_poet(int player, int card, event_t event){
	/* Huatli, Warrior Poet	|3|R|W
	 * Legendary Planeswalker - Huatli (3)
	 * +2: You gain life equal to the greatest power among creatures you control.
	 * 0: Create a 3/3 |Sgreen Dinosaur creature token with trample.
	 * -X: ~ deals X damage divided as you choose among any number of target creatures. Creatures dealt damage this way can't block this turn. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	enum{
		CHOICE_LIFE = 1,
		CHOICE_TOKEN,
		CHOICE_DAMAGE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Gain life", 				1, 					5, 		+2,
							"Dino Token", 				1, 					10, 	0,
							"Target & Divide Damage", 	can_target(&td),	10, 	0);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DAMAGE ){
			int counters_to_remove = 0;
				counters_to_remove = count_counters(player, card, COUNTER_LOYALTY)-1;
				if( player == HUMAN ){
					counters_to_remove = choose_a_number(player, "Pay how much Loyalty ?", counters_to_remove);
				}
			if( spell_fizzled != 1 ){
				if( counters_to_remove < 1 || counters_to_remove > count_counters(player, card, COUNTER_LOYALTY) ){
					spell_fizzled = 1;
				}
				else{
					remove_counters(player, card, player, card, COUNTER_LOYALTY, counters_to_remove);
					instance->eot_toughness = counters_to_remove;
					instance->number_of_targets = 0;
					int i;
					for(i=0; i<counters_to_remove; i++){
						new_pick_target(&td, "TARGET_ANY", i, 1);
						add_state(instance->targets[i].player, instance->targets[i].card, STATE_TARGETTED);
					}
					for(i=0; i<instance->number_of_targets; i++){
						if( instance->targets[i].card != -1 ){
							remove_state(instance->targets[i].player, instance->targets[i].card, STATE_TARGETTED);
						}
					}
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_LIFE ){
			gain_life(player, get_highest_power(player ));
		}

		if( choice == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_DINOSAUR, &token);
			token.special_infos = 66;
			generate_token(&token);
		}

		if( choice == CHOICE_DAMAGE ){
			int i;
			for (i = 0; i < instance->number_of_targets; ++i)
			if (instance->targets[i].player >= 0){
				// Find any repeats of that target, so we deal the full amount of damage in one packet
				int j, dmg = 1;
				for (j = i + 1; j < instance->number_of_targets; ++j)
					if (instance->targets[j].card == instance->targets[i].card
						&& instance->targets[j].player == instance->targets[i].player
					){
						instance->targets[j].player = instance->targets[j].card = -1;	// mark so it won't be processed again
						++dmg;
					}

				if (validate_target(player, card, &td, i)){
					int dmg_inst = damage_creature(instance->targets[i].player, instance->targets[i].card, dmg, player, card);
					get_card_instance(player, dmg_inst)->targets[10].card = CARD_ID_HUATLI_WARRIOR_POET;
				  }
				else
					instance->targets[i].player = instance->targets[i].card = -1;
			}
		}
	}

	return planeswalker(player, card, event, 6);
}

	/* Marauding Looter	|2|U|R
	 * Creature - Human Pirate 4/3
	 * Raid - At the beginning of your end step, if you attacked with a creature this turn, you may draw a card. If you do, discard a card. */

int card_raging_swordtooth(int player, int card, event_t event){
	/* Raging Swordtooth	|3|R|G
	 * Creature - Dinosaur 5/5
	 * Trample
	 * When ~ enters the battlefield, it deals 1 damage to each other creature. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		new_damage_all(player, card, 2, 1, 0, &this_test);
	}

	return 0;
}

int card_regisaur_alpha(int player, int card, event_t event){
	/* Regisaur Alpha	|3|R|G
	 * Creature - Dinosaur 4/4
	 * Other Dinosaurs you control have haste.
	 * When ~ enters the battlefield, create a 3/3 |Sgreen Dinosaur creature token with trample. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DINOSAUR, &token);
		token.pow = token.tou = 3;
		token.color_forced = COLOR_TEST_GREEN;
		generate_token(&token);
	}

	if( event == EVENT_ABILITIES )
		boost_subtype(player, card, event, SUBTYPE_DINOSAUR, 0, 0, 0, SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY);

	return 0;
}

	/* Shapers of Nature	|1|G|U
	 * Creature - Merfolk Shaman 3/3
	 * |3|G: Put a +1/+1 counter on target creature.
	 * |2|U, Remove a +1/+1 counter from a creature you control: Draw a card. */

	/* Sky Terror	|R|W => 0x2009977 card_ripscale_predators
	 * Creature - Dinosaur 2/2
	 * Flying, menace */

int card_tishana_voice_of_thunder(int player, int card, event_t event){
	/* Tishana, Voice of Thunder	|5|G|U
	 * Legendary Creature - Merfolk Shaman 100/100
	 * ~'s power and toughness are each equal to the number of cards in your hand.
	 * You have no maximum hand size.
	 * When ~ enters the battlefield, draw a card for each creature you control. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		draw_cards(player, count_permanents_by_type(player, TYPE_CREATURE));

	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && player != -1)//deliberately not is_humiliated - characteristic setting effects apply before removing abilities
		set_characteristic_pt(hand_count[player]);

	if( current_turn == player && event == EVENT_MAX_HAND_SIZE && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) )
		event_result+=99;

	return 0;
}

int card_vona_butcher_of_magan(int player, int card, event_t event){
	/* Vona, Butcher of Magan	|3|W|B
	 * Legendary Creature - Vampire Knight 4/4
	 * Vigilance, lifelink
	 * |T, Pay 7 life: Destroy target nonland permanent. Activate this ability only during your turn. */

	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	lifelink(player, card, event);

	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	if( event == EVENT_RESOLVE_ACTIVATION )
		if( valid_target(&td) )
			kill_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, KILL_DESTROY );

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_IN_YOUR_TURN, MANACOST0, 7, &td, "TARGET_PERMANENT");
}

int card_vraska_relic_seeker(int player, int card, event_t event){
	/* Vraska, Relic Seeker	|4|B|G
	 * Legendary Planeswalker - Vraska (6)
	 * +2: Create a 2/2 |Sblack Pirate creature token with menace.
	 * -3: Destroy target artifact, creature, or enchantment. Create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color."
	 * -10: Target player's life total becomes 1. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 6);
	}

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_DESTROY,
		CHOICE_ULTIMATE
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT|TYPE_CREATURE|TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Pirate Token", 	1, 										5, 		+2,
							"Destroy", 			can_target(&td), 						10, 	-3,
							"Set life to 1", 		opponent_is_valid_target(player, card), 20, 	-10);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DESTROY ){
			char buffer[50];
			scnprintf(buffer, 50, "Select target artifact, creature, or enchantment");
			new_pick_target(&td, buffer, 0, 1|GS_LITERAL_PROMPT);
		}

		if( choice == CHOICE_ULTIMATE ){
			td.zone = TARGET_ZONE_PLAYERS;
			new_pick_target(&td, "TARGET_PLAYER", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_PIRATE, &token);
			token.s_key_plus = SP_KEYWORD_MENACE;
			generate_token(&token);
		}

		if( choice == CHOICE_DESTROY && validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_TREASURE, &token);
			generate_token(&token);
		}

		if( choice == CHOICE_ULTIMATE ){
			td.zone = TARGET_ZONE_PLAYERS;
			if ( validate_target(player, card, &td, 0))
				set_life_total(instance->targets[0].player , 1);
		}
	}

	return planeswalker(player, card, event, 6);
}

// Cobbled Wings: reprint from Innistrad
void return_to_bf_transformed_impl(int player, int card);
static int transform_at_end_of_combat(int player, int card, event_t event){
	if (end_of_combat_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		card_instance_t* instance = get_card_instance(player, card);
		 if( in_play(instance->damage_target_player, instance->damage_target_card) && ! check_state(instance->damage_target_player, instance->damage_target_card, STATE_OUBLIETTED) ){
			blink_effect_controller(instance->damage_target_player, instance->damage_target_card, &return_to_bf_transformed_impl);
		 }
		kill_card(player, card, KILL_EXILE);
	}

  return 0;
}
int card_conquerors_galleon(int player, int card, event_t event){
	/* Conqueror's Galleon	|4
	 * Artifact - Vehicle 2/10
	 * When ~ attacks, exile it at end of combat, then return it to the battlefield transformed under your control.
	 * Crew 4 */
	double_faced_card(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		alternate_legacy_text(2, player, create_targetted_legacy_effect(player, card, transform_at_end_of_combat, player, card));
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		return alternate_legacy_text(1, player, turn_into_creature(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 1, 0, 0));
	}

	return vehicle(player, card, event, 4);
}
//--TRANSFORM--
int card_conquerors_foothold(int player, int card, event_t event){
	/* Conqueror's Foothold	""
	 * Land
	 * |T: Add |C.
	 * |2, |T: Draw a card, then discard a card.
	 * |4, |T: Draw a card.
	 * |6, |T: Return target card from your graveyard to your hand. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card.");


	enum{
		CHOICE_MANA = 1,
		CHOICE_DRAW_DISCARD,
		CHOICE_DRAW,
		CHOICE_REGROW,
	};

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int choice = CHOICE_MANA;
		if( ! paying_mana() ){
			int abil_draw_discard = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
			int abil_draw = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL);
			int abil_regrow = generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(7), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Produce mana", 1, 5,
							"Draw & discard", abil_draw_discard, 1,
							"Draw", abil_draw, 3,
							"Regrowth", abil_regrow, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		instance->info_slot = choice;
		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		else{
			add_state(player, card, STATE_TAPPED);
			if( choice == CHOICE_DRAW_DISCARD ){
				generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
				if( spell_fizzled == 1 ){
					remove_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_DRAW ){
				generic_activated_ability(player, card, event, 0, MANACOST_X(4), 0, NULL, NULL);
				if( spell_fizzled == 1 ){
					remove_state(player, card, STATE_TAPPED);
				}
			}
			if( choice == CHOICE_REGROW ){
				generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_X(6), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
				if( spell_fizzled == 1 ){
					remove_state(player, card, STATE_TAPPED);
				}
			}
			tapped_for_mana_color = -1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DRAW_DISCARD ){
			draw_a_card(player);
			discard(player, 0, player);
		}
		if( instance->info_slot == CHOICE_DRAW ){
			draw_a_card(player);
		}
		if( instance->info_slot == CHOICE_REGROW ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

int card_dowsing_dagger(int player, int card, event_t event){
	/* Dowsing Dagger	|2
	 * Artifact - Equipment
	 * When ~ enters the battlefield, target opponent creates two 0/2 |Sgreen Plant creature tokens with defender.
	 * Equipped creature gets +2/+1.
	 * Whenever equipped creature deals combat damage to a player, you may transform ~.
	 * Equip |2 */
	double_faced_card(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_opponent(player, card);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_PLANT, &token);
		token.qty = 2;
		token.tou = 2;
		token.t_player = get_card_instance(player, card)->targets[0].player;
		token.key_plus = KEYWORD_DEFENDER;
		generate_token(&token);
	}
	if( equipped_creature_deals_damage(player, card, event, DDBM_TRIGGER_OPTIONAL | DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE) ){
		unattach(player, card);
		transform(player, card);
	}

	return vanilla_equipment(player, card, event, 2, 2, 1, 0, 0);
}
//--TRANSFORM--
int card_lost_vale(int player, int card, event_t event){
	/* Lost Vale	""
	 * Land
	 * |T: Add three mana of any one color. */
	double_faced_card(player, card, event);

	if( ! IS_GAA_EVENT(event) && !(event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int result = mana_producer(player, card, event);
		if( result ){
			if( ! IS_AI(player) ){
				return 1;
			}
			else{
				if( life[player] > 0 ){
					return 1;
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( mana_colors_added[player] ){
			int choice = do_dialog(player, player, card, -1, -1, " Basic land ability\n Multiple Mana ability\n Cancel", 1);
			if(choice == 0){
				produce_mana_tapped_all_one_color(player, card, mana_colors_added[player], 1);
				return 0;
			}
			else if( choice == 2){
				cancel = 1;
				return 0;
			}
		}
		produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 3);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available_hex(player, COLOR_TEST_ANY_COLORED, 3);
			if( life[player] < 1 && mana_colors_added[player] )
				declare_mana_available_maybe_hex(player, mana_colors_added[player], 1);
		}
	}

	return 0;
}

int card_dusk_legion_dreadnought(int player, int card, event_t event){
	/* Dusk Legion Dreadnought	|5
	 * Artifact - Vehicle 4/6
	 * Vigilance
	 * Crew 2 */

	vigilance(player, card, event);
	return vehicle(player, card, event, 2);
}

	/* Elaborate Firecannon	|2
	 * Artifact
	 * ~ doesn't untap during your untap step.
	 * |4, |T: ~ deals 2 damage to any target.
	 * At the beginning of your upkeep, you may discard a card. If you do, untap ~. */

	/* Fell Flagship	|3
	 * Artifact - Vehicle 3/3
	 * Pirates you control get +1/+0.
	 * Whenever ~ deals combat damage to a player, that player discards a card.
	 * Crew 3 */

	/* Gilded Sentinel	|4	0x401000
	 * Artifact Creature - Golem 3/3 */

	/* Hierophant's Chalice	|3
	 * Artifact
	 * When ~ enters the battlefield, target opponent loses 1 life and you gain 1 life.
	 * |T: Add |C. */

	/* Pillar of Origins	|2
	 * Artifact
	 * As ~ enters the battlefield, choose a creature type.
	 * |T: Add one mana of any color. Spend this mana only to cast a creature spell of the chosen type. */

int card_pirates_cutlass(int player, int card, event_t event){
	/* Pirate's Cutlass	|3
	 * Artifact - Equipment
	 * When ~ enters the battlefield, attach it to target Pirate you control.
	 * Equipped creature gets +2/+1.
	 * Equip |2 */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_subtype = SUBTYPE_PIRATE;
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* inst = get_card_instance(player, card);
		if (can_target(&td) && new_pick_target(&td, "Select target Pirate you control.", 0, GS_LITERAL_PROMPT)){
			equip_target_creature(player, card, inst->targets[0].player, inst->targets[0].card);
		}
		inst->number_of_targets = 0;
	}

	return vanilla_equipment(player, card, event, 2, 2,1, KEYWORD_0, SP_KEYWORD_0);
}

static int primal_wellspring_legacy(int player, int card, event_t event){

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAST_SPELL &&
		!played_for_free(affected_card_controller, affected_card) && !is_token(affected_card_controller, affected_card) && !check_special_flags(affected_card_controller, affected_card, SF_NOT_CAST) &&
		affected_card_controller == player &&
		is_what(affected_card_controller, affected_card, TYPE_SPELL) &&
		mana_paid[instance->targets[6].player] > 0
	){
		copy_spell(player, get_id(affected_card_controller, affected_card));
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_STATIC_EFFECTS && stack_size == 0)
		if( mana_pool[player][instance->targets[6].player] < 1 )
			kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_primal_amulet(int player, int card, event_t event){
	/* Primal Amulet	|4
	 * Artifact
	 * Instant and sorcery spells you cast cost |1 less to cast.
	 * Whenever you cast an instant or sorcery spell, put a charge counter on ~.
	   Then if there are four or more charge counters on it, you may remove those counters and transform it. */
	double_faced_card(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_SPELL) ){
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		add_counters(player, card, player, card, COUNTER_CHARGE, 1);
		if( count_counters(player, card, COUNTER_CHARGE) > 3 ){
			remove_all_counters(player, card, player, card, COUNTER_CHARGE);
			transform(player, card);
		}
	}

	return 0;
}
//--TRANSFORM--
int card_primal_wellspring(int player, int card, event_t event){
	/* Primal Wellspring	""
	 * Land
	 * |T: Add one mana of any color. When that mana is spent to cast an instant or sorcery spell, copy that spell and you may choose new targets for the copy. */
	double_faced_card(player, card, event);

	if( event == EVENT_ACTIVATE ){
		mana_producer(player, card, event);
		int leg = create_legacy_effect(player, card, &primal_wellspring_legacy);
		get_card_instance(player, leg)->targets[6].player = tapped_for_mana_color;
		add_status(player, leg, STATUS_INVISIBLE_FX);
		return 0;
	}

	return mana_producer(player, card, event);
}

	/* Prying Blade	|1
	 * Artifact - Equipment
	 * Equipped creature gets +1/+0.
	 * Whenever equipped creature deals combat damage to a player, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color."
	 * Equip |2 */

	/* Sentinel Totem	|1
	 * Artifact
	 * When ~ enters the battlefield, scry 1.
	 * |T, Exile ~: Exile all cards from all graveyards. */

	/* Shadowed Caravel	|2
	 * Artifact - Vehicle 2/2
	 * Whenever a creature you control explores, put a +1/+1 counter on ~.
	 * Crew 2 */

	/* Sleek Schooner	|3	=>kaladesh.c:card_sky_stiff	0x200f4c1
	 * Artifact - Vehicle 4/3
	 * Crew 1 */

int card_sorcerous_spyglass(int player, int card, event_t event){
	/* Sorcerous Spyglass	|2
	 * Artifact
	 * As ~ enters the battlefield, look at an opponent's hand, then choose any card name.
	 * Activated abilities of sources with the chosen name can't be activated unless they're mana abilities. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		reveal_target_player_hand(1-player);

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card.");
		int csvid = new_card_from_list(player, 3, &test);

		get_card_instance(player, card)->info_slot = csvid;
		activated_abilities_disabler_enters_bf(player, card, ACT_DISABLE_NONMANA_ACTIVATED_ABILITIES);
	}

	return activated_abilities_disabler(player, card, event, ACT_DISABLE_NONMANA_ACTIVATED_ABILITIES);
}

int card_thaumatic_compass(int player, int card, event_t event){
	/* Thaumatic Compass	|2
	 * Artifact
	 * |3, |T: Search your library for a basic land card, reveal it, put it into your hand, then shuffle your library.
	 * At the beginning of your end step, if you control seven or more lands, transform ~. */

	double_faced_card(player, card, event);

	if( current_turn == player && eot_trigger(player, card, event) && count_permanents_by_type(player, TYPE_LAND) > 6){
		if( event == EVENT_TRIGGER )
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if( event == EVENT_RESOLVE_TRIGGER )
			transform(player, card);
	}
	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		tutor_basic_land(player, 0, 0);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), 0, NULL, NULL);
}
//--TRANSFORM--
int card_spires_of_orazca(int player, int card, event_t event){
	/* Spires of Orazca	""
	 * Land
	 * |T: Add |C.
	 * |T: Untap target attacking creature an opponent controls and remove it from combat. */

	double_faced_card(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_ATTACKING;
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_MANA = 1,
		CHOICE_ITH
	};

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL))
		{
			choice = CHOICE_ITH;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_ITH && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Remove a creature from combat", can_target(&td), 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_ITH ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ATTACKING_CREATURE");
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_ITH ){
			if( validate_target(player, card, &td, 0) ){
				untap_card(instance->targets[0].player, instance->targets[0].card);
				remove_state(instance->targets[0].player, instance->targets[0].card, STATE_ATTACKING); //deliberately not removing STATE_ATTACKED - the creature still counts for things like Raid mechaninc
			}
		}
	}

	return 0;
}

int card_treasure_map(int player, int card, event_t event){
	/* Treasure Map	|2
	 * Artifact
	 * |1, |T: Scry 1. Put a landmark counter on ~. Then if there are three or more landmark counters on it, remove those counters, transform ~, and create three colorless Treasure artifact tokens with "|T, Sacrifice this artifact: Add one mana of any color." */
	double_faced_card(player, card, event);
	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		scry(player, 1);
		add_counter(player, card, player, card, COUNTER_LANDMARK);
		if( count_counters(player, card, COUNTER_LANDMARK) >= 3 ){
			remove_all_counters(player, card, player, card, COUNTER_LANDMARK);
			generate_tokens_by_id(player, card, CARD_ID_TREASURE, 3);
			transform(get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card);
		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
}
//--TRANSFORM--
int card_treasure_cove(int player, int card, event_t event){
	/* Treasure Cove	""
	 * Land
	 * |T: Add |C.
	 * |T, Sacrifice a Treasure: Draw a card. */
	double_faced_card(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Treasure to sacrifice.");
	test.id = CARD_ID_TREASURE;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		instance->number_of_targets = 0;
		instance->info_slot = 0;
		if( ! paying_mana() &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, 0) )
		{
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Sac a Treasure\n Cancel", 1);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, 0);
			instance->info_slot = choice;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			draw_a_card(player);
		}
	}

	return 0;
}

int card_vanquishers_banner(int player, int card, event_t event){
	/* Vanquisher's Banner	|5
	 * Artifact
	 * As ~ enters the battlefield, choose a creature type.
	 * Creatures you control of the chosen type get +1/+1.
	 * Whenever you cast a creature spell of the chosen type, draw a card. */

	if( event == EVENT_RESOLVE_SPELL ){
		if( player == AI ){
			state_untargettable(player, card, 1);
		}
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
		if( player == AI ){
			state_untargettable(player, card, 0);
		}
	}

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS )
		boost_creature_type(player, card, event, get_card_instance(player, card)->info_slot, 1, 1, 0, BCT_CONTROLLER_ONLY);


	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && reason_for_trigger_controller == player && trigger_cause_controller == player &&
		has_subtype(trigger_cause_controller, trigger_cause, get_card_instance(player, card)->info_slot) && is_what(trigger_cause_controller, trigger_cause, TYPE_CREATURE)
	){
		if( event == EVENT_TRIGGER )
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if( event == EVENT_RESOLVE_TRIGGER )
			draw_a_card(player);
	}

	return 0;
}

// Dragonskull Summit: reprint from Magic 2010

// Drowned Catacomb: reprint from Magic 2010

int card_field_of_ruin(int player, int card, event_t event){
	/* Field of Ruin	""
	 * Land
	 * |T: Add |C.
	 * |2, |T, Sacrifice ~: Destroy target nonbasic land an opponent controls.
	   Each player searches their library for a basic land card, puts it onto the battlefield, then shuffles their library. */

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( player == AI ){
		td.required_subtype = SUBTYPE_BASIC;
		td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		instance->number_of_targets = 0;
		instance->info_slot = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_X(3), 0,
									&td, NULL) )
		{
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Kill a land\n Cancel", 1);
		}
		if( choice == 0 ){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
				add_state(player, card, STATE_TAPPED);
				if( charge_mana_for_activated_ability(player, card, MANACOST_X(2)) &&
					new_pick_target(&td, "TARGET_LAND", 0, 1)
				  ){
					instance->info_slot = 1;
					kill_card(player, card, KILL_SACRIFICE);
				}
				else{
					untap_card_no_event(player, card);
					spell_fizzled = 1;
				}
				tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			if( validate_target(player, card, &td, 0) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				int will_tutor = 1;

				APNAP(p, {
							if( p == HUMAN )
								will_tutor = 1-do_dialog(p, player, card, -1, -1, " Tutor a basic land\n Pass", 0);
							if( will_tutor )
								tutor_basic_land(p, 1, 0);
				};);
			}
		}
	}

	return 0;
}

// Glacial Fortress: reprint from Magic 2010

// Rootbound Crag: reprint from Magic 2010

// Sunpetal Grove: reprint from Magic 2010

	/* Unclaimed Territory	""
	 * Land
	 * As ~ enters the battlefield, choose a creature type.
	 * |T: Add |C.
	 * |T: Add one mana of any color. Spend this mana only to cast a creature spell of the chosen type. */

	// Unknown Shores: reprint from Theros
	//---
	/* Jace, Ingenious Mind-Mage	|4|U|U
	 * Legendary Planeswalker - Jace (5)
	 * +1: Draw a card.
	 * +1: Untap all creatures you control.
	 * -9: Gain control of up to three target creatures. */

	/* Castaway's Despair	|3|U	=>innistrad.c:card_claustrophobia 0x200485f
	 * Enchantment - Aura
	 * Enchant creature
	 * When ~ enters the battlefield, tap enchanted creature.
	 * Enchanted creature doesn't untap during its controller's untap step. */

	/* Grasping Current	|4|U
	 * Sorcery
	 * Return up to two target creatures to their owner's hand.
	 * Search your library and/or graveyard for a card named Jace, Ingenious Mind-Mage, reveal it, and put it into your hand. If you searched your library this way, shuffle it. */

	/* Jace's Sentinel	|1|U
	 * Creature - Merfolk Warrior 1/3
	 * As long as you control a Jace planeswalker, ~ gets +1/+0 and can't be blocked. */

	// Woodland Stream: reprint from Shadows over Innistrad

	/* Huatli, Dinosaur Knight	|4|R|W
	 * Legendary Planeswalker - Huatli (4)
	 * +2: Put two +1/+1 counters on up to one target Dinosaur you control.
	 * -3: Target Dinosaur you control deals damage equal to its power to target creature you don't control.
	 * -7: Dinosaurs you control get +4/+4 until end of turn. */

	/* Huatli's Snubhorn	|1|W	=>unlimited.c:card_serra_angel 0x200c122
	 * Creature - Dinosaur 2/2
	 * Vigilance */

	/* Huatli's Spurring	|R
	 * Instant
	 * Target creature gets +2/+0 until end of turn. If you control a Huatli planeswalker, that creature gets +4/+0 until end of turn instead. */

	/* Sun-Blessed Mount	|3|R|W
	 * Creature - Dinosaur 4/4
	 * When ~ enters the battlefield, you may search your library and/or graveyard for a card named Huatli, Dinosaur Knight, reveal it, then put it into your hand. If you searched your library this way, shuffle it. */

	// Stone Quarry: reprint from Shadows over Innistrad
