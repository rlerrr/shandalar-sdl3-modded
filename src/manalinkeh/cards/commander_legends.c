#include "manalink.h"

// Functions
extern int general_has_partner(int);
extern int get_partner_with_id(int);
extern int who_is_the_monarch(void);

static int encore_legacy(int player, int card, event_t event){
  if (event == EVENT_SET_LEGACY_EFFECT_NAME && get_card_instance(player, card)->targets[0].card > -1 ){
	  scnprintf(set_legacy_effect_name_addr, 51, "Encore");
	}
  if (event == EVENT_SET_LEGACY_EFFECT_TEXT)
	{
	  scnprintf(set_legacy_effect_name_addr, 400, "Encore\n Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step.");
	}
	
	PARAM_CHECK();
	card_instance_t *instance = get_card_instance(player, card);
	if( instance ){
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( p > -1 && c > -1 ){
			haste(p, c, event);
			attack_if_able(p, c, event);
			if( eot_trigger(player, card, event) ){
				if( ! check_state(p, c, STATE_OUBLIETTED) )
					kill_card(p, c, KILL_SACRIFICE);
				else
					kill_card(player, card, KILL_EXILE);
			}
		}
	}
	return 0;
}
static void generate_encore_token(int player, int card, int csvid){
	  token_generation_t token;
	  default_token_definition(player, card, csvid, &token);
	  token.legacy = 1;
	  token.special_code_for_legacy = &encore_legacy;
	  generate_token(&token);
}
static int encore(int player, int card, event_t event, card_id_t cid, int x, int b, int u, int g, int r, int w){
	//Encore: [MANACOST], Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step.

 if (event == EVENT_GRAVEYARD_ABILITY
	  && has_mana_multi(player, x, b, u, g, r, w) && can_sorcery_be_played(player, event))
	return GA_BASIC;

  if (event == EVENT_PAY_FLASHBACK_COSTS)
	{
	  charge_mana_multi(player, x, b, u, g, r, w);
	  if (cancel != 1)
		return GAPAID_EXILE;
	}

  if (event == EVENT_RESOLVE_ACTIVATED_GRAVEYARD_ABILITY)
	{
		generate_encore_token(player, card, cid);
	}

  return event == EVENT_CAN_CAST;
}

static int count_how_many_times_a_commander_was_played(int player){
	int edh_card = locate_edh_card(player);
	int amount = 0;
	if( edh_card != -1 ){
		amount = (count_counters(player, edh_card, COUNTER_VORTEX)/2) + (count_counters(player, edh_card, COUNTER_VELOCITY)/2);
	}
	return amount;
}

// Cards

int card_abomination_of_llanowar(int player, int card, event_t event){
/* CARD_ID_ABOMINATION_OF_LLANOWAR	22060 == 0x20127e3
Abomination of Llanowar	|1|B|G
Legendary Creature - Elf Horror 100/100
Vigilance; menace (This creature can't be blocked except by two or more creatures.)
~'s power and toughness are each equal to the number of Elves you control plus the number of Elf cards in your graveyard.
*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	menace(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		set_base_pt(count_graveyard_by_subtype(player, SUBTYPE_ELF) + count_subtype(player, TYPE_ANY, SUBTYPE_ELF));
	}

	return 0;
}

int card_aesi_tyrant_of_gyre_strait(int player, int card, event_t event){
/* CARD_ID_AESI_TYRANT_OF_GYRE_STRAIT	22061 == 0x20127e8
Aesi, Tyrant of Gyre Strait	|4|G|U
Legendary Creature - Serpent 5/5
You may play an additional land on each of your turns.
Whenever a land enters the battlefield under your control, you may draw a card.
*/
	check_legend_rule(player, card, event);

	landfall_mode(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}

	return card_exploration(player, card, event);
}

int card_akromas_will(int player, int card, event_t event){
/* CARD_ID_AKROMAS_WILL	22062 == 0x20127ed
Akroma's Will	|3|W
Instant
Choose one. If you control a commander as you cast this spell, you may choose both.
* Creatures you control gain flying, vigilance, and double strike until end of turn.
* Creatures you control gain lifelink, indestructible, and protection from all colors until end of turn.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
						"Flying, vigilance, double strike", 1, current_phase < PHASE_FIRST_STRIKE_DAMAGE ? 10 : 1,
						"Lifelink, indestructible, protection from all colors", 1, current_turn != player ? 15 : 1,
						"Do both", liutenant(player), 20);
		// default choice == 1
		int key = KEYWORD_FLYING | KEYWORD_DOUBLE_STRIKE;
		int skey = SP_KEYWORD_VIGILANCE;
		if( choice == 2 ){
			key = KEYWORD_PROT_COLORED;
			skey = SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_LIFELINK;
		}
		if( choice == 3 ){
			key |= KEYWORD_PROT_COLORED;
			skey |= SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_LIFELINK;
		}
		pump_creatures_until_eot_no_repeat(player, card, player, choice, key, skey, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_akroma_vision_of_ixidor(int player, int card, event_t event){
/* CARD_ID_AKROMA_VISION_OF_IXIDOR	22063  == 0x20127f2
Akroma, Vision of Ixidor	|5|W|W
Legendary Creature - Angel 6/6
Flying, first strike, vigilance, trample
At the beginning of each combat, until end of turn, each other creature you control gets +1/+1 if it has flying, +1/+1 if it has first strike, and so on for double strike, deathtouch, haste, hexproof, indestructible, lifelink,
menace, protection, reach, trample, vigilance, and partner.
Partner
*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if( beginning_of_combat(player, card, event, ANYBODY) ){
		int c;
		for(c=0;c<active_cards_count[player];c++){
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && c != card ){
				int abils = get_abilities(player, c, EVENT_ABILITIES, -1);
				int abils_mask = (KEYWORD_FLYING | KEYWORD_TRAMPLE | KEYWORD_FIRST_STRIKE | KEYWORD_REACH | KEYWORD_DOUBLE_STRIKE);
				int s_abils = get_special_abilities(player, c);
				int s_abils_mask = (SP_KEYWORD_DEATHTOUCH | SP_KEYWORD_HASTE | SP_KEYWORD_HEXPROOF | SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_LIFELINK | SP_KEYWORD_MENACE | SP_KEYWORD_VIGILANCE);

				int prot_mask = KEYWORD_PRISTINE | KEYWORD_PROT_INSTANTS | KEYWORD_PROT_SORCERIES |
								KEYWORD_PROT_CREATURES | KEYWORD_PROT_LANDS;
				int id = get_id(player, c);
				/* A creature with more than one instances of one of the listed keywords gets just +1/+1 for that keyword. Similarly, if a creature has multiple variants of the same keyword (e.g. protection from black and from red),
					it gets just +1/+1 for that keyword. (2020-11-10)*/
				int pump = 	num_bits_set( abils & abils_mask ) +
						num_bits_set(s_abils & s_abils_mask) +
						((abils & prot_mask) || is_protected_from(player, c, -1, -1, IPF_QUERY)) +
						(general_has_partner(id) || get_partner_with_id(id) > -1);
				if( pump )
					pump_until_eot_merge_previous(player, card, player, c, pump, pump);
			}
		}
	}

	return 0;
}

int card_alena_kessig_trapper(int player, int card, event_t event){
/* CARD_ID_ALENA_KESSIG_TRAPPER	22064 == 0x20127f7
Alena, Kessig Trapper	|4|R
Legendary Creature - Human Scout 4/3
First strike
|T: Add an amount of |R equal to the greatest power among creatures you control that entered the battlefield this turn.
Partner (You can have two commanders if both have partner.)
*/
// needs to be referenced in "check_card_for_rules_engine" in "rules_engine.c" under the "traps" section in order to work. See "card_oran_rief_the_vastwood" in "zendikar.c".
	check_legend_rule(player, card, event);
	int count = 0;
	if (event == EVENT_COUNT_MANA || event == EVENT_ACTIVATE || (event == EVENT_CAN_ACTIVATE && player == AI)){	// Only count if it'll actually be needed
		int c;
		for(c=active_cards_count[player]-1; c>-1; c--){
			if( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && check_special_flags(player, c, SF_JUST_CAME_INTO_PLAY) ){
				int pow = get_power(player, c);
				if( pow > count )
					count = pow;
			}
		}
	}
	return mana_producing_creature(player, card, event, 48, COLOR_RED, count);
}

static int alhard_solemn_ritualist_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_ALHARU_SOLEMN_RITUALIST ){
				kill_card(player, card, KILL_EXILE);
			}
		}
	}

	if( get_card_instance(player, card)->damage_target_player > -1 && effect_follows_control_of_attachment(player, card, event) ){
		return 0;
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t *instance= get_card_instance(player, card);
		if( in_play(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) && count_1_1_counters(affected_card_controller, affected_card) )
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
			count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.pow = 1;
		token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		token.qty = amount;
		generate_token(&token);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_alharu_solemn_ritualist(int player, int card, event_t event){
/* CARD_ID_ALHARU_SOLEMN_RITUALIST	22065 == 0x20127fc
Alharu, Solemn Ritualist	|4|W
Legendary Creature - Human Monk 3/3
When ~ enters the battlefield, put a +1/+1 counter on each of up to two other target creatures.
Whenever a nontoken creature you control with a +1/+1 counter on it dies, create a 1/1 |Swhite Spirit creature token with flying.
Partner (You can have two commanders if both have partner.)
*/

	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		state_untargettable(player, card, 1);
		DECL_INST();
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.allowed_controller = td1.preferred_controller = player;
		int tgs[3] = {card, -1, -1};
		int i;
		for(i=0; i<2; i++){
			if( can_target(&td1) ){
				if( new_pick_target(&td1, "TARGET_CREATURE_YOU_CONTROL", 0, 0) ){
					tgs[i+1] = inst->targets[0].card;
					state_untargettable(player, tgs[i+1], 1);
					inst->number_of_targets = 0;
				}
				else
					break;
			}
		}
		for(i=0; i<3; i++){
			if( tgs[i] != -1 ){
				state_untargettable(player, tgs[i], 0);
				if( i != 0 )
					add_1_1_counter(player, card, player, tgs[i]);
			}
		}
	}

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == alhard_solemn_ritualist_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &alhard_solemn_ritualist_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( in_play(affected_card_controller, affected_card) && is_this_dying(affected_card_controller, affected_card) && count_1_1_counters(affected_card_controller, affected_card) ){
			count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);
		}
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		int amount = BYTE0(result);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.pow = 1;
		token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		token.qty = amount;
		generate_token(&token);
	}

	return 0;
}

int card_amareth_the_lustrous(int player, int card, event_t event){
/* CARD_ID_AMARETH_THE_LUSTROUS	22066 == 0x2012801
Amareth, the Lustrous	|3|G|W|U
Legendary Creature - Dragon 6/6
Flying
Whenever another permanent enters the battlefield under your control, look at the top card of your library. If it shares a card type with that permanent, you may reveal that card and put it into your hand.
*/
	check_legend_rule(player, card, event);
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && !(trigger_cause_controller == player && trigger_cause == card) )
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_PERMANENT, NULL, player, card);

	if( event == EVENT_ETB_ABILITY ){
		int *deck = deck_ptr[player];
		type_t typ_trig = get_type(trigger_cause_controller, trigger_cause);
		int iid;
		if( (iid = deck[0]) != -1 ){
			int card_added = add_card_to_hand(player, iid);
			type_t typ_deck;
			if( card_added != -1 ){
				typ_deck = get_type_with_iid(player, card_added, iid);
				obliterate_card(player, card_added);
			}
			else{
				typ_deck = get_type_with_iid(-1, -1, iid);
			}

			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a card to add to your hand");
			test.qty = ( typ_trig & typ_deck ) ? 1 : 0;
			reveal_top_cards_of_library_and_choose(player, card, player, 1, 0, TUTOR_HAND, 1, TUTOR_0, 0, &test);
		}
	}

	return 0;
}

