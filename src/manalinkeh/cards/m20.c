#include "manalink.h"

int card_aerial_assault(int player, int card, event_t event){
	/*
	CARD_ID_AERIAL_ASSAULT	20269
	Aerial Assault	|2|W
	Sorcery
	Destroy target tapped creature. You gain 1 life for each creature you control with flying.
	*/

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_TAPPED;

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			target_t t0 = get_card_instance(player, card)->targets[0];
			kill_card(t0.player, t0.card, KILL_DESTROY);

			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "");
			test.keyword = KEYWORD_FLYING;
			gain_life(player, check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "ROYAL_ASSASSIN", 1, NULL);
}

	/*
	CARD_ID_AETHER_GUST	20270
	Aether Gust	|1|U
	Instant
	Choose target spell or permanent that's |Sred or |Sgreen. Its owner puts it on the top or bottom of their library.
	*/

int card_agent_of_treachery(int player, int card, event_t event){
	/*
	CARD_ID_AGENT_OF_TREACHERY	20271
	Agent of Treachery	|5|U|U
	Creature - Human Rogue 2/3
	When ~ enters the battlefield, gain control of target permanent.
	At the beginning of your end step, if you control three or more permanents you don't own, draw three cards.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.preferred_controller = 1-player;
		td.allow_cancel = 0;
		if( can_target(&td) && new_pick_target(&td, "TARGET_PERMANENT", 0, 0) ){
			gain_control_permanently(player, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
		}
	}

	if( eot_trigger(player, card, event) && current_turn == player){
		int amount = 0;
		int count = active_cards_count[player]-1;
		while( count > -1 && amount < 3 ){
				if( in_play(player, count) && is_what(player, count, TYPE_PERMANENT) && is_stolen(player, count)){
					amount++;
				}
				count--;
		}
		if( amount >= 3 ){
			draw_cards(player, 3);
		}
	}

	return 0;
}

	/*
	CARD_ID_AGONIZING_SYPHON	20272 => 0x2001155 card_lightning_helix
	Agonizing Syphon	|3|B
	Sorcery
	~ deals 3 damage to any target and you gain 3 life.
	*/

	/*
	CARD_ID_AJANI_INSPIRING_LEADER	20273
	Ajani, Inspiring Leader	|4|W|W
	Legendary Planeswalker - Ajani (5)
	+2: You gain 2 life. Put two +1/+1 counters on up to one target creature.
	-3: Exile target creature. Its controller gains 2 life.
	-10: Creatures you control gain flying and double strike until end of turn.
	*/

int card_ajani_strength_of_the_pride(int player, int card, event_t event){
	/*
	CARD_ID_AJANI_STRENGTH_OF_THE_PRIDE	20274
	Ajani, Strength of the Pride	|2|W|W
	Legendary Planeswalker - Ajani (5)
	+1: You gain life equal to the number of creatures you control plus the number of planeswalkers you control.
	-2: Create a 2/2 |Swhite Cat Soldier creature token named ~'s Pridemate with "Whenever you gain life, put a +1/+1 counter on ~'s Pridemate."
	0: If you have at least 15 life more than your starting life total, exile ~ and each artifact and creature your opponents control.
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_LIFE = 1,
		CHOICE_TOKEN,
		CHOICE_ULTIMATE,
	};

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Gain life", 			1, 	10, 																+1,
							"Pridemate token", 		1,	10, 																-2,
							"Mega-exile", 			1, 	life[player] >= get_starting_life_total(player) + 15 ? 25 : -25, 	0);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_LIFE ){
			gain_life(player, count_permanents_by_type(player, TYPE_CREATURE) + count_permanents_by_type(player, TARGET_TYPE_PLANESWALKER));
		}

		if( choice == CHOICE_TOKEN ){
			generate_token_by_id(player, card, CARD_ID_AJANIS_PRIDEMATE);
		}

		if( choice == CHOICE_ULTIMATE ){
			if( life[player] >= get_starting_life_total(player) + 15 ){
				kill_card(get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card, KILL_EXILE);
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ARTIFACT | TYPE_CREATURE);
				new_manipulate_all(player, card, 1-player, &this_test, ACT_KILL_EXILE);
			}
		}
	}

	return planeswalker(player, card, event, 5);
}

	/*
	CARD_ID_ANCESTRAL_BLADE	20275
	Ancestral Blade	|1|W
	Artifact - Equipment
	When ~ enters the battlefield, create a 1/1 |Swhite Soldier creature token, then attach ~ to it.
	Equipped creature gets +1/+1.
	Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_ANGEL_OF_VITALITY	20276
	Angel of Vitality	|2|W
	Creature - Angel 2/2
	Flying
	If you would gain life, you gain that much life plus 1 instead.
	~ gets +2/+2 as long as you have 25 or more life.
	*/

	/*
	CARD_ID_APOSTLE_OF_PURIFYING_LIGHT	20277
	Apostle of Purifying Light	|1|W
	Creature - Human Cleric 2/1
	Protection from |Sblack (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Sblack.)
	|2: Exile target card from a graveyard.
	*/

	/*
	CARD_ID_ATEMSIS_ALL_SEEING	20278
	Atemsis, All-Seeing	|3|U|U|U
	Legendary Creature - Sphinx 4/5
	Flying
	|2|U, |T: Draw two cards, then discard a card.
	Whenever ~ deals damage to an opponent, you may reveal your hand. If cards with at least six different converted mana costs are revealed this way, that player loses the game.
	*/

	/*
	CARD_ID_AUDACIOUS_THIEF	20279
	Audacious Thief	|2|B
	Creature - Human Rogue 2/2
	Whenever ~ attacks, you draw a card and you lose 1 life.
	*/

	/*
	CARD_ID_BAG_OF_HOLDING	20280
	Bag of Holding	|1
	Artifact
	Whenever you discard a card, exile that card from your graveyard.
	|2, |T: Draw a card, then discard a card.
	|4, |T, Sacrifice ~: Return all cards exiled with ~ to their owner's hand.
	*/

	/*
	CARD_ID_BARKHIDE_TROLL	20281
	Barkhide Troll	|G|G
	Creature - Troll 2/2
	~ enters the battlefield with a +1/+1 counter on it.
	|1, Remove a +1/+1 counter from ~: ~ gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.)
	*/

	/*
	CARD_ID_BATTALION_FOOT_SOLDIER	20282
	Battalion Foot Soldier	|2|W
	Creature - Human Soldier 2/2
	When ~ enters the battlefield, you may search your library for any number of cards named ~, reveal them, put them into your hand, then shuffle your library.
	*/

	/*
	CARD_ID_BISHOP_OF_WINGS	20283
	Bishop of Wings	|W|W
	Creature - Human Cleric 1/4
	Whenever an Angel enters the battlefield under your control, you gain 4 life.
	Whenever an Angel you control dies, create a 1/1 |Swhite Spirit creature token with flying.
	*/

	/*
	CARD_ID_BLIGHTBEETLE	20284
	Blightbeetle	|1|B
	Creature - Insect 1/1
	Protection from |Sgreen (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Sgreen.)
	Creatures your opponents control can't have +1/+1 counters put on them.
	*/

	/*
	CARD_ID_BLOOD_BURGLAR	20285
	Blood Burglar	|1|B
	Creature - Vampire Rogue 2/2
	As long as it's your turn, ~ has lifelink.(Damage dealt by this creature also causes you to gain that much life.)
	*/

int card_blood_for_bones(int player, int card, event_t event){
	/*
	CARD_ID_BLOOD_FOR_BONES	20286
	Blood for Bones	|3|B
	Sorcery
	As an additional cost to cast this spell, sacrifice a creature.
	Return a creature card from your graveyard to the battlefield, then return another creature card from your graveyard to your hand.
	*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to return to the battlefield.");

		int bf = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &test);

		int bf_iid = -1;
		if( bf != -1) 
			bf_iid = turn_card_in_grave_face_down(player, bf);

		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to return to your hand.");
		test.id = 904;/*draw a card*/
		test.id_flag = DOESNT_MATCH;

		int hand = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_VALUE, -1, &test);

		if( bf_iid != -1 )
			turn_card_in_grave_face_up(player, bf, bf_iid);

		int zombo = -1;
		if( bf != -1 )
			zombo = reanimate_permanent(player, card, player, bf, REANIMATE_DEFAULT);
		if( hand != -1 )
			from_grave_to_hand(player, hand-(zombo >= 0 && hand > bf), TUTOR_HAND);

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_SAC_CREATURE_AS_COST, 0, NULL, 0, NULL);
}

	/*
	CARD_ID_BLOODSOAKED_ALTAR	20287
	Bloodsoaked Altar	|4|B|B
	Artifact
	|T, Pay 2 life, Discard a card, Sacrifice a creature: Create a 5/5 |Sblack Demon creature token with flying. Activate this ability only any time you could cast a sorcery.
	*/

	/*
	CARD_ID_BLOODTHIRSTY_AERIALIST	20288 => 0x20025a5 card_ajanis_pridemate
	Bloodthirsty Aerialist	|1|B|B
	Creature - Vampire Rogue 2/3
	Flying
	Whenever you gain life, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_BONECLAD_NECROMANCER	20289
	Boneclad Necromancer	|3|B|B
	Creature - Human Wizard 3/3
	When ~ enters the battlefield, you may exile target creature card from a graveyard. If you do, create a 2/2 |Sblack Zombie creature token.
	*/

	/*
	CARD_ID_BOREAL_ELEMENTAL	20290
	Boreal Elemental	|4|U
	Creature - Elemental 3/4
	Flying
	Spells your opponents cast that target ~ cost |2 more to cast.
	*/

	/*
	CARD_ID_BRIGHTWOOD_TRACKER	20291
	Brightwood Tracker	|3|G
	Creature - Elf Scout 2/4
	|5|G, |T: Look at the top four cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_BRINEBORN_CUTTHROAT	20292
	Brineborn Cutthroat	|1|U
	Creature - Merfolk Pirate 2/1
	Flash (You may cast this spell any time you could cast an instant.)
	Whenever you cast a spell during an opponent's turn, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_BROUGHT_BACK	20293
	Brought Back	|W|W
	Instant
	Choose up to two target permanent cards in your graveyard that were put there from the battlefield this turn. Return them to the battlefield tapped.
	*/

	/*
	CARD_ID_CAPTIVATING_GYRE	20294
	Captivating Gyre	|4|U|U
	Sorcery
	Return up to three target creatures to their owners' hands.
	*/

