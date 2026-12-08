#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * Please change the comment if they're enabled. */

/* CARD_ID_ADHERENT_OF_HOPE	21524
Adherent of Hope	|1|W
Creature - Human Soldier 2/1
At the beginning of combat on your turn, if you control a Basri planeswalker, put a +1/+1 counter on ~. */

/* CARD_ID_ALCHEMISTS_GIFT	21525
Alchemist's Gift	|B
Instant
Target creature gets +1/+1 and gains your choice of deathtouch or lifelink until end of turn. (Any amount of damage a creature with deathtouch deals to a creature is enough to destroy it. Damage dealt by a creature with lifelink also causes its controller to gain that much life.) */

/* CARD_ID_ALPINE_HOUNDMASTER	21526
Alpine Houndmaster	|R|W
Creature - Human Warrior 2/2
When ~ enters the battlefield, you may search your library for a card named Alpine Watchdog and/or a card named Igneous Cur, reveal them, put them into your hand, then shuffle your library.
Whenever ~ attacks, it gets +X/+0 until end of turn, where X is the number of other attacking creatures. */

/* CARD_ID_ALPINE_WATCHDOG	21527 == 0x200c122 card_serra_angel
Alpine Watchdog	|1|W
Creature - Dog 2/2
Vigilance (Attacking doesn't cause this creature to tap.) */

/* CARD_ID_ANGELIC_ASCENSION	21528
Angelic Ascension	|1|W
Instant
Exile target creature or planeswalker. Its controller creates a 4/4 |Swhite Angel creature token with flying. */

/* CARD_ID_ANIMAL_SANCTUARY	21529
Animal Sanctuary	""
Land
|T: Add |C.
|2, |T: Put a +1/+1 counter on target Bird, Cat, Dog, Goat, Ox, or Snake. */

/* CARD_ID_ANOINTED_CHORISTER	21530
Anointed Chorister	|W
Creature - Human Cleric 1/1
Lifelink (Damage dealt by this creature also causes you to gain that much life.)
|4|W: ~ gets +3/+3 until end of turn. */

/* CARD_ID_ARCHFIENDS_VESSEL	21531
Archfiend's Vessel	|B
Creature - Human Cleric 1/1
Lifelink (Damage dealt by this creature also causes you to gain that much life.)
When ~ enters the battlefield, if it entered from your graveyard or you cast it from your graveyard, exile it. If you do, create a 5/5 |Sblack Demon creature token with flying. */

/* CARD_ID_AVEN_GAGGLEMASTER	21532
Aven Gagglemaster	|3|W|W
Creature - Bird Warrior 4/3
Flying
When ~ enters the battlefield, you gain 2 life for each creature you control with flying. */

/* CARD_ID_BAD_DEAL	21533
Bad Deal	|4|B|B
Sorcery
You draw two cards and each opponent discards two cards. Each player loses 2 life. */

/* CARD_ID_BARRIN_TOLARIAN_ARCHMAGE	21534
Barrin, Tolarian Archmage	|1|U|U
Legendary Creature - Human Wizard 2/2
When ~ enters the battlefield, return up to one other target creature or planeswalker to its owner's hand.
At the beginning of your end step, if a permanent was put into your hand from the battlefield this turn, draw a card. */

/* CARD_ID_BASRI_KET	21535
Basri Ket	|1|W|W
Legendary Planeswalker - Basri (3)
+1: Put a +1/+1 counter on up to one target creature. It gains indestructible until end of turn.
-2: Whenever one or more nontoken creatures attack this turn, create that many 1/1 |Swhite Soldier creature tokens that are tapped and attacking.
-6: You get an emblem with "At the beginning of combat on your turn, create a 1/1 |Swhite Soldier creature token, then put a +1/+1 counter on each creature you control." */

/* CARD_ID_BASRI_KET_EMBLEM	21536
Basri Ket Emblem	""(null-expansion)
Emblem - Basri
At the beginning of combat on your turn, create a 1/1 |Swhite Soldier creature token, then put a +1/+1 counter on each creature you control. */

/* CARD_ID_BASRIS_ACOLYTE	21537
Basri's Acolyte	|2|W|W
Creature - Cat Cleric 2/3
Lifelink (Damage dealt by this creature also causes you to gain that much life.)
When ~ enters the battlefield, put a +1/+1 counter on each of up to two other target creatures you control. */

/* CARD_ID_BASRIS_AEGIS	21538
Basri's Aegis	|2|W|W
Sorcery
Put a +1/+1 counter on each of up to two target creatures. You may search your library and/or graveyard for a card named Basri, Devoted Paladin, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

/* CARD_ID_BASRIS_LIEUTENANT	21539
Basri's Lieutenant	|3|W
Creature - Human Knight 3/4
Vigilance, protection from multicolored
When ~ enters the battlefield, put a +1/+1 counter on target creature you control.
Whenever ~ or another creature you control dies, if it had a +1/+1 counter on it, create a 2/2 |Swhite Knight creature token with vigilance. */

/* CARD_ID_BASRIS_SOLIDARITY	21540 == 0x200f917 card_inspiring_roar
Basri's Solidarity	|1|W
Sorcery
Put a +1/+1 counter on each creature you control. */

/* CARD_ID_BASRI_DEVOTED_PALADIN	21541
Basri, Devoted Paladin	|4|W|W
Legendary Planeswalker - Basri (4)
+1: Put a +1/+1 counter on up to one target creature. It gains vigilance until end of turn.
-1: Whenever a creature attacks this turn, put a +1/+1 counter on it.
-6: Creatures you control get +2/+2 and gain flying until end of turn. */

/* CARD_ID_BLOOD_GLUTTON	21542 == 0x200415c card_child_of_night
Blood Glutton	|4|B
Creature - Vampire 4/3
Lifelink (Damage dealt by this creature also causes you to gain that much life.) */

/* CARD_ID_BOLT_HOUND	21543
Bolt Hound	|2|R
Creature - Elemental Dog 2/2
Haste (This creature can attack and |T as soon as it comes under your control.)
Whenever ~ attacks, other creatures you control get +1/+0 until end of turn. */

/* CARD_ID_BONE_PIT_BRUTE	21544
Bone Pit Brute	|4|R|R
Creature - Cyclops 4/5
Menace (This creature can't be blocked except by two or more creatures.)
When ~ enters the battlefield, target creature gets +4/+0 until end of turn. */

