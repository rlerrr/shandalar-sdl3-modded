#include "manalink.h"
#include "../damage_prevention.h"

static int vizkopa_guildmage_legacy(int player, int card, event_t event);

/* Canonical recovered helper declarations. */
void evolve(int player, int card, event_t event);

// Functions

static int effect_lazav_dimir_mastermind(int player, int card, event_t event);

int card_spitemare(int player, int card, event_t event);

void extort(int player, int card, event_t event)
{

  sp_ability_trigger(player, event, RESOLVE_TRIGGER_AI(player), TYPE_ANY, NULL, player, card);
  if (event == EVENT_SPA)
  {
    if (has_mana_hybrid(player, COLOR_BLACK, COLOR_WHITE, 1, 0) &&
        charge_mana_hybrid(player, card, COLOR_BLACK, COLOR_WHITE, 1, 0))
    {
      int result = lose_life(1 - player, 1);
      gain_life(player, result);
    }
  }
}

void battalion(int player, int card, event_t event)
{
  // Battalion - Whenever this and at least two other creatures attack, [...]
  store_attackers(player, card, event, DAT_BATTALION, player, card, NULL);
  dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
}

void evolve(int player, int card, event_t event)
{
  int entering_stat;
  card_instance_t *instance;
  int own_stat;
  bool check_trigger = trigger_condition == TRIGGER_COMES_INTO_PLAY;
  if (event == EVENT_CAST_SPELL)
  {
    if (card != affected_card || player != affected_card_controller)
    {
      instance = in_play(player, card);
      if (instance != NULL && affected_card_controller == player &&
          (entering_stat = is_what(player, affected_card, 2), entering_stat != 0))
      {
        entering_stat = get_power(trigger_cause_controller, trigger_cause);
        own_stat = get_power(player, card);
        if (entering_stat <= own_stat)
        {
          entering_stat = get_toughness(trigger_cause_controller, trigger_cause);
          own_stat = get_toughness(player, card);
        }
        if (entering_stat > own_stat && current_phase < 0x15)
          ai_modifier = ai_modifier + 0x14;
      }
    }
    check_trigger = trigger_condition == TRIGGER_COMES_INTO_PLAY;
    if (!check_trigger)
      return;
  }
  if (check_trigger && card == affected_card && affected_card_controller == player &&
      is_what(trigger_cause_controller, trigger_cause, 2) != 0)
  {
    instance = get_card_instance(trigger_cause_controller, trigger_cause);
    instance->regen_status = instance->regen_status | 0x6000000;
    entering_stat = get_power(trigger_cause_controller, trigger_cause);
    own_stat = get_power(player, card);
    if (entering_stat <= own_stat)
    {
      entering_stat = get_toughness(trigger_cause_controller, trigger_cause);
      own_stat = get_toughness(player, card);
    }
    if (entering_stat > own_stat)
      etb_ability_global(player, event, 2, TYPE_CREATURE, NULL, player, card);
  }
  if (event == EVENT_ETB)
    add_counters(player, card, player, card, COUNTER_P1_P1, 1);
}

static int cipher_legacy(int player, int card, event_t event)
{
  if (get_card_instance(player, card)->damage_target_player > -1 &&
      (event == EVENT_DEAL_DAMAGE || event == EVENT_GRAVEYARD_FROM_PLAY ||
       trigger_condition == TRIGGER_DEAL_DAMAGE || event == EVENT_CHANGE_TYPE))
  {
    card_instance_t *instance = in_play(player, card);
    if (instance)
    {
      int packets = attached_creature_deals_damage(
          player, card, event,
          DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRIGGER_OPTIONAL);
      if (packets)
      {
        int p = get_card_instance(player, card)->damage_target_player;
        for (; packets > 0; --packets)
          copy_spell(p, instance->targets[1].card);
      }
    }
  }
  return 0;
}

void cipher(int player, int card){
	/*
	  [after resolution] You may exile this spell card encoded on a creature you control.
	  Whenever that creature deals combat damage to a player, its controller may cast a copy of the encoded card without paying its mana cost.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( ! is_token(player, card) && can_target(&td) ){
		int choice = do_dialog(player, player, card, -1, -1, " Cipher this spell\n Pass", 0);
		if( choice == 0 && pick_target(&td, "TARGET_CREATURE") ){
			int legacy = create_targetted_legacy_effect(player, card, &cipher_legacy, instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[0].player = leg->targets[0].card = -1;
			leg->targets[1].card = get_id(player, card);
			kill_card(player, card, KILL_EXILE);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}
	else{
		kill_card(player, card, KILL_DESTROY);
	}
}

int bloodrush(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white, int pow, int tou, int key, int s_key){

	if (!IS_ACTIVATING_FROM_HAND(event)){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_ATTACKING;

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND  ){
		if( has_mana_multi(player, colorless, black, blue, green, red, white) ){
			return can_target(&td);
		}
	}
	if( event == EVENT_ACTIVATE_FROM_HAND ){
		if (charge_mana_multi(player, colorless, black, blue, green, red, white) && pick_target(&td, "TARGET_CREATURE")){
			discard_card(player, card);
			return 1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, pow, tou, key, s_key);
		}
	}
	return 0;
}

// Cards

// White

int card_aerial_maneuver(int player, int card, event_t event){
	/* Aerial Maneuver	|1|W
	 * Instant
	 * Target creature gets +1/+1 and gains flying and first strike until end of turn. */
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 1, KEYWORD_FLYING|KEYWORD_FIRST_STRIKE, 0);
}

int card_angelic_edict(int player, int card, event_t event){
/* CARD_ID_ANGELIC_EDICT	12881
Angelic Edict	|4|W
Sorcery
Exile target creature or enchantment. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE_ENCHANTMENT", 1, NULL);
}

int card_angelic_skirmisher(int player, int card, event_t event){
/* CARD_ID_ANGELIC_SKIRMISHER	12882
Angelic Skirmisher	|4|W|W
Creature - Angel 4/4
Flying
At the beginning of each combat, choose first strike, vigilance, or lifelink. Creatures you control gain that ability until end of turn. */

	if (event == EVENT_CHANGE_TYPE && !engine_any_legal_attacker(player)){
		event_flags |= EA_FORCE_ATTACK;
	}
	if( beginning_of_phase(player, card, event, ANYBODY, -1, PHASE_DECLARE_ATTACKERS) ){
		int ai_choice = 0;
		if( life[player] < 10 ){
			ai_choice = 1;
		}
		if( life[player] < 6 ){
			ai_choice = 2;
		}
		int key = KEYWORD_FIRST_STRIKE;
		int s_key = 0;
		int choice = do_dialog(player, player, card, -1, -1, " Give First Strike\n Give Vigilance\n Give Lifelink", ai_choice);
		if( choice == 1 ){
			key = 0;
			s_key = SP_KEYWORD_VIGILANCE;
		}
		if( choice == 2 ){
			key = 0;
			s_key = SP_KEYWORD_LIFELINK;
		}
		pump_subtype_until_eot(player, card, player, -1, 0, 0, key, s_key);
	}

	return 0;
}

int card_blind_obedience(int player, int card, event_t event){
	/* Blind Obedience	|1|W
	 * Enchantment
	 * Extort
	 * Artifacts and creatures your opponents control enter the battlefield tapped. */

	extort(player, card, event);

	permanents_enters_battlefield_tapped(player, card, event, 1-player, TYPE_ARTIFACT | TYPE_CREATURE, NULL);

	return global_enchantment(player, card, event);
}

int card_boros_elite(int player, int card, event_t event)
{
  /* CARD_ID_BOROS_ELITE	12899
  Boros Elite	|W
  Creature - Human Soldier 1/1
  Battalion - Whenever ~ and at least two other creatures attack, ~ gets +2/+2 until end of turn. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_until_eot(player, card, player, card, 2, 2);
  }
  return 0;
}

int card_court_street_denizen(int player, int card, event_t event){
/* CARD_ID_COURT_STREET_DENIZEN	12913
Court Street Denizen	|2|W
Creature - Human Soldier 2/2
Whenever another |Swhite creature enters the battlefield under your control, tap target creature an opponent controls. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_daring_skyjak(int player, int card, event_t event)
{
  /* CARD_ID_DARING_SKYJEK	12918
  Daring Skyjek	|1|W
  Creature - Human Knight 3/1
  Battalion - Whenever ~ and at least two other creatures attack, ~ gains flying until end of turn.
*/

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_ability_until_eot(player, card, player, card, 0, 0, KEYWORD_FLYING, 0);
  }
  return 0;
}

int card_debtors_pulpit(int player, int card, event_t event){
	/* Debtor's Pulpit	|4|W
	 * Enchantment - Aura
	 * Enchant land
	 * Enchanted land has "|T: Tap target creature." */

	card_instance_t* instance;
	if( IS_GAA_EVENT(event) && (instance = in_play(player, card)) && instance->damage_target_player > -1 ){
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		target_definition_t td1;
		default_target_definition(t_player, t_card, &td1, TYPE_CREATURE);

		card_instance_t *trg = get_card_instance(t_player, t_card);

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( validate_target(t_player, t_card, &td1, 0) ){
				tap_card(trg->targets[0].player, trg->targets[0].card);
			}
		}

		return generic_activated_ability(t_player, t_card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td1, "TARGET_CREATURE");
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){ return 0; }

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;
	td.allowed_controller = player;

	return targeted_aura(player, card, event, &td, "TARGET_LAND");
}

int card_dutiful_thrull(int player, int card, event_t event){
/* CARD_ID_DUTIFUL_THRULL	12935
Dutiful Thrull	|W
Creature - Thrull 1/1
|B: Regenerate ~. */

	return regeneration(player, card, event, 0, 1, 0, 0, 0, 0);
}

int card_frontline_medic(int player, int card, event_t event)
{

  /* Frontline Medic	|2|W
   * Creature - Human Cleric 3/3
   * Battalion - Whenever ~ and at least two other creatures attack, creatures you control gain
   * indestructible until end of turn. Sacrifice ~: Counter target spell with |X in its mana cost
   * unless its controller pays |3. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_creatures_until_eot(player, card, player, 0, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE, NULL);
  }

  if (event == EVENT_CAN_ACTIVATE)
  {
    if (generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_SACRIFICE_ME,
                                  MANACOST0, 0, NULL, NULL) &&
        is_x_spell(card_on_stack_controller, card_on_stack))
    {
      return 99;
    }
  }

  if (event == EVENT_ACTIVATE)
  {
    if (charge_mana_for_activated_ability(player, card, MANACOST0))
    {
      counterspell(player, card, event, NULL, 0);
      kill_card(player, card, KILL_SACRIFICE);
    }
  }

  if (event == EVENT_RESOLVE_ACTIVATION)
  {
    counterspell_resolve_unless_pay_x(player, card, NULL, 0, 3);
  }

  return 0;
}

int card_gideon_champion_of_justice(int player, int card, event_t event)
{
  /* Gideon, Champion of Justice	|2|W|W
   * Planeswalker - Gideon (4)
   * +1: Put a loyalty counter on ~ for each creature target opponent controls.
   * 0: Until end of turn, ~ becomes an indestructible Human Soldier creature with power and toughness each equal to the number of loyalty counters on
   * him. He's still a planeswalker. Prevent all damage that would be dealt to him this turn.
   * -15: Exile all other permanents. */

  enum
  {
    CHOICE_LOYALTY_FROM_CREATURE = 1,
    CHOICE_ANIMATE = 2,
    CHOICE_EXILE_OTHERS = 3
  };

  int choice;
  int opponent_or_result;
  card_instance_t *instance;
  int opponent_creatures;
  int opponent_permanents;
  int own_permanents;
  int loyalty_count;
  bool activating;
  int animate_priority;
  target_definition_t td;
  test_definition_t this_test;
  check_legend_rule(player, card, event);
  double_faced_card(player, card, event);
  activating = event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE;
  if ((event == EVENT_RESOLVE_ACTIVATION) || (activating))
  {
    instance = get_card_instance(player, card);
    default_target_definition(player, card, &td, 0);
    opponent_or_result = 1 - player;
    td.zone = TARGET_ZONE_PLAYERS;
    opponent_creatures = count_subtype(opponent_or_result, 2, -1);
    animate_priority = 0;
    if (current_turn < 0x17)
    {
      animate_priority = count_counters(player, card, COUNTER_LOYALTY);
      animate_priority = animate_priority * 3;
    }
    opponent_permanents = count_subtype(opponent_or_result, 0x47, -1);
    own_permanents = count_subtype(player, 0x47, -1);
    loyalty_count = count_counters(player, card, COUNTER_LOYALTY);
    choice = dialog_impl(
        player, card, event, DLG_RANDOM, DLG_PLANESWALKER, "Get Loyalty from opponent's creatures",
        would_validate_arbitrary_target(&td, opponent_or_result, -1), opponent_creatures * 2, 1,
        "Animate", 1, animate_priority, 0, "Exile all the other permanents", 1,
        (0xf - loyalty_count) * 3 + (opponent_permanents - own_permanents) * 2, 0xfffffff1, 0, 0, 0,
        0);
    if (event == EVENT_CAN_ACTIVATE)
    {
      if (choice == 0)
      {
        return 0;
      }
    }
    else if (activating)
    {
      if (choice == CHOICE_LOYALTY_FROM_CREATURE)
      {
        instance->targets[0].player = opponent_or_result;
        instance->targets[0].card = -1;
        instance->number_of_targets = '\x01';
      }
    }
    else if (choice == CHOICE_ANIMATE)
    {
      true_transform(instance->parent_controller, instance->parent_card);
    }
    else if (choice == CHOICE_EXILE_OTHERS)
    {
      default_test_definition(&this_test, 0x47);
      this_test.not_me = 1;
      new_manipulate_all(instance->parent_controller, instance->parent_card, 2, &this_test,
                         ACT_KILL_REMOVE);
    }
    else if ((choice == CHOICE_LOYALTY_FROM_CREATURE) && (opponent_or_result = valid_target(&td), opponent_or_result != 0))
    {
      opponent_or_result = count_subtype(instance->targets[0].player, 2, -1);
      add_counters(player, card, instance->parent_controller, instance->parent_card,
                   COUNTER_LOYALTY, opponent_or_result);
    }
  }
  return planeswalker(player, card, event, 4);
}

int card_gideon_champion_animated(int player, int card, event_t event){

	if (card == -1){
		return 0;
	}

	indestructible(player, card, event);
	// prevent any damage that would be dealt to me
	if( ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_DEAL_DAMAGE ){
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
			if( damage->internal_card_id == damage_card ){
				if( damage->damage_target_card == card && damage->damage_target_player == player && damage->info_slot > 0 ){
					damage->info_slot = 0;
				}
			}
		}

		if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)){
			int counters = count_counters(player, card, COUNTER_LOYALTY);
			event_result += counters;
		}
	}

	if( eot_trigger(player, card, event ) ){
		true_transform(player, card);
	}

	return card_gideon_champion_of_justice(player, card, event);
}

// Guardian of the Gateless --> in multiblock.c

