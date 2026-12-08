#include "manalink.h"
// Party mechanic
typedef enum
{
  PARTY_NONE = 0,
  PARTY_CLERIC = 1<<0,
  PARTY_WIZARD = 1<<1,
  PARTY_ROGUE = 1<<2,
  PARTY_WARRIOR = 1<<3,
}PartyBit_t;
// cache num_bits_set() values, since we'll be using them a fair deal, and never for values > 15.
static int number_bits_set[1<<4];
static void InitNumberBitsSet(void){
  for (int i = 0; i < (1<<4); ++i)
    number_bits_set[i] = num_bits_set(i);
}
static int
count_party_guts(int num_candidates, int* candidates_by_class)
{
  InitNumberBitsSet();
  /* First, reduce any combinations with more candidates than can be used - e.g., we can never benefit from more
   * than one single-class cleric, two double-class warrior/rogues, or three triple-classed cleric/warrior/wizards. */
  int cls;
  for (cls = 0; cls <= 15; ++cls)
    if (candidates_by_class[cls] > number_bits_set[cls])
      {
	// num_candidates -= number_bits_set[cls] - candidates_by_class[cls];
	num_candidates -= candidates_by_class[cls] - number_bits_set[cls];
	candidates_by_class[cls] = number_bits_set[cls];
      }

  /* Weed out two sources of miscounts.  It's not *at all* easy to prove these are the only ones, so we exhaustively
   * unit test every possible case. */
  /* For each pair of classes, if we have single-classes of both, then remove any doubleclasses.  This prevents a
   * miscount when we have e.g. A, B, AB, and ABCD, which should be 3 (A, B, and one of C or D). */
  /* For each pair of classes, if we have two of the double, remove any singleclasses.  This prevents a miscount when
   * we have e.g. A, AB, AB, and ABCD, which should be 3 (A, B, and one of C or D). */
  int cls1, cls2;
  for (cls1 = 1<<0; cls1 <= (1<<2); cls1 <<= 1)
    for (cls2 = cls1 << 1; cls2 <= (1<<3); cls2 <<= 1)
      {
	if (candidates_by_class[cls1] && candidates_by_class[cls2] && candidates_by_class[cls1 | cls2])
	  {
	    num_candidates -= candidates_by_class[cls1 | cls2];
	    candidates_by_class[cls1 | cls2] = 0;
	  }

	if (candidates_by_class[cls1 | cls2] >= 2)
	  {
	    num_candidates -= candidates_by_class[cls1];
	    candidates_by_class[cls1] = 0;
	    num_candidates -= candidates_by_class[cls2];
	    candidates_by_class[cls2] = 0;
	  }
      }

  // Collect all classes that at least one candidate has.
  int classes_seen = 0;
  for (cls = 0; cls <= 15; ++cls)
    if (candidates_by_class[cls])
      classes_seen |= cls;

  // And just return the lesser of the number of candidate creatures and the number of available classes.
  return MIN(number_bits_set[classes_seen], num_candidates);
}
static PartyBit_t
party_bits(int player, int card)
{
  PartyBit_t rval = PARTY_NONE;
  DECL_INST();
  if (inst->internal_card_id > -1
      && (is_what(player, card, TYPE_CREATURE)))
    {
      if (has_subtype(player, card, SUBTYPE_CLERIC))
	rval |= PARTY_CLERIC;
      if (has_subtype(player, card, SUBTYPE_ROGUE))
	rval |= PARTY_ROGUE;
      if (has_subtype(player, card, SUBTYPE_WARRIOR))
	rval |= PARTY_WARRIOR;
      if (has_subtype(player, card, SUBTYPE_WIZARD))
	rval |= PARTY_WIZARD;
    }
  return rval;
}
static void
count_party_classes(int player, int* num_candidates, int* candidates_by_class)
{
  *num_candidates = 0;
  memset(candidates_by_class, 0, sizeof(int) * (1<<4));

  for (int c = 0; c < active_cards_count[player]; ++c)
    if (in_play(player, c))
      {
	PartyBit_t bits = party_bits(player, c);
	if (bits == PARTY_NONE)
	  continue;
	else
	  {
	    ++*num_candidates;
	    ++candidates_by_class[bits];
	  }
      }
}
/* Number of creatures with subtype Cleric, Rogue, Warrior, and Wizard, up to one of each, and no creature counting as
 * more than one. */
int
party_size(int player)
{
  /* There's no doubt an efficient algorithm for doing this.  We could in fact reuse the mana-available algorithm,
   * assigning each class to one of |W, |U, |B, and |R and seeing if we could pay |W|U|B|R; if not, then each of
   * the four three-mana combinations; if not, then each of the six two-mana combinations; if not, each of the four
   * one-mana combinations.  But I can't find the former and I can do better than the latter. */
  int num_candidates;
  int candidates_by_class[1<<4];

  count_party_classes(player, &num_candidates, candidates_by_class);
  return count_party_guts(num_candidates, candidates_by_class);
}

// Modal double-faced cards (mdfc's)
#define MDFC_EVENT(player, card, event)	(event == EVENT_MODIFY_COST || event == EVENT_CHANGE_TYPE || event == EVENT_PLAY_FIRST_HALF || IS_GS_EVENT(player, card, event))
static void special_null_casting_cost(int player, int card){
	card_ptr_t* c = cards_ptr[ get_id(player, card) ];
	COST_COLORLESS-=get_updated_casting_cost(player, card, -1, EVENT_MODIFY_COST, -1);
	COST_COLORLESS-=get_id(player, card) == CARD_ID_HAGRA_MAULING && count_basic_lands(1-player, -1) == 0 ? 1 : 0;
	COST_BLACK-=c->req.req_black;
	COST_BLUE-=c->req.req_blue;
	COST_GREEN-=c->req.req_green;
	COST_RED-=c->req.req_red;
	COST_WHITE-=c->req.req_white;
}
static int can_legally_play_iid_now_lite(int player, int internal_card_id, event_t event){	// Don't call EVENT_CAN_CAST
	if ((cards_data[internal_card_id].type & (TYPE_INSTANT | TYPE_INTERRUPT))	|| can_sorcery_be_played(player, event)){
		if ((cards_data[internal_card_id].type & TYPE_LAND) && ((land_can_be_played & LCBP_LAND_HAS_BEEN_PLAYED) || (current_turn != player))){
			return 0;
		}
		else{
			return 1;
		}
	}
	return 0;
}
void mdfc_transform(int player, int card, int csvid){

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
int mdfc_back(int player, int card, event_t event){
	if( event == EVENT_COUNTERSPELL && affect_me(player, card) && !is_token(player, card) ){
	//	int csvid_front = cards_data[get_original_internal_card_id(player, card)].id;
		int csvid_front = dfc_back_to_front(get_id(player, card));
		mdfc_transform(player, card, csvid_front);
	}
	return 0;
}
static int mdfc_front_impl(int player, int card, event_t event, int can_play_front, int suppress_charging_back_cost){

	if(!MDFC_EVENT(player, card, event))
		return 0;

	int iid_front = get_original_internal_card_id(player, card);
	int csvid_front = cards_data[iid_front].id;
	can_play_front = can_legally_play_iid_now_lite(player, iid_front, event) ? can_play_front : 0;

	int csvid_back = dfc_front_to_back(csvid_front);
	int can_play_back = (stack_size == 1 && card_on_stack_controller == player && card_on_stack == card && can_legally_play_csvid(player, csvid_back)) || can_legally_play_csvid_now(player, csvid_back, event);

	if( event == EVENT_MODIFY_COST ){
		if( ((suppress_charging_back_cost || has_mana_to_cast_id(player, event, csvid_back)) && can_play_back) ||
				(has_mana_to_cast_id(player, event, csvid_front) && can_play_front)
		){
			special_null_casting_cost(player, card);
		}
		else{
			infinite_casting_cost();
		}
		return 0;
	}

	DECL_INST();

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) && inst->targets[12].card >= 0 ){
		event_result = inst->targets[12].card;
		inst->regen_status |= KEYWORD_RECALC_CHANGE_TYPE | KEYWORD_RECALC_ABILITIES;
	}

	if( event == EVENT_CAN_CAST ){
		int rv = 0;
		if( (suppress_charging_back_cost || has_mana_to_cast_id(player, event, csvid_back)) && can_play_back ){
			if( can_play_back == 99 )
				return 99;
			rv = 1;
		}
		if( has_mana_to_cast_id(player, event, csvid_front) && can_play_front ){
			if( can_play_front == 99 )
				return 99;
			rv = 1;
		}
		return rv;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) &&
			!check_special_flags3(player, card, SF3_REANIMATED)){
		int ff = played_for_free(player, card) || is_token(player, card);
		if( ! check_special_flags2(player, card, SF2_COPIED_FROM_STACK) ){
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
							get_card_name_by_instance(inst), (ff || has_mana_to_cast_id(player, event, csvid_front)) && can_play_front, 1,
							get_card_name_by_id(csvid_back), (ff || suppress_charging_back_cost || has_mana_to_cast_id(player, event, csvid_back)) && can_play_back, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}

		if( inst->mode == 1 ){
			if( !ff ){
				charge_mana_from_id(player, card, event, csvid_front);
				if( is_x_spell(player, card) ){
					set_x_for_x_spells(player, card, event, x_value);
				}
			}
			if( spell_fizzled != 1 ){
				CardFunction fn = cards_data[iid_front].code_pointer;
				call_card_fn(fn, inst, player, card, EVENT_PLAY_FIRST_HALF);
			}
		}
		else if( inst->mode == 2 ){
			inst->targets[13].player = csvid_front;
			inst->targets[13].card = csvid_front;
			mdfc_transform(player, card, csvid_back);
			if( !ff && !suppress_charging_back_cost ){
				charge_mana_from_id(player, card, event, csvid_back);
			}
			inst->targets[1].card = x_value;
			if( spell_fizzled == 1 ){
				mdfc_transform(player, card, csvid_front);
			}
			else{
				CardFunction fn = cards_data[get_internal_card_id_from_csv_id(csvid_back)].code_pointer;
				call_card_fn(fn, inst, player, card, EVENT_CAST_SPELL);
				if( spell_fizzled == 1 ){
					mdfc_transform(player, card, csvid_front);
				}
			}
		}
	}
	return 0;
}
int mdfc_front_conditional(int player, int card, event_t event, int can_play_front){
	return mdfc_front_impl(player, card, event, can_play_front, 0);
}
int mdfc_front_suppress_charging_mana(int player, int card, event_t event){
	// Caller's responsibility to calculate cost on EVENT_CAN_CAST, and charge it on EVENT_CAST_SPELL
	return mdfc_front_impl(player, card, event, 1, 1);
}
int mdfc_front(int player, int card, event_t event){
	return mdfc_front_impl(player, card, event, 1, 0);
}

/* CARD_ID_ACQUISITIONS_EXPERT	21759
Acquisitions Expert	|1|B
Creature - Human Rogue 1/2
When ~ enters the battlefield, target opponent reveals a number of cards from their hand equal to the number of creatures in your party. You choose one of those cards. That player discards that card. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_ADVENTURE_AWAITS	21760
Adventure Awaits	|1|G
Sorcery
Look at the top five cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. If you didn't put a card into your hand this way, draw a card. */

int cmc_not_in_array(int iid, intptr_t arrptr, int player, int card)
{
  int* arr = (int*)arrptr;
  int size = sizeof(arr);
  int i;
  for(i = 0; i < size && i != -1; i++)
	  if( get_cmc_by_id(cards_data[iid].id) == get_cmc_by_id(cards_data[arr[i]].id) )
		  return 0;

  return 1;
}
int card_agadeems_awakening(int player, int card, event_t event){
/* CARD_ID_AGADEEMS_AWAKENING	21761
Agadeem's Awakening	|X|B|B|B	(modal front)
Sorcery
Return from your graveyard to the battlefield any number of target creature cards that each have a different mana value X or less. */

	if( !MDFC_EVENT(player, card, event) )
		return 0;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card.");

	if( event == EVENT_PLAY_FIRST_HALF ){
		DECL_INST();
		int chosen[2][19];
		int num_chosen = 0;
		test.cmc = inst->info_slot + 1;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		test.no_shuffle = 1;
		test.value_for_special_selection_function = (intptr_t)chosen[1];
		test.special_selection_function = &test_not_in_array;

		int max = MIN(inst->info_slot, 19);

		if( !graveyard_has_shroud(player) ){
			int selected;
			while( (selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE_NOTARGET, 0, AI_FIRST_FOUND, 0, &test)) != -1 && new_special_count_grave(player, & test) && num_chosen < max ){
				chosen[0][num_chosen] = inst->targets[num_chosen].player = selected;
				chosen[1][num_chosen] = inst->targets[num_chosen].card = turn_card_in_grave_face_down(player, selected);
				num_chosen++;
			}
			int i;
			for (i = 0; i < num_chosen; ++i){
				turn_card_in_grave_face_up(player, chosen[0][i], chosen[1][i]);
			}
			descending_qsort_on_player(num_chosen, &inst->targets[0]);
			set_inst_info(inst, CARD_ID_AGADEEMS_AWAKENING, 0, num_chosen);
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		int i;
		for (i = 0; i < inst_info(inst, CARD_ID_AGADEEMS_AWAKENING).data2; ++i){
			int selected = validate_target_from_grave(player, card, player, i);
			if (selected != -1){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER | GS_X_SPELL, NULL, NULL, 1, &test));
}
/* CARD_ID_AGADEEM_THE_UNDERCRYPT	21762
Agadeem, the Undercrypt	""	(modal back)
Land
As ~ enters the battlefield, you may pay 3 life. If you don't, it enters the battlefield tapped.
|T: Add |B. */

/* CARD_ID_AKIRI_FEARLESS_VOYAGER	21763
Akiri, Fearless Voyager	|1|R|W
Legendary Creature - Kor Warrior 3/3
Whenever you attack a player with one or more equipped creatures, draw a card.
|W: You may unattach an Equipment from a creature you control. If you do, tap that creature and it gains indestructible until end of turn. */

/* CARD_ID_AKOUM_HELLHOUND	21764 == 0x2001cc2 card_steppe_lynx
Akoum Hellhound	|R
Creature - Elemental Dog 0/1
Landfall - Whenever a land enters the battlefield under your control, ~ gets +2/+2 until end of turn. */

/* CARD_ID_AKOUM_WARRIOR	21765	// mdfc_front()
Akoum Warrior	|5|R	(modal front)
Creature - Minotaur Warrior 4/5
Trample */

int mdfc_back_etb_tapped_land(int player, int card, event_t event){
/* CARD_ID_AKOUM_TEETH	21766
Akoum Teeth	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |R. */
	mdfc_back(player, card, event);
	return plain_mana_producer_tapped(player, card, event);
}

/* CARD_ID_ALLIED_ASSAULT	21767
Allied Assault	|2|W
Instant
Up to two target creatures each get +X/+X until end of turn, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_crucible_of_worlds(int player, int card, event_t event);
int card_ancient_greenwarden(int player, int card, event_t event){
/* CARD_ID_ANCIENT_GREENWARDEN	21768
Ancient Greenwarden	|4|G|G
Creature - Elemental 5/7
Reach
You may play lands from your graveyard.
If a land entering the battlefield causes a triggered ability of a permanent you control to trigger, that ability triggers an additional time. */
	if( event == EVENT_STATIC_EFFECTS )
		card_counts[player][CCOUNTS_ANCIENT_GREENWARDEN]++;
	return card_crucible_of_worlds(player, card, event);
}

