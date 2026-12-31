#include "campaign_catalog.h"
#include <SDL3/SDL.h>
#include <stdio.h>
#include <string.h>

#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "Line %d: %s\n", __LINE__, #expr); return 1; } } while (0)

int main(void)
{
  int count;
  const char *folder = "catalog-test-data";
  const char *json = "catalog-test-data/mods.json";
  const char manifest[] = "{\"mods\":["
    "{\"file\":\"absent.zip\"},"
    "{\"file\":\"Z.ZIP\",\"name\":\"Barrin\\u0027s Folly\",\"description\":\"First\\nsecond\"},"
    "{\"file\":\"z.zip\",\"name\":\"duplicate\"},"
    "{\"file\":\"../other.zip\"},"
    "{\"file\":\"a.zip\",\"name\":\"Second\"}]}";

  CHECK(!SDL_GetPathInfo(folder, NULL) && SDL_CreateDirectory(folder));
  CHECK(SDL_SaveFile("catalog-test-data/z.zip", "z", 1));
  CHECK(SDL_SaveFile("catalog-test-data/free-play.zip", "f", 1));
  CHECK(SDL_SaveFile("catalog-test-data/a.zip", "a", 1));
  Campaign *items = LoadCampaignCatalog(folder, &count);
  CHECK(items && count == 4 && !items[0].file[0] && !strcmp(items[0].title, "All Cards"));
  CHECK(!strcmp(items[1].file, "a.zip") && !strcmp(items[2].title, "Free Play"));
  SDL_free(items);

  CHECK(SDL_SaveFile(json, manifest, sizeof(manifest)-1));
  items = LoadCampaignCatalog(folder, &count);
  CHECK(items && count == 4 && !strcmp(items[1].file, "z.zip"));
  CHECK(!strcmp(items[1].title, "Barrin's Folly") && !strcmp(items[1].description, "First second"));
  CHECK(!strcmp(items[2].title, "Second") && !strcmp(items[3].title, "Free Play"));
  SDL_free(items);

  CHECK(SDL_SaveFile(json, "{", 1));
  items = LoadCampaignCatalog(folder, &count);
  CHECK(items && count == 4 && !strcmp(items[1].file, "a.zip") && !strcmp(items[3].file, "z.zip"));
  SDL_free(items);
  CHECK(SDL_RemovePath(json));
  CHECK(SDL_RemovePath("catalog-test-data/z.zip"));
  CHECK(SDL_RemovePath("catalog-test-data/a.zip"));
  CHECK(SDL_RemovePath("catalog-test-data/free-play.zip"));
  CHECK(SDL_RemovePath(folder));
  return 0;
}
