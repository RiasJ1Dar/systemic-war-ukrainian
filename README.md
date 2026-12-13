# Systemic War — Ukrainian translation (`uk_ua`)

A complete community translation of **Systemic War Multiplayer Playtest** into Ukrainian, offered to
Play of Battle for official inclusion in the game. Free to use in Systemic War, no strings attached.

- **2043 strings** in 68 localization files, 100% of the translatable text
  (made against Steam build RtsRelease_pob_4189_0x0.6440.fa5bf36ffa0_rc_il2cpp_strip_m3, translation version 2026.12.13-62131ce).
- Plus 423 texts that live outside the localization files (UI assets, C# literals, a texture),
  listed in [HARDCODED.md](HARDCODED.md).
- Tested in game: screenshots below.

![How the translation fits into the game](docs/integration.svg)

## Add it to the game in 3 steps

1. **Localization files.** Run, from this repository:

   ```
   python tools/add_uk_ua.py "<project>/…/Noobz/localization"
   ```

   It adds a `uk_ua` locale (with `id`, `translation`, `modificationDate`) to every translated entry
   and does not touch anything else: `en_gb`, `pl_pl`, `db_db`, indentation, BOM and line endings stay
   byte-for-byte the same, so the diff only adds lines. Add `--dry-run` to see the report first.
   Keys that are not in your build are listed and skipped. Run it again after an update: existing
   `uk_ua` texts are updated in place. The script needs Python 3.8+ and nothing else.
2. **Language option.** Add Ukrainian (`uk_ua`, «Українська») to the language list in settings.
3. **Cyrillic font.** Oxanium has no Cyrillic, so without a fallback Ukrainian text shows as empty
   boxes. [`fonts/`](fonts) has ready files (SIL Open Font License 1.1):
   - `Oxanium-UA-*.ttf`: Oxanium with Cyrillic letters taken from *Exo 2* of the same weight, lowercase
     scaled to Oxanium's x-height. A drop-in replacement for the five Oxanium weights.
   - `Exo2-*-cyr.ttf`: just the Cyrillic glyphs of Exo 2, if you prefer a TMP / UI Toolkit fallback.

   That covers the localization files. For a fully Ukrainian UI, also give keys to the texts in
   [HARDCODED.md](HARDCODED.md).

## What's in here

| Path | What |
|---|---|
| `translation/**.json` | `{"<entry key>": "<Ukrainian text>"}`, same file names and folders as `Noobz/localization`. No game text. |
| `tools/add_uk_ua.py` | Merges `translation/` into your localization files (see above). |
| `HARDCODED.md` | Strings baked into scenes, UXML/TMP assets, C# literals and the boot-screen texture, with Ukrainian versions. Long English texts are cut to the first 40 characters: search your project for them. |
| `fonts/` | Fonts with Cyrillic (OFL 1.1, see `fonts/OFL.txt`). |
| `GLOSSARY.md` | Terminology of the translation (in Ukrainian): Ukrainian Armed Forces terms, 2019 orthography. |
| `screenshots/` | The game running with this translation. |
| `docs/integration.html` | The diagram above, interactive, with links to the files here. |

## Notes

- **Length.** Ukrainian runs 15–30% longer than English. Tight buttons already use short forms
  (stances «Вогонь / У відповідь / Не стріляти», toggle «ТАК / НІ»).
- **Placeholders.** `{0}`, `<color=…>`, `<b>`, `\n` are kept exactly as in English.
- **Left in English on purpose:** the EULA, unit and weapon model names (Leopard 2A6, Griffon…), the
  developer performance overlay, the "Dev" map.
- **Uppercase.** Where the English source is in capitals the Ukrainian text is too; Cyrillic does not
  need special casing rules.

## Screenshots

![main-menu](screenshots/main-menu.jpg)

![multiplayer-room](screenshots/multiplayer-room.jpg)

![battle-hud](screenshots/battle-hud.jpg)

![health-warning](screenshots/health-warning.jpg)

## Contact

Open an issue in this repository. The translator is happy to update the files for new builds and to
check the result in game.
