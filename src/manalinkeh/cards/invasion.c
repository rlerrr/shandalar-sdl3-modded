#include "manalink.h"

static int turf_wound_effect(int player, int card, event_t event){
 card_instance_t *instance = get_card_instance(player, card);
 if( event == EVENT_CAN_PLAY_LAND && affected_card_controller == instance->targets[1].player ){ event_result |= 1; }
 if( event == EVENT_CLEANUP ){ kill_card(player, card, KILL_EXILE); }
 return 0;
}


// Functions
int do_kicker(int player, int card, int colorless, int black, int blue, int green, int red, int white){
	int diff = 0;
	if( ! played_for_free(player, card) ){
		diff = MIN(0, cards_ptr[get_id(player, card)]->req.req_colorless+true_get_updated_casting_cost(player, card, -1, EVENT_CAST_SPELL, -1));
	}
	if( colorless != -1 ){
		int cless = MAX(0, colorless+diff);
		if( has_mana_multi(player, cless, black, blue, green, red, white) ){
			int choice = do_dialog(player, player, card, -1, -1, " Pay kicker\n Pass", 0);
			if( choice == 0 ){
				charge_mana_multi(player, cless, black, blue, green, red, white);
				if( spell_fizzled != 1 ){
					set_special_flags(player, card, SF_KICKED);
					return 1;
				}
			}
		}
	}
	else{
		int choice = do_dialog(player, player, card, -1, -1, " Pay kicker\n Pass", 0);
		if( choice == 0 ){
			charge_mana(player, COLOR_COLORLESS, -1);
			if( spell_fizzled != 1 ){
				get_card_instance(player, card)->info_slot = x_value;
				if( diff < 0 ){
					get_card_instance(player, card)->info_slot-=diff;
				}
				set_special_flags(player, card, SF_KICKED);
				return 1;
			}
		}
	}

	return 0;
}

int kicker(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white){
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! is_token(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) ){
			do_kicker(player, card, colorless, black, blue, green, red, white);
		}
	}
	return 0;
}

int kicked(int player, int card){
	if( check_special_flags(player, card, SF_KICKED) ){
		return 1;
	}
	return 0;
}

static int split_card_impl(int player, int card, event_t event, int id_first_half, int can_play_first_half, int priority_first_half,
						int id_second_half, int can_play_second_half, int priority_second_half,
						int can_be_fused
  ){
	if(!(IS_GS_EVENT(player, card, event) || event == EVENT_MODIFY_COST))
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_MODIFY_COST ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			if( has_mana_to_cast_id(player, event, id_second_half) && can_play_second_half ){
				null_casting_cost(player, card);
				instance->info_slot |= (1<<8);
			}
			else if( has_mana_to_cast_id(player, event, id_first_half) && can_play_first_half ){
				null_casting_cost(player, card);
			}
			else{
				instance->info_slot &= ~(1<<8);
			}
		}
	}

	if( event == EVENT_CAN_CAST ){
		if( ((instance->info_slot & (1<<8)) || played_for_free(player, card)) && can_play_first_half != 99 ){
			return can_play_second_half;
		}
		return can_play_first_half;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int ff = played_for_free(player, card) | is_token(player, card);
		instance->number_of_targets = 0;
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			if( instance->info_slot & (1<<8) ){
				instance->info_slot = (1<<8);
			}
			else{
				instance->info_slot = 0;
			}
			int choice = 1;
			if( ff || (instance->info_slot & (1<<8)) ){
				if( (ff || has_mana_to_cast_id(player, event, id_first_half)) && can_play_first_half ){
					if( (ff || has_mana_to_cast_id(player, event, id_second_half)) && can_play_second_half ){
						if( can_be_fused ){
							int can_fuse = ! not_played_from_hand(player, card);
							if( can_fuse ){
								card_ptr_t* cp1 = cards_ptr[ id_first_half ];
								card_ptr_t* cp2 = cards_ptr[ id_second_half ];
								int c1 = get_updated_casting_cost(player, -1, get_internal_card_id_from_csv_id(id_first_half), event, cp1->req.req_colorless);
								int c2 = get_updated_casting_cost(player, -1, get_internal_card_id_from_csv_id(id_second_half), event, cp2->req.req_colorless);
								if( ! has_mana_multi(player, c1+c2, cp1->req.req_black+cp2->req.req_black, cp1->req.req_blue+cp2->req.req_blue, cp1->req.req_green+cp2->req.req_green, cp1->req.req_red+cp2->req.req_red, cp1->req.req_white+cp2->req.req_white) ){
									can_fuse = 0;
								}
							}
							choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
											cards_ptr[id_first_half]->name, can_play_first_half, priority_first_half,
											cards_ptr[id_second_half]->name, can_play_second_half, priority_second_half,
											"Fuse", can_fuse, 200);
						}
						else{
							choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
											cards_ptr[id_first_half]->name, can_play_first_half, priority_first_half,
											cards_ptr[id_second_half]->name, can_play_second_half, priority_second_half);
						}
					}
				}
				else{
					choice = 2;
				}
			}
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			instance->info_slot |= choice;
		}
		if( (instance->info_slot & 3) == 3 ){ // Fuse - this will need to be updated if they ever print a fuse spell with {X}
			card_ptr_t* cp1 = cards_ptr[ id_first_half ];
			card_ptr_t* cp2 = cards_ptr[ id_second_half ];
			int c = get_updated_casting_cost(player, -1, get_id(player, card), event, cp1->req.req_colorless + cp2->req.req_colorless);
			charge_mana_multi(player, c, cp1->req.req_black+cp2->req.req_black, cp1->req.req_blue+cp2->req.req_blue, cp1->req.req_green+cp2->req.req_green, cp1->req.req_red+cp2->req.req_red, cp1->req.req_white+cp2->req.req_white);
			if( spell_fizzled != 1 ){
				ff = 1;
			}
			else{
				instance->info_slot &= ~3;
				return 0;
			}
		}
		if( instance->info_slot & 1 ){
			if( !ff ){
				charge_mana_from_id(player, -1, event, id_first_half);
				if( is_x_spell(player, card) ){
					instance->targets[1].card = x_value;
				}
			}
			if( spell_fizzled != 1 ){
				call_card_function(player, card, EVENT_PLAY_FIRST_HALF);
				if( spell_fizzled == 1 ){
					instance->info_slot &= ~3;
					return 0;
				}
			}
			else{
				instance->info_slot &= ~3;
				return 0;
			}
		}
		if( instance->info_slot & 2 ){
			if( !ff ){
				charge_mana_from_id(player, -1, event, id_second_half);
				if( is_x_spell(player, card) ){
					instance->targets[1].card = x_value;
				}
			}
			if( spell_fizzled != 1 ){
				call_card_function(player, card, EVENT_PLAY_SECOND_HALF);
				if( spell_fizzled == 1 ){
					instance->info_slot &= ~3;
					return 0;
				}
			}
			else{
				instance->info_slot &= ~3;
				return 0;
			}
		}
	}
	return 0;
}

int generic_split_card(int player, int card, event_t event, int id_first_half, int can_play_first_half, int priority_first_half,
						int id_second_half, int can_play_second_half, int priority_second_half
  ){
	return split_card_impl(player, card, event, id_first_half, can_play_first_half, priority_first_half,
						id_second_half, can_play_second_half, priority_second_half, 0);
}

int split_card_with_fuse(int player, int card, event_t event, int id_first_half, int can_play_first_half, int priority_first_half,
						int id_second_half, int can_play_second_half, int priority_second_half
  ){
	return split_card_impl(player, card, event, id_first_half, can_play_first_half, priority_first_half,
						id_second_half, can_play_second_half, priority_second_half, 1);
}

static int invasion_apprentices(int player, int card, event_t event, int clr1, int clr2){

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, 0);
	td1.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = player;
	td2.allowed_controller = player;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.preferred_controller = player;

	target_definition_t td4;
	default_target_definition(player, card, &td4, TYPE_CREATURE);


	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( (clr1 == COLOR_BLACK || clr2 == COLOR_BLACK) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td1, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_BLUE || clr2 == COLOR_BLUE) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(1), 0, &td2, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_GREEN || clr2 == COLOR_GREEN ) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_G(1), 0, &td3, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_RED || clr2 == COLOR_RED ) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(1), 0, &td3, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_WHITE || clr2 == COLOR_WHITE) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(1), 0, &td4, NULL)
		  ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		instance->info_slot = 0;
		int abilities[5] = {generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(1), 0, &td1, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(1), 0, &td2, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_G(1), 0, &td3, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(1), 0, &td3, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(1), 0, &td4, NULL)
							};
		int priorities[5] = {	life[1-player] < 6 && would_validate_arbitrary_target(&td1, 1-player, -1) ? 5 : 15,
								8,
								10,
								5+(10*current_phase == PHASE_AFTER_BLOCKING),
								10
							};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL,
							"Target player loses 1 life", abilities[0] && (clr1 == COLOR_BLACK || clr2 == COLOR_BLACK), priorities[0],
							"Put target creature on top of your deck", abilities[1] && (clr1 == COLOR_BLUE || clr2 == COLOR_BLUE), priorities[1],
							"Pump a creature", abilities[2] && (clr1 == COLOR_GREEN || clr2 == COLOR_GREEN), priorities[2],
							"Give first strike", abilities[3] && (clr1 == COLOR_RED || clr2 == COLOR_RED), priorities[3],
							"Tap target creature", abilities[4] && (clr1 == COLOR_WHITE || clr2 == COLOR_WHITE), priorities[4]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, 0, (choice == 1), (choice == 2), (choice == 3), (choice == 4), (choice == 5)) ){
			instance->number_of_targets = 0;
			if( choice == 1 ){
				pick_target(&td1, "TARGET_PLAYER");
			}
			if( choice == 2 ){
				new_pick_target(&td2, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT);
			}
			if( choice == 3 ){
				pick_target(&td3, "TARGET_CREATURE");
			}
			if( choice == 4 ){
				pick_target(&td3, "TARGET_CREATURE");
			}
			if( choice == 5 ){
				pick_target(&td4, "TARGET_CREATURE");
			}
			if( spell_fizzled != 1 ){
				instance->number_of_targets = 1;
				instance->info_slot = choice;
				tap_card(player, card);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 && valid_target(&td1) ){
			lose_life(instance->targets[0].player, 1);
		}
		if( instance->info_slot == 2 && valid_target(&td2) ){
			put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		if( instance->info_slot == 3 && valid_target(&td3) ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 1);
		}
		if( instance->info_slot == 4 && valid_target(&td3) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
									0, 0, KEYWORD_FIRST_STRIKE, 0);
		}
		if( instance->info_slot == 5 && valid_target(&td4) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return 0;
}

static int mutation_spell(int player, int card, event_t event, int type, const char *buffer){

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, type);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int cmc = get_cmc(instance->targets[0].player, instance->targets[0].card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			generate_tokens_by_id(player, card, CARD_ID_SAPROLING, cmc);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, buffer, 1, NULL);
}

static int invasion_masters(int player, int card, event_t event, int clr1, int clr2){

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, 0);
	td1.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.preferred_controller = player;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);


	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( (clr1 == COLOR_BLACK || clr2 == COLOR_BLACK) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(2), 0, &td1, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_BLUE || clr2 == COLOR_BLUE) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(2), 0, &td3, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_GREEN || clr2 == COLOR_GREEN ) && generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_G(2), 0, NULL, NULL) ){
			return 1;
		}
		if( (clr1 == COLOR_RED || clr2 == COLOR_RED ) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(2), 0, &td3, NULL)
		  ){
			return 1;
		}
		if( (clr1 == COLOR_WHITE || clr2 == COLOR_WHITE) &&
			generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(2), 0, &td2, NULL)
		  ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		instance->info_slot = 0;
		int abilities[5] = {generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_B(2), 0, &td1, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(2), 0, &td3, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_G(2), 0,  NULL, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_R(2), 0, &td3, NULL),
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(2), 0, &td2, NULL)
							};
		int priorities[5] = {	life[1-player] < 6 && would_validate_arbitrary_target(&td1, 1-player, -1) ? 5 : 15,
								8,
								current_phase <= PHASE_AFTER_BLOCKING ? 10 : 5,
								8,
								8
							};

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL,
							"Target player loses 2 life", abilities[0] && (clr1 == COLOR_BLACK || clr2 == COLOR_BLACK), priorities[0],
							"Bounce a creature", abilities[1] && (clr1 == COLOR_BLUE || clr2 == COLOR_BLUE), priorities[1],
							"Pump all your creatures", abilities[2] && (clr1 == COLOR_GREEN || clr2 == COLOR_GREEN), priorities[2],
							"Deal 2 damages", abilities[3] && (clr1 == COLOR_RED || clr2 == COLOR_RED), priorities[3],
							"Give protection", abilities[4] && (clr1 == COLOR_WHITE || clr2 == COLOR_WHITE), priorities[4]);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, 0,
															(choice == 1 ? 2 : 0),
															(choice == 2 ? 2 : 0),
															(choice == 3 ? 2 : 0),
															(choice == 4 ? 2 : 0),
															(choice == 5 ? 2 : 0)
															)
		  ){
			if( choice == 1 ){
				pick_target(&td1, "TARGET_PLAYER");
			}
			if( choice == 2 ){
				pick_target(&td3, "TARGET_CREATURE");
			}
			if( choice == 4 ){
				pick_target(&td3, "TARGET_CREATURE");
			}
			if( choice == 5 ){
				pick_target(&td2, "TARGET_CREATURE");
			}
			if( spell_fizzled != 1 ){
				instance->number_of_targets = 1;
				instance->info_slot = choice;
				tap_card(player, card);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == 1 && valid_target(&td1) ){
			lose_life(instance->targets[0].player, 2);
			gain_life(player, 2);
		}
		if( instance->info_slot == 2 && valid_target(&td3) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		if( instance->info_slot == 3 ){
			pump_subtype_until_eot(instance->parent_controller, instance->parent_card, player, -1, 2, 2, 0, 0);
		}
		if( instance->info_slot == 4 && valid_target(&td3) ){
			damage_target0(player, card, 2);
		}
		if( instance->info_slot == 5 && valid_target(&td2) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
									0, 0, select_a_protection(player), 0);
		}
	}

	return 0;
}

void spell_can_be_cast_as_instant_by_paying_2(int player, int card, event_t event){
	if( event == EVENT_MODIFY_COST ){
		if( ! can_sorcery_be_played(player, event) ){
			COST_COLORLESS+=2;
		}
		else{
			get_card_instance(player, card)->info_slot = 0;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( get_card_instance(player, card)->info_slot == 0 && player != AI && has_mana(player, COLOR_ANY, 2) ){
			int choice = do_dialog(player, player, card, -1, -1, " Play as Sorcery\n Play as Instant\n Cancel", 0);
			if( choice == 1 ){
				charge_mana(player, COLOR_COLORLESS, 2);
			}
		}
	}
}

static void invasion_dragon(int player, int card, event_t event, int cless, int black, int blue, int green, int red, int white){

	if (damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE))
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		APNAP(p,{
					if( times_damaged[p] ){
						char buffer[100];
/*						if( p == player ){//These don't fit on screen
							scnprintf(buffer, 100, " Activate %s (you were damaged)\n Cancel", cards_ptr[get_id(player, card)]->name);
						}
						else{
							scnprintf(buffer, 100, " Activate %s (opponent was damaged)\n Cancel", cards_ptr[get_id(player, card)]->name);
						}*/
						if( p == player ){
							scnprintf(buffer, 100, " Activate (you were damaged)\n Cancel");
						}
						else{
							scnprintf(buffer, 100, " Activate (opponent was damaged)\n Cancel");
						}
						while( times_damaged[p] && has_mana_multi(player, cless, black, blue, green, red, white) ){
/*								int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL,//DIALOG returns 0 when called from EVENT_RESOLVE_TRIGGER
													buffer, 1, p != player ? 10 : 1,
													"Decline", 5);*/
								int choice = do_dialog(player, player, card, -1, -1, buffer, p != player ? 0 : 1);
								if( choice == 0 ){
									charge_mana_multi(player, cless, black, blue, green, red, white);
									if( spell_fizzled != 1 ){
										SET_BYTE1(instance->info_slot) = p;
										call_card_function(player, card, EVENT_DAMAGE_TRIGGER_ABILITY);
										instance->info_slot = 0;
									}
								}
								times_damaged[p]--;
						}
					}
				};
		);
	}
}


// Cards

int card_absorb(int player, int card, event_t event){
	/* CARD_ID_ABSORB	1375
	Absorb	|W|U|U
	Instant
	Counter target spell. You gain 3 life. */

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			gain_life(player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 0, NULL);
}

int card_addle(int player, int card, event_t event){

	/* Addle	|1|B
	 * Sorcery
	 * Choose a color. Target player reveals his or her hand and you choose a card of that color from it. That player discards that card. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int clr = 1<<choose_a_color(player, get_deck_color(player, 1-player));
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);
			this_test.color = clr;

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			new_effect_coercion(&this_definition, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_aether_rift(int player, int card, event_t event){
	/* CARD_ID_AETHER_RIFT	4938
	Aether Rift	|1|R|G
	Enchantment
	At the beginning of your upkeep, discard a card at random.
	If you discard a creature card this way, return it from your graveyard to the battlefield unless any player pays 5 life. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int chosen = get_random_card_in_hand(player);
		if( chosen > -1 ){
			int id = -1;
			if( is_what(player, chosen, TYPE_CREATURE) ){
				id = get_id(player, chosen);
			}
			discard_card(player, chosen);
			if( id > -1 ){
				int result = 0;
				APNAP(p, {
							int choice = 0;
							if( can_pay_life(p, 5) ){
								int ai_choice = 1;
								if( life[p]-5 < 6 ){
									ai_choice = 0;
								}
								char buffer[500];
								card_ptr_t* c = cards_ptr[ id ];
								scnprintf(buffer, 500, " Make %s return\n Pay 5 life", c->name);
								choice = do_dialog(p, player, card, -1, -1, buffer, ai_choice);
							}
							if( choice == 0 ){
								result++;
							}
							else{
								lose_life(p, 5);
								result--;
							}
						};
				);
				if( result == 2 ){
					seek_grave_for_id_to_reanimate(player, card, player, id, REANIMATE_DEFAULT);
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_aggressive_urge(int player, int card, event_t event){
	/* CARD_ID_AGGRESSIVE_URGE	4923
	 * Aggressive Urge	|1|G
	 * Instant
	 * Target creature gets +1/+1 until end of turn.
	 * Draw a card. */

	return vanilla_instant_pump(player, card, event, ANYBODY, player, 1, 1, VANILLA_PUMP_DRAW_A_CARD, SP_KEYWORD_0);
}

// Ancient Kavu => 0x201137f card_raging_spirit

int card_ancient_spring(int player, int card, event_t event){
	/* CARD_ID_ANCIENT_SPRING	4928
	Ancient Spring	""
	Land
	~ enters the battlefield tapped.
	|T: Add |U.
	|T, Sacrifice ~: Add |W|B. */

	return sac_land_tapped(player, card, event, COLOR_BLUE, COLOR_WHITE, COLOR_BLACK);
}