int card_amphin_mutineer(int player, int card, event_t event){
/* CARD_ID_AMPHIN_MUTINEER	22067 == 0x2012806
Amphin Mutineer	|3|U
Creature - Salamander Pirate 3/3
When ~ enters the battlefield, exile up to one target non-Salamander creature. That creature's controller creates a 4/3 |Sblue Salamander Warrior creature token.
Encore |4|U|U (|4|U|U, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step.
Activate only as a sorcery.)
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.required_subtype = SUBTYPE_SALAMANDER;
		td1.special = TARGET_SPECIAL_ILLEGAL_SUBTYPE;

		card_instance_t *instance= get_card_instance(player, card);

		if( can_target(&td1) ){
			if( new_pick_target(&td1, "Select up to one target non-Salamander creature", 0, GS_LITERAL_PROMPT) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_EXILE);

				token_generation_t token;
				default_token_definition(player, card, CARD_ID_SALAMANDER_WARRIOR, &token);
				token.t_player = instance->targets[0].player;
				token.color_forced = COLOR_TEST_BLUE;
				generate_token(&token);
			}
		}
		instance->number_of_targets = 0;
	}

	return encore(player, card, event, CARD_ID_AMPHIN_MUTINEER, MANACOST_XU(4, 2));
}

int card_anara_wolvid_familiar(int player, int card, event_t event){
/* CARD_ID_ANARA_WOLVID_FAMILIAR	22068 == 0x201280b
Anara, Wolvid Familiar	|3|G
Legendary Creature - Wolf Beast 4/4
As long as it's your turn, commanders you control have indestructible. (Effects that say "destroy" don't destroy them. A creature with indestructible can't be destroyed by damage.)
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES && current_turn == player && check_special_flags2(affected_card_controller, affected_card, SF2_COMMANDER) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && affected_card_controller == player )
		indestructible(affected_card_controller, affected_card, event);

	return 0;
}

/* CARD_ID_ANNOYED_ALTISAUR	22069 == 0x2002235 card_enlisted_wurm
Annoyed Altisaur	|5|G|G
Creature - Dinosaur 6/5
Reach, trample
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
*/

int card_anointer_of_valor(int player, int card, event_t event){
/* CARD_ID_ANOINTER_OF_VALOR	22070 == 0x2012810
Anointer of Valor	|5|W
Creature - Angel 3/5
Flying
Whenever a creature attacks, you may pay |3. When you do, put a +1/+1 counter on that creature.
*/
	store_attackers(player, card, event, DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 1);
	if ( event == EVENT_DAT_ABILITY ) {
	  card_instance_t* instance = get_card_instance(player, card);
	  int amt = instance->info_slot;
	  unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
	  for (--amt; (amt >= 0 && has_mana(player, COLOR_COLORLESS, 3)); --amt)
		if (in_play(current_turn, attackers[amt])){
			add_status(current_turn, attackers[amt], STATUS_RED_BORDER);
			charge_mana(player, COLOR_COLORLESS, 3);
			remove_status(current_turn, attackers[amt], STATUS_RED_BORDER);
			if( spell_fizzled != 1 )
				add_1_1_counter(player, card, current_turn, attackers[amt]);
		}
	}
	return 0;
}

int card_apex_devastator(int player, int card, event_t event){
/* CARD_ID_APEX_DEVASTATOR	22071 == 0x2012815
Apex Devastator	|8|G|G
Creature - Chimera Hydra 10/10
Cascade, cascade, cascade, cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order. Multiple instances of cascade each trigger separately.)
*/
	multicascade(player, card, event, 4);

	return 0;
}

static int encore_granted_legacy(int player, int card, event_t event){
  /* targets:
   * [0].card: iid of chosen card
   * [1].player: graveyard_source value
   * [1].card: tentative position in graveyard
   * [2].player: flags. If it's left to "-1", it just acts like a normal flashback
						1<<0 --> can play the card without paying its mana cost (Sins of the Past)
	 [2].card: player whose graveyard we are casting from
   */

  if (event == EVENT_CLEANUP || (event == EVENT_STATIC_EFFECTS && get_card_instance(player, card)->targets[1].card == -1))
	{	// no longer in graveyard
	  kill_card(player, card, KILL_EXILE);
	}

  if (!IS_GAA_EVENT(event))
	return 0;

  card_instance_t* instance = get_card_instance(player, card);

  if (event == EVENT_CAN_ACTIVATE && instance->targets[5].player != 66 )
	{
	  instance->targets[1].card = find_in_graveyard_by_source(instance->targets[2].card, instance->targets[1].player, instance->targets[1].card);

		if (instance->targets[1].card != -1	// must still be in graveyard
			&& has_mana_to_cast_iid(player, event, instance->targets[0].card)
			&& can_sorcery_be_played(player, event)
		  ){
			return 1;
		}
	}

  if( event == EVENT_ACTIVATE ){
		int iid = instance->targets[0].card;
		int csvid = cards_data[iid].id;
		int source = instance->targets[1].player;
		int pos = instance->targets[1].card;
		int gyp = instance->targets[2].card;

		charge_mana_from_id(player, -1, event, csvid);
		if( spell_fizzled != 1 ){
			pos = find_in_graveyard_by_source(gyp, source, pos);
			rfg_card_from_grave(gyp, pos);
			instance->targets[5].player = 66;
			instance->targets[5].card = csvid;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_encore_token(instance->parent_controller, instance->parent_card, instance->targets[5].card);
		instance->targets[1].player = instance->targets[1].card = -1;
		kill_card(player, card, KILL_EXILE);
	}


  return 0;
}
static void create_encore_granted_legacy(int player, int card, int graveyard_pos){
  ASSERT(graveyard_pos >= 0);

  int leg = create_legacy_activate(player, card, &encore_granted_legacy);
  card_instance_t* legacy = get_card_instance(player, leg);
  int gyp = player;
  legacy->targets[0].card = get_grave(gyp)[graveyard_pos];	//iid
  legacy->targets[1].player = graveyard_source[gyp][graveyard_pos];	//graveyard_src
  legacy->targets[1].card = graveyard_pos;	//pos
  legacy->targets[2].card = gyp;
  legacy->targets[3].player = player;	//hlp
  legacy->targets[3].card = card;	//hlc
  create_card_name_legacy(player, leg, cards_data[get_grave(gyp)[graveyard_pos]].id);
}
int card_araumi_of_the_dead_tide(int player, int card, event_t event){
/* CARD_ID_ARAUMI_OF_THE_DEAD_TIDE	22072 == 0x201281a
Araumi of the Dead Tide	|1|U|B
Legendary Creature - Merfolk Wizard 1/4
|T, Exile cards from your graveyard equal to the number of opponents you have: Target creature card in your graveyard gains encore until end of turn. The encore cost is equal to its mana cost. (Exile the creature card and pay its mana cost: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select target creature card.");
	SET_BYTE0(test.ai_selection_mode) = SET_BYTE1(test.ai_selection_mode) = AI_MAX_VALUE;

	if( event == EVENT_CAN_ACTIVATE ){
		int value = generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, 0, &test, GS_GRAVE_RECYCLER);
		if( value && (player == HUMAN || count_graveyard(player) > 1) )
			return value;
	}
	if ( event == EVENT_ACTIVATE ){
		test_definition_t test2;
		new_default_test_definition(&test2, TYPE_ANY, "Select a card to exile.");
		SET_BYTE0(test2.ai_selection_mode) = SET_BYTE1(test2.ai_selection_mode) = AI_MIN_VALUE;

		test.id = 904;
		test.id_flag = DOESNT_MATCH;

		int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 0, AI_MIN_VALUE, -1, &test2);
		if( selected != -1 ){
			int iid = turn_card_in_grave_face_down(player, selected);
			if( new_special_count_grave(player, &test) )	// Did I just flip the only creature in my graveyard?
				generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, TYPE_NONE, &test, GS_GRAVE_RECYCLER);
			else
				spell_fizzled = 1;
			turn_card_in_grave_face_up(player, selected, iid);
			if( spell_fizzled != 1 ){
				rfg_card_from_grave(player, selected);
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if (selected != -1){
			create_encore_granted_legacy(instance->parent_controller, instance->parent_card, selected);
		}
	}

	return 0;
}

int card_archelos_lagoon_mystic(int player, int card, event_t event){
/* CARD_ID_ARCHELOS_LAGOON_MYSTIC	22073 == 0x201281f
Archelos, Lagoon Mystic	|1|B|G|U
Legendary Creature - Turtle Shaman 2/4
As long as ~ is tapped, other permanents enter the battlefield tapped.
As long as ~ is untapped, other permanents enter the battlefield untapped.
*/
	check_legend_rule(player, card, event);

	// This is going to be an approximation until we want to use timestamps for this - so expect bad interactions with eg. Kismet
	if( event == EVENT_STATIC_EFFECTS ){
		card_flags[player] |= CFLAGS_ARCHELOS;
	}

	if( (event == EVENT_CAST_SPELL || event == EVENT_ENTERING_THE_BATTLEFIELD_AS_CLONE) && ! affect_me(player, card) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
		if( is_tapped(player, card) ){
			add_state(affected_card_controller, affected_card, STATE_TAPPED);
		}
		else{
			if( check_state(affected_card_controller, affected_card, STATE_TAPPED) )
				remove_state(affected_card_controller, affected_card, STATE_TAPPED);
		}
	}

	return 0;
}

int card_archon_of_coronation(int player, int card, event_t event){
/* CARD_ID_ARCHON_OF_CORONATION	22074 == 0x2012824
Archon of Coronation	|4|W|W
Creature - Archon 5/5
Flying
When ~ enters the battlefield, you become the monarch.
As long as you're the monarch, damage doesn't cause you to lose life. (When a creature deals combat damage to you, its controller still becomes the monarch.)
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}
	if( event == EVENT_STATIC_EFFECTS ){
		card_flags[player] |= CFLAGS_ARCHON_OF_CORONATION;
	}

	return 0;
}

static const char* aura_or_equipment(int who_chooses, int player, int card, int source_player, int source_card){

	if( has_subtype(player, card, SUBTYPE_EQUIPMENT) && ! is_what(player, card, TYPE_CREATURE) )
		return NULL;
	if( has_subtype(player, card, SUBTYPE_AURA) &&
		( player != AI || has_subtype(player, card, SUBTYPE_AURA_PERMANENT))
		)
		return NULL;

	return "must be an Equipment or Aura.";
}
static const char* aura_enchanting_player(int who_chooses, int player, int card, int source_player, int source_card){

	card_instance_t* inst;
	if( is_what(player, card, TYPE_ENCHANTMENT) &&
		(inst = in_play(player, card))->damage_target_player != -1 &&
		inst->damage_target_card == -1
	)
		return NULL;

	return "must be an Equipment or Aura.";
}
int card_ardenn_intrepid_archaeologist(int player, int card, event_t event){
/* CARD_ID_ARDENN_INTREPID_ARCHAEOLOGIST	22075 == 0x2012829
Ardenn, Intrepid Archaeologist	|2|W
Legendary Creature - Kor Scout 2/2
At the beginning of combat on your turn, you may attach any number of Auras and Equipment you control to target permanent or player.
Partner (You can have two commanders if both have partner.)
*/

// Not 100% accurate or it will be a nightmare to implement. Also it will probably mess the AI.

	check_legend_rule(player, card, event);

	if( beginning_of_combat(player, card, event, player) ){
		card_instance_t *instance = get_card_instance(player, card);


	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_PERMANENT|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.preferred_controller = player;
		if( new_pick_target(&td, "Select target permanent or player.", 0, GS_LITERAL_PROMPT) ){
			int tp = instance->targets[0].player;
			int tc = instance->targets[0].card;
			instance->number_of_targets = 0;

			if(tc != -1 ){
				default_target_definition(player, card, &td, TYPE_PERMANENT);
				td.allowed_controller = td.preferred_controller = player;
				td.illegal_abilities = 0;
				td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
        td.extra = target_predicate_extra(aura_or_equipment);
        td.allow_cancel = 2;
				while( can_target(&td) ){
						if( new_pick_target(&td, "Select an Aura or Equipment", 0, GS_LITERAL_PROMPT) ){
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							if( has_subtype(instance->targets[0].player, instance->targets[0].card, SUBTYPE_EQUIPMENT) ){
								if( is_what(tp, tc, TYPE_CREATURE) )
									equip_target_creature(instance->targets[0].player, instance->targets[0].card, tp, tc);
							}
							else{
								set_special_flags(instance->targets[0].player, instance->targets[0].card, SF_MOVE_AURA_LEGAL_TARGET | SF_TARGETS_ALREADY_SET);
								card_instance_t* aur = get_card_instance(instance->targets[0].player, instance->targets[0].card);
								aur->targets[0].player = tp; aur->targets[0].card = tc;
								if( call_card_function(instance->targets[0].player, instance->targets[0].card, EVENT_MOVE_AURA) )
									call_card_function(instance->targets[0].player, instance->targets[0].card, EVENT_RESOLVE_MOVING_AURA);
								remove_special_flags(instance->targets[0].player, instance->targets[0].card, SF_MOVE_AURA_LEGAL_TARGET | SF_TARGETS_ALREADY_SET);
							}
							instance->number_of_targets = 0;
						}
						else
							break;
				}
				remove_untargettable_from_all();
			}
			else{
				default_target_definition(player, card, &td, TYPE_PERMANENT);
				td.allowed_controller = td.preferred_controller = player;
				td.illegal_abilities = 0;
				td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
				td.extra = target_predicate_extra(aura_enchanting_player);
				while( can_target(&td) ){
						if( new_pick_target(&td, "Select an Aura you control enchanting a player.", 0, GS_LITERAL_PROMPT) ){
							state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
							card_instance_t* aur = get_card_instance(instance->targets[0].player, instance->targets[0].card);
							aur->damage_target_player = aur->targets[4].player = aur->targets[0].player = tp;
							aur->damage_target_card = aur->targets[4].card = aur->targets[0].card = -1;

							instance->number_of_targets = 0;
						}
						else
							break;
				}
				remove_untargettable_from_all();
			}
		}
	}

	return 0;
}

int card_armix_filigree_thrasher(int player, int card, event_t event){
/* CARD_ID_ARMIX_FILIGREE_THRASHER	22076 == 0x201282e
Armix, Filigree Thrasher	|2|B
Legendary Artifact Creature - Golem 3/2
Whenever ~ attacks, you may discard a card. When you do, target creature defending player controls gets -X/-X until end of turn, where X is the number of artifacts you control plus the number of artifact cards in your graveyard.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_AI(player), 0);
	if ( event == EVENT_DAT_ABILITY ) {
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to discard.");
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MIN_VALUE, -1, &test);
		if( selected != -1 ){
			new_discard_card(player, selected, 0, player);
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);
			td.allow_cancel = 0;
			if( can_target(&td) && new_pick_target(&td, "Select target creature opponent controls.", 0, GS_LITERAL_PROMPT) ){
				int count = count_subtype(player, TYPE_ARTIFACT, -1) + count_graveyard_by_type(player, TYPE_ARTIFACT);
				pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -count, -count);
			}
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

static int is_aura_or_equipment_by_iid(int iid, intptr_t unused, int player, int card){

	if( (is_what(-1, iid, TYPE_ARTIFACT) && has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_EQUIPMENT)) ||
		(is_what(-1, iid, TYPE_ENCHANTMENT) && has_subtype_by_id(player, cards_data[iid].id, SUBTYPE_AURA)) )
	{
		return 1;
	}

	return 0;
}
int card_armored_skyhunter(int player, int card, event_t event){
/* CARD_ID_ARMORED_SKYHUNTER	22077 == 0x2012833
Armored Skyhunter	|3|W
Creature - Cat Knight 3/3
Flying
Whenever ~ attacks, look at the top six cards of your library. You may put an Aura or Equipment card from among them onto the battlefield.
		If an Equipment is put onto the battlefield this way, you may attach it to a creature you control. Put the rest of those cards on the bottom of your library in a random order.
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		card_instance_t *instance = get_card_instance(player, card);

		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select an Aura or Equipment card.");
		test.special_selection_function = &is_aura_or_equipment_by_iid;
		int selected = reveal_top_cards_of_library_and_choose(player, player, player, 6, 0, TUTOR_PLAY, 1, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		if( selected > -1 && has_subtype(player, selected, SUBTYPE_EQUIPMENT) ){
			target_definition_t td;
			default_target_definition(player, selected, &td, TYPE_CREATURE);
			td.allowed_controller = td.preferred_controller = player;
			if( can_target(&td) && new_pick_target(&td, "Select target creature to attach the Equipment.", 0, GS_LITERAL_PROMPT) ){
				equip_target_creature(player, selected, instance->targets[0].player, instance->targets[0].card);
			}
		}
		instance->number_of_targets = 0;
	}

	return 0;
}

/* CARD_ID_AURORA_PHOENIX	22078 == 0x2002235 card_enlisted_wurm + code inside "do_multicascade" in "alara_reborn.c"
Aurora Phoenix	|4|R|R
Creature - Phoenix 5/3
Flying
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
Whenever you cast a spell with cascade, return ~ from your graveyard to your hand.
*/

/* CARD_ID_AVERNA_THE_CHAOS_BLOOM	22079 == 0x200ad13 CARD_ID_BARKTOOTH_WARBEARD + code inside "do_multicascade" in "alara_reborn.c"
Averna, the Chaos Bloom	|G|U|R
Legendary Creature - Elemental Shaman 4/2
As you cascade, you may put a land card from among the exiled cards onto the battlefield tapped. (Do this after the last card is exiled but before deciding whether to cast a nonland card.)
*/

int card_azure_fleet_admiral(int player, int card, event_t event){
/* CARD_ID_AZURE_FLEET_ADMIRAL	22080 == 0x2012838
Azure Fleet Admiral	|3|U
Creature - Human Pirate 3/3
When ~ enters the battlefield, you become the monarch.
~ can't be blocked by creatures the monarch controls.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	if ( event == EVENT_BLOCK_LEGALITY && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) && who_is_the_monarch() != player ){
		event_result = 1;
	}

	return 0;
}

int card_belbe_corrupted_observer(int player, int card, event_t event){
/* CARD_ID_BELBE_CORRUPTED_OBSERVER	22081 == 0x201283d
Belbe, Corrupted Observer	|B|G
Legendary Creature - Phyrexian Zombie Elf 2/2
At the beginning of each player's postcombat main phase, that player adds |C|C for each of your opponents who lost life this turn. (Damage causes loss of life.)
*/

	check_legend_rule(player, card, event);

	if( beginning_of_phase(player, card, event, ANYBODY, -1, PHASE_MAIN2) && get_trap_condition(1-player, TRAP_LIFE_LOST) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		produce_mana(current_turn, COLOR_COLORLESS, 2);
	}

	return 0;
}

int card_bell_borca_spectral_sergeant(int player, int card, event_t event){
/* CARD_ID_BELL_BORCA_SPECTRAL_SERGEANT	22082 == 0x2012842
Bell Borca, Spectral Sergeant	|2|R|W
Legendary Creature - Spirit Soldier 100/5
Note the mana value of each card as it's put into exile.
~'s power is equal to the greatest number noted for it this turn.
At the beginning of your upkeep, exile the top card of your library. You may play that card this turn.
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_CARD_TO_EXILE ){	// I would bet there are some applications of casting that inappropriately put a card into exile solely for implementation. play_card_in_exile_for_free_commander() *did but I bet there are more
		int cmc = get_cmc_by_internal_id(affected_card);
		DECL_INST();
		if( cmc > inst_info(inst, CARD_ID_BELL_BORCA_SPECTRAL_SERGEANT).data2 )
			set_inst_info(inst, CARD_ID_BELL_BORCA_SPECTRAL_SERGEANT, 0, cmc);
	}

	if( event== EVENT_POWER && affect_me(player, card) ){
		card_instance_t* inst;
		set_base_pt( (player > -1 && card > -1) ? MAX(0, inst_info((inst = get_card_instance(player, card)), CARD_ID_BELL_BORCA_SPECTRAL_SERGEANT).data2) : 0);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int csvid = cards_data[deck_ptr[player][0]].id;
		rfg_top_card_of_deck(player);
		create_may_play_card_from_exile_effect(player, card, player, csvid, MPCFE_UNTIL_EOT);
	}

	if( event == EVENT_CLEANUP ){
		DECL_INST();
		clear_info(inst, CARD_ID_BELL_BORCA_SPECTRAL_SERGEANT);
	}

	return 0;
}

/* CARD_ID_BENEVOLENT_BLESSING	22083
Benevolent Blessing	|1|W
Enchantment - Aura
Flash
Enchant creature
As ~ enters the battlefield, choose a color.
Enchanted creature has protection from the chosen color. This effect doesn't remove Auras and Equipment you control that are already attached to it.
*/

int card_biowaste_blob(int player, int card, event_t event){
/* CARD_ID_BIOWASTE_BLOB	22084 == 0x2012847
Biowaste Blob	|2|G|G
Creature - Ooze 0/0
Oozes you control get +1/+1.
At the beginning of your upkeep, if you control a commander, create a token that's a copy of ~.
*/
	if( trigger_condition == TRIGGER_UPKEEP && current_turn == player && liutenant(player) )
		upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( liutenant(player) ){
			token_generation_t token;
			default_token_definition(player, card, get_id(player, card), &token);
			generate_token(&token);
		}
	}

	boost_creature_type(player, card, event, SUBTYPE_OOZE, 1, 1, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	return 0;
}

int card_bladegriff_prototype(int player, int card, event_t event){
/* CARD_ID_BLADEGRIFF_PROTOTYPE	22085 == 0x201284c
Bladegriff Prototype	|5
Artifact Creature - Griffin 3/2
Flying
Whenever ~ deals combat damage to a player, destroy target nonland permanent of that player's choice that one of your opponents controls.
*/
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int p;
		for(p=0; p<2; p++){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.illegal_type = TYPE_LAND;
			td.allowed_controller = td.preferred_controller = 1-player;
			td.who_chooses = p;
			td.allow_cancel = 0;
			while( times_damaged[p] && can_target(&td) ){
					if( p == 1-player ){
						new_pick_target(&td, "Select target nonland permanent you control.", 0, GS_LITERAL_PROMPT);
					}
					else{
						new_pick_target(&td, "Select target nonland permanent your opponent controls.", 0, GS_LITERAL_PROMPT);
					}
					kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
					instance->number_of_targets = 0;
					times_damaged[p]--;
			}
		}
	}

	return 0;
}

int card_blazing_sunsteel(int player, int card, event_t event){
/* CARD_ID_BLAZING_SUNSTEEL	22086 == 0x2012851
Blazing Sunsteel	|1|R
Artifact - Equipment
Equipped creature gets +1/+0 for each opponent you have.
Whenever equipped creature is dealt damage, it deals that much damage to any target.
Equip |4
*/
	if( is_equipping(player, card) && ! is_humiliated(player, card, AL_TRIG) ){
		card_instance_t* instance = get_card_instance(player, card);
		card_instance_t* damage = damage_being_dealt(event);
		if (damage
			&& damage->damage_target_card == instance->damage_target_card && damage->damage_target_player == instance->damage_target_player)
		{

		  if (instance->info_slot < 8)
			{
			  if (instance->info_slot < 1)
				instance->info_slot = 1;

			  instance->targets[instance->info_slot++].player = damage->info_slot;
			}
		}

	  if (trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && reason_for_trigger_controller == player)
		{
		  if (instance->info_slot > 1)
			{
			  if (event == EVENT_TRIGGER)
				event_result |= RESOLVE_TRIGGER_MANDATORY;

			  if (event == EVENT_RESOLVE_TRIGGER)
				{
				  target_definition_t td;
				  default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
				  td.illegal_abilities = get_protections_from(instance->damage_target_player, instance->damage_target_card);
				  td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
				  td.allow_cancel = 0;

				  char prompt[100];
				  prompt[0] = 0;

				  // Free up info_slot and targets, just in case something triggers instantly (and improperly) which eventually results in dealing damage back.
				  int i, dam[10];
				  for (i = 1; i < instance->info_slot; ++i)
					dam[i] = instance->targets[i].player;

				  int numdam = instance->info_slot;
				  instance->info_slot = 1;

				  for (i = 1; i < numdam; ++i)
					{
					  if (ai_is_speculating != 1)
						{
						  load_text(0, "TARGET_ANY");
						  scnprintf(prompt, 100, "%s (%d damage)", text_lines[0], dam[i]);
						}
					  instance->number_of_targets = 0;
					  if (can_target(&td) && pick_next_target_noload(&td, prompt))
						damage_creature(instance->targets[0].player, instance->targets[0].card, dam[i], instance->damage_target_player, instance->damage_target_card);
					}
				}
			}
		}
	}

	return vanilla_equipment(player, card, event, 4, 1, 0, 0, 0);
}

int card_blim_comedic_genius(int player, int card, event_t event){
/* CARD_ID_BLIM_COMEDIC_GENIUS	22087 == 0x2012856
Blim, Comedic Genius	|2|B|R
Legendary Creature - Imp 4/3
Flying
Whenever ~ deals combat damage to a player, that player gains control of target permanent you control. Then each player loses life and discards cards equal to the number of permanents
they control but don't own.
*/
	check_legend_rule(player, card, event);

	if( damage_dealt_by_me(player, card, event, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		int p;
		for(p=0; p<2; p++){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.allowed_controller = td.preferred_controller = player;
			td.allow_cancel = 0;
			while( times_damaged[p] && can_target(&td) ){
					new_pick_target(&td, "Select target permanent you control.", 0, GS_LITERAL_PROMPT);
					give_control_of_self(instance->targets[0].player, instance->targets[0].card);
					instance->number_of_targets = 0;
					times_damaged[p]--;
			}
		}
		for(p=0; p<2; p++){
			int amount = count_permanents_you_control_but_you_dont_own(p, TYPE_PERMANENT);
			lose_life(p, amount);
			new_multidiscard(p, amount, DISC_CAUSED, player);
		}
	}

	return 0;
}

/* CARD_ID_BOARDING_PARTY	22088 (== Bloodbraid Elf, except for the silly outdated misimplemented locked status)
Boarding Party	|5|R
Creature - Human Pirate 6/3
Haste
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
*/

int card_body_of_knowledge(int player, int card, event_t event){
/* CARD_ID_BODY_OF_KNOWLEDGE	22089 == 0x201285b
Body of Knowledge	|3|U|U
Creature - Avatar 100/100
~'s power and toughness are each equal to the number of cards in your hand.
You have no maximum hand size.
Whenever ~ is dealt damage, draw that many cards.
*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) ){
		set_base_pt(hand_count[player]);
	}

	if( damage_dealt_to_me_arbitrary(player, card, event, 0, player, card) ){
		draw_cards(player, get_card_instance(player, card)->targets[7].card);
		get_card_instance(player, card)->targets[7].card = 0;
	}

	return card_spellbook(player, card, event);
}

int card_breeches_brazen_plunderer(int player, int card, event_t event){
/* CARD_ID_BREECHES_BRAZEN_PLUNDERER	22090 == 0x2012860
Breeches, Brazen Plunderer	|3|R
Legendary Creature - Goblin Pirate 3/3
Menace
Whenever one or more Pirates you control deal damage to your opponents, exile the top card of each of those opponents' libraries. You may play those cards this turn,
	and you may spend mana as though it were mana of any color to cast those spells.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( subtype_deals_damage(player, card, event, player, SUBTYPE_PIRATE, DDBM_MUST_DAMAGE_PLAYER | DDBM_MUST_DAMAGE_OPPONENT) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		exile_top_x_card_you_may_play_them(player, card, 1, &this_test, 1-player, MPCFE_UNTIL_EOT |  MPCFE_FOR_CMC);
	}

	return 0;
}

int card_briarblade_adept(int player, int card, event_t event){
/* CARD_ID_BRIARBLADE_ADEPT	22091 == 0x2012865
Briarblade Adept	|4|B
Creature - Elf Assassin 3/4
Whenever ~ attacks, target creature an opponent controls gets -1/-1 until end of turn.
Encore |3|B (|3|B, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		card_instance_t *instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		if( can_target(&td) && new_pick_target(&td, "Select target creature controlled by an opponent.", 0, GS_LITERAL_PROMPT) ){
			pump_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, -1, -1);
		}
		instance->number_of_targets = 0;
	}

	return encore(player, card, event, CARD_ID_BRIARBLADE_ADEPT, MANACOST_XB(3, 1));
}

static void brinelin_ability(int player, int card){
	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_PERMANENT);
	td1.illegal_type = TYPE_LAND;

	if( can_target(&td1) ){
		if( new_pick_target(&td1, "Select target nonland permanent.", 0, GS_LITERAL_PROMPT) ){
			card_instance_t *instance= get_card_instance(player, card);
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
		}
	}
	DECL_INST();
	inst->number_of_targets = 0;
}
int card_brinelin_the_moon_kraken(int player, int card, event_t event){
/* CARD_ID_BRINELIN_THE_MOON_KRAKEN	22092 == 0x201286a
Brinelin, the Moon Kraken	|6|U|U
Legendary Creature - Kraken 6/8
When ~ enters the battlefield or whenever you cast a spell with mana value 6 or greater, you may return target nonland permanent to its owner's hand.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		brinelin_ability(player, card);
	}

	if( trigger_condition == TRIGGER_SPELL_CAST && trigger_cause_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);
		this_test.cmc = 5;
		this_test.cmc_flag = F5_CMC_GREATER_THAN_VALUE;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	if( event == EVENT_SP_ABILITY ){
		brinelin_ability(player, card);
	}

	return 0;
}

int card_captain_vargus_wrath(int player, int card, event_t event){
/* CARD_ID_CAPTAIN_VARGUS_WRATH	22093 == 0x201286f
Captain Vargus Wrath	|U|R
Legendary Creature - Orc Pirate 1/1
Whenever ~ attacks, Pirates you control get +1/+1 until end of turn for each time you've cast a commander from the command zone this game.
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int amount = count_how_many_times_a_commander_was_played(player);
		pump_subtype_until_eot(player, card, player, SUBTYPE_PIRATE, amount, amount, 0, 0);
	}

	return 0;
}

int card_coastline_marauders(int player, int card, event_t event){
/* CARD_ID_COASTLINE_MARAUDERS	22094 == 0x2012874
Coastline Marauders	|2|R
Creature - Human Pirate 0/3
Trample
Whenever ~ attacks, it gets +1/+0 until end of turn for each land defending player controls.
Encore |4|R|R (|4|R|R, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int amount = count_permanents_by_type(1-player, TYPE_LAND);
		pump_until_eot(player, card, player, card, amount, 0);
	}

	return encore(player, card, event, CARD_ID_COASTLINE_MARAUDERS, MANACOST_XR(4, 2));
}

int card_coercive_recruiter(int player, int card, event_t event){
/* CARD_ID_COERCIVE_RECRUITER	22095 == 0x2012879
Coercive Recruiter	|4|R
Creature - Orc Pirate 4/3
Whenever ~ or another Pirate enters the battlefield under your control, gain control of target creature until end of turn. Untap that creature. Until end of turn, it gains haste and becomes a Pirate in addition to its other types.
*/
	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);

		card_instance_t *instance= get_card_instance(player, card);

		if( can_target(&td1) ){
			if( new_pick_target(&td1, "TARGET_CREATURE", 0, 0) ){
				int legacy = add_a_subtype_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, SUBTYPE_PIRATE);
				add_status(player, legacy, STATUS_INVISIBLE_FX);
				effect_act_of_treason(player, card, instance->targets[0].player, instance->targets[0].card);
			}
		}
		instance->number_of_targets = 0;
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && trigger_cause_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.not_me = 1;
		this_test.subtype = SUBTYPE_PIRATE;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	return 0;
}

static int store_iid_and_tou(card_instance_t* inst, int16_t stored_iid, int16_t tou, int pos){
	int i;
	for(i=pos;i<10;i++){
		if( inst->targets[i].player == -1 ){
			inst->targets[i].player = stored_iid;
			inst->targets[i].card = tou;
			return i;
		}
	}
	return -1;
}
static int retrieve_stored_iids_and_tou(card_instance_t* inst, int16_t* iids, int16_t* tou, int pos){
	int i, count = 0;
	for(i=pos;i<10;i++){
		if( inst->targets[i].player != -1 ){
			iids[count] = inst->targets[i].player;
			tou[count] = inst->targets[i].card;
			count++;
		}
	}
	return count;
}
static void clear_stored_iids_and_tou(card_instance_t* inst, int pos){
	int i;
	for(i=pos;i<10;i++)
		inst->targets[i].player = inst->targets[i].card = -1;
}
static int colfenor_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_COLFENOR_THE_LAST_YEW ){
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
				if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_this_dying(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card) ){
					DECL_INST();
					if( inst->targets[11].player < 0 ){
						inst->targets[11].player = 0;
					}
					SET_BYTE0(inst->targets[11].player)++;
					int16_t tou = get_toughness(affected_card_controller, affected_card);
					if( tou ){
						int16_t iid = get_original_internal_card_id(affected_card_controller, affected_card);
						store_iid_and_tou(inst, iid, tou, 1);
					}
				}
			}
		}
	}

	int amt = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( amt ){
		if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
			DECL_INST();
			int16_t iids[10];
			int16_t tou[10];
			int allowed[10][3];
			int i, j;
			int retrieved = retrieve_stored_iids_and_tou(inst, iids, tou, 1);
			clear_stored_iids_and_tou(inst, 1);
			int csvids[10][3];
			for(i=0;i<retrieved;i++){
				unmeld(cards_data[iids[i]].id, &csvids[i][1], &csvids[i][2]);
				allowed[i][1] = count_graveyard_by_id(player, csvids[i][1])-1;
				if(csvids[i][2] != -1)
					allowed[i][2] = count_graveyard_by_id(player, csvids[i][2])-1;
				else
					allowed[i][2] = 0;
			}

			for(i=0; i<retrieved; i++){
				int iid = iids[i];
				int csvid = cards_data[iid].id;

				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				test.toughness = tou[i];
				test.toughness_flag = F5_TOUGHNESS_LESSER_THAN_VALUE;
				test.id_flag = DOESNT_MATCH;

				int amount = 1+card_counts[player][CCOUNTS_TEYSA_KARLOV];
				while(amount){
					if(csvids[i][2] != -1){
						int iid1 = get_internal_card_id_from_csv_id(csvids[i][1]), iid2 = get_internal_card_id_from_csv_id(csvids[i][2]);
						if( (!allowed[i][1] && get_base_toughness_iid(player, iid1) < tou[i] && is_id_in_grave(player, csvids[i][1])) && (!allowed[i][2] && get_base_toughness_iid(player, iid2) < tou[i] && is_id_in_grave(player, csvids[i][2])) ){
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s or %s)", tou[i], cards_ptr[csvids[i][1]]->name, cards_ptr[csvids[i][2]]->name);
							test.id = csvids[i][1];
							test.id2 = csvids[i][2];
						}
						else if( !allowed[i][1] && get_base_toughness_iid(player, iid1) < tou[i] && is_id_in_grave(player, csvids[i][1]) ){
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvids[i][1]]->name);
							test.id = csvids[i][1];
						}
						else if( !allowed[i][2] && get_base_toughness_iid(player, iid2) < tou[i] && is_id_in_grave(player, csvids[i][2]) ){
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvids[i][2]]->name);
							test.id = csvids[i][2];
						}
						else{
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d.", tou[i]);
						}
					}
					else{
						if( !allowed[i][1] && is_id_in_grave(player, csvid) && get_base_toughness_iid(player, iid) < tou[i] ){
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvid]->name);
							test.id = csvid;
						}
						else{
							scnprintf(test.message, 100, " Choose a creature card with toughness less than %d.", tou[i]);
							test.id = csvid;
						}
					}

					if(new_special_count_grave(player, &test)){
						int selected = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
						if(selected > -1 && get_id(player, selected) == csvid){
							for(j=i;j<retrieved;j++)
								if(iids[j] == iids[i])
									allowed[j][1]--;
						}
						else if(selected > -1 && get_id(player, selected) == csvids[i][1]){
							for(j=i;j<retrieved;j++)
								if(csvids[j][1] == csvids[i][1])
									allowed[j][1]--;
						}
						else if(selected > -1 && get_id(player, selected) == csvids[i][2]){
							for(j=i;j<retrieved;j++)
								if(csvids[j][2] == csvids[i][2])
									allowed[j][2]--;
						}
					}
					amount--;
				}
			}
			kill_card(player, card, KILL_EXILE);
		}
		else{
			DECL_INST();
			clear_stored_iids_and_tou(inst, 1);
		}
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_colfenor_the_last_yew(int player, int card, event_t event){
/* CARD_ID_COLFENOR_THE_LAST_YEW	22096 == 0x201287e
Colfenor, the Last Yew	|3|W|B|G
Legendary Creature - Treefolk Shaman 3/7
Vigilance, reach
Whenever ~ or another creature you control dies, return up to one other target creature card with lesser toughness from your graveyard to your hand.
*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == colfenor_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &colfenor_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) && is_this_dying(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card) ){
			DECL_INST();
			if( inst->targets[11].player < 0 ){
				inst->targets[11].player = 0;
			}
			SET_BYTE0(inst->targets[11].player)++;
			int16_t tou = get_toughness(affected_card_controller, affected_card);
			if( tou ){
				int16_t iid = get_original_internal_card_id(affected_card_controller, affected_card);
				store_iid_and_tou(inst, iid, tou, 0);
			}
		}
	}

	int amt = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( amt && get_card_instance(player, card)->kill_code <= 0 ){
		DECL_INST();
		int16_t iids[10];
		int16_t tou[10];
		int allowed[10][3];
		int i, j;
		int retrieved = retrieve_stored_iids_and_tou(inst, iids, tou, 0);
		clear_stored_iids_and_tou(inst, 0);
		int csvids[10][3];
		for(i=0;i<retrieved;i++){
			unmeld(cards_data[iids[i]].id, &csvids[i][1], &csvids[i][2]);
			allowed[i][1] = count_graveyard_by_id(player, csvids[i][1])-1;
			if(csvids[i][2] != -1)
				allowed[i][2] = count_graveyard_by_id(player, csvids[i][2])-1;
			else
				allowed[i][2] = 0;
		}

		for(i=0; i<retrieved; i++){
			int iid = iids[i];
			int csvid = cards_data[iid].id;

			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.toughness = tou[i];
			test.toughness_flag = F5_TOUGHNESS_LESSER_THAN_VALUE;
			test.id_flag = DOESNT_MATCH;

			int amount = 1+card_counts[player][CCOUNTS_TEYSA_KARLOV];
			while(amount){
				if(csvids[i][2] != -1){
					int iid1 = get_internal_card_id_from_csv_id(csvids[i][1]), iid2 = get_internal_card_id_from_csv_id(csvids[i][2]);
					if( (!allowed[i][1] && get_base_toughness_iid(player, iid1) < tou[i] && is_id_in_grave(player, csvids[i][1])) && (!allowed[i][2] && get_base_toughness_iid(player, iid2) < tou[i] && is_id_in_grave(player, csvids[i][2])) ){
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s or %s)", tou[i], cards_ptr[csvids[i][1]]->name, cards_ptr[csvids[i][2]]->name);
						test.id = csvids[i][1];
						test.id2 = csvids[i][2];
					}
					else if( !allowed[i][1] && get_base_toughness_iid(player, iid1) < tou[i] && is_id_in_grave(player, csvids[i][1]) ){
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvids[i][1]]->name);
						test.id = csvids[i][1];
					}
					else if( !allowed[i][2] && get_base_toughness_iid(player, iid2) < tou[i] && is_id_in_grave(player, csvids[i][2]) ){
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvids[i][2]]->name);
						test.id = csvids[i][2];
					}
					else{
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d.", tou[i]);
					}
				}
				else{
					if( !allowed[i][1] && is_id_in_grave(player, csvid) && get_base_toughness_iid(player, iid) < tou[i] ){
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d. (not %s)", tou[i], cards_ptr[csvid]->name);
						test.id = csvid;
					}
					else{
						scnprintf(test.message, 100, " Choose a creature card with toughness less than %d.", tou[i]);
						test.id = csvid;
					}
				}

				if(new_special_count_grave(player, &test)){
					int selected = new_global_tutor(player, player, TUTOR_FROM_GRAVE, TUTOR_HAND, 0, AI_MAX_VALUE, &test);
					if(selected > -1 && get_id(player, selected) == csvid){
						for(j=i;j<retrieved;j++)
							if(iids[j] == iids[i])
								allowed[j][1]--;
					}
					else if(selected > -1 && get_id(player, selected) == csvids[i][1]){
						for(j=i;j<retrieved;j++)
							if(csvids[j][1] == csvids[i][1])
								allowed[j][1]--;
					}
					else if(selected > -1 && get_id(player, selected) == csvids[i][2]){
						for(j=i;j<retrieved;j++)
							if(csvids[j][2] == csvids[i][2])
								allowed[j][2]--;
					}
				}
				amount--;
			}
		}
	}

	return 0;
}

static const char* is_commander(int who_chooses, int player, int card, int targeting_player, int targeting_card){

	if( check_special_flags2(player, card, SF2_COMMANDER) )
		return NULL;

	return "must be a Commander.";
}
static int get_color_identity_of_commander(int player, int which_commander ){
	int clr = 0, i;
	for(i=1;i<=2;i++){
		if( which_commander & i ){
			int c1 = get_commander_id(player, i);
			if(c1 != -1 ){
				clr |= cards_data[c1].color;
				clr |= get_color_from_remainder_text(cards_data[c1].id);
				if( cards_data[c1].id == CARD_ID_THE_PRISMATIC_PIPER ){
					int edh_card = locate_edh_card(player);
					if( edh_card > -1){
						card_instance_t* edh_inst = get_card_instance(player, edh_card);
						if( edh_inst->targets[6].card > -1)
							clr |= edh_inst->targets[6].card;
					}
				}
			}
		}
	}
	return clr;
}
int card_commanders_plate(int player, int card, event_t event){
/* CARD_ID_COMMANDERS_PLATE	22097 == 0x2012883
Commander's Plate	|1
Artifact - Equipment
Equipped creature gets +3/+3 and has protection from each color that's not in your commander's color identity.
Equip commander |3
Equip |5
*/
	if( event == EVENT_RESOLVE_SPELL ){
		int prot = 0;
		int global_colors = get_color_identity_of_commander(player, 3);
		int i;
		for(i=0; i<5; i++){
			if( !(global_colors & (1<<i)) )
				prot |= 1<<(10+i);
		}
		set_inst_info(get_card_instance(player, card), CARD_ID_COMMANDERS_PLATE, prot, 0);
	}


	if( event == EVENT_ABILITIES || event == EVENT_POWER || event == EVENT_TOUGHNESS ){
		card_instance_t *instance = get_card_instance(player, card);
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;

		if( affect_me(p, c) && is_equipping(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
			if(event == EVENT_POWER || event == EVENT_TOUGHNESS)
				event_result += 3;
			else{
				int prot = inst_info(instance, CARD_ID_COMMANDERS_PLATE).data;
				event_result |= prot;
			}
		}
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
	td1.special = TARGET_SPECIAL_EXTRA_FUNCTION;
  td1.extra = target_predicate_extra(is_commander);
  td1.allowed_controller = player;
	td1.preferred_controller = player;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(5), 0, &td, NULL) ){
			return 1;
		}
		return generic_activated_ability(player, card, event, GAA_EQUIPMENT, MANACOST_X(3), 0, &td1, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		int ab1 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(5), 0, &td, NULL) && can_sorcery_be_played(player, event);
		int ab2 = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET, MANACOST_X(3), 0, &td1, NULL) && can_sorcery_be_played(player, event);

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
							"Normal equip", 	ab1, 1,
							"Commander equip", 	ab2, 5);
		if( ! choice ){
			cancel = 1;
			return 0;
		}

		if( choice == 1 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(5), 0, &td, "Select target creature you control.");
		}

		if( choice == 2 ){
			return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(3), 0, &td1, "Select target commander creature you control.");
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		DECL_INST();
		if( (inst->info_slot == 1 && validate_target(player, card, &td, 0)) || (inst->info_slot == 2 && validate_target(player, card, &td1, 0)) ){
			equip_target_creature(inst->parent_controller, inst->parent_card, inst->targets[0].player, inst->targets[0].card);
		}
	}

	return generic_activated_ability(player, card, event, GAA_EQUIPMENT | GAA_LITERAL_PROMPT, MANACOST_X(5), 0, &td, "Select target creature you control.");
}

