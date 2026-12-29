#include "manalink.h"

//enrage = 	if( damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) )

static void ascend(int player, int card, event_t event){

	if(
	(
		(event == EVENT_STATIC_EFFECTS && is_what(player, card, TYPE_PERMANENT)) ||
		(event == EVENT_RESOLVE_SPELL && is_what(player, card, TYPE_SPELL))
	)
	&& count_permanents_by_type(player, TYPE_PERMANENT) >= 10
	){
		int i, found = 0;
		for(i=0; i<active_cards_count[player]; i++){
			if( in_play(player, i) && get_id(player, i) == CARD_ID_THE_CITYS_BLESSING ){
				found = 1;
			}
		}
		if( !found)
			generate_reserved_token_by_id(player, CARD_ID_THE_CITYS_BLESSING);
	}
}

static int has_the_citys_blessing(int player){
	int i;
	for(i=0; i<active_cards_count[player]; i++){
		if( in_play(player, i) && get_id(player, i) == CARD_ID_THE_CITYS_BLESSING ){
			return i;
		}
	}
	return 0;
}

/*********
 * White *
 *********/

int card_baffling_end(int player, int card, event_t event){
	/* Baffling End	|1|W
	 * Enchantment
	 * When ~ enters the battlefield, exile target creature an opponent controls with converted mana cost 3 or less.
	 * When ~ leaves the battlefield, target opponent creates a 3/3 |Sgreen Dinosaur creature token with trample. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
		td.extra = 3;
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "Select target creature an opponent controls with converted mana cost 3 or less.", 0, GS_LITERAL_PROMPT) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
	}

	leaves_play(player, card, event, 1, 1);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		target_opponent(player, card);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_DINOSAUR, &token);
		token.t_player = instance->targets[0].player;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

	/* Bishop of Binding	|3|W
	 * Creature - Vampire Cleric 1/1
	 * When ~ enters the battlefield, exile target creature an opponent controls until ~ leaves the battlefield.
	 * Whenever ~ attacks, target Vampire gets +X/+X until end of turn, where X is the power of the exiled card. */

	/* Blazing Hope	|W
	 * Instant
	 * Exile target creature with power greater than or equal to your life total. */

	/* Cleansing Ray	|1|W
	 * Sorcery
	 * Choose one -
	 * * Destroy target Vampire.
	 * * Destroy target enchantment. */

	// Divine Verdict - reprint from Magic 2010

	/* Everdawn Champion	|1|W|W => 0x20085c2 card_guard_gomazoa
	 * Creature - Human Soldier 2/2
	 * Prevent all combat damage that would be dealt to ~. */

	/* Exultant Skymarcher	|1|W|W => 0x401000 vanilla
	 * Creature - Vampire Soldier 2/3
	 * Flying */

	/* Famished Paladin	|1|W  (== Lurking Roper from Adventures in the Forgotten Realms, but that's not in)
	 * Creature - Vampire Knight 3/3
	 * ~ doesn't untap during your untap step.
	 * Whenever you gain life, untap ~. */

int card_forerunner_of_the_legion(int player, int card, event_t event){
	/* Forerunner of the Legion	|2|W
	 * Creature - Vampire Knight 2/2
	 * When ~ enters the battlefield, you may search your library for a Vampire card, reveal it, then shuffle your library and put that card on top of it.
	 * Whenever another Vampire enters the battlefield under your control, target creature gets +1/+1 until end of turn. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_VAMPIRE;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if (event == EVENT_ETB_ABILITY){
		if( trigger_cause_controller == player && trigger_cause == card ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a Vampire card.");
			test.subtype = SUBTYPE_VAMPIRE;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
		}
		else{
			card_instance_t* instance = get_card_instance(player, card);
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;
			td.allow_cancel = 0;

			if (can_target(&td) && pick_target(&td, "TARGET_CREATURE"))
				pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card, 1, 1);

			instance->number_of_targets = 0;
			cancel = 0;
		}
	}

	return 0;
}

	/* Imperial Ceratops	|4|W
	 * Creature - Dinosaur 3/5
	 * Enrage - Whenever ~ is dealt damage, you gain 2 life. */

	// Legion Conquistador - reprint from Ixalan

	/* Luminous Bonds	|2|W --> Pacifism
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature can't attack or block. */

	/* Majestic Heliopterus	|3|W
	 * Creature - Dinosaur 2/2
	 * Flying
	 * Whenever ~ attacks, another target Dinosaur you control gains flying until end of turn. */

	/* Martyr of Dusk	|1|W
	 * Creature - Vampire Soldier 2/1
	 * When ~ dies, create a 1/1 |Swhite Vampire creature token with lifelink. */

	/* Moment of Triumph	|W
	 * Instant
	 * Target creature gets +2/+2 until end of turn. You gain 2 life. */

	/* Paladin of Atonement	|1|W
	 * Creature - Vampire Knight 1/1
	 * At the beginning of each upkeep, if you lost life last turn, put a +1/+1 counter on ~.
	 * When ~ dies, you gain life equal to its toughness. */

int card_pride_of_conquerors(int player, int card, event_t event){
	/* Pride of Conquerors	|1|W
	 * Instant
	 * Ascend
	 * Creatures you control get +1/+1 until end of turn. If you have the city's blessing, those creatures get +2/+2 until end of turn instead. */
	if (event == EVENT_RESOLVE_SPELL){
		ascend(player, card, event);
		int pt = has_the_citys_blessing(player) ? 2 : 1;
		pump_creatures_until_eot_merge_pt(player, card, player, pt, pt, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_radiant_destiny(int player, int card, event_t event){
	/* Radiant Destiny	|2|W
	 * Enchantment
	 * Ascend
	 * As ~ enters the battlefield, choose a creature type.
	 * Creatures you control of the chosen type get +1/+1. As long as you have the city's blessing, they also have vigilance. */

	ascend(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		if( player == AI ){
			state_untargettable(player, card, 1);
		}
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
		if( player == AI ){
			state_untargettable(player, card, 0);
		}
	}

	if(	in_play(player, card) && (event == EVENT_ABILITIES || event == EVENT_POWER || event == EVENT_TOUGHNESS) &&
		affected_card_controller == player && has_creature_type(player, affected_card, get_card_instance(player, card)->info_slot)
	  ){
		switch( event ){
				case EVENT_POWER:
				case EVENT_TOUGHNESS:
					event_result++;
					break;
				case EVENT_ABILITIES:
					if( has_the_citys_blessing(player)){
						vigilance(player, affected_card, event);
					}
					break;
				default:
					break;
		}
	}

	return global_enchantment(player, card, event);
}

// Raptor Companion - reprint from Ixalan

	/* Sanguine Glorifier	|3|W => 0x200e9b8 card_stromkirk_mentor
	 * Creature - Vampire Cleric 3/3
	 * When ~ enters the battlefield, put a +1/+1 counter on another target Vampire you control. */

int card_skymarcher_aspirant(int player, int card, event_t event){
	/* Skymarcher Aspirant	|W
	 * Creature - Vampire Soldier 2/1
	 * Ascend
	 * ~ has flying as long as you have the city's blessing. */
	ascend(player, card, event);
	if( event == EVENT_ABILITIES && affect_me(player, card) && has_the_citys_blessing(player) && !(is_humiliated(player, card, AL_STATIC)) )
		event_result |= KEYWORD_FLYING;
	return 0;
}

int not_marked(int iid, intptr_t markedptr, int player, int card);
int card_slaughter_the_strong(int player, int card, event_t event){
	/* Slaughter the Strong	|1|W|W
	 * Sorcery
	 * Each player chooses any number of creatures they control with total power 4 or less, then sacrifices all other creatures they control. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		char marked[2][151];
		memset(marked, 0, sizeof(marked));
		APNAP(p, {
			int max_pow = 4;
			while( max_pow > 0 ){
				target_definition_t td;
				default_target_definition(player, card, &td, TYPE_CREATURE);
				td.power_requirement = max_pow | TARGET_PT_LESSER_OR_EQUAL;
				td.allowed_controller = p;
				td.preferred_controller = p;
				td.who_chooses = p;
				td.allow_cancel = 2;
				td.illegal_abilities = 0;

				char msg[100];
				scnprintf(msg, 100, "Select a creature card with pow %d or less.", max_pow);

				if (can_target(&td) &&  new_pick_target(&td, msg, 0, GS_LITERAL_PROMPT)){
					marked[instance->targets[0].player][instance->targets[0].card] = 1;
					card_instance_t* aff = get_card_instance(instance->targets[0].player, instance->targets[0].card);
					aff->state |= STATE_CANNOT_TARGET;
					max_pow -= get_power(instance->targets[0].player, instance->targets[0].card);
				}
				else
					break;
			}

			int c;
			for (c = 0; c < active_cards_count[p]; ++c){
				if (marked[p][c]){
					// In particular, don't leave the cannot-target markers in place while sacrificing, or they interfere with leave-play triggers
					get_card_instance(p, c)->state &= ~(STATE_CANNOT_TARGET);
				}
			}
		});
		APNAP(p, {
			if( can_sacrifice(player, p, 1, TYPE_CREATURE, 0) ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				this_test.special_selection_function = &not_marked;
				this_test.value_for_special_selection_function = (intptr_t)(marked);
				new_manipulate_all(player, card, p, &this_test, ACT_KILL_SACRIFICE);
			}
		});
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_snubhorn_sentry(int player, int card, event_t event){
	/* Snubhorn Sentry	|W
	 * Creature - Dinosaur 0/3
	 * Ascend
	 * ~ gets +3/+0 as long as you have the city's blessing. */
	ascend(player, card, event);
	if( event == EVENT_POWER && affect_me(player, card) && has_the_citys_blessing(player) && !(is_humiliated(player, card, AL_STATIC)))
		event_result += 3;
	return 0;
}

	/* Sphinx's Decree	|1|W
	 * Sorcery
	 * Each opponent can't cast instant or sorcery spells during that player's next turn. */

	/* Squire's Devotion	|2|W
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +1/+1 and has lifelink.
	 * When ~ enters the battlefield, create a 1/1 |Swhite Vampire creature token with lifelink. */

	/* Sun Sentinel	|1|W => 0x200c122 card_serra_angel
	 * Creature - Human Soldier 2/2
	 * Vigilance */

	/* Sun-Crested Pterodon	|4|W
	 * Creature - Dinosaur 2/5
	 * Flying
	 * ~ has vigilance as long as you control another Dinosaur. */

int card_temple_altisaur(int player, int card, event_t event){
	/* Temple Altisaur	|4|W
	 * Creature - Dinosaur 3/4
	 * If a source would deal damage to another Dinosaur you control, prevent all but 1 of that damage. */
	if( event == EVENT_PREVENT_DAMAGE ){
		card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_player > -1 && damage->damage_target_card > -1 &&
				damage->damage_target_player == player &&
				damage->damage_target_card != card &&
				has_subtype(damage->damage_target_player, damage->damage_target_card, SUBTYPE_DINOSAUR) &&
				damage->info_slot > 1
			){
				int amount = damage->info_slot-1;
				prevent_damage(affected_card_controller, affected_card, amount);
			}
		}
	}

	return 0;
}

int card_trapjaw_tyrant(int player, int card, event_t event){
	/* Trapjaw Tyrant	|3|W|W
	 * Creature - Dinosaur 5/5
	 * Enrage - Whenever ~ is dealt damage, exile target creature an opponent controls until ~ leaves the battlefield. */

	return_from_oblivion(player, card, event);

	if( !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			obliviation(player, card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

int card_zetalpa_primal_dawn(int player, int card, event_t event){
	/* Zetalpa, Primal Dawn	|6|W|W
	 * Legendary Creature - Elder Dinosaur 4/8
	 * Flying, double strike, vigilance, trample, indestructible */

	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	indestructible(player, card, event);

	return 0;
}

/********
 * Blue *
 ********/

	/* Admiral's Order	|1|U|U
	 * Instant
	 * Raid - If you attacked with a creature this turn, you may pay |U rather than pay this spell's mana cost.
	 * Counter target spell. */

	/* Aquatic Incursion	|3|U
	 * Enchantment
	 * When ~ enters the battlefield, create two 1/1 |Sblue Merfolk creature tokens with hexproof.
	 * |3|U: Target Merfolk can't be blocked this turn. */

	/* Crafty Cutpurse	|3|U
	 * Creature - Human Pirate 2/2
	 * Flash
	 * When ~ enters the battlefield, each token that would be created under an opponent's control this turn is created under your control instead. */

	/* Crashing Tide	|2|U
	 * Sorcery
	 * ~ has flash as long as you control a Merfolk.
	 * Return target creature to its owner's hand.
	 * Draw a card. */

int card_curious_obsession(int player, int card, event_t event){
	/* Curious Obsession	|U
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +1/+1 and has "Whenever this creature deals combat damage to a player, you may draw a card."
	 * At the beginning of your end step, if you didn't attack with a creature this turn, sacrifice ~. */

	if( ! is_humiliated(player, card, AL_TRIG) && get_card_instance(player, card)->damage_target_player > -1 ){
		if (attached_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER|DDBM_REPORT_DAMAGE_DEALT|RESOLVE_TRIGGER_AI(player))){
			draw_cards(player, 1);
		}
	}

	if( current_turn == player && eot_trigger(player, card, event) ){
		if( !(get_trap_condition(player, TRAP_RAID)) )
			kill_card(player, card, KILL_SACRIFICE);
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	return generic_aura(player, card, event, player, 1, 1, 0, 0, 0, 0, 0);
}

	/* Deadeye Rig-Hauler	|3|U
	 * Creature - Human Pirate 3/2
	 * Raid - When ~ enters the battlefield, if you attacked with a creature this turn, you may return target creature to its owner's hand. */

	/* Expel from Orazca	|1|U
	 * Instant
	 * Ascend
	 * Return target nonland permanent to its owner's hand. If you have the city's blessing, you may put that permanent on top of its owner's library instead. */

int card_flood_of_recollection(int player, int card, event_t event){
	/* Flood of Recollection	|U|U
	 * Sorcery
	 * Return target instant or sorcery card from your graveyard to your hand. Exile ~. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_SPELL, "Select a instant or sorcery spell.");

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

	/* Hornswoggle	|2|U
	 * Instant
	 * Counter target creature spell. You create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Induced Amnesia	|2|U
	 * Enchantment
	 * When ~ enters the battlefield, target player exiles all cards from their hand face down, then draws that many cards.
	 * When ~ is put into a graveyard from the battlefield, return the exiled cards to their owner's hand. */

int card_kitesail_corsair(int player, int card, event_t event){
	/* Kitesail Corsair	|1|U
	 * Creature - Human Pirate 2/1
	 * ~ has flying as long as it's attacking. */

	if(event == EVENT_ABILITIES && affect_me(player, card) && in_play(player, card) && is_attacking(player, card)
	   && !is_humiliated(player, card, AL_STATIC)){
		event_result |= KEYWORD_FLYING;
	}
	return 0;
}

	/* Kumena's Awakening	|2|U|U
	 * Enchantment
	 * Ascend
	 * At the beginning of your upkeep, each player draws a card. If you have the city's blessing, instead only you draw a card. */

	/* Mist-Cloaked Herald	|U --> Latch Seeker
	 * Creature - Merfolk Warrior 1/1
	 * ~ can't be blocked. */

// Negate - reprint from Morningtide
int card_nezahal_primal_tide(int player, int card, event_t event){
	/* Nezahal, Primal Tide	|5|U|U
	 * Legendary Creature - Elder Dinosaur 7/7
	 * ~ can't be countered.
	 * You have no maximum hand size.
	 * Whenever an opponent casts a noncreature spell, draw a card.
	 * Discard three cards: Exile ~. Return it to the battlefield tapped under its owner's control at the beginning of the next end step. */

	check_legend_rule(player, card, event);
	cannot_be_countered(player, card, event);

	if (event == EVENT_MAX_HAND_SIZE && current_turn == player && ! is_humiliated(player, card, AL_STATIC)){
		event_result = 1000;
	}

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = DOESNT_MATCH;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);	
	}

	if( event == EVENT_SP_ABILITY )
		draw_a_card(player);

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 2 ){
		return generic_activated_ability(player, card, event, 0, MANACOST0, 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			new_multidiscard(player, 3, 0, player);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(instance->parent_controller, instance->parent_card) ){
			remove_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card);
		}
	}

	return 0;
}

	/* Release to the Wind	|2|U
	 * Instant
	 * Exile target nonland permanent. For as long as that card remains exiled, its owner may cast it without paying its mana cost. */

	/* River Darter	|2|U
	 * Creature - Merfolk Warrior 2/3
	 * ~ can't be blocked by Dinosaurs. */

	/* Riverwise Augur	|3|U
	 * Creature - Merfolk Wizard 2/2
	 * When ~ enters the battlefield, draw three cards, then put two cards from your hand on top of your library in any order. */

	// Sailor of Means - reprint from Ixalan

	/* Sea Legs	|U
	 * Enchantment - Aura
	 * Flash
	 * Enchant creature
	 * Enchanted creature gets +0/+2 as long as it's a Pirate. Otherwise, it gets -2/-0. */

	/* Seafloor Oracle	|2|U|U
	 * Creature - Merfolk Wizard 2/3
	 * Whenever a Merfolk you control deals combat damage to a player, draw a card. */

	/* Secrets of the Golden City	|1|U|U
	 * Sorcery
	 * Ascend
	 * Draw two cards. If you have the city's blessing, draw three cards instead. */

	// Silvergill Adept - reprint from Lorwyn

	/* Siren Reaver	|3|U
	 * Creature - Siren Pirate 3/2
	 * Raid - This spell costs |1 less to cast if you attacked with a creature this turn.
	 * Flying */

	/* Slippery Scoundrel	|2|U
	 * Creature - Human Pirate 2/2
	 * Ascend
	 * As long as you have the city's blessing, ~ has hexproof and can't be blocked. */

	/* Soul of the Rapids	|3|U|U => 0x2004021 card_aven_fleetwing
	 * Creature - Elemental 3/2
	 * Flying
	 * Hexproof */

	/* Spire Winder	|3|U
	 * Creature - Snake 2/3
	 * Flying
	 * Ascend
	 * ~ gets +1/+1 as long as you have the city's blessing. */

	/* Sworn Guardian	|1|U
	 * Creature - Merfolk Warrior 1/3 */

int card_timestream_navigator(int player, int card, event_t event){
	/* Timestream Navigator	|1|U
	 * Creature - Human Pirate Wizard 1/1
	 * Ascend
	 * |2|U|U, |T, Put ~ on the bottom of its owner's library: Take an extra turn after this one. Activate this ability only if you have the city's blessing. */

	ascend(player, card, event);

	if( !IS_GAA_EVENT(event) || !has_the_citys_blessing(player))
		return 0;

	if( event == EVENT_ACTIVATE ){
		deck_ptr[player][count_deck(player)] = get_original_internal_card_id(player, card);
		obliterate_card(player, card);
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(2,2), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		time_walk_effect(get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card);


	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(2,2), 0, NULL, NULL);
}

int card_warkite_marauder(int player, int card, event_t event){
	/* Warkite Marauder	|1|U
	 * Creature - Human Pirate 2/1
	 * Flying
	 * Whenever ~ attacks, target creature defending player controls loses all abilities and has base power and toughness 0/1 until end of turn. */
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-current_turn;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS") ){
			test_definition_t hc;
			default_test_definition(&hc, TYPE_CREATURE);
			hc.power = 0;
			hc.toughness = 1;
			humiliate_and_set_pt_abilities(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card, HUMILIATE_UNTIL_EOT, &hc);
		}
	}
	return 0;
}

	/* Waterknot	|1|U|U => 0x200485f card_claustrophobia
	 * Enchantment - Aura
	 * Enchant creature
	 * When ~ enters the battlefield, tap enchanted creature.
	 * Enchanted creature doesn't untap during its controller's untap step. */

/*********
 * Black *
 ********/

	/* Arterial Flow	|1|B|B
	 * Sorcery
	 * Each opponent discards two cards. If you control a Vampire, each opponent loses 2 life and you gain 2 life. */

	/* Canal Monitor	|4|B
	 * Creature - Lizard 5/3 */

int card_champion_of_dusk(int player, int card, event_t event){
	/* Champion of Dusk	|3|B|B
	 * Creature - Vampire Knight 4/4
	 * When ~ enters the battlefield, you draw X cards and you lose X life, where X is the number of Vampires you control. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int amount =  count_subtype(player, -1, SUBTYPE_VAMPIRE);
		lose_life(player, amount);
		draw_cards(player, amount);
	}

	return 0;
}

	/* Dark Inquiry	|2|B
	 * Sorcery
	 * Target opponent reveals their hand. You choose a nonland card from it. That player discards that card. */

	/* Dead Man's Chest	|1|B
	 * Enchantment - Aura
	 * Enchant creature an opponent controls
	 * When enchanted creature dies, exile cards equal to its power from the top of its owner's library. You may cast nonland cards from among them for as long as they remain exiled, and you may spend mana as though it were mana of any type to cast those spells. */

	/* Dinosaur Hunter	|1|B
	 * Creature - Human Pirate 2/2
	 * Whenever ~ deals damage to a Dinosaur, destroy that creature. */

	/* Dire Fleet Poisoner	|1|B
	 * Creature - Human Pirate 2/2
	 * Flash
	 * Deathtouch
	 * When ~ enters the battlefield, target attacking Pirate you control gets +1/+1 and gains deathtouch until end of turn. */

	/* Dusk Charger	|3|B
	 * Creature - Horse 3/3
	 * Ascend
	 * ~ gets +2/+2 as long as you have the city's blessing. */

	/* Dusk Legion Zealot	|1|B --> Phyrexian Rager
	 * Creature - Vampire Soldier 1/1
	 * When ~ enters the battlefield, you draw a card and you lose 1 life. */

	/* Fathom Fleet Boarder	|2|B
	 * Creature - Orc Pirate 3/3
	 * When ~ enters the battlefield, you lose 2 life unless you control another Pirate. */

int card_forerunner_of_the_coalition(int player, int card, event_t event){
	/* Forerunner of the Coalition	|2|B
	 * Creature - Human Pirate 2/2
	 * When ~ enters the battlefield, you may search your library for a Pirate card, reveal it, then shuffle your library and put that card on top of it.
	 * Whenever another Pirate enters the battlefield under your control, each opponent loses 1 life. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_PIRATE;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if (event == EVENT_ETB_ABILITY ){
		if( trigger_cause_controller == player && trigger_cause == card ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a Pirate card.");
			test.subtype = SUBTYPE_PIRATE;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
		}
		else
			lose_life(1-player, 1);
	}

	return 0;
}

int card_golden_demise(int player, int card, event_t event){
	/* Golden Demise	|1|B|B
	 * Sorcery
	 * Ascend
	 * All creatures get -2/-2 until end of turn. If you have the city's blessing, instead only creatures your opponents control get -2/-2 until end of turn. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		ascend(player, card, event);
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		int p = has_the_citys_blessing(player) ? 1-player : ANYBODY;
		pump_creatures_until_eot(player, card, p, 0, -2, -2, 0, 0, NULL);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Grasping Scoundrel	|B
	 * Creature - Human Pirate 1/1
	 * ~ gets +1/+0 as long as it's attacking. */

	/* Gruesome Fate	|2|B
	 * Sorcery
	 * Each opponent loses 1 life for each creature you control. */

	/* Impale	|2|B|B => 0x20067ea card_murder2
	 * Sorcery
	 * Destroy target creature. */

int card_masterminds_acquisition(int player, int card, event_t event){
	/* Mastermind's Acquisition	|2|B|B
	 * Sorcery
	 * Choose one -
	 * * Search your library for a card, put it into your hand, then shuffle your library.
	 * * Choose a card you own from outside the game and put it into your hand. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_TUTOR = 1,
		CHOICE_WISH,
	};


	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(	(event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CHANGE_TARGET ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM,
								"Tutor", 1, 5,
								"Wish", 1, 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_TUTOR ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "SELECT_CARD");
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		}
		if( choice == CHOICE_WISH ){
			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			generic_wish_effect(player, card, &test, CARD_ID_LILIANA_OF_THE_DARK_REALMS);
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/* Mausoleum Harpy	|4|B
	 * Creature - Harpy 3/3
	 * Flying
	 * Ascend
	 * Whenever another creature you control dies, if you have the city's blessing, put a +1/+1 counter on ~. */

int card_moment_of_craving(int player, int card, event_t event){
	/* Moment of Craving	|1|B
	 * Instant
	 * Target creature gets -2/-2 until end of turn. You gain 2 life. */
	if (event == EVENT_RESOLVE_SPELL) {
    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_CREATURE);
    if (valid_target(&td)) gain_life(player, 2);
  }
	return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -2, -2, 0, 0);
}

	/* Oathsworn Vampire	|1|B
	 * Creature - Vampire Knight 2/2
	 * ~ enters the battlefield tapped.
	 * You may cast ~ from your graveyard if you gained life this turn. */

static int pitiless_plunderer_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_PITILESS_PLUNDERER ){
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
				return 0;
			}
			count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_TREASURE, &token);
		token.qty = amount;
		generate_token(&token);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_pitiless_plunderer(int player, int card, event_t event){
	/* Pitiless Plunderer	|3|B
	 * Creature - Human Pirate 1/4
	 * Whenever another creature you control dies, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == pitiless_plunderer_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &pitiless_plunderer_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && in_play(player, card)){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		count_for_gfp_ability(player, card, event, player, 0, &this_test);
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if(	result ){
		int amount = BYTE0(result);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_TREASURE, &token);
		token.qty = amount;
		generate_token(&token);
	}

	return 0;
}

int card_ravenous_chupacabra(int player, int card, event_t event){
	/* Ravenous Chupacabra	|2|B|B
	 * Creature - Beast Horror 2/2
	 * When ~ enters the battlefield, destroy target creature an opponent controls. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance( player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;
		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

	/* Reaver Ambush	|2|B => 0x200df9f card_complete_disregard
	 * Instant
	 * Exile target creature with power 3 or less. */

	// Recover - reprint from Invasion

int card_sadistic_skymarcher(int player, int card, event_t event){
	/* Sadistic Skymarcher	|2|B
	 * Creature - Vampire Soldier 2/2
	 * As an additional cost to cast this spell, reveal a Vampire card from your hand or pay |1.
	 * Flying, lifelink */

	lifelink(player, card, event);
	return buddy_creature(player, card, event, SUBTYPE_VAMPIRE, 1);
}

int card_tetzimoc_primal_death(int player, int card, event_t event){
	/* Tetzimoc, Primal Death	|4|B|B
	 * Legendary Creature - Elder Dinosaur 6/6
	 * Deathtouch
	 * |B, Reveal ~ from your hand: Put a prey counter on target creature. Activate this ability only during your turn.
	 * When ~ enters the battlefield, destroy each creature your opponents control with a prey counter on it. */
	check_legend_rule(player, card, event);
	deathtouch(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int c;
		for (c = 0; c < active_cards_count[1-player]; ++c)
			if (in_play(1-player, c) && is_what(1-player, c, TYPE_CREATURE) && count_counters(1-player, c, COUNTER_PREY) > 0)
				kill_card(1-player, c, KILL_DESTROY);
	}

	if( ! IS_ACTIVATING_FROM_HAND(event) ){
		return 0;
	}

	card_instance_t *instance = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = 1-player;

	if( event == EVENT_CAN_ACTIVATE_FROM_HAND ){
		if( can_target(&td) && current_turn == player && has_mana(player, COLOR_BLACK, 1)){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE_FROM_HAND ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_B(1)) && pick_target(&td, "TARGET_CREATURE") ){
			return 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && spell_fizzled != 1 ){
		add_counter(player, card, instance->targets[0].player, instance->targets[0].card, COUNTER_PREY);
	}

	return 0;
}

	/* Tomb Robber	|2|B
	 * Creature - Human Pirate 1/1
	 * Menace
	 * |1, Discard a card: ~ explores. */

int card_twilight_prophet(int player, int card, event_t event){
	/* Twilight Prophet	|2|B|B
	 * Creature - Vampire Cleric 2/4
	 * Flying
	 * Ascend
	 * At the beginning of your upkeep, if you have the city's blessing, reveal the top card of your library and put it into your hand.
	   Each opponent loses X life and you gain X life, where X is that card's converted mana cost. */
	ascend(player, card, event);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && has_the_citys_blessing(player))
		if( deck_ptr[player][0] != -1 ){
			int iid = deck_ptr[player][0];
			remove_card_from_deck(player, 0);
			reveal_card_iid(player, card, iid);
			add_card_to_hand(player, iid);
			lose_life(1-player, get_cmc_by_internal_id(iid));
			gain_life(player, get_cmc_by_internal_id(iid));
		}

	return 0;
}

