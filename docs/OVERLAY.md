# Eden launcher overlays in TokaZerk colours

The Eden launcher draws its own overlays over the game: FCT, cast bar, compass, buffs, maps, shop and quest windows and more. The script [build_overlay.py](../assets/overlay/build_overlay.py) gives them the colours and the font of the TokaZerk UI. The colours come from [COLOURS.md](COLOURS.md).

The overlay files are not part of this repo. They are in the launcher's settings folder, so you run the script once on every PC, and again after every launcher update.

## Use

Only Python 3 is needed, no extra packages.

```
python3 -B assets/overlay/build_overlay.py --dry-run   # show what it would do
python3 -B assets/overlay/build_overlay.py             # do it
```

On Windows, with Python from python.org, use `py` instead of `python3` (`py -B assets\overlay\build_overlay.py`). Without Python, use `TokaZerkOverlay.exe` from the release: the same script, built by [release.yml](../.github/workflows/release.yml) with PyInstaller on Windows, with the DAoC logo inside. A double click runs it without options and keeps the window open until Enter. Options work as with the script (`TokaZerkOverlay.exe --dry-run`).

| Option | Meaning |
|---|---|
| none | Finds the launcher on its own. Linux: the AppImage named in an `eden*launcher*.desktop` entry, else the newest `eden*launcher*.appimage` in `~/AppImages`, `~/Applications`, `~/.local/bin`, `~/Downloads` or `/opt`. Windows: `resources\app.asar` under `%LOCALAPPDATA%\Programs`, `Program Files` or `Program Files (x86)`. It prints which launcher it uses. |
| `--appimage PATH`, `--asar PATH` | Use this AppImage, or this `resources/app.asar`. |
| `--overlay PATH` | Write to this folder. Default `~/.config/eden-launcher/overlay/`, on Windows `%APPDATA%\eden-launcher\overlay\`. |
| `--palette FILE` | Take the colours from a JSON file (see below). |
| `--write-palette FILE` | Save the built-in palette as JSON, as a starting point, and stop. |
| `--logo PATH`, `--no-logo` | PNG for the middle of the compass, or none. Default: [daoc_logo.png](../assets/psd-files/tokazerk/daoc_logo.png) of the repo. Without the file the compass gets no logo, and the script says so. |
| `--dry-run` | Only report, write nothing. |
| `--share DIR` | Write share codes and the compass folder to `DIR` instead of the overlay folder (see [Sharing](#sharing)). |
| `--profile NAME` | Launcher profile whose options (compass style, sizes …) go into the share codes. Default: `default`. A character profile is `char:Name`. |
| `--characters DIR` | Folder with the game's character files, when the script does not find it. On its own it looks in `%APPDATA%` (Windows), in the Wine prefix the repo lies in, and in the Wine and Proton prefixes from the launcher's `config.json` (`winePrefix`, `protonPrefix`). |
| `--no-characters` | Leave the character files alone. |

Before it writes, the script copies the folder to `overlay-backup-<date>` next to it. To undo, copy that folder back.

**Window alpha of the game.** Our windows are made for the values of Eden's `default.ini` (68 for most windows, chat Main 58 and Combat 38, clock 38). Characters the client set up without them have its built-in 100 everywhere and look darker (about 94 % instead of 76 %). The script sets Eden's values for these characters. It only touches files in which all these windows are still at 100, so own settings stay. The Summary window should be solid (100), but `default.ini` has it at 68 in every resolution. The script raises it to 100 as long as all the other windows still have Eden's values, as on a new character that has logged out once. A chat window shows the alpha of its active tab, so every chat tab still at 100 also gets the alpha of the Main or Combat tab it shares a window with (same place and size). Without that the window turns dark as soon as you click Group or Guild. Close the game first, it writes its values back when a character logs out. The old files go to `eden-backup-<date>` next to the folder `eden`.

### Palette file

[palette.json](../assets/overlay/palette.json) holds **every** colour the script writes: 59 names, the FCT included. With it the current look can be rebuilt **1:1**. The FCT preset states all of its colours, so nothing depends on the launcher's defaults.

```json
{
  "palette":   { "teal": "#38a59d", "gold": "#e2b862", "fct_miss": "#c0c0c0", "...": "..." },
  "overrides": { "maps.css": { "--maps-dark-accent": "#e2b862" } },
  "presets":   { "fct": { "--font-size-base": "40px" } }
}
```

- `palette`: named colours. Names that are left out keep their built-in value. An unknown name stops the script, which catches typing errors.
- `overrides`: single variables per module file, on top of the palette.
- `presets`: single variables of the FCT, Action, Perf and Fight presets.

Without `--palette` the script uses the same values as `palette.json`. If you change a colour in the script, run `--write-palette assets/overlay/palette.json` again so that both stay the same.

### Launcher settings

These are not colours, but they are part of the look. In the launcher's overlay settings:

1. Set **Design** to **Eden - Dark** for every module that offers it. That is the default.
2. Preset of **FCT, Action, Perf and Fight**: leave it at the default, or pick **custom**. Both show our colours.
3. Compass: **Style** "Round dial", **Cardinal size** and **In-between size** 155 %. Ring and logo only exist in "Round dial".
4. Group Pets: **Dense** on, **Tint** 100 %. The tint then fills the whole row in health red, like the mini group of the UI.

**When the launcher reads the files:** It reads the module files and presets when the overlay starts, which happens when the game starts. A run of the script while the game is running only shows at the next game start.

**Customize Overlays:** The launcher's own customizer saves its values into the same `<module>-presets/custom.css` files that the script writes. The next run of the script overwrites them. To keep a value you set there, put it into `palette.json` (or `presets`) as well.

## How it works

- A `<module>.css` in the settings folder replaces the file the launcher ships. So the script always starts from the files of the **current** launcher (in `resources/app.asar` → `resources/overlay/`), not from what is in the folder.
- In each module it adds our values at the end of the **first** `:root { … }` block. The customizer in the launcher reads only that block. A later declaration wins, so the launcher's defaults stay above ours and can be compared. For Eden - Dark it sets the `dark` twins (`--c-dark-text`, `--maps-dark-bg`, `--sh-dark-…`, …). In modules without a design switch it sets the base names.
- The font: `--font-title` and `--font-body` become `'Toka'`. The launcher ships Toka as IBM Plex Sans, the font of the UI. The launcher deletes copies of its shared files (`base.css`, `fonts.css`, the helper scripts) from the overlay folder within a minute. So the font cannot go into `base.css`: every file the script writes ends with a small `:root` block for the font, and the four presets carry it too. Many rules name Inter, Rajdhani or Cinzel directly or in variables of their own (`--sans`, `--serif`, `--num`): `fixed_fonts()` puts Toka there. Toka's figures are wider than Rajdhani's, so `CRAFTING_RULES` makes room in the profession list of the crafting window.
- The market results have their column titles in the launcher's "upgrade" green. `RESULTS_RULES` makes them silver, like in the other shop windows.
- `shop.css` holds the `--sh-*` colours that the shop, item and dialog windows paint with: prism, currency, merchant, vault, market, auction, siege, quest dialogs.
- Some windows paint with fixed colours in their rules instead of variables: the launcher's bright teal (`#4BEACC`, `#5EEAD4`, `#35DCFF` …) for active tabs, toggles and "ready" marks, and bluish slate for surfaces. In the files in `LITERAL_FILES` the script rewrites these values, but never `url()`, and custom properties only in `VAR_FILES` (Explorer and online market, without the category colours `--fam`). A teal accent becomes Eden teal `#38A59D`. Dark or pale teal and slate become the neutral grey of the same brightness, so stacked surfaces keep their contrast. The launcher's other golds (`#F5D79B`, `#F0D492`, `#D2B268`) become `#E2B862`; there is no second gold tone. Other hues (realms, item quality, compare arrows, warnings) stay as they are. That covers, among others, the shop, market, merchant, quest and currency windows, the Explorer, the maps, the cast bar and the item windows.
- Shop, item, currency and map windows fix their opacity in the rule (0.76 to 0.92). `fixed_opacity()` gives them the alpha of `bg` (75 %), and the map's side rails the alpha of `well`. The launcher's opacity sliders still work on top. Perf (50 %), notify (85 %) and tooltip (95 %) take their opacity only from their slider.
- A few modules declare colours on an element instead of the first `:root`: `#tasks` in timed-missions, `#prism`, the Explorer's panels, `.ic-panel` and the Eden - Dark block of the item card. The customizer does not see them, so `scoped_vars()` rewrites these variables in place, wherever the module declares them (comments are left alone).
- FCT, Action, Perf and Fight get their colours in `<module>.css`, which the launcher shows by default, and as `<module>-presets/custom.css` for players who picked the preset "custom".
- The options of the compass (Round dial, 155 %) and of Group Pets (dense, tint 100 %, glow pulse) go into `profiles/<profile>/<module>.vars-values.json`. Options the player has already set are kept (`write_options()`).
- The compass also gets the rules for the look of the UI compass (see below).
- Copies of launcher files that the script does not write (old `.css`, `.vars.json`, `.geometry.json`, `crafting.wasm` …) are removed. They only hide the newer files of the launcher. That was why the compass broke in December 2026.
- If a module no longer has a variable, the script prints `no longer declares …`. Then look up the new name in that module and change it in `make_theme()` or in `overrides`.

