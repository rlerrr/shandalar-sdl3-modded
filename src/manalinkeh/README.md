# Static ManalinkEh fork

This directory integrates the real October 2022 source from
`rlerrr/manalink3-src` commit `77d31488738e3895311dff9d85e17460f1200552`.
The previous recovered import at `c6797b6` and this checkout's later fixes and
tests were reconciled forward, preserving Git history. The SDL host originally
used the December 2020 tree at `cad36b4807cc7353754332a1697e2c97fd3ec9d5`.

All original card/helper C/C++ units are accounted for: 166 runtime units,
six comment-only set notes and 24 legacy reference units kept outside the build.
The static host retains its reviewed native/Wasm adapters, state ownership and
later fixes. See [the reconciliation record](../../docs/source-reconciliation/real-oct2022.md)
for the pinned checkpoint, per-file downstream patches and validation scope.

`ManalinkEh.asm` is the authoritative ordered list of 15,169 veneers. It is
input to the C registry generator; no injection assembly or DLL is loaded.
The excluded source aggregates listed in CMake remain historical references.

`mok_manalink_redirects.h` replaces the EXE jump patches with source mappings.
`shandalar_host_names.h` maps shared engine storage to its host owner. Typed
function/global declarations in `shandalar_exe_*.h` were resolved against the
MOK address annotations in `C:/dev/shandalar-decomp/Ghidra/mok.csv`.
EXE addresses are provenance, not runtime pointers.

Card extensions live in source-owned banks, including separate display banks.
Card copies preserve each destination's extension storage. The AI snapshots
save these banks and the imported rules, mana, and dice state by named fields;
they do not copy contiguous EXE address ranges.

Reconstruct the card registry using `tools/import_carddata_exe.py` with the
October 2022 `Magic.exe` and its adjacent `Cards.dat`. Original internal IDs,
null bindings, and sixteen dynamic slots are preserved. The reviewed Skyclave
Basilica pointer repair and Lurching Rotbeast cycling-handler correction are
recorded against the source executable and original card records.
See `tools/README.md` for reproduction commands.

The reconciled x64 game builds, all 266 enabled compiled native controls
pass, and the frozen 8,998-case native selection has zero unexpected outcomes.
Native and Wasm layout/predicate checks pass. Full-catalog before/after native
comparison and final Wasm validation are in progress; see the reconciliation
record for current results and remaining limits.
