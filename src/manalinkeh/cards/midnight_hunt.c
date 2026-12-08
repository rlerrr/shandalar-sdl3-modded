#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * (Well, unless they're a dfc and the other side isn't also marked.  And don't enable the backs, of course.)
 * Please change the comment if they're enabled. */

/* CARD_ID_ABANDON_THE_POST	23546 == 0x20049bd card_nightbirds_clutches
Abandon the Post	|1|R
Sorcery
Up to two target creatures can't block this turn.
Flashback |3|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_ADELINE_RESPLENDENT_CATHAR	23547
Adeline, Resplendent Cathar	|1|W|W
Legendary Creature - Human Knight 100/4
Vigilance
~'s power is equal to the number of creatures you control.
Whenever you attack, for each opponent, create a 1/1 |Swhite Human creature token that's tapped and attacking that player or a planeswalker they control. */

/* CARD_ID_AMBITIOUS_FARMHAND	23548
Ambitious Farmhand	|1|W	(front)
Creature - Human Peasant 1/1
When ~ enters the battlefield, you may search your library for a basic |H2Plains card, reveal it, put it into your hand, then shuffle.
Coven - |1|W|W: Transform ~. Activate only if you control three or more creatures with different powers. */

/* CARD_ID_SEASONED_CATHAR	23549 == 0x200415c card_child_of_night
Seasoned Cathar	""	(back)
Creature - Human Knight 3/3
Lifelink */

/* CARD_ID_ANGELFIRE_IGNITION	23550
Angelfire Ignition	|1|R|W
Sorcery
Put two +1/+1 counters on target creature. It gains vigilance, trample, lifelink, indestructible, and haste until end of turn.
Flashback |2|R|W (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_ARCANE_INFUSION	23551
Arcane Infusion	|U|R
Instant
Look at the top four cards of your library. You may reveal an instant or sorcery card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
Flashback |3|U|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_ARDENT_ELEMENTALIST	23552 == 0x2006614 card_archaeomancer
Ardent Elementalist	|3|R
Creature - Human Shaman 2/1
When ~ enters the battlefield, return target instant or sorcery card from your graveyard to your hand. */

/* CARD_ID_ARLINN_THE_PACKS_HOPE	23553
Arlinn, the Pack's Hope	|2|R|G	(front)
Legendary Planeswalker - Arlinn (4)
Daybound (If a player casts no spells during their own turn, it becomes night next turn.)
+1: Until your next turn, you may cast creature spells as though they had flash, and each creature you control enters the battlefield with an additional +1/+1 counter on it.
-3: Create two 2/2 |Sgreen Wolf creature tokens. */

/* CARD_ID_ARLINN_THE_MOONS_FURY	23554
Arlinn, the Moon's Fury	""	(back)
Legendary Planeswalker - Arlinn (4)
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.)
+2: Add |R|G.
0: Until end of turn, ~ becomes a 5/5 Werewolf creature with trample, indestructible, and haste. */

/* CARD_ID_ARROGANT_OUTLAW	23555
Arrogant Outlaw	|2|B
Creature - Vampire Noble 3/2
When ~ enters the battlefield, if an opponent lost life this turn, each opponent loses 2 life and you gain 2 life. */

/* CARD_ID_AUGUR_OF_AUTUMN	23556
Augur of Autumn	|1|G|G
Creature - Human Druid 2/3
You may look at the top card of your library any time.
You may play lands from the top of your library.
Coven - As long as you control three or more creatures with different powers, you may cast creature spells from the top of your library. */

/* CARD_ID_BAITHOOK_ANGLER	23557
Baithook Angler	|1|U	(front)
Creature - Human Peasant 2/1
Disturb |1|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_HOOK_HAUNT_DRIFTER	23558
Hook-Haunt Drifter	""	(back)
Creature - Spirit 1/2
Flying
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_BANEBLADE_SCOUNDREL	23559
Baneblade Scoundrel	|3|B	(front)
Creature - Human Rogue Werewolf 4/3
Whenever ~ becomes blocked, each creature blocking it gets -1/-1 until end of turn.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_BANECLAW_MARAUDER	23560
Baneclaw Marauder	""	(back)
Creature - Werewolf 5/4
Whenever ~ becomes blocked, each creature blocking it gets -1/-1 until end of turn.
Whenever a creature blocking ~ dies, that creature's controller loses 1 life.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_BAT_WHISPERER	23561
Bat Whisperer	|3|B
Creature - Vampire 4/2
When ~ enters the battlefield, if an opponent lost life this turn, create a 1/1 |Sblack Bat creature token with flying. */

/* CARD_ID_BELOVED_BEGGAR	23562
Beloved Beggar	|1|W	(front)
Creature - Human Peasant 0/4
Disturb |4|W|W (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_GENEROUS_SOUL	23563
Generous Soul	""	(back)
Creature - Spirit 4/4
Flying, vigilance
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_BEREAVED_SURVIVOR	23564
Bereaved Survivor	|2|W	(front)
Creature - Human Peasant 2/1
When another creature you control dies, transform ~. */

/* CARD_ID_DAUNTLESS_AVENGER	23565
Dauntless Avenger	""	(back)
Creature - Human Soldier 3/2
Whenever ~ attacks, return target creature card with mana value 2 or less from your graveyard to the battlefield tapped and attacking. */

/* CARD_ID_BIRD_ADMIRER	23566
Bird Admirer	|2|G	(front)
Creature - Human Archer Werewolf 1/4
Reach
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_WING_SHREDDER	23567
Wing Shredder	""	(back)
Creature - Werewolf 3/5
Reach
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_BLADESTITCHED_SKAAB	23568
Bladestitched Skaab	|U|B
Creature - Zombie Soldier 2/3
Other Zombies you control get +1/+0. */

/* CARD_ID_BLESSED_DEFIANCE	23569
Blessed Defiance	|W
Instant
Target creature you control gets +2/+0 and gains lifelink until end of turn. When that creature dies this turn, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_BLOOD_PACT	23570 == 0x2002505 card_sign_in_blood
Blood Pact	|2|B
Instant
Target player draws two cards and loses 2 life. */

/* CARD_ID_BLOODLINE_CULLING	23571
Bloodline Culling	|1|B|B
Instant
Choose one -
* Target creature gets -5/-5 until end of turn.
* Creature tokens get -2/-2 until end of turn. */

/* CARD_ID_BLOODTHIRSTY_ADVERSARY	23572
Bloodthirsty Adversary	|1|R
Creature - Vampire 2/2
Haste
When ~ enters the battlefield, you may pay |2|R any number of times. When you pay this cost one or more times, put that many +1/+1 counters on ~, then exile up to that many target instant and/or sorcery cards with mana value 3 or less from your graveyard and copy them. You may cast any number of the copies without paying their mana costs. */

/* CARD_ID_BLOODTITHE_COLLECTOR	23573
Bloodtithe Collector	|4|B
Creature - Vampire Noble 3/4
Flying
When ~ enters the battlefield, if an opponent lost life this turn, each opponent discards a card. */

/* CARD_ID_BORROWED_TIME	23574 == 0x200bc86 card_banishing_light
Borrowed Time	|2|W
Enchantment
When ~ enters the battlefield, exile target nonland permanent an opponent controls until ~ leaves the battlefield. */

/* CARD_ID_BOUNDING_WOLF	23575 == 0x200cb63 card_ashcoat_bear
Bounding Wolf	|2|G
Creature - Wolf 3/2
Flash
Reach */

/* CARD_ID_BRAMBLE_ARMOR	23576
Bramble Armor	|1|G
Artifact - Equipment
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +2/+1.
Equip |4 (|4: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_BRIARBRIDGE_TRACKER	23577
Briarbridge Tracker	|2|G
Creature - Human Scout 2/3
Vigilance
When ~ enters the battlefield, investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
As long as you control a token, ~ gets +2/+0. */

/* CARD_ID_BRIMSTONE_VANDAL	23578
Brimstone Vandal	|2|R
Creature - Devil 2/3
Menace (This creature can't be blocked except by two or more creatures.)
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, ~ deals 1 damage to each opponent. */

/* CARD_ID_BROOD_WEAVER	23579
Brood Weaver	|3|G
Creature - Spider 2/4
Reach
When ~ dies, create a 1/2 |Sgreen Spider creature token with reach. */

/* CARD_ID_BRUTAL_CATHAR	23580
Brutal Cathar	|2|W	(front)
Creature - Human Soldier Werewolf 2/2
When this creature enters the battlefield or transforms into ~, exile target creature an opponent controls until this creature leaves the battlefield.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_MOONRAGE_BRUTE	23581
Moonrage Brute	""	(back)
Creature - Werewolf 3/3
First strike
Ward-Pay 3 life.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_BURLY_BREAKER	23582
Burly Breaker	|3|G|G	(front)
Creature - Human Werewolf 6/5
Ward |1 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.)
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_DIRE_STRAIN_DEMOLISHER	23583
Dire-Strain Demolisher	""	(back)
Creature - Werewolf 8/7
Ward |3 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |3.)
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_BURN_DOWN_THE_HOUSE	23584
Burn Down the House	|3|R|R
Sorcery
Choose one -
* ~ deals 5 damage to each creature and each planeswalker.
* Create three 1/1 |Sred Devil creature tokens with "When this creature dies, it deals 1 damage to any target." They gain haste until end of turn. */

/* CARD_ID_BURN_THE_ACCURSED	23585
Burn the Accursed	|4|R
Instant
~ deals 5 damage to target creature and 2 damage to that creature's controller. If that creature would die this turn, exile it instead. */

/* CARD_ID_CANT_STAY_AWAY	23586
Can't Stay Away	|W|B
Sorcery
Return target creature card with mana value 3 or less from your graveyard to the battlefield. It gains "If this creature would die, exile it instead."
Flashback |3|W|B (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_CANDLEGROVE_WITCH	23587
Candlegrove Witch	|1|W
Creature - Human Warlock 2/2
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, ~ gains flying until end of turn. */

/* CARD_ID_CANDLELIT_CAVALRY	23588
Candlelit Cavalry	|4|G
Creature - Human Knight 5/5
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, ~ gains trample until end of turn. */

/* CARD_ID_CANDLETRAP	23589
Candletrap	|W
Enchantment - Aura
Enchant creature
Enchanted creature has defender.
Prevent all combat damage that would be dealt by enchanted creature.
Coven - |2|W, Sacrifice ~: Exile enchanted creature. Activate only if you control three or more creatures with different powers. */

/* CARD_ID_CATHAR_COMMANDO	23590 == 0x20102f9 card_thrashing_brontodon
Cathar Commando	|1|W
Creature - Human Soldier 3/1
Flash
|1, Sacrifice ~: Destroy target artifact or enchantment. */

