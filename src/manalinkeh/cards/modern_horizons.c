#include "manalink.h"
	/* CARD_ID_ABOMINABLE_TREEFOLK	20058
	Abominable Treefolk	|2|G|U
	Snow Creature - Treefolk 100/100
	Trample
	~'s power and toughness are each equal to the number of snow permanents you control.
	When ~ enters the battlefield, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step.
	*/

	/* CARD_ID_ALPINE_GUIDE	20059
	Alpine Guide	|2|R
	Snow Creature - Human Scout 3/3
	When ~ enters the battlefield, you may search your library for |Ha Mountain card, put that card onto the battlefield tapped, then shuffle your library.
	~ attacks each combat if able.
	When ~ leaves the battlefield, sacrifice |Ha Mountain.
	*/

	/* CARD_ID_AMORPHOUS_AXE	20060
	Amorphous Axe	|2
	Artifact - Equipment
	Equipped creature gets +3/+0 and is every creature type.
	Equip |3
	*/

	/* CARD_ID_ANSWERED_PRAYERS	20061
	Answered Prayers	|1|W|W
	Enchantment
	Whenever a creature enters the battlefield under your control, you gain 1 life. If ~ isn't a creature, it becomes a 3/3 Angel creature with flying in addition to its other types until end of turn.
	*/

int card_archmages_charm(int player, int card, event_t event){
	/*
	CARD_ID_ARCHMAGES_CHARM	20062
	Archmage's Charm	|U|U|U
	Instant
	Choose one -
	* Counter target spell.
	* Target player draws two cards.
	* Gain control of target nonland permanent with converted mana cost 1 or less.
	*/
	if (event == EVENT_CAN_COUNTER && has_mana(player, COLOR_BLUE, 3)){
		ai_modifier += 24;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card);

	target_definition_t td2;
	default_target_definition(player, card, &td2, 0);
	td2.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_PERMANENT);
	td3.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
	td3.extra = 1;
	td3.illegal_type = TYPE_LAND;


	enum{
		CHOICE_COUNTER = 1,
		CHOICE_DRAW,
		CHOICE_STEAL
	};

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, NULL, 0) ){
			return 99;
		}
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) ){
			return 1;
		}
		return generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int abils[4] = {0, counterspell(player, card, EVENT_CAN_CAST, NULL, 0), can_target(&td2), can_target(&td3)};
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Counter a spell", abils[1], 1000000,
								"Draw", abils[2], 10,
								"Steal a permanent", abils[3], 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( instance->info_slot == CHOICE_COUNTER ){
			return counterspell(player, card, event, NULL, 0);
		}
		if( instance->info_slot == CHOICE_DRAW ){
			return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "TARGET_PLAYER", 1, NULL);
		}
		if( instance->info_slot == CHOICE_STEAL ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td3, "Select target nonland permanent with CMC 1 or less.", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_COUNTER ){
			return counterspell(player, card, event, NULL, 0);
		}
		if( instance->info_slot == CHOICE_DRAW && valid_target(&td2) ){
			draw_cards(instance->targets[0].player, 2);
		}
		if( instance->info_slot == CHOICE_STEAL && valid_target(&td3) ){
			gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_viridian_acolyte(int player, int card, event_t event);
int card_arcums_astrolabe(int player, int card, event_t event){
	/*
	CARD_ID_ARCUMS_ASTROLABE	20063
	Arcum's Astrolabe	|I
	Snow Artifact
	(|I can be paid with one mana from a snow permanent.)
	When ~ enters the battlefield, draw a card.
	|1, |T: Add one mana of any color.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_MODIFY_COST ){
		int c1 = get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, 0);
		if (can_sorcery_be_played(player, event) && has_snow_mana(player, 1, c1)){
			null_casting_cost(player, card);
		}
		else{
			infinite_casting_cost();
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( played_for_free(player, card) || is_token(player, card) ){
			return 1;
		}
		int c1 = get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, 0);
		if( ! charge_snow_mana(player, card, 1, c1) ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_ETB_ABILITY)
		draw_a_card(player);

	return card_viridian_acolyte(player, card, event);
}

int card_aria_of_flame(int player, int card, event_t event){
	/* CARD_ID_ARIA_OF_FLAME	20064
	Aria of Flame	|2|R
	Enchantment
	When ~ enters the battlefield, each opponent gains 10 life.
	Whenever you cast an instant or sorcery spell, put a verse counter on ~, then it deals damage equal to the number of verse counters on it to target player or planeswalker.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		gain_life(1-player, 10);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		add_counter(player, card, player, card, COUNTER_VERSE);
		
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER", 0, 0) )
			damage_target0(player, card, count_counters(player, card, COUNTER_VERSE));
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

int card_astral_drift(int player, int card, event_t event){
	/* CARD_ID_ASTRAL_DRIFT	20065
	Astral Drift	|2|W
	Enchantment
	Whenever you cycle ~ or cycle another card while ~ is on the battlefield, you may exile target creature. If you do, return that card to the battlefield under its owner's control at the beginning of the next end step.
	Cycling |2|W (|2|W, Discard this card: Draw a card.)
	*/
	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XW(2, 1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && !spell_fizzled && (!(player_bits[player] & PB_GY_ABILITIES_DISABLED) || affected_card != card) ){
		draw_cards(player, 1);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allow_cancel = 0;
		td.preferred_controller = 1-player;

		int ai_choice = 0;

		if( player == AI ){
			td.allowed_controller = 1-player;
			if( ! can_target(&td) ){
				ai_choice = 1;
			}
			td.allowed_controller = 2;
		}

		if( can_target(&td) ){
			int choice = do_dialog(player, player, card, -1, -1, " Activate Astral Drift\n Pass", ai_choice);
			if( choice == 0 ){
				if( pick_target(&td, "TARGET_CREATURE") ){
					card_instance_t *instance = get_card_instance(player, card);
					instance->number_of_targets = 1;
					remove_until_eot(player, card, instance->targets[0].player, instance->targets[0].card);
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_ayulas_influence(int player, int card, event_t event){
	/* CARD_ID_AYULAS_INFLUENCE	20066
	Ayula's Influence	|G|G|G
	Enchantment
	Discard a land card: Create a 2/2 |Sgreen Bear creature token.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to discard.");
	this_test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL) ){
			return check_battlefield_for_special_card(player, card, player, 0, &this_test);
		}
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			instance->number_of_targets = 0;
			if( new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test) == -1 ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_token_by_id(player, card, CARD_ID_BEAR);
	}

	return 0;
}

int card_ayula_queen_among_bears(int player, int card, event_t event){
	/*
	CARD_ID_AYULA_QUEEN_AMONG_BEARS	20067
	Ayula, Queen Among Bears	|1|G
	Legendary Creature - Bear 2/2
	Whenever another Bear enters the battlefield under your control, choose one -
	* Put two +1/+1 counters on target Bear.
	* Target Bear you control fights target creature you don't control.
	*/
	check_legend_rule(player, card, event);

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card))
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "");
		test.subtype = SUBTYPE_BEAR;
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t* instance = get_card_instance(player, card);
		target_definition_t tdb;
		default_target_definition(player, card, &tdb, TYPE_CREATURE);
		tdb.required_subtype = SUBTYPE_BEAR;
		tdb.preferred_controller = player;

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.allow_cancel = 0;

		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.allowed_controller = 1-player;
		td1.preferred_controller = 1-player;
		td1.allow_cancel = 0;

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_AUTOCHOOSE_IF_1,
								"Counters", can_target(&tdb), 5,
								"Fight", can_target(&td) && can_target(&td1), 5);
		if( choice == 1 ){
			instance->number_of_targets = 0;
			new_pick_target(&tdb, "Select target bear", 0, GS_LITERAL_PROMPT);
			add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
		}
		if( choice == 2 ){
			instance->number_of_targets = 0;
			if( new_pick_target(&td, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
				new_pick_target(&td1, "Select target creature opponent controls.", 1, 1 | GS_LITERAL_PROMPT);
			}
			fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		}
	}

	return 0;
}

int card_azra_smokeshaper(int player, int card, event_t event){
	/* CARD_ID_AZRA_SMOKESHAPER	20068
	Azra Smokeshaper	|3|B
	Creature - Azra Ninja 3/3
	Ninjutsu |1|B (|1|B, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	When ~ enters the battlefield, target creature you control gains indestructible until end of turn.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "ASHNODS_BATTLEGEAR", 0, 0) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
		}
		instance->number_of_targets = 0;
	}
	return ninjutsu(player, card, event, MANACOST_XB(1, 1), CARD_ID_AZRA_SMOKESHAPER);
}

	/* CARD_ID_BAZAAR_TRADEMAGE	20069
	Bazaar Trademage	|2|U
	Creature - Human Wizard 3/4
	Flying
	When ~ enters the battlefield, draw two cards, then discard three cards.
	*/

	/* CARD_ID_BELLOWING_ELK	20070
	Bellowing Elk	|3|G
	Creature - Elk 4/2
	As long as you had another creature enter the battlefield under your control this turn, ~ has trample and indestructible.
	*/

	/* CARD_ID_BIRTHING_BOUGHS	20071
	Birthing Boughs	|3
	Artifact
	|4, |T: Create a 2/2 colorless Shapeshifter creature token with changeling. (It has every creature type.)
	*/

static int bladeback_sliver_shared_ability(int player, int card, event_t event){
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

		if( is_humiliated(p, c, AL_NM_NL_ACT) || hand_count[player] > 0 ){
			return 0;
		}


		if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

		target_definition_t td2;
		default_target_definition(player, card, &td2, TARGET_TYPE_PLANESWALKER);
		td2.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td2.allow_cancel = 0;

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( would_validate_arbitrary_target(&td2, instance->targets[2].player, instance->targets[2].card) ){
				damage_creature(instance->targets[2].player, instance->targets[2].card, 1, instance->targets[0].player, instance->targets[0].card);
			}
		}

		return shared_sliver_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td2, "TARGET_ANY");
	}

	return 0;
}
int card_bladeback_sliver(int player, int card, event_t event){
	/*
	CARD_ID_BLADEBACK_SLIVER	20072
	Bladeback Sliver	|1|R
	Creature - Sliver 2/2
	Hellbent - As long as you have no cards in hand, Sliver creatures you control have "|T: This creature deals 1 damage to target player or planeswalker."
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &bladeback_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
	}

	return slivercycling(player, card, event);
}

	/* CARD_ID_BLIZZARD_STRIX	20073
	Blizzard Strix	|4|U
	Snow Creature - Bird 3/2
	Flash
	Flying
	When ~ enters the battlefield, if you control another snow permanent, exile target permanent other than ~. Return that card to the battlefield under its owner's control at the beginning of the next end step.
	*/

	/* CARD_ID_BOGARDAN_DRAGONHEART	20074
	Bogardan Dragonheart	|2|R
	Creature - Human Shaman 2/2
	Sacrifice another creature: Until end of turn, ~ becomes a Dragon with base power and toughness 4/4, flying, and haste.
	*/

int card_cabal_therapist(int player, int card, event_t event){
	/*
	CARD_ID_CABAL_THERAPIST	20075
	Cabal Therapist	|B
	Creature - Horror 1/1
	Menace
	At the beginning of your precombat main phase, you may sacrifice a creature. When you do, choose a nonland card name, then target player reveals their hand and discards all cards with that name.
	*/
	menace(player, card, event);
	if( event == EVENT_PHASE_CHANGED && current_turn == player && current_phase == PHASE_MAIN1 && get_card_instance(player, card)->info_slot != 0 && can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->info_slot = 0;
		instance->token_status |= STATUS_RED_BORDER;
		test_definition_t test_sac;
		new_default_test_definition(&test_sac, TYPE_CREATURE, "Select a creature to sacrifice.");
		if( !new_sacrifice(player, card, player, 0, &test_sac) ){
			instance->token_status &= ~STATUS_RED_BORDER;
			return 0;
		}
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		new_pick_target(&td, "TARGET_PLAYER", 0, 1);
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
		instance->token_status &= ~STATUS_RED_BORDER;
	}
	if( event == EVENT_PHASE_CHANGED && !(current_phase == PHASE_MAIN1 && current_turn == player) )
		get_card_instance(player, card)->info_slot = 66;
	return 0;
}

	/* CARD_ID_CAVE_OF_TEMPTATION	20076
	Cave of Temptation	""
	Land
	|T: Add |C.
	|1, |T: Add one mana of any color.
	|4, |T, Sacrifice ~: Put two +1/+1 counters on target creature. Activate this ability only any time you could cast a sorcery.
	*/

	/* CARD_ID_CHANGELING_OUTCAST	20077 -> Tormented Soul 0x200409e
	Changeling Outcast	|B
	Creature - Shapeshifter 1/1
	Changeling (This card is every creature type.)
	~ can't block and can't be blocked.
	*/

	/* CARD_ID_CHILLERPILLAR	20078
	Chillerpillar	|3|U
	Snow Creature - Insect 3/3
	|4|I|I: Monstrosity 2. (If this creature isn't monstrous, put two +1/+1 counters on it and it becomes monstrous. |I can be paid with one mana from a snow permanent.)
	As long as ~ is monstrous, it has flying.
	*/

int card_cleaving_sliver(int player, int card, event_t event){
	/*
	CARD_ID_CLEAVING_SLIVER	20079
	Cleaving Sliver	|3|R
	Creature - Sliver 2/2
	Sliver creatures you control get +2/+0.
	*/
	boost_creature_type(player, card, event, SUBTYPE_SLIVER, 2, 0, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_cloudshredder_sliver(int player, int card, event_t event){
	/*
	CARD_ID_CLOUDSHREDDER_SLIVER	20080
	Cloudshredder Sliver	|R|W
	Creature - Sliver 1/1
	Sliver creatures you control have flying and haste.
	*/
	boost_subtype(player, card, event, SUBTYPE_SLIVER, 0, 0, KEYWORD_FLYING, SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

	/* CARD_ID_COLLECTED_CONJURING	20081
	Collected Conjuring	|2|U|R
	Sorcery
	Exile the top six cards of your library. You may cast up to two sorcery cards with converted mana cost 3 or less from among them without paying their mana costs. Put the exiled cards not cast this way on the bottom of your library in a random order.
	*/

	/* CARD_ID_COLLECTOR_OUPHE	20082
	Collector Ouphe	|1|G
	Creature - Ouphe 2/2
	Activated abilities of artifacts can't be activated.
	*/

	/* CARD_ID_CONIFER_WURM	20083
	Conifer Wurm	|4|G
	Snow Creature - Wurm 4/4
	Trample
	|3|G: ~ gets +X/+X until end of turn, where X is the number of snow permanents you control.
	*/

	/* CARD_ID_CORDIAL_VAMPIRE	20084
	Cordial Vampire	|B|B
	Creature - Vampire 1/1
	Whenever ~ or another creature dies, put a +1/+1 counter on each Vampire you control.
	*/

	/* CARD_ID_CRASHING_FOOTFALLS	20085
	Crashing Footfalls	""
	Sorcery
	Suspend 4-|G (Rather than cast this card from your hand, pay |G and exile it with four time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
	Create two 4/4 |Sgreen Rhino creature tokens with trample.
	*/

	/* CARD_ID_CUNNING_EVASION	20086
	Cunning Evasion	|1|U
	Enchantment
	Whenever a creature you control becomes blocked, you may return it to its owner's hand.
	*/

	/* CARD_ID_DEAD_OF_WINTER	20087
	Dead of Winter	|2|B
	Sorcery
	All nonsnow creatures get -X/-X until end of turn, where X is the number of snow permanents you control.
	*/

	/* CARD_ID_DEEP_FOREST_HERMIT	20088
	Deep Forest Hermit	|3|G|G
	Creature - Elf Druid 1/1
	Vanishing 3 (This creature enters the battlefield with three time counters on it. At the beginning of your upkeep, remove a time counter from it. When the last is removed, sacrifice it.)
	When ~ enters the battlefield, create four 1/1 |Sgreen Squirrel creature tokens.
	Squirrels you control get +1/+1.
	*/

int card_defile(int player, int card, event_t event){
	/*
	CARD_ID_DEFILE	20089
	Defile	|B
	Instant
	Target creature gets -1/-1 until end of turn for each |H2Swamp you control.
	*/
	int pt = count_subtype(player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_SWAMP));
	return vanilla_instant_pump(player, card, event, ANYBODY, player, -pt, -pt, 0, 0);
}

int card_dregscape_sliver(int player, int card, event_t event){
	/* CARD_ID_DREGSCAPE_SLIVER	20090
	Dregscape Sliver	|1|B
	Creature - Sliver 2/2
	Each Sliver creature card in your graveyard has unearth |2.
	Unearth |2 (|2: Return this card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of the next end step or if it would leave the battlefield. Unearth only as a sorcery.)
	*/
	if( IS_CASTING_FROM_GRAVE(event) )
		return unearth(player, event, MANACOST_X(2));

	if( event == EVENT_CAN_ACTIVATE ){
		if( has_mana_multi(player, MANACOST_X(2)) && any_in_graveyard_by_subtype(player, SUBTYPE_SLIVER) &&
			can_sorcery_be_played(player, event)
		  ){
		   return 1;
		}
	}

	if( event == EVENT_ACTIVATE){
		charge_mana_multi(player, MANACOST_X(2));
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a Sliver to unearth.");
		this_test.subtype = SUBTYPE_SLIVER;

		int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 1, AI_MAX_CMC, -1, &this_test);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_UNEARTH);
		}
	}

	return slivercycling(player, card, event);
}

int card_echo_of_eons(int player, int card, event_t event){
	/*
	CARD_ID_ECHO_OF_EONS	20091
	Echo of Eons	|4|U|U
	Sorcery
	Each player shuffles their hand and graveyard into their library, then draws seven cards.
	Flashback |2|U (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/
	if( IS_GAB_EVENT(event) )
		return do_flashback(player, card, event, MANACOST_XU(2, 1));

	if( !IS_GS_EVENT(player, card, event ) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		if( get_flashback(player, card) ){
			resolve_timetwister(player, card, event);
			kill_card(player, card, KILL_EXILE);
		}
		else{
			resolve_timetwister(player, card, event);
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return basic_spell(player, card, event);
}

int undying_legacy(int player, int card, event_t event){
	// draw_fullcard_special_effect_card checks for this by address

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( event == EVENT_GRAVEYARD_FROM_PLAY && affect_me(p, c) && ! is_token(p, c) && count_counters(p, c, COUNTER_P1_P1) < 1 && !check_for_death_trigger_removal(p, c) ){
			if( is_this_dying(p, c) ){
				instance->targets[0].player = get_owner(p, c);
				instance->targets[0].card = get_original_internal_card_id(p, c);
				instance->targets[11].player = 1;
				instance->damage_target_player = instance->damage_target_card = -1;
			}
		}
	}

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t *instance = get_card_instance(player, card);
		int owner = instance->targets[0].player;
		int iid = instance->targets[0].card;
		seek_grave_for_id_to_reanimate(owner, -1, owner, cards_data[iid].id, REANIMATE_PLUS1_PLUS1_COUNTER);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_endling(int player, int card, event_t event){
	/*
	CARD_ID_ENDLING	20092
	Endling	|2|B|B
	Creature - Zombie Shapeshifter 3/3
	|B: ~ gains menace until end of turn.
	|B: ~ gains deathtouch until end of turn.
	|B: ~ gains undying until end of turn. (When this creature dies, if it had no +1/+1 counters on it, return it to the battlefield under its owner's control with a +1/+1 counter on it.)
	|1: ~ gets +1/-1 or -1/+1 until end of turn.
	*/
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
		CHOICE_MENACE = 1,
		CHOICE_DEATHTOUCH,
		CHOICE_UNDYING,
		CHOICE_P1_M1,
		CHOICE_M1_P1
	};

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int black_ability = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_B(1), 0, NULL, NULL);
		int cless_ability = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(1), 0, NULL, NULL);
		int actual_skey = get_special_abilities(player, card);
		actual_skey |= (instance->targets[1].card > -1 ? instance->targets[1].card : 0);

		int priorities[6] = {0};
		priorities[CHOICE_MENACE] = !(actual_skey & SP_KEYWORD_MENACE) && current_phase < PHASE_DECLARE_ATTACKERS &&
									current_turn == player && !is_sick(player, card) ? 10 : 1;
		priorities[CHOICE_DEATHTOUCH] = !(actual_skey & SP_KEYWORD_DEATHTOUCH) && current_phase <= PHASE_AFTER_BLOCKING ? 10 : 1;
		priorities[CHOICE_UNDYING] = is_this_dying(player, card) ? 10 : 1;
		priorities[CHOICE_P1_M1] = current_turn == player && current_phase == PHASE_AFTER_BLOCKING ? 8 : 1;
		priorities[CHOICE_M1_P1] = current_turn != player && current_phase == PHASE_AFTER_BLOCKING ? 8 : 1;

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Menace",			black_ability, priorities[1],
							"Deathtouch", 		black_ability, priorities[2],
							"Undying",			black_ability, priorities[3],
							"+1/-1", 			cless_ability, priorities[4],
							"-1/+1", 			cless_ability, priorities[5]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_MENACE || choice == CHOICE_DEATHTOUCH || choice == CHOICE_UNDYING ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_B(1)) ){
				if( instance->targets[1].card < -1 ){
					instance->targets[1].card = 0;
				}
				instance->targets[1].card |= (choice == CHOICE_MENACE ? SP_KEYWORD_MENACE : 0);
				instance->targets[1].card |= (choice == CHOICE_DEATHTOUCH ? SP_KEYWORD_DEATHTOUCH : 0);
			}
		}
		if( choice == CHOICE_P1_M1 || choice == CHOICE_M1_P1 ){
			charge_mana_for_activated_ability(player, card, MANACOST_X(1));
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_MENACE ){
			alternate_legacy_text(1, player, pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card,
									0, 0, 0, SP_KEYWORD_MENACE));
		}
		if( choice == CHOICE_DEATHTOUCH ){
			alternate_legacy_text(1, player, pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card,
									0, 0, 0, SP_KEYWORD_DEATHTOUCH));
		}
		if( choice == CHOICE_UNDYING ){
			alternate_legacy_text(1, player, create_targetted_legacy_effect(player, card, &undying_legacy, instance->parent_controller, instance->parent_card));
		}
		if (choice == CHOICE_P1_M1 ){
			pump_until_eot_merge_previous_alt(player, card,
											  instance->parent_controller, instance->parent_card, 1,-1, 2);
		}
		if (choice == CHOICE_M1_P1 ){
			pump_until_eot_merge_previous_alt(player, card,
											  instance->parent_controller, instance->parent_card, -1,1, 2);
		}
	}

	return 0;
}