/* Vampire Revenant	|3|B => 0x401000 vanilla
 * Creature - Vampire Spirit 3/1
 * Flying */

int card_vonas_hunger(int player, int card, event_t event){
	/* Vona's Hunger	|2|B
	 * Instant
	 * Ascend
	 * Each opponent sacrifices a creature. If you have the city's blessing, instead each opponent sacrifices half the creatures they control, rounded up. */
	ascend(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		if( !has_the_citys_blessing(player) && count_permanents_by_type(player, TYPE_PERMANENT) < 10 ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "SACRIFICE_CREATURE");
			new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		}
		else{
			int amount = round_up_value(count_subtype(1-player, TYPE_CREATURE, -1));
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "SACRIFICE_CREATURE");
			test.qty = amount;
			new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Voracious Vampire	|2|B
	 * Creature - Vampire Knight 2/2
	 * Menace
	 * When ~ enters the battlefield, target Vampire you control gets +1/+1 and gains menace until end of turn. */

/*******
 * Red *
 *******/

int card_blood_sun(int player, int card, event_t event){
	/* Blood Sun	|2|R
	 * Enchantment
	 * When ~ enters the battlefield, draw a card.
	 * All lands lose all abilities except mana abilities. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}
	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		remove_abilities_by_test(ANYBODY, event, &test, AL_ALL_NM);
	}
    /*
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_DISABLE_NONMANA_ACTIVATED_ABILITIES);
	}

	if( event == EVENT_CAST_SPELL && is_what(affected_card_controller, affected_card, TYPE_LAND) ){
		disable_nonmana_activated_abilities(affected_card_controller, affected_card, 1);
	}

	if( leaves_play(player, card, event) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_ENABLE_NONMANA_ACTIVATED_ABILITIES);
	}
    */
	if( event == EVENT_ABILITIES ){
		if( !in_play(player, card) || ! in_play(affected_card_controller, affected_card) || is_humiliated(player,card, AL_STATIC) )
			return 0;

		if (!is_what(affected_card_controller, affected_card, TYPE_LAND))
			return 0;
		event_result |= KEYWORD_RECALC_ALL;
		event_result &= ~KEYWORD_REAL_KEYWORDS;
		card_instance_t* aff = get_card_instance(affected_card_controller, affected_card);
		aff->state &= ~STATE_VIGILANCE;
		aff->targets[17].card |= AL_ALL_NM;

		aff->ext->sp_keywords &= ~(SP_KEYWORD_REAL_KEYWORDS|SP_KEYWORD_UNBLOCKABLE|SP_KEYWORD_CANNOT_BLOCK|SP_KEYWORD_MUST_ATTACK|SP_KEYWORD_MUST_BE_BLOCKED|SP_KEYWORD_LURE|SP_KEYWORD_MUST_BLOCK);
	}

	return global_enchantment(player, card, event);
}

/* Bombard	|2|R => 0x200547b card_flame_slash
 * Instant
 * ~ deals 4 damage to target creature. */

int card_brasss_bounty(int player, int card, event_t event){
	/* Brass's Bounty	|6|R
	 * Sorcery
	 * For each land you control, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL){
		int amount = count_permanents_by_type(player, TYPE_LAND);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_TREASURE, &token);
		token.qty = amount;
		generate_token(&token);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/* Brazen Freebooter	|3|R => 0x201207c card_sailor_of_means
	 * Creature - Human Pirate 3/3
	 * When ~ enters the battlefield, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Buccaneer's Bravado	|1|R
	 * Instant
	 * Choose one -
	 * * Target creature gets +1/+1 and gains first strike until end of turn.
	 * * Target Pirate gets +1/+1 and gains double strike until end of turn. */

	/* Charging Tuskodon	|3|R|R
	 * Creature - Dinosaur 4/4
	 * Trample
	 * If ~ would deal combat damage to a player, it deals double that damage to that player instead. */

int card_daring_buccaneer(int player, int card, event_t event){
	/* Daring Buccaneer	|R
	 * Creature - Human Pirate 2/2
	 * As an additional cost to cast this spell, reveal a Pirate card from your hand or pay |2. */

	return buddy_creature(player, card, event, SUBTYPE_PIRATE, 2);
}

int card_dire_fleet_daredevil(int player, int card, event_t event){
	/* Dire Fleet Daredevil	|1|R
	 * Creature - Human Pirate 2/1
	 * First strike
	 * When ~ enters the battlefield, exile target instant or sorcery card from an opponent's graveyard. You may cast that card this turn,
	   and you may spend mana as though it were mana of any type to cast that spell. If that card would be put into a graveyard this turn, exile it instead. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card to exile.");
		this_test.type_flag = F1_NO_CREATURE;

		if( new_special_count_grave(1-player, &this_test) > 0 && ! graveyard_has_shroud(1-player) ){
			int selected = new_select_a_card(player, 1-player, TUTOR_FROM_GRAVE, 1, AI_MAX_CMC, -1, &this_test);
			if(selected > -1){
				int csvid = cards_data[get_grave(1-player)[selected]].id;
				rfg_card_from_grave(1-player, selected);
				create_may_play_card_from_exile_effect(player, card, 1-player, csvid, MPCFE_FOR_CMC | MPCFE_UNTIL_EOT | MPCFE_EXILE_ON_RESOLUTION);
			}
		}
	}

	return 0;
}

int card_etali_primal_storm(int player, int card, event_t event){
	/* Etali, Primal Storm	|4|R|R
	 * Legendary Creature - Elder Dinosaur 6/6
	 * Whenever ~ attacks, exile the top card of each player's library, then you may cast any number of nonland cards exiled this way without paying their mana costs. */
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{

		int i, exiled[2], count = 0;
		memset( exiled, -1, sizeof(exiled) );
		for (i = 0; i <= 1; i++){
			int iid = deck_ptr[i][0];
			if( iid != -1)
			{
				rfg_top_card_of_deck(i);
			}
			if( cards_data[iid].type & ~TYPE_LAND && can_legally_play_iid(player, iid)){
				exiled[i] = iid;
				count++;
			}
		}
		while( count > 0 ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_ANY, "Select a card to play for free");
				int selected = select_card_from_zone(player, player, exiled, count, 0, AI_MAX_VALUE, -1, &this_test);
				if( selected != -1 ){
					int csvid = cards_data[exiled[selected]].id;
					for(i=selected; i<count; i++){
						exiled[i] = exiled[i+1];
					}
					count--;
					play_card_in_exile_for_free(player, selected, csvid);
				}
				else{
					break;
				}
		}

	}

	return 0;
}

int card_fanatical_firebrand(int player, int card, event_t event){
	/* Fanatical Firebrand	|R
	 * Creature - Goblin Pirate 1/1
	 * Haste
	 * |T, Sacrifice ~: It deals 1 damage to any target. */
	haste(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION )
		if( validate_target(player, card, &td, 0))
			damage_target0(player, card, 1);

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST0, 0, &td, "TARGET_ANY");
}

