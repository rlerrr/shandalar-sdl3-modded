#include "manalink.h"

// ---- CARDS ----

int card_angels_trumpet(int player, int card, event_t event){
	/* CARD_ID_ANGELS_TRUMPET	3967
	Angel's Trumpet	|3
	Artifact
	All creatures have vigilance.
	At the beginning of each player's end step, tap all untapped creatures that player controls that didn't attack this turn.
	~ deals damage to the player equal to the number of creatures tapped this way. */

	if( ! is_humiliated(player, card, AL_STATIC) ){
		// All creatures have vigilance.
		if( event == EVENT_ABILITIES && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
			vigilance(affected_card_controller, affected_card, event);
		}
	}

	/* At the beginning of each player's end step, tap all untapped creatures that player controls that didn't attack this turn. ~ deals damage to the player
	 * equal to the number of creatures tapped this way. */
	if( eot_trigger(player, card, event) ){
		card_instance_t* inst;
		int count, dmg = 0;
		for (count = 0; count < active_cards_count[current_turn]; ++count){
			if ((inst = in_play(current_turn, count)) && is_what(current_turn, count, TYPE_CREATURE) && !(inst->state & (STATE_ATTACKED | STATE_TAPPED))){
				tap_card(current_turn, count);
				dmg++;
			}
		}
		if( dmg > 0 ){
			damage_player(current_turn, dmg, player, card);
		}
	}

	return 0;
}

int card_anthroplasm(int player, int card, event_t event){
	/* CARD_ID_ANTHROPLASM	3968
	Anthroplasm	|2|U|U
	Creature - Shapeshifter 0/0
	~ enters the battlefield with two +1/+1 counters on it.
	|X, |T: Remove all +1/+1 counters from ~ and put X +1/+1 counters on it. */

	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		int max =  0;
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			int i;
			for(i=0; i<99; i++){
				if( has_mana_for_activated_ability(player, card, MANACOST_X(i)) ){
					max = i;
				}
				else{
					break;
				}
			}
		}
		return max;
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int amount = count_1_1_counters(instance->parent_controller, instance->parent_card);
		remove_1_1_counters(player, card, instance->parent_controller, instance->parent_card, amount);
		add_1_1_counters(player, card, instance->parent_controller, instance->parent_card, instance->info_slot);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(-1), 0, NULL, NULL);
}

