#ifndef MANALINKEH_RESTRICTED_MANA_H
#define MANALINKEH_RESTRICTED_MANA_H

// Subsets of the visible colorless and artifact pools, respectively.
extern int snow_pool[2][7];
extern int myr_mana[2];
extern int artifact_ability_mana[2];

static inline int reserve_myr_mana(int player, int card){
	if( player < 0 || player > 1 ) return 0;
	int amount = MIN(myr_mana[player], mana_pool[player][COLOR_COLORLESS]);
	if( amount <= 0 || (card >= 0 && has_subtype(player, card, SUBTYPE_MYR)) ){
		return 0;
	}
	mana_pool[player][COLOR_COLORLESS] -= amount;
	mana_pool[player][COLOR_ANY] -= amount;
	myr_mana[player] -= amount;
	return amount;
}

static inline void restore_myr_mana(int player, int amount){
	if( !amount ) return;
	mana_pool[player][COLOR_COLORLESS] += amount;
	mana_pool[player][COLOR_ANY] += amount;
	myr_mana[player] += amount;
}

// Only release the restricted portion to the payment of a Myr spell or ability.
// Use it before unrestricted mana so any surplus remains available normally.
static inline int release_myr_mana(int player, int card){
	if( player < 0 || player > 1 || card < 0 || myr_mana[player] <= 0 || !has_subtype(player, card, SUBTYPE_MYR) ){
		return 0;
	}
	int amount = MIN(myr_mana[player], mana_pool[player][COLOR_COLORLESS]);
	myr_mana[player] = 0;
	return amount;
}

static inline void finish_myr_payment(int player, int released, int before){
	if( released > 0 ){
		int spent = MAX(0, before - mana_pool[player][COLOR_COLORLESS]);
		myr_mana[player] += MAX(0, released - spent);
	}
}

#endif
