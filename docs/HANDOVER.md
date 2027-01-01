# Continue on another PC

What you need to know to keep working on the TokaZerk UI, for Claude and for people. Open points are in [ToDo.MD](ToDo.MD).

## Setup

1. Clone the repo as `custom` into the `ui` folder of the game installation. Rename an existing `custom` folder first.
   ```
   git clone https://github.com/tokajer/TokaZerkUI.git custom
   ```
2. Install Python 3 with Pillow, resvg-py and freetype-py (`pip install Pillow resvg-py freetype-py`) and `xmllint` (package `libxml2`).
3. Check that everything works:
   ```
   xmllint --noout *.xml Options/*/*.xml Options/*/*/*.xml
   python3 -B assets/psd-files/tokazerk/check_ui.py
   ```
   The only expected finding is `no_map` in `map_window.xml`. The check of the manager needs its submodule, see [Manager](#manager).
4. Start Claude in this folder and write: **"Read docs/HANDOVER.md, docs/ToDo.MD and docs/notes and continue from there."**

## Working rules

- **Claude never commits** and never stages anything. Claude only provides the commit message.
- Work directly in `ui/custom`. Do not create a second copy.
- Reply to the maintainer in German, short and plain. Files in the repo are written in English.
- Ask before deleting. First search all XML files (including `Options/`) **and** `strings game.dll`, because some names are only known to the game.
- Check every window before and after deleting templates or images.
- DAoCED can write old versions back when it saves. If it is open, reload the files there after changes and check that earlier changes are still in place.
- Set spacing to the pixel and measure it in a picture from the game, not only from the numbers in the XML.

## Style

Flat, dark, rounded corners. Colours stay as they are in Git unless a change is requested. The most important ones are below, the full list is in [COLOURS.md](COLOURS.md).

| Purpose | Colour |
|---|---|
| Gold (the only gold tone) | `#E2B862` |
| Silver: symbols, ticks, hover frames | `#CCCDD2` |
| Headings, active tabs | `#38A59D` |
| Health | `#721010` |
| Endurance | `#1C7507` |
| Power | `#F1D032` |
| Target | `#0B6132` |
| Window background | `#151515`, alpha 191 (75 %) |
| Mez / disease / poison / nearsight | `#00FFFF` / `#FD8F4D` / `#9BFF85` / `#D19DFB` |

Fixed requests:

- **Stay transparent:** map, mini group, pulse (`custom18`), performance.
- **Stay unchanged:** the warmap layouts, the realm symbols (tree, cup, hammer) and the purple target variant.
- **Group tiles:** one single colour per fill, text with a black outline, every number on its own dark field.
- **Status symbols:** the spell icons from the `SPL_*` sheets, no self-drawn ones. Number = row × 10 + column: mez 49, disease 94, poison 86 in `SPL_0`, root 29 in `SPL_100` (the Cabalist root), stun 4 in `SPL_200`, nearsight 20 in `SPL_400`. In the group windows and the Healers Helpers they have no field behind them, only a thin black edge (`tokazerk_group_status`), and there are no coloured frames, because the client already colours the name. Exception since 2027-01-01, at the request of the maintainer: the `Status` variants.
- **Free slots** (custom0, 1, 19) are linked in Interface Elements only, see [CUSTOM_WINDOWS.md](CUSTOM_WINDOWS.md).
- **Scrollbars** keep 4 px distance to the frame.
- **Tables** (crafting): one per profession, not per realm. Names have a space on both sides of the slash: `A / B`.

## Structure

- [UI_ASSEMBLY.md](UI_ASSEMBLY.md): how the client assembles the UI. [ENGINE_EVENTS.md](ENGINE_EVENTS.md): events for buttons. [CUSTOM_WINDOWS.md](CUSTOM_WINDOWS.md): which custom windows are free or in use.
- [notes/](notes/): detailed working notes on the [client](notes/client-ui-facts.md), [style](notes/style.md), [textures and single windows](notes/texture-workflow.md), [DAoCED](notes/daoced.md) and the [test client](notes/test-client.md).
- `TokaZerkStyles.xml`: our shared templates, new ones go at the end. `styles.xml` and `assets.xml`: older templates and textures.
- `Options/`: interchangeable variants. When a window changes, check its variant too.
- `assets/psd-files/tokazerk/`:
  - `svgkit.py` is the shared drawing kit. Every script below that uses it first writes a layered SVG and renders the TGA or BMP and the PSD from it. Never edit the generated files in `svg/textures/` and `svg/oldstyle/`, change the script or the symbol.
  - `svg/*.svg`: the painted symbols, one file per symbol, drawn by hand as paths in the size of the texture cell. To change a symbol, edit its SVG and run `build_textures.py`. `daoc_logo.png` stays, the overlay (`assets/overlay/build_overlay.py`) uses it.
  - `build_textures.py` redraws all `tokazerk_*` textures as TGA and PSD and writes the coordinates to `cells.json`. It overwrites hand-edited files of the same name.
  - `build_oldstyle.py` draws the 20 images in `oldstyle/`, their PSDs are in `assets/psd-files/tokazerk/oldstyle/`.
  - `build_icons.py` renders the icon sheets in the root (`SPL_*`, `CBT_*`, `combat*`, `itm_*`, `wpn_*`, `SKL_*`, `brdr_0`, `wglg_100`, `wgsm_0`) as BMP and PSD from `svg/icons/*.svgz`. An `.svgz` is a gzipped SVG, Inkscape opens and saves it; every icon is a group `r<row>c<column>`. After changing `SPL_0`, `SPL_100`, `SPL_200` or `SPL_400` also run `build_textures.py`, the status symbols come from there. `--trace` converts the painted originals from Git again (needs `vtracer` and `numpy`, takes several minutes) and overwrites edited icons. Names after it limit the run to these sheets, for example `--trace wpn_900 wpn_1000`. A round glow behind an icon becomes a real gradient (`glow()`), and single pixels lost in the conversion are put back as small rectangles (`mend()`). `--mend` does only this for the existing SVG files and keeps edits made elsewhere in an icon, but restores pixels that differ strongly from the painted original, so do not run it on a sheet with redrawn icons. The small signs in `wglg_100` and `wgsm_0` are drawn by hand in `signs()`; in normal size they are rendered without smoothing, so they stay as sharp as the old ones.
  - `build_round_bars.py` draws the round floating bars (`tokazerk_round_*`). It also writes the colour folders in `Options/BarColors`: the same SVGs with every colour except the black track replaced, lists `OWN_BARS` and `OWN_COLOURS` in `svgkit.py`. Those TGAs are run-length encoded to stay small, the client reads them (tested 2026-12-31). The bars of the player and the target use textures of their own (`tokazerk_round_*`, `tokazerk_hud_*`, square: `tokazerk_own_*`). Never use them in group or pet windows, and never use `tokazerk_health` and the like for own bars, or the colour choice stops working.
  - `Options/Colorblind` (colour-blind mode) has no windows, only pictures with the same names and cells as in `assets/tokazerk`, so it works for every variant. `build_textures.py` draws the tiles and warning frames into `svg/colorblind`, `build_round_bars.py` then recolours the bars (`CB_BARS`, `CB_TARGET` in `svgkit.py`) and writes all TGAs. A new red or green picture belongs in `CB_BARS` and in the list of the colour-blind mode in the manager (`Variant.cs`).
  - `build_healer_tiles.py` writes the windows in `Options/HealersHelper/Large` and `Small` and their templates. Run `build_textures.py` and then `build_round_bars.py` for the pictures. The status colours of all windows are in `svgkit.py` (`STATUS_FILL`, `STATUS_FRAME`).
  - `build_map_icons.py` draws the 3D warmap symbols (default for New Frontiers, `OF_3D` for Old Frontiers). The folders in `Options/RealmWarSymbols` hold only a `realmwar_key.xml` that loads another image. When `realmwar_key.xml` changes in `Options/RealmWar`, change it there too.
  - `build_warmap_links.py` draws the keep links of the New Frontiers warmaps.
  - `build_map_pointer.py` draws the player pointer of the map and the warmaps (template `player_location2`) and the variants in `Options/MapPointer`.
  - `build_logo.py` draws the logo in Interface Elements (`tokazerk_logo`) from `docs/images/logo/tokazerk-banner-transparent.svg`.
  - `manager_files.py` lets the UI manager recognise a cloned folder, see [Manager](#manager).
  - `check_ui.py` finds missing files, textures and templates, and duplicate names.

Often used: `tokazerk_window`, `tokazerk_titlebar` (26 px high, title at y 5), `tokazerk_field`, `tokazerk_editbox`, `tokazerk_combobox`, `tokazerk_menu_button`, `tokazerk_tabs`, `tokazerk_tabs_82`, `tokazerk_check_silver`.

## Summary window

- Eden's `default.ini` starts the window at alpha 68. All eight `summary.xml` files therefore draw each bar three times in the same place (`_2`, `_3`), so the bars are solid without a change by the player.
- A square bar draws its dark back again in every layer, which darkens the colour. The square files have two more layers with the `_top` templates, which have an empty back (`tokazerk_wide_empty_*`). `build_round_bars.py` leaves these layers out of the round windows.
- Move or resize all layers of a bar together.

## Chat window

- Eden's `default.ini` gives the tab Main alpha 58, Combat 38 and all other tabs 100. The client draws the background of the `ChatControlDef` with the alpha of the open tab, but the other elements of the window keep theirs when the tab changes (tested 2026-12-31). So the control only has a border (`tokazerk_chat_outline`), and `chat_window.xml` draws the fill (`tokazerk_chat_fill`). Do not give the template `chat` in `styles.xml` a filled background again, or the chat turns dark in the side tabs.
- The fill reaches to the bottom of the window, behind the entry line, because windows without an entry line (Combat) have a taller text area. The entry line is therefore only a border too.

## Map window

- The client multiplies the zone map with the window alpha, and Eden starts it at 68. `map_window.xml` therefore draws `tokazerk_map_back` three times behind the map, so nothing shines through. A second `DynamicImageDef` for the map does not work, the client fills only one.
- The surface has the size of the map picture: `Options/MapWindow` has `small_maps` (256 px), `large_maps` (512 px, a copy of the root file) and `xlarge_maps` (1024 px). Change all four files together. In the 4K version the root file has 1024 px, the variants keep their sizes.
- Every release has `TokaZerkMaps-small`, `-large` and `-xlarge`, each with the maps and the matching `map_window.xml`.
- `release.yml` takes the zone maps and the war maps with zone names of all packages from the latest release of https://github.com/ZZerker/daoc-ui-maps (the "labels" files), nothing has to be updated here for newer maps. The release notes name the map version.
- The war map pictures in `warmap` are only for a cloned folder too, the build replaces them. It stops if a picture there has another name or size than ours. `links_*.tga` is ours and stays.
- `maps` in the repo (512 px, version v1.5.0) is only for a cloned `custom` folder and does not get into a release. `no_map.dds`, `map_gitter.dds` and `DirPlaceHolder.txt` in it are ours and are part of the packages with maps. Other sizes are not in the repo.
- The manager copies the matching `map_window.xml` when it switches the map size.

## Manager

- The [manager](https://github.com/ZZerker/tokazerk-ui-manager) is included as a submodule in `external/tokazerk-ui-manager`, so a new variant in `Options` and its entry in the manager can be made together. After cloning run `git submodule update --init --recursive`, for the newest version `git submodule update --remote external/tokazerk-ui-manager`. It is not part of the release packages.
- **New variant in `Options`:** add it in the submodule to `VariantTable` in `src/Domain/Variant.cs` (a new kind also needs `VariantKind` and `VariantSelection.cs`) and to the table in its `README.md`. `check_ui.py` lists variants that the manager does not know. Test with .NET 10: `TOKAZERK_UI_PACKAGE=<this folder> dotnet test TokaZerkUIConfig.slnx`.
- The submodule is its own repository: commit and push there first, then commit the new submodule version here. Release the UI before the manager, because the manager can only offer variants that the installed UI has.
- The manager recognises the UI by `tokazerk.json`, which only the release build writes. In a cloned folder it says "Another UI is installed" and shows no maps, fonts and windows. `python3 assets/psd-files/tokazerk/manager_files.py` writes it with the version of the newest tag, together with `versioninfo.txt`. Git ignores both. Run it again after a new release.
- It does not install or update the UI in a Git folder. **Apply** on the pages Maps and Fonts & Windows does change files there. `git status` shows them, do not commit them.

## 4K version

- Only the normal version is maintained. `python3 assets/psd-files/tokazerk/build_4k.py OUT --maps FOLDER` builds a complete `custom` folder in double size from it, outside the repo. Never edit the output.
- `release.yml` runs it for every release and publishes `TokaZerkUI-4K-<tag>.zip` and `TokaZerkUI-4K-nomaps-<tag>.zip`, the second one for the manager. Its name must not start with `TokaZerkUI-nomaps-v`, because the manager installs such a file as the normal UI. Started by hand, the workflow builds all packages only as an artifact for testing.
- Textures are rendered from `svg/textures/`. Run the normal build scripts first, so the SVG files are up to date.
- Pixel values in the XML are doubled. The script stops at an unknown number tag: add it to `PIXEL` or `KNOWN`.
- The warmaps, the options window (`KEEP`), `Options/RealmWar` and `Options/RealmWarSymbols` stay in normal size, because their content is placed at fixed pixels. All other variants in `Options` are doubled.
- `fixed()` handles places where the client uses its own pixel values: list icons and rows, list headings, chat tabs, the two buttons in the chat line. Lists use a smaller font, because the client sets the column widths. Windows with one wide column (`WIDE`: merchant, vault) use the normal font. Quickbars, buff icons and inventory stay small, XML cannot change that. The pictures in `docs/images/4k` show it, taken with the Eden client at 3840 x 2160.
- The game draws zone maps in the size of their picture, so the 4K version needs maps with 1024 px.
- `ui_scale=2000` in `user.dat` (1000 = normal) doubles the normal UI inside the client, including quickbars and inventory. The client renders fonts at the small size and doubles the pixels, so text is not sharp and other font settings do not help. Double-size textures do not work with it, because the client takes the cut-outs from the real texture size.

## Client quirks

**Files**

- XML is ISO-8859-1. Keep the line endings as they are. In `<Data>`, `<` must be written as `&lt;`.
- Texture sides must be powers of two, otherwise the image turns cyan.
- TGA files need the TGA 2.0 footer, otherwise DAoCED reports "Invalid file format".
- File names are case-sensitive. Write events exactly as they appear in `game.dll`, for example `ShowWarmap`.
- The game loads the images in `oldstyle/` directly, even though no XML file mentions them. Do not delete them.
- The "Rename Window" dialog of the chat tabs is built by the client from the `oldstyle/` images. A `chatrename.xml`, as in other UIs, has no effect (tested 2026-12-31 in the 1.127 and the 1.129b client).

**Drawing**

- The order in the XML is the drawing order, later elements are on top.
- Until the first click, the client draws all tab pages on top of each other. The start page must therefore come last and have an opaque background.
- The position of a `TabsDef` is applied twice: 7,17 appears at 14,34.
- Text is centred about 7 px below the Y value of its label.
- In edit boxes 26 px high, the text offset Y must not exceed 6, otherwise the text is invisible.
- For a `StatusIconDef`, the column in the image is the reported level. Group status: 1 mez, 2 disease (`diz`), 3 poison, 4 nearsight, 6 nothing (tested 2026-12-30), 7 stun, 8 root. The last two are new in 1.129b (stun: `*name*` in `#6363FB`, root: `>name<` in `#FFFF00`, the linkdead indicator is gone), tested 2026-12-31 with the 1.129b client on a local server. The 1.127 client has neither: there `*name*` is linkdead and reported as 4, like nearsight. The status window uses the palette blue and yellow for them, see [COLOURS.md](COLOURS.md). An empty slot is 0. With more than one effect only one is reported, disease before nearsight. In RvR the client also reports higher levels, so everything to the right of these columns must stay empty.
- The client draws the end caps of a bar fill even at 0 %. Fills therefore have `LeftWidth` and `RightWidth` 0 and square ends, only the background is rounded. The floating bars and the bars in both Summary windows are round without that problem: each level is a finished picture. Change them in `Options/FloatingBars/square` and run `build_round_bars.py`, it writes the main folder and `Options/TargetWindow`. `Options/Summary/Compact` and its `purple` folder have their own square source in `Options/Summary/Compact/square`. `Options/Summary/Wide` is not generated: change `blue` and `purple` together, they differ only in the target template. Its bars (`tokazerk_wide_*`) have an empty background, the dark track is one picture behind the whole block. `Options/PetWindow/Small`, `Options/PetWindow/Wide`, `Options/FloatingBars/Medium`, `Options/FloatingBars/Small`, `Options/Experience/Compact` and both folders in `Options/floatTargetWindow` are round too: change their `square` folder and run the script.
- Many Eden features come from `eden_crash_handler.dll`, not from XML: the fourth quickbar and its switches in the options window, item popups, emoji and chat links. The test client does not load this DLL, so they can only be checked in the real game.
- **Options window:** Eden adds the fourth quickbar only to layouts it knows. Ours must stay 390 x 600 with the checkboxes 1017 to 1019 at y 485, x 170 / 215 / 290, with their labels, widths and `generic_check`. Nothing else may start at y 485 to 496, and below that only labels, buttons and checkboxes are allowed. Eden then moves everything below down by 52 px, so the background is split into a fixed top and a bottom part with `OffsetBottom`. `check_ui.py` checks this.
- Keep texture names short: the client cuts long ones. `tokazerk_compass_bar_clear_large` (32 characters) and the same name with `_frame` showed the same picture (tested 2026-12-31). `check_ui.py` reports names that are equal in the first 30 characters.
- `lag_meter`, `framerate_meter` and `performance_meter` only report three levels (good, medium, bad), there is no number for FPS or ping.
- The amount window opens when you pick up a stack and drop it on an empty icon square of the inventory. Shift + click on its arrows changes the amount by 10.
- **Bar in the colour of the status** (`Options/GroupHelper/Status`, tested 2027-01-01 with the 1.129b client): a bar cannot change its colour, so three pictures lie on top of each other: the normal health bar, a full bar per level of `group_status`, and an opaque field for the missing health (`group_health`). The Group Helper needs window alpha 100, otherwise the status colour shines through the missing part. The floating group starts at 68, so its variants (`Options/GroupWindow/Healer`, `Columns`, `Rows`) draw both upper layers twice. All `Status` windows are generated: change the normal or `square` window and run the script. `MaxLevels` of the status picture must stay 106, because the client scales the level to 100. The frame (`tokazerk_tile_frame_status`) lies on the health warning frame and hides it while there is a status. `build_round_bars.py` writes pictures and windows.
- `<Data>%</Data>` in a `ScalarLabelDef` puts the sign in front of the number, and `EndAligned` did not align the number in a tile. `Options/HealersHelper/Large` and `Small` therefore have the percent sign in their pictures and a centred number. `HEALER_TILES` in `build_textures.py` sets the pictures, `build_healer_tiles.py` writes the eight windows: change both together, never the windows by hand. Their `Status` folders use four layers (`tokazerk_htile_*`): red field, status colour, opaque cover with border and percent sign, frame. The tiles there are solid, otherwise the cover would stand out.
- `/reloadui` does not load changed pictures, restart the client for that.
- `compass_heading` runs from 0 to 359. A `StatusIconDef` splits it evenly over its `MaxLevels`. A `CompassControlDef` moves its picture smoothly and always shows a quarter of it, heading 0 is at 1/16 of the width. Its `ControlId` must not be 1000, otherwise it stays empty (tested 2026-12-31 in the 1.129b client).
- Frames and images cannot take a colour from the server, only text can, through `ColorAdapter`.
- Windows without a title bar are moved with Shift + left click.
- Some buttons are controlled by their `ControlId`, not by `OnClickEvent`. When in doubt, compare with `ui/atlantis`.

## Testing

The test client is not in the repo and has to be rebuilt on a new PC. The real game is enough to continue: make a change, run the checks, restart the game, send a screenshot.

This is how the test client was set up on Linux:

- a private game server in two Podman containers: `docker.io/library/mariadb:10.6` and `ghcr.io/opendaoc/opendaoc-core:latest`
- a copy of the game files with its own Wine prefix, started in `gamescope --backend headless`
- `ui/custom` mounted read-only, controlled with `xdotool`, pictures taken with ImageMagick

Tips:

- There are no group values without a group. For a preview, copy the UI to a temporary folder and put sample values there, never in the repo.
- Take every picture twice, the first one can be stale. The first click after logging in is often lost.
- Always close the client with `/quit`, otherwise the character stays locked for about a minute.
