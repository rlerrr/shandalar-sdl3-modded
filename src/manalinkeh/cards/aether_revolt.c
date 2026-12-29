#include "manalink.h"

/*
Aether Herder	|3|G --> Aether Chaser 200f7c3
Creature - Elf Artificer Druid 3/3
When ~ enters the battlefield, you get |E|E (two energy counters).
Whenever ~ attacks, you may pay |E|E. If you do, create a 1/1 colorless Servo artifact creature token.

Aether Swooper	|1|U --> Aether Chaser
Creature - Vedalken Artificer 1/2
Flying
When ~ enters the battlefield, you get |E|E (two energy counters).
Whenever ~ attacks, you may pay |E|E. If you do, create a 1/1 colorless Servo artifact creature token.

Alley Strangler	|2|B	0x2009977
Creature - Aetherborn Rogue 2/3
Menace

Audacious Infiltrator	|1|W	0x200c28a
Creature - Dwarf Rogue 3/1
~ can't be blocked by artifact creatures.

Augmenting Automaton	|1	0x2007929
Artifact Creature - Construct 1/1
|1|B: ~ gets +1/+1 until end of turn.

Bastion Enforcer	|2|W	0x401000
Creature - Dwarf Soldier 3/2

Deft Dismissal	|3|W --> Fire at Will 2007f9b
Instant
~ deals 3 damage divided as you choose among one, two, or three target attacking or blocking creatures.

Disallow	|1|U|U -->Voidslime 200598a
Instant
Counter target spell, activated ability, or triggered ability. (Mana abilities can't be targeted.)

Druid of the Cowl	|1|G	=>m14.c:card_elvish_mystic 0x200abc9
Creature - Elf Druid 1/3
|T: Add |G to your mana pool.

Frontline Rebel	|2|R	=>m10.c:card_berserkers_of_blood_ridge 0x20025c8
Creature - Human Warrior 3/3
~ attacks each combat if able.

Ghirapur Osprey	|2|W	0x401000
Creature - Bird 2/2
Flying

Gifted Aetherborn	|B|B	=>zendikar.c:card_vampire_nighthawk	0x2001afb
Creature - Aetherborn Vampire 2/3
Deathtouch, lifelink

Lathnu Sailback	|4|R	0x401000
Creature - Lizard 5/4

Lifecraft Cavalry	|4|G -->Greenwheel Liberator 200f8c7
Creature - Elf Warrior 4/4
Trample
Revolt - ~ enters the battlefield with two +1/+1 counters on it if a permanent you controlled left the battlefield this turn.

Night Market Aeronaut	|3|B --> Narnam Renegade 200f953
Creature - Aetherborn Warrior 2/2
Flying
Revolt - ~ enters the battlefield with a +1/+1 counter on it if a permanent you controlled left the battlefield this turn.

Night Market Guard	|3	=>unlimited.c:card_two_headed_giant_of_foriys 0x200b263
Artifact Creature - Construct 3/1
~ can block an additional creature each combat.

Precise Strike	|R	=>m13.c:card_kindled_fury 0x20067b3
Instant
Target creature gets +1/+0 and gains first strike until end of turn.

Prizefighter Construct	|5	0x401000
Artifact Creature - Construct 6/2

Ravenous Intruder	|1|R	=>antiquities.c:card_atog2 0x200c2a8
Creature - Gremlin 1/2
Sacrifice an artifact: ~ gets +2/+2 until end of turn.

Scrapper Champion	|3|R	=>kaladesh.c:card_thriving_ibex 0x200f16f
Creature - Human Artificer 2/2
Double strike (This creature deals both first-strike and regular combat damage.)
When ~ enters the battlefield, you get |E|E (two energy counters).
Whenever ~ attacks, you may pay |E|E. If you do, put a +1/+1 counter on it.

Spire Patrol	|2|W|U	=>m15.c:card_frost_lynx 0x200c8c0
Creature - Human Soldier 3/2
Flying
When ~ enters the battlefield, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step.

Wind-Kin Raiders	|4|U|U -->Foundry Assembler 200f8a9
Creature - Human Artificer 4/3
Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
Flying

Winding Constrictor	|B|G --> Vanilla - added in counters.c under get_updated_counters_number, poison, add_experience & add_energy
Creature - Snake 2/3
If one or more counters would be placed on an artifact or creature you control, that many plus one of each of those kinds of counters are placed on that permanent instead.
If you would get one or more counters, you get that many plus one of each of those kinds of counters instead.

*/

// Functions
static void av_free_spell(int player, int card, int max_cmc){
	if( hand_count[player] < 1 )
		return;

	test_definition_t test;
	default_test_definition(&test, TYPE_LAND);
	test.type_flag = DOESNT_MATCH;
	test.cmc = max_cmc + 1;
	test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
	int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_VALUE, -1, &test);
	if( selected > -1 )
		play_card_in_hand_for_free(player, selected);
}

static const char* non_mana_source(int who_chooses, int player, int card, int source_player, int source_card){

	if( !(cards_data[get_card_instance(player, card)->internal_card_id].extra_ability & EA_MANA_SOURCE) )
		return NULL;

	return "must not be a mana source.";
}
static void modify_cost_for_improvise(int player, int card, event_t event){
		// Call during EVENT_MODIFY_COST or EVENT_MODIFY_COST_GLOBAL, whichever is appropriate
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allowed_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.illegal_abilities = 0;
	if( player == AI ){
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(non_mana_source);
	}
	card_ptr_t* c = cards_ptr[ get_id(player, card) ];
	int cless = get_updated_casting_cost(player, card, -1, event, -1);
	cless-=target_available(player, card, &td);
	if( cless < 0 ){
		cless = 0;
	}
	// card_instance_t *instance = get_card_instance(player, card);
	if( has_mana_multi(player, cless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white) ){
//		instance->eot_toughness = 1;//trying to pick a targeting array element that is unlikely to be overwritten by the calling card, since Inspiring Statuary exists
		null_casting_cost(player, card);
	}
/*	else{
		instance->eot_toughness = 0;
		COST_COLORLESS = cless;
		COST_BLACK = c->req.req_black;
		COST_BLUE = c->req.req_blue;
		COST_GREEN = c->req.req_green;
		COST_RED = c->req.req_red;
		COST_WHITE = c->req.req_white;
	} */
}

static int cast_spell_with_improvise(int player, int card, event_t event){
	if( check_special_flags3(player, card, SF3_IMPROVISE_PAID) )
		return 0;

	int x_spell = is_x_spell(player, card);
	if( x_spell ){
		set_special_flags2(player, card, SF2_X_SPELL);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allowed_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.illegal_abilities = 0;
	td.allow_cancel = 3;

	int cless = get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, -1);

	int choice = cless == 0 && !x_spell;

	if( !choice ){
		choice = do_dialog(player, player, card, -1, -1, " Use Improvise\n Play normally\n Cancel", 0);
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
	}

	int id = get_id(player, card);
	card_ptr_t* c = cards_ptr[ id ];
	card_instance_t *instance = get_card_instance(player, card);

	if( choice == 0 ){
		int max = MIN(cless, target_available(player, card, &td));
		int art_to_tap[15];
		int att = 0;
		while( ((att < max) || x_spell) && can_target(&td) ){
			if( new_pick_target(&td, "Select an artifact to tap for improvise.", 0, GS_LITERAL_PROMPT) ){
				art_to_tap[att] = instance->targets[0].card;
				att++;
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				instance->number_of_targets = 0;
			}
			else{
				break;
			}
		}

		if( (! x_spell || (att < cless)) && spell_fizzled != 1 ){
		charge_mana_multi(player, cless-att, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white);
			if (x_spell){
				charge_mana(player, COLOR_COLORLESS, -1);
				set_x_for_x_spells(player, card, event, x_value);
			}
		}

		if (x_spell && (att >= cless) && spell_fizzled != 1 ){
			int over = att - cless;
			charge_mana_multi(player, -1, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white);
			x_value += over;
			set_x_for_x_spells(player, card, event, x_value);
		}

		instance->number_of_targets = 0;
		int i;
		for(i=0; i<att; i++){
			state_untargettable(player, art_to_tap[i], 0);
			if( spell_fizzled != 1 ){
				tap_card(player, art_to_tap[i]);
			}
		}

		if( spell_fizzled != 1 ){
			set_special_flags3(player, card, SF3_IMPROVISE_PAID);
			return att;
		}
		return 0;
	}

	if( choice == 1 ){
		if(!x_spell){
			charge_mana_multi(player, cless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white);
		}
		else{
			if( cless != 0 ){
				charge_mana_multi(player, cless, c->req.req_black, c->req.req_blue, c->req.req_green, c->req.req_red, c->req.req_white);
				charge_mana(player, COLOR_COLORLESS, -1);
			}
			else{
				charge_spell_cost(get_card_data(player, card), player, card);
			}

			set_x_for_x_spells(player, card, event, x_value);
		}
		if( spell_fizzled != 1 ){
			return 1;
		}
	}
	else{
		return 0;
	}

	return 0;
}

static int improvise_impl(int player, int card, event_t event, int x_spell){

	if( event == EVENT_MODIFY_COST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_state = TARGET_STATE_TAPPED;
		td.illegal_abilities = 0;
		int printed = cards_ptr[get_id(player, card)]->req.req_colorless;
		if (printed == 40) printed = 0;
		int discount = MIN(MAX(0, printed +COST_COLORLESS ), target_available(player, card, &td));
		get_card_instance(player, card)->targets[18].player = discount;
		COST_COLORLESS -= discount;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if (!x_spell && !played_for_free(player, card) && !is_token(player, card)){
			card_instance_t *inst = get_card_instance(player, card);
			int remaining = MAX(0, inst->targets[18].player);
			if (!remaining)
				return 1;
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_ARTIFACT);
			td.allowed_controller = td.preferred_controller = player;
			td.illegal_state = TARGET_STATE_TAPPED;
			td.illegal_abilities = 0;
			int use = DIALOG(player, card, event, DLG_NO_STORAGE,
				"Use Improvise", can_target(&td), 1, "Play normally", 1, 1);
			if (!use){ spell_fizzled = 1; return 0; }
			int tapped = 0;
			int selected[151];
			if (use == 1){
				while (remaining > 0 && can_target(&td)){
					if (!new_pick_target(&td, "Select an artifact you control to tap.", 0, GS_LITERAL_PROMPT))
						break;
					selected[tapped++] = inst->targets[0].card;
					state_untargettable(player, inst->targets[0].card, 1);
					--remaining;
				}
			}
			inst->number_of_targets = 0;
			if (remaining > 0)
				charge_mana(player, COLOR_COLORLESS, remaining);
			for (int i = 0; i < tapped; ++i){
				state_untargettable(player, selected[i], 0);
				if (spell_fizzled != 1) tap_card(player, selected[i]);
			}
			return spell_fizzled == 1 ? 0 : (tapped ? 2 : 1);
		}if( x_spell )
			set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			card_instance_t *instance = get_card_instance( player, card);
			instance->info_slot = 0;
			int choice = DIALOG(player, card, event, DLG_NO_STORAGE,
								"Use Improvise", 5, 1,
								"Play normally", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			int cless = get_updated_casting_cost(player, card, -1, event, -1);

			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_ARTIFACT);
			td.allowed_controller = td.preferred_controller = player;
			td.illegal_state = TARGET_STATE_TAPPED;
			td.illegal_abilities = 0;
			int arts = target_available(player, card, &td);

			int amount = cless - arts;

			int art_to_tap[15];
			int att = 0;
			int xv = 0;
			if( choice == 1 ){
				while( (amount || x_spell) && can_target(&td) ){
						if( new_pick_target(&td, "Select an artifact you control to tap.", 0, GS_LITERAL_PROMPT) ){
							art_to_tap[att] = instance->targets[0].card;
							att++;
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							amount--;
							instance->number_of_targets = 0;
							if( ! amount )
								xv++;
						}
						else{
							break;
						}
				}
			}
			instance->number_of_targets = 0;
			if( amount )
				charge_mana(player, COLOR_COLORLESS, amount);
			if( x_spell ){
				charge_mana(player, COLOR_COLORLESS, -1);
				if( spell_fizzled != 1 )
					xv += x_value;
			}
			int i;
			for(i=0; i<att; i++){
				state_untargettable(player, art_to_tap[i], 0);
				if( spell_fizzled != 1 )
					tap_card(player, art_to_tap[i]);
			}
			if( x_spell ){
				set_x_for_x_spells(player, card, event, xv);
			}
			if( spell_fizzled == 1 )
				return 0;
			if( att )
				return 2;
			return 1;
		}
	}

	return 0;
}

int improvise(int player, int card, event_t event)
{
#ifdef MANALINKEH_STATIC
  /* The SDL host charges the undiscounted portion before EVENT_CAST_SPELL.
     Retain its explicit artifact discount rather than the patched EXE's
     null-cost/payment lifecycle. */
  return improvise_impl(player, card, event, is_x_spell(player, card));
#else
  int result;
  if (event == EVENT_MODIFY_COST)
  {
    modify_cost_for_improvise(player, card, EVENT_MODIFY_COST);
    return 0;
  }
  if ((((event == EVENT_CAST_SPELL) && (card == affected_card)) &&
       (player == affected_card_controller)) &&
      ((result = played_for_free(player, card),
        result == 0 && (result = is_token(player, card), result == 0))))
  {
    result = check_special_flags3(player, card, 0x200000);
    if ((result == 0) &&
        (result = cast_spell_with_improvise_impl(player, card, EVENT_CAST_SPELL), result != 0))
    {
      return 0;
    }
    spell_fizzled = 1;
  }
  return 0;
#endif
}

static int revolt(int player){
	return get_trap_condition(player, TRAP_REVOLT);
}

static int eot_revolt(int player, int card, event_t event){
	if( trigger_condition == TRIGGER_EOT && current_turn == player ){
		if( revolt(player) && eot_trigger(player, card, event) ){
			return 1;
		}
	}
	return 0;
}

static void make_thopter(int player, int card, int amount){
	token_generation_t token;
	default_token_definition(player, card, CARD_ID_THOPTER, &token);
	token.pow = token.tou = 1;
	token.key_plus = KEYWORD_FLYING;
	token.qty = amount;
	generate_token(&token);
}

// Cards

int card_aegis_automaton(int player, int card, event_t event){
	/*
	Aegis Automaton	|2	200f7b4
	Artifact Creature - Construct 0/3
	|4|W: Return another target creature you control to its owner's hand.
	*/

	if( ! IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;
	td.special = TARGET_SPECIAL_NOT_ME;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
		bounce_permanent(instance->targets[0].player, instance->targets[0].card);

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XW(4, 1), 0,
									&td, "Select another target creature you control.");
}

static const char *is_creature_or_vehicle(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{

  if (is_what(player, card, TYPE_CREATURE) || has_subtype(player, card, SUBTYPE_VEHICLE))
    return NULL;

  return "must be a creature or vehicle.";
}

int card_aerial_modification(int player, int card, event_t event){
	/*
	Aerial Modification	|4|W	200f7b9
	Enchantment - Aura
	Enchant creature or Vehicle
	As long as enchanted permanent is a Vehicle, it's a creature in addition to its other types.
	Enchanted creature gets +2/+2 and has flying.
	*/
	card_instance_t *instance = get_card_instance( player, card);

	if( IS_AURA_EVENT(player, card, event) && !is_humiliated(player, card, AL_STATIC) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(is_creature_or_vehicle);

		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(instance->damage_target_player, instance->damage_target_card) && in_play(player, card))
			event_result += 2;
		if( event == EVENT_ABILITIES && affect_me(instance->damage_target_player, instance->damage_target_card))
			event_result |= KEYWORD_FLYING;
		if( instance->damage_target_card < 0 || !has_subtype(instance->damage_target_player, instance->damage_target_card, SUBTYPE_VEHICLE) ){
			return targeted_aura_custom_prompt(player, card, event, &td, "Select target creature or Vehicle.");
		}
		return generic_animating_aura_custom_prompt(player, card, event, &td, "Select target creature or Vehicle.", 0, 0, 0, 0);
	}

	return 0;
}



int card_aeronaut_admiral(int player, int card, event_t event){
	/*
	Aeronaut Admiral	|3|W	200f7be
	Creature - Human Pilot 3/1
	Flying
	Vehicles you control have flying.
	*/
	return boost_creature_type(player, card, event, SUBTYPE_VEHICLE, 0, 0, KEYWORD_FLYING, BCT_CONTROLLER_ONLY);
}

int card_aether_chaser(int player, int card, event_t event){
	/*
	Aether Chaser	|1|R	200f7c3
	Creature - Human Artificer 2/1
	First strike
	When ~ enters the battlefield, you get |E|E (two energy counters).
	Whenever ~ attacks, you may pay |E|E. If you do, create a 1/1 colorless Servo artifact creature token.
	*/
	// Used externally
	etb_energy(player, card, event, 2);
	attack_trigger_with_energy(player, card, event, 2);
	if ( event == EVENT_DAT_ABILITY )
	{
	    remove_energy(player, 2);
		make_servo(player, card, 1);
	}
	return 0;
}

int card_aether_inspector(int player, int card, event_t event){
	/*
	Aether Inspector	|3|W --> Aether Chaser
	Creature - Dwarf Artificer 2/3
	Vigilance
	When ~ enters the battlefield, you get |E|E (two energy counters).
	Whenever ~ attacks, you may pay |E|E. If you do, create a 1/1 colorless Servo artifact creature token.
	*/
	vigilance(player, card, event);
	return card_aether_chaser(player, card, event);
}

int card_aether_poisoner(int player, int card, event_t event){
	/*
	Aether Poisoner	|1|B	200f7c8
	Creature - Human Artificer 1/1
	Deathtouch (Any amount of damage this deals to a creature is enough to destroy it.)
	When ~ enters the battlefield, you get |E|E (two energy counters).
	Whenever ~ attacks, you may pay |E|E. If you do, create a 1/1 colorless Servo artifact creature token.
	*/
	deathtouch(player, card, event);
	return card_aether_chaser(player, card, event);
}

