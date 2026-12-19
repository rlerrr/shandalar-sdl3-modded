#include "manalink.h"

/* Alms Collector	|3|W
 * Creature - Cat Cleric 3/4
 * Flash
 * If an opponent would draw two or more cards, instead you and that player each draw a card. */

int card_balan_wandering_knight(int player, int card, event_t event)
{
  /* Balan, Wandering Knight	|2|W|W  200fb92
   * Legendary Creature - Cat Knight 3/3
   * First strike
   * ~ has double strike as long as two or more Equipment are attached to it.
   * |1|W: Attach all Equipment you control to ~. */

  check_legend_rule(player, card, event);

  if (event == EVENT_ABILITIES && affect_me(player, card) && in_play(player, card)
	  && equipments_attached_to_me(player, card, EATM_REPORT_TOTAL) >= 2)
	event_result |= KEYWORD_DOUBLE_STRIKE;

  if( event == EVENT_RESOLVE_ACTIVATION ){
	  card_instance_t *instance = get_card_instance(player, card);
	  int c;
	  for (c = 0; c < active_cards_count[player]; ++c){
		if (in_play(player, c) && is_what(player, c, TYPE_ARTIFACT) && has_subtype(player, c, SUBTYPE_EQUIPMENT)){
		    equip_target_creature(player, c, instance->parent_controller, instance->parent_card);
		}
	  }
  }
  return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XW(1, 1), 0, NULL, NULL);
}

int card_curse_of_vitality(int player, int card, event_t event)
{
  /* Curse of Vitality	|2|W 200fb97
   * Enchantment - Aura Curse
   * Enchant player
   * Whenever enchanted player is attacked, you gain 2 life. Each opponent attacking that player does the same. */

	if( get_card_instance(player, card)->targets[0].player > -1 ){
		int cursed = get_card_instance(player, card)->targets[0].player;
		store_attackers(player, card, event, DAT_ATTACKS_PLAYER, 1-cursed, -1, NULL);
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

		if( event == EVENT_DAT_ABILITY ){
			gain_life(player, 2);
		}
	}

	return curse(player, card, event);
}

int card_fortunate_few(int player, int card, event_t event)
{
  /* Fortunate Few	|3|W|W
   * Sorcery
   * Choose a nonland permanent you don't control, then each other player chooses a nonland permanent they don't control that hasn't been chosen this way. Destroy all other nonland permanents. */

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_PERMANENT);
  td.illegal_type = TYPE_LAND;
  td.illegal_abilities = 0;  // Choices, not targets: shroud and protection do not apply.
  td.allow_cancel = 0;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  card_instance_t* inst = get_card_instance(player, card);
	  APNAP(p,
			inst->targets[p].player = inst->targets[p].card = -1;
			td.who_chooses = p;
			td.allowed_controller = td.preferred_controller= 1-p;
			if (can_target(&td)
				&& new_pick_target(&td, "Select a nonland permanent you don't control.", p, GS_LITERAL_PROMPT))
			  get_card_instance(inst->targets[p].player, inst->targets[p].card)->state |= STATE_CANNOT_TARGET);
	  inst->number_of_targets = 2;

	  int p, c;
	  for (p = 0; p <= 1; ++p)
		if (inst->targets[p].player >= 0)
		  get_card_instance(inst->targets[p].player, inst->targets[p].card)->state &= ~STATE_CANNOT_TARGET;

	  for (p = 0; p <= 1; ++p)
		for (c = 0; c < active_cards_count[p]; ++c)
		  if (in_play(p, c)
			  && !(c == inst->targets[0].card && p == inst->targets[0].player)
			  && !(c == inst->targets[1].card && p == inst->targets[1].player)
			  && is_what(p, c, TYPE_PERMANENT)
			  && !is_what(p, c, TYPE_LAND))
			kill_card(p, c, KILL_DESTROY);

	  kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

/* Kindred Boon	|2|W|W
 * Enchantment
 * As ~ enters the battlefield, choose a creature type.
 * |1|W: Put a divinity counter on target creature you control of the chosen type.
 * Each creature you control with a divinity counter on it has indestructible. */

/* Scalelord Reckoner	|3|W|W
 * Creature - Dragon 4/4
 * Flying
 * Whenever a Dragon you control becomes the target of a spell or ability an opponent controls, destroy target nonland permanent that player controls. */

/* Stalking Leonin	|2|W
 * Creature - Cat Archer 3/3
 * When ~ enters the battlefield, secretly choose an opponent.
 * Reveal the player you chose: Exile target creature that's attacking you if it's controlled by the chosen player. Activate this ability only once. */

