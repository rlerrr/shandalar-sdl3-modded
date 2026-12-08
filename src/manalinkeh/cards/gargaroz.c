#include "manalink.h"

// Cards that couls change targets

static const char* has_only_1_target_and_could_legally_change_target(int who_chooses, int player,
                                                                     int card, int unused_source_player, int unused_source_card)
{
  card_instance_t *eff = get_card_instance(player, card);
	if( eff->number_of_targets == 0 || eff->number_of_targets > 1)
		return "must have only 1 target";
	if( !(call_card_function(player, card, EVENT_CAN_CHANGE_TARGET) ) )
		return "this spell cannot change its target";

	return NULL;
}

int card_deflection(int player, int card, event_t event){
	/*CARD_ID_DEFLECTION	1013
	Deflection	|3|U
	Instant
	Change the target of target spell with a single target.*/
	return deflect_one_target(player, card, event, NULL);
}

int card_divert(int player, int card, event_t event){
	/*CARD_ID_DIVERT	5543
	Divert	|U
	Instant
	Change the target of target spell with a single target unless that spell's controller pays |2.*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( has_mana(card_on_stack_controller, COLOR_COLORLESS, 2) )
			ai_modifier-=25;
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( counterspell_validate(player, card, &td_spell, 0) ){
			charge_mana(instance->targets[0].player, COLOR_COLORLESS, 2);
			if( spell_fizzled == 1 ){
				get_card_instance(instance->targets[0].player, instance->targets[0].card)->targets[0] = instance->targets[1];
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return deflect_one_target(player, card, event, &td_spell);
}

int card_imps_mischief(int player, int card, event_t event){
	/*CARD_ID_IMPS_MISCHIEF	8793
	Imp's Mischief	|1|B
	Instant
	Change the target of target spell with a single target. You lose life equal to that spell's converted mana cost.*/

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( life[player]-get_cmc(card_on_stack_controller, card_on_stack) < 6)
			ai_modifier-=25;
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( counterspell_validate(player, card, &td_spell, 0) ){
			deflect_one_target(player, card, event, &td_spell);
			lose_life(player, get_cmc(instance->targets[0].player, instance->targets[0].card));
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return deflect_one_target(player, card, event, &td_spell);
}

int card_misdirection(int player, int card, event_t event){
	/*CARD_ID_MISDIRECTION	4535
	Misdirection	|3|U|U
	Instant
	You may exile a |Sblue card from your hand rather than pay this spell's mana cost.
	Change the target of target spell with a single target.*/

	al_pitchspell(player, card, event, COLOR_BLUE, 0);

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	if ( event == EVENT_CAN_CAST ){
		return deflect_one_target(player, card, event, &td_spell);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( casting_al_pitchspell(player, card, event, COLOR_BLUE, 0) ){
			deflect_one_target(player, card, event, &td_spell);
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		deflect_one_target(player, card, event, &td_spell);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_quicksilver_dragon(int player, int card, event_t event){
	/*CARD_ID_QUICKSILVER_DRAGON	6230
	Quicksilver Dragon	|4|U|U
	Creature - Dragon 5/5
	Flying
	|U: If target spell has only one target and that target is ~, change that spell's target to another creature.
	Morph |4|U (You may cast this card face down as a 2/2 creature for |3. Turn it face up any time for its morph cost.)*/

	if( IS_GAA_EVENT(event) )
		return deflect_away_from_me(player, card, event, 0, MANACOST_U(1), 0, NULL, 1);

	return morph(player, card, event, MANACOST_XU(4,1));
}

int card_silver_wyvern(int player, int card, event_t event){
	/*CARD_ID_SILVER_WYVERN	3421
	Silver Wyvern	|3|U|U
	Creature - Drake 4/3
	Flying
	|U: Change the target of target spell or ability that targets only ~. The new target must be a creature.*/
	if(IS_GAA_EVENT(event))
		return deflect_away_from_me(player, card, event, 0, MANACOST_U(1), 0, NULL, 1);

	return 0;
}

static const char* has_only_1_target_and_could_legally_change_target_and_targets_a_player(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
	card_instance_t* eff = get_card_instance(player, card);
	if( eff->number_of_targets == 0 || eff->number_of_targets > 1)
		return "must have only 1 target";
	if( eff->targets[0].card != -1 )
		return "must target a player";
	if( ! call_card_function(player, card, EVENT_CAN_CHANGE_TARGET) )
		return "has only 1 legal target";

	return NULL;
}

int card_rebound(int player, int card, event_t event){
	/*CARD_ID_REBOUND	3411
	Rebound	|1|U
	Instant
	Change the target of target spell that targets only a player. The new target must be a player.*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target_and_targets_a_player);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	if( event == EVENT_CAN_CAST )
		return deflect_one_target(player, card, event, &td_spell);

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(card_on_stack_controller, card_on_stack, SF2_REBOUND);
		deflect_one_target(player, card, event, &td_spell);
		remove_special_flags2(card_on_stack_controller, card_on_stack, SF2_REBOUND);
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( counterspell_validate(player, card, &td_spell, 0) ){
			deflect_one_target(player, card, event, &td_spell);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ricochet_trap(int player, int card, event_t event){
	/*CARD_ID_RICOCHET_TRAP	10820
	Ricochet Trap	|3|R
	Instant - Trap
	If an opponent cast a |Sblue spell this turn, you may pay |R rather than pay this spell's mana cost.
	Change the target of target spell with a single target.*/

	if( event == EVENT_MODIFY_COST ){	//inaccurate - assumes player will always cast for reduced cost if able
		if (get_trap_condition(1-player, TRAP_STORM_BLUE) > 0){
			COST_COLORLESS = 0;
			COST_WHITE = 0;
			COST_BLUE = 0;
			COST_BLACK = 0;
			COST_RED = 1;
			COST_GREEN = 0;
		}
	}

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	if(event == EVENT_RESOLVE_SPELL){
		deflect_one_target(player, card, event, &td_spell);
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return deflect_one_target(player, card, event, &td_spell);
}

static const char* has_only_1_target_and_could_legally_change_target_and_targets_a_creature(int who_chooses, int player, int card, int source_player, int source_card)
{
	card_instance_t* eff = get_card_instance(player, card);
	if( eff->number_of_targets == 0 || eff->number_of_targets > 1)
		return "must have only 1 target";
	if( ! is_what(eff->targets[0].player, eff->targets[0].card, TYPE_CREATURE) )
		return "must target a creature";
	if( ! call_card_function(player, card, EVENT_CAN_CHANGE_TARGET) )
		return "has only 1 legal target";

	return NULL;
}

int card_meddle(int player, int card, event_t event){
	/*CARD_ID_MEDDLE	2538
	Meddle	|1|U
	Instant
	If target spell has only one target and that target is a creature, change that spell's target to another creature.*/

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_could_legally_change_target_and_targets_a_creature);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	if (event == EVENT_CAN_CAST ){
		return deflect_one_target(player, card, event, &td_spell);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		set_special_flags2(card_on_stack_controller, card_on_stack, SF2_QUICKSILVER_DRAGON);
		deflect_one_target(player, card, event, &td_spell);
		remove_special_flags2(card_on_stack_controller, card_on_stack, SF2_QUICKSILVER_DRAGON);
	}

	if(event == EVENT_RESOLVE_SPELL){
		deflect_one_target(player, card, event, &td_spell);
		kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_redirect(int player, int card, event_t event){
	/*CARD_ID_REDIRECT	11166
	Redirect	|U|U
	Instant
	You may choose new targets for target spell.*/

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) )
			deflect_multi_targets(player, card, event, NULL);
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return deflect_multi_targets(player, card, event, NULL);
}

int card_wild_ricochet(int player, int card, event_t event){
	/*CARD_ID_WILD_RICOCHET	9311
	Wild Ricochet	|2|R|R
	Instant
	You may choose new targets for target instant or sorcery spell. Then copy that spell. You may choose new targets for the copy.
	Nope, doesn't need targets, so if targets > 0...*/
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SPELL);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) )
		return deflect_multi_targets(player, card, event, &td);

	if(event == EVENT_RESOLVE_SPELL){
		if( counterspell_validate(player, card, &td, 0) ){
			card_instance_t *instance = get_card_instance( player, card );
			deflect_multi_targets(player, card, event, &td);
			copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_goblin_flectomancer(int player, int card, event_t event){
	/*CARD_ID_GOBLIN_FLECTOMANCER	8062
	Goblin Flectomancer	|U|R|R
	Creature - Goblin Wizard 2/2
	Sacrifice ~: You may change the targets of target instant or sorcery spell.*/
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_SPELL);

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_SACRIFICE_ME, MANACOST0, 0, &td, NULL);


	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK | GAA_SACRIFICE_ME, MANACOST0, 0, &td, NULL);
		if( spell_fizzled != 1 )
			deflect_multi_targets(player, card, EVENT_CAST_SPELL, &td);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( counterspell_validate(player, card, &td, 0) )
			deflect_multi_targets(player, card, EVENT_RESOLVE_SPELL, &td);
		kill_card(player, card, KILL_SACRIFICE);
	}

	return 0;
}

