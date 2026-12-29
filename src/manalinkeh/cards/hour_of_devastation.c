#include "manalink.h"

// Funstions
int eternalize(int player, int card, event_t event, card_id_t cid, int x, int b, int u, int g, int r, int w){
	//static int eternalize(int player, int card, event_t event, int t_player, int t_card, int x, int b, int u, int g, int r, int w){
	/*702.128. Eternalize
	702.128a Eternalize is an activated ability that functions while the card with eternalize is in a graveyard. "Eternalize [cost]" means "[Cost],
	           Exile this card from your graveyard: Create a token that's a copy of this card, except it's black, it's 4/4, it has no mana cost, and it's a Zombie
			   in addition to its other types. Activate this ability only any time you could cast a sorcery."*/

 if (event == EVENT_GRAVEYARD_ABILITY
	  && has_mana_multi(player, x, b, u, g, r, w) && can_sorcery_be_played(player, event))
	return GA_ETERNALIZE | GA_BASIC;

  if (event == EVENT_PAY_FLASHBACK_COSTS)
	{
	  charge_mana_multi(player, x, b, u, g, r, w);
	  if (cancel != 1)
		return GAPAID_EXILE;
	}

  if (event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY)
	{
	  token_generation_t token;
	  default_token_definition(player, card, cid, &token);
	  token.color_forced = COLOR_TEST_BLACK;
	  token.no_sleight = 1;
	  token.pow = token.tou = 4;
	  token.special_flags3 = SF3_EMBALMED_OR_ETERNALIZED;
	  generate_token(&token);
	}

  return event == EVENT_CAN_CAST;
}

// Static Functions
static int hou_god_legacy(int player, int card, event_t event){
	if( eot_trigger(player, card, event) ){
		card_instance_t *instance = get_card_instance(player, card);
		int owner = instance->targets[0].player;
		int pos = find_in_graveyard_by_source(owner, instance->targets[0].card, instance->targets[1].card);
		if( pos >= 0 ){
			from_grave_to_hand(owner, pos, TUTOR_HAND);
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

static int hou_god(int player, int card, event_t event){
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		// The death trigger runs on an effect. Track the original card through graveyard shifts.
		card_instance_t *trigger = get_card_instance(player, card);
		int owner, pos;
		if( find_in_owners_graveyard(trigger->parent_controller, trigger->parent_card, &owner, &pos) ){
			int legacy = create_legacy_effect(player, card, &hou_god_legacy);
			if( legacy >= 0 ){
				card_instance_t *effect = get_card_instance(player, legacy);
				effect->targets[0].player = owner;
				effect->targets[0].card = graveyard_source[owner][pos];
				effect->targets[1].card = pos;
			}
		}
	}
	return 0;
}

static int hou_finality_effect(int player, int card, event_t event){

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP ){
		if(  affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_LAND) ){
			card_instance_t *this= get_card_instance(affected_card_controller, affected_card);
			this->untap_status &= ~3;
		}
	}
	if( event == EVENT_END_OF_UNTAP_STEP && affected_card_controller == player ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[1].card--;
		if( instance->targets[1].card < 1 ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

extern int card_is_being_cycled;
static int counter_activated_or_triggered_ability_cycling(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white){
	target_definition_t td1;
	counter_activated_target_definition(player, card, &td1, TYPE_ANY);
	td1.allowed_controller = 1-player;

	target_definition_t td2;
	counter_triggered_target_definition(player, card, &td2, TYPE_ANY);
	td2.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_CAN_ACTIVATE_FROM_HAND ){
		colorless -= (2 * count_cards_by_id(player, CARD_ID_FLUCTUATOR));
		colorless += (2 * count_cards_by_id(player, CARD_ID_SUPPRESSION_FIELD));

		if( colorless < 0 ){
			colorless = 0;
		}
		if( can_counter_activated_ability(player, card, event, &td1) && has_mana_multi(player, colorless, black, blue, green, red, white) ){
			return 99;
		}
		if( can_counter_triggered_ability(player, card, event, &td2) && has_mana_multi(player, colorless, black, blue, green, red, white) ){
			return 99;
		}
		else if( has_mana_multi(player, colorless, black, blue, green, red, white) ){
			return 1;
		}
		return 0;
	}
	if( event == EVENT_ACTIVATE_FROM_HAND ){
		colorless -= (2 * count_cards_by_id(player, CARD_ID_FLUCTUATOR));
		colorless += (2 * count_cards_by_id(player, CARD_ID_SUPPRESSION_FIELD));

		if( colorless < 0 ){
			 colorless = 0;
		}
		if( stack_size >= 1 &&
				would_validate_arbitrary_target(&td1, stack_cards[stack_size - 1].player, stack_cards[stack_size - 1].card) &&
				stack_data[stack_size - 1].generating_event != EVENT_RESOLVE_TRIGGER &&
				cards_data[stack_data[stack_size - 1].internal_card_id].id != 904 &&         // "Draw a card" effect in draw phase
				stack_cards[stack_size-1].player == 1-player
		){
			if( do_dialog(player, player, card, -1, -1, " Counter activated ability\n Pass", 0) == 0 )
			{
				if (stack_size >= 2){  // since this will be on the stack by now too
					instance->targets[0] = stack_cards[stack_size - 2];	// struct copy
					++instance->number_of_targets;
					ai_modifier += 100;
				}
				instance->info_slot = 1;
			}
		}
		else if( stack_size >= 2 &&
				would_validate_arbitrary_target(&td1, stack_cards[stack_size - 2].player, stack_cards[stack_size - 2].card) &&
				(stack_data[stack_size - 2].generating_event == EVENT_ACTIVATE ||
				stack_data[stack_size - 2].generating_event == EVENT_RESOLVE_ACTIVATION) &&
				stack_cards[stack_size-2].player == 1-player
		){
			if( do_dialog(player, player, card, -1, -1, " Counter activated ability\n Pass", 0) == 0 )
			{
				if (stack_size >= 2){  // since this will be on the stack by now too
					instance->targets[0] = stack_cards[stack_size - 2];	// struct copy
					++instance->number_of_targets;
					ai_modifier += 100;
				}
				instance->info_slot = 1;
			}
		}
		else if( stack_size >= 2
					&& would_validate_arbitrary_target(&td2, player, card)
					&& stack_data[stack_size - 2].generating_event == EVENT_RESOLVE_TRIGGER
					&& (stack_cards[stack_size - 2].player == 1-player)
		){
			if( do_dialog(player, player, card, -1, -1, " Counter triggered ability\n Pass", 0) == 0 )
			{
				if (stack_size >= 2){  // since this will be on the stack by now too
					instance->targets[0] = stack_cards[stack_size - 2];	// struct copy
					++instance->number_of_targets;
					ai_modifier += 100;
				}
				instance->info_slot = 2;
			}
		}
		charge_mana_multi(player, colorless, black, blue, green, red, white);
		if( spell_fizzled != 1 ){
			card_is_being_cycled = 1;
			discard_card(player, card);
			card_is_being_cycled = 0;
			return 2;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		if( instance->info_slot == 1){
			resolve_counter_activated_ability(player, card, NULL, 0);
		}
		if( instance->info_slot == 2){
			resolve_counter_triggered_ability(player, card, NULL, 0);
		}
		draw_a_card(player);
	}
	return 0;
}

static int afflict(int player, int card, event_t event, int amount){

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && !is_unblocked(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		lose_life(1-current_turn, amount);
	}
	return 0;
}

// Cards

/* Act of Heroism	|1|W
 * Instant
 * Untap target creature. It gets +2/+2 until end of turn and can block an additional creature this turn. */

int card_adorned_pouncer(int player, int card, event_t event){
	/* Adorned Pouncer	|1|W
	 * Creature - Cat 1/1
	 * Double strike
	 * Eternalize |3|W|W */

	return eternalize(player, card, event, CARD_ID_ADORNED_POUNCER, MANACOST_XW(3, 2));
}

int card_angel_of_condemnation(int player, int card, event_t event){
	/* Angel of Condemnation	|2|W|W
	 * Creature - Angel 3/3
	 * Flying, vigilance
	 * |2|W, |T: Exile another target creature. Return that card to the battlefield under its owner's control at the beginning of the next end step.
	 * |2|W, |T, Exert ~: Exile another target creature until ~ leaves the battlefield. */

	vigilance(player, card, event);
	return_from_oblivion(player, card, event);

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
//	td.special = TARGET_SPECIAL_NOT_ME;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_NOT_ME_AS_TARGET, MANACOST_XW(2,1), 0, &td, "TARGET_ANOTHER_CREATURE");
	}

	enum{
		CHOICE_BLINK = 1,
		CHOICE_OBLIVIATE,
	};

	if( event == EVENT_ACTIVATE ){

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM,
							"Blink a creature", 		1, 	5,
							"Obliviate a creature", 	1, 	5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_BLINK ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_NOT_ME_AS_TARGET, MANACOST_XW(2,1), 0, &td, "TARGET_ANOTHER_CREATURE");
		}
		if( choice == CHOICE_OBLIVIATE ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_NOT_ME_AS_TARGET, MANACOST_XW(2,1), 0, &td, "TARGET_ANOTHER_CREATURE");
			does_not_untap_effect(player, card, player, card, 0, 1);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION){
		int choice = instance->info_slot;

		if( choice == CHOICE_BLINK && valid_target(&td) ){
			remove_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
		}
		if( choice == CHOICE_OBLIVIATE && valid_target(&td) ){
			obliviation(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

/* Angel of the God-Pharaoh	|4|W|W
 * Creature - Angel 4/4
 * Flying
 * Cycling |2 */

/* Aven of Enduring Hope	|4|W	=>portal_1_2_3k.c:card_angel_of_mercy 0x20056e2
 * Creature - Bird Cleric 3/3
 * Flying
 * When ~ enters the battlefield, you gain 3 life. */

int card_crested_sunmare(int player, int card, event_t event){
	/* Crested Sunmare	|3|W|W
	 * Creature - Horse 5/5
	 * Other Horses you control have indestructible.
	 * At the beginning of each end step, if you gained life this turn, create a 5/5 |Swhite Horse creature token. */

	boost_subtype(player, card, event, SUBTYPE_HORSE, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE, BCT_CONTROLLER_ONLY);

	if( eot_trigger(player, card, event) && get_trap_condition(player, TRAP_LIFE_GAINED) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_HORSE, &token);
		token.pow = token.tou = 5;
		token.color_forced = COLOR_TEST_WHITE;
		generate_token(&token);
	}

	return 0;
}

/* Dauntless Aven	|2|W
 * Creature - Bird Warrior 2/1
 * Flying
 * Whenever ~ attacks, untap target creature you control. */

/* Desert's Hold	|2|W
 * Enchantment - Aura
 * Enchant creature
 * When ~ enters the battlefield, if you control a Desert or there is a Desert card in your graveyard, you gain 3 life.
 * Enchanted creature can't attack or block, and its activated abilities can't be activated. */

/* Disposal Mummy	|2|W
 * Creature - Zombie Jackal 2/3
 * When ~ enters the battlefield, exile target card from an opponent's graveyard. */

int card_djeru_with_eyes_wide_open(int player, int card, event_t event){
	/* Djeru, With Eyes Open	|3|W|W
	 * Legendary Creature - Human Warrior 4/3
	 * Vigilance
	 * When ~ enters the battlefield, you may search your library for a planeswalker card, reveal it, put it into your hand, then shuffle your library.
	 * If a source would deal damage to a planeswalker you control, prevent 1 of that damage. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a Planeswalker card.");
		test.subtype = SUBTYPE_PLANESWALKER;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
	}

	card_instance_t* damage = damage_being_prevented(event);
	if (damage && damage->damage_target_player == player && damage_is_to_planeswalker(damage)){
		damage->info_slot--;
	}

	return 0;
}

/* Djeru's Renunciation	|1|W
 * Instant
 * Tap up to two target creatures.
 * Cycling |W */

/* Dutiful Servants	|3|W	0x401000
 * Creature - Zombie 2/5 */

/* Gideon's Defeat	|W
 * Instant
 * Exile target |Swhite creature that's attacking or blocking. If it was a Gideon planeswalker, you gain 5 life. */

/* God-Pharaoh's Faithful	|W
 * Creature - Human Wizard 0/4
 * Whenever you cast a |Sblue, |Sblack, or |Sred spell, you gain 1 life. */

int card_hour_of_revelation(int player, int card, event_t event){
	/* Hour of Revelation	|3|W|W|W
	 * Sorcery
	 * This spell costs |3 less to cast if there are ten or more nonland permanents on the battlefield.
	 * Destroy all nonland permanents. */

	if (event == EVENT_MODIFY_COST )
		if( count_subtype(ANYBODY, TYPE_PERMANENT, -1) - count_subtype(ANYBODY, TYPE_LAND, -1) >= 10 )
			COST_COLORLESS -= 3;

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = 1;
		new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* Mummy Paramount	|1|W
 * Creature - Zombie 2/2
 * Whenever another Zombie enters the battlefield under your control, ~ gets +1/+1 until end of turn. */

/* Oketra's Avenger	|1|W
 * Creature - Human Warrior 3/1
 * You may exert ~ as it attacks. When you do, prevent all combat damage that would be dealt to it this turn. */

int card_oketras_last_mercy(int player, int card, event_t event){
	/* Oketra's Last Mercy	|1|W|W
	 * Sorcery
	 * Your life total becomes equal to your starting life total. Lands you control don't untap during your next untap step. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	if( event == EVENT_RESOLVE_SPELL ){
		set_life_total(player, get_starting_life_total(player));
		int legacy = create_legacy_effect(player, card, &hou_finality_effect);
		get_card_instance(player, legacy)->targets[1].card = 1;

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_overwhelming_splendor(int player, int card, event_t event)
{
  /* Overwhelming Splendor	|6|W|W
   * Enchantment - Aura Curse
   * Enchant player
   * Creatures enchanted player controls lose all abilities and have base power and toughness 1/1.
   * Enchanted player can't activate abilities that aren't mana abilities or loyalty abilities. */

  card_instance_t *instance;
  int result;

  instance = get_card_instance(player, card);
  result = instance->targets[0].player;
  if ((uint32_t)(event - EVENT_POWER) < 3)
  {
    if (affected_card_controller == result)
    {
      instance = in_play(player, card);
      if (instance != NULL)
      {
        instance = in_play(affected_card_controller, affected_card);
        if (instance != NULL)
        {
          result = is_what(affected_card_controller, affected_card, 0x47);
          if (result != 0)
          {
            remove_abilities(affected_card_controller, affected_card, event, AL_NM_NL_ACT);
          }
          result = is_what(affected_card_controller, affected_card, 2);
          if (result != 0)
          {
            if ((uint32_t)(event - EVENT_POWER) < 2)
            {
              set_base_pt(1);
            }
            else
            {

              event_result = event_result & 0x1f000000;
              humiliate(player, card, affected_card_controller, affected_card, 1);
              instance = get_card_instance(affected_card_controller, affected_card);
              instance->state = instance->state & 0xffffdfff;
            }
            return curse(player, card, event);
          }
        }
      }
      return 0;
    }
  }
  else if ((((event == EVENT_STATIC_EFFECTS) && (card == affected_card)) &&
            (affected_card_controller == player)) &&
           (-1 < result))
  {
    player_bits[result] =
        player_bits[result] | 0x3000000;
  }
  return curse(player, card, event);
}

// Sandblast => reprint from FRF

/* Saving Grace	|1|W
 * Enchantment - Aura
 * Flash
 * Enchant creature you control
 * When ~ enters the battlefield, all damage that would be dealt this turn to you and permanents you control is dealt to enchanted creature instead.
 * Enchanted creature gets +0/+3. */

/* Solemnity	|2|W --Vanilla +changes in counters.c
 * Enchantment
 * Players can't get counters.
 * Counters can't be put on artifacts, creatures, enchantments, or lands. */

/* Solitary Camel	|2|W
 * Creature - Camel 3/2
 * ~ has lifelink as long as you control a Desert or there is a Desert card in your graveyard. */

int card_steadfast_sentinel(int player, int card, event_t event){
	/* Steadfast Sentinel	|3|W
	 * Creature - Human Cleric 2/3
	 * Vigilance
	 * Eternalize |4|W|W */

	vigilance(player, card, event);
	return eternalize(player, card, event, CARD_ID_STEADFAST_SENTINEL, MANACOST_XW(4, 2));
}

/* Steward of Solidarity	|1|W
 * Creature - Human Warrior 2/2
 * |T, Exert ~: Create a 1/1 |Swhite Warrior creature token with vigilance. */

/* Sunscourge Champion	|2|W
 * Creature - Human Wizard 2/3
 * When ~ enters the battlefield, you gain life equal to its power.
 * Eternalize-|2|W|W, Discard a card. */

/* Unconventional Tactics	|2|W
 * Sorcery
 * Target creature gets +3/+3 and gains flying until end of turn.
 * Whenever a Zombie enters the battlefield under your control, you may pay |W. If you do, return ~ from your graveyard to your hand. */

/* Vizier of the True	|3|W
 * Creature - Human Cleric 3/2
 * You may exert ~ as it attacks.
 * Whenever you exert a creature, tap target creature an opponent controls. */

/* Aerial Guide	|2|U
 * Creature - Drake 2/2
 * Flying
 * Whenever ~ attacks, another target attacking creature gains flying until end of turn. */

/* Aven Reedstalker	|3|U	=>time_spiral.c:card_ashcoat_bear 0x200cb63
 * Creature - Bird Warrior 2/3
 * Flash
 * Flying */

int card_champion_of_wits(int player, int card, event_t event){
	/* Champion of Wits	|2|U
	 * Creature - Naga Wizard 2/1
	 * When ~ enters the battlefield, you may draw cards equal to its power. If you do, discard two cards.
	 * Eternalize |5|U|U */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( do_dialog(player, player, card, -1, -1, " Draw & Discard\n Pass", 0) == 0 ){
			draw_cards(player, get_power(player, card));
			new_multidiscard(player, 2, 0, player);
		}
	}

	return eternalize(player, card, event, CARD_ID_CHAMPION_OF_WITS, MANACOST_XU(5, 2));
}

int card_countervailing_winds(int player, int card, event_t event){
	/* Countervailing Winds	|2|U
	 * Instant
	 * Counter target spell unless its controller pays |1 for each card in your graveyard.
	 * Cycling |2 */

   if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND || event == EVENT_RESOLVE_ACTIVATION_FROM_HAND ){
		return cycling(player, card, event, MANACOST_X(2));
	}

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		if( IS_AI(player) ){
			if( count_graveyard(player) >= has_mana(1-player, COLOR_ANY, count_graveyard(player)) ){
				ai_modifier += 50;
			}
		}
		return counterspell(player, card, event, NULL, 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, count_graveyard(player));
		kill_card(player, card, KILL_DESTROY);
	}

   return 0;
 }

int card_cunning_survivor(int player, int card, event_t event){
	/* Cunning Survivor	|1|U
	 * Creature - Human Warrior 1/3
	 * Whenever you cycle or discard a card, ~ gets +1/+0 until end of turn and can't be blocked this turn. */

    if( ! is_humiliated(player, card, AL_TRIG) && discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		pump_ability_until_eot(player, card, player, card, 1, 0, 0, SP_KEYWORD_UNBLOCKABLE);
	}
	return 0;
}

/* Eternal of Harsh Truths	|2|U
 * Creature - Zombie Cleric 1/3
 * Afflict 2
 * Whenever ~ attacks and isn't blocked, draw a card. */

/* Fraying Sanity	|2|U
 * Enchantment - Aura Curse
 * Enchant player
 * At the beginning of each end step, enchanted player puts the top X cards of their library into their graveyard, where X is the number of cards put into that graveyard from anywhere this turn. */

int card_hour_of_eternity(int player, int card, event_t event){
	/* Hour of Eternity	|X|X|U|U|U
	 * Sorcery
	 * Exile X target creature cards from your graveyard. For each card exiled this way, create a token that's a copy of that card, except it's a 4/4 |Sblack Zombie. */

	card_instance_t* instance = get_card_instance(player, card);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to exile.");

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	else if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			instance->info_slot = 0;
			if( player == HUMAN ){
				max_x_value = (count_graveyard_by_type(player, TYPE_CREATURE))*2;
				int result = charge_mana_for_double_x(player, COLOR_ANY);
				set_x_for_x_spells(player, card, event, result/2);
			}
			else{
				int mana_to_charge = (count_graveyard_by_type(player, TYPE_CREATURE))*2;
				while( ! has_mana(player, COLOR_ANY, mana_to_charge) ){
						mana_to_charge -= 2;
				}
				if( mana_to_charge == 0 ){
					ai_modifier-=50;
				}
				charge_mana(player, COLOR_ANY, mana_to_charge);
				if( spell_fizzled != 1 ){
					set_x_for_x_spells(player, card, event, mana_to_charge);
				}
			}
		}
		int max_targets = MIN((instance->info_slot), count_graveyard_by_type(player, TYPE_CREATURE));
		instance->targets[0].player = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &test, max_targets, &instance->targets[1]);// uses get_grave and not graveyard_source, so will fail if something removes a card below one of the targets between cast & resolution. Requires a new select_multiple_cards_from_graveyard function using source (and therefore a new turn_card_in_grave_face_up/down) to avoid this error
		if( instance->targets[0].player < 0 ){
			cancel = 1;
		}
	}

	else if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for (i=1; i<(instance->targets[0].player+1) ; i++){
			int selected = validate_target_from_grave(player, card, player, i);
			if( selected == -1 ){
				cancel = 1;
				return 0;
			}

			const int *grave = get_grave(player);
			int cid = cards_data[grave[selected]].id;
			token_generation_t token;
			default_token_definition(player, card, cid, &token);
			token.action = TOKEN_ACTION_ADD_SUBTYPE;
			token.pow = 4;
			token.tou = 4;
			token.action_argument = SUBTYPE_ZOMBIE;
			token.color_forced = COLOR_TEST_BLACK;
			generate_token(&token);
		}
		for (i=1; i<(instance->targets[0].player+1) ; i++){
			int selected = validate_target_from_grave(player, card, player, i);
			rfg_card_from_grave(player, selected);
		}
	kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* Imaginary Threats	|2|U|U
 * Instant
 * Creatures target opponent controls attack this turn if able. During that player's next untap step, creatures they control don't untap.
 * Cycling |2 */

