#include "manalink.h"
	//functions
static int biomancers_familiar_legacy(int player, int card, event_t event){
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);
	return 0;
}

static int can_adapt(int player, int card, int consume){
	int allowed = count_counters(player, card, COUNTER_P1_P1) == 0;
	// Each Familiar permission applies to the next adaptation, even across controllers.
	for( int p = 0; p < 2; ++p ){
		for( int c = 0; c < active_cards_count[p]; ++c ){
			card_instance_t* inst = in_play(p, c);
			if( inst && inst->internal_card_id == LEGACY_EFFECT_CUSTOM && inst->info_slot_fn == biomancers_familiar_legacy
				&& inst->damage_target_player == player && inst->damage_target_card == card ){
				if( !consume ){
					return 1;
				}
				allowed = 1;
				kill_card(p, c, KILL_EXILE);
			}
		}
	}
	return allowed;
}

int adapt(int player, int card, event_t event, int number, int cl, int b, int u, int g, int r, int w){
	if( event == EVENT_CAN_ACTIVATE && player == AI){
		if( !can_adapt(player, card, 0) || has_activation_on_stack(player, card) ){
			ai_modifier -= 99;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int p = get_card_instance(player, card)->parent_controller, c = get_card_instance(player, card)->parent_card;
		if( can_adapt(p, c, 1) ){
			add_counters(p, c, p, c, COUNTER_P1_P1, number);
		}
	}

	if((event == EVENT_POW_BOOST || event == EVENT_TOU_BOOST)
	   && can_adapt(player, card, 0)
	   && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, cl, b, u, g, r, w, 0, NULL, NULL)){
		return number;
	}

	return generic_activated_ability(player, card, event, 0, cl, b, u, g, r, w, 0, NULL, NULL);
}

static void afterlife(int player, int card, event_t event, int qty){
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SPIRIT, &token);
		token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_BLACK;
		token.no_sleight = 1;
		token.key_plus = KEYWORD_FLYING;
		token.qty = qty;
		generate_token(&token);
	}
}

void riot(int player, int card, event_t event){
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
							"+1/+1 counter", 1, 5,
							"Haste", 1, 5);
		if( choice == 1 )
			add_1_1_counter(player, card, player, card);
		if( choice == 2 ){
			int legacy = pump_ability_until_eot_no_repeat(player, card, player, card, KEYWORD_0, SP_KEYWORD_HASTE | SP_KEYWORD_DOES_NOT_END_AT_EOT);
			if( legacy != -1 )
				get_card_instance(player, legacy)->token_status |= STATUS_INVISIBLE_FX;
			card_instance_t* instance = get_card_instance(player, card);
			if( !(is_humiliated(player, card, AL_KEY)) )
				instance->state &= ~STATE_SUMMON_SICK;
		}
	}
	return;
}

static void cmc_mod_for_spectacle(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white){
  if (event == EVENT_MODIFY_COST)
	{
	  card_instance_t* instance = get_card_instance(player, card);
		int c1 = get_updated_casting_cost(player, card, -1, event, colorless);
	  if (has_mana_multi(player, c1, black, blue, green, red, white)
		  && get_trap_condition(1-player, TRAP_LIFE_LOST))
		{
		  instance->info_slot = 1;
		  null_casting_cost(player, card);
		}
	  else
		instance->info_slot = 0;
	}
}
static int pay_spectacle(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white){
	card_instance_t *instance = get_card_instance(player, card);
	if( ! played_for_free(player, card) && ! is_token(player, card) && instance->info_slot == 1 ){
		int c1 = get_updated_casting_cost(player, card, -1, event, colorless);
		int choice = 0;
		if( has_mana_multi(player, c1, black, blue, green, red, white) ){
			if( has_mana_to_cast_iid(player, event, instance->internal_card_id) ){
				choice = do_dialog(player, player, card, -1, -1, " Pay Spectacle cost\n Play the spell normally\n Cancel", 0);
			}
		}
		else{
			choice = 1;
		}

		if( choice == 0 ){
			charge_mana_multi(player, c1, black, blue, green, red, white);

			if( spell_fizzled != 1 ){
				instance->info_slot |= 2;
				return 2;
			}

		}
		else if( choice == 1 ){
				charge_mana_from_id(player, card, event, get_id(player, card));
				return 1;
		}
		else{
			spell_fizzled = 1;
		}
	}
	return 0;
}
static int spectacle(int player, int card, event_t event, int colorless, int black, int blue, int green, int red, int white){	//Copied from Prowl
	cmc_mod_for_spectacle(player, card, event, colorless, black, blue, green, red, white);
	int rv = 0;
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		rv = pay_spectacle(player, card, event, colorless, black, blue, green, red, white);
	}
	return rv;
}
	//see above
static int spectacle_paid(int player, int card){
	return get_card_instance(player, card)->info_slot & 2 ? 1 : 0;
}
void boost_creatures_by_counters(int player, int card, event_t event, int counter_type, int amount, int pow, int tou, int key, int s_key, bct_t flags );	//duplicated from khans_of_tarkir.c

	//cards
int card_aeromunculus(int player, int card, event_t event){
	/*
	CARD_ID_AEROMUNCULUS	19536
	Aeromunculus	|1|G|U
	Creature - Homunculus Mutant 2/3
	Flying
	|2|G|U: Adapt 1. (If this creature has no +1/+1 counters on it, put a +1/+1 counter on it.)
	*/
	return adapt(player, card, event, 1, MANACOST_XGU(2, 1, 1));
}

	/*
	CARD_ID_AMPLIFIRE	19537
	Amplifire	|2|R|R
	Creature - Elemental 1/1
	At the beginning of your upkeep, reveal cards from the top of your library until you reveal a creature card. Until your next turn, ~'s base power becomes twice that card's power and its base toughness becomes twice that card's toughness. Put the revealed cards on the bottom of your library in a random order.
	*/

	/*
	CARD_ID_ANGEL_OF_GRACE	19538
	Angel of Grace	|3|W|W
	Creature - Angel 5/4
	Flash
	Flying
	When ~ enters the battlefield, until end of turn, damage that would reduce your life total to less than 1 reduces it to 1 instead.
	|4|W|W, Exile ~ from your graveyard: Your life total becomes 10.
	*/

	/*
	CARD_ID_ANGELIC_EXALTATION	19539
	Angelic Exaltation	|3|W
	Enchantment
	Whenever a creature you control attacks alone, it gets +X/+X until end of turn, where X is the number of creatures you control.
	*/

	/*
	CARD_ID_APPLIED_BIOMANCY	19540
	Applied Biomancy	|G|U
	Instant
	Choose one or both -
	* Target creature gets +1/+1 until end of turn.
	* Return target creature to its owner's hand.
	*/

int card_archway_angel(int player, int card, event_t event){
	/*
	CARD_ID_ARCHWAY_ANGEL	19541
	Archway Angel	|5|W
	Creature - Angel 3/4
	Flying
	When ~ enters the battlefield, you gain 2 life for each Gate you control.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		gain_life(player, 2*count_subtype(player, -1, SUBTYPE_GATE));
	return 0;
}

	/*
	CARD_ID_ARRESTERS_ADMONITION	19542
	Arrester's Admonition	|2|U
	Instant
	Return target creature to its owner's hand.
	Addendum - If you cast this spell during your main phase, draw a card.
	*/

	/*
	CARD_ID_ARRESTERS_ZEAL	19543
	Arrester's Zeal	|W
	Instant
	Target creature gets +2/+2 until end of turn.
	Addendum - If you cast this spell during your main phase, that creature gains flying until end of turn.
	*/

	/*
	CARD_ID_AWAKEN_THE_ERSTWHILE	19544
	Awaken the Erstwhile	|3|B|B
	Sorcery
	Each player discards all the cards in their hand, then creates that many 2/2 |Sblack Zombie creature tokens.
	*/

	/*
	CARD_ID_AXEBANE_BEAST	19545 => 0x401000 vanilla
	Axebane Beast	|3|G
	Creature - Beast 3/4
	*/

int card_azorius_knight_arbiter(int player, int card, event_t event){
	/*
	CARD_ID_AZORIUS_KNIGHT_ARBITER	19546
	Azorius Knight-Arbiter	|3|W|U
	Creature - Human Knight 2/5
	Vigilance
	~ can't be blocked.
	*/
	vigilance(player, card, event);
	unblockable(player, card, event);
	return 0;
}

	/*
	CARD_ID_AZORIUS_LOCKET	19547 => 0x2010a06 gnr_locket
	Azorius Locket	|3
	Artifact
	|T: Add |W or |U.
	|WU|WU|WU|WU, |T, Sacrifice ~: Draw two cards.
	*/

	/*
	CARD_ID_AZORIUS_SKYGUARD	19548 => 0x20082d4 card_cumber_stone
	Azorius Skyguard	|4|W|U
	Creature - Human Knight 3/3
	Flying, first strike
	Creatures your opponents control get -1/-0.
	*/

	/*
	CARD_ID_BANKRUPT_IN_BLOOD	19549
	Bankrupt in Blood	|1|B
	Sorcery
	As an additional cost to cast this spell, sacrifice two creatures.
	Draw three cards.
	*/

int card_basilica_bell_haunt(int player, int card, event_t event){
	/*
	CARD_ID_BASILICA_BELL_HAUNT	19550
	Basilica Bell-Haunt	|W|W|B|B
	Creature - Spirit 3/4
	When ~ enters the battlefield, each opponent discards a card and you gain 3 life.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		discard(1-player, 0, player);
		gain_life(player, 3);
	}
	return 0;
}

	/*
	CARD_ID_BEDAZZLE	19551
	Bedazzle	|4|B|R(null-expansion)
	Instant
	Destroy target nonbasic land. ~ deals 2 damage to target opponent or planeswalker.
	*/

	/*
	CARD_ID_BEDECK	19552
	Bedeck	|BR|BR(null-expansion)
	Instant
	Target creature gets +3/-3 until end of turn.
	*/

	/*
	CARD_ID_BEDECK_BEDAZZLE	19553
	Bedeck // Bedazzle	|BR|BR|/|4|B|R
	Instant // Instant
	Target creature gets +3/-3 until end of turn.
	//
	Destroy target nonbasic land. Bedazzle deals 2 damage to target opponent or planeswalker.
	*/

int card_bedevil(int player, int card, event_t event){
	/*
	CARD_ID_BEDEVIL	19554
	Bedevil	|B|B|R
	Instant
	Destroy target artifact, creature, or planeswalker.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target artifact, creature or planeswalker.", 1, NULL);
}

	/*
	CARD_ID_BENTHIC_BIOMANCER	19555
	Benthic Biomancer	|U
	Creature - Merfolk Wizard Mutant 1/1
	|1|U: Adapt 1. (If this creature has no +1/+1 counters on it, put a +1/+1 counter on it.)
	Whenever one or more +1/+1 counters are put on ~, draw a card, then discard a card.
	*/

	/*
	CARD_ID_BIOGENIC_OOZE	19556
	Biogenic Ooze	|3|G|G
	Creature - Ooze 2/2
	When ~ enters the battlefield, create a 2/2 |Sgreen Ooze creature token.
	At the beginning of your end step, put a +1/+1 counter on each Ooze you control.
	|1|G|G|G: Create a 2/2 |Sgreen Ooze creature token.
	*/

	/*
	CARD_ID_BIOGENIC_UPGRADE	19557
	Biogenic Upgrade	|4|G|G
	Sorcery
	Distribute three +1/+1 counters among one, two, or three target creatures, then double the number of +1/+1 counters on each of those creatures.
	*/

int card_biomancers_familiar(int player, int card, event_t event){
	/*
	CARD_ID_BIOMANCERS_FAMILIAR	19558
	Biomancer's Familiar	|G|U
	Creature - Mutant 2/2
	Activated abilities of creatures you control cost |2 less to activate. This effect can't reduce the amount of mana an ability costs to activate to less than one mana.
	|T: The next time target creature adapts this turn, it adapts as though it had no +1/+1 counters on it.
	*/

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		set_cost_mod_for_activated_abilities(player, -1, 2, &this_test);
	}

	if( event == EVENT_CAST_SPELL && affected_card_controller == player ){
		if( is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
			set_cost_mod_for_activated_abilities(affected_card_controller, affected_card, 2, 0);
		}
	}

	leaves_play(player, card, event, 0, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		remove_cost_mod_for_activated_abilities(player, -1, 2, &this_test);
	}

	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE );
	td.preferred_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) )
		create_targetted_legacy_effect(player, card, &biomancers_familiar_legacy, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card); 

	return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, "TARGET_CREATURE");
}

	/*
	CARD_ID_BLADE_JUGGLER	19559
	Blade Juggler	|4|B
	Creature - Human Rogue 3/2
	Spectacle |2|B (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	When ~ enters the battlefield, it deals 1 damage to you and you draw a card.
	*/

	/*
	CARD_ID_BLADEBRAND	19560
	Bladebrand	|1|B
	Instant
	Target creature gains deathtouch until end of turn. (Any amount of damage it deals to a creature is enough to destroy it.)
	Draw a card.
	*/

	/*
	CARD_ID_BLOODMIST_INFILTRATOR	19561
	Bloodmist Infiltrator	|2|B
	Creature - Vampire 3/1
	Whenever ~ attacks, you may sacrifice another creature. If you do, ~ can't be blocked this turn.
	*/

	/*
	CARD_ID_BOLRAC_CLAN_CRUSHER	19562
	Bolrac-Clan Crusher	|3|R|G
	Creature - Ogre Warrior 4/4
	|T, Remove a +1/+1 counter from a creature you control: ~ deals 2 damage to any target.
	*/

	/*
	CARD_ID_BRING_TO_TRIAL	19563
	Bring to Trial	|2|W
	Sorcery
	Exile target creature with power 4 or greater.
	*/

/*
CARD_ID_BURN_BRIGHT	19564 ==> Desperate Charge
Burn Bright	|2|R
Instant
Creatures you control get +2/+0 until end of turn.
*/

	/*
	CARD_ID_BURNING_TREE_VANDAL	19565
	Burning-Tree Vandal	|2|R
	Creature - Human Rogue 2/1
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Whenever ~ attacks, you may discard a card. If you do, draw a card.
	*/

int card_captive_audience(int player, int card, event_t event){
	/*
	CARD_ID_CAPTIVE_AUDIENCE	19566
	Captive Audience	|5|B|R
	Enchantment
	~ enters the battlefield under the control of an opponent of your choice.
	At the beginning of your upkeep, choose one that hasn't been chosen -
	* Your life total becomes 4.
	* Discard your hand.
	* Each opponent creates five 2/2 |Sblack Zombie creature tokens.
	*/
	card_instance_t* instance = get_card_instance(player, card);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( instance->info_slot < 7 )
		upkeep_trigger_ability(player, card, event, player);

	if( event == EVENT_ETB ){
		give_control_of_self(player, card);
		instance->info_slot = 0;
		cant_be_responded_to = 1;
	}

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY ){
		if( instance->info_slot == -1 )
			instance->info_slot = 0;
		int choice = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL, DLG_NO_STORAGE,
								"Your life total becomes 4", !(instance->info_slot & 1), -10,
								"Discard your hand", !(instance->info_slot & 2), -5,
								"Opponent creates five Zombies", !(instance->info_slot & 4), -15);
		if( choice == 1 ){
			set_life_total(player, 4);
			instance->info_slot |= 1;
		}
		if( choice == 2 ){
			new_discard_all(player, player);
			instance->info_slot |= 2;
		}
		if( choice == 3 ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_ZOMBIE, &token);
			token.t_player = 1-player;
			token.qty = 5;
			generate_token(&token);
			instance->info_slot |= 4;
		}
	}
	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_CARNAGE	19567
	Carnage	|2|B|R(null-expansion)
	Sorcery
	~ deals 3 damage to target opponent. That player discards two cards.
	*/

	/*
	CARD_ID_CARNIVAL	19568
	Carnival	|BR(null-expansion)
	Instant
	~ deals 1 damage to target creature or planeswalker and 1 damage to that permanent's controller.
	*/

	/*
	CARD_ID_CARNIVAL_CARNAGE	19569
	Carnival // Carnage	|BR|/|2|B|R
	Instant // Sorcery
	Carnival deals 1 damage to target creature or planeswalker and 1 damage to that permanent's controller.
	//
	Carnage deals 3 damage to target opponent. That player discards two cards.
	*/

	/*
	CARD_ID_CARRION_IMP	19570
	Carrion Imp	|3|B
	Creature - Imp 2/3
	Flying
	When ~ enters the battlefield, you may exile target creature card from a graveyard. If you do, you gain 2 life.
	*/

	/*
	CARD_ID_CATACOMB_CROCODILE	19571
	Catacomb Crocodile	|4|B
	Creature - Crocodile 3/7
	*/