/* CARD_ID_BRASH_TAUNTER	21545
Brash Taunter	|4|R
Creature - Goblin 1/1
Indestructible
Whenever ~ is dealt damage, it deals that much damage to target opponent.
|2|R, |T: ~ fights another target creature. */

/* CARD_ID_BURLFIST_OAK	21546
Burlfist Oak	|2|G|G
Creature - Treefolk 2/3
Whenever you draw a card, ~ gets +2/+2 until end of turn. */

/* CARD_ID_CAGED_ZOMBIE	21547
Caged Zombie	|2|B
Creature - Zombie 2/3
|1|B, |T: Each opponent loses 2 life. Activate this ability only if a creature died this turn. */

/* CARD_ID_CANOPY_STALKER	21548
Canopy Stalker	|3|G
Creature - Cat 4/2
~ must be blocked if able.
When ~ dies, you gain 1 life for each creature that died this turn. */

/* CARD_ID_CARRION_GRUB	21549
Carrion Grub	|3|B
Creature - Insect 0/5
~ gets +X/+0, where X is the greatest power among creature cards in your graveyard.
When ~ enters the battlefield, mill four cards. (Put the top four cards of your library into your graveyard.) */

/* CARD_ID_CELESTIAL_ENFORCER	21550
Celestial Enforcer	|2|W
Creature - Human Cleric 2/3
|1|W, |T: Tap target creature. Activate this ability only if you control a creature with flying. */

/* CARD_ID_CHANDRAS_FIREMAW	21551
Chandra's Firemaw	|3|R|R
Creature - Hellion 4/2
Haste
When ~ enters the battlefield, you may search your library and/or graveyard for a card named Chandra, Flame's Catalyst, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

/* CARD_ID_CHANDRAS_INCINERATOR	21552
Chandra's Incinerator	|5|R
Creature - Elemental 6/6
This spell costs |X less to cast, where X is the total amount of noncombat damage dealt to your opponents this turn.
Trample
Whenever a source you control deals noncombat damage to an opponent, ~ deals that much damage to target creature or planeswalker that player controls. */

/* CARD_ID_CHANDRAS_MAGMUTT	21553 == 0x20040a8 card_goblin_fireslinger
Chandra's Magmutt	|1|R
Creature - Elemental Dog 2/2
|T: ~ deals 1 damage to target player or planeswalker. */

/* CARD_ID_CHANDRAS_PYRELING	21554
Chandra's Pyreling	|1|R
Creature - Elemental Lizard 1/3
Whenever a source you control deals noncombat damage to an opponent, ~ gets +1/+0 and gains double strike until end of turn. (It deals both first-strike and regular combat damage.) */

/* CARD_ID_CHANDRA_FLAMES_CATALYST	21555
Chandra, Flame's Catalyst	|4|R|R
Legendary Planeswalker - Chandra (5)
+1: ~ deals 3 damage to each opponent.
-2: You may cast target |Sred instant or sorcery card from your graveyard. If that spell would be put into your graveyard this turn, exile it instead.
-8: Discard your hand, then draw seven cards. Until end of turn, you may cast spells from your hand without paying their mana costs. */

/* CARD_ID_CHANDRA_HEART_OF_FIRE	21556
Chandra, Heart of Fire	|3|R|R
Legendary Planeswalker - Chandra (5)
+1: Discard your hand, then exile the top three cards of your library. Until end of turn, you may play cards exiled this way.
+1: ~ deals 2 damage to any target.
-9: Search your graveyard and library for any number of |Sred instant and/or sorcery cards, exile them, then shuffle your library. You may cast them this turn. Add six |R. */

/* CARD_ID_CHROMATIC_ORRERY	21557
Chromatic Orrery	|7
Legendary Artifact
You may spend mana as though it were mana of any color.
|T: Add |C|C|C|C|C.
|5, |T: Draw a card for each color among permanents you control. */

/* CARD_ID_CHROME_REPLICATOR	21558
Chrome Replicator	|5
Artifact Creature - Construct 4/4
When ~ enters the battlefield, if you control two or more nonland, nontoken permanents with the same name as one another, create a 4/4 colorless Construct artifact creature token. */

/* CARD_ID_CONCLAVE_MENTOR	21559
Conclave Mentor	|G|W
Creature - Centaur Cleric 2/2
If one or more +1/+1 counters would be put on a creature you control, that many plus one +1/+1 counters are put on that creature instead.
When ~ dies, you gain life equal to its power. */

/* CARD_ID_CONSPICUOUS_SNOOP	21560
Conspicuous Snoop	|R|R
Creature - Goblin Rogue 2/2
Play with the top card of your library revealed.
You may cast Goblin spells from the top of your library.
As long as the top card of your library is a Goblin card, ~ has all activated abilities of that card. */

/* CARD_ID_CRYPT_LURKER	21561
Crypt Lurker	|3|B
Creature - Horror 3/4
When ~ enters the battlefield, you may sacrifice a creature or discard a creature card. If you do, draw a card. */

/* CARD_ID_DAYBREAK_CHARGER	21562 == 0x200445e card_vulshok_heartstoker
Daybreak Charger	|1|W
Creature - Unicorn 3/1
When ~ enters the battlefield, target creature gets +2/+0 until end of turn. */

/* CARD_ID_DEMONIC_EMBRACE	21563
Demonic Embrace	|1|B|B
Enchantment - Aura
Enchant creature
Enchanted creature gets +3/+1, has flying, and is a Demon in addition to its other types.
You may cast ~ from your graveyard by paying 3 life and discarding a card in addition to paying its other costs. */

/* CARD_ID_DIRE_FLEET_WARMONGER	21564
Dire Fleet Warmonger	|1|B|R
Creature - Orc Pirate 3/3
At the beginning of combat on your turn, you may sacrifice another creature. If you do, ~ gets +2/+2 and gains trample until end of turn. (It can deal excess combat damage to the player or planeswalker it's attacking.) */

/* CARD_ID_DISCONTINUITY	21565
Discontinuity	|3|U|U|U
Instant
As long as it's your turn, this spell costs |2|U|U less to cast.
End the turn. (Exile all spells and abilities from the stack, including this card. The player whose turn it is discards down to their maximum hand size. Damage wears off, and "this turn" and "until end of turn" effects end.) */

/* CARD_ID_DOUBLE_VISION	21566
Double Vision	|3|R|R
Enchantment
Whenever you cast your first instant or sorcery spell each turn, copy that spell. You may choose new targets for the copy. */