/* Jace's Defeat	|1|U
 * Instant
 * Counter target |Sblue spell. If it was a Jace planeswalker spell, scry 2. */

int card_kefnets_last_word(int player, int card, event_t event)
{
  /* Kefnet's Last Word	|2|U|U
   * Sorcery
   * Gain control of target artifact, creature, or enchantment. Lands you control don't untap during your next untap step. */

  int result;
  card_instance_t *instance;
  target_definition_t td;
  if (!IS_GS_EVENT(player, card, event))
  {
    return 0;
  }
  default_target_definition(player, card, &td, 0x47);
  td.illegal_type = TYPE_LAND | TARGET_TYPE_PLANESWALKER;
  if (event == EVENT_RESOLVE_SPELL)
  {
    result = valid_target(&td);
    if (result != 0)
    {
      instance = get_card_instance(player, card);
      result = instance->targets[0].card;
      instance = get_card_instance(player, card);
      gain_control_permanently(player, instance->targets[0].player, result);
      result = create_legacy_effect(player, card, hou_finality_effect);
      instance = get_card_instance(player, result);
      instance->targets[1].card = 1;
    }
    kill_card(player, card, KILL_DESTROY);
  }
  return generic_spell(player, card, event, 0x81, &td,
                         "Select target artifact, creature, or enchantment", 1, NULL);
}

int card_nimble_obstructionist(int player, int card, event_t event){
	/* Nimble Obstructionist	|2|U
	 * Creature - Bird Wizard 3/1
	 * Flash
	 * Flying
	 * Cycling |2|U
	 * When you cycle ~, counter target activated or triggered ability you don't control. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND || event == EVENT_RESOLVE_ACTIVATION_FROM_HAND )
		return counter_activated_or_triggered_ability_cycling(player, card, event, MANACOST_XU(2,1));

	return flash(player, card, event);
}

int card_ominous_sphinx(int player, int card, event_t event){
	/* Ominous Sphinx	|3|U|U
	 * Creature - Sphinx 4/4
	 * Flying
	 * Whenever you cycle or discard a card, target creature an opponent controls gets -2/-0 until end of turn. */

     if( ! is_humiliated(player, card, AL_TRIG) && discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		 target_definition_t td;
	     default_target_definition(player, card, &td, TYPE_CREATURE);
	     td.allowed_controller = 1-player;
	     td.allow_cancel = 0;

	     card_instance_t* instance = get_card_instance(player, card);
	     instance->number_of_targets = 0;
	     if (can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS"))
		     pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, -2, 0);
	}
	return 0;
}

int card_proven_combatant(int player, int card, event_t event){
	/* Proven Combatant	|U
	 * Creature - Human Warrior 1/1
	 * Eternalize |4|U|U */

	return eternalize(player, card, event, CARD_ID_PROVEN_COMBATANT, MANACOST_XU(4, 2));
}

/* Riddleform	|1|U
 * Enchantment
 * Whenever you cast a noncreature spell, you may have ~ become a 3/3 Sphinx creature with flying in addition to its other types until end of turn.
 * |2|U: Scry 1. */

/* Seer of the Last Tomorrow	|2|U
 * Creature - Naga Cleric 1/4
 * |U, |T, Discard a card: Target player puts the top three cards of their library into their graveyard. */

/* Sinuous Striker	|2|U
 * Creature - Naga Warrior 2/2
 * |U: ~ gets +1/-1 until end of turn.
 * Eternalize-|3|U|U, Discard a card. */