static int activate_deflect(int player, int card, int event, target_definition_t* td /*optional*/)
{
  if (event == EVENT_CAN_ACTIVATE)
	return deflect_one_target(player, card, EVENT_CAN_CAST, td);

  if (event == EVENT_ACTIVATE)
	return deflect_one_target(player, card, EVENT_CAST_SPELL, td);

  if (event == EVENT_RESOLVE_ACTIVATION)
	return deflect_one_target(player, card, EVENT_RESOLVE_SPELL, td);

  return 0;
}

int card_willbender(int player, int card, event_t event){
	/*CARD_ID_WILLBENDER	6465
	Willbender	|1|U
	Creature - Human Wizard 1/2
	Morph |1|U (You may cast this card face down as a 2/2 creature for |3. Turn it face up any time for its morph cost.)
	When ~ is turned face up, change the target of target spell or ability with a single target.*/

  card_instance_t *instance = get_card_instance( player, card );

  if (event == EVENT_CAN_UNMORPH)
	{
	  if (!has_mana_multi(player, MANACOST_XU(1,1)) )
		return 0;

	  int df = instance->targets[9].card = activate_deflect(player, card, EVENT_CAN_ACTIVATE, NULL);
	  return df ? df : 1;
	}

  int mf = morph(player, card, event, MANACOST_XU(1,1));

  if (event == EVENT_UNMORPH)
	{
	  if (cancel != 1 && card_on_stack_controller != -1 && instance->targets[9].card == 99)
		{
		  activate_deflect(player, card, EVENT_ACTIVATE, NULL);
		  if (cancel == 1)
			{
			  cancel = 0;
			  instance->targets[9].card = 0;
			  ai_modifier -= 96;
			}
		}
	  else
		ai_modifier -= 96;
	}

  if (event == EVENT_TURNED_FACE_UP)
	{
	  if (instance->targets[9].card == 99)
		activate_deflect(player, card, EVENT_RESOLVE_ACTIVATION, NULL);
	  cancel = 0;
	}

  return mf;
}

