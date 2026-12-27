#include "manalink.h"

static int can_pay_aftermath(int player, int iid, event_t event, int colorless, int black, int blue, int green, int red, int white){
	int cless = get_updated_casting_cost(player, -1, iid, event, colorless);
	if( has_mana_multi(player, cless, black, blue, green, red, white) ){
		return 1;
	}
	return 0;
}

static int pay_aftermath(int player, int card, int iid, event_t event, int colorless, int black, int blue, int green, int red, int white){
	int orig_colorless = colorless;
	int cless = get_updated_casting_cost(player, -1, iid, event, colorless);
	charge_mana_multi(player, orig_colorless == -1 && cless == 0 ? -1 : cless, black, blue, green, red, white);
	if( orig_colorless == -1 && cless != 0 ){
		charge_mana(player, COLOR_COLORLESS, -1);
	}
	get_card_instance(player, card)->targets[1].card = x_value;

	if( spell_fizzled != 1 ){
		return GAPAID_EXILE;
	}
	return 0;
}

int aftermath(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white, int interrupt){

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = 0;
		if( is_x_spell(player, card) ){
			instance->targets[1].card = x_value;
		}

		if( spell_fizzled != 1 ){
			if( !get_aftermath(player, card) ){
				instance->info_slot = 1; //differentiates the two sides of the card
				call_card_function(player, card, EVENT_PLAY_FIRST_HALF);
				if( spell_fizzled == 1 ){
					instance->info_slot = 0;
					return 0;
				}
			}
			else{
				instance->info_slot = 2; //differentiates the two sides of the card
				call_card_function(player, card, EVENT_PLAY_SECOND_HALF);
				if( spell_fizzled == 1 ){
					instance->info_slot = 0;
					return 0;
				}
			}
		}
		else
			instance->info_slot = 0;
	}

	if( event == EVENT_GRAVEYARD_ABILITY &&
		can_pay_aftermath(player, get_internal_card_id_from_csv_id(get_id(player, card)), event, colorless, black, blue, green, red, white)
	){
		if( interrupt > 0 ){
	    //	event_result |= GA_INTERRUPT_ABILITY | GA_PLAYABLE_FROM_GRAVE;
			return GA_INTERRUPT_ABILITY | GA_PLAYABLE_FROM_GRAVE;
		}
		return GA_PLAYABLE_FROM_GRAVE;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){//the last few steps should be ok to use the flashback routines - the only vestiges of flashback are EVENT_PAY_FLASHBACK_COSTS & SF_FLASHBACK, which aren't looked for, they just direct which subroutines to enter
	   /*if( cards_data[get_internal_card_id_from_csv_id(get_id(player, card))].type & TYPE_INTERRUPT ){
			instance->targets[0].player = card_on_stack_controller;
			instance->targets[0].card = card_on_stack;
			instance->number_of_targets = 1;
		}*/ //The flashbacked spell should call something like counterspell(player, card, EVENT_CAST_SPELL...) from EVENT_PLAY_SECOND_HALF
		return pay_aftermath(player, card, get_internal_card_id_from_csv_id(get_id(player, card)), event, colorless, black, blue, green, red, white);
	}
	return 0;
}

static int
embalm(int player, int card, event_t event, card_id_t cid, int x, int b, int u, int g, int r, int w)
{
  /* 702.127. Embalm
   *
   * 702.127a Embalm is an activated ability that functions while the card with embalm is in a graveyard. "Embalm
   * [cost]" means "[Cost], Exile this card from your graveyard: Create a token that's a copy of this card, except
   * it's white, it has no mana cost, and it's a Zombie in addition to its other types. Activate this ability only any
   * time you could cast a sorcery."
   *
   * 702.127b A token is "embalmed" if it's created by a resolving embalm ability. */

  if (event == EVENT_GRAVEYARD_ABILITY
	  && has_mana_multi(player, x, b, u, g, r, w) && can_sorcery_be_played(player, event))
	return GA_EMBALM | GA_BASIC;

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
	  token.color_forced = COLOR_TEST_WHITE;
	  token.no_sleight = 1;
	  token.special_flags3 = SF3_EMBALMED_OR_ETERNALIZED;
	  generate_token(&token);
	}

  return event == EVENT_CAN_CAST;
}

static void
vigilant_white_warriors(int player, int card, int num)
{
  token_generation_t token;
  default_token_definition(player, card, CARD_ID_WARRIOR, &token);
  token.qty = num;
  token.s_key_plus = SP_KEYWORD_VIGILANCE;
  token.color_forced = COLOR_TEST_WHITE;
  generate_token(&token);
}

int card_angel_of_sanctions(int player, int card, event_t event)
{
  /* Angel of Sanctions	|3|W|W
   * Creature - Angel 3/4
   * Flying
   * When ~ enters the battlefield, you may exile target nonland permanent an opponent controls until ~ leaves the battlefield.
   * Embalm |5|W */

  return_from_oblivion(player, card, event);

  etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

  if (event == EVENT_ETB_ABILITY)
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_PERMANENT);
	  td.illegal_type = TYPE_LAND;
	  td.allowed_controller = 1-player;

	  if (can_target(&td)
		  && new_pick_target(&td, "Select target nonland permanent an opponent controls.", 0, GS_LITERAL_PROMPT))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  obliviation(player, card, inst->targets[0].player, inst->targets[0].card);
		  inst->number_of_targets = 0;
		}
	}

  return embalm(player, card, event, CARD_ID_ANGEL_OF_SANCTIONS, MANACOST_XW(5, 1));
}

/* Anointed Procession	|3|W	=>innistrad.c:card_parallel_lives 0x2003f31
 * Enchantment
 * If an effect would create one or more tokens under your control, it creates twice that many of those tokens instead. */

int card_anointer_priest(int player, int card, event_t event)
{
  /* Anointer Priest	|1|W
   * Creature - Human Cleric 1/3
   * Whenever a creature token enters the battlefield under your control, you gain 1 life.
   * Embalm |3|W */

  if (specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE,F1_IS_TOKEN, 0,0, 0,0, 0,0,
				   -1,0))
	gain_life(player, 1);

  return embalm(player, card, event, CARD_ID_ANOINTER_PRIEST, MANACOST_XW(3, 1));
}

int card_approach_of_the_second_sun(int player, int card, event_t event){
	/* Approach of the Second Sun	|6|W //remain
	 * Sorcery
	 * If this spell was cast from your hand and you've cast another spell named ~ this game, you win the game.
	 Otherwise, put ~ into its owner's library seventh from the top and you gain 7 life. */

	if( ! IS_GS_EVENT(player,card, event) )
		return 0;

	if( event == EVENT_CAST_SPELL){
		if( player_bits[player] & PB_CAST_APPROACH_OF_THE_SECOND_SUN1)
			player_bits[player] |= PB_CAST_APPROACH_OF_THE_SECOND_SUN2;

		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) && ! (player_bits[player] & PB_CAST_APPROACH_OF_THE_SECOND_SUN1) ){
			player_bits[player] |= PB_CAST_APPROACH_OF_THE_SECOND_SUN1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		if( player_bits[player] & PB_CAST_APPROACH_OF_THE_SECOND_SUN2 && ! not_played_from_hand(player, card) ){
			lose_the_game(1-player);
		}
		else{
			gain_life(player, 7);
			put_permanent_under_the_first_x_card_of_its_owners_library(player, card, 6);
		}
	}

	return basic_spell(player, card, event);
}

// Aven Mindcensor => future_sight.c

int card_binding_mummy(int player, int card, event_t event)
{
  /* Binding Mummy	|1|W
   * Creature - Zombie 2/2
   * Whenever another Zombie enters the battlefield under your control, you may tap target artifact or creature. */

  if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)
	  && player == reason_for_trigger_controller)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_PERMANENT, "");
	  test.subtype = SUBTYPE_ZOMBIE;
	  test.not_me = 1;

	  etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

  if (event == EVENT_ETB_ABILITY)
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE);
	  td.preferred_controller = 1-player;

	  card_instance_t* inst = get_card_instance(player, card);

	  if (can_target(&td) && pick_target(&td, "PUTREFY"))
		tap_card(inst->targets[0].player, inst->targets[0].card);
	  inst->number_of_targets = 0;
	  cancel = 0;
	}
  return 0;
}

int card_cartouche_of_solidarity(int player, int card, event_t event)
{
  /*CARD_ID_CARTOUCHE_OF_SOLIDARITY	16860
   * Cartouche of Solidarity	|W
   * Enchantment - Aura Cartouche
   * Enchant creature you control
   * When ~ enters the battlefield, create a 1/1 |Swhite Warrior creature token with vigilance.
   * Enchanted creature gets +1/+1 and has first strike. */

  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY)
	vigilant_white_warriors(player, card, 1);

  if( !IS_AURA_EVENT(player, card, event) )
	return 0;

  attached_gets_pt(player, card, event, 1, 1);
  attached_gets_kw(player, card, event, KEYWORD_FIRST_STRIKE, 0);

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.allowed_controller = player;

  return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_cast_out(int player, int card, event_t event)
{
  /* Cast Out	|3|W
   * Enchantment
   * Flash
   * When ~ enters the battlefield, exile target nonland permanent an opponent controls until ~ leaves the battlefield.
   * Cycling |W */

  if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_W(1));

  return_from_oblivion(player, card, event);

  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY)
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_PERMANENT);
	  td.illegal_type = TYPE_LAND;
	  td.allowed_controller = 1-player;
	  td.allow_cancel = 0;

	  if (can_target(&td)
		  && new_pick_target(&td, "Select target nonland permanent an opponent controls.", 0, GS_LITERAL_PROMPT))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  obliviation(player, card, inst->targets[0].player, inst->targets[0].card);
		  inst->number_of_targets = 0;
		}
	}

  return global_enchantment(player, card, event);
}

int card_compulsory_rest(int player, int card, event_t event){
	/* Compulsory Rest	|1|W
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature can't attack or block.
	 * Enchanted creature has "|2, Sacrifice this creature: You gain 2 life." */

   card_instance_t* instance = get_card_instance(player, card);
  if (event == EVENT_RESOLVE_ACTIVATION)
	gain_life(get_card_instance(player, card)->targets[9].player, 2);

   else if (IS_GAA_EVENT(event) && (instance = in_play(player, card)) && instance->damage_target_player == player) //player has to both control enchanted creature and aura to activate.
   return  aura_granting_activated_ability(player, card, event, instance->damage_target_player, GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);

  return card_pacifism(player, card, event);
}

int card_devoted_crop_mate(int player, int card, event_t event){
	/* Devoted Crop-Mate	|2|W
	 * Creature - Human Warrior 3/2
	 * You may exert ~ as it attacks. When you do, return target creature card with converted mana cost 2 or less from your graveyard to the battlefield. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);

	if ( event == EVENT_DAT_ABILITY) {
	    int exerted = does_not_untap_effect(player, card, player, card, 0, 1);
		if(exerted){
		            test_definition_t this_test;
		            new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card with cmc 2 or less.");
		            this_test.cmc = 3;
		            this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		            if( new_special_count_grave(player, &this_test) ){
			            new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &this_test);
		            }
		}
   }
   return 0;
}

int card_djerus_resolve(int player, int card, event_t event)
{
  /* Djeru's Resolve	|W
   * Instant
   * Untap target creature. Prevent all damage that would be dealt to it this turn.
   * Cycling |2 */

  if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.preferred_controller = player;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  untap_card(inst->targets[0].player, inst->targets[0].card);
		  prevent_all_damage_to_target(player, card, inst->targets[0].player, inst->targets[0].card, 1);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

/* Fan Bearer	|W	=>shadowmoor.c:card_trip_noose 0x2007ebf
 * Creature - Zombie 1/2
 * |2, |T: Tap target creature. */

int card_revoke_existence(int player, int card, event_t event);

int card_forsake_the_worldly(int player, int card, event_t event)
{
  /* Forsake the Worldly	|2|W
   * Instant
   * Exile target artifact or enchantment.
   * Cycling |2 */

  if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

  return card_revoke_existence(player, card, event);
}

static int effect_prevent_damage_from_until_my_next_turn(int player, int card, event_t event){
  card_instance_t* damage = damage_being_prevented(event), *instance;
	if(damage && (instance = get_card_instance(player, card)) &&
		((damage->damage_source_card == instance->damage_target_card && damage->damage_source_player == instance->damage_target_player)
//		  || (damage->damage_target_card == instance->damage_target_card && damage->damage_target_player == instance->damage_target_player)
		))
	{
		int amount = damage->info_slot;
		prevent_damage(affected_card_controller, affected_card, amount);
	}

	if (event == EVENT_BEGIN_TURN && current_turn == player)
		kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_gideon_of_the_trials_emblem(int player, int card, event_t event){
	/* Gideon of the Trials Emblem	"" //remain
	 * Emblem - Gideon
	 * As long as you control a Gideon planeswalker, you can't lose the game and your opponents can't win the game. */
	if( check_battlefield_for_subtype(player, TARGET_TYPE_PLANESWALKER, SUBTYPE_GIDEON) ){
		cannot_lose_the_game(player, card, event, player);
	}

	return 0;
}

int card_gideon_of_the_trials(int player, int card, event_t event){
	/* Gideon of the Trials	|1|W|W //remain
	 * Legendary Planeswalker - Gideon (3)
	 * +1: Until your next turn, prevent all damage target permanent would deal.
	 * 0: Until end of turn, ~ becomes a 4/4 Human Soldier creature with indestructible that's still a planeswalker. Prevent all damage that would be dealt to him this turn.
	 * 0: You get an emblem with "As long as you control a ~ planeswalker, you can't lose the game and your opponents can't win the game." */

	check_legend_rule(player, card, event);

  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int loyalty = count_counters(player, card, COUNTER_LOYALTY);

	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_PERMANENT);
	  td.preferred_controller = 1-player;

	  enum
	  {
		CHOICE_PREVENT_DAMAGE = 1,
		CHOICE_ANIMATE = 2,
		CHOICE_EMBLEM = 3
	  } choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Prevent damage", 	can_target(&td),	(get_highest_power(1-player )*2 - loyalty + 3),												1,
						"Animate", 			1,					loyalty*2,																					0,
						"Gideon's emblem", 	1,					check_battlefield_for_id(player, CARD_ID_GIDEON_OF_THE_TRIALS_EMBLEM) ? -1 : loyalty*3,		0);

	  if (event == EVENT_CAN_ACTIVATE)
		{
		  if (!choice)
			return 0;
		}
	  else if (event == EVENT_ACTIVATE)
		{
		  instance->number_of_targets = 0;
		  if (choice == CHOICE_PREVENT_DAMAGE)
			pick_target(&td, "TARGET_PERMANENT");
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		{
		  switch (choice)
			{
			  case CHOICE_PREVENT_DAMAGE:
				if (valid_target(&td))
				  {
					alternate_legacy_text(1, instance->parent_controller,
										  create_targetted_legacy_effect(player, card, &effect_prevent_damage_from_until_my_next_turn,
																		 instance->targets[0].player, instance->targets[0].card));
					if (IS_AI(player) && is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE))
					  ai_modifier += get_power(instance->targets[0].player, instance->targets[0].card) * 12;
				  }
				break;

			  case CHOICE_ANIMATE:
				  ;int p = instance->parent_controller, c = instance->parent_card;
					if (in_play(p, c))
					{
					  get_card_instance(p, prevent_all_damage_to_target(p, c, p, c, 1))->token_status |= STATUS_INVISIBLE_FX;
					  alternate_legacy_text(3, p, animate_self(p, c, 4,4, 0,SP_KEYWORD_INDESTRUCTIBLE, 0, 0));
					}

				break;

			  case CHOICE_EMBLEM:
				{
				  generate_reserved_token_by_id(player, CARD_ID_GIDEON_OF_THE_TRIALS_EMBLEM);
				  break;
				}
			}
		}
	}

	has_subtype_if_animated_self(player, card, event, SUBTYPE_HUMAN);
	has_subtype_if_animated_self(player, card, event, SUBTYPE_SOLDIER);

  return planeswalker(player, card, event, 3);
}

/* Gideon's Intervention	|2|W|W //remain
 * Enchantment
 * As ~ enters the battlefield, choose a card name.
 * Your opponents can't cast spells with the chosen name.
 * Prevent all damage that would be dealt to you and permanents you control by sources with the chosen name. */

int card_glory_bound_initiate(int player, int card, event_t event){
	/* Glory-Bound Initiate	|1|W
	 * Creature - Human Warrior 3/1
	 * You may exert ~ as it attacks. When you do, it gets +1/+3 and gains lifelink until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);

	if ( event == EVENT_DAT_ABILITY) {
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 1, 3, 0, SP_KEYWORD_LIFELINK));
		}
	}
	return 0;
}

int card_gust_walker(int player, int card, event_t event){
	/* Gust Walker	|1|W
	 * Creature - Human Wizard 2/2
	 * You may exert ~ as it attacks. When you do, it gets +1/+1 and gains flying until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);

	if ( event == EVENT_DAT_ABILITY) {
	     int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		 if(exerted){
	         alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 1, 1, KEYWORD_FLYING, 0));
		}
	}

	return 0;
}

// Impeccable Timing => kaladesh.c

int card_in_oketras_name(int player, int card, event_t event)
{
  /* In Oketra's Name	|1|W
   * Instant
   * Zombies you control get +2/+1 until end of turn. Other creatures you control get +1/+1 until end of turn. */

  if (event == EVENT_RESOLVE_SPELL)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "");
	  test.subtype = SUBTYPE_ZOMBIE;
	  pump_creatures_until_eot(player, card, player, 1, 2,1, 0,0, &test);

	  test.subtype_flag = DOESNT_MATCH;
	  pump_creatures_until_eot(player, card, player, 2, 1,1, 0,0, &test);

	  kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

// Mighty Leap => m11.c

int card_oketra_the_true(int player, int card, event_t event)
{
  /* Oketra the True	|3|W
   * Legendary Creature - God 3/6
   * Double strike, indestructible
   * ~ can't attack or block unless you control at least three other creatures.
   * |3|W: Create a 1/1 |Swhite Warrior creature token with vigilance. */

  check_legend_rule(player, card, event);

  indestructible(player, card, event);

  if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
	  && !(is_humiliated(player, card, AL_STATIC))
	  && count_permanents_by_type(player, TYPE_CREATURE) <= 3)
	event_result = 1;

  if (event == EVENT_ABILITIES && affect_me(player, card)
	  && !(is_humiliated(player, card, AL_STATIC))
	  && count_permanents_by_type(player, TYPE_CREATURE) <= 3)
	cannot_block(player, card, event);

  if (event == EVENT_RESOLVE_ACTIVATION)
	vigilant_white_warriors(player, card, 1);

  return generic_activated_ability(player, card, event, GAA_NONE, MANACOST_XW(3, 1), 0, NULL, NULL);
}

int card_oketras_attendant(int player, int card, event_t event)
{
  /* Oketra's Attendant	|3|W|W
   * Creature - Bird Soldier 3/3
   * Flying
   * Cycling |2
   * Embalm |3|W|W */

  if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

  return embalm(player, card, event, CARD_ID_OKETRAS_ATTENDANT, MANACOST_XW(3, 2));
}

int card_protection_of_the_hekma(int player, int card, event_t event)
{
  /* Protection of the Hekma	|4|W
   * Enchantment
   * If a source an opponent controls would deal damage to you, prevent 1 of that damage. */

  card_instance_t* damage = damage_being_prevented(event);
  if (damage && damage->damage_target_player == player && damage->damage_target_card == -1
	  && damage->damage_source_player == 1-player
	  && !(is_humiliated(player, card, AL_STATIC)))
	prevent_damage(affected_card_controller, affected_card, 1);

  return global_enchantment(player, card, event);
}

int card_regal_caracal(int player, int card, event_t event)
{
  /* Regal Caracal	|3|W|W
   * Creature - Cat 3/3
   * Other Cats you control get +1/+1 and have lifelink.
   * When ~ enters the battlefield, create two 1/1 |Swhite Cat creature tokens with lifelink. */

  boost_subtype(player, card, event, SUBTYPE_CAT, 1,1, 0,SP_KEYWORD_LIFELINK, BCT_CONTROLLER_ONLY);

  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY)
	{
	  token_generation_t token;
	  default_token_definition(player, card, CARD_ID_CAT, &token);
	  token.qty = 2;
	  token.pow = 1;
	  token.tou = 1;
	  token.s_key_plus = SP_KEYWORD_LIFELINK;
	  generate_token(&token);
	}
  return 0;
}