static int angel_of_destiny_legacy(int player, int card, event_t event){
	if( eot_trigger(player, card, event) && current_turn == 1-player ){
		if( life[1-player] >= get_starting_life_total(1-player) ){
			lose_the_game(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}
int card_angel_of_destiny(int player, int card, event_t event){
/* CARD_ID_ANGEL_OF_DESTINY	21770
Angel of Destiny	|3|W|W
Creature - Angel Cleric 2/6
Flying, double strike
Whenever a creature you control deals combat damage to a player, you and that player each gain that much life.
At the beginning of your end step, if you have at least 15 life more than your starting life total, each player ~ attacked this turn loses the game. */
	if( event == EVENT_DEAL_DAMAGE ){
		card_instance_t *source = get_card_instance(affected_card_controller, affected_card);
		if( damage_card != source->internal_card_id || source->info_slot <= 0 ||
			source->damage_source_player != player || !(source->token_status & (STATUS_COMBAT_DAMAGE|STATUS_FIRST_STRIKE_DAMAGE)) ||
			!(source->targets[3].player & TYPE_CREATURE)
		  ){
			return 0;
		}
		else{
			APNAP(p, {gain_life(p, source->info_slot);});
		}
	}
	if( declare_attackers_trigger(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_ATTACKS_PLAYER, player, card) )
		create_legacy_effect_for_opponent(player, card, &angel_of_destiny_legacy, -1, -1);

	return 0;
}

/* CARD_ID_ANGELHEART_PROTECTOR	21771
Angelheart Protector	|2|W
Creature - Human Cleric 3/2
When ~ enters the battlefield, target creature you control gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

int card_anowon_the_ruin_thief(int player, int card, event_t event){
/* CARD_ID_ANOWON_THE_RUIN_THIEF	21772
Anowon, the Ruin Thief	|2|U|B
Legendary Creature - Vampire Rogue 2/4
Other Rogues you control get +1/+1.
Whenever one or more Rogues you control deal combat damage to a player, that player mills a card for each 1 damage dealt to them. If the player mills at least one creature card this way, you draw a card. (To mill a card, a player puts the top card of their library into their graveyard.) */

	check_legend_rule(player, card, event);
	boost_subtype(player, card, event, SUBTYPE_ROGUE, 1, 1, KEYWORD_0, SP_KEYWORD_0, BCT_CONTROLLER_ONLY);
	if (event == EVENT_DEAL_DAMAGE){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.subtype = SUBTYPE_ROGUE;
		check_damage_test(player, -1, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_REPORT_DAMAGE_DEALT | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS,
						player, card, 0, &test);
	}
	if( resolve_damage_trigger(player, card, event,  DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_REPORT_DAMAGE_DEALT | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS, player, card) ){
		DECL_INST();
		int amount = BYTE0(inst->targets[16].player);
		special_mill(player, card, CARD_ID_ANOWON_THE_RUIN_THIEF, 0, amount);
		amount = BYTE1(inst->targets[16].player);
		special_mill(player, card, CARD_ID_ANOWON_THE_RUIN_THIEF, 1, amount);
	}
	return 0;
}

/* CARD_ID_ANTICOGNITION	21773
Anticognition	|1|U
Instant
Counter target creature or planeswalker spell unless its controller pays |2. If an opponent has eight or more cards in their graveyard, instead counter that spell, then scry 2. */

int card_archon_of_emeria(int player, int card, event_t event){
/* CARD_ID_ARCHON_OF_EMERIA	21774
Archon of Emeria	|2|W
Creature - Archon 2/3
Flying
Each player can't cast more than one spell each turn.
Nonbasic lands your opponents control enter the battlefield tapped. */
	if( event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.subtype = SUBTYPE_BASIC;
		test.subtype_flag = DOESNT_MATCH;
		permanents_enters_battlefield_tapped(player, card, event, 1-player, TYPE_NONE, &test);
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		if( ! is_what(affected_card_controller, affected_card, TYPE_LAND) && get_specific_storm_count(affected_card_controller) > 0 ){
			infinite_casting_cost();
		}
	}
	return 0;
}

/* CARD_ID_ARCHPRIEST_OF_IONA	21775
Archpriest of Iona	|W
Creature - Human Cleric 100/2
~'s power is equal to the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
At the beginning of combat on your turn, if you have a full party, target creature gets +1/+1 and gains flying until end of turn. */

/* CARD_ID_ARDENT_ELECTROMANCER	21776
Ardent Electromancer	|2|R
Creature - Human Wizard 3/2
When ~ enters the battlefield, add |R for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_ASHAYA_SOUL_OF_THE_WILD	21777
Ashaya, Soul of the Wild	|3|G|G
Legendary Creature - Elemental 100/100
~'s power and toughness are each equal to the number of lands you control.
Nontoken creatures you control are |H2Forest lands in addition to their other types. (They're still affected by summoning sickness.) */

/* CARD_ID_ATTENDED_HEALER	21778
Attended Healer	|3|W
Creature - Kor Cleric 2/3
Whenever you gain life for the first time each turn, create a 1/1 |Swhite Cat creature token.
|2|W: Another target Cleric gains lifelink until end of turn. */

int card_bela_ged_recovery(int player, int card, event_t event){
/* CARD_ID_BALA_GED_RECOVERY	21779
Bala Ged Recovery	|2|G	(modal front)
Sorcery
Return target card from your graveyard to your hand. */

	if( !MDFC_EVENT(player, card, event) )
		return 0;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_ANY);
	this_test.ai_selection_mode = AI_MAX_VALUE;


	if( event == EVENT_PLAY_FIRST_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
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
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test));
}

/* CARD_ID_BALA_GED_SANCTUARY	21780	// card_mdfc_back_etb_tapped_land()
Bala Ged Sanctuary	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_BASE_CAMP	21781
Base Camp	""
Land
~ enters the battlefield tapped.
|T: Add |C.
|T: Add one mana of any color. Spend this mana only to cast a Cleric, Rogue, Warrior, or Wizard spell or to activate an ability of a Cleric, Rogue, Warrior, or Wizard. */