int card_cavalcade_of_calamity(int player, int card, event_t event){
	/*
	CARD_ID_CAVALCADE_OF_CALAMITY	19572
	Cavalcade of Calamity	|1|R
	Enchantment
	Whenever a creature you control with power 1 or less attacks, ~ deals 1 damage to the player or planeswalker that creature is attacking.
	*/

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.power = 2;
		test.power_flag = F5_POWER_LESSER_THAN_VALUE;
		store_attackers(player, card, event, DAT_TRACK, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int amt = instance->info_slot;
		unsigned char* attackers = (unsigned char*)(&instance->targets[2].player);
		for (--amt; amt >= 0; --amt){
			int attacked = planeswalker_its_attacking(player, attackers[amt]);
			if (attacked != -2)
				damage_creature(1-current_turn, attacked, 1, player, card);
		}
	}

	return global_enchantment(player, card, event);
}

	/*
	CARD_ID_CHARGING_WAR_BOAR	19573
	Charging War Boar	|1|R|G
	Creature - Boar 3/1
	Haste (This creature can attack and |T as soon as it comes under your control.)
	As long as you control a Domri planeswalker, ~ gets +1/+1 and has trample. (It can deal excess damage to the player or planeswalker it's attacking.)
	*/

	/*
	CARD_ID_CHILLBRINGER	19574 => 0x200c8c0 card_frost_lynx
	Chillbringer	|4|U
	Creature - Elemental 3/3
	Flying
	When ~ enters the battlefield, tap target creature an opponent controls. It doesn't untap during its controller's next untap step.
	*/

int card_cindervines(int player, int card, event_t event){
	/*
	CARD_ID_CINDERVINES	19575
	Cindervines	|R|G
	Enchantment
	Whenever an opponent casts a noncreature spell, ~ deals 1 damage to that player.
	|1, Sacrifice ~: Destroy target artifact or enchantment. ~ deals 2 damage to that permanent's controller.
	*/
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.type_flag = DOESNT_MATCH;
		sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, 0, &this_test, player, card);	
	}

	if( event == EVENT_SP_ABILITY )
		damage_player(trigger_cause_controller, 1, player, card);

	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			kill_card(instance->targets[0].player, instance->targets[0].card, KILL_DESTROY);
			damage_player(instance->targets[0].player, 2, player, card);
		}
		ai_modifier -= 12;
	}

	return generic_activated_ability(player, card, event, GAA_SACRIFICE_ME | GAA_CAN_TARGET, MANACOST_X(1), 0, &td, "DISENCHANT");
}

	/*
	CARD_ID_CIVIC_STALWART	19576 => 0x200dc1b card_ampryn_tactician
	Civic Stalwart	|3|W
	Creature - Elephant Soldier 3/3
	When ~ enters the battlefield, creatures you control get +1/+1 until end of turn.
	*/

	/*
	CARD_ID_CLAMOR_SHAMAN	19577
	Clamor Shaman	|2|R
	Creature - Goblin Shaman 1/1
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Whenever ~ attacks, target creature an opponent controls can't block this turn.
	*/

	/*
	CARD_ID_CLAN_GUILDMAGE	19578
	Clan Guildmage	|R|G
	Creature - Human Shaman 2/2
	|1|R, |T: Target creature can't block this turn.
	|2|G, |T: Target land you control becomes a 4/4 Elemental creature with haste until end of turn. It's still a land.
	*/

	/*
	CARD_ID_CLEAR_THE_MIND	19579 => 0x200da36 card_learn_from_the_past
	Clear the Mind	|2|U
	Sorcery
	Target player shuffles their graveyard into their library.
	Draw a card.
	*/

	/*
	CARD_ID_CLEAR_THE_STAGE	19580
	Clear the Stage	|4|B
	Instant
	Target creature gets -3/-3 until end of turn. If you control a creature with power 4 or greater, you may return up to one target creature card from your graveyard to your hand.
	*/

	/*
	CARD_ID_CODE_OF_CONSTRAINT	19581
	Code of Constraint	|2|U
	Instant
	Target creature gets -4/-0 until end of turn.
	Draw a card.
	Addendum - If you cast this spell during your main phase, tap that creature and it doesn't untap during its controller's next untap step.
	*/

	/*
	CARD_ID_COLLISION	19582
	Collision	|1|RG(null-expansion)
	Instant
	~ deals 6 damage to target creature with flying.
	*/

	/*
	CARD_ID_COLLISION_COLOSSUS	19583
	Collision // Colossus	|1|RG|/|R|G
	Instant // Instant
	Collision deals 6 damage to target creature with flying.
	//
	Target creature gets +4/+2 and gains trample until end of turn.
	*/

	/*
	CARD_ID_COLOSSUS	19584
	Colossus	|R|G(null-expansion)
	Instant
	Target creature gets +4/+2 and gains trample until end of turn.
	*/

	/*
	CARD_ID_COMBINE_GUILDMAGE	19585
	Combine Guildmage	|G|U
	Creature - Merfolk Wizard 2/2
	|1|G, |T: This turn, each creature you control enters the battlefield with an additional +1/+1 counter on it.
	|1|U, |T: Move a +1/+1 counter from target creature you control onto another target creature you control.
	*/

	/*
	CARD_ID_CONSECRATE	19586
	Consecrate	|1|WB(null-expansion)
	Instant
	Exile target card from a graveyard.
	Draw a card.
	*/

int card_consecrate_consume(int player, int card, event_t event){
	/*
	CARD_ID_CONSECRATE_CONSUME	19587
	Consecrate // Consume	|1|WB|/|2|W|B
	Instant // Sorcery
	Exile target card from a graveyard.
	Draw a card.
	//
	Target player sacrifices a creature with the greatest power among creatures they control. You gain life equal to its power.
	*/
	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select target card to exile.");

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		new_pick_target(&td_player, "TARGET_PLAYER", 0, 0);
		return 0;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_CONSECRATE, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test), 4, CARD_ID_CONSUME, can_sorcery_be_played(player, event) && can_target(&td_player), 8);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			int selected = validate_target_from_grave_source(player, card, instance->targets[0].player, 1);
			if( selected != -1 ){
				rfg_card_from_grave(instance->targets[0].player, selected);
				draw_cards(player, 1);
			}
		}
		if( (instance->info_slot & 2) ){
			if( can_sacrifice(player, instance->targets[0].player, 1, TYPE_CREATURE, 0) ){
				test_definition_t this_test;
				default_test_definition(&this_test, TYPE_CREATURE);
				int max_pow = check_battlefield_for_special_card(player, card, instance->targets[0].player, CBFSC_GET_MAX_POW, &this_test);
				int c, creatures_found = 0;
				for(c=0; c<active_cards_count[instance->targets[0].player]; c++){
					if( in_play(instance->targets[0].player, c) && is_what(instance->targets[0].player, c, TYPE_CREATURE) ){
						if( get_power(instance->targets[0].player, c) != max_pow ){
							state_untargettable(instance->targets[0].player, c, 1);
						}
						else{
							creatures_found++;
						}
					}
				}
				if( creatures_found > 1 ){
					target_definition_t td;
					default_target_definition(player, card, &td, TYPE_CREATURE);
					td.allowed_controller = instance->targets[0].player;
					td.who_chooses = instance->targets[0].player;
					td.allow_cancel = 0;

					if( new_pick_target(&td, "Select a creature to sacrifice.", 0, GS_LITERAL_PROMPT) ){
						add_state(instance->targets[0].player, instance->targets[0].card, STATE_TARGETTED);
					}

				}
				for(c=active_cards_count[instance->targets[0].player]-1; c>-1; c--){
					if( in_play(instance->targets[0].player, c) && is_what(instance->targets[0].player, c, TYPE_CREATURE) ){
						if( check_state(instance->targets[0].player, c, STATE_CANNOT_TARGET) ){
							state_untargettable(instance->targets[0].player, c, 0);
						}
						else{
							if( creatures_found == 1 || (creatures_found > 1 && check_state(instance->targets[0].player, c, STATE_TARGETTED)) ){
								int power = get_power(instance->targets[0].player, c);
								kill_card(instance->targets[0].player, c, KILL_SACRIFICE);
								gain_life(player, power);
							}
						}
					}
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_CONSECRATE, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER_BOTH_GRAVES, NULL, NULL, 1, &test), 4, CARD_ID_CONSUME, can_sorcery_be_played(player, event) && can_target(&td_player), 8);
}

	/*
	CARD_ID_CONSIGN_TO_THE_PIT	19588
	Consign to the Pit	|5|B
	Sorcery
	Destroy target creature. ~ deals 2 damage to that creature's controller.
	*/

	/*
	CARD_ID_CONSUME	19589
	Consume	|2|W|B(null-expansion)
	Sorcery
	Target player sacrifices a creature with the greatest power among creatures they control. You gain life equal to its power.
	*/

	/*
	CARD_ID_CORAL_COMMANDO	19590
	Coral Commando	|2|U
	Creature - Merfolk Warrior 3/2
	*/