int card_aethergeode_miner(int player, int card, event_t event){
	/*
	Aethergeode Miner	|1|W	200f7cd
	Creature - Dwarf Scout 3/1
	Whenever ~ attacks, you get |E|E (two energy counters).
	Pay |E|E: Exile ~, then return it to the battlefield under its owner's control.
	*/
	
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_DAT_ABILITY ){
		add_energy(player, 2);
	}

	if( ! IS_GAA_EVENT(event))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION )
		blink_effect(instance->parent_controller, instance->parent_card, NULL);

	return generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 2), NULL, NULL);
}

int card_aethersphere_harvester(int player, int card, event_t event){
	/*
	Aethersphere Harvester	|3	200f7d2
	Artifact - Vehicle 3/5
	Flying
	When ~ enters the battlefield, you get |E|E (two energy counters).
	Pay |E: ~ gains lifelink until end of turn.
	Crew 1 (Tap any number of creatures you control with total power 1 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	etb_energy(player, card, event, 2);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_LIFELINK = 1,
		CHOICE_CREW
	};

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 1), NULL, NULL) )
			return 1;
		return vehicle(player, card, event, 1);
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int abils[3] = {	0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0,
							GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 1), NULL, NULL),
							vehicle(player, card, EVENT_CAN_ACTIVATE, 1)
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Lifelink", abils[1], current_phase == PHASE_AFTER_BLOCKING ? 10 : 1,
							"Crew", abils[2], 5);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_LIFELINK ){
			return generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 1), NULL, NULL);
		}

		if( choice == CHOICE_CREW ){
			return vehicle(player, card, event, 1);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_LIFELINK ){
			return generic_shade(player, card, event, 0, MANACOST0, 0, 0, 0, SP_KEYWORD_LIFELINK);
		}

		if( instance->info_slot == CHOICE_CREW ){
			return vehicle(player, card, event, 1);
		}
	}

	return 0;
}

int card_aetherstream_leopard(int player, int card, event_t event){
	/*
	Aetherstream Leopard	|2|G	200f7d7
	Creature - Cat 2/3
	Trample
	When ~ enters the battlefield, you get |E (an energy counter).
	Whenever ~ attacks, you may pay |E. If you do, it gets +2/+0 until end of turn.
	*/
	etb_energy(player, card, event, 1);
	attack_trigger_with_energy(player, card, event, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		remove_energy(player, 1);
		pump_until_eot(player, card, player, card, 2, 0);
	}
	return 0;
}

int card_aethertide_whale(int player, int card, event_t event){
	/*
	Aethertide Whale	|4|U|U	200f7dc
	Creature - Whale 6/4
	Flying
	When ~ enters the battlefield, you get |E|E|E|E|E|E (six energy counters).
	Pay |E|E|E|E: Return ~ to its owner's hand.
	*/
	etb_energy(player, card, event, 6);

	if( ! IS_GAA_EVENT(event))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION )
		bounce_permanent(instance->parent_controller, instance->parent_card);

	return generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 4), NULL, NULL);
}

int card_aetherwind_basker(int player, int card, event_t event){
	/*
	Aetherwind Basker	|4|G|G|G	200f7e1
	Creature - Lizard 7/7
	Trample
	Whenever ~ enters the battlefield or attacks, you get |E (an energy counter) for each creature you control.
	Pay |E: ~ gets +1/+1 until end of turn.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( (event == EVENT_ETB_ABILITY || event == EVENT_DAT_ABILITY )  ){
		add_energy(player, count_subtype(player, TYPE_CREATURE, -1));
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_until_eot_merge_previous(player, card, get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card, 1, 1);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 1), NULL, NULL);
}

int card_aid_from_the_cowl(int player, int card, event_t event){
	/*
	Aid from the Cowl	|3|G|G	200f7e6
	Enchantment
	Revolt - At the beginning of your end step, if a permanent you controlled left the battlefield this turn,
		reveal the top card of your library. If it's a permanent card, you may put it onto the battlefield.
		Otherwise, you may put it on the bottom of your library.
	*/

	if( eot_revolt(player, card, event) ){
		int iid = deck_ptr[player][0];
		if( iid > -1 ){
			int abils[4] = {0, is_what(-1, iid, TYPE_PERMANENT), 1, 1};
			int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_OMIT_ILLEGAL,
								DLG_SMALLCARD_ID(iid),
								"Put this permanent into play", abils[1], 10,
								"Put this card on bottom", abils[2], internal_rand(5),
								"Do nothing", abils[3], 1);
			if( choice == 1 )
				put_into_play_a_card_from_deck(player, player, 0);
			if( choice == 2 )
				put_top_card_of_deck_to_bottom(player);
		}
	}

	return global_enchantment(player, card, event);
}

int card_airdrop_aeronauts(int player, int card, event_t event){
	/*
	Airdrop Aeronauts	|3|W|W	200f7eb
	Creature - Dwarf Scout 4/3
	Flying
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, you gain 5 life.
	*/

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && revolt(player) )
		etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 5);
	}

	return 0;
}

int card_ajani_unyielding(int player, int card, event_t event){
	/*
	Ajani Unyielding	|4|G|W	200f7f0
	Planeswalker - Ajani (4)
	+2: Reveal the top three cards of your library. Put all nonland permanent cards revealed this way into your hand and the rest on the
		bottom of your library in any order.
	-2: Exile target creature. Its controller gains life equal to its power.
	-9: Put five +1/+1 counters on each creature you control and five loyalty counters on each other planeswalker you control.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_EXILE,
		CHOICE_ULTIMATE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Reveal top 3", 					1, 					5, 		+2,
							"Exile a creature", 						can_target(&td), 	10, 	-2,
							"Counters for all", 				1, 					20, 	-9);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_EXILE ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_REVEAL ){
			int qty = MIN(3, count_deck(player));
			if( qty ){
				APNAP(p, {show_deck(p, deck_ptr[player], qty, "Cards revealed by Ajani Unyielding", 0, str_Done );};);
				int i;
				int remaining = qty;
				for(i=0; i<qty; i++){
					if( is_what(-1, deck_ptr[player][i], TYPE_PERMANENT) && ! is_what (-1, deck_ptr[player][i], TYPE_LAND) ){
						add_card_to_hand(player, deck_ptr[player][i]);
						remove_card_from_deck(player, i);
						remaining--;
					}
				}
				if( remaining )
					put_top_x_on_bottom(player, player, remaining);
			}
		}

		if( choice == CHOICE_EXILE && valid_target(&td) ){
			gain_life(instance->targets[0].player, get_power(instance->targets[0].player, instance->targets[0].card));
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}

		if( choice == CHOICE_ULTIMATE ){
			int c = active_cards_count[player]-1;
			while( c > -1 ){
					if( in_play(player, c) ){
						if( is_what(player, c, TYPE_CREATURE) )
							add_counters(player, card, player, c, COUNTER_P1_P1, 5);
						if( is_planeswalker(player, c) && !(player == instance->parent_controller && c == instance->parent_card) )
							add_counters(player, card, player, c, COUNTER_LOYALTY, 5);
					}
					c--;
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_ajanis_aid(int player, int card, event_t event){
	/*
	Ajani's Aid	|2|G|W	200f7f5
	Enchantment
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Ajani, Valiant Protector, reveal it, and put it
		into your hand. If you search your library this way, shuffle it.
	Sacrifice ~: Prevent all combat damage a creature of your choice would deal this turn.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card named Ajani, Valiant Protector.");
		test.id = CARD_ID_AJANI_VALIANT_PROTECTOR;

		int result = -1;
		if( new_special_count_grave(player, &test) )
			result = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
		if( result < 0 )
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
	}

	if( ! IS_GAA_EVENT(event) )
		return global_enchantment(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			negate_combat_damage_this_turn(player, card, instance->targets[0].player, instance->targets[0].card, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME | GAA_LITERAL_PROMPT, MANACOST0,
									0, &td, "Select a creature.");
}

int card_ajanis_comrade(int player, int card, event_t event){
	/*
	Ajani's Comrade	|1|G	200f7fa
	Creature - Elf Soldier 2/2
	Trample
	At the beginning of combat on your turn, if you control an Ajani planeswalker, put a +1/+1 counter on ~.
	*/
	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && !is_humiliated(player, card, AL_TRIG) && current_turn == player){
		int c = active_cards_count[player]-1;
		while( c > -1 ){
				if( in_play(player, c) ){
					if( is_planeswalker(player, c) && has_subtype(player, c, SUBTYPE_AJANI) ){
						add_counters(player, card, player, card, COUNTER_P1_P1, 1);
						break;
					}
				}
				c--;
		}
	}

	return 0;
}

int card_ajani_valiant_protector(int player, int card, event_t event){
	/*
	Ajani, Valiant Protector	|4|G|W	200f7ff
	Planeswalker - Ajani (4)
	+2: Put two +1/+1 counters on up to one target creature.
	+1: Reveal cards from the top of your library until you reveal a creature card. Put that card into your hand and the rest on the bottom of
		your library in a random order.
	-11: Put X +1/+1 counters on target creature, where X is your life total. That creature gains trample until end of turn.
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_COUNTERS = 1,
		CHOICE_REVEAL,
		CHOICE_MEGAPUMP,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Add 2 +1/+1 counter", 				1, 	10, 			+2,
							"Reveal until you get a creature", 	1,					5, 				+1,
							"Megapump a creature", 				can_target(&td), 	life[player]*2, -11);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_COUNTERS ){
			td.allow_cancel = 2; //"Done" button
			new_pick_target(&td, "TARGET_CREATURE", 0, 0);
		}

		if( choice == CHOICE_MEGAPUMP ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_COUNTERS ){
			if( instance->targets[0].player > -1 && valid_target(&td) )
				add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, 2);
		}

		if( choice == CHOICE_MEGAPUMP && valid_target(&td) ){
			add_counters(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1, life[player]);
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_TRAMPLE, 0);
		}

		if( choice == CHOICE_REVEAL ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_ADD_TEST_TO_HAND | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
		}

	}

	return planeswalker(player, card, event, 4);
}

int card_alley_evasion(int player, int card, event_t event){
	/*
	Alley Evasion	|W	200f804
	Instant
	Choose one -
	* Target creature you control gets +1/+2 until end of turn.
	* Return target creature you control to its owner's hand.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_PUMP = 1,
		CHOICE_BOUNCE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(	(event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Pump creature", 1, current_phase == PHASE_AFTER_BLOCKING ? 10 : 1,
								"Bounce creature", 1, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_PUMP && valid_target(&td) )
			return vanilla_instant_pump(player, card, event, player, player, 1, 2, 0, 0);
		if( choice == CHOICE_BOUNCE && valid_target(&td) )
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_barals_expertise(int player, int card, event_t event){
	/*
	Baral's Expertise	|3|U|U	200f809
	Sorcery
	Return up to three target artifacts and/or creatures to their owners' hands.
	You may cast a card with converted mana cost 4 or less from your hand without paying its mana cost.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);
	td.preferred_controller = 1-player;
	td.allow_cancel = 2; //"Done" button

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		int validated = 0;
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				bounce_permanent(instance->targets[i].player, instance->targets[i].card);
				validated++;
			}
		}
		if( validated )
			av_free_spell(player, card, 4);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_OPTIONAL_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact or crearure.", 3, NULL);
}

int card_baral_chief_of_compliance(int player, int card, event_t event){
	/*
	Baral, Chief of Compliance	|1|U	200f80e
	Legendary Creature - Human Wizard 1/3
	Instant and sorcery spells you cast cost |1 less to cast.
	Whenever a spell or ability you control counters a spell, you may draw a card. If you do, discard a card.
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !is_humiliated(player, card, AL_STATIC)){
		if( is_what(affected_card_controller, affected_card, TYPE_SPELL) &&
			! is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
		{
			COST_COLORLESS--;
		}
	}

	if( event == EVENT_COUNTERSPELL && attacking_card_controller == player ){
		if( do_dialog(player, player, card, -1, -1, " Draw & discard\n Pass", count_deck(player) <= 10) == 0 ){
			draw_cards(player, 1);
			discard(player, 0, player);
		}
	}
	return 0;
}

int card_barricade_breaker(int player, int card, event_t event){
	/*
	Barricade Breaker	|7	200f813
	Artifact Creature - Juggernaut 7/5
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	~ attacks each combat if able.
	*/
	attack_if_able(player, card, event);
	return improvise(player, card, event);
}

int card_bastion_inventor(int player, int card, event_t event){
	/*
	Bastion Inventor	|5|U	200f818
	Creature - Vedalken Artificer 4/4
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Hexproof (This creature can't be the target of spells or abilities your opponents control.)
	*/
	hexproof(player, card, event);
	return improvise(player, card, event);
}

int card_battle_at_the_bridge(int player, int card, event_t event){
	/*
	Battle at the Bridge	|X|B	200f81d
	Sorcery
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Target creature gets -X/-X until end of turn. You gain X life.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return improvise(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_CAST ){
		improvise(player, card, event);
		return generic_spell(player, card, event, GS_X_SPELL | GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		improvise(player, card, event);
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			int val = instance->info_slot;
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -val, -val);
			gain_life(player, val);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_CREATURE", 1, NULL);
}

int card_call_for_unity(int player, int card, event_t event){
	/*
	Call for Unity	|3|W|W	200f822
	Enchantment
	Revolt - At the beginning of your end step, if a permanent you controlled left the battlefield this turn, put a unity counter on ~.
	Creatures you control get +1/+1 for each unity counter on ~.
	*/
	if( eot_revolt(player, card, event) ){
		add_counters(player, card, player, card, COUNTER_UNITY, 1);
	}

	int amount = count_counters(player, card, COUNTER_UNITY);

	if( in_play(player, card) ){
		boost_creature_type(player, card, event, -1, amount, amount, 0, BCT_CONTROLLER_ONLY);
	}

	return global_enchantment(player, card, event);
}

int card_caught_in_the_brights(int player, int card, event_t event){
	/*
	Caught in the Brights	|2|W	200f827
	Enchantment - Aura
	Enchant creature
	Enchanted creature can't attack or block.
	When a Vehicle you control attacks, exile enchanted creature.
	*/
	
	store_attackers(player, card, event, DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_TRACK, 1);
	if ( event == EVENT_DAT_ABILITY) 
	{
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		int exile = 0;
		for(--amt; amt >= 0; --amt){
			if (in_play(current_turn, attackers[amt]) && has_subtype(current_turn, attackers[amt], SUBTYPE_VEHICLE) ){
				exile = 1;
				break;
			}
		}
		if( exile )
			kill_card(instance->damage_target_player, instance->damage_target_card, KILL_EXILE);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return card_pacifism(player, card, event);
}

int card_chandras_revolution(int player, int card, event_t event){
	/*
	Chandra's Revolution	|3|R	200f82c
	Sorcery
	~ deals 4 damage to target creature. Tap target land. That land doesn't untap during its controller's next untap step.
	*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_LAND);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CAN_CAST && can_target(&td) )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td2, NULL, 1, NULL);

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			new_pick_target(&td2, "TARGET_LAND", 1, 1);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 4);
		}
		if( validate_target(player, card, &td2, 1) ){
			effect_frost_titan(player, card, instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_cogwork_assembler(int player, int card, event_t event){
	/*
	Cogwork Assembler	|3	200f831
	Artifact Creature - Assembly-Worker 2/3
	|7: Create a token that's a copy of target artifact. That token gains haste. Exile it at the beginning of the next end step.
	*/
	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			token_generation_t token;
			copy_token_definition(player, card, &token, instance->targets[0].player, instance->targets[0].card);
			token.legacy = 1;
			token.special_code_for_legacy = &haste_and_remove_eot;
			generate_token(&token);
		}
	}


	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(7), 0, &td, "TARGET_ARTIFACT");
}

int card_consulate_crackdown(int player, int card, event_t event){
	/*
	Consulate Crackdown	|3|W|W	200f836
	Enchantment
	When ~ enters the battlefield, exile all artifacts your opponents control until ~ leaves the battlefield.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int c = active_cards_count[1-player]-1;
		while( c > -1 ){
				if( in_play(1-player, c) && is_what(1-player, c, TYPE_ARTIFACT) ){
					exile_card_and_remember_it_on_exiledby(player, card, 1-player, c);
				}
				c--;
		}
	}

	leaves_play(player, card, event, 1, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		int leg = 0;
		int idx = 0;
		int* loc;
		while ((loc = exiledby_find_any(player, card, &leg, &idx)) != NULL){
				int owner = (*loc & 0x80000000) ? 1 : 0;
				int iid = *loc & ~0x80000000;
				*loc = -1;
				int card_added = add_card_to_hand(owner, iid);
				remove_card_from_rfg(owner, cards_data[iid].id);
				put_into_play(owner, card_added);
		}
	}

	return global_enchantment(player, card, event);
}

int card_consulate_dreadnought(int player, int card, event_t event){
	/*
	Consulate Dreadnought	|1	200f83b
	Artifact - Vehicle 7/11
	Crew 6 (Tap any number of creatures you control with total power 6 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	return vehicle(player, card, event, 6);
}

int card_consulate_turret(int player, int card, event_t event){
	/* Consulate Turret	|3
	 * Artifact
	 * |T: You get |E.
	 * |T, Pay |E|E|E: ~ deals 2 damage to target player or planeswalker. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TARGET_TYPE_PLANESWALKER );
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	enum{
		CHOICE_GET_E = 1,
		CHOICE_PING
	} choice;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), &td1, "TARGET_PLAYER_OR_PLANESWALKER");

	}

	if( event == EVENT_ACTIVATE ){
			get_card_instance(player, card)->info_slot = 0;
			int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), &td1, "TARGET_PLAYER_OR_PLANESWALKER");
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Add energy", 	ab1, 	1,
								"Deal 2 damage to a player or planeswalker", 	ab2, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( get_card_instance(player, card)->info_slot == CHOICE_GET_E ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			}
			if( get_card_instance(player, card)->info_slot == CHOICE_PING ){
				return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), &td1, "TARGET_PLAYER_OR_PLANESWALKER");
			}
	}
	if( event == EVENT_RESOLVE_ACTIVATION){
			if( get_card_instance(player, card)->info_slot == CHOICE_GET_E ){
				add_energy(player, 1);
			}
			if( get_card_instance(player, card)->info_slot == CHOICE_PING && valid_target(&td1) ){
				damage_target0(player, card, 2);
			}
	}
return 0;
}

int card_countless_gears_renegade(int player, int card, event_t event){
	/*
	Countless Gears Renegade	|1|W
	Creature - Dwarf Artificer 2/2
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, create a 1/1 colorless Servo artifact creature token.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( revolt(player) ){
			make_servo(player, card, 1);
		}
	}

	return 0;
}

int card_crackdown_construct(int player, int card, event_t event){
	/*
	Crackdown Construct	|4
	Artifact Creature - Construct 2/2
	Whenever you activate an ability of an artifact or creature that isn't a mana ability, ~ gets +1/+1 until end of turn.
	*/
	if( (event == EVENT_PLAY_ABILITY || event == EVENT_TAPPED_TO_PLAY_ABILITY) &&
		affected_card_controller == player &&
		is_what(affected_card_controller, affected_card, TYPE_ARTIFACT | TYPE_CREATURE) &&
		(!(cards_data[get_card_instance(affected_card_controller, affected_card)->internal_card_id].extra_ability & EA_MANA_SOURCE) ||
			(tapped_for_mana_color < 0))
		){
		if( in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
				pump_until_eot_merge_previous(player, card, player, card, 1, 1);
		}
	}

	return 0;
}