// Renewed Faith => onslaught.c

int card_rhet_crop_spearmaster(int player, int card, event_t event){
	/* Rhet-Crop Spearmaster	|2|W
	 * Creature - Human Warrior 3/1
	 * You may exert ~ as it attacks. When you do, it gets +1/+0 and gains first strike until end of turn. */

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && current_turn == player ){
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	    check_abilities_power += 1;
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);

	if ( event == EVENT_DAT_ABILITY) {
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 1, 0, KEYWORD_FIRST_STRIKE, 0));
		}
	}
	return 0;
}

int card_sacred_cat(int player, int card, event_t event)
{
  /* Sacred Cat	|W
   * Creature - Cat 1/1
   * Lifelink
   * Embalm |W */

  lifelink(player, card, event);

  return embalm(player, card, event, CARD_ID_SACRED_CAT, MANACOST_W(1));
}

/* Seraph of the Suns	|5|W|W	=>scars_of_mirrodin.c:card_darksteel_myr 0x200422e
 * Creature - Angel 4/4
 * Flying
 * Indestructible */

int card_sparring_mummy(int player, int card, event_t event)
{
  /* Sparring Mummy	|3|W
   * Creature - Zombie 3/3
   * When ~ enters the battlefield, untap target creature. */

  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY)
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE);
	  td.preferred_controller = player;
	  td.allow_cancel = 0;

	  card_instance_t* inst = get_card_instance(player, card);

	  if (can_target(&td) && pick_target(&td, "TARGET_CREATURE"))
		untap_card(inst->targets[0].player, inst->targets[0].card);

	  cancel = 0;
	  inst->number_of_targets = 0;
	}

  return 0;
}

int card_supply_caravan(int player, int card, event_t event){
	/* Supply Caravan	|4|W
	 * Creature - Camel 3/5
	 * When ~ enters the battlefield, if you control a tapped creature, create a 1/1 |Swhite Warrior creature token with vigilance. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
	  test_definition_t test;
	  default_test_definition(&test, TYPE_CREATURE);
	  test.color_flag = DOESNT_MATCH;
      test.state = STATE_TAPPED;
	  if (check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test))
		  vigilant_white_warriors(player, card, 1);
	}

  return 0;
}

int card_tah_crop_elite(int player, int card, event_t event){
	/* Tah-Crop Elite	|3|W
	 * Creature - Bird Warrior 2/2
	 * Flying
	 * You may exert ~ as it attacks. When you do, creatures you control get +1/+1 until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);

	if ( event == EVENT_DAT_ABILITY) {
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        pump_creatures_until_eot(player, card, player, 1, 1, 1, 0, 0, NULL);
		}
	}
	return 0;
}

/* Those Who Serve	|2|W	0x401000
 * Creature - Zombie 2/4 */

 /*static void exile_blocked_zombie(int player, int card, int t_player, int t_card)
{
  if (has_subtype(t_player, t_card, SUBTYPE_ZOMBIE)){
	    kill_card(inst->targets[0].player, inst->targets[0].card, KILL_EXILE);
	  }
}*/

 /*int card_time_to_reflect(int player, int card, event_t event){//in progress
	 * Time to Reflect	|W
	 * Instant
	 * Exile target creature that blocked or was blocked by a Zombie this turn.

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = (int32_t);
	td.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			for_each_creature_blocking_me(instance->targets[0].player, instance->targets[0].card, exile_blocked_zombie,
											instance->targets[0].player, instance->targets[0].card);
			for_each_creature_blocked_by_me(instance->targets[0].player, instance->targets[0].card, exile_blocked_zombie,
											instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature blocking or was blocked by a Zombie.", 1, NULL);
}*/

int card_trial_of_solidarity(int player, int card, event_t event){
	/* Trial of Solidarity	|2|W
	 * Enchantment
	 * When ~ enters the battlefield, creatures you control get +2/+1 and gain vigilance until end of turn.
	 * When a Cartouche enters the battlefield under your control, return ~ to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		pump_subtype_until_eot(player, card, player, -1, 2, 1, 0, SP_KEYWORD_VIGILANCE);
	}

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ENCHANTMENT);
		test.subtype = SUBTYPE_CARTOUCHE;

		if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			bounce_permanent(player, card);
		}
	}

	return global_enchantment(player, card, event);
}

int card_trueheart_duelist(int player, int card, event_t event){
	/* Trueheart Duelist	|1|W
	 * Creature - Human Warrior 2/2
	 * ~ can block an additional creature each combat.
	 * Embalm |2|W */

    creature_can_block_additional(player, card, event, 1);

 return embalm(player, card, event, CARD_ID_TRUEHEART_DUELIST, MANACOST_XW(2, 1));
}

int card_unwavering_initiate(int player, int card, event_t event){
	/* Unwavering Initiate	|2|W
	 * Creature - Human Warrior 3/2
	 * Vigilance
	 * Embalm |4|W */

    vigilance(player, card, event);
 return embalm(player, card, event, CARD_ID_UNWAVERING_INITIATE, MANACOST_XW(4, 1));
}

int card_vizier_of_deferment(int player, int card, event_t event){
	/* Vizier of Deferment	|2|W
	 * Creature - Human Cleric 2/2
	 * Flash
	 * When ~ enters the battlefield, you may exile target creature if it attacked or blocked this turn.
	 Return that card to the battlefield under its owner's control at the beginning of the next end step. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_ETB_ABILITY ){
			if( can_target(&td) && new_pick_target(&td, "Select target creature, if it attacked or blocked this turn remove it until eot.", 0, GS_LITERAL_PROMPT) ){
				if( get_card_instance(current_turn, instance->targets[0].card)->state & (STATE_ATTACKING | STATE_ATTACKED | STATE_BLOCKED | STATE_BLOCKING) ){
		           remove_until_eot(current_turn, card, instance->targets[0].player, instance->targets[0].card);
				}
				if( get_card_instance(1-current_turn, instance->targets[0].card)->state & (STATE_ATTACKING | STATE_ATTACKED | STATE_BLOCKED | STATE_BLOCKING) ){
					remove_until_eot(1-current_turn, card, instance->targets[0].player, instance->targets[0].card);
				}
			}
     instance->number_of_targets = 0;
	}

  return flash(player, card, event);
}

int card_vizier_of_remedies(int player, int card, event_t event){
	/* Vizier of Remedies	|1|W
	 * Creature - Human Cleric 2/1
	 * If one or more -1/-1 counters would be put on a creature you control, that many -1/-1 counters minus one are put on it instead. */

    // the true code is in "counters.c"
    return 0;
}

int card_winged_shepherd(int player, int card, event_t event){
	/* Winged Shepherd	|5|W
	 * Creature - Angel 3/3
	 * Flying, vigilance
	 * Cycling |W */

   vigilance(player, card, event);

   if (IS_ACTIVATING_FROM_HAND(event))
      return cycling(player, card, event, MANACOST_W(1));

   return 0;
}

// Ancient Crab => vanilla, first printed in OGW

/* Angler Drake	|4|U|U	=>return_to_ravnica.c:card_voidwielder 0x2007596
 * Creature - Drake 4/4
 * Flying
 * When ~ enters the battlefield, you may return target creature to its owner's hand. */

int card_as_foretold(int player, int card, event_t event){
	/* As Foretold	|2|U
	 * Enchantment
	 * At the beginning of your upkeep, put a time counter on ~.
	 * Once each turn, you may pay |0 rather than pay the mana cost for a spell you cast with converted mana cost X or less, where X is the number of time counters on ~. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY )
		add_counter(player, card, player, card, COUNTER_TIME);

	if( event == EVENT_CAN_ACTIVATE ){
		int i;
		int result = 0;
		for(i=0; i<active_cards_count[player]; i++){
			if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) && (get_cmc(player, i) <= count_counters(player, card, COUNTER_TIME)) && get_card_instance(player, card)->targets[3].player != 66 ){
				int tr = can_legally_play_card_in_hand(player, i);
				if( tr ){
					if( tr == 99 && (is_what(player, i, TYPE_INTERRUPT) || is_what(player, i, TYPE_INTERRUPT|TYPE_CREATURE)) ){
						return 99;
					}
					if( tr == 1 && (is_what(player, i, TYPE_INSTANT) || can_sorcery_be_played(player, event)) ){
						return 1;
					}
					if( tr == 1 && (is_what(player, i, TYPE_CREATURE) || can_sorcery_be_played(player, event) || flash(player, i, event)) ){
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
			if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) && (get_cmc(player, i) <= count_counters(player, card, COUNTER_TIME)) && get_card_instance(player, card)->targets[3].player != 66 ){
				int tr = can_legally_play_card_in_hand(player, i);
				if( tr ){
					if( tr == 99 && (is_what(player, i, TYPE_INTERRUPT) || is_what(player, i, TYPE_INTERRUPT|TYPE_CREATURE)) ){
						playable[0][pc] = get_card_instance(player, i)->internal_card_id;
						playable[1][pc] = i;
						pc++;
					}
					else if( tr == 1 && (is_what(player, i, TYPE_INSTANT) || can_sorcery_be_played(player, event)) ){
						playable[0][pc] = get_card_instance(player, i)->internal_card_id;
						playable[1][pc] = i;
						pc++;
					}
					else if( tr == 1 && (is_what(player, i, TYPE_CREATURE) || can_sorcery_be_played(player, event) || flash(player, i, event)) ){
						playable[0][pc] = get_card_instance(player, i)->internal_card_id;
						playable[1][pc] = i;
						pc++;
					}
				}
			}
		}

		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a spell to cast.");
		this_test.type_flag = DOESNT_MATCH;
		//		this_test.cmc = count_counters(player, card, COUNTER_TIME)+1;
		//		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_CMC, -1, &this_test);
		if( selected != -1 ){
			play_card_in_hand_for_free(player, playable[1][selected]);
			cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
			get_card_instance(player, card)->targets[3].player = 66;
		}
		else{
			spell_fizzled = 1;
			return 0;
		}
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->targets[3].player = 0;
	}

	return global_enchantment(player, card, event);
}

int card_aven_initiate(int player, int card, event_t event){
	/* Aven Initiate	|3|U
	 * Creature - Bird Warrior 3/2
	 * Flying
	 * Embalm |6|U */

 return embalm(player, card, event, CARD_ID_AVEN_INITIATE, MANACOST_XU(6, 1));
 }

// Cancel => unlimited.c:card_counterspell(), first printed in TSP

int card_cartouche_of_knowledge(int player, int card, event_t event){
	/* Cartouche of Knowledge	|1|U
	 * Enchantment - Aura Cartouche
	 * Enchant creature you control
	 * When ~ enters the battlefield, draw a card.
	 * Enchanted creature gets +1/+1 and has flying. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}

	if( !IS_AURA_EVENT(player, card, event) )
		return 0;

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, KEYWORD_FLYING, 0);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;

	return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_censor(int player, int card, event_t event){
	/* Censor	|1|U
	 * Instant
	 * Counter target spell unless its controller pays |1.
	 * Cycling |U */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_U(1));

 return card_force_spike(player, card, event);
}

int card_tome_scour(int player, int card, event_t event);
int card_compelling_argument(int player, int card, event_t event){
	/* Compelling Argument	|1|U
	 * Sorcery
	 * Target player puts the top five cards of their library into their graveyard.
	 * Cycling |U */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_U(1));

 return card_tome_scour(player, card, event);
}

int card_cryptic_serpent(int player, int card, event_t event){
	/* Cryptic Serpent	|5|U|U
	 * Creature - Serpent 6/5
	 * This spell costs |1 less to cast for each instant and sorcery card in your graveyard. */

	if (event == EVENT_MODIFY_COST)
		COST_COLORLESS -= count_graveyard_by_type(player, TYPE_SPELL);

	return 0;
}

int card_curator_of_mysteries(int player, int card, event_t event){
	/* Curator of Mysteries	|2|U|U
	 * Creature - Sphinx 4/4
	 * Flying
	 * Whenever you cycle or discard another card, scry 1.
	 * Cycling |U */

	/*The abilities are identical so no need to check also cycle according to: 4/18/2017  An ability that triggers whenever you "cycle or discard" a card
	 triggers only once if you cycle a card. The ability "Whenever you discard a card" is functionally identical to this ability; cycling is mentioned for clarity. */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		scry(player, 1);
	}

  return cycling(player, card, event, MANACOST_U(1));
}

/* Decision Paralysis	|3|U	=>m12.c:card_frost_breath 0x2004035
 * Instant
 * Tap up to two target creatures. Those creatures don't untap during their controller's next untap step. */

int card_drake_haven(int player, int card, event_t event){
	/* Drake Haven	|2|U
	 * Enchantment
	 * Whenever you cycle or discard a card, you may pay |1. If you do, create a 2/2 |Sblue Drake creature token with flying. */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) &&
	    has_mana(player, COLOR_ANY, 1) ){
	    if( charge_mana(player, COLOR_COLORLESS, 1) ){
		    generate_token_by_id(player, card, CARD_ID_DRAKE);
	   }
    }
  return global_enchantment(player, card, event);
}

// Essence Scatter => legends.c:card_remove_soul(), first printed in M10

int card_into_the_void(int player, int card, event_t event);
int card_floodwaters(int player, int card, event_t event){
	/* Floodwaters	|4|U|U
	 * Sorcery
	 * Return up to two target creatures to their owners' hands.
	 * Cycling |2 */

    if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

 return card_into_the_void(player, card, event);
}

int card_galestrike(int player, int card, event_t event){
	/* Galestrike	|2|U
	 * Instant
	 * Return target tapped creature to its owner's hand.
	 * Draw a card. */

    if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_TAPPED;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target tapped creature.", 1, NULL);
}

/* Glyph Keeper	|3|U|U //remain
 * Creature - Sphinx 5/3
 * Flying
 * Whenever ~ becomes the target of a spell or ability for the first time each turn, counter that spell or ability.
 * Embalm |5|U|U */

int card_hekma_sentinels(int player, int card, event_t event){ //also code address for Shadowstorm Vizier add it
	/* Hekma Sentinels	|2|U
	 * Creature - Human Cleric 2/3
	 * Whenever you cycle or discard a card, ~ gets +1/+1 until end of turn. */

     if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		pump_until_eot_merge_previous(player, card, player, card, 1, 1);
	 }
 return 0;
}

int card_hieroglyphic_illumination(int player, int card, event_t event){
	/* Hieroglyphic Illumination	|3|U
	 * Instant
	 * Draw two cards.
	 * Cycling |U */

    if (IS_ACTIVATING_FROM_HAND(event))
		return cycling(player, card, event, MANACOST_U(1));

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

 return basic_spell(player, card, event);
}

/* Illusory Wrappings	|2|U => Reduce in Stature aswan
 * Enchantment - Aura
 * Enchant creature
 * Enchanted creature has base power and toughness 0/2. */

int card_kefnet_the_mindful(int player, int card, event_t event){
	/* Kefnet the Mindful	|2|U
	 * Legendary Creature - God 5/5
	 * Flying, indestructible
	 * ~ can't attack or block unless you have seven or more cards in hand.
	 * |3|U: Draw a card, then you may return a land you control to its owner's hand. */

   check_legend_rule(player, card, event);

   indestructible(player, card, event);

   if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
	  && (hand_count[player] < 7)
	  && !(is_humiliated(player, card, AL_STATIC)))
	  event_result = 1;

   if (event == EVENT_ABILITIES && affect_me(player, card)
	  && (hand_count[player] < 7)
	  && !(is_humiliated(player, card, AL_STATIC)))
	  cannot_block(player, card, event);

      target_definition_t td;
      default_target_definition(player, card, &td, TYPE_LAND);
      td.allowed_controller = td.preferred_controller = player;

	  card_instance_t *instance = get_card_instance(player, card);

   if (event == EVENT_RESOLVE_ACTIVATION){
	    draw_a_card(player);
        if( can_target(&td) ){
			if( new_pick_target(&td, "Select a land you control to return to your hand.", 0, GS_LITERAL_PROMPT) ){
				bounce_permanent(player, instance->targets[0].card);
			}
		}
   }

  return generic_activated_ability(player, card, event, 0, MANACOST_XU(3, 1), 0, NULL, NULL);
}

int card_labyrinth_guardian(int player, int card, event_t event){
	/* Labyrinth Guardian	|1|U
	 * Creature - Illusion Warrior 2/3
	 * When ~ becomes the target of a spell, sacrifice it.
	 * Embalm |3|U */

   if (event == EVENT_GRAVEYARD_ABILITY || event == EVENT_PAY_FLASHBACK_COSTS || event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY){
       return embalm(player, card, event, CARD_ID_LABYRINTH_GUARDIAN, MANACOST_XU(3, 1));
   }

 return card_skulking_ghost(player, card, event);
}

int card_lay_claim(int player, int card, event_t event){
	/* Lay Claim	|5|U|U
	 * Enchantment - Aura
	 * Enchant permanent
	 * You control enchanted permanent.
	 * Cycling |2 */

  if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

  return card_confiscate(player, card, event);
}

