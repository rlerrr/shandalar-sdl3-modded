# Printing catalog

Run from the repository root with a local Scryfall Default Cards export
(one object per line, JSON array, JSONL or gzipped JSONL). To refresh the
metadata and install the generated index in the configured asset directory:

```powershell
$bulk = Invoke-RestMethod https://api.scryfall.com/bulk-data/default-cards -UserAgent ShandalarSDL/1.0 -Headers @{Accept='application/json'}
Invoke-WebRequest $bulk.jsonl_download_uri -UserAgent ShandalarSDL/1.0 -OutFile out/default-cards.jsonl.gz
python tools/import_printings.py C:/dev/shandalar/Cards.dat out/default-cards.jsonl.gz tools/printing_ids.json out/printings --require-complete
if ($LASTEXITCODE -ne 0) { throw "Printing import failed" }
Copy-Item out/printings/printings.bin C:/dev/shandalar/
python tools/test_import_printings.py
```

Keep the first production registry (`tools/printing_ids.json`) under version
control. Always reuse it across builds. Each CSV ID maps to an append-only
list of printing UUIDs. Slot 1 is the first element. Missing UUIDs retain
their slots. Deleting or sorting this file can change the meaning of saves.
The importer aborts before writing if any card needs more than 1023 slots.

The generated `printings.json` maps CSV IDs to a main slot and printing
records. Slot 0 resolves to the main slot. Regular releases precede promos,
digital, oversized and alternate treatments. Within each group the earliest
release wins, with UUID as the tie breaker. Pass `--config overrides.json` to
override by CSV ID. For example, this excludes one card.

```json
{"exclude": ["24940"], "names": {}, "main": {}}
```

Use `names` to map CSV IDs to exact English face names and `main` to map
CSV IDs to preferred Scryfall printing UUIDs. Check `printing-report.json`
for exclusions, unavailable cards, alternate sources, unmatched names and
cards using at least 900 slots. The JSON catalog is an intermediate artifact.
The runtime needs only `printings.bin`. The PRN1 format stores each printing
once in preference order, with shared UTF-8 artist and set names, a binary
UUID, face and URL revision. The reader reconstructs the Scryfall URL.

## Coverage and packaging

You can omit the entire `CardArtManalink` directory when distributing
assets with the complete index. First use needs network access. A missing
or stale remote image can still fail even with a complete index.

The web workflows run `tools/build_printing_indexes.sh` after downloading
the database and menus, then reconfigure CMake to preload the index.
`--frozen` limits those builds to registered UUIDs, so build jobs cannot
assign conflicting slot numbers. `--require-complete` stops the import on
unexpected gaps. Refresh the registry without `--frozen` to adopt new printings.

The importer searches tokens separately from ordinary cards and indexes
combined split names as well as individual halves. Animated, bestowed and
other alternate forms reuse the underlying permanent's printing pool. For
tokens without their own illustration, see the source-card and related-art
mappings in `tools/printing_names.py`. The report's `alternates` entries
include the original name, match method and chosen target. A related image
is a visual substitute. The game still uses the original rules and ID.

Hidden IDs in the packed index exclude non-game records, avatars,
schemes and other unsupported formats from card pickers. Four unavailable
Arena introductions are tracked separately and checked again on each import.
They are Blinding Radiance, Goblin Bruiser, Ogre Painbringer and Titanic
Pelagosaur. No save slots or database IDs are removed.

## Campaign artwork selection

Place `printings.bin` beside `Shandalar.ini` in the asset
directory. Reconfigure and rebuild for the web after adding it. The index
lists CSV ID, permanent slot and menu set name in preference order. Use
`"sets": {"7ed": "Seventh Edition"}` in the overrides file to reconcile
Scryfall set names with local `Menus.txt` entries.

At startup the campaign evaluates each known set against the ordered
`[Sets]` rules. It skips ignored, disabled and unknown sets. Restrictions
on sale and choosing do not disqualify artwork. The first remaining slot
wins, trying an explicit main override before the usual release preferences.
`shandalar_card_pool_printing(csv_id, printing_id)` returns explicit copies
unchanged. Zero stays zero (catalog default) without set rules, without
an index or when no candidate qualifies. Only resolve this for display.
Keep the original zero in saves so future settings still apply.

Acquisition still uses the first rule matching **any** printing. To allow
Seventh Edition cards including earlier reprints, put `Seventh Edition=enable`
before `--=disable`.

## Artwork

The art index contains CSV ID, slot, main flag, UTF-8 artist credit,
Scryfall art crop URL and, when known, the expansion number from the
`Menus.txt` next to `Cards.dat`. Regenerate the index if the menu set
order changes. Full and small cards use the selected printing for frame and
symbol when the game has rarity data for that set. Explicit printing slots
take priority over a set preview, which takes priority over the campaign
default. Only matched art is requested, with four concurrent
requests and up to 96 decoded crops. Full cards display the artist and
Wizards copyright. ZIP artwork overrides take priority. After a failed
download the loader waits a minute before retrying, without issuing a
second request to the legacy JPEG host.
Remove the packed index and restart to return to the legacy path exclusively.

Native downloads use WinHTTP on Windows and libcurl on other native builds.
Install the libcurl development package there. The native cache uses SDL's
preference directory (`Shandalar/CardArt`). Browser builds use Emscripten
Fetch persistence. Neither requires a bulk JPEG collection.

For an optional native integration test, run `cardart_name_table_test --live
<absolute-path-to-Cards.dat>` from a test directory with the packed index,
`Menus.txt`, `Rarity.dat` and a `Shandalar.ini` enabling Seventh Edition
followed by `--=disable`. The test checks the entire catalog for resolvable
visible entries and loads five representative images, then clears the
surface cache and checks them again with network fetches disabled.