int card_forerunner_of_the_empire(int player, int card, event_t event){
	/* Forerunner of the Empire	|3|R
	 * Creature - Human Soldier 1/3
	 * When ~ enters the battlefield, you may search your library for a Dinosaur card, reveal it, then shuffle your library and put that card on top of it.
	 * Whenever a Dinosaur enters the battlefield under your control, you may have ~ deal 1 damage to each creature. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_DINOSAUR;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
	}

	if (event == EVENT_ETB_ABILITY){
		if( trigger_cause_controller == player && trigger_cause == card ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a Dinosaur card.");
			test.subtype = SUBTYPE_DINOSAUR;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
		}
		else{
			test_definition_t etb_test;
			default_test_definition(&etb_test, TYPE_CREATURE);
			new_damage_all(player, card, ANYBODY, 1, NDA_ALL_CREATURES, &etb_test);
		}
	}

	return 0;
}

	/* Form of the Dinosaur	|4|R|R
	 * Enchantment
	 * When ~ enters the battlefield, your life total becomes 15.
	 * At the beginning of your upkeep, ~ deals 15 damage to target creature an opponent controls and that creature deals damage equal to its power to you. */

	/* Frilled Deathspitter	|2|R
	 * Creature - Dinosaur 3/2
	 * Enrage - Whenever ~ is dealt damage, it deals 2 damage to target opponent or planeswalker. */

	/* Goblin Trailblazer	|1|R   => Ripscale Predator 2009977
	 * Creature - Goblin Pirate 2/1
	 * Menace */

	/* Mutiny	|R
	 * Sorcery
	 * Target creature an opponent controls deals damage equal to its power to another target creature that player controls. */

	/* Needletooth Raptor	|3|R
	 * Creature - Dinosaur 2/2
	 * Enrage - Whenever ~ is dealt damage, it deals 5 damage to target creature an opponent controls. */

	/* Orazca Raptor	|2|R|R
	 * Creature - Dinosaur 3/4 */

	/* Pirate's Pillage	|3|R (== Unexpected Windfall from Adventures in the Forgotten Realms, but that's not in)
	 * Sorcery
	 * As an additional cost to cast this spell, discard a card.
	 * Draw two cards and create two colorless Treasure artifact tokens with "|T, Sacrifice this artifact: Add one mana of any color." */

	/* Reckless Rage	|R
	 * Instant
	 * ~ deals 4 damage to target creature you don't control and 2 damage to target creature you control. */

int card_rekindling_phoenix(int player, int card, event_t event){
	/* Rekindling Phoenix	|2|R|R
	 * Creature - Phoenix 4/3
	 * Flying
	 * When ~ dies, create a 0/1 |Sred Elemental creature token with "At the beginning of your upkeep,
	   sacrifice this creature and return target card named ~ from your graveyard to the battlefield. It gains haste until end of turn." */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
		token.pow = 0;
		token.tou = 1;
		token.special_infos = 68;
		generate_token(&token);
	}

	return 0;
}