int card_cruel_finality(int player, int card, event_t event){
	/*
	Cruel Finality	|2|B
	Instant
	Target creature gets -2/-2 until end of turn. Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
	*/

	if(! IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -2, -2);
			scry(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -2, -2, 0, 0);
}

int card_daredevil_dragster(int player, int card, event_t event){
	/*
	Daredevil Dragster	|3
	Artifact - Vehicle 4/4
	At end of combat, if ~ attacked or blocked this combat, put a velocity counter on it. Then if it has two or more velocity counters on it, sacrifice it and draw two cards.
	Crew 2 (Tap any number of creatures you control with total power 2 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	if (event == EVENT_DECLARE_ATTACKERS ){
	  card_instance_t* inst = get_card_instance(player, card);
	  inst->info_slot = (inst->state & STATE_ATTACKING) ? CARD_ID_DAREDEVIL_DRAGSTER : 0;
	}
	if (event == EVENT_DECLARE_BLOCKERS && blocking(player, card, event)){
		get_card_instance(player, card)->info_slot = CARD_ID_DAREDEVIL_DRAGSTER;
	}
	if (event == EVENT_CLEANUP){
		get_card_instance(player, card)->info_slot = 0;
	}
	if (trigger_condition == TRIGGER_END_COMBAT && affect_me(player, card) && reason_for_trigger_controller == player && get_card_instance(player, card)->info_slot == CARD_ID_DAREDEVIL_DRAGSTER && !is_humiliated(player, card, AL_TRIG)){
		if (event == EVENT_TRIGGER)
		event_result |= RESOLVE_TRIGGER_MANDATORY;
		if (event == EVENT_RESOLVE_TRIGGER){
			add_counter(player, card, player, card, COUNTER_VELOCITY);
			if (count_counters(player, card, COUNTER_VELOCITY) >= 2){
				kill_card(player, card, KILL_SACRIFICE);
				draw_cards(player, 2);
			}
		}
	}

	return vehicle(player, card, event, 2);

}

int card_daring_demolition(int player, int card, event_t event){
	/*
	Daring Demolition	|2|B|B
	Sorcery
	Destroy target creature or Vehicle.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(is_creature_or_vehicle);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or vehicle.", 1, NULL);
}

int card_dark_intimations(int player, int card, event_t event){
	/*
	Dark Intimations	|2|U|B|R --> needs GY effect added in rules_engine.c
	Sorcery
	Each opponent sacrifices a creature or planeswalker, then discards a card. You return a creature or planeswalker card from your graveyard to your hand, then draw a card.
	When you cast a Bolas planeswalker spell, exile ~ from your graveyard. That planeswalker enters the battlefield with an additional loyalty counter on it.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER, "Select a creature or planeswalker.");

	if( event == EVENT_RESOLVE_SPELL ){
		new_sacrifice(player, card, 1-player, SAC_CAUSED|SAC_NO_CANCEL, &test);
		discard(1-player, 0, player);
		if( count_graveyard_by_type(player, TYPE_CREATURE | SUBTYPE_PLANESWALKER) > 0 ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &test);
		}
		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_dawnfeather_eagle(int player, int card, event_t event){
	/*
	Dawnfeather Eagle	|4|W
	Creature - Bird 3/3
	Flying
	When ~ enters the battlefield, creatures you control get +1/+1 and gain vigilance until end of turn.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		pump_subtype_until_eot(player, card, player, -1, 1, 1, 0, SP_KEYWORD_VIGILANCE);
	}

	return 0;

}

int card_deadeye_harpooner(int player, int card, event_t event){
	/*
	Deadeye Harpooner	|2|W
	Creature - Dwarf Warrior 2/2
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, destroy target tapped creature an opponent controls.
	*/
	card_instance_t *instance = get_card_instance( player, card);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_TAPPED;
	td.allowed_controller = td.preferred_controller = 1-player;

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( can_target(&td) && new_pick_target(&td, "Select target tapped creature an opponent controls.", 0, GS_LITERAL_PROMPT) && revolt(player) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}
	instance->number_of_targets = 0;

	return 0;

}

int card_decommission(int player, int card, event_t event){
	/*
	Decommission	|2|W
	Instant
	Destroy target artifact or enchantment.
	Revolt - If a permanent you controlled left the battlefield this turn, you gain 3 life.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			regenerate_or_graveyard_triggers();
			if ( revolt(player) ){
				gain_life(player, 3);
			}
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
}

int card_defiant_salvager(int player, int card, event_t event){
	/*
	Defiant Salvager	|2|B
	Creature - Aetherborn Artificer 2/2
	Sacrifice an artifact or creature: Put a +1/+1 counter on ~. Activate this ability only any time you could cast a sorcery.
	*/
	if( event == EVENT_CAN_ACTIVATE && !can_sorcery_be_played(player, event) ){
		return 0;
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
	card_instance_t *instance = get_card_instance(player, card);
	add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
	return 0;
	}

	return generic_husk(player, card, event, TYPE_CREATURE | TYPE_ARTIFACT, 1, 1, 0, 0);

}

int card_destructive_tampering(int player, int card, event_t event){
	/*
	Destructive Tampering	|2|R --> needs AI conditions for choices -drool66
	Sorcery
	Choose one -
	* Destroy target artifact.
	* Creatures without flying can't block this turn.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_DESTROY = 1,
		CHOICE_DISABLE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.preferred_controller = 1-player;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);
	this_test.keyword = KEYWORD_FLYING;
	this_test.keyword_flag = DOESNT_MATCH;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(	(event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Destroy target artifact", can_target(&td), 5,
								"Creatures without flying can't block this turn", 1, current_phase == PHASE_MAIN1 ? 6 : 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_DESTROY ){
				return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
			}
			if( choice == CHOICE_DISABLE ){
				return basic_spell(player, card, event);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DESTROY && valid_target(&td) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		if( choice == CHOICE_DISABLE )
			creatures_cannot_block(player, card, &this_test, 1);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dispersal_technician(int player, int card, event_t event){
	/*
	Dispersal Technician	|4|U
	Creature - Vedalken Artificer 3/2
	When ~ enters the battlefield, you may return target artifact to its owner's hand.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_ARTIFACT", 0, 0) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_efficient_construction(int player, int card, event_t event){
	/*
	Efficient Construction	|3|U
	Enchantment
	Whenever you cast an artifact spell, create a 1/1 colorless Thopter artifact creature token with flying.
	*/
	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ARTIFACT, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){ 
		make_thopter(player, card, 1);
	}

	return global_enchantment(player, card, event);
}

int card_embraal_gear_smasher(int player, int card, event_t event){
	/*
	Embraal Gear-Smasher	|2|R
	Creature - Human Warrior 2/3
	|T, Sacrifice an artifact: ~ deals 2 damage to each opponent.
	*/
	if( ! IS_GAA_EVENT(event) ){
			return 0;
		}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		damage_player(1-player, 2, player, card);
	}
	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, TYPE_ARTIFACT, NULL, 0);
}

int card_enraged_giant(int player, int card, event_t event){
	/*
	Enraged Giant	|5|R
	Creature - Giant 4/4
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Trample, haste
	*/
	haste(player, card, event);
	return improvise(player, card, event);
}

int can_lose_the_game(int player);
int card_exquisite_archangel(int player, int card, event_t event){
	/*
	Exquisite Archangel	|5|W|W
	Creature - Angel 5/5
	Flying
	If you would lose the game, instead exile ~ and your life total becomes equal to your starting life total.
	*/
	card_instance_t* instance = get_card_instance(player, card);
	cannot_lose_the_game(player, card, event, player);
	int sl = (get_starting_life_total(player));
	if (instance->targets[5].player > 0 && can_lose_the_game(player) && !is_humiliated(player, card, AL_STATIC)){	//replacement effects are a type of static effect
		int found = 0;
		CYCLE_ALL_CARDS(p, c,	{
									if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) ){
										card_instance_t *inst = get_card_instance(player, c);
										if( inst->internal_card_id == damage_card && inst->damage_target_player == player){
											found = 1;

										}
									}
								}
		);
		if(! found){
			instance->targets[5].player = 0;
			set_life_total(player, sl);
			kill_card(player, card, KILL_EXILE);
		}
	}
	if ( instance->targets[5].card > 0 && can_lose_the_game(player) && !is_humiliated(player, card, AL_STATIC)){
		instance->targets[5].card = 0;
		set_life_total(player, sl);
		kill_card(player, card, KILL_EXILE);
		}
	if (trigger_condition == TRIGGER_REPLACE_CARD_DRAW
			&& deck_ptr[player][0] == -1
			&& reason_for_trigger_controller == player
			&& affect_me(player, card)
			&& !suppress_draw
			&& can_lose_the_game(player)
			&& !is_humiliated(player, card, AL_TRIG)
		   ){
		if (event == EVENT_TRIGGER){
			event_result = RESOLVE_TRIGGER_MANDATORY;
			suppress_draw = 1;
			set_life_total(player, sl);
			kill_card(player, card, KILL_EXILE);
		} else if (event == EVENT_RESOLVE_TRIGGER){
			suppress_draw = 1;
			set_life_total(player, sl);
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;

}

int card_fatal_push(int player, int card, event_t event){
	/*
	Fatal Push	|B	200f840
	Instant
	Destroy target creature if it has converted mana cost 2 or less.
	Revolt - Destroy that creature if it has converted mana cost 4 or less instead if a permanent you controlled left the battlefield this turn.
	*/
	if (!IS_GS_EVENT(player, card, event))
	return 0;

	if ( revolt (player) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.extra = 4;
		td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;

		if (event == EVENT_RESOLVE_SPELL)
		{
		  if (valid_target(&td))
			{
			  card_instance_t* inst = get_card_instance(player, card);
			  kill_card(inst->targets[0].player, inst->targets[0].card, KILL_DESTROY);
			}
		  kill_card(player, card, KILL_DESTROY);
		}
		return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature with CMC 4 or less.", 1, NULL);
	}
	else{
		 target_definition_t td;
		 default_target_definition(player, card, &td, TYPE_CREATURE);
		 td.extra = 2;
		 td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;

	  if (event == EVENT_RESOLVE_SPELL)
		{
		  if (valid_target(&td)){
			  card_instance_t* inst = get_card_instance(player, card);
			  kill_card(inst->targets[0].player, inst->targets[0].card, KILL_DESTROY);
			}
		  kill_card(player, card, KILL_DESTROY);
		}

		return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature with CMC 2 or less.", 1, NULL);
	}
}

int card_felidar_guardian(int player, int card, event_t event){
	/*
	Felidar Guardian	|3|W
	Creature - Cat Beast 1/4
	When ~ enters the battlefield, you may exile another target permanent you control, then return that card to the battlefield under its owner's control.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;

		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && new_pick_target(&td, "Select target permanent you control.", 0, GS_LITERAL_PROMPT) ){
			blink_effect(instance->targets[0].player, instance->targets[0].card, 0);
		}
		instance->number_of_targets = 0;
	}

	return 0;

}

int card_fen_hauler(int player, int card, event_t event){
	/*
	Fen Hauler	|6|B
	Creature - Insect 5/5
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	~ can't be blocked by artifact creatures.
	*/

	if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_BLOCK_LEGALITY && player == attacking_card_controller && card == attacking_card ){
			if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
				event_result = 1;
			}
		}
	}

	return improvise(player, card, event);

}

int card_filigree_crawler(int player, int card, event_t event){
	/*
	Filigree Crawler	|4
	Artifact Creature - Insect 2/2
	When ~ dies, create a 1/1 colorless Thopter artifact creature token with flying.
	*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		make_thopter(player, card, 1);
	}

	return 0;
}

int card_foundry_assembler(int player, int card, event_t event){
	/*
	Foundry Assembler	|5
	Artifact Creature - Assembly-Worker 3/3
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	*/
	return improvise(player, card, event);
}

int card_foundry_hornet(int player, int card, event_t event){
	/*
	Foundry Hornet	|3|B
	Creature - Insect 2/3
	Flying
	When ~ enters the battlefield, if you control a creature with a +1/+1 counter on it, creatures your opponents control get -1/-1 until end of turn.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( has_any_counters(player, COUNTER_P1_P1, TYPE_CREATURE) ){
			pump_subtype_until_eot(player, card, 1-player, -1, -1, -1, 0, 0);
		}
	}

	return 0;
}

int card_fourth_bridge_prowler(int player, int card, event_t event){
	/*
	Fourth Bridge Prowler	|B
	Creature - Human Rogue 1/1
	When ~ enters the battlefield, you may have target creature get -1/-1 until end of turn.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);

		card_instance_t *instance = get_card_instance( player, card );

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -1, -1);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_freejam_regent(int player, int card, event_t event){
	/*
	Freejam Regent	|4|R|R
	Creature - Dragon 4/4
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Flying
	|1|R: ~ gets +2/+0 until end of turn.
	*/
	if( ! IS_GAA_EVENT(event) ){
			return improvise(player, card, event);
		}

	return generic_shade_merge_pt(player, card, event, 0, MANACOST_XR(1,1), 2,0);

}

int card_glint_sleeve_siphoner(int player, int card, event_t event){
	/*
	Glint-Sleeve Siphoner	|1|B
	Creature - Human Rogue 2/1
	Menace
	Whenever ~ enters the battlefield or attacks, you get |E (an energy counter).
	At the beginning of your upkeep, you may pay |E|E. If you do, you draw a card and you lose 1 life.
	*/
	etb_energy(player, card, event, 1);

	menace(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
		add_energy(player, 1);
	}

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && (ENERGY_COUNTERS(player)  > 1) && !is_humiliated(player, card, AL_TRIG) ){
		remove_energy(player, 2);
		draw_a_card(player);
		lose_life(player, 1);;
	}

	return 0;
}

int card_gontis_aether_heart(int player, int card, event_t event){
	/*
	Gonti's Aether Heart	|6
	Legendary Artifact
	Whenever ~ or another artifact enters the battlefield under your control, you get |E|E (two energy counters).
	Pay |E|E|E|E|E|E|E|E, Exile ~: Take an extra turn after this one.
	*/
	check_legend_rule(player, card, event);
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ARTIFACT);
		int result = new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test);
		if( result ){
			add_energy(player, result * 2);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		time_walk_effect(player, card);
	}

	return generic_activated_ability(player, card, event, GAA_RFG_ME, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 8), NULL, NULL);
}

int card_gontis_machinations(int player, int card, event_t event){
	/*
	Gonti's Machinations	|B -->see functions.c int lose_life
	Enchantment
	Whenever you lose life for the first time each turn, you get |E. (You get an energy counter. Damage causes loss of life.)
	Pay |E|E, Sacrifice ~: Each opponent loses 3 life. You gain life equal to the life lost this way.
	*/
	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_CLEANUP ){
	instance->targets[1].player = 0;
	}

	if( IS_GAA_EVENT(event) )	{
		if( event == EVENT_RESOLVE_ACTIVATION ){
			int result = lose_life(1-player, 3);
			gain_life( player, result );
		}
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 2), NULL, NULL);
	}

	return global_enchantment(player, card, event);
}

int card_greenbelt_rampager(int player, int card, event_t event){
	/*
	Greenbelt Rampager	|G
	Creature - Elephant 3/4
	When ~ enters the battlefield, pay |E|E (two energy counters). If you can't, return ~ to its owner's hand and you get |E.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		if( ( ENERGY_COUNTERS(player) ) > 1 ){
			remove_energy(player, 2);
		}
		else{
			add_energy(player, 1);
			bounce_permanent(player, card);
		}

	}

	return 0;

}

int card_greenwheel_liberator(int player, int card, event_t event){
	/*
	Greenwheel Liberator	|1|G
	Creature - Elf Warrior 2/1
	Revolt - ~ enters the battlefield with two +1/+1 counters on it if a permanent you controlled left the battlefield this turn.
	*/
	if ( revolt( player ) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	}

	return 0;

}

int card_gremlin_infestation(int player, int card, event_t event){
	/*
	Gremlin Infestation	|3|R
	Enchantment - Aura
	Enchant artifact
	At the beginning of your end step, ~ deals 2 damage to enchanted artifact's controller.
	When enchanted artifact is put into a graveyard, create a 2/2 |Sred Gremlin creature token.
	*/

	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) && get_card_instance(player, card)->damage_target_player > -1 ){

		if( eot_trigger(player, card, event) && current_turn == player ){
			damage_player(get_card_instance(player, card)->damage_target_player, 2, player, card);
		}
	}

	if( attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_GREMLIN, &token);
		token.pow = token.tou = 2;
		token.color_forced = COLOR_TEST_RED;
		generate_token(&token);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.preferred_controller = 1-player;

	return targeted_aura(player, card, event, &td, "TARGET_ARTIFACT");

}

static const char* kiran_loyalty(int who_chooses, int player, int card, int source_player, int source_card){
	return count_counters(player, card, COUNTER_LOYALTY) > 0 ? NULL : "Requires a loyalty counter";
}

