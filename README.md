# Asur Unity: Shared Unique Buildings & Imrik's Dragons

A Total War: WARHAMMER III mod for the High Elves. Every High Elf faction can build the unique buildings that were locked to a single legendary lord, and Imrik's five dragons become Regiments of Renown.

- **Pack:** `asur_unity.pack` (built from this repo)
- **Thumbnail:** `workshop/asur_unity.png`
- **Workshop category:** Campaign

---

## Repo layout

| Path | What it is |
|---|---|
| `src/db/<table>.tsv` | One TSV per DB table, one row per line. Edit these to change the mod's data. |
| `src/text/asur_unity.loc.tsv` | Building names (key, text, tooltip). |
| `src/script/asur_unity.lua` | Campaign script that puts the dragons into the Regiments of Renown pool. |
| `tools/tables.py` | Binary layout (version + columns) of every table, from the RPFM WH3 schema. |
| `tools/build.py` | Builds the pack from `src/`. |
| `tools/pack_writer.py` | Minimal PFH5 pack writer (DB tables, loc, scripts). |
| `workshop/` | Steam Workshop description (BBCode) and thumbnail. |
| `build/` | The generated pack (not committed). |

## Building

Needs Python 3 and `make` (on Windows: Git Bash with make, or run the Python command directly).

```
make            # build/asur_unity.pack
make install    # build, then copy the pack + thumbnail into the game's data folder
make clean      # delete build/
```

Without make: `python tools/build.py`.

If your Python command is `python3`, use `make PYTHON=python3`. If your Steam library isn't in the default place, use `make install DATA_DIR="D:/SteamLibrary/steamapps/common/Total War WARHAMMER III/data"`.

Builds are deterministic: unchanged sources give a byte-identical pack, so git only shows real changes.

### Editing the TSVs

- Open them in Excel, Google Sheets (import with **Tab** as separator) or VS Code with the Rainbow CSV extension. Save as tab-separated, UTF-8.
- Column names and order must match `tools/tables.py`; the build stops with a clear message if they don't.
- Booleans are `true` / `false`. An empty cell is an empty string (or "not set" for optional columns).
- After a game patch, open the built pack in RPFM and run Diagnostics. If a table's version changed, update its entry in `tools/tables.py` (the RPFM schema has the new layout) and add/remove the matching TSV column.

---

## What it does

### Shared unique buildings

| Building | Originally | Unlocks |
|---|---|---|
| Aesanar Camp | Nagarythe (Alith Anar) | Shadow Warriors, Shadow-walkers |
| World Root Entrance (Dormant / Withered / Revived) | Avelorn (Alarielle) | Dryads, Tree Kin, forest spirits. Only in regions with a World Root slot. |
| Handmaidens' Gallery (Alarielle's version) | Avelorn (Alarielle) | Replaces the generic Handmaidens for all High Elves |
| Mistwalkers' Sanctum / Keep / Citadel | Yvresse (Eltharion) | Mistwalker units |

### Imrik's dragons as Regiments of Renown

All High Elf factions can recruit the five dragons Imrik faces when taming, one of each, at vanilla costs.

| Dragon | Lord rank | Cost | Upkeep |
|---|---|---|---|
| Sun Dragon | 30 | 2,000 | 425 |
| Forest Dragon | 35 | 2,100 | 450 |
| Moon Dragon | 40 | 2,300 | 500 |
| Star Dragon | 45 | 3,400 | 600 |
| Black Dragon | 50 | 2,200 | 525 |

Imrik's own dragon taming is unchanged.

---

## Requirements

- Total War: WARHAMMER II content (for Imrik and Alith Anar): the dragons and the Aesanar Camp
- **The Queen & The Crone**: World Root Entrance, Handmaidens' Gallery
- **The Warden & The Paunch**: Mistwalkers' buildings

Content you don't own stays locked through the game's normal ownership checks.

## Compatibility

- Only adds new rows. No vanilla rows are overwritten.
- Battle stats come from the existing boss dragon units, so overhauls such as SFO apply automatically. Campaign costs are vanilla.
- Start a new campaign, and keep the mod enabled for the whole campaign.

---

## How it works

### Buildings (`src/db/building_culture_variants.tsv`)

A faction-unique building can only be built by factions that have a matching row in `building_culture_variants`. In vanilla, these rows name a specific faction. The mod adds copies of them with the **culture, subculture and faction left blank**, so every faction can build the building.