**Left alone on purpose:** markers on the maps, the Sned skins of the compass, item-compare, the status colours of crafting items, the class and skill colours of cooldowns. They have to stand out on the game picture. The FCT takes the nearest UI colours, only critical hit, critical heal, immune and miss keep their own (`fct_…` in the palette).

## Colours

| Purpose | Colour |
|---|---|
| Panel background | `rgba(21, 21, 21, 0.75)` (`#151515`, like the windows) |
| Opaque panel floors | `#151515` |
| Tooltips and overlays on the map | `rgba(12, 12, 12, 0.96)` (`#0C0C0C`) |
| Raised panels, cards, tiles | `#1C1C1C` |
| Inputs, wells, map frame | `#0A0A0A` (`rgba(10, 10, 10, 0.25)` on top of a panel) |
| Frames | silver at 0.35, soft lines at 0.15 |
| Labels, secondary text | `#CCCDD2` silver |
| Body text | `#E5E5E5` |
| Titles, names | `#FFFFFF` |
| Faint text | `#808080` |
| Headings, values, active state, map accents | `#38A59D` Eden teal |
| Hover and highlight of teal (`--teal-hi`, Explorer hover, online mark) | `#5FC4BC`, lighter `#87D6CF`; the foot of teal button gradients `#2A7F79` |
| Quest names, rewards, column titles | `#E2B862` gold |
| Warnings, debuffs, failures, losses | `#C22F2F` |
| Success, wins | `#3C9A46` |
| Bars | Health `#721010`, endurance `#1C7507`, power `#F1D032`, cast and pool `#1F4169`, pet and charges `#93541C` |
| Realms | Albion `#C22F2F`, Midgard `#3F6FD8`, Hibernia `#3C9A46` |
| Mez / disease / nearsight | `#00FFFF` / `#FD8F4D` / `#D19DFB` |
| Font | `'Toka'` |

