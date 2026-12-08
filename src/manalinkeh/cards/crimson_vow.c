#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * (Well, unless they're a dfc and the other side isn't also marked.  And don't enable the backs, of course.)
 * Please change the comment if they're enabled. */

/* CARD_ID_AIM_FOR_THE_HEAD	23885
Aim for the Head	|2|B
Sorcery
Choose one -
* Exile target Zombie.
* Target opponent exiles two cards from their hand. */

/* CARD_ID_ALCHEMISTS_GAMBIT	23886
Alchemist's Gambit	|1|R|R
Sorcery
Cleave |4|U|U|R (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Take an extra turn after this one. During that turn, damage can't be prevented. [At the beginning of that turn's end step, you lose the game.]
Exile ~. */

/* CARD_ID_ALCHEMISTS_RETRIEVAL	23887
Alchemist's Retrieval	|U
Instant
Cleave |1|U (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Return target nonland permanent [you control] to its owner's hand. */

/* CARD_ID_ALLURING_SUITOR	23888
Alluring Suitor	|2|R	(front)
Creature - Vampire 2/3
When you attack with exactly two creatures, transform ~. */

/* CARD_ID_DEADLY_DANCER	23889
Deadly Dancer	""	(back)
Creature - Vampire 3/3
Trample
When this creature transforms into ~, add |R|R. Until end of turn, you don't lose this mana as steps and phases end.
|R|R: ~ and another target creature each get +1/+0 until end of turn. */

/* CARD_ID_ANCESTRAL_ANGER	23890
Ancestral Anger	|R
Sorcery
Target creature gains trample and gets +X/+0 until end of turn, where X is 1 plus the number of cards named ~ in your graveyard.
Draw a card. */

/* CARD_ID_ANCIENT_LUMBERKNOT	23891
Ancient Lumberknot	|2|B|G
Creature - Treefolk 1/4
Each creature you control with toughness greater than its power assigns combat damage equal to its toughness rather than its power. */

/* CARD_ID_ANGELIC_QUARTERMASTER	23892 == 0x200e472 card_expedition_raptor
Angelic Quartermaster	|3|W|W
Creature - Angel Soldier 3/3
Flying
When ~ enters the battlefield, put a +1/+1 counter on each of up to two other target creatures. */

/* CARD_ID_ANJE_MAID_OF_DISHONOR	23893
Anje, Maid of Dishonor	|2|B|R
Legendary Creature - Vampire 4/5
Whenever ~ and/or one or more other Vampires enter the battlefield under your control, create a Blood token. This ability triggers only once each turn. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|2, Sacrifice another creature or a Blood token: Each opponent loses 2 life and you gain 2 life. */

/* CARD_ID_APPRENTICE_SHARPSHOOTER	23894
Apprentice Sharpshooter	|2|G
Creature - Human Archer 1/4
Reach
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.) */

/* CARD_ID_ARCHGHOUL_OF_THRABEN	23895
Archghoul of Thraben	|2|B
Creature - Zombie Cleric 3/2
Whenever ~ or another Zombie you control dies, look at the top card of your library. If it's a Zombie card, you may reveal it and put it into your hand. If you don't put the card into your hand, you may put it into your graveyard. */

/* CARD_ID_ARM_THE_CATHARS	23896
Arm the Cathars	|1|W|W
Sorcery
Until end of turn, target creature gets +3/+3, up to one other target creature gets +2/+2, and up to one other target creature gets +1/+1. Those creatures gain vigilance until end of turn. */

/* CARD_ID_ASCENDANT_PACKLEADER	23897
Ascendant Packleader	|G
Creature - Wolf 2/1
~ enters the battlefield with a +1/+1 counter on it if you control a permanent with mana value 4 or greater.
Whenever you cast a spell with mana value 4 or greater, put a +1/+1 counter on ~. */

/* CARD_ID_BELLIGERENT_GUEST	23902
Belligerent Guest	|2|R
Creature - Vampire 3/2
Trample
Whenever ~ deals combat damage to a player, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_BIOLUME_EGG	23905
Biolume Egg	|2|U	(front)
Creature - Serpent Egg 0/4
Defender
When ~ enters the battlefield, scry 2.
When you sacrifice ~, return it to the battlefield transformed under its owner's control at the beginning of the next end step. */

/* CARD_ID_BIOLUME_SERPENT	23906
Biolume Serpent	""	(back)
Creature - Serpent 4/4
Sacrifice two |H1Islands: ~ can't be blocked this turn. */

/* CARD_ID_BLEED_DRY	23907
Bleed Dry	|2|B|B
Instant
Target creature gets -13/-13 until end of turn. If that creature would die this turn, exile it instead. */

/* CARD_ID_BLOOD_FOUNTAIN	23908
Blood Fountain	|B
Artifact
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|3|B, |T, Sacrifice ~: Return up to two target creature cards from your graveyard to your hand. */

/* CARD_ID_BLOOD_HYPNOTIST	23909
Blood Hypnotist	|2|R
Creature - Vampire 3/3
~ can't block.
Whenever you sacrifice one or more Blood tokens, target creature can't block this turn. This ability triggers only once each turn. */

/* CARD_ID_BLOOD_PETAL_CELEBRANT	23910
Blood Petal Celebrant	|1|R
Creature - Vampire 2/1
~ has first strike as long as it's attacking.
When ~ dies, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_BLOOD_SERVITOR	23911
Blood Servitor	|3
Artifact Creature - Construct 2/2
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_BLOOD_TOKEN	23912
Blood Token	""(token)
Artifact - Blood
|1, |T, Discard a card, Sacrifice this artifact: Draw a card. */

/* CARD_ID_BLOODCRAZED_SOCIALITE	23913
Bloodcrazed Socialite	|3|B
Creature - Vampire 3/3
Menace
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Whenever ~ attacks, you may sacrifice a Blood token. If you do, it gets +2/+2 until end of turn. */

/* CARD_ID_BLOODSWORN_SQUIRE	23914
Bloodsworn Squire	|3|B	(front)
Creature - Vampire Soldier 3/3
|1|B, Discard a card: ~ gains indestructible until end of turn. Tap it. Then if there are four or more creature cards in your graveyard, transform ~. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_BLOODSWORN_KNIGHT	23915
Bloodsworn Knight	""	(back)
Creature - Vampire Knight 100/100
~'s power and toughness are each equal to the number of creature cards in your graveyard.
|1|B, Discard a card: ~ gains indestructible until end of turn. Tap it. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_BLOODTITHE_HARVESTER	23916
Bloodtithe Harvester	|B|R
Creature - Vampire 3/2
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|T, Sacrifice ~: Target creature gets -X/-X until end of turn, where X is twice the number of Blood tokens you control. Activate only as a sorcery. */

/* CARD_ID_BLOODVIAL_PURVEYOR	23917
Bloodvial Purveyor	|2|B|B
Creature - Vampire 5/6
Flying, trample
Whenever an opponent casts a spell, that player creates a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Whenever ~ attacks, it gets +1/+0 until end of turn for each Blood token defending player controls. */

/* CARD_ID_BLOODY_BETRAYAL	23918
Bloody Betrayal	|2|R
Sorcery
Gain control of target creature until end of turn. Untap that creature. It gains haste until end of turn. Create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_BOARDED_WINDOW	23919
Boarded Window	|3
Artifact
Creatures attacking you get -1/-0.
At the beginning of each end step, if you were dealt 4 or more damage this turn, exile ~. */

/* CARD_ID_BRAMBLE_WURM	23920
Bramble Wurm	|6|G
Creature - Wurm 7/6
Reach, trample
When ~ enters the battlefield, you gain 5 life.
|2|G, Exile ~ from your graveyard: You gain 5 life. */

/* CARD_ID_BRIDES_GOWN	23921
Bride's Gown	|1|W
Artifact - Equipment
Equipped creature gets +2/+0. It gets an additional +0/+2 and has first strike as long as an Equipment named Groom's Finery is attached to a creature you control.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_BY_INVITATION_ONLY	23924
By Invitation Only	|3|W|W
Sorcery
Choose a number between 0 and 13. Each player sacrifices that many creatures. */

/* CARD_ID_CARTOGRAPHERS_SURVEY	23925
Cartographer's Survey	|3|G
Sorcery
Look at the top seven cards of your library. Put up to two land cards from among them onto the battlefield tapped. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_CATAPULT_FODDER	23926
Catapult Fodder	|2|B	(front)
Creature - Zombie 1/5
At the beginning of combat on your turn, if you control three or more creatures that each have toughness greater than their power, transform ~. */

/* CARD_ID_CATAPULT_CAPTAIN	23927
Catapult Captain	""	(back)
Creature - Zombie 2/6
|2|B, |T, Sacrifice another creature: Target opponent loses life equal to the sacrificed creature's toughness. */

/* CARD_ID_CEMETERY_DESECRATOR	23928
Cemetery Desecrator	|4|B|B
Creature - Zombie 4/4
Menace
When ~ enters the battlefield or dies, exile another card from a graveyard. When you do, choose one -
* Remove X counters from target permanent, where X is the mana value of the exiled card.
* Target creature an opponent controls gets -X/-X until end of turn, where X is the mana value of the exiled card. */

/* CARD_ID_CEMETERY_GATEKEEPER	23929
Cemetery Gatekeeper	|1|R
Creature - Vampire 2/1
First strike
When ~ enters the battlefield, exile a card from a graveyard.
Whenever a player plays a land or casts a spell, if it shares a card type with the exiled card, ~ deals 2 damage to that player. */

/* CARD_ID_CEMETERY_ILLUMINATOR	23930
Cemetery Illuminator	|1|U|U
Creature - Spirit 2/3
Flying
Whenever ~ enters the battlefield or attacks, exile a card from a graveyard.
You may look at the top card of your library any time.
Once each turn, you may cast a spell from the top of your library if it shares a card type with a card exiled with ~. */

