	#include "manalink.h"

	/* CARD_ID_AGITATOR_ANT	21452
	Agitator Ant	|2|R
	Creature - Insect 2/2
	At the beginning of your end step, each player may put two +1/+1 counters on a creature they control. Goad each creature that had counters put on it this way. (Until your next turn, those creatures attack each combat if able and attack a player other than you if able.)
	*/ 

	/* CARD_ID_AKIM_THE_SOARING_WIND	21453
	Akim, the Soaring Wind	|2|U|R|W
	Legendary Creature - Bird Dinosaur 3/4
	Flying
	Whenever you create one or more tokens for the first time each turn, create a 1/1 |Swhite Bird creature token with flying.
	|3|U|R|W: Creature tokens you control gain double strike until end of turn.
	*/ 

	/* CARD_ID_AVENGING_HUNTBONDER	21454
	Avenging Huntbonder	|3|W|W
	Creature - Human Warrior 3/3
	Double strike
	Whenever ~ attacks, put a double strike counter on another target attacking creature.
	*/ 

int card_bonders_ornament(int player, int card, event_t event){
	/* CARD_ID_BONDERS_ORNAMENT	21455
	Bonder's Ornament	|3
	Artifact
	|T: Add one mana of any color.
	|4, |T: Each player who controls a permanent named ~ draws a card.
	*/
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE){
		return mana_producer(player, card, event);
	}

	enum
	{
		CHOICE_MANA = 1,
		CHOICE_DRAW,
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		get_card_instance(player, card)->info_slot = choice;
		if( ! paying_mana() && generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_UNTAPPED, MANACOST_X(5), 0, NULL, NULL) ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
								"Produce mana",	1, 1,
								"Draw a card", 1, 10);
		}
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}

			if( choice == CHOICE_MANA ){
				return mana_producer(player, card, event);
			}
			if( choice == CHOICE_DRAW ){
				add_state(player, card, STATE_TAPPED);
				if( ! charge_mana_for_activated_ability(player, card,  MANACOST_X(4)) ){
					remove_state(player, card, STATE_TAPPED);
				}
				tapped_for_mana_color = -1;
			}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		card_instance_t* inst = get_card_instance(player, card);
		if( inst->info_slot == CHOICE_DRAW ){
			APNAP(p,{ if( check_battlefield_for_id(p, get_id(inst->parent_controller, inst->parent_card)) ){draw_a_card(p);} });
		}
	}

	return 0;
}

	/* CARD_ID_BONEYARD_MYCODRAX	21456
	Boneyard Mycodrax	|2|B
	Creature - Fungus 100/100
	~'s power and toughness are each equal to the number of other creature cards in your graveyard.
	Scavenge |4|B (|4|B, Exile this card from your graveyard: Put a number of +1/+1 counters equal to this card's power on target creature. Scavenge only as a sorcery.)
	*/ 

	/* CARD_ID_BRALLIN_SKYSHARK_RIDER	21457
	Brallin, Skyshark Rider	|3|R
	Legendary Creature - Human Shaman 3/3
	Partner with Shabraz, the Skyshark (When this creature enters the battlefield, target player may put Shabraz into their hand from their library, then shuffle.)
	Whenever you discard a card, put a +1/+1 counter on ~ and it deals 1 damage to each opponent.
	|R: Target Shark gains trample until end of turn.
	*/ 

	/* CARD_ID_CALL_THE_COPPERCOATS	21458
	Call the Coppercoats	|2|W
	Instant
	Strive - This spell costs |1|W more to cast for each target beyond the first.
	Choose any number of target opponents. Create X 1/1 |Swhite Human Soldier creature tokens, where X is the number of creatures those opponents control.
	*/ 

	/* CARD_ID_CAPRICOPIAN	21459
	Capricopian	|X|G
	Creature - Goat Hydra 0/0
	~ enters the battlefield with X +1/+1 counters on it.
	|2: Put a +1/+1 counter on ~, then you may reselect which player ~ is attacking. Only the player ~ is attacking may activate this ability and only during the declare attackers step. (It can't attack its controller.)
	*/ 

	/* CARD_ID_CARTOGRAPHERS_HAWK	21460
	Cartographer's Hawk	|1|W
	Creature - Bird 2/1
	Flying
	When ~ deals combat damage to a player who controls more lands than you, return it to its owner's hand. If you do, you may search your library for |Ha Plains card, put it onto the battlefield tapped, then shuffle your library.
	*/ 

	/* CARD_ID_CAZUR_RUTHLESS_STALKER	21461
	Cazur, Ruthless Stalker	|3|G
	Legendary Creature - Human Warrior 3/3
	Partner with Ukkima, Stalking Shadow (When this creature enters the battlefield, target player may put Ukkima into their hand from their library, then shuffle.)
	Whenever a creature you control deals combat damage to a player, put a +1/+1 counter on that creature.
	*/ 

	/* CARD_ID_CRYPTIC_TRILOBITE	21462
	Cryptic Trilobite	|X|X
	Creature - Trilobite 0/0
	~ enters the battlefield with X +1/+1 counters on it.
	Remove a +1/+1 counter from ~: Add |C|C. Spend this mana only to activate abilities.
	|1, |T: Put a +1/+1 counter on ~.
	*/ 

	/* CARD_ID_CRYSTALLINE_RESONANCE	21463
	Crystalline Resonance	|2|U
	Enchantment
	Whenever you cycle a card, you may have ~ become a copy of another target permanent until your next turn, except it has this ability.
	*/ 

	/* CARD_ID_CURIOUS_HERD	21464
	Curious Herd	|3|G
	Instant
	Choose target opponent. You create X 3/3 |Sgreen Beast creature tokens, where X is the number of artifacts that player controls.
	*/ 

	/* CARD_ID_DARING_FIENDBONDER	21465
	Daring Fiendbonder	|3|B
	Creature - Human Warlock 5/1
	Haste
	~ attacks each combat if able.
	|1|B, Exile ~ from your graveyard: Put an indestructible counter on target creature. Activate this ability only any time you could cast a sorcery.
	*/ 

	/* CARD_ID_DEADLY_ROLLICK	21466
	Deadly Rollick	|3|B
	Instant
	If you control a commander, you may cast this spell without paying its mana cost.
	Exile target creature.
	*/ 

	/* CARD_ID_DECOY_GAMBIT	21467
	Decoy Gambit	|2|U
	Instant
	For each opponent, choose up to one target creature that player controls, then return that creature to its owner's hand unless its controller has you draw a card.
	*/ 

	/* CARD_ID_DEFLECTING_SWAT	21468
	Deflecting Swat	|2|R
	Instant
	If you control a commander, you may cast this spell without paying its mana cost.
	You may choose new targets for target spell or ability.
	*/ 

	/* CARD_ID_DINOSAUR_CAT	21469
	Dinosaur Cat	""(token)
	Creature - Dinosaur Cat 2/2
	*/ 

	/* CARD_ID_DISMANTLING_WAVE	21470
	Dismantling Wave	|2|W
	Sorcery
	For each opponent, destroy up to one target artifact or enchantment that player controls.
	Cycling |6|W|W (|6|W|W, Discard this card: Draw a card.)
	When you cycle ~, destroy all artifacts and enchantments.
	*/ 

	/* CARD_ID_DREDGE_THE_MIRE	21471
	Dredge the Mire	|3|B
	Sorcery
	Each opponent chooses a creature card in their graveyard. Put those cards onto the battlefield under your control.
	*/ 

	/* CARD_ID_EON_FROLICKER	21472
	Eon Frolicker	|2|U|U
	Creature - Elemental Otter 5/5
	Flying
	When ~ enters the battlefield, if you cast it, target opponent takes an extra turn after this one. Until your next turn, you and planeswalkers you control gain protection from that player. (You and planeswalkers you control can't be targeted, dealt damage, or enchanted by anything controlled by that player.)
	*/ 

	/* CARD_ID_ETHEREAL_FORAGER	21473
	Ethereal Forager	|4|U|U
	Creature - Elemental Whale 3/3
	Delve (Each card you exile from your graveyard while casting this spell pays for |1.)
	Flying
	Whenever ~ attacks, you may return an instant or sorcery card exiled with ~ to its owner's hand.
	*/ 