/* CARD_ID_CATHARS_CALL	23591
Cathar's Call	|2|W
Enchantment - Aura
Enchant creature
Enchanted creature has vigilance and "At the beginning of your end step, create a 1/1 |Swhite Human creature token." */

/* CARD_ID_CATHARTIC_PYRE	23592
Cathartic Pyre	|1|R
Instant
Choose one -
* ~ deals 3 damage to target creature or planeswalker.
* Discard up to two cards, then draw that many cards. */

/* CARD_ID_CELESTUS_SANCTIFIER	23593
Celestus Sanctifier	|2|W
Creature - Human Cleric 3/2
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, look at the top two cards of your library. Put one of them into your graveyard. */

/* CARD_ID_CHAMPION_OF_THE_PERISHED	23594
Champion of the Perished	|B
Creature - Zombie 1/1
Whenever another Zombie enters the battlefield under your control, put a +1/+1 counter on ~. */

/* CARD_ID_CHAPLAIN_OF_ALMS	23595
Chaplain of Alms	|W	(front)
Creature - Human Cleric 1/1
First strike
Ward |1 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.)
Disturb |3|W (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_CHAPEL_SHIELDGEIST	23596
Chapel Shieldgeist	""	(back)
Creature - Spirit Cleric 2/1
Flying, first strike
Each creature you control has ward |1. (Whenever it becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.)
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_CLARION_CATHARS	23597 == 0x2005c5a card_voice_of_the_provinces
Clarion Cathars	|3|W
Creature - Human Knight 3/3
When ~ enters the battlefield, create a 1/1 |Swhite Human creature token. */

/* CARD_ID_COMPONENT_COLLECTOR	23598
Component Collector	|2|U
Creature - Homunculus 1/4
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, you may tap or untap target nonland permanent. */

/* CARD_ID_CONSIDER	23599
Consider	|U
Instant
Look at the top card of your library. You may put that card into your graveyard.
Draw a card. */

/* CARD_ID_CONSUMING_BLOB	23600
Consuming Blob	|3|G|G
Creature - Ooze 100/101
~'s power is equal to the number of card types among cards in your graveyard and its toughness is equal to that number plus 1.
At the beginning of your end step, create a |Sgreen Ooze creature token with "This creature's power is equal to the number of card types among cards in your graveyard and its toughness is equal to that number plus 1." */

/* CARD_ID_CONTORTIONIST_TROUPE	23601
Contortionist Troupe	|X|G
Creature - Human 0/0
~ enters the battlefield with X +1/+1 counters on it.
Coven - At the beginning of your end step, if you control three or more creatures with different powers, put a +1/+1 counter on target creature you control. */

/* CARD_ID_CORPSE_COBBLE	23602
Corpse Cobble	|U|B
Instant
As an additional cost to cast this spell, sacrifice any number of creatures.
Create an X/X |Sblue and |Sblack Zombie creature token with menace, where X is the total power of the sacrificed creatures.
Flashback |3|U|B (You may cast this card from your graveyard for its flashback cost and any additional costs. Then exile it.) */

/* CARD_ID_COVERT_CUTPURSE	23603
Covert Cutpurse	|2|B	(front)
Creature - Human Rogue 2/1
When ~ enters the battlefield, destroy target creature you don't control that was dealt damage this turn.
Disturb |4|B (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_COVETOUS_GEIST	23604
Covetous Geist	""	(back)
Creature - Spirit Rogue 2/2
Flying, deathtouch
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_COVETOUS_CASTAWAY	23605
Covetous Castaway	|1|U	(front)
Creature - Human 1/3
When ~ dies, mill three cards. (Put the top three cards of your library into your graveyard.)
Disturb |3|U|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_GHOSTLY_CASTIGATOR	23606
Ghostly Castigator	""	(back)
Creature - Spirit 3/4
Flying
When ~ enters the battlefield, you may shuffle up to three target cards from your graveyard into your library.
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_CRAWL_FROM_THE_CELLAR	23607
Crawl from the Cellar	|B
Sorcery
Return target creature card from your graveyard to your hand. Put a +1/+1 counter on up to one target Zombie you control.
Flashback |3|B (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_CROAKING_COUNTERPART	23608
Croaking Counterpart	|1|G|U
Sorcery
Create a token that's a copy of target non-Frog creature, except it's a 1/1 |Sgreen Frog.
Flashback |3|G|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_CROSSROADS_CANDLEGUIDE	23609
Crossroads Candleguide	|4
Artifact Creature - Scarecrow 3/4
When ~ enters the battlefield, exile up to one target card from a graveyard.
|2: Add one mana of any color. */

/* CARD_ID_CURSE_OF_LEECHES	23610
Curse of Leeches	|2|B	(front)
Enchantment - Aura Curse
Enchant player
As this permanent transforms into ~, attach it to a player.
At the beginning of enchanted player's upkeep, they lose 1 life and you gain 1 life.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_LEECHING_LURKER	23611
Leeching Lurker	""	(back)
Creature - Leech Horror 4/4
Lifelink
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_CURSE_OF_SHAKEN_FAITH	23612
Curse of Shaken Faith	|1|R
Enchantment - Aura Curse
Enchant player
Whenever enchanted player casts a spell other than the first spell they cast each turn or copies a spell, ~ deals 2 damage to them. */

/* CARD_ID_CURSE_OF_SILENCE	23613
Curse of Silence	|W
Enchantment - Aura Curse
Enchant player
As ~ enters the battlefield, choose a card name.
Spells with the chosen name enchanted player casts cost |2 more to cast.
Whenever enchanted player casts a spell with the chosen name, you may sacrifice ~. If you do, draw a card. */

/* CARD_ID_CURSE_OF_SURVEILLANCE	23614
Curse of Surveillance	|4|U
Enchantment - Aura Curse
Enchant player
At the beginning of enchanted player's upkeep, any number of target players other than that player each draw cards equal to the number of Curses attached to that player. */

/* CARD_ID_DAWNHART_MENTOR	23615
Dawnhart Mentor	|2|G
Creature - Human Warlock 0/4
When ~ enters the battlefield, create a 1/1 |Swhite Human creature token.
Coven - |5|G: Target creature you control gets +3/+3 and gains trample until end of turn. Activate only if you control three or more creatures with different powers. */

/* CARD_ID_DAWNHART_REJUVENATOR	23616
Dawnhart Rejuvenator	|3|G
Creature - Human Warlock 2/4
When ~ enters the battlefield, you gain 3 life.
|T: Add one mana of any color. */

/* CARD_ID_DAWNHART_WARDENS	23617
Dawnhart Wardens	|1|G|W
Creature - Human Warlock 3/3
Vigilance
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, creatures you control get +1/+0 until end of turn. */

/* CARD_ID_DAY_TOKEN	23618
Day Token	""	(front)
Emblem
(If it becomes day or night or if a daybound permanent enters the battlefield, track day/night for the rest of the game.)
As it becomes day, transform all nightbound permanents.
If a player casts no spells during their own turn, it becomes night next turn. */

/* CARD_ID_NIGHT_TOKEN	23619
Night Token	""	(back)
Emblem
As it becomes night, transform all daybound permanents.
Permanents enter the battlefield nightbound.
If a player casts at least two spells during their own turn, it becomes day next turn. */

/* CARD_ID_DEATHBONNET_SPROUT	23620
Deathbonnet Sprout	|G	(front)
Creature - Fungus 1/1
At the beginning of your upkeep, mill a card. Then if there are three or more creature cards in your graveyard, transform ~. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_DEATHBONNET_HULK	23621
Deathbonnet Hulk	""	(back)
Creature - Fungus Horror 3/3
At the beginning of your upkeep, you may exile a card from a graveyard. If a creature card was exiled this way, put a +1/+1 counter on ~. */

/* CARD_ID_DEFEND_THE_CELESTUS	23622
Defend the Celestus	|2|G|G
Instant
Distribute three +1/+1 counters among one, two, or three target creatures you control. */

/* CARD_ID_DEFENESTRATE	23623
Defenestrate	|2|B
Instant
Destroy target creature without flying. */

/* CARD_ID_DENNICK_PIOUS_APPRENTICE	23624
Dennick, Pious Apprentice	|W|U	(front)
Legendary Creature - Human Soldier 2/3
Lifelink
Cards in graveyards can't be the targets of spells or abilities.
Disturb |2|W|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_DENNICK_PIOUS_APPARITION	23625
Dennick, Pious Apparition	""	(back)
Legendary Creature - Spirit Soldier 3/2
Flying
Whenever one or more creature cards are put into graveyards from anywhere, investigate. This ability triggers only once each turn. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_DESERTED_BEACH	23626
Deserted Beach	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |W or |U. */

/* CARD_ID_DEVOTED_GRAFKEEPER	23627
Devoted Grafkeeper	|W|U	(front)
Creature - Human Peasant 2/1
When ~ enters the battlefield, mill two cards.
Whenever you cast a spell from your graveyard, tap target creature you don't control.
Disturb |1|W|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_DEPARTED_SOULKEEPER	23628
Departed Soulkeeper	""	(back)
Creature - Spirit 3/1
Flying
~ can block only creatures with flying.
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_DIRE_STRAIN_RAMPAGE	23629
Dire-Strain Rampage	|1|R|G
Sorcery
Destroy target artifact, enchantment, or land. If a land was destroyed this way, its controller may search their library for up to two basic land cards, put them onto the battlefield tapped, then shuffle. Otherwise, its controller may search their library for a basic land card, put it onto the battlefield tapped, then shuffle.
Flashback |3|R|G */

/* CARD_ID_DIREGRAF_HORDE	23630
Diregraf Horde	|4|B
Creature - Zombie 3/4
When ~ enters the battlefield, create two 2/2 |Sblack Zombie creature tokens with decayed. When you do, exile up to two target cards from graveyards. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_DIREGRAF_REBIRTH	23631
Diregraf Rebirth	|3|B|G
Sorcery
This spell costs |1 less to cast for each creature that died this turn.
Return target creature card from your graveyard to the battlefield.
Flashback |5|B|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_DREADHOUND	23632
Dreadhound	|4|B|B
Creature - Demon Dog 6/6
When ~ enters the battlefield, mill three cards. (Put the top three cards of your library into your graveyard.)
Whenever a creature dies or a creature card is put into a graveyard from a library, each opponent loses 1 life. */

/* CARD_ID_DROWNYARD_AMALGAM	23633
Drownyard Amalgam	|4|U
Creature - Zombie Horror 3/6
When ~ enters the battlefield, target player mills three cards. (They put the top three cards of their library into their graveyard.)
|2|U: ~ can't be blocked this turn. */