int card_angelic_shield(int player, int card, event_t event){
	/* CARD_ID_ANGELIC_SHIELD	4930
	Angelic Shield	|W|U
	Enchantment
	Creatures you control get +0/+1.
	Sacrifice ~: Return target creature to its owner's hand. */

	boost_creature_type(player, card, event, -1, 0, 1, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_armadillo_cloack(int player, int card, event_t event){
	/* CARD_ID_ARMADILLO_CLOAK	1319
	Armadillo Cloak	|1|G|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2 and has trample.
	Whenever enchanted creature deals damage, you gain that much life. */

	if (in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t *instance = get_card_instance(player, card);
		if (instance->damage_target_player >= 0 && instance->damage_target_card >= 0){
			spirit_link_effect(instance->damage_target_player, instance->damage_target_card, event, player);
		}
	}

	return generic_aura(player, card, event, player, 2, 2, KEYWORD_TRAMPLE, 0, 0, 0, 0);
}

int card_artifact_mutation(int player, int card, event_t event){
	/* Artifact Mutation	|R|G
	 * Instant
	 * Destroy target artifact. It can't be regenerated. Put X 1/1 |Sgreen Saproling creature tokens onto the battlefield, where X is that artifact's converted mana cost. */

	return mutation_spell(player, card, event, TYPE_ARTIFACT, "TARGET_ARTIFACT");
}

int card_assault_battery(int player, int card, event_t event){
	/* Assault // Battery	|R|/|3|G	0x200887e
	 * Sorcery // Sorcery
	 * Assault deals 2 damage to any target.
	 * //
	 * Create a 3/3 |Sgreen Elephant creature token. */
	if( event == EVENT_MODIFY_COST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		return generic_split_card(player, card, event, CARD_ID_ASSAULT, can_target(&td), 0, CARD_ID_BATTERY, 1, 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		pick_target(&td, "TARGET_ANY");
	}


	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) && valid_target(&td) ){
			damage_target0(player, card, 2);
		}
		if( (instance->info_slot & 2) ){
			generate_token_by_id(player, card, CARD_ID_ELEPHANT);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_split_card(player, card, event, CARD_ID_ASSAULT, can_target(&td), 10, CARD_ID_BATTERY, 1, 5);
}

int card_atalya_samite_master(int player, int card, event_t event){
	/* CARD_ID_ATALYA_SAMITE_MASTER	4937
	Atalya, Samite Master	|3|W|W
	Legendary Creature - Human Cleric 2/3
	|X, |T: Choose one -
	* Prevent the next X damage that would be dealt to target creature this turn. Spend only |Swhite mana on X.
	* You gain X life. Spend only |Swhite mana on X. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.extra = damage_card;
	td1.special = TARGET_SPECIAL_DAMAGE_CREATURE;
	td1.required_type = 0;

	card_instance_t *instance = get_card_instance(player, card);

	check_legend_rule(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		int result = generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET,
												MANACOST_W(1), 0, &td1, NULL);
		if( result ){
			return result;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_W(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int choice = 0;
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_DAMAGE_PREVENTION_CREATURE | GAA_CAN_TARGET,
										MANACOST0, 0, &td1, NULL) )
		{
			int ai_choice = life[player] < 6 ? 1 : 0;
			choice = do_dialog(player, player, card, -1, -1, " Prevent damage to a creature\n Gain life\n Cancel", ai_choice);
		}
		else{
			choice = 1;
		}
		if( choice == 2 ){
			spell_fizzled = 1;
			return 0;
		}
		if( charge_mana_for_activated_ability(player, card, MANACOST0) ){
			charge_mana(player, COLOR_WHITE, -1);
			if( spell_fizzled != 1 ){
				instance->info_slot = x_value;
				if( choice == 0 ){
					if( new_pick_target(&td1, "Select a damage card which targets a creature.", 0, 1 | GS_LITERAL_PROMPT) ){
						instance->targets[1].player = 66+choice;
						tap_card(player, card);
					}
				}
				if( choice == 1 ){
					instance->targets[1].player = 66+choice;
					tap_card(player, card);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->targets[1].player == 66 && valid_target(&td1) ){
			prevent_damage(instance->targets[0].player, instance->targets[0].card, instance->info_slot);
		}
		if( instance->targets[1].player == 67){
			gain_life(player, instance->info_slot);
		}
	}

	return 0;
}

int card_aura_mutation(int player, int card, event_t event){
	/* Aura Mutation	|G|W
	 * Instant
	 * Destroy target enchantment. Put X 1/1 |Sgreen Saproling creature tokens onto the battlefield, where X is that enchantment's converted mana cost. */

	return mutation_spell(player, card, event, TYPE_ENCHANTMENT, "TARGET_ENCHANTMENT");
}

int card_aura_shards(int player, int card, event_t event){
	/*
	Aura Shards |1|W|G
	Enchantment
	Whenever a creature enters the battlefield under your control, you may destroy target artifact or enchantment.
	*/
	etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), TYPE_CREATURE, NULL, player, card);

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

int card_backlash(int player, int card, event_t event){
	/* CARD_ID_BACKLASH	4941
	Backlash	|1|B|R
	Instant
	Tap target untapped creature. That creature deals damage equal to its power to its controller. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_state = TARGET_STATE_TAPPED;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			int dmg = get_power(instance->targets[0].player, instance->targets[0].card);
			damage_player(instance->targets[0].player, dmg, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target untapped creature.", 1, NULL);
}

int card_barrins_spite(int player, int card, event_t event){
	/* CARD_ID_BARRINS_SPITE	4942
	Barrin's Spite	|2|U|B
	Sorcery
	Choose two target creatures controlled by the same player. Their controller chooses and sacrifices one of them. Return the other to its owner's hand. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( generic_spell(player, card, event, 0, NULL, NULL, 0, NULL) ){
			td.allowed_controller = 1-player;
			td.preferred_controller = 1-player;
			if( target_available(player, card, &td) > 1 ){
				return 1;
			}
			td.allowed_controller = player;
			td.preferred_controller = player;
			if( target_available(player, card, &td) > 1 ){
				return 1;
			}
			default_target_definition(player, card, &td, TYPE_CREATURE);
		}
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_CREATURE") ){
			td.allowed_controller = instance->targets[0].player;
			td.preferred_controller = instance->targets[0].player;
			state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
			if( can_target(&td) ){
				new_pick_target(&td, "TARGET_CREATURE", 1, 1);
			} else {
				cancel = 1;
			}
			state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
		}
	}
	if(event == EVENT_RESOLVE_SPELL ){
		int legal_targets = validate_target(player, card, &td, 0) | (2*validate_target(player, card, &td, 1));
		if( legal_targets ){
			if( legal_targets & 1 ){
				if( !(legal_targets & 2) ){
					if( can_sacrifice(player, instance->targets[0].player, 1, TYPE_CREATURE, 0) ){
						kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
					}
				}
				else{
					int p, c;
					for(p=0; p<2; p++){
						for(c=0; c<active_cards_count[p]; c++){
							if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
								state_untargettable(p, c, 1);
							}
						}
					}
					state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
					state_untargettable(instance->targets[1].player, instance->targets[1].card, 0);

					target_definition_t td2;
					default_target_definition(player, card, &td2, TYPE_CREATURE);
					td2.allowed_controller = instance->targets[0].player;
					td2.preferred_controller = instance->targets[0].player;
					td2.who_chooses = instance->targets[0].player;
					td2.allow_cancel = 0;

					if( new_pick_target(&td2, "Select the creature to sacrifice.", 2, GS_LITERAL_PROMPT) ){
						if( instance->targets[0].player == instance->targets[2].player && instance->targets[0].card == instance->targets[2].card ){
							state_untargettable(instance->targets[1].player, instance->targets[1].card, 1);
							if( can_sacrifice(player, instance->targets[0].player, 1, TYPE_CREATURE, 0) ){
								kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
							}
							else{
								state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							}
							bounce_permanent(instance->targets[1].player, instance->targets[1].card);
						}
						else{
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							if( can_sacrifice(player, instance->targets[1].player, 1, TYPE_CREATURE, 0) ){
								kill_card(instance->targets[1].player, instance->targets[1].card, KILL_SACRIFICE);
							}
							else{
								state_untargettable(instance->targets[1].player, instance->targets[1].card, 1);
							}
							bounce_permanent(instance->targets[0].player, instance->targets[0].card);
						}
					}
					for(p=0; p<2; p++){
						for(c=0; c<active_cards_count[p]; c++){
							if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
								state_untargettable(p, c, 0);
							}
						}
					}
				}
			}
			else{
				if( can_sacrifice(player, instance->targets[1].player, 1, TYPE_CREATURE, 0) ){
					kill_card(instance->targets[1].player, instance->targets[1].card, KILL_SACRIFICE);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_benalish_heralds(int player, int card, event_t event){
	/* CARD_ID_BENALISH_HERALDS	4945
	Benalish Heralds	|3|W
	Creature - Human Soldier 2/4
	|3|U, |T: Draw a card. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		draw_cards(player, 1);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XU(3, 1), 0, NULL, NULL);
}

int card_bind2(int player, int card, event_t event)
{
	/* CARD_ID_BIND	4949
	Bind	|1|G
	Instant
	Counter target activated ability. (Mana abilities can't be targeted.)
	Draw a card. */

  if (event == EVENT_CAN_CAST)
	return can_counter_activated_ability(player, card, event, NULL);

  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  get_card_instance(player, card)->number_of_targets = 0;
	  return cast_counter_activated_ability(player, card, 0);
	}

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (resolve_counter_activated_ability(player, card, NULL, 0))
		draw_cards(player, 1);
	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_blazing_specter(int player, int card, event_t event)
{
  //0x4d8fd0

  /* Blazing Specter	|2|B|R
   * Creature - Specter 2/2
   * Flying, haste
   * Whenever ~ deals combat damage to a player, that player discards a card. */

  haste(player, card, event);
  whenever_i_deal_damage_to_a_player_he_discards_a_card(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE, 0);
  return 0;
}

int card_blurred_mangoose(int player, int card, event_t event){
	/* CARD_ID_BLURRED_MONGOOSE	4952
	Blurred Mongoose	|1|G
	Creature - Mongoose 2/1
	This spell can't be countered.
	Shroud (This creature can't be the target of spells or abilities.) */

	cannot_be_countered(player, card, event);
	return flash(player, card, event);
}

int card_breaking_wave(int player, int card, event_t event)
{
  /* Breaking Wave	|2|U|U
   * Sorcery
   * You may cast ~ any time you could cast an instant if you pay |2 more to cast it.
   * Simultaneously untap all tapped creatures and tap all untapped creatures. */

  spell_can_be_cast_as_instant_by_paying_2(player, card, event);

  if (event == EVENT_CAN_CAST)
	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);

  if (event == EVENT_RESOLVE_SPELL)
	{
	  char tapped[2][151] = {{0}};
	  int p, c;
	  for (p = 0; p <= 1; ++p)
		for (c = 0; c < active_cards_count[p]; ++c)
		  if (in_play(p, c) && is_what(p, c, TYPE_CREATURE))
			tapped[p][c] = is_tapped(p, c) ? 1 : 2;

	  APNAP(pl,
			{
			  for (c = 0; c < active_cards_count[pl]; ++c)
				if (tapped[pl][c] && in_play(pl, c))
				  {
					if (tapped[pl][c] == 1)
					  untap_card(pl, c);
					else
					  tap_card(pl, c);
				  }
			});

	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_breath_of_darigaaz(int player, int card, event_t event){
	/* CARD_ID_BREATH_OF_DARIGAAZ	4955
	Breath of Darigaaz	|1|R
	Sorcery
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	~ deals 1 damage to each creature without flying and each player.
	If this spell was kicked, it deals 4 damage to each creature without flying and each player instead. */

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int dmg = kicked(player, card) ? 4 : 1;
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		this_test.keyword_flag = 1;
		new_damage_all(player, card, ANYBODY, dmg, NDA_PLAYER_TOO, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return kicker(player, card, event, MANACOST_X(2));
}

int card_canopy_surge(int player, int card, event_t event){
	/* CARD_ID_CANOPY_SURGE	4957
	Canopy Surge	|1|G
	Sorcery
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	~ deals 1 damage to each creature with flying and each player. If this spell was kicked, it deals 4 damage to each creature with flying and each player instead.*/

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int dmg = kicked(player, card) ? 4 : 1;
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.keyword = KEYWORD_FLYING;
		new_damage_all(player, card, 2, dmg, NDA_PLAYER_TOO, &this_test);
		kill_card(player, card, KILL_DESTROY);
	}

	return kicker(player, card, event, MANACOST_X(2));
}

int card_captain_sisay(int player, int card, event_t event){

	/* Captain Sisay	|2|G|W
	 * Legendary Creature - Human Soldier 2/2
	 * |T: Search your library for a legendary card, reveal that card, and put it into your hand. Then shuffle your library. */

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION  ){
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t this_test;
		new_default_test_definition(&this_test, 0, "Select a legendary card.");
		this_test.subtype = SUBTYPE_LEGEND;

		card_instance_t *parent = get_card_instance(instance->parent_controller, instance->parent_card);
		parent->targets[2].card = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_DECK_SEARCHER, MANACOST0, 0, NULL, NULL);
}

static int cauldron_dance_legacy(int player, int card, event_t event){

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);

		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		haste(p, c, event);

		if( eot_trigger(player, card, event) ){
			if( ! check_state(p, c, STATE_OUBLIETTED) ){
				bounce_permanent(p, c);
			}
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}

int card_cauldron_dance(int player, int card, event_t event){
	/* CARD_ID_CAULDRON_DANCE	4960
	Cauldron Dance	|4|B|R
	Instant
	Cast this spell only during combat.
	Return target creature card from your graveyard to the battlefield. That creature gains haste. Return it to your hand at the beginning of the next end step.
	You may put a creature card from your hand onto the battlefield. That creature gains haste. Its controller sacrifices it at the beginning of the next end step.*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_CAN_CAST && current_phase > PHASE_MAIN1 && current_phase < PHASE_MAIN2 ){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected > -1 ){
			int zombo = reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			if( zombo > -1 ){
				create_targetted_legacy_effect(player, card, &cauldron_dance_legacy, player, zombo);
			}
			this_test.zone = TARGET_ZONE_HAND;
			if( check_battlefield_for_special_card(player, card, player, 0, &this_test) ){
				int zombo2 = new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test);
				if( zombo2 > -1  ){
					int legacy = haste_and_remove_at_beginning_of_next_end_step(player, card, player, zombo2, KILL_SACRIFICE);
					get_card_instance(player, legacy)->number_of_targets = 1;
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_charging_troll(int player, int card, event_t event)
{
  //0x1205390

  /* Charging Troll	|2|G|W
   * Creature - Troll 3/3
   * Vigilance
   * |G: Regenerate ~. */

  vigilance(player, card, event);
  return regeneration(player, card, event, MANACOST_G(1));
}

int card_chromatic_sphere(int player, int card, event_t event)
{
  /* Chromatic Sphere	|1
   * Artifact
   * |1, |T, Sacrifice this artifact: Add one mana of any color. Draw a card. (Activate only as an instant.) */

	// The draw makes this a nonmana ability; choose its color on resolution.
	if (event == EVENT_RESOLVE_ACTIVATION){
	    color_t color = choose_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 1, "What kind of mana?", COLOR_TEST_COLORLESS);
	    if (color == -1){ cancel = 0; color = COLOR_GREEN; }
	    produce_mana(player, color, 1);
	    draw_a_card(player);
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
}

int card_cinder_shade(int player, int card, event_t event){
	/* CARD_ID_CINDER_SHADE	4963
	Cinder Shade	|1|B|R
	Creature - Shade 1/1
	|B: ~ gets +1/+1 until end of turn.
	|R, Sacrifice ~: It deals damage equal to its power to target creature. */

	if( ! IS_GAA_EVENT(event) ){
		return generic_shade(player, card, event, 0, MANACOST_B(1), 1, 1, 0, 0);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		if( generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL) ){
			return 1;
		}
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_R(1), 0, &td, NULL) ){
			return 1;
		}
	}

	if(event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = instance->number_of_targets = 0;
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_B(1), 0, NULL, NULL) ){
			if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_R(1), 0, &td, NULL) ){
				int ai_choice = current_phase == PHASE_AFTER_BLOCKING ? 0 : 1;
				choice = do_dialog(player, player, card, -1, -1, " Pump\n Sac & damage\n Cancel", ai_choice);
			}
		}
		else{
			choice = 1;
		}
		if( choice == 0 ){
			if( charge_mana_for_activated_ability(player, card, MANACOST_B(1)) ){
				instance->info_slot = -1;
			}
		}
		else if( choice == 1 ){
				charge_mana_for_activated_ability(player, card, MANACOST_R(1));
				if( spell_fizzled != 1 && pick_target(&td, "TARGET_CREATURE") ){
					instance->info_slot = get_power(player, card);
					kill_card(player, card, KILL_SACRIFICE);
				}
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot < 0 ){
			pump_until_eot(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, 1, 1);
		}
		else{
			if( valid_target(&td) ){
				damage_creature(instance->targets[0].player, instance->targets[0].card, instance->info_slot, player, card);
			}
		}
	}

	return 0;
}

int card_coalition_victory(int player, int card, event_t event){
	/* CARD_ID_COALITION_VICTORY	4964
	Coalition Victory	|3|W|U|B|R|G
	Sorcery
	You win the game if you control a land of each basic land type and a creature of each color. */

	if( event == EVENT_RESOLVE_SPELL ){
		int you_win = 0;

		if( count_domain(player, card) == 5 ){
			int c;
			int global_colors = 0;
			for(c=0; c<active_cards_count[player]; c++){
				if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) ){
					global_colors |= get_color(player, c);
					global_colors &= ~COLOR_TEST_COLORLESS;
					if( (global_colors & COLOR_TEST_ANY_COLORED) == COLOR_TEST_ANY_COLORED ){
						you_win = 1;
						break;
					}
				}
			}
		}

		if( you_win ){
			lose_the_game(1-player);
		}

		kill_card(player, card, KILL_DESTROY );
	}

	return basic_spell(player, card, event);
}

int card_collapsing_borders(int player, int card, event_t event){
	/* CARD_ID_COLLAPSING_BORDERS	4965
	Collapsing Borders	|3|R
	Enchantment
	Domain - At the beginning of each player's upkeep, that player gains 1 life for each basic land type among lands they control.
	Then ~ deals 3 damage to that player. */

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		gain_life(current_turn, count_domain(current_turn, card));
		damage_player(current_turn, 3, player, card);
	}

	return global_enchantment(player, card, event);
}

int card_collective_restraint(int player, int card, event_t event){
	/* CARD_ID_COLLECTIVE_RESTRAINT	4966
	Collective Restraint	|3|U
	Enchantment
	Domain - Creatures can't attack you unless their controller pays |X for each creature they control that's attacking you,
	where X is the number of basic land types among lands you control. */

	tax_attack(player, card, event );
	return global_enchantment(player, card, event);
}

int card_crosis_the_purger(int player, int card, event_t event){
	/*
	Crosis, the Purger |3|U|B|R
	Legendary Creature - Dragon 6/6
	Flying
	Whenever ~ deals combat damage to a player, you may pay {2}{B}.
	If you do, choose a color, then that player reveals his or her hand and discards all cards of that color.
	*/
	check_legend_rule(player, card, event);

	invasion_dragon(player, card, event, MANACOST_XB(2, 1));

	if( event == EVENT_DAMAGE_TRIGGER_ABILITY ){
		int t_player = BYTE1(get_card_instance(player, card)->info_slot);

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color = 1<<choose_a_color(player, get_deck_color(player, t_player));

		ec_definition_t this_definition;
		default_ec_definition(t_player, player, &this_definition);
		this_definition.effect = EC_ALL_WHICH_MATCH_CRITERIA | EC_DISCARD;
		new_effect_coercion(&this_definition, &this_test);
	}

	return 0;
}

int card_crypt_angel(int player, int card, event_t event){
	/* CARD_ID_CRYPT_ANGEL	4972
	Crypt Angel	|4|B
	Creature - Angel 3/3
	Flying, protection from |Swhite
	When ~ enters the battlefield, return target |Sblue or |Sred creature card from your graveyard to your hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		char msg[100];
		int pos = scnprintf(msg, 100, "%s", get_sleighted_color_text(player, card, "Select target %s", COLOR_BLUE));
		scnprintf(msg + pos, 100 - pos, "%s", get_sleighted_color_text(player, card, " or %s creature card.", COLOR_RED));
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, msg);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE | COLOR_TEST_RED);
		if( new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) ){
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
		}
	}

	return 0;
}

int card_darigaaz_the_igniter(int player, int card, event_t event){
	/*
	Darigaaz, the Igniter |3|B|R|G
	Legendary Creature - Dragon 6/6
	Flying
	Whenever ~ deals combat damage to a player, you may pay {2}{R}.
	If you do, choose a color, then that player reveals his or her hand and ~ deals damage to the player equal to the number of cards
		of that color revealed this way.
	*/
	check_legend_rule(player, card, event);

	invasion_dragon(player, card, event, MANACOST_XR(2, 1));

	if( event == EVENT_DAMAGE_TRIGGER_ABILITY ){
		int t_player = BYTE1(get_card_instance(player, card)->info_slot);

		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color = 1<<choose_a_color(player, get_deck_color(player, t_player));
		this_test.zone = TARGET_ZONE_HAND;

		reveal_target_player_hand(t_player);

		int amount = check_battlefield_for_special_card(player, card, t_player, CBFSC_GET_COUNT, &this_test);
		if( amount > 0 ){
			damage_player(t_player, amount, player, card);
		}
	}

	return 0;
}

int card_death_or_glory(int player, int card, event_t event)
{
	/* CARD_ID_DEATH_OR_GLORY	4976
	Death or Glory	|4|W
	Sorcery
	Separate all creature cards in your graveyard into two piles. Exile the pile of an opponent's choice and return the other to the battlefield. */

	if (event == EVENT_RESOLVE_SPELL)
	  {
		/* Move creatures into local dead[] array and obliterate from graveyard, to prevent interactions with creatures that manipulate the graveyard as they
		 * enter the battlefield (such as Gravedigger, Angel of Glory's Rise, Sutured Ghoul, etc.).  This causes problems with Grafdigger's Cage - the creatures
		 * will get moved to the top of their graveyard.  On the other hand, it's only one card.  We could also work around it directly here, by adding another
		 * code path if there's a Cage on the battlefield - don't obliterate cards early, and keep track of the graveyard indices when building piles so the
		 * right ones can be exiled.  Let's wait on that until someone complains.  And at that point, probably better to fix reanimate_all() to work right with
		 * Gravedigger-like cards. */
		int dead[500];
		int dead_count = 0;
		const int* grave = get_grave(player);
		int i;
		for (i = 0; i < 500 && grave[i] != -1;)
		  if (is_what(-1, grave[i], TYPE_CREATURE))
			{
			  dead[dead_count] = grave[i];
			  ++dead_count;
			  obliterate_card_in_grave(player, i);
			}
		  else
			++i;

		if (dead_count > 0)
		  {
			int piles[2][dead_count];

			separate_into_two_piles(player, dead, dead_count, piles);

			int chosen = choose_between_two_piles(1-player, dead_count, piles, AI_MAX_VALUE, "Exile these");

			// Exile the chosen pile
			int any_exiled = 0;
			int* rfg = rfg_ptr[player];
			int rfg_pos = count_rfg(player);
			for (i = 0; i < dead_count; ++i)
			  if (piles[chosen][i] != iid_draw_a_card && piles[chosen][i] != -1)
				{
				  rfg[rfg_pos] = piles[chosen][i];
				  ++rfg_pos;
				  any_exiled = 1;
				}
			if (any_exiled)
			  play_sound_effect(WAV_DESTROY);

			// Now add the non-chosen pile to graveyard and reanimate them, one at a time
			for (i = 0; i < dead_count; ++i)
			  if (piles[1 - chosen][i] != iid_draw_a_card && piles[1 - chosen][i] != -1)
				{
				  int pos = raw_put_iid_on_top_of_graveyard(player, piles[1 - chosen][i]);
				  increase_trap_condition(player, TRAP_CARDS_TO_GY_FROM_ANYWHERE, -1);	// Since not really putting in graveyard
				  reanimate_permanent(player, card, player, pos, REANIMATE_DEFAULT);
				}
		  }

		kill_card(player, card, KILL_DESTROY);
	  }

	return basic_spell(player, card, event);
}

int card_desperate_research(int player, int card, event_t event){
	/*
	Desperate Research |1|B
	Sorcery
	Name a card other than a basic land card.
	Then reveal the top seven cards of your library and put all of them with that name into your hand. Exile the rest.
	*/
	if(event == EVENT_RESOLVE_SPELL ){
		int *deck = deck_ptr[player];
		int csvid = -1;
		int cd = count_deck(player);
		if( player == AI ){
			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			test.subtype = SUBTYPE_BASIC;
			test.subtype_flag = DOESNT_MATCH;
			csvid = ai_name_a_random_csvid(player, card, player, 0, &test);
		}
		else{
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Choose a card name other than a basic land card name.");
			test.subtype = SUBTYPE_BASIC;
			test.subtype_flag = DOESNT_MATCH;
			csvid = new_card_from_list(player, 3, &test);
		}
		if( csvid != -1 ){
			int max = cd < 7 ? cd : 7;
			if( max  ){
				show_deck( player, deck, max, "Cards revealed by Desperate Research", 0, str_Done );
				int i;
				for(i=0; i<max; i++){
					if( cards_data[deck[0]].id == csvid ){
						add_card_to_hand(player, deck[0]);
						remove_card_from_deck(player, 0);
					}
					else{
						rfg_top_n_cards_of_deck(player, 1);
					}
				}
			}
		}

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_dismantling_blow(int player, int card, event_t event){

	/* Dismantling Blow	|2|W
	 * Instant
	 * Kicker |2|U
	 * Destroy target artifact or enchantment.
	 * If ~ was kicked, draw two cards. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_XU(2, 1));
		}
	}
	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			if( kicked(player, card) ){
				draw_cards(player, 2);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_devouring_strossus(int player, int card, event_t event){
	/* CARD_ID_DEVOURING_STROSSUS	4979
	Devouring Strossus	|5|B|B|B
	Creature - Horror 9/9
	Flying, trample
	At the beginning of your upkeep, sacrifice a creature.
	Sacrifice a creature: Regenerate ~. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		new_sacrifice(player, card, player, SAC_CAUSED | SAC_NO_CANCEL, &test);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		return regeneration(player, card, event, MANACOST0);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_CREATURE | GAA_REGENERATION, MANACOST0, 0, NULL, NULL);
}

int card_distorting_wake(int player, int card, event_t event){
	/* CARD_ID_DISTORTING_WAKE	4981
	Distorting Wake	|X|U|U|U
	Sorcery
	Return X target nonland permanents to their owners' hands. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;
	td.allow_cancel = 2; //"Done" button

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, NULL, 1, NULL);
	}

	if(event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int trgs = instance->number_of_targets = 0;
		int max_targets = has_mana(player, COLOR_ANY, -1) + true_get_updated_casting_cost(player, card, -1, event, -1);
		while( can_target(&td) && trgs < max_targets ){
				if( new_pick_target(&td, "Select target nonland permanent.", trgs, 0 | GS_LITERAL_PROMPT) ){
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
		int mana_to_charge = trgs + true_get_updated_casting_cost(player, card, -1, event, -1);
		charge_mana(player, COLOR_ANY, mana_to_charge);
		if( spell_fizzled != 1 ){
			instance->info_slot = trgs;
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				bounce_permanent(instance->targets[i].player, instance->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dream_thrush(int player, int card, event_t event){
	/* CARD_ID_DREAM_THRUSH	4985
	Dream Thrush	|1|U
	Creature - Bird 1/1
	Flying
	|T: Target land becomes the basic land type of your choice until end of turn.

	CARD_ID_REEF_SHAMAN	5428
	Reef Shaman	|U
	Creature - Merfolk Shaman 0/2
	|T: Target land becomes the basic land type of your choice until end of turn.

	CARD_ID_SEA_SNIDD	5296
	Sea Snidd	|4|U
	Creature - Beast 3/3
	|T: Target land becomes the basic land type of your choice until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
    card_instance_t *inst = get_card_instance(player, card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
		    int color = choose_a_land(player, COLOR_BLACK + recorded_rand(player, COLOR_WHITE - COLOR_BLACK + 1));
		    int leg = create_targetted_legacy_effect(player, card, &fx_change_landtype, inst->targets[0].player, inst->targets[0].card);
		    card_instance_t* legacy = get_card_instance(player, leg);
		    legacy->targets[1].player = color;
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
	                                  "Select target land it becomes the basic land type of your choice.");
}

// drake skull cameo -->  plain_mana_producer

int card_dromar_the_banisher(int player, int card, event_t event){
	/*
	Dromar, the Banisher |3|W|U|B
	Legendary Creature - Dragon 6/6
	Flying
	Whenever ~ deals combat damage to a player, you may pay {2}{U}.
	If you do, choose a color, then return all creatures of that color to their owners' hands.
	*/
	check_legend_rule(player, card, event);

	invasion_dragon(player, card, event, MANACOST_XU(2, 1));

	if( event == EVENT_DAMAGE_TRIGGER_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = 1<<choose_a_color(player, get_deck_color(player, 1-player));
		new_manipulate_all(player, card, 2, &this_test, ACT_BOUNCE);
	}

	return 0;
}

int card_elfhame_sanctuary(int player, int card, event_t event){
	/*
	Elfhame Sanctuary |1|G
	Enchantment
	At the beginning of your upkeep, you may search your library for a basic land card, reveal that card, and put it into your hand.
	If you do, you skip your draw step this turn and shuffle your library.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->targets[1].card = 0;
	}

	if( current_turn == player && trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG)
	     && reason_for_trigger_controller == player){
		if( event == EVENT_TRIGGER ){
			int trig_mode = player == HUMAN ? RESOLVE_TRIGGER_OPTIONAL : 0;
			if( player == AI && get_card_instance(player, card)->targets[1].card > -1 ){
				test_definition_t test;
				default_test_definition(&test, TYPE_LAND);
				test.zone = TARGET_ZONE_HAND;
				int lands_in_hand = check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test);
				if( ! lands_in_hand ){
					if( count_subtype(player, TYPE_LAND, -1) <= 3 || hand_count[player] >= 5 ){
						trig_mode = RESOLVE_TRIGGER_MANDATORY;
					}
				}
			}
			event_result |= trig_mode;
		}
		else if (event == EVENT_RESOLVE_TRIGGER){
				int count = count_upkeeps(current_turn);
				while( count > 0 ){
						/* Ruling 10/4/2004: The "if you do" means "if you search your library". You get to skip your draw step and
						 * shuffle your deck even if you don't find (or choose not to find) a basic land. */
						test_definition_t this_test;
						new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
						this_test.subtype = SUBTYPE_BASIC;
						int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
						get_card_instance(player, card)->targets[1].card = result;
						get_card_instance(player, card)->targets[1].player = 66;
						count--;
				}
		}
	}

	if( get_card_instance(player, card)->targets[1].player == 66 ){
		skip_your_draw_step(player, event);
	}

	if( event == EVENT_CLEANUP ){
		get_card_instance(player, card)->targets[1].player = 0;
	}

	return global_enchantment(player, card, event);
}

int card_elvish_champion(int player, int card, event_t event){
	/* CARD_ID_ELVISH_CHAMPION	1024
	Elvish Champion	|1|G|G
	Creature - Elf 2/2
	Other Elf creatures get +1/+1 and have |H2forestwalk. (They can't be blocked as long as defending player controls |Ha Forest.) */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( ! affect_me(player, card) && has_creature_type(affected_card_controller, affected_card, SUBTYPE_ELF) ){
			switch( event ){
					case EVENT_POWER:
					case EVENT_TOUGHNESS:
						event_result++;
						break;
					case EVENT_ABILITIES:
						event_result |= get_hacked_walk(player, card, KEYWORD_FORESTWALK);
						break;
					default:
						break;
			}
		}
	}
	return 0;
}