int card_fierce_guardianship(int player, int card, event_t event){
	/* CARD_ID_FIERCE_GUARDIANSHIP	21474
	Fierce Guardianship	|2|U
	Instant
	If you control a commander, you may cast this spell without paying its mana cost.
	Counter target noncreature spell.
	*/ 
	card_instance_t *instance = get_card_instance( player, card );

	if( event == EVENT_MODIFY_COST ){
		if( player_bits[player] & PB_COMMANDER_IN_PLAY	 ){
			null_casting_cost(player, card);
			instance->info_slot = 1;
		}
		else{
			instance->info_slot = 0;
		}
	}

	if(!IS_GS_EVENT(player, card, event))
		return 0;

	if( event == EVENT_CAST_SPELL && affect_me(player, card) ){
		instance->number_of_targets = 0;
		if( ! nemesis_freespell(player, card, event) ){
			spell_fizzled = 1;
			return 0;
		}
	}
	return card_negate(player, card, event);
}

	/* CARD_ID_FIREFLUX_SQUAD	21475
	Fireflux Squad	|3|R
	Creature - Human Soldier 4/3
	Haste
	Whenever ~ attacks, you may exile another target attacking creature you control. If you do, reveal cards from the top of your library until you reveal a creature card. Put that card onto the battlefield tapped and attacking and the rest on the bottom of your library in a random order.
	*/ 

	/* CARD_ID_FLAWLESS_MANEUVER	21476
	Flawless Maneuver	|2|W
	Instant
	If you control a commander, you may cast this spell without paying its mana cost.
	Creatures you control gain indestructible until end of turn.
	*/ 

	/* CARD_ID_FRONTIER_WARMONGER	21477
	Frontier Warmonger	|3|R
	Creature - Human Warrior 4/4
	Whenever one or more creatures attack one of your opponents or a planeswalker they control, those creatures gain menace until end of turn.
	*/ 

	/* CARD_ID_GAVI_NEST_WARDEN	21478
	Gavi, Nest Warden	|2|U|R|W
	Legendary Creature - Human Shaman 2/5
	You may pay |0 rather than pay the cycling cost of the first card you cycle each turn.
	Whenever you draw your second card each turn, create a 2/2 |Sred and |Swhite Dinosaur Cat creature token.
	*/ 

	/* CARD_ID_GLADEMUSE	21479
	Glademuse	|2|G
	Creature - Beast 2/4
	Whenever a player casts a spell, if it's not their turn, that player draws a card.
	*/ 

	/* CARD_ID_HALDAN_AVID_ARCANIST	21480
	Haldan, Avid Arcanist	|2|U
	Legendary Creature - Human Wizard 1/4
	Partner with Pako, Arcane Retriever (When this creature enters the battlefield, target player may put Pako into their hand from their library, then shuffle.)
	You may play noncreature cards from exile with fetch counters on them if you exiled them, and you may spend mana as though it were mana of any color to cast those spells.
	*/ 

	/* CARD_ID_HERALD_OF_THE_FORGOTTEN	21481
	Herald of the Forgotten	|6|W|W
	Creature - Cat Beast 6/6
	Flying
	When ~ enters the battlefield, if you cast it, return any number of target permanent cards with cycling abilities from your graveyard to the battlefield.
	*/ 

