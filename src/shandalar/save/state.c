#include "save.h"
#include "magic/src/global_state.h"
#include "magic/src/game_support.h"
#include <stdio.h>
#include <string.h>

extern int g_duel_special_rules_by_color[7];

#define COUNT(a) (sizeof(a) / sizeof((a)[0]))

/* Changing a runtime capacity also requires updating adventure.options and regenerating the bindings. */
#define CHECK_CAPACITY(field, array) \
  _Static_assert(COUNT(((sve_Adventure *)0)->field) == COUNT(array), "Save capacity mismatch for " #field)
CHECK_CAPACITY(collection, deck);
CHECK_CAPACITY(amulets, g_amulet_inventory);
CHECK_CAPACITY(journal, g_journal_entries);
CHECK_CAPACITY(towns, g_town_slots);
CHECK_CAPACITY(monsters, g_lair_or_monster_slots);
CHECK_CAPACITY(dungeons, g_castle_dungeon_slots);
CHECK_CAPACITY(world_magic, Scards);
CHECK_CAPACITY(life, g_life);
CHECK_CAPACITY(opponent_deck_color_filter_by_color, g_opponent_deck_color_filter_by_color);
CHECK_CAPACITY(ai_combat_value_weights, g_ai_combat_value_weights);
CHECK_CAPACITY(duel_special_rules_by_color, g_duel_special_rules_by_color);
CHECK_CAPACITY(player_name, g_name_entry_buffer);
CHECK_CAPACITY(duel_victory_log.bytes, g_duel_victory_log);
CHECK_CAPACITY(towns[0].card_slots, g_town_slots[0].card_slots);
CHECK_CAPACITY(towns[0].card_restock_timers, g_town_slots[0].card_restock_timers);

/* Card numbers in shops and treasure slots may be -1 (empty). */
static int csv_id(int iid)
{
  if (iid == -1) return -1;
  if (iid < 0 || iid >= g_card_count || (int)global_cards_data[iid].id < 0) return -2;
  return global_cards_data[iid].id;
}

int CaptureAdventure(sve_Adventure *s)
{
  if (g_duel_active || (unsigned)g_journal_entry_count > COUNT(s->journal) ||
      !memchr(g_name_entry_buffer, 0, sizeof(g_name_entry_buffer))) return 0;
  memset(s, 0, sizeof(*s));
  strcpy(s->player_name, g_name_entry_buffer);
  s->gold = Gold;
  s->food = g_food;
  s->active_deck = _currentDeck;
  for (size_t i = 0; i < COUNT(deck); ++i)
  {
    if (deck[i] == -1) continue;
    sve_OwnedCard *card = &s->collection[s->collection_count++];
    card->has_csv_id = true;
    card->csv_id = csv_id(adventure_deck_card_id(deck[i]));
    card->deck_membership = (deck[i] & ADVENTURE_DECK_MEMBERSHIP) >> 16;
    card->printing_id = adventure_deck_printing(deck[i]);
    card->foil = (deck[i] & ADVENTURE_DECK_FOIL) != 0;
  }

  while (s->duel_victory_log.size < sizeof(g_duel_victory_log) &&
         g_duel_victory_log[s->duel_victory_log.size])
    ++s->duel_victory_log.size;
  memcpy(s->duel_victory_log.bytes, g_duel_victory_log, s->duel_victory_log.size);
  s->world_player_x = g_world_player_x;
  s->world_player_y = g_world_player_y;
  s->shandalar_difficulty = g_shandalar_difficulty;
  s->selected_wizard_color = g_selected_wizard_color;
  s->starting_color = g_starting_color;
  s->player_is_male = g_player_is_male;
  s->deck_color_bitmap = g_deck_color_bitmap;
  s->world_magic_bitmap = g_world_magic_bitmap;
  s->defeated_wizards_bitmap = g_defeated_wizards_bitmap;
  s->monster_timer = g_monster_timer;
  s->siege_timer = g_siege_timer;
  s->siege_indicator = g_siege_indicator;
  s->lairs_explored = g_lairs_explored;
  s->quest_restock_timer = g_quest_restock_timer;
  s->current_quest_type = g_current_quest_type;
  s->current_quest_destination = g_current_quest_destination;
  s->current_quest_color = g_current_quest_color;
  s->current_quest_data = g_current_quest_data;
  s->current_quest_deadline = g_current_quest_deadline;
  s->next_duel_life_delta = g_next_duel_life_delta;
  s->next_duel_card_id = g_next_duel_card_id;
  s->player_starting_life = g_player_starting_life;
  s->one_deck_mode = g_one_deck_mode;
  s->encounter_opening_hand_size_modifier = g_encounter_opening_hand_size_modifier;
  s->opponent_initial_library_index = g_opponent_initial_library_index;
  s->current_encounter_color = g_current_encounter_color;
  s->current_encounter_strength = g_current_encounter_strength;
  s->opponent_starting_card_id_1 = g_opponent_starting_card_id_1;
  s->opponent_starting_card_id_2 = g_opponent_starting_card_id_2;
  s->opponent_starting_card_id_3 = g_opponent_starting_card_id_3;
  s->adventure_world_state = g_adventure_world_state;
  s->skip_new_game_state_initialization = g_skip_new_game_state_initialization;
  s->last_duel_player_primary_color = g_last_duel_player_primary_color;
  s->last_duel_enemy_primary_color = g_last_duel_enemy_primary_color;
  s->last_duel_result_state = g_last_duel_result_state;
  s->player_territory_color = g_duel_interface_options.player_territory_color;
  s->player_territory_type = g_duel_interface_options.player_territory_type;
  s->ai_combat_value_weights_count = COUNT(g_ai_combat_value_weights);
  memcpy(s->ai_combat_value_weights, g_ai_combat_value_weights, sizeof(g_ai_combat_value_weights));
  s->duel_special_rules_by_color_count = COUNT(g_duel_special_rules_by_color);
  memcpy(s->duel_special_rules_by_color, g_duel_special_rules_by_color, sizeof(g_duel_special_rules_by_color));
  s->amulets_count = COUNT(g_amulet_inventory);
  memcpy(s->amulets, g_amulet_inventory, sizeof(g_amulet_inventory));
  s->life_count = COUNT(g_life);
  memcpy(s->life, g_life, sizeof(g_life));
  s->opponent_deck_color_filter_by_color_count = COUNT(g_opponent_deck_color_filter_by_color);
  memcpy(s->opponent_deck_color_filter_by_color, g_opponent_deck_color_filter_by_color, sizeof(g_opponent_deck_color_filter_by_color));

  s->towns_count = COUNT(g_town_slots);
  for (size_t i = 0; i < s->towns_count; ++i)
  {
    sve_Town *record = &s->towns[i];
    const WorldNode *slot = &g_town_slots[i];
    record->location_type = slot->location_type;
    record->world_x = slot->world_x;
    record->world_y = slot->world_y;
    record->trade_color_and_type = slot->trade_color_and_type;
    record->status_and_ruling_wizard = slot->status_and_ruling_wizard;
    record->card_slots_count = COUNT(slot->card_slots);
    for (size_t j = 0; j < record->card_slots_count; ++j)
      record->card_slots[j] = csv_id(slot->card_slots[j]);
    record->card_restock_timers_count = COUNT(slot->card_restock_timers);
    for (size_t j = 0; j < record->card_restock_timers_count; ++j)
      record->card_restock_timers[j] = slot->card_restock_timers[j];
    record->quest_restock_timer = slot->quest_restock_timer;
    record->special_card_restock_timer = slot->special_card_restock_timer;
    record->visit_count = slot->visit_count;
    record->last_visit_timer = slot->last_visit_timer;
  }

  s->monsters_count = COUNT(g_lair_or_monster_slots);
  for (size_t i = 0; i < s->monsters_count; ++i)
  {
    sve_Monster *record = &s->monsters[i];
    const ShandalarMonsterSlot *slot = &g_lair_or_monster_slots[i];
    record->entry_type = slot->entry_type;
    record->world_x = slot->world_x;
    record->world_y = slot->world_y;
    record->color = slot->color;
    record->movement_heading = slot->movement_heading;
    record->movement_anim_frame = slot->movement_anim_frame;
    record->respawn_timestamp = slot->respawn_timestamp;
  }

  s->dungeons_count = COUNT(g_castle_dungeon_slots);
  for (size_t i = 0; i < s->dungeons_count; ++i)
  {
    sve_Dungeon *record = &s->dungeons[i];
    const ShandalarEncounterSlot *slot = &g_castle_dungeon_slots[i];
    record->cards_count = 3;
    record->cards[0] = csv_id(slot->card_slot_1);
    record->cards[1] = csv_id(slot->card_slot_2);
    record->cards[2] = csv_id(slot->card_slot_3);
    record->card_in_effect = slot->card_in_effect;
    record->world_x = slot->world_x;
    record->world_y = slot->world_y;
    record->north_of_town_index = slot->north_of_town_index;
    record->color = slot->color;
    record->monster_flags = slot->monster_flags;
    record->clues_bitmap = slot->clues_bitmap;
    record->rules_bitmap = slot->rules_bitmap;
    record->times_entered = slot->times_entered;
  }

  s->world_magic_count = COUNT(Scards);
  for (size_t i = 0; i < s->world_magic_count; ++i)
  {
    sve_WorldMagic *record = &s->world_magic[i];
    const shandalar_worldmagic_t *slot = &Scards[i];
    record->csv_id = slot->worldmagic_csvid;
    record->price = slot->worldmagic_price;
    record->city = slot->worldmagic_city;
    record->duration = slot->worldmagic_duration;
  }

  s->journal_count = g_journal_entry_count;
  for (size_t i = 0; i < s->journal_count; ++i)
  {
    sve_JournalEntry *record = &s->journal[i];
    const JournalEntry *slot = &g_journal_entries[i];
    record->type = slot->type;
    record->arg = slot->arg;
    record->tile_x = slot->tile_x;
    record->tile_y = slot->tile_y;
  }
  return 1;
}

/* Resolve references before touching any globals. Use the active database only,
 * excluding the engine's temporary card definitions. */
int ValidateAdventure(const sve_Adventure *s, int *ids)
{
  if (s->map.size != sizeof(s->map.bytes) || s->portrait.size != sizeof(s->portrait.bytes) ||
      s->duel_victory_log.size > sizeof(g_duel_victory_log) ||
      s->active_deck >= 3 || (unsigned)s->shandalar_difficulty >= 4 ||
      s->starting_color < 1 || s->starting_color > 5 || s->selected_wizard_color < -1 ||
      s->selected_wizard_color > 5 || (unsigned)s->player_is_male > 1 ||
      (unsigned)s->world_player_x >= 2048 || (unsigned)s->world_player_y >= 2048 ||
      s->current_quest_destination < -1 || s->current_quest_destination >= (int)s->towns_count ||
      !s->towns_count || !s->dungeons_count || !s->world_magic_count)
    return 0;

  for (size_t i = 0; i < s->world_magic_count; ++i)
    if (s->world_magic[i].city < 0 || s->world_magic[i].city >= (int)s->towns_count) return 0;

  for (int i = 0; i < SHANDALAR_CARD_DATABASE_CAPACITY; ++i) ids[i] = -1;
  for (int i = 0; i < g_card_count; ++i)
  {
    unsigned id = global_cards_data[i].id;
    if (id < SHANDALAR_CARD_DATABASE_CAPACITY && ids[id] == -1) ids[id] = i;
  }
  for (size_t i = 0; i < s->collection_count; ++i)
  {
    const sve_OwnedCard *card = &s->collection[i];
    if (!card->has_csv_id || card->csv_id >= SHANDALAR_CARD_DATABASE_CAPACITY ||
        ids[card->csv_id] < 0 || ids[card->csv_id] > ADVENTURE_DECK_MAX_CARD_ID ||
        card->printing_id > ADVENTURE_DECK_MAX_PRINTING ||
        card->deck_membership > (ADVENTURE_DECK_MEMBERSHIP >> 16)) return 0;
  }
  for (size_t i = 0; i < s->towns_count; ++i)
  {
    const sve_Town *t = &s->towns[i];
    if (t->location_type < -1 || t->location_type > 5 || t->world_x < -1 || t->world_x >= 64 || t->world_y < -1 || t->world_y >= 64) return 0;
    for (size_t j = 0; j < t->card_slots_count; ++j)
    {
      int id = t->card_slots[j];
      if (id != -1 && ((unsigned)id >= SHANDALAR_CARD_DATABASE_CAPACITY || ids[id] < 0)) return 0;
    }
  }
  for (size_t i = 0; i < s->monsters_count; ++i)
  {
    const sve_Monster *m = &s->monsters[i];
    if (m->entry_type < -1 || m->entry_type > SHANDALAR_ENTRY_ARZAKON_COPY ||
        (m->entry_type != -1 && (unsigned)m->color > 6)) return 0;
  }
  for (size_t i = 0; i < s->dungeons_count; ++i)
  {
    const sve_Dungeon *d = &s->dungeons[i];
    if (d->color > 5 || d->north_of_town_index < -1 || d->north_of_town_index >= (int)s->towns_count) return 0;
    for (size_t j = 0; j < d->cards_count; ++j)
    {
      int id = d->cards[j];
      if (id != -1 && ((unsigned)id >= SHANDALAR_CARD_DATABASE_CAPACITY || ids[id] < 0)) return 0;
    }
  }
  return 1;
}

void RestoreAdventure(const sve_Adventure *s, const int *ids)
{
  g_duel_active = 0;
  strcpy(g_name_entry_buffer, s->player_name);
  snprintf(g_player_name, sizeof(g_player_name), "%s", s->player_name);
  Gold = s->gold;
  g_food = s->food;
  _currentDeck = s->active_deck;
  memset(deck, -1, sizeof(deck));
  for (size_t i = 0; i < s->collection_count; ++i)
  {
    const sve_OwnedCard *card = &s->collection[i];
    int available = !(card->deck_membership & (1u << _currentDeck));
    deck[i] = adventure_deck_set_printing(ids[card->csv_id], card->printing_id) |
              (card->foil ? ADVENTURE_DECK_FOIL : 0) | (card->deck_membership << 16) |
              (available ? ADVENTURE_DECK_AVAILABLE : 0);
  }
  memset(g_duel_victory_log, 0, sizeof(g_duel_victory_log));
  memcpy(g_duel_victory_log, s->duel_victory_log.bytes, s->duel_victory_log.size);
  g_world_player_x = s->world_player_x;
  g_world_player_y = s->world_player_y;
  g_shandalar_difficulty = s->shandalar_difficulty;
  g_selected_wizard_color = s->selected_wizard_color;
  g_starting_color = s->starting_color;
  g_player_is_male = s->player_is_male;
  g_deck_color_bitmap = s->deck_color_bitmap;
  g_world_magic_bitmap = s->world_magic_bitmap;
  g_defeated_wizards_bitmap = s->defeated_wizards_bitmap;
  g_monster_timer = s->monster_timer;
  g_siege_timer = s->siege_timer;
  g_siege_indicator = s->siege_indicator;
  g_lairs_explored = s->lairs_explored;
  g_quest_restock_timer = s->quest_restock_timer;
  g_current_quest_type = s->current_quest_type;
  g_current_quest_destination = s->current_quest_destination;
  g_current_quest_color = s->current_quest_color;
  g_current_quest_data = s->current_quest_data;
  g_current_quest_deadline = s->current_quest_deadline;
  g_next_duel_life_delta = s->next_duel_life_delta;
  g_next_duel_card_id = s->next_duel_card_id;
  g_player_starting_life = s->player_starting_life;
  g_one_deck_mode = s->one_deck_mode;
  g_encounter_opening_hand_size_modifier = s->encounter_opening_hand_size_modifier;
  g_opponent_initial_library_index = s->opponent_initial_library_index;
  g_current_encounter_color = s->current_encounter_color;
  g_current_encounter_strength = s->current_encounter_strength;
  g_opponent_starting_card_id_1 = s->opponent_starting_card_id_1;
  g_opponent_starting_card_id_2 = s->opponent_starting_card_id_2;
  g_opponent_starting_card_id_3 = s->opponent_starting_card_id_3;
  g_adventure_world_state = s->adventure_world_state;
  g_skip_new_game_state_initialization = s->skip_new_game_state_initialization;
  g_last_duel_player_primary_color = s->last_duel_player_primary_color;
  g_last_duel_enemy_primary_color = s->last_duel_enemy_primary_color;
  g_last_duel_result_state = s->last_duel_result_state;
  g_duel_interface_options.player_territory_color = s->player_territory_color;
  g_duel_interface_options.player_territory_type = s->player_territory_type;
  memcpy(g_ai_combat_value_weights, s->ai_combat_value_weights, sizeof(g_ai_combat_value_weights));
  memcpy(g_duel_special_rules_by_color, s->duel_special_rules_by_color, sizeof(g_duel_special_rules_by_color));
  memcpy(g_amulet_inventory, s->amulets, sizeof(g_amulet_inventory));
  memcpy(g_life, s->life, sizeof(g_life));
  memcpy(g_opponent_deck_color_filter_by_color, s->opponent_deck_color_filter_by_color, sizeof(g_opponent_deck_color_filter_by_color));

  memset(g_town_slots, -1, sizeof(g_town_slots));
  for (size_t i = 0; i < s->towns_count; ++i)
  {
    const sve_Town *record = &s->towns[i];
    WorldNode *slot = &g_town_slots[i];
    slot->location_type = record->location_type;
    slot->world_x = record->world_x;
    slot->world_y = record->world_y;
    slot->trade_color_and_type = record->trade_color_and_type;
    slot->status_and_ruling_wizard = record->status_and_ruling_wizard;
    for (size_t j = 0; j < record->card_slots_count; ++j)
      if (record->card_slots[j] >= 0) slot->card_slots[j] = ids[record->card_slots[j]];
    for (size_t j = 0; j < record->card_restock_timers_count; ++j)
      slot->card_restock_timers[j] = record->card_restock_timers[j];
    slot->quest_restock_timer = record->quest_restock_timer;
    slot->special_card_restock_timer = record->special_card_restock_timer;
    slot->visit_count = record->visit_count;
    slot->last_visit_timer = record->last_visit_timer;
  }

  memset(g_lair_or_monster_slots, -1, sizeof(g_lair_or_monster_slots));
  for (size_t i = 0; i < s->monsters_count; ++i)
  {
    const sve_Monster *record = &s->monsters[i];
    ShandalarMonsterSlot *slot = &g_lair_or_monster_slots[i];
    slot->entry_type = record->entry_type;
    slot->world_x = record->world_x;
    slot->world_y = record->world_y;
    slot->color = record->color;
    slot->movement_heading = record->movement_heading;
    slot->movement_anim_frame = record->movement_anim_frame;
    slot->respawn_timestamp = record->respawn_timestamp;
  }

  memset(g_castle_dungeon_slots, -1, sizeof(g_castle_dungeon_slots));
  for (size_t i = 0; i < s->dungeons_count; ++i)
  {
    const sve_Dungeon *record = &s->dungeons[i];
    ShandalarEncounterSlot *slot = &g_castle_dungeon_slots[i];
    slot->card_slot_1 = record->cards_count > 0 && record->cards[0] >= 0 ? ids[record->cards[0]] : -1;
    slot->card_slot_2 = record->cards_count > 1 && record->cards[1] >= 0 ? ids[record->cards[1]] : -1;
    slot->card_slot_3 = record->cards_count > 2 && record->cards[2] >= 0 ? ids[record->cards[2]] : -1;
    slot->card_in_effect = record->card_in_effect;
    slot->world_x = record->world_x;
    slot->world_y = record->world_y;
    slot->north_of_town_index = record->north_of_town_index;
    slot->color = record->color;
    slot->monster_flags = record->monster_flags;
    slot->clues_bitmap = record->clues_bitmap;
    slot->rules_bitmap = record->rules_bitmap;
    slot->times_entered = record->times_entered;
  }

  memset(Scards, 0, sizeof(Scards));
  for (size_t i = 0; i < s->world_magic_count; ++i)
  {
    const sve_WorldMagic *record = &s->world_magic[i];
    shandalar_worldmagic_t *slot = &Scards[i];
    slot->worldmagic_csvid = record->csv_id;
    slot->worldmagic_price = record->price;
    slot->worldmagic_city = record->city;
    slot->worldmagic_duration = record->duration;
  }

  g_journal_entry_count = s->journal_count;
  memset(g_journal_entries, 0, sizeof(g_journal_entries));
  for (size_t i = 0; i < s->journal_count; ++i)
  {
    const sve_JournalEntry *record = &s->journal[i];
    JournalEntry *slot = &g_journal_entries[i];
    slot->type = record->type;
    slot->arg = record->arg;
    slot->tile_x = record->tile_x;
    slot->tile_y = record->tile_y;
  }
}