static int teferis_protection_legacy(int player, int card, event_t event){

	if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC))){
		player_bits[player] |= PB_CANT_GAIN_LIFE|PB_PROTECTION;
	}

	if( event == EVENT_PROT_MISC && affected_card_controller == player && affected_card == -1 )
		event_result |= 1;

	if( event == EVENT_BEGIN_TURN && current_turn == player){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_teferis_protection(int player, int card, event_t event){
	/* Teferi's Protection	|2|W
	 * Instant
	 * Until your next turn, your life total can't change and you have protection from everything. All permanents you control phase out.
	 * Exile ~. */

	if( event == EVENT_RESOLVE_SPELL ){

		int legacy = create_legacy_effect(player, card, &teferis_protection_legacy);
		card_instance_t *leg = get_card_instance(player, legacy);
		leg->targets[2].card = get_id(player, card);// so check_for_id_legacy() can find it
		leg->targets[3].card = get_id(player, card);//redundant with above

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT | TARGET_TYPE_PLANESWALKER);
		new_manipulate_all(player, card, player, &this_test, ACT_PHASE_OUT);

		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

/* Curse of Verbosity	|2|U
 * Enchantment - Aura Curse
 * Enchant player
 * Whenever enchanted player is attacked, you draw a card. Each opponent attacking that player does the same. */

int card_galecaster_colossus(int player, int card, event_t event){
/* Galecaster Colossus	|5|U|U
 * Creature - Giant Wizard 5/6
 * Tap an untapped Wizard you control: Return target nonland permanent you don't control to its owner's hand. */
	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		bounce_permanent(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;
	td.allowed_controller = 1-player;

	target_definition_t td_subtype;
	default_target_definition(player, card, &td_subtype, TYPE_PERMANENT);
	td_subtype.allowed_controller = player;
	td_subtype.preferred_controller = player;
	td_subtype.illegal_state = TARGET_STATE_TAPPED;
	td_subtype.illegal_abilities = 0;
	td_subtype.required_subtype = SUBTYPE_WIZARD;

	return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td, "Select target nonland permanent you don't control", &td_subtype, 1);
}

int card_kindred_discovery(int player, int card, event_t event){
	/* Kindred Discovery	|3|U|U
	 * Enchantment
	 * As ~ enters the battlefield, choose a creature type.
	 * Whenever a creature you control of the chosen type enters the battlefield or attacks, draw a card. */

	if( event == EVENT_RESOLVE_SPELL){
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
	}

	if (event == EVENT_DECLARE_ATTACKERS && !(is_humiliated(player, card, AL_TRIG)))
	{
		int subt = get_card_instance(player, card)->info_slot;
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = subt;
		store_attackers(player, card, event, DAT_SEPARATE_TRIGGERS | DAT_DONT_REPORT_VALUE, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		int subt = get_card_instance(player, card)->info_slot;
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = subt;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card); 
	}

	if( event == EVENT_ETB_ABILITY || event == EVENT_DAT_ABILITY ){
		draw_a_card(player);
	}

	return global_enchantment(player, card, event);
}

/* Magus of the Mind	|4|U|U
 * Creature - Human Wizard 4/5
 * |U, |T, Sacrifice ~: Shuffle your library, then exile the top X cards, where X is one plus the number of spells cast this turn. Until end of turn, you may play cards exiled this way without paying their mana costs. */

/* Portal Mage	|2|U
 * Creature - Human Wizard 2/2
 * Flash
 * When ~ enters the battlefield during the declare attackers step, you may reselect which player or planeswalker target attacking creature is attacking. */

int card_bloodline_necromancer(int player, int card, event_t event){
	/* Bloodline Necromancer	|4|B
	 * Creature - Vampire Wizard 3/2
	 * Lifelink
	 * When ~ enters the battlefield, you may return target Vampire or Wizard creature card from your graveyard to the battlefield. */

	lifelink(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select target Vampire or Wizard creature card.");
			test.subtype = SUBTYPE_VAMPIRE;
			test.sub2 = SUBTYPE_WIZARD;
			test.subtype_flag = F2_MULTISUBTYPE;

		if( new_special_count_grave(player, &test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		}
	}

	return 0;
}

/* Boneyard Scourge	|2|B|B
 * Creature - Zombie Dragon 4/3
 * Flying
 * Whenever a Dragon you control dies while ~ is in your graveyard, you may pay |1|B. If you do, return ~ from your graveyard to the battlefield. */

/* Curse of Disturbance	|2|B
 * Enchantment - Aura Curse
 * Enchant player
 * Whenever enchanted player is attacked, create a 2/2 |Sblack Zombie creature token. Each opponent attacking that player does the same. */

/* Kheru Mind-Eater	|2|B
 * Creature - Vampire 1/3
 * Menace
 * Whenever ~ deals combat damage to a player, that player exiles a card from their hand face down.
 * You may look at and play cards exiled with ~. */

/* Kindred Dominance	|5|B|B
 * Sorcery
 * Choose a creature type. Destroy all creatures that aren't of the chosen type. */

/* New Blood	|2|B|B
 * Sorcery
 * As an additional cost to cast this spell, tap an untapped Vampire you control.
 * Gain control of target creature. Change the text of that creature by replacing all instances of one creature type with Vampire. */

/* Patron of the Vein	|4|B|B
 * Creature - Vampire Shaman 4/4
 * Flying
 * When ~ enters the battlefield, destroy target creature an opponent controls.
 * Whenever a creature an opponent controls dies, exile it and put a +1/+1 counter on each Vampire you control. */

int card_vindictive_lich(int player, int card, event_t event){
/* Vindictive Lich	|3|B
 * Creature - Zombie Wizard 4/1
 * When ~ dies, choose one or more. Each mode must target a different player.
 * * Target opponent sacrifices a creature.
 * * Target opponent discards two cards.
 * * Target opponent loses 5 life. */
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) && opponent_is_valid_target(player, card) ){
		int choice = DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
							"Sacrifice", 1, 1,
							"Discard 2", 1, 1,
							"Lose 5 life", 1, 1);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}
		else{
			target_opponent(player, card);
		}
		card_instance_t* inst = get_card_instance(player, card);
		if( choice == 1 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
			new_sacrifice(player, card, inst->targets[0].player, SAC_CAUSED|SAC_NO_CANCEL, &test);
		}
		else if( choice == 2 ){
			new_multidiscard(inst->targets[0].player, 2, 0, player);
		}
		else if( choice == 3){
			lose_life(inst->targets[0].player, 5);
		}
	}
	return 0;
}