/* CARD_ID_CEMETERY_PROTECTOR	23931
Cemetery Protector	|2|W|W
Creature - Human Soldier 3/4
Flash
When ~ enters the battlefield, exile a card from a graveyard.
Whenever you play a land or cast a spell, if it shares a card type with the exiled card, create a 1/1 |Swhite Human creature token. */

/* CARD_ID_CEMETERY_PROWLER	23932
Cemetery Prowler	|1|G|G
Creature - Wolf 3/4
Vigilance
Whenever ~ enters the battlefield or attacks, exile a card from a graveyard.
Spells you cast cost |1 less to cast for each card type they share with cards exiled with ~. */

/* CARD_ID_CEREMONIAL_KNIFE	23933
Ceremonial Knife	|1
Artifact - Equipment
Equipped creature gets +1/+0 and has "Whenever this creature deals combat damage, create a Blood token." (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_CHANDRA_DRESSED_TO_KILL	23934
Chandra, Dressed to Kill	|1|R|R
Legendary Planeswalker - Chandra (3)
+1: Add |R. ~ deals 1 damage to up to one target player or planeswalker.
+1: Exile the top card of your library. If it's |Sred, you may cast it this turn.
-7: Exile the top five cards of your library. You may cast |Sred spells from among them this turn. You get an emblem with "Whenever you cast a |Sred spell, this emblem deals X damage to any target, where X is the amount of mana spent to cast that spell." */

/* CARD_ID_CHANDRA_DRESSED_TO_KILL_EMBLEM	23935
Chandra, Dressed to Kill Emblem	""
Emblem - Chandra
Whenever you cast a |Sred spell, this emblem deals X damage to any target, where X is the amount of mana spent to cast that spell. */

/* CARD_ID_CHANGE_OF_FORTUNE	23936
Change of Fortune	|3|R
Sorcery
Discard your hand, then draw a card for each card you've discarded this turn. */

/* CARD_ID_CHILL_OF_THE_GRAVE	23939
Chill of the Grave	|2|U
Instant
This spell costs |1 less to cast if you control a Zombie.
Tap target creature. It doesn't untap during its controller's next untap step.
Draw a card. */

/* CARD_ID_CIRCLE_OF_CONFINEMENT	23940
Circle of Confinement	|1|W
Enchantment
When ~ enters the battlefield, exile target creature an opponent controls with mana value 3 or less until ~ leaves the battlefield.
Whenever an opponent casts a Vampire spell with the same name as a card exiled with ~, you gain 2 life. */

/* CARD_ID_CLOAKED_CADET	23941
Cloaked Cadet	|4|G
Creature - Human Ranger 2/4
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
Whenever one or more +1/+1 counters are put on one or more Humans you control, draw a card. This ability triggers only once each turn. */

/* CARD_ID_COBBLED_LANCER	23942
Cobbled Lancer	|U
Creature - Zombie Horse 3/3
As an additional cost to cast this spell, exile a creature card from your graveyard.
|3|U, Exile ~ from your graveyard: Draw a card. */

/* CARD_ID_CONCEALING_CURTAINS	23943
Concealing Curtains	|B	(front)
Creature - Wall 0/4
Defender
|2|B: Transform ~. Activate only as a sorcery. */

/* CARD_ID_REVEALING_EYE	23944
Revealing Eye	""	(back)
Creature - Eye Horror 3/4
Menace
When this creature transforms into ~, target opponent reveals their hand. You may choose a nonland card from it. If you do, that player discards that card, then draws a card. */

/* CARD_ID_CONSUMING_TIDE	23945
Consuming Tide	|2|U|U
Sorcery
Each player chooses a nonland permanent they control. Return all nonland permanents not chosen this way to their owners' hands. Then you draw a card for each opponent who has more cards in their hand than you. */

/* CARD_ID_COURIER_BAT	23946
Courier Bat	|2|B
Creature - Bat 2/2
Flying
When ~ enters the battlefield, if you gained life this turn, return up to one target creature card from your graveyard to your hand. */

/* CARD_ID_CRADLE_OF_SAFETY	23947 (== Starlit Mantle from Theros Beyond Death, but that's not in)
Cradle of Safety	|1|U
Enchantment - Aura
Flash
Enchant creature you control
When ~ enters the battlefield, enchanted creature gains hexproof until end of turn. (It can't be the target of spells or abilities your opponents control.)
Enchanted creature gets +1/+1. */

/* CARD_ID_CRAWLING_INFESTATION	23948
Crawling Infestation	|2|G
Enchantment
At the beginning of your upkeep, you may mill two cards. (You may put the top two cards of your library into your graveyard.)
Whenever one or more creature cards are put into your graveyard from anywhere during your turn, create a 1/1 |Sgreen Insect creature token. This ability triggers only once each turn. */

/* CARD_ID_CREEPY_PUPPETEER	23949
Creepy Puppeteer	|3|R
Creature - Human Rogue 4/3
Haste
Whenever ~ attacks, if you attacked with exactly one other creature this combat, you may have that creature's base power and toughness become 4/3 until end of turn. */

/* CARD_ID_CRUEL_WITNESS	23950
Cruel Witness	|2|U|U
Creature - Bird Horror 3/3
Flying
Whenever you cast a noncreature spell, look at the top card of your library. You may put that card into your graveyard. */

/* CARD_ID_CULTIVATOR_COLOSSUS	23951
Cultivator Colossus	|4|G|G|G
Creature - Plant Beast 100/100
Trample
~'s power and toughness are each equal to the number of lands you control.
When ~ enters the battlefield, you may put a land card from your hand onto the battlefield tapped. If you do, draw a card and repeat this process. */

/* CARD_ID_CURSE_OF_HOSPITALITY	23952
Curse of Hospitality	|2|R
Enchantment - Aura Curse
Enchant player
Creatures attacking enchanted player have trample.
Whenever a creature deals combat damage to enchanted player, that player exiles the top card of their library. Until end of turn, that creature's controller may play that card and they may spend mana as though it were mana of any color to cast that spell. */

/* CARD_ID_DAWNHART_DISCIPLE	23953
Dawnhart Disciple	|1|G
Creature - Human Warlock 2/2
Whenever another Human enters the battlefield under your control, ~ gets +1/+1 until end of turn. */

/* CARD_ID_DAWNHART_GEIST	23954
Dawnhart Geist	|1|W
Creature - Spirit Warlock 1/3
Whenever you cast an enchantment spell, you gain 2 life. */

/* CARD_ID_DAYBREAK_COMBATANTS	23955
Daybreak Combatants	|2|R
Creature - Human Warrior 2/2
Haste
When ~ enters the battlefield, target creature gets +2/+0 until end of turn. */

/* CARD_ID_DEATHCAP_GLADE	23956
Deathcap Glade	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |B or |G. */

/* CARD_ID_DEMONIC_BARGAIN	23957
Demonic Bargain	|2|B
Sorcery
Exile the top thirteen cards of your library, then search your library for a card. Put that card into your hand, then shuffle. */

/* CARD_ID_DESPERATE_FARMER	23958
Desperate Farmer	|2|B	(front)
Creature - Human Peasant 2/2
Lifelink
When another creature you control dies, transform ~. */

/* CARD_ID_DEPRAVED_HARVESTER	23959 == 0x200415c card_child_of_night
Depraved Harvester	""	(back)
Creature - Human Knight 4/3
Lifelink */

/* CARD_ID_DIG_UP	23960
Dig Up	|G
Sorcery
Cleave |1|B|B|G (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Search your library for a [basic land] card, [reveal it,] put it into your hand, then shuffle. */

/* CARD_ID_DIREGRAF_SCAVENGER	23961
Diregraf Scavenger	|3|B
Creature - Zombie Bear 2/3
Deathtouch
When ~ enters the battlefield, exile up to one target card from a graveyard. If a creature card was exiled this way, each opponent loses 2 life and you gain 2 life. */

/* CARD_ID_DIVER_SKAAB	23964
Diver Skaab	|3|U|U
Creature - Zombie 3/5
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, target creature's owner puts it on the top or bottom of their library. */

/* CARD_ID_DOLLHOUSE_OF_HORRORS	23965
Dollhouse of Horrors	|5
Artifact
|1, |T, Exile a creature card from your graveyard: Create a token that's a copy of the exiled card, except it's a 0/0 Construct artifact in addition to its other types and it has "This creature gets +1/+1 for each Construct you control." It gains haste until end of turn. Activate only as a sorcery. */

/* CARD_ID_DOMINATING_VAMPIRE	23966
Dominating Vampire	|1|R|R
Creature - Vampire 3/3
When ~ enters the battlefield, gain control of target creature with mana value less than or equal to the number of Vampires you control until end of turn. Untap that creature. It gains haste until end of turn. */

/* CARD_ID_DORMANT_GROVE	23967
Dormant Grove	|3|G	(front)
Enchantment
At the beginning of combat on your turn, put a +1/+1 counter on target creature you control. Then if that creature has toughness 6 or greater, transform ~. */

/* CARD_ID_GNARLED_GROVESTRIDER	23968 (== Serra's Guardian from Core Set 2019, but that's not in)
Gnarled Grovestrider	""	(back)
Creature - Treefolk 3/6
Vigilance
Other creatures you control have vigilance. */

/* CARD_ID_DRAGON_ILLUSION	23971
Dragon Illusion	""(token)
Creature - Dragon Illusion 100/100
Flying, haste */

/* CARD_ID_DREAD_FUGUE	23972
Dread Fugue	|B
Sorcery
Cleave |2|B (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Target player reveals their hand. You choose a nonland card from it [with mana value 2 or less]. That player discards that card. */