int card_beyeen_veil(int player, int card, event_t event){
/* CARD_ID_BEYEEN_VEIL	21782
Beyeen Veil	|1|U	(modal front)
Instant
Creatures your opponents control get -2/-0 until end of turn. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		pump_subtype_until_eot(player, card, 1-player, -1, -2, 0, 0, 0);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}
/* CARD_ID_BEYEEN_COAST	21783	// mdfc_back_etb_tapped_land
Beyeen Coast	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |U. */

int card_blackbloom_rogue(int player, int card, event_t event){
/* CARD_ID_BLACKBLOOM_ROGUE	21784
Blackbloom Rogue	|2|B	(modal front)
Creature - Human Rogue 2/3
Menace (This creature can't be blocked except by two or more creatures.)
~ gets +3/+0 as long as an opponent has eight or more cards in their graveyard. */
	menace(player, card, event);
	if( event == EVENT_POWER && affect_me(player, card) && count_graveyard(1-player) >= 8 )
		event_result += 3;
	return mdfc_front(player, card, event);
}
/* CARD_ID_BLACKBLOOM_BOG	21785	// mdfc_back_etb_tapped_land()
Blackbloom Bog	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |B. */

/* CARD_ID_BLOOD_BECKONING	21786
Blood Beckoning	|B
Sorcery
Kicker |3 (You may pay an additional |3 as you cast this spell.)
Return target creature card from your graveyard to your hand. If this spell was kicked, instead return two target creature cards from your graveyard to your hand. */

/* CARD_ID_BLOOD_PRICE	21787
Blood Price	|3|B
Sorcery
Look at the top four cards of your library. Put two of them into your hand and the rest on the bottom of your library in any order. You lose 2 life. */

int card_bloodchiefs_thirst(int player, int card, event_t event){
/* CARD_ID_BLOODCHIEFS_THIRST	21788
Bloodchief's Thirst	|B
Sorcery
Kicker |2|B (You may pay an additional |2|B as you cast this spell.)
Destroy target creature or planeswalker with mana value 2 or less. If this spell was kicked, instead destroy target creature or planeswalker. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

	if( event == EVENT_CAN_CAST )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( ! is_token(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) ){
			do_kicker(player, card, MANACOST_XB(2,1));
		}
		if( !kicked(player, card) ){
			td.extra = 2;
			td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
			if( !can_target(&td) ){
				spell_fizzled = 1;
				ai_modifier -= 999;
				return 0;
			}
		}
		generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, kicked(player, card) ? "Select target permanent or player" : "Select target permanent or player with mana value 2 or less", 1, NULL);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) )
			kill_target0(player, card, KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int mdfc_front_land(int player, int card, event_t event){
/* CARD_ID_BRANCHLOFT_PATHWAY	21789
Branchloft Pathway	""	(modal front)
Land
|T: Add |G. */

/* CARD_ID_BRIGHTCLIMB_PATHWAY	21791
Brightclimb Pathway	""	(modal front)
Land
|T: Add |W. */

/* CARD_ID_CLEARWATER_PATHWAY	21804
Clearwater Pathway	""	(modal front)
Land
|T: Add |U. */

/* CARD_ID_CRAGCROWN_PATHWAY	21814
Cragcrown Pathway	""	(modal front)
Land
|T: Add |R. */

/* CARD_ID_NEEDLEVERGE_PATHWAY	21923
Needleverge Pathway	""	(modal front)
Land
|T: Add |R. */
	if( event == EVENT_CAN_CAST )
		return mdfc_front(player, card, event);
	else
		mdfc_front(player, card, event);
	return plain_mana_producer(player, card, event);
}

int mdfc_back_land(int player, int card, event_t event){
/* CARD_ID_BOULDERLOFT_PATHWAY	21790
Boulderloft Pathway	""	(modal back)
Land
|T: Add |W. */

/* CARD_ID_GRIMCLIMB_PATHWAY	21792
Grimclimb Pathway	""	(modal back)
Land
|T: Add |B. */

/* CARD_ID_MURKWATER_PATHWAY	21805
Murkwater Pathway	""	(modal back)
Land
|T: Add |B. */

/* CARD_ID_TIMBERCROWN_PATHWAY	21815
Timbercrown Pathway	""	(modal back)
Land
|T: Add |G. */

/* CARD_ID_PILLARVERGE_PATHWAY	21924
Pillarverge Pathway	""	(modal back)
Land
|T: Add |W. */
	mdfc_back(player, card, event);
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_BROKEN_WINGS	21793 == 0x200d5bd card_return_to_the_earth
Broken Wings	|2|G
Instant
Destroy target artifact, enchantment, or creature with flying. */

int card_steppe_lynx(int player, int card, event_t event);
int card_brushfire_elemental(int player, int card, event_t event){
/* CARD_ID_BRUSHFIRE_ELEMENTAL	21794
Brushfire Elemental	|R|G
Creature - Elemental 1/1
Haste
~ can't be blocked by creatures with power 2 or less.
Landfall - Whenever a land enters the battlefield under your control, ~ gets +2/+2 until end of turn. */
	if( ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_BLOCK_LEGALITY && attacking_card_controller == player && attacking_card == card ){
			if( get_power(affected_card_controller, affected_card) <= 2 ){
				event_result = 1;
			}
		}
	}
	return card_steppe_lynx(player, card, event);
}

/* CARD_ID_BUBBLE_SNARE	21795
Bubble Snare	|U
Enchantment - Aura
Kicker |2|U (You may pay an additional |2|U as you cast this spell.)
Enchant creature
When ~ enters the battlefield, if it was kicked, tap enchanted creature.
Enchanted creature doesn't untap during its controller's untap step. */

/* CARD_ID_CANOPY_BALOTH	21796 == 0x2001cc2 card_steppe_lynx
Canopy Baloth	|3|G
Creature - Beast 4/3
Landfall - Whenever a land enters the battlefield under your control, ~ gets +2/+2 until end of turn. */

int card_canyon_jerboa(int player, int card, event_t event){
/* CARD_ID_CANYON_JERBOA	21797
Canyon Jerboa	|2|W
Creature - Mouse 1/2
Landfall - Whenever a land enters the battlefield under your control, creatures you control get +1/+1 until end of turn. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		pump_creatures_until_eot_merge_pt(player, card, player, 1, 1, NULL);
	}
	return 0;
}

/* CARD_ID_CASCADE_SEER	21798
Cascade Seer	|3|U
Creature - Merfolk Wizard 3/3
When ~ enters the battlefield, scry X, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_CHARIX_THE_RAGING_ISLE	21800
Charix, the Raging Isle	|2|U|U
Legendary Creature - Leviathan Crab 0/17
Spells your opponents cast that target ~ cost |2 more to cast.
|3: ~ gets +X/-X until end of turn, where X is the number of |H1Islands you control. */

/* CARD_ID_CHILLING_TRAP	21801 (== Stream of Unconsciousness in Morningtide, but it's not in.)
Chilling Trap	|U
Instant
Target creature gets -4/-0 until end of turn. If you control a Wizard, draw a card. */

/* CARD_ID_CINDERCLASM	21802
Cinderclasm	|1|R
Instant
Kicker |R (You may pay an additional |R as you cast this spell.)
~ deals 1 damage to each creature. If it was kicked, it deals 2 damage to each creature instead. */

int card_cleansing_wildfire(int player, int card, event_t event){
/* CARD_ID_CLEANSING_WILDFIRE	21803
Cleansing Wildfire	|1|R
Sorcery
Destroy target land. Its controller may search their library for a basic land card, put it onto the battlefield tapped, then shuffle.
Draw a card. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	if( player == AI ){
		td.required_subtype = SUBTYPE_BASIC;
		td.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_target0(player, card, KILL_DESTROY);
			card_instance_t* inst = get_card_instance(player, card);
			int will_tutor = 1;
			if( inst->targets[0].player == HUMAN )
				will_tutor = 1-do_dialog(inst->targets[0].player, player, card, -1, -1, " Tutor a basic land\n Pass", 0);
			if( will_tutor ){
				tutor_basic_land(inst->targets[0].player, 1, 0);
			}
			draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_LAND", 1, NULL);
}

/* CARD_ID_CLERIC_OF_CHILL_DEPTHS	21806 == 0x20027b2 card_wall_of_frost
Cleric of Chill Depths	|1|U
Creature - Merfolk Cleric 1/3
Whenever ~ blocks a creature, that creature doesn't untap during its controller's next untap step. */

/* CARD_ID_CLERIC_OF_LIFES_BOND	21807
Cleric of Life's Bond	|W|B
Creature - Vampire Cleric 2/2
Whenever another Cleric enters the battlefield under your control, you gain 1 life.
Whenever you gain life for the first time each turn, put a +1/+1 counter on ~. */

/* CARD_ID_CLIFFHAVEN_KITESAIL	21808
Cliffhaven Kitesail	|1
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature has flying.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_CLIFFHAVEN_SELL_SWORD	21809 == 0x401000 vanilla
Cliffhaven Sell-Sword	|1|W
Creature - Kor Warrior 3/1 */

/* CARD_ID_CONCERTED_DEFENSE	21810
Concerted Defense	|U
Instant
Counter target noncreature spell unless its controller pays |1 plus an additional |1 for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_confounding_conundrum(int player, int card, event_t event){
/* CARD_ID_CONFOUNDING_CONUNDRUM	21811
Confounding Conundrum	|1|U
Enchantment
When ~ enters the battlefield, draw a card.
Whenever a land enters the battlefield under an opponent's control, if that player had another land enter the battlefield under their control this turn, they return a land they control to its owner's hand. */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( get_trap_condition(1-player, TRAP_LANDS_PLAYED) > 1){
		etb_ability_global(1-player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_LAND, NULL, player, card);
	}
	if( event == EVENT_ETB_ABILITY ){
		if( trigger_cause_controller == player && trigger_cause == card ){
			draw_a_card(player);
		}
		else{
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_LAND);
			td.illegal_abilities = 0;
			td.allow_cancel = 0;
			td.allowed_controller = trigger_cause_controller;
			td.preferred_controller = trigger_cause_controller;
			td.who_chooses = trigger_cause_controller;
			DECL_INST();
			inst->number_of_targets = 0;
			if( can_target(&td) && new_pick_target(&td, "Select a land you control to return to your hand.", 0, GS_LITERAL_PROMPT) ){
				bounce_permanent(inst->targets[0].player, inst->targets[0].card);
			}
			inst->number_of_targets = 0;
		}
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_CORALHELM_CHRONICLER	21812
Coralhelm Chronicler	|2|U
Creature - Merfolk Wizard 2/2
Whenever you cast a kicked spell, draw a card, then discard a card.
When ~ enters the battlefield, look at the top five cards of your library. You may reveal a card with a kicker ability from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_COVETED_PRIZE	21813
Coveted Prize	|4|B
Sorcery
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
Search your library for a card, put it into your hand, then shuffle. If you have a full party, you may cast a spell with mana value 4 or less from your hand without paying its mana cost. */

/* CARD_ID_CRAGPLATE_BALOTH	21816
Cragplate Baloth	|5|G|G
Creature - Beast 6/6
Kicker |2|G
This spell can't be countered.
Hexproof, haste
If ~ was kicked, it enters the battlefield with four +1/+1 counters on it. */

int card_crawling_barrens(int player, int card, event_t event){
/* CARD_ID_CRAWLING_BARRENS	21817
Crawling Barrens	""
Land
|T: Add |C.
|4: Put two +1/+1 counters on ~. Then you may have it become a 0/0 Elemental creature until end of turn. It's still a land. */
  if( !is_humiliated(player, card, AL_TRIG) )
	comes_into_play_tapped(player, card, event);

  if (IS_ACTIVATING(event))
	{
	  enum
	  {
		CHOICE_MANA = 1,
		CHOICE_ANIMATE
	  } choice = DIALOG(player, card, event,
						DLG_AUTOCHOOSE_IF_1, DLG_NO_DISPLAY_FOR_AI,
						"Produce mana",
							mana_producer(player, card, EVENT_CAN_ACTIVATE),
							paying_mana(),
						"Add counters",
							!paying_mana() && can_use_activated_abilities(player, card),
							!(get_card_instance(player, card)->token_status & STATUS_LEGACY_TYPECHANGE),
						DLG_MANA(MANACOST_X(4)));

	  if (event == EVENT_CAN_ACTIVATE)
		return choice;
	  else if (choice == 0)	// cancelled
		return 0;
	  else if (choice == CHOICE_ANIMATE)
		{
		  if (event == EVENT_RESOLVE_ACTIVATION)
			{
			  card_instance_t* inst = get_card_instance(player, card);
			  add_1_1_counters(player, card, inst->parent_controller, inst->parent_card, 2);
			  choice = DIALOG(player, card, event,
								DLG_RANDOM, DLG_NO_DISPLAY_FOR_AI,
							"Animate",
								1, 1);
			  if( choice == 1 )
				{
				  animate_self(player, card, 0,0, KEYWORD_0,SP_KEYWORD_0, COLOR_TEST_0, 0);
				}
			}
		  return 0;
		}
	}

  has_subtype_if_animated_self(player, card, event, SUBTYPE_ELEMENTAL);

  return mana_producer(player, card, event);
}

/* CARD_ID_CUNNING_GEYSERMAGE	21818
Cunning Geysermage	|2|U
Creature - Human Wizard 3/2
Kicker |2|U (You may pay an additional |2|U as you cast this spell.)
When ~ enters the battlefield, if it was kicked, return up to one other target creature to its owner's hand. */

/* CARD_ID_DAUNTLESS_SURVIVOR	21819 == 0x2005e76 card_timberland_guide
Dauntless Survivor	|1|G
Creature - Human Warrior 1/1
When ~ enters the battlefield, put a +1/+1 counter on target creature. */

/* CARD_ID_DAUNTLESS_UNITY	21820
Dauntless Unity	|1|W
Instant
Kicker |1|W (You may pay an additional |1|W as you cast this spell.)
Creatures you control get +1/+1 until end of turn. If this spell was kicked, those creatures get +2/+1 until end of turn instead. */

/* CARD_ID_DEADLY_ALLIANCE	21821
Deadly Alliance	|4|B
Instant
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
Destroy target creature or planeswalker. */

/* CARD_ID_DELIBERATE	21822 == 0x200270d card_preordain
Deliberate	|1|U
Instant
Scry 2, then draw a card. */

/* CARD_ID_DEMONS_DISCIPLE	21823
Demon's Disciple	|2|B
Creature - Human Cleric 3/1
When ~ enters the battlefield, each player sacrifices a creature or planeswalker. */

/* CARD_ID_DRANAS_SILENCER	21824
Drana's Silencer	|5|B
Creature - Vampire Rogue 3/2
When ~ enters the battlefield, target creature an opponent controls gets -X/-X until end of turn, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_DRANA_THE_LAST_BLOODCHIEF	21825
Drana, the Last Bloodchief	|3|B|B
Legendary Creature - Vampire Cleric 4/4
Flying
Whenever ~ attacks, defending player chooses a nonlegendary creature card in your graveyard. You return that card to the battlefield with an additional +1/+1 counter on it. The creature is a Vampire in addition to its other types. */

/* CARD_ID_DREADWURM	21826
Dreadwurm	|4|B
Creature - Wurm Horror 5/4
Landfall - Whenever a land enters the battlefield under your control, ~ gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_EMERIA_CAPTAIN	21827
Emeria Captain	|3|W
Creature - Angel Warrior 1/1
Flying, vigilance
When ~ enters the battlefield, put a +1/+1 counter on it for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_emerias_call(int player, int card, event_t event){
/* CARD_ID_EMERIAS_CALL	21828
Emeria's Call	|4|W|W|W	(modal front)
Sorcery
Create two 4/4 |Swhite Angel Warrior creature tokens with flying. Non-Angel creatures you control gain indestructible until your next turn. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		generate_tokens_by_id(player, card, CARD_ID_ANGEL_WARRIOR, 2);

		pump_ability_t pump;
		default_pump_ability_definition(player, card, &pump, 0, 0, KEYWORD_0, SP_KEYWORD_INDESTRUCTIBLE);
		pump.paue_flags = PAUE_END_AT_THE_BEGINNING_OF_YOUR_NEXT_TURN;

		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_ANGEL;
		test.subtype_flag = DOESNT_MATCH;
		pump_ability_by_test(player, card, player, &pump, &test);

		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}

int mdfc_back_boltland(int player, int card, event_t event){
/* CARD_ID_EMERIA_SHATTERED_SKYCLAVE	21829
Emeria, Shattered Skyclave	""	(modal back)
Land
As ~ enters the battlefield, you may pay 3 life. If you don't, it enters the battlefield tapped.
|T: Add |W. */
	card_generic_boltland(player, card, event);
	return mdfc_back(player, card, event);
}

/* CARD_ID_ENIGMA_THIEF	21830
Enigma Thief	|5|U|U
Creature - Sphinx Rogue 5/5
Prowl |3|U (You may cast this spell for its prowl cost if you dealt combat damage to a player this turn with a Sphinx or Rogue.)
Flying
When ~ enters the battlefield, for each opponent, return up to one target nonland permanent that player controls to its owner's hand. */

/* CARD_ID_EXPEDITION_CHAMPION	21831
Expedition Champion	|2|R
Creature - Human Warrior 2/3
~ gets +2/+0 as long as you control another Warrior. */

/* CARD_ID_EXPEDITION_DIVINER	21832
Expedition Diviner	|3|U
Creature - Merfolk Wizard 3/2
Flying
As long as you control another Wizard, ~ has "When this creature dies, draw a card." */

/* CARD_ID_EXPEDITION_HEALER	21833
Expedition Healer	|1|W
Creature - Kor Cleric 2/2
Vigilance
~ has lifelink as long as you control another Cleric. */

/* CARD_ID_EXPEDITION_SKULKER	21834
Expedition Skulker	|1|B
Creature - Vampire Rogue 2/2
~ has deathtouch as long as you control another Rogue. */

/* CARD_ID_FARSIGHT_ADEPT	21835
Farsight Adept	|2|W
Creature - Kor Wizard 3/3
When ~ enters the battlefield, you and target opponent each draw a card. */

/* CARD_ID_FEARLESS_FLEDGLING	21836
Fearless Fledgling	|1|W
Creature - Griffin 1/1
Landfall - Whenever a land enters the battlefield under your control, put a +1/+1 counter on ~. It gains flying until end of turn. */

int card_feed_the_swarm(int player, int card, event_t event){
/* CARD_ID_FEED_THE_SWARM	21837
Feed the Swarm	|1|B
Sorcery
Destroy target creature or enchantment an opponent controls. You lose life equal to that permanent's mana value. */

	if(!IS_GS_EVENT(player, card, event))
		return 0;
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ENCHANTMENT);
	if( event == EVENT_RESOLVE_SPELL ){
		if(valid_target(&td)){
			kill_target0(player, card, KILL_DESTROY);
			card_instance_t* inst = get_card_instance(player, card);
			lose_life(player, get_cmc(inst->targets[0].player, inst->targets[0].card));
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target enchantment or creature.", 1, NULL);
}

int card_felidar_retreat(int player, int card, event_t event){
/* CARD_ID_FELIDAR_RETREAT	21838
Felidar Retreat	|3|W
Enchantment
Landfall - Whenever a land enters the battlefield under your control, choose one -
* Create a 2/2 |Swhite Cat Beast creature token.
* Put a +1/+1 counter on each creature you control. Those creatures gain vigilance until end of turn. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
							"Cat Beast", 1, 1,
							"+1/+1 counters", 1, 1);
		switch (choice)
		{
			case 1:
				generate_token_by_id(player, card, CARD_ID_CAT_BEAST);
				break;
			case 2:
				;int count = active_cards_count[player]-1;
				while( count > -1 ){
						if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) ){
							add_counters(player, card, player, count, COUNTER_P1_P1, 1);
							pump_ability_until_eot_no_repeat(player, card, player, count, KEYWORD_0, SP_KEYWORD_VIGILANCE);
						}
						count--;
				}
				break;
			default: break;
		}
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_FIELD_RESEARCH	21839
Field Research	|2|U
Sorcery
Kicker |2|U (You may pay an additional |2|U as you cast this spell.)
Draw two cards. If this spell was kicked, draw three cards instead. */

/* CARD_ID_FIREBLADE_CHARGER	21840
Fireblade Charger	|R
Creature - Goblin Warrior 1/1
As long as ~ is equipped, it has haste.
When ~ dies, it deals damage equal to its power to any target. */

/* CARD_ID_FISSURE_WIZARD	21841 == 0x2007663 card_viashino_racketeer
Fissure Wizard	|1|R
Creature - Goblin Wizard 2/1
When ~ enters the battlefield, you may discard a card. If you do, draw a card. */

/* CARD_ID_FORSAKEN_MONUMENT	21842
Forsaken Monument	|5
Legendary Artifact
Colorless creatures you control get +2/+2.
Whenever you tap a permanent for |C, add an additional |C.
Whenever you cast a colorless spell, you gain 2 life. */

/* CARD_ID_GEODE_RAGER	21843
Geode Rager	|4|R|R
Creature - Elemental 4/3
First strike
Landfall - Whenever a land enters the battlefield under your control, goad each creature target player controls. (Until your next turn, those creatures attack each combat if able and attack a player other than you if able.) */

/* CARD_ID_GHASTLY_GLOOMHUNTER	21844
Ghastly Gloomhunter	|1|B
Creature - Zombie Bat 1/1
Kicker |3|B (You may pay an additional |3|B as you cast this spell.)
Flying, lifelink
If ~ was kicked, it enters the battlefield with two +1/+1 counters on it. */

/* CARD_ID_GLACIAL_GRASP	21845
Glacial Grasp	|2|U
Instant
Tap target creature. Its controller mills two cards. That creature doesn't untap during its controller's next untap step. (They put the top two cards of their library into their graveyard.)
Draw a card. */

int card_glasspool_mimic(int player, int card, event_t event){
/* CARD_ID_GLASSPOOL_MIMIC	21846
Glasspool Mimic	|2|U	(modal front)
Creature - Shapeshifter Rogue 0/0
You may have ~ enter the battlefield as a copy of a creature you control, except it's a Shapeshifter Rogue in addition to its other types. */
	if(event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = player;
		td.allow_cancel = 1;
		if( enters_the_battlefield_as_copy_of_any(player, card, event, &td, "ASHNODS_BATTLEGEAR") ){
			int legacy = add_a_subtype_permanently(player, card, player, card, SUBTYPE_ROGUE);
			if( legacy > -1 )
				get_card_instance(player, legacy)->targets[2].card = SUBTYPE_SHAPESHIFTER;
		}
		return 0;
	}
	enters_the_battlefield_as_copy_of_any(player, card, event, NULL, "ASHNODS_BATTLEGEAR");
	return mdfc_front(player, card, event);
}
/* CARD_ID_GLASSPOOL_SHORE	21847	// mdfc_back_etb_tapped_land()
Glasspool Shore	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |U. */

/* CARD_ID_GNARLID_COLONY	21848
Gnarlid Colony	|1|G
Creature - Beast 2/2
Kicker |2|G (You may pay an additional |2|G as you cast this spell.)
If ~ was kicked, it enters the battlefield with two +1/+1 counters on it.
Each creature you control with a +1/+1 counter on it has trample. */

/* CARD_ID_GOBLIN_CONSTRUCT	21849
Goblin Construct	""(token)
Artifact Creature - Goblin Construct 0/1
This creature can't block.
At the beginning of your upkeep, this creature deals 1 damage to you. */

/* CARD_ID_GOMA_FADA_VANGUARD	21850
Goma Fada Vanguard	|1|R
Creature - Human Warrior 2/2
Whenever ~ attacks, target creature an opponent controls with power less than or equal to the number of Warriors you control can't block this turn. */

/* CARD_ID_GRAKMAW_SKYCLAVE_RAVAGER	21851
Grakmaw, Skyclave Ravager	|1|B|G
Legendary Creature - Hydra Horror 0/0
~ enters the battlefield with three +1/+1 counters on it.
Whenever another creature you control dies, if it had a +1/+1 counter on it, put a +1/+1 counter on ~.
When ~ dies, create an X/X |Sblack and |Sgreen Hydra creature token, where X is the number of +1/+1 counters on ~. */

/* CARD_ID_GROTAG_BUG_CATCHER	21852
Grotag Bug-Catcher	|1|R
Creature - Goblin Warrior 1/2
Trample
Whenever ~ attacks, it gets +1/+0 until end of turn for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_GROTAG_NIGHT_RUNNER	21853
Grotag Night-Runner	|2|R
Creature - Goblin Rogue 2/3
Whenever ~ deals combat damage to a player, exile the top card of your library. You may play that card this turn. */

/* CARD_ID_GUUL_DRAZ_MUCKLORD	21854 == 0x200f255 card_lawless_broker
Guul Draz Mucklord	|2|B
Creature - Crocodile 2/3
When ~ dies, put a +1/+1 counter on target creature you control. */

/* CARD_ID_HAGRA_CONSTRICTOR	21855
Hagra Constrictor	|2|B
Creature - Snake 0/0
~ enters the battlefield with two +1/+1 counters on it.
Each creature you control with a +1/+1 counter on it has menace. (A creature with menace can't be blocked except by two or more creatures.) */

int card_hagra_mauling(int player, int card, event_t event){
/* CARD_ID_HAGRA_MAULING	21856
Hagra Mauling	|2|B|B	(modal front)
Instant
This spell costs |1 less to cast if an opponent controls no basic lands.
Destroy target creature. */
	/*if( event == EVENT_MODIFY_COST )	// not right for how these costs are computed
		if( count_basic_lands(1-player, -1) == 0 )
			COST_COLORLESS--;*/

	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	if( event == EVENT_PLAY_FIRST_HALF )
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			kill_target0(player, card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td1, "TARGET_CREATURE", 1, NULL));
}
/* CARD_ID_HAGRA_BROODPIT	21857	// mdfc_back_etb_tapped_land()
Hagra Broodpit	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |B. */

/* CARD_ID_HIGHBORN_VAMPIRE	21858 == 0x401000 vanilla
Highborn Vampire	|3|B
Creature - Vampire Warrior 4/3 */

/* CARD_ID_INORDINATE_RAGE	21859
Inordinate Rage	|1|R
Instant
Target creature gets +3/+2 until end of turn. Scry 1. */

int card_inscription_of_abundance(int player, int card, event_t event){
/* CARD_ID_INSCRIPTION_OF_ABUNDANCE	21860
Inscription of Abundance	|1|G
Instant
Kicker |2|G
Choose one. If this spell was kicked, choose any number instead.
* Put two +1/+1 counters on target creature.
* Target player gains X life, where X is the greatest power among creatures they control.
* Target creature you control fights target creature you don't control. */
	kicker(player, card, event, MANACOST_XG(2, 1));
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td_creature, td_control, td_dont_control, td_player;
	default_target_definition(player, card, &td_creature, TYPE_CREATURE);
	td_player = td_control = td_dont_control = td_creature;
	td_dont_control.allowed_controller = 1-player;
	td_control.allowed_controller = player;
	td_player.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_CAN_CAST ){
		if( !can_target(&td_creature) &&
			!can_target(&td_player) &&
			!(can_target(&td_control) &&
			can_target(&td_dont_control)) )
		return 0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int choice = 0;
		int8_t choice_bits = 0;
		do{
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL,
							"Two +1/+1 counters", 	can_target(&td_creature) && !(choice_bits & 1<<1), 1,
							"Gain life", 			can_target(&td_player) && !(choice_bits & 1<<2), 1,
							"Fight",				can_target(&td_control) && can_target(&td_dont_control) && !(choice_bits & 1<<3), !kicked(player, card) || (choice_bits & 1),
							"Done",					kicked(player,card), -5
			);
			if( choice > 0 && choice < 4 )
				choice_bits |= 1<<choice;
		}while(kicked(player, card) && choice && choice < 4 && num_bits_set(choice_bits) < 3);

		if( !choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice_bits & 1<<1 ){
			new_pick_target(&td_creature, "Select a creature to gain counters.", 1, 1 | GS_LITERAL_PROMPT);
		}
		if( choice_bits & 1<<2 ){
			new_pick_target(&td_player, "TARGET_PLAYER", 2, 1);
		}
		if( choice_bits & 1<<3 ){
			if( new_pick_target(&td_control, "TARGET_CREATURE_YOU_CONTROL", 3, 1) )
				new_pick_target(&td_dont_control, "Select target creature you don't control.", 4, 1 | GS_LITERAL_PROMPT);
		}
		set_inst_info(get_card_instance(player, card), CARD_ID_INSCRIPTION_OF_ABUNDANCE, 0, choice_bits);
	}
	if( event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		int choice_bits = inst_info(inst, CARD_ID_INSCRIPTION_OF_ABUNDANCE).data2;
		if( (choice_bits & (1<<1)) && validate_arbitrary_target(&td_creature, inst->targets[1].player, inst->targets[1].card) ){
			add_1_1_counters(player, card, inst->targets[1].player, inst->targets[1].card, 2);
		}
		if( (choice_bits & (1<<2)) && validate_arbitrary_target(&td_player, inst->targets[2].player, inst->targets[2].card) ){
			gain_life(inst->targets[2].player, get_highest_power(inst->targets[2].player));
		}
		if( (choice_bits & (1<<3)) && validate_arbitrary_target(&td_control, inst->targets[3].player, inst->targets[3].card) && validate_arbitrary_target(&td_dont_control, inst->targets[4].player, inst->targets[4].card) ){
			fight(inst->targets[3].player, inst->targets[3].card, inst->targets[4].player, inst->targets[4].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);	// GS_CAN_TARGET handled in EVENT_CAN_CAST handler above
}

int card_inscription_of_insight(int player, int card, event_t event){
/* CARD_ID_INSCRIPTION_OF_INSIGHT	21861
Inscription of Insight	|3|U
Sorcery
Kicker |2|U|U
Choose one. If this spell was kicked, choose any number instead.
* Return up to two target creatures to their owners' hands.
* Scry 2, then draw two cards.
* Target player creates an X/X |Sblue Illusion creature token, where X is the number of cards in their hand. */
	kicker(player, card, event, MANACOST_XU(2, 2));
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td_creature, td_player;
	default_target_definition(player, card, &td_creature, TYPE_CREATURE);

	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int choice = 0;
		int8_t choice_bits = 0;
		do{
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL,
							"Bounce creatures", 	(!IS_AI(player) || can_target(&td_creature)) && !(choice_bits & 1<<1), 1,
							"Scry 2 & draw", 		!(choice_bits & 1<<2), 1,
							"Illusion token",		can_target(&td_player) && !(choice_bits & 1<<3), 1,
							"Done",					kicked(player,card), -5
			);
			if( choice > 0 && choice < 4 )
				choice_bits |= 1<<choice;
		}while(kicked(player, card) && choice && choice < 4 && num_bits_set(choice_bits) < 3);

		if( !choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice_bits & 1<<1 ){
			DECL_INST();
			if( new_pick_target(&td_creature, "Select a creature to bounce.", 0, GS_LITERAL_PROMPT) ){
				state_untargettable(inst->targets[0].player, inst->targets[0].card, 1);
				if( can_target(&td_creature) )
					new_pick_target(&td_creature, "Select a creature to bounce.", 1, GS_LITERAL_PROMPT);
				state_untargettable(inst->targets[0].player, inst->targets[0].card, 0);
			}
		}
		if( choice_bits & 1<<3 ){
			new_pick_target(&td_player, "TARGET_PLAYER", 3, 1);
		}
		set_inst_info(get_card_instance(player, card), CARD_ID_INSCRIPTION_OF_INSIGHT, 0, choice_bits);
	}
	if( event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		int choice_bits = inst_info(inst, CARD_ID_INSCRIPTION_OF_INSIGHT).data2;
		if( (choice_bits & 1<<1) && validate_arbitrary_target(&td_creature, inst->targets[0].player, inst->targets[0].card) ){
			bounce_permanent(inst->targets[0].player, inst->targets[0].card);
			if( validate_arbitrary_target(&td_creature, inst->targets[1].player, inst->targets[1].card) )
				bounce_permanent(inst->targets[1].player, inst->targets[1].card);
		}
		if( choice_bits & 1<<2 ){
			scry(player, 2);
			draw_cards(player, 2);
		}
		if( (choice_bits & 1<<3) && validate_arbitrary_target(&td_player, inst->targets[3].player, inst->targets[3].card) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ILLUSION_TOKEN, &token);
			token.pow = token.tou = hand_count[inst->targets[3].player];
			token.t_player = inst->targets[3].player;
			token.special_infos = 66;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_inscription_of_ruin(int player, int card, event_t event){
/* CARD_ID_INSCRIPTION_OF_RUIN	21862
Inscription of Ruin	|2|B
Sorcery
Kicker |2|B|B
Choose one. If this spell was kicked, choose any number instead.
* Target opponent discards two cards.
* Return target creature card with mana value 2 or less from your graveyard to the battlefield.
* Destroy target creature with mana value 3 or less. */
	kicker(player, card, event, MANACOST_XB(2, 2));
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td_creature, td_player;
	default_target_definition(player, card, &td_creature, TYPE_CREATURE);
	td_creature.extra = 3;
	td_creature.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;

	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;

	test_definition_t test_grave;
	new_default_test_definition(&test_grave, TYPE_CREATURE, "Select a creature card.");
	test_grave.cmc = 3;
	test_grave.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	if( event == EVENT_CAN_CAST ){
		if( !opponent_is_valid_target(player, card) &&
			!new_special_count_grave(player, &test_grave) &&
			!can_target(&td_creature) )
		return 0;
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int choice = 0;
		int8_t choice_bits = 0;
		do{choice = DIALOG(player, card, event, DLG_RANDOM, DLG_OMIT_ILLEGAL,
							"Opponent discards", 				opponent_is_valid_target(player, card) && !(choice_bits & 1<<1), 1,
							"Return creature from grave", 		new_special_count_grave(player, &test_grave) && !(choice_bits & 1<<2), 1,
							"Kill creature cmc <= 3",			can_target(&td_creature) && !(choice_bits & 1<<3), 1,
							"Done",								kicked(player,card), -5
			);
			if( choice > 0 && choice < 4 )
				choice_bits |= 1<<choice;
		}while(kicked(player, card) && choice && choice < 4 && num_bits_set(choice_bits) < 3);

		if( !choice ){
			spell_fizzled = 1;
			return 0;
		}
		DECL_INST();
		if( choice_bits & 1<<1 ){
			inst->number_of_targets = 0;
			target_opponent(player, card);
			inst->targets[1] = inst->targets[0];
		}
		if( choice_bits & 1<<2 ){
			inst->number_of_targets = 0;
			generic_spell(player, card, event, GS_GRAVE_RECYCLER, NULL, NULL, 1, &test_grave);
			if( spell_fizzled != 1 ){
				int iid =  get_grave(player)[inst->targets[0].player];
				ai_modifier += cards_ptr[iid]->ai_base_value;
			}
		}
		if( choice_bits & 1<<3 ){
			new_pick_target(&td_creature, "Select a creature with mana value 3 or less.", 3, 1 | GS_LITERAL_PROMPT);
		}
	/*	if( !spell_fizzled ){
			inst->number_of_targets = 0;
			if( validate_arbitrary_target(&td_player, inst->targets[1].player, inst->targets[1].card) )
				inst->number_of_targets++;
			if( validate_target_from_grave_source(player, card, player, 0) > -1 )
				inst->number_of_targets++;
			if( validate_arbitrary_target(&td_creature, inst->targets[3].player, inst->targets[3].card) )
				inst->number_of_targets++;
		}*/
		set_inst_info(inst, CARD_ID_INSCRIPTION_OF_RUIN, 0, choice_bits);
	}
	if( event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		int choice_bits = inst_info(inst, CARD_ID_INSCRIPTION_OF_RUIN).data2;
		if( (choice_bits & 1<<1) && validate_arbitrary_target(&td_player, inst->targets[1].player, inst->targets[1].card) ){
			discard(inst->targets[1].player, DISC_CAUSED, 2);
		}
		if( choice_bits & 1<<2 ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		if( (choice_bits & 1<<3) && validate_arbitrary_target(&td_creature, inst->targets[3].player, inst->targets[3].card) ){
			kill_card(inst->targets[3].player, inst->targets[3].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* CARD_ID_IRIDESCENT_HORNBEETLE	21863
Iridescent Hornbeetle	|4|G
Creature - Insect 3/4
At the beginning of your end step, create a 1/1 |Sgreen Insect creature token for each +1/+1 counter you've put on creatures under your control this turn. */

int card_jace_mirror_mage(int player, int card, event_t event){
/* CARD_ID_JACE_MIRROR_MAGE	21864
Jace, Mirror Mage	|1|U|U
Legendary Planeswalker - Jace (4)
Kicker |2
When ~ enters the battlefield, if ~ was kicked, create a token that's a copy of ~, except it's not legendary and its starting loyalty is 1.
+1: Scry 2.
0: Draw a card and reveal it. Remove a number of loyalty counters equal to that card's mana value from ~. */
	kicker(player, card, event, MANACOST_X(2));
	if( event == EVENT_RESOLVE_SPELL ){
		if( kicked(player, card) ){
			token_generation_t token;
			copy_token_definition(player, card, &token, player, card);
			token.action = TOKEN_ACTION_ISNT_LEGENDARY | TOKEN_ACTION_RECORD_SOURCE_ID;
			generate_token(&token);
		}
	}
	if( event == EVENT_STATIC_EFFECTS && !is_legendary(player, card) )
		check_legend_rule(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		DECL_INST();
		int counters = inst->damage_source_card == CARD_ID_JACE_MIRROR_MAGE ? 1 : 4;
		return planeswalker(player, card, event, counters);
	}

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_SCRY = 1,
		CHOICE_DRAW,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Scry 2", 					1, 		5, 	+1,
							"Draw and reveal", 		1, 		6, 	0);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_SCRY ){
			scry(player, 2);
		}

		if( choice == CHOICE_DRAW ){
			if( get_grave(player)[0] != -1 )
				reveal_card_iid(player, card, get_grave(player)[0]);
			int card_added = draw_a_card(player);
			if(card_added != -1){
				DECL_INST();
				remove_counters(player, card, inst->parent_controller, inst->parent_card, COUNTER_LOYALTY, get_cmc(player, card_added));
			}
		}

	}

	return planeswalker(player, card, event, 4);
}

/* CARD_ID_JORAGA_VISIONARY	21865 == 0x2003c4d card_carven_caryatid
Joraga Visionary	|3|G
Creature - Elf Wizard 3/2
When ~ enters the battlefield, draw a card. */

/* CARD_ID_JOURNEY_TO_OBLIVION	21866
Journey to Oblivion	|4|W
Enchantment
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
When ~ enters the battlefield, exile target nonland permanent an opponent controls until ~ leaves the battlefield. */

int card_jwari_disruption(int player, int card, event_t event){
/* CARD_ID_JWARI_DISRUPTION	21867
Jwari Disruption	|1|U	(modal front)
Instant
Counter target spell unless its controller pays |1. */
	if( !MDFC_EVENT(player, card, event) )
		return 0;

	if(event == EVENT_PLAY_FIRST_HALF ){
		return counterspell(player, card, EVENT_CAST_SPELL, NULL, 0);
	}
	if (event == EVENT_RESOLVE_SPELL){
	  counterspell_resolve_unless_pay_x(player, card, NULL, 0, 1);
	  kill_card(player, card, KILL_DESTROY);
	  return 0;
	}

	return mdfc_front_conditional(player, card, event, counterspell(player, card, EVENT_CAN_CAST, NULL, 0));
}

/* CARD_ID_JWARI_RUINS	21868	// mdfc_back_etb_tapped_land()
Jwari Ruins	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |U. */

/* CARD_ID_KABIRA_OUTRIDER	21869
Kabira Outrider	|3|W
Creature - Human Warrior 3/3
When ~ enters the battlefield, target creature gets +1/+1 until end of turn for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_kabira_takedown(int player, int card, event_t event){
/* CARD_ID_KABIRA_TAKEDOWN	21870
Kabira Takedown	|1|W	(modal front)
Instant
~ deals damage equal to the number of creatures you control to target creature or planeswalker. */
	if (!MDFC_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL);

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td))
		damage_target0(player, card, count_subtype(player, TYPE_CREATURE, -1));
	  kill_card(player, card, KILL_DESTROY);
	}

  return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE_OR_PLANESWALKER", 1, NULL));
}
/* CARD_ID_KABIRA_PLATEAU	21871
Kabira Plateau	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |W. */

/* CARD_ID_KARGAN_INTIMIDATOR	21872
Kargan Intimidator	|1|R
Creature - Human Warrior 3/1
Cowards can't block Warriors.
|1: Choose one that hasn't been chosen this turn -
* ~ gets +1/+1 until end of turn.
* Target creature becomes a Coward until end of turn.
* Target Warrior gains trample until end of turn. */

/* CARD_ID_KARGAN_WARLEADER	21873
Kargan Warleader	|1|R|W
Creature - Human Warrior 3/3
Other Warriors you control get +1/+1. */

/* CARD_ID_KAZA_ROIL_CHASER	21874
Kaza, Roil Chaser	|U|R
Legendary Creature - Human Wizard 1/2
Flying, haste
|T: The next instant or sorcery spell you cast this turn costs |X less to cast, where X is the number of Wizards you control as this ability resolves. */

int card_kazandu_mammoth(int player, int card, event_t event){
/* CARD_ID_KAZANDU_MAMMOTH	21875
Kazandu Mammoth	|1|G|G	(modal front)
Creature - Elephant 3/3
Landfall - Whenever a land enters the battlefield under your control, ~ gets +2/+2 until end of turn. */
	card_steppe_lynx(player, card, event);
	return mdfc_front(player, card, event);
}

/* CARD_ID_KAZANDU_VALLEY	21876
Kazandu Valley	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_KAZANDU_NECTARPOT	21877 == 0x200e0e9 card_jaddi_offshoot
Kazandu Nectarpot	|1|G
Creature - Insect 1/3
Landfall - Whenever a land enters the battlefield under your control, you gain 1 life. */

/* CARD_ID_KAZANDU_STOMPER	21878
Kazandu Stomper	|5|G
Creature - Beast 6/5
Trample
When ~ enters the battlefield, return up to two lands you control to their owner's hand. */

int card_kazuuls_fury(int player, int card, event_t event){
/* CARD_ID_KAZUULS_FURY	21879
Kazuul's Fury	|2|R	(modal front)
Instant
As an additional cost to cast this spell, sacrifice a creature.
~ deals damage equal to the sacrificed creature's power to any target. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_PLAY_FIRST_HALF && affect_me(player, card) ){
		instance->number_of_targets = 0;
		test_definition_t test;
		new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
		int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &test);
		if (!sac){
			cancel = 1;
			return 0;
		}
		if( pick_target(&td1, "TARGET_ANY") ){
			set_inst_info(instance, CARD_ID_KAZUULS_FURY, get_power(BYTE2(sac), BYTE3(sac)), 0);
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
		else{
			state_untargettable(BYTE2(sac), BYTE3(sac), 1);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td1) ){
			damage_target0(player, card, inst_info(instance, CARD_ID_KAZUULS_FURY).data);
		}
		kill_card(player, card, KILL_DESTROY );
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET | GS_SAC_CREATURE_AS_COST, &td1, NULL, 1, NULL));
}

/* CARD_ID_KAZUULS_CLIFFS	21880
Kazuul's Cliffs	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |R. */

int card_khalni_ambush(int player, int card, event_t event){
/* CARD_ID_KHALNI_AMBUSH	21881
Khalni Ambush	|2|G	(modal front)
Instant
Target creature you control fights target creature you don't control. (Each deals damage equal to its power to the other.) */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = 1-player;
	td1.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);


	if( event == EVENT_PLAY_FIRST_HALF ){
		instance->number_of_targets = 0;
		if( new_pick_target(&td, "Select target creature you control.", 0, 1 | GS_LITERAL_PROMPT) ){
			new_pick_target(&td1, "Select target creature opponent controls.", 1, 1 | GS_LITERAL_PROMPT);
		}
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td1, 1) ){
			fight(instance->targets[0].player, instance->targets[0].card, instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL) && can_target(&td1));
}