int card_archivist(int player, int card, event_t event){
	/* CARD_ID_ARCHIVIST	974
	Archivist	|2|U|U
	Creature - Human Wizard 1/1
	|T: Draw a card. */

	if (event == EVENT_ATTACK_RATING && affect_me(player, card)){
		ai_defensive_modifier += 80;
	}

	if (event == EVENT_BLOCK_RATING && affect_me(player, card)){
		ai_defensive_modifier -= 80;
	}

	if( event == EVENT_ACTIVATE ){
		int mod = 0;
		int total = get_total_available_lands(player);
		if( total <= 3 || total >= 6 ){
			mod = 24;
		}
		if( current_turn == player && current_phase >= PHASE_DECLARE_BLOCKERS ){
			mod += 24;
		}
		ai_modifier += mod;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_aura_flux(int player, int card, event_t event){
	/* CARD_ID_AURA_FLUX	3969
	Aura Flux	|2|U
	Enchantment
	Other enchantments have "At the beginning of your upkeep, sacrifice this enchantment unless you pay |2." */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int count = active_cards_count[current_turn]-1;
		while( count > -1 ){
				if( in_play(current_turn, count) && is_what(current_turn, count, TYPE_ENCHANTMENT) &&
					!(player == current_turn && count == card) )
				{
					int choice = 1;
					if( has_mana(current_turn, COLOR_ANY, 2) ){
						choice = do_dialog(current_turn, current_turn, count, -1, -1, " Pay upkeep\n Pass", 0);
						if( choice == 0 ){
							charge_mana(current_turn, COLOR_ANY, 2);
							if( spell_fizzled == 1 ){
								choice = 1;
							}
						}
					}
					if( choice == 1 ){
						kill_card(current_turn, count, KILL_SACRIFICE);
					}
				}
				count--;
		}
	}

	return global_enchantment(player, card, event);
}

int card_avalanche_riders(int player, int card, event_t event){
	/* CARD_ID_AVALANCHE_RIDERS	3970
	Avalanche Riders	|3|R
	Creature - Human Nomad 2/2
	Haste
	Echo |3|R (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, destroy target land. */

	haste( player, card, event );
	echo(player, card, event, MANACOST_XR(3, 1));
	return card_ogre_arsonist(player, card, event);
}

int card_beast_of_burden(int player, int card, event_t event){
	/*
	  Beast of Burden |6
	  Artifact Creature - Golem x/x
	  ~'s power and toughness are each equal to the number of creatures on the battlefield.
	*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		set_characteristic_pt(count_subtype(ANYBODY, TYPE_CREATURE, -1));
	}

	return 0;
}

int card_blessed_reversal(int player, int card, event_t event){
	/* CARD_ID_BLESSED_REVERSAL	958
	Blessed Reversal	|1|W
	Instant
	You gain 3 life for each creature attacking you. */

	if(event == EVENT_RESOLVE_SPELL ){
		int amount = 0;
		int count = 0;
		while( count < active_cards_count[1-player] ){
				if( in_play(1-player, count) && is_what(1-player, count, TYPE_CREATURE) ){
					if( is_attacking(1-player, count) && ! check_special_flags(1-player, count, SF_ATTACKING_PWALKER) ){
						amount++;
					}
				}
				count++;
		}
		gain_life(player, amount*3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_bone_shredder(int player, int card, event_t event){
	/* CARD_ID_BONE_SHREDDER	3972
	Bone Shredder	|2|B
	Creature - Minion 1/1
	Flying
	Echo |2|B (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, destroy target nonartifact, non|Sblack creature. */

	echo(player, card, event, MANACOST_XB(2, 1));

	return card_nekrataal(player, card, event);
}

int card_brink_of_madness(int player, int card, event_t event){
	/* CARD_ID_BRINK_OF_MADNESS	3974
	Brink of Madness	|2|B|B
	Enchantment
	At the beginning of your upkeep, if you have no cards in hand, sacrifice ~ and target opponent discards his or her hand. */

	if( current_turn == player && hand_count[player] < 1 && upkeep_trigger(player, card, event) ){
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;

		instance->targets[0].player = 1-player;
		instance->targets[0].card = -1;
		instance->number_of_targets = 1;
		if( valid_target(&td) ){
			new_discard_all(1-player, player);
		}
		kill_card(player, card, KILL_SACRIFICE);
	}

	return global_enchantment(player, card, event);
}

int card_cloud_of_faeries(int player, int card, event_t event){
	/* CARD_ID_CLOUD_OF_FAERIES	3977
	Cloud of Faeries	|1|U
	Creature - Faerie 1/1
	Flying
	When ~ enters the battlefield, untap up to two lands.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		untap_lands(player, card, 2);
	}

	return cycling(player, card, event, MANACOST_X(2));
}

int card_crop_rotation(int player, int card, event_t event){
	/* CARD_ID_CROP_ROTATION	1542
	Crop Rotation	|G
	Instant
	As an additional cost to cast ~, sacrifice a land.
	Search your library for a land card and put that card onto the battlefield. Then shuffle your library. */

	if( event == EVENT_CAN_CAST  ){
		if( basic_spell(player, card, event) ){
			return can_sacrifice_type_as_cost(player, 1, TYPE_LAND);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		basic_spell(player, card, event);
		if( spell_fizzled == 1 ){
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			return 0;
		}
		kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a land card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_crawlspace(int player, int card, event_t event){
	/* CARD_ID_CRAWLSPACE	3978
	Crawlspace	|3
	Artifact
	No more than two creatures can attack you each combat. */

	if( ! is_humiliated(player, card, AL_STATIC) ){
		no_more_than_x_creatures_can_attack(player, card, event, 1-player, 2);
	}
	return 0;
}

int card_defense_grid(int player, int card, event_t event){
	/*
	  Defense Grid |2
	  Artifact
	  Each spell costs {3} more to cast except during its controller's turn.
	*/
	if( ! is_humiliated(player, card, AL_STATIC) && event == EVENT_MODIFY_COST_GLOBAL ){
		if( ! is_what(affected_card_controller, affected_card, TYPE_LAND) && current_turn != affected_card_controller ){
			COST_COLORLESS+=3;
		}
	}

	return 0;
}

int card_defense_of_the_heart(int player, int card, event_t event){
	/* CARD_ID_DEFENSE_OF_THE_HEART	3983
	Defense of the Heart	|3|G
	Enchantment
	At the beginning of your upkeep, if an opponent controls three or more creatures, sacrifice ~,
		search your library for up to two creature cards, and put those cards onto the battlefield. Then shuffle your library. */

	if( !is_humiliated(player, card, AL_TRIG) && trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) &&
		current_turn == player && reason_for_trigger_controller == player )
	{
		int count = count_upkeeps(current_turn);
		if(event == EVENT_TRIGGER && count > 0 && count_subtype(1-player, TYPE_CREATURE, -1) > 2 ){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
				this_test.qty = 2;
				new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
				kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_defender_of_chaos(int player, int card, event_t event){
	/* CARD_ID_DEFENDER_OF_CHAOS	3981
	Defender of Chaos	|2|R
	Creature - Human Knight 2/1
	Flash
	Protection from |Swhite */

	// also code for Defender of the Law
	return flash(player, card, event);
}

int card_delusion_of_mediocrity(int player, int card, event_t event){
	/* CARD_ID_DELUSIONS_OF_MEDIOCRITY	3984
	Delusions of Mediocrity	|3|U
	Enchantment
	When ~ enters the battlefield, you gain 10 life.
	When ~ leaves the battlefield, you lose 10 life. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		gain_life(player, 10);
	}

	leaves_play(player, card, event, 1, 1);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		lose_life(player, 10);
	}

	return global_enchantment(player, card, event);
}

int card_deranged_hermit(int player, int card, event_t event){
	/* Deranged Hermit	|3|G|G
	 * Creature - Elf 1/1
	 * Echo |3|G|G
	 * When ~ enters the battlefield, put four 1/1 |Sgreen Squirrel creature tokens onto the battlefield.
	 * Squirrel creatures get +1/+1. */

	echo(player, card, event, MANACOST_XG(3, 2));

	boost_creature_type(player, card, event, SUBTYPE_SQUIRREL, 1, 1, 0, BCT_INCLUDE_SELF);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_SQUIRREL, 4);
	}

	return 0;
}

const char* target_is_attached_to_creature(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	card_instance_t* instance = get_card_instance(player, card);
	if (instance->damage_target_card >= 0 && is_what(instance->damage_target_player, instance->damage_target_card, TYPE_CREATURE))
		return NULL;
	else
		return "attached to a creature";
}

int card_devout_harpist(int player, int card, event_t event)
{
	/* Devout Harpist	|W
	 * Creature - Human 1/1
	 * |T: Destroy target Aura attached to a creature. */

  if (!IS_GAA_EVENT(event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
  td.required_subtype = SUBTYPE_AURA;
  td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td.extra = target_predicate_extra(target_is_attached_to_creature);

  if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td))
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
	}

  return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_LITERAL_PROMPT | GAA_CAN_TARGET, MANACOST0, 0, &td, "Select target Aura attached to a creature.");
}

int card_engineered_plague(int player, int card, event_t event){
	/*CARD_ID_ENGINEERED_PLAGUE	3987
	Engineered Plague	|2|B
	Enchantment
	As ~ enters the battlefield, choose a creature type.
	All creatures of the chosen type get -1/-1.*/

	if ( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = select_a_subtype(player, card);
	}

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS)
		&& in_play(player, card)
		&& ! is_humiliated(player, card, AL_STATIC)
		&& get_card_instance(player, card)->info_slot > 0
		&& has_subtype(affected_card_controller, affected_card, get_card_instance(player, card)->info_slot))
	{
		event_result--;
	}

	return global_enchantment(player, card, event);
}

int card_erase(int player, int card, event_t event){
	/*CARD_ID_ERASE	3988
	Erase	|W
	Instant
	Exile target enchantment.*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ENCHANTMENT", 1, NULL);
}

int card_eviscerator(int player, int card, event_t event){
	/*CARD_ID_EVISCERATOR	3989
	Eviscerator	|3|B|B
	Creature - Horror 5/5
	Protection from |Swhite
	When ~ enters the battlefield, you lose 5 life.*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		lose_life(player, 5);
	}

	return 0;
}

int card_expendable_troops(int player, int card, event_t event){
	/*CARD_ID_EXPENDABLE_TROOPS	3990
	Expendable Troops	|1|W
	Creature - Human Soldier 2/1
	|T, Sacrifice ~: ~ deals 2 damage to target attacking or blocking creature.*/

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 2, player, card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_LITERAL_PROMPT | GAA_CAN_TARGET |GAA_SACRIFICE_ME, MANACOST0, 0,
									&td, "Select target attacking or blocking creature.");
}

int card_faerie_conclave(int player, int card, event_t event){
	/*CARD_ID_FAERIE_CONCLAVE	3991
	Faerie Conclave	""
	Land
	~ enters the battlefield tapped.
	|T: Add |U to your mana pool.
	|1|U: ~ becomes a 2/1 |Sblue Faerie creature with flying until end of turn. It's still a land.*/

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return manland_normal(player, card, event, MANACOST_XU(1, 1));
}

int card_faerie_conclave_animated(int player, int card, event_t event){
	/*CARD_ID_FAERIE_CONCLAVE_ANIMATED	3992
	Faerie Conclave Animated	""
	Land Creature - Faerie 2/1
	Flying
	~ becomes a 2/1 |Sblue Faerie creature until end of turn. It's still a land.
	|T: Add |U to your mana pool.*/

	return manland_animated(player, card, event, MANACOST_XU(1, 1));
}

int card_fleeting_image(int player, int card, event_t event){
	/*CARD_ID_FLEETING_IMAGE	1037
	Fleeting Image	|2|U
	Creature - Illusion 2/1
	Flying (This creature can't be blocked except by creatures with flying or reach.)
	|1|U: Return ~ to its owner's hand.*/

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( in_play(instance->parent_controller, instance->parent_card) ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XU(1, 1), 0, NULL, NULL);
}

int card_forbidding_watchtower(int player, int card, event_t event){
	/*CARD_ID_FORBIDDING_WATCHTOWER	3994
	Forbidding Watchtower	""
	Land
	~ enters the battlefield tapped.
	|T: Add |W to your mana pool.
	|1|W: ~ becomes a 1/5 |Swhite Soldier creature until end of turn. It's still a land.*/

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return manland_normal(player, card, event, MANACOST_XW(1, 1));
}

int card_forbidding_watchtower_animated(int player, int card, event_t event){
	/*CARD_ID_FORBIDDING_WATCHTOWER_ANIMATED	3995
	Forbidding Watchtower Animated	""
	Land Creature - Soldier 1/5
	~ becomes a 1/5 |Swhite Soldier creature until end of turn. It's still a land.
	|T: Add |W to your mana pool.*/

	return manland_animated(player, card, event, MANACOST_XW(1, 1));
}

int card_frantic_search(int player, int card, event_t event){
	/* CARD_ID_FRANTIC_SEARCH	1395
	Frantic Search	|2|U
	Instant
	Draw two cards, then discard two cards. Untap up to three lands. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 24;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		multidiscard(player, 2, 0);
		untap_lands(player, card, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);;
}

int card_ghitu_encampment(int player, int card, event_t event){
	/* CARD_ID_GHITU_ENCAMPMENT	3997
	Ghitu Encampment	""
	Land
	~ enters the battlefield tapped.
	|T: Add |R to your mana pool.
	|1|R: ~ becomes a 2/1 |Sred Warrior creature with first strike until end of turn. It's still a land. (It deals combat damage before creatures without first strike.)*/

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return manland_normal(player, card, event, MANACOST_XR(1, 1));
}

int card_ghitu_encampment_animated(int player, int card, event_t event){
	return manland_animated(player, card, event, MANACOST_XR(1, 1));
}

int card_ghitu_slinger(int player, int card, event_t event){
	/* Ghitu Slinger	|2|R	0x2002bb3
	 * Creature - Human Nomad 2/2
	 * Echo |2|R
	 * When ~ enters the battlefield, it deals 2 damage to any target. */
	echo(player, card, event, MANACOST_XR(2, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, 2);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_ghitu_war_cry(int player, int card, event_t event){
	/* CARD_ID_GHITU_WAR_CRY	4001
	Ghitu War Cry	|2|R
	Enchantment
	|R: Target creature gets +1/+0 until end of turn. */

	// Used externally
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
											instance->targets[0].player, instance->targets[0].card, 1, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_R(1), 0, &td, "TARGET_CREATURE");
}

int card_goblin_welder(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_WELDER	4003
	Goblin Welder	|R
	Creature - Goblin Artificer 1/1
	|T: Choose target artifact a player controls and target artifact card in that player's graveyard.
	If both targets are still legal as this ability resolves, that player simultaneously sacrifices the artifact and returns the artifact card to the battlefield. */

	if( ! is_unlocked(player, card, event, 5) ){ return 0; }

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td0;
	default_target_definition(player, card, &td0, TYPE_ARTIFACT);
	td0.allowed_controller = player;
	td0.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_ARTIFACT);
	td1.allowed_controller = 1-player;
	td1.preferred_controller = 1-player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ARTIFACT);

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card.");

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL) ){
			if( count_graveyard_by_type(player, TYPE_ARTIFACT) > 0 && target_available(player, card, &td0) && ! graveyard_has_shroud(player) ){
				return 1;
			}
			if( count_graveyard_by_type(1-player, TYPE_ARTIFACT) > 0  && target_available(player, card, &td1) && ! graveyard_has_shroud(1-player) ){
				return 1;
			}
		}
	}
	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		char msg[100];
		if( charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) ){
			target_definition_t td3;
			default_target_definition(player, card, &td3, TYPE_ARTIFACT);
			if( count_graveyard_by_type(player, TYPE_ARTIFACT) > 0 && target_available(player, card, &td0) && ! graveyard_has_shroud(player) ){
				td3 = td0;
				strcpy(msg, "Select target artifact you control");
				if( count_graveyard_by_type(player, TYPE_ARTIFACT) > 0 && target_available(player, card, &td1) && ! graveyard_has_shroud(player) ){
					td3.allowed_controller = ANYBODY;
					strcpy(msg, "Select target artifact.");
				}
			}
			else{
				strcpy(msg, "Select target artifact your opponent controls");
				td3 = td1;
			}
			if( new_pick_target(&td3, msg, 0, 1 | GS_LITERAL_PROMPT) ){
				int mode = AI_MAX_CMC;
				if( instance->targets[0].player != player ){
					mode = AI_MIN_CMC;
				}
				if( select_target_from_grave_source(player, card, instance->targets[0].player, 0, mode, &this_test, 1) != -1 ){
					tap_card(player, card);
				}
				else{
					spell_fizzled = 1;
				}
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION){
		if( valid_target(&td2) ){
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				if( can_sacrifice(player, instance->targets[0].player, 1, TYPE_ARTIFACT, 0) ){
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
				}
				reanimate_permanent(instance->targets[0].player, -1, instance->targets[0].player, selected, REANIMATE_DEFAULT);
			}
		}
	}

	return 0;
}