int card_cavalier_of_dawn(int player, int card, event_t event){
	/*
	CARD_ID_CAVALIER_OF_DAWN	20295
	Cavalier of Dawn	|2|W|W|W
	Creature - Elemental Knight 4/6
	Vigilance
	When ~ enters the battlefield, destroy up to one target nonland permanent. Its controller creates a 3/3 colorless Golem artifact creature token.
	When ~ dies, return target artifact or enchantment card from your graveyard to your hand.
	*/
	vigilance(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.allow_cancel = 1;
		if( can_target(&td) && new_pick_target(&td, "TARGET_NONLAND_PERMANENT", 0, 0) ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_GOLEM, &token);
			token.t_player = instance->targets[0].player;
			generate_token(&token);
		}
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		if( count_graveyard_by_type(player, TYPE_ENCHANTMENT | TYPE_ARTIFACT) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ENCHANTMENT | TYPE_ARTIFACT, "Select an Artifact or Enchantment card.");
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_cavalier_of_flame(int player, int card, event_t event){
	/*
	CARD_ID_CAVALIER_OF_FLAME	20296
	Cavalier of Flame	|2|R|R|R
	Creature - Elemental Knight 6/5
	|1|R: Creatures you control get +1/+0 and gain haste until end of turn.
	When ~ enters the battlefield, discard any number of cards, then draw that many cards.
	When ~ dies, it deals X damage to each opponent and each planeswalker they control, where X is the number of land cards in your graveyard.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		int disc = 0;
		while( hand_count[player] ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
			if( selected > -1 ){
				disc++;
				discard_card(player, selected);
				if( disc == 3 && IS_AI(player) ){
					break;
				}
			}
			else{
				break;
			}
		}
		draw_cards(player, disc);
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TARGET_TYPE_PLANESWALKER);

		new_damage_all(player, card, 1-player, count_graveyard_by_type(player, TYPE_LAND), NDA_ALL_PWS | NDA_PLAYER_TOO, &this_test);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if (event == EVENT_RESOLVE_ACTIVATION)
		pump_creatures_until_eot(player, card, player, 0, 1, 0, 0, SP_KEYWORD_HASTE, NULL);

	return generic_activated_ability(player, card, event, 0, MANACOST_XR(1,1), 0, NULL, NULL);
}

int card_cavalier_of_gales(int player, int card, event_t event){
	/*
	CARD_ID_CAVALIER_OF_GALES	20297
	Cavalier of Gales	|2|U|U|U
	Creature - Elemental Knight 5/5
	Flying
	When ~ enters the battlefield, draw three cards, then put two cards from your hand on top of your library in any order.
	When ~ dies, shuffle it into its owner's library, then scry 2.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 3);

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on top.");

		int tpb = MIN(2, hand_count[player]);
		while( tpb > 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				if( selected != -1 ){
					put_on_top_of_deck(player, selected);
					tpb--;
				}
		}
	}

	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		int owner, position;
		if(find_in_owners_graveyard(player, card, &owner, &position)){
			from_graveyard_to_deck(owner, position, 3);
			scry(player, 2);
		}
	}

	return 0;
}

int card_cavalier_of_night(int player, int card, event_t event){
	/*
	CARD_ID_CAVALIER_OF_NIGHT	20298
	Cavalier of Night	|2|B|B|B
	Creature - Elemental Knight 4/5
	Lifelink
	When ~ enters the battlefield, you may sacrifice another creature. When you do, destroy target creature an opponent controls.
	When ~ dies, return target creature card with converted mana cost 3 or less from your graveyard to the battlefield.
	*/
	lifelink(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if (event == EVENT_ETB_ABILITY){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
		test.not_me = 1;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_CREATURE);
		td2.allowed_controller = 1-player;

		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE | SAC_NO_CANCEL, &test);
		if( sac ){
			if( can_target(&td2) && new_pick_target(&td2, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, 0) ){
				kill_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, KILL_DESTROY);
			}
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card with CMC 3 or less.");
		this_test.cmc = 4;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		int can_tutor = new_special_count_grave(player, &this_test) > 0 && ! graveyard_has_shroud(player);

		if( can_tutor ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_cavalier_of_thorns(int player, int card, event_t event){
	/*
	CARD_ID_CAVALIER_OF_THORNS	20299
	Cavalier of Thorns	|2|G|G|G
	Creature - Elemental Knight 5/6
	Reach
	When ~ enters the battlefield, reveal the top five cards of your library. Put a land card from among them onto the battlefield and the rest into your graveyard.
	When ~ dies, you may exile it. If you do, put another target card from your graveyard on top of your library.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY)
		reveal_top_cards_of_library_and_choose_type(player, card, player, 5, 1, TUTOR_PLAY_TAPPED, 1, TUTOR_GRAVE, 1, TYPE_LAND);

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) && exile_from_owners_graveyard(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
	}

	return 0;
}

	/*
	CARD_ID_CELESTIAL_MESSENGER	20300
	Celestial Messenger	|2|U|U
	Creature - Bird Spirit 3/2
	Flash (You may cast this card any time you could cast an instant.)
	Flying
	~ gets +1/+1 as long as you control a Yanling planeswalker.
	*/

	/*
	CARD_ID_CERULEAN_DRAKE	20301
	Cerulean Drake	|1|U
	Creature - Drake 1/1
	Flying
	Protection from |Sred (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Sred.)
	Sacrifice ~: Counter target spell that targets you.
	*/

	/*
	CARD_ID_CHANDRAS_EMBERCAT	20302
	Chandra's Embercat	|1|R
	Creature - Elemental Cat 2/2
	|T: Add |R. Spend this mana only to cast an Elemental spell or a Chandra planeswalker spell.
	*/

	/*
	CARD_ID_CHANDRAS_FLAME_WAVE	20303
	Chandra's Flame Wave	|3|R|R
	Sorcery
	~ deals 2 damage to target player and each creature that player controls. Search your library and/or graveyard for a card named Chandra, Flame's Fury, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_CHANDRAS_REGULATOR	20304
	Chandra's Regulator	|1|R
	Legendary Artifact
	Whenever you activate a loyalty ability of a Chandra planeswalker, you may pay |1. If you do, copy that ability. You may choose new targets for the copy.
	|1, |T, Discard |Ha Mountain card or a |Sred card: Draw a card.
	*/


static int can_cast_caf(int player, int card){
	int cg = count_graveyard(player);
	const int *grave = get_grave(player);
	while( cg > -1 ){
			if( is_what(-1, grave[cg], TYPE_SPELL) && get_cmc_by_internal_id(grave[cg]) <= 3 ){
				if( has_mana_to_cast_id(player, EVENT_CAN_CAST, cards_data[grave[cg]].id) ){
					return 1;
				}
			}
			cg--;
	}
	return 0;
}
static int can_cast_this(int iid, intptr_t unused, int player, int card){
	return has_mana_to_cast_iid(player, EVENT_CAN_CAST, iid);
}
int card_chandra_acolyte_of_flame(int player, int card, event_t event){
	/*
	CARD_ID_CHANDRA_ACOLYTE_OF_FLAME	20305
	Chandra, Acolyte of Flame	|1|R|R
	Legendary Planeswalker - Chandra (4)
	0: Put a loyalty counter on each |Sred planeswalker you control.
	0: Create two 1/1 |Sred Elemental creature tokens. They gain haste. Sacrifice them at the beginning of the next end step.
	-2: You may cast target instant or sorcery card with converted mana cost 3 or less from your graveyard. If that card would be put into your graveyard this turn, exile it instead.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_COUNTERS = 1,
		CHOICE_TOKENS,
		CHOICE_FLASHBACK,
	};

	test_definition_t test;
	new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery card with converted mana cost 3 or less.");
	test.cmc = 4;
	test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
	test.type_flag = F1_NO_CREATURE;
	test.special_selection_function = &can_cast_this;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Add loyalty", 			1, 												5, 										0,
							"Elemental tokens", 	1, 												10, 									0,
							"Cast from graveyard", 	new_special_count_grave(player, &test), 	can_cast_caf(player, card) ? 20 : -20, 	-2);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_FLASHBACK ){
			if( select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &test, 1) == -1 ){
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_COUNTERS ){
			int k;
			for(k=active_cards_count[player]-1; k>-1; k--){
				if( in_play(player, k) ){
					if( is_planeswalker(player, k) && (get_color(player, k) & get_sleighted_color_test(instance->parent_controller, instance->parent_card, COLOR_TEST_RED)) ){
						add_counter(player, card, player, k, COUNTER_LOYALTY);
					}
				}
			}
		}

		if( choice == CHOICE_TOKENS ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
			token.pow = token.tou = 1;
			token.qty = 2;
			token.special_code_on_generation = &haste_and_sacrifice_token_at_end_of_next_turn;
			generate_token(&token);
		}

		if( choice == CHOICE_FLASHBACK ){
			int selected = validate_target_from_grave_source(player, card, player, 1);
			if( selected != -1 ){
				const int *grave = get_grave(player);
				int id = cards_data[grave[selected]].id;
				if( charge_mana_from_id(player, -1, event, id) ){
					play_card_in_grave_for_free_and_exile_it(player, player, selected);
				}
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_chandra_awakened_inferno(int player, int card, event_t event){
	/*
	CARD_ID_CHANDRA_AWAKENED_INFERNO	20306
	Chandra, Awakened Inferno	|4|R|R
	Legendary Planeswalker - Chandra (6)
	This spell can't be countered.
	+2: Each opponent gets an emblem with "At the beginning of your upkeep, this emblem deals 1 damage to you."
	-3: ~ deals 3 damage to each non-Elemental creature.
	-X: ~ deals X damage to target creature or planeswalker. If a permanent dealt damage this way would die this turn, exile it instead.
	*/
	check_legend_rule(player, card, event);
	cannot_be_countered(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 6);
	}

	enum{
		CHOICE_EMBLEM = 1,
		CHOICE_CREATURES,
		CHOICE_TARGET,
	};

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.subtype = SUBTYPE_ELEMENTAL;
	test.subtype_flag = DOESNT_MATCH;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	if( player == AI ){
		td.toughness_requirement = count_counters(player, card, COUNTER_LOYALTY) | TARGET_PT_LESSER_OR_EQUAL;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int p2 = 0;
		if( player == AI && count_counters(player, card, COUNTER_LOYALTY) > 1){
			CYCLE_ALL_CARDS(p, c, 	{
										if( in_play(p, c) && !has_subtype(p, c, SUBTYPE_ELEMENTAL) && is_what(p, c, TYPE_CREATURE) && (get_toughness(p, c) - get_card_instance(p, c)->damage_on_card) <= 3 && !check_for_special_ability(p, c, SP_KEYWORD_INDESTRUCTIBLE)){
											if( p == player){p2 -= 5;}
											else{p2 += 5;}
										}
									};
			);
		}

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Emblem", 							1, 					15-life[1-player], 		+2,
							"Damage non-Elementals", 			1, 					p2, 					-3,
							"Damage creature or planeswalker", 	can_target(&td), 	15, 					0);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_TARGET ){
			int counters_to_remove = 0;
			if( pick_target(&td, "TARGET_CREATURE_OR_PLANESWALKER") ){
				counters_to_remove = MIN(count_counters(player, card, COUNTER_LOYALTY), is_planeswalker(instance->targets[0].player, instance->targets[0].card) ? count_counters(instance->targets[0].player, instance->targets[0].card, COUNTER_LOYALTY) : get_toughness(instance->targets[0].player, instance->targets[0].card));
				if( player == HUMAN ){
					counters_to_remove = choose_a_number(player, "Pay how much Loyalty ?", counters_to_remove);
				}
			}
			if( spell_fizzled != 1 ){
				if( counters_to_remove < 1 || counters_to_remove > count_counters(player, card, COUNTER_LOYALTY) ){
					spell_fizzled = 1;
				}
				else{
					remove_counters(player, card, player, card, COUNTER_LOYALTY, counters_to_remove);
					instance->targets[1].player = counters_to_remove;
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_EMBLEM ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_CHANDRA_AWAKENED_INFERNO_EMBLEM, &token);
			token.t_player = 1-player;
			generate_token(&token);
		}

		if( choice == CHOICE_CREATURES ){
			new_damage_all(player, card, 2, 3, 0, &test);
		}

		if( choice == CHOICE_TARGET && valid_target(&td)){
			int dc = damage_target0(player, card, instance->targets[1].player);
			get_card_instance(player, dc)->targets[3].card |= DMG_EXILE_IF_LETHALLY_DAMAGED_THIS_WAY;
		}
	}

	return planeswalker(player, card, event, 6);
}

	/*
	CARD_ID_CHANDRA_AWAKENED_INFERNO_EMBLEM	20307 -> Juzam Djinn
	Chandra, Awakened Inferno Emblem	""(null-expansion)
	Emblem - Chandra
	At the beginning of your upkeep, this emblem deals 1 damage to you.
	*/

	/*
	CARD_ID_CHANDRA_FLAMES_FURY	20308
	Chandra, Flame's Fury	|4|R|R
	Legendary Planeswalker - Chandra (4)
	+1: ~ deals 2 damage to any target.
	-2: ~ deals 4 damage to target creature and 2 damage to that creature's controller.
	-8: ~ deals 10 damage to target player and each creature that player controls.
	*/

int card_chandra_novice_pyromancer(int player, int card, event_t event){
	/*
	CARD_ID_CHANDRA_NOVICE_PYROMANCER	20309
	Chandra, Novice Pyromancer	|3|R
	Legendary Planeswalker - Chandra (5)
	+1: Elementals you control get +2/+0 until end of turn.
	-1: Add |R|R.
	-2: ~ deals 2 damage to any target.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_PUMP = 1,
		CHOICE_MANA,
		CHOICE_TARGET,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Pump elementals",			1, 									count_subtype(player, TYPE_CREATURE, SUBTYPE_ELEMENTAL), 	+1,
							"Add mana", 				can_produce_mana(player, card), 	2, 														-1,
							"Deal 2 damage",			can_target(&td), 					2, 														-2);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_MANA ){
			produce_mana(player, COLOR_RED, 2);
			tapped_for_mana_color = -2;
		}

		if( choice == CHOICE_TARGET ){
			new_pick_target(&td, "TARGET_ANY", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_PUMP ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.subtype = SUBTYPE_ELEMENTAL;
			pump_creatures_until_eot_merge_pt(player, card, player, 2, 0, &test);
		}

		if( choice == CHOICE_TARGET && valid_target(&td) ){
			damage_target0(player, card, 2);
		}
	}

	return planeswalker(player, card, event, 5);
}

	/*
	CARD_ID_CLOUDKIN_SEER	20310 -> carven caryatid 0x2003c4d
	Cloudkin Seer	|2|U
	Creature - Elemental Wizard 2/1
	Flying
	When ~ enters the battlefield, draw a card.
	*/

int card_colossus_hammer(int player, int card, event_t event){
	/*
	CARD_ID_COLOSSUS_HAMMER	20311
	Colossus Hammer	|1
	Artifact - Equipment
	Equipped creature gets +10/+10 and loses flying.
	Equip |8 (|8: Attach to target creature you control. Equip only as a sorcery.)
	*/
	card_instance_t* instance = is_equipping(player, card);
	if( event == EVENT_ABILITIES && instance && affect_me(instance->damage_target_player, instance->damage_target_card) )
		event_result &= ~KEYWORD_FLYING;

	return vanilla_equipment(player, card, event, 8, 10, 10, 0, 0);
}

int card_corpse_knight(int player, int card, event_t event){
	/*
	CARD_ID_CORPSE_KNIGHT	20312
	Corpse Knight	|W|B
	Creature - Zombie Knight 2/2
	Whenever another creature enters the battlefield under your control, each opponent loses 1 life.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		lose_life(1-player, 1);
	}
	return 0;
}

	/*
	CARD_ID_CREEPING_TRAILBLAZER	20313
	Creeping Trailblazer	|R|G
	Creature - Elemental 2/2
	Other Elementals you control get +1/+0.
	|2|R|G: ~ gets +1/+1 until end of turn for each Elemental you control.
	*/

	/*
	CARD_ID_CRYPTIC_CAVES	20314
	Cryptic Caves	""
	Land
	|T: Add |C.
	|1, |T, Sacrifice ~: Draw a card. Activate this ability only if you control five or more lands.
	*/

	/*
	CARD_ID_DAGGERSAIL_AERONAUT	20315
	Daggersail Aeronaut	|3|R
	Creature - Goblin 3/2
	As long as it's your turn, ~ has flying.
	*/

	/*
	CARD_ID_DARK_REMEDY	20316
	Dark Remedy	|1|B
	Instant
	Target creature gets +1/+3 until end of turn.
	*/

	/*
	CARD_ID_DAWNING_ANGEL	20317 => 0x20056dd card_lone_missionary
	Dawning Angel	|4|W
	Creature - Angel 3/2
	Flying
	When ~ enters the battlefield, you gain 4 life.
	*/

	/*
	CARD_ID_DESTRUCTIVE_DIGGER	20318
	Destructive Digger	|2|R
	Creature - Goblin 3/2
	|3, |T, Sacrifice an artifact or land: Draw a card.
	*/

	/*
	CARD_ID_DEVOUT_DECREE	20319
	Devout Decree	|1|W
	Sorcery
	Exile target creature or planeswalker that's |Sblack or |Sred. Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
	*/

	/*
	CARD_ID_DIAMOND_KNIGHT	20320
	Diamond Knight	|3
	Artifact Creature - Knight 1/1
	Vigilance (Attacking doesn't cause this creature to tap.)
	As ~ enters the battlefield, choose a color.
	Whenever you cast a spell of the chosen color, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_DIVINERS_LOCKBOX	20321
	Diviner's Lockbox	|4
	Artifact
	|1, |T: Choose a card name, then reveal the top card of your library. If that card has the chosen name, sacrifice ~ and draw three cards. Activate this ability only any time you could cast a sorcery.
	*/

	/*
	CARD_ID_DRAKUSETH_MAW_OF_FLAMES	20322
	Drakuseth, Maw of Flames	|4|R|R|R
	Legendary Creature - Dragon 7/7
	Flying
	Whenever ~ attacks, it deals 4 damage to any target and 3 damage to each of up to two other targets.
	*/

int card_drawn_from_dreams(int player, int card, event_t event){
	/*
	CARD_ID_DRAWN_FROM_DREAMS	20323
	Drawn from Dreams	|2|U|U
	Sorcery
	Look at the top seven cards of your library. Put two of them into your hand and the rest on the bottom of your library in a random order.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card.");
		test.qty = 2;
		reveal_top_cards_of_library_and_choose(player, card, player, 7, 1, TUTOR_HAND, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/*
	CARD_ID_DREAD_PRESENCE	20324
	Dread Presence	|3|B
	Creature - Nightmare 3/3
	Whenever |Ha Swamp enters the battlefield under your control, choose one -
	* You draw a card and you lose 1 life.
	* ~ deals 2 damage to any target and you gain 2 life.
	*/

	/*
	CARD_ID_ELEMENTAL_BIRD	20325
	Elemental Bird	""(token)
	Creature - Elemental Bird 4/4
	Flying
	*/

int card_elvish_reclaimer(int player, int card, event_t event){
	/*
	CARD_ID_ELVISH_RECLAIMER	20326
	Elvish Reclaimer	|G
	Creature - Elf Warrior 1/2
	~ gets +2/+2 as long as there are three or more land cards in your graveyard.
	|2, |T, Sacrifice a land: Search your library for a land card, put it onto the battlefield tapped, then shuffle your library.
	*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) )
		if(count_graveyard_by_type(player, TYPE_LAND) >= 3)
			event_result += 2;
	if(!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_LAND, "Select a land card");

	if(event == EVENT_RESOLVE_ACTIVATION)
		new_global_tutor(player, player, TUTOR_FROM_DECK,TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &test);

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL, TYPE_LAND, NULL, 0);
}

	/*
	CARD_ID_EMBODIMENT_OF_AGONIES	20327
	Embodiment of Agonies	|1|B|B
	Creature - Demon 0/0
	Flying, deathtouch
	~ enters the battlefield with a +1/+1 counter on it for each different mana cost among nonland cards in your graveyard. (For example, |2|B and |1|B|B are different mana costs.)
	*/

	/*
	CARD_ID_EMPYREAN_EAGLE	20328 => 0x200de19 card_thunderclap_wyvern
	Empyrean Eagle	|1|W|U
	Creature - Bird Spirit 2/3
	Flying
	Other creatures you control with flying get +1/+1.
	*/

	/*
	CARD_ID_ENGULFING_ERUPTION	20329
	Engulfing Eruption	|2|R|R
	Sorcery
	~ deals 5 damage to target creature.
	*/

	/*
	CARD_ID_ETERNAL_ISOLATION	20330
	Eternal Isolation	|1|W
	Sorcery
	Put target creature with power 4 or greater on the bottom of its owner's library.
	*/

	/*
	CARD_ID_ETHEREAL_ELK	20331
	Ethereal Elk	|3|G|G
	Creature - Elk Spirit 3/3
	Trample
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Vivien, Nature's Avenger, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_FEROCIOUS_PUP	20332 (== Elturguard Ranger from Adventures in the Forgotten Realms, but that's not in)
	Ferocious Pup	|2|G
	Creature - Wolf 0/1
	When ~ enters the battlefield, create a 2/2 |Sgreen Wolf creature token.
	*/

int card_field_of_the_dead(int player, int card, event_t event){
	/*
	CARD_ID_FIELD_OF_THE_DEAD	20333
	Field of the Dead	""
	Land
	~ enters the battlefield tapped.
	|T: Add |C.
	Whenever ~ or another land enters the battlefield under your control, if you control seven or more lands with different names, create a 2/2 |Sblack Zombie creature token.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && trigger_cause_controller == player && reason_for_trigger_controller == player && !(is_humiliated(player, card, AL_TRIG))){
		int zombo = 0;
		if( is_what(trigger_cause_controller, trigger_cause, TYPE_LAND) && count_permanents_by_type(player, TYPE_LAND) >= 7 ){
			test_definition_t test;
			default_test_definition(&test, TYPE_LAND);
			int c, i, array[7];
			memset(array, -1, sizeof(array));
			array[0] = get_card_name(trigger_cause_controller, trigger_cause);
			for(c=0;c<active_cards_count[player];c++){
				if(in_play(player, c) && is_what(player, c, TYPE_LAND)){
					for(i=0;i<=6;i++){
						if( get_card_name(player, c) == array[i] ){
							break;
						}
						else if( array[i] == -1 ){
							array[i] = get_card_name(player, c);
							if( i == 6 ){
								zombo = 1;
								goto out;
							}
							else{
								break;
							}
						}
					}
				}
			}
		}
		out:;
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		etb_ability_global(player, event, zombo ? RESOLVE_TRIGGER_MANDATORY : RESOLVE_TRIGGER_0, 0, &test, player, card);
	}
	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_ZOMBIE);
	}

	return plain_mana_producer_tapped(player, card, event);
}

	/*
	CARD_ID_FLAME_SWEEP	20334
	Flame Sweep	|2|R
	Instant
	~ deals 2 damage to each creature except for creatures you control with flying.
	*/

	/*
	CARD_ID_FLOOD_OF_TEARS	20335
	Flood of Tears	|4|U|U
	Sorcery
	Return all nonland permanents to their owners' hands. If you return four or more nontoken permanents you control this way, you may put a permanent card from your hand onto the battlefield.
	*/

int card_fry(int player, int card, event_t event){
	/*
	CARD_ID_FRY	20336
	Fry	|1|R
	Instant
	This spell can't be countered.
	~ deals 5 damage to target creature or planeswalker that's |Swhite or |Sblue.
	*/
	cannot_be_countered(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE) | get_sleighted_color_test(player, card, COLOR_TEST_BLUE);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 5);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, get_sleighted_color_text2(player, card, "Select target creature or planeswalker that's %s or %s.", COLOR_WHITE, COLOR_BLUE), 1, NULL);
}

	/*
	CARD_ID_GARGOS_VICIOUS_WATCHER	20337
	Gargos, Vicious Watcher	|3|G|G|G
	Legendary Creature - Hydra 8/7
	Vigilance
	Hydra spells you cast cost |4 less to cast.
	Whenever a creature you control becomes the target of a spell, ~ fights up to one target creature you don't control.
	*/

	/*
	CARD_ID_GAUNTLETS_OF_LIGHT	20338
	Gauntlets of Light	|2|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +0/+2 and assigns combat damage equal to its toughness rather than its power.
	Enchanted creature has "|2|W: Untap this creature."
	*/

	/*
	CARD_ID_GLINT_HORN_BUCCANEER	20339
	Glint-Horn Buccaneer	|1|R|R
	Creature - Minotaur Pirate 2/4
	Haste
	Whenever you discard a card, ~ deals 1 damage to each opponent.
	|1|R, Discard a card: Draw a card. Activate this ability only if ~ is attacking.
	*/

	/*
	CARD_ID_GNARLBACK_RHINO	20340 => 0x200aea8 card_triton_fortune_hunter
	Gnarlback Rhino	|2|G|G
	Creature - Rhino 4/4
	Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
	Whenever you cast a spell that targets ~, draw a card.
	*/

	/*
	CARD_ID_GOBLIN_BIRD_GRABBER	20341
	Goblin Bird-Grabber	|1|R
	Creature - Goblin 2/1
	|R: ~ gains flying until end of turn. Activate this ability only if you control a creature with flying.
	*/

	/*
	CARD_ID_GOBLIN_SMUGGLER	20342
	Goblin Smuggler	|2|R
	Creature - Goblin Rogue 2/2
	Haste (This creature can attack and |T as soon as it comes under your control.)
	|T: Another target creature with power 2 or less can't be blocked this turn.
	*/

	/*
	CARD_ID_GOLDMANE_GRIFFIN	20343
	Goldmane Griffin	|3|W|W
	Creature - Griffin 3/2
	Flying, vigilance
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Ajani, Inspiring Leader, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

int card_golos_tireless_pilgrim(int player, int card, event_t event){
	/*
	CARD_ID_GOLOS_TIRELESS_PILGRIM	20344
	Golos, Tireless Pilgrim	|5
	Legendary Artifact Creature - Scout 3/5
	When ~ enters the battlefield, you may search your library for a land card, put that card onto the battlefield tapped, then shuffle your library.
	|2|W|U|B|R|G: Exile the top three cards of your library. You may play them this turn without paying their mana costs.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Choose a land card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &test);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i;
		for (i = 0; i < 3; ++i){
			if (deck_ptr[player][0] != -1){
				int csvid = cards_data[deck_ptr[player][0]].id;
				rfg_top_card_of_deck(player);
				create_may_play_card_from_exile_effect(player, card, player, csvid, MPCFE_UNTIL_EOT | MPCFE_FOR_FREE);
			}
		}
	}

	return generic_activated_ability(player, card, event, 0, 2, 1, 1, 1, 1, 1, 0, NULL, NULL);
}

int card_gorging_vulture(int player, int card, event_t event){
	/*
	CARD_ID_GORGING_VULTURE	20345
	Gorging Vulture	|2|B
	Creature - Bird 2/2
	Flying
	When ~ enters the battlefield, put the top four cards of your library into your graveyard. You gain 1 life for each creature card put into your graveyard this way.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		special_mill(player, card, get_id(player, card), player, 4);
	}
	return 0;
}

	/*
	CARD_ID_GROWTH_CYCLE	20346
	Growth Cycle	|1|G
	Instant
	Target creature gets +3/+3 until end of turn. It gets an additional +2/+2 until end of turn for each card named ~ in your graveyard.
	*/

	/*
	CARD_ID_GRUESOME_SCOURGER	20347
	Gruesome Scourger	|3|B|B
	Creature - Orc Warrior 3/3
	When ~ enters the battlefield, it deals damage to target opponent or planeswalker equal to the number of creatures you control.
	*/

	/*
	CARD_ID_HANGED_EXECUTIONER	20348
	Hanged Executioner	|2|W
	Creature - Spirit 1/1
	Flying
	When ~ enters the battlefield, create a 1/1 |Swhite Spirit creature token with flying.
	|3|W, Exile ~: Exile target creature.
	*/

	/*
	CARD_ID_HARD_COVER	20349
	Hard Cover	|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +0/+2 and has "|T: Draw a card, then discard a card."
	*/

	/*
	CARD_ID_HEALER_OF_THE_GLADE	20350 => 0x20056e2 card_angel_of_mercy
	Healer of the Glade	|G
	Creature - Elemental 1/2
	When ~ enters the battlefield, you gain 3 life.
	*/

	/*
	CARD_ID_HERALD_OF_THE_SUN	20351
	Herald of the Sun	|4|W|W
	Creature - Angel 4/4
	Flying
	|3|W: Put a +1/+1 counter on another target creature with flying.
	*/

	/*
	CARD_ID_HOWLING_GIANT	20352
	Howling Giant	|5|G|G
	Creature - Giant Druid 5/5
	Reach (This creature can block creatures with flying.)
	When ~ enters the battlefield, create two 2/2 |Sgreen Wolf creature tokens.
	*/

	/*
	CARD_ID_ICON_OF_ANCESTRY	20353
	Icon of Ancestry	|3
	Artifact
	As ~ enters the battlefield, choose a creature type.
	Creatures you control of the chosen type get +1/+1.
	|3, |T: Look at the top three cards of your library. You may reveal a creature card of the chosen type from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_IMPERIAL_OUTRIDER	20354 => 0x401000 vanilla
	Imperial Outrider	|3|W
	Creature - Human Knight 1/5
	*/

int card_infuriate(int player, int card, event_t event){
	/*
	CARD_ID_INFURIATE	20355
	Infuriate	|R
	Instant
	Target creature gets +3/+2 until end of turn.
	*/
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 3, 2, 0, 0);
}

	/*
	CARD_ID_IRONROOT_WARLORD	20356
	Ironroot Warlord	|1|G|W
	Creature - Treefolk Soldier 100/5
	~'s power is equal to the number of creatures you control.
	|3|G|W: Create a 1/1 |Swhite Soldier creature token.
	*/

int card_kaalia_zenith_seeker(int player, int card, event_t event){
	/*
	CARD_ID_KAALIA_ZENITH_SEEKER	20357
	Kaalia, Zenith Seeker	|R|W|B
	Legendary Creature - Human Cleric 3/3
	Flying, vigilance
	When ~ enters the battlefield, look at the top six cards of your library. You may reveal an Angel card, a Demon card, and/or a Dragon card from among them and put them into your hand. Put the rest on the bottom of your library in a random order.
	*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		if (deck_ptr[player][0] != -1){
					show_deck(HUMAN, deck_ptr[player], 4, "Revealed", 0, str_Done);

					int sz = MIN(4, count_deck(player));
					int i, angel = 0, demon = 0, dragon = 0;
					for(i=0;i<sz-1;i++){
						if(has_subtype_by_id(player, cards_data[deck_ptr[player][i]].id, SUBTYPE_ANGEL))
							angel = 1;
						if(has_subtype_by_id(player, cards_data[deck_ptr[player][i]].id, SUBTYPE_DEMON))
							demon = 1;
						if(has_subtype_by_id(player, cards_data[deck_ptr[player][i]].id, SUBTYPE_DRAGON))
							dragon = 1;
					}

					test_definition_t test;

					if( angel ){
						new_default_test_definition(&test, TYPE_ANY, "Select an Angel card.");
						test.subtype = SUBTYPE_ANGEL;
						test.no_shuffle = 2;
						test.create_minideck = sz;

						if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) > -1)
							--sz;
					}

					if (deck_ptr[player][0] != -1 && demon){
						new_default_test_definition(&test, TYPE_ANY, "Select a Demon card.");
						test.subtype = SUBTYPE_DEMON;
						test.no_shuffle = 2;
						test.create_minideck = sz;

						if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) > -1)
							--sz;
					}

					if (deck_ptr[player][0] != -1 && dragon){
						new_default_test_definition(&test, TYPE_ANY, "Select a Dragon card.");
						test.subtype = SUBTYPE_DRAGON;
						test.no_shuffle = 2;
						test.create_minideck = sz;

						if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) > -1)
							--sz;
					}

					put_top_x_on_bottom_in_random_order(player, sz);
		}
	}
	return 0;
}

	/*
	CARD_ID_KETHIS_THE_HIDDEN_HAND	20358
	Kethis, the Hidden Hand	|W|B|G
	Legendary Creature - Elf Advisor 3/4
	Legendary spells you cast cost |1 less to cast.
	Exile two legendary cards from your graveyard: Until end of turn, each legendary card in your graveyard gains "You may play this card from your graveyard."
	*/

int card_knight_of_the_ebon_legion(int player, int card, event_t event){
	/*
	CARD_ID_KNIGHT_OF_THE_EBON_LEGION	20359
	Knight of the Ebon Legion	|B
	Creature - Vampire Knight 1/2
	|2|B: ~ gets +3/+3 and gains deathtouch until end of turn.
	At the beginning of your end step, if a player lost 4 or more life this turn, put a +1/+1 counter on ~. (Damage causes loss of life.)
	*/
	if( eot_trigger(player, card, event) && current_turn == player && (get_trap_condition(player, TRAP_LIFE_LOST) >= 4 || get_trap_condition(1-player, TRAP_LIFE_LOST) >= 4) )
			add_1_1_counter(player, card, player, card);

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		pump_ability_until_eot(player, card, instance->parent_controller, instance->parent_card, 3, 3, 0, SP_KEYWORD_DEATHTOUCH);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XB(2,1), 0, NULL, NULL);
}

int card_kykar_winds_fury(int player, int card, event_t event){
	/*
	CARD_ID_KYKAR_WINDS_FURY	20360
	Kykar, Wind's Fury	|1|U|R|W
	Legendary Creature - Bird Wizard 3/3
	Flying
	Whenever you cast a noncreature spell, create a 1/1 |Swhite Spirit creature token with flying.
	Sacrifice a Spirit: Add |R.
	*/
	prowess_mode(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_SP_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.pow = 1;
		token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_SPIRIT;
		test.qty = 1;
		if( can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test) ){
			declare_mana_available(player, COLOR_RED, count_subtype(player, -1, SUBTYPE_SPIRIT));
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_SPIRIT;
		test.qty = 1;
		if( can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a spirit to sacrifice.");
		test.subtype = SUBTYPE_SPIRIT;
		if( new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
			produce_mana(player, COLOR_RED, 1);
			tapped_for_mana_color = -2;
		}
		else{
			spell_fizzled = 1;
		}
	}
	return 0;
}

	/*
	CARD_ID_LAVAKIN_BRAWLER	20361
	Lavakin Brawler	|3|R
	Creature - Elemental Warrior 2/4
	Whenever ~ attacks, it gets +1/+0 until end of turn for each Elemental you control.
	*/

int card_leafkin_druid(int player, int card, event_t event){
	/*
	CARD_ID_LEAFKIN_DRUID	20362
	Leafkin Druid	|1|G
	Creature - Elemental Druid 0/3
	|T: Add |G. If you control four or more creatures, add |G|G instead.
	*/
	return mana_producing_creature(player, card, event, 20, COLOR_GREEN, count_permanents_by_type(player, TYPE_CREATURE) >= 4 ? 2 : 1);
}

int card_legions_end(int player, int card, event_t event){
	/*
	CARD_ID_LEGIONS_END	20363
	Legion's End	|1|B
	Sorcery
	Exile target creature an opponent controls with converted mana cost 2 or less and all other creatures that player controls with the same name as that creature. Then that player reveals their hand and exiles all cards with that name from their hand and graveyard.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;
	td.power_requirement = 2 | TARGET_PT_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0)){
			int csvid = get_id(instance->targets[0].player, instance->targets[0].card);

			echoing_effect(player, card, instance->targets[0].player, instance->targets[0].card, &td, KILL_EXILE );

			test_definition_t this_test;
			new_default_test_definition(&this_test, 0, "");
			this_test.id = csvid;
			this_test.no_shuffle = 1;

			if (ai_is_speculating != 1){
				scnprintf(this_test.message, 100, "Hand: Select a card named %s to exile.", cards_ptr[csvid]->full_name);
			}
			while( hand_count[instance->targets[0].player] > 0 ){
					if( new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_HAND, TUTOR_RFG, 1, AI_FIRST_FOUND, &this_test) > -1 ){
						if(!is_id_in_hand(instance->targets[0].player, csvid)){
							break;
						}
					}
					else{
						break;
					}
			}

			if (ai_is_speculating != 1){
				scnprintf(this_test.message, 100, "Graveyard: Select a card named %s to exile.", cards_ptr[csvid]->full_name);
			}
			while( new_special_count_grave(instance->targets[0].player, &this_test) > 0 ){
					if( new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_GRAVE, TUTOR_RFG, 1,
										AI_FIRST_FOUND, &this_test) > -1 )
					{
					}
					else{
						break;
					}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature an opponent controls with CMC 2 or less", 1, NULL);
}

int card_leyline_of_abundance(int player, int card, event_t event){
	/*
	CARD_ID_LEYLINE_OF_ABUNDANCE	20364
	Leyline of Abundance	|2|G|G
	Enchantment
	If ~ is in your opening hand, you may begin the game with it on the battlefield.
	Whenever you tap a creature for mana, add an additional |G.
	|6|G|G: Put a +1/+1 counter on each creature you control.
	*/
	if( ! is_humiliated(player, card, AL_TRIG) ){
		if ((event == EVENT_COUNT_MANA || event == EVENT_TAP_CARD) && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE)){
			// See comments in card_mana_flare().

			if (!in_play(player, card)){
				return 0;
			}

			if (event == EVENT_COUNT_MANA){
				if (is_tapped(affected_card_controller, affected_card) || get_card_instance(affected_card_controller, affected_card)->state & STATE_SUMMON_SICK
					|| !can_produce_mana(affected_card_controller, affected_card) ){
					return 0;
				}

				declare_mana_available(affected_card_controller, COLOR_GREEN, 1);
			} else {	// event == EVENT_TAP_CARD
				if (tapped_for_mana_color >= 0){
					produce_mana(affected_card_controller, COLOR_GREEN, 1);
				}
			}
		}
	}
	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XG(6, 2), 0, NULL, NULL);
}

int card_leyline_of_combustion(int player, int card, event_t event){
	/*
	CARD_ID_LEYLINE_OF_COMBUSTION	20365
	Leyline of Combustion	|2|R|R
	Enchantment
	If ~ is in your opening hand, you may begin the game with it on the battlefield.
	Whenever you and/or at least one permanent you control becomes the target of a spell or ability an opponent controls, ~ deals 2 damage to that player.
	*/
	if( ! in_play(player, card) || is_humiliated(player, card, AL_TRIG) ){
		return global_enchantment(player, card, event);
	}
	if( any_becomes_target(player, card, event, player, -1, TYPE_PERMANENT, -1, TYPE_ANY, 1-player, RESOLVE_TRIGGER_MANDATORY) ){
		damage_player(1-player, 2, player, card);
	}
/*
	if( becomes_target_of_spell_or_effect(player, card, event, player, -1, 1-player) ){
		damage_player(1-player, 2, player, card);
	}*/

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_LIGHTNING_STORMKIN	20366 => 0x200bb46 card_ambush_party
	Lightning Stormkin	|U|R
	Creature - Elemental Wizard 2/2
	Flying
	Haste (This creature can attack and |T as soon as it comes under your control.)
	*/

	/*
	CARD_ID_LOTUS_FIELD	20367
	Lotus Field	""
	Land
	Hexproof
	~ enters the battlefield tapped.
	When ~ enters the battlefield, sacrifice two lands.
	|T: Add three mana of any one color.
	*/

	/*
	CARD_ID_LOXODON_LIFECHANTER	20368
	Loxodon Lifechanter	|5|W
	Creature - Elephant Cleric 4/6
	When ~ enters the battlefield, you may have your life total become the total toughness of creatures you control.
	|5|W: ~ gets +X/+X until end of turn, where X is your life total.
	*/

	/*
	CARD_ID_MANIFOLD_KEY	20369
	Manifold Key	|1
	Artifact
	|1, |T: Untap another target artifact.
	|3, |T: Target creature can't be blocked this turn.
	*/

	/*
	CARD_ID_MARAUDING_RAPTOR	20370
	Marauding Raptor	|1|R
	Creature - Dinosaur 2/3
	Creature spells you cast cost |1 less to cast.
	Whenever another creature enters the battlefield under your control, ~ deals 2 damage to it. If a Dinosaur is dealt damage this way, ~ gets +2/+0 until end of turn.
	*/

	/*
	CARD_ID_MASK_OF_IMMOLATION	20371
	Mask of Immolation	|1|R
	Artifact - Equipment
	When ~ enters the battlefield, create a 1/1 |Sred Elemental creature token, then attach ~ to it.
	Equipped creature has "Sacrifice this creature: It deals 1 damage to any target."
	Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_MASTERFUL_REPLICATION	20372
	Masterful Replication	|5|U
	Instant
	Choose one -
	* Create two 3/3 colorless Golem artifact creature tokens.
	* Choose target artifact you control. Each other artifact you control becomes a copy of that artifact until end of turn.
	*/

	/*
	CARD_ID_MOAT_PIRANHAS	20373 => 0x401000 vanilla
	Moat Piranhas	|1|U
	Creature - Fish 3/3
	Defender (This creature can't attack.)
	*/

static int moldervine_reclamation_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_MOLDERVINE_RECLAMATION ){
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
			count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, 0, 0);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			gain_life(player, 1);

		draw_cards(player, amount);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_moldervine_reclamation(int player, int card, event_t event){
	/*
	CARD_ID_MOLDERVINE_RECLAMATION	20374
	Moldervine Reclamation	|3|B|G
	Enchantment
	Whenever a creature you control dies, you gain 1 life and draw a card.
	*/

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == moldervine_reclamation_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &moldervine_reclamation_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, 0, 0);

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && get_card_instance(player, card)->kill_code <= 0 ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			gain_life(player, 1);

		draw_cards(player, amount);
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_MU_YANLING_CELESTIAL_WIND	20375
	Mu Yanling, Celestial Wind	|4|U|U
	Legendary Planeswalker - Yanling (5)
	+1: Until your next turn, up to one target creature gets -5/-0.
	-3: Return up to two target creatures to their owners' hands.
	-7: Creatures you control with flying get +5/+5 until end of turn.
	*/
static int fx_yanling_debuff(int player, int card, event_t event){
  if (event == EVENT_POWER)
	{
	  card_instance_t* inst = get_card_instance(player, card);
	  if (affect_me(inst->damage_target_player, inst->damage_target_card))
		event_result -= 2;
	}
  if (event == EVENT_ABILITIES)
	{
	  card_instance_t* inst = get_card_instance(player, card);
	  if (affect_me(inst->damage_target_player, inst->damage_target_card))
		event_result &= ~KEYWORD_FLYING;
	}

  if (event == EVENT_BEGIN_TURN && current_turn == player)
	kill_card(player, card, KILL_EXILE);

  return 0;
}
int card_mu_yanling_sky_dancer(int player, int card, event_t event){
	/*
	CARD_ID_MU_YANLING_SKY_DANCER	20376
	Mu Yanling, Sky Dancer	|1|U|U
	Legendary Planeswalker - Yanling (2)
	+2: Until your next turn, up to one target creature gets -2/-0 and loses flying.
	-3: Create a 4/4 |Sblue Elemental Bird creature token with flying.
	-8: You get an emblem with "|H1Islands you control have '|T: Draw a card.'"
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 2);
	}

	enum{
		CHOICE_DEBUFF = 1,
		CHOICE_TOKEN,
		CHOICE_EMBLEM,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;
	td.allow_cancel = 3;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;
		int p3 = check_battlefield_for_id(player, CARD_ID_MU_YANLING_SKY_DANCER_EMBLEM) ? -25 : (5*count_subtype(player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_ISLAND)))+((count_counters(player, card, COUNTER_LOYALTY)*5)-25);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Debuff a creature", 	1, 	10*can_target(&td), 	+2,
							"Elemental Bird token",		 	1,	10, 					-3,
							"Emblem", 				1, 	p3, 				-8);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DEBUFF ){
			instance->number_of_targets = 0;
			new_pick_target(&td, "TARGET_CREATURE", 0, 0);
			if (instance->targets[0].card == -1){
				cancel = 1;
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DEBUFF && valid_target(&td)){
			create_targetted_legacy_effect(player, card, fx_yanling_debuff, instance->targets[0].player, instance->targets[0].card);
		}

		if( choice == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ELEMENTAL_BIRD, &token);
			token.pow = token.tou = 4;
			token.color_forced = COLOR_TEST_BLUE;
			generate_token(&token);
		}

		if( choice == CHOICE_EMBLEM ){
			int emblem = generate_token_by_id(player, card, CARD_ID_MU_YANLING_SKY_DANCER_EMBLEM);
			card_instance_t* em = get_card_instance(player, emblem);
			em->targets[1].player = get_hacked_subtype(instance->parent_controller, instance->parent_card, SUBTYPE_ISLAND);
			em->hack_mode[2] = instance->hack_mode[2];
		}

	}

	return planeswalker(player, card, event, 2);
}

int card_mu_yanling_sky_dancer_emblem(int player, int card, event_t event){
	/*
	CARD_ID_MU_YANLING_SKY_DANCER_EMBLEM	20377
	Mu Yanling, Sky Dancer Emblem	""(null-expansion)
	Emblem - Yanling
	|H1Islands you control have "|T: Draw a card."
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.required_subtype = get_card_instance(player, card)->targets[1].player;
	td.allowed_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_a_card(player);
	}

	return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0,
															NULL, NULL, &td, 1);
}

int card_mystic_forge(int player, int card, event_t event){
	/*
	CARD_ID_MYSTIC_FORGE	20378
	Mystic Forge	|4
	Artifact
	You may look at the top card of your library any time.
	You may cast the top card of your library if it's an artifact card or a colorless nonland card.
	|T, Pay 1 life: Exile the top card of your library.
	*/
	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		int rv, iid = deck_ptr[player][0];
		if ( iid != -1 && (is_what(-1, deck_ptr[player][0], TYPE_ARTIFACT) || (get_color_by_internal_id(player, deck_ptr[player][0]) == COLOR_TEST_COLORLESS && !is_what(-1, deck_ptr[player][0], TYPE_LAND))) && has_mana_to_cast_iid(player, event, iid) && (rv = can_legally_play_iid_now(player, iid, event)) )
			return rv;

		return deck_ptr[player][0] != -1 || generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 1, NULL, NULL);
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_PLAY,
		CHOICE_EXILE
	};

	if( event == EVENT_ACTIVATE ){
		int ab1 = !IS_AI(player) && deck_ptr[player][0] != -1;
		int ab2 = deck_ptr[player][0] != -1 && (is_what(-1, deck_ptr[player][0], TYPE_ARTIFACT) || (((get_color_by_internal_id(player, deck_ptr[player][0]) & COLOR_TEST_COLORLESS) || get_color_by_internal_id(player, deck_ptr[player][0]) == 0 /*Devoid*/) && !is_what(-1, deck_ptr[player][0], TYPE_LAND))) && can_legally_play_iid_now(player, deck_ptr[player][0], event) && has_mana_to_cast_iid(player, event, deck_ptr[player][0]);
		int ab3 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 1, NULL, NULL);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Check top card of deck", ab1, 0,
							"Play top card", ab2, 10,
							"Exile top of library", ab3, ab2 ? -10 : 5);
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
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 1, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		if( get_card_instance(player, card)->info_slot == CHOICE_EXILE )
			rfg_top_card_of_deck(player);

	return 0;
}

	/*
	CARD_ID_NIGHTPACK_AMBUSHER	20379
	Nightpack Ambusher	|2|G|G
	Creature - Wolf 4/4
	Flash
	Other Wolves and Werewolves you control get +1/+1.
	At the beginning of your end step, if you didn't cast a spell this turn, create a 2/2 |Sgreen Wolf creature token.
	*/

	/*
	CARD_ID_NIMBLE_BIRDSTICKER	20380 => 0x401000 vanilla
	Nimble Birdsticker	|2|R
	Creature - Goblin 2/3
	Reach (This creature can block creatures with flying.)
	*/