/* CARD_ID_KHALNI_TERRITORY	21882
Khalni Territory	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_KITESAIL_CLERIC	21883
Kitesail Cleric	|W
Creature - Kor Cleric 1/1
Kicker |2|W (You may pay an additional |2|W as you cast this spell.)
Flying
When ~ enters the battlefield, if it was kicked, tap up to two target creatures. */

/* CARD_ID_KOR_BLADEMASTER	21884
Kor Blademaster	|1|W
Creature - Kor Warrior 1/1
Double strike
Equipped Warriors you control have double strike. */

/* CARD_ID_KOR_CELEBRANT	21885
Kor Celebrant	|2|W
Creature - Kor Cleric 1/4
Whenever ~ or another creature enters the battlefield under your control, you gain 1 life. */

int card_legion_angel(int player, int card, event_t event){
/* CARD_ID_LEGION_ANGEL	21887
Legion Angel	|2|W|W
Creature - Angel Warrior 4/3
Flying
When ~ enters the battlefield, you may reveal a card you own named ~ from outside the game and put it into your hand. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	if(event == EVENT_ETB_ABILITY){
		int iid = get_card_instance(player, card)->internal_card_id;
		int card_added = add_card_to_hand(player, iid);
		reveal_card(player, card, player, card_added);
	}
	return 0;
}

int card_leyline_tyrant(int player, int card, event_t event){
/* CARD_ID_LEYLINE_TYRANT	21888
Leyline Tyrant	|2|R|R
Creature - Dragon 4/4
Flying
You don't lose unspent |Sred mana as steps and phases end.
When ~ dies, you may pay any amount of |R. When you do, it deals that much damage to any target. */
	if (event == EVENT_MANA_POOL_DRAINING && !is_humiliated(player, card, AL_STATIC))
		mana_doesnt_drain_from_pool[player][COLOR_RED] |= MANADRAIN_DOESNT_DRAIN;

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		if( new_pick_target(&td, "TARGET_ANY", 0, 1) ){
			int amt;
			if((amt = charge_mana_for_activated_ability_while_resolving(player, card, event, MANACOST_R(-1))) > 0){
				damage_target0(player, card, amt);
			}
		}
	}
	return 0;
}

/* CARD_ID_LINVALA_SHIELD_OF_SEA_GATE	21889
Linvala, Shield of Sea Gate	|1|W|U
Legendary Creature - Angel Wizard 3/3
Flying
At the beginning of combat on your turn, if you have a full party, choose target nonland permanent an opponent controls. Until your next turn, it can't attack or block, and its activated abilities can't be activated.
Sacrifice ~: Choose hexproof or indestructible. Creatures you control gain that ability until end of turn. */

/* CARD_ID_LITHOFORM_BLIGHT	21890
Lithoform Blight	|1|B
Enchantment - Aura
Enchant land
When ~ enters the battlefield, draw a card.
Enchanted land loses all land types and abilities and has "|T: Add |C" and "|T, Pay 1 life: Add one mana of any color." */

/* CARD_ID_LITHOFORM_ENGINE	21891
Lithoform Engine	|4
Legendary Artifact
|2, |T: Copy target activated or triggered ability you control. You may choose new targets for the copy.
|3, |T: Copy target instant or sorcery spell you control. You may choose new targets for the copy.
|4, |T: Copy target permanent spell you control. (The copy becomes a token.) */

/* CARD_ID_LIVING_TEMPEST	21892 == 0x200cb63 card_ashcoat_bear
Living Tempest	|4|U
Creature - Elemental 3/3
Flash
Flying */

/* CARD_ID_LULLMAGES_DOMINATION	21893
Lullmage's Domination	|X|U|U|U
Sorcery
This spell costs |3 less to cast if it targets a creature whose controller has eight or more cards in their graveyard.
Gain control of target creature with mana value X. */

/* CARD_ID_LULLMAGES_FAMILIAR	21894
Lullmage's Familiar	|1|G|U
Creature - Beast 2/4
|T: Add |G or |U.
Whenever you cast a kicked spell, you gain 2 life. */

int card_luminarch_aspirant(int player, int card, event_t event){
/* CARD_ID_LUMINARCH_ASPIRANT	21895
Luminarch Aspirant	|1|W
Creature - Human Cleric 1/1
At the beginning of combat on your turn, put a +1/+1 counter on target creature you control. */
	if( beginning_of_combat(player, card, event, player) ){
		DECL_INST();
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allowed_controller = player;
		td.allow_cancel = 0;

		inst->number_of_targets = 0;

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE_YOU_CONTROL", 0,0) ){
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
	}
	return 0;
}