int card_empress_galina(int player, int card, event_t event){
	/* CARD_ID_EMPRESS_GALINA	4992
	Empress Galina	|3|U|U
	Legendary Creature - Merfolk 1/3
	|U|U, |T: Gain control of target legendary permanent. (This effect lasts indefinitely.) */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.allowed_controller = 1-player;
	td.preferred_controller = 1-player;
	td.required_subtype = SUBTYPE_LEGEND;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td)  ){
			gain_control_permanently(instance->parent_controller, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_U(2), 0, &td, "TARGET_LEGENDARY_PERMANENT");
}

int card_exclude(int player, int card, event_t event){
	/*
	  Exclude |2|U
	  Instant, 2U
	  Counter target creature spell.
	  Draw a card.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, &td, 0) ){
			draw_cards(player, 1);
			card_instance_t *instance= get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, &td, NULL, 1, NULL);
}

int card_fact_or_fiction(int player, int card, event_t event){
	/* CARD_ID_FACT_OR_FICTION	4996
	Fact or Fiction	|3|U
	Instant
	Reveal the top five cards of your library. An opponent separates those cards into two piles. Put one pile into your hand and the other into your graveyard.*/

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		ai_modifier += 48;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		effect_fof(player, player, 5, TUTOR_GRAVE);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_fires_of_yavimaya(int player, int card, event_t event){
  /* Fires of Yavimaya	|1|R|G
   * Enchantment
   * Creatures you control have haste.
   * Sacrifice this enchantment: Target creature gets +2/+2 until end of turn. */

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && in_play(affected_card_controller, affected_card) &&
			is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
		{
			haste(affected_card_controller, affected_card, event);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_geothermal_crevice(int player, int card, event_t event){
	/* CARD_ID_GEOTHERMAL_CREVICE	5003
	Geothermal Crevice	""
	Land
	~ enters the battlefield tapped.
	|T: Add |R.
	|T, Sacrifice ~: Add |B|G. */

	return sac_land_tapped(player, card, event, COLOR_RED, COLOR_BLACK, COLOR_GREEN);
}

int card_galinas_knight(int player, int card, event_t event){
	/*
	  Galina's Knight |W|U
	  Creature - Merfolk Knight 2/2
	  Protection from red
	*/
	if( ! is_humiliated(player, card, AL_STATIC) ){
		protection_from_red(player, card, event);
	}
	return 0;
}

int card_ghitu_fire(int player, int card, event_t event){
	/* Ghitu Fire	|X|R	0x20088e2
	 * Sorcery
	 * You may cast ~ as though it had flash if you pay |2 more to cast it.
	 * ~ deals X damage to any target. */
	spell_can_be_cast_as_instant_by_paying_2(player, card, event);

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, instance->info_slot);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_ANY", 1, NULL);
}

int card_glimmering_angel(int player, int card, event_t event){
	/*
	  Glimmering Angel |3|W
	  Creature - Angel 2/2
	  Flying
	  {U}: ~ gains shroud until end of turn. (It can't be the target of spells or abilities.)
	*/
	return generic_shade(player, card, event, 0, MANACOST_U(1), 0, 0, KEYWORD_SHROUD, 0);
}

int card_global_ruin(int player, int card, event_t event)
{
	/* CARD_ID_GLOBAL_RUIN	5005
	Global Ruin	|4|W
	Sorcery
	Each player chooses from the lands they control a land of each basic land type, then sacrifices the rest. */

  if (event == EVENT_CAN_CAST)
	return 1;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  int subtypes[5] = {SUBTYPE_SWAMP, SUBTYPE_ISLAND, SUBTYPE_FOREST, SUBTYPE_MOUNTAIN, SUBTYPE_PLAINS};

	  target_definition_t td;
	  default_target_definition(player, card, &td, TYPE_LAND);
	  td.illegal_abilities = 0;

	  card_instance_t* instance = get_card_instance(player, card);

	  int pl, i;
	  char marked[2][151] = {{0}};
	  // Each player targets a land of each type.  Mark them.
	  APNAP(p,
			{
			  td.allowed_controller = td.preferred_controller = td.who_chooses = p;
			  for (i = 0; i < 5; ++i)
				{
				  td.required_subtype = subtypes[i];
				  if (can_target(&td))
					{
					  load_text(0, "WOOD_ELVES");
					  if (select_target(player, card, &td, text_lines[i], &instance->targets[0]))
						{
						  instance->number_of_targets = 0;
						  marked[instance->targets[0].player][instance->targets[0].card] = 1;
						  state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
						}
					}
				}
			});

	  int can_sac[2];

	  // Unmark the chosen lands; mark all other lands.
	  for (pl = 0; pl <= 1; ++pl)
		{
		  for (i = 0; i < active_cards_count[pl]; ++i)
			if (marked[pl][i])
			  {
				marked[pl][i] = 0;
				state_untargettable(pl, i, 0);
			  }
			else if (in_play(pl, i) && is_what(pl, i, TYPE_LAND))
			  marked[pl][i] = 1;

		  can_sac[pl] = can_sacrifice(player, pl, 1, TYPE_LAND, 0);
		}

	  // Each player who can sacrifice sacrifices all marked lands.
	  APNAP(p,
			{
			  if (can_sac[p])
				for (i = 0; i < active_cards_count[p]; ++i)
				  if (marked[p][i])
					kill_card(p, i, KILL_SACRIFICE);
			});

	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_hanna_ships_navigator(int player, int card, event_t event){
	/* CARD_ID_HANNA_SHIPS_NAVIGATOR	5009
	Hanna, Ship's Navigator	|1|W|U
	Legendary Creature - Human Artificer 1/2
	|1|W|U, |T: Return target artifact or enchantment card from your graveyard to your hand. */

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_ARTIFACT | TYPE_ENCHANTMENT, "Select an artifact or enchantment card.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int result = validate_target_from_grave_source(player, card, player, 0);
		if( result > -1 ){
			const int *grave = get_grave(player);
			add_card_to_hand(player, grave[result]);
			remove_card_from_grave(player, result);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_XUW(1, 1, 1), 0, NULL, NULL,
															0, &this_test, GS_GRAVE_RECYCLER);
}

int card_harsh_judgement(int player, int card, event_t event){
	/* CARD_ID_HARSH_JUDGMENT	5010
	Harsh Judgment	|2|W|W
	Enchantment
	As ~ enters the battlefield, choose a color.
	If an instant or sorcery spell of the chosen color would deal damage to you, it deals that damage to its controller instead. */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = 1<<choose_a_color_and_show_legacy(player, card, 1-player, -1);
	}

	if( event == EVENT_PREVENT_DAMAGE && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance(player, card);
		card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_card == -1 && damage->damage_target_player == player &&
				damage->damage_source_player != damage->damage_target_player && damage->info_slot > 0 )
			{
				if( instance->targets[3].player & TYPE_SPELL ){
					if( instance->initial_color & get_card_instance(player, card)->info_slot ){
						damage->damage_target_player = damage->damage_source_player;
					}
				}
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_heroes_reunion(int player, int card, event_t event){
	/* CARD_ID_HEROES_REUNION	5012
	Heroes' Reunion	|G|W
	Instant
	Target player gains 7 life. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) )
			gain_life(instance->targets[0].player, 7);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

// hunting kavu --> giant trap door spider

int card_irrigation_ditch(int player, int card, event_t event){
	/* CARD_ID_IRRIGATION_DITCH	5017
	Irrigation Ditch	""
	Land
	~ enters the battlefield tapped.
	|T: Add |W.
	|T, Sacrifice ~: Add |G|U. */

	return sac_land_tapped(player, card, event, COLOR_WHITE, COLOR_GREEN, COLOR_BLUE);
}

int card_jade_leech(int player, int card, event_t event){
	/* CARD_ID_JADE_LEECH	5018
	Jade Leech	|2|G|G
	Creature - Leech 5/5
	|SGreen spells you cast cost |G more to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		if( get_color(affected_card_controller, affected_card) & COLOR_TEST_GREEN ){
			COST_GREEN++;
		}
	}

	return 0;
}

int card_juntu_stakes(int player, int card, event_t event){
	/* CARD_ID_JUNTU_STAKES	5019
	Juntu Stakes	|2
	Artifact
	Creatures with power 1 or less don't untap during their controllers' untap steps. */

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && get_power(affected_card_controller, affected_card) < 2 ){
			card_instance_t *instance= get_card_instance(affected_card_controller, affected_card);
			instance->untap_status &= ~3;
		}
	}
	return 0;
}

int card_kangee_aerie_keeper(int player, int card, event_t event)
{
  /* Kangee, Aerie Keeper	|2|W|U
   * Legendary Creature - Bird Wizard 2/2
   * Kicker |X|2
   * Flying
   * When ~ enters the battlefield, if it was kicked, put X feather counters on it.
   * Other Bird creatures get +1/+1 for each feather counter on ~. */

  check_legend_rule(player, card, event);

  if (event == EVENT_CAST_SPELL && affect_me(player, card)
	  && has_mana(player, COLOR_ANY, 2)
	  && do_dialog(player, player, card, -1, -1, " Pay kicker\n Pass", has_mana(player, COLOR_ANY, 3) ? 0 : 1) == 0
	  && charge_mana_multi(player, MANACOST_X(2))
	  && charge_mana_multi(player, MANACOST_X(-1)))
	{
		set_x_for_x_spells(player, card, event, x_value);
		set_special_flags(player, card, SF_KICKED);
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( kicked(player, card) ){
			add_counters(player, card, player, card, COUNTER_FEATHER, get_card_instance(player, card)->info_slot);
		}
	}

	int counters;
	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && ! is_humiliated(player, card, AL_STATIC) &&
		(counters = count_counters(player, card, COUNTER_FEATHER)))
	{
		boost_subtype(player, card, event, SUBTYPE_BIRD, counters,counters, 0,0, BCT_CONTROLLER_ONLY);
	}

	return 0;
}

int card_kavu_chameleon(int player, int card, event_t event){
	/* CARD_ID_KAVU_CHAMELEON	5022
	Kavu Chameleon	|3|G|G
	Creature - Kavu 4/4
	This spell can't be countered.
	|G: ~ becomes the color of your choice until end of turn. */

	cannot_be_countered(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int clr = 1<<choose_a_color(player, get_deck_color(player, 1-player));
		change_color(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, clr,
					CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT|CHANGE_COLOR_NO_SLEIGHT);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_G(1), 0, NULL, NULL);
}

int card_kavu_lair(int player, int card, event_t event){
	/*
	Kavu Lair |2|G
	Enchantment
	Whenever a creature with power 4 or greater enters the battlefield, its controller draws a card.
	*/

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.power = 3;
		this_test.power_flag = F5_POWER_GREATER_THAN_VALUE;
		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(trigger_cause_controller, 1);
	}

	return global_enchantment(player, card, event);
}

int card_kavu_monarch(int player, int card, event_t event){
	/*
	Kavu Monarch |2|R|R
	Creature - Kavu 3/3
	Kavu creatures have trample.
	Whenever another Kavu enters the battlefield, put a +1/+1 counter on ~.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_KAVU;
		this_test.not_me = 1;
		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}

	boost_creature_type(player, card, event, SUBTYPE_KAVU, 0, 0, KEYWORD_TRAMPLE, BCT_INCLUDE_SELF);

	return 0;
}

int card_kavu_titan(int player, int card, event_t event){
	/* CARD_ID_KAVU_TITAN	5028
	Kavu Titan	|1|G
	Creature - Kavu 2/2
	Kicker |2|G (You may pay an additional |2|G as you cast this spell.)
	If ~ was kicked, it enters the battlefield with three +1/+1 counters on it and with trample. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XG(2, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 3);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		event_result |= KEYWORD_TRAMPLE;
	}

	return 0;
}

int card_keldon_necropolis(int player, int card, event_t event){
	/* Keldon Necropolis	""	0x2008914
	 * Legendary Land
	 * |T: Add |C.
	 * |4|R, |T, Sacrifice a creature: ~ deals 2 damage to any target. */
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER );
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 0;

	card_instance_t *instance = get_card_instance( player, card );

	check_legend_rule(player, card, event);

	if( event == EVENT_ACTIVATE ){
		int choice = instance->number_of_targets = instance->info_slot = 0;
		if( ! paying_mana() &&
			generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_TARGET, MANACOST_XR(5, 1), 0, &td, NULL)
		  ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Sac & damage\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			tapped_for_mana_color = -1;
			if( charge_mana_for_activated_ability(player, card, 4, 0, 0, 0, 1, 0) &&
				sacrifice(player, card, player, 0, TYPE_CREATURE, 0, 0, 0, 0, 0, 0, 0, -1, 0) &&
				pick_target(&td, "TARGET_ANY")
			  ){
					instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
				spell_fizzled = 1;
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			if( valid_target(&td) ){
				damage_target0(player, card, 2);
			}
		}
	}

	return 0;
}

int card_liberate(int player, int card, event_t event){
	/* CARD_ID_LIBERATE	5030
	Liberate	|1|W
	Instant
	Exile target creature you control. Return that card to the battlefield under its owner's control at the beginning of the next end step. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	if( player == AI ){
		td.required_state = TARGET_STATE_DESTROYED;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			if( player == AI ){
				regenerate_target(instance->targets[0].player, instance->targets[0].card);
			}
			remove_until_eot(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	if( player == AI ){
		return generic_spell(player, card, event, GS_REGENERATION | GS_CAN_TARGET, &td, NULL, 1, NULL);
	}
	else{
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
	}
	return 0;
}

int card_loafing_giant(int player, int card, event_t event){
	/* CARD_ID_LOAFING_GIANT	5035
	Loafing Giant	|4|R
	Creature - Giant 4/6
	Whenever ~ attacks or blocks, mill a card. If a land card was milled this way, prevent all combat damage ~ would deal this turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY || (blocking(player, card, event) && ! is_humiliated(player, card, AL_TRIG)) )
	{
		int *deck = deck_ptr[player];
		if( deck[0] != -1 ){
			int iid = deck[0];
			mill(player, 1);
			if( is_what(-1, iid, TYPE_LAND) ){
				negate_combat_damage_this_turn(player, card, player, card, 0);
			}
		}
	}
	return 0;
}

int card_malice_spite(int player, int card, event_t event){
	/*
	  Malice |3|B
	  Instant
	  Destroy target nonblack creature. It can't be regenerated.

	  Spite |3|U
	  Instant
	  Counter target noncreature spell.
	*/

	if( event == EVENT_MODIFY_COST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

		target_definition_t td1;
		counterspell_target_definition(player, card, &td1, 0);
		td1.illegal_type = TYPE_CREATURE;

		generic_split_card(player, card, event, CARD_ID_MALICE, can_target(&td), 10, CARD_ID_SPITE, counterspell(player, card, EVENT_CAN_CAST, &td1, 0), 8);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		new_pick_target(&td, "Select target non-black creature.", 0, 1 | GS_LITERAL_PROMPT);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[0].player = card_on_stack_controller;
		instance->targets[0].card = card_on_stack;
		instance->number_of_targets = 1;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	target_definition_t td1;
	counterspell_target_definition(player, card, &td1, 0);
	td1.illegal_type = TYPE_CREATURE;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) && valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		if( (instance->info_slot & 2) && counterspell_validate(player, card, &td1, 0) ){
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_split_card(player, card, event, CARD_ID_MALICE, can_target(&td), 10, CARD_ID_SPITE, counterspell(player, card, EVENT_CAN_CAST, &td1, 0), 8);
}

int card_metathran_aerostat(int player, int card, event_t event){
	/* CARD_ID_METATHRAN_AEROSTAT	5041
	Metathran Aerostat	|2|U|U
	Creature - Metathran 2/2
	Flying
	|X|U: You may put a creature card with converted mana cost X from your hand onto the battlefield. If you do, return ~ to its owner's hand. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);

		char buffer[100];
		scnprintf(buffer, 100, "Select a creature card with CMC %d.", instance->info_slot);
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, buffer);
		this_test.cmc = instance->info_slot;
		if( new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &this_test) > -1 ){
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XU(-1, 1), 0, NULL, NULL);
}

// Metathran Transport => 0x2011c8a card_fylamarid

int card_meteor_storm(int player, int card, event_t event){
	/* Meteor Storm	|R|G	0x2008928
	 * Enchantment
	 * |2|R|G, Discard two cards at random: ~ deals 4 damage to any target. */
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_ACTIVATE && hand_count[player] > 1 ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XGR(2, 1, 1), 0, &td, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XGR(2, 1, 1), 0, &td, "TARGET_ANY");
		if( spell_fizzled != 1 ){
			multidiscard(player, 2, 1);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 4);
		}
	}

	return 0;
}

int card_nightscape_apprentice(int player, int card, event_t event){
	/*
	  Nightscape Apprentice |B
	  Creature - Zombie Wizard 1/1
	  {U}, {T}: Put target creature you control on top of its owner's library.
	  {R}, {T}: Target creature gains first strike until end of turn.
	*/

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player &&
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL) )
	{
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	return invasion_apprentices(player, card, event, COLOR_BLUE, COLOR_RED);
}

int card_nightscape_master(int player, int card, event_t event){
	/* CARD_ID_NIGHTSCAPE_MASTER	5048
	Nightscape Master	|2|B|B
	Creature - Zombie Wizard 2/2
	|U|U, |T: Return target creature to its owner's hand.
	|R|R, |T: ~ deals 2 damage to target creature. */

	return invasion_masters(player, card, event, COLOR_BLUE, COLOR_RED);
}

int card_noble_panther(int player, int card, event_t event){
	/*
	  Noble Panther English |1|W|G
	  Creature - Cat 3/3
	  1|: ~ gains first strike until end of turn.
	*/
	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_X(1), 0, NULL, NULL) )
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;

	return generic_shade(player, card, event, 0, MANACOST_X(1), 0, 0, KEYWORD_FIRST_STRIKE, 0);
}

int card_obliterate(int player, int card, event_t event)
{
  /* Obliterate	|6|R|R
   * Sorcery
   * ~ can't be countered.
   * Destroy all artifacts, creatures, and lands. They can't be regenerated. */

  cannot_be_countered(player, card, event);
  return card_jokulhaups(player, card, event);
}

int card_opt(int player, int card, event_t event){
	/* CARD_ID_OPT	5051
	Opt	|U
	Instant
	Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
	Draw a card. */

	if( event == EVENT_RESOLVE_SPELL){
		scry(player, 1);
		draw_cards(player, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_ordered_migration(int player, int card, event_t event)
{
    /* Ordered Migration	|3|W|U
     * Sorcery
     * Domain - Put a 1/1 |Sblue Bird creature token with flying onto the battlefield for each basic land type among lands you control. */

	if (event == EVENT_RESOLVE_SPELL)
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_BIRD, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_BLUE;
		token.qty = count_domain(player, card);
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_overabundance(int player, int card, event_t event){
	/* CARD_ID_OVERABUNDANCE	5054
	Overabundance	|1|R|G
	Enchantment
	Whenever a player taps a land for mana, that player adds one mana of any type that land produced, and ~ deals 1 damage to the player. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		if( event == EVENT_TAP_CARD && is_what(affected_card_controller, affected_card, TYPE_LAND) && tapped_for_mana_color >= 0 ){
			damage_player(affected_card_controller, 1, player, card);
		}
	}

	return card_mana_flare(player, card, event);
}

int card_overload(int player, int card, event_t event){
	/* CARD_ID_OVERLOAD	5055
	Overload	|R
	Instant
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	Destroy target artifact if its converted mana cost is 2 or less. If ~ was kicked, destroy that artifact if its converted mana cost is 5 or less instead. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( pick_target(&td, "TARGET_ARTIFACT") ){
			if( get_cmc(instance->targets[0].player, instance->targets[0].card) > 2 ){
				do_kicker(player, card, MANACOST_X(2));
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			if( ! kicked(player, card) && get_cmc(instance->targets[0].player, instance->targets[0].card) < 3 ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
			if( kicked(player, card) && get_cmc(instance->targets[0].player, instance->targets[0].card) < 6 ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
				}

		  }
	  kill_card(player, card, KILL_DESTROY );
	}
	return 0;
}

int card_phyrexian_altar(int player, int card, event_t event){
/* CARD_ID_PHYREXIAN_ALTAR	5057
Phyrexian Altar	|3
Artifact
Sacrifice a creature: Add one mana of any color to your mana pool. */

	if( ! IS_GAA_EVENT(event) && !(event == EVENT_COUNT_MANA && affect_me(player, card)) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");

	if( event == EVENT_CAN_ACTIVATE && can_produce_mana(player, card) ){
		return new_can_sacrifice_as_cost(player, card, &test);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 36;
		if( new_sacrifice(player, card, player, SAC_AS_COST, &test) ){
			FORCE(produce_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 1));
			tapped_for_mana_color = -2;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( can_produce_mana(player, card) && new_can_sacrifice_as_cost(player, card, &test)){
			declare_mana_available_hex(player, 1, COLOR_TEST_ANY_COLORED);
		}
	}

	return 0;
}

int card_phyrexian_delver(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_DELVER	5059
	Phyrexian Delver	|3|B|B
	Creature - Zombie 3/2
	When ~ enters the battlefield, return target creature card from your graveyard to the battlefield. You lose life equal to that card's converted mana cost.*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		if( count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
			int result = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_VALUE, &this_test);
			lose_life(player, get_cmc(player, result));
		}
	}

	return 0;
}

int card_phyrexian_infiltrator(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_INFILTRATOR	5060
	Phyrexian Infiltrator	|2|B
	Creature - Minion 2/2
	|2|U|U: Exchange control of ~ and target creature. (This effect lasts indefinitely.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = ANYBODY;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(2, 2), 0, &td, "TARGET_CREATURE");
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(2, 2), 0, &td, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			ai_modifier += (instance->targets[0].player != player ? 48 : -48);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) && in_play(instance->parent_controller, instance->parent_card) ){
			if( instance->parent_controller != instance->targets[0].player ){
				exchange_control_of_target_permanents(instance->parent_controller, instance->parent_card,
														instance->parent_controller, instance->parent_card,
														instance->targets[0].player, instance->targets[0].card);
			}
		}
	}

	return 0;
}

int card_phyrexian_lens(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_LENS	5061
	Phyrexian Lens	|3
	Artifact
	|T, Pay 1 life: Add one mana of any color to your mana pool. */

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producer(player, card, event) ){
			return can_pay_life(player, 1);
		}
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 36;

		produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 1);
		if( spell_fizzled != 1){
			lose_life(player, 1);
		}
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( can_pay_life(player, 1) ){
			return mana_producer(player, card, event);
		}
	}

	return 0;
}

int card_plague_spitter(int player, int card, event_t event){
	/* CARD_ID_PLAGUE_SPITTER	5065
	Plague Spitter	|2|B
	Creature - Horror 2/2
	At the beginning of your upkeep, ~ deals 1 damage to each creature and each player.
	When ~ dies, ~ deals 1 damage to each creature and each player. */

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		new_damage_all(player, card, 2, 1, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
	}

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		new_damage_all(player, card, 2, 1, NDA_ALL_CREATURES | NDA_PLAYER_TOO, NULL);
	}

	return 0;
}