int card_court_of_ambition(int player, int card, event_t event){
/* CARD_ID_COURT_OF_AMBITION	22098 == 0x2012888
Court of Ambition	|2|B|B
Enchantment
When ~ enters the battlefield, you become the monarch.
At the beginning of your upkeep, each opponent loses 3 life unless they discard a card. If you're the monarch, instead each opponent loses 6 life unless they discard two cards.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int life_loss = 3;
		int cards_to_discard = 1;
		if( who_is_the_monarch() == player ){
			life_loss = 6;
			cards_to_discard = 2;
		}
		int choice = 0;
		if( hand_count[1-player] >= cards_to_discard ){
			char buffer[100];
			scnprintf(buffer, 100, " Lose %d life\n Discard %d cards", life_loss, cards_to_discard);
			int ai_choice = 0;
			if( life[1-player] <= 6 ){
				ai_choice = 1;
			}
			choice = do_dialog(1-player, player, card, -1, -1, buffer, ai_choice);
		}
		if( choice == 0 ){
			lose_life(1-player, life_loss);
		}
		else{
			new_multidiscard(1-player, cards_to_discard, DISC_CAUSED, player);
		}
	}

	return global_enchantment(player, card, event);
}

int card_court_of_bounty(int player, int card, event_t event){
/* CARD_ID_COURT_OF_BOUNTY	22099 == 0x201288d
Court of Bounty	|2|G|G
Enchantment
When ~ enters the battlefield, you become the monarch.
At the beginning of your upkeep, you may put a land card from your hand onto the battlefield. If you're the monarch, instead you may put a creature or land card from your hand onto the battlefield.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a Land card.");
		int ai_mode = AI_MAX_VALUE;
		if( who_is_the_monarch() == player ){
			new_default_test_definition(&test, TYPE_LAND | TYPE_CREATURE, "Select a Creature or Land card.");
			ai_mode = AI_MAX_CMC;
		}
		test.zone = TARGET_ZONE_HAND;
		if(check_battlefield_for_special_card(player, card, player, CBFSC_GET_COUNT, &test)){
			test.zone = TARGET_ZONE_IN_PLAY;
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, ai_mode, &test);
		}
	}
	return global_enchantment(player, card, event);
}

int card_court_of_cunning(int player, int card, event_t event){
/* CARD_ID_COURT_OF_CUNNING	22100 == 0x2012892
Court of Cunning	|1|U|U
Enchantment
When ~ enters the battlefield, you become the monarch.
At the beginning of your upkeep, any number of target players each mill two cards. If you're the monarch, each of those players mills ten cards instead.
	(To mill a card, a player puts the top card of their library into their graveyard.)
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int amount = 2;
		if( who_is_the_monarch() == player ){
			amount = 10;
		}
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ANY);
		td.zone = TARGET_ZONE_PLAYERS;

		char str1[100];
		char str2[100];
		char str3[100];
		snprintf(str1, 100, "Opponent mills %d cards", amount);
		snprintf(str2, 100, "You mill %d cards", amount);
		snprintf(str3, 100, "Both players mill %d cards", amount);
		int options = 0;
		int choice = 0;
		if( would_validate_arbitrary_target(&td, 1-player, -1) ){
			options |= 1;
		}
		if( would_validate_arbitrary_target(&td, player, -1) ){
			options |= 2;
		}
		if( options == 3 ){
			options |= 4;
		}
		choice = DIALOG(player, card, EVENT_RESOLVE_ACTIVATION, DLG_RANDOM, DLG_NO_STORAGE,
							str1, options & 1, 50,
							str2, options & 2, -50,
							str3, options & 4, -50,
							"Do Nothing", 1, -50);
		if( choice & 1 ){
			mill(1-player, amount);
		}
		if( choice & 2 ){
			mill(player, amount);
		}
	}
	return global_enchantment(player, card, event);
}

int card_court_of_grace(int player, int card, event_t event){
/* CARD_ID_COURT_OF_GRACE	22101 == 0x2012897
Court of Grace	|2|W|W
Enchantment
When ~ enters the battlefield, you become the monarch.
At the beginning of your upkeep, create a 1/1 |Swhite Spirit creature token with flying. If you're the monarch, create a 4/4 |Swhite Angel creature token with flying instead.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		if( who_is_the_monarch() == player ){
			default_token_definition(player, card, CARD_ID_ANGEL, &token);
			token.pow = token.tou = 4;
		}
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

int card_court_of_ire(int player, int card, event_t event){
/* CARD_ID_COURT_OF_IRE	22102 == 0x201289c
Court of Ire	|3|R|R
Enchantment
When ~ enters the battlefield, you become the monarch.
At the beginning of your upkeep, ~ deals 2 damage to any target. If you're the monarch, it deals 7 damage instead.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		int dmg = 2;
		if( who_is_the_monarch() == player ){
			dmg = 7;
		}
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);
		td1.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

		card_instance_t *instance= get_card_instance(player, card);

		if( can_target(&td1) ){
			char msg[100];
			snprintf(msg, 100, "Select a target (%d damage).", dmg);
			if( new_pick_target(&td1, msg, 0, GS_LITERAL_PROMPT) ){
				damage_creature(instance->targets[0].player, instance->targets[0].card, dmg, player, card);
			}
		}
		instance->number_of_targets = 0;
	}

	return global_enchantment(player, card, event);
}

/* CARD_ID_CRIMSON_FLEET_COMMODORE	22103 == 0x200f061 card_palace_sentinels
Crimson Fleet Commodore	|3|R
Creature - Ogre Pirate 5/2
Trample
When ~ enters the battlefield, you become the monarch.
*/

/* CARD_ID_DARGO_THE_SHIPWRECKER	22104
Dargo, the Shipwrecker	|6|R
Legendary Creature - Giant Pirate 7/5
As an additional cost to cast this spell, you may sacrifice any number of artifacts and/or creatures.
	This spell costs |2 less to cast for each permanent sacrificed this way and |2 less to cast for each other artifact or creature you've sacrificed this turn.
Trample
Partner (You can have two commanders if both have partner.)
*/

int card_dawnglade_regent(int player, int card, event_t event){
/* CARD_ID_DAWNGLADE_REGENT	22105 == 0x20128a1
Dawnglade Regent	|5|G|G
Creature - Elk 8/8
When ~ enters the battlefield, you become the monarch.
As long as you're the monarch, permanents you control have hexproof.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	if( event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) )
		if( ! is_humiliated(player, card, AL_STATIC) && who_is_the_monarch() == player )
			hexproof(affected_card_controller, affected_card, event);

	return 0;
}

int card_demonic_lore(int player, int card, event_t event){
/* CARD_ID_DEMONIC_LORE	22106 == 0x20128a6
Demonic Lore	|2|B
Enchantment
When ~ enters the battlefield, draw three cards.
At the beginning of your end step, you lose 2 life for each card in your hand.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		draw_cards(player, 3);
	}

	if( current_turn == player && eot_trigger(player, card, event) )
		lose_life(player, 2*hand_count[player]);

	return global_enchantment(player, card, event);
}

/* CARD_ID_ELIGETH_CROSSROADS_AUGUR	22107 == 0x200ad13 CARD_ID_BARKTOOTH_WARBEARD + code inside "scry" in "totors.c"
Eligeth, Crossroads Augur	|4|U|U
Legendary Creature - Sphinx 5/6
Flying
If you would scry a number of cards, draw that many cards instead.
Partner (You can have two commanders if both have partner.)
*/

/* CARD_ID_ELVISH_DOOMSAYER	22108 => 0x2011979 CARD_ID_NOXIOUS_TOAD
Elvish Doomsayer	|1|B
Creature - Elf Shaman 1/1
When ~ dies, each opponent discards a card.
*/

int card_elvish_dreadlord(int player, int card, event_t event){
/* CARD_ID_ELVISH_DREADLORD	22109 == 0x20128ab
Elvish Dreadlord	|3|B|B
Creature - Zombie Elf 3/3
Deathtouch
When ~ dies, non-Elf creatures get -3/-3 until end of turn.
Encore |5|B|B (|5|B|B, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.subtype = SUBTYPE_ELF;
		this_test.subtype_flag = DOESNT_MATCH;
		pump_creatures_until_eot(player, card, ANYBODY, 0, -3, -3 ,0, 0, &this_test);
	}

	return encore(player, card, event, CARD_ID_ELVISH_DREADLORD, MANACOST_XB(5, 2));
}

int card_emberwilde_captain(int player, int card, event_t event){
/* CARD_ID_EMBERWILDE_CAPTAIN	22110 == 0x20128b0
Emberwilde Captain	|3|R
Creature - Djinn Pirate 4/2
When ~ enters the battlefield, you become the monarch.
Whenever an opponent attacks you while you're the monarch, ~ deals damage to that player equal to the number of cards in their hand.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1-player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY && who_is_the_monarch() == player ) {
		damage_player(1-player, hand_count[1-player], player, card);
	}

	return 0;
}

/* CARD_ID_ESIOR_WARDWING_FAMILIAR	22111
Esior, Wardwing Familiar	|1|U
Legendary Creature - Bird 1/3
Flying
Spells your opponents cast that target one or more commanders you control cost |3 more to cast.
Partner (You can have two commanders if both have partner.)
*/

/* CARD_ID_EXPLOSION_OF_RICHES	22112
Explosion of Riches	|5|R
Sorcery
Draw a card, then each other player may draw a card. Whenever a card is drawn this way, ~ deals 5 damage to target opponent chosen at random from among your opponents.
*/

int card_exquisite_huntmaster(int player, int card, event_t event){
/* CARD_ID_EXQUISITE_HUNTMASTER	22113 == 0x20128b5
Exquisite Huntmaster	|3|B
Creature - Elf Warrior 4/2
When ~ dies, create a 1/1 |Sgreen Elf Warrior creature token.
Encore |4|B (|4|B, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ELF_WARRIOR, &token);
		generate_token(&token);
	}

	return encore(player, card, event, CARD_ID_EXQUISITE_HUNTMASTER, MANACOST_XB(4, 1));
}

int card_eyeblight_cullers(int player, int card, event_t event){
/* CARD_ID_EYEBLIGHT_CULLERS	22114 == 0x20128ba
Eyeblight Cullers	|4|B
Creature - Elf Warrior 3/3
When ~ dies, create three 1/1 |Sgreen Elf Warrior creature tokens, then mill three cards. (Put the top three cards of your library into your graveyard.)
*/

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ELF_WARRIOR, &token);
		token.qty = 3;
		generate_token(&token);

		mill(player, 3);
	}

	return 0;
}

int card_fall_from_favor(int player, int card, event_t event){
/* CARD_ID_FALL_FROM_FAVOR	22115 == 0x20128bf
Fall from Favor	|2|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, tap enchanted creature and you become the monarch.
Enchanted creature doesn't untap during its controller's untap step unless that player is the monarch.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( p > -1 && c > -1 )
			tap_card(p, c);
	}

	if( event == EVENT_UNTAP && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		card_instance_t *instance = get_card_instance( player, card );
		int p = instance->damage_target_player;
		int c = instance->damage_target_card;
		if( p > -1 && c > -1 )
			if( current_turn == p && current_phase == PHASE_UNTAP && affect_me(p, c) && who_is_the_monarch() != p )
				does_not_untap(p, c, event);
	}

	return disabling_aura(player, card, event);
}

int card_falthis_shadowcat_familiar(int player, int card, event_t event){
/* CARD_ID_FALTHIS_SHADOWCAT_FAMILIAR	22116 == 0x20128c4
Falthis, Shadowcat Familiar	|2|B
Legendary Creature - Nightmare Cat 2/2
Commanders you control have menace and deathtouch.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) && check_special_flags2(affected_card_controller, affected_card, SF2_COMMANDER) && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
			deathtouch(affected_card_controller, affected_card, event);
			menace(affected_card_controller, affected_card, event);
	}

	return 0;
}

int card_fathom_fleet_swordjack(int player, int card, event_t event){
/* CARD_ID_FATHOM_FLEET_SWORDJACK	22117 == 0x20128c9
Fathom Fleet Swordjack	|3|R
Creature - Orc Pirate 4/3
Whenever ~ attacks, it deals damage to the player or planeswalker it's attacking equal to the number of artifacts you control.
Encore |5|R (|5|R, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int pw = planeswalker_its_attacking(player, card);
		if( pw > -1 )
			damage_creature(1-player, pw, count_subtype(player, TYPE_ARTIFACT, -1), player, card);
		else
			damage_player(1-player, count_subtype(player, TYPE_ARTIFACT, -1), player, card);
	}


	return encore(player, card, event, CARD_ID_FATHOM_FLEET_SWORDJACK, MANACOST_XR(5, 1));
}

int card_feast_of_succession(int player, int card, event_t event){
/* CARD_ID_FEAST_OF_SUCCESSION	22118 == 0x20128ce
Feast of Succession	|4|B|B
Sorcery
All creatures get -4/-4 until end of turn. You become the monarch.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		pump_creatures_until_eot(player, card, ANYBODY, 0, -4, -4, 0, 0, NULL);
		you_become_the_monarch(player);
		kill_card(player, card, KILL_BURY);
	}


	return basic_spell(player, card, event);
}

int card_fin_clade_fugitives(int player, int card, event_t event){
/* CARD_ID_FIN_CLADE_FUGITIVES	22119 == 0x20128d3
Fin-Clade Fugitives	|5|G
Creature - Elf Salamander Rogue 7/4
~ can't be blocked by creatures with power 2 or less.
Encore |4|G (|4|G, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( event == EVENT_BLOCK_LEGALITY && ! is_humiliated(player, card, AL_STATIC) ){
		if( player == attacking_card_controller && card == attacking_card ){
			if( get_power(affected_card_controller, affected_card) <= 2 ){
				event_result |= 1;
			}
		}
	}

	return encore(player, card, event, CARD_ID_FIN_CLADE_FUGITIVES, MANACOST_XG(4, 1));
}

int card_flamekin_herald(int player, int card, event_t event){
/* CARD_ID_FLAMEKIN_HERALD	22120 == 0x20128d8
Flamekin Herald	|2|R
Creature - Elemental Wizard 3/2
Commander spells you cast have cascade. (Whenever you cast a commander, exile cards from the top of your library until you exile a nonland card with lesser mana value. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
*/
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( check_special_flags2(trigger_cause_controller, trigger_cause, SF2_COMMANDER) ){
			if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, NULL) ){
				do_cascade(player, card, get_cmc(trigger_cause_controller, trigger_cause));
			}
		}
	}

	return 0;
}