int card_spellweaver_eternal(int player, int card, event_t event){
	/* Spellweaver Eternal	|1|U
	 * Creature - Zombie Naga Wizard 2/1
	 * Prowess
	 * Afflict 2 */

	prowess(player, card, event);
	return afflict(player, card, event, 2);
}

// Strategic Planning => reprint from P3K

int card_striped_riverwinder(int player, int card, event_t event){
	/* Striped Riverwinder	|6|U
	 * Creature - Serpent 5/5
	 * Hexproof
	 * Cycling |U */

  hexproof(player, card, event);
  return cycling(player, card, event, MANACOST_U(1));
}

int card_supreme_will(int player, int card, event_t event){
	/* Supreme Will	|2|U
	 * Instant
	 * Choose one -
	 * * Counter target spell unless its controller pays |3.
	 * * Look at the top four cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order. */

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_COUNTER = 1,
		CHOICE_ANTICIPATE,
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL) )
			return 99;
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int ab = generic_spell(player, card, EVENT_CAN_CAST, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Counter a spell", ab, 25,
								"Reveal top four, choose one", 1, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( instance->info_slot == CHOICE_COUNTER )
			return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
		if( instance->info_slot == CHOICE_ANTICIPATE ){
			ai_modifier += 24;
			return basic_spell(player, card, event);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_COUNTER )
			counterspell_resolve_unless_pay_x(player, card, NULL, 0, 3);
		if( instance->info_slot == CHOICE_ANTICIPATE )
				reveal_top_cards_of_library_and_choose_type(player, card, player, 4, 1, TUTOR_HAND,0, TUTOR_BOTTOM_OF_DECK,0, TYPE_ANY);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_swarm_intelligence(int player, int card, event_t event){
	/* Swarm Intelligence	|6|U
	 * Enchantment
	 * Whenever you cast an instant or sorcery spell, you may copy that spell. You may choose new targets for the copy. */
	sp_ability_trigger(player, event, RESOLVE_TRIGGER_AI(player), TYPE_SPELL, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
	}

	return global_enchantment(player, card, event);
}

int card_tragic_lesson(int player, int card, event_t event){
	/* Tragic Lesson	|2|U
	 * Instant
	 * Draw two cards. Then discard a card unless you return a land you control to its owner's hand. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	//	test_definition_t test;
	//	default_test_definition(&test, TYPE_LAND);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;
	td.allow_cancel = 0;
	td.illegal_abilities = 0;

	// int am1 = (((check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test) > 5) && hand_count[player] < 7) || (! check_hand_for_type(player, card, TYPE_LAND) && (land_can_be_played &= ~LCBP_LAND_HAS_BEEN_PLAYED)) ) ? 8 : 3;
	// int am2 =  hand_count[player] > 7 ? 9 : 1;

	if( event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 2);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
							"Discard a card", 	1, 5,
							"Bounce a land", 		can_target(&td), 5);
		if( choice == 1){
			discard(player, 0, player);
		}
		else{
			card_instance_t *instance = get_card_instance(player, card);
			if( spell_fizzled != 1 && new_pick_target(&td, "Select a land you control to return to its owner's hand.", 0, 1 | GS_LITERAL_PROMPT) ){
				bounce_permanent(player, instance->targets[0].card);
				//instance->number_of_targets = 0;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_unesh_criosphinx_sovereign(int player, int card, event_t event){
	/* Unesh, Criosphinx Sovereign	|4|U|U
	 * Legendary Creature - Sphinx 4/4
	 * Flying
	 * Sphinx spells you cast cost |2 less to cast.
	 * Whenever ~ or another Sphinx enters the battlefield under your control, reveal the top four cards of your library. An opponent separates those cards into two piles.
	   Put one pile into your hand and the other into your graveyard. */

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( has_subtype(affected_card_controller, affected_card, SUBTYPE_SPHINX ) )
			COST_COLORLESS-=2;
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! is_humiliated(player, card, AL_TRIG) && trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_SPHINX;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		effect_fof(player, player, 4, TUTOR_GRAVE);
	}
	return 0;
}

/* Unquenchable Thirst	|1|U
 * Enchantment - Aura
 * Enchant creature
 * When ~ enters the battlefield, if you control a Desert or there is a Desert card in your graveyard, tap enchanted creature.
 * Enchanted creature doesn't untap during its controller's untap step. */

// Unsummon => reprint from LEA

/* Vizier of the Anointed	|3|U
 * Creature - Human Cleric 2/4
 * When ~ enters the battlefield, you may search your library for a creature card with eternalize or embalm, put that card into your graveyard, then shuffle your library.
 * Whenever you activate an eternalize or embalm ability, draw a card. */

int card_accursed_horde(int player, int card, event_t event){
	/* Accursed Horde	|3|B
	 * Creature - Zombie 3/3
	 * |1|B: Target attacking Zombie gains indestructible until end of turn. */
	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_ZOMBIE;
	td.required_state = TARGET_STATE_ATTACKING;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XB(1,1), 0, &td, "Select target attacking Zombie");
}

/* Ammit Eternal	|2|B
 * Creature - Zombie Crocodile Demon 5/5
 * Afflict 3
 * Whenever an opponent casts a spell, put a -1/-1 counter on ~.
 * Whenever ~ deals combat damage to a player, remove all -1/-1 counters from it. */

/* Apocalypse Demon	|4|B|B
 * Creature - Demon 100/100
 * Flying
 * ~'s power and toughness are each equal to the number of cards in your graveyard.
 * At the beginning of your upkeep, tap ~ unless you sacrifice another creature. */

/* Banewhip Punisher	|2|B
 * Creature - Human Warrior 2/2
 * When ~ enters the battlefield, you may put a -1/-1 counter on target creature.
 * |B, Sacrifice ~: Destroy target creature that has a -1/-1 counter on it. */

int card_bontus_last_reckoning(int player, int card, event_t event){
	/* Bontu's Last Reckoning	|1|B|B
	 * Sorcery
	 * Destroy all creatures. Lands you control don't untap during your next untap step. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL){
		int legacy = create_legacy_effect(player, card, &hou_finality_effect);
		get_card_instance(player, legacy)->targets[1].card = 1;

		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		new_manipulate_all(player, card, 2, &test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* Carrion Screecher	|3|B	0x401000
 * Creature - Zombie Bird 3/1
 * Flying */

int card_doomfall(int player, int card, event_t event){
	/* Doomfall	|2|B
	 * Sorcery
	 * Choose one -
	 * * Target opponent exiles a creature they control.
	 * * Target opponent reveals their hand. You choose a nonland card from it. Exile that card. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_CREATURE = 1,
		CHOICE_CARD,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
	}

	if(	event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Opponent exiles a creature they control", opponent_is_valid_target(player, card), 5,
								"Choose and exile a card from opponent's hand", opponent_is_valid_target(player, card), 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_CREATURE && opponent_is_valid_target(player, card) ){
			//instance->number_of_targets == 0;
			target_definition_t td1;
			base_target_definition(player, card, &td1, TYPE_CREATURE);
			td1.who_chooses = td1.allowed_controller = td1.preferred_controller = 1-player;
			td1.allow_cancel = 0;
			new_pick_target(&td1, "Select a creature you control to exile.", 0, GS_LITERAL_PROMPT);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		if( choice == CHOICE_CARD && opponent_is_valid_target(player, card) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			this_test.type = TYPE_LAND;
			this_test.type_flag = DOESNT_MATCH;

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			this_definition.effect = EC_RFG;
			new_effect_coercion(&this_definition, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dreamstealer(int player, int card, event_t event){
	/* Dreamstealer	|2|B
	 * Creature - Human Wizard 1/2
	 * Menace
	 * Whenever ~ deals combat damage to a player, that player discards that many cards.
	 * Eternalize |4|B|B */

	menace(player, card, event);

	if (damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE |
							DDBM_REPORT_DAMAGE_DEALT) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		int damages[2] = { BYTE0(instance->targets[16].player), BYTE1(instance->targets[16].player) };
		instance->targets[1].player = instance->targets[16].player = 0;
		APNAP(p,{
					if( times_damaged[p] ){
		                new_multidiscard(p, damages[p], 0, player);
					}
		         }
	    );
	}

	return eternalize(player, card, event, CARD_ID_DREAMSTEALER, MANACOST_XB(4, 2));
}

int card_grisly_survivor(int player, int card, event_t event){
	/* Grisly Survivor	|2|B
	 * Creature - Minotaur Warrior 2/3
	 * Whenever you cycle or discard a card, ~ gets +2/+0 until end of turn. */

     if( ! is_humiliated(player, card, AL_TRIG) && discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		 pump_until_eot_merge_previous(player, card, player, card, 2, 0);
	}
	return 0;
}

int card_hour_of_glory(int player, int card, event_t event){
	/* Hour of Glory	|3|B
	 * Instant
	 * Exile target creature. If that creature was a God, its controller reveals their hand and exiles all cards from it with the same name as that creature. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( has_subtype(instance->targets[0].player, instance->targets[0].card, SUBTYPE_GOD) && hand_count[instance->targets[0].player] > 0){
				int god = get_card_name(instance->targets[0].player, instance->targets[0].card);
				if( god > -1 ){
					test_definition_t this_test;
					default_test_definition(&this_test, TYPE_ANY);
					this_test.id = god;

					ec_definition_t this_definition;
					default_ec_definition(instance->targets[0].player, instance->targets[0].player, &this_definition);
					this_definition.effect = EC_RFG | EC_ALL_WHICH_MATCH_CRITERIA;
					new_effect_coercion(&this_definition, &this_test);
				}
			}
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_khenra_eternal(int player, int card, event_t event){
	/* Khenra Eternal	|1|B
	 * Creature - Zombie Jackal Warrior 2/2
	 * Afflict 1 */

	return afflict(player, card, event, 1);
}

/* Lethal Sting	|2|B
 * Sorcery
 * As an additional cost to cast this spell, put a -1/-1 counter on a creature you control.
 * Destroy target creature. */

/* Liliana's Defeat	|B
 * Sorcery
 * Destroy target |Sblack creature or |Sblack planeswalker. If that permanent was a Liliana planeswalker, her controller loses 3 life. */

int card_lurching_rotbeast(int player, int card, event_t event){
	/* Lurching Rotbeast	|3|B
	 * Creature - Zombie Beast 4/2
	 * Cycling |B */

  if (IS_ACTIVATING_FROM_HAND(event))
      return cycling(player, card, event, MANACOST_B(1));

 return 0;
}

/* Marauding Boneslasher	|2|B
 * Creature - Zombie Minotaur 3/3
 * ~ can't block unless you control another Zombie. */

/* Merciless Eternal	|2|B
 * Creature - Zombie Cleric 2/2
 * Afflict 2
 * |2|B, Discard a card: ~ gets +2/+2 until end of turn. */

/* Moaning Wall	|2|B
 * Creature - Zombie Wall 0/5
 * Defender
 * Cycling |2 */

int card_razaketh_the_foulblooded(int player, int card, event_t event){
	/* Razaketh, the Foulblooded	|5|B|B|B
	 * Legendary Creature - Demon 8/8
	 * Flying, trample
	 * Pay 2 life, Sacrifice another creature: Search your library for a card and put that card into your hand. Then shuffle your library. */

	check_legend_rule(player, card, event);

	if( !IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET, MANACOST0, 2, NULL, NULL);
}

int card_razakeths_rite(int player, int card, event_t event){
	/* Razaketh's Rite	|3|B|B
	 * Sorcery
	 * Search your library for a card and put that card into your hand. Then shuffle your library.
	 * Cycling |B */
	if( IS_GS_EVENT(player, card, event) )
		return card_demonic_tutor(player, card, event);

	return cycling(player, card, event, MANACOST_B(1));
}

/* Ruin Rat	|1|B
 * Creature - Rat 1/1
 * Deathtouch
 * When ~ dies, exile target card from an opponent's graveyard. */

/* Scrounger of Souls	|4|B	=>m10.c:card_child_of_night 0x200415c
 * Creature - Horror 3/4
 * Lifelink */

