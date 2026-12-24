#include "adventure_imgui.h"
#include <imgui.h>
#include <cstdio>

static bool draw_creatures(AdventureDebugDialog &debug)
{
  bool tiers[256] = {};
  for (int i = 1; i < debug.creature_count; ++i) {
    int tier = debug.creatures[i].tier;
    if (tier > 0 && tier < 256)
      tiers[tier] = true;
  }

  char label[128] = "All tiers";
  if (debug.tier)
    std::snprintf(label, sizeof(label), "Tier %d", debug.tier);
  ImGui::SetNextItemWidth(140);
  if (ImGui::BeginCombo("##tier", label)) {
    for (int i = 0; i < 256; ++i) {
      if (i && !tiers[i])
        continue;
      std::snprintf(label, sizeof(label), "Tier %d", i);
      if (ImGui::Selectable(i ? label : "All tiers", debug.tier == i))
        debug.tier = i;
    }
    ImGui::EndCombo();
  }
  if (!debug.has_free_slot)
    ImGui::TextDisabled("All encounter slots are occupied.");

  bool selected = false;
  ImGui::BeginDisabled(!debug.has_free_slot);
  if (ImGui::BeginChild("creatures")) {
    for (int i = 1; i < debug.creature_count; ++i) {
      const auto &entry = debug.creatures[i];
      if (entry.tier <= 0 || entry.tier >= 256 || (debug.tier && debug.tier != entry.tier))
        continue;
      std::snprintf(label, sizeof(label), "Tier %d    %s%s", entry.tier, entry.article, entry.name);
      ImGui::PushID(i);
      if (ImGui::Selectable(label)) {
        debug.creature = i;
        selected = true;
      }
      ImGui::PopID();
    }
  }
  ImGui::EndChild();
  ImGui::EndDisabled();
  return selected;
}

int adventure_draw_debug(void *state)
{
  auto &debug = *static_cast<AdventureDebugDialog *>(state);
  const ImVec2 size = ImGui::GetIO().DisplaySize;
  ImGui::GetBackgroundDrawList()->AddRectFilled(ImVec2(0, 0), size, IM_COL32(0, 0, 0, 125));
  ImGui::SetNextWindowPos(ImVec2(size.x * .5f, size.y * .5f), ImGuiCond_Always, ImVec2(.5f, .5f));
  ImGui::SetNextWindowSize(ImVec2(size.x < 500 ? size.x - 24 : 476,
                                  size.y < 544 ? size.y - 24 : 520));
  bool open = true;
  if (ImGui::Begin("Adventure DEBUG", &open, ImGuiWindowFlags_NoCollapse |
                   ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoMove)) {
    bool reveal = debug.reveal != 0;
    if (ImGui::Checkbox("Reveal all world info", &reveal))
      debug.reveal = reveal;
    ImGui::SameLine();
    ImGui::TextDisabled("Enables map teleport");
    ImGui::Separator();
    if (ImGui::BeginTabBar("actions")) {
      if (ImGui::BeginTabItem("Encounter Lair")) {
        if (ImGui::BeginChild("lairs")) {
          for (int i = 0; i < IM_ARRAYSIZE(debug.lairs); ++i) {
            ImGui::PushID(i);
            if (ImGui::Selectable(debug.lairs[i])) {
              debug.lair = i;
              open = false;
            }
            ImGui::PopID();
          }
        }
        ImGui::EndChild();
        ImGui::EndTabItem();
      }
      if (ImGui::BeginTabItem("Encounter Creature")) {
        if (draw_creatures(debug))
          open = false;
        ImGui::EndTabItem();
      }
      if (ImGui::BeginTabItem("World Magic")) {
        for (int i = 0; i < IM_ARRAYSIZE(debug.magic); ++i) {
          bool enabled = (debug.magic_bits & (1 << i)) != 0;
          ImGui::PushID(i);
          if (ImGui::Checkbox(debug.magic[i], &enabled)) {
            debug.magic_bits ^= 1 << i;
            if (enabled)
              debug.enabled_magic |= 1 << i;
          }
          ImGui::PopID();
        }
        ImGui::EndTabItem();
      }
      ImGui::EndTabBar();
    }
  }
  ImGui::End();
  return open && !ImGui::IsKeyPressed(ImGuiKey_Escape) &&
         !ImGui::IsMouseReleased(ImGuiMouseButton_Right);
}
