/* Include the production loader to exercise the private on-disk name cache. */
#include "../src/main.cpp"
extern "C" {
#include "shandalar/src/card_pool.h"
}

static CardPool test_pool;
static int resolve_test(int id, int slot) { return card_pool_printing(&test_pool, id, slot); }

// Optional live test, run in an asset fixture configured for Seventh Edition.
static int check_live(const char *cards)
{
  if (!SDL_Init(0) || !loadDat(cards)) return 10;
  init();
  if (!card_pool_load(&test_pool, ".", nullptr, 0)) return 11;
  CardArtSetPrintingResolver(resolve_test);
  ensure_catalog();
  if (main_slots.empty()) return 41;
  size_t hidden = 0;
  for (size_t i = 0; i < numberOfCards; ++i) {
    if (CardArtHidden(i)) {
      ++hidden;
      continue;
    }
    if (!lookup_crop(i, 0, idToNameFun(i, 0))) {
      fprintf(stderr, "No crop for %zu (%s)\n", i, idToName[i]);
      return 42;
    }
  }
  printf("%zu covered, %zu hidden\n", numberOfCards - hidden, hidden);
  if (!CardArtHidden(14786) || !CardArtHidden(20812) || CardArtHidden(9817)) return 43;
  if (lookup_crop(3300, 0, "")->url != lookup_crop(3299, 0, "")->url) return 44;
  int slot = 0;
  if (CardArtResolveExpansion(1882, &slot, 0) != EXPANSION_SEVENTH_EDITION) return 40;
  if (CardArtResolveExpansion(1882, &slot, EXPANSION_ICE_AGE) != EXPANSION_ICE_AGE ||
      lookup_crop(1882, slot, "")->artist != "Bryon Wackwitz") return 15;
  slot = 0;
  if (CardArtResolveExpansion(1882, &slot, EXPANSION_FIFTH_EDITION) != EXPANSION_FIFTH_EDITION ||
      slot != 5 || lookup_crop(1882, slot, "")->artist != "Tom W\xc3\xa4nerstrand") return 16;
  if (CardArtResolveExpansion(1882, &slot, EXPANSION_ICE_AGE) != EXPANSION_FIFTH_EDITION) return 17;
  slot = 0;
  if (CardArtResolveExpansion(15433, &slot, 0) != EXPANSION_BATTLE_FOR_ZENDIKAR ||
      main_slots[15433] != 2) return 18;
  if (CardArtResolveExpansion(15, &slot, 0) != EXPANSION_SEVENTH_EDITION) return 19;
  const Crop *crop = lookup_crop(15, 0, "");
  if (!crop || crop->artist != "Edward P. Beard, Jr." || !resolve_test(15, 0)) return 12;
  for (int online : {1, 0}) {
    DestroyAllBigArts();
    shandalar_assets_set_fetch_enabled(online);
    for (int id : {15, 910, 18694, 5369, 3300}) {
      crop = lookup_crop(id, 0, "");
      Uint64 deadline = SDL_GetTicks() + 30000;
      while (online && !LoadBigArt(id, 0, 0, 0) && SDL_GetTicks() < deadline) {
        if (retry_after.count(crop->url)) break;
        SDL_Delay(25);
      }
      if (!LoadBigArt(id, 0, 0, 0) || !CardArtArtist(id, 0)) {
        fprintf(stderr, "Failed %s, online=%d\n", idToName[id], online);
        return 13;
      }
      printf("%s, %s, %dx%d\n", idToName[id], CardArtArtist(id, 0),
             cache->at(crop->url)->w, cache->at(crop->url)->h);
    }
  }
  DestroyAllBigArts();
  card_pool_free(&test_pool);
  deinit();
  SDL_Quit();
  return 0;
}

static void clear_names()
{
  for (size_t i = 0; i < numberOfCards; ++i) free(idToName[i]);
  free(idToName);
  idToName = nullptr;
  numberOfCards = 0;
}

static bool write_fixture(const char* path, uint32_t name_offset, bool truncated)
{
  FILE* file = fopen(path, "wb");
  if (!file) return false;
  const uint32_t count = 2;
  const char text[] = "A/B\0Test Name";
  const uint32_t text_size = sizeof(text);
  card_disk_record_t records[2] = {};
  records[0].id = 1;
  records[0].full_name_offset = name_offset;
  records[1].id = 0;
  records[1].full_name_offset = 4;
  fwrite(&count, sizeof(count), 1, file);
  fwrite(&text_size, sizeof(text_size), 1, file);
  if (!truncated) {
    fwrite(records, sizeof(records), 1, file);
    fwrite(text, sizeof(text), 1, file);
  }
  return fclose(file) == 0;
}

