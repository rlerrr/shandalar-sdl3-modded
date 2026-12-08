#include "manalink.h"
#include "../damage_prevention.h"
#define IS_ADVENTURER_EVENT(player, card, event)	(IS_GS_EVENT(player, card, event) || event == EVENT_MODIFY_COST || event == EVENT_CHANGE_TYPE || event == EVENT_QUERY)
#define IS_ADVENTURE_EVENT(player, card, event)		(IS_GS_EVENT(player, card, event) || event == EVENT_COUNTERSPELL || event == EVENT_CHANGE_TYPE || event == EVENT_SET_COLOR)
extern int real_play_spell_for_free(int player, int card, int special_flags);
void true_transform_to_csvid(int player, int card, int csvid){

	card_instance_t *inst = get_card_instance(player, card);

	int id = inst->targets[13].player;
	if( inst->targets[13].player == inst->targets[13].card )
		id = csvid;

	int iid = inst->original_internal_card_id;
	if( get_internal_card_id_from_csv_id(csvid) != iid )
		iid = get_internal_card_id_from_csv_id(id);

	inst->targets[13].card = id;
	inst->backup_internal_card_id = inst->internal_card_id = inst->targets[12].card = iid;	// Since it won't get EVENT_CHANGE_TYPE events while on the stack
}
void adventure_transform(int player, int card, int csvid){

	true_transform_to_csvid(player, card, csvid);

	if( ! check_special_flags3(player, card, SF3_CARD_IS_FLIPPED) ){
		set_special_flags3(player, card, SF3_CARD_IS_FLIPPED);	//become adventure
	}
	else{
		remove_special_flags3(player, card, SF3_CARD_IS_FLIPPED);	//return to creature
	}

	card_instance_t* inst = get_card_instance(player, card);
	inst->regen_status |= KEYWORD_RECALC_ALL;
	get_abilities(player, card, EVENT_CHANGE_TYPE, -1);
	get_abilities(player, card, EVENT_SET_COLOR, -1);

	if (is_what(player, card, TYPE_CREATURE))
	{
		get_abilities(player, card, EVENT_POWER, -1);
		get_abilities(player, card, EVENT_TOUGHNESS, -1);
		get_abilities(player, card, EVENT_ABILITIES, -1);
	}
	int orig_iid = inst->original_internal_card_id;
	if( csvid == orig_iid )
		inst->targets[13].card = inst->targets[13].player = inst->targets[12].card = -1;
}
int play_card_from_adventure(int player, int t_player, int iid){
	int card_added = -1;
	remove_card_from_rfg(t_player, cards_data[iid].id);
	card_added = add_card_to_hand(player, iid);
	set_special_flags2(player, card_added, SF2_MONSTROUS);
	if (player != t_player){
		if( player == HUMAN && t_player == AI ){
			add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
		}
		else{
			remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
		}
	}
	if (!real_play_spell_for_free(player, card_added, SF_PLAYED_FROM_EXILE)){
		obliterate_card(player, card_added);
		card_added = -1;
	}
	return card_added;
}
static int adventure_effect(int player, int card, event_t event){
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	 }

	card_instance_t* inst = get_card_instance(player, card);
	int fake_csbp = can_sorcery_be_played(player, event) || (stack_size == 1 && card_on_stack_controller == player && card_on_stack == card);

	if( event == EVENT_CAN_ACTIVATE ){
		int i, tr, rv = 0;
		for (i=0;i<=15;i++){
			if(inst->targets[i].player >= 0 && inst->targets[i].card >= 0){
				if(has_mana_to_cast_iid(player, event, inst->targets[i].card) && (find_iid_in_rfg(inst->targets[i].player, inst->targets[i].card) > -1)){
					tr = fake_csbp || cards_data[inst->targets[i].card].id == CARD_ID_BRAZEN_BORROWER;
					if( tr == 99 )
						return 99;
					if( tr != 0 )
						rv = tr;
				}
			}
		}
		return rv;
	}
	if( event == EVENT_ACTIVATE ){
		int i, castable[16];
		memset(castable, 0, sizeof(castable));
		for(i=0;i<=15;i++){
			if(inst->targets[i].player != -1 && inst->targets[i].card != -1 && has_mana_to_cast_iid(player, event, inst->targets[i].card) &&
					(find_iid_in_rfg(inst->targets[i].player, inst->targets[i].card) > -1) &&
					(fake_csbp || cards_data[inst->targets[i].card].id == CARD_ID_BRAZEN_BORROWER))
				castable[i] = inst->targets[i].card;
		}
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_OMIT_ILLEGAL,
							get_card_name_by_id(cards_data[castable[0]].id), castable[0], 1,
							get_card_name_by_id(cards_data[castable[1]].id), castable[1], 1,
							get_card_name_by_id(cards_data[castable[2]].id), castable[2], 1,
							get_card_name_by_id(cards_data[castable[3]].id), castable[3], 1,
							get_card_name_by_id(cards_data[castable[4]].id), castable[4], 1,
							get_card_name_by_id(cards_data[castable[5]].id), castable[5], 1,
							get_card_name_by_id(cards_data[castable[6]].id), castable[6], 1,
							get_card_name_by_id(cards_data[castable[7]].id), castable[7], 1,
							get_card_name_by_id(cards_data[castable[8]].id), castable[8], 1,
							get_card_name_by_id(cards_data[castable[9]].id), castable[9], 1,
							get_card_name_by_id(cards_data[castable[10]].id), castable[10], 1,
							get_card_name_by_id(cards_data[castable[11]].id), castable[11], 1,
							get_card_name_by_id(cards_data[castable[12]].id), castable[12], 1,
							get_card_name_by_id(cards_data[castable[13]].id), castable[13], 1,
							get_card_name_by_id(cards_data[castable[14]].id), castable[14], 1,
							get_card_name_by_id(cards_data[castable[15]].id), castable[15], 1);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		choice--;
		if( charge_mana_from_id(player, -1, event, cards_data[castable[choice]].id) ){
			if( play_card_from_adventure(player, inst->targets[choice].player, castable[choice]) ){
				cant_be_responded_to = 1;
				inst->targets[choice].player = -1;
				inst->targets[choice].card = -1;
				for(i=0;i<=15;i++){
					if( inst->targets[i].player != -1 && inst->targets[i].card != -1 && (find_iid_in_rfg(inst->targets[i].player, inst->targets[i].card) > -1) )
						return 0;
				}
				kill_card(player, card, KILL_EXILE);
			}
		}
	}
	return 0;
}
static int resolve_an_adventure(int player, int card, int csvid_creature){
	card_instance_t* inst;
	int eff = -1, c;
	for (c = 0; c < active_cards_count[player]; ++c){
		if( (inst = in_play(player, c))
			&& is_what(player, c, TYPE_EFFECT) && inst->info_slot_fn == adventure_effect
			&& inst->targets[15].player == -1 && inst->targets[15].card == -1
		  ){
			eff = c;
			break;
		}
	}
	if( eff == -1 ){
		int legacy = create_legacy_activate(player, card, &adventure_effect);
		inst = get_card_instance(player, legacy);
		inst->display_pic_csv_id = CARD_ID_ON_AN_ADVENTURE;
		inst->display_pic_num = 0;
		inst->targets[0].player = get_owner(player, card);
		inst->targets[0].card = get_original_internal_card_id(player, card);
	}
	else{
		int i;
		inst = get_card_instance(player, eff);
		for(i=1;i<=15;i++){
			if( inst->targets[i].player == -1 && inst->targets[i].card == -1 ){
				inst->targets[i].player = get_owner(player, card);
				inst->targets[i].card = get_original_internal_card_id(player, card);
				break;
			}
		}
	}
	obliterate_card(player, card);
	add_csvid_to_rfg(get_owner(player, card), csvid_creature);
	return 0;
}
int adventure(int player, int card, event_t event, int csvid_creature){
	if( event == EVENT_COUNTERSPELL && affect_me(player, card) && !is_token(player, card) ){
		adventure_transform(player, card, csvid_creature);
	}
	if( event == EVENT_RESOLVE_SPELL && !is_token(player, card) ){
		resolve_an_adventure(player, card, csvid_creature);
	}
	return 0;
}
int generic_adventurer(int player, int card, event_t event, int priority_creature, int priority_adventure, int csvid_adventure){

	if( QUERYING(QUERY_ADVENTURER) )
		return 1;

	int can_play_adventure = ((stack_size == 1 && card_on_stack_controller == player && card_on_stack == card && can_legally_play_csvid(player, csvid_adventure))
									|| can_legally_play_csvid_now(player, csvid_adventure, event));
		//						&& !check_special_flags2(player, card, SF2_MONSTROUS);	// SF2_MONSTROUS added to creatures cast from an adventure, and removed on resolution

	int iid_creature = get_original_internal_card_id(player, card);
	int csvid_creature = cards_data[iid_creature].id;
	int can_play_creature = cards_data[iid_creature].type & TYPE_INSTANT ? 1 : can_sorcery_be_played(player, event);

	if( event == EVENT_MODIFY_COST ){
		if( (has_mana_to_cast_id(player, event, csvid_adventure) && can_play_adventure) ||
				(has_mana_to_cast_id(player, event, csvid_creature) && can_play_creature)
		){
			null_casting_cost(player, card);
		}
		else{
			infinite_casting_cost();
		}
	}

	if( event == EVENT_QUERY || event == EVENT_MODIFY_COST )
		return 0;

	card_instance_t* inst = get_card_instance(player, card);

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && inst->targets[12].card >= 0 ){
		event_result = inst->targets[12].card;
		inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE | KEYWORD_RECALC_ABILITIES;
	}



	if( event == EVENT_CAN_CAST ){
		if( has_mana_to_cast_id(player, event, csvid_adventure) && can_play_adventure ){
			return can_play_adventure;
		}
		if( has_mana_to_cast_id(player, event, csvid_creature) && can_play_creature )
			return can_play_creature;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) &&
			!check_special_flags2(player, card, SF2_MONSTROUS) && 
		//	!check_special_flags(player, card, SF_NOT_CAST) &&
			!check_special_flags3(player, card, SF3_REANIMATED)){
		int ff = played_for_free(player, card) || is_token(player, card);
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			inst->info_slot = 0;
			inst->number_of_targets = 0;
			int choice = 1;
			if( (ff || has_mana_to_cast_id(player, event, csvid_adventure)) && can_play_adventure ){
				if( (ff || has_mana_to_cast_id(player, event, csvid_creature)) && can_play_creature ){
					choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
									get_card_name_by_instance(inst), can_play_creature, priority_creature,
									get_card_name_by_id(csvid_adventure), can_play_adventure, priority_adventure);
				}
				else{
					choice = 2;
				}
			}
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			inst->info_slot = choice;
		}

		if( inst->info_slot == 1 ){
			if( !ff ){
				charge_mana_from_id(player, card, event, csvid_creature);
				if( is_x_spell(player, card) ){
					inst->targets[1].card = x_value;
				}
			}
		}
		else if( inst->info_slot == 2 ){
			inst->targets[13].player = csvid_creature;
			inst->targets[13].card = csvid_creature;
			adventure_transform(player, card, csvid_adventure);
			if( !ff ){
				charge_mana_from_id(player, card, event, csvid_adventure);
			}
			inst->targets[1].card = x_value;
			if( spell_fizzled == 1 ){
				adventure_transform(player, card, csvid_creature);
			}
			else{
				CardFunction fn = cards_data[get_internal_card_id_from_csv_id(csvid_adventure)].code_pointer;
				call_card_fn(fn, inst, player, card, EVENT_CAST_SPELL);
			//	call_card_function(player, card, EVENT_CAST_SPELL);
				if( spell_fizzled == 1 ){
					adventure_transform(player, card, csvid_creature);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL && check_special_flags2(player, card, SF2_MONSTROUS) ){
		remove_special_flags2(player, card, SF2_MONSTROUS);
	}
	return 0;
}

static int acclaimed_contender_fn(int iid, intptr_t unused, int player, int unused3){

	if( has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_KNIGHT) ||
		has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_AURA) ||
		has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_EQUIPMENT) ||
		(is_what(-1, iid, TYPE_ARTIFACT) && is_legendary(-1, iid)) )
	{
		return 1;
	}

	return 0;
}
int card_acclaimed_contender(int player, int card, event_t event){
	/*
	CARD_ID_ACCLAIMED_CONTENDER	20505
	Acclaimed Contender	|2|W
	Creature - Human Knight 3/3
	When ~ enters the battlefield, if you control another Knight, look at the top five cards of your library. You may reveal a Knight, Aura, Equipment, or legendary artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_KNIGHT;
		test.not_me = 1;
		if( check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test) ){
			test_definition_t search_test;
			default_test_definition(&search_test, TYPE_ANY);
			search_test.special_selection_function = &acclaimed_contender_fn;
			reveal_top_cards_of_library_and_choose(player, card, player, 5, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &search_test);
		}
	}
	return 0;
}

int card_alela_artful_provocateur(int player, int card, event_t event){
	/*
	CARD_ID_ALELA_ARTFUL_PROVOCATEUR	20506
	Alela, Artful Provocateur	|1|W|U|B
	Legendary Creature - Faerie Warlock 2/3
	Flying, deathtouch, lifelink
	Other creatures you control with flying get +1/+0.
	Whenever you cast an artifact or enchantment spell, create a 1/1 |Sblue Faerie creature token with flying.
	*/
	check_legend_rule(player, card, event);
	deathtouch(player, card, event);
	lifelink(player, card, event);
	if( event == EVENT_POWER && affected_card_controller == player && !(is_humiliated(player, card, AL_STATIC)) &&
			in_play(player, card) && check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING) )
		event_result++;

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ARTIFACT | TYPE_ENCHANTMENT, NULL, player, card);	

	if( event == EVENT_SP_ABILITY )
		generate_token_by_id(player, card, CARD_ID_FAERIE);
	
	return 0;
}

	/*
	CARD_ID_ALL_THAT_GLITTERS	20507
	All That Glitters	|1|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 for each artifact and/or enchantment you control.
	*/

int card_alter_fate(int player, int card, event_t event){
	/*
	CARD_ID_ALTER_FATE	20508
	Alter Fate	|1|B
	Sorcery - Adventure
	Return target creature card from your graveyard to your hand. (Then exile this card. You may cast the creature later from exile.)
	*/
	if( IS_GS_EVENT(player, card, event) ){
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
		if( event == EVENT_CAN_CAST || event == EVENT_CAN_CHANGE_TARGET )
			return generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);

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
		}
	}
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	return adventure(player, card, event, CARD_ID_ORDER_OF_MIDNIGHT);
}

	/*
	CARD_ID_ANIMATING_FAERIE	20509
	Animating Faerie	|2|U
	Creature - Faerie 2/2
	Flying // Bring to Life, |2|U, Sorcery - Adventure, Target noncreature artifact you control becomes a 0/0 artifact creature. Put four +1/+1 counters on it.
	*/

int card_arcane_signet(int player, int card, event_t event){
	/*
	CARD_ID_ARCANE_SIGNET	20510
	Arcane Signet	|2
	Artifact
	|T: Add one mana of any color in your commander's color identity.
	*/
	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int count = 0;
		while( count < active_cards_count[player] ){
				if( in_play(player, count) && get_id(player, count) == CARD_ID_ELDER_DRAGON_HIGHLANDER ){
					card_instance_t *this = get_card_instance(player, count);
					int fake1 = this->targets[2].player;
					instance->info_slot = (cards_data[fake1].color & COLOR_TEST_ANY_COLORED);
					instance->info_slot |= (get_color_from_remainder_text(cards_data[fake1].id) & COLOR_TEST_ANY_COLORED);
					int fake2 = this->targets[2].card > -1 ? this->targets[2].card : -1;
					if (fake2 > -1){
					instance->info_slot |= (cards_data[fake2].color & COLOR_TEST_ANY_COLORED);
					instance->info_slot |= (get_color_from_remainder_text(cards_data[fake2].id) & COLOR_TEST_ANY_COLORED);
					}
					break;
				}
				count++;
		}
	}


	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect_force_color(player, card, instance->info_slot);
	}

	return plain_mana_producer(player, card, event);
}

	/*
	CARD_ID_ARCANISTS_OWL	20511
	Arcanist's Owl	|WU|WU|WU|WU
	Artifact Creature - Bird 3/3
	Flying
	When ~ enters the battlefield, look at the top four cards of your library. You may reveal an artifact or enchantment card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_ARCHON_OF_ABSOLUTION	20512
	Archon of Absolution	|3|W
	Creature - Archon 3/2
	Flying
	Protection from |Swhite (This creature can't be blocked, targeted, dealt damage, enchanted, or equipped by anything |Swhite.)
	Creatures can't attack you or a planeswalker you control unless their controller pays |1 for each of those creatures.
	*/

	/*
	CARD_ID_ARDENVALE_PALADIN	20513
	Ardenvale Paladin	|3|W
	Creature - Human Knight 2/5
	Adamant - If at least three |Swhite mana was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_ARDENVALE_TACTICIAN	20514
	Ardenvale Tactician	|1|W|W
	Creature - Human Knight 2/3
	Flying // Dizzying Swoop, |1|W, Instant - Adventure, Tap up to two target creatures. (Then exile this card. You may cast the creature later from exile.
	*/

int card_ayara_first_of_locthwain(int player, int card, event_t event){
	/*
	CARD_ID_AYARA_FIRST_OF_LOCTHWAIN	20515
	Ayara, First of Locthwain	|B|B|B
	Legendary Creature - Elf Noble 2/3
	Whenever ~ or another |Sblack creature enters the battlefield under your control, each opponent loses 1 life and you gain 1 life.
	|T, Sacrifice another |Sblack creature: Draw a card.
	*/
	check_legend_rule(player, card, event);
	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){	//avoid comingling with enters_the_battlefield_with_counters()
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		draw_a_card(player);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, get_sleighted_color_text(player, card, "Select another %s creature to sacrifice.", COLOR_BLACK));
	test.color = get_sleighted_color_test(player, card, COLOR_TEST_BLACK);
	test.not_me = 1;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, 0);
}

int card_bake_into_a_pie(int player, int card, event_t event){
	/*
	CARD_ID_BAKE_INTO_A_PIE	20516
	Bake into a Pie	|2|B|B
	Instant
	Destroy target creature. Create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			target_t t0 = get_card_instance(player, card)->targets[0];
			kill_card(t0.player, t0.card, KILL_DESTROY);

			generate_token_by_id(player, card, CARD_ID_FOOD);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/*
	CARD_ID_BANISH_INTO_FABLE	20517
	Banish into Fable	|4|W|U
	Instant
	When you cast this spell from your hand, copy it if you control an artifact, then copy it if you control an enchantment. You may choose new targets for the copies.
	Return target nonland permanent to its owner's hand. You create a 2/2 |Swhite Knight creature token with vigilance.
	*/

	/*
	CARD_ID_BARGE_IN	20518
	Barge In	|R
	Instant
	Target attacking creature gets +2/+2 until end of turn. Each attacking non-Human creature gains trample until end of turn.
	*/

	/*
	CARD_ID_BARROW_WITCHES	20519
	Barrow Witches	|4|B
	Creature - Human Warlock 3/4
	When ~ enters the battlefield, return target Knight card from your graveyard to your hand.
	*/

	/*
	CARD_ID_BARTERED_COW	20520
	Bartered Cow	|3|W
	Creature - Ox 3/3
	When ~ dies or when you discard it, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

int card_battle_display(int player, int card, event_t event){
	/*
	CARD_ID_BATTLE_DISPLAY	20521
	Battle Display	|R
	Sorcery - Adventure
	Destroy target artifact. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card))|| event == EVENT_CAN_CHANGE_TARGET )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ARTIFACT", 1, NULL);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			card_instance_t* inst = get_card_instance(player, card);
			kill_card(inst->targets[0].player, inst->targets[0].card, KILL_DESTROY);
		}
	}
	return adventure(player, card, event, CARD_ID_EMBERETH_SHIELDBREAKER);
}

int card_beanstalk_giant(int player, int card, event_t event){
	/*
	CARD_ID_BEANSTALK_GIANT	20522
	Beanstalk Giant	|6|G
	Creature - Giant 100/100
	~'s power and toughness are each equal to the number of lands you control. // Fertile Footsteps, |2|G, Sorcery - Adventure, Search your library for a basic land card, put it onto the battlefield, then shuffle your library. (Then exile this card. You may cast the creature later from exile.
	*/
	if( (event == EVENT_TOUGHNESS || event == EVENT_POWER) && affect_me(player, card) ){
		set_characteristic_pt(count_subtype(player, TYPE_LAND, -1));
	}
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 5, CARD_ID_FERTILE_FOOTSTEPS);
}

	/*
	CARD_ID_BELLE_OF_THE_BRAWL	20523
	Belle of the Brawl	|2|B
	Creature - Human Knight 3/2
	Menace (This creature can't be blocked except by two or more creatures.)
	Whenever ~ attacks, other Knights you control get +1/+0 until end of turn.
	*/

