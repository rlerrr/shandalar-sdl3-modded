#include "manalink.h"

static int xathrid_ability_legacy(int player, int card, event_t event);

static int has_mbt_by_iid(int iid, intptr_t unused1, int unused2, int unused3);

// ------------ General functions

void uthden_creature(int player, int card, event_t event, int land_color){
	if( ! is_humiliated(player, card, AL_STATIC) && (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) &&
		basiclandtypes_controlled[player][get_hacked_color(player, card, land_color)] >= 1
	  ){
		event_result++;
	}
}

static int uthden_m13_creature(int player, int card, event_t event, int land_color, int cless, int black, int blue, int green, int red, int white, int k_pump, int sp_key_pump){
	uthden_creature(player, card, event, land_color);
	return generic_shade(player, card, event, 0, cless, black, blue, green, red, white, 0, 0, k_pump, sp_key_pump);
}

static int m13_ring(int player, int card, event_t event, int clr, int key, int s_key)
{

  if (is_equipping(player, card))
  {
    card_instance_t *instance = get_card_instance(player, card);

    int p = instance->damage_target_player;
    int c = instance->damage_target_card;
    if (get_color(p, c) & get_sleighted_color_test(player, card, clr))
    {
      upkeep_trigger_ability(player, card, event, player);

      if (event == EVENT_UPKEEP_TRIGGER_ABILITY)
      {
        add_counters(player, card, p, c, COUNTER_P1_P1, 1);
      }
    }
    if (event == EVENT_ABILITIES && affect_me(p, c))
    {
      event_result |= key;
      special_abilities(p, c, event, s_key, player, card);
    }
  }

  if (!IS_GAA_EVENT(event))
  {
    return 0;
  }

  card_instance_t *instance = get_card_instance(player, card);

  enum
  {
    CHOICE_EQUIP = 1,
    CHOICE_RING_EVOS,
    CHOICE_RING_XATHRID
  };

  if (event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card))
  {
    if (!is_equipping(player, card))
    {
      return basic_equipment(player, card, event, 1);
    }
    else
    {
      if (generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL))
      {
        if (get_id(player, card) == CARD_ID_RING_OF_EVOS_ISLE)
        {
          return 1;
        }
        if (get_id(player, card) == CARD_ID_RING_OF_XATHRID)
        {
          if (land_can_be_played & LCBP_REGENERATION)
          {
            return can_be_regenerated(instance->damage_target_player, instance->damage_target_card);
          }
        }
      }
      return basic_equipment(player, card, event, 1);
    }
  }

  if (event == EVENT_ACTIVATE)
  {
    instance->info_slot = 0;
    int abils[4] = {0, can_activate_basic_equipment(player, card, event, 1), 0, 0};
    if (get_id(player, card) == CARD_ID_RING_OF_EVOS_ISLE && is_equipping(player, card))
    {
      if (generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(2), 0, NULL,
                                    NULL))
      {
        abils[CHOICE_RING_EVOS] = 1;
      }
    }
    if (get_id(player, card) == CARD_ID_RING_OF_XATHRID && is_equipping(player, card))
    {
      if (generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(2), 0, NULL,
                                    NULL))
      {
        if ((land_can_be_played & LCBP_REGENERATION) &&
            can_be_regenerated(instance->damage_target_player, instance->damage_target_card))
        {
          abils[CHOICE_RING_XATHRID] = 1;
        }
      }
    }
    int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL, "Equip", abils[1], 5,
                        "Equipped crit gets Hexproof", abils[2], 10, "Regenerate equipped crits",
                        abils[3], 10);
    if (!choice)
    {
      spell_fizzled = 1;
      return 0;
    }
    if (choice == CHOICE_EQUIP)
    {
      basic_equipment(player, card, event, 1);
      if (spell_fizzled != 1)
      {
        int color = get_color(instance->targets[0].player, instance->targets[0].card);
        ai_modifier += (color & clr) ? 48 : -48;
      }
    }
    if (choice == CHOICE_RING_EVOS || choice == CHOICE_RING_XATHRID)
    {
      return generic_activated_ability(player, card, event, 0, MANACOST_X(2), 0, NULL, NULL);
    }
  }

  if (event == EVENT_RESOLVE_ACTIVATION)
  {
    card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
    int choice = instance->info_slot;
    if (choice == CHOICE_EQUIP)
    {
      return basic_equipment(player, card, event, 1);
    }
    if (choice == CHOICE_RING_EVOS)
    {
      if (get_id(instance->parent_controller, instance->parent_card) == CARD_ID_RING_OF_EVOS_ISLE)
      {
        pump_ability_until_eot(instance->parent_controller, instance->parent_card,
                               parent->damage_target_player, parent->damage_target_card, 0, 0, 0,
                               SP_KEYWORD_HEXPROOF);
      }
    }
    if (choice == CHOICE_RING_XATHRID)
    {
      if (can_be_regenerated(parent->damage_target_player, parent->damage_target_card))
      {
        regenerate_target(parent->damage_target_player, parent->damage_target_card);
      }
    }
  }

  return 0;
}

//--------------- Cards

// Ajani Sunstriker --> Child of Night

int card_ajani_caller_of_the_pride(int player, int card, event_t event){

	/* Ajani, Caller of the Pride	|1|W|W
	 * Planeswalker - Ajani (4)
	 * +1: Put a +1/+1 counter on up to one target creature.
	 * -3: Target creature gains flying and double strike until end of turn.
	 * -8: Put X 2/2 |Swhite Cat creature tokens onto the battlefield, where X is your life total. */

	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){

		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		int priority_hyperpump = 0;
		if( event == EVENT_ACTIVATE ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.keyword = KEYWORD_FLYING | KEYWORD_REACH;
			priority_hyperpump = ! check_battlefield_for_special_card(player, card, 1-player, 0, &this_test) ? 15 : 5;
			priority_hyperpump += ((count_counters(player, card, COUNTER_LOYALTY)*10)-30);
		}

		int priority_caturday = 0;
		if( event == EVENT_ACTIVATE ){
			priority_caturday += life[player] * 4;
			priority_hyperpump += ((count_counters(player, card, COUNTER_LOYALTY)*10)-80);
		}

		enum{
			CHOICE_COUNTER = 1,
			CHOICE_HYPERPUMP,
			CHOICE_CATURDAY
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Add a +1/+1 counter", 1, 10, 1,
						"Hyperpump a creature", can_target(&td), priority_hyperpump, -3,
						"Super Caturday", 1, priority_caturday, -8);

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
				case CHOICE_COUNTER:
				{
					if( can_target(&td) ){
						new_pick_target(&td, "TARGET_CREATURE", 0, 0);
					}
				}
				break;

				case CHOICE_HYPERPUMP:
					pick_target(&td, "TARGET_CREATURE");
					break;

				case CHOICE_CATURDAY:
					break;

			}
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		switch (choice)
		{
			case CHOICE_COUNTER:
			{
				if( instance->number_of_targets == 1 && valid_target(&td)){
					add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, 1);
				}
			}
			break;
			case CHOICE_HYPERPUMP:
			{
				if( valid_target(&td)){
					pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
											0, 0, KEYWORD_FLYING | KEYWORD_DOUBLE_STRIKE, 0);
				}
			}
			break;

			case CHOICE_CATURDAY:
			{
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_CAT, &token);
				token.pow = 2;
				token.tou = 2;
				token.qty = life[player];
				generate_token(&token);
			}
			break;
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_archaeomancer(int player, int card, event_t event){
/* CARD_ID_ARCHAEOMANCER	12539
Archaeomancer	|2|U|U
Creature - Human Wizard 1/2
When ~ enters the battlefield, return target instant or sorcery card from your graveyard to your hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select target Instant or Sorcery card.");
		if( new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND,
				get_id(player, card) != CARD_ID_MNEMONIC_WALL, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_arctic_aven(int player, int card, event_t event){
/* CARD_ID_ARCTIC_AVEN	12540
Arctic Aven	|2|U
Creature - Bird Wizard 2/1
Flying
~ gets +1/+1 as long as you control |Ha Plains.
|W: ~ gains lifelink until end of turn. (Damage dealt by this creature also causes you to gain that much life.) */

	return uthden_m13_creature(player, card, event, COLOR_WHITE, MANACOST_W(1), 0, SP_KEYWORD_LIFELINK);
}

