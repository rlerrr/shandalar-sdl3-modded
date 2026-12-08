#include "manalink.h"
int triome(int player, int card, event_t event){
	if( !(is_humiliated(player, card, AL_TRIG)) )
		comes_into_play_tapped(player, card, event);

	if( IS_ACTIVATING_FROM_HAND(event) )
		return cycling(player, card, event, MANACOST_X(3));

	return plain_mana_producer(player, card, event);
}

	/* CARD_ID_ADAPTIVE_SHIMMERER	21219
	Adaptive Shimmerer	|5
	Creature - Insect 0/0
	Flash
	~ enters the battlefield with three +1/+1 counters on it. */

	/* CARD_ID_AEGIS_TURTLE	21220 => 0x401000 vanilla
	Aegis Turtle	|U
	Creature - Turtle 0/5 */

	/* CARD_ID_ALERT_HEEDBONDER	21221
	Alert Heedbonder	|1|GW|GW
	Creature - Human Scout 2/4
	Vigilance
	At the beginning of your end step, you gain 1 life for each creature you control with vigilance. */

	/* CARD_ID_ALMIGHTY_BRUSHWAGG	21222
	Almighty Brushwagg	|G
	Creature - Brushwagg 1/1
	Trample
	|3|G: ~ gets +3/+3 until end of turn. */

	/* CARD_ID_ARCHIPELAGORE	21223
	Archipelagore	|5|U|U
	Creature - Leviathan 7/7
	Mutate |5|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, tap up to X target creatures, where X is the number of times this creature has mutated. Those creatures don't untap during their controller's next untap step. */

	/* CARD_ID_AUSPICIOUS_STARRIX	21224
	Auspicious Starrix	|4|G
	Creature - Elk Beast 6/6
	Mutate |5|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, exile cards from the top of your library until you exile X permanent cards, where X is the number of times this creature has mutated. Put those permanent cards onto the battlefield. */

	/* CARD_ID_AVIAN_ODDITY	21225
	Avian Oddity	|3|U
	Creature - Bird 2/4
	Flying
	Cycling |2|U (|2|U, Discard this card: Draw a card.)
	When you cycle ~, put a flying counter on target creature you control. */

	/* CARD_ID_BACK_FOR_MORE	21226
	Back for More	|4|B|G
	Instant
	Return target creature card from your graveyard to the battlefield. When you do, it fights up to one target creature you don't control. (Each deals damage equal to its power to the other.) */

	/* CARD_ID_BARRIER_BREACH	21227
	Barrier Breach	|2|G
	Instant
	Exile up to three target enchantments.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_BASTION_OF_REMEMBRANCE	21228
	Bastion of Remembrance	|2|B
	Enchantment
	When ~ enters the battlefield, create a 1/1 |Swhite Human Soldier creature token.
	Whenever a creature you control dies, each opponent loses 1 life and you gain 1 life. */

	/* CARD_ID_BLADE_BANISH	21229
	Blade Banish	|3|W
	Instant
	Exile target creature with power 4 or greater. */

	/* CARD_ID_BLISTERSPIT_GREMLIN	21230
	Blisterspit Gremlin	|R
	Creature - Gremlin 1/1
	|1, |T: ~ deals 1 damage to each opponent.
	Whenever you cast a noncreature spell, untap ~. */

	/* CARD_ID_BLITZ_LEECH	21231
	Blitz Leech	|5|B
	Creature - Leech 5/2
	Flash
	When ~ enters the battlefield, target creature an opponent controls gets -2/-2 until end of turn. Remove all counters from that creature. */

	/* CARD_ID_BLITZ_OF_THE_THUNDER_RAPTOR	21232
	Blitz of the Thunder-Raptor	|1|R
	Instant
	~ deals damage to target creature or planeswalker equal to the number of instant and sorcery cards in your graveyard. If that creature or planeswalker would die this turn, exile it instead. */

	/* CARD_ID_BLOOD_CURDLE	21233
	Blood Curdle	|3|B
	Instant
	Destroy target creature. Put a menace counter on a creature you control. (It can't be blocked except by two or more creatures.) */

	/* CARD_ID_BONDERS_ENCLAVE	21234
	Bonders' Enclave	""
	Land
	|T: Add |C.
	|3, |T: Draw a card. Activate this ability only if you control a creature with power 4 or greater. */

	/* CARD_ID_BONEYARD_LURKER	21235
	Boneyard Lurker	|2|B|G
	Creature - Nightmare Beast 4/4
	Mutate |2|BG|BG (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, return target permanent card from your graveyard to your hand. */

	/* CARD_ID_BOON_OF_THE_WISH_GIVER	21236
	Boon of the Wish-Giver	|4|U|U
	Sorcery
	Draw four cards.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_BOOT_NIPPER	21237
	Boot Nipper	|1|B
	Creature - Beast 2/1
	~ enters the battlefield with your choice of a deathtouch counter or a lifelink counter on it. */

	/* CARD_ID_BROKKOS_APEX_OF_FOREVER	21238
	Brokkos, Apex of Forever	|2|B|G|U
	Legendary Creature - Nightmare Beast Elemental 6/6
	Mutate |2|UB|G|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Trample
	You may cast ~ from your graveyard using its mutate ability. */

	/* CARD_ID_BUSHMEAT_POACHER	21239
	Bushmeat Poacher	|3|B
	Creature - Human Soldier 2/4
	|1, |T, Sacrifice another creature: You gain life equal to the sacrificed creature's toughness. Draw a card. */

	/* CARD_ID_CALL_OF_THE_DEATH_DWELLER	21240
	Call of the Death-Dweller	|2|B
	Sorcery
	Return up to two target creature cards with total converted mana cost 3 or less from your graveyard to the battlefield. Put a deathtouch counter on either of them. Then put a menace counter on either of them. */

	/* CARD_ID_CAT_BIRD	21241
	Cat Bird	""(token)
	Creature - Cat Bird 1/1
	Flying */

	/* CARD_ID_CAVERN_WHISPERER	21242
	Cavern Whisperer	|4|B
	Creature - Nightmare 4/4
	Mutate |3|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Menace (This creature can't be blocked except by two or more creatures.)
	Whenever this creature mutates, each opponent discards a card. */

	/* CARD_ID_CHANNELED_FORCE	21243
	Channeled Force	|2|U|R
	Instant
	As an additional cost to cast this spell, discard X cards.
	Target player draws X cards. ~ deals X damage to up to one target creature or planeswalker. */

	/* CARD_ID_CHARGE_OF_THE_FOREVER_BEAST	21244
	Charge of the Forever-Beast	|2|G
	Sorcery
	As an additional cost to cast this spell, reveal a creature card from your hand.
	~ deals damage to target creature or planeswalker equal to the revealed card's power. */

	/* CARD_ID_CHECKPOINT_OFFICER	21245 => 0x200cf50 card_dazzling_ramparts
	Checkpoint Officer	|1|W
	Creature - Human Soldier 1/2
	|1|W, |T: Tap target creature. */

	/* CARD_ID_CHEVILL_BANE_OF_MONSTERS	21246
	Chevill, Bane of Monsters	|B|G
	Legendary Creature - Human Rogue 1/3
	Deathtouch
	At the beginning of your upkeep, if your opponents control no permanents with bounty counters on them, put a bounty counter on target creature or planeswalker an opponent controls.
	Whenever a permanent an opponent controls with a bounty counter on it dies, you gain 3 life and draw a card. */

	/* CARD_ID_CHITTERING_HARVESTER	21247
	Chittering Harvester	|5|B
	Creature - Nightmare 4/6
	Mutate |4|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, each opponent sacrifices a creature. */

	/* CARD_ID_CLASH_OF_TITANS	21248 => 0x2004ee0 card_blood_feud
	Clash of Titans	|3|R|R
	Instant
	Target creature fights another target creature. (Each deals damage equal to its power to the other.) */

	/* CARD_ID_CLOUDPIERCER	21249
	Cloudpiercer	|4|R
	Creature - Dinosaur 5/4
	Mutate |3|R (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Reach
	Whenever this creature mutates, you may discard a card. If you do, draw a card. */

int card_colossification(int player, int card, event_t event){
	/* CARD_ID_COLOSSIFICATION	21250
	Colossification	|5|G|G
	Enchantment - Aura
	Enchant creature
	When ~ enters the battlefield, tap enchanted creature.
	Enchanted creature gets +20/+20. */
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		card_instance_t *instance = get_card_instance( player, card );
		tap_card(instance->damage_target_player, instance->damage_target_card);
	}
	if(!IS_AURA_EVENT(player, card, event))
		return 0;
	return generic_aura(player, card, event, player, 20, 20, 0, 0, 0, 0, 0);
}

	/* CARD_ID_COORDINATED_CHARGE	21251
	Coordinated Charge	|4|W
	Instant
	Creatures you control get +2/+1 until end of turn.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_CRYSTACEAN	21252 => 0x200cb63 card_ashcoat_bear
	Crystacean	|3|U
	Creature - Crab 1/6
	Flash */

	/* CARD_ID_CRYSTALLINE_GIANT	21253
	Crystalline Giant	|3
	Artifact Creature - Giant 3/3
	At the beginning of combat on your turn, choose a kind of counter at random that ~ doesn't have on it from among flying, first strike, deathtouch, hexproof, lifelink, menace, reach, trample, vigilance, and +1/+1. Put a counter of that kind on ~. */

	/* CARD_ID_CUBWARDEN	21254
	Cubwarden	|3|W
	Creature - Cat 3/5
	Mutate |2|W|W (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Lifelink
	Whenever this creature mutates, create two 1/1 |Swhite Cat creature tokens with lifelink. */

int card_cunning_nightbonder(int player, int card, event_t event){
	/* CARD_ID_CUNNING_NIGHTBONDER	21255
	Cunning Nightbonder	|UB|UB
	Creature - Human Rogue 2/2
	Flash
	Spells with flash you cast cost |1 less to cast and can't be countered. */
	if( (event == EVENT_MODIFY_COST_GLOBAL || (event == EVENT_CAST_SPELL && !affect_me(player, card))) && !is_humiliated(player, card, AL_STATIC) && 
			affected_card_controller == player && is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
		int iid = get_original_internal_card_id(affected_card_controller, affected_card);
		if( cards_data[iid].type & TYPE_INSTANT || (is_what(affected_card_controller, affected_card, TYPE_CREATURE) && check_battlefield_for_id(affected_card_controller, CARD_ID_TEFERI_MAGE_OF_ZHALFIR)) ){
			if( event == EVENT_MODIFY_COST_GLOBAL)
				COST_COLORLESS--;
			if( event == EVENT_CAST_SPELL )
				cannot_be_countered(affected_card_controller, affected_card, event);
		}
	}
	if( event == EVENT_CAN_CAST ){
		return flash(player, card, event);
	}
	return hybrid(player, card, event);
}

	/* CARD_ID_DAYSQUAD_MARSHAL	21256
	Daysquad Marshal	|3|W
	Creature - Human Soldier 3/3
	When ~ enters the battlefield, create a 1/1 |Swhite Human Soldier creature token. */

	/* CARD_ID_DEATHS_OASIS	21257
	Death's Oasis	|W|B|G
	Enchantment
	Whenever a nontoken creature you control dies, mill two cards. Then return a creature card with lesser converted mana cost than the creature that died from your graveyard to your hand.
	|1, Sacrifice ~: You gain life equal to the highest converted mana cost among creatures you control. */

	/* CARD_ID_DINOSAUR_BEAST	21258
	Dinosaur Beast	""(token)
	Creature - Dinosaur Beast 100/100
	Trample */