/* Bloodsworn Steward	|2|R|R
 * Creature - Vampire Knight 4/4
 * Flying
 * Commander creatures you control get +2/+2 and have haste. */

/* Crimson Honor Guard	|3|R|R
 * Creature - Vampire Knight 4/5
 * Trample
 * At the beginning of each player's end step, ~ deals 4 damage to that player unless they control a commander. */

/* Curse of Opulence	|R
 * Enchantment - Aura Curse
 * Enchant player
 * Whenever enchanted player is attacked, create a colorless artifact token named Gold. It has "Sacrifice this artifact: Add one mana of any color." Each opponent attacking that player does the same. */

/* Disrupt Decorum	|2|R|R
 * Sorcery
 * Goad all creatures you don't control. */

int card_izzet_chemister(int player, int card, event_t event){
	/* Izzet Chemister	|2|R
	 * Creature - Goblin Wizard 1/3
	 * Haste
	 * |R, |T: Exile target instant or sorcery card from your graveyard.
	 * |1|R, |T, Sacrifice ~: Cast any number of cards exiled with ~ without paying their mana costs.

	From Gatherer:

	The last ability of Izzet Chemister only lets you cast cards exiled by that card. If Izzet Chemister leaves the battlefield before you activate that ability, the exiled cards are lost forever.
	If you cast a card "without paying its mana cost," you can't pay any alternative costs. You can, however, pay additional costs. If the card has any mandatory additional costs, such as that of Tormenting Voice, those must be paid to cast the card.
	If the card has Variable Colorless in its mana cost, you must choose 0 as the value of X when casting it without paying its mana cost.
	You must cast any of the exiled cards you wish to cast while Izzet Chemister's last ability is resolving. You can't cast them later in the turn. A sorcery cast this way will be cast at a time you normally wouldn't be able to.
	You cast the exiled cards one at a time in any order. Later spells can target ones you cast earlier. None of the spells resolve until after you're done casting them all.
	Any of the cards you don't cast will remain exiled.

	*/

	haste(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_EXILE = 1,
		CHOICE_CAST,
		CHOICE_SHOW_EXILED
	};

	char buffer[50];
	scnprintf(buffer, 50, "Select a card to exile");
	test_definition_t test;
	new_default_test_definition(&test, TYPE_SPELL, buffer);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_SACRIFICE_ME, MANACOST_XR(1, 1), 0, NULL, NULL) && (exiledby_count(player, card, player) > 0) &&  exiledby_choose(player, card, CARD_ID_IZZET_CHEMISTER, EXBY_CAN_CAST, 1, "", 1) ){
			return exiledby_choose(player, card, CARD_ID_IZZET_CHEMISTER, EXBY_CAN_CAST, 1, "", 1);//possible to return 99, so check this first
		}
		else if( generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER) ){
			return 1;
		}
		else if( player == HUMAN && (exiledby_count(player, card, player) > 0) ){
			 return 1;
		}
		else
			return 0;
	}

	if(event == EVENT_ACTIVATE ){
		int check_exile = exiledby_count(player, card, player) > 0 ? 1 : 0;
		int abilities[5] = {
							0,
							generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_SACRIFICE_ME, MANACOST_XR(1, 1), 0, NULL, NULL) && check_exile,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_SACRIFICE_ME, MANACOST_XR(1, 1), 0, NULL, NULL),
							player == HUMAN && check_exile
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM, /* DLG_AUTOCHOOSE_IF_1,*/
							"Exile from graveyard", abilities[1], 6,
							"Cast spells from exile", player == AI ? abilities[2] : abilities[3], exiledby_count(player, card, player)*2,
							"Show exiled cards", abilities[4], 0);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SHOW_EXILED ){
			exiledby_choose(player, card, CARD_ID_IZZET_CHEMISTER, EXBY_CHOOSE, 0, "Card", 1);
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EXILE ){
			instance->number_of_targets = 0;
			generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		}
		if( choice == CHOICE_CAST ){
			instance->number_of_targets = 0;
			add_state(player, card, STATE_TAPPED);
			if( charge_mana_for_activated_ability(player, card, MANACOST_XR(1,1)) ){
				instance->targets[1].player = exiledby_count(player, card, player);
				instance->targets[1].card = exiledby_detach(player, card);

				kill_card(player, card, KILL_SACRIFICE);
			}
			if( spell_fizzled == 1 ){
			remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_EXILE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected > -1){
				int leg = 0, idx = 0;
				int iid = get_grave(player)[selected];
				exiledby_remember(player, instance->parent_card, player, iid, &leg, &idx);
				rfg_card_from_grave(player, selected);
			}
		}

		if( instance->info_slot == CHOICE_CAST ){
			int leg = 0;
			int idx = 0;
			int* loc;
			int amount = instance->targets[1].player;

			if( amount > 0 ){
				//int count = amount-1;
				int ic[amount];
				int ic_count = 0;

				while ((loc = exiledby_find_any(player-2, instance->targets[1].card, &leg, &idx)) != NULL){
					int owner = (*loc & 0x80000000) ? 1 : 0;
					int iid = *loc & ~0x80000000;
					*loc = -1;
					if( check_rfg(owner, cards_data[iid].id) ){
						ic[ic_count] = iid;
						ic_count++;
						//int card_added = add_card_to_hand(player, iid);
						//remove_card_from_rfg(owner, cards_data[iid].id);
						//put_into_play(player, card_added);
					}
				}
				while( ic_count > 0 ){
						test_definition_t this_test;
						new_default_test_definition(&this_test, TYPE_ANY, "Select a card to play for free");
						int selected = select_card_from_zone(player, player, ic, ic_count, 0, AI_MAX_VALUE, -1, &test);
						if( selected != -1 ){
							int csvid = cards_data[ic[selected]].id;
							int k;
							for(k=selected; k<ic_count; k++){
								ic[k] = ic[k+1];
							}
							ic_count--;
							play_card_in_exile_for_free(player, 1-player, csvid);
						}
						else{
							break;
						}
				}
				exiledby_destroy_detached(player, instance->targets[1].card);
			}
		}
	}

	return 0;
}

