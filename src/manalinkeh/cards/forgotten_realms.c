#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * Please change the comment if they're enabled. */

/* CARD_ID_2_MACE	23213 == 0x200ee3b card_cultists_staff
+2 Mace	|1|W
Artifact - Equipment
Equipped creature gets +2/+2.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_ABERRANT_MIND_SORCERER	23214
Aberrant Mind Sorcerer	|4|U
Creature - Human Elf Shaman 3/4
Psionic Spells - When ~ enters the battlefield, choose target instant or sorcery card in your graveyard, then roll a d20.
1-9 | You may put that card on top of your library.
10-20 | Return that card to your hand. */

/* CARD_ID_ACERERAK_THE_ARCHLICH	23215
Acererak the Archlich	|2|B
Legendary Creature - Zombie Wizard 5/5
When ~ enters the battlefield, if you haven't completed Tomb of Annihilation, return ~ to its owner's hand and venture into the dungeon.
Whenever ~ attacks, for each opponent, you create a 2/2 |Sblack Zombie creature token unless that player sacrifices a creature. */

/* CARD_ID_ADULT_GOLD_DRAGON	23216 == 0x200778f card_rakdos_ragemutt
Adult Gold Dragon	|3|R|W
Creature - Dragon 4/3
Flying, lifelink, haste */

/* CARD_ID_AIR_CULT_ELEMENTAL	23217
Air-Cult Elemental	|4|U|U
Creature - Elemental 2/5
Flying
Whirlwind - When ~ enters the battlefield, return up to one other target creature to its owner's hand. */

/* CARD_ID_ARBOREA_PEGASUS	23218
Arborea Pegasus	|3|W
Creature - Pegasus 2/3
Flying
When ~ enters the battlefield, target creature gets +1/+1 and gains flying until end of turn. */

/* CARD_ID_ARCANE_INVESTIGATOR	23219
Arcane Investigator	|1|U
Creature - Elf Wizard 2/1
Search the Room - |5|U: Roll a d20.
1-9 | Draw a card.
10-20 | Look at the top three cards of your library. Put one of them into your hand and the rest on the bottom of your library in any order. */

/* CARD_ID_ARMORY_VETERAN	23220
Armory Veteran	|1|R
Creature - Orc Warrior 2/2
As long as ~ is equipped, it has menace. (It can't be blocked except by two or more creatures.) */

/* CARD_ID_ASMODEUS_THE_ARCHFIEND	23221
Asmodeus the Archfiend	|4|B|B
Legendary Creature - Devil God 6/6
Binding Contract - If you would draw a card, exile the top card of your library face down instead.
|B|B|B: Draw seven cards.
|B: Return all cards exiled with ~ to their owner's hand and you lose that much life. */

/* CARD_ID_BALEFUL_BEHOLDER	23222
Baleful Beholder	|4|B|B
Creature - Beholder 6/5
When ~ enters the battlefield, choose one -
* Antimagic Cone - Each opponent sacrifices an enchantment.
* Fear Ray - Creatures you control gain menace until end of turn. (A creature with menace can't be blocked except by two or more creatures.) */

/* CARD_ID_BAR_THE_GATE	23223
Bar the Gate	|2|U
Instant
Counter target creature or planeswalker spell. Venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_BARBARIAN_CLASS	23224
Barbarian Class	|R
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
If you would roll one or more dice, instead roll that many dice plus one and ignore the lowest roll.
|1|R: Level 2
Whenever you roll one or more dice, target creature you control gets +2/+0 and gains menace until end of turn.
|2|R: Level 3
Creatures you control have haste. */

/* CARD_ID_BARD_CLASS	23225
Bard Class	|R|G
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
Legendary creatures you control enter the battlefield with an additional +1/+1 counter on them.
|R|G: Level 2
Legendary spells you cast cost |R|G less to cast. This effect reduces only the amount of colored mana you pay.
|3|R|G: Level 3
Whenever you cast a legendary spell, exile the top two cards of your library. You may play them this turn. */

/* CARD_ID_BARROWIN_OF_CLAN_UNDURR	23226
Barrowin of Clan Undurr	|2|W|B
Legendary Creature - Dwarf Cleric 3/3
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
Whenever ~ attacks, return up to one creature card with mana value 3 or less from your graveyard to the battlefield if you've completed a dungeon. */

/* CARD_ID_BATTLE_CRY_GOBLIN	23227
Battle Cry Goblin	|1|R
Creature - Goblin 2/2
|1|R: Goblins you control get +1/+0 and gain haste until end of turn.
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, create a 1/1 |Sred Goblin creature token that's tapped and attacking. */

/* CARD_ID_BLACK_DRAGON	23228
Black Dragon	|5|B|B
Creature - Dragon 4/4
Flying
Acid Breath - When ~ enters the battlefield, target creature an opponent controls gets -3/-3 until end of turn. */

/* CARD_ID_BLINK_DOG	23229
Blink Dog	|2|W
Creature - Dog 1/1
Double strike
Teleport - |3|W: ~ phases out. (Treat it and anything attached to it as though they don't exist until your next turn.) */

/* CARD_ID_BLUE_DRAGON	23230
Blue Dragon	|5|U|U
Creature - Dragon 5/5
Flying
Lightning Breath - When ~ enters the battlefield, until your next turn, target creature an opponent controls gets -3/-0, up to one other target creature gets -2/-0, and up to one other target creature gets -1/-0. */

/* CARD_ID_BOO	23231
Boo	""(token)
Legendary Creature - Hamster 1/1
Trample, haste */

/* CARD_ID_BOOTS_OF_SPEED	23232 (== Crystal Slipper from Throne of Eldraine, but that's not in)
Boots of Speed	|R
Artifact - Equipment
Equipped creature gets +1/+0 and has haste.
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_BRAZEN_DWARF	23233
Brazen Dwarf	|1|R
Creature - Dwarf Shaman 1/3
Whenever you roll one or more dice, ~ deals 1 damage to each opponent. */

/* CARD_ID_BRUENOR_BATTLEHAMMER	23234
Bruenor Battlehammer	|2|R|W
Legendary Creature - Dwarf Warrior 5/3
Each creature you control gets +2/+0 for each Equipment attached to it.
You may pay |0 rather than pay the equip cost of the first equip ability you activate each turn. */

/* CARD_ID_BULETTE	23235
Bulette	|3|G
Creature - Beast 3/3
At the beginning of your end step, if a creature died this turn, put a +1/+1 counter on ~. */

/* CARD_ID_BULLS_STRENGTH	23236
Bull's Strength	|1|G
Instant
Target creature gets +2/+2 and gains trample until end of turn. Untap it. */

/* CARD_ID_BURNING_HANDS	23237
Burning Hands	|1|R
Instant
~ deals 2 damage to target creature or planeswalker. If that permanent is |Sgreen, ~ deals 6 damage instead. */

/* CARD_ID_CAVE_OF_THE_FROST_DRAGON	23238
Cave of the Frost Dragon	""
Land
If you control two or more other lands, ~ enters the battlefield tapped.
|T: Add |W.
|4|W: ~ becomes a 3/4 |Swhite Dragon creature with flying until end of turn. It's still a land. */

/* CARD_ID_CELESTIAL_UNICORN	23239 == 0x20025a5 card_ajanis_pridemate
Celestial Unicorn	|2|W
Creature - Unicorn 3/2
Whenever you gain life, put a +1/+1 counter on ~. */

/* CARD_ID_CHAOS_CHANNELER	23240
Chaos Channeler	|2|R|R
Creature - Human Shaman 4/3
Wild Magic Surge - Whenever ~ attacks, roll a d20.
1-9 | Exile the top card of your library. You may play it this turn.
10-19 | Exile the top two cards of your library. You may play them this turn.
20 | Exile the top three cards of your library. You may play them this turn. */

/* CARD_ID_CHECK_FOR_TRAPS	23241
Check for Traps	|1|B
Sorcery
Target opponent reveals their hand. You choose a nonland card from it. Exile that card. If an instant card or a card with flash is exiled this way, they lose 1 life. Otherwise, you lose 1 life. */

/* CARD_ID_CHOOSE_YOUR_WEAPON	23242
Choose Your Weapon	|2|G
Instant
Choose one -
* Two-Weapon Fighting - Double target creature's power and toughness until end of turn.
* Archery - This spell deals 5 damage to target creature with flying. */

/* CARD_ID_CIRCLE_OF_DREAMS_DRUID	23243
Circle of Dreams Druid	|G|G|G
Creature - Elf Druid 2/1
|T: Add |G for each creature you control. */

/* CARD_ID_CIRCLE_OF_THE_MOON_DRUID	23244
Circle of the Moon Druid	|2|G
Creature - Human Elf Druid 2/4
Bear Form - As long as it's your turn, ~ is a Bear with base power and toughness 4/2. (It loses all other creature types.) */

/* CARD_ID_CLATTERING_SKELETONS	23245
Clattering Skeletons	|3|B
Creature - Skeleton 4/3
When ~ dies, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_CLERIC_CLASS	23246
Cleric Class	|W
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
If you would gain life, you gain that much life plus 1 instead.
|3|W: Level 2
Whenever you gain life, put a +1/+1 counter on target creature you control.
|4|W: Level 3
When this Class becomes level 3, return target creature card from your graveyard to the battlefield. You gain life equal to its toughness. */

/* CARD_ID_CLEVER_CONJURER	23247
Clever Conjurer	|2|U
Creature - Gnome Wizard 2/3
Mage Hand - |T: Untap target permanent not named ~. Activate only as a sorcery. */

/* CARD_ID_CLOISTER_GARGOYLE	23248
Cloister Gargoyle	|2|W
Artifact Creature - Gargoyle 0/4
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
As long as you've completed a dungeon, ~ gets +3/+0 and has flying. */

/* CARD_ID_COMPELLED_DUEL	23249
Compelled Duel	|1|G
Sorcery
Target creature gets +3/+3 until end of turn and must be blocked this turn if able. */

/* CARD_ID_CONTACT_OTHER_PLANE	23250
Contact Other Plane	|3|U
Instant
Roll a d20.
1-9 | Draw two cards.
10-19 | Scry 2, then draw two cards.
20 | Scry 3, then draw three cards. */

/* CARD_ID_CRITICAL_HIT	23251
Critical Hit	|1|R
Instant
Target creature gains double strike until end of turn.
When you roll a natural 20, return ~ from your graveyard to your hand. (A natural 20 is a roll that displays 20 on the die.) */

/* CARD_ID_DANCING_SWORD	23252
Dancing Sword	|1|W
Artifact - Equipment
Equipped creature gets +2/+1.
When equipped creature dies, you may have ~ become a 2/1 Construct artifact creature with flying and ward |1. If you do, it isn't an Equipment.
Equip |1 */

/* CARD_ID_DAWNBRINGER_CLERIC	23253
Dawnbringer Cleric	|1|W
Creature - Human Cleric 1/3
When ~ enters the battlefield, choose one -
* Cure Wounds - You gain 2 life.
* Dispel Magic - Destroy target enchantment.
* Gentle Repose - Exile target card from a graveyard. */

/* CARD_ID_DEADLY_DISPUTE	23254
Deadly Dispute	|1|B
Instant
As an additional cost to cast this spell, sacrifice an artifact or creature.
Draw two cards and create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_DEATH_PRIEST_OF_MYRKUL	23255
Death-Priest of Myrkul	|2|B|B
Creature - Tiefling Cleric 2/2
Skeletons, Vampires, and Zombies you control get +1/+1.
At the beginning of your end step, if a creature died this turn, you may pay |1. If you do, create a 1/1 |Sblack Skeleton creature token. */

/* CARD_ID_DELINA_WILD_MAGE	23256
Delina, Wild Mage	|3|R
Legendary Creature - Elf Shaman 3/2
Whenever ~ attacks, choose target creature you control, then roll a d20.
1-14 | Create a tapped and attacking token that's a copy of that creature, except it's not legendary and it has "Exile this creature at end of combat."
15-20 | Create one of those tokens. You may roll again. */