int card_beloved_princess(int player, int card, event_t event){
	/*
	CARD_ID_BELOVED_PRINCESS	20524
	Beloved Princess	|W
	Creature - Human Noble 1/1
	Lifelink
	~ can't be blocked by creatures with power 3 or greater.
	*/
	lifelink(player, card, event);

	if( event == EVENT_BLOCK_LEGALITY && player == attacking_card_controller && card == attacking_card && ! is_humiliated(player, card, AL_STATIC) ){
		if( get_power(affected_card_controller, affected_card) >= 3 ){
			event_result = 1;
		}
	}
	return 0;
}

int card_blacklance_paragon(int player, int card, event_t event){
	/*
	CARD_ID_BLACKLANCE_PARAGON	20525
	Blacklance Paragon	|1|B
	Creature - Human Knight 3/1
	Flash
	When ~ enters the battlefield, target Knight gains deathtouch and lifelink until end of turn.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_subtype = SUBTYPE_KNIGHT;
		td.preferred_controller = player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target Knight", 0, 1 | GS_LITERAL_PROMPT) ){
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0, SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_LIFELINK);
		}
		instance->number_of_targets = 0;
	}
	return flash(player, card, event);
}

	/*
	CARD_ID_BLOODHAZE_WOLVERINE	20526
	Bloodhaze Wolverine	|1|R
	Creature - Wolverine 2/1
	Whenever you draw your second card each turn, ~ gets +1/+1 and gains first strike until end of turn.
	*/

	/*
	CARD_ID_BLOW_YOUR_HOUSE_DOWN	20527
	Blow Your House Down	|2|R
	Sorcery
	Up to three target creatures can't block this turn. Destroy any of them that are Walls.
	*/

	/*
	CARD_ID_BOG_NAUGHTY	20528
	Bog Naughty	|3|B|B
	Creature - Faerie 3/3
	Flying
	|2|B, Sacrifice a Food: Target creature gets -3/-3 until end of turn.
	*/

int card_bonecrusher_giant(int player, int card, event_t event){
	/*
	CARD_ID_BONECRUSHER_GIANT	20529
	Bonecrusher Giant	|2|R
	Creature - Giant 4/3
	Whenever ~ becomes the target of a spell, ~ deals 2 damage to that spell's controller. // Stomp, |1|R, Instant - Adventure, Damage can't be prevented this turn. Stomp deals 2 damage to any target.
	*/
	const target_t* targeter = becomes_target_of_spell(player, card, event, player, card, ANYBODY, RESOLVE_TRIGGER_MANDATORY);
	if (targeter)
		damage_player(targeter->player, 2, player, card);

	return generic_adventurer(player, card, event, 5, 10, CARD_ID_STOMP);
}

int card_boulder_rush(int player, int card, event_t event){
	/*
	CARD_ID_BOULDER_RUSH	20530
	Boulder Rush	|R
	Instant - Adventure
	Target creature gets +2/+0 until end of turn. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			card_instance_t* inst = get_card_instance(player, card);
			pump_until_eot(player, card, inst->targets[0].player, inst->targets[0].card, 2, 0);
		}
	}
	return adventure(player, card, event, CARD_ID_RIMROCK_KNIGHT);
}

	/*
	CARD_ID_BRAMBLEFORT_FINK	20531
	Bramblefort Fink	|1|G
	Creature - Ouphe 2/2
	|8: ~ has base power and toughness 10/10 until end of turn. Activate this ability only if you control an Oko planeswalker.
	*/

int card_brazen_borrower(int player, int card, event_t event){
	/*
	CARD_ID_BRAZEN_BORROWER	20532
	Brazen Borrower	|1|U|U
	Creature - Faerie Rogue 3/1
	Flash
	Flying
	~ can block only creatures with flying. // Petty Theft, |1|U, Instant - Adventure, Return target nonland permanent an opponent controls to its owner's hand.
	*/
	if( event == EVENT_BLOCK_LEGALITY && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( ! check_for_ability(attacking_card_controller, attacking_card, KEYWORD_FLYING) ){
			event_result = 1;
		}
	}

	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;

	return generic_adventurer(player, card, event, 5, 5, CARD_ID_PETTY_THEFT);
}

	/*
	CARD_ID_BRIMSTONE_TREBUCHET	20533
	Brimstone Trebuchet	|2|R
	Artifact Creature - Wall 1/3
	Defender, reach
	|T: ~ deals 1 damage to each opponent.
	Whenever a Knight enters the battlefield under your control, untap ~.
	*/

	/*
	CARD_ID_BRING_BACK	20534
	Bring Back	|GW|GW|GW|GW
	Sorcery - Adventure
	Create two 1/1 |Swhite Human creature tokens. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_BRING_TO_LIFE	20535
	Bring to Life	|2|U
	Sorcery - Adventure
	Target noncreature artifact you control becomes a 0/0 artifact creature. Put four +1/+1 counters on it.
	*/

	/*
	CARD_ID_BURNING_YARD_TRAINER	20536
	Burning-Yard Trainer	|4|R
	Creature - Human Knight 3/3
	Trample, haste
	When ~ enters the battlefield, another target Knight you control gets +2/+2 and gains trample and haste until end of turn.
	*/

int card_cast_off(int player, int card, event_t event){
	/*
	CARD_ID_CAST_OFF	20537
	Cast Off	|3|W|W
	Sorcery - Adventure
	Destroy all non-Giant creatures. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return basic_spell(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_GIANT;
		test.subtype_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, ANYBODY, &test, ACT_KILL_DESTROY);
	}
	return adventure(player, card, event, CARD_ID_REALM_CLOAKED_GIANT);
}

int card_castle_ardenvale(int player, int card, event_t event){
	/*
	CARD_ID_CASTLE_ARDENVALE	20538
	Castle Ardenvale	""
	Land
	~ enters the battlefield tapped unless you control |Ha Plains.
	|T: Add |W.
	|2|W|W, |T: Create a 1/1 |Swhite Human creature token.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_state(player, card, STATE_TAPPED) ){
			if( !check_battlefield_for_subtype(player, -1, get_hacked_subtype(player, card, SUBTYPE_PLAINS)) ){
				get_card_instance(player, card)->state |= STATE_TAPPED;	// avoid sending event
			}
		}
	}
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(2, 2), 0, NULL, NULL) ){
			choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Create a Human\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			if( generic_activated_ability(player, card, event, 0, MANACOST_XW(2, 2), 0, NULL, NULL) ){
				instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			generate_token_by_id(player, card, CARD_ID_HUMAN);
		}
	}

	return 0;
}

int card_castle_embereth(int player, int card, event_t event){
	/*
	CARD_ID_CASTLE_EMBERETH	20539
	Castle Embereth	""
	Land
	~ enters the battlefield tapped unless you control |Ha Mountain.
	|T: Add |R.
	|1|R|R, |T: Creatures you control get +1/+0 until end of turn.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_state(player, card, STATE_TAPPED) ){
			if( !check_battlefield_for_subtype(player, -1, get_hacked_subtype(player, card, SUBTYPE_MOUNTAIN)) ){
				get_card_instance(player, card)->state |= STATE_TAPPED;	// avoid sending event
			}
		}
	}
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XR(1, 2), 0, NULL, NULL) ){
			choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Pump your creatures\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			if( generic_activated_ability(player, card, event, 0, MANACOST_XR(1, 2), 0, NULL, NULL) ){
				instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			pump_creatures_until_eot_merge_pt(player, card, player, 1, 0, NULL);
		}
	}

	return 0;
}

	/*
	CARD_ID_CASTLE_GARENBRIG	20540
	Castle Garenbrig	""
	Land
	~ enters the battlefield tapped unless you control |Ha Forest.
	|T: Add |G.
	|2|G|G, |T: Add six |G. Spend this mana only to cast creature spells or activate abilities of creatures.
	*/

int card_castle_locthwain(int player, int card, event_t event){
	/*
	CARD_ID_CASTLE_LOCTHWAIN	20541
	Castle Locthwain	""
	Land
	~ enters the battlefield tapped unless you control |Ha Swamp.
	|T: Add |B.
	|1|B|B, |T: Draw a card, then you lose life equal to the number of cards in your hand.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_state(player, card, STATE_TAPPED) ){
			if( !check_battlefield_for_subtype(player, -1, get_hacked_subtype(player, card, SUBTYPE_SWAMP)) ){
				get_card_instance(player, card)->state |= STATE_TAPPED;	// avoid sending event
			}
		}
	}
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XB(1, 2), 0, NULL, NULL) ){
			choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Draw a card\n Cancel", 1);
		}

		if( choice == 0 ){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			if( generic_activated_ability(player, card, event, 0, MANACOST_XB(1, 2), 0, NULL, NULL) ){
				instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			draw_a_card(player);
			lose_life(player, hand_count[player]);
		}
	}

	return 0;
}

int card_castle_vantress(int player, int card, event_t event){
	/*
	CARD_ID_CASTLE_VANTRESS	20542
	Castle Vantress	""
	Land
	~ enters the battlefield tapped unless you control |Han Island.
	|T: Add |U.
	|2|U|U, |T: Scry 2.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_state(player, card, STATE_TAPPED) ){
			if( !check_battlefield_for_subtype(player, -1, get_hacked_subtype(player, card, SUBTYPE_ISLAND)) ){
				get_card_instance(player, card)->state |= STATE_TAPPED;	// avoid sending event
			}
		}
	}
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_ACTIVATE ){
		int choice = instance->info_slot = 0;
		if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XU(2, 2), 0, NULL, NULL) ){
			choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Scry 2\n Cancel", 1);
		}

		if( choice == 0){
			return mana_producer(player, card, event);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			if( generic_activated_ability(player, card, event, 0, MANACOST_XU(2, 2), 0, NULL, NULL) ){
				instance->info_slot = 1;
			}
			else{
				remove_state(player, card, STATE_TAPPED);
			}
			tapped_for_mana_color = -1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot > 0 ){
			scry(player, 2);
		}
	}

	return 0;
}

int card_cauldron_familiar(int player, int card, event_t event){
	/*
	CARD_ID_CAULDRON_FAMILIAR	20543
	Cauldron Familiar	|B
	Creature - Cat 1/1
	When ~ enters the battlefield, each opponent loses 1 life and you gain 1 life.
	Sacrifice a Food: Return ~ from your graveyard to the battlefield.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event==EVENT_ETB_ABILITY ){
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	if(!IS_CASTING_FROM_GRAVE(event))
		return 0;

	test_definition_t test_food;
	new_default_test_definition(&test_food, TYPE_ANY, "Select a Food to sacrifice");
	test_food.subtype = SUBTYPE_FOOD;

	if( event == EVENT_GRAVEYARD_ABILITY && generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, 0, &test_food, 0) ){
			return GA_RETURN_TO_PLAY;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_ACTIVATE, 0, MANACOST0, 0, NULL, NULL, 0, &test_food, 0);
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

	/*
	CARD_ID_CAULDRONS_GIFT	20544
	Cauldron's Gift	|4|B
	Sorcery
	Adamant - If at least three |Sblack mana was spent to cast this spell, put the top four cards of your library into your graveyard.
	You may choose a creature card in your graveyard. If you do, return it to the battlefield with an additional +1/+1 counter on it.
	*/

	/*
	CARD_ID_CHARMED_SLEEP	20545 => 0x200485f card_claustrophobia
	Charmed Sleep	|1|U|U
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, tap enchanted creature.
	Enchanted creature doesn't untap during its controller's untap step.
	*/

static const char* another_you_own(int who_chooses, int player, int card, int targeting_player, int targeting_card){
  if(player == targeting_player && card == targeting_card)
	  return "cannot target self";
  return (get_owner(player, card) == targeting_player
		  ? NULL : "owner");
}
int card_charming_prince(int player, int card, event_t event){
	/*
	CARD_ID_CHARMING_PRINCE	20546
	Charming Prince	|1|W
	Creature - Human Noble 2/2
	When ~ enters the battlefield, choose one -
	* Scry 2.
	* You gain 3 life.
	* Exile another target creature you own. Return it to the battlefield under your control at the beginning of the next end step.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.extra = target_predicate_extra(another_you_own);
		td.allow_cancel = 0;

		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM,
								"Scry 2",		1,					8,
								"Gain 3 life",	1,					3,
								"Blink",		can_target(&td),	8);
		switch(choice){
			case 1:
				scry(player, 2);
				break;
			case 2:
				gain_life(player, 3);
				break;
			case 3:
		if( can_target(&td) && new_pick_target(&td, "Select another target creature you own", 0, 1 | GS_LITERAL_PROMPT) )
					remove_until_eot(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
				break;
			default: break;
		}
	}
	return 0;
}

	/*
	CARD_ID_CHITTERING_WITCH	20547
	Chittering Witch	|3|B
	Creature - Human Warlock 2/2
	When ~ enters the battlefield, create a number of 1/1 |Sblack Rat creature tokens equal to the number of opponents you have.
	|1|B, Sacrifice a creature: Target creature gets -2/-2 until end of turn.
	*/

	/*
	CARD_ID_CHOP_DOWN	20548
	Chop Down	|2|W
	Instant - Adventure
	Destroy target creature with power 4 or greater. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_chulane_teller_of_tales(int player, int card, event_t event){
	/*
	CARD_ID_CHULANE_TELLER_OF_TALES	20549
	Chulane, Teller of Tales	|2|G|W|U
	Legendary Creature - Human Druid 2/4
	Vigilance
	Whenever you cast a creature spell, draw a card, then you may put a land card from your hand onto the battlefield.
	|3, |T: Return target creature you control to its owner's hand.
	*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);	

	if( event == EVENT_SP_ABILITY ){ 
		draw_a_card(player);
		test_definition_t test2;
		new_default_test_definition(&test2, TYPE_LAND, "Select a land card.");
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test2);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		bounce_permanent(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(3), 0, &td, "TARGET_CREATURE_YOU_CONTROL");
}

	/*
	CARD_ID_CLACKBRIDGE_TROLL	20550
	Clackbridge Troll	|3|B|B
	Creature - Troll 8/8
	Trample, haste
	When ~ enters the battlefield, target opponent creates three 0/1 |Swhite Goat creature tokens.
	At the beginning of combat on your turn, any opponent may sacrifice a creature. If a player does, tap ~, you gain 3 life, and you draw a card.
	*/

int card_claim_the_firstborn(int player, int card, event_t event){
	/*
	CARD_ID_CLAIM_THE_FIRSTBORN	20551
	Claim the Firstborn	|R
	Sorcery
	Gain control of target creature with converted mana cost 3 or less until end of turn. Untap that creature. It gains haste until end of turn.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = 1-player;
	td.extra = 3;
	td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature with mana value 3 or less", 1, NULL);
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
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/*
	CARD_ID_CLOCKWORK_SERVANT	20552
	Clockwork Servant	|3
	Artifact Creature - Gnome 2/3
	Adamant - When ~ enters the battlefield, if at least three mana of the same color was spent to cast it, draw a card.
	*/

	/*
	CARD_ID_CORRIDOR_MONITOR	20553
	Corridor Monitor	|1|U
	Artifact Creature - Construct 1/4
	When ~ enters the battlefield, untap target artifact or creature you control.
	*/

	/*
	CARD_ID_COVETOUS_URGE	20554
	Covetous Urge	|UB|UB|UB|UB
	Sorcery
	Target opponent reveals their hand. You choose a nonland card from that player's graveyard or hand and exile it. You may cast that card for as long as it remains exiled, and you may spend mana as though it were mana of any color to cast that spell.
	*/

	/*
	CARD_ID_CRASHING_DRAWBRIDGE	20555
	Crashing Drawbridge	|2
	Artifact Creature - Wall 0/4
	Defender
	|T: Creatures you control gain haste until end of turn.
	*/

	/*
	CARD_ID_CRYSTAL_SLIPPER	20556 (== Boots of Speed from Adventures in the Forgotten Realms, but that's not in)
	Crystal Slipper	|1|R
	Artifact - Equipment
	Equipped creature gets +1/+0 and has haste.
	Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.)
	*/

int card_curious_pair(int player, int card, event_t event){
	/*
	CARD_ID_CURIOUS_PAIR	20557
	Curious Pair	|1|G
	Creature - Human Peasant 1/3
	//Treats to Share, |G, Sorcery - Adventure,
	Create a Food token. (Then exile this card. You may cast the creature later from exile. A Food token is an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 4, 5, CARD_ID_TREATS_TO_SHARE);
}

	/*
	CARD_ID_CURRY_FAVOR	20558
	Curry Favor	|B
	Sorcery - Adventure
	You gain X life and each opponent loses X life, where X is the number of Knights you control.
	*/

static int dotm_selection(int iid, intptr_t value, int player, int card){

	if( is_what(-1, iid, TYPE_ARTIFACT) || (is_what(-1, iid, TYPE_ENCHANTMENT) && !has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_AURA)) ){
		return 1;
	}

	return 0;
}
int card_dance_of_the_manse(int player, int card, event_t event){
	/*
	CARD_ID_DANCE_OF_THE_MANSE	20559
	Dance of the Manse	|X|W|U
	Sorcery
	Return up to X target artifact and/or non-Aura enchantment cards each with converted mana cost X or less from your graveyard to the battlefield. If X is 6 or more, those permanents are 4/4 creatures in addition to their other types.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if(event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);	// can be cast for x=0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int generic_mana_available = has_mana(player, COLOR_ANY, 1);	// A useful trick from card_fireball().

			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			test.special_selection_function = &dotm_selection;
			test.cmc = generic_mana_available+1;
			test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

			int max_cards = new_special_count_grave(player, &test);
			max_cards = MIN(max_cards, generic_mana_available);
			max_cards = MIN(max_cards, 19);

			if (max_cards <= 0 || graveyard_has_shroud(player)){
				ai_modifier -= 48;
				instance->info_slot = 0;
				return 0;
			}

			char buffer[100];
			if (ai_is_speculating == 1){
				*buffer = 0;
			} else if (max_cards == 1){
				scnprintf(buffer, 100, "Select artifact or non-Aura ench. card with cmc %d or less.", generic_mana_available);
			} else {
				sprintf(buffer, "Select up to %d art. or non-Aura ench. with cmc %d or less.", max_cards, generic_mana_available);
			}
			new_default_test_definition(&test, TYPE_ANY, buffer);
			int num_selected = select_multiple_cards_from_graveyard(player, player, 0, AI_MAX_VALUE, &test, max_cards, &instance->targets[0]);
			int i, cmc, max_cmc = 0;
			for(i=0;i<num_selected;i++){
				cmc = get_cmc_by_internal_id(instance->targets[i].card);
				if( cmc > max_cmc )
					max_cmc = cmc;
			}
			int x, to_charge = MAX(num_selected, max_cmc);

			if( player == AI ){
				x = charge_mana(player, COLOR_COLORLESS, MAX(to_charge, 6));
				if(spell_fizzled == 1){
					spell_fizzled = 0;
					x = charge_mana(player, COLOR_COLORLESS, to_charge);
				}
			}
			else{
				x = charge_mana(player, COLOR_COLORLESS, -1);
			}

			if( x < to_charge ){
				spell_fizzled = 1;
				return 0;
			}

			if( spell_fizzled != 1 ){
				set_x_for_x_spells(player, card, event, x);
			}
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		int i, c, x = instance->info_slot;	// x may be less than the number of cards selected
		for (i = 0; i < x; ++i){
			int selected = validate_target_from_grave(player, card, player, i);
			if (selected != -1){
				c = reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
				if( x >= 6 )
					turn_into_creature(player, card, player, c, 0, 4, 4);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_deafening_silence(int player, int card, event_t event){
	/*
	CARD_ID_DEAFENING_SILENCE	20560
	Deafening Silence	|W
	Enchantment
	Each player can't cast more than one noncreature spell each turn.
	*/
	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		if( !is_what(affected_card_controller, affected_card, TYPE_LAND | TYPE_CREATURE) && (get_specific_storm_count(affected_card_controller)-get_stormcreature_count(affected_card_controller)) > 0 ){
			infinite_casting_cost();
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_DEATHLESS_KNIGHT	20561
	Deathless Knight	|BG|BG|BG|BG
	Creature - Skeleton Knight 4/2
	Haste
	When you gain life for the first time each turn, return ~ from your graveyard to your hand.
	*/

int card_didnt_say_please(int player, int card, event_t event){
	/*
	CARD_ID_DIDNT_SAY_PLEASE	20562
	Didn't Say Please	|1|U|U
	Instant
	Counter target spell. Its controller puts the top three cards of their library into their graveyard.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, NULL, 0) ){
			card_instance_t *instance = get_card_instance(player, card);
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			mill(instance->targets[0].player, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

	/*
	CARD_ID_DIZZYING_SWOOP	20563
	Dizzying Swoop	|1|W
	Instant - Adventure
	Tap up to two target creatures. (Then exile this card. You may cast the creature later from exile.)
	*/
static int nonland_nontoken_permanent(int iid, intptr_t value, int player, int card){

	if( !is_what(player, card, TYPE_LAND) && !is_token(player, card) ){
		return 1;
	}

	return 0;
}
int card_doom_foretold(int player, int card, event_t event){
	/*
	CARD_ID_DOOM_FORETOLD	20564
	Doom Foretold	|2|W|B
	Enchantment
	At the beginning of each player's upkeep, that player sacrifices a nonland, nontoken permanent. If that player can't, they discard a card, they lose 2 life, you draw a card, you gain 2 life, you create a 2/2 |Swhite Knight creature token with vigilance, then you sacrifice ~.
	*/
	upkeep_trigger_ability(player, card, event, ANYBODY);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a nonland, nontoken permanent to sacrifice.");
		test.special_selection_function = &nonland_nontoken_permanent;
		if( !new_sacrifice(player, card, current_turn, SAC_CAUSED | SAC_NO_CANCEL | SAC_RETURN_CHOICE, &test)){
			discard(current_turn, DISC_CAUSED, player);
			lose_life(current_turn, 2);
			draw_a_card(player);
			gain_life(player, 2);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_KNIGHT, &token);
			token.s_key_plus = SP_KEYWORD_VIGILANCE;
			generate_token(&token);
			kill_card(player, card, KILL_SACRIFICE);
		}
	}
	return global_enchantment(player, card, event);
}

static const char* ditl_graveyard_count(int who_chooses, int player, int card, int targeting_player, int targeting_card){
  return (count_graveyard(player) >= get_cmc(player, card)
		  ? NULL : "mana value must be less than or equal to the number of cards in its controller's graveyard");
}
int card_drown_in_the_loch(int player, int card, event_t event){
	/*
	CARD_ID_DROWN_IN_THE_LOCH	20565
	Drown in the Loch	|U|B
	Instant
	Choose one -
	* Counter target spell with converted mana cost less than or equal to the number of cards in its controller's graveyard.
	* Destroy target creature with converted mana cost less than or equal to the number of cards in its controller's graveyard.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td.extra = target_predicate_extra(ditl_graveyard_count);


	target_definition_t td1;
	counterspell_target_definition(player, card, &td1, TYPE_ANY);
	td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
	td1.extra = target_predicate_extra(ditl_graveyard_count);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST ){
		if( counterspell(player, card, event, &td1, 0) ){
			return 99;
		}
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, NULL, 1, NULL);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = 0;

		if( counterspell(player, card, EVENT_CAN_CAST, &td1, 0) ){
			instance->info_slot = 66;
			return counterspell(player, card, event, &td1, 0);
		}
		else{
			generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td,
							"Select target creature with mana value less than or equal to the number of cards in its controller's graveyard.", 1, NULL);

			if( spell_fizzled != 1 ){
				instance->info_slot = 67;
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int good = 1*(instance->info_slot == 66 && counterspell_validate(player, card, &td1, 0) ) |
				   2*(instance->info_slot == 67 && valid_target(&td) );
		if( good ){
			if( good & 1 ){
				real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
			}
			if( good & 2 ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/*
	CARD_ID_DWARVEN_MINE	20566
	Dwarven Mine	""
	Land - |H2Mountain
	(|T: Add |H|R.)
	~ enters the battlefield tapped unless you control three or more other |H1Mountains.
	When ~ enters the battlefield untapped, create a 1/1 |Sred Dwarf creature token.
	*/

static int has_adventure(int iid, intptr_t unused, int player, int card){

	if( query(player, card, iid, QUERY_ADVENTURER) ){
		return 1;
	}

	return 0;
}
int card_edgewall_innkeeper(int player, int card, event_t event){
	/*
	CARD_ID_EDGEWALL_INNKEEPER	20567
	Edgewall Innkeeper	|G
	Creature - Human Peasant 1/1
	Whenever you cast a creature spell that has an Adventure, draw a card. (It doesn't need to have gone on the adventure first.)
	*/
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.special_selection_function = &has_adventure;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY )
		draw_a_card(player);

	return 0;
}

	/*
	CARD_ID_ELITE_HEADHUNTER	20568
	Elite Headhunter	|BR|BR|BR|BR
	Creature - Human Knight 2/3
	Menace (This creature can't be blocked except by two or more creatures.)
	|BR|BR|BR, Sacrifice another creature or an artifact: ~ deals 2 damage to target creature or planeswalker.
	*/

int card_embercleave(int player, int card, event_t event){
	/*
	CARD_ID_EMBERCLEAVE	20569
	Embercleave	|4|R|R
	Legendary Artifact - Equipment
	Flash
	This spell costs |1 less to cast for each attacking creature you control.
	When ~ enters the battlefield, attach it to target creature you control.
	Equipped creature gets +1/+1 and has double strike and trample.
	Equip |3
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = player;
		td.allow_cancel = 0;
		card_instance_t* instance = get_card_instance(player, card);
		if( can_target(&td) && new_pick_target(&td, "Select target creature you control.", 0, GS_LITERAL_PROMPT) ){
			ai_modifier += (! is_sick(instance->targets[0].player, instance->targets[0].card) &&
							! check_for_ability(instance->targets[0].player, instance->targets[0].card, KEYWORD_DEFENDER) ? 42 : -42);
			equip_target_creature(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) )
		return flash(player, card, event);
	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_attackers(player);
	return vanilla_equipment(player, card, event, 3, 1, 1, KEYWORD_DOUBLE_STRIKE | KEYWORD_TRAMPLE, 0);
}

	/*
	CARD_ID_EMBERETH_PALADIN	20570
	Embereth Paladin	|3|R
	Creature - Human Knight 4/1
	Haste
	Adamant - If at least three |Sred mana was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	*/

int card_embereth_shieldbreaker(int player, int card, event_t event){
	/*
	CARD_ID_EMBERETH_SHIELDBREAKER	20571
	Embereth Shieldbreaker	|1|R
	Creature - Human Knight 2/1
	//Battle Display, |R, Sorcery - Adventure, Destroy target artifact. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 1, 8, CARD_ID_BATTLE_DISPLAY);
}

	/*
	CARD_ID_EMBERETH_SKYBLAZER	20572
	Embereth Skyblazer	|3|R
	Creature - Human Knight 4/3
	As long as it's your turn, ~ has flying.
	Whenever ~ attacks, you may pay |2|R. If you do, creatures you control get +X/+0 until end of turn, where X is the number of opponents you have.
	*/

int card_emry_lurker_of_the_loch(int player, int card, event_t event){
	/*
	CARD_ID_EMRY_LURKER_OF_THE_LOCH	20573
	Emry, Lurker of the Loch	|2|U
	Legendary Creature - Merfolk Wizard 1/2
	This spell costs |1 less to cast for each artifact you control.
	When ~ enters the battlefield, put the top four cards of your library into your graveyard.
	|T: Choose target artifact card in your graveyard. You may cast that card this turn. (You still pay its costs. Timing rules still apply.)
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY){
		mill(player, 4);
	}
	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_permanents_by_type(player, TYPE_ARTIFACT);

	if(!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_ARTIFACT, "Select target artifact card.");

	if(event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t* instance = get_card_instance(player, card);
		int pos;
		if( (pos = validate_target_from_grave_source(player, card, player, 0)) != -1 )
			create_spell_has_flashback_legacy(player, card, pos, FBL_PLAYING_PERMANENT_CARD);
		instance->number_of_targets = 0;
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
}

	/*
	CARD_ID_ENCHANTED_CARRIAGE	20574
	Enchanted Carriage	|5
	Artifact - Vehicle 4/4
	When ~ enters the battlefield, create two 1/1 |Swhite Mouse creature tokens.
	Crew 2 (Tap any number of creatures you control with total power 2 or more: This Vehicle becomes an artifact creature until end of turn.)
	*/

int card_epic_downfall(int player, int card, event_t event){
	/*
	CARD_ID_EPIC_DOWNFALL	20575
	Epic Downfall	|1|B
	Sorcery
	Exile target creature with converted mana cost 3 or greater.
	*/
	if (!IS_GS_EVENT(player, card, event))
	return 0;

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.extra = 3;
		td.special = TARGET_SPECIAL_CMC_GREATER_OR_EQUAL;

		if (event == EVENT_RESOLVE_SPELL)
		{
		  if (valid_target(&td))
			{
			  card_instance_t* inst = get_card_instance(player, card);
			  kill_card(inst->targets[0].player, inst->targets[0].card, KILL_EXILE);
			}
		  kill_card(player, card, KILL_DESTROY);
		}
		return generic_spell(player, card, event, GS_CAN_TARGET|GS_LITERAL_PROMPT, &td, "Select target creature with CMC 3 or greater.", 1, NULL);
}

int card_escape_to_the_wilds(int player, int card, event_t event){
	/*
	CARD_ID_ESCAPE_TO_THE_WILDS	20576
	Escape to the Wilds	|3|R|G
	Sorcery
	Exile the top five cards of your library. You may play cards exiled this way until the end of your next turn.
	You may play an additional land this turn.
	*/
	if(event == EVENT_RESOLVE_SPELL){
		int i;
		for (i = 0; i < 5; ++i){
			if (deck_ptr[player][0] != -1){
				int csvid = cards_data[deck_ptr[player][0]].id;
				rfg_top_card_of_deck(player);
				create_may_play_card_from_exile_effect(player, card, player, csvid, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);
			}
		}
		int effect = create_legacy_effect(player, card, &check_playable_lands_legacy);
		card_instance_t *leg = get_card_instance(player, effect);
		leg->targets[2].card = get_id(player, card);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

	/*
	CARD_ID_EYE_COLLECTOR	20577
	Eye Collector	|B
	Creature - Faerie 1/1
	Flying
	Whenever ~ deals combat damage to a player, each player puts the top card of their library into their graveyard.
	*/

int card_fabled_passage(int player, int card, event_t event){
	/*
	CARD_ID_FABLED_PASSAGE	20578
	Fabled Passage	""
	Land
	|T, Sacrifice ~: Search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library. Then if you control four or more lands, untap that land.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		play_land_sound_effect(player, card);
	}

	if( ! IS_GAA_EVENT(event) ){
		if( mana_colors_added[player] )
			return mana_producer(player, card, event);
		return 0;
	}

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_colors_added[player] )
			return mana_producer(player, card, event);
	}

	card_instance_t *instance = in_play(player, card);

	enum{
		CHOICE_MANA = 1,
		CHOICE_ABILITY
	};

	if(event == EVENT_ACTIVATE ){
		ai_modifier += 100;
		if( mana_colors_added[player] ){
			int choice = CHOICE_MANA;
			if( ! paying_mana() &&
				generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL) )
			{
				choice = CHOICE_ABILITY;
			}
			instance->info_slot = choice;
			if( choice == CHOICE_ABILITY && ! IS_AI(player) ){
				choice = DIALOG(player, card, event, DLG_RANDOM,
								"Get mana", 1, 1,
								"Use Ability", 1, 1);
				if( ! choice ){
					spell_fizzled = 1;
					return 0;
				}
			}
			if( choice == CHOICE_MANA ){ //as produce_mana.c -> mana_producer(), but remove colorless from options if tapping for added colors of mana
				if (can_produce_mana(player, card)){
					if (check_special_flags2(player, card, SF2_CONTAMINATION)
						&& is_what(player, card, TYPE_LAND))
						produce_mana_tapped(player, card, COLOR_BLACK, 1);
					else{
						int colors = mana_colors_added[player];
						if (num_bits_set(colors) == 1)
							produce_mana_tapped(player, card, single_color_test_bit_to_color(colors), 1);
						else
							produce_mana_tapped_all_one_color(player, card, colors, 1);
					}
				}
				return 0;
			}
			if( choice == CHOICE_ABILITY ){
				generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			}
		}
		else{
			instance->info_slot = CHOICE_ABILITY;
			return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_ABILITY ){
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, "Select a basic land card.");
			this_test.subtype = SUBTYPE_BASIC;
			int c = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &this_test);
			if( c > -1 && count_permanents_by_type(player, TYPE_LAND) >= 4 ){
				if( ai_is_speculating != 1 )
					untap_card(player, c);
				else{
					ai_modifier += 15;
				}
			}
		}
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_fae_of_wishes(int player, int card, event_t event){
	/*
	CARD_ID_FAE_OF_WISHES	20579
	Fae of Wishes	|1|U
	Creature - Faerie Wizard 1/4
	Flying
	|1|U, Discard two cards: Return ~ to its owner's hand. // Granted, |3|U, Sorcery - Adventure, You may choose a noncreature card you own from outside the game, reveal it, and put it into your hand.
	*/
	if( IS_GAA_EVENT(event) ){

		card_instance_t *instance = get_card_instance(player, card);

		if( event == EVENT_CAN_ACTIVATE && hand_count[player] >= 2 ){
			return generic_activated_ability(player, card, event, 0, MANACOST_XU(1, 1), 0, NULL, NULL);
		}

		if(event == EVENT_ACTIVATE ){
			generic_activated_ability(player, card, event, 0, MANACOST_XU(1, 1), 0, NULL, NULL);
			if( spell_fizzled != 1 ){
				multidiscard(player, 2, 0);
			}
		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			if( in_play(instance->parent_controller, instance->parent_card) ){
				bounce_permanent(instance->parent_controller, instance->parent_card);
			}
		}
	}
	if( IS_ADVENTURER_EVENT(player, card, event) )
		return generic_adventurer(player, card, event, 5, 10, CARD_ID_GRANTED);

	return 0;
}

int card_faeburrow_elder(int player, int card, event_t event){
	/*
	CARD_ID_FAEBURROW_ELDER	20580
	Faeburrow Elder	|1|G|W
	Creature - Treefolk Druid 0/0
	Vigilance
	~ gets +1/+1 for each color among permanents you control.
	|T: For each color among permanents you control, add one mana of that color.
	*/
	vigilance(player, card, event);
	int cols[COLOR_WHITE + 1] = {0};

	if( (event == EVENT_COUNT_MANA && affect_me(player, card)) || event == EVENT_ACTIVATE || (event == EVENT_CAN_ACTIVATE && player == AI) || ((event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card)) ){
		get_card_instance(player, card)->info_slot = 0;
		int pump = 0;
		// Only count colored permanents if they'll actually be needed
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		// Works properly for (possibly laced) lands, despite them using card_data_t::color, due to a special case in get_abilities()
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.illegal_abilities = 0;

		int i;
		for (i = COLOR_BLACK; i <= COLOR_WHITE; ++i){
			td.required_color = 1 << i;
			if( can_target(&td) ){
				cols[i] = 1;
				get_card_instance(player, card)->info_slot |= 1<<i;
				pump++;
			}
		}
		if( event == EVENT_POWER || event == EVENT_TOUGHNESS )
			event_result += pump;
	}

	return mana_producing_creature_multi(player, card, event, 24, 0, cols[COLOR_BLACK], cols[COLOR_BLUE], cols[COLOR_GREEN], cols[COLOR_RED], cols[COLOR_WHITE]);
}

	/*
	CARD_ID_FAERIE_FORMATION	20581
	Faerie Formation	|4|U
	Creature - Faerie 5/4
	Flying
	|3|U: Create a 1/1 |Sblue Faerie creature token with flying. Draw a card.
	*/

	/*
	CARD_ID_FAERIE_GUIDEMOTHER	20582
	Faerie Guidemother	|W
	Creature - Faerie 1/1
	Flying
	*/

	/*
	CARD_ID_FAERIE_VANDAL	20583
	Faerie Vandal	|1|U
	Creature - Faerie Rogue 1/2
	Flash
	Flying
	Whenever you draw your second card each turn, put a +1/+1 counter on ~.
	*/

int card_feasting_troll_king(int player, int card, event_t event){
	/*
	CARD_ID_FEASTING_TROLL_KING	20584
	Feasting Troll King	|2|G|G|G|G
	Creature - Troll Noble 7/6
	Vigilance, trample
	When ~ enters the battlefield, if you cast it from your hand, create three Food tokens. (They're artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	Sacrifice three Foods: Return ~ from your graveyard to the battlefield. Activate this ability only during your turn.
	*/
	vigilance(player, card, event);
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		get_card_instance(player, card)->info_slot = not_played_from_hand(player, card);
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && get_card_instance(player, card)->info_slot != 1 ){
		etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	}

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_FOOD, 3);
	}

	if(!IS_CASTING_FROM_GRAVE(event))
		return 0;

	test_definition_t test_food;
	new_default_test_definition(&test_food, TYPE_ANY, "Select a Food to sacrifice");
	test_food.subtype = SUBTYPE_FOOD;
	test_food.qty = 3;

	if( event == EVENT_GRAVEYARD_ABILITY && generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, GAA_IN_YOUR_TURN, MANACOST0, 0, NULL, NULL, 0, &test_food, 0) ){
			return GA_RETURN_TO_PLAY;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_ACTIVATE, GAA_IN_YOUR_TURN, MANACOST0, 0, NULL, NULL, 0, &test_food, 0);
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

	/*
	CARD_ID_FELL_THE_PHEASANT	20585
	Fell the Pheasant	|1|G
	Instant
	~ deals 5 damage to target creature with flying. Create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_FEROCITY_OF_THE_WILDS	20586
	Ferocity of the Wilds	|2|R
	Enchantment
	Attacking non-Human creatures you control get +1/+0 and have trample.
	*/

int card_fertile_footsteps(int player, int card, event_t event){
	/*
	CARD_ID_FERTILE_FOOTSTEPS	20587
	Fertile Footsteps	|2|G
	Sorcery - Adventure
	Search your library for a basic land card, put it onto the battlefield, then shuffle your library. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int total = get_total_available_lands(player);
		if( total <= 3 || total >= 6 ){
			ai_modifier += 48;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, 4, TYPE_LAND, 0, SUBTYPE_BASIC, 0, 0, 0, 0, 0, -1, 0);
	}
	return adventure(player, card, event, CARD_ID_BEANSTALK_GIANT);
}

	/*
	CARD_ID_FERVENT_CHAMPION	20588	// can't do it - Manalink charges mana then selects targets
	Fervent Champion	|R
	Creature - Human Knight 1/1
	First strike, haste
	Whenever ~ attacks, another target attacking Knight you control gets +1/+0 until end of turn.
	Equip abilities you activate that target ~ cost |3 less to activate.
	*/

	/*
	CARD_ID_FESTIVE_FUNERAL	20589
	Festive Funeral	|4|B
	Instant
	Target creature gets -X/-X until end of turn, where X is the number of cards in your graveyard.
	*/

	/*
	CARD_ID_FIERCE_WITCHSTALKER	20590
	Fierce Witchstalker	|2|G|G
	Creature - Wolf 4/4
	Trample
	When ~ enters the battlefield, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_FIREBORN_KNIGHT	20591
	Fireborn Knight	|RW|RW|RW|RW
	Creature - Human Knight 2/3
	Double strike
	|RW|RW|RW|RW: ~ gets +1/+1 until end of turn.
	*/

int card_fires_of_invention(int player, int card, event_t event){
	/*
	CARD_ID_FIRES_OF_INVENTION	20592
	Fires of Invention	|3|R
	Enchantment
	You can cast spells only during your turn and you can cast no more than two spells each turn.
	You may cast spells with converted mana cost less than or equal to the number of lands you control without paying their mana costs.
	*/
	if( is_humiliated(player, card, AL_STATIC) )
		return global_enchantment(player, card, event);

	if( event == EVENT_MODIFY_COST_GLOBAL ){
		if( affected_card_controller == player && !is_what(affected_card_controller, affected_card, TYPE_LAND) && (get_specific_storm_count(affected_card_controller) > 1  || current_turn != player) ){
			infinite_casting_cost();
		}
	}

	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		int i;
		int result = 0;
		if(get_specific_storm_count(player) <= 1 && current_turn == player){
			int lands = count_permanents_by_type(player, TYPE_LAND);
			for(i=0; i<active_cards_count[player]; i++){
				if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) && get_cmc(player, i) <= lands ){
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
		}
		return result;
	}

	if( event == EVENT_ACTIVATE ){
		if(get_specific_storm_count(player) <= 1 && current_turn == player){
			int playable[2][hand_count[player]];
			int pc = 0;
			int i;
			int num_lands = count_permanents_by_type(player, TYPE_LAND);
			for(i=0; i<active_cards_count[player]; i++){
				if( in_hand(player, i) && ! is_what(player, i, TYPE_LAND) && get_cmc(player, i) <= num_lands ){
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

			char buffer[100];
			scnprintf(buffer, 100, "Select a non-land card with mana value less than or equal to %d to play.", num_lands);
			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_LAND, buffer);
			this_test.cmc = num_lands + 1;
			this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			this_test.type_flag = DOESNT_MATCH;

			int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_CMC, -1, &this_test);
			if( selected != -1 ){
				play_card_in_hand_for_free(player, playable[1][selected]);
				cant_be_responded_to = 1;	// The spell will be respondable to, but this (fake) activation won't
			}
			else{
				spell_fizzled = 1;
				return 0;
			}
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_FLAXEN_INTRUDER	20593
	Flaxen Intruder	|G
	Creature - Human Berserker 1/2
	Whenever ~ deals combat damage to a player, you may sacrifice it. When you do, destroy target artifact or enchantment. // Welcome Home, |5|G|G, Sorcery - Adventure, Create three 2/2 |Sgreen Bear creature tokens. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_FLUTTERFOX	20594
	Flutterfox	|1|W
	Creature - Fox 2/2
	As long as you control an artifact or enchantment, ~ has flying.
	*/

	/*
	CARD_ID_FOLIO_OF_FANCIES	20595
	Folio of Fancies	|1|U
	Artifact
	Players have no maximum hand size.
	|X|X, |T: Each player draws X cards.
	|2|U, |T: Each opponent puts a number of cards equal to the number of cards in their hand from the top of their library into their graveyard.
	*/

	/*
	CARD_ID_FOREBODING_FRUIT	20596
	Foreboding Fruit	|2|B
	Sorcery
	Target player draws two cards and loses 2 life.
	Adamant - If at least three |Sblack mana was spent to cast this spell, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_FOREVER_YOUNG	20597 => 0x200e2f1 card_gravepurge
	Forever Young	|1|B
	Sorcery
	Put any number of target creature cards from your graveyard on top of your library.
	Draw a card.
	*/

	/*
	CARD_ID_FORTIFYING_PROVISIONS	20598
	Fortifying Provisions	|2|W
	Enchantment
	Creatures you control get +0/+1.
	When ~ enters the battlefield, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

int card_foulmire_knight(int player, int card, event_t event){
	/*
	CARD_ID_FOULMIRE_KNIGHT	20599
	Foulmire Knight	|B
	Creature - Zombie Knight 1/1
	Deathtouch // Profane Insight, |2|B, Instant - Adventure, You draw a card and you lose 1 life. (Then exile this card. You may cast the creature later from exile.)
	*/
	deathtouch(player, card, event);
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 5, CARD_ID_PROFANE_INSIGHT);
}

	/*
	CARD_ID_FROGIFY	20600
	Frogify	|1|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature loses all abilities and is a |Sblue Frog creature with base power and toughness 1/1. (It loses all other card types and creature types.)
	*/

	/*
	CARD_ID_GADWICK_THE_WIZENED	20601
	Gadwick, the Wizened	|X|U|U|U
	Legendary Creature - Human Wizard 3/3
	When ~ enters the battlefield, draw X cards.
	Whenever you cast a |Sblue spell, tap target nonland permanent an opponent controls.
	*/

	/*
	CARD_ID_GARENBRIG_CARVER	20602
	Garenbrig Carver	|3|G
	Creature - Human Warrior 3/2
	*/

	/*
	CARD_ID_GARENBRIG_PALADIN	20603
	Garenbrig Paladin	|4|G
	Creature - Giant Knight 4/4
	Adamant - If at least three |Sgreen mana was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	~ can't be blocked by creatures with power 2 or less.
	*/

	/*
	CARD_ID_GARENBRIG_SQUIRE	20604
	Garenbrig Squire	|1|G
	Creature - Human Soldier 2/2
	Whenever you cast a creature spell that has an Adventure, ~ gets +1/+1 until end of turn. (It doesn't need to have gone on the adventure first.)
	*/

	/*
	CARD_ID_GARRISON_GRIFFIN	20605
	Garrison Griffin	|2|W
	Creature - Griffin 2/2
	Flying
	Whenever ~ attacks, target Knight you control gains flying until end of turn.
	*/

int garruk_cursed_huntsman_emblem(int player, int card, event_t event){
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS || (event == EVENT_ABILITIES && is_what(affected_card_controller, affected_card, TYPE_CREATURE))) && affected_card_controller == player ){
		switch (event)
		{
			case EVENT_POWER:
			case EVENT_TOUGHNESS:
				event_result += 3;
				break;
			case EVENT_ABILITIES:
				event_result |= KEYWORD_TRAMPLE;
				break;
			default: break;
		}
	}
	return 0;
}
int card_garruk_cursed_huntsman(int player, int card, event_t event){
	/*
	CARD_ID_GARRUK_CURSED_HUNTSMAN	20606
	Garruk, Cursed Huntsman	|4|B|G
	Legendary Planeswalker - Garruk (5)
	0: Create two 2/2 |Sblack and |Sgreen Wolf creature tokens with "When this creature dies, put a loyalty counter on each ~ you control."
	-3: Destroy target creature. Draw a card.
	-6: You get an emblem with "Creatures you control get +3/+3 and have trample."
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_WOLVES = 1,
		CHOICE_DESTROY,
		CHOICE_EMBLEM,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Wolves", 						1, 					5, 		0,
							"Destroy a creature & draw", 	can_target(&td), 	10, 	-3,
							"Emblem", 						1, 					20, 	-6);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DESTROY ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_WOLVES ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_WOLF, &token);
			token.pow = token.tou = token.qty = 2;
			token.special_infos = 67;
			token.color_forced = COLOR_TEST_BLACK | COLOR_TEST_GREEN;
			generate_token(&token);
		}

		if( choice == CHOICE_DESTROY && valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			draw_a_card(player);
		}

		if( choice == CHOICE_EMBLEM ){
			generate_token_by_id(player, card, CARD_ID_GARRUK_CURSED_HUNTSMAN_EMBLEM);
		}
	}

	return planeswalker(player, card, event, 5);
}
	/*
	CARD_ID_GIANT_KILLER	20607
	Giant Killer	|W
	Creature - Human Peasant 1/2
	|1|W, |T: Tap target creature.
	*/

int card_giant_opportunity(int player, int card, event_t event){
	/*
	CARD_ID_GIANT_OPPORTUNITY	20608
	Giant Opportunity	|2|G
	Sorcery
	You may sacrifice two Foods. If you do, create a 7/7 |Sgreen Giant creature token. Otherwise, create three Food tokens. (They're artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a food to sacrifice.");
		test.subtype = SUBTYPE_FOOD;
		test.qty = 2;

		if( new_sacrifice(player, card, player, SAC_DONE | SAC_ALL_OR_NONE, &test) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_GIANT, &token);
			token.pow = token.tou = 7;
			token.color_forced = COLOR_TEST_GREEN;
			generate_token(&token);
		}
		else{
			generate_tokens_by_id(player, card, CARD_ID_FOOD, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/*
	CARD_ID_GIANTS_SKEWER	20609
	Giant's Skewer	|1|B
	Artifact - Equipment
	Equipped creature gets +2/+1.
	Whenever equipped creature deals combat damage to a creature, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_GIFT_OF_THE_FAE	20610
	Gift of the Fae	|1|W
	Sorcery - Adventure
	Target creature gets +2/+1 and gains flying until end of turn. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_gilded_goose(int player, int card, event_t event){
	/*
	CARD_ID_GILDED_GOOSE	20611
	Gilded Goose	|G
	Creature - Bird 0/2
	Flying
	When ~ enters the battlefield, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	|1|G, |T: Create a Food token.
	|T, Sacrifice a Food: Add one mana of any color.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if(event == EVENT_ETB_ABILITY || (event == EVENT_RESOLVE_ACTIVATION && get_card_instance(player, card)->info_slot == 1))	//CHOICE_FOOD
		generate_token_by_id(player, card, CARD_ID_FOOD);

	test_definition_t test_food;
	new_default_test_definition(&test_food, TYPE_ANY, "Select a Food to sacrifice");
	test_food.subtype = SUBTYPE_FOOD;

	if( event == EVENT_COUNT_MANA && affect_me(player, card) ){
		if( (mana_producer(player, card, EVENT_CAN_ACTIVATE) && new_can_sacrifice_as_cost(player, card, &test_food)) ){
			declare_mana_available_hex(player, COLOR_TEST_ANY, 1);
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_FOOD = 1,
		CHOICE_MANA
	};

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return (mana_producer(player, card, event) && new_can_sacrifice_as_cost(player, card, &test_food)) || 
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XG(1, 1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
		instance->info_slot = 0;
		int choice = CHOICE_MANA;
		if( ! paying_mana() ){
			int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XG(1, 1), 0, NULL, NULL);
			int ab2 = (mana_producer(player, card, EVENT_CAN_ACTIVATE) && new_can_sacrifice_as_cost(player, card, &test_food));
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Make a Food", 	ab1, 5,
							"Get Mana", 	ab2, 5);

			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( choice == CHOICE_FOOD ){
			instance->state |= STATE_TAPPED;
			generic_activated_ability(player, card, event, 0, MANACOST_XG(1, 1), 0, NULL, NULL);
			if(spell_fizzled == 1)
				instance->state &= ~STATE_TAPPED;
		}

		if( choice == CHOICE_MANA ){
			instance->state |= STATE_TAPPED;
			if( new_sacrifice(player, card, player, SAC_AS_COST, &test_food) ){
				FORCE(produce_mana_all_one_color(player, COLOR_TEST_ANY_COLORED, 1));
			}
			else{
				instance->state &= ~STATE_TAPPED;
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}

	/*
	CARD_ID_GINGERBREAD_CABIN	20612
	Gingerbread Cabin	""
	Land - |H2Forest
	(|T: Add |H|G.)
	~ enters the battlefield tapped unless you control three or more other |H1Forests.
	When ~ enters the battlefield untapped, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_GINGERBRUTE	20613
	Gingerbrute	|1
	Artifact Creature - Food Golem 1/1
	Haste
	|1: ~ can't be blocked this turn except by creatures with haste.
	|2, |T, Sacrifice ~: You gain 3 life.
	*/

	/*
	CARD_ID_GLASS_CASKET	20614 => 0x200d9f0 card_silkwrap
	Glass Casket	|1|W
	Artifact
	When ~ enters the battlefield, exile target creature an opponent controls with converted mana cost 3 or less until ~ leaves the battlefield.
	*/

	/*
	CARD_ID_GLUTTONOUS_TROLL	20615
	Gluttonous Troll	|2|B|G
	Creature - Troll 3/3
	Trample
	When ~ enters the battlefield, create a number of Food tokens equal to the number of opponents you have. (Food tokens are artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	|1|G, Sacrifice another nonland permanent: ~ gets +2/+2 until end of turn.
	*/

int card_golden_egg(int player, int card, event_t event){
	/*
	CARD_ID_GOLDEN_EGG	20616
	Golden Egg	|2
	Artifact - Food
	When ~ enters the battlefield, draw a card.
	|1, |T, Sacrifice ~: Add one mana of any color.
	|2, |T, Sacrifice ~: You gain 3 life.
	*/

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 1);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( CAN_TAP_FOR_MANA(player, card) && has_mana(player, COLOR_ANY, 1) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL);
	}


	if( event == EVENT_ACTIVATE ){
		int choice = instance->targets[1].player = 0;
		if( CAN_TAP_FOR_MANA(player, card) && has_mana(player, COLOR_ANY, 1) ){
			if( !paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_X(2), 0, NULL, NULL) ){
				int ai_choice = life[player] < 6 && count_subtype(player, TYPE_LAND, -1) > 5 ? 1 : 0;
				choice = do_dialog(player, player, card, -1, -1, " Generate mana\n Sac & gain life\n Cancel", ai_choice);
			}
		}
		else{
			choice = 2;
		}

		if( choice == 0){
			add_state(player, card, STATE_TAPPED);
			charge_mana(player, COLOR_COLORLESS, 1);
			if (spell_fizzled != 1 && produce_mana_tapped_all_one_color(player, card, COLOR_TEST_ANY_COLORED, 1)){
				kill_card(player, card, KILL_SACRIFICE);
			}
			else
				untap_card_no_event(player, card);
		}

		if( choice == 1 ){
			add_state(player, card, STATE_TAPPED);
			charge_mana(player, COLOR_COLORLESS, 2);
			if (spell_fizzled != 1){
				instance->targets[1].player = 1;
				tapped_for_mana_color = -1;
				kill_card(player, card, KILL_SACRIFICE);
			}
			else
				untap_card_no_event(player, card);
		}

		if( choice == 2 ){
			spell_fizzled = 1;
			ai_modifier -= 100;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->targets[1].player ){
			gain_life(player, 3);
		}
	}

	return 0;
}

int card_granted(int player, int card, event_t event){
	/*
	CARD_ID_GRANTED	20617
	Granted	|3|U
	Sorcery - Adventure
	You may choose a noncreature card you own from outside the game, reveal it, and put it into your hand.
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return basic_spell(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = DOESNT_MATCH;
		generic_wish_effect(player, card, &test, CARD_ID_MYSTICAL_DISPUTE);
	}
	return adventure(player, card, event, CARD_ID_FAE_OF_WISHES);
}

int card_grumgully_the_generous(int player, int card, event_t event){
	/*
	CARD_ID_GRUMGULLY_THE_GENEROUS	20618
	Grumgully, the Generous	|1|R|G
	Legendary Creature - Goblin Shaman 3/3
	Each other non-Human creature you control enters the battlefield with an additional +1/+1 counter on it.
	*/
	check_legend_rule(player, card, event);
	enable_xtrigger_flags |= ENABLE_XTRIGGER_REPLACE_ETB;
	if( xtrigger_condition() == XTRIGGER_REPLACE_ETB && affect_me(player, card) && reason_for_trigger_controller == player ){

		if( in_play(player, card) &&
				trigger_cause_controller == player && trigger_cause != card && 
				is_what(trigger_cause_controller, trigger_cause, TYPE_CREATURE) && 
				! has_subtype(trigger_cause_controller, trigger_cause, SUBTYPE_HUMAN) &&
				! check_special_flags2(trigger_cause_controller, trigger_cause, SF2_FACE_DOWN_DUE_TO_MANIFEST) &&
				! is_humiliated(player, card, AL_STATIC) ){
			if( event == EVENT_TRIGGER ){
				event_result |= RESOLVE_TRIGGER_MANDATORY;
			}
			if( event == EVENT_RESOLVE_TRIGGER ){
				++hack_silent_counters;
				add_counters(player, card, trigger_cause_controller, trigger_cause, COUNTER_P1_P1, 1);
				--hack_silent_counters;
			}
		}
	}
	return 0;
}

int card_haggle(int player, int card, event_t event){
	/*
	CARD_ID_HAGGLE	20619
	Haggle	|R
	Instant - Adventure
	You may discard a card. If you do, draw a card. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	if( event == EVENT_CAN_CAST ){
		return basic_spell(player, card, event);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( hand_count[player] > 0 ){
			test_definition_t this_test;
			default_test_definition(&this_test, 0);
			int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
			if (selected != -1){
				discard_card(player, selected);
				draw_a_card(player);
			}
		}
	}
	return adventure(player, card, event, CARD_ID_MERCHANT_OF_THE_VALE);
}

	/*
	CARD_ID_HAPPILY_EVER_AFTER	20620
	Happily Ever After	|2|W
	Enchantment
	When ~ enters the battlefield, each player gains 5 life and draws a card.
	At the beginning of your upkeep, if there are five colors among permanents you control, there are six or more card types among permanents you control and/or cards in your graveyard, and your life total is greater than or equal to your starting life total, you win the game.
	*/

	/*
	CARD_ID_HARMONIOUS_ARCHON	20621
	Harmonious Archon	|4|W|W
	Creature - Archon 4/5
	Flying
	Non-Archon creatures have base power and toughness 3/3.
	When ~ enters the battlefield, create two 1/1 |Swhite Human creature tokens.
	*/

	/*
	CARD_ID_HARVEST_FEAR	20622
	Harvest Fear	|3|B
	Sorcery - Adventure
	Target opponent discards two cards. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_hearts_desire(int player, int card, event_t event){
	/*
	CARD_ID_HEARTS_DESIRE	20623
	Heart's Desire	|G
	Sorcery - Adventure
	Create a 1/1 |Swhite Human creature token. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return basic_spell(player, card, event);
	if( event == EVENT_RESOLVE_SPELL )
		generate_token_by_id(player, card, CARD_ID_HUMAN);
	return adventure(player, card, event, CARD_ID_LOVESTRUCK_BEAST);
}

	/*
	CARD_ID_HENGE_WALKER	20624
	Henge Walker	|3
	Artifact Creature - Golem 2/2
	Adamant - If at least three mana of the same color was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_HERALDIC_BANNER	20625
	Heraldic Banner	|3
	Artifact
	As ~ enters the battlefield, choose a color.
	Creatures you control of the chosen color get +1/+0.
	|T: Add one mana of the chosen color.
	*/

	/*
	CARD_ID_HUSHBRINGER	20626	-> Vanilla
	Hushbringer	|1|W
	Creature - Faerie 1/2
	Flying, lifelink
	Creatures entering the battlefield or dying don't cause abilities to trigger.
	*/

	/*
	CARD_ID_HYPNOTIC_SPRITE	20627
	Hypnotic Sprite	|U|U
	Creature - Faerie 2/1
	Flying
	*/

	/*
	CARD_ID_IDYLLIC_GRANGE	20628
	Idyllic Grange	""
	Land - |H2Plains
	(|T: Add |H|W.)
	~ enters the battlefield tapped unless you control three or more other |H1Plains.
	When ~ enters the battlefield untapped, put a +1/+1 counter on target creature you control.
	*/

	/*
	CARD_ID_IMPROBABLE_ALLIANCE	20629
	Improbable Alliance	|U|R
	Enchantment
	Whenever you draw your second card each turn, create a 1/1 |Sblue Faerie creature token with flying.
	|4|U|R: Draw a card, then discard a card.
	*/

	/*
	CARD_ID_INQUISITIVE_PUPPET	20630
	Inquisitive Puppet	|1
	Artifact Creature - Construct 0/2
	When ~ enters the battlefield, scry 1.
	Exile ~: Create a 1/1 |Swhite Human creature token.
	*/

	/*
	CARD_ID_INSATIABLE_APPETITE	20631
	Insatiable Appetite	|1|G
	Instant
	You may sacrifice a Food. If you do, target creature gets +5/+5 until end of turn. Otherwise, that creature gets +3/+3 until end of turn.
	*/

int card_inspiring_veteran(int player, int card, event_t event){
	/*
	CARD_ID_INSPIRING_VETERAN	20632
	Inspiring Veteran	|R|W
	Creature - Human Knight 2/2
	Other Knights you control get +1/+1.
	*/
	if( event == EVENT_POWER || event == EVENT_TOUGHNESS)
		boost_creature_type(player, card, event, SUBTYPE_KNIGHT, 1, 1, 0, BCT_CONTROLLER_ONLY);

	return 0;
}

int card_into_the_story(int player, int card, event_t event){
	/*
	CARD_ID_INTO_THE_STORY	20633
	Into the Story	|5|U|U
	Instant
	This spell costs |3 less to cast if an opponent has seven or more cards in their graveyard.
	Draw four cards.
	*/
	if( event == EVENT_MODIFY_COST && count_graveyard(1-player) >= 7 )
		COST_COLORLESS -=3;
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		draw_cards(player, 4);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/*
	CARD_ID_IRENCRAG_FEAT	20634
	Irencrag Feat	|1|R|R|R
	Sorcery
	Add seven |R. You can cast only one more spell this turn.
	*/

int card_irencrag_pyromancer(int player, int card, event_t event){
	/*
	CARD_ID_IRENCRAG_PYROMANCER	20635
	Irencrag Pyromancer	|2|R
	Creature - Human Wizard 0/4
	Whenever you draw your second card each turn, ~ deals 3 damage to any target.
	*/
	if( cards_drawn_this_turn[player] == 2 && card_drawn_trigger(player, card, event, player, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t* inst = get_card_instance(player, card);
		inst->number_of_targets = 0;
		if (can_target(&td) && pick_target(&td, "TARGET_ANY"))
			damage_target0(player, card, 3);
	}
	return 0;
}

	/*
	CARD_ID_JOUST	20636
	Joust	|1|R
	Sorcery
	Choose target creature you control and target creature you don't control. The creature you control gets +2/+1 until end of turn if it's a Knight. Then those creatures fight each other. (Each deals damage equal to its power to the other.)
	*/

int card_jousting_dummy(int player, int card, event_t event){
	/*
	CARD_ID_JOUSTING_DUMMY	20637
	Jousting Dummy	|2
	Artifact Creature - Scarecrow Knight 2/1
	|3: ~ gets +1/+0 until end of turn.
	*/
	return generic_shade_merge_pt(player, card, event, 0, MANACOST_X(3), 1, 0);
}

int card_keeper_of_fables(int player, int card, event_t event){
	/*
	CARD_ID_KEEPER_OF_FABLES	20638
	Keeper of Fables	|3|G|G
	Creature - Cat 4/5
	Whenever one or more non-Human creatures you control deal combat damage to a player, draw a card.
	*/
	if (event == EVENT_DEAL_DAMAGE){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.subtype = SUBTYPE_HUMAN;
		test.subtype_flag = DOESNT_MATCH;
		check_damage_test(player, -1, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER, player, card,
						  TYPE_NONE, &test);
	}
	if (resolve_damage_trigger(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE|DDBM_MUST_DAMAGE_PLAYER,
							   player, card)){
		draw_cards(player, 1);
	}
	return 0;
}

	/*
	CARD_ID_KENRITHS_TRANSFORMATION	20639
	Kenrith's Transformation	|1|G
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, draw a card.
	Enchanted creature loses all abilities and is a |Sgreen Elk creature with base power and toughness 3/3. (It loses all other card types and creature types.)
	*/

int card_kenrith_the_returned_king(int player, int card, event_t event){
	/*
	CARD_ID_KENRITH_THE_RETURNED_KING	20640
	Kenrith, the Returned King	|4|W
	Legendary Creature - Human Noble 5/5
	|R: All creatures gain trample and haste until end of turn.
	|1|G: Put a +1/+1 counter on target creature.
	|2|W: Target player gains 5 life.
	|3|U: Target player draws a card.
	|4|B: Put target creature card from a graveyard onto the battlefield under its owner's control.
	*/
	check_legend_rule(player, card, event);
	if( !IS_GAA_EVENT(event) )
		return 0;
	else if (stack_size == 0)
		get_card_instance(player, card)->targets[4].player = 0;

	target_definition_t td_crit;
	default_target_definition(player, card, &td_crit, TYPE_CREATURE);

	target_definition_t td_play;
	default_target_definition(player, card, &td_play, 0);
	td_play.zone = TARGET_ZONE_PLAYERS;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");

	int abils[6] = {
		0,
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_R(1), 0, NULL, NULL),
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XG(1, 1), 0, &td_crit, "TARGET_CREATURE"),
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XW(2, 1), 0, &td_play, "TARGET_PLAYER"),
		generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_XU(3, 1), 0, &td_play, "TARGET_PLAYER"),
		generic_activated_ability_with_target_in_grave(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_XB(4, 1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES)
	};

	int ai_priority_red = current_turn == player ? (current_phase <= PHASE_MAIN1 ? (current_phase <= PHASE_AFTER_BLOCKING ? ((get_card_instance(player, card)->targets[4].player & 1) ? 0: 5) : 3) : 0) : -20;

	enum{
		CHOICE_RED = 1,
		CHOICE_GREEN,
		CHOICE_WHITE,
		CHOICE_BLUE,
		CHOICE_BLACK
	  } choice = DIALOG(player, card, event,
						DLG_RANDOM,
						"Trample & Haste",		abils[1], ai_priority_red,
						"+1/+1 counter", 		abils[2], 5,
						"Gain 5 life",			abils[3], 5,
						"Target player draws",	abils[4], 5,
						"Reanimate",			abils[5], 5);
	if (event == EVENT_CAN_ACTIVATE)
		return choice;

	else if (event == EVENT_ACTIVATE){
		switch (choice)
		  {
			case CHOICE_RED:
				generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
				get_card_instance(player, card)->targets[4].player |= 1;	// Discourage reactivation while an untap activation is on the stack
				break;

			case CHOICE_GREEN:
				generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(1, 1), 0, &td_crit, "TARGET_CREATURE");
				break;

			case CHOICE_WHITE:
				generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XW(2, 1), 0, &td_play, "TARGET_PLAYER");
				break;

			case CHOICE_BLUE:
				generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XU(3, 1), 0, &td_play, "TARGET_PLAYER");
				break;

			case CHOICE_BLACK:
				generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XB(4, 1), 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER_BOTH_GRAVES);
				break;

			default:break;
		  }
	}
	else if (event == EVENT_RESOLVE_ACTIVATION){
		int p = get_card_instance(player, card)->targets[0].player, c = get_card_instance(player, card)->targets[0].card;
		switch (choice)
		  {
			case CHOICE_RED:
				pump_creatures_until_eot(player, card, 2, 0, 0, 0, KEYWORD_TRAMPLE, SP_KEYWORD_HASTE, NULL);
				break;

			case CHOICE_GREEN:
				add_1_1_counter(player, card, p, c);
				break;

			case CHOICE_WHITE:
				gain_life(p, 5);
				break;

			case CHOICE_BLUE:
				draw_a_card(p);
				break;

			case CHOICE_BLACK:
				{
				int selected = validate_target_from_grave_source(player, card, p, 1);
				if( selected != -1 )
					reanimate_permanent(player, card, p, selected, REANIMATE_UNDER_OWNER_CONTROL);
				}
				break;
		  }
	}
	return 0;
}

	/*
	CARD_ID_KNIGHT_OF_THE_KEEP	20641 => 0x401000 vanilla
	Knight of the Keep	|2|W
	Creature - Human Knight 3/2
	*/

	/*
	CARD_ID_KNIGHTS_CHARGE	20642
	Knights' Charge	|1|W|B
	Enchantment
	Whenever a Knight you control attacks, each opponent loses 1 life and you gain 1 life.
	|6|W|B, Sacrifice ~: Return all Knight creature cards from your graveyard to the battlefield.
	*/

static int korvold_fae_cursed_king_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_KORVOLD_FAE_CURSED_KING ){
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
			if( get_card_instance(affected_card_controller, affected_card)->kill_code ){
				int p = instance->damage_target_player;
				int c = instance->damage_target_card;
				if( p > -1 ){
					if( affect_me(p, c) ){
						instance->damage_target_player = instance->damage_target_card = -1;
						remove_status(player, card, STATUS_INVISIBLE_FX);
						if( instance->targets[11].player < 0 ){
							instance->targets[11].player = 0;
						}
						SET_BYTE1(instance->targets[11].player)++;
					}
				}
				if( get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE ){
					test_definition_t test;
					default_test_definition(&test, TYPE_PERMANENT);
					count_for_gfp_ability(player, card, event, player, 0, &test);
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		//no card in play so no counters
		draw_cards(player, amount);

		kill_card(player, card, KILL_EXILE);
	}

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) && event == EVENT_CLEANUP ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_korvold_fae_cursed_king(int player, int card, event_t event){
	/*
	CARD_ID_KORVOLD_FAE_CURSED_KING	20643
	Korvold, Fae-Cursed King	|2|B|R|G
	Legendary Creature - Dragon Noble 4/4
	Flying
	Whenever ~ enters the battlefield or attacks, sacrifice another permanent.
	Whenever you sacrifice a permanent, put a +1/+1 counter on ~ and draw a card.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == korvold_fae_cursed_king_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &korvold_fae_cursed_king_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);

	if( event == EVENT_ETB_ABILITY || event == EVENT_DAT_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent to sacrifice.");
		test.not_me = 1;
		new_sacrifice(player, card, player, SAC_NO_CANCEL, &test);
	}
	if( event == EVENT_GRAVEYARD_FROM_PLAY
			&& get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE )
		count_for_gfp_ability(player, card, event, player, TYPE_PERMANENT, NULL);

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			add_1_1_counters(player, card, player, card, amount);
			draw_cards(player, amount);
		}
	}

	return 0;
}

	/*
	CARD_ID_LASH_OF_THORNS	20644
	Lash of Thorns	|B
	Instant
	Target creature gets +2/+1 and gains deathtouch until end of turn.
	*/

int card_linden_the_steadfast_queen(int player, int card, event_t event){
	/*
	CARD_ID_LINDEN_THE_STEADFAST_QUEEN	20645
	Linden, the Steadfast Queen	|W|W|W
	Legendary Creature - Human Noble 3/3
	Vigilance
	Whenever a |Swhite creature you control attacks, you gain 1 life.
	*/
	check_legend_rule(player, card, event);

	vigilance(player, card, event);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_WHITE);
		store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, 1);
	if ( event == EVENT_DAT_ABILITY )
		gain_life(player, 1);

	return 0;
}

	/*
	CARD_ID_LOCH_DRAGON	20646
	Loch Dragon	|UR|UR|UR|UR
	Creature - Dragon 3/2
	Flying
	Whenever ~ enters the battlefield or attacks, you may discard a card. If you do, draw a card.
	*/

int card_lochmere_serpent(int player, int card, event_t event){
	/*
	CARD_ID_LOCHMERE_SERPENT	20647
	Lochmere Serpent	|4|U|B
	Creature - Serpent 7/7
	Flash
	|U, Sacrifice |Han Island: ~ can't be blocked this turn.
	|B, Sacrifice |Ha Swamp: You gain 1 life and draw a card.
	|U|B: Exile five target cards from an opponent's graveyard. Return ~ from your graveyard to your hand. Activate this ability only any time you could cast a sorcery.
	*/


	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_UB(1, 1)) && can_sorcery_be_played(player, event) && count_graveyard(1-player) >= 5 ){
		return GA_RETURN_TO_HAND;
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to exile.");
		card_instance_t* inst = get_card_instance(player, card);
		charge_mana_for_activated_ability(player, card, MANACOST_UB(1,1));
		if( spell_fizzled == 1 )
			return 0;

		select_multiple_cards_from_graveyard(player,1-player, -1, AI_MAX_VALUE, &test, 5, &inst->targets[0]);

		if( spell_fizzled != 1 ){
			int i;
			for(i=0;i<5;i++)
				rfg_card_from_grave(1-player, inst->targets[i].player);
			return GAPAID_REMOVE;
		}
	}

	if(!IS_GAA_EVENT(event))
		return flash(player, card, event);

	else if( stack_size == 0 )
		get_card_instance(player, card)->targets[4].player = 0;

	card_instance_t* instance = get_card_instance(player, card);

	test_definition_t t_is;
	new_default_test_definition(&t_is, TYPE_ANY, get_hacked_land_text(player, card, "Select %a to sacrifice.", SUBTYPE_ISLAND));
	t_is.subtype = SUBTYPE_ISLAND;

	test_definition_t t_sw;
	new_default_test_definition(&t_sw, TYPE_ANY, get_hacked_land_text(player, card, "Select %a to sacrifice.", SUBTYPE_SWAMP));
	t_sw.subtype = SUBTYPE_SWAMP;

	int ab1 = generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_U(1), 0, NULL, NULL, 0, &t_is, 0);
	int ab2 = generic_activated_ability_with_sacrifice_as_cost(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_B(1), 0, NULL, NULL, 0, &t_sw, 0);

	int p1 = current_turn == player ? (current_phase <= PHASE_BEFORE_BLOCKING ? (!check_for_special_ability(player, card, SP_KEYWORD_UNBLOCKABLE) ? ((instance->targets[4].player & 1) ? 0: 5) : 0) : 0) : 0;

	enum{
		CHOICE_UNBLOCKABLE = 1,
		CHOICE_DRAW
	  } choice = DIALOG(player, card, event, DLG_RANDOM,
						"Unblockable",			ab1, p1,
						"Gain life & draw", 	ab2, 5);
	if (event == EVENT_CAN_ACTIVATE)
		return choice;

	else if (event == EVENT_ACTIVATE){
		switch (choice)
		  {
			case CHOICE_UNBLOCKABLE:
				generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_U(1), 0, NULL, NULL, 0, &t_is, 0);
				if(spell_fizzled != 1)
					instance->targets[4].player |= 1;	// Discourage reactivation while an unblockable activation is on the stack
				break;

			case CHOICE_DRAW:
				generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL, 0, &t_sw, 0);
				break;

			default: break;
		  }
	}
	else if (event == EVENT_RESOLVE_ACTIVATION){
		switch (choice)
		  {
			case CHOICE_UNBLOCKABLE:
				pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, 0, SP_KEYWORD_UNBLOCKABLE);
				break;

			case CHOICE_DRAW:
				gain_life(player, 1);
				draw_a_card(player);
				break;
		}
	}
	return 0;
}

	/*
	CARD_ID_LOCTHWAIN_GARGOYLE	20648
	Locthwain Gargoyle	|1
	Artifact Creature - Gargoyle 0/3
	|4: ~ gets +2/+0 and gains flying until end of turn.
	*/

	/*
	CARD_ID_LOCTHWAIN_PALADIN	20649
	Locthwain Paladin	|3|B
	Creature - Human Knight 3/2
	Menace (This creature can't be blocked except by two or more creatures.)
	Adamant - If at least three |Sblack mana was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_LONESOME_UNICORN	20650
	Lonesome Unicorn	|4|W
	Creature - Unicorn 3/3
	Vigilance
	*/

	/*
	CARD_ID_LOST_LEGION	20651 => 0x200ae58 card_horizon_scholar
	Lost Legion	|1|B|B
	Creature - Spirit Knight 2/3
	When ~ enters the battlefield, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.)
	*/