int card_naga_oracle(int player, int card, event_t event){
	/* Naga Oracle	|3|U
	 * Creature - Naga Cleric 2/4
	 * When ~ enters the battlefield, look at the top three cards of your library.
	   Put any number of them into your graveyard and the rest back on top of your library in any order. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int amount = MIN(3, count_deck(player));
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put into your graveyard.");
		this_test.no_shuffle = 1;
		while( amount ){
				this_test.create_minideck = amount;
				if( new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_GRAVE, 0, AI_MIN_VALUE, &this_test) >= 0 ){
					amount--;
				}
				else{
					break;
				}
		}
		if( amount > 1 ){
			rearrange_top_x(player, player, amount);
		}
     }

 return 0;
}

int card_new_perspectives(int player, int card, event_t event){
	/* New Perspectives	|5|U
	 * CARD_ID_NEW_PERSPECTIVES
	 * Enchantment
	 * When ~ enters the battlefield, draw three cards.
	 * As long as you have seven or more cards in hand, you may pay |0 rather than pay cycling costs. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 3);
	}
    return global_enchantment(player, card, event);
}

static int effect_open_into_wonder(int player, int card, event_t event)
{
  if (IS_DDBM_EVENT(event))
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int packets;
	  if (instance->damage_target_card >= 0 && !(is_humiliated(instance->damage_target_player, instance->damage_target_card, AL_TRIG))
		  && (packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER)))
		draw_cards(player, packets);
	}

  if (event == EVENT_CLEANUP || event == EVENT_SHOULD_AI_PLAY)
	kill_card(player, card, KILL_EXILE);

  return 0;
}

int card_open_into_wonder(int player, int card, event_t event){
	/* Open into Wonder	|X|U|U
	 * Sorcery
	 * X target creatures can't be blocked this turn. Until end of turn, those creatures gain "Whenever this creature deals combat damage to a player, draw a card." */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int trgs = 0;
		instance->number_of_targets = 0;
		while( has_mana(player, COLOR_COLORLESS, trgs) && can_target(&td) ){
				if( new_pick_target(&td, "TARGET_CREATURE", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		if( trgs > 0 ){
			int i;
			for(i=0; i<trgs; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
			if( spell_fizzled != 1 ){
				instance->info_slot = x_value;
			    if( trgs < x_value){
				    spell_fizzled = 1;
			    }
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->info_slot; i++){
			if( validate_target(player, card, &td, i) ){
				alternate_legacy_text(1, player, pump_ability_until_eot(player, card, instance->targets[i].player, instance->targets[i].card,
										0, 0, 0, SP_KEYWORD_UNBLOCKABLE));
				alternate_legacy_text(2, player, create_targetted_legacy_effect(player, card, &effect_open_into_wonder,
				                       instance->targets[i].player, instance->targets[i].card));
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_pull_from_tomorrow(int player, int card, event_t event){
	/* Pull from Tomorrow	|X|U|U
	 * Instant
	 * Draw X cards, then discard a card. */

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		draw_cards(player, instance->info_slot);
		discard(player, 0, player);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_river_serpent(int player, int card, event_t event){
	/* River Serpent	|5|U
	 * Creature - Serpent 5/5
	 * ~ can't attack unless there are five or more cards in your graveyard.
	 * Cycling |U */

  if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC))
	  && !(count_graveyard(player) >= 5))
    event_result = 1;

  return cycling(player, card, event, MANACOST_U(1));
}

static int iid_has_cycling(int iid, intptr_t me, int player, int card){
	if( cards_data[iid].cc[2] == 4 ){
		return 1;
	}
	return 0;
}

int card_sacred_excavation(int player, int card, event_t event){
	/* Sacred Excavation	|3|U
	 * Sorcery
	 * Return up to two target cards with cycling from your graveyard to your hand. */

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ANY, "Select a card with Cycling.");
	this_test.special_selection_function = iid_has_cycling;

	return spell_return_up_to_n_target_cards_from_your_graveyard_to_your_hand(player, card, event, 2, &this_test, 0);
}

int card_scribe_of_the_mindful(int player, int card, event_t event){
	/* Scribe of the Mindful	|2|U
	 * Creature - Human Cleric 2/2
	 * |1, |T, Sacrifice ~: Return target instant or sorcery card from your graveyard to your hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
	}

    return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_LITERAL_PROMPT,
	                                                        MANACOST_X(1), 0, NULL, NULL, 0, &this_test, GS_GRAVE_RECYCLER);
}

int card_seeker_of_insight(int player, int card, event_t event){
	/* Seeker of Insight	|1|U
	 * Creature - Human Wizard 1/3
	 * |T: Draw a card, then discard a card. Activate this ability only if you've cast a noncreature spell this turn. */

   if (event == EVENT_RESOLVE_ACTIVATION){
	   draw_cards(player, 1);
       discard(player, 0, player);
   }

  int rval = generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);

  if (event == EVENT_CAN_ACTIVATE && rval && get_specific_storm_count(player) <= get_stormcreature_count(player))
	return 0;

  return rval;
}

/* Shimmerscale Drake	|4|U = 200f76e Barkhide Mauler
 * Creature - Drake 3/4
 * Flying
 * Cycling |2 */

/* Slither Blade	|U	=>avacyn_restored.c:card_latch_seeker 0x2005b0b
 * Creature - Naga Rogue 1/2
 * ~ can't be blocked. */

int card_tah_crop_skirmisher(int player, int card, event_t event){
	/* Tah-Crop Skirmisher	|1|U
	 * Creature - Naga Warrior 2/1
	 * Embalm |3|U */

    return embalm(player, card, event, CARD_ID_TAH_CROP_SKIRMISHER, MANACOST_XU(3, 1));
}

int card_trial_of_knowledge(int player, int card, event_t event){
	/* Trial of Knowledge	|3|U
	 * Enchantment
	 * When ~ enters the battlefield, draw three cards, then discard a card.
	 * When a Cartouche enters the battlefield under your control, return ~ to its owner's hand. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 3);
		discard(player, 0, player);
	}

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ENCHANTMENT);
		test.subtype = SUBTYPE_CARTOUCHE;

	if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			bounce_permanent(player, card);
		}
	}
	return global_enchantment(player, card, event);
}

int card_vizier_of_many_faces(int player, int card, event_t event){
	/* Vizier of Many Faces	|2|U|U
	 * Creature - Shapeshifter Cleric 0/0
	 * You may have ~ enter the battlefield as a copy of any creature on the battlefield, except if ~ was embalmed,
	   the token has no mana cost, it's |Swhite, and it's a Zombie in addition to its other types.
	 * Embalm |3|U|U */

	  if( enters_the_battlefield_as_copy_of_any_creature(player, card, event)){
			   if (check_special_flags3(player, card, SF3_EMBALMED_OR_ETERNALIZED)){
			       get_card_instance(player, card)->initial_color = COLOR_TEST_WHITE;
			   }
      }

   return embalm(player, card, event, CARD_ID_VIZIER_OF_MANY_FACES, MANACOST_XU(3, 2));
}

int card_vizier_of_tumbling_sands(int player, int card, event_t event){
	/* Vizier of Tumbling Sands	|2|U
	 * Creature - Human Cleric 1/3
	 * |T: Untap another target permanent.
	 * Cycling |1|U
	 * When you cycle ~, untap target permanent. */

   if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
        target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target permanent to untap.", 0, GS_LITERAL_PROMPT) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

    if( IS_GAA_EVENT(event) ){

    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_PERMANENT);
    td.special = TARGET_SPECIAL_NOT_ME;

    if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  untap_card(instance->targets[0].player, instance->targets[0].card);
	}

    return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST0, 0,
	                                  &td, "Select another target permanent to untap.");
	}
	return cycling(player, card, event, MANACOST_XU(1, 1));
}

int card_winds_of_rebuke(int player, int card, event_t event){
	/* Winds of Rebuke	|1|U
	 * Instant
	 * Return target nonland permanent to its owner's hand. Each player puts the top two cards of their library into their graveyard. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			APNAP(p, {mill(p, 2);};);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent to bounce.", 1, NULL);
}

int card_zenith_seeker(int player, int card, event_t event){
	/* Zenith Seeker	|3|U
	 * Creature - Bird Wizard 2/2
	 * Flying
	 * Whenever you cycle or discard a card, target creature gains flying until end of turn. */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		 target_definition_t td;
	     default_target_definition(player, card, &td, TYPE_CREATURE);
	     td.allow_cancel = 0;

	     card_instance_t* instance = get_card_instance(player, card);
	     instance->number_of_targets = 0;
	     if (can_target(&td) && pick_target(&td, "TARGET_CREATURE"))
			 pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_FLYING, 0);
	}

 return 0;
}

int card_arcfiend_of_ifnir(int player, int card, event_t event){
	/* Archfiend of Ifnir	|3|B|B
	 * Creature - Demon 5/4
	 * Flying
	 * Whenever you cycle or discard another card, put a -1/-1 counter on each creature your opponents control.
	 * Cycling |2 */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		manipulate_type(player, card, 1-player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_M1_M1, 1));
	}

    return cycling(player, card, event, MANACOST_X(2));
}

int card_baleful_ammit(int player, int card, event_t event){
	/* Baleful Ammit	|2|B
	 * Creature - Crocodile Demon 4/3
	 * Lifelink
	 * When ~ enters the battlefield, put a -1/-1 counter on target creature you control. */

    lifelink(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_blighted_bat(int player, int card, event_t event){
	/* Blighted Bat	|2|B
	 * Creature - Zombie Bat 2/1
	 * Flying
	 * |1: ~ gains haste until end of turn. */

 return generic_shade(player, card, event, 0, MANACOST_X(1), 0, 0, 0, SP_KEYWORD_HASTE);
}

int card_bone_picker(int player, int card, event_t event){
	/* Bone Picker	|3|B
	 * Creature - Bird 3/2
	 * This spell costs |3 less to cast if a creature died this turn.
	 * Flying, deathtouch */

    deathtouch(player, card, event);

	if( event == EVENT_MODIFY_COST ){
		if( morbid() ){
			COST_COLORLESS -= 3;
		}
	}
    return 0;
}

int card_bontu_the_glorified(int player, int card, event_t event){
	/* Bontu the Glorified	|2|B
	 * Legendary Creature - God 4/6
	 * Menace, indestructible
	 * ~ can't attack or block unless a creature died under your control this turn.
	 * |1|B, Sacrifice another creature: Scry 1. Each opponent loses 1 life and you gain 1 life. */

     menace (player, card, event);
     indestructible(player, card, event);

	 if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
	       && !(is_humiliated(player, card, AL_STATIC))
	       && ! get_dead_count(player, (TYPE_CREATURE)) ) //counts owned not controlled creatures aswan
	     event_result = 1;

    if( event == EVENT_ABILITIES && affect_me(player, card)
	     && !(is_humiliated(player, card, AL_STATIC))
	     && ! get_dead_count(player, (TYPE_CREATURE)) ) //counts owned not controlled creatures
	     cannot_block(player, card, event);

	if (event == EVENT_RESOLVE_ACTIVATION){
		scry(player, 1);
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

    return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE|GAA_NOT_ME_AS_TARGET, MANACOST_XB(1,1), 0, NULL, NULL);
}

int card_cartouche_of_ambition(int player, int card, event_t event){
	/* Cartouche of Ambition	|2|B
	 * Enchantment - Aura Cartouche
	 * Enchant creature you control
	 * When ~ enters the battlefield, you may put a -1/-1 counter on target creature.
	 * Enchanted creature gets +1/+1 and has lifelink. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_OPTIONAL);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.preferred_controller = player;

		card_instance_t* instance = get_card_instance(player, card);

	if( can_target(&td) && new_pick_target(&td, "Select target creature to put a -1/-1 counter.", 0, GS_LITERAL_PROMPT) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;
	}

  if( !IS_AURA_EVENT(player, card, event) )
	return 0;

  attached_gets_pt(player, card, event, 1, 1);
  attached_gets_kw(player, card, event, 0, SP_KEYWORD_LIFELINK);

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.allowed_controller = player;

  return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_cruel_reality(int player, int card, event_t event){
	/* Cruel Reality	|5|B|B
	 * Enchantment - Aura Curse
	 * Enchant player
	 * At the beginning of enchanted player's upkeep, that player sacrifices a creature or planeswalker. If the player can't, they lose 5 life. */

    if( in_play(player, card) && get_card_instance(player, card)->targets[0].player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		upkeep_trigger_ability(player, card, event, instance->targets[0].player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select a creature or planeswalker to sacrifice.");
			int sac = new_sacrifice(player, card, instance->targets[0].player, SAC_NO_CANCEL | SAC_CAUSED, &test);
			if( ! sac){
				lose_life(instance->targets[0].player, 5);
			}
		}

	}

	return curse(player, card, event);
}

/* Cursed Minotaur	|2|B      => Ripscale Predator 2009977
 * Creature - Zombie Minotaur 3/2
 * Menace */

int card_dispossess(int player, int card, event_t event){
	/* Dispossess	|2|B
	 * Sorcery
	 * Choose an artifact card name. Search target opponent's graveyard, hand, and library for any number of cards with the chosen name and exile them.
	   Then that player shuffles their library. */

 if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, 0);
  td.zone = TARGET_ZONE_PLAYERS;
  td.allowed_controller = 1-player;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  int csvid;
		  if (!IS_AI(player))
			csvid = choose_a_card("Choose an artifact card name.", -1, TYPE_ARTIFACT);
		  else
			{
			  /* In keeping with the usual cheating ways here, pick the first creature card in target's library.  If none there, first in graveyard. */
			  int iid = -1;
			  int i;
			  for (i = 0; i < 500 && deck_ptr[1-player][i] != -1; ++i)
				if (is_what(-1, deck_ptr[1-player][i], TYPE_ARTIFACT))
				  {
					iid = deck_ptr[1-player][i];
					break;
				  }

			  if (iid == -1)
				{
				  const int* gy = get_grave(1-player);
				  for (i = 0; i < 500 && gy[i] != -1; ++i)
					if (is_what(-1, gy[i], TYPE_ARTIFACT))
					  {
						iid = gy[i];
						break;
					  }
				}

			  if (iid == -1)
				{
				  csvid = CARD_ID_SOL_RING;	// for lack of anything better - no artifacts in lib or gy
				  if (player == AI)
					ai_modifier -= 100;
				}
			  else
				{
				  csvid = cards_data[iid].id;
				  if (player == AI)
					ai_modifier += 100;	// So it casts it at all
				}

			  csvid = cards_data[iid].id;

			  DIALOG(player, card, EVENT_ACTIVATE,
					 DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_SMALLCARD_ID(iid),
					 get_card_name_by_id(csvid), 1, 1);
			}

		  lobotomy_effect(player, 1-player, csvid, -1, 0);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, "TARGET_OPPONENT", 1, NULL);
}

int card_doomed_dissenter(int player, int card, event_t event){
	/* Doomed Dissenter	|1|B
	 * Creature - Human 1/1
	 * When ~ dies, create a 2/2 |Sblack Zombie creature token. */

    if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
	    generate_token_by_id(player, card, CARD_ID_ZOMBIE);
	}

	return 0;
}

int card_dread_wanderer(int player, int card, event_t event){
	/* Dread Wanderer	|B
	 * Creature - Zombie Jackal 2/1
	 * ~ enters the battlefield tapped.
	 * |2|B: Return ~ from your graveyard to the battlefield. Activate this ability only any time you could cast a sorcery and only if you have one or fewer cards in hand. */

   comes_into_play_tapped(player, card, event);

	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XB(2, 1)) && can_sorcery_be_played(player, event) ){
		if( hand_count[player] <= 1 ){
			return GA_RETURN_TO_PLAY_MODIFIED;
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi(player, MANACOST_XB(2, 1));
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

/* Dune Beetle	|1|B
 * Creature - Insect 1/4 */

int card_faith_of_the_devoted(int player, int card, event_t event){
	/* Faith of the Devoted	|2|B
	 * Enchantment
	 * Whenever you cycle or discard a card, you may pay |1. If you do, each opponent loses 2 life and you gain 2 life. */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) &&
	    has_mana(player, COLOR_ANY, 1) ){
	    if( charge_mana(player, COLOR_COLORLESS, 1) ){
			lose_life(1-player, 2);
			gain_life(player, 2);
		}
	}
	return global_enchantment(player, card, event);
}

/* Festering Mummy	|B	=>scars_of_mirrodin.c:card_necropede 0x2004337
 * Creature - Zombie 1/1
 * When ~ dies, you may put a -1/-1 counter on target creature. */

/* Final Reward	|4|B	=>oath_of_the_gatewatch.c:card_oblivion_strike 0x200e56c
 * Instant
 * Exile target creature. */

// Gravedigger => portal_1_2_3k.c

int card_grim_strider(int player, int card, event_t event){
	/* Grim Strider	|3|B
	 * Creature - Horror 6/6
	 * ~ gets -1/-1 for each card in your hand. */

	if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
			event_result -= hand_count[player];
		}
	}
	return 0;
}

int card_horror_of_the_broken_lands(int player, int card, event_t event){
	/* Horror of the Broken Lands	|4|B
	 * Creature - Horror 4/4
	 * Whenever you cycle or discard another card, ~ gets +2/+1 until end of turn.
	 * Cycling |B */

   if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		pump_until_eot_merge_previous(player, card, player, card, 2, 1);
	}

  return cycling(player, card, event, MANACOST_B(1));
}

int card_lay_bare_the_heart(int player, int card, event_t event){
	/* Lay Bare the Heart	|1|B
	 * Sorcery
	 * Target opponent reveals their hand. You choose a nonlegendary, nonland card from it. That player discards that card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			ec_definition_t ec;
			default_ec_definition(instance->targets[0].player, player, &ec);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a nonlegendary, nonland card.");
			this_test.type_flag = DOESNT_MATCH;
			this_test.subtype = SUBTYPE_LEGEND;
		    this_test.subtype_flag = DOESNT_MATCH;
			new_effect_coercion(&ec, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

int card_liliana_deaths_majesty(int player, int card, event_t event){
	/* Liliana, Death's Majesty	|3|B|B
	 * Legendary Planeswalker - Liliana (5)
	 * +1: Create a 2/2 |Sblack Zombie creature token. Put the top two cards of your library into your graveyard.
	 * -3: Return target creature card from your graveyard to the battlefield. That creature is a |Sblack Zombie in addition to its other colors and types.
	 * -7: Destroy all non-Zombie creatures. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_REANIMATE,
		CHOICE_WIPE,
	};

    //For ability 2 &test
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

    //for ability 3 &this_test
	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);
	this_test.subtype = SUBTYPE_ZOMBIE;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int leg2 = any_in_graveyard_by_type(player, TYPE_CREATURE);
		int ab3 = (check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test) - check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &this_test))*3;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Make a token & self-mill", 	1,		5, 			+1,
							"Reanimate", 					leg2,		8, 			-3,
							"Destroy all non-Zombies", 		1, 		ab3, 		-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_REANIMATE ){
			generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			token.pow = token.tou = 2;
			token.color_forced = COLOR_TEST_BLACK;
			generate_token(&token);
			mill(player, 2);
		}

		if( choice == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}

		if( choice == CHOICE_WIPE ){
			this_test.subtype_flag = DOESNT_MATCH;
			new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
		}
	}

	return planeswalker(player, card, event, 5);
}


int card_lilianas_mastery(int player, int card, event_t event){
	/* Liliana's Mastery	|3|B|B
	 * Enchantment
	 * Zombies you control get +1/+1.
	 * When ~ enters the battlefield, create two 2/2 |Sblack Zombie creature tokens. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

    if (event == EVENT_ETB_ABILITY){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.qty = 2;
		generate_token(&token);
    }

   boost_creature_type(player, card, event, SUBTYPE_ZOMBIE, 1, 1, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

   return global_enchantment(player, card, event);
}

int card_lord_of_the_accursed(int player, int card, event_t event){
	/* Lord of the Accursed	|2|B
	 * Creature - Zombie 2/3
	 * Other Zombies you control get +1/+1.
	 * |1|B, |T: All Zombies gain menace until end of turn. */

    boost_creature_type(player, card, event, SUBTYPE_ZOMBIE, 1, 1, 0, BCT_CONTROLLER_ONLY );

	if( event == EVENT_RESOLVE_ACTIVATION){
		pump_subtype_until_eot(player, card, ANYBODY, SUBTYPE_ZOMBIE, 0, 0, 0, SP_KEYWORD_MENACE);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XB(1, 1), 0, NULL, NULL);
}

/* Miasmic Mummy	|1|B	=>dragons_of_tarkir.c:card_sibsig_icebreakers 0x200dae0
 * Creature - Zombie Jackal 2/2
 * When ~ enters the battlefield, each player discards a card. */

int card_nest_of_scarabs(int player, int card, event_t event){
	/* Nest of Scarabs	|2|B
	 * Enchantment
	 * Whenever you put one or more -1/-1 counters on a creature, create that many 1/1 |Sblack Insect creature tokens. */

  if( event == EVENT_COUNTERS && attacking_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		counters_added_type == COUNTER_M1_M1 && !(is_humiliated(player, card, AL_TRIG)) )
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_INSECT, &token);
		token.qty = counters_added;
		token.color_forced = COLOR_TEST_BLACK;
		generate_token(&token);
	}

  return global_enchantment(player, card, event);
}

/* Painful Lesson	|2|B	=>m11.c:card_sign_in_blood 0x2002505
 * Sorcery
 * Target player draws two cards and loses 2 life. */

int card_pitiless_vizier(int player, int card, event_t event){
	/* Pitiless Vizier	|3|B
	 * Creature - Minotaur Cleric 4/2
	 * Whenever you cycle or discard a card, ~ gains indestructible until end of turn. */

   if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
            pump_ability_until_eot(player, card, player, card, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}
	return 0;
}

static int plague_belcher_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_PLAGUE_BELCHER ){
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
						return 0;
					}
				}
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_PERMANENT);
				this_test.subtype = SUBTYPE_ZOMBIE;
				count_for_gfp_ability(player, card, event, player, 0, &this_test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			lose_life(1-player, 1);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_plague_belcher(int player, int card, event_t event){
	/* Plague Belcher	|2|B
	 * Creature - Zombie Beast 5/4
	 * Menace
	 * When ~ enters the battlefield, put two -1/-1 counters on target creature you control.
	 * Whenever another Zombie you control dies, each opponent loses 1 life. */

   menace (player, card, event);

   etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

   if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
		}
		instance->number_of_targets = 0;
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == plague_belcher_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &plague_belcher_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && !affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_ZOMBIE;
		this_test.not_me = 1;
		count_for_gfp_ability(player, card, event, player, 0, &this_test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			for(;amount>0;amount--)
				lose_life(1-player, 1);
		}
	}

	return 0;
}

int card_ruthless_sniper(int player, int card, event_t event){
	/* Ruthless Sniper	|B
	 * Creature - Human Archer 1/2
	 * Whenever you cycle or discard a card, you may pay |1. If you do, put a -1/-1 counter on target creature. */

    if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) &&
	    has_mana(player, COLOR_ANY, 1) )
	{
	    if( charge_mana(player, COLOR_COLORLESS, 1) ){
		   target_definition_t td;
	       default_target_definition(player, card, &td, TYPE_CREATURE);
	       td.preferred_controller = 1-player;
	       td.allow_cancel = 0;

	       card_instance_t* instance = get_card_instance(player, card);
	       instance->number_of_targets = 0;
	       if (can_target(&td) && pick_target(&td, "TARGET_CREATURE"))
			    add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
	   }
	}
	return 0;
}

int card_decompose(int player, int card, event_t event);
int card_scarab_feast(int player, int card, event_t event){
	/* Scarab Feast	|B
	 * Instant
	 * Exile up to three target cards from a single graveyard.
	 * Cycling |B */

  if (card_decompose(player, card, event))
	return 1;

  return cycling(player, card, event, MANACOST_B(1));
}