int card_noxious_grasp(int player, int card, event_t event){
	/*
	CARD_ID_NOXIOUS_GRASP	20381
	Noxious Grasp	|1|B
	Instant
	Destroy target creature or planeswalker that's |Sgreen or |Swhite. You gain 1 life.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN) | get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, KILL_DESTROY);
			gain_life(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, get_sleighted_color_text2(player, card, "Select target creature that's %s or %s .", COLOR_GREEN, COLOR_WHITE), 1, NULL);
}

	/*
	CARD_ID_OCTOPROPHET	20382 => 0x200ae58 card_horizon_scholar
	Octoprophet	|3|U
	Creature - Octopus 3/3
	When ~ enters the battlefield, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.)
	*/

	/*
	CARD_ID_OGRE_SIEGEBREAKER	20383
	Ogre Siegebreaker	|2|B|R
	Creature - Ogre Berserker 4/3
	|2|B|R: Destroy target creature that was dealt damage this turn.
	*/

int card_omnath_locus_of_the_roil(int player, int card, event_t event){
	/*
	CARD_ID_OMNATH_LOCUS_OF_THE_ROIL	20384
	Omnath, Locus of the Roil	|1|G|U|R
	Legendary Creature - Elemental 3/3
	When ~ enters the battlefield, it deals damage to any target equal to the number of Elementals you control.
	Whenever a land enters the battlefield under your control, put a +1/+1 counter on target Elemental you control. If you control eight or more lands, draw a card.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	landfall(player, card, event);

	if( event == EVENT_ETB_ABILITY && trigger_cause_controller == player && trigger_cause == card ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, count_subtype(player, -1, SUBTYPE_ELEMENTAL));
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	if( event == EVENT_ETB_ABILITY && trigger_cause_controller == player && trigger_cause != card ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.required_subtype = SUBTYPE_ELEMENTAL;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target Elemental.", 0, GS_LITERAL_PROMPT) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;

		if(count_permanents_by_type(player, TYPE_LAND) >= 8)
			draw_a_card(player);
	}

	return 0;
}

	/*
	CARD_ID_OVERGROWTH_ELEMENTAL	20385
	Overgrowth Elemental	|2|G
	Creature - Elemental 3/2
	When ~ enters the battlefield, put a +1/+1 counter on another target Elemental you control.
	Whenever another creature you control dies, you gain 1 life. If that creature was an Elemental, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_PACK_MASTIFF	20386
	Pack Mastiff	|1|R
	Creature - Hound 2/2
	|1|R: Each creature you control named ~ gets +1/+0 until end of turn.
	*/

	/*
	CARD_ID_PATTERN_MATCHER	20387
	Pattern Matcher	|4
	Artifact Creature - Golem 3/3
	When ~ enters the battlefield, you may search your library for a card with the same name as another creature you control, reveal it, put it into your hand, then shuffle your library.
	*/

	/*
	CARD_ID_PORTAL_OF_SANCTUARY	20388
	Portal of Sanctuary	|2|U
	Artifact
	|1, |T: Return target creature you control and each Aura attached to it to their owners' hands. Activate this ability only during your turn.
	*/

int card_pyroclastic_elemental(int player, int card, event_t event){
	/*
	CARD_ID_PYROCLASTIC_ELEMENTAL	20389
	Pyroclastic Elemental	|3|R|R
	Creature - Elemental 5/4
	|1|R|R: ~ deals 1 damage to target player.
	*/
	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_NONE);
	td.zone = TARGET_ZONE_PLAYERS;

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		damage_target0(player, card, 1);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(1, 2), 0, &td, "TARGET_PLAYER");
}

	/*
	CARD_ID_RAPACIOUS_DRAGON	20390 => 0x2012081 card_prosperous_pirates
	Rapacious Dragon	|4|R
	Creature - Dragon 3/3
	Flying
	When ~ enters the battlefield, create two Treasure tokens. (They're artifacts with "|T, Sacrifice this artifact: Add one mana of any color.")
	*/

	/*
	CARD_ID_RECKLESS_AIR_STRIKE	20391
	Reckless Air Strike	|R
	Sorcery
	Choose one -
	* ~ deals 3 damage to target creature with flying.
	* Destroy target artifact.
	*/

	/*
	CARD_ID_REPEATED_REVERBERATION	20392
	Repeated Reverberation	|2|R|R
	Instant
	When you next cast an instant spell, cast a sorcery spell, or activate a loyalty ability this turn, copy that spell or ability twice. You may choose new targets for the copies.
	*/

	/*
	CARD_ID_RETRIBUTIVE_WAND	20393
	Retributive Wand	|3
	Artifact
	|3, |T: ~ deals 1 damage to any target.
	When ~ is put into a graveyard from the battlefield, it deals 5 damage to any target.
	*/

	/*
	CARD_ID_RIENNE_ANGEL_OF_REBIRTH	20394
	Rienne, Angel of Rebirth	|2|R|G|W
	Legendary Creature - Angel 5/4
	Flying
	Other multicolored creatures you control get +1/+0.
	Whenever another multicolored creature you control dies, return it to its owner's hand at the beginning of the next end step.
	*/