/* CARD_ID_DELVERS_TORCH	23257
Delver's Torch	|1|W
Artifact - Equipment
Equipped creature gets +1/+1.
Whenever equipped creature attacks, venture into the dungeon. (Enter the first room or advance to the next room.)
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_DEMILICH	23258
Demilich	|U|U|U|U
Creature - Skeleton Wizard 4/3
This spell costs |U less to cast for each instant and sorcery spell you've cast this turn.
Whenever ~ attacks, exile up to one target instant or sorcery card from your graveyard. Copy it. You may cast the copy.
You may cast ~ from your graveyard by exiling four instant and/or sorcery cards from your graveyard in addition to paying its other costs. */

/* CARD_ID_DEMOGORGONS_CLUTCHES	23259
Demogorgon's Clutches	|2|B
Sorcery
Target opponent discards two cards, mills two cards, and loses 2 life. (To mill a card, a player puts the top card of their library into their graveyard.) */

/* CARD_ID_DEN_OF_THE_BUGBEAR	23260
Den of the Bugbear	""
Land
If you control two or more other lands, ~ enters the battlefield tapped.
|T: Add |R.
|3|R: Until end of turn, ~ becomes a 3/2 |Sred Goblin creature with "Whenever this creature attacks, create a 1/1 |Sred Goblin creature token that's tapped and attacking." It's still a land. */

/* CARD_ID_DEVOTED_PALADIN	23261 == 0x200f86d card_dawnfeather_eagle
Devoted Paladin	|4|W
Creature - Orc Knight 4/4
Beacon of Hope - When ~ enters the battlefield, creatures you control get +1/+1 and gain vigilance until end of turn. */

/* CARD_ID_DEVOUR_INTELLECT	23262
Devour Intellect	|B
Sorcery
Target opponent discards a card. If mana from a Treasure was spent to cast this spell, instead that player reveals their hand, you choose a nonland card from it, then that player discards that card. */

/* CARD_ID_DIRE_WOLF_PROWLER	23263
Dire Wolf Prowler	|2|G
Creature - Wolf 2/2
|1|G: ~ gets +2/+2 and gains haste until end of turn. Activate only once each turn. */

/* CARD_ID_DISPLACER_BEAST	23264
Displacer Beast	|2|U
Creature - Cat Beast 3/2
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
Displacement - |3|U: Return ~ to its owner's hand. */

/* CARD_ID_DIVINE_SMITE	23265
Divine Smite	|1|W
Instant
Target creature or planeswalker an opponent controls phases out. If that permanent is |Sblack, exile it instead. (If it phases out, treat it and anything attached to it as though they don't exist until its controller's next turn.) */

/* CARD_ID_DJINNI_WINDSEER	23266
Djinni Windseer	|3|U
Creature - Djinn 3/3
Flying
When ~ enters the battlefield, roll a d20.
1-9 | Scry 1.
10-19 | Scry 2.
20 | Scry 3. */

/* CARD_ID_DOG_ILLUSION	23267
Dog Illusion	""(token)
Creature - Dog Illusion 100/100
This creature's power and toughness are each equal to twice the number of cards in your hand. */

/* CARD_ID_DRAGON_TURTLE	23268
Dragon Turtle	|1|U|U
Creature - Dragon Turtle 3/5
Flash
Drag Below - When ~ enters the battlefield, tap it and up to one target creature an opponent controls. They don't untap during their controllers' next untap steps. */

/* CARD_ID_DRAGONS_DISCIPLE	23269
Dragon's Disciple	|1|W
Creature - Human Monk 1/3
As ~ enters the battlefield, you may reveal a Dragon card from your hand. If you do or if you control a Dragon, ~ enters the battlefield with a +1/+1 counter on it.
Dragons you control have ward |1. (Whenever a Dragon you control becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.) */

/* CARD_ID_DRAGONS_FIRE	23270
Dragon's Fire	|1|R
Instant
As an additional cost to cast this spell, you may reveal a Dragon card from your hand or choose a Dragon you control.
~ deals 3 damage to target creature or planeswalker. If you revealed a Dragon card or chose a Dragon as you cast this spell, ~ deals damage equal to the power of that card or creature instead. */

/* CARD_ID_DRIDER	23271
Drider	|4|B
Creature - Elf Spider 4/3
Reach
Whenever ~ deals combat damage to a player, create a 2/1 |Sblack Spider creature token with menace and reach. */

/* CARD_ID_DRIZZT_DOURDEN	23272
Drizzt Do'Urden	|3|G|W
Legendary Creature - Elf Ranger 3/3
Double strike
When ~ enters the battlefield, create Guenhwyvar, a legendary 4/1 |Sgreen Cat creature token with trample.
Whenever a creature dies, if it had power greater than ~'s power, put a number of +1/+1 counters on ~ equal to the difference. */

/* CARD_ID_DRUID_CLASS	23273
Druid Class	|1|G
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
Whenever a land enters the battlefield under your control, you gain 1 life.
|2|G: Level 2
You may play an additional land on each of your turns.
|4|G: Level 3
When this Class becomes level 3, target land you control becomes a creature with haste and "This creature's power and toughness are each equal to the number of lands you control." It's still a land. */

/* CARD_ID_DUELING_RAPIER	23274
Dueling Rapier	|R
Artifact - Equipment
Flash
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +2/+0.
Equip |4 (|4: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_DUNGEON_CRAWLER	23275
Dungeon Crawler	|B
Creature - Zombie 2/1
~ enters the battlefield tapped.
Whenever you complete a dungeon, you may return ~ from your graveyard to your hand. */

/* CARD_ID_DUNGEON_DESCENT	23276
Dungeon Descent	""
Land
~ enters the battlefield tapped.
|T: Add |C.
|4, |T, Tap an untapped legendary creature you control: Venture into the dungeon. Activate only as a sorcery. (Enter the first room or advance to the next room.) */

/* CARD_ID_DUNGEON_MAP	23277
Dungeon Map	|3
Artifact
|T: Add |C.
|3, |T: Venture into the dungeon. Activate only as a sorcery. (Enter the first room or advance to the next room.) */

/* CARD_ID_DUNGEON_OF_THE_MAD_MAGE	23278
Dungeon of the Mad Mage	""
Dungeon
Yawning Portal - You gain 1 life. (Leads to: Dungeon Level)
Dungeon Level - Scry 1. (Leads to: Goblin Bazaar, Twisted Caverns)
Goblin Bazaar - Create a Treasure token. (Leads to: Lost Level)
Twisted Caverns - Target creature can't attack until your next turn. (Leads to: Lost Level)
Lost Level - Scry 2. (Leads to: Runestone Caverns, Muiral's Graveyard)
Runestone Caverns - Exile the top two cards of your library. You may play them. (Leads to: Deep Mines)
Muiral's Graveyard - Create two 1/1 |Sblack Skeleton creature tokens. (Leads to: Deep Mines)
Deep Mines - Scry 3. (Leads to: Mad Wizard's Lair)
Mad Wizard's Lair - Draw three cards and reveal them. You may cast one of them without paying its mana cost. */

/* CARD_ID_DWARFHOLD_CHAMPION	23279
Dwarfhold Champion	|1|W
Creature - Dwarf Warrior 3/1
As long as ~ is equipped, it gets +0/+2. */

/* CARD_ID_EARTH_CULT_ELEMENTAL	23280
Earth-Cult Elemental	|4|R|R
Creature - Elemental 6/6
Siege Monster - When ~ enters the battlefield, roll a d20.
1-9 | Each player sacrifices a permanent.
10-19 | Each opponent sacrifices a permanent.
20 | Each opponent sacrifices two permanents. */

/* CARD_ID_EBONDEATH_DRACOLICH	23281
Ebondeath, Dracolich	|2|B|B
Legendary Creature - Zombie Dragon 5/2
Flash
Flying
~ enters the battlefield tapped.
You may cast ~ from your graveyard if a creature not named ~ died this turn. */

/* CARD_ID_ECCENTRIC_APPRENTICE	23282
Eccentric Apprentice	|2|U
Creature - Tiefling Wizard 2/2
Flying
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
At the beginning of combat on your turn, if you've completed a dungeon, up to one target creature becomes a Bird with base power and toughness 1/1 and flying until end of turn. */

/* CARD_ID_ELLYWICK_TUMBLESTRUM	23283
Ellywick Tumblestrum	|2|G|G
Legendary Planeswalker - Ellywick (4)
+1: Venture into the dungeon. (Enter the first room or advance to the next room.)
-2: Look at the top six cards of your library. You may reveal a creature card from among them and put it into your hand. If it's legendary, you gain 3 life. Put the rest on the bottom of your library in a random order.
-7: You get an emblem with "Creatures you control have trample and haste and get +2/+2 for each differently named dungeon you've completed." */

/* CARD_ID_ELLYWICK_TUMBLESTRUM_EMBLEM	23284
Ellywick Tumblestrum Emblem	""
Emblem - Ellywick
Creatures you control have trample and haste and get +2/+2 for each differently named dungeon you've completed. */

/* CARD_ID_ELTURGARD_RANGER	23285 (== Ferocious Pup from Core Set 2020, but that's not in)
Elturgard Ranger	|4|G
Creature - Human Elf Ranger 4/1
Reach
When ~ enters the battlefield, create a 2/2 |Sgreen Wolf creature token. */

/* CARD_ID_EYE_OF_VECNA	23286
Eye of Vecna	|2
Legendary Artifact
When ~ enters the battlefield, you draw a card and you lose 2 life.
At the beginning of your upkeep, you may pay |2. If you do, you draw a card and you lose 2 life. */

/* CARD_ID_EYES_OF_THE_BEHOLDER	23287
Eyes of the Beholder	|4|B|B
Instant
Target creature gets -11/-11 until end of turn. */

/* CARD_ID_FARIDEHS_FIREBALL	23289
Farideh's Fireball	|3|R|R
Instant
~ deals 5 damage to target creature or planeswalker. Roll a d20.
1-9 | ~ deals 2 damage to each player.
10-20 | ~ deals 2 damage to each opponent. */

/* CARD_ID_FARIDEH_DEVILS_CHOSEN	23290
Farideh, Devil's Chosen	|2|U|R
Legendary Creature - Tiefling Warlock 3/3
Dark One's Own Luck - Whenever you roll one or more dice, ~ gains flying and menace until end of turn. If any of those results was 10 or higher, draw a card. */

/* CARD_ID_FATES_REVERSAL	23291
Fates' Reversal	|1|B
Sorcery
Return up to one target creature card from your graveyard to your hand. Venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_FEIGN_DEATH	23292
Feign Death	|B
Instant
Until end of turn, target creature gains "When this creature dies, return it to the battlefield tapped under its owner's control with a +1/+1 counter on it." */

/* CARD_ID_FEYWILD_TRICKSTER	23293
Feywild Trickster	|2|U
Creature - Gnome Warlock 2/2
Whenever you roll one or more dice, create a 1/1 |Sblue Faerie Dragon creature token with flying. */

/* CARD_ID_FIFTY_FEET_OF_ROPE	23294
Fifty Feet of Rope	|1
Artifact
Climb Over - |T: Target Wall can't block this turn.
Tie Up - |3, |T: Target creature doesn't untap during its controller's next untap step.
Rappel Down - |4, |T: Venture into the dungeon. Activate only as a sorcery. (Enter the first room or advance to the next room.) */

/* CARD_ID_FIGHTER_CLASS	23295
Fighter Class	|R|W
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
When ~ enters the battlefield, search your library for an Equipment card, reveal it, put it into your hand, then shuffle.
|1|R|W: Level 2
Equip abilities you activate cost |2 less to activate.
|3|R|W: Level 3
Whenever a creature you control attacks, up to one target creature blocks it this combat if able. */

/* CARD_ID_FIND_THE_PATH	23296
Find the Path	|2|G
Enchantment - Aura
Enchant land
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
Enchanted land has "|T: Add |G|G." */

/* CARD_ID_FLAMESKULL	23297
Flameskull	|1|R|R
Creature - Skeleton 3/1
Flying
~ can't block.
Rejuvenation - When ~ dies, exile it. If you do, exile the top card of your library. Until the end of your next turn, you may play one of those cards. (If you cast ~ this way, you can't play the other card, and vice versa.) */

/* CARD_ID_FLUMPH	23298
Flumph	|1|W
Creature - Jellyfish 0/4
Defender, flying
Whenever ~ is dealt damage, you and target opponent each draw a card. */