int main(int argc, char** argv)
{
  // Aven Tactician, preview and near-square deck thumbnail.
  SDL_Rect preview = crop_to_window(626, 457, 325, 256);
  SDL_Rect small = crop_to_window(626, 457, 188, 170);
  if (preview.x != 23 || preview.w != 580 || preview.h != 457) return 20;
  if (small.x != 60 || small.w != 505 || small.h != 457) return 21;
  SDL_Rect tall = crop_to_window(400, 600, 200, 100);
  if (tall.y != 200 || tall.h != 200 || tall.w != 400) return 22;
  if (crop_to_window(626, 457, 626, 457).w != 626) return 23;
  if (argc == 3 && !strcmp(argv[1], "--live")) return check_live(argv[2]);
  if (argc != 2) return 1;
  const char* path = argv[1];
  if (!write_fixture(path, 0, false) || !loadDat(path)) return 2;
  if (numberOfCards != 2 || strcmp(idToName[0], "Test Name") || strcmp(idToName[1], "A_B"))
    return 3;
  // Exercise the actual blit, including the transform from logical to device pixels.
  init();
  main_slots[0] = 1;
  SDL_Surface *pattern = SDL_CreateSurface(8, 8, SDL_PIXELFORMAT_BGRA32);
  if (!pattern) return 30;
  for (int y = 0; y < 8; ++y)
    for (int x = 0; x < 8; ++x)
      static_cast<Uint32*>(pattern->pixels)[y * pattern->pitch / 4 + x] =
          ((x + y) & 1) ? 0xffffffff : 0xff000000;
  SDL_Surface *gray = art_scale::get(pattern, {0, 0, 8, 8}, 2, 2);
  if (!gray || gray != art_scale::get(pattern, {0, 0, 8, 8}, 2, 2)) return 31;
  for (int y = 0; y < 2; ++y)
    for (int x = 0; x < 2; ++x)
      if (static_cast<Uint32*>(gray->pixels)[y * gray->pitch / 4 + x] != 0xff808080) return 32;
  SDL_Surface *linear = art_scale::get(pattern, {0, 0, 2, 1}, 4, 1);
  if (!linear || static_cast<Uint32*>(linear->pixels)[1] != 0xff404040 ||
      static_cast<Uint32*>(linear->pixels)[2] != 0xffbfbfbf) return 33;
  SDL_Surface *fractional = art_scale::get(pattern, {1, 0, 3, 1}, 2, 1);
  if (!fractional || static_cast<Uint32*>(fractional->pixels)[0] != 0xffaaaaaa) return 34;
  art_scale::forget(pattern);
  SDL_DestroySurface(pattern);
  if (!art_scale::recent.empty() || art_scale::bytes) return 35;
  crops[1] = {"Artist", "test-crop", 12};
  crops[5] = {"Other", "test-other", 17};
  expansion_slots[17] = 5;
  int slot = 0;
  if (CardArtResolveExpansion(0, &slot, 0) != 12) return 36;
  if (CardArtResolveExpansion(0, &slot, 17) != 17 || slot != 5) return 37;
  if (CardArtResolveExpansion(0, &slot, 12) != 17) return 38;
  SDL_Surface *image = SDL_CreateSurface(626, 457, SDL_PIXELFORMAT_BGRA32);
  if (!image || !SDL_FillSurfaceRect(image, nullptr, 0xffffffff)) return 24;
  (*cache)["test-crop"] = image;
  HDC dc = CreateCompatibleDC(nullptr);
  HBITMAP bitmap = CreateBitmap(188, 170, 1, 32, nullptr);
  if (!dc || !bitmap) return 25;
  SelectObject(dc, bitmap);
  SetMapMode(dc, MM_ANISOTROPIC);
  SetWindowExtEx(dc, 1000, 1000, nullptr);
  SetViewportExtEx(dc, 188, 170, nullptr);
  RECT window = {0, 0, 1000, 1000};
  if (!DrawSmallArt(dc, &window, 0, 0)) return 26;
  for (int y = 0; y < 170; ++y)
    for (int x = 0; x < 188; ++x)
      if (GetPixel(dc, x, y) != RGB(255, 255, 255)) return 27;
  DeleteDC(dc);
  DeleteObject(bitmap);
  (*cache)["legacy"] = SDL_CreateSurface(1, 1, SDL_PIXELFORMAT_BGRA32);
  DestroyLegacyCardArt();
  if (cache->count("legacy") || cache->at("test-crop") != image) return 45;
  DestroyAllBigArts();
  if (!cache->empty() || !crop_usage.empty()) return 46;
  clear_names();
  deinit();
  if (!write_fixture(path, UINT32_MAX, false) || loadDat(path) || idToName) return 4;
  if (!write_fixture(path, 0, true) || loadDat(path) || idToName) return 5;
  remove(path);
  return 0;
}