/* Shadow of the Grave	|1|B
 * Instant
 * Return to your hand all cards in your graveyard that you cycled or discarded this turn. */

int card_soulstinger(int player, int card, event_t event){
	/* Soulstinger	|3|B
	 * Creature - Scorpion Demon 4/5
	 * When ~ enters the battlefield, put two -1/-1 counters on target creature you control.
	 * When ~ dies, you may put a -1/-1 counter on target creature for each -1/-1 counter on ~. */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

   if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
		}
		instance->number_of_targets = 0;
	}

	if( this_dies_trigger(player, card, event, 2) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		card_instance_t *instance = get_card_instance( player, card );
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, count_minus1_minus1_counters(player, card));
		}
	}

	return 0;
}

int card_splendid_agony(int player, int card, event_t event){
	/* Splendid Agony	|2|B
	 * Instant
	 * Distribute two -1/-1 counters among one or two target creatures. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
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
					td2.zone = TARGET_ZONE_IN_PLAY;
					td2.required_type = TYPE_CREATURE;
			}
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td2.allow_cancel = 0;
			td2.who_chooses = attacking_card_controller;
		}

		instance->number_of_targets = 0;

		if( new_pick_target(&td2, "Select target creature for the first -1/-1 counter.", 0, 1 | GS_LITERAL_PROMPT) ){
				new_pick_target(&td2, "Select target creature for the second -1/-1 counter.", 1, 1 | GS_LITERAL_PROMPT);
		}

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}
	if( event == EVENT_RESOLVE_SPELL ){
		int i;
			for(i=0; i<2; i++){
				if( validate_target(player, card, &td2, i) ){
					add_minus1_minus1_counters(player, card, instance->targets[i].player, instance->targets[i].card, 1);
				}
			}
	 kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_stir_the_sands(int player, int card, event_t event){
	/* Stir the Sands	|4|B|B
	 * Sorcery
	 * Create three 2/2 |Sblack Zombie creature tokens.
	 * Cycling |3|B
	 * When you cycle ~, create a 2/2 |Sblack Zombie creature token. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XB(3, 1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
		generate_tokens_by_id(player, card, CARD_ID_ZOMBIE, 1);
	}

	if( IS_GS_EVENT(player, card, event) ){
	      if( event == EVENT_RESOLVE_SPELL ){
	          generate_tokens_by_id(player, card, CARD_ID_ZOMBIE, 3);
		      kill_card(player, card, KILL_DESTROY);
		  }
	  return basic_spell(player, card, event);
	}

	return cycling(player, card, event, MANACOST_XB(3, 1));
}

/* Supernatural Stamina	|B
 * Instant
 * Until end of turn, target creature gets +2/+0 and gains "When this creature dies, return it to the battlefield tapped under its owner's control." */

int card_trespassers_curse(int player, int card, event_t event){
	/* Trespasser's Curse	|1|B
	 * Enchantment - Aura Curse
	 * Enchant player
	 * Whenever a creature enters the battlefield under enchanted player's control, that player loses 1 life and you gain 1 life. */

    if( in_play(player, card) && get_card_instance(player, card)->targets[0].player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

	    etb_ability_global(instance->targets[0].player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	    if( event == EVENT_ETB_ABILITY ){
			lose_life(instance->targets[0].player, 1);
		    gain_life(player, 1);
	    }
    }
	return curse(player, card, event);
}

int card_trial_of_ambition(int player, int card, event_t event){
	/* Trial of Ambition	|1|B
	 * Enchantment
	 * When ~ enters the battlefield, target opponent sacrifices a creature.
	 * When a Cartouche enters the battlefield under your control, return ~ to its owner's hand. */

     etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( target_opponent(player, card))
			player_sacrifices_a_permanent(player, card, get_card_instance(player, card)->targets[0].player, TYPE_CREATURE, SAC_NO_CANCEL);
	}

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ENCHANTMENT);
		test.subtype = SUBTYPE_CARTOUCHE;

	if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			bounce_permanent(player, card);
		}
	}
	return global_enchantment(player, card, event);
}

// Unburden => scourge.c

int card_morbid_plunder(int player, int card, event_t event);
int card_wander_in_death(int player, int card, event_t event){
	/* Wander in Death	|2|B
	 * Sorcery
	 * Return up to two target creature cards from your graveyard to your hand.
	 * Cycling |2 */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

  return card_morbid_plunder(player, card, event);
}

int card_wasteland_scorpion(int player, int card, event_t event){
	/* Wasteland Scorpion	|2|B
	 * Creature - Scorpion 2/2
	 * Deathtouch
	 * Cycling |2 */

 deathtouch(player, card, event);
 return cycling(player, card, event, MANACOST_X(2));
}

int card_ahn_crop_crasher(int player, int card, event_t event){
	/* Ahn-Crop Crasher	|2|R
	 * Creature - Minotaur Warrior 3/2
	 * Haste
	 * You may exert ~ as it attacks. When you do, target creature can't block this turn. */

   haste(player, card, event);

   if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        target_definition_t td;
		    default_target_definition(player, card, &td, TYPE_CREATURE);
		    td.allow_cancel = 0;

		    card_instance_t *instance = get_card_instance( player, card );

		    if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			     pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
		    }
		    instance->number_of_targets = 0;
	    }
	}
	return 0;
}

int card_battlefield_scavenger(int player, int card, event_t event){// in progress needs Whenever you exert a creature
	/* Battlefield Scavenger	|1|R
	 * Creature - Jackal Rogue 2/2
	 * You may exert ~ as it attacks.
	 * Whenever you exert a creature, you may discard a card. If you do, draw a card. */

   if( declare_attackers_trigger(player, card, event, hand_count[player] ? DAT_RESOLVE_TRIGGER_AI(player) : 0, player, card) ){
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
		    test_definition_t this_test;
		    new_default_test_definition(&this_test, TYPE_ANY, "Select a card to discard.");
		    int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
	        if( selected != -1 ){
			     new_discard_card(player, selected, player, 0);
			     draw_cards(player, 1);
		    }
	    }
	}
	return 0;
}

int card_blazing_volley(int player, int card, event_t event){
	/* Blazing Volley	|R
	 * Sorcery
	 * ~ deals 1 damage to each creature your opponents control. */

    if (event == EVENT_RESOLVE_SPELL){
	    new_damage_all(player, card, 1-player, 1, NDA_ALL_CREATURES, NULL);
	    kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

/* Bloodlust Inciter	|R	=>saviors_of_kamigawa.c:card_akki_drillmaster 0x2006330
 * Creature - Human Warrior 1/1
 * |T: Target creature gains haste until end of turn. */

int card_bloodrage_brawler(int player, int card, event_t event){
	/* Bloodrage Brawler	|1|R
	 * Creature - Minotaur Warrior 4/3
	 * When ~ enters the battlefield, discard a card. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		discard(player, 0, player);
	}

	return 0;
}

// Brute Strength => oath_of_the_gatewatch.c

int card_by_force(int player, int card, event_t event){
	/* By Force	|X|R
	 * Sorcery
	 * Destroy X target artifacts. */

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allow_cancel = 3;
	if( player == AI ){
		td.preferred_controller = 1-player;
		td.illegal_abilities = get_protections_from(player, card);
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( !is_token(player, card) ){
			// X is the chosen target count, including zero. A free cast has X = 0.
			instance->number_of_targets = 0;
			instance->info_slot = 0;
			if( !played_for_free(player, card) ){
				int limit = MIN(19, target_available(-1, card, &td));
				while( limit > 0 && !has_mana(player, COLOR_COLORLESS, limit) ){
					--limit;
				}
				int chosen = pick_up_to_n_targets(&td, "TARGET_ARTIFACT", limit);
				if( !chosen && cancel ){
					return 0;
				}
				if( chosen > 0 ){
					charge_mana(player, COLOR_COLORLESS, chosen);
				}
				if( !spell_fizzled ){
					instance->info_slot = chosen;
				}
			}
		}
	}

	if( event ==EVENT_RESOLVE_SPELL){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_cartouche_of_zeal(int player, int card, event_t event){
	/* Cartouche of Zeal	|R
	 * Enchantment - Aura Cartouche
	 * Enchant creature you control
	 * When ~ enters the battlefield, target creature can't block this turn.
	 * Enchanted creature gets +1/+1 and has haste. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card );

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 1, 0) ){
			pump_ability_until_eot(player, card, instance->targets[1].player, instance->targets[1].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
		}
		instance->number_of_targets = 0;
	}

	if( !IS_AURA_EVENT(player, card, event) )
		return 0;

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, 0, SP_KEYWORD_HASTE);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;

	return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_combat_celebrant(int player, int card, event_t event){
	/* Combat Celebrant	|2|R
	 * Creature - Human Warrior 4/1
	 * If ~ hasn't been exerted this turn, you may exert it as it attacks. When you do, untap all other creatures you control and after this phase,
	   there is an additional combat phase. */
	card_instance_t *instance = get_card_instance(player, card);

	if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) && instance->info_slot == 0 ){
		int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
			instance->info_slot = 66;
			test_definition_t this_test;
		    default_test_definition(&this_test, TYPE_CREATURE);
	        this_test.not_me = 1;
		    new_manipulate_all(player, card, player, &this_test, ACT_UNTAP);
			extra_combat_effect(player, card, event, 0, NULL, 1);
		}
	}
	if( event == EVENT_CLEANUP ){
		instance->info_slot = 0;
	}

	return 0;
}

int card_consuming_fervor(int player, int card, event_t event){
	/* Consuming Fervor	|R
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +3/+3 and has "At the beginning of your upkeep, put a -1/-1 counter on this creature." */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		if ( !(is_humiliated(instance->damage_target_player, instance->damage_target_card, AL_TRIG)) ){
		     upkeep_trigger_ability(player, card, event, player);

		     if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
                 add_minus1_minus1_counters(player, card, instance->damage_target_player, instance->damage_target_card, 1);
			 }

		}
	}

	return generic_aura(player, card, event, player, 3, 3, 0, 0, 0, 0, 0);
}

int card_deem_worthy(int player, int card, event_t event){
	/* Deem Worthy	|4|R
	 * Instant
	 * ~ deals 7 damage to target creature.
	 * Cycling |3|R
	 * When you cycle ~, you may have it deal 2 damage to target creature. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XR(3, 1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
		card_instance_t *instance = get_card_instance(player, card);

	    target_definition_t td;
	    default_target_definition(player, card, &td, TYPE_CREATURE);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 2, player, card);
		}
	}

	if (IS_GS_EVENT(player, card, event)){
	      target_definition_t td;
	      default_target_definition(player, card, &td, TYPE_CREATURE);

	      if( event == EVENT_RESOLVE_SPELL ){
		      if (valid_target(&td)){
		          damage_target0(player, card, 7);
		      }
		      kill_card(player, card, KILL_DESTROY);
          }
      return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
   }

  return cycling(player, card, event, MANACOST_XR(3, 1));
}

int card_desert_cerodon(int player, int card, event_t event){
	/* Desert Cerodon	|5|R
	 * Creature - Beast 6/4
	 * Cycling |R */

   if (IS_ACTIVATING_FROM_HAND(event))
      return cycling(player, card, event, MANACOST_R(1));

 return 0;
}

/* Electrify	|3|R	=>rise_of_the_eldrazi.c:card_flame_slash 0x200547b
 * Instant
 * ~ deals 4 damage to target creature. */

 int card_emberhorn_minotaur(int player, int card, event_t event){
	/* Emberhorn Minotaur	|3|R
	 * Creature - Minotaur Warrior 4/3
	 * You may exert ~ as it attacks. When you do, it gets +1/+1 and gains menace until end of turn. */

    if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 1, 1, 0, SP_KEYWORD_MENACE));
		}
	}
	return 0;
}

int card_flameblade_adept(int player, int card, event_t event){
	/* Flameblade Adept	|R
	 * Creature - Jackal Warrior 1/2
	 * Menace
	 * Whenever you cycle or discard a card, ~ gets +1/+0 until end of turn. */

	menace(player, card, event);
	if( discard_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, 0) ){
		pump_until_eot_merge_previous(player, card, player, card, 1, 0);
   }
 return 0;
}

// Fling => m11.c

static int glorious_end_legacy(int player, int card, event_t event){
    card_instance_t *instance = get_card_instance(player, card);
	if( current_turn == player && trigger_condition == TRIGGER_EOT &&  affect_me(player, card ) &&
			reason_for_trigger_controller == player )
		{
			if( instance->targets[1].player > 0 ){
				instance->targets[1].player--;
			}
			else{
				if( eot_trigger(player, card, event) ){
					lose_the_game(player);
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
	return 0;
}

int card_glorious_end(int player, int card, event_t event){
	/* Glorious End	|2|R
	 * Instant
	 * End the turn.
	 * At the beginning of your next end step, you lose the game. */

	if( event == EVENT_RESOLVE_SPELL ){
		end_the_turn(player, card, event);
		kill_card(player, card, KILL_EXILE);
		int legacy = create_legacy_effect(player, card, &glorious_end_legacy);
		if( current_turn == player && current_phase == PHASE_DISCARD ){
			get_card_instance(player, legacy)->targets[1].player = 1;
		}
	}

	return basic_spell(player, card, event);
}

int card_glorybringer(int player, int card, event_t event){
	/* Glorybringer	|3|R|R
	 * Creature - Dragon 4/4
	 * Flying, haste
	 * You may exert ~ as it attacks. When you do, it deals 4 damage to target non-Dragon creature an opponent controls. */

    haste(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = td.allowed_controller = 1-player;
	td.required_subtype = SUBTYPE_DRAGON;
	td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	td.allow_cancel = 1;

	if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) && can_target(&td) ){
		new_pick_target(&td, "Choose a non-Dragon creature an opponent controls", -1, GS_LITERAL_PROMPT);
		if( spell_fizzled != 1 && valid_target(&td)){
			damage_target0(player, card, 4);
			does_not_untap_effect(player, card, player, card, EDNT_TAP_TARGET, 1);
			get_card_instance(player, card)->number_of_targets = 0;
		}
	}

	return 0;
}

int card_harsh_mentor(int player, int card, event_t event){
	/* Harsh Mentor	|1|R
	 * Creature - Human Cleric 2/2
	 * Whenever an opponent activates an ability of an artifact, creature, or land on the battlefield, if it isn't a mana ability, ~ deals 2 damage to that player. */
	if( (event == EVENT_PLAY_ABILITY || event == EVENT_TAPPED_TO_PLAY_ABILITY) &&
		affected_card_controller == 1-player &&
		is_what(affected_card_controller, affected_card, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_LAND) &&
		(!(cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].extra_ability & EA_MANA_SOURCE) ||
			(tapped_for_mana_color < 0))
		){
		if( in_play(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
			damage_player(affected_card_controller, 2, player, card);
		}
	}

	return 0;
}

int card_hazoret_the_fervent(int player, int card, event_t event){
	/* Hazoret the Fervent	|3|R
	 * Legendary Creature - God 5/4
	 * Indestructible, haste
	 * ~ can't attack or block unless you have one or fewer cards in hand.
	 * |2|R, Discard a card: ~ deals 2 damage to each opponent. */

	check_legend_rule(player, card, event);

	indestructible(player, card, event);
	haste(player, card, event);

	if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
		&& affect_me(player, card)
		&& (hand_count[player] > 1)
		&& !(is_humiliated(player, card, AL_STATIC)))
		event_result = 1;

   if (event == EVENT_ABILITIES && affect_me(player, card)
	  && (hand_count[player] > 1)
	  && !(is_humiliated(player, card, AL_STATIC)))
	  cannot_block(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		damage_player(1-player, 2, player, card);
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_XR(2, 1), 0, NULL, NULL);
}

int card_hazorets_favor(int player, int card, event_t event){
	/* Hazoret's Favor	|2|R
	 * Enchantment
	 * At the beginning of combat on your turn, you may have target creature you control get +2/+0 and gain haste until end of turn.
	   If you do, sacrifice it at the beginning of the next end step. */

   if( beginning_of_combat(player, card, event, player) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			int choice = do_dialog(player, player, card, -1, -1, " Boost creature you control\n Decline", 0);
			if (choice == 0){
				if( spell_fizzled != 1  && new_pick_target(&td, "Select target creature you control.", 0, GS_LITERAL_PROMPT) ){
					int boost = pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, SP_KEYWORD_HASTE);
					if( boost != 1){
						haste_and_remove_at_beginning_of_next_end_step(player, card, instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
						get_card_instance(instance->targets[0].player, instance->targets[0].card)->regen_status |= KEYWORD_RECALC_ABILITIES;
						get_abilities(instance->targets[0].player, instance->targets[0].card, EVENT_ABILITIES, -1);
					}
				}
			}
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

int card_heart_piercer_manticore(int player, int card, event_t event){
	/* Heart-Piercer Manticore	|2|R|R
	 * Creature - Manticore 4/3
	 * When ~ enters the battlefield, you may sacrifice another creature. When you do, ~ deals damage equal to that creature's power to any target.
	 * Embalm |5|R */

   etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

   if (event == EVENT_ETB_ABILITY){
	    test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
		test.not_me = 1;

        target_definition_t td2;
	    default_target_definition(player, card, &td2, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	    td2.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	    int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE | SAC_NO_CANCEL, &test);
		     if( sac ){
				        if( can_target(&td2) && new_pick_target(&td2, "TARGET_ANY", 0, 0) ){
					         int pow = get_power(BYTE2(sac), BYTE3(sac));
					         kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
					         damage_target0(player, card, pow);
						}
		     }
   }

	return embalm(player, card, event, CARD_ID_HEART_PIERCER_MANTICORE, MANACOST_XR(5, 1));
}

/* Hyena Pack	|2|R|R	0x401000
 * Creature - Hyena 3/4 */

int card_act_of_treason(int player, int card, event_t event);
int card_limits_of_solidarity(int player, int card, event_t event){
	/* Limits of Solidarity	|3|R
	 * Sorcery
	 * Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn.
	 * Cycling |2 */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

   return card_act_of_treason(player, card, event);
}

// Magma Spray => shards_of_alara.c

int card_manticore_of_the_gauntlet(int player, int card, event_t event){
	/* Manticore of the Gauntlet	|4|R
	 * Creature - Manticore 5/4
	 * When ~ enters the battlefield, put a -1/-1 counter on target creature you control. ~ deals 3 damage to target opponent or planeswalker. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;

        target_definition_t td2;
        opponent_or_pw_target_definition(player, card, &td2);

	    if( can_target(&td2) && new_pick_target(&td2, "TARGET_OPPONENT_OR_PLANESWALKER", 0, 1) ){
			damage_target0(player, card, 3);
		}
	}

  return 0;
}

/* Minotaur Sureshot	|2|R	=> card_wildfire_emissary 200bb0a
 * Creature - Minotaur Archer 2/3
 * Reach
 * |1|R: ~ gets +1/+0 until end of turn. */

int card_nef_crop_entangler(int player, int card, event_t event){
	/* Nef-Crop Entangler	|1|R
	 * Creature - Human Warrior 2/1
	 * Trample
	 * You may exert ~ as it attacks. When you do, it gets +1/+2 until end of turn. */

	if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
            alternate_legacy_text(1, player, pump_until_eot(player, card, player, card, 1, 2));
			alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, EDNT_TAP_TARGET, 1));
	}

	return 0;
}

int card_trumpet_blast(int player, int card, event_t event);
int card_pursue_glory(int player, int card, event_t event){
	/* Pursue Glory	|3|R
	 * Instant
	 * Attacking creatures get +2/+0 until end of turn.
	 * Cycling |2 */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

   return card_trumpet_blast(player, card, event);
}

int card_soul_scar_mage(int player, int card, event_t event){
	/* Soul-Scar Mage	|R
	 * Creature - Human Wizard 1/2
	 * Prowess
	 * If a source you control would deal noncombat damage to a creature an opponent controls, put that many -1/-1 counters on that creature instead. */
	prowess(player, card, event);

	card_instance_t* damage = noncombat_damage_being_prevented(event);
	if (damage && damage->damage_target_player == 1-player && damage->damage_target_card != -1){
		int amount = damage->info_slot;
		prevent_damage(affected_card_controller, affected_card, amount);
		add_minus1_minus1_counters(player, card, damage->damage_target_player, damage->damage_target_card, amount);
	}

	return 0;
}

int card_sweltering_suns(int player, int card, event_t event){
	/* Sweltering Suns	|1|R|R
	 * Sorcery
	 * ~ deals 3 damage to each creature.
	 * Cycling |3 */

    if (IS_ACTIVATING_FROM_HAND(event))
		return cycling(player, card, event, MANACOST_X(3));

	if( event == EVENT_RESOLVE_SPELL ){
		new_damage_all(player, card, ANYBODY, 3, NDA_ALL_CREATURES, NULL);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_thresher_lizard(int player, int card, event_t event){
	/* Thresher Lizard	|2|R
	 * Creature - Lizard 3/2
	 * ~ gets +1/+2 as long as you have one or fewer cards in hand. */

    if( in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) && hand_count[player] < 2 ){
        if( event == EVENT_POWER && affect_me(player, card) ){
			event_result++;
		}
	    if( event == EVENT_TOUGHNESS && affect_me(player, card) ){
		    event_result+=2;
	    }
    }
	return 0;
}

// Tormenting Voice => khans_of_tarkir.c

int card_trial_of_zeal(int player, int card, event_t event){
	/* Trial of Zeal	|2|R
	 * Enchantment
	 * When ~ enters the battlefield, it deals 3 damage to any target.
	 * When a Cartouche enters the battlefield under your control, return ~ to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_ANY") ){
				damage_target0(player, card, 3);
			}
		}
		get_card_instance(player, card)->number_of_targets = 0;
	}

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ENCHANTMENT);
		test.subtype = SUBTYPE_CARTOUCHE;

	if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			bounce_permanent(player, card);
		}
	}
	return global_enchantment(player, card, event);
}

/* Trueheart Twins	|4|R
 * Creature - Jackal Warrior 4/4
 * You may exert ~ as it attacks.
 * Whenever you exert a creature, creatures you control get +1/+0 until end of turn. */

int card_demolish(int player, int card, event_t event );
int card_violent_impact(int player, int card, event_t event){
	/* Violent Impact	|3|R
	 * Sorcery
	 * Destroy target artifact or land.
	 * Cycling |2 */

    if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

    return card_demolish(player, card, event);
}

int card_warfire_javelineer(int player, int card, event_t event){
	/* Warfire Javelineer	|3|R
	 * Creature - Minotaur Warrior 2/3
	 * When ~ enters the battlefield, it deals X damage to target creature an opponent controls, where X is the number of instant and sorcery cards in your graveyard. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target creature an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			int amount = count_graveyard_by_type(player, TYPE_SPELL);
			damage_creature(instance->targets[0].player, instance->targets[0].card, amount, player, card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_benefaction_of_rhonas(int player, int card, event_t event){
	/* Benefaction of Rhonas	|2|G
	 * Sorcery
	 * Reveal the top five cards of your library. You may put a creature card and/or an enchantment card from among them into your hand. Put the rest into your graveyard. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 48;
	}

	if (event == EVENT_RESOLVE_SPELL)
	{
	  if (deck_ptr[player][0] != -1)
		{
		  int sz = MIN(5, count_deck(player));

		  test_definition_t test;
		  new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");
		  test.no_shuffle = 1;
		  test.create_minideck = sz;

		  if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) >= 0)
			--sz;

		  if (sz > 0)
			{
			  new_default_test_definition(&test, TYPE_ENCHANTMENT, "Select an enchantment card.");
			  test.no_shuffle = 1;
			  test.create_minideck = sz;

			  if (new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test) >= 0)
				--sz;
			}

		  if (sz > 0)
			mill(player, sz);
		}

	  kill_card(player, card, KILL_DESTROY);
	}

  return basic_spell(player, card, event);
}

int card_bitterblade_warrior(int player, int card, event_t event){
	/* Bitterblade Warrior	|1|G
	 * Creature - Jackal Warrior 2/2
	 * You may exert ~ as it attacks. When you do, it gets +1/+0 and gains deathtouch until end of turn. */

   if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 1, 0, 0, SP_KEYWORD_DEATHTOUCH));
		}
	}
	return 0;
}