int card_kindred_charge(int player, int card, event_t event){
	/* Kindred Charge	|4|R|R
	 * Sorcery
	 * Choose a creature type. For each creature you control of the chosen type, create a token that's a copy of that creature.
	   Those tokens gain haste. Exile them at the beginning of the next end step. */
	if (!IS_GS_EVENT(player, card, event))
		return 0;

	if (event == EVENT_RESOLVE_SPELL){
		int c, subt = select_a_subtype(player, card);
		char marked[151] = {0};
      for (int c = 0; c < active_cards_count[player]; ++c)
			if (in_play(player, c) && is_what(player, c, TYPE_CREATURE) && has_creature_type(player, c, subt))
				marked[c] = 1;

		for (c = 0; c < active_cards_count[player]; ++c)
			if (marked[c]){
				token_generation_t token;
				copy_token_definition(player, card, &token, player, c);
				token.special_code_on_generation = &haste_and_remove_token_at_end_of_next_turn;
				generate_token(&token);
			}

		kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

int card_shifting_shadow(int player, int card, event_t event){
	/* Shifting Shadow	|2|R
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature has haste and "At the beginning of your upkeep, destroy this creature. Reveal cards from the top of your library until you reveal a creature
	    card. Put that card onto the battlefield and attach ~ to it, then put all other cards revealed this way on the bottom of your library in a random order." */

	if( current_turn == player && upkeep_trigger(player, card, event) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		card_instance_t *instance = get_card_instance(player, card);
		kill_card(instance->damage_target_player, instance->damage_target_card, KILL_DESTROY);
		int revealed = reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY|RCUYRT_PUT_REST_ON_BOTTOM_RANDOM|RCUYRT_RETURN_ADDED_CARD);
		if( revealed > -1 ){
			instance->targets[0].player = player;
			instance->targets[0].card = revealed;
			call_card_function(player, card, EVENT_RESOLVE_MOVING_AURA);
		}
		else
			kill_card(player, card, KILL_DESTROY);
	}
	if(!IS_AURA_EVENT(player, card, event))
		return 0;

	return generic_aura(player, card, event, 1-player, 0, 0, 0, SP_KEYWORD_HASTE, 0, 0, 0);
}

/* Territorial Hellkite	|2|R|R
 * Creature - Dragon 6/5
 * Flying, haste
 * At the beginning of combat on your turn, choose an opponent at random that ~ didn't attack during your last combat. ~ attacks that player this combat if able. If you can't choose an opponent this way, tap ~. */

/* Curse of Bounty	|1|G
 * Enchantment - Aura Curse
 * Enchant player
 * Whenever enchanted player is attacked, untap all nonland permanents you control. Each opponent attacking that player untaps all nonland permanents they control. */

/* Hungry Lynx	|1|G
 * Creature - Cat 2/2
 * Cats you control have protection from Rats.
 * At the beginning of your end step, target opponent creates a 1/1 |Sblack Rat creature token with deathtouch.
 * Whenever a Rat dies, put a +1/+1 counter on each Cat you control. */

/* Kindred Summons	|5|G|G
 * Instant
 * Choose a creature type. Reveal cards from the top of your library until you reveal X creature cards of the chosen type, where X is the number of creatures you control of that type. Put those cards onto the battlefield, then shuffle the rest of the revealed cards into your library. */

int card_qasali_slingers(int player, int card, event_t event){
	/* Qasali Slingers	|4|G
	 * Creature - Cat Warrior 3/5
	 * Reach
	 * Whenever ~ or another Cat enters the battlefield under your control, you may destroy target artifact or enchantment. */

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.subtype = SUBTYPE_CAT;

	etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), TYPE_CREATURE, &test, player, card);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "DISENCHANT") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

