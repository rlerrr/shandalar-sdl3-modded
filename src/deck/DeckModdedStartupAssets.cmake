# Assets fetched during deck-modded startup before the first per-card art request.
# Keep CardArtManalink out of this list so individual card images remain lazy-loaded.
set(deck_modded_startup_assets
  duelart/modern.dat
  duelart/moderndfcfront.dat
  duelart/moderndfcback.dat
  duelart/classic.dat
  duelart/timeshift.dat
  duelart/futureshift.dat
  duelart/planeswalker.dat
  duelart/planeswalkerdfcfront.dat
  duelart/planeswalkerdfcback.dat
  duelart/vehicle.dat
  duelart/token.dat
  duelart/scheme.dat
  duelart/plane.dat
  duelart/vanguard.dat
  duelart/conspiracy.dat
  dbinfo.dat
  watermarks.csv
)