int card_cartouche_of_strength(int player, int card, event_t event){
	/* Cartouche of Strength	|2|G
	 * Enchantment - Aura Cartouche
	 * Enchant creature you control
	 * When ~ enters the battlefield, you may have enchanted creature fight target creature an opponent controls.
	 * Enchanted creature gets +1/+1 and has trample. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

    if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);

		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = 1-player;

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS", 0, 1) ){
			fight(t_player, t_card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	if( !IS_AURA_EVENT(player, card, event) )
		return 0;

	attached_gets_pt(player, card, event, 1, 1);
	attached_gets_kw(player, card, event, KEYWORD_TRAMPLE, 0);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller = player;

	return aura(player, card, event, &td2, "TARGET_CREATURE_YOU_CONTROL");
}

int card_champion_of_rhonas(int player, int card, event_t event){
	/* Champion of Rhonas	|3|G
	 * Creature - Jackal Warrior 3/3
	 * You may exert ~ as it attacks. When you do, you may put a creature card from your hand onto the battlefield. */

 if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = does_not_untap_effect(player, card, player, card, 0, 1);
		if(exerted){
	        test_definition_t test;
		    new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card to put onto the battlefield.");
		    new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		}
	}
	return 0;
}

int card_channeler_initiate(int player, int card, event_t event){
	/* Channeler Initiate	|1|G
	 * Creature - Human Druid 3/4
	 * When ~ enters the battlefield, put three -1/-1 counters on target creature you control.
	 * |T, Remove a -1/-1 counter from ~: Add one mana of any color. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 3);
		}
		instance->number_of_targets = 0;
	}

    if (event == EVENT_CAN_ACTIVATE)
	    return CAN_TAP_FOR_MANA(player, card) && count_counters(player, card, COUNTER_M1_M1) > 0;

	if (event == EVENT_ACTIVATE){
		if( produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 1) ){
			remove_counter(player, card, player, card, COUNTER_M1_M1);
		}
	}

	if (event == EVENT_COUNT_MANA && affect_me(player, card) && CAN_TAP_FOR_MANA(player, card) && count_counters(player, card, COUNTER_M1_M1) > 0)
        declare_mana_available_hex(player, COLOR_TEST_ANY_COLORED, 1);

	return 0;
}

/* Colossapede	|4|G	0x401000
 * Creature - Insect 5/5 */

int card_crocodile_of_the_crossing(int player, int card, event_t event){
	/* Crocodile of the Crossing	|3|G
	 * Creature - Crocodile 5/4
	 * Haste
	 * When ~ enters the battlefield, put a -1/-1 counter on target creature you control. */

    haste(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_defiant_greatmaw(int player, int card, event_t event){
	/* Defiant Greatmaw	|2|G
	 * Creature - Hippo 4/5
	 * When ~ enters the battlefield, put two -1/-1 counters on target creature you control.
	 * Whenever you put one or more -1/-1 counters on ~, remove a -1/-1 counter from another target creature you control. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 2);
		}
		instance->number_of_targets = 0;
	}

   enable_xtrigger_flags |= ENABLE_XTRIGGER_M1_M1_COUNTERS;
   if (xtrigger_condition() == XTRIGGER_M1_M1_COUNTERS && affect_me(player, card) && player == reason_for_trigger_controller
	   && trigger_cause == card && !(is_humiliated(player, card, AL_TRIG)))
   {
	    if (event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
	    if (event == EVENT_RESOLVE_TRIGGER){
	       target_definition_t td2;
	       default_target_definition(player, card, &td2, TYPE_CREATURE);
           td2.allowed_controller = player;
           td2.special = TARGET_SPECIAL_NOT_ME;

		   card_instance_t *instance = get_card_instance(player, card);

		   if( can_target(&td2) && new_pick_target(&td2, "Select another target creature you control.", 0, 0|GS_LITERAL_PROMPT) ){
			   remove_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M1);
		   }
		   instance->number_of_targets = 0;
	    }
	}

    return 0;
}

int card_shatter(int player, int card, event_t event );
int card_dissenters_deliverance(int player, int card, event_t event ){
	/* Dissenter's Deliverance	|1|G
	 * Instant
	 * Destroy target artifact.
	 * Cycling |G */

     if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_G(1));

    return card_shatter(player, card, event );
}

int card_exemplar_of_strength(int player, int card, event_t event ){
	/* Exemplar of Strength	|1|G
	 * Creature - Human Warrior 4/4
	 * When ~ enters the battlefield, put three -1/-1 counters on target creature you control.
	 * Whenever ~ attacks, remove a -1/-1 counter from it. If you do, you gain 1 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 3);
		}
		instance->number_of_targets = 0;
	}

	if( declare_attackers_trigger(player, card, event, 0, player, card) && count_counters(player, card, COUNTER_M1_M1) > 0 ){
        remove_counter(player, card, player, card, COUNTER_M1_M1);
		if (spell_fizzled != -1){
			gain_life(player, 1);
		}
	}

    return 0;
}

// Giant Spider => vanilla, first printed in A

int card_gift_of_paradise(int player, int card, event_t event ){
	/* Gift of Paradise	|2|G
	 * Enchantment - Aura
	 * Enchant land
	 * When ~ enters the battlefield, you gain 3 life.
	 * Enchanted land has "|T: Add two mana of any one color." */

    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 3);
	}

	return enchanted_land_has_T_add_n_mana_of_any_one_color(player, card, event, 2);
}

int card_outland_boar(int player, int card, event_t event);
int card_greater_sandwurm(int player, int card, event_t event){
	/* Greater Sandwurm	|5|G|G
	 * Creature - Wurm 7/7
	 * ~ can't be blocked by creatures with power 2 or less.
	 * Cycling |2 */

     if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

    return card_outland_boar(player, card, event);
}

int card_hapatras_mark(int player, int card, event_t event){
	/* Hapatra's Mark	|G
	 * Instant
	 * Target creature you control gains hexproof until end of turn. Remove all -1/-1 counters from it. */

	if( ! IS_GS_EVENT(player, card, event) ){
	    return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = td.allowed_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_HEXPROOF);
			remove_all_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
}

int card_harvest_season(int player, int card, event_t event){
	/* Harvest Season	|2|G
	 * Sorcery
	 * Search your library for up to X basic land cards, where X is the number of tapped creatures you control, and put those cards onto the battlefield tapped.
	 Then shuffle your library. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_TAPPED;

		int amount = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test);
		if( amount > 0 ){
			test_definition_t this_test2;
			new_default_test_definition(&this_test2, TYPE_LAND, "Select a basic land card.");
			this_test2.subtype = SUBTYPE_BASIC;
			this_test2.qty = amount;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test2);
    }
    else
      shuffle(player);
    kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_haze_of_pollen(int player, int card, event_t event){
	/* Haze of Pollen	|1|G
	 * Instant
	 * Prevent all combat damage that would be dealt this turn.
	 * Cycling |3 */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return cycling(player, card, event, MANACOST_X(3));
	}
	return card_fog(player, card, event);
}

int card_honored_hydra(int player, int card, event_t event){
	/* Honored Hydra	|5|G
	 * Creature - Snake Hydra 6/6
	 * Trample
	 * Embalm |3|G */

   return embalm(player, card, event, CARD_ID_HONORED_HYDRA, MANACOST_XG(3, 1));
}

int card_hooded_brawler(int player, int card, event_t event){
	/* Hooded Brawler	|2|G
	 * Creature - Naga Warrior 3/2
	 * You may exert ~ as it attacks. When you do, it gets +2/+2 until end of turn. */

   if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = alternate_legacy_text(2, player, does_not_untap_effect(player, card, player, card, 0, 1));
		if(exerted){
	        alternate_legacy_text(1, player, pump_ability_until_eot(player, card, player, card, 2, 2, 0, 0));
		}
	}
	return 0;
}

int card_initiates_companion(int player, int card, event_t event){
	/* Initiate's Companion	|1|G
	 * Creature - Cat 3/1
	 * Whenever ~ deals combat damage to a player, untap target creature or land. */

   if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE) ){
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE | LAND);
	  td.preferred_controller = player;
	  td.allow_cancel = 0;

	  card_instance_t* inst = get_card_instance(player, card);

	  if (can_target(&td) && new_pick_target(&td, "Select a creature or land to untap.", 0, 0|GS_LITERAL_PROMPT))
		untap_card(inst->targets[0].player, inst->targets[0].card);

	  cancel = 0;
	  inst->number_of_targets = 0;
	}
	return 0;
}

int card_manglehorn(int player, int card, event_t event){
	/* Manglehorn	|2|G
	 * Creature - Beast 2/2
	 * When ~ enters the battlefield, you may destroy target artifact.
	 * Artifacts your opponents control enter the battlefield tapped. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);

		card_instance_t *instance = get_card_instance(player, card);

		if (can_target(&td) && pick_target(&td, "TARGET_ARTIFACT")){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}

	permanents_enters_battlefield_tapped(player, card, event, 1-player, TYPE_ARTIFACT, NULL);

	return 0;
}

int card_naga_vitalist(int player, int card, event_t event){
	/* Naga Vitalist	|1|G
	 * Creature - Naga Druid 1/2
	 * |T: Add one mana of any type that a land you control could produce. */

	if( event == EVENT_RESOLVE_SPELL ){
		int colors = get_color_of_mana_produced_by_id(get_id(player, card), COLOR_TEST_ANY_COLORED, player);
		if (colors < 0){
			colors = 0;
		}
	}
    int colors = get_color_of_mana_produced_by_id(get_id(player, card), COLOR_TEST_ANY_COLORED, player);

	return mana_producing_creature_all_one_color(player, card, event, 0, colors, 1);
}

int card_oashra_cultivator(int player, int card, event_t event){
	/* Oashra Cultivator	|G
	 * Creature - Human Druid 0/3
	 * |2|G, |T, Sacrifice ~: Search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library. */

	if( event == EVENT_ACTIVATE ){
		if( current_turn == 1-player && count_subtype(player, TYPE_LAND, -1) <= 3 ){
			ai_modifier += (count_subtype(player, TYPE_CREATURE, -1) * 8);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		tutor_basic_lands(player, TUTOR_PLAY_TAPPED, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_XG(2, 1), 0, NULL, NULL);
}

int card_ornery_kudu(int player, int card, event_t event){
	/* Ornery Kudu	|2|G
	 * Creature - Antelope 3/4
	 * When ~ enters the battlefield, put a -1/-1 counter on target creature you control. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

/* Pouncing Cheetah	|2|G	=>time_spiral.c:card_ashcoat_bear 0x200cb63
 * Creature - Cat 3/2
 * Flash */

int card_prowling_serpopard(int player, int card, event_t event){
	/* Prowling Serpopard	|1|G|G
	 * Creature - Cat Snake 4/3
	 * This spell can't be countered.
	 * Creature spells you control can't be countered. */

	if( !(is_humiliated(player, card, AL_STATIC)) ){
		cannot_be_countered(player, card, event);
		type_uncounterable(player, card, event, player, TYPE_CREATURE, NULL);
	}

	return 0;
}

void quarry_hauler_helper(int player, int card, int t_player, int t_card); //counters.c
int card_quarry_hauler(int player, int card, event_t event){
	/* Quarry Hauler	|3|G
	 * Creature - Camel 4/3
	 * When ~ enters the battlefield, for each kind of counter on target permanent, put another counter of that kind on it or remove one from it. */

   etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY){

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allow_cancel = 0;

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		if( can_target(&td) && new_pick_target(&td, "TARGET_PERMANENT", 0, 0) ){
			quarry_hauler_helper(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}
  }

	return 0;
}

int card_rhonas_the_indomitable(int player, int card, event_t event){
	/* Rhonas the Indomitable	|2|G
	 * Legendary Creature - God 5/5
	 * Deathtouch, indestructible
	 * ~ can't attack or block unless you control another creature with power 4 or greater.
	 * |2|G: Another target creature gets +2/+0 and gains trample until end of turn. */

	check_legend_rule(player, card, event);

	indestructible(player, card, event);
	deathtouch(player, card, event);

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
		&& !(is_humiliated(player, card, AL_STATIC))){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.power = 3;
		this_test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		this_test.not_me = 1;
		if( ! check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &this_test) ){
			event_result = 1;
		}
	}
	if (event == EVENT_ABILITIES && affect_me(player, card)
		&& !(is_humiliated(player, card, AL_STATIC))){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.power = 3;
		this_test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		this_test.not_me = 1;
		if( ! check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &this_test) ){
			cannot_block(player, card, event);
		}
	}
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_NOT_ME;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 2, 0, KEYWORD_TRAMPLE, 0);
		}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(2, 1), 0, &td, "TARGET_CREATURE");
}

int card_sandwurm_convergence(int player, int card, event_t event){
	/* Sandwurm Convergence	|6|G|G
	 * Enchantment
	 * Creatures with flying can't attack you or planeswalkers you control.
	 * At the beginning of your end step, create a 5/5 |Sgreen Wurm creature token. */

	if( event == EVENT_ATTACK_LEGALITY && affected_card_controller != player && !(is_humiliated(player, card, AL_STATIC)) &&
		check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) )
	{
		event_result = 1;
	}

	if( current_turn == player && eot_trigger(player, card, event) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_WURM, &token);
		token.pow = 5;
		token.tou = 5;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

/* Scaled Behemoth	|4|G|G	=>m12.c:card_aven_fleetwing 0x2004021
 * Creature - Crocodile 6/7
 * Hexproof */

int card_shed_weakness(int player, int card, event_t event){
	/* Shed Weakness	|G
	 * Instant
	 * Target creature gets +2/+2 until end of turn. You may remove a -1/-1 counter from it. */

	if( event == EVENT_CHECK_PUMP ){
		return vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 2, 0, 0);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		if( spell_fizzled != 1 ){
			return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2);
			if( count_counters(instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M1) > 0){
		          if( do_dialog(player, player, card, -1, -1, " Remove a counter.\n Decline.", 0) == 0){
		               remove_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M1);
		          }
		     }
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_shefet_monitor(int player, int card, event_t event){
	/* Shefet Monitor	|5|G
	 * Creature - Lizard 6/5
	 * Cycling |3|G
	 * When you cycle ~, you may search your library for a basic land card or a Desert card, put it onto the battlefield, then shuffle your library. */

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND || event == EVENT_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XG(3, 1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){

		if( do_dialog(player, player, card, -1, -1, " Tutor land\n Cancel", 0) == 0){
            if( spell_fizzled != -1){
		        int choice = 0;
		        unsigned int subt = SUBTYPE_DESERT;
		        int type = TYPE_PERMANENT;
		        const char* msg = "Select a Desert card.";
		        if( !IS_AI(player) ){
			        choice = do_dialog(player, player, card, -1, -1, " Tutor a Desert card\n Tutor a basic land", 0);
		        }
		        if( choice == 1 ){
			        subt = SUBTYPE_BASIC;
			        type = TYPE_LAND;
			        msg = "Select a basic land card.";
		        }
		        test_definition_t this_test;
		        new_default_test_definition(&this_test, type, msg);
		        this_test.subtype = subt;
		        new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
	        }
	    }
	}

    return cycling(player, card, event, MANACOST_XG(3, 1));
}

int card_sixth_sense(int player, int card, event_t event){
	/* Sixth Sense	|G
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature has "Whenever this creature deals combat damage to a player, you may draw a card." */

   if( get_card_instance(player, card)->damage_target_player > -1 ){
       if (attached_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER|DDBM_REPORT_DAMAGE_DEALT|RESOLVE_TRIGGER_AI(player)))
	   {
	     draw_cards(player, 1);
	   }
   }

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

  return vanilla_aura(player, card, event, player);
}

// Spidery Grasp => innistrad.c

int card_stinging_shot(int player, int card, event_t event){
	/* Stinging Shot	|G
	 * Instant
	 * Put three -1/-1 counters on target creature with flying.
	 * Cycling |2 */

   if (IS_ACTIVATING_FROM_HAND(event))
	return cycling(player, card, event, MANACOST_X(2));

   if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.required_abilities = KEYWORD_FLYING;

 card_instance_t* instance = get_card_instance(player, card);

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
          add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 3);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_FLYING", 1, NULL);
}