The generic Handmaidens are disabled culture-wide with a `disables = true` row (overriding vanilla's culture row), so Alarielle's version replaces them rather than appearing alongside them.

### Dragons

The mod adds five new units, `asur_unity_hef_mon_<colour>_dragon_imrik_ror`. Each one points to the vanilla `wh2_dlc15_hef_mon_<colour>_dragon_imrik_boss` battle unit, so its model, card, name and battle stats come from the boss dragon.

| Table | Purpose |
|---|---|
| `main_units` | New unit rows copied from the vanilla boss rows. `is_renown = true`, `multiplayer_cap = 0`, `in_encyclopedia = false` |
| `mercenary_unit_groups` | One group per dragon, max 1 |
| `mercenary_pool_to_groups_junctions` | Adds the groups to `wh2_main_hef_units_of_renown_pool` (High Elf subculture) |
| `campaign_mercenary_unit_character_level_restrictions` | Lord rank needed to unlock each dragon |
| `units_to_exclusive_faction_permissions` | Allows the six High Elf faction keys |
| `units_to_groupings_military_permissions` | Adds the dragons to `wh2_main_hef` and `wh2_main_hef_imrik` |
| `src/script/asur_unity.lua` | On the first tick, adds each dragon to the `renown` pool for each High Elf faction. Runs once per campaign (saved value `asur_unity_dragon_rors_added`). |

The script is required: the database rows alone don't make the dragons appear in the Regiments of Renown panel.

The dragons show a brown badge instead of the purple one Imrik's regular dragons have. That comes from the boss battle units, not from a flag, and is purely cosmetic.

---

## Pitfalls

- **Pack type must be `Mod`.** A `Movie` pack is loaded automatically and never appears in the launcher's mod list. (`tools/pack_writer.py` always writes type Mod.)
- **Don't add banned tables.** For example, adding `main_unit_ownership_content_pack_junctions` makes the game crash on startup. RPFM flags these in Diagnostics.
- **`unit_variants.unit` points to a battle unit** (`land_units`), not a `main_units` key. Wrong keys there crash the game on startup.
- **Invalid references crash on startup.** Always open the built pack in RPFM and clear Diagnostics errors before testing. The "no reference column found" warnings come from the missing Assembly Kit and are harmless.
- **Table files must never be named `data__`**, or they replace the whole vanilla table. Here every table file is `!asur_unity`.

---

## Deploying

1. Build, then copy the `.pack` **and** its thumbnail into the game's data folder (`make install` does both):
   ```
   steamapps\common\Total War WARHAMMER III\data\
       asur_unity.pack
       asur_unity.png
   ```
2. Open the **CA launcher**, find the mod and click **Upload**. Pick the category (Campaign).
3. On the Workshop page, set the title (*Asur Unity: Shared Unique Buildings & Imrik's Dragons*) and paste `workshop/description.txt` with **Edit title & description**. Set the visibility.
4. To test, subscribe, **delete the local copies from `data`**, and start a new campaign.

Updates use the same steps: replace the files in `data`, then click **Upload** again. The launcher updates the existing Workshop item.

### Thumbnail rules

- It must be a **real PNG** with **exactly** the pack's name (`asur_unity.png`). Renaming a `.jpg` or `.jpeg` isn't enough. Open it in Paint and use **Save as → PNG**.
- Square, under 1 MB (e.g. 512×512 or 768×768).
- If the thumbnail is missing, the launcher upload fails with *"Unable to upload file … The file cannot be found on disk"*. To the user, the upload just looks stuck. Don't retry blindly, or you'll create duplicates. Check `launcher.log` and **Steam → Workshop → Your Files** first.

### Don't use SteamCMD

Items uploaded through SteamCMD (`workshop_build_item`) don't appear in the CA launcher's mod list, only in third-party managers. Always upload through the CA launcher.

---

## Testing checklist

- [ ] RPFM Diagnostics shows 0 errors
- [ ] The game starts with only this mod enabled
- [ ] As Tyrion (or another faction that doesn't own them), Aesanar Camp, the Mistwalkers buildings and Alarielle's Handmaidens can be built
- [ ] The World Root Entrance can be built after taking a World Root region
- [ ] The five dragons appear in the Regiments of Renown panel at the right ranks
- [ ] The game still works with SFO and your usual modpack
