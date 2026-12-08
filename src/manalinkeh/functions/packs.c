// -*- c-basic-offset: 2 -*-

#ifndef SHANDALAR
#include <windows.h>

#include "manalink.h"
__attribute__((dllimport)) void blt_expansion_symbol(HDC hdc, const RECT* rect, int expansion, int rarity, int force_color);
#define CSVID_RAW(csvid) csvid
#define TYPE_PLANESWALKER	TARGET_TYPE_PLANESWALKER
static inline const char* cardname(csvid_t csvid) { return get_card_name_by_id(csvid); }
#endif
// else #included by ../shandalar/packs.cpp

static const int use_precon_jumpstart = 0;

/* I don't include any of the preconstructed decks, so yeah, it's right that e.g. Starter 1999 doesn't have its
 * "starter"s.  I'm not going to do any of the alternate booster packs either, not the 6-card ones starting in
 * Shards of Alara or the whalebaiting ones in recent sets.
 *
 * Token/emblem/marketing/checklist cards aren't included either, but lands are. */

// An expansion of rarity_t.
typedef enum
{
  // Copies from rarity_t
  XNONE		= 0,
  XCOMMON,
  XUNCOMMON,
  XRARE,
  XMYTHIC,
  XLAND,
  XSPECIAL,

  TIMESHIFT = (int)(SPECIAL),	// Time Spiral purple cards: rarity SPECIAL maps directly.

  /* Expansion sets up to Alliances had varying (and more importantly, documented) numbers of copies of each card
   * cards printed on their sheets.  Gatherer, and therefore Manalink.csv, forces them into common/uncommon/rare; in
   * most sets, with C1's become uncommon and U1 become rare.  Legends rarities are accurate; in Alliances, U5's and
   * U6's become common, and R6's become uncommon.  Besides making cards appear in the wrong slots and at the wrong
   * frequencies, there's some pathological cases like Antiquities' colorless lands, which each have four variants
   * appearing at either C1,U1,U1,U1 ("rare") or C1,C1,C2,C2 ("uncommon").  We can fix the distributions here, though
   * the cards will have the wrong color rarity symbols - though they were all printed with just the black-and-white
   * ones now used for common. */
  COMMON_ARABIAN_NIGHTS,
  UNCOMMON_ARABIAN_NIGHTS,
  COMMON_ANTIQUITIES,
  UNCOMMON_ANTIQUITIES,
  COMMON_LEGENDS,
  UNCOMMON_LEGENDS,
  // Legends rares were all R1
  COMMON_THE_DARK,
  UNCOMMON_THE_DARK,
  COMMON_FALLEN_EMPIRES,
  UNCOMMON_FALLEN_EMPIRES,
  COMMON_CHRONICLES,
  UNCOMMON_CHRONICLES,
  COMMON_HOMELANDS,
  UNCOMMON_HOMELANDS,
  COMMON_ALLIANCES,
  UNCOMMON_ALLIANCES,
  RARE_ALLIANCES,

  // Planar Chaos planeshift borders.  Use requires the expansion to be special-cased in get_csvid_choices().
  PLANESHIFT_COMMON,
  PLANESHIFT_UNCOMMON,
  PLANESHIFT_RARE,

  /* In Innistrad and Dark Ascension, a common card was replaced by a guaranteed dfc (the only in the pack), with
   * rarity distribution approximately normal.  Use requires the expansion to be special-cased in
   * get_csvid_choices(). */
  DFC_ANY_RARITY,

  /* In Kamigawa: Neon Dynasty, a common card was replaced by a guaranteed common or uncommon dfc; in the Shadows over
   * Innistrad block, there was also a 1 in 8 chance of another common being replaced by a rare or mythic dfc.  Use
   * requires the expansion to be special-cased in get_csvid_choices().  (There's another slot for NEO defined well
   * below.) */
  DFC_C_OR_U,
  DFC_R_OR_M,

  // MID and VOW slot.  Use requires the expansion to be special-cased in get_csvid_choices().
  DFC_COMMON,

  // A contraption card, for Unstable.  Use requires the expansion to be special-cased in get_csvid_choices().
  CONTRAPTION,

  // Alpha, Beta, and Unlimited could get basics in any rarity slot, but for the rare slot, it was always an Island.
  ISLAND,

  // Ice Age starters had 1/4 chance of a snow-covered land in each land slot, 3/4 chance of a basic.
  LAND_BASIC_OR_SNOW,

  /* A card of any rarity, for Masters sets starting with Modern Masters.  I can't find any information on their
   * rarity distribution. */
  ANY_RARITY,

  /* Dragon's Maze boosters had a nonbasic land slot instead of the normal land.  It had the ten guildgates, the ten
   * shocklands, and Maze's End, with not-totally straightforward proportions.  I can find no statement as to whether
   * guildgates appeared in the common slot too. */
  GUILDGATE_OR_SHOCKLAND,

  /* Guilds of Ravnica and Ravnica Allegiance replace the basic land with a guildgate.  (Unlike in Dragon's Maze, I
   * can find only general descriptions of this, with no mention of shocklands or such.)  Those are in Manalink.csv as
   * "common", probably since they're *also* on the normal common sheet; plus, the five basics are marked in the set
   * as "land" rarity despite not appearing in boosters, because they're in the precons.  Sigh. */
  GUILDGATE,

  // Commander Legends had two slots with legendary creatures, and one with a non-legendary rare or mythic.
  LEGENDARY_CREATURE,
  NONLEGENDARY_RARE,
  NONLEGENDARY_MYTHIC,

  // Two special slots for Strixhaven
  LESSON,
  MYSTICAL_ARCHIVE,

  /* Kamigawa: Neon Dynasty land slot.  It includes common dual lands, which are correctly labeled as L rarity for a
   * change so wouldn't need special-casing here; except that 1/3 of packs are stated to contain an Ukiyo-e basic
   * land.  So I'd guess the real distribution is 1/3 ukiyo-e, 1/3 normal basic, 1/3 dual. */
  NEO_LAND,

  /* IFELSE(n, d, r1, r2, num) means num cards, with each a n/d chance of being r1, else r2.
   * NIFELSE(n, d, r1, n1, r2, n2) means a n/d chance of n1 r1's, else n2 r2's.
   * Note that NIFELSE() with n1 != n2 makes *all* for the cards for those slots be the same rarity, while IFELSE()
   * and NIFELSE() with n1 == n2 checks n/d for each individual card.
   *
   * Don't use VAL_IFELSE directly in booster/starter definitions. */
  VAL_IFELSE,
#define NIFELSE(numerator, denominator, rarity1, num1, rarity2, num2)	\
  {VAL_IFELSE, (((numerator) & 0xFF) | (((denominator) & 0xFF) << 16))}, {rarity1, num1}, {rarity2, num2}
#define IFELSE(numerator, denominator, rarity1, rarity2, num)			\
  NIFELSE(numerator, denominator, rarity1, num, rarity2, num)

  // The original Mythic distribution, starting in Shards of Alara - 106/121 chance rare, 15/121 chance mythic (~7:1)
#define MYTHIC_OR_RARE_71(num)	IFELSE(106, 121, RARE, MYTHIC, num)
  /* In Zendikar Rising and later, mythics rose to a "1 in 7.4" chance from 1 in 8.  That's about 16 and a third cards
   * on a 121-card sheet, so probably three sheets, but who knows.  Just use the raw ratio given. */
#define MYTHIC_OR_RARE_74(num)	IFELSE(64, 74, RARE, MYTHIC, num)

  MAX_RARITY_VAL_USED = VAL_IFELSE
} draftrarity_t;
STATIC_ASSERT(NONE == (rarity_t)XNONE,			rarity_t_and_draftrarity_t_mismatch_at_none);
STATIC_ASSERT(COMMON == (rarity_t)XCOMMON,		rarity_t_and_draftrarity_t_mismatch_at_common);
STATIC_ASSERT(UNCOMMON == (rarity_t)XUNCOMMON,	rarity_t_and_draftrarity_t_mismatch_at_uncommon);
STATIC_ASSERT(RARE == (rarity_t)XRARE,			rarity_t_and_draftrarity_t_mismatch_at_rare);
STATIC_ASSERT(MYTHIC == (rarity_t)XMYTHIC,		rarity_t_and_draftrarity_t_mismatch_at_mythic);
STATIC_ASSERT(LAND == (rarity_t)XLAND,			rarity_t_and_draftrarity_t_mismatch_at_land);
STATIC_ASSERT(SPECIAL == (rarity_t)XSPECIAL,	rarity_t_and_draftrarity_t_mismatch_at_special);
// silence further enum-mismatch warnings
#undef NONE
#define NONE XNONE
#undef COMMON
#define COMMON XCOMMON
#undef UNCOMMON
#define UNCOMMON XUNCOMMON
#undef RARE
#define RARE XRARE
#undef MYTHIC
#define MYTHIC XMYTHIC
#undef LAND
#define LAND XLAND
#undef SPECIAL
#define SPECIAL XSPECIAL

typedef struct rarity_num_t
{
  draftrarity_t rarity;
  int num;
} rarity_num_t;

typedef struct booster_t
{
  expansion_t expansion;
  const rarity_num_t* booster;
  const rarity_num_t* starter;
} booster_t;

//[[[ Individual booster/starter rarity distributions
// It's critical that each of these ends with a {NONE, 0} pair.

// These resolve to the same, but have different semantic meanings.
static const rarity_num_t no_boosters[] = {{NONE, 0}};
static const rarity_num_t no_starters[] = {{NONE, 0}};

// The "standard" pre-mythic booster of 11 commons, 3 uncommons, and a rare.
static const rarity_num_t booster_15_cur[] = {{COMMON, 11}, {UNCOMMON, 3}, {RARE, 1}, {NONE, 0}};
// Core sets starting with 7th edition, and some others like Unhinged, replace a common with a land.
static const rarity_num_t booster_15_lcur[] = {{LAND, 1}, {COMMON, 10}, {UNCOMMON, 3}, {RARE, 1}, {NONE, 0}};
// Portal sets and Starter 1999 replaced *two* commons with lands.
static const rarity_num_t booster_15_l2cur[] = {{LAND, 2}, {COMMON, 9}, {UNCOMMON, 3}, {RARE, 1}, {NONE, 0}};
// After the introduction of mythic rares, at 1 in 8.
static const rarity_num_t booster_15_lcurm71[] = {{LAND, 1}, {COMMON, 10}, {UNCOMMON, 3}, MYTHIC_OR_RARE_71(1),
												  {NONE, 0}};
// After mythics were increased to 1 in 7.4 in ZNR.
static const rarity_num_t booster_15_lcurm74[] = {{LAND, 1}, {COMMON, 10}, {UNCOMMON, 3}, MYTHIC_OR_RARE_74(1),
												  {NONE, 0}};
/* Masters sets starting with Modern Masters replace the land with a foil of any rarity.  I've never bought a booster
 * from any of the masters sets on principle, so I don't know whether those foils follow the normal rarity
 * distribution.  I just give all cards an equal chance of appearing for simplicity's sake, though I'd bet they're
 * something a whole lot closer to the usual 1:7:24:80.  Note we don't include any of the post-ZNR masters sets, so
 * the normal rare/mythic slot uses the 1 in 8 mythic chance. */
static const rarity_num_t booster_15_curm71a[] = {{COMMON, 10}, {UNCOMMON, 3}, MYTHIC_OR_RARE_71(1), {ANY_RARITY, 1},
												  {NONE, 0}};

// The "standard" distribution of 60-card starters from 4th Edition through Tempest
static const rarity_num_t starter_l22_cur[] = {{LAND, 22}, {COMMON, 26}, {UNCOMMON, 9}, {RARE, 3}, {NONE, 0}};
// The "standard" distribution of 75-starters from Urza's Saga through Invasion
static const rarity_num_t starter_l30_cur[] = {{LAND, 30}, {COMMON, 32}, {UNCOMMON, 10}, {RARE, 3}, {NONE, 0}};
// For the lone set that had both mythics and starter decks.
static const rarity_num_t starter_l30_curm[] = {{LAND, 30}, {COMMON, 32}, {UNCOMMON, 10}, MYTHIC_OR_RARE_71(3),
												{NONE, 0}};

// Specific sets.

/* Alpha had boosters of 11 commons, 3 uncommons, and a rare; starters were 45 commons, 13 uncommons, and 2 rares.
 * Lands could appear in any slot: 47/121 for common, 26/121 for uncommon, 5/121 for rare.  Only Islands appeared as
 * rare lands. */
static const rarity_num_t booster_alpha[] = {IFELSE(47, 121, LAND, COMMON, 11), IFELSE(26, 121, LAND, UNCOMMON, 3),
											 IFELSE(5, 121, ISLAND, RARE, 1), {NONE, 0}};
static const rarity_num_t starter_alpha[] = {IFELSE(47, 121, LAND, COMMON, 45), IFELSE(26, 121, LAND, UNCOMMON, 13),
											 IFELSE(5, 121, ISLAND, RARE, 2), {NONE, 0}};

/* Beta and Unlimited were the same as Alpha, except that there were only 46 lands on the common sheet and 4 lands on
 * the rare sheet (still all Islands). */
static const rarity_num_t booster_beta[] = {IFELSE(46, 121, LAND, COMMON, 11), IFELSE(26, 121, LAND, UNCOMMON, 3),
											IFELSE(4, 121, ISLAND, RARE, 1), {NONE, 0}};
static const rarity_num_t starter_beta[] = {IFELSE(46, 121, LAND, COMMON, 45), IFELSE(26, 121, LAND, UNCOMMON, 13),
											IFELSE(4, 121, ISLAND, RARE, 2), {NONE, 0}};

/* Arabian Nights had boosters of 6 commons and 2 uncommons, but wildly-different numbers of copies on each sheet; for
 * example, Mountain had one copy on the Common sheet, ranging up to Unstable Mutation's 5, with Desert as an extreme
 * outlier at 11 copies.  On the uncommon sheet, each card had at least two copies (e.g. Aladdin), some had three
 * (e.g. Ali Baba), and Oasis (only) had four.  In any case, Manalink.csv doesn't differentiate, except that it calls
 * 2-copy uncommons "rare". */
static const rarity_num_t booster_arabian_nights[] = {{COMMON_ARABIAN_NIGHTS, 6}, {UNCOMMON_ARABIAN_NIGHTS, 2},
													  {NONE, 0}};

/* Antiquities had boosters of 6 commons and 2 uncommons.  Commons ranged from C1 to C4, uncommons from U1 to U3.
 * Manalink.csv represents C2-C4 as common; C1 and U2-U3 as uncommon; and U1 as rare.  Sigh.  Plus, Mishra's Factory
 * and Strip Mine each had four versions, with rarities C1, U1, U1, and U1; it still calls them rare.  Double sigh.
 * Urza's Mine, Urza's Power Plant, and Urza's Tower likewise have four versions with rarities C1 C1 C2 C2, and
 * Manalink still calls them "uncommon".  Triple sigh. */
static const rarity_num_t booster_antiquities[] = {{COMMON_ANTIQUITIES, 6}, {UNCOMMON_ANTIQUITIES, 2}, {NONE, 0}};

/* Revised is just like Beta, except there were no lands on the rare sheet, and in the last printing only,
 * starters changed to 48 commons, 9 uncommons, 3 rares.  I'm arbitrarily using the 2-rare version. */
static const rarity_num_t booster_revised[] = {IFELSE(46, 121, LAND, COMMON, 11), IFELSE(26, 121, LAND, UNCOMMON, 3),
											   {RARE, 1}, {NONE, 0}};
static const rarity_num_t starter_revised[] = {IFELSE(46, 121, LAND, COMMON, 45), IFELSE(26, 121, LAND, UNCOMMON, 13),
											   {RARE, 2}, {NONE, 0}};

/* Legends had real rares, though most commons (like Lost Soul) and nine uncommons (like Karakas) appeared twice on
 * their sheets.  Manalink.csv doesn't observe the distinction.  I'm not going to try to replicate the infamous A/B
 * box splits of uncommons, not least because I don't have data on which uncommons were in which splits. */
static const rarity_num_t booster_legends[] = {{COMMON_LEGENDS, 11}, {UNCOMMON_LEGENDS, 3}, {RARE, 1}, {NONE, 0}};

/* The Dark was a 6c/2u set, with C1's and U1's again being upshifted to "uncommon" and "rare".  There were U2's and
 * C3's, but no C2's and only one C1 (Maze of Ith). */
static const rarity_num_t booster_the_dark[] = {{COMMON_THE_DARK, 6}, {UNCOMMON_THE_DARK, 2}, {NONE, 0}};

/* Fallen Empires was a 6c/2u set, but the single C1 (Delif's Cone) is still listed as "common".  No C2's, lots of
 * C3's and C4's (both common, of course); U1's are rare, and no distinction between the U2's and U3's (uncommon). */
static const rarity_num_t booster_fallen_empires[] = {{COMMON_FALLEN_EMPIRES, 6}, {UNCOMMON_FALLEN_EMPIRES, 2},
													  {NONE, 0}};

/* Chronicles was 9c/3u.  C1's get called uncommons and U1's get called rares again; and again, the Urza lands get
 * called uncommon despite there being four different C1 versions of each, and thus making each of their names *more*
 * common than any of the other commons. */
static const rarity_num_t booster_chronicles[] = {{COMMON_CHRONICLES, 9}, {UNCOMMON_CHRONICLES, 3}, {NONE, 0}};

// Homelands was 6c/2u, with the usual C1/U1 fuckage.
static const rarity_num_t booster_homelands[] = {{COMMON_HOMELANDS, 6}, {UNCOMMON_HOMELANDS, 2}, {NONE, 0}};

/* Alliances was almost sane, with 8c/3u/1r boosters with real rares and mostly only C2/U2/R2.  There was one U5
 * (Gorilla Shaman) and four U6's (like Reprisal) that get called "common", and three R6's (like Sol Grail) that get
 * called "uncommon".  Opening a "common" in your nominal uncommon slot, or an "uncommon" in your nominal rare slot,
 * felt a whole lot worse than occasionally getting a rarity upshift in one of the 6c/2u sets, even though you usually
 * didn't get a rare at all in those. */
static const rarity_num_t booster_alliances[] = {{COMMON_ALLIANCES, 8}, {UNCOMMON_ALLIANCES, 3}, {RARE_ALLIANCES, 1},
												 {NONE, 0}};

/* Ice Age's snow-covered lands were 1/3 as frequent as normal ones on the land sheet (except for an extra copy
 * of Plains to get to 121, so 6/19 instead of 6/18 for those), but of course Manalink.csv just calls them all
 * rarity "land", so we need to handle it differently. */
static const rarity_num_t starter_ice_age[] = {{LAND_BASIC_OR_SNOW, 22}, {COMMON, 26}, {UNCOMMON, 9}, {RARE, 3},
											   {NONE, 0}};

static const rarity_num_t booster_unglued[] = {{LAND, 1}, {COMMON, 6}, {UNCOMMON, 2}, {RARE, 1}, {NONE, 0}};
static const rarity_num_t booster_portal3k[] = {{LAND, 2}, {COMMON, 5}, {UNCOMMON, 2}, {RARE, 1}, {NONE, 0}};

static const rarity_num_t booster_time_spiral[] = {{COMMON, 10}, {UNCOMMON, 3}, {RARE, 1}, {TIMESHIFT, 1}, {NONE, 0}};
static const rarity_num_t starter_time_spiral[] = {{LAND, 30}, {COMMON, 29}, {UNCOMMON, 10}, {RARE, 3},
												   {TIMESHIFT, 3}, {NONE, 0}};
static const rarity_num_t booster_planar_chaos[] = {{COMMON, 8}, {PLANESHIFT_COMMON, 3}, {UNCOMMON, 2},
													IFELSE(3, 4, PLANESHIFT_UNCOMMON, PLANESHIFT_RARE, 1),
													{RARE, 1}, {NONE, 0}};

/* In Innistrad and Dark Ascension, a checklist card replaces the land in the standard 1/10/3/1 booster in 3 out of 4
 * packs, and one of the commons is replaced by a double-faced card.  (DFCs can't appear in other slots. (Except maybe
 * as a foil?))  No checklist cards in Manalink, so in those packs you just don't get a land.  Special-cased in
 * dlgproc_choose_a_pack(). */
static const rarity_num_t booster_innistrad[] = {NIFELSE(1, 4, LAND, 1, LAND, 0), {COMMON, 9}, {UNCOMMON, 3},
												 MYTHIC_OR_RARE_71(1), {DFC_ANY_RARITY, 1}, {NONE, 0}};

/* Dragon's Maze boosters had a nonbasic land slot instead of the normal land.  It had the ten guildgates, the ten
 * shocklands, and Maze's End, with not-totally straightforward proportions. */
static const rarity_num_t booster_dragons_maze[] = {{GUILDGATE_OR_SHOCKLAND, 1}, {COMMON, 10}, {UNCOMMON, 3},
													MYTHIC_OR_RARE_74(1), {NONE, 0}};

/* Conspiracy and Conspiracy: Take the Crown replace the land with a draft-matters card.  While we can recognize those
 * by the presence of a Conspiracy watermark, like we do with Planar Chaos's planeshifted border cards, none are
 * implemented, so omit it for now so we can still draft the rest of the set. */
static const rarity_num_t booster_conspiracy[] = {{COMMON, 10}, {UNCOMMON, 3}, MYTHIC_OR_RARE_71(1), {NONE, 0}};

/* Shadows over Innistrad block replaces a common with a common or uncommon dfc, and has a 1 in 8 chance of replacing
 * another with a rare or mythic dfc.  Checklist cards replaced the basic land in some boosters, but I don't have data
 * for how often, so I'm going to arbitrarily call it 50%.  Special-cased in dlgproc_choose_a_pack()`. */
static const rarity_num_t booster_shadows_over_innistrad[] = {NIFELSE(1, 2, LAND, 1, LAND, 0), {COMMON, 8},
															  IFELSE(7, 8, COMMON, DFC_R_OR_M, 1), {DFC_C_OR_U, 1},
															  {UNCOMMON, 3}, MYTHIC_OR_RARE_71(1), {NONE, 0}};

/* In Ixalan, the dfc sheet reduced the mythic:rare ratio from 15:106 (just under 1 in 8) to 15:126 (1 in 9.4).  I'm
 * not otherwise going to account for it, and just assume the dfcs are the same rarity as other rares. */
static const rarity_num_t booster_ixalan[] = {{LAND, 1}, {COMMON, 10}, {UNCOMMON, 3},
											  IFELSE(111, 126, RARE, MYTHIC, 1), {NONE, 0}};

// Unstable replaced two common slots with contraptions.
static const rarity_num_t booster_unstable[] = {{LAND, 1}, {CONTRAPTION, 2}, {COMMON, 8}, {UNCOMMON, 3},
												MYTHIC_OR_RARE_71(1), {NONE, 0}};

/* Guilds of Ravnica and Ravnica Allegiance need special handling for their guildgates-instead-of-basic-lands
 * because guildgates are also on the common sheet, and normal basics are in precons so appear as rarity "L". */
static const rarity_num_t booster_guilds_of_ravnica[] = {{GUILDGATE, 1}, {COMMON, 10}, {UNCOMMON, 3},
														 MYTHIC_OR_RARE_71(1), {NONE, 0}};

/* Mystery Booster had 2 common/uncommon of each of the five colors; one multicolored common/uncommon; 1 artifact or
 * land common/uncommon; 1 "playtest" card; 1 rare/mythic; and a pre-M15 card in its original frame.  We could
 * certainly add special slot types for all of those, but since hardly any of the playtest cards are in Manalink
 * (I don't think any at all are), I'm just going to call the set undraftable for now. */

/* Jumpstart is essentially a set of 121 different 20-card precons.  The exact lists are used if use_precon_jumpstart
 * is nonzero, and we should do that once the cards in the set are all in.  In the meantime, I'm going to approximate
 * with normal booster generation.
 *
 * I haven't found any analysis of a rarity breakdown anywhere (and I don't care enough to do one myself) except that
 * there's one guaranteed rare and a 1/3 chance of a second; and either 7 or 8 lands.  So, since about 15 out of 16
 * cards in the set are reprints anyway, and "1/3 chance of a rare, of which there's a 1/8 chance of it being Mythic"
 * isn't trivially representable in my booster definition scheme, I'm going to approximate.  In particular, I'm using
 * the ZNR-and-later mythic ratio instead of 1:8 for this last pre-ZNR set. */
static const rarity_num_t booster_jumpstart[] = {{LAND, 7}, IFELSE(2, 3, LAND, RARE, 1), {COMMON, 8}, {UNCOMMON, 3},
												 MYTHIC_OR_RARE_74(1), {NONE, 0}};

/* Commander Legends.  13 commons, 3 uncommons, one non-legendary mythic/rare, 2 legendary creatures of any rarity,
 * one foil of any rarity.  The Prismatic Piper should replace a common in 1 pack out of 6, but I don't represent that
 * here since it's unimplemented in Manalink.  (You're supposed to be able to add up to two copies of it to your draft
 * pool, too, and that's definitely not implemented.)  There's two rare and two mythic rare legends in the set, and no
 * indication no indication of what slot they go in; I'm going to assume, somewhat arbitrarily, that the two mythics
 * (which are both planeswalkers that can be your commander) go in the legendary-creature slot, and the two rares (one
 * artifact, one sorcery) to in the nonlegendary rare slot. */
static const rarity_num_t booster_commander_legends[] = {{COMMON, 13}, {UNCOMMON, 3},
														 IFELSE(64, 74, NONLEGENDARY_RARE, NONLEGENDARY_MYTHIC, 1),
														 {LEGENDARY_CREATURE, 2}, {ANY_RARITY, 1}, {NONE, 0}};

/* Strixhaven replaces a common with a Mystical Archive slot; its distribution is given as "uncommon (67%), rare
 * (26.4%), or mythic rare (6.6%)".  Another common is replaced with a Lesson slot; its distribution is just given as
 * "common, rare, or mythic rare".  Since there's uncommon lessons too, I'm going to assume its omission in the
 * marketing material I'm looking at is an oversight.  Unclear if you could also pull a Lesson in the normal
 * common/uncommon/rare/mythic slots; I'm going to assume yes. */
static const rarity_num_t booster_strixhaven[] = {{COMMON,9}, {UNCOMMON, 3}, MYTHIC_OR_RARE_74(1), {LESSON, 1},
												  {MYSTICAL_ARCHIVE, 1}, {NONE, 0}};

/* Exactly one of the uncommons or rare/mythic in each Midnight Hunt and Crimson Vow booster is a dfc.  I don't model
 * that here. */
static const rarity_num_t booster_mid_vow[] = {{LAND, 1}, {COMMON, 9}, {DFC_COMMON, 1}, {UNCOMMON, 3},
											   MYTHIC_OR_RARE_74(1), {NONE, 0}};

/* Kamigawa: Neon Dynasty has nine single-faced commons, 3 single-faced uncommons, and one common or uncommon dfc.
 * (The guarantee that the 9/3 be single-faced is modeled below, not here.)  The mythic/rare slot can be either single
 * or double-faced, with no information on the distribution.  The land slot includes common dual lands; they're
 * correctly labeled as L rarity for a change so wouldn't need a special rarity here, except the distribution is
 * off. */
static const rarity_num_t booster_kamigawa_neo[] = {{NEO_LAND, 1}, {COMMON, 9}, {UNCOMMON, 3}, {DFC_C_OR_U, 1},
													MYTHIC_OR_RARE_74(1), {NONE, 0}};
//]]]

/* Rarity distribution is from the now-offline www.crystalkeep.com, accessible through its Wayback Machine archive at
 * <https://web.archive.org/web/20150322074140/http://www.crystalkeep.com/magic/products/index.php>.  Unfortunately,
 * it only goes up to Worldwake (and omits Master's Edition II).
 * An alternate source is <http://forum.magiclibrarities.net/forum/viewtopic.php?t=9207>.  I've used that where it's
 * conflicted with crystalkeep, since despite being a post on a forum it's actually sourced. */

// Note that unfilled array slots get zero-initialized.