int card_attended_knight(int player, int card, event_t event){
	/* Attended Knight	|2|W
	 * Creature - Human Knight 2/2
	 * First strike
	 * When ~ enters the battlefield, put a 1/1 |Swhite Soldier creature token onto the battlefield. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SOLDIER, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		generate_token(&token);
	}

	return 0;
}

int card_augur_of_bolas(int player, int card, event_t event){
/* CARD_ID_AUGUR_OF_BOLAS	12542
Augur of Bolas	|1|U
Creature - Merfolk Wizard 1/3
When ~ enters the battlefield, look at the top three cards of your library. You may reveal an instant or sorcery card from among them and put it into your hand.
Put the rest on the bottom of your library in any order. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int to_reveal = MIN(3, count_deck(player));
		if( to_reveal > 0 ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
			this_test.type_flag = F1_NO_CREATURE;
			this_test.create_minideck = to_reveal;
			this_test.no_shuffle = 1;
			if( new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test) >= 0){
				to_reveal--;
			}
			if( to_reveal > 0 ){
				put_top_x_on_bottom(player, player, to_reveal);
			}
		}
	}

	return 0;
}

int card_battlefligh_eagle(int player, int card, event_t event){
/* CARD_ID_BATTLEFLIGHT_EAGLE	12543
Battleflight Eagle	|4|W
Creature - Bird 2/2
Flying
When ~ enters the battlefield, target creature gets +2/+2 and gains flying until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.preferred_controller = player;
		td1.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td1) && pick_target(&td1, "TARGET_CREATURE") ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2, KEYWORD_FLYING, 0);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_blood_reckoning(int player, int card, event_t event)
{
  /* CARD_ID_BLOOD_RECKONING	12544
Blood Reckoning	|3|B
Enchantment
Whenever a creature attacks you or a planeswalker you control, that creature's controller loses 1 life. */

  store_attackers(player, card, event, DAT_SEPARATE_TRIGGERS, 1-player, -1, NULL);
  dat_ability(player, card, event, DAT_SEPARATE_TRIGGERS | DAT_RESOLVE_TRIGGER_MANDATORY, 1);
  if (event == EVENT_DAT_ABILITY)
    lose_life(current_turn, 1);
  return global_enchantment(player, card, event);
}

int card_bloodhunter_bat(int player, int card, event_t event){
/* CARD_ID_BLOODHUNTER_BAT	12545
Bloodhunter Bat	|3|B
Creature - Bat 2/2
Flying
When ~ enters the battlefield, target player loses 2 life and you gain 2 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.zone = TARGET_ZONE_PLAYERS;
		td1.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td1) && pick_target(&td1, "TARGET_PLAYER") ){
			lose_life(instance->targets[0].player, 2);
			gain_life(player, 2);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_boundless_realms(int player, int card, event_t event){
/* CARD_ID_BOUNDLESS_REALMS	12547
Boundless Realms	|6|G
Sorcery
Search your library for up to X basic land cards, where X is the number of lands you control, and put them onto the battlefield tapped. Then shuffle your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = count_subtype(player, TYPE_LAND, -1);
		if( amount > 0 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.subtype = SUBTYPE_BASIC;
			this_test.qty = amount;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_captains_call(int player, int card, event_t event){
	/* Captain's Call	|3|W
	 * Sorcery
	 * Put three 1/1 |Swhite Soldier creature tokens onto the battlefield. */

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SOLDIER, &token);
		token.pow = token.tou = 1;
		token.qty = 3;
		token.color_forced = COLOR_TEST_WHITE;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_cathedral_of_war(int player, int card, event_t event){
/* CARD_ID_CATHEDRAL_OF_WAR	12549
Cathedral of War	""
Land
~ enters the battlefield tapped.
Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
|T: Add |C to your mana pool. */

	exalted(player, card, event, 0, 0);

	return plain_mana_producer_tapped(player, card, event);
}

int card_chandras_fury(int player, int card, event_t event){
	/* Chandra's Fury	|4|R	0x2006628
	 * Instant
	 * ~ deals 4 damage to target player or planeswalker and 1 damage to each creature that player or that planeswalker's controller controls. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			damage_target0(player, card, 4);
			new_damage_all(player, card, instance->targets[0].player, 1, 1, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_PLAYER_OR_PLANESWALKER", 1, NULL);
}

int card_chadras_fury(int player, int card, event_t event){
  /* Chandra's Fury	|4|R
   * Instant
   * ~ deals 4 damage to target player or planeswalker and 1 damage to each creature that player or that planeswalker's controller controls. */

  //double entry
	return 0;
}

int card_chronomaton(int player, int card, event_t event){
/* CARD_ID_CHRONOMATON	12551
Chronomaton	|1
Artifact Creature - Golem 1/1
|1, |T: Put a +1/+1 counter on ~. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		add_counters(player, card, instance->parent_controller, instance->parent_card, COUNTER_P1_P1, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
}

int card_cleaver_riot(int player, int card, event_t event){
/* CARD_ID_CLEAVER_RIOT	12552
Cleaver Riot	|4|R
Sorcery
Creatures you control gain double strike until end of turn. (They deal both first-strike and regular combat damage.) */

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 0, 0, KEYWORD_DOUBLE_STRIKE, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_courtly_provacateur(int player, int card, event_t event){
/* CARD_ID_COURTLY_PROVOCATEUR	12553
Courtly Provocateur	|2|U
Creature - Human Wizard 1/1
|T: Target creature attacks this turn if able.
|T: Target creature blocks this turn if able. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int ai_choice = 0;
			if( current_turn == player  ){
				ai_choice = 1;
			}
			int choice = do_dialog(player, player, card, -1, -1," Force to attack\n Force to block", ai_choice);
			int key = SP_KEYWORD_MUST_ATTACK;
			if( choice == 1 ){
				key = SP_KEYWORD_MUST_BLOCK;
			}
			pump_ability_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, key);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_NONSICK|GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_cower_in_fear(int player, int card, event_t event){
/* CARD_ID_COWER_IN_FEAR	12554
Cower in Fear	|1|B|B
Instant
Creatures your opponents control get -1/-1 until end of turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, 1-player, -1, -1, -1, 0, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

// craterize --> stone rain

int card_crimson_muckwader(int player, int card, event_t event){
/* CARD_ID_CRIMSON_MUCKWADER	12556
Crimson Muckwader	|1|R
Creature - Lizard 2/1
~ gets +1/+1 as long as you control |Ha Swamp.
|2|B: Regenerate ~. (The next time this creature would be destroyed this turn, it isn't. Instead tap it, remove all damage from it, and remove it from combat.) */

	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
		basiclandtypes_controlled[player][get_hacked_color(player, card, COLOR_BLACK)] >= 1
	  ){
		event_result++;
	}
	return regeneration(player, card, event, MANACOST_XB(2, 1));
}

int card_crippling_blight(int player, int card, event_t event){
/* CARD_ID_CRIPPLING_BLIGHT	12557
Crippling Blight	|B
Enchantment - Aura
Enchant creature
Enchanted creature gets -1/-1 and can't block. */

	return generic_aura(player, card, event, 1-player, -1, -1, 0, SP_KEYWORD_CANNOT_BLOCK, 0, 0, 0);
}

// crusader of odric -->keldon warlord