int card_maddening_cacophony(int player, int card, event_t event){
/* CARD_ID_MADDENING_CACOPHONY	21896
Maddening Cacophony	|1|U
Sorcery
Kicker |3|U
Each opponent mills eight cards. If this spell was kicked, instead each opponent mills half their library, rounded up. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	kicker(player, card, event, MANACOST_XU(3, 1));

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += 96;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		mill( 1-player, kicked(player, card) ? round_up_value(count_deck(1-player)) : 8 );
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_magmatic_channeler(int player, int card, event_t event){
/* CARD_ID_MAGMATIC_CHANNELER	21897
Magmatic Channeler	|1|R
Creature - Human Wizard 1/3
As long as there are four or more instant and/or sorcery cards in your graveyard, ~ gets +3/+1.
|T, Discard a card: Exile the top two cards of your library, then choose one of them. You may play that card this turn. */
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && count_graveyard_by_type(player, TYPE_SPELL) >= 4 )
		event_result += event == EVENT_POWER ? 3 : 1;

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		int iids[2] = {deck_ptr[player][0], deck_ptr[player][1]};
		int pos = reveal_top_cards_of_library_and_choose(player, card, player, 2, 1, TUTOR_RFG, 1, TUTOR_RFG, 0, &test);
		int id = cards_data[iids[pos]].id;
		if( id != -1)
			create_may_play_card_from_exile_effect(player, card, player, id, MPCFE_UNTIL_EOT);
	}
	return generic_activated_ability(player, card, event, GAA_UNTAPPED|GAA_DISCARD, MANACOST0, 0, NULL, NULL);
}

int card_makindi_ox(int player, int card, event_t event){
/* CARD_ID_MAKINDI_OX	21898
Makindi Ox	|4|W
Creature - Ox 4/4
Landfall - Whenever a land enters the battlefield under your control, tap target creature an opponent controls. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t* inst = get_card_instance(player, card);

		if (can_target(&td) && pick_target(&td, "TARGET_CREATURE_OPPONENT_CONTROLS")){
			tap_card(inst->targets[0].player, inst->targets[0].card);
		}
		inst->number_of_targets = 0;
	}

	return 0;
}

int card_makindi_stampede(int player, int card, event_t event){
/* CARD_ID_MAKINDI_STAMPEDE	21899
Makindi Stampede	|3|W|W	(modal front)
Sorcery
Creatures you control get +2/+2 until end of turn. */
	if( !MDFC_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		pump_creatures_until_eot(player, card, player, 0, 2, 2, KEYWORD_0, SP_KEYWORD_0, NULL);
		kill_card(player, card, KILL_DESTROY);
	}
	return mdfc_front(player, card, event);
}
/* CARD_ID_MAKINDI_MESAS	21900
Makindi Mesas	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |W. */

/* CARD_ID_MALAKIR_BLOOD_PRIEST	21901
Malakir Blood-Priest	|1|B
Creature - Vampire Cleric 2/1
When ~ enters the battlefield, each opponent loses X life and you gain X life, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

static int malakir_rebirth_legacy(int player, int card, event_t event){
	card_instance_t *instance = get_card_instance(player, card);

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		seek_grave_for_id_to_reanimate(instance->targets[0].player, card, instance->targets[0].player, cards_data[instance->targets[0].card].id,
										REANIMATE_TAP);
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
static int malakir_rebirth_effect(int player, int card, event_t event){
	if(event == EVENT_GRAVEYARD_FROM_PLAY){
		card_instance_t *instance;
		if( (instance = in_play(player, card)) && instance->damage_target_player != -1 ){
			if( affect_me( instance->damage_target_player, instance->damage_target_card) ){
				if( is_this_dying(instance->damage_target_player, instance->damage_target_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card) ){
					int legacy = create_legacy_effect(player, card, &malakir_rebirth_legacy);
					card_instance_t *leg = get_card_instance(player, legacy);
					leg->targets[0].player = get_owner(instance->damage_target_player, instance->damage_target_card);
					leg->targets[0].card = get_original_internal_card_id(instance->damage_target_player, instance->damage_target_card);
					leg->targets[11].player = 1; // For "resolve_gfp_ability"
				}
			}
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_DESTROY);
	return 0;
}
int card_malakir_rebirth(int player, int card, event_t event){
/* CARD_ID_MALAKIR_REBIRTH	21902
Malakir Rebirth	|B	(modal front)
Instant
Choose target creature. You lose 2 life. Until end of turn, that creature gains "When this creature dies, return it to the battlefield tapped under its owner's control." */
	if (!MDFC_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if (event == EVENT_RESOLVE_SPELL){
		if (valid_target(&td)){
			DECL_INST();
			create_targetted_legacy_effect(player, card, &malakir_rebirth_effect, inst->targets[0].player, inst->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL));
}

/* CARD_ID_MALAKIR_MIRE	21903
Malakir Mire	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |B. */

/* CARD_ID_MARAUDING_BLIGHT_PRIEST	21904 == 0x200e6ca card_cliffhaven_vampire
Marauding Blight-Priest	|2|B
Creature - Vampire Cleric 3/2
Whenever you gain life, each opponent loses 1 life. */

/* CARD_ID_MASTER_OF_WINDS	21905
Master of Winds	|2|U|U
Creature - Sphinx Wizard 1/4
Flying
When ~ enters the battlefield, draw two cards, then discard a card.
Whenever you cast an instant, sorcery, or Wizard spell, you may have ~'s base power and toughness become 4/1 or 1/4 until end of turn. */

/* CARD_ID_MAUL_OF_THE_SKYCLAVES	21906
Maul of the Skyclaves	|2|W
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +2/+2 and has flying and first strike.
Equip |2|W|W */

/* CARD_ID_MERFOLK_FALCONER	21907
Merfolk Falconer	|3|U|U
Creature - Merfolk Wizard 4/4
Flying
Whenever you cast a kicked spell, scry 2. */

/* CARD_ID_MERFOLK_WINDROBBER	21908
Merfolk Windrobber	|U
Creature - Merfolk Rogue 1/1
Flying
Whenever ~ deals combat damage to a player, that player mills a card. (They put the top card of their library into their graveyard.)
Sacrifice ~: Draw a card. Activate only if an opponent has eight or more cards in their graveyard. */

/* CARD_ID_MESA_LYNX	21909
Mesa Lynx	|1|W
Creature - Cat 2/1
As long as it's not your turn, ~ gets +0/+2. */

/* CARD_ID_MIGHT_OF_MURASA	21910
Might of Murasa	|1|G
Instant
Kicker |2|G (You may pay an additional |2|G as you cast this spell.)
Target creature gets +3/+3 until end of turn. If this spell was kicked, that creature gets +5/+5 until end of turn instead. */

/* CARD_ID_MIND_CARVER	21911
Mind Carver	|B
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +1/+0. It gets +3/+1 instead as long as an opponent has eight or more cards in their graveyard.
Equip |2|B */

/* CARD_ID_MIND_DRAIN	21912
Mind Drain	|2|B
Sorcery
Target opponent discards two cards, mills a card, and loses 1 life. You gain 1 life. (To mill a card, a player puts the top card of their library into their graveyard.) */

/* CARD_ID_MOLTEN_BLAST	21913
Molten Blast	|2|R
Instant
Choose one -
* ~ deals 2 damage to target creature or planeswalker.
* Destroy target artifact. */

/* CARD_ID_MORAUG_FURY_OF_AKOUM	21914
Moraug, Fury of Akoum	|4|R|R
Legendary Creature - Minotaur Warrior 6/6
Each creature you control gets +1/+0 for each time it has attacked this turn.
Landfall - Whenever a land enters the battlefield under your control, if it's your main phase, there's an additional combat phase after this phase. At the beginning of that combat, untap all creatures you control. */

/* CARD_ID_MOSS_PIT_SKELETON	21915
Moss-Pit Skeleton	|B|G
Creature - Plant Skeleton 2/2
Kicker |3 (You may pay an additional |3 as you cast this spell.)
If ~ was kicked, it enters the battlefield with three +1/+1 counters on it.
Whenever one or more +1/+1 counters are put on a creature you control, if ~ is in your graveyard, you may put ~ on top of your library. */

/* CARD_ID_MURASA_BRUTE	21916 == 0x401000 vanilla
Murasa Brute	|2|G
Creature - Troll Warrior 3/3 */

/* CARD_ID_MURASA_ROOTGRAZER	21917
Murasa Rootgrazer	|G|W
Creature - Beast 2/3
Vigilance
|T: You may put a basic land card from your hand onto the battlefield.
|T: Return target basic land you control to its owner's hand. */

/* CARD_ID_MURASA_SPROUTLING	21918
Murasa Sproutling	|2|G
Creature - Plant Elemental 3/3
Kicker |1|G (You may pay an additional |1|G as you cast this spell.)
When ~ enters the battlefield, if it was kicked, return target card with a kicker ability from your graveyard to your hand. */

int card_myriad_construct(int player, int card, event_t event){
/* CARD_ID_MYRIAD_CONSTRUCT	21919
Myriad Construct	|4
Artifact Creature - Construct 4/4
Kicker |3
If ~ was kicked, it enters the battlefield with a +1/+1 counter on it for each nonbasic land your opponents control.
When ~ becomes the target of a spell, sacrifice it and create a number of 1/1 colorless Construct artifact creature tokens equal to its power. */
	kicker(player, card, event, MANACOST_X(3));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? count_nonbasic_lands(1-player) : 0);

	if( becomes_target_of_spell(player, card, event, player, card, ANYBODY, RESOLVE_TRIGGER_MANDATORY) && in_play(player, card) && !is_humiliated(player, card, AL_TRIG) ){
		int qty = get_power(player, card);
		kill_card(player, card, KILL_SACRIFICE);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_CONSTRUCT, &token);
		token.pow = token.tou = 1;
		token.qty = qty;
		generate_token(&token);
	}
	return 0;
}

/* CARD_ID_NAHIRIS_BINDING	21920
Nahiri's Binding	|1|W|W
Enchantment - Aura
Enchant creature or planeswalker
Enchanted permanent can't attack or block, and its activated abilities can't be activated. */

/* CARD_ID_NAHIRIS_LITHOFORMING	21921
Nahiri's Lithoforming	|X|R|R
Sorcery
Sacrifice X lands. For each land sacrificed this way, draw a card. You may play X additional lands this turn. Lands you control enter the battlefield tapped this turn. */

int card_nahiri_heir_of_the_ancients(int player, int card, event_t event){
/* CARD_ID_NAHIRI_HEIR_OF_THE_ANCIENTS	21922
Nahiri, Heir of the Ancients	|2|R|W
Legendary Planeswalker - Nahiri (4)
+1: Create a 1/1 |Swhite Kor Warrior creature token. You may attach an Equipment you control to it.
-2: Look at the top six cards of your library. You may reveal a Warrior or Equipment card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
-3: ~ deals damage to target creature or planeswalker equal to twice the number of Equipment you control. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_KOR = 1,
		CHOICE_DIG,
		CHOICE_DAMAGE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

	test_definition_t test;
	default_test_definition(&test, TYPE_ANY);
	test.subtype = SUBTYPE_WARRIOR;
	test.sub2 = SUBTYPE_EQUIPMENT;
	test.subtype_flag = F2_MULTISUBTYPE;


	if (event == EVENT_ACTIVATE ){
		DECL_INST();
		inst->info_slot = inst->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Kor token", 						1, 					5, 		+1,
							"Dig for a warrior or equpment", 	1, 					10, 	-2,
							"Damage creature or planeswalker", 	can_target(&td),	20, 	-3);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_DAMAGE ){
			new_pick_target(&td, "TARGET_CREATURE_OR_PLANESWALKER", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = get_card_instance(player, card)->info_slot;

		if( choice == CHOICE_KOR ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_KOR_WARRIOR, &token);
			token.action = TOKEN_ACTION_EQUIP_ANY;
			generate_token(&token);
		}

		if( choice == CHOICE_DIG ){
			reveal_top_cards_of_library_and_choose(player, card, player, 6, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		}

		if( choice == CHOICE_DAMAGE ){
			if( valid_target(&td) ){
				damage_target0(player, card, 2*count_subtype(player, TYPE_ANY, SUBTYPE_EQUIPMENT));
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_nighthawk_scavenger(int player, int card, event_t event){
/* CARD_ID_NIGHTHAWK_SCAVENGER	21925
Nighthawk Scavenger	|1|B|B
Creature - Vampire Rogue 101/3
Flying, deathtouch, lifelink
~'s power is equal to 1 plus the number of card types among cards in your opponents' graveyards. (Cards in graveyards have only the characteristics of their front face.) */
	deathtouch(player, card, event);
	lifelink(player, card, event);
	if( event == EVENT_POWER && affect_me(player, card) )
		set_base_pt(1+count_types_in_grave(1-player));
	return 0;
}

/* CARD_ID_NIMANA_SKITTER_SNEAK	21926
Nimana Skitter-Sneak	|3|B
Creature - Human Rogue 3/4
As long as an opponent has eight or more cards in their graveyard, ~ gets +1/+0 and has menace. (It can't be blocked except by two or more creatures.) */

/* CARD_ID_NIMANA_SKYDANCER	21927
Nimana Skydancer	|2|B
Creature - Human Rogue 2/1
Flash
Flying
When ~ enters the battlefield, target opponent mills two cards. (They put the top two cards of their library into their graveyard.) */

/* CARD_ID_NIMBLE_TRAPFINDER	21928
Nimble Trapfinder	|1|U
Creature - Human Rogue 2/1
~ can't be blocked if you had another Cleric, Rogue, Warrior, or Wizard enter the battlefield under your control this turn.
At the beginning of combat on your turn, if you have a full party, creatures you control gain "Whenever this creature deals combat damage to a player, draw a card" until end of turn. */

int card_nissa_of_shadowed_boughs(int player, int card, event_t event){
/* CARD_ID_NISSA_OF_SHADOWED_BOUGHS	21929
Nissa of Shadowed Boughs	|2|B|G
Legendary Planeswalker - Nissa (4)
Landfall - Whenever a land enters the battlefield under your control, put a loyalty counter on ~.
+1: Untap target land you control. You may have it become a 3/3 Elemental creature with haste and menace until end of turn. It's still a land.
-5: You may put a creature card with mana value less than or equal to the number of lands you control onto the battlefield from your hand or graveyard with two +1/+1 counters on it. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY && !(trigger_cause_controller == player && trigger_cause == card) )
		add_counter(player, card, player, card, COUNTER_LOYALTY);

	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 4);
	}

	enum{
		CHOICE_UNTAP = 1,
		CHOICE_CHEAT_IN,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = player;

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.cmc = (count_permanents_by_type(player, TYPE_LAND)+1);
	test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
	test.zone = TARGET_ZONE_HAND;

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Untap & animate a land", 		can_target(&td), 																												5, 		+1,
							"Put a creature into play", 	new_special_count_grave(player, &test) || check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test), 	10, 	-5
		);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_UNTAP ){
			new_pick_target(&td, "Select a land you control.", 0, 1 | GS_LITERAL_PROMPT);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_UNTAP && valid_target(&td) ){
			untap_card(instance->targets[0].player, instance->targets[0].card);
			if( DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL,
						"Animate", 1, 10,
						"Do not animate", 1, 1) == 1 ){
				DECL_INST();
				int legacy = land_animation2(player, card, inst->targets[0].player, inst->targets[0].card,
								1, 3, 3, KEYWORD_0, SP_KEYWORD_HASTE | SP_KEYWORD_MENACE, COLOR_TEST_0, NULL);
				get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
				get_card_instance(player, legacy)->targets[9].player = 1;
				get_card_instance(inst->targets[0].player, inst->targets[0].card)->regen_status |= KEYWORD_RECALC_ALL;
			} 
		}

		if( choice == CHOICE_CHEAT_IN ){
			int hand_ok = check_battlefield_for_special_card(player, card, player, CBFSC_CHECK_ONLY, &test);
			int grave_ok = new_special_count_grave(player, &test);
			int selected = -1;
			if( !hand_ok && !grave_ok )
				return 0;
			retry:
			if( hand_ok && ( selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_CMC, -1, &test)) > -1 ){
				put_into_play(player, selected);
				hack_silent_counters = 1;
				add_1_1_counters(player, card, player, selected, 2);
				hack_silent_counters = 0;
			}
			else if( grave_ok && (selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MAX_CMC, -1, &test)) > -1 ){
				int c = reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
				hack_silent_counters = 1;
				add_1_1_counters(player, card, player, c, 2);
				hack_silent_counters = 0;
			}
			else{
				goto retry;
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

/* CARD_ID_NISSAS_ZENDIKON	21930
Nissa's Zendikon	|3|G
Enchantment - Aura
Enchant land
Enchanted land is a 4/4 Elemental creature with reach and haste. It's still a land.
When enchanted land dies, return that card to its owner's hand. */

/* CARD_ID_NULLPRIEST_OF_OBLIVION	21931
Nullpriest of Oblivion	|1|B
Creature - Vampire Cleric 2/1
Kicker |3|B
Menace, lifelink
When ~ enters the battlefield, if it was kicked, return target creature card from your graveyard to the battlefield. */

/* CARD_ID_OBLIVIONS_HUNGER	21932
Oblivion's Hunger	|1|B
Instant
Target creature you control gains indestructible until end of turn. Draw a card if that creature has a +1/+1 counter on it. (Damage and effects that say "destroy" don't destroy the creature.) */

int card_obuun_mul_daya_ancestor(int player, int card, event_t event){
/* CARD_ID_OBUUN_MUL_DAYA_ANCESTOR	21933
Obuun, Mul Daya Ancestor	|1|R|G|W
Legendary Creature - Elf Spirit 3/3
At the beginning of combat on your turn, up to one target land you control becomes an X/X Elemental creature with trample and haste until end of turn, where X is ~'s power. It's still a land.
Landfall - Whenever a land enters the battlefield under your control, put a +1/+1 counter on target creature. */
	check_legend_rule(player, card, event);
	landfall(player, card, event);
	if( beginning_of_combat(player, card, event, player) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_LAND);
		td.allowed_controller = player;
		DECL_INST();
		if( can_target(&td) && new_pick_target(&td, "Select a land you control.", 0, GS_LITERAL_PROMPT) ){
			int pt = get_power(player, card);
			int legacy = land_animation2(player, card, inst->targets[0].player, inst->targets[0].card,
							1, pt, pt, KEYWORD_TRAMPLE, SP_KEYWORD_HASTE, 0, 0);
			get_card_instance(player, legacy)->targets[9].card = SUBTYPE_ELEMENTAL;
			get_card_instance(player, legacy)->targets[9].player = 1;
			get_card_instance(inst->targets[0].player, inst->targets[0].card)->regen_status |= KEYWORD_RECALC_ALL;
			get_abilities(inst->targets[0].player, inst->targets[0].card, EVENT_CHANGE_TYPE, -1);
		}
		inst->number_of_targets = 0;
	}
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.allow_cancel = 0;

		DECL_INST();

		if( can_target(&td) && new_pick_target(&td, "TARGET_CREATURE", 0, 0) ){
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
		inst->number_of_targets = 0;
	}
	return 0;
}

