#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * Please change the comment if they're enabled. */

/* CARD_ID_ABSORB_IDENTITY	22243
Absorb Identity	|1|U
Instant
Return target creature to its owner's hand. You may have Shapeshifters you control become copies of that creature until end of turn. */

/* CARD_ID_AEGAR_THE_FREEZING_FLAME	22244
Aegar, the Freezing Flame	|1|U|R
Legendary Creature - Giant Wizard 3/3
Whenever a creature or planeswalker an opponent controls is dealt excess damage, if a Giant, Wizard, or spell you controlled dealt damage to it this turn, draw a card. */

/* CARD_ID_ALPINE_MEADOW	22245 == 0x2008a13 plain_mana_producer_tapped
Alpine Meadow	""
Snow Land - |H2Mountain |H2Plains
(|T: Add |H|R or |H|W.)
~ enters the battlefield tapped. */

/* CARD_ID_ALRUNDS_EPIPHANY	22246
Alrund's Epiphany	|5|U|U
Sorcery
Create two 1/1 |Sblue Bird creature tokens with flying. Take an extra turn after this one. Exile ~.
Foretell |4|U|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_ALRUND_GOD_OF_THE_COSMOS	22247
Alrund, God of the Cosmos	|3|U|U	(modal front)
Legendary Creature - God 1/1
~ gets +1/+1 for each card in your hand and each foretold card you own in exile.
At the beginning of your end step, choose a card type, then reveal the top two cards of your library. Put all cards of the chosen type revealed this way into your hand and the rest on the bottom of your library in any order. */

/* CARD_ID_HAKKA_WHISPERING_RAVEN	22248
Hakka, Whispering Raven	|1|U	(modal back)
Legendary Creature - Bird 2/3
Flying
Whenever ~ deals combat damage to a player, return it to its owner's hand, then scry 2. */

/* CARD_ID_ARACHNOFORM	22249
Arachnoform	|1|G
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2, has reach, and is every creature type. */

/* CARD_ID_ARCTIC_TREELINE	22250 == 0x2008a13 plain_mana_producer_tapped
Arctic Treeline	""
Snow Land - |H2Forest |H2Plains
(|T: Add |H|G or |H|W.)
~ enters the battlefield tapped. */

/* CARD_ID_ARMED_AND_ARMORED	22251
Armed and Armored	|1|W
Instant
Vehicles you control become artifact creatures until end of turn. Choose a Dwarf you control. Attach any number of Equipment you control to it. */

/* CARD_ID_ARNI_BROKENBROW	22252
Arni Brokenbrow	|2|R
Legendary Creature - Human Berserker 3/3
Haste
Boast - |1: You may change ~'s base power to 1 plus the greatest power among other creatures you control until end of turn. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_ARNI_SLAYS_THE_TROLL	22253
Arni Slays the Troll	|R|G
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Target creature you control fights up to one target creature you don't control.
II - Add |R. Put two +1/+1 counters on up to one target creature you control.
III - You gain life equal to the greatest power among creatures you control. */

/* CARD_ID_ASCENDANT_SPIRIT	22254
Ascendant Spirit	|U
Snow Creature - Spirit 1/1
|I|I: ~ becomes a Spirit Warrior with base power and toughness 2/3.
|I|I|I: If ~ is a Warrior, put a flying counter on it and it becomes a Spirit Warrior Angel with base power and toughness 4/4.
|I|I|I|I: If ~ is an Angel, put two +1/+1 counters on it and it gains "Whenever this creature deals combat damage to a player, draw a card." */

/* CARD_ID_ASCENT_OF_THE_WORTHY	22255
Ascent of the Worthy	|1|W|B
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I, II - Choose a creature you control. Until your next turn, all damage that would be dealt to creatures you control is dealt to that creature instead.
III - Return target creature card from your graveyard to the battlefield with a flying counter on it. That creature is an Angel Warrior in addition to its other types. */

/* CARD_ID_AUGURY_RAVEN	22256
Augury Raven	|3|U
Creature - Bird 3/3
Flying
Foretell |1|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_AVALANCHE_CALLER	22257
Avalanche Caller	|1|U
Snow Creature - Human Wizard 1/3
|2: Target snow land you control becomes a 4/4 Elemental creature with hexproof and haste until end of turn. It's still a land. (A creature with hexproof can't be the target of spells or abilities your opponents control.) */

/* CARD_ID_AXGARD_ARMORY	22258
Axgard Armory	""
Land
~ enters the battlefield tapped.
|T: Add |W.
|1|R|R|W, |T, Sacrifice ~: Search your library for an Aura card and/or an Equipment card, reveal them, put them into your hand, then shuffle. */

/* CARD_ID_AXGARD_BRAGGART	22259
Axgard Braggart	|3|W
Creature - Dwarf Warrior 3/3
Boast - |1|W: Untap ~. Put a +1/+1 counter on it. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_AXGARD_CAVALRY	22260 == 0x2006330 card_akki_drillmaster
Axgard Cavalry	|1|R
Creature - Dwarf Berserker 2/2
|T: Target creature gains haste until end of turn. */

/* CARD_ID_BARKCHANNEL_PATHWAY	22261
Barkchannel Pathway	""	(modal front)
Land
|T: Add |G. */

/* CARD_ID_TIDECHANNEL_PATHWAY	22262
Tidechannel Pathway	""	(modal back)
Land
|T: Add |U. */

/* CARD_ID_BASALT_RAVAGER	22263
Basalt Ravager	|3|R
Creature - Giant Wizard 4/2
When ~ enters the battlefield, it deals X damage to any target, where X is the greatest number of creatures you control that have a creature type in common. */

/* CARD_ID_BATTERSHIELD_WARRIOR	22264
Battershield Warrior	|2|W
Creature - Human Warrior 2/2
Boast - |1|W: Creatures you control get +1/+1 until end of turn. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_BATTLE_MAMMOTH	22265
Battle Mammoth	|3|G|G
Creature - Elephant 6/5
Trample
Whenever a permanent you control becomes the target of a spell or ability an opponent controls, you may draw a card.
Foretell |2|G|G (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_BATTLE_FOR_BRETAGARD	22266
Battle for Bretagard	|1|G|W
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Create a 1/1 |Swhite Human Warrior creature token.
II - Create a 1/1 |Sgreen Elf Warrior creature token.
III - Choose any number of artifact tokens and/or creature tokens you control with different names. For each of them, create a token that's a copy of it. */

/* CARD_ID_BATTLE_OF_FROST_AND_FIRE	22267
Battle of Frost and Fire	|3|U|R
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - ~ deals 4 damage to each non-Giant creature and each planeswalker.
II - Scry 3.
III - Whenever you cast a spell with mana value 5 or greater this turn, draw two cards, then discard a card. */

/* CARD_ID_BATTLEFIELD_RAPTOR	22268 == 0x401000 vanilla
Battlefield Raptor	|W
Creature - Bird 1/2
Flying, first strike */

/* CARD_ID_BEARDED_AXE	22269
Bearded Axe	|2|R
Artifact - Equipment
Equipped creature gets +1/+1 for each Dwarf, Equipment, and/or Vehicle you control.
Equip |2 */

/* CARD_ID_BEHOLD_THE_MULTIVERSE	22270
Behold the Multiverse	|3|U
Instant
Scry 2, then draw two cards.
Foretell |1|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_BERG_STRIDER	22271
Berg Strider	|4|U
Snow Creature - Giant Wizard 4/4
When ~ enters the battlefield, tap target artifact or creature an opponent controls. If |I was spent to cast this spell, that permanent doesn't untap during its controller's next untap step. (|I is mana from a snow source.) */

/* CARD_ID_BESKIR_SHIELDMATE	22272
Beskir Shieldmate	|1|W
Creature - Human Warrior 2/1
When ~ dies, create a 1/1 |Swhite Human Warrior creature token. */

/* CARD_ID_BIND_THE_MONSTER	22273
Bind the Monster	|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, tap enchanted creature. It deals damage to you equal to its power.
Enchanted creature doesn't untap during its controller's untap step. */

/* CARD_ID_BINDING_THE_OLD_GODS	22274
Binding the Old Gods	|2|B|G
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Destroy target nonland permanent an opponent controls.
II - Search your library for |Ha Forest card, put it onto the battlefield tapped, then shuffle.
III - Creatures you control gain deathtouch until end of turn. */

/* CARD_ID_BIRGI_GOD_OF_STORYTELLING	22275
Birgi, God of Storytelling	|2|R	(modal front)
Legendary Creature - God 3/3
Whenever you cast a spell, add |R. Until end of turn, you don't lose this mana as steps and phases end.
Creatures you control can boast twice during each of your turns rather than once. */

/* CARD_ID_HARNFEL_HORN_OF_BOUNTY	22276
Harnfel, Horn of Bounty	|4|R	(modal back)
Legendary Artifact
Discard a card: Exile the top two cards of your library. You may play those cards this turn. */

/* CARD_ID_BLESSING_OF_FROST	22277
Blessing of Frost	|3|G
Snow Sorcery
Distribute X +1/+1 counters among any number of creatures you control, where X is the amount of |I spent to cast this spell. Then draw a card for each creature you control with power 4 or greater. */

/* CARD_ID_BLIGHTSTEP_PATHWAY	22278
Blightstep Pathway	""	(modal front)
Land
|T: Add |B. */

/* CARD_ID_SEARSTEP_PATHWAY	22279
Searstep Pathway	""	(modal back)
Land
|T: Add |R. */

/* CARD_ID_BLIZZARD_BRAWL	22280
Blizzard Brawl	|G
Snow Sorcery
Choose target creature you control and target creature you don't control. If you control three or more snow permanents, the creature you control gets +1/+0 and gains indestructible until end of turn. Then those creatures fight each other. (Each deals damage equal to its power to the other.) */

/* CARD_ID_BLOOD_ON_THE_SNOW	22281
Blood on the Snow	|4|B|B
Snow Sorcery
Choose one -
* Destroy all creatures.
* Destroy all planeswalkers.
Then return a creature or planeswalker card with mana value X or less from your graveyard to the battlefield, where X is the amount of |I spent to cast this spell. (|I is mana from a snow source.) */

/* CARD_ID_BLOODLINE_PRETENDER	22282
Bloodline Pretender	|3
Artifact Creature - Shapeshifter 2/2
Changeling (This card is every creature type.)
As ~ enters the battlefield, choose a creature type.
Whenever another creature of the chosen type enters the battlefield under your control, put a +1/+1 counter on ~. */

/* CARD_ID_BLOODSKY_BERSERKER	22283
Bloodsky Berserker	|1|B
Creature - Human Berserker 1/1
Whenever you cast your second spell each turn, put two +1/+1 counters on ~. It gains menace until end of turn. (It can't be blocked except by two or more creatures.) */

/* CARD_ID_BOREAL_OUTRIDER	22284
Boreal Outrider	|2|G
Snow Creature - Elf Warrior 3/2
Whenever you cast a creature spell, if |I of any of that spell's colors was spent to cast it, that creature enters the battlefield with an additional +1/+1 counter on it. (|I is mana from a snow source.) */