int card_synchronized_strike(int player, int card, event_t event)
{
  /* Synchronized Strike	|2|G
   * Instant
   * Untap up to two target creatures. They each get +2/+2 until end of turn. */

  target_t *target_cursor;
  target_t *other_target_cursor;
  card_instance_t *instance;
  int i;
  target_definition_t td;

  if (event == EVENT_CAN_CAST)
  {
    default_target_definition(player, card, &td, 2);
    td.allow_cancel = 3;
    get_card_instance(player, card);
    return generic_spell(player, card, EVENT_CAN_CAST, 0x20, &td, "TARGET_CREATURE", 1, NULL);
  }
  if (event == EVENT_CAST_SPELL)
  {
    if ((card == affected_card) && (player == affected_card_controller))
    {
      default_target_definition(player, card, &td, 2);
      td.allow_cancel = 3;
      instance = get_card_instance(player, card);
      if (check_special_flags2(player, card, 0x2000) == 0)
      {
        check_special_flags2(player, card, 0x8000);
      }
      int first_selected = new_pick_target(&td, "TARGET_CREATURE", 0, 0);
      if (first_selected)
      {
        state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
      }
      if (can_target(&td) != 0)
      {
        new_pick_target(&td, "TARGET_CREATURE", instance->number_of_targets, 0);
      }
      if (first_selected)
        state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
    }
  }
  else if ((event == EVENT_RESOLVE_SPELL) || (event == EVENT_CAN_CHANGE_TARGET))
  {
    default_target_definition(player, card, &td, 2);
    td.allow_cancel = 3;
    instance = get_card_instance(player, card);
    if (event == EVENT_RESOLVE_SPELL)
    {
      i = 0;
      if (instance->number_of_targets != '\0')
      {
        do
        {
          if ((instance->targets[i].card == -1 || (validate_target(player, card, &td, i) == 0)))
          {
            i = i + 1;
            continue;
          }
          untap_card(instance->targets[i].player, instance->targets[i].card);
          other_target_cursor = instance->targets + i;
          target_cursor = instance->targets + i;
          i = i + 1;
          pump_until_eot(player, card, target_cursor->player, other_target_cursor->card, 2, 2);
        } while (i < (int)(unsigned int)instance->number_of_targets);
      }
      kill_card(player, card, KILL_DESTROY);
    }
  }
  else if (event == EVENT_CHANGE_TARGET)
  {
    default_target_definition(player, card, &td, 2);
    td.allow_cancel = 3;
    get_card_instance(player, card);
  }
  return 0;
}

int card_trial_of_strength(int player, int card, event_t event){
	/* Trial of Strength	|2|G
	 * Enchantment
	 * When ~ enters the battlefield, create a 4/2 |Sgreen Beast creature token.
	 * When a Cartouche enters the battlefield under your control, return ~ to its owner's hand. */

     etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_BEAST, &token);
		token.pow = 4;
		token.tou = 2;
		generate_token(&token);
	}

	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_ENCHANTMENT);
		test.subtype = SUBTYPE_CARTOUCHE;

	if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			bounce_permanent(player, card);
		}
	}
	return global_enchantment(player, card, event);
}

int card_vizier_of_the_menagerie(int player, int card, event_t event){
	/* Vizier of the Menagerie	|3|G
	 * Creature - Naga Cleric 3/4
	 * You may look at the top card of your library.
	 * You may cast the top card of your library if it's a creature card.
	 * You may spend mana as though it were mana of any type to cast creature spells. */

  if (event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player ){
	  if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){//taken from Mycosynth Lattice
		  card_instance_t* inst;
		  int p, c;
		  for (p = 0; p <= 1; ++p)
			for (c = 0; c < active_cards_count[p]; ++c)
			  if (c == card && p == player)
				goto not_found;
			  else if ((inst = in_play(p, c)) && cards_data[inst->internal_card_id].id == CARD_ID_VIZIER_OF_THE_MENAGERIE)
				return 0;

		not_found:;
		  card_ptr_t* cp = cards_ptr[get_id(affected_card_controller, affected_card)];
		  int amount = 0;

		  if (cp->req.req_black < 15)
			amount += cp->req.req_black;
		  COST_BLACK -= cp->req.req_black;

		  if (cp->req.req_blue < 15)
			amount += cp->req.req_blue;
		  COST_BLUE -= cp->req.req_blue;

		  if (cp->req.req_green < 15)
			amount += cp->req.req_green;
		  COST_GREEN -= cp->req.req_green;

		  if (cp->req.req_red < 15)
			amount += cp->req.req_red;
		  COST_RED -= cp->req.req_red;

		  if (cp->req.req_white < 15)
			amount += cp->req.req_white;
		  COST_WHITE -= cp->req.req_white;

		  COST_COLORLESS += amount;
	  }
  }

	 if (!IS_GAA_EVENT(event) || player == AI || (is_humiliated(player, card, AL_STATIC)) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return 1;
	}

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		if(deck_ptr[player][0] != -1 && is_what(-1, deck_ptr[player][0], TYPE_CREATURE) && can_legally_play_iid_now(player, deck_ptr[player][0], event) ){
			int mana = 0;
			if( is_what(-1, deck_ptr[player][0], TYPE_CREATURE) ){
				mana = has_mana_multi_a(player, true_get_updated_casting_cost(player, -1, deck_ptr[player][0], event, get_cmc_by_internal_id(deck_ptr[player][0])), 0, 0, 0, 0, 0);
			}
			else{
				mana = has_mana(player, COLOR_COLORLESS, true_get_updated_casting_cost(player, -1, deck_ptr[player][0], event, get_cmc_by_internal_id(deck_ptr[player][0])));
			}
			if( mana ){
				choice = do_dialog(player, player, card, -1, -1, " Check top card of deck\n Play top card\n Cancel", 0);
			}
		}
		if( choice == 0 ){
			show_deck( player, deck_ptr[player], 1, "Here's the top card of your deck", 0, str_Done );
		}
		if( choice == 1 ){
			int paid = 0;
			if( is_what(-1, deck_ptr[player][0], TYPE_ARTIFACT) ){
				paid = charge_mana_multi_a(player, 0, 0, 0, 0, 0, 0, true_get_updated_casting_cost(player, -1, deck_ptr[player][0], event, get_cmc_by_internal_id(deck_ptr[player][0])));
			}
			else{
				paid = charge_mana(player, COLOR_COLORLESS, true_get_updated_casting_cost(player, -1, deck_ptr[player][0], event, get_cmc_by_internal_id(deck_ptr[player][0])));
			}
			if( paid ){
				play_card_in_deck_for_free(player, player, 0);
				cant_be_responded_to = 1;
			}
			else
				spell_fizzled = 1;
		}
	}

	return 0;
}

int card_watchful_naga(int player, int card, event_t event){
	/* Watchful Naga	|2|G
	 * Creature - Naga Wizard 2/2
	 * You may exert ~ as it attacks. When you do, draw a card. */

    if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = does_not_untap_effect(player, card, player, card, 0, 1);
		if(exerted){
	        draw_a_card(player);
		}
	}
	return 0;
}

int card_ahn_crop_champion(int player, int card, event_t event){
	/* Ahn-Crop Champion	|2|G|W
	 * Creature - Human Warrior 4/4
	 * You may exert ~ as it attacks. When you do, untap all other creatures you control. */

   if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), player, card) ){
	    int exerted = does_not_untap_effect(player, card, player, card, 0, 1);
		if(exerted){
	        test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.not_me = 1;
			new_manipulate_all(player, card, player, &this_test, ACT_UNTAP);
		}
	}
	return 0;
}

int card_aven_wind_guide(int player, int card, event_t event){
	/* Aven Wind Guide	|2|W|U
	 * Creature - Bird Warrior 2/3
	 * Flying, vigilance
	 * Creature tokens you control have flying and vigilance.
	 * Embalm |4|W|U */

    vigilance(player, card, event);

	if( ! (is_humiliated(player, card, AL_STATIC)) && in_play(player, card) ){
		if( event == EVENT_ABILITIES ){
			if( affected_card_controller == player && is_token(affected_card_controller, affected_card) ){
				 vigilance(affected_card_controller, affected_card, event);
				 event_result |= KEYWORD_FLYING;
			}
		}
	}
	return embalm(player, card, event, CARD_ID_AVEN_WIND_GUIDE, MANACOST_XWU(4, 1, 1));
}

int card_bounty_of_the_luxa(int player, int card, event_t event){
	/* Bounty of the Luxa	|2|G|U
	 * Enchantment
	 * At the beginning of your precombat main phase, remove all flood counters from ~. If no counters were removed this way,
	   put a flood counter on ~ and draw a card. Otherwise, add |C|G|U. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		get_card_instance(player, card)->info_slot = 1;//prevent it triggering on the first turn it comes into play. See implementation of beginning_of_phase()

	if( beginning_of_phase(player, card, event, player, -1, PHASE_MAIN1) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( count_counters(player, card, COUNTER_FLOOD) ){
			produce_mana_multi(player, MANACOST_XGU(1,1,1));
			remove_all_counters(player, card, player, card, COUNTER_FLOOD);
		}
		else{
			add_counters(player, card, player, card, COUNTER_FLOOD, 1);
			draw_a_card(player);
		}
	}

	return global_enchantment(player, card, event);
}

int card_decimator_beetle(int player, int card, event_t event){
	/* Decimator Beetle	|3|B|G
	 * Creature - Insect 4/5
	 * When ~ enters the battlefield, put a -1/-1 counter on target creature you control.
	 * Whenever ~ attacks, remove a -1/-1 counter from target creature you control and put a -1/-1 counter on up to one target creature defending player controls. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
		instance->number_of_targets = 0;
	}

	if (declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, player, card)){
	     target_definition_t td;
	     default_target_definition(player, card, &td, TYPE_CREATURE);
	     td.allowed_controller = td.preferred_controller = player;
		 if( IS_AI(player) ){
		     td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
	         td.extra = COUNTER_M1_M1;
		 }

		 target_definition_t td2;
	     default_target_definition(player, card, &td2, TYPE_CREATURE);
	     td2.allowed_controller = td2.preferred_controller = 1-player;

	     card_instance_t *instance = get_card_instance(player, card);

		 if( can_target(&td) ){
		     if( new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
			      remove_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_M1_M1);
			 }
		 }
		 if( can_target(&td2) ){
			 if( new_pick_target(&td2, "TARGET_CREATURE_OPPONENT_CONTROLS", 1, 0) ){
			      add_minus1_minus1_counters(player, card, instance->targets[1].player, instance->targets[1].card, 1);
			 }
		 }
	}

	return 0;
}

/* Enigma Drake	|1|U|R	=>theros.c:card_spellheart_chimera 0x200b0dd
 * Creature - Drake 100/4
 * Flying
 * ~'s power is equal to the number of instant and sorcery cards in your graveyard. */

int card_hapatra_vizier_of_poisons(int player, int card, event_t event){
	/* Hapatra, Vizier of Poisons	|B|G
	 * Legendary Creature - Human Cleric 2/2
	 * Whenever ~ deals combat damage to a player, you may put a -1/-1 counter on target creature.
	 * Whenever you put one or more -1/-1 counters on a creature, create a 1/1 |Sgreen Snake creature token with deathtouch. */

	check_legend_rule(player, card, event);

	card_instance_t *instance = get_card_instance(player, card);

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER+DDBM_MUST_BE_COMBAT_DAMAGE) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE );
		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	if( event == EVENT_COUNTERS && attacking_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		counters_added_type == COUNTER_M1_M1 && !(is_humiliated(player, card, AL_TRIG)) )
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SNAKE, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_GREEN;
		token.s_key_plus = SP_KEYWORD_DEATHTOUCH;
		generate_token(&token);
	}

	return 0;
}

/* Honored Crop-Captain	|R|W	=>mirrodin_besieged.c:card_accorder_paladin 0x2004481
 * Creature - Human Warrior 3/2
 * Whenever ~ attacks, other attacking creatures get +1/+0 until end of turn. */

int card_khenra_charioteer(int player, int card, event_t event){
	/* Khenra Charioteer	|1|R|G
	 * Creature - Jackal Warrior 3/3
	 * Trample
	 * Other creatures you control have trample. */

   boost_creature_type(player, card, event, -1, 0, 0, KEYWORD_TRAMPLE, BCT_CONTROLLER_ONLY);

   return event == EVENT_CAN_CAST ? 1 : 0;	// so enchantment creatures can use this
}

int card_merciless_javelineer(int player, int card, event_t event){
	/* Merciless Javelineer	|2|B|R
	 * Creature - Minotaur Warrior 4/2
	 * |2, Discard a card: Put a -1/-1 counter on target creature. That creature can't block this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
		}
	}

	return generic_activated_ability(player, card, event, GAA_DISCARD | GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "TARGET_CREATURE");
}

int card_neheb_the_worthy(int player, int card, event_t event){
	/* Neheb, the Worthy	|1|B|R
	 * Legendary Creature - Minotaur Warrior 2/2
	 * First strike
	 * Other Minotaurs you control have first strike.
	 * As long as you have one or fewer cards in hand, Minotaurs you control get +2/+0.
	 * Whenever ~ deals combat damage to a player, each player discards a card. */

	check_legend_rule(player, card, event);

	boost_subtype(player, card, event, SUBTYPE_MINOTAUR, 0, 0, KEYWORD_FIRST_STRIKE, 0, BCT_CONTROLLER_ONLY);
	if( hand_count[player] < 2 )
	boost_subtype(player, card, event, SUBTYPE_MINOTAUR, 2, 0, 0, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE) )
			APNAP(p, {discard(p, 0, player);};);

	return 0;
}

int card_nissa_steward_of_elements(int player, int card, event_t event){
	/* Nissa, Steward of Elements	|X|G|U
	 * Legendary Planeswalker - Nissa (X)
	 * +2: Scry 2.
	 * 0: Look at the top card of your library. If it's a land card or a creature card with converted mana cost less than or equal to the number of loyalty counters
	   on ~, you may put that card onto the battlefield.
	 * -6: Untap up to two target lands you control. They become 5/5 Elemental creatures with flying and haste until end of turn. They're still lands. */

	check_legend_rule(player, card, event);

	card_instance_t *instance = get_card_instance(player, card);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_LOYALTY, instance->info_slot);

	if( ! IS_GAA_EVENT(event) && ! (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		return planeswalker(player, card, event, 0);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			if( player == HUMAN ){
				int result = charge_mana(player, COLOR_COLORLESS, -1);
				enters_the_battlefield_with_counters(player, card, event, COUNTER_LOYALTY, result);
			}
			else{
				int result = charge_mana_for_multi_x(player, COLOR_COLORLESS, 1);
				if( spell_fizzled != 1 ){
					enters_the_battlefield_with_counters(player, card, event, COUNTER_LOYALTY, result);
				}
			}
		}
	}

	enum{
		CHOICE_SCRY = 1,
		CHOICE_REVEAL,
		CHOICE_MEGALANDS,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = td.allowed_controller = player;

	if (event == EVENT_ACTIVATE){
		instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = instance->targets[1].player = instance->targets[1].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Scry 2", 				1, 	10, 			+2,
							"Look at the top card of your library", 	1,					10, 				+0,
							"Megapump two lands you control", 				can_target(&td), 	15, -6);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_MEGALANDS ){
			pick_up_to_n_targets(&td, "TARGET_LAND", 2);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){

		int choice = instance->info_slot;

		if( choice == CHOICE_SCRY ){
			scry(player, 2);
		}

		if( choice == CHOICE_REVEAL ){
			int *deck = deck_ptr[player];
			if( deck[0] != -1 ){
				if( player != AI ){
					show_deck( player, deck, 1, "Card revealed by Nissa", 0, str_Done );
				}
				if( (cards_data[deck[0]].type & TYPE_LAND) ||
					(cards_data[deck[0]].type & TYPE_CREATURE && (get_cmc_by_internal_id(deck[0]) <= count_counters(player, card, COUNTER_LOYALTY)))
					){
					put_into_play_a_card_from_deck(player, player, 0);
				}
			}
		}

		if( choice == CHOICE_MEGALANDS ){
			int i;
			for (i = 0; i < instance->number_of_targets; i++){
				untap_card(player, instance->targets[i].card);
				int legacy = land_animation2(player, card, instance->targets[i].player, instance->targets[i].card, 1, 5, 5, KEYWORD_FLYING, SP_KEYWORD_HASTE, 0, NULL);
				get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
			}
		}
	}

	return planeswalker(player, card, event, instance->info_slot);
}

int card_samut_voice_of_dissent(int player, int card, event_t event){
	/* Samut, Voice of Dissent	|3|R|G
	 * Legendary Creature - Human Warrior 3/4
	 * Flash
	 * Double strike, vigilance, haste
	 * Other creatures you control have haste.
	 * |W, |T: Untap another target creature. */

	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES){
		vigilance(player, card, event);
		haste(player, card, event);
		boost_subtype(player, card, event, -1, 0,0, 0,SP_KEYWORD_HASTE, BCT_CONTROLLER_ONLY);
	}

	if( IS_GAA_EVENT(event) ){

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.special = TARGET_SPECIAL_NOT_ME;

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( valid_target(&td) ){
				untap_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
			}
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "SELECT_ANOTHER_CREATURE");
	}

	return flash(player, card, event);
}

/* Shadowstorm Vizier	|U|B      => Hekma Sentinels
 * Creature - Human Cleric 1/3
 * Flying
 * Whenever you cycle or discard a card, ~ gets +1/+1 until end of turn. */

const char* target_is_token_too(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  // As there's no way to require a given target to have more than one of the types in required_type, we can't just use TARGET_TYPE_TOKEN.
  return is_token(player, card) ? NULL : "token";
}

int card_temmet_vizier_of_naktamun(int player, int card, event_t event){
	/* Temmet, Vizier of Naktamun	|W|U
	 * Legendary Creature - Human Cleric 2/2
	 * At the beginning of combat on your turn, target creature token you control gets +1/+1 until end of turn and can't be blocked this turn.
	 * Embalm |3|W|U */

    check_legend_rule(player, card, event);

    if( beginning_of_combat(player, card, event, player) ){
		 target_definition_t td;
	     base_target_definition(player, card, &td, TYPE_CREATURE);
	     td.allowed_controller = player;
	     td.preferred_controller = player;
	     td.allow_cancel = 0;
	     td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	     td.extra = target_predicate_extra(target_is_token_too);

		 target_t tgt;

		if(can_target(&td)){
			if( select_target(player, card-1000, &td, "Select target creature token you control.", &tgt) ){
				 pump_ability_until_eot(player, card, tgt.player, tgt.card, 1, 1, 0, SP_KEYWORD_UNBLOCKABLE);
			}
		}
	}

    return embalm(player, card, event, CARD_ID_TEMMET_VIZIER_OF_NAKTAMUN, MANACOST_XWU(3, 1, 1));
}

int card_wayward_servant(int player, int card, event_t event){
	/* Wayward Servant	|W|B
	 * Creature - Zombie 2/2
	 * Whenever another Zombie enters the battlefield under your control, each opponent loses 1 life and you gain 1 life. */

    if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)
	  && player == reason_for_trigger_controller)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_PERMANENT, "");
	  test.subtype = SUBTYPE_ZOMBIE;
	  test.not_me = 1;

	  etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

    if (event == EVENT_ETB_ABILITY){
	  lose_life(1-player, 1);
	   gain_life(player, 1);
	}

	return 0;
}
/* Weaver of Currents	|1|G|U	=>scars_of_mirrodin.c:card_palladium_myr 0x200acf5
 * Creature - Naga Druid 2/2
 * |T: Add |C|C. */