/* CARD_ID_DREADFEAST_DEMON	23973
Dreadfeast Demon	|5|B|B
Creature - Demon 6/6
Flying
At the beginning of your end step, sacrifice a non-Demon creature. If you do, create a token that's a copy of ~. */

/* CARD_ID_DREADLIGHT_MONSTROSITY	23974
Dreadlight Monstrosity	|4|U|U
Creature - Crab Horror 5/5
Ward |2 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |2.)
|3|U|U: ~ can't be blocked this turn. Activate only if you own a card in exile. */

/* CARD_ID_DREAMROOT_CASCADE	23975
Dreamroot Cascade	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |G or |U. */

/* CARD_ID_DREAMSHACKLE_GEIST	23976
Dreamshackle Geist	|1|U|U
Creature - Spirit 3/1
Flying
At the beginning of combat on your turn, choose up to one -
* Tap target creature.
* Target creature doesn't untap during its controller's next untap step. */

/* CARD_ID_DYING_TO_SERVE	23979
Dying to Serve	|2|B
Enchantment
Whenever you discard one or more cards, create a tapped 2/2 |Sblack Zombie creature token. This ability triggers only once each turn. */

/* CARD_ID_EDGARS_AWAKENING	23980
Edgar's Awakening	|3|B|B
Sorcery
Return target creature card from your graveyard to the battlefield.
When you discard ~, you may pay |B. When you do, return target creature card from your graveyard to your hand. */

/* CARD_ID_EDGAR_CHARMED_GROOM	23981
Edgar, Charmed Groom	|2|W|B	(front)
Legendary Creature - Vampire Noble 4/4
Other Vampires you control get +1/+1.
When ~ dies, return it to the battlefield transformed under its owner's control. */

/* CARD_ID_EDGAR_MARKOVS_COFFIN	23982
Edgar Markov's Coffin	""	(back)
Legendary Artifact
At the beginning of your upkeep, create a 1/1 |Swhite and |Sblack Vampire creature token with lifelink and put a bloodline counter on ~. Then if there are three or more bloodline counters on it, remove those counters and transform it. */

/* CARD_ID_END_THE_FESTIVITIES	23983
End the Festivities	|R
Sorcery
~ deals 1 damage to each opponent and each creature and planeswalker they control. */

/* CARD_ID_ERUTH_TORMENTED_PROPHET	23984
Eruth, Tormented Prophet	|1|U|R
Legendary Creature - Human Wizard 2/4
If you would draw a card, exile the top two cards of your library instead. You may play those cards this turn. */

/* CARD_ID_ESTWALD_SHIELDBASHER	23985
Estwald Shieldbasher	|3|W
Creature - Human Soldier 4/2
Whenever ~ attacks, you may pay |1. If you do, it gains indestructible until end of turn. (Damage and effects that say "destroy" don't destroy it.) */

/* CARD_ID_FALKENRATH_CELEBRANTS	23988
Falkenrath Celebrants	|4|R
Creature - Vampire 4/4
Menace (This creature can't be blocked except by two or more creatures.)
When ~ enters the battlefield, create two Blood tokens. (They're artifacts with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_FALKENRATH_FOREBEAR	23989
Falkenrath Forebear	|2|B
Creature - Vampire 3/1
Flying
~ can't block.
Whenever ~ deals combat damage to a player, create a Blood token.
|B, Sacrifice two Blood tokens: Return ~ from your graveyard to the battlefield. */

/* CARD_ID_FEAR_OF_DEATH	23990
Fear of Death	|1|U
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, mill two cards. (Put the top two cards of your library into your graveyard.)
Enchanted creature gets -X/-0, where X is the number of cards in your graveyard. */

/* CARD_ID_FELL_STINGER	23993
Fell Stinger	|2|B
Creature - Zombie Scorpion 3/2
Deathtouch
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, target player draws two cards and loses 2 life. */

/* CARD_ID_FIERCE_RETRIBUTION	23994
Fierce Retribution	|1|W
Instant
Cleave |5|W (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Destroy target [attacking] creature. */

/* CARD_ID_FLAME_BLESSED_BOLT	23995
Flame-Blessed Bolt	|R
Instant
~ deals 2 damage to target creature or planeswalker. If that creature or planeswalker would die this turn, exile it instead. */

/* CARD_ID_FLEETING_SPIRIT	23996
Fleeting Spirit	|1|W
Creature - Spirit 3/1
|W, Exile three cards from your graveyard: ~ gains first strike until end of turn.
Discard a card: Exile ~. Return it to the battlefield under its owner's control at the beginning of the next end step. */

/* CARD_ID_FLOURISHING_HUNTER	23997
Flourishing Hunter	|4|G|G
Creature - Wolf Spirit 6/6
When ~ enters the battlefield, you gain life equal to the greatest toughness among other creatures you control. */

/* CARD_ID_FOREBODING_STATUE	23998
Foreboding Statue	|3	(front)
Artifact Creature - Construct 1/2
|T: Add one mana of any color. Put an omen counter on ~.
At the beginning of your end step, if there are three or more omen counters on ~, untap it, then transform it. */

/* CARD_ID_FORSAKEN_THRESHER	23999
Forsaken Thresher	""	(back)
Artifact Creature - Construct 5/5
At the beginning of your precombat main phase, add one mana of any color. */

/* CARD_ID_FRENZIED_DEVILS	24000
Frenzied Devils	|4|R
Creature - Devil 3/3
Haste
Whenever you cast a noncreature spell, ~ gets +2/+2 until end of turn. */

/* CARD_ID_GEISTLIGHT_SNARE	24001
Geistlight Snare	|2|U
Instant
This spell costs |1 less to cast if you control a Spirit. It also costs |1 less to cast if you control an enchantment.
Counter target spell unless its controller pays |3. */

/* CARD_ID_GERALF_VISIONARY_STITCHER	24002
Geralf, Visionary Stitcher	|2|U
Legendary Creature - Human Wizard 1/4
Zombies you control have flying.
|U, |T, Sacrifice another nontoken creature: Create an X/X |Sblue Zombie creature token, where X is the sacrificed creature's toughness. */

/* CARD_ID_GIFT_OF_FANGS	24003
Gift of Fangs	|B
Enchantment - Aura
Enchant creature
Enchanted creature gets +2/+2 as long as it's a Vampire. Otherwise, it gets -2/-2. */

/* CARD_ID_GLORIOUS_SUNRISE	24004
Glorious Sunrise	|3|G|G
Enchantment
At the beginning of combat on your turn, choose one -
* Creatures you control get +1/+1 and gain trample until end of turn.
* Target land gains "|T: Add |G|G|G" until end of turn.
* Draw a card if you control a creature with power 3 or greater.
* You gain 3 life. */

/* CARD_ID_GLUTTONOUS_GUEST	24005
Gluttonous Guest	|2|B
Creature - Vampire 1/4
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Whenever you sacrifice a Blood token, you gain 1 life. */

/* CARD_ID_GRAF_REAVER	24006
Graf Reaver	|1|B
Creature - Zombie Warrior 3/3
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, destroy target planeswalker.
At the beginning of your upkeep, ~ deals 1 damage to you. */

/* CARD_ID_GRISLY_RITUAL	24007
Grisly Ritual	|5|B
Sorcery
Destroy target creature or planeswalker. Create two Blood tokens. (They're artifacts with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_GROLNOK_THE_OMNIVORE	24008
Grolnok, the Omnivore	|2|G|U
Legendary Creature - Frog 3/3
Whenever a Frog you control attacks, mill three cards.
Whenever a permanent card is put into your graveyard from your library, exile it with a croak counter on it.
You may play lands and cast spells from among cards you own in exile with croak counters on them. */

/* CARD_ID_GROOMS_FINERY	24009
Groom's Finery	|1|B
Artifact - Equipment
Equipped creature gets +2/+0. It gets an additional +0/+2 and has deathtouch as long as an Equipment named Bride's Gown is attached to a creature you control.
Equip |2 (|2: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_GRYFF_RIDER	24010
Gryff Rider	|2|W
Creature - Human Knight 2/1
Flying
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.) */

/* CARD_ID_GRYFFWING_CAVALRY	24011
Gryffwing Cavalry	|3|W
Creature - Human Knight 2/2
Flying
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
Whenever ~ attacks, you may pay |1|W. If you do, target attacking creature without flying gains flying until end of turn. */

/* CARD_ID_HALANA_AND_ALENA_PARTNERS	24014
Halana and Alena, Partners	|2|R|G
Legendary Creature - Human Ranger 2/3
First strike, reach
At the beginning of combat on your turn, put X +1/+1 counters on another target creature you control, where X is ~ and Alena's power. That creature gains haste until end of turn. */

/* CARD_ID_HALLOWED_HAUNTING	24015
Hallowed Haunting	|2|W|W
Enchantment
As long as you control seven or more enchantments, creatures you control have flying and vigilance.
Whenever you cast an enchantment spell, create a |Swhite Spirit Cleric creature token with "This creature's power and toughness are each equal to the number of Spirits you control." */

/* CARD_ID_HAMLET_VANGUARD	24016
Hamlet Vanguard	|2|G
Creature - Human Warrior 1/1
Ward |2 (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays |2.)
~ enters the battlefield with two +1/+1 counters on it for each other nontoken Human you control. */

/* CARD_ID_HEADLESS_RIDER	24017
Headless Rider	|2|B
Creature - Zombie 3/1
Whenever ~ or another nontoken Zombie you control dies, create a 2/2 |Sblack Zombie creature token. */

/* CARD_ID_HENRIKA_DOMNATHI	24018
Henrika Domnathi	|2|B|B	(front)
Legendary Creature - Vampire 1/3
Flying
At the beginning of combat on your turn, choose one that hasn't been chosen -
* Each player sacrifices a creature.
* You draw a card and you lose 1 life.
* Transform ~. */

