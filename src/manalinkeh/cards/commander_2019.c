#include "manalink.h"
static int goad_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_card > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		attack_if_able(instance->damage_target_player, instance->damage_target_card, event);
	}

	if( event == EVENT_CAN_SKIP_TURN && current_turn == get_card_instance(player, card)->damage_source_player ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
static int goad(int player, int card, int t_player, int t_card){
	/* taking this from https://mtg.fandom.com/wiki/Goad
	* "If the creature can't attack a player other than you, then it must attack you or a planeswalker if it can."
	* So in 1v1, goading makes a creature attack if able */
	int leg = create_targetted_legacy_effect(player, card, &goad_effect, t_player, t_card);
	return leg;
}

	/*
	CARD_ID_AEON_ENGINE	20446
	Aeon Engine	|5
	Artifact
	~ enters the battlefield tapped.
	|T, Exile ~: Reverse the game's turn order. (For example, if play had proceeded clockwise around the table, it now goes counterclockwise.)
	*/

int card_anje_falkenrath(int player, int card, event_t event){
	/*
	CARD_ID_ANJE_FALKENRATH	20447
	Anje Falkenrath	|1|B|R
	Legendary Creature - Vampire 1/3
	Haste
	|T, Discard a card: Draw a card.
	Whenever you discard a card, if it has madness, untap ~.
	*/
	check_legend_rule(player, card, event);
	haste(player, card, event);
	if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) )
		if( cards_data[get_original_internal_card_id(trigger_cause_controller, trigger_cause)].cc[2] == 11 )
			untap_card(player, card);
	if(!IS_GAA_EVENT(event))
		return 0;
	if(event == EVENT_RESOLVE_ACTIVATION)
		draw_a_card(player);

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

	/*
	CARD_ID_ANJES_RAVAGER	20448
	Anje's Ravager	|2|R
	Creature - Vampire Berserker 3/3
	~ attacks each combat if able.
	Whenever ~ attacks, discard your hand, then draw three cards.
	Madness |1|R (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
	*/