int card_guildscorn_ward(int player, int card, event_t event){
/* CARD_ID_GUILDSCORN_WARD	12968
Guildscorn Ward	|W
Enchantment - Aura
Enchant creature
Enchanted creature has protection from multicolored. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && ! is_humiliated(player, card, AL_KEY) ){
		card_instance_t *instance = get_card_instance(player, card);
		protection_from_multicolored(instance->damage_target_player, instance->damage_target_card, event);
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){
		return 0;
	}

	return vanilla_aura(player, card, event, player);
}

int card_hold_the_gates(int player, int card, event_t event){
/* CARD_ID_HOLD_THE_GATES	12976
Hold the Gates	|2|W
Enchantment
Creatures you control get +0/+1 for each Gate you control and have vigilance. */

	if( (event == EVENT_ABILITIES || event == EVENT_TOUGHNESS) && ! is_humiliated(player, card, AL_STATIC) ){
		boost_subtype(player, card, event, -1, 0, count_subtype(player, TYPE_LAND, SUBTYPE_GATE), 0,
						SP_KEYWORD_VIGILANCE, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	}

	return global_enchantment(player, card, event);
}

int card_holy_mantle(int player, int card, event_t event)
{
  /* CARD_ID_HOLY_MANTLE	12977
   * Holy Mantle	|2|W|W
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature gets +2/+2 and has protection from creatures. */

  int result;
  attached_gets_kw(player, card, event, KEYWORD_PROT_CREATURES, SP_KEYWORD_0);
  attached_gets_pt(player, card, event, 2, 2);
  result = aura(player, card, event, NULL, NULL);
  return result;
}

int card_knight_of_obligation(int player, int card, event_t event){
/* CARD_ID_KNIGHT_OF_OBLIGATION	12989
Knight of Obligation	|3|W
Creature - Human Knight 2/4
Vigilance
Extort (Whenever you cast a spell, you may pay |WB. If you do, each opponent loses 1 life and you gain that much life.) */

	vigilance(player, card, event);
	extort(player, card, event);
	return 0;
}

int card_knight_watch(int player, int card, event_t event){
/* CARD_ID_KNIGHT_WATCH	12990
Knight Watch	|4|W
Sorcery
Create two 2/2 |Swhite Knight creature tokens with vigilance. */

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_KNIGHT, &token);
		token.qty = 2;
		token.s_key_plus = SP_KEYWORD_VIGILANCE;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_luminate_primordial(int player, int card, event_t event){
/*CARD_ID_LUMINATE_PRIMORDIAL	12996
Luminate Primordial	|5|W|W
Creature - Avatar 4/7
Vigilance
When ~ enters the battlefield, for each opponent, exile up to one target creature that player controls and
that player gains life equal to its power.*/

	vigilance(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			gain_life(instance->targets[0].player, get_power(instance->targets[0].player, instance->targets[0].card));
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int murder_investigation_legacy(int player, int card, event_t event){

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		generate_tokens_by_id(player, card, CARD_ID_SOLDIER, get_card_instance(player, card)->targets[0].player);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_murder_investigation(int player, int card, event_t event){
	/* Murder Investigation	|1|W
	 * Enchantment - Aura
	 * Enchant creature you control
	 * When enchanted creature dies, put X 1/1 |Swhite Soldier creature tokens onto the battlefield, where X is its power. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if (attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
			if( get_power(p, c) > 0 ){
				int legacy = create_legacy_effect(player, card, murder_investigation_legacy);
				get_card_instance(player, legacy)->targets[0].player = get_power(p, c);
				get_card_instance(player, legacy)->targets[11].player = 1;
			}
		}
	}
// Enchant creature you control.
	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_nav_squad_commandos(int player, int card, event_t event)
{
  /* CARD_ID_NAV_SQUAD_COMMANDOS	13016
  Nav Squad Commandos	|4|W
  Creature - Human Soldier 3/5
  Battalion - Whenever ~ and at least two other creatures attack, ~ gets +1/+1 until end of turn.
  Untap it. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_until_eot(player, card, player, card, 1, 1);
    untap_card(player, card);
  }

  return 0;
}

// righteous charge --> Portal

int card_shielded_passage(int player, int card, event_t event){
/* CARD_ID_SHIELDED_PASSAGE	13054
Shielded Passage	|W
Instant
Prevent all damage that would be dealt to target creature this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			prevent_the_next_n_damage(player, card, instance->targets[0].player, instance->targets[0].card, 0, PREVENT_INFINITE, 0, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);
}

int card_syndic_of_tithes(int player, int card, event_t event){
/* CARD_ID_SYNDIC_OF_TITHES	13078
Syndic of Tithes	|1|W
Creature - Human Cleric 2/2
Extort (Whenever you cast a spell, you may pay |WB. If you do, each opponent loses 1 life and you gain that much life.) */

	extort(player, card, event);
	return 0;
}

int card_urbis_protector(int player, int card, event_t event){
	/* Urbis Protector	|4|W|W
	 * Creature - Human Cleric 1/1
	 * When ~ enters the battlefield, put a 4/4 |Swhite Angel creature token with flying onto the battlefield. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_ANGEL);
	}
	return 0;
}

int card_zarichi_tiger(int player, int card, event_t event){
/* CARD_ID_ZARICHI_TIGER	13107
Zarichi Tiger	|3|W
Creature - Cat 2/3
|1|W, |T: You gain 2 life. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		gain_life(player, 2);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(1, 1), 0, NULL, NULL);
}

// blue

int card_aetherize(int player, int card, event_t event){
/* CARD_ID_AETHERIZE	12877
Aetherize	|3|U
Instant
Return all attacking creatures to their owner's hand. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		new_manipulate_all(player, card, current_turn, &this_test, ACT_BOUNCE);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_agoraphobia(int player, int card, event_t event){
/* CARD_ID_AGORAPHOBIA	12878
Agoraphobia	|1|U
Enchantment - Aura
Enchant creature
Enchanted creature gets -5/-0.
|2|U: Return ~ to its owner's hand. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				bounce_permanent(instance->parent_controller, instance->parent_card);
			}
			return generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 1), 0, NULL, NULL);
		}
	}

	return generic_aura(player, card, event, 1-player, -5, 0, 0, 0, 0, 0, 0);
}

int card_cloudfin_raptor(int player, int card, event_t event){
/* CARD_ID_CLOUDFIN_RAPTOR	12909
Cloudfin Raptor	|U
Creature - Bird Mutant 0/1
Flying
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature,
put a +1/+1 counter on this creature.) */

	evolve(player, card, event);
	return 0;
}

int card_diluvian_primordial(int player, int card, event_t event){
/* Diluvian Primordial	|5|U|U
 * Creature - Avatar 5/5
 * Flying
 * When ~ enters the battlefield, for each opponent, you may cast up to one target instant or sorcery card from that player's
 * graveyard without paying its mana cost. If a card cast this way would be put into a graveyard this turn, exile it instead. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select a spell to play for free.");
		this_test.type_flag = F1_NO_CREATURE;

		if( new_special_count_grave(1-player, &this_test) > 0 && ! graveyard_has_shroud(2) ){
			int selected = new_select_a_card(player, 1-player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &this_test);
			if( selected != -1 ){
				play_card_in_grave_for_free_and_exile_it(player, 1-player, selected);
			}
		}
	}

	return 0;
}

static int enter_the_infinite_legacy(int player, int card, event_t event){

	if( current_turn != player && eot_trigger(player, card, event) ){
		kill_card(player, card, KILL_EXILE);
	}

	return card_spellbook(player, card, event);
}

int card_enter_the_infinite(int player, int card, event_t event){
/* CARD_ID_ENTER_THE_INFINITE	12938
Enter the Infinite	|8|U|U|U|U
Sorcery
Draw cards equal to the number of cards in your library, then put a card from your hand on top of your library. You have no maximum hand size until your next turn.*/

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, count_deck(player));
		if( hand_count[player] > 0 ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_DECK, 1, AI_MIN_VALUE, &this_test);
		}
		create_legacy_effect(player, card, &enter_the_infinite_legacy);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

// frilled oculus --> basking rootwalla

int card_gridlock(int player, int card, event_t event){
/* CARD_ID_GRIDLOCK	12960
Gridlock	|X|U
Instant
Tap X target nonland permanents. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL | GS_OPTIONAL_TARGET, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		td.allow_cancel = 3;
		int trgs = 0;
		while( can_target(&td) && has_mana(player, COLOR_COLORLESS, trgs) ){
				if( new_pick_target(&td, "TARGET_PERMANENT", trgs, 0) ){
					state_untargettable(instance->targets[trgs].player, instance->targets[trgs].card, 1);
					trgs++;
				}
				else{
					break;
				}
		}
		int i;
		for(i=0; i<trgs; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
		}
		{
			charge_mana(player, COLOR_COLORLESS, trgs);
			if( spell_fizzled != 1 ){
				instance->info_slot = trgs;
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->info_slot; i++){
			if( validate_target(player, card, &td, i) ){
				tap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_hands_of_binding(int player, int card, event_t event){
/* CARD_ID_HANDS_OF_BINDING	12971
Hands of Binding	|1|U
Sorcery
Tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			effect_frost_titan(player, card, instance->targets[0].player, instance->targets[0].card);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
						"Select target creature your opponent controls.", 1, NULL);
}

int card_incursion_specialist(int player, int card, event_t event){
  /* Incursion Specialist |1|U
   * Creature — Human Wizard 1/3
   * Whenever you cast your second spell each turn, Incursion Specialist gets +2/+0 until end of turn and can't be blocked this turn. */

	if (trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) &&
		(event != EVENT_TRIGGER || get_spell_cast_ordinal(trigger_cause_controller, trigger_cause) == 2)){
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);
	}
	if (event == EVENT_SPA){
		pump_ability_until_eot(player, card, player, card, 2, 0, 0, SP_KEYWORD_UNBLOCKABLE);
	}
	return 0;
}

int card_keymaster_rogue(int player, int card, event_t event){
/* CARD_ID_KEYMASTER_ROGUE	12986
Keymaster Rogue	|3|U
Creature - Human Rogue 3/2
~ can't be blocked.
When ~ enters the battlefield, return a creature you control to its owner's hand. */

	unblockable(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = td.allowed_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_CREATURE") ){
				bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_last_thoughts(int player, int card, event_t event){
/* CARD_ID_LAST_THOUGHTS	12991
Last Thoughts	|3|U
Sorcery
Draw a card.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
		cipher(player, card);
	}

	return basic_spell(player, card, event);;
}

int card_leyline_phantom(int player, int card, event_t event){
/* CARD_ID_LEYLINE_PHANTOM	12994
Leyline Phantom	|4|U
Creature - Illusion 5/5
When ~ deals combat damage, return it to its owner's hand. (Return it only if it survived combat.) */

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE) ){
		int bounce = 1;
		// Won't return in hand if:

		//Case 1: has lethal damage on it and it hasn't Indestructible
		if( get_card_instance(player, card)->damage_on_card >= get_toughness(player, card) &&
			! check_for_special_ability(player, card, SP_KEYWORD_INDESTRUCTIBLE)
		  ){
			bounce = 0;
		}
		// Case 2: has some special kind of damage stamped on which will kill it even if it's not lethal (Deathtouch, for example)
		if( get_card_instance(player, card)->damage_on_card > 0 &&
			check_special_flags(player, card, SF_LETHAL_DAMAGE_DESTROY | SF_LETHAL_DAMAGE_BURY | SF_LETHAL_DAMAGE_EXILE | SF_EXILE_IF_DAMAGED)
		  ){
			bounce = 0;
		}
		if( bounce ){
			bounce_permanent(player, card);
		}
	}
	return 0;
}

int card_metropolis_sprite(int player, int card, event_t event){
/* CARD_ID_METROPOLIS_SPRITE	13005
Metropolis Sprite	|1|U
Creature - Faerie Rogue 1/2
Flying
|U: ~ gets +1/-1 until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_U(1), 1, -1, 0, 0);
}

int card_mindeye_drake(int player, int card, event_t event){
/* CARD_ID_MINDEYE_DRAKE	13010
Mindeye Drake	|4|U
Creature - Drake 2/5
Flying
When ~ dies, target player puts the top five cards of his or her library into his or her graveyard. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER") ){
			mill(instance->targets[0].player, 5);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_rapid_hybridization(int player, int card, event_t event){
/* Rapid Hybridization	|U
 * Instant
 * Destroy target creature. It can't be regenerated. That creature's controller puts a 3/3
 *		|Sgreen Frog Lizard creature token onto the battlefield. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_FROG_LIZARD, &token);
			token.t_player = instance->targets[0].player;
			token.pow = 3;
			token.tou = 3;
			token.color_forced = COLOR_TEST_GREEN;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_realmwright(int player, int card, event_t event)
{
  /* Realmwright |U
   * Creature — Vedalken Wizard 1/1
   * As Realmwright enters the battlefield, choose a basic land type.
   * Lands you control are the chosen type in addition to their other types. */

	if( event == EVENT_RESOLVE_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE )
	{
		card_instance_t* instance = get_card_instance(player, card);
		load_text(0, "PHANTASMAL_TERRAIN");
		instance->targets[4].player = choose_a_color_exe(player, text_lines[1], 0, internal_rand(5) + 1, COLOR_TEST_ANY_COLORED);
		switch (instance->targets[4].player){
				case COLOR_BLACK:	instance->targets[4].card = SUBTYPE_SWAMP;	break;
				case COLOR_BLUE:	instance->targets[4].card = SUBTYPE_ISLAND;	break;
				case COLOR_GREEN:	instance->targets[4].card = SUBTYPE_FOREST;	break;
				case COLOR_RED:		instance->targets[4].card = SUBTYPE_MOUNTAIN;	break;
				case COLOR_WHITE:	instance->targets[4].card = SUBTYPE_PLAINS;	break;
				default:			instance->targets[4].card = instance->targets[4].player = -1;	break;
		}
	}

	if( get_card_instance(player, card)->targets[4].player >= 0 ){
		card_instance_t* instance = get_card_instance(player, card);
		return all_lands_are_basiclandtype(player, card, event, player, instance->targets[4].player, instance->targets[4].card);
	}

	return 0;
}

int card_sages_row_denizen(int player, int card, event_t event){
/* CARD_ID_SAGES_ROW_DENIZEN	13043
Sage's Row Denizen	|2|U
Creature - Vedalken Wizard 2/3
Whenever another |Sblue creature enters the battlefield under your control, target player puts the top two cards of his or her library into his or her graveyard. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER") ){
			mill(instance->targets[0].player, 2);
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_simic_fluxmage(int player, int card, event_t event){
/* CARD_ID_SIMIC_FLUXMAGE	13057
Simic Fluxmage	|2|U
Creature - Merfolk Wizard 1/2
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature,
put a +1/+1 counter on this creature.)
|1|U, |T: Move a +1/+1 counter from ~ onto target creature. */

	evolve(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_1_1_COUNTER, MANACOST_XU(1, 1), 0,
									&td, "TARGET_CREATURE");
}

int card_simic_manipulator(int player, int card, event_t event)
{
  /* Simic Manipulator	|1|U|U
   * Creature - Mutant Wizard 0/1
   * Evolve (Whenever a creature you control enters, if that creature has greater power or toughness than this creature, put a +1/+1 counter on this creature.)
   * |T, Remove one or more +1/+1 counters from this creature: Gain control of target creature with power less than or equal to the number of +1/+1 counters removed this way. */

  card_instance_t *instance;
  int num;
  int result;
  target_definition_t *creature_target_definition;
  target_definition_t td;
  char buffer[500];

  evolve(player, card, event);
  if ((event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE))
  {
    instance = get_card_instance(player, card);
    default_target_definition(player, card, &td, 2);
    td.allowed_controller = 1 - player;
    td.power_requirement = instance->info_slot | 0x2000;
    if (event == EVENT_CAN_ACTIVATE)
    {
      result = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 1, 0, 0, 0, 0, 0, 0, 0,
                                         NULL, NULL);
      if (result == 0)
      {
        return 0;
      }
      result = count_counters(player, card, COUNTER_P1_P1);
      instance->info_slot = result;
      return can_target(&td);
    }
    if (event == EVENT_ACTIVATE)
    {
      instance->number_of_targets = '\0';
      instance->info_slot = 0;
      result = charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0);
      if (result == 0)
      {
        return 0;
      }
      if (player != 1)
      {
        result = count_counters(player, card, COUNTER_P1_P1);
        num = choose_a_number(player, "How many +1/+1 counters you\'ll remove?", result);
        if ((0 < num) && (num <= result))
        {
          result = count_counters(player, card, COUNTER_P1_P1);
          scnprintf(buffer, 500, "Select target creature with power %d or less.", result);
          result = new_pick_target(&td, buffer, 0, 0x81);
          if (result == 0)
          {
            return 0;
          }
          remove_counters(player, card, player, card, COUNTER_P1_P1, num);
          instance->info_slot = num;
          add_state(player, card, 0x10);
          tapped_for_mana_color = -1;
          return 0;
        }
        spell_fizzled = 1;
        return 0;
      }
      result = new_pick_target(&td, "TARGET_CREATURE", 0, 1);
      if (result == 0)
      {
        return 0;
      }
      result = get_power(instance->targets[0].player, instance->targets[0].card);
      remove_counters(1, card, 1, card, COUNTER_P1_P1, result);
      instance->info_slot = result;
      add_state(1, card, 0x10);
      tapped_for_mana_color = -1;
      return 0;
    }
  }
  else
  {
    if ((event != EVENT_RESOLVE_ACTIVATION) && (event != EVENT_CLEANUP))
    {
      return 0;
    }
    instance = get_card_instance(player, card);
    default_target_definition(player, card, &td, 2);
    td.allowed_controller = 1 - player;
    td.power_requirement = instance->info_slot | 0x2000;
  }
  creature_target_definition = &td;
  if ((event == EVENT_RESOLVE_ACTIVATION) &&
      (result = valid_target(creature_target_definition), result != 0))
  {
    gain_control_permanently(player, instance->targets[0].player, instance->targets[0].card);
    return 0;
  }
  return 0;
}

int card_skygames(int player, int card, event_t event){
/* CARD_ID_SKYGAMES	13066
Skygames	|1|U
Enchantment - Aura
Enchant land
Enchanted land has "|T: Target creature gains flying until end of turn. Activate this ability only any time you could cast a sorcery." */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		if( IS_GAA_EVENT(event) ){
			target_definition_t td1;
			default_target_definition(t_player, t_card, &td1, TYPE_CREATURE);
			td1.preferred_controller = player;

			card_instance_t *trg = get_card_instance(t_player, t_card);

			if( event == EVENT_RESOLVE_ACTIVATION ){
				if( validate_target(t_player, t_card, &td1, 0) ){
					pump_ability_until_eot(instance->parent_controller, instance->parent_card, trg->targets[0].player, trg->targets[0].card,
											0, 0, KEYWORD_FLYING, 0);
				}
			}
			return generic_activated_ability(t_player, t_card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td1, "TARGET_CREATURE");
		}
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;
	td.allowed_controller = player;

	return targeted_aura(player, card, event, &td, "TARGET_LAND");
}

int card_spell_rupture(int player, int card, event_t event){
	/* Spell Rupture	|1|U
	 * Instant
	 * Counter target spell unless its controller pays |X, where X is the greatest power among creatures you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, get_highest_power(player));
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event,GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

int card_stolen_identity(int player, int card, event_t event){
/* CARD_ID_STOLEN_IDENTITY	13074
Stolen Identity	|4|U|U
Sorcery
Create a token that's a copy of target artifact or creature.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			copy_token(player, card, instance->targets[0].player, instance->targets[0].card);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact or creature.",1, NULL);
}

int card_totally_lost(int player, int card, event_t event){
/* CARD_ID_TOTALLY_LOST	13083
Totally Lost	|4|U
Instant
Put target nonland permanent on top of its owner's library. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.",1, NULL);
}

int card_voidwalk(int player, int card, event_t event){
/* CARD_ID_VOIDWALK	13097
Voidwalk	|3|U
Sorcery
Exile target creature. Return it to the battlefield under its owner's control at the beginning of the next end step.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			remove_until_eot(player, card, instance->targets[0].player, instance->targets[0].card);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "TARGET_CREATURE", 1, NULL);
}

int card_way_of_the_thief(int player, int card, event_t event)
{
/* CARD_ID_WAY_OF_THE_THIEF	13100
Way of the Thief	|3|U
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2.
Enchanted creature can't be blocked as long as you control a Gate. */

	card_instance_t* instance;
	if (event == EVENT_ABILITIES && (instance = in_play(player, card)) &&
		affect_me(instance->damage_target_player, instance->damage_target_card) &&
		check_battlefield_for_subtype(player, TYPE_LAND, SUBTYPE_GATE))
		unblockable(instance->damage_target_player, instance->damage_target_card, event);

	return generic_aura(player, card, event, player, 2, 2, 0, 0, 0, 0, 0);
}

// Black

// basilica screecher --> syndic_of_tithes

int card_balustrade_spy(int player, int card, event_t event){
/* CARD_ID_BALUSTRADE_SPY	12888
Balustrade Spy	|3|B
Creature - Vampire Rogue 2/3
Flying
When ~ enters the battlefield, target player reveals cards from the top of his or her library until he or she reveals a land card,
then puts those cards into his or her graveyard. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_PLAYER") ){
				test_definition_t test;
				default_test_definition(&test, TYPE_LAND);
				reveal_card_until_you_reveal_test(instance->targets[0].player, instance->targets[0].player, &test, RCUYRT_MILL_REST);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_contaminated_ground(int player, int card, event_t event){
/* CARD_ID_CONTAMINATED_GROUND	10893
Contaminated Ground	|1|B
Enchantment - Aura
Enchant land
Enchanted land is |Ha Swamp.
Whenever enchanted land becomes tapped, its controller loses 2 life. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( event == EVENT_TAP_CARD && affect_me(instance->damage_target_player, instance->damage_target_card) &&
			! is_humiliated(player, card, AL_TRIG) )
		{
			lose_life(instance->damage_target_player, 2);
		}
	}

	return card_evil_presence(player, card, event);
}

int card_corpse_blockade(int player, int card, event_t event){
/* CARD_ID_CORPSE_BLOCKADE	12912
Corpse Blockade	|2|B
Creature - Zombie 1/4
Defender
Sacrifice another creature: ~ gains deathtouch until end of turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, 0, SP_KEYWORD_DEATHTOUCH);
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET, MANACOST0, 0, NULL, NULL);
}

int card_crypt_ghast(int player, int card, event_t event){
/* CARD_ID_CRYPT_GHAST	12917
Crypt Ghast	|3|B
Creature - Spirit 2/2
Extort (Whenever you cast a spell, you may pay |WB. If you do, each opponent loses 1 life and you gain that much life.)
Whenever you tap |Ha Swamp for mana, add |B to your mana pool (in addition to the mana the land produces). */

	produce_mana_when_subtype_is_tapped(player, event, TYPE_PERMANENT, SUBTYPE_SWAMP, COLOR_BLACK, 1);

	extort(player, card, event);

	return 0;
}

int card_deaths_approach(int player, int card, event_t event){
/* CARD_ID_DEATHS_APPROACH	12921
Death's Approach	|B
Enchantment - Aura
Enchant creature
Enchanted creature gets -X/-X, where X is the number of creature cards in its controller's graveyard. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(instance->damage_target_player, instance->damage_target_card) ){
			event_result-=count_graveyard_by_type(instance->damage_target_player, TYPE_CREATURE);
		}
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){
		return 0;
	}

	return disabling_aura(player, card, event);
}

int card_devour_flesh(int player, int card, event_t event){
  /* Devour Flesh |1|B
   * Instant
   * Target player sacrifices a creature, then gains life equal to that creature's toughness. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;
	if( life[player] < 6 ){
		td.preferred_controller = player;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
			int sac = new_sacrifice(player, card, instance->targets[0].player, SAC_JUST_MARK|SAC_CAUSED|SAC_RETURN_CHOICE|SAC_NO_CANCEL, &test);
			if( sac ){
				gain_life(BYTE2(sac), get_toughness(BYTE2(sac), BYTE3(sac)));
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int dying_wish_legacy(int player, int card, event_t event){

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, 0);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_PLAYER") ){
				card_instance_t *instance = get_card_instance(player, card);
				lose_life(instance->targets[0].player, instance->targets[1].player);
				gain_life(player, instance->targets[1].player);
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_dying_wish(int player, int card, event_t event){
  /* Dying Wish |1|B
   * Enchantment — Aura
   * Enchant creature you control
   * When enchanted creature dies, target player loses X life and you gain X life, where X is its power. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if (attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
			if( get_power(p, c) > 0 ){
				int legacy = create_legacy_effect(player, card, dying_wish_legacy);
				get_card_instance(player, legacy)->targets[1].player = get_power(p, c);
				get_card_instance(player, legacy)->targets[11].player = 1;
			}
		}
	}
	// Enchant creature you control.
	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){ return 0; }
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}

int card_gateway_shade(int player, int card, event_t event){
	/* Gateway Shade	|2|B
	 * Creature - Shade 1/1
	 * |B: ~ gets +1/+1 until end of turn.
	 * Tap an untapped Gate you control: ~ gets +2/+2 until end of turn. */

	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		int marked[151];
		int total_pump = 0;
		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && in_play(p, c) && has_subtype(p, c, SUBTYPE_GATE) ){
										total_pump += 2;
										add_state(p, c, STATE_TAPPED);
										marked[c] = 1;
									}
								}
		);
		total_pump += has_mana(player, COLOR_BLACK, -1);
		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && in_play(p, c) && marked[c] == 1 ){
										remove_state(p, c, STATE_TAPPED);
									}
								}
		);
		return total_pump;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	base_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.required_subtype = SUBTYPE_GATE;
	td.illegal_state = TARGET_STATE_TAPPED;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_P1_P1 = 1,
		CHOICE_P2_P2
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return 1;
		}
		return generic_shade(player, card, event, 0, MANACOST_B(1), 1, 1, 0, 0);
	}

	if(event == EVENT_ACTIVATE ){
		int abils[3] = {
						0,
						generic_shade(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_B(1), 1, 1, 0, 0),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Pay B for +1/+1", 		abils[1], 1,
							"Tap a Gate for +2/+2", 	abils[2], 5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_P1_P1 ){
			return generic_shade(player, card, event, 0, MANACOST_B(1), 1, 1, 0, 0);
		}

		if( choice == CHOICE_P2_P2 ){
			if (generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td, "Select a Gate to tap.")){
                tap_card(instance->targets[0].player, instance->targets[0].card);
            }
			instance->number_of_targets = 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;
		if( choice == CHOICE_P1_P1 ){
			return generic_shade_merge_pt(player, card, event, 0, MANACOST_B(1), 1, 1);
		}
		if( choice == CHOICE_P2_P2 ){
			return generic_shade_merge_pt(player, card, event, 0, MANACOST0, 2, 2);
		}
	}

	return 0;
}

int card_grisly_spectacle(int player, int card, event_t event){
/* CARD_ID_GRISLY_SPECTACLE	12961
Grisly Spectacle	|2|B|B
Instant
Destroy target nonartifact creature. Its controller puts a number of cards equal to that creature's power from the top of his or her library into his or her graveyard.*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_type = TYPE_ARTIFACT;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = get_power(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			mill(instance->targets[0].player, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonartifact creature.",1, NULL);
}

// gutter skulk --> vanilla

int card_horror_of_the_dim(int player, int card, event_t event){
/* CARD_ID_HORROR_OF_THE_DIM	12979
Horror of the Dim	|4|B
Creature - Horror 3/4
|U: ~ gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.) */

	return generic_shade(player, card, event, 0, MANACOST_U(1), 0, 0, 0, SP_KEYWORD_HEXPROOF);
}

int card_illness_in_the_ranks(int player, int card, event_t event)
{
  /* Illness in the Ranks	|B
   * Enchantment
   * Creature tokens get -1/-1. */

  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS)
	  && is_token(affected_card_controller, affected_card)
	  && in_play(player, card) && in_play(affected_card_controller, affected_card) && !is_humiliated(player, card, AL_STATIC))
	event_result -= 1;

  return global_enchantment(player, card, event);
}

static const char* has_mana_to_target_this(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
  if (has_mana_multi(who_chooses, MANACOST_XB(get_power(player, card), 1)))
	return NULL;
  else
	return "cannot target this";
}

int card_killing_glare(int player, int card, event_t event){
/* CARD_ID_KILLING_GLARE	12987
Killing Glare	|X|B
Instant
Destroy target creature with power X or less. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST  ){
		td.extra = target_predicate_extra(has_mana_to_target_this);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, NULL,1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		td.extra = -1;
		td.special = 0;
		td.power_requirement = x_value | TARGET_PT_LESSER_OR_EQUAL;
		char buffer[100];
		scnprintf(buffer, 100, "Select target creature with power %d or less.", x_value);
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, buffer, 1, NULL);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		td.extra = -1;
		td.special = 0;
		td.power_requirement = instance->info_slot | TARGET_PT_LESSER_OR_EQUAL;
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

static void lord_of_the_void_triggered_ability(int player, int t_player){
/* exile the top seven cards of that player's library, then put a creature card from among them onto the battlefield under your control.*/

	int amount = MIN(7, count_deck(t_player));
	if( amount ){
		int *deck = deck_ptr[t_player];
		show_deck(1-t_player, deck, amount, "Lord of the Void will exile...", 0, gs_done_008b40e0 );

		int must_select = 0;
		int iid = -1;
		int i;
		for(i=0; i<amount; i++){
			if( is_what(-1, deck[i], TYPE_CREATURE) ){
				must_select = 1;
				break;
			}
		}
		if( must_select ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
			this_test.no_shuffle = 1;
			this_test.create_minideck = amount;

			int selected = new_select_a_card(player, t_player, TUTOR_FROM_DECK, 1, AI_MAX_CMC, -1, &this_test);
			if( selected != -1 ){
				iid = deck[selected];
			}
		}
		while( amount ){
				rfg_top_card_of_deck(t_player);
				amount--;
		}
		if( iid > -1 && check_rfg(t_player, cards_data[iid].id) ){
			remove_card_from_rfg(t_player, cards_data[iid].id);
			int card_added = add_card_to_hand(player, iid);
			if( player == HUMAN && 1-player == AI ){
				add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
			}
			if( player == AI && 1-player == HUMAN ){
				remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
			}
			put_into_play(player, card_added);
		}
	}
}