//tokens:

	/* See Red	|1|R
	 * Enchantment - Aura
	 * Enchant creature
	 * Enchanted creature gets +2/+1 and has first strike.
	 * At the beginning of your end step, if you didn't attack with a creature this turn, sacrifice ~. */

	/* Shake the Foundations	|2|R
	 * Instant
	 * ~ deals 1 damage to each creature without flying.
	 * Draw a card. */

// Shatter - reprint from Alpha

int card_silverclad_ferocidons(int player, int card, event_t event){
	/* Silverclad Ferocidons	|5|R|R
	 * Creature - Dinosaur 8/5
	 * Enrage - Whenever ~ is dealt damage, each opponent sacrifices a permanent. */

	if( !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent to sacrifice");
		new_sacrifice(player, card, 1-player, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}

	return 0;
}

	/* Stampeding Horncrest	|4|R
	 * Creature - Dinosaur 4/4
	 * ~ has haste as long as you control another Dinosaur. */

	/* Storm Fleet Swashbuckler	|1|R
	 * Creature - Human Pirate 2/2
	 * Ascend
	 * ~ has double strike as long as you have the city's blessing. */

	/* Sun-Collared Raptor	|1|R
	 * Creature - Dinosaur 1/2
	 * Trample
	 * |2|R: ~ gets +3/+0 until end of turn. */

	/* Swaggering Corsair	|2|R
	 * Creature - Human Pirate 2/2
	 * Raid - ~ enters the battlefield with a +1/+1 counter on it if you attacked with a creature this turn. */

	/* Tilonalli's Crown	|1|R
	 * Enchantment - Aura
	 * Enchant creature
	 * When ~ enters the battlefield, it deals 1 damage to enchanted creature.
	 * Enchanted creature gets +3/+0 and has trample. */

static int remove_eot_unless_cb(int player, int card, event_t event ){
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
					if( check_state(p, c, STATE_OUBLIETTED) || has_the_citys_blessing(player)){
						kill_card(player, card, KILL_EXILE);
					}
					else{
						kill_card(p, c, KILL_EXILE);
					}
				}
			}
		}
	}

	return 0;
}

static void remove_token_at_end_of_next_turn_unless_cb(token_generation_t* token, int beast, int number){
	int legacy = create_targetted_legacy_effect(token->s_player, token->s_card, &remove_eot_unless_cb, token->t_player, beast);
	if( current_phase == PHASE_DISCARD && legacy > -1 ){
		get_card_instance(token->s_player, legacy)->targets[1].player = 1;
	}
	return;
}

int card_tilonallis_summoner(int player, int card, event_t event){
	/* Tilonalli's Summoner	|1|R
	 * Creature - Human Shaman 1/1
	 * Ascend
	 * Whenever ~ attacks, you may pay |X|R. If you do, create X 1/1 |Sred Elemental creature tokens that are tapped and attacking.
	   At the beginning of the next end step, exile those tokens unless you have the city's blessing. */
	ascend(player, card, event);
	store_attackers(player, card, event, 0, player, card, NULL);
	if ((xtrigger_condition() == XTRIGGER_ATTACKING || event == EVENT_DECLARE_ATTACKERS)
	  && has_mana(player, COLOR_RED, 1))
	{
	  // AI only activates if X can be at least 1.
		declare_attackers_trigger_t trig_mode = 0;
		if (player == HUMAN && ai_is_speculating != 1)
			trig_mode = DAT_RESOLVE_TRIGGER_OPTIONAL;
		else{
			if (has_mana_multi(player, MANACOST_XR(1,1)))
				trig_mode = DAT_RESOLVE_TRIGGER_MANDATORY;
		}
		dat_ability(player, card, event, trig_mode, 1);
	}

	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		if (charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XR(-1,1)) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ELEMENTAL, &token);
			token.pow = token.tou = 1;
			token.qty = x_value;
			token.action = TOKEN_ACTION_ATTACKING;
			token.special_code_on_generation = &remove_token_at_end_of_next_turn_unless_cb;
			generate_token(&token);
		}
	}

	return 0;
}

/*********
 * Green *
 *********/

// Aggressive Urge - reprint from Invasion

	/* Cacophodon	|3|G
	 * Creature - Dinosaur 2/5
	 * Enrage - Whenever ~ is dealt damage, untap target permanent. */

	/* Cherished Hatchling	|1|G
	 * Creature - Dinosaur 2/1
	 * When ~ dies, you may cast Dinosaur spells this turn as though they had flash, and whenever you cast a Dinosaur spell this turn, it gains "When this creature enters the battlefield, you may have it fight another target creature." */

	// Colossal Dreadmaw - reprint from Ixalan

	/* Crested Herdcaller	|3|G|G
	 * Creature - Dinosaur 3/3
	 * Trample
	 * When ~ enters the battlefield, create a 3/3 |Sgreen Dinosaur creature token with trample. */

	/* Deeproot Elite	|1|G
	 * Creature - Merfolk Warrior 1/1
	 * Whenever another Merfolk enters the battlefield under your control, put a +1/+1 counter on target Merfolk you control. */

	/* Enter the Unknown	|G
	 * Sorcery
	 * Target creature you control explores.
	 * You may play an additional land this turn. */

int card_forerunner_of_the_heralds(int player, int card, event_t event){
	/* Forerunner of the Heralds	|3|G
	 * Creature - Merfolk Scout 3/2
	 * When ~ enters the battlefield, you may search your library for a Merfolk card, reveal it, then shuffle your library and put that card on top of it.
	 * Whenever another Merfolk enters the battlefield under your control, put a +1/+1 counter on ~. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_MERFOLK;
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if (event == EVENT_ETB_ABILITY){
		if( trigger_cause_controller == player && trigger_cause == card ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a Merfolk card.");
			test.subtype = SUBTYPE_MERFOLK;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &test);
		}
		else{
			add_1_1_counter(player, card, player, card);
		}
	}

	return 0;
}


int card_ghalta_primal_hunger(int player, int card, event_t event){
	/* Ghalta, Primal Hunger	|10|G|G
	 * Legendary Creature - Elder Dinosaur 12/12
	 * ~ costs |X less to cast, where X is the total power of creatures you control.
	 * Trample */

	check_legend_rule(player, card, event);

	if (event == EVENT_MODIFY_COST)
		COST_COLORLESS -= get_power_sum(player);

	return 0;
}

	/* Giltgrove Stalker	|1|G => 0x200f962 card_outland_boar
	 * Creature - Merfolk Warrior 2/1
	 * ~ can't be blocked by creatures with power 2 or less. */

	/* Hardy Veteran	|1|G (== Sporeback Wolf from Crimson Vow, but that's not in)
	 * Creature - Human Warrior 2/2
	 * As long as it's your turn, ~ gets +0/+2. */

	// Hunt the Weak - reprint from Magic 2014

	/* Jade Bearer	|G
	 * Creature - Merfolk Shaman 1/1
	 * When ~ enters the battlefield, put a +1/+1 counter on another target Merfolk you control. */

	/* Jadecraft Artisan	|3|G => 0x20068d0 card_yeva_forcemage
	 * Creature - Merfolk Shaman 3/3
	 * When ~ enters the battlefield, target creature gets +2/+2 until end of turn. */