int card_apex_altisaur(int player, int card, event_t event){
	/*
	CARD_ID_APEX_ALTISAUR	20449
	Apex Altisaur	|7|G|G
	Creature - Dinosaur 10/10
	When ~ enters the battlefield, it fights up to one target creature you don't control.
	Enrage - Whenever ~ is dealt damage, it fights up to one target creature you don't control.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( (event == EVENT_ETB_ABILITY || damage_dealt_to_me_arbitrary(player, card, event, DDBM_TRIGGER_OPTIONAL, player, card)) ){
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE);
	  td.allowed_controller = 1-player;
	  if (can_target(&td) && new_pick_target(&td, "Select target creature you don't control.", 0, GS_LITERAL_PROMPT))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  inst->number_of_targets = 0;
		  fight(player, card, inst->targets[0].player, inst->targets[0].card);
		}
	}
	return 0;
}

	/*
	CARD_ID_ARCHFIEND_OF_SPITE	20450
	Archfiend of Spite	|5|B|B
	Creature - Demon 6/6
	Flying
	Whenever a source an opponent controls deals damage to ~, that source's controller loses that much life unless they sacrifice that many permanents.
	Madness |3|B|B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
	*/

static int atla_palani_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_ATLA_PALANI_NEST_TENDER ){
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
					}
				}
				test_definition_t test;
				default_test_definition(&test, TYPE_PERMANENT);
				test.subtype = SUBTYPE_EGG;
				count_for_gfp_ability(player, card, event, player, 0, &test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while( amount ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
			amount--;
			kill_card(player, card, KILL_EXILE);
		}
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_atla_palani_nest_tender(int player, int card, event_t event){
	/*
	CARD_ID_ATLA_PALANI_NEST_TENDER	20451
	Atla Palani, Nest Tender	|1|R|G|W
	Legendary Creature - Human Shaman 2/3
	|2, |T: Create a 0/1 |Sgreen Egg creature token with defender.
	Whenever an Egg you control dies, reveal cards from the top of your library until you reveal a creature card. Put that card onto the battlefield and the rest on the bottom of your library in a random order.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == atla_palani_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &atla_palani_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_EGG;
		count_for_gfp_ability(player, card, event, player, 0, &test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			while( amount ){
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
				amount--;
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_token_by_id(player, card, CARD_ID_EGG);
	}


	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

	/*
	CARD_ID_BACKDRAFT_HELLKITE	20452
	Backdraft Hellkite	|3|R|R
	Creature - Dragon 4/4
	Flying
	Whenever ~ attacks, each instant and sorcery card in your graveyard gains flashback until end of turn. The flashback cost is equal to its mana cost.
	*/

	/*
	CARD_ID_BLOODTHIRSTY_BLADE	20453
	Bloodthirsty Blade	|2
	Artifact - Equipment
	Equipped creature gets +2/+0 and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	|1: Attach ~ to target creature an opponent controls. Activate this ability only any time you could cast a sorcery.
	*/

int card_bone_miser(int player, int card, event_t event){
	/*
	CARD_ID_BONE_MISER	20454
	Bone Miser	|4|B
	Creature - Zombie Wizard 4/4
	Whenever you discard a creature card, create a 2/2 |Sblack Zombie creature token.
	Whenever you discard a land card, add |B|B.
	Whenever you discard a noncreature, nonland card, draw a card.
	*/
	if (discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0)){
		int creature = is_what(trigger_cause_controller, trigger_cause, TYPE_CREATURE);
		int land = is_what(trigger_cause_controller, trigger_cause, TYPE_LAND);

		if (creature)
			generate_token_by_id(player, card, CARD_ID_ZOMBIE);

		if (land)
			produce_mana(player, COLOR_BLACK, 2);

		if (!creature && !land)
			draw_a_card(player);
	}
	return 0;
}

static int chainers_legacy(int player, int card, event_t event){
	if( event == EVENT_CAN_ACTIVATE ){
		int i = 0;
		while( get_grave(player)[i] != -1 ){
			if( is_what(-1, get_grave(player)[i], TYPE_CREATURE) )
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
				if( is_what(-1, get_grave(player)[i], TYPE_CREATURE) )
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
		new_default_test_definition(&this_test, TYPE_ANY, "Select a creature card to play.");

		int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
		if( selected != -1 ){
			if( charge_mana_from_id(player, -1, event, cards_data[playable[0][selected]].id) ){
				play_card_in_grave_for_free(player, player, playable[1][selected]);
				cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
				kill_card(player, card, KILL_EXILE);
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
	return 0;
}
int card_chainer_nightmare_adept(int player, int card, event_t event){
	/*
	CARD_ID_CHAINER_NIGHTMARE_ADEPT	20455
	Chainer, Nightmare Adept	|2|B|R
	Legendary Creature - Human Minion 3/2
	Discard a card: You may cast a creature card from your graveyard this turn. Activate this ability only once each turn.
	Whenever a nontoken creature enters the battlefield under your control, if you didn't cast it from your hand, it gains haste until your next turn.
	*/
	check_legend_rule(player, card, event);
	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && not_played_from_hand(trigger_cause_controller, trigger_cause) && affect_me(player, card) && player == reason_for_trigger_controller){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.type_flag = F1_NO_TOKEN;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}
	if( event == EVENT_ETB_ABILITY ){
		int leg = pump_ability_until_eot_no_repeat(player, card, trigger_cause_controller, trigger_cause, 0, SP_KEYWORD_HASTE);
		if(current_turn == player)
			get_card_instance(player, leg)->targets[7].player = 1;	//will be inaccurate with extra turns
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if(event == EVENT_RESOLVE_ACTIVATION)
		create_legacy_activate(player, card, &chainers_legacy);

	return generic_activated_ability(player, card, event, GAA_DISCARD | GAA_ONCE_PER_TURN, MANACOST0, 0, NULL, NULL);
}

	/*
	CARD_ID_CLIFFSIDE_RESCUER	20456
	Cliffside Rescuer	|1|W
	Creature - Kor Soldier 2/2
	Vigilance
	|T, Sacrifice ~: Target permanent you control gains protection from each of your opponents until end of turn. (It can't be blocked, targeted, dealt damage, enchanted, or equipped by anything controlled by those players.)
	*/

	/*
	CARD_ID_COMMANDERS_INSIGNIA	20457
	Commander's Insignia	|2|W|W
	Enchantment
	Creatures you control get +1/+1 for each time you've cast your commander from the command zone this game.
	*/

	/*
	CARD_ID_CURSE_OF_FOOLS_WISDOM	20458
	Curse of Fool's Wisdom	|4|B|B
	Enchantment - Aura Curse
	Enchant player
	Whenever enchanted player draws a card, they lose 2 life and you gain 2 life.
	Madness |3|B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
	*/

int card_dockside_extortionist(int player, int card, event_t event){
	/*
	CARD_ID_DOCKSIDE_EXTORTIONIST	20459
	Dockside Extortionist	|1|R
	Creature - Goblin Pirate 1/2
	When ~ enters the battlefield, create X Treasure tokens, where X is the number of artifacts and enchantments your opponents control. (Treasure tokens are artifacts with "|T, Sacrifice this artifact: Add one mana of any color.")
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		generate_tokens_by_id(player, card, CARD_ID_TREASURE, count_permanents_by_type(1-player, TYPE_ENCHANTMENT | TYPE_ARTIFACT));
	return 0;
}

int card_doomed_artisan(int player, int card, event_t event){
	/*
	CARD_ID_DOOMED_ARTISAN	20460
	Doomed Artisan	|2|W
	Creature - Human Artificer 1/1
	Sculptures you control can't attack or block.
	At the beginning of your end step, create a colorless Sculpture artifact creature token with "This creature's power and toughness are each equal to the number of Sculptures you control."
	*/
	if ((event == EVENT_ATTACK_LEGALITY || event == EVENT_BLOCK_LEGALITY || event == EVENT_ABILITIES) && has_subtype(affected_card_controller, affected_card, SUBTYPE_SCULPTURE) && affected_card_controller == player && !is_humiliated(player, card, AL_STATIC)){
		if( event == EVENT_ATTACK_LEGALITY || event == EVENT_BLOCK_LEGALITY )
			event_result = 1;
		if( event == EVENT_ABILITIES ){
			cannot_attack(affected_card_controller, affected_card, event);
			cannot_block(affected_card_controller, affected_card, event);
		}
	}


	if( current_turn == player && eot_trigger(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SCULPTURE, &token);
		token.special_infos = 66;
		generate_token(&token);
	}
	return 0;
}

int card_elsha_of_the_infinite(int player, int card, event_t event){
	/*
	CARD_ID_ELSHA_OF_THE_INFINITE	20461
	Elsha of the Infinite	|2|U|R|W
	Legendary Creature - Djinn Monk 3/3
	Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
	You may look at the top card of your library any time.
	You may cast the top card of your library if it's a noncreature, nonland card, and you may cast it as though it had flash.
	*/
	check_legend_rule(player, card, event);
	prowess(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		return (deck_ptr[player][0] != -1);
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_PLAY
	};

	if( event == EVENT_ACTIVATE ){
		int ab1 = !IS_AI(player) && deck_ptr[player][0] != -1;
		int ab2 = deck_ptr[player][0] != -1 && !is_what(-1, deck_ptr[player][0], TYPE_CREATURE) && !is_what(-1, deck_ptr[player][0], TYPE_LAND) /*&& can_legally_play_iid_now(player, deck_ptr[player][0], event) */&& has_mana_to_cast_iid(player, event, deck_ptr[player][0]);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Check top card of deck", ab1, 0,
							"Play top card", ab2, 10);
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
	}
	return 0;
}

	/*
	CARD_ID_EMPOWERED_AUTOGENERATOR	20462
	Empowered Autogenerator	|4
	Artifact
	~ enters the battlefield tapped.
	|T: Put a charge counter on ~. Add X mana of any one color, where X is the number of charge counters on ~.
	*/

	/*
	CARD_ID_FULL_FLOWERING	20463
	Full Flowering	|X|X|G
	Sorcery
	Populate X times. (To populate, create a token that's a copy of a creature token you control. Do this X times.)
	*/

int card_gerrard_weatherlight_hero(int player, int card, event_t event){
	/*
	CARD_ID_GERRARD_WEATHERLIGHT_HERO	20464
	Gerrard, Weatherlight Hero	|2|R|W
	Legendary Creature - Human Soldier 3/3
	First strike
	When ~ dies, exile it and return to the battlefield all artifact and creature cards in your graveyard that were put there from the battlefield this turn.
	*/
	check_legend_rule(player, card, event);
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		exile_from_owners_graveyard(player, card);
		reanimate_all_dead_this_turn(player, TYPE_ARTIFACT | TYPE_CREATURE | GDC_NONTOKEN);
	}
	return 0;
}

	/*
	CARD_ID_GHIREDS_BELLIGERENCE	20465
	Ghired's Belligerence	|X|R|R
	Sorcery
	~ deals X damage divided as you choose among any number of target creatures. Whenever a creature dealt damage this way dies this turn, populate. (Create a token that's a copy of a creature token you control.)
	*/

static void ghireds_special_populate(int player, int card){
  if (player == AI || ai_is_speculating == 1)
	{
	  test_definition_t this_test;
	  default_test_definition(&this_test, TYPE_CREATURE);
	  this_test.type_flag = F1_IS_TOKEN;

	  int result = check_battlefield_for_special_card(player, card, player, CBFSC_AI_MAX_VALUE, &this_test);

	  if (result > -1)
		{
		  token_generation_t token;
		  copy_token_definition(player, card, &token, player, result);
		  token.action = TOKEN_ACTION_TAPPED | TOKEN_ACTION_ATTACKING_UNTAPPED;
		  generate_token(&token);
		}
	}
  else
	{
	  target_definition_t td;
	  base_target_definition(player, card, &td, TYPE_CREATURE);
	  td.allowed_controller = player;
	  td.preferred_controller = player;
	  td.allow_cancel = 0;
	  td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	  td.extra = target_predicate_extra(target_is_token_too);

	  target_t tgt;

	  if (can_target(&td) && select_target(player, card-1000, &td, "Select a creature token you control.", &tgt)){
			token_generation_t token;
			copy_token_definition(player, card, &token, tgt.player, tgt.card);
			token.action = TOKEN_ACTION_TAPPED | TOKEN_ACTION_ATTACKING_UNTAPPED;
			generate_token(&token);
	  }
	}
}
int card_ghired_conclave_exile(int player, int card, event_t event){
	/*
	CARD_ID_GHIRED_CONCLAVE_EXILE	20466
	Ghired, Conclave Exile	|2|R|G|W
	Legendary Creature - Human Shaman 2/5
	When ~ enters the battlefield, create a 4/4 |Sgreen Rhino creature token with trample.
	Whenever ~ attacks, populate. The token enters the battlefield tapped and attacking. (To populate, create a token that's a copy of a creature token you control.)
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_RHINO, &token);
		token.pow = token.tou = 4;
		token.key_plus = KEYWORD_TRAMPLE;
		generate_token(&token);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_DAT_ABILITY ){
		ghireds_special_populate(player, card);
	}
	return 0;
}

int card_gift_of_doom(int player, int card, event_t event){
	/*
	CARD_ID_GIFT_OF_DOOM	20467
	Gift of Doom	|4|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature has deathtouch and indestructible.
	Morph-Sacrifice another creature. (You may cast this card face down as a 2/2 creature for |3. Turn it face up any time for its morph cost.)
	As ~ is turned face up, you may attach it to a creature.
	*/

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		morph(player, card, event, MANACOST0);
		if( get_id(player, card) != CARD_ID_FACE_DOWN_CREATURE )
			return generic_aura(player, card, event, player, 0, 0, 0, SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_INDESTRUCTIBLE, 0, 0, 0);
		return 0;
	}

	else if( IS_AURA_EVENT(player, card, event)){
		morph(player, card, event, MANACOST0);
		return generic_aura(player, card, event, player, 0, 0, 0, SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_INDESTRUCTIBLE, 0, 0, 0);
	}
	else if( event == EVENT_CAN_UNMORPH ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.qty = 1;
		this_test.not_me = 1;
		return new_can_sacrifice_as_cost(player, card, &this_test);
	}
	else if( event == EVENT_UNMORPH ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature to sacrifice.");
		this_test.not_me = 1;
		if( !new_sacrifice(player, card, player, SAC_AS_COST, &this_test) ){
			spell_fizzled = 1;
			return 0;
		}
	}
	else if( event == EVENT_TURNED_FACE_UP ){
		if( vanilla_aura(player, card, EVENT_CAN_CAST, player) ){
			vanilla_aura(player, card, EVENT_CAST_SPELL, player);
			vanilla_aura(player, card, EVENT_RESOLVE_SPELL, player);
		}
		else{
			kill_card(player, card, KILL_STATE_BASED_ACTION);
		}
	}
	return morph(player, card, event, MANACOST0);
}

int card_greven_predator_captain(int player, int card, event_t event){
	/*
	CARD_ID_GREVEN_PREDATOR_CAPTAIN	20468
	Greven, Predator Captain	|3|B|R
	Legendary Creature - Human Warrior 5/5
	Menace
	~ gets +X/+0, where X is the amount of life you've lost this turn.
	Whenever ~ attacks, you may sacrifice another creature. If you do, you draw cards equal to that creature's power and you lose life equal to that creature's toughness.
	*/
	check_legend_rule(player, card, event);
	menace(player, card, event);

	if( event == EVENT_POWER && affect_me(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		event_result += get_trap_condition(player, TRAP_LIFE_LOST);
		get_card_instance(player, card)->regen_status |= KEYWORD_RECALC_POWER;
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_OPTIONAL, 0);

	if( event == EVENT_DAT_ABILITY && can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->token_status |= STATUS_RED_BORDER;
		test_definition_t test_sac;
		new_default_test_definition(&test_sac, TYPE_CREATURE, "Select another creature to sacrifice.");
		test_sac.not_me = 1;
		int sac = -1;
		if( !(sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_RETURN_CHOICE, &test_sac)) ){
			instance->token_status &= ~STATUS_RED_BORDER;
			cancel = 1;
			return 0;
		}
		ASSERT(sac != -1);
		draw_cards(player, get_power(BYTE2(sac), BYTE3(sac)));
		lose_life(player, get_toughness(BYTE2(sac), BYTE3(sac)));
		kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		instance->token_status &= ~STATUS_RED_BORDER;
	}
	return 0;
}

int card_grismold_the_dreadsower(int player, int card, event_t event){
	/*
	CARD_ID_GRISMOLD_THE_DREADSOWER	20469
	Grismold, the Dreadsower	|1|B|G
	Legendary Creature - Troll Shaman 3/3
	Trample
	At the beginning of your end step, each player creates a 1/1 |Sgreen Plant creature token.
	Whenever a creature token dies, put a +1/+1 counter on ~.
	*/

	check_legend_rule(player, card, event);

	if( current_turn == player && eot_trigger(player, card, event) ){
		APNAP(p, {
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_PLANT, &token);
			token.pow = 1;
			token.tou = 1;
			token.t_player = p;
			generate_token(&token);
		};);
	}

	count_for_gfp_ability_and_store_values(player, card, event, ANYBODY, TYPE_CREATURE, NULL, GFPC_EXTRA_ONLY_TOKENS, 0);

	int result;
	if( (result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY)) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_1_1_counters(player, card, player, card, 1);
	}

	return 0;
}

	/*
	CARD_ID_HATE_MIRAGE	20470
	Hate Mirage	|3|R
	Sorcery
	Choose up to two target creatures you don't control. For each of those creatures, create a token that's a copy of that creature. Those tokens gain haste. Exile them at the beginning of the next end step.
	*/

	/*
	CARD_ID_IDOL_OF_OBLIVION	20471
	Idol of Oblivion	|2
	Artifact
	|T: Draw a card. Activate this ability only if you created a token this turn.
	|8, |T, Sacrifice ~: Create a 10/10 colorless Eldrazi creature token.
	*/

	/*
	CARD_ID_IGNITE_THE_FUTURE	20472
	Ignite the Future	|3|R
	Sorcery
	Exile the top three cards of your library. Until the end of your next turn, you may play those cards. If this spell was cast from a graveyard, you may play cards this way without paying their mana costs.
	Flashback |7|R (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/

int card_krrik_son_of_yawgmoth(int player, int card, event_t event){
	/*
	CARD_ID_KRRIK_SON_OF_YAWGMOTH	20473
	K'rrik, Son of Yawgmoth	|4|PB|PB|PB
	Legendary Creature - Horror Minion 2/2
	(|PB can be paid with either |B or 2 life.)
	Lifelink
	For each |B in a cost, you may pay 2 life rather than pay that mana.
	Whenever you cast a |Sblack spell, put a +1/+1 counter on ~.
	*/
	check_legend_rule(player, card, event);
	lifelink(player, card, event);
	phyrexian_casting_costs(player, card, event, MANACOST_XB(4, 3), 0);

	if( event == EVENT_STATIC_EFFECTS && !is_humiliated(player, card, AL_STATIC) )
		card_flags[player] |= CFLAGS_KRRIK;

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		add_1_1_counter(player, card, player, card);
	}

	return 0;
}

	/*
	CARD_ID_KADENAS_SILENCER	20474
	Kadena's Silencer	|1|U
	Creature - Naga Wizard 2/1
	When ~ is turned face up, counter all abilities your opponents control.
	Megamorph |1|U (You may cast this card face down as a 2/2 creature for |3. Turn it face up any time for its megamorph cost and put a +1/+1 counter on it.)
	*/

	/*
	CARD_ID_KADENA_SLINKING_SORCERER	20475
	Kadena, Slinking Sorcerer	|1|B|G|U
	Legendary Creature - Naga Wizard 3/3
	The first face-down creature spell you cast each turn costs |3 less to cast.
	Whenever a face-down creature enters the battlefield under your control, draw a card.
	*/

	/*
	CARD_ID_LEADERSHIP_VACUUM	20476
	Leadership Vacuum	|2|U
	Instant
	Target player returns each commander they control from the battlefield to the command zone.
	Draw a card.
	*/

	/*
	CARD_ID_MANDATE_OF_PEACE	20477
	Mandate of Peace	|1|W
	Instant
	Cast this spell only during combat.
	Your opponents can't cast spells this turn.
	End the combat phase. (Remove all attackers and blockers from combat. Exile all spells and abilities from the stack, including this spell.)
	*/