static const char* can_legally_change_target_to_me(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	card_instance_t* eff = get_card_instance(player, card);
	if( eff->number_of_targets == 0 )
		return "must have at least 1 target";
	target_t prev_9 = eff->targets[9];
	eff->targets[9].player = targeting_player;
	eff->targets[9].card = targeting_card;
	set_special_flags2(player, card, SF2_SPELLSKITE);
	int rvalue = call_card_function(player, card, EVENT_CAN_CAST);
	eff->targets[9] = prev_9;
	remove_special_flags2(player, card, SF2_SPELLSKITE);
	return rvalue ? NULL :"cannot target this creature";
}

int card_mizzium_meddler(int player, int card, event_t event){
	/*CARD_ID_MIZZIUM_MEDDLER	15182
	Mizzium Meddler	|2|U
	Creature - Vedalken Wizard 1/4
	Flash (You may cast this spell any time you could cast an instant.)
	When ~ enters the battlefield, you may change a target of target spell or ability to ~.*/

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(can_legally_change_target_to_me);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	card_instance_t *instance = get_card_instance( player, card );

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));


	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td_spell, 0) ){
			instance->info_slot = 1;
			return 99;
		}
		else{
			instance->info_slot = 0;
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)  && current_turn == player){
		ai_modifier -= 10;
	}

	if( event == EVENT_ETB_ABILITY ){
		if( instance->info_slot == 1 ){
			instance->targets[0].player = card_on_stack_controller;
			instance->targets[0].card = card_on_stack;
			instance->number_of_targets = 1;
			set_special_flags2(instance->targets[0].player, instance->targets[0].card, SF2_SPELLSKITE);
			int rvalue = call_card_function(instance->targets[0].player, instance->targets[0].card, EVENT_CHANGE_TARGET);
			remove_special_flags2(instance->targets[0].player, instance->targets[0].card, SF2_SPELLSKITE);
			if( rvalue != -1 ){
				instance->info_slot = rvalue;
			}
			else{
				spell_fizzled = 1;
			}

			if( counterspell_validate(player, card, &td_spell, 0) ){
				card_instance_t *spell = get_card_instance( instance->targets[0].player, instance->targets[0].card );
				spell->targets[instance->info_slot].player = player;
				spell->targets[instance->info_slot].card = card;
			}
		}
	}
	return 0;
}