Which variable gets which palette colour is in `make_theme()` in [build_overlay.py](../assets/overlay/build_overlay.py). To change a colour, change it in a palette file and run the script with `--palette`.

## Compass

The compass looks like the UI compass from `compass.xml` (`tokazerk_compass`), in the **Round dial** style. The other styles only get the colours.

| Part | Colour |
|---|---|
| Disc | `#0A0A0A`, alpha 150 |
| Rim, letters, DAoC logo | `#CCCDD2` |
| Letters between N, E, S and W | silver at 0.67 |
| Ring at 12 o'clock (view direction) | `#E2B862` on `#0A0A0A` |
| Marker for the way the character faces | `#38A59D` |
| Waypoint / rally point | `#F1D032` / `#FFFFFF` |

The size of the whole dial is one variable, `--c-dialscale` (ours: 0.5 = 80px, the launcher's 160px is 1). Ring, logo, letters and the window box follow it. Up to 0.65 NE, SE, SW and NW cannot be read, so they are dots, as in the UI. To change the size, set it in a palette file, `"overrides": { "compass.css": { "--c-dialscale": "0.7" } }`, or in `make_theme()`.

N is not coloured, as in the UI. The script (`COMPASS_RULES`) turns the view pointer into a ring. The ring sits behind the letters and is sized from the cardinal size, so the front letter sits inside it. Its centre is at radius `64 - 8 × cardscale`: the label arm is 60px, and the letter sits 4px past it. The logo is a CSS mask made from [daoc_logo.png](../assets/psd-files/tokazerk/daoc_logo.png) in silver. It is hidden while the degrees readout is on. In the UI the logo turns red in combat. The overlay cannot do that, because it does not know whether you are in combat.

## Sharing

`python3 assets/overlay/build_overlay.py --palette assets/overlay/palette.json --share assets/overlay/eden-share` writes [eden-share/](../assets/overlay/eden-share/):

- `share-codes.txt`: one share code per overlay, in the format of the launcher's **Copy settings**. Apply one with Customize Overlays → the overlay → Tools → **Import settings** → paste → **Save Changes**. A code is base64 of `{"version", "overlay", "vars", "customVars"}`. It carries only the values that differ from the launcher's defaults: the variables of the first `:root` and the options of the overlay (from the profile).
- `compass/`: what a code cannot carry, for the Eden developers: `compass.css` (the launcher's file with our values and rules), `compass-tokazerk.css` (only our variables and rules) and a README.

Not in the codes: the compass ring and logo, the rewritten fixed colours, the variables of `scoped_vars()`, the font, and the shop and item-card windows, which have no customizer of their own.