static int enduring_sliver_shared_ability(int player, int card, event_t event){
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

		if( event == EVENT_RESOLVE_ACTIVATION ){
			add_1_1_counter(instance->targets[0].player, instance->targets[0].card, instance->targets[0].player, instance->targets[0].card);
		}

		return shared_sliver_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_X(2), 0, NULL, NULL);
	}

	return 0;
}
int card_enduring_sliver(int player, int card, event_t event){
	/* CARD_ID_ENDURING_SLIVER	20093
	Enduring Sliver	|1|W
	Creature - Sliver 2/2
	Outlast |2 (|2, |T: Put a +1/+1 counter on this creature. Outlast only as a sorcery.)
	Other Sliver creatures you control have outlast |2.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &enduring_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
	}

	return slivercycling(player, card, event);
}

int rebound(int player, int card);	// rise_of_the_eldrazi.c
int card_ephemerate(int player, int card, event_t event){
	/*
	CARD_ID_EPHEMERATE	20094
	Ephemerate	|W
	Instant
	Exile target creature you control, then return it to the battlefield under its owner's control.
	Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.)
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			blink_effect(instance->targets[0].player, instance->targets[0].card, 0);
			rebound(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY );
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "ASHNODS_BATTLEGEAR", 1, NULL);
}

int card_etchings_of_the_chosen(int player, int card, event_t event){
	/*
	CARD_ID_ETCHINGS_OF_THE_CHOSEN	20095
	Etchings of the Chosen	|1|W|B
	Enchantment
	As ~ enters the battlefield, choose a creature type.
	Creatures you control of the chosen type get +1/+1.
	|1, Sacrifice a creature of the chosen type: Target creature you control gains indestructible until end of turn.
	*/
	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		instance->info_slot = select_a_subtype(player, card);
	}

	boost_creature_type(player, card, event, instance->info_slot, 1, 1, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	if( !IS_GAA_EVENT(event) )
		return global_enchantment(player, card, event);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, get_subtype_text("Select %a to sacrifice.", instance->info_slot));
	test.subtype = instance->info_slot;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION )
		if( valid_target(&td))
			pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, SP_KEYWORD_INDESTRUCTIBLE);

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "ASHNODS_BATTLEGEAR", 0, &test, 0);
}

	/* CARD_ID_EVERDREAM	20096
	Everdream	|1|U
	Instant
	Draw a card.
	Splice onto instant or sorcery |2|U (As you cast an instant or sorcery spell, you may reveal this card from your hand and pay its splice cost. If you do, add this card's effects to that spell.)
	*/

	/* CARD_ID_EXCAVATING_ANURID	20097
	Excavating Anurid	|4|G
	Creature - Frog Beast 4/4
	When ~ enters the battlefield, you may sacrifice a land. If you do, draw a card.
	Threshold - As long as seven or more cards are in your graveyard, ~ gets +1/+1 and has vigilance.
	*/

	/* CARD_ID_EYEKITE	20098
	Eyekite	|1|U
	Creature - Drake 1/2
	Flying
	~ gets +2/+0 as long as you've drawn two or more cards this turn.
	*/

	/* CARD_ID_FACE_OF_DIVINITY	20099
	Face of Divinity	|2|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2.
	As long as another Aura is attached to enchanted creature, it has first strike and lifelink.
	*/

	/* CARD_ID_FAERIE_SEER	20100 => 0x200ae58 card_horizon_scholar
	Faerie Seer	|U
	Creature - Faerie Wizard 1/1
	Flying
	When ~ enters the battlefield, scry 2.
	*/

int card_fallen_shinobi(int player, int card, event_t event){
	/*
	CARD_ID_FALLEN_SHINOBI	20101
	Fallen Shinobi	|3|U|B
	Creature - Zombie Ninja 5/4
	Ninjutsu |2|U|B (|2|U|B, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	Whenever ~ deals combat damage to a player, that player exiles the top two cards of their library. Until end of turn, you may play those cards without paying their mana costs.
	*/
	if (damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE)){
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int p;
		for(p=0; p<2; p++){
			if( times_damaged[p] ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ANY);

				exile_top_x_card_you_may_play_them(player, card, 2, &this_test, p, MPCFE_FOR_FREE | MPCFE_UNTIL_EOT);
			}
		}
	}

	return ninjutsu(player, card, event, MANACOST_XBU(2, 1, 1), CARD_ID_FALLEN_SHINOBI);
}

	/* CARD_ID_FARMSTEAD_GLEANER	20102
	Farmstead Gleaner	|3
	Artifact Creature - Scarecrow 2/2
	~ doesn't untap during your untap step.
	|2, |Q: Put a +1/+1 counter on ~. (|Q is the untap symbol.)
	*/

int card_feaster_of_fools(int player, int card, event_t event){
	/* CARD_ID_FEASTER_OF_FOOLS	20103
	Feaster of Fools	|4|B|B
	Creature - Demon 3/3
	Convoke (Your creatures can help cast this spell. Each creature you tap while casting this spell pays for |1 or one mana of that creature's color.)
	Flying
	Devour 2 (As this enters the battlefield, you may sacrifice any number of creatures. This creature enters the battlefield with twice that many +1/+1 counters on it.)
	*/
	devour(player, card, event, 2);
	return generic_spell_with_convoke(player, card, event);
}

	/* CARD_ID_FIERY_ISLET	20104
	Fiery Islet	""
	Land
	|T, Pay 1 life: Add |U or |R.
	|1, |T, Sacrifice ~: Draw a card.
	*/

int card_first_slivers_chosen(int player, int card, event_t event){
	/* CARD_ID_FIRST_SLIVERS_CHOSEN	20105
	First Sliver's Chosen	|4|W
	Creature - Sliver 3/3
	Sliver creatures you control have exalted. (Whenever a creature you control attacks alone, it gets +1/+1 until end of turn for each instance of exalted among permanents you control.)
	*/
	store_attackers(player, card, event, DAT_ATTACKS_ALONE|DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int attacker = BYTE0(instance->targets[2].player);
		if (in_play(player, attacker)){
			int c, amount = 0;
			for (c = 0; c < active_cards_count[player]; ++c)
				if (in_play(player, c) && is_what(player, c, TYPE_CREATURE) && has_subtype(player, c, SUBTYPE_SLIVER) && !is_humiliated(player, c, AL_TRIG))
					++amount;

			if (amount > 0)
				pump_until_eot(player, card, player, attacker, amount, amount);
		}
	}

	return slivercycling(player, card, event);
}

	/* CARD_ID_FIRST_SPHERE_GARGANTUA	20106
	First-Sphere Gargantua	|4|B|B
	Creature - Horror 5/4
	When ~ enters the battlefield, you draw a card and you lose 1 life.
	Unearth |2|B (|2|B: Return this card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of the next end step or if it would leave the battlefield. Unearth only as a sorcery.)
	*/

	/* CARD_ID_FISTS_OF_FLAME	20107
	Fists of Flame	|1|R
	Instant
	Draw a card. Until end of turn, target creature gains trample and gets +1/+0 for each card you've drawn this turn.
	*/

	/* CARD_ID_FORCE_OF_DESPAIR	20108
	Force of Despair	|1|B|B
	Instant
	If it's not your turn, you may exile a |Sblack card from your hand rather than pay this spell's mana cost.
	Destroy all creatures that entered the battlefield this turn.
	*/