int card_dire_tactics(int player, int card, event_t event){
	/* CARD_ID_DIRE_TACTICS	21259
	Dire Tactics	|W|B
	Instant
	Exile target creature. If you don't control a Human, you lose life equal to that creature's toughness. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	card_instance_t *instance = get_card_instance( player, card);

	if( event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			if( !check_battlefield_for_subtype(player, TYPE_PERMANENT, SUBTYPE_HUMAN) )
				lose_life(player, get_toughness(instance->targets[0].player, instance->targets[0].card));
			kill_target0(player, card, KILL_EXILE);
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/* CARD_ID_DIRGE_BAT	21260
	Dirge Bat	|2|B|B
	Creature - Bat 3/3
	Mutate |4|B|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flash
	Flying
	Whenever this creature mutates, destroy target creature or planeswalker an opponent controls. */

	/* CARD_ID_DRANNITH_HEALER	21261
	Drannith Healer	|1|W
	Creature - Human Cleric 2/2
	Whenever you cycle another card, you gain 1 life.
	Cycling |1 (|1, Discard this card: Draw a card.) */

int card_drannith_magistrate(int player, int card, event_t event){
	/* CARD_ID_DRANNITH_MAGISTRATE	21262
	Drannith Magistrate	|1|W
	Creature - Human Wizard 1/3
	Your opponents can't cast spells from anywhere other than their hands. */
	if( event == EVENT_MODIFY_COST_GLOBAL )
		if( affected_card_controller != player && in_hand(affected_card_controller, affected_card) && !check_state(affected_card_controller, affected_card, STATE_INVISIBLE) )
			infinite_casting_cost();
	return 0;
}

	/* CARD_ID_DRANNITH_STINGER	21263
	Drannith Stinger	|1|R
	Creature - Human Wizard 2/2
	Whenever you cycle another card, ~ deals 1 damage to each opponent.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_DREAMTAIL_HERON	21264
	Dreamtail Heron	|4|U
	Creature - Elemental Bird 3/4
	Mutate |3|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying
	Whenever this creature mutates, draw a card. */

	/* CARD_ID_DURABLE_COILBUG	21265
	Durable Coilbug	|1|B
	Creature - Insect 2/2
	|4|B: Return ~ from your graveyard to your hand. */

	/* CARD_ID_DUSKFANG_MENTOR	21266
	Duskfang Mentor	|2|B
	Creature - Human Cleric 1/3
	When ~ enters the battlefield, put a lifelink counter on target non-Human creature you control.
	|1|B, |T: Put a +1/+1 counter on each creature you control with lifelink. */

	/* CARD_ID_EASY_PREY	21267
	Easy Prey	|1|B
	Instant
	Destroy target creature with converted mana cost 2 or less.
	Cycling |2 (|2, Discard this card: Draw a card.) */

int card_eerie_ultimatum(int player, int card, event_t event){
	/* CARD_ID_EERIE_ULTIMATUM	21268
	Eerie Ultimatum	|W|W|B|B|B|G|G
	Sorcery
	Return any number of permanent cards with different names from your graveyard to the battlefield. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		int chosen[2][151];
		int num_chosen = 0;
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card.");
		test.no_shuffle = 1;
    test.value_for_special_selection_function = (intptr_t)chosen[1];
		test.special_selection_function = &test_not_in_array;
		test.id = 904;/*draw a card*/
		test.id_flag = DOESNT_MATCH;
		if( !graveyard_has_shroud(player) ){
			int selected;
			while( (selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE_NOTARGET, 0, AI_FIRST_FOUND, 0, &test)) != -1){
				//An Aura being put onto the battlefield this way can't enchant anything else that is being put onto the battlefield at the same time.
				int iid;
				if( has_subtype_by_id(player, cards_data[(iid = get_grave(player)[selected])].id, SUBTYPE_AURA) ){
					int fake = add_card_to_hand(player, iid);
					if( fake < 0 )
						continue;
					add_state(player, fake, STATE_INVISIBLE);
					set_special_flags3(player, card, SF3_IN_PLAY_DIRECTLY);
					--hand_count[player];
					int result = call_card_function(player, fake, EVENT_CAN_CAST);
					obliterate_card_and_recycle(player, fake);
					if(!result)
						continue;
				}
				chosen[0][num_chosen] = selected;
				chosen[1][num_chosen] = turn_card_in_grave_face_down(player, selected);
				num_chosen++;
			}
			int i;
			for (i = 0; i < num_chosen; ++i){
				turn_card_in_grave_face_up(player, chosen[0][i], chosen[1][i]);
			}
			int to_reanimate[num_chosen];
			for(i=0; i<num_chosen;++i){
				to_reanimate[i] = chosen[0][i];
			}
			descending_qsort(num_chosen, to_reanimate);
			int reanimated[num_chosen];
			for(i = 0; i < num_chosen; ++i){
				reanimated[i] = reanimate_permanent(player, card, player, to_reanimate[i], REANIMATE_DEFAULT);
				state_untargettable(player, reanimated[i], 1);
			}
			for(i = 0; i < num_chosen; ++i){
				state_untargettable(player, reanimated[i], 0);
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_emergent_ultimatum(int player, int card, event_t event){
	/* CARD_ID_EMERGENT_ULTIMATUM	21269
	Emergent Ultimatum	|B|B|G|G|G|U|U
	Sorcery
	Search your library for up to three monocolored cards with different names and exile them. An opponent chooses one of those cards. Shuffle that card into your library. You may cast the other cards without paying their mana costs. Exile ~. */
	if( !IS_GS_EVENT(player, card, event) )
		return 0;

	if( event == EVENT_RESOLVE_SPELL ){
		int number = MIN(3, count_deck(player));

		if (number > 0){
			iid_t searched[3] = {-1, -1, -1};
			int selected, num_chosen = 0;

			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select a monocolored card.");
			test.color_flag = F3_MONOCOLORED;
			test.value_for_special_selection_function = (intptr_t)searched;
			test.special_selection_function = test_not_in_array;

			int i;
			for(i = 0; i < number; i++){
				selected = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_MAX_CMC, -1, &test);
				if( selected > -1 ){
					searched[i] = deck_ptr[player][selected];
					add_csvid_to_rfg(player, cards_data[searched[i]].id);
					remove_card_from_deck(player, selected);
					num_chosen++;
				}
				else break;
			}

			if( !num_chosen )
				return 0;

			sprintf(test.message, "Select a card to shuffle back into opponent's library.");
			test.special_selection_function = NULL;
			test.value_for_special_selection_function = -1;

			selected = select_card_from_zone(1-player, player, searched, num_chosen, 1, AI_MAX_CMC, 0, &test);

			remove_card_from_rfg(player, cards_data[searched[selected]].id);

			put_iid_under_the_first_x_cards_of_library(player, searched[selected], 0);
			searched[selected] = -1;
			shuffle(player);
			num_chosen--;

			if( !num_chosen )
				return 0;

			int to_cast[num_chosen], cast_count = 0;
			for(i = 0;i<3; i++){
				if( searched[i] != -1 ){
					to_cast[cast_count] = searched[i];
					cast_count++;
				}
			}

			sprintf(test.message, "Select a card to play for free");

			while( cast_count > 0 ){
				test_definition_t this_test2;
				new_default_test_definition(&this_test2, TYPE_ANY, "Select a card to play for free");
				selected = select_card_from_zone(player, player, to_cast, cast_count, 0, AI_MAX_CMC, -1, &test);
				if( selected != -1 ){
					int csvid = cards_data[to_cast[selected]].id;
					int k;
					for(k=selected; k<cast_count; k++){
						to_cast[k] = to_cast[k+1];
					}
					cast_count--;
					play_card_in_exile_for_free(player, player, csvid);
				}
				else{
					break;
				}
			}
		}
		kill_card(player, card, KILL_EXILE);
	}

	return basic_spell(player, card, event);
}

	/* CARD_ID_ESCAPE_PROTOCOL	21270
	Escape Protocol	|1|U
	Enchantment
	Whenever you cycle a card, you may pay |1. When you do, exile target artifact or creature you control, then return it to the battlefield under its owner's control. */

	/* CARD_ID_ESSENCE_SYMBIOTE	21271
	Essence Symbiote	|1|G
	Creature - Beast 2/2
	Whenever a creature you control mutates, put a +1/+1 counter on that creature and you gain 2 life. */

	/* CARD_ID_EVERQUILL_PHOENIX	21272
	Everquill Phoenix	|2|R|R
	Creature - Phoenix 4/4
	Mutate |3|R (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying
	Whenever this creature mutates, create a |Sred artifact token named Feather with "|1, Sacrifice Feather: Return target Phoenix card from your graveyard to the battlefield tapped." */

	/* CARD_ID_EXCAVATION_MOLE	21273 => 0x20034f0 card_necromancers_assistant
	Excavation Mole	|2|G
	Creature - Mole 3/3
	Trample
	When ~ enters the battlefield, mill three cards. */

	/* CARD_ID_EXTINCTION_EVENT	21274
	Extinction Event	|3|B
	Sorcery
	Choose odd or even. Exile each creature with converted mana cost of the chosen value. (Zero is even.) */

	/* CARD_ID_EXUBERANT_WOLFBEAR	21275
	Exuberant Wolfbear	|3|G
	Creature - Wolf Bear 4/4
	Whenever ~ attacks, you may change the base power and toughness of target Human you control to ~'s power and toughness until end of turn. */

	/* CARD_ID_FACET_READER	21276
	Facet Reader	|1|U
	Creature - Human Wizard 1/2
	|1, |T: Draw a card, then discard a card. */

	/* CARD_ID_FARFINDER	21277
	Farfinder	|3
	Creature - Fox 1/1
	Vigilance
	When ~ enters the battlefield, you may search your library for a basic land card, reveal it, put it into your hand, then shuffle your library. */

	/* CARD_ID_FEATHER	21278
	Feather	""(token)
	Artifact
	|1, Sacrifice ~: Return target Phoenix card from your graveyard to the battlefield tapped. */

	/* CARD_ID_FEROCIOUS_TIGORILLA	21279
	Ferocious Tigorilla	|3|R
	Creature - Cat Ape 4/3
	~ enters the battlefield with your choice of a trample counter or a menace counter on it. (A creature with menace can't be blocked except by two or more creatures.) */

	/* CARD_ID_FIEND_ARTISAN	21280
	Fiend Artisan	|BG|BG
	Creature - Nightmare 1/1
	~ gets +1/+1 for each creature card in your graveyard.
	|X|BG, |T, Sacrifice another creature: Search your library for a creature card with converted mana cost X or less, put it onto the battlefield, then shuffle your library. Activate this ability only any time you could cast a sorcery. */

	/* CARD_ID_FIGHT_AS_ONE	21281
	Fight as One	|W
	Instant
	Choose one or both -
	* Target Human creature you control gets +1/+1 and gains indestructible until end of turn.
	* Target non-Human creature you control gets +1/+1 and gains indestructible until end of turn. */

int card_fire_prophecy(int player, int card, event_t event){
	/* CARD_ID_FIRE_PROPHECY	21282
	Fire Prophecy	|1|R
	Instant
	~ deals 3 damage to target creature. You may put a card from your hand on the bottom of your library. If you do, draw a card. */
	if( ! IS_GS_EVENT(player, card, event) ){
		return 0;
	}

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if(event == EVENT_RESOLVE_SPELL ){
		if( valid_target(&td) ){
			damage_target0(player, card, 3);
			test_definition_t test;
			default_test_definition(&test, TYPE_ANY);
			if( new_global_tutor(player, player, TUTOR_FROM_HAND, TUTOR_BOTTOM_OF_DECK, 0, AI_MIN_VALUE, &test) != -2 )
				draw_a_card(player);
		}
		kill_card(player, card, KILL_DESTROY);
	}

	return generic_spell(player, card, event, GS_CAN_TARGET, &td, "TARGET_CREATURE", 1, NULL);
}

	/* CARD_ID_FLAME_SPILL	21283
	Flame Spill	|2|R
	Instant
	~ deals 4 damage to target creature. Excess damage is dealt to that creature's controller instead. */

	/* CARD_ID_FLOURISHING_FOX	21284
	Flourishing Fox	|W
	Creature - Fox 1/1
	Whenever you cycle another card, put a +1/+1 counter on ~.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_FLYCATCHER_GIRAFFID	21285
	Flycatcher Giraffid	|4|G
	Creature - Antelope Lizard 3/5
	~ enters the battlefield with your choice of a vigilance counter or a reach counter on it. */

	/* CARD_ID_FOOTFALL_CRATER	21286
	Footfall Crater	|R
	Enchantment - Aura
	Enchant land
	Enchanted land has "|T: Target creature gains trample and haste until end of turn."
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_FORBIDDEN_FRIENDSHIP	21287
	Forbidden Friendship	|1|R
	Sorcery
	Create a 1/1 |Sred Dinosaur creature token with haste and a 1/1 |Swhite Human Soldier creature token. */

	/* CARD_ID_FRILLSCARE_MENTOR	21288
	Frillscare Mentor	|2|R
	Creature - Human Warrior 3/2
	When ~ enters the battlefield, put a menace counter on target non-Human creature you control. (It can't be blocked except by two or more creatures.)
	|2|R, |T: Put a +1/+1 counter on each creature you control with menace. */

	/* CARD_ID_FRONDLAND_FELIDAR	21289
	Frondland Felidar	|2|G|W
	Creature - Cat Beast 3/5
	Vigilance
	Creatures you control with vigilance have "|1, |T: Tap target creature." */

	/* CARD_ID_FROSTVEIL_AMBUSH	21290
	Frostveil Ambush	|3|U|U
	Instant
	Tap up to two target creatures. Those creatures don't untap during their controller's next untap step.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_FULLY_GROWN	21291
	Fully Grown	|2|G
	Instant
	Target creature gets +3/+3 until end of turn. Put a trample counter on it. */

	/* CARD_ID_GARRISON_CAT	21292
	Garrison Cat	|W
	Creature - Cat 1/1
	When ~ dies, create a 1/1 |Swhite Human Soldier creature token. */

	/* CARD_ID_GEMRAZER	21293
	Gemrazer	|3|G
	Creature - Beast 4/4
	Mutate |1|G|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Reach, trample
	Whenever this creature mutates, destroy target artifact or enchantment an opponent controls. */

int card_general_kudro_of_drannith(int player, int card, event_t event){
	/* CARD_ID_GENERAL_KUDRO_OF_DRANNITH	21294
	General Kudro of Drannith	|1|W|B
	Legendary Creature - Human Soldier 3/3
	Other Humans you control get +1/+1.
	Whenever ~ or another Human enters the battlefield under your control, exile target card from an opponent's graveyard.
	|2, Sacrifice two Humans: Destroy target creature with power 4 or greater. */
	check_legend_rule(player, card, event);
	boost_creature_type(player, card, event, SUBTYPE_HUMAN, 1, 1, 0, BCT_CONTROLLER_ONLY);
	if (trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card)){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.subtype = SUBTYPE_HUMAN;

		etb_ability_global(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);
	}

	if( event == EVENT_ETB_ABILITY ){
		if( get_grave(1-player)[0] != -1 && ! graveyard_has_shroud(1-player) ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_ANY, "Select target card.");
			int selected = new_select_target_from_grave(player, card, 1-player, SFG_CANNOT_CANCEL, AI_MAX_VALUE, &test, 0);
			if( selected != -1 ){
				rfg_card_from_grave(1-player, selected);
			}
		}
	}
	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.power_requirement = 4 | TARGET_PT_GREATER_OR_EQUAL;
	if( event == EVENT_RESOLVE_ACTIVATION )
		if(valid_target(&td)){
			kill_target0(player, card, KILL_DESTROY);
		}

	test_definition_t test;
	new_default_test_definition(&test, TYPE_PERMANENT, "Select a Human to sacrifice.");
	test.subtype = SUBTYPE_HUMAN;
	test.qty = 2;

	return generic_activated_ability_with_sacrifice_as_cost(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_X(2), 0, &td, "Select target creature with power 4 or greater.", 0, &test, 0);
}

	/* CARD_ID_GENERALS_ENFORCER	21295
	General's Enforcer	|W|B
	Creature - Human Soldier 2/3
	Legendary Humans you control have indestructible.
	|2|W|B: Exile target card from a graveyard. If it was a creature card, create a 1/1 |Swhite Human Soldier creature token. */