int card_risen_reef(int player, int card, event_t event){
	/*
	CARD_ID_RISEN_REEF	20395
	Risen Reef	|1|G|U
	Creature - Elemental 1/1
	Whenever ~ or another Elemental enters the battlefield under your control, look at the top card of your library. If it's a land card, you may put it onto the battlefield tapped. If you don't put the card onto the battlefield, put it into your hand.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG))){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_ELEMENTAL;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		int* deck = deck_ptr[player];
		if (deck[0] == -1)
			return 0;

		int play = 0;
		if (player == AI || ai_is_speculating == 1)
			play = is_what(-1, deck[0], TYPE_LAND);
		else{
			if (is_what(-1, deck[0], TYPE_LAND))
				play = reveal_card_optional_iid(player, card, deck[0], "Put on the battlefield tapped");
			else
				reveal_card_iid(player, card, deck[0]);
		}


		int iid = deck[0];
		remove_card_from_deck(player, 0);
		int card_added = add_card_to_hand(player, iid);
		if(play){
			get_card_instance(player, card_added)->state |= STATE_TAPPED;
			put_into_play(player, card_added);
		}
	}
	return 0;
}

int card_rotting_regisaur(int player, int card, event_t event){
	/*
	CARD_ID_ROTTING_REGISAUR	20396
	Rotting Regisaur	|2|B
	Creature - Zombie Dinosaur 7/6
	At the beginning of your upkeep, discard a card.
	*/
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		discard(player, 0, player);
	}

	return 0;
}

	/*
	CARD_ID_SALVAGER_OF_RUIN	20397
	Salvager of Ruin	|3
	Artifact Creature - Construct 2/1
	Sacrifice ~: Choose target permanent card in your graveyard that was put there from the battlefield this turn. Return it to your hand.
	*/

	/*
	CARD_ID_SAVAGE_GORGER	20398
	Savage Gorger	|1|B|B
	Creature - Vampire 1/1
	Flying
	At the beginning of your end step, if an opponent lost life this turn, put a +1/+1 counter on ~. (Damage causes loss of life.)
	*/

	/*
	CARD_ID_SAVANNAH_SAGE	20399 => 0x20056e7 card_venerable_monk
	Savannah Sage	|1|W
	Creature - Cat Cleric 2/2
	When ~ enters the battlefield, you gain 2 life.
	*/

	/*
	CARD_ID_SCAMPERING_SCORCHER	20400
	Scampering Scorcher	|3|R
	Creature - Elemental 1/1
	When ~ enters the battlefield, create two 1/1 |Sred Elemental creature tokens. Elementals you control gain haste until end of turn. (They can attack and |T this turn.)
	*/

	/*
	CARD_ID_SCHEMING_SYMMETRY	20401
	Scheming Symmetry	|B
	Sorcery
	Choose two target players. Each of them searches their library for a card, then shuffles their library and puts that card on top of it.
	*/

	/*
	CARD_ID_SCHOLAR_OF_THE_AGES	20402
	Scholar of the Ages	|5|U|U
	Creature - Human Wizard 3/3
	When ~ enters the battlefield, return up to two target instant and/or sorcery cards from your graveyard to your hand.
	*/

