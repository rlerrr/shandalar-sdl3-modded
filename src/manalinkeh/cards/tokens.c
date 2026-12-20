#include "manalink.h"

// Any special_infos that's a characteristic-defining ability needs to be special-cased in get_copyable_special_infos() in token_generation.c.

int card_dragon_token(int player, int card, event_t event){
	if( player < 0 || card < 0 ){
		return 0;
	}
	if( get_special_infos(player, card) == 66 ){
		devour(player, card, event, 2);
	}
	if( get_special_infos(player, card) == 67 && IS_GAA_EVENT(event) ){
		return generic_shade_merge_pt(player, card, event, 0, MANACOST_R(1), 1, 0);
	}
	return generic_token(player, card, event);
}

int card_beast_token(int player, int card, event_t event){
	return generic_token(player, card, event);
}

int card_insect(int player, int card, event_t event){

	if (event == EVENT_ABILITIES && affect_me(player, card) && get_special_infos(player, card) == 67){
		event_result |= KEYWORD_INFECT;
	}

	return generic_token(player, card, event);
}


int card_avatar2(int player, int card, event_t event){
	if (player == -1){
		return 0;
	}
	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && get_special_infos(player, card) == 66 ){
		set_characteristic_pt(life[player]);
	}
	if ( get_special_infos(player, card) == 67  ){
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
		if ( event == EVENT_DAT_ABILITY )
			damage_player(1-player, 3, player, card);
	}
	return generic_token(player, card, event);
}

int card_gold(int player, int card, event_t event)
{
  // Used externally
  if (event == EVENT_CAN_ACTIVATE)
	return can_sacrifice_this_as_cost(player, card) && can_produce_mana(player, card);

  if (event == EVENT_ACTIVATE)
	{
	  ai_modifier -= 36;
	  if (produce_mana_all_one_color(player, get_card_instance(player, card)->mana_color, 1))
		{
		  tapped_for_mana_color = -2;
		  kill_card(player, card, KILL_SACRIFICE);
		}
	}

  if (event == EVENT_COUNT_MANA && affect_me(player, card) && can_produce_mana(player, card))
	declare_mana_available_hex(player, get_card_instance(player, card)->card_color & (COLOR_TEST_ANY | COLOR_TEST_ARTIFACT), 1);

  return 0;
}

int card_golem_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_saproling(int player, int card, event_t event)
{
  // Tokens from Saproling Burst
  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && get_special_infos(player, card) == 66)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  if (instance->damage_source_player >= 0 && instance->damage_source_card >= 0 && in_play(instance->damage_source_player, instance->damage_source_card))
		{
		  int pt = count_counters(instance->damage_source_player, instance->damage_source_card, COUNTER_FADE);
		  set_characteristic_pt(pt);
		}
	  else
		kill_card(player, card, KILL_STATE_BASED_ACTION);

	  return 0;
	}

  return generic_token(player, card, event);
}

int card_plant_token(int player, int card, event_t event){

  return generic_token(player, card, event);
}

int card_spirit2(int player, int card, event_t event){

	if( get_special_infos(player, card) == 67 ){
		if( eot_trigger(player, card, event) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	// spirit token from Daxos the Returned
	//"This creature's power and toughness are each equal to the number of experience counters you have."
	if( get_special_infos(player, card) == 66 ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
			 set_characteristic_pt(EXPERIENCE_COUNTERS(player));
		}
	}

   return generic_token(player, card, event);
}

int card_thopter2(int player, int card, event_t event){

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE );
  td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_ACTIVATE && get_special_infos(player, card) == 66 && has_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0)){
		return can_target(&td);
	}

	else if( event == EVENT_ACTIVATE ){
			if( charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) && pick_target(&td, "TARGET_CREATURE_OR_PLAYER") ){
				kill_card(player, card, KILL_SACRIFICE);
			}
	}

	else if( event == EVENT_RESOLVE_ACTIVATION ){
		    if(valid_target(&td)){
		       damage_target0(player, card, 1);
			}
	}

	return generic_token(player, card, event);
}

int card_triskelavite(int player, int card, event_t event){

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE );
  td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_ACTIVATE && has_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) ){
		return can_target(&td);
	}

	else if( event == EVENT_ACTIVATE ){
			if( charge_mana_for_activated_ability(player, card, 0, 0, 0, 0, 0, 0) && pick_target(&td, "TARGET_CREATURE_OR_PLAYER") ){
				kill_card(player, card, KILL_SACRIFICE);
			}
	}

	else if( event == EVENT_RESOLVE_ACTIVATION ){
		    if(valid_target(&td)){
			   damage_target0(player, card, 1);
		   }
	}

	return generic_token(player, card, event);
}