int card_traverse_the_outlands(int player, int card, event_t event){
	/* Traverse the Outlands	|4|G
	 * Sorcery
	 * Search your library for up to X basic land cards, where X is the greatest power among creatures you control. Put those cards onto the battlefield tapped,
	   then shuffle your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = get_highest_power(player);
		if( amount > 0 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.subtype = SUBTYPE_BASIC;
			this_test.qty = amount;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);
    }
    else
      shuffle(player);
    kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_arahbo_roar_of_the_world(int player, int card, event_t event){
	/* Arahbo, Roar of the World	|3|G|W
	 * Legendary Creature - Cat Avatar 5/5
	 * Eminence - At the beginning of combat on your turn, if ~ is in the command zone or on the battlefield, another target Cat you control gets +3/+3 until end of turn.
	 * Whenever another Cat you control attacks, you may pay |1|G|W. If you do, it gains trample and gets +X/+X until end of turn, where X is its power. */

	check_legend_rule(player, card, event);
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && current_turn == player && !(is_humiliated(player, card, AL_TRIG)) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_subtype = SUBTYPE_CAT;
		td.allowed_controller = td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;

		instance->number_of_targets = 0;
		if (can_target(&td) && new_pick_target(&td, "Select target Cat you control", 0, 1|GS_LITERAL_PROMPT)){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 3, 0, 0);
		}
	}

	if (event == EVENT_DECLARE_ATTACKERS && !(is_humiliated(player, card, AL_TRIG)) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_CAT;
		test.not_me = 1;
		store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_AI(player) | DAT_TRACK | DAT_STORE_IN_INFO_SLOT, player, -1, &test);
	}

	int amt;
	if ((amt = resolve_declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player)|DAT_TRACK|DAT_STORE_IN_INFO_SLOT)) && has_mana_multi(player, MANACOST_XGW(1, 1, 1))){
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		for (--amt; amt >= 0; --amt){
			if (in_play(current_turn, attackers[amt]) && has_mana_multi(player, MANACOST_XGW(1, 1, 1))){
				get_card_instance(current_turn, attackers[amt])->token_status |= STATUS_RED_BORDER;
				if (charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XGW(1,1,1))){
					int pow = get_power(current_turn, attackers[amt]);
					pump_ability_until_eot(player, card, current_turn, attackers[amt], pow, pow, KEYWORD_TRAMPLE, 0);
				}
				get_card_instance(current_turn, attackers[amt])->token_status &= ~STATUS_RED_BORDER;
			}
		}
	}


	return 0;
}

int card_edgar_markov(int player, int card, event_t event){
	/* Edgar Markov	|3|R|W|B
	 * Legendary Creature - Vampire Knight 4/4
	 * Eminence - Whenever you cast another Vampire spell, if ~ is in the command zone or on the battlefield, create a 1/1 |Sblack Vampire creature token.
	 * First strike, haste
	 * Whenever ~ attacks, put a +1/+1 counter on each Vampire you control. */

	check_legend_rule(player, card, event);

	haste(player, card, event);

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_VAMPIRE;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_VAMPIRE, &token);
		token.pow = token.tou = 1;
		generate_token(&token);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if( event == EVENT_DAT_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_VAMPIRE;
		new_manipulate_all(player, card, player, &test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}

	return 0;
}

int card_fractured_identity(int player, int card, event_t event){
	/* Fractured Identity	|3|W|U
	 * Sorcery
	 * Exile target nonland permanent. Each player other than its controller creates a token that's a copy of it. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			token_generation_t token;
			copy_token_definition(player, card, &token, instance->targets[0].player, instance->targets[0].card);
			token.t_player = 1-instance->targets[0].player;

			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_NONLAND_PERMANENT", 1, NULL);
}

int card_inalla_archmage_ritualist(int player, int card, event_t event){
	/* Inalla, Archmage Ritualist	|2|U|B|R
	 * Legendary Creature - Human Wizard 4/5
	 * Eminence - Whenever another nontoken Wizard enters the battlefield under your control, if ~ is in the command zone or on the battlefield, you may pay |1.
	     If you do, create a token that's a copy of that Wizard. The token gains haste. Exile it at the beginning of the next end step.
	 * Tap five untapped Wizards you control: Target player loses 7 life. */
	check_legend_rule(player, card, event);

	if(	trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && player == reason_for_trigger_controller ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_WIZARD;
		test.not_me = 1;
		test.type_flag = F1_NO_TOKEN;

		etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		if( has_mana(player, COLOR_COLORLESS, 1) &&
			charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_COLORLESS, 1))
		{
			token_generation_t token;
			copy_token_definition(player, card, &token, trigger_cause_controller, trigger_cause);
			token.special_code_on_generation = &haste_and_remove_token_at_end_of_next_turn;
			generate_token(&token);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);
	td1.illegal_state = TARGET_STATE_TAPPED;
	td1.required_subtype = SUBTYPE_WIZARD;
	td1.preferred_controller = player;
	td1.allowed_controller = player;
	td1.illegal_abilities = 0;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			lose_life(instance->targets[0].player, 7);
		}
	}

	return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td2, "TARGET_PLAYER", &td1, 5);
}