int card_scorch_spitter(int player, int card, event_t event){
	/*
	CARD_ID_SCORCH_SPITTER	20403
	Scorch Spitter	|R
	Creature - Elemental Lizard 1/1
	Whenever ~ attacks, it deals 1 damage to the player or planeswalker it's attacking.
	*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int attacking = planeswalker_its_attacking(player, card);
		if (attacking != -2){
			damage_creature(1-current_turn, attacking, 1, player, card);
		}
	}
	return 0;
}

	/*
	CARD_ID_SEASON_OF_GROWTH	20404
	Season of Growth	|1|G
	Enchantment
	Whenever a creature enters the battlefield under your control, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
	Whenever you cast a spell that targets a creature you control, draw a card.
	*/

	/*
	CARD_ID_SEPHARA_SKYS_BLADE	20405
	Sephara, Sky's Blade	|4|W|W|W
	Legendary Creature - Angel 7/7
	You may pay |W and tap four untapped creatures you control with flying rather than pay this spell's mana cost.
	Flying, lifelink
	Other creatures you control with flying have indestructible. (Damage and effects that say "destroy" don't destroy them.)
	*/

	/*
	CARD_ID_SHARED_SUMMONS	20406
	Shared Summons	|3|G|G
	Instant
	Search your library for up to two creature cards with different names, reveal them, put them into your hand, then shuffle your library.
	*/

int card_shifting_ceratops(int player, int card, event_t event){
	/*
	CARD_ID_SHIFTING_CERATOPS	20407
	Shifting Ceratops	|2|G|G
	Creature - Dinosaur 5/4
	This spell can't be countered.
	Protection from |Sblue (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Sblue.)
	|G: ~ gains your choice of reach, trample, or haste until end of turn.
	*/
	cannot_be_countered(player, card, event);

	if( event == EVENT_CLEANUP ){
		card_instance_t *instance = get_card_instance( player, card);
		instance->targets[1].player = instance->targets[1].card = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_REACH = 1,
		CHOICE_TRAMPLE,
		CHOICE_HASTE,
	};

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int green_ability = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_G(1), 0, NULL, NULL);
		int actual_key = get_abilities(player, card, EVENT_ABILITIES, -1);
		actual_key |= (instance->targets[1].player > -1 ? instance->targets[1].player : 0);
		int actual_skey = get_special_abilities(player, card);
		actual_skey |= (instance->targets[1].card > -1 ? instance->targets[1].card : 0);

		int priorities[6] = {0};
		priorities[CHOICE_REACH] = !(actual_key & KEYWORD_REACH) && current_turn != player && current_phase == PHASE_BEFORE_BLOCKING &&
									! blocking(player, card, event) ? 10 : 1;
		priorities[CHOICE_TRAMPLE] = !(actual_key & KEYWORD_TRAMPLE) && current_phase == PHASE_AFTER_BLOCKING &&
									! is_unblocked(player, card) ? 10 : 1;
		priorities[CHOICE_HASTE] = !(actual_skey & SP_KEYWORD_HASTE) && current_phase < PHASE_DECLARE_ATTACKERS &&
									current_turn == player && is_sick(player, card) ? 10 : 1;

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Reach", 			green_ability, priorities[1],
							"Trample", 			green_ability, priorities[2],
							"Haste", 			green_ability, priorities[3]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_REACH || choice == CHOICE_TRAMPLE || choice == CHOICE_HASTE ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_G(1)) ){
				if( instance->targets[1].player < -1 ){
					instance->targets[1].player = 0;
				}
				if( instance->targets[1].card < -1 ){
					instance->targets[1].card = 0;
				}
				instance->targets[1].card |= (choice == CHOICE_REACH ? KEYWORD_REACH : 0);
				instance->targets[1].player |= (choice == CHOICE_TRAMPLE ? KEYWORD_TRAMPLE : 0);
				instance->targets[1].card |= (choice == CHOICE_HASTE ? SP_KEYWORD_HASTE : 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_REACH ){
			pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
									KEYWORD_REACH, 0 );
		}
		if( choice == CHOICE_TRAMPLE ){
			pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
									KEYWORD_TRAMPLE, 0 );
		}
		if( choice == CHOICE_HASTE ){
			pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
									0, SP_KEYWORD_HASTE );
		}
	}

	return 0;
}

	/*
	CARD_ID_SILVERBACK_SHAMAN	20408 => 0x2004201 card_darkslick_drake
	Silverback Shaman	|3|G|G
	Creature - Ape Shaman 5/4
	Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
	When ~ dies, draw a card.
	*/

	/*
	CARD_ID_SKYKNIGHT_VANGUARD	20409
	Skyknight Vanguard	|R|W
	Creature - Human Knight 1/2
	Flying
	Whenever ~ attacks, create a 1/1 |Swhite Soldier creature token that's tapped and attacking.
	*/

	/*
	CARD_ID_SORCERER_OF_THE_FANG	20410
	Sorcerer of the Fang	|1|B
	Creature - Human Wizard 1/3
	|5|B, |T: ~ deals 2 damage to target opponent or planeswalker.
	*/

	/*
	CARD_ID_SORINS_GUIDE	20411
	Sorin's Guide	|3|B|B
	Creature - Vampire 4/2
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Sorin, Vampire Lord, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

int card_sorin_imperious_bloodlord(int player, int card, event_t event){
	/*
	CARD_ID_SORIN_IMPERIOUS_BLOODLORD	20412
	Sorin, Imperious Bloodlord	|2|B
	Legendary Planeswalker - Sorin (4)
	+1: Target creature you control gains deathtouch and lifelink until end of turn. If it's a Vampire, put a +1/+1 counter on it.
	+1: You may sacrifice a Vampire. When you do, ~ deals 3 damage to any target and you gain 3 life.
	-3: You may put a Vampire creature card from your hand onto the battlefield.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_PUMP = 1,
		CHOICE_DAMAGE,
		CHOICE_CHEAT,
	};

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;
	td1.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td2.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a Vampire creture card.");
	test.subtype = SUBTYPE_VAMPIRE;


	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Pump a creature", 			can_target(&td1), 	10, 																+1,
							"Sac for damage", 			1,					count_subtype(player, TYPE_CREATURE, SUBTYPE_VAMPIRE) ? 10 : 0,		+1,
							"Put a Vampire into play", 	1, 					count_subtype_in_hand(player, SUBTYPE_VAMPIRE) ? 15 : 0, 			-3);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_PUMP ){
			new_pick_target(&td1, "TARGET_CREATURE_YOU_CONTROL", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_PUMP && valid_target(&td1) ){
			pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_LIFELINK);
			if( has_subtype(instance->targets[0].player, instance->targets[0].card, SUBTYPE_VAMPIRE) )
				add_1_1_counter(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		}

		if( choice == CHOICE_DAMAGE ){
			if( !new_sacrifice(player, card, player, 0, &test) ){
				return 0;
			}
			if( pick_target(&td2, "TARGET_ANY") ){
				damage_target0(player, card, 3);
				gain_life(player, 3);
			}
		}

		if( choice == CHOICE_CHEAT ){
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		}
	}

	return planeswalker(player, card, event, 4);
}

	/*
	CARD_ID_SORIN_VAMPIRE_LORD	20413
	Sorin, Vampire Lord	|4|B|B
	Legendary Planeswalker - Sorin (4)
	+1: Up to one target creature gets +2/+0 until end of turn.
	-2: ~ deals 4 damage to any target. You gain 4 life.
	-8: Until end of turn, each Vampire you control gains "|T: Gain control of target creature."
	*/

	/*
	CARD_ID_SPECTRAL_SAILOR	20414 => 0x2003fd6 card_azure_mage
	Spectral Sailor	|U
	Creature - Spirit Pirate 1/1
	Flash (You may cast this spell any time you could cast an instant.)
	Flying
	|3|U: Draw a card.
	*/

	/*
	CARD_ID_SQUAD_CAPTAIN	20415
	Squad Captain	|4|W
	Creature - Human Soldier 2/2
	Vigilance (Attacking doesn't cause this creature to tap.)
	~ enters the battlefield with a +1/+1 counter on it for each other creature you control.
	*/

	/*
	CARD_ID_STARFIELD_MYSTIC	20416
	Starfield Mystic	|1|W
	Creature - Human Cleric 2/2
	Enchantment spells you cast cost |1 less to cast.
	Whenever an enchantment you control is put into a graveyard from the battlefield, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_STEADFAST_SENTRY	20417 => 0x200f255 card_lawless_broker
	Steadfast Sentry	|2|W
	Creature - Human Soldier 3/2
	Vigilance (Attacking doesn't cause this creature to tap.)
	When ~ dies, put a +1/+1 counter on target creature you control.
	*/