int card_diabolic_revelation(int player, int card, event_t event){
/* CARD_ID_DIABOLIC_REVELATION	12559
Diabolic Revelation	|X|3|B|B
Sorcery
Search your library for up to X cards and put those cards into your hand. Then shuffle your library. */

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		charge_mana(player, COLOR_COLORLESS, -1);
		if( spell_fizzled != 1 ){
			return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot > 0 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			this_test.qty = instance->info_slot;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, 1, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_disciple_of_bolas(int player, int card, event_t event){
/* CARD_ID_DISCIPLE_OF_BOLAS	12560
Disciple of Bolas	|3|B
Creature - Human Wizard 2/1
When ~ enters the battlefield, sacrifice another creature. You gain X life and draw X cards, where X is that creature's power. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_CAUSED|SAC_RETURN_CHOICE|SAC_NO_CANCEL, &test);
		if( sac ){
			int amount = get_power(BYTE2(sac), BYTE3(sac));
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			gain_life(player, amount);
			draw_cards(player, amount);
		}
	}

	return 0;
}

int card_downpour(int player, int card, event_t event){
/* CARD_ID_DOWNPOUR	12561
Downpour	|1|U
Instant
Tap up to three target creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				tap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 3, NULL);
}

// dragon hatchling --> shivan dragon

int card_duskmantle_prowler(int player, int card, event_t event){
/* CARD_ID_DUSKMANTLE_PROWLER	12563
Duskmantle Prowler	|3|B
Creature - Vampire Rogue 2/2
Haste (This creature can attack and |T as soon as it comes under your control.)
Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.) */

	haste(player, card, event);
	exalted(player, card, event, 0, 0);
	return 0;
}

int card_duty_bound_dead(int player, int card, event_t event){
/* CARD_ID_DUTY_BOUND_DEAD	12564
Duty-Bound Dead	|B
Creature - Skeleton 0/2
Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
|3|B: Regenerate ~. (The next time this creature would be destroyed this turn, it isn't. Instead tap it, remove all damage from it, and remove it from combat.) */

	exalted(player, card, event, 0, 0);
	return regeneration(player, card, event, MANACOST_XB(3, 1));
}

int card_elderscale_wurm(int player, int card, event_t event)
{
/* CARD_ID_ELDERSCALE_WURM	12565
Elderscale Wurm	|4|G|G|G
Creature - Wurm 7/7
Trample
When ~ enters the battlefield, if your life total is less than 7, your life total becomes 7.
As long as you have 7 or more life, damage that would reduce your life total to less than 7 reduces it to 7 instead. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && life[player] < 7 )
		set_life_total(player, 7);

	card_instance_t* damage;
	if (event == EVENT_DAMAGE_REDUCTION
	  && event_result < 7
	  && life[player] >= 7
	  && (damage = get_card_instance(affected_card_controller, affected_card))
	  && damage->damage_target_player == player && damage->damage_target_card == -1)
	event_result = 7;

  if (event == EVENT_SHOULD_AI_PLAY && in_play(player, card) && life[player] >= 7)
	{
	  if (player == AI)
		ai_modifier += 480;
	  else
		ai_modifier -= 480;
	}

  return 0;
}

int card_encrust(int player, int card, event_t event){
/* CARD_ID_ENCRUST	12566
Encrust	|1|U|U
Enchantment - Aura
Enchant artifact or creature
Enchanted permanent doesn't untap during its controller's untap step and its activated abilities can't be activated. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		does_not_untap(instance->damage_target_player, instance->damage_target_card, event);
		leaves_play(player, card, event, 0, 0);
		if (event == EVENT_LEAVES_PLAY_ABILITY){
			disable_all_activated_abilities(instance->damage_target_player, instance->damage_target_card, 0);
		}
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE | TYPE_ARTIFACT);

	return disabling_targeted_aura(player, card, event, &td1, "Select target artifact or creature.", 2);
}

int card_faerie_invaders(int player, int card, event_t event){
/* CARD_ID_FAERIE_INVADERS	12567
Faerie Invaders	|4|U
Creature - Faerie Rogue 3/3
Flash (You may cast this spell any time you could cast an instant.)
Flying */

	return flash(player, card, event);
}

int card_faiths_reward(int player, int card, event_t event){
/* CARD_ID_FAITHS_REWARD	12568
Faith's Reward	|3|W
Instant
Return to the battlefield all permanent cards in your graveyard that were put there from the battlefield this turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		reanimate_all_dead_this_turn(player, TYPE_PERMANENT | GDC_NONTOKEN);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_firewing_phoenix(int player, int card, event_t event){
	/* Firewing Phoenix	|3|R
	 * Creature - Phoenix 4/2
	 * Flying
	 * |1|R|R|R: Return ~ from your graveyard to your hand. */

	if (event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XR(1, 3))){
		return GA_RETURN_TO_HAND;
	}

	if (event == EVENT_PAY_FLASHBACK_COSTS){
		charge_mana_multi(player, MANACOST_XR(1, 3));
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}
	return 0;
}

int card_flinthoof_boar(int player, int card, event_t event){
  /* Flinthoof Boar	|1|G
   * Creature - Boar 2/2
   * This creature gets +1/+1 as long as you control a Mountain.
   * |R: This creature gains haste until end of turn. (It can attack and |T this turn.) */

	return uthden_m13_creature(player, card, event, COLOR_RED, MANACOST_R(1), 0, SP_KEYWORD_HASTE);
}

int card_flames_of_the_firebrand(int player, int card, event_t event){
	/* Flames of the Firebrand	|2|R	0x2006664
	 * Sorcery
	 * ~ deals 3 damage divided as you choose among one, two, or three targets. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL){
		divide_damage(player, card, &td);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_ONE_OR_MULTIPLE_TARGETS, &td, "TARGET_ANY", 3, NULL);
}

int card_fungal_sprouting(int player, int card, event_t event){
	/* Fungal Sprouting	|3|G
	 * Sorcery
	 * Put X 1/1 |Sgreen Saproling creature tokens onto the battlefield, where X is the greatest power among creatures you control. */

	if( event == EVENT_RESOLVE_SPELL){
		int amount = 0;
		int count = 0;
		while(count < active_cards_count[player] ){
				if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) ){
					if( get_power(player, count) > amount ){
						amount = get_power(player, count);
					}
				}
				count++;
		}

		generate_tokens_by_id(player, card, CARD_ID_SAPROLING, amount);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_gem_of_becoming(int player, int card, event_t event)
{
  /* Gem of Becoming	|3
   * Artifact
   * |3, |T, Sacrifice ~: Search your library for an |H2Island card, a |H2Swamp card, and a |H2Mountain card. Reveal those cards and put them into your
   * hand. Then shuffle your library. */

  if (event == EVENT_RESOLVE_ACTIVATION)
	{
	  int i, subtypes[3] = { SUBTYPE_ISLAND, SUBTYPE_SWAMP, SUBTYPE_MOUNTAIN };
	  test_definition_t test;
	  for (i = 0; i < 3; ++i)
		{
		  new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", subtypes[i]));
		  test.subtype = get_hacked_subtype(player, card, subtypes[i]);
		  if (i != 2)
			test.no_shuffle = 1;

		  new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_SACRIFICE_ME, MANACOST_X(3), 0, NULL, NULL);
}

// glorious charge --> warrior's honor

int card_goblin_battle_jester(int player, int card, event_t event){
  /* Goblin Battle Jester	|3|R
   * Creature - Goblin 2/2
   * Whenever you cast a red spell, target creature can't block this turn. */

	if (trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_RED);
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_NONE, &test, player, card);
	}
	if (event == EVENT_SPA){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		card_instance_t* instance = get_card_instance(player, card);
		if (can_target(&td) && pick_target(&td, "TARGET_CREATURE")){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_griffin_protector(int player, int card, event_t event)
{
  /* Griffin Protector	|3|W
   * Creature - Griffin 2/3
   * Flying
   * Whenever another creature you control enters, this creature gets +1/+1 until end of turn. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		pump_until_eot_merge_previous(player, card, player, card, 1, 1);
	}

	return 0;
}

// ground seal --> vanilla

// guardian lions --> serra angel

int card_harbor_bandit(int player, int card, event_t event){
  /* Harbor Bandit	|2|B
   * Creature - Human Rogue 2/2
   * This creature gets +1/+1 as long as you control an Island.
   * |1|U: This creature can't be blocked this turn. */

	return uthden_m13_creature(player, card, event, COLOR_BLUE, MANACOST_XU(1, 1), 0, SP_KEYWORD_UNBLOCKABLE);
}

int card_healer_of_the_pride(int player, int card, event_t event)
{
  /* Healer of the Pride	|3|W
   * Creature - Cat Cleric 2/3
   * Whenever another creature you control enters, you gain 2 life. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 2);
	}

  return 0;
}

int card_hellion_crucible(int player, int card, event_t event)
{
  /* Hellion Crucible	""
   * Land
   * |T: Add |1 to your mana pool.
   * |1|R, |T: Put a pressure counter on ~.
   * |1|R, |T, Remove two pressure counters from ~ and sacrifice it: Put a 4/4 |Sred Hellion creature token with haste onto the battlefield. */

  enum
  {
    CHOICE_MANA = 1,
    CHOICE_COUNTER = 2,
    CHOICE_HELLION = 3
  };

  int pressure_available_or_mode;
  int hellion_available;
  int creature_count_local;
  int chosen_mode;
  card_instance_t *instance;
  uint32_t hellion_priority;
  token_generation_t token;

  if (event != EVENT_CAN_ACTIVATE)
  {
    if (event == EVENT_ACTIVATE)
    {
      instance = get_card_instance(player, card);
      instance->info_slot = 0;
      if (paying_mana() == 0)
      {
        pressure_available_or_mode = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 1,
                                                               2, 0, 0, 0, 1, 0, 0, NULL, NULL);
        hellion_available = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 9, 2, 0, 0,
                                                      0, 1, 0, 0x15a0200, NULL, NULL);
        creature_count_local = count_subtype(player, 2, -1);
        hellion_priority = 0;
        if (creature_count_local < 2)
        {
          hellion_priority = 0xf;
        }
        chosen_mode =
            dialog_impl(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, "Produce mana", 1, 8,
                        "Add Pressure counter", pressure_available_or_mode, 10,
                        "Generate an Hellion", hellion_available, hellion_priority, 0, 0, 0, 0);
        if (chosen_mode == 0)
        {
          spell_fizzled = 1;
          return 0;
        }
        instance->info_slot = chosen_mode;
        if (chosen_mode != CHOICE_MANA)
        {
          if (1U < (unsigned int)chosen_mode - 2U)
          {
            return 0;
          }
          add_state(player, card, 0x10);
          if (charge_mana_for_activated_ability(player, card, 1, 0, 0, 0, 1, 0) == 0)
          {
            remove_state(player, card, 0x10);
          }
          else
          {
            tap_card(player, card);
            if (chosen_mode == CHOICE_HELLION)
            {
              remove_counters(player, card, player, card, COUNTER_PRESSURE, 2);
              kill_card(player, card, KILL_SACRIFICE);
            }
          }
          tapped_for_mana_color = -1;
          return 0;
        }
      }
      else
      {
        instance->info_slot = 1;
      }
      event = EVENT_ACTIVATE;
    }
    else if ((event == EVENT_RESOLVE_ACTIVATION) || (event == EVENT_CLEANUP))
    {
      instance = get_card_instance(player, card);
      if (event == EVENT_RESOLVE_ACTIVATION)
      {
        pressure_available_or_mode = instance->info_slot;
        if (pressure_available_or_mode == 2)
        {
          add_counters(player, card, instance->parent_controller, instance->parent_card,
                       COUNTER_PRESSURE, 1);
          pressure_available_or_mode = instance->info_slot;
        }
        if (pressure_available_or_mode == 3)
        {
          default_token_definition(player, card, CARD_ID_HELLION, &token);
          token.color_forced = '\x10';
          token.tou = 4;
          token.pow = 4;
          token.s_key_plus = 4;
          generate_token(&token);
          return 0;
        }
      }
      return 0;
    }
  }
  return mana_producer(player, card, event);
}

int card_hydrosurge(int player, int card, event_t event){
	/* Hydrosurge	|U
	 * Instant
	 * Target creature gets -5/-0 until end of turn. */
	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -5, 0, 0, 0);
}