int card_lord_of_the_void(int player, int card, event_t event){
  /* Lord of the Void |4|B|B|B
   * Creature — Demon 7/7
   * Flying
   * Whenever Lord of the Void deals combat damage to a player, exile the top seven cards of that player's library,
   * 		then put a creature card from among them onto the battlefield under your control. */

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_OPPONENT+DDBM_MUST_BE_COMBAT_DAMAGE) ){
	}

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		APNAP(p, 	{
						if( times_damaged[p] ){
							int i;
							for(i=0; i<times_damaged[p]; i++){
								lord_of_the_void_triggered_ability(player, p);
							}
						}
					}
		);
	}

	return 0;
}

int card_mental_vapors(int player, int card, event_t event){
/* CARD_ID_MENTAL_VAPORS	13002
Mental Vapors	|3|B
Sorcery
Target player discards a card.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			discard(instance->targets[0].player, 0, player);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_midnight_recovery(int player, int card, event_t event){
/* CARD_ID_MIDNIGHT_RECOVERY	13006
Midnight Recovery	|3|B
Sorcery
Return target creature card from your graveyard to your hand.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test);
}

static int ogre_slumlord_effect(int player, int card, event_t event)
{

  if (event == EVENT_STATIC_EFFECTS && affect_me(player, card))
  {
    card_instance_t *instance = get_card_instance(player, card);
    if (instance->damage_target_player > -1)
    {
      if (get_id(instance->damage_target_player, instance->damage_target_card) !=
          CARD_ID_OGRE_SLUMLORD)
      {
        kill_card(player, card, KILL_EXILE);
      }
    }
  }

  if (get_card_instance(player, card)->damage_target_player > -1 &&
      effect_follows_control_of_attachment(player, card, event))
  {
    return 0;
  }

  if (event == EVENT_GRAVEYARD_FROM_PLAY)
  {
    card_instance_t *instance = get_card_instance(player, card);
    if (in_play(affected_card_controller, affected_card))
    {
      int kill_code = get_card_instance(affected_card_controller, affected_card)->kill_code;
      if (kill_code)
      {
        if (instance->damage_target_player > -1)
        {
          int p = instance->damage_target_player;
          int c = instance->damage_target_card;
          if (affect_me(p, c))
          {

            instance->damage_target_player = instance->damage_target_card = -1;
            remove_status(player, card, STATUS_INVISIBLE_FX);
            if (instance->targets[11].player < 0)
            {
              instance->targets[11].player = 0;
            }
            SET_BYTE2(instance->targets[11].player) = 1;
            return 0;
          }
        }
        if (!is_token(affected_card_controller, affected_card))
        {
          count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
        }
      }
    }
  }

  int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
  if (result && !check_status(player, card, STATUS_INVISIBLE_FX))
  {
    generate_tokens_by_id(player, card, CARD_ID_RAT, BYTE0(result));
    kill_card(player, card, KILL_EXILE);
  }
  if (event == EVENT_CLEANUP && !check_status(player, card, STATUS_INVISIBLE_FX))
    kill_card(player, card, KILL_EXILE);
  return 0;
}

int card_ogre_slumlord(int player, int card, event_t event){
	/* Ogre Slumlord	|3|B|B
	 * Creature - Ogre Rogue 3/3
	 * Whenever another nontoken creature dies, you may put a 1/1 |Sblack Rat creature token onto the battlefield.
	 * Rats you control have deathtouch. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot == (intptr_t)ogre_slumlord_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &ogre_slumlord_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && ! is_token(affected_card_controller, affected_card) ){
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
		if( result ){
			int amount = BYTE0(result);
			generate_tokens_by_id(player, card, CARD_ID_RAT, amount);
		}
	}

	if( event == EVENT_ABILITIES && affected_card_controller == player && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
		has_subtype(affected_card_controller, affected_card, SUBTYPE_RAT) )
	{
		deathtouch(affected_card_controller, affected_card, event);
	}

	return 0;
}

int card_sepulchral_primordial(int player, int card, event_t event){
/* CARD_ID_SEPULCHRAL_PRIMORDIAL	13048
Sepulchral Primordial	|5|B|B
Creature - Avatar 5/4
Intimidate (This creature can't be blocked except by artifact creatures and/or creatures that share a color with it.)
When ~ enters the battlefield, for each opponent, you may put up to one target creature card from that player's graveyard onto the battlefield under your control.*/

	intimidate(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

		if( new_special_count_grave(1-player, &this_test) > 0 && ! graveyard_has_shroud(1-player) ){
			new_global_tutor(player, 1-player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		}
	}

	return 0;
}

int card_shadow_alley_denizen(int player, int card, event_t event){
/* CARD_ID_SHADOW_ALLEY_DENIZEN	13050
Shadow Alley Denizen	|B
Creature - Vampire Rogue 1/1
Whenever another |Sblack creature enters the battlefield under your control, target creature gains intimidate until end of turn.
(It can't be blocked except by artifact creatures and/or creatures that share a color with it.) */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_CREATURE") ){
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_INTIMIDATE);
			}
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_shadow_slice(int player, int card, event_t event){
/* CARD_ID_SHADOW_SLICE	13051
Shadow Slice	|4|B
Sorcery
Target opponent loses 3 life.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			lose_life(instance->targets[0].player, 3);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

// slate street ruffian --> alley_grifters

int card_smog_elemental(int player, int card, event_t event){
/* CARD_ID_SMOG_ELEMENTAL	13069
Smog Elemental	|4|B|B
Creature - Elemental 3/3
Flying
Creatures with flying your opponents control get -1/-1. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && ! is_humiliated(player, card, AL_STATIC) && in_play(player, card) ){
		if( affected_card_controller == 1-player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
			check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING)
		  ){
			event_result--;
		}
	}

	return 0;
}

// syndicate enforcer --> syndic_of_tithes

static const char* target_must_have_counters(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
  return count_counters(player, card, -1) ? NULL : "must have counters";
}

int card_thrull_parasite(int player, int card, event_t event)
{
  /* Thrull Parasite	|B
   * Creature - Thrull 1/1
   * Extort
   * |T, Pay 2 life: Remove a counter from target nonland permanent. */

  card_instance_t *instance;
  counter_t type;
  target_definition_t td;
  extort(player, card, event);
  if (event != EVENT_ACTIVATE && (uint32_t)(event - EVENT_RESOLVE_ACTIVATION) > 1 && event != EVENT_CLEANUP)
    return 0;
  default_target_definition(player, card, &td, 0x47);
  td.illegal_type = TYPE_LAND;
  td.preferred_controller = 2;
  if (event != EVENT_RESOLVE_ACTIVATION &&
      (ai_is_speculating == 1 || (player == 1 && ((unsigned char)trace_mode & 2) == 0)))
  {
    td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = (intptr_t)target_must_have_counters;
  }
  if (event == EVENT_RESOLVE_ACTIVATION)
  {
    if (valid_target(&td))
    {
      instance = get_card_instance(player, card);
      type = choose_existing_counter_type(player, player, card, instance->targets[0].player,
                                          instance->targets[0].card, CECT_REMOVE, -1, -1);
      if (type != COUNTER_invalid)
        remove_counters(player, card, instance->targets[0].player, instance->targets[0].card, type,
                        1);
    }
  }
  return generic_activated_ability(player, card, event, 5, 0, 0, 0, 0, 0, 0, 2, &td,
                                   "TARGET_PERMANENT");
}

int card_undercity_informer(int player, int card, event_t event){
/* CARD_ID_UNDERCITY_INFORMER	13088
Undercity Informer	|2|B
Creature - Human Rogue 2/3
|1, Sacrifice a creature: Target player reveals cards from the top of his or her library until he or she reveals a land card,
then puts those cards into his or her graveyard. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_LAND);
			reveal_card_until_you_reveal_test(instance->targets[0].player, instance->targets[0].player, &test, RCUYRT_MILL_REST);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE, MANACOST_X(1), 0, &td, "TARGET_PLAYER");
}

int card_undercity_plague(int player, int card, event_t event){
/* CARD_ID_UNDERCITY_PLAGUE	13089
Undercity Plague	|4|B|B
Sorcery
Target player loses 1 life, discards a card, then sacrifices a permanent.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player,
its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			lose_life(instance->targets[0].player, 1);
			discard(instance->targets[0].player, 0, player);
			impose_sacrifice(player, card, instance->targets[0].player, 1, TYPE_PERMANENT, 0, 0, 0, 0, 0, 0, 0, -1, 0);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER",1, NULL);
}

int card_wight_of_precint_six(int player, int card, event_t event){
/* CARD_ID_WIGHT_OF_PRECINCT_SIX	13102
Wight of Precinct Six	|1|B
Creature - Zombie 1/1
~ gets +1/+1 for each creature card in your opponents' graveyards. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		event_result+=count_graveyard_by_type(1-player, TYPE_CREATURE);
	}

	return 0;
}

// Red

int card_bomber_corps(int player, int card, event_t event)
{
  /* Bomber Corps	|1|R	0x200991d
   * Creature - Human Soldier 1/2
   * Battalion - Whenever ~ and at least two other creatures attack, ~ deals 1 damage to any target.
   */
  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
    td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
    td.allow_cancel = 0;

    card_instance_t *instance = get_card_instance(player, card);

    if (can_target(&td) && pick_target(&td, "TARGET_ANY"))
    {
      damage_target0(player, card, 1);
    }
    instance->number_of_targets = 0;
  }
  return 0;
}

int card_crackling_perimeter(int player, int card, event_t event){
/* CARD_ID_CRACKLING_PERIMETER	12914
Crackling Perimeter	|1|R
Enchantment
Tap an untapped Gate you control: ~ deals 1 damage to each opponent. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.illegal_abilities = 0;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.required_subtype = SUBTYPE_GATE;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) &&
			new_pick_target(&td, "Select an untapped Gate you control.", 0, 1 | GS_LITERAL_PROMPT)
		  ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		damage_player(1-player, 1, instance->parent_controller, instance->parent_card);
	}

	return 0;
}

// ember beast --> mogg flunkies

int card_firefist_striker(int player, int card, event_t event)
{
  /* CARD_ID_FIREFIST_STRIKER	12942
  Firefist Striker	|1|R
  Creature - Human Soldier 2/1
  Battalion - Whenever ~ and at least two other creatures attack, target creature can't block this
  turn. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE);
    td.allow_cancel = 0;

    card_instance_t *instance = get_card_instance(player, card);

    if (can_target(&td) && pick_target(&td, "TARGET_CREATURE"))
    {
      pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card,
                             0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
    }
    instance->number_of_targets = 0;
  }
  return 0;
}

int card_five_alarm_fire(int player, int card, event_t event)
{
  /* Five-Alarm Fire	|1|R|R	0x2009931
   * Enchantment
   * Whenever a creature you control deals combat damage, put a blaze counter on ~.
   * Remove five blaze counters from ~: ~ deals 5 damage to any target. */

  int result;
  card_instance_t *instance;
  target_definition_t td;
  result = subtype_deals_damage(player, card, event, player, -1, 4);
  if (result != 0)
  {
    instance = get_card_instance(player, card);
    add_counters(player, card, player, card, COUNTER_BLAZE, instance->targets[1].card);
    instance->targets[1].card = 0;
  }
  if (event == EVENT_ACTIVATE)
  {
    default_target_definition(player, card, &td, 0x102);
    td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
  }
  else
  {
    if ((1 < (uint32_t)(event - EVENT_RESOLVE_ACTIVATION)) && (event != EVENT_CLEANUP))
    {
      result = global_enchantment(player, card, event);
      return result;
    }
    default_target_definition(player, card, &td, 0x102);
    td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
    if (event == EVENT_RESOLVE_ACTIVATION)
    {
      result = valid_target(&td);
      if (result != 0)
      {
        damage_target0(player, card, 5);
      }
    }
  }
  result = generic_activated_ability(player, card, event, 4, 0, 0, 0, 0, 0, 0, 0x1120500, &td,
                                     "TARGET_ANY");
  return result;
}

int card_foundry_street_denizen(int player, int card, event_t event){
/* CARD_ID_FOUNDRY_STREET_DENIZEN	12948
Foundry Street Denizen	|R
Creature - Goblin Warrior 1/1
Whenever another |Sred creature enters the battlefield under your control, ~ gets +1/+0 until end of turn. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_RED);
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		pump_until_eot_merge_previous(player, card, player, card, 1, 0);
	}

	return 0;
}

int card_furious_resistance(int player, int card, event_t event){
	/* Furious Resistance	|R
	 * Instant
	 * Target blocking creature gets +3/+0 and gains first strike until end of turn. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.required_state = TARGET_STATE_BLOCKING;
	return vanilla_pump(player, card, event, &td, 3, 0, KEYWORD_FIRST_STRIKE, 0);
}

int card_hellkite_tyrant(int player, int card, event_t event){

	/* Hellkite Tyrant	|4|R|R
	 * Creature - Dragon 6/5
	 * Flying, trample
	 * Whenever ~ deals combat damage to a player, gain control of all artifacts that player controls.
	 * At the beginning of your upkeep, if you control twenty or more artifacts, you win the game. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY || event == EVENT_SHOULD_AI_PLAY ){
		if( count_subtype(player, TYPE_ARTIFACT, -1) >= 20 ){
			lose_the_game(1-player);
		}
	}

	if (event == EVENT_SHOULD_AI_PLAY){
		int artifacts = count_subtype(player, TYPE_ARTIFACT, -1) - 10;
		if (artifacts > 10){
			if (player == AI){
				ai_modifier += artifacts * artifacts * artifacts;
			} else if (artifacts >= 5){
				ai_modifier -= artifacts * artifacts * artifacts;
			}
		}
	}

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ARTIFACT);
		APNAP(p,{
					if( times_damaged[p] ){
						new_manipulate_all(player, card, p, &this_test, ACT_GAIN_CONTROL);
					}
				}
		);
	}

	return 0;
}

int card_hellraiser_goblin(int player, int card, event_t event){
/* CARD_ID_HELLRAISER_GOBLIN	12973
Hellraiser Goblin	|2|R
Creature - Goblin Berserker 2/2
Creatures you control have haste and attack each combat if able. */

	if (event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) &&
		! is_humiliated(player, card, AL_STATIC)
	  ){
		haste(affected_card_controller, affected_card, event);
	}

	all_must_attack_if_able(player, event, -1);

	return 0;
}

int card_homing_lightning(int player, int card, event_t event){
/* CARD_ID_HOMING_LIGHTNING	12978
Homing Lightning	|2|R|R
Instant
~ deals 4 damage to target creature and each other creature with the same name as that creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_creature_and_all_the_others_with_the_same_name(player, card, instance->targets[0].player, instance->targets[0].card, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

static int legion_loyalist_effect(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_ABILITIES && affect_me(p, c) ){
			event_result |= KEYWORD_FIRST_STRIKE | KEYWORD_TRAMPLE;
		}

		if( event == EVENT_BLOCK_LEGALITY ){
			if( p == attacking_card_controller && c == attacking_card ){
				if( is_token(affected_card_controller, affected_card) ){
					event_result = 1;
				}
			}
		}
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_legion_loyalist(int player, int card, event_t event)
{
  /* CARD_ID_LEGION_LOYALIST	12993
  Legion Loyalist	|R
  Creature - Goblin Soldier 1/1
  Haste
  Battalion - Whenever ~ and at least two other creatures attack, creatures you control gain first
  strike and trample until end of turn and can't be blocked by creature tokens this turn. */

  haste(player, card, event);
  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    test_definition_t this_test;
    default_test_definition(&this_test, TYPE_CREATURE);
    add_legacy_effect_to_all(player, card, &legion_loyalist_effect, player, &this_test);
  }
  return 0;
}