int card_kess_dissident_mage(int player, int card, event_t event){
	/* Kess, Dissident Mage	|1|U|B|R
	 * Legendary Creature - Human Wizard 3/4
	 * Flying
	 * During each of your turns, you may cast an instant or sorcery card from your graveyard. If a card cast this way would be put into your graveyard, exile it instead. */

	check_legend_rule(player, card, event);

	if (event == EVENT_CAN_ACTIVATE){
		if(current_turn == player && get_card_instance(player, card)->info_slot != 66 && in_play(player, card) && !(is_humiliated(player, card, AL_STATIC))){
			const int* grave = get_grave(player);
			int i, rval, result = 0;
			for (i = 0; grave[i] != -1; ++i){
				if ((cards_data[grave[i]].type & TYPE_INSTANT ||
					cards_data[grave[i]].type &TYPE_INTERRUPT ||
					cards_data[grave[i]].type & TYPE_SORCERY) &&	// deliberately not is_what()
					has_mana_to_cast_iid(player, event, grave[i]) &&
					! is_suspend_only_card(-1, grave[i]) &&
					(rval = can_legally_play_iid_now(player, grave[i], event))
				   ){
					if (rval == 99){
						return 99;
					}
					result = rval;
				}
			}
			return result;
		}
		else{
			return 0;
		}
	}

	if (event == EVENT_ACTIVATE){
		const int* grave = get_grave(player);
		int iids[500], positions[500];
		int i, num_cards = 0;
		for (i = 0; grave[i] != -1; ++i){
			if ((cards_data[grave[i]].type & (TYPE_INSTANT|TYPE_INTERRUPT|TYPE_SORCERY)) &&	// deliberately not is_what()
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
			play_card_in_grave_for_free_and_exile_it(player, player, positions[selected]);
			// play_card_in_grave_for_free(player, player, positions[selected]);
			cant_be_responded_to = 1;	// Response allowed above, just none from this activation
			get_card_instance(player, card)->info_slot = 66;
		} else {
			cancel = 1;
		}
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->info_slot = 0;
	}

	return 0;
}

int card_licia_sanguine_tribune(int player, int card, event_t event){
	/* Licia, Sanguine Tribune	|5|R|W|B
	 * Legendary Creature - Vampire Soldier 4/4
	 * This spell costs |1 less to cast for each 1 life you gained this turn.
	 * First strike, lifelink
	 * Pay 5 life: Put three +1/+1 counters on ~. Activate this ability only during your turn and only once each turn. */

	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	if( event == EVENT_MODIFY_COST ){
		COST_COLORLESS-=get_trap_condition(player, TRAP_LIFE_GAINED);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		add_1_1_counters(player, card, player, card, 3);
	}

	return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN|GAA_IN_YOUR_TURN, MANACOST0, 5, NULL, NULL);
}

/* Mairsil, the Pretender	|1|U|B|R
 * Legendary Creature - Human Wizard 4/4
 * When ~ enters the battlefield, you may exile an artifact or creature card from your hand or graveyard and put a cage counter on it.
 * ~ has all activated abilities of all cards you own in exile with cage counters on them. You may activate each of those abilities only once each turn. */

/* Mathas, Fiend Seeker	|R|W|B
 * Legendary Creature - Vampire 3/3
 * Menace
 * At the beginning of your end step, put a bounty counter on target creature an opponent controls. For as long as that creature has a bounty counter on it, it has "When this creature dies, each opponent draws a card and gains 2 life." */

/* Mirri, Weatherlight Duelist	|1|G|W
 * Legendary Creature - Cat Warrior 3/2
 * First strike
 * Whenever ~ attacks, each opponent can't block with more than one creature this combat.
 * As long as ~ is tapped, no more than one creature can attack you each combat. */

/* Nazahn, Revered Bladesmith	|4|G|W
 * Legendary Creature - Cat Artificer 5/4
 * When ~ enters the battlefield, search your library for an Equipment card and reveal it. If you reveal a card named Hammer of ~ this way, put it onto the battlefield. Otherwise, put that card into your hand. Then shuffle your library.
 * Whenever an equipped creature you control attacks, you may tap target creature defending player controls. */

/* O-Kagachi, Vengeful Kami	|1|W|U|B|R|G
 * Legendary Creature - Dragon Spirit 6/6
 * Flying, trample
 * Whenever ~ deals combat damage to a player, if that player attacked you during their last turn, exile target nonland permanent that player controls. */

/* Taigam, Ojutai Master	|2|W|U
 * Legendary Creature - Human Monk 3/4
 * Instant, sorcery, and Dragon spells you control can't be countered.
 * Whenever you cast an instant or sorcery spell from your hand, if ~ attacked this turn, that spell gains rebound. */

int card_taigam_sidisis_hand(int player, int card, event_t event){
	/* Taigam, Sidisi's Hand	|3|U|B
	 * Legendary Creature - Human Wizard 3/4
	 * Skip your draw step.
	 * At the beginning of your upkeep, look at the top three cards of your library. Put one of them into your hand and the rest into your graveyard.
	 * |B, |T, Exile X cards from your graveyard: Target creature gets -X/-X until end of turn. */

	check_legend_rule(player, card, event);

	skip_your_draw_step(player, event);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		select_one_and_mill_the_rest(player, player, 3, TYPE_ANY);
	}


	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	int rval = generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_B(1), 0, &td, "TARGET_CREATURE");

	if (event == EVENT_CAN_ACTIVATE && rval && (count_graveyard(player)<1))
		return 0;

  if (event == EVENT_ACTIVATE && cancel != 1){
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_ANY, "SELECT_CARD");

	  int exiled = 0;
	  while (new_global_tutor(player, player, TUTOR_FROM_GRAVE_NOTARGET, TUTOR_RFG,
							  (IS_AI(player) && exiled == 0) ? 1 : 0,	// prevent AI from cancelling
							  AI_MIN_VALUE, &test) > -1)
		++exiled;

	  if (exiled == 0)
		  cancel = 1;
	  else
		  get_card_instance(player, card)->info_slot = exiled;
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		int amount = get_card_instance(player, card)->info_slot;
		pump_until_eot(player, get_card_instance(player, card)->parent_card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, -amount, -amount);
		get_card_instance(player, card)->info_slot = 0;
	}

	return rval;
}