/* CARD_ID_HENRIKA_INFERNAL_SEER	24019
Henrika, Infernal Seer	""	(back)
Legendary Creature - Vampire 3/4
Flying, deathtouch, lifelink
|1|B|B: Each creature you control with flying, deathtouch, and/or lifelink gets +1/+0 until end of turn. */

/* CARD_ID_HERON_OF_HOPE	24020
Heron of Hope	|3|W
Creature - Bird 2/3
Flying
If you would gain life, you gain that much life plus 1 instead.
|1|W: ~ gains lifelink until end of turn. */

/* CARD_ID_HERON_BLESSED_GEIST	24021
Heron-Blessed Geist	|4|W
Creature - Spirit 3/3
Flying
|3|W, Exile ~ from your graveyard: Create two 1/1 |Swhite Spirit creature tokens with flying. Activate only if you control an enchantment and only as a sorcery. */

/* CARD_ID_HIVEHEART_SHAMAN	24022
Hiveheart Shaman	|3|G
Creature - Human Shaman 3/5
Whenever ~ attacks, you may search your library for a basic land card that doesn't share a land type with a land you control, put that card onto the battlefield, then shuffle.
|5|G: Create a 1/1 |Sgreen Insect creature token. Put X +1/+1 counters on it, where X is the number of basic land types among lands you control. Activate only as a sorcery. */

/* CARD_ID_HONEYMOON_HEARSE	24023
Honeymoon Hearse	|2|R
Artifact - Vehicle 5/5
Trample
Tap two untapped creatures you control: ~ becomes an artifact creature until end of turn. */

/* CARD_ID_HONORED_HEIRLOOM	24024
Honored Heirloom	|3
Artifact
|T: Add one mana of any color.
|2, |T: Exile target card from a graveyard. */

/* CARD_ID_HOPEFUL_INITIATE	24027
Hopeful Initiate	|W
Creature - Human Warlock 1/2
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
|2|W, Remove two +1/+1 counters from among creatures you control: Destroy target artifact or enchantment. */

/* CARD_ID_HOWLING_MOON	24028
Howling Moon	|2|G
Enchantment
At the beginning of combat on your turn, target Wolf or Werewolf you control gets +2/+2 until end of turn.
Whenever an opponent casts their second spell each turn, create a 2/2 |Sgreen Wolf creature token. */

/* CARD_ID_HULLBREAKER_HORROR	24031
Hullbreaker Horror	|5|U|U
Creature - Kraken Horror 7/8
Flash
This spell can't be countered.
Whenever you cast a spell, choose up to one -
* Return target spell you don't control to its owner's hand.
* Return target nonland permanent to its owner's hand. */

/* CARD_ID_HUNGRY_RIDGEWOLF	24032
Hungry Ridgewolf	|1|R
Creature - Wolf 2/2
As long as you control another Wolf or Werewolf, ~ gets +1/+0 and has trample. */

/* CARD_ID_INNOCENT_TRAVELER	24037
Innocent Traveler	|2|B|B	(front)
Creature - Human 1/3
At the beginning of your upkeep, any opponent may sacrifice a creature. If no one does, transform ~. */

/* CARD_ID_MALICIOUS_INVADER	24038
Malicious Invader	""	(back)
Creature - Vampire 3/3
Flying
~ gets +2/+0 as long as an opponent controls a Human. */

/* CARD_ID_INSPIRED_IDEA	24039
Inspired Idea	|2|U
Sorcery
Cleave |3|U|U (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Draw three cards. [Your maximum hand size is reduced by three for the rest of the game.] */

/* CARD_ID_INTO_THE_NIGHT	24040
Into the Night	|3|R
Sorcery
It becomes night. Discard any number of cards, then draw that many cards plus one. */

/* CARD_ID_INVESTIGATORS_JOURNAL	24041
Investigator's Journal	|2
Artifact - Clue
~ enters the battlefield with a number of suspect counters on it equal to the greatest number of creatures a player controls.
|2, |T, Remove a suspect counter from ~: Draw a card.
|2, Sacrifice ~: Draw a card. */

/* CARD_ID_JACOB_HAUKEN_INSPECTOR	24042
Jacob Hauken, Inspector	|1|U	(front)
Legendary Creature - Human Advisor 0/2
|T: Draw a card, then exile a card from your hand face down. You may look at that card for as long as it remains exiled. You may pay |4|U|U. If you do, transform ~. */

/* CARD_ID_HAUKENS_INSIGHT	24043
Hauken's Insight	""	(back)
Legendary Enchantment
At the beginning of your upkeep, exile the top card of your library face down. You may look at that card for as long as it remains exiled.
Once during each of your turns, you may play a land or cast a spell from among the cards exiled with this permanent without paying its mana cost. */

/* CARD_ID_KAYA_GEIST_HUNTER	24046
Kaya, Geist Hunter	|1|W|B
Legendary Planeswalker - Kaya (3)
+1: Creatures you control gain deathtouch until end of turn. Put a +1/+1 counter on up to one target creature token you control.
-2: Until end of turn, if one or more tokens would be created under your control, twice that many of those tokens are created instead.
-6: Exile all cards from all graveyards, then create a 1/1 |Swhite Spirit creature token with flying for each card exiled this way. */

/* CARD_ID_KESSIG_FLAMEBREATHER	24047 (== Firebrand Archer from Hour of Devastation, but that's not in)
Kessig Flamebreather	|1|R
Creature - Human Shaman 1/3
Whenever you cast a noncreature spell, ~ deals 1 damage to each opponent. */

/* CARD_ID_KESSIG_WOLFRIDER	24048
Kessig Wolfrider	|R
Creature - Human Knight 1/2
Menace
|2|R, |T, Exile three cards from your graveyard: Create a 3/2 |Sred Wolf creature token. */

/* CARD_ID_LACERATE_FLESH	24051
Lacerate Flesh	|4|R
Sorcery
~ deals 4 damage to target creature. Create a number of Blood tokens equal to the amount of excess damage dealt to that creature this way. (They're artifacts with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_LAID_TO_REST	24052
Laid to Rest	|3|G
Enchantment
Whenever a Human you control dies, draw a card.
Whenever a creature you control with a +1/+1 counter on it dies, you gain 2 life. */

/* CARD_ID_LANTERN_FLARE	24057
Lantern Flare	|1|W
Instant
Cleave |X|R|W (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
~ deals X damage to target creature or planeswalker and you gain X life. [X is the number of creatures you control.] */

/* CARD_ID_LANTERN_OF_THE_LOST	24058
Lantern of the Lost	|1
Artifact
When ~ enters the battlefield, exile target card from a graveyard.
|1, |T, Exile ~: Exile all cards from all graveyards, then draw a card. */

/* CARD_ID_LIGHTNING_WOLF	24059
Lightning Wolf	|3|R
Creature - Wolf 4/3
|1|R: ~ gains first strike until end of turn. Activate only as a sorcery. */

/* CARD_ID_LUNAR_REJECTION	24060
Lunar Rejection	|1|U
Instant
Cleave |3|U (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Return target [Wolf or Werewolf] creature to its owner's hand.
Draw a card. */

/* CARD_ID_MAGMA_PUMMELER	24061
Magma Pummeler	|X|R|R
Creature - Elemental 0/0
~ enters the battlefield with X +1/+1 counters on it.
If damage would be dealt to ~ while it has a +1/+1 counter on it, prevent that damage and remove that many +1/+1 counters from it. When one or more counters are removed from ~ this way, it deals that much damage to any target. */

/* CARD_ID_MANAFORM_HELLKITE	24062
Manaform Hellkite	|2|R|R
Creature - Dragon 4/4
Flying
Whenever you cast a noncreature spell, create an X/X |Sred Dragon Illusion creature token with flying and haste, where X is the amount of mana spent to cast that spell. Exile that token at the beginning of the next end step. */

/* CARD_ID_MARKOV_PURIFIER	24063
Markov Purifier	|1|W|B
Creature - Vampire Cleric 2/3
Lifelink
At the beginning of your end step, if you gained life this turn, you may pay |2. If you do, draw a card. */

/* CARD_ID_MARKOV_RETRIBUTION	24064
Markov Retribution	|2|R
Sorcery
Choose one or both -
* Creatures you control get +1/+0 until end of turn.
* Target Vampire you control deals damage equal to its power to another target creature. */

/* CARD_ID_MARKOV_WALTZER	24065
Markov Waltzer	|2|R|W
Creature - Vampire 1/3
Flying, haste
At the beginning of combat on your turn, up to two target creatures you control each get +1/+0 until end of turn. */

/* CARD_ID_MASSIVE_MIGHT	24066 == 0x200db6c card_tread_upon
Massive Might	|G
Instant
Target creature gets +2/+2 and gains trample until end of turn. */

/* CARD_ID_MILITIA_RALLIER	24067
Militia Rallier	|2|W
Creature - Human Soldier 3/3
~ can't attack alone.
Whenever ~ attacks, untap target creature. */

/* CARD_ID_MINDLEECH_GHOUL	24068
Mindleech Ghoul	|1|B
Creature - Zombie 2/2
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, each opponent exiles a card from their hand. */

/* CARD_ID_MOLDGRAF_MILLIPEDE	24073
Moldgraf Millipede	|4|G
Creature - Insect Horror 2/2
When ~ enters the battlefield, mill three cards, then put a +1/+1 counter on ~ for each creature card in your graveyard. (To mill a card, put the top card of your library into your graveyard.) */

/* CARD_ID_NATURES_EMBRACE	24074
Nature's Embrace	|2|G
Enchantment - Aura
Enchant creature or land
As long as enchanted permanent is a creature, it gets +2/+2.
As long as enchanted permanent is a land, it has "|T: Add two mana of any one color." */