/* CARD_ID_BOUND_IN_GOLD	22285
Bound in Gold	|2|W
Enchantment - Aura
Enchant permanent
Enchanted permanent can't attack, block, or crew Vehicles, and its activated abilities can't be activated unless they're mana abilities. */

/* CARD_ID_BREAKNECK_BERSERKER	22286 == 0x200bb46 card_ambush_party
Breakneck Berserker	|2|R
Creature - Dwarf Berserker 3/2
Haste */

/* CARD_ID_BRETAGARD_STRONGHOLD	22287
Bretagard Stronghold	""
Land
~ enters the battlefield tapped.
|T: Add |G.
|G|W|W, |T, Sacrifice ~: Put a +1/+1 counter on each of up to two target creatures you control. They gain vigilance and lifelink until end of turn. Activate only as a sorcery. */

/* CARD_ID_BRINEBARROW_INTRUDER	22288 (== Faerie Duelist in Ravnica Allegiance, but that's not in)
Brinebarrow Intruder	|U
Creature - Human Rogue 1/2
Flash
When ~ enters the battlefield, target creature an opponent controls gets -2/-0 until end of turn. */

/* CARD_ID_BURNING_RUNE_DEMON	22289
Burning-Rune Demon	|4|B|B
Creature - Demon Berserker 6/6
Flying
When ~ enters the battlefield, you may search your library for exactly two cards not named ~ that have different names. If you do, reveal those cards. An opponent chooses one of them. Put the chosen card into your hand and the other into your graveyard, then shuffle. */

/* CARD_ID_CALAMITY_BEARER	22290
Calamity Bearer	|2|R|R
Creature - Giant Berserker 3/4
If a Giant source you control would deal damage to a permanent or player, it deals double that damage to that permanent or player instead. */

/* CARD_ID_CANOPY_TACTICIAN	22291
Canopy Tactician	|3|G
Creature - Elf Warrior 3/3
Other Elves you control get +1/+1.
|T: Add |G|G|G. */

/* CARD_ID_CINDERHEART_GIANT	22292
Cinderheart Giant	|5|R|R
Creature - Giant Berserker 7/6
Trample
When ~ dies, it deals 7 damage to a creature an opponent controls chosen at random. */

/* CARD_ID_CLARION_SPIRIT	22293
Clarion Spirit	|1|W
Creature - Spirit 2/2
Whenever you cast your second spell each turn, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_CLEAVING_REAPER	22294
Cleaving Reaper	|3|B|B
Creature - Angel Berserker 5/3
Flying, trample
Pay 3 life: Return ~ from your graveyard to your hand. Activate only if you had an Angel or Berserker enter the battlefield under your control this turn. */

/* CARD_ID_CODESPELL_CLERIC	22295
Codespell Cleric	|W
Creature - Human Cleric 1/1
Vigilance
When ~ enters the battlefield, if it was the second spell you cast this turn, put a +1/+1 counter on target creature. */

/* CARD_ID_COLOSSAL_PLOW	22296
Colossal Plow	|2
Artifact - Vehicle 6/3
Whenever ~ attacks, add |W|W|W and you gain 3 life. Until end of turn, you don't lose this mana as steps and phases end.
Crew 6 (Tap any number of creatures you control with total power 6 or more: This Vehicle becomes an artifact creature until end of turn.) */

/* CARD_ID_COSIMA_GOD_OF_THE_VOYAGE	22297
Cosima, God of the Voyage	|2|U	(modal front)
Legendary Creature - God 2/4
At the beginning of your upkeep, you may exile ~. If you do, it gains "Whenever a land enters the battlefield under your control, if ~ is exiled, you may put a voyage counter on it. If you don't, return ~ to the battlefield with X +1/+1 counters on it and draw X cards, where X is the number of voyage counters on it." */

/* CARD_ID_THE_OMENKEEL	22298
The Omenkeel	|1|U	(modal back)
Legendary Artifact - Vehicle 3/3
Whenever a Vehicle you control deals combat damage to a player, that player exiles that many cards from the top of their library. You may play lands from among those cards for as long as they remain exiled.
Crew 1 */

/* CARD_ID_COSMOS_CHARGER	22299
Cosmos Charger	|3|U
Creature - Horse Spirit 3/3
Flash
Flying
Foretelling cards from your hand costs |1 less and can be done on any player's turn.
Foretell |2|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_COSMOS_ELIXIR	22300
Cosmos Elixir	|4
Artifact
At the beginning of your end step, draw a card if your life total is greater than your starting life total. Otherwise, you gain 2 life. */

/* CARD_ID_CRAVEN_HULK	22301
Craven Hulk	|3|R
Creature - Giant Coward 4/4
~ can't block alone. */

/* CARD_ID_CRIPPLING_FEAR	22302
Crippling Fear	|2|B|B
Sorcery
Choose a creature type. Creatures that aren't of the chosen type get -3/-3 until end of turn. */

/* CARD_ID_CRUSH_THE_WEAK	22303
Crush the Weak	|2|R
Sorcery
~ deals 2 damage to each creature. If a creature dealt damage this way would die this turn, exile it instead.
Foretell |R (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_CYCLONE_SUMMONER	22304
Cyclone Summoner	|5|U|U
Creature - Giant Wizard 7/7
When ~ enters the battlefield, if you cast it from your hand, return all permanents to their owners' hands except for Giants, Wizards, and lands. */

/* CARD_ID_DARKBORE_PATHWAY	22305
Darkbore Pathway	""	(modal front)
Land
|T: Add |B. */

/* CARD_ID_SLITHERBORE_PATHWAY	22306
Slitherbore Pathway	""	(modal back)
Land
|T: Add |G. */

/* CARD_ID_DEATHKNELL_BERSERKER	22307
Deathknell Berserker	|1|B
Creature - Elf Berserker 2/2
When ~ dies, if its power was 3 or greater, create a 2/2 |Sblack Zombie Berserker creature token. */

/* CARD_ID_DEMON_BERSERKER	22308
Demon Berserker	""(token)
Creature - Demon Berserker 2/3
Menace */

/* CARD_ID_DEMON_BOLT	22309
Demon Bolt	|2|R
Instant
~ deals 4 damage to target creature or planeswalker.
Foretell |R (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DEMONIC_GIFTS	22310
Demonic Gifts	|1|B
Instant
Until end of turn, target creature gets +2/+0 and gains "When this creature dies, return it to the battlefield under its owner's control." */

/* CARD_ID_DEPART_THE_REALM	22311
Depart the Realm	|1|U
Instant
Return target nonland permanent to its owner's hand.
Foretell |U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DIVINE_GAMBIT	22312
Divine Gambit	|W|W
Sorcery
Exile target artifact, creature, or enchantment an opponent controls. That player may put a permanent card from their hand onto the battlefield. */

/* CARD_ID_DOGGED_PURSUIT	22313
Dogged Pursuit	|3|B
Enchantment
At the beginning of your end step, each opponent loses 1 life and you gain 1 life. */

/* CARD_ID_DOOMSKAR	22314
Doomskar	|3|W|W
Sorcery
Destroy all creatures.
Foretell |1|W|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DOOMSKAR_ORACLE	22315
Doomskar Oracle	|2|W
Creature - Human Cleric 3/2
Whenever you cast your second spell each turn, you gain 2 life.
Foretell |W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DOOMSKAR_TITAN	22316
Doomskar Titan	|4|R|R
Creature - Giant Berserker 4/4
When ~ enters the battlefield, creatures you control get +1/+0 and gain haste until end of turn.
Foretell |4|R (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DRAGONKIN_BERSERKER	22317
Dragonkin Berserker	|1|R
Creature - Human Berserker 2/2
First strike
Boast abilities you activate cost |1 less to activate for each Dragon you control.
Boast - |4|R: Create a 5/5 |Sred Dragon creature token with flying. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_DRAUGR_NECROMANCER	22318
Draugr Necromancer	|3|B
Snow Creature - Zombie Cleric 4/4
If a nontoken creature an opponent controls would die, exile that card with an ice counter on it instead.
You may cast spells from among cards in exile your opponents own with ice counters on them, and you may spend mana from snow sources as though it were mana of any color to cast those spells. */

/* CARD_ID_DRAUGR_RECRUITER	22319
Draugr Recruiter	|3|B
Creature - Zombie Cleric 3/3
Boast - |3|B: Return target creature card from your graveyard to your hand. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_DRAUGR_THOUGHT_THIEF	22320
Draugr Thought-Thief	|2|U
Creature - Zombie Rogue 3/2
When ~ enters the battlefield, look at the top card of target player's library. You may put that card into their graveyard. */

/* CARD_ID_DRAUGRS_HELM	22321
Draugr's Helm	|1|B
Artifact - Equipment
When ~ enters the battlefield, you may pay |2|B. If you do, create a 2/2 |Sblack Zombie Berserker creature token, then attach ~ to it.
Equipped creature gets +2/+2 and has menace. (It can't be blocked except by two or more creatures.)
Equip |4 */

/* CARD_ID_DREAD_RIDER	22322
Dread Rider	|5|B
Creature - Spirit Knight 3/7
|1|B, |T, Exile a creature card from your graveyard: Target opponent loses 3 life. */

/* CARD_ID_DREAM_DEVOURER	22323
Dream Devourer	|1|B
Creature - Demon Cleric 0/3
Each nonland card in your hand without foretell has foretell. Its foretell cost is equal to its mana cost reduced by |2. (During your turn, you may pay |2 and exile it from your hand face down. Cast it on a later turn for its foretell cost.)
Whenever you foretell a card, ~ gets +2/+0 until end of turn. */

/* CARD_ID_DUAL_STRIKE	22324
Dual Strike	|R|R
Instant
When you cast your next instant or sorcery spell with mana value 4 or less this turn, copy that spell. You may choose new targets for the copy.
Foretell |R (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_DUSKWIELDER	22325
Duskwielder	|B
Creature - Elf Berserker 1/2
Boast - |1: Target opponent loses 1 life and you gain 1 life. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_DWARVEN_HAMMER	22327
Dwarven Hammer	|2|R
Artifact - Equipment
When ~ enters the battlefield, you may pay |2. If you do, create a 2/1 |Sred Dwarf Berserker creature token, then attach ~ to it.
Equipped creature gets +3/+0 and has trample.
Equip |3 */

/* CARD_ID_DWARVEN_REINFORCEMENTS	22328
Dwarven Reinforcements	|3|R
Sorcery
Create two 2/1 |Sred Dwarf Berserker creature tokens.
Foretell |1|R (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_EGON_GOD_OF_DEATH	22329
Egon, God of Death	|2|B	(modal front)
Legendary Creature - God 6/6
Deathtouch
At the beginning of your upkeep, exile two cards from your graveyard. If you can't, sacrifice ~ and draw a card. */

/* CARD_ID_THRONE_OF_DEATH	22330
Throne of Death	|B	(modal back)
Legendary Artifact
At the beginning of your upkeep, mill a card.
|2|B, |T, Exile a creature card from your graveyard: Draw a card. */

/* CARD_ID_ELDERFANG_DISCIPLE	22331
Elderfang Disciple	|1|B
Creature - Elf Cleric 1/1
When ~ enters the battlefield, each opponent discards a card. */