/* CARD_ID_DRYADS_REVIVAL	23634
Dryad's Revival	|2|G
Sorcery
Return target card from your graveyard to your hand.
Flashback |4|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_DUEL_FOR_DOMINANCE	23635
Duel for Dominance	|1|G
Instant
Coven - Choose target creature you control and target creature you don't control. If you control three or more creatures with different powers, put a +1/+1 counter on the chosen creature you control. Then the chosen creatures fight each other. (They each deal damage equal to their power to the other.) */

/* CARD_ID_DUELCRAFT_TRAINER	23636
Duelcraft Trainer	|3|W
Creature - Human Soldier 3/3
First strike
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, target creature you control gains double strike until end of turn. */

/* CARD_ID_EATEN_ALIVE	23637
Eaten Alive	|B
Sorcery
As an additional cost to cast this spell, sacrifice a creature or pay |3|B.
Exile target creature or planeswalker. */

/* CARD_ID_ECCENTRIC_FARMER	23638
Eccentric Farmer	|2|G
Creature - Human Peasant 2/3
When ~ enters the battlefield, mill three cards, then you may return a land card from your graveyard to your hand. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_ECSTATIC_AWAKENER	23639
Ecstatic Awakener	|B	(front)
Creature - Human Wizard 1/1
|2|B, Sacrifice another creature: Draw a card, then transform ~. Activate only once each turn. */

/* CARD_ID_AWOKEN_DEMON	23640 == 0x401000 vanilla
Awoken Demon	""	(back)
Creature - Demon 4/4 */

/* CARD_ID_ELECTRIC_REVELATION	23641
Electric Revelation	|2|R
Instant
As an additional cost to cast this spell, discard a card.
Draw two cards.
Flashback |3|R (You may cast this card from your graveyard for its flashback cost and any additional costs. Then exile it.) */

/* CARD_ID_ENDURING_ANGEL	23642
Enduring Angel	|2|W|W|W	(front)
Creature - Angel 3/3
Flying, double strike
You have hexproof.
If your life total would be reduced to 0 or less, instead transform ~ and your life total becomes 3. Then if ~ didn't transform this way, you lose the game. */

/* CARD_ID_ANGELIC_ENFORCER	23643
Angelic Enforcer	""	(back)
Creature - Angel 100/100
Flying
You have hexproof.
~'s power and toughness are each equal to your life total.
Whenever ~ attacks, double your life total. */

/* CARD_ID_FADING_HOPE	23644
Fading Hope	|U
Instant
Return target creature to its owner's hand. If its mana value was 3 or less, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_FAITHFUL_MENDING	23645
Faithful Mending	|W|U
Instant
You gain 2 life, draw two cards, then discard two cards.
Flashback |1|W|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_FALCON_ABOMINATION	23646
Falcon Abomination	|2|U
Creature - Zombie Bird 2/2
Flying
When ~ enters the battlefield, create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_FALKENRATH_PERFORATOR	23647
Falkenrath Perforator	|1|R
Creature - Vampire 2/1
Whenever ~ attacks, it deals 1 damage to defending player. */

/* CARD_ID_FALKENRATH_PIT_FIGHTER	23648
Falkenrath Pit Fighter	|R
Creature - Vampire Warrior 2/1
|1|R, Discard a card, Sacrifice a Vampire: Draw two cards. Activate only if an opponent lost life this turn. */

/* CARD_ID_FAMISHED_FORAGERS	23649
Famished Foragers	|3|R
Creature - Vampire 4/3
When ~ enters the battlefield, if an opponent lost life this turn, add |R|R|R.
|2|R, Discard a card: Draw a card. */

/* CARD_ID_FANGBLADE_BRIGAND	23650
Fangblade Brigand	|3|R	(front)
Creature - Human Werewolf 3/4
|1|R: ~ gets +1/+0 and gains first strike until end of turn.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_FANGBLADE_EVISCERATOR	23651
Fangblade Eviscerator	""	(back)
Creature - Werewolf 4/5
|1|R: ~ gets +1/+0 and gains first strike until end of turn.
|4|R: Creatures you control get +2/+0 until end of turn.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_FATEFUL_ABSENCE	23652
Fateful Absence	|1|W
Instant
Destroy target creature or planeswalker. Its controller investigates. (They create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_FESTIVAL_CRASHER	23653 == 0x2006ca4 card_wee_dragonauts
Festival Crasher	|1|R
Creature - Devil 1/3
Whenever you cast an instant or sorcery spell, ~ gets +2/+0 until end of turn. */

/* CARD_ID_FIRMAMENT_SAGE	23654
Firmament Sage	|3|U
Creature - Human Wizard 2/3
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, draw a card. */

/* CARD_ID_FLAME_CHANNELER	23655
Flame Channeler	|1|R	(front)
Creature - Human Wizard 2/2
When a spell you control deals damage, transform ~. */

/* CARD_ID_EMBODIMENT_OF_FLAME	23656
Embodiment of Flame	""	(back)
Creature - Elemental Wizard 3/3
Whenever a spell you control deals damage, put a flame counter on ~.
|1, Remove a flame counter from ~: Exile the top card of your library. You may play that card this turn. */

/* CARD_ID_FLARE_OF_FAITH	23657
Flare of Faith	|1|W
Instant
Target creature gets +2/+2 until end of turn. If it's a Human, instead it gets +3/+3 and gains indestructible until end of turn. */

/* CARD_ID_FLESHTAKER	23658
Fleshtaker	|W|B
Creature - Human Assassin 2/2
Whenever you sacrifice another creature, you gain 1 life and scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
|1, Sacrifice another creature: ~ gets +2/+2 until end of turn. */

/* CARD_ID_FLIP_THE_SWITCH	23659
Flip the Switch	|2|U
Instant
Counter target spell unless its controller pays |4. Create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_FLORIAN_VOLDAREN_SCION	23660
Florian, Voldaren Scion	|1|B|R
Legendary Creature - Vampire Noble 3/3
First strike
At the beginning of your postcombat main phase, look at the top X cards of your library, where X is the total amount of life your opponents lost this turn. Exile one of those cards and put the rest on the bottom of your library in a random order. You may play the exiled card this turn. */

/* CARD_ID_FOUL_PLAY	23661
Foul Play	|1|B
Sorcery
Destroy target creature with power 2 or less. Investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_GALEDRIFTER	23662
Galedrifter	|3|U	(front)
Creature - Hippogriff 3/2
Flying
Disturb |4|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_WAILDRIFTER	23663
Waildrifter	""	(back)
Creature - Hippogriff Spirit 2/2
Flying
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_GALVANIC_ITERATION	23664
Galvanic Iteration	|U|R
Instant
When you cast your next instant or sorcery spell this turn, copy that spell. You may choose new targets for the copy.
Flashback |1|U|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_GAVONY_DAWNGUARD	23665
Gavony Dawnguard	|1|W|W
Creature - Human Soldier 3/3
Ward |1
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, look at the top four cards of your library. You may reveal a creature card with mana value 3 or less from among them and put it into your hand. Put the rest on the bottom of your library in any order. */

/* CARD_ID_GAVONY_SILVERSMITH	23666
Gavony Silversmith	|3|W
Creature - Human Soldier 2/3
When ~ enters the battlefield, put a +1/+1 counter on each of up to two target creatures. */

/* CARD_ID_GAVONY_TRAPPER	23667 == 0x2007ebf card_trip_noose
Gavony Trapper	|W
Creature - Human Soldier 0/2
|2, |T: Tap target creature. */

/* CARD_ID_GEISTFLAME_RESERVOIR	23668
Geistflame Reservoir	|2|R
Artifact
Whenever you cast an instant or sorcery spell, put a charge counter on ~.
|1|R, |T, Remove any number of charge counters from ~: It deals that much damage to any target.
|1|R, |T: Exile the top card of your library. You may play that card this turn. */

/* CARD_ID_GEISTWAVE	23669
Geistwave	|1|U
Instant
Return target nonland permanent to its owner's hand. If you controlled that permanent, draw a card. */

/* CARD_ID_GHOULCALLERS_HARVEST	23670
Ghoulcaller's Harvest	|B|G
Sorcery
Create X 2/2 |Sblack Zombie creature tokens with decayed, where X is half the number of creature cards in your graveyard, rounded up. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.)
Flashback |3|B|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_GHOULISH_PROCESSION	23671
Ghoulish Procession	|1|B
Enchantment
Whenever one or more nontoken creatures die, create a 2/2 |Sblack Zombie creature token with decayed. This ability triggers only once each turn. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_GISA_GLORIOUS_RESURRECTOR	23672
Gisa, Glorious Resurrector	|2|B|B
Legendary Creature - Human Wizard 4/4
If a creature an opponent controls would die, exile it instead.
At the beginning of your upkeep, put all creature cards exiled with ~ onto the battlefield under your control. They gain decayed. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_GRAFTED_IDENTITY	23673
Grafted Identity	|2|U|U
Enchantment - Aura
As an additional cost to cast this spell, sacrifice a creature.
Enchant creature
You control enchanted creature.
Enchanted creature gets +1/+1. */

/* CARD_ID_GRAVEYARD_TRESPASSER	23674
Graveyard Trespasser	|2|B	(front)
Creature - Human Werewolf 3/3
Ward-Discard a card.
Whenever ~ enters the battlefield or attacks, exile up to one target card from a graveyard. If a creature card was exiled this way, each opponent loses 1 life and you gain 1 life.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_GRAVEYARD_GLUTTON	23675
Graveyard Glutton	""	(back)
Creature - Werewolf 4/4
Ward-Discard a card.
Whenever ~ enters the battlefield or attacks, exile up to two target cards from graveyards. For each creature card exiled this way, each opponent loses 1 life and you gain 1 life.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_GRIZZLY_GHOUL	23676
Grizzly Ghoul	|2|B|G
Creature - Zombie Bear 4/3
Trample
~ enters the battlefield with a +1/+1 counter on it for each creature that died this turn. */

/* CARD_ID_HALLOWED_RESPITE	23677
Hallowed Respite	|W|U
Sorcery
Exile target nonlegendary creature, then return it to the battlefield under its owner's control. If it entered under your control, put a +1/+1 counter on it. Otherwise, tap it.
Flashback |1|W|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_HARVESTTIDE_INFILTRATOR	23678
Harvesttide Infiltrator	|2|R	(front)
Creature - Human Werewolf 3/2
Trample
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_HARVESTTIDE_ASSAILANT	23679
Harvesttide Assailant	""	(back)
Creature - Werewolf 4/4
Trample
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_HARVESTTIDE_SENTRY	23680
Harvesttide Sentry	|1|G
Creature - Human Warrior 3/1
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, ~ can't be blocked by creatures with power 2 or less this turn. */

/* CARD_ID_HAUNTED_RIDGE	23681
Haunted Ridge	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |B or |R. */