int card_forceful_denial(int player, int card, event_t event){
/* CARD_ID_FORCEFUL_DENIAL	22121 == 0x20128dd
Forceful Denial	|3|U|U
Instant
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
Counter target spell.
*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		counterspell(player, card, event, NULL, 0);
		if( spell_fizzled != 1 ){
			cascade(player, card, event);
			counterspell(player, card, event, NULL, 0);	// Has to reload targets once cascade is done, for some reason. Backup and restore won't work and I can't figure out why
		}
		return 0;
	}
	return counterspell(player, card, event, NULL, 0);
}

/* CARD_ID_FRENZIED_SADDLEBRUTE	22122
Frenzied Saddlebrute	|4|R
Creature - Orc Warrior 5/4
Haste
All creatures can attack your opponents and planeswalkers your opponents control as though those creatures had haste.
*/

int card_ghen_arcanum_weaver(int player, int card, event_t event){
/* CARD_ID_GHEN_ARCANUM_WEAVER	22123 == 0x20128e2
Ghen, Arcanum Weaver	|R|W|B
Legendary Creature - Human Wizard 2/3
|R|W|B, |T, Sacrifice an enchantment: Return target enchantment card from your graveyard to the battlefield.
*/
	check_legend_rule(player, card, event);

	if(!IS_GAA_EVENT(event))
		return 0;

	test_definition_t test_sac;
	new_default_test_definition(&test_sac, TYPE_ENCHANTMENT, "Select an enchantment to sacrifice.");

	test_definition_t test_return;
	new_default_test_definition(&test_return, TYPE_ENCHANTMENT, "Select an enchantment card.");
	test_return.ai_selection_mode = AI_MAX_VALUE;

	if( event == EVENT_CAN_ACTIVATE ){
		int good = 0;
		if( new_can_sacrifice_as_cost(player, card, &test_sac) ){
			good = 1;
		}
		return good ? generic_activated_ability_with_target_in_grave(player, card, event, GAA_UNTAPPED, MANACOST_RWB(1,1,1), 0, NULL, NULL, 0, &test_return, GS_GRAVE_RECYCLER) : 0;
	}
	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_RWB(1,1,1), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_AS_COST | SAC_RETURN_CHOICE, &test_sac);
			if( ! sac ){
				spell_fizzled = 1;
				remove_untargettable_from_all();
				return 0;
			}
			if( spell_fizzled != 1 ){
				if( ! select_target_from_grave_source(player, card, player, 0, AI_MAX_VALUE, &test_return, 0) ){
					spell_fizzled = 1;
					remove_untargettable_from_all();
					return 0;
				}
				if( spell_fizzled != 1 ){
					kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
				}
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, player, 0);
		if( selected != -1 ){
			reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
		}
	}

	return 0;
}

/* CARD_ID_GHOST_OF_RAMIREZ_DEPIETRO	22124
Ghost of Ramirez DePietro	|2|U
Legendary Creature - Spirit Pirate 2/3
~ can't be blocked by creatures with toughness 3 or greater.
Whenever ~ deals combat damage to a player, choose up to one target card in a graveyard that was discarded or put there from a library this turn. Put that card into its owner's hand.
Partner (You can have two commanders if both have partner.)
*/

/* CARD_ID_GILANRA_CALLER_OF_WIREWOOD	22125
Gilanra, Caller of Wirewood	|2|G
Legendary Creature - Elf Druid 1/2
|T: Add |G. When you spend this mana to cast a spell with mana value 6 or greater, draw a card.
Partner (You can have two commanders if both have partner.)
*/

int card_glacian_powerstone_engineer(int player, int card, event_t event){
/* CARD_ID_GLACIAN_POWERSTONE_ENGINEER	22126 == 0x20128e7
Glacian, Powerstone Engineer	|5|U
Legendary Creature - Human Artificer 3/6
|T, Tap X untapped artifacts you control: Look at the top X cards of your library. Put one of those cards into your hand and the rest into your graveyard.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_ARTIFACT);
		td1.allowed_controller = td1.preferred_controller = player;
		td1.illegal_state = STATE_TAPPED;
		td1.illegal_abilities = 0;

		card_instance_t *instance= get_card_instance(player, card);
		int selected[50];
		int sc = 0;
		while( can_target(&td1) ){
				if( new_pick_target(&td1, "Select an artifact to tap.", 0, GS_LITERAL_PROMPT) ){
					selected[sc] = instance->targets[0].card;
					sc++;
					state_untargettable(player, instance->targets[0].card, 1);
					instance->number_of_targets = 0;
					if( current_turn != player )
						ai_modifier += 15;
				}
				else
					break;
		}
		instance->info_slot = sc;

		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);

		int i;
		for(i=0; i<sc; i++){
			state_untargettable(player, selected[i], 1);
			if( spell_fizzled != 1 )
				tap_card(player, selected[i]);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int amount = get_card_instance(player, card)->info_slot;
		reveal_top_cards_of_library_and_choose_type(player, card, player, amount, 1, TUTOR_HAND, 0, TUTOR_GRAVE, 0, TYPE_ANY);
	}

	return 0;
}

int card_gnostro_voice_of_the_crags(int player, int card, event_t event){
/* CARD_ID_GNOSTRO_VOICE_OF_THE_CRAGS	22127 == 0x20128ec
Gnostro, Voice of the Crags	|1|U|R|W
Legendary Creature - Chimera 3/3
|T: Choose one. X is the number of spells you've cast this turn.
* Scry X.
* ~ deals X damage to target creature.
* You gain X life.
*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		get_card_instance(player, card)->mode = get_card_instance(player, card)->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
						"Scry", 1, 10,
						"Damage creature", can_target(&td1), 30,
						"Gain life", 1, life[player] < 6 ? 50 : 20);

		if( choice == 2 )
			pick_target(&td1, "TARGET_CREATURE");
		if( spell_fizzled != 1 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
			if( spell_fizzled != 1 )
				get_card_instance(player, card)->mode = choice;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int choice = get_card_instance(player, card)->mode;
		int amount = get_storm_count();
		if( choice == 1 )
			scry(player, amount);
		if( choice == 2 && valid_target(&td1) )
			damage_target0(player, card, amount);
		if( choice == 3 )
			gain_life(player, amount);
	}

	return 0;
}

int card_gor_muldrak_amphinologist(int player, int card, event_t event){
/* CARD_ID_GOR_MULDRAK_AMPHINOLOGIST	22128 == 0x20128f1
Gor Muldrak, Amphinologist	|1|G|U
Legendary Creature - Human Scout 3/2
You and permanents you control have protection from Salamanders.
At the beginning of your end step, each player who controls the fewest creatures creates a 4/3 |Sblue Salamander Warrior creature token.
*/
	check_legend_rule(player, card, event);

// You and permanents you control have protection from Salamanders
	if(event == EVENT_STATIC_EFFECTS || event == EVENT_PROT_MISC || event == EVENT_ABILITIES || event == EVENT_PROT_MISC){
		if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
			if( event == EVENT_STATIC_EFFECTS )
				player_bits[player] |= PB_PROTECTION;

			if( event == EVENT_PROT_MISC && affected_card == -1 ){
				if( BYTE3(event_result) == IPF_QUERY )
					event_result |= 1;
				if( has_subtype(attacking_card_controller, attacking_card, SUBTYPE_SALAMANDER) )
					event_result |= 1;
			}

			if( event == EVENT_ABILITIES && affected_card_controller == player )
				special_abilities2(affected_card_controller, affected_card, event, SP_KEYWORD2_GRANTED_PROT_MISC);

			if( event == EVENT_PROT_MISC && affected_card_controller == player )
				protection_from_subtype(affected_card_controller, affected_card, event, SUBTYPE_SALAMANDER);
		}
	}
// end

	if( eot_trigger(player, card, event) && current_turn == player ){
		int counts[2] = {count_permanents_by_type(0, TYPE_CREATURE), count_permanents_by_type(1, TYPE_CREATURE)};

		APNAP(p, {
					if(!(counts[p] > counts[1-p])){
						token_generation_t token;
						default_token_definition(player, card, CARD_ID_SALAMANDER_WARRIOR, &token);
						token.t_player = p;
						generate_token(&token);
					}
		};);
	}

	return 0;
}

int card_guildless_commons(int player, int card, event_t event){
/* CARD_ID_GUILDLESS_COMMONS	22129 == 0x20128f6
Guildless Commons	""
Land
~ enters the battlefield tapped.
When ~ enters the battlefield, return a land you control to its owner's hand.
|T: Add |C|C.
*/
	return karoo( player, card, event, COLOR_COLORLESS, COLOR_COLORLESS, CARD_ID_WASTES );
}

int card_halana_kessig_ranger(int player, int card, event_t event){
/* CARD_ID_HALANA_KESSIG_RANGER	22130 == 0x20128fb
Halana, Kessig Ranger	|3|G
Legendary Creature - Human Archer Ranger 3/4
Reach
Whenever another creature enters the battlefield under your control, you may pay |2. When you do, that creature deals damage equal to its power to target creature.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), TYPE_NONE, &test, player, card);
	}

		if( event == EVENT_ETB_ABILITY ){
			/*  This isn't quite correct:
			*  Halana, Kessig Ranger's triggered ability goes on the stack without a target. While that ability is resolving, you may pay {2}. If you do,
			*  a second ability triggers and you pick a target that will be dealt damage. This is different from abilities that say "If you do . . ." in that 
			*  players may cast spells and activate abilities after mana is paid but before damage is dealt. */
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_CREATURE);

			if( can_target(&td) && has_mana(player, COLOR_COLORLESS, 2) ){
				charge_mana(player, COLOR_COLORLESS, 2);
				if( spell_fizzled != 1 ){
					if( new_pick_target(&td, "TARGET_CREATURE", 0, 1) ){
						DECL_INST();
						damage_creature(inst->targets[0].player, inst->targets[0].card, get_power(trigger_cause_controller, trigger_cause), trigger_cause_controller, trigger_cause);
						inst->number_of_targets = 0;
					}
				}
			}
	}
	return 0;
}

int count_creatures_with_p1_p1_counter(int player){
	int amount = 0;
	int p;
	for(p=0; p<2; p++){
		if( p == player || p == ANYBODY ){
			int c;
			for(c=0; c<active_cards_count[player]; c++){
				if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && count_1_1_counters(p, c) )
					amount++;
			}
		}
	}
	return amount;
}
int card_hamza_guardian_of_arashin(int player, int card, event_t event){
/* CARD_ID_HAMZA_GUARDIAN_OF_ARASHIN	22131 == 0x2012900
Hamza, Guardian of Arashin	|4|G|W
Legendary Creature - Elephant Warrior 5/5
This spell costs |1 less to cast for each creature you control with a +1/+1 counter on it.
Creature spells you cast cost |1 less to cast for each creature you control with a +1/+1 counter on it.
*/
// Needs proper adjustments in the EDH card

	check_legend_rule(player, card, event);

	if( event == EVENT_MODIFY_COST && affect_me(player, card) ){
		COST_COLORLESS -= count_creatures_with_p1_p1_counter(player);
	}
	if( event == EVENT_MODIFY_COST_GLOBAL && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
			COST_COLORLESS -= count_creatures_with_p1_p1_counter(player);
	}
	return 0;
}

static int put_into_play_a_card_from_deck_tapped_and_attacking(int player, int t_player, int deck_position){
	 int *deck = deck_ptr[t_player];
	 if( is_what(-1, deck[deck_position], TYPE_CREATURE) && grafdiggers_cages(player, TYPE_CREATURE, TUTOR_FROM_DECK) ){
		return -1;
	 }

	 int card_added = add_card_to_hand(player, deck[deck_position]);
	 remove_card_from_deck(t_player, deck_position);
	 if( player != t_player ){
		 card_instance_t *instance = get_card_instance(player, card_added);
		 instance->state ^= STATE_OWNED_BY_OPPONENT;
	 }
	 add_state(player, card_added, STATE_TAPPED | STATE_ATTACKING);
	 set_special_flags(player, card_added, SF_NOT_CAST | SF_PLAYED_FROM_DECK);
	 put_into_play(player, card_added);

	 return card_added;
}
int card_hans_eriksson(int player, int card, event_t event){
/* CARD_ID_HANS_ERIKSSON	22132 == 0x2012905
Hans Eriksson	|2|R|G
Legendary Creature - Human Scout 1/4
Whenever ~ attacks, reveal the top card of your library. If it's a creature card, put it onto the battlefield tapped and attacking defending player or a planeswalker they control.
	Otherwise, put that card into your hand. When you put a creature card onto the battlefield this way, it fights ~.
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		reveal_top_cards_of_library(player, 1);
		if( is_what(-1, deck_ptr[player][0], TYPE_CREATURE) ){
			int result = put_into_play_a_card_from_deck_tapped_and_attacking(player, player, 0);
			if( result ){
				fight(player, result, player, card);
			}
		}
		else{
			add_card_to_hand(player, deck_ptr[player][0]);
			obliterate_top_card_of_deck(player);
		}
	}


	return 0;
}

static int hellkite_courser_effect(int player, int card, event_t event){

	if( event == EVENT_ABILITIES ){
		card_instance_t* instance = get_card_instance(player, card);
		if(instance->damage_target_player > -1){
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			if( affect_me(p, c) )
				haste(p, c, event);
		}
	}
	if( eot_trigger(player, card, event) ){
		card_instance_t* instance = get_card_instance(player, card);
		if(instance->damage_target_player > -1){
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;

			put_commander_in_the_command_zone_from_play(p, c);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_hellkite_courser(int player, int card, event_t event){
/* CARD_ID_HELLKITE_COURSER	22133 == 0x201290a
Hellkite Courser	|4|R|R
Creature - Dragon 6/5
Flying
When ~ enters the battlefield, you may put a commander you own from the command zone onto the battlefield. It gains haste.
	Return it to the command zone at the beginning of the next end step.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		int result = put_commander_from_command_zone_to(player, TUTOR_PLAY);
		if( result > -1 )
			create_targetted_legacy_effect(player, card, &hellkite_courser_effect, player, result);
	}

	return 0;
}

int card_horizon_stone(int player, int card, event_t event){
/* CARD_ID_HORIZON_STONE	22134 == 0x201290f
Horizon Stone	|5
Artifact
If you would lose unspent mana, that mana becomes colorless instead.
*/
	// Assumes for now that this only applies to end-of-phase mana draining, not Drain Power/Mana Short/Power Sink/Pygmy Hippo/Worldpurge.
	if (event == EVENT_MANA_POOL_DRAINING && !is_humiliated(player, card, AL_STATIC)){
		int clr;
		for (clr = COLOR_BLACK; clr <= COLOR_WHITE; ++clr){
			mana_doesnt_drain_from_pool[player][clr] |= MANADRAIN_BECOMES_COLORLESS;
		}
		mana_doesnt_drain_from_pool[player][COLOR_COLORLESS] |= MANADRAIN_DOESNT_DRAIN;	// already colorless
		mana_doesnt_drain_from_pool[player][COLOR_ARTIFACT] |= MANADRAIN_DOESNT_DRAIN;	// already colorless, and doesn't lose only-for-artifact restriction
	}

	// Force the AI to tap for mana during end phase.
	if (eot_trigger(player, card, event) &&
		IS_AI(player) &&
		!is_humiliated(player, card, AL_TRIG) &&
		// Bletcherous.
		(current_turn != player || check_battlefield_for_id(player, CARD_ID_SEEDBORN_MUSE) || check_battlefield_for_id(player, CARD_ID_PROPHET_OF_KRUPHIX))
	   ){
		/* Set this now and after each call of force_activation_for_mana(), despite that setting it too, so paying_mana() is true during EVENT_CAN_ACTIVATE.
		 * Note force_activation_for_mana() clears afer sending EVENT_ACTIVATE and EVENT_RESOLVE_ACTIVATION. */
		needed_mana_colors = COLOR_TEST_ANY | COLOR_TEST_ARTIFACT;

		card_instance_t* inst;
		int c;
		// Probably shouldn't force for things like Ashnod's Altar or Black Lotus or such, but what the heck.
		for (c = 0; c < active_cards_count[player]; ++c){
			if ((inst = in_play(player, c)) && (cards_data[inst->internal_card_id].extra_ability & EA_MANA_SOURCE) &&
				call_card_function_i(inst, player, c, EVENT_CAN_ACTIVATE)
			   ){
				force_activation_for_mana(player, c, COLOR_TEST_ANY | COLOR_TEST_ARTIFACT);
				needed_mana_colors = COLOR_TEST_ANY | COLOR_TEST_ARTIFACT;
			}
		}
		needed_mana_colors = 0;
	}

	return 0;
}

int card_hullbreacher(int player, int card, event_t event){
/* CARD_ID_HULLBREACHER	22135 == 0x2012914
Hullbreacher	|2|U
Creature - Merfolk Pirate 3/2
Flash
If an opponent would draw a card except the first one they draw in each of their draw steps, instead you create a Treasure token.
	(It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
*/
	if( notion_thief_effect(player, card, event) )
		generate_token_by_id(player, card, CARD_ID_TREASURE);

	return flash(player, card, event);
}

static void ich_tekik_ability(int player, int card){
// AKA "put a +1/+1 counter on me and a +1/+1 counter on each Golem you control."
	add_1_1_counter(player, card, player, card);
	test_definition_t test;
	default_test_definition(&test, TYPE_PERMANENT);
	test.subtype = SUBTYPE_GOLEM;
	new_manipulate_all(player, card, player, &test, ACT_ADD_COUNTERS(COUNTER_P1_P1, 1));
}
static int ich_tekik_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_ICH_TEKIK_SALVAGE_SPLICER ){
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
				count_for_gfp_ability(player, card, event, ANYBODY, TYPE_ARTIFACT, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--)
			ich_tekik_ability(player, card);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_ich_tekik_salvage_splicer(int player, int card, event_t event){
/* CARD_ID_ICH_TEKIK_SALVAGE_SPLICER	22136 == 0x2012919
Ich-Tekik, Salvage Splicer	|4|G
Legendary Creature - Phyrexian Human Artificer 1/1
When ~ enters the battlefield, create a 3/3 colorless Phyrexian Golem artifact creature token.
Whenever an artifact is put into a graveyard from the battlefield, put a +1/+1 counter on ~ and a +1/+1 counter on each Golem you control.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == ich_tekik_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &ich_tekik_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_tokens_by_id(player, card, CARD_ID_GOLEM, 1);
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		count_for_gfp_ability(player, card, event, ANYBODY, TYPE_ARTIFACT, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			for(;amount>0;amount--)
				ich_tekik_ability(player, card);
		}
	}

  return 0;
}

int card_imoti_celebrant_of_bounty(int player, int card, event_t event){
/* CARD_ID_IMOTI_CELEBRANT_OF_BOUNTY	22137 == 0x201291e
Imoti, Celebrant of Bounty	|3|G|U
Legendary Creature - Naga Druid 3/1
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
Spells you cast with mana value 6 or greater have cascade.
*/
	cascade(player, card, event);

	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) && !(is_humiliated(player, card, AL_TRIG)) ){
		if( get_cmc(trigger_cause_controller, trigger_cause) >= 6 && !check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST) ){
			if( new_specific_spell_played(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, NULL) ){
				do_cascade(player, card, get_cmc(trigger_cause_controller, trigger_cause));
			}
		}
	}

	return 0;
}

int card_impulsive_pilferer(int player, int card, event_t event){
/* CARD_ID_IMPULSIVE_PILFERER	22138 == 0x2012923
Impulsive Pilferer	|R
Creature - Goblin Pirate 1/1
When ~ dies, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Encore |3|R (|3|R, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) )
		generate_token_by_id(player, card, CARD_ID_TREASURE);

	return encore(player, card, event, CARD_ID_IMPULSIVE_PILFERER, MANACOST_XR(3, 1));
}

int card_ingenuity_engine(int player, int card, event_t event){
/* CARD_ID_INGENUITY_ENGINE	22139 == 0x2012928
Ingenuity Engine	|7
Artifact
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
|1, |T, Sacrifice an artifact: Return target artifact you control to its owner's hand.
*/
	cascade(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT);
	td.allowed_controller = td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			action_on_target(player, card, 0, ACT_BOUNCE);
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "TARGET_ARTIFACT", TYPE_ARTIFACT, NULL, SARV_0);
}

