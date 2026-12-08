#include "manalink.h"

// GLOBALS:
typedef enum
{
  RXDY_NONE,
  RXDY_SHOW_TOTAL,		// Show the total of all rolled dice, if x >= 2.
  RXDY_SHOW_DIFFERENCE	// Show the difference of the first two rolled dice, if x >= 2.
} RollXDY;

/* Rolls x y-sided dice and adds plus, returns the total.  x and y must be >= 1.  natural_result gets the natural roll
 * of one of them if not NULL.  first2[0] and first2[1] get the final results of the first two if not NULL. */
static int roll_xdy(int player, int src_player, int src_card, int tgt_player, int tgt_card,
					int x, int y,
					int* natural_result, int plus,
					int* first2, RollXDY show_math)
{
  int i;
  ASSERT(x >= 1 && y >= 1);

  char buf[1500];
  const char* prompt = ai_is_speculating ? "r" : buf;
  int pos = 0;

  int adj_num_to_roll = x + roll_extra_dice[player];
  ASSERT(adj_num_to_roll >= 1);
  int rolls[adj_num_to_roll];

  if (adj_num_to_roll == 1)
    {
      rolls[0] = network_rand(player, y) + 1;

      if (ai_is_speculating != 1)
		pos = sprintf(buf, "%s roll%s a d%d...\n%d",
					  player == HUMAN ? "You" : opponent_name,
					  player == HUMAN ? "" : "s",
					  y,
					  rolls[0]);
    }
  else
    {
      if (ai_is_speculating != 1)
		pos = sprintf(buf, "%s roll%s %dd%d...\n",
					  player == HUMAN ? "You" : opponent_name,
					  player == HUMAN ? "" : "s",
					  adj_num_to_roll,
					  y);

      for (i = 0; i < adj_num_to_roll; ++i)
		{
		  rolls[i] = network_rand(player, y) + 1;
		  if (ai_is_speculating != 1)
			pos += sprintf(&buf[pos], "%s%d", i == 0 ? "" : " ", rolls[i]);
		}

	  if (roll_extra_dice[player] > 0)
		{
		  descending_qsort(adj_num_to_roll, rolls);

		  if (x == 1)
			pos += sprintf(&buf[pos], "\nignoring all but the highest...\n%d", rolls[0]);
		  else
			{
			  pos += sprintf(&buf[pos], "\nignoring all but the highest %d...\n", x);
			  if (ai_is_speculating != 1)
				for (i = 0; i < x; ++i)
				  pos += sprintf(&buf[pos], "%s%d", i == 0 ? "" : " ", rolls[i]);
			}
		}
    }

  if (natural_result)
    *natural_result = rolls[0];

  plus += add_to_die_rolls[player];

  if (plus)
    {
      if (ai_is_speculating != 1)
		pos += sprintf(&buf[pos], "\n%s %s%s %d%s...\n",
					   player == HUMAN ? "You" : opponent_name,
					   plus > 0 ? "add" : "subtract",
					   player == HUMAN ? "" : "s",
					   abs(plus),
					   x >= 2 ? " to each" : "");

      for (i = 0; i < x; ++i)
		{
		  rolls[i] += plus;
		  if (ai_is_speculating != 1)
			pos += sprintf(&buf[pos], "%s%d", i == 0 ? "" : " ", rolls[i]);
		}
    }

  int tot = 0;
  int ten_or_more = 0;
  for (i = 0; i < x; ++i)
    {
      tot += rolls[i];
      if (rolls[i] >= 10)
		ten_or_more = 1;
    }

  if (ai_is_speculating != 1 && x >= 2)
    {
      if (show_math == RXDY_SHOW_TOTAL)
		pos += sprintf(&buf[pos], "\ntotalling %d.", tot);
      if (show_math == RXDY_SHOW_DIFFERENCE)
		pos += sprintf(&buf[pos], "\nThe difference is %d.", abs(rolls[0] - rolls[1]));
    }

  if (ai_is_speculating != 1)
	{
	  play_sound_effect(WAV_DICE);
	  sprintf(&buf[pos], "\n");
	  raw_do_dialog(src_player, src_card, tgt_player, tgt_card, prompt, player == 0);
	}

  /* Ruling from Song of Inspiration (but not Barbarian Class or Pixie Guide, or even plenty of other dice-rolling
   * cards, thanks):
   *
   * 7/23/2021: Some abilities, like that of Pixie Guide and Barbarian Class, replace rolling a die with rolling extra
   * dice and ignoring the lowest roll. The ignored rolls are not considered for the effect that instructed you to
   * roll a die, and do not cause abilities to trigger. For all intents and purposes, once you determine which dice
   * count, any extra dice were never rolled. */

#if 0
#  error "I imagine you folks will have to send out at least four different triggers here instead."
  for (i = 0; i < x - 1; ++i)
	dispatch_event_with_attacker_and_initial_event_result(player, y, EVENT_ROLL_DIE, 0,
														  ((rolls[i] - plus == y ? DICE_NATURAL_MAX : DICE_0)
														   | (rolls[i] - plus == 20 ? DICE_NATURAL_20 : DICE_0)),
														  rolls[i]);
  dispatch_event_with_attacker_and_initial_event_result(player, y, EVENT_ROLL_DIE, 0,
														(DICE_ONE_OR_MORE
														 | (rolls[x - 1] - plus == y ? DICE_NATURAL_MAX : DICE_0)
														 | (rolls[x - 1] - plus == 20 ? DICE_NATURAL_20 : DICE_0)
														 | (ten_or_more ? DICE_10_OR_HIGHER : DICE_0)),
														rolls[x - 1]);
#else
  (void)ten_or_more;	// suppress unused warning
#endif

  if (first2)
    {
      first2[0] = rolls[0];
      first2[1] = x >= 2 ? rolls[1] : 0;
    }

  return tot;
}