/* CARD_ID_NEBELGAST_BEGUILER	24075 == 0x200a543 card_squall_drifter
Nebelgast Beguiler	|4|W
Creature - Spirit 2/5
|W, |T: Tap target creature. */

/* CARD_ID_NECRODUALITY	24076
Necroduality	|3|U
Enchantment
Whenever a nontoken Zombie enters the battlefield under your control, create a token that's a copy of that creature. */

/* CARD_ID_NURTURING_PRESENCE	24077
Nurturing Presence	|1|W
Enchantment - Aura
Enchant creature
Enchanted creature has "Whenever a creature enters the battlefield under your control, this creature gets +1/+1 until end of turn."
When ~ enters the battlefield, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_ODRIC_BLOOD_CURSED	24080
Odric, Blood-Cursed	|1|R|W
Legendary Creature - Vampire Soldier 3/3
When ~ enters the battlefield, create X Blood tokens, where X is the number of abilities from among flying, first strike, double strike, deathtouch, haste, hexproof, indestructible, lifelink, menace, reach, trample, and vigilance found among creatures you control. (Count each ability only once.) */

/* CARD_ID_OLD_RUTSTEIN	24081
Old Rutstein	|1|B|G
Legendary Creature - Human Peasant 1/4
When ~ enters the battlefield or at the beginning of your upkeep, mill a card. If a land card is milled this way, create a Treasure token. If a creature card is milled this way, create a 1/1 |Sgreen Insect creature token. If a noncreature, nonland card is milled this way, create a Blood token. */

/* CARD_ID_OLIVIAS_ATTENDANTS	24082
Olivia's Attendants	|4|R|R
Creature - Vampire 6/6
Menace
Whenever ~ deals damage, create that many Blood tokens. (They're artifacts with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|2|R: ~ deals 1 damage to any target. */

/* CARD_ID_OLIVIA_CRIMSON_BRIDE	24083
Olivia, Crimson Bride	|4|B|R
Legendary Creature - Vampire Noble 3/4
Flying, haste
Whenever ~ attacks, return target creature card from your graveyard to the battlefield tapped and attacking. It gains "When you don't control a legendary Vampire, exile this creature." */

/* CARD_ID_OLLENBOCK_ESCORT	24084
Ollenbock Escort	|W
Creature - Human Cleric 1/1
Vigilance
Sacrifice ~: Target creature you control with a +1/+1 counter on it gains lifelink and indestructible until end of turn. */

/* CARD_ID_OVERCHARGED_AMALGAM	24085
Overcharged Amalgam	|2|U|U
Creature - Zombie Horror 3/3
Flash
Flying
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, counter target spell, activated ability, or triggered ability. */

/* CARD_ID_PACKSONG_PUP	24086
Packsong Pup	|1|G
Creature - Wolf 1/1
At the beginning of combat on your turn, if you control another Wolf or Werewolf, put a +1/+1 counter on ~.
When ~ dies, you gain life equal to its power. */

/* CARD_ID_PANICKED_BYSTANDER	24087
Panicked Bystander	|1|W	(front)
Creature - Human Peasant 2/2
Whenever ~ or another creature you control dies, you gain 1 life.
At the beginning of your end step, if you gained 3 or more life this turn, transform ~. */

/* CARD_ID_CACKLING_CULPRIT	24088
Cackling Culprit	""	(back)
Creature - Human Rogue 3/5
Whenever ~ or another creature you control dies, you gain 1 life.
|1|B: ~ gains deathtouch until end of turn. */

/* CARD_ID_PARASITIC_GRASP	24089
Parasitic Grasp	|1|B
Instant
Cleave |1|B|B (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
~ deals 3 damage to target [Human] creature. You gain 3 life. */

/* CARD_ID_PARISH_BLADE_TRAINEE	24090
Parish-Blade Trainee	|1|W
Creature - Human Soldier 1/2
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
When ~ dies, put its counters on target creature you control. */

/* CARD_ID_PATCHWORK_CRAWLER	24091
Patchwork Crawler	|1|U
Creature - Zombie Horror 1/2
|2|U: Exile target creature card from your graveyard and put a +1/+1 counter on ~.
~ has all activated abilities of all creature cards exiled with it. */

/* CARD_ID_PATH_OF_PERIL	24092
Path of Peril	|1|B|B
Sorcery
Cleave |4|W|B (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Destroy all creatures [with mana value 2 or less]. */

/* CARD_ID_PERSISTENT_SPECIMEN	24093
Persistent Specimen	|B
Creature - Skeleton 1/1
|2|B: Return ~ from your graveyard to the battlefield tapped. */

/* CARD_ID_PIERCING_LIGHT	24094
Piercing Light	|W
Instant
~ deals 2 damage to target attacking or blocking creature. Scry 1. (Look at the top card of your library. You may put that card on the bottom of your library.) */

/* CARD_ID_POINTED_DISCUSSION	24095
Pointed Discussion	|2|B
Sorcery
You draw two cards, lose 2 life, then create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_PYRE_SPAWN	24096 == 0x20049d6 card_pitchburn_devils
Pyre Spawn	|4|R|R
Creature - Elemental 6/4
When ~ dies, it deals 3 damage to any target. */

/* CARD_ID_RADIANT_GRACE	24097
Radiant Grace	|W	(front)
Enchantment - Aura
Enchant creature
Enchanted creature gets +1/+0 and has vigilance.
When enchanted creature dies, return ~ to the battlefield transformed under your control attached to target opponent. */

/* CARD_ID_RADIANT_RESTRAINTS	24098
Radiant Restraints	""	(back)
Enchantment - Aura Curse
Enchant player
Creatures enchanted player controls enter the battlefield tapped. */

/* CARD_ID_RAGGED_RECLUSE	24099
Ragged Recluse	|1|B	(front)
Creature - Human Peasant 2/1
At the beginning of your end step, if you discarded a card this turn, transform ~. */

/* CARD_ID_ODIOUS_WITCH	24100
Odious Witch	""	(back)
Creature - Human Warlock 3/3
Whenever ~ attacks, defending player loses 1 life and you gain 1 life. */

/* CARD_ID_RECKLESS_IMPULSE	24101
Reckless Impulse	|1|R
Sorcery
Exile the top two cards of your library. Until the end of your next turn, you may play those cards. */

/* CARD_ID_RECLUSIVE_TAXIDERMIST	24102
Reclusive Taxidermist	|1|G
Creature - Human Druid 1/2
~ gets +3/+2 as long as there are four or more creature cards in your graveyard.
|T: Add one mana of any color. */

/* CARD_ID_RENDING_FLAME	24103
Rending Flame	|2|R
Instant
~ deals 5 damage to target creature or planeswalker. If that permanent is a Spirit, ~ also deals 2 damage to that permanent's controller. */

/* CARD_ID_REPOSITORY_SKAAB	24104
Repository Skaab	|3|U
Creature - Zombie 3/3
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, return target instant or sorcery card from your graveyard to your hand. */

/* CARD_ID_RESISTANCE_SQUAD	24105
Resistance Squad	|2|W
Creature - Human Soldier 3/2
When ~ enters the battlefield, if you control another Human, draw a card. */

/* CARD_ID_RESTLESS_BLOODSEEKER	24106
Restless Bloodseeker	|1|B	(front)
Creature - Vampire 1/3
At the beginning of your end step, if you gained life this turn, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Sacrifice two Blood tokens: Transform ~. Activate only as a sorcery. */

/* CARD_ID_BLOODSOAKED_REVELER	24107
Bloodsoaked Reveler	""	(back)
Creature - Vampire 3/3
At the beginning of your end step, if you gained life this turn, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|4|B: Each opponent loses 2 life and you gain 2 life. */

/* CARD_ID_RETRIEVE	24108
Retrieve	|2|G
Sorcery
Return up to one target creature card and up to one target noncreature permanent card from your graveyard to your hand. Exile ~. */

/* CARD_ID_ROT_TIDE_GARGANTUA	24109
Rot-Tide Gargantua	|3|B|B
Creature - Zombie Kraken 5/4
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, each opponent sacrifices a creature. */

/* CARD_ID_RUNEBOUND_WOLF	24110
Runebound Wolf	|1|R
Creature - Wolf 2/2
|3|R, |T: ~ deals damage equal to the number of Wolves and Werewolves you control to target opponent. */

/* CARD_ID_RUNO_STROMKIRK	24111
Runo Stromkirk	|1|U|B	(front)
Legendary Creature - Vampire Cleric 1/4
Flying
When ~ enters the battlefield, put up to one target creature card from your graveyard on top of your library.
At the beginning of your upkeep, look at the top card of your library. You may reveal that card. If a creature card with mana value 6 or greater is revealed this way, transform ~. */

/* CARD_ID_KROTHUSS_LORD_OF_THE_DEEP	24112
Krothuss, Lord of the Deep	""	(back)
Legendary Creature - Kraken Horror 3/5
Flying
Whenever ~ attacks, create a tapped and attacking token that's a copy of another target attacking creature. If that creature is a Kraken, Leviathan, Octopus, or Serpent, create two of those tokens instead. */

/* CARD_ID_RURAL_RECRUIT	24113
Rural Recruit	|3|G
Creature - Human Peasant 1/1
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
When ~ enters the battlefield, create a 3/1 |Sgreen Boar creature token. */

/* CARD_ID_SANCTIFY	24114 == 0x2005e53 card_natural_end
Sanctify	|1|W
Sorcery
Destroy target artifact or enchantment. You gain 3 life. */

/* CARD_ID_SANGUINE_STATUETTE	24115
Sanguine Statuette	|1|R
Artifact
When ~ enters the battlefield, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Whenever you sacrifice a Blood token, you may have ~ become a 3/3 Vampire artifact creature with haste until end of turn. */