static int effect_cry_of_the_carnarium(int player, int card, event_t event){
	if( event == EVENT_CAST_SPELL && is_what(affected_card_controller, affected_card, TYPE_CREATURE) )
		exile_if_would_be_put_into_graveyard(player, card, affected_card_controller, affected_card, 1);
	if(eot_trigger(player, card, event))
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_cry_of_the_carnarium(int player, int card, event_t event){
	/*
	CARD_ID_CRY_OF_THE_CARNARIUM	19591
	Cry of the Carnarium	|1|B|B
	Sorcery
	All creatures get -2/-2 until end of turn. Exile all creature cards in all graveyards that were put there from the battlefield this turn. If a creature would die this turn, exile it instead.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					int c;
					for(c=active_cards_count[p]-1; c>-1; c--){
						if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
							exile_if_would_be_put_into_graveyard(player, card, p, c, 1);
						}
					}
				};
		);
		APNAP(p,{
					int c;
					for(c=active_cards_count[p]-1; c>-1; c--){
						if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) ){
							pump_until_eot(player, card, p, c, -2, -2);
						}
					}
				};
		);
		seek_grave_to_reanimate_this_turn(player, 2, TYPE_CREATURE, REANIMATEXTRA_EXILE_FROM_GRAVEYARD);
		create_legacy_effect(player, card, &effect_cry_of_the_carnarium);
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, 0, NULL, NULL, 0, NULL);
}

	/*
	CARD_ID_CULT_GUILDMAGE	19592
	Cult Guildmage	|B|R
	Creature - Human Shaman 2/2
	|3|B, |T: Target player discards a card. Activate this ability only any time you could cast a sorcery.
	|R, |T: ~ deals 1 damage to target opponent or planeswalker.
	*/

	/*
	CARD_ID_DAGGER_CASTER	19593
	Dagger Caster	|3|R
	Creature - Viashino Rogue 2/3
	When ~ enters the battlefield, it deals 1 damage to each opponent and 1 damage to each creature your opponents control.
	*/

	/*
	CARD_ID_DEAD_REVELS	19594
	Dead Revels	|3|B
	Sorcery
	Spectacle |1|B (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	Return up to two target creature cards from your graveyard to your hand.
	*/

int card_debtors_transport(int player, int card, event_t event){
	/*
	CARD_ID_DEBTORS_TRANSPORT	19595
	Debtors' Transport	|5|B
	Creature - Thrull 5/3
	Afterlife 2 (When this creature dies, create two 1/1 white and black Spirit creature tokens with flying.)
	*/
	afterlife(player, card, event, 2);
	return 0;
}

	/*
	CARD_ID_DEFACE	19596
	Deface	|R
	Sorcery
	Choose one -
	* Destroy target artifact.
	* Destroy target creature with defender.
	*/

	/*
	CARD_ID_DEPLOY	19597
	Deploy	|2|W|U(null-expansion)
	Instant
	Create two 1/1 colorless Thopter artifact creature tokens with flying, then you gain 1 life for each creature you control.
	*/

	/*
	CARD_ID_DEPOSE	19598
	Depose	|1|WU(null-expansion)
	Instant
	Tap target creature.
	Draw a card.
	*/

int card_depose_deploy(int player, int card, event_t event){
	/*
	CARD_ID_DEPOSE_DEPLOY	19599
	Depose // Deploy	|1|WU|/|2|W|U
	Instant // Instant
	Tap target creature.
	Draw a card.
	//
	Create two 1/1 colorless Thopter artifact creature tokens with flying, then you gain 1 life for each creature you control.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_DEPOSE, can_target(&td), 3, CARD_ID_DEPLOY, 1, 8);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			if (valid_target(&td)){
				card_instance_t* inst = get_card_instance(player, card);
				if (player == AI && (get_card_instance(inst->targets[0].player, inst->targets[0].card)->state & STATE_TAPPED))
					ai_modifier -= 48;
				tap_card(instance->targets[0].player, instance->targets[0].card);
				draw_a_card(player);
			}
		}
		if( (instance->info_slot & 2) ){
			generate_tokens_by_id(player, card, CARD_ID_THOPTER, 2);
			gain_life(player, count_permanents_by_type(player, TYPE_CREATURE));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_DEPOSE, can_target(&td), 3, CARD_ID_DEPLOY, 1, 8);
}

int card_deputy_of_detention(int player, int card, event_t event){
	/*
	CARD_ID_DEPUTY_OF_DETENTION	19600
	Deputy of Detention	|1|W|U
	Creature - Vedalken Wizard 1/3
	When ~ enters the battlefield, exile target nonland permanent an opponent controls and all other nonland permanents that player controls with the same name as that permanent until ~ leaves the battlefield.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT);
		td.illegal_type = TYPE_LAND;
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		card_instance_t* instance = get_card_instance(player, card);

		if( can_target(&td) && new_pick_target(&td, "Select a nonland permanent an opponent controls.", 0, GS_LITERAL_PROMPT) ){
			int id = get_card_name(instance->targets[0].player, instance->targets[0].card);
			int result = -1;
			int marked[2][151] = {{0}};
			if( id != -1 ){

			    int leg = 0;
				int idx = 0;

			CYCLE_ALL_CARDS(p, c,{
									if (p == 1-player && in_play(p, c) && is_what(p, c, TYPE_PERMANENT) &&
										has_same_name(instance->targets[0].player, instance->targets[0].card, p, c) )
									{
										if( ! is_token(p, c) ){
											int owner = get_owner(p, c);
											int iid = get_original_internal_card_id(p, c);
											result = cards_data[iid].id;
											exiledby_remember(player, card, owner, iid, &leg, &idx);
										}
										marked[p][c] = 1;
									}
							     };
							);

			}
            if( id != -1 ){
	            APNAP(p,{
				             int c;
				             for(c=150; c>-1; c--){
					             if( marked[p][c] ){
			                         kill_card(p, c, KILL_EXILE);
					             }
		                     }
	                    }
	            );
            }
             else{ //Targeting a card with no name (maybe a face-down card)
					result = cards_data[get_original_internal_card_id(instance->targets[0].player, instance->targets[0].card)].id;
					exile_card_and_remember_it_on_exiledby(player, card, instance->targets[0].player, instance->targets[0].card);
			}
			if( result > -1 ){
				create_card_name_legacy(player, card, result);
			}
		}
	}

	leaves_play(player, card, event, 1, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		int leg = 0;
		int idx = 0;
		int* loc;
		while( (loc = exiledby_find_any(player, card, &leg, &idx)) != NULL ){
				int owner = (*loc & 0x80000000) ? 1 : 0;
				int iid = *loc & ~0x80000000;
				*loc = -1;
				if( check_rfg(owner, cards_data[iid].id) ){
					int card_added = add_card_to_hand(owner, iid);
					remove_card_from_rfg(owner, cards_data[iid].id);
					put_into_play(owner, card_added);
				}
		}
	}
	return 0;
}

	/*
	CARD_ID_DOMRIS_NODOROG	19601
	Domri's Nodorog	|3|R|G
	Creature - Beast 5/2
	Trample
	When ~ enters the battlefield, you may search your library and/or graveyard for a card named Domri, City Smasher, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_DOMRI_CHAOS_BRINGER	19602
	Domri, Chaos Bringer	|2|R|G
	Legendary Planeswalker - Domri (5)
	+1: Add |R or |G. If that mana is spent on a creature spell, it gains riot. (It enters the battlefield with your choice of a +1/+1 counter or haste.)
	-3: Look at the top four cards of your library. You may reveal up to two creature cards from among them and put them into your hand. Put the rest on the bottom of your library in a random order.
	-8: You get an emblem with "At the beginning of each end step, create a 4/4 |Sred and |Sgreen Beast creature token with trample."
	*/

	/*
	CARD_ID_DOMRI_CHAOS_BRINGER_EMBLEM	19603
	Domri, Chaos Bringer Emblem	""(null-expansion)
	Emblem - Domri
	At the beginning of each end step, create a 4/4 |Sred and |Sgreen Beast creature token with trample.
	*/

	/*
	CARD_ID_DOMRI_CITY_SMASHER	19604
	Domri, City Smasher	|4|R|G
	Legendary Planeswalker - Domri (4)
	+2: Creatures you control get +1/+1 and gain haste until end of turn.
	-3: ~ deals 3 damage to any target.
	-8: Put three +1/+1 counters on each creature you control. Those creatures gain trample until end of turn.
	*/

	/*
	CARD_ID_DOVINS_ACUITY	19605
	Dovin's Acuity	|1|W|U
	Enchantment
	When ~ enters the battlefield, you gain 2 life and draw a card.
	Whenever you cast an instant spell during your main phase, you may return ~ to its owner's hand.
	*/

	/*
	CARD_ID_DOVINS_AUTOMATON	19606
	Dovin's Automaton	|4
	Artifact Creature - Homunculus 3/3
	As long as you control a Dovin planeswalker, ~ gets +2/+2 and has vigilance. (Attacking doesn't cause it to tap.)
	*/

	/*
	CARD_ID_DOVINS_DISMISSAL	19607
	Dovin's Dismissal	|2|W|U
	Instant
	Put up to one target tapped creature on top of its owner's library. You may search your library and/or graveyard for a card named Dovin, Architect of Law, reveal it, and put it into your hand. If you search your library this way, shuffle it.
	*/

	/*
	CARD_ID_DOVIN_ARCHITECT_OF_LAW	19608
	Dovin, Architect of Law	|4|W|U
	Legendary Planeswalker - Dovin (5)
	+1: You gain 2 life and draw a card.
	-1: Tap target creature. It doesn't untap during its controller's next untap step.
	-9: Tap all permanents target opponent controls. That player skips their next untap step.
	*/

int dovin_grand_arbiter_legacy(int player, int card, event_t event){
	card_instance_t* damage = combat_damage_being_dealt(event);

	if (damage &&
		damage->damage_source_player == player &&
		(damage->targets[3].player & TYPE_CREATURE) &&	// probably redundant to combat damage check
		damage->damage_target_card == -1 && !check_special_flags(damage->damage_source_player, damage->damage_source_card, SF_ATTACKING_PWALKER)
	   ){
		if( get_card_instance(player, card)->targets[16].player < 0 )
			get_card_instance(player, card)->targets[16].player = 0;
		get_card_instance(player, card)->targets[16].player++;
	}

	if( trigger_condition == TRIGGER_DEAL_DAMAGE && affect_me(player, card) && reason_for_trigger_controller == player ){
		card_instance_t* instance = get_card_instance(player, card);
		if (instance->targets[16].player <= 0){
			return 0;
		}
		if(event == EVENT_TRIGGER){
			event_result |= 2;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
				add_counters(instance->targets[0].player, instance->targets[0].card, instance->targets[0].player, instance->targets[0].card, COUNTER_LOYALTY, instance->targets[16].player);
				instance->targets[16].player = 0;
		}
	}
	if( eot_trigger(player, card, event) )
		kill_card(player, card, KILL_EXILE);
	return 0;
}
int card_dovin_grand_arbiter(int player, int card, event_t event){
	/*
	CARD_ID_DOVIN_GRAND_ARBITER	19609
	Dovin, Grand Arbiter	|1|W|U
	Legendary Planeswalker - Dovin (3)
	+1: Until end of turn, whenever a creature you control deals combat damage to a player, put a loyalty counter on ~.
	-1: Create a 1/1 colorless Thopter artifact creature token with flying. You gain 1 life.
	-7: Look at the top ten cards of your library. Put three of them into your hand and the rest on the bottom of your library in a random order.
	*/

	check_legend_rule(player, card, event);

	if (IS_ACTIVATING(event)){

		card_instance_t* instance = get_card_instance(player, card);

		enum{
			CHOICE_COUNTERS = 1,
			CHOICE_THOPTER,
			CHOICE_DIG
		}
		choice = DIALOG(player, card, event,
						DLG_RANDOM, DLG_PLANESWALKER,
						"Add counters for combat damage", 1, 5, 1,
						"Create a thopter & gain life", 1, count_counters(player, card, COUNTER_LOYALTY) > 1 ? 15 : 1, -1,
						"Dig ten cards deep", 1, count_counters(player, card, COUNTER_LOYALTY) > 7 ? 20 : 1, -7);

	  if (event == EVENT_CAN_ACTIVATE)
		{
		  if (!choice)
			return 0;
		}
	  else if (event == EVENT_ACTIVATE)
		{
		  instance->number_of_targets = 0;
		  switch (choice)
			{
			  case CHOICE_COUNTERS:
					break;

			  case CHOICE_THOPTER:
					break;

			  case CHOICE_DIG:
					break;
			}
		}
	  else// event == EVENT_RESOLVE_ACTIVATION
		switch (choice)
		  {
			case CHOICE_COUNTERS:
				{
					create_my_legacy(instance->parent_controller, instance->parent_card, &dovin_grand_arbiter_legacy);
				}
				break;

			case CHOICE_THOPTER:
				{
					generate_token_by_id(player, card, CARD_ID_THOPTER);
					gain_life(player, 1);

				}
				break;

			case CHOICE_DIG:
				{
					int to_look = MIN(count_deck(player), 10);
					if( to_look ){
						int amount = MIN(3, to_look);

						while( amount && to_look ){
								test_definition_t this_test;
								new_default_test_definition(&this_test, TYPE_ANY, "Select a card to add to your hand");
								this_test.create_minideck = to_look;
								this_test.no_shuffle = 1;
								new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 1, AI_MAX_VALUE, &this_test);
								amount--;
								to_look--;
						}
						if( to_look-amount > 0 ){
							put_top_x_on_bottom_in_random_order(player, to_look-amount);
						}
					}
				}

			  break;
		  }
	}

	return planeswalker(player, card, event, 3);
}

int card_drill_bit(int player, int card, event_t event){
	/*
	CARD_ID_DRILL_BIT	19610
	Drill Bit	|2|B
	Sorcery
	Spectacle |B (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	Target player reveals their hand. You choose a nonland card from it. That player discards that card.
	*/
	spectacle(player, card, event, MANACOST_B(1));
	if (!IS_CASTING(player, card, event)){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.zone = TARGET_ZONE_PLAYERS;

	card_instance_t *instance = get_card_instance( player, card );

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_LAND);
			this_test.type_flag = DOESNT_MATCH;

			ec_definition_t this_definition;
			default_ec_definition(instance->targets[0].player, player, &this_definition);
			new_effect_coercion(&this_definition, &this_test);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_PLAYER", 1, NULL);
}

int card_electrodominance(int player, int card, event_t event){
	/*
	CARD_ID_ELECTRODOMINANCE	19611
	Electrodominance	|X|R|R
	Instant
	~ deals X damage to any target. You may cast a card with converted mana cost X or less from your hand without paying its mana cost.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, instance->info_slot);
			test_definition_t test;
			char buffer[75];
			scnprintf(buffer, 75, " Choose a card with converted mana cost %d or less to cast.", instance->info_slot);
			new_default_test_definition(&test, TYPE_LAND, buffer);
			test.type_flag = DOESNT_MATCH;
			test.cmc = instance->info_slot + 1;
			test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			test.zone = TARGET_ZONE_HAND;
			if( hand_count[player] > 0 && check_battlefield_for_special_card(player, card, player, 0, &test) ){
				int selected = new_select_a_card(player, player, TUTOR_FROM_HAND, 0, AI_MAX_VALUE, -1, &test);
				if( selected > -1 )
					play_card_in_hand_for_free(player, selected);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET | GS_X_SPELL, &td, "TARGET_ANY", 1, NULL);
}

	/*
	CARD_ID_ELITE_ARRESTER	19612
	Elite Arrester	|W
	Creature - Human Soldier 0/3
	|1|U, |T: Tap target creature.
	*/

int card_emergency_powers(int player, int card, event_t event){
	/*
	CARD_ID_EMERGENCY_POWERS	19613
	Emergency Powers	|5|W|U
	Instant
	Each player shuffles their hand and graveyard into their library, then draws seven cards. Exile ~.
	Addendum - If you cast this spell during your main phase, you may put a permanent card with converted mana cost 7 or less from your hand onto the battlefield.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (24 + ((hand_count[1-player] - hand_count[player]) * 12));
	}

	if( event == EVENT_RESOLVE_SPELL ){
		APNAP(p,{
					reshuffle_hand_into_deck(p, 1);
					reshuffle_grave_into_deck(p, 0);
					draw_cards(p, 7);
				};
		);
		if( current_turn == player && (current_phase == PHASE_MAIN1 || current_phase == PHASE_MAIN2) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card with converted mana cost 7 or less.");
			test.cmc = 8;
			test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
			new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_CMC, &test);
		}
		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

int card_end_raze_forerunners(int player, int card, event_t event){
	/*
	CARD_ID_END_RAZE_FORERUNNERS	19614
	End-Raze Forerunners	|5|G|G|G
	Creature - Boar 7/7
	Vigilance, trample, haste
	When ~ enters the battlefield, other creatures you control get +2/+2 and gain vigilance and trample until end of turn.
	*/
	vigilance(player, card, event);
	haste(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.not_me = 1;
		pump_creatures_until_eot(player, card, player, 1, 2, 2, KEYWORD_TRAMPLE, SP_KEYWORD_VIGILANCE, &test);
	}
	return 0;
}

	/*
	CARD_ID_ENRAGED_CERATOK	19615 => 0x200f962 card_outland_boar
	Enraged Ceratok	|2|G|G
	Creature - Rhino 4/4
	~ can't be blocked by creatures with power 2 or less.
	*/

int card_essence_capture(int player, int card, event_t event){
	/*
	CARD_ID_ESSENCE_CAPTURE	19616
	Essence Capture	|U|U
	Instant
	Counter target creature spell. Put a +1/+1 counter on up to one target creature you control.
	*/
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	counterspell_target_definition(player, card, &td, TYPE_CREATURE);

	target_definition_t td1;
	default_target_definition(player, card, &td1, TYPE_CREATURE);
	td1.allowed_controller = player;

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		return counterspell(player, card, event, &td, 0);
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		counterspell(player, card, event, &td, 0);
		if( can_target(&td1) )
			new_pick_target(&td1, "TARGET_CREATURE_YOU_CONTROL", 1, 0);
	}

	if( event == EVENT_RESOLVE_SPELL ){
		if( counterspell_validate(player, card, &td, 0) ){
			real_counter_a_spell(player, card, instance->targets[0].player, instance->targets[0].card);
		}
		if( validate_target(player, card, &td1, 1) ){
			add_1_1_counter(player, card, instance->targets[1].player, instance->targets[1].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_ethereal_absolution(int player, int card, event_t event){
	/*
	CARD_ID_ETHEREAL_ABSOLUTION	19617
	Ethereal Absolution	|4|W|B
	Enchantment
	Creatures you control get +1/+1.
	Creatures your opponents control get -1/-1.
	|2|W|B: Exile target card from an opponent's graveyard. If it was a creature card, you create a 1/1 |Swhite and |Sblack Spirit creature token with flying.
	*/
	boost_creature_type(player, card, event, -1, 1, 1, 0, BCT_CONTROLLER_ONLY);
	boost_creature_type(player, card, event, -1, -1, -1, 0, BCT_OPPONENT_ONLY);

	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	test_definition_t test;
	default_test_definition(&test, TYPE_ANY);

	if (event == EVENT_CAN_ACTIVATE){
		return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XWB(2,1,1), 0, NULL, NULL, TYPE_ANY, &test,
																GS_GRAVE_RECYCLER_OPP_GRAVE);
	}
	if (event == EVENT_ACTIVATE){
		if( player == AI ){
			generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XWB(2,1,1), 0, NULL, NULL, TYPE_CREATURE, NULL,
															GS_GRAVE_RECYCLER_OPP_GRAVE);
			if( cancel == 1 ){
				cancel = 0;
				return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XWB(2,1,1), 0, NULL, NULL, TYPE_ANY,
																		&test, GS_GRAVE_RECYCLER_OPP_GRAVE);
			}
		}
		else{
			return generic_activated_ability_with_target_in_grave(player, card, event, 0, MANACOST_XWB(2,1,1), 0, NULL, NULL, TYPE_ANY, &test,
																	GS_GRAVE_RECYCLER_OPP_GRAVE);
		}
	}
	if( event == EVENT_RESOLVE_ACTIVATION ){
		int selected = validate_target_from_grave_source(player, card, 1-player, 1);
		if( selected != -1 ){
			int crit = is_what(-1, get_grave(1-player)[selected], TYPE_CREATURE);
			rfg_card_from_grave(1-player, selected);
			if( crit ){
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_SPIRIT, &token);
				token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_BLACK;
				token.key_plus = KEYWORD_FLYING;
				generate_token(&token);
			}
		}
	}
	return 0;
}

	/*
	CARD_ID_EXPOSE_TO_DAYLIGHT	19618
	Expose to Daylight	|2|W
	Instant
	Destroy target artifact or enchantment. Scry 1.
	*/

	/*
	CARD_ID_EYES_EVERYWHERE	19619
	Eyes Everywhere	|2|U
	Enchantment
	At the beginning of your upkeep, scry 1.
	|5|U: Exchange control of ~ and target nonland permanent. Activate this ability only any time you could cast a sorcery.
	*/

	/*
	CARD_ID_FAERIE_DUELIST	19620 (== Brinebarrow Intruder in Kaldheim, but that's not in)
	Faerie Duelist	|1|U
	Creature - Faerie Rogue 1/2
	Flash
	Flying
	When ~ enters the battlefield, target creature an opponent controls gets -2/-0 until end of turn.
	*/

	/*
	CARD_ID_FERAL_MAAKA	19621
	Feral Maaka	|1|R
	Creature - Cat 2/2
	*/

	/*
	CARD_ID_FINAL_PAYMENT	19622
	Final Payment	|W|B
	Instant
	As an additional cost to cast this spell, pay 5 life or sacrifice a creature or enchantment.
	Destroy target creature.
	*/

	/*
	CARD_ID_FIREBLADE_ARTIST	19623
	Fireblade Artist	|B|R
	Creature - Human Shaman 2/2
	Haste
	At the beginning of your upkeep, you may sacrifice a creature. When you do, ~ deals 2 damage to target opponent or planeswalker.
	*/

	/*
	CARD_ID_FLAMES_OF_THE_RAZE_BOAR	19624
	Flames of the Raze-Boar	|5|R
	Instant
	~ deals 4 damage to target creature an opponent controls. Then ~ deals 2 damage to each other creature that player controls if you control a creature with power 4 or greater.
	*/

	/*
	CARD_ID_FONT_OF_AGONIES	19625
	Font of Agonies	|B
	Enchantment
	Whenever you pay life, put that many blood counters on ~.
	|1|B, Remove four blood counters from ~: Destroy target creature.
	*/

int card_footlight_fiend(int player, int card, event_t event){
	/*
	CARD_ID_FOOTLIGHT_FIEND	19626
	Footlight Fiend	|BR
	Creature - Devil 1/1
	When ~ dies, it deals 1 damage to any target.
	*/
	if( this_dies_trigger(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;

		card_instance_t *instance = get_card_instance(player, card);
		if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
			damage_target_creature_or_player(instance->targets[0].player, instance->targets[0].card, 1, player, card);
		}
	}

	return hybrid(player, card, event);
}

	/*
	CARD_ID_FORBIDDING_SPIRIT	19627
	Forbidding Spirit	|1|W|W
	Creature - Spirit Cleric 3/3
	When ~ enters the battlefield, until your next turn, creatures can't attack you or a planeswalker you control unless their controller pays |2 for each of those creatures.
	*/

	/*
	CARD_ID_FRENZIED_ARYNX	19628
	Frenzied Arynx	|2|R|G
	Creature - Cat Beast 3/3
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Trample
	|4|R|G: ~ gets +3/+0 until end of turn.
	*/

int card_frilled_mystic(int player, int card, event_t event){
	/*
	CARD_ID_FRILLED_MYSTIC	19629
	Frilled Mystic	|G|G|U|U
	Creature - Elf Lizard Wizard 3/2
	Flash
	When ~ enters the battlefield, you may counter target spell.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_AI(player));
	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		if( card_counterspell(player, card, event) ){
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
		char buffer[100];
		scnprintf(buffer, 100, " Counter %s\n Pass", get_card_name_by_id(get_id(card_on_stack_controller, card_on_stack)));
		if( instance->info_slot == 1 && do_dialog(player, player, card, card_on_stack_controller, card_on_stack, buffer, card_on_stack_controller == player ? 1 : 0) == 0 ){
			real_counter_a_spell(player, card, card_on_stack_controller, card_on_stack);
		}
	}
	return 0;
}

	/*
	CARD_ID_GALLOPING_LIZROG	19630
	Galloping Lizrog	|3|G|U
	Creature - Frog Lizard 3/3
	Trample
	When ~ enters the battlefield, you may remove any number of +1/+1 counters from among creatures you control. If you do, put twice that many +1/+1 counters on ~.
	*/

int card_gate_colossus(int player, int card, event_t event){
	/*
	CARD_ID_GATE_COLOSSUS	19631
	Gate Colossus	|8
	Artifact Creature - Construct 8/8
	This spell costs |1 less to cast for each Gate you control.
	~ can't be blocked by creatures with power 2 or less.
	Whenever a Gate enters the battlefield under your control, you may put ~ from your graveyard on top of your library.
	*/
	if( event == EVENT_MODIFY_COST )
		COST_COLORLESS -= count_subtype(player, -1, SUBTYPE_GATE);

	if( ! is_humiliated(player, card, AL_STATIC) ){
		if( event == EVENT_BLOCK_LEGALITY && attacking_card_controller == player && attacking_card == card ){
			if( get_power(affected_card_controller, affected_card) <= 2 ){
				event_result = 1;
			}
		}
	}
	return 0;
}

int card_gatebreaker_ram(int player, int card, event_t event){
	/*
	CARD_ID_GATEBREAKER_RAM	19632
	Gatebreaker Ram	|2|G
	Creature - Sheep 2/2
	~ gets +1/+1 for each Gate you control.
	As long as you control two or more Gates, ~ has vigilance and trample.
	*/
	if( (event == EVENT_POWER || event == EVENT_TOUGHNESS) && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) )
		event_result += count_subtype(player, TYPE_PERMANENT, SUBTYPE_GATE);
	if( event == EVENT_ABILITIES && affect_me(player, card) && !(is_humiliated(player, card, AL_STATIC)) && count_subtype(player, TYPE_PERMANENT, SUBTYPE_GATE) >= 2 ){
		event_result |= KEYWORD_TRAMPLE;
		vigilance(player, card, event);
	}
	return 0;
}

int card_gates_ablaze(int player, int card, event_t event){
	/*
	CARD_ID_GATES_ABLAZE	19633
	Gates Ablaze	|2|R
	Sorcery
	~ deals X damage to each creature, where X is the number of Gates you control.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		new_damage_all(player, card, ANYBODY, count_subtype(player, TYPE_PERMANENT, SUBTYPE_GATE), NDA_ALL_CREATURES, &test);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/*
	CARD_ID_GATEWAY_SNEAK	19634
	Gateway Sneak	|2|U
	Creature - Vedalken Rogue 1/3
	Whenever a Gate enters the battlefield under your control, ~ can't be blocked this turn.
	Whenever ~ deals combat damage to a player, draw a card.
	*/

	/*
	CARD_ID_GET_THE_POINT	19635
	Get the Point	|3|B|R
	Instant
	Destroy target creature. Scry 1.
	*/

int card_ghor_clan_wrecker(int player, int card, event_t event){
	/*
	CARD_ID_GHOR_CLAN_WRECKER	19636
	Ghor-Clan Wrecker	|3|R
	Creature - Human Warrior 2/2
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Menace (This creature can't be blocked except by two or more creatures.)
	*/

	menace(player, card, event);
	riot(player, card, event);
	return 0;
}

	/*
	CARD_ID_GLASS_OF_THE_GUILDPACT	19637
	Glass of the Guildpact	|2
	Artifact
	Multicolored creatures you control get +1/+1.
	*/

	/*
	CARD_ID_GOBLIN_GATHERING	19638
	Goblin Gathering	|2|R
	Sorcery
	Create a number of 1/1 |Sred Goblin creature tokens equal to two plus the number of cards named ~ in your graveyard.
	*/

	/*
	CARD_ID_GRASPING_THRULL	19639
	Grasping Thrull	|3|W|B
	Creature - Thrull 3/3
	Flying
	When ~ enters the battlefield, it deals 2 damage to each opponent and you gain 2 life.
	*/

	/*
	CARD_ID_GRAVEL_HIDE_GOBLIN	19640
	Gravel-Hide Goblin	|1|R
	Creature - Goblin Shaman 2/1
	|3|G: ~ gets +2/+2 until end of turn.
	*/

	/*
	CARD_ID_GROTESQUE_DEMISE	19641 => 0x200df9f card_complete_disregard
	Grotesque Demise	|2|B
	Instant
	Exile target creature with power 3 or less.
	*/

int card_growth_spiral(int player, int card, event_t event){
	/*
	CARD_ID_GROWTH_SPIRAL	19642
	Growth Spiral	|G|U
	Instant
	Draw a card. You may put a land card from your hand onto the battlefield.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		draw_a_card(player);
		test_definition_t test;
		new_default_test_definition(&test, TYPE_LAND, "Select a land card.");
		new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_PLAY, 0, AI_MAX_VALUE, &test);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_growth_chamber_guardian(int player, int card, event_t event){
	/*
	CARD_ID_GROWTH_CHAMBER_GUARDIAN	19643
	Growth-Chamber Guardian	|1|G
	Creature - Elf Crab Warrior 2/2
	|2|G: Adapt 2. (If this creature has no +1/+1 counters on it, put two +1/+1 counters on it.)
	Whenever one or more +1/+1 counters are put on ~, you may search your library for a card named ~, reveal it, put it into your hand, then shuffle your library.
	*/
	if( event == EVENT_COUNTERS && affect_me(player, card) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_CREATURE);
		this_test.id = get_card_name(player, card);
		scnprintf(this_test.message, 100, "Select a card named %s.", cards_ptr[get_card_name(player, card)]->name);
		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_FIRST_FOUND, &this_test);
	}
	return adapt(player, card, event, 2, MANACOST_XG(2,1));
}

	/*
	CARD_ID_GRUUL_BEASTMASTER	19644
	Gruul Beastmaster	|3|G
	Creature - Human Shaman 2/2
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Whenever ~ attacks, another target creature you control gets +X/+0 until end of turn, where X is ~'s power.
	*/

	/*
	CARD_ID_GRUUL_LOCKET	19645 => 0x2010a06 gnr_locket
	Gruul Locket	|3
	Artifact
	|T: Add |R or |G.
	|RG|RG|RG|RG, |T, Sacrifice ~: Draw two cards.
	*/

int card_gruul_spellbreaker(int player, int card, event_t event){
	/*
	CARD_ID_GRUUL_SPELLBREAKER	19646
	Gruul Spellbreaker	|1|R|G
	Creature - Ogre Warrior 3/3
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Trample
	As long as it's your turn, you and ~ have hexproof.
	*/
	riot(player, card, event);
	if( current_turn == player ){
		hexproof(player, card, event);
		player_bits[player] |= PB_PLAYER_HAS_HEXPROOF;
	}
	return 0;
}

static int unique_name(int unused1, intptr_t unused2, int player, int card){
	int name = get_card_name(player, card);
	if( count_permanents_by_name(player, TYPE_CREATURE, name) != 1 ){
		return 0;
	}
	const int* grave = get_grave(player);
	for( int i = 0; grave[i] != -1; ++i ){
		if( is_what(-1, grave[i], TYPE_CREATURE) && get_card_name(-1, grave[i]) == name ){
			return 0;
		}
	}
	return 1;
}
int card_guardian_project(int player, int card, event_t event){
	/*
	CARD_ID_GUARDIAN_PROJECT	19647
	Guardian Project	|3|G
	Enchantment
	Whenever a nontoken creature enters the battlefield under your control, if it doesn't have the same name as another creature you control or a creature card in your graveyard, draw a card.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;
		test.special_selection_function = &unique_name;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		draw_a_card(player);
	}
	return global_enchantment(player, card, event);
}

int card_gutterbones(int player, int card, event_t event){
	/*
	CARD_ID_GUTTERBONES	19648
	Gutterbones	|B
	Creature - Skeleton Warrior 2/1
	~ enters the battlefield tapped.
	|1|B: Return ~ from your graveyard to your hand. Activate this ability only during your turn and only if an opponent lost life this turn.
	*/
   comes_into_play_tapped(player, card, event);

	if( event == EVENT_GRAVEYARD_ABILITY && has_mana_multi(player, MANACOST_XB(1, 1)) && current_turn == player ){
		if( get_trap_condition(1-player, TRAP_LIFE_LOST) > 0 ){
			return GA_RETURN_TO_HAND;
		}
	}

	if( event == EVENT_PAY_FLASHBACK_COSTS ){
		charge_mana_multi(player, MANACOST_XB(1, 1));
		if( spell_fizzled != 1 ){
			return GAPAID_REMOVE;
		}
	}

	return 0;
}

int card_gyre_engineer(int player, int card, event_t event){
	/*
	CARD_ID_GYRE_ENGINEER	19649
	Gyre Engineer	|1|G|U
	Creature - Vedalken Wizard 1/1
	|T: Add |G|U.
	*/
	return mana_producing_creature_multi(player, card, event, 0, MANACOST_GU(1,1));
}

	/*
	CARD_ID_HAAZDA_OFFICER	19650 => 0x200f14c card_herald_of_the_fair
	Haazda Officer	|2|W
	Creature - Human Soldier 3/2
	When ~ enters the battlefield, target creature you control gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_HACKROBAT	19651
	Hackrobat	|1|B|R
	Creature - Human Rogue 2/3
	Spectacle |B|R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	|B: ~ gains deathtouch until end of turn.
	|R: ~ gets +2/-2 until end of turn.
	*/

int card_hero_of_precinct_one(int player, int card, event_t event){
	/*
	CARD_ID_HERO_OF_PRECINCT_ONE	19652
	Hero of Precinct One	|1|W
	Creature - Human Warrior 2/2
	Whenever you cast a multicolored spell, create a 1/1 |Swhite Human creature token.
	*/

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_ANY);
		test.color_flag = F3_MULTICOLORED;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY )
		generate_token_by_id(player, card, CARD_ID_HUMAN);

	return 0;
}