int card_the_ur_dragon(int player, int card, event_t event){
	/* The Ur-Dragon	|4|W|U|B|R|G
	 * Legendary Creature - Dragon Avatar 10/10
	 * Eminence - As long as ~ is in the command zone or on the battlefield, other Dragon spells you cast cost |1 less to cast.
	 * Flying
	 * Whenever one or more Dragons you control attack, draw that many cards, then you may put a permanent card from your hand onto the battlefield. */

	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && affected_card != card ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
			has_subtype(affected_card_controller, affected_card, SUBTYPE_DRAGON) )
		{
			COST_COLORLESS--;
		}
	}
	test_definition_t test1;
	default_test_definition(&test1, TYPE_CREATURE);
	test1.subtype = SUBTYPE_DRAGON;
	int amt;
	if ((amt = declare_attackers_trigger_test(player, card, event, DAT_TRACK, player, -1, &test1)))
	{
		card_instance_t* instance = get_card_instance(player, card);
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		int total = amt;
		for (--amt; amt >= 0; --amt){
			if (in_play(player, attackers[amt]) )
			{
				draw_cards(player, total);
				test_definition_t test2;
				new_default_test_definition(&test2, TYPE_PERMANENT, "Select a permanent card.");
				new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &test2);
			}
		}
	}

	return 0;
}

/* Damage triggers resolve before the engine sweeps lethal blockers. */
static int survives_combat_damage(int iid, intptr_t value, int player, int card)
{
	card_instance_t* creature = get_card_instance(player, card);
	int toughness = get_toughness(player, card);
	return toughness > 0 && (creature->damage_on_card < toughness ||
		check_for_special_ability(player, card, SP_KEYWORD_INDESTRUCTIBLE));
}

int card_wasitora_nekoru_queen(int player, int card, event_t event){
	/* Wasitora, Nekoru Queen	|2|B|R|G
	 * Legendary Creature - Cat Dragon 5/4
	 * Flying, trample
	 * Whenever ~ deals combat damage to a player, that player sacrifices a creature.
	    If the player can't, you create a 3/3 |Sblack, |Sred, and |Sgreen Cat Dragon creature token with flying. */

	check_legend_rule(player, card, event);

	if (damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE)){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

		test.special_selection_function = survives_combat_damage;
		int times_damaged[2] = {BYTE0(get_card_instance(player, card)->targets[1].player), BYTE1(get_card_instance(player, card)->targets[1].player)};
		get_card_instance(player, card)->targets[1].player = 0;
		APNAP(p,{
					if( times_damaged[p] ){
						int sac = new_sacrifice(player, card, p, SAC_CAUSED | SAC_NO_CANCEL | SAC_RETURN_CHOICE, &test);
						if( !sac){
							token_generation_t token;
							default_token_definition(player, card, CARD_ID_CAT_DRAGON, &token);
							generate_token(&token);
						}
					}
				}
		);
	}

	return 0;
}

int card_bloodforged_battle_axe(int player, int card, event_t event){
	/* Bloodforged Battle-Axe	|1
	 * Artifact - Equipment
	 * Equipped creature gets +2/+0.
	 * Whenever equipped creature deals combat damage to a player, create a token that's a copy of ~.
	 * Equip |2 */
	if( equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER) ){
		copy_token(player, card, player, card);
	}

	return vanilla_equipment(player, card, event, 2, 2, 0, 0, 0);
}

int card_hammer_of_nazahn(int player, int card, event_t event){
	/* Hammer of Nazahn	|4
	 * Legendary Artifact - Equipment
	 * Whenever ~ or another Equipment enters the battlefield under your control, you may attach that Equipment to target creature you control.
	 * Equipped creature gets +2/+0 and has indestructible.
	 * Equip |4 */

	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && reason_for_trigger_controller == player ){
		if( is_equipment(trigger_cause_controller, trigger_cause) ){
			etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_PERMANENT, NULL, player, card);
		}
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(trigger_cause_controller, trigger_cause, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;

		if( can_target(&td) && new_pick_target(&td, "Attaching equipment: select target creature.", 0, GS_LITERAL_PROMPT)){
			card_instance_t *equip = get_card_instance(trigger_cause_controller, trigger_cause);
			equip_target_creature(trigger_cause_controller, trigger_cause,
			equip->targets[0].player, equip->targets[0].card);
			equip->number_of_targets = 0;
		}
	}

	return vanilla_equipment(player, card, event, 4, 2, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
}