int card_grim_monolith (int player, int card, event_t event){
	/* CARD_ID_GRIM_MONOLITH	1509
	Grim Monolith	|2
	Artifact
	~ doesn't untap during your untap step.
	|T: Add |C|C|C to your mana pool.
	|4: Untap ~. */

	return monolith(player, card, event, 4);
}

int card_harmonic_convergence(int player, int card, event_t event){
	/* CARD_ID_HARMONIC_CONVERGENCE	4005
	Harmonic Convergence	|2|G
	Instant
	Put all enchantments on top of their owners' libraries. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ENCHANTMENT);
		new_manipulate_all(player, card, 2, &this_test, ACT_PUT_ON_TOP);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);;
}

int card_hidden_gibbons(int player, int card, event_t event){
	/* CARD_ID_HIDDEN_GIBBONS	4006
	Hidden Gibbons	|G
	Enchantment
	When an opponent casts an instant spell, if ~ is an enchantment, ~ becomes a 4/4 Ape creature. */

	return hidden_enchantment(player, card, event, TYPE_INSTANT | TYPE_INTERRUPT, NULL, SUBTYPE_APE);
}

int card_hope_and_glory(int player, int card, event_t event){
	/* CARD_ID_HOPE_AND_GLORY	4007
	Hope and Glory	|1|W
	Instant
	Untap two target creatures. Each of them gets +1/+1 until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<2; i++){
			if( validate_target(player, card, &td, i) ){
				pump_until_eot(player, card, instance->targets[i].player, instance->targets[i].card, 1, 1);
				untap_card(instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 2, NULL);
}

int card_impending_disaster(int player, int card, event_t event){
	/* CARD_ID_IMPENDING_DISASTER	4008
	Impending Disaster	|1|R
	Enchantment
	At the beginning of your upkeep, if there are seven or more lands on the battlefield, sacrifice ~ and destroy all lands. */

	if( !is_humiliated(player, card, AL_TRIG) && trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) &&
		current_turn == player && reason_for_trigger_controller == player )
	{
		int count = count_upkeeps(current_turn);
		if(event == EVENT_TRIGGER && count > 0 && count_subtype(ANYBODY, TYPE_LAND, -1) > 6 ){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_LAND);
				new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
				kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_iron_maiden(int player, int card, event_t event){
	/* CARD_ID_IRON_MAIDEN	4010
	Iron Maiden	|3
	Artifact
	At the beginning of each opponent's upkeep, ~ deals X damage to that player, where X is the number of cards in his or her hand minus 4. */

	upkeep_trigger_ability(player, card, event, 1-player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int dmg = hand_count[1-player]-4;
		if( dmg ){
			damage_player(1-player, dmg, player, card);
		}
	}

	return 0;
}

static const char* dead_artifact_creature(int who_chooses, int player, int card, int unused_source_player, int unused_source_card){
	if( is_what(player, card, TYPE_CREATURE) && is_what(player, card, TYPE_ARTIFACT) ){
		if( get_card_instance(player, card)->kill_code == KILL_DESTROY ){
			if( who_chooses == HUMAN ){
				return NULL;
			}
			if( who_chooses == AI ){
				if( can_be_regenerated(player, card) ){
					return NULL;
				}
			}
		}
	}

	return "must be an artifact creature to regenerate.";
}

int card_jhoira_toolbox(int player, int card, event_t event){
/* CARD_ID_JHOIRAS_TOOLBOX	4012
Jhoira's Toolbox	|2
Artifact Creature - Insect 1/1
|2: Regenerate target artifact creature. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(dead_artifact_creature);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( land_can_be_played & LCBP_REGENERATION ){
			if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_REGENERATION | GAA_LITERAL_PROMPT, MANACOST_X(2), 0,
				&td, NULL) )
			{
				return 99;
			}
		}
	}

	if( event == EVENT_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0,
										&td, "Select target artifact creature to regenerate.");
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) && can_be_regenerated(instance->targets[0].player, instance->targets[0].card) ){
			regenerate_target( instance->targets[0].player, instance->targets[0].card );
		}
	}

	return 0;
}

int card_karmic_guide(int player, int card, event_t event){
	/* CARD_ID_KARMIC_GUIDE	4013
	Karmic Guide	|3|W|W
	Creature - Angel Spirit 2/2
	Flying, protection from |Sblack
	Echo |3|W|W (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, return target creature card from your graveyard to the battlefield. */

	echo(player, card, event, MANACOST_XW(3, 2));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_CMC, &this_test);
		}
	}

	return 0;
}

int card_knighthood(int player, int card, event_t event){
	/* CARD_ID_KNIGHTHOOD	4015
	Knighthood	|2|W
	Enchantment
	Creatures you control have first strike. */

	boost_creature_type(player, card, event, -1, 0, 0, KEYWORD_FIRST_STRIKE, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);
	return global_enchantment(player, card, event);
}

// lone wolf --> thorn elemental

int card_lurking_skirge(int player, int card, event_t event){
	/* CARD_ID_LURKING_SKIRGE	4017
	Lurking Skirge	|1|B
	Enchantment
	When a creature is put into an opponent's graveyard from the battlefield, if ~ is an enchantment, ~ becomes a 3/2 Imp creature with flying. */

	double_faced_card(player, card, event);

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		count_for_gfp_ability(player, card, event, 1-player, TYPE_CREATURE, 0);
	}

	if( in_play(player, card) && resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		add_a_subtype(player, card, SUBTYPE_IMP);
		get_card_instance(player, card)->targets[12].card = get_internal_card_id_from_csv_id(CARD_ID_LURKING_SKIRGE_ANIMATED);
	}

	return global_enchantment(player, card, event);
}

// lukirng skirge animated --> vanilla