int card_high_alert(int player, int card, event_t event){
	/*
	CARD_ID_HIGH_ALERT	19653
	High Alert	|1|W|U
	Enchantment
	Each creature you control assigns combat damage equal to its toughness rather than its power.
	Creatures you control can attack as though they didn't have defender.
	|2|W|U: Untap target creature.
	*/
	if( event == EVENT_ABILITIES && affected_card_controller == player && ! (is_humiliated(player, card, AL_STATIC)) ){
		get_card_instance(affected_card_controller, affected_card)->token_status |= STATUS_WALL_CAN_ATTACK;
	}
	if( !IS_GAA_EVENT(event) )
		return global_enchantment(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) )
			untap_card(get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XWU(2,1,1), 0, &td, "TARGET_CREATURE");
}

	/*
	CARD_ID_HUMONGULUS	19654 => 0x2004021 card_aven_fleetwing
	Humongulus	|4|U
	Creature - Homunculus 2/5
	Hexproof (This creature can't be the target of spells or abilities your opponents control.)
	*/

int card_hydroid_krasis(int player, int card, event_t event){
	/*
	CARD_ID_HYDROID_KRASIS	19655
	Hydroid Krasis	|X|G|U
	Creature - Jellyfish Hydra Beast 0/0
	When you cast this spell, you gain half X life and draw half X cards. Round down each time.
	Flying, trample
	~ enters the battlefield with X +1/+1 counters on it.
	*/
  if (event == EVENT_CAST_SPELL && affect_me(player, card))
	{
		card_instance_t* inst = get_card_instance(player, card);

		generic_spell(player, card, event, GS_X_SPELL, NULL, NULL, 0, NULL);
		enters_the_battlefield_with_counters(player, card, event, COUNTER_P1_P1, inst->info_slot);

		if( ! is_token(player, card) && ! check_special_flags(player, card, SF_NOT_CAST) )
		{
		  gain_life(player, round_down_value(inst->info_slot));
		  draw_cards(player, round_down_value(inst->info_slot));
		}
	}

	return 0;
}

	/*
	CARD_ID_ILL_GOTTEN_INHERITANCE	19656
	Ill-Gotten Inheritance	|3|B
	Enchantment
	At the beginning of your upkeep, ~ deals 1 damage to each opponent and you gain 1 life.
	|5|B, Sacrifice ~: It deals 4 damage to target opponent and you gain 4 life.
	*/

	/*
	CARD_ID_IMMOLATION_SHAMAN	19657
	Immolation Shaman	|1|R
	Creature - Viashino Shaman 1/3
	Whenever an opponent activates an ability of an artifact, creature, or land that isn't a mana ability, ~ deals 1 damage to that player.
	|3|R|R: ~ gets +3/+3 and gains menace until end of turn.
	*/

	/*
	CARD_ID_IMPASSIONED_ORATOR	19658
	Impassioned Orator	|1|W
	Creature - Human Cleric 2/2
	Whenever another creature enters the battlefield under your control, you gain 1 life.
	*/

int card_imperious_oligarch(int player, int card, event_t event){
	/*
	CARD_ID_IMPERIOUS_OLIGARCH	19659
	Imperious Oligarch	|W|B
	Creature - Human Cleric 2/1
	Vigilance
	Afterlife 1 (When this creature dies, create a 1/1 white and black Spirit creature token with flying.)
	*/
	vigilance(player, card, event);
	afterlife(player, card, event, 1);
	return 0;
}

	/*
	CARD_ID_INCONGRUITY	19660
	Incongruity	|1|G|U(null-expansion)
	Instant
	Exile target creature. That creature's controller creates a 3/3 |Sgreen Frog Lizard creature token.
	*/

	/*
	CARD_ID_INCUBATION	19661
	Incubation	|GU(null-expansion)
	Sorcery
	Look at the top five cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	*/