/* Heirloom Blade	|3
 * Artifact - Equipment
 * Equipped creature gets +3/+1.
 * Whenever equipped creature dies, you may reveal cards from the top of your library until you reveal a creature card that shares a creature type with it. Put that card into your hand and the rest on the bottom of your library in a random order.
 * Equip |1 */

/* Herald's Horn	|3
 * Artifact
 * As ~ enters the battlefield, choose a creature type.
 * Creature spells you cast of the chosen type cost |1 less to cast.
 * At the beginning of your upkeep, look at the top card of your library. If it's a creature card of the chosen type, you may reveal it and put it into your hand. */

int card_mirror_of_the_forebears(int player, int card, event_t event){
	/* Mirror of the Forebears	|2
	 * Artifact
	 * As ~ enters the battlefield, choose a creature type.
	 * |1: Until end of turn, ~ becomes a copy of target creature you control of the chosen type, except it's an artifact in addition to its other types. */

	if( event == EVENT_RESOLVE_SPELL){
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = get_card_instance(player, card)->info_slot;

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		card_instance_t* instance = get_card_instance(player, card);
		int pp = instance->parent_controller;
		int pc = instance->parent_card;

		if (valid_target(&td) && in_play(player, card) )
			shapeshift_target(pp, pc, pp, pc, instance->targets[0].player, instance->targets[0].card, SHAPESHIFT_UNTIL_EOT);
//			shapeshift_target(player, card, player, card, instance->targets[0].player, instance->targets[0].card, SHAPESHIFT_UNTIL_EOT);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_CREATURE");
}

int card_ramos_dragon_engine(int player, int card, event_t event){
	/* Ramos, Dragon Engine	|6
	 * Legendary Artifact Creature - Dragon 4/4
	 * Flying
	 * Whenever you cast a spell, put a +1/+1 counter on ~ for each of that spell's colors.
	 * Remove five +1/+1 counters from ~: Add |W|W|U|U|B|B|R|R|G|G. Activate this ability only once each turn. */

	check_legend_rule(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		add_1_1_counters(player, card, player, card, count_colors(trigger_cause_controller, trigger_cause));
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST0, GVC_COUNTERS(COUNTER_P1_P1, 5), NULL, NULL);

	if( event == EVENT_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_ONCE_PER_TURN, MANACOST0, GVC_COUNTERS(COUNTER_P1_P1, 5), NULL, NULL) ){
			produce_mana_multi(player, 0, 2, 2, 2, 2, 2);
			tapped_for_mana_color = -2;
		}
	}

	return 0;
}

static int path_of_ancestry_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL &&
		!affect_me(player, card) &&
		!played_for_free(affected_card_controller, affected_card) && !is_token(affected_card_controller, affected_card) && !check_special_flags2(affected_card_controller, affected_card, SF2_COPIED_FROM_STACK) &&
		affected_card_controller == player &&
		is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		mana_paid[instance->targets[0].player] > 0
	){
		if( shares_creature_subtype(-1, instance->targets[2].player, affected_card_controller, affected_card) ){
			scry(player, 1);
			kill_card(player, card, KILL_EXILE);
		}
		else if( instance->targets[2].card > -1)
			if( shares_creature_subtype(-1, instance->targets[2].card, affected_card_controller, affected_card) ){
				scry(player, 1);
				kill_card(player, card, KILL_EXILE);
			}
	}

	if( event == EVENT_STATIC_EFFECTS && stack_size == 0)
		if( mana_pool[player][instance->targets[0].player] < 1 )
			kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_path_of_ancestry(int player, int card, event_t event){
	/* Path of Ancestry	""
	 * Land
	 * ~ enters the battlefield tapped.
	 * |T: Add one mana of any color in your commander's color identity.
	   When that mana is spent to cast a creature spell that shares a creature type with your commander, scry 1. */

	card_instance_t *instance = get_card_instance( player, card);

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		int count = 0;
		while( count < active_cards_count[player] ){
				if( in_play(player, count) && get_id(player, count) == CARD_ID_ELDER_DRAGON_HIGHLANDER ){
					card_instance_t *this = get_card_instance(player, count);
					int fake1 = this->targets[2].player;
					instance->targets[2].player = this->targets[2].player;
					instance->info_slot = cards_data[fake1].color;
					instance->info_slot |= get_color_from_remainder_text(cards_data[fake1].id);
					int fake2 = this->targets[2].card > -1 ? this->targets[2].card : -1;
					if (fake2 > -1){
					instance->info_slot |= cards_data[fake2].color;
					instance->info_slot |= get_color_from_remainder_text(cards_data[fake2].id);
					instance->targets[2].card = this->targets[2].card;
					}
					break;
				}
				count++;
		}
		if( event == EVENT_RESOLVE_SPELL ){
			play_land_sound_effect_force_color(player, card, instance->info_slot);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		if( instance->info_slot > 0 ){
			mana_producer(player, card, event);
			int leg = create_legacy_effect(player, card, &path_of_ancestry_legacy);
			get_card_instance(player, leg)->targets[0].player = tapped_for_mana_color;
			get_card_instance(player, leg)->targets[2].player = instance->targets[2].player;
			get_card_instance(player, leg)->targets[2].card = instance->targets[2].card;
			add_status(player, leg, STATUS_INVISIBLE_FX);
			return 0;
		}
	}

	return mana_producer(player, card, event);
}