int card_dusk_dawn(int player, int card, event_t event){
	/* Dusk // Dawn	|2|W|W|/|3|W|W
	 * Sorcery // Sorcery
	 * Destroy all creatures with power 3 or greater.
	 * //
	 * Aftermath
	 * Return all creature cards with power 2 or less from your graveyard to your hand. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XW(3, 2), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.power = 2;
			test.power_flag = F5_POWER_GREATER_THAN_VALUE;
			new_manipulate_all(player, card, 2, &test, ACT_KILL_BURY);
		}

		if( get_aftermath(player, card) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.power = 3;
			test.power_flag = F5_POWER_LESSER_THAN_VALUE;
			from_grave_to_hand_multiple(player, &test);
			kill_card(player, card, KILL_EXILE); //probably not necessary since it will be exiled by GAPAID_EXILE
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XW(3, 2), 0);
}

int card_commit_memory(int player, int card, event_t event){
	/* Commit // Memory	|3|U|/|4|U|U
	 * Instant // Sorcery
	 * Put target spell or nonland permanent into its owner's library second from the top.
	 * //
	 * Aftermath
	 * Each player shuffles their hand and graveyard into their library, then draws seven cards. */

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if( basic_spell(player, card, event) && can_sorcery_be_played(player, event) )
			return aftermath(player, card, event, MANACOST_XU(4, 2), 0);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	target_definition_t td1;
	counterspell_target_definition(player, card, &td1, TYPE_ANY);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td1, 0)  ){
			return 99;
		}
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		if( !get_aftermath(player, card) ){
		    instance->info_slot = 0;
		    if( counterspell(player, card, EVENT_CAN_CAST, &td1, 0)  ){
			    instance->info_slot = 66;
			    return counterspell(player, card, event, &td1, 0);
		   }
		    else{
			     generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
	                           "Select target spell or nonland permanent to put into it's owner's library.", 1, NULL);
			     if( spell_fizzled != 1 ){
				     instance->info_slot = 67;
			    }
		    }
	    }
	}

	if( event == EVENT_RESOLVE_SPELL ){
        if( !get_aftermath(player, card) ){
			 int good = 1*(instance->info_slot == 66 && counterspell_validate(player, card, &td1, 0)) |
				        2*(instance->info_slot == 67 && valid_target(&td));
			if(good){
		       if( good & 1){
				   put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
			       int *deck = deck_ptr[instance->targets[0].player];
			       int transit = deck[0];
			       deck[0] = deck[1];
			       deck[1] = transit;
			   }
			   if( good & 2){
				   put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
			       int *deck = deck_ptr[instance->targets[0].player];
			       int transit = deck[0];
			       deck[0] = deck[1];
			       deck[1] = transit;
			   }
			}
		}

		if( get_aftermath(player, card) ){
               APNAP(p, {  reshuffle_hand_into_deck(p, 1);
			               reshuffle_grave_into_deck(p, 0);
			               draw_cards(p, 7);
			   };);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XU(4, 2), 0);
}

int card_never_return(int player, int card, event_t event){
	/* Never // Return	|1|B|B|/|3|B
	 * Sorcery // Sorcery
	 * Destroy target creature or planeswalker.
	 * //
	 * Aftermath
	 * Exile target card from a graveyard. Create a 2/2 |Sblack Zombie creature token. */

	target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ANY, "Select a card to exile.");

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if(generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test)){
			return aftermath(player, card, event, MANACOST_XB(3, 1), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
	if( event == EVENT_PLAY_SECOND_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( !get_aftermath(player, card) ){
			if (valid_target(&td)){
		        kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		    }
		}
		if( get_aftermath(player, card) ){
            int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		    if( selected != -1 ){
			    rfg_card_from_grave(instance->targets[0].player, selected);
				generate_token_by_id(player, card, CARD_ID_ZOMBIE);
		    }
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XB(3, 1), 0);
}

static int effect_insult(int player, int card, event_t event){
	   card_instance_t* damage = damage_being_dealt(event);
	   if (damage && damage->damage_source_player == player)
	   {
			damage->info_slot *= 2;
	   }
	   if (event == EVENT_CLEANUP){
		     kill_card(player, card, KILL_EXILE);
	   }

	return 0;
}

int card_insult_injury(int player, int card, event_t event){
	/* Insult // Injury	|2|R|/|2|R
	 * Sorcery // Sorcery
	 * Damage can't be prevented this turn. If a source you control would deal damage this turn, it deals double that damage instead.
	 * //
	 * Aftermath
	 * Injury deals 2 damage to target creature and 2 damage to target player or planeswalker. */

    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) ){
		    return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_PLAYER_OR_PLANESWALKER", 1, NULL);
		}
		return aftermath(player, card, event, MANACOST_XR(2, 1), 0);
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		inst->number_of_targets = 0;
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
		    new_pick_target(&td1, "TARGET_PLAYER_OR_PLANESWALKER", 1, 1);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			alternate_legacy_text(1, player, damage_cannot_be_prevented_until_eot(player, card));
			alternate_legacy_text(2, player, create_legacy_effect(player, card, &effect_insult));
		}
		if( get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    damage_target0(player, card, 2);
		    }
		    if( validate_target(player, card, &td1, 1) ){
			    damage_creature(inst->targets[1].player, inst->targets[1].card, 2, player, card);
		    }

		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(2, 1), 0);
}

int card_mouth_feed(int player, int card, event_t event){
	/* Mouth // Feed	|2|G|/|3|G
	 * Sorcery // Sorcery
	 * Create a 3/3 |Sgreen Hippo creature token.
	 * //
	 * Aftermath
	 * Draw a card for each creature you control with power 3 or greater. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) )
			return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_HIPPO, &token);
				token.pow = token.tou = 3;
				generate_token(&token);
		}
		if( get_aftermath(player, card) ){
		        test_definition_t this_test;
		        default_test_definition(&this_test, TYPE_CREATURE);
		        this_test.power = 2;
		        this_test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		        draw_cards(player, check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test));
			    kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
}

int card_start_finish(int player, int card, event_t event){
	/* Start // Finish	|2|W|/|2|B
	 * Instant // Sorcery
	 * Create two 1/1 |Swhite Warrior creature tokens with vigilance.
	 * //
	 * Aftermath
	 * As an additional cost to cast Finish, sacrifice a creature.
	 * Destroy target creature. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
				return 0;
		}
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) &&
				new_can_sacrifice_as_cost(player, card, &test))
		{
		     return aftermath(player, card, event, MANACOST_XB(2, 1), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		int result = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST | SAC_RETURN_CHOICE, &test);
		if( result ){
            generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
			if( spell_fizzled != 1 )
				kill_card(BYTE2(result), BYTE3(result), KILL_SACRIFICE);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			vigilant_white_warriors(player, card, 2);
		}

		if( get_aftermath(player, card) ){
	        if( valid_target(&td) ){
			    kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XB(2, 1), 0);
}

int card_reduce_rubble(int player, int card, event_t event){
	/* Reduce // Rubble	|2|U|/|2|R
	 * Instant // Sorcery
	 * Counter target spell unless its controller pays |3.
	 * //
	 * Aftermath
	 * Up to three target lands don't untap during their controller's next untap step. */

    target_definition_t td;
	counterspell_target_definition(player, card, &td, 0);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_LAND);
	td1.allow_cancel = 3;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_OPTIONAL_TARGET, &td1, "TARGET_LAND", 3, NULL) ){
		    return aftermath(player, card, event, MANACOST_XR(2, 1), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
        generic_spell(player, card, EVENT_CAST_SPELL, GS_OPTIONAL_TARGET, &td1, "TARGET_LAND", 3, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
             counterspell_resolve_unless_pay_x(player, card, NULL, 0, 3);
		}
		if( get_aftermath(player, card) ){
            int i;
		    for(i=0; i<inst->number_of_targets; i++){
			    if( validate_target(player, card, &td1, i) ){
					does_not_untap_effect(player, card, inst->targets[i].player, inst->targets[i].card, 0, 1);
			    }
		    }
			kill_card(player, card, KILL_EXILE);
	   }
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(2, 1), 0);
}

int card_destined_lead(int player, int card, event_t event){
	/* Destined // Lead	|1|B|/|3|G
	 * Instant // Sorcery
	 * Target creature gets +1/+0 and gains indestructible until end of turn.
	 * //
	 * Aftermath
	 * All creatures able to block target creature this turn do so. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
			if(! can_sorcery_be_played(player, event) ){
				return 0;
			}
			if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) ){
			    return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
			}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

    if( event == EVENT_PLAY_SECOND_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier += (get_card_instance(instance->targets[0].player, instance->targets[0].card)->destroys_if_blocked ? 48 : -48);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    alternate_legacy_text(1, player, pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card,
				                                                         1, 0, 0, SP_KEYWORD_INDESTRUCTIBLE));
			}
		}

		if( get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    alternate_legacy_text(2, player, pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_LURE));
			}
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
}

int card_onward_victory(int player, int card, event_t event){
	/* Onward // Victory	|2|R|/|2|W
	 * Instant // Sorcery
	 * Target creature gets +X/+0 until end of turn, where X is its power.
	 * //
	 * Aftermath
	 * Target creature gains double strike until end of turn. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL) ){
			    return aftermath(player, card, event, MANACOST_XW(2, 1), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF || event == EVENT_PLAY_SECOND_HALF)
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    alternate_legacy_text(1, player, pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, get_power(instance->targets[0].player, instance->targets[0].card), 0));
			}
		}

		if( get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    alternate_legacy_text(2, player, pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_DOUBLE_STRIKE, 0));
			}
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XW(2, 1), 0);
}

int card_spring_mind(int player, int card, event_t event){
	/* Spring // Mind	|2|G|/|4|U|U
	 * Sorcery // Instant
	 * Search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library.
	 * //
	 * Aftermath
	 * Draw two cards. */

	if( event == EVENT_CAN_CAST ){
		if( can_sorcery_be_played(player, event) )
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, EVENT_CAN_CAST) )
			return aftermath(player, card, event, MANACOST_XU(4, 2), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
             tutor_basic_lands(player, TUTOR_PLAY_TAPPED, 1);
		}

		if( get_aftermath(player, card) ){
			draw_cards(player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XU(4, 2), 0);
}

int card_prepare_fight(int player, int card, event_t event){
	/* Prepare // Fight	|1|W|/|3|G
	 * Instant // Sorcery
	 * Untap target creature. It gets +2/+2 and gains lifelink until end of turn.
	 * //
	 * Aftermath
	 * Target creature you control fights target creature an opponent controls. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	card_instance_t *instance = get_card_instance(player, card);

    target_definition_t td_control;
    default_target_definition(player, card, &td_control, TYPE_CREATURE);
    td_control.allowed_controller = td_control.preferred_controller = player;

	target_definition_t td_dont_control;
	default_target_definition(player, card, &td_dont_control, TYPE_CREATURE);
	td_dont_control.allowed_controller = td_dont_control.preferred_controller = 1-player;

	if( event == EVENT_GRAVEYARD_ABILITY ){
			if(! can_sorcery_be_played(player, event) ){
				return 0;
			}
			if( generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td_control, NULL, 1, NULL) && can_target(&td_dont_control)){
			    return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
			}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
    if( event == EVENT_PLAY_SECOND_HALF ){
	    if( !(pick_target(&td_control, "ASHNODS_BATTLEGEAR")	// "Select target creature you control"
		     && new_pick_target(&td_dont_control, "TARGET_CREATURE_OPPONENT_CONTROLS", 1, 1)))
		    instance->number_of_targets = 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( valid_target(&td) ){
			    untap_card(instance->targets[0].player, instance->targets[0].card);
			    pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card,
									    2, 2, 0, SP_KEYWORD_LIFELINK);
			}
		}

		if( get_aftermath(player, card) ){
	        if (validate_target(player, card, &td_dont_control, 1)){
		        if (valid_target(&td_control))
			        fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		    }
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XG(3, 1), 0);
}

/* Failure // Comply	|1|U|/|W
 * Instant // Sorcery
 * Return target spell to its owner's hand.
 * //
 * Aftermath
 * Choose a card name. Until your next turn, your opponents can't cast spells with the chosen name. */

int card_rags_riches(int player, int card, event_t event){
	/* Rags // Riches	|2|B|B|/|5|U|U
	 * Sorcery // Sorcery
	 * All creatures get -2/-2 until end of turn.
	 * //
	 * Aftermath
	 * Each opponent chooses a creature they control. You gain control of those creatures. */

    if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if( basic_spell(player, card, event) )
			return aftermath(player, card, event, MANACOST_XU(5, 2), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
		     pump_creatures_until_eot(player, card, ANYBODY, 1, -2,-2, 0,0, NULL);
	    }
		if( get_aftermath(player, card) ){
            target_definition_t td;
	        base_target_definition(player, card, &td, TYPE_CREATURE);
	        td.allowed_controller = td.preferred_controller = td.who_chooses = 1-player;
	        td.allow_cancel = 0;

			card_instance_t *instance = get_card_instance(player, card);

	        if (can_target(&td) && pick_target(&td, "SELECT_A_CREATURE_YOU_CONTROL")){
			    gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
		   }
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XU(5, 2), 0);
}

int card_cut_ribbons(int player, int card, event_t event){
	/* Cut // Ribbons	|1|R|/|X|B|B
	 * Sorcery // Sorcery
	 * Cut deals 4 damage to target creature.
	 * //
	 * Aftermath
	 * Each opponent loses X life. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_GRAVEYARD_ABILITY ){
        if( generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL)){
		    aftermath(player, card, event, MANACOST_XB(-1, 2), 0);
		}
	}

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	if( event == EVENT_PLAY_SECOND_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_X_SPELL, NULL, NULL, 0, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !get_aftermath(player, card) ){
			if( valid_target(&td) ){
				damage_target0(player, card, 4);
			}
		}
		if( get_aftermath(player, card) ){
		    card_instance_t *instance = get_card_instance( player, card );
			instance->targets[1].card = x_value;
		    lose_life(1-player, x_value);
			kill_card(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XB(-1, 2), 0);
}

int card_heaven_earth(int player, int card, event_t event){
	/* Heaven // Earth	|X|G|/|X|R|R
	 * Instant // Sorcery
	 * Heaven deals X damage to each creature with flying.
	 * //
	 * Aftermath
	 * Earth deals X damage to each creature without flying. */

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_GRAVEYARD_ABILITY ){
		if(! can_sorcery_be_played(player, event) ){
			return 0;
		}
		if( generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL) )
			return aftermath(player, card, event, MANACOST_XR(-1, 2), 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->info_slot = x_value;
		if( !get_aftermath(player, card) ){
		      test_definition_t this_test;
		      default_test_definition(&this_test, TYPE_CREATURE);
		      this_test.keyword = KEYWORD_FLYING;
		      new_damage_all(player, card, ANYBODY, instance->info_slot, 0, &this_test);
	    }

		if( get_aftermath(player, card) ){
		     test_definition_t this_test2;
		     default_test_definition(&this_test2, TYPE_CREATURE);
		     this_test2.keyword = KEYWORD_FLYING;
			 this_test2.keyword_flag = DOESNT_MATCH;
		     new_damage_all(player, card, ANYBODY, instance->info_slot, 0, &this_test2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return aftermath(player, card, event, MANACOST_XR(-1, 2), 0);
}

int card_bontus_monument(int player, int card, event_t event){
	/* Bontu's Monument	|3
	 * Legendary Artifact
	 * |SBlack creature spells you cast cost |1 less to cast. // also in true_get_updated_casting_cost
	 * Whenever you cast a creature spell, each opponent loses 1 life and you gain 1 life. */

   check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) ){
	    if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && (get_color(affected_card_controller, affected_card) &
		    get_sleighted_color_test(affected_card_controller, affected_card, COLOR_TEST_BLACK)) )
		{
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	return 0;
}

int card_edifice_of_authority(int player, int card, event_t event){
	/* Edifice of Authority	|3
	 * Artifact
	 * |1, |T: Target creature can't attack this turn. Put a brick counter on ~.
	 * |1, |T: Until your next turn, target creature can't attack or block and its activated abilities can't be activated.
	   Activate this ability only if there are three or more brick counters on ~. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_NO_ATTACK = 1,
		CHOICE_NO_ABILS
	};

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(1), 0, &td, 0);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		int choice = CHOICE_NO_ATTACK;
		if( (count_counters(player, card, COUNTER_BRICK) >= 3) &&
		     generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) )
		{
			choice = CHOICE_NO_ABILS;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_NO_ABILS && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Target creature can't attack", 1, 2,
							"Target creature no abilities", 1, 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
			if( choice == CHOICE_NO_ATTACK ){
			    return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(1), 0,
				                                 &td, "Select target creature it can't attack this turn.");
			}

			if( choice == CHOICE_NO_ABILS ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(1), 0,
				                                 &td, "Select target creature it can't attack or block nor activate abilities.");
			}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
		     if( instance->info_slot == CHOICE_NO_ATTACK ){
		         create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, effect_cannot_attack_until_eot,
										         instance->targets[0].player, instance->targets[0].card);
			     add_counter(player, card, player, card, COUNTER_BRICK);
		     }
			 if( instance->info_slot == CHOICE_NO_ABILS ){
				 //ai_modifier_for_detain(player, card, 0);
			     detain(player, card, instance->targets[0].player, instance->targets[0].card);
			 }
	    }
	}

	return 0;
}

/* Embalmer's Tools	|2
 * Artifact
 * Activated abilities of creature cards in your graveyard cost |1 less to activate.
 * Tap an untapped Zombie you control: Target player puts the top card of their library into their graveyard. */

static int gate_to_the_afterlife_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_GATE_TO_THE_AFTERLIFE ){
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
						return 0;
					}
				}
				count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){
			gain_life(player, 1);
			if( do_dialog(player, player, card, -1, -1, " Draw & discard\n Pass", count_deck(player) <= 10) == 0 ){
				draw_cards(player, 1);
				discard(player, 0, player);
			}
			else{
				break;
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_gate_to_the_afterlife(int player, int card, event_t event){
	/* Gate to the Afterlife	|3
	 * Artifact
	 * Whenever a nontoken creature you control dies, you gain 1 life. Then you may draw a card. If you do, discard a card.
	 * |2, |T, Sacrifice ~: Search your graveyard, hand, and/or library for a card named God-Pharaoh's Gift and put it onto the battlefield.
	   If you search your library this way, shuffle it. Activate this ability only if there are six or more creature cards in your graveyard. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == gate_to_the_afterlife_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &gate_to_the_afterlife_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){
			gain_life(player, 1);
			if( do_dialog(player, player, card, -1, -1, " Draw & discard\n Pass", count_deck(player) <= 10) == 0 ){
				draw_cards(player, 1);
				discard(player, 0, player);
			}
			else{
				break;
			}
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_graveyard_by_type(player, TYPE_CREATURE) >= 6 ){
			 return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
		 }
	}

	if( event == EVENT_ACTIVATE && count_graveyard_by_type(player, TYPE_CREATURE) >= 6 ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, "Select a card named God-Pharaoh's Gift.");
		this_test.id = CARD_ID_GOD_PHARAOHS_GIFT;
		this_test.zone = TARGET_ZONE_HAND;

		int result = -1;
		if( ! check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			result = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
		}
		if( result < 0 && new_special_count_grave(player, &this_test) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
		}
		if( result < 0 ){
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_FIRST_FOUND, &this_test);
		}
	}

	return 0;
}

int card_hazorets_monument(int player, int card, event_t event){
	/* Hazoret's Monument	|3
	 * Legendary Artifact
	 * |SRed creature spells you cast cost |1 less to cast.
	 * Whenever you cast a creature spell, you may discard a card. If you do, draw a card. */

    check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && (get_color(affected_card_controller, affected_card) &
		    get_sleighted_color_test(affected_card_controller, affected_card, COLOR_TEST_RED)) )
		{
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_AI(player), TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY && hand_count[player] > 0 ){
		if( IS_AI(player) ){
			discard(player, 0, player);
			draw_cards(player, 1);
			return 0;
		}
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
		if( selected != -1 ){
			new_discard_card(player, selected, player, 0);
			draw_cards(player, 1);
		}
	}

	return 0;
}

/* Honed Khopesh	|1	=>mirrodin.c:card_leonin_scimitar 0x200529b
 * Artifact - Equipment
 * Equipped creature gets +1/+1.
 * Equip |1 */

int card_kefnets_monument(int player, int card, event_t event){
	/* Kefnet's Monument	|3
	 * Legendary Artifact
	 * |SBlue creature spells you cast cost |1 less to cast.
	 * Whenever you cast a creature spell, target creature an opponent controls doesn't untap during its controller's next untap step. */

    check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && (get_color(affected_card_controller, affected_card) &
		    get_sleighted_color_test(affected_card_controller, affected_card, COLOR_TEST_BLUE)) )
		{
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
        target_definition_t td;
	    default_target_definition(player, card, &td, TYPE_CREATURE);
	    td.allowed_controller = td.preferred_controller = 1-player;
	    td.allow_cancel = 0;
	    if (IS_AI(player))
		{
		    td.illegal_state = TARGET_STATE_TAPPED;
		    if (!can_target(&td))
			   td.illegal_state = 0;
		}

	    card_instance_t* inst = get_card_instance(player, card);
	    if (can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS"))
		    does_not_untap_effect(player, card, inst->targets[0].player, inst->targets[0].card, 0, 1);
	    inst->number_of_targets = 0;
	}

	return 0;
}

int card_luxa_river_shrine(int player, int card, event_t event){
	/* Luxa River Shrine	|3
	 * Artifact
	 * |1, |T: You gain 1 life. Put a brick counter on ~.
	 * |T: You gain 2 life. Activate this ability only if there are three or more brick counters on ~. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	enum{
		CHOICE_1_LIFE = 1,
		CHOICE_2_LIFE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_counters(player, card, COUNTER_BRICK) >= 3 ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, 0, NULL);
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, 0, 0);
	}

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_1_LIFE;
		if( (count_counters(player, card, COUNTER_BRICK) >= 3) &&
		     generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, 0, NULL) )
		{
			choice = CHOICE_2_LIFE;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_2_LIFE && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Gain 1 life & a brick counter.", 1, 2,
							"Gain 2 life.", 1, 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_1_LIFE ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, 0, 0);
		}

		if( choice == CHOICE_2_LIFE && (count_counters(player, card, COUNTER_BRICK) >= 3) ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, 0, NULL);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		     if( instance->info_slot == CHOICE_1_LIFE ){
				 gain_life(player, 1);
			     add_counter(player, card, player, card, COUNTER_BRICK);
		     }
			 if( instance->info_slot == CHOICE_2_LIFE ){
                 gain_life(player, 2);
			 }
	}

	return 0;
}

int card_oketras_monument(int player, int card, event_t event){
	/* Oketra's Monument	|3
	 * Legendary Artifact
	 * |SWhite creature spells you cast cost |1 less to cast.
	 * Whenever you cast a creature spell, create a 1/1 |Swhite Warrior creature token with vigilance. */

    check_legend_rule(player, card, event);

    if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && (get_color(affected_card_controller, affected_card) &
		    get_sleighted_color_test(affected_card_controller, affected_card, COLOR_TEST_WHITE)) )
		{
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		vigilant_white_warriors(player, card, 1);
	}

	return 0;
}