/* CARD_ID_ELDERFANG_RITUALIST	22332
Elderfang Ritualist	|2|B
Creature - Elf Cleric 3/1
When ~ dies, return another target Elf card from your graveyard to your hand. */

/* CARD_ID_ELDERLEAF_MENTOR	22333
Elderleaf Mentor	|3|G
Creature - Elf Warrior 3/2
When ~ enters the battlefield, create a 1/1 |Sgreen Elf Warrior creature token. */

/* CARD_ID_ELVEN_AMBUSH	22334 == 0x20078de card_elvish_promenade
Elven Ambush	|3|G
Instant
Create a 1/1 |Sgreen Elf Warrior creature token for each Elf you control. */

/* CARD_ID_ELVEN_BOW	22335
Elven Bow	|G
Artifact - Equipment
When ~ enters the battlefield, you may pay |2. If you do, create a 1/1 |Sgreen Elf Warrior creature token, then attach ~ to it.
Equipped creature gets +1/+2 and has reach.
Equip |3 */

/* CARD_ID_ELVISH_WARMASTER	22336
Elvish Warmaster	|1|G
Creature - Elf Warrior 2/2
Whenever one or more other Elves enter the battlefield under your control, create a 1/1 |Sgreen Elf Warrior creature token. This ability triggers only once each turn.
|5|G|G: Elves you control get +2/+2 and gain deathtouch until end of turn. */

/* CARD_ID_ERADICATOR_VALKYRIE	22337
Eradicator Valkyrie	|2|B|B
Creature - Angel Berserker 4/3
Flying, lifelink, hexproof from planeswalkers
Boast - |1|B, Sacrifice a creature: Each opponent sacrifices a creature or planeswalker. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_ESIKAS_CHARIOT	22338
Esika's Chariot	|3|G
Legendary Artifact - Vehicle 4/4
When ~ enters the battlefield, create two 2/2 |Sgreen Cat creature tokens.
Whenever ~ attacks, create a token that's a copy of target token you control.
Crew 4 */

/* CARD_ID_ESIKA_GOD_OF_THE_TREE	22339
Esika, God of the Tree	|1|G|G	(modal front)
Legendary Creature - God 1/4
Vigilance
|T: Add one mana of any color.
Other legendary creatures you control have vigilance and "|T: Add one mana of any color." */

/* CARD_ID_THE_PRISMATIC_BRIDGE	22340
The Prismatic Bridge	|W|U|B|R|G	(modal back)
Legendary Enchantment
At the beginning of your upkeep, reveal cards from the top of your library until you reveal a creature or planeswalker card. Put that card onto the battlefield and the rest on the bottom of your library in a random order. */

/* CARD_ID_FACELESS_HAVEN	22341
Faceless Haven	""
Snow Land
|T: Add |C.
|I|I|I: ~ becomes a 4/3 creature with vigilance and all creature types until end of turn. It's still a land. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_FALL_OF_THE_IMPOSTOR	22342
Fall of the Impostor	|1|G|W
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I, II - Put a +1/+1 counter on up to one target creature.
III - Exile a creature with the greatest power among creatures target opponent controls. */

/* CARD_ID_FEARLESS_LIBERATOR	22343
Fearless Liberator	|1|R
Creature - Dwarf Berserker 2/1
Boast - |2|R: Create a 2/1 |Sred Dwarf Berserker creature token. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_FEARLESS_PUP	22344
Fearless Pup	|R
Creature - Wolf 1/1
First strike
Boast - |2|R: ~ gets +2/+0 until end of turn. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_FEED_THE_SERPENT	22345
Feed the Serpent	|2|B|B
Instant
Exile target creature or planeswalker. */

/* CARD_ID_FIRE_GIANTS_FURY	22346
Fire Giant's Fury	|1|R
Sorcery
Target Giant you control gets +2/+2 and gains trample until end of turn. Whenever it deals combat damage to a player this turn, exile that many cards from the top of your library. Until the end of your next turn, you may play those cards. */

/* CARD_ID_FIRJAS_RETRIBUTION	22347
Firja's Retribution	|1|W|W|B
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Create a 4/4 |Swhite Angel Warrior creature token with flying and vigilance.
II - Until end of turn, Angels you control gain "|T: Destroy target creature with power less than this creature's power."
III - Angels you control gain double strike until end of turn. */

/* CARD_ID_FIRJA_JUDGE_OF_VALOR	22348
Firja, Judge of Valor	|2|W|B|B
Legendary Creature - Angel Cleric 2/4
Flying, lifelink
Whenever you cast your second spell each turn, look at the top three cards of your library. Put one of them into your hand and the rest into your graveyard. */

/* CARD_ID_FORGING_THE_TYRITE_SWORD	22349
Forging the Tyrite Sword	|1|R|W
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I, II - Create a Treasure token.
III - Search your library for a card named Halvar, God of Battle or an Equipment card, reveal it, put it into your hand, then shuffle. */

/* CARD_ID_FRENZIED_RAIDER	22350
Frenzied Raider	|1|R
Creature - Demon Berserker 2/2
Whenever you activate a boast ability, put a +1/+1 counter on ~. */

/* CARD_ID_FROST_AUGUR	22351
Frost Augur	|U
Snow Creature - Human Wizard 1/2
|I, |T: Look at the top card of your library. If it's a snow card, you may reveal it and put it into your hand. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_FROST_BITE	22352
Frost Bite	|R
Snow Instant
~ deals 2 damage to target creature or planeswalker. If you control three or more snow permanents, it deals 3 damage instead. */

/* CARD_ID_FROSTPEAK_YETI	22353
Frostpeak Yeti	|3|U
Snow Creature - Yeti 3/3
|1|I: ~ can't be blocked this turn. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_FROSTPYRE_ARCANIST	22354
Frostpyre Arcanist	|4|U
Creature - Giant Wizard 2/5
This spell costs |1 less to cast if you control a Giant or a Wizard.
When ~ enters the battlefield, search your library for an instant or sorcery card with the same name as a card in your graveyard, reveal it, put it into your hand, then shuffle. */

/* CARD_ID_FUNERAL_LONGBOAT	22355
Funeral Longboat	|2
Artifact - Vehicle 3/3
Vigilance
Crew 1 (Tap any number of creatures you control with total power 1 or more: This Vehicle becomes an artifact creature until end of turn.) */

/* CARD_ID_FYNN_THE_FANGBEARER	22356
Fynn, the Fangbearer	|1|G
Legendary Creature - Human Warrior 1/3
Deathtouch
Whenever a creature you control with deathtouch deals combat damage to a player, that player gets two poison counters. (A player with ten or more poison counters loses the game.) */

/* CARD_ID_GATES_OF_ISTFELL	22357
Gates of Istfell	""
Land
~ enters the battlefield tapped.
|T: Add |W.
|2|W|U|U, |T, Sacrifice ~: You gain 2 life and draw two cards. */

/* CARD_ID_GIANT_OX	22358
Giant Ox	|1|W
Creature - Ox 0/6
~ crews Vehicles using its toughness rather than its power. */

/* CARD_ID_GIANTS_AMULET	22360
Giant's Amulet	|U
Artifact - Equipment
When ~ enters the battlefield, you may pay |3|U. If you do, create a 4/4 |Sblue Giant Wizard creature token, then attach ~ to it.
Equipped creature gets +0/+1 and has "This creature has hexproof as long as it's untapped." (It can't be the target of spells or abilities your opponents control.)
Equip |2 */

/* CARD_ID_GIANTS_GRASP	22361
Giant's Grasp	|2|U|U
Enchantment - Aura
Enchant Giant you control
When ~ enters the battlefield, gain control of target nonland permanent for as long as ~ remains on the battlefield. */

/* CARD_ID_GILDED_ASSAULT_CART	22362
Gilded Assault Cart	|1|R|R
Artifact - Vehicle 5/1
Trample
Crew 2 (Tap any number of creatures you control with total power 2 or more: This Vehicle becomes an artifact creature until end of turn.)
Sacrifice two Treasures: Return ~ from your graveyard to your hand. */

/* CARD_ID_GLACIAL_FLOODPLAIN	22363 == 0x2008a13 plain_mana_producer_tapped
Glacial Floodplain	""
Snow Land - |H2Plains |H2Island
(|T: Add |H|W or |H|U.)
~ enters the battlefield tapped. */

/* CARD_ID_GLADEWALKER_RITUALIST	22364
Gladewalker Ritualist	|2|G
Creature - Shapeshifter 3/3
Changeling (This card is every creature type.)
Whenever another creature named ~ enters the battlefield under your control, draw a card. */

/* CARD_ID_GLIMPSE_THE_COSMOS	22365
Glimpse the Cosmos	|1|U
Sorcery
Look at the top three cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order.
As long as you control a Giant, you may cast ~ from your graveyard by paying |U rather than paying its mana cost. If you cast ~ this way and it would be put into your graveyard, exile it instead. */

/* CARD_ID_GLITTERING_FROST	22366
Glittering Frost	|2|G
Snow Enchantment - Aura
Enchant land
Enchanted land is snow.
Whenever enchanted land is tapped for mana, its controller adds an additional one mana of any color. */

/* CARD_ID_GLORIOUS_PROTECTOR	22367
Glorious Protector	|2|W|W
Creature - Angel Cleric 3/4
Flash
Flying
When ~ enters the battlefield, you may exile any number of non-Angel creatures you control until ~ leaves the battlefield.
Foretell |2|W */

/* CARD_ID_GNOTTVOLD_RECLUSE	22368 == 0x401000 vanilla
Gnottvold Recluse	|2|G
Creature - Spider 4/2
Reach */

/* CARD_ID_GNOTTVOLD_SLUMBERMOUND	22369
Gnottvold Slumbermound	""
Land
~ enters the battlefield tapped.
|T: Add |R.
|3|R|G|G, |T, Sacrifice ~: Destroy target land. Create a 4/4 |Sgreen Troll Warrior creature token with trample. */

/* CARD_ID_GODS_HALL_GUARDIAN	22370
Gods' Hall Guardian	|5|W
Creature - Cat 3/6
Vigilance
Foretell |3|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_GOLDMAW_CHAMPION	22371
Goldmaw Champion	|2|W
Creature - Dwarf Warrior 2/3
Boast - |1|W: Tap target creature. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_GOLDSPAN_DRAGON	22372
Goldspan Dragon	|3|R|R
Creature - Dragon 4/4
Flying, haste
Whenever ~ attacks or becomes the target of a spell, create a Treasure token.
Treasures you control have "|T, Sacrifice this artifact: Add two mana of any one color." */

/* CARD_ID_GOLDVEIN_PICK	22373
Goldvein Pick	|2
Artifact - Equipment
Equipped creature gets +1/+1.
Whenever equipped creature deals combat damage to a player, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_GRAVEN_LORE	22374
Graven Lore	|3|U|U
Snow Instant
Scry X, where X is the amount of |I spent to cast this spell, then draw three cards. (|I is mana from a snow source.) */