/* CARD_ID_SAVIOR_OF_OLLENBOCK	24116
Savior of Ollenbock	|1|W|W
Creature - Human Soldier 1/2
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
Whenever ~ trains, exile up to one other target creature from the battlefield or creature card from a graveyard.
When ~ leaves the battlefield, put the exiled cards onto the battlefield under their owners' control. */

/* CARD_ID_SAWBLADE_SLINGER	24117
Sawblade Slinger	|3|G
Creature - Human Archer 4/3
When ~ enters the battlefield, choose up to one -
* Destroy target artifact an opponent controls.
* ~ fights target Zombie an opponent controls. */

/* CARD_ID_SCATTERED_THOUGHTS	24118
Scattered Thoughts	|3|U
Instant
Look at the top four cards of your library. Put two of those cards into your hand and the rest into your graveyard. */

/* CARD_ID_SCREAMING_SWARM	24119
Screaming Swarm	|5|U
Creature - Bird Horror 4/4
Flying
Whenever you attack with one or more creatures, target player mills that many cards. (To mill a card, a player puts the top card of their library into their graveyard.)
|2|U: Put ~ from your graveyard into your library second from the top. */

/* CARD_ID_SELHOFF_ENTOMBER	24120
Selhoff Entomber	|1|U
Creature - Zombie 1/3
|T, Discard a creature card: Draw a card. */

/* CARD_ID_SERPENTINE_AMBUSH	24121
Serpentine Ambush	|1|U
Instant
Until end of turn, target creature becomes a |Sblue Serpent with base power and toughness 5/5. */

/* CARD_ID_SHATTERED_SANCTUM	24122
Shattered Sanctum	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |W or |B. */

/* CARD_ID_SHELTERING_BOUGHS	24123
Sheltering Boughs	|2|G
Enchantment - Aura
Enchant creature
When ~ enters the battlefield, draw a card.
Enchanted creature gets +1/+3. */

/* CARD_ID_SIGARDAS_IMPRISONMENT	24124
Sigarda's Imprisonment	|2|W
Enchantment - Aura
Enchant creature
Enchanted creature can't attack or block.
|4|W: Exile enchanted creature. Create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_SIGARDAS_SUMMONS	24125
Sigarda's Summons	|4|W|W
Enchantment
Creatures you control with +1/+1 counters on them have base power and toughness 4/4, have flying, and are Angels in addition to their other types. */

/* CARD_ID_SIGARDIAN_PALADIN	24126
Sigardian Paladin	|2|G|W
Creature - Human Knight 4/4
As long as you've put one or more +1/+1 counters on a creature this turn, ~ has trample and lifelink.
|1|G|W: Target creature you control with a +1/+1 counter on it gains trample and lifelink until end of turn. */

/* CARD_ID_SKULKING_KILLER	24127
Skulking Killer	|3|B
Creature - Vampire Assassin 4/2
When ~ enters the battlefield, target creature an opponent controls gets -2/-2 until end of turn if that opponent controls no other creatures. */

/* CARD_ID_SKULL_SKAAB	24128
Skull Skaab	|U|B
Creature - Zombie 2/2
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
Whenever a creature you control exploits a nontoken creature, create a 2/2 |Sblack Zombie creature token. */

/* CARD_ID_SKYWARP_SKAAB	24129
Skywarp Skaab	|3|U|U
Creature - Zombie Drake 2/5
Flying
When ~ enters the battlefield, you may exile two creature cards from your graveyard. If you do, draw a card. */

/* CARD_ID_SORIN_THE_MIRTHLESS	24131
Sorin the Mirthless	|2|B|B
Legendary Planeswalker - Sorin (4)
+1: Look at the top card of your library. You may reveal that card and put it into your hand. If you do, you lose life equal to its mana value.
-2: Create a 2/3 |Sblack Vampire creature token with flying and lifelink.
-7: ~ deals 13 damage to any target. You gain 13 life. */

/* CARD_ID_SOULCIPHER_BOARD	24132
Soulcipher Board	|1|U	(front)
Artifact
~ enters the battlefield with three omen counters on it.
|1|U, |T: Look at the top two cards of your library. Put one of them into your graveyard.
Whenever a creature card is put into your graveyard from anywhere, remove an omen counter from ~. Then if it has no omen counters on it, transform it. */

/* CARD_ID_CIPHERBOUND_SPIRIT	24133
Cipherbound Spirit	""	(back)
Creature - Spirit 3/2
Flying
~ can block only creatures with flying.
|3|U: Draw two cards, then discard a card. */

/* CARD_ID_SPIKED_RIPSAW	24134
Spiked Ripsaw	|2|G
Artifact - Equipment
Equipped creature gets +3/+3.
Whenever equipped creature attacks, you may sacrifice |Ha Forest. If you do, that creature gains trample until end of turn.
Equip |3 (|3: Attach to target creature you control. Equip only as a sorcery.) */

/* CARD_ID_SPIRIT_CLERIC	24135
Spirit Cleric	""(token)
Creature - Spirit Cleric 100/100
This creature's power and toughness are each equal to the number of Spirits you control. */

/* CARD_ID_SPORE_CRAWLER	24136 == 0x2004201 card_darkslick_drake
Spore Crawler	|2|G
Creature - Fungus 3/2
When ~ dies, draw a card. */

/* CARD_ID_SPOREBACK_WOLF	24137 (== Hardy Veteran from Rivals of Ixalan, but that's not in)
Sporeback Wolf	|1|G
Creature - Wolf 2/2
As long as it's your turn, ~ gets +0/+2. */

/* CARD_ID_STEELCLAD_SPIRIT	24138
Steelclad Spirit	|1|U
Creature - Spirit 3/3
Defender
Whenever an enchantment enters the battlefield under your control, ~ can attack this turn as though it didn't have defender. */

/* CARD_ID_STENSIA_UPRISING	24139
Stensia Uprising	|2|R|R
Enchantment
At the beginning of your end step, create a 1/1 |Sred Human creature token. Then if you control exactly thirteen permanents, you may sacrifice ~. When you do, it deals 7 damage to any target. */

/* CARD_ID_STITCHED_ASSISTANT	24140
Stitched Assistant	|2|U
Creature - Zombie 3/2
Exploit (When this creature enters the battlefield, you may sacrifice a creature.)
When ~ exploits a creature, scry 1, then draw a card. (To scry 1, look at the top card of your library, then you may put that card on the bottom of your library.) */

/* CARD_ID_STORMCARVED_COAST	24141
Stormcarved Coast	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |U or |R. */

/* CARD_ID_STORMCHASER_DRAKE	24142
Stormchaser Drake	|1|U
Creature - Drake 2/1
Flying
Whenever ~ becomes the target of a spell you control, draw a card. */

/* CARD_ID_SUNDOWN_PASS	24143
Sundown Pass	""
Land
~ enters the battlefield tapped unless you control two or more other lands.
|T: Add |R or |W. */

/* CARD_ID_SUPERNATURAL_RESCUE	24144
Supernatural Rescue	|3|W
Enchantment - Aura
This spell has flash as long as you control a Spirit.
When you cast this spell, tap up to two target creatures you don't control.
Enchant creature you control
Enchanted creature gets +1/+2. */

/* CARD_ID_SYPHON_ESSENCE	24145
Syphon Essence	|2|U
Instant
Counter target creature or planeswalker spell. Create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_THIRST_FOR_DISCOVERY	24146
Thirst for Discovery	|2|U
Instant
Draw three cards. Then discard two cards unless you discard a basic land card. */

/* CARD_ID_TORENS_FIST_OF_THE_ANGELS	24147
Torens, Fist of the Angels	|1|G|W
Legendary Creature - Human Cleric 2/2
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
Whenever you cast a creature spell, create a 1/1 |Sgreen and |Swhite Human Soldier creature token with training. */

/* CARD_ID_TOXIC_SCORPION	24148
Toxic Scorpion	|1|G
Creature - Scorpion 1/1
Deathtouch
When ~ enters the battlefield, another target creature you control gains deathtouch until end of turn. */

/* CARD_ID_TOXRILL_THE_CORROSIVE	24149
Toxrill, the Corrosive	|5|B|B
Legendary Creature - Slug Horror 7/7
At the beginning of each end step, put a slime counter on each creature you don't control.
Creatures you don't control get -1/-1 for each slime counter on them.
Whenever a creature you don't control with a slime counter on it dies, create a 1/1 |Sblack Slug creature token.
|U|B, Sacrifice a Slug: Draw a card. */

/* CARD_ID_TRAVELING_MINISTER	24150
Traveling Minister	|W
Creature - Human Cleric 1/1
|T: Target creature gets +1/+0 until end of turn. You gain 1 life. Activate only as a sorcery. */

/* CARD_ID_ULVENWALD_ODDITY	24153
Ulvenwald Oddity	|2|G|G	(front)
Creature - Beast 4/4
Trample, haste
|5|G|G: Transform ~. */

/* CARD_ID_ULVENWALD_BEHEMOTH	24154
Ulvenwald Behemoth	""	(back)
Creature - Beast Horror 8/8
Trample, haste
Other creatures you control get +1/+1 and have trample and haste. */

/* CARD_ID_UNDEAD_BUTLER	24155
Undead Butler	|1|B
Creature - Zombie 1/2
When ~ enters the battlefield, mill three cards. (Put the top three cards of your library into your graveyard.)
When ~ dies, you may exile it. When you do, return target creature card from your graveyard to your hand. */

/* CARD_ID_UNDYING_MALICE	24156
Undying Malice	|B
Instant
Until end of turn, target creature gains "When this creature dies, return it to the battlefield tapped under its owner's control with a +1/+1 counter on it." */

/* CARD_ID_UNHALLOWED_PHALANX	24157
Unhallowed Phalanx	|4|B
Creature - Zombie Soldier 1/13
~ enters the battlefield tapped. */

