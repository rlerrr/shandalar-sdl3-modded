#pragma once

// Keep face-down cards linked to the source and out of the public exile list.
void exile_top_card_face_down(int player, int card, int owner);

// For zone accounting only. Never offer these identities to a player.
// Returns the count and optionally writes up to capacity internal card IDs.
int face_down_exile_cards(int owner, int *iids, int capacity);