/* CARD_ID_GREAT_HALL_OF_STARNHEIM	22375
Great Hall of Starnheim	""
Land
~ enters the battlefield tapped.
|T: Add |B.
|W|W|B, |T, Sacrifice ~ and a creature you control: Create a 4/4 |Swhite Angel Warrior creature token with flying and vigilance. Activate only as a sorcery. */

/* CARD_ID_GRIM_DRAUGR	22376
Grim Draugr	|2|B
Snow Creature - Zombie Berserker 3/2
|1|I: ~ gets +1/+0 and gains menace until end of turn. (It can't be blocked except by two or more creatures. |I can be paid with one mana from a snow source.) */

/* CARD_ID_GRIZZLED_OUTRIDER	22377 == 0x401000 vanilla
Grizzled Outrider	|4|G
Creature - Elf Warrior 5/5 */

/* CARD_ID_GUARDIAN_GLADEWALKER	22378
Guardian Gladewalker	|1|G
Creature - Shapeshifter 1/1
Changeling (This card is every creature type.)
When ~ enters the battlefield, put a +1/+1 counter on target creature. */

/* CARD_ID_HAGI_MOB	22379
Hagi Mob	|4|R
Creature - Troll Berserker 5/4
Boast - |1|R: ~ deals 1 damage to any target. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_HAILSTORM_VALKYRIE	22380
Hailstorm Valkyrie	|3|B
Snow Creature - Angel Wizard 2/2
Flying, trample
|I|I: ~ gets +2/+2 until end of turn. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_HALVAR_GOD_OF_BATTLE	22381
Halvar, God of Battle	|2|W|W	(modal front)
Legendary Creature - God 4/4
Creatures you control that are enchanted or equipped have double strike.
At the beginning of each combat, you may attach target Aura or Equipment attached to a creature you control to target creature you control. */

/* CARD_ID_SWORD_OF_THE_REALMS	22382
Sword of the Realms	|1|W	(modal back)
Legendary Artifact - Equipment
Equipped creature gets +2/+0 and has vigilance.
Whenever equipped creature dies, return it to its owner's hand.
Equip |1|W */

/* CARD_ID_HARALD_UNITES_THE_ELVES	22383
Harald Unites the Elves	|2|B|G
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Mill three cards. You may put an Elf or Tyvar card from your graveyard onto the battlefield.
II - Put a +1/+1 counter on each Elf you control.
III - Whenever an Elf you control attacks this turn, target creature an opponent controls gets -1/-1 until end of turn. */

/* CARD_ID_HARALD_KING_OF_SKEMFAR	22384
Harald, King of Skemfar	|1|B|G
Legendary Creature - Elf Warrior 3/2
Menace (This creature can't be blocked except by two or more creatures.)
When ~ enters the battlefield, look at the top five cards of your library. You may reveal an Elf, Warrior, or Tyvar card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_HAUNTING_VOYAGE	22385
Haunting Voyage	|4|B|B
Sorcery
Choose a creature type. Return up to two creature cards of that type from your graveyard to the battlefield. If this spell was foretold, return all creature cards of that type from your graveyard to the battlefield instead.
Foretell |5|B|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_HENGEGATE_PATHWAY	22386
Hengegate Pathway	""	(modal front)
Land
|T: Add |W. */

/* CARD_ID_MISTGATE_PATHWAY	22387
Mistgate Pathway	""	(modal back)
Land
|T: Add |U. */

/* CARD_ID_HIGHLAND_FOREST	22388 == 0x2008a13 plain_mana_producer_tapped
Highland Forest	""
Snow Land - |H2Mountain |H2Forest
(|T: Add |H|R or |H|G.)
~ enters the battlefield tapped. */

/* CARD_ID_HORIZON_SEEKER	22389
Horizon Seeker	|2|G
Creature - Human Warrior 3/2
Boast - |1|G: Search your library for a basic land card, reveal it, put it into your hand, then shuffle. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_ICE_TUNNEL	22390 == 0x2008a13 plain_mana_producer_tapped
Ice Tunnel	""
Snow Land - |H2Island |H2Swamp
(|T: Add |H|U or |H|B.)
~ enters the battlefield tapped. */

/* CARD_ID_ICEBIND_PILLAR	22391
Icebind Pillar	|2|U
Snow Artifact
|I, |T: Tap target artifact or creature. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_ICEBREAKER_KRAKEN	22392
Icebreaker Kraken	|10|U|U
Snow Creature - Kraken 8/8
This spell costs |1 less to cast for each snow land you control.
When ~ enters the battlefield, artifacts and creatures target opponent controls don't untap during that player's next untap step.
Return three snow lands you control to their owner's hand: Return ~ to its owner's hand. */

/* CARD_ID_ICEHIDE_TROLL	22393
Icehide Troll	|2|G
Snow Creature - Troll Warrior 2/3
|I|I: ~ gets +2/+0 and gains indestructible until end of turn. Tap it. (Damage and effects that say "destroy" don't destroy it. |I can be paid with one mana from a snow source.) */

/* CARD_ID_ICY_MANALITH	22394
Icy Manalith	""(token)
Snow Artifact
|T: Add one mana of any color. */

/* CARD_ID_IMMERSTURM_PREDATOR	22395
Immersturm Predator	|2|B|R
Creature - Vampire Dragon 3/3
Flying
Whenever ~ becomes tapped, exile up to one target card from a graveyard and put a +1/+1 counter on ~.
Sacrifice another creature: ~ gains indestructible until end of turn. Tap it. */

/* CARD_ID_IMMERSTURM_RAIDER	22396 == 0x2007663 card_viashino_racketeer
Immersturm Raider	|1|R
Creature - Demon Berserker 2/1
When ~ enters the battlefield, you may discard a card. If you do, draw a card. */

/* CARD_ID_IMMERSTURM_SKULLCAIRN	22397
Immersturm Skullcairn	""
Land
~ enters the battlefield tapped.
|T: Add |B.
|1|B|R|R, |T, Sacrifice ~: It deals 3 damage to target player. That player discards a card. Activate only as a sorcery. */

/* CARD_ID_IN_SEARCH_OF_GREATNESS	22398
In Search of Greatness	|G|G
Enchantment
At the beginning of your upkeep, you may cast a permanent spell from your hand with mana value equal to 1 plus the highest mana value among other permanents you control without paying its mana cost. If you don't, scry 1. */

/* CARD_ID_INFERNAL_PET	22399
Infernal Pet	|2|B
Creature - Imp 2/2
Whenever you cast your second spell each turn, put a +1/+1 counter on ~ and it gains flying until end of turn. */

/* CARD_ID_INGA_RUNE_EYES	22400
Inga Rune-Eyes	|3|U
Legendary Creature - Human Wizard 3/3
When ~ enters the battlefield, scry 3.
When ~ dies, draw three cards if three or more creatures died this turn. */

/* CARD_ID_INVASION_OF_THE_GIANTS	22401
Invasion of the Giants	|U|R
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Scry 2.
II - Draw a card. Then you may reveal a Giant card from your hand. When you do, ~ deals 2 damage to target opponent or planeswalker.
III - The next Giant spell you cast this turn costs |2 less to cast. */

/* CARD_ID_IRON_VERDICT	22402
Iron Verdict	|2|W
Instant
~ deals 5 damage to target tapped creature.
Foretell |W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_JARL_OF_THE_FORSAKEN	22403
Jarl of the Forsaken	|3|B
Creature - Zombie Cleric 3/2
Flash
When ~ enters the battlefield, destroy target creature or planeswalker an opponent controls that was dealt damage this turn.
Foretell |1|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_JASPERA_SENTINEL	22404 == 0x2001222 card_springleaf_drum
Jaspera Sentinel	|G
Creature - Elf Rogue 1/2
Reach
|T, Tap an untapped creature you control: Add one mana of any color. */

/* CARD_ID_JORN_GOD_OF_WINTER	22405
Jorn, God of Winter	|2|G	(modal front)
Legendary Snow Creature - God 3/3
Whenever ~ attacks, untap each snow permanent you control. */

/* CARD_ID_KALDRING_THE_RIMESTAFF	22406
Kaldring, the Rimestaff	|1|U|B	(modal back)
Legendary Snow Artifact
|T: You may play target snow permanent card from your graveyard this turn. If you do, it enters the battlefield tapped. */

/* CARD_ID_KARDURS_VICIOUS_RETURN	22407
Kardur's Vicious Return	|2|B|R
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - You may sacrifice a creature. When you do, ~ deals 3 damage to any target.
II - Each player discards a card.
III - Return target creature card from your graveyard to the battlefield. Put a +1/+1 counter on it. It gains haste until your next turn. */

/* CARD_ID_KARDUR_DOOMSCOURGE	22408
Kardur, Doomscourge	|2|B|R
Legendary Creature - Demon Berserker 4/3
When ~ enters the battlefield, until your next turn, creatures your opponents control attack each combat if able and attack a player other than you if able.
Whenever an attacking creature dies, each opponent loses 1 life and you gain 1 life. */

/* CARD_ID_KARFELL_HARBINGER	22409
Karfell Harbinger	|1|U
Creature - Zombie Wizard 1/3
|T: Add |U. Spend this mana only to foretell a card from your hand or cast an instant or sorcery spell. */

/* CARD_ID_KARFELL_KENNEL_MASTER	22410
Karfell Kennel-Master	|4|B
Creature - Zombie Berserker 4/4
When ~ enters the battlefield, up to two target creatures each get +1/+0 and gain indestructible until end of turn. (Damage and effects that say "destroy" don't destroy them.) */

/* CARD_ID_KAYA_THE_INEXORABLE	22411
Kaya the Inexorable	|3|W|B
Legendary Planeswalker - Kaya (5)
+1: Put a ghostform counter on up to one target nontoken creature. It gains "When this creature dies or is put into exile, return it to its owner's hand and create a 1/1 |Swhite Spirit creature token with flying."
-3: Exile target nonland permanent.
-7: You get an emblem with "At the beginning of your upkeep, you may cast a legendary spell from your hand, from your graveyard, or from among cards you own in exile without paying its mana cost." */

/* CARD_ID_KAYA_THE_INEXORABLE_EMBLEM	22412
Kaya the Inexorable Emblem	""
Emblem - Kaya
At the beginning of your upkeep, you may cast a legendary spell from your hand, from your graveyard, or from among cards you own in exile without paying its mana cost. */

/* CARD_ID_KAYAS_ONSLAUGHT	22413
Kaya's Onslaught	|2|W
Instant
Target creature gets +1/+1 and gains double strike until end of turn.
Foretell |W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_KING_HARALDS_REVENGE	22414
King Harald's Revenge	|2|G
Sorcery
Until end of turn, target creature gets +1/+1 for each creature you control and gains trample. It must be blocked this turn if able. */

/* CARD_ID_KING_NARFIS_BETRAYAL	22415
King Narfi's Betrayal	|1|U|B
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Each player mills four cards. Then you may exile a creature or planeswalker card from each graveyard.
II, III - Until end of turn, you may cast spells from among cards exiled with ~, and you may spend mana as though it were mana of any color to cast those spells. */

