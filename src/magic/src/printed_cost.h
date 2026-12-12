#pragma once
#include "defs.h"

extern card_ptr_t global_raw_cards_storage[];

/* cc[0] combines all colored symbols. The printed requirements are indexed by CSV id. */
static inline int printed_color_requirement(const casting_cost_t *cost, int color)
{
  switch (color)
  {
  case COLOR_WHITE: return cost->req_white;
  case COLOR_BLUE: return cost->req_blue;
  case COLOR_BLACK: return cost->req_black;
  case COLOR_RED: return cost->req_red;
  case COLOR_GREEN: return cost->req_green;
  default: return 0;
  }
}