/* CARD_ID_UNHOLY_OFFICIANT	24158
Unholy Officiant	|W
Creature - Vampire Cleric 1/2
Vigilance
|4|W: Put a +1/+1 counter on ~. */

/* CARD_ID_VAMPIRE_SLAYER	24159
Vampire Slayer	|1|W
Creature - Human Soldier 2/2
Whenever ~ deals damage to a Vampire, destroy that creature. */

/* CARD_ID_VAMPIRES_KISS	24160
Vampire's Kiss	|1|B
Sorcery
Target player loses 2 life and you gain 2 life. Create two Blood tokens. (They're artifacts with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_VAMPIRES_VENGEANCE	24161
Vampires' Vengeance	|2|R
Instant
~ deals 2 damage to each non-Vampire creature. Create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_VILESPAWN_SPIDER	24162
Vilespawn Spider	|G|U
Creature - Spider 2/3
Reach
At the beginning of your upkeep, mill a card. (Put the top card of your library into your graveyard.)
|2|G|U, |T, Sacrifice ~: Create a 1/1 |Sgreen Insect creature token for each creature card in your graveyard. Activate only as a sorcery. */

/* CARD_ID_VOICE_OF_THE_BLESSED	24163
Voice of the Blessed	|W|W
Creature - Spirit Cleric 2/2
Whenever you gain life, put a +1/+1 counter on ~.
As long as ~ has four or more +1/+1 counters on it, it has flying and vigilance.
As long as ~ has ten or more +1/+1 counters on it, it has indestructible. */

/* CARD_ID_VOLDAREN_BLOODCASTER	24166
Voldaren Bloodcaster	|1|B	(front)
Creature - Vampire Wizard 2/1
Flying
Whenever ~ or another nontoken creature you control dies, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Whenever you create a Blood token, if you control five or more Blood tokens, transform ~. */

/* CARD_ID_BLOODBAT_SUMMONER	24167
Bloodbat Summoner	""	(back)
Creature - Vampire Wizard 3/3
Flying
At the beginning of combat on your turn, up to one target Blood token you control becomes a 2/2 |Sblack Bat creature with flying and haste in addition to its other types. */

/* CARD_ID_VOLDAREN_EPICURE	24168
Voldaren Epicure	|R
Creature - Vampire 1/1
When ~ enters the battlefield, it deals 1 damage to each opponent. Create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_VOLDAREN_ESTATE	24169
Voldaren Estate	""
Land
|T: Add |C.
|T, Pay 1 life: Add one mana of any color. Spend this mana only to cast a Vampire spell.
|5, |T: Create a Blood token. This ability costs |1 less to activate for each Vampire you control. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_VOLTAIC_VISIONARY	24170
Voltaic Visionary	|1|R	(front)
Creature - Human Wizard 3/1
|T: ~ deals 2 damage to you. Exile the top card of your library. You may play that card this turn. Activate only as a sorcery.
When you play a card exiled with ~, transform ~. */

/* CARD_ID_VOLT_CHARGED_BERSERKER	24171 == 0x2004ab7 card_vampire_interloper
Volt-Charged Berserker	""	(back)
Creature - Human Berserker 4/3
~ can't block. */

/* CARD_ID_WANDERING_MIND	24172
Wandering Mind	|1|U|R
Creature - Horror 2/1
Flying
When ~ enters the battlefield, look at the top six cards of your library. You may reveal a noncreature, nonland card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. */

/* CARD_ID_WANDERLIGHT_SPIRIT	24173 == 0x2004049 card_skywinder_drake
Wanderlight Spirit	|2|U
Creature - Spirit 2/3
Flying
~ can block only creatures with flying. */

/* CARD_ID_WASH_AWAY	24174
Wash Away	|U
Instant
Cleave |1|U|U (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Counter target spell [that wasn't cast from its owner's hand]. */

/* CARD_ID_WEDDING_ANNOUNCEMENT	24179
Wedding Announcement	|2|W	(front)
Enchantment
At the beginning of your end step, put an invitation counter on ~. If you attacked with two or more creatures this turn, draw a card. Otherwise, create a 1/1 |Swhite Human creature token. Then if ~ has three or more invitation counters on it, transform it. */

/* CARD_ID_WEDDING_FESTIVITY	24180 == 0x200cc7b card_gaeas_anthem
Wedding Festivity	""	(back)
Enchantment
Creatures you control get +1/+1. */

/* CARD_ID_WEDDING_INVITATION	24181
Wedding Invitation	|2
Artifact
When ~ enters the battlefield, draw a card.
|T, Sacrifice ~: Target creature can't be blocked this turn. If it's a Vampire, it also gains lifelink until end of turn. */

/* CARD_ID_WEDDING_SECURITY	24182
Wedding Security	|3|B|B
Creature - Vampire Soldier 4/4
Whenever ~ attacks, you may sacrifice a Blood token. If you do, put a +1/+1 counter on ~ and draw a card. */

/* CARD_ID_WELCOMING_VAMPIRE	24183
Welcoming Vampire	|2|W
Creature - Vampire 2/3
Flying
Whenever one or more other creatures with power 2 or less enter the battlefield under your control, draw a card. This ability triggers only once each turn. */

/* CARD_ID_WHISPERING_WIZARD	24184
Whispering Wizard	|3|U
Creature - Human Wizard 3/2
Whenever you cast a noncreature spell, create a 1/1 |Swhite Spirit creature token with flying. This ability triggers only once each turn. */

/* CARD_ID_WINGED_PORTENT	24185
Winged Portent	|1|U|U
Instant
Cleave |4|G|U (You may cast this spell for its cleave cost. If you do, remove the words in square brackets.)
Draw a card for each creature [with flying] you control. */

/* CARD_ID_WITCHS_WEB	24186
Witch's Web	|1|G
Instant
Target creature gets +3/+3 and gains reach until end of turn. Untap it. */

/* CARD_ID_WITNESS_THE_FUTURE	24187
Witness the Future	|2|U
Sorcery
Target player shuffles up to four target cards from their graveyard into their library. You look at the top four cards of your library, then put one of those cards into your hand and the rest on the bottom of your library in a random order. */

/* CARD_ID_WOLF_STRIKE	24188
Wolf Strike	|2|G
Instant
Target creature you control gets +2/+0 until end of turn if it's night. Then it deals damage equal to its power to target creature you don't control. */

/* CARD_ID_WRETCHED_THRONG	24191 == 0x200a1bf card_welkin_hawk
Wretched Throng	|1|U
Creature - Zombie Horror 2/1
When ~ dies, you may search your library for a card named ~, reveal it, put it into your hand, then shuffle. */

/*************************
 * Crimson Vow Commander *
 *************************/

/* CARD_ID_ARTERIAL_ALCHEMY	24192
Arterial Alchemy	|2|R
Enchantment
When ~ enters the battlefield, create a Blood token for each opponent you have. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
Blood tokens you control are Equipment in addition to their other types and have "Equipped creature gets +2/+0" and equip |2. */

/* CARD_ID_BREATH_OF_THE_SLEEPLESS	24193
Breath of the Sleepless	|3|U
Enchantment
You may cast Spirit spells as though they had flash.
Whenever you cast a creature spell during an opponent's turn, tap up to one target creature. */

/* CARD_ID_BREATHKEEPER_SERAPH	24194
Breathkeeper Seraph	|4|W|W
Creature - Angel 4/4
Flying, soulbond (You may pair this creature with another unpaired creature when either enters the battlefield. They remain paired for as long as you control both of them.)
As long as ~ is paired with another creature, each of those creatures has "When this creature dies, you may return it to the battlefield under its owner's control at the beginning of your next upkeep." */

/* CARD_ID_CROSSWAY_TROUBLEMAKERS	24195
Crossway Troublemakers	|5|B
Creature - Vampire 5/5
Attacking Vampires you control have deathtouch and lifelink.
Whenever a Vampire you control dies, you may pay 2 life. If you do, draw a card. */

/* CARD_ID_DISORDER_IN_THE_COURT	24196
Disorder in the Court	|X|W|U
Instant
Exile X target creatures, then investigate X times. Return the exiled cards to the battlefield tapped under their owners' control at the beginning of the next end step. (To investigate, create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_DONAL_HERALD_OF_WINGS	24197
Donal, Herald of Wings	|2|U|U
Legendary Creature - Human Wizard 3/3
Whenever you cast a nonlegendary creature spell with flying, you may copy it, except the copy is a 1/1 Spirit in addition to its other types. Do this only once each turn. (The copy becomes a token.) */

/* CARD_ID_DOOM_WEAVER	24198
Doom Weaver	|4|B|B
Creature - Spider Horror 1/8
Reach
Soulbond (You may pair this creature with another unpaired creature when either enters the battlefield. They remain paired for as long as you control both of them.)
As long as ~ is paired with another creature, each of those creatures has "When this creature dies, draw cards equal to its power." */

/* CARD_ID_DROGSKOL_REINFORCEMENTS	24199
Drogskol Reinforcements	|3|W
Creature - Spirit Soldier 2/2
Melee (Whenever this creature attacks, it gets +1/+1 until end of turn for each opponent you attacked this combat.)
Other Spirits you control have melee.
Prevent all noncombat damage that would be dealt to Spirits you control. */

/* CARD_ID_ETHEREAL_INVESTIGATOR	24200
Ethereal Investigator	|3|U
Creature - Spirit 2/3
Flying
When ~ enters the battlefield, investigate X times, where X is the number of opponents you have. (To investigate, create a colorless Clue artifact token with "|2, Sacrifice this artifact: Draw a card.")
Whenever you draw your second card each turn, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_GLASS_CAST_HEART	24201
Glass-Cast Heart	|2|B
Artifact
Whenever one or more Vampires you control attack, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.")
|B, |T, Pay 1 life: Create a 1/1 |Swhite and |Sblack Vampire creature token with lifelink.
|B|B, |T, Sacrifice ~ and thirteen Blood tokens: Each opponent loses 13 life and you gain 13 life. */