/* CARD_ID_HEDGEWITCHS_MASK	23682
Hedgewitch's Mask	|W
Artifact - Equipment
Equipped creature gets +1/+1.
Equipped creature can't be blocked by creatures with power 4 or greater.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_HEIRLOOM_MIRROR	23683
Heirloom Mirror	|1|B	(front)
Artifact
|1, |T, Pay 1 life, Discard a card: Draw a card, mill a card, then put a ritual counter on ~. Then if it has three or more ritual counters on it, remove them and transform it. Activate only as a sorcery. */

/* CARD_ID_INHERITED_FIEND	23684
Inherited Fiend	""	(back)
Creature - Demon 4/4
Flying
|2|B: Exile target creature card from a graveyard. Put a +1/+1 counter on ~. */

/* CARD_ID_HOBBLING_ZOMBIE	23685
Hobbling Zombie	|2|B
Creature - Zombie 2/2
Deathtouch
When ~ dies, create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_HOMESTEAD_COURAGE	23686
Homestead Courage	|W
Sorcery
Put a +1/+1 counter on target creature you control. It gains vigilance until end of turn.
Flashback |W (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_HOSTILE_HOSTEL	23687
Hostile Hostel	""	(front)
Land
|T: Add |C.
|1, |T, Sacrifice a creature: Put a soul counter on ~. Then if there are three or more soul counters on it, remove those counters, transform it, then untap it. Activate only as a sorcery. */

/* CARD_ID_CREEPING_INN	23688
Creeping Inn	""	(back)
Artifact Creature - Horror Construct 3/7
Whenever ~ attacks, you may exile a creature card from your graveyard. If you do, each opponent loses X life and you gain X life, where X is the number of creature cards exiled with ~.
|4: ~ phases out. */

/* CARD_ID_HOUND_TAMER	23689
Hound Tamer	|2|G	(front)
Creature - Human Werewolf 3/3
Trample
|3|G: Put a +1/+1 counter on target creature.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_UNTAMED_PUP	23690
Untamed Pup	""	(back)
Creature - Werewolf 4/4
Trample
Other Wolves and Werewolves you control have trample.
|3|G: Put a +1/+1 counter on target creature.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_HOWL_OF_THE_HUNT	23691
Howl of the Hunt	|2|G
Enchantment - Aura
Flash
Enchant creature
When ~ enters the battlefield, if enchanted creature is a Wolf or Werewolf, untap that creature.
Enchanted creature gets +2/+2 and has vigilance. */

/* CARD_ID_HUNGRY_FOR_MORE	23692
Hungry for More	|B|R
Sorcery
Create a 3/1 |Sblack and |Sred Vampire creature token with trample, lifelink, and haste. Sacrifice it at the beginning of the next end step.
Flashback |1|B|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_INFERNAL_GRASP	23693
Infernal Grasp	|1|B
Instant
Destroy target creature. You lose 2 life. */

/* CARD_ID_INTREPID_ADVERSARY	23694
Intrepid Adversary	|1|W
Creature - Human Scout 3/1
Lifelink
When ~ enters the battlefield, you may pay |1|W any number of times. When you pay this cost one or more times, put that many valor counters on ~.
Creatures you control get +1/+1 for each valor counter on ~. */

/* CARD_ID_JACK_O_LANTERN	23695
Jack-o'-Lantern	|1
Artifact
|1, |T, Sacrifice ~: Exile up to one target card from a graveyard. Draw a card.
|1, Exile ~ from your graveyard: Add one mana of any color. */

/* CARD_ID_JADAR_GHOULCALLER_OF_NEPHALIA	23696
Jadar, Ghoulcaller of Nephalia	|1|B
Legendary Creature - Human Wizard 1/1
At the beginning of your end step, if you control no creatures with decayed, create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_JERREN_CORRUPTED_BISHOP	23697
Jerren, Corrupted Bishop	|2|B	(front)
Legendary Creature - Human Cleric 2/3
Whenever ~ enters the battlefield or another nontoken Human you control dies, you lose 1 life and create a 1/1 |Swhite Human creature token.
|2: Target Human you control gains lifelink until end of turn.
At the beginning of your end step, if you have exactly 13 life, you may pay |4|B|B. If you do, transform ~. */

/* CARD_ID_ORMENDAHL_THE_CORRUPTER	23698
Ormendahl, the Corrupter	""	(back)
Legendary Creature - Demon 6/6
Flying, trample, lifelink
Sacrifice another creature: Draw a card. */

/* CARD_ID_JOIN_THE_DANCE	23699
Join the Dance	|G|W
Sorcery
Create two 1/1 |Swhite Human creature tokens.
Flashback |3|G|W (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_KATILDA_DAWNHART_PRIME	23700
Katilda, Dawnhart Prime	|G|W
Legendary Creature - Human Warlock 1/1
Protection from Werewolves
Human creatures you control have "|T: Add one mana of any of this creature's colors."
|4|G|W, |T: Put a +1/+1 counter on each creature you control. */

/* CARD_ID_KESSIG_NATURALIST	23701
Kessig Naturalist	|R|G	(front)
Creature - Human Werewolf 2/2
Whenever ~ attacks, add |R or |G. Until end of turn, you don't lose this mana as steps and phases end.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_LORD_OF_THE_ULVENWALD	23702
Lord of the Ulvenwald	""	(back)
Creature - Werewolf 3/3
Other Wolves and Werewolves you control get +1/+1.
Whenever ~ attacks, add |R or |G. Until end of turn, you don't lose this mana as steps and phases end.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_LAMBHOLT_HARRIER	23703 (== Chainwhip Cyclops from War of the Spark and Siegebreaker Giant from Core Set 2019, but neither of those are in)
Lambholt Harrier	|1|R
Creature - Wolf 2/2
|3|R: Target creature can't block this turn. */

/* CARD_ID_LARDER_ZOMBIE	23704
Larder Zombie	|U
Creature - Zombie 1/3
Defender
Tap three untapped creatures you control: Look at the top card of your library. You may put it into your graveyard. */

/* CARD_ID_LIER_DISCIPLE_OF_THE_DROWNED	23705
Lier, Disciple of the Drowned	|3|U|U
Legendary Creature - Human Wizard 3/4
Spells can't be countered.
Each instant and sorcery card in your graveyard has flashback. The flashback cost is equal to that card's mana cost. */

/* CARD_ID_LIESA_FORGOTTEN_ARCHANGEL	23706
Liesa, Forgotten Archangel	|2|W|W|B
Legendary Creature - Angel 4/5
Flying, lifelink
Whenever another nontoken creature you control dies, return that card to its owner's hand at the beginning of the next end step.
If a creature an opponent controls would die, exile it instead. */

/* CARD_ID_LIGHT_UP_THE_NIGHT	23707
Light Up the Night	|X|R
Sorcery
~ deals X damage to any target. It deals X plus 1 damage instead if that target is a creature or planeswalker.
Flashback-|3|R, Remove X loyalty counters from among planeswalkers you control. If you cast this spell this way, X can't be 0. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_LOCKED_IN_THE_CEMETERY	23708
Locked in the Cemetery	|1|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, if there are five or more cards in your graveyard, tap enchanted creature.
Enchanted creature doesn't untap during its controller's untap step. */

/* CARD_ID_LORD_OF_THE_FORSAKEN	23709
Lord of the Forsaken	|4|B|B
Creature - Demon 6/6
Flying, trample
|B, Sacrifice another creature: Target player mills three cards.
Pay 1 life: Add |C. Spend this mana only to cast a spell from your graveyard. */

/* CARD_ID_LOYAL_GRYFF	23710
Loyal Gryff	|2|W
Creature - Hippogriff 2/2
Flash
Flying
When ~ enters the battlefield, you may return another creature you control to its owner's hand. */

/* CARD_ID_LUDEVIC_NECROGENIUS	23711
Ludevic, Necrogenius	|U|B	(front)
Legendary Creature - Human Wizard 2/3
Whenever ~ enters the battlefield or attacks, mill a card.
|X|U|U|B|B, Exile X creature cards from your graveyard: Transform ~. X can't be 0. Activate only as a sorcery. */

/* CARD_ID_OLAG_LUDEVICS_HUBRIS	23712
Olag, Ludevic's Hubris	""	(back)
Legendary Creature - Zombie 4/4
As this creature transforms into ~, it becomes a copy of a creature card exiled with it, except its name is ~, it's 4/4, and it's a legendary |Sblue and |Sblack Zombie in addition to its other colors and types. Put a number of +1/+1 counters on ~ equal to the number of creature cards exiled with it. */

/* CARD_ID_LUNAR_FRENZY	23713
Lunar Frenzy	|X|R
Instant
Target creature you control gets +X/+0 and gains first strike and trample until end of turn. */

/* CARD_ID_LUNARCH_VETERAN	23714
Lunarch Veteran	|W	(front)
Creature - Human Cleric 1/1
Whenever another creature enters the battlefield under your control, you gain 1 life.
Disturb |1|W (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_LUMINOUS_PHANTOM	23715
Luminous Phantom	""	(back)
Creature - Spirit Cleric 1/1
Flying
Whenever another creature you control leaves the battlefield, you gain 1 life.
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_MALEVOLENT_HERMIT	23716
Malevolent Hermit	|1|U	(front)
Creature - Human Wizard 2/1
|U, Sacrifice ~: Counter target noncreature spell unless its controller pays |3.
Disturb |2|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_BENEVOLENT_GEIST	23717
Benevolent Geist	""	(back)
Creature - Spirit Wizard 2/2
Flying
Noncreature spells you control can't be countered.
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_MASK_OF_GRISELBRAND	23718
Mask of Griselbrand	|1|B|B
Legendary Artifact - Equipment
Equipped creature has flying and lifelink.
Whenever equipped creature dies, you may pay X life, where X is its power. If you do, draw X cards.
Equip |3 */

/* CARD_ID_MEMORY_DELUGE	23719
Memory Deluge	|2|U|U
Instant
Look at the top X cards of your library, where X is the amount of mana spent to cast this spell. Put two of them into your hand and the rest on the bottom of your library in a random order.
Flashback |5|U|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_MIGHT_OF_THE_OLD_WAYS	23720
Might of the Old Ways	|1|G
Instant
Target creature gets +2/+2 until end of turn.
Coven - Then if you control three or more creatures with different powers, draw a card. */

/* CARD_ID_MOONRAGERS_SLASH	23721
Moonrager's Slash	|2|R
Instant
This spell costs |2 less to cast if it's night.
~ deals 3 damage to any target. */

/* CARD_ID_MOONSILVER_KEY	23722
Moonsilver Key	|2
Artifact
|1, |T, Sacrifice ~: Search your library for an artifact card with a mana ability or a basic land card, reveal it, put it into your hand, then shuffle. */

/* CARD_ID_MOONVEIL_REGENT	23723
Moonveil Regent	|3|R
Creature - Dragon 4/4
Flying
Whenever you cast a spell, you may discard your hand. If you do, draw a card for each of that spell's colors.
When ~ dies, it deals X damage to any target, where X is the number of colors among permanents you control. */