int card_lovestruck_beast(int player, int card, event_t event){
	/*
	CARD_ID_LOVESTRUCK_BEAST	20652
	Lovestruck Beast	|2|G
	Creature - Beast Noble 5/5
	~ can't attack unless you control a 1/1 creature.
	*/
	if( event == EVENT_ABILITIES ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.power = test.toughness = 1;
		if(!check_battlefield_for_special_card(player, card, player, 0, &test))
			cannot_attack(player, card, event);
	}
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 8, CARD_ID_HEARTS_DESIRE);
}

int card_lucky_clover(int player, int card, event_t event){
	/*
	CARD_ID_LUCKY_CLOVER	20653
	Lucky Clover	|2
	Artifact
	Whenever you cast an Adventure instant or sorcery spell, copy it. You may choose new targets for the copy.
	*/

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);
		test.subtype = SUBTYPE_ADVENTURE;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY )
		copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
	
	return 0;
}

	/*
	CARD_ID_MACE_OF_THE_VALIANT	20654
	Mace of the Valiant	|2|W
	Artifact - Equipment
	Equipped creature gets +1/+1 for each charge counter on ~ and has vigilance.
	Whenever a creature enters the battlefield under your control, put a charge counter on ~.
	Equip |3
	*/

	/*
	CARD_ID_MAD_RATTER	20655
	Mad Ratter	|3|R
	Creature - Goblin 1/2
	Whenever you draw your second card each turn, create two 1/1 |Sblack Rat creature tokens.
	*/

	/*
	CARD_ID_MALEVOLENT_NOBLE	20656
	Malevolent Noble	|1|B
	Creature - Human Noble 2/2
	|2, Sacrifice an artifact or another creature: Put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_MANTLE_OF_TIDES	20657
	Mantle of Tides	|U
	Artifact - Equipment
	Equipped creature gets +1/+2.
	Whenever you draw your second card each turn, attach ~ to target creature you control.
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_MARALEAF_PIXIE	20658 => 0x200e0ee card_generic_combat_1_mana_producing_creature
	Maraleaf Pixie	|G|U
	Creature - Faerie 2/2
	Flying
	|T: Add |G or |U.
	*/

	/*
	CARD_ID_MARALEAF_RIDER	20659
	Maraleaf Rider	|1|G
	Creature - Elf Knight 3/1
	Sacrifice a Food: Target creature blocks ~ this turn if able.
	*/

	/*
	CARD_ID_MEMORY_THEFT	20660
	Memory Theft	|2|B
	Sorcery
	Target opponent reveals their hand. You choose a nonland card from it. That player discards that card. You may put a card that has an Adventure that player owns from exile into that player's graveyard.
	*/

