#include "adventure_imgui.h"
#include <imgui.h>
#undef NDEBUG
#include <cassert>
#include <cstdio>
static AdventureDebugDialog debug = {};
static int frame() {
  ImGui::NewFrame();
  int open = adventure_draw_debug(&debug);
  ImGui::Render();
  return open;
}
static int click(int x, int y) {
  auto &io = ImGui::GetIO();
  io.AddMousePosEvent(x, y);
  frame();
  io.AddMouseButtonEvent(0, true);
  frame();
  io.AddMouseButtonEvent(0, false);
  return frame();
}
int main() {
  ImGui::CreateContext();
  auto &io = ImGui::GetIO();
  io.IniFilename = nullptr;
  io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
  io.DisplaySize = ImVec2(640, 480);
  unsigned char *px;
  int w, h;
  io.Fonts->GetTexDataAsRGBA32(&px, &w, &h);
  for (auto &p : debug.magic)
    p = "Magic";
  for (auto &p : debug.lairs)
    p = "Lair";
  debug.creature_count = 3;
  debug.creatures[1] = {"a ", "Hidden", 0};
  debug.creatures[2] = {"a ", "Creature", 3};
  debug.lair = -1;
  // Use the default font at the smallest common Adventure resolution.
  frame();
  frame();
  // Reveal and toggle the first world magic twice. Enabling it clears its city.
  assert(click(99, 47) && debug.reveal);
  assert(click(341, 76));
  assert(click(100, 101) && debug.magic_bits == 1 && debug.enabled_magic == 1);
  assert(click(100, 101) && debug.magic_bits == 0 && debug.enabled_magic == 1);
  // A full encounter table blocks selection. Tier zero is never offered.
  assert(click(250, 76));
  assert(click(110, 142) && !debug.creature);
  debug.has_free_slot = 1;
  assert(!click(110, 121) && debug.creature == 2);
  // Lair zero is a valid selection.
  assert(click(130, 76));
  assert(!click(110, 99) && debug.lair == 0);
  io.AddMouseButtonEvent(1, true);
  frame();
  io.AddMouseButtonEvent(1, false);
  assert(!frame());
  io.AddKeyEvent(ImGuiKey_Escape, true);
  assert(!frame());
  ImGui::DestroyContext();
  puts("Passed");
}