static int effect_memory_jar(int player, int card, event_t event){

	if( eot_trigger(player, card, event ) ){
		card_instance_t *instance = get_card_instance(player, card);
		new_discard_all(instance->targets[0].player, player);
		int i;
		for(i=1; i<19; i++){
			int iid = instance->targets[i].player;
			if( iid == -1 ){
				break;
			}
			if( check_rfg(instance->targets[0].player, cards_data[iid].id) ){
				add_card_to_hand(instance->targets[0].player, iid);
				remove_card_from_rfg(instance->targets[0].player, cards_data[iid].id);
			}
			iid = instance->targets[i].card;
			if( iid == -1 ){
				break;
			}
			if( check_rfg(instance->targets[0].player, cards_data[iid].id) ){
				add_card_to_hand(instance->targets[0].player, iid);
				remove_card_from_rfg(instance->targets[0].player, cards_data[iid].id);
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_memory_jar(int player, int card, event_t event){
	/* CARD_ID_MEMORY_JAR	4019
	Memory Jar	|5
	Artifact
	|T, Sacrifice ~: Each player exiles all cards from his or her hand face down and draws seven cards.
	At the beginning of the next end step, each player discards his or her hand and returns to his or her hand each card he or she exiled this way. */

	// Used externally
	if( event == EVENT_RESOLVE_ACTIVATION ){
		// RFG hands
		APNAP(p,{
					int legacy = create_legacy_effect(player, card, &effect_memory_jar);
					card_instance_t *instance = get_card_instance(player, legacy);
					instance->targets[0].player = p;
					int count = active_cards_count[p]-1;
					int pos = 1;
					while( count > -1 ){
							if( in_hand(p, count) ){
								int iid = get_original_internal_card_id(p, count);
								rfg_card_in_hand(p, count);
								while( pos < 19 ){
										if( instance->targets[pos].player == -1 ){
											instance->targets[pos].player = iid;
											break;
										}
										if( instance->targets[pos].card == -1 ){
											instance->targets[pos].card = iid;
											pos++;
											break;
										}
								}
							}
							count--;
					}
					draw_cards(p, 7);
				}
		);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST0, 0, NULL, NULL);
}


int card_martyrs_cause(int player, int card, event_t event){
	/* Martyr's Cause	|2|W	0x2003a68
	 * Enchantment
	 * Sacrifice a creature: The next time a source of your choice would deal damage to any target this turn, prevent that damage. */
	return prevent_damage_sacrificing_a_creature(player, card, event, 2);
}

int card_might_of_oaks(int player, int card, event_t event){
	/*
	  Might of Oaks |3|G
	  Instant
	  Target creature gets +7/+7 until end of turn.
	*/
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 7, 7, 0, 0);
}

int card_miscalculation(int player, int card, event_t event){
	/* Miscalculation	|1|U
	 * Instant
	 * Counter target spell unless its controller pays |2.
	 * Cycling |2 */

	if( ! IS_GS_EVENT(player, card, event) ){
		return us_cycling(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 0, NULL);
}

int card_molten_hydra(int player, int card, event_t event){
	/* Molten Hydra	|1|R	0x2003a77
	 * Creature - Hydra 1/1
	 * |1|R|R: Put a +1/+1 counter on ~.
	 * |T, Remove all +1/+1 counters from ~: ~ deals damage to any target equal to the number of +1/+1 counters removed this way. */
	if( event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST ){
		if( current_phase < PHASE_MAIN2 ){
			return generic_shade(player, card, event, 0, MANACOST_XR(1, 2), 1, 1, 0, 0);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_PUMP = 1,
		CHOICE_DAMAGE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_XR(1, 2), 0, NULL, NULL) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int abils[3] = {
						0,
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XR(1, 2), 0, NULL, NULL),
						generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_AUTOCHOOSE_IF_1,
							"Add +1/+1 counter", abils[1], 5,
							"Damage target", abils[2], current_phase >= PHASE_MAIN2 && count_1_1_counters(player, card) ? 10 : 1);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		SET_BYTE0(instance->info_slot) = choice;
		if( choice == CHOICE_PUMP ){
			return generic_activated_ability(player, card, event, 0, MANACOST_XR(1, 2), 0, NULL, NULL);
		}
		if( choice == CHOICE_DAMAGE ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_ANY");
			if( spell_fizzled != 1 ){
				int amount = count_1_1_counters(player, card);
				SET_BYTE1(instance->info_slot) = amount;
				remove_1_1_counters(player, card, player, card, amount);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = BYTE0(instance->info_slot);
		if( choice == CHOICE_PUMP ){
			add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
		}
		if( choice == CHOICE_DAMAGE ){
			if( valid_target(&td) ){
				damage_target0(player, card, BYTE1(instance->info_slot));
			}
		}
	}

	return 0;
}

int card_mother_of_runes(int player, int card, event_t event){
	/* CARD_ID_MOTHER_OF_RUNES	4022
	Mother of Runes	|W
	Creature - Human Cleric 1/1
	|T: Target creature you control gains protection from the color of your choice until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card,
									instance->targets[0].player, instance->targets[0].card,
									0, 0, select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_multanis_acolyte(int player, int card, event_t event){
	/* CARD_ID_MULTANIS_ACOLYTE	4023
	Multani's Acolyte	|G|G
	Creature - Elf 2/1
	Echo |G|G (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, draw a card. */

	echo(player, card, event, MANACOST_G(2));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	return 0;
}

int card_multani_maro_sorcerer(int player, int card, event_t event){
	/* Multani, Maro-Sorcerer	|4|G|G
	 * Legendary Creature - Elemental 100/100
	 * Shroud
	 * ~'s power and toughness are each equal to the total number of cards in all players' hands. */

	check_legend_rule(player, card, event);

	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)){
		set_characteristic_pt(hand_count[0] + hand_count[1]);
	}

	return 0;
}

int card_multanis_presence(int player, int card, event_t event){
	/* CARD_ID_MULTANIS_PRESENCE	4024
	Multani's Presence	|G
	Enchantment
	Whenever a spell you've cast is countered, draw a card. */

	if( event == EVENT_COUNTERSPELL && affected_card_controller == player ){
		draw_cards(player, 1);
	}

	return global_enchantment(player, card, event);
}

int card_no_mercy(int player, int card, event_t event){
	/* CARD_ID_NO_MERCY	4026
	No Mercy	|2|B|B
	Enchantment
	Whenever a creature deals damage to you, destroy it. */

	// Used externally
	card_instance_t *instance = get_card_instance(player, card);

	if( is_humiliated(player, card, AL_TRIG) ){
		return 0;
	}

	if( event == EVENT_DEAL_DAMAGE ){
		card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_card == -1 && damage->damage_target_player == player && !damage_is_to_planeswalker(damage) ){
				if( is_what(damage->damage_source_player, damage->damage_source_card, TYPE_CREATURE) ){
					int good = 0;
					if( damage->info_slot > 0 ){
						good = 1;
					}
					else{
						card_instance_t *trg = get_card_instance(damage->damage_source_player, damage->damage_source_card);
						if( trg->targets[16].player > 0 ){
							good = 1;
						}
					}

					if( good == 1 ){
						if( instance->info_slot < 0 ){
							instance->info_slot = 0;
						}
						instance->targets[instance->info_slot].player = damage->damage_source_player;
						instance->targets[instance->info_slot].card = damage->damage_source_card;
						instance->info_slot++;
					}
				}
			}
		}
	}

	if( instance->info_slot > 0 && trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) &&
		reason_for_trigger_controller == player ){
		if(event == EVENT_TRIGGER){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				int i;
				for(i=0;i<instance->info_slot;i++){
					if( instance->targets[i].player != -1 && instance->targets[i].card != -1 &&
						in_play(instance->targets[i].player, instance->targets[i].card)
					  ){
						kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
					}
				}
				instance->info_slot = 0;
		}
	}

	return global_enchantment(player, card, event);
}

int card_opal_avenger(int player, int card, event_t event){
	/* CARD_ID_OPAL_AVENGER	4027
	Opal Avenger	|2|W
	Enchantment
	When you have 10 or less life, if ~ is an enchantment, ~ becomes a 3/5 Soldier creature. */

	double_faced_card(player, card, event);
	if( event == EVENT_STATIC_EFFECTS && life[player] <= 10 ){
		add_a_subtype(player, card, SUBTYPE_SOLDIER);
		get_card_instance(player, card)->targets[12].card = get_internal_card_id_from_csv_id(CARD_ID_OPAL_AVENGER_ANIMATED);
	}
	return global_enchantment(player, card, event);
}

// opal avenger animated --> vanilla

int card_opal_champion(int player, int card, event_t event){
	/* CARD_ID_OPAL_CHAMPION	4028
	Opal Champion	|2|W
	Enchantment
	When an opponent casts a creature spell, if ~ is an enchantment, ~ becomes a 3/3 Knight creature with first strike. */

	return hidden_enchantment(player, card, event, TYPE_CREATURE, NULL, SUBTYPE_TREEFOLK);
}

// opal champion animated --> vanilla

int card_opportunity(int player, int card, event_t event){
	/*
	  Opportunity |4|U|U
	  Instant
	  Target player draws four cards.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = ANYBODY;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
		if( spell_fizzled != 1 ){
			ai_modifier_for_targeted_card_drawing(player, card, 0, 4);
		}
		return 0;
	}

	if(event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			draw_cards(get_card_instance(player, card)->targets[0].player, 4);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_ostracize(int player, int card, event_t event){
	/* CARD_ID_OSTRACIZE	4029
	Ostracize	|B
	Sorcery
	Target opponent reveals his or her hand. You choose a creature card from it. That player discards that card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			ec_definition_t ec;
			default_ec_definition(instance->targets[0].player, player, &ec);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
			new_effect_coercion(&ec, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

int card_palinchron(int player, int card, event_t event){
	/* CARD_ID_PALINCHRON	1340
	Palinchron	|5|U|U
	Creature - Illusion 4/5
	Flying
	When ~ enters the battlefield, untap up to seven lands.
	|2|U|U: Return ~ to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		untap_lands(player, card, 7);
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance( player, card );
		if( in_play(instance->parent_controller, instance->parent_card) ){
			bounce_permanent( instance->parent_controller, instance->parent_card );
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 2), 0, NULL, NULL);
}

int card_peace_and_quiet(int player, int card, event_t event){
	/* CARD_ID_PEACE_AND_QUIET	4031
	Peace and Quiet	|1|W
	Instant
	Destroy two target enchantments. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<2; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ENCHANTMENT", 2, NULL);
}

int card_phyrexian_broodlings(int player, int card, event_t event)
{
  /* Phyrexian Broodlings	|1|B|B
   * Creature - Minion 2/2
   * |1, Sacrifice a creature: Put a +1/+1 counter on ~. */
  card_instance_t* instance = get_card_instance(player, card);

  if (event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST)
	{
	  test_definition_t test;
	  new_default_test_definition(&test, TYPE_CREATURE, "");
	  test.not_me = 1;

	  int num_can_sac = max_can_sacrifice_as_cost(player, card, &test);
	  if (num_can_sac <= 0)
		return 0;

	  return generic_shade_amt_can_pump(player, card, 1, 0, MANACOST_X(1), num_can_sac);
	}

  if (event == EVENT_RESOLVE_ACTIVATION)
	{
	  if (in_play(instance->parent_controller, instance->parent_card))
		add_1_1_counter(player, card, instance->parent_controller, instance->parent_card);
	}

  return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE, MANACOST_X(1), 0, NULL, NULL);
}