/* CARD_ID_DROWSING_TYRANNODON	21567
Drowsing Tyrannodon	|1|G
Creature - Dinosaur 3/3
Defender (This creature can't attack.)
As long as you control a creature with power 4 or greater, ~ can attack as though it didn't have defender. */

/* CARD_ID_ELDER_GARGAROTH	21568
Elder Gargaroth	|3|G|G
Creature - Beast 6/6
Vigilance, reach, trample
Whenever ~ attacks or blocks, choose one -
* Create a 3/3 |Sgreen Beast creature token.
* You gain 3 life.
* Draw a card. */

/* CARD_ID_ELIMINATE	21569
Eliminate	|1|B
Instant
Destroy target creature or planeswalker with converted mana cost 3 or less. */

/* CARD_ID_ENTHRALLING_HOLD	21570
Enthralling Hold	|3|U|U
Enchantment - Aura
Enchant creature
You can't choose an untapped creature as this spell's target as you cast it.
You control enchanted creature. */

/* CARD_ID_EXPERIMENTAL_OVERLOAD	21571
Experimental Overload	|2|U|R
Sorcery
Create an X/X |Sblue and |Sred Weird creature token, where X is the number of instant and sorcery cards in your graveyard. Then you may return an instant or sorcery card from your graveyard to your hand. Exile ~. */

/* CARD_ID_FALCONER_ADEPT	21572
Falconer Adept	|3|W
Creature - Human Soldier 2/3
Whenever ~ attacks, create a 1/1 |Swhite Bird creature token with flying that's tapped and attacking. */

/* CARD_ID_FELINE_SOVEREIGN	21573
Feline Sovereign	|2|G
Creature - Cat 2/3
Other Cats you control get +1/+1 and have protection from Dogs.
Whenever one or more Cats you control deal combat damage to a player, destroy up to one target artifact or enchantment that player controls. */

/* CARD_ID_FIERY_EMANCIPATION	21574
Fiery Emancipation	|3|R|R|R
Enchantment
If a source you control would deal damage to a permanent or player, it deals triple that damage to that permanent or player instead. */

/* CARD_ID_FINISHING_BLOW	21575 == 0x2007712 card_dreadbore
Finishing Blow	|4|B
Instant
Destroy target creature or planeswalker. */

/* CARD_ID_FORGOTTEN_SENTINEL	21576 == 0x200273f card_rotting_legion
Forgotten Sentinel	|4
Artifact Creature - Golem 4/3
~ enters the battlefield tapped. */

/* CARD_ID_FRANTIC_INVENTORY	21577 == 0x200ecec card_take_inventory
Frantic Inventory	|1|U
Instant
Draw a card, then draw cards equal to the number of cards named ~ in your graveyard. */

/* CARD_ID_FUNGAL_REBIRTH	21578
Fungal Rebirth	|2|G
Instant
Return target permanent card from your graveyard to your hand. If a creature died this turn, create two 1/1 |Sgreen Saproling creature tokens. */

/* CARD_ID_GADRAK_THE_CROWN_SCOURGE	21579
Gadrak, the Crown-Scourge	|2|R
Legendary Creature - Dragon 5/4
Flying
~ can't attack unless you control four or more artifacts.
At the beginning of your end step, create a Treasure token for each nontoken creature that died this turn. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_GALE_SWOOPER	21580
Gale Swooper	|3|W
Creature - Griffin 3/2
Flying
When ~ enters the battlefield, target creature gains flying until end of turn. */

/* CARD_ID_GARRUKS_GOREHORN	21581 == 0x401000 vanilla
Garruk's Gorehorn	|4|G
Creature - Beast 7/3 */

/* CARD_ID_GARRUKS_HARBINGER	21582
Garruk's Harbinger	|1|G|G
Creature - Beast 4/3
Hexproof from |Sblack
Whenever ~ deals combat damage to a player or planeswalker, look at that many cards from the top of your library. You may reveal a creature card or Garruk planeswalker card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_GARRUKS_UPRISING	21583
Garruk's Uprising	|2|G
Enchantment
When ~ enters the battlefield, if you control a creature with power 4 or greater, draw a card.
Creatures you control have trample. (They can deal excess combat damage to the player or planeswalker they're attacking.)
Whenever a creature with power 4 or greater enters the battlefield under your control, draw a card. */

/* CARD_ID_GARRUKS_WARSTEED	21584
Garruk's Warsteed	|3|G|G
Creature - Rhino 3/5
Vigilance
When ~ enters the battlefield, you may search your library and/or graveyard for a card named Garruk, Savage Herald, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

/* CARD_ID_GARRUK_SAVAGE_HERALD	21585
Garruk, Savage Herald	|4|G|G
Legendary Planeswalker - Garruk (5)
+1: Reveal the top card of your library. If it's a creature card, put it into your hand. Otherwise, put it on the bottom of your library.
-2: Target creature you control deals damage equal to its power to another target creature.
-7: Until end of turn, creatures you control gain "You may have this creature assign its combat damage as though it weren't blocked." */

/* CARD_ID_GARRUK_UNLEASHED	21586
Garruk, Unleashed	|2|G|G
Legendary Planeswalker - Garruk (4)
+1: Up to one target creature gets +3/+3 and gains trample until end of turn.
-2: Create a 3/3 |Sgreen Beast creature token. Then if an opponent controls more creatures than you, put a loyalty counter on ~.
-7: You get an emblem with "At the beginning of your end step, you may search your library for a creature card, put it onto the battlefield, then shuffle your library." */

/* CARD_ID_GARRUK_UNLEASHED_EMBLEM	21587
Garruk, Unleashed Emblem	""(null-expansion)
Emblem - Garruk
At the beginning of your end step, you may search your library for a creature card, put it onto the battlefield, then shuffle your library. */

/* CARD_ID_GHOSTLY_PILFERER	21588
Ghostly Pilferer	|1|U
Creature - Spirit Rogue 2/1
Whenever ~ becomes untapped, you may pay |2. If you do, draw a card.
Whenever an opponent casts a spell from anywhere other than their hand, draw a card.
Discard a card: ~ can't be blocked this turn. */

/* CARD_ID_GLOOM_SOWER	21589
Gloom Sower	|5|B|B
Creature - Horror 8/6
Whenever ~ becomes blocked by a creature, that creature's controller loses 2 life and you gain 2 life. */