int card_jadelight_ranger(int player, int card, event_t event){
	/* Jadelight Ranger	|1|G|G
	 * Creature - Merfolk Scout 2/1
	 * When ~ enters the battlefield, it explores, then it explores again. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		explore(player, card, event);
		explore(player, card, event);
	}
	return 0;
}

	/* Jungleborn Pioneer	|2|G
	 * Creature - Merfolk Scout 2/2
	 * When ~ enters the battlefield, create a 1/1 |Sblue Merfolk creature token with hexproof. */

	/* Knight of the Stampede	|3|G
	 * Creature - Human Knight 2/4
	 * Dinosaur spells you cast cost |2 less to cast. */

	// Naturalize - reprint from Onslaught

	/* Orazca Frillback	|2|G
	 * Creature - Dinosaur 4/2 */

	/* Overgrown Armasaur	|3|G|G
	 * Creature - Dinosaur 4/4
	 * Enrage - Whenever ~ is dealt damage, create a 1/1 |Sgreen Saproling creature token. */

int card_path_of_discovery(int player, int card, event_t event){
	/* Path of Discovery	|3|G
	 * Enchantment
	 * Whenever a creature enters the battlefield under your control, it explores. */
	etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		explore(trigger_cause_controller, trigger_cause, event);
	}

	return global_enchantment(player, card, event);
}

// Plummet - reprint from Magic 2011

int card_polyraptor(int player, int card, event_t event){
	/* Polyraptor	|6|G|G
	 * Creature - Dinosaur 5/5
	 * Enrage - Whenever ~ is dealt damage, create a token that's a copy of ~. */

	if( !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) )
		copy_token(player, card, player, card);

	return 0;
}

	/* Strength of the Pack	|4|G|G
	 * Sorcery
	 * Put two +1/+1 counters on each creature you control. */

	/* Swift Warden	|1|G|G
	 * Creature - Merfolk Warrior 3/3
	 * Flash
	 * When ~ enters the battlefield, target Merfolk you control gains hexproof until end of turn. */

int card_tendershoot_dryad(int player, int card, event_t event){
	/* Tendershoot Dryad	|4|G
	 * Creature - Dryad 2/2
	 * Ascend
	 * At the beginning of each upkeep, create a 1/1 |Sgreen Saproling creature token.
	 * Saprolings you control get +2/+2 as long as you have the city's blessing. */
	ascend(player, card, event);

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY )
		generate_token_by_id(player, card, CARD_ID_SAPROLING);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && has_the_citys_blessing(player) )
		boost_creature_type(player, card, event, SUBTYPE_SAPROLING, 2, 2, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

int card_thrashing_brontodon(int player, int card, event_t event){
	/* Thrashing Brontodon	|1|G|G
	 * Creature - Dinosaur 3/4
	 * |1, Sacrifice ~: Destroy target artifact or enchantment. */

	if( ! IS_GAA_EVENT(event) ){
		return event == EVENT_CAN_CAST ? 1 : 0;	// so this can be reused for creatures with flash
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( validate_target(player, card, &td, 0) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_ARTIFACT_ENCHANTMENT");
}

	/* Thunderherd Migration	|1|G
	 * Sorcery
	 * As an additional cost to cast this spell, reveal a Dinosaur card from your hand or pay |1.
	 * Search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library. */

int card_wayward_swordtooth(int player, int card, event_t event){
	/* Wayward Swordtooth	|2|G
	 * Creature - Dinosaur 5/5
	 * Ascend
	 * You may play an additional land on each of your turns.
	 * ~ can't attack or block unless you have the city's blessing. */
	check_playable_lands(player);

	ascend(player, card, event);

	if (event == EVENT_ATTACK_LEGALITY && affect_me(player, card)
		&& affect_me(player, card)
		&& (!has_the_citys_blessing(player))
		&& !is_humiliated(player, card, AL_STATIC))
		event_result = 1;

	if (event == EVENT_ABILITIES && affect_me(player, card)
		&& !has_the_citys_blessing(player)
		&& !is_humiliated(player, card, AL_STATIC))
		cannot_block(player, card, event);

	return 0;
}

int card_world_shaper(int player, int card, event_t event){
	/* World Shaper	|3|G
	 * Creature - Merfolk Shaman 3/3
	 * Whenever ~ attacks, you may put the top three cards of your library into your graveyard.
	 * When ~ dies, put all land cards from your graveyard onto the battlefield tapped. */
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);
	if ( event == EVENT_DAT_ABILITY )
		mill(player, 3);

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		reanimate_all(player, card, player, TYPE_LAND,MATCH, 0,0, 0,0, 0,0, -1,0, REANIMATE_TAP);

	return 0;
}

/********
 * Gold *
 ********/

int card_angrath_the_flame_chained(int player, int card, event_t event){
	/* Angrath, the Flame-Chained	|3|B|R
	 * Legendary Planeswalker - Angrath (4)
	 * +1: Each opponent discards a card and loses 2 life.
	 * -3: Gain control of target creature until end of turn. Untap it. It gains haste until end of turn.
	       Sacrifice it at the beginning of the next end step if it has converted mana cost 3 or less.
	 * -8: Each opponent loses life equal to the number of cards in their graveyard. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_DISCARD = 1,
		CHOICE_STEAL,
		CHOICE_GY
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Opponent discards & loses life",				1,				 	5,		+1,
							"Steal a creature", 							can_target(&td), 	10, 	-3,
							"Opponent loses life from graveyard cards",		1, 					20, 	-8);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_STEAL ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DISCARD ){
			discard(1-player, 0, player);
			lose_life(1-player, 2);
		}

		if( choice == CHOICE_STEAL && validate_target(player, card, &td, 0) ){
			effect_act_of_treason(player, card, instance->targets[0].player, instance->targets[0].card);
			if( get_cmc(instance->targets[0].player, instance->targets[0].card)<4 )
				haste_and_remove_at_beginning_of_next_end_step(player, card, instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
		}

		if( choice == CHOICE_GY ){
			lose_life(1-player, count_graveyard(1-player));
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_atzocan_seer(int player, int card, event_t event){
	/* Atzocan Seer	|1|G|W
	 * Creature - Human Druid 2/3
	 * |T: Add one mana of any color.
	 * Sacrifice ~: Return target Dinosaur card from your graveyard to your hand. */

	if( ! IS_GAA_EVENT(event) ){
		return mana_producing_creature(player, card, event, 24, COLOR_GREEN, 1);
	}

	card_instance_t *instance = get_card_instance(player, card);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target Dinosaur creature card.");
	test.subtype = SUBTYPE_DINOSAUR;

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producing_creature(player, card, event, 24, COLOR_GREEN, 1) )
			return 1;
		return generic_activated_ability_with_target_in_grave(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_DINO
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, "Select target Dinosaur creature card.", TYPE_CREATURE, &test, GS_GRAVE_RECYCLER)
		){
			choice = CHOICE_DINO;
		}
		if( choice == CHOICE_DINO && player != AI ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Return a dino", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		if( choice == CHOICE_DINO ){
			instance->info_slot = CHOICE_DINO;
			return generic_activated_ability_with_target_in_grave(player, card, event, GAA_SACRIFICE_ME, MANACOST0, 0, NULL, "Select target Dinosaur creature card.", 0, &test, GS_GRAVE_RECYCLER);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DINO ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				from_grave_to_hand(player, selected, TUTOR_HAND);
			}
		}
	}

	return 0;
}

static int azor_the_lawbringer_legacy(int player, int card, event_t event){
	if (event == EVENT_CAN_SKIP_TURN && current_turn == 1-player){
		/*int leg = */target_player_cant_cast_type(player, card, 1-player, TYPE_SPELL);
//		get_card_instance(player, leg)->
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_azor_the_lawbringer(int player, int card, event_t event){
	/* Azor, the Lawbringer	|2|W|W|U|U
	 * Legendary Creature - Sphinx 6/6
	 * Flying
	 * When ~ enters the battlefield, each opponent can't cast instant or sorcery spells during that player's next turn.
	 * Whenever ~ attacks, you may pay |X|W|U|U. If you do, you gain X life and draw X cards. */

	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int c, found = 0;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == azor_the_lawbringer_legacy ){
					found = 1;
					break;
				}
			}
		}
		if( ! found ){
			int leg = create_legacy_effect(player, card, &azor_the_lawbringer_legacy);
			add_status(player, leg, STATUS_INVISIBLE_FX);
		}
	}

	store_attackers(player, card, event, 0, player, card, NULL);
	if ((xtrigger_condition() == XTRIGGER_ATTACKING || event == EVENT_DECLARE_ATTACKERS)
		&& has_mana_multi(player, MANACOST_WU(1, 2))
	){
		// AI only activates if X can be at least 1.
		declare_attackers_trigger_t trig_mode = 0;
		if (player == HUMAN && ai_is_speculating != 1)
			trig_mode = DAT_RESOLVE_TRIGGER_AI(player);
		else if (has_mana_multi(player, MANACOST_XWU(1,1, 2)) )
			trig_mode = DAT_RESOLVE_TRIGGER_MANDATORY;
		dat_ability(player, card, event, trig_mode, 1);
	}

	if ( event == EVENT_DAT_ABILITY )
	{
		if( charge_mana_multi_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, player, MANACOST_XWU(-1,1, 2)) ){
			gain_life(player, x_value);
			draw_cards(player, x_value);
		}
	}

	return 0;
}

	/* Deadeye Brawler	|2|U|B
	 * Creature - Human Pirate 2/4
	 * Deathtouch
	 * Ascend
	 * Whenever ~ deals combat damage to a player, if you have the city's blessing, draw a card. */

	/* Dire Fleet Neckbreaker	|2|B|R
	 * Creature - Orc Pirate 3/2
	 * Attacking Pirates you control get +2/+0. */

int card_elenda_the_dusk_rose(int player, int card, event_t event){
	/* Elenda, the Dusk Rose	|2|W|B
	 * Legendary Creature - Vampire Knight 1/1
	 * Lifelink
	 * Whenever another creature dies, put a +1/+1 counter on ~.
	 * When ~ dies, create X 1/1 |Swhite Vampire creature tokens with lifelink, where X is ~'s power. */

	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);
	this_test.not_me = 1;
	count_for_gfp_ability(player, card, event, ANYBODY, 0, &this_test);

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( result ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			add_1_1_counters(player, card, player, card, 1);
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_VAMPIRE, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.s_key_plus = SP_KEYWORD_LIFELINK;
		token.qty = get_card_instance(player, card)->power;
		generate_token(&token);

	}

	return 0;
}

int card_hadanas_climb(int player, int card, event_t event){
	/* Hadana's Climb	|1|G|U
	 * Legendary Enchantment
	 * At the beginning of combat on your turn, put a +1/+1 counter on target creature you control. Then if that creature has three or more +1/+1 counters on it, transform ~. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( beginning_of_combat(player, card, event, player) ){
		card_instance_t *instance = get_card_instance(player, card);

		if( current_turn == player ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.preferred_controller = player;
			td.allowed_controller = player;
			td.allow_cancel = 0;

			instance->number_of_targets = 0;

			if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0,0) ){
				add_1_1_counters(player, card, instance->targets[0].player, instance->targets[0].card, 1);
				if( count_counters(instance->targets[0].player, instance->targets[0].card, COUNTER_P1_P1) > 2)
					transform(player, card);
			}
		}
	}

	return global_enchantment(player, card, event);
}
//--TRANSFORM--
int card_winged_temple_of_orazca(int player, int card, event_t event){
	/*Winged Temple of Orazca
	Legendary Land
	(Transforms from Hadana's Climb.)
	|T: Add one mana of any color.
	|1|G|U, |T: Target creature you control gains flying and gets +X/+X until end of turn, where X is its power.*/

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.allowed_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_MANA = 1,
		CHOICE_FLY
	};

	if( event == EVENT_ACTIVATE ){
		int ab = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XGU(1,1,1), 0, &td, NULL);
		int choice = CHOICE_MANA;
		if( ab && ! paying_mana() ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Pump target creature", ab, 5);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_FLY ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XGU(1,1,1), 0,
									   &td, "TARGET_CREATURE_YOU_CONTROL");
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_FLY ){
			if(validate_target(player, card, &td, 0) ){
				int pow = get_power(instance->targets[0].player, instance->targets[0].card);
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, pow, pow, KEYWORD_FLYING, 0);
			}
		}
	}

	return 0;
}

