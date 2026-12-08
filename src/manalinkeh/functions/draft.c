// -*- c-basic-offset: 2 -*-
#include <errno.h>

#include "manalink.h"

#define MAX_PACKS	6

static int
isvowel(char c)
{
  switch (c)
	{
	  case 'a': case 'e': case 'i': case 'o': case 'u':
	  case 'A': case 'E': case 'I': case 'O': case 'U':
		return 1;
	  default:
		return 0;
	}
}

static int
any_left_in_packs(int** packs, int num_opponents)
{
  // Return nonzero if any of *packs[num_opponents + 1] has any cards left.
  for (int i = 0; i <= num_opponents; ++i)
	if (packs[i][0] >= 0)
	  return 1;
  return 0;
}

static void
pick_card(int* picks, int* pack, int selected)
{
  // add to picks
  for (int i = 0;; ++i)
	if (picks[i] < 0)
	  {
		picks[i] = pack[selected];
		break;
	  }

  // remove from pack
  for (int i = selected;; ++i)
	if ((pack[i] = pack[i + 1]) < 0)
	  break;
}

static void
pick_human_card(int* picks, int* pack, expansion_t expansion)
{
  int selected = -1;
  do {
	if (picks[0] >= 0)
	  {
		selected = show_deck_force_expansion(HUMAN, pack, 500, "Draft a card", 0, "View prev", expansion);
		if (selected < 0)
		  show_deck(HUMAN, picks, 500, "Drafted so far", 0, str_OK);
	  }
	else
	  selected = show_deck_force_expansion(HUMAN, pack, 500, "Draft a card", 1, "", expansion);
  } while (selected < 0);

  pick_card(picks, pack, selected);
}

static void
pick_ai_card(int* picks, int* pack, color_test_t* drafted_colors, int oppnum)
{
  // base logic from previous cards/draft.c:get_best_card_in_pack()

  int max_score = -1;
  int best_card = -1;

  int max_score_backup = -1;
  int best_card_backup = 0;

  int num_drafted_colors = num_bits_set(*drafted_colors);

  for (int i = 0; pack[i] >= 0; ++i)
	{
	  int iid = pack[i];
	  const card_data_t* cd = &cards_data[iid];

	  int score = cards_ptr[cd->id]->ai_base_value + internal_rand(10);
	  if (score > max_score_backup)
		{
		  max_score_backup = score;
		  best_card_backup = i;
		}

	  if (score <= max_score)
		continue;

	  /* Mana-producing artifacts and lands have their produced colors set in cd->color (in addition to the canonical
	   * card_ptr_t::mana_mana_source_colors); otherwise, it's really the card's colors. */
	  color_test_t color = cd->color & COLOR_TEST_ANY_COLORED;
	  int num_card_colors = num_bits_set(cd->color & COLOR_TEST_ANY_COLORED);

	  // If this card is multicolored and we do not have both colors set, skip it
	  if (num_card_colors >= 2 && num_drafted_colors < 2)
		continue;

	  /* Artifacts/lands: take it if it's either colorless, 5-colored, or entirely within our already-picked colors.
	   * Never accept one of the five original basics. */
	  if ((cd->type & (TYPE_ARTIFACT | TYPE_LAND))
		  && (num_card_colors == 0
			  || num_card_colors == 5
			  || !(color & ~*drafted_colors))
		  && !(cd->id == CARD_ID_PLAINS
			   || cd->id == CARD_ID_ISLAND
			   || cd->id == CARD_ID_SWAMP
			   || cd->id == CARD_ID_MOUNTAIN
			   || cd->id == CARD_ID_FOREST))
		best_card = i;
	  // If at least two colors already picked, take it if it's entirely within them
	  else if (num_drafted_colors >= 2)
		{
		  if (!(color & ~*drafted_colors))
			best_card = i;
		}
	  // If one color picked, take it if it wouldn't put us at three or more
	  else if (num_drafted_colors == 1)
		{
		  if (num_bits_set(color | *drafted_colors) < 3)
			best_card = i;
		}
	  else	// no colors picked yet, so accept the card
		best_card = i;

	  if (best_card == i)
		max_score = score;
	}

  // If we found a card, great.  Otherwise take the best remaining card.
  if (best_card == -1)
	best_card = best_card_backup;

  // Set drafted_colors, unless it would take us above 2, or the card was one of the five original basics
  const card_data_t* cd = &cards_data[pack[best_card]];
  if (num_bits_set((cd->color & COLOR_TEST_ANY_COLORED) | *drafted_colors) <= 2
	  && !(cd->id == CARD_ID_PLAINS
		   || cd->id == CARD_ID_ISLAND
		   || cd->id == CARD_ID_SWAMP
		   || cd->id == CARD_ID_MOUNTAIN
		   || cd->id == CARD_ID_FOREST))
	*drafted_colors |= (cd->color & COLOR_TEST_ANY_COLORED);

  pick_card(picks, pack, best_card);
}