int card_heart_of_kiran(int player, int card, event_t event){
	/*
	Heart of Kiran	|2
	Legendary Artifact - Vehicle 4/4
	Flying, vigilance
	Crew 3 (Tap any number of creatures you control with total power 3 or more: This Vehicle becomes an artifact creature until end of turn.)
	You may remove a loyalty counter from a planeswalker you control rather than pay ~'s crew cost.
	*/

	check_legend_rule(player, card, event);

	vigilance(player, card, event);

	if ( !IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.allowed_controller = td.preferred_controller = player;
	td.illegal_abilities = 0;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(kiran_loyalty);

	enum{
		CHOICE_PW = 1,
		CHOICE_CREW
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_LITERAL_PROMPT | GAA_CAN_TARGET, MANACOST0, 0, &td, "Choose a planeswalker you control") ){
			return 1;
		}
		return vehicle(player, card, event, 3);
		}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_LITERAL_PROMPT | GAA_CAN_TARGET, MANACOST0, 0, &td, "Choose a planeswalker you control");
		int ab2 = vehicle(player, card, EVENT_CAN_ACTIVATE, 3);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Remove a loyalty counter from a Planeswalker you control", 	ab1, current_phase == PHASE_MAIN1 ? 10 : 0,
							"Crew normally", 		ab2, current_phase == PHASE_MAIN1 ? 10 : 0);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_PW ){
			generic_activated_ability(player, card, event, GAA_LITERAL_PROMPT | GAA_CAN_TARGET, MANACOST0, 0, &td, "Choose a planeswalker you control");
			if( !spell_fizzled && instance->number_of_targets == 1 ){
				remove_counters(player, card, player, instance->targets[0].card, COUNTER_LOYALTY, 1);
				instance->number_of_targets = 0;
			}
			else{
				spell_fizzled = 1;
			}
			return 0;
		}
		if( choice == CHOICE_CREW ){
			return vehicle(player, card, event, 3);
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION){
		if (instance->info_slot == CHOICE_PW ){
			turn_into_creature(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 1, 0, 0);
		}
		if( instance->info_slot == CHOICE_CREW ){
			return vehicle(player, card, event, 3);
		}
	}

	return 0;
}

int card_herald_of_anguish(int player, int card, event_t event){
	/*
	Herald of Anguish	|5|B|B
	Creature - Demon 5/5
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Flying
	At the beginning of your end step, each opponent discards a card.
	|1|B, Sacrifice an artifact: Target creature gets -2/-2 until end of turn.
	*/

	if( current_turn == player && eot_trigger(player, card, event) ){
		discard(1-player, 0, player);
	}

	if (!IS_GAA_EVENT(event)){
		return improvise(player, card, event);;
	}

	target_definition_t td_creature;
	default_target_definition(player, card, &td_creature, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td_creature)){
		pump_until_eot(player, card, get_card_instance( player, card)->targets[0].player, get_card_instance( player, card)->targets[0].card, -2, -2);
	}


	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET, MANACOST_XB(1,1), 0, &td_creature, "TARGET_CREATURE", TYPE_ARTIFACT, 0, 0);

}