int card_torment_of_hailfire(int player, int card, event_t event){
	/* Torment of Hailfire	|X|B|B
	 * Sorcery
	 * Repeat the following process X times. Each opponent loses 3 life unless that player sacrifices a nonland permanent or discards a card. */
	if(! IS_GS_EVENT(player, card, event) )
		return 0;
	if( event == EVENT_RESOLVE_SPELL){
		int i;
		for( i=0; i<get_card_instance(player, card)->info_slot; i++){
			int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_WHO_CHOOSES(1-player), DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
				"Lose 3 life"					,1													, life[1-player] > 6 ? 5 : 1,
				"Sacrifice a nonland permanent"	, can_sacrifice(player, 1-player, 1, TYPE_ANY, 0)	, 4,
				"Discard a card"				, hand_count[1-player] > 0							, 6);
			if( choice == 2)
				impose_sacrifice(player, card, 1-player, 1, TYPE_PERMANENT, 0,0,0,0,0,0,0, -1, 0);
			if( choice == 3)
				discard(1-player, 0, player);
			else
				lose_life(1-player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

/* Torment of Scarabs	|3|B
 * Enchantment - Aura Curse
 * Enchant player
 * At the beginning of enchanted player's upkeep, that player loses 3 life unless they sacrifice a nonland permanent or discard a card. */

/* Torment of Venom	|2|B|B
 * Instant
 * Put three -1/-1 counters on target creature. Its controller loses 3 life unless they sacrifice another nonland permanent or discards a card. */

/* Vile Manifestation	|1|B
 * Creature - Horror 0/4
 * ~ gets +1/+0 for each card with cycling in your graveyard.
 * Cycling |2 */

/* Without Weakness	|1|B
 * Instant
 * Target creature you control gains indestructible until end of turn.
 * Cycling |2 */

/* Wretched Camel	|1|B
 * Creature - Zombie Camel 2/1
 * When ~ dies, if you control a Desert or there is a Desert card in your graveyard, target player discards a card. */

int card_abrade(int player, int card, event_t event){
	/* Abrade	|1|R
	 * Instant
	 * Choose one -
	 * * ~ deals 3 damage to target creature.
	 * * Destroy target artifact. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_DAMAGE = 1,
		CHOICE_ARTIFACT,
	};

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL) )
			return 1;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "TARGET_ARTIFACT", 1, NULL);
	}

	if(	event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Damage target creature", can_target(&td1), 5,
								"Destroy target artifact", can_target(&td2), 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_DAMAGE )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
			if( choice == CHOICE_ARTIFACT )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td2, "TARGET_ARTIFACT", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DAMAGE && valid_target(&td1) )
			damage_target0(player, card, 3);
		if( choice == CHOICE_ARTIFACT && valid_target(&td2) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

/* Blur of Blades	|1|R
 * Instant
 * Put a -1/-1 counter on target creature. ~ deals 2 damage to that creature's controller. */

/* Burning-Fist Minotaur	|1|R
 * Creature - Minotaur Wizard 2/1
 * First strike
 * |1|R, Discard a card: ~ gets +2/+0 until end of turn. */

/* Chandra's Defeat	|R
 * Instant
 * ~ deals 5 damage to target |Sred creature or |Sred planeswalker. If that permanent is a Chandra planeswalker, you may discard a card. If you do, draw a card. */

/* Chaos Maw	|5|R|R
 * Creature - Hellion 6/6
 * When ~ enters the battlefield, it deals 3 damage to each other creature. */

int card_crash_through(int player, int card, event_t event){
	/* Crash Through	|R
	 * Sorcery
	 * Creatures you control gain trample until end of turn.
	 * Draw a card. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		int c;
		for (c = 0; c < active_cards_count[player]; ++c){
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) )
				pump_ability_until_eot(player, card, player, c, 0, 0, KEYWORD_TRAMPLE, 0);
		}
		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* Defiant Khenra	|1|R	0x401000
 * Creature - Jackal Warrior 2/2 */

/* Earthshaker Khenra	|1|R
 * Creature - Jackal Warrior 2/1
 * Haste
 * When ~ enters the battlefield, target creature with power less than or equal to ~'s power can't block this turn.
 * Eternalize |4|R|R */

/* Fervent Paincaster	|2|R
 * Creature - Human Wizard 3/1
 * |T: ~ deals 1 damage to target player or planeswalker.
 * |T, Exert ~: It deals 1 damage to target creature. */

/* Firebrand Archer	|1|R (== Kessig Flamebreather from Crimson Vow, but that's not in)
 * Creature - Human Archer 2/1
 * Whenever you cast a noncreature spell, ~ deals 1 damage to each opponent. */

/* Frontline Devastator	|3|R
 * Creature - Zombie Minotaur Warrior 3/3
 * Afflict 2
 * |1|R: ~ gets +1/+0 until end of turn. */

/* Gilded Cerodon	|4|R
 * Creature - Beast 4/4
 * Whenever ~ attacks, if you control a Desert or there is a Desert card in your graveyard, target creature can't block this turn. */

int card_granitic_titan(int player, int card, event_t event){
	/* Granitic Titan	|4|R|R
	 * Creature - Elemental 5/4
	 * Menace
	 * Cycling |2 */

   menace(player, card, event);

   return cycling(player, card, event, MANACOST_X(2));
}

int card_hazorets_undying_fury(int player, int card, event_t event){
	/* Hazoret's Undying Fury	|4|R|R
	 * Sorcery
	 * Shuffle your library, then exile the top four cards. You may cast any number of nonland cards with converted mana cost 5 or less from among them without
	   paying their mana costs. Lands you control don't untap during your next untap step. */
	if( event == EVENT_RESOLVE_SPELL){
		shuffle(player);
		if( deck_ptr[player][0] != -1 ){
			int amount = MIN(4, count_deck(player));
			int *deck = deck_ptr[player];
			if( amount > 0 ){
				show_deck( HUMAN, deck, amount, "Cards exiled by Hazoret's Undying Fury", 0, str_Done );
				int count = amount-1;
				int haz[amount];
				int haz_count = 0;
				while( count > -1 ){
						if( ! is_what(-1, deck[count], TYPE_LAND) && (get_cmc_by_id(cards_data[deck[count]].id) < 6) && can_legally_play_iid(player, deck[count]) ){
							haz[haz_count] = deck[count];
							haz_count++;
						}
						rfg_card_in_deck(player, count);
						count--;
				}
				while( haz_count > 0 ){
						test_definition_t this_test;
						new_default_test_definition(&this_test, TYPE_ANY, "Select a card to play for free");
						int selected = select_card_from_zone(player, player, haz, haz_count, 0, AI_MAX_VALUE, -1, &this_test);
						if( selected != -1 ){
							int csvid = cards_data[haz[selected]].id;
							int k;
							for(k=selected; k<haz_count; k++){
								haz[k] = haz[k+1];
							}
							haz_count--;
							play_card_in_exile_for_free(player, 1-player, csvid);
						}
						else{
							break;
						}
				}
			}
		}

		int legacy = create_legacy_effect(player, card, &hou_finality_effect);
		get_card_instance(player, legacy)->targets[1].card = 1;

		kill_card(player, card, KILL_DESTROY);
	}


	return basic_spell(player, card, event);
}

int card_hour_of_devastation(int player, int card, event_t event){
	/* Hour of Devastation	|3|R|R
	 * Sorcery
	 * All creatures lose indestructible until end of turn. ~ deals 5 damage to each creature and each non-Bolas planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		int i, c;
		for (i = 0; i < 2; i++){
			int p = i == 0 ? current_turn : 1-current_turn;
			for (c = active_cards_count[p] - 1; c >= 0; --c){
				if( is_what(p, c, TYPE_CREATURE) ){
					negate_ability_and_special_ability_until_eot(player, card, p, c, 0, SP_KEYWORD_INDESTRUCTIBLE);
					damage_creature(p, c, 5, player, card);
				}
				if( is_what(p, c, TARGET_TYPE_PLANESWALKER) && ! has_subtype(p, c, SUBTYPE_BOLAS) ){
					damage_creature(p, c, 5, player, card);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_imminent_doom(int player, int card, event_t event){
	/* Imminent Doom	|2|R
	 * Enchantment
	 * ~ enters the battlefield with a doom  on it.
	 * Whenever you cast a spell with converted mana cost equal to the number of doom counters on ~, ~ deals that much damage to any target. Then put a doom counter on ~. */

	enters_the_battlefield_with_counters(player, card, event, COUNTER_DOOM, 1);

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.cmc = count_counters(player, card, COUNTER_DOOM);
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, count_counters(player, card, COUNTER_DOOM));
			get_card_instance(player, card)->number_of_targets = 0;
			add_counters(player, card, player, card, COUNTER_DOOM, 1);
		}
	}

	return global_enchantment(player, card, event);
}

int card_inferno_jet(int player, int card, event_t event){
	/* Inferno Jet	|5|R
	 * Sorcery
	 * ~ deals 6 damage to target opponent or planeswalker.
	 * Cycling |2 */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND || event == EVENT_RESOLVE_ACTIVATION_FROM_HAND ){
		return cycling(player, card, event, MANACOST_X(2));
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	opponent_or_pw_target_definition(player, card, &td);

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			damage_target0(player, card, 6);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_OPPONENT_OR_PLANESWALKER", 1, NULL);
}

/* Khenra Scrapper	|2|R
 * Creature - Jackal Warrior 2/3
 * Menace
 * You may exert ~ as it attacks. When you do, it gets +2/+0 until end of turn. */

// Kindled Fury => reprint from LOR

/* Magmaroth	|3|R
 * Creature - Elemental 5/5
 * At the beginning of your upkeep, put a -1/-1 counter on ~.
 * Whenever you cast a noncreature spell, remove a -1/-1 counter from ~. */

/* Manticore Eternal	|3|R|R
 * Creature - Zombie Manticore 5/4
 * Afflict 3
 * ~ attacks each combat if able. */

int card_neheb_the_eternal(int player, int card, event_t event){
	/* Neheb, the Eternal	|3|R|R
	 * Legendary Creature - Zombie Minotaur Warrior 4/6
	 * Afflict 3
	 * At the beginning of your postcombat main phase, add |R for each 1 life your opponents have lost this turn. */

	check_legend_rule(player, card, event);

	if( beginning_of_phase(player, card, event, player, card, PHASE_MAIN2) ){
		produce_mana(player, COLOR_RED, get_trap_condition(1-player, TRAP_LIFE_LOST));
	}

	return afflict(player, card, event, 3);
}

/* Open Fire	|2|R	=>unlimited.c:card_lightning_bolt 0x200c078
 * Instant
 * ~ deals 3 damage to any target. */

/* Puncturing Blow	|2|R|R
 * Sorcery
 * ~ deals 5 damage to target creature. If that creature would die this turn, exile it instead. */

/* Sand Strangler	|3|R
 * Creature - Beast 3/3
 * When ~ enters the battlefield, if you control a Desert or there is a Desert card in your graveyard, you may have ~ deal 3 damage to target creature. */

/* Thorned Moloch	|2|R
 * Creature - Lizard 2/2
 * Prowess
 * ~ has first strike as long as it's attacking. */

int card_wildfire_eternal(int player, int card, event_t event){
	/* Wildfire Eternal	|3|R
	 * Creature - Zombie Jackal Cleric 1/4
	 * Afflict 4
	 * Whenever ~ attacks and isn't blocked, you may cast an instant or sorcery card from your hand without paying its mana cost. */

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		if( is_unblocked(player, card) ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_INSTANT|TYPE_SORCERY);
			td.zone = TARGET_ZONE_HAND;
			td.illegal_abilities = 0;
			td.allowed_controller = player;
			td.preferred_controller = player;

			card_instance_t* instance = get_card_instance(player, card);
			instance->number_of_targets = 0;

			if (can_target(&td) && pick_next_target_noload(&td, "Select an instant or sorcery card from your hand.")){
				instance->number_of_targets = 0;
				play_card_in_hand_for_free(instance->targets[0].player, instance->targets[0].card);
			}
		}
		else{
			lose_life(1-current_turn, 4);
		}
	}

	return 0;
}

/* Ambuscade	|2|G
 * Instant
 * Target creature you control gets +1/+0 until end of turn. It deals damage equal to its power to target creature an opponent controls. */

/* Beneath the Sands	|2|G
 * Sorcery
 * Search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library.
 * Cycling |2 */

/* Bitterbow Sharpshooters	|4|G	=>unlimited.c:card_serra_angel 0x200c122
 * Creature - Jackal Archer 4/4
 * Vigilance, reach */

/* Devotee of Strength	|2|G
 * Creature - Naga Wizard 3/2
 * |4|G: Target creature gets +2/+2 until end of turn. */

/* Dune Diviner	|2|G
 * Creature - Naga Cleric 2/3
 * |1, Tap an untapped Desert you control: You gain 1 life. */

/* Feral Prowler	|1|G	=>scars_of_mirrodin.c:card_darkslick_drake 0x2004201
 * Creature - Cat 1/3
 * When ~ dies, draw a card. */

/* Frilled Sandwalla	|G	=>torment.c:card_basking_rootwalla 0x2002983
 * Creature - Lizard 1/1
 * |1|G: ~ gets +2/+2 until end of turn. Activate this ability only once each turn. */

/* Gift of Strength	|1|G
 * Instant
 * Target creature gets +3/+3 and gains reach until end of turn. */

/* Harrier Naga	|2|G	0x401000
 * Creature - Naga Warrior 3/3 */

/* Hope Tender	|1|G
 * Creature - Human Druid 2/2
 * |1, |T: Untap target land.
 * |1, |T, Exert ~: Untap two target lands. */