/* CARD_ID_HAUNTED_LIBRARY	24202
Haunted Library	|1|W
Enchantment
Whenever a creature an opponent controls dies, you may pay |1. If you do, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_HAUNTING_IMITATION	24203
Haunting Imitation	|2|U
Sorcery
Each player reveals the top card of their library. For each creature card revealed this way, create a token that's a copy of that card, except it's 1/1, it's a Spirit in addition to its other types, and it has flying. If no creature cards were revealed this way, return ~ to its owner's hand. */

/* CARD_ID_HOLLOWHENGE_OVERLORD	24204
Hollowhenge Overlord	|4|G|G
Creature - Wolf 4/4
Flash
At the beginning of your upkeep, for each creature you control that's a Wolf or a Werewolf, create a 2/2 |Sgreen Wolf creature token. */

/* CARD_ID_IMPERIOUS_MINDBREAKER	24205
Imperious Mindbreaker	|1|U|U
Creature - Human Wizard 1/4
Soulbond (You may pair this creature with another unpaired creature when either enters the battlefield. They remain paired for as long as you control both of them.)
As long as ~ is paired with another creature, each of those creatures has "Whenever this creature attacks, each opponent mills cards equal to its toughness." */

/* CARD_ID_IMPOSING_GRANDEUR	24206
Imposing Grandeur	|4|R
Sorcery
Each player may discard their hand and draw cards equal to the greatest mana value of a commander they own on the battlefield or in the command zone. */

/* CARD_ID_KAMBER_THE_PLUNDERER	24207
Kamber, the Plunderer	|3|B
Legendary Creature - Vampire Rogue 3/4
Partner with Laurine, the Diversion (When this creature enters the battlefield, target player may put Laurine into their hand from their library, then shuffle.)
Lifelink
Whenever a creature an opponent controls dies, you gain 1 life and create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_LAURINE_THE_DIVERSION	24208
Laurine, the Diversion	|2|R
Legendary Creature - Human Rogue 3/3
Partner with Kamber, the Plunderer (When this creature enters the battlefield, target player may put Kamber into their hand from their library, then shuffle.)
First strike
|2, Sacrifice an artifact or creature: Goad target creature. (Until your next turn, that creature attacks each combat if able and attacks a player other than you if able.) */

/* CARD_ID_MARKOV_ENFORCER	24209
Markov Enforcer	|4|R|R
Creature - Vampire Soldier 6/6
Whenever ~ or another Vampire enters the battlefield under your control, ~ fights up to one target creature an opponent controls.
Whenever a creature dealt damage by ~ this turn dies, create a Blood token. (It's an artifact with "|1, |T, Discard a card, Sacrifice this artifact: Draw a card.") */

/* CARD_ID_MIDNIGHT_ARSONIST	24210
Midnight Arsonist	|3|R
Creature - Vampire 3/2
When ~ enters the battlefield, destroy up to X target artifacts without mana abilities, where X is the number of Vampires you control. */

/* CARD_ID_MILLICENT_RESTLESS_REVENANT	24211
Millicent, Restless Revenant	|5|W|U
Legendary Creature - Spirit Soldier 4/4
This spell costs |1 less to cast for each Spirit you control.
Flying
Whenever ~ or another nontoken Spirit you control dies or deals combat damage to a player, create a 1/1 |Swhite Spirit creature token with flying. */

/* CARD_ID_MIRAGE_PHALANX	24212
Mirage Phalanx	|4|R|R
Creature - Human Soldier 4/4
Soulbond (You may pair this creature with another unpaired creature when either enters the battlefield. They remain paired for as long as you control both of them.)
As long as ~ is paired with another creature, each of those creatures has "At the beginning of combat on your turn, create a token that's a copy of this creature, except it has haste and loses soulbond. Exile it at end of combat." */

/* CARD_ID_OCCULT_EPIPHANY	24213
Occult Epiphany	|X|U
Instant
Draw X cards, then discard X cards. Create a 1/1 |Swhite Spirit creature token with flying for each card type among cards discarded this way. */

/* CARD_ID_OLIVIAS_WRATH	24214
Olivia's Wrath	|4|B
Sorcery
Each non-Vampire creature gets -X/-X until end of turn, where X is the number of Vampires you control. */

/* CARD_ID_PREDATORS_HOUR	24215
Predators' Hour	|1|B
Sorcery
Until end of turn, creatures you control gain menace and "Whenever this creature deals combat damage to a player, exile the top card of that player's library face down. You may look at and play that card for as long as it remains exiled, and you may spend mana as though it were mana of any color to cast that spell." */

/* CARD_ID_PRIEST_OF_THE_BLESSED_GRAF	24216
Priest of the Blessed Graf	|2|W
Creature - Human Cleric 1/2
At the beginning of your end step, create X 1/1 |Swhite Spirit creature tokens with flying, where X is the number of opponents who control more lands than you. */

/* CARD_ID_RHODA_GEIST_AVENGER	24217
Rhoda, Geist Avenger	|3|W
Legendary Creature - Human Soldier 3/3
Partner with Timin, Youthful Geist (When this creature enters the battlefield, target player may put Timin into their hand from their library, then shuffle.)
Vigilance
Whenever a creature an opponent controls becomes tapped, if it isn't being declared as an attacker, put a +1/+1 counter on ~. */

/* CARD_ID_SCION_OF_OPULENCE	24218
Scion of Opulence	|2|R
Creature - Vampire Noble 3/1
Whenever ~ or another nontoken Vampire you control dies, create a Treasure token. (It's an artifact with "|T, Sacrifice this artifact: Add one mana of any color.")
|R, Sacrifice two artifacts: Exile the top card of your library. You may play that card this turn. */

/* CARD_ID_SHADOWGRANGE_ARCHFIEND	24219
Shadowgrange Archfiend	|6|B
Creature - Demon 8/4
When ~ enters the battlefield, each opponent sacrifices a creature with the greatest power among creatures they control. You gain life equal to the greatest power among creatures sacrificed this way.
Madness-|2|B, Pay 8 life. (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.) */

/* CARD_ID_SINISTER_WALTZ	24220
Sinister Waltz	|3|B|R
Sorcery
Choose three target creature cards in your graveyard. Return two of them at random to the battlefield and put the other on the bottom of your library. */

/* CARD_ID_SPECTRAL_ARCANIST	24221
Spectral Arcanist	|3|U
Creature - Spirit Wizard 3/2
Flying
When ~ enters the battlefield, you may cast an instant or sorcery spell with mana value less than or equal to the number of Spirits you control from a graveyard without paying its mana cost. If that spell would be put into a graveyard, exile it instead. */

/* CARD_ID_STORM_OF_SOULS	24222
Storm of Souls	|4|W|W
Sorcery
Return all creature cards from your graveyard to the battlefield. Each of them is a 1/1 Spirit with flying in addition to its other types. Exile ~. */

/* CARD_ID_STREFAN_MAURER_PROGENITOR	24223
Strefan, Maurer Progenitor	|2|B|R
Legendary Creature - Vampire Noble 3/2
Flying
At the beginning of your end step, create a Blood token for each player who lost life this turn.
Whenever ~ attacks, you may sacrifice two Blood tokens. If you do, you may put a Vampire card from your hand onto the battlefield tapped and attacking. It gains indestructible until end of turn. */

/* CARD_ID_SUDDEN_SALVATION	24224
Sudden Salvation	|2|W|W
Instant
Choose up to three target permanent cards in graveyards that were put there from the battlefield this turn. Return them to the battlefield tapped under their owners' control. You draw a card for each opponent who controls one or more of those permanents. */

/* CARD_ID_THUNDERING_MIGHTMARE	24225
Thundering Mightmare	|4|G
Creature - Horse Spirit 3/3
Soulbond (You may pair this creature with another unpaired creature when either enters the battlefield. They remain paired for as long as you control both of them.)
As long as ~ is paired with another creature, each of those creatures has "Whenever an opponent casts a spell, put a +1/+1 counter on this creature." */

/* CARD_ID_TIMIN_YOUTHFUL_GEIST	24226
Timin, Youthful Geist	|4|U
Legendary Creature - Spirit 3/4
Partner with Rhoda, Geist Avenger (When this creature enters the battlefield, target player may put Rhoda into their hand from their library, then shuffle.)
Flying
At the beginning of each combat, tap up to one target creature. */

/* CARD_ID_TIMOTHAR_BARON_OF_BATS	24227
Timothar, Baron of Bats	|4|B|B
Legendary Creature - Vampire Noble 4/4
Ward-Discard a card.
Whenever another nontoken Vampire you control dies, you may pay |1 and exile it. If you do, create a 1/1 |Sblack Bat creature token with flying. It gains "When this creature deals combat damage to a player, sacrifice it and return the exiled card to the battlefield tapped." */

/* CARD_ID_UMBRIS_FEAR_MANIFEST	24228
Umbris, Fear Manifest	|3|U|B
Legendary Creature - Nightmare Horror 1/1
~ gets +1/+1 for each card your opponents own in exile.
Whenever ~ or another Nightmare or Horror enters the battlefield under your control, target opponent exiles cards from the top of their library until they exile a land card. */

/* CARD_ID_WEDDING_RING	24229
Wedding Ring	|2|W|W
Artifact
When ~ enters the battlefield, if it was cast, target opponent creates a token that's a copy of it.
Whenever an opponent who controls an artifact named ~ draws a card during their turn, you draw a card.
Whenever an opponent who controls an artifact named ~ gains life during their turn, you gain that much life. */