static int debuff_for_T_sac(int player, int card, event_t event, int powmod, int tghmod){
	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		card_instance_t* inst = get_card_instance(player, card);
		pump_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, powmod, tghmod);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET,
									 MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_phyrexian_denouncer(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_DENOUNCER	4035
	 * Phyrexian Denouncer	|1|B
	 * Creature - Phyrexian Carrier 1/1
	 * |T, Sacrifice ~: Target creature gets -1/-1 until end of turn. */

	return debuff_for_T_sac(player, card, event, -1, -1);
}

int card_phyrexian_debaser(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_DEBASER	4033
	 * Phyrexian Debaser	|3|B
	 * Creature - Phyrexian Carrier 2/2
	 * Flying
	 * |T, Sacrifice ~: Target creature gets -2/-2 until end of turn. */

	return debuff_for_T_sac(player, card, event, -2, -2);
}

int card_phyrexian_defiler(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_DEFILER	4034
	 * Phyrexian Defiler	|2|B|B
	 * Creature - Phyrexian Carrier 3/3
	 * |T, Sacrifice ~: Target creature gets -3/-3 until end of turn. */

	return debuff_for_T_sac(player, card, event, -3, -3);
}

int card_phyrexian_plaguelord(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_PLAGUELORD	1113
	Phyrexian Plaguelord	|3|B|B
	Creature - Carrier 4/4
	|T, Sacrifice ~: Target creature gets -4/-4 until end of turn.
	Sacrifice a creature: Target creature gets -1/-1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_SAC_ME = 1,
		CHOICE_SAC_OTHER
	};

	if (event == EVENT_CAN_ACTIVATE){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL) ){
			return 1;
		}
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
		if( spell_fizzled == 1 ){
			return 0;
		}
		int orig_tp = instance->targets[0].player;
		int orig_tc = instance->targets[0].card;
		int abils[3] = {0,
						(! is_tapped(player, card) && can_sacrifice_this_as_cost(player, card) ? 1 : 0),
						can_sacrifice_type_as_cost(player, 1, TYPE_CREATURE)
		};
		int priorities[3] = {
							0,
							get_toughness(orig_tp, orig_tc) <= 4 ? 5 : 1,
							get_toughness(orig_tp, orig_tc) == 1 ? 10 : 1
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Sacrifice self for -4/-4", 	abils[1], priorities[1],
							"Sacrifice creature for -1/-1", abils[2], priorities[2]);
		if( ! choice ){
			instance->number_of_targets = 0;
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_SAC_ME ){
			kill_card(player, card, KILL_SACRIFICE);
		}
		if( choice == CHOICE_SAC_OTHER ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			if (!sac){
				instance->number_of_targets = 0;
				cancel = 1;
				return 0;
			}
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			instance->targets[0].player = orig_tp;
			instance->targets[0].card = orig_tc;
			instance->number_of_targets = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			if( instance->info_slot == CHOICE_SAC_ME ){
				pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -4, -4);
			}
			if( instance->info_slot == CHOICE_SAC_OTHER ){
				pump_until_eot_merge_previous(instance->parent_controller, instance->parent_card,
												instance->targets[0].player, instance->targets[0].card, -1, -1);
			}
		}
	}

	return 0;
}

int card_phyrexian_reclamation(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_RECLAMATION	4036
	Phyrexian Reclamation	|B
	Enchantment
	|1|B, Pay 2 life: Return target creature card from your graveyard to your hand. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XB(1, 1), 2, NULL, NULL,
														0, &test, GS_GRAVE_RECYCLER);
		if( spell_fizzled != 1 ){
			card_instance_t *instance = get_card_instance(player, card);
			int iid = get_grave(player)[instance->targets[0].player];
			ai_modifier += cards_ptr[cards_data[iid].id]->ai_base_value;
			if( life[player] < 6 ){
				ai_modifier -= 96;
			}
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XB(1, 1), 2, NULL, NULL,
															0, &test, GS_GRAVE_RECYCLER);
}

int card_planar_collapse(int player, int card, event_t event){
	/* CARD_ID_PLANAR_COLLAPSE	4037
	Planar Collapse	|1|W
	Enchantment
	At the beginning of your upkeep, if there are four or more creatures on the battlefield, sacrifice ~ and destroy all creatures.
	They can't be regenerated. */

	if( current_turn == player && trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) ){
		if(event == EVENT_TRIGGER && count_subtype(ANYBODY, TYPE_CREATURE, -1) > 3){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				state_untargettable(player, card, 1);
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				new_manipulate_all(player, card, 2, &this_test, ACT_KILL_BURY);
				state_untargettable(player, card, 0);
				kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_purify(int player, int card, event_t event){
	/* CARD_ID_PURIFY	4038
	Purify	|3|W|W
	Sorcery
	Destroy all artifacts and enchantments. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ENCHANTMENT | TYPE_ARTIFACT);
		new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_SACRIFICE);
	}

	return basic_spell(player, card, event);;
}

int card_pyromancy(int player, int card, event_t event){
	/* Pyromancy	|2|R|R	0x2003aa9
	 * Enchantment
	 * |3, Discard a card at random: ~ deals damage to any target equal to the converted mana cost of the discarded card. */
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_DISCARD | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_ANY");
		if( spell_fizzled != 1 ){
			int count = active_cards_count[player]-1;
			int hand_array[60];
			int hand_index = 0;
			while(count > -1 ){
					if( in_hand(player, count) ){
						hand_array[hand_index] = count;
						hand_index++;
					}
					count--;
			}
			int discarded = internal_rand(hand_index);
			instance->info_slot = get_cmc(player, hand_array[discarded]);
			discard_card(player, hand_array[discarded]);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) && instance->info_slot > 0 ){
			damage_target0(player, card, instance->info_slot);
		}
	}

	return 0;
}

int card_quicksilver_amulet(int player, int card, event_t event){
	/* CARD_ID_QUICKSILVER_AMULET	4041
	Quicksilver Amulet	|4
	Artifact
	|4, |T: You may put a creature card from your hand onto the battlefield. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
	this_test.zone = TARGET_ZONE_HAND;

	if( event == EVENT_ACTIVATE && player == AI){
		this_test.cmc = 4;
		this_test.cmc_flag = 2;
		if( ! check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
			ai_modifier -= 48;
		}
		if( current_turn == 1-player && current_phase < PHASE_DECLARE_BLOCKERS ){
			ai_modifier += 48;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), 0, NULL, NULL);
}

int card_rack_and_ruin(int player, int card, event_t event){
	/* CARD_ID_RACK_AND_RUIN	4042
	Rack and Ruin	|2|R
	Instant
	Destroy two target artifacts. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<2; i++){
			if( validate_target(player, card, &td, i) ){
				kill_card(instance->targets[i].player, instance->targets[i].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 2, NULL);
}

int card_radiants_dragoons(int player, int card, event_t event){
	/* CARD_ID_RADIANTS_DRAGOONS	4043
	Radiant's Dragoons	|3|W
	Creature - Human Soldier 2/5
	Echo |3|W (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, you gain 5 life.*/

	echo(player, card, event, MANACOST_XW(3, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
	   gain_life(player, 5);
	}

	return 0;
}

int card_radiants_judgement(int player, int card, event_t event){
	/* CARD_ID_RADIANTS_JUDGMENT	4044
	Radiant's Judgment	|2|W
	Instant
	Destroy target creature with power 4 or greater.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return us_cycling(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.power_requirement = 4 | TARGET_PT_GREATER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature with Power 4 or greater.",
						1, NULL);
}

int card_radiant_archangel(int player, int card, event_t event){
	/* CARD_ID_RADIANT_ARCHANGEL	4045
	Radiant, Archangel	|3|W|W
	Legendary Creature - Angel 3/3
	Flying, vigilance
	~ gets +1/+1 for each other creature with flying on the battlefield. */

	check_legend_rule(player, card, event);

	vigilance(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS)  && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		this_test.not_me = 1;
		event_result += check_battlefield_for_special_card(player, card, ANYBODY, CBFSC_GET_COUNT, &this_test);
	}

	return 0;
}

int card_rancor(int player, int card, event_t event){
	/* CARD_ID_RANCOR	4046
	Rancor	|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+0 and has trample.
	When ~ is put into a graveyard from the battlefield, return ~ to its owner's hand. */

	// original code : 01203F1F

	immortal_enchantment(player, card, event);

	return generic_aura(player, card, event, player, 2, 0, KEYWORD_TRAMPLE, 0, 0, 0, 0);
}