/* CARD_ID_MORBID_OPPORTUNIST	23724
Morbid Opportunist	|2|B
Creature - Human Rogue 1/3
Whenever one or more other creatures die, draw a card. This ability triggers only once each turn. */

/* CARD_ID_MORKRUT_BEHEMOTH	23725
Morkrut Behemoth	|4|B
Creature - Zombie Giant 7/6
As an additional cost to cast this spell, sacrifice a creature or pay |1|B.
Menace (This creature can't be blocked except by two or more creatures.) */

/* CARD_ID_MOUNTED_DREADKNIGHT	23726
Mounted Dreadknight	|4|R
Creature - Vampire Knight 5/4
Trample
~ enters the battlefield with a +1/+1 counter on it if an opponent lost life this turn. */

/* CARD_ID_MOURNING_PATROL	23727
Mourning Patrol	|2|W	(front)
Creature - Human Soldier 2/3
Vigilance
Disturb |3|W (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_MORNING_APPARITION	23728
Morning Apparition	""	(back)
Creature - Spirit Soldier 2/1
Flying, vigilance
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_MYSTERIOUS_TOME	23729
Mysterious Tome	|2|U	(front)
Artifact
|2, |T: Draw a card. Transform ~. */

/* CARD_ID_CHILLING_CHRONICLE	23730
Chilling Chronicle	""	(back)
Artifact
|1, |T: Tap target nonland permanent. Transform ~. */

/* CARD_ID_MYSTIC_SKULL	23731
Mystic Skull	|2	(front)
Artifact
|1, |T: Add one mana of any color.
|5, |T: Transform ~. */

/* CARD_ID_MYSTIC_MONSTROSITY	23732 == 0x2005a1b card_joiner_adept
Mystic Monstrosity	""	(back)
Artifact Creature - Construct 5/6
Lands you control have "|T: Add one mana of any color." */

/* CARD_ID_NEBELGAST_INTRUDER	23733
Nebelgast Intruder	|2|U
Creature - Spirit 2/1
Flash
Flying
When ~ enters the battlefield, up to one target creature an opponent controls gets -2/-0 until end of turn. */

/* CARD_ID_NECROSYNTHESIS	23734
Necrosynthesis	|1|B
Enchantment - Aura
Enchant creature
Enchanted creature has "Whenever another creature dies, put a +1/+1 counter on this creature."
When enchanted creature dies, look at the top X cards of your library, where X is its power. Put one of those cards into your hand and the rest on the bottom of your library in a random order. */

/* CARD_ID_NEONATES_RUSH	23735
Neonate's Rush	|2|R
Instant
This spell costs |1 less to cast if you control a Vampire.
~ deals 1 damage to target creature and 1 damage to its controller. Draw a card. */

/* CARD_ID_NO_WAY_OUT	23736
No Way Out	|2|B
Sorcery
Target opponent discards two cards. You create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_NOVICE_OCCULTIST	23737
Novice Occultist	|1|B
Creature - Human Wizard 1/2
When ~ dies, you draw a card and you lose 1 life. */

/* CARD_ID_OBSESSIVE_ASTRONOMER	23738
Obsessive Astronomer	|1|R
Creature - Human Wizard 2/2
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, discard up to two cards, then draw that many cards. */

/* CARD_ID_ODRICS_OUTRIDER	23739
Odric's Outrider	|3|W
Creature - Human Knight 2/4
Whenever ~ or another creature you control dies, put a +1/+1 counter on target creature you control. */

/* CARD_ID_OLD_STICKFINGERS	23740
Old Stickfingers	|X|B|G
Legendary Creature - Horror 100/100
When you cast this spell, reveal cards from the top of your library until you reveal X creature cards. Put all creature cards revealed this way into your graveyard, then put the rest on the bottom of your library in a random order.
~'s power and toughness are each equal to the number of creature cards in your graveyard. */

/* CARD_ID_OLIVIAS_MIDNIGHT_AMBUSH	23741
Olivia's Midnight Ambush	|1|B
Instant
Target creature gets -2/-2 until end of turn. If it's night, that creature gets -13/-13 until end of turn instead. */

/* CARD_ID_OMINOUS_ROOST	23742
Ominous Roost	|2|U
Enchantment
When ~ enters the battlefield or whenever you cast a spell from your graveyard, create a 1/1 |Sblue Bird creature token with flying and "This creature can block only creatures with flying." */

/* CARD_ID_ORGAN_HOARDER	23743
Organ Hoarder	|3|U
Creature - Zombie 3/2
When ~ enters the battlefield, look at the top three cards of your library, then put one of them into your hand and the rest into your graveyard. */

/* CARD_ID_OTHERWORLDLY_GAZE	23744
Otherworldly Gaze	|U
Instant
Look at the top three cards of your library. Put any number of them into your graveyard and the rest back on top of your library in any order.
Flashback |1|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_OUTLAND_LIBERATOR	23745
Outland Liberator	|1|G	(front)
Creature - Human Werewolf 2/2
|1, Sacrifice ~: Destroy target artifact or enchantment.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_FRENZIED_TRAPBREAKER	23746
Frenzied Trapbreaker	""	(back)
Creature - Werewolf 3/3
|1, Sacrifice ~: Destroy target artifact or enchantment.
Whenever ~ attacks, destroy target artifact or enchantment defending player controls.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_OVERGROWN_FARMLAND	23747
Overgrown Farmland	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |G or |W. */

/* CARD_ID_OVERWHELMED_ARCHIVIST	23748
Overwhelmed Archivist	|2|U	(front)
Creature - Human Wizard 3/2
When ~ enters the battlefield, draw a card, then discard a card.
Disturb |3|U (You may cast this card from your graveyard transformed for its disturb cost.) */

/* CARD_ID_ARCHIVE_HAUNT	23749
Archive Haunt	""	(back)
Creature - Spirit Wizard 2/1
Flying
Whenever ~ attacks, draw a card, then discard a card.
If ~ would be put into a graveyard from anywhere, exile it instead. */

/* CARD_ID_PACKS_BETRAYAL	23750
Pack's Betrayal	|2|R
Sorcery
Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. If you control a Wolf or Werewolf, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.) */

/* CARD_ID_PATH_TO_THE_FESTIVAL	23751
Path to the Festival	|2|G
Sorcery
Search your library for a basic land card, put that card onto the battlefield tapped, then shuffle. Then if there are three or more basic land types among lands you control, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.)
Flashback |4|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_PATRICIAN_GEIST	23752
Patrician Geist	|2|U
Creature - Spirit Knight 2/2
Flying
Other Spirits you control get +1/+1.
Spells you cast from your graveyard cost |1 less to cast. */

/* CARD_ID_PESTILENT_WOLF	23753
Pestilent Wolf	|1|G
Creature - Wolf 2/2
|2|G: ~ gains deathtouch until end of turn. */

/* CARD_ID_PHANTOM_CARRIAGE	23754
Phantom Carriage	|4|U|U
Creature - Spirit 4/4
Flying
When ~ enters the battlefield, you may search your library for a card with flashback or disturb, put it into your graveyard, then shuffle. */

/* CARD_ID_PLAY_WITH_FIRE	23755
Play with Fire	|R
Instant
~ deals 2 damage to any target. If a player is dealt damage this way, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_POPPET_STITCHER	23756
Poppet Stitcher	|2|U	(front)
Creature - Human Wizard 2/3
Whenever you cast an instant or sorcery spell, create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.)
At the beginning of your upkeep, if you control three or more creature tokens, you may transform ~. */

/* CARD_ID_POPPET_FACTORY	23757
Poppet Factory	""	(back)
Artifact
Creature tokens you control lose all abilities and have base power and toughness 3/3.
At the beginning of your upkeep, you may transform ~. */

/* CARD_ID_PRIMAL_ADVERSARY	23758
Primal Adversary	|2|G
Creature - Wolf 4/3
Trample
When ~ enters the battlefield, you may pay |1|G any number of times. When you pay this cost one or more times, put that many +1/+1 counters on ~, then up to that many target lands you control become 3/3 Wolf creatures with haste that are still lands. */

/* CARD_ID_PURIFYING_DRAGON	23759
Purifying Dragon	|3|R|R
Creature - Dragon 4/3
Flying
Whenever ~ attacks, it deals 1 damage to target creature defending player controls. If that creature is a Zombie, ~ deals 2 damage to it instead. */

/* CARD_ID_RAZE_THE_EFFIGY	23760
Raze the Effigy	|R
Instant
Choose one -
* Destroy target artifact.
* Target attacking creature gets +2/+2 until end of turn. */

/* CARD_ID_RECKLESS_STORMSEEKER	23761
Reckless Stormseeker	|2|R	(front)
Creature - Human Werewolf 2/3
At the beginning of combat on your turn, target creature you control gets +1/+0 and gains haste until end of turn.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_STORM_CHARGED_SLASHER	23762
Storm-Charged Slasher	""	(back)
Creature - Werewolf 3/4
At the beginning of combat on your turn, target creature you control gets +2/+0 and gains trample and haste until end of turn.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_REM_KAROLUS_STALWART_SLAYER	23763
Rem Karolus, Stalwart Slayer	|1|R|W
Legendary Creature - Human Knight 2/3
Flying, haste
If a spell would deal damage to you or another permanent you control, prevent that damage.
If a spell would deal damage to an opponent or a permanent an opponent controls, it deals that much damage plus 1 instead. */

/* CARD_ID_REVENGE_OF_THE_DROWNED	23764
Revenge of the Drowned	|3|U
Instant
Target creature's owner puts it on the top or bottom of their library. You create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_RISE_OF_THE_ANTS	23765
Rise of the Ants	|4|G|G
Sorcery
Create two 3/3 |Sgreen Insect creature tokens. You gain 2 life.
Flashback |6|G|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_RITE_OF_HARMONY	23766
Rite of Harmony	|G|W
Instant
Whenever a creature or enchantment enters the battlefield under your control this turn, draw a card.
Flashback |2|G|W (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_RITE_OF_OBLIVION	23767
Rite of Oblivion	|W|B
Sorcery
As an additional cost to cast this spell, sacrifice a nonland permanent.
Exile target nonland permanent.
Flashback |2|W|B (You may cast this card from your graveyard for its flashback cost and any additional costs. Then exile it.) */

/* CARD_ID_RITUAL_GUARDIAN	23768
Ritual Guardian	|2|W
Creature - Human Soldier 3/2
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, ~ gains lifelink until end of turn. */

/* CARD_ID_RITUAL_OF_HOPE	23769
Ritual of Hope	|1|W
Instant
Creatures you control get +1/+1 until end of turn.
Coven - If you control three or more creatures with different powers, creatures you control get +2/+1 until end of turn instead. */