int card_omnath_locus_of_creation(int player, int card, event_t event){
/* CARD_ID_OMNATH_LOCUS_OF_CREATION	21934
Omnath, Locus of Creation	|R|G|W|U
Legendary Creature - Elemental 4/4
When ~ enters the battlefield, draw a card.
Landfall - Whenever a land enters the battlefield under your control, you gain 4 life if this is the first time this ability has resolved this turn. If it's the second time, add |R|G|W|U. If it's the third time, ~ deals 4 damage to each opponent and each planeswalker you don't control. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	landfall(player, card, event);

	if( event == EVENT_ETB_ABILITY ){
		if( player == trigger_cause_controller && card == trigger_cause){
			draw_a_card(player);
		}
		else{
			DECL_INST();
			increment_data2(inst, CARD_ID_OMNATH_LOCUS_OF_CREATION);
			switch (inst_info(inst, CARD_ID_OMNATH_LOCUS_OF_CREATION).data2){
				case 1:
					gain_life(player, 4);
					break;
				case 2:
					produce_mana_multi(player, 0, 0, 1, 1, 1, 1);
					break;
				case 3:
					new_damage_all(player, card, 1-player, 4, NDA_ALL_PWS | NDA_PLAYER_TOO, NULL);
					break;
				default: break;
			}
		}
	}
	if( event == EVENT_CLEANUP ){
		DECL_INST();
		clear_info(inst, CARD_ID_OMNATH_LOCUS_OF_CREATION);
	}
	return 0;
}

int card_ondu_inversion(int player, int card, event_t event){
/* CARD_ID_ONDU_INVERSION	21935
Ondu Inversion	|6|W|W	(modal front)
Sorcery
Destroy all nonland permanents. */

	if( !MDFC_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_LAND);
		this_test.type_flag = 1;
		new_manipulate_all(player, card, 2, &this_test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}
/* CARD_ID_ONDU_SKYRUINS	21936
Ondu Skyruins	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |W. */

/* CARD_ID_ORAH_SKYCLAVE_HIEROPHANT	21937
Orah, Skyclave Hierophant	|2|W|B
Legendary Creature - Kor Cleric 3/3
Lifelink
Whenever ~ or another Cleric you control dies, return target Cleric card with lesser mana value from your graveyard to the battlefield. */

/* CARD_ID_ORAN_RIEF_OOZE	21938
Oran-Rief Ooze	|2|G
Creature - Ooze 2/2
When ~ enters the battlefield, put a +1/+1 counter on target creature you control.
Whenever ~ attacks, put a +1/+1 counter on each attacking creature with a +1/+1 counter on it. */

/* CARD_ID_PAIRED_TACTICIAN	21939
Paired Tactician	|2|W
Creature - Human Warrior 3/2
Whenever ~ and at least one other Warrior attack, put a +1/+1 counter on ~. */

int card_pelakka_predation(int player, int card, event_t event){
/* CARD_ID_PELAKKA_PREDATION	21940
Pelakka Predation	|2|B	(modal front)
Sorcery
Target opponent reveals their hand. You choose a card from it with mana value 3 or greater. That player discards that card. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_PLAY_FIRST_HALF )
		target_opponent(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.zone = TARGET_ZONE_PLAYERS;
		if( valid_target(&td) ){
			DECL_INST();
			ec_definition_t ec;
			default_ec_definition(inst->targets[0].player, player, &ec);

			test_definition_t this_test;
			new_default_test_definition(&this_test, TYPE_ANY, "Select a card with CMC 3 or greater.");
			this_test.cmc = 2;
			this_test.cmc_flag = F5_CMC_GREATER_THAN_VALUE;
			new_effect_coercion(&ec, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, opponent_is_valid_target(player, card));
}
/* CARD_ID_PELAKKA_CAVERNS	21941
Pelakka Caverns	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |B. */

int card_phylath_world_sculptor(int player, int card, event_t event){
/* CARD_ID_PHYLATH_WORLD_SCULPTOR	21942
Phylath, World Sculptor	|4|R|G
Legendary Creature - Elemental 5/5
When ~ enters the battlefield, create a 0/1 |Sgreen Plant creature token for each basic land you control.
Landfall - Whenever a land enters the battlefield under your control, put four +1/+1 counters on target Plant you control. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		if( player == trigger_cause_controller && card == trigger_cause){
			generate_tokens_by_id(player, card, CARD_ID_PLANT, count_basic_lands(player, -1));
		}
		else{
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_ANY);
			td.required_subtype = SUBTYPE_PLANT;
			td.allowed_controller = player;
			td.allow_cancel = 0;
			if( can_target(&td) && new_pick_target(&td, "Select a plant you control.", 0, 1 | GS_LITERAL_PROMPT) ){
				DECL_INST();
				add_1_1_counters(player, card, inst->targets[0].player, inst->targets[0].card, 4);
			}
		}
	}
	return 0;
}

/* CARD_ID_PRACTICED_TACTICS	21943
Practiced Tactics	|W
Instant
Choose target attacking or blocking creature. ~ deals damage to that creature equal to twice the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_prowling_felidar(int player, int card, event_t event){
/* CARD_ID_PROWLING_FELIDAR	21944
Prowling Felidar	|3|W
Creature - Cat Beast 2/3
Vigilance
Landfall - Whenever a land enters the battlefield under your control, put a +1/+1 counter on ~. */
	vigilance(player, card, event);
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		add_1_1_counter(player, card, player, card);
	}
	return 0;
}

/* CARD_ID_PYROCLASTIC_HELLION	21945
Pyroclastic Hellion	|4|R
Creature - Hellion 4/5
When ~ enters the battlefield, you may return a land you control to its owner's hand. When you do, ~ deals 2 damage to each opponent. */

/* CARD_ID_RAVAGERS_MACE	21946
Ravager's Mace	|1|B|R
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +1/+0 for each creature in your party and has menace. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
Equip |2|B|R */

/* CARD_ID_RECLAIM_THE_WASTES	21947
Reclaim the Wastes	|G
Sorcery
Kicker |3 (You may pay an additional |3 as you cast this spell.)
Search your library for a basic land card, reveal it, put it into your hand, then shuffle. If this spell was kicked, search your library for two basic land cards instead of one. */

/* CARD_ID_RELIC_AMULET	21948
Relic Amulet	|2
Artifact
Whenever you cast an instant, sorcery, or Wizard spell, put a charge counter on ~.
|2, |T, Remove all charge counters from ~: It deals that much damage to target creature. */

/* CARD_ID_RELIC_AXE	21949
Relic Axe	|2
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +1/+1. If it's a Warrior, it gets +2/+1 instead.
Equip |2 */

/* CARD_ID_RELIC_GOLEM	21950
Relic Golem	|3
Artifact Creature - Golem 6/6
~ can't attack or block unless an opponent has eight or more cards in their graveyard.
|2, |T: Target player mills two cards. (They put the top two cards of their library into their graveyard.) */

/* CARD_ID_RELIC_ROBBER	21951
Relic Robber	|2|R
Creature - Goblin Rogue 2/2
Haste
Whenever ~ deals combat damage to a player, that player creates a 0/1 colorless Goblin Construct artifact creature token with "This creature can't block" and "At the beginning of your upkeep, this creature deals 1 damage to you." */

/* CARD_ID_RELIC_VIAL	21952
Relic Vial	|3
Artifact
|2, |T, Sacrifice a creature: Draw a card.
As long as you control a Cleric, ~ has "Whenever a creature you control dies, each opponent loses 1 life and you gain 1 life." */

/* CARD_ID_RESOLUTE_STRIKE	21953
Resolute Strike	|W
Instant
Target creature gets +2/+2 until end of turn. If it's a Warrior, you may attach an Equipment you control to it. */

/* CARD_ID_RISEN_RIPTIDE	21954
Risen Riptide	|2|U
Creature - Elemental 0/5
Whenever you cast a kicked spell, ~ has base power and toughness 5/5 until end of turn. */

/* CARD_ID_RIVERGLIDE_PATHWAY	21955
Riverglide Pathway	""	(modal front)
Land
|T: Add |U. */

/* CARD_ID_LAVAGLIDE_PATHWAY	21956
Lavaglide Pathway	""	(modal back)
Land
|T: Add |R. */

/* CARD_ID_ROCKSLIDE_SORCERER	21957
Rockslide Sorcerer	|3|R
Creature - Human Wizard 3/3
Whenever you cast an instant, sorcery, or Wizard spell, ~ deals 1 damage to any target. */

/* CARD_ID_ROIL_ERUPTION	21958
Roil Eruption	|1|R
Sorcery
Kicker |5 (You may pay an additional |5 as you cast this spell.)
~ deals 3 damage to any target. If this spell was kicked, it deals 5 damage instead. */

/* CARD_ID_ROILING_REGROWTH	21959
Roiling Regrowth	|2|G
Instant
Sacrifice a land. Search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle. */

/* CARD_ID_ROILING_VORTEX	21960
Roiling Vortex	|1|R
Enchantment
At the beginning of each player's upkeep, ~ deals 1 damage to them.
Whenever a player casts a spell, if no mana was spent to cast that spell, ~ deals 5 damage to that player.
|R: Your opponents can't gain life this turn. */

/* CARD_ID_ROOST_OF_DRAKES	21961
Roost of Drakes	|U
Enchantment
Kicker |2|U (You may pay an additional |2|U as you cast this spell.)
When ~ enters the battlefield, if it was kicked, create a 2/2 |Sblue Drake creature token with flying.
Whenever you cast a kicked spell, create a 2/2 |Sblue Drake creature token with flying. */

int card_ruin_crab(int player, int card, event_t event){
/* CARD_ID_RUIN_CRAB	21962
Ruin Crab	|U
Creature - Crab 0/3
Landfall - Whenever a land enters the battlefield under your control, each opponent mills three cards. (To mill a card, a player puts the top card of their library into their graveyard.) */
	landfall(player, card, event );
	if( event == EVENT_ETB_ABILITY ){
		mill( 1-player, 3);
	}
	return 0;
}

int card_scale_the_heights(int player, int card, event_t event){
/* CARD_ID_SCALE_THE_HEIGHTS	21963
Scale the Heights	|2|G
Sorcery
Put a +1/+1 counter on up to one target creature. You gain 2 life. You may play an additional land this turn.
Draw a card. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;
	td.allow_cancel = 3;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( can_target(&td) ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 0);
		}
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.zone = TARGET_ZONE_HAND;
		ai_modifier += (check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test) * 12);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		if( inst->number_of_targets > 0 && valid_target(&td) ){
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
		gain_life(player, 2);
		int effect = create_legacy_effect(player, card, &check_playable_lands_legacy);
		card_instance_t *leg = get_card_instance(player, effect);
		leg->targets[2].card = get_id(player, card);
		draw_cards(player, 1);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

/* CARD_ID_SCAVENGED_BLADE	21964
Scavenged Blade	|1|R
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +2/+0.
Equip |2|R (|2|R: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_SCION_OF_THE_SWARM	21965 == 0x20025a5 card_ajanis_pridemate
Scion of the Swarm	|3|B|B
Creature - Vampire Cleric 3/3
Flying
Whenever you gain life, put a +1/+1 counter on ~. */

/* CARD_ID_SCORCH_RIDER	21966
Scorch Rider	|3|R
Creature - Human Warrior 4/3
Kicker |1|R (You may pay an additional |1|R as you cast this spell.)
When ~ enters the battlefield, if it was kicked, it gains haste until end of turn. */

int card_scourge_of_the_skyclaves(int player, int card, event_t event){
/* CARD_ID_SCOURGE_OF_THE_SKYCLAVES	21967
Scourge of the Skyclaves	|1|B
Creature - Demon 100/100
Kicker |4|B
When you cast this spell, if it was kicked, each player loses half their life, rounded up.
~'s power and toughness are each equal to 20 minus the highest life total among players. */
	kicker(player, card, event, MANACOST_XB(4, 1));
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) )
		set_base_pt(20-(life[player] > life[1-player] ? life[player] : life[1-player]));
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if( event == EVENT_CAST_SPELL && affect_me(player, card) && kicked(player, card))
		APNAP(p, {lose_life(p, round_up_value(life[p]));});
	return 0;
}

int card_scute_swarm(int player, int card, event_t event){
/* CARD_ID_SCUTE_SWARM	21968
Scute Swarm	|2|G
Creature - Insect 1/1
Landfall - Whenever a land enters the battlefield under your control, create a 1/1 |Sgreen Insect creature token. If you control six or more lands, create a token that's a copy of ~ instead. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
			token_generation_t token;
			if( count_permanents_by_type(player, TYPE_LAND) >= 6 )
				copy_token_definition(player, card, &token, player, card);
			else
				default_token_definition(player, card, CARD_ID_INSECT, &token);
			generate_token(&token);
	}
	return 0;
}

/* CARD_ID_SEA_GATE_BANNERET	21969 == 0x200dea0 card_cliffside_lookout
Sea Gate Banneret	|W
Creature - Kor Warrior 1/2
|4|W: Creatures you control get +1/+1 until end of turn. */

/* CARD_ID_SEA_GATE_COLOSSUS	21970
Sea Gate Colossus	|7
Artifact Creature - Golem Warrior 7/5
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_sea_gate_restoration(int player, int card, event_t event){
/* CARD_ID_SEA_GATE_RESTORATION	21971
Sea Gate Restoration	|4|U|U|U	(modal front)
Sorcery
Draw cards equal to the number of cards in your hand plus one. You have no maximum hand size for the rest of the game. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, hand_count[player]+1);
		create_legacy_effect(player, card, &card_spellbook);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}
/* CARD_ID_SEA_GATE_REBORN	21972
Sea Gate, Reborn	""	(modal back)
Land
As ~ enters the battlefield, you may pay 3 life. If you don't, it enters the battlefield tapped.
|T: Add |U. */

int doublecast_legacy_mana_value_2_or_less(int player, int card, event_t event){	// ref: m19.c::doublecast_legacy()
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && ! check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST)){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);
		test.cmc = 3;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int triplecast_legacy_mana_value_2_or_less(int player, int card, event_t event){
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && ! check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST)){
		test_definition_t test;
		default_test_definition(&test, TYPE_SPELL);
		test.cmc = 3;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

		if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			int p = trigger_cause_controller, c = trigger_cause;
			copy_spell_from_stack(player, p, c);
			copy_spell_from_stack(player, p, c);
			kill_card(player, card, KILL_EXILE);
		}
	}
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_sea_gate_stormcaller(int player, int card, event_t event){
/* CARD_ID_SEA_GATE_STORMCALLER	21973
Sea Gate Stormcaller	|1|U
Creature - Human Wizard 2/1
Kicker |4|U
When ~ enters the battlefield, copy the next instant or sorcery spell with mana value 2 or less you cast this turn when you cast it. If ~ was kicked, copy that spell twice instead. You may choose new targets for the copies. */
	kicker(player, card, event, MANACOST_XU(1, 1));
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		if( kicked(player, card) )
			create_legacy_effect(player, card, &triplecast_legacy_mana_value_2_or_less);
		else
			create_legacy_effect(player, card, &doublecast_legacy_mana_value_2_or_less);
	}
	return 0;
}

/* CARD_ID_SEAFLOOR_STALKER	21974
Seafloor Stalker	|2|U
Creature - Merfolk Rogue 2/3
|4|U: ~ gets +1/+0 until end of turn and can't be blocked this turn. This ability costs |1 less to activate for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_sejiri_shelter(int player, int card, event_t event){
/* CARD_ID_SEJIRI_SHELTER	21975
Sejiri Shelter	|1|W	(modal front)
Instant
Target creature you control gains protection from the color of your choice until end of turn. */
	if( !MDFC_EVENT(player, card, event) )
		return 0;
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_PLAY_FIRST_HALF )
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int kw = select_a_protection(player) | KEYWORD_RECALC_SET_COLOR;
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, kw, 0);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL));
}
/* CARD_ID_SEJIRI_GLACIER	21976
Sejiri Glacier	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |W. */

/* CARD_ID_SHADOW_STINGER	21977
Shadow Stinger	|2|B
Creature - Vampire Rogue 1/4
Tap another untapped Rogue you control: ~ gains deathtouch until end of turn.
Whenever ~ deals combat damage to a player, that player mills three cards. (They put the top three cards of their library into their graveyard.) */

/* CARD_ID_SHADOWS_VERDICT	21978
Shadows' Verdict	|3|B|B
Sorcery
Exile all creatures and planeswalkers with mana value 3 or less from the battlefield and all creature and planeswalker cards with mana value 3 or less from all graveyards. */