int card_incubation_incongruity(int player, int card, event_t event){
	/*
	CARD_ID_INCUBATION_INCONGRUITY	19662
	Incubation // Incongruity	|GU|/|1|G|U
	Sorcery // Instant
	Look at the top five cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
	//
	Exile target creature. That creature's controller creates a 3/3 |Sgreen Frog Lizard creature token.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_PLAY_SECOND_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_INCUBATION, can_sorcery_be_played(player, event), 5, CARD_ID_INCONGRUITY, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL), 10);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			int amount = MIN(5, count_deck(player));
			if( amount ){
				test_definition_t this_test;
				new_default_test_definition(&this_test, TYPE_CREATURE, "Select a creature card.");
				this_test.create_minideck = amount;
				this_test.no_shuffle = 1;
				int selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
				if( IS_AI(player) && selected <= -1 ){
					this_test.type = TYPE_ANY;
					selected = new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_HAND, 0, AI_MAX_VALUE, &this_test);
				}
				if( selected > -1 ){
					reveal_card(player, card, player, selected);
					amount--;
				}
				if( amount > 0 ){
					put_top_x_on_bottom_in_random_order(player, amount);
				}
			}
		}
		if( (instance->info_slot & 2) ){
			if( valid_target(&td) ){
				kill_card(instance->targets[0].player, instance->targets[0].card, KILL_BURY);
				token_generation_t token;
				default_token_definition(player, card, CARD_ID_FROG_LIZARD, &token);
				token.t_player = instance->targets[0].player;
				token.pow = 3;
				token.tou = 3;
				generate_token(&token);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_INCUBATION, can_sorcery_be_played(player, event), 5, CARD_ID_INCONGRUITY, generic_spell(player, card, EVENT_CAN_CAST, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL), 10);
}

int card_incubation_druid(int player, int card, event_t event){
	/*
	CARD_ID_INCUBATION_DRUID	19663
	Incubation Druid	|1|G
	Creature - Elf Druid 0/2
	|T: Add one mana of any type that a land you control could produce. If ~ has a +1/+1 counter on it, add three mana of that type instead.
	|3|G|G: Adapt 3. (If this creature has no +1/+1 counters on it, put three +1/+1 counters on it.)
	*/

	int colors = get_color_of_mana_produced_by_id(get_id(player, card), COLOR_TEST_ANY_COLORED, player);
	int num = count_counters(player, card, COUNTER_P1_P1) ? 3 : 1;

	if( !IS_GAA_EVENT(event) )
		return mana_producing_creature_all_one_color(player, card, event, 24, colors, num);

	if( event == EVENT_CAN_ACTIVATE ){
		if( mana_producing_creature_all_one_color(player, card, event, 24, colors, num) )
			return 1;
		return adapt(player, card, event, 3, MANACOST_XG(3,2));
	}

	enum{
		CHOICE_MANA = 1,
		CHOICE_ADAPT
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() &&
			adapt(player, card, EVENT_CAN_ACTIVATE, 3, MANACOST_XG(3,2))
		){
			choice = CHOICE_ADAPT;
		}
		if( choice == CHOICE_ADAPT && player != AI ){
			choice = DIALOG(player, card, event, DLG_RANDOM, DLG_NO_STORAGE,
							"Get mana", 1, 1,
							"Adapt", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		card_instance_t* inst = get_card_instance(player, card);
		SET_BYTE0(inst->info_slot) = choice;
		if( choice == CHOICE_MANA ){
			if( BYTE1(inst->info_slot) == 1 )	// If activated to pay mana for adapt ability
				SET_BYTE0(inst->info_slot) = CHOICE_ADAPT;
			return mana_producing_creature_all_one_color(player, card, event, 24, colors, num);
		}
		if( choice == CHOICE_ADAPT ){
			SET_BYTE1(inst->info_slot) = 1;
			int rv = adapt(player, card, event, 3, MANACOST_XG(3,2));
			SET_BYTE1(inst->info_slot) = 0;
			return rv;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* inst = get_card_instance(player, card);
		if( BYTE0(inst->info_slot) == CHOICE_ADAPT ){
			card_instance_t* par = get_card_instance(inst->parent_controller, inst->parent_card);
			par->info_slot = 0;
			return adapt(player, card, event, 3, MANACOST_XG(3,2));
		}
	}

	return 0;
}

static int judith_the_scourge_diva_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_JUDITH_THE_SCOURGE_DIVA ){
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
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				test.type_flag = F1_NO_TOKEN;
				count_for_gfp_ability_and_store_values(player, card, event, player, 0, &test, GFPC_EXTRA_SKIP_TOKENS, 0);
			}
		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
		td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
		td.allow_cancel = 0;
		while( amount ){
			if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
				damage_target0(player, card, 1);
			}
			get_card_instance(player, card)->number_of_targets = 0;
			amount--;
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_judith_the_scourge_diva(int player, int card, event_t event){
	/*
	CARD_ID_JUDITH_THE_SCOURGE_DIVA	19664
	Judith, the Scourge Diva	|1|B|R
	Legendary Creature - Human Shaman 2/2
	Other creatures you control get +1/+0.
	Whenever a nontoken creature you control dies, ~ deals 1 damage to any target.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == judith_the_scourge_diva_effect){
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
			int legacy = create_targetted_legacy_effect(player, card, &judith_the_scourge_diva_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	boost_creature_type(player, card, event, -1, 1, 0, 0, BCT_CONTROLLER_ONLY);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;
	td.allow_cancel = 0;

	count_for_gfp_ability_and_store_values(player, card, event, player, TYPE_CREATURE, NULL, GFPC_EXTRA_SKIP_TOKENS, 0);

	if( resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY) ){
		card_instance_t* instance = get_card_instance(player, card);
		int amount = BYTE0(instance->targets[11].card);

		while( amount ){
			if( can_target(&td) && pick_target(&td, "TARGET_ANY") ){
				damage_target0(player, card, 1);
			}
			instance->number_of_targets = 0;
			amount--;
		}
	}
	return 0;
}

	/*
	CARD_ID_JUSTICIARS_PORTAL	19665
	Justiciar's Portal	|1|W
	Instant
	Exile target creature you control, then return that card to the battlefield under its owner's control. It gains first strike until end of turn.
	*/

int card_kayas_wrath(int player, int card, event_t event){
	/*
	CARD_ID_KAYAS_WRATH	19666
	Kaya's Wrath	|W|W|B|B
	Sorcery
	Destroy all creatures. You gain life equal to the number of creatures you controlled that were destroyed this way.
	*/
	if( event == EVENT_RESOLVE_GENERAL_EFFECT ){
		int counts = get_card_instance(player, card)->targets[10].player;
		gain_life(player, player == 0 ? LOWORD(counts) : HIWORD(counts));
		return 0;
	}

	if( !IS_GS_EVENT(player, card, event) )
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		destroy_all_and_count(player, card, ANYBODY, TYPE_CREATURE);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/*
	CARD_ID_KAYA_ORZHOV_USURPER	19667
	Kaya, Orzhov Usurper	|1|W|B
	Legendary Planeswalker - Kaya (3)
	+1: Exile up to two target cards from a single graveyard. You gain 2 life if at least one creature card was exiled this way.
	-1: Exile target nonland permanent with converted mana cost 1 or less.
	-5: ~ deals damage to target player equal to the number of cards that player owns in exile and you gain that much life.
	*/

	/*
	CARD_ID_KNIGHT_OF_SORROWS	19668
	Knight of Sorrows	|4|W
	Creature - Human Knight 3/3
	~ can block an additional creature each combat.
	Afterlife 1 (When this creature dies, create a 1/1 white and black Spirit creature token with flying.)
	*/

	/*
	CARD_ID_KNIGHT_OF_THE_LAST_BREATH	19669
	Knight of the Last Breath	|5|W|B
	Creature - Giant Knight 4/4
	|3, Sacrifice another nontoken creature: Create a 1/1 |Swhite and |Sblack Spirit creature token with flying.
	Afterlife 3 (When this creature dies, create three 1/1 white and black Spirit creature tokens with flying.)
	*/

int card_lavinia_azorius_renegade(int player, int card, event_t event){
	/*
	CARD_ID_LAVINIA_AZORIUS_RENEGADE	19670
	Lavinia, Azorius Renegade	|W|U
	Legendary Creature - Human Soldier 2/2
	Each opponent can't cast noncreature spells with converted mana cost greater than the number of lands that player controls.
	Whenever an opponent casts a spell, if no mana was spent to cast it, counter that spell.
	*/
	check_legend_rule(player, card, event);
	if (event == EVENT_MODIFY_COST_GLOBAL){
	  if ((affected_card_controller == -1 ? event_result : affected_card_controller) == 1-player && !is_what(affected_card_controller, affected_card, TYPE_CREATURE) && get_cmc(affected_card_controller, affected_card) > count_permanents_by_type(affected_card_controller, TYPE_LAND) && !(is_humiliated(player, card, AL_STATIC)) ){
		infinite_casting_cost();
		return 0;
	  }
	}
	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		card_instance_t* spell = get_card_instance(trigger_cause_controller, trigger_cause);
		int spent = 0;
		for( int color = 0; color <= COLOR_ARTIFACT; ++color ){
			spent += spell->ext->mana_paid_to_cast[color];
		}
		if( !spent && trigger_cause_controller == 1-player && !check_special_flags(trigger_cause_controller, trigger_cause, SF_NOT_CAST) )
			sp_ability_trigger(1-player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_ANY, 0, player, card);
	}

	if( event == EVENT_SP_ABILITY )
		real_counter_a_spell(player, card, trigger_cause_controller, trigger_cause);

	return 0;
}

	/*
	CARD_ID_LAWMAGES_BINDING	19671 => 0x20040d0 card_arrest
	Lawmage's Binding	|1|W|U
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature can't attack or block, and its activated abilities can't be activated.
	*/

int card_light_up_the_stage(int player, int card, event_t event){
	/*
	CARD_ID_LIGHT_UP_THE_STAGE	19672
	Light Up the Stage	|2|R
	Sorcery
	Spectacle |R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	Exile the top two cards of your library. Until the end of your next turn, you may play those cards.
	*/
	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_MODIFY_COST ){
		return 0;
	}

	spectacle(player, card, event, MANACOST_R(1));

	if(event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_ANY);

		exile_top_x_card_you_may_play_them(player, card, 2, &this_test, player, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);

		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/*
	CARD_ID_LUMBERING_BATTLEMENT	19673
	Lumbering Battlement	|4|W
	Creature - Beast 4/5
	Vigilance
	When ~ enters the battlefield, exile any number of other nontoken creatures you control until it leaves the battlefield.
	~ gets +2/+2 for each card exiled with it.
	*/

	/*
	CARD_ID_MACABRE_MOCKERY	19674
	Macabre Mockery	|2|B|R
	Instant
	Put target creature card from an opponent's graveyard onto the battlefield under your control. It gets +2/+0 and gains haste until end of turn. Sacrifice it at the beginning of the next end step.
	*/

int card_mass_manipulation(int player, int card, event_t event){
	/*
	CARD_ID_MASS_MANIPULATION	19675
	Mass Manipulation	|X|X|U|U|U|U
	Sorcery
	Gain control of X target creatures and/or planeswalkers.
	*/
	if( ! IS_GS_EVENT(player, card, event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE | TARGET_TYPE_PLANESWALKER);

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
		pick_up_to_n_targets(&td, "TARGET_CREATURE_OR_PLANESWALKER", max_targets);

		if( event == EVENT_CHANGE_TARGET ){
			if( instance->targets[0].card != -1 ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
		}
	}

	if( event == EVENT_RESOLVE_SPELL ){
		int i;
		for (i = 0; i < instance->number_of_targets; i++){
			if( validate_target(player, card, &td, i) ){
				gain_control_permanently(player, get_card_instance(player, card)->targets[i].player, get_card_instance(player, card)->targets[i].card);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

	/*
	CARD_ID_MESMERIZING_BENTHID	19676
	Mesmerizing Benthid	|3|U|U
	Creature - Octopus 4/5
	When ~ enters the battlefield, create two 0/2 |Sblue Illusion creature tokens with "Whenever this creature blocks a creature, that creature doesn't untap during its controller's next untap step."
	~ has hexproof as long as you control an Illusion.
	*/

	/*
	CARD_ID_MINISTRANT_OF_OBLIGATION	19677	=> 0x2011f00 card_debtors_transport
	Ministrant of Obligation	|2|W
	Creature - Human Cleric 2/1
	Afterlife 2 (When this creature dies, create two 1/1 white and black Spirit creature tokens with flying.)
	*/

int card_mirror_march(int player, int card, event_t event){
	/*
	CARD_ID_MIRROR_MARCH	19678
	Mirror March	|5|R
	Enchantment
	Whenever a nontoken creature enters the battlefield under your control, flip a coin until you lose a flip. For each flip you won, create a token that's a copy of that creature. Those tokens gain haste. Exile them at the beginning of the next end step.
	*/
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;
		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		int count = 0, result = 1;
		while( result == 1 ){
			result = flip_a_coin(player, card);
			if( result )
				count++;
		}
		token_generation_t token;
		copy_token_definition(player, card, &token, trigger_cause_controller, trigger_cause);
		token.qty = count;
		token.legacy = 1;
		token.special_code_for_legacy = &haste_and_remove_eot;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

	int card_mana_flare(int player, int card, event_t event);
	int card_nikya_of_the_old_ways(int player, int card, event_t event){
	/*
	CARD_ID_NIKYA_OF_THE_OLD_WAYS	19679
	Nikya of the Old Ways	|3|R|G
	Legendary Creature - Centaur Druid 5/5
	You can't cast noncreature spells.
	Whenever you tap a land for mana, add one mana of any type that land produced.
	*/
	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) ){
		if( affected_card_controller == player && ! is_what(affected_card_controller, affected_card, TYPE_CREATURE | TYPE_LAND) ){
			infinite_casting_cost();
		}
	}

	return card_mana_flare(player, card, event);
}

	/*
	CARD_ID_NOXIOUS_GROODION	19680 => 0x2005bdd card_deadly_recluse
	Noxious Groodion	|2|B
	Creature - Beast 2/2
	Deathtouch
	*/

	/*
	CARD_ID_OPEN_THE_GATES	19681
	Open the Gates	|G
	Sorcery
	Search your library for a basic land card or Gate card, reveal it, put it into your hand, then shuffle your library.
	*/

int card_orzhov_enforcer(int player, int card, event_t event){
	/*
	CARD_ID_ORZHOV_ENFORCER	19682
	Orzhov Enforcer	|1|B
	Creature - Human Rogue 1/2
	Deathtouch
	Afterlife 1 (When this creature dies, create a 1/1 white and black Spirit creature token with flying.)
	*/
	deathtouch(player, card, event);
	afterlife(player, card, event, 1);
	return 0;
}

	/*
	CARD_ID_ORZHOV_LOCKET	19683 => 0x2010a06 gnr_locket
	Orzhov Locket	|3
	Artifact
	|T: Add |W or |B.
	|WB|WB|WB|WB, |T, Sacrifice ~: Draw two cards.
	*/

	/*
	CARD_ID_ORZHOV_RACKETEERS	19684
	Orzhov Racketeers	|4|B
	Creature - Human Rogue 3/2
	Whenever ~ deals combat damage to a player, that player discards a card.
	Afterlife 2 (When this creature dies, create two 1/1 white and black Spirit creature tokens with flying.)
	*/

	/*
	CARD_ID_PERSISTENT_PETITIONERS	19685
	Persistent Petitioners	|1|U
	Creature - Human Advisor 1/3
	|1, |T: Target player puts the top card of their library into their graveyard.
	Tap four untapped Advisors you control: Target player puts the top twelve cards of their library into their graveyard.
	A deck can have any number of cards named ~.
	*/

	/*
	CARD_ID_PESTILENT_SPIRIT	19686
	Pestilent Spirit	|2|B
	Creature - Spirit 3/2
	Menace, deathtouch
	Instant and sorcery spells you control have deathtouch. (Any amount of damage they deal to a creature is enough to destroy it.)
	*/

	/*
	CARD_ID_PITILESS_PONTIFF	19687
	Pitiless Pontiff	|W|B
	Creature - Vampire Cleric 2/2
	|1, Sacrifice another creature: ~ gains deathtouch and indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.)
	*/

	/*
	CARD_ID_PLAGUE_WIGHT	19688
	Plague Wight	|1|B
	Creature - Zombie 2/1
	Whenever ~ becomes blocked, each creature blocking it gets -1/-1 until end of turn.
	*/

int card_plaza_of_harmony(int player, int card, event_t event){
	/*
	CARD_ID_PLAZA_OF_HARMONY	19689
	Plaza of Harmony	""
	Land
	When ~ enters the battlefield, if you control two or more Gates, you gain 3 life.
	|T: Add |C.
	|T: Add one mana of any type that a Gate you control could produce.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY )
		if( count_subtype(player, -1, SUBTYPE_GATE) >= 2 )
			gain_life(player, 3);

	if( event == EVENT_RESOLVE_SPELL ){
		int colors = get_color_of_mana_produced_by_id(get_id(player, card), COLOR_TEST_ANY_COLORED, player);
		if (colors < 0){
			colors = 0;
		}
		play_land_sound_effect_force_color(player, card, colors);
		return 0;	// so mana_producer() doesn't play the colorless sound
	}

	return mana_producer(player, card, event);
}

int card_precognitive_perception(int player, int card, event_t event){
	/*
	CARD_ID_PRECOGNITIVE_PERCEPTION	19690
	Precognitive Perception	|3|U|U
	Instant
	Draw three cards.
	Addendum - If you cast this spell during your main phase, instead scry 3, then draw three cards.
	*/
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		if(current_turn == player && (current_phase == PHASE_MAIN1 || current_phase == PHASE_MAIN2))
			scry(player, 3);
		draw_cards(player, 3);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_priest_of_forgotten_gods(int player, int card, event_t event){
	/*
	CARD_ID_PRIEST_OF_FORGOTTEN_GODS	19691
	Priest of Forgotten Gods	|1|B
	Creature - Human Cleric 1/2
	|T, Sacrifice two other creatures: Any number of target players each lose 2 life and sacrifice a creature. You add |B|B and draw a card.
	*/
	if( !IS_GAA_EVENT(event) )
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.allow_cancel = 3;

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select another creature to sacrifice.");
	test.not_me = 1;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		test.qty = 2;
		return new_can_sacrifice_as_cost(player, card, &test) && generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_CAN_TARGET, MANACOST0, 0, &td, NULL);
	}

	if( event == EVENT_ACTIVATE ){
		instance->number_of_targets = 0;
		if (new_sacrifice(player, card, player, SAC_AS_COST, &test) && new_sacrifice(player, card, player, SAC_AS_COST | SAC_NO_CANCEL, &test)){
			tap_card(player, card);
			while (can_target(&td)){
				if (!new_pick_target(&td, "TARGET_PLAYER", -1, 0)){
					if (instance->targets[instance->number_of_targets].card == -1)	// picked cancel, not done
						cancel = 1;
					return 0;
				}

				if (td.allowed_controller == ANYBODY){
					if (IS_AI(player) && instance->targets[0].player == 1-player)
						break;
					else
						td.allowed_controller = td.preferred_controller = 1 - instance->targets[0].player;
				}
				else
					break;
			}
		}
	}
	if (event == EVENT_RESOLVE_ACTIVATION){
		int i;
		for (i = 0; i < instance->number_of_targets; ++i)
			if (validate_target(player, card, &td, i)){
				new_sacrifice(player, card, instance->targets[i].player, SAC_AS_COST | SAC_NO_CANCEL, &test);
				lose_life(instance->targets[i].player, 2);
			}
		produce_mana(player, COLOR_BLACK, 2);
		draw_a_card(player);

		kill_card(player, card, KILL_DESTROY);
	}

	return 0;
}

int card_prime_speaker_vannifar(int player, int card, event_t event){
	/*
	CARD_ID_PRIME_SPEAKER_VANNIFAR	19692
	Prime Speaker Vannifar	|2|G|U
	Legendary Creature - Elf Ooze Wizard 2/4
	|T, Sacrifice another creature: Search your library for a creature card with converted mana cost equal to 1 plus the sacrificed creature's converted mana cost, put that card onto the battlefield, then shuffle your library. Activate this ability only any time you could cast a sorcery.
	*/
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_CREATURE, "Select a creature to sacrifice.");
	test.not_me = 1;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, GAA_UNTAPPED | GAA_SACRIFICE_CREATURE | GAA_CAN_SORCERY_BE_PLAYED | GAA_NOT_ME_AS_TARGET |
											GAA_DO_NOT_RECALCULATE_ACTIVATION_COST, MANACOST0, 0, NULL, NULL);
	}

	if( event == EVENT_ACTIVATE){
		int sac = new_sacrifice(player, card, player, SAC_AS_COST | SAC_JUST_MARK | SAC_RETURN_CHOICE, &test);
		if( sac ){
			add_state(player, card, STATE_TAPPED);
			instance->info_slot = get_cmc(BYTE2(sac), BYTE3(sac));
			if( instance->info_slot < 6 ){
				ai_modifier += (instance->info_slot * 8);
			}
			kill_card(BYTE2(sac), BYTE3(sac), KILL_SACRIFICE);
			tapped_for_mana_color = -1;
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		int amount = instance->info_slot;

		test_definition_t test2;
		default_test_definition(&test2, TYPE_CREATURE);
		test2.cmc = amount+1;
		scnprintf(test2.message, 100, "Select a creature card with CMC %d.", amount + 1);

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 0, AI_MAX_VALUE, &test2);
	}

	return 0;
}

	/*
	CARD_ID_PROWLING_CARACAL	19693
	Prowling Caracal	|1|W
	Creature - Cat 3/1
	*/

	/*
	CARD_ID_PRYING_EYES	19694 => 0x20077df card_thoughtflare
	Prying Eyes	|4|U|U
	Instant
	Draw four cards, then discard two cards.
	*/

int card_pteramander(int player, int card, event_t event){
	/*
	CARD_ID_PTERAMANDER	19695
	Pteramander	|U
	Creature - Salamander Drake 1/1
	Flying
	|7|U: Adapt 4. This ability costs |1 less to activate for each instant and sorcery card in your graveyard. (If this creature has no +1/+1 counters on it, put four +1/+1 counters on it.)
	*/
	if( !IS_GAA_EVENT(event) )
		return 0;

	int cless = 7 - count_graveyard_by_type(player, TYPE_SPELL);

	return adapt(player, card, event, 4, MANACOST_XU(MAX(0, cless), 1));
}

	/*
	CARD_ID_QUENCH	19696
	Quench	|1|U
	Instant
	Counter target spell unless its controller pays |2.
	*/

	/*
	CARD_ID_RAFTER_DEMON	19697
	Rafter Demon	|2|B|R
	Creature - Demon 4/2
	Spectacle |3|B|R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	When ~ enters the battlefield, if its spectacle cost was paid, each opponent discards a card.
	*/

	/*
	CARD_ID_RAGEFIRE	19698
	Ragefire	|1|R
	Sorcery
	~ deals 3 damage to target creature.
	*/

int card_rakdos_firewheeler(int player, int card, event_t event){
	/*
	CARD_ID_RAKDOS_FIREWHEELER	19699
	Rakdos Firewheeler	|B|B|R|R
	Creature - Human Rogue 4/3
	When ~ enters the battlefield, it deals 2 damage to target opponent and 2 damage to up to one target creature or planeswalker.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td_opp;
		default_target_definition(player, card, &td_opp, 0);
		td_opp.zone = TARGET_ZONE_PLAYERS;
		td_opp.allowed_controller = 1-player;
		if (can_target(&td_opp) && pick_target(&td_opp, "TARGET_OPPONENT")){
			card_instance_t* instance = get_card_instance(player, card);

			target_definition_t td_creature_or_planeswalker;
			default_target_definition(player, card, &td_creature_or_planeswalker, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);

			if (can_target(&td_creature_or_planeswalker) && new_pick_target(&td_creature_or_planeswalker, "TARGET_CREATURE_OR_PLANESWALKER", 1, 0)){
				damage_target0(player, card, 2);
				damage_creature(instance->targets[1].player, instance->targets[1].card, 2, player, card);
			}
			else
				damage_target0(player, card, 2);

			instance->number_of_targets = 0;
		}
	}
	return  0;
}

	/*
	CARD_ID_RAKDOS_LOCKET	19700 => 0x2010a06 gnr_locket
	Rakdos Locket	|3
	Artifact
	|T: Add |B or |R.
	|BR|BR|BR|BR, |T, Sacrifice ~: Draw two cards.
	*/

	/*
	CARD_ID_RAKDOS_ROUSTABOUT	19701
	Rakdos Roustabout	|1|B|R
	Creature - Ogre Warrior 3/2
	Whenever ~ becomes blocked, it deals 1 damage to the player or planeswalker it's attacking.
	*/

	/*
	CARD_ID_RAKDOS_TRUMPETER	19702
	Rakdos Trumpeter	|1|B
	Creature - Human Shaman 1/3
	Menace (This creature can't be blocked except by two or more creatures.)
	|3|R: ~ gets +2/+0 until end of turn.
	*/

int card_rakdos_the_showstopper(int player, int card, event_t event){
	/*
	CARD_ID_RAKDOS_THE_SHOWSTOPPER	19703
	Rakdos, the Showstopper	|4|B|R
	Legendary Creature - Demon 6/6
	Flying, trample
	When ~ enters the battlefield, flip a coin for each creature that isn't a Demon, Devil, or Imp. Destroy each creature whose coin comes up tails.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int marked[2][150];
		int count[2] = {0,0};
		APNAP(p,{
					int c;
					for(c=active_cards_count[p]-1; c>-1; c--){
						if( in_play(p, c) && is_what(p, c, TYPE_CREATURE) && !has_subtype(p, c, SUBTYPE_DEMON) && !has_subtype(p, c, SUBTYPE_DEVIL) && !has_subtype(p, c, SUBTYPE_IMP) ){
							add_status(p, c, STATUS_RED_BORDER);
							if( flip_a_coin(player, card) ){	//Would probably be better to just duplicate this function, except with an internal_rand() instead of all the flips
								marked[p][count[p]] = c;
								count[p]++;
							}
							remove_status(p, c, STATUS_RED_BORDER);
						}
					}
				};
		);
		APNAP(p,{
					if( count[p] ){
						int i;
						for(i=0;i<count[p];i++){
							kill_card(p, marked[p][i], KILL_DESTROY);
						}
					}
				};
		);
	}
	return 0;
}

	/*
	CARD_ID_RALLY_TO_BATTLE	19704
	Rally to Battle	|3|W
	Instant
	Creatures you control get +1/+3 until end of turn. Untap them.
	*/

	/*
	CARD_ID_RAMPAGE_OF_THE_CLANS	19705
	Rampage of the Clans	|3|G
	Instant
	Destroy all artifacts and enchantments. For each permanent destroyed this way, its controller creates a 3/3 |Sgreen Centaur creature token.
	*/

	/*
	CARD_ID_RAMPAGING_RENDHORN	19706
	Rampaging Rendhorn	|4|G
	Creature - Beast 4/4
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	*/

	/*
	CARD_ID_RAVAGER_WURM	19707
	Ravager Wurm	|3|R|G|G
	Creature - Wurm 4/5
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	When ~ enters the battlefield, choose up to one -
	* ~ fights target creature you don't control.
	* Destroy target land with an activated ability that isn't a mana ability.
	*/

	/*
	CARD_ID_REGENESIS	19708
	Regenesis	|3|G|G
	Instant
	Return up to two target permanent cards from your graveyard to your hand.
	*/

	/*
	CARD_ID_REPLICATE	19709
	Replicate	|1|G|U(null-expansion)
	Sorcery
	Create a token that's a copy of target creature you control.
	*/

	/*
	CARD_ID_REPUDIATE	19710
	Repudiate	|GU|GU(null-expansion)
	Instant
	Counter target activated or triggered ability. (Mana abilities can't be targeted.)
	*/
static int can_counter_activated_or_triggered_ability(int player, int card, event_t event){
	if( can_counter_activated_ability(player, card, event, NULL) || can_counter_triggered_ability(player, card, event, NULL) )
		return 99;
	return 0;
}
int card_repudiate_replicate(int player, int card, event_t event){
	/*
	CARD_ID_REPUDIATE_REPLICATE	19711
	Repudiate // Replicate	|GU|GU|/|1|G|U
	Instant // Sorcery
	Counter target activated or triggered ability. (Mana abilities can't be targeted.)
	//
	Create a token that's a copy of target creature you control.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;

	card_instance_t *instance = get_card_instance(player, card);

	if( event == EVENT_PLAY_FIRST_HALF ){
		if (instance->targets[9].card == 1)
			cast_counter_activated_ability(player, card, 0);
		else if (instance->targets[9].card == 2)
			cast_counter_triggered_ability(player, card, 0);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET | GS_LITERAL_PROMPT, &td, "Select target creature you control.", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_REPUDIATE, can_counter_activated_or_triggered_ability(player, card, event), 10, CARD_ID_REPLICATE, can_target(&td) && can_sorcery_be_played(player, event), 8);
	}

	if(event == EVENT_CAN_CAST){
		if( can_counter_activated_ability(player, card, event, NULL) )
			instance->targets[9].card = 1;
		if( can_counter_triggered_ability(player, card, event, NULL) )
			instance->targets[9].card = 2;
	}

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			if (instance->targets[9].card == 1)
				resolve_counter_activated_ability(player, card, NULL, 0);
			else if (instance->targets[9].card == 2)
				resolve_counter_triggered_ability(player, card, NULL, 0);
		}
		if( (instance->info_slot & 2) && valid_target(&td) ){
			copy_token(player, card, player, instance->targets[0].card);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_REPUDIATE, can_counter_activated_or_triggered_ability(player, card, event), 10, CARD_ID_REPLICATE, can_target(&td) && can_sorcery_be_played(player, event), 8);
}

	/*
	CARD_ID_RESOLUTE_WATCHDOG	19712
	Resolute Watchdog	|W
	Creature - Hound 1/3
	Defender
	|1, Sacrifice ~: Target creature you control gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.)
	*/

	/*
	CARD_ID_REVENGE	19713
	Revenge	|4|W|B(null-expansion)
	Sorcery
	Double your life total. Target opponent loses half their life, rounded up.
	*/

	/*
	CARD_ID_REVIVAL	19714
	Revival	|WB|WB(null-expansion)
	Sorcery
	Return target creature card with converted mana cost 3 or less from your graveyard to the battlefield.
	*/

int card_revival_revenge(int player, int card, event_t event){
	/*
	CARD_ID_REVIVAL_REVENGE	19715
	Revival // Revenge	|WB|WB|/|4|W|B
	Sorcery // Sorcery
	Return target creature card with converted mana cost 3 or less from your graveyard to the battlefield.
	//
	Double your life total. Target opponent loses half their life, rounded up.
	*/
	char msg[100] = "Select a creature card with CMC 3 or less.";
	test_definition_t this_test;
	new_default_test_definition(&this_test, TYPE_CREATURE, msg);
	this_test.cmc = 4;
	this_test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;

	target_definition_t td;
	default_target_definition(player, card, &td, 0);
	td.zone = TARGET_ZONE_PLAYERS;
	td.allowed_controller = 1-player;

	if( event == EVENT_PLAY_FIRST_HALF ){
		return generic_spell(player, card, EVENT_CAST_SPELL, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test);
	}

	if( event == EVENT_PLAY_SECOND_HALF ){
		new_pick_target(&td, "TARGET_OPPONENT", 0, 1);
		return 0;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_REVIVAL, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test), 5, CARD_ID_REVENGE, can_target(&td), 10);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			int selected = validate_target_from_grave_source(player, card, player, 0);
			if( selected != -1 ){
				reanimate_permanent(player, card, player, selected, REANIMATE_DEFAULT);
			}
		}
		if( (instance->info_slot & 2) ){
			gain_life(player, life[player]);
			if(valid_target(&td))
				lose_life(instance->targets[0].player, round_up_value(life[instance->targets[0].player]));
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_REVIVAL, generic_spell(player, card, EVENT_CAN_CAST, GS_GRAVE_RECYCLER, NULL, NULL, 1, &this_test), 5, CARD_ID_REVENGE, can_target(&td), 10);
}

int card_rhythm_of_the_wild(int player, int card, event_t event){
	/*
	CARD_ID_RHYTHM_OF_THE_WILD	19716
	Rhythm of the Wild	|1|R|G
	Enchantment
	Creature spells you control can't be countered.
	Nontoken creatures you control have riot. (They enter the battlefield with your choice of a +1/+1 counter or haste.)
	*/
	type_uncounterable(player, card, event, player, TYPE_CREATURE, NULL);
	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = F1_NO_TOKEN;

		if( new_specific_cip(player, card, event, player, RESOLVE_TRIGGER_MANDATORY, &test) )
		{
			int choice = DIALOG(trigger_cause_controller, trigger_cause, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_CANCEL,
								"+1/+1 counter", 1, 5,
								"Haste", 1, 5);
			if( choice == 1 )
				add_1_1_counter(trigger_cause_controller, trigger_cause, trigger_cause_controller, trigger_cause);
			if( choice == 2 ){
				card_instance_t* instance = get_card_instance(trigger_cause_controller, trigger_cause);
				pump_ability_until_eot_no_repeat(player, card, trigger_cause_controller, trigger_cause, KEYWORD_0, SP_KEYWORD_DOES_NOT_END_AT_EOT | SP_KEYWORD_HASTE);
				if( !(is_humiliated(trigger_cause_controller, trigger_cause, AL_KEY)) )
					instance->state &= ~STATE_SUMMON_SICK;
			}
		}
	}

	return global_enchantment(player, card, event);
}

int card_rix_maadi_reveler(int player, int card, event_t event){
	/*
	CARD_ID_RIX_MAADI_REVELER	19717
	Rix Maadi Reveler	|1|R
	Creature - Human Shaman 2/2
	Spectacle |2|B|R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	When ~ enters the battlefield, discard a card, then draw a card. If ~'s spectacle cost was paid, instead discard your hand, then draw three cards.
	*/
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if (event == EVENT_ETB_ABILITY){
		if( !spectacle_paid(player, card) ){
			discard(player, 0, player);
			draw_a_card(player);
		}
		else{
			new_discard_all(player, player);
			draw_cards(player, 3);
			get_card_instance(player, card)->info_slot = 0;
		}
	}


	return spectacle(player, card, event, MANACOST_XBR(2, 1, 1));

}

	/*
	CARD_ID_RUBBLE_READING	19718
	Rubble Reading	|3|R
	Sorcery
	Destroy target land. Scry 2.
	*/

	/*
	CARD_ID_RUBBLE_SLINGER	19719 => 0x2001169 card_oversoul_of_dusk
	Rubble Slinger	|2|RG
	Creature - Human Warrior 2/3
	Reach
	*/

	/*
	CARD_ID_RUBBLEBELT_RECLUSE	19720 => 0x20025c8 card_berserkers_of_blood_ridge
	Rubblebelt Recluse	|4|R
	Creature - Ogre Berserker 6/5
	~ attacks each combat if able.
	*/

	/*
	CARD_ID_RUBBLEBELT_RUNNER	19721
	Rubblebelt Runner	|1|R|G
	Creature - Viashino Warrior 3/3
	~ can't be blocked by creature tokens.
	*/

	/*
	CARD_ID_RUMBLING_RUIN	19722
	Rumbling Ruin	|5|R
	Creature - Elemental 6/6
	When ~ enters the battlefield, count the number of +1/+1 counters on creatures you control. Creatures your opponents control with power less than or equal to that number can't block this turn.
	*/

	/*
	CARD_ID_SAGES_ROW_SAVANT	19723 => 0x200ae58 card_horizon_scholar
	Sage's Row Savant	|1|U
	Creature - Vedalken Wizard 2/1
	When ~ enters the battlefield, scry 2.
	*/

	/*
	CARD_ID_SAGITTARS_VOLLEY	19724
	Sagittars' Volley	|2|G
	Instant
	Destroy target creature with flying. ~ deals 1 damage to each creature with flying your opponents control.
	*/

	/*
	CARD_ID_SARULI_CARETAKER	19725 => 0x2001222 card_springleaf_drum
	Saruli Caretaker	|G
	Creature - Dryad 0/3
	Defender
	|T, Tap an untapped creature you control: Add one mana of any color.
	*/

int card_sauroform_hybrid(int player, int card, event_t event){
	/*
	CARD_ID_SAUROFORM_HYBRID	19726
	Sauroform Hybrid	|1|G
	Creature - Human Lizard Warrior 2/2
	|4|G|G: Adapt 4. (If this creature has no +1/+1 counters on it, put four +1/+1 counters on it.)
	*/
	return adapt(player, card, event, 4, MANACOST_XG(4, 2));
}

	/*
	CARD_ID_SAVAGE_SMASH	19727
	Savage Smash	|1|R|G
	Sorcery
	Target creature you control gets +2/+2 until end of turn. It fights target creature you don't control. (Each deals damage equal to its power to the other.)
	*/

	/*
	CARD_ID_SCORCHMARK	19728 => 0x20081d0 card_magma_spray
	Scorchmark	|1|R
	Instant
	~ deals 2 damage to target creature. If that creature would die this turn, exile it instead.
	*/

	/*
	CARD_ID_SCREAMING_SHIELD	19729
	Screaming Shield	|1
	Artifact - Equipment
	Equipped creature gets +0/+3 and has "|2, |T: Target player puts the top three cards of their library into their graveyard."
	Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.)
	*/

	/*
	CARD_ID_SCUTTLEGATOR	19730
	Scuttlegator	|4|GU|GU
	Creature - Crab Turtle Crocodile 6/6
	Defender
	|6|GU|GU: Adapt 3. (If this creature has no +1/+1 counters on it, put three +1/+1 counters on it.)
	As long as ~ has a +1/+1 counter on it, it can attack as though it didn't have defender.
	*/

	/*
	CARD_ID_SENATE_COURIER	19731
	Senate Courier	|2|U
	Creature - Bird 1/4
	Flying
	|1|W: ~ gains vigilance until end of turn.
	*/

	/*
	CARD_ID_SENATE_GRIFFIN	19732
	Senate Griffin	|2|WU|WU
	Creature - Griffin 3/2
	Flying
	When ~ enters the battlefield, scry 1.
	*/

	/*
	CARD_ID_SENATE_GUILDMAGE	19733
	Senate Guildmage	|W|U
	Creature - Human Wizard 2/2
	|W, |T: You gain 2 life.
	|U, |T: Draw a card, then discard a card.
	*/

	/*
	CARD_ID_SENTINELS_MARK	19734
	Sentinel's Mark	|1|W
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature gets +1/+2 and has vigilance.
	Addendum - When ~ enters the battlefield, if you cast it during your main phase, enchanted creature gains lifelink until end of turn.
	*/

int card_seraph_of_the_scales(int player, int card, event_t event){
	/*
	CARD_ID_SERAPH_OF_THE_SCALES	19735
	Seraph of the Scales	|2|W|B
	Creature - Angel 4/3
	Flying
	|W: ~ gains vigilance until end of turn.
	|B: ~ gains deathtouch until end of turn.
	Afterlife 2 (When this creature dies, create two 1/1 white and black Spirit creature tokens with flying.)
	*/
	afterlife(player, card, event, 2);

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	enum{
		CHOICE_VIGILANCE = 1,
		CHOICE_DEATHTOUCH
	};

	if( event == EVENT_CAN_ACTIVATE ){
		return generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL) || generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL);
	}

	if(event == EVENT_ACTIVATE ){
			int ab_vigilance = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_W(1), 0, NULL, NULL);
			int ab_deathtouch = generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, 0, MANACOST_B(1), 0, NULL, NULL);
			int prev_key = get_card_instance(player, card)->targets[1].card > -1 ?
							get_card_instance(player, card)->targets[1].card : 0;
			int priority_vigilance = current_phase <= PHASE_MAIN1 &&
										!(check_for_special_ability(player, card, SP_KEYWORD_VIGILANCE) || (prev_key & SP_KEYWORD_VIGILANCE)) ?
										10 : 1;
			int priority_deathtouch = current_phase == PHASE_AFTER_BLOCKING && ! is_unblocked(player, card) && 
										!(check_for_special_ability(player, card, SP_KEYWORD_DEATHTOUCH) || (prev_key & SP_KEYWORD_DEATHTOUCH)) ?
										10 : 1;
			int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1,
								"Vigilance",	ab_vigilance,	priority_vigilance,
								"Deathtouch",	ab_deathtouch,	priority_deathtouch);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
			if( choice == CHOICE_VIGILANCE )
				return generic_activated_ability(player, card, event, 0, MANACOST_W(1), 0, NULL, NULL);
			if( choice == CHOICE_DEATHTOUCH )
				return generic_activated_ability(player, card, event, 0, MANACOST_B(1), 0, NULL, NULL);
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->info_slot == CHOICE_VIGILANCE ){
			return generic_shade(player, card, event, 0, MANACOST_W(1), 0, 0, 0, SP_KEYWORD_VIGILANCE);
		}
		if( instance->info_slot == CHOICE_DEATHTOUCH ){
			return generic_shade(player, card, event, 0, MANACOST_B(1), 0, 0, 0, SP_KEYWORD_DEATHTOUCH);
		}
	}

	return 0;
}

	/*
	CARD_ID_SHARKTOCRAB	19736
	Sharktocrab	|2|G|U
	Creature - Fish Octopus Crab 4/4
	|2|G|U: Adapt 1. (If this creature has no +1/+1 counters on it, put a +1/+1 counter on it.)
	Whenever one or more +1/+1 counters are put on ~, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step.
	*/