/* CARD_ID_ROCKFALL_VALE	23770
Rockfall Vale	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |R or |G. */

/* CARD_ID_ROOTCOIL_CREEPER	23771
Rootcoil Creeper	|G|U
Creature - Plant Horror 2/2
|T: Add one mana of any color.
|T: Add two mana of any one color. Spend this mana only to cast spells from your graveyard.
|G|U, |T, Exile ~: Return target card with flashback you own from exile to your hand. */

/* CARD_ID_ROTTEN_REUNION	23772
Rotten Reunion	|B
Instant
Exile up to one target card from a graveyard. Create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.)
Flashback |1|B (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_SACRED_FIRE	23773
Sacred Fire	|R|W
Instant
~ deals 2 damage to any target and you gain 2 life.
Flashback |4|R|W (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_SARYTH_THE_VIPERS_FANG	23774
Saryth, the Viper's Fang	|2|G|G
Legendary Creature - Human Warlock 3/4
Other tapped creatures you control have deathtouch.
Other untapped creatures you control have hexproof.
|1, |T: Untap another target creature or land you control. */

/* CARD_ID_SEARCH_PARTY_CAPTAIN	23775
Search Party Captain	|3|W
Creature - Human Soldier 2/2
This spell costs |1 less to cast for each creature you attacked with this turn.
When ~ enters the battlefield, draw a card. */

/* CARD_ID_SECRETS_OF_THE_KEY	23776
Secrets of the Key	|U
Instant
Investigate. If this spell was cast from a graveyard, investigate twice instead. (To investigate, create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
Flashback |3|U */

/* CARD_ID_SEIZE_THE_STORM	23777
Seize the Storm	|4|R
Sorcery
Create a |Sred Elemental creature token with trample and "This creature's power and toughness are each equal to the number of instant and sorcery cards in your graveyard plus the number of cards with flashback you own in exile."
Flashback |6|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_SHADOWBEAST_SIGHTING	23778
Shadowbeast Sighting	|3|G
Sorcery
Create a 4/4 |Sgreen Beast creature token.
Flashback |6|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_SHADY_TRAVELER	23779
Shady Traveler	|2|B	(front)
Creature - Human Werewolf 2/3
Menace (This creature can't be blocked except by two or more creatures.)
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_STALKING_PREDATOR	23780
Stalking Predator	""	(back)
Creature - Werewolf 4/4
Menace (This creature can't be blocked except by two or more creatures.)
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_SHIPWRECK_MARSH	23781
Shipwreck Marsh	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |U or |B. */

/* CARD_ID_SHIPWRECK_SIFTERS	23782
Shipwreck Sifters	|1|U
Creature - Spirit 1/2
When ~ enters the battlefield, draw a card, then discard a card.
Whenever you discard a Spirit card or a card with disturb, put a +1/+1 counter on ~. */

/* CARD_ID_SIEGE_ZOMBIE	23783
Siege Zombie	|1|B
Creature - Zombie 2/2
Tap three untapped creatures you control: Each opponent loses 1 life. */

/* CARD_ID_SIGARDAS_SPLENDOR	23784
Sigarda's Splendor	|2|W|W
Enchantment
As ~ enters the battlefield, note your life total.
At the beginning of your upkeep, draw a card if your life total is greater than or equal to the last noted life total for ~. Then note your life total.
Whenever you cast a |Swhite spell, you gain 1 life. */

/* CARD_ID_SIGARDA_CHAMPION_OF_LIGHT	23785
Sigarda, Champion of Light	|1|G|W|W
Legendary Creature - Angel 4/4
Flying, trample
Humans you control get +1/+1.
Coven - Whenever ~ attacks, if you control three or more creatures with different powers, look at the top five cards of your library. You may reveal a Human creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_SIGARDIAN_SAVIOR	23786
Sigardian Savior	|3|W|W
Creature - Angel 3/3
Flying
When ~ enters the battlefield, if you cast it, return up to two target creature cards with mana value 2 or less from your graveyard to the battlefield. */

/* CARD_ID_SILVER_BOLT	23787
Silver Bolt	|1
Artifact
|3, |T, Sacrifice ~: It deals 3 damage to target creature. If a Werewolf is dealt damage this way, destroy it. */

/* CARD_ID_SIPHON_INSIGHT	23788
Siphon Insight	|U|B
Instant
Look at the top two cards of target opponent's library. Exile one of them face down and put the other on the bottom of that library. You may look at and play the exiled card for as long as it remains exiled, and you may spend mana as though it were mana of any color to cast that spell.
Flashback |1|U|B */

/* CARD_ID_SKAAB_WRANGLER	23789
Skaab Wrangler	|1|U
Creature - Human Wizard 2/1
Tap three untapped creatures you control: Tap target creature. */

/* CARD_ID_SLAUGHTER_SPECIALIST	23790
Slaughter Specialist	|1|B
Creature - Vampire Warrior 3/3
When ~ enters the battlefield, each opponent creates a 1/1 |Swhite Human creature token.
Whenever a creature an opponent controls dies, put a +1/+1 counter on ~. */

/* CARD_ID_SLOGURK_THE_OVERSLIME	23791
Slogurk, the Overslime	|1|G|U
Legendary Creature - Ooze 3/3
Trample
Whenever a land card is put into your graveyard from anywhere, put a +1/+1 counter on ~.
Remove three +1/+1 counters from ~: Return it to its owner's hand.
When ~ leaves the battlefield, return up to three target land cards from your graveyard to your hand. */

/* CARD_ID_SLUDGE_MONSTER	23792
Sludge Monster	|3|U|U
Creature - Horror 5/5
Whenever ~ enters the battlefield or attacks, put a slime counter on up to one other target creature.
Non-Horror creatures with slime counters on them lose all abilities and have base power and toughness 2/2. */

/* CARD_ID_SMOLDERING_EGG	23793
Smoldering Egg	|1|R	(front)
Creature - Dragon Egg 0/4
Defender
Whenever you cast an instant or sorcery spell, put a number of ember counters on ~ equal to the amount of mana spent to cast that spell. Then if ~ has seven or more ember counters on it, remove them and transform ~. */

/* CARD_ID_ASHMOUTH_DRAGON	23794
Ashmouth Dragon	""	(back)
Creature - Dragon 4/4
Flying
Whenever you cast an instant or sorcery spell, ~ deals 2 damage to any target. */

/* CARD_ID_SNARLING_WOLF	23795 == 0x2002983 card_basking_rootwalla
Snarling Wolf	|G
Creature - Wolf 1/1
|1|G: ~ gets +2/+2 until end of turn. Activate only once each turn. */

/* CARD_ID_SOUL_GUIDE_GRYFF	23796
Soul-Guide Gryff	|4|W
Creature - Hippogriff Spirit 3/4
Flying
When ~ enters the battlefield, exile up to one target card from a graveyard. */

/* CARD_ID_SPECTRAL_ADVERSARY	23797
Spectral Adversary	|1|U
Creature - Spirit 2/1
Flash
Flying
When ~ enters the battlefield, you may pay |1|U any number of times. When you pay this cost one or more times, put that many +1/+1 counters on ~, then up to that many other target artifacts, creatures, and/or enchantments phase out. */

/* CARD_ID_SPELLRUNE_PAINTER	23798
Spellrune Painter	|2|R	(front)
Creature - Human Shaman Werewolf 2/3
Whenever you cast an instant or sorcery spell, ~ gets +1/+1 until end of turn.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_SPELLRUNE_HOWLER	23799
Spellrune Howler	""	(back)
Creature - Werewolf 3/4
Whenever you cast an instant or sorcery spell, ~ gets +2/+2 until end of turn.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_STARTLE	23800
Startle	|1|U
Instant
Target creature gets -2/-0 until end of turn. Create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.)
Draw a card. */

/* CARD_ID_STOLEN_VITALITY	23801
Stolen Vitality	|1|R
Instant
Target creature gets +3/+1 until end of turn. If it's your turn, that creature gains trample until end of turn. Otherwise, it gains first strike until end of turn. */

/* CARD_ID_STORM_SKREELIX	23802
Storm Skreelix	|3|U|R
Creature - Drake Horror 2/4
Flying
Instant and sorcery spells you cast cost |1 less to cast.
Whenever you cast an instant or sorcery spell, ~ gets +2/+0 until end of turn. */

/* CARD_ID_STORM_THE_FESTIVAL	23803
Storm the Festival	|3|G|G|G
Sorcery
Look at the top five cards of your library. You may put up to two permanent cards with mana value 5 or less from among them onto the battlefield. Put the rest on the bottom of your library in a random order.
Flashback |7|G|G|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_STROMKIRK_BLOODTHIEF	23804
Stromkirk Bloodthief	|2|B
Creature - Vampire Rogue 2/2
At the beginning of your end step, if an opponent lost life this turn, put a +1/+1 counter on target Vampire you control. */

/* CARD_ID_STUFFED_BEAR	23805
Stuffed Bear	|2
Artifact
|2: ~ becomes a 4/4 |Sgreen Bear artifact creature until end of turn. */

/* CARD_ID_SUNGOLD_BARRAGE	23806 (== Collar the Culprit in Guilds of Ravnica, but that's not in)
Sungold Barrage	|2|W
Instant
Destroy target creature with toughness 4 or greater. */

/* CARD_ID_SUNGOLD_SENTINEL	23807
Sungold Sentinel	|1|W
Creature - Human Soldier 3/2
Whenever ~ enters the battlefield or attacks, exile up to one target card from a graveyard.
Coven - |1|W: Choose a color. ~ gains hexproof from that color until end of turn and can't be blocked by creatures of that color this turn. Activate only if you control three or more creatures with different powers. */

/* CARD_ID_SUNRISE_CAVALIER	23808
Sunrise Cavalier	|1|R|W
Creature - Human Knight 3/3
Trample, haste
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, put a +1/+1 counter on target creature you control. */

/* CARD_ID_SUNSET_REVELRY	23809
Sunset Revelry	|1|W
Sorcery
If an opponent has more life than you, you gain 4 life.
If an opponent controls more creatures than you, create two 1/1 |Swhite Human creature tokens.
If an opponent has more cards in hand than you, draw a card. */

/* CARD_ID_SUNSTREAK_PHOENIX	23810
Sunstreak Phoenix	|2|R|R
Creature - Phoenix 4/2
Flying
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Whenever day becomes night or night becomes day, you may pay |1|R. If you do, return ~ from your graveyard to the battlefield tapped. */