int card_jirina_kudro(int player, int card, event_t event){
	/* CARD_ID_JIRINA_KUDRO	21482
	Jirina Kudro	|1|R|W|B
	Legendary Creature - Human Soldier 3/3
	When ~ enters the battlefield, create a 1/1 |Swhite Human Soldier creature token for each time you've cast a commander from the command zone this game.
	Other Humans you control get +2/+0.
	*/ 
	etb_ability(player, card, event, RESOLVE_TRIGGER_MANDATORY);
	boost_creature_type(player, card, event, SUBTYPE_HUMAN, 2, 0, 0, BCT_CONTROLLER_ONLY);

	if( event == EVENT_ETB_ABILITY ){
		int count = 0, times_cast = 0;
		while( count < active_cards_count[player] ){
			if( in_play(player, count) && get_id(player, count) == CARD_ID_ELDER_DRAGON_HIGHLANDER ){
				times_cast = count_counters(player, count, COUNTER_VORTEX)/2;
				break;
			}
			count++;
		}
		if( times_cast ){
			token_generation_t token;
			default_token_definition(player, card, CARD_ID_HUMAN, &token);
			token.qty = times_cast;
			generate_token(&token);
		}
	}
	return 0;
}

	/* CARD_ID_KALAMAX_THE_STORMSIRE	21483
	Kalamax, the Stormsire	|1|G|U|R
	Legendary Creature - Elemental Dinosaur 4/4
	Whenever you cast your first instant spell each turn, if ~ is tapped, copy that spell. You may choose new targets for the copy.
	Whenever you copy an instant spell, put a +1/+1 counter on ~.
	*/ 

	/* CARD_ID_KATHRIL_ASPECT_WARPER	21484
	Kathril, Aspect Warper	|2|W|B|G
	Legendary Creature - Nightmare Insect 3/3
	When ~ enters the battlefield, put a flying counter on any creature you control if a creature card in your graveyard has flying. Repeat this process for first strike, double strike, deathtouch, hexproof, indestructible, lifelink, menace, reach, trample, and vigilance. Then put a +1/+1 counter on ~ for each counter put on a creature this way.
	*/ 

	/* CARD_ID_KELSIEN_THE_PLAGUE	21485
	Kelsien, the Plague	|R|W|B
	Legendary Creature - Human Assassin 2/2
	Vigilance, haste
	~ gets +1/+1 for each experience counter you have.
	|T: ~ deals 1 damage to target creature you don't control. When that creature dies this turn, you get an experience counter.
	*/ 

	/* CARD_ID_LAVABRINK_FLOODGATES	21486
	Lavabrink Floodgates	|3|R
	Artifact
	|T: Add |R|R.
	At the beginning of each player's upkeep, that player may put a doom counter on ~ or remove a doom counter from it. Then if it has three or more doom counters on it, sacrifice ~. When you do, it deals 6 damage to each creature.
	*/ 

	/* CARD_ID_MANASCAPE_REFRACTOR	21487
	Manascape Refractor	|3
	Artifact
	~ enters the battlefield tapped.
	~ has all activated abilities of all lands on the battlefield.
	You may spend mana as though it were mana of any color to pay the activation costs of ~'s abilities.
	*/ 

	/* CARD_ID_MARTIAL_IMPETUS	21488
	Martial Impetus	|2|W
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +1/+1 and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	Whenever enchanted creature attacks, each other creature that's attacking one of your opponents gets +1/+1 until end of turn.
	*/ 

	/* CARD_ID_MINDLEECHER	21489
	Mindleecher	|4|B|B
	Creature - Nightmare 5/5
	Mutate |4|B (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying
	Whenever this creature mutates, exile the top card of each opponent's library face down. You may look at and play those cards for as long as they remain exiled.
	*/ 

	/* CARD_ID_MOLTEN_ECHOES	21490
	Molten Echoes	|2|R|R
	Enchantment
	As ~ enters the battlefield, choose a creature type.
	Whenever a nontoken creature of the chosen type enters the battlefield under your control, create a token that's a copy of that creature. That token gains haste. Exile it at the beginning of the next end step.
	*/ 

	/* CARD_ID_NASCENT_METAMORPH	21491
	Nascent Metamorph	|1|U
	Creature - Shapeshifter 1/1
	Whenever ~ attacks or blocks, target opponent reveals cards from the top of their library until they reveal a creature card. ~ becomes a copy of that card until end of turn. Then that player puts all cards revealed this way on the bottom of their library in a random order.
	*/ 