/* CARD_ID_GNARLED_SAGE	21590
Gnarled Sage	|3|G|G
Creature - Treefolk Druid 4/4
Reach (This creature can block creatures with flying.)
As long as you've drawn two or more cards this turn, ~ gets +0/+2 and has vigilance. (Attacking doesn't cause it to tap.) */

/* CARD_ID_GOBLIN_WIZARD_TOKEN	21591
Goblin Wizard Token	""(token)
Creature - Goblin Wizard 1/1
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.) */

/* CARD_ID_GOBLIN_WIZARDRY	21592
Goblin Wizardry	|3|R
Instant
Create two 1/1 |Sred Goblin Wizard creature tokens with prowess. (Whenever you cast a noncreature spell, they get +1/+1 until end of turn.) */

/* CARD_ID_GOREMAND	21593
Goremand	|4|B|B
Creature - Demon 5/5
As an additional cost to cast this spell, sacrifice a creature.
Flying
Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
When ~ enters the battlefield, each opponent sacrifices a creature. */

/* CARD_ID_GRIFFIN_AERIE	21594
Griffin Aerie	|1|W
Enchantment
At the beginning of your end step, if you gained 3 or more life this turn, create a 2/2 |Swhite Griffin creature token with flying. */

/* CARD_ID_HAVOC_JESTER	21595
Havoc Jester	|4|R
Creature - Devil 5/5
Whenever you sacrifice a permanent, ~ deals 1 damage to any target. */

/* CARD_ID_HEARTFIRE_IMMOLATOR	21596
Heartfire Immolator	|1|R
Creature - Human Wizard 2/2
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
|R, Sacrifice ~: It deals damage equal to its power to target creature or planeswalker. */

/* CARD_ID_HELLKITE_PUNISHER	21597 == 0x200594e card_furnace_whelp
Hellkite Punisher	|5|R|R
Creature - Dragon 6/6
Flying
|R: ~ gets +1/+0 until end of turn. */

/* CARD_ID_HISTORIAN_OF_ZHALFIR	21598
Historian of Zhalfir	|2|U|U
Creature - Human Wizard 3/3
Whenever ~ attacks, if you control a Teferi planeswalker, draw a card. */

/* CARD_ID_HOBBLEFIEND	21599
Hobblefiend	|1|R
Creature - Devil 2/1
Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
|1, Sacrifice another creature: Put a +1/+1 counter on ~. */

/* CARD_ID_HOODED_BLIGHTFANG	21600
Hooded Blightfang	|2|B
Creature - Snake 1/4
Deathtouch
Whenever a creature you control with deathtouch attacks, each opponent loses 1 life and you gain 1 life.
Whenever a creature you control with deathtouch deals damage to a planeswalker, destroy that planeswalker. */

/* CARD_ID_HUNTERS_EDGE	21601
Hunter's Edge	|3|G
Sorcery
Put a +1/+1 counter on target creature you control. Then that creature deals damage equal to its power to target creature you don't control. */

/* CARD_ID_IDOL_OF_ENDURANCE	21602
Idol of Endurance	|2|W
Artifact
When ~ enters the battlefield, exile all creature cards with converted mana cost 3 or less from your graveyard until ~ leaves the battlefield.
|1|W, |T: Until end of turn, you may cast a creature spell from among the cards exiled with ~ without paying its mana cost. */

/* CARD_ID_IGNEOUS_CUR	21603 == 0x20048d2 card_feral_ridgewolf
Igneous Cur	|1|R
Creature - Elemental Dog 1/2
|1|R: ~ gets +2/+0 until end of turn. */

/* CARD_ID_INDULGING_PATRICIAN	21604
Indulging Patrician	|1|W|B
Creature - Vampire Noble 1/4
Flying
Lifelink (Damage dealt by this creature also causes you to gain that much life.)
At the beginning of your end step, if you gained 3 or more life this turn, each opponent loses 3 life. */

/* CARD_ID_INVIGORATING_SURGE	21605
Invigorating Surge	|2|G
Instant
Put a +1/+1 counter on target creature you control, then double the number of +1/+1 counters on that creature. */

/* CARD_ID_JOLRAEL_MWONVULI_RECLUSE	21606
Jolrael, Mwonvuli Recluse	|1|G
Legendary Creature - Human Druid 1/2
Whenever you draw your second card each turn, create a 2/2 |Sgreen Cat creature token.
|4|G|G: Until end of turn, creatures you control have base power and toughness X/X, where X is the number of cards in your hand. */

/* CARD_ID_KAERVEK_THE_SPITEFUL	21607
Kaervek, the Spiteful	|2|B|B
Legendary Creature - Human Warlock 3/2
Other creatures get -1/-1. */

/* CARD_ID_KEEN_GLIDEMASTER	21608
Keen Glidemaster	|1|U
Creature - Human Soldier 2/1
|2|U: Target creature gains flying until end of turn. */

/* CARD_ID_KERAL_KEEP_DISCIPLES	21609
Keral Keep Disciples	|2|R|R
Creature - Human Monk 4/3
Whenever you activate a loyalty ability of a Chandra planeswalker, ~ deals 1 damage to each opponent. */

/* CARD_ID_KINETIC_AUGUR	21610
Kinetic Augur	|3|R
Creature - Human Shaman 100/4
Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.)
~'s power is equal to the number of instant and sorcery cards in your graveyard.
When ~ enters the battlefield, discard up to two cards, then draw that many cards. */

/* CARD_ID_LEAFKIN_AVENGER	21611
Leafkin Avenger	|2|R|G
Creature - Elemental Druid 4/3
|T: Add |G for each creature with power 4 or greater you control.
|7|R: ~ deals damage equal to its power to target player or planeswalker. */

/* CARD_ID_LIBRARY_LARCENIST	21612
Library Larcenist	|2|U
Creature - Merfolk Rogue 1/2
Whenever ~ attacks, draw a card. */

/* CARD_ID_LIGHT_OF_PROMISE	21613 == 0x200b7c2 card_sunbond
Light of Promise	|2|W
Enchantment - Aura
Enchant creature
Enchanted creature has "Whenever you gain life, put that many +1/+1 counters on this creature." */

/* CARD_ID_LILIANAS_DEVOTEE	21614
Liliana's Devotee	|2|B
Creature - Human Warlock 2/3
Zombies you control get +1/+0.
At the beginning of your end step, if a creature died this turn, you may pay |1|B. If you do, create a 2/2 |Sblack Zombie creature token. */

