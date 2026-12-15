# Shandalar adventure saves

Each adventure slot uses one `MAGICx.SVE` file. Slot 3 is Continue. Manual slots are 4 through d in hexadecimal. The description, map and portrait travel with the file. Old `.map`, `.fce` and `saveDescs` files are ignored. Existing legacy saves are incompatible. Saving to the same slot replaces the old `.SVE`.

## Editing a save

Each owned copy has a card-local `printing_id` (0 for the main printing,
1–1023 for stable catalog slots) and a reserved `foil` flag. Missing fields
decode as main and non-foil. Older builds can discard these fields on resave.

From the repository root, with Python and `grpcio-tools` installed, run

```sh
python tools/sve.py decode MAGIC4.SVE slot.json
# Edit slot.json in a text editor.
python tools/sve.py encode slot.json MAGIC5.SVE
```

Choose an unused destination or back it up first. The converter replaces the destination. It checks the header on decode and image sizes on encode. The game also checks capacities and resolves card references. Use a matching schema because JSON conversion drops unknown Protobuf fields.

* `gold` and `food` are ordinary integers. Default-valued fields can be absent from JSON.
* Each entry in `collection` represents one copy, including duplicates. Use the external `csv_id`. Bit 0 of `deck_membership` selects deck 0, bit 1 selects deck 1, and bit 2 selects deck 2. For example, `{"csv_id":239,"deck_membership":5}` puts a Swamp in decks 0 and 2. Zero means collection only. The current engine accepts 500 copies and three decks.
* `active_deck` is zero-based. The engine derives availability from membership and discards transient selection flags.
* `map` and `portrait` are indexed pixel buffers encoded as base64 in JSON. Keep them intact.

## Wire format

The first eight bytes are ASCII `SHANDSVE`. The next four bytes are the little-endian container version (1). Everything after byte 12 is one uncompressed [sve.Adventure message](../src/shandalar/save/adventure.proto). There is no length field or checksum. Damage that leaves a structurally valid message can go undetected.

The loader checks the header and decodes into temporary storage before changing campaign state. Native builds replace the destination after closing a sibling temporary file. Emscripten writes the assembled buffer directly to the destination and closes it through the existing browser persistence layer.

Adventure slots checkpoint the campaign between duels. They do not capture live engine callbacks, AI speculation or in-progress matches. Standalone duel files keep their separate serialization.

## Evolving the schema

Add fields with fresh numbers and safe defaults. Reserve deleted numbers and names. Use presence when zero is meaningful and absence has a different default. Bump the container version only when older readers cannot safely interpret the payload. Unknown fields are skipped and are lost on resave by an older build.

The limits in [adventure.options](../src/shandalar/save/adventure.options) bound decoding into C arrays. Increase the matching runtime capacity and regenerate the bindings together. Preserve slot order for indexed world records. Town shop cards and dungeon treasure use CSV IDs with -1 for empty. Some encounter and journal fields retain game-specific numeric codes.

The checked-in [Nanopb runtime](../src/shandalar/save/nanopb/LICENSE.txt) is from release 0.4.9.3. Normal builds need no generator. To regenerate, install `nanopb==0.4.9.3` and `grpcio-tools`, then run from `src/shandalar/save`

```sh
python -m grpc_tools.protoc -I. --descriptor_set_out=../../../out/adventure.pb adventure.proto
python -m nanopb.generator.nanopb_generator ../../../out/adventure.pb
```

Build and run `adventure_save_test` in a Windows test build. Passing an output filename to the test also emits a synthetic checkpoint for converter testing.