int card_hour_of_promise(int player, int card, event_t event){
	/* Hour of Promise	|4|G
	 * Sorcery
	 * Search your library for up to two land cards, put them onto the battlefield tapped, then shuffle your library.
	   Then if you control three or more Deserts, create two 2/2 |Sblack Zombie creature tokens. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.qty = 2;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);

		if( count_subtype(player, TYPE_LAND, SUBTYPE_DESERT) > 2){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			token.pow = token.tou = 2;
			token.qty = 2;
			generate_token(&token);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* Life Goes On	|G
 * Instant
 * You gain 4 life. If a creature died this turn, you gain 8 life instead. */

int card_majestic_myriarch(int player, int card, event_t event){
	/* Majestic Myriarch	|4|G
	 * Creature - Chimera 100/100
	 * ~'s power and toughness are each equal to twice the number of creatures you control.
	 * At the beginning of each combat, ~ gains flying until end of turn if you control a creature with flying.
	   The same is true for first strike, double strike, deathtouch, haste, hexproof, indestructible, lifelink, menace, reach, trample, and vigilance. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && player != -1){
		set_characteristic_pt(count_subtype(player, TYPE_CREATURE, -1)*2);
	}

	if( event == EVENT_CHANGE_TYPE && current_turn == player && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( player > -1 && card > -1){
		if( beginning_of_phase(player, card, event, ANYBODY, -1, PHASE_DECLARE_ATTACKERS) && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG)){
			int key_pump = 0;
			int key_mask = KEYWORD_FIRST_STRIKE | KEYWORD_FLYING | KEYWORD_DOUBLE_STRIKE | KEYWORD_REACH | KEYWORD_TRAMPLE;
			int s_key_pump = 0;
			int s_key_mask =	SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_HASTE | SP_KEYWORD_HEXPROOF | SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_LIFELINK | SP_KEYWORD_MENACE | SP_KEYWORD_VIGILANCE;

			int c;
			for(c=0; c<active_cards_count[player]; c++){
				if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) ){
					key_pump |= (get_abilities(player, c, EVENT_ABILITIES, -1) & key_mask);
					s_key_pump |= (get_special_abilities(player, c) & s_key_mask);
				}
			}
			pump_ability_until_eot(player, card, player, card, 0, 0, key_pump, s_key_pump);
		}
	}

	return 0;
}

/* Nissa's Defeat	|2|G
 * Sorcery
 * Destroy target |H2Forest, |Sgreen enchantment, or |Sgreen planeswalker. If that permanent was a Nissa planeswalker, draw a card. */

/* Oasis Ritualist	|3|G
 * Creature - Naga Druid 2/4
 * |T: Add one mana of any color.
 * |T, Exert ~: Add two mana of any one color. */

/* Overcome	|3|G|G
 * Sorcery
 * Creatures you control get +2/+2 and gain trample until end of turn. */

/* Pride Sovereign	|2|G
 * Creature - Cat 2/2
 * ~ gets +1/+1 for each other Cat you control.
 * |W, |T, Exert ~: Create two 1/1 |Swhite Cat creature tokens with lifelink. */

/* Quarry Beetle	|4|G
 * Creature - Insect 4/5
 * When ~ enters the battlefield, you may return target land card from your graveyard to the battlefield. */

/* Rampaging Hippo	|4|G|G
 * Creature - Hippo 5/6
 * Trample
 * Cycling |2 */

/* Ramunap Excavator	|2|G	=>fifth_dawn.c:card_crucible_of_worlds 0x2001628
 * Creature - Naga Cleric 2/3
 * You may play land cards from your graveyard. */

/* Ramunap Hydra	|3|G
 * Creature - Snake Hydra 3/3
 * Vigilance, reach, trample
 * ~ gets +1/+1 as long as you control a Desert.
 * ~ gets +1/+1 as long as there is a Desert card in your graveyard. */

/* Resilient Khenra	|1|G
 * Creature - Jackal Wizard 2/2
 * When ~ enters the battlefield, you may have target creature get +X/+X until end of turn, where X is ~'s power.
 * Eternalize |4|G|G */

int card_rhonass_last_stand(int player, int card, event_t event){
	/* Rhonas's Last Stand	|G|G
	 * Sorcery
	 * Create a 5/4 |Sgreen Snake creature token. Lands you control don't untap during your next untap step. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SNAKE, &token);
		token.pow = 5;
		token.tou = 4;
		generate_token(&token);

		int legacy = create_legacy_effect(player, card, &hou_finality_effect);
		get_card_instance(player, legacy)->targets[1].card = 1;

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* Rhonas's Stalwart	|1|G
 * Creature - Human Warrior 2/2
 * You may exert ~ as it attacks. When you do, it gets +1/+1 until end of turn and can't be blocked by creatures with power 2 or less this turn. */

/* Sidewinder Naga	|2|G
 * Creature - Naga Warrior 3/2
 * As long as you control a Desert or there is a Desert card in your graveyard, ~ gets +1/+0 and has trample. */

/* Sifter Wurm	|5|G|G
 * Creature - Wurm 7/7
 * Trample
 * When ~ enters the battlefield, scry 3, then reveal the top card of your library. You gain life equal to that card's converted mana cost. */

/* Tenacious Hunter	|2|G|G
 * Creature - Crocodile 4/4
 * As long as a creature has a -1/-1 counter on it, ~ has vigilance and deathtouch. */

static int test_not_in_array20(int iid, intptr_t arrptr, int player, int card)
{
	int* arr = (int*)arrptr;
	return iid != arr[0] && iid != arr[1] && iid != arr[2] && iid != arr[3] && iid != arr[4] && iid != arr[5] && iid != arr[6] && iid != arr[7] && iid != arr[8] && iid != arr[9]&& iid != arr[10] && iid != arr[11] && iid != arr[12] && iid != arr[13] && iid != arr[14] && iid != arr[15] && iid != arr[16] && iid != arr[17] && iid != arr[18] && iid != arr[19];
}

int card_uncage_the_menagerie(int player, int card, event_t event){
	/* Uncage the Menagerie	|X|G|G
	 * Sorcery
	 * Search your library for up to X creature cards with different names that each have converted mana cost X, reveal them, put them into your hand,
	   then shuffle your library. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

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
		card_instance_t* instance = get_card_instance(player, card);
		if( instance->info_slot > 0){
			int chosen[20];
			memset( chosen, -1, sizeof(chosen) );
			int num_chosen;
			for (num_chosen = 0; num_chosen < instance->info_slot && num_chosen < 20; ++num_chosen){
				test_definition_t test;
				char buffer[100];
				scnprintf(buffer, 100, "Select creature cards with different names that each have CMC %d. Card %d of up to %d", instance->info_slot, (num_chosen+1), instance->info_slot);
				new_default_test_definition(&test, TYPE_CREATURE, buffer);
				test.cmc = instance->info_slot;
				test.value_for_special_selection_function = (intptr_t)chosen;
				test.special_selection_function = test_not_in_array20;
				test.no_shuffle = 1;
				test.qty = 1;
				test.storage = card;
				// New_global_tutor stores the result in targets[], return value indicates whether a valid card has been chosen
				// Chosen card is automatically put into player's hand				
				int pos = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
				if (pos > -1) {
					chosen[num_chosen] = get_card_instance(player, card)->targets[0].card;
				} else {
					break;
				}
			}
		}
		shuffle(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_bloodwater_entity(int player, int card, event_t event){
/* Bloodwater Entity	|1|U|R
 * Creature - Elemental 2/2
 * Flying
 * Prowess
 * When ~ enters the battlefield, you may put target instant or sorcery card from your graveyard on top of your library. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	prowess(player, card, event);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select target instant or sorcery card.");
		if( new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_DECK, 0, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_the_locust_god(int player, int card, event_t event){
	/* The Locust God	|4|U|R
	 * Legendary Creature - God 4/4
	 * Flying
	 * Whenever you draw a card, create a 1/1 |Sblue and |Sred Insect creature token with flying and haste.
	 * |2|U|R: Draw a card, then discard a card.
	 * When ~ dies, return it to its owner's hand at the beginning of the next end step. */

	check_legend_rule(player, card, event);

	if( (event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE) ){
		return generic_activated_ability(player, card, event, 0, MANACOST_XUR(2,1,1), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_a_card(player);
		discard(player, 0, player);
	}

	if( card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_INSECT, &token);
			token.pow = token.tou = 1;
			token.color_forced = COLOR_TEST_RED|COLOR_TEST_BLUE;
			token.key_plus = KEYWORD_FLYING;
			token.s_key_plus = SP_KEYWORD_HASTE;
			generate_token(&token);
	}
	return hou_god(player, card, event);
}

int card_nicol_bolas_god_pharaoh(int player, int card, event_t event){
	/* Nicol Bolas, God-Pharaoh	|4|U|B|R
	 * Legendary Planeswalker - Bolas (7)
	 * +2: Target opponent exiles cards from the top of their library until they exile a nonland card. Until end of turn, you may cast that card without paying its mana cost.
	 * +1: Each opponent exiles two cards from their hand.
	 * -4: ~ deals 7 damage to target opponent, creature an opponent controls, or planeswalker an opponent controls.
	 * -12: Exile each nonland permanent your opponents control. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 7);
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td1;
	default_target_definition(player, card, &td1, 0);
	td1.zone = TARGET_ZONE_PLAYERS;
	td1.preferred_controller = td1.allowed_controller = 1-player;


	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td3.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td3.preferred_controller = td3.allowed_controller = 1-player;

	enum{
		CHOICE_STEAL = 1,
		CHOICE_EXILE_HAND,
		CHOICE_DAMAGE,
		CHOICE_EXILE_ALL,
	};


	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Steal a spell", 				can_target(&td1), 	10, 		+2,
							"Opponents exile from hand", 	1, 					10, 	+1,
							"Deal 7 damage", 				can_target(&td3), 	10, 	-4,
							"Exile opponents stuff",		1,					100,		-12);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_STEAL ){
			new_pick_target(&td1, "TARGET_OPPONENT", 0, 1);
		}
		if( choice == CHOICE_DAMAGE ){
			new_pick_target(&td3, "Choose an opponent, creature an opponent controls, or planeswalker an opponent controls", -1, GS_LITERAL_PROMPT);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_STEAL ){
			int t_player = instance->targets[0].player;
			int *deck = deck_ptr[t_player];
			int removed[count_deck(t_player)];
			int z=0;
			while( deck[0] != -1 ){
					removed[z] = deck[0];
					rfg_top_card_of_deck(t_player);
					if( !(cards_data[removed[z]].type & TYPE_LAND) ){
						APNAP(p, {show_deck(p, removed, z+1, "These cards were revealed", 0, str_Done );};);
						create_may_play_card_from_exile_effect(player, card, t_player, cards_data[removed[z]].id,
																MPCFE_FOR_FREE|MPCFE_UNTIL_EOT);
						break;
					}
					z++;
			}
		}

		if( choice == CHOICE_EXILE_HAND ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
			int i =2;
			while(i){
				new_global_tutor(1-player, 1-player, TUTOR_FROM_HAND, TUTOR_RFG, 1, AI_MIN_VALUE, &test);
				i--;
			}
		}

		if( choice == CHOICE_DAMAGE ){
			damage_target0(player, card, 7);
		}

		if( choice == CHOICE_EXILE_ALL ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.type_flag = DOESNT_MATCH;
			new_manipulate_all(player, card, 1-player, &this_test, ACT_KILL_EXILE);
		}
	}

	return planeswalker(player, card, event, 7);
}

/* Obelisk Spider	|1|B|G
 * Creature - Spider 1/4
 * Reach
 * Whenever ~ deals combat damage to a creature, put a -1/-1 counter on that creature.
 * Whenever you put one or more -1/-1 counters on a creature, each opponent loses 1 life and you gain 1 life. */

/* Resolute Survivors	|1|R|W
 * Creature - Human Warrior 3/3
 * You may exert ~ as it attacks.
 * Whenever you exert a creature, ~ deals 1 damage to each opponent and you gain 1 life. */

/* River Hoopoe	|G|U
 * Creature - Bird 1/3
 * Flying
 * |3|G|U: You gain 2 life and draw a card. */

int card_samut_the_tested(int player, int card, event_t event){
	/* Samut, the Tested	|2|R|G
	 * Legendary Planeswalker - Samut (4)
	 * +1: Up to one target creature gains double strike until end of turn.
	 * -2: ~ deals 2 damage divided as you choose among one or two targets.
	 * -7: Search your library for up to two creature and/or planeswalker cards, put them onto the battlefield, then shuffle your library. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_ABILITY = 1,
		CHOICE_DAMAGE,
		CHOICE_TUTOR,
	};


	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allow_cancel = 3;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td2.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td2.allow_cancel = 0;

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	test.qty = 2;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Give Double Strike", 					1, 	5, 	+1,
							"Deal 2 damage", 						can_target(&td2), 	5, 	-2,
							"Tutor Creatures and/or Planeswalkers", 1, 					20, -7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_ABILITY ){
			if( can_target(&td1) )
			pick_up_to_n_targets(&td1, "TARGET_CREATURE", 1);
		}

		if( choice == CHOICE_DAMAGE ){

			card_instance_t* inst = get_card_instance(player, card);
			inst->number_of_targets = 0;

			int i, failed = 0;;
			for (i = 0; i < 2; ++i)
			if (!new_pick_target(&td2, "TARGET_ANY", i, 0)){
				failed = 1;
				break;
			}
			else if (inst->targets[i].card >= 0)
				get_card_instance(inst->targets[i].player, inst->targets[i].card)->state |= STATE_TARGETTED;

			for (i = 0; i < inst->number_of_targets; ++i)
				if (inst->targets[i].card >= 0)
					get_card_instance(inst->targets[i].player, inst->targets[i].card)->state &= ~STATE_TARGETTED;

			if (failed){
				inst->number_of_targets = 0;
				return 0;
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_ABILITY && valid_target(&td1)){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_DOUBLE_STRIKE, 0);

		}

		if( choice == CHOICE_DAMAGE && valid_target(&td2) ){
			instance->number_of_targets = 2;
			divide_damage(player, card, NULL);
			instance->number_of_targets = 0;
		}

		if( choice == CHOICE_TUTOR ){
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		}
	}

	return planeswalker(player, card, event, 4);
}

static int scarab_god_zombie_type(int player, int card, event_t event){
	attached_is_forced_subtype(player, card, event, SUBTYPE_ZOMBIE);
	return 0;
}

static void scarab_god_zombie(token_generation_t *token, int creature, int number){
	int effect = create_targetted_legacy_effect(token->s_player, token->s_card, &scarab_god_zombie_type, token->t_player, creature);
	if( effect >= 0 ){
		add_status(token->s_player, effect, STATUS_INVISIBLE_FX);
	}
}

int card_the_scarab_god(int player, int card, event_t event){
	/* The Scarab God	|3|U|B
	 * Legendary Creature - God 5/5
	 * At the beginning of your upkeep, each opponent loses X life and you scry X, where X is the number of Zombies you control.
	 * |2|U|B: Exile target creature card from a graveyard. Create a token that's a copy of it, except it's a 4/4 |Sblack Zombie.
	 * When ~ dies, return it to its owner's hand at the beginning of the next end step. */
	check_legend_rule(player, card, event);

	card_instance_t* instance = get_card_instance(player, card);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to exile.");

	upkeep_trigger_ability(player, card, event, player);
	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int zombies = count_subtype(player, TYPE_PERMANENT, SUBTYPE_ZOMBIE);
		lose_life(1-player, zombies);
		scry(player, zombies);
	}

	if( (event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE && affect_me(player, card)) )
		return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XUB(2,1,1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);

	if(event == EVENT_RESOLVE_ACTIVATION){
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if( selected == -1 ){
			cancel = 1;
			return 0;
		}

		const int *grave = get_grave(instance->targets[0].player);
		int cid = cards_data[grave[selected]].id;
		token_generation_t token;
		default_token_definition(instance->parent_controller, instance->parent_card, cid, &token);
		token.special_code_on_generation = &scarab_god_zombie;
		token.pow = 4;
		token.tou = 4;
		token.color_forced = COLOR_TEST_BLACK;
		generate_token(&token);

		rfg_card_from_grave(instance->targets[0].player, selected);
	}

	return hou_god(player, card, event);
}

static int the_scorpion_god_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_THE_SCORPION_GOD ){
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
			if( count_counters(affected_card_controller, affected_card, COUNTER_M1_M1) ){
				count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		draw_cards(player, amount);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_the_scorpion_god(int player, int card, event_t event){
	/* The Scorpion God	|3|B|R
	 * Legendary Creature - God 6/5
	 * Whenever a creature with a -1/-1 counter on it dies, draw a card.
	 * |1|B|R: Put a -1/-1 counter on another target creature.
	 * When ~ dies, return it to its owner's hand at the beginning of the next end step. */

	check_legend_rule(player, card, event);

	card_instance_t* instance = get_card_instance(player, card);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( (event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE) ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_NOT_ME_AS_TARGET, MANACOST_XBR(1,1,1), 0, &td, "TARGET_ANOTHER_CREATURE");
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == the_scorpion_god_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &the_scorpion_god_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( count_counters(affected_card_controller, affected_card, COUNTER_M1_M1) ){
			count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
		}
	}

		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			draw_cards(player, amount);
		}

	return hou_god(player, card, event);
}

int card_unraveling_mummy(int player, int card, event_t event){
	/* Unraveling Mummy	|1|W|B
	 * Creature - Zombie 2/3
	 * |1|W: Target attacking Zombie gains lifelink until end of turn.
	 * |1|B: Target attacking Zombie gains deathtouch until end of turn. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_ZOMBIE;
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_ATTACKING;

	enum{
		CHOICE_LIFELINK = 1,
		CHOICE_DEATHTOUCH
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1,1), 0, &td, NULL) ){
				return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XB(1,1), 0, &td, NULL) ){
				return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XW(1,1), 0, &td, "Select target attacking Zombie");
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XB(1,1), 0, &td, "Select target attacking Zombie");
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Lifelink", ab1, 5,
							"Deathtouch", ab2, current_phase == PHASE_AFTER_BLOCKING ? 8 : 2);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_LIFELINK )
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XW(1,1), 0, &td, "Select target attacking Zombie" );
		if( choice == CHOICE_DEATHTOUCH )
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XB(1,1), 0, &td, "Select target attacking Zombie" );
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_LIFELINK && valid_target(&td) )
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_LIFELINK);
		if( instance->info_slot == CHOICE_DEATHTOUCH && valid_target(&td) )
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_DEATHTOUCH);
	}

	return 0;
}

int card_farm_market(int player, int card, event_t event){
	/* Farm // Market	|2|W // |2|U
	 * Instant // Sorcery
	 * Destroy target attacking or blocking creature.
	 * //
	 * Aftermath
	 * Draw two cards, then discard two cards. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XU(2, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if (event == EVENT_RESOLVE_SPELL){
		if( !get_aftermath(player, card) ){
			if (validate_target(player, card, &td, 0)){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
		else{
			draw_cards(player, 2);
			multidiscard(player, 2, 0);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XU(2, 1), 0);
}

int card_consign_oblivion(int player, int card, event_t event){
	/* Consign // Oblivion	|1|U // |4|B
	 * Instant // Sorcery
	 * Return target nonland permanent to its owner's hand.
	 * //
	 * Aftermath
	 * Target opponent discards two cards. */
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );
	td.illegal_type = TYPE_LAND;

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( ! can_sorcery_be_played(player, event) )
			return 0;
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_ONLY_TARGET_OPPONENT, &td_player, NULL, 1, NULL) )
			return aftermath(player, card, event, MANACOST_XB(4, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);

	if( event == EVENT_PLAY_SECOND_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_ONLY_TARGET_OPPONENT, &td_player, NULL, 1, NULL);

	if (event == EVENT_RESOLVE_SPELL){
		if( !get_aftermath(player, card) ){
			if( validate_target(player, card, &td, 0) ){
				bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			}
		}
		else{
			if (validate_target(player, card, &td_player, 0) ){
				new_multidiscard(get_card_instance(player, card)->targets[0].player, 2, 0, player);
			}
			kill_card(player, card, KILL_EXILE);
		}
			kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XB(4, 1), 0);
}