int card_merchant_of_the_vale(int player, int card, event_t event){
	/*
	CARD_ID_MERCHANT_OF_THE_VALE	20661
	Merchant of the Vale	|2|R
	Creature - Human Peasant 2/3
	|2|R, Discard a card: Draw a card.
	*/
	if( IS_GAA_EVENT(event)){
		if( event == EVENT_RESOLVE_ACTIVATION ){
			draw_cards(player, 1);
		}

		return generic_activated_ability(player, card, event, GAA_DISCARD, MANACOST_XR(2, 1), 0, NULL, NULL);
	}
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 7, CARD_ID_HAGGLE);
}

	/*
	CARD_ID_MERFOLK_SECRETKEEPER	20662
	Merfolk Secretkeeper	|U
	Creature - Merfolk Wizard 0/4
	*/

	/*
	CARD_ID_MESMERIC_GLARE	20663
	Mesmeric Glare	|2|U
	Instant - Adventure
	Counter target spell with converted mana cost 3 or less. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_MIDNIGHT_CLOCK	20664
	Midnight Clock	|2|U
	Artifact
	|T: Add |U.
	|2|U: Put an hour counter on ~.
	At the beginning of each upkeep, put an hour counter on ~.
	When the twelfth hour counter is put on ~, shuffle your hand and graveyard into your library, then draw seven cards. Exile ~.
	*/