/* CARD_ID_FLY	23299
Fly	|U
Enchantment - Aura
Enchant creature
Enchanted creature has flying and "Whenever this creature deals combat damage to a player, venture into the dungeon." (Enter the first room or advance to the next room.) */

/* CARD_ID_FORSWORN_PALADIN	23300
Forsworn Paladin	|B
Creature - Human Knight 1/1
Menace
|1|B, |T, Pay 1 life: Create a Treasure token.
|2|B: Target creature gets +2/+0 until end of turn. If mana from a Treasure was spent to activate this ability, that creature also gains deathtouch until end of turn. */

/* CARD_ID_FROGHEMOTH	23301
Froghemoth	|3|G|G
Creature - Frog Horror 4/4
Trample, haste
Whenever ~ deals combat damage to a player, exile up to that many target cards from their graveyard. Put a +1/+1 counter on ~ for each creature card exiled this way. You gain 1 life for each noncreature card exiled this way. */

/* CARD_ID_GELATINOUS_CUBE	23302
Gelatinous Cube	|2|B|B
Creature - Ooze 4/3
Engulf - When ~ enters the battlefield, exile target non-Ooze creature an opponent controls until ~ leaves the battlefield.
Dissolve - |X|B: Put target creature card with mana value X exiled with ~ into its owner's graveyard. */

/* CARD_ID_GLOOM_STALKER	23303
Gloom Stalker	|2|W
Creature - Dwarf Ranger 2/3
As long as you've completed a dungeon, ~ has double strike. */

/* CARD_ID_GNOLL_HUNTER	23304
Gnoll Hunter	|1|G
Creature - Gnoll 2/2
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, put a +1/+1 counter on ~. */

/* CARD_ID_GOBLIN_JAVELINEER	23305
Goblin Javelineer	|R
Creature - Goblin Warrior 1/1
Haste
Whenever ~ becomes blocked, it deals 1 damage to target creature blocking it. */

/* CARD_ID_GOBLIN_MORNINGSTAR	23306
Goblin Morningstar	|1|R
Artifact - Equipment
Equipped creature gets +1/+0 and has trample.
Equip |1|R
When ~ enters the battlefield, roll a d20.
1-9 | Create a 1/1 |Sred Goblin creature token.
10-20 | Create a 1/1 |Sred Goblin creature token, then attach ~ to it. */

/* CARD_ID_GRAND_MASTER_OF_FLOWERS	23307
Grand Master of Flowers	|2|W|W
Legendary Planeswalker - Bahamut (3)
As long as ~ has seven or more loyalty counters on him, he's a 7/7 Dragon God creature with flying and indestructible.
+1: Target creature without first strike, double strike, or vigilance can't attack or block until your next turn.
+1: Search your library and/or graveyard for a card named Monk of the Open Hand, reveal it, and put it into your hand. If you search your library this way, shuffle. */

/* CARD_ID_GRAZILAXX_ILLITHID_SCHOLAR	23308
Grazilaxx, Illithid Scholar	|1|U|U
Legendary Creature - Horror 3/2
Whenever a creature you control becomes blocked, you may return it to its owner's hand.
Whenever one or more creatures you control deal combat damage to a player, draw a card. */

/* CARD_ID_GREATAXE	23309
Greataxe	|1
Artifact - Equipment
Equipped creature gets +4/+0.
Equip |5 (|5: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_GREEN_DRAGON	23310
Green Dragon	|4|G|G
Creature - Dragon 4/4
Flying
Poison Breath - When ~ enters the battlefield, until end of turn, whenever a creature an opponent controls is dealt damage, destroy it. */

/* CARD_ID_GRETCHEN_TITCHWILLOW	23311
Gretchen Titchwillow	|G|U
Legendary Creature - Halfling Druid 0/4
|2|G|U: Draw a card. You may put a land card from your hand onto the battlefield. */

/* CARD_ID_GRIM_BOUNTY	23312
Grim Bounty	|2|B|B
Sorcery
Destroy target creature or planeswalker. Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_GRIM_WANDERER	23313
Grim Wanderer	|1|B
Creature - Goblin Warlock 5/3
Flash
Tragic Backstory - Cast this spell only if a creature died this turn. */

/* CARD_ID_GUARDIAN_OF_FAITH	23314
Guardian of Faith	|1|W|W
Creature - Spirit Knight 3/2
Flash
Vigilance
When ~ enters the battlefield, any number of other target creatures you control phase out. (Treat them and anything attached to them as though they don't exist until their controller's next turn.) */

/* CARD_ID_GUENHWYVAR	23315
Guenhwyvar	""(token)
Legendary Creature - Cat 4/1
Trample */

/* CARD_ID_GUILD_THIEF	23316
Guild Thief	|1|U
Creature - Orc Rogue 1/1
Whenever ~ deals combat damage to a player, put a +1/+1 counter on it.
Cunning Action - |3|U: ~ can't be blocked this turn. */

/* CARD_ID_HALF_ELF_MONK	23317
Half-Elf Monk	|3|W
Creature - Human Elf Monk 1/4
Vigilance
Stunning Strike - |1|W, |T: Tap target creature. */

/* CARD_ID_HALL_OF_STORM_GIANTS	23318
Hall of Storm Giants	""
Land
If you control two or more other lands, ~ enters the battlefield tapped.
|T: Add |U.
|5|U: Until end of turn, ~ becomes a 7/7 |Sblue Giant creature with ward |3. It's still a land. (Whenever it becomes the target of a spell or ability an opponent controls, counter it unless that player pays |3.) */

/* CARD_ID_HAMA_PASHAR_RUIN_SEEKER	23319
Hama Pashar, Ruin Seeker	|1|W|U
Legendary Creature - Human Wizard 2/3
Room abilities of dungeons you own trigger an additional time. */

/* CARD_ID_HAND_OF_VECNA	23320
Hand of Vecna	|3
Legendary Artifact - Equipment
At the beginning of combat on your turn, equipped creature or a creature you control named Vecna gets +X/+X until end of turn, where X is the number of cards in your hand.
Equip-Pay 1 life for each card in your hand.
Equip |2 */

/* CARD_ID_HERALD_OF_HADAR	23321
Herald of Hadar	|4|B
Creature - Human Warlock 4/4
Circle of Death - |5|B: Roll a d20.
1-9 | Each opponent loses 2 life.
10-19 | Each opponent loses 2 life and you gain 2 life.
20 | Each opponent loses 2 life and you gain 2 life. Create two Treasure tokens. (They're artifacts with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_HILL_GIANT_HERDGORGER	23322 == 0x20056e2 card_angel_of_mercy
Hill Giant Herdgorger	|4|G|G
Creature - Giant 7/6
When ~ enters the battlefield, you gain 3 life. */

/* CARD_ID_HIRED_HEXBLADE	23323
Hired Hexblade	|1|B
Creature - Elf Warlock 2/2
When ~ enters the battlefield, if mana from a Treasure was spent to cast it, you draw a card and you lose 1 life. */

/* CARD_ID_HIVE_OF_THE_EYE_TYRANT	23324
Hive of the Eye Tyrant	""
Land
If you control two or more other lands, ~ enters the battlefield tapped.
|T: Add |B.
|3|B: Until end of turn, ~ becomes a 3/3 |Sblack Beholder creature with menace and "Whenever this creature attacks, exile target card from defending player's graveyard." It's still a land. */

/* CARD_ID_HOARD_ROBBER	23325
Hoard Robber	|1|B
Creature - Tiefling Rogue 1/3
Whenever ~ deals combat damage to a player, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_HOARDING_OGRE	23326
Hoarding Ogre	|3|R
Creature - Ogre 3/3
Whenever ~ attacks, roll a d20.
1-9 | Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
10-19 | Create two Treasure tokens.
20 | Create three Treasure tokens. */

/* CARD_ID_HOBGOBLIN_BANDIT_LORD	23327
Hobgoblin Bandit Lord	|1|R|R
Creature - Goblin Rogue 2/3
Other Goblins you control get +1/+1.
|R, |T: ~ deals damage equal to the number of Goblins that entered the battlefield under your control this turn to any target. */

/* CARD_ID_HOBGOBLIN_CAPTAIN	23328
Hobgoblin Captain	|1|R
Creature - Goblin Barbarian 3/1
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, ~ gains first strike until end of turn. */

/* CARD_ID_HULKING_BUGBEAR	23329 == 0x200bb46 card_ambush_party
Hulking Bugbear	|1|R|R
Creature - Goblin 3/3
Haste */

/* CARD_ID_HUNTERS_MARK	23330
Hunter's Mark	|3|G
Instant
This spell costs |3 less to cast if it targets a |Sblue permanent you don't control.
This spell can't be countered.
Target creature you control gets +1/+1 until end of turn. Then it deals damage equal to its power to target creature or planeswalker you don't control. */

/* CARD_ID_ICINGDEATH_FROST_TONGUE	23331
Icingdeath, Frost Tongue	""(token)
Legendary Artifact - Equipment
Equipped creature gets +2/+0.
Whenever equipped creature attacks, tap target creature defending player controls.
Equip |2 */

/* CARD_ID_ICINGDEATH_FROST_TYRANT	23332
Icingdeath, Frost Tyrant	|2|W|W
Legendary Creature - Dragon 4/3
Flying, vigilance
When ~ dies, create ~, Frost Tongue, a legendary |Swhite Equipment artifact token with "Equipped creature gets +2/+0," "Whenever equipped creature attacks, tap target creature defending player controls," and equip |2. */

/* CARD_ID_IMPROVISED_WEAPONRY	23333
Improvised Weaponry	|2|R
Sorcery
~ deals 2 damage to any target. Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_INFERNO_OF_THE_STAR_MOUNTS	23334
Inferno of the Star Mounts	|4|R|R
Legendary Creature - Dragon 6/6
This spell can't be countered.
Flying, haste
|R: ~ gets +1/+0 until end of turn. When its power becomes 20 this way, it deals 20 damage to any target. */

/* CARD_ID_INGENIOUS_SMITH	23335
Ingenious Smith	|1|W
Creature - Human Artificer 1/1
When ~ enters the battlefield, look at the top four cards of your library. You may reveal an artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
Whenever one or more artifacts enter the battlefield under your control, put a +1/+1 counter on ~. This ability triggers only once each turn. */

/* CARD_ID_INSPIRING_BARD	23336
Inspiring Bard	|3|G
Creature - Elf Bard 3/3
When ~ enters the battlefield, choose one -
* Bardic Inspiration - Target creature gets +2/+2 until end of turn.
* Song of Rest - You gain 3 life. */

/* CARD_ID_INSTRUMENT_OF_THE_BARDS	23337
Instrument of the Bards	|G
Legendary Artifact
At the beginning of your upkeep, you may put a harmony counter on ~.
|3|G, |T: Search your library for a creature card with mana value equal to the number of harmony counters on ~, reveal it, and put it into your hand. If that card is legendary, create a Treasure token. Then shuffle. */

/* CARD_ID_INTREPID_OUTLANDER	23338
Intrepid Outlander	|1|G
Creature - Orc Ranger 2/3
Reach
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_IRON_GOLEM	23339
Iron Golem	|4
Artifact Creature - Golem 5/3
Vigilance
~ attacks or blocks each combat if able. */

/* CARD_ID_IYMRITH_DESERT_DOOM	23340
Iymrith, Desert Doom	|3|U|U
Legendary Creature - Dragon 5/5
Flying
~ has ward |4 as long as it's untapped.
Whenever ~ deals combat damage to a player, draw a card. Then if you have fewer than three cards in hand, draw cards equal to the difference. */

/* CARD_ID_JADED_SELL_SWORD	23341
Jaded Sell-Sword	|3|R
Creature - Dragon Warrior 4/3
When ~ enters the battlefield, if mana from a Treasure was spent to cast it, it gains first strike and haste until end of turn. */

/* CARD_ID_KALAIN_RECLUSIVE_PAINTER	23342
Kalain, Reclusive Painter	|B|R
Legendary Creature - Human Elf Bard 1/2
When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Other creatures you control enter the battlefield with an additional +1/+1 counter on them for each mana from a Treasure spent to cast them. */