/* CARD_ID_KOLL_THE_FORGEMASTER	22416
Koll, the Forgemaster	|R|W
Legendary Creature - Dwarf Warrior 2/2
Whenever another nontoken creature you control dies, if it was enchanted or equipped, return it to its owner's hand.
Creature tokens you control that are enchanted or equipped get +1/+1. */

/* CARD_ID_KOLVORI_GOD_OF_KINSHIP	22417
Kolvori, God of Kinship	|2|G|G	(modal front)
Legendary Creature - God 2/4
As long as you control three or more legendary creatures, ~ gets +4/+2 and has vigilance.
|1|G, |T: Look at the top six cards of your library. You may reveal a legendary creature card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_THE_RINGHART_CREST	22418
The Ringhart Crest	|1|G	(modal back)
Legendary Artifact
As ~ enters the battlefield, choose a creature type.
|T: Add |G. Spend this mana only to cast a creature spell of the chosen type or a legendary creature spell. */

/* CARD_ID_KOMAS_FAITHFUL	22420
Koma's Faithful	|2|B
Creature - Elf Cleric 3/1
Lifelink
When ~ dies, each player mills three cards. (To mill a card, a player puts the top card of their library into their graveyard.) */

/* CARD_ID_KOMA_COSMOS_SERPENT	22421
Koma, Cosmos Serpent	|3|G|G|U|U
Legendary Creature - Serpent 6/6
This spell can't be countered.
At the beginning of each upkeep, create a 3/3 |Sblue Serpent creature token named ~'s Coil.
Sacrifice another Serpent: Choose one -
* Tap target permanent. Its activated abilities can't be activated this turn.
* ~ gains indestructible until end of turn. */

/* CARD_ID_LITTJARA_GLADE_WARDEN	22422
Littjara Glade-Warden	|3|G
Creature - Shapeshifter 3/3
Changeling (This card is every creature type.)
|2|G, |T, Exile a creature card from your graveyard: Put two +1/+1 counters on target creature. Activate only as a sorcery. */

/* CARD_ID_LITTJARA_KINSEEKERS	22423
Littjara Kinseekers	|3|U
Creature - Shapeshifter 2/4
Changeling (This card is every creature type.)
When ~ enters the battlefield, if you control three or more creatures that share a creature type, put a +1/+1 counter on ~, then scry 1. */

/* CARD_ID_LITTJARA_MIRRORLAKE	22424
Littjara Mirrorlake	""
Land
~ enters the battlefield tapped.
|T: Add |U.
|2|G|G|U, |T, Sacrifice ~: Create a token that's a copy of target creature you control, except it enters the battlefield with an additional +1/+1 counter on it. Activate only as a sorcery. */

/* CARD_ID_MAGDA_BRAZEN_OUTLAW	22425
Magda, Brazen Outlaw	|1|R
Legendary Creature - Dwarf Berserker 2/1
Other Dwarves you control get +1/+0.
Whenever a Dwarf you control becomes tapped, create a Treasure token.
Sacrifice five Treasures: Search your library for an artifact or Dragon card, put that card onto the battlefield, then shuffle. */

/* CARD_ID_MAJA_BRETAGARD_PROTECTOR	22426
Maja, Bretagard Protector	|2|G|W|W
Legendary Creature - Human Warrior 2/3
Other creatures you control get +1/+1.
Whenever a land enters the battlefield under your control, create a 1/1 |Swhite Human Warrior creature token. */

/* CARD_ID_MAMMOTH_GROWTH	22427
Mammoth Growth	|2|G
Instant
Target creature gets +4/+4 until end of turn.
Foretell |G (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_MASKED_VANDAL	22428
Masked Vandal	|1|G
Creature - Shapeshifter 1/3
Changeling (This card is every creature type.)
When ~ enters the battlefield, you may exile a creature card from your graveyard. If you do, exile target artifact or enchantment an opponent controls. */

/* CARD_ID_MASKWOOD_NEXUS	22429
Maskwood Nexus	|4
Artifact
Creatures you control are every creature type. The same is true for creature spells you control and creature cards you own that aren't on the battlefield.
|3, |T: Create a 2/2 |Sblue Shapeshifter creature token with changeling. (It is every creature type.) */

/* CARD_ID_MASTER_SKALD	22430
Master Skald	|4|W
Creature - Dwarf Warrior 4/4
When ~ enters the battlefield, you may exile a creature card from your graveyard. If you do, return target artifact or enchantment card from your graveyard to your hand. */

/* CARD_ID_MISTS_OF_LITTJARA	22431
Mists of Littjara	|1|U
Enchantment - Aura
Flash
Enchant creature or Vehicle
Enchanted creature gets -3/-0. */

/* CARD_ID_MISTWALKER	22432
Mistwalker	|2|U
Creature - Shapeshifter 1/4
Changeling (This card is every creature type.)
Flying
|1|U: ~ gets +1/-1 until end of turn. */

/* CARD_ID_MORITTE_OF_THE_FROST	22433
Moritte of the Frost	|2|G|U|U
Legendary Snow Creature - Shapeshifter 0/0
Changeling (This card is every creature type.)
You may have ~ enter the battlefield as a copy of a permanent you control, except it's legendary and snow in addition to its other types and, if it's a creature, it enters with two additional +1/+1 counters on it and has changeling. */

/* CARD_ID_MYSTIC_REFLECTION	22434
Mystic Reflection	|1|U
Instant
Choose target nonlegendary creature. The next time one or more creatures or planeswalkers enter the battlefield this turn, they enter as copies of the chosen creature.
Foretell |U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_NARFI_BETRAYER_KING	22435
Narfi, Betrayer King	|3|U|B
Legendary Snow Creature - Zombie Wizard 4/3
Other snow and Zombie creatures you control get +1/+1.
|I|I|I: Return ~ from your graveyard to the battlefield tapped. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_NIKO_ARIS	22436
Niko Aris	|X|W|U|U
Legendary Planeswalker - Niko (3)
When ~ enters the battlefield, create X Shard tokens. (They're enchantments with "|2, Sacrifice this enchantment: Scry 1, then draw a card.")
+1: Up to one target creature you control can't be blocked this turn. Whenever that creature deals damage this turn, return it to its owner's hand.
-1: ~ deals 2 damage to target tapped creature for each card you've drawn this turn.
-1: Create a Shard token. */

/* CARD_ID_NIKO_DEFIES_DESTINY	22437
Niko Defies Destiny	|1|W|U
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - You gain 2 life for each foretold card you own in exile.
II - Add |W|U. Spend this mana only to foretell cards or cast spells that have foretell.
III - Return target card with foretell from your graveyard to your hand. */

/* CARD_ID_OLD_GROWTH_TROLL	22438
Old-Growth Troll	|G|G|G
Creature - Troll Warrior 4/4
Trample
When ~ dies, if it was a creature, return it to the battlefield. It's an Aura enchantment with enchant |H2Forest you control and "Enchanted |H2Forest has '|T: Add |G|G' and '|1, |T, Sacrifice this land: Create a tapped 4/4 |Sgreen Troll Warrior creature token with trample.'" */

/* CARD_ID_OPEN_THE_OMENPATHS	22439
Open the Omenpaths	|2|R
Instant
Choose one -
* Add two mana of any one color and two mana of any other color. Spend this mana only to cast creature or enchantment spells.
* Creatures you control get +1/+0 until end of turn. */

/* CARD_ID_ORVAR_THE_ALL_FORM	22440
Orvar, the All-Form	|3|U
Legendary Creature - Shapeshifter 3/3
Changeling
Whenever you cast an instant or sorcery spell, if it targets one or more other permanents you control, create a token that's a copy of one of those permanents.
When a spell or ability an opponent controls causes you to discard this card, create a token that's a copy of target permanent. */

/* CARD_ID_PATH_TO_THE_WORLD_TREE	22441
Path to the World Tree	|1|G
Enchantment
When ~ enters the battlefield, search your library for a basic land card, reveal it, put it into your hand, then shuffle.
|2|W|U|B|R|G, Sacrifice ~: You gain 2 life and draw two cards. Target opponent loses 2 life. ~ deals 2 damage to up to one target creature. You create a 2/2 |Sgreen Bear creature token. */

/* CARD_ID_PILFERING_HAWK	22442
Pilfering Hawk	|1|U
Snow Creature - Bird 1/2
Flying
|I, |T: Draw a card, then discard a card. (|I can be paid with one mana from a snow source.) */

/* CARD_ID_POISON_THE_CUP	22443
Poison the Cup	|1|B|B
Instant
Destroy target creature. If this spell was foretold, scry 2.
Foretell |1|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_PORT_OF_KARFELL	22444
Port of Karfell	""
Land
~ enters the battlefield tapped.
|T: Add |U.
|3|U|B|B, |T, Sacrifice ~: Mill four cards, then return a creature card from your graveyard to the battlefield tapped. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_PRIEST_OF_THE_HAUNTED_EDGE	22445
Priest of the Haunted Edge	|1|B
Snow Creature - Zombie Cleric 0/4
|T, Sacrifice ~: Target creature gets -X/-X until end of turn, where X is the number of snow lands you control. Activate only as a sorcery. */

/* CARD_ID_PROVOKE_THE_TROLLS	22446
Provoke the Trolls	|3|R
Instant
~ deals 3 damage to any target. If a creature is dealt damage this way, it gets +5/+0 until end of turn. */

/* CARD_ID_PYRE_OF_HEROES	22447
Pyre of Heroes	|2
Artifact
|2, |T, Sacrifice a creature: Search your library for a creature card that shares a creature type with the sacrificed creature and has mana value equal to 1 plus that creature's mana value. Put that card onto the battlefield, then shuffle. Activate only as a sorcery. */

/* CARD_ID_QUAKEBRINGER	22448
Quakebringer	|3|R|R
Creature - Giant Berserker 5/4
Your opponents can't gain life.
At the beginning of your upkeep, ~ deals 2 damage to each opponent. This ability triggers only if ~ is on the battlefield or if ~ is in your graveyard and you control a Giant.
Foretell |2|R|R */

/* CARD_ID_RAIDERS_KARVE	22449
Raiders' Karve	|3
Artifact - Vehicle 4/4
Whenever ~ attacks, look at the top card of your library. If it's a land card, you may put it onto the battlefield tapped.
Crew 3 (Tap any number of creatures you control with total power 3 or more: This Vehicle becomes an artifact creature until end of turn.) */

/* CARD_ID_RAISE_THE_DRAUGR	22450 (== Return from Extinction from Modern Horizons, but that's not in)
Raise the Draugr	|1|B
Instant
Choose one -
* Return target creature card from your graveyard to your hand.
* Return two target creature cards that share a creature type from your graveyard to your hand. */

/* CARD_ID_RALLY_THE_RANKS	22451
Rally the Ranks	|1|W
Enchantment
As ~ enters the battlefield, choose a creature type.
Creatures you control of the chosen type get +1/+1. */

/* CARD_ID_RAMPAGE_OF_THE_VALKYRIES	22452
Rampage of the Valkyries	|3|W|B
Enchantment
When ~ enters the battlefield, create a 4/4 |Swhite Angel creature token with flying and vigilance.
Whenever an Angel you control dies, each other player sacrifices a creature. */