int card_madcap_skills(int player, int card, event_t event){
	/* Madcap Skills	|1|R
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +3/+0 and has menace. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		menace(instance->damage_target_player, instance->damage_target_card, event);
	}
	return generic_aura(player, card, event, player, 3, 0, 0, 0, 0, 0, 0);
}

int card_mark_for_death(int player, int card, event_t event){
/* CARD_ID_MARK_FOR_DEATH	12998
Mark for Death	|3|R
Sorcery
Target creature an opponent controls blocks this turn if able. Untap that creature. Other creatures that player controls can't block this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_MUST_BLOCK);
			state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
			pump_subtype_until_eot(player, card, instance->targets[0].player, -1, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
			state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_massive_raid(int player, int card, event_t event){
	/* Massive Raid	|1|R|R	0x2009968
	 * Instant
	 * ~ deals damage to any target equal to the number of creatures you control. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, count_subtype(player, TYPE_CREATURE, -1));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_molten_primordial(int player, int card, event_t event){
/* CARD_ID_MOLTEN_PRIMORDIAL	13011
Molten Primordial	|5|R|R
Creature - Avatar 6/4
Haste
When ~ enters the battlefield, for each opponent, gain control of up to one target creature that player controls until end of turn.
Untap those creatures. They gain haste until end of turn. */

	haste(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( pick_target(&td, "TARGET_CREATURE") ){
				effect_act_of_treason(player, card, instance->targets[0].player, instance->targets[0].card);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_mugging(int player, int card, event_t event){
/* CARD_ID_MUGGING	13013
Mugging	|R
Sorcery
~ deals 2 damage to target creature. That creature can't block this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
			damage_creature(instance->targets[0].player, instance->targets[0].card, 2, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_ripscale_predators(int player, int card, event_t event){
	/* Ripscale Predator	|4|R|R
	 * Creature - Lizard 6/5
	 * Menace */

	menace(player, card, event);
	return 0;
}

int card_scorchwalker(int player, int card, event_t event){
/* CARD_ID_SCORCHWALKER	13047
Scorchwalker	|3|R
Creature - Elemental 5/1
Bloodrush - |1|R|R, Discard ~: Target attacking creature gets +5/+1 until end of turn. */

	return bloodrush(player, card, event, MANACOST_XR(1, 2), 5, 1, 0, 0);
}

int card_skinbrand_goblin(int player, int card, event_t event){
/* CARD_ID_SKINBRAND_GOBLIN	13063
Skinbrand Goblin	|1|R
Creature - Goblin Warrior 2/1
Bloodrush - |R, Discard ~: Target attacking creature gets +2/+1 until end of turn. */

	return bloodrush(player, card, event, MANACOST_R(1), 2, 1, 0, 0);
}

static int skullcrack_legacy(int player, int card, event_t event){

	if( (event == EVENT_PREVENT_DAMAGE || event == EVENT_CHECK_DAMAGE_PREVENTABILITY) ){
		card_instance_t *source = get_card_instance(affected_card_controller, affected_card);
		if( damage_card == source->internal_card_id ){
			state_untargettable(affected_card_controller, affected_card, 1);
		}
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) )
	{
		player_bits[0] |= PB_CANT_GAIN_LIFE;
		player_bits[1] |= PB_CANT_GAIN_LIFE;
	}

	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_skullcrack(int player, int card, event_t event){
	/* Skullcrack	|1|R	0x2009986
	 * Instant
	 * Players can't gain life this turn. Damage can't be prevented this turn. ~ deals 3 damage to target player or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			create_legacy_effect(player, card, &skullcrack_legacy);
			damage_target0(player, card, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER_OR_PLANESWALKER", 1, NULL);
}

int card_structural_colapse(int player, int card, event_t event){
/* CARD_ID_STRUCTURAL_COLLAPSE	13075
Structural Collapse	|5|R
Sorcery
Target player sacrifices an artifact and a land. ~ deals 2 damage to that player. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int sac[2] = {-1, -1};

			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
			sac[0] = new_sacrifice(player, card, instance->targets[0].player, SAC_JUST_MARK|SAC_CAUSED|SAC_RETURN_CHOICE|SAC_NO_CANCEL,
									&test);

			new_default_test_definition(&test, TYPE_ARTIFACT, "Select an artifact to sacrifice.");
			sac[1] = new_sacrifice(player, card, instance->targets[0].player, SAC_JUST_MARK|SAC_CAUSED|SAC_RETURN_CHOICE|SAC_NO_CANCEL,
									&test);
			int i;
			for(i=0; i<2; i++){
				if( sac[i] ){
					kill_card(BYTE2(sac[i]), BYTE3(sac[i]), KILL_SACRIFICE);
				}
			}

			damage_player(instance->targets[0].player, 2, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_tin_street_market(int player, int card, event_t event){
/* CARD_ID_TIN_STREET_MARKET	13082
Tin Street Market	|4|R
Enchantment - Aura
Enchant land
Enchanted land has "|T, Discard a card: Draw a card." */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				draw_cards(player, 1);
			}
			return generic_activated_ability(t_player, t_card, event, GAA_UNTAPPED|GAA_DISCARD, MANACOST0, 0, NULL, NULL);
		}
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;
	td.allowed_controller = player;

	return targeted_aura(player, card, event, &td, "TARGET_LAND");
}

int card_towering_thunderfist(int player, int card, event_t event){
/* CARD_ID_TOWERING_THUNDERFIST	13085
Towering Thunderfist	|4|R
Creature - Giant Soldier 4/4
|W: ~ gains vigilance until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_W(1), 0, 0, 0, SP_KEYWORD_VIGILANCE);
}

int card_viashino_shanktail(int player, int card, event_t event)
{
  /* CARD_ID_VIASHINO_SHANKTAIL	13094
Viashino Shanktail	|3|R
Creature - Viashino Warrior 3/1
First strike
Bloodrush - |2|R, Discard ~: Target attacking creature gets +3/+1 and gains first strike until end of turn. */

  if (event == EVENT_CHECK_ABILITIES)
  {
    if (affected_card_controller == player && card_viashino_shanktail(player, card, EVENT_CAN_ACTIVATE_FROM_HAND))
    {
      check_abilities_keywords |= KEYWORD_FIRST_STRIKE;

    }
  }
  else if (IS_ACTIVATING_FROM_HAND(event))
    return bloodrush(player, card, event, MANACOST_XR(2, 1), 3, 1, KEYWORD_FIRST_STRIKE, 0);
  return 0;
}

int card_warmind_infantry(int player, int card, event_t event)
{
  /* CARD_ID_WARMIND_INFANTRY	13098
  Warmind Infantry	|2|R
  Creature - Elemental Soldier 2/3
  Battalion - Whenever ~ and at least two other creatures attack, ~ gets +2/+0 until end of turn. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_until_eot(player, card, player, card, 2, 0);
  }
  return 0;
}

int card_wrecking_ogre(int player, int card, event_t event)
{
  /* CARD_ID_WRECKING_OGRE	13105
Wrecking Ogre	|4|R
Creature - Ogre Warrior 3/3
Double strike
Bloodrush - |3|R|R, Discard ~: Target attacking creature gets +3/+3 and gains double strike until end of turn. */

  if (event == EVENT_CHECK_ABILITIES)
  {
    if (affected_card_controller == player && card_wrecking_ogre(player, card, EVENT_CAN_ACTIVATE_FROM_HAND))
    {
      check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
      check_abilities_power += get_power(affected_card_controller, affected_card);
    }
  }
  else if (IS_ACTIVATING_FROM_HAND(event))
    return bloodrush(player, card, event, MANACOST_XR(3, 2), 3, 3, KEYWORD_DOUBLE_STRIKE, 0);
  return 0;
}

// Green

// Adaptive Snapjaw --> cloudfin_raptor

int card_alpha_autority(int player, int card, event_t event)
{
  /* CARD_ID_ALPHA_AUTHORITY	12880
   * Alpha Authority	|1|G
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature has hexproof and can't be blocked by more than one creature. */

  card_instance_t *instance;
  int result;
  instance = in_play(player, card);
  if (instance != NULL)
  {
    result = is_humiliated(player, card, AL_STATIC);
    if (result == 0)
    {
      instance = get_card_instance(player, card);
      if (-1 < instance->damage_target_player)
      {
        instance = get_card_instance(player, card);
        if (((event == EVENT_ABILITIES) && (instance->damage_target_card == affected_card)) &&
            (instance->damage_target_player == affected_card_controller))
        {
          result = is_humiliated(player, card, AL_STATIC);
          if (result == 0)
          {
            maxblockers_1(affected_card_controller, affected_card, EVENT_ABILITIES);
          }
        }
      }
    }
  }
  result = generic_aura(player, card, event, player, 0, 0, 0, 0x800000, 0, 0, 0);
  return result;
}

int card_burst_of_strength(int player, int card, event_t event){
/* CARD_ID_BURST_OF_STRENGTH	12904
Burst of Strength	|G
Instant
Put a +1/+1 counter on target creature and untap it. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, 1);
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

// crocanura --> cloudfin_raptor

int card_crowned_ceratok(int player, int card, event_t event){
/* CARD_ID_CROWNED_CERATOK	12916
Crowned Ceratok	|3|G
Creature - Rhino 4/3
Trample
Each creature you control with a +1/+1 counter on it has trample. */

	if( event == EVENT_ABILITIES && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && ! is_humiliated(player, card, AL_STATIC) ){
		if( count_1_1_counters(affected_card_controller, affected_card) > 0 ){
			event_result |= KEYWORD_TRAMPLE;
		}
	}
	return 0;
}

int card_disciple_of_the_old_ways(int player, int card, event_t event){
/* CARD_ID_DISCIPLE_OF_THE_OLD_WAYS	12929
Disciple of the Old Ways	|1|G
Creature - Human Warrior 2/2
|R: ~ gains first strike until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_R(1), 0, 0, KEYWORD_FIRST_STRIKE, 0);
}

int card_experiment_one(int player, int card, event_t event){
/* CARD_ID_EXPERIMENT_ONE	12940
Experiment One	|G
Creature - Human Ooze 1/1
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature,
put a +1/+1 counter on this creature.)
Remove two +1/+1 counters from ~: Regenerate ~. */

	evolve(player, card, event);

	if( event == EVENT_CAN_ACTIVATE && count_1_1_counters(player, card) > 1 ){
		return regeneration(player, card, event, MANACOST0);
	}

	if( event == EVENT_ACTIVATE ){
		regeneration(player, card, event, MANACOST0);
		if( spell_fizzled != 1 ){
			remove_counters(player, card, player, card, COUNTER_P1_P1, 2);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return regeneration(player, card, event, MANACOST0);
	}

	return 0;
}

int card_forced_adaption(int player, int card, event_t event){
/*CARD_ID_FORCED_ADAPTATION	12945
Forced Adaptation	|G
Enchantment - Aura
Enchant creature
At the beginning of your upkeep, put a +1/+1 counter on enchanted creature. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);

		upkeep_trigger_ability(player, card, event, instance->damage_target_player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			add_counters(player, card, instance->damage_target_player, instance->damage_target_card, COUNTER_P1_P1, 1);
		}
	}

	if (!IS_AURA_EVENT(player, card, event) && event != EVENT_STATIC_EFFECTS){ return 0; }

	return vanilla_aura(player, card, event, player);
}

int card_giant_adephage(int player, int card, event_t event){
	/* Giant Adephage	|5|G|G
	 * Creature - Insect 7/7
	 * Trample
	 * Whenever ~ deals combat damage to a player, put a token onto the battlefield that's a copy of ~. */

	int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE);
	if( result ){
		int amount = BYTE0(result) + BYTE1(result);

		token_generation_t token;
		copy_token_definition(player, card, &token, player, card);
		token.qty = amount;
		generate_token(&token);
	}

	return 0;
}

int card_greenside_watcher(int player, int card, event_t event){
/* CARD_ID_GREENSIDE_WATCHER	12959
Greenside Watcher	|1|G
Creature - Elf Druid 2/1
|T: Untap target Gate. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;
	td.required_subtype = SUBTYPE_GATE;
	if( player == AI ){
		td.required_state = TARGET_STATE_TAPPED;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST0, 0,
									&td, "Select target Gate.");
}

int card_gyre_sage(int player, int card, event_t event){
/* CARD_ID_GYRE_SAGE	12970
Gyre Sage	|1|G
Creature - Elf Druid 1/2
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature,
put a +1/+1 counter on this creature.)
|T: Add |G to your mana pool for each +1/+1 counter on ~. */

	evolve(player, card, event);

	if( event == EVENT_CAN_ACTIVATE && (player != AI || count_1_1_counters(player, card) > 0) ){
		return mana_producer(player, card, event);
	}

	if(event == EVENT_ACTIVATE ){
		produce_mana_tapped(player, card, COLOR_GREEN, count_1_1_counters(player, card));
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
		declare_mana_available(player, COLOR_GREEN, count_1_1_counters(player, card));
	}

	return 0;
}

static int hindervines_legacy(int player, int card, event_t event)
{
	card_instance_t* damage = combat_damage_being_prevented(event);
	if (damage
		&& (damage->targets[3].player & TYPE_CREATURE)	// probably redundant to status check
		&& count_1_1_counters(damage->damage_source_player, damage->damage_source_card) <= 0 )
	{
		int amount = damage->info_slot;
		prevent_damage(affected_card_controller, affected_card, amount);
	}

	if (event == EVENT_CLEANUP)
		kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_hindervines(int player, int card, event_t event){
/* CARD_ID_HINDERVINES	12975
Hindervines	|2|G
Instant
Prevent all combat damage that would be dealt this turn by creatures with no +1/+1 counters on them. */

	if( event == EVENT_RESOLVE_SPELL ){
		create_legacy_effect(player, card, &hindervines_legacy);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ivy_lane_denizen(int player, int card, event_t event)
{
  /* CARD_ID_IVY_LANE_DENIZEN	12985
   * Ivy Lane Denizen	|3|G
   * Creature - Elf Warrior 2/3
   * Whenever another |Sgreen creature enters the battlefield under your control, put a +1/+1 counter on target creature. */

  target_definition_t td;
  card_instance_t *instance;
  int result;


  if ((((trigger_condition == TRIGGER_COMES_INTO_PLAY) && (card == affected_card)) &&
       (player == affected_card_controller)) &&
      (reason_for_trigger_controller == player))
  {
    test_definition_t this_test;
    default_test_definition(&this_test, 2);
    this_test.color = get_sleighted_color_test(player, card, 8);
    this_test.not_me = 1;
    etb_ability_global(player, event, 2, TYPE_NONE, &this_test, player, card);
  }
  if (event != EVENT_ETB)
  {
    return 0;
  }
  default_target_definition(player, card, &td, 2);
  td.preferred_controller = (int32_t)(player);
  instance = get_card_instance(player, card);
  result = can_target(&td);
  if (result != 0)
  {
    result = pick_target(&td, "TARGET_CREATURE");
    if (result != 0)
    {
      add_counters(player, card, instance->targets[0].player, instance->targets[0].card,
                               COUNTER_P1_P1, 1);
    }
  }
  instance->number_of_targets = '\0';
  return 0;
}

int card_miming_slime(int player, int card, event_t event){
/* CARD_ID_MIMING_SLIME	13008
Miming Slime	|2|G
Sorcery
Create an X/X |Sgreen Ooze creature token, where X is the greatest power among creatures you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_OOZE, &token);
		token.pow = get_highest_power(player);
		token.tou = get_highest_power(player);
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ooze_flux(int player, int card, event_t event)
{
  /* Ooze Flux	|3|G
   * Enchantment
   * |1|G, Remove one or more +1/+1 counters from among creatures you control: Put an X/X |Sgreen Ooze creature token onto the
   * 		battlefield, where X is the number of +1/+1 counters removed this way. */

  card_instance_t *instance;
  int target_available;
  int opponent_power;
  int removed_counters;
  token_generation_t token;
  target_definition_t td;

  if ((event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE))
  {
    default_target_definition(player, card, &td, 2);
    td.illegal_abilities = 0;
    td.allowed_controller = player;
    td.preferred_controller = player;
    td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
    td.extra = 0;
    instance = get_card_instance(player, card);
    if (event == EVENT_CAN_ACTIVATE)
    {
      return generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 4, 1, 0, 0, 1, 0, 0, 0,
                                       &td, NULL);
    }
    if (event == EVENT_ACTIVATE)
    {
      if (charge_mana_for_activated_ability(player, card, 1, 0, 0, 1, 0, 0) == 0)
      {
        return 0;
      }
      removed_counters = 0;
      opponent_power = get_highest_power(1 - player);
      do
      {
        target_available = can_target(&td);
        if ((target_available == 0) ||
            (target_available = new_pick_target(
                 &td, "Select a creature your control with a +1/+1 counter.", 0, 0x80),
             target_available == 0))
          break;
        removed_counters = removed_counters + 1;
        remove_counters(player, card, instance->targets[0].player, instance->targets[0].card,
                        COUNTER_P1_P1, 1);
        instance->number_of_targets = '\0';
      } while ((player != 1) || (removed_counters < opponent_power));
      if (0 < removed_counters)
      {
        instance->info_slot = removed_counters;
        return 0;
      }
      spell_fizzled = 1;
      return 0;
    }
  }
  else
  {
    if ((event != EVENT_RESOLVE_ACTIVATION) && (event != EVENT_CLEANUP))
    {
      return global_enchantment(player, card, event);
    }
    default_target_definition(player, card, &td, 2);
    td.illegal_abilities = 0;
    td.allowed_controller = player;
    td.preferred_controller = player;
    td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
    td.extra = 0;
    instance = get_card_instance(player, card);
  }
  if (event != EVENT_RESOLVE_ACTIVATION)
  {
    return 0;
  }
  default_token_definition(instance->parent_controller, instance->parent_card, CARD_ID_OOZE, &token);
  token.pow = instance->info_slot;
  token.tou = token.pow;
  generate_token(&token);
  return 0;
}

int card_predators_rapport(int player, int card, event_t event){
/* CARD_ID_PREDATORS_RAPPORT	13029
Predator's Rapport	|2|G
Instant
Choose target creature you control. You gain life equal to that creature's power plus its toughness. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = get_power(instance->targets[0].player, instance->targets[0].card)+
						get_toughness(instance->targets[0].player, instance->targets[0].card);
			gain_life(player, amount);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_rust_scarab(int player, int card, event_t event){
/* CARD_ID_RUST_SCARAB	13042
Rust Scarab	|4|G
Creature - Insect 4/5
Whenever ~ becomes blocked, you may destroy target artifact or enchantment defending player controls. */

	if( event == EVENT_DECLARE_BLOCKERS && is_attacking(player, card) && ! is_unblocked(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
		td.allowed_controller = 1-player;
		td.preferred_controller = 1-player;

		if( can_target(&td) && pick_target(&td, "DISENCHANT") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_scab_clan_charger(int player, int card, event_t event){
/* CARD_ID_SCAB_CLAN_CHARGER	13045
Scab-Clan Charger	|3|G
Creature - Centaur Warrior 2/4
Bloodrush - |1|G, Discard ~: Target attacking creature gets +2/+4 until end of turn. */

	return bloodrush(player, card, event, MANACOST_XG(1, 1), 2, 4, 0, 0);
}

int card_serene_remembrance(int player, int card, event_t event)
{
  /* Serene Remembrance	|G
   * Sorcery
   * Shuffle ~ and up to three target cards from a single graveyard into their owners' libraries. */

  if (event == EVENT_CAN_CAST)
		return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);

  if (event == EVENT_CAST_SPELL)
	{
	  card_instance_t* instance = get_card_instance(player, card);

	  target_definition_t td;
	  base_target_definition(player, card, &td, 0);
	  td.zone = TARGET_ZONE_PLAYERS;

	  load_text(0, "TARGET_GRAVEYARD");
	  if (!select_target(player, card-1000, &td, text_lines[0], &instance->targets[4]))
		{
		  cancel = 1;
		  return 0;
		}

	  if (graveyard_has_shroud(instance->targets[4].player))
		{
		  int i;
		  for (i = 0; i < 3; ++i)
			instance->targets[i].player = instance->targets[i].card = -1;
		}
	  else
		select_multiple_cards_from_graveyard(player, instance->targets[4].player, 0, AI_MAX_VALUE, NULL, 3, &instance->targets[0]);
	}

  if (event == EVENT_RESOLVE_SPELL)
	{
	  card_instance_t* instance = get_card_instance(player, card);

	  int i, num_validated = 0, num_targeted = 0;
	  for (i = 0; i < 3; ++i)
		if (instance->targets[i].card != -1)
		  {
			++num_targeted;
			int selected = validate_target_from_grave(player, card, instance->targets[4].player, i);
			if (selected != -1)
			  {
				from_graveyard_to_deck(instance->targets[4].player, selected, 2);
				++num_validated;
			  }
		  }

	  if (num_validated == 0 && num_targeted > 0)
		{
		  spell_fizzled = 1;
		  kill_card(player, card, KILL_DESTROY);
		}
	  else
		{
		  shuffle_into_library(player, card);
		  if (instance->targets[4].player != player)
			shuffle(instance->targets[4].player);
		}
	}

	return 0;
}

int card_skarrg_goliath(int player, int card, event_t event){
/* CARD_ID_SKARRG_GOLIATH	13061
Skarrg Goliath	|6|G|G
Creature - Beast 9/9
Trample
Bloodrush - |5|G|G, Discard ~: Target attacking creature gets +9/+9 and gains trample until end of turn. */

	return bloodrush(player, card, event, MANACOST_XG(5, 2), 9, 9, KEYWORD_TRAMPLE, 0);
}

int card_slaughterhorn(int player, int card, event_t event){
/* CARD_ID_SLAUGHTERHORN	13068
Slaughterhorn	|2|G
Creature - Beast 3/2
Bloodrush - |G, Discard ~: Target attacking creature gets +3/+2 until end of turn. */

	return bloodrush(player, card, event, MANACOST_G(1), 3, 2, 0, 0);
}

// spire tracer --> orchard spirit

int card_sylvan_primordial(int player, int card, event_t event){
/* CARD_ID_SYLVAN_PRIMORDIAL	13077
Sylvan Primordial	|5|G|G
Creature - Avatar 6/8
Reach
When ~ enters the battlefield, for each opponent, destroy target noncreature permanent that player controls.
For each permanent destroyed this way, search your library for |Ha Forest card and put that card onto the battlefield tapped. Then shuffle your library. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_CREATURE;
		td.allowed_controller = 1-player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			if( new_pick_target(&td, "Select target noncreature permanent.", 0, 0) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, get_hacked_land_text(player, card, "Select %a card.", SUBTYPE_FOREST));
				this_test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &this_test);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_tower_defence(int player, int card, event_t event){
/* CARD_ID_TOWER_DEFENSE	13084
Tower Defense	|1|G
Instant
Creatures you control get +0/+5 and gain reach until end of turn. */

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, player, -1, 0, 5, KEYWORD_REACH, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_verdant_haven(int player, int card, event_t event){
/* CARD_ID_VERDANT_HAVEN	13093
Verdant Haven	|2|G
Enchantment - Aura
Enchant land
When ~ enters the battlefield, you gain 2 life.
Whenever enchanted land is tapped for mana, its controller adds one mana of any color to his or her mana pool (in addition to the mana the land produces).*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 2);
	}

	return wild_growth_aura_all_one_color(player, card, event, -1, COLOR_TEST_ANY_COLORED, 1);
}

int card_wasteland_viper(int player, int card, event_t event){
/* CARD_ID_WASTELAND_VIPER	13099
Wasteland Viper	|G
Creature - Snake 1/2
Deathtouch
Bloodrush - |G, Discard ~: Target attacking creature gets +1/+2 and gains deathtouch until end of turn. */

	deathtouch(player, card, event);
	return bloodrush(player, card, event, MANACOST_G(1), 1, 2, 0, SP_KEYWORD_DEATHTOUCH);
}

// wildwood rebirth --> raise dead

// Gold

int card_alms_beast(int player, int card, event_t event)
{
/* CARD_ID_ALMS_BEAST	12879
Alms Beast	|2|W|B
Creature - Beast 6/6
Creatures blocking or blocked by ~ have lifelink. */

  if (event == EVENT_ABILITIES
	  && affected_card_controller == 1-player
	  && !is_humiliated(player, card, AL_STATIC)
	  && is_blocking_or_blocked_by(player, card, affected_card_controller, affected_card))
	lifelink(affected_card_controller, affected_card, event);

  return 0;
}

int card_assemble_the_legion(int player, int card, event_t event){

	/* Assemble the Legion	|3|R|W
	 * Enchantment
	 * At the beginning of your upkeep, put a muster counter on ~. Then put a 1/1 |Sred and |Swhite Soldier creature token with haste onto the battlefield for
	 * each muster counter on ~. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		add_counters(player, card, player, card, COUNTER_MUSTER, 1);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SOLDIER, &token);
		token.qty = count_counters(player, card, COUNTER_MUSTER);
		token.color_forced = COLOR_TEST_RED | COLOR_TEST_WHITE;
		token.s_key_plus = SP_KEYWORD_HASTE;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

int card_aurelia_the_warleader(int player, int card, event_t event){
/* CARD_ID_AURELIA_THE_WARLEADER	12886
Aurelia, the Warleader	|2|R|R|W|W
Legendary Creature - Angel 3/4
Flying, vigilance, haste
Whenever ~ attacks for the first time each turn, untap all creatures you control. After this phase, there is an additional combat phase. */

	check_legend_rule(player, card, event);
	haste(player, card, event);
	vigilance(player, card, event);
	if (get_card_instance(player, card)->targets[2].player != 66){
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	}
	if (event == EVENT_DAT_ABILITY){
		extra_combat_effect(player, card, event, 1, NULL, 1);
		get_card_instance(player, card)->targets[2].player = 66;
	}
	else if (event == EVENT_CLEANUP){
		get_card_instance(player, card)->targets[2].player = 0;
	}
	return 0;
}

int card_aurelias_fury(int player, int card, event_t event){
/* CARD_ID_AURELIAS_FURY	12887
Aurelia's Fury	|X|R|W
Instant
~ deals X damage divided as you choose among any number of target creatures and/or players. Tap each creature dealt damage this way.
Players dealt damage this way can't cast noncreature spells this turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && can_target(&td) ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
		int i;
		for(i=0; i<instance->info_slot; i++){
			new_pick_target(&td, "TARGET_ANY", i, 1);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		//All the "side effects" of damage is done into "effect_damage.c" in "damage_effects.c"
		int players_damaged[2] = {0, 0};
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				if( instance->targets[i].card == -1 ){
					int dmg = damage_player(instance->targets[i].player, 1, player, card);
					if( ! players_damaged[instance->targets[i].player] ){//No more than 1 emblem per player
						players_damaged[instance->targets[i].player] = 1;
						// Weirdly, damage dealt to a player is "controlled" by that player
						get_card_instance(instance->targets[i].player, dmg)->targets[10].card = CARD_ID_AURELIAS_FURY;
					}
				}
				else{
					int dmg = damage_creature(instance->targets[i].player, instance->targets[i].card, 1, player, card);
					if( is_what(instance->targets[i].player, instance->targets[i].card, TYPE_CREATURE) ){
							get_card_instance(player, dmg)->targets[3].card |= DMG_TAP_IF_DEALT_DAMAGE_THIS_WAY;
					}
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_bane_alley_broker(int player, int card, event_t event){
  /* Bane Alley Broker |1|U|B
   * Creature � Human Rogue 0/3, 1UB (3)
   * {T}: Draw a card, then exile a card from your hand face down. You may look at cards exiled with Bane Alley Broker.
   * {U}{B}, {T}: Return a card exiled with Bane Alley Broker to its owner's hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_DRAW_EXILE = 1,
		CHOICE_RETURN_EXILED,
		CHOICE_SHOW_EXILED
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			return 1;
		}
		if( player == HUMAN && exiledby_choose(player, card, CARD_ID_BANE_ALLEY_BROKER, EXBY_FIRST_FOUND, 0, "Card", 1) ){
			 return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_BU(1, 1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		intptr_t check_exile = exiledby_choose(player, card, CARD_ID_BANE_ALLEY_BROKER, EXBY_FIRST_FOUND, 0, "Card", 1) ;
		int abilities[4] = {
							0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_BU(1, 1), 0, NULL, NULL) && check_exile,
							player == HUMAN && check_exile
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Draw and exile", abilities[1], 5,
							"Pick a card from exile", abilities[2], 10,
							"Show exiled cards", abilities[3], 0);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SHOW_EXILED ){
			exiledby_choose(player, card, CARD_ID_BANE_ALLEY_BROKER, EXBY_CHOOSE, 0, "Card", 1);
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_DRAW_EXILE ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		}
		if( choice == CHOICE_RETURN_EXILED ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_BU(1, 1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DRAW_EXILE ){
			draw_cards(player, 1);
			if( hand_count[player] > 0 ){
				int leg = 0, idx = 0;
				char buffer[100];
				scnprintf(buffer, 100, "Select a card to exile");
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, buffer);
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 1, AI_MIN_VALUE, -1, &this_test);
				exiledby_remember(instance->parent_controller, instance->parent_card, player,
									get_original_internal_card_id(instance->parent_controller, selected), &leg, &idx);
				rfg_card_in_hand(instance->parent_controller, selected);
			}
		}
		if( instance->info_slot == CHOICE_RETURN_EXILED ){
			intptr_t rval = exiledby_choose(player, instance->parent_card, CARD_ID_BANE_ALLEY_BROKER, EXBY_CHOOSE, 0,
										"Card", 1);
			int* loc = (int*)rval;
			if( loc ){
				int *loc2 = exiledby_find(player, instance->parent_card, *loc, NULL, NULL);
				int iid = *loc2 & ~0x80000000;
				*loc2 = -1;
				add_card_to_hand(player, iid);
				remove_card_from_rfg(player, cards_data[iid].id);
			}
		}
	}

	return 0;
}

int card_biovisionary(int player, int card, event_t event){
/* CARD_ID_BIOVISIONARY	12894
Biovisionary	|1|G|U
Creature - Human Wizard 2/3
At the beginning of the end step, if you control four or more creatures named ~, you win the game. */

	if( current_turn == player && eot_trigger(player, card, event) ){
		if( count_cards_by_id(player, get_id(player, card)) >= 4 ){
			lose_the_game(1-player);
		}
	}

	return 0;
}

int card_borborygmos_enraged(int player, int card, event_t event){
	/* Borborygmos Enraged	|4|R|R|G|G	0x2009a3f
	 * Legendary Creature - Cyclops 7/6
	 * Trample
	 * Whenever ~ deals combat damage to a player, reveal the top three cards of your library. Put all land cards revealed this way into your hand and the rest into your graveyard.
	 * Discard a land card: ~ deals 3 damage to any target. */
	check_legend_rule(player, card, event);

	int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE);
	if( result ){
		int amount = BYTE0(result) + BYTE1(result);
		while( amount ){
				test_definition_t test;
				default_test_definition(&test, TYPE_LAND);
				SET_BYTE0(test.qty) = 3;
				SET_BYTE1(test.qty) = 3;
				reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_ADD_TEST_TO_HAND | RCUYRT_MILL_REST |
													RCUYRT_REVEAL_UP_TO_X);
				amount--;
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	char buffer[100];
	scnprintf(buffer, 100, "Select a land card to discard.");
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_LAND, buffer);
	this_test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST0, 0, &td, NULL) ){
			return check_battlefield_for_special_card(player, card, player, 0, &this_test);
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if( selected != -1 ){
				if( pick_target(&td, "TARGET_ANY") ){
					discard_card(player, selected);
				}
			}
			else{
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
		}
	}

	return 0;
}

int card_boros_charm(int player, int card, event_t event){
	/* Boros Charm	|R|W	0x2009a44
	 * Instant
	 * Choose one -
	 * * ~ deals 4 damage to target player or planeswalker.
	 * * Permanents you control gain indestructible until end of turn.
	 * * Target creature gains double strike until end of turn. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	enum{
		CHOICE_DAMAGE_PLAYER = 1,
		CHOICE_ALL_INDESTRUCTIBLE,
		CHOICE_DOUBLE_STRIKE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = 0;
			int choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM,
								"Damage player", can_target(&td), would_validate_arbitrary_target(&td, 1-player, -1) && life[1-player] <= 4 ? 20 : 5,
								"All indestructible", 1, 10,
								"Give double strike", can_target(&td1), current_phase == PHASE_AFTER_BLOCKING ? 15 : 10);
			if( ! choice  ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = choice;
		}
		instance->number_of_targets = 0;

		if( instance->info_slot == CHOICE_DAMAGE_PLAYER ){
			pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER");
		}

		if( instance->info_slot == CHOICE_DOUBLE_STRIKE ){
			pick_target(&td1, "TARGET_CREATURE");
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_DAMAGE_PLAYER ){
			if( valid_target(&td) ){
				damage_target0(player, card, 4);
			}
		}
		if( instance->info_slot == CHOICE_ALL_INDESTRUCTIBLE ){
			int c;
			for (c = 0; c < active_cards_count[player]; ++c){
				if (in_play(player, c) && is_what(player, c, TYPE_PERMANENT)){
					create_targetted_legacy_effect(player, card, indestructible_until_eot, player, c);
				}
			}
		}
		if( instance->info_slot == CHOICE_DOUBLE_STRIKE ){
			if( valid_target(&td1) ){
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_DOUBLE_STRIKE, 0);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_call_of_the_nightwing(int player, int card, event_t event){
	/* Call of the Nightwing	|2|U|B
	 * Sorcery
	 * Put a 1/1 |Sblue and |Sblack Horror creature token with flying onto the battlefield.
	 * Cipher */

	 if( event == EVENT_RESOLVE_SPELL ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_HORROR, &token);
		token.pow = 1;
		token.tou = 1;
		token.color_forced = COLOR_TEST_BLACK |
							COLOR_TEST_BLUE;
		token.key_plus = KEYWORD_FLYING;
		generate_token(&token);
		cipher(player, card);
	}

	return basic_spell(player, card, event);
}

int card_cartel_aristocrat(int player, int card, event_t event){
/* CARD_ID_CARTEL_ARISTOCRAT	12906
Cartel Aristocrat	|W|B
Creature - Human Advisor 2/2
Sacrifice another creature: ~ gains protection from the color of your choice until end of turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET, MANACOST0, 0, NULL, NULL);
}

int card_clan_defiance(int player, int card, event_t event){
	/* Clan Defiance	|X|R|G	0x2009a53
	 * Sorcery
	 * Choose one or more -
	 * * ~ deals X damage to target creature with flying.
	 * * ~ deals X damage to target creature without flying.
	 * * ~ deals X damage to target player or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.illegal_abilities |= KEYWORD_FLYING;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TARGET_TYPE_PLANESWALKER);
	td2.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);


	if( event == EVENT_CAN_CAST && (can_target(&td) || can_target(&td1) || can_target(&td2)) ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		int i;
		for(i=0; i<6; i++){
			instance->targets[i].player = instance->targets[i].card = -1;
		}
		if( can_target(&td) ){
			if( new_pick_target(&td, "Select target creature with flying.", 0, GS_LITERAL_PROMPT) ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				int pos = instance->number_of_targets+2;
				instance->targets[pos].player = 1<<0;
			}
		}
		if( can_target(&td1) ){
			if( new_pick_target(&td1, "Select target creature without flying.", -1, GS_LITERAL_PROMPT) ){
				int tt = instance->number_of_targets-1;
				state_untargettable(instance->targets[tt].player, instance->targets[tt].card, 1);
				int pos = instance->number_of_targets+2;
				instance->targets[pos].player = 1<<1;
			}
		}
		if( can_target(&td2) ){
			if( new_pick_target(&td2, "TARGET_PLAYER_OR_PLANESWALKER", -1, 0) ){
				int pos = instance->number_of_targets+2;
				instance->targets[pos].player = 1<<2;
			}
		}
		for(i=0; i<3; i++){
			if( instance->targets[i].player != -1 && instance->targets[i].card != -1 ){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
		}
		if( instance->number_of_targets == 0 ){
			spell_fizzled = 1;
		}
		else{
			if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
				instance->info_slot = x_value;
				set_special_flags2(player, card, SF2_X_SPELL);
			}
		}
	}
	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			int good = 0;
			if( instance->targets[i+3].player > -1 ){
				if( (instance->targets[i+3].player & (1<<0)) && validate_target(player, card, &td, i) ){
					good = 1;
				}
				if( (instance->targets[i+3].player & (1<<1)) && validate_target(player, card, &td1, i) ){
					good = 1;
				}
				if( (instance->targets[i+3].player & (1<<2)) && validate_target(player, card, &td2, i) ){
					good = 1;
				}
				if( good ){
					damage_creature(instance->targets[i].player, instance->targets[i].card, instance->info_slot, player, card);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_consuming_aberration(int player, int card, event_t event)
{
  /* Consuming Aberration	|3|U|B
   * Creature - Horror 100/100
   * ~'s power and toughness are each equal to the number of cards in your opponents' graveyards.
   * Whenever you cast a spell, each opponent reveals cards from the top of his or her library until he or she reveals a land card,
   * 		then puts those cards into his or her graveyard. */

  int newval;
  test_definition_t test;
  if ((uint32_t)(event - EVENT_POWER) < 2)
  {
    if (((card == affected_card) && (affected_card_controller == player)) && (player != -1))
    {
      newval = count_graveyard(1 - player);
      set_characteristic_pt(newval);
    }
    sp_ability_trigger(player, event, 2, TYPE_ANY, NULL, player, card);
    return 0;
  }
  sp_ability_trigger(player, event, 2, TYPE_ANY, NULL, player, card);
  if (event != EVENT_SPA)
  {
    return 0;
  }
  default_test_definition(&test, 1);
  reveal_card_until_you_reveal_test(1 - player, 1 - player, &test, 1);
  return 0;
}

int card_deathpact_angel(int player, int card, event_t event){
	/* Deathpact Angel	|3|W|B|B
	 * Creature - Angel 5/5
	 * Flying
	 * When ~ dies, put a 1/1 |Swhite and |Sblack Cleric creature token onto the battlefield.
	 * 	It has "|3|W|B|B, |T, Sacrifice this creature: Return a card named ~ from your graveyard to the battlefield." */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CLERIC, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_BLACK |
							COLOR_TEST_WHITE;
		token.special_infos = 66;
		generate_token(&token);
	}

	return 0;
}

int card_dimir_charm(int player, int card, event_t event){
/* CARD_ID_DIMIR_CHARM	12925
Dimir Charm	|U|B
Instant
Choose one -
* Counter target sorcery spell.
* Destroy target creature with power 2 or less.
* Look at the top three cards of target player's library. Put one back and the rest into that player's graveyard. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	counterspell_target_definition(player, card, &td1, TYPE_SORCERY);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.power_requirement = 2 | TARGET_PT_LESSER_OR_EQUAL;

	target_definition_t td3;
	default_target_definition(player, card, &td3, 0);
	td3.zone = TARGET_ZONE_PLAYERS;
	td3.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_COUNTER_SORCERY = 1,
		CHOICE_KILL_CREATURE,
		CHOICE_LOOK_TOP_3
	};

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_COUNTERSPELL, &td1, NULL, 1, NULL) ){
			return 99;
		}
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL) ){
			return 1;
		}
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td3, NULL, 1, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = 0;
			int options[3] = {	generic_spell(player, card, EVENT_CAN_CAST, GS_COUNTERSPELL, &td1, NULL, 1, NULL),
								generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td2, NULL, 1, NULL),
								generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td3, NULL, 1, NULL)
			};

			int choice = DIALOG(player, card, event, DLG_NO_STORAGE, DLG_RANDOM,
								"Counter a sorcery", options[0], 15,
								"Kill a creature with Pow <=2", options[1], 10,
								"Look at the top 3", options[2], 5);
			if( ! choice  ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = choice;
		}
		instance->number_of_targets = 0;
		if( instance->info_slot == CHOICE_COUNTER_SORCERY ){
			return counterspell(player, card, event, &td1, 0);
		}
		if( instance->info_slot == CHOICE_KILL_CREATURE ){
			new_pick_target(&td2, "Select target creature with Power 2 or less.", 0, 1 | GS_LITERAL_PROMPT);
		}
		if( instance->info_slot == CHOICE_LOOK_TOP_3 ){
			pick_target(&td3, "TARGET_PLAYER");
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_COUNTER_SORCERY ){
			return counterspell(player, card, event, &td1, 0);
		}
		if( instance->info_slot == CHOICE_KILL_CREATURE && valid_target(&td2) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		if( instance->info_slot == CHOICE_LOOK_TOP_3  && valid_target(&td3) ){
			int amount = MIN(3, count_deck(instance->targets[0].player));
			if( amount > 0 ){
				int ai_mode = player == instance->targets[0].player ? AI_MAX_VALUE : AI_MIN_VALUE;
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, "Select a card to put on top");
				this_test.create_minideck = amount;
				this_test.no_shuffle = 1;
				int card_added = new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_DECK, TUTOR_TPLAYER_HAND, 1, ai_mode, &this_test);
				amount--;
				if( amount ){
					mill(instance->targets[0].player, amount);
				}
				put_on_top_of_deck(instance->targets[0].player, card_added);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dinrova_horror(int player, int card, event_t event){
  /* Dinrova Horror |4|U|B
   * Creature — Horror 4/4
   * When Dinrova Horror enters the battlefield, return target permanent to its owner's hand, then that player discards a card. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t* instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_PERMANENT") ){
			int owner = get_owner(instance->targets[0].player, instance->targets[0].card);
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			discard(owner, 0, player);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_domri_rade(int player, int card, event_t event){

	/* Domri Rade	|1|R|G
	 * Planeswalker - Domri (3)
	 * +1: Look at the top card of your library. If it's a creature card, you may reveal it and put it into your hand.
	 * -2: Target creature you control fights another target creature.
	 * -7: You get an emblem with "Creatures you control have double strike, trample, hexproof, and haste." */

	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){

		card_instance_t* instance = get_card_instance(player, card);

		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_CREATURE);
		td2.preferred_controller = player;
		td2.allowed_controller = player;

		target_definition_t td3;
		default_target_definition(player, card, &td3, TYPE_CREATURE);
		td3.preferred_controller = 1-player;
		td3.allowed_controller = 1-player;

		enum{
			CHOICE_LOOK_TOP_CARD = 1,
			CHOICE_FIGHT,
			CHOICE_EMBLEM
		};
		int abilities[3] = {	1,
								(player == HUMAN ? (target_available(player, card, &td2) > 1 || (can_target(&td2) && can_target(&td3))) :
													(can_target(&td2) && can_target(&td3))),
								1,
		};
		int priorities[3] = {	8,
								10,
								(count_subtype(player, TYPE_CREATURE, -1)*2)+((7-count_counters(player, card, COUNTER_LOYALTY))*3)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
						"Reveal top card", abilities[0], priorities[0], 1,
						"Two creatures fight", abilities[1], priorities[1], -2,
						"Emblem", abilities[2], priorities[2], -7);

		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;
		}
		else if (event == EVENT_ACTIVATE){
				instance->number_of_targets = 0;
				if( choice == CHOICE_FIGHT ){
					if( player == HUMAN ){
						if( new_pick_target(&td2, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							new_pick_target(&td1, "TARGET_CREATURE", 1, 1);
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
						}
					}
					else{
						if( pick_target(&td2, "TARGET_CREATURE") ){
							new_pick_target(&td3, "TARGET_CREATURE", 1, 1);
						}
					}
				}
		}
		else	// event == EVENT_RESOLVE_ACTIVATION
			switch (choice){
				case CHOICE_LOOK_TOP_CARD:
				{
					int *deck = deck_ptr[player];
					if( deck[0] != -1 ){
						test_definition_t this_test;
						new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card to reveal.");
						this_test.create_minideck = 1;
						this_test.no_shuffle = 1;
						new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
					}
				}
				break;

				case CHOICE_FIGHT:
					if( validate_target(player, card, &td1, 0) && validate_target(player, card, &td1, 1) ){
						fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
					}
					break;

				case CHOICE_EMBLEM:
					generate_token_by_id(player, card, CARD_ID_DOMRIS_EMBLEM);
					break;
			}
	}

	return planeswalker(player, card, event, 3);
}