int card_mirrormade(int player, int card, event_t event){
	/*
	CARD_ID_MIRRORMADE	20665
	Mirrormade	|1|U|U
	Enchantment
	You may have ~ enter the battlefield as a copy of any artifact or enchantment on the battlefield.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
	enters_the_battlefield_as_copy_of_any(player, card, event, &td, "TARGET_ARTIFACT_ENCHANTMENT");
	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_MISTFORD_RIVER_TURTLE	20666
	Mistford River Turtle	|3|U
	Creature - Turtle 1/5
	Whenever ~ attacks, another target attacking non-Human creature can't be blocked this turn.
	*/

	/*
	CARD_ID_MOONLIT_SCAVENGERS	20667
	Moonlit Scavengers	|5|U
	Creature - Merfolk Rogue 4/5
	When ~ enters the battlefield, if you control an artifact or enchantment, return target creature an opponent controls to its owner's hand.
	*/

int card_murderous_rider(int player, int card, event_t event){
	/*
	CARD_ID_MURDEROUS_RIDER	20668
	Murderous Rider	|1|B|B
	Creature - Zombie Knight 2/3
	Lifelink
	When ~ dies, put it on the bottom of its owner's library.
	*/
	lifelink(player, card, event);

	int owner, position;
	if (this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) && find_in_owners_graveyard(player, card, &owner, &position)){
		int iid = get_grave(owner)[position];
		obliterate_card_in_grave(owner, position);
		put_iid_under_the_first_x_cards_of_library(owner, iid, 500);
	}

	if( !IS_ADVENTURER_EVENT(player, card, event) )
		return 0;

	return generic_adventurer(player, card, event, 5, 10, CARD_ID_SWIFT_END);
}

	/*
	CARD_ID_MYSTERIOUS_PATHLIGHTER	20669
	Mysterious Pathlighter	|2|W
	Creature - Faerie 2/2
	Flying
	Each creature you control that has an Adventure enters the battlefield with an additional +1/+1 counter on it. (It doesn't need to have gone on the adventure first.)
	*/