/* CARD_ID_SUSPICIOUS_STOWAWAY	23811
Suspicious Stowaway	|1|U	(front)
Creature - Human Rogue Werewolf 1/1
~ can't be blocked.
Whenever ~ deals combat damage to a player, draw a card, then discard a card.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_SEAFARING_WEREWOLF	23812
Seafaring Werewolf	""	(back)
Creature - Werewolf 2/1
~ can't be blocked.
Whenever ~ deals combat damage to a player, draw a card.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_TAINTED_ADVERSARY	23813
Tainted Adversary	|1|B
Creature - Zombie 2/3
Deathtouch
When ~ enters the battlefield, you may pay |2|B any number of times. When you pay this cost one or more times, put that many +1/+1 counters on ~, then create twice that many 2/2 |Sblack Zombie creature tokens with decayed. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_TAPPING_AT_THE_WINDOW	23814
Tapping at the Window	|1|G
Sorcery
Look at the top three cards of your library. You may reveal a creature card from among them and put it into your hand. Put the rest into your graveyard.
Flashback |2|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_TAVERN_RUFFIAN	23815
Tavern Ruffian	|3|R	(front)
Creature - Human Warrior Werewolf 2/5
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_TAVERN_SMASHER	23816
Tavern Smasher	""	(back)
Creature - Werewolf 6/5
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_TEFERI_WHO_SLOWS_THE_SUNSET	23817
Teferi, Who Slows the Sunset	|2|W|U
Legendary Planeswalker - Teferi (4)
+1: Choose up to one target artifact, up to one target creature, and up to one target land. Untap the chosen permanents you control. Tap the chosen permanents you don't control. You gain 2 life.
-2: Look at the top three cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order.
-7: You get an emblem with "Untap all permanents you control during each opponent's untap step" and "You draw a card during each opponent's draw step." */

/* CARD_ID_TEFERI_WHO_SLOWS_THE_SUNSET_EMBLEM	23818
Teferi, Who Slows the Sunset Emblem	""
Emblem - Teferi
Untap all permanents you control during each opponent's untap step.
You draw a card during each opponent's draw step. */

/* CARD_ID_THE_CELESTUS	23819
The Celestus	|3
Legendary Artifact
If it's neither day nor night, it becomes day as ~ enters the battlefield.
|T: Add one mana of any color.
|3, |T: If it's night, it becomes day. Otherwise, it becomes night. Activate only as a sorcery.
Whenever day becomes night or night becomes day, you gain 1 life. You may draw a card. If you do, discard a card. */

/* CARD_ID_THE_MEATHOOK_MASSACRE	23820
The Meathook Massacre	|X|B|B
Legendary Enchantment
When ~ enters the battlefield, each creature gets -X/-X until end of turn.
Whenever a creature you control dies, each opponent loses 1 life.
Whenever a creature an opponent controls dies, you gain 1 life. */

/* CARD_ID_THRABEN_EXORCISM	23821
Thraben Exorcism	|1|W
Instant
Exile target Spirit, creature with disturb, or enchantment. */

/* CARD_ID_TIRELESS_HAULER	23822
Tireless Hauler	|4|G	(front)
Creature - Human Werewolf 4/5
Vigilance
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_DIRE_STRAIN_BRAWLER	23823
Dire-Strain Brawler	""	(back)
Creature - Werewolf 6/6
Vigilance
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_TOVOLARS_HUNTMASTER	23824
Tovolar's Huntmaster	|4|G|G	(front)
Creature - Human Werewolf 6/6
When ~ enters the battlefield, create two 2/2 |Sgreen Wolf creature tokens.
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_TOVOLARS_PACKLEADER	23825
Tovolar's Packleader	""	(back)
Creature - Werewolf 7/7
Whenever ~ enters the battlefield or attacks, create two 2/2 |Sgreen Wolf creature tokens.
|2|G|G: Another target Wolf or Werewolf you control fights target creature you don't control.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_TOVOLAR_DIRE_OVERLORD	23826
Tovolar, Dire Overlord	|1|R|G	(front)
Legendary Creature - Human Werewolf 3/3
Whenever a Wolf or Werewolf you control deals combat damage to a player, draw a card.
At the beginning of your upkeep, if you control three or more Wolves and/or Werewolves, it becomes night. Then transform any number of Human Werewolves you control.
Daybound */

/* CARD_ID_TOVOLAR_THE_MIDNIGHT_SCOURGE	23827
Tovolar, the Midnight Scourge	""	(back)
Legendary Creature - Werewolf 4/4
Whenever a Wolf or Werewolf you control deals combat damage to a player, draw a card.
|X|R|G: Target Wolf or Werewolf you control gets +X/+0 and gains trample until end of turn.
Nightbound */

/* CARD_ID_TRISKAIDEKAPHILE	23828
Triskaidekaphile	|1|U
Creature - Human Wizard 1/3
You have no maximum hand size.
At the beginning of your upkeep, if you have exactly thirteen cards in your hand, you win the game.
|3|U: Draw a card. */

/* CARD_ID_TURN_THE_EARTH	23829
Turn the Earth	|G
Instant
Choose up to three target cards in graveyards. The owners of those cards shuffle them into their libraries. You gain 2 life.
Flashback |1|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_UNBLINKING_OBSERVER	23830
Unblinking Observer	|1|U
Creature - Homunculus 2/1
|T: Add |U. Spend this mana only to pay a disturb cost or cast an instant or sorcery spell. */

/* CARD_ID_UNNATURAL_GROWTH	23831
Unnatural Growth	|1|G|G|G|G
Enchantment
At the beginning of each combat, double the power and toughness of each creature you control until end of turn. */

/* CARD_ID_UNNATURAL_MOONRISE	23832
Unnatural Moonrise	|R|G
Sorcery
It becomes night. Until end of turn, target creature gets +1/+0 and gains trample and "Whenever this creature deals combat damage to a player, draw a card."
Flashback |2|R|G (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_VADRIK_ASTRAL_ARCHMAGE	23833
Vadrik, Astral Archmage	|1|U|R
Legendary Creature - Human Wizard 1/2
If it's neither day nor night, it becomes day as ~ enters the battlefield.
Instant and sorcery spells you cast cost |X less to cast, where X is ~'s power.
Whenever day becomes night or night becomes day, put a +1/+1 counter on ~. */

/* CARD_ID_VAMPIRE_SOCIALITE	23834
Vampire Socialite	|B|R
Creature - Vampire Noble 2/2
Menace (This creature can't be blocked except by two or more creatures.)
When ~ enters the battlefield, if an opponent lost life this turn, put a +1/+1 counter on each other Vampire you control.
As long as an opponent lost life this turn, each other Vampire you control enters the battlefield with an additional +1/+1 counter on it. */

/* CARD_ID_VANQUISH_THE_HORDE	23835
Vanquish the Horde	|6|W|W
Sorcery
This spell costs |1 less to cast for each creature on the battlefield.
Destroy all creatures. */

/* CARD_ID_VENGEFUL_STRANGLER	23836
Vengeful Strangler	|1|B	(front)
Creature - Human Rogue 2/1
~ can't block.
When ~ dies, return it to the battlefield transformed under your control attached to target creature or planeswalker an opponent controls. */

/* CARD_ID_STRANGLING_GRASP	23837
Strangling Grasp	""	(back)
Enchantment - Aura
Enchant creature or planeswalker an opponent controls
At the beginning of your upkeep, enchanted permanent's controller sacrifices a nonland permanent, then that player loses 1 life. */

/* CARD_ID_VILLAGE_WATCH	23838
Village Watch	|4|R	(front)
Creature - Human Werewolf 4/3
Haste
Daybound (If a player casts no spells during their own turn, it becomes night next turn.) */

/* CARD_ID_VILLAGE_REAVERS	23839
Village Reavers	""	(back)
Creature - Werewolf 5/4
Wolves and Werewolves you control have haste.
Nightbound (If a player casts at least two spells during their own turn, it becomes day next turn.) */

/* CARD_ID_VOLDAREN_AMBUSHER	23840
Voldaren Ambusher	|2|R
Creature - Vampire Archer 2/2
When ~ enters the battlefield, if an opponent lost life this turn, it deals X damage to up to one target creature or planeswalker, where X is the number of Vampires you control. */

/* CARD_ID_VOLDAREN_STINGER	23841
Voldaren Stinger	|R
Creature - Vampire Warrior 1/1
~ has first strike as long as it's attacking.
|2|R: ~ gets +2/+0 until end of turn. */

/* CARD_ID_WAKE_TO_SLAUGHTER	23842
Wake to Slaughter	|3|B|R
Sorcery
Choose up to two target creature cards in your graveyard. An opponent chooses one of them. Return that card to your hand. Return the other to the battlefield under your control. It gains haste. Exile it at the beginning of the next end step.
Flashback |4|B|R (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_WILLOW_GEIST	23843
Willow Geist	|G
Creature - Treefolk Spirit 1/1
Trample
Whenever one or more cards leave your graveyard, put a +1/+1 counter on ~.
When ~ dies, you gain life equal to its power. */

/* CARD_ID_WINTERTHORN_BLESSING	23844
Winterthorn Blessing	|G|U
Sorcery
Put a +1/+1 counter on up to one target creature you control. Tap up to one target creature you don't control, and that creature doesn't untap during its controller's next untap step.
Flashback |1|G|U (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_WRENN_AND_SEVEN	23845
Wrenn and Seven	|3|G|G
Legendary Planeswalker - Wrenn (5)
+1: Reveal the top four cards of your library. Put all land cards revealed this way into your hand and the rest into your graveyard.
0: Put any number of land cards from your hand onto the battlefield tapped.
-3: Create a |Sgreen Treefolk creature token with reach and "This creature's power and toughness are each equal to the number of lands you control."
-8: Return all permanent cards from your graveyard to your hand. You get an emblem with "You have no maximum hand size." */

/* CARD_ID_WRENN_AND_SEVEN_EMBLEM	23846
Wrenn and Seven Emblem	""
Emblem - Wrenn
You have no maximum hand size. */

/***************************
 * Midnight Hunt Commander *
 ***************************/

/* CARD_ID_AVACYNS_MEMORIAL	23847
Avacyn's Memorial	|5|W|W|W
Legendary Artifact
Indestructible
Other legendary permanents you control have indestructible. */

/* CARD_ID_CELEBRATE_THE_HARVEST	23848
Celebrate the Harvest	|3|G
Sorcery
Search your library for up to X basic land cards, where X is the number of different powers among creatures you control. Put those cards onto the battlefield tapped, then shuffle. */

/* CARD_ID_CELESTIAL_JUDGMENT	23849
Celestial Judgment	|4|W|W
Sorcery
For each different power among creatures on the battlefield, choose a creature with that power. Destroy each creature not chosen this way. */

/* CARD_ID_CLEAVER_SKAAB	23850
Cleaver Skaab	|3|U
Creature - Zombie Horror 2/4
|3, |T, Sacrifice another Zombie: Create two tokens that are copies of the sacrificed creature. */