int card_claim_fame(int player, int card, event_t event){
	/* Claim // Fame	|B // |1|R
	 * Sorcery // Sorcery
	 * Return target creature card with converted mana cost 2 or less from your graveyard to the battlefield.
	 * //
	 * Aftermath
	 * Target creature gets +2/+0 and gains haste until end of turn. */

	char msg[100] = "Select a creature card with CMC 2 or less.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, msg);
	this_test.cmc = 3;
	this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XR(1, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);

	if( event == EVENT_PLAY_SECOND_HALF )
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		else{
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, SP_KEYWORD_HASTE);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(1, 1), 0);
}

int card_struggle_survive(int player, int card, event_t event){
	/* Struggle // Survive	|2|R // |1|G
	 * Instant // Sorcery
	 * Struggle deals damage to target creature equal to the number of lands you control.
	 * //
	 * Aftermath
	 * Each player shuffles their graveyard into their library. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XG(1, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( validate_target(player, card, &td, 0) ){
				damage_creature(instance->targets[0].player, instance->targets[0].card, count_subtype(player, TYPE_LAND, -1), player, card);
			}
		}
		else{
			APNAP(p, { reshuffle_grave_into_deck(p, 0); };);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XG(1, 1), 0);
}

int card_appeal_authority(int player, int card, event_t event){
	/* Appeal // Authority	|G // |1|W
	 * Sorcery // Sorcery
	 * Until end of turn, target creature gains trample and gets +X/+X, where X is the number of creatures you control.
	 * //
	 * Aftermath
	 * Tap up to two target creatures your opponents control. Creatures you control gain vigilance until end of turn. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		td.allowed_controller = 1-player;
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 2, NULL) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XW(1, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_PLAY_SECOND_HALF ){
		td.allowed_controller = 1-player;
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 2, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( validate_target(player, card, &td, 0) ){
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, count_subtype(player, TYPE_CREATURE, -1), count_subtype(player, TYPE_CREATURE, -1), KEYWORD_TRAMPLE, 0);
			}
		}
		else{
			td.allowed_controller = 1-player;
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				if( validate_target(player, card, &td, i) ){
					tap_card(instance->targets[i].player, instance->targets[i].card);
				}
			}
			pump_subtype_until_eot(player, card, player, -1, 1, 1, 0, SP_KEYWORD_VIGILANCE);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XW(1, 1), 0);
}

int card_leave_chance(int player, int card, event_t event){
	/* Leave // Chance	|1|W // |3|R
	 * Instant // Sorcery
	 * Return any number of target permanents you own to your hand.
	 * //
	 * Aftermath
	 * Discard any number of cards, then draw that many cards. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = player;
	td.allow_cancel = 3;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XR(3, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		int t = 0;
		while( can_target(&td) && t < 10 ){
				if( new_pick_target(&td, "TARGET_PERMANENT", t, 0) ){
					state_untargettable(instance->targets[t].player, instance->targets[t].card, 1);
					t++;
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<t; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				if( validate_target(player, card, &td, i) ){
					bounce_permanent(instance->targets[i].player, instance->targets[i].card);
				}
			}
		}
		else{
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
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(3, 1), 0);
}

int card_reason_believe(int player, int card, event_t event){
	/* Reason // Believe	|U // |4|G
	 * Sorcery // Sorcery
	 * Scry 3.
	 * //
	 * Aftermath
	 * Look at the top card of your library. You may put it onto the battlefield if it's a creature card. If you don't, put it into your hand. */
	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XG(4, 1), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			scry(player, 3);
		}
		else{
			int *deck = deck_ptr[player];
			int iid = -1;
			if( deck[0] != -1 ){
				iid = deck_ptr[player][0];
				reveal_card_iid(player, card, iid);
				if( is_what(-1, deck[0], TYPE_CREATURE) ){
					if( DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE, DLG_FULLCARD_ID(deck[0]),
									"Put creature into play", 			1, 	10,
									"Put card into hand", 				1, 	1) == 1){
						put_into_play_a_card_from_deck(player, player, 0);
					}
					else{
						add_card_to_hand(player, deck[0] );
						remove_card_from_deck( player, 0 );
					}
				}
				else{
					add_card_to_hand(player, deck[0] );
					remove_card_from_deck( player, 0 );
				}
			}
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XG(4, 1), 0);
}

int card_grind_dust(int player, int card, event_t event){
	/* Grind // Dust	|1|B // |3|W
	 * Sorcery // Sorcery
	 * Put a -1/-1 counter on each of up to two target creatures.
	 * //
	 * Aftermath
	 * Exile any number of target creatures that have -1/-1 counters on them. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		return generic_spell(player, card, event, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 2, NULL);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
		td.extra = COUNTER_M1_M1;
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 11, NULL) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XW(3, 1), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 2, NULL);

	if( event == EVENT_PLAY_SECOND_HALF ){
		td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
		td.extra = COUNTER_M1_M1;
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_OPTIONAL_TARGET, &td, "TARGET_CREATURE", 11, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		if(!get_aftermath(player, card)){
			for(i=0; i<instance->number_of_targets ; i++)
				if( validate_target(player, card, &td, i) )
					add_minus1_minus1_counters(player, card, instance->targets[i].player, instance->targets[i].card, 1);
			instance->number_of_targets = 0;
		}
		else{
			td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
			td.extra = COUNTER_M1_M1;
			for(i=0; i<instance->number_of_targets ; i++)
				if( validate_target(player, card, &td, i) )
					kill_card(instance->targets[i].player, instance->targets[i].card, KILL_EXILE);
			instance->number_of_targets = 0;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XW(3, 1), 0);
}

int card_refuse_cooperate(int player, int card, event_t event){
	/* Refuse // Cooperate	|3|R // |2|U
	 * Instant // Instant
	 * Refuse deals damage to target spell's controller equal to that spell's converted mana cost.
	 * //
	 * Aftermath
	 * Copy target instant or sorcery spell. You may choose new targets for the copy. */
	if( event == EVENT_CAN_CAST ){
		return counterspell(player, card, event, NULL, 0);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(twincast(player, card, EVENT_CAN_CAST, NULL, 0) ){
			return aftermath(player, card, event, MANACOST_XU(2, 1), 1);
		}
		else
			return 0;
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return counterspell(player, card, EVENT_CAST_SPELL, NULL, 0);

	if( event == EVENT_PLAY_SECOND_HALF )
		return twincast(player, card, EVENT_CAST_SPELL, NULL, 0);


	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( counterspell_validate(player, card, NULL, 0) ){
				card_instance_t *instance = get_card_instance( player, card );
				damage_player(instance->targets[0].player, get_cmc(instance->targets[0].player, instance->targets[0].card), player, card);
			}
		}
		else{
			twincast(player, card, event, NULL, 0);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XU(2, 1), 1);
}

