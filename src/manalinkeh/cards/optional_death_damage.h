#pragma once

#include "manalink.h"

static void optional_death_damage(int player, int card, int amount, int slot){
	target_definition_t td;
	default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 0;

	card_instance_t* instance = get_card_instance(player, card);
	while( amount-- > 0 && can_target(&td) ){
		if( ! new_pick_target(&td, "TARGET_PLAYER_OR_PLANESWALKER", slot, 0) ){
			break;
		}
		target_t target = instance->targets[slot];
		// Each trigger requires a target, but dealing the damage is optional.
		if( do_dialog(player, player, card, target.player, target.card, " Deal 1 damage\n Pass", target.player == player) == 0 ){
			damage_creature(target.player, target.card, 1, player, card);
		}
		instance->number_of_targets = slot;
	}
}