int card_mystic_sanctuary(int player, int card, event_t event){
	/*
	CARD_ID_MYSTIC_SANCTUARY	20670
	Mystic Sanctuary	""
	Land - |H2Island
	(|T: Add |H|U.)
	~ enters the battlefield tapped unless you control three or more other |H1Islands.
	When ~ enters the battlefield untapped, you may put target instant or sorcery card from your graveyard on top of your library.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! check_state(player, card, STATE_TAPPED) ){
			int count = 0;
			int i;
			for(i=0; i<active_cards_count[player]; i++){
				if( in_play(player, i) && (has_subtype(player, i, get_hacked_subtype(player, card, SUBTYPE_ISLAND))) ){
					count++;
					if( count == 3 )
						break;
				}
			}
			if( count < 3 ){
				get_card_instance(player, card)->state |= STATE_TAPPED;	// avoid sending event
			}
			else{
				goto untapped;
			}
		}
		else{
			untapped:
			{
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_SPELL, "Select target instant or sorcery card.");
				if( new_special_count_grave(player, &this_test) && ! graveyard_has_shroud(player) ){
					new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_DECK, 0, AI_MAX_VALUE, &this_test);
				}
			}
		}
	}

	return mana_producer(player, card, event);
}

int card_mystical_dispute(int player, int card, event_t event){
	/*
	CARD_ID_MYSTICAL_DISPUTE	20671
	Mystical Dispute	|2|U
	Instant
	This spell costs |2 less to cast if it targets a |Sblue spell.
	Counter target spell unless its controller pays |3.
	*/
	if( event == EVENT_MODIFY_COST )
		if (card_on_stack_controller != -1)
			if( get_color(card_on_stack_controller, card_on_stack) & get_sleighted_color_test(player, card, COLOR_TEST_BLUE) )
				COST_COLORLESS -= 2;

	if( event == EVENT_RESOLVE_SPELL ){
		counterspell_resolve_unless_pay_x(player, card, NULL, 0, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_COUNTERSPELL, NULL, NULL, 1, NULL);
}

	/*
	CARD_ID_OAKEN_BOON	20672
	Oaken Boon	|3|G
	Sorcery - Adventure
	Put two +1/+1 counters on target creature. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_OAKHAME_ADVERSARY	20673
	Oakhame Adversary	|3|G
	Creature - Elf Warrior 2/3
	This spell costs |2 less to cast if an opponent controls a |Sgreen permanent.
	Deathtouch
	Whenever ~ deals combat damage to a player, draw a card.
	*/

	/*
	CARD_ID_OAKHAME_RANGER	20674
	Oakhame Ranger	|GW|GW|GW|GW
	Creature - Elf Knight 2/2
	|T: Creatures you control get +1/+1 until end of turn.
	*/

	/*
	CARD_ID_OATHSWORN_KNIGHT	20675
	Oathsworn Knight	|1|B|B
	Creature - Human Knight 0/0
	~ enters the battlefield with four +1/+1 counters on it.
	~ attacks each combat if able.
	If damage would be dealt to ~ while it has a +1/+1 counter on it, prevent that damage and remove a +1/+1 counter from it.
	*/

	/*
	CARD_ID_OGRE_ERRANT	20676
	Ogre Errant	|3|R
	Creature - Ogre Knight 3/4
	Whenever ~ attacks, another target attacking Knight gains menace until end of turn. (It can't be blocked except by two or more creatures.)
	*/

	/*
	CARD_ID_OKOS_ACCOMPLICES	20677 => 0x401000 vanilla
	Oko's Accomplices	|2|U
	Creature - Faerie 2/3
	Flying
	*/

	/*
	CARD_ID_OKOS_HOSPITALITY	20678
	Oko's Hospitality	|3|G|U
	Instant
	Creatures you control have base power and toughness 3/3 until end of turn. You may search your library and/or graveyard for a card named Oko, the Trickster, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

int card_oko_thief_of_crowns(int player, int card, event_t event){
	/*
	CARD_ID_OKO_THIEF_OF_CROWNS	20679
	Oko, Thief of Crowns	|1|G|U
	Legendary Planeswalker - Oko (4)
	+2: Create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	+1: Target artifact or creature loses all abilities and becomes a |Sgreen Elk creature with base power and toughness 3/3.
	-5: Exchange control of target artifact or creature you control and target creature an opponent controls with power 3 or less.
	*/

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_FOOD = 1,
		CHOICE_ELK,
		CHOICE_TRADE,
	};

	target_definition_t td_elk;
	default_target_definition(player, card, &td_elk, TYPE_ARTIFACT | TYPE_CREATURE);


	target_definition_t td_player;
	default_target_definition(player, card, &td_player, TYPE_ARTIFACT | TYPE_CREATURE);
	td_player.allowed_controller = player;

	target_definition_t td_opp;
	default_target_definition(player, card, &td_opp, TYPE_CREATURE);
	td_opp.allowed_controller = 1-player;
	td_opp.power_requirement = 3 | TARGET_PT_LESSER_OR_EQUAL;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Food", 	1, 												3, 	+2,
							"Elk", 		can_target(&td_elk), 							8, 	+1,
							"Trade", 	can_target(&td_player) && can_target(&td_opp), 	8, 	-5);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_ELK ){
			if( can_target(&td_elk) )
				new_pick_target(&td_elk, "PUTREFY", 0, 1);
		}

		if( choice == CHOICE_TRADE ){

			instance->number_of_targets = 0;
			if( new_pick_target(&td_player, "Select target artifact or creature you control.", 0, 1 | GS_LITERAL_PROMPT)
				&& new_pick_target(&td_opp, "Select target creature an opponent controls with power 3 or less.", 1, 1 | GS_LITERAL_PROMPT)
			){
				instance->number_of_targets = 2;
			}
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_FOOD )
			generate_token_by_id(player, card, CARD_ID_FOOD);

		if( choice == CHOICE_ELK && valid_target(&td_elk)){
			if( !is_what(instance->targets[0].player, instance->targets[0].card, TYPE_CREATURE) ){
				turn_into_creature(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, 0);
			}
			test_definition_t hc;
			default_test_definition(&hc, 0);
			hc.subtype = SUBTYPE_ELK;
			hc.power = hc.toughness = 3;
			humiliate_and_set_pt_abilities(player, card, instance->targets[0].player, instance->targets[0].card, HUMILIATE_SET_LEGACY, &hc);
		}

		if( choice == CHOICE_TRADE && valid_target(&td_player) && validate_target(player, card, &td_opp, 1) ){
		//	instance->number_of_targets = 2;
			exchange_control_of_target_permanents(instance->parent_controller, instance->parent_card,
													instance->targets[0].player, instance->targets[0].card,
													instance->targets[1].player, instance->targets[1].card);
			instance->number_of_targets = 0;
		}
	}

	return planeswalker(player, card, event, 4);
}

	/*
	CARD_ID_OKO_THE_TRICKSTER	20680
	Oko, the Trickster	|4|G|U
	Legendary Planeswalker - Oko (4)
	+1: Put two +1/+1 counters on up to one target creature you control.
	0: Until end of turn, ~ becomes a copy of target creature you control. Prevent all damage that would be dealt to him this turn.
	-7: Until end of turn, each creature you control has base power and toughness 10/10 and gains trample.
	*/

	/*
	CARD_ID_ON_ALERT	20681
	On Alert	|2|W
	Instant - Adventure
	Target creature gets +2/+2 until end of turn. Untap it. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_once_upon_a_time(int player, int card, event_t event){
	/*
	CARD_ID_ONCE_UPON_A_TIME	20682
	Once Upon a Time	|1|G
	Instant
	If this spell is the first spell you've cast this game, you may cast it without paying its mana cost.
	Look at the top five cards of your library. You may reveal a creature or land card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/
	if( event == EVENT_MODIFY_COST && get_trap_condition(player, TRAP_SPELL_COUNT) == 0 )
		null_casting_cost(player, card);

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE | TYPE_LAND, "Select a creature or land card.");
		reveal_top_cards_of_library_and_choose(player, card, player, 5, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/*
	CARD_ID_ONCE_AND_FUTURE	20683
	Once and Future	|3|G
	Instant
	Return target card from your graveyard to your hand. Put up to one other target card from your graveyard on top of your library. Exile ~.
	Adamant - If at least three |Sgreen mana was spent to cast this spell, instead return those cards to your hand and exile ~.
	*/

	/*
	CARD_ID_OPPORTUNISTIC_DRAGON	20684
	Opportunistic Dragon	|2|R|R
	Creature - Dragon 4/3
	Flying
	When ~ enters the battlefield, choose target Human or artifact an opponent controls. For as long as ~ remains on the battlefield, gain control of that permanent, it loses all abilities, and it can't attack or block.
	*/

int card_order_of_midnight(int player, int card, event_t event){
	/*
	CARD_ID_ORDER_OF_MIDNIGHT	20685
	Order of Midnight	|1|B
	Creature - Human Knight 2/2
	Flying
	~ can't block.
	*/
	cannot_block(player, card, event);
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 8, CARD_ID_ALTER_FATE);
}

	/*
	CARD_ID_OUTFLANK	20686
	Outflank	|W
	Instant
	~ deals damage to target attacking or blocking creature equal to the number of creatures you control.
	*/

	/*
	CARD_ID_OUTLAWS_MERRIMENT	20687
	Outlaws' Merriment	|1|R|W|W
	Enchantment
	At the beginning of your upkeep, choose one at random. Create a |Sred and |Swhite creature token with those characteristics.
	* 3/1 Human Warrior with trample and haste.
	* 2/1 Human Cleric with lifelink and haste.
	* 1/2 Human Rogue with haste and "When this creature enters the battlefield, it deals 1 damage to any target."
	*/

	/*
	CARD_ID_OUTMUSCLE	20688
	Outmuscle	|3|G
	Sorcery
	Put a +1/+1 counter on target creature you control, then it fights target creature you don't control. (Each deals damage equal to its power to the other.)
	Adamant - If at least three |Sgreen mana was spent to cast this spell, the creature you control gains indestructible until end of turn.
	*/

	/*
	CARD_ID_OVERWHELMED_APPRENTICE	20689
	Overwhelmed Apprentice	|U
	Creature - Human Wizard 1/2
	When ~ enters the battlefield, each opponent puts the top two cards of their library into their graveyard. Then you scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.)
	*/