booster_t pack_contents[EXPANSION_LAST + 1] =
{
  { (expansion_t)0,								no_boosters, no_starters },
  { EXPANSION_PROMO,							no_boosters, no_starters },

  // 1993
  { EXPANSION_LIMITED_EDITION_ALPHA,			booster_alpha, starter_alpha },
  { EXPANSION_LIMITED_EDITION_BETA,				booster_beta, starter_beta },
  { EXPANSION_UNLIMITED_EDITION,				booster_beta, starter_beta },
  { EXPANSION_ARABIAN_NIGHTS,					booster_arabian_nights, no_starters },
  // 1994
  { EXPANSION_ANTIQUITIES,						booster_antiquities, no_starters },
  { EXPANSION_REVISED_EDITION,					booster_revised, starter_revised },
  { EXPANSION_LEGENDS,							booster_legends, no_starters },
  { EXPANSION_THE_DARK,							booster_the_dark, no_starters },
  { EXPANSION_FALLEN_EMPIRES,					booster_fallen_empires, no_starters },
  // 1995
  { EXPANSION_FOURTH_EDITION,					booster_15_cur, starter_l22_cur },
  { EXPANSION_ICE_AGE,							booster_15_cur, starter_ice_age },
  { EXPANSION_CHRONICLES,						booster_chronicles, no_starters },
  { EXPANSION_HOMELANDS,						booster_homelands, no_starters },
  // 1996
  { EXPANSION_ALLIANCES,						booster_alliances, no_starters},
  { EXPANSION_MIRAGE,							booster_15_cur, starter_l22_cur },
  // 1997
  { EXPANSION_VISIONS,							booster_15_cur, no_starters },
  { EXPANSION_FIFTH_EDITION,					booster_15_cur, starter_l22_cur },
  { EXPANSION_ASTRAL,							no_boosters, no_starters },
  { EXPANSION_PORTAL,							booster_15_l2cur, no_starters },
  { EXPANSION_WEATHERLIGHT,						booster_15_cur, no_starters },
  { EXPANSION_TEMPEST,							booster_15_cur, starter_l22_cur },
  // 1998
  { EXPANSION_STRONGHOLD,						booster_15_cur, no_starters },
  { EXPANSION_EXODUS,							booster_15_cur, no_starters },
  { EXPANSION_PORTAL_SECOND_AGE,				booster_15_l2cur, no_starters },
  { EXPANSION_UNGLUED,							booster_unglued, no_starters },
  { EXPANSION_URZAS_SAGA,						booster_15_cur, starter_l30_cur },
  // 1999
  { EXPANSION_URZAS_LEGACY,						booster_15_cur, no_starters },
  { EXPANSION_CLASSIC_SIXTH_EDITION,			booster_15_cur, starter_l30_cur },
  { EXPANSION_URZAS_DESTINY,					booster_15_cur, no_starters },	// Came out after P3K, but whatever
  { EXPANSION_PORTAL_THREE_KINGDOMS,			booster_portal3k, no_starters },
  { EXPANSION_STARTER_1999,						booster_15_l2cur, no_starters },
  { EXPANSION_MERCADIAN_MASQUES,				booster_15_cur, starter_l30_cur },
  { EXPANSION_BATTLE_ROYALE_BOX_SET,			no_boosters, no_starters },
  // 2000
  { EXPANSION_NEMESIS,							booster_15_cur, no_starters },
  { EXPANSION_STARTER_2000,						no_boosters, no_starters },
  { EXPANSION_PROPHECY,							booster_15_cur, no_starters },
  { EXPANSION_INVASION,							booster_15_cur, starter_l30_cur },
  { EXPANSION_BEATDOWN_BOX_SET,					no_boosters, no_starters },
  // 2001
  { EXPANSION_PLANESHIFT,						booster_15_cur, no_starters },
  { EXPANSION_SEVENTH_EDITION,					booster_15_lcur, no_starters },	// no more starters in core sets
  { EXPANSION_APOCALYPSE,						booster_15_cur, no_starters },
  { EXPANSION_ODYSSEY,							booster_15_cur, starter_l30_cur },
  // 2002
  { EXPANSION_TORMENT,							booster_15_cur, no_starters },
  { EXPANSION_JUDGMENT,							booster_15_cur, no_starters },
  { EXPANSION_ONSLAUGHT,						booster_15_cur, starter_l30_cur },
  // 2003
  { EXPANSION_LEGIONS,							booster_15_cur, no_starters },
  { EXPANSION_SCOURGE,							booster_15_cur, no_starters },
  { EXPANSION_EIGHTH_EDITION,					booster_15_lcur, no_starters },
  { EXPANSION_MIRRODIN,							booster_15_cur, starter_l30_cur },
  // 2004
  { EXPANSION_DARKSTEEL,						booster_15_cur, no_starters },
  { EXPANSION_FIFTH_DAWN,						booster_15_cur, no_starters },
  { EXPANSION_CHAMPIONS_OF_KAMIGAWA,			booster_15_cur, starter_l30_cur },
  { EXPANSION_UNHINGED,							booster_15_lcur, no_starters },
  // 2005
  { EXPANSION_BETRAYERS_OF_KAMIGAWA,			booster_15_cur, no_starters },
  { EXPANSION_SAVIORS_OF_KAMIGAWA,				booster_15_cur, no_starters },
  { EXPANSION_NINTH_EDITION,					booster_15_lcur, no_starters },
  { EXPANSION_RAVNICA_CITY_OF_GUILDS,			booster_15_cur, starter_l30_cur },
  // 2006
  { EXPANSION_GUILDPACT,						booster_15_cur, no_starters },
  { EXPANSION_DISSENSION,						booster_15_cur, no_starters },
  { EXPANSION_COLDSNAP,							booster_15_cur, no_starters },
  { EXPANSION_TIME_SPIRAL,						booster_time_spiral, starter_time_spiral },
  // 2007
  { EXPANSION_PLANAR_CHAOS,						booster_planar_chaos, no_starters },
  { EXPANSION_FUTURE_SIGHT,						booster_15_cur, no_starters },
  { EXPANSION_TENTH_EDITION,					booster_15_lcur, no_starters },
  { EXPANSION_MASTERS_EDITION,					booster_15_lcur, no_starters },
  { EXPANSION_LORWYN,							booster_15_cur, starter_l30_cur },
  { EXPANSION_DUEL_DECKS_ELVES_VS_GOBLINS,		no_boosters, no_starters },
  // 2008
  { EXPANSION_MORNINGTIDE,						booster_15_cur, no_starters },
  { EXPANSION_SHADOWMOOR,						booster_15_cur, starter_l30_cur },
  { EXPANSION_EVENTIDE,							booster_15_cur, no_starters },
  { EXPANSION_FROM_THE_VAULT_DRAGONS,			no_boosters, no_starters },
  { EXPANSION_MASTERS_EDITION_II,				booster_15_lcur, no_starters },	// This is a guess.
  { EXPANSION_SHARDS_OF_ALARA,					booster_15_lcurm71, starter_l30_curm },	// the last starter deck
  { EXPANSION_DUEL_DECKS_JACE_VS_CHANDRA,		no_boosters, no_starters },
  // 2009
  /* Conflux, Alara Reborn, Worldwake, Dark Ascension, Gatecrash, Born of the Gods, Journey Into Nyx, Oath of the
   * Gatewatch, Eldritch Moon, and Aether Revolt all have no basic lands in the set, despite my sources saying they
   * each had standard 1/10/3/1 booster packs.  I was only playing during BFG, JOU, and OGW among these, and I don't
   * have any clear memories of the boosters - did the land slots get replaced by something else?  Or did they use
   * basics from their base sets?  I'm going to assume the latter, and special-case them in get_csvid_choices(). */
  { EXPANSION_CONFLUX,							booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_DIVINE_VS_DEMONIC,		no_boosters, no_starters },
  { EXPANSION_ALARA_REBORN,						booster_15_lcurm71, no_starters },
  { EXPANSION_MAGIC_2010,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_EXILED,			no_boosters, no_starters },
  { EXPANSION_PLANECHASE,						no_boosters, no_starters },
  { EXPANSION_MASTERS_EDITION_III,				booster_15_cur, no_starters },	// This is a guess.
  { EXPANSION_ZENDIKAR,							booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_GARRUK_VS_LILIANA,		no_boosters, no_starters },
  { EXPANSION_PREMIUM_DECK_SERIES_SLIVERS,		no_boosters, no_starters },
  // 2010
  { EXPANSION_WORLDWAKE,						booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_PHYREXIA_VS_THE_COALITION,	no_boosters, no_starters },
  { EXPANSION_RISE_OF_THE_ELDRAZI,				booster_15_lcurm71, no_starters },
  { EXPANSION_ARCHENEMY,						no_boosters, no_starters },
  { EXPANSION_MAGIC_2011,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_RELICS,			no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_ELSPETH_VS_TEZZERET,	no_boosters, no_starters },
  { EXPANSION_SCARS_OF_MIRRODIN,				booster_15_lcurm71, no_starters },
  { EXPANSION_PREMIUM_DECK_SERIES_FIRE_AND_LIGHTNING,	no_boosters, no_starters },
  // 2011
  { EXPANSION_MASTERS_EDITION_IV,				booster_15_lcur, no_starters },	// This is a guess.  Note there's no mythics.
  { EXPANSION_MIRRODIN_BESIEGED,				booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_KNIGHTS_VS_DRAGONS,	no_boosters, no_starters },
  { EXPANSION_NEW_PHYREXIA,						booster_15_lcurm71, no_starters },
  { EXPANSION_MAGIC_THE_GATHERINGCOMMANDER,		no_boosters, no_starters },
  { EXPANSION_MAGIC_2012,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_LEGENDS,			no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_AJANI_VS_NICOL_BOLAS,	no_boosters, no_starters },
  { EXPANSION_INNISTRAD,						booster_innistrad, no_starters},
  { EXPANSION_PREMIUM_DECK_SERIES_GRAVEBORN,	no_boosters, no_starters },
  // 2012
  { EXPANSION_DARK_ASCENSION,					booster_innistrad, no_starters},
  { EXPANSION_DUEL_DECKS_VENSER_VS_KOTH,		no_boosters, no_starters },
  { EXPANSION_AVACYN_RESTORED,					booster_15_lcurm71, no_starters},
  { EXPANSION_PLANECHASE_2012,					no_boosters, no_starters },
  { EXPANSION_MAGIC_2013,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_REALMS,			no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_IZZET_VS_GOLGARI,		no_boosters, no_starters },
  { EXPANSION_RETURN_TO_RAVNICA,				booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDERS_ARSENAL,				no_boosters, no_starters },
  // 2013
  // Guess we missed Duel Decks: Mirrodin Pure vs. New Phyrexia.  Boo hoo.
  { EXPANSION_GATECRASH,						booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_SORIN_VS_TIBALT,		no_boosters, no_starters },
  { EXPANSION_DRAGONS_MAZE,						booster_dragons_maze, no_starters },
  { EXPANSION_MODERN_MASTERS,					booster_15_curm71a, no_starters },
  { EXPANSION_MAGIC_2014,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_TWENTY,			no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_HEROES_VS_MONSTERS,	no_boosters, no_starters },
  { EXPANSION_THEROS,							booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2013,					no_boosters, no_starters },
  // 2014
  { EXPANSION_BORN_OF_THE_GODS,					booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_JACE_VS_VRASKA,		no_boosters, no_starters },
  { EXPANSION_JOURNEY_INTO_NYX,					booster_15_lcurm71, no_starters },
  { EXPANSION_MODERN_EVENT_DECK,				no_boosters, no_starters },
  { EXPANSION_CONSPIRACY,						booster_conspiracy, no_starters },
  /* Vintage Masters replaces the land with either a foil of any card in the set, or one of the Power Nine.  Since we
   * use ANY_RARITY for it and the Power Nine should be S, that should be ok. */
  { EXPANSION_VINTAGE_MASTERS,					booster_15_curm71a, no_starters },
  { EXPANSION_MAGIC_2015,						booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_ANNIHILATION,		no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_SPEED_VS_CUNNING,		no_boosters, no_starters },
  { EXPANSION_KHANS_OF_TARKIR,					booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2014,					no_boosters, no_starters },
  // 2015
  { EXPANSION_FATE_REFORGED,					booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_ELSPETH_VS_KIORA,		no_boosters, no_starters },
  { EXPANSION_DRAGONS_OF_TARKIR,				booster_15_lcurm71, no_starters },
  { EXPANSION_MODERN_MASTERS_2015_EDITION,		booster_15_curm71a, no_starters },
  { EXPANSION_MAGIC_ORIGINS,					booster_15_lcurm71, no_starters },
  { EXPANSION_FROM_THE_VAULT_ANGELS,			no_boosters, no_starters },
  { EXPANSION_DUEL_DECKS_ZENDIKAR_VS_ELDRAZI,	no_boosters, no_starters },
  { EXPANSION_BATTLE_FOR_ZENDIKAR,				booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2015,					no_boosters, no_starters },
  // 2016
  { EXPANSION_OATH_OF_THE_GATEWATCH,			booster_15_lcurm71, no_starters },
  { EXPANSION_DUEL_DECKS_BLESSED_VS_CURSED,		no_boosters, no_starters },
  { EXPANSION_SHADOWS_OVER_INNISTRAD,			booster_shadows_over_innistrad, no_starters },
  { EXPANSION_ETERNAL_MASTERS,					booster_15_curm71a, no_starters },
  { EXPANSION_ELDRITCH_MOON,					booster_shadows_over_innistrad, no_starters },
  { EXPANSION_FROM_THE_VAULT_LORE,				no_boosters, no_starters },
  { EXPANSION_CONSPIRACY_TAKE_THE_CROWN,		booster_conspiracy, no_starters },
  { EXPANSION_DUEL_DECKS_NISSA_VS_OB_NIXILIS,	no_boosters, no_starters },
  { EXPANSION_KALADESH,							booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2016,					no_boosters, no_starters },
  // 2017
  { EXPANSION_AETHER_REVOLT,					booster_15_lcurm71, no_starters },
  { EXPANSION_MODERN_MASTERS_2017_EDITION,		booster_15_curm71a, no_starters },
  { EXPANSION_DUEL_DECKS_MIND_VS_MIGHT,			no_boosters, no_starters },
  { EXPANSION_AMONKHET,							booster_15_lcurm71, no_starters },
  { EXPANSION_ARCHENEMY_NICOL_BOLAS,			no_boosters, no_starters },
  { EXPANSION_HOUR_OF_DEVASTATION,				booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2017,					no_boosters, no_starters },
  { EXPANSION_IXALAN,							booster_ixalan, no_starters },
  { EXPANSION_UNSTABLE,							booster_unstable, no_starters },
  // 2018
  /* Like Ixalan, Rivals of Ixalan had dfcs printed on another sheet.  Six are labelled rare, one mythic.  I don't
   * have any information on how this changed the mythic:rare distribution, so I'm gonna call it "normal" 7:1. */
  { EXPANSION_RIVALS_OF_IXALAN,					booster_15_lcurm71, no_starters },
  { EXPANSION_DOMINARIA,						booster_15_lcurm71, no_starters },
  { EXPANSION_BATTLEBOND,						booster_15_lcurm71, no_starters },
  { EXPANSION_GLOBAL_SERIES_JIANG_YANGGU_AND_MU_YANLING,	no_boosters, no_starters },
  { EXPANSION_CORE_SET_2019,					booster_15_lcurm71, no_starters },
  { EXPANSION_COMMANDER_2018,					no_boosters, no_starters },
  { EXPANSION_GUILDS_OF_RAVNICA,				booster_guilds_of_ravnica, no_starters },
  // 2019
  { EXPANSION_RAVNICA_ALLEGIANCE,				booster_guilds_of_ravnica, no_starters },
  { EXPANSION_WAR_OF_THE_SPARK,					booster_15_lcurm71, no_starters },
  { EXPANSION_MODERN_HORIZONS,					booster_15_curm71a, no_starters },
  { EXPANSION_CORE_SET_2020,					booster_15_curm71a, no_starters },
  { EXPANSION_COMMANDER_2019,					no_boosters, no_starters },
  { EXPANSION_THRONE_OF_ELDRAINE,				booster_15_lcurm71, no_starters },
  { EXPANSION_MYSTERY_BOOSTER,					no_boosters, no_starters },	// for now - see comments above
  // 2020
  { EXPANSION_THEROS_BEYOND_DEATH,				booster_15_lcurm71, no_starters },
  { EXPANSION_IKORIA_LAIR_OF_BEHEMOTHS,			booster_15_lcurm71, no_starters },
  { EXPANSION_IKORIA_COMMANDER,					no_boosters, no_starters },
  { EXPANSION_CORE_SET_2021,					booster_15_lcurm71, no_starters },
  { EXPANSION_JUMPSTART,						booster_jumpstart, no_starters },
  { EXPANSION_ZENDIKAR_RISING,					booster_15_lcurm74, no_starters },
  { EXPANSION_COMMANDER_LEGENDS,				booster_commander_legends, no_starters },
  // 2021
  { EXPANSION_KALDHEIM,							booster_15_lcurm74, no_starters },
  { EXPANSION_KALDHEIM_COMMANDER,				no_boosters, no_starters },
  { EXPANSION_STRIXHAVEN_SCHOOL_OF_MAGES,		booster_strixhaven, no_starters },
  { EXPANSION_COMMANDER_2021,					no_boosters, no_starters },
  /* All the material I can find about MH2 brags about the different kinds of foils that can be found in the premium
   * boosters - including guaranteed foil lands in some - but none explicitly say whether plain old draft boosters
   * have a basic land or not.  This doesn't encourage me to buy any just to find out. */
  { EXPANSION_MODERN_HORIZONS_2,				booster_15_lcurm74, no_starters },
  { EXPANSION_ADVENTURES_IN_THE_FORGOTTEN_REALMS,	booster_15_lcurm74, no_starters },
  { EXPANSION_ADVENTURES_IN_THE_FORGOTTEN_REALMS_COMMANDER,	no_boosters, no_starters },
  /* At most one of the uncommons in MID and VOW can be a dfc, and exactly one of the uncommon or rare/mythics is a
   * dfc.  That's not modelled here in booster_mid_vow, but dealt with later in make_pack_normal(). */
  { EXPANSION_INNISTRAD_MIDNIGHT_HUNT,			booster_mid_vow, no_starters },
  { EXPANSION_INNISTRAD_MIDNIGHT_HUNT_COMMANDER,	no_boosters, no_starters },
  { EXPANSION_INNISTRAD_CRIMSON_VOW,			booster_mid_vow, no_starters },
  { EXPANSION_INNISTRAD_CRIMSON_VOW_COMMANDER,	no_boosters, no_starters },
  // 2022
  { EXPANSION_KAMIGAWA_NEON_DYNASTY,			booster_kamigawa_neo, no_starters },
  { EXPANSION_KAMIGAWA_NEON_DYNASTY_COMMANDER,	no_boosters, no_starters },
  { EXPANSION_STREETS_OF_NEW_CAPENNA,			booster_15_lcurm74, no_starters },
  { EXPANSION_STREETS_OF_NEW_CAPENNA_COMMANDER,	no_boosters, no_starters },
};

/* Todo:
 * See if anyone remembers the rarity distributions for Masters Edition II, III, IV; or get around to removing them.
 */

typedef struct csvid_choices_t
{
  int num;
  card_id_t* csvids;
} csvid_choices_t;

static void add_to_csvid_choices(csvid_choices_t* choices, csvid_t csvid)
{
  ASSERT(choices->num >= 0);

  if (!choices->csvids)
	{
	  ASSERT(choices->num == 0);
	  if (!(choices->csvids = (card_id_t*)malloc(200 * sizeof(card_id_t))))
		fatal("could not malloc %d bytes for choices->csvids", 200 * sizeof(card_id_t));
	}

  if ((choices->num == 200 || choices->num == 400 || choices->num == 800 || choices->num == 1600)
	  && !(choices->csvids = (card_id_t*)realloc(choices->csvids, choices->num * 2 * sizeof(card_id_t))))
	fatal("could not realloc %d bytes for choices->csvids", choices->num * 2 * sizeof(card_id_t));
  if (choices->num == 3200)	// something's clearly off the rails, even for an ANY_RARITY in an unusually large set
	fatal("Tried to insert 3200th card in csvid_t_choices_t");

  choices->csvids[choices->num++] = (card_id_t)(CSVID_RAW(csvid));
}

static int raw_has_subtype(csvid_t csvid, subtype_t subt)
{
  for (int i = 0; i < 7; ++i)
#ifndef SHANDALAR
	if (cards_ptr[csvid]->types[i] == (int)subt)
#else
	if (cards_ptr[csvid].raw_subtype(i) == subt)
#endif
	  return 1;
  return 0;
}

//[[[ account for varying number of copies in early sets (also the GUILDGATE_OR_SHOCKLAND and MYSTICAL_ARCHIVE slots)
typedef struct count_and_card_t
{
  int count;
  card_id_t csvid;
} count_and_card_t;