int card_genesis_ultimatum(int player, int card, event_t event){
	/* CARD_ID_GENESIS_ULTIMATUM	21296
	Genesis Ultimatum	|G|G|U|U|U|R|R
	Sorcery
	Look at the top five cards of your library. Put any number of permanent cards from among them onto the battlefield and the rest into your hand. Exile ~. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if(event == EVENT_RESOLVE_SPELL){
		test_definition_t test;
		new_default_test_definition(&test, TYPE_PERMANENT, "Select a permanent card to put into play.");
		int to_look = MIN(count_deck(player), 5);
		if( to_look ){
			int added[to_look];
			int ac = 0;
			while( to_look ){
					test.create_minideck = to_look;
					int selected = new_select_a_card(player, player, TUTOR_FROM_DECK, 0, AI_FIRST_FOUND, -1, &test);
					if( selected != -1 ){
						added[ac] = deck_ptr[player][selected];
						remove_card_from_deck(player, selected);
						ac++;
						to_look--;
					}
					else{
						break;
					}
			}
			if( ac ){
				int i;
				for(i=0; i<ac; i++){
					int card_added = add_card_to_hand(player, added[i]);
					set_special_flags(player, card_added, SF_PLAYED_FROM_DECK);
					put_into_play(player, card_added);
				}
			}
			if( to_look ){
				int i;
				for(i = 0; i<to_look; i++){
					add_card_to_hand(player, deck_ptr[player][0]);
					remove_card_from_deck(player, 0);
				}
			}
		}
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

int card_glimmerbell(int player, int card, event_t event){
	/* CARD_ID_GLIMMERBELL	21297
	Glimmerbell	|1|U
	Creature - Elemental Jellyfish 1/3
	Flying
	|1|U: Untap ~. */

	if( ! IS_GAA_EVENT(event) ){
		return 0;
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t *instance = get_card_instance(player, card);
		untap_card(instance->parent_controller, instance->parent_card);
	}
	return generic_activated_ability(player, card, event, 0, MANACOST_XU(1, 1), 0, NULL, NULL);
}

	/* CARD_ID_GLOOM_PANGOLIN	21298 => 0x401000 vanilla
	Gloom Pangolin	|2|B
	Creature - Nightmare Pangolin 1/5 */

	/* CARD_ID_GLOWSTONE_RECLUSE	21299
	Glowstone Recluse	|2|G
	Creature - Spider 2/3
	Mutate |3|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Reach
	Whenever this creature mutates, put two +1/+1 counters on it. */

	/* CARD_ID_GO_FOR_BLOOD	21300
	Go for Blood	|1|R
	Sorcery
	Target creature you control fights target creature you don't control. (Each deals damage equal to its power to the other.)
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_GRIMDANCER	21301
	Grimdancer	|1|B|B
	Creature - Nightmare 3/3
	~ enters the battlefield with your choice of two different counters on it from among menace, deathtouch, and lifelink. */

	/* CARD_ID_GUST_OF_WIND	21302
	Gust of Wind	|3|U
	Sorcery
	This spell costs |2 less to cast if you control a creature with flying.
	Return target nonland permanent you don't control to its owner's hand.
	Draw a card. */