/* CARD_ID_RAVEN_WINGS	22453
Raven Wings	|2
Artifact - Equipment
Equipped creature gets +1/+0, has flying, and is a Bird in addition to its other types.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_RAVENFORM	22454
Ravenform	|2|U
Sorcery
Exile target artifact or creature. Its controller creates a 1/1 |Sblue Bird creature token with flying.
Foretell |U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_RAVENOUS_LINDWURM	22455 == 0x20056dd card_lone_missionary
Ravenous Lindwurm	|4|G|G
Creature - Wurm 6/6
When ~ enters the battlefield, you gain 4 life. */

/* CARD_ID_REALMWALKER	22456
Realmwalker	|2|G
Creature - Shapeshifter 2/3
Changeling (This card is every creature type.)
As ~ enters the battlefield, choose a creature type.
You may look at the top card of your library any time.
You may cast creature spells of the chosen type from the top of your library. */

/* CARD_ID_RECKLESS_CREW	22457
Reckless Crew	|3|R
Sorcery
Create X 2/1 |Sred Dwarf Berserker creature tokens, where X is the number of Vehicles you control plus the number of Equipment you control. For each of those tokens, you may attach an Equipment you control to it. */

/* CARD_ID_REFLECTIONS_OF_LITTJARA	22458
Reflections of Littjara	|4|U
Enchantment
As ~ enters the battlefield, choose a creature type.
Whenever you cast a spell of the chosen type, copy that spell. (A copy of a permanent spell becomes a token.) */

/* CARD_ID_REIDANE_GOD_OF_THE_WORTHY	22459
Reidane, God of the Worthy	|2|W	(modal front)
Legendary Creature - God 2/3
Flying, vigilance
Snow lands your opponents control enter the battlefield tapped.
Noncreature spells your opponents cast with mana value 4 or greater cost |2 more to cast. */

/* CARD_ID_VALKMIRA_PROTECTORS_SHIELD	22460
Valkmira, Protector's Shield	|3|W	(modal back)
Legendary Artifact
If a source an opponent controls would deal damage to you or a permanent you control, prevent 1 of that damage.
Whenever you or another permanent you control becomes the target of a spell or ability an opponent controls, counter that spell or ability unless its controller pays |1. */

/* CARD_ID_RENEGADE_REAPER	22461
Renegade Reaper	|2|B
Creature - Angel Berserker 2/3
Flying
When ~ enters the battlefield, mill four cards. If at least one Angel card is milled this way, you gain 4 life. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_REPLICATED_RING	22462
Replicated Ring	""(token)
Snow Artifact
|T: Add one mana of any color. */

/* CARD_ID_REPLICATING_RING	22463
Replicating Ring	|3
Snow Artifact
|T: Add one mana of any color.
At the beginning of your upkeep, put a night counter on ~. Then if it has eight or more night counters on it, remove all of them and create eight colorless snow artifact tokens named Replicated Ring with "|T: Add one mana of any color." */

/* CARD_ID_RESPLENDENT_MARSHAL	22464
Resplendent Marshal	|1|W|W
Creature - Angel Warrior 3/3
Flying
When ~ enters the battlefield or dies, you may exile another creature card from your graveyard. When you do, put a +1/+1 counter on each creature you control other than ~ that shares a creature type with the exiled card. */

/* CARD_ID_RETURN_UPON_THE_TIDE	22465
Return Upon the Tide	|4|B
Sorcery
Return target creature card from your graveyard to the battlefield. If it's an Elf, create two 1/1 |Sgreen Elf Warrior creature tokens.
Foretell |3|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_RIGHTEOUS_VALKYRIE	22466
Righteous Valkyrie	|2|W
Creature - Angel Cleric 2/4
Flying
Whenever another Angel or Cleric enters the battlefield under your control, you gain life equal to that creature's toughness.
As long as you have at least 7 life more than your starting life total, creatures you control get +2/+2. */

/* CARD_ID_RIMEWOOD_FALLS	22467 == 0x2008a13 plain_mana_producer_tapped
Rimewood Falls	""
Snow Land - |H2Forest |H2Island
(|T: Add |H|G or |H|U.)
~ enters the battlefield tapped. */

/* CARD_ID_RISE_OF_THE_DREAD_MARN	22468
Rise of the Dread Marn	|2|B
Instant
Create X 2/2 |Sblack Zombie Berserker creature tokens, where X is the number of nontoken creatures that died this turn.
Foretell |B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_ROOTLESS_YEW	22469
Rootless Yew	|3|G|G
Creature - Treefolk 5/4
When ~ dies, search your library for a creature card with power or toughness 6 or greater, reveal it, put it into your hand, then shuffle. */

/* CARD_ID_ROOTS_OF_WISDOM	22470
Roots of Wisdom	|1|G
Sorcery
Mill three cards, then return a land card or Elf card from your graveyard to your hand. If you can't, draw a card. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_RUN_ASHORE	22471
Run Ashore	|4|U|U
Instant
Choose one or both -
* The owner of target nonland permanent puts it on the top or bottom of their library.
* Return target nonland permanent to its owner's hand. */

/* CARD_ID_RUNE_OF_FLIGHT	22472
Rune of Flight	|1|U
Enchantment - Aura Rune
Enchant permanent
When ~ enters the battlefield, draw a card.
As long as enchanted permanent is a creature, it has flying.
As long as enchanted permanent is an Equipment, it has "Equipped creature has flying." */

/* CARD_ID_RUNE_OF_MIGHT	22473
Rune of Might	|1|G
Enchantment - Aura Rune
Enchant permanent
When ~ enters the battlefield, draw a card.
As long as enchanted permanent is a creature, it gets +1/+1 and has trample.
As long as enchanted permanent is an Equipment, it has "Equipped creature gets +1/+1 and has trample." */

/* CARD_ID_RUNE_OF_MORTALITY	22474
Rune of Mortality	|1|B
Enchantment - Aura Rune
Enchant permanent
When ~ enters the battlefield, draw a card.
As long as enchanted permanent is a creature, it has deathtouch.
As long as enchanted permanent is an Equipment, it has "Equipped creature has deathtouch." */

/* CARD_ID_RUNE_OF_SPEED	22475
Rune of Speed	|1|R
Enchantment - Aura Rune
Enchant permanent
When ~ enters the battlefield, draw a card.
As long as enchanted permanent is a creature, it gets +1/+0 and has haste.
As long as enchanted permanent is an Equipment, it has "Equipped creature gets +1/+0 and has haste." */

/* CARD_ID_RUNE_OF_SUSTENANCE	22476
Rune of Sustenance	|1|W
Enchantment - Aura Rune
Enchant permanent
When ~ enters the battlefield, draw a card.
As long as enchanted permanent is a creature, it has lifelink.
As long as enchanted permanent is an Equipment, it has "Equipped creature has lifelink." */

/* CARD_ID_RUNED_CROWN	22477
Runed Crown	|3
Artifact - Equipment
When ~ enters the battlefield, you may search your library, hand, and/or graveyard for a Rune card and put it onto the battlefield attached to ~. If you search your library this way, shuffle.
Equipped creature gets +1/+1.
Equip |2 */

/* CARD_ID_RUNEFORGE_CHAMPION	22478
Runeforge Champion	|2|W
Creature - Dwarf Warrior 2/3
When ~ enters the battlefield, you may search your library and/or graveyard for a Rune card, reveal it, and put it into your hand. If you search your library this way, shuffle.
You may pay |1 rather than pay the mana cost for Rune spells you cast. */

/* CARD_ID_SARULFS_PACKMATE	22479
Sarulf's Packmate	|3|G
Creature - Wolf 3/3
When ~ enters the battlefield, draw a card.
Foretell |1|G (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SARULF_REALM_EATER	22480
Sarulf, Realm Eater	|1|B|G
Legendary Creature - Wolf 3/3
Whenever a permanent an opponent controls is put into a graveyard from the battlefield, put a +1/+1 counter on ~.
At the beginning of your upkeep, if ~ has one or more +1/+1 counters on it, you may remove all of them. If you do, exile each other nonland permanent with mana value less than or equal to the number of counters removed this way. */

/* CARD_ID_SAW_IT_COMING	22481
Saw It Coming	|1|U|U
Instant
Counter target spell.
Foretell |1|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SCORN_EFFIGY	22482
Scorn Effigy	|3
Artifact Creature - Scarecrow 2/3
Foretell |0 (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SCULPTOR_OF_WINTER	22483
Sculptor of Winter	|1|G
Snow Creature - Elf Rogue 2/2
|T: Untap target snow land. */

/* CARD_ID_SEARCH_FOR_GLORY	22484
Search for Glory	|2|W
Snow Sorcery
Search your library for a snow permanent card, a legendary card, or a Saga card, reveal it, put it into your hand, then shuffle. You gain 1 life for each |I spent to cast this spell. (|I is mana from a snow source.) */

/* CARD_ID_SEIZE_THE_SPOILS	22485
Seize the Spoils	|2|R
Sorcery
As an additional cost to cast this spell, discard a card.
Draw two cards and create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_SHACKLES_OF_TREACHERY	22486
Shackles of Treachery	|2|R
Sorcery
Gain control of target creature until end of turn. Untap that creature. Until end of turn, it gains haste and "Whenever this creature deals damage, destroy target Equipment attached to it." */

/* CARD_ID_SHARD	22487
Shard	""(token)
Enchantment - Shard
|2, Sacrifice this enchantment: Scry 1, then draw a card. */

/* CARD_ID_SHEPHERD_OF_THE_COSMOS	22488
Shepherd of the Cosmos	|4|W|W
Creature - Angel Warrior 3/3
Flying
When ~ enters the battlefield, return target permanent card with mana value 2 or less from your graveyard to the battlefield.
Foretell |3|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SHIMMERDRIFT_VALE	22489 == 0x2002f73 card_coldsteel_heart
Shimmerdrift Vale	""
Snow Land
~ enters the battlefield tapped.
As ~ enters the battlefield, choose a color.
|T: Add one mana of the chosen color. */

/* CARD_ID_SHOWDOWN_OF_THE_SKALDS	22490
Showdown of the Skalds	|2|R|W
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Exile the top four cards of your library. Until the end of your next turn, you may play those cards.
II, III - Whenever you cast a spell this turn, put a +1/+1 counter on target creature you control. */

/* CARD_ID_SIGRID_GOD_FAVORED	22491
Sigrid, God-Favored	|1|W|W
Legendary Creature - Human Warrior 2/2
Flash
First strike, protection from God creatures
When ~ enters the battlefield, exile up to one target attacking or blocking creature until ~ leaves the battlefield. */

/* CARD_ID_SKEMFAR_AVENGER	22492
Skemfar Avenger	|1|B
Creature - Elf Berserker 3/1
Whenever another nontoken Elf or Berserker you control dies, you draw a card and you lose 1 life. */

/* CARD_ID_SKEMFAR_ELDERHALL	22493
Skemfar Elderhall	""
Land
~ enters the battlefield tapped.
|T: Add |G.
|2|B|B|G, |T, Sacrifice ~: Up to one target creature you don't control gets -2/-2 until end of turn. Create two 1/1 |Sgreen Elf Warrior creature tokens. Activate only as a sorcery. */