int card_nesting_grounds(int player, int card, event_t event){
	/* CARD_ID_NESTING_GROUNDS	21492
	Nesting Grounds	""
	Land
	|T: Add |C.
	|1, |T: Move a counter from target permanent you control onto another target permanent. Activate this ability only any time you could cast a sorcery.
	*/ 
	if( ! IS_GAA_EVENT(event) || event == EVENT_CAN_ACTIVATE ){
		return mana_producer(player, card, event);
	}

	card_instance_t* instance = get_card_instance(player, card);

	target_definition_t td_from;
	target_definition_t td_to;
	default_target_definition(player, card, &td_from, TYPE_PERMANENT);
	td_to = td_from;
	td_from.allowed_controller = player;
	td_from.special = TARGET_SPECIAL_REQUIRES_COUNTER;

	enum{
		CHOICE_MANA = 1,
		CHOICE_COUNTER,
	};

	if( event == EVENT_ACTIVATE ){
		int choice = CHOICE_MANA;
		if( ! paying_mana() ){
			if( generic_activated_ability(player, card, EVENT_CAN_ACTIVATE, GAA_CAN_TARGET | GAA_UNTAPPED,
																MANACOST_X(2), 0, &td_from, NULL) && target_available(player, card, &td_to) >= 2 )
			{
				choice = CHOICE_COUNTER;
			}
		}
		instance->info_slot = choice;
		if( ! IS_AI(player) && choice != CHOICE_MANA ){
			choice = DIALOG(player, card, event, DLG_RANDOM,
							"Get mana", 1, 1,
							"Move a counter", 1, 1);
			if( ! choice ){
				spell_fizzled = 1;
				return 0;
			}
		}
		if( choice == CHOICE_MANA){
			return mana_producer(player, card, event);
		}

		if( choice == CHOICE_COUNTER ){
			add_state(player, card, STATE_TAPPED);
			instance->number_of_targets = 0;
			if( generic_activated_ability(player, card, event, GAA_CAN_TARGET | GAA_UNTAPPED | GAA_LITERAL_PROMPT,
																MANACOST_X(1), 0, &td_from, "Select target permanent with a counter.") ){
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 1);
				if( can_target(&td_to) ){
					pick_next_target_noload(&td_to, "Select target perment to move a counter to.");
					if( spell_fizzled != 1 ){
						int counter_type;
						if( (counter_type = choose_existing_counter_type(player, player, card, instance->targets[0].player, instance->targets[0].card,
									CECT_MOVE, instance->targets[1].player, instance->targets[1].card)) != COUNTER_invalid ){
							instance->info_slot = choice;
							instance->targets[2].card = counter_type;
						}
						else{
							spell_fizzled = 1;
						}
					}
				}
				else{
					spell_fizzled = 1;
				}
				state_untargettable(instance->targets[0].player, instance->targets[0].card, 0);
			}
			if( spell_fizzled == 1 ){
				remove_state(player, card, STATE_TAPPED);
				instance->number_of_targets = 0;
			}
		}
	}

	if( event == EVENT_RESOLVE_ACTIVATION ){
		if( instance->info_slot == CHOICE_COUNTER ){
			if( valid_target(&td_from) && validate_target(player, card, &td_to, 1) ){
				move_counters(player, card, instance->targets[1].player, instance->targets[1].card, instance->targets[0].player, instance->targets[0].card, instance->targets[2].card, 1);
			}
		}
	}

	return 0;
}

	/* CARD_ID_NETHERBORN_ALTAR	21493
	Netherborn Altar	|1|B
	Artifact
	|T, Put a soul counter on ~: Put your commander into your hand from the command zone. Then you lose 3 life for each soul counter on ~.
	*/ 

	/* CARD_ID_NIKARA_LAIR_SCAVENGER	21494
	Nikara, Lair Scavenger	|2|B
	Legendary Creature - Human Cleric 2/2
	Partner with Yannik, Scavenging Sentinel (When this creature enters the battlefield, target player may put Yannik into their hand from their library, then shuffle.)
	Menace
	Whenever another creature you control leaves the battlefield, if it had one or more counters on it, you draw a card and you lose 1 life.
	*/ 

	/* CARD_ID_OBSCURING_HAZE	21495
	Obscuring Haze	|2|G
	Instant
	If you control a commander, you may cast this spell without paying its mana cost.
	Prevent all damage that would be dealt this turn by creatures your opponents control.
	*/ 

	/* CARD_ID_OTRIMI_THE_EVER_PLAYFUL	21496
	Otrimi, the Ever-Playful	|3|B|G|U
	Legendary Creature - Nightmare Beast 6/6
	Mutate |1|B|G|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Trample
	Whenever this creature deals combat damage to a player, return target creature card with mutate from your graveyard to your hand.
	*/ 

	/* CARD_ID_PAKO_ARCANE_RETRIEVER	21497
	Pako, Arcane Retriever	|3|R|G
	Legendary Creature - Elemental Dog 3/3
	Partner with Haldan, Avid Arcanist
	Haste
	Whenever ~ attacks, exile the top card of each player's library and put a fetch counter on each of them. Put a +1/+1 counter on ~ for each noncreature card exiled this way.
	*/ 

	/* CARD_ID_PARASITIC_IMPETUS	21498
	Parasitic Impetus	|2|B
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2 and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	Whenever enchanted creature attacks, its controller loses 2 life and you gain 2 life.
	*/ 

	/* CARD_ID_PREDATORY_IMPETUS	21499
	Predatory Impetus	|4|G
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +3/+3, must be blocked if able, and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	*/ 

	/* CARD_ID_PSYCHIC_IMPETUS	21500
	Psychic Impetus	|2|U
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2 and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	Whenever enchanted creature attacks, you scry 2.
	*/ 

	/* CARD_ID_RAVENOUS_GIGANTOTHERIUM	21501
	Ravenous Gigantotherium	|5|G|G
	Creature - Beast 3/3
	Devour 3 (As this enters the battlefield, you may sacrifice any number of creatures. This creature enters the battlefield with three times that many +1/+1 counters on it.)
	When ~ enters the battlefield, it deals X damage divided as you choose among up to X target creatures, where X is its power. Each of those creatures deals damage equal to its power to ~.
	*/ 

	/* CARD_ID_SANCTUARY_BLADE	21502
	Sanctuary Blade	|2
	Artifact - Equipment
	As ~ becomes attached to a creature, choose a color.
	Equipped creature gets +2/+0 and has protection from the last chosen color.
	Equip |3
	*/ 

	/* CARD_ID_SAWTUSK_DEMOLISHER	21503
	Sawtusk Demolisher	|4|G|G
	Creature - Beast 6/6
	Mutate |3|G (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Trample
	Whenever this creature mutates, destroy target noncreature permanent. Its controller creates a 3/3 |Sgreen Beast creature token.
	*/ 

	/* CARD_ID_SELECTIVE_ADAPTATION	21504
	Selective Adaptation	|4|G|G
	Sorcery
	Reveal the top seven cards of your library. Choose from among them a card with flying, a card with first strike, and so on for double strike, deathtouch, haste, hexproof, indestructible, lifelink, menace, reach, trample, and vigilance. Put one of the chosen cards onto the battlefield, the other chosen cards into your hand, and the rest into your graveyard.
	*/ 

	/* CARD_ID_SHABRAZ_THE_SKYSHARK	21505
	Shabraz, the Skyshark	|3|W|U
	Legendary Creature - Shark Bird 3/3
	Partner with Brallin, Skyshark Rider
	Flying
	Whenever you draw a card, put a +1/+1 counter on ~ and you gain 1 life.
	|WU: Target Human gains flying until end of turn.
	*/ 

	/* CARD_ID_SHINY_IMPETUS	21506
	Shiny Impetus	|2|R
	Enchantment - Aura
	Enchant creature
	Enchanted creature gets +2/+2 and is goaded. (It attacks each combat if able and attacks a player other than you if able.)
	Whenever enchanted creature attacks, you create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
	*/ 

	/* CARD_ID_SILVAR_DEVOURER_OF_THE_FREE	21507
	Silvar, Devourer of the Free	|3|B|R
	Legendary Creature - Cat Nightmare 4/2
	Partner with Trynn, Champion of Freedom (When this creature enters the battlefield, target player may put Trynn into their hand from their library, then shuffle.)
	Menace
	Sacrifice a Human: Put a +1/+1 counter on ~. It gains indestructible until end of turn.
	*/ 

	/* CARD_ID_SLIPPERY_BOGBONDER	21508
	Slippery Bogbonder	|3|G
	Creature - Human Druid 3/3
	Flash
	Hexproof
	When ~ enters the battlefield, put a hexproof counter on target creature. Then move any number of counters from among creatures you control onto that creature.
	*/ 

	/* CARD_ID_SOUVENIR_SNATCHER	21509
	Souvenir Snatcher	|4|U
	Creature - Bird 4/4
	Mutate |5|U (If you cast this spell for its mutate cost, put it over or under target non-Human creature you own. They mutate into the creature on top plus all abilities from under it.)
	Flying
	Whenever this creature mutates, gain control of target noncreature artifact.
	*/ 

	/* CARD_ID_SPECIES_SPECIALIST	21510
	Species Specialist	|2|B|B
	Creature - Human Warrior 2/3
	As ~ enters the battlefield, choose a creature type.
	Whenever a creature of the chosen type dies, you may draw a card.
	*/ 

	/* CARD_ID_SPELLPYRE_PHOENIX	21511
	Spellpyre Phoenix	|3|R|R
	Creature - Phoenix 4/2
	Flying
	When ~ enters the battlefield, you may return target instant or sorcery card with a cycling ability from your graveyard to your hand.
	At the beginning of each end step, if you cycled two or more cards this turn, return ~ from your graveyard to your hand.
	*/ 

	/* CARD_ID_SURLY_BADGERSAUR	21512
	Surly Badgersaur	|3|R
	Creature - Badger Dinosaur 3/3
	Whenever you discard a creature card, put a +1/+1 counter on ~.
	Whenever you discard a land card, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
	Whenever you discard a noncreature, nonland card, ~ fights up to one target creature you don't control.
	*/ 

	/* CARD_ID_TAYAM_LUMINOUS_ENIGMA	21513
	Tayam, Luminous Enigma	|1|W|B|G
	Legendary Creature - Nightmare Beast 3/3
	Each other creature you control enters the battlefield with an additional vigilance counter on it.
	|3, Remove three counters from among creatures you control: Mill three cards, then return a permanent card with converted mana cost 3 or less from your graveyard to the battlefield.
	*/ 

	/* CARD_ID_TIDAL_BARRACUDA	21514
	Tidal Barracuda	|3|U
	Creature - Fish 3/4
	Any player may cast spells as though they had flash.
	Your opponents can't cast spells during your turn.
	*/ 

	/* CARD_ID_TITAN_HUNTER	21515
	Titan Hunter	|4|B
	Creature - Human Warrior 4/5
	At the beginning of each player's end step, if no creatures died this turn, ~ deals 4 damage to that player.
	|1|B, Sacrifice a creature: You gain 4 life.
	*/ 

	/* CARD_ID_TRYNN_CHAMPION_OF_FREEDOM	21516
	Trynn, Champion of Freedom	|3|W
	Legendary Creature - Human Soldier 3/3
	Partner with Silvar, Devourer of the Free (When this creature enters the battlefield, target player may put Silvar into their hand from their library, then shuffle.)
	At the beginning of your end step, if you attacked this turn, create a 1/1 |Swhite Human Soldier creature token.
	*/ 

	/* CARD_ID_TWINNING_STAFF	21517
	Twinning Staff	|3
	Artifact
	If you would copy a spell one or more times, instead copy it that many times plus an additional time. You may choose new targets for the additional copy.
	|7, |T: Copy target instant or sorcery spell you control. You may choose new targets for the copy.
	*/ 

	/* CARD_ID_UKKIMA_STALKING_SHADOW	21518
	Ukkima, Stalking Shadow	|1|U|B
	Legendary Creature - Whale Wolf 2/2
	Partner with Cazur, Ruthless Stalker (When this creature enters the battlefield, target player may put Cazur into their hand from their library, then shuffle.)
	~ can't be blocked.
	When ~ leaves the battlefield, it deals X damage to target player and you gain X life, where X is its power.
	*/ 

	/* CARD_ID_VERGE_RANGERS	21519
	Verge Rangers	|2|W
	Creature - Human Scout 3/3
	First strike
	You may look at the top card of your library any time.
	As long as an opponent controls more lands than you, you may play lands from the top of your library. (You can play a land this way only if you have an available land play remaining.)
	*/ 

	/* CARD_ID_VITALITY_HUNTER	21520
	Vitality Hunter	|3|W
	Creature - Nightmare 3/4
	Lifelink
	|X|W|W: Monstrosity X. (If this creature isn't monstrous, put X +1/+1 counters on it and it becomes monstrous.)
	When ~ becomes monstrous, put a lifelink counter on each of up to X target creatures.
	*/ 

	/* CARD_ID_XYRIS_THE_WRITHING_STORM	21521
	Xyris, the Writhing Storm	|2|G|U|R
	Legendary Creature - Snake Leviathan 3/5
	Flying
	Whenever an opponent draws a card except the first one they draw in each of their draw steps, create a 1/1 |Sgreen Snake creature token.
	Whenever ~ deals combat damage to a player, you and that player each draw that many cards.
	*/ 

	/* CARD_ID_YANNIK_SCAVENGING_SENTINEL	21522
	Yannik, Scavenging Sentinel	|2|G|W
	Legendary Creature - Hyena Beast 3/3
	Partner with Nikara, Lair Scavenger
	Vigilance
	When ~ enters the battlefield, exile another creature you control until ~ leaves the battlefield. When you do, distribute X +1/+1 counters among any number of target creatures, where X is the exiled creature's power.
	*/ 

	/* CARD_ID_ZAXARA_THE_EXEMPLARY	21523
	Zaxara, the Exemplary	|1|B|G|U
	Legendary Creature - Nightmare Hydra 2/3
	Deathtouch
	|T: Add two mana of any one color.
	Whenever you cast a spell with |X in its mana cost, create a 0/0 |Sgreen Hydra creature token, then put X +1/+1 counters on it.
	*/ 