int card_domri_rades_emblem(int player, int card, event_t event){
  /* Domri Rade Emblem	""
   * Emblem - Domri
   * Creatures you control have double strike, trample, hexproof, and haste. */

	if (event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
		event_result |= KEYWORD_DOUBLE_STRIKE | KEYWORD_TRAMPLE;
		hexproof(affected_card_controller, affected_card, event);
		haste(affected_card_controller, affected_card, event);
	}

	return 0;
}

// drakewing_krasis --> vanilla

static int effect_duskmantle_guildmage(int player, int card, event_t event)
{
  card_instance_t* instance = get_card_instance(player, card);

  // from library
  enable_xtrigger_flags |= ENABLE_XTRIGGER_MILLED;
  if (xtrigger_condition() == XTRIGGER_MILLED && affect_me(player, card) && reason_for_trigger_controller == player
	  && trigger_cause_controller == instance->targets[0].player)
	{
	  if (event == EVENT_TRIGGER)
		event_result |= RESOLVE_TRIGGER_MANDATORY;

	  if (event == EVENT_RESOLVE_TRIGGER)
		{
		  int i;
		  for (i = 0; i < num_cards_milled; ++i)
			lose_life(instance->targets[0].player, 1);
		}
	}

  // from everywhere else
  if (when_a_card_is_put_into_graveyard_from_anywhere_but_library_do_something(player, card, event, instance->targets[0].player,
																			   RESOLVE_TRIGGER_MANDATORY, NULL))
	lose_life(instance->targets[0].player, 1);

  if (eot_trigger(player, card, event))
	kill_card(player, card, KILL_EXILE);

  return 0;
}

int card_duskmantle_guildmage(int player, int card, event_t event){

	/* Duskmantle Guildmage	|U|B
	 * Creature - Human Wizard 2/2
	 * |1|U|B: Whenever a card is put into an opponent's graveyard from anywhere this turn, that player loses 1 life.
	 * |2|U|B: Target player puts the top two cards of his or her library into his or her graveyard. */


	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		if( has_mana_for_activated_ability(player, card, 1, 1, 1, 0, 0, 0) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		instance->number_of_targets = 0;

		int choice = 2;
		if( has_mana_for_activated_ability(player, card, MANACOST_XBU(2, 1, 1)) && can_target(&td) ){
			int ai_choice = 1;
			if( has_mana_multi(player, MANACOST_XBU(1, 1, 1)) ){
				if( instance->targets[1].player != 66 && has_mana_for_activated_ability(player, card, MANACOST_XBU(3, 2, 2))){
					ai_choice = 0;
				}
			}
			choice = 1+do_dialog(player, player, card, -1, -1, " Mill as damage\n Mill a player\n Cancel", ai_choice);
		}
		else{
			choice = 1;
		}

		if (choice == 3){
			cancel = 1;
			return 0;
		}

		if( charge_mana_for_activated_ability(player, card, MANACOST_XBU(choice, 1, 1))){
			if( choice == 1 || (choice == 2 && pick_target(&td, "TARGET_PLAYER")) ){
				instance->info_slot = 65+choice;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 66 ){
			card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
			parent->targets[1].player = 66;
			int legacy = create_legacy_effect(instance->parent_controller, instance->parent_card, &effect_duskmantle_guildmage);
			card_instance_t *leg = get_card_instance(instance->parent_controller, legacy);
			leg->targets[0].player = 1-player;
		}
		if( instance->info_slot == 67 && valid_target(&td) ){
			mill(instance->targets[0].player, 2);
		}
	}

	if( event == EVENT_CLEANUP ){
		instance->targets[1].player = 0;
	}

	return 0;
}

int card_duskmantle_seer(int player, int card, event_t event){
/* CARD_ID_DUSKMANTLE_SEER	12934
Duskmantle Seer	|2|U|B
Creature - Vampire Wizard 4/4
Flying
At the beginning of your upkeep, each player reveals the top card of his or her library, loses life equal to that card's converted mana cost,
then puts it into his or her hand. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		APNAP(p, {dark_confidant_effect(player, card, p);};);
	}

	return 0;
}

int card_elusive_krasis(int player, int card, event_t event){
/* CARD_ID_ELUSIVE_KRASIS	12937
Elusive Krasis	|1|G|U
Creature - Fish Mutant 0/4
~ can't be blocked.
Evolve (Whenever a creature enters the battlefield under your control, if that creature has greater power or toughness than this creature,
put a +1/+1 counter on this creature.) */

	unblockable(player, card, event);
	evolve(player, card, event);
	return 0;
}

// executioner's swing --> impossible

int card_fathom_mage(int player, int card, event_t event)
{
  /* Fathom Mage	|2|G|U	0x200dba3
   * Creature - Human Wizard 1/1
   * Evolve
   * Whenever a +1/+1 counter is placed on ~, you may draw a card. */

  enable_xtrigger_flags |= ENABLE_XTRIGGER_1_1_COUNTERS;

  evolve(player, card, event);

  if (xtrigger_condition() == XTRIGGER_1_1_COUNTERS && affect_me(player, card) && player == reason_for_trigger_controller
	  && trigger_cause == card && trigger_cause_controller == player && !is_humiliated(player, card, AL_TRIG))
	{
	  if (event == EVENT_TRIGGER)
		event_result |= RESOLVE_TRIGGER_AI(player);
	  if (event == EVENT_RESOLVE_TRIGGER)
		draw_cards(player, counters_added);
	}

  // If this had counters placed on it "as it was entering the battlefield", it was done long before this, and this won't have gotten the triggers.
  int n;
  if (event == EVENT_RESOLVE_SPELL && (n = count_1_1_counters(player, card)) > 0)
	draw_some_cards_if_you_want(player, card, player, n);

  return 0;
}

int card_firemane_avenger(int player, int card, event_t event)
{
  /* Firemane Avenger	|2|R|W	0x2009a8a
   * Creature - Angel 3/3
   * Flying
   * Battalion - Whenever ~ and at least two other creatures attack, ~ deals 3 damage to any target
   * and you gain 3 life. */
  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
    td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
    td.allow_cancel = 0;

    card_instance_t *instance = get_card_instance(player, card);

    if (can_target(&td) && pick_target(&td, "TARGET_ANY"))
    {
      damage_target0(player, card, 3);
      gain_life(player, 3);
    }
    instance->number_of_targets = 0;
  }

  return 0;
}

int card_fortress_cyclops(int player, int card, event_t event)
{
  /* CARD_ID_FORTRESS_CYCLOPS	12946
Fortress Cyclops	|3|R|W
Creature - Cyclops Soldier 3/3
Whenever ~ attacks, it gets +3/+0 until end of turn.
Whenever ~ blocks, it gets +0/+3 until end of turn. */

  dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
  if (event == EVENT_DAT_ABILITY)
    pump_until_eot(player, card, player, card, 3, 0);
  if (blocking(player, card, event) && !is_humiliated(player, card, AL_TRIG))
    pump_until_eot(player, card, player, card, 0, 3);
  return 0;
}

int card_foundry_champion(int player, int card, event_t event){
	/* Foundry Champion	|4|R|W	0x2009a94
	 * Creature - Elemental Soldier 4/4
	 * When ~ enters the battlefield, it deals damage to any target equal to the number of creatures you control.
	 * |R: ~ gets +1/+0 until end of turn.
	 * |W: ~ gets +0/+1 until end of turn. */
	card_instance_t *instance = get_card_instance(player, card);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, count_subtype(player, TYPE_CREATURE, -1));
		}
		instance->number_of_targets = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL) ){
			return 1;
		}
		generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		int choice = 0;
		if( has_mana_for_activated_ability(player, card, MANACOST_R(1)) ){
			if( has_mana_for_activated_ability(player, card, MANACOST_W(1)) ){
				int ai_choice = 1;
				if( is_attacking(player, card) && is_unblocked(player, card) ){
					ai_choice = 0;
				}
				choice = do_dialog(player, player, card, -1, -1, " Pump power\n Pump toughness\n Cancel", ai_choice);
			}
		}
		else{
			choice = 1;
		}
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, MANACOST_RW((choice == 0), (choice == 1))) ){
			instance->targets[0].player = 1-choice;
			instance->targets[0].card = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
						instance->targets[0].player, instance->targets[0].card);
	}

	return 0;
}