int card_huatli_radiant_champion(int player, int card, event_t event){
	/* Huatli, Radiant Champion	|2|G|W
	 * Legendary Planeswalker - Huatli (3)
	 * +1: Put a loyalty counter on ~ for each creature you control.
	 * -1: Target creature gets +X/+X until end of turn, where X is the number of creatures you control.
	 * -8: You get an emblem with "Whenever a creature enters the battlefield under your control, you may draw a card." */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	enum{
		CHOICE_COUNTERS = 1,
		CHOICE_PUMP,
		CHOICE_EMBLEM,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Get Loyalty from creatures", 	1,					5, 		+1,
							"Pump a creature", 				can_target(&td), 	10, 	-1,
							"Emblem",		 				1, 					20, 	-8);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_PUMP ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_COUNTERS ){
			add_counters(player, card, instance->parent_controller, instance->parent_card, COUNTER_LOYALTY, count_subtype(instance->parent_controller, TYPE_CREATURE, -1));
		}

		if( choice == CHOICE_PUMP && validate_target(player, card, &td, 0) ){
			pump_until_eot_merge_previous(player, card, instance->targets[0].player, instance->targets[0].card,  count_subtype(instance->parent_controller, TYPE_CREATURE, -1),  count_subtype(instance->parent_controller, TYPE_CREATURE, -1));
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_HUATLI_RADIANT_CHAMPION_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 3);
}

int card_huatli_radiant_champion_emblem(int player, int card, event_t event){
	/* Huatli, Radiant Champion Emblem	""
	 * Emblem - Huatli
	 * Whenever a creature enters the battlefield under your control, you may draw a card. */

	etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	return 0;
}

static int journey_to_eternity_legacy(int player, int card, event_t event){

	card_instance_t* instance = get_card_instance(player, card);

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		int owner0 = instance->targets[0].player;
		int id = instance->targets[0].card;
		seek_grave_for_id_to_reanimate(player, card, owner0, id, REANIMATE_DEFAULT);
	}
	other_leaves_play(player, card, instance->targets[1].player, instance->targets[1].card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		int owner = instance->targets[2].player;
		int iid = instance->targets[2].card;
		int count = count_graveyard(owner)-1;
		while( count > -1 ){
				if( get_grave(owner)[count] == iid ){
					reanimate_permanent(player, card, owner, count, REANIMATE_RETURN_TO_PLAY_TRANSFORMED);
					break;
				}
				count--;
		}
		kill_card(player, card, KILL_EXILE);
	}
	if( eot_trigger(player, card, event) )//if it's still around for some reason
		kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_journey_to_eternity(int player, int card, event_t event){
	/* Journey to Eternity	|1|B|G
	 * Legendary Enchantment - Aura
	 * Enchant creature you control
	 * When enchanted creature dies, return it to the battlefield under your control, then return ~ to the battlefield transformed under your control. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	card_instance_t *instance = get_card_instance(player, card);


	if( in_play(player, card) && instance->damage_target_player > -1 && ! is_humiliated(player, card, AL_TRIG) ){
		nice_creature_to_sacrifice(instance->damage_target_player, instance->damage_target_card);
	}

	if( instance->damage_target_player > -1 && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		int t_player = instance->damage_target_player;
		int t_card = instance->damage_target_card;

		if( event == EVENT_GRAVEYARD_FROM_PLAY && affect_me(t_player, t_card)){
			if( is_this_dying(t_player, t_card) && !check_for_death_trigger_removal(t_player, t_card) ){

				int legacy = create_legacy_effect(player, card, &journey_to_eternity_legacy);
				card_instance_t *leg = get_card_instance(player, legacy);
				leg->targets[0].player = get_owner(instance->damage_target_player, instance->damage_target_card);
				leg->targets[0].card = get_id(instance->damage_target_player, instance->damage_target_card);
				leg->targets[1].player = player;
				leg->targets[1].card = card;
				leg->targets[2].player = get_owner(player, card);
				leg->targets[2].card = get_original_internal_card_id(player, card);
				leg->targets[11].player = 1;
			}
		}
	}

	if( ! IS_AURA_EVENT(player, card, event) ){
		return 0;
	}

	if( !IS_AURA_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;

	return aura(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");
}
// --TRANSFORM--
int card_atzal_cave_of_eternity(int player, int card, event_t event){
	/*
	CARD_ID_ATZAL_CAVE_OF_ETERNITY	18232
	Atzal, Cave of Eternity	""(null-expansion)
	Legendary Land
	(Transforms from Journey to Eternity.)
	|T: Add one mana of any color.
	|3|B|G, |T: Return target creature card from your graveyard to the battlefield.
	*/
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_MANA = 1,
		CHOICE_REANIMATE
	};

	if( event == EVENT_ACTIVATE ){
		int ab = 	generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XBG(3,1,1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		int choice = CHOICE_MANA;
		if( ab && ! paying_mana() ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Reanimate a creature", ab, 5);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_REANIMATE ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_XBG(3,1,1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
	}

	return 0;
}

	/* Jungle Creeper	|1|B|G
	 * Creature - Elemental 3/3
	 * |3|B|G: Return ~ from your graveyard to your hand. */

int card_kumena_tyrant_of_orazca(int player, int card, event_t event){
	/* Kumena, Tyrant of Orazca	|1|G|U
	 * Legendary Creature - Merfolk Shaman 2/4
	 * Tap another untapped Merfolk you control: ~ can't be blocked this turn.
	 * Tap three untapped Merfolk you control: Draw a card.
	 * Tap five untapped Merfolk you control: Put a +1/+1 counter on each Merfolk you control. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.required_subtype = SUBTYPE_MERFOLK;
	td.illegal_abilities = 0;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.special = TARGET_SPECIAL_NOT_ME;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);
	td1.allowed_controller = player;
	td1.preferred_controller = player;
	td1.required_subtype = SUBTYPE_MERFOLK;
	td1.illegal_abilities = 0;
	td1.illegal_state = TARGET_STATE_TAPPED;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_UNBLOCKABLE = 1,
		CHOICE_DRAW,
		CHOICE_PUMP
	};

	if( event == EVENT_CAN_ACTIVATE ){

		if( generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td1, 3) )
			return 1;
		return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td, 1);
	}

	if(event == EVENT_ACTIVATE ){
		int abils[4] = {
						0,
						generic_activated_ability_with_tapsubtype_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, &td, 1),
						generic_activated_ability_with_tapsubtype_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, &td1, 3),
						generic_activated_ability_with_tapsubtype_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, &td1, 5)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Make Kumena unblockable",	abils[1],	(current_turn == player && current_phase < PHASE_DECLARE_BLOCKERS && !check_for_special_ability(player, card, SP_KEYWORD_UNBLOCKABLE)) ? 6 : 1,
							"Draw a card",				abils[2],	5,
							"Pump your Merfolk",		abils[3],	10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		else if( choice == CHOICE_UNBLOCKABLE )
			return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td, 1);

		else if( choice == CHOICE_DRAW )
			return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td1, 3);

		else if( choice == CHOICE_PUMP )
			return generic_activated_ability_with_tapsubtype_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, &td1, 5);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_UNBLOCKABLE )
			pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, 0, SP_KEYWORD_UNBLOCKABLE);

		if( instance->info_slot == CHOICE_DRAW )
			draw_a_card(player);

		if( instance->info_slot == CHOICE_PUMP ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_PERMANENT);
			this_test.subtype = SUBTYPE_MERFOLK;
			new_manipulate_all(instance->parent_controller, instance->parent_card, player, &this_test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
		}
	}

	return 0;
}

int card_legion_lieutenant(int player, int card, event_t event){
	/* Legion Lieutenant	|W|B
	 * Creature - Vampire Knight 2/2
	 * Other Vampires you control get +1/+1. */

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS)
		boost_creature_type(player, card, event, SUBTYPE_VAMPIRE, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

int card_merfolk_mistbinder(int player, int card, event_t event){
	/* Merfolk Mistbinder	|G|U
	 * Creature - Merfolk Shaman 2/2
	 * Other Merfolk you control get +1/+1. */

	if( event == EVENT_POWER || event == EVENT_TOUGHNESS)
		boost_creature_type(player, card, event, SUBTYPE_MERFOLK, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

static int not_fs_ds_v_or_h(int unused, intptr_t unused2, int player, int card){
	if( check_for_ability(player, card, KEYWORD_FIRST_STRIKE) || 
		check_for_ability(player, card, KEYWORD_DOUBLE_STRIKE) || 
		check_for_special_ability(player, card, SP_KEYWORD_VIGILANCE) || 
		check_for_special_ability(player, card, SP_KEYWORD_HASTE)
	){
		return 0;
	}

	return 1;
}

static int has_fs_ds_v_or_h(int unused, intptr_t unused2, int player, int card){

	if( check_for_ability(player, card, KEYWORD_FIRST_STRIKE) || 
		check_for_ability(player, card, KEYWORD_DOUBLE_STRIKE) || 
		check_for_special_ability(player, card, SP_KEYWORD_VIGILANCE) || 
		check_for_special_ability(player, card, SP_KEYWORD_HASTE)
	){		return 1;
	}

	return 0;
}

int card_path_of_mettle(int player, int card, event_t event){
	/* Path of Mettle	|R|W
	 * Legendary Enchantment
	 * When ~ enters the battlefield, it deals 1 damage to each creature that doesn't have first strike, double strike, vigilance, or haste.
	 * Whenever you attack with at least two creatures that have first strike, double strike, vigilance, and/or haste, transform ~. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t etb_test;
		default_test_definition(&etb_test, TYPE_CREATURE);
		etb_test.special_selection_function = &not_fs_ds_v_or_h;
		new_damage_all(player, card, ANYBODY, 1, 0, &etb_test);
	}

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t etb_test;
		default_test_definition(&etb_test, TYPE_CREATURE);
		etb_test.special_selection_function = &has_fs_ds_v_or_h;
		store_attackers(player, card, event, DAT_TRACK, player, -1, &etb_test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY ){
		if( get_card_instance(player, card)->info_slot >= 2 )
			transform(player, card);
	}

	return global_enchantment(player, card, event);
}
//--TRANSFORM--
int card_metzali_tower_of_triumph(int player, int card, event_t event){
	/*Metzali, Tower of Triumph	""(null-expansion)
	Legendary Land
	(Transforms from Path of Mettle.)
	|T: Add one mana of any color.
	|1|R, |T: ~ deals 2 damage to each opponent.
	|2|W, |T: Choose a creature at random that attacked this turn. Destroy that creature.*/
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_DAMAGE,
		CHOICE_DESTROY
	};

	card_instance_t *instance = get_card_instance( player, card );
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_abilities = 0;
	td.required_state = current_phase >= PHASE_MAIN2 ? TARGET_STATE_ATTACKED : TARGET_STATE_ATTACKING;


	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int choice = CHOICE_MANA;
		if( ! paying_mana() ){
			int abil_damage = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XR(1, 1), 0, NULL, NULL);
			int abil_destroy = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(2, 1), 0, NULL, NULL);
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Produce mana", 1, 8,
							"Damage opponent", abil_damage, 10,
							"Destroy Creature that attacked", abil_destroy, current_turn == player ? -100 : target_available(player, card, &td) ? 15 : 0);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		instance->info_slot = choice;
		if( choice == CHOICE_MANA ){
			return mana_producer(player, card, event);
		}
		if( choice == CHOICE_DAMAGE ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XR(1, 1), 0, NULL, NULL);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
		if( choice == CHOICE_DESTROY ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2, 1), 0, NULL, NULL);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DAMAGE ){
			damage_player(1-player, 2, player, card);
		}
		if( instance->info_slot == CHOICE_DESTROY ){
			if( target_available(player, card, &td)){
				int i, targ_array[target_available(player, card, &td)], count = 0;
				memset(targ_array, -1, sizeof(targ_array));
				for(i=0; i<active_cards_count[current_turn]; i++){
					if( in_play(current_turn, i) && would_validate_arbitrary_target(&td, current_turn, i) ){
						targ_array[count] = i;
						count++;
					}
				}
				kill_card(current_turn, targ_array[internal_rand(target_available(player, card, &td))], KILL_DESTROY);
			}
		}
	}

	return 0;
}