int card_jaces_phantasm(int player, int card, event_t event){
  /* Jace's Phantasm	|U
   * Creature - Illusion 1/1
   * Flying
   * This creature gets +4/+4 as long as an opponent has ten or more cards in their graveyard. */

	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( count_graveyard(1-player) >  9 ){
			event_result+=4;
		}
	}
	return 0;
}

int card_kindled_fury(int player, int card, event_t event){
	/* Kindled Fury	|R
	 * Instant
	 * Target creature gets +1/+0 and gains first strike until end of turn. */
	/* Precise Strike	|R
	 * Instant
	 * Target creature gets +1/+0 and gains first strike until end of turn. */
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 0, KEYWORD_FIRST_STRIKE, 0);
}

// knight of glory --> servant_of_nefarox

// knight of infamy --> servant_of_nefarox

// krenko's command --> dragon fodder

int card_krenko_mob_boss(int player, int card, event_t event){
	/* Krenko, Mob Boss	|2|R|R
	 * Legendary Creature - Goblin Warrior 3/3
	 * |T: Put X 1/1 |Sred Goblin creature tokens onto the battlefield, where X is the number of Goblins you control. */

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		generate_tokens_by_id(instance->parent_controller, instance->parent_card, CARD_ID_GOBLIN,
								count_subtype(player, TYPE_PERMANENT, SUBTYPE_GOBLIN));
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_liliana_of_the_dark_realms(int player, int card, event_t event){

	/* Liliana of the Dark Realms	|2|B|B
	 * Planeswalker - Liliana (3)
	 * +1: Search your library for a |H2Swamp card, reveal it, and put it into your hand. Then shuffle your library.
	 * -3: Target creature gets +X/+X or -X/-X until end of turn, where X is the number of |H1Swamps you control.
	 * -6: You get an emblem with "|H1Swamps you control have '|T: Add |B|B|B|B to your mana pool.'" */

	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

	  enum{
			CHOICE_TUTOR_SWAMP = 1,
			CHOICE_PUMP_OR_WEAKEN = 2,
			CHOICE_EMBLEM = 3
	  };
	  int choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Tutor a Swamp", 1, 5, 1,
						"Pump / Weaken creature", can_target(&td), 10, -3,
						"Get an Emblem", 1, check_battlefield_for_id(player, CARD_ID_LILIANAS_EMBLEM) ? -1 : 10, -6);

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
			  case CHOICE_PUMP_OR_WEAKEN:
				pick_target(&td, "TARGET_CREATURE");
				break;

			  case CHOICE_TUTOR_SWAMP:
				break;

			  case CHOICE_EMBLEM:
				break;
			}
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		switch (choice)
		  {
			case CHOICE_TUTOR_SWAMP:
			{
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_SWAMP));
				this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, 1, &this_test);
				break;
			}


			case CHOICE_PUMP_OR_WEAKEN:
				if( valid_target(&td) ){
					int amount = basiclandtypes_controlled[player][get_hacked_color(player, card, COLOR_BLACK)];
					int pump = amount;
					int choice2 = do_dialog(player, player, instance->parent_card, -1, -1, " Weaken target\n Pump target", instance->targets[0].player == player ? 1 : 0);
					if( choice2 == 0 ){
						pump = -amount;
					}
					pump_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, pump, pump);
				}
				break;

			case CHOICE_EMBLEM:
			  generate_token_by_id(player, card, CARD_ID_LILIANAS_EMBLEM);
			  break;
		  }
	}
	return planeswalker(player, card, event, 3);
}

int card_lilianas_emblem(int player, int card, event_t event){
  /* Liliana of the Dark Realms Emblem	""
   * Emblem - Liliana
   * Swamps you control have '|T: Add |B|B|B|B.' */

	/* The obvious and user-friendly implementation of adding BBB whenever a swamp is tapped for mana unfortunately isn't accurate - it breaks for e.g. an
	 * Underground Sea tapped for U (which should produce U, not UBBB).  So we fall back on the icky "click on this card, then choose a swamp to tap" interface.
	 * I considered combining this with a Mana Flare-like effect when a swamp is tapped for exactly B; however, this will break if something else has already
	 * replaced it.  For example, a Mana Reflection that's already doubled the mana before this can modify it will make this see that it's been tapped for BB
	 * and do nothing, when the player is expecting this to produce BBBB and the Mana Reflection to then double it to BBBBBBBB.  Since EVENT_TAP_CARD is handled
	 * as an unordered event instead of a proper trigger, the player can't sort the effects properly to fix it explicitly, either.
	 *
	 * The interface is poor, but at least the right mana ends up being produced.
	 *
	 * It doesn't end up being declared correctly, unfortunately, due to the usual problem with EVENT_COUNT_MANA and permanents_you_control_can_tap_for_mana() -
	 * it's impossible to replace the mana that the permanent itself declares available.  On the other hand, we know that they're swamps, so they can produce at
	 * least B; as a closer-than-usual approximation, this declares an additional BBB for cards it can tap, instead of the BBBB it normally would.  It works out
	 * right for basic swamps, though the Underground Sea from before will still end up declaring as "either BBBB or UBBB". */
	return permanents_you_control_can_tap_for_mana(player, card, event, TYPE_LAND, SUBTYPE_SWAMP, COLOR_BLACK, event == EVENT_COUNT_MANA ? 3 : 4);
}