/* CARD_ID_SHATTERSKULL_CHARGER	21979
Shatterskull Charger	|1|R|R
Creature - Giant Warrior 4/3
Kicker |2
Trample, haste
If ~ was kicked, it enters the battlefield with a +1/+1 counter on it.
At the beginning of your end step, if ~ doesn't have a +1/+1 counter on it, return it to its owner's hand. */

/* CARD_ID_SHATTERSKULL_MINOTAUR	21980
Shatterskull Minotaur	|4|R|R
Creature - Minotaur Warrior 5/4
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
Haste */

int card_shatterskull_smashing(int player, int card, event_t event){
/* CARD_ID_SHATTERSKULL_SMASHING	21981
Shatterskull Smashing	|X|R|R	(modal front)
Sorcery
~ deals X damage divided as you choose among up to two target creatures and/or planeswalkers. If X is 6 or more, ~ deals twice X damage divided as you choose among them instead. */
	if( !MDFC_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.allow_cancel = 3;

	if( event == EVENT_PLAY_FIRST_HALF ){
		pick_up_to_n_targets(&td, "TARGET_CREATURE_OR_PLANESWALKER", 2);
		DECL_INST();
		int8_t targs;
		if( (targs = inst->number_of_targets) == 0 )
			cancel = 1;
		int damage, dmg1, dmg2 = 0;
		damage = dmg1 = inst->info_slot >= 6 ? 2*inst->info_slot : inst->info_slot;
		if( targs == 2 ){
			char buffer[250];
			scnprintf(buffer, 250, "Deal how much damage to %s?", cards_ptr[get_id(inst->targets[0].player, inst->targets[0].card)]->name);
			dmg1 = choose_a_number(player, buffer, damage);
			dmg2 = damage-dmg1;
			scnprintf(buffer, 250, "%d damage will be dealt to\n %s\n and %d will be dealt to\n %s.", dmg1, cards_ptr[get_id(inst->targets[0].player, inst->targets[0].card)]->name, dmg2, cards_ptr[get_id(inst->targets[1].player, inst->targets[1].card)]->name);
			APNAP(p, {DIALOG(player, card, event,DLG_MSG(""),DLG_WHO_CHOOSES(p),
								buffer, 1, 1);});
		}
		set_inst_info(inst, CARD_ID_SHATTERSKULL_SMASHING, dmg1, dmg2);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		DECL_INST();
		if(valid_target(&td)){
			damage_target0(player, card, inst_info(inst, CARD_ID_SHATTERSKULL_SMASHING).data);
		}
		if( validate_target(player, card, &td, 1) ){
			damage_creature(inst->targets[1].player, inst->targets[1].card, inst_info(inst, CARD_ID_SHATTERSKULL_SMASHING).data2, player, card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, NULL, 1, NULL));
}
/* CARD_ID_SHATTERSKULL_THE_HAMMER_PASS	21982
Shatterskull, the Hammer Pass	""	(modal back)
Land
As ~ enters the battlefield, you may pay 3 life. If you don't, it enters the battlefield tapped.
|T: Add |R. */

/* CARD_ID_SHELL_SHIELD	21983
Shell Shield	|U
Instant
Kicker |1 (You may pay an additional |1 as you cast this spell.)
Target creature you control gets +0/+3 until end of turn. If this spell was kicked, that creature also gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.) */

/* CARD_ID_SHEPHERD_OF_HEROES	21984
Shepherd of Heroes	|4|W
Creature - Angel Cleric 3/4
Flying
When ~ enters the battlefield, you gain 2 life for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_silundi_vision(int player, int card, event_t event){
/* CARD_ID_SILUNDI_VISION	21985
Silundi Vision	|2|U	(modal front)
Instant
Look at the top six cards of your library. You may reveal an instant or sorcery card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_SPELL, "Select an instant or sorcery card.");
		reveal_top_cards_of_library_and_choose(player, card, player, 6, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}
/* CARD_ID_SILUNDI_ISLE	21986
Silundi Isle	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |U. */

/* CARD_ID_SIZZLING_BARRAGE	21987
Sizzling Barrage	|1|R
Instant
~ deals 4 damage to target creature that blocked this turn. */

int card_skyclave_apparition(int player, int card, event_t event){
/* CARD_ID_SKYCLAVE_APPARITION	21988
Skyclave Apparition	|1|W|W
Creature - Kor Spirit 2/2
When ~ enters the battlefield, exile up to one target nonland, nontoken permanent you don't control with mana value 4 or less.
When ~ leaves the battlefield, the exiled card's owner creates an X/X |Sblue Illusion creature token, where X is the mana value of the exiled card. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	leaves_play(player, card, event, 1, 1);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND | TARGET_TYPE_TOKEN;
		td.extra = 4;
		td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
		td.allowed_controller = 1-trigger_cause_controller;
		if( can_target(&td) && new_pick_target(&td, "Select a nonland, nontoken permanent you don't control with mana value 4 or less.", 0, GS_LITERAL_PROMPT) ){
			DECL_INST();
			set_inst_info(inst, CARD_ID_SKYCLAVE_APPARITION, get_cmc(inst->targets[0].player, inst->targets[0].card), get_owner(inst->targets[0].player, inst->targets[0].card));
			kill_target0(player, card, KILL_EXILE);
		}
	}
	if (event == EVENT_LEAVES_PLAY_ABILITY){
		DECL_INST();
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ILLUSION_TOKEN, &token);
		token.pow = token.tou = inst_info(inst, CARD_ID_SKYCLAVE_APPARITION).data;
		token.t_player = inst_info(inst, CARD_ID_SKYCLAVE_APPARITION).data2;
		token.special_infos = 66; // no flying
		generate_token(&token);
	}
	return 0;
}

int card_skyclave_cleric(int player, int card, event_t event){
/* CARD_ID_SKYCLAVE_CLERIC	21989
Skyclave Cleric	|1|W	(modal front)
Creature - Kor Cleric 1/3
When ~ enters the battlefield, you gain 2 life. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		gain_life(player, 2);
	if( !MDFC_EVENT(player, card, event) )
		return 0;
	return mdfc_front(player, card, event);
}
/* CARD_ID_SKYCLAVE_BASILICA	21990
Skyclave Basilica	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |W. */

/* CARD_ID_SKYCLAVE_GEOPEDE	21991 == 0x2001cc2 card_steppe_lynx
Skyclave Geopede	|2|R
Creature - Insect 3/1
Trample
Landfall - Whenever a land enters the battlefield under your control, ~ gets +2/+2 until end of turn. */

/* CARD_ID_SKYCLAVE_PICK_AXE	21992
Skyclave Pick-Axe	|G
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Landfall - Whenever a land enters the battlefield under your control, equipped creature gets +2/+2 until end of turn.
Equip |2|G */

/* CARD_ID_SKYCLAVE_PLUNDER	21993
Skyclave Plunder	|4|U
Sorcery
Look at the top X cards of your library, where X is three plus the number of creatures in your party. Put three of those cards into your hand and the rest on the bottom of your library in a random order. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

int card_skyclave_relic(int player, int card, event_t event){
/* CARD_ID_SKYCLAVE_RELIC	21994
Skyclave Relic	|3
Artifact
Kicker |3
Indestructible
When ~ enters the battlefield, if it was kicked, create two tapped tokens that are copies of ~.
|T: Add one mana of any color. */
	indestructible(player, card, event);
	kicker(player, card, event, MANACOST_X(3));
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && !is_token(player, card) )
		etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY && kicked(player, card) ){
		token_generation_t token;
		copy_token_definition(player, card, &token, player, card);
		token.action = TOKEN_ACTION_TAPPED;
		token.qty = 2;
		generate_token(&token);
	}
	return plain_mana_producer(player, card, event);
}

/* CARD_ID_SKYCLAVE_SENTINEL	21995
Skyclave Sentinel	|3
Artifact Creature - Gargoyle 2/3
Kicker |4 (You may pay an additional |4 as you cast this spell.)
Flying, defender
If ~ was kicked, it enters the battlefield with two +1/+1 counters on it.
As long as ~ has a +1/+1 counter on it, it can attack as though it didn't have defender. */

int charge_spell_cost(card_data_t* cd, int player, int card);
int card_skyclave_shade(int player, int card, event_t event){
/* CARD_ID_SKYCLAVE_SHADE	21996
Skyclave Shade	|1|B
Creature - Shade 3/1
Kicker |2|B
~ can't block.
If ~ was kicked, it enters the battlefield with two +1/+1 counters on it.
Landfall - Whenever a land enters the battlefield under your control, if ~ is in your graveyard and it's your turn, you may cast it from your graveyard this turn. */
	cannot_block(player, card, event);
	kicker(player, card, event, MANACOST_XB(2,1));
	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, kicked(player, card) ? 2 : 0);
	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_to_cast_id(player, event, get_id(player, card)) && current_turn == player && lands_played > 0 )
		return GA_PLAYABLE_FROM_GRAVE;
	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		if( charge_spell_cost(get_card_data(player, card), player, card) )	// NB Experimental & probably wrong; trying to find a better way to do this than charge_mana_from_id(); if/when this is reverted, revert charge_spell_cost() to static in engine.c
			return GAPAID_REMOVE;
	}
	return 0;
}

/* CARD_ID_SKYCLAVE_SHADOWCAT	21997
Skyclave Shadowcat	|3|B
Creature - Cat Horror 3/3
|1|B, Sacrifice another creature: Put a +1/+1 counter on ~.
Whenever a creature you control with a +1/+1 counter on it dies, draw a card. */