static void
make_ai_deck(int* iids /*in,out*/, int iids_size, color_test_t drafted_colors, int oppnum)
{
  target_t deck[iids_size];	// player = score, card = iid
  memset(deck, -1, iids_size * sizeof(target_t));
  int num_in_deck = 0;

  // Rate picks.
  for (int i = 0; iids[i] >= 0; ++i)
	{
	  const card_data_t* cd = &cards_data[iids[i]];
	  int score = cards_ptr[cd->id]->ai_base_value;
	  if (cd->id == CARD_ID_PLAINS
		  || cd->id == CARD_ID_ISLAND
		  || cd->id == CARD_ID_SWAMP
		  || cd->id == CARD_ID_MOUNTAIN
		  || cd->id == CARD_ID_FOREST)
		score -= 100;	// never pick these; we'll add in basics later

	  /* As in pick_ai_card, when this isn't set to the mana_colors of a mana-producing land or artifact, we use it as
	   * a usually-but-not-always-correct proxy for colors in mana cost. */
	  color_test_t color = cd->color & COLOR_TEST_ANY_COLORED;

	  if (cd->type & (TYPE_ARTIFACT | TYPE_LAND))
		{
		  if (cd->extra_ability & EA_MANA_SOURCE)
			{
			  /* If it produces both our colors, +64.  If it produces one, +25.  If it produces mana but not in our
			   * colors, just +4, and hope - if it's a land - it does something else useful. */
			  int matching_colors = 2 + 3 * num_bits_set(cd->color & drafted_colors);
			  score += matching_colors * matching_colors;
			}
		  else if (cd->type & TYPE_ARTIFACT)	// same logic as below
			{
			  if (color & ~drafted_colors)
				score -= 50;	// outside of our colors - we really, really don't want it
			  else if ((color & drafted_colors) == drafted_colors)
				score += 10;	// in both our colors - we really want it
			}
		}
	  else if (color & ~drafted_colors)
		score -= 50;	// outside of our colors - we really, really don't want it
	  else if ((color & drafted_colors) == drafted_colors)
		score += 10;	// in both our colors - we really want it

	  deck[num_in_deck].player = score;
	  deck[num_in_deck++].card = iids[i];
	}

  descending_qsort_on_player(num_in_deck, deck);

  // Pick the best cards in order, until we have 23 nonlands.
  memset(iids, -1, iids_size * sizeof(int));
  int num_in_iids = 0, num_nonland_in_iids = 0;
  for (int i = 0; i < num_in_deck && num_nonland_in_iids < 23; ++i)
	{
	  ASSERT(num_in_iids < iids_size - 1);
	  iids[num_in_iids++] = deck[i].card;
	  if (!(cards_data[deck[i].card].type & TYPE_LAND))
		++num_nonland_in_iids;
	}

  // Add enough basics that we have 40 cards.
  int basics[5];
  int num_basics = 0;
  if (drafted_colors & COLOR_TEST_BLACK)
	basics[num_basics++] = get_internal_card_id_from_csv_id(CARD_ID_SWAMP);
  if (drafted_colors & COLOR_TEST_BLUE)
	basics[num_basics++] = get_internal_card_id_from_csv_id(CARD_ID_ISLAND);
  if (drafted_colors & COLOR_TEST_RED)
	basics[num_basics++] = get_internal_card_id_from_csv_id(CARD_ID_MOUNTAIN);
  if (drafted_colors & COLOR_TEST_GREEN)
	basics[num_basics++] = get_internal_card_id_from_csv_id(CARD_ID_FOREST);
  if ((drafted_colors & COLOR_TEST_WHITE) || num_basics == 0)
	basics[num_basics++] = get_internal_card_id_from_csv_id(CARD_ID_PLAINS);

  int basicidx = 0;
  for (int i = num_in_iids; i < 40; ++i)
	{
	  iids[num_in_iids++] = basics[basicidx];
	  basicidx = (basicidx + 1) % num_basics;
	}
  ASSERT(num_in_iids < iids_size - 1);
  iids[num_in_iids++] = -1;
}

static void
write_deck_file(const char* deckname, int* iids, int num_packs, expansion_t* exps, int* is_booster)
{
  char path[500];
  set_global_base_directory(path);
  int l = strlen(path);
  snprintf(path + l, 500 - l, "\\PlayDeck\\%s.dck", deckname);

  FILE* f = fopen(path, "w");
  if (!f)
	fatal("Couldn't open \"%s\" for writing: %s", path, strerror(errno));

  const char** expnames = load_text_nocopy_from_file("Menus.txt", "EXPANSIONNAMES", NULL);

  fprintf(f, ";%s\n;Draft deck\n;\n;\n;%s\n;1\n;4th Edition\n;Drafted from %d pack%s",
		  deckname, localtime_date(), num_packs, num_packs == 1 ? "" : "s");

  for (int packnum = 0; packnum < num_packs; ++packnum)
	fprintf(f, "%c %s %s",
			packnum == 0 ? ':' : ',',
			expnames[exps[packnum] + 7],
			is_booster[packnum] ? "booster" : "starter");

  fprintf(f, "\n\n");
  for (int i = 0; iids[i] >= 0; ++i)
	{
	  int csvid = cards_data[iids[i]].id;
	  fprintf(f, ".%d\t1\t%s\n", csvid, cards_ptr[csvid]->full_name);
	}

  fclose(f);
}