int card_lilianas_shade(int player, int card, event_t event){

	/* Liliana's Shade	|2|B|B
	 * Creature - Shade 1/1
	 * When ~ enters the battlefield, you may search your library for a |H2Swamp card, reveal it, put it into your hand, then shuffle your library.
	 * |B: ~ gets +1/+1 until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_SWAMP));
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
}

int card_magmaquake(int player, int card, event_t event){

	/* Magmaquake	|X|R|R
	 * Instant
	 * ~ deals X damage to each creature without flying and each planeswalker. */

	if(event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);

		if( instance->info_slot > 0 ){
			APNAP(p,{
						int c;
						for (c = active_cards_count[p]-1; c > -1 ; c--){
							if (in_play(p, c) && ((is_what(p, c, TYPE_CREATURE) && !check_for_ability(p, c, KEYWORD_FLYING)) || is_planeswalker(p, c))){
								damage_creature(p, c, instance->info_slot, player, card);
							}
						};
					};
			);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_mark_of_the_vampire(int player, int card, event_t event){
/* CARD_ID_MARK_OF_THE_VAMPIRE	12590
Mark of the Vampire	|3|B
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2 and has lifelink. (Damage dealt by the creature also causes its controller to gain that much life.) */

	return generic_aura(player, card, event, player, 2, 2, 0, SP_KEYWORD_LIFELINK, 0, 0, 0);
}

int card_master_of_the_pearl_trident(int player, int card, event_t event){
/* CARD_ID_MASTER_OF_THE_PEARL_TRIDENT	12591
Master of the Pearl Trident	|U|U
Creature - Merfolk 2/2
Other Merfolk creatures you control get +1/+1 and have |H2islandwalk. (They can't be blocked as long as defending player controls |Han Island.) */

	return boost_creature_type(player, card, event, SUBTYPE_MERFOLK, 1, 1, get_hacked_walk(player, card, KEYWORD_ISLANDWALK), BCT_CONTROLLER_ONLY);
}

int card_mind_sculpt(int player, int card, event_t event){
/* CARD_ID_MIND_SCULPT	12592
Mind Sculpt	|1|U
Sorcery
Target opponent puts the top seven cards of his or her library into his or her graveyard. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			mill(instance->targets[0].player, 7);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td1, "TARGET_PLAYER", 1, NULL);
}

int card_mindclaw_shaman(int player, int card, event_t event){
	/* Mindclaw Shaman	|4|R
	 * Creature - Viashino Shaman 2/2
	 * When ~ enters the battlefield, target opponent reveals his or her hand. You may cast an instant or sorcery card from it without paying its mana cost. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && hand_count[1-player] > 0 && target_opponent(player, card) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");

		int selected = new_select_a_card(player, 1-player, TUTOR_FROM_HAND, 0, AI_MAX_CMC, -1, &this_test);
		if (selected != -1 && can_legally_play_iid(player, get_original_internal_card_id(1-player, selected))){
			opponent_plays_card_in_your_hand_for_free(1-player, selected);
		}
	}

	return 0;
}

int card_murder2(int player, int card, event_t event){
/* CARD_ID_MURDER	12594
Murder	|1|B|B
Instant
Destroy target creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
}

/* ManalinkEh 2022: 0x22b4140; original cards/m13.c:1313. */
static int has_mbt_by_iid(int iid, intptr_t unused1, int unused2, int unused3)
{
  int result;
  result = check_for_special_ability(-1, iid, (SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_HEXPROOF));
  if (result == 0)
  {
    return (unsigned int)((cards_data[iid].static_ability & 0x480) != 0);
  }
  return 1;
}

int card_mwonvuli_beast_tracker(int player, int card, event_t event){
/* CARD_ID_MWONVULI_BEAST_TRACKER	12595
Mwonvuli Beast Tracker	|1|G|G
Creature - Human Scout 2/1
When ~ enters the battlefield, search your library for a creature card with deathtouch, hexproof, reach, or trample and reveal it.
Shuffle your library and put that card on top of it. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card with deathtouch, hexproof, reach, or trample.");
		this_test.special_selection_function = has_mbt_by_iid;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &this_test);
	}
	return 0;
}

static int odric_effect(int player, int card, event_t event)
{
  if (event == EVENT_DECLARE_BLOCKERS || event == EVENT_CLEANUP)
  {
    event_flags &=
        ~EF_ATTACKER_CHOOSES_BLOCKERS; // Assumes all such effects last only for this combat
    kill_card(player, card, KILL_EXILE);
  }

  return 0;
}

int card_odric_master_tactician(int player, int card, event_t event)
{
/* CARD_ID_ODRIC_MASTER_TACTICIAN	12597
Odric, Master Tactician	|2|W|W
Legendary Creature - Human Soldier 3/4
First strike (This creature deals combat damage before creatures without first strike.)
Whenever ~ and at least three other creatures attack, you choose which creatures block this combat and how those creatures block. */

  check_legend_rule(player, card, event);

  // Whenever ~ and at least three other creatures attack, you choose which creatures block this combat and how those creatures block.
  if (event == EVENT_DECLARE_ATTACKERS && is_attacking(player, card) && count_attackers(player) > 3 && ! is_humiliated(player, card, AL_TRIG) )
	{
	  event_flags |= EF_ATTACKER_CHOOSES_BLOCKERS;
	  create_legacy_effect(player, card, odric_effect);
	}

  return 0;
}

int card_nefarox_overlord_of_grixis(int player, int card, event_t event){
/* CARD_ID_NEFAROX_OVERLORD_OF_GRIXIS	12596
Nefarox, Overlord of Grixis	|4|B|B
Legendary Creature - Demon 5/5
Flying
Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
Whenever ~ attacks alone, defending player sacrifices a creature. */

	check_legend_rule(player, card, event);

	if( exalted(player, card, event, 0, 0) == card ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		get_card_instance(player, card)->targets[1].player = 0;	// sacrifice() casually overwrites it, confusing declare_attackers_trigger() via exalted()
	}
	return 0;
}

int card_omniscience(int player, int card, event_t event){
/* CARD_ID_OMNISCIENCE	12598
Omniscience	|7|U|U|U
Enchantment
You may cast spells from your hand without paying their mana costs. */

	// Used externally
	if( is_humiliated(player, card, AL_STATIC) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int i;
		int result = 0;
		for(i=0; i<active_cards_count[player]; i++){
			if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) ){
				int tr = can_legally_play_card_in_hand(player, i);
				if( tr ){
					if( tr == 99 && (is_what(player, i, TYPE_INTERRUPT) || is_what(player, i, TYPE_INTERRUPT | TYPE_CREATURE)) ){
						return 99;
					}
					if( tr == 1 && (is_what(player, i, TYPE_INSTANT) || can_sorcery_be_played(player, event) ||
                      can_sorcery_be_played(player, event) || flash(player, i, event)) ){
						return 1;
					}
				}
			}
		}
		return result;
	}

	if( event == EVENT_ACTIVATE ){
		int playable[2][hand_count[player]];
		int pc = 0;
		int i;
		for(i=0; i<active_cards_count[player]; i++){
			if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) ){
				int tr = can_legally_play_card_in_hand(player, i);
				if( tr ){
					if( tr == 99 && (is_what(player, i, TYPE_INTERRUPT) || is_what(player, i, TYPE_INTERRUPT | TYPE_CREATURE)) ){
						playable[0][pc] = get_card_instance(player, i)->internal_card_id;
						playable[1][pc] = i;
						pc++;
					}
					if( tr == 1 && (is_what(player, i, TYPE_INSTANT) || can_sorcery_be_played(player, event) ||
                      can_sorcery_be_played(player, event) || flash(player, i, event)) ){
						playable[0][pc] = get_card_instance(player, i)->internal_card_id;
						playable[1][pc] = i;
						pc++;
					}
				}
			}
		}

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a non-land card to play.");
		this_test.type_flag = DOESNT_MATCH;

		int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_CMC, -1, &this_test);
		if( selected != -1 ){
			play_card_in_hand_for_free(player, playable[1][selected]);
			cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
		}
		else{
			spell_fizzled = 1;
			return 0;
		}
	}

	return global_enchantment(player, card, event);
}

int card_predatory_rampage(int player, int card, event_t event){
/* CARD_ID_PREDATORY_RAMPAGE	12599
Predatory Rampage	|3|G|G
Sorcery
Creatures you control get +3/+3 until end of turn. Each creature your opponents control blocks this turn if able. */

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 3, 3, 0, 0);
		pump_subtype_until_eot(player, card, 1-player, -1, 0, 0, 0, SP_KEYWORD_MUST_BLOCK);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

// primal huntbeast --> gladecover scout

int card_prized_elephant(int player, int card, event_t event){
/* CARD_ID_PRIZED_ELEPHANT	12601
Prized Elephant	|3|W
Creature - Elephant 3/3
~ gets +1/+1 as long as you control |Ha Forest.
|G: ~ gains trample until end of turn. (If this creature would assign enough damage to its blockers to destroy them,
you may have it assign the rest of its damage to defending player or planeswalker.) */

	return uthden_m13_creature(player, card, event, COLOR_GREEN, MANACOST_G(1), KEYWORD_TRAMPLE, 0);
}

int card_public_execution(int player, int card, event_t event){
/* CARD_ID_PUBLIC_EXECUTION	12602
Public Execution	|5|B
Instant
Destroy target creature an opponent controls. Each other creature that player controls gets -2/-0 until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			pump_subtype_until_eot(player, card, instance->targets[0].player, -1, -2, 0, 0, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td1, "Select target creature an opponent controls.", 1, NULL);
}

int card_rangers_path(int player, int card, event_t event){

	/* Ranger's Path	|3|G
	 * Sorcery
	 * Search your library for up to two |H2Forest cards and put them onto the battlefield tapped. Then shuffle your library. */

	 if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_FOREST));
		this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		this_test.qty = 2;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* ManalinkEh 2022: 0x22b8670; original cards/m13.c:1539. */