int card_minion(int player, int card, event_t event){
	if (card == -1){
		return 0;
	}
	return generic_token(player, card, event);
}

int card_zombie(int player, int card, event_t event){
	return generic_token(player, card, event);
}

int card_illusion_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( event == EVENT_ABILITIES && affect_me(player, card) ){
			event_result &= ~KEYWORD_FLYING;
		}
	}

	return generic_token(player, card, event);
}

int card_wolf_token(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 ){
		if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)){
			event_result += count_graveyard_by_id(2, CARD_ID_SOUND_THE_CALL);
		}
	}
	if( get_special_infos(player, card) == 67 ){
		if(this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY)){
			int i;
			for(i=0;i<active_cards_count[player];i++){
				if(is_what(player, i, TARGET_TYPE_PLANESWALKER) && has_subtype(player, i, SUBTYPE_GARRUK))
					add_counter(player, card, player, i, COUNTER_LOYALTY);
			}
		}
	}
	return generic_token(player, card, event);
}

// token made by kalitas
int card_vampire(int player, int card, event_t event){
	if (card == -1){
		return 0;
	}
	return generic_token(player, card, event);
}

int card_ooze(int player, int card, event_t event)
{
  if (card == -1)
	return 0;

  // Tokens from Gutter Grime
  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && get_special_infos(player, card) == 66)
	{
	  card_instance_t* instance = get_card_instance(player, card);
	  int pt;
	  if (instance->damage_source_player >= 0 && instance->damage_source_card >= 0 && in_play(instance->damage_source_player, instance->damage_source_card))
		pt = count_counters(instance->damage_source_player, instance->damage_source_card, COUNTER_SLIME);
	  else
		pt = 0;
	  set_characteristic_pt(pt);
	}

  // "Splitting" Tokens from Mitotic Slime
  if (get_special_infos(player, card) == 67 && graveyard_from_play(player, card, event))
	{
	  token_generation_t token;
	  default_token_definition(player, card, CARD_ID_OOZE, &token);
	  token.qty = 2;
	  token.pow = 1;
	  token.tou = 1;
	  generate_token(&token);
	}

  return generic_token(player, card, event);
}

int card_graveborn_token(int player, int card, event_t event){

	haste(player, card, event);

	if( get_special_infos(player, card) == 66 && eot_trigger(player, card, event) ){
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_token(player, card, event);
}

int card_wurm_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_snake_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_elemental_token(int player, int card, event_t event){

	if (card == -1){
		return 0;
	}

	if( get_special_infos(player, card) == 66 ){
		if( eot_trigger(player, card, event) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	if( get_special_infos(player, card) == 67 ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
			set_characteristic_pt(count_subtype(player, TYPE_CREATURE, -1));
		}
	}

	if( get_special_infos(player, card) == 68 ){//Rekindling Phoenix
		upkeep_trigger_ability(player, card, event, player);

		if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
			if( !graveyard_has_shroud(player) && count_graveyard_by_id(player, CARD_ID_REKINDLING_PHOENIX) ){
				kill_card(player, card, KILL_SACRIFICE);
				seek_grave_for_id_to_reanimate(player, card, player, CARD_ID_REKINDLING_PHOENIX, REANIMATE_HASTE_UNTIL_EOT);
			}
		}
	}

	return generic_token(player, card, event);
}

int card_demon_token(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 ){	//Rite of Belzenlok
		upkeep_trigger_ability(player, card, event, player);
		if (event == EVENT_UPKEEP_TRIGGER_ABILITY){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
			test.not_me = 1;
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
			int dmg = 6;
			if( sac){
				kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				dmg = 0;
			}
			if( dmg ){
				damage_player(player, 6, player, card);
			}
		}
	}
	return generic_token(player, card, event);
}

int card_twin_token(int player, int card, event_t event){
	if (card == -1){
		return 0;
	}
	return generic_token(player, card, event);
}

int card_human_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( eot_trigger(player, card, event) ){
			kill_card(player, card, KILL_SACRIFICE);
		}
	}
	return generic_token(player, card, event);
}

int card_dragon_spirit(int player, int card, event_t event){

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		int owner = get_owner(player, card);
		int csvid = CARD_ID_TATSUMASA_THE_DRAGONS_FANG;
		if( check_rfg(owner, csvid) ){
			int fake = get_internal_card_id_from_csv_id(csvid);
			remove_card_from_rfg(owner, csvid);
			int card_added = add_card_to_hand(owner, fake);
			put_into_play(owner, card_added);
		}
	}
	return generic_token(player, card, event);
}

int card_centaur_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_hellion_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_horror_token(int player, int card, event_t event){

	if (card == -1){
		return 0;
	}

	return generic_token(player, card, event);
}