int jared_carthalion_effect(int player, int card, event_t event){
	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_jared_carthalion_true_heir(int player, int card, event_t event){
/* CARD_ID_JARED_CARTHALION_TRUE_HEIR	22140 == 0x201292d
Jared Carthalion, True Heir	|R|G|W
Legendary Creature - Human Warrior 3/3
When ~ enters the battlefield, target opponent becomes the monarch. You can't become the monarch this turn.
If damage would be dealt to ~ Carthalion while you're the monarch, prevent that damage and put that many +1/+1 counters on it.
*/
	check_legend_rule(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(1-player);
		create_legacy_effect(player, card, &jared_carthalion_effect);
	}

	if( event == EVENT_PREVENT_DAMAGE ){
		if( in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
			card_instance_t *damage= get_card_instance( affected_card_controller, affected_card);
			if( damage->internal_card_id == damage_card && damage->info_slot > 0 ){
				if( damage->damage_target_player == player && damage->damage_target_card == card && who_is_the_monarch() == player )
				{
					int amount = damage->info_slot;
					prevent_damage(affected_card_controller, affected_card, -1);
					add_1_1_counters(player, card, player, card, amount);
				}
			}
		}
	}

	return 0;
}

int card_jeskas_will(int player, int card, event_t event){
/* CARD_ID_JESKAS_WILL	22141 == 0x2012932
Jeska's Will	|2|R
Sorcery
Choose one. If you control a commander as you cast this spell, you may choose both.
* Add |R for each card in target opponent's hand.
* Exile the top three cards of your library. You may play them this turn.
*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		return basic_spell(player, card, event);


	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		int abils[3] = {opponent_is_valid_target(player, card), 1, 0};
		abils[2] = abils[0] && abils[1] && liutenant(player);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
						"Mana", abils[0], hand_count[1-player] > 3 ? 20 : 1,
						"Exile", abils[1], current_turn != player ? 10 : 1,
						"Do both", abils[2], 30);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice & 1 ){
			target_opponent(player, card);
			ai_modifier += hand_count[1-player] *10;
		}
		if( choice & 2 ){
			ai_modifier += 50;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;
		if( (choice & 1) && opponent_is_valid_target(player, card) )
			produce_mana(player, COLOR_RED, hand_count[1-player]);
		if( (choice & 2) )
			exile_top_x_card_you_may_play_them(player, card, 3, NULL, player, MPCFE_UNTIL_EOT);
		kill_card(player, card, KILL_BURY);
	}

	return 0;
}

static int attached_creature_will_deal_triple_damage_until_eot(int player, int card, event_t event){
	card_instance_t* damage = combat_damage_being_prevented(event);
	if( damage && damage->damage_target_player != player && damage->damage_target_card == -1 ){
		card_instance_t *instance;
		if( (instance = get_card_instance(player, card)) && instance->damage_target_player != -1 && damage->damage_source_player == instance->damage_target_player && damage->damage_source_card == instance->damage_target_card ){
			damage->info_slot *= 3;
		}
	}

	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_jeska_thrice_reborn(int player, int card, event_t event){
/* CARD_ID_JESKA_THRICE_REBORN	22142 == 0x2012937
Jeska, Thrice Reborn	|2|R
Legendary Planeswalker - Jeska (0)
~ enters the battlefield with a loyalty counter on her for each time you've cast a commander from the command zone this game.
0: Choose target creature. Until your next turn, if that creature would deal combat damage to one of your opponents, it deals triple that damage to that player instead.
-X: ~ deals X damage to each of up to three targets.
~ can be your commander.
Partner
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) )
		add_counters(player, card, player, card, COUNTER_LOYALTY, count_how_many_times_a_commander_was_played(player));

	if (IS_GAA_EVENT(event)){
		DECL_INST();

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;

		target_definition_t td3;
		default_target_definition(player, card, &td3, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td3.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

		enum {
			CHOICE_TRIPLE_DAMAGE = 1,
			CHOICE_DAMAGE_3_TARGETS,
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
						"Target creature deals triple damage until EOT", can_target(&td), 10, 0,
						"X damage to up to 3 targets", can_target(&td3), 5, 0
						);
		if (event == EVENT_CAN_ACTIVATE){
			if (!choice)
				return 0;	// else fall through to planeswalker()
		}

		else if (event == EVENT_ACTIVATE){
				int i;
				for(i=0; i<4; i++){
					inst->targets[i].player = inst->targets[i].card = -1;
				}
				inst->number_of_targets = 0;
				if( choice == CHOICE_TRIPLE_DAMAGE ){
					new_pick_target(&td, "TARGET_CREATURE", 0, 1 );
				}
				if( choice == CHOICE_DAMAGE_3_TARGETS ){
					int player_is_tagetted[2] = {0, 0};
					for(i=0; i<3; i++){
						char buffer[100];
						scnprintf(buffer, 100, "Select target %d", i+1);
						if( new_pick_target(&td3, buffer, i, GS_LITERAL_PROMPT) ){
							if( inst->targets[i].card != -1 ){
								state_untargettable(inst->targets[i].player, inst->targets[i].card, 1);
							}
							else{
								if( player_is_tagetted[inst->targets[i].player] ){
									spell_fizzled = 1;
									break;
								}
								else
									player_is_tagetted[inst->targets[i].player] = 1;
							}
						}
					}
					for(i=0; i<inst->number_of_targets; i++){
						if( inst->targets[i].card > -1 )
							state_untargettable(inst->targets[i].player, inst->targets[i].card, 0);
					}
					int max = count_counters(player, card, COUNTER_LOYALTY);
					int amount = max-1;
					if( player == HUMAN )
						amount = choose_a_number(player, "How many Loyalty counters you will remove?", max);
					if( amount < 0 || amount > max ){
						spell_fizzled = 1;
						return 0;
					}
					remove_counters(player, card, player, card, COUNTER_LOYALTY, amount);
					set_inst_info(inst, CARD_ID_JESKA_THRICE_REBORN, 0, amount);
				}
		}

		else{	// event == EVENT_RESOLVE_ACTIVATION
			if( choice == CHOICE_TRIPLE_DAMAGE ){
				if( validate_target(player, card, &td, 0) ){
					create_targetted_legacy_effect(player, card, &attached_creature_will_deal_triple_damage_until_eot, inst->targets[0].player, inst->targets[0].card);
				}
			}
			else if( choice == CHOICE_DAMAGE_3_TARGETS ){
				int i;
				int amount = inst_info(inst, CARD_ID_JESKA_THRICE_REBORN).data2;
				if( amount > 0 ){
					for(i=0; i<inst->number_of_targets; i++){
						if( validate_target(player, card, &td3, i) ){
							damage_creature(inst->targets[i].player, inst->targets[i].card, amount, player, card);
						}
					}
				}
			}
		}
	}
	return planeswalker(player, card, event, 0);
}

/* CARD_ID_JEWELED_LOTUS	22143
Jeweled Lotus	|0
Artifact
|T, Sacrifice ~: Add three mana of any one color. Spend this mana only to cast your commander.
*/

static int juri_master_of_the_revue_effect(int player, int card, event_t event){

	//In case something is copying and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_JURI_MASTER_OF_THE_REVUE ){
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
						remove_status(player, card, STATUS_INVISIBLE_FX);
						if( instance->targets[11].player < 0 ){
							instance->targets[11].player = 0;
						}
						SET_BYTE1(instance->targets[11].player) = 1;
						return 0;
					}
				}
				if( affected_card_controller == player &&
					is_what(affected_card_controller, affected_card, TYPE_PERMANENT) &&
					kill_code == KILL_SACRIFICE &&
					!check_special_flags(affected_card_controller, affected_card, SF_KILL_STATE_BASED_ACTION) )
				{
					if( instance->targets[11].player < 0 ){
						instance->targets[11].player = 0;
					}
					SET_BYTE0(instance->targets[11].player)++;
				}
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *instance= get_card_instance(player, card);

		int p = instance->targets[0].player;
		int c = instance->targets[0].card;

		target_definition_t td;
		default_target_definition(p, c, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		int amount = BYTE0(result);
		add_1_1_counters(player, card, p, c, amount);
		if( can_target(&td) && new_pick_target(&td, "Select a target.", 0, GS_LITERAL_PROMPT) ){
			damage_target0(p, c, get_power(p, c));
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_juri_master_of_the_revue(int player, int card, event_t event){
/* CARD_ID_JURI_MASTER_OF_THE_REVUE	22144 == 0x201293c
Juri, Master of the Revue	|B|R
Legendary Creature - Human Shaman 1/1
Whenever you sacrifice a permanent, put a +1/+1 counter on ~.
When ~ dies, it deals damage equal to its power to any target.
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == juri_master_of_the_revue_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &juri_master_of_the_revue_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		card_instance_t* affected = in_play(affected_card_controller, affected_card);
		if( affected && affected_card_controller == player && affected_card != card &&
			is_what(affected_card_controller, affected_card, TYPE_PERMANENT) &&
			affected->kill_code == KILL_SACRIFICE &&
			!check_special_flags(affected_card_controller, affected_card, SF_KILL_STATE_BASED_ACTION) )
		{
			card_instance_t *instance = get_card_instance(player, card);
			if( instance->targets[11].player < 0 ){
				instance->targets[11].player = 0;
			}
			SET_BYTE0(instance->targets[11].player)++;
		}
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			add_1_1_counters(player, card, player, card, amount);
		}
	}

	return 0;
}

int card_kamahls_will(int player, int card, event_t event){
/* CARD_ID_KAMAHLS_WILL	22145 == 0x2012941
Kamahl's Will	|3|G
Instant
Choose one. If you control a commander as you cast this spell, you may choose both.
* Until end of turn, any number of target lands you control become 1/1 Elemental creatures with vigilance, indestructible, and haste. They're still lands.
* Choose target creature you don't control. Each creature you control deals damage equal to its power to that creature.
*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = td.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller = td2.preferred_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		if( basic_spell(player, card, event) )
			return can_target(&td) || can_target(&td2);


	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = instance->number_of_targets = 0;
		int abils[3] = {can_target(&td), can_target(&td2), 0};
		abils[2] = abils[0] && abils[1] && liutenant(player);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
						"Animate lands", abils[0], 10,
						"All your creatures deals damage to target creature you don't control", abils[1], 20,
						"Do both", abils[2], 30);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice & 1 ){
			int i;
			for(i=0; (can_target(&td) && i<10); i++){
				if( new_pick_target(&td, "Select target land you control.", i, GS_LITERAL_PROMPT) ){
					state_untargettable(instance->targets[i].player, instance->targets[i].card, 1);
					int ai_m = -20;
					if( (current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS) || (current_turn != player && current_phase < PHASE_DECLARE_BLOCKERS) )
						ai_m = 20;
					ai_modifier += ai_m;
				}
				else
					break;
			}
			for(i=0; i < instance->number_of_targets; i++){
				state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			}
		}
		if( choice & 2 ){
			if( new_pick_target(&td2, "Select target creature you don't control.", instance->number_of_targets, 1 | GS_LITERAL_PROMPT) ){
				int ai_value = count_subtype(player, TYPE_CREATURE, -1) * 20;
				ai_modifier += (current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS ? ai_value : -ai_value);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;
		if( choice & 1 ){
			int max_t = instance->number_of_targets;
			if( choice & 2 )
				max_t--;
			int i;
			for(i=0; i < max_t; i++){
				if( validate_target(player, card, &td, i) ){
					int legacy = turn_into_creature(player, card, instance->targets[i].player, instance->targets[i].card, 1, 1, 1);
					get_card_instance( player, legacy )->targets[8].card = SP_KEYWORD_VIGILANCE | SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HASTE;
					get_card_instance( player, legacy )->targets[9].card = SUBTYPE_ELEMENTAL;
					/* If you choose both modes, the effects happen in the listed order. The lands will become 1/1 creatures in time to deal damage
					*  to the target of the second mode. (2020-11-10) */
					get_abilities(instance->targets[i].player, instance->targets[i].card, EVENT_CHANGE_TYPE, -1);
				}
			}
		}
		if( choice & 2 ){
			int my_t = MAX(instance->number_of_targets-1, 0);
			if( validate_target(player, card, &td2, my_t) ){
				int marked[151];
				int mt = 0;
				int i;
				for(i=0; i<active_cards_count[player]; i++){
					if( in_play(player, i) && is_what(player, i, TYPE_CREATURE) ){
						marked[mt] = i;
						mt++;
					}
				}
				for(i=mt-1; i > -1; i--){
					damage_creature(instance->targets[my_t].player, instance->targets[my_t].card, get_power(player, marked[i]), player, marked[i]);
				}
			}
		}
		kill_card(player, card, KILL_BURY);
	}

	return 0;
}

int card_kamahl_heart_of_krosa(int player, int card, event_t event){
/* CARD_ID_KAMAHL_HEART_OF_KROSA	22146 == 0x2012946
Kamahl, Heart of Krosa	|6|G|G
Legendary Creature - Human Druid 5/5
At the beginning of combat on your turn, creatures you control get +3/+3 and gain trample until end of turn.
|1|G: Until end of turn, target land you control becomes a 1/1 Elemental creature with vigilance, indestructible, and haste. It's still a land.
Partner (You can have two commanders if both have partner.)
*/

	check_legend_rule(player, card, event);

	if( beginning_of_combat(player, card, event, player) )
		pump_creatures_until_eot(player, card, player, 0, 3, 3, KEYWORD_TRAMPLE, 0, NULL);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_LAND);
	td.allowed_controller = td.preferred_controller = player;

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XG(1, 1), 0, &td, NULL);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XG(1, 1), 0, &td, "Select target land you control.");
		if( spell_fizzled != 1 ){
			int ai_m = -20;
			if( (current_turn == player && current_phase < PHASE_DECLARE_ATTACKERS) || (current_turn != player && current_phase < PHASE_DECLARE_BLOCKERS) )
				ai_m = 20;
			ai_modifier += ai_m;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t *instance = get_card_instance(player, card);
			int legacy = turn_into_creature(player, card, instance->targets[0].player, instance->targets[0].card, 1, 1, 1);
			get_card_instance( player, legacy )->targets[8].card = SP_KEYWORD_VIGILANCE | SP_KEYWORD_INDESTRUCTIBLE | SP_KEYWORD_HASTE;
			get_card_instance( player, legacy )->targets[9].card = SUBTYPE_ELEMENTAL;
		}
	}

	return 0;
}

int card_kangees_lieutenant(int player, int card, event_t event){
/* CARD_ID_KANGEES_LIEUTENANT	22147 == 0x201294b
Kangee's Lieutenant	|2|W
Creature - Bird Soldier 1/1
Flying
Whenever ~ attacks, attacking creatures with flying get +1/+1 until end of turn.
Encore |5|W (|5|W, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int count = active_cards_count[player]-1;
		while( count > -1 ){
			if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) && is_attacking(player, count) && check_for_ability(player, count, KEYWORD_FLYING) ){
				pump_until_eot_merge_previous(player, card, player, count, 1, 1);
			}
			count--;
		}
	}

	return encore(player, card, event, CARD_ID_KANGEES_LIEUTENANT, MANACOST_XW(5, 1));
}

int card_kangee_sky_warden(int player, int card, event_t event){
/* CARD_ID_KANGEE_SKY_WARDEN	22148 == 0x2012950
Kangee, Sky Warden	|3|W|U
Legendary Creature - Bird Wizard 3/3
Flying, vigilance
Whenever ~ attacks, attacking creatures with flying get +2/+0 until end of turn.
Whenever ~ blocks, blocking creatures with flying get +0/+2 until end of turn.
*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int count = active_cards_count[player]-1;
		while( count > -1 ){
				if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) && is_attacking(player, count) && check_for_ability(player, count, KEYWORD_FLYING) ){
					pump_until_eot_merge_previous(player, card, player, count, 2, 0);
				}
				count--;
		}
	}

	if( blocking(player, card, event) && ! is_humiliated(player, card, AL_TRIG) && current_turn != player ){
		int count = active_cards_count[player]-1;
		while( count > -1 ){
				if( in_play(player, count) && is_what(player, count, TYPE_CREATURE) && blocking(player, count, event) && check_for_ability(player, count, KEYWORD_FLYING) ){
					pump_until_eot_merge_previous(player, card, player, count, 0, 2);
				}
				count--;
		}
	}

  return 0;
}

/* CARD_ID_KEDISS_EMBERCLAW_FAMILIAR	22149
Kediss, Emberclaw Familiar	|1|R
Legendary Creature - Elemental Lizard 1/1
Whenever a commander you control deals combat damage to an opponent, it deals that much damage to each other opponent.
Partner (You can have two commanders if both have partner.)
*/

int card_keeper_of_the_accord(int player, int card, event_t event){
/* CARD_ID_KEEPER_OF_THE_ACCORD	22150 == 0x2012955
Keeper of the Accord	|3|W
Creature - Human Soldier 3/4
At the beginning of each opponent's end step, if that player controls more creatures than you, create a 1/1 |Swhite Soldier creature token.
At the beginning of each opponent's end step, if that player controls more lands than you, you may search your library for a basic |H2Plains card, put it onto the battlefield tapped, then shuffle.
*/

	if( eot_trigger(player, card, event) && current_turn != player ){
		int l_count[2] = {0, 0};
		int c_count[2] = {0, 0};
		CYCLE_ALL_CARDS(p, c, 	{
									if( in_play(p, c) ){
										if( is_what(p, c, TYPE_CREATURE) )
											c_count[p]++;
										if( is_what(p, c, TYPE_LAND) )
											l_count[p]++;
									}
								};
		);
		if( c_count[1-player] > c_count[player] ){
			generate_token_by_id(player, card, CARD_ID_SOLDIER);
		}
		char buffer[50];
		scnprintf(buffer, 50, get_hacked_land_text(player, card, " Search for a basic %s\n Decline", SUBTYPE_PLAINS));
		if( l_count[1-player] > l_count[player] && !do_dialog(player, player, card, -1, -1, buffer, 0) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_LAND, get_hacked_land_text(player, card, "Select a basic %s card.", SUBTYPE_PLAINS));
			test.subtype = get_hacked_subtype(player, card, SUBTYPE_PLAINS);
			test.sub2 = SUBTYPE_BASIC;
			test.subtype_flag = F2_MULTISUBTYPE_ALL;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_FIRST_FOUND, &test);
		}
	}

	return 0;
}

static int commander_test(int iid, intptr_t unused, int player, int card){
	if( check_special_flags2(player, card, SF2_COMMANDER) )
		return 1;
	return 0;
}
int card_keleth_sunmane_familiar(int player, int card, event_t event){
/* CARD_ID_KELETH_SUNMANE_FAMILIAR	22151 == 0x201295a
Keleth, Sunmane Familiar	|1|W
Legendary Creature - Horse 1/1
Whenever a commander you control attacks, put a +1/+1 counter on it.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.special_selection_function = &commander_test;
		store_attackers(player, card, event, DAT_TRACK, player, -1, &test);
	}
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY ) {
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		for (--amt; amt >= 0; --amt)
			if (in_play(current_turn, attackers[amt]))
				add_1_1_counter(player, card, current_turn, attackers[amt]);
	}

	return 0;
}

int card_keskit_the_flesh_sculptor(int player, int card, event_t event){
/* CARD_ID_KESKIT_THE_FLESH_SCULPTOR	22152 == 0x201295f
Keskit, the Flesh Sculptor	|2|B
Legendary Creature - Phyrexian Human Artificer 1/3
|T, Sacrifice three other artifacts and/or creatures: Look at the top three cards of your library. Put two of them into your hand and the other into your graveyard.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE | TYPE_ARTIFACT, "Select an artifact or creature to sacrifice.");
	this_test.not_me = 1;
	this_test.qty = 3;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int to_add = MIN(2, count_deck(player));
		int to_reveal = MIN(3, count_deck(player));

		if( to_reveal ){
			test_definition_t this_test2;
			new_default_test_definition(&this_test2, TYPE_ANY, "Select a card.");
			this_test2.qty = to_add;
			this_test2.no_shuffle = 1;
			this_test2.create_minideck = to_reveal;
			new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test2);
			int to_mill = to_reveal-to_add;
			if( to_mill > 0){
				mill(player, to_mill);
			}
		}
	}

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL, TYPE_NONE, &this_test, SARV_0);
}

int card_kinsbaile_courier(int player, int card, event_t event){
/* CARD_ID_KINSBAILE_COURIER	22153 == 0x2012964
Kinsbaile Courier	|2|W
Creature - Kithkin Soldier 2/1
When ~ enters the battlefield, put a +1/+1 counter on target creature.
Encore |2|W (|2|W, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allow_cancel = 0;
		td.preferred_controller = player;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && pick_target(&td, "TARGET_CREATURE") ){
			add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		instance->number_of_targets = 0;
	}

	return encore(player, card, event, CARD_ID_KINSBAILE_COURIER, MANACOST_XW(2, 1));
}

static const char* attacking_the_same_player_or_planeswalker(int who_chooses, int player, int card, int targeting_player, int targeting_card)
{
	int pw1 = planeswalker_its_attacking(targeting_player, targeting_card);
	int pw2 = planeswalker_its_attacking(player, card);
	if( pw1 != pw2 ) // If both creatures are attacking an opponent, the results will be both "-1"
		return "target creature must attack the same player or planeswalker";
	else
		return NULL;
}
int card_kitesail_skirmisher(int player, int card, event_t event){
/* CARD_ID_KITESAIL_SKIRMISHER	22154 == 0x2012969
Kitesail Skirmisher	|3|U
Creature - Human Pirate 3/1
Flying
Whenever ~ attacks, another target creature attacking the same player or planeswalker gains flying until end of turn.
Encore |4|U (|4|U, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = td.allowed_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
		td.required_state = TARGET_STATE_ATTACKING;
		td.extra = target_predicate_extra(attacking_the_same_player_or_planeswalker);
		if( can_target(&td) && new_pick_target(&td, "Select target creature attacking the same player or planeswalker.", 0, GS_LITERAL_PROMPT) ){
			card_instance_t *instance = get_card_instance(player, card);
			pump_ability_until_eot(player, card, instance->targets[0].player, instance->targets[0].card, 0, 0, KEYWORD_FLYING, 0);
		}
	}

	return encore(player, card, event, CARD_ID_KITESAIL_SKIRMISHER, MANACOST_XU(4, 1));
}

int card_kodama_of_the_east_tree(int player, int card, event_t event){
/* CARD_ID_KODAMA_OF_THE_EAST_TREE	22155 == 0x201296e
Kodama of the East Tree	|4|G|G
Legendary Creature - Spirit 6/6
Reach
Whenever another permanent enters the battlefield under your control, if it wasn't put onto the battlefield with this ability, you may put a permanent card with equal or lesser mana value from your hand onto the battlefield.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && trigger_cause_controller == player ){
		if( ! check_special_flags3(trigger_cause_controller, trigger_cause, SF3_IN_PLAY_VIA_KODAMA_EAST_TREE) ){
			test_definition_t test;
			default_test_definition(&test, TYPE_PERMANENT);
			test.not_me = 1;
			etb_ability_global(player, event, RESOLVE_TRIGGER_AI(player), 0, &test, player, card);
		}
	}

	if( event == EVENT_ETB_ABILITY ){
		int amount = get_cmc(trigger_cause_controller, trigger_cause);
		char buffer[100];
		scnprintf(buffer, 100, "Select a permanent card with CMC %d or less.", amount);
		test_definition_t this_test;
		new_default_test_definition(&this_test, TYPE_PERMANENT, buffer);
		this_test.cmc = amount + 1;
		this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE ;
		int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_VALUE, -1, &this_test);
		if( selected > -1 ){
			set_special_flags(player, selected, SF_NOT_CAST);
			set_special_flags3(player, selected, SF3_IN_PLAY_VIA_KODAMA_EAST_TREE);
			put_into_play(player, selected);
		}
	}

	return 0;
}

int card_krark_the_thumbless(int player, int card, event_t event){
/* CARD_ID_KRARK_THE_THUMBLESS	22156 == 0x2012973
Krark, the Thumbless	|1|R
Legendary Creature - Goblin Wizard 2/2
Whenever you cast an instant or sorcery spell, flip a coin. If you lose the flip, return that spell to its owner's hand. If you win the flip, copy that spell,
	and you may choose new targets for the copy.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_SPELL, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		int result = flip_a_coin(player, card);
		if( result )
			copy_spell_from_stack(player, trigger_cause_controller, trigger_cause);
		else
			bounce_permanent(trigger_cause_controller, trigger_cause);
	}

	return 0;
}

int card_kwain_itinerant_meddler(int player, int card, event_t event){
/* CARD_ID_KWAIN_ITINERANT_MEDDLER	22157 == 0x2012978
Kwain, Itinerant Meddler	|W|U
Legendary Creature - Rabbit Wizard 1/3
|T: Each player may draw a card, then each player who drew a card this way gains 1 life.
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int dc[2] = {0};
		APNAP(p, {
			dc[p] = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_WHO_CHOOSES(p), DLG_NO_CANCEL,
						"Draw a card", 1, count_deck(p) < 10 ? -100 : 100,
						"Decline", 1, 0);
			if( dc[p] == 1 )
				draw_a_card(p);
		};);
		APNAP(p, {
			if( dc[p] == 1 )
				gain_life(p, 1);
		};);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

int card_laboratory_drudge(int player, int card, event_t event){
/* CARD_ID_LABORATORY_DRUDGE	22158 == 0x201297d + Code in "activate_cards_in_hand" in "rules_engine.c"
Laboratory Drudge	|3|U
Creature - Zombie Horror 3/4
At the beginning of each end step, draw a card if you've cast a spell from a graveyard or activated an ability of a card in a graveyard this turn.
*/
	if( event == EVENT_CAST_SPELL && ! affect_me(player, card) && in_play(player, card) )
		if( check_special_flags(affected_card_controller, affected_card, SF_PLAYED_FROM_GRAVE) )
			set_inst_info(get_card_instance(player, card), CARD_ID_LABORATORY_DRUDGE,0, 66);


	if( eot_trigger(player, card, event) && inst_info(get_card_instance(player, card), CARD_ID_LABORATORY_DRUDGE).data2 == 66 ){
		draw_a_card(player);
		clear_info(get_card_instance(player, card), CARD_ID_LABORATORY_DRUDGE);
	}

	return 0;
}

int card_lathiel_the_bounteous_dawn(int player, int card, event_t event){
/* CARD_ID_LATHIEL_THE_BOUNTEOUS_DAWN	22159 == 0x2012982
Lathiel, the Bounteous Dawn	|2|G|W
Legendary Creature - Unicorn 2/2
Lifelink
At the beginning of each end step, if you gained life this turn, distribute up to that many +1/+1 counters among any number of other target creatures.
*/
	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	if( eot_trigger(player, card, event) ){
		int amount = get_trap_condition(player, TRAP_LIFE_GAINED);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_NOT_ME;
		if( amount && can_target(&td) && eot_trigger(player, card, event) ){
			card_instance_t *instance = get_card_instance(player, card);
			int i;
			for(i=0; i<amount; i++){
				char buffer[100];
				scnprintf(buffer, 100, "Select target creature which will get a +1/+1 counter (%d of %d)", i+1, amount);
				if( new_pick_target(&td, buffer, 0, GS_LITERAL_PROMPT) )
					add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
				else
					break;
			}
			instance->number_of_targets = 0;
		}
	}

	return 0;
}

int card_liesa_shroud_of_dusk(int player, int card, event_t event){
/* CARD_ID_LIESA_SHROUD_OF_DUSK	22160 == 0x2012987 + specific case in "vanguard.c"
Liesa, Shroud of Dusk	|2|W|W|B
Legendary Creature - Angel 5/5
Rather than pay |2 for each previous time you've cast this spell from the command zone this game, pay 2 life that many times.
Flying, lifelink
Whenever a player casts a spell, they lose 2 life.
*/
	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	sp_ability_trigger(ANYBODY, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE|TYPE_SPELL|TYPE_ARTIFACT|TYPE_ENCHANTMENT|TARGET_TYPE_PLANESWALKER, NULL, player, card);

	if( event == EVENT_SP_ABILITY ){
		lose_life(trigger_cause_controller, 2);
	}

	return 0;
}