static const char* has_only_1_target_and_targets_a_creature_and_can_legally_change_target_to_me(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	card_instance_t* eff = get_card_instance(player, card);
	if( eff->number_of_targets == 0 || eff->number_of_targets > 1)
		return "must have only 1 target";
	if( ! is_what(eff->targets[0].player, eff->targets[0].card, TYPE_CREATURE) )
		return "must target a creature";
	target_t prev_9 = eff->targets[9];
	eff->targets[9].player = targeting_player;
	eff->targets[9].card = targeting_card;
	set_special_flags2(player, card, SF2_SPELLSKITE);
	int rvalue = call_card_function(player, card, EVENT_CAN_CAST);
	eff->targets[9] = prev_9;
	remove_special_flags2(player, card, SF2_SPELLSKITE);
	return rvalue ? NULL :"cannot target this creature";
}

int card_muck_drubb(int player, int card, event_t event){
	/*CARD_ID_MUCK_DRUBB	8811
	Muck Drubb	|3|B|B
	Creature - Beast 3/3
	Flash (You may cast this spell any time you could cast an instant.)
	When ~ enters the battlefield, change the target of target spell that targets only a single creature to ~.
	Madness |2|B (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)*/

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
	td_spell.extra = target_predicate_extra(has_only_1_target_and_targets_a_creature_and_can_legally_change_target_to_me);
	td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td_spell, 0) ){
			instance->info_slot = 1;
			return 99;
		}
		else{
			instance->info_slot = 0;
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card)  && current_turn == player){
		ai_modifier -= 10;
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		if( instance->info_slot == 1 ){
			instance->targets[0].player = card_on_stack_controller;
			instance->targets[0].card = card_on_stack;
			instance->number_of_targets = 1;
			if( counterspell_validate(player, card, &td_spell, 0) ){
				card_instance_t *spell = get_card_instance( instance->targets[0].player, instance->targets[0].card );
				spell->targets[0].player = player;
				spell->targets[0].card = card;
			}
		}
	}
	return madness(player, card, event, MANACOST_XB(2,1));
}

static const char* has_only_1_target_and_can_legally_change_target_to_attached(int who_chooses, int spell_player, int spell_card, int targeting_player, int targeting_card)
{
	card_instance_t* spell = get_card_instance(spell_player, spell_card);
	if( spell->number_of_targets == 0 || spell->number_of_targets > 1){
		return "must have only 1 target";
	}
	card_instance_t* targeting = get_card_instance(targeting_player, targeting_card);
	int attached_player = targeting->damage_target_player, attached_card = targeting->damage_target_card;
	if( attached_player < 0 || attached_card < 0 ){
		return "targeting card must be attached";
	}
	target_t prev_9 = spell->targets[9];
	spell->targets[9].player = attached_player;
	spell->targets[9].card = attached_card;
	set_special_flags2(spell_player, spell_card, SF2_SPELLSKITE);
	int rvalue = call_card_function(spell_player, spell_card, EVENT_CAN_CAST);
	spell->targets[9] = prev_9;
	remove_special_flags2(spell_player, spell_card, SF2_SPELLSKITE);
	return rvalue ? NULL :"cannot target this creature";
}