/* CARD_ID_LILIANAS_SCORN	21615
Liliana's Scorn	|3|B|B
Sorcery
Destroy target creature. You may search your library and/or graveyard for a card named Liliana, Death Mage, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

/* CARD_ID_LILIANAS_SCROUNGER	21616
Liliana's Scrounger	|2|B
Creature - Human Wizard 3/2
At the beginning of each end step, if a creature died this turn, you may put a loyalty counter on a Liliana planeswalker you control. */

/* CARD_ID_LILIANAS_STANDARD_BEARER	21617
Liliana's Standard Bearer	|2|B
Creature - Zombie Knight 3/1
Flash
When ~ enters the battlefield, draw X cards, where X is the number of creatures that died under your control this turn. */

/* CARD_ID_LILIANAS_STEWARD	21618
Liliana's Steward	|B
Creature - Zombie 1/2
|T, Sacrifice ~: Target opponent discards a card. Activate this ability only any time you could cast a sorcery. */

/* CARD_ID_LILIANA_DEATH_MAGE	21619
Liliana, Death Mage	|4|B|B
Legendary Planeswalker - Liliana (4)
+1: Return up to one target creature card from your graveyard to your hand.
-3: Destroy target creature. Its controller loses 2 life.
-7: Target opponent loses 2 life for each creature card in their graveyard. */

/* CARD_ID_LILIANA_WAKER_OF_THE_DEAD	21620
Liliana, Waker of the Dead	|2|B|B
Legendary Planeswalker - Liliana (4)
+1: Each player discards a card. Each opponent who can't loses 3 life.
-3: Target creature gets -X/-X until end of turn, where X is the number of cards in your graveyard.
-7: You get an emblem with "At the beginning of combat on your turn, put target creature card from a graveyard onto the battlefield under your control. It gains haste." */

/* CARD_ID_LILIANA_WAKER_OF_THE_DEAD_EMBLEM	21621
Liliana, Waker of the Dead Emblem	""(null-expansion)
Emblem - Liliana
At the beginning of combat on your turn, put target creature card from a graveyard onto the battlefield under your control. It gains haste. */

/* CARD_ID_LLANOWAR_VISIONARY	21622
Llanowar Visionary	|2|G
Creature - Elf Druid 2/2
When ~ enters the battlefield, draw a card.
|T: Add |G. */

/* CARD_ID_LOFTY_DENIAL	21623
Lofty Denial	|1|U
Instant
Counter target spell unless its controller pays |1. If you control a creature with flying, counter that spell unless its controller pays |4 instead. */

/* CARD_ID_MALEFIC_SCYTHE	21624
Malefic Scythe	|1|B
Artifact - Equipment
~ enters the battlefield with a soul counter on it.
Equipped creature gets +1/+1 for each soul counter on ~.
Whenever equipped creature dies, put a soul counter on ~.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_MANGARA_THE_DIPLOMAT	21625
Mangara, the Diplomat	|3|W
Legendary Creature - Human Cleric 2/4
Lifelink
Whenever an opponent attacks with creatures, if two or more of those creatures are attacking you and/or planeswalkers you control, draw a card.
Whenever an opponent casts their second spell each turn, draw a card. */

/* CARD_ID_MASKED_BLACKGUARD	21626 == 0x20044e5 card_dross_ripper
Masked Blackguard	|1|B
Creature - Human Rogue 2/1
Flash (You may cast this spell any time you could cast an instant.)
|2|B: ~ gets +1/+1 until end of turn. */

/* CARD_ID_MAZEMIND_TOME	21627
Mazemind Tome	|2
Artifact
|T, Put a page counter on ~: Scry 1.
|2, |T, Put a page counter on ~: Draw a card.
When there are four or more page counters on ~, exile it. If you do, you gain 4 life. */

/* CARD_ID_MISCAST	21628
Miscast	|U
Instant
Counter target instant or sorcery spell unless its controller pays |3. */

/* CARD_ID_MISTRAL_SINGER	21629 == 0x200ce74 card_jeskai_windscout
Mistral Singer	|2|U
Creature - Siren 2/2
Flying
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.) */

/* CARD_ID_MYSTIC_SKYFISH	21630
Mystic Skyfish	|2|U
Creature - Fish 3/1
Whenever you draw your second card each turn, ~ gains flying until end of turn. */

/* CARD_ID_NECROMENTIA	21631
Necromentia	|1|B|B
Sorcery
Choose a card name other than a basic land card name. Search target opponent's graveyard, hand, and library for any number of cards with that name and exile them. That player shuffles their library, then creates a 2/2 |Sblack Zombie creature token for each card exiled from their hand this way. */

/* CARD_ID_NIAMBI_ESTEEMED_SPEAKER	21632
Niambi, Esteemed Speaker	|W|U
Legendary Creature - Human Cleric 2/1
Flash
When ~ enters the battlefield, you may return another target creature you control to its owner's hand. If you do, you gain life equal to that creature's converted mana cost.
|1|W|U, |T, Discard a legendary card: Draw two cards. */

/* CARD_ID_NINE_LIVES	21633
Nine Lives	|1|W|W
Enchantment
Hexproof
If a source would deal damage to you, prevent that damage and put an incarnation counter on ~.
When there are nine or more incarnation counters on ~, exile it.
When ~ leaves the battlefield, you lose the game. */

/* CARD_ID_OBSESSIVE_STITCHER	21634
Obsessive Stitcher	|1|U|B
Creature - Human Wizard 0/3
|T: Draw a card, then discard a card.
|2|U|B, |T, Sacrifice ~: Return target creature card from your graveyard to the battlefield. */

/* CARD_ID_ORNERY_DILOPHOSAUR	21635
Ornery Dilophosaur	|3|G
Creature - Dinosaur 2/2
Deathtouch (Any amount of damage this deals to a creature is enough to destroy it.)
Whenever ~ attacks, if you control a creature with power 4 or greater, ~ gets +2/+2 until end of turn. */

/* CARD_ID_PACK_LEADER	21636
Pack Leader	|1|W
Creature - Dog 2/2
Other Dogs you control get +1/+1.
Whenever ~ attacks, prevent all combat damage that would be dealt this turn to Dogs you control. */

/* CARD_ID_PEER_INTO_THE_ABYSS	21637
Peer into the Abyss	|4|B|B|B
Sorcery
Target player draws cards equal to half the number of cards in their library and loses half their life. Round up each time. */