int card_gyruda_doom_of_depths(int player, int card, event_t event){
	/* CARD_ID_GYRUDA_DOOM_OF_DEPTHS	21303
	Gyruda, Doom of Depths	|4|UB|UB
	Legendary Creature - Demon Kraken 6/6
	Companion - Your starting deck contains only cards with even converted mana costs. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	When ~ enters the battlefield, each player mills four cards. Put a creature card with an even converted mana cost from among the milled cards onto the battlefield under your control. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player];
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if(get_cmc_by_internal_id(deck[i]) % 2 != 0){
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(get_cmc(player, c) % 2 != 0 ){
				return 0;
			}
		}
		return 1;
	}

	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY )
		special_mill(player, card, CARD_ID_GYRUDA_DOOM_OF_DEPTHS, ANYBODY, 4);

	return hybrid(player, card, event);
}

	/* CARD_ID_HAMPERING_SNARE	21304
	Hampering Snare	|1|U
	Instant
	Creatures your opponents control get -2/-0 until end of turn.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_HEARTLESS_ACT	21305
	Heartless Act	|1|B
	Instant
	Choose one -
	* Destroy target creature with no counters on it.
	* Remove up to three counters from target creature. */

	/* CARD_ID_HEIGHTENED_REFLEXES	21306
	Heightened Reflexes	|R
	Instant
	Target creature gets +1/+0 until end of turn. Put a first strike counter on it. */

	/* CARD_ID_HELICA_GLIDER	21307
	Helica Glider	|2|W
	Creature - Nightmare Squirrel 2/2
	~ enters the battlefield with your choice of a flying counter or a first strike counter on it. */

	/* CARD_ID_HONEY_MAMMOTH	21308 => 0x20056dd card_lone_missionary
	Honey Mammoth	|4|G|G
	Creature - Elephant 6/6
	When ~ enters the battlefield, you gain 4 life. */

	/* CARD_ID_HORNBASH_MENTOR	21309
	Hornbash Mentor	|2|G
	Creature - Human Warrior 3/3
	When ~ enters the battlefield, put a trample counter on target non-Human creature you control.
	|2|G, |T: Put a +1/+1 counter on each creature you control with trample. */

	/* CARD_ID_HUMBLE_NATURALIST	21310
	Humble Naturalist	|1|G
	Creature - Human Druid 1/3
	|T: Add one mana of any color. Spend this mana only to cast a creature spell. */

	/* CARD_ID_HUNTED_NIGHTMARE	21311
	Hunted Nightmare	|1|B|B
	Creature - Nightmare 4/5
	Menace
	When ~ enters the battlefield, target opponent puts a deathtouch counter on a creature they control. */

	/* CARD_ID_HUNTMASTER_LIGER	21312
	Huntmaster Liger	|3|W
	Creature - Cat 3/4
	Mutate |2|W (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, other creatures you control get +X/+X until end of turn, where X is the number of times this creature has mutated. */

	/* CARD_ID_ILLUNA_APEX_OF_WISHES	21313
	Illuna, Apex of Wishes	|2|G|U|R
	Legendary Creature - Beast Elemental Dinosaur 6/6
	Mutate |3|RG|U|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying, trample
	Whenever this creature mutates, exile cards from the top of your library until you exile a nonland permanent card. Put that card onto the battlefield or into your hand. */

int card_imposing_vantasaur(int player, int card, event_t event){
	/* CARD_ID_IMPOSING_VANTASAUR	21314
	Imposing Vantasaur	|5|W
	Creature - Dinosaur 3/6
	Vigilance
	Cycling |1 (|1, Discard this card: Draw a card.) */

	vigilance(player, card, event);
	return cycling(player, card, event, MANACOST_X(1));
}

	/* CARD_ID_INDATHA_CRYSTAL	21315 => 0x200a1dd card_blasted_landscape
	Indatha Crystal	|3
	Artifact
	|T: Add |W, |B, or |G.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_INDATHA_TRIOME	21316
	Indatha Triome	""
	Land - |H2Plains |H2Swamp |H2Forest
	(|T: Add |W, |B, or |G.)
	~ enters the battlefield tapped.
	Cycling |3 (|3, Discard this card: Draw a card.) */

	/* CARD_ID_INSATIABLE_HEMOPHAGE	21317
	Insatiable Hemophage	|3|B
	Creature - Nightmare 3/3
	Mutate |2|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Deathtouch
	Whenever this creature mutates, each opponent loses X life and you gain X life, where X is the number of times this creature has mutated. */

int card_inspired_ultimatum(int player, int card, event_t event){
	/* CARD_ID_INSPIRED_ULTIMATUM	21318
	Inspired Ultimatum	|U|U|R|R|R|W|W
	Sorcery
	Target player gains 5 life, ~ deals 5 damage to any target, then you draw five cards. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	target_definition_t td_any;
	default_target_definition(player, card, &td_any, TYPE_CREATURE|TARGET_TYPE_PLANESWALKER);
	td_any.zone = TARGET_ZONE_CREATURE_OR_PLAYER;

	target_definition_t td_player;
	default_target_definition(player, card, &td_player, 0);
	td_player.zone = TARGET_ZONE_PLAYERS;
	if( event == EVENT_CAN_CAST ){
		return generic_spell(player, card, event, GS_CAN_TARGET, &td_any, NULL, 2, NULL);
	}
	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		if( new_pick_target(&td_player, "Select target player to gain life.", 0, 1 | GS_LITERAL_PROMPT) )
			new_pick_target(&td_any, "Select target for damage.", 1, 1 | GS_LITERAL_PROMPT);
		return 0;
	}
	if( event == EVENT_RESOLVE_SPELL ){
		card_instance_t* inst = get_card_instance(player, card);
		if( valid_target(&td_player) )
			gain_life(inst->targets[0].player, 5);
		if( validate_target(player, card, &td_any, 1) )
			damage_creature(inst->targets[1].player, inst->targets[1].card, 5, player, card);
		if( valid_target(&td_player) || validate_target(player, card, &td_any, 1) )
			draw_cards(player, 5);
		kill_card(player, card, KILL_DESTROY);
	}
	return 0;
}

	/* CARD_ID_JEGANTHA_THE_WELLSPRING	21319
	Jegantha, the Wellspring	|4|RG
	Legendary Creature - Elemental Elk 5/5
	Companion - No card in your starting deck has more than one of the same mana symbol in its mana cost. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	|T: Add |W|U|B|R|G. This mana can't be spent to pay generic mana costs. */

	/* CARD_ID_JUBILANT_SKYBONDER	21320
	Jubilant Skybonder	|1|WU|WU
	Creature - Human Wizard 2/2
	Flying
	Creatures you control with flying have "Spells your opponents cast that target this creature cost |2 more to cast." */

int card_kaheera_the_orphanguard(int player, int card, event_t event){
	/* CARD_ID_KAHEERA_THE_ORPHANGUARD	21321
	Kaheera, the Orphanguard	|1|GW|GW
	Legendary Creature - Cat Beast 3/2
	Companion - Each creature card in your starting deck is a Cat, Elemental, Nightmare, Dinosaur, or Beast card. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	Vigilance
	Each other creature you control that's a Cat, Elemental, Nightmare, Dinosaur, or Beast gets +1/+1 and has vigilance. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player];
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if((cards_data[deck[i]].type & TYPE_CREATURE) &&
					!(has_subtype_by_id(player, cards_data[deck[i]].id, SUBTYPE_CAT) ||
						has_subtype_by_id(player, cards_data[deck[i]].id, SUBTYPE_ELEMENTAL) ||
						has_subtype_by_id(player, cards_data[deck[i]].id, SUBTYPE_NIGHTMARE) ||
						has_subtype_by_id(player, cards_data[deck[i]].id, SUBTYPE_DINOSAUR) ||
						has_subtype_by_id(player, cards_data[deck[i]].id, SUBTYPE_BEAST))
			){
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(is_what(player, c, TYPE_CREATURE) &&
					!(has_subtype(player, c, SUBTYPE_CAT) ||
						has_subtype(player, c, SUBTYPE_ELEMENTAL) ||
						has_subtype(player, c, SUBTYPE_NIGHTMARE) ||
						has_subtype(player, c, SUBTYPE_DINOSAUR) ||
						has_subtype(player, c, SUBTYPE_BEAST))
			){
				return 0;
			}
		}
		return 1;
	}

	check_legend_rule(player, card, event);
	vigilance(player, card, event);

	if( (event == EVENT_ABILITIES || event == EVENT_POWER || event == EVENT_TOUGHNESS) && in_play(player, card) &&
		!(is_humiliated(player, card, AL_STATIC)) )
	{
		if( affected_card_controller == player && affected_card != card && is_what(affected_card_controller, affected_card, TYPE_CREATURE) ){
			if( has_subtype(affected_card_controller, affected_card, SUBTYPE_CAT) ||
				has_subtype(affected_card_controller, affected_card, SUBTYPE_ELEMENTAL) ||
				has_subtype(affected_card_controller, affected_card, SUBTYPE_NIGHTMARE) ||
				has_subtype(affected_card_controller, affected_card, SUBTYPE_DINOSAUR) ||
				has_subtype(affected_card_controller, affected_card, SUBTYPE_BEAST))
			{
				switch( event ){
						case EVENT_POWER:
						case EVENT_TOUGHNESS:
							event_result += 1;
							break;
						case EVENT_ABILITIES:
							vigilance(affected_card_controller, affected_card, event);
							break;
						default:
							break;

				}
			}
		}
	}
	return hybrid(player, card, event);
}

	/* CARD_ID_KEENSIGHT_MENTOR	21322
	Keensight Mentor	|2|W
	Creature - Human Cleric 1/4
	When ~ enters the battlefield, put a vigilance counter on target non-Human creature you control.
	|1|W, |T: Put a +1/+1 counter on each creature you control with vigilance. */

	/* CARD_ID_KEEP_SAFE	21323
	Keep Safe	|1|U
	Instant
	Counter target spell that targets a permanent you control.
	Draw a card. */

int card_keruga_the_macrosage(int player, int card, event_t event){
	/* CARD_ID_KERUGA_THE_MACROSAGE	21324
	Keruga, the Macrosage	|3|GU|GU
	Legendary Creature - Dinosaur Hippo 5/4
	Companion - Your starting deck contains only cards with converted mana cost 3 or greater and land cards. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	When ~ enters the battlefield, draw a card for each other permanent you control with converted mana cost 3 or greater. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player];
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if(!(cards_data[deck[i]].type & TYPE_LAND) && get_cmc_by_internal_id(deck[i]) < 3){
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(!is_what(player, c, TYPE_LAND) && get_cmc(player, c) < 3 ){
				return 0;
			}
		}
		return 1;
	}

	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_PERMANENT);
		test.cmc = 2;
		test.cmc_flag = F5_CMC_GREATER_THAN_VALUE;
		draw_cards(player, check_battlefield_for_special_card(player, card, player, 4, &test));
	}
	return 0;
}

	/* CARD_ID_KETRIA_CRYSTAL	21325 => 0x200a1dd card_blasted_landscape
	Ketria Crystal	|3
	Artifact
	|T: Add |G, |U, or |R.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_KETRIA_TRIOME	21326
	Ketria Triome	""
	Land - |H2Forest |H2Island |H2Mountain
	(|T: Add |G, |U, or |R.)
	~ enters the battlefield tapped.
	Cycling |3 (|3, Discard this card: Draw a card.) */

int card_kinnan_bonder_prodigy(int player, int card, event_t event){
	/* CARD_ID_KINNAN_BONDER_PRODIGY	21327
	Kinnan, Bonder Prodigy	|G|U
	Legendary Creature - Human Druid 2/2
	Whenever you tap a nonland permanent for mana, add one mana of any type that permanent produced.
	|5|G|U: Look at the top five cards of your library. You may put a non-Human creature card from among them onto the battlefield. Put the rest on the bottom of your library in a random order. */
	if(!IS_GAA_EVENT(event)){
		if( ! is_humiliated(player, card, AL_TRIG) ){
			switch (event){
				case EVENT_TAP_CARD:
					if (is_what(affected_card_controller, affected_card, TYPE_LAND)){
						return 0;
					}

					if (!in_play(player, card)){	// Seems unnecessary, but it's explicitly checked in the exe version, and is harmless
						return 0;
					}

					produce_mana_of_any_type_tapped_for(player, card, 1);

					return 0;

				case EVENT_COUNT_MANA:
					if (is_what(affected_card_controller, affected_card, TYPE_LAND)){
						return 0;
					}

					if (!in_play(player, card)){	// Seems unnecessary, but it's explicitly checked in the exe version, and is harmless
						return 0;
					}

					// A check for EA_MANA_SOURCE is conspicuous by its absence in the exe version.
					if (is_tapped(affected_card_controller, affected_card) || is_animated_and_sick(affected_card_controller, affected_card)
						|| !can_produce_mana(affected_card_controller, affected_card) ){
						return 0;
					}

					int num_colors = 0;
					color_t col;
					card_instance_t* aff_instance = get_card_instance(affected_card_controller, affected_card);
					for (col = COLOR_COLORLESS; col <= COLOR_ARTIFACT; ++col){
						if (aff_instance->card_color & (1 << col)){
							++num_colors;
						}
					}

					if (num_colors > 0){
						declare_mana_available_hex(affected_card_controller, aff_instance->card_color, 1);
					} else {
						declare_mana_available(affected_card_controller, single_color_test_bit_to_color(aff_instance->card_color), 1);
					}

					return 0;

				case EVENT_CAN_CAST:
					return 1;

				case EVENT_CAST_SPELL:
					if (affect_me(player, card)){
						ai_modifier += 48;
					}
					return 0;

				default:
					return 0;
			}
		}
	}
	else{
		if( event == EVENT_RESOLVE_ACTIVATION ){
			test_definition_t test;
			new_default_test_definition(&test, TYPE_CREATURE, "Select a non-Human creature card.");
			test.subtype = SUBTYPE_HUMAN;
			test.subtype_flag = DOESNT_MATCH;
			reveal_top_cards_of_library_and_choose(player, card, player, 5, 0, TUTOR_PLAY, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		}
		return generic_activated_ability(player, card, event, 0, MANACOST_XGU(5, 1, 1), 0, NULL, NULL);
	}
	return 0;
}

int card_kogla_the_titan_ape(int player, int card, event_t event){
	/* CARD_ID_KOGLA_THE_TITAN_APE	21328
	Kogla, the Titan Ape	|3|G|G|G
	Legendary Creature - Ape 7/6
	When ~ enters the battlefield, it fights up to one target creature you don't control.
	Whenever ~ attacks, destroy target artifact or enchantment defending player controls.
	|1|G: Return target Human you control to its owner's hand. ~ gains indestructible until end of turn. */
	check_legend_rule(player, card, event);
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

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY, 0);
	if ( event == EVENT_DAT_ABILITY )
	{
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_ARTIFACT | TYPE_ENCHANTMENT);
		td.allowed_controller = 1-player;
		td.allow_cancel = 0;

		if (can_target(&td) && pick_target(&td, "TARGET_ARTIFACT_ENCHANTMENT"))
			kill_target0(player, card, KILL_DESTROY);
		get_card_instance(player, card)->number_of_targets = 0;
	}

	if(!IS_GAA_EVENT(event))
		return 0;

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.required_subtype = SUBTYPE_HUMAN;
	td.allowed_controller = player;

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if(valid_target(&td)){
			card_instance_t* inst = get_card_instance(player, card);
			bounce_permanent(inst->targets[0].player, inst->targets[0].card);
			pump_ability_until_eot_no_repeat(player, card, inst->parent_controller, inst->parent_card, 0, SP_KEYWORD_INDESTRUCTIBLE);
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_LITERAL_PROMPT, MANACOST_XG(1, 1), 0, &td, "Select target Human you control.");
}

	/* CARD_ID_LABYRINTH_RAPTOR	21329
	Labyrinth Raptor	|B|R
	Creature - Nightmare Dinosaur 2/2
	Menace
	Whenever a creature you control with menace becomes blocked, defending player sacrifices a creature blocking it.
	|B|R: Creatures you control with menace get +1/+0 until end of turn. */

int card_lava_serpent(int player, int card, event_t event){
	/* CARD_ID_LAVA_SERPENT	21330
	Lava Serpent	|5|R
	Creature - Elemental Serpent 5/5
	Haste
	Cycling |2 (|2, Discard this card: Draw a card.) */

	haste(player, card, event);
	return cycling(player, card, event, MANACOST_X(2));
}

	/* CARD_ID_LAVABRINK_VENTURER	21331
	Lavabrink Venturer	|2|W
	Creature - Human Soldier 3/3
	As ~ enters the battlefield, choose odd or even. (Zero is even.)
	~ has protection from each converted mana cost of the chosen value. */

	/* CARD_ID_LIGHT_OF_HOPE	21332
	Light of Hope	|W
	Instant
	Choose one -
	* You gain 4 life.
	* Destroy target enchantment.
	* Put a +1/+1 counter on target creature. */

	/* CARD_ID_LORE_DRAKKIS	21333
	Lore Drakkis	|1|U|R
	Creature - Lizard Beast 2/3
	Mutate |UR|UR (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, return target instant or sorcery card from your graveyard to your hand. */

int card_lukka_coppercoat_outcast(int player, int card, event_t event){
	/* CARD_ID_LUKKA_COPPERCOAT_OUTCAST	21334
	Lukka, Coppercoat Outcast	|3|R|R
	Legendary Planeswalker - Lukka (5)
	+1: Exile the top three cards of your library. Creature cards exiled this way gain "You may cast this card from exile as long as you control a ~ planeswalker."
	-2: Exile target creature you control, then reveal cards from the top of your library until you reveal a creature card with higher converted mana cost. Put that card onto the battlefield and the rest on the bottom of your library in a random order.
	-7: Each creature you control deals damage equal to its power to each opponent. */
	check_legend_rule(player, card, event);

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 5);
	}

	enum{
		CHOICE_LIBRARY = 1,
		CHOICE_CREATURE,
		CHOICE_ULTIMATE,
	};

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);
	td.allowed_controller = player;

	card_instance_t *inst = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		inst->info_slot = inst->number_of_targets = 0;

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Exile top 3", 					1, 					10, 		+1,
							"Exile a creature", 			can_target(&td), 	10, 	-2,
							"Creature smash", 				1, 					20, 	-7);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}

		if( choice == CHOICE_CREATURE ){
			new_pick_target(&td, "TARGET_CREATURE", 0, 1);
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = inst->info_slot;

		if( choice == CHOICE_LIBRARY ){
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			exile_top_x_card_you_may_play_them(inst->parent_controller, inst->parent_card, 3, &test, player, MPCFE_LUKKA);
		}

		if( choice == CHOICE_CREATURE && valid_target(&td) ){
			int cmc = get_cmc(inst->targets[0].player, inst->targets[0].card);
			kill_target0(player, card, KILL_EXILE);
			test_definition_t test;
			default_test_definition(&test, TYPE_CREATURE);
			test.cmc = cmc;
			test.cmc_flag = F5_CMC_GREATER_THAN_VALUE;
			reveal_card_until_you_reveal_test(player, player, &test, RCUYRT_PUT_REST_ON_BOTTOM_RANDOM | RCUYRT_PUT_TEST_INTO_PLAY);
		}

		if( choice == CHOICE_ULTIMATE ){
			int c = active_cards_count[player]-1;
			while( c > -1 ){
					if( in_play(player, c) ){
						if( is_what(player, c, TYPE_CREATURE) )
							damage_player(1-player, get_power(player, c), player, c);
					}
					c--;
			}
		}
	}

	return planeswalker(player, card, event, 5);
}