int card_plague_spores(int player, int card, event_t event)
{
    /* Plague Spores	|4|B|R
     * Sorcery
     * Destroy target non|Sblack creature and target land. They can't be regenerated. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}


	target_definition_t td_creature;
	default_target_definition(player, card, &td_creature, TYPE_CREATURE);
	td_creature.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	target_definition_t td_land;
	default_target_definition(player, card, &td_land, TYPE_LAND);

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && can_target(&td_land) ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td_creature, NULL, 1, NULL);
	}

	if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
		instance->number_of_targets = 0;
		char msg[100];
		scnprintf(msg, 100, "%s", get_sleighted_color_text(player, card, "Select target non-%s creature.", COLOR_BLACK));
		if( new_pick_target(&td_creature, msg, 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td_land, "TARGET_LAND", 1, 1);
		}
	}

	if (event == EVENT_RESOLVE_SPELL)
	{
		if (validate_target(player, card, &td_creature, 0))
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);

		if (validate_target(player, card, &td_land, 1))
			kill_card(instance->targets[1].player, instance->targets[1].card, KILL_BURY);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_planar_portal(int player, int card, event_t event){
	/* CARD_ID_PLANAR_PORTAL	1116
	Planar Portal	|6
	Artifact
	|6, |T: Search your library for a card and put that card into your hand. Then shuffle your library. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, "Select a card to tutor.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(6), 0, NULL, NULL);
}

int card_probe(int player, int card, event_t event){
	/* CARD_ID_PROBE	5071
	Probe	|2|U
	Sorcery
	Kicker |1|B (You may pay an additional |1|B as you cast this spell.)
	Draw three cards, then discard two cards.
	If ~ was kicked, target player discards two cards. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		basic_spell(player, card, event);
		do_kicker(player, card, MANACOST_XB(1, 1));
		if( kicked(player, card) ){
			instance->number_of_targets = 0;
			if( can_target(&td) ){
				pick_target(&td, "TARGET_PLAYER");
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 3);
		multidiscard(player, 2, player);
		if( kicked(player, card) && valid_target(&td) ){
			new_multidiscard(instance->targets[0].player, 2, 0, player);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_prohibit(int player, int card, event_t event){
	/* CARD_ID_PROHIBIT	5072
	Prohibit	|1|U
	Instant
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	Counter target spell if its converted mana cost is 2 or less. If ~ was kicked, counter that spell if its converted mana cost is 4 or less instead. */

	if( event == EVENT_CAN_CAST ){
		int result = counterspell(player, card, event, NULL, 0);
		if( result ){
			if( player == AI ){
				int cmc = get_cmc(card_on_stack_controller, card_on_stack);
				if( cmc < 5 ){
					if( cmc <=2 || (cmc > 2 && has_mana(player, COLOR_COLORLESS, 2)) ){
						return result;
					}
				}
			}
			else{
				return result;
			}
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		counterspell(player, card, event, NULL, 0);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_X(2));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if (counterspell_validate(player, card, NULL, 0)){
			card_instance_t *instance = get_card_instance(player, card);
			int cmc = get_cmc(instance->targets[0].player, instance->targets[0].card);
			int good = (cmc <=2 || (cmc > 2 && cmc <= 4 && kicked(player, card))) ? 1 : 0;
			if( good ){
				real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_pyre_zombie(int player, int card, event_t event){
	/* Pyre Zombie	|1|B|R	0x2002280
	 * Creature - Zombie 2/1
	 * At the beginning of your upkeep, if ~ is in your graveyard, you may pay |1|B|B. If you do, return ~ to your hand.
	 * |1|R|R, Sacrifice ~: It deals 2 damage to any target. */
	if( event == EVENT_GRAVEYARD_ABILITY_UPKEEP ){
		if( has_mana_multi(player, MANACOST_XB(1, 2)) ){
			int choice = do_dialog(player, player, card, -1, -1," Return Pyre Zombie to hand\n Pass", 0);
			if( choice == 0 ){
				charge_mana_multi(player, MANACOST_XB(1, 2));
				if( spell_fizzled != 1){
					remove_state(player, card, STATE_INVISIBLE);
					hand_count[player]++;
					return -1;
				}
			}
		}
		return -2;
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 2);
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_XR(1, 2), 0,
									&td, "TARGET_ANY");
}

int card_raging_kavu(int player, int card, event_t event){
	/* CARD_ID_RAGING_KAVU	5081
	Raging Kavu	|1|R|G
	Creature - Kavu 3/1
	Flash
	Haste */

	haste(player, card, event);
	return flash(player, card, event);
}

int card_reckless_assault(int player, int card, event_t event){
	/* Reckless Assault	|2|B|R	0x2008973
	 * Enchantment
	 * |1, Pay 2 life: ~ deals 1 damage to any target. */
	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			damage_target0(player, card, 1);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(1), 2, &td, "TARGET_ANY");
}

int card_recoil(int player, int card, event_t event){
/* CARD_ID_RECOIL	1554
Recoil	|1|U|B
Instant
Return target permanent to its owner's hand. Then that player discards a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			int owner = get_owner(instance->targets[0].player, instance->targets[0].card);bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			if( hand_count[owner] > 0 ){
				discard(owner, 0, player);
			}
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
}

int card_repulse(int player, int card, event_t event){
	/* CARD_ID_REPULSE	1352
	Repulse	|2|U
	Instant
	Return target creature to its owner's hand.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_restock(int player, int card, event_t event){

	/* Restock	|3|G|G
	 * Sorcery
	 * Return two target cards from your graveyard to your hand. Exile ~. */

	if( event == EVENT_CAN_CAST ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		if( generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 0, &this_test)){
			return count_graveyard(player) >= 2;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t* instance = get_card_instance(player, card);
		select_multiple_cards_from_graveyard_source(player, player, -1, AI_MAX_VALUE, NULL, 2, &instance->targets[0]);
	}

	if( event == EVENT_RESOLVE_SPELL){
		int i, num_validated = 0;
		for (i = 0; i < 2; ++i){
			int selected = validate_target_from_grave_source(player, card, player, i);
			if (selected != -1){
				from_grave_to_hand(player, selected, TUTOR_HAND);
				++num_validated;
			}
		}
		if (num_validated == 0){
			spell_fizzled = 1;
			kill_card(player, card, KILL_DESTROY);
		}
		else {
			kill_card(player, card, KILL_EXILE);
		}
  }
  return 0;
}

// Reviving Dose => 0x2010ed4 card_revitalize

int card_reviving_vapors(int player, int card, event_t event){
	/* CARD_ID_REVIVING_VAPORS	5089
	Reviving Vapors	|2|W|U
	Instant
	Reveal the top three cards of your library and put one of them into your hand. You gain life equal to that card's converted mana cost.
	Put all other cards revealed this way into your graveyard. */

	if( event == EVENT_RESOLVE_SPELL){
		int amount = MIN(count_deck(player), 3);
		if( amount ){
			int *deck = deck_ptr[player];
			show_deck(1-player, deck, amount, "Cards revealed by Reviving Vapors", 0, str_Done );

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card to add to your hand.");
			this_test.create_minideck = amount;
			this_test.no_shuffle = 1;
			int result = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_CMC, &this_test);
			amount--;
			if( amount ){
				mill(player, amount);
			}
			gain_life(player, get_cmc(player, result));
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return basic_spell(player, card, event);
}

int card_reya_dawnbringer(int player, int card, event_t event){
	/* CARD_ID_REYA_DAWNBRINGER	5091
	Reya Dawnbringer	|6|W|W|W
	Legendary Creature - Angel 4/6
	Flying
	At the beginning of your upkeep, you may return target creature card from your graveyard to the battlefield. */

	check_legend_rule(player, card, event);

	upkeep_trigger_ability_mode(player, card, event, player, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( count_graveyard_by_type(player, TYPE_CREATURE) && ! graveyard_has_shroud(player) ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_CREATURE, "Select target creature card.");
			new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_CMC, &this_test);
		}
	}

	return 0;
}

int card_rith_the_awakener(int player, int card, event_t event){
	/* Rith, the Awakener	|3|R|G|W
	 * Legendary Creature - Dragon 6/6
	 * Flying
	 * Whenever ~ deals combat damage to a player, you may pay |2|G.
	 * If you do, choose a color, then put a 1/1 |Sgreen Saproling creature token onto the battlefield for each permanent of that color. */

	check_legend_rule(player, card, event);

	invasion_dragon(player, card, event, MANACOST_XG(2, 1));

	if( event == EVENT_DAMAGE_TRIGGER_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.color = 1<<choose_a_color(player, get_deck_color(player, 1-player));

		int amount = check_battlefield_for_special_card(player, card, ANYBODY, CBFSC_GET_COUNT, &this_test);
		generate_tokens_by_id(player, card, CARD_ID_SAPROLING, amount);
	}

	return 0;
}

int card_rout(int player, int card, event_t event){
	/* CARD_ID_ROUT	5097
	Rout	|3|W|W
	Sorcery
	You may cast ~ as though it had flash if you pay |2 more to cast it. (You may cast it any time you could cast an instant.)
	Destroy all creatures. They can't be regenerated. */

	if( ! is_unlocked(player, card, event, 10) ){ return 0; }
	spell_can_be_cast_as_instant_by_paying_2(player, card, event);
	return card_wrath_of_god(player, card, event);
}

int generic_protection_from(int player, int card, event_t event, color_test_t cols);
int card_sabertooth_nishoba(int player, int card, event_t event){
	/* Sabertooth Nishoba	|4|G|W
	 * Creature - Cat Beast Warrior 5/5
	 * Trample, protection from |Sblue and from |Sred */

	return generic_protection_from(player, card, event, COLOR_TEST_BLUE | COLOR_TEST_RED);
}

int card_saproling_infestation(int player, int card, event_t event){
	/* Saproling Infestation	|1|G
	 * Enchantment
	 * Whenever a player kicks a spell, you put a 1/1 |Sgreen Saproling creature token onto the battlefield. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && player == reason_for_trigger_controller ){
		if( check_special_flags(trigger_cause_controller, trigger_cause, SF_KICKED) ||
			check_special_flags(trigger_cause_controller, trigger_cause, SF_KICKED2)
		  ){
			  sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, NULL, player, card);
		}
	}

	if( event == EVENT_SP_ABILITY ){ 
		generate_token_by_id(player, card, CARD_ID_SAPROLING);
	}

	return global_enchantment(player, card, event);
}

int card_saproling_symbiosis(int player, int card, event_t event){
	/* Saproling Symbiosis	|3|G
	 * Sorcery
	 * You may cast ~ as though it had flash if you pay |2 more to cast it.
	 * Put a 1/1 |Sgreen Saproling creature token onto the battlefield for each creature you control. */

	spell_can_be_cast_as_instant_by_paying_2(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		generate_tokens_by_id(player, card, CARD_ID_SAPROLING, count_subtype(player, TYPE_CREATURE, -1));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

// seashell cameo --> plain_mana_producer

int card_shivan_harvest(int player, int card, event_t event){
	/* CARD_ID_SHIVAN_HARVEST	5115
	Shivan Harvest	|1|R
	Enchantment
	|1|R, Sacrifice a creature: Destroy target nonbasic land. */

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.required_subtype = SUBTYPE_NONBASIC;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_CREATURE | GAA_LITERAL_PROMPT, MANACOST_XR(1, 1),
									0, &td, "Select target nonbasic land.");
}

int card_skizzik(int player, int card, event_t event){
	/* CARD_ID_SKIZZIK	5118
	Skizzik	|3|R
	Creature - Elemental 5/3
	Kicker |R (You may pay an additional |R as you cast this spell.)
	Trample, haste
	At the beginning of the end step, sacrifice ~ unless it was kicked. */

	haste(player, card, event);

	if( event == EVENT_RESOLVE_SPELL && ! kicked(player, card) ){
		haste_and_remove_at_beginning_of_next_end_step(player, card, player, card, KILL_SACRIFICE);
	}

	return kicker(player, card, event, MANACOST_R(1));
}

int card_slay2(int player, int card, event_t event){
	/*
	  Slay |2|B
	  Instant, 2B (3)
	  Destroy target green creature. It can't be regenerated.
	  Draw a card.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
						get_sleighted_color_text(player, card, "Select target %s creature.", COLOR_GREEN), 1, NULL);
}

int card_sleepers_robe(int player, int card, event_t event)
{
  // original code : 0x4DBC2B

  /* Sleeper's Robe	|U|B
   * Enchantment - Aura
   * Enchant creature
   * Enchanted creature has fear.
   * Whenever enchanted creature deals combat damage to an opponent, you may draw a card. */

	int packets = equipped_creature_deals_damage(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_OPPONENT|
												DDBM_TRIGGER_OPTIONAL);
	if( packets )
		draw_cards(player, packets);

	return generic_aura(player, card, event, player, 0, 0, 0,SP_KEYWORD_FEAR, 0, 0, 0);
}

int card_smoldering_tar(int player, int card, event_t event){
	/* CARD_ID_SMOLDERING_TAR	5122
	Smoldering Tar	|2|B|R
	Enchantment
	At the beginning of your upkeep, target player loses 1 life.
	Sacrifice ~: ~ deals 4 damage to target creature. Activate this ability only any time you could cast a sorcery. */

	if( trigger_condition == TRIGGER_UPKEEP && current_turn == player ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;

		upkeep_trigger_ability_mode(player, card, event, player, can_target(&td) ? RESOLVE_TRIGGER_MANDATORY : 0);
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PLAYER") ){
			lose_life(instance->targets[0].player, 1);
		}

		instance->number_of_targets = 0;
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td1) ){
			damage_creature(instance->targets[0].player, instance->targets[0].card, 4, player, card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_SACRIFICE_ME | GAA_CAN_SORCERY_BE_PLAYED, MANACOST0, 0,
									&td1, "TARGET_CREATURE");
}

int card_spirit_of_resistance(int player, int card, event_t event){
	/* CARD_ID_SPIRIT_OF_RESISTANCE	5126
	Spirit of Resistance	|2|W
	Enchantment
	As long as you control a permanent of each color, prevent all damage that would be dealt to you. */

	if( event == EVENT_PREVENT_DAMAGE ){
		card_instance_t *damage = get_card_instance( affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card && damage->damage_target_card == -1 && damage->damage_target_player == player
		    && !damage_is_to_planeswalker(damage) && damage->info_slot > 0 )
		{
			int i;
			int clr = 0;
			for(i=0; i<active_cards_count[player]; i++){
				if( in_play(player, i) && is_what(player, i, TYPE_PERMANENT) ){
					clr |= get_color(player, i);
				}
				if( num_bits_set(clr) > 4 ){
					break;
				}
			}
			if( num_bits_set(clr) > 4 ){
				int amount = damage->info_slot;
				prevent_damage(affected_card_controller, affected_card, amount);
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_stalking_assassin(int player, int card, event_t event){
	/* CARD_ID_STALKING_ASSASSIN	5129
	Stalking Assassin	|1|U|B
	Creature - Human Assassin 1/1
	|3|U, |T: Tap target creature.
	|3|B, |T: Destroy target tapped creature. */

	if (event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE || event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t* instance = get_card_instance(player, card);

		target_definition_t td_creature;
		default_target_definition(player, card, &td_creature, TYPE_CREATURE);

		target_definition_t td_tapped_creature;
		default_target_definition(player, card, &td_tapped_creature, TYPE_CREATURE);
		td_tapped_creature.required_state = TARGET_STATE_TAPPED;

		int can_tap = !is_tapped(player, card) && !is_sick(player, card);
		int can_tap_creature = can_tap && can_target(&td_creature) && has_mana_for_activated_ability(player, card, MANACOST_XU(3, 1));
		int can_destroy_creature = can_tap && can_target(&td_tapped_creature) && has_mana_for_activated_ability(player, card, MANACOST_XB(3, 1));

		int choice = DIALOG(player, card, event,
							"Tap a creature", can_tap_creature, 1,
							"Destroy a tapped creature", can_destroy_creature, 2);

		if (event == EVENT_CAN_ACTIVATE){
			return choice;
		} else if (event == EVENT_ACTIVATE){
			instance->number_of_targets = 0;
			if (choice == 1){
				if (current_turn == player){
					ai_modifier -= 48;	// Very relucant to activate to tap during own turn
				} else if (current_phase == PHASE_DISCARD){
					ai_modifier += 24;	// If nothing available to destroy by opponent's end phase, more eager to tap
				}
				if (charge_mana_for_activated_ability(player, card, MANACOST_XU(3, 1)) && pick_target(&td_creature, "TARGET_CREATURE")){
					tap_card(player, card);
				}
			} else if (choice == 2){
				if (charge_mana_for_activated_ability(player, card, MANACOST_XB(3, 1)) && pick_target(&td_creature, "TARGET_CREATURE")){
					tap_card(player, card);
				}
			}
		} else {	// EVENT_RESOLVE_ACTIVATION
			if (choice == 1 && valid_target(&td_creature)){
				tap_card(instance->targets[0].player, instance->targets[0].card);
			} else if (choice == 2 && valid_target(&td_tapped_creature)){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
	}

	if (event == EVENT_ATTACK_RATING && affect_me(player, card)){
		ai_defensive_modifier += 48;
	} else if (event == EVENT_BLOCK_RATING && affect_me(player, card)){
		ai_defensive_modifier -= 48;
	}
	return 0;
}

int card_sterling_grove(int player, int card, event_t event){
	/* CARD_ID_STERLING_GROVE	5132
	Sterling Grove	|G|W
	Enchantment
	Other enchantments you control have shroud. (They can't be the targets of spells or abilities.)
	|1, Sacrifice ~: Search your library for an enchantment card and reveal that card. Shuffle your library, then put the card on top of it. */

	if( event == EVENT_ABILITIES && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( ! affect_me(player, card) && affected_card_controller == player &&
			is_what(affected_card_controller, affected_card, TYPE_ENCHANTMENT) )
		{
			event_result |= KEYWORD_SHROUD;
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ENCHANTMENT, "Select an enchantment card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_DECK, 0, AI_MAX_VALUE, &this_test);
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
}

int card_stormscape_apprentice(int player, int card, event_t event){
	/*
	  Stormscape Apprentice |U
	  Creature - Human Wizard 1/1
	  {W}, {T}: Tap target creature.
	  {B}, {T}: Target player loses 1 life.
	*/
	return invasion_apprentices(player, card, event, COLOR_BLACK, COLOR_WHITE);
}

int card_stormscape_master(int player, int card, event_t event){
	/* CARD_ID_STORMSCAPE_MASTER	5133
	Stormscape Master	|2|U|U
	Creature - Human Wizard 2/2
	|W|W, |T: Target creature gains protection from the color of your choice until end of turn.
	|B|B, |T: Target player loses 2 life and you gain 2 life. */

	return invasion_masters(player, card, event, COLOR_BLACK, COLOR_WHITE);
}

int card_sulfur_vent(int player, int card, event_t event){
	/* CARD_ID_SULFUR_VENT	5136
	Sulfur Vent	""
	Land
	~ enters the battlefield tapped.
	|T: Add |B to your mana pool.
	|T, Sacrifice ~: Add |U|R to your mana pool. */

	return sac_land_tapped(player, card, event, COLOR_BLACK, COLOR_RED, COLOR_BLUE);
}

int card_sunscape_apprentice(int player, int card, event_t event){
	/*
	  Sunscape Apprentice |W
	  Creature - Human Wizard 1/1
	  {G}, {T}: Target creature gets +1/+1 until end of turn.
	  {U}, {T}: Put target creature you control on top of its owner's library.
	*/
	return invasion_apprentices(player, card, event, COLOR_BLUE, COLOR_GREEN);
}

int card_sunscape_master(int player, int card, event_t event){
	/* CARD_ID_SUNSCAPE_MASTER	5137
	Sunscape Master	|2|W|W
	Creature - Human Wizard 2/2
	|G|G, |T: Creatures you control get +2/+2 until end of turn.
	|U|U, |T: Return target creature to its owner's hand. */

	return invasion_masters(player, card, event, COLOR_BLUE, COLOR_GREEN);
}

int card_tangle2(int player, int card, event_t event){
	/* CARD_ID_TANGLE	5140
	Tangle	|1|G
	Instant
	Prevent all combat damage that would be dealt this turn.
	Each attacking creature doesn't untap during its controller's next untap step. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (current_turn == player ? count_attackers(player)*5 : -48);
	}


	if( event == EVENT_RESOLVE_SPELL ){
		fog_effect(player, card);
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.state = STATE_ATTACKING;
		new_manipulate_all(player, card, 2, &this_test, ACT_DOES_NOT_UNTAP);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_tectonic_instability(int player, int card, event_t event){
	/* CARD_ID_TECTONIC_INSTABILITY	5141
	Tectonic Instability	|2|R
	Enchantment
	Whenever a land enters the battlefield, tap all lands its controller controls. */

	etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_LAND, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		new_manipulate_all(player, card, trigger_cause_controller, &this_test, ACT_TAP);
	}

	return global_enchantment(player, card, event);
}

int card_teferis_moat(int player, int card, event_t event)
{
	/* CARD_ID_TEFERIS_MOAT	5143
	Teferi's Moat	|3|W|U
	Enchantment
	As ~ enters the battlefield, choose a color.
	Creatures of the chosen color without flying can't attack you. */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = 1<<choose_a_color_and_show_legacy(player, card, 1-player, -1);
	}

	if (event == EVENT_ATTACK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		int clr = get_card_instance(player, card)->info_slot;
		if( affected_card_controller != player && clr &&
			!(get_card_instance(affected_card_controller, affected_card)->regen_status & KEYWORD_FLYING) &&
			(get_color(affected_card_controller, affected_card) & clr) )
		{
			event_result = 1;
		}
	}

	return global_enchantment(player, card, event);
}

static const char* targets_a_land_you_control(int who_chooses, int player, int card, int unused_source_player, int unused_source_card)
{
  int i;
  card_instance_t* instance = get_card_instance(player, card);

  for (i = 0; i < instance->number_of_targets; ++i)
	if (instance->targets[0].player == who_chooses
		&& is_what(instance->targets[0].player, instance->targets[0].card, TYPE_LAND))
	  return NULL;

  return "targets land you control";
}

int card_teferis_response(int player, int card, event_t event)
{
	/* CARD_ID_TEFERIS_RESPONSE	5144
	Teferi's Response	|1|U
	Instant
	Counter target spell or ability an opponent controls that targets a land you control. If a permanent's ability is countered this way, destroy that permanent.
	Draw two cards. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

  card_instance_t* instance = get_card_instance(player, card);

  target_definition_t td_effect;
  counter_activated_target_definition(player, card, &td_effect, 0);
  td_effect.allowed_controller = 1-player;
  td_effect.extra = target_predicate_extra(targets_a_land_you_control);
  td_effect.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

  target_definition_t td_spell;
  counterspell_target_definition(player, card, &td_spell, 0);
  td_spell.allowed_controller = 1-player;
  td_spell.extra = target_predicate_extra(targets_a_land_you_control);
  td_spell.special |= TARGET_SPECIAL_EXTRA_FUNCTION;

  if (event == EVENT_CAN_CAST)
	{
	  if (counterspell(player, card, event, &td_spell, 0))
		{
		  instance->info_slot = 1;
		  return 99;
		}
	  if (can_counter_activated_ability(player, card, event, &td_effect))
		{
		  instance->info_slot = 2;
		  return 99;
		}
	  return 0;
	}
  else if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
	  if (instance->info_slot == 1)
		counterspell(player, card, event, &td_spell, 0);
	  else if (instance->info_slot == 2)
		cast_counter_activated_ability(player, card, 0);
	}
  else if (event == EVENT_RESOLVE_SPELL)
	{
	  if (instance->info_slot == 1)
		{
		  if (counterspell_validate(player, card, &td_spell, 0))
			{
			  if( pre_counterspell(player, card, instance->targets[0].player, instance->targets[0].card) )
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			  draw_cards(player, 2);
			}
		}
	  else if (instance->info_slot == 2)
		{
		  if (resolve_counter_activated_ability(player, card, &td_effect, 0))
			{
			  card_instance_t* ability = get_card_instance(instance->targets[0].player, instance->targets[0].card);
			  if (is_what(-1, ability->original_internal_card_id, TYPE_PERMANENT)
				  && in_play(ability->parent_controller, ability->parent_card))
				kill_card(ability->parent_controller, ability->parent_card, KILL_DESTROY);

			  draw_cards(player, 2);
			}
		}
	  kill_card(player, card, KILL_DESTROY);
	}
  else
	return counterspell(player, card, event, &td_spell, 0);

  return 0;
}

int card_tek(int player, int card, event_t event){
	/*
	Tek |5
	Artifact Creature - Dragon 2/2
	~ gets +0/+2 as long as you control a Plains, has flying as long as you control an Island, gets +2/+0 as long as you control a Swamp,
		has first strike as long as you control a Mountain, and has trample as long as you control a Forest.
	*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS || event == EVENT_ABILITIES) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC)){	// No need to call in_play() since these events are only sent to cards in play
		int pow = 0;
		int tou = 0;
		int key = 0;
		CYCLE_ALL_CARDS(p, c, 	{
									if( p == player && in_play(p, c) ){
										if( has_subtype(p, c, SUBTYPE_PLAINS) ){
											tou = 2;
										}
										if( has_subtype(p, c, SUBTYPE_ISLAND) ){
											key |= KEYWORD_FLYING;
										}
										if( has_subtype(p, c, SUBTYPE_SWAMP) ){
											pow = 2;
										}
										if( has_subtype(p, c, SUBTYPE_MOUNTAIN) ){
											key |= KEYWORD_FIRST_STRIKE;
										}
										if( has_subtype(p, c, SUBTYPE_FOREST) ){
											key |= KEYWORD_TRAMPLE;
										}
									}
								};
		);
		switch( event ){
				case EVENT_POWER:
					event_result += pow;
					break;
				case EVENT_TOUGHNESS:
					event_result += tou;
					break;
				case EVENT_ABILITIES:
					event_result |= key;
					break;
				default:
					break;
		}
	}

	return 0;
}

int card_thicket_elemental(int player, int card, event_t event){
	/* Thicket Elemental	|3|G|G
	 * Creature - Elemental 4/4
	 * Kicker |1|G
	 * When ~ enters the battlefield, if it was kicked, you may reveal cards from the top of your library until you reveal a creature card.
	 * If you do, put that card onto the battlefield and shuffle all other cards revealed this way into your library. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_TEST_INTO_PLAY | RCUYRT_SHUFFLE_REST);
	}

	return kicker(player, card, event, MANACOST_XG(1, 1));
}

int card_thornscape_apprentice(int player, int card, event_t event){
	/*
	  Thornscape Apprentice |G
	  Creature - Human Wizard 1/1
	  {R}, {T}: Target creature gains first strike until end of turn.
	  {W}, {T}: Tap target creature.
	*/

	if( event == EVENT_CHECK_ABILITIES && affected_card_controller == player &&
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_R(1), 0, NULL, NULL) )
	{
		check_abilities_keywords |= KEYWORD_FIRST_STRIKE;
	}

	return invasion_apprentices(player, card, event, COLOR_RED, COLOR_WHITE);
}

int card_thornscape_master(int player, int card, event_t event){
	/* CARD_ID_THORNSCAPE_MASTER	5148
	Thornscape Master	|2|G|G
	Creature - Human Wizard 2/2
	|R|R, |T: ~ deals 2 damage to target creature.
	|W|W, |T: Target creature gains protection from the color of your choice until end of turn. */

	return invasion_masters(player, card, event, COLOR_RED, COLOR_WHITE);
}

int card_thunderscape_apprentice(int player, int card, event_t event){
	/*
	  Thunderscape Apprentice |R
	  Creature - Human Wizard 1/1
	  {B}, {T}: Target player loses 1 life.
	  {G}, {T}: Target creature gets +1/+1 until end of turn.
	*/
	return invasion_apprentices(player, card, event, COLOR_BLACK, COLOR_GREEN);
}

int card_thunderscape_master(int player, int card, event_t event){
	/* CARD_ID_THUNDERSCAPE_MASTER	5149
	Thunderscape Master	|2|R|R
	Creature - Human Wizard 2/2
	|B|B, |T: Target player loses 2 life and you gain 2 life.
	|G|G, |T: Creatures you control get +2/+2 until end of turn. */

	return invasion_masters(player, card, event, COLOR_BLACK, COLOR_GREEN);
}

// tigereye cameo --> plain_mana_producer

int card_tinder_farm(int player, int card, event_t event){
	/* CARD_ID_TINDER_FARM	5152
	Tinder Farm	""
	Land
	~ enters the battlefield tapped.
	|T: Add |G to your mana pool.
	|T, Sacrifice ~: Add |R|W to your mana pool. */

	return sac_land_tapped(player, card, event, COLOR_GREEN, COLOR_RED, COLOR_WHITE);
}

// trench wurm --> Dwarven miner

int card_treva_the_renewer(int player, int card, event_t event){
	/*
	Treva, the Renewer |3|W|U|G
	Legendary Creature - Dragon 6/6
	Flying
	Whenever ~ deals combat damage to a player, you may pay {2}{W}.
	If you do, choose a color, then you gain 1 life for each permanent of that color.
	*/
	check_legend_rule(player, card, event);

	invasion_dragon(player, card, event, MANACOST_XW(2, 1));

	if( event == EVENT_DAMAGE_TRIGGER_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.color = 1<<choose_a_color(player, get_deck_color(player, 1-player));

		int amount = check_battlefield_for_special_card(player, card, ANYBODY, CBFSC_GET_COUNT, &this_test);
		gain_life(player, amount);
	}

	return 0;
}

int card_tribal_flames(int player, int card, event_t event){
	/* Tribal Flames	|1|R	0x20017c7
	 * Sorcery
	 * Domain - ~ deals X damage to any target, where X is the number of basic land types among lands you control. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			damage_target0(player, card, count_domain(player, card));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

// troll horn cameo --> mox sapphire

int card_tsabo_tavoc(int player, int card, event_t event){

	/* Tsabo Tavoc	|5|B|R
	 * Legendary Creature - Horror 7/4
	 * First strike, protection from legendary creatures
	 * |B|B, |T: Destroy target legendary creature. It can't be regenerated. */

	check_legend_rule(player, card, event);

	misc_protection(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) ){
		if( BYTE3(event_result) == IPF_QUERY ||
				(is_what(attacking_card_controller, attacking_card, TYPE_CREATURE) && is_legendary(attacking_card_controller, attacking_card)) )
			event_result |= 1;
	}

	if (!IS_GAA_EVENT(event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_LEGEND;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td)  ){
			card_instance_t* instance = get_card_instance(player, card);
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_B(2), 0,
									&td, "Select target Legendary creature.");
}

int card_tsabos_decree(int player, int card, event_t event){

	/* Tsabo's Decree	|5|B
	 * Instant
	 * Choose a creature type. Target player reveals his or her hand and discards all creature cards of that type. Then destroy all creatures of that type that
	 * player controls. They can't be regenerated. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}


	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.subtype = select_a_subtype(player, card);

			reveal_target_player_hand(instance->targets[0].player);

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			this_definition.effect = EC_ALL_WHICH_MATCH_CRITERIA | EC_DISCARD;

			new_effect_coercion(&this_definition, &this_test);
			new_manipulate_all(player, card, instance->targets[0].player, &this_test, ACT_KILL_BURY);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

static int tsabo_web_exceptions(int csvid){
	if( csvid == CARD_ID_BOTTOMLESS_VAULT ||
		csvid == CARD_ID_DWARVEN_HOLD ||
		csvid == CARD_ID_HOLLOW_TREES ||
		csvid == CARD_ID_ICATIAN_STORE ||
		csvid == CARD_ID_SAND_SILOS ||
		csvid == CARD_ID_CRYSTAL_QUARRY ||
		csvid == CARD_ID_DARKWATER_CATACOMBS ||
		csvid == CARD_ID_MOSSFIRE_VALLEY ||
		csvid == CARD_ID_SHADOWBLOOD_RIDGE ||
		csvid == CARD_ID_SKYCLOUD_EXPANSE ||
		csvid == CARD_ID_SUNGRASS_PRAIRIE ||
		csvid == CARD_ID_SHIMMERING_GROTTO ||
		csvid == CARD_ID_UNKNOWN_SHORES
	  ){
		return 1;
	}
	return 0;
}

int card_tsabos_web(int player, int card, event_t event){
	/* CARD_ID_TSABOS_WEB	5164
	Tsabo's Web	|2
	Artifact
	When ~ enters the battlefield, draw a card.
	Each land with an activated ability that isn't a mana ability doesn't untap during its controller's untap step. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_what(affected_card_controller, affected_card, TYPE_LAND) ){
			card_instance_t *instance= get_card_instance(affected_card_controller, affected_card);
			int affected_land = 0;
			if( (cards_data[instance->internal_card_id].extra_ability & EA_ACT_ABILITY) &&
				! tsabo_web_exceptions(get_id(affected_card_controller, affected_card))
			  ){
				affected_land = 1;
			}
			if( ! affected_land ){
				int special_value = cards_data[instance->internal_card_id].cc[2];
				if( special_value == 4 || special_value == 9 ){ //AKA have a activated ability managed via the Rules Engine card.
					affected_land = 1;
				}
			}
			if( affected_land ){
				does_not_untap(affected_card_controller, affected_card, event);
			}
		}
	}

	return 0;
}

int card_twilights_call(int player, int card, event_t event){
	/* CARD_ID_TWILIGHTS_CALL	5166
	Twilight's Call	|4|B|B
	Sorcery
	You may cast ~ as though it had flash if you pay |2 more to cast it. (You may cast it any time you could cast an instant.)
	Each player returns all creature cards from his or her graveyard to the battlefield. */

	spell_can_be_cast_as_instant_by_paying_2(player, card, event);

	if(event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		APNAP(p, {new_reanimate_all(p, -1, p, &this_test, REANIMATE_DEFAULT);});
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_undermine(int player, int card, event_t event){
	/*
	  Undermine |U|U|B
	  Instant
	  Counter target spell. Its controller loses 3 life.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			lose_life(instance->targets[0].player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 0, NULL);
}

int card_urborg_emissary(int player, int card, event_t event){
	/*
	Urborg Emissary |2|B
	Creature - Human Wizard 3/1
	Kicker {1}{U} (You may pay an additional {1}{U} as you cast this spell.)
	When ~ enters the battlefield, if it was kicked, return target permanent to its owner's hand.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allowed_controller = 1-player;
		if( player == HUMAN || (player == AI || can_target(&td)) ){
			return kicker(player, card, event, MANACOST_XU(1, 1));
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_PERMANENT") ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_urzas_filter(int player, int card, event_t event){
	/* CARD_ID_URZAS_FILTER	5172
	Urza's Filter	|4
	Artifact
	Multicolored spells cost up to |2 less to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color_flag = F3_MULTICOLORED;
		if( new_make_test_in_play(affected_card_controller, affected_card, -1, &this_test) ){
			COST_COLORLESS-=2;
		}
	}

	return 0;
}

int card_urzas_rage(int player, int card, event_t event){
	/* Urza's Rage	|2|R	0x2008a0e
	 * Instant
	 * Kicker |8|R
	 * This spell can't be countered.
	 * ~ deals 3 damage to any target. If this spell was kicked, instead it deals 10 damage to that permanent or player and the damage can't be prevented. */
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
		if( spell_fizzled != 1 ){
			state_untargettable(player, card, 1);
			do_kicker(player, card, MANACOST_XR(8,1));
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		state_untargettable(player, card, 0);
		if( valid_target(&td) ){
			int dmg = 3;
			if( kicked(player, card) ){
				dmg = 10;
				int legacy = create_legacy_effect(player, card, &my_damage_cannot_be_prevented);
				get_card_instance(player, legacy)->targets[0].player = player;
				get_card_instance(player, legacy)->targets[0].card = card;
			}
			damage_target0(player, card, dmg);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_utopia_tree(int player, int card, event_t event){
	/* CARD_ID_UTOPIA_TREE	1200
	Utopia Tree	|1|G
	Creature - Plant 0/2
	|T: Add one mana of any color to your mana pool. */

	return plain_mana_producer(player, card, event);
}

int card_verdeloth_the_ancient(int player, int card, event_t event){
	/* Verdeloth the Ancient	|4|G|G
	 * Legendary Creature - Treefolk 4/7
	 * Kicker |X
	 * Saproling creatures and other Treefolk creatures get +1/+1.
	 * When ~ enters the battlefield, if it was kicked, put X 1/1 |Sgreen Saproling creature tokens onto the battlefield. */

	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		generate_tokens_by_id(player, card, CARD_ID_SAPROLING, get_card_instance(player, card)->info_slot);
	}

	boost_creature_type(player, card, event, SUBTYPE_SAPROLING, 1, 1, 0, BCT_INCLUDE_SELF);

	boost_creature_type(player, card, event, SUBTYPE_TREEFOLK, 1, 1, 0, 0);

	return kicker(player, card, event, MANACOST_X(-1));
}

int card_verduran_emissary(int player, int card, event_t event){
	/* CARD_ID_VERDURAN_EMISSARY	5175
	Verduran Emissary	|2|G
	Creature - Human Wizard 2/3
	Kicker |1|R (You may pay an additional |1|R as you cast this spell.)
	When ~ enters the battlefield, if it was kicked, destroy target artifact. It can't be regenerated. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allowed_controller = 1-player;
		if( player == HUMAN || (player == AI || can_target(&td)) ){
			return kicker(player, card, event, MANACOST_XR(1, 1));
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_ARTIFACT") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_vicious_kavu(int player, int card, event_t event){
	/* CARD_ID_VICIOUS_KAVU	5177
	Vicious Kavu	|1|B|R
	Creature - Kavu 2/2
	Whenever ~ attacks, it gets +2/+0 until end of turn. */

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		pump_until_eot(player, card, player, card, 2, 0);
	}

	return 0;
}

int card_vigorous_charge(int player, int card, event_t event){
	/* CARD_ID_VIGOROUS_CHARGE	5178
	Vigorous Charge	|G
	Instant
	Kicker |W (You may pay an additional |W as you cast this spell.)
	Target creature gains trample until end of turn. Whenever that creature deals combat damage this turn, if ~ was kicked, you gain life equal to that damage.*/

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || event == EVENT_CAN_CHANGE_TARGET || event == EVENT_CHANGE_TARGET){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( pick_target(&td, "TARGET_CREATURE") ){
			if( ! is_token(player, card) ){
				do_kicker(player, card, MANACOST_W(1));
			}
		}
	}
	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			int legacy = pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_TRAMPLE, 0);
			if( kicked(player, card) ){
				card_instance_t* leg = get_card_instance(player, legacy);
				if (leg->targets[4].card == -1){
					leg->targets[4].card = 0;
				}
				leg->targets[4].card |= (player == 0 ? 1 : 2);
			}
		}
		kill_card(player, card, KILL_DESTROY );
	}


	return 0;
}

int card_vile_consumption(int player, int card, event_t event){
	/* CARD_ID_VILE_CONSUMPTION	5179
	Vile Consumption	|1|U|B
	Enchantment
	All creatures have "At the beginning of your upkeep, sacrifice this creature unless you pay 1 life." */

	if( upkeep_trigger(player, card, event) ){
		int count = active_cards_count[current_turn]-1;
		while( count > -1 ){
				if( in_play(current_turn, count) && is_what(current_turn, count, TYPE_CREATURE) ){
					int ai_choice = 0;
					int choice = 1;
					if( can_pay_life(current_turn, 1) ){
						if( life[player] < 7 ){
							ai_choice = 1;
						}
						choice = do_dialog(current_turn, current_turn, count, -1, -1, " Pay 1 life\n Sac this", ai_choice);
					}
					if( choice == 0 ){
						lose_life(current_turn, 1);
					}
					else{
						kill_card(current_turn, count, KILL_SACRIFICE);
					}
				}
				count--;
		}
	}

	return global_enchantment(player, card, event);
}

// Vodalian Hypnotist => 0x2011dcf card_cat_burglar

int card_void(int player, int card, event_t event){
	/* CARD_ID_VOID	5184
	Void	|3|B|R
	Sorcery
	Choose a number. Destroy all artifacts and creatures with converted mana cost equal to that number.
	Then target player reveals his or her hand and discards all nonland cards with converted mana cost equal to the number. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int number = 0;
			int i;
			if( player == AI ){
				int cmc[15];

				for(i=0;i<15; i++){
					cmc[i] = 0;
				}

				i=0;
				for(i=0;i<active_cards_count[1-player]; i++){
					if( in_play(1-player, i) && (is_what(1-player, i, TYPE_CREATURE) || is_what(1-player, i, TYPE_ARTIFACT)) ){
						cmc[get_cmc(1-player, i)]++;
					}
				}

				int most_common_cmc = -1;
				int par = 0;
				i=0;
				for(i=0;i<15; i++){
					if( cmc[i] > 0 && cmc[i] > par ){
						par = cmc[i];
						most_common_cmc = i;
					}
				}
				number = most_common_cmc;
			}

			else{
				number = choose_a_number(player, "Choose a number.", 15);
			}
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE | TYPE_ARTIFACT);
			this_test.cmc = number;

			new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);

			default_test_definition(&this_test, TYPE_LAND);
			this_test.type_flag = DOESNT_MATCH;
			this_test.cmc = number;

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			this_definition.effect = EC_ALL_WHICH_MATCH_CRITERIA | EC_DISCARD;
			new_effect_coercion(&this_definition, &this_test);

		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_wax_wane(int player, int card, event_t event){
	/*
	  Wax |G
	  Instant
	  Target creature gets +2/+2 until end of turn.

	  Wane |W
	  Instant
	  Destroy target enchantment.
	*/

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_MODIFY_COST ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_ENCHANTMENT);

		generic_split_card(player, card, event, CARD_ID_WAX, can_target(&td), 0, CARD_ID_WANE, can_target(&td2), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		pick_target(&td, "TARGET_CREATURE");
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		target_definition_t td2;
		default_target_definition(player, card, &td2, TYPE_ENCHANTMENT);
		pick_target(&td2, "TARGET_ENCHANTMENT");
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_ENCHANTMENT);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) && valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2);
		}
		if( (instance->info_slot & 2) && valid_target(&td2) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_split_card(player, card, event, CARD_ID_WAX, can_target(&td), 8, CARD_ID_WANE, can_target(&td2), 10);
}

int card_wash_out(int player, int card, event_t event){
	/* CARD_ID_WASH_OUT	5188
	Wash Out	|3|U
	Sorcery
	Return all permanents of the color of your choice to their owners' hands. */

	if(event == EVENT_RESOLVE_SPELL ){
		int clr = 1<<choose_a_color(player, get_deck_color(player, 1-player));
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.color = clr;
		new_manipulate_all(player, card, 2, &this_test, ACT_BOUNCE);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_whip_silk(int player, int card, event_t event){
	/* CARD_ID_WHIP_SILK	5191
	Whip Silk	|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature has reach. (It can block creatures with flying.)
	|G: Return ~ to its owner's hand. */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player != -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		if( IS_GAA_EVENT(event) ){
			if( event == EVENT_RESOLVE_ACTIVATION ){
				bounce_permanent(instance->parent_controller, instance->parent_card);
			}
			return generic_activated_ability(player, card, event, 0, MANACOST_G(1), 0, NULL, NULL);
		}
	}

	return generic_aura(player, card, event, player, 0, 0, KEYWORD_REACH, 0, 0, 0, 0);
}

int card_yawgmoths_agenda(int player, int card, event_t event)
{
    /* Yawgmoth's Agenda	|3|B|B
     * Enchantment
     * You can't cast more than one spell each turn.
     * You may play cards from your graveyard.
     * If a card would be put into your graveyard from anywhere, exile it instead. */

	if_a_card_would_be_put_into_graveyard_from_anywhere_exile_it_instead(player, card, event, player, NULL);

	if (event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && get_specific_storm_count(player) > 0
		&& !is_what(affected_card_controller, affected_card, TYPE_LAND) && ! is_humiliated(player, card, AL_STATIC) )
		infinite_casting_cost();

	if ((event == EVENT_CAN_ACTIVATE || event == EVENT_ACTIVATE) && ! is_humiliated(player, card, AL_STATIC)){
		type_t types = TYPE_ANY;
		if (get_specific_storm_count(player) > 0)
			types = TYPE_LAND;

		return can_activate_to_play_cards_from_graveyard(player, card, event, types);
	}

	return global_enchantment(player, card, event);
}

int card_zap(int player, int card, event_t event){
	/* CARD_ID_ZAP	5198
	Zap	|2|R
	Instant
	~ deals 1 damage to any target.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
		damage_target0(player, card, 1);
		draw_cards(player, 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

// Rest of Uncoded cards from invasion set

int card_agonizing_demise(int player, int card, event_t event){
	/* CARD_ID_AGONIZING_DEMISE	4924
	Agonizing Demise	|3|B
	Instant
	Kicker |1|R (You may pay an additional |1|R as you cast this spell.)
	Destroy target non|Sblack creature. It can't be regenerated. If this spell was kicked, ~ deals damage equal to that creature's power to the creature's controller. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( pick_next_target_noload(&td, get_sleighted_color_text(player, card, "Select target non%s creature.", COLOR_BLACK)) ){
			do_kicker(player, card, MANACOST_XR(1,1));
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			int p = instance->targets[0].player;
			int c = instance->targets[0].card;
			if( ! kicked(player, card) ){
				kill_card(p, c, KILL_BURY);
			}
			if( kicked(player, card) ){
				kill_card(p, c, KILL_BURY);
				damage_player(p, get_power(p, c), player, card);
			}
		  }
	  kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_alabaster_leech(int player, int card, event_t event){
	/* CARD_ID_ALABASTER_LEECH	4925
	Alabaster Leech	|W
	Creature - Leech 1/3
	|SWhite spells you cast cost |W more to cast. */

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		int color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		if( get_color(affected_card_controller, affected_card) & color ){
			COST_WHITE++;
		}
	}

	return 0;
}

int card_alloy_golem(int player, int card, event_t event){
	/* CARD_ID_ALLOY_GOLEM	4926
	Alloy Golem	|6
	Artifact Creature - Golem 4/4
	As ~ enters the battlefield, choose a color.
	~ is the chosen color. (It's still an artifact.) */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->targets[1].card = 1<<choose_a_color_and_show_legacy(player, card, player, -1);
	}

	if (event == EVENT_SET_COLOR && ! is_humiliated(player, card, AL_STATIC) ){
		int col = get_card_instance(player, card)->targets[1].card;
		if( col > 0 && affected_card_controller == player && affected_card == card ){
			event_result = col;
		}
	}
	return 0;
}