/* CARD_ID_PESTILENT_HAZE	21638
Pestilent Haze	|1|B|B
Sorcery
Choose one -
* All creatures get -2/-2 until end of turn.
* Remove two loyalty counters from each planeswalker. */

/* CARD_ID_PREDATORY_WURM	21639
Predatory Wurm	|3|G
Creature - Wurm 4/4
Vigilance (Attacking doesn't cause this creature to tap.)
~ gets +2/+2 as long as you control a Garruk planeswalker. */

/* CARD_ID_PRIDEMALKIN	21640
Pridemalkin	|2|G
Creature - Cat 2/1
When ~ enters the battlefield, put a +1/+1 counter on target creature you control.
Each creature you control with a +1/+1 counter on it has trample. (They can deal excess combat damage to the player or planeswalker they're attacking.) */

/* CARD_ID_PRIMAL_MIGHT	21641
Primal Might	|X|G
Sorcery
Target creature you control gets +X/+X until end of turn. Then it fights up to one target creature you don't control. */

/* CARD_ID_PURSUED_WHALE	21642
Pursued Whale	|5|U|U
Creature - Whale 8/8
When ~ enters the battlefield, each opponent creates a 1/1 |Sred Pirate creature token with "This creature can't block" and "Creatures you control attack each combat if able."
Spells your opponents cast that target ~ cost |3 more to cast. */

/* CARD_ID_RADHA_HEART_OF_KELD	21643
Radha, Heart of Keld	|1|R|G
Legendary Creature - Elf Warrior 3/3
As long as it's your turn, ~ has first strike.
You may look at the top card of your library any time, and you may play lands from the top of your library.
|4|R|G: ~ gets +X/+X until end of turn, where X is the number of lands you control. */

/* CARD_ID_RAMBUNCTIOUS_MUTT	21644
Rambunctious Mutt	|3|W|W
Creature - Dog 3/4
When ~ enters the battlefield, destroy target artifact or enchantment an opponent controls. */

/* CARD_ID_READ_THE_TIDES	21645
Read the Tides	|5|U
Sorcery
Choose one -
* Draw three cards.
* Return up to two target creatures to their owners' hands. */

/* CARD_ID_RIN_AND_SERI_INSEPARABLE	21646
Rin and Seri, Inseparable	|1|R|G|W
Legendary Creature - Dog Cat 4/4
Whenever you cast a Dog spell, create a 1/1 |Sgreen Cat creature token.
Whenever you cast a Cat spell, create a 1/1 |Swhite Dog creature token.
|R|G|W, |T: ~ deals damage to any target equal to the number of Dogs you control. You gain life equal to the number of Cats you control. */

/* CARD_ID_RISE_AGAIN	21647 == 0x20095da card_breath_of_life
Rise Again	|4|B
Sorcery
Return target creature card from your graveyard to the battlefield. */

/* CARD_ID_ROAMING_GHOSTLIGHT	21648
Roaming Ghostlight	|3|U|U
Creature - Spirit 3/2
Flying
When ~ enters the battlefield, return up to one target non-Spirit creature to its owner's hand. */

/* CARD_ID_ROOKIE_MISTAKE	21649
Rookie Mistake	|U
Instant
Until end of turn, target creature gets +0/+2 and another target creature gets -2/-0. */

/* CARD_ID_ROUSING_READ	21650
Rousing Read	|2|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, draw two cards, then discard a card.
Enchanted creature gets +1/+1 and has flying. */

/* CARD_ID_RUN_AFOUL	21651
Run Afoul	|G
Instant
Target opponent sacrifices a creature with flying. */

/* CARD_ID_SABERTOOTH_MAULER	21652
Sabertooth Mauler	|3|G
Creature - Cat 3/3
At the beginning of your end step, if a creature died this turn, put a +1/+1 counter on ~ and untap it. */

/* CARD_ID_SANCTUM_OF_ALL	21653
Sanctum of All	|W|U|B|R|G
Legendary Enchantment - Shrine
At the beginning of your upkeep, you may search your library and/or graveyard for a Shrine card and put it onto the battlefield. If you search your library this way, shuffle it.
If an ability of another Shrine you control triggers while you control six or more Shrines, that ability triggers an additional time. */

/* CARD_ID_SANCTUM_OF_CALM_WATERS	21654
Sanctum of Calm Waters	|3|U
Legendary Enchantment - Shrine
At the beginning of your precombat main phase, you may draw X cards, where X is the number of Shrines you control. If you do, discard a card. */

/* CARD_ID_SANCTUM_OF_FRUITFUL_HARVEST	21655
Sanctum of Fruitful Harvest	|2|G
Legendary Enchantment - Shrine
At the beginning of your precombat main phase, add X mana of any one color, where X is the number of Shrines you control. */

/* CARD_ID_SANCTUM_OF_SHATTERED_HEIGHTS	21656
Sanctum of Shattered Heights	|2|R
Legendary Enchantment - Shrine
|1, Discard a land card or Shrine card: ~ deals X damage to target creature or planeswalker, where X is the number of Shrines you control. */

/* CARD_ID_SANCTUM_OF_STONE_FANGS	21657
Sanctum of Stone Fangs	|1|B
Legendary Enchantment - Shrine
At the beginning of your precombat main phase, each opponent loses X life and you gain X life, where X is the number of Shrines you control. */

/* CARD_ID_SANCTUM_OF_TRANQUIL_LIGHT	21658
Sanctum of Tranquil Light	|W
Legendary Enchantment - Shrine
|5|W: Tap target creature. This ability costs |1 less to activate for each Shrine you control. */

/* CARD_ID_SANGUINE_INDULGENCE	21659
Sanguine Indulgence	|3|B
Sorcery
This spell costs |3 less to cast if you've gained 3 or more life this turn.
Return up to two target creature cards from your graveyard to your hand. */

/* CARD_ID_SEASONED_HALLOWBLADE	21660
Seasoned Hallowblade	|1|W
Creature - Human Warrior 3/1
Discard a card: Tap ~. It gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_SECURE_THE_SCENE	21661
Secure the Scene	|4|W
Sorcery
Exile target nonland permanent. Its controller creates a 1/1 |Swhite Soldier creature token. */

/* CARD_ID_SEE_THE_TRUTH	21662
See the Truth	|1|U
Sorcery
Look at the top three cards of your library. Put one of those cards into your hand and the rest on the bottom of your library in any order. If this spell was cast from anywhere other than your hand, put each of those cards into your hand instead. */