int card_profane_procession(int player, int card, event_t event){
	/* Profane Procession	|1|W|B
	 * Legendary Enchantment
	 * |3|W|B: Exile target creature. Then if there are three or more cards exiled with ~, transform it. */

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XBW(3,1,1), 0, &td, "TARGET_CREATURE");
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( validate_target(player, card, &td, 0) )
			exile_card_and_remember_it_on_exiledby(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		if( (exiledby_count(player, instance->parent_card, ANYBODY)) >= 3 )
			transform(player, instance->parent_card);
	}

	return global_enchantment(player, card, event);
}
//--Transform
int card_tomb_of_the_dusk_rose(int player, int card, event_t event){
	/*Tomb of the Dusk Rose
	Legendary Land
	(Transforms from Profane Procession.)
	|T: Add one mana of any color.
	|2|W|B, |T: Put a creature card exiled with this permanent onto the battlefield under your control.*/

	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_MANA = 1,
		CHOICE_RETURN
	};

	if( event == EVENT_ACTIVATE ){
		int ab = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XWB(3,1,1), 0, NULL, NULL) &&  exiledby_choose(player, card, CARD_ID_PROFANE_PROCESSION, EXBY_FIRST_FOUND, 0, "Card", 1);
		int choice = CHOICE_MANA;
		if( ab && ! paying_mana() ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Return a creature", ab, 5);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_RETURN ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XWB(2,1,1), 0, NULL, NULL);
			intptr_t rval = exiledby_choose(player, card, CARD_ID_PROFANE_PROCESSION, EXBY_CHOOSE, 0, "creature", 1);
			int* loc = (int*)rval;
			if (!loc)
			  spell_fizzled = 1;
			else
			  {
				instance->targets[1].player = -1;
				instance->targets[1].card = *loc;
			  }
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_RETURN ){
		  int* loc = exiledby_find(player, instance->parent_card, instance->targets[1].card, NULL, NULL);
		  if (!loc)
			spell_fizzled = 1;
		  else
			{
			  *loc = -1;
			  int owner = (instance->targets[1].card & 0x80000000) ? 1 : 0;
			  int iid = instance->targets[1].card & ~0x80000000;
			  if (remove_card_from_rfg(owner, cards_data[iid].id))
				{
				  int nightmare = add_card_to_hand(player, iid);
				  if (player != owner)
					get_card_instance(player, nightmare)->state ^= STATE_OWNED_BY_OPPONENT;
				  int legacy = create_targetted_legacy_effect(player, instance->parent_card, empty, player, nightmare);
				  add_status(player, legacy, STATUS_INVISIBLE_FX);
				  put_into_play(player, nightmare);
				}
			  else
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}

	/* Protean Raider	|1|U|R
	 * Creature - Shapeshifter Pirate 2/2
	 * Raid - If you attacked with a creature this turn, you may have ~ enter the battlefield as a copy of any creature on the battlefield. */

int card_raging_regisaur(int player, int card, event_t event){
	/* Raging Regisaur	|2|R|G
	 * Creature - Dinosaur 4/4
	 * Whenever ~ attacks, it deals 1 damage to any target. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		get_card_instance(player, card)->number_of_targets = 0;

		if( pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, 1);
		}
	}

	return 0;
}

	/* Relentless Raptor	|R|W
	 * Creature - Dinosaur 3/3
	 * Vigilance
	 * ~ attacks or blocks each combat if able. */

	/* Resplendent Griffin	|1|W|U
	 * Creature - Griffin 2/2
	 * Flying
	 * Ascend
	 * Whenever ~ attacks, if you have the city's blessing, put a +1/+1 counter on it. */

int card_siegehorn_ceratops(int player, int card, event_t event){
	/* Siegehorn Ceratops	|G|W
	 * Creature - Dinosaur 2/2
	 * Enrage - Whenever ~ is dealt damage, put two +1/+1 counters on it. */

	if( !is_humiliated(player, card, AL_TRIG) && damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) &&
		in_play(player, card) && (get_card_instance(player, card)->damage_on_card < get_toughness(player, card) ||
			check_for_special_ability(player, card, SP_KEYWORD_INDESTRUCTIBLE)) )
		add_1_1_counters(player, card, player, card, 2);

	return 0;
}

int card_storm_fleet_sprinter(int player, int card, event_t event){
	/* Storm Fleet Sprinter	|1|U|R
	 * Creature - Human Pirate 2/2
	 * Haste
	 * ~ can't be blocked. */

	haste(player, card, event);
	unblockable(player, card, event);

	return 0;
}

int card_storm_the_vault(int player, int card, event_t event){
	/* Storm the Vault	|2|U|R
	 * Legendary Enchantment
	 * Whenever one or more creatures you control deal combat damage to a player, create a colorless Treasure artifact token with
	    "|T, Sacrifice this artifact: Add one mana of any color."
	 * At the beginning of your end step, if you control five or more artifacts, transform ~. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	card_instance_t* damage = combat_damage_being_dealt(event);
	if( damage &&
		damage->damage_source_player == player &&
		damage->damage_target_card == -1 &&
		!check_special_flags(damage->damage_source_player, damage->damage_source_card, SF_ATTACKING_PWALKER) &&
		(damage->targets[3].player & TYPE_CREATURE))	// probably redundant to status check
	{
		get_card_instance(player, card)->targets[8].player = 1;
	}

	if( resolve_damage_trigger(player, card, event, 0, player, card) ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
	}

	if( current_turn == player && event == EVENT_PHASE_CHANGED && current_phase == PHASE_CLEANUP && !is_humiliated(player, card, AL_TRIG) && count_permanents_by_type(player, TYPE_ARTIFACT) > 4 ){
			transform(player, card);
	}

	return global_enchantment(player, card, event);
}
int card_vault_of_catlacan(int player, int card, event_t event){
	//---Transform---
	/*Vault of Catlacan
	Legendary Land
	(Transforms from Storm the ~.)
	|T: Add one mana of any color.
	|T: Add |U for each artifact you control.*/
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);
	if( ! IS_GAA_EVENT(event) && !(event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int result = mana_producer(player, card, event);
		if( result ){
			if( ! IS_AI(player) ){
				return 1;
			}
			else{
				if( count_subtype(player, 	TYPE_ARTIFACT, -1) ){
					return 1;
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		int choice = 0;
		int ai_choice = 0;

		if( count_subtype(player, TYPE_ARTIFACT, -1) > 1 ){
			ai_choice = 1;
		}
		choice = do_dialog(player, player, card, -1, -1, " Produce one mana of any color\n Tolarian Academy\n Cancel", ai_choice);

		if( choice == 0){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
			produce_mana_tapped(player, card, COLOR_BLUE, count_subtype(player, TYPE_ARTIFACT, -1));
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( mana_producer(player, card, EVENT_CAN_ACTIVATE) && count_subtype(player, TYPE_ARTIFACT, -1) > 1 ){
			//declare_mana_available(player, COLOR_ANY, 1);
			//declare_mana_available(player, COLOR_BLUE, (count_subtype(player, TYPE_ARTIFACT, -1)-1)); //this doesn't work for some reason

			declare_mana_available(player, COLOR_BLUE, count_subtype(player, TYPE_ARTIFACT, -1));
		}
		else if( mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available(player, COLOR_ANY, 1);
		}
	}

	return 0;
}

int card_zacama_primal_calamity(int player, int card, event_t event){
	/* Zacama, Primal Calamity	|6|R|G|W
	 * Legendary Creature - Elder Dinosaur 9/9
	 * Vigilance, reach, trample
	 * When ~ enters the battlefield, if you cast it, untap all lands you control.
	 * |2|R: ~ deals 3 damage to target creature.
	 * |2|G: Destroy target artifact or enchantment.
	 * |2|W: You gain 3 life. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	vigilance(player, card, event);

	if( event == EVENT_ETB_ABILITY && !check_special_flags(player, card, SF_NOT_CAST))
		manipulate_type(player, card, player, TYPE_LAND, ACT_UNTAP);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT|TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_DAMAGE = 1,
		CHOICE_DESTROY,
		CHOICE_LIFE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td1, "TARGET_CREATURE") )
			return 1;
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(2,1), 0, &td2, "TARGET_ARTIFACT_ENCHANTMENT") )
			return 1;
		return generic_activated_ability(player, card, event, 0, MANACOST_XW(2,1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		int abils[4] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td1, "TARGET_CREATURE"),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XG(2,1), 0, &td2, "TARGET_ARTIFACT_ENCHANTMENT"),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XW(2,1), 0, NULL, NULL)
						};
		int p3 = 15-life[player] > 0 ? 15-life[player] : 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Damage creature",					abils[1],	10,
							"Destroy artifact or enchantment",	abils[2],	10,
							"Gain Life",						abils[3],	p3);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		else if( choice == CHOICE_DAMAGE )
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(2,1), 0, &td1, "TARGET_CREATURE");

		else if( choice == CHOICE_DESTROY )
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(2,1), 0, &td2, "TARGET_ARTIFACT_ENCHANTMENT");

		else if( choice == CHOICE_LIFE )
			return generic_activated_ability(player, card, event, 0, MANACOST_XW(2,1), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_DAMAGE )
			damage_target0(player, card, 3);

		if( instance->info_slot == CHOICE_DESTROY )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);

		if( instance->info_slot == CHOICE_LIFE )
			gain_life(player, 3);
	}

	return 0;
}

/************
 * Artifact *
 ************/

	/* Awakened Amalgam	|4
	 * Artifact Creature - Golem 100/100
	 * ~'s power and toughness are each equal to the number of differently named lands you control. */

int card_azors_gateway(int player, int card, event_t event){
	/* Azor's Gateway	|2
	 * Legendary Artifact
	 * |1, |T: Draw a card, then exile a card from your hand. If cards with five or more different converted mana costs are exiled with ~, you gain 5 life,
	           untap ~, and transform it. */
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_DRAW_EXILE = 1,
		CHOICE_SHOW_EXILED
	};

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( player == HUMAN && exiledby_choose(player, card, CARD_ID_AZORS_GATEWAY, EXBY_FIRST_FOUND, 0, "Card", 1) ){
			 return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int check_exile = exiledby_choose(player, card, CARD_ID_AZORS_GATEWAY, EXBY_FIRST_FOUND, 0, "Card", 1) ;
		int abilities[3] = {
							0,
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL),
							player == HUMAN && check_exile
		};

		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Draw and exile", abilities[1], 5,
							"Show exiled cards", abilities[2], 0);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_SHOW_EXILED ){
			exiledby_choose(player, card, CARD_ID_AZORS_GATEWAY, EXBY_CHOOSE, 0, "Card", 1);
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_DRAW_EXILE ){
			return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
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
				exiledby_remember(player, instance->parent_card, player, get_original_internal_card_id(player, selected), &leg, &idx);
				rfg_card_in_hand(player, selected);
				exile_card_and_remember_it_on_exiledby(player, card, player, selected);
			}
			if( exiledby_count_cmcs(player, instance->parent_card, ANYBODY) >= 5 ){
				gain_life(player, 5);
				untap_card(player, instance->parent_card);
				transform(player, instance->parent_card);
			}
		}
	}

	return 0;
}
//--TRANSFORM--
int card_sanctum_of_the_sun(int player, int card, event_t event){
	/*Sanctum of the Sun
	Legendary Land
	(Transforms from Azor's Gateway.)
	|T: Add X mana of any one color, where X is your life total.*/
	double_faced_card(player, card, event);
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) && !(event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return mana_producer(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( event == EVENT_CAN_ACTIVATE ){
		int result = mana_producer(player, card, event);
		if( result ){
			if( ! IS_AI(player) ){
				return 1;
			}
			else{
				if( life[player] > 0 ){
					return 1;
				}
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		if( mana_colors_added[player] ){
			int choice = do_dialog(player, player, card, -1, -1, " Basic land ability\n Multiple Mana ability\n Cancel", 1);
			if(choice == 0){
				produce_mana_tapped_all_one_color(player, card, mana_colors_added[player], 1);
				return 0;
			}
			else if( choice == 2){
				cancel = 1;
				return 0;
			}
		}
		produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, life[player]);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( mana_producer(player, card, EVENT_CAN_ACTIVATE) ){
			declare_mana_available_hex(player, COLOR_TEST_ANY_COLORED, life[player]);
			if( life[player] < 1 && mana_colors_added[player] )
				declare_mana_available_maybe_hex(player, mana_colors_added[player], 1);
		}
	}

	return 0;
}

int card_captains_hook(int player, int card, event_t event){
	/* Captain's Hook	|3
	 * Artifact - Equipment
	 * Equipped creature gets +2/+0, has menace, and is a Pirate in addition to its other creature types.
	 * Whenever ~ becomes unattached from a permanent, destroy that permanent.
	 * Equip |1 */

	leaves_play(player, card, event, 1, 0);

	if( event == EVENT_UNATTACH || event == EVENT_LEAVES_PLAY_ABILITY ){
		if( is_equipping(player, card) ){
			card_instance_t *instance = get_card_instance(player, card);
			if( player == instance->damage_target_player ){
				kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
			}
		}
	}

	attached_is_additional_subtype(player, card, event, SUBTYPE_PIRATE);

	return vanilla_equipment(player, card, event, 1, 2, 0, 0, SP_KEYWORD_MENACE);
}

	/* Gleaming Barrier	|2
	 * Artifact Creature - Wall 0/4
	 * Defender
	 * When ~ dies, create a colorless Treasure artifact token with "|T, Sacrifice this artifact: Add one mana of any color." */

static int golden_guardian_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);
	other_leaves_play(player, card, instance->damage_target_player, instance->damage_target_card, event, 1, 0);
	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		instance->targets[6].player = instance->damage_target_player;
		instance->targets[6].card = instance->damage_target_card;
		int owner, position;
		if( find_in_owners_graveyard(instance->targets[6].player, instance->targets[6].card, &owner, &position) ){
			obliterate_card_in_grave(owner, position);
			int card_added = add_card_to_hand(player, get_internal_card_id_from_csv_id(CARD_ID_GOLD_FORGE_GARRISON) );
			set_special_flags3(player, card_added, SF3_REANIMATED | SF3_CARD_IS_FLIPPED);
			put_into_play(player, card_added);
			dispatch_event_with_initial_event_result(player, card_added, EVENT_ANOTHER_PERMANENT_HAS_TRANSFORMED, 0);
			verify_legend_rule(player, card_added, cards_data[instance->targets[12].card].id);
		}
		kill_card(player, card, KILL_EXILE);
	}
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);

	return 0;
}