static int card_exiled_with_aegis_counter(int player, int card, event_t event){
// instance->targets[0].card = IID of the exiled card
	if (event == EVENT_SET_LEGACY_EFFECT_NAME && get_card_instance(player, card)->targets[0].card > -1 ){
		int iid = get_card_instance(player, card)->targets[0].card;
		scnprintf(set_legacy_effect_name_addr, 51, "%s", cards_ptr[cards_data[iid].id]->name);
	}
	if (event == EVENT_SET_LEGACY_EFFECT_TEXT){
		scnprintf(set_legacy_effect_name_addr, 51, "Exiled with an aegis counter.");
	}
	if( event == EVENT_STATIC_EFFECTS ){
		int iid = get_card_instance(player, card)->targets[0].card;
		int c, count = 0;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == card_exiled_with_aegis_counter && count_counters(player, c, COUNTER_AEGIS) && inst->targets[0].card == iid ){
					count++;
				}
			}
		}

		if( count > count_iid_in_rfg(player, iid) )
			kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
static int create_livio_legacy(int player, int card, int t_player, int t_card){
	int legacy = -1;
	int iid = get_original_internal_card_id(t_player, t_card);
	int owner = get_owner(t_player, t_card);
	if( owner != player )
		legacy = create_legacy_effect_for_opponent(player, card, &card_exiled_with_aegis_counter, -1, -1);
	else
		legacy = create_legacy_effect(player, card, &card_exiled_with_aegis_counter);
	if( legacy != -1 ){
		add_counters(player, card, owner, legacy, COUNTER_AEGIS, 1);
		card_instance_t* leg = get_card_instance(owner, legacy);
		int csvid = cards_data[iid].id;
		leg->targets[0].card = iid;
		leg->targets[0].player = owner;
		leg->eot_toughness = EVENT_SET_LEGACY_EFFECT_NAME | EVENT_SET_LEGACY_EFFECT_TEXT;
		leg->display_pic_csv_id = csvid;
		leg->display_pic_num = get_card_image_number(csvid, t_player, t_card); 
	}
	kill_card(t_player, t_card, KILL_EXILE);
	return legacy;
}
int card_livio_oathsworn_sentinel(int player, int card, event_t event){
/* CARD_ID_LIVIO_OATHSWORN_SENTINEL	22161 == 0x201298c
Livio, Oathsworn Sentinel	|1|W
Legendary Creature - Human Knight 2/2
|1|W: Choose another target creature. Its controller may exile it with an aegis counter on it.
|2|W, |T: Return all exiled cards with aegis counters on them to the battlefield under their owners' control.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_NOT_ME_AS_TARGET, MANACOST_XW(1, 1), 0, &td, NULL) )
			return 1;
		return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2, 1), 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		int abils[2] = {	generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_NOT_ME_AS_TARGET, MANACOST_XW(1, 1), 0, &td, NULL), 
							generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_XW(2, 1), 0, NULL, NULL)
		};
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE, DLG_AUTOCHOOSE_IF_1,
						"Exile with Aegis counter", abils[0], 10,
						"Return the exiled cards", abils[1], 20);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == 1 ){
			generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_NOT_ME_AS_TARGET, MANACOST_XW(1, 1), 0, &td, "TARGET_CREATURE");
		}
		if( choice == 2 ){
			generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_XW(2, 1), 0, NULL, NULL);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION  ){
		int choice = instance->mode;
		if( choice == 1 && valid_target(&td) ){
			char buffer[100];
			scnprintf(buffer, 100, " Exile %s", get_card_name_by_instance(get_card_instance(instance->targets[0].player, instance->targets[0].card)));
			int opt = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE, DLG_NO_CANCEL, DLG_WHO_CHOOSES(instance->targets[0].player), DLG_SMALLCARD(instance->targets[0].player, instance->targets[0].card),
						buffer, 1, instance->targets[0].player == player ? 20 : -20,
						"Decline", 1, 10);
			if( opt == 1 ){
				create_livio_legacy(player, card, instance->targets[0].player, instance->targets[0].card);
			}
		}
		if( choice == 2 ){
			int marked[100][2];
			int mc = 0;
			CYCLE_ALL_CARDS(p, c, 	{
									if( in_play(p, c) && is_what(p, c, TYPE_EFFECT) && count_counters(p, c, COUNTER_AEGIS) ){
										if( get_card_instance(p, c)->info_slot_fn == card_exiled_with_aegis_counter ){
											marked[mc][0] = p;
											marked[mc][1] = c;
											mc++;
										}
									}
								};
			);
			mc--;
			while( mc > -1 ){
					card_instance_t* eff = get_card_instance(marked[mc][0], marked[mc][1]);
					int owner = eff->targets[0].player;
					int iid = eff->targets[0].card;
					kill_card(marked[mc][0], marked[mc][1], KILL_EXILE);
					int pos = find_iid_in_rfg(owner, iid);
					if( pos > -1 ){
						remove_card_from_rfg_by_position(owner, pos);
						int added = add_card_to_hand(owner, iid);
						put_into_play(owner, added);
					}
					mc--;
			}
		}
	}

	return 0;
}

/* CARD_ID_MAELSTROM_COLOSSUS	22162 == 0x2002235 card_enlisted_wurm
Maelstrom Colossus	|8
Artifact Creature - Golem 7/7
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
*/

int card_magus_of_the_order(int player, int card, event_t event){
/* CARD_ID_MAGUS_OF_THE_ORDER	22163 == 0x2012991
Magus of the Order	|2|G|G
Creature - Human Wizard 3/3
|G, |T, Sacrifice ~ and another |Sgreen creature: Search your library for a |Sgreen creature card, put it onto the battlefield, then shuffle.
*/

	if( ! IS_GAA_EVENT(event) )
		return 0;

	test_definition_t this_test;
	default_test_definition(&this_test, TYPE_CREATURE);
	this_test.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);
	this_test.not_me = 1;

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_ME, MANACOST_G(1), 0, NULL, NULL) )
			return new_can_sacrifice_as_cost(player, card, &this_test);
	}

	if( event == EVENT_ACTIVATE ){
		if( charge_mana_for_activated_ability(player, card, MANACOST_G(1)) ){
			scnprintf(this_test.message, 100, get_sleighted_color_text(player, card, "Select a %s creature to sacrifice", COLOR_GREEN));

			int sac = new_sacrifice(player, card, player, SAC_JUST_MARK|SAC_AS_COST|SAC_RETURN_CHOICE, &this_test);
			if (!sac){
				cancel = 1;
				return 0;
			}
			add_state(player, card, STATE_TAPPED);
			tapped_for_mana_color = -1;
			kill_card(player, card, KILL_SACRIFICE);
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		char msg[100];
		scnprintf(msg, 100, get_sleighted_color_text(player, card, "Select a %s creature card.", COLOR_GREEN));
		test_definition_t this_test2;
		new_default_test_definition(&this_test2, TYPE_CREATURE, msg);
		this_test2.color = get_sleighted_color_test(player, card, COLOR_TEST_GREEN);

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_CMC, &this_test2);
	}

	return 0;
}

int card_malcolm_keen_eyed_navigator(int player, int card, event_t event){
/* CARD_ID_MALCOLM_KEEN_EYED_NAVIGATOR	22164 == 0x2012996
Malcolm, Keen-Eyed Navigator	|2|U
Legendary Creature - Siren Pirate 2/2
Flying
Whenever one or more Pirates you control deal damage to your opponents, you create a Treasure token for each opponent dealt damage. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( subtype_deals_damage(player, card, event, player, SUBTYPE_PIRATE, DDBM_MUST_BE_COMBAT_DAMAGE | DDBM_MUST_DAMAGE_OPPONENT) ){
		generate_token_by_id(player, card, CARD_ID_TREASURE);
		get_card_instance(player, card)->targets[1].card = 0;
	}

	return 0;
}

int card_merchant_raiders(int player, int card, event_t event){
/* CARD_ID_MERCHANT_RAIDERS	22165 == 0x201299b
Merchant Raiders	|3|U
Creature - Human Pirate 2/4
Whenever ~ or another Pirate enters the battlefield under your control, tap up to one target creature. That creature doesn't untap during its controller's untap step for as long as you control ~.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td1;
		default_target_definition(player, card, &td1, TYPE_CREATURE);

		card_instance_t *instance= get_card_instance(player, card);

		if( can_target(&td1) && new_pick_target(&td1, "TARGET_CREATURE", 0, 0) ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			int legacy = create_targetted_legacy_effect(player, card, &dungeon_geist_effect,
														instance->targets[0].player, instance->targets[0].card);
			card_instance_t *leg = get_card_instance(player, legacy);
			leg->targets[0].player = player;
			leg->targets[0].card = card;
			leg->number_of_targets = 1;
		}
		instance->number_of_targets = 0;
	}

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && trigger_cause_controller == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.not_me = 1;
		this_test.subtype = SUBTYPE_PIRATE;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);
	}

	return 0;
}

int card_meteoric_mace(int player, int card, event_t event){
/* CARD_ID_METEORIC_MACE	22166 == 0x20129a0
Meteoric Mace	|4|R|R
Artifact - Equipment
Equipped creature gets +4/+0 and has trample.
Equip |4
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
*/
	cascade(player, card, event);

	return vanilla_equipment(player, card, event, 4, 4, 0, KEYWORD_TRAMPLE, SP_KEYWORD_0);
}

static void miara_trigger(int player, int card, int amount){
	while( amount > 0 && has_mana(player, COLOR_COLORLESS, 1) && can_pay_life(player, 1) ){
		charge_mana(player, COLOR_COLORLESS, 1);
		if( spell_fizzled != 1 ){
			lose_life(player, 1);
			draw_cards(player, 1);
		}
		else{
			break;
		}
		amount--;
	}
}
static int miara_effect(int player, int card, event_t event){

	//In case something is copying Miara and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_MIARA_THORN_OF_THE_GLADE ){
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
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_PERMANENT);
				this_test.subtype = SUBTYPE_ELF;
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
				count_for_gfp_ability(player, card, event, player, 0, &this_test);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = BYTE0(result);
		miara_trigger(player, card, num);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_miara_thorn_of_the_glade(int player, int card, event_t event){
/* CARD_ID_MIARA_THORN_OF_THE_GLADE	22167 == 0x20129a5
Miara, Thorn of the Glade	|1|B
Legendary Creature - Elf Scout 1/2
Whenever ~ or another Elf you control dies, you may pay |1 and 1 life. If you do, draw a card.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == miara_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &miara_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		this_test.subtype = SUBTYPE_ELF;
		count_for_gfp_ability(player, card, event, ANYBODY, 0, &this_test);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int amount = BYTE0(result);
			miara_trigger(player, card, amount);
		}
	}

	return 0;
}

int card_mnemonic_deluge(int player, int card, event_t event){
/* CARD_ID_MNEMONIC_DELUGE	22168 == 0x20129aa
Mnemonic Deluge	|6|U|U|U
Sorcery
Exile target instant or sorcery card from a graveyard. Copy that card three times. You may cast the copies without paying their mana costs. Exile ~.
*/
	if (!IS_GS_EVENT(player, card, event)){
		return 0;
	}

	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_SPELL, "Select an instant or sorcery card.");
	this_test.ai_selection_mode = AI_MAX_CMC;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);
		if( spell_fizzled != 1 ){
			card_instance_t *instance = get_card_instance(player, card);
			int iid = get_grave(instance->targets[0].player)[instance->targets[0].card];
			ai_modifier += cards_ptr[iid]->ai_base_value;
		}
		return 0;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
		if( selected != -1 ){
			int iid = get_grave(instance->targets[0].player)[selected];
			int i;
			for(i=0; i<3; i++)
				copy_spell(player, cards_data[iid].id);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &this_test);
}

int card_nadiers_nightblade(int player, int card, event_t event){
/* CARD_ID_NADIERS_NIGHTBLADE	22169 == 0x20129af
Nadier's Nightblade	|2|B
Creature - Elf Warrior 1/3
Whenever a token you control leaves the battlefield, each opponent loses 1 life and you gain 1 life.
*/
	if( trigger_condition == TRIGGER_LEAVE_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.type_flag = F1_IS_TOKEN;
		test_leaves_play_mode(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test, 1, 1);
	}

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		lose_life(1-player, 1);
		gain_life(player, 1);
	}

	return 0;
}

int card_nadier_agent_of_the_duskenel(int player, int card, event_t event){
/* CARD_ID_NADIER_AGENT_OF_THE_DUSKENEL	22170 == 0x20129b4
Nadier, Agent of the Duskenel	|5|B
Legendary Creature - Elf Warrior 3/3
Whenever a token you control leaves the battlefield, put a +1/+1 counter on ~.
When ~ leaves the battlefield, create a number of 1/1 |Sgreen Elf Warrior creature tokens equal to its power.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	leaves_play(player, card, event, 1, 1);
	if( trigger_condition == TRIGGER_LEAVE_PLAY && affect_me(player, card) && reason_for_trigger_controller == player ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.type_flag = F1_IS_TOKEN;
		test_leaves_play(player, card, event, player, &test, 1, 1);
	}

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		if( is_token(trigger_cause_controller, trigger_cause) ){
			add_1_1_counter(player, card, player, card);
		}
		if( trigger_cause == card && trigger_cause_controller == player )
			generate_tokens_by_id(player, card, CARD_ID_ELF_WARRIOR, get_power(player, card));
	}

	return 0;
}

int card_natural_reclamation(int player, int card, event_t event){
/* CARD_ID_NATURAL_RECLAMATION	22171 == 0x20129b9
Natural Reclamation	|4|G
Instant
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
Destroy target artifact or enchantment.
*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "DISENCHANT", 1, NULL);
		if( spell_fizzled != 1 ){
			cascade(player, card, event);
		}
		return 0;
	}

	return card_disenchant(player, card, event);
}

int card_necrotic_hex(int player, int card, event_t event){
/* CARD_ID_NECROTIC_HEX	22172 == 0x20129be
Necrotic Hex	|6|B
Sorcery
Each player sacrifices six creatures. You create six tapped 2/2 |Sblack Zombie creature tokens.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					int i;
					for(i=0; i<6; i++){
						int result = player_sacrifices_a_permanent(player, card, p, TYPE_CREATURE, SAC_CAUSED | SAC_NO_CANCEL | SAC_RETURN_CHOICE);
						if( ! result )
							break;
					}
				};
		);

		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.qty = 6;
		token.action = TOKEN_ACTION_TAPPED;
		generate_token(&token);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_nevinyrral_urborg_tyrant(int player, int card, event_t event){
/* CARD_ID_NEVINYRRAL_URBORG_TYRANT	22173 == 0x20129c3
Nevinyrral, Urborg Tyrant	|3|W|U|B
Legendary Creature - Zombie Wizard 3/6
Hexproof from artifacts, creatures, and enchantments
When ~ enters the battlefield, create a tapped 2/2 |Sblack Zombie creature token for each creature that died this turn.
When ~ dies, you may pay |1. When you do, destroy all artifacts, creatures, and enchantments.
*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
	{
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.pow = token.tou = 2;
		token.color_forced = COLOR_TEST_BLACK;
		token.qty = creatures_dead_this_turn;
		token.action = TOKEN_ACTION_TAPPED;
		generate_token(&token);
	}

// Hexproof from artifacts, creatures, and enchantments
	misc_hexproof(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) ){
		if( is_what(attacking_card_controller, attacking_card, TYPE_CREATURE | TYPE_ARTIFACT | TYPE_ENCHANTMENT) )
			event_result |= 1;
	}
// end

	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_AI(player)) )
	{
		if( has_mana(player, COLOR_COLORLESS, 1) ){
			int action = 1;
			if( player == AI ){
				int totals[2][2] = {0};
				CYCLE_ALL_CARDS(p, c, 	{
											if( !( p == player && c == card) && in_play(p, c) && is_what(p, c, TYPE_CREATURE | TYPE_ARTIFACT | TYPE_ENCHANTMENT) ){
												totals[p][0]++;
												totals[p][1] += get_cmc(p, c);
											}
										}
				);
				if( totals[1-player][0] - totals[player][0] < 2 || totals[1-player][1] - totals[player][1] < 5 )
					action = 0;
			}
			if( action && charge_mana(player, COLOR_COLORLESS, 1) ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE | TYPE_ARTIFACT | TYPE_ENCHANTMENT);
				new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
			}
		}
	}

	return 0;
}

int card_nightshade_harvester(int player, int card, event_t event){
/* CARD_ID_NIGHTSHADE_HARVESTER	22174 == 0x20129c8
Nightshade Harvester	|3|B
Creature - Elf Shaman 2/2
Whenever a land enters the battlefield under an opponent's control, that player loses 1 life. Put a +1/+1 counter on ~.
*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me( player, card ) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		etb_ability_global(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		lose_life(1-player, 1);
		add_1_1_counter(player, card, player, card);
	}

	return 0;
}

int card_numa_joraga_chieftain(int player, int card, event_t event){
/* CARD_ID_NUMA_JORAGA_CHIEFTAIN	22175 == 0x20129cd
Numa, Joraga Chieftain	|2|G
Legendary Creature - Elf Warrior 2/2
At the beginning of combat on your turn, you may pay |X|X. When you do, distribute X +1/+1 counters among any number of target Elves.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if (beginning_of_combat(player, card, event, player))
	{
		int result = charge_mana_for_double_x(player, COLOR_COLORLESS);
		if( result ){
			int amount = result / 2;

			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.preferred_controller = player;
			td.required_subtype = SUBTYPE_ELF;
			if( player == AI ){
				td.required_type = TYPE_CREATURE;
			}
			td.allow_cancel = 0;

			int targs[2][151], tc[2] = {0, 0}, i, j;
			if( amount && can_target(&td) ){
				card_instance_t *instance = get_card_instance(player, card);
				for(i=0; i<amount; i++){
					char buffer[100];
					scnprintf(buffer, 100, "Select target Elf which will get a +1/+1 counter (%d of %d)", i+1, amount);
					if( new_pick_target(&td, buffer, 0, GS_LITERAL_PROMPT) ){
						get_card_instance(instance->targets[0].player, instance->targets[0].card)->state |= STATE_TARGETTED;
						targs[instance->targets[0].player][tc[instance->targets[0].player]] = instance->targets[0].card;
						tc[instance->targets[0].player]++;
						instance->number_of_targets = 0;
					}
					else
						break;
				}
				for(i=0;i<2;i++){
					for(j=0;j<tc[i];j++){
						get_card_instance(i, targs[i][j])->state &= ~STATE_TARGETTED;
						add_1_1_counter(player, card, i, targs[i][j]);
					}
				}
			}
		}
	}

	return 0;
}

int card_nymris_oonas_trickster(int player, int card, event_t event){
/* CARD_ID_NYMRIS_OONAS_TRICKSTER	22176 == 0x20129d2
Nymris, Oona's Trickster	|3|U|B
Legendary Creature - Faerie Knight 1/6
Flash
Flying
Whenever you cast your first spell during each opponent's turn, look at the top two cards of your library. Put one of those cards into your hand and the other into your graveyard.
*/
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_SPELL_CAST && current_turn == 1-player && trigger_cause_controller == player && (event != EVENT_TRIGGER || get_spell_cast_ordinal(trigger_cause_controller, trigger_cause) == 1) )
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY/*Land cards are already filtered out of this function*/, NULL, player, card);


	if( event == EVENT_SP_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a card to put into your hand.");
		reveal_top_cards_of_library_and_choose(player, card, player, 2, 1, TUTOR_HAND, 0, TUTOR_GRAVE, 0, &test);
	}

	return flash(player, card, event);
}

int card_obeka_brute_chronologist(int player, int card, event_t event){
/* CARD_ID_OBEKA_BRUTE_CHRONOLOGIST	22177 == 0x20129d7
Obeka, Brute Chronologist	|1|U|B|R
Legendary Creature - Ogre Wizard 3/4
|T: The player whose turn it is may end the turn. (Exile all spells and abilities from the stack. The player whose turn it is discards down to their maximum hand size.
	Damage wears off, and "this turn" and "until end of turn" effects end.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int ai_choice = current_turn == player && player == AI ? 0 : 1;
		int choice = do_dialog(current_turn, player, card, -1, -1, " End current turn\n No thanks", ai_choice);
		if( choice == 0 )
			end_the_turn(player, card, event);
	}

	return generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST0, 0, NULL, NULL);
}

/* CARD_ID_OPPOSITION_AGENT	22178 == 0x200cb63 CARD_ID_ASHCOAT_BEAR  + the code in "new_global_tutor" in "tutors.c"
Opposition Agent	|2|B
Creature - Human Rogue 3/2
Flash
You control your opponents while they're searching their libraries.
While an opponent is searching their library, they exile each card they find. You may play those cards for as long as they remain exiled,
	and you may spend mana as though it were mana of any color to cast them.
*/

int card_phyrexian_triniform(int player, int card, event_t event){
/* CARD_ID_PHYREXIAN_TRINIFORM	22179 == 0x20129dc
Phyrexian Triniform	|9
Artifact Creature - Phyrexian Golem 9/9
When ~ dies, create three 3/3 colorless Phyrexian Golem artifact creature tokens.
Encore |12 (|12, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_PHYREXIAN_GOLEM, &token);
		token.pow = token.tou = 3;
		token.qty = 3;
		generate_token(&token);
	}

	return encore(player, card, event, CARD_ID_PHYREXIAN_TRINIFORM, MANACOST_X(12));
}

static int plague_reaver_effect(int player, int card, event_t event){

	if( upkeep_trigger(player, card, event) && current_turn == get_card_instance(player, card)->targets[0].player ){
		card_instance_t *instance = get_card_instance(player, card);
		int t_player = instance->targets[0].player;
		int owner = instance->targets[1].player;
		int iid = instance->targets[1].card;
		int count = count_graveyard(owner)-1;
		while( count > -1 ){
				if( get_grave(owner)[count] == iid ){
					reanimate_permanent(t_player, -1, owner, count, 0);
					break;
				}
				count--;
		}
		kill_card(player, card, KILL_EXILE);
	}
	return 0;
}
int card_plague_reaver(int player, int card, event_t event){
/* CARD_ID_PLAGUE_REAVER	22180 == 0x20129e1
Plague Reaver	|2|B
Creature - Beast 6/5
At the beginning of your end step, sacrifice each other creature you control.
Discard two cards, Sacrifice ~: Choose target opponent. Return ~ to the battlefield under that player's control at the beginning of their next upkeep.
*/


	if( eot_trigger(player, card, event) && current_turn == player ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		new_manipulate_all(player, card, player, &this_test, ACT_KILL_SACRIFICE);
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE )
		if( hand_count[player] >= 2 )
			return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, &td, NULL);

	if( event == EVENT_ACTIVATE ){
		int ai_value = -60; // As base, we must discard two cards and sacrifice this, so -3 cards
		ai_value += count_subtype(player, TYPE_CREATURE, -1)*20;
		ai_value += count_subtype(1-player, TYPE_CREATURE, -1)*10;
		ai_modifier += ai_value;
		instance->targets[1].player = get_owner(player, card);
		instance->targets[1].card = get_original_internal_card_id(player, card);
		new_multidiscard(player, 2, DISC_OPTIONAL, player);
		if( spell_fizzled != 1 )
			generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_ONLY_TARGET_OPPONENT, MANACOST0, 0, &td, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int legacy = create_legacy_effect(player, card, &plague_reaver_effect);
		card_instance_t *leg = get_card_instance( player, legacy );
		leg->targets[0].player =instance->targets[0].player;
		leg->targets[1].player =instance->targets[1].player;
		leg->targets[1].card =instance->targets[1].card;
		leg->targets[1].player = current_phase == PHASE_UPKEEP ? 1 : 0;
	}

	return 0;
}

/* CARD_ID_PORT_RAZER	22181
Port Razer	|3|R|R
Creature - Orc Pirate 4/4
Whenever ~ deals combat damage to a player, untap each creature you control. After this combat phase, there is an additional combat phase.
~ can't attack a player it has already attacked this turn.
*/