static int luminous_broodmoth_effect(int player, int card, event_t event){

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		card_instance_t *instance = get_card_instance(player, card);
		if( instance->damage_target_player > -1 ){
			if( get_id(instance->damage_target_player, instance->damage_target_card) != CARD_ID_LUMINOUS_BROODMOTH ){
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
					}
				}
				test_definition_t test;
				default_test_definition(&test, TYPE_CREATURE);
				test.keyword = KEYWORD_FLYING;
				test.keyword_flag = DOESNT_MATCH;
				count_for_gfp_ability_and_store_values(player, card, event, player, 0, &test,
														GFPC_TRACK_DEAD_CREATURES | GFPC_STORE_OWNER, 0);
			}
		}
	}

	int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( amount && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		card_instance_t *instance = get_card_instance(player, card);
		int i;
		for(i=1; i<amount+1; i++){
			int owner = instance->targets[i].player;
			int iid = instance->targets[i].card;
			int card_added = seek_grave_for_id_to_reanimate(owner, -1, owner, cards_data[iid].id, REANIMATE_DEFAULT);
			if( card_added != -1 )
				add_counter(player, card, owner, card_added, COUNTER_FLYING);
		}
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP && ! check_status(player, card, STATUS_INVISIBLE_FX) ){
		kill_card(player, card, KILL_EXILE);
	}

	return 0;
}
int card_luminous_broodmoth(int player, int card, event_t event){
	/* CARD_ID_LUMINOUS_BROODMOTH	21335
	Luminous Broodmoth	|2|W|W
	Creature - Insect 3/4
	Flying
	Whenever a creature you control without flying dies, return it to the battlefield under its owner's control with a flying counter on it. */

	if( event == EVENT_STATIC_EFFECTS && affect_me(player, card) ){
		int found = 0;
		int c;
		for(c=0; c<active_cards_count[player]; c++){
			if( in_play(player, c) && is_what(player, c, TYPE_EFFECT) ){
				card_instance_t *inst = get_card_instance(player, c);
				if( inst->info_slot_fn == luminous_broodmoth_effect ){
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
			int legacy = create_targetted_legacy_effect(player, card, &luminous_broodmoth_effect, player, card);
			card_instance_t *inst = get_card_instance(player, legacy);
			inst->targets[0].player = player;
			inst->targets[0].card = card;
			inst->number_of_targets = 1;
			add_status(player, legacy, STATUS_INVISIBLE_FX);
		}
	}

	if( event == EVENT_GRAVEYARD_FROM_PLAY ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.keyword = KEYWORD_FLYING;
		test.keyword_flag = DOESNT_MATCH;
		count_for_gfp_ability_and_store_values(player, card, event, player, 0, &test,
												GFPC_TRACK_DEAD_CREATURES | GFPC_STORE_OWNER, 0);
	}

	if( get_card_instance(player, card)->kill_code <= 0 ){
		int amount = resolve_gfp_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
		if( amount ){
			int i;
			for(i=0; i<amount; i++){
				card_instance_t *instance= get_card_instance(player, card);
				int owner = instance->targets[i].player;
				int iid = instance->targets[i].card;
				int card_added = seek_grave_for_id_to_reanimate(owner, -1, owner, cards_data[iid].id, REANIMATE_DEFAULT);
				if( card_added != -1 )
					add_counter(player, card, owner, card_added, COUNTER_FLYING);
			}
		}
	}

	return 0;
}

	/* CARD_ID_LURKING_DEADEYE	21336
	Lurking Deadeye	|3|B
	Creature - Human Assassin 4/2
	Flash
	When ~ enters the battlefield, destroy target creature that was dealt damage this turn. */

int card_lurrus_of_the_dream_den(int player, int card, event_t event){
	/* CARD_ID_LURRUS_OF_THE_DREAM_DEN	21337
	Lurrus of the Dream-Den	|1|WB|WB
	Legendary Creature - Cat Nightmare 3/2
	Companion - Each permanent card in your starting deck has converted mana cost 2 or less. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	Lifelink
	During each of your turns, you may cast one permanent spell with converted mana cost 2 or less from your graveyard. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player], lurrus_count = 0;
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if(is_what(-1, deck[i], TYPE_PERMANENT) && get_cmc_by_internal_id(deck[i]) > 2){
				if( deck[i] == get_internal_card_id_from_csv_id(CARD_ID_LURRUS_OF_THE_DREAM_DEN) && !lurrus_count ){
					lurrus_count = 1;
					continue;
				}
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(is_what(player, c, TYPE_PERMANENT) && get_cmc(player, c) > 2 ){
				if( get_id(player, c) == CARD_ID_LURRUS_OF_THE_DREAM_DEN && !lurrus_count ){
					lurrus_count = 1;
					continue;
				}
			}
				return 0;
		}
		return 1;
	}

	check_legend_rule(player, card, event);
	lifelink(player, card, event);

	if(!IS_GAA_EVENT(event))
		return 0;

	card_instance_t* instance = get_card_instance(player, card);

	if( event == EVENT_CAN_ACTIVATE && !(is_humiliated(player, card, AL_STATIC)) && current_turn == player ){
		if( instance->info_slot != 66 ){
			int result = 0;
			int i;
			const int *grave = get_grave(player);
			for(i=0; i<count_graveyard(player); i++){
				if( is_what(-1, grave[i], TYPE_PERMANENT) && !is_what(-1, grave[i], TYPE_LAND) && get_cmc_by_internal_id(grave[i]) <= 2 && has_mana_to_cast_iid(player, event, grave[i]) &&
					(is_what(-1, grave[i], TYPE_INSTANT | TYPE_INTERRUPT) || can_sorcery_be_played(player, event))
				  ){
					int cpt = can_legally_play_iid(player, grave[i]);
					if( cpt == 99 ){
						return 99;
					}
					if( cpt ){
						result = cpt;
					}
				}
			}
			return result;
		}
	}

	if( event == EVENT_ACTIVATE ){
		int playable[2][count_graveyard(player)];
		int pc = 0;
		int i;
		const int *grave = get_grave(player);
		for(i=0; i<count_graveyard(player); i++){
			if( is_what(-1, grave[i], TYPE_PERMANENT) && !is_what(-1, grave[i], TYPE_LAND) && get_cmc_by_internal_id(grave[i]) <= 2 && has_mana_to_cast_iid(player, event, grave[i]) &&
				(is_what(-1, grave[i], TYPE_INSTANT | TYPE_INTERRUPT) || can_sorcery_be_played(player, event))
			  ){
				if( can_legally_play_iid(player, grave[i]) ){
					playable[0][pc] = grave[i];
					playable[1][pc] = i;
					pc++;
				}
			}
		}
		test_definition_t test;
		new_default_test_definition(&test, TYPE_ANY, "Select a permanent card to play.");
		int selected = select_card_from_zone(player, player, playable[0], pc, 0, AI_MAX_VALUE, -1, &test);
		if( selected != -1 && charge_mana_from_id(player, -1, event, cards_data[playable[0][selected]].id)){
			instance->info_slot = 66;
			play_card_in_grave_for_free(player, player, playable[1][selected]); // Not really for free, but cards that check it usually allow cancelling, which would be disastrous here.  Should probably factor out the entire charge-mana/remove-from-grave/play-spell sequence.
			cant_be_responded_to = 1;	// The card cast from graveyard will be respondable to, but the extra activation effect from Karador won't be
		}
		else{
			spell_fizzled = 1;
		}
	}

	if( event == EVENT_CLEANUP ){
		instance->info_slot = 0;
	}

	return 0;
}

int card_lutri_the_spellchaser(int player, int card, event_t event){
	/* CARD_ID_LUTRI_THE_SPELLCHASER	21338
	Lutri, the Spellchaser	|1|UR|UR
	Legendary Creature - Elemental Otter 3/2
	Companion - Each nonland card in your starting deck has a different name. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	Flash
	When ~ enters the battlefield, if you cast it, copy target instant or sorcery spell you control. You may choose new targets for the copy. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int *deck = deck_ptr[player];
		int options[available_slots];
		memset(options, 0, available_slots);
		int i;
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if( !(cards_data[deck[i]].type & TYPE_LAND) ){
				int csvid = cards_data[deck[i]].id;
				if( options[csvid] )
					return 0;
				options[csvid]++;
			}
		}
		return 1;
	}
	check_legend_rule(player, card, event);

	if( trigger_condition == TRIGGER_COMES_INTO_PLAY && affect_me(player, card) && get_card_instance(player, card)->info_slot == 1 && !check_special_flags(player, card, SF_NOT_CAST) ){
		etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	}

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		counterspell_target_definition(player, card, &td, 0);
		//controller could have changed by now, but it will still be copied
		if( counterspell_validate(player, card, &td, 0) ){
			card_instance_t *instance = get_card_instance( player, card );
			copy_spell_from_stack(player, instance->targets[0].player, instance->targets[0].card);
		}
	}

	if(!IS_GS_EVENT(player, card, event))
		return hybrid(player, card, event);

	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_CAN_CAST ){
		target_definition_t td;
		counterspell_target_definition(player, card, &td, 0);
		td.allowed_controller = player;
		if( counterspell(player, card, event, &td, 0) ){
			instance->info_slot = 1;
			return 99;
		}
		else{
			instance->info_slot = 0;
			return 1;
		}
	}

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		hybrid(player, card, event);
		if( spell_fizzled != 1 ){
			target_definition_t td;
			counterspell_target_definition(player, card, &td, 0);
			td.allowed_controller = player;
			if( instance->info_slot == 1 ){
				counterspell(player, card, event, &td, 0);
			}
			else{
				ai_modifier-=30;
			}
		}
	}

	return 0;
}

	/* CARD_ID_MAJESTIC_AURICORN	21339
	Majestic Auricorn	|4|W
	Creature - Unicorn 4/4
	Mutate |3|W (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Vigilance
	Whenever this creature mutates, you gain 4 life. */

	/* CARD_ID_MANED_SERVAL	21340 => 0x200c122 card_serra_angel
	Maned Serval	|1|W
	Creature - Cat 1/4
	Vigilance */

	/* CARD_ID_MEMORY_LEAK	21341
	Memory Leak	|2|B
	Sorcery
	Target opponent reveals their hand. You choose a nonland card from that player's graveyard or hand and exile it.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_MIGRATION_PATH	21342
	Migration Path	|3|G
	Sorcery
	Search your library for up to two basic land cards, put them onto the battlefield tapped, then shuffle your library.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_MIGRATORY_GREATHORN	21343
	Migratory Greathorn	|3|G
	Creature - Beast 3/4
	Mutate |2|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, search your library for a basic land card, put it onto the battlefield tapped, then shuffle your library. */

	/* CARD_ID_MOMENTUM_RUMBLER	21344
	Momentum Rumbler	|3|R
	Creature - Dinosaur 3/3
	Whenever ~ attacks, if it doesn't have first strike, put a first strike counter on it.
	Whenever ~ attacks, if it has first strike, it gains double strike until end of turn. */

	/* CARD_ID_MONSTROUS_STEP	21345
	Monstrous Step	|4|G
	Sorcery
	Target creature gets +7/+7 until end of turn. Up to one other target creature blocks it this turn if able.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_MOSSCOAT_GORIAK	21346 => 0x200c122 card_serra_angel
	Mosscoat Goriak	|2|G
	Creature - Beast 2/4
	Vigilance */

	/* CARD_ID_MUTUAL_DESTRUCTION	21347
	Mutual Destruction	|B
	Sorcery
	This spell has flash as long as you control a permanent with flash.
	As an additional cost to cast this spell, sacrifice a creature.
	Destroy target creature. */

	/* CARD_ID_MYSTERIOUS_EGG	21348
	Mysterious Egg	|1
	Creature - Egg 0/2
	Whenever this creature mutates, put a +1/+1 counter on it. */

	/* CARD_ID_MYSTIC_SUBDUAL	21349
	Mystic Subdual	|1|U
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature gets -2/-0 and loses all abilities. (Mutating onto the creature won't give it new abilities. It can gain abilities in other ways.) */

	/* CARD_ID_MYTHOS_OF_BROKKOS	21350
	Mythos of Brokkos	|2|G|G
	Sorcery
	If |U|B was spent to cast this spell, search your library for a card, put that card into your graveyard, then shuffle your library.
	Return up to two permanent cards from your graveyard to your hand. */

	/* CARD_ID_MYTHOS_OF_ILLUNA	21351
	Mythos of Illuna	|2|U|U
	Sorcery
	Create a token that's a copy of target permanent. If |R|G was spent to cast this spell, instead create a token that's a copy of that permanent, except the token has "When this permanent enters the battlefield, if it's a creature, it fights up to one target creature you don't control." */

	/* CARD_ID_MYTHOS_OF_NETHROI	21352
	Mythos of Nethroi	|2|B
	Instant
	Destroy target nonland permanent if it's a creature or if |G|W was spent to cast this spell. */

	/* CARD_ID_MYTHOS_OF_SNAPDAX	21353
	Mythos of Snapdax	|2|W|W
	Sorcery
	Each player chooses an artifact, a creature, an enchantment, and a planeswalker from among the nonland permanents they control, then sacrifices the rest. If |B|R was spent to cast this spell, you choose the permanents for each player instead. */

	/* CARD_ID_MYTHOS_OF_VADROK	21354
	Mythos of Vadrok	|2|R|R
	Sorcery
	~ deals 5 damage divided as you choose among any number of target creatures and/or planeswalkers. If |W|U was spent to cast this spell, until your next turn, those permanents can't attack or block and their activated abilities can't be activated. */

	/* CARD_ID_NARSET_OF_THE_ANCIENT_WAY	21355
	Narset of the Ancient Way	|1|U|R|W
	Legendary Planeswalker - Narset (4)
	+1: You gain 2 life. Add |U, |R, or |W. Spend this mana only to cast a noncreature spell.
	-2: Draw a card, then you may discard a card. When you discard a nonland card this way, ~ deals damage equal to that card's converted mana cost to target creature or planeswalker.
	-6: You get an emblem with "Whenever you cast a noncreature spell, this emblem deals 2 damage to any target." */

	/* CARD_ID_NARSET_OF_THE_ANCIENT_WAY_EMBLEM	21356
	Narset of the Ancient Way Emblem	""(null-expansion)
	Emblem - Narset
	Whenever you cast a noncreature spell, this emblem deals 2 damage to any target. */

	/* CARD_ID_NECROPANTHER	21357
	Necropanther	|1|W|B
	Creature - Cat Nightmare 3/3
	Mutate |2|WB|WB (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, return target creature card with converted mana cost 3 or less from your graveyard to the battlefield. */

	/* CARD_ID_NETHROI_APEX_OF_DEATH	21358
	Nethroi, Apex of Death	|2|W|B|G
	Legendary Creature - Cat Nightmare Beast 5/5
	Mutate |4|GW|B|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Deathtouch, lifelink
	Whenever this creature mutates, return any number of target creature cards with total power 10 or less from your graveyard to the battlefield. */

	/* CARD_ID_NEUTRALIZE	21359
	Neutralize	|1|U|U
	Instant
	Counter target spell.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_NIGHTSQUAD_COMMANDO	21360
	Nightsquad Commando	|2|B
	Creature - Human Soldier 2/3
	When ~ enters the battlefield, if you attacked this turn, create a 1/1 |Swhite Human Soldier creature token. */

int card_obosh_the_preypiercer(int player, int card, event_t event){
	/* CARD_ID_OBOSH_THE_PREYPIERCER	21361
	Obosh, the Preypiercer	|3|BR|BR
	Legendary Creature - Hellion Horror 3/5
	Companion - Your starting deck contains only cards with odd converted mana costs and land cards. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	If a source you control with an odd converted mana cost would deal damage to a permanent or player, it deals double that damage to that permanent or player instead. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player];
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if(!cards_data[deck[i]].type & TYPE_LAND && get_cmc_by_internal_id(deck[i]) % 2 == 0){
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(!is_what(player, c, TYPE_LAND) && get_cmc(player, c) % 2 == 0 ){
				return 0;
			}
		}
		return 1;
	}
	check_legend_rule(player, card, event);
	card_instance_t* damage = damage_being_dealt(event);
	if (damage
			&& damage->damage_source_player == player && get_cmc(damage->damage_source_player, damage->damage_source_card) % 2 != 0)
		damage->info_slot *= 2;

	return hybrid(player, card, event);
}

	/* CARD_ID_OF_ONE_MIND	21362
	Of One Mind	|2|U
	Sorcery
	This spell costs |2 less to cast if you control a Human creature and a non-Human creature.
	Draw two cards. */

	/* CARD_ID_OFFSPRINGS_REVENGE	21363
	Offspring's Revenge	|2|R|W|B
	Enchantment
	At the beginning of combat on your turn, exile target |Sred, |Swhite, or |Sblack creature card from your graveyard. Create a token that's a copy of that card, except it's 1/1. It gains haste until your next turn. */

	/* CARD_ID_OMINOUS_SEAS	21364
	Ominous Seas	|1|U
	Enchantment
	Whenever you draw a card, put a foreshadow counter on ~.
	Remove eight foreshadow counters from ~: Create an 8/8 |Sblue Kraken creature token.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_PARCELBEAST	21365
	Parcelbeast	|2|G|U
	Creature - Elemental Beast 2/4
	Mutate |G|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	|1, |T: Look at the top card of your library. If it's a land card, you may put it onto the battlefield. If you don't put the card onto the battlefield, put it into your hand. */

	/* CARD_ID_PATAGIA_TIGER	21366
	Patagia Tiger	|4|W
	Creature - Cat 3/4
	Flying
	When ~ enters the battlefield, target Human you control gets +2/+2 until end of turn. */

	/* CARD_ID_PERIMETER_SERGEANT	21367
	Perimeter Sergeant	|2|W
	Creature - Human Soldier 3/2
	Whenever ~ attacks, other Humans you control get +1/+0 until end of turn. */

	/* CARD_ID_PHASE_DOLPHIN	21368
	Phase Dolphin	|2|U
	Creature - Elemental Whale 1/4
	Whenever ~ attacks, another target attacking creature can't be blocked this turn. */

	/* CARD_ID_POLLYWOG_SYMBIOTE	21369
	Pollywog Symbiote	|1|U
	Creature - Frog 1/3
	Each creature spell you cast costs |1 less to cast if it has mutate.
	Whenever you cast a creature spell, if it has mutate, draw a card, then discard a card. */

	/* CARD_ID_PORCUPARROT	21370
	Porcuparrot	|3|R
	Creature - Bird Beast 3/4
	Mutate |2|R (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	|T: This creature deals X damage to any target, where X is the number of times this creature has mutated. */

	/* CARD_ID_POUNCING_SHORESHARK	21371
	Pouncing Shoreshark	|4|U
	Creature - Shark Beast 4/3
	Mutate |3|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flash
	Whenever this creature mutates, you may return target creature an opponent controls to its owner's hand. */

	/* CARD_ID_PRICKLY_MARMOSET	21372
	Prickly Marmoset	|2|R
	Creature - Monkey 2/3
	First strike
	Whenever you cycle a card, ~ gets +2/+0 until end of turn. */

	/* CARD_ID_PRIMAL_EMPATHY	21373
	Primal Empathy	|1|G|U
	Enchantment
	At the beginning of your upkeep, draw a card if you control a creature with the greatest power among creatures on the battlefield. Otherwise, put a +1/+1 counter on a creature you control. */

	/* CARD_ID_PROUD_WILDBONDER	21374
	Proud Wildbonder	|2|RG|RG
	Creature - Human Warrior 4/3
	Trample
	Creatures you control with trample have "You may have this creature assign its combat damage as though it weren't blocked." */

	/* CARD_ID_PYROCERATOPS	21375
	Pyroceratops	|3|R => 0x2010579 card_deeproot_champion
	Creature - Elemental Dinosaur 2/3
	Trample
	Whenever you cast a noncreature spell, put a +1/+1 counter on ~. */

	/* CARD_ID_QUARTZWOOD_CRASHER	21376
	Quartzwood Crasher	|2|R|R|G
	Creature - Dinosaur Beast 6/6
	Trample
	Whenever one or more creatures you control with trample deal combat damage to a player, create an X/X |Sgreen Dinosaur Beast creature token with trample, where X is the amount of damage those creatures dealt to that player. */

	/* CARD_ID_RAKING_CLAWS	21377
	Raking Claws	|1|R
	Instant
	Target creature gains double strike until end of turn.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_RAM_THROUGH	21378
	Ram Through	|1|G
	Instant
	Target creature you control deals damage equal to its power to target creature you don't control. If the creature you control has trample, excess damage is dealt to that creature's controller instead. */

	/* CARD_ID_RAUGRIN_CRYSTAL	21379 => 0x200a1dd card_blasted_landscape
	Raugrin Crystal	|3
	Artifact
	|T: Add |U, |R, or |W.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_RAUGRIN_TRIOME	21380
	Raugrin Triome	""
	Land - |H2Island |H2Mountain |H2Plains
	(|T: Add |U, |R, or |W.)
	~ enters the battlefield tapped.
	Cycling |3 (|3, Discard this card: Draw a card.) */

	/* CARD_ID_RECONNAISSANCE_MISSION	21381
	Reconnaissance Mission	|2|U|U
	Enchantment
	Whenever a creature you control deals combat damage to a player, you may draw a card.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_REGAL_LEOSAUR	21382
	Regal Leosaur	|R|W
	Creature - Dinosaur Cat 2/2
	Mutate |1|RW|RW (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, other creatures you control get +2/+1 until end of turn. */

	/* CARD_ID_REPTILIAN_REFLECTION	21383
	Reptilian Reflection	|2|R
	Enchantment
	Whenever you cycle a card, you may have ~ become a 5/4 Dinosaur creature with trample and haste in addition to its other types until end of turn. */

	/* CARD_ID_RIELLE_THE_EVERWISE	21384
	Rielle, the Everwise	|1|U|R
	Legendary Creature - Human Wizard 0/3
	~ gets +1/+0 for each instant and sorcery card in your graveyard.
	Whenever you discard one or more cards for the first time each turn, draw that many cards. */

static int iid_has_cycling(int iid, intptr_t me, int player, int card){
	if( cards_data[iid].cc[2] == 4 ){
		return 1;
	}
	return 0;
}
int card_rooting_moloch(int player, int card, event_t event){
	/* CARD_ID_ROOTING_MOLOCH	21385
	Rooting Moloch	|4|R
	Creature - Lizard 4/4
	When ~ enters the battlefield, exile target card with a cycling ability from your graveyard. Until the end of your next turn, you may play that card.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	test_definition_t test;
	new_default_test_definition(&test, TYPE_ANY, "Select a card with Cycling.");
	test.special_selection_function = iid_has_cycling;
	if( event == EVENT_ETB_ABILITY && new_special_count_grave(player, &test) ){
		int selected = new_select_a_card(player, player, TUTOR_FROM_GRAVE, 1, AI_MAX_VALUE, 0, &test);
		if( selected != -1 ){
			int iid = get_grave(player)[selected];
			rfg_card_from_grave(player, selected);
			create_may_play_card_from_exile_effect(player, card, player, cards_data[iid].id, MPCFE_UNTIL_END_OF_YOUR_NEXT_TURN);
		}
	}
	return cycling(player, card, event, MANACOST_X(2));
}

int card_ruinous_ultimatum(int player, int card, event_t event){
	/* CARD_ID_RUINOUS_ULTIMATUM	21386
	Ruinous Ultimatum	|R|R|W|W|W|B|B
	Sorcery
	Destroy all nonland permanents your opponents control. */
	if(!IS_GS_EVENT(player, card, event))
		return 0;
	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t test;
		default_test_definition(&test, TYPE_LAND);
		test.type_flag = DOESNT_MATCH;
		new_manipulate_all(player, card, 1-player, &test, ACT_KILL_DESTROY);
		kill_card(player, card, KILL_DESTROY);
	}
	return basic_spell(player, card, event);
}

	/* CARD_ID_RUMBLING_ROCKSLIDE	21387 => 0x2009aa3 card_ground_assault
	Rumbling Rockslide	|3|R
	Sorcery
	~ deals damage to target creature equal to the number of lands you control. */

	/* CARD_ID_SANCTUARY_LOCKDOWN	21388
	Sanctuary Lockdown	|2|W
	Enchantment
	Humans you control get +1/+1.
	|2, Tap two untapped Humans you control: Tap target creature an opponent controls. */

	/* CARD_ID_SANCTUARY_SMASHER	21389
	Sanctuary Smasher	|4|R|R
	Creature - Rhino Beast 6/4
	First strike
	Cycling |2|R (|2|R, Discard this card: Draw a card.)
	When you cycle ~, put a first strike counter on target creature you control. */

	/* CARD_ID_SAVAI_CRYSTAL	21390 => 0x200a1dd card_blasted_landscape
	Savai Crystal	|3
	Artifact
	|T: Add |R, |W, or |B.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_SAVAI_SABERTOOTH	21391 => 0x401000 vanilla
	Savai Sabertooth	|1|W
	Creature - Cat 3/1 */

	/* CARD_ID_SAVAI_THUNDERMANE	21392
	Savai Thundermane	|R|W
	Creature - Elemental Cat 3/2
	Whenever you cycle a card, you may pay |2. When you do, ~ deals 2 damage to target creature and you gain 2 life. */

	/* CARD_ID_SAVAI_TRIOME	21393
	Savai Triome	""
	Land - |H2Mountain |H2Plains |H2Swamp
	(|T: Add |R, |W, or |B.)
	~ enters the battlefield tapped.
	Cycling |3 (|3, Discard this card: Draw a card.) */

	/* CARD_ID_SEA_DASHER_OCTOPUS	21394
	Sea-Dasher Octopus	|1|U|U
	Creature - Octopus 2/2
	Mutate |1|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flash
	Whenever this creature deals combat damage to a player, draw a card. */

	/* CARD_ID_SERRATED_SCORPION	21395
	Serrated Scorpion	|B
	Creature - Scorpion 1/2
	When ~ dies, it deals 2 damage to each opponent and you gain 2 life. */

	/* CARD_ID_SHARK	21396
	Shark	""(token)
	Creature - Shark 100/100
	Flying */

int card_shark_typhoon(int player, int card, event_t event){
	/* CARD_ID_SHARK_TYPHOON	21397
	Shark Typhoon	|5|U
	Enchantment
	Whenever you cast a noncreature spell, create an X/X |Sblue Shark creature token with flying, where X is that spell's converted mana cost.
	Cycling |X|1|U (|X|1|U, Discard this card: Draw a card.)
	When you cycle ~, create an X/X |Sblue Shark creature token with flying. */
	if( event == EVENT_CAN_ACTIVATE_FROM_HAND ){
		return cycling(player, card, event, MANACOST_XU(1, 1));
	}
	if( event == EVENT_ACTIVATE_FROM_HAND ){
		int rv = cycling(player, card, event, MANACOST_XU(1, 1));
		charge_mana(player, COLOR_COLORLESS, -1);
		if( spell_fizzled != 1 ){
			get_card_instance(player, card)->info_slot = x_value;
		}
		return rv;
	}

	if( event == EVENT_RESOLVE_ACTIVATION_FROM_HAND && !spell_fizzled && !(player_bits[player] & PB_GY_ABILITIES_DISABLED) ){
		int pt = get_card_instance(player, card)->info_slot;
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SHARK, &token);
		token.key_plus = KEYWORD_FLYING;
		token.pow = pt;
		token.tou = pt;
		generate_token(&token);
		return cycling(player, card, event, MANACOST_XU(1, 1));
	}

	if( trigger_condition == TRIGGER_SPELL_CAST && affect_me(player, card) ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.type_flag = DOESNT_MATCH;
		sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, 0, &test, player, card);	
	}

	if( event == EVENT_SP_ABILITY ){ 
		int pt = get_cmc(trigger_cause_controller, trigger_cause);
		token_generation_t token;
		default_token_definition(player, card, CARD_ID_SHARK, &token);
		token.key_plus = KEYWORD_FLYING;
		token.pow = pt;
		token.tou = pt;
		generate_token(&token);
	}

	return global_enchantment(player, card, event);
}

	/* CARD_ID_SHREDDED_SAILS	21398
	Shredded Sails	|1|R
	Instant
	Choose one -
	* Destroy target artifact.
	* ~ deals 4 damage to target creature with flying.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_SKULL_PROPHET	21399
	Skull Prophet	|B|G
	Creature - Human Druid 3/1
	|T: Add |B or |G.
	|T: Mill two cards. */

	/* CARD_ID_SKYCAT_SOVEREIGN	21400
	Skycat Sovereign	|W|U
	Creature - Elemental Cat 1/1
	Flying
	~ gets +1/+1 for each other creature you control with flying.
	|2|W|U: Create a 1/1 |Swhite Cat Bird creature token with flying. */

	/* CARD_ID_SLEEPER_DART	21401
	Sleeper Dart	|2
	Artifact
	When ~ enters the battlefield, draw a card.
	|T, Sacrifice ~: Target creature doesn't untap during its controller's next untap step. */

	/* CARD_ID_SLITHERWISP	21402
	Slitherwisp	|U|B|B
	Creature - Elemental Nightmare 3/2
	Flash
	Whenever you cast another spell that has flash, you draw a card and each opponent loses 1 life. */

	/* CARD_ID_SNAPDAX_APEX_OF_THE_HUNT	21403
	Snapdax, Apex of the Hunt	|1|R|W|B
	Legendary Creature - Dinosaur Cat Nightmare 3/5
	Mutate |2|BR|W|W (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Double strike
	Whenever this creature mutates, it deals 4 damage to target creature or planeswalker an opponent controls and you gain 4 life. */

	/* CARD_ID_SNARE_TACTICIAN	21404
	Snare Tactician	|2|W
	Creature - Human Soldier 2/3
	Whenever you cycle a card, tap target creature an opponent controls. */

	/* CARD_ID_SOLID_FOOTING	21405
	Solid Footing	|W
	Enchantment - Aura
	Flash
	Enchant creature
	Enchanted creature gets +1/+1.
	As long as enchanted creature has vigilance, it assigns combat damage equal to its toughness rather than its power. */

	/* CARD_ID_SONG_OF_CREATION	21406
	Song of Creation	|1|G|U|R
	Enchantment
	You may play an additional land on each of your turns.
	Whenever you cast a spell, draw two cards.
	At the beginning of your end step, discard your hand. */

	/* CARD_ID_SONOROUS_HOWLBONDER	21407
	Sonorous Howlbonder	|1|BR|BR
	Creature - Human Warrior 2/2
	Menace
	Each creature you control with menace can't be blocked except by three or more creatures. */

	/* CARD_ID_SPELLEATER_WOLVERINE	21408
	Spelleater Wolverine	|2|R
	Creature - Wolverine 3/2
	~ has double strike as long as there are three or more instant and/or sorcery cards in your graveyard. */

	/* CARD_ID_SPLENDOR_MARE	21409
	Splendor Mare	|2|W
	Creature - Elk Unicorn 3/3
	Lifelink
	Cycling |1|W (|1|W, Discard this card: Draw a card.)
	When you cycle ~, put a lifelink counter on target creature you control. */

	/* CARD_ID_SPONTANEOUS_FLIGHT	21410
	Spontaneous Flight	|2|W
	Instant
	Target creature gets +2/+2 until end of turn. Put a flying counter on it. */

	/* CARD_ID_SPRINGJAW_TRAP	21411
	Springjaw Trap	|1
	Artifact
	Flash
	|4, |T, Sacrifice ~: It deals 3 damage to any target. */

int card_deeproot_champion (int player, int card, event_t event);
int card_sprite_dragon(int player, int card, event_t event){
	/* CARD_ID_SPRITE_DRAGON	21412
	Sprite Dragon	|U|R
	Creature - Faerie Dragon 1/1
	Flying, haste
	Whenever you cast a noncreature spell, put a +1/+1 counter on ~. */

	haste(player, card, event);
	return card_deeproot_champion (player, card, event);
}

	/* CARD_ID_STARTLING_DEVELOPMENT	21413
	Startling Development	|1|U
	Instant
	Until end of turn, target creature becomes a |Sblue Serpent with base power and toughness 4/4.
	Cycling |1 (|1, Discard this card: Draw a card.) */

	/* CARD_ID_STORMWILD_CAPRIDOR	21414
	Stormwild Capridor	|2|W
	Creature - Bird Goat 1/3
	Flying
	If noncombat damage would be dealt to ~, prevent that damage. Put a +1/+1 counter on ~ for each 1 damage prevented this way. */

	/* CARD_ID_SUDDEN_SPINNERETS	21415
	Sudden Spinnerets	|G
	Instant
	Target creature gets +1/+3 until end of turn. Put a reach counter on it. Untap it. */

	/* CARD_ID_SUFFOCATING_FUMES	21416
	Suffocating Fumes	|2|B
	Instant
	Creatures your opponents control get -1/-1 until end of turn.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_SURVIVORS_BOND	21417
	Survivors' Bond	|1|G
	Sorcery
	Choose one or both -
	* Return target Human creature card from your graveyard to your hand.
	* Return target non-Human creature card from your graveyard to your hand. */

	/* CARD_ID_SWALLOW_WHOLE	21418
	Swallow Whole	|W
	Sorcery
	As an additional cost to cast this spell, tap an untapped creature you control.
	Exile target tapped creature. Put a +1/+1 counter on the creature tapped to pay this spell's additional cost. */

	/* CARD_ID_TENTATIVE_CONNECTION	21419
	Tentative Connection	|3|R
	Sorcery
	This spell costs |3 less to cast if you control a creature with menace.
	Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. */

static int has_counter(int unused1, intptr_t unused2, int player, int card)
{
  return count_counters(player, card, -1);
}
int card_the_ozolith(int player, int card, event_t event){
	/* CARD_ID_THE_OZOLITH	21420
	The Ozolith	|1
	Legendary Artifact
	Whenever a creature you control leaves the battlefield, if it had counters on it, put those counters on ~.
	At the beginning of combat on your turn, if ~ has counters on it, you may move all counters from ~ onto target creature. */
	check_legend_rule(player, card, event);

	test_definition_t test;
	default_test_definition(&test, TYPE_CREATURE);
	test.special_selection_function = &has_counter;

	test_leaves_play(player, card, event, player, &test, 1, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		move_counters(player, card, player, card, trigger_cause_controller, trigger_cause, -1, -1);
	}

	if( event == EVENT_CHANGE_TYPE && !(player_has_legal_attacker(player)) )	//any_can_attack
		event_flags |= EA_FORCE_ATTACK;

	if( event == EVENT_MUST_ATTACK && !is_humiliated(player, card, AL_TRIG) && current_turn == player){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_CREATURE);
		card_instance_t* inst = get_card_instance(player, card);
		inst->number_of_targets = 0;
		new_pick_target(&td, "Select a creature for The Ozolith's counters.", 0, 1|GS_LITERAL_PROMPT);
		if( spell_fizzled != 1 ){
			move_counters(player, card, inst->targets[0].player, inst->targets[0].card, player, card, -1, -1);
		}
		inst->number_of_targets = 0;
	}
	return 0;
}

	/* CARD_ID_THIEVING_OTTER	21421 => 0x2005c41 card_thieving_magpie
	Thieving Otter	|2|U
	Creature - Otter 2/2
	Whenever ~ deals damage to an opponent, draw a card. */

	/* CARD_ID_THWART_THE_ENEMY	21422
	Thwart the Enemy	|2|G
	Instant
	Prevent all damage that would be dealt this turn by creatures your opponents control. */

	/* CARD_ID_TITANOTH_REX	21423
	Titanoth Rex	|7|G|G
	Creature - Dinosaur Beast 11/11
	Trample
	Cycling |1|G (|1|G, Discard this card: Draw a card.)
	When you cycle ~, put a trample counter on target creature you control. */

	/* CARD_ID_TITANS_NEST	21424
	Titans' Nest	|1|B|G|U
	Enchantment
	At the beginning of your upkeep, look at the top card of your library. You may put that card into your graveyard.
	Exile a card from your graveyard: Add |C. Spend this mana only to cast a colored spell without |X in its mana cost. */

	/* CARD_ID_TRUMPETING_GNARR	21425
	Trumpeting Gnarr	|1|G|U
	Creature - Beast 3/3
	Mutate |3|GU|GU (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Whenever this creature mutates, create a 3/3 |Sgreen Beast creature token. */