/* CARD_ID_KEEN_EARED_SENTRY	23343
Keen-Eared Sentry	|1|W
Creature - Human Soldier 2/1
You have hexproof. (You can't be the target of spells or abilities your opponents control.)
Each opponent can't venture into the dungeon more than once each turn. */

/* CARD_ID_KICK_IN_THE_DOOR	23344
Kick in the Door	|R
Sorcery
Put a +1/+1 counter on target creature. That creature gains haste until end of turn and can't be blocked by Walls this turn. Venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_KRYDLE_OF_BALDURS_GATE	23345
Krydle of Baldur's Gate	|U|B
Legendary Creature - Human Elf Rogue 1/3
Whenever ~ deals combat damage to a player, that player loses 1 life and mills a card, then you gain 1 life and scry 1.
Whenever you attack, you may pay |2. If you do, target creature can't be blocked this turn. */

/* CARD_ID_LAIR_OF_THE_HYDRA	23346
Lair of the Hydra	""
Land
If you control two or more other lands, ~ enters the battlefield tapped.
|T: Add |G.
|X|G: Until end of turn, ~ becomes an X/X |Sgreen Hydra creature. It's still a land. X can't be 0. */

/* CARD_ID_LEATHER_ARMOR	23347
Leather Armor	|1
Artifact - Equipment
Equipped creature gets +0/+1 and has ward |1. (Whenever equipped creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.)
Equip |0. Activate only once each turn. */

/* CARD_ID_LIGHTFOOT_ROGUE	23348
Lightfoot Rogue	|1|B
Creature - Halfling Rogue 2/1
Sneak Attack - Whenever ~ attacks, roll a d20.
1-9 | ~ gains deathtouch until end of turn.
10-19 | It gets +1/+0 and gains deathtouch until end of turn.
20 | It gets +3/+0 and gains first strike and deathtouch until end of turn. */

/* CARD_ID_LOATHSOME_TROLL	23349
Loathsome Troll	|3|G|G
Creature - Troll 6/2
|3|G: Roll a d20. Activate only if ~ is in your graveyard.
1-9 | Put ~ on top of your library.
10-19 | Return ~ to your hand.
20 | Return ~ to the battlefield tapped. */

/* CARD_ID_LOLTH_SPIDER_QUEEN	23350
Lolth, Spider Queen	|3|B|B
Legendary Planeswalker - Lolth (4)
Whenever a creature you control dies, put a loyalty counter on ~.
0: You draw a card and you lose 1 life.
-3: Create two 2/1 |Sblack Spider creature tokens with menace and reach.
-8: You get an emblem with "Whenever an opponent is dealt combat damage by one or more creatures you control, if that player lost less than 8 life this turn, they lose life equal to the difference." */

/* CARD_ID_LOLTH_SPIDER_QUEEN_EMBLEM	23351
Lolth, Spider Queen Emblem	""
Emblem - Lolth
Whenever an opponent is dealt combat damage by one or more creatures you control, if that player lost less than 8 life this turn, they lose life equal to the difference. */

/* CARD_ID_LONG_REST	23352
Long Rest	|X|G|G|G
Sorcery
Return X target cards with different mana values from your graveyard to your hand. If eight or more cards were returned to your hand this way, your life total becomes equal to your starting life total. Exile ~. */

/* CARD_ID_LOST_MINE_OF_PHANDELVER	23353
Lost Mine of Phandelver	""
Dungeon
Cave Entrance - Scry 1. (Leads to: Goblin Lair, Mine Tunnels)
Goblin Lair - Create a 1/1 |Sred Goblin creature token. (Leads to: Storeroom, Dark Pool)
Mine Tunnels - Create a Treasure token. (Leads to: Dark Pool, Fungi Cavern)
Storeroom - Put a +1/+1 counter on target creature. (Leads to: Temple of Dumathoin)
Dark Pool - Each opponent loses 1 life and you gain 1 life. (Leads to: Temple of Dumathoin)
Fungi Cavern - Target creature gets -4/-0 until your next turn. (Leads to: Temple of Dumathoin)
Temple of Dumathoin - Draw a card. */

/* CARD_ID_LOYAL_WARHOUND	23354
Loyal Warhound	|1|W
Creature - Dog 3/1
Vigilance
When ~ enters the battlefield, if an opponent controls more lands than you, search your library for a basic |H2Plains card, put it onto the battlefield tapped, then shuffle. */

/* CARD_ID_LURKING_ROPER	23355 (== Famished Paladin from Rivals of Ixalan, but that's not in)
Lurking Roper	|2|G
Creature - Horror 4/5
~ doesn't untap during your untap step.
Whenever you gain life, untap ~. */

/* CARD_ID_MAGIC_MISSILE	23356
Magic Missile	|1|R|R
Sorcery
This spell can't be countered.
~ deals 3 damage divided as you choose among one, two, or three targets. */

/* CARD_ID_MANTICORE	23357 (== Fathom Fleet Cutthroat from Ixalan, but that's not in)
Manticore	|3|B
Creature - Manticore 2/1
Flash
Flying
Tail Spikes - When ~ enters the battlefield, destroy target creature an opponent controls that was dealt damage this turn. */

/* CARD_ID_METEOR_SWARM	23358
Meteor Swarm	|X|R|R|R
Sorcery
~ deals 8 damage divided as you choose among X target creatures and/or planeswalkers. */

/* CARD_ID_MIMIC	23359
Mimic	|2
Artifact - Treasure
|T, Sacrifice ~: Add one mana of any color.
|2: ~ becomes a Shapeshifter artifact creature with base power and toughness 3/3 until end of turn. */

/* CARD_ID_MIND_FLAYER	23360
Mind Flayer	|3|U|U
Creature - Horror 3/3
Dominate Monster - When ~ enters the battlefield, gain control of target creature for as long as you control ~. */

/* CARD_ID_MINIMUS_CONTAINMENT	23361
Minimus Containment	|2|W
Enchantment - Aura
Enchant nonland permanent
Enchanted permanent is a Treasure artifact with "|T, Sacrifice this artifact: Add one mana of any color," and it loses all other abilities. (If it was a creature, it's no longer a creature.) */

/* CARD_ID_MINION_OF_THE_MIGHTY	23362
Minion of the Mighty	|R
Creature - Kobold 0/1
Menace
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, you may put a Dragon creature card from your hand onto the battlefield tapped and attacking. */

/* CARD_ID_MINSC_BELOVED_RANGER	23363
Minsc, Beloved Ranger	|R|G|W
Legendary Creature - Human Ranger 3/3
When ~ enters the battlefield, create Boo, a legendary 1/1 |Sred Hamster creature token with trample and haste.
|X: Until end of turn, target creature you control has base power and toughness X/X and becomes a Giant in addition to its other types. Activate only as a sorcery. */

/* CARD_ID_MONK_CLASS	23364
Monk Class	|W|U
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
The second spell you cast each turn costs |1 less to cast.
|W|U: Level 2
When this Class becomes level 2, return up to one target nonland permanent to its owner's hand.
|1|W|U: Level 3
At the beginning of your upkeep, exile the top card of your library. For as long as it remains exiled, it has "You may cast this card from exile as long as you've cast another spell this turn." */

/* CARD_ID_MONK_OF_THE_OPEN_HAND	23365 (== Thunder Drake from War of the Spark, but that's not in)
Monk of the Open Hand	|W
Creature - Elf Monk 1/1
Flurry of Blows - Whenever you cast your second spell each turn, put a +1/+1 counter on ~. */

/* CARD_ID_MOON_BLESSED_CLERIC	23366
Moon-Blessed Cleric	|2|W
Creature - Human Elf Cleric 3/2
Divine Intervention - When ~ enters the battlefield, you may search your library for an enchantment card, reveal it, then shuffle and put that card on top. */

/* CARD_ID_MORDENKAINEN	23367
Mordenkainen	|4|U|U
Legendary Planeswalker - Mordenkainen (5)
+2: Draw two cards, then put a card from your hand on the bottom of your library.
-2: Create a |Sblue Dog Illusion creature token with "This creature's power and toughness are each equal to twice the number of cards in your hand."
-10: Exchange your hand and library, then shuffle. You get an emblem with "You have no maximum hand size." */

/* CARD_ID_MORDENKAINEN_EMBLEM	23368
Mordenkainen Emblem	""
Emblem - Mordenkainen
You have no maximum hand size. */

/* CARD_ID_MORDENKAINENS_POLYMORPH	23369
Mordenkainen's Polymorph	|1|U
Instant
Until end of turn, target creature becomes a Dragon with base power and toughness 4/4 and gains flying. (It loses all other creature types.) */

/* CARD_ID_NADAAR_SELFLESS_PALADIN	23370
Nadaar, Selfless Paladin	|2|W
Legendary Creature - Dragon Knight 3/3
Vigilance
Whenever ~ enters the battlefield or attacks, venture into the dungeon. (Enter the first room or advance to the next room.)
Other creatures you control get +1/+1 as long as you've completed a dungeon. */

/* CARD_ID_NEVERWINTER_DRYAD	23371
Neverwinter Dryad	|G
Creature - Dryad 1/1
|2, Sacrifice ~: Search your library for a basic |H2Forest card, put it onto the battlefield tapped, then shuffle. */

/* CARD_ID_OCHRE_JELLY	23372
Ochre Jelly	|X|G
Creature - Ooze 0/0
Trample
~ enters the battlefield with X +1/+1 counters on it.
Split - When ~ dies, if it had two or more +1/+1 counters on it, create a token that's a copy of it at the beginning of the next end step. The token enters the battlefield with half that many +1/+1 counters on it, rounded down. */

/* CARD_ID_OLD_GNAWBONE	23373
Old Gnawbone	|5|G|G
Legendary Creature - Dragon 7/7
Flying
Whenever a creature you control deals combat damage to a player, create that many Treasure tokens. */

/* CARD_ID_ORB_OF_DRAGONKIND	23374
Orb of Dragonkind	|1|R
Artifact
|1, |T: Add two mana in any combination of colors. Spend this mana only to cast Dragon spells or activate abilities of Dragons.
|R, |T, Sacrifice ~: Look at the top seven cards of your library. You may reveal a Dragon card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_ORCUS_PRINCE_OF_UNDEATH	23375
Orcus, Prince of Undeath	|X|2|B|R
Legendary Creature - Demon 5/3
Flying, trample
When ~ enters the battlefield, choose one -
* Each other creature gets -X/-X until end of turn. You lose X life.
* Return up to X target creature cards with total mana value X or less from your graveyard to the battlefield. They gain haste until end of turn. */

/* CARD_ID_OSWALD_FIDDLEBENDER	23376
Oswald Fiddlebender	|1|W
Legendary Creature - Gnome Artificer 2/2
Magical Tinkering - |W, |T, Sacrifice an artifact: Search your library for an artifact card with mana value equal to 1 plus the sacrificed artifact's mana value, put it onto the battlefield, then shuffle. Activate only as a sorcery. */

/* CARD_ID_OWLBEAR	23377 == 0x2003c4d card_carven_caryatid
Owlbear	|3|G|G
Creature - Bird Bear 4/4
Trample
Keen Senses - When ~ enters the battlefield, draw a card. */

/* CARD_ID_PALADIN_CLASS	23378
Paladin Class	|W
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
Spells your opponents cast during your turn cost |1 more to cast.
|2|W: Level 2
Creatures you control get +1/+1.
|4|W: Level 3
Whenever you attack, until end of turn, target attacking creature gets +1/+1 for each other attacking creature and gains double strike. */

/* CARD_ID_PALADINS_SHIELD	23379
Paladin's Shield	|1|W
Artifact - Equipment
Flash
When ~ enters the battlefield, attach it to target creature you control.
Equipped creature gets +0/+2.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_PIXIE_GUIDE	23380
Pixie Guide	|1|U
Creature - Faerie 1/3
Flying
Grant an Advantage - If you would roll one or more dice, instead roll that many dice plus one and ignore the lowest roll. */