int card_andradite_leech(int player, int card, event_t event){
	/* CARD_ID_ANDRADITE_LEECH	4929
	Andradite Leech	|2|B
	Creature - Leech 2/2
	|SBlack spells you cast cost |B more to cast.
	|B: ~ gets +1/+1 until end of turn. */

	if(event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		int color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		if( get_color(affected_card_controller, affected_card) & color ){
			COST_BLACK++;
		}
	}

	return card_nantuko_shade(player, card, event);
}

int card_archaeological_dig(int player, int card, event_t event){
	/* CARD_ID_ARCHAEOLOGICAL_DIG	4932
	Archaeological Dig	""
	Land
	|T: Add |C.
	|T, Sacrifice ~: Add one mana of any color. */

	if( event == EVENT_RESOLVE_SPELL ){
		get_card_instance(player, card)->info_slot = COLOR_TEST_COLORLESS;
		play_land_sound_effect_force_color(player, card, COLOR_TEST_ANY_COLORED);
		count_mana();	// So it immediately goes back to ANY_COLORED when played with exactly one mana source
	}

	if (event == EVENT_CHANGE_TYPE){
		int m3 = can_sacrifice_this_as_cost(player, card);
		get_card_instance(player, card)->info_slot = m3 ? COLOR_TEST_ANY : COLOR_TEST_COLORLESS | (is_what(player, card, TYPE_LAND) ? mana_colors_added[player] : 0);
	}

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && CAN_TAP_FOR_MANA(player, card) ){
		 if( can_sacrifice_this_as_cost(player, card) ){
			 declare_mana_available_hex(player, COLOR_TEST_ANY, 1);
		}
		else{
			 declare_mana_available(player, COLOR_COLORLESS, 1);
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return get_card_instance(player, card)->targets[1].player != 66 && mana_producer(player, card, event);
	}

	if(event == EVENT_ACTIVATE ){
		if (get_card_instance(player, card)->targets[1].player == 66){
			return 0;
		}
		int choice = COLOR_COLORLESS;
		if( can_sacrifice_this_as_cost(player, card) ){
			choice = choose_mana_all_one_color(player, COLOR_TEST_ANY, 1, "What kind of mana?", COLOR_TEST_COLORLESS);
		}
		else if( is_what(player, card, TYPE_LAND) && mana_colors_added[player] ){
			choice = choose_a_color_exe(player, "What kind of mana?", 1, 0, COLOR_TEST_COLORLESS | mana_colors_added[player]);
		}
		if( choice == -1 ){
			cancel = 1;
		} else {
			if( ! (color_to_color_test(choice) & (COLOR_TEST_COLORLESS | (is_what(player, card, TYPE_LAND) ? mana_colors_added[player] : 0))) ){
				get_card_instance(player, card)->targets[1].player = 66;
				kill_card(player, card, KILL_SACRIFICE);
				get_card_instance(player, card)->targets[1].player = 0;
				if( cancel == 1 ){
					return 0;
				}
			}
			produce_mana_tapped_impl(player, card, choice, 1, 0, 1);
		}
	}

	return 0;
}

int card_ardent_soldier(int player, int card, event_t event){
	/* CARD_ID_ARDENT_SOLDIER	4933
	Ardent Soldier	|1|W
	Creature - Human Soldier 1/2
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	Vigilance
	If ~ was kicked, it enters the battlefield with a +1/+1 counter on it. */

	kicker(player, card, event, MANACOST_X(2));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 1 : 0);
	return 0;
}