int card_rhox_faithmender(int player, int card, event_t event)
{
  /* Rhox Faithmender	|3|W
   * Creature - Rhino Monk 1/5
   * Lifelink (Damage dealt by this creature also causes you to gain that much life.)
   * If you would gain life, you gain twice that much life instead. */

  enum
  {
    XTRIGGER_REPLACE_GAIN_LIFE = 16778752
  };

  xtrigger_t current_xtrigger;

  lifelink(player, card, event);
  current_xtrigger = trigger_condition;
  if (trigger_condition == TRIGGER_XTRIGGER)
  {
    current_xtrigger = xtrigger_impl_value_dont_use_directly;
  }
  if ((((current_xtrigger == XTRIGGER_REPLACE_GAIN_LIFE) && (card == affected_card)) &&
       (player == affected_card_controller)) &&
      (((reason_for_trigger_controller == player && (trigger_cause_controller == player)) &&
        (0 < life_gained))))
  {
    if (!is_humiliated(player, card, AL_TRIG))
    {
      if (event == EVENT_TRIGGER)
      {
        event_result = event_result | 2;
      }
      else if (event == EVENT_RESOLVE_TRIGGER)
      {
        life_gained = life_gained << 1;
      }
    }
  }
  return 0;
}

// Reckless Brute --> Flameborn Hellion

// rhox faithmender --> child of night

int card_card_ring_of_evos_isle(int player, int card, event_t event){
/* CARD_ID_RING_OF_EVOS_ISLE	12606
Ring of Evos Isle	|2
Artifact - Equipment
|2: Equipped creature gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.)
At the beginning of your upkeep, put a +1/+1 counter on equipped creature if it's |Sblue.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

	return m13_ring(player, card, event, COLOR_TEST_BLUE, 0, 0);
}

int card_ring_of_kalonia(int player, int card, event_t event){
/* CARD_ID_RING_OF_KALONIA	12607
Ring of Kalonia	|2
Artifact - Equipment
Equipped creature has trample. (If it would assign enough damage to its blockers to destroy them, you may have it assign the rest of its damage to defending player or planeswalker.)
At the beginning of your upkeep, put a +1/+1 counter on equipped creature if it's |Sgreen.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

	return m13_ring(player, card, event, COLOR_TEST_GREEN, KEYWORD_TRAMPLE, 0);
}

int card_ring_of_thune(int player, int card, event_t event){
/* CARD_ID_RING_OF_THUNE	12608
Ring of Thune	|2
Artifact - Equipment
Equipped creature has vigilance. (Attacking doesn't cause it to tap.)
At the beginning of your upkeep, put a +1/+1 counter on equipped creature if it's |Swhite.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

	return m13_ring(player, card, event, COLOR_TEST_WHITE, 0, SP_KEYWORD_VIGILANCE);
}

int card_ring_of_valkas(int player, int card, event_t event){
/* CARD_ID_RING_OF_VALKAS	12609
Ring of Valkas	|2
Artifact - Equipment
Equipped creature has haste. (It can attack and |T no matter when it came under your control.)
At the beginning of your upkeep, put a +1/+1 counter on equipped creature if it's |Sred.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

	return m13_ring(player, card, event, COLOR_TEST_RED, 0, SP_KEYWORD_HASTE);
}

int card_ring_of_xathrid(int player, int card, event_t event)
{
  /* CARD_ID_RING_OF_XATHRID	12610
  Ring of Xathrid	|2
  Artifact - Equipment
  |2: Regenerate equipped creature. (The next time that creature would be destroyed this turn, it
  isn't. Instead tap it, remove all damage from it, and remove it from combat.) At the beginning of
  your upkeep, put a +1/+1 counter on equipped creature if it's |Sblack. Equip |1 (|1: Attach to
  target creature you control. Equip only as a sorcery.) */

  card_instance_t *instance = get_card_instance(player, card);
  if (event == EVENT_CHECK_ABILITIES &&
      affect_me(instance->damage_target_player, instance->damage_target_card) &&
      is_equipping(player, card) && can_use_activated_abilities(player, card) &&
      has_mana_for_activated_ability(player, card, MANACOST_X(2)) &&
      can_be_regenerated(instance->damage_target_player, instance->damage_target_card))
    check_abilities_keywords |= KEYWORD_REGENERATION;

  return m13_ring(player, card, event, COLOR_TEST_BLACK, 0, 0);
}

int card_roaring_primadox(int player, int card, event_t event){
/* CARD_ID_ROARING_PRIMADOX	12611
Roaring Primadox	|3|G
Creature - Beast 4/4
At the beginning of your upkeep, return a creature you control to its owner's hand. */

	if( trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) && reason_for_trigger_controller == player ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.allow_cancel = 0;

		return bounce_permanent_at_upkeep(player, card, event, &td);
	}

	return 0;
}

int card_rummaging_goblin(int player, int card, event_t event){
/* CARD_ID_RUMMAGING_GOBLIN	12612
Rummaging Goblin	|2|R
Creature - Goblin Rogue 1/1
|T, Discard a card: Draw a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_sands_of_delirium(int player, int card, event_t event){
/* CARD_ID_SANDS_OF_DELIRIUM	12613
Sands of Delirium	|3
Artifact
|X, |T: Target player puts the top X cards of his or her library into his or her graveyard. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			mill(instance->targets[0].player, instance->info_slot);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(-1), 0, &td, "TARGET_PLAYER");
}

// searing spear --> lighting bolt

int card_serpents_gift(int player, int card, event_t event){
	/* Serpent's Gift	|2|G
	 * Instant
	 * Target creature gains deathtouch until end of turn. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	return vanilla_pump(player, card, event, &td, 0, 0, 0, SP_KEYWORD_DEATHTOUCH);
}

int card_show_of_valor(int player, int card, event_t event){
	/* Show of Valor	|1|W
	 * Instant
	 * Target creature gets +2/+4 until end of turn. */
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 4, 0, 0);
}

int card_slumbering_dragon(int player, int card, event_t event)
{
  /* Slumbering Dragon	|R
   * Creature - Dragon 3/3
   * Flying
   * This creature can't attack or block unless it has five or more +1/+1 counters on it.
   * Whenever a creature attacks you or a planeswalker you control, put a +1/+1 counter on this creature. */

	// ~ can't attack or block unless it has five or more +1/+1 counters on it.
	if ((event == EVENT_ATTACK_LEGALITY || event == EVENT_BLOCK_LEGALITY) && affect_me(player, card) && count_1_1_counters(player, card) < 5 &&
		! is_humiliated(player, card, AL_STATIC)
	)
		event_result = 1;

  // Whenever a creature attacks you or a planeswalker you control, put a +1/+1 counter on ~.
  store_attackers(player, card, event, DAT_SEPARATE_TRIGGERS, 1-player, -1, NULL);
  dat_ability(player, card, event, DAT_SEPARATE_TRIGGERS | DAT_RESOLVE_TRIGGER_MANDATORY, 0);
  if (event == EVENT_DAT_ABILITY)
	add_counters(player, card, player, card, COUNTER_P1_P1, 1);

  return 0;
}

// smelt --> shatter

int card_spelltwine(int player, int card, event_t event){
  /* Spelltwine |5|U
   * 	  Sorcery
   * 	  Exile target instant or sorcery card from your graveyard and target instant or sorcery card from an opponent's graveyard.
   * 	  Copy those cards. Cast the copies if able without paying their mana costs. Exile Spelltwine. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_CAN_CAST ){
		if( basic_spell(player, card, event) ){
			if( (count_graveyard_by_type(player, TYPE_SPELL) > 0 && ! graveyard_has_shroud(player)) &&
				(count_graveyard_by_type(1-player, TYPE_SPELL) > 0 && ! graveyard_has_shroud(1-player))
			  ){
				return 1;
			}
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an Instant or Sorcery card.");
		if( select_target_from_grave_source(player, card, player, 0, AI_MAX_CMC, &this_test, 0) != -1 ){
			if( select_target_from_grave_source(player, card, 1-player, 0, AI_MAX_CMC, &this_test, 1) == -1 ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int spells[2] = {-1, -1};
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			spells[0] = get_grave(player)[selected];
			rfg_card_from_grave(player, selected);
		}
		selected = validate_target_from_grave_source(player, card, 1-player, 1);
		if( selected != -1 ){
			spells[1] = get_grave(1-player)[selected];
			rfg_card_from_grave(1-player, selected);
		}
		int i;
		for(i=0; i<2; i++){
			if( spells[i] != -1 ){
				copy_spell(player, cards_data[spells[i]].id);
			}
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_staff_of_nin(int player, int card, event_t event){
	/* Staff of Nin	|6	0x200686c
	 * Artifact
	 * At the beginning of your upkeep, draw a card.
	 * |T: ~ deals 1 damage to any target. */
	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		draw_cards(player, 1);
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ANY");
}