/* CARD_ID_PLANAR_ALLY	23381
Planar Ally	|3|W|W
Creature - Angel 3/3
Flying
Whenever ~ attacks, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_PLATE_ARMOR	23382
Plate Armor	|2|W
Artifact - Equipment
Equipped creature gets +3/+3 and has ward |1. (Whenever equipped creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |1.)
Equip |3. This ability costs |1 less to activate for each other Equipment you control. */

/* CARD_ID_PLUNDERING_BARBARIAN	23383
Plundering Barbarian	|2|R
Creature - Dwarf Barbarian 2/2
When ~ enters the battlefield, choose one -
* Smash the Chest - Destroy target artifact.
* Pry It Open - Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_PORTABLE_HOLE	23384
Portable Hole	|W
Artifact
When ~ enters the battlefield, exile target nonland permanent an opponent controls with mana value 2 or less until ~ leaves the battlefield. */

/* CARD_ID_POTION_OF_HEALING	23385
Potion of Healing	|1|W
Artifact
When ~ enters the battlefield, draw a card.
|W, |T, Sacrifice ~: You gain 3 life. */

/* CARD_ID_POWER_WORD_KILL	23386
Power Word Kill	|1|B
Instant
Destroy target non-Angel, non-Demon, non-Devil, non-Dragon creature. */

/* CARD_ID_POWER_OF_PERSUASION	23387
Power of Persuasion	|2|U
Sorcery
Choose target creature an opponent controls, then roll a d20.
1-9 | Return it to its owner's hand.
10-19 | Its owner puts it on the top or bottom of their library.
20 | Gain control of it until the end of your next turn. */

/* CARD_ID_PRECIPITOUS_DROP	23388
Precipitous Drop	|2|B
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.)
Enchanted creature gets -2/-2. It gets -5/-5 instead as long as you've completed a dungeon. */

/* CARD_ID_PRICE_OF_LOYALTY	23389
Price of Loyalty	|2|R
Sorcery
Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. If mana from a Treasure was spent to cast this spell, that creature gets +2/+0 until end of turn. */

/* CARD_ID_PRIEST_OF_ANCIENT_LORE	23390
Priest of Ancient Lore	|2|W
Creature - Dwarf Cleric 2/1
When ~ enters the battlefield, you gain 1 life and draw a card. */

/* CARD_ID_PROSPEROUS_INNKEEPER	23391
Prosperous Innkeeper	|1|G
Creature - Halfling Citizen 1/1
When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Whenever another creature enters the battlefield under your control, you gain 1 life. */

/* CARD_ID_PURPLE_WORM	23392
Purple Worm	|5|G|G
Creature - Worm 8/7
This spell costs |2 less to cast if a creature died this turn.
Ward |2 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |2.) */

/* CARD_ID_RALLY_MANEUVER	23393
Rally Maneuver	|2|W
Instant
Target creature gets +2/+0 and gains first strike until end of turn. Up to one other target creature gets +0/+2 and gains lifelink until end of turn. */

/* CARD_ID_RANGER_CLASS	23394
Ranger Class	|1|G
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
When ~ enters the battlefield, create a 2/2 |Sgreen Wolf creature token.
|1|G: Level 2
Whenever you attack, put a +1/+1 counter on target attacking creature.
|3|G: Level 3
You may look at the top card of your library any time.
You may cast creature spells from the top of your library. */

/* CARD_ID_RANGERS_HAWK	23395
Ranger's Hawk	|W
Creature - Bird 1/1
Flying
|3, |T, Tap another untapped creature you control: Venture into the dungeon. Activate only as a sorcery. (Enter the first room or advance to the next room.) */

/* CARD_ID_RANGERS_LONGBOW	23396
Ranger's Longbow	|1|G
Artifact - Equipment
Equipped creature gets +2/+1 and has reach.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_RAY_OF_ENFEEBLEMENT	23397
Ray of Enfeeblement	|B
Instant
Target creature gets -4/-1 until end of turn. If that creature is |Swhite, it gets -4/-4 until end of turn instead. */

/* CARD_ID_RAY_OF_FROST	23398
Ray of Frost	|1|U
Enchantment - Aura
Flash
Enchant creature
When ~ enters the battlefield, if enchanted creature is |Sred, tap it.
As long as enchanted creature is |Sred, it loses all abilities.
Enchanted creature doesn't untap during its controller's untap step. */

/* CARD_ID_REAPERS_TALISMAN	23399
Reaper's Talisman	|B
Artifact - Equipment
Whenever equipped creature attacks, it gains deathtouch until end of turn.
Whenever equipped creature attacks alone, defending player loses 2 life and you gain 2 life.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_RED_DRAGON	23400
Red Dragon	|4|R|R
Creature - Dragon 4/4
Flying
Fire Breath - When ~ enters the battlefield, it deals 4 damage to each opponent. */

/* CARD_ID_RIMESHIELD_FROST_GIANT	23401
Rimeshield Frost Giant	|3|U|U
Creature - Giant Warrior 4/5
Ward |3 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |3.) */

/* CARD_ID_ROGUE_CLASS	23402
Rogue Class	|U|B
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
Whenever a creature you control deals combat damage to a player, exile the top card of that player's library face down. You may look at it for as long as it remains exiled.
|1|U|B: Level 2
Creatures you control have menace.
|2|U|B: Level 3
You may play cards exiled with ~, and you may spend mana as though it were mana of any color to cast those spells. */

/* CARD_ID_RUST_MONSTER	23403
Rust Monster	|2|R
Creature - Beast 2/1
First strike
Sacrifice an artifact: ~ gets +2/+0 until end of turn. */

/* CARD_ID_SCALED_HERBALIST	23404 == 0x200b939 card_sakura_tribe_scout
Scaled Herbalist	|1|G
Creature - Lizard Druid 1/3
|T: You may put a land card from your hand onto the battlefield. */

/* CARD_ID_SCION_OF_STYGIA	23405
Scion of Stygia	|2|U
Creature - Tiefling Shaman 2/1
Flash
Cone of Cold - When ~ enters the battlefield, choose target creature an opponent controls, then roll a d20.
1-9 | Tap that creature.
10-20 | Tap that creature. It doesn't untap during its controller's next untap step. */

/* CARD_ID_SECRET_DOOR	23406
Secret Door	|U
Artifact Creature - Wall 0/4
Defender
|4|U: Venture into the dungeon. Activate only as a sorcery. (Enter the first room or advance to the next room.) */

/* CARD_ID_SEPULCHER_GHOUL	23407
Sepulcher Ghoul	|1|B
Creature - Zombie 2/1
Sacrifice another creature: ~ gets +2/+2 until end of turn. Activate only once each turn. */

/* CARD_ID_SHAMBLING_GHAST	23408
Shambling Ghast	|B
Creature - Zombie 1/1
When ~ dies, choose one -
* Brave the Stench - Target creature an opponent controls gets -1/-1 until end of turn.
* Search the Body - Create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_SHESSRA_DEATHS_WHISPER	23409
Shessra, Death's Whisper	|2|B|G
Legendary Creature - Human Elf Warlock 1/3
Bewitching Whispers - When ~ enters the battlefield, target creature blocks this turn if able.
Whispers of the Grave - At the beginning of your end step, if a creature died this turn, you may pay 2 life. If you do, draw a card. */

/* CARD_ID_SHOCKING_GRASP	23410
Shocking Grasp	|1|U
Instant
Target creature gets -2/-0 until end of turn.
Draw a card. */

/* CARD_ID_SHORTCUT_SEEKER	23411
Shortcut Seeker	|3|U
Creature - Human Rogue 2/5
Whenever ~ deals combat damage to a player, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_SILVER_RAVEN	23412 == 0x2002703 card_wall_of_runes
Silver Raven	|U
Artifact Creature - Bird 1/1
Flying
When ~ enters the battlefield, scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_SKELETAL_SWARMING	23413
Skeletal Swarming	|3|B|G
Enchantment
Each Skeleton you control has trample, attacks each combat if able, and gets +X/+0, where X is the number of other Skeletons you control.
At the beginning of your end step, create a tapped 1/1 |Sblack Skeleton creature token. If a creature died this turn, create two of those tokens instead. */

/* CARD_ID_SKULLPORT_MERCHANT	23414
Skullport Merchant	|2|B
Creature - Dwarf Citizen 1/4
When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
|1|B, Sacrifice another creature or a Treasure: Draw a card. */

/* CARD_ID_SORCERER_CLASS	23415
Sorcerer Class	|U|R
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
When ~ enters the battlefield, draw two cards, then discard two cards.
|U|R: Level 2
Creatures you control have "|T: Add |U or |R. Spend this mana only to cast an instant or sorcery spell or to gain a Class level."
|3|U|R: Level 3
Whenever you cast an instant or sorcery spell, that spell deals damage to each opponent equal to the number of instant and sorcery spells you've cast this turn. */

/* CARD_ID_SOULKNIFE_SPY	23416 == 0x2005c41 card_thieving_magpie
Soulknife Spy	|2|U
Creature - Elf Rogue 3/2
Whenever ~ deals combat damage to a player, draw a card. */

/* CARD_ID_SPARE_DAGGER	23417
Spare Dagger	|1
Artifact - Equipment
Equipped creature gets +1/+0 and has "Whenever this creature attacks, you may sacrifice ~. When you do, this creature deals 1 damage to any target."
Equip |1 (|1: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_SPHERE_OF_ANNIHILATION	23418
Sphere of Annihilation	|X|B
Artifact
~ enters the battlefield with X void counters on it.
At the beginning of your upkeep, exile ~, all creatures and planeswalkers with mana value less than or equal to the number of void counters on it, and all creature and planeswalker cards in graveyards with mana value less than or equal to the number of void counters on it. */

/* CARD_ID_SPIKED_PIT_TRAP	23419
Spiked Pit Trap	|1
Artifact
Flash
|5, |T, Sacrifice ~: Choose target creature, then roll a d20.
1-9 | ~ deals 5 damage to that creature.
10-20 | ~ deals 5 damage to that creature. Create a Treasure token. */

/* CARD_ID_SPLIT_THE_PARTY	23420
Split the Party	|3|U|U
Sorcery
Choose target player. Return half the creatures they control to their owner's hand, rounded up. */

/* CARD_ID_SPOILS_OF_THE_HUNT	23421
Spoils of the Hunt	|2|G
Instant
Target creature you control gets +1/+0 until end of turn for each mana from a Treasure that was spent to cast this spell. Then that creature deals damage equal to its power to target creature an opponent controls. */

/* CARD_ID_STEADFAST_PALADIN	23422 == 0x200415c card_child_of_night
Steadfast Paladin	|1|W
Creature - Dwarf Knight 2/2
Lifelink */

/* CARD_ID_SUDDEN_INSIGHT	23423
Sudden Insight	|4|U|U
Instant
Draw a card for each different mana value among nonland cards in your graveyard. */

/* CARD_ID_SWARMING_GOBLINS	23424
Swarming Goblins	|4|R
Creature - Goblin 4/3
When ~ enters the battlefield, roll a d20.
1-9 | Create a 1/1 |Sred Goblin creature token.
10-19 | Create two of those tokens.
20 | Create three of those tokens. */

/* CARD_ID_SYLVAN_SHEPHERD	23425
Sylvan Shepherd	|2|G
Creature - Human Druid 2/3
Vigilance
Whenever ~ attacks, roll a d20.
1-9 | You gain 1 life.
10-19 | You gain 2 life.
20 | You gain 5 life. */

/* CARD_ID_TARG_NAR_DEMON_FANG_GNOLL	23426
Targ Nar, Demon-Fang Gnoll	|R|G
Legendary Creature - Gnoll 2/2
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, attacking creatures get +1/+0 until end of turn.
|2|R|G: Double ~ Nar's power and toughness until end of turn. */

/* CARD_ID_TASHAS_HIDEOUS_LAUGHTER	23427
Tasha's Hideous Laughter	|1|U|U
Sorcery
Each opponent exiles cards from the top of their library until that player has exiled cards with total mana value 20 or more. */

/* CARD_ID_TELEPORTATION_CIRCLE	23428
Teleportation Circle	|3|W
Enchantment
At the beginning of your end step, exile up to one target artifact or creature you control, then return that card to the battlefield under its owner's control. */