static int effect_driven(int player, int card, event_t event){
	card_instance_t* instance = get_card_instance(player, card);
	modify_pt_and_abilities(instance->damage_target_player, instance->damage_target_card, event, 0, 0, KEYWORD_TRAMPLE);
	if (damage_dealt_by_me_arbitrary(instance->damage_target_player, instance->damage_target_card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS, player, card)){
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		draw_cards(player, times_damaged[0]);//player draws in both cases
		draw_cards(player, times_damaged[1]);
	}
	if (event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY)
		kill_card(player, card, KILL_EXILE);
	return 0;
}

static int effect_despair(int player, int card, event_t event){
	card_instance_t* instance = get_card_instance(player, card);
	special_abilities(instance->damage_target_player, instance->damage_target_card, event, SP_KEYWORD_MENACE, player, card);
	if (damage_dealt_by_me_arbitrary(instance->damage_target_player, instance->damage_target_card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS, player, card)){
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		new_multidiscard(0, times_damaged[0], 0, player);
		new_multidiscard(1, times_damaged[1], 0, player);
	}
	if (event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY)
		kill_card(player, card, KILL_EXILE);
	return 0;
}

int card_driven_despair(int player, int card, event_t event){
	/* Driven // Despair	|1|G // |1|B
	 * Sorcery // Sorcery
	 * Until end of turn, creatures you control gain trample and "Whenever this creature deals combat damage to a player, draw a card."
	 * //
	 * Aftermath
	 * Until end of turn, creatures you control gain menace and "Whenever this creature deals combat damage to a player, that player discards a card." */
	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XB(1, 1), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			int i;
			for(i=0; i<active_cards_count[player];i++)
				if( in_play(player, i) && is_what(player, i, TYPE_CREATURE) )
					alternate_legacy_text(1, player, create_targetted_legacy_effect(player, card, &effect_driven, player, i));
		}
		else{
			int i;
			for(i=0; i<active_cards_count[player];i++)
				if( in_play(player, i) && is_what(player, i, TYPE_CREATURE) )
					alternate_legacy_text(2, player, create_targetted_legacy_effect(player, card, &effect_despair, player, i));
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XB(1, 1), 0);
}

static int has_cycling(int iid, intptr_t me, int player, int card){
	if( cards_data[iid].cc[2] == 4 ){
		return 1;
	}
	return 0;
}
int card_abandoned_sarcophagus(int player, int card, event_t event){
/* Abandoned Sarcophagus	|3
 * Artifact
 * You may cast nonland cards with cycling from your graveyard.
 * If a card with cycling would be put into your graveyard from anywhere and it wasn't cycled, exile it instead. */
	enable_xtrigger_flags |= ENABLE_XTRIGGER_REPLACE_MILL | ENABLE_XTRIGGER_REPLACE_CARD_TO_GY_FROM_ANYWHERE_BUT_LIBRARY;
	if( (event == EVENT_GRAVEYARD_FROM_PLAY || xtrigger_condition() == XTRIGGER_REPLACE_MILL || xtrigger_condition() == XTRIGGER_REPLACE_CARD_TO_GY_FROM_ANYWHERE_BUT_LIBRARY) && !card_is_being_cycled){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.special_selection_function = has_cycling;
		if_a_card_would_be_put_into_graveyard_from_anywhere_exile_it_instead(player, card, event, player, &test);
	}
	if( IS_GAA_EVENT(event) && ! is_humiliated(player, card, AL_STATIC) ){

		if( event == EVENT_CAN_ACTIVATE )
		{
			int i = 0;
			while( get_grave(player)[i] != -1 ){
					if( cards_data[get_grave(player)[i]].cc[2] == 4 &&
						!is_what(-1, get_grave(player)[i], TYPE_LAND) )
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
					if( cards_data[get_grave(player)[i]].cc[2] == 4 &&
						!is_what(-1, get_grave(player)[i], TYPE_LAND) )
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
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to play.");

			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &this_test);
			if( selected != -1 ){
				if( charge_mana_from_id(player, -1, event, cards_data[playable[0][selected]].id) ){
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

int card_crook_of_condemnation(int player, int card, event_t event){
	/* Crook of Condemnation	|2
	 * Artifact
	 * |1, |T: Exile target card from a graveyard.
	 * |1, Exile ~: Exile all cards from all graveyards. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_TARGET_EXILES = 1,
		CHOICE_EXILE_ALL
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0, &td, NULL) )
		{
			return 1;
		}
		if( generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL) )
		{
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(1), 0, NULL, NULL)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Exile a card from a graveyard", 	abils[1], 5,
							"Exile all graveyards", 			abils[2], count_graveyard(1-player));
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_TARGET_EXILES ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_PLAYER");
		}
		if( choice == CHOICE_EXILE_ALL ){
			generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_TARGET_EXILES && valid_target(&td) ){
			if( count_graveyard(instance->targets[0].player) ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
				new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_GRAVE, TUTOR_RFG, 1, AI_MIN_VALUE,
								&test);
			}
		}
		if( instance->info_slot == CHOICE_EXILE_ALL ){
			APNAP(p, { rfg_whole_graveyard(p); };);
		}
	}

	return 0;
}

/* Dagger of the Worthy	|2
 * Artifact - Equipment
 * Equipped creature gets +2/+0 and has afflict 1.
 * Equip |2 */

int card_god_pharaohs_gift(int player, int card, event_t event){
	/* God-Pharaoh's Gift	|7
	 * Artifact
	 * At the beginning of combat on your turn, you may exile a creature card from your graveyard. If you do, create a token that's a copy of that card, except it's a 4/4 |Sblack Zombie. It gains haste until end of turn. */
	//	card_instance_t* instance = get_card_instance(player, card);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to exile.");

	card_instance_t* inst = get_card_instance(player, card);
	inst->number_of_targets = 0;

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && current_turn == player && !is_humiliated(player, card, AL_TRIG) ){
		if( in_play(player, card) && count_graveyard_by_type(player, TYPE_CREATURE)>0 && ! graveyard_has_shroud(player)){
			const int *grave = get_grave(player);
			int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &test);
			if( selected != -1){
				int cid = cards_data[grave[selected]].id;
				token_generation_t token;
				default_token_definition(player, card, cid, &token);
				token.action = TOKEN_ACTION_ADD_SUBTYPE|TOKEN_ACTION_HASTE;
				token.pow = 4;
				token.tou = 4;
				token.action_argument = SUBTYPE_ZOMBIE;
				token.color_forced = COLOR_TEST_BLACK;
				generate_token(&token);

				rfg_card_from_grave(player, selected);
			}
		}
	}

	return 0;
}


/* Graven Abomination	|3
 * Artifact Creature - Horror 3/1
 * Whenever ~ attacks, exile target card from defending player's graveyard. */

int card_hollow_one(int player, int card, event_t event){
	/* Hollow One	|5
	 * Artifact Creature - Golem 4/4
	 * This spell costs |2 less to cast for each card you've cycled or discarded this turn.
	 * Cycling |2 */

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= get_trap_condition(player, TRAP_DISCARDED_CARDS)*2;

	if (IS_ACTIVATING_FROM_HAND(event))
		return cycling(player, card, event, MANACOST_X(2));

	return 0;
}
// Manalith => reprint from M12

int card_mirage_mirror(int player, int card, event_t event){
	/* Mirage Mirror	|3
	 * Artifact
	 * |2: ~ becomes a copy of target artifact, creature, enchantment, or land until end of turn. */
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	if (event == EVENT_RESOLVE_ACTIVATION)
	{
		card_instance_t* instance = get_card_instance(player, card);
		int pp = instance->parent_controller;
		int pc = instance->parent_card;

		if (valid_target(&td) &&/* in_play(pp, pc))*/in_play(player, card) )
			shapeshift_target(pp, pc, pp, pc, instance->targets[0].player, instance->targets[0].card, SHAPESHIFT_UNTIL_EOT);
			// shapeshift_target(player, card, player, card, instance->targets[0].player, instance->targets[0].card, SHAPESHIFT_UNTIL_EOT);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_PERMANENT");
}

/* Sunset Pyramid	|2
 * Artifact
 * ~ enters the battlefield with three brick counters on it.
 * |2, |T, Remove a brick counter from ~: Draw a card.
 * |2, |T: Scry 1. */

// Traveler's Amulet => reprint from ISD

/* Wall of Forgotten Pharaohs	|2
 * Artifact Creature - Wall 0/4
 * Defender
 * |T: ~ deals 1 damage to target player or planeswalker. Activate this ability only if you control a Desert or there is a Desert card in your graveyard. */

/* Crypt of the Eternals	""
 * Land
 * When ~ enters the battlefield, you gain 1 life.
 * |T: Add |C.
 * |1, |T: Add |U, |B, or |R. */

int card_desert_of_the_fervent(int player, int card, event_t event){
	/* Desert of the Fervent	""
	 * Land - Desert
	 * ~ enters the battlefield tapped.
	 * |T: Add |R.
	 * Cycling |1|R */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_XR(1,1));
	}

	return plain_mana_producer_tapped(player, card, event);
}

int card_desert_of_the_glorified(int player, int card, event_t event){
	/* Desert of the Glorified	""
	 * Land - Desert
	 * ~ enters the battlefield tapped.
	 * |T: Add |B.
	 * Cycling |1|B */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_XB(1,1));
	}

	return plain_mana_producer_tapped(player, card, event);
}

int card_desert_of_the_indomitable(int player, int card, event_t event){
	/* Desert of the Indomitable	""
	 * Land - Desert
	 * ~ enters the battlefield tapped.
	 * |T: Add |G.
	 * Cycling |1|G */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_XG(1,1));
	}

	return plain_mana_producer_tapped(player, card, event);
}

int card_desert_of_the_mindful(int player, int card, event_t event){
	/* Desert of the Mindful	""
	 * Land - Desert
	 * ~ enters the battlefield tapped.
	 * |T: Add |U.
	 * Cycling |1|U */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_XU(1,1));
	}

	return plain_mana_producer_tapped(player, card, event);
}

int card_desert_of_the_true(int player, int card, event_t event){
	/* Desert of the True	""
	 * Land - Desert
	 * ~ enters the battlefield tapped.
	 * |T: Add |W.
	 * Cycling |1|W */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_XW(1,1));
	}

	return plain_mana_producer_tapped(player, card, event);
}

int card_dunes_of_the_dead(int player, int card, event_t event){
	/* Dunes of the Dead	""
	 * Land - Desert
	 * |T: Add |C.
	 * When ~ is put into a graveyard from the battlefield, create a 2/2 |Sblack Zombie creature token. */
	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) && !(is_humiliated(player, card, AL_TRIG))){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		generate_token(&token);
	}

	return plain_mana_producer(player, card, event);
}