int card_frenzied_tilling(int player, int card, event_t event){
  /* Frenzied Tilling	|3|R|G
   * Sorcery
   * Destroy target land. Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			char msg[100] = "Select a basic land card.";
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, msg);
			this_test.subtype = SUBTYPE_BASIC;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

int card_ghor_clan_rampager(int player, int card, event_t event){
  /* Ghor-Clan Rampager	|2|R|G
   * Creature - Beast 4/4
   * Trample
   * Bloodrush - |R|G, Discard this card: Target attacking creature gets +4/+4 and gains trample until end of turn. */

	return bloodrush(player, card, event, MANACOST_GR(1, 1), 4, 4, KEYWORD_TRAMPLE, 0);
}

int card_ground_assault(int player, int card, event_t event){
  /* Ground Assault	|R|G
   * Sorcery
   * ~ deals damage to target creature equal to the number of lands you control. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, count_subtype(player, TYPE_LAND, -1), player, card);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

static int has_flying_but_not_prot_red_prot_green(int iid, intptr_t me, int player, int card){
	if( check_for_ability(player, card, KEYWORD_FLYING) && ! check_for_ability(player, card, KEYWORD_PROT_RED | KEYWORD_PROT_GREEN) ){
		return 1;
	}
	return 0;
}

int card_gruul_charm(int player, int card, event_t event){
  /* Gruul Charm	|R|G
   * Instant
   * Choose one -
   * * Creatures without flying can't block this turn.
   * * Gain control of all permanents you own.
   * * ~ deals 3 damage to each creature with flying. */

	card_instance_t *instance = get_card_instance(player, card);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{ 	CHOICE_CANNOT_BLOCK = 1,
			CHOICE_GET_BACK_PERMANENTS,
			CHOICE_DAMAGE_FLYERS
	};

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.keyword = KEYWORD_FLYING;
			this_test.keyword_flag = 1;

			test_definition_t this_test2;
			default_test_definition(&this_test2, TYPE_CREATURE);
			this_test2.special_selection_function = has_flying_but_not_prot_red_prot_green;
			this_test2.toughness = 4;
			this_test2.toughness_flag = 3;

			int priorities[3] = {0, 0, 0};
			if( current_turn == player ){
				priorities[CHOICE_CANNOT_BLOCK-1] = count_subtype(player, TYPE_CREATURE, -1)*3;
				priorities[CHOICE_CANNOT_BLOCK-1] += check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &this_test)*2;
			}

			int i;
			for(i=0; i<active_cards_count[1-player]; i++)
				priorities[CHOICE_GET_BACK_PERMANENTS-1] += (in_play(1-player, i) && is_stolen(1-player, i))*3;

			priorities[CHOICE_DAMAGE_FLYERS-1] += check_battlefield_for_special_card(player, card, 1-player, CBFSC_GET_COUNT, &this_test2)*3;
			priorities[CHOICE_DAMAGE_FLYERS-1] -= check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &this_test2)*2;

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Nonflyers cannot block", 1, priorities[CHOICE_CANNOT_BLOCK-1],
							"Get back your permanents", 1, priorities[CHOICE_GET_BACK_PERMANENTS-1],
							"3 damage to all flyers", 1, priorities[CHOICE_DAMAGE_FLYERS-1]);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = choice;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_CANNOT_BLOCK ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.keyword = KEYWORD_FLYING;
			this_test.keyword_flag = 1;
			pump_creatures_until_eot(player, card, ANYBODY, 0, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK, &this_test);
		}

		if( instance->info_slot == CHOICE_GET_BACK_PERMANENTS ){
			get_back_your_permanents(player, card, TYPE_PERMANENT);
		}

		if( instance->info_slot == CHOICE_DAMAGE_FLYERS ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.keyword = KEYWORD_FLYING;
			new_damage_all(player, card, ANYBODY, 3, 0, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_gruul_ragebeast(int player, int card, event_t event){
/* Gruul Ragebeast	|5|R|G
 * Creature - Beast 6/6
 * Whenever ~ or another creature enters the battlefield under your control, that creature fights target creature an opponent controls. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (!is_humiliated(player, card, AL_TRIG) && trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_NONE, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td2;
		default_target_definition(trigger_cause_controller, trigger_cause, &td2, TYPE_CREATURE);
		td2.preferred_controller = 1-player;
		td2.allowed_controller = 1-player;
		td2.allow_cancel = 0;
		td2.who_chooses = player;

		if( can_target(&td2) && new_pick_target(&td2, "TARGET_CREATURE", 0, 0) ){
			card_instance_t *inst = get_card_instance(trigger_cause_controller, trigger_cause);
			fight(trigger_cause_controller, trigger_cause, inst->targets[0].player, inst->targets[0].card);
			inst->number_of_targets = 0;
		}
	}

	return 0;
}

int card_high_priest_of_penance(int player, int card, event_t event)
{
  /* High Priest of Penance	|W|B
   * Creature - Human Cleric 1/1
   * Whenever this creature is dealt damage, you may destroy target nonland permanent. */

  if (!is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, DDBM_TRIGGER_OPTIONAL, player, card))
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_PERMANENT);
	  td.illegal_type = TYPE_LAND;

	  card_instance_t* instance = get_card_instance(player, card);
	  instance->number_of_targets = 0;
	  if (can_target(&td) && pick_target(&td, "TARGET_NONLAND_PERMANENT"))
		kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
	}

  return 0;
}

int card_hydroform(int player, int card, event_t event){
  /* Hydroform	|G|U
   * Instant
   * Target land becomes a 3/3 Elemental creature with flying until end of turn. It's still a land. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			add_a_subtype_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, SUBTYPE_ELEMENTAL);
			int legacy = land_animation2(player, card, instance->targets[0].player, instance->targets[0].card, 1, 3, 3, KEYWORD_FLYING, 0, 0, NULL);
			get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

// kingping's pet --> cloudfin_raptor

static void lazav_mastermind_impl(int player, int card, event_t event, int is_effect)
{
  card_instance_t *instance = get_card_instance(player, card);
  int p, c;
  if (is_effect)
  {
    p = instance->damage_target_player;
    c = instance->damage_target_card;
    if (!in_play(p, c))
      return;
  }
  else
  {
    p = player;
    c = card;
  }

  check_legend_rule(p, c, event);

  hexproof(p, c, event);

  int num_creatures = 0;
  int iids[500];

  // From library
  enable_xtrigger_flags |= ENABLE_XTRIGGER_MILLED;
  if (xtrigger_condition() == XTRIGGER_MILLED && affect_me(player, card) &&
      reason_for_trigger_controller == player && trigger_cause_controller == 1 - player &&
      !is_humiliated(p, c, AL_TRIG))
  {
    if (event != EVENT_TRIGGER && event != EVENT_RESOLVE_TRIGGER)
      return;

    int i;
    for (i = 0; i < num_cards_milled; ++i)
      if (is_what(-1, cards_milled[i].internal_card_id, TYPE_CREATURE))
      {
        if (event == EVENT_TRIGGER)
        {
          event_result |= RESOLVE_TRIGGER_AI(player);
          return;
        }

        if (event == EVENT_RESOLVE_TRIGGER)
        {
          iids[num_creatures] = cards_milled[i].internal_card_id;
          ++num_creatures;
        }
      }
  }

  // From anywhere else
  enable_xtrigger_flags |= ENABLE_XTRIGGER_CARD_TO_GY_FROM_ANYWHERE_BUT_LIBRARY;
  if (xtrigger_condition() == XTRIGGER_CARD_TO_GY_FROM_ANYWHERE_BUT_LIBRARY)
  {
    test_definition_t test;
    new_default_test_definition(&test, TYPE_CREATURE, "");
    if (when_a_card_is_put_into_graveyard_from_anywhere_but_library_do_something(
            player, card, event, 1 - player, RESOLVE_TRIGGER_OPTIONAL, &test))
    {
      iids[0] = trigger_cause;
      num_creatures = 1;
    }
  }

  if (num_creatures > 0) // Only possible when resolving an XTRIGGER_MILLED or
                         // XTRIGGER_CARD_TO_GY_FROM_ANYWHERE_BUT_LIBRARY
  {
    int chosen;
    if (IS_AI(player))
      chosen = recorded_rand(player, num_creatures + 1); // +1 so ai can choose to stay put
    else
      chosen = show_deck(player, iids, num_creatures, "Lazav, Dimir Mastermind: become creature", 0,
                         gs_localized_cancel); // DIALOGBUTTONS[1] = "Cancel"

    if (chosen >= 0 && chosen < num_creatures)
    {
      if (!is_effect)
      {
        int leg = create_targetted_legacy_effect(p, c, effect_lazav_dimir_mastermind, p, c);
        if (leg != -1)
        {
          card_instance_t *legacy = get_card_instance(p, leg);
          legacy->state |= STATE_PROCESSING; // Since it was created during a trigger that it would
                                             // try to respond to itself
        }
      }

      cloning(p, c, -1,
              iids[chosen]); // no need to verify legend, since he still has only his old name
    }
  }
}

static int effect_lazav_dimir_mastermind(int player, int card, event_t event)
{
  if (effect_follows_control_of_attachment(player, card, event))
    return 0;

  attached_is_additional_subtype(player, card, event, SUBTYPE_LEGEND);

  lazav_mastermind_impl(player, card, event, 1);

  return 0;
}

int card_lazav_dimir_mastermind(int player, int card, event_t event)
{
	/* Lazav, Dimir Mastermind	|U|U|B|B	0x2009ab7
	 * Legendary Creature - Shapeshifter 3/3
	 * Hexproof
	 * Whenever a creature card is put into an opponent's graveyard from anywhere, you may have ~ become a copy of that card, except its name is ~, it's legendary in addition to its other types, and it has hexproof and this ability. */
	cloning_card(player, card, event);

	lazav_mastermind_impl(player, card, event, 0);

	return 0;
}

int card_martial_glory(int player, int card, event_t event){
  /* Martial Glory	|R|W
   * Instant
   * Target creature gets +3/+0 until end of turn.
   * Target creature gets +0/+3 until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_CREATURE") ){
			new_pick_target(&td, "TARGET_CREATURE", 1, 1);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 0);
		}
		if( validate_target(player, card, &td, 1) ){
			pump_until_eot(player, card, instance->targets[1].player, instance->targets[1].card, 0, 3);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return 0;

}

int card_master_biomancer(int player, int card, event_t event){
  /* Master Biomancer |2|U|G
   * 	  Creature - Elf Wizard 2/4
   * 	  Each other creature you control enters the battlefield with a number of additional +1/+1 counters on it equal to Master Biomancer's power
   * 	  and as a Mutant in addition to its other types. */

	if ((event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE || event == EVENT_CHANGE_TYPE) && in_play(player, card) && ! affect_me(player, card) && ! is_humiliated(player, card, AL_TRIG) && affected_card_controller == player &&
		is_what(affected_card_controller, affected_card, TYPE_CREATURE)
	  ){
		enters_the_battlefield_with_counters(affected_card_controller, affected_card, event, COUNTER_P1_P1, get_power(player, card));
		if (event == EVENT_CHANGE_TYPE){
			add_a_subtype(affected_card_controller, affected_card, SUBTYPE_MUTANT);
		}
	}

	return 0;
}

int card_merciless_eviction(int player, int card, event_t event){
	/* Merciless Eviction	|4|W|B
	 * Sorcery
	 * Choose one -
	 * * Exile all artifacts.
	 * * Exile all creatures.
	 * * Exile all enchantments.
	 * * Exile all planeswalkers. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int types[4] = {TYPE_ARTIFACT, TYPE_CREATURE, TYPE_ENCHANTMENT, TARGET_TYPE_PLANESWALKER};

		int ai_choice = 0;
		if (IS_AI(player)){
			if( count_subtype(player, TYPE_CREATURE, -1) < count_subtype(1-player, TYPE_CREATURE, -1) ){
				ai_choice = 1;
			} else {
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ENCHANTMENT);
				this_test.subtype = SUBTYPE_PLANESWALKER;
				if( check_battlefield_for_special_card(player, card, player, 4, &this_test) < check_battlefield_for_special_card(player, card, 1-player, 4, &this_test) ){
					ai_choice = 3;
				} else {
					default_test_definition(&this_test, TYPE_ENCHANTMENT);
					this_test.type_flag = F1_NO_PWALKER;
					if( check_battlefield_for_special_card(player, card, player, 4, &this_test) < check_battlefield_for_special_card(player, card, 1-player, 4, &this_test) ){
						ai_choice = 2;
					}
				}
			}
		}

		int choice = do_dialog(player, player, card, -1, -1, " Exile all artifacts\n Exile all creatures\n Exile all enchantments\n Exile all planeswalkers", ai_choice);

		test_definition_t this_test2;
		default_test_definition(&this_test2, types[choice]);
		new_manipulate_all(player, card, 2, &this_test2, KILL_EXILE);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_mind_grind(int player, int card, event_t event){
  /* Mind Grind	|X|U|B
   * Sorcery
   * Each opponent reveals cards from the top of their library until they reveal X land cards, then puts all cards revealed this way into their graveyard. X can't be 0. */

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		if( get_card_instance(player, card)->info_slot == 0 ){
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.qty = get_card_instance(player, card)->info_slot;
		reveal_card_until_you_reveal_test(1-player, 1-player, &test, RCUYRT_MILL_REST);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

// mortus strider --> infinite cockroaches

int card_mystic_genesis(int player, int card, event_t event){
  /* Mystic Genesis	|2|G|U|U
   * Instant
   * Counter target spell. Create an X/X green Ooze creature token, where X is that spell's mana value. */

	if( event == EVENT_CAN_CAST ){
		return counterspell(player, card, event, NULL, 0);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		counterspell(player, card, event, NULL, 0);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = get_cmc(card_on_stack_controller, card_on_stack);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);

			int cmc = instance->info_slot;

			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_OOZE, &token);
			token.pow = cmc;
			token.tou = cmc;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

// nimbus swimmer --> krakilin

static int ozbedat_legacy(int player, int card, event_t event)
{
  if (current_turn == player && upkeep_trigger(player, card, event))
  {
    int iid = get_card_instance(player, card)->targets[1].card;
    int csvid = cards_data[iid].id;
    int csvids[2];
    int melded = csvid == CARD_ID_BRISELA_VOICE_OF_NIGHTMARES || csvid == CARD_ID_CHITTERING_HOST ||
                 csvid == CARD_ID_HANWEIR_THE_WRITHING_TOWNSHIP;
    if (melded)
    {
      unmeld(csvid, &csvids[0], &csvids[1]);
      iid = get_internal_card_id_from_csv_id(csvids[0]);
      csvid = cards_data[iid].id;
    }
    for (;;)
    {
      if (check_rfg(player, csvid))
      {
        int card_added = add_card_to_hand(player, iid);
        remove_card_from_rfg(player, csvid);
        put_into_play(player, card_added);
        pump_ability_until_eot(player, card, player, card_added, 0, 0, 0, SP_KEYWORD_HASTE);
      }
      if (!melded)
        break;
      melded = 0;
      iid = get_internal_card_id_from_csv_id(csvids[1]);
      csvid = cards_data[iid].id;
    }
    kill_card(player, card, KILL_EXILE);
  }
  return 0;
}

int card_ozbedat_ghost_council(int player, int card, event_t event)
{
  /* Obzedat, Ghost Council	|1|W|W|B|B
   * Legendary Creature - Spirit Advisor 5/5
   * When Obzedat enters, target opponent loses 2 life and you gain 2 life.
   * At the beginning of your end step, you may exile Obzedat. If you do, return it to the battlefield under its owner's control at the beginning of your next upkeep. It gains haste. */

  check_legend_rule(player, card, event);

  etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

  if (event == EVENT_ETB_ABILITY)
  {
    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE);
    td.zone = TARGET_ZONE_PLAYERS;

    if (would_validate_arbitrary_target(&td, 1 - player, -1))
    {
      lose_life(1 - player, 2);
      gain_life(player, 2);
    }
  }

  if (eot_trigger_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player)))
  {
    int legacy = create_legacy_effect(player, card, &ozbedat_legacy);
    get_card_instance(player, legacy)->targets[1].card =
        get_original_internal_card_id(player, card);
    kill_card(player, card, KILL_EXILE);
  }

  return 0;
}

int card_one_thousand_lashes(int player, int card, event_t event){
  /* One Thousand Lashes	|2|W|B
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature can't attack or block, and its activated abilities can't be activated.
   * At the beginning of the upkeep of enchanted creature's controller, that player loses 1 life. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t* instance = get_card_instance(player, card);

		upkeep_trigger_ability(player, card, event, instance->damage_target_player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			lose_life(instance->damage_target_player, 1);
		}
	}

	return card_arrest(player, card, event);
}

int card_ordruun_veteran(int player, int card, event_t event)
{
  /* Ordruun Veteran	|2|R|W
   * Creature - Minotaur Soldier 3/1
   * Battalion - Whenever this creature and at least two other creatures attack, this creature gains double strike until end of turn. (It deals both first-strike and regular combat damage.) */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_ability_until_eot(player, card, player, card, 0, 0, KEYWORD_DOUBLE_STRIKE, 0);
  }
  return 0;
}

int card_orzhov_charm(int player, int card, event_t event){

	/* Orzhov Charm	|W|B
	 * Instant
	 * Choose one - Return target creature you control and all Auras you control attached to it to their owner's hand;
	 * or destroy target creature and you lose life equal to its toughness;
	 * or return target creature card with converted mana cost 1 or less from your graveyard to the battlefield. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.allowed_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	char msg[100] = "Select a creature card with CMC 1 or less.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, msg);
	this_test.cmc = 2;
	this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	enum{ 	CHOICE_BOUNCE = 1,
			CHOICE_KILL,
			CHOICE_REANIMATE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		int result = generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
		if( result ){
			return result;
		}
		result = generic_spell(player, card, event, GS_CAN_TARGET, &td1, NULL, 1, NULL);
		if( result ){
			return result;
		}
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int opts[3];
			opts[0] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL);
			opts[1] = generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td1, NULL, 1, NULL);
			opts[2] = generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Bounce creature & auras", opts[0], 8,
							"Kill a creature", opts[1], 10,
							"Reanimate creature with CMC 1", opts[2], 6);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = choice;
		}
		if( instance->info_slot == CHOICE_BOUNCE ){
			new_pick_target(&td, "Select a creature to bounce.", 0, 1 | GS_LITERAL_PROMPT);
		}
		if( instance->info_slot == CHOICE_KILL ){
			new_pick_target(&td1, "Select a creature to kill.", 0, 1 | GS_LITERAL_PROMPT);
		}
		if( instance->info_slot == CHOICE_REANIMATE ){
			if( select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &this_test, 0) == -1 ){
				spell_fizzled = 1;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_BOUNCE && valid_target(&td) ){
			int p, c;
			for(p=0; p<2; p++){
				for(c=active_cards_count[p]-1; c>-1; c--){
					if( in_play(p, c) && has_subtype(p, c, SUBTYPE_AURA) ){
						card_instance_t *aura = get_card_instance(p, c);
						if( aura->damage_target_player == instance->targets[0].player && aura->damage_target_card == instance->targets[0].card &&
							get_owner(p, c) == player
						  ){
							bounce_permanent(p, c);
						}
					}
				}
			}
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		if( instance->info_slot == CHOICE_KILL && valid_target(&td1) ){
			lose_life(player, get_toughness(instance->targets[0].player, instance->targets[0].card));
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		if( instance->info_slot == CHOICE_REANIMATE ){
			int result = validate_target_from_grave_source(player, card, player, 0);
			if( result > -1 ){
				reanimate_permanent(player, card, player, result, REANIMATE_DEFAULT);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_paranoid_delusion(int player, int card, event_t event){
  /* Paranoid Delusions	|U|B
   * Sorcery
   * Target player mills three cards.
   * Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player, its controller may cast a copy of the encoded card without paying its mana cost.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			mill(instance->targets[0].player, 3);
			cipher(player, card);
		}
		else{
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_primal_visitation(int player, int card, event_t event){
  /* Primal Visitation	|3|R|G
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature gets +3/+3 and has haste. */

	return generic_aura(player, card, event, player, 3, 3, 0, SP_KEYWORD_HASTE, 0, 0, 0);
}

int card_prime_speaker_zegana(int player, int card, event_t event){
  /* Prime Speaker Zegana |2|U|U|G|G
   * Legendary Creature — Merfolk Wizard 1/1
   * Prime Speaker Zegana enters the battlefield with X +1/+1 counters on it, where X is the greatest power among other creatures you control.
   * When Prime Speaker Zegana enters the battlefield, draw cards equal to its power. */

	check_legend_rule(player, card, event);

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, get_highest_power(player));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, get_power(player, card));
	}

	return 0;
}