/* CARD_ID_TEMPLE_OF_THE_DRAGON_QUEEN	23429
Temple of the Dragon Queen	""
Land
As ~ enters the battlefield, you may reveal a Dragon card from your hand. ~ enters the battlefield tapped unless you revealed a Dragon card this way or you control a Dragon.
As ~ enters the battlefield, choose a color.
|T: Add one mana of the chosen color. */

/* CARD_ID_THE_ATROPAL	23430
The Atropal	""(token)
Legendary Creature - God Horror 4/4
Deathtouch */

/* CARD_ID_THE_BLACKSTAFF_OF_WATERDEEP	23431
The Blackstaff of Waterdeep	|U
Legendary Artifact
You may choose not to untap ~ during your untap step.
Animate Walking Statue - |1|U, |T: Another target nontoken artifact you control becomes a 4/4 artifact creature for as long as ~ remains tapped. Activate only as a sorcery. */

/* CARD_ID_THE_BOOK_OF_EXALTED_DEEDS	23432
The Book of Exalted Deeds	|W|W|W
Legendary Artifact
At the beginning of your end step, if you gained 3 or more life this turn, create a 3/3 |Swhite Angel creature token with flying.
|W|W|W, |T, Exile ~: Put an enlightened counter on target Angel. It gains "You can't lose the game and your opponents can't win the game." Activate only as a sorcery. */

/* CARD_ID_THE_BOOK_OF_VILE_DARKNESS	23433
The Book of Vile Darkness	|B|B|B
Legendary Artifact
At the beginning of your end step, if you lost 2 or more life this turn, create a 2/2 |Sblack Zombie creature token.
|T, Exile ~ and artifacts you control named Eye of Vecna and Hand of Vecna: Create Vecna, a legendary 8/8 |Sblack Zombie God creature token with indestructible and all triggered abilities of the exiled cards. */

/* CARD_ID_THE_DECK_OF_MANY_THINGS	23434
The Deck of Many Things	|5
Legendary Artifact
|2, |T: Roll a d20 and subtract the number of cards in your hand. If the result is 0 or less, discard your hand.
1-9 | Return a card at random from your graveyard to your hand.
10-19 | Draw two cards.
20 | Put a creature card from any graveyard onto the battlefield under your control. When that creature dies, its owner loses the game. */

/* CARD_ID_THE_TARRASQUE	23435
The Tarrasque	|6|G|G|G
Legendary Creature - Dinosaur 10/10
~ has haste and ward |10 as long as it was cast.
Whenever ~ attacks, it fights target creature defending player controls. */

/* CARD_ID_THIEVES_TOOLS	23436
Thieves' Tools	|1|B
Artifact - Equipment
When ~ enters the battlefield, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
Equipped creature can't be blocked as long as its power is 3 or less.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_TIAMAT	23437
Tiamat	|2|W|U|B|R|G
Legendary Creature - Dragon God 7/7
Flying
When ~ enters the battlefield, if you cast it, search your library for up to five Dragon cards not named ~ that each have different names, reveal them, put them into your hand, then shuffle. */

/* CARD_ID_TIGER_TRIBE_HUNTER	23438
Tiger-Tribe Hunter	|3|R|R
Creature - Human Barbarian 4/4
Trample
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, you may sacrifice another creature. When you do, ~ deals damage equal to the sacrificed creature's power to target creature. */

/* CARD_ID_TOMB_OF_ANNIHILATION	23439
Tomb of Annihilation	""
Dungeon
Trapped Entry - Each player loses 1 life. (Leads to: Veils of Fear, Oubliette)
Veils of Fear - Each player loses 2 life unless they discard a card. (Leads to: Sandfall Cell)
Sandfall Cell - Each player loses 2 life unless they sacrifice a creature, artifact, or land. (Leads to: Cradle of the Death God)
Oubliette - Discard a card and sacrifice a creature, an artifact, and a land. (Leads to: Cradle of the Death God)
Cradle of the Death God - Create The Atropal, a legendary 4/4 |Sblack God Horror creature token with deathtouch. */

/* CARD_ID_TREASURE_CHEST	23440
Treasure Chest	|3
Artifact
|4, Sacrifice ~: Roll a d20.
1 | Trapped - You lose 3 life.
2-9 | Create five Treasure tokens.
10-19 | You gain 3 life and draw three cards.
20 | Search your library for a card. If it's an artifact card, you may put it onto the battlefield. Otherwise, put that card into your hand. Then shuffle. */

/* CARD_ID_TREASURE_VAULT	23441
Treasure Vault	""
Artifact Land
|T: Add |C.
|X|X, |T, Sacrifice ~: Create X Treasure tokens. */

/* CARD_ID_TRELASARRA_MOON_DANCER	23442
Trelasarra, Moon Dancer	|G|W
Legendary Creature - Elf Cleric 2/2
Whenever you gain life, put a +1/+1 counter on ~ and scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_TRICKSTERS_TALISMAN	23443
Trickster's Talisman	|U
Artifact - Equipment
Invoke Duplicity - Equipped creature gets +1/+1 and has "Whenever this creature deals combat damage to a player, you may sacrifice ~. If you do, create a token that's a copy of this creature."
Equip |2 */

/* CARD_ID_TRIUMPHANT_ADVENTURER	23444
Triumphant Adventurer	|W|B
Creature - Human Knight 1/1
Deathtouch
As long as it's your turn, ~ has first strike.
Whenever ~ attacks, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_TRUE_POLYMORPH	23445
True Polymorph	|4|U|U
Instant
Target artifact or creature becomes a copy of another target artifact or creature. */

/* CARD_ID_UNDERDARK_BASILISK	23446 == 0x2005bdd card_deadly_recluse
Underdark Basilisk	|1|G
Creature - Basilisk 1/2
Deathtouch */

/* CARD_ID_UNEXPECTED_WINDFALL	23447 (== Pirate's Pillage from Rivals of Ixalan, but that's not in)
Unexpected Windfall	|2|R|R
Instant
As an additional cost to cast this spell, discard a card.
Draw two cards and create two Treasure tokens. (They're artifacts with "|T, Sacrifice this artifact: Add one mana of any color.") */

/* CARD_ID_VALOR_SINGER	23448
Valor Singer	|2|R
Creature - Tiefling Bard 2/3
Combat Inspiration - At the beginning of combat on your turn, target creature you control gets +1/+0 until end of turn. */

/* CARD_ID_VAMPIRE_SPAWN	23449
Vampire Spawn	|2|B
Creature - Vampire 2/3
When ~ enters the battlefield, each opponent loses 2 life and you gain 2 life. */

/* CARD_ID_VARIS_SILVERYMOON_RANGER	23450
Varis, Silverymoon Ranger	|1|G|G
Legendary Creature - Human Elf Ranger 3/3
Reach, ward |1
Whenever you cast a creature or planeswalker spell, venture into the dungeon. This ability triggers only once each turn. (To venture into the dungeon, enter the first room or advance to the next room.)
Whenever you complete a dungeon, create a 2/2 |Sgreen Wolf creature token. */

/* CARD_ID_VECNA	23451
Vecna	""(token)
Legendary Creature - Zombie God 8/8
Indestructible */

/* CARD_ID_VETERAN_DUNGEONEER	23452
Veteran Dungeoneer	|3|W
Creature - Human Warrior 3/4
When ~ enters the battlefield, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_VOLO_GUIDE_TO_MONSTERS	23453
Volo, Guide to Monsters	|2|G|U
Legendary Creature - Human Wizard 3/2
Whenever you cast a creature spell that doesn't share a creature type with a creature you control or a creature card in your graveyard, copy that spell. (A copy of a creature spell becomes a token.) */

/* CARD_ID_VORPAL_SWORD	23454
Vorpal Sword	|B
Artifact - Equipment
Equipped creature gets +2/+0 and has deathtouch.
|5|B|B|B: Until end of turn, ~ gains "Whenever equipped creature deals combat damage to a player, that player loses the game."
Equip |B|B */

/* CARD_ID_WANDERING_TROUBADOUR	23455
Wandering Troubadour	|3|G
Creature - Dragon Bard 4/2
At the beginning of your end step, if you had a land enter the battlefield under your control this turn, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_WARLOCK_CLASS	23456
Warlock Class	|B
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
At the beginning of your end step, if a creature died this turn, each opponent loses 1 life.
|1|B: Level 2
When this Class becomes level 2, look at the top three cards of your library. Put one of them into your hand and the rest into your graveyard.
|6|B: Level 3
At the beginning of your end step, each opponent loses life equal to the life they lost this turn. (Damage causes loss of life.) */

/* CARD_ID_WEREWOLF_PACK_LEADER	23457
Werewolf Pack Leader	|G|G
Creature - Human Werewolf 3/3
Pack tactics - Whenever ~ attacks, if you attacked with creatures with total power 6 or greater this combat, draw a card.
|3|G: Until end of turn, ~ has base power and toughness 5/3, gains trample, and isn't a Human. */

/* CARD_ID_WESTGATE_REGENT	23458
Westgate Regent	|3|B|B
Creature - Vampire 4/4
Flying
Ward-Discard a card. (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player discards a card.)
Whenever ~ deals combat damage to a player, put that many +1/+1 counters on it. */

/* CARD_ID_WHITE_DRAGON	23459 == 0x200c8c0 card_frost_lynx
White Dragon	|4|W|W
Creature - Dragon 4/4
Flying
Cold Breath - When ~ enters the battlefield, tap target creature an opponent controls. That creature doesn't untap during its controller's next untap step. */

/* CARD_ID_WIGHT	23460
Wight	|1|B
Creature - Zombie Soldier 3/2
~ enters the battlefield tapped.
Life Drain - Whenever a creature dealt damage by ~ this turn dies, create a tapped 2/2 |Sblack Zombie creature token and exile that card. */

/* CARD_ID_WILD_SHAPE	23461
Wild Shape	|G
Instant
Choose one. Until end of turn, target creature you control has that base power and toughness, becomes that creature type, and gains that ability.
* 1/3 Turtle with hexproof.
* 1/5 Spider with reach.
* 3/3 Elephant with trample. */

/* CARD_ID_WISH	23462
Wish	|2|R
Sorcery
You may play a card you own from outside the game this turn. */

/* CARD_ID_WIZARD_CLASS	23463
Wizard Class	|U
Enchantment - Class
(Gain the next level as a sorcery to add its ability.)
You have no maximum hand size.
|2|U: Level 2
When this Class becomes level 2, draw two cards.
|4|U: Level 3
Whenever you draw a card, put a +1/+1 counter on target creature you control. */

/* CARD_ID_WIZARDS_SPELLBOOK	23464
Wizard's Spellbook	|5|U|U
Artifact
|T: Exile target instant or sorcery card from a graveyard. Roll a d20. Activate only as a sorcery.
1-9 | Copy that card. You may cast the copy.
10-19 | Copy that card. You may cast the copy by paying |1 rather than paying its mana cost.
20 | Copy each card exiled with ~. You may cast any number of the copies without paying their mana costs. */

/* CARD_ID_XANATHAR_GUILD_KINGPIN	23465
Xanathar, Guild Kingpin	|4|U|B
Legendary Creature - Beholder 5/6
At the beginning of your upkeep, choose target opponent. Until end of turn, that player can't cast spells, you may look at the top card of their library any time, you may play the top card of their library, and you may spend mana as though it were mana of any color to cast spells this way. */

/* CARD_ID_XORN	23466
Xorn	|2|R
Creature - Elemental 3/2
If you would create one or more Treasure tokens, instead create those tokens plus an additional Treasure token. */

/* CARD_ID_YOU_COME_TO_A_RIVER	23467
You Come to a River	|1|U
Instant
Choose one -
* Fight the Current - Return target nonland permanent to its owner's hand.
* Find a Crossing - Target creature gets +1/+0 until end of turn and can't be blocked this turn. */

/* CARD_ID_YOU_COME_TO_THE_GNOLL_CAMP	23468
You Come to the Gnoll Camp	|1|R
Instant
Choose one -
* Intimidate Them - Up to two target creatures can't block this turn.
* Fend Them Off - Target creature gets +3/+1 until end of turn. */

/* CARD_ID_YOU_FIND_SOME_PRISONERS	23469
You Find Some Prisoners	|1|R
Instant
Choose one -
* Break Their Chains - Destroy target artifact.
* Interrogate Them - Exile the top three cards of target opponent's library. Choose one of them. Until the end of your next turn, you may play that card, and you may spend mana as though it were mana of any color to cast it. */