int card_skyclave_squid(int player, int card, event_t event){
/* CARD_ID_SKYCLAVE_SQUID	21998
Skyclave Squid	|1|U
Creature - Squid 3/2
Defender
Landfall - Whenever a land enters the battlefield under your control, ~ can attack this turn as though it didn't have defender. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		int leg = create_targetted_legacy_effect_no_repeat(player, card, effect_defender_can_attack_until_eot, player, card);
		if (leg != -1){
			get_card_instance(player, leg)->token_status |= STATUS_INVISIBLE_FX;
		}
	}
	return 0;
}

/* CARD_ID_SNEAKING_GUIDE	21999 == 0x200c339 card_tawnos_wand
Sneaking Guide	|R
Creature - Goblin Rogue 1/1
|2, |T: Target creature with power 2 or less can't be blocked this turn. */

/* CARD_ID_SOARING_THOUGHT_THIEF	22000
Soaring Thought-Thief	|U|B
Creature - Human Rogue 1/3
Flash
Flying
As long as an opponent has eight or more cards in their graveyard, Rogues you control get +1/+0.
Whenever one or more Rogues you control attack, each opponent mills two cards. */

int card_song_mad_treachery(int player, int card, event_t event){
/* CARD_ID_SONG_MAD_TREACHERY	22001
Song-Mad Treachery	|3|R|R	(modal front)
Sorcery
Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = ANYBODY;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_PLAY_FIRST_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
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
	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL));
}
/* CARD_ID_SONG_MAD_RUINS	22002
Song-Mad Ruins	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |R. */

int card_soul_shatter(int player, int card, event_t event){
/* CARD_ID_SOUL_SHATTER	22003
Soul Shatter	|2|B
Instant
Each opponent sacrifices a creature or planeswalker with the highest mana value among creatures and planeswalkers they control. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		int p = 1-player;
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[0].player = instance->targets[0].card = -1;
		int max_t = -1;
		int count = active_cards_count[p]-1;
		int doubles_count = 1;
		while( count > -1 ){
				if( in_play(p, count) && (is_what(p, count, TYPE_CREATURE) | is_planeswalker(p, count)) ){
					if( get_cmc(p, count) > max_t ){
						instance->targets[0].player = p;
						instance->targets[0].card = count;
						doubles_count = 1;
						max_t = get_cmc(p, count);
					}
					else if( get_cmc(p, count) == max_t ){
							doubles_count++;
					}
				}
				count--;
		}
		if( doubles_count > 1 ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
			td.allowed_controller = p;
			td.preferred_controller = p;
			td.who_chooses = p;
			td.illegal_abilities = 0;
			td.allow_cancel = 0;
			td.extra = max_t;
			td.special = TARGET_SPECIAL_CMC_GREATER_OR_EQUAL;
			char msg[100];
			scnprintf(msg, 100, "Select a creature you control with CMC %d.", max_t);
			instance->number_of_targets = 0;
			new_pick_target(&td, msg, 0, GS_LITERAL_PROMPT);
		}
		kill_card(instance->targets[0].player, instance->targets[0].card, KILL_SACRIFICE);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

/* CARD_ID_SPARE_SUPPLIES	22004
Spare Supplies	|2
Artifact
~ enters the battlefield tapped.
When ~ enters the battlefield, draw a card.
|2, |T, Sacrifice ~: Draw a card. */

int card_spikefield_hazard(int player, int card, event_t event){
/* CARD_ID_SPIKEFIELD_HAZARD	22005
Spikefield Hazard	|R	(modal front)
Instant
~ deals 1 damage to any target. If a permanent dealt damage this way would die this turn, exile it instead. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			int dc = damage_target0(player, card, 1);
			get_card_instance(player, dc)->targets[3].card |= DMG_EXILE_IF_LETHALLY_DAMAGED_THIS_WAY;
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL));
}
/* CARD_ID_SPIKEFIELD_CAVE	22006
Spikefield Cave	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |R. */

/* CARD_ID_SPITFIRE_LAGAC	22007 == 0x200e0ad card_tunneling_geopede
Spitfire Lagac	|3|R
Creature - Lizard 3/4
Landfall - Whenever a land enters the battlefield under your control, ~ deals 1 damage to each opponent. */

/* CARD_ID_SPOILS_OF_ADVENTURE	22008
Spoils of Adventure	|4|W|U
Instant
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
You gain 3 life and draw three cards. */

/* CARD_ID_SPRINGMANTLE_CLERIC	22009 == 0x200e102 card_tajuru_stalwart
Springmantle Cleric	|4|G
Creature - Elf Cleric 2/3
~ enters the battlefield with a +1/+1 counter on it for each color of mana spent to cast it. */

/* CARD_ID_SQUAD_COMMANDER	22010
Squad Commander	|3|W
Creature - Kor Warrior 3/3
When ~ enters the battlefield, create a 1/1 |Swhite Kor Warrior creature token for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
At the beginning of combat on your turn, if you have a full party, creatures you control get +1/+0 and gain indestructible until end of turn. */

/* CARD_ID_STONEWORK_PACKBEAST	22011 == Prismite
Stonework Packbeast	|2
Artifact Creature - Beast 2/1
~ is also a Cleric, Rogue, Warrior, and Wizard.
|2: Add one mana of any color. */

/* CARD_ID_STRENGTH_OF_SOLIDARITY	22012
Strength of Solidarity	|G
Sorcery
Choose target creature you control. Put a +1/+1 counter on it for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_SURE_FOOTED_INFILTRATOR	22013
Sure-Footed Infiltrator	|3|U
Creature - Merfolk Rogue 2/3
Tap another untapped Rogue you control: ~ can't be blocked this turn.
Whenever ~ deals combat damage to a player, draw a card. */

/* CARD_ID_SWARM_SHAMBLER	22014
Swarm Shambler	|G
Creature - Fungus Beast 0/0
~ enters the battlefield with a +1/+1 counter on it.
Whenever a creature you control with a +1/+1 counter on it becomes the target of a spell an opponent controls, create a 1/1 |Sgreen Insect creature token.
|1, |T: Put a +1/+1 counter on ~. */

/* CARD_ID_SYNCHRONIZED_SPELLCRAFT	22015
Synchronized Spellcraft	|4|R
Instant
~ deals 4 damage to target creature and X damage to that creature's controller, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_TABORAX_HOPES_DEMISE	22016
Taborax, Hope's Demise	|2|B
Legendary Creature - Demon Cleric 2/2
Flying
~ has lifelink as long as it has five or more +1/+1 counters on it.
Whenever another nontoken creature you control dies, put a +1/+1 counter on ~. If that creature was a Cleric, you may draw a card. If you do, you lose 1 life. */

/* CARD_ID_TAJURU_BLIGHTBLADE	22017 == 0x2005bdd card_deadly_recluse
Tajuru Blightblade	|G
Creature - Elf Rogue 1/1
Deathtouch */

int card_tajuru_paragon(int player, int card, event_t event){
/* CARD_ID_TAJURU_PARAGON	22018
Tajuru Paragon	|1|G
Creature - Elf 3/2
~ is also a Cleric, Rogue, Warrior, and Wizard.
Kicker |3
When ~ enters the battlefield, if it was kicked, reveal the top six cards of your library. You may put a card that shares a creature type with it from among them into your hand. Put the rest on the bottom of your library in a random order. */
	kicker(player, card, event, MANACOST_X(3));
	etb_ability(player, card, event, kicked(player, card) ? RESOLVE_TRIGGER_MANDATORY : RESOLVE_TRIGGER_0);
	if( event == EVENT_ETB_ABILITY ){
		reported_subtypes_t my_stypes = {0};
		get_subtypes(player, card, &my_stypes);
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.subtype_flag = F2_MULTISUBTYPE;
		test.subtype = my_stypes.reported_subtypes[0];
		test.sub2 = my_stypes.reported_subtypes[1];
		test.sub3 = my_stypes.reported_subtypes[2];
		test.sub4 = my_stypes.reported_subtypes[3];
		test.sub5 = my_stypes.reported_subtypes[4];
		reveal_top_cards_of_library_and_choose(player, card, player, 6, 0, TUTOR_HAND, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 1, &test);
	}
	return 0;
}

/* CARD_ID_TAJURU_SNARECASTER	22019 == 0x401000 vanilla
Tajuru Snarecaster	|2|G
Creature - Elf Rogue 1/4
Reach */

int card_tangled_florahedron(int player, int card, event_t event){
/* CARD_ID_TANGLED_FLORAHEDRON	22020
Tangled Florahedron	|1|G	(modal front)
Creature - Elemental 1/1
|T: Add |G. */
	if( MDFC_EVENT(player, card, event) )
		return mdfc_front(player, card, event);
	return mana_producing_creature(player, card, event, 24, COLOR_GREEN, 1);
}
/* CARD_ID_TANGLED_VALE	22021
Tangled Vale	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_TAUNTING_ARBORMAGE	22022
Taunting Arbormage	|2|G
Creature - Elf Wizard 2/3
Kicker |3 (You may pay an additional |3 as you cast this spell.)
When ~ enters the battlefield, if it was kicked, all creatures able to block target creature this turn do so. */

/* CARD_ID_TAZEEM_RAPTOR	22023
Tazeem Raptor	|2|W
Creature - Bird 2/2
Flying
When ~ enters the battlefield, you may return a land you control to its owner's hand. */

/* CARD_ID_TAZEEM_ROILMAGE	22024
Tazeem Roilmage	|1|U
Creature - Merfolk Wizard 2/1
Kicker |4 (You may pay an additional |4 as you cast this spell.)
When ~ enters the battlefield, if it was kicked, return target instant or sorcery card from your graveyard to your hand. */

/* CARD_ID_TAZRI_BEACON_OF_UNITY	22025	// ok, except for the activation cost
Tazri, Beacon of Unity	|4|W
Legendary Creature - Human Warrior 4/6
This spell costs |1 less to cast for each creature in your party.
|2U|2B|2R|2G: Look at the top six cards of your library. You may reveal up to two Cleric, Rogue, Warrior, Wizard, and/or Ally cards from among them and put them into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_TEETERPEAK_AMBUSHER	22026 == 0x200e08f card_lavastep_raider
Teeterpeak Ambusher	|1|R
Creature - Goblin Warrior 1/3
|2|R: ~ gets +2/+0 until end of turn. */

/* CARD_ID_TERRITORIAL_SCYTHECAT	22027 == 0x2006ae7 card_vinelasher_kudzu
Territorial Scythecat	|2|G
Creature - Cat 2/1
Trample
Landfall - Whenever a land enters the battlefield under your control, put a +1/+1 counter on ~. */

int card_thieving_skydiver(int player, int card, event_t event){
/* CARD_ID_THIEVING_SKYDIVER	22028
Thieving Skydiver	|1|U
Creature - Merfolk Rogue 2/1
Kicker |X. X can't be 0. (You may pay an additional |X as you cast this spell.)
Flying
When ~ enters the battlefield, if it was kicked, gain control of target artifact with mana value X or less. If that artifact is an Equipment, attach it to ~. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	kicker(player, card, event, MANACOST_X(-1));
	card_instance_t* inst;
	if(event == EVENT_ETB_ABILITY && kicked(player, card) && (inst = get_card_instance(player, card)) && inst->info_slot > 0){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT);
		td.extra = inst->info_slot;
		td.special = TARGET_SPECIAL_CMC_LESSER_OR_EQUAL;
		if( can_target(&td) ){
			char buffer[100];
			scnprintf(buffer, 100, " Select an artifact with mana value %d or less.", inst->info_slot);
			if( new_pick_target(&td, buffer, 0, 1 | GS_LITERAL_PROMPT) ){
				int result = gain_control_permanently(player, inst->targets[0].player, inst->targets[0].card);
				if( is_equipment(player, result) )
					equip_target_creature(player, result, player, card);
			}
		}
	}
	return 0;
}

/* CARD_ID_THRONE_OF_MAKINDI	22029
Throne of Makindi	""
Land
|T: Add |C.
|1, |T: Put a charge counter on ~.
|T, Remove a charge counter from ~: Add two mana of any one color. Spend this mana only to cast kicked spells. */

/* CARD_ID_THUNDERING_REBUKE	22030
Thundering Rebuke	|1|R
Sorcery
~ deals 4 damage to target creature or planeswalker. */

/* CARD_ID_THUNDERING_SPARKMAGE	22031
Thundering Sparkmage	|3|R
Creature - Human Wizard 2/2
When ~ enters the battlefield, it deals X damage to target creature or planeswalker, where X is the number of creatures in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.) */

/* CARD_ID_THWART_THE_GRAVE	22032
Thwart the Grave	|4|B|B
Sorcery
This spell costs |1 less to cast for each creature in your party. (Your party consists of up to one each of Cleric, Rogue, Warrior, and Wizard.)
Return target creature card and up to one target Cleric, Rogue, Warrior, or Wizard creature card from your graveyard to the battlefield. */

/* CARD_ID_TROVE_WARDEN	22033
Trove Warden	|2|W|W
Creature - Cat Beast 3/4
Vigilance
Landfall - Whenever a land enters the battlefield under your control, exile target permanent card with mana value 3 or less from your graveyard.
When ~ dies, put each permanent card exiled with it onto the battlefield under the control of that card's owner. */

/* CARD_ID_TUKTUK_RUBBLEFORT	22034 == 0x20033a6 card_fervor
Tuktuk Rubblefort	|2|R
Creature - Wall 0/3
Defender, reach
Creatures you control have haste. */

/* CARD_ID_TURNTIMBER_ASCETIC	22035 == 0x20056e2 card_angel_of_mercy
Turntimber Ascetic	|4|G
Creature - Giant Cleric 5/4
When ~ enters the battlefield, you gain 3 life. */

static int three_counters_for_mv_less_than_three(int player, int card){
	if(get_cmc(player, card) <=3){
		++hack_silent_counters;
		add_counters(player, card, player, card, COUNTER_P1_P1, 3);
		--hack_silent_counters;
	}
	return 0;
}
int card_turntimber_symbiosis(int player, int card, event_t event){
/* CARD_ID_TURNTIMBER_SYMBIOSIS	22036
Turntimber Symbiosis	|4|G|G|G	(modal front)
Sorcery
Look at the top seven cards of your library. You may put a creature card from among them onto the battlefield. If that card has mana value 3 or less, it enters with three additional +1/+1 counters on it. Put the rest on the bottom of your library in a random order. */
	if(!MDFC_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		reveal_top_cards_of_library_and_choose_fn(player, card, player, 7, 0, TUTOR_PLAY, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test, &three_counters_for_mv_less_than_three);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}

/* CARD_ID_TURNTIMBER_SERPENTINE_WOOD	22037
Turntimber, Serpentine Wood	""	(modal back)
Land
As ~ enters the battlefield, you may pay 3 life. If you don't, it enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_UMARA_MYSTIC	22038
Umara Mystic	|1|U|R
Creature - Merfolk Wizard 1/3
Flying
Whenever you cast an instant, sorcery, or Wizard spell, ~ gets +2/+0 until end of turn. */

static int is_instant_sorcery_or_wizard(int iid, intptr_t unused, int player, int card){

	if( is_what(player, card, TYPE_SPELL) || has_subtype(player, card, SUBTYPE_WIZARD) ){
		return 1;
	}

	return 0;
}
int card_umara_wizard(int player, int card, event_t event){
/* CARD_ID_UMARA_WIZARD	22039
Umara Wizard	|4|U	(modal front)
Creature - Merfolk Wizard 4/3
Whenever you cast an instant, sorcery, or Wizard spell, ~ gains flying until end of turn. */
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.special_selection_function = &is_instant_sorcery_or_wizard;
		if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) ){
			pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_FLYING, SP_KEYWORD_0);
		}
	}
	return mdfc_front(player, card, event);
}
/* CARD_ID_UMARA_SKYFALLS	22040
Umara Skyfalls	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |U. */

/* CARD_ID_UTILITY_KNIFE	22041
Utility Knife	|1
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +1/+1.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

int card_valakut_awakening(int player, int card, event_t event){
/* CARD_ID_VALAKUT_AWAKENING	22042
Valakut Awakening	|2|R	(modal front)
Instant
Put any number of cards from your hand on the bottom of your library, then draw that many cards plus one. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		char msg[100] = "Select a card to put on the bottom of your library.";
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_ANY, msg);

		int mhc = 0;
		while( hand_count[player] > 0 ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &this_test);
				if( selected != -1 ){
					mhc++;
					put_on_bottom_of_deck(player, selected);
				}
				else{
					break;
				}
		}
		if( mhc > 0 ){
			draw_cards(player, mhc + 1);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}

/* CARD_ID_VALAKUT_STONEFORGE	22043
Valakut Stoneforge	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |R. */

int effect_may_play_card_from_exile(int player, int card, event_t event);
int card_valakut_exploration(int player, int card, event_t event){
/* CARD_ID_VALAKUT_EXPLORATION	22044
Valakut Exploration	|2|R
Enchantment
Landfall - Whenever a land enters the battlefield under your control, exile the top card of your library. You may play that card for as long as it remains exiled.
At the beginning of your end step, if there are cards exiled with ~, put them into their owner's graveyard, then ~ deals that much damage to each opponent. */
	landfall(player, card, event);
	if( event == EVENT_ETB_ABILITY ){
		int iid = deck_ptr[player][0];
		if( iid != -1)
		{
			rfg_top_card_of_deck(player);
			int legacy = create_may_play_card_from_exile_effect(player, card, player, cards_data[iid].id, MPCFE_0);
			get_card_instance(player, legacy)->eot_toughness = CARD_ID_VALAKUT_EXPLORATION;
		}
	}
	if( eot_trigger(player, card, event) ){
		int c, pos, dam = 0;
		card_instance_t* leg;
		for(c=0;c<active_cards_count[player];c++){
			if( (leg = in_play(player, c)) && is_what(player, c, TYPE_EFFECT) && leg->info_slot_fn == effect_may_play_card_from_exile && leg->eot_toughness == CARD_ID_VALAKUT_EXPLORATION ){
				dam++;
				pos = find_iid_in_rfg(player, get_internal_card_id_from_csv_id(leg->targets[0].card));
				if( pos != -1 ){
					from_exile_to_graveyard(player, pos);
				}
			}
		}
		if(dam)
			damage_player(1-player, dam, player, card);
	}
	return global_enchantment(player, card, event);
}

int card_vastwood_fortification(int player, int card, event_t event){
/* CARD_ID_VASTWOOD_FORTIFICATION	22045
Vastwood Fortification	|G	(modal front)
Instant
Put a +1/+1 counter on target creature. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			DECL_INST();
			add_1_1_counter(player, card, inst->targets[0].player, inst->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front_conditional(player, card, event, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL));
}
/* CARD_ID_VASTWOOD_THICKET	22046
Vastwood Thicket	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |G. */

/* CARD_ID_VASTWOOD_SURGE	22047
Vastwood Surge	|3|G
Sorcery
Kicker |4 (You may pay an additional |4 as you cast this spell.)
Search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle. If this spell was kicked, put two +1/+1 counters on each creature you control. */

/* CARD_ID_VERAZOL_THE_SPLIT_CURRENT	22048
Verazol, the Split Current	|X|G|U
Legendary Creature - Serpent 0/0
~ enters the battlefield with a +1/+1 counter on it for each mana spent to cast it.
Whenever you cast a kicked spell, you may remove two +1/+1 counters from ~. If you do, copy that spell. You may choose new targets for the copy. (A copy of a permanent spell becomes a token.) */

int card_veteran_adventurer(int player, int card, event_t event){
/* CARD_ID_VETERAN_ADVENTURER	22049
Veteran Adventurer	|5|G
Creature - Human 5/5
~ is also a Cleric, Rogue, Warrior, and Wizard.
This spell costs |1 less to cast for each creature in your party.
Vigilance */
	vigilance(player, card, event);
	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= party_size(player);
	return 0;
}

/* CARD_ID_VINE_GECKO	22050
Vine Gecko	|1|G
Creature - Elemental Lizard 2/2
The first kicked spell you cast each turn costs |1 less to cast.
Whenever you cast a kicked spell, put a +1/+1 counter on ~. */

/* CARD_ID_WAYWARD_GUIDE_BEAST	22051
Wayward Guide-Beast	|R
Creature - Beast 2/2
Trample, haste
Whenever ~ deals combat damage to a player, return a land you control to its owner's hand. */

/* CARD_ID_WHISPERSTEEL_DAGGER	22052
Whispersteel Dagger	|2|B
Artifact - Equipment
Equipped creature gets +2/+0.
Whenever equipped creature deals combat damage to a player, you may cast a creature spell from that player's graveyard this turn, and you may spend mana as though it were mana of any color to cast that spell.
Equip |3 */

/* CARD_ID_WINDRIDER_WIZARD	22053
Windrider Wizard	|2|U
Creature - Human Wizard 2/2
Flying
Whenever you cast an instant, sorcery, or Wizard spell, you may draw a card. If you do, discard a card. */

int card_yasharn_implacable_earth(int player, int card, event_t event){
/* CARD_ID_YASHARN_IMPLACABLE_EARTH	22054
Yasharn, Implacable Earth	|2|G|W
Legendary Creature - Elemental Boar 4/4
When ~ enters the battlefield, search your library for a basic |H2Forest card and a basic |H2Plains card, reveal those cards, put them into your hand, then shuffle.
Players can't pay life or sacrifice nonland permanents to cast spells or activate abilities. */
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select a basic %s.", SUBTYPE_FOREST));
		test.subtype = get_hacked_subtype(player, card, SUBTYPE_FOREST);
		test.sub2 = SUBTYPE_BASIC;
		test.subtype_flag = F2_MULTISUBTYPE_ALL;
		test.no_shuffle = 1;

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);

		new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select a basic %s.", SUBTYPE_PLAINS));
		test.subtype = get_hacked_subtype(player, card, SUBTYPE_PLAINS);
		test.sub2 = SUBTYPE_BASIC;
		test.subtype_flag = F2_MULTISUBTYPE_ALL;

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
	}
	return 0;
}

int card_zagras_thief_of_heartbeats(int player, int card, event_t event){
/* CARD_ID_ZAGRAS_THIEF_OF_HEARTBEATS	22055
Zagras, Thief of Heartbeats	|4|B|R
Legendary Creature - Vampire Rogue 4/4
This spell costs |1 less to cast for each creature in your party.
Flying, deathtouch, haste
Other creatures you control have deathtouch.
Whenever a creature you control deals combat damage to a planeswalker, destroy that planeswalker. */
	check_legend_rule(player, card, event);
	deathtouch(player, card, event);
	haste(player, card, event);
	if( event == EVENT_MODIFY_COST ){
		COST_COLORLESS -= party_size(player);
	}
	if( event == EVENT_ABILITIES && affected_card_controller == player && affected_card != card && is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
		deathtouch(affected_card_controller, affected_card, event);
	card_instance_t* dam;
	if( (dam = combat_damage_being_dealt(event)) && damage_is_to_planeswalker(dam) && dam->damage_source_player == player && is_what(dam->damage_source_player, dam->damage_source_card, TYPE_CREATURE) )
		kill_card(dam->targets[4].player, dam->targets[4].card, KILL_DESTROY);
	return 0;
}

int card_zareth_san_the_trickster(int player, int card, event_t event){
/* CARD_ID_ZARETH_SAN_THE_TRICKSTER	22056
Zareth San, the Trickster	|3|U|B
Legendary Creature - Merfolk Rogue 4/4
Flash
|2|U|B, Return an unblocked attacking Rogue you control to its owner's hand: Put ~ from your hand onto the battlefield tapped and attacking.
Whenever ~ deals combat damage to a player, you may put target permanent card from that player's graveyard onto the battlefield under your control. */
	check_legend_rule(player, card, event);
	if( event == EVENT_ACTIVATE_FROM_HAND || event == EVENT_CAN_ACTIVATE_FROM_HAND ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.required_subtype = SUBTYPE_ROGUE;
		return ninjutsu_custom_target(player, card, event, MANACOST_XUB(2, 1, 1), &td, CARD_ID_ZARETH_SAN_THE_TRICKSTER);
	}
	ninjutsu(player, card, event, MANACOST_XUB(2, 1, 1), CARD_ID_ZARETH_SAN_THE_TRICKSTER);

	if( damage_dealt_by_me(player, card, event, DDBM_TRIGGER_OPTIONAL | DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_TRACE_DAMAGED_PLAYERS) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		DECL_INST();
		int times_damaged[2] = { BYTE0(inst->targets[1].player), BYTE1(inst->targets[1].player) };
		inst->targets[1].player = 0;
		int i;
		for(i=0; i<2; i++){
			while( times_damaged[i] ){
				if( any_in_graveyard_by_type(i, TYPE_PERMANENT) && new_select_target_from_grave(player, card, i, SFG_0, AI_MAX_CMC, &test, 0) > -1 ){
					reanimate_permanent(player, card, i, inst->targets[0].player, REANIMATE_DEFAULT);
				}
				times_damaged[i]--;
			}
		}
	}

	return flash(player, card, event);
}

int card_zof_consumption(int player, int card, event_t event){
/* CARD_ID_ZOF_CONSUMPTION	22057
Zof Consumption	|4|B|B	(modal front)
Sorcery
Each opponent loses 4 life and you gain 4 life. */
	if( ! MDFC_EVENT(player, card, event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		lose_life(1-player, 4);
		gain_life(player, 4);
		kill_card(player, card, KILL_DESTROY);
	}

	return mdfc_front(player, card, event);
}
/* CARD_ID_ZOF_BLOODBOG	22058	// mdfc_back_etb_tapped_land()
Zof Bloodbog	""	(modal back)
Land
~ enters the battlefield tapped.
|T: Add |B. */

/* CARD_ID_ZULAPORT_DUELIST	22059
Zulaport Duelist	|U
Creature - Human Rogue 1/1
Flash
When ~ enters the battlefield, up to one target creature gets -2/-0 until end of turn. Its controller mills two cards. (They put the top two cards of their library into their graveyard.) */

#undef MDFC_EVENT