static const char* is_legendary_by_iid(int who_chooses, int player, int card, int source_player, int source_card){
	if( is_legendary(player, card) )
	{
		return NULL;
	}
	return "must be a Legendary spell";
}
int card_tales_end(int player, int card, event_t event){
	/*
	CARD_ID_TALES_END	20418
	Tale's End	|1|U
	Instant
	Counter target activated ability, triggered ability, or legendary spell.
	*/
  card_instance_t* instance = get_card_instance(player, card);

  target_definition_t td_spell;
  counterspell_target_definition(player, card, &td_spell, 0);
  td_spell.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td_spell.extra = target_predicate_extra(is_legendary_by_iid);
  if (event == EVENT_CAN_CAST)
	{
	  if (counterspell(player, card, event, &td_spell, 0))
		{
		  instance->info_slot = 1;
		  return 99;
		}
	  if (can_counter_activated_ability(player, card, event, NULL))
		{
		  instance->info_slot = 2;
		  return 99;
		}
	  if (can_counter_triggered_ability(player, card, event, NULL))
		{
		  instance->info_slot = 3;
		  return 99;
		}
	  return 0;
	}
  else if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  instance->number_of_targets = 0;
	  if (instance->info_slot == 1)
		counterspell(player, card, event, &td_spell, 0);
	  else if (instance->info_slot == 2)
		cast_counter_activated_ability(player, card, 0);
	  else if (instance->info_slot == 3)
		cast_counter_triggered_ability(player, card, 0);
	}
  else if (event == EVENT_RESOLVE_SPELL)
	{
	  if (instance->info_slot == 1)
		counterspell(player, card, event, &td_spell, 0);	// destroys card
	  else if (instance->info_slot == 2 && resolve_counter_activated_ability(player, card, NULL, 0))
		kill_card(player, card, KILL_DESTROY);
	  else if (instance->info_slot == 3 && resolve_counter_triggered_ability(player, card, NULL, 0))
		kill_card(player, card, KILL_DESTROY);
	}
  else
	return counterspell(player, card, event, &td_spell, 0);

  return 0;
}

	/*
	CARD_ID_THICKET_CRASHER	20419
	Thicket Crasher	|3|G
	Creature - Elemental Rhino 4/3
	Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
	Other Elementals you control have trample.
	*/

	/*
	CARD_ID_THIRSTING_BLOODLORD	20420 => 0x201029a card_legion_lieutenant
	Thirsting Bloodlord	|2|B|B
	Creature - Vampire 3/3
	Other Vampires you control get +1/+1.
	*/

	/*
	CARD_ID_THOUGHT_DISTORTION	20421
	Thought Distortion	|4|B|B
	Sorcery
	This spell can't be countered.
	Target opponent reveals their hand. Exile all noncreature, nonland cards from that player's hand and graveyard.
	*/