int card_prava_of_the_steel_legion(int player, int card, event_t event){
/* CARD_ID_PRAVA_OF_THE_STEEL_LEGION	22182 == 0x20129e6
Prava of the Steel Legion	|2|W
Legendary Creature - Cat Soldier 1/4
As long as it's your turn, creature tokens you control get +1/+4.
|3|W: Create a 1/1 |Swhite Soldier creature token.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affected_card_controller == player && current_turn == player && in_play(player, card) && ! is_humiliated(player, card, AL_STATIC) ){
		if( is_token(affected_card_controller, affected_card) ){
			if( event == EVENT_POWER )
				event_result++;
			if( event == EVENT_TOUGHNESS )
				event_result+=4;
		}
	}

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_ACTIVATE && current_turn != player && current_phase < PHASE_DECLARE_BLOCKERS )
		ai_modifier += 48;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		generate_token_by_id(player, card, CARD_ID_SOLDIER);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_XW(3, 1), 0, NULL, NULL);
}

int card_pride_of_the_perfect(int player, int card, event_t event){
/* CARD_ID_PRIDE_OF_THE_PERFECT	22183 == 0x20129eb
Pride of the Perfect	|3|B
Enchantment
Elves you control get +2/+0.
*/
	boost_creature_type(player, card, event, SUBTYPE_ELF, 2, 0, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	return global_enchantment(player, card, event);
}

int card_profane_transfusion(int player, int card, event_t event){
/* CARD_ID_PROFANE_TRANSFUSION	22184 == 0x20129f0
Profane Transfusion	|6|B|B|B
Sorcery
Two target players exchange life totals. You create an X/X colorless Horror artifact creature token, where X is the difference between those players' life totals.
*/

	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_NONE);
	td.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_CAN_CAST )
		if( would_validate_arbitrary_target(&td, player, -1) && would_validate_arbitrary_target(&td, 1-player, -1) )
			return basic_spell(player, card, event);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		instance->targets[0].player = player;
		instance->targets[0].card = instance->targets[1].card = -1;
		instance->targets[1].player = 1-player;
		instance->number_of_targets = 2;
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td, 1) ){
			if(!life_total_can_change(0) || !life_total_can_change(1))
				return 0;

			int diff = 0;
			if( life[1-player] > life[player] ){
				diff = life[1-player] - life[player];
			}
			else if( life[player] > life[1-player] )
					diff = life[player] - life[1-player];

			exchange_life_totals(player, 1-player);

			token_generation_t token;
			default_token_definition(player, card, CARD_ID_HORROR, &token);
			token.pow = token.tou = diff;
			token.color_forced = COLOR_TEST_COLORLESS;
			token.action = TOKEN_ACTION_CONVERT_INTO_ARTIFACT;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_promise_of_tomorrow(int player, int card, event_t event){
/* CARD_ID_PROMISE_OF_TOMORROW	22185 == 0x20129f5
Promise of Tomorrow	|2|W
Enchantment
Whenever a creature you control dies, exile it.
At the beginning of each end step, if you control no creatures, sacrifice ~ and return all cards exiled with it to the battlefield under your control.
*/
	if(event == EVENT_GRAVEYARD_FROM_PLAY && in_play(affected_card_controller, affected_card) ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) && affected_card_controller == player &&
			! is_token(affected_card_controller, affected_card) && !check_for_death_trigger_removal(affected_card_controller, affected_card) )
		{
			card_instance_t *dead = get_card_instance(affected_card_controller, affected_card);
			if( dead->kill_code > 0 && dead->kill_code != KILL_EXILE ){
				int owner = get_owner(affected_card_controller, affected_card);
				exiledby_remember(player, card, owner, get_original_internal_card_id(affected_card_controller, affected_card), NULL, NULL);
				dead->kill_code = KILL_EXILE;
			}
		}
	}

	if( eot_trigger(player, card, event) ){
		if( count_subtype(player, TYPE_CREATURE, -1) < 1 ){
			state_untargettable(player, card, 1); //To avoid unwanted bad interactions since we're sacrificing this after the actual effect
			int leg = 0;
			int idx = 0;
			int* loc;

			while ((loc = exiledby_find_any(player, card, &leg, &idx)) != NULL){
					int owner = (*loc & 0x80000000) ? 1 : 0;
					int iid = *loc & ~0x80000000;
					*loc = -1;
					int card_added = add_card_to_hand(player, iid);
					if( owner != player ){
						if( player == AI ){
							remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
						}
						else{
							add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
						}
					}
					put_into_play(player, card_added);
				//	if( owner != player ){
				///		create_targetted_legacy_effect(player, card, &empty, player, card_added);	// Why?
				//	}
			}
			kill_card(player, card, KILL_SACRIFICE);
		}
	}

	return global_enchantment(player, card, event);
}

int card_radiant_serra_archangel(int player, int card, event_t event){
/* CARD_ID_RADIANT_SERRA_ARCHANGEL	22186 == 0x20129fa
Radiant, Serra Archangel	|6|W
Legendary Creature - Angel 6/4
Flying
Tap another untapped creature you control with flying: ~ gains protection from the color of your choice until end of turn.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = td.allowed_controller = player;
	td.illegal_state = TARGET_STATE_TAPPED;
	td.required_abilities = KEYWORD_FLYING;
	td.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_NOT_ME_AS_TARGET | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_NOT_ME_AS_TARGET | GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td, "Select another untapped creature with flying to tap.");
		if( spell_fizzled != 1 ){
			tap_card(instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION )
		pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, select_a_protection(player), SP_KEYWORD_0);

	return 0;
}

int card_rakshasa_debaser(int player, int card, event_t event){
/* CARD_ID_RAKSHASA_DEBASER	22187 == 0x20129ff
Rakshasa Debaser	|4|B|B
Creature - Cat Demon 6/6
Whenever ~ attacks, put target creature card from defending player's graveyard onto the battlefield under your control.
Encore |6|B|B (|6|B|B, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		if( count_graveyard_by_type(1-player, TYPE_CREATURE) && ! graveyard_has_shroud(1-player) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");
			new_global_tutor(player, 1-player, TUTOR_FROM_GRAVE, TUTOR_PLAY, 1, AI_MAX_CMC, &test);
		}
	}

	return encore(player, card, event, CARD_ID_RAKSHASA_DEBASER, MANACOST_XB(6, 2));
}

int card_rebbec_architect_of_ascension(int player, int card, event_t event){
/* CARD_ID_REBBEC_ARCHITECT_OF_ASCENSION	22188 == 0x2012a04
Rebbec, Architect of Ascension	|3|W
Legendary Creature - Human Artificer 3/4
Artifacts you control have protection from each mana value among artifacts you control.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_ABILITIES && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT)  )
		special_abilities2(affected_card_controller, affected_card, event, SP_KEYWORD2_GRANTED_PROT_MISC);

	if( event == EVENT_PROT_MISC && affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_ARTIFACT) ){
		if( BYTE3(event_result) == IPF_QUERY )
			event_result |= 1;
		else{
			int amount = get_cmc(attacking_card_controller, attacking_card);
			int i;
			for(i=0; i<active_cards_count[player]; i++){
				if( in_play(player, i) && is_what(player, i, TYPE_ARTIFACT) && get_cmc(player, i) == amount ){
					event_result |= 1;
					break;
				}
			}
		}
	}
	return 0;
}

/* CARD_ID_REJUVENATING_SPRINGS	22189 == 0x2008a13 plain_mana_producer_tapped
Rejuvenating Springs	""
Land
~ enters the battlefield tapped unless you have two or more opponents.
|T: Add |G or |U.
*/

int card_reshape_the_earth(int player, int card, event_t event){
/* CARD_ID_RESHAPE_THE_EARTH	22190 == 0x2012a09
Reshape the Earth	|6|G|G|G
Sorcery
Search your library for up to ten land cards, put them onto the battlefield tapped, then shuffle.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
		test.qty = 10;
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY_TAPPED, 0, AI_MAX_VALUE, &test);
		kill_card(player, card, KILL_BURY);
	}

	return basic_spell(player, card, event);
}

int card_reyav_master_smith(int player, int card, event_t event){
/* CARD_ID_REYAV_MASTER_SMITH	22191 == 0x2012a0e
Reyav, Master Smith	|R|W
Legendary Creature - Dwarf Artificer 2/2
Whenever a creature you control that's enchanted or equipped attacks, that creature gains double strike until end of turn.
*/
	check_legend_rule(player, card, event);
	store_attackers(player, card, event, DAT_TRACK, player, -1, NULL);
	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY ) {
	  card_instance_t* instance = get_card_instance(player, card);
	  int amt = instance->info_slot;
	  unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
	  for (--amt; amt >= 0; --amt)
			if( is_enchanted(current_turn, attackers[amt]) || is_equipped(current_turn, attackers[amt]) )
				pump_ability_until_eot_no_repeat(player, card, current_turn, attackers[amt], KEYWORD_DOUBLE_STRIKE, SP_KEYWORD_0);
	}
	return 0;
}

int card_rock_token(int player, int card, event_t event){
/* CARD_ID_ROCK	22192 == 0x20127de
Rock	""(token)
Artifact - Equipment
Equipped creature has "|1, |T, Sacrifice ~: This creature deals 2 damage to any target."
Equip |1
*/
	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t *instance = get_card_instance(player, card);

	enum{
		CHOICE_EQUIP = 1,
		CHOICE_SAC_DAMAGE
	};

	if( event == EVENT_CAN_ACTIVATE ){
		if( is_equipping(player, card) ){
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			td.illegal_abilities = get_protections_from(p, c);
			if( granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0,
													&td, NULL) && can_sacrifice_this_as_cost(player, card) )
			{
				return 1;
			}
		}
		return basic_equipment(player, card, event, 1);
	}

    if( event == EVENT_ACTIVATE ){
		int abils[3] = {0, can_activate_basic_equipment(player, card, event, 1), 0};
		if( is_equipping(player, card) ){
			int p = instance->damage_target_player;
			int c = instance->damage_target_card;
			td.illegal_abilities = get_protections_from(p, c);
			if( granted_generic_activated_ability(player, card, p, c, EVENT_CAN_ACTIVATE, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST_X(1), 0,
													&td, NULL) && can_sacrifice_this_as_cost(player, card) )
			{
				abils[2] = 1;
			}
		}
		int choice = DIALOG(player, card, event, DLG_RANDOM,
							"Equip", abils[1], 5,
							"Sac & damage", abils[2], 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 1);
		}
		if( choice == CHOICE_SAC_DAMAGE ){
			if( is_equipping(player, card) ){
				int p = instance->damage_target_player;
				int c = instance->damage_target_card;
				td.illegal_abilities = get_protections_from(p, c);
				instance->targets[1].player = get_protections_from(p, c);
				if( granted_generic_activated_ability(player, card, p, c, event, GAA_UNTAPPED | GAA_CAN_TARGET,
															MANACOST_X(1), 0, &td, "TARGET_ANY"))
			    {
					kill_card(player, card, KILL_SACRIFICE);
			    }
			}
		}
	}

	if(event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_EQUIP ){
			return basic_equipment(player, card, event, 1);
		}
		if( instance->info_slot == CHOICE_SAC_DAMAGE ){
			td.illegal_abilities = instance->targets[1].player;
			if( valid_target(&td) ){
				damage_target0(player, card, 2);
			}
		}
	}

	return 0;
}

int card_rograkh_son_of_rohgahh(int player, int card, event_t event){
/* CARD_ID_ROGRAKH_SON_OF_ROHGAHH	22193 == 0x2012a13
Rograkh, Son of Rohgahh	|0
Legendary Creature - Kobold Warrior 0/1
First strike, menace, trample
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	menace(player, card, event);
	return 0;
}

int card_rootweaver_druid(int player, int card, event_t event){
/* CARD_ID_ROOTWEAVER_DRUID	22194 == 0x2012a18
Rootweaver Druid	|2|G
Creature - Elf Druid 2/1
When ~ enters the battlefield, each opponent may search their library for up to three basic land cards. They each put one of those cards onto the battlefield tapped under your control
	and the rest onto the battlefield tapped under their control. Then each player who searched their library this way shuffles.
*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
		test.qty = 3;
		new_global_tutor(1-player, 1-player, TUTOR_FROM_DECK, TUTOR_HAND_AND_MARK, 0, AI_MAX_VALUE, &test);
		int array[3];
		int ac=0;
		int i;
		for(i=0; i<active_cards_count[1-player]; i++){
			if( in_hand(1-player, i) && check_state(1-player, 1, STATE_TARGETTED) ){
				array[ac] = i;
				ac++;
			}
		}
		int selected = select_card_from_zone(1-player, 1-player, array, ac, 1, AI_MIN_VALUE, -1, &test);
		if( selected > -1 ){
			int iid = get_original_internal_card_id(1-player, selected);
			int owner = 1-player;
			obliterate_card(1-player, selected);
			int card_added = add_card_to_hand(player, iid);
			if( owner == AI )
				add_state(player, card_added, STATE_OWNED_BY_OPPONENT);
			else
				remove_state(player, card_added, STATE_OWNED_BY_OPPONENT);
			add_state(player, card_added, STATE_TAPPED);
			put_into_play(player, card_added);

		}
		for(i=active_cards_count[1-player]-1; i>-1; i--){
			if( in_hand(1-player, i) && check_state(1-player, 1, STATE_TARGETTED) ){
				add_state(1-player, i, STATE_TAPPED);
				remove_state(1-player, i, STATE_TARGETTED);
				put_into_play(1-player, i);
			}
		}
	}

	return 0;
}

static int sakashima_effect(int player, int card, event_t event){

	if( effect_follows_control_of_attachment(player, card, event) )
		return 0;

	card_instance_t* inst;
	if( event == EVENT_STATIC_EFFECTS && (inst = in_play(player, card)) && inst->damage_target_player > -1 ){
		int p = inst->damage_target_player;
		int c = inst->damage_target_card;
		if( p > -1 && c > -1 ){
			disable_legend_rule(player, card, event, p);
		}
	}

	return 0;
}
int card_sakashima_of_a_thousand_faces(int player, int card, event_t event){
/* CARD_ID_SAKASHIMA_OF_A_THOUSAND_FACES	22195 == 0x2012a1d
Sakashima of a Thousand Faces	|3|U
Legendary Creature - Human Rogue 3/1
You may have ~ enter the battlefield as a copy of another creature you control, except it has ~'s other abilities.
The "legend rule" doesn't apply to permanents you control.
Partner (You can have two commanders if both have partner.)
*/
	if( event == EVENT_STATIC_EFFECTS )
		disable_legend_rule(player, card, event, player);

	check_legend_rule(player, card, event);

	if( event == EVENT_CHANGE_TYPE && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == sakashima_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &sakashima_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}
	target_definition_t td;
	base_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = td.preferred_controller = player;
	enters_the_battlefield_as_copy_of_any(player, card, event, &td, "TARGET_CREATURE_YOU_CONTROL");

	return 0;
}

static const char* is_entered_the_battlefield_this_turn(int who_chooses, int player, int card, int source_player, int source_card){

	if( check_special_flags(player, card, SF_JUST_CAME_INTO_PLAY) )
		return NULL;

	return "must have entered the battlefield this turn.";
}
int card_sakashimas_protege(int player, int card, event_t event){
/* CARD_ID_SAKASHIMAS_PROTEGE	22196 == 0x2012a22
Sakashima's Protege	|4|U|U
Creature - Shapeshifter 3/1
Flash
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.)
You may have ~ enter the battlefield as a copy of any permanent that entered the battlefield this turn.
*/

	cascade(player, card, event);

	target_t tgt = { -1, -1 };
	if (event == EVENT_RESOLVE_SPELL)
	{
		target_definition_t td;
		base_target_definition(player, card, &td, TYPE_PERMANENT);
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(is_entered_the_battlefield_this_turn);
    card_instance_t *instance = get_card_instance(player, card);
		instance->state |= STATE_OUBLIETTED;
		int ok = new_pick_target(&td, "Select any permanent that entered the battlefield this turn.", 0, GS_LITERAL_PROMPT);
		instance->state &= ~STATE_OUBLIETTED;
		if (ok)
		{
		  instance->number_of_targets = 0;
		  if (!(instance->targets[0].card == card && instance->targets[0].player == player))	// didn't pick self
			tgt = instance->targets[0];	// struct copy
		}
		else
			cancel = 0;
	}

	enters_the_battlefield_as_copy_of(player, card, event, tgt.player, tgt.card);

	return flash(player, card, event);
}

static int test_exclude_this_creature(int iid, intptr_t val, int player, int card){
  return !(card == LOWORD(val) && player == HIWORD(val));
}
int card_sakashimas_will(int player, int card, event_t event){
/* CARD_ID_SAKASHIMAS_WILL	22197 == 0x2012a27
Sakashima's Will	|3|U
Sorcery
Choose one. If you control a commander as you cast this spell, you may choose both.
* Target opponent chooses a creature they control. You gain control of it.
* Choose a creature you control. Each other creature you control becomes a copy of that creature until end of turn.
*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_CREATURE);
	td2.allowed_controller = td2.preferred_controller = 1-player;
	td2.who_chooses = 1-player;
	td2.illegal_abilities = 0;
	td2.allow_cancel = 0;

	target_definition_t td3;
	default_target_definition(player, card, &td3, TYPE_CREATURE);
	td3.allowed_controller = td3.preferred_controller = player;
	td3.illegal_abilities = 0;
	td3.allow_cancel = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST )
		return basic_spell(player, card, event);


	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->info_slot = instance->number_of_targets = 0;
		int abils[3] = {would_validate_arbitrary_target(&td, 1-player, -1), 1, 0};
		abils[2] = abils[0] && abils[1] && liutenant(player);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_MODE,
						"Steal a creature", abils[0], 20,
						"Mass copy", abils[1], 10,
						"Do both", abils[2], 30);
		if( ! choice  ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice & 1 ){
			instance->targets[0].player = 1-player;
			instance->targets[0].card = -1;
			instance->number_of_targets = 1;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int choice = instance->mode;
		if( choice & 1 ){
			if( valid_target(&td) && can_target(&td2) ){
				new_pick_target(&td2, "Select a creature you control.", 1, GS_LITERAL_PROMPT);
				gain_control(player, card, instance->targets[1].player, instance->targets[1].card);
			}
		}
		if( choice & 2 ){
			if( can_target(&td3) ){
				new_pick_target(&td3, "Select a creature you control.", 2, GS_LITERAL_PROMPT);

				test_definition_t test;
				new_default_test_definition(&test, TYPE_CREATURE, "");
				test.special_selection_function = &test_exclude_this_creature;
				test.value_for_special_selection_function = (instance->targets[0].card & 0xFFFF) | ((instance->targets[0].player & 0xFFFF) << 16);

				shapeshift_all(player, card, player, &test, instance->targets[2].player, instance->targets[2].card, SHAPESHIFT_UNTIL_EOT);

			}
		}
		kill_card(player, card, KILL_BURY);
	}

	return 0;
}

int card_salamander_warrior(int player, int card, event_t event){ // CARD_ID_SALAMANDER_WARRIOR == 0x2012a2c
	return generic_token(player, card, event);
}

int card_sengir_the_dark_baron(int player, int card, event_t event){
/* CARD_ID_SENGIR_THE_DARK_BARON	22199 == 0x2012a31
Sengir, the Dark Baron	|4|B|B
Legendary Creature - Vampire Noble 4/4
Flying
Whenever another creature dies, put two +1/+1 counters on ~.
Whenever another player loses the game, you gain life equal to that player's life total as the turn began.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	when_another_permanent_dies_add_counters_on_this(player, card, event, TYPE_CREATURE, COUNTER_P1_P1, 2);

// The other triggered ability obviously won't be coded as we're stuck in 1 vs 1 mode.

	return 0;
}

int card_seraphic_greatsword(int player, int card, event_t event){
/* CARD_ID_SERAPHIC_GREATSWORD	22200 == 0x2012a36
Seraphic Greatsword	|1|W
Artifact - Equipment
Equipped creature gets +2/+2.
Whenever equipped creature attacks the player with the most life or tied for most life, create a 4/4 |Swhite Angel creature token with flying that's tapped and attacking that player.
Equip |4
*/

	PARAM_CHECK();
	card_instance_t* instance = is_equipping(player, card);
	if(!instance)
		return vanilla_equipment(player, card, event, 4, 2, 2, KEYWORD_0, SP_KEYWORD_0);
	store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_ATTACKS_PLAYER, instance->damage_target_player, instance->damage_target_card, NULL);
	dat_ability(player, card, event, DAT_DONT_REPORT_VALUE, 1);
	if ( event == EVENT_DAT_ABILITY ) {
		if( life[1-current_turn] >= life[current_turn] ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ANGEL, &token);
			token.action = TOKEN_ACTION_ATTACKING | TOKEN_ACTION_SKIP_ATTACK_CHECK;
			generate_token(&token);
		}
	}

	return vanilla_equipment(player, card, event, 4, 2, 2, KEYWORD_0, SP_KEYWORD_0);
}

int card_siani_eye_of_the_storm(int player, int card, event_t event){
/* CARD_ID_SIANI_EYE_OF_THE_STORM	22201 == 0x2012a3b
Siani, Eye of the Storm	|3|U
Legendary Creature - Djinn Monk 3/2
Flying
Whenever ~ attacks, scry X, where X is the number of attacking creatures with flying.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int amount = 0;
		int i;
		for(i=0; i<active_cards_count[player]; i++)
			if( in_play(player, i) && is_attacking(player, i) && check_for_ability(player, i, KEYWORD_FLYING) )
				amount++;
		scry(player, amount);
	}

	return 0;
}

static int is_not_commander(int iid, intptr_t val, int player, int card){
  return ! check_special_flags2(player, card, SF2_COMMANDER);
}
int card_slash_the_ranks(int player, int card, event_t event){
/* CARD_ID_SLASH_THE_RANKS	22202 == 0x2012a40
Slash the Ranks	|3|W|W
Sorcery
Destroy all creatures and planeswalkers except for commanders.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
		this_test.special_selection_function = &is_not_commander;
		new_manipulate_all(player, card, ANYBODY, &this_test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

static void slurrk_trigger(int player, int card){
	int c;
	for (c = 0; c < active_cards_count[player]; ++c){
		if ( in_play(player, c) && is_what(player, c, TYPE_CREATURE) && count_1_1_counters(player, c) > 0){
			add_1_1_counter(player, card, player, c);
		}
	}
}
static int slurrk_effect(int player, int card, event_t event){

	//In case something is copying Slurrk and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_SLURRK_ALL_INGESTING ){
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
				if( count_1_1_counters(affected_card_controller, affected_card) )
					count_for_gfp_ability(player, card, event, ANYBODY, TYPE_CREATURE, NULL);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int num = MAX(0, BYTE0(result));
		for (; num > 0; --num){
			slurrk_trigger(player, card);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_slurrk_all_ingesting(int player, int card, event_t event){
/* CARD_ID_SLURRK_ALL_INGESTING	22203 == 0x2012a45
Slurrk, All-Ingesting	|5|G
Legendary Creature - Ooze 0/0
~ enters the battlefield with five +1/+1 counters on it.
Whenever ~ or another creature you control dies, if it had a +1/+1 counter on it, put a +1/+1 counter on each creature you control that has a +1/+1 counter on it.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == slurrk_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &slurrk_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		if( count_1_1_counters(affected_card_controller, affected_card) )
			count_for_gfp_ability(player, card, event, player, TYPE_CREATURE, NULL);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( result ){
			int num = BYTE0(result);
			for (; num > 0; --num){
				slurrk_trigger(player, card);
			}
		}
	}

	enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, 5);

	return 0;
}

int card_soul_of_eternity(int player, int card, event_t event){
/* CARD_ID_SOUL_OF_ETERNITY	22204 == 0x2012a4a
Soul of Eternity	|5|W|W
Creature - Avatar 100/100
~'s power and toughness are each equal to your life total.
Encore |7|W|W (|7|W|W, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) )
		set_base_pt(life[player]);

	return encore(player, card, event, CARD_ID_SOUL_OF_ETERNITY,MANACOST_XW(7, 2));
}

int card_soulfire_eruption(int player, int card, event_t event){
/* CARD_ID_SOULFIRE_ERUPTION	22205 == 0x2012a4f
Soulfire Eruption	|6|R|R|R
Sorcery
Choose any number of target creatures, planeswalkers, and/or players. For each of them, exile the top card of your library, then ~ deals damage equal to that card's mana value
	to that permanent or player. You may play the exiled cards until the end of your next turn.
*/

	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 3;

	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t *instance = get_card_instance(player, card);
		int i;
		for(i=0; i<instance->number_of_targets; i++)
			if( validate_target(player, card, &td, i) && deck_ptr[player][0] != -1 ){
				int dmg = get_cmc_by_internal_id(deck_ptr[player][0]);
				damage_creature(instance->targets[i].player, instance->targets[i].card, dmg, player, card);
				exile_top_x_card_you_may_play_them(player, card, 1, NULL, player, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);
			}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT | GS_OPTIONAL_TARGET, &td, "Select target creatures, planeswalkers, and/or players.", 10, NULL);
}