int card_heroic_intervention(int player, int card, event_t event){
	/*
	Heroic Intervention	|1|G
	Instant
	Permanents you control gain hexproof and indestructible until end of turn.
	*/
	if(event == EVENT_RESOLVE_SPELL ){
		int c;
		for (c = 0; c < active_cards_count[player]; ++c){
			if (in_play(player, c) && is_what(player, c, TYPE_PERMANENT)){
				pump_ability_until_eot(player, card, player, c, 0, 0, 0, SP_KEYWORD_HEXPROOF|SP_KEYWORD_INDESTRUCTIBLE);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_hidden_herbalists(int player, int card, event_t event){
	/*
	Hidden Herbalists	|1|G
	Creature - Human Druid 2/2
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, add |G|G to your mana pool.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if(revolt(player)){
			produce_mana(player, COLOR_GREEN, 2);
		}
	}

	return 0;

}

int card_hidden_stockpile(int player, int card, event_t event){
	/*
	Hidden Stockpile	|W|B
	Enchantment
	Revolt - At the beginning of your end step, if a permanent you controlled left the battlefield this turn, create a 1/1 colorless Servo artifact creature token.
	|1, Sacrifice a creature: Scry 1.
	*/

	if (eot_revolt(player, card, event)){
		make_servo(player, card, 1);
	}

	if( IS_GAA_EVENT(event) ){
		if( event == EVENT_RESOLVE_ACTIVATION ){
			scry(player, 1);
		}
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE, MANACOST_X(1), 0, NULL, NULL);
	}

	return global_enchantment(player, card, event);
}

int card_highspire_infusion(int player, int card, event_t event){
	/*
	Highspire Infusion	|1|G
	Instant
	Target creature gets +3/+3 until end of turn. You get |E|E (two energy counters).
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 3, 3);
			add_energy(player, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_hinterland_drake(int player, int card, event_t event){
	/*
	Hinterland Drake	|2|U
	Creature - Drake 2/3
	Flying
	~ can't block artifact creatures.
	*/
if( event == EVENT_BLOCK_LEGALITY && affect_me(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		if( attacking_card_controller != -1 && is_what(attacking_card_controller, attacking_card, TYPE_CREATURE) && is_what(attacking_card_controller, attacking_card, TYPE_ARTIFACT) ){
			event_result = 1;
		}
	}

	return 0;

}

static int has_damaged_player(int player, int card){
	card_instance_t *instance = get_card_instance(player, card);
	if( instance->targets[1].player > 0 ){
		return instance->targets[1].player;
	}
	return 0;
}

int card_hope_of_ghirapur(int player, int card, event_t event){
	/*
	Hope of Ghirapur	|1
	Legendary Artifact Creature - Thopter 1/1
	Flying
	Sacrifice ~: Until your next turn, target player who was dealt combat damage by ~ this turn can't cast noncreature spells.*/

	check_legend_rule(player, card, event);

	check_damage(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS, player, card);

	if( event == EVENT_CLEANUP ){
		card_instance_t *instance = get_card_instance( player, card );
		instance->targets[1].player = instance->targets[1].card = 0;
	}

	if( event == EVENT_CAN_ACTIVATE && player == AI ){
		if( has_damaged_player(player, card) ){
			return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
		}
		else{
			return 0;//so AI doesn't sac for no reason
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION && has_damaged_player(player, card) ){
		int card_added = generate_reserved_token_by_id(player, CARD_ID_SPECIAL_EFFECT);
		card_instance_t *instance = get_card_instance(player, card_added);
		instance->targets[0].player = 1-player;
		instance->targets[0].card = SE_TYPE_CANT_BE_PLAYED | SE_END_AT_EOT;
		instance->targets[1].player = TYPE_SPELL;
		instance->targets[1].card = CARD_ID_HOPE_OF_GHIRAPUR;
		instance->targets[2].player = 1;
		put_into_play(player, card_added);
		create_card_name_legacy(player, card_added, CARD_ID_HOPE_OF_GHIRAPUR);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);

}

int card_hungry_flames(int player, int card, event_t event){
	/* Hungry Flames	|2|R
	 * Instant
	 * ~ deals 3 damage to target creature and 2 damage to target player or planeswalker. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST && can_target(&td1) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		instance->targets[1].player = instance->targets[0].player;
		instance->targets[1].card = instance->targets[0].card;
		if( spell_fizzled != 1 ){
			pick_target(&td1, "TARGET_PLAYER_OR_PLANESWALKER");
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 1) ){
			damage_creature(instance->targets[1].player, instance->targets[1].card, 3, player, card);
		}
		if( validate_target(player, card, &td1, 0) ){
			damage_target0(player, card, 2);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ice_over(int player, int card, event_t event){
	/*
	Ice Over	|1|U
	Enchantment - Aura
	Enchant artifact or creature
	Enchanted permanent doesn't untap during its controller's untap step.
	*/
	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 && !is_humiliated(player, card, AL_STATIC) ){
		card_instance_t* instance = get_card_instance(player, card);
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		does_not_untap(t_player, t_card, event);

	}

	if (event == EVENT_SHOULD_AI_PLAY)
	{
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->damage_target_player == HUMAN)
			ai_modifier += (get_cmc(instance->damage_target_player, instance->damage_target_card)*4);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);

	card_instance_t* instance = get_card_instance(player, card);

	if (event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( new_pick_target(&td, "Select target artifact or creature.", 0, 1 | GS_LITERAL_PROMPT) ){
			int mod = get_cmc(instance->targets[0].player, instance->targets[0].card)*8;
			ai_modifier += (is_tapped(instance->targets[0].player, instance->targets[0].card) ? mod : -mod);
		}
		return 0;
	}

	return disabling_targeted_aura(player, card, event, &td, "Select target artifact or creature.", 0);
}

int card_illusionists_strategem(int player, int card, event_t event){
	/*
	Illusionist's Stratagem	|3|U
	Instant
	Exile up to two target creatures you control, then return those cards to the battlefield under their owner's control.
	Draw a card.
	*/
  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.allowed_controller = td.preferred_controller = player;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (blink_two_targets(player, card, &td, 0))
		draw_cards(player, 1);
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET | GS_OPTIONAL_TARGET, &td, "ASHNODS_BATTLEGEAR", 2, NULL);
}

static int aer_implement(int player, int card, event_t event){

	if( graveyard_from_play(player, card, event) ){
		draw_cards(player, 1);
	}

	return 0;
}

int card_implement_of_combustion(int player, int card, event_t event){
	/* Implement of Combustion	|1
	 * Artifact
	 * |R, Sacrifice ~: It deals 1 damage to target player or planeswalker.
	 * When ~ is put into a graveyard from the battlefield, draw a card. */
	if( ! IS_GAA_EVENT(event) ){
		return aer_implement(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if ( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_PLAYER_OR_PLANESWALKER");
}

int card_implement_of_examination(int player, int card, event_t event){
	/*
	Implement of Examination	|3
	Artifact
	|U, Sacrifice ~: Draw a card.
	When ~ is put into a graveyard from the battlefield, draw a card.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return aer_implement(player, card, event);
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		draw_a_card(player);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_U(1), 0, NULL, NULL);
}

int card_implement_of_ferocity(int player, int card, event_t event){
	/*
	Implement of Ferocity	|1
	Artifact
	|G, Sacrifice ~: Put a +1/+1 counter on target creature. Activate this ability only any time you could cast a sorcery.
	When ~ is put into a graveyard from the battlefield, draw a card.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return aer_implement(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card);
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;
	td.allow_cancel = 0;

	if (event == EVENT_RESOLVE_ACTIVATION){
		if( valid_target(&td) ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_SORCERY_BE_PLAYED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_G(1), 0, &td, "TARGET_CREATURE");
}

int card_implement_of_improvement(int player, int card, event_t event){
	/*
	Implement of Improvement	|1
	Artifact
	|W, Sacrifice ~: You gain 2 life.
	When ~ is put into a graveyard from the battlefield, draw a card.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return aer_implement(player, card, event);
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		gain_life(player, 2);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_W(1), 0, NULL, NULL);
}

int card_implement_of_malice(int player, int card, event_t event){
	/*
	Implement of Malice	|2
	Artifact
	|B, Sacrifice ~: Target player discards a card. Activate this ability only any time you could cast a sorcery.
	When ~ is put into a graveyard from the battlefield, draw a card.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return aer_implement(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card);
	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if (event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td)){
			discard(instance->targets[0].player, 0, player);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_SORCERY_BE_PLAYED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_B(1), 0, &td, "TARGET_PLAYER");
}

int card_indomitable_creativity(int player, int card, event_t event){
	/*
	Indomitable Creativity	|X|R|R|R
	Sorcery
	Destroy X target artifacts and/or creatures. For each permanent destroyed this way,	its controller reveals cards from the top of his or her library until
	  an artifact or creature card is revealed and exiles that card. Those players put the exiled cards onto the battlefield, then shuffle their libraries.
	*/

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_RESOLVE_GENERAL_EFFECT){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE|TYPE_ARTIFACT);

		// The destruction count is packed by absolute controller.
		int counts[2] = {LOWORD(instance->targets[10].player), HIWORD(instance->targets[10].player)};
		int exiled[2][500], found[2] = {0, 0};
		for( int p = 0; p < 2; ++p ){
			for( int i = 0; i < counts[p]; ++i ){
				int iid = reveal_card_until_you_reveal_test(p, p, &test, RCUYRT_EXILE_TEST | RCUYRT_RETURN_ADDED_CARD);
				if( iid < 0 ){
					break;
				}
				exiled[p][found[p]++] = iid;
			}
		}
		for( int p = 0; p < 2; ++p ){
			for( int i = 0; i < found[p]; ++i ){
				int iid = exiled[p][i];
				if( remove_card_from_rfg(p, cards_data[iid].id) ){
					put_into_play(p, add_card_to_hand(p, iid));
				}
			}
		}
		for( int p = 0; p < 2; ++p ){
			if( counts[p] ){
				shuffle(p);
			}
		}
		return 0;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TYPE_ARTIFACT);
	td.allow_cancel = 3;
	td.illegal_abilities = get_protections_from(player, card);
	if( player == AI ){
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(not_indestructible);
  }
  if (event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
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
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td.allow_cancel = 0;
			td.who_chooses = attacking_card_controller;
		}

		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			int generic_mana_available = has_mana(player, COLOR_ANY, 1);
			int max_targets = MIN( generic_mana_available, target_available(-1, card, &td) );
			int targ = pick_up_to_n_targets(&td, "PUTREFY", max_targets);
			if( ! targ ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot = 0;
			if( player == HUMAN ){
				int result = charge_mana(player, COLOR_ANY, targ);
				set_x_for_x_spells(player, card, event, result);
			}
			else{
				int mana_to_charge = target_available(player, card, &td);
				while( ! has_mana(player, COLOR_ANY, mana_to_charge) ){
						mana_to_charge -= 1;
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
		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
	/* This also works; if this is used as EVENT_RESOLVE_SPELL, the EVENT_RESOLVE_GENERAL_EFFECT loop can be removed; keeping it here in case there is a problem with the existing function
			int i, p = 0, o = 0;
			for (i = 0; i < instance->number_of_targets; i++){
				if( validate_target(player, card, &td, i) ){
					if( instance->targets[i].player == player){
						kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
						if( is_this_dying(instance->targets[i].player, instance->targets[i].card) )
							p++;
					}
					else{
						kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
						if( is_this_dying(instance->targets[i].player, instance->targets[i].card) )
							o++;
					}
				}
			}

			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE|TYPE_ARTIFACT);
			if( p > 0 ){
				for (i = 0; i < p; ++i){
					reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_TPLAYER_GET_TEST | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
				}
				shuffle(player);
			}
			if( o > 0){
				for (i = 0; i < o; ++i){
					reveal_card_until_you_reveal_test(player, 1-player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_TPLAYER_GET_TEST | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
				}
				shuffle(1-player);
			}*/

		card_instance_t* leg = NULL;
		int i;
		for (i = 0; i < instance->number_of_targets; ++i)
			if (validate_target(player, card, &td, i))
			{
				leg = legacy_permanents_destroyed_this_way_accumulate(player, card, leg, instance->targets[i].player, instance->targets[i].card);
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_inspiring_roar(int player, int card, event_t event){
	/*
	Inspiring Roar	|3|W
	Sorcery
	Put a +1/+1 counter on each creature you control.
	*/
	if (event == EVENT_RESOLVE_SPELL){
		manipulate_type(player, card, player, TYPE_CREATURE, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
		kill_card(player, card, KILL_SACRIFICE);
	}

	return basic_spell(player, card, event);

}

int card_inspiring_statuary(int player, int card, event_t event){
	/*
	Inspiring Statuary	|3
	Artifact
	Nonartifact spells you cast have improvise. (Your artifacts can help cast those spells. Each artifact you tap after you're done activating mana abilities pays for |1.)
	*/
	if( event == EVENT_MODIFY_COST_GLOBAL && !is_humiliated(player, card, AL_STATIC) && affected_card_controller == player && ! is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
		modify_cost_for_improvise(affected_card_controller, affected_card, event);
	}
	if( event == EVENT_CAST_SPELL && affected_card_controller == player && !is_what(affected_card_controller, affected_card, TYPE_ARTIFACT | TYPE_LAND) && ! played_for_free(affected_card_controller, affected_card) && ! is_token(affected_card_controller, affected_card) ){
		cast_spell_with_improvise(player, affected_card, event);
	}

	return 0;
}

int card_invigorated_rampage(int player, int card, event_t event){
	/*
	Invigorated Rampage	|1|R
	Instant
	Choose one -
	* Target creature gets +4/+0 and gains trample until end of turn.
	* Two target creatures each get +2/+0 and gain trample until end of turn.
	*/
	if( ! IS_GS_EVENT(player, card, event) &&  event != EVENT_CHECK_PUMP ){
		return 0;
	}

	if( event == EVENT_CHECK_PUMP ){
		if( vanilla_instant_pump(player, card, event, ANYBODY, player, 4, 0, KEYWORD_TRAMPLE, 0) )
			return 1;
		return vanilla_instant_pump(player, card, event, ANYBODY, player, 2, 2, KEYWORD_TRAMPLE, 0);
	}


	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(	(event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->number_of_targets = 0;
		int leg1 = can_target(&td);
		int leg2 = (target_available(-1, card, &td) > 1);

		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"One creature gets +4/+0 and Trample", leg1, 5,
								"Two creatures get +2/+0 and Trample", leg2, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == 1 ){
				return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
			}
			if( choice == 2 ){
				return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 2, NULL);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == 1 && valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 4, 0, KEYWORD_TRAMPLE, 0);
		}
		if( choice == 2 ){
			int i;
			for(i=0; i<2; i++){
				if( validate_target(player, card, &td, i) ){
					pump_ability_until_eot(player, card, instance->targets[i].player, instance->targets[i].card, 2, 0, KEYWORD_TRAMPLE, 0);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ironclad_revolutionary(int player, int card, event_t event){
	/*
	Ironclad Revolutionary	|4|B|B
	Creature - Aetherborn Artificer 4/4
	When ~ enters the battlefield, you may sacrifice an artifact. If you do, put two +1/+1 counters on ~ and each opponent loses 2 life.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		char msg[100] = "Select an artifact to sacrifice.";
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT, msg);

		if( new_can_sacrifice(player, card, player, &test) && new_sacrifice(player, card, player, 0, &test) ){
			add_1_1_counters(player, card, player, card, 2);
			lose_life(1-player, 2);
		}
	}

	return 0;
}

int card_irontread_crusher(int player, int card, event_t event){
	/*
	Irontread Crusher	|4
	Artifact - Vehicle 6/6
	Crew 3 (Tap any number of creatures you control with total power 3 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	return vehicle(player, card, event, 3);
}

int card_kari_zevs_expertise(int player, int card, event_t event){
	/*
	Kari Zev's Expertise	|1|R|R
	Sorcery
	Gain control of target creature or Vehicle until end of turn. Untap it. It gains haste until end of turn.
	You may cast a card with converted mana cost 2 or less from your hand without paying its mana cost.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td.extra = target_predicate_extra(is_creature_or_vehicle);
  card_instance_t *instance = get_card_instance(player, card);

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or Vehicle.", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier_for_act_of_treason(player, card);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			effect_act_of_treason( player, card, instance->targets[0].player, instance->targets[0].card);
			av_free_spell(player, card, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature or Vehicle.", 1, NULL);
}


int card_kari_zev_skyship_raider(int player, int card, event_t event){
	/*
	Kari Zev, Skyship Raider	|1|R
	Legendary Creature - Human Pirate 1/3
	First strike, menace
	Whenever ~ attacks, create a legendary 2/1 |Sred Monkey creature token named Ragavan that's tapped and attacking. Exile that token at end of combat.
	*/
	check_legend_rule(player, card, event);

	menace (player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_RAGAVAN, &token);
		token.pow = 2;
		token.tou = 1;
		token.color_forced = COLOR_TEST_RED;
		token.legacy = 1;
		token.special_code_for_legacy = &innistrad_exile_at_end_of_combat_legacy;
		token.action = TOKEN_ACTION_ATTACKING;
		generate_token(&token);
	}

	return 0;

}

int card_leave_in_the_dust(int player, int card, event_t event){
	/*
	Leave in the Dust	|3|U
	Instant
	Return target nonland permanent to its owner's hand.
	Draw a card.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
		     bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			 draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);
}

int card_lifecraft_awakening(int player, int card, event_t event)
{
  /* Lifecraft Awakening	|X|G
   * Instant
   * Put X +1/+1 counters on target artifact you control. If it isn't a creature or Vehicle, it becomes a 0/0 Construct artifact creature. */

  card_instance_t *instance;
  int result;
  target_definition_t td;

  if (event == EVENT_CAN_CAST)
  {
    default_target_definition(player, card, &td, 0x40);
    td.allowed_controller = player;
    td.preferred_controller = player;
    get_card_instance(player, card);
    result = generic_spell(player, card, EVENT_CAN_CAST, 5, &td, NULL, 1, NULL);
    return result;
  }
  if (event != EVENT_CAST_SPELL && event != EVENT_RESOLVE_SPELL &&
      event != EVENT_CAN_CHANGE_TARGET && event != EVENT_CHANGE_TARGET)
    return 0;
  if (event == EVENT_CAST_SPELL && (card != affected_card || player != affected_card_controller))
    return 0;
  default_target_definition(player, card, &td, 0x40);
  td.allowed_controller = player;
  td.preferred_controller = player;
  instance = get_card_instance(player, card);
  if (event == EVENT_CAST_SPELL && (card != affected_card || player != affected_card_controller))
    return 0;
  if (event == EVENT_CAST_SPELL || event == EVENT_CHANGE_TARGET)
  {
    generic_spell(player, card, event, 5, &td, "TARGET_ARTIFACT", 1, NULL);
    if (spell_fizzled == 1)
      return 0;
  }
  if (event == EVENT_RESOLVE_SPELL)
  {
    add_counters(player, card, instance->targets[0].player, instance->targets[0].card,
                 COUNTER_P1_P1, instance->info_slot);
    result = is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE)
             || has_subtype(instance->targets[0].player, instance->targets[0].card, SUBTYPE_VEHICLE);
    if (result == 0)
    {

      result = artifact_animation(player, card, instance->targets[0].player,
                                  instance->targets[0].card, 2, 0, 0, 0, 0);
      instance = get_card_instance(player, result);
      instance->targets[9].player = 1;
      instance->targets[9].card = SUBTYPE_CONSTRUCT;
    }
    kill_card(player, card, KILL_DESTROY);
  }
  return 0;
}

int card_lifecrafters_bestiary(int player, int card, event_t event){
	/*
	Lifecrafter's Bestiary	|3
	Artifact
	At the beginning of your upkeep, scry 1.
	Whenever you cast a creature spell, you may pay |G. If you do, draw a card.
	*/

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		scry (player, 1);
	}

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){ 
		if( charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, COLOR_GREEN, 1) ){
			draw_cards(player, 1);
		}
	}

	return 0;
}

int card_lifecrafters_gift(int player, int card, event_t event){
	/*
	Lifecrafter's Gift	|3|G
	Instant
	Put a +1/+1 counter on target creature, then put a +1/+1 counter on each creature you control with a +1/+1 counter on it.
	*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( !valid_target(&td) ){
			kill_card(player, card, KILL_DESTROY);
			return 0;
		}
		add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
		CYCLE_ALL_CARDS(p, c,	{
											if ( p == player && is_what(p, c, TYPE_CREATURE) && count_counters(p, c, COUNTER_P1_P1) ){
												add_1_1_counter(player, card, p, c);
											}
								};
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_lightning_runner(int player, int card, event_t event){
	/*
	Lightning Runner	|3|R|R
	Creature - Human Warrior 2/2
	Double strike, haste
	Whenever ~ attacks, you get |E|E (two energy counters), then you may pay |E|E|E|E|E|E|E|E.
	  If you pay, untap all creatures you control, and after this phase, there is an additional combat phase.
	*/
	haste(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
		add_energy(player, 2);
		if( ENERGY_COUNTERS(player) >= 8){
			if( do_dialog(player, player, card, -1, -1, " Attack again\n Pass", 0) == 0 ){
				remove_energy(player, 8);
				extra_combat_effect(player, card, event, 1, NULL, 1);
			}
		}
	}

	return 0;
}

int card_maulfist_revolutionary(int player, int card, event_t event){
	/*
	Maulfist Revolutionary	|1|G|G
	Creature - Human Warrior 3/3
	Trample
	When ~ enters the battlefield or dies, for each kind of counter on target permanent or player, give that permanent or player another counter of that kind.
	*/

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 0;
	card_instance_t *instance = get_card_instance(player, card);

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){

		if (can_target(&td) && new_pick_target(&td, "Select target permanent or player.", 0, GS_LITERAL_PROMPT) ){
			increment_all_counters( player, card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( can_target(&td) && new_pick_target(&td, "Select target permanent or player.", 0, GS_LITERAL_PROMPT) ){
			increment_all_counters( player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_maverick_thopterist(int player, int card, event_t event){
	/*
	Maverick Thopterist	|3|U|R
	Creature - Human Artificer 2/2
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	When ~ enters the battlefield, create two 1/1 colorless Thopter artifact creature tokens with flying.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		make_thopter(player, card, 2);
	}

	return improvise(player, card, event);

}

int card_mechanized_production(int player, int card, event_t event){
	/*
	Mechanized Production	|2|U|U
	Enchantment - Aura
	Enchant artifact you control
	At the beginning of your upkeep, create a token that's a copy of enchanted artifact.
	  Then if you control eight or more artifacts with the same name as one another, you win the game.
	*/
	card_instance_t *instance = get_card_instance( player, card );

	if( in_play(player, card) && get_card_instance( player, card )->damage_target_player > -1 ){

		upkeep_trigger_ability(player, card, event, player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			token_generation_t token;
			copy_token_definition(player, card, &token, instance->damage_target_player, instance->damage_target_card);
			generate_token(&token);
			CYCLE_ALL_CARDS(p, count,	{
												if ( p == player && count_permanents_by_name(p, TYPE_ARTIFACT, get_card_name(p, count)) > 7 ){
													lose_the_game(1-player);
												}
									};
			);
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT );
	td.allowed_controller = td.preferred_controller = player;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier += (get_cmc(instance->targets[0].player, instance->targets[0].card) * 8);
		}
		return 0;
	}

	return targeted_aura(player, card, event, &td, "TARGET_ARTIFACT");
}

int card_merchants_dockhand(int player, int card, event_t event){
	/*
	Merchant's Dockhand	|1
	Artifact Creature - Construct 1/2
	|3|U, |T, Tap X untapped artifacts you control: Look at the top X cards of your library.
	  Put one of them into your hand and the rest on the bottom of your library in any order.
	*/

	if( ! IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(3,1), 0, NULL, NULL);
		if(spell_fizzled == 1)
			return 0;
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_state = TARGET_STATE_TAPPED;
		td.illegal_abilities = 0;
		td.allow_cancel = 3;

		char marked[2][151] = {{0}};
		int num = mark_up_to_n_targets_noload(&td, "Select an untapped artifact you control.", -1, marked);
		if (num > 0){
			int c;
			for (c = 0; c < active_cards_count[player]; ++c)
				if (marked[player][c] && in_play(player, c))
					tap_card(player, c);
		}
		DECL_INST();
		inst->info_slot = num;
		return 0;
	}


	if (event == EVENT_RESOLVE_ACTIVATION){
		DECL_INST();
		impulse_effect(player, inst->info_slot, 0);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(3,1), 0, NULL, NULL);
}

int card_metallic_mimic(int player, int card, event_t event){
	/*
	Metallic Mimic	|2
	Artifact Creature - Shapeshifter 2/1
	As ~ enters the battlefield, choose a creature type.
	~ is the chosen type in addition to its other types.
	Each other creature you control of the chosen type enters the battlefield with an additional +1/+1 counter on it.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		if( player == AI ){
			state_untargettable(player, card, 1);
		}
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
		if( player == AI ){
			state_untargettable(player, card, 0);
		}
	}

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) )
		add_a_subtype(player, card, get_card_instance(player, card)->info_slot);

	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && !is_humiliated(player, card, AL_STATIC) ){	//this is a triggered ability, I think?
		int subt = get_card_instance(player, card)->info_slot;
		if( is_creature_type(subt) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.subtype = subt;
			test.not_me = 1;
			if ( affected_card_controller == player && new_make_test_in_play(affected_card_controller, affected_card, -1, &test) ){
				enters_the_battlefield_with_counters(affected_card_controller, affected_card, event, COUNTER_P1_P1, 1);
			}
		}
	}

	return 0;

}

int card_metallic_rebuke(int player, int card, event_t event){
	/*
	Metallic Rebuke	|2|U
	Instant
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Counter target spell unless its controller pays |3.
	*/

	if( ! IS_GS_EVENT(player, card, event) )
		return improvise(player, card, event);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || (event == EVENT_CHANGE_TARGET) ){
		improvise(player, card, event);
		return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, 3);
		kill_card(player, card, KILL_DESTROY);
		return 0;
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

static int midnight_entourage_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_MIDNIGHT_ENTOURAGE ){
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
						count_for_gfp_ability(player, card, event, player, TYPE_PERMANENT, NULL);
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
				default_test_definition(&this_test, TYPE_CREATURE);
				this_test.subtype = SUBTYPE_AETHERBORN;
				count_for_gfp_ability(player, card, event, player, 0, &this_test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		draw_cards(player, amount);
		for (; amount > 0; --amount){	// so things triggering see multiple instances
			lose_life(player, 1);
		}

		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_midnight_entourage(int player, int card, event_t event){
	/*
	Midnight Entourage	|2|B|B
	Creature - Aetherborn Rogue 3/3
	Other Aetherborn you control get +1/+1.
	Whenever ~ or another Aetherborn you control dies, you draw a card and you lose 1 life.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == midnight_entourage_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &midnight_entourage_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && !affect_me(player, card) && !is_humiliated(player, card, AL_TRIG)){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_AETHERBORN;
		this_test.not_me = 1;
		count_for_gfp_ability(player, card, event, player, 0, &this_test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			draw_cards(player, amount);
			lose_life(player, amount);
		}
	}

	return boost_creature_type(player, card, event, SUBTYPE_AETHERBORN, 1, 1, 0, BCT_CONTROLLER_ONLY);
}

int card_mobile_garrison(int player, int card, event_t event){
	/*
	Mobile Garrison	|3
	Artifact - Vehicle 3/4
	Whenever ~ attacks, untap another target artifact or creature you control.
	Crew 2 (Tap any number of creatures you control with total power 2 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_STORE_IN_TARGETS_3, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE|TYPE_ARTIFACT);
	  td.allowed_controller = td.preferred_controller = player;
	  td.allow_cancel = 0;
	  td.special = TARGET_SPECIAL_NOT_ME;

	  card_instance_t* instance = get_card_instance(player, card);

	  if (can_target(&td) && new_pick_target(&td, "Select another artifact or creature you control.", 0, GS_LITERAL_PROMPT) )
		{
		  untap_card(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}
	
	return vehicle(player, card, event, 2);
}

int card_monstrous_onslaught(int player, int card, event_t event){
	/*
	Monstrous Onslaught	|3|G|G
	Sorcery
	~ deals X damage divided as you choose among any number of target creatures, where X is the greatest power among creatures you control as you cast ~.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	if( IS_AI(player) ){
		td.preferred_controller = 1-player;
		td.illegal_abilities = get_protections_from(player, card);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(not_indestructible);
  }
  card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->info_slot = get_highest_power(player );
		ai_modifier += instance->info_slot;
		instance->number_of_targets = 0;
		int trgs = 0;
		while( instance->number_of_targets < instance->info_slot ){
				char msg[100];
				scnprintf(msg, 100, "Select target creature (%d of %d) to deal 1 damage.", trgs+1, instance->info_slot);
				if( new_pick_target(&td, msg, trgs, GS_LITERAL_PROMPT) ){
					add_state(instance->targets[trgs].player, instance->targets[trgs].card, STATE_TARGETTED);
					trgs++;
				}
				else{
					spell_fizzled = 1;
					break;
				}
		}
		int i;
		for(i=0; i<trgs; i++){
			remove_state(instance->targets[i].player, instance->targets[i].card, STATE_TARGETTED);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		divide_damage(player, card, &td);
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_narnam_renegade(int player, int card, event_t event){
	/*
	Narnam Renegade	|G
	Creature - Elf Warrior 1/2
	Deathtouch
	Revolt - ~ enters the battlefield with a +1/+1 counter on it if a permanent you controlled left the battlefield this turn.
	*/
	// Night Market Aeronaut shares this revolt handler.
	if( event == EVENT_ABILITIES && affect_me(player, card) && get_id(player, card) != CARD_ID_NIGHT_MARKET_AERONAUT ){
		deathtouch(player, card, event);
	}

	if ( revolt( player ) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 1);
	}

	return 0;

}

int card_natural_obsolescence(int player, int card, event_t event){
	/*
	Natural Obsolescence	|1|G
	Instant
	Put target artifact on the bottom of its owner's library.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			put_on_bottom_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact.", 1, NULL);
}

int card_oath_of_ajani(int player, int card, event_t event){
	/*
	Oath of Ajani	|G|W
	Legendary Enchantment
	When ~ enters the battlefield, put a +1/+1 counter on each creature you control.
	Planeswalker spells you cast cost |1 less to cast.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		new_manipulate_all(player, card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && !is_humiliated(player, card, AL_STATIC) && is_what(player, affected_card, TARGET_TYPE_PLANESWALKER) ){
		COST_COLORLESS--;
	}

	return global_enchantment(player, card, event);
}

int card_outland_boar(int player, int card, event_t event){
	/*
	Outland Boar	|2|R|G
	Creature - Boar 4/4
	~ can't be blocked by creatures with power 2 or less.
	*Used Externally - Steel Leaf Champion dominaria.c
	*/
	if( !is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_BLOCK_LEGALITY && attacking_card_controller == player && attacking_card == card ){
			if( get_power(affected_card_controller, affected_card) <= 2 ){
				event_result = 1;
			}
		}
	}
	return 0;
}

int card_pacification_array(int player, int card, event_t event){
	/*
	Pacification Array	|1
	Artifact
	|2, |T: Tap target artifact or creature.
	*/

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, "Choose target artifact or creature");
		if( spell_fizzled != 1){
			ai_mod_for_tap_effects(player, card, 0);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		tap_card(instance->targets[0].player, instance->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "Choose target artifact or creature");
}

int card_paradox_engine(int player, int card, event_t event)
{
  /* Paradox Engine	|5
   * Legendary Artifact
   * Whenever you cast a spell, untap all nonland permanents you control. */

  check_legend_rule(player, card, event);
  sp_ability_trigger(player, event, 2, TYPE_ANY, NULL, player, card);
  if (event != EVENT_SPA)
  {
    return 0;
  }
  for (int c = 0; c < active_cards_count[player]; ++c)
    if (in_play(player, c) && is_what(player, c, TYPE_PERMANENT) &&
        !is_what(player, c, TYPE_LAND))
      untap_card(player, c);
  return 0;
}

int card_peacewalker_colossus(int player, int card, event_t event){
	/*
	Peacewalker Colossus	|3
	Artifact - Vehicle 6/6
	|1|W: Another target Vehicle you control becomes an artifact creature until end of turn.
	Crew 4 (Tap any number of creatures you control with total power 4 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	if ( !IS_GAA_EVENT(event) ){
		return 0;
	}

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.special = TARGET_SPECIAL_NOT_ME;
	td.allowed_controller = player;
	td.required_subtype = SUBTYPE_VEHICLE;

	enum{
		CHOICE_OTHER = 1,
		CHOICE_CREW
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1, 1), 0, &td, NULL) ){
			return 1;
		}
		return vehicle(player, card, event, 4);
		}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XW(1, 1), 0, &td, NULL);
		int ab2 = vehicle(player, card, EVENT_CAN_ACTIVATE, 4);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Animate another Vehicle", 	ab1, (current_phase == PHASE_MAIN1) ? 10 : 0,
							"Crew", 		ab2, (current_phase == PHASE_MAIN1) ? 10 : 0);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_OTHER ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XW(1, 1), 0, &td, "Choose target vehicle you control");
		}
		if( choice == CHOICE_CREW ){
			return vehicle(player, card, event, 4);
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION){
		if (instance->info_slot == CHOICE_OTHER && valid_target(&td)){
			turn_into_creature(player, card, instance->targets[0].player, instance->targets[0].card, 3, 0, 0);
		}
		if( instance->info_slot == CHOICE_CREW ){
			return vehicle(player, card, event, 4);
		}
	}

	return 0;
}

int card_peema_aether_seer(int player, int card, event_t event){
	/*
	Peema Aether-Seer	|3|G
	Creature - Elf Druid 3/2
	When ~ enters the battlefield, you get an amount of |E (energy counters) equal to the greatest power among creatures you control.
	Pay |E|E|E: Target creature blocks this turn if able.
	*/
	int amnt = get_highest_power( player );
	etb_energy(player, card, event, amnt);

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;

	if (event == EVENT_ACTIVATE && affect_me(player, card)
		&& (current_turn == player || current_phase >= EVENT_DECLARE_BLOCKERS))
		ai_modifier -= 96;

	if( event == EVENT_ACTIVATE && player == AI && cancel != 1 ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), &td, "Select target creature.");
		if( spell_fizzled != 1 ){
			ai_modifier_twiddle(player, card, 0);
		}
		return 0;
	}
	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t* instance = get_card_instance(player, card);
		pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_MUST_BLOCK);
	}


	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), &td, "Select target creature.");
}

int card_pendulum_of_patterns(int player, int card, event_t event){
	/*
	Pendulum of Patterns	|2
	Artifact
	When ~ enters the battlefield, you gain 3 life.
	|5, |T, Sacrifice ~: Draw a card.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 3);
	}

	if (event == EVENT_CAN_ACTIVATE){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL) ){
			return 1;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
	draw_a_card(player);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(5), 0, NULL, NULL);

}

int card_perilous_predicament(int player, int card, event_t event){
	/*
	Perilous Predicament	|4|B
	Instant
	Each opponent sacrifices an artifact creature and a nonartifact creature.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE|TYPE_ARTIFACT, "Select an artifact creature to sacrifice.");
		this_test.type_flag = F1_MATCH_ALL;
		new_sacrifice(player, card, 1-player, SAC_CAUSED|SAC_NO_CANCEL, &this_test);

		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a nonartifact creature.");
		this_test.type_flag = F1_NONARTIFACT_CREATURE;
		new_sacrifice(player, card, 1-player, SAC_CAUSED|SAC_NO_CANCEL, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int pias_revolution_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_MORTUARY ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( get_owner(affected_card_controller, affected_card) == player &&
			! is_token(affected_card_controller, affected_card) &&
			! affect_me(player, card) &&
			is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) &&
			in_play(affected_card_controller, affected_card) )
		{
			if( is_this_dying(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card)){
				int pos;
				for (pos = 1; pos <= 10; ++pos){
						if( instance->targets[pos].player == -1 ){
							SET_BYTE1(instance->targets[pos].player) = affected_card_controller;
							SET_BYTE0(instance->targets[pos].player) = affected_card;
							break;
						}
						if( instance->targets[pos].card == -1 ){
							SET_BYTE1(instance->targets[pos].card) = affected_card_controller;
							SET_BYTE0(instance->targets[pos].card) = affected_card;
							break;
						}
				}
				instance->targets[11].player = 66;
			}
		}
	}

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[11].player = 0;
		int i;
		target_t dead_array[20];
		int dac = 0;
		for (i = 1; i <= 10; i++){
			if( instance->targets[i].player != -1 ){
				dead_array[dac].player = BYTE1(instance->targets[i].player);
				dead_array[dac].card = BYTE0(instance->targets[i].player);
				instance->targets[i].player = -1;
				dac++;
			}
			if( instance->targets[i].card != -1 ){
				dead_array[dac].player = BYTE1(instance->targets[i].card);
				dead_array[dac].card = BYTE0(instance->targets[i].card);
				instance->targets[i].card = -1;
				dac++;
			}
		}

		int owner, position;
		const int *grave = get_grave(player);
		dac--;
		for (; dac >= 0; --dac){
			if (find_in_owners_graveyard(dead_array[dac].player, dead_array[dac].card, &owner, &position)){
				ASSERT(owner == player);
				// Correct to check opponent_is_valid_target() every iteration; there's scenarios where its value changes as a result of
				// 		paying life.
				if( can_pay_life(1-player, 3) &&
					opponent_is_valid_target(player, card) &&
					DIALOG(player, card, EVENT_ACTIVATE,
						   DLG_RANDOM, DLG_WHO_CHOOSES(1-player), DLG_SMALLCARD_ID(grave[position]), DLG_NO_STORAGE, DLG_NO_CANCEL,
						   "Return to opponent's hand", 1, (50-(life[1-player]*5)),
						   "Pia's Revolution deals 3 damage to me", 1, (my_base_value(player, position)) ) == 2
				  ){
					damage_player(1-player, 3, player, card);
				}
				else {
					if (player == HUMAN){
						ai_modifier -= my_base_value(player, position) / 4 /*calc_initial_attack_rating_by_iid(player, grave[position]) / 4*/;
					}
					from_grave_to_hand(player, position, TUTOR_HAND);
				}
			}
		}
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_pias_revolution(int player, int card, event_t event){
	/*
	Pia's Revolution	|2|R
	Enchantment
	Whenever a nontoken artifact is put into your graveyard from the battlefield, return that card to your hand unless target opponent has ~ deal 3 damage to him or her.
	*/

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == pias_revolution_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &pias_revolution_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( get_owner(affected_card_controller, affected_card) == player &&
			! is_token(affected_card_controller, affected_card) &&
			! affect_me(player, card) &&
			is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) &&
			in_play(affected_card_controller, affected_card) )
		{
			if( is_this_dying(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card)){
				int pos;
				for (pos = 0; pos <= 10; ++pos){
						if( instance->targets[pos].player == -1 ){
							SET_BYTE1(instance->targets[pos].player) = affected_card_controller;
							SET_BYTE0(instance->targets[pos].player) = affected_card;
							break;
						}
						if( instance->targets[pos].card == -1 ){
							SET_BYTE1(instance->targets[pos].card) = affected_card_controller;
							SET_BYTE0(instance->targets[pos].card) = affected_card;
							break;
						}
				}
				instance->targets[11].player = 66;
			}
		}
	}

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[11].player = 0;
		int i;
		target_t dead_array[22];
		int dac = 0;
		for (i = 0; i <= 10; i++){
			if( instance->targets[i].player != -1 ){
				dead_array[dac].player = BYTE1(instance->targets[i].player);
				dead_array[dac].card = BYTE0(instance->targets[i].player);
				instance->targets[i].player = -1;
				dac++;
			}
			if( instance->targets[i].card != -1 ){
				dead_array[dac].player = BYTE1(instance->targets[i].card);
				dead_array[dac].card = BYTE0(instance->targets[i].card);
				instance->targets[i].card = -1;
				dac++;
			}
		}

		int owner, position;
		const int *grave = get_grave(player);
		dac--;
		for (; dac >= 0; --dac){
			if (find_in_owners_graveyard(dead_array[dac].player, dead_array[dac].card, &owner, &position)){
				ASSERT(owner == player);
				// Correct to check opponent_is_valid_target() every iteration; there's scenarios where its value changes as a result of
				// 		paying life.
				if( can_pay_life(1-player, 3) &&
					opponent_is_valid_target(player, card) &&
					DIALOG(player, card, EVENT_ACTIVATE,
						   DLG_RANDOM, DLG_WHO_CHOOSES(1-player), DLG_SMALLCARD_ID(grave[position]), DLG_NO_STORAGE, DLG_NO_CANCEL,
						   "Return to opponent's hand", 1, (50-(life[1-player]*5)),
						   "Pia's Revolution deals 3 damage to me", 1, (my_base_value(player, position)) ) == 2
				  ){
					damage_player(1-player, 3, player, card);
				}
				else {
					if (player == HUMAN){
						ai_modifier -= my_base_value(player, position) / 4 /*calc_initial_attack_rating_by_iid(player, grave[position]) / 4*/;
					}
					from_grave_to_hand(player, position, TUTOR_HAND);
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_planar_bridge(int player, int card, event_t event){
	/*
	Planar Bridge	|6
	Legendary Artifact
	|8, |T: Search your library for a permanent card, put it onto the battlefield, then shuffle your library.
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, "Select a permanent card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(8), 0, NULL, NULL);
}

static int quicksmith_rebel_effect(int player, int card, event_t event){

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_STATIC_EFFECTS && instance->targets[1].card >= 0 &&
		(instance->targets[1].player != player || !in_play(player, instance->targets[1].card)) ){
		kill_card(player, card, KILL_EXILE);
		return 0;
	}

	if( get_card_instance(player, card)->targets[1].player > -1 ){
		other_leaves_play(player, card, instance->targets[1].player, instance->targets[1].card, event, 0, 0);
		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(player, card, KILL_EXILE);
		}
		if( event == EVENT_CARDCONTROLLED && affect_me(instance->targets[1].player, instance->targets[1].card) ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE ){
		return attachment_granting_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ANY");
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		if (validate_arbitrary_target(&td, instance->targets[0].player, instance->targets[0].card))
			damage_target0(player, card, 2);
	}

	return 0;
}

int card_quicksmith_rebel(int player, int card, event_t event){
	/*
	Quicksmith Rebel	|3|R
	Creature - Human Artificer 3/2
	 When ~ enters the battlefield, target artifact you control gains "|T: This artifact deals 2 damage to any target" for as long as you control ~.
	 */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_ARTIFACT") ){
			int legacy = create_targetted_legacy_activate(player, card, &quicksmith_rebel_effect, instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[1].player = player;
			leg->targets[1].card = card;
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

static int quicksmith_spy_effect(int player, int card, event_t event){

	card_instance_t *instance = get_card_instance(player, card);
	if( event == EVENT_STATIC_EFFECTS && instance->targets[1].card >= 0 &&
		(instance->targets[1].player != player || !in_play(player, instance->targets[1].card)) ){
		kill_card(player, card, KILL_EXILE);
		return 0;
	}

	/* if (event == EVENT_SET_LEGACY_EFFECT_NAME && instance->targets[1].player > -1 ){
			scnprintf(set_legacy_effect_name_addr, 51, "%s", cards_ptr[cards_data[instance->targets[1].player].id]->name);
	   }*/

	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE ){
		return attachment_granting_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
	}

	if (event == EVENT_RESOLVE_ACTIVATION){
		draw_a_card(player);
	}

	if( get_card_instance(player, card)->targets[1].player > -1 ){
		other_leaves_play(player, card, instance->targets[1].player, instance->targets[1].card, event, 0, 0);
		if( event == EVENT_LEAVES_PLAY_ABILITY ){
			kill_card(player, card, KILL_EXILE);
		}
		if( event == EVENT_CARDCONTROLLED && affect_me(instance->targets[1].player, instance->targets[1].card) ){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

int card_quicksmith_spy(int player, int card, event_t event){
	/*
	Quicksmith Spy	|3|U
	Creature - Human Artificer 2/3
	When ~ enters the battlefield, target artifact you control gains "|T: Draw a card" for as long as you control ~.
	*/
 	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allow_cancel = 0;
		td.allowed_controller = td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_ARTIFACT") ){
			int legacy = create_targetted_legacy_activate(player, card, &quicksmith_spy_effect, instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[1].player = player;
			leg->targets[1].card = card;
			// leg->eot_toughness = EVENT_SET_LEGACY_EFFECT_NAME | EVENT_SET_LEGACY_EFFECT_TEXT;

		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_reckless_racer(int player, int card, event_t event){
	/*
	Reckless Racer	|2|R
	Creature - Human Pilot 2/3
	First strike
	Whenever ~ becomes tapped, you may discard a card. If you do, draw a card.
	*/
	if( event == EVENT_TAP_CARD && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) && DIALOG(player, card, EVENT_ACTIVATE, DLG_NO_STORAGE, "Discard, then draw", 1, 1) ){
		{
			discard(player, 0, player);
			draw_a_card(player);
		}
	}

	return 0;

}

int card_release_the_gremlins(int player, int card, event_t event){
	/*
	Release the Gremlins	|X|X|R
	Sorcery
	Destroy X target artifacts. Create X 2/2 |Sred Gremlin creature tokens.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allow_cancel = 3;
	if( player == AI ){
		td.illegal_abilities = get_protections_from(player, card);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(not_indestructible);
  }
  card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if( (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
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
		}
		if( (check_special_flags2(player, card, SF2_MISDIRECTION) || check_special_flags2(player, card, SF2_REBOUND)) && event == EVENT_CHANGE_TARGET){
			td.allow_cancel = 0;
			td.who_chooses = attacking_card_controller;
		}
		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! played_for_free(player, card) && ! is_token(player, card) ){
			instance->info_slot = 0;
			if( player == HUMAN ){
				int result = charge_mana_for_double_x(player, COLOR_ANY);
				set_x_for_x_spells(player, card, event, result/2);
			}
			else{
				int mana_to_charge = target_available(1-player, card, &td)*2;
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
		int max_targets = MIN((instance->info_slot), target_available(-1, card, &td));
		pick_up_to_n_targets(&td, "TARGET_ARTIFACT", max_targets);

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if (event == EVENT_RESOLVE_SPELL){
		int i;
		for (i = 0; i < (instance->number_of_targets); ++i){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		}
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_GREMLIN, &token);
		token.pow = token.tou = 2;
		token.color_forced = COLOR_TEST_RED;
		token.qty = (instance->number_of_targets);
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_renegade_map(int player, int card, event_t event){
	/*
	Renegade Map	|1
	Artifact
	~ enters the battlefield tapped.
	|T, Sacrifice ~: Search your library for a basic land card, reveal it, put it into your hand, then shuffle your library.
	*/
	comes_into_play_tapped(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
		this_test.subtype = SUBTYPE_BASIC;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}

int card_renegade_rallier(int player, int card, event_t event){
	/*
	Renegade Rallier	|1|G|W
	Creature - Human Warrior 3/2
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn,
	  return target permanent card with converted mana cost 2 or less from your graveyard to the battlefield.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if(revolt(player)){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_PERMANENT, "Select a permanent with CMC 2 or less.");
			this_test.cmc = 3;
			this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

			int can_tutor = new_special_count_grave(player, &this_test) > 0 && ! graveyard_has_shroud(player);

			if( can_tutor ){
				new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
			}
		}
	}

	return 0;

}

int card_renegade_wheelsmith(int player, int card, event_t event){
	/*
	Renegade Wheelsmith	|1|R|W
	Creature - Dwarf Pilot 3/2
	Whenever ~ becomes tapped, target creature can't block this turn.
	*/
	if( event == EVENT_TAP_CARD && affect_me(player, card) && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card );

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_CANNOT_BLOCK);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_renegades_getaway(int player, int card, event_t event){
	/*
	Renegade's Getaway	|2|B
	Instant
	Target permanent gains indestructible until end of turn. Create a 1/1 colorless Servo artifact creature token.
	 (Effects that say "destroy" don't destroy a permanent with indestructible, and if it's a creature, it can't be destroyed by damage.)
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
			make_servo(player, card, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
}

int card_reservoir_walker(int player, int card, event_t event){
	/*
	Reservoir Walker	|5
	Artifact Creature - Construct 3/3
	When ~ enters the battlefield, you gain 3 life and get |E|E|E (three energy counters).
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		add_energy(player, 3);
		gain_life(player, 3);
	}

	return 0;

}

int card_resourceful_return(int player, int card, event_t event){
	/*
	Resourceful Return	|1|B
	Sorcery
	Return target creature card from your graveyard to your hand. If you control an artifact, draw a card.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 ){
			card_instance_t *instance = get_card_instance(player, card);
			int iid = get_grave(player)[instance->targets[0].player];
			ai_modifier += cards_ptr[iid]->ai_base_value;
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
		if( check_battlefield_for_subtype(player, TYPE_ARTIFACT, -1) )
			draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

int card_restoration_specialist(int player, int card, event_t event){
	/*
	Restoration Specialist	|1|W
	Creature - Dwarf Artificer 2/1
	|W, Sacrifice ~: Return up to one target artifact card and up to one target enchantment card from your graveyard to your hand.
	*/

	if( ! IS_GAA_EVENT(event) )
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_W(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE){
		generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_W(1), 0, NULL, NULL);
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[0].card = instance->targets[1].card = -1;
		if( ! spell_fizzled && ! graveyard_has_shroud(player) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ARTIFACT, "Select target artifact card.");
			test.id = cards_data[iid_draw_a_card].id;
			test.id_flag = DOESNT_MATCH;
			int iid = -1;
			int selected = -1;
			if( select_target_from_grave_source(player, card, player, SFG_NO_SPELL_FIZZLED, AI_MAX_VALUE, &test, 0) != -1 ){
				selected = instance->targets[0].player;
				iid = turn_card_in_grave_face_down(player, selected);
			}

			test_definition_t test2;
			new_default_test_definition(&test2, TYPE_ENCHANTMENT, "Select target enchantment card.");
			test2.id = cards_data[iid_draw_a_card].id;
			test2.id_flag = DOESNT_MATCH;
			select_target_from_grave_source(player, card, player, SFG_NO_SPELL_FIZZLED, AI_MAX_VALUE, &test2, 1);

			if( iid != -1 ){
				turn_card_in_grave_face_up(player, selected, iid);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int i;
		for(i=0; i<2; i++){
			int selected = validate_target_from_grave_source(player, card, player, i);
			if( selected != -1 ){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

int card_reverse_engineer(int player, int card, event_t event){
	/*
	Reverse Engineer	|3|U|U
	Sorcery
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Draw three cards.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
	return improvise(player, card, event);;
	}
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) ){
		improvise(player, card, event);
		return basic_spell(player, card, event);
	}

	if(event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ridgescale_tusker(int player, int card, event_t event){
	/*
	Ridgescale Tusker	|3|G|G
	Creature - Beast 5/5
	When ~ enters the battlefield, put a +1/+1 counter on each other creature you control.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){

		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.not_me = 1;
		new_manipulate_all(player, card, player, &test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));

	}

	return 0;

}

int card_rishkars_expertise(int player, int card, event_t event){
	/*
	Rishkar's Expertise	|4|G|G
	Sorcery
	Draw cards equal to the greatest power among creatures you control.
	You may cast a card with converted mana cost 5 or less from your hand without paying its mana cost.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_RESOLVE_SPELL){
		int amnt = get_highest_power( player );
		draw_cards(player, amnt);
		av_free_spell(player, card, 5);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static const char* has_a_counter_and_not_mana_src(int who_chooses, int player, int card, int source_player, int source_card){
	if( count_counters(player, card, -1) && !(cards_data[get_internal_card_id_from_csv_id(get_id(player, card))].extra_ability & EA_MANA_SOURCE) && !is_humiliated(player, card, AL_MANA) )
		return NULL;

	return "Must have a counter.";
}

int card_rishkar_peema_renegade(int player, int card, event_t event){
	/*
	Rishkar, Peema Renegade	|2|G
	Legendary Creature - Elf Druid 2/2
	When ~ enters the battlefield, put a +1/+1 counter on each of up to two target creatures.
	Each creature you control with a counter on it has "|T: Add |G to your mana pool."
	*/
	check_legend_rule(player, card, event);
	card_instance_t* instance = get_card_instance(player, card);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.preferred_controller = player;

		int trgs = 0;
		while( trgs < 2 && can_target(&td1) ){
				if( select_target(player, card, &td1, " Select target creature.", &(instance->targets[trgs])) ){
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
			add_1_1_counter(player, card, instance->targets[i].player, instance->targets[i].card);
		}
		instance->number_of_targets = 0;
	}


     //Tap for mana targ def
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;
	td.allow_cancel = 2;
	td.illegal_state = TARGET_STATE_TAPPED | TARGET_STATE_SUMMONING_SICK;
	td.illegal_abilities = 0;
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(has_a_counter_and_not_mana_src);
    if (event == EVENT_CAN_ACTIVATE){
		return can_target(&td);
	}

	if (event == EVENT_ACTIVATE ){

		if( pick_target(&td, "TARGET_CREATURE") ){
			instance->number_of_targets = 1;
			produce_mana_tapped(instance->targets[0].player, instance->targets[0].card, COLOR_GREEN, 1);
			if (!(instance->targets[0].player == player && instance->targets[0].card == card)){
				dispatch_event(instance->targets[0].player, instance->targets[0].card, EVENT_TAP_CARD);
			}
		} else {
			cancel = 1;
		}
	}

	if (event == EVENT_COUNT_MANA && affect_me(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		int count = target_available(player, card, &td);
		if (count > 0){
			declare_mana_available(player, COLOR_GREEN, count);
		}
	}

	return 0;
}

int card_rogue_refiner(int player, int card, event_t event){
	/*
	Rogue Refiner	|1|G|U
	Creature - Human Rogue 3/2
	When ~ enters the battlefield, draw a card and you get |E|E (two energy counters).
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
		add_energy(player, 2);
	}

	return 0;

}

int card_salvage_scuttler(int player, int card, event_t event){
	/*
	Salvage Scuttler	|4|U
	Creature - Crab 4/4
	Whenever ~ attacks, return an artifact you control to its owner's hand.
	*/

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allowed_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target artifact you control", 0, GS_LITERAL_PROMPT) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

static int scrap_trawler_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);


	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SCRAP_TRAWLER ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && affected_card_controller == player && 
			is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) && (instance->damage_target_player < 0 || !is_humiliated(instance->damage_target_player, instance->damage_target_card, AL_TRIG)) &&
			!check_for_death_trigger_removal(affected_card_controller, affected_card) ){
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
					}
				}
			}
			if( in_play(affected_card_controller, affected_card) && (is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) || affect_me(instance->targets[0].player, instance->targets[0].card)) ) 
			{
				if( is_this_dying(affected_card_controller, affected_card) ){
					if( instance->targets[11].player < 0 ){
						instance->targets[11].player = 0;
					}
					// Slot 0 links the source. Slots 1 through 10 hold mana values.
					int pointer = instance->targets[11].player;
					if( pointer < 10 ){
						instance->targets[pointer+1].card = get_cmc(affected_card_controller, affected_card);
						instance->targets[11].player++;
						if( card_counts[player][CCOUNTS_TEYSA_KARLOV] && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && instance->targets[11].player < 10 ){
							int amount = card_counts[player][CCOUNTS_TEYSA_KARLOV];
							while(amount && instance->targets[11].player < 10){
								instance->targets[instance->targets[11].player+1].card = get_cmc(affected_card_controller, affected_card);
								instance->targets[11].player++;
								amount--;
							}
						}
					}
				}
			}
		}
	}

	int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( amount && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int count = BYTE0(amount);
		while(count){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ARTIFACT);
			scnprintf(this_test.message, 100, "Select an artifact card with CMC %d or less.", instance->targets[count].card-1);
			this_test.cmc = instance->targets[count].card;
			this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			if( new_special_count_grave(player, &this_test) ){
					new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
			}
			count--;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_scrap_trawler(int player, int card, event_t event){
	/*
	Scrap Trawler	|3
	Artifact Creature - Construct 3/2
	Whenever ~ or another artifact you control is put into a graveyard from the battlefield,
	   return to your hand target artifact card in your graveyard with lesser converted mana cost.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == scrap_trawler_legacy ){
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
			int legacy = create_targetted_legacy_effect(player, card, &scrap_trawler_legacy, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 0;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_GRAVEYARD_FROM_PLAY && affected_card_controller == player && !check_for_death_trigger_removal(affected_card_controller, affected_card)){
		if( in_play(affected_card_controller, affected_card) && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) )
		{
			if( is_this_dying(affected_card_controller, affected_card) ){
				if( instance->targets[11].player < 0 ){
					instance->targets[11].player = 0;
				}
				int pointer = instance->targets[11].player;
				if( pointer < 11 ){
					instance->targets[pointer].card = get_cmc(affected_card_controller, affected_card);
					instance->targets[11].player++;
					if( card_counts[player][CCOUNTS_TEYSA_KARLOV] && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && instance->targets[11].player < 11 ){
						int amount = card_counts[player][CCOUNTS_TEYSA_KARLOV];
						while(amount && instance->targets[11].player < 11){
							instance->targets[instance->targets[11].player].card = get_cmc(affected_card_controller, affected_card);
							instance->targets[11].player++;
							amount--;
						}
					}
				}
			}
		}
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		int count = BYTE0(amount);
		while(count){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ARTIFACT);
			scnprintf(this_test.message, 100, "Select an artifact card with CMC %d or less.", instance->targets[count-1].card-1);
			this_test.cmc = instance->targets[count-1].card;
			this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			if( new_special_count_grave(player, &this_test) ){
					new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
			}
			count--;
		}
	}

	return 0;
}

int card_scrounging_bandar(int player, int card, event_t event){
	/*
	Scrounging Bandar	|1|G
	Creature - Cat Monkey 0/0
	~ enters the battlefield with two +1/+1 counters on it.
	At the beginning of your upkeep, you may move any number of +1/+1 counters from ~ onto another target creature.
	*/
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);

	player == HUMAN ? upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_OPTIONAL) : 0;
	IS_AI(player) && count_subtype(player, TYPE_CREATURE, -1) > 1 ? upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player)) : 0;

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			int amount = count_1_1_counters(player, card);
			if( amount > 0 ){
				if( player != AI ){
					int result = choose_a_number(player, "Move how many +1/+1 counters?", amount);
					if( result <= amount && result > -1 ){
						amount = result;
					}
				}
				move_counters(player, card, instance->targets[0].player, instance->targets[0].card, player, card, COUNTER_P1_P1, amount);
			}
		}
	}
	return 0;
}

int card_secret_salvage(int player, int card, event_t event){
	/*
	Secret Salvage	|3|B|B
	Sorcery
	Exile target nonland card from your graveyard. Search your library for any number of cards with the same name as that card, reveal them, and put them into your hand.
	  Then shuffle your library.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	char msg[100] = "Select a nonland card to exile.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT | TYPE_SPELL, msg);

	if( event == EVENT_CAN_CAST ){
		return any_in_graveyard_by_type(player, TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_ARTIFACT | TYPE_SPELL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			const int *grave = get_grave(player);
			int csvid = cards_data[grave[selected]].id;

			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			test.id = csvid;
			scnprintf(test.message, 100, "Select a card named %s.", cards_data[grave[selected]].name);
			test.no_shuffle = 1;
			while( 1 ){
					if( new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, 1, &test) < 0 ){
						break;
					}
			}
			shuffle(player);
			rfg_card_from_grave(player, selected);
		}
		else{
			spell_fizzled = 1;
			return 0;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
}

int card_servo_schematic(int player, int card, event_t event){
	/*
	Servo Schematic	|2
	Artifact
	When ~ enters the battlefield or is put into a graveyard from the battlefield, create a 1/1 colorless Servo artifact creature token.
	*/
    etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		make_servo(player, card, 1);
	}

	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		make_servo(player, card, 1);
	}

	return 0;
}