/* CARD_ID_SKEMFAR_SHADOWSAGE	22494
Skemfar Shadowsage	|3|B
Creature - Elf Cleric 2/5
When ~ enters the battlefield, choose one -
* Each opponent loses X life, where X is the greatest number of creatures you control that have a creature type in common.
* You gain X life, where X is the greatest number of creatures you control that have a creature type in common. */

/* CARD_ID_SKULL_RAID	22495
Skull Raid	|3|B
Sorcery
Target opponent discards two cards. If fewer than two cards were discarded this way, you draw cards equal to the difference.
Foretell |1|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SMASHING_SUCCESS	22496
Smashing Success	|3|R
Instant
Destroy target artifact or land. If an artifact is destroyed this way, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_SNAKESKIN_VEIL	22497
Snakeskin Veil	|G
Instant
Put a +1/+1 counter on target creature you control. It gains hexproof until end of turn. */

/* CARD_ID_SNOWFIELD_SINKHOLE	22498 == 0x2008a13 plain_mana_producer_tapped
Snowfield Sinkhole	""
Snow Land - |H2Plains |H2Swamp
(|T: Add |H|W or |H|B.)
~ enters the battlefield tapped. */

/* CARD_ID_SPECTRAL_STEEL	22499
Spectral Steel	|1|W
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2.
|1|W, Exile ~ from your graveyard: Return another target Aura or Equipment card from your graveyard to your hand. */

/* CARD_ID_SPIRIT_OF_THE_ALDERGARD	22500
Spirit of the Aldergard	|3|G
Snow Creature - Bear Spirit 0/4
When ~ enters the battlefield, search your library for a snow land card, reveal it, put it into your hand, then shuffle.
~ gets +1/+0 for each other snow permanent you control. */

/* CARD_ID_SQUASH	22501
Squash	|4|R
Instant
This spell costs |3 less to cast if you control a Giant.
~ deals 6 damage to target creature or planeswalker. */

/* CARD_ID_STALWART_VALKYRIE	22502
Stalwart Valkyrie	|3|W
Creature - Angel Warrior 3/2
You may pay |1|W and exile a creature card from your graveyard rather than pay this spell's mana cost.
Flying */

/* CARD_ID_STARNHEIM_ASPIRANT	22503
Starnheim Aspirant	|2|W
Creature - Human Cleric 2/2
Angel spells you cast cost |2 less to cast. */

/* CARD_ID_STARNHEIM_COURSER	22504
Starnheim Courser	|2|W
Creature - Pegasus 2/2
Flying
Artifact and enchantment spells you cast cost |1 less to cast. */

/* CARD_ID_STARNHEIM_UNLEASHED	22505
Starnheim Unleashed	|2|W|W
Sorcery
Create a 4/4 |Swhite Angel Warrior creature token with flying and vigilance. If this spell was foretold, create X of those tokens instead.
Foretell |X|X|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_STORY_SEEKER	22506 == 0x200415c card_child_of_night
Story Seeker	|1|W
Creature - Dwarf Cleric 2/2
Lifelink */

/* CARD_ID_STRUGGLE_FOR_SKEMFAR	22507
Struggle for Skemfar	|3|G
Sorcery
Put a +1/+1 counter on target creature you control. Then that creature fights up to one target creature you don't control. (Each deals damage equal to its power to the other.)
Foretell |G (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SULFUROUS_MIRE	22508 == 0x2008a13 plain_mana_producer_tapped
Sulfurous Mire	""
Snow Land - |H2Swamp |H2Mountain
(|T: Add |H|B or |H|R.)
~ enters the battlefield tapped. */

/* CARD_ID_SURTLAND_ELEMENTALIST	22509
Surtland Elementalist	|5|U|U
Creature - Giant Wizard 8/8
As an additional cost to cast this spell, reveal a Giant card from your hand or pay |2.
Whenever ~ attacks, you may cast an instant or sorcery spell from your hand without paying its mana cost. */

/* CARD_ID_SURTLAND_FLINGER	22510
Surtland Flinger	|3|R|R
Creature - Giant Berserker 4/6
Whenever ~ attacks, you may sacrifice another creature. When you do, ~ deals damage equal to the sacrificed creature's power to any target. If the sacrificed creature was a Giant, ~ deals twice that much damage instead. */

/* CARD_ID_SURTLAND_FROSTPYRE	22511
Surtland Frostpyre	""
Land
~ enters the battlefield tapped.
|T: Add |R.
|2|U|U|R, |T, Sacrifice ~: Scry 2. ~ deals 2 damage to each creature. Activate only as a sorcery. */

/* CARD_ID_SVELLA_ICE_SHAPER	22512
Svella, Ice Shaper	|1|R|G
Legendary Snow Creature - Troll Warrior 2/4
|3, |T: Create a colorless snow artifact token named Icy Manalith with "|T: Add one mana of any color."
|6|R|G, |T: Look at the top four cards of your library. You may cast a spell from among them without paying its mana cost. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_TERGRIDS_SHADOW	22513
Tergrid's Shadow	|3|B|B
Instant
Each player sacrifices two creatures.
Foretell |2|B|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_TERGRID_GOD_OF_FRIGHT	22514
Tergrid, God of Fright	|3|B|B	(modal front)
Legendary Creature - God 4/5
Menace
Whenever an opponent sacrifices a nontoken permanent or discards a permanent card, you may put that card from a graveyard onto the battlefield under your control. */

/* CARD_ID_TERGRIDS_LANTERN	22515
Tergrid's Lantern	|3|B	(modal back)
Legendary Artifact
|T: Target player loses 3 life unless they sacrifice a nonland permanent or discard a card.
|3|B: Untap ~. */

/* CARD_ID_THE_BEARS_OF_LITTJARA	22516
The Bears of Littjara	|1|G|U
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Create a 2/2 |Sblue Shapeshifter creature token with changeling.
II - Any number of target Shapeshifter creatures you control have base power and toughness 4/4.
III - Choose up to one target creature or planeswalker. Each creature with power 4 or greater you control deals damage equal to its power to that permanent. */

/* CARD_ID_THE_BLOODSKY_MASSACRE	22517
The Bloodsky Massacre	|1|B|R
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Create a 2/3 |Sred Demon Berserker creature token with menace.
II - Whenever a Berserker attacks this turn, you draw a card and you lose 1 life.
III - Add |R for each Berserker you control. Until end of turn, you don't lose this mana as steps and phases end. */

/* CARD_ID_THE_RAVENS_WARNING	22518
The Raven's Warning	|1|W|U
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Create a 1/1 |Sblue Bird creature token with flying. You gain 2 life.
II - Whenever one or more creatures you control with flying deal combat damage to a player this turn, look at that player's hand and draw a card.
III - You may put a card you own from outside the game on top of your library. */

/* CARD_ID_THE_THREE_SEASONS	22519
The Three Seasons	|G|U
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Mill three cards.
II - Return up to two target snow permanent cards from your graveyard to your hand.
III - Choose three cards in each graveyard. Their owners shuffle those cards into their libraries. */

/* CARD_ID_THE_TRICKSTER_GODS_HEIST	22520
The Trickster-God's Heist	|2|U|B
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - You may exchange control of two target creatures.
II - You may exchange control of two target nonbasic, noncreature permanents that share a card type.
III - Target player loses 3 life and you gain 3 life. */

/* CARD_ID_THE_WORLD_TREE	22521
The World Tree	""
Land
~ enters the battlefield tapped.
|T: Add |G.
As long as you control six or more lands, lands you control have "|T: Add one mana of any color."
|W|W|U|U|B|B|R|R|G|G, |T, Sacrifice ~: Search your library for any number of God cards, put them onto the battlefield, then shuffle. */

/* CARD_ID_THORNMANTLE_STRIKER	22522
Thornmantle Striker	|4|B
Creature - Elf Rogue 4/3
When ~ enters the battlefield, choose one -
* Remove X counters from target permanent, where X is the number of Elves you control.
* Target creature an opponent controls gets -X/-X until end of turn, where X is the number of Elves you control. */

/* CARD_ID_TIBALTS_TRICKERY	22523
Tibalt's Trickery	|1|R
Instant
Counter target spell. Choose 1, 2, or 3 at random. Its controller mills that many cards, then exiles cards from the top of their library until they exile a nonland card with a different name than that spell. They may cast that card without paying its mana cost. Then they put the exiled cards on the bottom of their library in a random order. */

/* CARD_ID_TIBALT_COSMIC_IMPOSTOR_EMBLEM	22524
Tibalt, Cosmic Impostor Emblem	""
Emblem - Tibalt
You may play cards exiled with Tibalt, Cosmic Impostor, and you may spend mana as though it were mana of any color to cast those spells. */

/* CARD_ID_TORALF_GOD_OF_FURY	22525
Toralf, God of Fury	|2|R|R	(modal front)
Legendary Creature - God 5/4
Trample
Whenever a creature or planeswalker an opponent controls is dealt excess noncombat damage, ~ deals damage equal to the excess to any target other than that permanent. */

/* CARD_ID_TORALFS_HAMMER	22526
Toralf's Hammer	|1|R	(modal back)
Legendary Artifact - Equipment
Equipped creature has "|1|R, |T, Unattach ~: It deals 3 damage to any target. Return ~ to its owner's hand."
Equipped creature gets +3/+0 as long as it's legendary.
Equip |1|R */

/* CARD_ID_TORMENTORS_HELM	22527
Tormentor's Helm	|R
Artifact - Equipment
Equipped creature gets +1/+1.
Whenever equipped creature becomes blocked, it deals 1 damage to defending player.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_TOSKI_BEARER_OF_SECRETS	22528
Toski, Bearer of Secrets	|3|G
Legendary Creature - Squirrel 1/1
This spell can't be countered.
Indestructible
~ attacks each combat if able.
Whenever a creature you control deals combat damage to a player, draw a card. */

/* CARD_ID_TUNDRA_FUMAROLE	22530
Tundra Fumarole	|1|R|R
Snow Sorcery
~ deals 4 damage to target creature or planeswalker. Add |C for each |I spent to cast this spell. Until end of turn, you don't lose this mana as steps and phases end. (|I is mana from a snow source.) */

/* CARD_ID_TUSKERI_FIREWALKER	22531
Tuskeri Firewalker	|2|R
Creature - Human Berserker 3/2
Boast - |1: Exile the top card of your library. You may play that card this turn. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_TYRITE_SANCTUM	22532
Tyrite Sanctum	""
Land
|T: Add |C.
|2, |T: Target legendary creature becomes a God in addition to its other types. Put a +1/+1 counter on it.
|4, |T, Sacrifice ~: Put an indestructible counter on target God. */

/* CARD_ID_TYVAR_KELL	22533
Tyvar Kell	|2|G|G
Legendary Planeswalker - Tyvar (3)
Elves you control have "|T: Add |B."
+1: Put a +1/+1 counter on up to one target Elf. Untap it. It gains deathtouch until end of turn.
0: Create a 1/1 |Sgreen Elf Warrior creature token.
-6: You get an emblem with "Whenever you cast an Elf spell, it gains haste until end of turn and you draw two cards." */