int card_marisi_breaker_of_the_coil(int player, int card, event_t event){
	/*
	CARD_ID_MARISI_BREAKER_OF_THE_COIL	20478
	Marisi, Breaker of the Coil	|1|R|G|W
	Legendary Creature - Cat Warrior 5/4
	Your opponents can't cast spells during combat.
	Whenever a creature you control deals combat damage to a player, goad each creature that player controls. (Until your next turn, those creatures attack each combat if able and attack a player other than you if able.)
	*/
	if (event == EVENT_MODIFY_COST_GLOBAL){
		if ((affected_card_controller == -1 ? event_result : affected_card_controller) == 1-player
		  && current_phase >= PHASE_DECLARE_ATTACKERS && current_phase <= PHASE_NORMAL_COMBAT_DAMAG2
		  && !is_what(affected_card_controller, affected_card, TYPE_LAND) && !is_humiliated(player, card, AL_STATIC))
			infinite_casting_cost();
	}

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	check_damage_test(player, -1, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE,
						player, card, 0, &test);

	if( resolve_damage_trigger(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE,
								player, card) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int num[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int p, c;
		for(p=0;p<=1;p++){
			if( num[p] ){
				for(c=0;c<active_cards_count[p];c++){
					if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
						goad(player, card, p, c);
					}
				}
			}
		}
	}

	return 0;
	}

	/*
	CARD_ID_MASS_DIMINISH	20479
	Mass Diminish	|1|U
	Sorcery
	Until your next turn, creatures target player controls have base power and toughness 1/1.
	Flashback |3|U (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/

	/*
	CARD_ID_MIRE_IN_MISERY	20480
	Mire in Misery	|1|B
	Sorcery
	Each opponent sacrifices a creature or enchantment.
	*/

	/*
	CARD_ID_NIGHTMARE_UNMAKING	20481
	Nightmare Unmaking	|3|B|B
	Sorcery
	Choose one -
	* Exile each creature with power greater than the number of cards in your hand.
	* Exile each creature with power less than the number of cards in your hand.
	*/