/* CARD_ID_CROWDED_CRYPT	23851
Crowded Crypt	|2|B
Artifact
|T: Add |B.
Whenever a creature you control dies, put a corpse counter on ~.
|4|B|B, |T, Sacrifice ~: Create a 2/2 |Sblack Zombie creature token with decayed for each corpse counter on ~. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_CURSE_OF_CLINGING_WEBS	23852
Curse of Clinging Webs	|2|G
Enchantment - Aura Curse
Enchant player
Whenever a nontoken creature enchanted player controls dies, exile it and you create a 1/2 |Sgreen Spider creature token with reach. */

/* CARD_ID_CURSE_OF_CONFORMITY	23853
Curse of Conformity	|4|W
Enchantment - Aura Curse
Enchant player
Nonlegendary creatures enchanted player controls have base power and toughness 3/3 and lose all creature types. */

/* CARD_ID_CURSE_OF_OBSESSION	23854
Curse of Obsession	|4|R
Enchantment - Aura Curse
Enchant player
At the beginning of enchanted player's draw step, that player draws two additional cards.
At the beginning of enchanted player's end step, that player discards their hand. */

/* CARD_ID_CURSE_OF_UNBINDING	23855
Curse of Unbinding	|6|U
Enchantment - Aura Curse
Enchant player
At the beginning of enchanted player's upkeep, that player reveals cards from the top of their library until they reveal a creature card. Put that card onto the battlefield under your control. That player puts the rest of the revealed cards into their graveyard. */

/* CARD_ID_CURSE_OF_THE_RESTLESS_DEAD	23856
Curse of the Restless Dead	|2|B
Enchantment - Aura Curse
Enchant player
Whenever a land enters the battlefield under enchanted player's control, you create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_DROWN_IN_DREAMS	23857
Drown in Dreams	|X|2|U
Instant
Choose one. If you control a commander as you cast this spell, you may choose both.
* Target player draws X cards.
* Target player mills twice X cards. */

/* CARD_ID_ELOISE_NEPHALIA_SLEUTH	23858
Eloise, Nephalia Sleuth	|3|U|B
Legendary Creature - Human Rogue 4/4
Whenever another creature you control dies, investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
Whenever you sacrifice a token, surveil 1. (Look at the top card of your library. You may put that card into your graveyard.) */

/* CARD_ID_EMPTY_THE_LABORATORY	23859
Empty the Laboratory	|X|U|U
Sorcery
Sacrifice X Zombies, then reveal cards from the top of your library until you reveal a number of Zombie creature cards equal to the number of Zombies sacrificed this way. Put those cards onto the battlefield and the rest on the bottom of your library in a random order. */

/* CARD_ID_GHOULS_NIGHT_OUT	23860
Ghouls' Night Out	|3|B|B
Sorcery
For each player, choose a creature card in that player's graveyard. Put those cards onto the battlefield under your control. They're |Sblack Zombies in addition to their other colors and types and they gain decayed. (A creature with decayed can't block. When it attacks, sacrifice it at end of combat.) */

/* CARD_ID_GOREX_THE_TOMBSHELL	23861
Gorex, the Tombshell	|6|B|B
Legendary Creature - Zombie Turtle 4/4
As an additional cost to cast this spell, you may exile any number of creature cards from your graveyard. This spell costs |2 less to cast for each card exiled this way.
Deathtouch
Whenever ~ attacks or dies, choose a card at random exiled with ~ and put that card into its owner's hand. */

/* CARD_ID_HERONBLADE_ELITE	23862
Heronblade Elite	|2|G
Creature - Human Warrior 1/1
Vigilance
Whenever another Human enters the battlefield under your control, put a +1/+1 counter on ~.
|T: Add X mana of any one color, where X is ~'s power. */

/* CARD_ID_HORDEWING_SKAAB	23863
Hordewing Skaab	|4|U
Creature - Zombie Horror 3/3
Flying
Other Zombies you control have flying.
Whenever one or more Zombies you control deal combat damage to one or more of your opponents, you may draw cards equal to the number of opponents dealt damage this way. If you do, discard that many cards. */

/* CARD_ID_KURBIS_HARVEST_CELEBRANT	23864
Kurbis, Harvest Celebrant	|X|G|G
Legendary Creature - Treefolk 0/0
~ enters the battlefield with a number of +1/+1 counters on it equal to the amount of mana spent to cast it.
Remove a +1/+1 counter from ~: Prevent all damage that would be dealt this turn to another target creature with a +1/+1 counter on it. */

/* CARD_ID_KYLER_SIGARDIAN_EMISSARY	23865
Kyler, Sigardian Emissary	|3|G|W
Legendary Creature - Human Cleric 2/2
Whenever another Human enters the battlefield under your control, put a +1/+1 counter on ~.
Other Humans you control get +1/+1 for each counter on ~. */

/* CARD_ID_LEINORE_AUTUMN_SOVEREIGN	23866
Leinore, Autumn Sovereign	|2|G|W
Legendary Creature - Human Noble 0/4
Coven - At the beginning of combat on your turn, put a +1/+1 counter on up to one target creature you control. Then if you control three or more creatures with different powers, draw a card. */

/* CARD_ID_LYNDE_CHEERFUL_TORMENTOR	23867
Lynde, Cheerful Tormentor	|1|U|B|R
Legendary Creature - Human Warlock 2/4
Deathtouch
Whenever a Curse is put into your graveyard from the battlefield, return it to the battlefield attached to you at the beginning of the next end step.
At the beginning of your upkeep, you may attach a Curse attached to you to one of your opponents. If you do, draw two cards. */

/* CARD_ID_MOORLAND_RESCUER	23868
Moorland Rescuer	|5|W
Creature - Human Knight 4/4
When ~ dies, return any number of other creature cards with total power X or less from your graveyard to the battlefield, where X is ~'s power. Exile ~. */

/* CARD_ID_PROWLING_GEISTCATCHER	23869
Prowling Geistcatcher	|3|B
Creature - Human Rogue 2/4
Whenever you sacrifice another creature, exile it. If that creature was a token, put a +1/+1 counter on ~.
When ~ leaves the battlefield, return each card exiled with it to the battlefield under your control. */

/* CARD_ID_RAVENOUS_ROTBELLY	23870
Ravenous Rotbelly	|4|B
Creature - Zombie Horror 4/5
When ~ enters the battlefield, you may sacrifice up to three Zombies. When you sacrifice one or more Zombies this way, each opponent sacrifices that many creatures. */

/* CARD_ID_RUINOUS_INTRUSION	23871
Ruinous Intrusion	|3|G
Instant
Exile target artifact or enchantment. Put X +1/+1 counters on target creature you control, where X is the mana value of the permanent exiled this way. */

/* CARD_ID_SHADOW_KIN	23872
Shadow Kin	|3|U
Creature - Shapeshifter 2/2
Flash
At the beginning of your upkeep, each player mills three cards. You may exile a creature card from among the cards milled this way. If you do, ~ becomes a copy of that card, except it has this ability. */

/* CARD_ID_SIGARDAS_VANGUARD	23873
Sigarda's Vanguard	|4|W
Creature - Angel 3/3
Flash
Flying
Whenever ~ enters the battlefield or attacks, choose any number of creatures with different powers. Those creatures gain double strike until end of turn. */

/* CARD_ID_SIGARDIAN_ZEALOT	23874
Sigardian Zealot	|4|G
Creature - Human Cleric 3/3
At the beginning of combat on your turn, choose any number of creatures with different powers. Each of them gets +X/+X and gains vigilance until end of turn, where X is ~'s power. */

/* CARD_ID_SOMBERWALD_BEASTMASTER	23875
Somberwald Beastmaster	|6|G
Creature - Human Ranger 1/1
When ~ enters the battlefield, create a 2/2 |Sgreen Wolf creature token, a 3/3 |Sgreen Beast creature token, and a 4/4 |Sgreen Beast creature token.
Creature tokens you control have deathtouch. */

/* CARD_ID_STALWART_PATHLIGHTER	23876
Stalwart Pathlighter	|2|W
Creature - Human Soldier 3/1
Vigilance
Coven - At the beginning of combat on your turn, if you control three or more creatures with different powers, creatures you control gain indestructible until end of turn. */

/* CARD_ID_TOMB_TYRANT	23877
Tomb Tyrant	|3|B
Creature - Zombie Noble 3/3
Other Zombies you control get +1/+1.
|2|B, |T, Sacrifice a creature: Return a Zombie creature card at random from your graveyard to the battlefield. Activate only during your turn and only if there are at least three Zombie creature cards in your graveyard. */

/* CARD_ID_VISIONS_OF_DOMINANCE	23878
Visions of Dominance	|2|G
Sorcery
Put a +1/+1 counter on target creature, then double the number of +1/+1 counters on it.
Flashback |8|G|G. This spell costs |X less to cast this way, where X is the greatest mana value of a commander you own on the battlefield or in the command zone. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_VISIONS_OF_DREAD	23879
Visions of Dread	|2|B
Sorcery
Target opponent puts a creature card of their choice from their graveyard onto the battlefield under your control.
Flashback |8|B|B. This spell costs |X less to cast this way, where X is the greatest mana value of a commander you own on the battlefield or in the command zone. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_VISIONS_OF_DUPLICITY	23880
Visions of Duplicity	|2|U
Sorcery
Exchange control of two target creatures you don't control.
Flashback |8|U|U. This spell costs |X less to cast this way, where X is the greatest mana value of a commander you own on the battlefield or in the command zone. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_VISIONS_OF_GLORY	23881
Visions of Glory	|4|W
Sorcery
Create a 1/1 |Swhite Human creature token for each creature you control.
Flashback |8|W|W. This spell costs |X less to cast this way, where X is the greatest mana value of a commander you own on the battlefield or in the command zone. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_VISIONS_OF_RUIN	23882
Visions of Ruin	|3|R
Sorcery
Each opponent sacrifices an artifact. For each artifact sacrificed this way, you create a Treasure token.
Flashback |8|R|R. This spell costs |X less to cast this way, where X is the greatest mana value of a commander you own on the battlefield or in the command zone. (You may cast this card from your graveyard for its flashback cost. Then exile it.) */

/* CARD_ID_WALL_OF_MOURNING	23883
Wall of Mourning	|1|W
Creature - Wall 0/4
Defender
When ~ enters the battlefield, exile a card from the top of your library face down for each opponent you have.
Coven - At the beginning of your end step, if you control three or more creatures with different powers, put a card exiled with ~ into its owner's hand. */

/* CARD_ID_WILHELT_THE_ROTCLEAVER	23884
Wilhelt, the Rotcleaver	|2|U|B
Legendary Creature - Zombie Warrior 3/3
Whenever another Zombie you control dies, if it didn't have decayed, create a 2/2 |Sblack Zombie creature token with decayed. (It can't block. When it attacks, sacrifice it at end of combat.)
At the beginning of your end step, you may sacrifice a Zombie. If you do, draw a card. */