/* CARD_ID_SELFLESS_SAVIOR	21663
Selfless Savior	|W
Creature - Dog 1/1
Sacrifice ~: Another target creature you control gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_SHACKLEGEIST	21664
Shacklegeist	|1|U
Creature - Spirit 2/2
Flying
~ can block only creatures with flying.
Tap two untapped Spirits you control: Tap target creature you don't control. */

/* CARD_ID_SHIPWRECK_DOWSER	21665
Shipwreck Dowser	|3|U|U
Creature - Merfolk Wizard 3/3
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
When ~ enters the battlefield, return target instant or sorcery card from your graveyard to your hand. */

/* CARD_ID_SIEGE_STRIKER	21666
Siege Striker	|2|W
Creature - Human Soldier 1/1
Double strike (This creature deals both first-strike and regular combat damage.)
Whenever ~ attacks, you may tap any number of untapped creatures you control. ~ gets +1/+1 until end of turn for each creature tapped this way. */

/* CARD_ID_SIGILED_CONTENDER	21667
Sigiled Contender	|3|W
Creature - Human Warrior 3/3
~ has lifelink as long as it has a +1/+1 counter on it. (Damage dealt by this creature also causes you to gain that much life.) */

/* CARD_ID_SILVERSMOTE_GHOUL	21668
Silversmote Ghoul	|2|B
Creature - Zombie Vampire 3/1
At the beginning of your end step, if you gained 3 or more life this turn, return ~ from your graveyard to the battlefield tapped.
|1|B, Sacrifice ~: Draw a card. */

/* CARD_ID_SKYWAY_SNIPER	21669
Skyway Sniper	|G
Creature - Elf Archer 1/2
Reach (This creature can block creatures with flying.)
|2|G: ~ deals 1 damage to target creature with flying. */

/* CARD_ID_SOUL_SEAR	21670
Soul Sear	|2|R
Instant
~ deals 5 damage to target creature or planeswalker. That permanent loses indestructible until end of turn. */

/* CARD_ID_SPARKHUNTER_MASTICORE	21671
Sparkhunter Masticore	|3
Artifact Creature - Masticore 3/4
As an additional cost to cast this spell, discard a card.
Protection from planeswalkers
|1: ~ deals 1 damage to target planeswalker.
|3: ~ gains indestructible until end of turn. */

/* CARD_ID_SPEAKER_OF_THE_HEAVENS	21672
Speaker of the Heavens	|W
Creature - Human Cleric 1/1
Vigilance, lifelink
|T: Create a 4/4 |Swhite Angel creature token with flying. Activate this ability only if you have at least 7 life more than your starting life total and only any time you could cast a sorcery. */

/* CARD_ID_SPINED_MEGALODON	21673
Spined Megalodon	|5|U|U
Creature - Shark 5/7
Hexproof (This creature can't be the target of spells or abilities your opponents control.)
Whenever ~ attacks, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_SPIRIT_OF_MALEVOLENCE	21674
Spirit of Malevolence	|1|B
Creature - Spirit 2/1
When ~ dies, each opponent loses 1 life and you gain 1 life. */

/* CARD_ID_SPOREWEB_WEAVER	21675
Sporeweb Weaver	|2|G
Creature - Spider 1/4
Reach, hexproof from |Sblue
Whenever ~ is dealt damage, you gain 1 life and create a 1/1 |Sgreen Saproling creature token. */

/* CARD_ID_STAUNCH_SHIELDMATE	21676 == 0x401000 vanilla
Staunch Shieldmate	|W
Creature - Dwarf Soldier 1/3 */

/* CARD_ID_STORM_CALLER	21677
Storm Caller	|2|R
Creature - Ogre Shaman 3/2
When ~ enters the battlefield, it deals 2 damage to each opponent. */

/* CARD_ID_STORMWING_ENTITY	21678
Stormwing Entity	|3|U|U
Creature - Elemental 3/3
This spell costs |2|U less to cast if you've cast an instant or sorcery spell this turn.
Flying
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
When ~ enters the battlefield, scry 2. */

/* CARD_ID_SUBIRA_TULZIDI_CARAVANNER	21679
Subira, Tulzidi Caravanner	|2|R
Legendary Creature - Human Shaman 2/3
Haste
|1: Another target creature with power 2 or less can't be blocked this turn.
|1|R, |T, Discard your hand: Until end of turn, whenever a creature you control with power 2 or less deals combat damage to a player, draw a card. */

/* CARD_ID_SUBLIME_EPIPHANY	21680
Sublime Epiphany	|4|U|U
Instant
Choose one or more -
* Counter target spell.
* Counter target activated or triggered ability.
* Return target nonland permanent to its owner's hand.
* Create a token that's a copy of target creature you control.
* Target player draws a card. */

/* CARD_ID_SWIFT_RESPONSE	21681 == 0x200cb6d card_assassinate
Swift Response	|1|W
Instant
Destroy target tapped creature. */

/* CARD_ID_TEFERIS_AGELESS_INSIGHT	21682
Teferi's Ageless Insight	|2|U|U
Legendary Enchantment
If you would draw a card except the first one you draw in each of your draw steps, draw two cards instead. */

/* CARD_ID_TEFERIS_PROTEGE	21683 == 0x2001bdc card_erratic_visionary
Teferi's Protege	|2|U
Creature - Human Wizard 2/3
|1|U, |T: Draw a card, then discard a card. */

/* CARD_ID_TEFERIS_TUTELAGE	21684
Teferi's Tutelage	|2|U
Enchantment
When ~ enters the battlefield, draw a card, then discard a card.
Whenever you draw a card, target opponent mills two cards. (They put the top two cards of their library into their graveyard.) */

/* CARD_ID_TEFERIS_WAVECASTER	21685
Teferi's Wavecaster	|3|U|U
Creature - Merfolk Wizard 3/3
Flash
When ~ enters the battlefield, you may search your library and/or graveyard for a card named Teferi, Timeless Voyager, reveal it, and put it into your hand. If you search your library this way, shuffle it. */

/* CARD_ID_TEFERI_MASTER_OF_TIME	21686
Teferi, Master of Time	|2|U|U
Legendary Planeswalker - Teferi (3)
You may activate loyalty abilities of ~ on any player's turn any time you could cast an instant.
+1: Draw a card, then discard a card.
-3: Target creature you don't control phases out. (Treat it and anything attached to it as though they don't exist until its controller's next turn.)
-10: Take two extra turns after this one. */