int card_armored_guardian(int player, int card, event_t event){
	/* CARD_ID_ARMORED_GUARDIAN	4934
	Armored Guardian	|3|W|U
	Creature - Cat Soldier 2/5
	|1|W|W: Target creature you control gains protection from the color of your choice until end of turn.
	|1|U|U: ~ gains shroud until end of turn. (It can't be the target of spells or abilities.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_PROTECT = 1,
		CHOICE_SHROUD
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1,2), 0, &td, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_XU(1,2), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int abils1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XW(1,2), 0, &td, NULL);
		int abils2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XU(1,2), 0, NULL, NULL);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Target gains protection", abils1, 15,
							"Gains Shroud", abils2, 10);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_PROTECT ){
			return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(1,2), 0, &td, "TARGET_CREATURE_YOU_CONTROL");
		}

		if( choice == CHOICE_SHROUD ){
			return generic_activated_ability(player, card, event, 0, MANACOST_XU(1,2), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int pp = instance->parent_controller;
		int pc = instance->parent_card;
		if( instance->info_slot == CHOICE_PROTECT ){
			if( valid_target(&td) ){
				pump_ability_until_eot_no_repeat_alt(pp, pc, instance->targets[0].player, instance->targets[0].card,
													select_a_protection(player) | KEYWORD_RECALC_SET_COLOR, 0, 1);
			}
		}
		if( instance->info_slot == CHOICE_SHROUD ){
			pump_ability_until_eot_no_repeat_alt(pp, pc, pp, pc, KEYWORD_SHROUD, 0, 2);
		}
	}

	return 0;
}

static int most_common_color(int player)
{
  int counts[COLOR_WHITE + 1] = {0};
  card_instance_t* inst;
  for (int p = 0; p <= 1; ++p)
    if (player == ANYBODY || player == p)
      for (int c = 0; c < active_cards_count[p]; ++c)
	if ((inst = in_play(p, c)) && is_what(p, c, TYPE_PERMANENT))
	  {
	    color_test_t cols = get_color(p, c);
	    for (color_t i = COLOR_BLACK; i <= COLOR_WHITE; ++i)
	      if (cols & (1 << i))
		++counts[i];
	  }

  int most = 0;
  for (color_t i = COLOR_BLACK; i <= COLOR_WHITE; ++i)
    if (counts[i] > most)
      most = counts[i];

  color_test_t rval = COLOR_TEST_0;
  for (color_t i = COLOR_BLACK; i <= COLOR_WHITE; ++i)
    if (counts[i] >= most)
      rval |= 1 << i;

  return rval;
}

int card_barrins_unmaking(int player, int card, event_t event){
	/* CARD_ID_BARRINS_UNMAKING	4943
	Barrin's Unmaking	|1|U
	Instant
	Return target permanent to its owner's hand if that permanent shares a color with the most common color among all permanents or a color tied for most common. */

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT );

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PERMANENT", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( get_color(instance->targets[0].player, instance->targets[0].card) & most_common_color(ANYBODY) )
				bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_benalish_emissary(int player, int card, event_t event){
	/* CARD_ID_BENALISH_EMISSARY	4944
	Benalish Emissary	|2|W
	Creature - Human Wizard 1/4
	Kicker |1|G (You may pay an additional |1|G as you cast this spell.)
	When ~ enters the battlefield, if it was kicked, destroy target land. */

	kicker(player, card, event, MANACOST_XG(1, 1));
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		if( can_target(&td) && pick_target(&td, "TARGET_LAND") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_benalish_lancer(int player, int card, event_t event){
	/* CARD_ID_BENALISH_LANCER	4946
	Benalish Lancer	|2|W
	Creature - Human Knight 2/2
	Kicker |2|W (You may pay an additional |2|W as you cast this spell.)
	If ~ was kicked, it enters the battlefield with two +1/+1 counters on it and with first strike. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XW(2, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		event_result |= KEYWORD_FIRST_STRIKE;
	}

	return 0;
}

int card_bend_or_break(int player, int card, event_t event){
/* CARD_ID_BEND_OR_BREAK	4948
Bend or Break	|3|R
Sorcery
Each player separates all nontoken lands they control into two piles.
 For each player, one of their piles is chosen by one of their opponents of their choice. Destroy all lands in the chosen piles. Tap all lands in the other piles. */
return 0;
}

int card_blind_seer(int player, int card, event_t event){
	/* CARD_ID_BLIND_SEER	4950
	Blind Seer	|2|U|U
	Legendary Creature - Human Wizard 3/3
	|1|U: Target spell or permanent becomes the color of your choice until end of turn. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);

	target_definition_t td_spell;
	counterspell_target_definition(player, card, &td_spell, TYPE_ANY);

	enum{
		CHOICE_CHANGE_COLOR_OF_PERMANENT = 1,
		CHOICE_CHANGE_COLOR_OF_SPELL
	};

	if( event == EVENT_CAN_ACTIVATE ){
		int result = generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK, MANACOST_XU(1,1), 0, &td_spell, NULL);
		if( result ){
			return result;
		}
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(1,1), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE){
		card_instance_t *instance = get_card_instance(player, card);
		instance->number_of_targets = instance->info_slot = 0;
		if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SPELL_ON_STACK, MANACOST_XU(1,1), 0, &td_spell, NULL) ){
			generic_activated_ability(player, card, event, GAA_SPELL_ON_STACK, MANACOST_XU(1,1), 0, &td, NULL);
			if( spell_fizzled != 1 ){
				instance->info_slot = 3;
			}
			return 0;
		}
		else{
			int abilities[2] =
			{
				0,
				generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XU(1,1), 0, &td, NULL)
			};

			int choice = abilities[1] ? CHOICE_CHANGE_COLOR_OF_SPELL : 0;
			if( choice ){
				choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL,
								"Target permanent", abilities[1], 1);
			}

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}

			if( choice == CHOICE_CHANGE_COLOR_OF_PERMANENT ){
				return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(1,1), 0, &td, "TARGET_PERMANENT");
			}
			if( choice == CHOICE_CHANGE_COLOR_OF_SPELL ){
				return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(1,1), 0, &td_spell, "TARGET_ANY");
			}
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot == CHOICE_CHANGE_COLOR_OF_SPELL || instance->info_slot == 3){
			if( counterspell_validate(player, card, &td_spell, 0) ){
				change_color(player, card,
							instance->targets[0].player, instance->targets[0].card,
							1<<(choose_a_color(player, get_deck_color(player, 1-player))), CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT);
			}
		}
		if( instance->info_slot == CHOICE_CHANGE_COLOR_OF_PERMANENT ){
			if( valid_target(&td) ){
				change_color(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
							1<<(choose_a_color(player, get_deck_color(player, 1-player))), CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT);
			}
		}
	}

	return 0;
}

int card_bog_initiate(int player, int card, event_t event){
	/* CARD_ID_BOG_INITIATE	4953
	Bog Initiate	|1|B
	Creature - Human Wizard 1/1
	|1: Add |B. */

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( has_mana(player, COLOR_ANY, 1) && can_produce_mana(player, card) ){
			declare_mana_available(player, COLOR_BLACK, 1);
		}
	}

	if( event == EVENT_CAN_ACTIVATE && can_use_activated_abilities(player, card) ){
		return has_mana_for_activated_ability(player, card, MANACOST_X(1));
	}

	if( event == EVENT_ACTIVATE ){
		charge_mana_multi(player, MANACOST_X(1));
		if( spell_fizzled != 1 ){
			produce_mana(player, COLOR_BLACK, 1);
			tapped_for_mana_color = -2;
		}
	}

	return 0;
}

int card_callous_giant(int player, int card, event_t event){
	/* CARD_ID_CALLOUS_GIANT	4956
	Callous Giant	|4|R|R
	Creature - Giant 4/4
	If a source would deal 3 or less damage to ~, prevent that damage. */

	if( event == EVENT_PREVENT_DAMAGE && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *damage = get_card_instance(affected_card_controller, affected_card);
		if( damage->internal_card_id == damage_card ){
			if( damage->damage_target_card == card && damage->damage_target_player == player && damage->info_slot < 4 ){
				int amount = damage->info_slot;
				prevent_damage(affected_card_controller, affected_card, amount);
			}
		}
	}
	return 0;
}

int card_capashen_unicorn(int player, int card, event_t event){
	/* CARD_ID_CAPASHEN_UNICORN	4958
	Capashen Unicorn	|1|W
	Creature - Unicorn 1/2
	|1|W, |T, Sacrifice ~: Destroy target artifact or enchantment. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT );

	card_instance_t *instance = get_card_instance( player, card);

	if(event == EVENT_RESOLVE_ACTIVATION){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_SACRIFICE_ME, MANACOST_XW(1, 1), 0, &td, "DISENCHANT");
}

int card_chaotic_strike(int player, int card, event_t event){
	/* CARD_ID_CHAOTIC_STRIKE	4961
	Chaotic Strike	|1|R
	Instant
	Cast this spell only during combat after blockers are declared.
	Flip a coin. If you win the flip, target creature gets +1/+1 until end of turn.
	Draw a card. */

  if (event == EVENT_CAN_CAST)
	return current_phase >= PHASE_AFTER_BLOCKING && current_phase < PHASE_MAIN2;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.preferred_controller = player;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  if (flip_a_coin(player, card))
			{
			  card_instance_t* instance = get_card_instance(player, card);
			  pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 1, 1);
			}
			draw_a_card(player);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_crimson_acolyte(int player, int card, event_t event){
	/* CARD_ID_CRIMSON_ACOLYTE	4968
	Crimson Acolyte	|1|W
	Creature - Human Cleric 1/1
	Protection from |Sred
	|W: Target creature gains protection from |Sred until end of turn. */

	if( !IS_GAA_EVENT(event) )
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.preferred_controller = player;

  if( event == EVENT_RESOLVE_ACTIVATION ){
	  card_instance_t *instance = get_card_instance(player, card);
	  if( valid_target(&td) ){
		  pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0,
								get_sleighted_protection(instance->parent_controller, instance->parent_card, KEYWORD_PROT_RED), 0);
	  }
  }

  return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_CREATURE");
}

int card_crosiss_attendant(int player, int card, event_t event){
	/* CARD_ID_CROSISS_ATTENDANT	4969
	Crosis's Attendant	|5
	Artifact Creature - Golem 3/3
	|1, Sacrifice ~: Add |U|B|R. */

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 24;

		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_TAPPED;
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled == 1 ){
			instance->state &= ~STATE_TAPPED;
		}
		else{
			produce_mana_multi(player, MANACOST_UBR(1, 1, 1));
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_crusading_knight(int player, int card, event_t event){
	/* CARD_ID_CRUSADING_KNIGHT	4971
	Crusading Knight	|2|W|W
	Creature - Human Knight 2/2
	Protection from |Sblack
	~ gets +1/+1 for each |H2Swamp your opponents control. */

	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		event_result += count_subtype(1-player, TYPE_PERMANENT, get_hacked_subtype(player, card, SUBTYPE_SWAMP));
	}
	return 0;
}

/* CARD_ID_CRYSTAL_SPRAY	4973
Crystal Spray	|2|U
Instant
Change the text of target spell or permanent by replacing all instances of one color word with another or one basic land type with another until end of turn.
Draw a card. */

int card_darigaazs_attendant(int player, int card, event_t event){
	/* CARD_ID_DARIGAAZS_ATTENDANT	4974
	Darigaaz's Attendant	|5
	Artifact Creature - Golem 3/3
	|1, Sacrifice ~: Add |B|R|G. */

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 24;

		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_TAPPED;
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled == 1 ){
			instance->state &= ~STATE_TAPPED;
		}
		else{
			produce_mana_multi(player, MANACOST_BRG(1, 1, 1));
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

static int effect_defiling_tears(int player, int card, event_t event){

	if (effect_follows_control_of_attachment(player, card, event))
		return 0;

	if( get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( event == EVENT_SET_COLOR && affect_me(p, c) ){
			event_result = COLOR_TEST_BLACK;
		}

		if (event == EVENT_POWER ){
		  if (affect_me(p, c))
			event_result += 1;
		}

		if( event == EVENT_TOUGHNESS ){
			if (affect_me(p, c))
			event_result -= 1;
		}

		if( event == EVENT_ABILITIES && affect_me(p, c) ){
			event_result |= KEYWORD_TRAMPLE;
			event_result |= KEYWORD_REGENERATION;
		}

		if( IS_GAA_EVENT(event) ){
			if( p == -1 ){
				return 0;
			}
			if( event == EVENT_RESOLVE_ACTIVATION ){
				if( can_regenerate(p, c) ){
					regenerate_target(p, c);
				}
			}
			return granted_generic_activated_ability(player, card, p, c, event, GAA_REGENERATION, MANACOST_B(1), 0, NULL, NULL);
		}
	}

	if( current_phase == PHASE_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}

int card_defiling_tears(int player, int card, event_t event){
	/* CARD_ID_DEFILING_TEARS	4977
	Defiling Tears	|2|B
	Instant
	Until end of turn, target creature becomes |Sblack, gets +1/-1, and gains "|B: Regenerate this creature." */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			create_targetted_legacy_activate(player, card, &effect_defiling_tears, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_divine_presence(int player, int card, event_t event){
	/* CARD_ID_DIVINE_PRESENCE	4982
	Divine Presence	|2|W
	Enchantment
	If a source would deal 4 or more damage to a permanent or player, that source deals 3 damage to that permanent or player instead. */

	card_instance_t* damage = damage_being_dealt(event);
	if( damage && damage->info_slot > 3 && in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		damage->info_slot = 3;
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_DO_OR_DIE	4983
Do or Die	|1|B
Sorcery
Separate all creatures target player controls into two piles. Destroy all creatures in the pile of that player's choice. They can't be regenerated. */

int card_dredge(int player, int card, event_t event){
	/* CARD_ID_DREDGE	4986
	Dredge	|B
	Instant
	Sacrifice a creature or land.
	Draw a card. */

	if( event == EVENT_CAN_CAST ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND | TYPE_CREATURE);
		if( new_can_sacrifice_as_cost(player, card, &this_test) ){
			return basic_spell(player, card, event);
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! controller_sacrifices_a_permanent(player, card, TYPE_CREATURE | TYPE_LAND, 0) ){
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_dromars_attendant(int player, int card, event_t event){
	/* CARD_ID_DROMARS_ATTENDANT	4987
	Dromar's Attendant	|5
	Artifact Creature - Golem 3/3
	|1, Sacrifice ~: Add |W|U|B. */

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 24;

		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_TAPPED;
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled == 1 ){
			instance->state &= ~STATE_TAPPED;
		}
		else{
			produce_mana_multi(player, MANACOST_WUB(1, 1, 1));
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_dueling_grounds(int player, int card, event_t event){
	/* CARD_ID_DUELING_GROUNDS	4989
	Dueling Grounds	|1|G|W
	Enchantment
	No more than one creature can attack each combat.
	No more than one creature can block each combat. */

	if( ! is_humiliated(player, card, AL_STATIC) ){
		//no_more_than_x_creatures_can_attack(player, card, event, player == current_turn ? player : 1-player, 1);
		//no_more_than_x_creatures_can_block(player, card, event, player == 1-current_turn ? player : 1-player, 1);
		no_more_than_x_creatures_can_attack(player, card, event, ANYBODY, 1);
		//no_more_than_x_creatures_can_block(player, card, event, player == 1-current_turn ? player : 1-player, 1);
	}

	return global_enchantment(player, card, event);
}

int card_duskwalker(int player, int card, event_t event){
	/* CARD_ID_DUSKWALKER	4990
	Duskwalker	|B
	Creature - Human Minion 1/1
	Kicker |3|B (You may pay an additional |3|B as you cast this spell.)
	If ~ was kicked, it enters the battlefield with two +1/+1 counters on it and with fear. (It can't be blocked except by artifact creatures and/or black creatures.) */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XB(3, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		special_abilities(player, card, event, SP_KEYWORD_FEAR, player, card);
	}

	return 0;
}

int card_essence_leak(int player, int card, event_t event){
	/* CARD_ID_ESSENCE_LEAK	4993
	Essence Leak	|U
	Enchantment - Aura
	Enchant permanent
	As long as enchanted permanent is |Sred or |Sgreen, it has "At the beginning of your upkeep, sacrifice this permanent unless you pay its mana cost." */

	if( in_play(player, card) && get_card_instance(player, card)->damage_target_player > -1 ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( get_color(p, c) & get_sleighted_color_test(p, c, COLOR_TEST_RED | COLOR_TEST_GREEN) ){
			upkeep_trigger_ability(player, card, event, p);

			if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
				if( in_play(p, c) ){
					int ai_choice = 0;
					int choice = 1;
					if( has_mana(p, COLOR_ANY, get_cmc(p, c)) ){
						choice = do_dialog(p, p, c, -1, -1, " Pay cmc\n Sac this", ai_choice);
					}
					else{
						kill_card(p, c, KILL_SACRIFICE);
					}
					if( choice == 0 ){
						charge_mana_while_resolving(player, card, EVENT_RESOLVE_TRIGGER, p, COLOR_COLORLESS, get_cmc(p, c));
						if( spell_fizzled == 1 )
							kill_card(p, c, KILL_SACRIFICE);
					}
					else{
						kill_card(p, c, KILL_SACRIFICE);
					}
				}
			}
		}
	}

	return aura_pref_controller(player, card, event, 1-player, NULL);
}

int card_exotic_curse(int player, int card, event_t event){
	/* CARD_ID_EXOTIC_CURSE	4994
	Exotic Curse	|2|B
	Enchantment - Aura
	Enchant creature
	Domain - Enchanted creature gets -1/-1 for each basic land type among lands you control. */

  card_instance_t* instance;
  if ((event == EVENT_POWER || event == EVENT_TOUGHNESS)
	  && (instance = in_play(player, card))
	  && affect_me(instance->damage_target_player, instance->damage_target_card))
	event_result -= count_domain(player, card);

  if( ! IS_AURA_EVENT(player, card, event) ){
	  return 0;
  }

  return disabling_aura(player, card, event);
}

int card_explosive_growth(int player, int card, event_t event){
	/* CARD_ID_EXPLOSIVE_GROWTH	4995
	Explosive Growth	|G
	Instant
	Kicker |5 (You may pay an additional |5 as you cast this spell.)
	Target creature gets +2/+2 until end of turn. If this spell was kicked, that creature gets +5/+5 until end of turn instead. */

	if( event == EVENT_CHECK_PUMP ){
		if( has_mana_multi(player, MANACOST_XG(5,1)) ){
			return vanilla_instant_pump(player, card, event, player, player, 5, 5, 0, 0);
		}
		else{
			return vanilla_instant_pump(player, card, event, player, player, 2, 2, 0, 0);
		}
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

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_X(5));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( kicked(player, card) ){
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 5, 5, 0, 0);
			}
			else{
				pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 2, 2, 0, 0);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_faerie_squadron(int player, int card, event_t event){
	/* CARD_ID_FAERIE_SQUADRON	4997
	Faerie Squadron	|U
	Creature - Faerie 1/1
	Kicker |3|U (You may pay an additional |3|U as you cast this spell.)
	If ~ was kicked, it enters the battlefield with two +1/+1 counters on it and with flying. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XU(3, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		event_result |= KEYWORD_FLYING;
	}

	return 0;
}

/* CARD_ID_FIGHT_OR_FLIGHT	4998
Fight or Flight	|3|W
Enchantment
At the beginning of combat on each opponent's turn, separate all creatures that player controls into two piles.
 Only creatures in the pile of their choice can attack this turn. */

int card_firebrand_ranger(int player, int card, event_t event){
	/* CARD_ID_FIREBRAND_RANGER	4999
	Firebrand Ranger	|1|R
	Creature - Human Soldier Ranger 2/1
	|G, |T: You may put a basic land card from your hand onto the battlefield. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a basic land card.");
		test.subtype = SUBTYPE_BASIC;
		test.zone = TARGET_ZONE_HAND;

		if( check_battlefield_for_special_card(player, card, player, 0, &test) ){
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_FIRST_FOUND, &test);
		}
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_G(1), 0, NULL, NULL);
}

int card_goblin_spy(int player, int card, event_t event){
	/* CARD_ID_GOBLIN_SPY	5006
	Goblin Spy	|R
	Creature - Goblin Rogue 1/1
	Play with the top card of your library revealed. */

	reveal_top_card(player, card, event);
	return 0;
}

// |S color is the most common color among all permanents or is tied for most common
static void minus_2_minus_2_creature_as_long_as_color_is_most_common_color(int player, int card, event_t event, color_test_t col){
	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC)  )
	{
		int color = get_sleighted_color_test(player, card, col);
		if( most_common_color(ANYBODY) & color ){
			event_result -= 2;
		}
	}
}

int card_goham_djinn(int player, int card, event_t event){
	/* CARD_ID_GOHAM_DJINN	5007
	Goham Djinn	|5|B
	Creature - Djinn 5/5
	|1|B: Regenerate ~.
	~ gets -2/-2 as long as |Sblack is the most common color among all permanents or is tied for most common. */

	minus_2_minus_2_creature_as_long_as_color_is_most_common_color(player, card, event, COLOR_TEST_BLACK);
	return regeneration(player, card, event, MANACOST_XB(1, 1));
}

int card_halam_djinn(int player, int card, event_t event){
	/* CARD_ID_HALAM_DJINN	5008
	Halam Djinn	|5|R
	Creature - Djinn 6/5
	Haste
	~ gets -2/-2 as long as |Sred is the most common color among all permanents or is tied for most common. */

	minus_2_minus_2_creature_as_long_as_color_is_most_common_color(player, card, event, COLOR_TEST_RED);
	return 0;
}

int card_hate_weaver(int player, int card, event_t event){
	/* CARD_ID_HATE_WEAVER	5011
	Hate Weaver	|1|B
	Creature - Zombie Wizard 2/1
	|2: Target |Sblue or |Sred creature gets +1/+0 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE | COLOR_TEST_RED);
	td.preferred_controller = player;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_X(2), 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		char msg[100];
		snprintf(msg, 100, "%s", get_sleighted_color_text2(player, card, "Select target %s or %s creature.", COLOR_BLUE, COLOR_RED));
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, msg);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 1, 0, 0, 0);
		}
	}

	return 0;
}

int card_hooded_kavu(int player, int card, event_t event){
	/* CARD_ID_HOODED_KAVU	5013
	Hooded Kavu	|2|R
	Creature - Kavu 2/2
	|B: ~ gains fear until end of turn. (It can't be blocked except by artifact creatures and/or black creatures.) */

	return generic_shade(player, card, event, 0, MANACOST_B(1), 0, 0, 0, SP_KEYWORD_FEAR);
}

int card_hypnotic_cloud(int player, int card, event_t event){
	/* CARD_ID_HYPNOTIC_CLOUD	5016
	Hypnotic Cloud	|1|B
	Sorcery
	Kicker |4 (You may pay an additional |4 as you cast this spell.)
	Target player discards a card. If this spell was kicked, that player discards three cards instead. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_X(4));
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int amount = kicked(player, card) ? 3 : 1;
			new_multidiscard(instance->targets[0].player, amount, 0, player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_kavu_aggressor(int player, int card, event_t event){
	/* CARD_ID_KAVU_AGGRESSOR	5021
	Kavu Aggressor	|2|R
	Creature - Kavu 3/2
	Kicker |4 (You may pay an additional |4 as you cast this spell.)
	~ can't block.
	If ~ was kicked, it enters the battlefield with a +1/+1 counter on it. */

	kicker(player, card, event, MANACOST_X(4));
	cannot_block(player, card, event);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 1 : 0);
	return 0;
}

int card_kavu_runner(int player, int card, event_t event){
	/* CARD_ID_KAVU_RUNNER	5026
	Kavu Runner	|3|R
	Creature - Kavu 3/3
	~ has haste as long as no opponent controls a |Swhite or |Sblue creature. */

	if (event == EVENT_ABILITIES && affect_me(player, card) && in_play(player, card) && !(is_humiliated(player, card, AL_STATIC)) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE | COLOR_TEST_BLUE);

		if( ! check_battlefield_for_special_card(player, card, 1-player, 0, &this_test) ){
			haste(player, card, event);
		}
	}
	return 0;
}

int card_kavu_scout(int player, int card, event_t event){
	/* CARD_ID_KAVU_SCOUT	5027
	Kavu Scout	|2|R
	Creature - Kavu Scout 0/2
	Domain - ~ gets +1/+0 for each basic land type among lands you control. */

	if( event == EVENT_POWER && affect_me(player, card) && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		event_result += count_domain(player, card);
	}
	return 0;
}

int card_lightning_dart(int player, int card, event_t event){
	/* CARD_ID_LIGHTNING_DART	5031
	Lightning Dart	|1|R
	Instant
	~ deals 1 damage to target creature. If that creature is |Swhite or |Sblue, ~ deals 4 damage to it instead. */

	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t* instance = get_card_instance(player, card);
		ai_modifier += get_base_value(instance->targets[0].player, instance->targets[0].card);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t* instance = get_card_instance(player, card);
			int wb_pl = instance->targets[0].player;
			int wb_ca = instance->targets[0].card;

			if( is_what(wb_pl, wb_ca, TYPE_CREATURE) && (get_color(wb_pl, wb_ca) & get_sleighted_color_test(wb_pl, wb_ca, COLOR_TEST_WHITE | COLOR_TEST_BLUE)) ){
				damage_target0(player, card, 4);
			}
			else{
				damage_target0(player, card, 1);
			}
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

int card_llanowar_elite(int player, int card, event_t event){
	/* CARD_ID_LLANOWAR_ELITE	5033
	Llanowar Elite	|G
	Creature - Elf 1/1
	Kicker |8 (You may pay an additional |8 as you cast this spell.)
	Trample
	If ~ was kicked, it enters the battlefield with five +1/+1 counters on it. */

	kicker(player, card, event, MANACOST_X(8));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 5 : 0);
	return 0;
}

int card_llanowar_vanguard(int player, int card, event_t event){
	/* CARD_ID_LLANOWAR_VANGUARD	5034
	Llanowar Vanguard	|2|G
	Creature - Dryad 1/1
	|T: ~ gets +0/+4 until end of turn. */

	return generic_shade_tap(player, card, event, MANACOST0, 0, 4);
}

/* CARD_ID_MAGES_CONTEST	5037
Mages' Contest	|1|R|R
Instant
You and target spell's controller bid life. You start the bidding with a bid of 1. In turn order, each player may top the high bid.
 The bidding ends if the high bid stands. The high bidder loses life equal to the high bid. If you win the bidding, counter that spell. */

int card_mana_maze(int player, int card, event_t event){
	/* CARD_ID_MANA_MAZE	5038
	Mana Maze	{1}{U}
	Enchantment
	Players can't cast spells that share a color with the spell most recently cast this turn. */

 if( event == EVENT_MODIFY_COST_GLOBAL ){
  if( in_play(player, card) && !is_humiliated(player, card, AL_STATIC)
    && !is_what(affected_card_controller, affected_card, TYPE_LAND)
    && (get_color(affected_card_controller, affected_card) & get_trap_condition(0, TRAP_LAST_SPELL_COLOR)) ){
   infinite_casting_cost();
  }
  return 0;
 }
 return global_enchantment(player, card, event);
}

int card_manipulate_fate(int player, int card, event_t event){
	/* CARD_ID_MANIPULATE_FATE	5039
	Manipulate Fate	|1|U
	Sorcery
	Search your library for three cards, exile them, then shuffle.
	Draw a card. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		if( IS_AI(player) ){
			if( count_subtype(player, TYPE_LAND, -1) > 4 && count_deck_by_type(player, TYPE_LAND) > 0){
				new_default_test_definition(&test, TYPE_LAND, "Select a card to exile.");
				ai_modifier += 64;
			}
			else{
				 new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
				 ai_modifier += 32;
			}
		}
		else{
			 new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
		}
		test.qty = 3;
	    new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_RFG, 0, AI_MIN_VALUE, &test);

		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_marauding_knight(int player, int card, event_t event){
	/* CARD_ID_MARAUDING_KNIGHT	5040
	Marauding Knight	|2|B|B
	Creature - Phyrexian Zombie Knight 2/2
	Protection from |Swhite
	~ gets +1/+1 for each |H2Plains your opponents control. */

	if( (event== EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		event_result += count_subtype(1-player, TYPE_PERMANENT, get_hacked_subtype(player, card, SUBTYPE_PLAINS));
	}
	return 0;
}

int card_might_weaver(int player, int card, event_t event){
	/* CARD_ID_MIGHT_WEAVER	5045
	Might Weaver	|1|G
	Creature - Human Wizard 2/1
	|2: Target |Sred or |Swhite creature gains trample until end of turn. (It can deal excess combat damage to the player or planeswalker it's attacking.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_RED) | get_sleighted_color_test(player, card, COLOR_TEST_WHITE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *inst = get_card_instance(player, card);
		if( valid_target(&td) ){
			pump_ability_until_eot(inst->parent_controller, inst->parent_card,
									inst->targets[0].player, inst->targets[0].card, 0, 0, KEYWORD_TRAMPLE, 0);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td,
									get_sleighted_color_text2(player, card, "Select target %s or %s creature it gains trample until eot.", COLOR_RED, COLOR_WHITE));
}

int card_mourning(int player, int card, event_t event){
	/* CARD_ID_MOURNING	5047
	Mourning	|1|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets -2/-0.
	|B: Return ~ to its owner's hand. */

	if (event == EVENT_CHECK_PUMP)	// will only be sent to this card if it has flash, e.g. for Feebleness
      return vanilla_instant_pump(player, card, event, ANYBODY, 1-player, -2, 0, 0, 0);

	if( IS_GAA_EVENT(event) ){
		if( event == EVENT_RESOLVE_ACTIVATION ){
			card_instance_t *instance = get_card_instance(player, card);
			bounce_permanent(instance->parent_controller, instance->parent_card);
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL);
	}

	attached_gets_pt(player, card, event, -2, 0);
	return aura_pref_controller(player, card, event, 1-player, NULL);
}

int card_nomadic_elf(int player, int card, event_t event){ // Also code for Llanowar Envoy
	/* CARD_ID_NOMADIC_ELF	5049
	Nomadic Elf	|1|G
	Creature - Elf Nomad 2/2
	|1|G: Add one mana of any color. */

	if( event == EVENT_COUNT_MANA && affect_me(player, card) && can_produce_mana(player, card) ){
		if( has_mana_for_activated_ability(player, card, MANACOST_XG(1,1)) ){
			//not COLOR_TEST_ANY_COLORED so doesn't count green color twice
			declare_mana_available_hex(player, COLOR_TEST_BLACK | COLOR_TEST_BLUE | COLOR_TEST_RED | COLOR_TEST_WHITE, 1*has_mana(player, COLOR_GREEN, 1));
			declare_mana_available(player, COLOR_COLORLESS, -1); // it seems to work fine in most cases( -1 instead of -2 (-2 causes issues ))
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( can_produce_mana(player, card) ){
			return has_mana_for_activated_ability(player, card, MANACOST_XG(1,1));
		}
	}

	if( event == EVENT_ACTIVATE ){
		int choice = choose_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 1, "What kind of mana?", COLOR_TEST_COLORLESS);
		if (choice == -1){
			cancel = 1;
			return 0;
		}
		charge_mana_for_activated_ability(player, card, MANACOST_XG(1,1));
		if (cancel == 1){
			return 0;
		}
		color_t color = choice;
		produce_mana(player, color, 1);
		tapped_for_mana_color = -2;
	}

	return 0;
}

int card_obsidian_acolyte(int player, int card, event_t event){
	/* CARD_ID_OBSIDIAN_ACOLYTE	5050
	Obsidian Acolyte	|1|W
	Creature - Human Cleric 1/1
	Protection from |Sblack
	|W: Target creature gains protection from |Sblack until end of turn. */

	if( !IS_GAA_EVENT(event) )
	return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		  card_instance_t *instance = get_card_instance(player, card);
		  if( valid_target(&td) ){
			  pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0,
									get_sleighted_protection(instance->parent_controller, instance->parent_card, KEYWORD_PROT_BLACK), 0);
		  }
	}

  return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_W(1), 0, &td, "TARGET_CREATURE");
}

int card_orims_touch(int player, int card, event_t event){
	/* CARD_ID_ORIMS_TOUCH	5053
	Orim's Touch	|W
	Instant
	Kicker |1 (You may pay an additional |1 as you cast this spell.)
	Prevent the next 2 damage that would be dealt to any target this turn.
	 If this spell was kicked, prevent the next 4 damage that would be dealt to that permanent or player this turn instead. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
  td.preferred_controller = player;
  td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

  if (event == EVENT_CAN_CAST)
	return !can_target(&td) ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;

  if (event == EVENT_CAST_SPELL && affect_me(player, card)){
	  card_instance_t* instance = get_card_instance(player, card);
	  instance->number_of_targets = 0;
	  do_kicker(player, card, MANACOST_X(1));
	  if( pick_target(&td, "TARGET_ANY") ){
		  if( IS_AI(player) && instance->targets[0].player != player ){
			  ai_modifier -= 96;
		  }
	  }
  }

  if (event == EVENT_RESOLVE_SPELL){
	  if (valid_target(&td)){
		  card_instance_t* instance = get_card_instance(player, card);
		  if( kicked(player, card) ){
			  prevent_the_next_n_damage(player, card, instance->targets[0].player, instance->targets[0].card, 4, 0, 0, 0);
		  }
		  else{
				prevent_the_next_n_damage(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, 0);
		  }
		}

	  kill_card(player, card, KILL_DESTROY);
	}

  return 0;
}

int card_pain_suffering(int player, int card, event_t event){
	/* CARD_ID_PAIN_SUFFERING	5056
	Pain // Suffering	|B|/|3|R
	Sorcery // Sorcery
	Target player discards a card.
	//
	Destroy target land. */

	target_definition_t td_pl;
	default_target_definition(player, card, &td_pl, 0);
	td_pl.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);

	if( event == EVENT_MODIFY_COST ){
		return generic_split_card(player, card, event, CARD_ID_PAIN, can_target(&td_pl), 0, CARD_ID_SUFFERING, can_target(&td), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td_pl, "TARGET_PLAYER", 1, NULL);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( (instance->info_slot & 1) ){
			if( valid_target(&td_pl) ){
				discard(instance->targets[0].player, 0, player);
			}
		}
		if( (instance->info_slot & 2) ){
			if( valid_target(&td) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_split_card(player, card, event, CARD_ID_PAIN, can_target(&td_pl), 10, CARD_ID_SUFFERING, can_target(&td), 5);
}

static void destroy_green_creature_when_blocked(intptr_t player, intptr_t card, int t_player, int t_card)
{
	if( get_color(t_player, t_card) & get_sleighted_color_test(player, card, COLOR_TEST_GREEN) )
		kill_card(t_player, t_card, KILL_BURY);
}

int card_phyrexian_reaper(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_REAPER	5062
	Phyrexian Reaper	|4|B
	Creature - Phyrexian Zombie 3/3
	Whenever ~ becomes blocked by a |Sgreen creature, destroy that creature. It can't be regenerated. */

  card_instance_t* instance = get_card_instance(player, card);

  if (event == EVENT_CHANGE_TYPE && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) && player == current_turn)
	instance->destroys_if_blocked |= DIFB_DESTROYS_ALL;

  if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG))
	{
	  if (player == current_turn && (instance->state & STATE_ATTACKING))
		for_each_creature_blocking_me(player, card, destroy_green_creature_when_blocked, player, card);
	}

  return 0;
}

static void destroy_white_creature_when_blocked(intptr_t player, intptr_t card, int t_player, int t_card)
{
	if( get_color(t_player, t_card) & get_sleighted_color_test(player, card, COLOR_TEST_WHITE) )
		kill_card(t_player, t_card, KILL_BURY);
}

int card_phyrexian_slayer(int player, int card, event_t event){
	/* CARD_ID_PHYREXIAN_SLAYER	5063
	Phyrexian Slayer	|3|B
	Creature - Phyrexian Minion 2/2
	Flying
	Whenever ~ becomes blocked by a |Swhite creature, destroy that creature. It can't be regenerated. */

  card_instance_t* instance = get_card_instance(player, card);

  if (event == EVENT_CHANGE_TYPE && affect_me(player, card) && !is_humiliated(player, card, AL_TRIG) && player == current_turn)
	instance->destroys_if_blocked |= DIFB_DESTROYS_ALL;

  if (event == EVENT_DECLARE_BLOCKERS && !is_humiliated(player, card, AL_TRIG))
	{
	  if (player == current_turn && (instance->state & STATE_ATTACKING))
		for_each_creature_blocking_me(player, card, destroy_white_creature_when_blocked, player, card);
	}

  return 0;
}

int card_pincer_spider(int player, int card, event_t event){
	/* CARD_ID_PINCER_SPIDER	5064
	Pincer Spider	|2|G
	Creature - Spider 2/3
	Kicker |3 (You may pay an additional |3 as you cast this spell.)
	Reach (This creature can block creatures with flying.)
	If ~ was kicked, it enters the battlefield with a +1/+1 counter on it. */

	kicker(player, card, event, MANACOST_X(3));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 1 : 0);
	return 0;
}

int card_pledge_of_loyalty(int player, int card, event_t event){
	/* CARD_ID_PLEDGE_OF_LOYALTY	5067
	Pledge of Loyalty	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature has protection from the colors of permanents you control. This effect doesn't remove ~. */

	if( this_effect_doesnt_remove_this(player, card, event) )
		return 0;

	if( event == EVENT_ABILITIES ){
		card_instance_t* inst = in_play(player, card);

		if( inst && inst->damage_target_card >= 0 && !is_humiliated(player, card, AL_STATIC) ){
			int p_a = inst->damage_target_player, p_c = inst->damage_target_card;

			if( affect_me(p_a, p_c) ){
				int keyword = 0;
				CYCLE_ALL_CARDS(p, c, 	{
											if( p == player && is_what(p, c, TYPE_PERMANENT) && ! is_what(p, c, TYPE_LAND) && in_play(p, c) ){
												int clr = get_color(p, c);
												int i;
												for(i=1; i<6; i++){
													if( clr & (1<<i) ){
														keyword |= (1<<(10+i));
													}
												}
											}
										};
				);
				event_result |= keyword;
			}
		}
	}

	return aura(player, card, event, NULL, NULL);
}

int card_pouncing_kavu(int player, int card, event_t event){
	/* CARD_ID_POUNCING_KAVU	5068
	Pouncing Kavu	|1|R
	Creature - Kavu 1/1
	Kicker |2|R (You may pay an additional |2|R as you cast this spell.)
	First strike
	If ~ was kicked, it enters the battlefield with two +1/+1 counters on it and with haste. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XR(2, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 2);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		special_abilities(player, card, event, SP_KEYWORD_HASTE, player, card);
	}

	return 0;
}

int card_power_armor(int player, int card, event_t event){
	/* CARD_ID_POWER_ARMOR	5069
	Power Armor	|4
	Artifact
	Domain - |3, |T: Target creature gets +1/+1 until end of turn for each basic land type among lands you control. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, count_domain(player, card), count_domain(player, card));
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_UNTAPPED, MANACOST_X(3), 0, &td, "TARGET_CREATURE");
}

int card_prison_barricade(int player, int card, event_t event){
	/* CARD_ID_PRISON_BARRICADE	5070
	Prison Barricade	|1|W
	Creature - Wall 1/3
	Defender (This creature can't attack.)
	Kicker |1|W (You may pay an additional |1|W as you cast this spell.)
	If ~ was kicked, it enters the battlefield with a +1/+1 counter on it and with "~ can attack as though it didn't have defender." */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_XW(1, 1));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 1);
	}

	if( event == EVENT_ABILITIES && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) && kicked(player, card) ){
		add_status(affected_card_controller, affected_card, STATUS_WALL_CAN_ATTACK);
	}

	return 0;
}

