#include "adventure_layers.h"
#include "platform/asset_manager.h"
#include "platform/legacy_io.h"
#include "platform/mod_overlay.h"

// The replacement supplies the pixels. Indexed sprites and text still need
// the original PIC's leading M0/M1 packet. X0/X1 pictures have no palette.
bool adventure_original_palette(const char *path, RpBitsPalettePacket *palette)
{
  if (!shandalar_mod_contains(path))
    return false;
#ifdef __EMSCRIPTEN__
  if (shandalar_assets_fetch_base_blocking(path) != SHANDALAR_ASSET_READY)
    return false;
#endif
  // The legacy filesystem resolves case and paths below the ZIP overlay.
  FILE *file = fopen(path, "rb");
  if (!file)
    return false;
  RpBitsPalettePacket packet = {0};
  const size_t header = offsetof(RpBitsPalettePacket, entry_data);
  const size_t colors = 256 * 3;
  bool ok = fread(&packet, 1, header, file) == header &&
            (packet.signature == 0x304d || packet.signature == 0x314d) &&
            packet.block_size == colors + 2 && packet.first_index == 0 && packet.last_index == 255 &&
            fread(packet.entry_data, 1, colors, file) == colors;
  fclose(file);
  if (ok)
    *palette = packet;
  return ok;
}
