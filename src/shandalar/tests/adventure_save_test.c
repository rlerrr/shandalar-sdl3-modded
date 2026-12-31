#define GLOBAL_STATE_IMPL
#include "magic/src/global_state.h"
#include "shandalar/save/save.h"
#include <stdio.h>
#include <io.h>
#include <direct.h>
#include <sys/stat.h>
#include <string.h>

int g_duel_special_rules_by_color[7];
card_data_t global_cards_data[3];
static sve_Adventure saved, loaded;
static int ids[SHANDALAR_CARD_DATABASE_CAPACITY];

#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "%d: %s\n", __LINE__, #expr); return 1; } } while (0)

int main(int argc, char **argv)
{
  const char *path = "test-adventure.sve";
  g_card_count = 3;
  global_cards_data[0].id = 239;
  global_cards_data[1].id = 0;
  global_cards_data[2].id = 999;
  g_selected_wizard_color = -1;
  g_starting_color = 5;
  memset(deck, -1, sizeof(deck));
  deck[0] = 1 | (5 << 16) | ADVENTURE_DECK_SELECTED;
  deck[0] = adventure_deck_set_printing(deck[0] | ADVENTURE_DECK_FOIL, 1023);
  CHECK(adventure_deck_printing(-1) == -1);
  CHECK(adventure_deck_set_printing(-1, 1) == -1);
  CHECK(adventure_deck_set_printing(0, 1024) == -1);
  CHECK(adventure_deck_printing(adventure_deck_set_available(deck[0], 1, 2)) == 1023);
  deck[1] = 1 | (2 << 16) | ADVENTURE_DECK_AVAILABLE;
  deck[2] = 2 | ADVENTURE_DECK_AVAILABLE;
  _currentDeck = 2;
  Gold = 999999;
  strcpy(g_name_entry_buffer, "Orin");
  g_journal_entry_count = 1;
  g_journal_entries[0].arg = 0xfeedbeef;
  memset(g_town_slots, -1, sizeof(g_town_slots));
  g_town_slots[0].card_slots[4] = 1;
  g_castle_dungeon_slots[0].card_slot_2 = 2;
  CHECK(CaptureAdventure(&saved));
  CHECK(saved.collection_count == 3 && saved.collection[0].csv_id == 0);
  CHECK(saved.collection[0].deck_membership == 5 && saved.collection[1].deck_membership == 2);
  saved.map.size = sizeof(saved.map.bytes);
  saved.portrait.size = sizeof(saved.portrait.bytes);
  saved.map.bytes[63999] = 17;
  saved.portrait.bytes[46919] = 23;
  CHECK(ValidateAdventure(&saved, ids));
  strcpy(saved.description, "Test slot");
  CHECK(WriteAdventureSave(path, &saved));
  CHECK(AdventureSaveExists(path));
  CHECK(_mkdir("campaign-test") == 0);
  SetAdventureSaveDirectory("campaign-test");
  CHECK(WriteAdventureSave("D:MAGIC3.SVE", &saved));
  CHECK(AdventureSaveExists("MAGIC3.SVE"));
  CHECK(ReadAdventureSave("MAGIC3.SVE", &loaded));
  SetAdventureSaveDirectory("");
  CHECK(!AdventureSaveExists("MAGIC3.SVE"));
  CHECK(remove("campaign-test/MAGIC3.SVE") == 0);
  CHECK(_rmdir("campaign-test") == 0);
  if (argc == 2) CHECK(WriteAdventureSave(argv[1], &saved));

  /* A non-writable temporary path must not destroy the prior checkpoint. */
  FILE *blocked = fopen("test-adventure.sve.tmp", "wb");
  CHECK(blocked && fclose(blocked) == 0);
  CHECK(_chmod("test-adventure.sve.tmp", _S_IREAD) == 0);
  saved.gold = 5;
  CHECK(!WriteAdventureSave(path, &saved));
  CHECK(_chmod("test-adventure.sve.tmp", _S_IREAD | _S_IWRITE) == 0);
  remove("test-adventure.sve.tmp");

  /* Simulate a newer writer adding field 100 (varint). */
  FILE *file = fopen(path, "ab");
  CHECK(file && fwrite("\xa0\x06\x01", 1, 3, file) == 3 && fclose(file) == 0);
  global_cards_data[1].id = 999;
  global_cards_data[2].id = 0;
  Gold = 0;
  memset(deck, 0, sizeof(deck));
  CHECK(ReadAdventureSave(path, &loaded));
  CHECK(ValidateAdventure(&loaded, ids));
  CHECK(!strcmp(loaded.description, "Test slot"));
  CHECK(loaded.map.bytes[63999] == 17 && loaded.portrait.bytes[46919] == 23);
  RestoreAdventure(&loaded, ids);
  CHECK(Gold == 999999 && !strcmp(g_player_name, "Orin"));
  CHECK(deck[0] == (2 | (5 << 16) | ADVENTURE_DECK_FOIL | ADVENTURE_DECK_PRINTING_BITS));
  CHECK(deck[1] == (2 | (2 << 16) | ADVENTURE_DECK_AVAILABLE));
  CHECK(deck[2] == (1 | ADVENTURE_DECK_AVAILABLE) && deck[3] == -1);
  CHECK(g_journal_entry_count == 1 && g_journal_entries[0].arg == 0xfeedbeef);
  CHECK(g_town_slots[0].card_slots[4] == 2 && g_castle_dungeon_slots[0].card_slot_2 == 1);
  loaded.starting_color = 0;
  CHECK(!ValidateAdventure(&loaded, ids));
  loaded.starting_color = 5;
  loaded.collection[0].csv_id = 999999;
  CHECK(!ValidateAdventure(&loaded, ids));
  loaded.collection[0].csv_id = 0;
  loaded.collection[0].printing_id = 1024;
  CHECK(!ValidateAdventure(&loaded, ids));
  loaded.collection[0].printing_id = 0;
  loaded.collection[0].deck_membership = 8;
  CHECK(!ValidateAdventure(&loaded, ids));
  saved.collection_count = 500;
  for (int i = 3; i < 500; ++i) saved.collection[i] = saved.collection[0];
  CHECK(WriteAdventureSave(path, &saved));
  file = fopen(path, "ab");
  /* Field 4, one additional copy with CSV ID 0. */
  CHECK(file && fwrite("\x22\x02\x08\x00", 1, 4, file) == 4 && fclose(file) == 0);
  CHECK(!ReadAdventureSave(path, &loaded));
  CHECK(WriteAdventureSave(path, &saved));
  file = fopen(path, "ab");
  CHECK(file && fputc(0x80, file) != EOF && fclose(file) == 0);
  CHECK(!ReadAdventureSave(path, &loaded));
  file = fopen(path, "wb");
  CHECK(file && fwrite("SHANDSVE\2\0\0\0", 1, 12, file) == 12 && fclose(file) == 0);
  CHECK(!AdventureSaveExists(path) && !ReadAdventureSave(path, &loaded));
  file = fopen(path, "wb");
  CHECK(file && fwrite(deck, 1, sizeof(deck), file) == sizeof(deck) && fclose(file) == 0);
  CHECK(!AdventureSaveExists(path) && !ReadAdventureSave(path, &loaded));
  CHECK(Gold == 999999 && deck[0] == (2 | (5 << 16) | ADVENTURE_DECK_FOIL | ADVENTURE_DECK_PRINTING_BITS));
  remove(path);
  return 0;
}