int card_shielded_aether_thief(int player, int card, event_t event){
	/*
	Shielded Aether Thief	|1|U
	Creature - Vedalken Rogue 0/4
	Flash (You may cast this spell any time you could cast an instant.)
	Whenever ~ blocks, you get |E (an energy counter).
	|T, Pay |E|E|E: Draw a card.
	*/
	if( IS_GAA_EVENT(event) ){
		if( event == EVENT_RESOLVE_ACTIVATION ){
			draw_cards(player, 1);
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, (GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 3)), NULL, NULL);
	}

	if( !is_humiliated(player, card, AL_TRIG) && blocking(player, card, event) ){
		add_energy(player, 1);
	}

	return flash(player, card, event);
}

int card_shipwreck_moray(int player, int card, event_t event){
	/*
	Shipwreck Moray	|3|U
	Creature - Fish 0/5
	When ~ enters the battlefield, you get |E|E|E|E (four energy counters).
	Pay |E: ~ gets +2/-2 until end of turn.
	*/
	etb_energy(player, card, event, 4);

	if( (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST) ){
		if( ENERGY_COUNTERS(player) ){
			if( current_turn == player && is_attacking(player, card) ){
				return generic_shade(player, card, event, 0, MANACOST0, 2, -2, 0, 0);
			}
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		pump_until_eot_merge_previous(player, card, get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card, 2, -2);
		}

	return generic_activated_ability(player, card, event, 0, MANACOST0, GVC_PLAYER_COUNTERS(PCOUNTER_ENERGY, 1), NULL, NULL);
}

int card_siege_modification(int player, int card, event_t event){
	/*
	Siege Modification	|1|R|R
	Enchantment - Aura
	Enchant creature or Vehicle
	As long as enchanted permanent is a Vehicle, it's a creature in addition to its other types.
	Enchanted creature gets +3/+0 and has first strike.
	*/
	card_instance_t *instance = get_card_instance( player, card);

	if( IS_AURA_EVENT(player, card, event) && !is_humiliated(player, card, AL_STATIC) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(is_creature_or_vehicle);

		if( event == EVENT_POWER && affect_me(instance->damage_target_player, instance->damage_target_card) && in_play(player, card))
			event_result += 3;
		if( event == EVENT_ABILITIES && affect_me(instance->damage_target_player, instance->damage_target_card) && in_play(player, card))
			event_result |= KEYWORD_FIRST_STRIKE;
		if( !has_subtype(instance->damage_target_player, instance->damage_target_card, SUBTYPE_VEHICLE) ){
			return targeted_aura_custom_prompt(player, card, event, &td, "Select target creature or Vehicle.");
		}
		return generic_animating_aura_custom_prompt(player, card, event, &td, "Select target creature or Vehicle.", 0, 0, 0, 0);
	}

	return 0;
}

int card_silkweaver_elite(int player, int card, event_t event){
	/*
	Silkweaver Elite	|2|G
	Creature - Elf Archer 2/2
	Reach (This creature can block creatures with flying.)
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, draw a card.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && revolt(player) )
		etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}

	return 0;
}

int card_skyship_plunderer(int player, int card, event_t event){
	/*
	Skyship Plunderer	|1|U
	Creature - Human Pirate 2/1
	Flying
	Whenever ~ deals combat damage to a player, for each kind of counter on target permanent or player, give that permanent or player another counter of that kind.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 0;

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER+DDBM_MUST_BE_COMBAT_DAMAGE) ){
		if( can_target(&td) && new_pick_target(&td, "Select target permanent or player.", 0, GS_LITERAL_PROMPT) ){
			card_instance_t *instance = get_card_instance(player, card);
			increment_all_counters( player, card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

static int sly_requisitioner_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SLY_REQUISITIONER ){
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
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_ARTIFACT);
				this_test.type_flag = F1_NO_TOKEN;
				count_for_gfp_ability(player, card, event, player, 0, &this_test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		make_servo(player, card, amount);

		kill_card(player, card, KILL_EXILE);
	}


	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_sly_requisitioner(int player, int card, event_t event){
	/*
	Sly Requisitioner	|4|B
	Creature - Human Artificer 2/2
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Whenever a nontoken artifact you control is put into a graveyard from the battlefield, create a 1/1 colorless Servo artifact creature token.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == sly_requisitioner_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &sly_requisitioner_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && !is_humiliated(player, card, AL_TRIG) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ARTIFACT);
		this_test.type_flag = F1_NO_TOKEN;
		count_for_gfp_ability(player, card, event, player, 0, &this_test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			make_servo(player, card, amount);
		}
	}

	return improvise(player, card, event);
}

int card_solemn_recruit(int player, int card, event_t event){
	/*
	Solemn Recruit	|1|W|W
	Creature - Dwarf Warrior 2/2
	Double strike
	Revolt - At the beginning of your end step, if a permanent you controlled left the battlefield this turn, put a +1/+1 counter on ~.
	*/
	if ( eot_revolt(player, card, event) ){
		add_counters(player, card, player, card, COUNTER_P1_P1, 1);
	}

	return 0;

}

int card_spire_of_industry(int player, int card, event_t event){
	/*
	Spire of Industry	""
	Land
	|T: Add |C to your mana pool.
	|T, Pay 1 life: Add one mana of any color to your mana pool. Activate this ability only if you control an artifact.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	int found = check_battlefield_for_subtype(player, TYPE_ARTIFACT, -1);

	if (event == EVENT_CAN_ACTIVATE && !is_humiliated(player, card, AL_MANA)){
	  if (IS_AI(player) && life[player] <= 1 && !(get_card_instance(player, card)->mana_color & COLOR_TEST_COLORLESS))
		return 0;
	}

	if (event == EVENT_ACTIVATE){
		color_test_t colors = get_card_instance(player, card)->mana_color;
		if (IS_AI(player) && (life[player] <= 1 || !found || ((colors & COLOR_TEST_COLORLESS) && !(needed_mana_colors & colors & COLOR_TEST_ANY_COLORED)))){
			produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
		}
		else{
			if (found){
			 produce_mana_tapped_all_one_color(player, card, colors, 1);
				if (chosen_colors & ~(COLOR_TEST_COLORLESS | mana_colors_added[player])){
					lose_life(player, 1);
				}
			}
			else{
				produce_mana_tapped_all_one_color(player, card, COLOR_TEST_COLORLESS, 1);
			}
		}
	}
	else if (event == EVENT_COUNT_MANA && affect_me(player, card)){
		if (CAN_TAP_FOR_MANA(player, card)){
			if (check_special_flags2(player, card, SF2_CONTAMINATION) && is_what(player, card, TYPE_LAND)){
			declare_mana_available(player, COLOR_BLACK, 1);
			}
			else{
				color_test_t colors = get_card_instance(player, card)->mana_color;
				if (IS_AI(player) && ((life[player] <= 1) | !found)){
					if (colors & COLOR_TEST_COLORLESS){
						declare_mana_available(player, COLOR_COLORLESS, 1);
					}
				}
				else{
					if( found ){
					declare_mana_available_hex(player, colors, 1);
					}
					else{
						declare_mana_available(player, COLOR_COLORLESS | mana_colors_added[player], 1);
					}
				}
			}
		}
	}
	else
	return mana_producer(player, card, event);

  return 0;
}

int card_srams_expertise(int player, int card, event_t event){
	/*
	Sram's Expertise	|2|W|W
	Sorcery
	Create three 1/1 colorless Servo artifact creature tokens.
	You may cast a card with converted mana cost 3 or less from your hand without paying its mana cost.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		make_servo(player, card, 3);
		av_free_spell(player, card, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static int is_aura_equipment_or_vehicle(int iid, intptr_t unused, int player, int card){

	if( (is_what(player, card, TYPE_ARTIFACT) && has_subtype(player, card, SUBTYPE_EQUIPMENT)) ||
		(is_what(player, card, TYPE_ENCHANTMENT) && has_subtype(player, card, SUBTYPE_AURA)) || (is_what(player, card, TYPE_ARTIFACT) && has_subtype(player, card, SUBTYPE_VEHICLE)) )
	{
		return 1;
	}

	return 0;
}

int card_sram_senior_edificer(int player, int card, event_t event){
	/*
	Sram, Senior Edificer	|1|W
	Legendary Creature - Dwarf Advisor 2/2
	Whenever you cast an Aura, Equipment, or Vehicle spell, draw a card.
	*/
	check_legend_rule(player, card, event);
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller && !is_humiliated(player, card, AL_TRIG) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.special_selection_function = &is_aura_equipment_or_vehicle;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}


	if( event == EVENT_SP_ABILITY ){ 
		draw_cards(player, 1);
	}

	return 0;

}