int card_oracles_vault(int player, int card, event_t event){
	/* Oracle's Vault	|4
	 * Artifact
	 * |2, |T: Exile the top card of your library. Until end of turn, you may play that card. Put a brick counter on ~.
	 * |T: Exile the top card of your library. Until end of turn, you may play that card without paying its mana cost.
		Activate this ability only if there are three or more brick counters on ~. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	enum{
		CHOICE_EXILE_PAY = 1,
		CHOICE_EXILE_FREE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( (count_counters(player, card, COUNTER_BRICK) >= 3) ){
		     generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, 0, NULL);
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, 0, 0);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		int choice = 0;
		int exile_pay = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(2), 0, 0, 0);
		int exile_free = count_counters(player, card, COUNTER_BRICK) >= 3 &&
		                 generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, 0, NULL);

		instance->info_slot = choice;
		choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Exile & play that card", exile_pay, 2,
							"Exile play for free", exile_free, 10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}

			if( choice == CHOICE_EXILE_PAY ){
			    return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, 0, 0);
			}

			if( choice == CHOICE_EXILE_FREE ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, 0, 0);
			}

	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		     if( instance->info_slot == CHOICE_EXILE_PAY ){
                 if( deck_ptr[player][0] != -1 ){
			         create_may_play_card_from_exile_effect(player, card, player, cards_data[deck_ptr[player][0]].id, MPCFE_UNTIL_EOT);
					 rfg_top_card_of_deck(player);
			         add_counter(player, card, player, card, COUNTER_BRICK);
				 }
		     }
			 if( instance->info_slot == CHOICE_EXILE_FREE ){
                 if( deck_ptr[player][0] != -1 ){
					 create_may_play_card_from_exile_effect(player, card, player, cards_data[deck_ptr[player][0]].id, MPCFE_UNTIL_EOT | MPCFE_FOR_FREE);
					 rfg_top_card_of_deck(player);
				 }
			 }
	}

	return 0;
}

int card_pyramid_of_the_pantheon(int player, int card, event_t event){
	 /* Pyramid of the Pantheon	|1
	 * Artifact
	 * |2, |T: Add one mana of any color. Put a brick counter on ~.
	 * |T: Add three mana of any one color. Activate this ability only if there are three or more brick counters on ~.*/

    if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	if(	event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) ){
		    return artifact_mana_all_one_color(player, card, event, 1, 0);
		}
		if( count_counters(player, card, COUNTER_BRICK) >= 3 && generic_activated_ability(player, card, event, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
		    return artifact_mana_all_one_color(player, card, event, 3, 0);
		}
	}

	enum{
		CHOICE_1MANA = 1,
		CHOICE_3MANA
	};
    card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_ACTIVATE ){
		int can_add_counter = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
		int has_3_counter = count_counters(player, card, COUNTER_BRICK) >= 3 &&
		                      generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		int choice = CHOICE_1MANA;
		instance->info_slot = choice;
		if( ! paying_mana() && has_3_counter ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Get 1 Mana", 	can_add_counter,  5,
							"Get 3 mana", 	has_3_counter, 	10);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_1MANA ){
			if( generic_activated_ability(player, card, event, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL) ){
				add_counter(player, card, player, card, COUNTER_BRICK);
			    return artifact_mana_all_one_color(player, card, event, 1, 0);
			}
		}
		if( choice == CHOICE_3MANA ){
			if( count_counters(player, card, COUNTER_BRICK) >= 3 && generic_activated_ability(player, card, event, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
                return artifact_mana_all_one_color(player, card, event, 3, 0);
			}
		}
	}

	return 0;
}

int card_rhonass_monument(int player, int card, event_t event){
	/* Rhonas's Monument	|3
	 * Legendary Artifact
	 * |SGreen creature spells you cast cost |1 less to cast.
	 * Whenever you cast a creature spell, target creature you control gets +2/+2 and gains trample until end of turn. */

    check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && (get_color(affected_card_controller, affected_card) &
		    get_sleighted_color_test(affected_card_controller, affected_card, COLOR_TEST_GREEN)) )
		{
			COST_COLORLESS--;
		}
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;

        card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_YOU_CONTROL") ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2, KEYWORD_TRAMPLE, 0);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_throne_of_the_god_pharaoh(int player, int card, event_t event){
	/* Throne of the God-Pharaoh	|2
	 * Legendary Artifact
	 * At the beginning of your end step, each opponent loses life equal to the number of tapped creatures you control. */

    check_legend_rule(player, card, event);

    if( current_turn == player && eot_trigger(player, card, event) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_TAPPED;
		int amount = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test);
		lose_life(1-player, amount);
	}
	return 0;
}

/* Watchers of the Dead	|2
 * Artifact Creature - Cat 2/2
 * Exile ~: Each opponent chooses two cards in their graveyard and exiles the rest. */

/* Canyon Slough	""	=>urza_saga.c:card_drifting_meadow 0x200a21e
 * Land - |H2Swamp |H2Mountain
 * ~ enters the battlefield tapped.
 * Cycling |2 */

int card_cascading_cataracts(int player, int card, event_t event){
	/* Cascading Cataracts	""
	 * Land
	 * Indestructible
	 * |T: Add |C.
	 * |5, |T: Add five mana in any combination of colors. */

   indestructible(player, card, event);

   if( event == EVENT_COUNT_MANA && affect_me(player, card) && CAN_TAP_FOR_MANA(player, card) ){
		   if( has_mana(player, COLOR_ANY, 5) ){
			    declare_mana_available_any_combination_of_colors(player, COLOR_TEST_ANY_COLORED, 5);
		}
		else{
			 declare_mana_available(player, COLOR_COLORLESS, 1);
		}
	}
	card_instance_t *instance = get_card_instance(player, card);
	enum{
		CHOICE_MANA = 1,
		CHOICE_5MANA
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_MANA_ABILITY | GAA_UNTAPPED, MANACOST_X(6), 0, NULL, NULL) ){
			return mana_producer(player, card, event);
		}
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		instance->info_slot = choice;
		if( has_mana(player, COLOR_ANY, 6) ){
            choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Get 5 mana any compination", has_mana(player, COLOR_ANY, 6), 1);
		}

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_MANA ){
			produce_mana_tapped(player, card, COLOR_COLORLESS, 1);
		}
		if( choice == CHOICE_5MANA ){
			add_state(player, card, STATE_TAPPED);
			if( charge_mana_for_mana_ability(player, card, MANACOST_X(5)) ){
			    produce_mana_any_combination_of_colors(player, COLOR_TEST_ANY_COLORED, 5, NULL);
		    }
			else{
				untap_card_no_event(player, card);
			}
	    }
	}
    return 0;
}

int card_cradle_of_the_accursed(int player, int card, event_t event){
	/* Cradle of the Accursed
	 * Land - Desert
	 * |T: Add |C.
	 * |3, |T, Sacrifice ~: Create a 2/2 |Sblack Zombie creature token. Activate this ability only any time you could cast a sorcery. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() && can_sorcery_be_played(player, event) &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST_X(4), 0, NULL, NULL) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sacrifice for a Zombie", 1, 1);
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
			generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(3), 0, NULL, NULL);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			generate_token(&token);
		}
	}

	return 0;
}

// Evolving Wilds => m11.c:card_terramorphic_expanse(), first printed in ROE

/* Fetid Pools	""	=>urza_saga.c:card_drifting_meadow 0x200a21e
 * Land - |H2Island |H2Swamp
 * ~ enters the battlefield tapped.
 * Cycling |2 */

int card_grasping_dunes(int player, int card, event_t event){
	/* Grasping Dunes	""
	 * Land - Desert
	 * |T: Add |C.
	 * |1, |T, Sacrifice ~: Put a -1/-1 counter on target creature. Activate this ability only any time you could cast a sorcery. */

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_SAC
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() && can_sorcery_be_played(player, event) &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_X(2), 0, &td, NULL) )
		{
			choice = CHOICE_SAC;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_SAC && ! IS_AI(player) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Sacrifice for a counter", 1, 1);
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
			generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_X(1), 0, &td, "TARGET_CREATURE");
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_SAC ){
			add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		}
	}

	return 0;
}

/* Irrigated Farmland	""	=>urza_saga.c:card_drifting_meadow 0x200a21e
 * Land - |H2Plains |H2Island
 * ~ enters the battlefield tapped.
 * Cycling |2 */

/* Painted Bluffs	"" => prismatic lens 0x200708c
 * Land - Desert
 * |T: Add |C.
 * |1, |T: Add one mana of any color. */

/* Scattered Groves	""	=>urza_saga.c:card_drifting_meadow 0x200a21e
 * Land - |H2Forest |H2Plains
 * ~ enters the battlefield tapped.
 * Cycling |2 */

/* Sheltered Thicket	""	=>urza_saga.c:card_drifting_meadow 0x200a21e
 * Land - |H2Mountain |H2Forest
 * ~ enters the battlefield tapped.
 * Cycling |2 */

int card_sunscorched_desert(int player, int card, event_t event){
	/* Sunscorched Desert	""
	 * Land - Desert
	 * When ~ enters the battlefield, it deals 1 damage to target player or planeswalker.
	 * |T: Add |C. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){

		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER" ) ){
			damage_target0(player, card, 1);
		}
		instance->number_of_targets = 0;
	}

	return mana_producer(player, card, event);
}

int card_gideon_martial_paragon(int player, int card, event_t event){
	/* Gideon, Martial Paragon	|4|W
	 * Legendary Planeswalker - Gideon (5)
	 * +2: Untap all creatures you control. Those creatures get +1/+1 until end of turn.
	 * 0: Until end of turn, ~ becomes a 5/5 Human Soldier creature with indestructible that's still a planeswalker. Prevent all damage that would be dealt to him this turn.
	 * -10: Creatures you control get +2/+2 until end of turn. Tap all creatures your opponents control. */

    check_legend_rule(player, card, event);

  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int loyalty = count_counters(player, card, COUNTER_LOYALTY);

	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_PERMANENT);
	  td.preferred_controller = 1-player;

	  int top_choice = count_subtype(player, TYPE_CREATURE, -1) >= 4 && loyalty >= 10 ? 90 : 5;

	  enum
	  {
		CHOICE_UNTAP = 1,
		CHOICE_ANIMATE = 2,
		CHOICE_BOOST_TAP = 3
	  } choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Untap your creatures",   1,	10,    2,
						"Animate Gideon", 		  1,	5,	   0,
						"+2/+2 & tap opponent crits", 	      1,	top_choice,		-10);

	  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE)
		{
		  if (!choice)
			return 0;
		}
	  else	// event == EVENT_RESOLVE_ACTIVATION
		{
		  switch (choice)
			{
			  case CHOICE_UNTAP:
			  {
				test_definition_t this_test;
		        default_test_definition(&this_test, TYPE_CREATURE);
		        new_manipulate_all(player, card, player, &this_test, ACT_UNTAP);
				pump_creatures_until_eot(player, card, player, 1, 1, 1, 0, 0, NULL);
			  }

				break;

			  case CHOICE_ANIMATE:
				    ;int p = instance->parent_controller, c = instance->parent_card;
					if (in_play(p, c))
					{
					  get_card_instance(p, prevent_all_damage_to_target(p, c, p, c, 1))->token_status |= STATUS_INVISIBLE_FX;
					  alternate_legacy_text(2, p, animate_self(p, c, 5, 5, 0, SP_KEYWORD_INDESTRUCTIBLE, 0, 0));
					}

				break;

			  case CHOICE_BOOST_TAP:
				{
				 test_definition_t this_test;
		         default_test_definition(&this_test, TYPE_CREATURE);
		         new_manipulate_all(player, card, 1-player, &this_test, ACT_TAP);
				 pump_creatures_until_eot(player, card, player, 1, 2, 2, 0, 0, NULL);
				 break;
				}
			}
		}
	}

	has_subtype_if_animated_self(player, card, event, SUBTYPE_HUMAN);
	has_subtype_if_animated_self(player, card, event, SUBTYPE_SOLDIER);

  return planeswalker(player, card, event, 5);
}

int card_companion_of_the_trials(int player, int card, event_t event){
	/* Companion of the Trials	|2|W
	 * Creature - Bird Soldier 2/2
	 * Flying
	 * |1|W: Untap target creature. Activate this ability only if you control a Gideon planeswalker. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_subtype(player, TYPE_PERMANENT, SUBTYPE_GIDEON) > 0 ){
        return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1, 1), 0, &td, "TARGET_CREATURE");
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( count_subtype(player, TYPE_PERMANENT, SUBTYPE_GIDEON) > 0 ){
		    return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1, 1), 0, &td, "TARGET_CREATURE");
		}
		if( spell_fizzled != 1 ){
			ai_mod_for_untap_effects(player, card, 0, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_gideons_resolve(int player, int card, event_t event){
	/* Gideon's Resolve	|4|W
	 * Enchantment
	 * When ~ enters the battlefield, you may search your library and/or graveyard for a card named Gideon, Martial Paragon, reveal it, and put it into your hand.
	   If you search your library this way, shuffle it.
	 * Creatures you control get +1/+1. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card named Gideon, Martial Paragon.");
		test.id = CARD_ID_GIDEON_MARTIAL_PARAGON;

		int result = -1;
		if( do_dialog(player, player, card, -1, -1, " Search your library\n Skip library search", 0) == 0 ){
			result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
		}
	    if( result < 0 ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
		}
	}

	boost_creature_type(player, card, event, -1, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return global_enchantment(player, card, event);
}

/* Graceful Cat	|2|W	=>m12.c:card_benalish_veteran 0x2003ff9
 * Creature - Cat 2/2
 * Whenever ~ attacks, it gets +1/+1 until end of turn. */

// Stone Quarry => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

int card_liliana_death_wielder(int player, int card, event_t event){
	/* Liliana, Death Wielder	|5|B|B
	 * Legendary Planeswalker - Liliana (5)
	 * +2: Put a -1/-1 counter on up to one target creature.
	 * -3: Destroy target creature with a -1/-1 counter on it.
	 * -10: Return all creature cards from your graveyard to the battlefield. */

  check_legend_rule(player, card, event);

  if( IS_GAA_EVENT(event) ){

	enum{
		CHOICE_M_COUNTER = 1,
		CHOICE_DESTROY,
		CHOICE_REANIMATE_ALL
	};

		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = 1-player;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_CREATURE);
		td2.preferred_controller = 1-player;
	    td2.special = TARGET_SPECIAL_REQUIRES_COUNTER;
	    td2.extra = COUNTER_M1_M1;

	if (event == EVENT_ACTIVATE){
		instance->info_slot = 0;
		instance->number_of_targets = 0;

		int ab2 = can_target(&td2);
		int priority_reanimate = count_graveyard_by_type(player, TYPE_CREATURE) > 3 ? 80 : 20;
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Put a -1/-1 counter", 	1,		5, 			+2,
							"Destroy creature with -1/-1 counter", 	ab2,		8, 			-3,
							"Reanimate all", 		1, 		priority_reanimate, 		-10);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		instance->info_slot = choice;
		if( choice == CHOICE_M_COUNTER ){
		    if( can_target(&td) ){
			    new_pick_target(&td, "TARGET_CREATURE", 0, 0);
			}
		}
		if( choice == CHOICE_DESTROY ){
		    if( can_target(&td2) ){
			    new_pick_target(&td2, "TARGET_CREATURE", 0, 1);
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_M_COUNTER ){
			if(valid_target(&td)){
               add_minus1_minus1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
			}
		}

		if( choice == CHOICE_DESTROY ){
			if(valid_target(&td2)){
               kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}

		if( choice == CHOICE_REANIMATE_ALL ){
		    test_definition_t test;
		    default_test_definition(&test, TYPE_CREATURE);

		    new_reanimate_all(player, card, player, &test, REANIMATE_DEFAULT);
		}
	}
  }
	return planeswalker(player, card, event, 5);
}

int card_desiccated_naga(int player, int card, event_t event){
	/* Desiccated Naga	|2|B
	 * Creature - Zombie Naga 3/2
	 * |3|B: Target opponent loses 2 life and you gain 2 life. Activate this ability only if you control a Liliana planeswalker. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td2;
	default_target_definition(player, card, &td2, 0);
	td2.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( count_subtype(player, TYPE_PERMANENT, SUBTYPE_LILIANA) > 0 ){
		    return generic_activated_ability(player, card, event, GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST_XB(3, 1), 0, &td2, NULL);
		}
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( count_subtype(player, TYPE_PERMANENT, SUBTYPE_LILIANA) > 0 ){
		    return generic_activated_ability(player, card, event, GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST_XB(3, 1), 0, &td2, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td2) ){
			lose_life(instance->targets[0].player, 2);
			gain_life(player, 2);
		}
	}

	return 0;
}

int card_lilianas_influence(int player, int card, event_t event){
	/* Liliana's Influence	|4|B|B
	 * Sorcery
	 * Put a -1/-1 counter on each creature you don't control. You may search your library and/or graveyard for a card named Liliana, Death Wielder, reveal it,
	   and put it into your hand. If you search your library this way, shuffle it. */

   if(event == EVENT_RESOLVE_SPELL){

      manipulate_type(player, card, 1-player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_M1_M1, 1));

      test_definition_t test;
	  new_default_test_definition(&test, TYPE_ANY, "Select a card named Liliana, Death Wielder.");
	  test.id = CARD_ID_LILIANA_DEATH_WIELDER;

	  int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
	  if( result < 0 ){
		   new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
	  }
	  kill_card(player, card, KILL_DESTROY);
   }

	return basic_spell(player, card, event);
}

// Stone Quarry => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

// Foul Orchard => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

// Cinder Barrens => produce_mana.c:plain_mana_producer_tapped(), first printed in OGW

// Forsaken Sanctuary => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

// Highland Lake => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

// Meandering River => produce_mana.c:plain_mana_producer_tapped(), first printed in OGW

// Submerged Boneyard => produce_mana.c:plain_mana_producer_tapped(), first printed in OGW

// Timber Gorge => produce_mana.c:plain_mana_producer_tapped(), first printed in OGW

// Tranquil Expanse => produce_mana.c:plain_mana_producer_tapped(), first printed in OGW

// Woodland Stream => produce_mana.c:plain_mana_producer_tapped(), first printed in SOI

/* Graceful Cat	|2|W	=>m12.c:card_benalish_veteran 0x2003ff9
 * Creature - Cat 2/2
 * Whenever ~ attacks, it gets +1/+1 until end of turn. */

/* Nimble-Blade Khenra	|1|R	=>khans_of_tarkir.c:card_jeskai_windscout 0x200ce74
 * Creature - Jackal Warrior 1/3
 * Prowess */

/* Pathmaker Initiate	|1|R	=>unlimited.c:card_dwarven_warriors 0x200bf9c
 * Creature - Human Wizard 2/1
 * |T: Target creature with power 2 or less can't be blocked this turn. */

 /* Tattered Mummy	|1|B	=>scars_of_mirrodin.c:card_blistergrub 0x20041c0
 * Creature - Zombie Jackal 1/2
 * When ~ dies, each opponent loses 2 life. */