int card_umori_the_collector(int player, int card, event_t event){
	/* CARD_ID_UMORI_THE_COLLECTOR	21426
	Umori, the Collector	|2|BG|BG
	Legendary Creature - Ooze 4/5
	Companion - Each nonland card in your starting deck shares a card type. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	As ~ enters the battlefield, choose a card type.
	Spells you cast of the chosen type cost |1 less to cast. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player], umori_count = 0;
		type_t types_seen = (TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_SORCERY | TYPE_INSTANT | TYPE_INTERRUPT | TYPE_ARTIFACT | TARGET_TYPE_PLANESWALKER);
		for (i = 0; i < 500 && deck[i] != -1; i++){

			if(!is_what(-1, deck[i], TYPE_LAND) ){
				if( deck[i] == get_internal_card_id_from_csv_id(CARD_ID_UMORI_THE_COLLECTOR) && !umori_count ){
					umori_count = 1;
					continue;
				}
				type_t type = get_type_with_iid(-1, -1, deck[i]);
				types_seen &= type;
				if( types_seen == TYPE_NONE )
					return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			if(!is_what(player, c, TYPE_LAND) ){
				if( get_id(player, c) == 	CARD_ID_UMORI_THE_COLLECTOR && !umori_count ){
					umori_count = 1;
					continue;
				}
				type_t type = get_type(player, card);
				types_seen &= type;
				if( types_seen == TYPE_NONE )
					return 0;
			}
		}
		return 1;
	}
	check_legend_rule(player, card, event);
	if( event == EVENT_RESOLVE_SPELL ){
		int types[7] = {TYPE_CREATURE, TYPE_ENCHANTMENT, TYPE_SORCERY, (TYPE_INSTANT | TYPE_INTERRUPT), TYPE_ARTIFACT, TARGET_TYPE_PLANESWALKER, 9 /*tribal*/};
		int choice = do_dialog(player, player, card, -1, -1, " Creature\n Enchantment\n Sorcery\n Instant\n Artifact\n Planeswalker\n Tribal", internal_rand(5));
		get_card_instance(player, card)->targets[1].card = types[choice];
	}

	if( event == EVENT_MODIFY_COST_GLOBAL && affected_card_controller == player && ! is_humiliated(player, card, AL_STATIC) ){
		int sel_type = get_card_instance(player, card)->targets[1].card;
		if( sel_type > -1 && sel_type != 9){
			if( is_what(affected_card_controller, affected_card, sel_type) ){
				COST_COLORLESS--;
			}
		}
		else if( sel_type > -1 && sel_type == 9 ){
			if( is_tribal(affected_card_controller, affected_card) ){
				COST_COLORLESS--;
			}
		}
	}

	return hybrid(player, card, event);
}

	/* CARD_ID_UNBREAKABLE_BOND	21427
	Unbreakable Bond	|4|B
	Sorcery
	Return target creature card from your graveyard to the battlefield with a lifelink counter on it. */

	/* CARD_ID_UNEXPECTED_FANGS	21428
	Unexpected Fangs	|1|B
	Instant
	Put a +1/+1 counter and a lifelink counter on target creature. */

	/* CARD_ID_UNPREDICTABLE_CYCLONE	21429
	Unpredictable Cyclone	|3|R|R
	Enchantment
	If a cycling ability of another nonland card would cause you to draw a card, instead exile cards from the top of your library until you exile a card that shares a card type with the cycled card. You may cast that card without paying its mana cost. Then put the exiled cards that weren't cast this way on the bottom of your library in a random order.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_VADROK_APEX_OF_THUNDER	21430
	Vadrok, Apex of Thunder	|U|R|W
	Legendary Creature - Elemental Dinosaur Cat 3/3
	Mutate |1|WU|R|R (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying, first strike
	Whenever this creature mutates, you may cast target noncreature card with converted mana cost 3 or less from your graveyard without paying its mana cost. */

	/* CARD_ID_VALIANT_RESCUER	21431
	Valiant Rescuer	|1|W
	Creature - Human Soldier 3/1
	Whenever you cycle another card for the first time each turn, create a 1/1 |Swhite Human Soldier creature token.
	Cycling |2 (|2, Discard this card: Draw a card.) */