int card_sublime_archangel(int player, int card, event_t event)
{
  /* Sublime Archangel	|2|W|W
   * Creature - Angel 4/3
   * Flying
   * Exalted (Whenever a creature you control attacks alone, that creature gets +1/+1 until end of turn.)
   * Other creatures you control have exalted. (If a creature has multiple instances of exalted, each triggers separately.) */

  // Exalted
  // Other creatures you control have exalted.
  store_attackers(player, card, event, DAT_ATTACKS_ALONE | DAT_TRACK, player, -1, NULL);
  dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
  if (event == EVENT_DAT_ABILITY)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int attacker = BYTE0(instance->targets[2].player);
	  if (in_play(player, attacker))
		{
		  int c, amount = 0;
		  for (c = 0; c < active_cards_count[player]; ++c)
			if (in_play(player, c) && is_what(player, c, TYPE_CREATURE) && !is_humiliated(player, c, AL_TRIG))
			  ++amount;

		  if (amount > 0)
			pump_until_eot(player, card, player, attacker, amount, amount);
		}
	}

  return 0;
}

int card_switcheroo(int player, int card, event_t event){
	/* Switcheroo	|4|U
	 * Sorcery
	 * Exchange control of two target creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_CAN_CAST){
		if (player == AI && IS_AI(player)){
			td.preferred_controller = td.allowed_controller = player;
			if (!generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL)){
				return 0;
			}
			td.preferred_controller = td.allowed_controller = 1-player;
			if (!can_target(&td)){
				return 0;
			}
		} else {
			return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 2, NULL);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if (player == AI && IS_AI(player)){
			td.preferred_controller = td.allowed_controller = player;
		}
		if (new_pick_target(&td, "TARGET_CREATURE", 0, 1)){
			if (player == AI && IS_AI(player)){
				td.preferred_controller = td.allowed_controller = 1-player;
			}
			add_state(instance->targets[0].player, instance->targets[0].card, STATE_TARGETTED|STATE_CANNOT_TARGET);
			new_pick_target(&td, "TARGET_CREATURE", 1, 1);
			remove_state(instance->targets[0].player, instance->targets[0].card, STATE_TARGETTED|STATE_CANNOT_TARGET);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td, 1) ){
			exchange_control_of_target_permanents(player, card, instance->targets[0].player, instance->targets[0].card,
													instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_talrands_invocation(int player, int card, event_t event){
	/* Talrand's Invocation	|2|U|U
	 * Sorcery
	 * Put two 2/2 |Sblue Drake creature tokens with flying onto the battlefield. */

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DRAKE, &token);
		token.pow = token.tou = 2;
		token.color_forced = COLOR_TEST_BLUE;
		token.qty = 2;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_talrand_sky_summoner(int player, int card, event_t event){
	/* Talrand, Sky Summoner	|2|U|U
	 * Legendary Creature - Merfolk Wizard 2/2
	 * Whenever you cast an instant or sorcery spell, put a 2/2 |Sblue Drake creature token with flying onto the battlefield. */

	check_legend_rule(player, card, event);
	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);
	if (event == EVENT_SPA){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DRAKE, &token);
		token.pow = token.tou = 2;
		token.color_forced = COLOR_TEST_BLUE;
		generate_token(&token);
	}
	return 0;
}

int card_thragtusk(int player, int card, event_t event)
{
  /* Thragtusk	|4|G
   * Creature - Beast 5/3
   * When ~ enters the battlefield, you gain 5 life.
   * When ~ leaves the battlefield, put a 3/3 |Sgreen Beast creature token onto the battlefield. */

  token_generation_t token;
  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
  if (event == EVENT_ETB)
  {
    gain_life(player, 5);
    leaves_play(player, card, EVENT_ETB, 1, 1);
    return 0;
  }
  leaves_play(player, card, event, 1, 1);
  if (event != EVENT_LEAVES_PLAY_ABILITY)
  {
    return 0;
  }
  default_token_definition(player, card, CARD_ID_BEAST, &token);
  token.tou = 3;
  token.pow = 3;
  token.color_forced = '\b';
  generate_token(&token);
  return 0;
}

int card_thundermaw_hellkite(int player, int card, event_t event){
  /* Thundermaw Hellkite	|3|R|R
   * Creature - Dragon 5/5
   * Flying
   * Haste (This creature can attack and |T as soon as it comes under your control.)
   * When this creature enters, it deals 1 damage to each creature with flying your opponents control. Tap those creatures. */

	haste(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		new_damage_all(player, card, 1-player, 1, 0, &this_test);
		int count = active_cards_count[1-player]-1;
		while(count > -1){
				if( in_play(1-player, count) && check_for_ability(1-player, count, KEYWORD_FLYING) ){
					tap_card(1-player, count);
				}
				count--;
		}
	}

	return 0;
}

int card_timberpack_wolf(int player, int card, event_t event){
  /* Timberpack Wolf	|1|G	=>m13.c:card_timberpack_wolf
   * Creature - Wolf 2/2
   * ~ gets +1/+1 for each other creature you control named ~. */

	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		int amount = 0;
		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && c != card && in_play(p, c) && has_same_name(player, card, p, c) ){
										amount++;
									}
								};
		);
		event_result += amount;
	}
	return 0;
}

int card_touch_of_the_eternal(int player, int card, event_t event){
  /* Touch of the Eternal	|5|W|W
   * Enchantment
   * At the beginning of your upkeep, count the number of permanents you control. Your life total becomes that number. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		set_life_total(player, count_permanents_by_type(player, TYPE_PERMANENT));
	}
	return global_enchantment(player, card, event);
}

int card_trading_post(int player, int card, event_t event){
  /* Trading Post |4
   * 	  Artifact
   * 	  {1}, {T}, Discard a card: You gain 4 life.
   * 	  {1}, {T}, Pay 1 life: Put a 0/1 white Goat creature token onto the battlefield.
   * 	  {1}, {T}, Sacrifice a creature: Return target artifact card from your graveyard to your hand.
   * 	  {1}, {T}, Sacrifice an artifact: Draw a card. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ARTIFACT, "Select an artifact card.");

	test_definition_t test2;
	new_default_test_definition(&test2, TYPE_ANY, "Select a card to discard.");

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL) ){
		if( hand_count[player] > 0 ){
			return 1;
		}
		if( can_pay_life(player, 1) ){
			return 1;
		}
		if( can_sacrifice_as_cost(player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0) &&
			count_graveyard_by_type(player, TYPE_ARTIFACT) > 0 && ! graveyard_has_shroud(player)
		  ){
			return 1;
		}
		if( can_sacrifice_as_cost(player, 1, TYPE_ARTIFACT, 0, 0, 0, 0, 0, 0, 0, -1, 0) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		const int *grave = get_grave(player);
		int abils[4] = {	hand_count[player] > 0,
							can_pay_life(player, 1),
							can_sacrifice_as_cost(player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0) && count_graveyard_by_type(player, TYPE_ARTIFACT) > 0
							&& ! graveyard_has_shroud(player),
							can_sacrifice_as_cost(player, 1, TYPE_ARTIFACT, 0, 0, 0, 0, 0, 0, 0, -1, 0)
						};
		/* An unavailable mode has no candidate to score.  In particular, an
		   empty graveyard makes new_select_a_card() return -1; indexing that
		   result also prompted for an irrelevant card before the mode dialog. */
		int return_priority = 0;
		if( player == AI && abils[2] ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_VALUE, -1, &test);
			if( selected >= 0 && selected < count_graveyard(player) ){
				return_priority = count_subtype(player, TYPE_CREATURE, -1)*2 + get_base_value(-1, grave[selected]);
			}
		}
		int priorities[4] = { 	player == AI ? 40-(life[player]*2) : 0,
								player == AI ? ((count_subtype(1-player, TYPE_CREATURE, -1)-count_subtype(player, TYPE_CREATURE, -1))*3) +
												(10 * (current_phase < PHASE_DECLARE_BLOCKERS)) + (5*(life[player] > 7)) : 0,
									return_priority,
								player == AI ? count_subtype(player, TYPE_ARTIFACT, -1)*2 + (14-(hand_count[player]*2)) : 0
							};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
						"Gain 4 life.", abils[0], priorities[0],
						"Generate a 0/1 white Goat.", abils[1], priorities[1],
						"Return an artifact.", abils[2], priorities[2],
						"Draw a card.", abils[3], priorities[3]);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, MANACOST_X(1)) ){
			if( choice == 1 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test2);
				if( selected != -1 ){
					discard_card(player, selected);
					tap_card(player, card);
					instance->info_slot = choice;
				}
				else{
					spell_fizzled = 1;
					return 0;
				}
			}
			if( choice == 2 ){
				lose_life(player, 1);
				tap_card(player, card);
				instance->info_slot = choice;
			}
			if( choice == 3 ){
				if( sacrifice(player, card, player, 0, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0) ){
					select_target_from_grave_source(player, card, player, 1, AI_MAX_VALUE, &test, 0);
					instance->info_slot = choice;
					tap_card(player, card);
				}
				else{
					spell_fizzled = 1;
					return 0;
				}
			}
			if( choice == 4 ){
				if( sacrifice(player, card, player, 0, TYPE_ARTIFACT, 0, 0, 0, 0, 0, 0, 0, -1, 0) ){
					instance->info_slot = choice;
					tap_card(player, card);
				}
				else{
					spell_fizzled = 1;
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 ){
			gain_life(player, 4);
		}
		if( instance->info_slot == 2 ){
			generate_token_by_id(player, card, CARD_ID_GOAT);
		}
		if( instance->info_slot == 3 ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
		if( instance->info_slot == 4 ){
			draw_cards(player, 1);
		}
	}

	return 0;
}