int card_golden_guardian(int player, int card, event_t event){
	/* Golden Guardian	|4
	 * Artifact Creature - Golem 4/4
	 * Defender
	 * |2: ~ fights another target creature you control. When ~ dies this turn, return it to the battlefield transformed under your control. */

	double_faced_card(player, card, event);

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.special = TARGET_SPECIAL_NOT_ME;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		fight(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		create_targetted_legacy_effect_no_repeat(player, card, &golden_guardian_legacy, instance->parent_controller, instance->parent_card);
		//card_instance_t *leg = get_card_instance(player, legacy);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(2), 0, &td, "SELECT_A_CREATURE_YOU_CONTROL");
}
//--Transform---
int card_gold_forge_garrison(int player, int card, event_t event){
	/*Gold-Forge Garrison
	Land
	(Transforms from Golden Guardian.)
	|T: Add two mana of any one color.
	|4, |T: Create a 4/4 colorless Golem artifact creature token.*/

	double_faced_card(player, card, event);

	if(event == EVENT_COUNT_MANA){
		if (affect_me(player, card) && mana_producer(player, card, EVENT_CAN_ACTIVATE)){
			declare_mana_available_maybe_hex(player, COLOR_TEST_ANY_COLORED, 2);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	enum{
		CHOICE_MANA = 1,
		CHOICE_TOKEN
	};

	if( event == EVENT_ACTIVATE ){
		int ab = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(6), 0, NULL, NULL);
		int choice = CHOICE_MANA;
		if( ab && ! paying_mana() ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Create a token", ab, 5);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_MANA){
//			return mana_producer(player, card, event);
			instance->info_slot = 0;
			return produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 2);
		}

		if( choice == CHOICE_TOKEN ){
			add_state(player, card, STATE_TAPPED);
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_TOKEN ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_GOLEM, &token);
			token.pow = token.tou = 4;
			generate_token(&token);
			instance->info_slot = 0;
		}
	}

	return 0;
}

int card_the_immortal_sun(int player, int card, event_t event){
	/* The Immortal Sun	|6
	 * Legendary Artifact
	 * Players can't activate planeswalkers' loyalty abilities.
	 * At the beginning of your draw step, draw an additional card.
	 * Spells you cast cost |1 less to cast.
	 * Creatures you control get +1/+1. */

	if (event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && is_what(affected_card_controller, affected_card, TARGET_TYPE_PLANESWALKER)){
		remove_abilities(affected_card_controller, affected_card, event, AL_LOYALTY);
	}
	if(event == EVENT_DRAW_PHASE && current_turn == player && ! is_humiliated(player, card, AL_STATIC)){
		event_result++;
	}
	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		COST_COLORLESS--;
	}
	boost_creature_type(player, card, event, -1, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

	/* Orazca Relic	|3
	 * Artifact
	 * Ascend
	 * |T: Add |C.
	 * |T, Sacrifice ~: You gain 3 life and draw a card. Activate this ability only if you have the city's blessing. */

int card_silent_gravestone(int player, int card, event_t event){
	/* Silent Gravestone	|1
	 * Artifact
	 * Cards in graveyards can't be the targets of spells or abilities.
	 * |4, |T: Exile ~ and all cards from all graveyards. Draw a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		APNAP(p, { rfg_whole_graveyard(p); };);
		draw_a_card(player);
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(instance->parent_controller, instance->parent_card)  ){
			kill_card(instance->parent_controller, instance->parent_card, KILL_EXILE);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
}

// Strider Harness - reprint from Scars of Mirrodin

// Traveler's Amulet - reprint from Innistrad

/********
 * Land *
 ********/

	/* Arch of Orazca	""
	 * Land
	 * Ascend
	 * |T: Add |C.
	 * |5, |T: Draw a card. Activate this ability only if you have the city's blessing. */

// Evolving Wilds - reprint from Rise of the Eldrazi

// Forsaken Sanctuary - reprint from Shadows over Innistrad

// Foul Orchard - reprint from Shadows over Innistrad

// Highland Lake - reprint from Shadows over Innistrad

// Stone Quarry - reprint from Shadows over Innistrad

// Woodland Stream - reprint from Shadows over Innistrad

// Plains, Island, Swamp, Mountain, Forest

/**********************
 * Planeswalker Decks *
 **********************/

	/* Vraska, Scheming Gorgon	|4|B|B
	 * Legendary Planeswalker - Vraska (5)
	 * +2: Creatures you control get +1/+0 until end of turn.
	 * -3: Destroy target creature.
	 * -10: Until end of turn, creatures you control gain deathtouch and "Whenever this creature deals damage to an opponent, that player loses the game." */

	/* Vampire Champion	|3|B => 0x2005bdd card_deadly_recluse
	 * Creature - Vampire Soldier 3/3
	 * Deathtouch */

	/* Vraska's Conquistador	|1|B
	 * Creature - Vampire Soldier 2/1
	 * Whenever ~ attacks or blocks, if you control a Vraska planeswalker, target opponent loses 2 life and you gain 2 life. */

	/* Vraska's Scorn	|2|B|B
	 * Sorcery
	 * Target opponent loses 4 life. You may search your library and/or graveyard for a card named Vraska, Scheming Gorgon, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

int card_angrath_minotaur_pirate(int player, int card, event_t event){
	/* Angrath, Minotaur Pirate	|4|B|R
	 * Legendary Planeswalker - Angrath (5)
	 * +2: ~ deals 1 damage to target opponent or planeswalker and each creature that player or that planeswalker's controller controls.
	 * -3: Return target Pirate card from your graveyard to the battlefield.
	 * -11: Destroy all creatures target opponent controls. ~ deals damage to that player equal to their total power. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_DAMAGE = 1,
		CHOICE_REANIMATE,
		CHOICE_KILL_DAMAGE
	};

	target_definition_t td;//target player or pw
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, TYPE_CREATURE );
	td_player.zone = TARGET_ZONE_PLAYERS;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select target Pirate card.");
	test.subtype = SUBTYPE_PIRATE;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int ab2 = generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		int p1 = 1;
		if( player == AI && count_counters(player, card, COUNTER_LOYALTY) > 1){
			CYCLE_ALL_CARDS(p, c, 	{
										if( p != player && in_play(p, c) && is_what(p, c, TYPE_CREATURE) && (get_toughness(p, c) - get_card_instance(p, c)->damage_on_card) == 1 ){
											p1 += 3;
										}
									};
			);
		}

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"1 damage to opp and opp creatures",	can_target(&td),						p1,		+2,
							"Resurrect a Pirate", 					ab2,									6,		-3,
							"Wipe creatures & damage",				opponent_is_valid_target(player, card),	15, 	-11);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DAMAGE ){
			new_pick_target(&td, "TARGET_OPPONENT_OR_PLANESWALKER", 0, 1);
		}
		if( choice == CHOICE_REANIMATE )
			generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);

		if( choice == CHOICE_KILL_DAMAGE )
			target_opponent(player, card);
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DAMAGE){
			if( validate_target(player, card, &td, 0) ){
				damage_target0(player, card, 1);
				new_damage_all(player, card, instance->targets[0].player, 1, NDA_ALL_CREATURES, NULL);
			}
		}

		if( choice == CHOICE_REANIMATE ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}

		if( choice == CHOICE_KILL_DAMAGE ){
			if( validate_target(player, card, &td_player, 0) ){
				int pow = get_power_sum(instance->targets[0].player);
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				new_manipulate_all(player, card, 1-player, &this_test, ACT_KILL_DESTROY);
				damage_target0(player, card, pow);
			}
		}
	}

	return planeswalker(player, card, event, 5);
}

	/* Angrath's Ambusher	|2|B
	 * Creature - Orc Pirate 2/3
	 * ~ gets +2/+0 as long as you control an Angrath planeswalker. */

	/* Swab Goblin	|1|R
	 * Creature - Goblin Pirate 2/2 */

	/* Angrath's Fury	|3|B|R
	 * Sorcery
	 * Destroy target creature. ~ deals 3 damage to target player or planeswalker. You may search your library and/or graveyard for a card named Angrath, Minotaur Pirate, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

// Cinder Barrens - reprint from Oath of the Gatewatch