static int vivien_library_ability(int player, int card, event_t event){
	//	You may look at the top card of your library any time.
	//	You may cast creature spells from the top of your library.

	if(!IS_GAA_EVENT(event))
		return 0;

	if( event == EVENT_CAN_ACTIVATE ){
		int rv, iid = deck_ptr[player][0];
		if ( iid != -1 && is_what(-1, deck_ptr[player][0], TYPE_ARTIFACT) && has_mana_to_cast_iid(player, event, iid) && (rv = can_legally_play_iid_now(player, iid, event)) )
			return rv;

		return deck_ptr[player][0] != -1;
	}

	enum{
		CHOICE_REVEAL = 1,
		CHOICE_PLAY,
	};

	if( event == EVENT_ACTIVATE ){
		int ab1 = !IS_AI(player) && deck_ptr[player][0] != -1;
		int ab2 = deck_ptr[player][0] != -1 && is_what(-1, deck_ptr[player][0], TYPE_CREATURE) && can_legally_play_iid_now(player, deck_ptr[player][0], event) && has_mana_to_cast_iid(player, event, deck_ptr[player][0]);
		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_AUTOCHOOSE_IF_1, DLG_NO_STORAGE, DLG_SMALLCARD_ID(deck_ptr[player][0]),
							"Check top card of deck", ab1, 0,
							"Play top card", ab2, 10);
		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
		if( choice == CHOICE_REVEAL ){
			show_deck( player, deck_ptr[player], 1, "Here's the top card of your deck", 0, str_OK);
			spell_fizzled = 1;
		}
		if( choice == CHOICE_PLAY ){
			if( charge_mana_from_id(player, -1, event, cards_data[deck_ptr[player][0]].id) ){
				play_card_in_deck_for_free(player, player, 0);
				cant_be_responded_to = 1;
				spell_fizzled = 1;
			}
		}
	}

	return 0;
}
static int vivien_doubling_legacy(int player, int card, event_t event){

	sp_ability_trigger(player, event, RESOLVE_TRIGGER_MANDATORY, TYPE_CREATURE, NULL, player, card);	
	if( event == EVENT_SP_ABILITY ){ 
		int cmc = get_cmc(trigger_cause_controller, trigger_cause);
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.cmc = cmc;
		test.cmc_flag = F5_CMC_LESSER_THAN_VALUE;
		sprintf(test.message, "Select a creature card with mana value %d or less.", cmc-1);

		new_global_tutor(player, player, TUTOR_FROM_DECK, TUTOR_PLAY, 1, AI_MAX_CMC, &test);
		kill_card(player, card, KILL_EXILE);
	}

	if( event == EVENT_CLEANUP )
		kill_card(player, card, KILL_EXILE);

	return 0;
}
int card_vivien_monsters_advocate(int player, int card, event_t event){
	/* CARD_ID_VIVIEN_MONSTERS_ADVOCATE	21432
	Vivien, Monsters' Advocate	|3|G|G
	Legendary Planeswalker - Vivien (3)
	You may look at the top card of your library any time.
	You may cast creature spells from the top of your library.
	+1: Create a 3/3 |Sgreen Beast creature token. Put your choice of a vigilance counter, a reach counter, or a trample counter on it.
	-2: When you cast your next creature spell this turn, search your library for a creature card with lesser converted mana cost, put it onto the battlefield, then shuffle your library. */
	check_legend_rule(player, card, event);

	if (event == EVENT_RESOLVE_SPELL){
		create_targetted_legacy_activate(player, card, vivien_library_ability, player, card);
	}

	if( ! IS_GAA_EVENT(event) ){
		return planeswalker(player, card, event, 3);
	}

	enum{
		CHOICE_BEAST = 1,
		CHOICE_DOUBLE
	};

	card_instance_t *instance = get_card_instance(player, card);

	if (event == EVENT_ACTIVATE ){
		instance->info_slot = instance->number_of_targets = 0;
		int max_cmc = 0;
		if( player == AI ){
			int c;
			for(c = 0;c<active_cards_count[player];c++){
				int cmc;
				if( in_hand(player, c) && is_what(player, c, TYPE_CREATURE) && has_mana_to_cast_iid(player, event, get_original_internal_card_id(player, c)) && (cmc = get_cmc(player, c)) >= max_cmc )
					max_cmc = cmc;
			}
		}

		int choice = DIALOG(player, card, event, DLG_RANDOM, DLG_PLANESWALKER,
							"Create a beast", 					1,		3,			+1,
							"Double your next creature", 		1,		max_cmc,	-2);

		if( ! choice ){
			spell_fizzled = 1;
			return 0;
		}
	}

	if (event == EVENT_RESOLVE_ACTIVATION ){
		int choice = instance->info_slot;

		if( choice == CHOICE_BEAST ){
			int choice2 = DIALOG(player, card, EVENT_ACTIVATE, DLG_RANDOM, DLG_NO_STORAGE,
								"Vigilance", 1, 1,
								"Reach", 1, 1,
								"Trample", 1, 1);
			int counters[4] = {0, COUNTER_VIGILANCE, COUNTER_REACH, COUNTER_TRAMPLE};
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_BEAST, &token);
			token.action = TOKEN_ACTION_ADD_COUNTERS;
			token.action_argument = 1;
			SET_HIWORD(token.action_argument) = counters[choice2];
			generate_token(&token);
		}

		if( choice == CHOICE_DOUBLE ){
			create_legacy_effect(player, card, &vivien_doubling_legacy);
		}
	}

	return planeswalker(player, card, event, 3);
}

	/* CARD_ID_VOID_BECKONER	21433
	Void Beckoner	|6|B|B
	Creature - Nightmare Horror 8/8
	Deathtouch
	Cycling |2|B (|2|B, Discard this card: Draw a card.)
	When you cycle ~, put a deathtouch counter on target creature you control. */

	/* CARD_ID_VORACIOUS_GREATSHARK	21434
	Voracious Greatshark	|3|U|U
	Creature - Shark 5/4
	Flash
	When ~ enters the battlefield, counter target artifact or creature spell. */

	/* CARD_ID_VULPIKEET	21435
	Vulpikeet	|3|W
	Creature - Fox Bird 2/3
	Mutate |2|W (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying
	Whenever this creature mutates, put a +1/+1 counter on it. */

	/* CARD_ID_WEAPONIZE_THE_MONSTERS	21436
	Weaponize the Monsters	|R
	Enchantment
	|2, Sacrifice a creature: ~ deals 2 damage to any target. */