int card_ohran_frostfang(int player, int card, event_t event){
	/*
	CARD_ID_OHRAN_FROSTFANG	20482
	Ohran Frostfang	|3|G|G
	Snow Creature - Snake 2/6
	Attacking creatures you control have deathtouch.
	Whenever a creature you control deals combat damage to a player, draw a card.
	*/
	if (event == EVENT_ABILITIES && ! is_humiliated(player, card, AL_STATIC) ){
		if (affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE)
			&& is_attacking(affected_card_controller, affected_card) && in_play(player, card)){
			deathtouch(affected_card_controller, affected_card, event);
		}
	}
	if (subtype_deals_damage(player, card, event, player, -1, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER)){
		draw_cards(player, get_card_instance(player, card)->targets[1].card);
	}
	return 0;
}

	/*
	CARD_ID_PENDANT_OF_PROSPERITY	20483
	Pendant of Prosperity	|3
	Artifact
	~ enters the battlefield under the control of an opponent of your choice.
	|2, |T: Draw a card, then you may put a land card from your hand onto the battlefield. ~'s owner draws a card, then that player may put a land card from their hand onto the battlefield.
	*/

	/*
	CARD_ID_PRAMIKON_SKY_RAMPART	20484	//vanilla legendary
	Pramikon, Sky Rampart	|U|R|W
	Legendary Creature - Wall 1/5
	Flying, defender
	As ~ enters the battlefield, choose left or right.
	Each player may attack only the nearest opponent in the chosen direction and planeswalkers controlled by that opponent.
	*/

	/*
	CARD_ID_RAYAMI_FIRST_OF_THE_FALLEN	20485
	Rayami, First of the Fallen	|1|B|G|U
	Legendary Creature - Vampire 5/4
	If a nontoken creature would die, exile that card with a blood counter on it instead.
	As long as an exiled creature card with a blood counter on it has flying, ~ has flying. The same is true for first strike, double strike, deathtouch, haste, hexproof, indestructible, lifelink, menace, protection, reach, trample, and vigilance.
	*/

	/*
	CARD_ID_ROAD_OF_RETURN	20486
	Road of Return	|G|G
	Sorcery
	Choose one -
	* Return target permanent card from your graveyard to your hand.
	* Put your commander into your hand from the command zone.
	Entwine |2 (Choose both if you pay the entwine cost.)
	*/