int
card_draft(int player, int card, event_t event)
{
  if (ai_is_speculating == 1)
	return 0;

  if (!(trigger_condition == TRIGGER_UPKEEP && affect_me(player, card) && reason_for_trigger_controller == player))
	return 0;

  if (event == EVENT_TRIGGER)
	{
	  event_result |= RESOLVE_TRIGGER_MANDATORY;
	  return 0;
	}

  if (event != EVENT_RESOLVE_TRIGGER)
	return 0;

 back_to_opponents:
  ;int num_opponents;
  do {
	num_opponents = choose_a_number(HUMAN, "How many opponents?", 8);
  } while (num_opponents < 0);

 back_to_num_sets:
  ;int num_packs;
  do {
	num_packs = choose_a_number(HUMAN, "How many packs?", 6);
	if (num_packs < 0)
	  goto back_to_opponents;
  } while (num_packs < 1 || num_packs > MAX_PACKS);

  expansion_t exps[MAX_PACKS];
  int is_booster[MAX_PACKS];
  if (!choose_packs(num_packs, PACK_ALLOW_BOOSTER | PACK_ALLOW_STARTER | PACK_ALLOW_CANCEL, exps, is_booster))
	goto back_to_num_sets;

  int total_cards = 0;
  for (int packnum = 0; packnum < num_packs; ++packnum)
	total_cards += pack_size(exps[packnum], is_booster[packnum]);

  int* picks[num_opponents + 1];
  for (int plr = 0; plr <= num_opponents; ++plr)
	if (!(picks[plr] = malloc((41 + total_cards) * sizeof(int))))	// worst case: total_cards==0, 40 basics, -1 term
	  fatal("could not malloc %d bytes for picks[%d]", (41 + total_cards) * sizeof(int), plr);
	else
	  memset(picks[plr], -1, (41 + total_cards) * sizeof(int));

  color_test_t colors[num_opponents + 1];
  memset(colors, 0, (num_opponents + 1) * sizeof(color_test_t));
  for (int packnum = 0; packnum < num_packs; ++packnum)
	{
	  int* packs[num_opponents + 1];

	  int max_in_pack = pack_size(exps[packnum], is_booster[packnum]);
	  for (int plr = 0; plr <= num_opponents; ++plr)
		{
		  csvid_t csvids[max_in_pack];
		  // Beware, num might vary between packs even in the same expansion
		  int num = make_pack(exps[packnum], is_booster[packnum], csvids);
		  if (num <= 0)
			{
			  const char** names = load_text_nocopy_from_file("Menus.txt", "EXPANSIONNAMES", NULL);
			  char buf[600];
			  snprintf(buf, 600, "Could not create %s %s %s",
					   isvowel(names[exps[packnum]][0]) ? "an" : "a",
					   names[exps[packnum] + 7],
					   is_booster[packnum] ? "booster pack" : "starter deck");
			  buf[599] = '\0';
			  do_dialog(HUMAN, player, card, -1, -1, buf, 0);
			  lose_the_game(HUMAN);
			}

		  if (!(packs[plr] = malloc((num + 1) * sizeof(int))))
			fatal("could not malloc %d bytes for packs[%d]", (num + 1) * sizeof(int), plr);

		  for (int crd = 0; crd < num; ++crd)
			packs[plr][crd] = get_internal_card_id_from_csv_id(csvids[crd]);

		  packs[plr][num] = -1;
		}

	  while (any_left_in_packs(packs, num_opponents))
		{
		  if (packs[0][0] >= 0)	// Any cards left in this pack?  (There are in at least one pack.)
			pick_human_card(picks[0], packs[0], exps[packnum]);

		  for (int draft_opponent = 1; draft_opponent <= num_opponents; ++draft_opponent)
			if (packs[draft_opponent][0] >= 0)
			  pick_ai_card(picks[draft_opponent], packs[draft_opponent], &colors[draft_opponent], draft_opponent);

		  // rotate packs
		  if (num_opponents > 0)
			{
			  int* pack0 = packs[0];

			  for (int plr = 0; plr < num_opponents; ++plr)
				packs[plr] = packs[plr + 1];

			  packs[num_opponents] = pack0;
			}
		}

	  if (packnum < num_packs - 1)
		show_deck(HUMAN, picks[0], 500, "Drafted so far", 0, str_OK);

	  for (int plr = 0; plr <= num_opponents; ++plr)
		free(packs[plr]);
	}

  write_deck_file("Draft - Human", picks[0], num_packs, exps, is_booster);

  for (int draft_opponent = 1; draft_opponent <= num_opponents; ++draft_opponent)
	{
	  make_ai_deck(picks[draft_opponent], 41 + total_cards, colors[draft_opponent], draft_opponent);

	  char buf[50];
	  sprintf(buf, "Draft Opponent %d", draft_opponent);
	  write_deck_file(buf, picks[draft_opponent], num_packs, exps, is_booster);
	}

  for (int plr = 0; plr <= num_opponents; ++plr)
	free(picks[plr]);

  lose_the_game(AI);

  return 0;
}