/* CARD_ID_SPECTATOR_SEATING	22206 == 0x2008a13 plain_mana_producer_tapped
Spectator Seating	""
Land
~ enters the battlefield tapped unless you have two or more opponents.
|T: Add |R or |W.
*/

/* CARD_ID_SPHINX_OF_THE_SECOND_SUN	22207
Sphinx of the Second Sun	|6|U|U
Creature - Sphinx 6/6
Flying
At the beginning of your postcombat main phase, there is an additional beginning phase after this phase. (The beginning phase includes the untap, upkeep, and draw steps.)
*/

int card_staunch_throneguard(int player, int card, event_t event){
/* CARD_ID_STAUNCH_THRONEGUARD	22208 == 0x2012a54
Staunch Throneguard	|5
Artifact Creature - Construct 2/5
Vigilance
When ~ enters the battlefield, you become the monarch.
*/
	vigilance(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		you_become_the_monarch(player);
	}

	return 0;
}

static const char* me_or_commander(int who_chooses, int player, int card, int targeting_player, int targeting_card){

	if( check_special_flags2(player, card, SF2_COMMANDER) )
		return NULL;
	if( player == targeting_player && card == targeting_card )
		return NULL;

	return "must be Stumpsquall Hydra or a Commander.";
}
int card_stumpsquall_hydra(int player, int card, event_t event){
/* CARD_ID_STUMPSQUALL_HYDRA	22209 == 0x2012a59
Stumpsquall Hydra	|X|G|G|G
Creature - Hydra 1/1
When ~ enters the battlefield, distribute X +1/+1 counters among it and any number of commanders.
*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) && ! is_token(player, card) ){
		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
	}

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance(player, card);

		int amount = instance->info_slot;

		if( amount ){
			target_definition_t td;
			default_target_definition(player, card, &td, TYPE_PERMANENT);
			td.preferred_controller = player;
			td.illegal_abilities = 0;
			td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
      td.extra = target_predicate_extra(me_or_commander);
      td.allow_cancel = 2;

			int added = 0;
			int i;
			for(i=0; i<amount; i++){
				char buffer[100];
				scnprintf(buffer, 100, "Select Stumpsquall Hydra or a Commaner (counter %d of %d)", i+1, amount);
				if( can_target(&td) && new_pick_target(&td, buffer, 0, GS_LITERAL_PROMPT) ){
					add_1_1_counter(player, card, instance->targets[0].player, instance->targets[0].card);
					added++;
				}
				else
					break;
			}

			if( added < amount )
				add_1_1_counters(player, card, player, card, amount-added);

			instance->number_of_targets = 0;
		}
	}

	return 0;
}

int card_sweet_gum_recluse(int player, int card, event_t event){
/* CARD_ID_SWEET_GUM_RECLUSE	22210 == 0x2012a5e
Sweet-Gum Recluse	|4|G|G
Creature - Spider 0/3
Flash
Cascade
Reach
When ~ enters the battlefield, put three +1/+1 counters on each of any number of target creatures that entered the battlefield this turn.
*/
	cascade(player, card, event);

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION;
    td.extra = target_predicate_extra(is_entered_the_battlefield_this_turn);
    card_instance_t *instance = get_card_instance(player, card);

		while( instance->number_of_targets < 10 && can_target(&td) && new_pick_target(&td, "Select a creature that entered the battlefield this turn.", -1, GS_LITERAL_PROMPT) ){
				int pos = instance->number_of_targets-1;
				state_untargettable(instance->targets[pos].player, instance->targets[pos].card, 1);
		}
		int i;
		for(i=0; i<instance->number_of_targets; i++){
			state_untargettable(instance->targets[i].player, instance->targets[i].card, 0);
			add_1_1_counters(player, card, instance->targets[i].player, instance->targets[i].card, 3);
		}

		instance->number_of_targets = 0;
	}

	return flash(player, card, event);
}

int card_szats_will(int player, int card, event_t event){
/* CARD_ID_SZATS_WILL	22211 == 0x2012a63
Szat's Will	|4|B
Instant
Choose one. If you control a commander as you cast this spell, you may choose both.
* Each opponent sacrifices a creature they control with the greatest power.
* Exile all opponents' graveyards, then create X 0/1 |Sblack Thrull creature tokens, where X is the greatest power among creature cards exiled this way.
*/
	if( event == EVENT_RESOLVE_SPELL ){
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
						"Sacrifice", 1, 20,
						"Exile graveyards", 1, 10,
						"Do both", liutenant(player), 20);
		if( choice & 1 )
			player_sacrifices_the_creature_with_highest_power(player, card, 1-player);
		if( choice & 2 ){
			int i, max_pow = 0;
			const int *grave = get_grave(1-player);
			for( i=0;i<500 && grave[i] != -1;i++ ){
				int iid = get_grave(1-player)[i];
				int pow = cards_data[iid].power;
				if( pow > max_pow )
					max_pow = pow;
			}
			rfg_whole_graveyard(1-player);
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_THRULL, &token);
			token.pow = 0;
			token.tou = 1;
			token.color_forced = COLOR_TEST_BLACK;
			token.qty = max_pow;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_tevesh_szat_doom_of_fools(int player, int card, event_t event){
/* CARD_ID_TEVESH_SZAT_DOOM_OF_FOOLS	22212 == 0x2012a68
Tevesh Szat, Doom of Fools	|4|B
Legendary Planeswalker - Szat (4)
+2: Create two 0/1 |Sblack Thrull creature tokens.
+1: You may sacrifice another creature or planeswalker. If you do, draw two cards, then draw another card if the sacrificed permanent was a commander.
-10: Gain control of all commanders. Put all commanders from the command zone onto the battlefield under your control.
~ can be your commander.
Partner
*/
	check_legend_rule(player, card, event);

	if (IS_GAA_EVENT(event))
	{
		card_instance_t* instance = get_card_instance(player, card);

		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE | TYPE_ARTIFACT);
		td.allowed_controller = td.preferred_controller = player;
		td.illegal_abilities = 0;

		enum
		{
			CHOICE_TOKEN = 1,
			CHOICE_SAC_DRAW,
			CHOICE_STEAL_COMMANDERS
		};

		if( event == EVENT_ACTIVATE ){
			instance->number_of_targets = instance->mode = 0;

			int priority_sac_draw = target_available(player, card, &td) * 5;
			priority_sac_draw += (7-hand_count[player])*5;

			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER, DLG_MODE,
								"Create two 0/1 black Thrulls", 1, 10, 2,
								"Sac & draw", 1, priority_sac_draw, 1,
								"Steal all Commanders", 100, 10, -10);
			if( ! choice ){
				cancel = 1;
				return 0;
			}

		}

		if( event == EVENT_RESOLVE_ACTIVATION ){
			int choice = instance->mode;
			switch (choice)
			{
				case CHOICE_TOKEN:
				{
					token_generation_t token;
					default_token_definition(player, card, CARD_ID_THRULL, &token);
					token.pow = 0;
					token.tou = 1;
					token.color_forced = COLOR_TEST_BLACK;
					token.qty = 2;
					generate_token(&token);
					break;
				}

				case CHOICE_SAC_DRAW:
				{
					test_definition_t test;
					new_default_test_definition(&test, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER, "Select a creature or a planeswalker to sacrifice.");
					int sac = new_sacrifice(player, card, player, SAC_JUST_MARK | SAC_RETURN_CHOICE, &test);
					if( sac ){
						int ctd = 2;
						if( check_special_flags2(BYTE2(sac), BYTE3(sac), SF2_COMMANDER) )
							ctd++;
						kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
						draw_cards(player, ctd);
					}
					break;
				}

				case CHOICE_STEAL_COMMANDERS:
				{
					// Gain control of all commanders.
					int c, rv[3];
					memset(rv, -1, sizeof(rv));
					for(c=0; c<active_cards_count[1-player]; c++)
						if( in_play(1-player, c) && is_what(1-player, c, TYPE_PERMANENT) && check_special_flags2(1-player, c, SF2_COMMANDER) ){
							gain_control(player, card, 1-player, c);
						}

					// Put all commanders from the command zone onto the battlefield under your control.
					int p,i;
					for(p=0; p<2; p++){
						int result = put_all_commanders_from_command_zone_to(p, TUTOR_PLAY, rv);
						if( result > -1 && p == 1-player){
							for(i=1;i<=2;i++){
								if( rv[i] > -1 )
									gain_control(player, card, 1-player, rv[i]);
							}
						}
					}
				}
			}
		}
	}

	return planeswalker(player, card, event, 4);
}

int card_thalisse_reverent_medium(int player, int card, event_t event){
/* CARD_ID_THALISSE_REVERENT_MEDIUM	22213 == 0x2012a6d
Thalisse, Reverent Medium	|3|W|B
Legendary Creature - Human Cleric 3/4
At the beginning of each end step, create X 1/1 |Swhite Spirit creature tokens with flying, where X is the number of tokens you created this turn.
*/
	check_legend_rule(player, card, event);

	if( eot_trigger(player, card, event) && get_trap_condition(player, TRAP_TOKENS_CREATED) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.pow = token.tou = 1;
		token.color_forced = COLOR_TEST_WHITE;
		token.key_plus = KEYWORD_FLYING;
		token.qty = get_trap_condition(player, TRAP_TOKENS_CREATED);
		generate_token(&token);
	}
	return 0;
}

int card_the_prismatic_piper(int player, int card, event_t event){
/* CARD_ID_THE_PRISMATIC_PIPER	22214
The Prismatic Piper	|5
Legendary Creature - Shapeshifter 3/3
If ~ is your commander, choose a color before the game begins. ~ is the chosen color.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);
	if( event == EVENT_SET_COLOR && affect_me(player, card) ){
		DECL_INST();
		int color;
		if( !(color = inst_info(inst, CARD_ID_THE_PRISMATIC_PIPER).data2) ){
			int owner = get_owner(player, card), edh_card = locate_edh_card(owner);
			if( edh_card != -1 ){
				color = get_card_instance(owner, edh_card)->targets[6].card;
				set_inst_info(inst, CARD_ID_THE_PRISMATIC_PIPER, 0, color);
			}
			else{
				set_inst_info(inst, CARD_ID_THE_PRISMATIC_PIPER, 0, 0x800);
			}
		}
		event_result |= (color & COLOR_TEST_ANY_COLORED);
	}

	return 0;
}

/* CARD_ID_TIMELY_WARD	22215
Timely Ward	|2|W
Enchantment - Aura
You may cast this spell as though it had flash if it targets a commander.
Enchant creature
Enchanted creature has indestructible.
*/

int card_toggo_goblin_weaponsmith(int player, int card, event_t event){
/* CARD_ID_TOGGO_GOBLIN_WEAPONSMITH	22216 == 0x2012a72
Toggo, Goblin Weaponsmith	|2|R
Legendary Creature - Goblin Artificer 2/2
Whenever a land enters the battlefield under your control, create a colorless Equipment artifact token named Rock with "Equipped creature has '|1, |T, Sacrifice Rock: This creature deals 2 damage to any target'" and equip |1.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	landfall_mode(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		generate_token_by_id(player, card, CARD_ID_ROCK);
	}

	return 0;
}

int card_tormod_the_desecrator(int player, int card, event_t event){
/* CARD_ID_TORMOD_THE_DESECRATOR	22217 == 0x2012a77
Tormod, the Desecrator	|3|B
Legendary Creature - Zombie Wizard 4/2
Whenever one or more cards leave your graveyard, create a tapped 2/2 |Sblack Zombie creature token.
Partner (You can have two commanders if both have partner.)
*/
	check_legend_rule(player, card, event);

	if( event == EVENT_REMOVED_FROM_GRAVEYARD && affected_card_controller == player ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
		token.action = TOKEN_ACTION_TAPPED;
		generate_token(&token);
	}

	return 0;
}

/* CARD_ID_TRAINING_CENTER	22218 == 0x2008a13 plain_mana_producer_tapped
Training Center	""
Land
~ enters the battlefield tapped unless you have two or more opponents.
|T: Add |U or |R.
*/

int card_trench_behemoth(int player, int card, event_t event){
/* CARD_ID_TRENCH_BEHEMOTH	22219 == 0x2012a7c
Trench Behemoth	|5|U|U
Creature - Kraken 7/7
Return a land you control to its owner's hand: Untap ~. It gains hexproof until end of turn.
Whenever a land enters the battlefield under your control, target creature an opponent controls attacks during its controller's next combat phase if able.
*/
	landfall_mode(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		td.allowed_controller = td.preferred_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select target creature controlled by opponent.", 0, GS_LITERAL_PROMPT) )
			create_targetted_legacy_effect(player, card, &effect_must_attack_on_next_combat, instance->targets[0].player, instance->targets[0].card);
		instance->number_of_targets = 0;
	}

	if( ! IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_LAND);
	td2.allowed_controller = td2.preferred_controller = player;
	td2.illegal_abilities = 0;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST0, 0, &td2, NULL);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST0, 0, &td2, "Select a land you control.");
		if( spell_fizzled != 1 ){
			bounce_permanent(instance->targets[0].player, instance->targets[0].card);
			instance->number_of_targets = 0;
			if( is_target(player, card, 1-player) )
				ai_modifier += 48;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		untap_card(instance->parent_controller, instance->parent_card);
		pump_ability_until_eot_no_repeat(player, card, instance->parent_controller, instance->parent_card, KEYWORD_0, SP_KEYWORD_HEXPROOF);
	}

	return 0;
}

int card_triumphant_reckoning(int player, int card, event_t event){
/* CARD_ID_TRIUMPHANT_RECKONING	22220 == 0x2012a81
Triumphant Reckoning	|6|W|W|W
Sorcery
Return all artifact, enchantment, and planeswalker cards from your graveyard to the battlefield.
*/
	if(event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ARTIFACT | TYPE_ENCHANTMENT | TARGET_TYPE_PLANESWALKER);
		new_reanimate_all(player, card, player, &test, REANIMATE_DEFAULT);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_trove_tracker(int player, int card, event_t event){
/* CARD_ID_TROVE_TRACKER	22221 == 0x2012a86
Trove Tracker	|2|U
Creature - Human Pirate 2/2
When ~ dies, draw a card.
Encore |5|U|U (|5|U|U, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		draw_a_card(player);
	}

	return encore(player, card, event, CARD_ID_TROVE_TRACKER, MANACOST_XU(5, 2));
}

int card_tuya_bearclaw(int player, int card, event_t event){
/* CARD_ID_TUYA_BEARCLAW	22222 == 0x2012a8b
Tuya Bearclaw	|1|R|G
Legendary Creature - Human Warrior 2/2
Whenever ~ attacks, it gets +X/+X until end of turn, where X is the greatest power among other creatures you control.
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.not_me = 1;
		int max_pow = check_battlefield_for_special_card(player, card, player, CBFSC_GET_MAX_POW, &this_test);
		pump_until_eot(player, card, player, card, max_pow, max_pow);
	}

	return 0;
}

/* CARD_ID_UNDERGROWTH_STADIUM	22223 == 0x2008a13 plain_mana_producer_tapped
Undergrowth Stadium	""
Land
~ enters the battlefield tapped unless you have two or more opponents.
|T: Add |B or |G.
*/

/* CARD_ID_VAULT_OF_CHAMPIONS	22224 == 0x2008a13 plain_mana_producer_tapped
Vault of Champions	""
Land
~ enters the battlefield tapped unless you have two or more opponents.
|T: Add |W or |B.
*/

int card_volcanic_torrent(int player, int card, event_t event){
/* CARD_ID_VOLCANIC_TORRENT	22225 == 0x2012a90
Volcanic Torrent	|4|R
Sorcery
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost.
	Put the exiled cards on the bottom of your library in a random order.) ~ deals X damage to each creature and planeswalker your opponents control, where X is the number of spells
	you've cast this turn.
*/
	cascade(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		int amount = get_specific_storm_count(player);
		new_damage_all(player, card, 1-player, amount, NDA_ALL_CREATURES | NDA_ALL_PWS, NULL);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_vow_of_torment(int player, int card, event_t event){
/* CARD_ID_VOW_OF_TORMENT	22226 == 0x2012a95
Vow of Torment	|2|B
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2, has menace, and can't attack you or planeswalkers you control. (It can't be blocked except by two or more creatures.)
*/
	return vow(player, card, event, 2, 2, KEYWORD_0, SP_KEYWORD_MENACE);
}

int card_war_room(int player, int card, event_t event){
/* CARD_ID_WAR_ROOM	22227 == 0x2012a9a
War Room	""
Land
|T: Add |C.
|3, |T, Pay life equal to the number of colors in your commanders' color identity: Draw a card.
*/
	if( ! IS_GAA_EVENT(event) ){
		return mana_producer(player, card, event);
	}

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_ACTIVATE ){
		if( generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(4), real_count_colors(get_color_identity_of_commander(player, 3)), NULL, NULL) ){
			return 1;
		}
		return mana_producer(player, card, event);
	}

	if( event == EVENT_ACTIVATE ){
		int amount = real_count_colors(get_color_identity_of_commander(player, 3));
		int ai_choice = instance->mode = 0;
		if( ! paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(4), amount, NULL, NULL) ){
			ai_choice = 1;
		}
		int choice = 0;
		if( ai_choice == 1 ){
			choice = do_dialog(player, player, card, -1, -1, " Produce mana\n Draw a card and lose life\n Cancel", ai_choice);
		}
		if( (life[player]-= amount > 5) && IS_AI(player) )
			choice = 0;

		if( choice == 0){
			return mana_producer(player, card, event);
		}
		else if( choice == 1 ){
				add_state(player, card, STATE_TAPPED);
				generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(3), amount, NULL, NULL);
				if( spell_fizzled != 1 ){
					instance->mode = 1;
				}
				else{
					remove_state(player, card, STATE_TAPPED);
				}
		}
		else{
			spell_fizzled = 1;
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->mode > 0 ){
			draw_a_card(player);
		}
	}

	return 0;
}

int card_wheel_of_misfortune(int player, int card, event_t event){
/* CARD_ID_WHEEL_OF_MISFORTUNE	22228 == 0x2012a9f
Wheel of Misfortune	|2|R
Sorcery
Each player secretly chooses a number 0 or greater, then all players reveal those numbers simultaneously and determine the highest and lowest numbers revealed this way.
	~ deals damage equal to the highest number to each player who chose that number. Each player who didn't choose the lowest number discards their hand, then draws seven cards.
*/

	if( event == EVENT_RESOLVE_SPELL ){
		int number[2] = {-1};
		number[AI] = life[AI] > 6 ? internal_rand(life[AI]-6) : 1;
		while( number[HUMAN] < 0 )
				number[HUMAN] = choose_a_number(HUMAN, "Choose a number 0 or greater", 1);
		char buffer[100];
		scnprintf(buffer, 100, "Opponent chosen: %d", number[AI]);
		do_dialog(HUMAN, player, card, -1, -1, buffer, 0);
		if( number[player] > number[1-player] ){
			damage_player(player, number[player], player, card);
			new_discard_all(player, player);
			draw_cards(player, 7);
		}
		else if( number[1-player] > number[player] ){
			damage_player(1-player, number[1-player], player, card);
			new_discard_all(1-player, player);
			draw_cards(1-player, 7);
		}
		else{
			APNAP(p,{
						damage_player(p, number[p], player, card);
						new_discard_all(p, player);
						draw_cards(p, 7);
			};);
		}
		kill_card(player, card, KILL_BURY);
	}

	return basic_spell(player, card, event);
}

int card_wrong_turn(int player, int card, event_t event){
/* CARD_ID_WRONG_TURN	22229 == 0x2012aa4
Wrong Turn	|2|U
Instant
Target opponent gains control of target creature. (If an attacking or blocking creature changes controllers, it's removed from combat.)
*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.preferred_controller = player;

	target_definition_t td2;
	default_target_definition(player, card, &td2, TYPE_NONE);
	td2.zone = TARGET_ZONE_PLAYERS;
	td2.allowed_controller = 1-player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_CAST && would_validate_arbitrary_target(&td2, 1-player, -1) )
		return generic_spell(player, card, event, GS_CAN_TARGET, &td, NULL, 1, NULL);

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
		if( spell_fizzled != 1 ){
			instance->targets[1].player = 1-player;
			instance->targets[1].card = -1;
			instance->number_of_targets++;
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( validate_target(player, card, &td, 0) && validate_target(player, card, &td2, 1) ){
			gain_control_permanently(instance->targets[1].player, instance->targets[0].player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

int card_wyleth_soul_of_steel(int player, int card, event_t event){
/* CARD_ID_WYLETH_SOUL_OF_STEEL	22230 == 0x2012aa9
Wyleth, Soul of Steel	|1|R|W
Legendary Creature - Human Warrior 2/2
Trample
Whenever ~ attacks, draw a card for each Aura and Equipment attached to it.
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		int amount = count_auras_enchanting_me(player, card);
		amount += equipments_attached_to_me(player, card, EATM_REPORT_TOTAL);
		draw_cards(player, amount);
	}

	return 0;
}

int card_yurlok_of_scorch_thrash(int player, int card, event_t event){
/* CARD_ID_YURLOK_OF_SCORCH_THRASH	22231 == 0x2012aae
Yurlok of Scorch Thrash	|1|B|R|G
Legendary Creature - Viashino Shaman 4/4
Vigilance
A player losing unspent mana causes that player to lose that much life.
|1, |T: Each player adds |B|R|G.
*/
	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if (event == EVENT_MANA_POOL_DRAINING && !is_humiliated(player, card, AL_STATIC)){
		APNAP(p,{
					int clr;
					int dmg = 0;
					for (clr = COLOR_COLORLESS; clr <= COLOR_WHITE; ++clr){
						dmg += mana_pool[p][clr];
					}
					dmg += mana_pool[p][COLOR_ARTIFACT];
					lose_life(p, dmg);
				}
		);
	}

	if( event == EVENT_CAN_ACTIVATE )
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_MANA_ABILITY, MANACOST_X(1), 0, NULL, NULL);

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_UNTAPPED, MANACOST_X(1), 0, NULL, NULL);
		if( spell_fizzled != 1 ){
			produce_mana_multi(player, MANACOST_BRG(1, 1, 1));
			produce_mana_multi(1-player, MANACOST_BRG(1, 1, 1));	// should really update tapped_for_mana_color, but adding to both players' pools probably messes with something that checks that
		}
	}

	return 0;
}

int card_zara_renegade_recruiter(int player, int card, event_t event){
/* CARD_ID_ZARA_RENEGADE_RECRUITER	22232 == 0x2012ab3
Zara, Renegade Recruiter	|3|U|R
Legendary Creature - Human Pirate 4/3
Flying
Whenever ~ attacks, look at defending player's hand. You may put a creature card from it onto the battlefield under your control tapped and attacking that player or a planeswalker they control.
	Return that creature to its owner's hand at the beginning of the next end step.
*/
	check_legend_rule(player, card, event);

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY ) {
		if( hand_count[1-player] ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a creature card.");
			int result = new_global_tutor(player, 1-player, TUTOR_FROM_HAND, TUTOR_PLAY_ATTACKING, 0, AI_MAX_CMC, &test);
			if( result > -1 ){
				create_targetted_legacy_effect(player, card, &bounce_at_eot, player, result);
			}
		}
	}

	return 0;
}