static const count_and_card_t copies_common_arabian_nights[] =
{
  // from <https://web.archive.org/web/20141123043811/http://www.crystalkeep.com/magic/lists/files/list-an.txt>
  { 4, CARD_ID_ARMY_OF_ALLAH },	// among two variants
  { 4, CARD_ID_BIRD_MAIDEN },	// among two variants
  { 5, CARD_ID_CAMEL },
  { 4, CARD_ID_CUOMBAJJ_WITCHES },
  { 4, CARD_ID_DANDAN },
  { 11, CARD_ID_DESERT },	// yes, 11!
  { 4, CARD_ID_DESERT_NOMADS },
  { 5, CARD_ID_ERG_RAIDERS },	// among two variants
  { 4, CARD_ID_FISHLIVER_OIL },	// among two variants
  { 5, CARD_ID_FLYING_MEN },
  { 4, CARD_ID_GHAZBAN_OGRE },
  { 4, CARD_ID_GIANT_TORTOISE },	// among two variants
  { 5, CARD_ID_HASRAN_OGRESS },	// among two variants
  { 4, CARD_ID_HURR_JACKAL },
  { 5, CARD_ID_KIRD_APE },
  { 4, CARD_ID_METAMORPHOSIS },
  { 5, CARD_ID_MOORISH_CAVALRY },	// among two variants
  { 1, CARD_ID_MOUNTAIN },	// the infamous Arabian Nights basic Mountain
  { 5, CARD_ID_NAFS_ASP },	// among two variants
  { 4, CARD_ID_OUBLIETTE },	// among two variants
  { 4, CARD_ID_PIETY },	// among two variants
  { 4, CARD_ID_RUKH_EGG },	// among two variants
  { 4, CARD_ID_SANDSTORM },
  { 4, CARD_ID_STONE_THROWING_DEVILS },	// among two variants
  { 5, CARD_ID_UNSTABLE_MUTATION },
  { 4, CARD_ID_WAR_ELEPHANT },	// among two variants
  { 5, CARD_ID_WYLULI_WOLF },	// among two variants
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_arabian_nights[] =
{
  // from <https://web.archive.org/web/20141123043811/http://www.crystalkeep.com/magic/lists/files/list-an.txt>
  { 3, CARD_ID_ABU_JAFAR },
  { 2, CARD_ID_ALADDIN },
  { 2, CARD_ID_ALADDINS_LAMP },
  { 2, CARD_ID_ALADDINS_RING },
  { 3, CARD_ID_ALI_BABA },
  { 2, CARD_ID_ALI_FROM_CAIRO },
  { 3, CARD_ID_BAZAAR_OF_BAGHDAD },
  { 2, CARD_ID_BOTTLE_OF_SULEIMAN },
  { 3, CARD_ID_BRASS_MAN },
  { 2, CARD_ID_CITY_IN_A_BOTTLE },
  { 3, CARD_ID_CITY_OF_BRASS },
  { 3, CARD_ID_CYCLONE },
  { 2, CARD_ID_DANCING_SCIMITAR },
  { 3, CARD_ID_DESERT_TWISTER },
  { 2, CARD_ID_DIAMOND_VALLEY },
  { 2, CARD_ID_DROP_OF_HONEY },
  { 2, CARD_ID_EBONY_HORSE },
  { 2, CARD_ID_ELEPHANT_GRAVEYARD },
  { 2, CARD_ID_EL_HAJJAJ },
  { 2, CARD_ID_ERHNAM_DJINN },
  { 3, CARD_ID_EYE_FOR_AN_EYE },
  { 3, CARD_ID_FLYING_CARPET },
  { 2, CARD_ID_GUARDIAN_BEAST },
  { 2, CARD_ID_IFH_BIFF_EFREET },
  { 2, CARD_ID_ISLAND_FISH_JASCONIUS },
  { 2, CARD_ID_ISLAND_OF_WAK_WAK },
  { 2, CARD_ID_JANDORS_RING },
  { 2, CARD_ID_JANDORS_SADDLEBAGS },
  { 3, CARD_ID_JEWELED_BIRD },
  { 2, CARD_ID_JIHAD },
  { 2, CARD_ID_JUNUN_EFREET },
  { 2, CARD_ID_JUZAM_DJINN },
  { 3, CARD_ID_KHABAL_GHOUL },
  { 2, CARD_ID_KING_SULEIMAN },
  { 3, CARD_ID_LIBRARY_OF_ALEXANDRIA },
  { 3, CARD_ID_MAGNETIC_MOUNTAIN },
  { 3, CARD_ID_MERCHANT_SHIP },
  { 2, CARD_ID_MIJAE_DJINN },
  { 4, CARD_ID_OASIS },
  { 2, CARD_ID_OLD_MAN_OF_THE_SEA },
  { 2, CARD_ID_PYRAMIDS },
  { 2, CARD_ID_REPENTANT_BLACKSMITH },
  { 2, CARD_ID_RING_OF_MARUF },
  { 3, CARD_ID_SANDALS_OF_ABDALLAH },
  { 2, CARD_ID_SERENDIB_DJINN },
  { 2, CARD_ID_SERENDIB_EFREET },
  { 2, CARD_ID_SHAHRAZAD },
  { 3, CARD_ID_SINDBAD },
  { 2, CARD_ID_SINGING_TREE },
  { 3, CARD_ID_SORCERESS_QUEEN },
  { 2, CARD_ID_YDWEN_EFREET },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_antiquities[] =
{
  // from <https://web.archive.org/web/20141123043811/http://www.crystalkeep.com/magic/lists/files/list-aq.txt>
  { 4, CARD_ID_AMULET_OF_KROOG },
  { 4, CARD_ID_ARGIVIAN_BLACKSMITH },
  { 4, CARD_ID_ARGOTHIAN_PIXIES },
  { 4, CARD_ID_ARGOTHIAN_TREEFOLK },
  { 4, CARD_ID_ARTIFACT_BLAST },
  { 4, CARD_ID_ARTIFACT_POSSESSION },
  { 4, CARD_ID_ARTIFACT_WARD },
  { 4, CARD_ID_ATOG },
  { 4, CARD_ID_BATTERING_RAM },
  { 4, CARD_ID_CLAY_STATUE },
  { 4, CARD_ID_CRUMBLE },
  { 1, CARD_ID_CURSED_RACK },
  { 4, CARD_ID_DRAFNAS_RESTORATION },
  { 4, CARD_ID_DRAGON_ENGINE },
  { 1, CARD_ID_FELDONS_CANE },
  { 4, CARD_ID_GRAPESHOT_CATAPULT },
  { 1, CARD_ID_MISHRAS_FACTORY },	// three other variants are each U1
  { 4, CARD_ID_ORCISH_MECHANICS },
  { 4, CARD_ID_ORNITHOPTER },
  { 4, CARD_ID_PHYREXIAN_GREMLINS },
  { 4, CARD_ID_PRIEST_OF_YAWGMOTH },
  { 4, CARD_ID_RECONSTRUCTION },
  { 4, CARD_ID_REVERSE_POLARITY },
  { 4, CARD_ID_SAGE_OF_LAT_NAM },
  { 4, CARD_ID_STAFF_OF_ZEGON },
  { 1, CARD_ID_STRIP_MINE },	// three other variants are each U1
  { 4, CARD_ID_TABLET_OF_EPITYR },
  { 4, CARD_ID_URZAS_CHALICE },
  { 6, CARD_ID_URZAS_MINE },	// among four variants
  { 6, CARD_ID_URZAS_POWER_PLANT },	// among four variants
  { 6, CARD_ID_URZAS_TOWER },	// among four variants
  { 4, CARD_ID_YOTIAN_SOLDIER },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_antiquities[] =
{
  // from <https://web.archive.org/web/20141123043811/http://www.crystalkeep.com/magic/lists/files/list-aq.txt>
  { 1, CARD_ID_ARGIVIAN_ARCHAEOLOGIST },
  { 2, CARD_ID_ARMAGEDDON_CLOCK },
  { 2, CARD_ID_ASHNODS_ALTAR },
  { 2, CARD_ID_ASHNODS_BATTLE_GEAR },
  { 3, CARD_ID_ASHNODS_TRANSMOGRANT },
  { 1, CARD_ID_BRONZE_TABLET },
  { 1, CARD_ID_CANDELABRA_OF_TAWNOS },
  { 3, CARD_ID_CIRCLE_OF_PROTECTION_ARTIFACTS },
  { 3, CARD_ID_CITANUL_DRUID },
  { 1, CARD_ID_CLOCKWORK_AVIAN },
  { 1, CARD_ID_COLOSSUS_OF_SARDIA },
  { 1, CARD_ID_CORAL_HELM },
  { 3, CARD_ID_DAMPING_FIELD },
  { 3, CARD_ID_DETONATE },
  { 3, CARD_ID_DWARVEN_WEAPONSMITH },
  { 3, CARD_ID_ENERGY_FLUX },
  { 1, CARD_ID_GAEAS_AVENGER },
  { 3, CARD_ID_GATE_TO_PHYREXIA },
  { 3, CARD_ID_GOBLIN_ARTISANS },
  { 1, CARD_ID_GOLGOTHIAN_SYLEX },
  { 3, CARD_ID_HAUNTING_WIND },
  { 1, CARD_ID_HURKYLS_RECALL },
  { 3, CARD_ID_IVORY_TOWER },
  { 2, CARD_ID_JALUM_TOME },
  { 3, CARD_ID_MARTYRS_OF_KORLIS },
  { 3, CARD_ID_MIGHTSTONE },
  { 3, CARD_ID_MILLSTONE },
  { 3, CARD_ID_MISHRAS_FACTORY },	// among three variants; a fourth is C1
  { 1, CARD_ID_MISHRAS_WAR_MACHINE },
  { 1, CARD_ID_MISHRAS_WORKSHOP },
  { 1, CARD_ID_OBELISK_OF_UNDOING },
  { 3, CARD_ID_ONULET },
  { 3, CARD_ID_POWERLEECH },
  { 3, CARD_ID_POWER_ARTIFACT },
  { 3, CARD_ID_PRIMAL_CLAY },
  { 3, CARD_ID_RAKALITE },
  { 3, CARD_ID_ROCKET_LAUNCHER },
  { 1, CARD_ID_SHAPESHIFTER },
  { 1, CARD_ID_SHATTERSTORM },
  { 3, CARD_ID_STRIP_MINE },	// among three variants; a fourth is C1
  { 3, CARD_ID_SU_CHI },
  { 1, CARD_ID_TAWNOSS_COFFIN },
  { 3, CARD_ID_TAWNOSS_WAND },
  { 3, CARD_ID_TAWNOSS_WEAPONRY },
  { 1, CARD_ID_TETRAVUS },
  { 3, CARD_ID_THE_RACK },
  { 3, CARD_ID_TITANIAS_SONG },
  { 3, CARD_ID_TRANSMUTE_ARTIFACT },
  { 1, CARD_ID_TRISKELION },
  { 1, CARD_ID_URZAS_AVENGER },
  { 1, CARD_ID_URZAS_MITER },
  { 3, CARD_ID_WALL_OF_SPEARS },
  { 3, CARD_ID_WEAKSTONE },
  { 3, CARD_ID_XENIC_POLTERGEIST },
  { 1, CARD_ID_YAWGMOTH_DEMON },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_the_dark[] =
{
  // from <https://web.archive.org/web/20140320090546/http://www.crystalkeep.com/magic/lists/files/list-dk.txt>
  /* It's tempting to handle at least commons like we do with Legends' commons and uncommons, but I don't care to
   * verify Manalink.csv lists the base rarity correctly (and I know it's wrong for Maze of Ith). */
  { 3, CARD_ID_ASHES_TO_ASHES },
  { 3, CARD_ID_BOG_IMP },
  { 3, CARD_ID_BOG_RATS },
  { 3, CARD_ID_BRAINWASH },
  { 3, CARD_ID_CARNIVOROUS_PLANT },
  { 3, CARD_ID_DARK_HEART_OF_THE_WOOD },
  { 3, CARD_ID_DEEP_WATER },
  { 3, CARD_ID_DROWNED },
  { 3, CARD_ID_DUST_TO_DUST },
  { 3, CARD_ID_EROSION },
  { 3, CARD_ID_FESTIVAL },
  { 3, CARD_ID_FISSURE },
  { 3, CARD_ID_GAEAS_TOUCH },
  { 3, CARD_ID_GHOST_SHIP },
  { 3, CARD_ID_GIANT_SHARK },
  { 3, CARD_ID_GOBLINS_OF_THE_FLARG },
  { 3, CARD_ID_GOBLIN_CAVES },
  { 3, CARD_ID_GOBLIN_DIGGING_TEAM },
  { 3, CARD_ID_GOBLIN_HERO },
  { 3, CARD_ID_GOBLIN_ROCK_SLED },
  { 3, CARD_ID_GOBLIN_SHRINE },
  { 3, CARD_ID_HOLY_LIGHT },
  { 3, CARD_ID_INQUISITION },
  { 3, CARD_ID_LAND_LEECHES },
  { 3, CARD_ID_MARSH_GAS },
  { 3, CARD_ID_MARSH_GOBLINS },
  { 3, CARD_ID_MARSH_VIPER },
  { 1, CARD_ID_MAZE_OF_ITH },	// the only common that's not a C3
  { 3, CARD_ID_MIRACLE_WORKER },
  { 3, CARD_ID_MORALE },
  { 3, CARD_ID_MURK_DWELLERS },
  { 3, CARD_ID_PIKEMEN },
  { 3, CARD_ID_RIPTIDE },
  { 3, CARD_ID_SAVAEN_ELVES },
  { 3, CARD_ID_SCARWOOD_GOBLINS },
  { 3, CARD_ID_SCAVENGER_FOLK },
  { 3, CARD_ID_SQUIRE },
  { 3, CARD_ID_SUNKEN_CITY },
  { 3, CARD_ID_VENOM },
  { 3, CARD_ID_WATER_WURM },
  { 3, CARD_ID_WORD_OF_BINDING },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_the_dark[] =
{
  // from <https://web.archive.org/web/20140320090546/http://www.crystalkeep.com/magic/lists/files/list-dk.txt>
  { 2, CARD_ID_AMNESIA },
  { 2, CARD_ID_ANGRY_MOB },
  { 1, CARD_ID_APPRENTICE_WIZARD },
  { 1, CARD_ID_BALL_LIGHTNING },
  { 2, CARD_ID_BANSHEE },
  { 1, CARD_ID_BARLS_CAGE },
  { 1, CARD_ID_BLOOD_MOON },
  { 2, CARD_ID_BLOOD_OF_THE_MARTYR },
  { 2, CARD_ID_BONE_FLUTE },
  { 2, CARD_ID_BOOK_OF_RASS },
  { 2, CARD_ID_BROTHERS_OF_FIRE },
  { 2, CARD_ID_CAVE_PEOPLE },
  { 1, CARD_ID_CITY_OF_SHADOWS },
  { 1, CARD_ID_CLEANSING },
  { 2, CARD_ID_COAL_GOLEM },
  { 2, CARD_ID_CURSE_ARTIFACT },
  { 1, CARD_ID_DANCE_OF_MANY },
  { 2, CARD_ID_DARK_SPHERE },
  { 2, CARD_ID_DIABOLIC_MACHINE },
  { 2, CARD_ID_EATER_OF_THE_DEAD },
  { 2, CARD_ID_ELECTRIC_EEL },
  { 2, CARD_ID_ELVES_OF_DEEP_SHADOW },
  { 1, CARD_ID_ETERNAL_FLAME },
  { 1, CARD_ID_EXORCIST },
  { 2, CARD_ID_FASTING },
  { 2, CARD_ID_FELLWAR_STONE },
  { 2, CARD_ID_FIRE_AND_BRIMSTONE },
  { 2, CARD_ID_FIRE_DRAKE },
  { 2, CARD_ID_FLOOD },
  { 2, CARD_ID_FOUNTAIN_OF_YOUTH },
  { 1, CARD_ID_FRANKENSTEINS_MONSTER },
  { 1, CARD_ID_GOBLIN_WIZARD },
  { 1, CARD_ID_GRAVE_ROBBERS },
  { 1, CARD_ID_HIDDEN_PATH },
  { 1, CARD_ID_INFERNO },
  { 1, CARD_ID_KNIGHTS_OF_THORN },
  { 1, CARD_ID_LEVIATHAN },
  { 2, CARD_ID_LIVING_ARMOR },
  { 1, CARD_ID_LURKER },
  { 1, CARD_ID_MANA_CLASH },
  { 1, CARD_ID_MANA_VORTEX },
  { 1, CARD_ID_MARTYRS_CRY },
  { 2, CARD_ID_MERFOLK_ASSASSIN },
  { 1, CARD_ID_MIND_BOMB },
  { 1, CARD_ID_NAMELESS_RACE },
  { 2, CARD_ID_NECROPOLIS },
  { 1, CARD_ID_NIALL_SILVAIN },
  { 2, CARD_ID_ORC_GENERAL },
  { 2, CARD_ID_PEOPLE_OF_THE_WOODS },
  { 1, CARD_ID_PREACHER },
  { 1, CARD_ID_PSYCHIC_ALLERGY },
  { 1, CARD_ID_RAG_MAN },
  { 2, CARD_ID_REFLECTING_MIRROR },
  { 2, CARD_ID_RUNESWORD },
  { 1, CARD_ID_SAFE_HAVEN },
  { 2, CARD_ID_SCARECROW },
  { 1, CARD_ID_SCARWOOD_BANDITS },
  { 2, CARD_ID_SCARWOOD_HAG },
  { 1, CARD_ID_SEASON_OF_THE_WITCH },
  { 2, CARD_ID_SISTERS_OF_THE_FLAME },
  { 2, CARD_ID_SKULL_OF_ORM },
  { 1, CARD_ID_SORROWS_PATH },
  { 2, CARD_ID_SPITTING_SLUG },
  { 2, CARD_ID_STANDING_STONES },
  { 1, CARD_ID_STONE_CALENDAR },
  { 2, CARD_ID_TANGLE_KELP },
  { 2, CARD_ID_THE_FALLEN },
  { 2, CARD_ID_TIVADARS_CRUSADE },
  { 2, CARD_ID_TORMODS_CRYPT },
  { 2, CARD_ID_TOWER_OF_COIREALL },
  { 1, CARD_ID_TRACKER },
  { 2, CARD_ID_UNCLE_ISTVAN },
  { 2, CARD_ID_WAND_OF_ITH },
  { 2, CARD_ID_WAR_BARGE },
  { 2, CARD_ID_WHIPPOORWILL },
  { 1, CARD_ID_WITCH_HUNTER },
  { 1, CARD_ID_WORMS_OF_THE_EARTH },
  { 1, CARD_ID_WORMWOOD_TREEFOLK },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_fallen_empires[] =
{
  // from <https://web.archive.org/web/20120725054511/http://www.crystalkeep.com/magic/lists/files/list-fe.txt>
  { 4, CARD_ID_ARMOR_THRULL },	// among four variants
  { 4, CARD_ID_BASAL_THRULL },	// among four variants
  { 4, CARD_ID_BRASSCLAW_ORCS },	// among four variants
  { 4, CARD_ID_COMBAT_MEDIC },	// among four variants
  { 1, CARD_ID_DELIFS_CONE },	// Really?  There was only one art variant, but it seems like I pulled zillions.
  { 3, CARD_ID_DWARVEN_SOLDIER },	// among three variants
  { 4, CARD_ID_ELVEN_FORTRESS },	// among four variants
  { 3, CARD_ID_ELVISH_HUNTER },	// among three variants
  { 3, CARD_ID_ELVISH_SCOUT },	// among three variants
  { 3, CARD_ID_FARRELS_ZEALOT },	// among three variants
  { 3, CARD_ID_GOBLIN_CHIRURGEON },	// among three variants
  { 3, CARD_ID_GOBLIN_GRENADE },	// among three variants
  { 4, CARD_ID_GOBLIN_WAR_DRUMS },	// among four variants
  { 3, CARD_ID_HIGH_TIDE },	// among three variants
  { 4, CARD_ID_HOMARID },	// among four variants
  { 3, CARD_ID_HOMARID_WARRIOR },	// among three variants
  { 4, CARD_ID_HYMN_TO_TOURACH },	// among four variants
  { 4, CARD_ID_ICATIAN_INFANTRY },	// among four variants
  { 3, CARD_ID_ICATIAN_JAVELINEERS },	// among three variants
  { 3, CARD_ID_ICATIAN_MONEYCHANGER },	// among three variants
  { 4, CARD_ID_ICATIAN_SCOUT },	// among four variants
  { 3, CARD_ID_INITIATES_OF_THE_EBON_HAND },	// among three variants
  { 4, CARD_ID_MERSEINE },	// among four variants
  { 3, CARD_ID_MINDSTAB_THRULL },	// among three variants
  { 3, CARD_ID_NECRITE },	// among three variants
  { 3, CARD_ID_NIGHT_SOIL },	// among three variants
  { 3, CARD_ID_ORCISH_SPY },	// among three variants
  { 4, CARD_ID_ORCISH_VETERAN },	// among four variants
  { 3, CARD_ID_ORDER_OF_LEITBUR },	// among three variants
  { 3, CARD_ID_ORDER_OF_THE_EBON_HAND },	// among three variants
  { 3, CARD_ID_SPORE_CLOUD },	// among three variants
  { 4, CARD_ID_THALLID },	// among four variants
  { 4, CARD_ID_THORN_THALLID },	// among four variants
  { 3, CARD_ID_TIDAL_FLATS },	// among three variants
  { 3, CARD_ID_VODALIAN_MAGE },	// among three variants
  { 4, CARD_ID_VODALIAN_SOLDIERS },	// among four variants
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_fallen_empires[] =
{
  // from <https://web.archive.org/web/20120725054511/http://www.crystalkeep.com/magic/lists/files/list-fe.txt>
  { 1, CARD_ID_AEOLIPILE },
  { 1, CARD_ID_BALM_OF_RESTORATION },
  { 1, CARD_ID_BOTTOMLESS_VAULT },
  { 3, CARD_ID_BREEDING_PIT },
  { 1, CARD_ID_CONCH_HORN },
  { 3, CARD_ID_DEEP_SPAWN },
  { 1, CARD_ID_DELIFS_CUBE },
  { 1, CARD_ID_DERELOR },
  { 1, CARD_ID_DRACONIAN_CYLIX },
  { 1, CARD_ID_DWARVEN_ARMORER },
  { 3, CARD_ID_DWARVEN_CATAPULT },
  { 1, CARD_ID_DWARVEN_HOLD },
  { 3, CARD_ID_DWARVEN_LIEUTENANT },
  { 2, CARD_ID_DWARVEN_RUINS },
  { 1, CARD_ID_EBON_PRAETOR },
  { 2, CARD_ID_EBON_STRONGHOLD },
  { 1, CARD_ID_ELVEN_LYRE },
  { 1, CARD_ID_ELVISH_FARMER },
  { 3, CARD_ID_FARRELITE_PRIEST },
  { 3, CARD_ID_FARRELS_MANTLE },
  { 3, CARD_ID_FERAL_THALLID },
  { 1, CARD_ID_FUNGAL_BLOOM },
  { 1, CARD_ID_GOBLIN_FLOTILLA },
  { 3, CARD_ID_GOBLIN_KITES },
  { 1, CARD_ID_GOBLIN_WARRENS },
  { 1, CARD_ID_HAND_OF_JUSTICE },
  { 2, CARD_ID_HAVENWOOD_BATTLEGROUND },
  { 3, CARD_ID_HEROISM },
  { 1, CARD_ID_HOLLOW_TREES },
  { 1, CARD_ID_HOMARID_SHAMAN },
  { 3, CARD_ID_HOMARID_SPAWNING_BED },
  { 1, CARD_ID_ICATIAN_LIEUTENANT },
  { 3, CARD_ID_ICATIAN_PHALANX },
  { 3, CARD_ID_ICATIAN_PRIEST },
  { 1, CARD_ID_ICATIAN_SKIRMISHERS },
  { 1, CARD_ID_ICATIAN_STORE },
  { 1, CARD_ID_ICATIAN_TOWN },
  { 1, CARD_ID_IMPLEMENTS_OF_SACRIFICE },
  { 3, CARD_ID_ORCISH_CAPTAIN },
  { 1, CARD_ID_ORGG },
  { 3, CARD_ID_RAIDING_PARTY },
  { 1, CARD_ID_RAINBOW_VALE },
  { 1, CARD_ID_RING_OF_RENEWAL },
  { 1, CARD_ID_RIVER_MERFOLK },
  { 2, CARD_ID_RUINS_OF_TROKAIR },
  { 1, CARD_ID_SAND_SILOS },
  { 3, CARD_ID_SEASINGER },
  { 3, CARD_ID_SOUL_EXCHANGE },
  { 1, CARD_ID_SPIRIT_SHIELD },
  { 3, CARD_ID_SPORE_FLOWER },
  { 3, CARD_ID_SVYELUNITE_PRIEST },
  { 2, CARD_ID_SVYELUNITE_TEMPLE },
  { 3, CARD_ID_THALLID_DEVOURER },
  { 3, CARD_ID_THELONITE_DRUID },
  { 1, CARD_ID_THELONITE_MONK },
  { 3, CARD_ID_THELONS_CHANT },
  { 1, CARD_ID_THELONS_CURSE },
  { 1, CARD_ID_THRULL_CHAMPION },
  { 3, CARD_ID_THRULL_RETAINER },
  { 3, CARD_ID_THRULL_WIZARD },
  { 3, CARD_ID_TIDAL_INFLUENCE },
  { 3, CARD_ID_TOURACHS_CHANT },
  { 1, CARD_ID_TOURACHS_GATE },
  { 1, CARD_ID_VODALIAN_KNIGHTS },
  { 1, CARD_ID_VODALIAN_WAR_MACHINE },
  { 1, CARD_ID_ZELYON_SWORD },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_chronicles[] =
{
  // from <https://web.archive.org/web/20120725053844/http://www.crystalkeep.com/magic/lists/files/list-ch.txt>
  { 3, CARD_ID_ACTIVE_VOLCANO },
  { 3, CARD_ID_ARGOTHIAN_PIXIES },
  { 2, CARD_ID_ASHNODS_ALTAR },
  { 2, CARD_ID_ASHNODS_TRANSMOGRANT },
  { 3, CARD_ID_BOG_RATS },
  { 3, CARD_ID_BOOMERANG },
  { 3, CARD_ID_CAT_WARRIORS },
  { 3, CARD_ID_CUOMBAJJ_WITCHES },
  { 3, CARD_ID_DANDAN },
  { 3, CARD_ID_DAVENANT_ARCHER },
  { 3, CARD_ID_DIVINE_OFFERING },
  { 3, CARD_ID_EMERALD_DRAGONFLY },
  { 2, CARD_ID_FELDONS_CANE },
  { 3, CARD_ID_FISHLIVER_OIL },
  { 3, CARD_ID_FLASH_FLOOD },
  { 2, CARD_ID_FOUNTAIN_OF_YOUTH },
  { 3, CARD_ID_GHAZBAN_OGRE },
  { 3, CARD_ID_GIANT_SLUG },
  { 3, CARD_ID_GOBLINS_OF_THE_FLARG },
  { 3, CARD_ID_GOBLIN_DIGGING_TEAM },
  { 3, CARD_ID_GOBLIN_SHRINE },
  { 3, CARD_ID_HASRAN_OGRESS },
  { 3, CARD_ID_INDESTRUCTIBLE_AURA },
  { 3, CARD_ID_KEEPERS_OF_THE_FAITH },
  { 1, CARD_ID_KEI_TAKAHASHI },
  { 2, CARD_ID_LIVING_ARMOR },
  { 1, CARD_ID_MARHAULT_ELSDRAGON },
  { 3, CARD_ID_METAMORPHOSIS },
  { 3, CARD_ID_MOUNTAIN_YETI },
  { 3, CARD_ID_REMOVE_SOUL },
  { 3, CARD_ID_REPENTANT_BLACKSMITH },
  { 2, CARD_ID_RUNESWORD },
  { 3, CARD_ID_SCAVENGER_FOLK },
  { 1, CARD_ID_SIVITRI_SCARZAM },
  { 1, CARD_ID_TOBIAS_ANDRION },
  { 2, CARD_ID_TORMODS_CRYPT },
  { 1, CARD_ID_TOR_WAUKI },
  { 3, CARD_ID_TRANSMUTATION },
  { 4, CARD_ID_URZAS_MINE },	// among four variants
  { 4, CARD_ID_URZAS_POWER_PLANT },	// among four variants
  { 4, CARD_ID_URZAS_TOWER },	// among four variants
  { 3, CARD_ID_WALL_OF_HEAT },
  { 3, CARD_ID_WALL_OF_SHADOWS },
  { 3, CARD_ID_WALL_OF_VAPOR },
  { 3, CARD_ID_WAR_ELEPHANT },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_chronicles[] =
{
  // from <https://web.archive.org/web/20120725053844/http://www.crystalkeep.com/magic/lists/files/list-ch.txt>
  { 3, CARD_ID_ABU_JAFAR },
  { 1, CARD_ID_AKRON_LEGIONNAIRE },
  { 1, CARD_ID_ALADDIN },
  { 1, CARD_ID_ANGELIC_VOICES },
  { 1, CARD_ID_ARCADES_SABBOTH },
  { 1, CARD_ID_ARENA_OF_THE_ANCIENTS },
  { 1, CARD_ID_AXELROD_GUNNARSON },
  { 1, CARD_ID_AYESHA_TANAKA },
  { 3, CARD_ID_AZURE_DRAKE },
  { 3, CARD_ID_BANSHEE },
  { 1, CARD_ID_BARLS_CAGE },
  { 3, CARD_ID_BEASTS_OF_BOGARDAN },
  { 1, CARD_ID_BLOOD_MOON },
  { 3, CARD_ID_BLOOD_OF_THE_MARTYR },
  { 1, CARD_ID_BOOK_OF_RASS },
  { 1, CARD_ID_BRONZE_HORSE },
  { 1, CARD_ID_CHROMIUM },
  { 1, CARD_ID_CITY_OF_BRASS },
  { 3, CARD_ID_COCOON },
  { 1, CARD_ID_CONCORDANT_CROSSROADS },
  { 3, CARD_ID_CRAW_GIANT },
  { 1, CARD_ID_CYCLONE },
  { 1, CARD_ID_DAKKON_BLACKBLADE },
  { 1, CARD_ID_DANCE_OF_MANY },
  { 3, CARD_ID_ENCHANTMENT_ALTERATION },
  { 3, CARD_ID_ERHNAM_DJINN },
  { 3, CARD_ID_FALLEN_ANGEL },
  { 3, CARD_ID_FIRE_DRAKE },
  { 1, CARD_ID_GABRIEL_ANGELFIRE },
  { 1, CARD_ID_GAUNTLETS_OF_CHAOS },
  { 3, CARD_ID_GOBLIN_ARTISANS },
  { 1, CARD_ID_HELLS_CARETAKER },
  { 1, CARD_ID_HORN_OF_DEAFENING },
  { 3, CARD_ID_IVORY_GUARDIANS },
  { 1, CARD_ID_JALUM_TOME },
  { 1, CARD_ID_JEWELED_BIRD },
  { 1, CARD_ID_JOHAN },
  { 1, CARD_ID_JUXTAPOSE },
  { 1, CARD_ID_LANDS_EDGE },
  { 1, CARD_ID_NEBUCHADNEZZAR },
  { 1, CARD_ID_NICOL_BOLAS },
  { 1, CARD_ID_OBELISK_OF_UNDOING },
  { 1, CARD_ID_PALLADIA_MORS },
  { 1, CARD_ID_PETRA_SPHINX },
  { 3, CARD_ID_PRIMORDIAL_OOZE },
  { 3, CARD_ID_PUPPET_MASTER },
  { 3, CARD_ID_RABID_WOMBAT },
  { 1, CARD_ID_RAKALITE },
  { 3, CARD_ID_RECALL },
  { 1, CARD_ID_REVELATION },
  { 1, CARD_ID_RUBINIA_SOULSINGER },
  { 1, CARD_ID_SAFE_HAVEN },
  { 1, CARD_ID_SENTINEL },
  { 1, CARD_ID_SERPENT_GENERATOR },
  { 3, CARD_ID_SHIELD_WALL },
  { 3, CARD_ID_SHIMIAN_NIGHT_STALKER },
  { 1, CARD_ID_SOLKANAR_THE_SWAMP_KING },
  { 1, CARD_ID_STANGG },
  { 3, CARD_ID_STORM_SEEKER },
  { 3, CARD_ID_TAKKLEMAGGOT },
  { 1, CARD_ID_TELEPORT },
  { 3, CARD_ID_THE_FALLEN },
  { 1, CARD_ID_THE_WRETCHED },
  { 1, CARD_ID_TRIASSIC_EGG },
  { 1, CARD_ID_VAEVICTIS_ASMADI },
  { 1, CARD_ID_VOODOO_DOLL },
  { 3, CARD_ID_WALL_OF_OPPOSITION },
  { 3, CARD_ID_WALL_OF_WONDER },
  { 3, CARD_ID_WITCH_HUNTER },
  { 1, CARD_ID_XIRA_ARIEN },
  { 1, CARD_ID_YAWGMOTH_DEMON },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_homelands[] =
{
  // from <https://web.archive.org/web/20120725050747/http://www.crystalkeep.com/magic/lists/files/list-hl.txt>
  { 4, CARD_ID_ABBEY_MATRON },	// among two variants
  { 4, CARD_ID_ALIBANS_TOWER },	// among two variants
  { 1, CARD_ID_AMBUSH },
  { 4, CARD_ID_AMBUSH_PARTY },	// among two variants
  { 4, CARD_ID_ANABA_BODYGUARD },	// among two variants
  { 4, CARD_ID_ANABA_SHAMAN },	// among two variants
  { 4, CARD_ID_AYSEN_BUREAUCRATS },	// among two variants
  { 4, CARD_ID_CARAPACE },	// among two variants
  { 4, CARD_ID_CEMETERY_GATE },	// among two variants
  { 1, CARD_ID_CLOCKWORK_GNOMES },
  { 1, CARD_ID_CLOCKWORK_STEED },
  { 1, CARD_ID_CLOCKWORK_SWARM },
  { 1, CARD_ID_CORAL_REEF },
  { 4, CARD_ID_DARK_MAZE },	// among two variants
  { 4, CARD_ID_DRY_SPELL },	// among two variants
  { 4, CARD_ID_DWARVEN_TRADER },	// among two variants
  { 1, CARD_ID_EBONY_RHINO },
  { 4, CARD_ID_FEAST_OF_THE_UNICORN },	// among two variants
  { 4, CARD_ID_FOLK_OF_AN_HAVVA },	// among two variants
  { 1, CARD_ID_FUNERAL_MARCH },
  { 4, CARD_ID_GIANT_ALBATROSS },	// among two variants
  { 1, CARD_ID_HEADSTONE },
  { 4, CARD_ID_HUNGRY_MIST },	// among two variants
  { 1, CARD_ID_JINX },
  { 1, CARD_ID_JOVENS_FERRETS },
  { 4, CARD_ID_LABYRINTH_MINOTAUR },	// among two variants
  { 1, CARD_ID_LEAPING_LIZARD },
  { 4, CARD_ID_MEMORY_LAPSE },	// among two variants
  { 1, CARD_ID_MERCHANT_SCROLL },
  { 4, CARD_ID_MESA_FALCON },	// among two variants
  { 4, CARD_ID_REEF_PIRATES },	// among two variants
  { 1, CARD_ID_RENEWAL },
  { 1, CARD_ID_ROTEROTHOPTER },
  { 4, CARD_ID_SAMITE_ALCHEMIST },	// among two variants
  { 4, CARD_ID_SENGIR_BATS },	// among two variants
  { 1, CARD_ID_SERRATED_ARROWS },
  { 1, CARD_ID_SERRA_PALADIN },
  { 4, CARD_ID_SHRINK },	// among two variants
  { 4, CARD_ID_TORTURE },	// among two variants
  { 4, CARD_ID_TRADE_CARAVAN },	// among two variants
  { 4, CARD_ID_WILLOW_FAERIE },	// among two variants
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_homelands[] =
{
  // from <https://web.archive.org/web/20120725050747/http://www.crystalkeep.com/magic/lists/files/list-hl.txt>
  { 3, CARD_ID_ABBEY_GARGOYLES },
  { 3, CARD_ID_AETHER_STORM },
  { 1, CARD_ID_ANABA_ANCESTOR },
  { 1, CARD_ID_ANABA_SPIRIT_CRAFTER },
  { 1, CARD_ID_AN_HAVVA_CONSTABLE },
  { 3, CARD_ID_AN_HAVVA_INN },
  { 3, CARD_ID_AN_HAVVA_TOWNSHIP },
  { 1, CARD_ID_AN_ZERRIN_RUINS },
  { 1, CARD_ID_APOCALYPSE_CHIME },
  { 1, CARD_ID_AUTUMN_WILLOW },
  { 3, CARD_ID_AYSEN_ABBEY },
  { 1, CARD_ID_AYSEN_CRUSADER },
  { 1, CARD_ID_AYSEN_HIGHWAY },
  { 1, CARD_ID_BAKIS_CURSE },
  { 1, CARD_ID_BARON_SENGIR },
  { 1, CARD_ID_BEAST_WALKERS },
  { 1, CARD_ID_BLACK_CARRIAGE },
  { 1, CARD_ID_BROKEN_VISAGE },
  { 3, CARD_ID_CASTLE_SENGIR },
  { 1, CARD_ID_CHAIN_STASIS },
  { 1, CARD_ID_CHANDLER },
  { 1, CARD_ID_DAUGHTER_OF_AUTUMN },
  { 3, CARD_ID_DEATH_SPEAKERS },
  { 1, CARD_ID_DIDGERIDOO },
  { 3, CARD_ID_DRUDGE_SPELL },
  { 1, CARD_ID_DWARVEN_PONY },
  { 1, CARD_ID_DWARVEN_SEA_CLAN },
  { 3, CARD_ID_ERON_THE_RELENTLESS },
  { 3, CARD_ID_EVAPORATE },
  { 1, CARD_ID_FAERIE_NOBLE },
  { 1, CARD_ID_FEROZS_BAN },
  { 1, CARD_ID_FORGET },
  { 3, CARD_ID_GHOST_HOUNDS },
  { 3, CARD_ID_GIANT_OYSTER },
  { 1, CARD_ID_GRANDMOTHER_SENGIR },
  { 1, CARD_ID_GREATER_WEREWOLF },
  { 1, CARD_ID_HAZDUHR_THE_ABBOT },
  { 1, CARD_ID_HEART_WOLF },
  { 3, CARD_ID_IHSANS_SHADE },
  { 3, CARD_ID_IRINI_SENGIR },
  { 1, CARD_ID_IRONCLAW_CURSE },
  { 1, CARD_ID_JOVEN },
  { 3, CARD_ID_JOVENS_TOOLS },
  { 1, CARD_ID_KOSKUN_FALLS },
  { 3, CARD_ID_KOSKUN_KEEP },
  { 1, CARD_ID_LEECHES },
  { 1, CARD_ID_MAMMOTH_HARNESS },
  { 1, CARD_ID_MARJHAN },
  { 1, CARD_ID_MYSTIC_DECREE },
  { 1, CARD_ID_NARWHAL },
  { 3, CARD_ID_ORCISH_MINE },
  { 1, CARD_ID_PRIMAL_ORDER },
  { 1, CARD_ID_PROPHECY },
  { 3, CARD_ID_RASHKA_THE_SLAYER },
  { 3, CARD_ID_RETRIBUTION },
  { 1, CARD_ID_REVEKA_WIZARD_SAVANT },
  { 3, CARD_ID_ROOTS },
  { 3, CARD_ID_ROOT_SPIDER },
  { 1, CARD_ID_RYSORIAN_BADGER },
  { 3, CARD_ID_SEA_SPRITE },
  { 3, CARD_ID_SEA_TROLL },
  { 1, CARD_ID_SENGIR_AUTOCRAT },
  { 1, CARD_ID_SERRA_AVIARY },
  { 1, CARD_ID_SERRA_BESTIARY },
  { 3, CARD_ID_SERRA_INQUISITORS },
  { 1, CARD_ID_SORAYA_THE_FALCONER },
  { 3, CARD_ID_SPECTRAL_BEARS },
  { 1, CARD_ID_TIMMERIAN_FIENDS },
  { 1, CARD_ID_TRUCE },
  { 1, CARD_ID_VELDRANE_OF_SENGIR },
  { 1, CARD_ID_WALL_OF_KELP },
  { 1, CARD_ID_WILLOW_PRIESTESS },
  { 1, CARD_ID_WINTER_SKY },
  { 3, CARD_ID_WIZARDS_SCHOOL },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_common_alliances[] =
{
  // from <https://web.archive.org/web/20120725053839/http://www.crystalkeep.com/magic/lists/files/list-al.txt>
  // each common in Alliances had two variants, without exception
  { 2, CARD_ID_AESTHIR_GLIDER },
  { 2, CARD_ID_AGENT_OF_STROMGALD },
  { 2, CARD_ID_ARCANE_DENIAL },
  { 2, CARD_ID_ASTROLABE },
  { 2, CARD_ID_AWESOME_PRESENCE },
  { 2, CARD_ID_BALDUVIAN_WAR_MAKERS },
  { 2, CARD_ID_BENTHIC_EXPLORERS },
  { 3, CARD_ID_BESTIAL_FURY },
  { 2, CARD_ID_CARRIER_PIGEONS },
  { 2, CARD_ID_CASTING_OF_BONES },
  { 2, CARD_ID_ELVISH_RANGER },
  { 2, CARD_ID_ENSLAVED_SCOUT },
  { 2, CARD_ID_ERRAND_OF_DUTY },
  { 3, CARD_ID_FEVERED_STRENGTH },
  { 2, CARD_ID_FORESIGHT },
  { 2, CARD_ID_FYNDHORN_DRUID },
  { 2, CARD_ID_GIFT_OF_THE_WOODS },
  { 3, CARD_ID_GORILLA_BERSERKERS },
  { 2, CARD_ID_GORILLA_CHIEFTAIN },
  { 2, CARD_ID_GORILLA_WAR_CRY },
  { 3, CARD_ID_GUERRILLA_TACTICS },
  { 2, CARD_ID_INSIDIOUS_BOOKWORMS },
  { 2, CARD_ID_KJELDORAN_ESCORT },
  { 2, CARD_ID_KJELDORAN_PRIDE },
  { 2, CARD_ID_LAT_NAMS_LEGACY },
  { 2, CARD_ID_LIM_DULS_HIGH_GUARD },
  { 2, CARD_ID_MARTYRDOM },
  { 2, CARD_ID_NOBLE_STEEDS },
  { 2, CARD_ID_PHANTASMAL_FIEND },
  { 2, CARD_ID_PHYREXIAN_BOON },
  { 2, CARD_ID_PHYREXIAN_WAR_BEAST },
  { 2, CARD_ID_REINFORCEMENTS },
  { 2, CARD_ID_ROYAL_HERBALIST },
  { 2, CARD_ID_SOLDEVI_ADNATE },
  { 2, CARD_ID_SOLDEVI_HERETIC },
  { 3, CARD_ID_SOLDEVI_SAGE },
  { 2, CARD_ID_SOLDEVI_SENTRY },
  { 2, CARD_ID_SOLDEVI_STEAM_BEAST },
  { 2, CARD_ID_STENCH_OF_DECAY },
  { 3, CARD_ID_STORM_CROW },
  { 2, CARD_ID_STORM_SHAMAN },
  { 3, CARD_ID_SWAMP_MOSQUITO },
  { 3, CARD_ID_TASTE_OF_PARADISE },
  { 2, CARD_ID_UNDERGROWTH },
  { 2, CARD_ID_VARCHILDS_CRUSADER },
  { 2, CARD_ID_VETERANS_VOICE },
  { 2, CARD_ID_VISCERID_ARMOR },
  { 2, CARD_ID_WHIP_VINE },
  { 3, CARD_ID_WILD_AESTHIR },
  { 2, CARD_ID_YAVIMAYA_ANCIENTS },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_uncommon_alliances[] =
{
  // from <https://web.archive.org/web/20120725053839/http://www.crystalkeep.com/magic/lists/files/list-al.txt>
  { 2, CARD_ID_BALDUVIAN_DEAD },
  { 2, CARD_ID_BOUNTY_OF_THE_HUNT },
  { 2, CARD_ID_BROWSE },
  { 2, CARD_ID_BURNOUT },
  { 2, CARD_ID_CONTAGION },
  { 6, CARD_ID_DEADLY_INSECT },	// among two variants
  { 2, CARD_ID_DEATH_SPARK },
  { 2, CARD_ID_DISEASED_VERMIN },
  { 2, CARD_ID_ELVISH_BARD },
  { 2, CARD_ID_ELVISH_SPIRIT_GUIDE },
  { 2, CARD_ID_ENERGY_ARC },
  { 6, CARD_ID_FALSE_DEMISE },	// among two variants
  { 6, CARD_ID_FEAST_OR_FAMINE },	// among two variants
  { 2, CARD_ID_FORCE_OF_WILL },
  { 5, CARD_ID_GORILLA_SHAMAN },	// among two variants
  { 2, CARD_ID_HAIL_STORM },
  { 2, CARD_ID_INHERITANCE },
  { 2, CARD_ID_JUNIPER_ORDER_ADVOCATE },
  { 2, CARD_ID_KJELDORAN_HOME_GUARD },
  { 2, CARD_ID_KROVIKAN_PLAGUE },
  { 2, CARD_ID_LIM_DULS_PALADIN },
  { 2, CARD_ID_LIM_DULS_VAULT },
  { 2, CARD_ID_MISHRAS_GROUNDBREAKER },
  { 2, CARD_ID_MISINFORMATION },
  { 2, CARD_ID_MYSTIC_COMPASS },
  { 2, CARD_ID_NATURES_BLESSING },
  { 2, CARD_ID_NATURES_CHOSEN },
  { 2, CARD_ID_PILLAGE },
  { 2, CARD_ID_PRIMITIVE_JUSTICE },
  { 2, CARD_ID_PYROKINESIS },
  { 6, CARD_ID_REPRISAL },	// among two variants
  { 2, CARD_ID_SCARAB_OF_THE_UNSEEN },
  { 2, CARD_ID_SCARS_OF_THE_VETERAN },
  { 2, CARD_ID_SCHOOL_OF_THE_UNSEEN },
  { 2, CARD_ID_SEASONED_TACTICIAN },
  { 2, CARD_ID_SHIELD_SPHERE },
  { 2, CARD_ID_SOLDIER_OF_FORTUNE },
  { 2, CARD_ID_SPINY_STARFISH },
  { 2, CARD_ID_STORM_ELEMENTAL },
  { 2, CARD_ID_STROMGALD_SPY },
  { 2, CARD_ID_SUFFOCATION },
  { 2, CARD_ID_SURGE_OF_STRENGTH },
  { 2, CARD_ID_UNLIKELY_ALLIANCE },
  { 2, CARD_ID_VISCERID_DRONE },
  { 2, CARD_ID_YAVIMAYA_ANTS },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_rare_alliances[] =
{
  // from <https://web.archive.org/web/20120725053839/http://www.crystalkeep.com/magic/lists/files/list-al.txt>
  { 2, CARD_ID_ASHNODS_CYLIX },
  { 2, CARD_ID_BALDUVIAN_HORDE },
  { 2, CARD_ID_BALDUVIAN_TRADING_POST },
  { 2, CARD_ID_CHAOS_HARLEQUIN },
  { 2, CARD_ID_DIMINISHING_RETURNS },
  { 2, CARD_ID_DYSTOPIA },
  { 2, CARD_ID_EXILE },
  { 2, CARD_ID_FATAL_LORE },
  { 2, CARD_ID_FLOODWATER_DAM },
  { 2, CARD_ID_GARGANTUAN_GORILLA },
  { 2, CARD_ID_GUSTHAS_SCEPTER },
  { 2, CARD_ID_HEART_OF_YAVIMAYA },
  { 2, CARD_ID_HELM_OF_OBEDIENCE },
  { 2, CARD_ID_IVORY_GARGOYLE },
  { 2, CARD_ID_KAYSA },
  { 2, CARD_ID_KEEPER_OF_TRESSERHORN },
  { 2, CARD_ID_KJELDORAN_OUTPOST },
  { 2, CARD_ID_KROVIKAN_HORROR },
  { 2, CARD_ID_LAKE_OF_THE_DEAD },
  { 2, CARD_ID_LIBRARY_OF_LAT_NAM },
  { 2, CARD_ID_LODESTONE_BAUBLE },
  { 2, CARD_ID_LORD_OF_TRESSERHORN },
  { 2, CARD_ID_MISFORTUNE },
  { 2, CARD_ID_NATURES_WRATH },
  { 2, CARD_ID_OMEN_OF_FIRE },
  { 2, CARD_ID_PHANTASMAL_SPHERE },
  { 2, CARD_ID_PHELDDAGRIF },
  { 2, CARD_ID_PHYREXIAN_DEVOURER },
  { 2, CARD_ID_PHYREXIAN_PORTAL },
  { 2, CARD_ID_RITUAL_OF_THE_MACHINE },
  { 2, CARD_ID_ROGUE_SKYCAPTAIN },
  { 2, CARD_ID_ROYAL_DECREE },
  { 2, CARD_ID_SHELTERED_VALLEY },
  { 2, CARD_ID_SOLDEVI_DIGGER },
  { 2, CARD_ID_SOLDEVI_EXCAVATIONS },
  { 6, CARD_ID_SOL_GRAIL },
  { 2, CARD_ID_SPLINTERING_WIND },
  { 2, CARD_ID_STORM_CAULDRON },
  { 2, CARD_ID_SUSTAINING_SPIRIT },
  { 2, CARD_ID_SWORN_DEFENDER },
  { 2, CARD_ID_THAWING_GLACIERS },
  { 2, CARD_ID_THOUGHT_LASH },
  { 2, CARD_ID_TIDAL_CONTROL },
  { 2, CARD_ID_TORNADO },
  { 6, CARD_ID_URZAS_ENGINE },
  { 2, CARD_ID_VARCHILDS_WAR_RIDERS },
  { 2, CARD_ID_WANDERING_MAGE },
  { 6, CARD_ID_WHIRLING_CATAPULT },
  { 2, CARD_ID_WINTERS_NIGHT },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_guildgate_or_shockland[] =
{
  /* Dragon's Maze boosters had a nonbasic land slot instead of the normal land.  It had the ten guildgates, the ten
   * shocklands, and Maze's End, with not-totally straightforward proportions - "You are about half as likely to open
   * a shockland in Dragon's Maze as in Return to Ravnica and Gatecrash" and "There's also a mythic rare land from
   * Dragon's Maze that will show up there sometimes!" are the clearest statements I can find, both in
   * <https://magic.wizards.com/en/articles/archive/arcana/prerelease-2013-01-28>.
   *
   * Meh.  Shocklands were rare in RTR and GTC and both had 53 rares, so that's in 5 packs out of 53.  Assume the lone
   * mythic is 1/7 as frequent as a rare like usual.  That works out to, hm, 70 out of 742 is a shockland, 10 out of
   * 742 is Maze's End, and 662 out of 742 is a guildgate.  66 copies of each guildgate, 7 of each shockland, and 10
   * of Maze's End gives us 14 more cards than fit on six sheets; reduce the guildgates to 65 each and Maze's End to 6
   * and it works out exactly, so that's probably most likely.
   *
   * Complicating things is that Manalink.csv claims shocklands aren't in Dragon's Maze at all, probably because the
   * ones in Dragon's Maze boosters had Return to Ravnica or Gatecrash rarity symbols instead, so we handle it here
   * like for early-set multiple-copies-per sheet and Strixhaven's Mystical Archive slot instead of like GOR's and
   * RNA's Guildgate slot. */
  { 65, CARD_ID_AZORIUS_GUILDGATE },
  { 65, CARD_ID_BOROS_GUILDGATE },
  { 65, CARD_ID_DIMIR_GUILDGATE },
  { 65, CARD_ID_GOLGARI_GUILDGATE },
  { 65, CARD_ID_GRUUL_GUILDGATE },
  { 65, CARD_ID_IZZET_GUILDGATE },
  { 65, CARD_ID_ORZHOV_GUILDGATE },
  { 65, CARD_ID_RAKDOS_GUILDGATE },
  { 65, CARD_ID_SELESNYA_GUILDGATE },
  { 65, CARD_ID_SIMIC_GUILDGATE },
  { 7, CARD_ID_BLOOD_CRYPT },
  { 7, CARD_ID_BREEDING_POOL },
  { 7, CARD_ID_GODLESS_SHRINE },
  { 7, CARD_ID_HALLOWED_FOUNTAIN },
  { 7, CARD_ID_OVERGROWN_TOMB },
  { 7, CARD_ID_SACRED_FOUNDRY },
  { 7, CARD_ID_STEAM_VENTS },
  { 7, CARD_ID_STOMPING_GROUND },
  { 7, CARD_ID_TEMPLE_GARDEN },
  { 7, CARD_ID_WATERY_GRAVE },
  { 6, CARD_ID_MAZES_END },
  // End
  { 0, CARD_ID_AIR_ELEMENTAL },
};

static const count_and_card_t copies_mystical_archive[] =
{
  /* Rarity distribution is given as uncommon 67%, rare 26.4%, mythic rare 6.6%.  That's 81 uncommons, 32 rares, and 8
   * mythics per 121-card sheet.  That doesn't divide at all well into 18 uncommon, 30 rare, and 15 mythic, no matter
   * how many sheets there were, so there were probably some cards more common than the others.  No idea which.
   * Anyway, if each of 15 mythics appeared three times, each of 30 rares appeared six times, and each of 18 uncommons
   * appeared 25 times; that gives us 675 total cards with 450 uncommons, 180 rares, and 45 mythics, resulting in
   * 0.6667% uncommon, 26.67% rare, 6.667% mythic.  That's more than close enough for me. */

  // from https://scryfall.com/sets/sta?order=rarity

  // Mythic
  { 3, CARD_ID_APPROACH_OF_THE_SECOND_SUN },
  { 3, CARD_ID_BLUE_SUNS_ZENITH },
  { 3, CARD_ID_CHANNEL },
  { 3, CARD_ID_CHAOS_WARP },
  { 3, CARD_ID_CRUX_OF_FATE },
  { 3, CARD_ID_DAY_OF_JUDGMENT },
  { 3, CARD_ID_DEMONIC_TUTOR },
  { 3, CARD_ID_INCREASING_VENGEANCE },
  { 3, CARD_ID_MINDS_DESIRE },
  { 3, CARD_ID_MIZZIXS_MASTERY },
  { 3, CARD_ID_NATURAL_ORDER },
  { 3, CARD_ID_PRIMAL_COMMAND },
  { 3, CARD_ID_TAINTED_PACT },
  { 3, CARD_ID_TEFERIS_PROTECTION },
  { 3, CARD_ID_TIME_WARP },
  // Rare
  { 6, CARD_ID_ABUNDANT_HARVEST },
  { 6, CARD_ID_BRAINSTORM },
  { 6, CARD_ID_COMPULSIVE_RESEARCH },
  { 6, CARD_ID_COUNTERSPELL },
  { 6, CARD_ID_DARK_RITUAL },
  { 6, CARD_ID_DESPARK },
  { 6, CARD_ID_DOOM_BLADE },
  { 6, CARD_ID_ELECTROLYZE },
  { 6, CARD_ID_EPHEMERATE },
  { 6, CARD_ID_FAITHLESS_LOOTING },
  { 6, CARD_ID_GIFT_OF_ESTATES },
  { 6, CARD_ID_GODS_WILLING },
  { 6, CARD_ID_GRAPESHOT },
  { 6, CARD_ID_GROWTH_SPIRAL },
  { 6, CARD_ID_HARMONIZE },
  { 6, CARD_ID_INQUISITION_OF_KOZILEK },
  { 6, CARD_ID_KROSAN_GRIP },
  { 6, CARD_ID_LIGHTNING_BOLT },
  { 6, CARD_ID_LIGHTNING_HELIX },
  { 6, CARD_ID_MANA_TITHE },
  { 6, CARD_ID_MEMORY_LAPSE },
  { 6, CARD_ID_PUTREFY },
  { 6, CARD_ID_REGROWTH },
  { 6, CARD_ID_SIGN_IN_BLOOD },
  { 6, CARD_ID_STONE_RAIN },
  { 6, CARD_ID_SWORDS_TO_PLOWSHARES },
  { 6, CARD_ID_TENDRILS_OF_AGONY },
  { 6, CARD_ID_TEZZERETS_GAMBIT },
  { 6, CARD_ID_URZAS_RAGE },
  { 6, CARD_ID_WEATHER_THE_STORM },
  // Uncommon
  { 25, CARD_ID_ADVENTUROUS_IMPULSE },
  { 25, CARD_ID_AGONIZING_REMORSE },
  { 25, CARD_ID_CLAIM_THE_FIRSTBORN },
  { 25, CARD_ID_CULTIVATE },
  { 25, CARD_ID_DEFIANT_STRIKE },
  { 25, CARD_ID_DIVINE_GAMBIT },
  { 25, CARD_ID_DURESS },
  { 25, CARD_ID_ELIMINATE },
  { 25, CARD_ID_INFURIATE },
  { 25, CARD_ID_NEGATE },
  { 25, CARD_ID_OPT },
  { 25, CARD_ID_REVITALIZE },
  { 25, CARD_ID_SHOCK },
  { 25, CARD_ID_SNAKESKIN_VEIL },
  { 25, CARD_ID_STRATEGIC_PLANNING },
  { 25, CARD_ID_THRILL_OF_POSSIBILITY },
  { 25, CARD_ID_VILLAGE_RITES },
  { 25, CARD_ID_WHIRLWIND_DENIAL },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};

static const card_id_t precon_jumpstart[121][20] =
{
  // from <https://magic.wizards.com/en/articles/archive/feature/jumpstart-decklists-2020-06-18>
  {	// Above the Clouds 1
	CARD_ID_WALL_OF_RUNES,	CARD_ID_KEEN_GLIDEMASTER,	CARD_ID_MISTRAL_SINGER,	CARD_ID_WARDEN_OF_EVOS_ISLE,
	CARD_ID_TIDE_SKIMMER,	CARD_ID_INNIAZ_THE_GALE_FORCE,	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_ROOKIE_MISTAKE,
	CARD_ID_LOFTY_DENIAL,	CARD_ID_UNSUBSTANTIATE,	CARD_ID_RAIN_OF_REVELATION,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Above the Clouds 2
	CARD_ID_WALL_OF_RUNES,	CARD_ID_KEEN_GLIDEMASTER,	CARD_ID_MISTRAL_SINGER,	CARD_ID_TIDE_SKIMMER,
	CARD_ID_INNIAZ_THE_GALE_FORCE,	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_SERENDIB_EFREET,	CARD_ID_LOFTY_DENIAL,
	CARD_ID_UNSUBSTANTIATE,	CARD_ID_FROST_BREATH,	CARD_ID_RAIN_OF_REVELATION,	CARD_ID_TALRANDS_INVOCATION,
	CARD_ID_CAPTURE_SPHERE,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Above the Clouds 3
	CARD_ID_WALL_OF_RUNES,	CARD_ID_KEEN_GLIDEMASTER,	CARD_ID_WARDEN_OF_EVOS_ISLE,	CARD_ID_TIDE_SKIMMER,
	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_WINDREADER_SPHINX,	CARD_ID_LOFTY_DENIAL,	CARD_ID_UNSUBSTANTIATE,
	CARD_ID_FROST_BREATH,	CARD_ID_RAIN_OF_REVELATION,	CARD_ID_CAPTURE_SPHERE,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Above the Clouds 4
	CARD_ID_WALL_OF_RUNES,	CARD_ID_KEEN_GLIDEMASTER,	CARD_ID_KIRA_GREAT_GLASS_SPINNER,	CARD_ID_MISTRAL_SINGER,
	CARD_ID_TIDE_SKIMMER,	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_WINDSTORM_DRAKE,	CARD_ID_ROOKIE_MISTAKE,
	CARD_ID_LOFTY_DENIAL,	CARD_ID_UNSUBSTANTIATE,	CARD_ID_RAIN_OF_REVELATION,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Angels 1
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_ANGELIC_PAGE,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_EMANCIPATION_ANGEL,
	CARD_ID_BANESLAYER_ANGEL,	CARD_ID_SERRA_ANGEL,	CARD_ID_VOICE_OF_THE_PROVINCES,	CARD_ID_ANGELIC_ASCENSION,
	CARD_ID_FEAT_OF_RESISTANCE,	CARD_ID_ANGELIC_EDICT,	CARD_ID_SCROLL_OF_AVACYN,	CARD_ID_GUARDIAN_IDOL,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Angels 2
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_ANGELIC_PAGE,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_EMANCIPATION_ANGEL,
	CARD_ID_LINVALA_KEEPER_OF_SILENCE,	CARD_ID_SERRA_ANGEL,	CARD_ID_ANGELIC_ARBITER,	CARD_ID_TAKE_HEART,
	CARD_ID_ANGELIC_ASCENSION,	CARD_ID_ANGELIC_EDICT,	CARD_ID_SCROLL_OF_AVACYN,	CARD_ID_GUARDIAN_IDOL,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Archaeology 1
	CARD_ID_ERRATIC_VISIONARY,	CARD_ID_ARCHAEOMENDER,	CARD_ID_ARCHAEOMENDER,	CARD_ID_SCHOLAR_OF_THE_LOST_TROVE,
	CARD_ID_THIRST_FOR_KNOWLEDGE,	CARD_ID_AETHER_SPELLBOMB,	CARD_ID_CHROMATIC_SPHERE,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,
	CARD_ID_ANCESTRAL_STATUE,	CARD_ID_HEDRON_ARCHIVE,	CARD_ID_JUGGERNAUT,	CARD_ID_METEOR_GOLEM,
	CARD_ID_BURIED_RUIN,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Archaeology 2
	CARD_ID_ERRATIC_VISIONARY,	CARD_ID_ARCHAEOMENDER,	CARD_ID_ARCHAEOMENDER,	CARD_ID_SCHOLAR_OF_THE_LOST_TROVE,
	CARD_ID_THIRST_FOR_KNOWLEDGE,	CARD_ID_AETHER_SPELLBOMB,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_TERRARION,
	CARD_ID_ANCESTRAL_STATUE,	CARD_ID_JUGGERNAUT,	CARD_ID_DREAMSTONE_HEDRON,	CARD_ID_METEOR_GOLEM,
	CARD_ID_BURIED_RUIN,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Archaeology 3
	CARD_ID_ARCHAEOMENDER,	CARD_ID_ARCHAEOMENDER,	CARD_ID_VEDALKEN_ARCHMAGE,	CARD_ID_THIRST_FOR_KNOWLEDGE,
	CARD_ID_AETHER_SPELLBOMB,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_PRISMITE,	CARD_ID_ANCESTRAL_STATUE,
	CARD_ID_HEDRON_ARCHIVE,	CARD_ID_JUGGERNAUT,	CARD_ID_SHARDING_SPHINX,	CARD_ID_METEOR_GOLEM,
	CARD_ID_BURIED_RUIN,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Archaeology 4
	CARD_ID_ARCHAEOMENDER,	CARD_ID_ARCHAEOMENDER,	CARD_ID_THIRST_FOR_KNOWLEDGE,	CARD_ID_AETHER_SPELLBOMB,
	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_SHORT_SWORD,	CARD_ID_JOUSTING_DUMMY,	CARD_ID_SCARECRONE,
	CARD_ID_SCUTTLEMUTT,	CARD_ID_JUGGERNAUT,	CARD_ID_SIGNPOST_SCARECROW,	CARD_ID_METEOR_GOLEM,
	CARD_ID_BURIED_RUIN,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Basri
	CARD_ID_BASRI_KET,	CARD_ID_STAUNCH_SHIELDMATE,	CARD_ID_CONCORDIA_PEGASUS,	CARD_ID_TEMPERED_VETERAN,
	CARD_ID_SIEGE_STRIKER,	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_BASRIS_LIEUTENANT,	CARD_ID_KNIGHT_OF_THE_TUSK,
	CARD_ID_BASRIS_SOLIDARITY,	CARD_ID_FEAT_OF_RESISTANCE,	CARD_ID_LEGIONS_JUDGMENT,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Cats 1
	CARD_ID_FERAL_PROWLER,	CARD_ID_INITIATES_COMPANION,	CARD_ID_FELINE_SOVEREIGN,	CARD_ID_POUNCING_CHEETAH,
	CARD_ID_PRIDEMALKIN,	CARD_ID_CANOPY_STALKER,	CARD_ID_SABERTOOTH_MAULER,	CARD_ID_KEEPER_OF_FABLES,
	CARD_ID_NATURES_WAY,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_ENLARGE,	CARD_ID_FERAL_INVOCATION,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Cats 2
	CARD_ID_FERAL_PROWLER,	CARD_ID_INITIATES_COMPANION,	CARD_ID_FELINE_SOVEREIGN,	CARD_ID_PENUMBRA_BOBCAT,
	CARD_ID_PRIDEMALKIN,	CARD_ID_CANOPY_STALKER,	CARD_ID_KEEPER_OF_FABLES,	CARD_ID_NATURES_WAY,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_ENLARGE,	CARD_ID_FERAL_INVOCATION,	CARD_ID_LURKING_PREDATORS,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Chandra
	CARD_ID_CHANDRA_HEART_OF_FIRE,	CARD_ID_FANATICAL_FIREBRAND,	CARD_ID_CHANDRAS_MAGMUTT,	CARD_ID_CHANDRAS_MAGMUTT,
	CARD_ID_CHANDRAS_PYRELING,	CARD_ID_YOUNG_PYROMANCER,	CARD_ID_PYROCLASTIC_ELEMENTAL,	CARD_ID_CHANDRAS_INCINERATOR,
	CARD_ID_PILLAR_OF_FLAME,	CARD_ID_THRILL_OF_POSSIBILITY,	CARD_ID_FLAMES_OF_THE_FIREBRAND,	CARD_ID_HUNGRY_FLAMES,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Devilish 1
	CARD_ID_FORGE_DEVIL,	CARD_ID_CHAINED_BRUTE,	CARD_ID_HOBBLEFIEND,	CARD_ID_TORCH_FIEND,
	CARD_ID_SPITEFUL_PRANKSTER,	CARD_ID_ZURZOTH_CHAOS_RIDER,	CARD_ID_HAVOC_JESTER,	CARD_ID_PITCHBURN_DEVILS,
	CARD_ID_COLLATERAL_DAMAGE,	CARD_ID_HEARTFIRE,	CARD_ID_DANCE_WITH_DEVILS,	CARD_ID_TRAITOROUS_GREED,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Devilish 2
	CARD_ID_CHAINED_BRUTE,	CARD_ID_HOBBLEFIEND,	CARD_ID_TIBALTS_RAGER,	CARD_ID_TORCH_FIEND,
	CARD_ID_TORCH_FIEND,	CARD_ID_SPITEFUL_PRANKSTER,	CARD_ID_ZURZOTH_CHAOS_RIDER,	CARD_ID_HAVOC_JESTER,
	CARD_ID_PITCHBURN_DEVILS,	CARD_ID_COLLATERAL_DAMAGE,	CARD_ID_HEARTFIRE,	CARD_ID_TRAITOROUS_GREED,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Devilish 3
	CARD_ID_CHAINED_BRUTE,	CARD_ID_HOBBLEFIEND,	CARD_ID_TORCH_FIEND,	CARD_ID_SPITEFUL_PRANKSTER,
	CARD_ID_BRASH_TAUNTER,	CARD_ID_HAVOC_JESTER,	CARD_ID_PITCHBURN_DEVILS,	CARD_ID_COLLATERAL_DAMAGE,
	CARD_ID_ACT_OF_TREASON,	CARD_ID_DANCE_WITH_DEVILS,	CARD_ID_TRAITOROUS_GREED,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Devilish 4
	CARD_ID_CHAINED_BRUTE,	CARD_ID_HOBBLEFIEND,	CARD_ID_SIN_PRODDER,	CARD_ID_SPITEFUL_PRANKSTER,
	CARD_ID_HELLRIDER,	CARD_ID_HAVOC_JESTER,	CARD_ID_PITCHBURN_DEVILS,	CARD_ID_COLLATERAL_DAMAGE,
	CARD_ID_ACT_OF_TREASON,	CARD_ID_TRAITOROUS_GREED,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_BARRAGE_OF_EXPENDABLES,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Dinosaurs 1
	CARD_ID_DROVER_OF_THE_MIGHTY,	CARD_ID_DROWSING_TYRANNODON,	CARD_ID_ORAZCA_FRILLBACK,	CARD_ID_THRASHING_BRONTODON,
	CARD_ID_ORNERY_DILOPHOSAUR,	CARD_ID_COLOSSAL_DREADMAW,	CARD_ID_GHALTA_PRIMAL_HUNGER,	CARD_ID_COMMUNE_WITH_DINOSAURS,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_CULTIVATE,	CARD_ID_SAVAGE_STOMP,	CARD_ID_SETESSAN_TRAINING,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Dinosaurs 2
	CARD_ID_DROVER_OF_THE_MIGHTY,	CARD_ID_DROWSING_TYRANNODON,	CARD_ID_ORAZCA_FRILLBACK,	CARD_ID_SELVALA_HEART_OF_THE_WILDS,
	CARD_ID_ORNERY_DILOPHOSAUR,	CARD_ID_COLOSSAL_DREADMAW,	CARD_ID_THUNDERING_SPINEBACK,	CARD_ID_COMMUNE_WITH_DINOSAURS,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_SAVAGE_STOMP,	CARD_ID_GARRUKS_UPRISING,	CARD_ID_NEW_HORIZONS,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Dinosaurs 3
	CARD_ID_DROVER_OF_THE_MIGHTY,	CARD_ID_DROWSING_TYRANNODON,	CARD_ID_ORAZCA_FRILLBACK,	CARD_ID_ORNERY_DILOPHOSAUR,
	CARD_ID_COLOSSAL_DREADMAW,	CARD_ID_THUNDERING_SPINEBACK,	CARD_ID_GHALTA_PRIMAL_HUNGER,	CARD_ID_COMMUNE_WITH_DINOSAURS,
	CARD_ID_TITANIC_GROWTH,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_CULTIVATE,	CARD_ID_SAVAGE_STOMP,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Dinosaurs 4
	CARD_ID_DROVER_OF_THE_MIGHTY,	CARD_ID_DROWSING_TYRANNODON,	CARD_ID_ORAZCA_FRILLBACK,	CARD_ID_THRASHING_BRONTODON,
	CARD_ID_ORNERY_DILOPHOSAUR,	CARD_ID_COLOSSAL_DREADMAW,	CARD_ID_RAMPAGING_BRONTODON,	CARD_ID_COMMUNE_WITH_DINOSAURS,
	CARD_ID_PRIMAL_MIGHT,	CARD_ID_SAVAGE_STOMP,	CARD_ID_GARRUKS_UPRISING,	CARD_ID_NEW_HORIZONS,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Discarding 1
	CARD_ID_BURGLAR_RAT,	CARD_ID_TINYBONES_TRINKET_THIEF,	CARD_ID_WIGHT_OF_PRECINCT_SIX,	CARD_ID_WIGHT_OF_PRECINCT_SIX,
	CARD_ID_PHYREXIAN_RAGER,	CARD_ID_SLATE_STREET_RUFFIAN,	CARD_ID_ENTOMBER_EXARCH,	CARD_ID_FELL_SPECTER,
	CARD_ID_RAVENOUS_CHUPACABRA,	CARD_ID_MIND_ROT,	CARD_ID_ASSASSINS_STRIKE,	CARD_ID_DEATHS_APPROACH,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Discarding 2
	CARD_ID_BURGLAR_RAT,	CARD_ID_WIGHT_OF_PRECINCT_SIX,	CARD_ID_WIGHT_OF_PRECINCT_SIX,	CARD_ID_NYXATHID,
	CARD_ID_PHYREXIAN_RAGER,	CARD_ID_SLATE_STREET_RUFFIAN,	CARD_ID_ENTOMBER_EXARCH,	CARD_ID_FELL_SPECTER,
	CARD_ID_LILIANAS_REAVER,	CARD_ID_RAVENOUS_CHUPACABRA,	CARD_ID_ASSASSINS_STRIKE,	CARD_ID_DEATHS_APPROACH,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Doctor 1
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_SPEAKER_OF_THE_HEAVENS,	CARD_ID_MESA_UNICORN,	CARD_ID_BRIGHTMARE,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_BULWARK_GIANT,	CARD_ID_TAKE_HEART,	CARD_ID_REVITALIZE,
	CARD_ID_SWIFT_RESPONSE,	CARD_ID_GRIFFIN_AERIE,	CARD_ID_LIGHT_OF_PROMISE,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Doctor 2
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_SPEAKER_OF_THE_HEAVENS,	CARD_ID_STONE_HAVEN_PILGRIM,	CARD_ID_BRIGHTMARE,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_ANGEL_OF_MERCY,	CARD_ID_MOMENT_OF_HEROISM,	CARD_ID_REVITALIZE,
	CARD_ID_SWIFT_RESPONSE,	CARD_ID_SECURE_THE_SCENE,	CARD_ID_GRIFFIN_AERIE,	CARD_ID_LIGHT_OF_PROMISE,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Doctor 3
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_MESA_UNICORN,	CARD_ID_BRIGHTMARE,	CARD_ID_BASRIS_ACOLYTE,
	CARD_ID_RHOX_FAITHMENDER,	CARD_ID_ANGEL_OF_MERCY,	CARD_ID_MOMENT_OF_HEROISM,	CARD_ID_REVITALIZE,
	CARD_ID_SWIFT_RESPONSE,	CARD_ID_GRIFFIN_AERIE,	CARD_ID_LIGHT_OF_PROMISE,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Doctor 4
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_ALABASTER_MAGE,	CARD_ID_STONE_HAVEN_PILGRIM,	CARD_ID_BRIGHTMARE,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_ANGEL_OF_MERCY,	CARD_ID_BULWARK_GIANT,	CARD_ID_REVITALIZE,
	CARD_ID_SWIFT_RESPONSE,	CARD_ID_GRIFFIN_AERIE,	CARD_ID_PATH_OF_BRAVERY,	CARD_ID_CRADLE_OF_VITALITY,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Dogs 1
	CARD_ID_SELFLESS_SAVIOR,	CARD_ID_ALPINE_WATCHDOG,	CARD_ID_PACK_LEADER,	CARD_ID_AFFA_GUARD_HOUND,
	CARD_ID_CATHARS_COMPANION,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_RAMBUNCTIOUS_MUTT,	CARD_ID_SUPPLY_RUNNERS,
	CARD_ID_FEAT_OF_RESISTANCE,	CARD_ID_RELEASE_THE_DOGS,	CARD_ID_SECURE_THE_SCENE,	CARD_ID_PACIFISM,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Dogs 2
	CARD_ID_ISAMARU_HOUND_OF_KONDA,	CARD_ID_ALPINE_WATCHDOG,	CARD_ID_PACK_LEADER,	CARD_ID_AFFA_GUARD_HOUND,
	CARD_ID_CATHARS_COMPANION,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_RAMBUNCTIOUS_MUTT,	CARD_ID_SUPPLY_RUNNERS,
	CARD_ID_DAUNTLESS_ONSLAUGHT,	CARD_ID_RELEASE_THE_DOGS,	CARD_ID_SECURE_THE_SCENE,	CARD_ID_PACIFISM,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Dragons 1
	CARD_ID_DRAGON_HATCHLING,	CARD_ID_DRAGONSPEAKER_SHAMAN,	CARD_ID_LIGHTNING_SHRIEKER,	CARD_ID_RAPACIOUS_DRAGON,
	CARD_ID_TERROR_OF_THE_PEAKS,	CARD_ID_HELLKITE_PUNISHER,	CARD_ID_DRACONIC_ROAR,	CARD_ID_DRAGON_FODDER,
	CARD_ID_THRILL_OF_POSSIBILITY,	CARD_ID_BATHE_IN_DRAGONFIRE,	CARD_ID_DRAGONLOFT_IDOL,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Dragons 2
	CARD_ID_DRAGON_HATCHLING,	CARD_ID_DRAGONLORDS_SERVANT,	CARD_ID_GADRAK_THE_CROWN_SCOURGE,	CARD_ID_FURNACE_WHELP,
	CARD_ID_LIGHTNING_SHRIEKER,	CARD_ID_RAPACIOUS_DRAGON,	CARD_ID_LATHLISS_DRAGON_QUEEN,	CARD_ID_HELLKITE_PUNISHER,
	CARD_ID_DRACONIC_ROAR,	CARD_ID_DRAGON_FODDER,	CARD_ID_SARKHANS_RAGE,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Elves 1
	CARD_ID_SKYWAY_SNIPER,	CARD_ID_DWYNENS_ELITE,	CARD_ID_SILHANA_WAYFINDER,	CARD_ID_ELVISH_ARCHDRUID,
	CARD_ID_GHIRAPUR_GUIDE,	CARD_ID_LLANOWAR_VISIONARY,	CARD_ID_WILDHEART_INVOKER,	CARD_ID_CRATERHOOF_BEHEMOTH,
	CARD_ID_TITANIC_GROWTH,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_HUNTERS_EDGE,	CARD_ID_PRESENCE_OF_GOND,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Elves 2
	CARD_ID_ALLOSAURUS_SHEPHERD,	CARD_ID_SKYWAY_SNIPER,	CARD_ID_DWYNENS_ELITE,	CARD_ID_LEAF_GILDER,
	CARD_ID_SILHANA_WAYFINDER,	CARD_ID_WRENS_RUN_VANQUISHER,	CARD_ID_LLANOWAR_VISIONARY,	CARD_ID_WILDHEART_INVOKER,
	CARD_ID_TITANIC_GROWTH,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_HUNTERS_EDGE,	CARD_ID_PRESENCE_OF_GOND,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Enchanted 1
	CARD_ID_ANOINTED_CHORISTER,	CARD_ID_KOR_SPIRITDANCER,	CARD_ID_STONE_HAVEN_PILGRIM,	CARD_ID_BLESSED_SPIRITS,
	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_KNIGHT_OF_THE_TUSK,	CARD_ID_FORCED_WORSHIP,	CARD_ID_INDOMITABLE_WILL,
	CARD_ID_DUB,	CARD_ID_FACE_OF_DIVINITY,	CARD_ID_FAITHS_FETTERS,	CARD_ID_KNIGHTLY_VALOR,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Enchanted 2
	CARD_ID_STAUNCH_SHIELDMATE,	CARD_ID_STONE_HAVEN_PILGRIM,	CARD_ID_BLESSED_SPIRITS,	CARD_ID_AJANIS_CHOSEN,
	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_BULWARK_GIANT,	CARD_ID_FORCED_WORSHIP,	CARD_ID_INDOMITABLE_WILL,
	CARD_ID_FACE_OF_DIVINITY,	CARD_ID_FAITHS_FETTERS,	CARD_ID_KNIGHTLY_VALOR,	CARD_ID_CELESTIAL_MANTLE,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Feathered Friends 1
	CARD_ID_HEALERS_HAWK,	CARD_ID_CONCORDIA_PEGASUS,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_WARDED_BATTLEMENTS,
	CARD_ID_FALCONER_ADEPT,	CARD_ID_GALE_SWOOPER,	CARD_ID_AVEN_GAGGLEMASTER,	CARD_ID_STEEL_PLUME_MARSHAL,
	CARD_ID_MOMENT_OF_HEROISM,	CARD_ID_AERIAL_ASSAULT,	CARD_ID_DAUNTLESS_ONSLAUGHT,	CARD_ID_SKY_TETHER,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Feathered Friends 2
	CARD_ID_HEALERS_HAWK,	CARD_ID_CONCORDIA_PEGASUS,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_WARDED_BATTLEMENTS,
	CARD_ID_FALCONER_ADEPT,	CARD_ID_GALE_SWOOPER,	CARD_ID_AVEN_GAGGLEMASTER,	CARD_ID_STEEL_PLUME_MARSHAL,
	CARD_ID_ANGELIC_ASCENSION,	CARD_ID_SWIFT_RESPONSE,	CARD_ID_TANDEM_TACTICS,	CARD_ID_SKY_TETHER,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Feathered Friends 3
	CARD_ID_HEALERS_HAWK,	CARD_ID_CONCORDIA_PEGASUS,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_WARDED_BATTLEMENTS,
	CARD_ID_FALCONER_ADEPT,	CARD_ID_GALE_SWOOPER,	CARD_ID_AVEN_GAGGLEMASTER,	CARD_ID_ANGEL_OF_THE_DIRE_HOUR,
	CARD_ID_TAKE_HEART,	CARD_ID_SWIFT_RESPONSE,	CARD_ID_DAUNTLESS_ONSLAUGHT,	CARD_ID_SKY_TETHER,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Feathered Friends 4
	CARD_ID_HEALERS_HAWK,	CARD_ID_CONCORDIA_PEGASUS,	CARD_ID_CELESTIAL_ENFORCER,	CARD_ID_WARDED_BATTLEMENTS,
	CARD_ID_FALCONER_ADEPT,	CARD_ID_GALE_SWOOPER,	CARD_ID_ARCHON_OF_JUSTICE,	CARD_ID_ARCHON_OF_REDEMPTION,
	CARD_ID_AEGIS_OF_THE_HEAVENS,	CARD_ID_AERIAL_ASSAULT,	CARD_ID_DAUNTLESS_ONSLAUGHT,	CARD_ID_SKY_TETHER,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Garruk
	CARD_ID_GARRUK_UNLEASHED,	CARD_ID_BRUSHSTRIDER,	CARD_ID_DROWSING_TYRANNODON,	CARD_ID_GARRUKS_HARBINGER,
	CARD_ID_ORAZCA_FRILLBACK,	CARD_ID_RUMBLING_BALOTH,	CARD_ID_GARRUKS_GOREHORN,	CARD_ID_AFFECTIONATE_INDRIK,
	CARD_ID_RANGERS_GUILE,	CARD_ID_HUNTERS_INSIGHT,	CARD_ID_HUNTERS_EDGE,	CARD_ID_GARRUKS_UPRISING,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Goblins 1
	CARD_ID_GOBLIN_ARSONIST,	CARD_ID_GOBLIN_INSTIGATOR,	CARD_ID_GOBLIN_SHORTCUTTER,	CARD_ID_ORNERY_GOBLIN,
	CARD_ID_BOGGART_BRUTE,	CARD_ID_BEETLEBACK_CHIEF,	CARD_ID_VOLLEY_VETERAN,	CARD_ID_GOBLIN_COMMANDO,
	CARD_ID_MUXUS_GOBLIN_GRANDEE,	CARD_ID_OUTNUMBER,	CARD_ID_SHOCK,	CARD_ID_MAKESHIFT_MUNITIONS,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Goblins 2
	CARD_ID_GOBLIN_ARSONIST,	CARD_ID_GOBLIN_INSTIGATOR,	CARD_ID_GOBLIN_SHORTCUTTER,	CARD_ID_ORNERY_GOBLIN,
	CARD_ID_BOGGART_BRUTE,	CARD_ID_BATTLE_RATTLE_SHAMAN,	CARD_ID_BEETLEBACK_CHIEF,	CARD_ID_GOBLIN_COMMANDO,
	CARD_ID_MUXUS_GOBLIN_GRANDEE,	CARD_ID_OUTNUMBER,	CARD_ID_BURN_BRIGHT,	CARD_ID_MAKESHIFT_MUNITIONS,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Goblins 3
	CARD_ID_GOBLIN_ARSONIST,	CARD_ID_GOBLIN_INSTIGATOR,	CARD_ID_GOBLIN_SHORTCUTTER,	CARD_ID_ORNERY_GOBLIN,
	CARD_ID_BOGGART_BRUTE,	CARD_ID_GOBLIN_CHIEFTAIN,	CARD_ID_BEETLEBACK_CHIEF,	CARD_ID_GOBLIN_GOON,
	CARD_ID_VOLLEY_VETERAN,	CARD_ID_GOBLIN_COMMANDO,	CARD_ID_SHOCK,	CARD_ID_MAKESHIFT_MUNITIONS,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Goblins 4
	CARD_ID_GOBLIN_ARSONIST,	CARD_ID_GOBLIN_INSTIGATOR,	CARD_ID_GOBLIN_SHORTCUTTER,	CARD_ID_ORNERY_GOBLIN,
	CARD_ID_BOGGART_BRUTE,	CARD_ID_KRENKO_MOB_BOSS,	CARD_ID_GOBLIN_COMMANDO,	CARD_ID_OUTNUMBER,
	CARD_ID_GOBLIN_LORE,	CARD_ID_BURN_BRIGHT,	CARD_ID_GOBLIN_RALLY,	CARD_ID_MAKESHIFT_MUNITIONS,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Heavily Armored 1
	CARD_ID_LIGHTWALKER,	CARD_ID_TEMPERED_VETERAN,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_SIEGE_STRIKER,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_PATRON_OF_THE_VALIANT,	CARD_ID_BULWARK_GIANT,
	CARD_ID_BASRIS_SOLIDARITY,	CARD_ID_FEAT_OF_RESISTANCE,	CARD_ID_SECURE_THE_SCENE,	CARD_ID_CATHARS_CRUSADE,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Heavily Armored 2
	CARD_ID_LIGHTWALKER,	CARD_ID_TEMPERED_VETERAN,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_SIEGE_STRIKER,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_PATRON_OF_THE_VALIANT,	CARD_ID_BULWARK_GIANT,
	CARD_ID_GIRD_FOR_BATTLE,	CARD_ID_BATTLEFIELD_PROMOTION,	CARD_ID_SECURE_THE_SCENE,	CARD_ID_CATHARS_CRUSADE,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Heavily Armored 3
	CARD_ID_MIKAEUS_THE_LUNARCH,	CARD_ID_LIGHTWALKER,	CARD_ID_TEMPERED_VETERAN,	CARD_ID_MAKESHIFT_BATTALION,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_PATRON_OF_THE_VALIANT,	CARD_ID_SUPPLY_RUNNERS,
	CARD_ID_BULWARK_GIANT,	CARD_ID_BASRIS_SOLIDARITY,	CARD_ID_BATTLEFIELD_PROMOTION,	CARD_ID_DIVINE_ARROW,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Heavily Armored 4
	CARD_ID_LIGHTWALKER,	CARD_ID_TEMPERED_VETERAN,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_SIEGE_STRIKER,
	CARD_ID_BASRIS_ACOLYTE,	CARD_ID_HIGH_SENTINELS_OF_ARASHIN,	CARD_ID_TRUSTY_RETRIEVER,	CARD_ID_SUPPLY_RUNNERS,
	CARD_ID_BULWARK_GIANT,	CARD_ID_LONG_ROAD_HOME,	CARD_ID_SWIFT_RESPONSE,	CARD_ID_DUELISTS_HERITAGE,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Lands 1
	CARD_ID_FERAL_HYDRA,	CARD_ID_FAADIYAH_SEER,	CARD_ID_SYLVAN_RANGER,	CARD_ID_AWAKENER_DRUID,
	CARD_ID_FERTILID,	CARD_ID_WILDHEART_INVOKER,	CARD_ID_ULVENWALD_HYDRA,	CARD_ID_ELEMENTAL_UPRISING,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_CULTIVATE,	CARD_ID_VASTWOOD_ZENDIKON,	CARD_ID_ZENDIKARS_ROIL,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Lands 2
	CARD_ID_FERAL_HYDRA,	CARD_ID_FAADIYAH_SEER,	CARD_ID_SYLVAN_RANGER,	CARD_ID_AWAKENER_DRUID,
	CARD_ID_FERTILID,	CARD_ID_ORACLE_OF_MUL_DAYA,	CARD_ID_WILDHEART_INVOKER,	CARD_ID_SPOREMOUND,
	CARD_ID_WOODBORN_BEHEMOTH,	CARD_ID_ELEMENTAL_UPRISING,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_CULTIVATE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Legion 1
	CARD_ID_SELFLESS_SAVIOR,	CARD_ID_DAYBREAK_CHARGER,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_FALCONER_ADEPT,
	CARD_ID_VALOROUS_STEED,	CARD_ID_KNIGHT_OF_THE_TUSK,	CARD_ID_PATH_TO_EXILE,	CARD_ID_BASRIS_SOLIDARITY,
	CARD_ID_RAISE_THE_ALARM,	CARD_ID_LEGIONS_JUDGMENT,	CARD_ID_INSPIRED_CHARGE,	CARD_ID_BLESSED_SANCTUARY,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Legion 2
	CARD_ID_STAUNCH_SHIELDMATE,	CARD_ID_DAYBREAK_CHARGER,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_SIEGE_STRIKER,
	CARD_ID_INSPIRING_CAPTAIN,	CARD_ID_VALOROUS_STEED,	CARD_ID_BASRIS_SOLIDARITY,	CARD_ID_RAISE_THE_ALARM,
	CARD_ID_LEGIONS_JUDGMENT,	CARD_ID_RELEASE_THE_DOGS,	CARD_ID_GLORIOUS_ANTHEM,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Legion 3
	CARD_ID_STAUNCH_SHIELDMATE,	CARD_ID_DAYBREAK_CHARGER,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_SIEGE_STRIKER,
	CARD_ID_VALOROUS_STEED,	CARD_ID_BASRIS_SOLIDARITY,	CARD_ID_RAISE_THE_ALARM,	CARD_ID_FORTIFY,
	CARD_ID_LEGIONS_JUDGMENT,	CARD_ID_RELEASE_THE_DOGS,	CARD_ID_GLORIOUS_ANTHEM,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Legion 4
	CARD_ID_SELFLESS_SAVIOR,	CARD_ID_DAYBREAK_CHARGER,	CARD_ID_MAKESHIFT_BATTALION,	CARD_ID_MENTOR_OF_THE_MEEK,
	CARD_ID_SIEGE_STRIKER,	CARD_ID_VALOROUS_STEED,	CARD_ID_LENA_SELFLESS_CHAMPION,	CARD_ID_BASRIS_SOLIDARITY,
	CARD_ID_RAISE_THE_ALARM,	CARD_ID_FORTIFY,	CARD_ID_LEGIONS_JUDGMENT,	CARD_ID_FAITHS_FETTERS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Lightning 1
	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_LIGHTNING_PHOENIX,	CARD_ID_WEAVER_OF_LIGHTNING,
	CARD_ID_LIGHTNING_ELEMENTAL,	CARD_ID_LIVING_LIGHTNING,	CARD_ID_LIGHTNING_SHRIEKER,	CARD_ID_LIGHTNING_AXE,
	CARD_ID_LIGHTNING_BOLT,	CARD_ID_HOMING_LIGHTNING,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_LIGHTNING_DIADEM,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Lightning 2
	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_BALL_LIGHTNING,	CARD_ID_LIGHTNING_PHOENIX,
	CARD_ID_WEAVER_OF_LIGHTNING,	CARD_ID_LIGHTNING_ELEMENTAL,	CARD_ID_LIVING_LIGHTNING,	CARD_ID_CHAIN_LIGHTNING,
	CARD_ID_LIGHTNING_AXE,	CARD_ID_RIDDLE_OF_LIGHTNING,	CARD_ID_LIGHTNING_CORE_EXCAVATOR,	CARD_ID_LIGHTNING_DIADEM,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Liliana
	CARD_ID_LILIANA_WAKER_OF_THE_DEAD,	CARD_ID_LILIANAS_STEWARD,	CARD_ID_WAILING_GHOUL,	CARD_ID_BLIGHTED_BAT,
	CARD_ID_GHOULRAISER,	CARD_ID_LILIANAS_DEVOTEE,	CARD_ID_LILIANAS_ELITE,	CARD_ID_LILIANAS_STANDARD_BEARER,
	CARD_ID_GOREMAND,	CARD_ID_CEMETERY_RECRUITMENT,	CARD_ID_SETTLE_THE_SCORE,	CARD_ID_RISE_AGAIN,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Milling
	CARD_ID_TOWERING_WAVE_MYSTIC,	CARD_ID_WALL_OF_LOST_THOUGHTS,	CARD_ID_BRUVAC_THE_GRANDILOQUENT,	CARD_ID_RECKLESS_SCHOLAR,
	CARD_ID_SELHOFF_OCCULTIST,	CARD_ID_VEDALKEN_ENTRANCER,	CARD_ID_BELLTOWER_SPHINX,	CARD_ID_THOUGHT_SCOUR,
	CARD_ID_SWEEP_AWAY,	CARD_ID_THOUGHT_COLLAPSE,	CARD_ID_TEFERIS_TUTELAGE,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Minions 1
	CARD_ID_SHAMBLING_GOBLIN,	CARD_ID_GHOULCALLERS_ACCOMPLICE,	CARD_ID_DUTIFUL_ATTENDANT,	CARD_ID_NOCTURNAL_FEEDER,
	CARD_ID_BONE_PICKER,	CARD_ID_CRYPT_LURKER,	CARD_ID_KELS_FIGHT_FIXER,	CARD_ID_GOREMAND,
	CARD_ID_INNOCENT_BLOOD,	CARD_ID_VILLAGE_RITES,	CARD_ID_ELIMINATE,	CARD_ID_WITCHS_CAULDRON,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Minions 2
	CARD_ID_DRAINPIPE_VERMIN,	CARD_ID_ETERNAL_TASKMASTER,	CARD_ID_GHOULCALLERS_ACCOMPLICE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_CRYPT_LURKER,	CARD_ID_KELS_FIGHT_FIXER,	CARD_ID_GOREMAND,
	CARD_ID_BONE_SPLINTERS,	CARD_ID_VILLAGE_RITES,	CARD_ID_ELIMINATE,	CARD_ID_WITCHS_CAULDRON,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Minions 3
	CARD_ID_DRAINPIPE_VERMIN,	CARD_ID_FETID_IMP,	CARD_ID_GHOULCALLERS_ACCOMPLICE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_LILIANAS_DEVOTEE,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_CRYPT_LURKER,	CARD_ID_GOREMAND,
	CARD_ID_VILLAGE_RITES,	CARD_ID_ELIMINATE,	CARD_ID_LAUNCH_PARTY,	CARD_ID_WITCHS_CAULDRON,
	CARD_ID_PHYREXIAN_TOWER,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Minions 4
	CARD_ID_SHAMBLING_GOBLIN,	CARD_ID_FETID_IMP,	CARD_ID_GHOULCALLERS_ACCOMPLICE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_LILIANAS_DEVOTEE,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_GHOULCALLER_GISA,	CARD_ID_GOREMAND,
	CARD_ID_INNOCENT_BLOOD,	CARD_ID_VILLAGE_RITES,	CARD_ID_ELIMINATE,	CARD_ID_WITCHS_CAULDRON,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Minotaurs 1
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_MINOTAUR_SKULLCLEAVER,	CARD_ID_MINOTAUR_SURESHOT,
	CARD_ID_BORDERLAND_MINOTAUR,	CARD_ID_WARFIRE_JAVELINEER,	CARD_ID_SETHRON_HURLOON_GENERAL,	CARD_ID_MUGGING,
	CARD_ID_SURE_STRIKE,	CARD_ID_SOUL_SEAR,	CARD_ID_FLURRY_OF_HORNS,	CARD_ID_HERALDS_HORN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Minotaurs 2
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_MINOTAUR_SKULLCLEAVER,	CARD_ID_MINOTAUR_SURESHOT,
	CARD_ID_RAGEBLOOD_SHAMAN,	CARD_ID_BORDERLAND_MINOTAUR,	CARD_ID_SETHRON_HURLOON_GENERAL,	CARD_ID_SURE_STRIKE,
	CARD_ID_UNLEASH_FURY,	CARD_ID_SOUL_SEAR,	CARD_ID_TRAITOROUS_GREED,	CARD_ID_FLURRY_OF_HORNS,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Phyrexian
	CARD_ID_PHYREXIAN_BROODLINGS,	CARD_ID_PHYREXIAN_RAGER,	CARD_ID_ENTOMBER_EXARCH,	CARD_ID_PHYREXIAN_DEBASER,
	CARD_ID_PHYREXIAN_GARGANTUA,	CARD_ID_SHEOLDRED_WHISPERING_ONE,	CARD_ID_DOUSE_IN_GLOOM,	CARD_ID_MALEFIC_SCYTHE,
	CARD_ID_MYR_SIRE,	CARD_ID_PERILOUS_MYR,	CARD_ID_PHYREXIAN_RECLAMATION,	CARD_ID_PARASITIC_IMPLANT,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Pirates 1
	CARD_ID_SPECTRAL_SAILOR,	CARD_ID_DEPARTED_DECKHAND,	CARD_ID_KITESAIL_CORSAIR,	CARD_ID_CORSAIR_CAPTAIN,
	CARD_ID_RISHADAN_AIRSHIP,	CARD_ID_SAILOR_OF_MEANS,	CARD_ID_PROSPEROUS_PIRATES,	CARD_ID_CHART_A_COURSE,
	CARD_ID_VOYAGES_END,	CARD_ID_PIRATES_CUTLASS,	CARD_ID_WATERKNOT,	CARD_ID_COASTAL_PIRACY,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Pirates 2
	CARD_ID_SPECTRAL_SAILOR,	CARD_ID_DEPARTED_DECKHAND,	CARD_ID_KITESAIL_CORSAIR,	CARD_ID_CORSAIR_CAPTAIN,
	CARD_ID_RISHADAN_AIRSHIP,	CARD_ID_SAILOR_OF_MEANS,	CARD_ID_PROSPEROUS_PIRATES,	CARD_ID_CHART_A_COURSE,
	CARD_ID_READ_THE_TIDES,	CARD_ID_PIRATES_CUTLASS,	CARD_ID_CURIOUS_OBSESSION,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Plus One 1
	CARD_ID_WILDWOOD_SCOURGE,	CARD_ID_IRONSHELL_BEETLE,	CARD_ID_NESSIAN_HORNBEETLE,	CARD_ID_FERTILID,
	CARD_ID_PRIDEMALKIN,	CARD_ID_TRUFFLESNOUT,	CARD_ID_ARMORCRAFT_JUDGE,	CARD_ID_ARBOR_ARMAMENT,
	CARD_ID_INVIGORATING_SURGE,	CARD_ID_HUNTERS_EDGE,	CARD_ID_PRIMEVAL_BOUNTY,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Plus One 2
	CARD_ID_WILDWOOD_SCOURGE,	CARD_ID_IRONSHELL_BEETLE,	CARD_ID_NESSIAN_HORNBEETLE,	CARD_ID_FERTILID,
	CARD_ID_PRIDEMALKIN,	CARD_ID_TRUFFLESNOUT,	CARD_ID_ARMORCRAFT_JUDGE,	CARD_ID_ARBOR_ARMAMENT,
	CARD_ID_INVIGORATING_SURGE,	CARD_ID_HUNTERS_EDGE,	CARD_ID_BRANCHING_EVOLUTION,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Plus One 3
	CARD_ID_WILDWOOD_SCOURGE,	CARD_ID_NESSIAN_HORNBEETLE,	CARD_ID_SCROUNGING_BANDAR,	CARD_ID_FERTILID,
	CARD_ID_PRIDEMALKIN,	CARD_ID_RISHKAR_PEEMA_RENEGADE,	CARD_ID_TRUFFLESNOUT,	CARD_ID_ARBOR_ARMAMENT,
	CARD_ID_INSPIRING_CALL,	CARD_ID_INVIGORATING_SURGE,	CARD_ID_HUNTERS_EDGE,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Plus One 4
	CARD_ID_WILDWOOD_SCOURGE,	CARD_ID_NESSIAN_HORNBEETLE,	CARD_ID_SCROUNGING_BANDAR,	CARD_ID_CHAMPION_OF_LAMBHOLT,
	CARD_ID_PRIDEMALKIN,	CARD_ID_TRUFFLESNOUT,	CARD_ID_ARBOR_ARMAMENT,	CARD_ID_INVIGORATING_SURGE,
	CARD_ID_HUNTERS_EDGE,	CARD_ID_LIFECRAFTERS_GIFT,	CARD_ID_BRANCHING_EVOLUTION,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Predatory 1
	CARD_ID_BRINDLE_SHOAT,	CARD_ID_DAWNTREADER_ELK,	CARD_ID_SYLVAN_BRUSHSTRIDER,	CARD_ID_TRUFFLESNOUT,
	CARD_ID_NEYITH_OF_THE_DIRE_HUNT,	CARD_ID_SABERTOOTH_MAULER,	CARD_ID_SOMBERWALD_STAG,	CARD_ID_IRRESISTIBLE_PREY,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_FUNGAL_REBIRTH,	CARD_ID_TIME_TO_FEED,	CARD_ID_MARAUDERS_AXE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Predatory 2
	CARD_ID_BRINDLE_SHOAT,	CARD_ID_DAWNTREADER_ELK,	CARD_ID_TRUFFLESNOUT,	CARD_ID_NEYITH_OF_THE_DIRE_HUNT,
	CARD_ID_SABERTOOTH_MAULER,	CARD_ID_AFFECTIONATE_INDRIK,	CARD_ID_IRRESISTIBLE_PREY,	CARD_ID_CRUSHING_CANOPY,
	CARD_ID_FUNGAL_REBIRTH,	CARD_ID_TIME_TO_FEED,	CARD_ID_GINGERBRUTE,	CARD_ID_MARAUDERS_AXE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Predatory 3
	CARD_ID_BRINDLE_SHOAT,	CARD_ID_DAWNTREADER_ELK,	CARD_ID_TRUFFLESNOUT,	CARD_ID_SABERTOOTH_MAULER,
	CARD_ID_SOMBERWALD_STAG,	CARD_ID_THRAGTUSK,	CARD_ID_IRRESISTIBLE_PREY,	CARD_ID_CRUSHING_CANOPY,
	CARD_ID_FUNGAL_REBIRTH,	CARD_ID_TIME_TO_FEED,	CARD_ID_GINGERBRUTE,	CARD_ID_MARAUDERS_AXE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Predatory 4
	CARD_ID_BRINDLE_SHOAT,	CARD_ID_DAWNTREADER_ELK,	CARD_ID_SYLVAN_BRUSHSTRIDER,	CARD_ID_TRUFFLESNOUT,
	CARD_ID_RAVENOUS_BALOTH,	CARD_ID_SABERTOOTH_MAULER,	CARD_ID_AFFECTIONATE_INDRIK,	CARD_ID_IRRESISTIBLE_PREY,
	CARD_ID_CRUSHING_CANOPY,	CARD_ID_FUNGAL_REBIRTH,	CARD_ID_TIME_TO_FEED,	CARD_ID_MOMENTOUS_FALL,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Rainbow
	CARD_ID_IRONROOT_WARLORD,	CARD_ID_RAGING_REGISAUR,	CARD_ID_FUSION_ELEMENTAL,	CARD_ID_MAELSTROM_ARCHANGEL,
	CARD_ID_DINROVA_HORROR,	CARD_ID_AUGER_SPREE,	CARD_ID_CHAMBER_SENTRY,	CARD_ID_PRISMITE,
	CARD_ID_PROPHETIC_PRISM,	CARD_ID_ALLOY_MYR,	CARD_ID_SKITTERING_SURVEYOR,	CARD_ID_LAWMAGES_BINDING,
	CARD_ID_FOREST,	CARD_ID_ISLAND,	CARD_ID_MIRRODINS_CORE,	CARD_ID_MOUNTAIN,
	CARD_ID_PLAINS,	CARD_ID_RUPTURE_SPIRE,	CARD_ID_SWAMP,	CARD_ID_TERRAMORPHIC_EXPANSE,
  },
  {	// Reanimated 1
	CARD_ID_ARCHFIENDS_VESSEL,	CARD_ID_MIASMIC_MUMMY,	CARD_ID_MIRE_TRITON,	CARD_ID_CADAVER_IMP,
	CARD_ID_CROW_OF_DARK_TIDINGS,	CARD_ID_CRYPT_LURKER,	CARD_ID_GOREMAND,	CARD_ID_TITHEBEARER_GIANT,
	CARD_ID_REANIMATE,	CARD_ID_ELIMINATE,	CARD_ID_FUNERAL_RITES,	CARD_ID_RISE_AGAIN,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Reanimated 2
	CARD_ID_MIASMIC_MUMMY,	CARD_ID_MIRE_TRITON,	CARD_ID_CROW_OF_DARK_TIDINGS,	CARD_ID_CARRION_GRUB,
	CARD_ID_CRYPT_LURKER,	CARD_ID_GOREMAND,	CARD_ID_GLOOM_SOWER,	CARD_ID_REANIMATE,
	CARD_ID_ELIMINATE,	CARD_ID_MACABRE_WALTZ,	CARD_ID_FUNERAL_RITES,	CARD_ID_RISE_AGAIN,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Reanimated 3
	CARD_ID_MIASMIC_MUMMY,	CARD_ID_MIRE_TRITON,	CARD_ID_CROW_OF_DARK_TIDINGS,	CARD_ID_CRYPT_LURKER,
	CARD_ID_GOREMAND,	CARD_ID_GRAVEWAKER,	CARD_ID_SCOURGE_OF_NEL_TOTH,	CARD_ID_ELIMINATE,
	CARD_ID_EXHUME,	CARD_ID_FUNERAL_RITES,	CARD_ID_RISE_AGAIN,	CARD_ID_ZOMBIE_INFESTATION,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Reanimated 4
	CARD_ID_MIASMIC_MUMMY,	CARD_ID_MIRE_TRITON,	CARD_ID_CROW_OF_DARK_TIDINGS,	CARD_ID_CARRION_GRUB,
	CARD_ID_CRYPT_LURKER,	CARD_ID_GOREMAND,	CARD_ID_GLOOM_SOWER,	CARD_ID_ELIMINATE,
	CARD_ID_FUNERAL_RITES,	CARD_ID_SOUL_SALVAGE,	CARD_ID_RISE_AGAIN,	CARD_ID_RISE_OF_THE_DARK_REALMS,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Rogues 1
	CARD_ID_NIGHTSHADE_STINGER,	CARD_ID_THIEVES_GUILD_ENFORCER,	CARD_ID_MASKED_BLACKGUARD,	CARD_ID_OONAS_BLACKGUARD,
	CARD_ID_LAWLESS_BROKER,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_GONTI_LORD_OF_LUXURY,	CARD_ID_MAUSOLEUM_TURNKEY,
	CARD_ID_ALCHEMISTS_GIFT,	CARD_ID_FINISHING_BLOW,	CARD_ID_ROGUES_GLOVES,	CARD_ID_STAB_WOUND,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Rogues 2
	CARD_ID_NIGHTSHADE_STINGER,	CARD_ID_THIEVES_GUILD_ENFORCER,	CARD_ID_CORPSE_HAULER,	CARD_ID_MASKED_BLACKGUARD,
	CARD_ID_OONAS_BLACKGUARD,	CARD_ID_LAWLESS_BROKER,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_CORPSE_TRADERS,
	CARD_ID_ALCHEMISTS_GIFT,	CARD_ID_LAST_GASP,	CARD_ID_ROGUES_GLOVES,	CARD_ID_STAB_WOUND,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Seismic
	CARD_ID_GRIM_LAVAMANCER,	CARD_ID_ASHMOUTH_HOUND,	CARD_ID_BLOODROCK_CYCLOPS,	CARD_ID_MOLTEN_RAVAGER,
	CARD_ID_CINDER_ELEMENTAL,	CARD_ID_SEISMIC_ELEMENTAL,	CARD_ID_MAGMA_JET,	CARD_ID_MAGMAQUAKE,
	CARD_ID_SPITTING_EARTH,	CARD_ID_VOLCANIC_GEYSER,	CARD_ID_VOLCANIC_FALLOUT,	CARD_ID_MANA_GEODE,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Smashing 1
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_BORDERLAND_MARAUDER,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_ONAKKE_OGRE,
	CARD_ID_FLAMETONGUE_KAVU,	CARD_ID_TURRET_OGRE,	CARD_ID_BONE_PIT_BRUTE,	CARD_ID_SHOCK,
	CARD_ID_FLING,	CARD_ID_UNLEASH_FURY,	CARD_ID_VOLCANIC_SALVO,	CARD_ID_FURIOUS_RISE,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Smashing 2
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_BORDERLAND_MARAUDER,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_ONAKKE_OGRE,
	CARD_ID_TURRET_OGRE,	CARD_ID_BONE_PIT_BRUTE,	CARD_ID_FLING,	CARD_ID_HUNGRY_FLAMES,
	CARD_ID_FLAMES_OF_THE_RAZE_BOAR,	CARD_ID_VOLCANIC_SALVO,	CARD_ID_SHORT_SWORD,	CARD_ID_FURIOUS_RISE,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Smashing 3
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_BORDERLAND_MARAUDER,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_ONAKKE_OGRE,
	CARD_ID_INFERNO_HELLION,	CARD_ID_TURRET_OGRE,	CARD_ID_BONE_PIT_BRUTE,	CARD_ID_HAMLETBACK_GOLIATH,
	CARD_ID_FLING,	CARD_ID_UNLEASH_FURY,	CARD_ID_FURIOUS_RISE,	CARD_ID_SARKHANS_UNSEALING,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Smashing 4
	CARD_ID_BLOODRAGE_BRAWLER,	CARD_ID_BORDERLAND_MARAUDER,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_ONAKKE_OGRE,
	CARD_ID_BLOODSHOT_TRAINEE,	CARD_ID_TURRET_OGRE,	CARD_ID_BONE_PIT_BRUTE,	CARD_ID_ETALI_PRIMAL_STORM,
	CARD_ID_FLING,	CARD_ID_HUNGRY_FLAMES,	CARD_ID_FUROR_OF_THE_BITTEN,	CARD_ID_FURIOUS_RISE,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Spellcasting 1
	CARD_ID_CHANDRAS_PYRELING,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_THERMO_ALCHEMIST,
	CARD_ID_KINETIC_AUGUR,	CARD_ID_LIVING_LIGHTNING,	CARD_ID_SHOCK,	CARD_ID_THRILL_OF_POSSIBILITY,
	CARD_ID_BLINDBLAST,	CARD_ID_HUNGRY_FLAMES,	CARD_ID_GOBLIN_WIZARDRY,	CARD_ID_DOUBLE_VISION,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Spellcasting 2
	CARD_ID_CHANDRAS_PYRELING,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_KILN_FIEND,	CARD_ID_LIGHTNING_VISIONARY,
	CARD_ID_THERMO_ALCHEMIST,	CARD_ID_YOUNG_PYROMANCER,	CARD_ID_KINETIC_AUGUR,	CARD_ID_SHOCK,
	CARD_ID_THRILL_OF_POSSIBILITY,	CARD_ID_HUNGRY_FLAMES,	CARD_ID_FLAME_LASH,	CARD_ID_DOUBLE_VISION,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Spellcasting 3
	CARD_ID_CHANDRAS_PYRELING,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_LIGHTNING_VISIONARY,	CARD_ID_THERMO_ALCHEMIST,
	CARD_ID_DUALCASTER_MAGE,	CARD_ID_KINETIC_AUGUR,	CARD_ID_LIVING_LIGHTNING,	CARD_ID_CHARMBREAKER_DEVILS,
	CARD_ID_SHOCK,	CARD_ID_DRAGON_FODDER,	CARD_ID_THRILL_OF_POSSIBILITY,	CARD_ID_HUNGRY_FLAMES,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Spellcasting 4
	CARD_ID_CHANDRAS_PYRELING,	CARD_ID_HEARTFIRE_IMMOLATOR,	CARD_ID_KILN_FIEND,	CARD_ID_LIGHTNING_VISIONARY,
	CARD_ID_THERMO_ALCHEMIST,	CARD_ID_KINETIC_AUGUR,	CARD_ID_CRASH_THROUGH,	CARD_ID_SHOCK,
	CARD_ID_DOUBLECAST,	CARD_ID_THRILL_OF_POSSIBILITY,	CARD_ID_HUNGRY_FLAMES,	CARD_ID_IMMOLATING_GYRE,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,
	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_MOUNTAIN,	CARD_ID_THRIVING_BLUFF,
  },
  {	// Spirits 1
	CARD_ID_DEPARTED_DECKHAND,	CARD_ID_MURMURING_PHANTASM,	CARD_ID_SHACKLEGEIST,	CARD_ID_NEBELGAST_HERALD,
	CARD_ID_TOME_ANIMA,	CARD_ID_BATTLEGROUND_GEIST,	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_ESSENCE_FLUX,
	CARD_ID_BEFUDDLE,	CARD_ID_FROST_BREATH,	CARD_ID_WINGED_WORDS,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Spirits 2
	CARD_ID_DEPARTED_DECKHAND,	CARD_ID_RATTLECHAINS,	CARD_ID_SHACKLEGEIST,	CARD_ID_NEBELGAST_HERALD,
	CARD_ID_TOME_ANIMA,	CARD_ID_BATTLEGROUND_GEIST,	CARD_ID_ROAMING_GHOSTLIGHT,	CARD_ID_ROOKIE_MISTAKE,
	CARD_ID_FROST_BREATH,	CARD_ID_WINGED_WORDS,	CARD_ID_REWIND,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Spooky 1
	CARD_ID_ETERNAL_TASKMASTER,	CARD_ID_FETID_IMP,	CARD_ID_CAGED_ZOMBIE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_LILIANAS_STANDARD_BEARER,	CARD_ID_BONE_PICKER,	CARD_ID_CRYPT_LURKER,	CARD_ID_GRISTLE_GRINNER,
	CARD_ID_VILLAGE_RITES,	CARD_ID_BARTER_IN_BLOOD,	CARD_ID_FINISHING_BLOW,	CARD_ID_MALEFIC_SCYTHE,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Spooky 2
	CARD_ID_SANITARIUM_SKELETON,	CARD_ID_ETERNAL_TASKMASTER,	CARD_ID_CAGED_ZOMBIE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_BONE_PICKER,	CARD_ID_CRYPT_LURKER,	CARD_ID_GRISTLE_GRINNER,	CARD_ID_HARVESTER_OF_SOULS,
	CARD_ID_BONE_SPLINTERS,	CARD_ID_BARTER_IN_BLOOD,	CARD_ID_FINISHING_BLOW,	CARD_ID_MALEFIC_SCYTHE,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Spooky 3
	CARD_ID_ETERNAL_TASKMASTER,	CARD_ID_FETID_IMP,	CARD_ID_CAGED_ZOMBIE,	CARD_ID_DUTIFUL_ATTENDANT,
	CARD_ID_LILIANAS_DEVOTEE,	CARD_ID_BONE_PICKER,	CARD_ID_CRYPT_LURKER,	CARD_ID_GRISTLE_GRINNER,
	CARD_ID_OGRE_SLUMLORD,	CARD_ID_LANGUISH,	CARD_ID_FINISHING_BLOW,	CARD_ID_MALEFIC_SCYTHE,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Spooky 4
	CARD_ID_PLAGUED_RUSALKA,	CARD_ID_SANITARIUM_SKELETON,	CARD_ID_ETERNAL_TASKMASTER,	CARD_ID_CAGED_ZOMBIE,
	CARD_ID_DUTIFUL_ATTENDANT,	CARD_ID_LILIANAS_DEVOTEE,	CARD_ID_BONE_PICKER,	CARD_ID_CRYPT_LURKER,
	CARD_ID_GRISTLE_GRINNER,	CARD_ID_FINISHING_BLOW,	CARD_ID_MALEFIC_SCYTHE,	CARD_ID_BLACK_MARKET,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Teferi
	CARD_ID_TEFERI_MASTER_OF_TIME,	CARD_ID_SAGES_ROW_SAVANT,	CARD_ID_VODALIAN_ARCANIST,	CARD_ID_TEFERIS_PROTEGE,
	CARD_ID_PRESCIENT_CHIMERA,	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_OPT,	CARD_ID_EXCLUDE,
	CARD_ID_LEAVE_IN_THE_DUST,	CARD_ID_TALRANDS_INVOCATION,	CARD_ID_TEFERIS_TUTELAGE,	CARD_ID_TEFERIS_AGELESS_INSIGHT,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Tree-Hugging 1
	CARD_ID_SNARESPINNER,	CARD_ID_WALL_OF_BLOSSOMS,	CARD_ID_LLANOWAR_VISIONARY,	CARD_ID_AMBASSADOR_OAK,
	CARD_ID_BURLFIST_OAK,	CARD_ID_GNARLED_SAGE,	CARD_ID_PRIMORDIAL_SAGE,	CARD_ID_WARDEN_OF_THE_WOODS,
	CARD_ID_AGGRESSIVE_URGE,	CARD_ID_EXPLORE,	CARD_ID_NATURES_WAY,	CARD_ID_CRUSHING_CANOPY,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Tree-Hugging 2
	CARD_ID_SNARESPINNER,	CARD_ID_WALL_OF_BLOSSOMS,	CARD_ID_LLANOWAR_VISIONARY,	CARD_ID_AMBASSADOR_OAK,
	CARD_ID_BURLFIST_OAK,	CARD_ID_GNARLED_SAGE,	CARD_ID_PRIMORDIAL_SAGE,	CARD_ID_WARDEN_OF_THE_WOODS,
	CARD_ID_EXPLORE,	CARD_ID_NATURES_WAY,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_WILDSIZE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Tree-Hugging 3
	CARD_ID_JOLRAEL_MWONVULI_RECLUSE,	CARD_ID_SNARESPINNER,	CARD_ID_WALL_OF_BLOSSOMS,	CARD_ID_LLANOWAR_VISIONARY,
	CARD_ID_AMBASSADOR_OAK,	CARD_ID_BURLFIST_OAK,	CARD_ID_GNARLED_SAGE,	CARD_ID_WARDEN_OF_THE_WOODS,
	CARD_ID_AGGRESSIVE_URGE,	CARD_ID_EXPLORE,	CARD_ID_NATURES_WAY,	CARD_ID_CRUSHING_CANOPY,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Tree-Hugging 4
	CARD_ID_SNARESPINNER,	CARD_ID_WALL_OF_BLOSSOMS,	CARD_ID_LLANOWAR_VISIONARY,	CARD_ID_BURLFIST_OAK,
	CARD_ID_GNARLED_SAGE,	CARD_ID_SOUL_OF_THE_HARVEST,	CARD_ID_WARDEN_OF_THE_WOODS,	CARD_ID_EXPLORE,
	CARD_ID_NATURES_WAY,	CARD_ID_CRUSHING_CANOPY,	CARD_ID_WILDSIZE,	CARD_ID_VERDANT_EMBRACE,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Under the Sea 1
	CARD_ID_AEGIS_TURTLE,	CARD_ID_SIGILED_STARFISH,	CARD_ID_WISHFUL_MERFOLK,	CARD_ID_OCTOPROPHET,
	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_PURSUED_WHALE,	CARD_ID_WAKER_OF_WAVES,	CARD_ID_VOYAGES_END,
	CARD_ID_UNSTABLE_OBELISK,	CARD_ID_ROUSING_READ,	CARD_ID_WATERKNOT,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Under the Sea 2
	CARD_ID_AEGIS_TURTLE,	CARD_ID_SIGILED_STARFISH,	CARD_ID_WISHFUL_MERFOLK,	CARD_ID_OCTOPROPHET,
	CARD_ID_CRYPTIC_SERPENT,	CARD_ID_PURSUED_WHALE,	CARD_ID_WAKER_OF_WAVES,	CARD_ID_SWEEP_AWAY,
	CARD_ID_WHELMING_WAVE,	CARD_ID_UNSTABLE_OBELISK,	CARD_ID_WATERKNOT,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Unicorns
	CARD_ID_DAYBREAK_CHARGER,	CARD_ID_MESA_UNICORN,	CARD_ID_RONOM_UNICORN,	CARD_ID_BRIGHTMARE,
	CARD_ID_EMIEL_THE_BLESSED,	CARD_ID_INSPIRING_UNICORN,	CARD_ID_VALOROUS_STEED,	CARD_ID_CLOUDSHIFT,
	CARD_ID_VALOROUS_STANCE,	CARD_ID_INSPIRED_CHARGE,	CARD_ID_FAITHS_FETTERS,	CARD_ID_BLESSED_SANCTUARY,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,
	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_PLAINS,	CARD_ID_THRIVING_HEATH,
  },
  {	// Vampires 1
	CARD_ID_BLOOD_ARTIST,	CARD_ID_GIFTED_AETHERBORN,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_SILVERSMOTE_GHOUL,
	CARD_ID_VITO_THORN_OF_THE_DUSK_ROSE,	CARD_ID_BLOODBOND_VAMPIRE,	CARD_ID_KALASTRIA_NIGHTWATCH,	CARD_ID_GLOOM_SOWER,
	CARD_ID_LAST_GASP,	CARD_ID_AGONIZING_SYPHON,	CARD_ID_SANGUINE_INDULGENCE,	CARD_ID_ETERNAL_THIRST,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Vampires 2
	CARD_ID_CHILD_OF_NIGHT,	CARD_ID_GIFTED_AETHERBORN,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_SILVERSMOTE_GHOUL,
	CARD_ID_VITO_THORN_OF_THE_DUSK_ROSE,	CARD_ID_BLOODBOND_VAMPIRE,	CARD_ID_BLOOD_HOST,	CARD_ID_GLOOM_SOWER,
	CARD_ID_LAST_GASP,	CARD_ID_AGONIZING_SYPHON,	CARD_ID_SANGUINE_INDULGENCE,	CARD_ID_ETERNAL_THIRST,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Vampires 3
	CARD_ID_VAMPIRE_NEONATE,	CARD_ID_GIFTED_AETHERBORN,	CARD_ID_NOCTURNAL_FEEDER,	CARD_ID_SILVERSMOTE_GHOUL,
	CARD_ID_BLOODBOND_VAMPIRE,	CARD_ID_SANGROMANCER,	CARD_ID_SENGIR_VAMPIRE,	CARD_ID_GLOOM_SOWER,
	CARD_ID_LAST_GASP,	CARD_ID_AGONIZING_SYPHON,	CARD_ID_SANGUINE_INDULGENCE,	CARD_ID_EXQUISITE_BLOOD,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Vampires 4
	CARD_ID_CHILD_OF_NIGHT,	CARD_ID_GIFTED_AETHERBORN,	CARD_ID_DRANA_LIBERATOR_OF_MALAKIR,	CARD_ID_NOCTURNAL_FEEDER,
	CARD_ID_SILVERSMOTE_GHOUL,	CARD_ID_BLOODBOND_VAMPIRE,	CARD_ID_FALKENRATH_NOBLE,	CARD_ID_GLOOM_SOWER,
	CARD_ID_LAST_GASP,	CARD_ID_AGONIZING_SYPHON,	CARD_ID_SANGUINE_INDULGENCE,	CARD_ID_MARK_OF_THE_VAMPIRE,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Walls
	CARD_ID_PORTCULLIS_VINE,	CARD_ID_WALL_OF_VINES,	CARD_ID_OVERGROWN_BATTLEMENT,	CARD_ID_WALL_OF_BLOSSOMS,
	CARD_ID_CARVEN_CARYATID,	CARD_ID_GRAVE_BRAMBLE,	CARD_ID_TOWERING_TITAN,	CARD_ID_CRUSHING_CANOPY,
	CARD_ID_WARMONGERS_CHARIOT,	CARD_ID_GARGOYLE_SENTINEL,	CARD_ID_ROVING_KEEP,	CARD_ID_ASSAULT_FORMATION,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,
	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_FOREST,	CARD_ID_THRIVING_GROVE,
  },
  {	// Well-Read 1
	CARD_ID_ERRATIC_VISIONARY,	CARD_ID_LIBRARY_LARCENIST,	CARD_ID_ONEIROPHAGE,	CARD_ID_TOME_ANIMA,
	CARD_ID_ORMOS_ARCHIVE_KEEPER,	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_OPT,	CARD_ID_RUNED_SERVITOR,
	CARD_ID_SUSPICIOUS_BOOKCASE,	CARD_ID_CURIOSITY,	CARD_ID_NARCOLEPSY,	CARD_ID_ROUSING_READ,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Well-Read 2
	CARD_ID_ERRATIC_VISIONARY,	CARD_ID_LIBRARY_LARCENIST,	CARD_ID_ONEIROPHAGE,	CARD_ID_TOME_ANIMA,
	CARD_ID_ORMOS_ARCHIVE_KEEPER,	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_OPT,	CARD_ID_RUNED_SERVITOR,
	CARD_ID_ARCANE_ENCYCLOPEDIA,	CARD_ID_CURIOSITY,	CARD_ID_ROUSING_READ,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Well-Read 3
	CARD_ID_ERRATIC_VISIONARY,	CARD_ID_LIBRARY_LARCENIST,	CARD_ID_ONEIROPHAGE,	CARD_ID_TOME_ANIMA,
	CARD_ID_CLOUDREADER_SPHINX,	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_OPT,	CARD_ID_RUNED_SERVITOR,
	CARD_ID_SUSPICIOUS_BOOKCASE,	CARD_ID_CURIOSITY,	CARD_ID_NARCOLEPSY,	CARD_ID_RHYSTIC_STUDY,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Well-Read 4
	CARD_ID_MYSTIC_ARCHAEOLOGIST,	CARD_ID_LIBRARY_LARCENIST,	CARD_ID_ONEIROPHAGE,	CARD_ID_TOME_ANIMA,
	CARD_ID_CLOUDREADER_SPHINX,	CARD_ID_TOLARIAN_KRAKEN,	CARD_ID_OPT,	CARD_ID_READ_THE_RUNES,
	CARD_ID_RUNED_SERVITOR,	CARD_ID_SUSPICIOUS_BOOKCASE,	CARD_ID_CURIOSITY,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Witchcraft 1
	CARD_ID_CAULDRON_FAMILIAR,	CARD_ID_FESTERING_NEWT,	CARD_ID_FESTERING_NEWT,	CARD_ID_MALAKIR_FAMILIAR,
	CARD_ID_TEMPTING_WITCH,	CARD_ID_BLOODHUNTER_BAT,	CARD_ID_BOGBREW_WITCH,	CARD_ID_WITCH_OF_THE_MOORS,
	CARD_ID_BAKE_INTO_A_PIE,	CARD_ID_FINISHING_BLOW,	CARD_ID_WITCHS_CAULDRON,	CARD_ID_BUBBLING_CAULDRON,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Witchcraft 2
	CARD_ID_FESTERING_NEWT,	CARD_ID_FESTERING_NEWT,	CARD_ID_BLACK_CAT,	CARD_ID_TEMPTING_WITCH,
	CARD_ID_BLOODHUNTER_BAT,	CARD_ID_BOGBREW_WITCH,	CARD_ID_SWARM_OF_BLOODFLIES,	CARD_ID_WITCH_OF_THE_MOORS,
	CARD_ID_LAST_GASP,	CARD_ID_BAKE_INTO_A_PIE,	CARD_ID_BLOOD_DIVINATION,	CARD_ID_BUBBLING_CAULDRON,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,
	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_SWAMP,	CARD_ID_THRIVING_MOOR,
  },
  {	// Wizards 1
	CARD_ID_SAGES_ROW_SAVANT,	CARD_ID_VODALIAN_ARCANIST,	CARD_ID_EXCLUSION_MAGE,	CARD_ID_TALRAND_SKY_SUMMONER,
	CARD_ID_SHIPWRECK_DOWSER,	CARD_ID_OPT,	CARD_ID_BEFUDDLE,	CARD_ID_FROST_BREATH,
	CARD_ID_WINGED_WORDS,	CARD_ID_WIZARDS_RETORT,	CARD_ID_TALRANDS_INVOCATION,	CARD_ID_READ_THE_TIDES,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Wizards 2
	CARD_ID_SAGES_ROW_SAVANT,	CARD_ID_VODALIAN_ARCANIST,	CARD_ID_EXCLUSION_MAGE,	CARD_ID_SEA_GATE_ORACLE,
	CARD_ID_CROOKCLAW_TRANSMUTER,	CARD_ID_SHIPWRECK_DOWSER,	CARD_ID_OPT,	CARD_ID_ROOKIE_MISTAKE,
	CARD_ID_WINGED_WORDS,	CARD_ID_WIZARDS_RETORT,	CARD_ID_TALRANDS_INVOCATION,	CARD_ID_READ_THE_TIDES,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_RIPTIDE_LABORATORY,	CARD_ID_THRIVING_ISLE,
  },
  {	// Wizards 3
	CARD_ID_SAGES_ROW_SAVANT,	CARD_ID_VODALIAN_ARCANIST,	CARD_ID_TEFERIS_PROTEGE,	CARD_ID_TALRAND_SKY_SUMMONER,
	CARD_ID_SHIPWRECK_DOWSER,	CARD_ID_OPT,	CARD_ID_UNSUBSTANTIATE,	CARD_ID_WINGED_WORDS,
	CARD_ID_WIZARDS_RETORT,	CARD_ID_TALRANDS_INVOCATION,	CARD_ID_READ_THE_TIDES,	CARD_ID_CAPTURE_SPHERE,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
  {	// Wizards 4
	CARD_ID_SAGES_ROW_SAVANT,	CARD_ID_VODALIAN_ARCANIST,	CARD_ID_BARRIN_TOLARIAN_ARCHMAGE,	CARD_ID_TEFERIS_PROTEGE,
	CARD_ID_STORM_SCULPTOR,	CARD_ID_SHIPWRECK_DOWSER,	CARD_ID_PEEL_FROM_REALITY,	CARD_ID_FROST_BREATH,
	CARD_ID_WIZARDS_RETORT,	CARD_ID_RAIN_OF_REVELATION,	CARD_ID_TALRANDS_INVOCATION,	CARD_ID_READ_THE_TIDES,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,
	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_ISLAND,	CARD_ID_THRIVING_ISLE,
  },
};

static const count_and_card_t copies_neo_land[] =
{
  /* The data available for the land slot in Kamigawa: Neon Dynasty draft boosters is "33% chance of an Ukiyo-e basic
   * land"; 10 different dual lands can appear in the land slot; and there are normal basic lands in the set.  Best
   * guess is therefore 1/3 chance Ukiyo-e basic (modeled here as a normal basic); 1/3 chance normal basic; and 1/3
   * chance dual.  So 4 of each basic for 20 cards and 1 of each dual for the other 10. */

  { 4, CARD_ID_PLAINS },
  { 4, CARD_ID_ISLAND },
  { 4, CARD_ID_SWAMP },
  { 4, CARD_ID_MOUNTAIN },
  { 4, CARD_ID_FOREST },

  { 1, CARD_ID_BLOODFELL_CAVES },
  { 1, CARD_ID_BLOSSOMING_SANDS },
  { 1, CARD_ID_DISMAL_BACKWATER },
  { 1, CARD_ID_JUNGLE_HOLLOW },
  { 1, CARD_ID_RUGGED_HIGHLANDS },
  { 1, CARD_ID_SCOURED_BARRENS },
  { 1, CARD_ID_SWIFTWATER_CLIFFS },
  { 1, CARD_ID_THORNWOOD_FALLS },
  { 1, CARD_ID_TRANQUIL_COVE },
  { 1, CARD_ID_WIND_SCARRED_CRAG },
  // End
  { -1, CARD_ID_AIR_ELEMENTAL },
};
//]]]

/* choices should be an array[MAX_RARITY_VAL_USED + 1], with .num of each item set to 0 if needed in the pack we're
 * building, else -1; and with .csvids NULL. */
static void get_csvid_choices(expansion_t expansion, csvid_choices_t* choices)
{
  int any_special_cases = (expansion == EXPANSION_LEGENDS	// change common and uncommon counts
						   || expansion == EXPANSION_VINTAGE_MASTERS	// munge power 9 rarities
						   || expansion == EXPANSION_PLANAR_CHAOS	// munge planeshift border rarities
						   || expansion == EXPANSION_UNSTABLE	// munge contraption rarities
						   // munge dfc rarities
						   || expansion == EXPANSION_INNISTRAD
						   || expansion == EXPANSION_DARK_ASCENSION
						   // munge dfc rarities, but differently
						   || expansion == EXPANSION_SHADOWS_OVER_INNISTRAD
						   || expansion == EXPANSION_ELDRITCH_MOON
						   // munge common dfc rarities only
						   || expansion == EXPANSION_INNISTRAD_MIDNIGHT_HUNT
						   || expansion == EXPANSION_INNISTRAD_CRIMSON_VOW
						   // munge command and uncommon dfc rarities
						   || expansion == EXPANSION_KAMIGAWA_NEON_DYNASTY);

#ifndef SHANDALAR
  for (int csvid = 0; csvid < available_slots - 1; ++csvid)
#else
  for (csvid_t csvid(0); csvid.raw < available_slots - 1; ++csvid.raw)
#endif
	{
	  const Rarities* r = get_rarity(csvid);
	  draftrarity_t rar = (draftrarity_t)(r->rarity_in_expansion[expansion]);
	  if (rar != NONE	// in the expansion
		  && is_valid_card(csvid)	// implemented
		  && (r->dfc_symbol == 0xff || (r->dfc_symbol % 2 == 0)))	// either not a dfc, or the front face of one
		{
		  if (any_special_cases)
			// mostly change rar; but do Legends's Commons and Uncommons here and continue
			switch (expansion)
			  {
				case EXPANSION_LEGENDS:
				  /* Special case for Legends: most Commons have two copies on their sheet, as do nine uncommons.
				   * Unlike most special-cased expansions, handle those here instead of just changing rar. */
				  if (rar == COMMON || rar == UNCOMMON)
					{
					  int copies;
					  // from <https://web.archive.org/web/20120725050802/http://www.crystalkeep.com/magic/lists/files/list-lg.txt>
					  switch (CSVID_RAW(csvid))
						{
						  // C1 - 29 cards
						  case CARD_ID_AISLING_LEPRECHAUN:	case CARD_ID_ANTI_MAGIC_AURA:	case CARD_ID_AVOID_FATE:
						  case CARD_ID_BARBARY_APES:	case CARD_ID_DARKNESS:	case CARD_ID_ENCHANTED_BEING:
						  case CARD_ID_ENCHANTMENT_ALTERATION:	case CARD_ID_EQUINOX:	case CARD_ID_FEINT:
						  case CARD_ID_GASEOUS_FORM:	case CARD_ID_GLYPH_OF_DELUSION:
						  case CARD_ID_GLYPH_OF_REINCARNATION:	case CARD_ID_HEADLESS_HORSEMAN:
						  case CARD_ID_HELL_SWARM:	case CARD_ID_HOLY_DAY:	case CARD_ID_IMMOLATION:
						  case CARD_ID_OSAI_VULTURES:	case CARD_ID_PSYCHIC_PURGE:	case CARD_ID_RAGING_BULL:
						  case CARD_ID_REMOVE_ENCHANTMENTS:	case CARD_ID_SHELKIN_BROWNIE:
						  case CARD_ID_SPIRIT_SHACKLE:	case CARD_ID_SUBDUE:	case CARD_ID_THE_BRUTE:
						  case CARD_ID_TRANSMUTATION:	case CARD_ID_VENARIAN_GOLD:	case CARD_ID_WALKING_DEAD:
						  case CARD_ID_WALL_OF_CALTROPS:	case CARD_ID_WALL_OF_HEAT:
							copies = 1;
							break;

						  // U2 - 9 cards.  (9 U2's and 105 U1's is 123 cards, so likely two of these were really U1)
						  case CARD_ID_HAMMERHEIM:	case CARD_ID_KARAKAS:	case CARD_ID_LIFE_CHISEL:
						  case CARD_ID_PENDELHAVEN:	case CARD_ID_RELIC_BARRIER:	case CARD_ID_SEAFARERS_QUAY:
						  case CARD_ID_TOLARIA:	case CARD_ID_UNHOLY_CITADEL:	case CARD_ID_URBORG:
							copies = 2;
							break;

						  default:
							// C2 - 46 cards; U1 - 105 cards
							copies = rar == COMMON ? 2 : 1;
							break;
						}

					  draftrarity_t munged = rar == COMMON ? COMMON_LEGENDS : UNCOMMON_LEGENDS;
					  ASSERT(choices[munged].num >= 0 && choices[rar].num < 0);

					  while (copies --> 0)
						add_to_csvid_choices(&choices[munged], csvid);
					  continue;
					}
				  break;

				case EXPANSION_VINTAGE_MASTERS:
				  // Special case for bad data: the Power Nine in Vintage Masters should be SPECIAL, not MYTHIC
				  if (rar == MYTHIC)
					switch (CSVID_RAW(csvid))
					  {
						case CARD_ID_BLACK_LOTUS:	case CARD_ID_MOX_PEARL:	case CARD_ID_MOX_SAPPHIRE:
						case CARD_ID_MOX_JET:		case CARD_ID_MOX_RUBY:	case CARD_ID_MOX_EMERALD:
						case CARD_ID_TIMETWISTER:	case CARD_ID_TIME_WALK:	case CARD_ID_ANCESTRAL_RECALL:
						  rar = SPECIAL;
						  break;
					  }
				  break;

				case EXPANSION_PLANAR_CHAOS:
				  // Special case for Planar Chaos: planeshift borders are separate rarity slots
				  if ((rar == COMMON || rar == UNCOMMON || rar == RARE) && (r->flags & RARITYFLAG_TIMESHIFT))
					rar = (draftrarity_t)(rar + (PLANESHIFT_COMMON - COMMON));
				  break;

				case EXPANSION_INNISTRAD:	case EXPANSION_DARK_ASCENSION:
				  // Special case for first two sets of the Innistrad block: dfcs are a separate rarity slot
				  if (r->dfc_symbol != 0xff)	// is a dfc
					rar = DFC_ANY_RARITY;
				  break;

				case EXPANSION_SHADOWS_OVER_INNISTRAD:	case EXPANSION_ELDRITCH_MOON:
				  // Special case for the Shadows over Innistrad block: dfcs are two separate rarity slots
				  if (r->dfc_symbol != 0xff)	// is a dfc
					{
					  if (rar == COMMON || rar == UNCOMMON)
						rar = DFC_C_OR_U;
					  if (rar == RARE || rar == MYTHIC)
						rar = DFC_R_OR_M;
					}
				  break;

				case EXPANSION_UNSTABLE:
				  // Special case for Unstable: contraptions are all in a separate rarity slot
				  if (raw_has_subtype(csvid, SUBTYPE_CONTRAPTION))
					rar = CONTRAPTION;
				  break;

				case EXPANSION_INNISTRAD_MIDNIGHT_HUNT:	case EXPANSION_INNISTRAD_CRIMSON_VOW:
				  // Special case for Midnight Hunt/Crimson Vow: common dfcs are a separate rarity slot
				  if (rar == COMMON && (r->dfc_symbol != 0xff))	// is a dfc
					rar = DFC_COMMON;
				  break;

				case EXPANSION_KAMIGAWA_NEON_DYNASTY:
				  /* Special case for Kamigawa: Neon Dynasty: common and uncommon dfcs are a separate rarity slot
				   * (like SOI and EMN), but rare and mythic dfcs were mixed into the rare/mythic slot. */
				  if (r->dfc_symbol != 0xff	// is a dfc
					  && (rar == COMMON || rar == UNCOMMON))
					rar = DFC_C_OR_U;
				  break;

				default:break;	// suppresses a warning
			  }

		  for (draftrarity_t i = XCOMMON; i < MAX_RARITY_VAL_USED; i = (draftrarity_t)(i + 1))
			if (choices[i].num >= 0)
			  switch (i)
				{
				  case XNONE:
				  case VAL_IFELSE:
					break;

				  case LAND:
				  case COMMON:
				  case UNCOMMON:
				  case RARE:
				  case MYTHIC:
				  case SPECIAL:
				  case PLANESHIFT_COMMON:
				  case PLANESHIFT_UNCOMMON:
				  case PLANESHIFT_RARE:
				  case DFC_COMMON:
					if (rar == i)
					  add_to_csvid_choices(&choices[i], csvid);
					break;

				  case DFC_ANY_RARITY:
					if (rar == i)
					  {
						/* In Innistrad, there are 6 common dfc's, 7 uncommon, 6 rare, and 1 mythic.
						 * I'm willing to call 1:6 mythic rare close enough to the normal ratio of 1:7.
						 * To get a normal ratio of 3:1 uncommon:(rare+mythic), there needs to be three copies of
						 * each uncommon.
						 * To get a normal ratio of 10:3 common:uncommon, there then needs to be 11 2/3 copies of
						 * each common.  I'll call it 12.
						 *
						 * In Dark Ascension, there are 4 common, 4 uncommon, 3 rare, and 2 mythic.
						 * 1:7 mythic:rare means we need 3 copies of each mythic and 14 of each rare.
						 * 3:1 uncommon:(rare+mythic) then means we need 36 copies of each uncommon.
						 * 10:3 common:uncommon then means we need 120 copies of each common. */
						draftrarity_t rarity = (draftrarity_t)(r->rarity_in_expansion[expansion]);
						int copies = (expansion == EXPANSION_INNISTRAD
									  ? (rarity == MYTHIC ? 1
										 : rarity == RARE ? 1
										 : rarity == UNCOMMON ? 3
										 : 12)
									  : (rarity == MYTHIC ? 3
										 : rarity == RARE ? 14
										 : rarity == UNCOMMON ? 36
										 : 120));
						while (copies-->0)
						  add_to_csvid_choices(&choices[i], csvid);
					  }
					break;

				  case DFC_C_OR_U:
					if (rar == i)
					  {
						/* In Shadows Over Innistrad, there are 4 common dfc's and 20 uncommon ones.
						 * In Eldritch Moon, there are 4 common dfc/meld cards and 10 uncommon ones.
						 * In Kamigawa: Neon Dynasty, there are 6 common dfcs and 8 uncommon.
						 * If the normal ratio of ~3:1 common:uncommon holds, and I didn't buy enough packs of any to
						 * guess and I can't find any sources either way, then in SOI, we need 15 copies of each
						 * common; in EMN, we need 7.5 copies of each common; and in NEO, we need 4 of each common. */
						draftrarity_t rarity = (draftrarity_t)(r->rarity_in_expansion[expansion]);
						int copies = (expansion == EXPANSION_SHADOWS_OVER_INNISTRAD
									  ? (rarity == COMMON ? 15 : 1)
									  : expansion == EXPANSION_ELDRITCH_MOON
									  ? (rarity == COMMON ? 15 : 2)
									  : (rarity == COMMON ? 4 : 1));	// EXPANSION_KAMIGAWA_NEON_DYNASTY
						while (copies-->0)
						  add_to_csvid_choices(&choices[i], csvid);
					  }
					break;

				  case DFC_R_OR_M:
					if (rar == i)
					  {
						/* In Shadows Over Innistrad, there are 6 rare dfc's and 3 mythic ones.
						 * In Eldritch Moon, there are 5 rare dfc/meld cards and 2 mythic ones.  If the normal ratio
						 of ~7:1 rare:mythic holds, and I definitely didn't buy enough packs of either to guess and I
						 * can't find any sources either way, then in SOI we need 2 copies of each mythic and 7 of
						 * each rare; and in EMN we need 14 copies of each rare and 5 of each mythic. */
						draftrarity_t rarity = (draftrarity_t)(r->rarity_in_expansion[expansion]);
						int copies = (expansion == EXPANSION_SHADOWS_OVER_INNISTRAD
									  ? (rarity == RARE ? 7 : 2)
									  : (rarity == COMMON ? 14 : 5));
						while (copies-->0)
						  add_to_csvid_choices(&choices[i], csvid);
					  }
					break;

				  case CONTRAPTION:
					if (rar == i)
					  {
						/* * 5 mythic contraptions, 10 rare, 15 uncommon, 15 common.
						 * * Mythic:Rare should be in a 1:7 ratio, so 2 copies of each mythic, 7 of each rare.
						 * * (Mythic+Rare):Uncommon should be in a 1:3 ratio, so if there are 80 M+R, we need 240
						 * total uncommons, so 16 copies of each uncommon.
						 * * Uncommon:Common should be between 3:8 (this set's boosters) and 3:11 (normal boosters).
						 * For 240 uncommons, that's between 42 2/3 and 58 2/3 of each common.  Way too many cards in
						 * this slot already, so I'm going with the minimum of 43.
						 * Heck, that might even be almost right - 965 cards total, out of 968 in 8 sheets. */
						int copies;
						// This is what we previously overwrote with CONTRAPTION, but whatever.
						switch (r->rarity_in_expansion[expansion])
						  {
							case MYTHIC:	copies = 2;		break;
							case RARE:		copies = 7;		break;
							case UNCOMMON:	copies = 16;	break;
							default:		copies = 43;	break;
						  }
						while (copies-->0)
						  add_to_csvid_choices(&choices[i], csvid);
					  }
					break;

				  case ISLAND:
					if (csvid == CARD_ID_ISLAND)
					  add_to_csvid_choices(&choices[i], csvid);
					break;

				  case LAND_BASIC_OR_SNOW:
					if (rar == LAND)
					  {
						add_to_csvid_choices(&choices[i], csvid);
						if (!raw_has_subtype(csvid, SUBTYPE_SNOW))	// Ice Age had 3:1 basics:snow in land slot
						  {
							add_to_csvid_choices(&choices[i], csvid);
							add_to_csvid_choices(&choices[i], csvid);
						  }
					  }
					break;

				  case ANY_RARITY:
					add_to_csvid_choices(&choices[i], csvid);
					break;

				  case GUILDGATE:	// also commons
					if (raw_has_subtype(csvid, SUBTYPE_GATE)
						&& csvid != CARD_ID_GATEWAY_PLAZA)	// A Gate, but not a Guildgate
					  add_to_csvid_choices(&choices[i], csvid);
					break;

				  case LEGENDARY_CREATURE:
					{
					  /* Commander Legends' legendary-creature slot.
					   *
					   * I also include legendary planeswalkers since both in the set can be your commander; in
					   * Manalink, they're currently flagged TYPE_ENCHANTMENT, should eventually migrate to
					   * TYPE_PLANESWALKER, and there's no legendary enchantments in the set to worry about.
					   *
					   * There are no common legendary creatures (The Prismatic Piper is rarity S, not C), and I'm
					   * going to assume a normal distribution of 1:6.4:22.2 M:R:U for the rest.  39 mythics, 31 rare,
					   * 43 uncommon means 8.052 copies of each rare and 20.135 of each uncommon to be exact; 8 and 20
					   * gives us a 1:6.359:22.051 ratio, which is good enough for me. */
#ifndef SHANDALAR
					  int iid = get_internal_card_id_from_csv_id(csvid);
#else
					  iid_t iid = csvid.iid();
#endif
					  if ((cards_data[iid].type & (TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_PLANESWALKER))
						  && raw_has_subtype(csvid, SUBTYPE_LEGEND))
						{
						  draftrarity_t rarity = (draftrarity_t)(r->rarity_in_expansion[expansion]);
						  int copies = (rarity == MYTHIC ? 1
										: rarity == RARE ? 8
										: rarity == SPECIAL ? 0	// The Prismatic Piper.  Never appears in this slot.
										: 20);
						  while (copies-->0)
							add_to_csvid_choices(&choices[i], csvid);
						}
					}
					break;

				  case NONLEGENDARY_RARE:
				  case NONLEGENDARY_MYTHIC:
					if (rar == (i == NONLEGENDARY_RARE ? RARE : MYTHIC)
						&& !raw_has_subtype(csvid, SUBTYPE_LEGEND))
					  {
#ifndef SHANDALAR
						int iid = get_internal_card_id_from_csv_id(csvid);
#else
						iid_t iid = csvid.iid();
#endif

						/* See comments at booster_commander_legends for why I allow non-creature, non-planeswalker
						 * legendary cards in these nominally nonlegendary slots. */
						if (!(cards_data[iid].type & (TYPE_CREATURE | TYPE_ENCHANTMENT | TYPE_PLANESWALKER)))
						  add_to_csvid_choices(&choices[i], csvid);
					  }
					break;

				  case LESSON:
					if (raw_has_subtype(csvid, SUBTYPE_LESSON))
					  add_to_csvid_choices(&choices[i], csvid);
					break;

				  case COMMON_LEGENDS:
				  case UNCOMMON_LEGENDS:
					// handled special above
					break;

				  case COMMON_ARABIAN_NIGHTS:
				  case UNCOMMON_ARABIAN_NIGHTS:
				  case COMMON_ANTIQUITIES:
				  case UNCOMMON_ANTIQUITIES:
				  case COMMON_THE_DARK:
				  case UNCOMMON_THE_DARK:
				  case COMMON_FALLEN_EMPIRES:
				  case UNCOMMON_FALLEN_EMPIRES:
				  case COMMON_CHRONICLES:
				  case UNCOMMON_CHRONICLES:
				  case COMMON_HOMELANDS:
				  case UNCOMMON_HOMELANDS:
				  case COMMON_ALLIANCES:
				  case UNCOMMON_ALLIANCES:
				  case RARE_ALLIANCES:
				  case GUILDGATE_OR_SHOCKLAND:
				  case MYSTICAL_ARCHIVE:
				  case NEO_LAND:
					// handled special below
					break;
				}
		}
	}

  // Pseudo-rarities with varying numbers of copies per card, not represented in Manalink.csv.
  struct
  {
	draftrarity_t rarity;
	const count_and_card_t* counts_and_cards;
  } varying_copies[] =
	  {
		{ COMMON_ARABIAN_NIGHTS, copies_common_arabian_nights },
		{ UNCOMMON_ARABIAN_NIGHTS, copies_uncommon_arabian_nights },
		{ COMMON_ANTIQUITIES, copies_common_antiquities },
		{ UNCOMMON_ANTIQUITIES, copies_uncommon_antiquities },
		// COMMON_LEGENDS and UNCOMMON_LEGENDS are handled above
		{ COMMON_THE_DARK, copies_common_the_dark },
		{ UNCOMMON_THE_DARK, copies_uncommon_the_dark },
		{ COMMON_FALLEN_EMPIRES, copies_common_fallen_empires },
		{ UNCOMMON_FALLEN_EMPIRES, copies_uncommon_fallen_empires },
		{ COMMON_CHRONICLES, copies_common_chronicles },
		{ UNCOMMON_CHRONICLES, copies_uncommon_chronicles },
		{ COMMON_HOMELANDS, copies_common_homelands },
		{ UNCOMMON_HOMELANDS, copies_uncommon_homelands },
		{ COMMON_ALLIANCES, copies_common_alliances },
		{ UNCOMMON_ALLIANCES, copies_uncommon_alliances },
		{ RARE_ALLIANCES, copies_rare_alliances },
		{ GUILDGATE_OR_SHOCKLAND, copies_guildgate_or_shockland },
		{ MYSTICAL_ARCHIVE, copies_mystical_archive },
		{ NEO_LAND, copies_neo_land },
		{ NONE, NULL },
	  };
  for (int i = 0; varying_copies[i].counts_and_cards; ++i)
	if (choices[varying_copies[i].rarity].num >= 0)
	  for (int j = 0; varying_copies[i].counts_and_cards[j].count > 0; ++j)
		if (is_valid_card(varying_copies[i].counts_and_cards[j].csvid))
		  for (int k = 0; k < varying_copies[i].counts_and_cards[j].count; ++k)
			add_to_csvid_choices(&choices[varying_copies[i].rarity], varying_copies[i].counts_and_cards[j].csvid);

  /* If no choices for LAND (but there's slots for them), and it's a small set in the Alara, Zendikar, Innistrad,
   * Theros, Battle for Zendikar, Shadows Over Innistrad, or Kaladesh blocks, I think what happened is they got basic
   * lands from their base sets.
   *
   * Gatecrash is something of a special case of this special case; it didn't have basic lands despite being a large
   * set, per <https://magic.wizards.com/en/articles/archive/making-magic/investment-part-1-2012-09-03>.  I can find
   * no information as to whether it reused Return to Ravnica's basics or replaced the land slot with something else.
   * Dragon's Maze immediately after *did* replace the land slot (with guildgates and shocklands).  I'm going to
   * arbitrarily put basics in until I find better data somewhere. */
  if (choices[LAND].num == 0
	  && (expansion == EXPANSION_CONFLUX || expansion == EXPANSION_ALARA_REBORN
		  || expansion == EXPANSION_WORLDWAKE
		  || expansion == EXPANSION_DARK_ASCENSION
		  || expansion == EXPANSION_GATECRASH
		  || expansion == EXPANSION_BORN_OF_THE_GODS || expansion == EXPANSION_JOURNEY_INTO_NYX
		  || expansion == EXPANSION_OATH_OF_THE_GATEWATCH
		  || expansion == EXPANSION_ELDRITCH_MOON
		  || expansion == EXPANSION_AETHER_REVOLT))
	{
	  add_to_csvid_choices(&choices[LAND], CARD_ID_PLAINS);
	  add_to_csvid_choices(&choices[LAND], CARD_ID_ISLAND);
	  add_to_csvid_choices(&choices[LAND], CARD_ID_SWAMP);
	  add_to_csvid_choices(&choices[LAND], CARD_ID_MOUNTAIN);
	  add_to_csvid_choices(&choices[LAND], CARD_ID_FOREST);
	}
}

// Returns the maximum number of cards in a starter deck (if booster == 0) or booster pack (otherwise) from expansion.
int pack_size(expansion_t expansion, int booster)
{
  if (!is_valid_pack(expansion, booster))
	return 0;

  if (use_precon_jumpstart && expansion == EXPANSION_JUMPSTART)	// will fail the test below
	return booster ? 20 : 0;

  const rarity_num_t* rn = booster ? pack_contents[expansion].booster : pack_contents[expansion].starter;

  if (!booster && rn == no_starters)
	return 0;

  int sz = 0;
  for (int i = 0; rn[i].rarity != NONE; ++i)
	if (rn[i].rarity == VAL_IFELSE)
	  {
		// IFELSE include exactly one of either the rarity_num following this, or the one following that
		ASSERT(rn[i + 1].rarity != NONE);
		ASSERT(rn[i + 2].rarity != NONE);
		sz += MAX(rn[i + 1].num, rn[i + 2].num);
		i += 2;
	  }
	else
	  sz += rn[i].num;

  return sz;
}

// Only allow duplicates of basic lands and (in Ice Age only) snow-covered basic lands.
static int allow_duplicates(expansion_t expansion, csvid_t csvid)
{
  switch (CSVID_RAW(csvid))
	{
	  case CARD_ID_PLAINS:
	  case CARD_ID_ISLAND:
	  case CARD_ID_SWAMP:
	  case CARD_ID_MOUNTAIN:
	  case CARD_ID_FOREST:
		return 1;

	  case CARD_ID_SNOW_COVERED_PLAINS:
	  case CARD_ID_SNOW_COVERED_ISLAND:
	  case CARD_ID_SNOW_COVERED_SWAMP:
	  case CARD_ID_SNOW_COVERED_MOUNTAIN:
	  case CARD_ID_SNOW_COVERED_FOREST:
		return expansion == EXPANSION_ICE_AGE;

	  default:
		return 0;
	}
}

static int add_card_to_pack(csvid_t* out_csvids, int pos, const csvid_choices_t* choice, int num,
							draftrarity_t rarity, expansion_t expansion, int booster, int testing_mode)
{
  if (num <= 0)
	return 0;

  if (choice->num <= 0)
	{
	  if (testing_mode)
		fprintf(stderr, "Expansion #%d, booster=%d: no available cards of rarity %d\n",
				expansion, booster, rarity);
	  return 0;
	}

  /* There should be no duplicates except for basic lands and (in Ice Age) snow-covered lands.  (It's possible in some
   * sets - an obvious example is the guaranteed foil in master's sets, which are from a different sheets than the
   * normal cards; not to mention normal foils which we don't simulate - but as long as we can aim for
   * better-than-physically-feasible collation here, we might as well.
   *
   * We could just rechoose at random again if a given pick is a duplicate, but in the (usually unlikely) worst case,
   * that can either run for arbitrary amounts of time, or, if we give it a hard limit of tries, can produce
   * unnecessary duplicate cards.  The worst case gets a lot less unlikely if we're picking a bunch of cards from a
   * set of choices that's not a whole lot larger, though.
   *
   * So, first, we copy the cards available in choice to a local array.  As we pick each card, we check that it's not
   * a duplicate of an already-picked card (from another slot, or because there's multiple copies of a card in the
   * choosable set); if so, we remove it from the array and try again.  If not, we still remove it from the array.  If
   * no cards are left in the local array, then we've exhausted our choices for this slot; pick the remainder at
   * random from the full set of choices, and if we're testing, flag up an error. */
  csvid_choices_t local_choices;
  local_choices.num = choice->num;
  if (!(local_choices.csvids = (card_id_t*)malloc(local_choices.num * sizeof(card_id_t))))
	fatal("could not malloc %d bytes for local_choices.csvids", local_choices.num * sizeof(card_id_t));
  memcpy(local_choices.csvids, choice->csvids, local_choices.num * sizeof(card_id_t));

  int any_forced_duplicates = 0;
  for (int i = 0; i < num; ++i)
	{
	  int is_duplicate = 0;
	  int picked_idx = internal_rand(local_choices.num);
	  csvid_t csvid = local_choices.csvids[picked_idx];
	  int allow_duplicate = allow_duplicates(expansion, csvid);
	  if (!allow_duplicate)
		for (int j = 0; j < pos; ++j)
		  if (out_csvids[j] == csvid)
			{
			  is_duplicate = 1;
			  break;
			}

	  // Was this the last card in local_choices.csvids[]? Then pick the rest from choice->csvids[] instead.
	  if (local_choices.num == 1 && !allow_duplicate)
		{
		  if (!is_duplicate)
			{
			  ++i;
			  out_csvids[pos++] = csvid;
			}

		  if (i < num)
			{
			  any_forced_duplicates = 1;
			  for (; i < num; ++i)
				{
				  picked_idx = internal_rand(local_choices.num);
				  csvid = local_choices.csvids[picked_idx];
				  out_csvids[pos++] = csvid;
				}
			}
		  break;
		}
	  else
		{
		  if (!allow_duplicate)
			{
			  // remove from local_choices.csvids[]
			  local_choices.csvids[picked_idx] = local_choices.csvids[local_choices.num - 1];
			  --local_choices.num;
			}

		  if (is_duplicate)
			--i;
		  else
			out_csvids[pos++] = csvid;
		}
	}

  if (testing_mode && any_forced_duplicates)
	fprintf(stderr, "Expansion #%d, booster=%d: added duplicate cards of rarity %d\n",
			expansion, booster, rarity);

  free(local_choices.csvids);

  return num;
}

static int make_pack_precon(expansion_t expansion, csvid_t* out_csvids, int testing_mode,
							int precon_num, int sz_precon, const card_id_t* precon)
{
  int num_cards = 0, success = 1;
  for (int i = 0; i < sz_precon; ++i)
	{
	  csvid_t csvid = precon[i];
	  if (is_valid_card(csvid))
		out_csvids[num_cards++] = csvid;
	  else if (testing_mode)
		{
		  fprintf(stderr, "!is_valid_card(expansion=%d precon[%d][%d]=csvid %d \"%s\")\n",
				  expansion, precon_num, i, CSVID_RAW(csvid), cardname(csvid));
		  success = 0;
		}
	}

  return (testing_mode && !success) ? 0 : num_cards;
}

static int make_pack_normal(expansion_t expansion, int booster, csvid_t* out_csvids, int testing_mode)
{
  int success = 1;

  const rarity_num_t* rn = booster ? pack_contents[expansion].booster : pack_contents[expansion].starter;

  csvid_choices_t choices[MAX_RARITY_VAL_USED + 1];
  //[[[ initialize choices
  for (int i = 0; i <= MAX_RARITY_VAL_USED; ++i)
	{
	  choices[i].num = -1;
	  choices[i].csvids = NULL;
	}

  for (int i = 0; rn[i].rarity != NONE; ++i)
	if (rn[i].rarity == VAL_IFELSE)
	  {
		ASSERT(rn[i + 1].rarity != NONE && rn[i + 1].rarity != VAL_IFELSE);
		ASSERT(rn[i + 2].rarity != NONE && rn[i + 2].rarity != VAL_IFELSE);
	  }
	else
	  {
		ASSERT(rn[i].rarity <= MAX_RARITY_VAL_USED);
		choices[rn[i].rarity].num = 0;
	  }

  get_csvid_choices(expansion, choices);
  //]]]

  //[[[ populate out_csvids
  int num_cards = 0;
  for (int tries = testing_mode ? 100 : 100000; tries > 0; --tries)
	{
	  num_cards = 0;
	  for (int i = 0; rn[i].rarity != NONE; ++i)
		{
		  if (rn[i].rarity != VAL_IFELSE)	// a normal rarity slot
			{
			  const csvid_choices_t* choice = &choices[rn[i].rarity];
			  if (add_card_to_pack(out_csvids, num_cards, choice, rn[i].num,
								   rn[i].rarity, expansion, booster, testing_mode))
				num_cards += rn[i].num;
			}
		  else
			{
			  int numerator = LOWORD(rn[i].num);
			  int denominator = HIWORD(rn[i].num);

			  // (We already checked above that rn[i + 1] and rn[i + 2] are valid.)

			  // There's two usages of VAL_IFELSE.
			  // Usage 1: The two alternatives have different numbers.  All cards are one alternative or the other.
			  if (rn[i + 1].num != rn[i + 2].num)
				{
				  int idx = i + (numerator > internal_rand(denominator) ? 1 : 2);
				  const csvid_choices_t* choice = &choices[rn[idx].rarity];
				  if (add_card_to_pack(out_csvids, num_cards, choice, rn[idx].num,
									   rn[idx].rarity, expansion, booster, testing_mode))
					num_cards += rn[idx].num;
				}
			  else	// Usage 2: The two alternatives have the same number.  Pick between them for each card.
				for (int j = 0; j < rn[i + 1].num; ++j)
				  {
					int idx = i + (numerator > internal_rand(denominator) ? 1 : 2);

					const csvid_choices_t* choice = &choices[rn[idx].rarity];
					if (add_card_to_pack(out_csvids, num_cards, choice, 1,
										 rn[idx].rarity, expansion, booster, testing_mode))
					  num_cards += 1;
				  }
			  i += 2;
			}
		}

	  // validate pack

	  // This should be entirely redundant to the checks in add_card_to_pack()
	  for (int i = 0; i < num_cards - 1; ++i)
		if (!allow_duplicates(expansion, out_csvids[i]))
		  for (int j = i + 1; j < num_cards; ++j)
			if (out_csvids[i] == out_csvids[j])
			  {
				if (testing_mode)
				  {
					fprintf(stderr, "Expansion #%d, booster=%d: found a duplicate card late in make_pack_normal()\n",
							expansion, booster);
					success = 0;
				  }
				goto outer_continue;
			  }

	  /* In Midnight Hunt and Crimson Vow, there's an additional constraint that exactly one of the uncommon or
	   * rare/mythic slots is double-faced.  We could solve that with constraints on the slots if we had a two-entry-
	   * wide IFELSE form, and we'd have to do the equivalent if we were actually printing cards, but here it's easier
	   * to just start over. */
	  if (expansion == EXPANSION_INNISTRAD_MIDNIGHT_HUNT || expansion == EXPANSION_INNISTRAD_CRIMSON_VOW)
		{
		  int urm_dfcs = 0;
		  for (int i = 0; i < num_cards; ++i)
			{
			  const Rarities* r = get_rarity(out_csvids[i]);
			  if (r->dfc_symbol != 0xff	// a dfc
				  && r->rarity_in_expansion[expansion] >= UNCOMMON && r->rarity_in_expansion[expansion] <= MYTHIC)
				++urm_dfcs;
			}
		  if (urm_dfcs != 1)
			goto outer_continue;
		}

	  break;	// success

	outer_continue:
	  num_cards = 0;	// just in case this is the last iteration
	  continue;
	}
  //]]]

  //[[[ epilogue
  for (int i = 0; i <= MAX_RARITY_VAL_USED; ++i)
	if (choices[i].csvids != NULL)
	  free(choices[i].csvids);
  //]]]

  return (testing_mode && !success) ? 0 : num_cards;
}

static int force_jumpstart_precon_num = -1;

/* Makes a pack from expansion - a starter/tournament deck if booster is 0, else a booster pack.  out_csvids must
 * be a pointer to an array of at least pack_size(expansion, booster) csvids.  Returns the number of csvids stored.
 *
 * If out_csvids == NULL, then run in testing mode: stop trying to create a valid pack after a hundred failures
 * instead of the normal hundred thousand, and print diagnostics to stderr; but don't actually output the pack's
 * contents.  Return nonzero only if entirely successful. */
int make_pack(expansion_t expansion, int booster, csvid_t* out_csvids)
{
  if (!is_valid_pack(expansion, booster))
	return 0;

  int testing_mode = out_csvids == NULL;
  if (testing_mode)
	{
#ifndef SHANDALAR
	  int sz = pack_size(expansion, booster) * sizeof(int);
	  out_csvids = (csvid_t*)malloc(sz);
#else
	  int sz = pack_size(expansion, booster);
	  out_csvids = new(std::nothrow) csvid_t[sz];
#endif
	  if (!out_csvids)
		fatal("could not malloc %d bytes to test out_csvids", sz);
	}

  int rval;

  if (use_precon_jumpstart && expansion == EXPANSION_JUMPSTART)	// special construction
	{
	  int precon_num = force_jumpstart_precon_num >= 0 ? force_jumpstart_precon_num : internal_rand(121);
	  rval = make_pack_precon(expansion, out_csvids, testing_mode,
							  precon_num, 20, precon_jumpstart[precon_num]);
	}
  else
	rval = make_pack_normal(expansion, booster, out_csvids, testing_mode);

  if (testing_mode)
	{
#ifndef SHANDALAR
	  free(out_csvids);
#else
	  delete[] out_csvids;
#endif
	  if (!rval)
		fprintf(stderr, "Expansion #%d, booster=%d: could not create valid pack.\n", expansion, booster);
	}

  return rval;
  //]]]
}

/* Run internal tests on all pack definitions.  If run_time_test is > 0, benchmarks making that many of each kind of
 * valid pack.  Also useful for ensuring each branch of conditional pack defs has (likely) been run. */
int test_packs(int run_time_test)
{
#ifndef SHANDALAR
  // In Manalink only, prevent this from being run more than once, so it can safely be put in pregame().
  static int once = 0;
  if (once)
	return 1;
  once = 1;
#endif

  int success = 1;

  int packs_made = 0;
  int start_time = run_time_test > 0 ? time_in_ms() : 0;

  for (expansion_t expansion = (expansion_t)1; expansion <= EXPANSION_LAST; expansion = (expansion_t)(expansion + 1))
	if (pack_contents[expansion].expansion != expansion)
	  fprintf(stderr, "pack_contents[%d].expansion == %d\n", expansion, (int)(pack_contents[expansion].expansion));
	else
	  for (int booster = 0; booster <= 1; ++booster)
		{
		  int sz = pack_size(expansion, booster);
		  if (sz)
			for (int j = run_time_test > 0 ? run_time_test : 1; j > 0; --j)
			  {
				if (!make_pack(expansion, booster, NULL))
				  success = 0;
				++packs_made;
			  }
		}

  if (use_precon_jumpstart)
	{
	  for (int i = 0; i < 121; ++i)
		{
		  force_jumpstart_precon_num = i;
		  if (!make_pack(EXPANSION_JUMPSTART, 1, NULL))
			success = 0;
		  ++packs_made;
		}
	  force_jumpstart_precon_num = -1;
	}

  if (run_time_test > 0)
	{
	  int end_time = time_in_ms();
	  fprintf(stderr, "Made %d packs in %f seconds (%f seconds each).\n",
			  packs_made, (end_time - start_time) / 1000.0, ((end_time - start_time) / 1000.0) / packs_made);
	}

  fflush(stderr);

  return success;
}

/* Returns nonzero if we can create a starter deck (if booster == 0) or booster pack (otherwise) from expansion.
 * Edit this to allow a set to be selected for make_pack(), but be sure to run test_packs() to see if there's enough
 * cards for each of its slots after. */
int is_valid_pack(expansion_t expansion, int booster)
{
  if (expansion < 0 || expansion > EXPANSION_LAST)
	return 0;

  if (expansion > EXPANSION_STREETS_OF_NEW_CAPENNA_COMMANDER)	// last expansion with pack_contents[] defined above
	return 0;

  switch (expansion)
	{
#ifndef SHANDALAR
		// Sets without enough cards of at least one slot, determined empirically with test_packs().
	  case EXPANSION_UNHINGED:			// not enough commons
	  case EXPANSION_UNSTABLE:			// no mythics or contraptions at all
		return 0;
#endif

		// Sets without any work done on them specifically yet, though they may pass test_packs() due to reprints
#ifndef SHANDALAR
	  case EXPANSION_CORE_SET_2021:
	  case EXPANSION_ZENDIKAR_RISING:
	  case EXPANSION_COMMANDER_LEGENDS:
	  case EXPANSION_KALDHEIM:
	  case EXPANSION_STRIXHAVEN_SCHOOL_OF_MAGES:
	  case EXPANSION_MODERN_HORIZONS_2:
	  case EXPANSION_ADVENTURES_IN_THE_FORGOTTEN_REALMS:
	  case EXPANSION_INNISTRAD_MIDNIGHT_HUNT:
	  case EXPANSION_INNISTRAD_CRIMSON_VOW:
	  case EXPANSION_KAMIGAWA_NEON_DYNASTY:
#endif
	  case EXPANSION_STREETS_OF_NEW_CAPENNA:
		return 0;

	  default:
		break;
	}

  if (use_precon_jumpstart && expansion == EXPANSION_JUMPSTART)	// will fail the test below
	return booster == 1;

  // Sets without any cards in their booster/starter
  const rarity_num_t* rn = booster ? pack_contents[expansion].booster : pack_contents[expansion].starter;
  if (rn[0].rarity == NONE)
	return 0;

  return 1;
}

#ifndef SHANDALAR
LPCDLGTEMPLATE generate_choose_a_pack_dlg_template(void);

#  ifndef GENERATE_CHOOSE_A_PACK_DIALOG_AT_RUNTIME
LPCDLGTEMPLATE generate_choose_a_pack_dlg_template(void)
{
  // This is generated from the version in choose_a_card.cpp when GENERATE_CHOOSE_A_PACK_DIALOG_AT_RUNTIME is defined.
  static unsigned char templ[] =
	{
	  0x40,0x08,0x80,0x90,0x00,0x00,0x00,0x00, 0x08,0x00,0x00,0x00,0x00,0x00,0xba,0x00,
	  0x74,0x00,0x00,0x00,0x00,0x00,0x00,0x00, 0x0a,0x00,0x4d,0x00,0x53,0x00,0x20,0x00,
	  0x53,0x00,0x61,0x00,0x6e,0x00,0x73,0x00, 0x20,0x00,0x53,0x00,0x65,0x00,0x72,0x00,
	  0x69,0x00,0x66,0x00,0x00,0x00,0x00,0x00, 0x13,0x02,0x23,0x50,0x00,0x00,0x00,0x00,
	  0x07,0x00,0x05,0x00,0xac,0x00,0x48,0x00, 0x4d,0x04,0xff,0xff,0x85,0x00,0x00,0x00,
	  0x00,0x00,0x00,0x00,0x13,0x02,0x23,0x50, 0x00,0x00,0x00,0x00,0x07,0x00,0x14,0x00,
	  0xac,0x00,0x48,0x00,0x4e,0x04,0xff,0xff, 0x85,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
	  0x13,0x02,0x23,0x50,0x00,0x00,0x00,0x00, 0x07,0x00,0x23,0x00,0xac,0x00,0x48,0x00,
	  0x4f,0x04,0xff,0xff,0x85,0x00,0x00,0x00, 0x00,0x00,0x00,0x00,0x13,0x02,0x23,0x50,
	  0x00,0x00,0x00,0x00,0x07,0x00,0x32,0x00, 0xac,0x00,0x48,0x00,0x50,0x04,0xff,0xff,
	  0x85,0x00,0x00,0x00,0x00,0x00,0x00,0x00, 0x13,0x02,0x23,0x50,0x00,0x00,0x00,0x00,
	  0x07,0x00,0x41,0x00,0xac,0x00,0x48,0x00, 0x51,0x04,0xff,0xff,0x85,0x00,0x00,0x00,
	  0x00,0x00,0x00,0x00,0x13,0x02,0x23,0x50, 0x00,0x00,0x00,0x00,0x07,0x00,0x50,0x00,
	  0xac,0x00,0x48,0x00,0x52,0x04,0xff,0xff, 0x85,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
	  0x0b,0x00,0x01,0x50,0x00,0x00,0x00,0x00, 0x26,0x00,0x5f,0x00,0x32,0x00,0x0e,0x00,
	  0x01,0x00,0xff,0xff,0x80,0x00,0x4f,0x00, 0x4b,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
	  0x0b,0x00,0x01,0x50,0x00,0x00,0x00,0x00, 0x63,0x00,0x5f,0x00,0x32,0x00,0x0e,0x00,
	  0x02,0x00,0xff,0xff,0x80,0x00,0x43,0x00, 0x61,0x00,0x6e,0x00,0x63,0x00,0x65,0x00,
	  0x6c,0x00,0x00,0x00,0x00,0x00,
	};
  return (LPCDLGTEMPLATE)templ;
}
#  endif

#define MAX_PACKS_PER_DIALOG	6	// must match highest DDL index

enum ChooseAPackCtl
{
  CTL_DDL1			= 1101,
  CTL_DDL2			= 1102,
  CTL_DDL3			= 1103,
  CTL_DDL4			= 1104,
  CTL_DDL5			= 1105,
  CTL_DDL6			= 1106,

  CTL_OK			= 1,
  CTL_CANCEL		= 2,
};

typedef struct choose_a_pack_args_t
{
  int num_packs;
  int allow_boosters;
  int allow_starters;
  int allow_cancel;
  struct { expansion_t expansion; int booster; } results[MAX_PACKS_PER_DIALOG];
} choose_a_pack_args_t;

#define EXPANSION_MASK		0xFFFF
#define STARTER_MASK	0x10000

static INT_PTR __stdcall
dlgproc_choose_a_pack(HWND hwnd, UINT msg, WPARAM wparam, LPARAM lparam)
{
  static HGDIOBJ winbk_questn = NULL;
  static const char** expansion_names = NULL;
  static HBRUSH brush = NULL;
  static HPEN pen1 = NULL;
  static HPEN pen2 = NULL;
  static choose_a_pack_args_t* args;

  switch (msg)
	{
	  case WM_QUERYNEWPALETTE:
	  case WM_PALETTEISCHANGING:
	  case WM_PALETTECHANGED:
		return handle_button_palette_message(hwnd, msg, (HWND)wparam, lparam);

	  case WM_LBUTTONDOWN:
		{
		  SendMessage(hwnd, WM_SYSCOMMAND, SC_MOVE | 2, 0);
		  return 0;
		}

	  case WM_INITDIALOG:
		{
		  char path[279];
		  sprintf(path, "%s\\WINBK_QuestN.pic", global_duelart_path);
		  winbk_questn = load_pic(path);
		}
		brush = CreateSolidBrush(0x100001c);
		pen1 = CreatePen(0, 0, 0x1000072);
		pen2 = CreatePen(0, 0, 0x10000ca);

		SetDlgItemTextA(hwnd, 1, str_OK);
		SetDlgItemTextA(hwnd, 2, str_Cancel);

		args = (choose_a_pack_args_t*)lparam;
		args->num_packs = CLAMP(args->num_packs, 1, MAX_PACKS_PER_DIALOG);
		if (!args->allow_cancel)
		  ShowWindow(GetDlgItem(hwnd, CTL_CANCEL), SW_HIDE);

		// populate ddls
		for (int i = args->num_packs; i < MAX_PACKS_PER_DIALOG; ++i)
		  ShowWindow(GetDlgItem(hwnd, CTL_DDL1 + i), SW_HIDE);

		int num_textlines;
		expansion_names = load_text_nocopy_from_file("Menus.txt", "EXPANSIONNAMES", &num_textlines);
		for (int exp = 1; expansion_names && exp <= EXPANSION_LAST && (exp + 7) < num_textlines; ++exp)
		  {
			char buf[300];

			if (args->allow_boosters && is_valid_pack((expansion_t)exp, 1))
			  {
				sprintf(buf, "%s (%s%d cards)",
						expansion_names[exp + 7],
						/* horrible hack - say upfront that the land card in these four expansions is sometimes
						 * replaced with a dfc checklist card, which we don't include (but still remove the land) */
						((exp == EXPANSION_INNISTRAD || exp == EXPANSION_DARK_ASCENSION
						  || exp == EXPANSION_SHADOWS_OVER_INNISTRAD || exp == EXPANSION_ELDRITCH_MOON)
						 ? "14-" : ""),
						pack_size(exp, 1));
				for (int i = 0; i < args->num_packs; ++i)
				  {
					LRESULT lr = SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_ADDSTRING, 0, (LPARAM)buf);
					if (lr != CB_ERR && lr != CB_ERRSPACE)
					  SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_SETITEMDATA, lr, (exp & EXPANSION_MASK));
				  }
			  }

			if (args->allow_starters && is_valid_pack((expansion_t)exp, 0))
			  {
				sprintf(buf, "%s %s deck (%d cards)",
						expansion_names[exp + 7],
						exp < EXPANSION_URZAS_DESTINY ? "starter" : "tournament",
						pack_size(exp, 0));
				for (int i = 0; i < args->num_packs; ++i)
				  {
					LRESULT lr = SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_ADDSTRING, 0, (LPARAM)buf);
					if (lr != CB_ERR && lr != CB_ERRSPACE)
					  SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_SETITEMDATA, lr,
										 STARTER_MASK | (exp & EXPANSION_MASK));
				  }
			  }
		  }

		for (int i = 0; i < args->num_packs; ++i)
		  SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_SETCURSEL, 0, 0);	// so we don't start with an invalid item
		SetFocus(GetDlgItem(hwnd, CTL_DDL1));
		return 0;

	  case WM_COMMAND:
		;LRESULT lr;
		switch (LOWORD(wparam))
		  {
			case CTL_CANCEL:
			  if (!args->allow_cancel)
				return 0;
			  // else fall through
			case CTL_OK:
			  for (int i = 0; i < MAX_PACKS_PER_DIALOG; ++i)
				{
				  args->results[i].expansion = (expansion_t)0;
				  args->results[i].booster = 0;
				}

			  for (int i = 0; i < args->num_packs; ++i)
				{
				  lr = LOWORD(wparam) == CTL_OK ? SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_GETCURSEL, 0, 0) : CB_ERR;
				  if (lr != CB_ERR)
					{
					  lr = SendDlgItemMessage(hwnd, CTL_DDL1 + i, CB_GETITEMDATA, lr, 0);
					  if (lr != CB_ERR)
						{
						  args->results[i].expansion = (expansion_t)(lr & EXPANSION_MASK);
						  args->results[i].booster = (lr & STARTER_MASK) ? 0 : 1;
						}
					}
				}

			  if (winbk_questn)
				{
				  DeleteObject(winbk_questn);
				  winbk_questn = NULL;
				}
			  if (brush)
				{
				  DeleteObject(brush);
				  brush = NULL;
				}
			  if (pen1)
				{
				  DeleteObject(pen1);
				  pen1 = NULL;
				}
			  if (pen2)
				{
				  DeleteObject(pen2);
				  pen2 = NULL;
				}
			  EndDialog(hwnd, LOWORD(wparam) == CTL_OK ? 1 : 0);
			  break;
		  }
		return 0;

	  case WM_DRAWITEM:
		{
		  DRAWITEMSTRUCT* dis = (DRAWITEMSTRUCT*)lparam;
		  switch (wparam)
			{
			  case CTL_OK:
			  case CTL_CANCEL:
				;COLORREF color = GetFocus() == dis->hwndItem ? 0x10000bf : 0x100009a;
#define draw_std_button draw_owner_draw_button_centered
				draw_std_button(dis, brush, pen1, pen2, color, 0);
				return 1;

			  case CTL_DDL1:
			  case CTL_DDL2:
			  case CTL_DDL3:
			  case CTL_DDL4:
			  case CTL_DDL5:
			  case CTL_DDL6:
				{
				  if (dis->itemID == (unsigned)(-1))
					break;

				  expansion_t expansion = (expansion_t)(dis->itemData & EXPANSION_MASK);

				  COLORREF old_fg = SetTextColor(dis->hDC, GetSysColor(COLOR_WINDOWTEXT));
				  COLORREF old_bk = SetBkColor(dis->hDC, GetSysColor(COLOR_WINDOW));

				  TEXTMETRIC tm;
				  GetTextMetrics(dis->hDC, &tm);
				  int hgt = dis->rcItem.bottom - dis->rcItem.top;
				  int y = (dis->rcItem.top + dis->rcItem.bottom - tm.tmHeight) / 2;

				  {
					char buf[300];
					SendMessage(dis->hwndItem, CB_GETLBTEXT, dis->itemID, (LPARAM)buf);
					ExtTextOut(dis->hDC, 2 * hgt + 4, y, ETO_CLIPPED | ETO_OPAQUE, &dis->rcItem,
							   buf, strlen(buf), NULL);
				  }

				  SetTextColor(dis->hDC, old_fg);
				  SetBkColor(dis->hDC, old_bk);

				  RECT r;
				  r.top = dis->rcItem.top;
				  r.bottom = dis->rcItem.bottom;
				  r.left = dis->rcItem.left;
				  r.right = r.left + 2 * hgt;
				  FillRect(dis->hDC, &r, GetSysColorBrush(COLOR_WINDOW));
				  blt_expansion_symbol(dis->hDC, &r, expansion,
									   (dis->itemState & (ODS_FOCUS | ODS_SELECTED)) ? (rarity_t)MYTHIC : (rarity_t)COMMON,
									   -1);

				  if (dis->itemState & (ODS_FOCUS | ODS_SELECTED))
					DrawFocusRect(dis->hDC, &dis->rcItem);

				  return 1;
				}
			}
		  return 0;
		}

	  case WM_ERASEBKGND:
		{
		  if (!winbk_questn)
			return 0;
		  ApplyCardArtPaletteToDc((HDC)wparam);
		  RECT rect;
		  GetClientRect(hwnd, &rect);
		  EnterCriticalSection(&g_card_render_lock);
		  int savedc = SaveDC(g_shared_offscreen_dc);
		  if (winbk_questn)
			DrawBitmapToRect(g_shared_offscreen_dc, &rect, winbk_questn);
		  else
			FillRect(g_shared_offscreen_dc, &rect, GetStockObject(GRAY_BRUSH));
		  RestoreDC(g_shared_offscreen_dc, savedc);
		  GetClientRect(hwnd, &rect);
		  BitBlt((HDC)wparam, 0, 0, rect.right, rect.bottom, g_shared_offscreen_dc, 0, 0, SRCCOPY);
		  LeaveCriticalSection(&g_card_render_lock);
		  return 1;
		}

	  default:
		return 0;
	}
}

/* Pick num_packs booster packs or starter decks.  expansions must be an array at least num_packs long; so must
 * is_booster if non-NULL.  Returns 0 on cancel. */
int choose_packs(int num_packs, pack_flags_t flags, expansion_t* expansions, int* is_booster)
{
  num_packs = CLAMP(num_packs, 1, MAX_PACKS_PER_DIALOG);

  static int idx = -1;
  ++idx;

  choose_a_pack_args_t args;
  args.num_packs = num_packs;
  args.allow_boosters = flags & PACK_ALLOW_BOOSTER;
  args.allow_starters = flags & PACK_ALLOW_STARTER;
  args.allow_cancel = flags & PACK_ALLOW_CANCEL;
  for (int i = 0; i < MAX_PACKS_PER_DIALOG; ++i)
	{
	  args.results[i].expansion = (expansion_t)0;
	  args.results[i].booster = 0;
	}

  if (DialogBoxIndirectParamA(g_app_instance, generate_choose_a_pack_dlg_template(), g_duel_window_hwnd,
							 dlgproc_choose_a_pack, (LPARAM)(&args)))
	{
	  for (int i = 0; i < num_packs; ++i)
		{
		  expansions[i] = args.results[i].expansion;
		  if (is_booster)
			is_booster[i] = args.results[i].booster;
		}
	  return 1;
	}
  else
	return 0;
}

void announce_expansion_choice(int player, int card, expansion_t expansion)
{
  if (ai_is_speculating != 1 && player != HUMAN){
	int num_textlines;
	const char** expansion_names = load_text_nocopy_from_file("Menus.txt", "EXPANSIONNAMES",
															  &num_textlines);
	if (num_textlines >= (signed int)expansion + 7){
	  DIALOG(player, card, EVENT_ACTIVATE, DLG_MSG(expansion_names[expansion + 7]));
	}
  }
}
#endif