static const char* commander_you_own(int who_chooses, int player, int card, int targeting_player, int targeting_card){
	if( get_owner(player, card) != targeting_player )
		return "owner";
	if( !(check_special_flags2(player, card, SF2_COMMANDER)) )
		return "must be a commander";
	return NULL;
}
int card_sanctum_of_eternity(int player, int card, event_t event){
	/*
	CARD_ID_SANCTUM_OF_ETERNITY	20487
	Sanctum of Eternity	""
	Land
	|T: Add |C.
	|2, |T: Return target commander you own from the battlefield to your hand. Activate this ability only during your turn.
	*/
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(commander_you_own);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, "Select a commander you own.") ){
			choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Bounce your commander\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, "Select a commander you own.") ){
				instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

	/*
	CARD_ID_SCARETILLER	20488
	Scaretiller	|4
	Artifact Creature - Scarecrow 1/4
	Whenever ~ becomes tapped, choose one -
	* You may put a land card from your hand onto the battlefield tapped.
	* Return target land card from your graveyard to the battlefield tapped.
	*/

	/*
	CARD_ID_SCROLL_OF_FATE	20489
	Scroll of Fate	|3
	Artifact
	|T: Manifest a card from your hand. (Put that card onto the battlefield face down as a 2/2 creature. Turn it face up any time for its mana cost if it's a creature card.)
	*/

	/*
	CARD_ID_SELESNYA_EULOGIST	20490
	Selesnya Eulogist	|2|G
	Creature - Centaur Druid 3/3
	|2|G: Exile target creature card from a graveyard, then populate. (Create a token that's a copy of a creature token you control.)
	*/

int card_sevinnes_reclamation(int player, int card, event_t event){
	/*
	CARD_ID_SEVINNES_RECLAMATION	20491
	Sevinne's Reclamation	|2|W
	Sorcery
	Return target permanent card with converted mana cost 3 or less from your graveyard to the battlefield. If this spell was cast from a graveyard, you may copy this spell and may choose a new target for the copy.
	Flashback |4|W (You may cast this card from your graveyard for its flashback cost. Then exile it.)
	*/
	if( event == EVENT_CAN_CAST || event == EVENT_CAST_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card with mana value 3 or less.");
		test.cmc = 4;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &test);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( check_special_flags(player, card, SF_PLAYED_FROM_GRAVE) && !check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			copy_spell_from_stack(player, player, card);
		}
		if(get_flashback(player, card)){
			kill_card(player, card, KILL_EXILE);
		}
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if (selected != -1){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return do_flashback(player, card, event, MANACOST_XW(4, 1));
}

	/*
	CARD_ID_SEVINNE_THE_CHRONOCLASM	20492
	Sevinne, the Chronoclasm	|2|U|R|W
	Legendary Creature - Human Wizard 2/2
	Prevent all damage that would be dealt to ~.
	Whenever you cast your first instant or sorcery spell from your graveyard each turn, copy that spell. You may choose new targets for the copy.
	*/

	/*
	CARD_ID_SKYFIRE_PHOENIX	20493
	Skyfire Phoenix	|2|R|R
	Creature - Phoenix 3/3
	Flying, haste
	When you cast your commander, return ~ from your graveyard to the battlefield.
	*/

int card_song_of_the_worldsoul(int player, int card, event_t event){
	/*
	CARD_ID_SONG_OF_THE_WORLDSOUL	20494
	Song of the Worldsoul	|4|W|W
	Enchantment
	Whenever you cast a spell, populate. (Create a token that's a copy of a creature token you control.)
	*/
	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		populate(player, card);
	}
	
	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_SUDDEN_SUBSTITUTION	20495
	Sudden Substitution	|2|U|U
	Instant
	Split second (As long as this spell is on the stack, players can't cast spells or activate abilities that aren't mana abilities.)
	Exchange control of target noncreature spell and target creature. Then the spell's controller may choose new targets for it.
	*/

	/*
	CARD_ID_TAHNGARTH_FIRST_MATE	20496
	Tahngarth, First Mate	|2|R|G
	Legendary Creature - Minotaur Warrior 5/5
	~ can't be blocked by more than one creature.
	Whenever an opponent attacks with one or more creatures, if ~ is tapped, you may have that opponent gain control of ~ until end of combat. If you do, choose a player or planeswalker that opponent is attacking. ~ is attacking that player or planeswalker.
	*/

	/*
	CARD_ID_TECTONIC_HELLION	20497
	Tectonic Hellion	|5|R|R
	Creature - Hellion 8/5
	Haste
	Whenever ~ attacks, each player who controls the most lands sacrifices two lands.
	*/

	/*
	CARD_ID_THALIAS_GEISTCALLER	20498
	Thalia's Geistcaller	|2|W
	Creature - Human Cleric 3/1
	Lifelink
	Whenever you cast a spell from your graveyard, create a 1/1 |Swhite Spirit creature token with flying.
	Sacrifice a Spirit: ~ gains indestructible until end of turn.
	*/

	/*
	CARD_ID_THIEVING_AMALGAM	20499
	Thieving Amalgam	|5|B|B
	Creature - Ape Snake 6/7
	At the beginning of each opponent's upkeep, you manifest the top card of that player's library. (Put it onto the battlefield face down as a 2/2 creature. Turn it face up any time for its mana cost if it's a creature card.)
	Whenever a creature you control but don't own dies, its owner loses 2 life and you gain 2 life.
	*/

	/*
	CARD_ID_THOUGHT_SPONGE	20500
	Thought Sponge	|3|U
	Creature - Sponge 1/1
	Flash
	~ enters the battlefield with a number of +1/+1 counters on it equal to the greatest number of cards an opponent has drawn this turn.
	When ~ dies, draw cards equal to its power.
	*/

	/*
	CARD_ID_VOICE_OF_MANY	20501
	Voice of Many	|2|G|G
	Creature - Elf Druid 3/3
	When ~ enters the battlefield, draw a card for each opponent who controls fewer creatures than you.
	*/

static int effect_volrath_the_shapestealer(int player, int card, event_t event);
static int volrath_the_shapestealer_impl(int player, int card, event_t event, int is_effect){

	card_instance_t* instance = get_card_instance(player, card), *parent;
	int p, c;	//redefined in EVENT_RESOLVE_ACTIVATION
	if (event == EVENT_RESOLVE_ACTIVATION){
		p = instance->parent_controller;
		c = instance->parent_card;
		parent = get_card_instance(p, c);
	}
	else{
		p = player;
		c = card;
		parent = instance;
	}
	if (is_effect){
		p = parent->damage_target_player;
		c = parent->damage_target_card;
	}

	if(!is_effect){
		check_legend_rule(player, card, event);
		cloning_card(player, card, event);

		if( beginning_of_combat(player, card, event, player) ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = 1-player;
			if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 1 ) ){
				add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
			}
		}
	}

	else{
		if( instance->damage_target_player > -1 ){
			if( event == EVENT_POWER && affect_me(instance->damage_target_player, instance->damage_target_card) && instance->counter_power > -1){
				set_base_pt(7);
			}
			if( event == EVENT_TOUGHNESS && affect_me(instance->damage_target_player, instance->damage_target_card) && instance->counter_toughness > -1 ){
				set_base_pt(5);
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td_copy;
	default_target_definition(player, card, &td_copy, TYPE_CREATURE);
	td_copy.special = TARGET_SPECIAL_REQUIRES_COUNTER;
	td_copy.extra = 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* inst;
		int i, j;
		for (i = 0; i <= 1; ++i){
			for (j = active_cards_count[i]; j > -1; j--){
				if ( (inst = in_play(i, j)) && inst->damage_target_player == p && inst->damage_target_card == c ){
					if( is_what(i, j, TYPE_EFFECT) && inst->info_slot_fn == effect_volrath_the_shapestealer ){
						kill_card(i, j, KILL_EXILE);
					}
				}
			}
		}
		set_legacy_image(p, CARD_ID_VOLRATH_THE_SHAPESTEALER, create_targetted_legacy_activate(p, c, effect_volrath_the_shapestealer, p, c));
		cloning_and_verify_legend(p, c, instance->targets[0].player, instance->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET| GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td_copy, "Select target creature with a counter on it");
}
static int effect_volrath_the_shapestealer(int player, int card, event_t event){
	return volrath_the_shapestealer_impl(player, card, event, 1);
}
int card_volrath_the_shapestealer(int player, int card, event_t event){
	/*
	CARD_ID_VOLRATH_THE_SHAPESTEALER	20502
	Volrath, the Shapestealer	|2|B|G|U
	Legendary Creature - Shapeshifter 7/5
	At the beginning of combat on your turn, put a -1/-1 counter on up to one target creature.
	|1: Until your next turn, ~ becomes a copy of target creature with a counter on it, except it's 7/5 and it has this ability.
	*/
	return volrath_the_shapestealer_impl(player, card, event, 0);
}

	/*
	CARD_ID_WALL_OF_STOLEN_IDENTITY	20503
	Wall of Stolen Identity	|3|U
	Creature - Shapeshifter Wall 0/0
	You may have ~ enter the battlefield as a copy of any creature on the battlefield, except it's a Wall in addition to its other types and has defender. When you do, tap the copied creature and it doesn't untap during its controller's untap step for as long as you control ~.
	*/

	/*
	CARD_ID_WILDFIRE_DEVILS	20504
	Wildfire Devils	|3|R
	Creature - Devil 4/2
	When ~ enters the battlefield and at the beginning of your upkeep, choose a player at random. That player exiles an instant or sorcery card from their graveyard. Copy that card. You may cast the copy without paying its mana cost.
	*/