int card_thunderkin_awakener(int player, int card, event_t event){
	/*
	CARD_ID_THUNDERKIN_AWAKENER	20422
	Thunderkin Awakener	|1|R
	Creature - Elemental Shaman 1/2
	Haste
	Whenever ~ attacks, choose target Elemental creature card in your graveyard with toughness less than ~'s toughness. Return that card to the battlefield tapped and attacking. 
		Sacrifice it at the beginning of the next end step.
	*/
	store_attackers(player, card, event, 0, player, card, NULL);

	if (xtrigger_condition() == XTRIGGER_ATTACKING && affect_me(player, card) && reason_for_trigger_controller == player){
		if( graveyard_has_shroud(player) )
			return 0;
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.toughness = get_toughness(player, card);
		this_test.toughness_flag = F5_TOUGHNESS_LESSER_THAN_VALUE;
		if( ! new_special_count_grave(player, &this_test) )
			return 0;
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);
	}

	if ( event == EVENT_DAT_ABILITY )
	{
		int tou = get_toughness(player, card);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		scnprintf(this_test.message, 100, "Select an Elemental creature card with toughness %d or less.", tou-1);
		this_test.toughness = tou;
		this_test.toughness_flag = F5_TOUGHNESS_LESSER_THAN_VALUE;
		if( ! new_special_count_grave(player, &this_test) )
			return 0;
		int card_added = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY_ATTACKING, 1, AI_MAX_CMC, &this_test);
		create_targetted_legacy_effect(player, card, &haste_and_sacrifice_eot, player, card_added);
	}

	return 0;
}

int card_tomebound_lich(int player, int card, event_t event){
	/*
	CARD_ID_TOMEBOUND_LICH	20423
	Tomebound Lich	|1|U|B
	Creature - Zombie Wizard 1/3
	Deathtouch (Any amount of damage this deals to a creature is enough to destroy it.)
	Lifelink (Damage dealt by this creature also causes you to gain that much life.)
	Whenever ~ enters the battlefield or deals combat damage to a player, draw a card, then discard a card.
	*/
	deathtouch(player, card, event);
	lifelink(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ||
		damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER)
	){
		draw_a_card(player);
		discard(player, 0, player);
	}
	return 0;
}

	/*
	CARD_ID_TWINBLADE_PALADIN	20424
	Twinblade Paladin	|3|W
	Creature - Human Knight 3/3
	Whenever you gain life, put a +1/+1 counter on ~.
	As long as you have 25 or more life, ~ has double strike. (It deals both first-strike and regular combat damage.)
	*/

	/*
	CARD_ID_UNCHAINED_BERSERKER	20425
	Unchained Berserker	|1|R
	Creature - Human Berserker 1/1
	Protection from |Swhite (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Swhite.)
	~ gets +2/+0 as long as it's attacking.
	*/

	/*
	CARD_ID_UNHOLY_INDENTURE	20426
	Unholy Indenture	|2|B
	Enchantment - Aura
	Enchant creature
	When enchanted creature dies, return that card to the battlefield under your control with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_VAMPIRE_OF_THE_DIRE_MOON	20427 => 0x2001afb card_vampire_nighthawk
	Vampire of the Dire Moon	|B
	Creature - Vampire 1/1
	Deathtouch (Any amount of damage this deals to a creature is enough to destroy it.)
	Lifelink (Damage dealt by this creature also causes you to gain that much life.)
	*/