int card_bird_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_goblin_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if(trigger_condition == TRIGGER_EOT &&  affect_me(player, card ) && reason_for_trigger_controller == player ){
			if( check_special_flags3(player, card, SF3_WONT_TRIGGER_AT_THIS_EOT) ){
				remove_special_flags3(player, card, SF3_WONT_TRIGGER_AT_THIS_EOT);
			}
			else{
				if( eot_trigger(player, card, event) ){
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
	}
	if( get_special_infos(player, card) == 67 ){
		haste(player, card, event);
	}
	if( get_special_infos(player, card) == 68 ){
		// "Creatures you control attack each combat if able."
		all_must_attack_if_able(player, event, -1);
	}
	return generic_token(player, card, event);
}

int card_spider_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_bat_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( event == EVENT_CAN_ACTIVATE && has_mana_for_activated_ability(player, card, 1, 1, 0, 0, 0, 0) && check_rfg(player, CARD_ID_SENGIR_NOSFERATU)  ){
			return can_sacrifice_as_cost(player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0);
		}
		if( event == EVENT_ACTIVATE ){
			charge_mana_for_activated_ability(player, card, 1, 1, 0, 0, 0, 0);
			if( spell_fizzled != 1 ){
				kill_card(player, card, KILL_SACRIFICE);
			}
		}
		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( check_rfg(player, CARD_ID_SENGIR_NOSFERATU)  ){
				int count = count_rfg(player);
				int *rfg = rfg_ptr[player];
				while( count > -1  ){
						if( cards_data[rfg[count]].id == CARD_ID_SENGIR_NOSFERATU ){
							int card_added = add_card_to_hand(player, rfg[count]);
							remove_card_from_rfg(player, CARD_ID_SENGIR_NOSFERATU);
							put_into_play(player, card_added);
							break;
						}
						count--;
				}
			}
		}
	}
	return generic_token(player, card, event);
}

int card_cat_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_ape_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_knight_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_monk_token(int player, int card, event_t event){
	prowess(player, card, event);
	return generic_token(player, card, event);
}

int card_rhino_token(int player, int card, event_t event){

	if (card == -1){
		return 0;
	}

	if (trigger_condition == TRIGGER_EOT && affect_me(player, card) && player == reason_for_trigger_controller
		&& get_special_infos(player, card) == 66 && eot_trigger(player, card, event)){
		kill_card(player, card, KILL_SACRIFICE);
	}

	return generic_token(player, card, event);
}

int card_survivor_token(int player, int card, event_t event){
	return generic_token(player, card, event);
}

static int find_any_attached_legacy_effect(int (*func_ptr)(int, int, event_t), int target_player_id, int target_card){
	card_instance_t* inst;
	int eff;
	for (eff = 0; eff < active_cards_count[target_player_id]; ++eff){
		if( (inst = in_play(target_player_id, eff))
			&& inst->internal_card_id == LEGACY_EFFECT_CUSTOM && inst->info_slot_fn == func_ptr
			&& inst->damage_target_player == target_player_id && inst->damage_target_card == target_card
		  ){
			return eff;
		}
	}
	return -1;
}
int attacking_planeswalker(int player, int card, event_t event);
int card_assassin_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE+DDBM_MUST_DAMAGE_OPPONENT) ){
			lose_the_game(1-player);
		}
	}

	if( get_special_infos(player, card) == 67 && !(is_humiliated(player, card, AL_TRIG))){	//Vraska, Swarm's Eminence
		if (event == EVENT_DEAL_DAMAGE){
			card_instance_t* damage = get_card_instance(affected_card_controller, affected_card);
			if (damage->internal_card_id == damage_card && damage->info_slot > 0 ){
				if( damage->damage_source_player != player ){
					return 0;
				}
				if( damage->damage_source_card != card ){
					return 0;
				}
				if( damage->damage_target_card == -1 ){
					if((damage->token_status & (STATUS_FIRST_STRIKE_DAMAGE|STATUS_COMBAT_DAMAGE)) && check_special_flags(player, card, SF_ATTACKING_PWALKER)){
						int legacy = find_any_attached_legacy_effect(attacking_planeswalker, player, card);
						if( legacy != -1 ){
							set_special_flags(get_card_instance(player, legacy)->targets[1].player, get_card_instance(player, legacy)->targets[1].card, SF_LETHAL_DAMAGE_DESTROY);
						}
					}
				}
				else if(is_planeswalker(damage->damage_target_player, damage->damage_target_card)){
					set_special_flags(damage->targets[4].player, damage->targets[4].card, SF_LETHAL_DAMAGE_DESTROY);
				}
			}
		}
	}

	return generic_token(player, card, event);
}

