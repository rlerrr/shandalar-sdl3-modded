#include "manalink.h"

/* Cards marked "== 0xsomeaddress card_some_function" aren't enabled in Manalink.csv, but are otherwise complete.
 * Please change the comment if they're enabled. */

/* CARD_ID_AGGRESSIVE_INSTINCT	18657 == 0x200db30 card_tail_slash
Aggressive Instinct	|1|G
Sorcery
Target creature you control deals damage equal to its power to target creature you don't control. */

/* CARD_ID_ANCESTOR_DRAGON	18658
Ancestor Dragon	|4|W|W
Creature - Dragon 5/6
Flying
Whenever one or more creatures you control attack, you gain 1 life for each attacking creature. */

/* CARD_ID_ARMORED_WHIRL_TURTLE	18659 == 0x401000 vanilla
Armored Whirl Turtle	|2|U
Creature - Turtle 0/5 */

/* CARD_ID_BREATH_OF_FIRE	18660
Breath of Fire	|1|R
Instant
~ deals 2 damage to target creature. */

/* CARD_ID_CLEANSING_SCREECH	18661 == 0x200cce4 card_lightning_blast
Cleansing Screech	|4|R
Sorcery
~ deals 4 damage to any target. */

/* CARD_ID_COLORFUL_FEIYI_SPARROW	18662 == 0x401000 vanilla
Colorful Feiyi Sparrow	|1|W
Creature - Bird 1/3
Flying */

/* CARD_ID_CONFIDENCE_FROM_STRENGTH	18663 == 0x200f381 card_larger_than_life
Confidence from Strength	|2|G
Sorcery
Target creature gets +4/+4 and gains trample until end of turn. */

/* CARD_ID_DRAGONS_PRESENCE	18664 == 0x200d3f1 card_sandblast
Dragon's Presence	|2|W
Instant
~ deals 5 damage to target attacking or blocking creature. */

/* CARD_ID_DROWN_IN_SHAPELESSNESS	18665 == 0x200c15e card_unsummon
Drown in Shapelessness	|1|U
Instant
Return target creature to its owner's hand. */

/* CARD_ID_EARTH_ORIGIN_YAK	18666 == 0x200dc1b card_ampryn_tactician
Earth-Origin Yak	|3|W
Creature - Ox 2/4
When ~ enters the battlefield, creatures you control get +1/+1 until end of turn. */

/* CARD_ID_EARTHSHAKING_SI	18667 == 0x401000 vanilla
Earthshaking Si	|5|G
Creature - Beast 5/5
Trample */

/* CARD_ID_FEIYI_SNAKE	18668 == 0x401000 vanilla
Feiyi Snake	|1|G
Creature - Snake 2/1
Reach */

/* CARD_ID_FEROCIOUS_ZHENG	18669 == 0x401000 vanilla
Ferocious Zheng	|2|G|G
Creature - Cat Beast 4/4 */

/* CARD_ID_FIRE_OMEN_CRANE	18670
Fire-Omen Crane	|3|R|R
Creature - Bird Spirit 3/3
Flying
Whenever ~ attacks, it deals 1 damage to target creature an opponent controls. */

/* CARD_ID_HARDENED_SCALE_ARMOR	18671 == 0x200c3f7 card_divine_transformation
Hardened-Scale Armor	|2|G
Enchantment - Aura
Enchant creature
Enchanted creature gets +3/+3. */

/* CARD_ID_HEAVENLY_QILIN	18672 == 0x200aae8 card_trained_condor
Heavenly Qilin	|2|W
Creature - Kirin 2/2
Flying
Whenever ~ attacks, another target creature you control gains flying until end of turn. */

/* CARD_ID_JIANG_YANGGU	18673
Jiang Yanggu	|4|G
Legendary Planeswalker - Yanggu (4)
+1: Target creature gets +2/+2 until end of turn.
-1: If you don't control a creature named Mowu, create Mowu, a legendary 3/3 |Sgreen Dog creature token.
-5: Until end of turn, target creature gains trample and gets +X/+X, where X is the number of lands you control. */

/* CARD_ID_JOURNEY_FOR_THE_ELIXIR	18674
Journey for the Elixir	|2|G
Sorcery
Search your library and graveyard for a basic land card and a card named Jiang Yanggu, reveal them, put them into your hand, then shuffle. */

/* CARD_ID_LEOPARD_SPOTTED_JIAO	18675 == 0x401000 vanilla
Leopard-Spotted Jiao	|1|R
Creature - Beast 3/1 */

/* CARD_ID_MOON_EATING_DOG	18676
Moon-Eating Dog	|3|U
Creature - Dog 3/3
As long as you control a Yanling planeswalker, ~ has flying. */

/* CARD_ID_MU_YANLING	18677
Mu Yanling	|4|U|U
Legendary Planeswalker - Yanling (5)
+2: Target creature can't be blocked this turn.
-3: Draw two cards.
-10: Tap all creatures your opponents control. You take an extra turn after this one. */

/* CARD_ID_NINE_TAIL_WHITE_FOX	18678 == 0x2005c41 card_thieving_magpie
Nine-Tail White Fox	|2|U
Creature - Fox Spirit 2/2
Whenever ~ deals combat damage to a player, draw a card. */

/* CARD_ID_PURPLE_CRYSTAL_CRAB	18679 == 0x2004201 card_darkslick_drake
Purple-Crystal Crab	|1|U
Creature - Crab 1/1
When ~ dies, draw a card. */

/* CARD_ID_QILINS_BLESSING	18680	// There are *seven* cards with this exact functionality + a keyword or similar that should be handled entirely by the engine, and every one of them stuffs it in the card function.
Qilin's Blessing	|W
Instant
Target creature gets +2/+2 until end of turn. */

/* CARD_ID_RECKLESS_PANGOLIN	18681 == 0x2003ff9 card_benalish_veteran
Reckless Pangolin	|2|G
Creature - Pangolin 2/2
Whenever ~ attacks, it gets +1/+1 until end of turn. */

/* CARD_ID_RHYTHMIC_WATER_VORTEX	18682
Rhythmic Water Vortex	|3|U|U
Sorcery
Return up to two target creatures to their owner's hand.
Search your library and/or graveyard for a card named Mu Yanling, reveal it, and put it into your hand. If you searched your library this way, shuffle. */

/* CARD_ID_SACRED_WHITE_DEER	18683
Sacred White Deer	|1|G
Creature - Elk 2/2
|3|G, |T: You gain 4 life. Activate only if you control a Yanggu planeswalker. */

/* CARD_ID_SCREECHING_PHOENIX	18684
Screeching Phoenix	|4|R|R
Creature - Phoenix 4/4
Flying
|2|R: Creatures you control get +1/+0 until end of turn. */

/* CARD_ID_STORMCLOUD_SPIRIT	18685 == 0x401000 vanilla
Stormcloud Spirit	|3|U|U
Creature - Spirit 4/4
Flying */

/* CARD_ID_VIVID_FLYING_FISH	18686 == 0x201208b card_kitesail_corsair
Vivid Flying Fish	|1|U
Creature - Fish Lizard 1/1
~ has flying as long as it's attacking. */
