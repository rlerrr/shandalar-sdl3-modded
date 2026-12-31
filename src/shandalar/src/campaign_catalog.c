#include "campaign_catalog.h"
#include <SDL3/SDL.h>
#include <cJSON.h>
#include <string.h>

static int SDLCALL CompareCampaigns(const void *a, const void *b)
{
  return SDL_strcasecmp(((const Campaign *)a)->file, ((const Campaign *)b)->file);
}

/* The bitmap fonts use one byte per character. Keep JSON line breaks and
 * punctuation from interfering with the menu layout. */
static void ReadLabel(cJSON *entry, const char *field, char *dest, size_t size)
{
  const char *text = cJSON_GetStringValue(cJSON_GetObjectItemCaseSensitive(entry, field));
  if (!text) return;
  size_t n = 0;
  while (*text && n + 1 < size) {
    Uint32 ch = SDL_StepUTF8(&text, NULL);
    if (ch <= ' ') {
      if (!n || dest[n-1] == ' ') continue;
      ch = ' ';
    }
    if (ch == 0x2018 || ch == 0x2019) ch = '\'';
    if (ch == 0x201c || ch == 0x201d) ch = '"';
    if (ch == 0x2013 || ch == 0x2014) ch = '-';
    dest[n++] = ch <= 255 ? (char)ch : '?';
  }
  if (n) dest[n] = 0;
}

static void ApplyManifest(Campaign *items, int count, const char *folder)
{
  char *path;
  if (SDL_asprintf(&path, "%s/mods.json", folder) < 0) return;
  char *json = SDL_LoadFile(path, NULL);
  SDL_free(path);
  if (!json) return;
  cJSON *root = cJSON_ParseWithOpts(json, NULL, true);
  SDL_free(json);
  cJSON *mods = cJSON_GetObjectItemCaseSensitive(root, "mods");
  if (cJSON_IsArray(mods)) {
    int next = 1;
    cJSON *entry;
    cJSON_ArrayForEach(entry, mods) {
      const char *file = cJSON_GetStringValue(cJSON_GetObjectItemCaseSensitive(entry, "file"));
      if (!file) continue;
      /* Only reorder discovered ZIPs. Missing and repeated entries are ignored,
       * and the unlisted tail stays alphabetized. */
      for (int i = next; i < count; ++i) {
        if (SDL_strcasecmp(file, items[i].file)) continue;
        Campaign item = items[i];
        ReadLabel(entry, "name", item.title, sizeof(item.title));
        ReadLabel(entry, "description", item.description, sizeof(item.description));
        memmove(items + next + 1, items + next, (i - next) * sizeof(item));
        items[next++] = item;
        break;
      }
    }
  }
  cJSON_Delete(root);
}

Campaign *LoadCampaignCatalog(const char *folder, int *count)
{
  int found = 0;
  char **files = SDL_GlobDirectory(folder, "*.zip", SDL_GLOB_CASEINSENSITIVE, &found);
  Campaign *items = SDL_calloc((size_t)found + 1, sizeof(Campaign));
  *count = 0;
  if (items) {
    *count = 1;
    strcpy(items[0].title, "All Cards");
    strcpy(items[0].description, "Play Shandalar with the full card pool, including cards added by the Manalink project.");
    for (int i = 0; files && i < found; ++i) {
      size_t len = strlen(files[i]);
      if (len <= 4 || len >= sizeof(items->file) ||
          strspn(files[i], "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_") != len - 4)
        continue;
      Campaign *item = &items[(*count)++];
      strcpy(item->file, files[i]);
      for (size_t j = 0; j < len - 4; ++j) {
        char ch = files[i][j];
        if (ch == '-' || ch == '_') ch = ' ';
        item->title[j] = j && item->title[j-1] != ' ' ? ch : SDL_toupper(ch);
      }
    }
    if (*count > 1) {
      SDL_qsort(items + 1, *count - 1, sizeof(Campaign), CompareCampaigns);
      ApplyManifest(items, *count, folder);
    }
  }
  SDL_free(files);
  return items;
}