int card_psychic_strike(int player, int card, event_t event){
  /* Psychic Strike	|1|U|B
   * Instant
   * Counter target spell. Its controller mills two cards. */

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			mill(instance->targets[0].player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

int card_purge_the_profane(int player, int card, event_t event){
  /* Purge the Profane	|2|W|B
   * Sorcery
   * Target opponent discards two cards and you gain 2 life. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			new_multidiscard(instance->targets[0].player, 2, 0, player);
			gain_life(player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_rubblehulk(int player, int card, event_t event)
{
  /* Rubblehulk	|4|R|G
   * Creature - Elemental 100/100
   * ~'s power and toughness are each equal to the number of lands you control.
   * Bloodrush - |1|R|G, Discard ~: Target attacking creature gets +X/+X until end of turn, where X is the number of lands you control. */

  int result;
  if ((uint32_t)(event - EVENT_POWER) < 2)
  {
    if (((card == affected_card) && (affected_card_controller == player)) && (player != -1))
    {
      result = count_permanents_by_type(player, TYPE_LAND);
      set_characteristic_pt(result);
    }
  }
  else if ((uint32_t)(event - EVENT_CAN_ACTIVATE_FROM_HAND) < 3)
  {
    result = 0;
    if (event == EVENT_RESOLVE_ACTIVATION_FROM_HAND)
    {
      result = count_permanents_by_type(player, TYPE_LAND);
    }
    result = bloodrush(player, card, event, 1, 0, 0, 1, 1, 0, result, result, 0, 0);
    return result;
  }
  return 0;
}

// ruination wurm --> vanilla

int card_shambleshark(int player, int card, event_t event){
  /* Shambleshark	|G|U
   * Creature - Shark Crab 2/1
   * Flash (You may cast this spell any time you could cast an instant.)
   * Evolve (Whenever a creature you control enters, if that creature has greater power or toughness than this creature, put a +1/+1 counter on this creature.) */

	evolve(player, card, event);
	return flash(player, card, event);
}

int card_signal_the_clans(int player, int card, event_t event){
  /* Signal the Clans	|R|G
   * Instant
   * Search your library for three creature cards and reveal them. If you reveal three cards with different names, choose one of them at random and put that card into your hand. Shuffle the rest into your library. */

	if(event == EVENT_RESOLVE_SPELL ){
		char msg[100] = "Select a creature card.";
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, msg);

		int *deck = deck_ptr[player];
		int tutored[2][3];
		int t_count = 0;
		if( player == HUMAN ){
			while( t_count < 3 ){
					int result = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_VALUE, -1, &this_test);
					if( result != -1 ){
						tutored[0][t_count] = result;
						tutored[1][t_count] = deck[result];
						t_count++;
					}
					else{
						break;
					}
			}
		}
		else{
			int rnd = internal_rand(count_deck(player));
			int rounds = 0;
			while( rounds < 2 && t_count < 3){
					if( is_what(-1, deck[rnd], TYPE_CREATURE) ){
						int good = 1;
						int k;
						for(k=0; k<t_count; k++){
							if( deck[rnd] == tutored[1][k] ){
								good = 0;
							}
						}
						if( good ){
							tutored[0][t_count] = rnd;
							tutored[1][t_count] = deck[rnd];
							t_count++;
						}
					}
					rnd++;
					if( deck[rnd] == -1 ){
						rnd = 0;
						rounds++;
					}
			}
		}
		if( t_count ){
			show_deck( 1-player, tutored[1], t_count, "Cards chosen for Signal the Clans", 0, gs_done_008b40e0 );
			if( t_count == 3 ){
				int good = 1;
				int i, k;
				for(i=0; i<2; i++){
					for(k=i+1; k<3; k++){
						if( tutored[1][i] == tutored[1][k] ){
							good = 0;
							break;
						}
					}
					if( good == 0 ){
						break;
					}
				}
				if( good == 1 ){
					int rnd = internal_rand(3);
					add_card_to_hand(player, tutored[1][rnd]);
					remove_card_from_deck(player, tutored[0][rnd]);
				}
			}
		}
		shuffle(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_simic_charm(int player, int card, event_t event){
  /* Simic Charm	|G|U
   * Instant
   * Choose one -
   * * Target creature gets +3/+3 until end of turn.
   * * Permanents you control gain hexproof until end of turn.
   * * Return target creature to its owner's hand. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	enum{ 	CHOICE_PUMP = 1,
			CHOICE_HEXPROOF,
			CHOICE_BOUNCE
	};

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			instance->info_slot = 0;
			int priorities[3] = {	current_turn == player && current_phase == PHASE_AFTER_BLOCKING ? 10 : 5,
									current_turn != player ? 10 : 5,
									current_turn != player ? 8 : 5,
			};

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Pump a creature", can_target(&td1), priorities[0],
							"Hexproof to all", 1, priorities[1],
							"Bounce a creature", can_target(&td2), priorities[2]);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = choice;
		}
		if( instance->info_slot == CHOICE_PUMP ){
			new_pick_target(&td1, "Select a creature to pump.", 0, 1 | GS_LITERAL_PROMPT);
		}
		if( instance->info_slot == CHOICE_BOUNCE ){
			new_pick_target(&td2, "Select a creature to bounce.", 0, 1 | GS_LITERAL_PROMPT);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( instance->info_slot == CHOICE_PUMP && valid_target(&td1) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 3);
		}
		if( instance->info_slot == CHOICE_HEXPROOF ){
			int count = active_cards_count[player]-1;
			while( count > -1 ){
					if( in_play(player, count) && is_what(player, count, TYPE_PERMANENT) ){
						pump_ability_until_eot(player, card, player, count, 0, 0, 0, SP_KEYWORD_HEXPROOF);
					}
					count--;
			}
		}
		if( instance->info_slot == CHOICE_BOUNCE && valid_target(&td2) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_skarrg_guildmage(int player, int card, event_t event){
  /* Skarrg Guildmage	|R|G
   * Creature - Human Shaman 2/2
   * |R|G: Creatures you control gain trample until end of turn.
   * |1|R|G: Target land you control becomes a 4/4 Elemental creature until end of turn. It's still a land. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.illegal_type = TYPE_CREATURE;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_GR(1, 1), 0, NULL, NULL) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XGR(1, 1, 1), 0, &td, NULL) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		int choice = 0;
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_GR(1, 1), 0, NULL, NULL) ){
			if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XGR(1, 1, 1), 0, &td, NULL) ){
				int ai_choice = 0;
				if( (current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS) ||
					(current_turn != player && current_phase < PHASE_DECLARE_BLOCKERS)
				  ){
					ai_choice = 1;
				}
				choice = do_dialog(player, player, card, -1, -1, " Pump your dudes\n Animate a land\n Cancel", ai_choice);
			}
		}

		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, MANACOST_XGR(choice, 1, 1)) ){
			instance->number_of_targets = 0;
			if( choice == 1 ){
				pick_target(&td, "TARGET_LAND");
			}
			if( spell_fizzled != 1 ){
				instance->info_slot = 66+choice;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 66 ){
			pump_subtype_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, -1, 0, 0, KEYWORD_TRAMPLE, 0);
		}
		if( instance->info_slot == 67 && valid_target(&td) ){
			int animated = land_animation2(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 4, 4, 0, 0, 0, 0);
			get_card_instance(player, animated)->targets[9].card = SUBTYPE_ELEMENTAL;
		}
	}

	return 0;
}

// soul ransom --> impossible

int card_spark_trooper(int player, int card, event_t event){
  /* Spark Trooper	|1|R|R|W
   * Creature - Elemental Soldier 6/1
   * Trample, lifelink, haste
   * At the beginning of the end step, sacrifice this creature. */

	lifelink(player, card, event);
	return card_ball_lightning(player, card, event);
}

// soldier token --> rhino token

int card_sunhome_guildmage(int player, int card, event_t event){
	/* Sunhome Guildmage	|R|W
	 * Creature - Human Wizard 2/2
	 * |1|R|W: Creatures you control get +1/+0 until end of turn.
	 * |2|R|W: Put a 1/1 |Sred and |Swhite Soldier creature token with haste onto the battlefield. */

	 if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		if( has_mana_for_activated_ability(player, card, MANACOST_XRW(1, 1, 1)) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		card_instance_t *instance = get_card_instance(player, card);
		int choice = 0;
		int ai_choice = 1;
		if( has_mana_for_activated_ability(player, card, MANACOST_XRW(1, 1, 1)) ){
			if( has_mana_for_activated_ability(player, card, MANACOST_XRW(2, 1, 1)) ){
				if( current_phase > PHASE_MAIN1 && current_phase < PHASE_MAIN2 ){
					ai_choice = 0;
				}
				choice = do_dialog(player, player, card, -1, -1, " Pump your creatures\n Generate a Soldier\n Cancel", ai_choice);
			}
		}
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, MANACOST_XRW((choice == 0 ? 1 : 2), 1, 1)) ){
			instance->info_slot = 66+choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot == 66 ){
			pump_subtype_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, -1, 1, 0, 0, 0);
		}
		if( instance->info_slot == 67 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SOLDIER, &token);
			token.color_forced = COLOR_TEST_RED | COLOR_TEST_WHITE;
			token.s_key_plus = SP_KEYWORD_HASTE;
			generate_token(&token);
		}
	}

	return 0;
}

static int effect_thespians_stage(int player, int card, event_t event)
{
  if (effect_follows_control_of_attachment(player, card, event))
	return 0;

  if (IS_ACTIVATING(event))
	{
	  card_instance_t* instance = in_play(player, card);
	  if (!instance)
		return 0;

	  if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE)
		{
		  // Store attached-to player/card continuously up until activation, since they get set to -1/-1 in the attached card if the attachment leaves play
		  instance->targets[9].player = instance->damage_target_player;
		  instance->targets[9].card = instance->damage_target_card;
		}

	  int p = instance->targets[9].player;
	  int c = instance->targets[9].card;

	  if (p < 0 || c < 0)	// not yet attached
		return 0;

	  card_instance_t* aff = in_play(p, c);
	  if (!aff)
		return 0;

	  target_definition_t td;
	  default_target_definition(p, c, &td, TYPE_LAND);
	  td.preferred_controller = ANYBODY;

	  if (event == EVENT_CAN_ACTIVATE)
		{
		  if (is_tapped(p, c) || is_animated_and_sick(p, c) || !can_use_activated_abilities(p, c) || !can_target(&td))
			return 0;
		  aff->state |= STATE_TAPPED;
		  count_mana();
		  int rval = has_mana_for_activated_ability(p, c, MANACOST_X(2));
		  aff->state &= ~STATE_TAPPED;
		  return rval;
		}

	  if (event == EVENT_ACTIVATE)
		{
			if( current_turn == player ){
				ai_modifier -= 48;
			}
		  aff->state |= STATE_TAPPED;
		  if (!charge_mana_for_activated_ability(p, c, MANACOST_X(2)))
			{
			  aff->state &= ~STATE_TAPPED;
			  return 0;
			}

		  load_text(0, "TARGET_LAND");
		  instance->number_of_targets = 0;
		  int result = select_target(p, c - 1000, &td, text_lines[0], &instance->targets[0]);
		  if (!result)
			{
			  aff->state &= ~STATE_TAPPED;
			  cancel = 1;
			  return 0;
			}
		  instance->number_of_targets = 1;
		  dispatch_event(p, c, EVENT_TAP_CARD);
		}

	  if (event == EVENT_RESOLVE_ACTIVATION)
		{
		  if (!validate_arbitrary_target(&td, instance->targets[0].player, instance->targets[0].card))
			{
			  spell_fizzled = 1;
			  return 0;
			}

		  card_instance_t* tgt = get_card_instance(instance->targets[0].player, instance->targets[0].card);
		  /* Find internal_card_id to copy.  We want the current state if it's copying something else, but not an animated state or changed-into-artifact state.
		   *
		   * If it's not a creature, just take a round trip to csvid and back, so we don't copy change-into-artifact effects.
		   * If it's an Assembly Worker, then we want Mishra's Factory.
		   * Otherwise, if it's a Dryad Arbor, then we want Dryad Arbor.
		   * Otherwise, if it has targets[13].player set, assume it's a C manland; targets[13].player has the unanimated csvid.
		   *
		   * In any case, set up targets[12] and targets[13] so manlands work right.  (Cripes, that's wasteful.)
		   */
		  card_data_t* cd = &cards_data[tgt->internal_card_id];
		  int csvid = cd->id;
		  if (cd->type & TYPE_CREATURE)
			{
			  if (csvid == CARD_ID_ASSEMBLY_WORKER)
				csvid = CARD_ID_MISHRAS_FACTORY;
			  else if (csvid != CARD_ID_DRYAD_ARBOR && tgt->targets[13].player >= 0)
				csvid = tgt->targets[13].player;
			}

		  int iid = get_internal_card_id_from_csv_id(csvid);
		  if (iid == 0)	// Swamp - irritatingly inconvenient to store in dummy3
			iid = iid_draw_a_card;

		  aff->targets[12].card = iid;
		  card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
		  parent->dummy3 = aff->targets[12].card;
		  aff->targets[12].player = aff->targets[13].player = aff->targets[13].card = csvid;

		  // Test suite:
		  // Change to Underground Sea => check manastripes
		  // Change to Tropical Island => check manastripes
		  // Change to Mishra's Factory, then animate => should be Assembly Worker
		  // Change to Assembly Worker, then activate => should be Mishra's Factory until activate, then (after animating) Assembly Worker
		  // Change to Dryad Arbor => should be green
		  // Change to Celestial Colonnade, then animate => should be Celestial Colonnade Animated
		  // Change to Celestial Colonnade Animated, then animate => should be an unanimate Celestial Colonnade, then (after animating) Celestial Colonnade Animated
		  // Change to another Thespian's Stage that's copying something else => should be whatever the other Thespian's Stage was copying (unless it was animated, in which case it should become the land that can animate into that)
		  // Change to Forest, then animate with Living Lands => should be 1/1
		  // Put Living Lands in play then change to Forest => should be 1/1
		  // Change to Swamp => should be a Swamp
		}
	}

  if (event == EVENT_CHANGE_TYPE)
	{
	  // Mishra's Factory only responds during the first pass (wrongly, I think); patch over it
	  if ((land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS)
		  && cards_data[event_result].id != CARD_ID_MISHRAS_FACTORY
		  && cards_data[event_result].id != CARD_ID_ASSEMBLY_WORKER)
		return 0;

	  card_instance_t* instance = get_card_instance(player, card);
	  int iid = instance->dummy3;
	  if (!iid)
		return 0;
	  if (iid == iid_draw_a_card)
		iid = 0;	// Swamp - irritatingly inconvenient to store in dummy3

	  int p = instance->damage_target_player;
	  int c = instance->damage_target_card;
	  if (!affect_me(p, c))
		return 0;

	  card_instance_t* aff = in_play(p, c);
	  if (!aff)
		return 0;


	  if (land_can_be_played & LCBP_DURING_EVENT_CHANGE_TYPE_SECOND_PASS)
		{
		  if (iid >= 0 && cards_data[iid].id == CARD_ID_ASSEMBLY_WORKER)
			event_result = iid;
		  return 0;
		}

	  land_can_be_played |= LCBP_NEED_EVENT_CHANGE_TYPE_SECOND_PASS;	// So manlands can animate themselves
	  event_result = iid;

	  aff->regen_status |= KEYWORD_RECALC_SET_COLOR;	// So dryad arbor is correctly colored
	}

  return 0;
}

int card_thespians_stage(int player, int card, event_t event)
{
	/* Thespian's Stage	""	0x2005732
	 * Land
	 * |T: Add |C.
	 * |2, |T: ~ becomes a copy of target land, except it has this ability. */
	if (event == EVENT_RESOLVE_SPELL){
		create_targetted_legacy_activate(player, card, effect_thespians_stage, player, card);
	}

	// Don't send through for EVENT_CHANGE_TYPE; let the legacy handle it.
	if (event == EVENT_CHANGE_TYPE){
		return 0;
	}

	return mana_producer(player, card, event);
}

int card_treasury_thrull(int player, int card, event_t event){
  /* Treasury Thrull	|4|W|B
   * Creature - Thrull 4/4
   * Extort (Whenever you cast a spell, you may pay |WB. If you do, each opponent loses 1 life and you gain that much life.)
   * Whenever this creature attacks, you may return target artifact, creature, or enchantment card from your graveyard to your hand. */

	extort(player, card, event);
	dat_ability(player, card, event, duh_mode(player) ? DAT_RESOLVE_TRIGGER_MANDATORY : DAT_RESOLVE_TRIGGER_OPTIONAL, 0);
	if (event == EVENT_DAT_ABILITY){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT | TYPE_CREATURE | TYPE_ENCHANTMENT, "Select target artifact, creature, or enchantment card.");
		if (new_special_count_grave(player, &test) > 0 && !graveyard_has_shroud(player)){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
	}
	return 0;
}

int card_truefire_paladine(int player, int card, event_t event){
  /* Truefire Paladin |W|R
   * Creature — Human Knight 2/2
   * Vigilance
   * {R}{W}: Truefire Paladin gets +2/+0 until end of turn.
   * {R}{W}: Truefire Paladin gains first strike until end of turn. */

	if (event == EVENT_CHECK_ABILITIES && affected_card_controller == player && affect_me(player, card) &&
        generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_RW(1, 1), 0, NULL, NULL)){
        check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
    }

	if( event == EVENT_POW_BOOST ){
		int prev_key = get_card_instance(player, card)->targets[1].player > -1 ? get_card_instance(player, card)->targets[1].player : 0;
		if( check_for_ability(player, card, KEYWORD_FIRST_STRIKE) || is_unblocked(player, card) ||
			(prev_key & KEYWORD_FIRST_STRIKE) )
		{
			return generic_shade(player, card, event, 0, MANACOST_RW(1, 1), 2, 0, 0, 0);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_PUMP = 1,
		CHOICE_FIRST_STRIKE
	};

	card_instance_t *instance = get_card_instance(player, card);

	vigilance(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_RW(1, 1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_RW(1, 1)) ){
			int prev_key = get_card_instance(player, card)->targets[1].player > -1 ?
							get_card_instance(player, card)->targets[1].player : 0;
			int priority_first_strike = current_phase == PHASE_AFTER_BLOCKING && ! is_unblocked(player, card) &&
										!(check_for_ability(player, card, KEYWORD_FIRST_STRIKE) || (prev_key & KEYWORD_FIRST_STRIKE)) ?
										10 : 1;
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"+2/+0", 		1, 5,
								"First Strike", 1, priority_first_strike);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_PUMP ){
			return generic_shade(player, card, event, 0, MANACOST_RW(1, 1), 2, 0, 0, 0);
		}
		if( instance->info_slot == CHOICE_FIRST_STRIKE ){
			return generic_shade(player, card, event, 0, MANACOST_RW(1, 1), 0, 0, KEYWORD_FIRST_STRIKE, 0);
		}
	}

	return 0;
}

int card_unexpected_results(int player, int card, event_t event){
/* Unexpected Results	|2|G|U
 * Sorcery
 * Shuffle your library, then reveal the top card. If it's a nonland card, you may cast it without paying its mana cost.
 * If it's a land card, you may put it onto the battlefield and return ~ to its owner's hand. */

	if(event == EVENT_RESOLVE_SPELL ){
		int *deck = deck_ptr[player];
		int bounced = 0;
		if( deck[0] != -1 ){
			shuffle(player);
			reveal_card_iid(player, card, deck[0]);
			if (is_what(-1, deck[0], TYPE_LAND)){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_RANDOM,
									"Put onto battlefield", 1, 3,
									"Decline", 1, 1);
				if (choice == 1){
					put_into_play_a_card_from_deck(player, player, 0);
					bounced = 1;
					bounce_permanent(player, card);
					return 0;
				}
			}
			else if (can_legally_play_iid(player, deck[0])){
					int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_RANDOM,
										"Cast", 1, 3,
										"Decline", 1, 1);
					if (choice == 1){
						play_card_in_deck_for_free(player, player, 0);
					}
			}
			if( !bounced ){
				kill_card(player, card, KILL_DESTROY);
			}
		}
	}

	return basic_spell(player, card, event);
}