int card_force_of_negation(int player, int card, event_t event){
	/*
	CARD_ID_FORCE_OF_NEGATION	20109
	Force of Negation	|1|U|U
	Instant
	If it's not your turn, you may exile a |Sblue card from your hand rather than pay this spell's mana cost.
	Counter target noncreature spell. If that spell is countered this way, exile it instead of putting it into its owner's graveyard.
	*/
	if( event == EVENT_MODIFY_COST && current_turn != player )
		al_pitchspell(player, card, event, get_sleighted_color(player, card, COLOR_BLUE), 0);

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_ANY);
	td.illegal_type = TYPE_CREATURE;

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_COUNTERSPELL, &td, NULL, 0, NULL);
	}

	if((event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET){
		if( current_turn != player ){
			if( casting_al_pitchspell(player, card, event, COLOR_BLUE, 0) ){
				return counterspell(player, card, event, &td, 0);
			}
			else{
				spell_fizzled = 1;
			}
		}
		else{
			return counterspell(player, card, event, &td, 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, &td, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			if( pre_counterspell(player, card, instance->targets[0].player, instance->targets[0].card) ){
				put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
				rfg_top_card_of_deck(instance->targets[0].player);
			}
			else{
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* CARD_ID_FORCE_OF_RAGE	20110
	Force of Rage	|1|R|R
	Instant
	If it's not your turn, you may exile a |Sred card from your hand rather than pay this spell's mana cost.
	Create two 3/1 |Sred Elemental creature tokens with trample and haste. Sacrifice those tokens at the beginning of your next upkeep.
	*/

int card_force_of_vigor(int player, int card, event_t event){
	/* CARD_ID_FORCE_OF_VIGOR	20111
	Force of Vigor	|2|G|G
	Instant
	If it's not your turn, you may exile a |Sgreen card from your hand rather than pay this spell's mana cost.
	Destroy up to two target artifacts and/or enchantments.
	*/
	if( event == EVENT_MODIFY_COST && current_turn != player )
		al_pitchspell(player, card, event, get_sleighted_color(player, card, COLOR_GREEN), 0);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		card_instance_t* instance = get_card_instance(player, card);

		if( event == EVENT_CHANGE_TARGET ){
			if( check_special_flags2(player, card, SF2_SPELLSKITE) ){
				int t_array[instance->number_of_targets];
				int tac = 0;
				int i;
				for(i=0; i<instance->number_of_targets; i++){
					if( instance->targets[i].card != -1 ){
						t_array[tac] = get_card_instance(instance->targets[i].player, instance->targets[i].card)->internal_card_id;
						tac++;
					}
					else{
						if( instance->targets[i].player == player ){
							t_array[tac] = get_internal_card_id_from_csv_id(CARD_ID_RULES_ENGINE);
							tac++;
						}
						else{
							t_array[tac] = get_internal_card_id_from_csv_id(CARD_ID_DEADBOX);
							tac++;
						}
					}
				}
				return show_deck( player, t_array, tac, " Select the target to change (Rules Engine = you, Deadbox = opponent)", 0, str_Done );
			}
			else if( check_special_flags2(player, card, SF2_QUICKSILVER_DRAGON) ){
					td.zone = TARGET_ZONE_IN_PLAY;
					td.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td.allow_cancel = 0;
			td.who_chooses = attacking_card_controller;
		}

		if( current_turn != player ){

			if( ! casting_al_pitchspell(player, card, event, COLOR_GREEN, 0) ){
				spell_fizzled = 1;
			}
		}

		instance->number_of_targets = 0;
		int x;
		for(x = 0; x < 2; x++){
			// Maybe the only creature on the bf is a Maro.
			if (can_target(&td) && new_pick_target(&td, "DISENCHANT", x, 0)){
				state_untargettable(instance->targets[x].player, instance->targets[x].card, 1);
			}
			else{
				break;
			}
		}
		for(x = 0; x < 2; x++){
			if (instance->targets[x].player != -1 && instance->targets[x].card != -1){
				state_untargettable(instance->targets[x].player, instance->targets[x].card, 0);
			}
		}

		if( event == EVENT_CHANGE_TARGET ){
			for(x = 0; x < 2; x++){
				if (instance->targets[x].player != -1 && instance->targets[x].card != -1){
				state_untargettable(instance->targets[x].player, instance->targets[x].card, 0);
				}
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL){
		card_instance_t* instance = get_card_instance(player, card);

		int i;
		for(i=0; i<instance->number_of_targets; i++){
			kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* CARD_ID_FORCE_OF_VIRTUE	20112
	Force of Virtue	|2|W|W
	Enchantment
	If it's not your turn, you may exile a |Swhite card from your hand rather than pay this spell's mana cost.
	Flash
	Creatures you control get +1/+1.
	*/

	/* CARD_ID_FOUNTAIN_OF_ICHOR	20113
	Fountain of Ichor	|3
	Artifact
	|T: Add one mana of any color.
	|3: ~ becomes a 3/3 Dinosaur artifact creature until end of turn.
	*/

	/* CARD_ID_FROSTWALK_BASTION	20114
	Frostwalk Bastion	""
	Snow Land
	|T: Add |C.
	|1|I: Until end of turn, ~ becomes a 2/3 Construct artifact creature. It's still a land. (|I can be paid with one mana from a snow permanent.)
	Whenever ~ deals combat damage to a creature, tap that creature and it doesn't untap during its controller's next untap step.
	*/

	/* CARD_ID_FROSTWALLA	20115
	Frostwalla	|2|G
	Snow Creature - Lizard 2/2
	|I: ~ gets +2/+2 until end of turn. Activate this ability only once each turn. (|I can be paid with one mana from a snow permanent.)
	*/

int card_generous_gift(int player, int card, event_t event){
	/*
	CARD_ID_GENEROUS_GIFT	20116
	Generous Gift	|2|W
	Instant
	Destroy target permanent. Its controller creates a 3/3 |Sgreen Elephant creature token.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ELEPHANT, &token);
			token.t_player = instance->targets[0].player;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
}

int card_geomancers_gambit(int player, int card, event_t event){
	/* CARD_ID_GEOMANCERS_GAMBIT	20117
	Geomancer's Gambit	|2|R
	Sorcery
	Destroy target land. Its controller may search their library for a basic land card, put it onto the battlefield, then shuffle their library.
	Draw a card.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( player == AI ){
		td.required_subtype = SUBTYPE_BASIC;
		td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	}

	if (event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			int will_tutor = 1;
			if( instance->targets[0].player == HUMAN )
				will_tutor = 1-do_dialog(instance->targets[0].player, player, card, -1, -1, " Tutor a basic land\n Pass", 0);
			if( will_tutor ){
				tutor_basic_land(instance->targets[0].player, 1, 0);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

static int pro_colorless_legacy(int player, int card, event_t event){
	attached_gets_sp_kw2(player, card, event, SP_KEYWORD2_GRANTED_PROT_MISC);
	card_instance_t* inst;
	if( event == EVENT_PROT_MISC && (inst = get_card_instance(player, card)) && affect_me(inst->damage_target_player, inst->damage_target_card) && 
			!(get_color(attacking_card_controller, attacking_card) & COLOR_TEST_ANY_COLORED) )
		event_result |= 1;

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int card_giver_of_runes(int player, int card, event_t event){
	/* CARD_ID_GIVER_OF_RUNES	20118
	Giver of Runes	|W
	Creature - Kor Cleric 1/2
	|T: Another target creature you control gains protection from colorless or from the color of your choice until end of turn.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			color_t clr = choose_a_color_from(player, get_deck_color(player, 1-player), COLOR_TEST_ANY);
			if( clr == COLOR_COLORLESS )
				create_targetted_legacy_effect(player, card, &pro_colorless_legacy, instance->targets[0].player, instance->targets[0].card);
			else{
				pump_ability_until_eot(instance->parent_controller, instance->parent_card,
										instance->targets[0].player, instance->targets[0].card,
										0, 0, color_to_protection(clr) | KEYWORD_RECALC_SET_COLOR, 0);
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

	/* CARD_ID_GLACIAL_REVELATION	20119
	Glacial Revelation	|2|G
	Sorcery
	Reveal the top six cards of your library. You may put any number of snow permanent cards from among them into your hand. Put the rest into your graveyard.
	*/

int card_gluttonous_slug(int player, int card, event_t event){
	/* CARD_ID_GLUTTONOUS_SLUG	20120
	Gluttonous Slug	|1|B
	Creature - Slug Horror 0/3
	Menace
	Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature, put a +1/+1 counter on this creature.)
	*/
	menace(player, card, event);
	evolve(player, card, event);
	return 0;
}

	/* CARD_ID_GOATNAP	20121
	Goatnap	|2|R
	Sorcery
	Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. If that creature is a Goat, it also gets +3/+0 until end of turn.
	*/

	/* CARD_ID_GOBLIN_CHAMPION	20122
	Goblin Champion	|R
	Creature - Goblin Warrior 0/1
	Haste
	Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
	*/

int card_goblin_engineer(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_ENGINEER	20123
	Goblin Engineer	|1|R
	Creature - Goblin Artificer 1/2
	When ~ enters the battlefield, you may search your library for an artifact card, put it into your graveyard, then shuffle your library.
	|R, |T, Sacrifice an artifact: Return target artifact card with converted mana cost 3 or less from your graveyard to the battlefield.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card to put into your graveyard.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_GOOD_TO_PUT_IN_GRAVE, &this_test);
	}
	if( !IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test_sac;
	new_default_test_definition(&test_sac, TYPE_ARTIFACT, "Select an artifact to sacrifice.");

	test_definition_t test_return;
	new_default_test_definition(&test_return, TYPE_ARTIFACT, "Select an artifact card with CMC 3 or less.");
	test_return.cmc = 4;
	test_return.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
	test_return.ai_selection_mode = AI_MAX_VALUE;

	if( event == EVENT_CAN_ACTIVATE ){
		int good = 0;
		if( new_can_sacrifice_as_cost(player, card, &test_sac) ){
			good = 1;
		}
		return good ? generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL, 0, &test_return, GS_GRAVE_RECYCLER) : 0;
	}
	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST | SAC_RETURN_CHOICE, &test_sac);
			if( ! sac ){
				spell_fizzled = 1;
				remove_untargettable_from_all();
				return 0;
			}
			if( spell_fizzled != 1 ){
				if( ! select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &test_return, 0) ){
					spell_fizzled = 1;
					remove_untargettable_from_all();
					return 0;
				}
				if( spell_fizzled != 1 ){
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				}
			}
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

	/* CARD_ID_GOBLIN_ORIFLAMME	20124 => 0x200c09b card_orcish_oriflamme
	Goblin Oriflamme	|1|R
	Enchantment
	Attacking creatures you control get +1/+0.
	*/

	/* CARD_ID_GOBLIN_WAR_PARTY	20125
	Goblin War Party	|3|R
	Sorcery
	Choose one -
	* Create three 1/1 |Sred Goblin creature tokens.
	* Creatures you control get +1/+1 and gain haste until end of turn.
	Entwine |2|R (Choose both if you pay the entwine cost.)
	*/

	/* CARD_ID_GOOD_FORTUNE_UNICORN	20126
	Good-Fortune Unicorn	|1|G|W
	Creature - Unicorn 2/2
	Whenever another creature enters the battlefield under your control, put a +1/+1 counter on that creature.
	*/

	/* CARD_ID_GRAVESHIFTER	20127 => 0x200c0ff card_gravedigger
	Graveshifter	|3|B
	Creature - Shapeshifter 2/2
	Changeling (This card is every creature type.)
	When ~ enters the battlefield, you may return target creature card from your graveyard to your hand.
	*/

int card_hall_of_heliods_generosity(int player, int card, event_t event){
	/*
	CARD_ID_HALL_OF_HELIODS_GENEROSITY	20128
	Hall of Heliod's Generosity	""
	Legendary Land
	|T: Add |C.
	|1|W, |T: Put target enchantment card from your graveyard on top of your library.
	*/
	check_legend_rule(player, card, event);

	return recycling_land(player, card, event, TYPE_ENCHANTMENT, MANACOST_XW(1, 1));
}

	/* CARD_ID_HEADLESS_SPECTER	20129
	Headless Specter	|1|B|B
	Creature - Specter 2/2
	Flying
	Hellbent - Whenever ~ deals combat damage to a player, if you have no cards in hand, that player discards a card at random.
	*/

int level_up(int player, int card, event_t event,
					int x, int b, int u, int g, int r, int w,
					int l1power, int l1toughness,
					int l2, int l2power, int l2toughness, keyword_t l2key, sp_keyword_t l2sp,
					int l3, int l3power, int l3toughness, keyword_t l3key, sp_keyword_t l3sp);
int card_hexdrinker(int player, int card, event_t event){	// rise_of_the_eldrazi.c
	/*
	CARD_ID_HEXDRINKER	20130
	Hexdrinker	|G
	Creature - Snake 2/1
	Level up |1 (|1: Put a level counter on this. Level up only as a sorcery.)
	LEVEL 3-7
	4/4
	Protection from instants
	LEVEL 8+
	6/6
	Protection from everything
	*/
	if( event == EVENT_PROT_MISC && affect_me(player, card) && count_counters(player, card, COUNTER_LEVEL) >= 8 )
		protection_from_everything(player, card, event);

	return level_up(player, card, event, MANACOST_X(1),
				     2,1,
				  3, 4,4, KEYWORD_PROT_INSTANTS,SP_KEYWORD_0,
				  8, 6,6, KEYWORD_0, SP_KEYWORD_0);
}

static int has_convoked_mana_for_hogaak(int player, int card, int cless, int black, int blue, int green, int red, int white){
	int tapped[active_cards_count[player]];
	int tc = 0;
	int tapped_for_color[active_cards_count[player]][5];
	memset(tapped_for_color, 0, sizeof(tapped_for_color));
	int i,k;
	int rval = 0;
	int attempt = 0;
	while( ! rval && attempt < 50 ){
		int clrs[6] = {cless, black, blue, green, red, white};
		for(i=0; i<active_cards_count[player]; i++){
			if( in_play(player, i) && ! is_tapped(player, i) && is_what(player, i, TYPE_CREATURE) ){
				int clr = get_color(player, i);
				int col_found = 0;
				for(k=1; k<6; k++){
					if( (clr & (1<<k)) && clrs[k] > 0 && tapped_for_color[i][k-1] != 1){
						clrs[k]--;
						col_found = 1;
						tapped_for_color[i][k-1] = 1;
						add_state(player, i, STATE_TAPPED);
						tapped[tc] = i;
						tc++;
						break;
					}
				}
				if( ! col_found && clrs[0]){
					clrs[0]--;
					add_state(player, i, STATE_TAPPED);
					tapped[tc] = i;
					tc++;
				}
			}
			if( clrs[0]+clrs[1]+clrs[2]+clrs[3]+clrs[4]+clrs[5] == 0 ){
				rval = 1;
			}
		}
		for(i=0; i<tc; i++){
			remove_state(player, tapped[i], STATE_TAPPED);
		}
		if( rval && tc > 0 ){
			rval = 2;
			break;
		}
		tc = 0;
		attempt++;
	}
	return rval;
}
int can_cast_hogaak(int player, int card, event_t event, int from_grave){
	int cless = get_updated_casting_cost(player, card, -1, event, -1);
	int grave_count = (count_graveyard(player) - (from_grave ? 1 : 0));
	if( grave_count < 0 )
		grave_count = 0;
	cless -= grave_count;
	if( cless < 0 ){
		cless = 0;
	}
	if( has_convoked_mana_for_hogaak(player, card, cless, 2, 0, 0, 0, 0) == 2 )
		return 1;
	if( has_convoked_mana_for_hogaak(player, card, cless, 1, 0, 1, 0, 0) == 2 )
		return 1;
	if( has_convoked_mana_for_hogaak(player, card, cless, 0, 0, 2, 0, 0) == 2 )
		return 1;

	return 0;
}
int will_tap_permanent_for_convoke(int player, int card, int *clrs);	// ravnica.c
static int hogaak_convoke(int player, int card, int cless, int black, int blue, int green, int red, int white){
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.illegal_abilities = 0;
	td.allow_cancel = 1;

	int tapped[active_cards_count[player]];
	memset(tapped, -1, sizeof(tapped));
	int tc = 0;

	card_instance_t *instance = get_card_instance( player, card );

	int creatures_tapped_for_convoke = 0;
	if( player == HUMAN ){
		int clrs[6] = {cless, black, blue, green, red, white};
		while( can_target(&td) ){
			if( select_target(player, card, &td, "Select a creature to tap for Convoke.", NULL) ){
				instance->number_of_targets = 0;
				if( will_tap_permanent_for_convoke(instance->targets[0].player, instance->targets[0].card, clrs) ){
					add_state(instance->targets[0].player, instance->targets[0].card, STATE_TAPPED);
					tapped[tc] = instance->targets[0].card;
					tc++;
					creatures_tapped_for_convoke++;
				}
				if( clrs[0]+clrs[1]+clrs[2]+clrs[3]+clrs[4]+clrs[5] == 0 ){
					break;
				}
			}
			else{
				spell_fizzled = 1;
				break;
			}
		}

		if( spell_fizzled == 1 ){
			int i;
			for(i=0; i<tc; i++){
				remove_state(player, tapped[i], STATE_TAPPED);
			}
		}
		else{
			int i;
			for(i=0; i<tc; i++){
				tap_card(player, tapped[i]);
			}
		}
	}
	else{
		int rval = 0;
		int tapped_for_color[active_cards_count[player]][5];
		int i,k;
		for(i=0; i<active_cards_count[player]; i++){
			for(k=0; k<5; k++){
				tapped_for_color[i][k] = 0;
			}
		}
		int attempt = 0;
		while( attempt < 50 ){
				int clrs[6] = {cless, black, blue, green, red, white};
				for(i=0; i<active_cards_count[player]; i++){
					if( in_play(player, i) && ! is_tapped(player, i) && is_what(player, i, TYPE_CREATURE) ){
						int clr = get_color(player, i);
						int col_found = 0;
						for(k=1; k<6; k++){
							if( (clr & (1<<k)) && clrs[k] > 0 && tapped_for_color[i][k-1] != 1){
								clrs[k]--;
								col_found = 1;
								tapped_for_color[i][k-1] = 1;
								add_state(player, i, STATE_TAPPED);
								tapped[tc] = i;
								tc++;
								creatures_tapped_for_convoke++;
								break;
							}
						}
						if( ! col_found ){
							if( clrs[0] ){
								add_state(player, i, STATE_TAPPED);
								tapped[tc] = i;
								tc++;
								clrs[0]--;
								creatures_tapped_for_convoke++;
							}
						}
					}
					if( clrs[0]+clrs[1]+clrs[2]+clrs[3]+clrs[4]+clrs[5] == 0 ){
						rval = 1;
						break;
					}
				}
				if( rval ){

					if( spell_fizzled == 1 ){
						rval = 0;
					}
					else{
						break;
					}
				}
				for(i=0; i<tc; i++){
					remove_state(player, tapped[i], STATE_TAPPED);
				}
				creatures_tapped_for_convoke = 0;
				tc = 0;
				attempt++;
		}
		if( ! rval ){
			spell_fizzled = 1;
		}
		else{
			for(i=0; i<tc; i++){
				tap_card(player, tapped[i]);
			}
		}
	}

	int result = spell_fizzled != 1 ? 1 : 0;
	if( result ){
		result |= (creatures_tapped_for_convoke ? 1<<31 : 0);
	}
	return result;
}
int charge_mana_hybrid_to_hogaak_convoke(int player, int card, int number, int first_color, int second_color, int colorless){
	int i,x;
	int mana[6];
	int mana2[10];

	for( x = 0 ;x < 6;x++){
		mana[x] = 0;
	}

	char buffer[500];
	int pos = scnprintf(buffer, 500, " Cancel\n");
	int m = 1;
	test_definition_t this_test;
	for( i = number ;i>=0;i--){
		mana[first_color] = i;
		mana[second_color] = number - i;
		if( has_convoked_mana_for_hogaak( player, card, colorless, mana[1], mana[2], mana[3], mana[4], mana[5]) ){
			mana2[m] = 0;
			mana_into_string(colorless, mana[1], mana[2], mana[3], mana[4], mana[5], &this_test);
			pos +=scnprintf(buffer+pos, 500-pos, " Pay %s\n", this_test.message);
			int q;
			for(q=1; q<6; q++){
				int k;
				for(k=0; k<mana[q]; k++){
					mana2[m] |= (1<<(((q-1)*6)+k));
				}
			}
			m++;
		}
	}
	int choice = 1;
	if( m > 2 && player == HUMAN){
		choice = do_dialog(player, player, card, -1, -1, buffer, 1);
	}
	if( choice == 0 ){
		spell_fizzled = 1;
		return 0;
	}
	for( x = 0 ;x < 6;x++){
		mana[x] = 0;
	}
	int q;
	for(q=0; q<5; q++){
		int k;
		for(k=0; k<6; k++){
			if( mana2[choice] & (1<<(((q*6)+k))) ){
				mana[q+1]++;
			}
		}
	}
	hogaak_convoke( player, card, colorless, mana[1], mana[2], mana[3], mana[4], mana[5] );
	if( spell_fizzled != 1 ){
		return 1;
	}
	return 0;
}
int cast_hogaak(int player, int card, event_t event, int from_grave){
//This handles the delve portion & outsources the convoke portion to hogaak_convoke()
	card_instance_t *instance = get_card_instance(player, card);
	int choice = 0;
	int id = get_id(player, card);
	card_ptr_t* c = cards_ptr[ id ];
	int cless = get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, -1);
	if( has_convoked_mana_for_hogaak(player, card, cless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white) == 2 ){
		choice = do_dialog(player, player, card, -1, -1, " Use Delve\n Don't use Delve\n Cancel", 1);
	}
	if( choice == 2 ){
		spell_fizzled = 1;
		return 0;
	}
	int i;
	if( choice == 0 ){
		int grave_count = (count_graveyard(player) - (from_grave ? 1 : 0));
		if( grave_count < 0 )
			grave_count = 0;
		int max = MIN(cless, grave_count);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to exile for Delve.");

		int src = -1;
		if(from_grave){
			const int *grave = get_grave(player);
			while( grave_count > -1 ){
				if( cards_data[grave[grave_count]].id == get_id(player, card) ){
					src = turn_card_in_grave_face_down(player, grave_count);
					break;
				}
				grave_count--;
			}
		}

		int trc = select_multiple_cards_from_graveyard(player, player, 0, AI_MIN_VALUE, &this_test, max, &instance->targets[0]);
		for(i=9;i>0;i--){
			instance->targets[i] = instance->targets[i-1];
		}

		if(from_grave)
			turn_card_in_grave_face_up(player, grave_count, src);

		charge_mana_hybrid_to_hogaak_convoke(player, card, 2, COLOR_BLACK, COLOR_GREEN, cless-trc);

		if( spell_fizzled != 1 ){
			for(i=1; i<trc+1; i++){
				rfg_card_from_grave(player, instance->targets[i].player);
			}
			return 1;
		}
		else{
			return 0;
		}
	}

	if( choice == 1 ){
		charge_mana_hybrid_to_hogaak_convoke(player, card, 2, COLOR_BLACK, COLOR_GREEN, cless);
		if( spell_fizzled != 1 ){
			return 1;
		}
	}
	return 0;
}
int card_hogaak_arisen_necropolis(int player, int card, event_t event){
	/*
	CARD_ID_HOGAAK_ARISEN_NECROPOLIS	20131
	Hogaak, Arisen Necropolis	|5|BG|BG
	Legendary Creature - Avatar 8/8
	You can't spend mana to cast this spell.
	Convoke, delve (Each creature you tap while casting this spell pays for |1 or one mana of that creature's color. Each card you exile from your graveyard pays for |1.)
	You may cast ~ from your graveyard.
	Trample
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST){
		if( can_cast_hogaak(player, card, event, 0) ){
			null_casting_cost(player, card);
		}
		else{
			infinite_casting_cost();
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( played_for_free(player, card) || is_token(player, card) ){
			return 1;
		}
		if( ! cast_hogaak(player, card, event, 0) ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if(!IS_CASTING_FROM_GRAVE(event))
		return 0;

	if(event == EVENT_GRAVEYARD_ABILITY){
		if( can_sorcery_be_played(player, event) && can_cast_hogaak(player, card, event, 1) ){
			return GA_PLAYABLE_FROM_GRAVE;
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		if( cast_hogaak(player, card, event, 1) ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

static int hollowhead_sliver_shared_ability(int player, int card, event_t event){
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

		if( event == EVENT_RESOLVE_ACTIVATION ){
			draw_a_card(player);
		}

		return shared_sliver_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
	}

	return 0;
}
int card_hollowhead_sliver(int player, int card, event_t event){
	/* CARD_ID_HOLLOWHEAD_SLIVER	20132
	Hollowhead Sliver	|2|R
	Creature - Sliver 2/2
	Sliver creatures you control have "|T, Discard a card: Draw a card."
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &hollowhead_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
	}

	return slivercycling(player, card, event);
}

int card_ice_fang_coatl(int player, int card, event_t event){
	/*
	CARD_ID_ICE_FANG_COATL	20133
	Ice-Fang Coatl	|G|U
	Snow Creature - Snake 1/1
	Flash
	Flying
	When ~ enters the battlefield, draw a card.
	~ has deathtouch as long as you control at least three other snow permanents.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		draw_a_card(player);
	if( event == EVENT_ABILITIES && affect_me(player, card) ){
		int count = active_cards_count[player]-1, result = 0;
		while( count > -1 && result < 3 ){
			if( in_play(player, count) && count != card && is_snow_permanent(player, count) ){
					result++;
			}
			count--;
		}
		if( result >= 3 )
			deathtouch(player, card, event);
	}
	return flash(player, card, event);
}

	/* CARD_ID_ICEBERG_CANCRIX	20134
	Iceberg Cancrix	|1|U
	Snow Creature - Crab 0/4
	Whenever another snow permanent enters the battlefield under your control, you may have target player put the top two cards of their library into their graveyard.
	*/

	/* CARD_ID_ICEHIDE_GOLEM	20135
	Icehide Golem	|I
	Snow Artifact Creature - Golem 2/2
	(|I can be paid with one mana from a snow permanent.)
	*/

	/* CARD_ID_IGNEOUS_ELEMENTAL	20136
	Igneous Elemental	|4|R|R
	Creature - Elemental 4/3
	This spell costs |2 less to cast if there is a land card in your graveyard.
	When ~ enters the battlefield, you may have it deal 2 damage to target creature.
	*/

	/* CARD_ID_IMPOSTOR_OF_THE_SIXTH_PRIDE	20137 => 0x401000 vanilla
	Impostor of the Sixth Pride	|1|W
	Creature - Shapeshifter 3/1
	Changeling (This card is every creature type.)
	*/

int card_ingenious_infiltrator(int player, int card, event_t event){
	/*
	CARD_ID_INGENIOUS_INFILTRATOR	20138
	Ingenious Infiltrator	|2|U|B
	Creature - Vedalken Ninja 2/3
	Ninjutsu |U|B (|U|B, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	Whenever a Ninja you control deals combat damage to a player, draw a card.
	*/
	if( event == EVENT_DEAL_DAMAGE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_NINJA;
		check_damage_test(player, -1, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRACE_DAMAGED_PLAYERS,
							player, card, 0, &test);
	}

	int result = resolve_damage_trigger(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE, player, card);
	if( result )
		draw_cards(player, result);

	return ninjutsu(player, card, event, MANACOST_UB(1, 1), CARD_ID_INGENIOUS_INFILTRATOR);
}

	/* CARD_ID_IRREGULAR_COHORT	20139
	Irregular Cohort	|2|W|W
	Creature - Shapeshifter 2/2
	Changeling (This card is every creature type.)
	When ~ enters the battlefield, create a 2/2 colorless Shapeshifter creature token with changeling.
	*/

int card_kayas_guile(int player, int card, event_t event){
	/* CARD_ID_KAYAS_GUILE	20140
	Kaya's Guile	|1|W|B
	Instant
	Choose two -
	* Each opponent sacrifices a creature.
	* Exile all cards from each opponent's graveyard.
	* Create a 1/1 |Swhite and |Sblack Spirit creature token with flying.
	* You gain 4 life.
	Entwine |3 (Choose all if you pay the entwine cost.)
	*/
  if (!IS_CASTING(player, card, event))
	return 0;

  enum
  {
	CHOICE_SACRIFICE = 1,
	CHOICE_GRAVE,
	CHOICE_TOKEN,
	CHOICE_LIFE,
	CHOICE_ENTWINE
  };

  if (event == EVENT_CAN_CAST)
	return 1;
  else if ( event == EVENT_CAST_SPELL )
	{
	  int priority[6];
	  if (!IS_AI(player))
		memset(priority, 0, sizeof(priority));
	  else
		{
		  priority[CHOICE_SACRIFICE] = 10;
		  priority[CHOICE_GRAVE] = 6;
		  priority[CHOICE_TOKEN] = 3*(count_permanents_by_type(1-player, TYPE_CREATURE) - count_permanents_by_type(player, TYPE_CREATURE));
		  priority[CHOICE_LIFE] = 15-life[player];
		  priority[CHOICE_ENTWINE] = 20;
		}
	  int choices[2];
	  choices[0] = DIALOG(player, card, event,
						  DLG_RANDOM, DLG_NO_STORAGE,
						  "Opponent sacrifices",		1, priority[CHOICE_SACRIFICE],
						  "Exile graveyard",			1, priority[CHOICE_GRAVE],
						  "Create a Spirit",			1, priority[CHOICE_TOKEN],
						  "Gain 4 life",				1, priority[CHOICE_LIFE],
						  "Entwine", 					has_mana(player, COLOR_ANY, 3), priority[CHOICE_ENTWINE]);
	  choices[1] = (choices[0] == CHOICE_ENTWINE || !choices[0]) ? CHOICE_ENTWINE : DIALOG(player, card, event,
						  DLG_RANDOM, DLG_NO_STORAGE,
						  "Opponent sacrifices",		choices[0] != CHOICE_SACRIFICE, priority[CHOICE_SACRIFICE],
						  "Exile graveyard",			choices[0] != CHOICE_GRAVE, priority[CHOICE_GRAVE],
						  "Create a Spirit",			choices[0] != CHOICE_TOKEN, priority[CHOICE_TOKEN],
						  "Gain 4 life",				choices[0] != CHOICE_LIFE, priority[CHOICE_LIFE]);
	  if( ! choices[0] || ! choices[1] )
		{
		  spell_fizzled = 1;
		  return 0;
		}
		if( choices[0] == CHOICE_ENTWINE )
		{
		  charge_mana(player, COLOR_ANY, 3);
		  if( spell_fizzled == 1 )
			{
			  return 0;
			}
		}
	  card_instance_t* instance = get_card_instance(player, card);
	  if( choices[0] == CHOICE_ENTWINE )
		{
		  instance->info_slot = 0x1e;
		}
	  else{
		  instance->info_slot = 1<<choices[0];
		  instance->info_slot |= 1<<choices[1];
	  }
	}
  else if (event == EVENT_RESOLVE_SPELL)
	{
	  int i;
	  for (i = 1; i <= 4; ++i)
	  {
		if(get_card_instance(player, card)->info_slot & 1<<i)
			switch (i)
			  {
				case CHOICE_SACRIFICE:
				  {
				  test_definition_t this_test;
				  new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature to sacrifice.");
				  new_sacrifice(player, card, 1-player, SAC_CAUSED|SAC_NO_CANCEL, &this_test);
				  }
				  continue;

				case CHOICE_GRAVE:
				  rfg_whole_graveyard(1-player);
				  continue;

				case CHOICE_TOKEN:
				  {
				  token_generation_t token;
				  default_token_definition(player, card, CARD_ID_SPIRIT, &token);
				  token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_BLACK;
				  token.key_plus = KEYWORD_FLYING;
				  generate_token(&token);
				  }
				  continue;

				case CHOICE_LIFE:
				  gain_life(player, 4);
				  continue;
				case CHOICE_ENTWINE:
				  continue;
				default: continue;
			  }
	  }
	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}
	/* CARD_ID_KING_OF_THE_PRIDE	20141
	King of the Pride	|2|W
	Creature - Cat 2/1
	Other Cats you control get +2/+1.
	*/

	/* CARD_ID_KNIGHT_OF_OLD_BENALIA	20142
	Knight of Old Benalia	|3|W|W
	Creature - Human Knight 3/3
	Suspend 5-|W (Rather than cast this card from your hand, you may pay |W and exile it with five time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost. It has haste.)
	When ~ enters the battlefield, other creatures you control get +1/+1 until end of turn.
	*/

int card_lancer_sliver(int player, int card, event_t event){
	/*
	CARD_ID_LANCER_SLIVER	20143
	Lancer Sliver	|2|W
	Creature - Sliver 2/2
	Sliver creatures you control have first strike.
	*/
	boost_subtype(player, card, event, SUBTYPE_SLIVER, 0, 0, KEYWORD_FIRST_STRIKE, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	return slivercycling(player, card, event);
}

int card_lavabelly_sliver(int player, int card, event_t event){
	/* CARD_ID_LAVABELLY_SLIVER	20144
	Lavabelly Sliver	|1|R|W
	Creature - Sliver 2/2
	Sliver creatures you control have "When this creature enters the battlefield, it deals 1 damage to target player or planeswalker and you gain 1 life."
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me( player, card ) && reason_for_trigger_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_SLIVER;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		int p = trigger_cause_controller;
		int c = trigger_cause;

		target_definition_t td;
		default_target_definition(p, c, &td, TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(p, c);

		if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER", 0, 0) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 1, p, c);
			gain_life(player, 1);
		}
		instance->number_of_targets = 0;
	}

	return slivercycling(player, card, event);
}

	/* CARD_ID_LESSER_MASTICORE	20145
	Lesser Masticore	|2
	Artifact Creature - Masticore 2/2
	As an additional cost to cast this spell, discard a card.
	|4: ~ deals 1 damage to target creature.
	Persist (When this creature dies, if it had no -1/-1 counters on it, return it to the battlefield under its owner's control with a -1/-1 counter on it.)
	*/

int card_lightning_skelemental(int player, int card, event_t event){
	/*
	CARD_ID_LIGHTNING_SKELEMENTAL	20146
	Lightning Skelemental	|B|R|R
	Creature - Elemental Skeleton 6/1
	Trample, haste
	Whenever ~ deals combat damage to a player, that player discards two cards.
	At the beginning of the end step, sacrifice ~.
	*/
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE) ){
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		new_multidiscard(0, times_damaged[0]*2, 0, player);
		new_multidiscard(1, times_damaged[1]*2, 0, player);
	}

	return card_ball_lightning(player, card, event);
}

int card_llanowar_tribe(int player, int card, event_t event){
	/*
	CARD_ID_LLANOWAR_TRIBE	20147
	Llanowar Tribe	|G|G|G
	Creature - Elf Druid 3/3
	|T: Add |G|G|G.
	*/
	return mana_producing_creature(player, card, event, 5, COLOR_GREEN, 3);	
}

	/* CARD_ID_MAGMATIC_SINKHOLE	20148
	Magmatic Sinkhole	|5|R
	Instant
	Delve (Each card you exile from your graveyard while casting this spell pays for |1.)
	~ deals 5 damage to target creature or planeswalker.
	*/

	/* CARD_ID_MARIT_LAGES_SLUMBER	20149
	Marit Lage's Slumber	|1|U
	Legendary Snow Enchantment
	Whenever ~ or another snow permanent enters the battlefield under your control, scry 1.
	At the beginning of your upkeep, if you control ten or more snow permanents, sacrifice ~. If you do, create ~ Lage, a legendary 20/20 |Sblack Avatar creature token with flying and indestructible.
	*/

	/* CARD_ID_MARTYRS_SOUL	20150
	Martyr's Soul	|2|W
	Creature - Spirit Soldier 3/2
	Convoke (Your creatures can help cast this spell. Each creature you tap while casting this spell pays for |1 or one mana of that creature's color.)
	When ~ enters the battlefield, if you control no tapped lands, put two +1/+1 counters on it.
	*/

	/* CARD_ID_MIND_RAKE	20151
	Mind Rake	|2|B
	Sorcery
	Target player discards two cards.
	Overload |1|B (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.")
	*/

int card_mirrodin_besieged(int player, int card, event_t event){
	/*
	CARD_ID_MIRRODIN_BESIEGED	20152
	Mirrodin Besieged	|2|U
	Enchantment
	As ~ enters the battlefield, choose Mirran or Phyrexian.
	* Mirran - Whenever you cast an artifact spell, create a 1/1 colorless Myr artifact creature token.
	* Phyrexian - At the beginning of your end step, draw a card, then discard a card. Then if there are fifteen or more artifact cards in your graveyard, target opponent loses the game.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int result = do_dialog(player, player, card, -1, -1, " Mirran\n Phyrexian", get_hand_sum(player, TYPE_ARTIFACT) > count_graveyard_by_type(player, TYPE_ARTIFACT) ? 0 : 1);
			get_card_instance(player, card)->targets[1].player = result;
	}
	card_instance_t* instance = get_card_instance(player, card);

	if( instance->targets[1].player == 0 ){
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ARTIFACT, NULL, player, card);	

		if( event == EVENT_SP_ABILITY ){ 
			generate_token_by_id(player, card, CARD_ID_MYR);
		}
	}

	if( instance->targets[1].player == 1 && current_turn == player && eot_trigger(player, card, event) ){
		draw_a_card(player);
		discard(player, 0, player);
		if( count_graveyard_by_type(player, TYPE_ARTIFACT) >= 15 ){
			target_opponent(player, card);
			lose_the_game(instance->targets[0].player);
		}
	}

	return global_enchantment(player, card, event);
}

int card_mist_syndicate_naga(int player, int card, event_t event){
	/*
	CARD_ID_MIST_SYNDICATE_NAGA	20153
	Mist-Syndicate Naga	|2|U
	Creature - Naga Ninja 3/1
	Ninjutsu |2|U (|2|U, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	Whenever ~ deals combat damage to a player, create a token that's a copy of ~.
	*/
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER) ){
		copy_token(player, card, player, card);
	}

	return ninjutsu(player, card, event, MANACOST_XU(2, 1), CARD_ID_MIST_SYNDICATE_NAGA);
}

	/* CARD_ID_MOB	20154
	Mob	|4|B
	Instant
	Convoke (Your creatures can help cast this spell. Each creature you tap while casting this spell pays for |1 or one mana of that creature's color.)
	Destroy target creature.
	*/

int card_moonblade_shinobi(int player, int card, event_t event){
	/*
	CARD_ID_MOONBLADE_SHINOBI	20155
	Moonblade Shinobi	|3|U
	Creature - Human Ninja 3/2
	Ninjutsu |2|U (|2|U, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	Whenever ~ deals combat damage to a player, create a 1/1 |Sblue Illusion creature token with flying.
	*/
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ILLUSION_TOKEN, &token);
		token.pow = token.tou = 1;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
	}

	return ninjutsu(player, card, event, MANACOST_XU(2, 1), CARD_ID_MOONBLADE_SHINOBI);
}

int card_morophon_the_boundless(int player, int card, event_t event){
	/* CARD_ID_MOROPHON_THE_BOUNDLESS	20156
	Morophon, the Boundless	|7
	Legendary Creature - Shapeshifter 6/6
	Changeling (This card is every creature type.)
	As ~ enters the battlefield, choose a creature type.
	Spells of the chosen type you cast cost |W|U|B|R|G less to cast. This effect reduces only the amount of colored mana you pay.
	Other creatures you control of the chosen type get +1/+1.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		if( player == AI ){
			state_untargettable(player, card, 1);
		}
		get_card_instance( player, card )->info_slot = select_a_subtype(player, card);
		if( player == AI ){
			state_untargettable(player, card, 0);
		}
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && has_subtype(affected_card_controller, affected_card, get_card_instance( player, card )->info_slot) && ! is_humiliated(player, card, AL_STATIC) ){
		COST_WHITE--;
		COST_BLUE--;
		COST_BLACK--;
		COST_RED--;
		COST_GREEN--;
	}
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player && affected_card != card && ! is_humiliated(player, card, AL_STATIC) ){
		int subt = get_card_instance( player, card )->info_slot;
		if( subt >= SUBTYPE_MIN_CREATURE_SUBTYPE && subt <= SUBTYPE_MAX_USED_CREATURE_SUBTYPE ){
			if( in_play(affected_card_controller, affected_card) &&
				has_subtype(affected_card_controller, affected_card, subt) )
			{
				 event_result++;
			}
		}
	}
	return 0;
}

	/* CARD_ID_MOTHER_BEAR	20157
	Mother Bear	|1|G
	Creature - Bear 2/2
	|3|G|G, Exile ~ from your graveyard: Create two 2/2 |Sgreen Bear creature tokens. Activate this ability only any time you could cast a sorcery.
	*/

int suspend_only(int player, int card, event_t event, int turns, int colorless, int black, int blue, int green, int red, int white);	// time_spiral.c
int card_mox_tantalite(int player, int card, event_t event){
	/*
	CARD_ID_MOX_TANTALITE	20158
	Mox Tantalite	""
	Artifact
	Suspend 3-|0 (Rather than cast this card from your hand, pay |0 and exile it with three time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, cast it without paying its mana cost.)
	|T: Add one mana of any color.
	*/
  int rval = suspend_only(player, card, event, 3, MANACOST_X(0));

  return rval ? rval : artifact_mana_all_one_color(player, card, event, 1, 0);
}

	/* CARD_ID_MUNITIONS_EXPERT	20159
	Munitions Expert	|B|R
	Creature - Goblin 1/1
	Flash
	When ~ enters the battlefield, you may have it deal damage to target creature or planeswalker equal to the number of Goblins you control.
	*/

	/* CARD_ID_MURASA_BEHEMOTH	20160
	Murasa Behemoth	|4|G|G
	Creature - Beast 5/5
	Trample
	~ gets +3/+3 as long as there is a land card in your graveyard.
	*/

int card_natures_chant(int player, int card, event_t event){
	/*
	CARD_ID_NATURES_CHANT	20161
	Nature's Chant	|1|GW
	Instant
	Destroy target artifact or enchantment.
	*/
	hybrid(player, card, event);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

int card_ninja_of_the_new_moon(int player, int card, event_t event){
	/*
	CARD_ID_NINJA_OF_THE_NEW_MOON	20162
	Ninja of the New Moon	|3|B|B
	Creature - Spirit Ninja 6/3
	Ninjutsu |3|B (|3|B, Return an unblocked attacker you control to hand: Put this card onto the battlefield from your hand tapped and attacking.)
	*/
	return ninjutsu(player, card, event, MANACOST_XB(3, 1), CARD_ID_NINJA_OF_THE_NEW_MOON);
}

	/* CARD_ID_NURTURING_PEATLAND	20163
	Nurturing Peatland	""
	Land
	|T, Pay 1 life: Add |B or |G.
	|1, |T, Sacrifice ~: Draw a card.
	*/

	/* CARD_ID_ON_THIN_ICE	20164
	On Thin Ice	|W
	Snow Enchantment - Aura
	Enchant snow land you control
	When ~ enters the battlefield, exile target creature an opponent controls until ~ leaves the battlefield.
	*/

	/* CARD_ID_ONEIROPHAGE	20165 => Lorescale Coatl
	Oneirophage	|3|U
	Creature - Squid Illusion 1/2
	Flying
	Whenever you draw a card, put a +1/+1 counter on ~.
	*/

	/* CARD_ID_ORCISH_HELLRAISER	20166
	Orcish Hellraiser	|1|R
	Creature - Orc Warrior 3/2
	Echo |R (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ dies, it deals 2 damage to target player or planeswalker.
	*/

	/* CARD_ID_ORE_SCALE_GUARDIAN	20167
	Ore-Scale Guardian	|5|R|R
	Creature - Dragon 4/4
	This spell costs |1 less to cast for each land card in your graveyard.
	Flying, haste
	*/

	/* CARD_ID_PASHALIK_MONS	20168
	Pashalik Mons	|2|R
	Legendary Creature - Goblin Warrior 2/2
	Whenever ~ or another Goblin you control dies, ~ deals 1 damage to any target.
	|3|R, Sacrifice a Goblin: Create two 1/1 |Sred Goblin creature tokens.
	*/

	/* CARD_ID_PHANTASMAL_FORM	20169
	Phantasmal Form	|2|U
	Instant
	Until end of turn, up to two target creatures each have base power and toughness 3/3, gain flying, and become |Sblue Illusions in addition to their other colors and types.
	Draw a card.
	*/

	/* CARD_ID_PHANTOM_NINJA	20170	-> Latch Seeker 0x2005b0b
	Phantom Ninja	|1|U|U
	Creature - Illusion Ninja 2/2
	~ can't be blocked.
	*/

int card_plague_engineer(int player, int card, event_t event){
	/*
	CARD_ID_PLAGUE_ENGINEER	20171
	Plague Engineer	|2|B
	Creature - Carrier 2/2
	Deathtouch
	As ~ enters the battlefield, choose a creature type.
	Creatures of the chosen type your opponents control get -1/-1.
	*/
	deathtouch(player, card, event);
	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		instance->info_slot = select_a_subtype(player, card);
	}

	boost_creature_type(player, card, event, instance->info_slot, -1, -1, 0, BCT_OPPONENT_ONLY);

	return 0;
}

static int sac_at_eot(int player, int card, event_t event){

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
							kill_card(p, c, KILL_SACRIFICE);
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
int card_planebound_accomplice(int player, int card, event_t event){
	/*
	CARD_ID_PLANEBOUND_ACCOMPLICE	20172
	Planebound Accomplice	|2|R
	Creature - Human Wizard 1/3
	|R: You may put a planeswalker card from your hand onto the battlefield. Sacrifice it at the beginning of the next end step.
	*/
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TARGET_TYPE_PLANESWALKER, "Select a planeswalker card.");
		int result = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		if( result > -1 ){
			create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &sac_at_eot, player, result);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
}

int card_pondering_mage(int player, int card, event_t event){
	/*
	CARD_ID_PONDERING_MAGE	20173
	Pondering Mage	|3|U|U
	Creature - Human Wizard 3/4
	When ~ enters the battlefield, look at the top three cards of your library, then put them back in any order. You may shuffle your library. Draw a card.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int ai_choice = 0; // Shuffle
		if( IS_AI(player) ){
			int lands_found = 0;
			int to_rearrange = MIN(3, count_deck(player));
			int i;
			for(i=0; i<to_rearrange; i++){
				if( is_what(-1, deck_ptr[player][i], TYPE_LAND) ){
					lands_found++;
				}
			}
			int land_in_play = count_subtype(player, TYPE_LAND, -1);
			test_definition_t test;
			default_test_definition(&test, TYPE_LAND);
			test.zone = TARGET_ZONE_HAND;
			int lands_in_hand = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
			if( (land_in_play + lands_in_hand) < 3 && lands_found ){
				ai_choice = 1; //No shuffle
			}
			if( (land_in_play + lands_in_hand) >= 6 && lands_found > 1 ){
				ai_choice = 1;
			}
		}
		rearrange_top_x(player, player, 3);
		if( do_dialog(player, player, card, -1, -1, " Shuffle\n Pass", ai_choice) == 0 ){
			shuffle(player);
		}
		draw_cards(player, 1);
	}
	return 0;
}

int card_prismatic_vista(int player, int card, event_t event){
	/*
	CARD_ID_PRISMATIC_VISTA	20174
	Prismatic Vista	""
	Land
	|T, Pay 1 life, Sacrifice ~: Search your library for a basic land card, put it onto the battlefield, then shuffle your library.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( ! IS_GAA_EVENT(event) ){
		if( mana_colors_added[player] )
			return mana_producer(player, card, event);
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_colors_added[player] )
			return mana_producer(player, card, event);
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 1, NULL, NULL);
	}

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_ABILITY
	};

	if(event == EVENT_ACTIVATE ){
		if( (life[player] > 6) ){
			ai_modifier+=1000;
		}
		if( mana_colors_added[player] ){
			int choice = CHOICE_MANA;
			if( ! paying_mana() &&
				generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 1, NULL, NULL) )
			{
				choice = CHOICE_ABILITY;
			}
			instance->info_slot = choice;
			if( choice == CHOICE_ABILITY && ! IS_AI(player) ){
				choice = DIALOG(player, card, event, DLG_RANDOM,
								"Get mana", 1, 1,
								"Fetch", 1, 1);
				if( ! choice ){
					spell_fizzled = 1;
					return 0;
				}
			}
			if( choice == CHOICE_MANA ){
				mana_producer(player, card, event);
			}
			if( choice == CHOICE_ABILITY ){
				generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 1, NULL, NULL);
			}
		}
		else{
			instance->info_slot = CHOICE_ABILITY;
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 1, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_ABILITY ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land");
			this_test.subtype = SUBTYPE_BASIC;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_putrid_goblin(int player, int card, event_t event){
	/* CARD_ID_PUTRID_GOBLIN	20175
	Putrid Goblin	|1|B
	Creature - Zombie Goblin 2/2
	Persist (When this creature dies, if it had no -1/-1 counters on it, return it to the battlefield under its owner's control with a -1/-1 counter on it.)
	*/
	persist(player, card, event);
	return 0;
}

	/* CARD_ID_PYROPHOBIA	20176
	Pyrophobia	|1|R
	Sorcery
	~ deals 3 damage to target creature. Cowards can't block this turn.
	*/

	/* CARD_ID_QUAKEFOOT_CYCLOPS	20177
	Quakefoot Cyclops	|4|R
	Creature - Cyclops 4/4
	When ~ enters the battlefield, up to two target creatures can't block this turn.
	Cycling |1|R (|1|R, Discard this card: Draw a card.)
	When you cycle ~, target creature can't block this turn.
	*/

	/* CARD_ID_RAIN_OF_REVELATION	20178 => 0x2003612 card_sift
	Rain of Revelation	|3|U
	Instant
	Draw three cards, then discard a card.
	*/

int card_ranger_captain_of_eos(int player, int card, event_t event){
	/*
	CARD_ID_RANGER_CAPTAIN_OF_EOS	20179
	Ranger-Captain of Eos	|1|W|W
	Creature - Human Soldier 3/3
	When ~ enters the battlefield, you may search your library for a creature card with converted mana cost 1 or less, reveal it, put it into your hand, then shuffle your library.
	Sacrifice ~: Your opponents can't cast noncreature spells this turn.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature with CMC 1 or less");
		this_test.cmc = 2;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION )
		target_player_cant_cast_type(player, card, 1-player, TYPE_ENCHANTMENT | TYPE_ARTIFACT | TYPE_SPELL | TARGET_TYPE_PLANESWALKER);

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

	/* CARD_ID_RANK_OFFICER	20180
	Rank Officer	|3|B
	Creature - Zombie Soldier 3/1
	When ~ enters the battlefield, you may discard a card. If you do, create a 2/2 |Sblack Zombie creature token.
	|1|B, |T, Exile a creature card from your graveyard: Each opponent loses 2 life.
	*/

int card_ransack_the_lab(int player, int card, event_t event){
	/* CARD_ID_RANSACK_THE_LAB	20181
	Ransack the Lab	|1|B
	Sorcery
	Look at the top three cards of your library. Put one of them into your hand and the rest into your graveyard.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		reveal_top_cards_of_library_and_choose_type(player, card, player, 3, 1, TUTOR_HAND, 0, TUTOR_GRAVE, 0, TYPE_ANY);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/* CARD_ID_RAVENOUS_GIANT	20182 => 0x200c221 card_juzam_djinn
	Ravenous Giant	|2|R|R
	Creature - Giant 5/5
	At the beginning of your upkeep, ~ deals 1 damage to you.
	*/

	/* CARD_ID_REAP_THE_PAST	20183
	Reap the Past	|X|R|G
	Sorcery
	Return X cards at random from your graveyard to your hand. Exile ~.
	*/

	/* CARD_ID_RECRUIT_THE_WORTHY	20184
	Recruit the Worthy	|W
	Instant
	Buyback |3 (You may pay an additional |3 as you cast this spell. If you do, put this card into your hand as it resolves.)
	Create a 1/1 |Swhite Soldier creature token.
	*/

	/* CARD_ID_REPROBATION	20185
	Reprobation	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature loses all abilities and is a Coward creature with base power and toughness 0/1. (It keeps all supertypes but loses all other types and creature types.)
	*/

	/* CARD_ID_RETURN_FROM_EXTINCTION	20186 (== Raise the Draugr from Kaldheim, but that's not in)
	Return from Extinction	|1|B
	Sorcery
	Choose one -
	* Return target creature card from your graveyard to your hand.
	* Return two target creature cards that share a creature type from your graveyard to your hand.
	*/

	/* CARD_ID_RHOX_VETERAN	20187
	Rhox Veteran	|3|W
	Creature - Rhino Soldier 2/4
	Battle cry (Whenever this creature attacks, each other attacking creature gets +1/+0 until end of turn.)
	Whenever ~ attacks, tap target creature an opponent controls.
	*/

	/* CARD_ID_RIME_TENDER	20188
	Rime Tender	|1|G
	Snow Creature - Human Druid 2/2
	|T: Untap another target snow permanent.
	*/

	/* CARD_ID_ROTWIDOW_PACK	20189
	Rotwidow Pack	|2|B|G
	Creature - Spider 2/4
	Reach
	|3|B|G, Exile a creature card from your graveyard: Create a 1/2 |Sgreen Spider creature token with reach, then each opponent loses 1 life for each Spider you control.
	*/

	/* CARD_ID_RUINATION_RIOTER	20190
	Ruination Rioter	|R|G
	Creature - Human Berserker 2/2
	When ~ dies, you may have it deal damage to any target equal to the number of land cards in your graveyard.
	*/

	/* CARD_ID_SADDLED_RIMESTAG	20191
	Saddled Rimestag	|1|G
	Snow Creature - Elk 2/2
	~ gets +2/+2 as long as you had another creature enter the battlefield under your control this turn.
	*/

	/* CARD_ID_SADISTIC_OBSESSION	20192
	Sadistic Obsession	|3|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature has "|B, |T: Put a -1/-1 counter on target creature."
	*/

	/* CARD_ID_SAVAGE_SWIPE	20193
	Savage Swipe	|G
	Sorcery
	Target creature you control gets +2/+2 until end of turn if its power is 2. Then it fights target creature you don't control. (Each deals damage equal to its power to the other.)
	*/

	/* CARD_ID_SCALE_UP	20194
	Scale Up	|G
	Sorcery
	Until end of turn, target creature you control becomes a |Sgreen Wurm with base power and toughness 6/4.
	Overload |4|G|G (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.")
	*/

	/* CARD_ID_SCOUR_ALL_POSSIBILITIES	20195
	Scour All Possibilities	|1|U
	Sorcery
	Scry 2, then draw a card.
	Flashback |4|U (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/

	/* CARD_ID_SCRAPYARD_RECOMBINER	20196
	Scrapyard Recombiner	|3
	Artifact Creature - Construct 0/0
	Modular 2 (This creature enters the battlefield with two +1/+1 counters on it. When it dies, you may put its +1/+1 counters on target artifact creature.)
	|T, Sacrifice an artifact: Search your library for a Construct card, reveal it, put it into your hand, then shuffle your library.
	*/

static int scuttling_sliver_shared_ability(int player, int card, event_t event){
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

		if( event == EVENT_RESOLVE_ACTIVATION ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}

		return shared_sliver_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
	}

	return 0;
}
int card_scuttling_sliver(int player, int card, event_t event){
	/* CARD_ID_SCUTTLING_SLIVER	20197
	Scuttling Sliver	|2|U
	Creature - Sliver Trilobite 2/2
	Sliver creatures you control have "|2: Untap this creature."
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int legacy = create_legacy_activate(player, card, &scuttling_sliver_shared_ability);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[1].player = player;
		instance->targets[1].card = card;
		instance->number_of_targets = 1;
	}

	return slivercycling(player, card, event);
}

	/* CARD_ID_SEASONED_PYROMANCER	20198
	Seasoned Pyromancer	|1|R|R
	Creature - Human Shaman 2/2
	When ~ enters the battlefield, discard two cards, then draw two cards. For each nonland card discarded this way, create a 1/1 |Sred Elemental creature token.
	|3|R|R, Exile ~ from your graveyard: Create two 1/1 |Sred Elemental creature tokens.
	*/

	/* CARD_ID_SEGOVIAN_ANGEL	20199
	Segovian Angel	|W
	Creature - Angel 1/1
	Flying, vigilance
	*/

int card_serra_the_benevolent(int player, int card, event_t event){
	/*
	CARD_ID_SERRA_THE_BENEVOLENT	20200
	Serra the Benevolent	|2|W|W
	Legendary Planeswalker - Serra (4)
	+2: Creatures you control with flying get +1/+1 until end of turn.
	-3: Create a 4/4 |Swhite Angel creature token with flying and vigilance.
	-6: You get an emblem with "If you control a creature, damage that would reduce your life total to less than 1 reduces it to 1 instead."
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.keyword = KEYWORD_FLYING;

	enum{
		CHOICE_PUMP = 1,
		CHOICE_ANGEL,
		CHOICE_EMBLEM,
	};

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int p3 = check_battlefield_for_id(player, CARD_ID_SERRA_THE_BENEVOLENT_EMBLEM) ? -20 : 20;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Pump flyers", 		1, 	5, 		+2,
							"Angel", 			1, 	10, 	-3,
							"Emblem", 			1, 	p3, 	-6);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_PUMP ){
			pump_creatures_until_eot_merge_pt(player, card, player, 1, 1, &test);
		}

		if( choice == CHOICE_ANGEL ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ANGEL, &token);
			token.s_key_plus = SP_KEYWORD_VIGILANCE;
			generate_token(&token);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_SERRA_THE_BENEVOLENT_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 4);
}
int card_serra_the_benevolent_emblem(int player, int card, event_t event){
	/*
	CARD_ID_SERRA_THE_BENEVOLENT_EMBLEM	20201
	Serra the Benevolent Emblem	""(null-expansion)
	Emblem - Serra
	If you control a creature, damage that would reduce your life total to less than 1 reduces it to 1 instead.
	*/
  card_instance_t* damage;
  if (event == EVENT_DAMAGE_REDUCTION
	  && event_result < 1
	  && (damage = get_card_instance(affected_card_controller, affected_card))
	  && damage->damage_target_player == player && damage->damage_target_card == -1
	  && creature_count[player] > 0)
	event_result = MIN(1, life[player]);	// If life already below 1, then neither increase nor decrease it

  if (event == EVENT_SHOULD_AI_PLAY && in_play(player, card) && creature_count[player] > 0)
	{
	  if (player == AI)
		ai_modifier += 480;
	  else
		ai_modifier -= 480;
	}

  return 0;
}

	/* CARD_ID_SETTLE_BEYOND_REALITY	20202
	Settle Beyond Reality	|4|W
	Sorcery
	Choose one or both -
	* Exile target creature you don't control.
	* Exile target creature you control, then return it to the battlefield under its owner's control.
	*/

	/* CARD_ID_SHATTER_ASSUMPTIONS	20203
	Shatter Assumptions	|1|B|B
	Sorcery
	Choose one -
	* Target opponent reveals their hand and discards all colorless nonland cards.
	* Target opponent reveals their hand and discards all multicolored cards.
	*/

int card_shenanigans(int player, int card, event_t event){
	/*
	CARD_ID_SHENANIGANS	20204
	Shenanigans	|1|R
	Sorcery
	Destroy target artifact.
	Dredge 1 (If you would draw a card, instead you may put exactly one card from the top of your library into your graveyard. If you do, return this card from your graveyard to your hand. Otherwise, draw a card.)
	*/
	if( event == EVENT_DREDGE ){
		return 1;
	}
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
}

	/* CARD_ID_SILENT_CLEARING	20205
	Silent Clearing	""
	Land
	|T, Pay 1 life: Add |W or |B.
	|1, |T, Sacrifice ~: Draw a card.
	*/

	/* CARD_ID_SILUMGAR_SCAVENGER	20206
	Silumgar Scavenger	|4|B
	Creature - Zombie Bird 2/3
	Flying
	Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
	Whenever another creature you control dies, put a +1/+1 counter on ~. It gains haste until end of turn if it exploited that creature.
	*/

int card_sisay_weatherlight_captain(int player, int card, event_t event){
	/*
	CARD_ID_SISAY_WEATHERLIGHT_CAPTAIN	20207
	Sisay, Weatherlight Captain	|2|W
	Legendary Creature - Human Soldier 2/2
	~ gets +1/+1 for each color among other legendary permanents you control.
	|W|U|B|R|G: Search your library for a legendary permanent card with converted mana cost less than ~'s power, put that card onto the battlefield, then shuffle your library.
	*/
	check_legend_rule(player, card, event);
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		unsigned int colors = 0;
		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && c != card && in_play(p, c) && is_what(p, c, TYPE_PERMANENT) && is_legendary(p, c) ){
										colors |= (get_color(p, c) & COLOR_TEST_ANY_COLORED);
									}
								};
		);
		event_result += num_bits_set(colors);
	}
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION  ){
		char buffer[75];
		scnprintf(buffer, 75, "Select a legendary permanent card with converted mana cost %d or less", get_power(player, card));

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, buffer);
		this_test.subtype = SUBTYPE_LEGEND;
		this_test.cmc = get_power(player, card) + 1;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_DECK_SEARCHER, 0, 1, 1, 1, 1, 1, 0, NULL, NULL);
}

	/* CARD_ID_SLING_GANG_LIEUTENANT	20208
	Sling-Gang Lieutenant	|3|B
	Creature - Goblin 1/1
	When ~ enters the battlefield, create two 1/1 |Sred Goblin creature tokens.
	Sacrifice a Goblin: Target player loses 1 life and you gain 1 life.
	*/

int card_smiting_helix(int player, int card, event_t event){
	/* CARD_ID_SMITING_HELIX	20209
	Smiting Helix	|3|B
	Sorcery
	~ deals 3 damage to any target and you gain 3 life.
	Flashback |R|W (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/
	if( IS_GAB_EVENT(event) ){
		if( event == EVENT_PAY_FLASHBACK_COSTS )
			ai_modifier += (life[player] < 6 ? 48 : 24);
		return do_flashback(player, card, event, MANACOST_RW(1, 1));
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (life[player] < 6 ? 48 : 24);
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
			gain_life(player, 3);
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

	/* CARD_ID_SMOKE_SHROUD	20210
	Smoke Shroud	|1|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and has flying.
	When a Ninja enters the battlefield under your control, you may return ~ from your graveyard to the battlefield attached to that creature.
	*/

	/* CARD_ID_SOUL_STRIKE_TECHNIQUE	20211
	Soul-Strike Technique	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and has vigilance.
	When enchanted creature dies, manifest the top card of your library. (Put it onto the battlefield face down as a 2/2 creature. Turn it face up any time for its mana cost if it's a creature card.)
	*/

int card_soulherder(int player, int card, event_t event){
	/*
	CARD_ID_SOULHERDER	20212
	Soulherder	|1|W|U
	Creature - Spirit 1/1
	Whenever a creature is exiled from the battlefield, put a +1/+1 counter on ~.
	At the beginning of your end step, you may exile another target creature you control, then return that card to the battlefield under its owner's control.
	*/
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
				blink_effect(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}
	if( trigger_condition == TRIGGER_LEAVE_PLAY && affect_me(player, card) && reason_for_trigger_controller == player && get_card_instance(trigger_cause_controller, trigger_cause)->kill_code == KILL_EXILE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test_leaves_play(player, card, event, ANYBODY, &test, 1, 1);
	}
	if( event == EVENT_LEAVES_PLAY_ABILITY )
		add_1_1_counter(player, card, player, card);

	return 0;
}

	/* CARD_ID_SPELL_SNUFF	20213
	Spell Snuff	|1|U|U
	Instant
	Counter target spell.
	Fateful hour - If you have 5 or less life, draw a card.
	*/

	/* CARD_ID_SPINEHORN_MINOTAUR	20214
	Spinehorn Minotaur	|2|R
	Creature - Minotaur Berserker 2/3
	As long as you've drawn two or more cards this turn, ~ has double strike.
	*/


int spiteful_sliver_legacy(int player, int card, event_t event){
	card_instance_t* inst;
	int p, c;
	if( trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && (inst = get_card_instance(player, card)) != NULL &&
		get_card_instance((p = inst->damage_target_player), (c = inst->damage_target_card)) != NULL &&
		reason_for_trigger_controller == p ){
		if(event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			target_definition_t td;
			default_target_definition(p, c, &td, TARGET_TYPE_PLANESWALKER);
			td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
			td.allow_cancel = 0;

			card_instance_t *aff = get_card_instance(p, c);

			if( can_target(&td) && new_pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER", 0, 0) ){
				damage_creature(aff->targets[0].player, aff->targets[0].card, inst->targets[9].card, p, c);
			}
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_spiteful_sliver(int player, int card, event_t event){
	/* CARD_ID_SPITEFUL_SLIVER	20215
	Spiteful Sliver	|2|R
	Creature - Sliver 2/2
	Sliver creatures you control have "Whenever this creature is dealt damage, it deals that much damage to target player or planeswalker."
	*/
	if( event == EVENT_DEAL_DAMAGE ){
		card_instance_t* damage = damage_being_dealt(event);
		int p, c;

		if (damage && (p = damage->damage_target_player) == player && (c = damage->damage_target_card) != -1
			  && is_what(p, c, TYPE_CREATURE) && has_subtype(p, c, SUBTYPE_SLIVER)
			  && !is_humiliated(p, c, AL_TRIG)
		){
			int legacy = create_targetted_legacy_effect(p, c, &spiteful_sliver_legacy, p, c);
			get_card_instance(player, legacy)->targets[9].card = damage->info_slot;
		}
	}

	return slivercycling(player, card, event);
}

	/* CARD_ID_SPLICERS_SKILL	20216
	Splicer's Skill	|2|W
	Sorcery
	Create a 3/3 colorless Golem artifact creature token.
	Splice onto instant or sorcery |3|W (As you cast an instant or sorcery spell, you may reveal this card from your hand and pay its splice cost. If you do, add this card's effects to that spell.)
	*/

int card_springbloom_druid(int player, int card, event_t event){
	/*
	CARD_ID_SPRINGBLOOM_DRUID	20217
	Springbloom Druid	|2|G
	Creature - Elf Druid 1/1
	When ~ enters the battlefield, you may sacrifice a land. If you do, search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle your library.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test_sac;
		new_default_test_definition(&test_sac, TYPE_LAND, "Select a land to sacrifice.");
		if( !new_sacrifice(player, card, player, 0, &test_sac) )
			return 0;
		tutor_basic_lands(player, TUTOR_PLAY_TAPPED, 2);
	}
	return 0;
}

	/* CARD_ID_STIRRING_ADDRESS	20218
	Stirring Address	|1|W
	Instant
	Target creature you control gets +2/+2 until end of turn.
	Overload |5|W (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.")
	*/

	/* CARD_ID_STREAM_OF_THOUGHT	20219
	Stream of Thought	|U
	Sorcery
	Target player puts the top four cards of their library into their graveyard. You shuffle up to four cards from your graveyard into your library.
	Replicate |2|U|U (When you cast this spell, copy it for each time you paid its replicate cost. You may choose new targets for the copies.)
	*/

	/* CARD_ID_STRING_OF_DISAPPEARANCES	20220
	String of Disappearances	|U
	Instant
	Return target creature to its owner's hand. Then that creature's controller may pay |U|U. If the player does, they may copy this spell and may choose a new target for that copy.
	*/

	/* CARD_ID_SUNBAKED_CANYON	20221
	Sunbaked Canyon	""
	Land
	|T, Pay 1 life: Add |R or |W.
	|1, |T, Sacrifice ~: Draw a card.
	*/

int card_sword_of_sinew_and_steel(int player, int card, event_t event){
	/* CARD_ID_SWORD_OF_SINEW_AND_STEEL	20222
	Sword of Sinew and Steel	|3
	Artifact - Equipment
	Equipped creature gets +2/+2 and has protection from |Sblack and from |Sred.
	Whenever equipped creature deals combat damage to a player, destroy up to one target planeswalker and up to one target artifact.
	Equip |2
	*/
	int packets;
	if ((packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER))){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TARGET_TYPE_PLANESWALKER);
		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_ARTIFACT);
		td1.allow_cancel = td2.allow_cancel = 1;

		card_instance_t* instance = get_card_instance(player, card);

		for (; packets > 0; --packets)
		{
			instance->number_of_targets = 0;
			if (can_target(&td1) && new_pick_target(&td1, "TARGET_PLANESWALKER", 0, 0))
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			instance->number_of_targets = 0;
			if (can_target(&td2) && new_pick_target(&td2, "TARGET_ARTIFACT", 0, 0))
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}

	}

	return vanilla_equipment(player, card, event, 2, 2, 2, (get_sleighted_protection(player, card, KEYWORD_PROT_BLACK) |
							get_sleighted_protection(player, card, KEYWORD_PROT_RED)), 0);
}

int card_sword_of_truth_and_justice(int player, int card, event_t event){
	/* CARD_ID_SWORD_OF_TRUTH_AND_JUSTICE	20223
	Sword of Truth and Justice	|3
	Artifact - Equipment
	Equipped creature gets +2/+2 and has protection from |Swhite and from |Sblue.
	Whenever equipped creature deals combat damage to a player, put a +1/+1 counter on a creature you control, then proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.)
	Equip |2
	*/
	int packets;
	if ((packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER))){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		for (; packets > 0; --packets)
		{
			instance->number_of_targets = 0;
			if (can_target(&td) && pick_target(&td, "ASHNODS_BATTLEGEAR"))
				add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
			proliferate(player, card);
		}

	}

	return vanilla_equipment(player, card, event, 2, 2, 2, (get_sleighted_protection(player, card, KEYWORD_PROT_BLUE) |
							get_sleighted_protection(player, card, KEYWORD_PROT_WHITE)), 0);
}

	/* CARD_ID_TALISMAN_OF_CONVICTION	20224
	Talisman of Conviction	|2
	Artifact
	|T: Add |C.
	|T: Add |R or |W. ~ deals 1 damage to you.
	*/

	/* CARD_ID_TALISMAN_OF_CREATIVITY	20225
	Talisman of Creativity	|2
	Artifact
	|T: Add |C.
	|T: Add |U or |R. ~ deals 1 damage to you.
	*/

	/* CARD_ID_TALISMAN_OF_CURIOSITY	20226
	Talisman of Curiosity	|2
	Artifact
	|T: Add |C.
	|T: Add |G or |U. ~ deals 1 damage to you.
	*/

	/* CARD_ID_TALISMAN_OF_HIERARCHY	20227
	Talisman of Hierarchy	|2
	Artifact
	|T: Add |C.
	|T: Add |W or |B. ~ deals 1 damage to you.
	*/

	/* CARD_ID_TALISMAN_OF_RESILIENCE	20228
	Talisman of Resilience	|2
	Artifact
	|T: Add |C.
	|T: Add |B or |G. ~ deals 1 damage to you.
	*/

int card_tectonic_reformation(int player, int card, event_t event){
	/* CARD_ID_TECTONIC_REFORMATION	20229
	Tectonic Reformation	|1|R
	Enchantment
	Each land card in your hand has cycling |R.
	Cycling |2 (|2, Discard this card: Draw a card.)
	*/
	if( IS_ACTIVATING_FROM_HAND(event) ){
		return us_cycling(player, card, event);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int np = check_battlefield_for_id(player, CARD_ID_NEW_PERSPECTIVES) && hand_count[player] >= 7;
		return ( check_hand_for_type(player, card, TYPE_LAND) && np ? 1 : has_mana(player, COLOR_RED, 1) );
	}
	else if( event == EVENT_ACTIVATE ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to cycle");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
		int np = check_battlefield_for_id(player, CARD_ID_NEW_PERSPECTIVES) && hand_count[player] >= 7;
		charge_mana(player, COLOR_RED, np ? 0 : 1);
		if( spell_fizzled != 1 ){
			discard_card(player, selected);
		}
	}
	else if( event == EVENT_RESOLVE_ACTIVATION && spell_fizzled != 1 ){
		draw_a_card(player);
	}

	return global_enchantment(player, card, event);
}

int tempered_sliver_legacy(int player, int card, event_t event){
	card_instance_t* inst;
	int p, c;
	if( trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && (inst = in_play(player, card)) != NULL &&
		in_play((p = inst->damage_target_player), (c = inst->damage_target_card)) != NULL &&
		reason_for_trigger_controller == p ){
		if(event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			add_1_1_counter(p, c, p, c);
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_tempered_sliver(int player, int card, event_t event){
	/* CARD_ID_TEMPERED_SLIVER	20230
	Tempered Sliver	|2|G
	Creature - Sliver 2/2
	Sliver creatures you control have "Whenever this creature deals combat damage to a player, put a +1/+1 counter on it."
	*/
	if( event == EVENT_DEAL_DAMAGE ){
		card_instance_t* damage = combat_damage_being_dealt(event);
		int p, c;

		if( damage &&
			(p = damage->damage_source_player) == player && (c = damage->damage_source_card) != -1 && damage->info_slot > 0 &&
			damage->damage_target_card == -1 && !check_special_flags(p, c, SF_ATTACKING_PWALKER) &&
			is_what(p, c, TYPE_CREATURE) && has_subtype(p, c, SUBTYPE_SLIVER) &&
			! is_humiliated(player, card, AL_STATIC) && ! is_humiliated(p, c, AL_TRIG)
		){
			create_targetted_legacy_effect(p, c, &tempered_sliver_legacy, p, c);
		}
	}

	return slivercycling(player, card, event);
}

int card_the_first_sliver(int player, int card, event_t event){
	/*
	CARD_ID_THE_FIRST_SLIVER	20231
	The First Sliver	|W|U|B|R|G
	Legendary Creature - Sliver 7/7
	Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
	Sliver spells you cast have cascade.
	*/
	check_legend_rule(player, card, event);
	cascade(player, card, event);
	if( event == EVENT_CAST_SPELL && in_play(player, card) && affected_card_controller == player && has_subtype(affected_card_controller, affected_card, SUBTYPE_SLIVER) && ! is_token(affected_card_controller, affected_card) && ! check_special_flags(affected_card_controller, affected_card, SF_NOT_CAST) && !(is_humiliated(player, card, AL_TRIG)) ){
		do_cascade(affected_card_controller, affected_card, -1);
	}
	return 0;
}

	/* CARD_ID_THORNADO	20232
	Thornado	|2|G
	Instant
	Destroy target creature with flying.
	Cycling |1|G (|1|G, Discard this card: Draw a card.)
	*/

int card_throatseeker(int player, int card, event_t event){
	/*
	CARD_ID_THROATSEEKER	20233
	Throatseeker	|2|B
	Creature - Vampire Ninja 3/2
	Unblocked attacking Ninjas you control have lifelink.
	*/
	if( event == EVENT_ABILITIES && affected_card_controller == player && has_subtype(affected_card_controller, affected_card, SUBTYPE_NINJA) && is_unblocked(affected_card_controller, affected_card) )
		lifelink(affected_card_controller, affected_card, event);

	return 0;
}

int retrace(int player, int card, event_t event, int id);	// eventide.c
int card_throes_of_chaos(int player, int card, event_t event){
	/*
	CARD_ID_THROES_OF_CHAOS	20234
	Throes of Chaos	|3|R
	Sorcery
	Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
	Retrace (You may cast this card from your graveyard by discarding a land card in addition to paying its other costs.)
	*/
	if( event == EVENT_CAN_CAST){
		return basic_spell(player, card, event);
	}

	cascade(player, card, event);

	if( event == EVENT_RESOLVE_SPELL )
		kill_card(player, card, KILL_DESTROY);

	return retrace(player, card, event, CARD_ID_THROES_OF_CHAOS);

}

	/* CARD_ID_THUNDERING_DJINN	20235
	Thundering Djinn	|3|U|R
	Creature - Djinn 3/4
	Flying
	Whenever ~ attacks, it deals damage to any target equal to the number of cards you've drawn this turn.
	*/

	/* CARD_ID_TREEFOLK_UMBRA	20236
	Treefolk Umbra	|2|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +0/+2 and assigns combat damage equal to its toughness rather than its power.
	Totem armor (If enchanted creature would be destroyed, instead remove all damage from it and destroy this Aura.)
	*/

	/* CARD_ID_TREETOP_AMBUSHER	20237
	Treetop Ambusher	|1|G
	Creature - Elf Berserker 2/1
	Dash |1|G (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.)
	Whenever ~ attacks, target creature you control gets +1/+1 until end of turn.
	*/

int card_tribute_mage(int player, int card, event_t event){
	/*
	CARD_ID_TRIBUTE_MAGE	20238
	Tribute Mage	|2|U
	Creature - Human Wizard 2/2
	When ~ enters the battlefield, you may search your library for an artifact card with converted mana cost 2, reveal that card, put it into your hand, then shuffle your library.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card with CMC 2");
		this_test.cmc = 2;
		this_test.cmc_flag = MATCH;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return 0;
}

	/* CARD_ID_TRUMPETING_HERD	20239
	Trumpeting Herd	|2|G|G
	Sorcery
	Create a 3/3 |Sgreen Elephant creature token.
	Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.)
	*/

	/* CARD_ID_TRUSTWORTHY_SCOUT	20240
	Trustworthy Scout	|1|W
	Creature - Human Scout 2/2
	|1|W, Exile ~ from your graveyard: Search your library for a card named ~, reveal it, put it into your hand, then shuffle your library.
	*/

	/* CARD_ID_TWIN_SILK_SPIDER	20241
	Twin-Silk Spider	|2|G
	Creature - Spider 1/2
	Reach
	When ~ enters the battlefield, create a 1/2 |Sgreen Spider creature token with reach.
	*/

	/* CARD_ID_TWISTED_REFLECTION	20242
	Twisted Reflection	|1|U
	Instant
	Choose one -
	* Target creature gets -6/-0 until end of turn.
	* Switch target creature's power and toughness until end of turn.
	Entwine |B (Choose both if you pay the entwine cost.)
	*/

	/* CARD_ID_UMEZAWAS_CHARM	20243
	Umezawa's Charm	|1|B
	Instant
	Choose one -
	* Target creature gets +2/+2 until end of turn.
	* Target creature gets -1/-1 until end of turn.
	* You gain 2 life.
	*/

	/* CARD_ID_UNBOUND_FLOURISHING	20244
	Unbound Flourishing	|2|G
	Enchantment
	Whenever you cast a permanent spell with a mana cost that contains |X, double the value of X.
	Whenever you cast an instant or sorcery spell or activate an ability, if that spell's mana cost or that ability's activation cost contains |X, copy that spell or ability. You may choose new targets for the copy.
	*/

	/* CARD_ID_UNDEAD_AUGUR	20245
	Undead Augur	|B|B
	Creature - Zombie Wizard 2/2
	Whenever ~ or another Zombie you control dies, you draw a card and you lose 1 life.
	*/

	/* CARD_ID_UNIVERSAL_AUTOMATON	20246 => 0x401000 vanilla
	Universal Automaton	|1
	Artifact Creature - Shapeshifter 1/1
	Changeling (This card is every creature type.)
	*/

	/* CARD_ID_UNSETTLED_MARINER	20247
	Unsettled Mariner	|W|U
	Creature - Shapeshifter 2/2
	Changeling (This card is every creature type.)
	Whenever you or a permanent you control becomes the target of a spell or ability an opponent controls, counter that spell or ability unless its controller pays |1.
	*/

int card_urza_lord_high_artificer(int player, int card, event_t event){
	/*
	CARD_ID_URZA_LORD_HIGH_ARTIFICER	20248
	Urza, Lord High Artificer	|2|U|U
	Legendary Creature - Human Artificer 1/4
	When ~ enters the battlefield, create a 0/0 colorless Construct artifact creature token with "This creature gets +1/+1 for each artifact you control."
	Tap an untapped artifact you control: Add |U.
	|5: Shuffle your library, then exile the top card. Until end of turn, you may play that card without paying its mana cost.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CONSTRUCT, &token);
		token.pow = token.tou = 0;
		token.special_infos = 66;
		generate_token(&token);
	}
	if( event == EVENT_COUNT_MANA ){
		return tap_a_permanent_you_control_for_mana(player, card, event, TYPE_ARTIFACT, 0, COLOR_BLUE, 1);
	}
	if( !IS_GAA_EVENT(event) )
		return 0;
	enum{
		CHOICE_MANA = 1,
		CHOICE_DECK,
	};
	if( event == EVENT_CAN_ACTIVATE ){
		if( tap_a_permanent_you_control_for_mana(player, card, event, TYPE_ARTIFACT, 0, COLOR_BLUE, 1) )
			return 1;
		return generic_activated_ability(player, card, event, 0, MANACOST_X(5), 0, NULL, NULL);
	}
	if( event == EVENT_ACTIVATE ){
		card_instance_t* instance = get_card_instance(player, card);
		instance->info_slot = 0;
		int ab1 = tap_a_permanent_you_control_for_mana(player, card, EVENT_CAN_ACTIVATE, TYPE_ARTIFACT, 0, COLOR_BLUE, 1);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(5), 0, NULL, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Tap an artifact for mana", ab1, 1,
							"Cast from library", ab2, 5);
		if( !choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_MANA )
			return tap_a_permanent_you_control_for_mana(player, card, event, TYPE_ARTIFACT, 0, COLOR_BLUE, 1);
		if( choice == CHOICE_DECK )
			return generic_activated_ability(player, card, event, 0, MANACOST_X(5), 0, NULL, NULL);
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( get_card_instance(player, card)->info_slot == CHOICE_DECK ){
			shuffle(player);
			int *deck = deck_ptr[player];
			if( deck[0] != -1 ){
				int id = cards_data[deck[0]].id;
				rfg_card_in_deck( player, 0 );
				create_may_play_card_from_exile_effect(player, card, player, id, MPCFE_FOR_FREE | MPCFE_UNTIL_EOT);
			}
		}
	}
	return 0;
}

	/* CARD_ID_VALIANT_CHANGELING	20249
	Valiant Changeling	|5|W|W
	Creature - Shapeshifter 3/3
	This spell costs |1 less to cast for each creature type among creatures you control. This effect can't reduce the amount of mana this spell costs by more than |5.
	Changeling (This card is every creature type.)
	Double strike
	*/

	/* CARD_ID_VENGEFUL_DEVIL	20250
	Vengeful Devil	|1|R
	Creature - Devil 1/1
	Haste
	Morbid - |T: ~ deals 1 damage to any target. Activate this ability only if a creature died this turn.
	*/

	/* CARD_ID_VENOMOUS_CHANGELING	20251 => 0x2005bdd card_deadly_recluse
	Venomous Changeling	|2|B
	Creature - Shapeshifter 1/3
	Changeling (This card is every creature type.)
	Deathtouch
	*/

	/* CARD_ID_VESPERLARK	20252
	Vesperlark	|2|W
	Creature - Elemental 2/1
	Flying
	When ~ leaves the battlefield, return target creature card with power 1 or less from your graveyard to the battlefield.
	Evoke |1|W (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters the battlefield.)
	*/

	/* CARD_ID_VIASHINO_SANDSPRINTER	20253
	Viashino Sandsprinter	|1|R|R
	Creature - Viashino Warrior 4/1
	Trample, haste
	At the beginning of the end step, return ~ to its owner's hand. (Return it only if it's on the battlefield.)
	Cycling |R (|R, Discard this card: Draw a card.)
	*/

	/* CARD_ID_VOLATILE_CLAWS	20254
	Volatile Claws	|2|R
	Instant
	Until end of turn, creatures you control get +2/+0 and gain all creature types.
	*/

	/* CARD_ID_WALL_OF_ONE_THOUSAND_CUTS	20255
	Wall of One Thousand Cuts	|3|W|W
	Creature - Wall 3/5
	Defender, flying
	|W: ~ can attack this turn as though it didn't have defender.
	*/

	/* CARD_ID_WARTEYE_WITCH	20256
	Warteye Witch	|2|B
	Creature - Goblin Shaman 3/2
	Whenever ~ or another creature you control dies, scry 1.
	*/

	/* CARD_ID_WATCHER_FOR_TOMORROW	20257
	Watcher for Tomorrow	|1|U
	Creature - Human Wizard 2/1
	Hideaway (This creature enters the battlefield tapped. When it does, look at the top four cards of your library, exile one face down, then put the rest on the bottom of your library.)
	When ~ leaves the battlefield, put the exiled card into its owner's hand.
	*/

	/* CARD_ID_WATERLOGGED_GROVE	20258
	Waterlogged Grove	""
	Land
	|T, Pay 1 life: Add |G or |U.
	|1, |T, Sacrifice ~: Draw a card.
	*/

int card_weather_the_storm(int player, int card, event_t event){
	/* CARD_ID_WEATHER_THE_STORM	20259
	Weather the Storm	|1|G
	Instant
	You gain 3 life.
	Storm (When you cast this spell, copy it for each spell cast before it this turn.)
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		if( spell_fizzled != 1 && ! check_special_flags(player, card, SF_NOT_CAST) ){
			int i;
			for(i=0;i<get_storm_count();i++){
				gain_life(player, 3);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		gain_life(player, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* CARD_ID_WEBWEAVER_CHANGELING	20260
	Webweaver Changeling	|3|G|G
	Creature - Shapeshifter 3/5
	Changeling (This card is every creature type.)
	Reach
	When ~ enters the battlefield, if there are three or more creature cards in your graveyard, you gain 5 life.
	*/

	/* CARD_ID_WINDCALLER_AVEN	20261
	Windcaller Aven	|4|U|U
	Creature - Bird Wizard 4/3
	Flying
	Cycling |U (|U, Discard this card: Draw a card.)
	When you cycle ~, target creature gains flying until end of turn.
	*/

int card_winding_way(int player, int card, event_t event){
	/* CARD_ID_WINDING_WAY	20262
	Winding Way	|1|G
	Sorcery
	Choose creature or land. Reveal the top four cards of your library. Put all cards of the chosen type revealed this way into your hand and the rest into your graveyard.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		int choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_NO_CANCEL,
							"Creature",	1, 4,
							"Land",		1,	9-has_mana(player, COLOR_ANY, 1));
		if(!choice){
			spell_fizzled = 1;
		}
		else{
			int amount = MIN(4, count_deck(player));
			if( amount ){
				int *deck = deck_ptr[player];
				show_deck( HUMAN, deck, amount, "Here are the first 4 card of deck", 0, str_Done );
			}
			while( amount ){
				int iid = deck_ptr[player][0];
				if( is_what(-1, iid, choice == 1 ? TYPE_CREATURE : TYPE_LAND) ){
					add_card_to_hand(player, iid);
					remove_card_from_deck(player, 0);
				}
				else{
					mill(player, 1);
				}
				amount--;
			}
		}
		kill_card(player, card, KILL_DESTROY );
	}
	return basic_spell(player, card, event);
}

int card_winds_of_abandon(int player, int card, event_t event){
	/*
	CARD_ID_WINDS_OF_ABANDON	20263
	Winds of Abandon	|1|W
	Sorcery
	Exile target creature you don't control. For each creature exiled this way, its controller searches their library for a basic land card. Those players put those cards onto the battlefield tapped, then shuffle their libraries.
	Overload |4|W|W (You may cast this spell for its overload cost. If you do, change its text by replacing all instances of "target" with "each.")
	*/
	if( IS_GS_EVENT(player, card, event) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_CAST ){
			if( generic_spell(player, card, event, 0, NULL, NULL, 0, NULL) ){
				if( instance->info_slot == 1 ){
					return 1;
				}
				return can_target(&td);
			}
		}

		if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
			int result = 1;
			instance->number_of_targets = 0;
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				result = pay_overload(player, card, MANACOST_XW(4, 2));
			}
			if( result == 1 ){
				new_pick_target(&td, "Select target creature you don't control.", 0, 1 | GS_LITERAL_PROMPT);
				if(	spell_fizzled == 1 ){
					return 0;
				}
			}
			instance->info_slot |= result;
		}

		if( event == EVENT_RESOLVE_SPELL ){
			if( instance->info_slot & 2 ){
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				int amount = new_manipulate_all(player, card, 1-player, &test, ACT_KILL_EXILE);
				int choice = 0;
				if( 1-player != AI ){
					choice = do_dialog(1-player, player, card, -1, -1, " Search for basic lands\n Pass", 0);
				}
				if( choice == 0 ){
					test_definition_t this_test;
					new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
					this_test.subtype = SUBTYPE_BASIC;
					this_test.qty = amount;
					new_global_tutor(1-player, 1-player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0,
									AI_FIRST_FOUND, &this_test);
				}
			}
			else{
				if( valid_target(&td) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
					int choice = 0;
					if( instance->targets[0].player != AI ){
						choice = do_dialog(instance->targets[0].player, player, card, -1, -1, " Search a basic land\n Pass", 0);
					}
					if( choice == 0 ){
						test_definition_t this_test;
						new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
						this_test.subtype = SUBTYPE_BASIC;
						new_global_tutor(instance->targets[0].player, instance->targets[0].player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0,
										AI_FIRST_FOUND, &this_test);
					}
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return overload(player, card, event, MANACOST_XW(4, 2));
}

	/* CARD_ID_WINTERS_REST	20264
	Winter's Rest	|1|U
	Snow Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, tap enchanted creature.
	As long as you control another snow permanent, enchanted creature doesn't untap during its controller's untap step.
	*/

int card_wrenn_and_six(int player, int card, event_t event){
	/*
	CARD_ID_WRENN_AND_SIX	20265
	Wrenn and Six	|R|G
	Legendary Planeswalker - Wrenn (3)
	+1: Return up to one target land card from your graveyard to your hand.
	-1: ~ deals 1 damage to any target.
	-7: You get an emblem with "Instant and sorcery cards in your graveyard have retrace." (You may cast instant and sorcery cards from your graveyard by discarding a land card in addition to paying their other costs.)
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	enum{
		CHOICE_LAND_AND_DRAW = 1,
		CHOICE_DAMAGE,
		CHOICE_EMBLEM
	};

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select target land card.");

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 1;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int p2 = 1;
		if( player == AI && count_counters(player, card, COUNTER_LOYALTY) > 1){
			CYCLE_ALL_CARDS(p, c, 	{
										if( p != player && in_play(p, c) && is_what(p, c, TYPE_CREATURE) && (get_toughness(p, c) - get_card_instance(p, c)->damage_on_card) == 1 ){
											p2 = 25;
											break;
										}
									};
			);
		}
		int p3 = check_battlefield_for_id(player, CARD_ID_WRENN_AND_SIX_EMBLEM) ? -100 : count_counters(player, card, COUNTER_LOYALTY) > 7 ? 30 : 10;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Return land from grave", 			1, 					10, 		+1,
							"Deal 1 damage", 					can_target(&td), 	p2, 		-1,
							"Emblem", 							1, 					p3, 		-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_LAND_AND_DRAW ){
			if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
				if(	select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &test, 0) ){
				}
			}
		}

		if( choice == CHOICE_DAMAGE ){
			pick_target(&td, "TARGET_ANY");
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_LAND_AND_DRAW ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}

		if( choice == CHOICE_DAMAGE ){
			if( valid_target(&td) )
				damage_target0(player, card, 1);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_WRENN_AND_SIX_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 3);
}
int card_wrenn_and_six_emblem(int player, int card, event_t event){
	/*
	CARD_ID_WRENN_AND_SIX_EMBLEM	20266
	Wrenn and Six Emblem	""(null-expansion)
	Emblem - Wrenn
	Instant and sorcery cards in your graveyard have retrace. (You may cast instant and sorcery cards from your graveyard by discarding a land card in addition to paying their other costs.)
	*/
	if( event == EVENT_CAN_ACTIVATE ){
		test_definition_t test_hand;
		default_test_definition(&test_hand, TYPE_LAND);
		test_hand.zone = TARGET_ZONE_HAND;
		if( !check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test_hand) ){
			return 0;
		}

		const int *grave = get_grave(player);
		int count = count_graveyard(player);
		int iid, gy = 0;
		while( count > -1 ){
			if( (iid = grave[count]) != -1 ){
				if( is_what(-1, iid, TYPE_SPELL) && has_mana_to_cast_iid(player, event, iid) ){
					int rv = can_legally_play_iid_now(player, iid, event);
					if( rv == 99 ){
						return rv;
					}
					else if( rv ){
						gy = rv;
					}
				}
			}
			count--;
		}
		return gy;
	}

	if( event == EVENT_ACTIVATE ){

		const int* grave = get_grave(player);
		int iids[500], positions[500];
		int i, num_cards = 0;
		for (i = 0; grave[i] != -1; ++i){
			if ((cards_data[grave[i]].type & TYPE_SPELL) &&	// deliberately not is_what()
				!(cards_data[grave[i]].type & TYPE_CREATURE) &&
				has_mana_to_cast_iid(player, event, grave[i]) &&
				! is_suspend_only_card(-1, grave[i]) &&
				can_legally_play_iid_now(player, grave[i], event)
			   ){
				iids[num_cards] = grave[i];
				positions[num_cards] = i;
				++num_cards;
			}
		}

		test_definition_t test;
		default_test_definition(&test, 0);
		int selected = select_card_from_zone(player, player, iids, num_cards, 0, AI_MAX_VALUE, -1, &test);
		if (selected != -1 && charge_mana_from_id(player, -1, event, cards_data[iids[selected]].id)){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to discard.");
			int selected_land = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected_land != -1 ){
				discard_card(player, selected_land);
				play_card_in_grave_for_free(player, player, positions[selected]);
				cant_be_responded_to = 1;	// Response allowed above, just none from this activation
			}
		} else {
			cancel = 1;
		}
	}

	return 0;
}

int card_yawgmoth_thran_physician(int player, int card, event_t event){
	/*
	CARD_ID_YAWGMOTH_THRAN_PHYSICIAN	20267
	Yawgmoth, Thran Physician	|2|B|B
	Legendary Creature - Human Cleric 2/4
	Protection from Humans
	Pay 1 life, Sacrifice another creature: Put a -1/-1 counter on up to one target creature and draw a card.
	|B|B, Discard a card: Proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.)
	*/
	check_legend_rule(player, card, event);
	protection_from_subtype(player, card, event, SUBTYPE_HUMAN);
	if( !IS_GAA_EVENT(event) )
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select creature to sacrifice");
	test.not_me = 1;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allow_cancel = 1;

	card_instance_t* instance = get_card_instance(player, card);

	enum{
		CHOICE_SAC = 1,
		CHOICE_DISCARD,
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 1, NULL, NULL, 0, &test, 0) )
			return 1;
		return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_B(2), 0, NULL, NULL);
	}
	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int ab1 = generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 1, NULL, NULL, 0, &test, 0);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_DISCARD, MANACOST_B(2), 0, NULL, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"-1/-1 counter & draw", ab1, 1,
							"Proliferate", ab2, 1);
		if( !choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_SAC ){
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 1, NULL, NULL, 0, &test, 0);
			if( spell_fizzled != 1 )
				if( can_target(&td) )
					new_pick_target(&td, "TARGET_CREATURE", 0, 0);
			return 0; 
		}
		if( choice == CHOICE_DISCARD )
			return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_B(2), 0, NULL, NULL);

	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_SAC ){
			if( instance->targets[0].card != -1 )
				add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
			draw_a_card(player);
		}
		if( choice == CHOICE_DISCARD )
			proliferate(player, card);
	}
	return 0;
}

	/* CARD_ID_ZHALFIRIN_DECOY	20268
	Zhalfirin Decoy	|1|W
	Creature - Human Soldier 1/3
	|T: Tap target creature. Activate this ability only if you had a creature enter the battlefield under your control this turn.
	*/