int card_captured_by_the_consulate(int player, int card, event_t event){
	/*CARD_ID_CAPTURED_BY_THE_CONSULATE	16310
	Captured by the Consulate	|3|W
	Enchantment - Aura
	Enchant creature you don't control
	Enchanted creature can't attack.
	Whenever an opponent casts a spell, if it has a single target, change the target to enchanted creature if able.*/

	card_instance_t* instance;

	if( (instance = in_play(player, card)) && instance->damage_target_player != -1 ){

		cannot_attack(instance->damage_target_player, instance->damage_target_card, event);

		if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller &&
			!is_humiliated(player, card, AL_TRIG) && trigger_cause_controller != player &&
			!is_what(trigger_cause_controller, trigger_cause, TYPE_LAND) &&
			! is_token(trigger_cause_controller, trigger_cause) && ! check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST) ){

			if(event == EVENT_TRIGGER){
				target_definition_t td_spell;
				counterspell_target_definition(player, card, &td_spell, TYPE_ANY);
				td_spell.illegal_abilities = 0;
				td_spell.extra = target_predicate_extra(has_only_1_target_and_can_legally_change_target_to_attached);
				td_spell.special = TARGET_SPECIAL_EXTRA_FUNCTION;
				instance->targets[0].player = trigger_cause_controller;
				instance->targets[0].card = trigger_cause;
				instance->number_of_targets = 1;
				if( valid_target(&td_spell) )
					event_result |= RESOLVE_TRIGGER_MANDATORY;
				else{
					event_result = RESOLVE_TRIGGER_0;
				}
				instance->targets[0].player = instance->targets[0].card = -1;
				instance->number_of_targets = 0;
			}

			if( event == EVENT_RESOLVE_TRIGGER ){
					card_instance_t *spell = get_card_instance(trigger_cause_controller, trigger_cause);
					spell->targets[0].player = instance->damage_target_player;
					spell->targets[0].card = instance->damage_target_card;
			}

			if( event == EVENT_END_TRIGGER ){
					instance->targets[0].player = instance->targets[0].card = -1;
					instance->number_of_targets = 0;
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = 1-player;

	return disabling_targeted_aura(player, card, event, &td, "Select target creature you don't control.", 0);
}

/*CARD_ID_BOLT_BEND	19822
Bolt Bend	|3|R
Instant
This spell costs |3 less to cast if you control a creature with power 4 or greater.
Change the target of target spell or ability with a single target.*/

/*CARD_ID_SIDESWIPE	7377
Sideswipe	|1|R
Instant
You may change any targets of target Arcane spell.*/

//redirecting abilities

/*CARD_ID_REROUTE	7935
Reroute	|1|R
Instant
Change the target of target activated ability with a single target. (Mana abilities can't be targeted.)
Draw a card.*/

/*CARD_ID_GRIP_OF_CHAOS	6538
Grip of Chaos	|4|R|R
Enchantment
Whenever a spell or ability is put onto the stack, if it has a single target, reselect its target at random. (Select from among all legal targets.)*/

/*CARD_ID_PSYCHIC_BATTLE	5074
Psychic Battle	|3|U|U
Enchantment
Whenever a player chooses one or more targets, each player reveals the top card of their library. The player who reveals the card with the highest converted mana cost may change the target or targets. If two or more cards are tied for highest cost, the target or targets remain unchanged. Changing targets this way doesn't trigger abilities of permanents named ~.*/

//controlling a spell

//commandeer - coldsnap.c

int card_aethersnatch(int player, int card, event_t event){
	/*CARD_ID_AETHERSNATCH	15493
	Aethersnatch	|4|U|U
	Instant
	Gain control of target spell. You may choose new targets for it. (If that spell becomes a permanent, it enters the battlefield under your control.)*/

	card_instance_t *instance = get_card_instance(player, card);


	if(event == EVENT_CAN_CAST)
		return counterspell(player, card, event, NULL, -1);

	if(event == EVENT_CAST_SPELL && affect_me(player, card)){
		if( get_card_instance(card_on_stack_controller, card_on_stack)->number_of_targets == 1){
			instance->info_slot = 1;
			return deflect_one_target(player, card, event, NULL);
		}
		if( get_card_instance(card_on_stack_controller, card_on_stack)->number_of_targets > 1){
			instance->info_slot = 2;
			return deflect_multi_targets(player, card, event, NULL);
		}
		return counterspell(player, card, event, NULL, 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if (counterspell_validate(player, card, 0, 0)){
			if( instance->info_slot == 1)
					deflect_one_target(player, card, event, NULL);
			if( instance->info_slot == 2)
					deflect_multi_targets(player, card, event, NULL);
			int iid = -1;
			if( is_what(instance->targets[0].player, instance->targets[0].card, TYPE_PERMANENT) ){
				card_instance_t *spell = get_card_instance(instance->targets[0].player, instance->targets[0].card);
				iid = spell->internal_card_id;
			}
			if( iid >= 0 ){
				obliterate_card(instance->targets[0].player, instance->targets[0].card);
				int card_added = add_card_to_hand(player, iid);
				put_into_play(player, card_added);
				if( instance->targets[0].player != player ){
					if( instance->targets[0].player == AI ){
						add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
					}
					else{
						remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
					}
				}
			}
			kill_card(player, card, KILL_DESTROY);
		}
	}

	return 0;
}

// Spelljack

int card_spelljack(int player, int card, event_t event){
	/*CARD_ID_SPELLJACK	6008
	Spelljack	|3|U|U|U
	Instant
	Counter target spell. If that spell is countered this way, exile it instead of putting it into its owner's graveyard.
	 You may play it without paying its mana cost for as long as it remains exiled. (If it has X in its mana cost, X is 0.)*/

	if( event == EVENT_RESOLVE_SPELL ){
		int result = -1;
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			result = get_id(instance->targets[0].player, instance->targets[0].card);
			if( pre_counterspell(player, card, instance->targets[0].player, instance->targets[0].card) ){
				put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
				rfg_top_card_of_deck(instance->targets[0].player);
			}
			else{
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
			}
			if( result > -1 ){
				create_may_play_card_from_exile_effect(player, card, instance->targets[0].player, result, MPCFE_FOR_FREE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