int card_urban_evolution(int player, int card, event_t event){
  /* Urban Evolution	|3|G|U
   * Sorcery
   * Draw three cards. You may play an additional land this turn. */

	if(event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 3);
		int legacy = create_legacy_effect(player, card, &check_playable_lands_legacy);
		card_instance_t *instance = get_card_instance(player, legacy);
		instance->targets[2].card = get_id(player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_vizkopa_confessor(int player, int card, event_t event){
  /* Vizkopa Confessor |3|W|B
   * Creature — Human Cleric 1/3
   * Extort (Whenever you cast a spell, you may pay {W/B}. If you do, each opponent loses 1 life and you gain that much life.)
   * When Vizkopa Confessor enters the battlefield, pay any amount of life. Target opponent reveals that many cards from his or her hand.
   * 	You choose one of them and exile it. */

	extort(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		if( can_pay_life(player, 1) ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.zone = TARGET_ZONE_PLAYERS;
			if( would_validate_arbitrary_target(&td, 1-player, -1) ){
				int amount = hand_count[1-player];
				if( amount > life[player]-6 ){
					amount = life[player]-6;
				}
				if( player != AI ){
					amount = choose_a_number(player, "Pay how much life?", hand_count[1-player]);
					if( amount > life[player] ){
						amount = life[player];
					}
					if( amount < 0 ){
						amount = 0;
					}
				}
				lose_life(player, amount);
				ec_definition_t ec;
				default_ec_definition(1-player, player, &ec);
				ec.cards_to_reveal = amount;
				ec.effect = EC_RFG;

				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ANY);
				new_effect_coercion(&ec, &this_test);
			}
		}
	}
	return 0;
}

/* ManalinkEh 2022: 0x2515d80; original cards/gatecrash.c:6022. */
static int vizkopa_guildmage_legacy(int player, int card, event_t event)
{
  int amount;
  int result;

  if (event == EVENT_STATIC_EFFECTS)
    event_flags |= 0x200000;
  amount = trigger_gain_life(player, card, event, player, RESOLVE_TRIGGER_MANDATORY);
  if (amount != 0)
  {
    result = check_battlefield_for_id(player, CARD_ID_EXQUISITE_BLOOD);
    if (result == 0)
    {
      lose_life(1 - player, amount);
    }
    else
    {
      lose_the_game(1 - player);
    }
  }
  if (event != EVENT_CLEANUP)
  {
    return 0;
  }
  kill_card(player, card, KILL_DESTROY);
  return 0;
}

int card_vizkopa_guildmage(int player, int card, event_t event){
  /* Vizkopa Guildmage	|W|B
   * Creature - Human Wizard 2/2
   * |1|W|B: Target creature gains lifelink until end of turn.
   * |1|W|B: Whenever you gain life this turn, each opponent loses that much life. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_XBW(1, 1, 1), 0, NULL, NULL) ){
			if( can_target(&td) ){
				return 1;
			}
			return player == HUMAN ? 1 : (instance->targets[1].player != 66 ? 1 : 0);
		}
	}

	if(event == EVENT_ACTIVATE ){
		if( instance->targets[1].player != 66 ){
			ai_modifier+=15;
		}
		int choice = 1;
		if( can_target(&td) ){
			int ai_choice = 1;
			if( instance->targets[1].player == 66 ){
				ai_choice = 0;
			}
			choice = do_dialog(player, player, card, -1, -1, " Give lifelink\n You gain, other loses\n Cancel", ai_choice);
		}
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		if(	charge_mana_for_activated_ability(player, card, MANACOST_XBW(1, 1, 1)) ){
			instance->number_of_targets = 0;
			if( choice == 0 ){
				pick_target(&td, "TARGET_CREATURE");
			}
			if( spell_fizzled != 1 ){
				instance->info_slot = 66+choice;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 66 && valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
									0, 0, 0, SP_KEYWORD_LIFELINK);
		}
		if( instance->info_slot == 67 ){
			card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
			parent->targets[1].player = 66;
			create_legacy_effect(player, card, &vizkopa_guildmage_legacy);
		}
	}

	if( event == EVENT_CLEANUP ){
		instance->targets[1].player = 0;
	}

	return 0;
}

int card_whispering_madness(int player, int card, event_t event){
  /* Whispering Madness	|2|U|B
   * Sorcery
   * Each player discards their hand, then draws cards equal to the greatest number of cards a player discarded this way.
   * Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player, its controller may cast a copy of the encoded card without paying its mana cost.) */

	if(event == EVENT_RESOLVE_SPELL ){
		int amount = MAX(hand_count[player], hand_count[1-player]);
		APNAP(p,{
					new_discard_all(p, player);
					draw_cards(p, amount);
				};
		);
		cipher(player, card);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_wojek_halberdier(int player, int card, event_t event)
{
  /* Wojek Halberdiers	|R|W
   * Creature - Human Soldier 3/2
   * Battalion - Whenever this creature and at least two other creatures attack, this creature gains first strike until end of turn. */

  battalion(player, card, event);

  if (event == EVENT_DAT_ABILITY)
  {
    pump_ability_until_eot(player, card, player, card, 0, 0, KEYWORD_FIRST_STRIKE, 0);
  }
  return 0;
}

static int zameck_guildmage_legacy(int player, int card, event_t event){
	if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
		enters_the_battlefield_with_counters(affected_card_controller, affected_card, event, COUNTER_P1_P1, 1);
	}
	if( event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_zameck_guildmage(int player, int card, event_t event)
{
  /* Zameck Guildmage	|G|U
   * Creature - Elf Wizard 2/2
   * |G|U: This turn, each creature you control enters the battlefield with an additional +1/+1 counter on it.
   * |G|U, Remove a +1/+1 counter from a creature you control: Draw a card. */

  card_instance_t *instance;
  int lands_or_choice;
  int paid_or_picked;
  unsigned int evolution_priority;
  target_definition_t td;

  if ((event == EVENT_CAN_ACTIVATE) || (event == EVENT_ACTIVATE))
  {
    base_target_definition(player, card, &td, 2);
    td.allowed_controller = player;
    td.preferred_controller = player;
    td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
    td.extra = 0;
    instance = get_card_instance(player, card);
    if (event == EVENT_CAN_ACTIVATE)
    {
      if (generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, 0, 0, 1, 1, 0, 0, 0, NULL,
                                    NULL) == 0)
      {
        return 0;
      }
      if (can_target(&td) == 0)
      {
        lands_or_choice = count_subtype(player, 1, -1);
        if (((5 < lands_or_choice) && (current_phase < 0x15)) && (current_turn == player))
        {
          return 1;
        }
        return (unsigned int)(player == 0);
      }
      return 1;
    }
    if (event == EVENT_ACTIVATE)
    {
      instance->number_of_targets = '\0';
      lands_or_choice = count_subtype(player, 1, -1);
      evolution_priority = 0;
      if (((5 < lands_or_choice) && (current_phase < 0x15)) && (current_turn == player))
      {
        evolution_priority = 1;
        ai_modifier = ai_modifier + 0xf;
      }
      if (can_target(&td) == 0)
      {
        if (charge_mana_for_activated_ability(player, card, 0, 0, 1, 1, 0, 0) == 0)
        {
          return 0;
        }
        lands_or_choice = 0;
      }
      else
      {
        lands_or_choice =
            do_dialog(player, player, card, -1, -1,
                      " Global evolution\n Remove counter & draw\n Cancel", evolution_priority ^ 1);
        if (lands_or_choice == 2)
        {
          spell_fizzled = 1;
          return 0;
        }
        paid_or_picked = charge_mana_for_activated_ability(player, card, 0, 0, 1, 1, 0, 0);
        if (paid_or_picked == 0)
        {
          return 0;
        }
        if ((lands_or_choice == 1) && (paid_or_picked = new_pick_target(
                                           &td, "Select a creature with a +1/+1 counter.", 0, 0x81),
                                       paid_or_picked != 0))
        {
          remove_counters(player, card, instance->targets[0].player, instance->targets[0].card,
                          COUNTER_P1_P1, 1);
        }
      }
      if (spell_fizzled == 1)
      {
        return 0;
      }
      instance->info_slot = (lands_or_choice + 0x42);
      return 0;
    }
  }
  else
  {
    if ((event != EVENT_RESOLVE_ACTIVATION) && (event != EVENT_CLEANUP))
    {
      return 0;
    }
    base_target_definition(player, card, &td, 2);
    td.allowed_controller = player;
    td.preferred_controller = player;
    td.special = TARGET_SPECIAL_REQUIRES_COUNTER;
    td.extra = 0;
    instance = get_card_instance(player, card);
  }
  if (event == EVENT_RESOLVE_ACTIVATION)
  {
    lands_or_choice = instance->info_slot;
    if (lands_or_choice == 0x42)
    {
      create_legacy_effect(instance->parent_controller, instance->parent_card,
                           zameck_guildmage_legacy);
      lands_or_choice = instance->info_slot;
    }
    if (lands_or_choice == 0x43)
    {
      draw_cards(player, 1);
      return 0;
    }
  }
  return 0;
}

int card_zhur_taa_swine(int player, int card, event_t event){
  /* Zhur-Taa Swine	|3|R|G
   * Creature - Boar 5/4
   * Bloodrush - |1|R|G, Discard this card: Target attacking creature gets +5/+4 until end of turn. */

	return bloodrush(player, card, event, 1, 0, 0, 1, 1, 0, 5, 4, 0, 0);
}

// Hybrid

int card_arrows_of_justice(int player, int card, event_t event){
  /* Arrows of Justice	|2|RW
   * Instant
   * ~ deals 4 damage to target attacking or blocking creature. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	card_instance_t *instance = get_card_instance( player, card );


	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( hybrid_casting(player, card, 0) ){
			pick_target(&td, "TARGET_ATTACKING_BLOCKING_CREATURE");
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 4, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

// beckon apparition --> already coded

int card_biomass_mutation(int player, int card, event_t event){
  /* Biomass Mutation	|X|GU|GU
   * Instant
   * Creatures you control have base power and toughness X/X until end of turn. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				set_x_for_x_spells(player, card, event, x_value);
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card );
		set_pt_and_abilities_until_eot(player, card, player, -1, instance->info_slot, instance->info_slot, 0, 0, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_bioshift(int player, int card, event_t event){
  /* Bioshift	|GU
   * Instant
   * Move any number of +1/+1 counters from target creature onto another target creature with the same controller. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			instance->number_of_targets = 0;
			if( pick_target(&td, "TARGET_CREATURE") ){
				if( ! count_1_1_counters(instance->targets[0].player, instance->targets[0].card) ){
					ai_modifier -= 25;
				}
				target_definition_t td1;
				default_target_definition(player, card, &td1, TYPE_CREATURE);
				td.allowed_controller = instance->targets[0].player;
				td.preferred_controller = instance->targets[0].player;
				new_pick_target(&td1, "TARGET_CREATURE", 1, 1);
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) ){
			target_definition_t td1;
			default_target_definition(player, card, &td1, TYPE_CREATURE);
			td.allowed_controller = instance->targets[0].player;
			td.preferred_controller = instance->targets[0].player;
			if( validate_target(player, card, &td, 1) ){
				int amount = count_1_1_counters(instance->targets[0].player, instance->targets[0].card);
				if( amount > 0 ){
					if( player != AI ){
						int result = choose_a_number(player, "Move how many +1/+1 counters?", amount);
						if( result < amount && result > -1 ){
							amount = result;
						}
					}
					remove_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, amount);
					add_counters(player, card, instance->targets[1].player, instance->targets[1].card, COUNTER_P1_P1, amount);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_boros_reckoner(int player, int card, event_t event){
	/* Boros Reckoner	|RW|RW|RW	0x200ba06
	 * Creature - Minotaur Wizard 3/3
	 * Whenever ~ is dealt damage, it deals that much damage to any target.
	 * |RW: ~ gains first strike until end of turn. */
	if (event == EVENT_CHECK_ABILITIES && affect_me(player, card)){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 0, 0, 0, 0, 1, 0);
		if (has_mana_hybrid(player, 1, COLOR_RED, COLOR_WHITE, c1) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL)){
			check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
		}
	}
	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card)  ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 0, 0, 0, 0, 1, 0);
		return has_mana_hybrid(player, 1, COLOR_RED, COLOR_WHITE, c1);
	}

	if(event == EVENT_ACTIVATE ){
		int c1 = get_cost_mod_for_activated_abilities(player, card, 0, 0, 0, 0, 1, 0);
		charge_mana_hybrid(player, card, 1, COLOR_RED, COLOR_WHITE, c1);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		int pp = instance->parent_controller, pc = instance->parent_card;
		pump_ability_until_eot(pp, pc, pp, pc, 0, 0, KEYWORD_FIRST_STRIKE, 0);
	}

	return card_spitemare(player, card, event);
}

int card_burning_tree_emissary(int player, int card, event_t event){
  /* Burning-Tree Emissary	|RG|RG
   * Creature - Human Shaman 2/2
   * When this creature enters, add |R|G. */

	hybrid(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		produce_mana_multi(player, MANACOST_RG(1, 1));
	}

	return 0;
}

static int coerced_confession_legacy(int player, int card, event_t event){
	enable_xtrigger_flags |= ENABLE_XTRIGGER_MILLED;
	if( xtrigger_condition() == XTRIGGER_MILLED && affect_me(player, card) && reason_for_trigger_controller == player ){
		card_instance_t *instance = get_card_instance(player, card);
		if( trigger_cause_controller == instance->targets[0].player ){
			if (event == EVENT_TRIGGER)
				event_result |= RESOLVE_TRIGGER_MANDATORY;

			if (event == EVENT_RESOLVE_TRIGGER){
				int zombo = 0;
				int i;
				for (i = 0; i< num_cards_milled; i++){
					if( cards_milled[i].source != -1 && is_what(-1,  cards_milled[i].internal_card_id, TYPE_CREATURE) ){
						zombo++;
					}
				}
				if( zombo ){
					draw_cards(player, zombo);
				}
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	return 0;
}

int card_coerced_confession(int player, int card, event_t event){
  /* Coerced Confession |4|{U/B}
   * Sorcery
   * Target player puts the top four cards of his or her library into his or her graveyard.
   * You draw a card for each creature card put into that graveyard this way. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( hybrid_casting(player, card, 0) ){
			return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int legacy = create_legacy_effect(player, card, &coerced_confession_legacy);
			get_card_instance(player, legacy)->targets[0].player = instance->targets[0].player;
			mill(instance->targets[0].player, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_deathcult_rogue(int player, int card, event_t event){
/* CARD_ID_DEATHCULT_ROGUE	12919
Deathcult Rogue	|1|UB|UB
Creature - Human Rogue 2/2
~ can't be blocked except by Rogues. */

	hybrid(player, card, event);
	if(event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		if( player == attacking_card_controller && card == attacking_card && ! has_subtype(affected_card_controller, affected_card, SUBTYPE_ROGUE) ){
			event_result = 1;
		}
	}
	return 0;
}

int card_gift_of_orzhova(int player, int card, event_t event){
/* CARD_ID_GIFT_OF_ORZHOVA	12957
Gift of Orzhova	|1|WB|WB
Enchantment - Aura
Enchant creature
Enchanted creature gets +1/+1 and has flying and lifelink. */

	hybrid(player, card, event);
	return generic_aura(player, card, event, player, 1, 1, KEYWORD_FLYING, SP_KEYWORD_LIFELINK, 0, 0, 0);
}

int card_immortal_servitude(int player, int card, event_t event){
/* CARD_ID_IMMORTAL_SERVITUDE	12983
Immortal Servitude	|X|WB|WB|WB
Sorcery
Return each creature card with converted mana cost X from your graveyard to the battlefield. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				set_x_for_x_spells(player, card, event, x_value);
			}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card );

		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.cmc = instance->info_slot;
		new_reanimate_all(player, card, player, &test, REANIMATE_DEFAULT);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_merfolk_of_the_depths(int player, int card, event_t event){
/* CARD_ID_MERFOLK_OF_THE_DEPTHS	13004
Merfolk of the Depths	|4|GU|GU
Creature - Merfolk Soldier 4/2
Flash (You may cast this spell any time you could cast an instant.) */

	hybrid(player, card, event);
	return flash(player, card, event);
}

int card_nightveil_specter(int player, int card, event_t event)
{
  /* Nightveil Specter	|UB|UB|UB
   * Creature - Specter 2/3
   * Flying
   * Whenever ~ deals combat damage to a player, that player exiles the top card of his or her library.
   * You may play cards exiled with ~. */

	hybrid(player, card, event);
	return nightveil_specter_like_ability(player, card, event, NSLA_MUST_PAY_MANACOST_OF_EXILED_CARDS | NSLA_EXILE_ONLY_WITH_COMBAT_DAMAGE |
			NSLA_EXILE_ONLY_WHEN_DAMAGING_PLAYER, 1, get_id(player, card));
}

int card_pit_fight(int player, int card, event_t event){
	/* Pit Fight	|1|RG
	 * Instant
	 * Target creature you control fights another target creature. */
	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && can_target(&td) && target_available(player, card, &td1) > 1 ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td1, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			instance->number_of_targets = 0;
			if( pick_target(&td, "TARGET_CREATURE") ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				new_pick_target(&td1, "TARGET_CREATURE", 1, 1);
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td1, 1) ){
			fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_rubblebelt_raiders(int player, int card, event_t event)
{
  /* CARD_ID_RUBBLEBELT_RAIDERS	13039
Rubblebelt Raiders	|1|RG|RG|RG
Creature - Human Warrior 3/3
Whenever ~ attacks, put a +1/+1 counter on it for each attacking creature you control. */

  hybrid(player, card, event);

  dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
  if (event == EVENT_DAT_ABILITY)
    add_counters(player, card, player, card, COUNTER_P1_P1, count_attackers(player));
  return 0;
}

int card_shattering_blow(int player, int card, event_t event){
/* CARD_ID_SHATTERING_BLOW	13053
Shattering Blow	|1|RW
Instant
Exile target artifact. */

	modify_cost_for_hybrid_spells(player, card, event, 0);

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance( player, card );


	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( hybrid_casting(player, card, 0) ){
			return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact to exile.", 1, NULL);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

// Artifacts

int card_armored_transport(int player, int card, event_t event)
{
  /* CARD_ID_ARMORED_TRANSPORT	12883
   * Armored Transport	|3
   * Artifact Creature - Construct 2/1
   * Prevent all combat damage that would be dealt to ~ by creatures blocking it. */

  int opponent_or_result;
  card_instance_t *damage;
  card_instance_t *blocking_creature;
  int card_00;
  if (event == EVENT_CHECK_ABILITIES)
  {
    if ((((card == affected_card) && (player == affected_card_controller)) &&
         (current_turn == player)) &&
        ((current_phase < 0x18 &&
          (opponent_or_result = is_humiliated(player, card, AL_STATIC), opponent_or_result == 0))))
    {
      check_abilities_toughness = check_abilities_toughness + 0x3fff;
    }
  }
  else
  {

    if (((((event == EVENT_PREVENT_DAMAGE) && (current_turn == player)) &&
          ((opponent_or_result = is_attacking(player, card),
            opponent_or_result != 0 &&
                (((opponent_or_result = is_humiliated(player, card, AL_STATIC),
                   opponent_or_result == 0 &&
                       (damage = get_card_instance(affected_card_controller, affected_card),
                        damage->internal_card_id == damage_card)) &&
                  (damage->damage_target_card == card)))))) &&
         ((damage->damage_target_player == player && (0 < damage->info_slot)))) &&
        ((opponent_or_result = 1 - damage->damage_target_player,
          damage->damage_source_player == opponent_or_result &&
              (card_00 = 0, 0 < active_cards_count[opponent_or_result]))))
    {
      do
      {
        blocking_creature = in_play(opponent_or_result, card_00);
        if (((blocking_creature != NULL) && (is_what(opponent_or_result, card_00, 2) != 0)) &&
            ((damage->damage_source_card == card_00 &&
              (blocking_creature = get_card_instance(opponent_or_result, card_00),
               (unsigned int)blocking_creature->blocking == card))))
        {
          prevent_damage(affected_card_controller, affected_card, damage->info_slot);
          return 0;
        }
        card_00 = card_00 + 1;
      } while (card_00 < active_cards_count[opponent_or_result]);
    }
  }
  return 0;
}

int card_boros_keyrune(int player, int card, event_t event){
/* CARD_ID_BOROS_KEYRUNE	12901
Boros Keyrune	|3
Artifact
|T: Add |R or |W to your mana pool.
|R|W: ~ becomes a 1/1 |Sred and |Swhite Soldier artifact creature with double strike until end of turn. (It deals both first-strike and regular combat damage.)*/

	return keyrune(player, card, event, MANACOST_RW(1, 1), 1, 1, KEYWORD_DOUBLE_STRIKE, 0,
					get_sleighted_color_test(player, card, COLOR_TEST_WHITE) | get_sleighted_color_test(player, card, COLOR_TEST_RED),
					SUBTYPE_SOLDIER);
}

int card_dimir_keyrune(int player, int card, event_t event){
/* CARD_ID_DIMIR_KEYRUNE	12927
Dimir Keyrune	|3
Artifact
|T: Add |U or |B to your mana pool.
|U|B: ~ becomes a 2/2 |Sblue and |Sblack Horror artifact creature until end of turn and can't be blocked this turn. */

	return keyrune(player, card, event, MANACOST_BU(1, 1), 2, 2, 0, SP_KEYWORD_UNBLOCKABLE,
					get_sleighted_color_test(player, card, COLOR_TEST_BLACK) | get_sleighted_color_test(player, card, COLOR_TEST_BLUE),
					SUBTYPE_HORROR);
}

int card_glaring_spotlight(int player, int card, event_t event)
{
  /* Glaring Spotlight	|1
   * Artifact
   * Creatures your opponents control with hexproof can be the targets of spells and abilities you control as though they didn't have hexproof.
   * |3, Sacrifice ~: Creatures you control gain hexproof until end of turn and are unblockable this turn. */

  if (event == EVENT_ABILITIES && affected_card_controller == 1-player && is_what(affected_card_controller, affected_card, TYPE_CREATURE)
	  && !is_humiliated(player, card, AL_STATIC))
	set_special_flags(affected_card_controller, affected_card, SF_HEXPROOF_OVERRIDE);

  if (event == EVENT_RESOLVE_ACTIVATION)
	pump_subtype_until_eot(player, card, player, -1, 0, 0, 0, SP_KEYWORD_HEXPROOF|SP_KEYWORD_UNBLOCKABLE);

  return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(3), 0, NULL, NULL);
}

int card_guardian_of_the_gateless(int player, int card, event_t event)
{
/* CARD_ID_GUARDIAN_OF_THE_GATELESS	12967
Guardian of the Gateless	|4|W
Creature - Angel 3/3
Flying
~ can block any number of creatures.
Whenever ~ blocks, it gets +1/+1 until end of turn for each creature it's blocking. */

  creature_can_block_additional(player, card, event, 255);

  if (event == EVENT_DECLARE_BLOCKERS)
	{
	  int num_blocking = count_creatures_this_is_blocking(player, card);
	  if (num_blocking > 0)
		pump_until_eot(player, card, player, card, num_blocking, num_blocking);
	}

  return 0;
}

int card_gruul_keyrune(int player, int card, event_t event){
/* CARD_ID_GRUUL_KEYRUNE	12965
Gruul Keyrune	|3
Artifact
|T: Add |R or |G to your mana pool.
|R|G: ~ becomes a 3/2 |Sred and |Sgreen Beast artifact creature with trample until end of turn. */

	return keyrune(player, card, event, MANACOST_GR(1, 1), 3, 2, KEYWORD_TRAMPLE, 0,
					get_sleighted_color_test(player, card, COLOR_TEST_GREEN) | get_sleighted_color_test(player, card, COLOR_TEST_RED),
					SUBTYPE_BEAST);
}

// illusionist's bracers --> impossible

// millennial gargoyle --> vanilla

int card_orzhov_keyrune(int player, int card, event_t event){
/* CARD_ID_ORZHOV_KEYRUNE	13026
Orzhov Keyrune	|3
Artifact
|T: Add |W or |B to your mana pool.
|W|B: ~ becomes a 1/4 |Swhite and |Sblack Thrull artifact creature with lifelink until end of turn. */

	return keyrune(player, card, event, MANACOST_BW(1, 1), 1, 4, 0, SP_KEYWORD_LIFELINK,
					get_sleighted_color_test(player, card, COLOR_TEST_BLACK)| get_sleighted_color_test(player, card, COLOR_TEST_WHITE),
					SUBTYPE_THRULL);
}

int card_razortip_whip(int player, int card, event_t event){
	/* Razortip Whip	|2	0x2009bb6
	 * Artifact
	 * |1, |T: ~ deals 1 damage to target opponent or planeswalker. */
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	opponent_or_pw_target_definition(player, card, &td);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		damage_target0(player, card, 1);
		get_card_instance(player, card)->number_of_targets = 0;
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_OPPONENT_OR_PLANESWALKER");
}

int card_riot_gear(int player, int card, event_t event){
/* CARD_ID_RIOT_GEAR	13037
Riot Gear	|2
Artifact - Equipment
Equipped creature gets +1/+2.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

	return vanilla_equipment(player, card, event, 2, 1, 2, 0, 0);
}

int card_simic_keyrune(int player, int card, event_t event){
/* CARD_ID_SIMIC_KEYRUNE	13059
Simic Keyrune	|3
Artifact
|T: Add |G or |U to your mana pool.
|G|U: ~ becomes a 2/3 |Sgreen and |Sblue Crab artifact creature with hexproof until end of turn.
(It can't be the target of spells or abilities your opponents control.)*/

	return keyrune(player, card, event, MANACOST_UG(1, 1), 2, 3, 0, SP_KEYWORD_HEXPROOF,
					get_sleighted_color_test(player, card, COLOR_TEST_BLUE) | get_sleighted_color_test(player, card, COLOR_TEST_GREEN),
					SUBTYPE_CRAB);
}

int card_skyblinder_staff(int player, int card, event_t event){
/* CARD_ID_SKYBLINDER_STAFF	13065
Skyblinder Staff	|1
Artifact - Equipment
Equipped creature gets +1/+0 and can't be blocked by creatures with flying.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

	if( is_equipping(player, card) && event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player == attacking_card_controller && instance->damage_target_card == attacking_card &&
			check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) )
		{
			event_result = 1;
		}
	}

	return vanilla_equipment(player, card, event, 3, 1, 0, 0, 0);
}

// Lands

// "gate" lands --> azorius guildgate

int card_sapphire_drake(int player, int card, event_t event){
/* CARD_ID_SAPPHIRE_DRAKE	13044
Sapphire Drake	|5|U
Creature - Drake 4/4
Flying
Each creature you control with a +1/+1 counter on it has flying. */

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
		is_what(affected_card_controller, affected_card, TYPE_CREATURE) && affected_card_controller == player )
	{
		if( count_1_1_counters(affected_card_controller, affected_card) > 0 ){
			event_result |= KEYWORD_FLYING;
		}
	}
	return 0;
}

int card_scatter_arc(int player, int card, event_t event){
/* CARD_ID_SCATTER_ARC	13046
Scatter Arc	|3|U
Instant
Counter target noncreature spell.
Draw a card. */

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
	}
	return card_negate(player, card, event);
}