/* CARD_ID_PROTECTIVE_SPHERE	5073
Protective Sphere	|2|W
Enchantment
|1, Pay 1 life: Prevent all damage that would be dealt to you this turn by a source of your choice that shares a color with the mana spent on this activation cost.
 (Colorless mana prevents no damage.) */

/* CARD_ID_PSYCHIC_BATTLE	5074
Psychic Battle	|3|U|U
Enchantment
Whenever a player chooses one or more targets, each player reveals the top card of their library. The player who reveals the card with the highest mana value
 may change the target or targets. If two or more cards are tied for highest, the target or targets remain unchanged.
 Changing targets this way doesn't trigger abilities of permanents named ~. */

/* CARD_ID_PULSE_OF_LLANOWAR	5075
Pulse of Llanowar	|3|G
Enchantment
If a basic land you control is tapped for mana, it produces mana of a color of your choice instead of any other type. */

int card_pure_reflection(int player, int card, event_t event){
	/* CARD_ID_PURE_REFLECTION	5076
	Pure Reflection	|2|W
	Enchantment
	Whenever a player casts a creature spell, destroy all Reflections. Then that player creates an X/X |Swhite Reflection creature token,
	 where X is the mana value of that spell. */

	sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_REFLECTION;
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_REFLECTION, &token);
		token.t_player = trigger_cause_controller;
		token.color_forced = COLOR_TEST_WHITE;
		token.pow = token.tou = get_cmc(trigger_cause_controller, trigger_cause);
		generate_token(&token);
	}
	return global_enchantment(player, card, event);
}

int card_quirion_sentinel(int player, int card, event_t event){
	/* CARD_ID_QUIRION_SENTINEL	5078
	Quirion Sentinel	|1|G
	Creature - Elf Druid 2/1
	When ~ enters the battlefield, add one mana of any color. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && !(is_humiliated(player, card, AL_TRIG))){
		do {
			cancel = 0;
			produce_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 1);
		} while (cancel == 1);
	}

	return 0;
}

int card_rage_weaver(int player, int card, event_t event){
	/* CARD_ID_RAGE_WEAVER	5080
	Rage Weaver	|1|R
	Creature - Human Wizard 2/1
	|2: Target |Sblack or |Sgreen creature gains haste until end of turn. (It can attack and |T this turn.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK) | get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *inst = get_card_instance(player, card);
		if( valid_target(&td) ){
			pump_ability_until_eot(inst->parent_controller, inst->parent_card,
									inst->targets[0].player, inst->targets[0].card, 0, 0, 0, SP_KEYWORD_HASTE);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td,
									get_sleighted_color_text2(player, card, "Select target %s or %s creature it gains haste until eot.", COLOR_BLACK, COLOR_GREEN));
}

int card_rainbow_crow(int player, int card, event_t event){
	/* CARD_ID_RAINBOW_CROW	5082
	Rainbow Crow	|3|U
	Creature - Bird 2/2
	Flying
	|1: ~ becomes the color of your choice until end of turn. */

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		int clr = 1<<choose_a_color(player, get_deck_color(player, 1-player));
		change_color(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card, clr,
					CHANGE_COLOR_SET|CHANGE_COLOR_END_AT_EOT|CHANGE_COLOR_NO_SLEIGHT);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(1), 0, NULL, NULL);
}

int card_tangle_angler(int player, int card, event_t event);
int card_rampant_elephant(int player, int card, event_t event){
	/* CARD_ID_RAMPANT_ELEPHANT	5083
	Rampant Elephant	|3|W
	Creature - Elephant 2/2
	|G: Target creature blocks ~ this turn if able. */

	return card_tangle_angler(player, card, event);
}

int card_recover(int player, int card, event_t event){
	/* CARD_ID_RECOVER	5085
	Recover	|2|B
	Sorcery
	Return target creature card from your graveyard to your hand.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 ){
			int iid =  get_grave(player)[validate_target_from_grave_source(player, card, player, 0)];
			ai_modifier += cards_ptr[iid]->ai_base_value;
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			from_grave_to_hand(player, selected, TUTOR_HAND);
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
}

int card_restrain(int player, int card, event_t event){
	/* CARD_ID_RESTRAIN	5087
	Restrain	|2|W
	Instant
	Prevent all combat damage that would be dealt by target attacking creature this turn.
	Draw a card. */

  if (!IS_GS_EVENT(player, card, event))
	return 0;

  target_definition_t td;
  default_target_definition(player, card, &td, TYPE_CREATURE);
  td.required_state = TARGET_STATE_ATTACKING;

  if (event == EVENT_RESOLVE_SPELL)
	{
	  if (valid_target(&td))
		{
		  card_instance_t* inst = get_card_instance(player, card);
		  negate_combat_damage_this_turn(player, card, inst->targets[0].player, inst->targets[0].card, 0);
		  draw_a_card(player);
		}
	  kill_card(player, card, KILL_DESTROY);
	}

  return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ATTACKING_CREATURE", 1, NULL);
}

int card_rewards_of_diversity(int player, int card, event_t event){
	/* CARD_ID_REWARDS_OF_DIVERSITY	5090
	Rewards of Diversity	|2|W
	Enchantment
	Whenever an opponent casts a multicolored spell, you gain 4 life. */

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.color_flag = F3_MULTICOLORED;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_SP_ABILITY )
		gain_life(player, 4);

	return global_enchantment(player, card, event);
}

int card_riptide_crab(int player, int card, event_t event){
	/* CARD_ID_RIPTIDE_CRAB	5092
	Riptide Crab	|1|W|U
	Creature - Crab 1/3
	Vigilance
	When ~ dies, draw a card. */

	vigilance(player, card, event);
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		draw_cards(player, 1);
	}

	return 0;
}

int card_riths_attendant(int player, int card, event_t event){
	/* CARD_ID_RITHS_ATTENDANT	5093
	Rith's Attendant	|5
	Artifact Creature - Golem 3/3
	|1, Sacrifice ~: Add |R|G|W. */

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 24;

		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_TAPPED;
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled == 1 ){
			instance->state &= ~STATE_TAPPED;
		}
		else{
			produce_mana_multi(player, MANACOST_RGW(1, 1, 1));
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_rogue_kavu(int player, int card, event_t event){
	/* CARD_ID_ROGUE_KAVU	5095
	Rogue Kavu	|1|R
	Creature - Kavu 1/1
	Whenever ~ attacks alone, it gets +2/+0 until end of turn. */

	dat_ability(player, card, event, DAT_ATTACKS_ALONE | DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ){
		pump_until_eot_merge_previous(player, card, player, card, 2, 0);
	}
	return 0;
}

int card_rooting_kavu(int player, int card, event_t event){
	/* CARD_ID_ROOTING_KAVU	5096
	Rooting Kavu	|2|G|G
	Creature - Kavu 4/3
	When ~ dies, you may exile it. If you do, shuffle all creature cards from your graveyard into your library. */

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) && !(is_humiliated(player, card, AL_TRIG)) && exile_from_owners_graveyard(player, card) ){
		int count = count_graveyard(player)-1;
		const int *grave = get_grave(player);
		while(count > -1){
			if( cards_data[grave[count]].type & TYPE_CREATURE ){
				from_graveyard_to_deck(player, count, 2);
			}
			count--;
		}
		shuffle(player);
	}

  return 0;
}

int card_ruby_leech(int player, int card, event_t event){
	/* CARD_ID_RUBY_LEECH	5098
	Ruby Leech	|1|R
	Creature - Leech 2/2
	First strike
	|SRed spells you cast cost |R more to cast. */

	if(event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		int color = get_sleighted_color_test(player, card, COLOR_TEST_RED);
		if( get_color(affected_card_controller, affected_card) & color ){
			COST_RED++;
		}
	}

	return 0;
}

int card_ruham_djinn(int player, int card, event_t event){
	/* CARD_ID_RUHAM_DJINN	5099
	Ruham Djinn	|5|W
	Creature - Djinn 5/5
	First strike
	~ gets -2/-2 as long as |Swhite is the most common color among all permanents or is tied for most common. */

	minus_2_minus_2_creature_as_long_as_color_is_most_common_color(player, card, event, COLOR_TEST_WHITE);
	return 0;
}

int card_samite_archer(int player, int card, event_t event){
	/* CARD_ID_SAMITE_ARCHER	5100
	Samite Archer	|1|W|U
	Creature - Human Cleric Archer 1/1
	|T: Prevent the next 1 damage that would be dealt to any target this turn.
	|T: ~ deals 1 damage to any target. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( land_can_be_played & LCBP_DAMAGE_PREVENTION ){
		return card_samite_healer(player, card, event);
	}
	else{
		 return card_prodigal_sorcerer(player, card, event);
	}

	return 0;
}

static int source_damage_prevented_if_black_or_red_damage_source_controller(int player, int card, event_t event){
   card_instance_t* dmg = damage_being_dealt(event);
   card_instance_t *instance = get_card_instance(player, card);
   if( dmg && dmg->damage_source_player == instance->targets[0].player && dmg->damage_source_card == instance->targets[0].card
	   && dmg->damage_target_player == player && dmg->damage_target_card == -1 && ! damage_is_to_planeswalker(dmg))
   {
		int amount = dmg->info_slot;
		if( amount > 0 ){
			dmg->info_slot = 0;
			if( dmg->internal_card_id == damage_card ){
				int clr = dmg->initial_color;
				clr = get_color(dmg->damage_source_player, dmg->damage_source_card);
				if( clr & ((get_sleighted_color_test(player, card, COLOR_TEST_RED) | (get_sleighted_color_test(player, card, COLOR_TEST_BLACK)))) ){
					gain_life(player, amount);
					kill_card(player, card, KILL_EXILE);
				}
			}
		}
   }

   if( event == EVENT_CLEANUP ){
	   kill_card(player, card, KILL_EXILE);
   }
   return 0;
}

//prevent from source and prevent manalink way - AI also plays this
int card_samite_ministration(int player, int card, event_t event){
	/* CARD_ID_SAMITE_MINISTRATION	5101
	Samite Ministration	|1|W
	Instant
	Prevent all damage that would be dealt to you this turn by a source of your choice. Whenever damage from a |Sblack or |Sred source is prevented this way this turn,
	 you gain that much life. */

	 if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ANY);
	td.preferred_controller = 1-player;
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.illegal_abilities = 0;

	target_definition_t td_ai;
	default_target_definition(player, card, &td_ai, 0);
	td_ai.extra = damage_card;

	card_instance_t* instance = get_card_instance(player, card);
	if( event == EVENT_CAN_CAST ){
			int result = counterspell(player, card, event, NULL, 0);
			if( result ){
				return result;
			}
			int pre_shield = generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
			return !pre_shield ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;
	}

	if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
			instance->info_slot = 0;
			if( counterspell(player, card, EVENT_CAN_CAST, NULL, 0) ){
				counterspell(player, card, event, NULL, 0);
				SET_BYTE0(instance->info_slot) = 1;
			}
			else{
				  generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select a source, prevent all damage it will deal this turn.", 1, NULL);
			}
	}

	if (event == EVENT_RESOLVE_SPELL)
	{
		int t_player = -1;
		int t_card = -1;
		if( instance->info_slot == 1 ){
			if( counterspell_validate(player, card, NULL, 0) ){
				t_player = instance->targets[0].player;
				t_card = instance->targets[0].card;
			}
		}
		else{
			if( valid_target(&td) ){
				t_player = instance->targets[0].player;
				t_card = instance->targets[0].card;
			}
		}
		if( t_player != -1 ){
			if(instance->info_slot == 1){
			   int leg = create_legacy_effect(player, card, &source_damage_prevented_if_black_or_red_damage_source_controller);
			   card_instance_t* legacy = get_card_instance(player, leg);
			   legacy->targets[0].player = t_player;
			   legacy->targets[0].card = t_card;
			}
			else
			create_targetted_legacy_effect(player, card, &source_damage_prevented_if_black_or_red_damage_source_controller, t_player, t_card);
		}

	  kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_sapphire_leech(int player, int card, event_t event){
	/* CARD_ID_SAPPHIRE_LEECH	5102
	Sapphire Leech	|1|U
	Creature - Leech 2/2
	Flying
	|SBlue spells you cast cost |U more to cast. */

	if(event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		int color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE);
		if( get_color(affected_card_controller, affected_card) & color ){
			COST_BLUE++;
		}
	}

	return 0;
}

int card_savage_offensive(int player, int card, event_t event){
	/* CARD_ID_SAVAGE_OFFENSIVE	5105
	Savage Offensive	|1|R
	Sorcery
	Kicker |G (You may pay an additional |G as you cast this spell.)
	Creatures you control gain first strike until end of turn. If this spell was kicked, they get +1/+1 until end of turn. */

	if (!IS_CASTING(player, card, event)){
		return 0;
	}

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_G(1));
	}

	if( event == EVENT_RESOLVE_SPELL){
		if( kicked(player, card) ){
			pump_creatures_until_eot(player, card, player, 2, 1, 1, KEYWORD_FIRST_STRIKE, 0, NULL);
		}
		else{
			pump_creatures_until_eot(player, card, player, 1, 0, 0, KEYWORD_FIRST_STRIKE, 0, NULL);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_scarred_puma(int player, int card, event_t event){
	/* CARD_ID_SCARRED_PUMA	5106
	Scarred Puma	|R
	Creature - Cat 2/1
	~ can't attack unless a |Sblack or |Sgreen creature also attacks. */

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_abilities = 0;
		td.required_state = TARGET_STATE_ATTACKING;
		td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK | COLOR_TEST_GREEN);

		if (!can_target(&td))
			event_result = 1;
	}
	return 0;
}

int card_scavenged_weaponry(int player, int card, event_t event){
	/* CARD_ID_SCAVENGED_WEAPONRY	5107
	Scavenged Weaponry	|2|B
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, draw a card.
	Enchanted creature gets +1/+1. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	attached_gets_pt(player, card, event, 1, 1);
	return aura_pref_controller(player, card, event, player, NULL);
}

int card_scorching_lava(int player, int card, event_t event){
	/* CARD_ID_SCORCHING_LAVA	5108
	Scorching Lava	|1|R
	Instant
	Kicker |R (You may pay an additional |R as you cast this spell.)
	~ deals 2 damage to any target. If this spell was kicked, that creature can't be regenerated this turn and if it would die this turn, exile it instead. */

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
		if( spell_fizzled != 1 ){
			do_kicker(player, card, MANACOST_R(1));
		}
	}

	if( event == EVENT_RESOLVE_SPELL){
		if( valid_target(&td) ){
			if( kicked(player, card) ){
				card_instance_t *instance = get_card_instance(player, card);
				if( instance->targets[0].card != -1 && is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) ){
					cannot_regenerate_until_eot(player, card, instance->targets[0].player, instance->targets[0].card);
					exile_if_would_be_put_into_graveyard(player, card, instance->targets[0].player, instance->targets[0].card, 1);
				}
			}
			damage_target0(player, card, 2);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return 0;
}