int card_shimmer_of_possibility(int player, int card, event_t event){
	/*
	CARD_ID_SHIMMER_OF_POSSIBILITY	19737
	Shimmer of Possibility	|1|U
	Sorcery
	Look at the top four cards of your library. Put one of them into your hand and the rest on the bottom of your library in a random order.
	*/
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		ai_modifier += (current_turn == 1-player && current_phase >= PHASE_MAIN2 ? 48 : 24);
	}

	if(event == EVENT_RESOLVE_SPELL){
		impulse_effect(player, 4, 3);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

	/*
	CARD_ID_SILHANA_WAYFINDER	19738
	Silhana Wayfinder	|1|G
	Creature - Elf Scout 2/1
	When ~ enters the battlefield, look at the top four cards of your library. You may reveal a creature or land card from among them and put it on top of your library. Put the rest on the bottom of your library in a random order.
	*/

int card_simic_ascendancy(int player, int card, event_t event){
	/*
	CARD_ID_SIMIC_ASCENDANCY	19739
	Simic Ascendancy	|G|U
	Enchantment
	|1|G|U: Put a +1/+1 counter on target creature you control.
	Whenever one or more +1/+1 counters are put on a creature you control, put that many growth counters on ~.
	At the beginning of your upkeep, if ~ has twenty or more growth counters on it, you win the game.
	*/
	upkeep_trigger_ability(player, card, event, player);
	enable_xtrigger_flags |= ENABLE_XTRIGGER_1_1_COUNTERS;

	if( event == EVENT_UPKEEP_TRIGGER_ABILITY && count_counters(player, card, COUNTER_GROWTH) >= 20)
		lose_the_game(1-player);

	if( xtrigger_condition() == XTRIGGER_1_1_COUNTERS && affect_me(player, card) && trigger_cause_controller == player &&
			player == reason_for_trigger_controller && !(is_humiliated(player, card, AL_TRIG)) ){
		if (event == EVENT_TRIGGER)
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		if (event == EVENT_RESOLVE_TRIGGER)
			add_counters(player, card, player, card, COUNTER_GROWTH, counters_added);
	}

	if(!IS_GAA_EVENT(event))
		return global_enchantment(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;
	td.preferred_controller = player;
	td.allow_cancel = 0;

	if( event == EVENT_RESOLVE_ACTIVATION && valid_target(&td) )
		add_1_1_counter(player, card, get_card_instance(player, card)->targets[0].player, get_card_instance(player, card)->targets[0].card);

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XGU(1,1,1), 0, &td, "TARGET_CREATURE_YOU_CONTROL");
}

	/*
	CARD_ID_SIMIC_LOCKET	19740 => 0x2010a06 gnr_locket
	Simic Locket	|3
	Artifact
	|T: Add |G or |U.
	|GU|GU|GU|GU, |T, Sacrifice ~: Draw two cards.
	*/

int card_skarrgan_hellkite(int player, int card, event_t event){
	/*
	CARD_ID_SKARRGAN_HELLKITE	19741
	Skarrgan Hellkite	|3|R|R
	Creature - Dragon 4/4
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Flying
	|3|R: ~ deals 2 damage divided as you choose among one or two targets. Activate this ability only if ~ has a +1/+1 counter on it.
	*/
	riot(player, card, event);

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if( event == EVENT_CAN_ACTIVATE ){
		if( !count_counters(player, card, COUNTER_P1_P1) )
			return 0;
		return generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(3, 1), 0, &td, "TARGET_ANY");
	}

	if( event == EVENT_ACTIVATE ){
		generic_activated_ability(player, card, event, GAA_CAN_TARGET, MANACOST_XR(3, 1), 0, &td, "TARGET_ANY");
		if( spell_fizzled != 1 ){
			new_pick_target(&td, "TARGET_ANY", 1, 1);
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		divide_damage(player, card, &td);
	}

	return 0;
}

	/*
	CARD_ID_SKATEWING_SPY	19742
	Skatewing Spy	|3|U
	Creature - Vedalken Rogue Mutant 2/3
	|5|U: Adapt 2. (If this creature has no +1/+1 counters on it, put two +1/+1 counters on it.)
	Each creature you control with a +1/+1 counter on it has flying.
	*/

int card_skewer_the_critics(int player, int card, event_t event){
	/*
	CARD_ID_SKEWER_THE_CRITICS	19743
	Skewer the Critics	|2|R
	Sorcery
	Spectacle |R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	~ deals 3 damage to any target.
	*/
	if( ! IS_GS_EVENT(player, card, event) && event != EVENT_MODIFY_COST ){
		return 0;
	}

	spectacle(player, card, event, MANACOST_R(1));

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_ANY", 1, NULL);
}

int card_skitter_eel(int player, int card, event_t event){
	/*
	CARD_ID_SKITTER_EEL	19744
	Skitter Eel	|3|U
	Creature - Fish Crab 3/3
	|2|U: Adapt 2. (If this creature has no +1/+1 counters on it, put two +1/+1 counters on it.)
	*/
	return adapt(player, card, event, 2, MANACOST_XU(2, 1));
}

	/*
	CARD_ID_SKY_TETHER	19745
	Sky Tether	|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature has defender and loses flying.
	*/

	/*
	CARD_ID_SLIMEBIND	19746
	Slimebind	|1|U
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature gets -4/-0.
	*/

	/*
	CARD_ID_SMELT_WARD_IGNUS	19747
	Smelt-Ward Ignus	|1|R
	Creature - Elemental 2/1
	|2|R, Sacrifice ~: Gain control of target creature with power 3 or less until end of turn. Untap that creature. It gains haste until end of turn. Activate this ability only any time you could cast a sorcery.
	*/

int card_smothering_tithe(int player, int card, event_t event){
	/*
	CARD_ID_SMOTHERING_TITHE	19748
	Smothering Tithe	|3|W
	Enchantment
	Whenever an opponent draws a card, that player may pay |2. If the player doesn't, you create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
	*/
	if (card_drawn_trigger(player, card, event, 1-player, RESOLVE_TRIGGER_MANDATORY)){
		charge_mana(1-player, COLOR_ANY, 2);
		if( spell_fizzled == 1 ){
			generate_token_by_id(player, card, CARD_ID_TREASURE);
		}
	}
	return global_enchantment(player, card, event);
}

int card_spawn_of_mayhem(int player, int card, event_t event){
	/*
	CARD_ID_SPAWN_OF_MAYHEM	19749
	Spawn of Mayhem	|2|B|B
	Creature - Demon 4/4
	Spectacle |1|B|B (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	Flying, trample
	At the beginning of your upkeep, ~ deals 1 damage to each player. Then if you have 10 or less life, put a +1/+1 counter on ~.
	*/
	if( trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) && reason_for_trigger_controller == player &&
		player == current_turn && !(is_humiliated(player, card, AL_TRIG)) ){
		int count = count_upkeeps(current_turn);
		if(event == EVENT_TRIGGER && count > 0){
			event_result |= RESOLVE_TRIGGER_MANDATORY;
		}
		else if(event == EVENT_RESOLVE_TRIGGER){
			while( count > 0 && in_play(player, card) ){
				APNAP(p,{damage_player(p, 1, player, card);};);
				count--;
			}
		}
		else{	//event == EVENT_END_TRIGGER ; we need to wait for the damage to resolve. Not exactly right, since multiple upkeeps won't evaluate the life total separately.
			while( count > 0 && in_play(player, card) ){
				if( life[player] <= 10 )
					add_1_1_counter(player, card, player, card);
				count--;
			}
		}
	}

	return spectacle(player, card, event, MANACOST_XB(1, 2));
}

	/*
	CARD_ID_SPEAR_SPEWER	19750
	Spear Spewer	|R
	Creature - Goblin Warrior 0/2
	Defender
	|T: ~ deals 1 damage to each player.
	*/

	/*
	CARD_ID_SPHINX_OF_FORESIGHT	19751 -> eldritch_moon.c::geist_of_the_archives
	Sphinx of Foresight	|2|U|U
	Creature - Sphinx 4/4
	You may reveal this card from your opening hand. If you do, scry 3 at the beginning of your first upkeep.
	Flying
	At the beginning of your upkeep, scry 1.
	*/

	/*
	CARD_ID_SPHINX_OF_NEW_PRAHV	19752
	Sphinx of New Prahv	|W|W|U|U
	Creature - Sphinx 4/3
	Flying, vigilance
	Spells your opponents cast that target ~ cost |2 more to cast.
	*/