int card_endless_sands(int player, int card, event_t event){
	/* Endless Sands	""
	 * Land - Desert
	 * |T: Add |C.
	 * |2, |T: Exile target creature you control.
	 * |4, |T, Sacrifice ~: Return each creature card exiled with ~ to the battlefield under its owner's control. */
	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG))){
		ai_modifier += (count_subtype(player, TYPE_LAND, -1)*12);
	}

	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	if( player == AI ){
		td.required_state = TARGET_STATE_DESTROYED;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( player == AI ){
			if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_REGENERATION, MANACOST_X(2), 0, &td, "TARGET_CREATURE") ){
				return 0x63;
			}
		}
		else{
			if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "SELECT_A_CREATURE_YOU_CONTROL") )
				return 1;
			if( exiledby_count(player, card, ANYBODY) ){
				return 1;
			}
		}
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(5), 0, NULL, NULL) )
			return 1;
		return mana_producer(player, card, event);
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_STORE,
		CHOICE_FREE,
		CHOICE_SHOW,
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE") ||
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST_X(5), 0, NULL, NULL)
			) )
		{
			choice = 6;
		}
		instance->info_slot = choice;
		int ab1 = !(instance->state & STATE_TAPPED);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "SELECT_A_CREATURE_YOU_CONTROL");
		int ab3 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(4), 0, NULL, NULL);
		int ab4 = player == HUMAN && exiledby_count(player, card, ANYBODY);
		if( choice == 6 && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Get mana", ab1, 10,
							"Exile a creature", ab2, 10,
							"Free buried creatures", ab3, (instance->targets[1].player > -1 ? instance->targets[1].player*5 : 0),
							"Show buried creatures", ab4, 1);
		}
		if( choice == 6 ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		if( choice == CHOICE_STORE ){
			add_state(player, card, STATE_TAPPED);
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(2)) ){
				pick_target(&td, "TARGET_CREATURE");
			}
			tapped_for_mana_color = -1;
		}
		if( choice == CHOICE_FREE ){
			add_state(player, card, STATE_TAPPED);
			if( charge_mana_for_activated_ability(player, card, MANACOST_X(4)) ){
				instance->targets[1].card = exiledby_detach(player, card);
				kill_card(player, card, KILL_SACRIFICE);
			}
			tapped_for_mana_color = -1;
		}
		if( spell_fizzled == 1 ){
		remove_state(player, card, STATE_TAPPED);
		}
		if( choice == CHOICE_SHOW ){
			exiledby_choose(player, card, CARD_ID_ENDLESS_SANDS, EXBY_CHOOSE, 0, "Creature", 0);
			spell_fizzled = 1;
		}
		if( spell_fizzled != 1 ){
			instance->info_slot = choice;
		}

	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_STORE ){
			if( valid_target(&td) ){
				if( player == AI ){
					regenerate_target(instance->targets[0].player, instance->targets[0].card);
				}
				if( ! is_token(instance->targets[0].player, instance->targets[0].card) ){
					exile_card_and_remember_it_on_exiledby(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
					int prev = get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player;
					get_card_instance(instance->parent_controller, instance->parent_card)->targets[1].player = (prev != -1 ? prev+1 : 1);
				}
				else{
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
				}
			}
		}
		if( instance->info_slot == CHOICE_FREE ){
			int leg = 0;
			int idx = 0;
			int* loc;

			while ((loc = exiledby_find_any(player-2, instance->targets[1].card, &leg, &idx)) != NULL){
				int owner = (*loc & 0x80000000) ? 1 : 0;
				int iid = *loc & ~0x80000000;
				*loc = -1;
				if( check_rfg(owner, cards_data[iid].id) ){
					int card_added = add_card_to_hand(player, iid);
					remove_card_from_rfg(owner, cards_data[iid].id);
					put_into_play(player, card_added);
				}
			}
		}
	}

	return 0;
}

int card_hashep_oasis(int player, int card, event_t event){
	/* Hashep Oasis	""
	 * Land - Desert
	 * |T: Add |C.
	 * |T, Pay 1 life: Add |G.
	 * |1|G|G, |T, Sacrifice a Desert: Target creature gets +3/+3 until end of turn. Activate this ability only any time you could cast a sorcery. */
	if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
		  if (check_special_flags2(player, card, SF2_CONTAMINATION)
			  && is_what(player, card, TYPE_LAND))
			declare_mana_available(player, COLOR_BLACK, 1);
		  else
			{
			  color_test_t colors = get_card_instance(player, card)->mana_color;
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() && can_sorcery_be_played(player, event) &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET , MANACOST_XG(1, 3), 0, &td, "TARGET_CREATURE", 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert and grow a creature", can_target(&td), 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			color_test_t colors = get_card_instance(player, card)->mana_color;
			if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			else{
				produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player]))
					lose_life(player, 1);
			}
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET |GAA_CAN_SORCERY_BE_PLAYED, MANACOST_XG(1, 2), 0, &td, "TARGET_CREATURE", 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			if( valid_target(&td) ){
				pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, 3, 3);
			}
		}
	}

	return 0;
}

int card_hostile_desert(int player, int card, event_t event){
	/* Hostile Desert	""
	 * Land - Desert
	 * |T: Add |C.
	 * |2, Exile a land card from your graveyard: ~ becomes a 3/4 Elemental creature until end of turn. It's still a land. */
  test_definition_t this_test;
  new_default_test_definition(&this_test, TYPE_LAND, "Select a land card to exile.");
  if (IS_ACTIVATING(event))
	{
	  enum
	  {
		CHOICE_MANA = 1,
		CHOICE_ANIMATE
	  } choice = DIALOG(player, card, event,
						DLG_AUTOCHOOSE_IF_1, DLG_NO_DISPLAY_FOR_AI,
						"Produce mana",
							mana_producer(player, card, EVENT_CAN_ACTIVATE),
							paying_mana(),
						"Become Elemental",
							!paying_mana() && can_use_activated_abilities(player, card) && (count_graveyard_by_type(player, TYPE_LAND) > 0) && has_mana(player, COLOR_ANY, 3),
							!(get_card_instance(player, card)->token_status & STATUS_LEGACY_TYPECHANGE),
						DLG_MANA(MANACOST_X(2)));


	  if (event == EVENT_CAN_ACTIVATE)
		return choice;
	  else if (choice == 0)	// cancelled
		return 0;
	  else if (choice == CHOICE_ANIMATE)
		{
		  if (event == EVENT_ACTIVATE && affect_me(player, card))
			  if( new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_RFG, 0, AI_MIN_VALUE, &this_test) <= -1 ){
				spell_fizzled = 1;
			}
		  if (event == EVENT_RESOLVE_ACTIVATION)
			animate_self(player, card, 3,4, 0, 0, 0, 0);
		  return 0;
		}
	}

  has_subtype_if_animated_self(player, card, event, SUBTYPE_ELEMENTAL);

  return mana_producer(player, card, event);
}

int card_ifnir_deadlands(int player, int card, event_t event){
	/* Ifnir Deadlands	""
	 * Land - Desert
	 * |T: Add |C.
	 * |T, Pay 1 life: Add |B.
	 * |2|B|B, |T, Sacrifice a Desert: Put two -1/-1 counters on target creature an opponent controls. Activate this ability only any time you could cast a sorcery. */
	if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
		  if (check_special_flags2(player, card, SF2_CONTAMINATION)
			  && is_what(player, card, TYPE_LAND))
			declare_mana_available(player, COLOR_BLACK, 1);
		  else
			{
			  color_test_t colors = get_card_instance(player, card)->mana_color;
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() && can_sorcery_be_played(player, event) &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XB(2, 3), 0, &td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert and shrink a creature", can_target(&td), 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			color_test_t colors = get_card_instance(player, card)->mana_color;
			if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			else{
				produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player]))
					lose_life(player, 1);
			}
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_XB(2, 2), 0, &td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			if( valid_target(&td) ){
				add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
			}
		}
	}

	return 0;
}

int card_ipnu_rivulet(int player, int card, event_t event){
	/* Ipnu Rivulet	""
	 * Land - Desert
	 * |T: Add |C.
	 * |T, Pay 1 life: Add |U.
	 * |1|U, |T, Sacrifice a Desert: Target player puts the top four cards of their library into their graveyard. */
	if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
		  if (check_special_flags2(player, card, SF2_CONTAMINATION)
			  && is_what(player, card, TYPE_LAND))
			declare_mana_available(player, COLOR_BLACK, 1);
		  else
			{
			  color_test_t colors = get_card_instance(player, card)->mana_color;
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		// Reserve the tap cost while checking for an independent blue source.
		add_state(player, card, STATE_TAPPED);
		count_mana();
		if( ! paying_mana() &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XU(1, 1), 0, &td, "TARGET_PLAYER", 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		remove_state(player, card, STATE_TAPPED);
		count_mana();
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert and mill four cards", can_target(&td), 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			color_test_t colors = get_card_instance(player, card)->mana_color;
			if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			else{
				produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player]))
					lose_life(player, 1);
			}
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_XU(1, 1), 0, &td, "TARGET_OPPONENT", 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			if( valid_target(&td) ){
				mill(instance->targets[0].player, 4);
			}
		}
	}

	return 0;
}

int card_ramunap_ruins(int player, int card, event_t event){
	/* Ramunap Ruins	""
	 * Land - Desert
	 * |T: Add |C.
	 * |T, Pay 1 life: Add |R.
	 * |2|R|R, |T, Sacrifice a Desert: ~ deals 2 damage to each opponent. */

	if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
		  if (check_special_flags2(player, card, SF2_CONTAMINATION)
			  && is_what(player, card, TYPE_LAND))
			declare_mana_available(player, COLOR_BLACK, 1);
		  else
			{
			  color_test_t colors = get_card_instance(player, card)->mana_color;
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XR(2, 3), 0, NULL, NULL, 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert and damage opponent", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			color_test_t colors = get_card_instance(player, card)->mana_color;
			if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			else{
				produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player]))
					lose_life(player, 1);
			}
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XR(2, 2), 0, NULL, NULL, 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
				damage_player(1-player, 2, player, card);
		}
	}

	return 0;
}

int card_scavenger_grounds(int player, int card, event_t event){
	/* Scavenger Grounds	""
	 * Land - Desert
	 * |T: Add |C.
	 * |2, |T, Sacrifice a Desert: Exile all cards from all graveyards. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(3), 0, NULL, NULL, 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert and exile graveyards", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			mana_producer(player, card, event);
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL, 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			APNAP(p, { rfg_whole_graveyard(p); };);
		}
	}

	return 0;
}

int card_shefet_dunes(int player, int card, event_t event){
	/* Shefet Dunes	""
	 * Land - Desert
	 * |T: Add |C.
	 * |T, Pay 1 life: Add |W.
	 * |2|W|W, |T, Sacrifice a Desert: Creatures you control get +1/+1 until end of turn. Activate this ability only any time you could cast a sorcery. */

	if (event == EVENT_COUNT_MANA && affect_me(player, card))
	{
	  if (CAN_TAP_FOR_MANA(player, card))
		{
		  if (check_special_flags2(player, card, SF2_CONTAMINATION)
			  && is_what(player, card, TYPE_LAND))
			declare_mana_available(player, COLOR_BLACK, 1);
		  else
			{
			  color_test_t colors = get_card_instance(player, card)->mana_color;
			  if (IS_AI(player) && life[player] <= 1)
				{
				  if (colors & COLOR_TEST_COLORLESS)
					declare_mana_available(player, COLOR_COLORLESS, 1);
				}
			  else
				declare_mana_available_hex(player, colors, 1);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Desert to sacrifice.");
	test.subtype = SUBTYPE_DESERT;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() && can_sorcery_be_played(player, event) &&
			generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XW(2,3), 0, NULL, NULL, 0, &test, 0) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sac a desert to pump your creatures", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			color_test_t colors = get_card_instance(player, card)->mana_color;
			if (IS_AI(player) && life[player] <= 1 && (colors & COLOR_TEST_COLORLESS))
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			else{
				produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player]))
					lose_life(player, 1);
			}
		}
		if( choice == CHOICE_SAC ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_XW(2, 2), 0, NULL, NULL, 0, &test, 0);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			pump_creatures_until_eot(player, card, player, 0, 1,1, 0,0, NULL);
		}
	}

	return 0;
}

/* Survivors' Encampment	""	=>oath_of_the_gatewatch.c:card_holdout_settlement 0x200e70b
 * Land - Desert
 * |T: Add |C.
 * |T, Tap an untapped creature you control: Add one mana of any color. */

/* Nissa, Genesis Mage	|5|G|G
 * Legendary Planeswalker - Nissa (5)
 * +2: Untap up to two target creatures and up to two target lands.
 * -3: Target creature gets +5/+5 until end of turn.
 * -10: Look at the top ten cards of your library. You may put any number of creature and/or land cards from among them onto the battlefield. Put the rest on the bottom of your library in a random order. */

/* Avid Reclaimer	|2|G
 * Creature - Human Druid 2/2
 * |T: Add |G or |U. If you control a Nissa planeswalker, you gain 2 life. */

/* Brambleweft Behemoth	|4|G|G	0x401000
 * Creature - Elemental 6/6
 * Trample */

/* Nissa's Encouragement	|4|G
 * Sorcery
 * Search your library and graveyard for a card named |H2Forest, a card named Brambleweft Behemoth, and a card named Nissa, Genesis Mage. Reveal those cards, put them into your hand, then shuffle your library. */

// Woodland Stream => reprint from SOI

/* Nicol Bolas, the Deceiver	|5|U|B|R
 * Legendary Planeswalker - Bolas (5)
 * +3: Each opponent loses 3 life unless that player sacrifices a nonland permanent or discards a card.
 * -3: Destroy target creature. Draw a card.
 * -11: ~ deals 7 damage to each opponent. You draw seven cards. */

/* Wasp of the Bitter End	|1|B
 * Creature - Insect Horror 2/1
 * Flying
 * Whenever you cast a Bolas planeswalker spell, you may sacrifice ~. If you do, destroy target creature. */

/* Zealot of the God-Pharaoh	|3|R
 * Creature - Minotaur Archer 4/3
 * |4|R: ~ deals 2 damage to target opponent or planeswalker. */

/* Visage of Bolas	|4
 * Artifact
 * When ~ enters the battlefield, you may search your library and/or graveyard for a card named Nicol Bolas, the Deceiver, reveal it, and put it into your hand. If you search your library this way, shuffle it.
 * |T: Add |U, |B, or |R. */

// Cinder Barrens => reprint from OGW