int card_elemental_cat(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( eot_trigger(player, card, event) ){
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( get_special_infos(player, card) == 67 ){
		if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
			event_result+=count_subtype(player, TYPE_CREATURE, -1);
		}
	}

	return generic_token(player, card, event);
}

int card_cleric_token(int player, int card, event_t event){

	if( get_special_infos(player, card) == 66 ){
		if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) && ! is_tapped(player, card) && ! is_sick(player, card) ){
			if( has_mana_for_activated_ability(player, card, 3, 2, 0, 0, 0, 1) ){
				return can_sacrifice_as_cost(player, 1, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0);
			}
		}

		if(event == EVENT_ACTIVATE ){
			charge_mana_for_activated_ability(player, card, 3, 2, 0, 0, 0, 1) ;
			if( spell_fizzled != 1 ){
				tap_card(player, card);
				kill_card(player, card, KILL_EXILE);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			seek_grave_for_id_to_reanimate(player, card, player, CARD_ID_DEATHPACT_ANGEL, REANIMATE_DEFAULT);
		}
	}

	return generic_token(player, card, event);
}

int card_eldrazi_spawn(int player, int card, event_t event){
	if( event == EVENT_CAN_ACTIVATE && get_special_infos(player, card) != 66 ){
		return 1;
	}
	if( event == EVENT_ACTIVATE ){
		produce_mana(player, COLOR_COLORLESS, 1);
		tapped_for_mana_color = -2;
		kill_card(player, card, KILL_SACRIFICE);
	}
	if( event == EVENT_COUNT_MANA && affect_me(player, card) && get_special_infos(player, card) != 66 ){
		declare_mana_available(player, COLOR_COLORLESS, 1);
	}
	if( get_special_infos(player, card) == 66 ){
		annihilator(player, card, event, 1);
	}
	return generic_token(player, card, event);
}

int card_angel_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_etherium_cell(int player, int card, event_t event){

	return artifact_mana_all_one_color(player, card, event, 1, 1);
}

int card_horse_token(int player, int card, event_t event){

  return generic_token(player, card, event);
}

int card_cat_dragon_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_dinosaur_token(int player, int card, event_t event){

	if (event == EVENT_ABILITIES && affect_me(player, card) && get_special_infos(player, card) == 66){
		event_result |= KEYWORD_TRAMPLE;
	}

	return generic_token(player, card, event);
}

int card_pirate_token(int player, int card, event_t event){

	return generic_token(player, card, event);
}

int card_treasure(int player, int card, event_t event){

	return artifact_mana_all_one_color(player, card, event, 1, 1);
}

int card_construct(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 && !(is_humiliated(player, card, AL_STATIC)) ){//Karn, Scion of Urza; Urza, Lord High Artificer
		if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)){
			event_result += count_subtype(player, TYPE_ARTIFACT, -1);
		}
	}
	return generic_token(player, card, event);
}

int card_devil(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 ){
		if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
			td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
			td.allow_cancel = 0;
			if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
				damage_target0(player, card, 1);
			}
		}
	}
	return generic_token(player, card, event);
}

int card_sculpture_token(int player, int card, event_t event){
  	if( player < 0 || card < 0 ){
		return 0;
	}
  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && get_special_infos(player, card) == 66)
	{
	  set_characteristic_pt(count_subtype(player, -1, SUBTYPE_SCULPTURE));
	}
  return generic_token(player, card, event);
}

int card_food(int player, int card, event_t event){
	if(!IS_GAA_EVENT(event))
		return generic_token(player, card, event);
	if( event == EVENT_RESOLVE_ACTIVATION )
		gain_life(player, 3);
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
}

int card_satyr(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 ){	// Anax, Hardened in the Forge tokens
		cannot_block(player, card, event);
	}
	return generic_token(player, card, event);
}

	/* Nightmare Horror	""(token) --> Beast token 2001d0d
	* Creature - Nightmare Horror 100/100 */

int card_nightmare_token(int player, int card, event_t event){
	if( player < 0 || card < 0 ){
		return 0;
	}
	if( get_special_infos(player, card) == 66 && ! is_humiliated(player, card, AL_TRIG) ){	// Ashiok, Nightmare Muse tokens
		dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
		if ( event == EVENT_DAT_ABILITY || blocking(player, card, event) )
		{
			rfg_top_card_of_deck(1-player);
			rfg_top_card_of_deck(1-player);
		}
	}
	return generic_token(player, card, event);
}

int card_pest_token(int player, int card, event_t event){
	if( get_special_infos(player, card) == 66 ){
		if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY))
			gain_life(player, 1);
	}
	return 0;
}