int card_sphinx_of_the_guildpact(int player, int card, event_t event){
	/*
	CARD_ID_SPHINX_OF_THE_GUILDPACT	19753
	Sphinx of the Guildpact	|7
	Artifact Creature - Sphinx 5/5
	~ is all colors.
	Flying
	Hexproof from monocolored (This creature can't be the target of monocolored spells or abilities your opponents control.)
	*/
	misc_hexproof(player, card, event);
	if( event == EVENT_PROT_MISC && affect_me(player, card) && num_bits_set(get_color(attacking_card_controller, attacking_card)) == 1 )
		event_result |= 1;

	return 0;
}

int card_sphinxs_insight(int player, int card, event_t event){
	/*
	CARD_ID_SPHINXS_INSIGHT	19754
	Sphinx's Insight	|2|W|U
	Instant
	Draw two cards.
	Addendum - If you cast this spell during your main phase, you gain 2 life.
	*/
	if( event == EVENT_RESOLVE_SPELL ){
		draw_cards(player, 2);
		if( current_turn == player && (current_phase == PHASE_MAIN1 || current_phase == PHASE_MAIN2) )
			gain_life(player, 2);
		kill_card(player, card, KILL_DESTROY);
	}

	return basic_spell(player, card, event);
}

int card_spikewheel_acrobat(int player, int card, event_t event){
	/*
	CARD_ID_SPIKEWHEEL_ACROBAT	19755
	Spikewheel Acrobat	|3|R
	Creature - Human Rogue 5/2
	Spectacle |2|R (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
	*/
	return spectacle(player, card, event, MANACOST_XR(2, 1));
}

	/*
	CARD_ID_SPIRE_MANGLER	19756
	Spire Mangler	|2|B
	Creature - Insect 2/1
	Flash
	Flying
	When ~ enters the battlefield, target creature with flying you control gets +2/+0 until end of turn.
	*/

	/*
	CARD_ID_SPIRIT_OF_THE_SPIRES	19757
	Spirit of the Spires	|3|W
	Creature - Spirit 2/4
	Flying
	Other creatures you control with flying get +0/+1.
	*/

	/*
	CARD_ID_STEEPLE_CREEPER	19758
	Steeple Creeper	|2|G
	Creature - Frog Snake 4/2
	|3|U: ~ gains flying until end of turn.
	*/

	/*
	CARD_ID_STONY_STRENGTH	19759
	Stony Strength	|G
	Instant
	Put a +1/+1 counter on target creature you control. Untap that creature.
	*/

	/*
	CARD_ID_STORM_STRIKE	19760
	Storm Strike	|R
	Instant
	Target creature gets +1/+0 and gains first strike until end of turn. Scry 1.
	*/

	/*
	CARD_ID_SUMMARY_JUDGMENT	19761
	Summary Judgment	|1|W
	Instant
	~ deals 3 damage to target tapped creature.
	Addendum - If you cast this spell during your main phase, it deals 5 damage instead.
	*/

int card_sunder_shaman(int player, int card, event_t event){
	/*
	CARD_ID_SUNDER_SHAMAN	19762
	Sunder Shaman	|R|R|G|G
	Creature - Giant Shaman 5/5
	~ can't be blocked by more than one creature.
	Whenever ~ deals combat damage to a player, destroy target artifact or enchantment that player controls.
	*/
	maxblockers_1(player, card, event);
	if( damage_dealt_by_me(player, card, event, DDBM_MUST_DAMAGE_PLAYER | DDBM_TRACE_DAMAGED_PLAYERS | DDBM_MUST_BE_COMBAT_DAMAGE) )
	{
		card_instance_t* instance = get_card_instance(player, card);
		int times_damaged[2] = { BYTE0(instance->targets[1].player), BYTE1(instance->targets[1].player) };
		instance->targets[1].player = 0;
		APNAP(p,{
					if( times_damaged[p] ){
						target_definition_t td;
						default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
						td.allowed_controller = td.preferred_controller = p;
						td.allow_cancel = 0;
						if( can_target(&td) ){
							if( p == player ){
								if( new_pick_target(&td, "Select target artifact or enchantment you control.", 0, GS_LITERAL_PROMPT) ){
									action_on_target(player, card, 0, ACT_KILL_DESTROY);
								}
							}
							if( p != player ){
								if( new_pick_target(&td, "Select target artifact or enchantment controlled by opponent.", 0,
													GS_LITERAL_PROMPT))
								{
									action_on_target(player, card, 0, ACT_KILL_DESTROY);
								}
							}
						}
					}
					instance->number_of_targets = 0;
				}
		);
	}
	return 0;
}

	/*
	CARD_ID_SWIRLING_TORRENT	19763
	Swirling Torrent	|5|U
	Sorcery
	Choose one or both -
	* Put target creature on top of its owner's library.
	* Return target creature to its owner's hand.
	*/

	/*
	CARD_ID_SYLVAN_BRUSHSTRIDER	19764 => 0x20056e7 card_venerable_monk
	Sylvan Brushstrider	|2|G
	Creature - Beast 3/2
	When ~ enters the battlefield, you gain 2 life.
	*/

	/*
	CARD_ID_SYNDICATE_GUILDMAGE	19765
	Syndicate Guildmage	|W|B
	Creature - Human Cleric 2/2
	|1|W, |T: Tap target creature with power 4 or greater.
	|4|B, |T: ~ deals 2 damage to target opponent or planeswalker.
	*/