/* CARD_ID_YOU_FIND_A_CURSED_IDOL	23470
You Find a Cursed Idol	|1|G
Sorcery
Choose one -
* Smash It - Destroy target artifact.
* Lift the Curse - Destroy target enchantment.
* Steal Its Eyes - Create a Treasure token and venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_YOU_FIND_THE_VILLAINS_LAIR	23471
You Find the Villains' Lair	|1|U|U
Instant
Choose one -
* Foil Their Scheme - Counter target spell.
* Learn Their Secrets - Draw two cards, then discard two cards. */

/* CARD_ID_YOU_HAPPEN_ON_A_GLADE	23472
You Happen On a Glade	|2|G
Instant
Choose one -
* Journey On - Search your library for up to two basic land cards, reveal them, put them into your hand, then shuffle.
* Make Camp - Return target permanent card from your graveyard to your hand. */

/* CARD_ID_YOU_HEAR_SOMETHING_ON_WATCH	23473
You Hear Something on Watch	|1|W
Instant
Choose one -
* Rouse the Party - Creatures you control get +1/+1 until end of turn.
* Set Off Traps - This spell deals 5 damage to target attacking creature. */

/* CARD_ID_YOU_MEET_IN_A_TAVERN	23474
You Meet in a Tavern	|2|G|G
Sorcery
Choose one -
* Form a Party - Look at the top five cards of your library. You may reveal any number of creature cards from among them and put them into your hand. Put the rest on the bottom of your library in a random order.
* Start a Brawl - Creatures you control get +2/+2 until end of turn. */

/* CARD_ID_YOU_SEE_A_GUARD_APPROACH	23475
You See a Guard Approach	|U
Instant
Choose one -
* Distract the Guard - Tap target creature.
* Hide - Target creature you control gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.) */

/* CARD_ID_YOU_SEE_A_PAIR_OF_GOBLINS	23476
You See a Pair of Goblins	|2|R
Instant
Choose one -
* Charge Them - Creatures you control get +2/+0 until end of turn.
* Befriend Them - Create two 1/1 |Sred Goblin creature tokens. */

/* CARD_ID_YOURE_AMBUSHED_ON_THE_ROAD	23477
You're Ambushed on the Road	|W
Instant
Choose one -
* Make a Retreat - Return target creature you control to its owner's hand.
* Stand and Fight - Target creature gets +1/+3 until end of turn. */

/* CARD_ID_YUAN_TI_FANG_BLADE	23478
Yuan-Ti Fang-Blade	|2|B
Creature - Snake Rogue 2/2
Deathtouch
Whenever ~ deals combat damage to a player, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_YUAN_TI_MALISON	23479
Yuan-Ti Malison	|1|U
Creature - Snake Rogue 2/1
~ can't be blocked as long as it's attacking alone.
Whenever ~ deals combat damage to a player, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_ZALTO_FIRE_GIANT_DUKE	23480
Zalto, Fire Giant Duke	|3|R|R
Legendary Creature - Giant Barbarian 7/3
Trample
Whenever ~ is dealt damage, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_ZARIEL_ARCHDUKE_OF_AVERNUS	23481
Zariel, Archduke of Avernus	|2|R|R
Legendary Planeswalker - Zariel (4)
+1: Creatures you control get +1/+0 and gain haste until end of turn.
0: Create a 1/1 |Sred Devil creature token with "When this creature dies, it deals 1 damage to any target."
-6: You get an emblem with "At the end of the first combat phase on your turn, untap target creature you control. After this phase, there is an additional combat phase." */

/* CARD_ID_ZARIEL_ARCHDUKE_OF_AVERNUS_EMBLEM	23482
Zariel, Archduke of Avernus Emblem	""
Emblem - Zariel
At the end of the first combat phase on your turn, untap target creature you control. After this phase, there is an additional combat phase. */

/* CARD_ID_ZOMBIE_OGRE	23483
Zombie Ogre	|3|B|B
Creature - Zombie Ogre 3/5
At the beginning of your end step, if a creature died this turn, venture into the dungeon. (Enter the first room or advance to the next room.) */

/******************************
 * Forgotten Realms Commander *
 ******************************/

/* CARD_ID_ARCANE_ENDEAVOR	23484
Arcane Endeavor	|5|U|U
Sorcery
Roll two d8 and choose one result. Draw cards equal to that result. Then you may cast an instant or sorcery spell with mana value less than or equal to the other result from your hand without paying its mana cost. */

/* CARD_ID_BAG_OF_DEVOURING	23485
Bag of Devouring	|B
Artifact
Whenever you sacrifice another nontoken artifact or creature, exile it.
|2, |T, Sacrifice another artifact or creature: Draw a card.
|3, |T, Sacrifice ~: Roll a d10. Return up to X cards from among cards exiled with ~ to their owners' hands, where X is the result. */

/* CARD_ID_BAG_OF_TRICKS	23486
Bag of Tricks	|1|G
Artifact
|4|G, |T: Roll a d8. Reveal cards from the top of your library until you reveal a creature card with mana value equal to the result. Put that card onto the battlefield and the rest on the bottom of your library in a random order. */

/* CARD_ID_BELT_OF_GIANT_STRENGTH	23487
Belt of Giant Strength	|1|G
Artifact - Equipment
Equipped creature has base power and toughness 10/10.
Equip |10. This ability costs |X less to activate, where X is the power of the creature it targets. */

/* CARD_ID_BERSERKERS_FRENZY	23488
Berserker's Frenzy	|2|R
Instant
Cast this spell only before combat or during combat before blockers are declared.
Roll two d20 and ignore the lower roll.
1-14 | Choose any number of creatures. They block this turn if able.
15-20 | You choose which creatures block this turn and how those creatures block. */

/* CARD_ID_BUCKNARDS_EVERFULL_PURSE	23489
Bucknard's Everfull Purse	|2
Artifact
|1, |T: Roll a d4 and create a number of Treasure tokens equal to the result. The player to your right gains control of ~. */

/* CARD_ID_CATTI_BRIE_OF_MITHRAL_HALL	23490
Catti-brie of Mithral Hall	|G|W
Legendary Creature - Human Archer 2/2
First strike, reach
Whenever ~ attacks, put a +1/+1 counter on it for each Equipment attached to it.
|1, Remove all +1/+1 counters from ~: It deals X damage to target attacking or blocking creature an opponent controls, where X is the number of counters removed this way. */

/* CARD_ID_CHAOS_DRAGON	23491
Chaos Dragon	|1|R|R
Creature - Dragon 4/4
Flying, haste
~ attacks each combat if able.
At the beginning of combat on your turn, each player rolls a d20. If one or more opponents had the highest result, ~ can't attack those players or planeswalkers they control this combat. */

/* CARD_ID_CLAY_GOLEM	23492
Clay Golem	|4
Artifact Creature - Golem 4/4
|6, Roll a d8: Monstrosity X, where X is the result. (If this creature isn't monstrous, put X +1/+1 counters on it and it becomes monstrous.)
Berserk - When ~ becomes monstrous, destroy target permanent. */

/* CARD_ID_COMPONENT_POUCH	23493
Component Pouch	|3
Artifact
|T, Remove a component counter from ~: Add two mana of different colors.
|T: Roll a d20.
1-9 | Put a component counter on ~.
10-20 | Put two component counters on ~. */

/* CARD_ID_DANSE_MACABRE	23494
Danse Macabre	|3|B|B
Sorcery
Each player sacrifices a nontoken creature. Roll a d20 and add the toughness of the creature you sacrificed this way.
1-14 | Return a creature card put into a graveyard this way to the battlefield under your control.
15+ | Return up to two creature cards put into graveyards this way to the battlefield under your control. */

/* CARD_ID_DEATH_TYRANT	23495
Death Tyrant	|4|B
Creature - Beholder Skeleton 4/6
Menace
Negative Energy Cone - Whenever an attacking creature you control or a blocking creature an opponent controls dies, create a 2/2 |Sblack Zombie creature token.
|5|B: Return ~ from your graveyard to the battlefield tapped. */

/* CARD_ID_DIVINERS_PORTENT	23496
Diviner's Portent	|X|U|U|U
Instant
Roll a d20 and add the number of cards in your hand.
1-14 | Draw X cards.
15+ | Scry X, then draw X cards. */

/* CARD_ID_DRAGONBORN_CHAMPION	23497
Dragonborn Champion	|2|R|G
Creature - Dragon Warrior 5/3
Trample
Whenever a source you control deals 5 or more damage to a player, draw a card. */

/* CARD_ID_DRUID_OF_PURIFICATION	23498
Druid of Purification	|3|G
Creature - Human Druid 2/3
When ~ enters the battlefield, starting with you, each player may choose an artifact or enchantment you don't control. Destroy each permanent chosen this way. */

/* CARD_ID_EBONY_FLY	23499
Ebony Fly	|2
Artifact
~ enters the battlefield tapped.
|T: Add |C.
|4: Roll a d6. Until end of turn, you may have ~ become an X/X Insect artifact creature with flying, where X is the result.
Whenever ~ attacks, another target attacking creature gains flying until end of turn. */

/* CARD_ID_EXTRACT_BRAIN	23500
Extract Brain	|X|U|B
Sorcery
Target opponent chooses X cards from their hand. Look at those cards. You may cast a spell from among them without paying its mana cost. */

/* CARD_ID_FEVERED_SUSPICION	23501
Fevered Suspicion	|6|B|R
Sorcery
Each opponent exiles cards from the top of their library until they exile a nonland card. You may cast any number of spells from among those nonland cards without paying their mana costs.
Rebound (If you cast this spell from your hand, exile it as it resolves. At the beginning of your next upkeep, you may cast this card from exile without paying its mana cost.) */

/* CARD_ID_FEY_STEED	23502
Fey Steed	|2|W|W
Creature - Elk 4/4
Whenever ~ attacks, another target attacking creature you control gains indestructible until end of turn.
Whenever a creature or planeswalker you control becomes the target of a spell or ability an opponent controls, you may draw a card. */

/* CARD_ID_FIENDLASH	23503
Fiendlash	|1|R
Artifact - Equipment
Equipped creature gets +2/+0 and has reach.
Whenever equipped creature is dealt damage, it deals damage equal to its power to target player or planeswalker.
Equip |2|R */

/* CARD_ID_GALEA_KINDLER_OF_HOPE	23504
Galea, Kindler of Hope	|1|G|W|U
Legendary Creature - Elf Knight 4/4
Vigilance
You may look at the top card of your library any time.
You may cast Aura and Equipment spells from the top of your library. When you cast an Equipment spell this way, it gains "When this Equipment enters the battlefield, attach it to target creature you control." */

/* CARD_ID_GRAVE_ENDEAVOR	23505
Grave Endeavor	|5|B|B
Instant
Roll two d10 and choose one result. Return a creature card from your graveyard to the battlefield with a number of +1/+1 counters on it equal to that result. Then each opponent loses X life and you gain X life, where X is the other result. */

/* CARD_ID_GRIM_HIRELING	23506
Grim Hireling	|3|B
Creature - Tiefling Rogue 3/2
Whenever one or more creatures you control deal combat damage to a player, create two Treasure tokens.
|B, Sacrifice X Treasures: Target creature gets -X/-X until end of turn. Activate only as a sorcery. */

/* CARD_ID_HELLISH_REBUKE	23507
Hellish Rebuke	|2|B
Instant
Until end of turn, permanents your opponents control gain "When this permanent deals damage to the player who cast ~, sacrifice this permanent. You lose 2 life." */

/* CARD_ID_HOLY_AVENGER	23508
Holy Avenger	|2|W
Artifact - Equipment
Equipped creature has double strike.
Whenever equipped creature deals combat damage, you may put an Aura card from your hand onto the battlefield attached to it.
Equip |2|W */

/* CARD_ID_HURL_THROUGH_HELL	23509
Hurl Through Hell	|2|B|R
Instant
Exile target creature. Until the end of your next turn, you may cast that card and you may spend mana as though it were mana of any color to cast that spell. */

