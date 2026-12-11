#ifndef MANALINK_WISH_POOL_H
#define MANALINK_WISH_POOL_H

/* Collection slots brought into this duel; never changes the saved collection. */
extern unsigned char manalinkeh_wish_collection_used[500];
int manalinkeh_wish_collection_slot(int iid);

#endif