int card_syndicate_messenger(int player, int card, event_t event){
	/*
	CARD_ID_SYNDICATE_MESSENGER	19766
	Syndicate Messenger	|3|W
	Creature - Bird 2/3
	Flying
	Afterlife 1 (When this creature dies, create a 1/1 white and black Spirit creature token with flying.)
	*/
	afterlife(player, card, event, 1);
	return 0;
}

	/*
	CARD_ID_TENTH_DISTRICT_VETERAN	19767
	Tenth District Veteran	|2|W
	Creature - Human Soldier 2/3
	Vigilance
	Whenever ~ attacks, untap another target creature you control.
	*/

	/*
	CARD_ID_TERRITORIAL_BOAR	19768
	Territorial Boar	|1|G
	Creature - Boar 2/2
	Whenever a creature with power 4 or greater enters the battlefield under your control, ~ gets +1/+1 and gains vigilance until end of turn.
	*/

int card_teysa_karlov(int player, int card, event_t event){
	/*
	CARD_ID_TEYSA_KARLOV	19769
	Teysa Karlov	|2|W|B
	Legendary Creature - Human Advisor 2/4
	If a creature dying causes a triggered ability of a permanent you control to trigger, that ability triggers an additional time.
	Creature tokens you control have vigilance and lifelink.
	*/
	check_legend_rule(player, card, event);
	if( event == EVENT_STATIC_EFFECTS )
		card_counts[player][CCOUNTS_TEYSA_KARLOV]++;
	if( event == EVENT_ABILITIES && is_token(affected_card_controller, affected_card) && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
		vigilance(affected_card_controller, affected_card, event);
		lifelink(affected_card_controller, affected_card, event);
	}
	return 0;
}

	/*
	CARD_ID_THE_HAUNT_OF_HIGHTOWER	19770
	The Haunt of Hightower	|4|B|B
	Legendary Creature - Vampire 3/3
	Flying, lifelink
	Whenever ~ attacks, defending player discards a card.
	Whenever a card is put into an opponent's graveyard from anywhere, put a +1/+1 counter on ~.
	*/

	/*
	CARD_ID_THEATER_OF_HORRORS	19771
	Theater of Horrors	|1|B|R
	Enchantment
	At the beginning of your upkeep, exile the top card of your library.
	During your turn, if an opponent lost life this turn, you may play cards exiled with ~.
	|3|R: ~ deals 1 damage to target opponent or planeswalker.
	*/

	/*
	CARD_ID_THIRSTING_SHADE	19772
	Thirsting Shade	|B
	Creature - Shade 1/1
	Lifelink
	|2|B: ~ gets +1/+1 until end of turn.
	*/

	/*
	CARD_ID_THOUGHT_COLLAPSE	19773 => 0x201149c card_didnt_say_please
	Thought Collapse	|1|U|U
	Instant
	Counter target spell. Its controller puts the top three cards of their library into their graveyard.
	*/

	/*
	CARD_ID_THRASH	19774
	Thrash	|RG|RG(null-expansion)
	Instant
	Target creature you control deals damage equal to its power to target creature or planeswalker you don't control.
	*/

int card_thrash_threat(int player, int card, event_t event){
	/*
	CARD_ID_THRASH_THREAT	19775
	Thrash // Threat	|RG|RG|/|2|R|G
	Instant // Sorcery
	Target creature you control deals damage equal to its power to target creature or planeswalker you don't control.
	//
	Create a 4/4 |Sred and |Sgreen Beast creature token with trample.
	*/

	target_definition_t td_control;
	default_target_definition(player, card, &td_control, TYPE_CREATURE);
	td_control.allowed_controller = td_control.preferred_controller = player;

	target_definition_t td_dont_control;
	default_target_definition(player, card, &td_dont_control, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td_dont_control.allowed_controller = td_dont_control.preferred_controller = 1-player;

	if( event == EVENT_PLAY_FIRST_HALF ){
		card_instance_t *instance = get_card_instance(player, card);
		if( !(pick_target(&td_control, "ASHNODS_BATTLEGEAR")	// "Select target creature you control"
				&& pick_next_target_noload(&td_dont_control, "Select target creature or planeswalker you don't control.")) )
			instance->number_of_targets = 0;
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_THRASH, can_target(&td_control) && can_target(&td_dont_control), 5, CARD_ID_THREAT, can_sorcery_be_played(player, event), 8);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			if (valid_target(&td_control) && validate_target(player, card, &td_dont_control, 1))
				damage_creature(instance->targets[1].player, instance->targets[1].card, get_power(instance->targets[0].player, instance->targets[0].card),instance->targets[0].player, instance->targets[0].card);
		}
		if( (instance->info_slot & 2) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_BEAST, &token);
			token.color_forced = COLOR_TEST_RED | COLOR_TEST_GREEN;
			token.pow = token.tou = 4;
			token.key_plus = KEYWORD_TRAMPLE;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_THRASH, can_target(&td_control) && can_target(&td_dont_control), 5, CARD_ID_THREAT, can_sorcery_be_played(player, event), 8);
}

	/*
	CARD_ID_THREAT	19776
	Threat	|2|R|G(null-expansion)
	Sorcery
	Create a 4/4 |Sred and |Sgreen Beast creature token with trample.
	*/

static int tin_street_dodger_legacy(int player, int card, event_t event){
	card_instance_t* instance = get_card_instance(player, card);
	if (event == EVENT_BLOCK_LEGALITY && get_card_instance(player, card)->damage_target_player >= 0
	  && attacking_card_controller == instance->damage_target_player && attacking_card == instance->damage_target_card && !check_for_ability(affected_card_controller, affected_card, KEYWORD_DEFENDER))
		event_result = 1;

	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_tin_street_dodger(int player, int card, event_t event){
	/*
	CARD_ID_TIN_STREET_DODGER	19777
	Tin Street Dodger	|R
	Creature - Goblin Rogue 1/1
	Haste
	|R: ~ can't be blocked this turn except by creatures with defender.
	*/
	haste(player, card, event);

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_ACTIVATE )
		if( current_turn != player || current_phase > PHASE_DECLARE_BLOCKERS )
			ai_modifier -= 1000;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* instance = get_card_instance(player, card);
		create_targetted_legacy_effect(player, card, &tin_street_dodger_legacy, instance->parent_controller, instance->parent_card);
	}

	return generic_activated_ability(player, card, event, 0, MANACOST_R(1), 0, NULL, NULL);
}

	/*
	CARD_ID_TITANIC_BRAWL	19778
	Titanic Brawl	|1|G
	Instant
	This spell costs |1 less to cast if it targets a creature you control with a +1/+1 counter on it.
	Target creature you control fights target creature you don't control. (Each deals damage equal to its power to the other.)
	*/

int card_tithe_taker(int player, int card, event_t event){
	/*
	CARD_ID_TITHE_TAKER	19779
	Tithe Taker	|1|W
	Creature - Human Soldier 2/1
	During your turn, spells your opponents cast cost |1 more to cast and abilities your opponents activate cost |1 more to activate unless they're mana abilities.
	Afterlife 1 (When this creature dies, create a 1/1 white and black Spirit creature token with flying.)
	*/
	if( (event == EVENT_RESOLVE_SPELL && current_turn == player) || (event == EVENT_CAN_SKIP_TURN && current_turn == player) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		set_cost_mod_for_activated_abilities(1-player, -1, 5, &this_test);
	}

	if( event == EVENT_CAST_SPELL && current_turn == player ){
		if( affected_card_controller == 1-player && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
			set_cost_mod_for_activated_abilities(affected_card_controller, affected_card, 5, NULL);
		}
	}

	leaves_play(player, card, event, 0, 0);

	if( (event == EVENT_LEAVES_PLAY_ABILITY && current_turn == player) || (event == EVENT_CAN_SKIP_TURN && current_turn == 1-player) ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		remove_cost_mod_for_activated_abilities(1-player, -1, 3, &this_test);
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && ! is_humiliated(player, card, AL_STATIC) && affected_card_controller == 1-player && current_turn == player){
		card_data_t* card_d = get_card_data(affected_card_controller, affected_card);
		if( ! ( card_d->type & TYPE_LAND)  ){
			COST_COLORLESS++;
		}
	}

	afterlife(player, card, event, 1);

	return 0;
}

	/*
	CARD_ID_TOME_OF_THE_GUILDPACT	19780
	Tome of the Guildpact	|5
	Artifact
	Whenever you cast a multicolored spell, draw a card.
	|T: Add one mana of any color.
	*/

	/*
	CARD_ID_TROLLBRED_GUARDIAN	19781
	Trollbred Guardian	|4|G
	Creature - Troll Frog Warrior 5/5
	|2|G: Adapt 2. (If this creature has no +1/+1 counters on it, put two +1/+1 counters on it.)
	Each creature you control with a +1/+1 counter on it has trample.
	*/

	/*
	CARD_ID_TWILIGHT_PANTHER	19782
	Twilight Panther	|W
	Creature - Cat Spirit 1/2
	|B: ~ gains deathtouch until end of turn.
	*/

int card_unbreakable_formation(int player, int card, event_t event){
	/*
	CARD_ID_UNBREAKABLE_FORMATION	19783
	Unbreakable Formation	|2|W
	Instant
	Creatures you control gain indestructible until end of turn.
	Addendum - If you cast this spell during your main phase, put a +1/+1 counter on each of those creatures and they gain vigilance until end of turn.
	*/
	if(event == EVENT_RESOLVE_SPELL ){
		int c, addendum = (current_turn == player && (current_phase == PHASE_MAIN1 || current_phase == PHASE_MAIN2));
		for (c = 0; c < active_cards_count[player]; ++c){
			if (in_play(player, c) && is_what(player, c, TYPE_CREATURE)){
				pump_ability_until_eot(player, card, player, c, 0, 0, 0, SP_KEYWORD_INDESTRUCTIBLE | (addendum ? SP_KEYWORD_VIGILANCE : 0));
				if( addendum )
					add_1_1_counter(player, card, player, c);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/*
	CARD_ID_UNDERCITY_SCAVENGER	19784
	Undercity Scavenger	|3|B
	Creature - Ogre Warrior 3/3
	When ~ enters the battlefield, you may sacrifice another creature. If you do, put two +1/+1 counters on ~, then scry 2.
	*/

	/*
	CARD_ID_UNDERCITYS_EMBRACE	19785
	Undercity's Embrace	|2|B
	Instant
	Target opponent sacrifices a creature. If you control a creature with power 4 or greater, you gain 4 life.
	*/

	/*
	CARD_ID_VERITY_CIRCLE	19786
	Verity Circle	|2|U
	Enchantment
	Whenever a creature an opponent controls becomes tapped, if it isn't being declared as an attacker, you may draw a card.
	|4|U: Tap target creature without flying.
	*/

static int vindictive_vampire_effect(int player, int card, event_t event){

	//In case something is copying this and then reverts to its original form.
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_VINDICTIVE_VAMPIRE ){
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
			test_definition_t this_test;
			default_test_definition(&this_test, TYPE_CREATURE);
			this_test.not_me = 1;
			count_for_gfp_ability(player, card, event, player, 0, &this_test);		}
	}

	int result = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( result && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		int amount = BYTE0(result);
		for(;amount>0;amount--){
			damage_player(1-player, 1, player, card);
			gain_life(player, 1);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_vindictive_vampire(int player, int card, event_t event){
	/*
	CARD_ID_VINDICTIVE_VAMPIRE	19787
	Vindictive Vampire	|3|B
	Creature - Vampire 2/3
	Whenever another creature you control dies, ~ deals 1 damage to each opponent and you gain 1 life.
	*/
	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == vindictive_vampire_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &vindictive_vampire_effect, player, card);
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
	if(	result && get_card_instance(player, card)->kill_code <= 0 ){
		int amount = BYTE0(result);
		for(;amount>0;amount--){
			damage_player(1-player, 1, player, card);
			gain_life(player, 1);
		}
	}
	return 0;
}

	/*
	CARD_ID_VIZKOPA_VAMPIRE	19788 => 0x2008022 card_nip_gwyllion
	Vizkopa Vampire	|2|WB
	Creature - Vampire 3/1
	Lifelink
	*/

	/*
	CARD_ID_WALL_OF_LOST_THOUGHTS	19789 => 0x200af2f card_returned_centaur
	Wall of Lost Thoughts	|1|U
	Creature - Wall 0/4
	Defender
	When ~ enters the battlefield, target player puts the top four cards of their library into their graveyard.
	*/

	/*
	CARD_ID_WARDEN	19790
	Warden	|3|W|U(null-expansion)
	Sorcery
	Create a 4/4 |Swhite and |Sblue Sphinx creature token with flying and vigilance.
	*/

	/*
	CARD_ID_WARRANT	19791
	Warrant	|WU|WU(null-expansion)
	Instant
	Put target attacking or blocking creature on top of its owner's library.
	*/

int card_warrant_warden(int player, int card, event_t event){
	/*
	CARD_ID_WARRANT_WARDEN	19792
	Warrant // Warden	|WU|WU|/|3|W|U
	Instant // Sorcery
	Put target attacking or blocking creature on top of its owner's library.
	//
	Create a 4/4 |Swhite and |Sblue Sphinx creature token with flying and vigilance.
	*/
	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_state = TARGET_STATE_IN_COMBAT;

	if( event == EVENT_PLAY_FIRST_HALF ){
		generic_spell(player, card, EVENT_CAST_SPELL, GS_CAN_TARGET, &td, "TARGET_ATTACKING_BLOCKING_CREATURE", 1, NULL);
	}

	if( ! IS_GS_EVENT(player, card, event) ){
		return hybrid_split_card(player, card, event, CARD_ID_WARRANT, can_target(&td), 5, CARD_ID_WARDEN, can_sorcery_be_played(player, event), 8);
	}

	card_instance_t *instance = get_card_instance(player, card);

	if(event == EVENT_RESOLVE_SPELL ){
		if( (instance->info_slot & 1) ){
			if (valid_target(&td))
				put_on_top_of_deck(instance->targets[0].player, instance->targets[0].card);
		}
		if( (instance->info_slot & 2) ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_SPHINX, &token);
			token.color_forced = COLOR_TEST_WHITE | COLOR_TEST_BLUE;
			token.key_plus = KEYWORD_FLYING;
			token.s_key_plus = SP_KEYWORD_VIGILANCE;
			generate_token(&token);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return hybrid_split_card(player, card, event, CARD_ID_WARRANT, can_target(&td), 5, CARD_ID_WARDEN, can_sorcery_be_played(player, event), 8);
}

	/*
	CARD_ID_WATCHFUL_GIANT	19793 => 0x2005c5a card_voice_of_the_provinces
	Watchful Giant	|5|W
	Creature - Giant Soldier 3/6
	When ~ enters the battlefield, create a 1/1 |Swhite Human creature token.
	*/

int card_wilderness_reclamation(int player, int card, event_t event){
	/*
	CARD_ID_WILDERNESS_RECLAMATION	19794
	Wilderness Reclamation	|3|G
	Enchantment
	At the beginning of your end step, untap all lands you control.
	*/
	if( current_turn == player && eot_trigger(player, card, event) )
		manipulate_type(player, card, player, TYPE_LAND, ACT_UNTAP);

	return global_enchantment(player, card, event);
}

int card_windstorm_drake(int player, int card, event_t event){
	/*
	CARD_ID_WINDSTORM_DRAKE	19795
	Windstorm Drake	|4|U
	Creature - Drake 3/3
	Flying
	Other creatures you control with flying get +1/+0.
	*/
	if(event == EVENT_POWER
	   && affected_card_controller == player && affected_card != card
	   && in_play(player, card) && in_play(affected_card_controller, affected_card)
	   && !is_humiliated(player, card, AL_STATIC)
	   && check_for_ability(affected_card_controller, affected_card, KEYWORD_FLYING)){
		event_result += 1;
	}
	return 0;
}

	/*
	CARD_ID_WRECKING_BEAST	19796
	Wrecking Beast	|5|G|G
	Creature - Beast 6/6
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	Trample
	*/

int card_zegana_utopian_speaker(int player, int card, event_t event){
	/*
	CARD_ID_ZEGANA_UTOPIAN_SPEAKER	19797
	Zegana, Utopian Speaker	|2|G|U
	Legendary Creature - Merfolk Wizard 4/4
	When ~ enters the battlefield, if you control another creature with a +1/+1 counter on it, draw a card.
	|4|G|U: Adapt 4. (If this creature has no +1/+1 counters on it, put four +1/+1 counters on it.)
	Each creature you control with a +1/+1 counter on it has trample.
	*/
	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	if( event == EVENT_ETB_ABILITY ){
		int c;
		for (c = 0; c <= active_cards_count[player]; ++c)
			if (in_play(player, c) && is_what(player, c, TYPE_CREATURE) && c != card && count_counters(player, c, COUNTER_P1_P1)){
				draw_a_card(player);
				return 0;
			}
	}
	boost_creatures_by_counters(player, card, event, COUNTER_P1_P1, 1, 0, 0, KEYWORD_TRAMPLE, 0, BCT_CONTROLLER_ONLY | BCT_INCLUDE_SELF);

	return adapt(player, card, event, 4, MANACOST_XGU(4, 1, 1));
}

int card_zhur_taa_goblin(int player, int card, event_t event){
	/*
	CARD_ID_ZHUR_TAA_GOBLIN	19798
	Zhur-Taa Goblin	|R|G
	Creature - Goblin Berserker 2/2
	Riot (This creature enters the battlefield with your choice of a +1/+1 counter or haste.)
	*/
	riot(player, card, event);
	return 0;
}