int card_sweatworks_brawler(int player, int card, event_t event){
	/*
	Sweatworks Brawler	|3|R
	Creature - Human Artificer 3/3
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Menace
	*/
	menace(player, card, event);

	return improvise(player, card, event);
}

int card_take_into_custody(int player, int card, event_t event){
	/*
	Take into Custody	|U
	Instant
	Tap target creature. It doesn't untap during its controller's next untap step.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			effect_frost_titan(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_tezzeret_the_schemer_emblem(int player, int card, event_t event){
	/*
	Tezzeret the Schemer Emblem	"" -issue: by the time the animation effect resolves, it's too late to declare the animated artifact as an attacker this turn.
	Emblem - Tezzeret
	At the beginning of combat on your turn, target artifact you control becomes an artifact creature with base power and toughness 5/5.
	*/

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.preferred_controller = td.allowed_controller = player;
	td.allow_cancel = 0;

	card_instance_t* inst = get_card_instance(player, card);
	inst->number_of_targets = 0;

	if( event == EVENT_CHANGE_TYPE )
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && current_turn == player && !is_humiliated(player, card, AL_TRIG) ){
		int ht = -1;
		int i;
		for(i=0;i<active_cards_count[1-player]; i++){
			if( in_play(1-player, i) && is_what(1-player, i, TYPE_CREATURE) ){
				int t = get_toughness(1-player, i);
				if(  t > ht ){
					ht = t;
				}
			}
		}
		if( in_play(player, card) && can_target(&td) ){
			if( pick_target(&td, "TARGET_ARTIFACT") ){
				turn_into_creature(player, card, inst->targets[0].player, inst->targets[0].card, 0, 5, 5);
				if( ! is_what(player, inst->targets[0].card, TYPE_CREATURE) && ! (get_card_instance(player, inst->targets[0].card)->state & STATE_SUMMON_SICK) ){
					if( do_dialog(player, player, card, -1, -1, " Attack with this artifact\n Pass", ((ht > 5)|| (my_base_value_by_id(inst->targets[0].card) > 5)) ? 2 : 1) == 0 ){
						if(check_for_special_ability (player, inst->targets[0].card, SP_KEYWORD_VIGILANCE) ){
							add_state(player, inst->targets[0].card, STATE_ATTACKING);
						}
						else{
							add_state(player, inst->targets[0].card, STATE_TAPPED | STATE_ATTACKING);
						}
					}
				}
			}
		}
	}

	return 0;
}