// roll d4 and return the result.
int roll_d4t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 4, NULL, 0, NULL, RXDY_NONE);
}

// roll d6 and return the result.
int roll_d6t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 6, NULL, 0, NULL, RXDY_NONE);
}

// roll d8 and return the result.
int roll_d8t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 8, NULL, 0, NULL, RXDY_NONE);
}

// roll d10 and return the result.
int roll_d10t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 10, NULL, 0, NULL, RXDY_NONE);
}

// roll d12 and return the result.
int roll_d12t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 12, NULL, 0, NULL, RXDY_NONE);
}

// roll d20 and return the result.
int roll_d20t(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 20, NULL, 0, NULL, RXDY_NONE);
}

// roll d20, add plus, and return the result.
int roll_d20t_plus(int player, int plus, int src_player, int src_card, int tgt_player, int tgt_card)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 20, NULL, plus, NULL, RXDY_NONE);
}

// roll d20, return the result, and return the natural result in natural_result.
int roll_d20t_nat(int player, int src_player, int src_card, int tgt_player, int tgt_card, int* natural_result)
{
  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 1, 20, natural_result, 0, NULL, RXDY_NONE);
}

// roll 2d6 and return the results in r1 and r2.
void roll_2d6t(int player, int src_player, int src_card, int tgt_player, int tgt_card, int* r1, int* r2)
{
  int first2[2];
  roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 2, 6, NULL, 0, first2, RXDY_NONE);
  *r1 = first2[0];
  *r2 = first2[1];
}

// roll 2d6 and return their difference.
int roll_2d6t_difference(int player, int src_player, int src_card, int tgt_player, int tgt_card)
{
  int first2[2];
  roll_xdy(player, src_player, src_card, tgt_player, tgt_card, 2, 6, NULL, 0, first2, RXDY_SHOW_DIFFERENCE);
  return abs(first2[0] - first2[1]);
}

// roll xd6 and return their total.
int roll_xd6t(int player, int x, int src_player, int src_card, int tgt_player, int tgt_card)
{
  if (x <= 0)
    return 0;

  if (x == 1)
	  return roll_d6t(player, src_player, src_card, tgt_player, tgt_card);

  return roll_xdy(player, src_player, src_card, tgt_player, tgt_card, x, 6, NULL, 0, NULL, RXDY_SHOW_TOTAL);
}
