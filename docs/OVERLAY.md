# Eden launcher overlays in TokaZerk colours

The Eden launcher draws its own overlays over the game: FCT, cast bar, compass, buffs, maps, shop and quest windows and more. The script [build_overlay.py](../assets/overlay/build_overlay.py) gives them the colours and the font of the TokaZerk UI. The colours come from [COLOURS.md](COLOURS.md).

The overlay files are not part of this repo. They are in the launcher's settings folder, so you run the script once on every PC, and again after every launcher update.

## Use

```
python3 -B assets/overlay/build_overlay.py --dry-run   # show what it would do
python3 -B assets/overlay/build_overlay.py             # do it
```

- On Linux the script reads the launcher from `~/AppImages/eden_launcher.appimage` (`--appimage PATH` for another place). On Windows give the launcher's `resources\app.asar` with `--asar PATH`.
- It writes to `~/.config/eden-launcher/overlay/`, on Windows `%APPDATA%\eden-launcher\overlay\` (`--overlay PATH` for another folder).
- Before it writes, it copies the folder to `overlay-backup-<date>` next to it. To undo, copy that folder back.

Then, in the launcher's overlay settings:

1. Set **Design** to **Eden - Dark** for every module that offers it.
2. Set the preset of **FCT, Action, Perf and Fight** to **custom**.

With hot reload on, open overlays update at once. New preset files need a restart of the launcher.

## How it works

- A `<module>.css` in the settings folder replaces the file the launcher ships. So the script always starts from the files of the **current** launcher (in `resources/app.asar` → `resources/overlay/`), not from what is in the folder.
- In each module it adds our values at the end of the **first** `:root { … }` block. The customizer in the launcher reads only that block. A later declaration wins, so the launcher's defaults stay above ours and can be compared. For Eden - Dark it sets the `dark` twins (`--c-dark-text`, `--maps-dark-bg`, `--sh-dark-…`, …). In modules without a design switch it sets the base names.
- `base.css` gets `--font-title` and `--font-body`: `'Toka'`. The launcher ships Toka as IBM Plex Sans, the font of the UI, so every overlay gets our font.
- `shop.css` holds the `--sh-*` colours that the shop, item and dialog windows paint with: prism, currency, merchant, vault, market, auction, siege, quest dialogs.
- Some windows paint with fixed colours in their rules instead of variables: the launcher's bright teal (`#4BEACC`, `#5EEAD4`, `#35DCFF` …) for active tabs, toggles and "ready" marks, and bluish slate for surfaces. In the files in `LITERAL_FILES` the script rewrites these values, but never custom properties or `url()`. A teal accent becomes Eden teal `#38A59D`. Dark or pale teal and slate become the neutral grey of the same brightness, so stacked surfaces keep their contrast. Other hues (realms, item quality, compare arrows, warnings) stay as they are. That covers, among others, the shop, market, merchant, quest and currency windows, the Explorer, the maps, the cast bar and the item windows.
- FCT, Action, Perf and Fight get their colours as `<module>-presets/custom.css`.
- The compass also gets the rules for the look of the UI compass (see below).
- Copies of launcher files that the script does not write (old `.css`, `.vars.json`, `.geometry.json`, `crafting.wasm` …) are removed. They only hide the newer files of the launcher. That was why the compass broke in December 2026.
- If a module no longer has a variable, the script prints `no longer declares …`. Then look up the new name in that module and change it in `THEME`.

**Left alone on purpose:** markers on the maps, the Sned skins of the compass, item-compare, the status colours of crafting items, the class and skill colours of cooldowns. They have to stand out on the game picture. The FCT keeps its own colours.

## Colours

| Purpose | Colour |
|---|---|
| Panel background | `rgba(21, 21, 21, 0.83)` (`#151515`, like the windows) |
| Opaque panel floors | `#151515` |
| Tooltips and overlays on the map | `rgba(12, 12, 12, 0.96)` (`#0C0C0C`) |
| Raised panels, cards, tiles | `#1C1C1C` |
| Inputs, wells, map frame | `#0A0A0A` (`rgba(10, 10, 10, 0.83)` when see-through) |
| Frames | silver at 0.35, soft lines at 0.15 |
| Labels, secondary text | `#CCCDD2` silver |
| Body text | `#E5E5E5` |
| Titles, names | `#FFFFFF` |
| Faint text | `#808080` |
| Headings, values, active state, map accents | `#38A59D` Eden teal |
| Quest names, rewards, column titles | `#E2B862` gold |
| Warnings, debuffs, failures, losses | `#C22F2F` |
| Success, wins | `#3C9A46` |
| Bars | Health `#721010`, endurance `#1C7507`, power `#F1D032`, cast and pool `#1F4169`, pet and charges `#93541C` |
| Realms | Albion `#C22F2F`, Midgard `#3F6FD8`, Hibernia `#3C9A46` |
| Mez / disease / nearsight | `#00FFFF` / `#FD8F4D` / `#D19DFB` |
| Font | `'Toka'` |

The value of every single variable is in `THEME` and `PRESETS` in [build_overlay.py](../assets/overlay/build_overlay.py). To change a colour, change it there and run the script again.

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

N is not coloured, as in the UI. The script (`COMPASS_RULES`) turns the view pointer into a ring. The ring sits behind the letters and is sized from the cardinal size, so the front letter sits inside it. Its centre is at radius `64 - 8 × cardscale`: the label arm is 60px, and the letter sits 4px past it. The logo is a CSS mask made from [daoc_logo.png](../assets/psd-files/tokazerk/daoc_logo.png) in silver. It is hidden while the degrees readout is on. In the UI the logo turns red in combat. The overlay cannot do that, because it does not know whether you are in combat.
