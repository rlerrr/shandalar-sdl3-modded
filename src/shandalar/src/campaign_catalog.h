#pragma once

typedef struct Campaign {
  char file[69];
  char title[128];
  char description[1024];
} Campaign;

/* The first entry is always the built-in campaign. Free with SDL_free. */
Campaign *LoadCampaignCatalog(const char *folder, int *count);
int PickCampaign(Campaign *items, int count, int current);