/* CARD_ID_TEFERI_TIMELESS_VOYAGER	21687
Teferi, Timeless Voyager	|4|U|U
Legendary Planeswalker - Teferi (4)
+1: Draw a card.
-3: Put target creature on top of its owner's library.
-8: Each creature target opponent controls phases out. Until the end of your next turn, they can't phase in. (Treat them and anything attached to them as though they don't exist.) */

/* CARD_ID_TEMPERED_VETERAN	21688
Tempered Veteran	|1|W
Creature - Human Knight 1/2
|W, |T: Put a +1/+1 counter on target creature with a +1/+1 counter on it.
|4|W|W, |T: Put a +1/+1 counter on target creature. */

/* CARD_ID_TERROR_OF_THE_PEAKS	21689
Terror of the Peaks	|3|R|R
Creature - Dragon 5/4
Flying
Spells your opponents cast that target ~ cost an additional 3 life to cast.
Whenever another creature enters the battlefield under your control, ~ deals damage equal to that creature's power to any target. */

/* CARD_ID_THIEVES_GUILD_ENFORCER	21690
Thieves' Guild Enforcer	|B
Creature - Human Rogue 1/1
Flash
Whenever ~ or another Rogue enters the battlefield under your control, each opponent mills two cards.
As long as an opponent has eight or more cards in their graveyard, ~ gets +2/+1 and has deathtouch. */

/* CARD_ID_TIDE_SKIMMER	21691
Tide Skimmer	|3|U
Creature - Drake 2/3
Flying
Whenever you attack with two or more creatures with flying, draw a card. */

/* CARD_ID_TOLARIAN_KRAKEN	21692
Tolarian Kraken	|4|U|U
Creature - Kraken 4/6
Whenever you draw a card, you may pay |1. When you do, you may tap or untap target creature. */

/* CARD_ID_TOME_ANIMA	21693
Tome Anima	|3|U
Creature - Spirit 3/3
~ can't be blocked as long as you've drawn two or more cards this turn. */

/* CARD_ID_TRACK_DOWN	21694
Track Down	|1|G
Sorcery
Scry 3, then reveal the top card of your library. If it's a creature or land card, draw a card. (To scry 3, look at the top three cards of your library, then put any number of them on the bottom of your library and the rest on top in any order.) */

/* CARD_ID_TRAITOROUS_GREED	21695
Traitorous Greed	|3|R
Sorcery
Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. Add two mana of any one color. (The creature can attack and |T this turn.) */

/* CARD_ID_TRANSMOGRIFY	21696
Transmogrify	|3|R
Sorcery
Exile target creature. That creature's controller reveals cards from the top of their library until they reveal a creature card. That player puts that card onto the battlefield, then shuffles the rest into their library. */

/* CARD_ID_TRUFFLESNOUT	21697
Trufflesnout	|2|G
Creature - Boar 2/2
When ~ enters the battlefield, choose one -
* Put a +1/+1 counter on ~.
* You gain 4 life. */

/* CARD_ID_TWINBLADE_ASSASSINS	21698
Twinblade Assassins	|3|B|G
Creature - Elf Assassin 5/4
At the beginning of your end step, if a creature died this turn, draw a card. */

/* CARD_ID_UNLEASH_FURY	21699
Unleash Fury	|1|R
Instant
Double the power of target creature until end of turn. */

/* CARD_ID_VALOROUS_STEED	21700
Valorous Steed	|4|W
Creature - Unicorn 3/3
Vigilance (Attacking doesn't cause this creature to tap.)
When ~ enters the battlefield, create a 2/2 |Swhite Knight creature token with vigilance. */

/* CARD_ID_VILLAGE_RITES	21701 == 0x2003ecd card_altars_reap
Village Rites	|B
Instant
As an additional cost to cast this spell, sacrifice a creature.
Draw two cards. */

/* CARD_ID_VITO_THORN_OF_THE_DUSK_ROSE	21702
Vito, Thorn of the Dusk Rose	|2|B
Legendary Creature - Vampire Cleric 1/3
Whenever you gain life, target opponent loses that much life.
|3|B|B: Creatures you control gain lifelink until end of turn. */

/* CARD_ID_VOLCANIC_SALVO	21703
Volcanic Salvo	|10|R|R
Sorcery
This spell costs |X less to cast, where X is the total power of creatures you control.
~ deals 6 damage to each of up to two target creatures and/or planeswalkers. */

/* CARD_ID_WAKER_OF_WAVES	21704
Waker of Waves	|5|U|U
Creature - Whale 7/7
Creatures your opponents control get -1/-0.
|1|U, Discard ~: Look at the top two cards of your library. Put one of them into your hand and the other into your graveyard. */

/* CARD_ID_WARDED_BATTLEMENTS	21705 == 0x200c09b card_orcish_oriflamme
Warded Battlements	|2|W
Creature - Wall 0/3
Defender (This creature can't attack.)
Attacking creatures you control get +1/+0. */

/* CARD_ID_WARDEN_OF_THE_WOODS	21706
Warden of the Woods	|4|G|G
Creature - Treefolk 5/7
Vigilance (Attacking doesn't cause this creature to tap.)
Whenever ~ becomes the target of a spell or ability an opponent controls, you may draw two cards. */

/* CARD_ID_WATCHER_OF_THE_SPHERES	21707
Watcher of the Spheres	|W|U
Creature - Bird Wizard 2/2
Flying
Creature spells with flying you cast cost |1 less to cast.
Whenever another creature with flying enters the battlefield under your control, ~ gets +1/+1 until end of turn. */

/* CARD_ID_WILDWOOD_PATROL	21708 == 0x401000 vanilla
Wildwood Patrol	|2|G
Creature - Centaur Scout 4/2
Trample (This creature can deal excess combat damage to the player or planeswalker it's attacking.) */

/* CARD_ID_WILDWOOD_SCOURGE	21709
Wildwood Scourge	|X|G
Creature - Hydra 0/0
~ enters the battlefield with X +1/+1 counters on it.
Whenever one or more +1/+1 counters are put on another non-Hydra creature you control, put a +1/+1 counter on ~. */

/* CARD_ID_WITCHS_CAULDRON	21710
Witch's Cauldron	|B
Artifact
|1|B, |T, Sacrifice a creature: You gain 1 life and draw a card. */
