# Shandalar SDL3
A port of the 1997 video game [Magic: the Gathering](https://en.wikipedia.org/wiki/Magic:_The_Gathering_(1997_video_game)) by MicroProse (Version 1.3, English).  With integrated mod support and new cards integrated from the fan "Manalink 3" project.

This repository does **not** contain any game assets. Local builds require game data. Release downloads include the game data.

Play in your browser [here](https://mods.shandalar.dev/)

Based off the original SDL3 port [here](https://github.com/rlerrr/shandalar-sdl3)

Incorporates a reconstructed source tree of the Manalink 3 project from [here](https://github.com/rlerrr/manalink3-src)

## Adventure artwork

Keep the original filename and path in your mod ZIP. For example, export a 640x480 image as PNG, JPEG, or BMP and name it `menubak.pic` to replace the opening background. Adventure detects the format from the file contents. Original game pictures still work.

Match the original pixel dimensions and sprite sheet layout. Use RGBA PNG for transparent sprites and buttons. JPEG works well for opaque backgrounds. Keep palette resources such as `advfac64.pic` in their original format because indexed text and sprites still use them.

## Building
Batch files are available for building the currently tested toolchains.  They expect their respective toolchains to be installed at their default locations.

For Windows, run `clang64.bat shandalar` to build both `shandalar.exe` and `magic.exe`, or `clang64.bat magic` to build only Magic Duel. Both commands use `out/bin/shandalar-clang-x64`. The same arguments work with the other Windows toolchains.

* `clang.bat` and `clang64.bat` use LLVM and MSVC's STL for x86 and x64 respectively.
* `emscripten.bat` Builds a 32bit WebAssembly binary.  This is batteries-not-included, so a harness is needed to also serve assets properly.  Currently requires `emsdk_env.bat` to be ran in advance.
* `build-macos.sh` Builds `Shandalar.app` and `Magic Duel.app` (Apple Silicon or Intel) in the repository root.  Uses game data from `../Manalink` by default (set `SHANDALAR_ASSET_DIR`, or pass `--bundle-assets` to copy it into the apps).  Requires the Xcode command line tools, CMake 3.24+, Ninja and Python 3.
* `build-android.sh` builds Shandalar for Android 7 or newer in `build-android/shandalar.apk`. Use `--bundle-assets` to include game data, `--install` to install the APK, or `--push-data` to install and copy data separately. Set `SHANDALAR_ANDROID_ABIS` to override the arm64 default.
* `build-ios.sh` builds `build-ios/Shandalar.app` for iOS 15 or newer with Xcode. Use `--team ID` for signing, `--install` for a connected device, `--simulator` for the simulator or `--ipa` for an unsigned `build-ios/Shandalar.ipa`.
* Both mobile scripts accept `--bundle-assets` with `SHANDALAR_ASSET_DIR` (default `../Manalink`). Set `SHANDALAR_EXTRA_ASSET_DIR` to a Shandalar installation to supply missing adventure decks, faces and other assets. Without bundled data, choose a game ZIP at first launch.

* Problem reports (Android and iOS): when a game crashes or freezes, or the player chooses "Report a problem...", the app offers to file a GitHub issue in the player's name; the same problem again goes to the issue it already has.  `SHANDALAR_REPORT_REPO=owner/name SHANDALAR_REPORT_CLIENT_ID=Iv... ./build-android.sh` (or `./build-ios.sh`) sets where; see `src/android/REPORTS.md`.  Without these, players can only share the report's text.  `tools/read_report.py` finds the source lines of a report from one of the last few builds.

## License

Original contributions to Shandalar SDL3 are licensed under the [MIT License](LICENSE), to the extent the contributors hold rights in them. This grant does not cover the original game's assets or trademarks; their rights remain with their respective owners. Third-party code retains its own licenses.