int card_raven_familiar(int player, int card, event_t event){
	/* CARD_ID_RAVEN_FAMILIAR	4048
	Raven Familiar	|2|U
	Creature - Bird 1/2
	Flying
	Echo |2|U (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, look at the top three cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order.*/

	echo(player, card, event, MANACOST_XU(2, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		impulse_effect(player, 3, 0);
	}

	return 0;
}

int card_rebuild(int player, int card, event_t event){
	/* CARD_ID_REBUILD	4049
	Rebuild	|2|U
	Instant
	Return all artifacts to their owners' hands.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return us_cycling(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ARTIFACT);
		new_manipulate_all(player, card, 2, &this_test, ACT_BOUNCE);
		kill_card(player, card, KILL_SACRIFICE);
	}

	return basic_spell(player, card, event);;
}

int card_repopulate(int player, int card, event_t event){

	/* Repopulate	|1|G
	 * Instant
	 * Shuffle all creature cards from target player's graveyard into that player's library.
	 * Cycling |2 */

	if( IS_ACTIVATING_FROM_HAND(event) ){
		return us_cycling(player, card, event);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			const int* grave = get_grave(instance->targets[0].player);
			int count = count_graveyard(instance->targets[0].player)-1;
			while( count > -1 ){
					if( is_what(-1, grave[count], TYPE_CREATURE) ){
						from_graveyard_to_deck(instance->targets[0].player, count, 2);
					}
					count--;
			}
			// Shuffling a set into a library still shuffles when that set is empty.
			shuffle(instance->targets[0].player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_ring_of_gix(int player, int card, event_t event){
	/* CARD_ID_RING_OF_GIX	4051
	Ring of Gix	|3
	Artifact
	Echo |3 (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	|1, |T: Tap target artifact, creature, or land. */

	echo(player, card, event, MANACOST_X(3));

	return card_icy_manipulator(player, card, event);
}

static int scrapheap_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SCRAPHEAP ){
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
					}
				}
				if( get_owner(affected_card_controller, affected_card) == player ){
					count_for_gfp_ability(player, card, event, ANYBODY, TYPE_ARTIFACT | TYPE_ENCHANTMENT, NULL);
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			gain_life(player, 1);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}

int card_scrapheap(int player, int card, event_t event){
	/* CARD_ID_SCRAPHEAP	4053
	Scrapheap	|3
	Artifact
	Whenever an artifact or enchantment is put into your graveyard from the battlefield, you gain 1 life. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if(inst->info_slot_fn == scrapheap_effect)
        {
          if ( (inst->damage_target_player == player && inst->damage_target_card == card) ||
						(inst->targets[0].player == player && inst->targets[0].card == card) )
					{
						found = 1;
						break;
					}
				}
			}
		}
		if( ! found ){
			int legacy = create_targetted_legacy_effect(player, card, &scrapheap_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY && get_owner(affected_card_controller, affected_card) == player ){
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_ARTIFACT | TYPE_ENCHANTMENT, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			for (; amount > 0; --amount){	// so things triggering see multiple instances{
				gain_life(player, 1);
			}

		}
	}

	return 0;
}

int card_second_chance(int player, int card, event_t event){
	/* CARD_ID_SECOND_CHANCE	4054
	Second Chance	|2|U
	Enchantment
	At the beginning of your upkeep, if you have 5 or less life, sacrifice ~ and take an extra turn after this one. */

	if( life[player] <= 5 && current_turn == player && upkeep_trigger(player, card, event) ){
		if( ! check_special_flags2(player, card, SF2_CANNOT_BE_SACRIFICED) ){
			time_walk_effect(player, card);
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_sick_and_tired(int player, int card, event_t event){
	/* CARD_ID_SICK_AND_TIRED	4056
	Sick and Tired	|2|B
	Instant
	Two target creatures each get -1/-1 until end of turn. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<2; i++){
			if( validate_target(player, card, &td, i) ){
				pump_until_eot(player, card, instance->targets[i].player, instance->targets[i].card, -1, -1);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 2, NULL);
}

int card_simian_grunts(int player, int card, event_t event){
	/* CARD_ID_SIMIAN_GRUNTS	4058
	Simian Grunts	|2|G
	Creature - Ape 3/4
	Flash
	Echo |2|G (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)*/

	echo(player, card, event, MANACOST_XG(2, 1));

	return flash(player, card, event);
}

int card_snap2(int player, int card, event_t event){
	/* CARD_ID_SNAP	1344
	Snap	|1|U
	Instant
	Return target creature to its owner's hand. Untap up to two lands. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			untap_lands(player, card, 2);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_spawning_pool(int player, int card, event_t event){
	/* CARD_ID_SPAWNING_POOL	4062
	Spawning Pool	""
	Land
	~ enters the battlefield tapped.
	|T: Add |B.
	|1|B: ~ becomes a 1/1 |Sblack Skeleton creature with "|B: Regenerate this creature" until end of turn. It's still a land.
	(If it regenerates, the next time it would be destroyed this turn, it isn't. Instead tap it, remove all damage from it, and remove it from combat.) */

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return manland_normal(player, card, event, MANACOST_XB(1, 1));
}

int card_spawning_pool_animated(int player, int card, event_t event){

	if( ! paying_mana() && IS_GAA_EVENT(event) ){
		return regeneration(player, card, event, MANACOST_B(1));
	}

	return manland_animated(player, card, event, MANACOST_XB(1, 1));
}

int card_subversion(int player, int card, event_t event){
	/* CARD_ID_SUBVERSION	4064
	Subversion	|3|B|B
	Enchantment
	At the beginning of your upkeep, each opponent loses 1 life. You gain life equal to the life lost this way. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int result = lose_life(1-player, 1);
		gain_life(player, result);
	}

	return global_enchantment(player, card, event);
}

int card_swat(int player, int card, event_t event){
	/* CARD_ID_SWAT	4066
	Swat	|1|B|B
	Instant
	Destroy target creature with power 2 or less.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return us_cycling(player, card, event);
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.power_requirement = 2 | TARGET_PT_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature with Power 2 or less.", 1, NULL);
}

int card_thran_lens(int player, int card, event_t event)
{
	/* CARD_ID_THRAN_LENS	4069
	Thran Lens	|2
	Artifact
	All permanents are colorless. */

  if (event == EVENT_SET_COLOR && ! is_humiliated(player, card, AL_STATIC)
	  && in_play(affected_card_controller, affected_card) && is_what(affected_card_controller, affected_card, TYPE_PERMANENT)
	  && in_play(player, card))
	event_result = 0;	// COLOR_TEST_COLORLESS doesn't work, and I have no idea why.

  return 0;
}

int card_thran_war_machine(int player, int card, event_t event){
	/* CARD_ID_THRAN_WAR_MACHINE	4070
	Thran War Machine	|4
	Artifact Creature - Construct 4/5
	Echo |4 (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	~ attacks each combat if able. */

	echo(player, card, event, MANACOST_X(4));
	attack_if_able(player, card, event);
	return 0;
}

int card_thran_weaponry(int player, int card, event_t event){
	/* CARD_ID_THRAN_WEAPONRY	4071
	Thran Weaponry	|4
	Artifact
	Echo |4 (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	You may choose not to untap ~ during your untap step.
	|2, |T: All creatures get +2/+2 for as long as ~ remains tapped. */

	echo(player, card, event, MANACOST_X(4));

	choose_to_untap(player, card, event);

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && affect_me(player, card) ){
		int ai_choice = 0;
		if( count_subtype(player, TYPE_CREATURE, -1) > count_subtype(1-player, TYPE_CREATURE, -1) ){
			ai_choice = 1;
		}
		int choice = do_dialog(player, player, card, -1, -1, " Untap\n Leave tapped", ai_choice);
		if( choice == 1 ){
			get_card_instance(player, card)->untap_status &= ~3;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		card_instance_t *parent = get_card_instance(player, instance->parent_card);
		parent->targets[1].player = 66;
	}

	if( is_tapped(player, card) ){
		if( get_card_instance(player, card)->targets[1].player == 66 && ! is_humiliated(player, card, AL_STATIC) ){
			boost_creature_type(player, card, event, -1, 2, 2, 0, BCT_INCLUDE_SELF);
		}
	}
	else{
		get_card_instance(player, card)->targets[1].player = 0;
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(2), 0, NULL, NULL);
}

int card_ticking_gnomes(int player, int card, event_t event){
	/* Ticking Gnomes	|3	0x200cd11
	 * Artifact Creature - Gnome 3/3
	 * Echo |3
	 * Sacrifice ~: It deals 1 damage to any target. */
	echo(player, card, event, MANACOST_X(3));

	return card_mogg_fanatic(player, card, event);
}

int card_tinker(int player, int card, event_t event){
	/* CARD_ID_TINKER	1351
	Tinker	|2|U
	Sorcery
	As an additional cost to cast this spell, sacrifice an artifact.
	Search your library for an artifact card and put that card onto the battlefield. Then shuffle your library. */

	if(event == EVENT_CAN_CAST ){
		if( basic_spell(player, card, event) ){
			return can_sacrifice_type_as_cost(player, 1, TYPE_ARTIFACT);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ARTIFACT, "Select an artifact to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		basic_spell(player, card, event);
		if( spell_fizzled == 1 ){
			state_untargettable(BYTE2(sac), BYTE3(sac), 0);
			return 0;
		}
		kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ARTIFACT, "Select an artifact card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_treetop_village(int player, int card, event_t event){
	/* CARD_ID_TREETOP_VILLAGE	4076
	Treetop Village	""
	Land
	~ enters the battlefield tapped.
	|T: Add |G.
	|1|G: ~ becomes a 3/3 |Sgreen Ape creature with trample until end of turn. It's still a land.
	(It can deal excess combat damage to the player or planeswalker it's attacking.) */

	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);
	return manland_normal(player, card, event, MANACOST_XG(1, 1));
}

int card_treetop_village_ape(int player, int card, event_t event){
	return manland_animated(player, card, event, MANACOST_XG(1, 1));
}

int card_unearth(int player, int card, event_t event){
	/* CARD_ID_UNEARTH	4078
	Unearth	|B
	Sorcery
	Return target creature card with converted mana cost 3 or less from your graveyard to the battlefield.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return us_cycling(player, card, event);
	}

	char msg[100] = "Select a creature card with CMC 3 or less.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, msg);
	this_test.cmc = 4;
	this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

int card_urzas_blueprints(int player, int card, event_t event){
	/* CARD_ID_URZAS_BLUEPRINTS	4079
	Urza's Blueprints	|6
	Artifact
	Echo |6 (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	|T: Draw a card. */

	echo(player, card, event, MANACOST_X(6));

	if( event == EVENT_ACTIVATE ){
		ai_modifier += 48;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_viashino_cutthroath(int player, int card, event_t event){
	/* CARD_ID_VIASHINO_CUTTHROAT	1697
	Viashino Cutthroat	|2|R|R
	Creature - Viashino 5/3
	Haste
	At the beginning of the end step, return ~ to its owner's hand. */

	haste(player, card, event);
	if( eot_trigger(player, card, event) ){
		bounce_permanent(player, card);
	}
	return 0;
}

int card_viashino_heretic(int player, int card, event_t event){
	/* CARD_ID_VIASHINO_HERETIC	4081
	Viashino Heretic	|2|R
	Creature - Viashino 1/3
	|1|R, |T: Destroy target artifact. ~ deals damage to that artifact's controller equal to the artifact's converted mana cost. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int amount = get_cmc(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			damage_player(instance->targets[0].player, amount, instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_XR(1, 1), 0, &td, "TARGET_ARTIFACT");
}

// viashino sandscout --> viashino cutthroat

int card_walking_sponge(int player, int card, event_t event){
	/* CARD_ID_WALKING_SPONGE	4084
	Walking Sponge	|1|U
	Creature - Sponge 1/1
	|T: Target creature loses your choice of flying, first strike, or trample until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int abils[4] = {0, KEYWORD_FLYING, KEYWORD_TRAMPLE, KEYWORD_FIRST_STRIKE};
			int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,
								"Target loses Flying", check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_FLYING), 10,
								"Target loses Trample", check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_TRAMPLE), 8,
								"Target loses First Strike", check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_FIRST_STRIKE), 5);
			negate_ability_until_eot(player, instance->parent_card, instance->targets[0].player, instance->targets[0].card, abils[choice]);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_weatherseed_treefolk(int player, int card, event_t event){
	/* CARD_ID_WEATHERSEED_TREEFOLK	4086
	Weatherseed Treefolk	|2|G|G|G
	Creature - Treefolk 5/3
	Trample
	When ~ dies, return it to its owner's hand. */

	if( event == EVENT_RESOLVE_SPELL ){
		set_special_flags(player, card, SF_CORRECTLY_RESOLVED);
	}

	int owner, position;
	if (check_special_flags(player, card, SF_CORRECTLY_RESOLVED) && ! is_token(player, card) &&
		this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) && find_in_owners_graveyard(player, card, &owner, &position) )
	{
		const int *grave = get_grave(owner);
		add_card_to_hand(owner, grave[position]);
		remove_card_from_grave(owner, position);
	}

	return 0;
}

int card_wheel_of_torture(int player, int card, event_t event){
	/* CARD_ID_WHEEL_OF_TORTURE	4087
	Wheel of Torture	|3
	Artifact
	At the beginning of each opponent's upkeep, ~ deals X damage to that player, where X is 3 minus the number of cards in their hand. */

	upkeep_trigger_ability(player, card, event, 1-player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int dmg = 3-hand_count[1-player];
		if( dmg ){
			damage_player(1-player, dmg, player, card);
		}
	}

	return 0;
}

int card_wing_snare(int player, int card, event_t event){
	/*
	  Wing Snare |2|G
	  Sorcery
	  Destroy target creature with flying.
	*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_abilities = KEYWORD_FLYING;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature with flying.", 1, NULL);
}

int card_yavimaya_granger(int player, int card, event_t event){
	/* CARD_ID_YAVIMAYA_GRANGER	4088
	Yavimaya Granger	|2|G
	Creature - Elf 2/2
	Echo |2|G (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
	When ~ enters the battlefield, you may search your library for a basic land card, put that card onto the battlefield tapped, then shuffle your library. */

	echo(player, card, event, MANACOST_XG(2, 1));

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		tutor_basic_land(player, 1, 1);
	}

	return 0;
}

int card_burst_of_energy(int player, int card, event_t event){
	/* CARD_ID_BURST_OF_ENERGY	3975
	Burst of Energy	|W
	Instant
	Untap target permanent. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );

	if (event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td)){
			untap_card(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target permanent to untap.", 1, NULL);
}

int card_cessation(int player, int card, event_t event){
	/* CARD_ID_CESSATION	3976
	Cessation	|2|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature can't attack.
	When ~ is put into a graveyard from the battlefield, return ~ to its owner's hand. */

	immortal_enchantment(player, card, event);

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( ! is_humiliated(player, card, AL_STATIC) )
		cannot_attack(instance->damage_target_player, instance->damage_target_card, event);
	}
	return aura(player, card, event, NULL, NULL);
}

/* CARD_ID_DAMPING_ENGINE	3979
Damping Engine	|4
Artifact
A player who controls more permanents than each other player can't play lands or cast artifact, creature, or enchantment spells.
 That player may sacrifice a permanent for that player to ignore this effect until end of turn. */

//"Whenever ~ becomes blocked by a creature" same as "Whenever ~ becomes blocked until end of turn for each creature blocking it"
/* CARD_ID_GANG_OF_ELK	3996  // => Viashino Weaponsmith
Gang of Elk	|5|G
Creature - Elk Beast 5/4
Whenever ~ becomes blocked, it gets +2/+2 until end of turn for each creature blocking it. */

int card_ghitu_fire_eater(int player, int card, event_t event){
	/* CARD_ID_GHITU_FIRE_EATER	3999
	Ghitu Fire-Eater	|2|R
	Creature - Human Nomad 2/2
	|T, Sacrifice ~: It deals damage equal to its power to any target. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, get_power(player, card), player, card);
		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_ANY");
}

int card_goblin_medics(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_MEDICS	4002
	Goblin Medics	|2|R
	Creature - Goblin Shaman 1/1
	Whenever ~ becomes tapped, it deals 1 damage to any target. */

	if( event == EVENT_TAP_CARD && affect_me(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
        if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target0(player, card, 1);
		}
	}
	return 0;
}

int card_granite_grip(int player, int card, event_t event){
	/* CARD_ID_GRANITE_GRIP	4004
	Granite Grip	|2|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+0 for each |H2Mountain you control. */

	attached_gets_pt(player, card, event, count_subtype(player, TYPE_LAND, get_hacked_subtype(player, card, SUBTYPE_MOUNTAIN)), 0);
	return aura(player, card, event, NULL, NULL);
}

int card_intervene(int player, int card, event_t event){
	/* CARD_ID_INTERVENE	4009
	Intervene	|U
	Instant
	Counter target spell that targets a creature. */

	if( event == EVENT_CAN_CAST ){
		int result = card_counterspell(player, card, event);
		if( result > 0 ){
			card_instance_t *instance = get_card_instance( card_on_stack_controller, card_on_stack );
			int i;
			for(i=0; i<instance->number_of_targets; i++){
				if( instance->targets[i].player == player && instance->targets[i].card != -1 &&
					in_play(instance->targets[i].player, instance->targets[i].card) &&
					is_what(instance->targets[i].player, instance->targets[i].card, TYPE_CREATURE) )
				{
					return result;
				}
			}
		}
		return 0;
	}
	return card_counterspell(player, card, event);
}

int card_iron_will(int player, int card, event_t event){
	/* CARD_ID_IRON_WILL	4011
	Iron Will	|W
	Instant
	Target creature gets +0/+4 until end of turn.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	if( ! IS_GS_EVENT(player, card, event) ){
		return us_cycling(player, card, event);
	}
	return vanilla_instant_pump(player, card, event, ANYBODY, player, 0, 4, 0, 0);
}

int card_king_crab(int player, int card, event_t event){
	/* CARD_ID_KING_CRAB	4014
	King Crab	|4|U|U
	Creature - Crab 4/5
	|1|U, |T: Put target |Sgreen creature on top of its owner's library. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_XU(1, 1), 0, &td,
									 get_sleighted_color_text(player, card, "Select target %s creature.", COLOR_GREEN));
}

int card_last_ditch_effort(int player, int card, event_t event){
	/* CARD_ID_LAST_DITCH_EFFORT	4016
	Last-Ditch Effort	|R
	Instant
	Sacrifice any number of creatures. ~ deals that much damage to any target. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance( player, card );
		if( valid_target(&td) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "");
			test.qty = active_cards_count[player];

			damage_creature(instance->targets[0].player, instance->targets[0].card, new_sacrifice(player, card, player, SAC_DONE|SAC_NO_CANCEL, &test),
							player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_parch(int player, int card, event_t event){
	/* CARD_ID_PARCH	4030
	Parch	|1|R
	Instant
	Choose one -
	* ~ deals 2 damage to any target.
	* ~ deals 4 damage to target |Sblue creature. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	enum{
		CHOICE_DAMAGE_ANY = 1,
		CHOICE_DAMAGE_BLUE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);

	card_instance_t *instance = get_card_instance( player, card );
	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, GS_CAN_TARGET, &td1, NULL, 1, NULL) )
			return 1;
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if(	event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Damage any target ", can_target(&td), 5,
								"Damage blue target", can_target(&td1), 5);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_DAMAGE_ANY )
				return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
			if( choice == CHOICE_DAMAGE_BLUE )
				return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td1,
									 get_sleighted_color_text(player, card, "Select target %s creature.", COLOR_BLUE), 1, NULL);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->info_slot;

		if( choice == CHOICE_DAMAGE_ANY ){
			if( valid_target(&td) ){
				damage_target0(player, card, 2);
			}
		}
		if( choice == CHOICE_DAMAGE_BLUE ){
			if( valid_target(&td1) ){
				damage_target0(player, card, 4);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_pygmy_pyrosaur(int player, int card, event_t event){
	/* CARD_ID_PYGMY_PYROSAUR	4039
	Pygmy Pyrosaur	|1|R
	Creature - Lizard 1/1
	~ can't block.
	|R: ~ gets +1/+0 until end of turn. */

	cannot_block(player, card, event);
	return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1, 0);
}

int card_rank_and_file(int player, int card, event_t event){
	/* CARD_ID_RANK_AND_FILE	4047
	Rank and File	|2|B|B
	Creature - Zombie 3/3
	When ~ enters the battlefield, |Sgreen creatures get -1/-1 until end of turn. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		pump_creatures_until_eot(player, card, ANYBODY, 0, -1, -1, 0, 0, &this_test);
	}
	return 0;
}

int card_rivalry(int player, int card, event_t event){
	/* CARD_ID_RIVALRY	4052
	Rivalry	|2|R
	Enchantment
	At the beginning of each player's upkeep, if that player controls more lands than each other player, ~ deals 2 damage to them. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( count_subtype(current_turn, TYPE_LAND, -1) > count_subtype(1-current_turn, TYPE_LAND, -1) ){
			damage_player(1-current_turn, 2, player, card);
		}
	}
	return global_enchantment(player, card, event);
}

int card_sleepers_guile(int player, int card, event_t event){
	/* CARD_ID_SLEEPERS_GUILE	4059
	Sleeper's Guile	|2|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature has fear. (It can't be blocked except by artifact creatures and/or black creatures.)
	When ~ is put into a graveyard from the battlefield, return ~ to its owner's hand. */

	immortal_enchantment(player, card, event);
	attached_gets_kw(player, card, event, 0, SP_KEYWORD_FEAR);
	return aura(player, card, event, NULL, NULL);
}

int card_slow_motion(int player, int card, event_t event){
	/* CARD_ID_SLOW_MOTION	4060
	Slow Motion	|2|U
	Enchantment - Aura
	Enchant creature
	At the beginning of the upkeep of enchanted creature's controller, that player sacrifices that creature unless they pay |2.
	When ~ is put into a graveyard from the battlefield, return ~ to its owner's hand. */

	immortal_enchantment(player, card, event);

	if( in_play(player, card) && get_card_instance( player, card )->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance( player, card );

		upkeep_trigger_ability(player, card, event, instance->damage_target_player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			if( current_turn == instance->damage_target_player ){
				if( has_mana_multi(instance->damage_target_player, MANACOST_X(2)) ){
					int ai_choice = is_tapped(instance->damage_target_player, instance->damage_target_card) && has_mana(player, COLOR_ANY, -1) <= 4 ? 1 : 0;
					int choice = do_dialog(instance->damage_target_player, player, card, -1, -1, " Pay 2 or sac\n Pass", ai_choice);
					if( choice == 0 ){
						charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, instance->damage_target_player, COLOR_ANY, 2);
						if( spell_fizzled == 1 ){
							kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
						}
					}
					else{
						kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
				   }
				}
				else{
					kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
				}
			}
		}
	}
	return aura(player, card, event, NULL, NULL);
}

int card_sluggishness(int player, int card, event_t event){
	/* CARD_ID_SLUGGISHNESS	4061
	Sluggishness	|1|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature can't block.
	When ~ is put into a graveyard from the battlefield, return ~ to its owner's hand. */

	immortal_enchantment(player, card, event);
	attached_gets_kw(player, card, event, 0, SP_KEYWORD_CANNOT_BLOCK);
	return aura(player, card, event, NULL, NULL);
}

int card_tethered_skirge(int player, int card, event_t event){
	/* CARD_ID_TETHERED_SKIRGE	4067
	Tethered Skirge	|2|B
	Creature - Phyrexian Imp 2/2
	Flying
	Whenever ~ becomes the target of a spell or ability, you lose 1 life. */

	if( in_play(player, card )
		&& !is_humiliated(player, card, AL_TRIG)
		&& becomes_target_of_spell_or_effect(player, card, event, player, card, ANYBODY))
	  lose_life(player, 1);

  return 0;
}

int card_tragic_poet(int player, int card, event_t event){
	/* CARD_ID_TRAGIC_POET	4073
	Tragic Poet	|W
	Creature - Human 1/1
	|T, Sacrifice ~: Return target enchantment card from your graveyard to your hand. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ENCHANTMENT, "Select an enchantment card.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
		}
	}
    return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME,
	                                                      MANACOST0, 0, NULL, NULL, 0, &this_test, GS_GRAVE_RECYCLER);
}

int card_treacherous_link(int player, int card, event_t event){
	/* CARD_ID_TREACHEROUS_LINK	4074
	Treacherous Link	|1|B
	Enchantment - Aura
	Enchant creature
	All damage that would be dealt to enchanted creature is dealt to its controller instead. */

	if( get_card_instance(player, card)->damage_target_player > -1 && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_PREVENT_DAMAGE ){
			card_instance_t *source = get_card_instance(affected_card_controller, affected_card);
			if( damage_card == source->internal_card_id && source->info_slot > 0 ){
				if( source->damage_target_player == p && source->damage_target_card == c ){
					source->damage_target_card = player;
					source->damage_target_card = -1;
				}
			}
		}
	}
	return aura(player, card, event, NULL, NULL);
}

static void destroy_auras_attached(intptr_t player, intptr_t card, int t_player, int t_card)
{
  int marked[2][151] = {{0}};
  card_instance_t* aura;
  int p, c;
  for (p = 0; p <= 1; ++p)
	for (c = 0; c < active_cards_count[p]; ++c)
	  if ((aura = in_play(p, c)) && is_what(p, c, TYPE_ENCHANTMENT) && has_subtype(p, c, SUBTYPE_AURA)
		  && aura->damage_target_player == t_player && aura->damage_target_card == t_card)
		marked[p][c] = 1;

  for (p = 0; p <= 1; ++p)
	for (c = 0; c < active_cards_count[p]; ++c)
	  if (marked[p][c] && in_play(p, c))
		kill_card(p, c, KILL_DESTROY);
}

int card_treefolk_mystic(int player, int card, event_t event){
	/* CARD_ID_TREEFOLK_MYSTIC	4075
	Treefolk Mystic	|3|G
	Creature - Treefolk 2/4
	Whenever ~ blocks or becomes blocked by a creature, destroy all Auras attached to that creature. */

	if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG)){
		if (player == current_turn){
			for_each_creature_blocking_me(player, card, destroy_auras_attached, player, card);
		}
		if (player == 1-current_turn){
			for_each_creature_blocked_by_me(player, card, destroy_auras_attached, player, card);
		}
	}
	return 0;
}

int card_viashino_bey(int player, int card, event_t event){
	/* CARD_ID_VIASHINO_BEY	4080
	Viashino Bey	|2|R|R
	Creature - Viashino 4/3
	If ~ attacks, all creatures you control attack if able. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		int p = current_turn, c;
		for (c = 0; c < active_cards_count[p]; ++c){
			card_instance_t *inst = in_play(p, c);
			if( inst && can_attack(p, c) && !(inst->state & STATE_ATTACKING) ){
				inst->state |= (STATE_ATTACKING | (get_special_abilities_by_instance(inst) & SP_KEYWORD_VIGILANCE ? 0 : STATE_TAPPED));
				choose_who_attack(p, c);
				dispatch_event(p, c, EVENT_DECLARE_ATTACKERS);
			}
		}
	}
	return 0;
}

int card_vigilant_drake(int player, int card, event_t event){
	/* CARD_ID_VIGILANT_DRAKE	4083
	Vigilant Drake	|4|U
	Creature - Drake 3/3
	Flying
	|2|U: Untap ~. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		untap_card(instance->parent_controller, instance->parent_card);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 1), 0, NULL, NULL);
}