int vos_legacy(int player, int card, event_t event){
	if( event == EVENT_CAST_SPELL && ! affect_me(player, card) && affected_card_controller == player ){
		state_untargettable(affected_card_controller, affected_card, 1);
	}
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me( player, card ) &&
		reason_for_trigger_controller == affected_card_controller
	  ){
		if( check_state(trigger_cause_controller, trigger_cause, STATE_CANNOT_TARGET) ){
			if(event == EVENT_TRIGGER){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			else if(event == EVENT_RESOLVE_TRIGGER){
					state_untargettable(trigger_cause_controller, trigger_cause, 0);
			}
		}
	}

	if( event == EVENT_STATIC_EFFECTS ){
		player_bits[player] |= PB_PROTECTION;
	}

	if( event == EVENT_PROT_MISC && (BYTE3(event_result) == IPF_QUERY ||
				(BYTE3(event_result) == IPF_TARGET && affected_card_controller == player && affected_card == -1 && attacking_card_controller == 1-player &&
				(get_color(attacking_card_controller, attacking_card) & (COLOR_TEST_BLUE|COLOR_TEST_BLACK)))) )
		event_result |= 1;

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
static int hexpr_ub_legacy(int player, int card, event_t event){
	attached_gets_sp_kw2(player, card, event, SP_KEYWORD2_GRANTED_PROT_MISC);
	card_instance_t* inst = get_card_instance(player, card);
	if( event == EVENT_PROT_MISC && (BYTE3(event_result) == IPF_QUERY || (BYTE3(event_result) == IPF_TARGET && attacking_card_controller != player && affect_me(inst->damage_target_player, inst->damage_target_card) && 
			(get_color(attacking_card_controller, attacking_card) & (COLOR_TEST_BLUE|COLOR_TEST_BLACK)))) )
		event_result |= 1;

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int card_veil_of_summer(int player, int card, event_t event){
	/*
	CARD_ID_VEIL_OF_SUMMER	20428
	Veil of Summer	|G
	Instant
	Draw a card if an opponent has cast a |Sblue or |Sblack spell this turn. Spells you control can't be countered this turn. You and permanents you control gain hexproof from |Sblue and from |Sblack until end of turn. (You and they can't be the targets of |Sblue or |Sblack spells or abilities your opponents control.)
	*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		if( get_stormcolor_count(1-player, get_sleighted_color(player, card, COLOR_BLUE)) || get_stormcolor_count(1-player, get_sleighted_color(player, card, COLOR_BLACK)) )
			draw_a_card(player);
		create_legacy_effect(player, card, &vos_legacy);
		int c;
		for( c=0;c<active_cards_count[player];c++)
			if( in_play(player, c) && is_what(player, c, TYPE_PERMANENT) )
				create_targetted_legacy_effect(player, card, &hexpr_ub_legacy, player, c);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/*
	CARD_ID_VENGEFUL_WARCHIEF	20429
	Vengeful Warchief	|4|B
	Creature - Orc Warrior 4/4
	Whenever you lose life for the first time each turn, put a +1/+1 counter on ~. (Damage causes loss of life.)
	*/

int card_vilis_broker_of_blood(int player, int card, event_t event){
	/*
	CARD_ID_VILIS_BROKER_OF_BLOOD	20430
	Vilis, Broker of Blood	|5|B|B|B
	Legendary Creature - Demon 8/8
	Flying
	|B, Pay 2 life: Target creature gets -1/-1 until end of turn.
	Whenever you lose life, draw that many cards. (Damage causes loss of life.)
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance( player, card );

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td)  ){
			pump_until_eot_merge_previous(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, -1, -1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_B(1), 2, &td, "TARGET_CREATURE");
}

	/*
	CARD_ID_VIVIENS_CROCODILE	20431
	Vivien's Crocodile	|2|G
	Creature - Crocodile Spirit 3/3
	~ gets +1/+1 as long as you control a Vivien planeswalker.
	*/

int card_vivien_arkbow_ranger(int player, int card, event_t event){
	/*
	CARD_ID_VIVIEN_ARKBOW_RANGER	20432
	Vivien, Arkbow Ranger	|1|G|G|G
	Legendary Planeswalker - Vivien (4)
	+1: Distribute two +1/+1 counters among up to two target creatures. They gain trample until end of turn.
	-3: Target creature you control deals damage equal to its power to target creature or planeswalker.
	-5: You may choose a creature card you own from outside the game, reveal it, and put it into your hand.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_COUNTERS = 1,
		CHOICE_BITE,
		CHOICE_WISH,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	target_definition_t td_control;
	default_target_definition(player, card, &td_control, TYPE_CREATURE);
	td_control.allowed_controller = td_control.preferred_controller = player;

	target_definition_t td_cp;
	default_target_definition(player, card, &td_cp, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);


	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Add two +1/+1 counters", 		1, 												10, 			+1,
							"A creature deals damage", 		can_target(&td_control) && can_target(&td_cp),	10, 			-3,
							"Living Wish", 					1, 												20, 			-5);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_COUNTERS ){
			if( target_available(player, card, &td) == 1 ){
				pick_target(&td, "ASHNODS_BATTLEGEAR");	// "Select target creature you control."
			}
			else{
				int max_targ = 2;
				int trgs = 0;
				while( trgs < max_targ && new_pick_target(&td, "ASHNODS_BATTLEGEAR", trgs, 0) ){
					trgs++;
				}
				if( trgs < 2 ){
					spell_fizzled = 1;
				}
			}
		}

		if( choice == CHOICE_BITE ){
			if (!(new_pick_target(&td_control, "ASHNODS_BATTLEGEAR", 0, 1) && new_pick_target(&td_cp, "TARGET_CREATURE_OR_PLANESWALKER", 1, 1)))
				instance->number_of_targets = 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_COUNTERS ){
			if( instance->number_of_targets == 1 ){
				if( valid_target(&td) ){
					add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
					pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, KEYWORD_TRAMPLE, 0);
				}
			}
			else{
				int i;
				for(i=0; i<2; i++){
					if( validate_target(player, card, &td, i) ){
						add_1_1_counter(player, card, instance->targets[i].player, instance->targets[i].card);
						pump_ability_until_eot_no_repeat(instance->parent_controller, instance->parent_card, instance->targets[i].player, instance->targets[i].card, KEYWORD_TRAMPLE, 0);
					}
				}
			}
		}

		if( choice == CHOICE_BITE ){
			if (valid_target(&td_control) && validate_target(player, card, &td_cp, 1))
				damage_creature(instance->targets[1].player, instance->targets[1].card, get_power(instance->targets[0].player, instance->targets[0].card), instance->targets[0].player, instance->targets[0].card);
		}

		if( choice == CHOICE_WISH ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			generic_wish_effect(player, card, &test, CARD_ID_SHIFTING_CERATOPS);
		}

	}

	return planeswalker(player, card, event, 4);
}

	/*
	CARD_ID_VIVIEN_NATURES_AVENGER	20433
	Vivien, Nature's Avenger	|4|G|G
	Legendary Planeswalker - Vivien (3)
	+1: Put three +1/+1 counters on up to one target creature.
	-1: Reveal cards from the top of your library until you reveal a creature card. Put that card into your hand and the rest on the bottom of your library in a random order.
	-6: Target creature gets +10/+10 and gains trample until end of turn.
	*/

int card_voracious_hydra(int player, int card, event_t event){
	/*
	CARD_ID_VORACIOUS_HYDRA	20434
	Voracious Hydra	|X|G|G
	Creature - Hydra 0/1
	Trample
	~ enters the battlefield with X +1/+1 counters on it.
	When ~ enters the battlefield, choose one -
	* Double the number of +1/+1 counters on ~.
	* ~ fights target creature you don't control.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) && ! is_token(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, get_card_instance(player, card)->info_slot);
	}
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		if( DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_AUTOCHOOSE_IF_1, "Double +1/+1 counters", 1, 10, "Fight", can_target(&td), 8) == 1 ){
			add_1_1_counters(player, card, player, card, count_counters(player, card, COUNTER_P1_P1));
		}
		else{
			if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, 0) ){
				fight(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
			}
		}
	}
	return 0;
}

	/*
	CARD_ID_WAKEROOT_ELEMENTAL	20435
	Wakeroot Elemental	|4|G|G
	Creature - Elemental 5/5
	|G|G|G|G|G: Untap target land you control. It becomes a 5/5 Elemental creature with haste. It's still a land. (This effect lasts as long as that land remains on the battlefield.)
	*/

	/*
	CARD_ID_WATERKIN_SHAMAN	20436
	Waterkin Shaman	|1|U
	Creature - Elemental Shaman 2/1
	Whenever a creature with flying enters the battlefield under your control, ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_WILDFIRE_ELEMENTAL	20437
	Wildfire Elemental	|2|R|R
	Creature - Elemental 3/3
	Whenever an opponent is dealt noncombat damage, creatures you control get +1/+0 until end of turn.
	*/

	/*
	CARD_ID_WINGED_WORDS	20438
	Winged Words	|2|U
	Sorcery
	This spell costs |1 less to cast if you control a creature with flying.
	Draw two cards.
	*/

	/*
	CARD_ID_WOLFRIDERS_SADDLE	20439
	Wolfrider's Saddle	|3|G
	Artifact - Equipment
	When ~ enters the battlefield, create a 2/2 |Sgreen Wolf creature token, then attach ~ to it.
	Equipped creature gets +1/+1 and can't be blocked by more than one creature.
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_WOODLAND_CHAMPION	20440
	Woodland Champion	|1|G
	Creature - Elf Scout 2/2
	Whenever one or more tokens enter the battlefield under your control, put that many +1/+1 counters on ~.
	*/

	/*
	CARD_ID_WOODLAND_MYSTIC	20441 => 0x200abc9 card_elvish_mystic
	Woodland Mystic	|1|G
	Creature - Elf Druid 1/1
	|T: Add |G.
	*/

	/*
	CARD_ID_YANLINGS_HARBINGER	20442
	Yanling's Harbinger	|3|U|U
	Creature - Bird 2/4
	Flying
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Mu Yanling, Celestial Wind, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_YAROKS_FENLURKER	20443
	Yarok's Fenlurker	|B|B
	Creature - Horror 1/1
	When ~ enters the battlefield, each opponent exiles a card from their hand.
	|2|B: ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_YAROKS_WAVECRASHER	20444 => 0x200d58b card_ambush_krotiq
	Yarok's Wavecrasher	|3|U
	Creature - Elemental 4/4
	When ~ enters the battlefield, return another creature you control to its owner's hand.
	*/

int card_yarok_the_desecrated(int player, int card, event_t event){
	/*
	CARD_ID_YAROK_THE_DESECRATED	20445
	Yarok, the Desecrated	|2|B|G|U
	Legendary Creature - Elemental Horror 3/5
	Deathtouch, lifelink
	If a permanent entering the battlefield causes a triggered ability of a permanent you control to trigger, that ability triggers an additional time.
	*/
	check_legend_rule(player, card, event);
	deathtouch(player, card, event);
	lifelink(player, card, event);
	if(event == EVENT_STATIC_EFFECTS)
		card_counts[player][CCOUNTS_YAROK_THE_DESECRATED]++;
	return 0;
}