int card_petty_theft(int player, int card, event_t event){
	/*
	CARD_ID_PETTY_THEFT	20690
	Petty Theft	|1|U
	Instant - Adventure
	Return target nonland permanent an opponent controls to its owner's hand.
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT);
	td.illegal_type = TYPE_LAND;
	td.allowed_controller =  td.preferred_controller = 1-player;

	card_instance_t *instance= get_card_instance(player, card);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target nonland permanent.", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}

	return adventure(player, card, event, CARD_ID_BRAZEN_BORROWER);
}
	/*
	CARD_ID_PIPER_OF_THE_SWARM	20691
	Piper of the Swarm	|1|B
	Creature - Human Warlock 1/3
	Rats you control have menace.
	|1|B, |T: Create a 1/1 |Sblack Rat creature token.
	|2|B|B, |T, Sacrifice three Rats: Gain control of target creature.
	*/

	/*
	CARD_ID_PRIZED_GRIFFIN	20692 => 0x401000 vanilla
	Prized Griffin	|4|W
	Creature - Griffin 3/4
	Flying
	*/

int card_profane_insight(int player, int card, event_t event){
	/*
	CARD_ID_PROFANE_INSIGHT	20693
	Profane Insight	|2|B
	Instant - Adventure
	You draw a card and you lose 1 life. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return basic_spell(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		draw_a_card(player);
		lose_life(player, 1);
	}
	return adventure(player, card, event, CARD_ID_FOULMIRE_KNIGHT);
}

	/*
	CARD_ID_PROPHET_OF_THE_PEAK	20694 => 0x200ae58 card_horizon_scholar
	Prophet of the Peak	|6
	Artifact Creature - Cat 5/5
	When ~ enters the battlefield, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.)
	*/

	/*
	CARD_ID_QUEEN_OF_ICE	20695 -> Orochi Ranger
	Queen of Ice	|2|U
	Creature - Human Noble Wizard 2/3
	Whenever ~ deals combat damage to a creature, tap that creature. It doesn't untap during its controller's next untap step.
	*/

int card_questing_beast(int player, int card, event_t event){
	/*
	CARD_ID_QUESTING_BEAST	20696
	Questing Beast	|2|G|G
	Legendary Creature - Beast 4/4
	Vigilance, deathtouch, haste
	~ can't be blocked by creatures with power 2 or less.
	Combat damage that would be dealt by creatures you control can't be prevented.
	Whenever ~ deals combat damage to an opponent, it deals that much damage to target planeswalker that player controls.
	*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	deathtouch(player, card, event);
	haste(player, card, event);
	if( ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_BLOCK_LEGALITY && attacking_card_controller == player && attacking_card == card ){
			if( get_power(affected_card_controller, affected_card) <= 2 ){
				event_result = 1;
			}
		}
	}
	if( (event == EVENT_PREVENT_DAMAGE || event == EVENT_CHECK_DAMAGE_PREVENTABILITY) ){
		card_instance_t *source = get_card_instance(affected_card_controller, affected_card);
		if( damage_card == source->internal_card_id && source->damage_source_player == player && source->token_status & (STATUS_COMBAT_DAMAGE|STATUS_FIRST_STRIKE_DAMAGE) ){
			state_untargettable(affected_card_controller, affected_card, 1);
		}
	}
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_REPORT_DAMAGE_DEALT) ){
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		int damages[2] = { BYTE0(instance->targets[16].player), BYTE1(instance->targets[16].player) };
		instance->targets[1].player = instance->targets[16].player = 0;
		target_definition_t td;
		default_target_definition(player, card, &td, TARGET_TYPE_PLANESWALKER);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;
		if( times_damaged[1-player] ){
			if( can_target(&td) && new_pick_target(&td, "Select target planeswalker an opponent controls.", 0, GS_LITERAL_PROMPT) ){
				damage_target0(player, card, damages[1-player]);
				instance->number_of_targets = 0;
			}
			times_damaged[1-player]--;
		}
	}
	return 0;
}

	/*
	CARD_ID_RAGE_OF_WINTER	20697
	Rage of Winter	|1|U
	Sorcery - Adventure
	Tap target creature. It doesn't untap during its controller's next untap step. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_RAGING_REDCAP	20698 => 0x401000 vanilla
	Raging Redcap	|2|R
	Creature - Goblin Knight 1/2
	Double strike
	*/

	/*
	CARD_ID_RALLY_FOR_THE_THRONE	20699
	Rally for the Throne	|2|W
	Instant
	Create two 1/1 |Swhite Human creature tokens.
	Adamant - If at least three |Swhite mana was spent to cast this spell, you gain 1 life for each creature you control.
	*/

	/*
	CARD_ID_RAMPART_SMASHER	20700
	Rampart Smasher	|RG|RG|RG|RG
	Creature - Giant 5/5
	~ can't be blocked by Knights or Walls.
	*/

int card_rankle_master_of_pranks(int player, int card, event_t event){
	/*
	CARD_ID_RANKLE_MASTER_OF_PRANKS	20701
	Rankle, Master of Pranks	|2|B|B
	Legendary Creature - Faerie Rogue 3/3
	Flying, haste
	Whenever ~ deals combat damage to a player, choose any number -
	* Each player discards a card.
	* Each player loses 1 life and draws a card.
	* Each player sacrifices a creature.
	*/
	check_legend_rule(player, card, event);
	haste(player, card, event);

	if(IS_DDBM_EVENT(event)){

		int result = whenever_i_deal_damage_to_a_player(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRIGGER_OPTIONAL);
		if( result ){
			int amount = BYTE0(result) + BYTE1(result);
			while(amount){
				int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM,
									"Discard",			1,	5,
									"Draw & lose 1",	1,	5,
									"Sacrifice",		1,	5,
									"Discard & Draw",	1,	5,
									"Discard & Sac",	1,	5,
									"Draw & Sac",		1,	5,
									"All three",		1,	5);

				//make the bits line up
				if(choice == 3)
					choice++;
				else if(choice == 4)
					choice--;

				// For each chosen mode, perform that mode in its entirety before continuing on to the next chosen mode in the order printed. (2019-10-04)
				if( choice & 1 ){
					APNAP(p, {discard(p, 0, player);};);
				}
				if( choice & 2 ){
					APNAP(p, {lose_life(p, 1); draw_a_card(p);};);
				}
				if( choice & 4 ){
					test_definition_t test;
					new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
					APNAP(p, { new_sacrifice(player, card, p, SAC_CAUSED | SAC_NO_CANCEL, &test); };);
				}
				amount--;
			}
		}
	}
	return 0;
}

int card_realm_cloaked_giant(int player, int card, event_t event){
	/*
	CARD_ID_REALM_CLOAKED_GIANT	20702
	Realm-Cloaked Giant	|5|W|W
	Creature - Giant 7/7
	Vigilance
	*/
	vigilance(player, card, event);
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 5, 8, CARD_ID_CAST_OFF);
}

	/*
	CARD_ID_REAPER_OF_NIGHT	20703
	Reaper of Night	|5|B|B
	Creature - Specter 4/5
	Whenever ~ attacks, if defending player has two or fewer cards in hand, it gains flying until end of turn.
	*/

int card_redcap_melee(int player, int card, event_t event){
	/*
	CARD_ID_REDCAP_MELEE	20704	// also for zendikar_rising.c::card_thundering_rebuke()
	Redcap Melee	|R
	Instant
	~ deals 4 damage to target creature or planeswalker. If a non|Sred permanent is dealt damage this way, you sacrifice a land.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int dmg = damage_target0(player, card, 4);
			get_card_instance(player, dmg)->targets[10].card = CARD_ID_REDCAP_MELEE;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
}

	/*
	CARD_ID_REDCAP_RAIDERS	20705
	Redcap Raiders	|2|R
	Creature - Goblin Warrior 3/2
	Whenever ~ attacks, you may tap an untapped non-Human creature you control. If you do, ~ gets +1/+1 and gains trample until end of turn.
	*/

	/*
	CARD_ID_RESOLUTE_RIDER	20706
	Resolute Rider	|WB|WB|WB|WB
	Creature - Human Knight 4/2
	|WB|WB: ~ gains lifelink until end of turn.
	|WB|WB|WB: ~ gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.)
	*/

	/*
	CARD_ID_RETURN_OF_THE_WILDSPEAKER	20707
	Return of the Wildspeaker	|4|G
	Instant
	Choose one -
	* Draw cards equal to the greatest power among non-Human creatures you control.
	* Non-Human creatures you control get +3/+3 until end of turn.
	*/

	/*
	CARD_ID_REVENGE_OF_RAVENS	20708
	Revenge of Ravens	|3|B
	Enchantment
	Whenever a creature attacks you or a planeswalker you control, that creature's controller loses 1 life and you gain 1 life.
	*/

	/*
	CARD_ID_RIDER_IN_NEED	20709
	Rider in Need	|2|W
	Sorcery - Adventure
	Create a 2/2 |Swhite Knight creature token with vigilance. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_rimrock_knight(int player, int card, event_t event){
	/*
	CARD_ID_RIMROCK_KNIGHT	20710
	Rimrock Knight	|1|R
	Creature - Dwarf Knight 3/1
	~ can't block.
	*/
	cannot_block(player, card, event);
	if(!IS_ADVENTURER_EVENT(player, card, event))
		return 0;
	return generic_adventurer(player, card, event, 3, 5, CARD_ID_BOULDER_RUSH);
}

int card_robber_of_the_rich(int player, int card, event_t event){
	/*
	CARD_ID_ROBBER_OF_THE_RICH	20711
	Robber of the Rich	|1|R
	Creature - Human Archer Rogue 2/2
	Reach, haste
	Whenever ~ attacks, if defending player has more cards in hand than you, exile the top card of their library. During any turn you attacked with a Rogue, you may cast that card and you may spend mana as though it were mana of any color to cast that spell.
	*/
	haste(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		if(hand_count[1-current_turn] > hand_count[current_turn]){
			int iid = deck_ptr[1-current_turn][0];
			if( iid != -1 && !(cards_data[iid].type & TYPE_LAND))
			{
				rfg_top_card_of_deck(1-current_turn);
				create_may_play_card_from_exile_effect(player, card, 1-current_turn, cards_data[iid].id, MPCFE_FOR_CMC | MPCFE_ATTACK_WITH_ROGUE);
			}
		}
	}
	return 0;
}

	/*
	CARD_ID_ROSETHORN_ACOLYTE	20712
	Rosethorn Acolyte	|2|G
	Creature - Elf Druid 2/3
	|T: Add one mana of any color.
	*/

	/*
	CARD_ID_ROSETHORN_HALBERD	20713
	Rosethorn Halberd	|G
	Artifact - Equipment
	When ~ enters the battlefield, attach it to target non-Human creature you control.
	Equipped creature gets +2/+1.
	Equip |5 (|5: Attach to target creature you control. Equip only as a sorcery.)
	*/

int card_roving_keep(int player, int card, event_t event){
	/*
	CARD_ID_ROVING_KEEP	20714
	Roving Keep	|7
	Artifact Creature - Wall 5/7
	Defender
	|7: ~ gets +2/+0 and gains trample until end of turn. It can attack this turn as though it didn't have defender.
	*/
	if (event == EVENT_RESOLVE_ACTIVATION){
		card_instance_t* inst = get_card_instance(player, card);
		if (in_play(inst->parent_controller, inst->parent_card)){
			pump_ability_until_eot(player, card, inst->parent_controller, inst->parent_card,
								   2,0, KEYWORD_TRAMPLE, SP_KEYWORD_0);
			int leg = create_targetted_legacy_effect(player, card, effect_defender_can_attack_until_eot,
													 inst->parent_controller, inst->parent_card);
			get_card_instance(player, leg)->token_status = STATUS_INVISIBLE_FX;
		}
	}

	if (event == EVENT_POW_BOOST || (event == EVENT_CHECK_ABILITIES && affect_me(player, card))){
		return generic_shade(player, card, event, 0, MANACOST_X(7), 2,0, KEYWORD_TRAMPLE, SP_KEYWORD_0);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_X(7), 0, NULL, NULL);
}

	/*
	CARD_ID_ROWANS_BATTLEGUARD	20715
	Rowan's Battleguard	|3|R
	Creature - Human Knight 3/3
	First strike
	As long as you control a Rowan planeswalker, ~ gets +3/+0.
	*/

	/*
	CARD_ID_ROWANS_STALWARTS	20716
	Rowan's Stalwarts	|4|R
	Creature - Human Knight 5/2
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Rowan, Fearless Sparkmage, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_ROWAN_FEARLESS_SPARKMAGE	20717
	Rowan, Fearless Sparkmage	|3|R|R
	Legendary Planeswalker - Rowan (5)
	+1: Up to one target creature gets +3/+0 and gains first strike until end of turn.
	-2: ~ deals 1 damage to each of up to two target creatures. Those creatures can't block this turn.
	-9: Gain control of all creatures until end of turn. Untap them. They gain haste until end of turn.
	*/

	/*
	CARD_ID_RUN_AWAY_TOGETHER	20718
	Run Away Together	|1|U
	Instant
	Choose two target creatures controlled by different players. Return those creatures to their owners' hands.
	*/

	/*
	CARD_ID_SAGE_OF_THE_FALLS	20719
	Sage of the Falls	|4|U
	Creature - Merfolk Wizard 2/5
	Whenever ~ or another non-Human creature enters the battlefield under your control, you may draw a card. If you do, discard a card.
	*/

	/*
	CARD_ID_SAVVY_HUNTER	20720
	Savvy Hunter	|1|B|G
	Creature - Human Warrior 3/3
	Whenever ~ attacks or blocks, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	Sacrifice two Foods: Draw a card.
	*/

	/*
	CARD_ID_SCALDING_CAULDRON	20721
	Scalding Cauldron	|1
	Artifact
	|3, |T, Sacrifice ~: It deals 3 damage to target creature.
	*/

	/*
	CARD_ID_SCORCHING_DRAGONFIRE	20722
	Scorching Dragonfire	|1|R
	Instant
	~ deals 3 damage to target creature or planeswalker. If that creature or planeswalker would die this turn, exile it instead.
	*/

	/*
	CARD_ID_SEARING_BARRAGE	20723
	Searing Barrage	|4|R
	Instant
	~ deals 5 damage to target creature.
	Adamant - If at least three |Sred mana was spent to cast this spell, ~ deals 3 damage to that creature's controller.
	*/

	/*
	CARD_ID_SEASONAL_RITUAL	20724
	Seasonal Ritual	|G
	Sorcery - Adventure
	Add one mana of any color. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_SEVEN_DWARVES	20725
	Seven Dwarves	|1|R
	Creature - Dwarf 2/2
	~ gets +1/+1 for each other creature named ~ you control.
	A deck can have up to seven cards named ~.
	*/

	/*
	CARD_ID_SHAMBLING_SUIT	20726
	Shambling Suit	|3
	Artifact Creature - Construct 100/3
	~'s power is equal to the number of artifacts and/or enchantments you control.
	*/

	/*
	CARD_ID_SHEPHERD_OF_THE_FLOCK	20727
	Shepherd of the Flock	|1|W
	Creature - Human Peasant 3/1
	*/

	/*
	CARD_ID_SHIELDS_MIGHT	20728
	Shield's Might	|1|G
	Instant - Adventure
	Target creature gets +2/+2 until end of turn. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_SHIMMER_DRAGON	20729
	Shimmer Dragon	|4|U|U
	Creature - Dragon 5/6
	Flying
	As long as you control four or more artifacts, ~ has hexproof.
	Tap two untapped artifacts you control: Draw a card.
	*/

	/*
	CARD_ID_SHINECHASER	20730
	Shinechaser	|1|W|U
	Creature - Faerie 1/1
	Flying, vigilance
	~ gets +1/+1 as long as you control an artifact.
	~ gets +1/+1 as long as you control an enchantment.
	*/

	/*
	CARD_ID_SHINING_ARMOR	20731
	Shining Armor	|1|W
	Artifact - Equipment
	Flash
	When ~ enters the battlefield, attach it to target Knight you control.
	Equipped creature gets +0/+2 and has vigilance.
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_SIGNPOST_SCARECROW	20732
	Signpost Scarecrow	|4
	Artifact Creature - Scarecrow 2/4
	Vigilance
	|2: Add one mana of any color.
	*/

	/*
	CARD_ID_SILVERFLAME_RITUAL	20733
	Silverflame Ritual	|3|W
	Sorcery
	Put a +1/+1 counter on each creature you control.
	Adamant - If at least three |Swhite mana was spent to cast this spell, creatures you control gain vigilance until end of turn.
	*/

	/*
	CARD_ID_SILVERFLAME_SQUIRE	20734
	Silverflame Squire	|1|W
	Creature - Human Soldier 2/1
	*/

	/*
	CARD_ID_SILVERWING_SQUADRON	20735
	Silverwing Squadron	|5|W
	Creature - Human Knight 100/100
	Flying, vigilance
	~'s power and toughness are each equal to the number of creatures you control.
	Whenever ~ attacks, create a number of 2/2 |Swhite Knight creature tokens with vigilance equal to the number of opponents you have.
	*/

	/*
	CARD_ID_SKULLKNOCKER_OGRE	20736
	Skullknocker Ogre	|3|R
	Creature - Ogre 4/3
	Whenever ~ deals damage to an opponent, that player discards a card at random. If the player does, they draw a card.
	*/

	/*
	CARD_ID_SLAYING_FIRE	20737
	Slaying Fire	|2|R
	Instant
	~ deals 3 damage to any target.
	Adamant - If at least three |Sred mana was spent to cast this spell, it deals 4 damage instead.
	*/

	/*
	CARD_ID_SMITTEN_SWORDMASTER	20738
	Smitten Swordmaster	|1|B
	Creature - Human Knight 2/1
	Lifelink
	*/

	/*
	CARD_ID_SO_TINY	20739
	So Tiny	|U
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature gets -2/-0. It gets -6/-0 instead as long as its controller has seven or more cards in their graveyard.
	*/

	/*
	CARD_ID_SORCERERS_BROOM	20740
	Sorcerer's Broom	|2
	Artifact Creature - Spirit 2/1
	Whenever you sacrifice another permanent, you may pay |3. If you do, create a token that's a copy of ~.
	*/

int card_specters_shriek(int player, int card, event_t event){
	/*
	CARD_ID_SPECTERS_SHRIEK	20741
	Specter's Shriek	|B
	Sorcery
	Target opponent reveals their hand. You may choose a nonland card from it. If you do, that player exiles that card. If a non|Sblack card is exiled this way, exile a card from your hand.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			int result = -1, discard = 0;
			if( hand_count[instance->targets[0].player] ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_LAND, "Opponent's hand: Select a card to exile.");
				this_test.type_flag = 1;
				result = new_global_tutor(player, instance->targets[0].player, TUTOR_FROM_HAND, TUTOR_RFG, 0, AI_MAX_VALUE, &this_test);
				if( result > -1 )
					discard = !(get_color_by_internal_id(instance->targets[0].player, get_internal_card_id_from_csv_id(result)) & get_sleighted_color_test(player, card, COLOR_TEST_BLACK));
			}
			if( discard && hand_count[player] ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_ANY, "Your hand: Select a card to exile.");
				new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_RFG, 1, AI_MIN_VALUE, &test);
			}
			else {
				spell_fizzled = 1;
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_ONLY_TARGET_OPPONENT, &td, NULL, 1, NULL);
}

	/*
	CARD_ID_SPINNING_WHEEL	20742
	Spinning Wheel	|3
	Artifact
	|T: Add one mana of any color.
	|5, |T: Tap target creature.
	*/

	/*
	CARD_ID_STEELBANE_HYDRA	20743
	Steelbane Hydra	|X|G|G
	Creature - Turtle Hydra 0/0
	~ enters the battlefield with X +1/+1 counters on it.
	|2|G, Remove a +1/+1 counter from ~: Destroy target artifact or enchantment.
	*/

int card_steelclaw_lance(int player, int card, event_t event){
	/*
	CARD_ID_STEELCLAW_LANCE	20744
	Steelclaw Lance	|B|R
	Artifact - Equipment
	Equipped creature gets +2/+2.
	Equip Knight |1
	Equip |3
	*/
	card_instance_t* instance = get_card_instance(player, card);
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) && affect_me(instance->damage_target_player, instance->damage_target_card) && is_equipping(player, card) ){
		event_result += 2;
	}
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.required_subtype = SUBTYPE_KNIGHT;
	td1.allowed_controller = player;
	td1.preferred_controller = player;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(3), 0, &td, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(1), 0, &td1, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td, NULL) && can_sorcery_be_played(player, event);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(1), 0, &td1, NULL) && can_sorcery_be_played(player, event);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Normal equip", 	ab1, 1,
							"Knight equip", 	ab2, 5);
		if( ! choice ){
			cancel = 1;
			return 0;
		}

		if( choice == 1 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td, "Select target creature you control.");
		}

		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(1), 0, &td1, "Select target Knight you control.");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( (instance->info_slot == 1 && validate_target(player, card, &td, 0)) || (instance->info_slot == 2 && validate_target(player, card, &td1, 0)) ){
			equip_target_creature(instance->parent_controller, instance->parent_card, instance->targets[0].player, instance->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td, "Select target creature you control.");
}

	/*
	CARD_ID_STEELGAZE_GRIFFIN	20745
	Steelgaze Griffin	|4|U
	Creature - Griffin 2/4
	Flying
	Whenever you draw your second card each turn, ~ gets +2/+0 until end of turn.
	*/

	/*
	CARD_ID_STOLEN_BY_THE_FAE	20746
	Stolen by the Fae	|X|U|U
	Sorcery
	Return target creature with converted mana cost X to its owner's hand. You create X 1/1 |Sblue Faerie creature tokens with flying.
	*/

int card_stomp(int player, int card, event_t event){
	/*
	CARD_ID_STOMP	20747
	Stomp	|1|R
	Instant - Adventure
	Damage can't be prevented this turn. ~ deals 2 damage to any target.
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			damage_cannot_be_prevented_until_eot(player, card);
			damage_target0(player, card, 2);
		}
	}
	return adventure(player, card, event, CARD_ID_BONECRUSHER_GIANT);
}

int card_stonecoil_serpent(int player, int card, event_t event){
	/*
	CARD_ID_STONECOIL_SERPENT	20748
	Stonecoil Serpent	|X
	Artifact Creature - Snake 0/0
	Reach, trample, protection from multicolored
	~ enters the battlefield with X +1/+1 counters on it.
	*/
	protection_from_multicolored(player, card, event);

	card_instance_t* inst = get_card_instance(player, card);

	if (event == EVENT_CAST_SPELL && affect_me(player, card)){
		set_special_flags2(player, card, SF2_X_SPELL);
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			inst->info_slot = 0;
		}
		if (played_for_free(player, card) || is_token(player, card))
			inst->info_slot = 0;
		else{
			charge_mana(player, COLOR_COLORLESS, -1);
			set_x_for_x_spells(player, card, event, x_value);
		}
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, inst->info_slot);

	return 0;
}

int card_stormfist_crusader(int player, int card, event_t event){
	/*
	CARD_ID_STORMFIST_CRUSADER	20749
	Stormfist Crusader	|B|R
	Creature - Human Knight 2/2
	Menace
	At the beginning of your upkeep, each player draws a card and loses 1 life.
	*/
	menace(player, card, event);
	upkeep_trigger_ability(player, card, event, player);
	if( event == EVENT_UPKEEP_TRIGGER_ABILITY )
		APNAP(p, {draw_a_card(p); lose_life(p, 1);};);
	return 0;
}

	/*
	CARD_ID_SUNDERING_STROKE	20750
	Sundering Stroke	|6|R
	Sorcery
	~ deals 7 damage divided as you choose among one, two, or three targets. If at least seven |Sred mana was spent to cast this spell, instead ~ deals 7 damage to each of those permanents and/or players.
	*/

int card_swift_end(int player, int card, event_t event){
	/*
	CARD_ID_SWIFT_END	20751
	Swift End	|1|B|B
	Instant - Adventure
	Destroy target creature or planeswalker. You lose 2 life. (Then exile this card. You may cast the creature later from exile.)
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);
	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td)){
			card_instance_t* inst = get_card_instance(player, card);
			kill_card(inst->targets[0].player, inst->targets[0].card, KILL_DESTROY);
			lose_life(player, 2);
		}
	}
	return adventure(player, card, event, CARD_ID_MURDEROUS_RIDER);
}

int card_syr_alin_the_lions_claw(int player, int card, event_t event){
	/*
	CARD_ID_SYR_ALIN_THE_LIONS_CLAW	20752
	Syr Alin, the Lion's Claw	|3|W|W
	Legendary Creature - Human Knight 4/4
	First strike
	Whenever ~ attacks, other creatures you control get +1/+1 until end of turn.
	*/
	check_legend_rule(player, card, event);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "");
		test.not_me = 1;
		pump_creatures_until_eot(player, card, player, 0, 1,1, 0,0, &test);
	}
	return 0;
}

int card_syr_carah_the_bold(int player, int card, event_t event){
	/*
	CARD_ID_SYR_CARAH_THE_BOLD	20753
	Syr Carah, the Bold	|3|R|R
	Legendary Creature - Human Knight 3/3
	Whenever ~ or an instant or sorcery spell you control deals damage to a player, exile the top card of your library. You may play that card this turn.
	|T: ~ Carah deals 1 damage to any target.
	*/
	card_instance_t* damage = damage_being_dealt(event);
	if (damage
	  && damage->damage_source_player == player
	  && ((damage->targets[3].player & (TYPE_INSTANT|TYPE_SORCERY)) || damage->damage_source_card == card)
	  && damage->damage_target_card == -1 && !damage_is_to_planeswalker(damage)){
		card_instance_t* instance = get_card_instance(player, card);
		instance->number_of_targets = 0;
		if( instance->info_slot < 10 )
			instance->targets[instance->info_slot++].card = damage->info_slot;
	}

	if( trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && reason_for_trigger_controller == player ){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->info_slot <= 0)
			return 0;

		if (event == EVENT_TRIGGER)
			event_result |= RESOLVE_TRIGGER_MANDATORY;

		if (event == EVENT_RESOLVE_TRIGGER){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.allowed_controller = 1-player;
			td.allow_cancel = 0;

			int amts[10];

			instance->number_of_targets = 0;
			int i;
			for (i = 0; i < instance->info_slot && can_target(&td); ++i){
				int amt = instance->targets[i].card;

				char prompt[200];
				if (ai_is_speculating == 1)
					prompt[0] = 0;
				else{
					load_text(0, "TARGET_CREATURE_OPPONENT_CONTROLS");
					scnprintf(prompt, 200, "%s %s (%d): %s", gs_prompt_action_2 /*PROMPT_ACTION[2]*/, cards_ptr[get_id(player, card)]->full_name, amt, text_lines[0]);
				}

				if (pick_next_target_noload(&td, prompt))
					amts[instance->number_of_targets - 1] = amt;
			}

			instance->info_slot = 0;

			for (i = 0; i < instance->number_of_targets; ++i)
				damage_creature(instance->targets[i].player, instance->targets[i].card, amts[i], player, card);
		}
	}
	return 0;
}

	/*
	CARD_ID_SYR_ELENORA_THE_DISCERNING	20754
	Syr Elenora, the Discerning	|3|U|U
	Legendary Creature - Human Knight 100/4
	~'s power is equal to the number of cards in your hand.
	When ~ Elenora enters the battlefield, draw a card.
	Spells your opponents cast that target ~ Elenora cost |2 more to cast.
	*/

int card_syr_faren_the_hengehammer(int player, int card, event_t event){
	/*
	CARD_ID_SYR_FAREN_THE_HENGEHAMMER	20755
	Syr Faren, the Hengehammer	|G|G
	Legendary Creature - Human Knight 2/2
	Whenever ~ attacks, another target attacking creature gets +X/+X until end of turn, where X is ~ Faren's power.
	*/
	check_legend_rule(player, card, event);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allow_cancel = 0;
		td.required_state = TARGET_STATE_ATTACKING;
		td.special = TARGET_SPECIAL_NOT_ME;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select another target attacking creature.", 0, GS_LITERAL_PROMPT) ){
			int pump = get_power(player, card);
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, pump, pump);
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

	/*
	CARD_ID_SYR_GWYN_HERO_OF_ASHVALE	20756
	Syr Gwyn, Hero of Ashvale	|3|R|W|B
	Legendary Creature - Human Knight 5/5
	Vigilance, menace
	Whenever an equipped creature you control attacks, you draw a card and you lose 1 life.
	Equipment you control have equip Knight |0.
	*/