int card_scouting_trek(int player, int card, event_t event){
	/* CARD_ID_SCOUTING_TREK	5109
	Scouting Trek	|1|G
	Sorcery
	Search your library for any number of basic land cards, reveal those cards, then shuffle and put them on top. */

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
		this_test.subtype = SUBTYPE_BASIC;
		this_test.no_shuffle = 1;

		int tutored[count_deck(player)];
		int t_index = 0;

		while( 1 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_VALUE, -1, &this_test);
				if( selected != -1 ){
					tutored[t_index] = deck_ptr[player][selected];
					remove_card_from_deck(player, selected);
					t_index++;
				}
				else{
					break;
				}
		}
		shuffle(player);
		if( t_index ){
			int i;
			for(i=0; i<=t_index; i++){
				raw_put_iid_on_top_of_deck(player, tutored[i]);
			}
			if( t_index > 1 ){
				rearrange_top_x(player, player, t_index);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_searing_rays(int player, int card, event_t event){
	/* CARD_ID_SEARING_RAYS	5110
	Searing Rays	|2|R
	Sorcery
	Choose a color. ~ deals damage to each player equal to the number of creatures of that color that player controls. */

	if( event == EVENT_RESOLVE_SPELL ){
		int clr = 1<<choose_a_color(player, get_deck_color(player, 1-player));
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = clr;

		APNAP(p,
				{
					int amount = check_battlefield_for_special_card(player, card, p, CBFSC_GET_COUNT, &this_test);
					if( amount ){
						damage_player(p, amount, player, card);
					}
				}
		);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_seers_vision(int player, int card, event_t event){
	/* CARD_ID_SEERS_VISION	5112
	Seer's Vision	|2|U|B
	Enchantment
	Your opponents play with their hands revealed.
	Sacrifice ~: Look at target player's hand and choose a card from it. That player discards that card. Activate only as a sorcery. */

	if (event == EVENT_STATIC_EFFECTS && ! is_humiliated(player, card, AL_STATIC) )
		player_bits[1-player] |= PB_HAND_REVEALED;

	if( ! IS_GAA_EVENT(event) ){
		return global_enchantment(player, card, event);
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_ANY);

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			new_effect_coercion(&this_definition, &this_test);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_SORCERY_BE_PLAYED|GAA_SACRIFICE_ME|GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_PLAYER");
}

int card_serpentine_kavu(int player, int card, event_t event){
	/* CARD_ID_SERPENTINE_KAVU	5113
	Serpentine Kavu	|4|G
	Creature - Kavu 4/4
	|R: ~ gains haste until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_R(1), 0, 0, 0, SP_KEYWORD_HASTE);
}

int card_shivan_emissary(int player, int card, event_t event){
	/* CARD_ID_SHIVAN_EMISSARY	5114
	Shivan Emissary	|2|R
	Creature - Human Wizard 1/1
	Kicker |1|B (You may pay an additional |1|B as you cast this spell.)
	When ~ enters the battlefield, if it was kicked, destroy target non|Sblack creature. It can't be regenerated. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		td.preferred_controller = 1-player;
		if( player == HUMAN || (player == AI || can_target(&td)) ){
			return kicker(player, card, event, MANACOST_XB(1, 1));
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.illegal_color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
		td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) ){
			char msg[100];
			scnprintf(msg, 100, "%s", get_sleighted_color_text(player, card, "Select target non-%s creature.", COLOR_BLACK));
			if( new_pick_target(&td, msg, 0, 1 | GS_LITERAL_PROMPT) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

int card_shoreline_raider(int player, int card, event_t event){
	/* CARD_ID_SHORELINE_RAIDER	5116
	Shoreline Raider	|2|U
	Creature - Merfolk 2/2
	Protection from Kavu */

	protection_from_subtype(player, card, event, SUBTYPE_KAVU);
	return 0;
}

int card_skittish_kavu(int player, int card, event_t event){
	/* CARD_ID_SKITTISH_KAVU	5117
	Skittish Kavu	|1|R
	Creature - Kavu 1/1
	~ gets +1/+1 as long as no opponent controls a |Swhite or |Sblue creature. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE | COLOR_TEST_BLUE);
		if( ! check_battlefield_for_special_card(player, card, 1-player, 0, &this_test) ){
			event_result++;
		}
	}
	return 0;
}

int card_sky_weaver(int player, int card, event_t event){
	/* CARD_ID_SKY_WEAVER	5119
	Sky Weaver	|1|U
	Creature - Metathran Wizard 2/1
	|2: Target |Swhite or |Sblack creature gains flying until end of turn. (It can't be blocked except by creatures with flying or reach.) */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE) | get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *inst = get_card_instance(player, card);
		if( valid_target(&td) ){
			pump_ability_until_eot(inst->parent_controller, inst->parent_card,
									inst->targets[0].player, inst->targets[0].card, 0, 0, KEYWORD_FLYING, 0);
		}
	}
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td,
									get_sleighted_color_text2(player, card, "Select target %s or %s creature it gains haste until eot.", COLOR_WHITE, COLOR_BLACK));
}

static int target_land_becomes_swamp_until_eot_effect(int player, int card, event_t event){
	if (event == EVENT_CHANGE_TYPE){
		card_instance_t* instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if (affect_me(p, c)){
			event_result = land_into_new_basic_land_type(event_result, get_hacked_subtype(player, card, SUBTYPE_SWAMP));
		}
	}
	if( event == EVENT_CLEANUP ){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->targets[0].player >= 0){
			kill_card(player, card, KILL_EXILE);
		}
	}

	return 0;
}
int card_slimy_kavu(int player, int card, event_t event){
	/* CARD_ID_SLIMY_KAVU	5120
	Slimy Kavu	|2|R
	Creature - Kavu 2/2
	|T: Target land becomes |Ha Swamp until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( IS_AI(player) && player == AI ){
		td.required_subtype = get_hacked_subtype(player, card, SUBTYPE_SWAMP);
		td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	}

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			int legacy = create_targetted_legacy_effect(instance->parent_controller, instance->parent_card, &target_land_becomes_swamp_until_eot_effect,
														instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[0].player = instance->parent_controller;
			leg->targets[0].card = instance->parent_card;
			leg->number_of_targets = 1;
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED | GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
									 get_hacked_land_text(player, card, "Target land becomes %a .", SUBTYPE_SWAMP));
}

static int effect_sacrifice_when_lose_control_then_gain_life_equal_toughness(int player, int card, event_t event)
{
  card_instance_t* instance;
  if (event == EVENT_CARDCONTROLLED
	  && (instance = get_card_instance(player, card))
	  && affect_me(instance->damage_target_player, instance->damage_target_card))
	{
	  if( ! check_special_flags2(instance->damage_target_player, instance->damage_target_card, SF2_CANNOT_BE_SACRIFICED) ){
		  kill_card(instance->damage_target_player, instance->damage_target_card, KILL_SACRIFICE);
		  gain_life(player, get_toughness(instance->damage_target_player, instance->damage_target_card));
	  }
	  kill_card(player, card, KILL_EXILE);
	}

  return 0;
}
int card_spinal_embrace(int player, int card, event_t event){
	/* CARD_ID_SPINAL_EMBRACE	5124
	Spinal Embrace	|3|U|U|B
	Instant
	Cast this spell only during combat.
	Untap target creature you don't control and gain control of it. It gains haste until end of turn. At the beginning of the next end step, sacrifice it.
	 If you do, you gain life equal to its toughness. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( instance->targets[0].player != player ){
				untap_card(instance->targets[0].player, instance->targets[0].card);
				alternate_legacy_text(1, player, gain_control_until_eot_haste(player, card, instance->targets[0].player, instance->targets[0].card));
				alternate_legacy_text(2, player, create_targetted_legacy_effect(player, card, &effect_sacrifice_when_lose_control_then_gain_life_equal_toughness,
																				  instance->targets[0].player, instance->targets[0].card));
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you don't control to untap & gain control.", 1, NULL);
}

int card_spirit_weaver(int player, int card, event_t event){
	/* CARD_ID_SPIRIT_WEAVER	5125
	Spirit Weaver	|1|W
	Creature - Human Wizard 2/1
	|2: Target |Sgreen or |Sblue creature gets +0/+1 until end of turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN | COLOR_TEST_BLUE);
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			pump_ability_until_eot(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card, 0, 1, 0, 0);
		}
	}

	char msg[100];
	snprintf(msg, 100, "%s", get_sleighted_color_text2(player, card, "Select target %s or %s creature.", COLOR_GREEN, COLOR_BLUE));
	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, msg);
}

int card_spreading_plague(int player, int card, event_t event){
	/* CARD_ID_SPREADING_PLAGUE	5128
	Spreading Plague	|4|B
	Enchantment
	Whenever a creature enters the battlefield, destroy all other creatures that share a color with it. They can't be regenerated. */

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && player == reason_for_trigger_controller
		&& get_color(trigger_cause_controller, trigger_cause) )
	{
		etb_ability_global(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		state_untargettable(trigger_cause_controller, trigger_cause, 1);
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		int trig_c = get_color(trigger_cause_controller, trigger_cause);
		test.color = trig_c;
		new_manipulate_all(player, card, ANYBODY, &test, ACT_KILL_BURY);
		state_untargettable(trigger_cause_controller, trigger_cause, 0);
	}
	return global_enchantment(player, card, event);
}

int card_stand_deliver(int player, int card, event_t event){
	/* CARD_ID_STAND_DELIVER	5130
	Stand // Deliver	|W|/|2|U
	Instant // Instant
	Prevent the next 2 damage that would be dealt to target creature this turn.
	//
	Return target permanent to its owner's hand. */

	target_definition_t td_cr;
	default_target_definition(player, card, &td_cr, TYPE_CREATURE);

	target_definition_t td_per;
	default_target_definition(player, card, &td_per, TYPE_PERMANENT);

	if( event == EVENT_MODIFY_COST ){
		int pre_dam = !can_target(&td_cr) ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;
		return generic_split_card(player, card, event, CARD_ID_STAND, pre_dam, 0, CARD_ID_DELIVER, can_target(&td_per), 0);
	}

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td_cr,
							"Select target creature to prevent next 2 damage to it.", 1, NULL);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td_per, "TARGET_PERMANENT", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( (instance->info_slot & 1) ){
			if( valid_target(&td_cr) ){
				prevent_the_next_n_damage(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, 0);
			}
		}
		if( (instance->info_slot & 2) ){
			if( valid_target(&td_per) ){
				bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	int pre_dam = !can_target(&td_cr) ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;
	return generic_split_card(player, card, event, CARD_ID_STAND, pre_dam, 10, CARD_ID_DELIVER, can_target(&td_per), 5);
}

/* CARD_ID_STAND_OR_FALL	5131
Stand or Fall	|3|R
Enchantment
At the beginning of combat on your turn, for each defending player, separate all creatures that player controls into two piles and that player chooses one.
 Only creatures in the chosen piles can block this turn. */

int card_strength_of_unity(int player, int card, event_t event){
	/* CARD_ID_STRENGTH_OF_UNITY	5134
	Strength of Unity	|3|W
	Enchantment - Aura
	Enchant creature
	Domain - Enchanted creature gets +1/+1 for each basic land type among lands you control. */

	card_instance_t* instance;
	if ((event == EVENT_POWER || event == EVENT_TOUGHNESS)
	  && (instance = in_play(player, card))
	  && affect_me(instance->damage_target_player, instance->damage_target_card))
	event_result += count_domain(player, card);

	return aura_pref_controller(player, card, event, player, NULL);
}

int card_sulam_djinn(int player, int card, event_t event){
	/* CARD_ID_SULAM_DJINN	5135
	Sulam Djinn	|5|G
	Creature - Djinn 6/6
	Trample
	~ gets -2/-2 as long as |Sgreen is the most common color among all permanents or is tied for most common. */

	minus_2_minus_2_creature_as_long_as_color_is_most_common_color(player, card, event, COLOR_TEST_GREEN);
	return 0;
}

int card_sway_of_llusion(int player, int card, event_t event){
	/* CARD_ID_SWAY_OF_ILLUSION	5138
	Sway of Illusion	|1|U
	Instant
	Any number of target creatures become the color of your choice until end of turn.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allow_cancel = 2; //"Done" button.

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int trgs = instance->number_of_targets = 0;
		while( trgs < 10 && can_target(&td) ){
				if( new_pick_target(&td, "TARGET_CREATURE", trgs, 0) ){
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
		if( trgs == 0 ){
			int choice = 1;
			if( player == HUMAN ){
				choice = do_dialog(player, player, card, -1, -1, " Continue\n Abort casting", 0);
			}
			if( choice == 0 ){
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int col = 1<<(choose_a_color(player, get_deck_color(player, 1-player)));
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				change_color(player, card, instance->targets[i].player, instance->targets[i].card, col, 2 | 4);
			}
		}
		draw_a_card(player);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_tainted_well(int player, int card, event_t event){
	/* CARD_ID_TAINTED_WELL	5139
	Tainted Well	|2|B
	Enchantment - Aura
	Enchant land
	When ~ enters the battlefield, draw a card.
	Enchanted land is |Ha Swamp. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	return card_evil_presence(player, card, event);
}

int card_temporal_distortion(int player, int card, event_t event){
	/* CARD_ID_TEMPORAL_DISTORTION	5146
	Temporal Distortion	|3|U|U
	Enchantment
	Whenever a creature or land becomes tapped, put an hourglass counter on it.
	Each permanent with an hourglass counter on it doesn't untap during its controller's untap step.
	At the beginning of each player's upkeep, remove all hourglass counters from permanents that player controls. */

	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		if( event == EVENT_TAP_CARD && (is_what(affected_card_controller, affected_card, TYPE_LAND) || is_what(affected_card_controller, affected_card, TYPE_CREATURE)) ){
			add_counters(player, card, affected_card_controller, affected_card, COUNTER_HOURGLASS, 1);
		}
	}

	if( current_phase == PHASE_UNTAP && event == EVENT_UNTAP && ! is_humiliated(player, card, AL_STATIC) ){
	  if( is_what(affected_card_controller, affected_card, TYPE_PERMANENT)
		  && count_counters(affected_card_controller, affected_card, COUNTER_HOURGLASS) > 0
		  && in_play(player, card) )
		  {
			does_not_untap(affected_card_controller, affected_card, event);
		  }
	}

	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int p = current_turn, i;
		for (i = 0; i < active_cards_count[p]; i++){
			if( is_what(p, i, TYPE_PERMANENT) && in_play(p, i) && count_counters(p, i, COUNTER_HOURGLASS) > 0 ){
				remove_all_counters(player, card, p, i, COUNTER_HOURGLASS);
			  }
		}
	}

	return global_enchantment(player, card, event);
}

int card_tidal_visionary(int player, int card, event_t event){
	/* CARD_ID_TIDAL_VISIONARY	5150
	Tidal Visionary	|U
	Creature - Merfolk Wizard 1/1
	|T: Target creature becomes the color of your choice until end of turn. */

	if (!IS_GAA_EVENT(event)  ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t *instance = get_card_instance(player, card);
		change_color(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card,
					1<<(choose_a_color(player, get_deck_color(player, 1-player))), 2 | 4);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET|GAA_LITERAL_PROMPT, MANACOST0, 0, &td,
									"Select target creature it becomes the color of your choice until end of turn.");
}

int card_tolarian_emissary(int player, int card, event_t event){
	/* CARD_ID_TOLARIAN_EMISSARY	5153
	Tolarian Emissary	|2|U
	Creature - Human Wizard 1/2
	Kicker |1|W (You may pay an additional |1|W as you cast this spell.)
	Flying
	When ~ enters the battlefield, if it was kicked, destroy target enchantment. */

	kicker(player, card, event, MANACOST_XW(1, 1));
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ENCHANTMENT);
		td.allow_cancel = 0;
		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && pick_target(&td, "TARGET_ENCHANTMENT") ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		instance->number_of_targets = 0;
	}
	return 0;
}

int card_treefolk_healer(int player, int card, event_t event){
	/* CARD_ID_TREEFOLK_HEALER	5156
	Treefolk Healer	|4|G
	Creature - Treefolk Cleric 2/3
	|2|W, |T: Prevent the next 2 damage that would be dealt to any target this turn. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td_prev;
    default_target_definition(player, card, &td_prev, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td_prev.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if (event == EVENT_CAN_ACTIVATE) //prevent damage shield & Manalink timing but targets creature not damage card.
	return !generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_W(2), 0,
									  &td_prev, NULL) ? 0 : (land_can_be_played & LCBP_DAMAGE_PREVENTION) ? 99 : 1;

    if (event == EVENT_ACTIVATE){
		card_instance_t* instance = get_card_instance(player, card);
	    instance->number_of_targets = 0;
	    if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_W(2), 0, &td_prev,
		                               "Select any target to prevent up to 2 damage.") && player == AI && instance->targets[0].player != player)
		{
		    ai_modifier -= 96;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td_prev) ){
		    card_instance_t* instance = get_card_instance(player, card);
		    prevent_the_next_n_damage(player, card, instance->targets[0].player, instance->targets[0].card, 2, 0, 0, 0);
		}
	}

	return 0;
}

int card_trevas_attendant(int player, int card, event_t event){
	/* CARD_ID_TREVAS_ATTENDANT	5158
	Treva's Attendant	|5
	Artifact Creature - Golem 3/3
	|1, Sacrifice ~: Add |G|W|U. */

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME, MANACOST_X(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		ai_modifier -= 24;

		card_instance_t* instance = get_card_instance(player, card);
		instance->state |= STATE_TAPPED;
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled == 1 ){
			instance->state &= ~STATE_TAPPED;
		}
		else{
			produce_mana_multi(player, MANACOST_GWU(1, 1, 1));
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return 0;
}

int card_tsabos_assassin(int player, int card, event_t event){
	/* CARD_ID_TSABOS_ASSASSIN	5162
	Tsabo's Assassin	|2|B|B
	Creature - Phyrexian Zombie Assassin 1/1
	|T: Destroy target creature if it shares a color with the most common color among all permanents or a color tied for most common.
	 A creature destroyed this way can't be regenerated. */

	if (!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) ){
		card_instance_t* instance = get_card_instance(player, card);
		if( get_color(instance->targets[0].player, instance->targets[0].card) & most_common_color(ANYBODY) )
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

int card_turf_wound(int player, int card, event_t event){
	/* CARD_ID_TURF_WOUND	5165
	Turf Wound	{2}{R}
	Instant
	Target player can't play lands this turn.
	Draw a card. */

 target_definition_t td;
 default_target_definition(player, card, &td, 0);
 td.zone = TARGET_ZONE_PLAYERS;
 if( event == EVENT_RESOLVE_SPELL ){
  if( valid_target(&td) ){
   int legacy = create_legacy_effect(player, card, turf_wound_effect);
   get_card_instance(player, legacy)->targets[1].player = get_card_instance(player, card)->targets[0].player;
   draw_cards(player, 1);
  }
  kill_card(player, card, KILL_DESTROY);
 }
 return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_urborg_phantom(int player, int card, event_t event){
	/* CARD_ID_URBORG_PHANTOM	5169
	Urborg Phantom	|2|B
	Creature - Spirit Minion 3/1
	~ can't block.
	|U: Prevent all combat damage that would be dealt to and dealt by ~ this turn. */

	cannot_block(player, card, event);

	if( event == EVENT_CHECK_ABILITIES && affect_me(player, card) && card_urborg_phantom(player, card, EVENT_CAN_ACTIVATE) ){
		if( current_turn == 1-player ){
			check_abilities_power -= get_power(player, card);
			check_abilities_toughness += 16383;
		}
		else{
			 check_abilities_toughness += 16383;
		}
	}

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_U(1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		if( (current_turn == player && is_unblocked(player, card)) ||
			(current_turn == 1-player && get_card_instance(player, card)->blocking == 255) )
		{
			ai_modifier -= 25;
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_U(1), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		maze_of_ith_effect(instance->parent_controller, instance->parent_card, instance->parent_controller, instance->parent_card);
	}

	return 0;
}

int card_urborg_skeleton(int player, int card, event_t event){
	/* CARD_ID_URBORG_SKELETON	5171
	Urborg Skeleton	|B
	Creature - Skeleton 0/1
	Kicker |3 (You may pay an additional |3 as you cast this spell.)
	|B: Regenerate ~.
	If ~ was kicked, it enters the battlefield with a +1/+1 counter on it. */

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		do_kicker(player, card, MANACOST_X(3));
	}

	if( kicked(player, card) ){
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 1);
	}

	return card_drudge_skeletons(player, card, event);
}

int card_viashino_grappler(int player, int card, event_t event){
	/* CARD_ID_VIASHINO_GRAPPLER	5176
	Viashino Grappler	|2|R
	Creature - Viashino 3/1
	|G: ~ gains trample until end of turn. */

	return generic_shade(player, card, event, 0, MANACOST_G(1), 0, 0, KEYWORD_TRAMPLE, 0);
}

int card_vodalian_serpent(int player, int card, event_t event){
	/* CARD_ID_VODALIAN_SERPENT	5182
	Vodalian Serpent	|3|U
	Creature - Serpent 2/2
	Kicker |2 (You may pay an additional |2 as you cast this spell.)
	~ can't attack unless defending player controls |Han Island.
	If ~ was kicked, it enters the battlefield with four +1/+1 counters on it. */

	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) &&
		!basiclandtypes_controlled[1 - player][get_hacked_color(player, card, COLOR_BLUE)] )
	{
		event_result = 1;
	}
	kicker(player, card, event, MANACOST_X(2));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 4 : 0);
	return 0;
}

int card_wallop(int player, int card, event_t event){
	/* CARD_ID_WALLOP	5185
	Wallop	|1|G
	Sorcery
	Destroy target |Sblue or |Sblack creature with flying. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_color = get_sleighted_color_test(player, card, COLOR_TEST_BLUE | COLOR_TEST_BLACK);
	td.preferred_controller = 1-player;
	td.required_abilities = KEYWORD_FLYING;

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td,
						get_sleighted_color_text2(player, card, "Select target %s or %s creature with flying.", COLOR_BLUE, COLOR_BLACK), 1, NULL);
}

int card_wandering_stream(int player, int card, event_t event){
	/* CARD_ID_WANDERING_STREAM	5186
	Wandering Stream	|2|G
	Sorcery
	Domain - You gain 2 life for each basic land type among lands you control. */

	if( event == EVENT_RESOLVE_SPELL ){
		gain_life(player, 2*count_domain(player, card));
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_wayfaring_giant(int player, int card, event_t event){
	/* CARD_ID_WAYFARING_GIANT	5189
	Wayfaring Giant	|5|W
	Creature - Giant 1/3
	Domain - ~ gets +1/+1 for each basic land type among lands you control. */

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && in_play(player, card) && !is_humiliated(player, card, AL_STATIC) ){
		event_result += count_domain(player, card);
	}
	return 0;
}

int card_well_laid_plans(int player, int card, event_t event){
	/* CARD_ID_WELL_LAID_PLANS	5190
	Well-Laid Plans	|2|U
	Enchantment
	Prevent all damage that would be dealt to a creature by another creature if they share a color. */

	card_instance_t* dealt_to = damage_being_dealt(event);
	if( dealt_to && dealt_to->damage_source_card != -1
		&& is_what(dealt_to->damage_source_player, dealt_to->damage_source_card, TYPE_CREATURE)
		&& is_what(dealt_to->damage_target_player, dealt_to->damage_target_card, TYPE_CREATURE)
		&& get_color(dealt_to->damage_target_player, dealt_to->damage_target_card) & get_color(dealt_to->damage_source_player, dealt_to->damage_source_card) )
	{
		int amount = dealt_to->info_slot;
		prevent_damage(affected_card_controller, affected_card, amount);
	}

	return global_enchantment(player, card, event);
}

int card_wings_of_hope(int player, int card, event_t event){
	/* CARD_ID_WINGS_OF_HOPE	5192
	Wings of Hope	|W|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+3 and has flying. */

	attached_gets_pt(player, card, event, 1, 3);
	attached_gets_kw(player, card, event, KEYWORD_FLYING, 0);
	return aura_pref_controller(player, card, event, player, NULL);
}

int card_winnow(int player, int card, event_t event){
	/* CARD_ID_WINNOW	5193
	Winnow	|1|W
	Instant
	Destroy target nonland permanent if another permanent with the same name is on the battlefield.
	Draw a card. */

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		if( validate_target(player, card, &td, 0)){
			if( count_permanents_by_name(ANYBODY, TYPE_PERMANENT, get_card_name(instance->targets[0].player, instance->targets[0].card)) > 1 ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);
}

int card_yavimaya_kavu(int player, int card, event_t event){
	/* CARD_ID_YAVIMAYA_KAVU	5195
	Yavimaya Kavu	|2|R|G
	Creature - Kavu 100/100
	~'s power is equal to the number of |Sred creatures on the battlefield.
	~'s toughness is equal to the number of |Sgreen creatures on the battlefield. */

	if( (event == EVENT_POWER ) && affect_me(player, card) && player != -1){
		set_characteristic_pt(count_permanents_by_color(ANYBODY, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_RED)));
	}

	if( event == EVENT_TOUGHNESS && affect_me(player, card) && player != -1 ){
		set_characteristic_pt(count_permanents_by_color(ANYBODY, TYPE_CREATURE, get_sleighted_color_test(player, card, COLOR_TEST_GREEN)));
	}
	return 0;
}

int card_zanam_djinn(int player, int card, event_t event){
	/* CARD_ID_ZANAM_DJINN	5197
	Zanam Djinn	|5|U
	Creature - Djinn 5/6
	Flying
	~ gets -2/-2 as long as |Sblue is the most common color among all permanents or is tied for most common. */

	minus_2_minus_2_creature_as_long_as_color_is_most_common_color(player, card, event, COLOR_TEST_BLUE);
	return 0;
}