int card_tricks_of_the_trade(int player, int card, event_t event){
  /* Tricks of the Trade	|3|U
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature gets +2/+0 and can't be blocked. */

	return generic_aura(player, card, event, player, 2, 0, 0, SP_KEYWORD_UNBLOCKABLE, 0, 0, 0);
}

int card_vedalken_entrancer(int player, int card, event_t event){
  /* Vedalken Entrancer	|3|U
   * Creature - Vedalken Wizard 1/4
   * |U, |T: Target player mills two cards. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			mill(instance->targets[0].player, 2);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_U(1), 0, &td, "TARGET_PLAYER");
}

int card_veilborn_ghoul(int player, int card, event_t event){
  /* Veilborn Ghoul	|4|B
   * Creature - Zombie 4/1
   * This creature can't block.
   * Whenever a Swamp you control enters, you may return this card from your graveyard to your hand. */

	cannot_block(player, card, event);

	return 0;
}

int card_vile_rebirth(int player, int card, event_t event){
	/* Vile Rebirth	|B
	 * Instant
	 * Exile target creature card from a graveyard. Put a 2/2 |Sblack Zombie creature token onto the battlefield. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if( selected != -1 ){
			rfg_card_from_grave(instance->targets[0].player, selected);
			generate_token_by_id(player, card, CARD_ID_ZOMBIE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);
}

int card_void_stalker(int player, int card, event_t event){
  /* Void Stalker	|1|U
   * Creature - Elemental 2/1
   * |2|U, |T: Put this creature and target creature on top of their owners' libraries, then those players shuffle their libraries. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			if (!(instance->targets[0].card == card && instance->targets[0].player == player)){
				shuffle_into_library(instance->targets[0].player, instance->targets[0].card);
			}
			shuffle_into_library(player, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XU(2, 1), 0, &td, "TARGET_CREATURE");
}

int card_war_falcon(int player, int card, event_t event){
  /* War Falcon	|W
   * Creature - Bird 2/1
   * Flying
   * This creature can't attack unless you control a Knight or a Soldier. */

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( ! check_battlefield_for_subtype(player, TYPE_PERMANENT, SUBTYPE_SOLDIER) &&
			! check_battlefield_for_subtype(player, TYPE_PERMANENT, SUBTYPE_KNIGHT)
		  ){
			event_result = 1;
		}
	}

	return 0;
}

// Warclamp Mastiff --> vanilla

int card_watercourser(int player, int card, event_t event){
  /* Watercourser	|2|U	=>m13.c:card_watercourser
   * Creature - Elemental 2/3
   * |U: ~ gets +1/-1 until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_U(1), 1, -1, 0, 0);
}

int card_wild_guess(int player, int card, event_t event){
  /* Wild Guess	|R|R
   * Sorcery
   * As an additional cost to cast this spell, discard a card.
   * Draw two cards. */

	if( event == EVENT_CAN_CAST && hand_count[player] > 1 ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		discard(player, 0, player);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_wits_end(int player, int card, event_t event){
  /* Wit's End	|5|B|B
   * Sorcery
   * Target player discards their hand. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			new_discard_all(instance->targets[0].player, player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_worldfire(int player, int card, event_t event){
  /* Worldfire English |6|R|R|R
   * 	  Sorcery
   * 	  Exile all permanents. Exile all cards from all hands and graveyards. Each player's life total becomes 1. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		new_manipulate_all(player, card, ANYBODY, &this_test, KILL_EXILE);

		APNAP(p, {
					int count = count_graveyard(p)-1;
					while( count > -1 ){
							rfg_card_from_grave(p, count);
							count--;
					}
					count = active_cards_count[p]-1;
					while( count > -1 ){
							if( in_hand(p, count) )
								rfg_card_in_hand(p, count);
							count--;
					};
				};
		);

		APNAP(p, {set_life_total(p, 1);};);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_yeva_forcemage(int player, int card, event_t event){
  /* Yeva's Forcemage	|2|G
   * Creature - Elf Shaman 2/2
   * When this creature enters, target creature gets +2/+2 until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.allow_cancel = 0;
		td1.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td1) && pick_target(&td1, "TARGET_CREATURE") ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2, 0, 0);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_yeva_natures_herald(int player, int card, event_t event)
{
  /* Yeva, Nature's Herald	|2|G|G
   * Legendary Creature - Elf Shaman 4/4
   * Flash
   * You may cast green creature cards as though they had flash. */

  check_legend_rule(player, card, event);

  if (flash(player, card, event))
	return 1;

  if (!IS_ACTIVATING(event))
	return 0;

  target_definition_t td;
  base_target_definition(player, card, &td, TYPE_CREATURE);
  td.allowed_controller = td.preferred_controller = player;
  td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
  td.zone = TARGET_ZONE_HAND;

  const char* prompt = (event == EVENT_ACTIVATE ? get_sleighted_color_text(player, card, "Select a %s creature card.", COLOR_GREEN) : NULL);
  return can_play_cards_as_though_they_had_flash(player, card, event, &td, prompt, 1);
}

#ifndef SHANDALAR
/* ManalinkEh 2022: 0x22b48c0; original cards/m13.c:2422. */
static int xathrid_ability_legacy(int player, int card, event_t event)
{
  card_instance_t *instance;

  if (event == EVENT_ABILITIES)
  {
    instance = in_play(player, card);
    if (((instance != NULL) && (instance->damage_target_card == affected_card)) &&
        (instance->damage_target_player == affected_card_controller))
    {
      event_result = event_result | KEYWORD_DEFENDER;
      disable_all_activated_abilities((int)instance->damage_target_player,
                                           instance->damage_target_card, 1);
    }
  }
  return 0;
}
#endif

int card_xathrid_gorgon(int player, int card, event_t event){

	/* Xathrid Gorgon	|5|B
	 * Creature - Gorgon 3/6
	 * Deathtouch
	 * |2|B, |T: Put a petrification counter on target creature. It gains defender and becomes a colorless artifact in addition to its other types.
				Its activated abilities can't be activated. */

	deathtouch(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_PETRIFICATION, 1);	// does nothing, per rulings

			int leg = create_targetted_legacy_effect(player, card, xathrid_ability_legacy, instance->targets[0].player, instance->targets[0].card);
			if (leg != -1){
				get_card_instance(instance->parent_controller, leg)->token_status |= STATUS_INVISIBLE_FX;
			}

			if (!is_what(instance->targets[0].player, instance->targets[0].card, TYPE_ARTIFACT)){
				leg = turn_into_artifact(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0);
				if (leg != -1){
					get_card_instance(instance->parent_controller, leg)->token_status |= STATUS_INVISIBLE_FX;
				}
			}

			// The only effect left visible
			change_color(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, CHANGE_COLOR_SET|CHANGE_COLOR_NO_SLEIGHT);

			if (ai_is_speculating == 1
                && check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_DEFENDER)
                && (get_card_instance(instance->targets[0].player, instance->targets[0].card)->targets[17].card & 0x38)){
                ai_modifier -= 99;
            }
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XB(2, 1), 0, &td, "TARGET_CREATURE");
}