int card_tezzeret_the_schemer(int player, int card, event_t event){
	/*
	Tezzeret the Schemer	|2|U|B
	Planeswalker - Tezzeret (5)
	+1: Create a colorless artifact token named Etherium Cell with "|T, Sacrifice this artifact: Add one mana of any color to your mana pool."
	-2: Target creature gets +X/-X until end of turn, where X is the number of artifacts you control.
	-7: You get an emblem with "At the beginning of combat on your turn, target artifact you control becomes an artifact creature with base power and toughness 5/5."
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_TOKEN = 1,
		CHOICE_SHRINK,
		CHOICE_EMBLEM,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Etherium Cell", 					1,	5,	+1,
							"Target creature gets -X/-X", 		can_target(&td),	10,	-2,
							"Emblem", 							1,	20,	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SHRINK ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_TOKEN ){
			generate_token_by_id(player, card, CARD_ID_ETHERIUM_CELL);
		}

		if( choice == CHOICE_SHRINK && valid_target(&td) ){
			int amount = (0-count_subtype(player, TYPE_ARTIFACT, -1));
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, amount, amount);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_TEZZERET_THE_SCHEMER_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 5);
}

int card_tezzerets_betrayal(int player, int card, event_t event){
	/*
	Tezzeret's Betrayal	|3|U|B
	Sorcery
	Destroy target creature. You may search your library and/or graveyard for a card named Tezzeret, Master of Metal, reveal it, and put it into your hand.
	  If you search your library this way, shuffle it.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_abilities = 0;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card named Tezzeret, Master of Metal.");
			test.id = CARD_ID_TEZZERET_MASTER_OF_METAL;

			int result = -1;
			if( new_special_count_grave(player, &test) )
				result = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
			if( result < 0 )
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_tezzerets_simulacrum(int player, int card, event_t event){
	/*
	Tezzeret's Simulacrum	|3
	Artifact Creature - Golem 2/3
	|T: Target opponent loses 1 life. If you control a Tezzeret planeswalker, that player loses 3 life instead.
	*/

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int found = 0;
		int c = active_cards_count[player]-1;
		while( c > -1 ){
				if( in_play(player, c) ){
					if( is_planeswalker(player, c) && has_subtype(player, c, SUBTYPE_TEZZERET) ){
						found =1;
						break;
					}
				}
				c--;
		}
		if (found)
			lose_life(1-player, 3);
		else
			lose_life(1-player, 1);
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, &td, "TARGET_PLAYER") ;
}

int card_tezzerets_touch(int player, int card, event_t event){
	/*
	Tezzeret's Touch	|1|U|B
	Enchantment - Aura
	Enchant artifact
	Enchanted artifact is a creature with base power and toughness 5/5 in addition to its other types.
	When enchanted artifact is put into a graveyard, return that card to its owner's hand.
	*/
	if( attached_creature_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t* instance = get_card_instance(player, card);
		int owner, position;
		if ( find_in_owners_graveyard(get_owner(instance->damage_target_player, instance->damage_target_card), instance->damage_target_card, &owner, &position )){
			int iid = get_grave(owner)[position];
			obliterate_card_in_grave(owner, position);
			add_card_to_hand(owner, iid);
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.preferred_controller = player;

	return generic_animating_aura(player, card, event, &td, "TARGET_ARTIFACT", 5, 5, 0, 0);
}

int card_tezzeret_master_of_metal(int player, int card, event_t event){
	/*
	Tezzeret, Master of Metal	|4|U|B
	Planeswalker - Tezzeret (5)
	+1: Reveal cards from the top of your library until you reveal an artifact card.
	    Put that card into your hand and the rest on the bottom of your library in a random order.
	-3: Target opponent loses life equal to the number of artifacts you control.
	-8: Gain control of all artifacts and creatures target opponent controls.
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td_art;
	default_target_definition(player, card, &td_art, TYPE_ARTIFACT);

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_LIFE_LOSS,
		CHOICE_CONTROL_FREAK,
	};

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;
		instance->targets[0].player = instance->targets[0].card = -1;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
					"Reveal until you get an artifact", 			1, 						5, 												+1,
					"Target opponent loses life", 					can_target(&td_player),	target_available(player, card, &td_art)*2, 		-3,
					"Gain control of all artifacts and creatures", 	can_target(&td_player), count_permanents_by_type(1-player, TYPE_CREATURE|TYPE_ARTIFACT)*2,	-8);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_LIFE_LOSS || choice == CHOICE_CONTROL_FREAK ){
				pick_target(&td_player, "TARGET_PLAYER");
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_REVEAL ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ARTIFACT);
			reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_ADD_TEST_TO_HAND | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
		}

		if( choice == CHOICE_LIFE_LOSS ){
			if( instance->targets[0].player > -1 ){
				int amount = target_available(player, card, &td_art);
				lose_life(instance->targets[0].player, amount);
			}
		}

		if( choice == CHOICE_CONTROL_FREAK ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ARTIFACT|TYPE_CREATURE);
			new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_GAIN_CONTROL);
		}

	}
	return planeswalker(player, card, event, 5);
}

int card_thopter_arrest(int player, int card, event_t event){
	/*
	Thopter Arrest	|2|W
	Enchantment
	When ~ enters the battlefield, exile target artifact or creature an opponent controls until ~ leaves the battlefield.
	*/

	return_from_oblivion(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance( player, card );

		if( can_target(&td) &&
			new_pick_target(&td, "Select target creature or artifact an opponent controls.", 0, GS_LITERAL_PROMPT) )
		{
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

int card_treasure_keeper(int player, int card, event_t event){
	/*
	Treasure Keeper	|4
	Artifact Creature - Construct 3/3
	When ~ dies, reveal cards from the top of your library until you reveal a nonland card with converted mana cost 3 or less.
	   You may cast that card without paying its mana cost. Put all revealed cards not cast this way on the bottom of your library in a random order.
	*/
	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = DOESNT_MATCH;
		this_test.cmc = 4;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		reveal_card_until_you_reveal_test(player, player, &this_test, RCUYRT_PLAY_SPELL_FOR_FREE | RCUYRT_PUT_REST_ON_BOTTOM_RANDOM);
	}

	return 0;

}

int card_trophy_mage(int player, int card, event_t event){
	/*
	Trophy Mage	|2|U
	Creature - Human Wizard 2/2
	When ~ enters the battlefield, you may search your library for an artifact card with converted mana cost 3, reveal it, put it into your hand, then shuffle your library.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card with CMC 3");
		this_test.cmc = 3;
		this_test.cmc_flag = MATCH;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return 0;
}

int card_unbridled_growth(int player, int card, event_t event){
	/*
	Unbridled Growth	|G
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: Add one mana of any color to your mana pool."
	Sacrifice ~: Draw a card.
	*/

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_CAN_ACTIVATE ){
			if( generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL) ){
				return 1;
			}
			return mana_producer(p, c, event);
		}

		if( event == EVENT_ACTIVATE ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_DISPLAY_FOR_AI,
							"Add one mana of any color",	(!is_tapped(p, c) && !is_animated_and_sick(p, c)), 5,
							"Sacrifice and draw",		can_sacrifice_this_as_cost(player, card), get_colors_of_mana_land_could_produce_ignoring_costs(player, card) > (hand_count[player] - 3) ? 8 : 3);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == 1 ){
				produce_mana_tapped_all_one_color(p, c, COLOR_TEST_ANY_COLORED, 1);
				if (cancel != 1){
					// tap_card() would do this, but clear tapped_for_mana_color first.
					dispatch_event(p, c, EVENT_TAP_CARD);
				}
			}
			if( choice == 2){
				return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
			}
		}
		if(event == EVENT_RESOLVE_ACTIVATION && instance->info_slot == 2){
			draw_cards(player, 1);
			return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
		}
		if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
			if( mana_producer(p, c, EVENT_CAN_ACTIVATE) ){
				declare_mana_available_hex(p, COLOR_TEST_ANY_COLORED, 1);
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return targeted_aura(player, card, event, &td, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		ai_modifier+=100;
		new_pick_target(&td, "Select target land.", 0, 1 | GS_LITERAL_PROMPT);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		return targeted_aura(player, card, event, &td, NULL);
	}

	return 0;
}

int card_universal_solvent(int player, int card, event_t event){
	/*
	Universal Solvent	|1
	Artifact
	|7, |T, Sacrifice ~: Destroy target permanent.
	*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_X(7), 0, &td, "TARGET_PERMANENT");
}

int card_untethered_express(int player, int card, event_t event){
	/*
	Untethered Express	|4
	Artifact - Vehicle 4/4
	Trample
	Whenever ~ attacks, put a +1/+1 counter on it.
	Crew 1 (Tap any number of creatures you control with total power 1 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if ( event == EVENT_DAT_ABILITY) 
	{
		add_1_1_counter(player, card, player, card);
	}

	return vehicle(player, card, event, 1);
}

int card_vengeful_rebel(int player, int card, event_t event){
	/*
	Vengeful Rebel	|2|B
	Creature - Aetherborn Warrior 3/2
	Revolt - When ~ enters the battlefield, if a permanent you controlled left the battlefield this turn, target creature an opponent controls gets -3/-3 until end of turn.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_CREATURE);
	  td.allowed_controller = 1-player;
	  td.allow_cancel = 0;

	  if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS") && revolt(player) )
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  pump_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, -3,-3);
		}
	}

  return 0;
}

int card_verdant_automaton(int player, int card, event_t event){
	/*
	Verdant Automaton	|2
	Artifact Creature - Construct 1/2
	|3|G: Put a +1/+1 counter on ~.
	*/

	if( event == (EVENT_CAN_ACTIVATE | EVENT_ACTIVATE) ){
		return generic_shade(player, card, event, 0, MANACOST_XG(3, 1), 1, 1, 0, 0);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		add_counter(player, card, instance->parent_controller, instance->parent_card, COUNTER_P1_P1);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XG(3, 1), 0, 0, 0);
}

int card_walking_ballista(int player, int card, event_t event){
	/* Walking Ballista	|X|X 200f845
	 * Artifact Creature - Construct 0/0
	 * ~ enters the battlefield with X +1/+1 counters on it.
	 * |4: Put a +1/+1 counter on ~.
	 * Remove a +1/+1 counter from ~: It deals 1 damage to any target. */
	card_instance_t* inst = get_card_instance(player, card);

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			inst->info_slot = 0;
			set_special_flags2(player, card, SF2_X_SPELL);
			#ifdef MANALINKEH_STATIC
      inst->info_slot = charge_mana_for_x_spell(player, card, 2);
#else
      int doublemana = charge_mana_for_double_x(player, COLOR_ARTIFACT);
			if( spell_fizzled != 1 ){
				int diff = true_get_updated_casting_cost(player, card, -1, event, -1);
				doublemana -= diff;
				inst->info_slot = doublemana/2;
		    }
#endif
		}
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, inst->info_slot);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	enum{
		CHOICE_P1_P1 = 1,
		CHOICE_PING
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_shade(player, card, event, 0, MANACOST_X(4), 1, 1, 0, 0) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_1_1_COUNTER | GAA_CAN_TARGET, MANACOST0, 0, &td1, "TARGET_ANY") ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		int ab1 = generic_shade(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(4), 1, 1, 0, 0);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_1_1_COUNTER | GAA_CAN_TARGET, MANACOST0, 0, &td1, "TARGET_ANY");

		int choice = DIALOG(player, card, EVENT_CAST_SPELL, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Add a +1/+1 Counter", 	ab1, (current_phase == PHASE_AFTER_BLOCKING) ? 10 : 1,
							"Ping Target", 		ab2, 5);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_P1_P1 ){
			return generic_shade(player, card, event, 0, MANACOST_X(4), 1, 1, 0, 0);
		}
		if( choice == CHOICE_PING ){
			return generic_activated_ability(player, card, event, GAA_1_1_COUNTER | GAA_CAN_TARGET, MANACOST0, 0, &td1, "TARGET_ANY");
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION){
		if (inst->info_slot == CHOICE_P1_P1){
			add_1_1_counter(player, card, inst->parent_controller, inst->parent_card);
		}
		if( inst->info_slot == CHOICE_PING && valid_target(&td1) ){
				damage_target0(player, card, 1);
		}
	}

	return 0;

}

int card_watchful_automaton(int player, int card, event_t event){
	/*
	Watchful Automaton	|3
	Artifact Creature - Construct 2/2
	|2|U: Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
	*/

	if( event == EVENT_RESOLVE_ACTIVATION ){
		scry(player, 1);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 1), 0, NULL, NULL);
}

int card_welder_automaton(int player, int card, event_t event){
	/*
	Welder Automaton	|2
	Artifact Creature - Construct 2/1
	|3|R: ~ deals 1 damage to each opponent.
	*/

	if( event == EVENT_RESOLVE_ACTIVATION ){
		damage_player(1-player, 1, player, card);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XR(3, 1), 0, NULL, NULL);
}

int card_weldfast_engineer(int player, int card, event_t event){
	/*
	Weldfast Engineer	|1|B|R
	Creature - Human Artificer 3/3
	At the beginning of combat on your turn, target artifact creature you control gets +2/+0 until end of turn.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_ARTIFACT_CREATURE;
	td.preferred_controller = td.allowed_controller = player;
	td.allow_cancel = 0;

	if( event == EVENT_CHANGE_TYPE && !is_humiliated(player, card, AL_TRIG) )
		event_flags |= EA_FORCE_ATTACK;

	if ( event == EVENT_MUST_ATTACK && current_turn == player && !is_humiliated(player, card, AL_TRIG) && can_target(&td) && new_pick_target(&td, "Select target artifact creature you control", 0, GS_LITERAL_PROMPT) ){
		pump_until_eot(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, 2, 0);
	}

	return 0;
}

int card_whir_of_invention(int player, int card, event_t event){
	/*
	Whir of Invention	|X|U|U|U
	Instant
	Improvise (Your artifacts can help cast this spell. Each artifact you tap after you're done activating mana abilities pays for |1.)
	Search your library for an artifact card with converted mana cost X or less, put it onto the battlefield, then shuffle your library.
	*/
	if( ! IS_GS_EVENT(player, card, event) )
	return improvise(player, card, event);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		improvise(player, card, event);
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t td;
		default_test_definition(&td, TYPE_ARTIFACT);
		scnprintf(td.message, 100, "Select an artifact card with CMC %d or less.", get_card_instance(player, card)->info_slot);
		td.cmc = get_card_instance(player, card)->info_slot + 1;
		td.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &td);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
}

int card_wrangle(int player, int card, event_t event){
	/*
	Wrangle	|1|R
	Sorcery
	Gain control of target creature with power 4 or less until end of turn. Untap that creature. It gains haste until end of turn.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = 1-player;
	td.power_requirement = 4 | TARGET_PT_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}


	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature with power 4 or less", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier_for_act_of_treason(player, card);
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			effect_act_of_treason( player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
}

int card_yahennis_expertise(int player, int card, event_t event){
	/*
	Yahenni's Expertise	|2|B|B
	Sorcery
	All creatures get -3/-3 until end of turn.
	You may cast a card with converted mana cost 3 or less from your hand without paying its mana cost.
	*/
	if (event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, ANYBODY, -1, -3, -3, 0, 0);
		av_free_spell(player, card, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

int card_yahenni_undying_partisan(int player, int card, event_t event){
	/*
	Yahenni, Undying Partisan	|2|B
	Legendary Creature - Aetherborn Vampire 2/2
	Haste
	Whenever a creature an opponent controls dies, put a +1/+1 counter on ~.
	Sacrifice another creature: ~ gains indestructible until end of turn.
	*/
	check_legend_rule(player, card, event);
	haste(player, card, event);

	count_for_gfp_ability(player, card, event, 1-player, TYPE_CREATURE, NULL);
	int num;
	for (num = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY); num > 0; --num){
		add_1_1_counter(player, card, player, card);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card,
								0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}
	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_NOT_ME_AS_TARGET, MANACOST0, 0, NULL, NULL);
}