/* CARD_ID_TYVAR_KELL_EMBLEM	22534
Tyvar Kell Emblem	""
Emblem - Tyvar
Whenever you cast an Elf spell, it gains haste until end of turn and you draw two cards. */

/* CARD_ID_UNDERSEA_INVADER	22535 == 0x200273f card_rotting_legion
Undersea Invader	|4|U|U
Creature - Giant Rogue 5/6
Flash
~ enters the battlefield tapped. */

/* CARD_ID_USHER_OF_THE_FALLEN	22536
Usher of the Fallen	|W
Creature - Spirit Warrior 2/1
Boast - |1|W: Create a 1/1 |Swhite Human Warrior creature token. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_VALKI_GOD_OF_LIES	22537
Valki, God of Lies	|1|B	(modal front)
Legendary Creature - God 2/1
When ~ enters the battlefield, each opponent reveals their hand. For each opponent, exile a creature card they revealed this way until ~ leaves the battlefield.
|X: Choose a creature card exiled with ~ with mana value X. ~ becomes a copy of that card. */

/* CARD_ID_TIBALT_COSMIC_IMPOSTOR	22538
Tibalt, Cosmic Impostor	|5|B|R	(modal back)
Legendary Planeswalker - Tibalt (5)
As ~ enters the battlefield, you get an emblem with "You may play cards exiled with ~, and you may spend mana as though it were mana of any color to cast those spells."
+2: Exile the top card of each player's library.
-3: Exile target artifact or creature.
-8: Exile all graveyards. Add |R|R|R. */

/* CARD_ID_VALKYRIE_HARBINGER	22539
Valkyrie Harbinger	|4|W|W
Creature - Angel Cleric 4/5
Flying, lifelink
At the beginning of each end step, if you gained 4 or more life this turn, create a 4/4 |Swhite Angel creature token with flying and vigilance. */

/* CARD_ID_VALKYRIES_SWORD	22540
Valkyrie's Sword	|1|W
Artifact - Equipment
When ~ enters the battlefield, you may pay |4|W. If you do, create a 4/4 |Swhite Angel Warrior creature token with flying and vigilance, then attach ~ to it.
Equipped creature gets +2/+1.
Equip |3 */

/* CARD_ID_VALOR_OF_THE_WORTHY	22541
Valor of the Worthy	|W
Enchantment - Aura
Enchant creature
Enchanted creature gets +1/+1.
When enchanted creature leaves the battlefield, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_VARRAGOTH_BLOODSKY_SIRE	22542
Varragoth, Bloodsky Sire	|2|B
Legendary Creature - Demon Rogue 2/3
Deathtouch
Boast - |1|B: Target player searches their library for a card, then shuffles and puts that card on top. (Activate only if this creature attacked this turn and only once each turn.) */

/* CARD_ID_VAULT_ROBBER	22543
Vault Robber	|1|R
Creature - Dwarf Rogue 1/3
|1, |T, Exile a creature card from your graveyard: Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_VEGA_THE_WATCHER	22544
Vega, the Watcher	|1|W|U
Legendary Creature - Bird Spirit 2/2
Flying
Whenever you cast a spell from anywhere other than your hand, draw a card. */

/* CARD_ID_VENGEFUL_REAPER	22545
Vengeful Reaper	|3|B
Creature - Angel Cleric 2/3
Flying, deathtouch, haste
Foretell |1|B (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_VOLATILE_FJORD	22546 == 0x2008a13 plain_mana_producer_tapped
Volatile Fjord	""
Snow Land - |H2Island |H2Mountain
(|T: Add |H|U or |H|R.)
~ enters the battlefield tapped. */

/* CARD_ID_VORINCLEX_MONSTROUS_RAIDER	22547
Vorinclex, Monstrous Raider	|4|G|G
Legendary Creature - Phyrexian Praetor 6/6
Trample, haste
If you would put one or more counters on a permanent or player, put twice that many of each of those kinds of counters on that permanent or player instead.
If an opponent would put one or more counters on a permanent or player, they put half that many of each of those kinds of counters on that permanent or player instead, rounded down. */

/* CARD_ID_WAKING_THE_TROLLS	22548
Waking the Trolls	|4|R|G
Enchantment - Saga
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I - Destroy target land.
II - Put target land card from a graveyard onto the battlefield under your control.
III - Choose target opponent. If they control fewer lands than you, create a number of 4/4 |Sgreen Troll Warrior creature tokens with trample equal to the difference. */

/* CARD_ID_WARCHANTER_SKALD	22549
Warchanter Skald	|2|W
Creature - Dwarf Cleric 2/3
Whenever ~ becomes tapped, if it's enchanted or equipped, create a 2/1 |Sred Dwarf Berserker creature token. */

/* CARD_ID_WARHORN_BLAST	22550
Warhorn Blast	|4|W
Instant
Creatures you control get +2/+1 until end of turn.
Foretell |2|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_WEATHERED_RUNESTONE	22551
Weathered Runestone	|2
Artifact
Nonland permanent cards in graveyards and libraries can't enter the battlefield.
Players can't cast spells from graveyards or libraries. */

/* CARD_ID_WEIGH_DOWN	22552
Weigh Down	|B
Sorcery
As an additional cost to cast this spell, exile a creature card from your graveyard.
Target creature gets -3/-3 until end of turn. */

/* CARD_ID_WINGS_OF_THE_COSMOS	22553
Wings of the Cosmos	|W
Instant
Target creature gets +1/+3 and gains flying until end of turn. Untap it. */

/* CARD_ID_WITHERCROWN	22554
Withercrown	|1|B
Enchantment - Aura
Enchant creature
Enchanted creature has base power 0 and has "At the beginning of your upkeep, you lose 1 life unless you sacrifice this creature." */

/* CARD_ID_WOODLAND_CHASM	22555 == 0x2008a13 plain_mana_producer_tapped
Woodland Chasm	""
Snow Land - |H2Swamp |H2Forest
(|T: Add |H|B or |H|G.)
~ enters the battlefield tapped. */

/* CARD_ID_YOUTHFUL_VALKYRIE	22556
Youthful Valkyrie	|1|W
Creature - Angel 1/3
Flying
Whenever another Angel enters the battlefield under your control, put a +1/+1 counter on ~. */

/**********************
 * Kaldheim Commander *
 **********************/

/* CARD_ID_BOUNTY_OF_SKEMFAR	22558
Bounty of Skemfar	|2|G
Sorcery
Reveal the top six cards of your library. You may put a land card from among them onto the battlefield tapped and an Elf card from among them into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_COSMIC_INTERVENTION	22559
Cosmic Intervention	|3|W
Instant
If a permanent you control would be put into a graveyard from the battlefield this turn, exile it instead. Return it to the battlefield under its owner's control at the beginning of the next end step.
Foretell |1|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_CROWN_OF_SKEMFAR	22560
Crown of Skemfar	|2|G|G
Enchantment - Aura
Enchant creature
Enchanted creature gets +1/+1 for each Elf you control and has reach.
|2|G: Return ~ from your graveyard to your hand. */

/* CARD_ID_ELDERFANG_VENOM	22561
Elderfang Venom	|2|B|G
Enchantment
Attacking Elves you control have deathtouch.
Whenever an Elf you control dies, each opponent loses 1 life and you gain 1 life. */

/* CARD_ID_ETHEREAL_VALKYRIE	22562
Ethereal Valkyrie	|4|W|U
Creature - Spirit Angel 4/4
Flying
Whenever ~ enters the battlefield or attacks, draw a card, then exile a card from your hand face down. It becomes foretold. Its foretell cost is its mana cost reduced by |2. (On a later turn, you may cast it for its foretell cost, even if this creature has left the battlefield.) */

/* CARD_ID_HERO_OF_BRETAGARD	22563
Hero of Bretagard	|2|W
Creature - Human Warrior 1/1
Whenever one or more cards are put into exile from your hand or a spell or ability you control exiles one or more permanents from the battlefield, put that many +1/+1 counters on ~.
As long as ~ has five or more counters on it, it has flying and is an Angel in addition to its other types.
As long as ~ has ten or more counters on it, it has indestructible and is a God in addition to its other types. */

/* CARD_ID_LATHRIL_BLADE_OF_THE_ELVES	22564
Lathril, Blade of the Elves	|2|B|G
Legendary Creature - Elf Noble 2/3
Menace
Whenever ~ deals combat damage to a player, create that many 1/1 |Sgreen Elf Warrior creature tokens.
|T, Tap ten untapped Elves you control: Each opponent loses 10 life and you gain 10 life. */

/* CARD_ID_PACT_OF_THE_SERPENT	22565
Pact of the Serpent	|1|B|B
Sorcery
Choose a creature type. Target player draws X cards and loses X life, where X is the number of creatures they control of the chosen type. */

/* CARD_ID_RANAR_THE_EVER_WATCHFUL	22566
Ranar the Ever-Watchful	|2|W|U
Legendary Creature - Spirit Warrior 2/3
Flying, vigilance
The first card you foretell each turn costs |0 to foretell.
Whenever one or more cards are put into exile from your hand or a spell or ability you control exiles one or more permanents from the battlefield, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_RUTHLESS_WINNOWER	22567
Ruthless Winnower	|3|B|B
Creature - Elf Rogue 4/4
At the beginning of each player's upkeep, that player sacrifices a non-Elf creature. */

/* CARD_ID_SAGE_OF_THE_BEYOND	22568
Sage of the Beyond	|5|U|U
Creature - Spirit Giant 5/5
Flying
Spells you cast from anywhere other than your hand cost |2 less to cast.
Foretell |4|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_SERPENTS_SOUL_JAR	22569
Serpent's Soul-Jar	|2|B
Artifact
Whenever an Elf you control dies, exile it.
|T, Pay 2 life: Until end of turn, you may cast a creature spell from among cards exiled with ~. */

/* CARD_ID_SPECTRAL_DELUGE	22570
Spectral Deluge	|4|U|U
Sorcery
Return each creature your opponents control with toughness X or less to its owner's hand, where X is the number of |H1Islands you control.
Foretell |1|U|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_STOIC_FARMER	22571
Stoic Farmer	|3|W
Creature - Dwarf Peasant 3/3
When ~ enters the battlefield, search your library for a basic |H2Plains card and reveal it. If an opponent controls more lands than you, put it onto the battlefield tapped. Otherwise put it into your hand. Then shuffle.
Foretell |1|W (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_TALES_OF_THE_ANCESTORS	22572
Tales of the Ancestors	|3|U
Sorcery
Each player with fewer cards in hand than the player with the most cards in hand draws cards equal to the difference.
Foretell |1|U (During your turn, you may pay |2 and exile this card from your hand face down. Cast it on a later turn for its foretell cost.) */

/* CARD_ID_WOLVERINE_RIDERS	22573
Wolverine Riders	|4|G|G
Creature - Elf Warrior 4/4
At the beginning of each upkeep, create a 1/1 |Sgreen Elf Warrior creature token.
Whenever another Elf enters the battlefield under your control, you gain life equal to its toughness. */