int card_syr_konrad_the_grim(int player, int card, event_t event){
	/*
	CARD_ID_SYR_KONRAD_THE_GRIM	20757
	Syr Konrad, the Grim	|3|B|B
	Legendary Creature - Human Knight 5/4
	Whenever another creature dies, or a creature card is put into a graveyard from anywhere other than the battlefield, or a creature card leaves your graveyard, ~ deals 1 damage to each opponent.
	|1|B: Each player puts the top card of their library into their graveyard.
	*/
	check_legend_rule(player, card, event);
	if( in_play(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
/*
		card_instance_t* instance = get_card_instance(player, card);

		if( event == EVENT_GRAVEYARD_FROM_PLAY ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.not_me = 1;
			count_for_gfp_ability(player, card, event, ANYBODY, 0, &this_test);
		}

		if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player)) ){
			int amount = instance->targets[11].card;
			damage_player(1-player, amount, player, card);
			instance->targets[11].card = 0;
		}
*/
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;

		int result = whenever_type_is_put_into_graveyard_from_anywhere(player, card, event, player, 0, &this_test);
		if( result ){
			int num = MAX(0, BYTE0(result));
			for (; num > 0; --num){	// so things triggering see multiple instances
				damage_player(1-player, 1, player, card);
			}
		}


		if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player ){
			if( BYTE2(event_result) > 0 ){
				damage_player(1-player, HIWORD(event_result), player, card);
			}
		}
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION )
		APNAP(p, {mill(p, 1);};);

	return generic_activated_ability(player, card, event, 0, MANACOST_XB(1, 1), 0, NULL, NULL);
}

	/*
	CARD_ID_TALL_AS_A_BEANSTALK	20758
	Tall as a Beanstalk	|3|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +3/+3, has reach, and is a Giant in addition to its other types.
	*/

	/*
	CARD_ID_TASTE_OF_DEATH	20759
	Taste of Death	|4|B|B
	Sorcery
	Each player sacrifices three creatures. You create three Food tokens. (They're artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

int card_tempting_witch(int player, int card, event_t event){
	/*
	CARD_ID_TEMPTING_WITCH	20760
	Tempting Witch	|2|B
	Creature - Human Warlock 1/3
	When ~ enters the battlefield, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	|2, |T, Sacrifice a Food: Target player loses 3 life.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if (event == EVENT_ETB_ABILITY){
		generate_token_by_id(player, card, CARD_ID_FOOD);
	}

	if (!IS_GAA_EVENT(event)){
		return 0;
    }

    target_definition_t td;
    default_target_definition(player, card, &td, TYPE_NONE);
	td.zone = TARGET_ZONE_PLAYERS;

    test_definition_t test;
    new_default_test_definition(&test, TYPE_PERMANENT, "Select a Food.");
    test.subtype = SUBTYPE_FOOD;

    if (event == EVENT_RESOLVE_ACTIVATION && valid_target(&td)){
		lose_life(get_card_instance(player, card)->targets[0].player, 3);
    }

    return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET,
															MANACOST_X(2), 0, &td, "TARGET_PLAYER", 0, &test, 0);
}

int card_the_cauldron_of_eternity(int player, int card, event_t event){
	/*
	CARD_ID_THE_CAULDRON_OF_ETERNITY	20761
	The Cauldron of Eternity	|10|B|B
	Legendary Artifact
	This spell costs |2 less to cast for each creature card in your graveyard.
	Whenever a creature you control dies, put it on the bottom of its owner's library.
	|2|B, |T, Pay 2 life: Return target creature card from your graveyard to the battlefield. Activate this ability only any time you could cast a sorcery.
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= 2*count_graveyard_by_type(player, TYPE_CREATURE);

	if( event == EVENT_GRAVEYARD_FROM_PLAY || trigger_condition == TRIGGER_GRAVEYARD_FROM_PLAY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		int num = store_and_trigger_graveyard_from_play(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test, player, card);
		if (num > 11)
			num = 11;
		int i, owner, position;
		card_instance_t* instance = get_card_instance(player, card);
		for (i = 0; i < 10; ++i)
			if (i < num && instance->targets[i].player != -1){
				if(find_in_owners_graveyard(instance->targets[i].player, instance->targets[i].card, &owner, &position))
				from_graveyard_to_deck(owner, position, 2);
				instance->targets[i].player = instance->targets[i].card = -1;
			}
	}
	if(!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
	}

	return generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED | GAA_CAN_SORCERY_BE_PLAYED, MANACOST_XB(2,1), 2, NULL, NULL,
															0, &test, GS_GRAVE_RECYCLER);
}

int card_the_circle_of_loyalty(int player, int card, event_t event){
	/*
	CARD_ID_THE_CIRCLE_OF_LOYALTY	20762
	The Circle of Loyalty	|4|W|W
	Legendary Artifact
	This spell costs |1 less to cast for each Knight you control.
	Creatures you control get +1/+1.
	Whenever you cast a legendary spell, create a 2/2 |Swhite Knight creature token with vigilance.
	|3|W, |T: Create a 2/2 |Swhite Knight creature token with vigilance.
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_subtype(player, -1, SUBTYPE_KNIGHT);

	boost_creature_type(player, card, event, -1, 1, 1, 0, BCT_CONTROLLER_ONLY);

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.subtype = SUBTYPE_LEGEND;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_KNIGHT, &token);
		token.s_key_plus = SP_KEYWORD_VIGILANCE;
		generate_token(&token);
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_KNIGHT, &token);
		token.s_key_plus = SP_KEYWORD_VIGILANCE;
		generate_token(&token);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(3, 1), 0, NULL, NULL);
}

int card_the_great_henge(int player, int card, event_t event){
	/*
	CARD_ID_THE_GREAT_HENGE	20763
	The Great Henge	|7|G|G
	Legendary Artifact
	This spell costs |X less to cast, where X is the greatest power among creatures you control.
	|T: Add |G|G. You gain 2 life.
	Whenever a nontoken creature enters the battlefield under your control, put a +1/+1 counter on it and draw a card.
	*/
	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= get_highest_power(player);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = F1_NO_TOKEN;
		this_test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		add_1_1_counter(player, card, trigger_cause_controller, trigger_cause);
		draw_a_card(player);
	}
	if( event == EVENT_ACTIVATE )
		gain_life(player, 2);

	return artifact_mana_all_one_color(player, card, event, 2, 0);
}

int card_the_magic_mirror(int player, int card, event_t event){
	/*
	CARD_ID_THE_MAGIC_MIRROR	20764
	The Magic Mirror	|6|U|U|U
	Legendary Artifact
	This spell costs |1 less to cast for each instant and sorcery card in your graveyard.
	You have no maximum hand size.
	At the beginning of your upkeep, put a knowledge counter on ~, then draw a card for each knowledge counter on ~.
	*/
	check_legend_rule(player, card, event);

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_graveyard_by_type(player, TYPE_SPELL);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		add_counter(player, card, player, card, COUNTER_LORE);
		draw_cards(player, count_counters(player, card, COUNTER_LORE));
	}

	return card_spellbook(player, card, event);
}

	/*
	CARD_ID_THE_ROYAL_SCIONS	20765
	The Royal Scions	|1|U|R
	Legendary Planeswalker - Will Rowan (5)
	+1: Draw a card, then discard a card.
	+1: Target creature gets +2/+0 and gains first strike and trample until end of turn.
	-8: Draw four cards. When you do, ~ deals damage to any target equal to the number of cards in your hand.
	*/

	/*
	CARD_ID_THORN_MAMMOTH	20766
	Thorn Mammoth	|5|G|G
	Creature - Elephant 6/6
	Trample
	Whenever ~ or another creature enters the battlefield under your control, ~ fights up to one target creature you don't control.
	*/

	/*
	CARD_ID_THRILL_OF_POSSIBILITY	20767 => Wild Guess
	Thrill of Possibility	|1|R
	Instant
	As an additional cost to cast this spell, discard a card.
	Draw two cards.
	*/

	/*
	CARD_ID_THUNDEROUS_SNAPPER	20768
	Thunderous Snapper	|GU|GU|GU|GU
	Creature - Turtle Hydra 4/4
	Whenever you cast a spell with converted mana cost 5 or greater, draw a card.
	*/

	/*
	CARD_ID_TOME_RAIDER	20769 => 0x2003c4d card_carven_caryatid
	Tome Raider	|2|U
	Creature - Faerie 1/1
	Flying
	When ~ enters the battlefield, draw a card.
	*/

	/*
	CARD_ID_TOME_OF_LEGENDS	20770
	Tome of Legends	|2
	Artifact
	~ enters the battlefield with a page counter on it.
	Whenever your commander enters the battlefield or attacks, put a page counter on ~.
	|1, |T, Remove a page counter from ~: Draw a card.
	*/

int card_torbran_thane_of_red_fell(int player, int card, event_t event){
	/*
	CARD_ID_TORBRAN_THANE_OF_RED_FELL	20771
	Torbran, Thane of Red Fell	|1|R|R|R
	Legendary Creature - Dwarf Noble 2/4
	If a |Sred source you control would deal damage to an opponent or a permanent an opponent controls, it deals that much damage plus 2 instead.
	*/
	check_legend_rule(player, card, event);
	card_instance_t* damage = damage_being_dealt(event);
	if (damage
	  && damage->damage_source_player == player
	  && (damage->initial_color & get_sleighted_color_test(player, card, COLOR_TEST_RED))
	  && !is_humiliated(player, card, AL_STATIC))
		damage->info_slot += 2;

	return 0;
}

	/*
	CARD_ID_TOURNAMENT_GROUNDS	20772
	Tournament Grounds	""
	Land
	|T: Add |C.
	|T: Add |R, |W, or |B. Spend this mana only to cast a Knight or Equipment spell.
	*/

static int trail_of_crumbs_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_TRAIL_OF_CRUMBS ){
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
			if( get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE ){
				test_definition_t test_food;
				default_test_definition(&test_food, TYPE_ANY);
				test_food.subtype = SUBTYPE_FOOD;
				count_for_gfp_ability(player, card, event, player, 0, &test_food);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		while( amount && has_mana(player, COLOR_COLORLESS, 1) ){
			if( charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 1) ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card.");
				reveal_top_cards_of_library_and_choose(player, card, player, 2, 1, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK, 0, &test);
				amount--;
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
int card_trail_of_crumbs(int player, int card, event_t event){
	/*
	CARD_ID_TRAIL_OF_CRUMBS	20773
	Trail of Crumbs	|1|G
	Enchantment
	When ~ enters the battlefield, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	Whenever you sacrifice a Food, you may pay |1. If you do, look at the top two cards of your library. You may reveal a permanent card from among them and put it into your hand. Put the rest on the bottom of your library in any order.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if(event == EVENT_ETB_ABILITY)
		generate_token_by_id(player, card, CARD_ID_FOOD);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == trail_of_crumbs_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &trail_of_crumbs_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}


	if( event == EVENT_GRAVEYARD_FROM_PLAY
			&& get_card_instance(affected_card_controller, affected_card)->kill_code == KILL_SACRIFICE ){
		test_definition_t test_food;
		default_test_definition(&test_food, TYPE_ANY);
		test_food.subtype = SUBTYPE_FOOD;
		count_for_gfp_ability(player, card, event, player, 0, &test_food);
	}

	card_instance_t *instance = get_card_instance(player, card);
	if( instance->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
		int amount = BYTE0(result);
		while( amount && has_mana(player, COLOR_COLORLESS, 1) ){
			if( charge_mana_while_resolving(player, card, event, player, COLOR_COLORLESS, 1) ){
				test_definition_t test;
				new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card.");
				reveal_top_cards_of_library_and_choose(player, card, player, 2, 1, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK, 0, &test);
				amount--;
			}
			else{
				break;
			}
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_TRAPPED_IN_THE_TOWER	20774
	Trapped in the Tower	|1|W
	Enchantment - Aura
	Enchant creature without flying
	Enchanted creature can't attack or block, and its activated abilities can't be activated.
	*/

int card_treats_to_share(int player, int card, event_t event){
	/*
	CARD_ID_TREATS_TO_SHARE	20775
	Treats to Share	|G
	Sorcery - Adventure
	Create a Food token. (Then exile this card. You may cast the creature later from exile. A Food token is an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/
	if(!IS_ADVENTURE_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAN_CAST || (event == EVENT_CAST_SPELL && affect_me(player, card)) || event == EVENT_CAN_CHANGE_TARGET )
		return basic_spell(player, card, event);
	if( event == EVENT_RESOLVE_SPELL )
		generate_token_by_id(player, card, CARD_ID_FOOD);
	return adventure(player, card, event, CARD_ID_CURIOUS_PAIR);
}

	/*
	CARD_ID_TRUE_LOVES_KISS	20776
	True Love's Kiss	|2|W|W
	Instant
	Exile target artifact or enchantment.
	Draw a card.
	v
	*/

	/*
	CARD_ID_TUINVALE_TREEFOLK	20777
	Tuinvale Treefolk	|5|G
	Creature - Treefolk Druid 6/5
	*/

	/*
	CARD_ID_TURN_INTO_A_PUMPKIN	20778
	Turn into a Pumpkin	|3|U
	Instant
	Return target nonland permanent to its owner's hand. Draw a card.
	Adamant - If at least three |Sblue mana was spent to cast this spell, create a Food token. (It's an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_UNEXPLAINED_VISION	20779
	Unexplained Vision	|4|U
	Sorcery
	Draw three cards.
	Adamant - If at least three |Sblue mana was spent to cast this spell, scry 3.
	*/

	/*
	CARD_ID_USHER_TO_SAFETY	20780
	Usher to Safety	|W
	Instant - Adventure
	Return target permanent you control to its owner's hand. (Then exile this card. You may cast the creature later from exile.)
	*/

int card_vantress_gargoyle(int player, int card, event_t event){
	/*
	CARD_ID_VANTRESS_GARGOYLE	20781
	Vantress Gargoyle	|1|U
	Artifact Creature - Gargoyle 5/4
	Flying
	~ can't attack unless defending player has seven or more cards in their graveyard.
	~ can't block unless you have four or more cards in hand.
	|T: Each player puts the top card of their library into their graveyard.
	*/
	if( event == EVENT_ATTACK_LEGALITY && affect_me(player, card) )
		if( count_graveyard(1-current_turn) < 7 )
			event_result |= 1;
	if( event == EVENT_BLOCK_LEGALITY && affect_me(player, card) )
		if( hand_count[player] < 4 )
			event_result |= 1;
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION )
		APNAP(p, {mill(p, 1);};);
	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

	/*
	CARD_ID_VANTRESS_PALADIN	20782
	Vantress Paladin	|3|U
	Creature - Human Knight 2/2
	Flying
	Adamant - If at least three |Sblue mana was spent to cast this spell, ~ enters the battlefield with a +1/+1 counter on it.
	*/

	/*
	CARD_ID_VENERABLE_KNIGHT	20783
	Venerable Knight	|W
	Creature - Human Knight 2/1
	When ~ dies, put a +1/+1 counter on target Knight you control.
	*/

	/*
	CARD_ID_VENTURE_DEEPER	20784
	Venture Deeper	|U
	Sorcery - Adventure
	Target player puts the top four cards of their library into their graveyard. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_WANDERMARE	20785
	Wandermare	|1|G|W
	Creature - Horse 3/3
	Whenever you cast a creature spell that has an Adventure, put a +1/+1 counter on ~. (It doesn't need to have gone on the adventure first.)
	*/

	/*
	CARD_ID_WEAPON_RACK	20786
	Weapon Rack	|4
	Artifact
	~ enters the battlefield with three +1/+1 counters on it.
	|T: Move a +1/+1 counter from ~ onto target creature. Activate this ability only any time you could cast a sorcery.
	*/

	/*
	CARD_ID_WEASELBACK_REDCAP	20787 => 0x20048d2 card_feral_ridgewolf
	Weaselback Redcap	|R
	Creature - Goblin Knight 1/1
	|1|R: ~ gets +2/+0 until end of turn.
	*/

	/*
	CARD_ID_WELCOME_HOME	20788
	Welcome Home	|5|G|G
	Sorcery - Adventure
	Create three 2/2 |Sgreen Bear creature tokens. (Then exile this card. You may cast the creature later from exile.)
	*/

	/*
	CARD_ID_WICKED_GUARDIAN	20789
	Wicked Guardian	|3|B
	Creature - Human Noble 4/2
	When ~ enters the battlefield, you may have it deal 2 damage to another creature you control. If you do, draw a card.
	*/

int card_wicked_wolf(int player, int card, event_t event){
	/*
	CARD_ID_WICKED_WOLF	20790
	Wicked Wolf	|2|G|G
	Creature - Wolf 3/3
	When ~ enters the battlefield, it fights up to one target creature you don't control.
	Sacrifice a Food: Put a +1/+1 counter on ~. It gains indestructible until end of turn. Tap it.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		if (can_target(&td) && new_pick_target(&td, "Select target creature you don't control.", 0, GS_LITERAL_PROMPT)){
			card_instance_t* inst = get_card_instance(player, card);
			inst->number_of_targets = 0;
			fight(player, card, inst->targets[0].player, inst->targets[0].card);
		}
	}
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION ){
		int pp = get_card_instance(player, card)->parent_controller, pc = get_card_instance(player, card)->parent_card;
		add_1_1_counter(player, card, pp, pc);
		pump_ability_until_eot_no_repeat(player, card, pp, pc, 0, SP_KEYWORD_INDESTRUCTIBLE);
		tap_card(pp, pc);
	}

	test_definition_t test_food;
	new_default_test_definition(&test_food, TYPE_ANY, "Select a Food to sacrifice");
	test_food.subtype = SUBTYPE_FOOD;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, 0, MANACOST0, 0, NULL, NULL, 0, &test_food, 0);
}

	/*
	CARD_ID_WILDBORN_PRESERVER	20791
	Wildborn Preserver	|1|G
	Creature - Elf Archer 2/2
	Flash
	Reach
	Whenever another non-Human creature enters the battlefield under your control, you may pay |X. When you do, put X +1/+1 counters on ~.
	*/

	/*
	CARD_ID_WILDWOOD_TRACKER	20792
	Wildwood Tracker	|G
	Creature - Elf Warrior 1/1
	Whenever ~ attacks or blocks, if you control another non-Human creature, ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_WINTERMOOR_COMMANDER	20793
	Wintermoor Commander	|W|B
	Creature - Human Knight 2/100
	Deathtouch
	~'s toughness is equal to the number of Knights you control.
	Whenever ~ attacks, another target Knight you control gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.)
	*/

int card_wishclaw_talisman(int player, int card, event_t event){
	/*
	CARD_ID_WISHCLAW_TALISMAN	20794
	Wishclaw Talisman	|1|B
	Artifact
	~ enters the battlefield with three wish counters on it.
	|1, |T, Remove a wish counter from ~: Search your library for a card, put it into your hand, then shuffle your library. An opponent gains control of ~. Activate this ability only during your turn.
	*/
	enters_the_battlefield_with_counters(player, card, event, COUNTER_WISH, 3);
	if(!IS_GAA_EVENT(event))
		return 0;
	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card.");
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
		give_control_of_self(get_card_instance(player, card)->parent_controller, get_card_instance(player, card)->parent_card);
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_IN_YOUR_TURN, MANACOST_X(1), GVC_COUNTER(COUNTER_WISH), NULL, NULL);
}

	/*
	CARD_ID_WISHFUL_MERFOLK	20795
	Wishful Merfolk	|1|U
	Creature - Merfolk 3/2
	Defender
	|1|U: ~ loses defender and becomes a Human until end of turn.
	*/

	/*
	CARD_ID_WITCHS_COTTAGE	20796
	Witch's Cottage	""
	Land - |H2Swamp
	(|T: Add |H|B.)
	~ enters the battlefield tapped unless you control three or more other |H1Swamps.
	When ~ enters the battlefield untapped, you may put target creature card from your graveyard on top of your library.
	*/

int card_witchs_oven(int player, int card, event_t event){
	/*
	CARD_ID_WITCHS_OVEN	20797
	Witch's Oven	|1
	Artifact
	|T, Sacrifice a creature: Create a Food token. If the sacrificed creature's toughness was 4 or greater, create two Food tokens instead. (They're artifacts with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/
	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		get_card_instance(player, card)->state |= STATE_TAPPED;
		int sac = new_sacrifice(player, card, player, SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			get_card_instance(player, card)->state &= ~STATE_TAPPED;
			cancel = 1;
			return 0;
		}
		else{
			get_card_instance(player, card)->info_slot = get_toughness(BYTE2(sac), BYTE3(sac)) >= 4 ? 2 : 1;
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION){
		generate_tokens_by_id(player, card, CARD_ID_FOOD, get_card_instance(player, card)->info_slot);
	}

	return 0;
}

	/*
	CARD_ID_WITCHS_VENGEANCE	20798
	Witch's Vengeance	|1|B|B
	Sorcery
	Creatures of the creature type of your choice get -3/-3 until end of turn.
	*/

	/*
	CARD_ID_WITCHING_WELL	20799
	Witching Well	|U
	Artifact
	When ~ enters the battlefield, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.)
	|3|U, Sacrifice ~: Draw two cards.
	*/

	/*
	CARD_ID_WOLFS_QUARRY	20800
	Wolf's Quarry	|4|G|G
	Sorcery
	Create three 1/1 |Sgreen Boar creature tokens with "When this creature dies, create a Food token." (A Food token is an artifact with "|2, |T, Sacrifice this artifact: You gain 3 life.")
	*/

	/*
	CARD_ID_WORKSHOP_ELDERS	20801
	Workshop Elders	|6|U
	Creature - Human Artificer 4/4
	Artifact creatures you control have flying.
	At the beginning of combat on your turn, you may have target noncreature artifact you control become a 0/0 artifact creature. If you do, put four +1/+1 counters on it.
	*/

	/*
	CARD_ID_WORTHY_KNIGHT	20802
	Worthy Knight	|1|W
	Creature - Human Knight 2/2
	Whenever you cast a Knight spell, create a 1/1 |Swhite Human creature token.
	*/

int card_yorvo_lord_of_garenbrig(int player, int card, event_t event){
	/*
	CARD_ID_YORVO_LORD_OF_GARENBRIG	20803
	Yorvo, Lord of Garenbrig	|G|G|G
	Legendary Creature - Giant Noble 0/0
	~ enters the battlefield with four +1/+1 counters on it.
	Whenever another |Sgreen creature enters the battlefield under your control, put a +1/+1 counter on ~. Then if that creature's power is greater than ~'s power, put another +1/+1 counter on ~.
	*/
	check_legend_rule(player, card, event);
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 4);
	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
		test.not_me = 1;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY && trigger_cause != card ){	//avoid comingling with enters_the_battlefield_with_counters()
		add_1_1_counter(player, card, player, card);
		if(get_power(trigger_cause_controller, trigger_cause) > get_power(player, card))
			add_1_1_counter(player, card, player, card);
	}
	return 0;
}

#undef IS_ADVENTURE_EVENT
#undef IS_ADVENTURER_EVENT