/* CARD_ID_IMMOVABLE_ROD	23510
Immovable Rod	|W
Artifact
You may choose not to untap ~ during your untap step.
Whenever ~ becomes untapped, venture into the dungeon.
|3|W, |T: For as long as ~ remains tapped, another target permanent loses all abilities and can't attack or block. */

/* CARD_ID_INDOMITABLE_MIGHT	23511
Indomitable Might	|3|G
Enchantment - Aura
Flash
Enchant creature
Enchanted creature gets +3/+3.
Enchanted creature's controller may have it assign its combat damage as though it weren't blocked. */

/* CARD_ID_KARAZIKAR_THE_EYE_TYRANT	23512
Karazikar, the Eye Tyrant	|3|B|R
Legendary Creature - Beholder 5/5
Whenever you attack a player, tap target creature that player controls and goad it. (Until your next turn, that creature attacks each combat if able and attacks a player other than you if able.)
Whenever an opponent attacks another one of your opponents, you and the attacking player each draw a card and lose 1 life. */

/* CARD_ID_KLAUTHS_WILL	23513
Klauth's Will	|X|R|R|G
Instant
Choose one. If you control a commander as you cast this spell, you may choose both.
* Breathe Flame - ~ deals X damage to each creature without flying.
* Smash Relics - Destroy up to X target artifacts and/or enchantments. */

/* CARD_ID_KLAUTH_UNRIVALED_ANCIENT	23514
Klauth, Unrivaled Ancient	|5|R|G
Legendary Creature - Dragon 4/4
Flying, haste
Whenever ~ attacks, add X mana in any combination of colors, where X is the total power of attacking creatures. Spend this mana only to cast spells. Until end of turn, you don't lose this mana as steps and phases end. */

/* CARD_ID_LORCAN_WARLOCK_COLLECTOR	23515
Lorcan, Warlock Collector	|5|B|B
Legendary Creature - Devil 6/6
Flying
Whenever a creature card is put into an opponent's graveyard from anywhere, you may pay life equal to its mana value. If you do, put it onto the battlefield under your control. It's a Warlock in addition to its other types.
If a Warlock you control would die, exile it instead. */

/* CARD_ID_MADDENING_HEX	23516
Maddening Hex	|1|R|R
Enchantment - Aura Curse
Enchant player
Whenever enchanted player casts a noncreature spell, roll a d6. ~ deals damage to that player equal to the result. Then attach ~ to another one of your opponents chosen at random. */

/* CARD_ID_MANTLE_OF_THE_ANCIENTS	23517
Mantle of the Ancients	|3|W|W
Enchantment - Aura
Enchant creature you control
When ~ enters the battlefield, return any number of target Aura and/or Equipment cards that could be attached to enchanted creature from your graveyard to the battlefield attached to enchanted creature.
Enchanted creature gets +1/+1 for each Aura and Equipment attached to it. */

/* CARD_ID_MIDNIGHT_PATHLIGHTER	23518
Midnight Pathlighter	|2|W|U
Creature - Human Wizard 2/3
Creatures you control can't be blocked except by legendary creatures.
Whenever one or more creatures you control deal combat damage to a player, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_MINN_WILY_ILLUSIONIST	23519
Minn, Wily Illusionist	|1|U|U
Legendary Creature - Gnome Wizard 1/3
Whenever you draw your second card each turn, create a 1/1 |Sblue Illusion creature token with "This creature gets +1/+0 for each other Illusion you control."
Whenever an Illusion you control dies, you may put a permanent card with mana value less than or equal to that creature's power from your hand onto the battlefield. */

/* CARD_ID_NETHERESE_PUZZLE_WARD	23520
Netherese Puzzle-Ward	|3|U
Enchantment
Focus Beam - At the beginning of your upkeep, roll a d4. Scry X, where X is the result.
Perfect Illumination - Whenever you roll a die's highest natural result, draw a card. */

/* CARD_ID_NEVERWINTER_HYDRA	23521
Neverwinter Hydra	|X|X|G|G
Creature - Hydra 0/0
As ~ enters the battlefield, roll X d6. It enters with a number of +1/+1 counters on it equal to the total of those results.
Trample
Ward |4 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |4.) */

/* CARD_ID_NIHILOOR	23522
Nihiloor	|2|W|U|B
Legendary Creature - Horror 3/5
When ~ enters the battlefield, for each opponent, tap up to one untapped creature you control. When you do, gain control of target creature that player controls with power less than or equal to the tapped creature's power for as long as you control ~.
Whenever you attack with a creature an opponent owns, you gain 2 life and that player loses 2 life. */

/* CARD_ID_PHANTOM_STEED	23523
Phantom Steed	|3|U
Creature - Horse Illusion 4/3
Flash
When ~ enters the battlefield, exile another target creature you control until ~ leaves the battlefield.
Whenever ~ attacks, create a tapped and attacking token that's a copy of the exiled card, except it's an Illusion in addition to its other types. Sacrifice that token at end of combat. */

/* CARD_ID_PROSPER_TOME_BOUND	23524
Prosper, Tome-Bound	|2|B|R
Legendary Creature - Tiefling Warlock 1/4
Deathtouch
Mystic Arcanum - At the beginning of your end step, exile the top card of your library. Until the end of your next turn, you may play that card.
Pact Boon - Whenever you play a card from exile, create a Treasure token. */

/* CARD_ID_RADIANT_SOLAR	23525
Radiant Solar	|5|W
Creature - Angel 3/6
Flying, lifelink
Whenever ~ or another nontoken creature enters the battlefield under your control, venture into the dungeon. (Enter the first room or advance to the next room.)
|W, Discard ~: Venture into the dungeon and you gain 3 life. */

/* CARD_ID_RECKLESS_ENDEAVOR	23526
Reckless Endeavor	|5|R|R
Sorcery
Roll two d12 and choose one result. ~ deals damage equal to that result to each creature. Then create a number of Treasure tokens equal to the other result. */

/* CARD_ID_REVIVIFY	23527
Revivify	|2|W
Instant
Roll a d20 and add the number of creature cards in your graveyard that were put there from the battlefield this turn.
1-14 | Return all creature cards in your graveyard that were put there from the battlefield this turn to your hand.
15+ | Return those cards from your graveyard to the battlefield. */

/* CARD_ID_RIDE_THE_AVALANCHE	23528
Ride the Avalanche	|G|U
Instant
The next spell you cast this turn can be cast as though it had flash. When you cast your next spell this turn, put X +1/+1 counters on up to one target creature, where X is the mana value of that spell. */

/* CARD_ID_ROBE_OF_STARS	23529
Robe of Stars	|1|W
Artifact - Equipment
Equipped creature gets +0/+3.
Astral Projection - |1|W: Equipped creature phases out. (Treat it and anything attached to it as though they don't exist until its controller's next turn.)
Equip |1 */

/* CARD_ID_ROD_OF_ABSORPTION	23530
Rod of Absorption	|2|U
Artifact
Whenever a player casts an instant or sorcery spell, exile it instead of putting it into a graveyard as it resolves.
|X, |T, Sacrifice ~: You may cast any number of spells from among cards exiled with ~ with total mana value X or less without paying their mana costs. */

/* CARD_ID_SEFRIS_OF_THE_HIDDEN_WAYS	23531
Sefris of the Hidden Ways	|W|U|B
Legendary Creature - Human Wizard 2/3
Whenever one or more creature cards are put into your graveyard from anywhere, venture into the dungeon. This ability triggers only once each turn. (To venture into the dungeon, enter the first room or advance to the next room.)
Create Undead - Whenever you complete a dungeon, return target creature card from your graveyard to the battlefield. */

/* CARD_ID_SHARE_THE_SPOILS	23532
Share the Spoils	|1|R
Enchantment
When ~ enters the battlefield or an opponent loses the game, exile the top card of each player's library.
During each player's turn, that player may play a land or cast a spell from among cards exiled with ~, and they may spend mana as though it were mana of any color to cast that spell. When they do, exile the top card of their library. */

/* CARD_ID_SONG_OF_INSPIRATION	23533
Song of Inspiration	|3|G|G
Instant
Choose up to two target permanent cards in your graveyard. Roll a d20 and add the total mana value of those cards.
1-14 | Return those cards to your hand.
15+ | Return those cards to your hand. You gain life equal to their total mana value. */

/* CARD_ID_STORVALD_FROST_GIANT_JARL	23534
Storvald, Frost Giant Jarl	|4|G|W|U
Legendary Creature - Giant 7/7
Ward |3
Other creatures you control have ward |3.
Whenever ~ enters the battlefield or attacks, choose one or both -
* Target creature has base power and toughness 7/7 until end of turn.
* Target creature has base power and toughness 1/1 until end of turn. */

/* CARD_ID_SWORD_OF_HOURS	23535
Sword of Hours	|2
Artifact - Equipment
Whenever equipped creature attacks, put a +1/+1 counter on it.
Whenever equipped creature deals combat damage, roll a d12. If the result is greater than the damage dealt or the result is 12, double the number of +1/+1 counters on that creature.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_THOROUGH_INVESTIGATION	23536
Thorough Investigation	|2|W
Enchantment
Whenever you attack, investigate. (Create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
Whenever you sacrifice a Clue, venture into the dungeon. (Enter the first room or advance to the next room.) */

/* CARD_ID_UNDERDARK_RIFT	23537
Underdark Rift	""
Land
|T: Add |C.
|5, |T, Exile ~: Roll a d10. Put target artifact, creature, or planeswalker into its owner's library just beneath the top X cards of that library, where X is the result. Activate only as a sorcery. */

/* CARD_ID_VALIANT_ENDEAVOR	23538
Valiant Endeavor	|4|W|W
Sorcery
Roll two d6 and choose one result. Destroy each creature with power greater than or equal to that result. Then create a number of 2/2 |Swhite Knight creature tokens with vigilance equal to the other result. */

/* CARD_ID_VENGEFUL_ANCESTOR	23539
Vengeful Ancestor	|2|R|R
Creature - Spirit Dragon 3/4
Flying
Whenever ~ enters the battlefield or attacks, goad target creature. (Until your next turn, that creature attacks each combat if able and attacks a player other than you if able.)
Whenever a goaded creature attacks, it deals 1 damage to its controller. */

/* CARD_ID_VRONDISS_RAGE_OF_ANCIENTS	23540
Vrondiss, Rage of Ancients	|3|R|G
Legendary Creature - Dragon Barbarian 5/4
Enrage - Whenever ~ is dealt damage, you may create a 5/4 |Sred and |Sgreen Dragon Spirit creature token with "When this creature deals damage, sacrifice it."
Whenever you roll one or more dice, you may have ~ deal 1 damage to itself. */

/* CARD_ID_WAND_OF_ORCUS	23541
Wand of Orcus	|2|B
Legendary Artifact - Equipment
Whenever equipped creature attacks or blocks, it and Zombies you control gain deathtouch until end of turn.
Whenever equipped creature deals combat damage to a player, create that many 2/2 |Sblack Zombie creature tokens.
Equip |3 */

/* CARD_ID_WILD_ENDEAVOR	23542
Wild Endeavor	|4|G|G
Sorcery
Roll two d4 and choose one result. Create a number of 3/3 |Sgreen Beast creature tokens equal to that result. Then search your library for a number of basic land cards equal to the other result, put them onto the battlefield tapped, then shuffle. */

/* CARD_ID_WILD_MAGIC_SORCERER	23543
Wild-Magic Sorcerer	|3|R
Creature - Orc Shaman 4/3
The first spell you cast from exile each turn has cascade. (When you cast your first spell from exile, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom of your library in a random order.) */

/* CARD_ID_WINGED_BOOTS	23544
Winged Boots	|1|U
Artifact - Equipment
Equipped creature has flying and ward |4. (Whenever equipped creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |4.)
Equip |1 */

/* CARD_ID_WULFGAR_OF_ICEWIND_DALE	23545
Wulfgar of Icewind Dale	|3|R|G
Legendary Creature - Human Barbarian 4/4
Melee (Whenever this creature attacks, it gets +1/+1 until end of turn for each opponent you attacked this combat.)
If a creature you control attacking would cause a triggered ability of a permanent you control to trigger, that ability triggers an additional time. */