int card_whirlwind_of_thought(int player, int card, event_t event){
	/* CARD_ID_WHIRLWIND_OF_THOUGHT	21437
	Whirlwind of Thought	|1|U|R|W
	Enchantment
	Whenever you cast a noncreature spell, draw a card. */
	prowess_mode(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_SP_ABILITY )
		draw_a_card(player);
	return global_enchantment(player, card, event);
}

	/* CARD_ID_WHISPER_SQUAD	21438
	Whisper Squad	|B
	Creature - Human Soldier 1/1
	|1|B: Search your library for a card named ~, put it onto the battlefield tapped, then shuffle your library. */

	/* CARD_ID_WILL_OF_THE_ALL_HUNTER	21439
	Will of the All-Hunter	|1|W
	Instant
	Target creature gets +2/+2 until end of turn. If it's blocking, instead put two +1/+1 counters on it.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_WILT	21440 => 0x200949f card_break_asunder
	Wilt	|1|G
	Instant
	Destroy target artifact or enchantment.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_WINGFOLD_PTERON	21441
	Wingfold Pteron	|5|U
	Creature - Dinosaur 3/6
	~ enters the battlefield with your choice of a flying counter or a hexproof counter on it. (A creature with hexproof can't be the target of spells or abilities your opponents control.) */

	/* CARD_ID_WINGSPAN_MENTOR	21442
	Wingspan Mentor	|2|U
	Creature - Human Wizard 1/3
	When ~ enters the battlefield, put a flying counter on target non-Human creature you control.
	|2|U, |T: Put a +1/+1 counter on each creature you control with flying. */

int card_winota_joiner_of_forces(int player, int card, event_t event){
	/* CARD_ID_WINOTA_JOINER_OF_FORCES	21443
	Winota, Joiner of Forces	|2|R|W
	Legendary Creature - Human Warrior 4/4
	Whenever a non-Human creature you control attacks, look at the top six cards of your library. You may put a Human creature card from among them onto the battlefield tapped and attacking. It gains indestructible until end of turn. Put the rest of the cards on the bottom of your library in a random order. */
	check_legend_rule(player, card, event);

	if( event == EVENT_DECLARE_ATTACKERS ){
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_HUMAN;
		test.subtype_flag = DOESNT_MATCH;
		store_attackers(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, player, -1, &test);
	}

	dat_ability(player, card, event, DAT_RESOLVE_TRIGGER_MANDATORY | DAT_SEPARATE_TRIGGERS, 1);
	if ( event == EVENT_DAT_ABILITY )
	{
		test_definition_t test;
		default_test_definition(&test, TYPE_CREATURE);
		test.subtype = SUBTYPE_HUMAN;
		test.subtype_flag = MATCH;
		int guy = reveal_top_cards_of_library_and_choose(player, card, player, 6, 0, TUTOR_PLAY_ATTACKING, 0, TUTOR_BOTTOM_OF_DECK_RANDOM, 0, &test);
		if( guy >= 0 )
			pump_ability_until_eot_no_repeat(player, card, player, guy, 0, SP_KEYWORD_INDESTRUCTIBLE);
	}

	return 0;
}

	/* CARD_ID_YIDARO_WANDERING_MONSTER	21444
	Yidaro, Wandering Monster	|5|R|R
	Legendary Creature - Dinosaur Turtle 8/8
	Trample, haste
	Cycling |1|R
	When you cycle ~, shuffle it into your library from your graveyard. If you've cycled a card named ~ four or more times this game, put it onto the battlefield from your graveyard instead. (Do this before you draw.) */

static const char* permanent_you_control_and_own(int who_chooses, int player, int card, int targeting_player, int targeting_card){
	if( get_owner(player, card) != targeting_player )
		return "owner";

	return NULL;
}
int card_yorion_sky_nomad(int player, int card, event_t event){
	/* CARD_ID_YORION_SKY_NOMAD	21445
	Yorion, Sky Nomad	|3|WU|WU
	Legendary Creature - Bird Serpent 4/5
	Companion - Your starting deck contains at least twenty cards more than the minimum deck size. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	Flying
	When ~ enters the battlefield, exile any number of other nonland permanents you own and control. Return those cards to the battlefield at the beginning of the next end step. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int min_deck_size = singleplayer_mode == SPM_DRAFT ? 40 : other_game_mode == OGM_EDH ? 98 : 60;
		if( count_deck(player) < min_deck_size + 20 )
			return 0;

		return 1;
	}

	check_legend_rule(player, card, event);
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);

	if( event == EVENT_ETB_ABILITY ){
		target_definition_t td;
		default_target_definition(player, card, &td, TYPE_PERMANENT );
		td.allowed_controller = player;
		td.preferred_controller = player;
		td.special = TARGET_SPECIAL_EXTRA_FUNCTION | TARGET_SPECIAL_NOT_ME;
    td.extra = target_predicate_extra(permanent_you_control_and_own);
    td.illegal_abilities = 0;
		td.allow_cancel = 3;

		char flicker_array[2][151] = {{0}};

		int num;
		num = mark_up_to_n_targets_noload(&td, "Select a nonland permanent you own and control.", -1, flicker_array);

		if( num > 0 ){
			int c;
			for(c=0; c<active_cards_count[player]; c++){
				if( flicker_array[player][c] ){
					alternate_legacy_text(2, player, (remove_until_eot(player, card, player, c)));
				}
			}
		}
	}

	return hybrid(player, card, event);
}

	/* CARD_ID_ZAGOTH_CRYSTAL	21446 => 0x200a1dd card_blasted_landscape
	Zagoth Crystal	|3
	Artifact
	|T: Add |B, |G, or |U.
	Cycling |2 (|2, Discard this card: Draw a card.) */

	/* CARD_ID_ZAGOTH_MAMBA	21447
	Zagoth Mamba	|B
	Creature - Nightmare Snake 1/1
	Whenever this creature mutates, target creature an opponent controls gets -2/-2 until end of turn. */

	/* CARD_ID_ZAGOTH_TRIOME	21448
	Zagoth Triome	""
	Land - |H2Swamp |H2Forest |H2Island
	(|T: Add |B, |G, or |U.)
	~ enters the battlefield tapped.
	Cycling |3 (|3, Discard this card: Draw a card.) */

	/* CARD_ID_ZENITH_FLARE	21449
	Zenith Flare	|2|R|W
	Instant
	~ deals X damage to any target and you gain X life, where X is the number of cards with a cycling ability in your graveyard. */

	/* CARD_ID_ZILORTHA_STRENGTH_INCARNATE	21450
	Zilortha, Strength Incarnate	|3|R|G
	Legendary Creature - Dinosaur 7/3
	Trample
	Lethal damage dealt to creatures you control is determined by their power rather than their toughness. */

int card_zirda_the_dawnwaker(int player, int card, event_t event){
	/* CARD_ID_ZIRDA_THE_DAWNWAKER	21451
	Zirda, the Dawnwaker	|1|RW|RW
	Legendary Creature - Elemental Fox 3/3
	Companion - Each permanent card in your starting deck has an activated ability. (If this card is your chosen companion, you may put it into your hand from outside the game for |3 any time you could cast a sorcery.)
	Abilities you activate that aren't mana abilities cost |2 less to activate. This effect can't reduce the mana in that cost to less than one mana.
	|1, |T: Target creature can't block this turn. */
	if( event == EVENT_QUERY && attacking_card == QUERY_COMPANION ){
		int i, c, *deck = deck_ptr[player];
		for (i = 0; i < 500 && deck[i] != -1; i++){
			if( (cards_data[deck[i]].type & TYPE_PERMANENT) && !has_an_activated_ability(deck[i]) ){
				return 0;
			}
		}
		for (c = 0; c < active_cards_count[player]; ++c){
			int iid = get_original_internal_card_id(player, c);
			if( (cards_data[iid].type & TYPE_PERMANENT) && !has_an_activated_ability(iid) ){
				return 0;
			}
		}
		return 1;
	}

	check_legend_rule(player, card, event);

	if( event == EVENT_RESOLVE_SPELL ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		set_cost_mod_for_activated_abilities(player, -1, 2, &this_test);
	}

	if( event == EVENT_CAST_SPELL ){
		if( is_what(affected_card_controller, affected_card, TYPE_PERMANENT) ){
			set_cost_mod_for_activated_abilities(affected_card_controller, affected_card, 2, NULL);
		}
	}

	leaves_play(player, card, event, 0, 0);

	if( event == EVENT_LEAVES_PLAY_ABILITY ){
		test_definition_t this_test;
		default_test_definition(&this_test, TYPE_PERMANENT);
		remove_cost_mod_for_activated_abilities(player, -1, 2, &this_test);
	}

	if( !IS_GAA_EVENT(event) )
		return hybrid(player, card, event);

	target_definition_t td;
	default_target_definition(player, card, &td, TYPE_CREATURE);

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( valid_target(&td) ){
			card_instance_t* inst = get_card_instance(player, card);
			alternate_legacy_text(2, player, pump_ability_until_eot_no_repeat(player, card, inst->targets[0].player, inst->targets[0].card, 0, SP_KEYWORD_CANNOT_BLOCK));
		}
	}

	return generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED, MANACOST_X(1), 0, &td, "TARGET_CREATURE");
}

