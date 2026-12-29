# Texture workflow and per-window notes

> Working notes, anonymised. Dates show when a note was written; older ones can be outdated. Current rules: [HANDOVER.md](../HANDOVER.md).

Scripts and sources live in the repo under `assets/psd-files/tokazerk/` (not in the release zip):
- `build_textures.py` draws all TGAs and layered PSDs and writes `cells.json` (cell x, y, w, h for the XML). It overwrites hand-edited PSD/TGA files of the same name, so ask first if the maintainer edited one.
- Since 2026-12-29 all UI graphics come from SVG (`svgkit.py`, `svg/`): script -> layered SVG -> TGA/BMP and PSD. Builds are byte-identical on every run. The UI symbols are drawn by hand, the about 2250 icons in the sheets were converted automatically (`build_icons.py --trace`), too many to draw. Not covered: maps and warmap pictures.
- `check_ui.py` finds missing files, textures, templates, duplicate names, a missing TGA footer and sizes that are no power of two. Only known finding: `no_map`.

Textures: all in `assets/tokazerk/` since 2026-12-23, including the bars `tokazerk_{health,endurance,power,target}.tga` and `map_icons.tga` (the 15 colour variants per bar were removed on 2026-12-23).

XML rules: new definitions go at the end of `TokaZerkStyles.xml`. Rename only own templates; names that exist in `../atlantis` or in `game.dll` keep their name and only get a new texture block. Apply renames in the root and in `Options`. A texture can be referenced by `<TextureName>` and by a nested `<Name>`. Edit files as latin-1 bytes and keep line endings.

Done (2026-12-22): window frame, tooltip, buttons, HR buttons, checkboxes, arrows, close/minimize, divider, floating bars, both summaries, the three XP windows and the RR Chart (templates `tokazerk_xp_*`). XP backgrounds use their own black at alpha 83 (`XP_TRACK` in the build script), because the maintainer found 213 too black. `float_target_window` (HUD arcs, `tokazerk_hud_*`, 21 levels, track in the same alpha) and `custom2` target bar (`tokazerk_target_blue_light_21`, `tokazerk_attackmode`).
`bazaar_query.xml` (2026-12-22) follows the look of Eden's Market Explorer overlay, look only, in our colours. Reusable for other windows: `tokazerk_titlebar`, `tokazerk_field`, `tokazerk_editbox`, `tokazerk_combobox` (170x24), `tokazerk_menu`, `tokazerk_hr_button_24`. Keep the element order, it is the draw order for dropdowns. Edit box: at height 26 a TextOffset Y of 7 hid all typed text, 6 works.
`casual_group_finder_window.xml` has the same look (2026-12-22): `tokazerk_titlebar`, `tokazerk_check_silver`, `tokazerk_button_76x24`. Use this window as the pattern for restyling others.
Chat windows (2026-12-22): `chat`, `chat_config`, `channel`, all menus in `context_window.xml`, `clock`. Menus use `tool_tip_background` (nearly opaque) and `tokazerk_menu_button`.
`community_window` (Social, 2026-12-22): new shared templates `tokazerk_tabs` (no page frame), `tokazerk_textarea`, `tokazerk_blank`; list pattern = `tokazerk_field` for body and header, text-only headers (HeaderHeight 22), `listbox_row_bg` / `listbox_selected_bg`. The client doubles the TabsDef position (7,17 draws at 14,34). Alliance and LFGuild tabs not seen in game.
Built-in client windows (`oldstyle/*.bmp`, 2026-12-22): inventory, quickbars, money selector, dialogs, crafting list seen in game; trade, garden, options, consignment not seen in game.

Style rules: [Material style](style.md). In-game check: [Test client](test-client.md). Editor needs: [DAoCED editor requirements](daoced.md).

Concentration window done (2026-12-22): `tokazerk_titlebar` + `tokazerk_field` + bar `tokazerk_silver_9`. Test buffs in the client: click spell icon, click quickbar slot (no dragging), click own figure as target, press the slot key.
Scrollbars (all templates in `styles.xml`) use silver thumb/arrows from `tokazerk_icons`; maintainer wants them clearly visible. `daoc_subclass`, `emblem_picker`, emoticon hover done (2026-12-22); emoticons themselves stay coloured.
Windows that are hard to open in the client: copy the whole UI (all files, not only XML) to a temporary folder, put the layout into `custom14_window`/`custom19_window` there, start with `UI_DIR=<copy> bash start.sh` and open them from the T bar (x 150 / 206, y 14). Long text for scrollbars: select self, `/player info`.
Done 2026-12-22: group_buffs, group_options, group_results, help, hookpoint_store, info, interact (title bar 26 px, content from y 28, `tokazerk_field`, `tokazerk_textarea`; money insets use `tokazerk_bar_back_17` instead of the old `dialog_inset`). Centered title labels need the full window width.
Done 2026-12-22: interface_elements, keep_status, keep_upgrade, key_config, looking_for_group, main_menu, master_level (new `tokazerk_vbar_red/blue`), merchant, mini_craft, mini_friends. `menu_bar_window` and `map_window` needed nothing. `tokazerk_arrow_left/right` (9 px) must sit about 5 px lower than the label's Y. Real windows open via Menu > Interface Elements; LFG via group tab > Set LFG.

Mini group (2026-12-22): own atlas `tokazerk_minigroup` (128x1024). Health is a reversed bar of 34 stacked 100x26 levels showing the *missing* health (level 0 = dead, 33 = full and invisible). Maintainer wants its background transparent, so no window frame there.

Done 2026-12-22: mino_relic (time bar silver, maintainer request), mount, new_quest, new_quest_finish, new_quest_journal; mini_pet only label width; mini_info and new_group_window needed nothing. `g_icon_socket_large/small` and `g_button_bag` now point to `tokazerk_icons`. In the test client the T bar and preview clicks toggle: if nothing shows, click 150,14 again. Next to a restart, several layouts can be merged into one custom14 preview.

Done 2026-12-22: new_summary_window (spacing only), options_window (fields per section, local `options_combobox`/`options_menu`), mini_info. mini_info = item window, opens by right click on an item; the client sets its height to declared Height + 53, plus 18 per spell row. Measure gaps with real content, not just templates. Text sits ~7 px below label Y (centre), arrows need label Y + 4. After login the first click in the test client is often swallowed: click an empty spot first.
Quickbars: Eden is said to have 4. Test client rejects `/quickbar 4 1`, dll texts and all ini files know only 3; no control id for bar 4 found, options window still has 3 boxes.

Performance window (2026-12-22): maintainer wants NO background, square/triangle/circle (bad/medium/good) as default, signal bars as option in `Options/Performance/`. Both in `tokazerk_performance`; `performance_icon_small` is also used by the menu bar. The client resizes this window itself, so labels need `TextCentered`, not `CenterHorizontally`. It sits left of the clock: stay within 96 px width.

`menu_bar_window` (2026-12-22, maintainer request): holds the icon bar that used to be `custom9` (buttons shifted 13 px for the move grip). `custom9` is now an empty placeholder titled FREE, references say FREE.

Done 2026-12-22: release_window, siege_window, siegetower_status_window (seen only as preview).

**stats_attributes (2026-12-22)**: done, new `tokazerk_button_58x18`.

**Scrollbars (2026-12-22)**: maintainer wants them clear of the frame; rule is 4 px to the border line at top, bottom and right. Measured: thumb first px = list Y + TopOffset + 1, last px = Y + H - 3 - BottomOffset, right px = X + W - 3 - RightOffset (NEGATIVE right offset moves it OUT to the right). `listbox_nobg` = 1/0/0, so put the list at field Y + 3, width up to field right edge - 3. Text areas: ScrollbarOffset -3/4, SizeOffset 0/-7. Lists with a header: TopOffset 25. ChatControl has no offsets, so it uses `tokazerk_vscroll_inset` (thumb texture with empty margin).

**stats_combat/group/spec_abil/spells, timer, title, train, training_window, value_chooser, vault (2026-12-22)**: done. New `tokazerk_hslider`, `tokazerk_tabs_117`, cell `vault_socket`. TabsDef position is applied twice by the client (Pos 3,67 = 6,134); tab pitch = button width - TabXOffset. The stats index button is T again and calls `ToggleMenuBar`; custom9 stays a free placeholder.
Test real windows: `/mob create DOL.GS.Trainer.AcolyteTrainer 1` or `DOL.GS.GameVaultKeeper 1`, right click at 900 800, then `/mob remove`. `act.sh` changes the folder and its `h` overwrites `$i`.

**Warmap (2026-12-22)**: realmwar_key restyled, `g_rwsymbol_*` redrawn (atlas `tokazerk_realms`). Maintainer wants the warmaps themselves left as they are. NF and OF variants now live in `Options/RealmWar/`; change them together with the root files.

**Warmap links (2026-12-26)**: alb, hib and mid (root and `Options/RealmWar/NF`, not `OF`) have a round switch beside the realm symbol that shows the keep links. Drawn by `build_warmap_links.py` into `warmap/*/links_*.tga`; keep positions measured in the game, routes gold and red (`#C22F2F`), milegate links dashed silver. The checkbox is as large as the map; invisible buttons leave only the switch clickable, so they must come before the realm symbol, buttons and hotspots in the XML.

**map, command, emoticon, alpha_chooser, summary (2026-12-22)**: done. Map window background stays TRANSPARENT (maps can be enlarged). `generic_menu_transparent` uses tokazerk_buttons; `tokazerk_notches` = 10 % marks on the summary health bar. In narrow windows give a `CenterHorizontally` title the full window width, 112 in 135 sat 11 px left. compass done: round, `tokazerk_compass` (32 frames 64x64), the DAoC logo sits in the middle (silver, red in combat). `Maps_large`/`Maps_small` are in `Options/`.

custom11 (second compass strip) is a FREE placeholder like custom9 since 2026-12-22, maintainer request; `compass2` and compass.bmp removed.

custom5, 6, 8 checked and fine; custom7 (group helper) restyled 2026-12-22: `tokazerk_group_warning` / `tokazerk_group_hover`, atlas `tokazerk_grouphelper`, seen only as preview, not with a real group.

custom0 (Toka UI Manager) was merged into `interface_elements_window.xml` on 2026-12-22 (maintainer request); custom0 is now a FREE placeholder like 9 and 11. custom19 (Eden info, now in the launcher) is FREE too; maintainer wants placeholders linked ONLY in Interface Elements. New buttons belong there (3 columns, 17 buttons and 4 headings each keep them equally high, free slots in the bottom row).

custom12 (Target Resists) and custom13 (Armor Resists) rebuilt 2026-12-22 as real labels instead of pictures; seen in game. custom12 MUST keep its realm tabs: the tab is the realm you play and shows only the two enemy realms (maintainer request). Tab pages there use `tool_tip_background` twice = opaque, tab 1 is drawn last. Test client: attributes tab icon 1790 14, then "Manager" 1886 62 opens Interface Elements; windows left open are still open after relog, so a click closes them.

custom14 (Crafting Journal, rebuilt 2026-12-22): 8 tabs of real labels, template `tokazerk_tabs_82`; one table per profession, NOT per realm (maintainer's wish). The client hides no tab page before the first click, so the start page (Info) is last in the XML and has opaque layers behind it. Prices are computed net of vendor sale, except Alchemy and Salvage (Eden guides). Maintainer confirmed custom6 and custom15 are fine as they are.

Ghost textures removed (2026-12-23, maintainer request, always with a modern replacement): folder `assets/ghost` is gone; coins, map group numbers, move grip, corner brackets, blank cell are in `tokazerk_parts`; sources are the SVG files in `psd-files/tokazerk/svg/`. `map_icons.tga` is unchanged in `assets/tokazerk/` (warmap symbols, still the old drawings). Purple target option uses `tokazerk_target_purple_light_21`.
Last BysanUI / GhostUI parts replaced (2026-12-23): the old shared templates (scroll arrows, resize corners, colour fields, vault drop area, generic slider) now use `tokazerk_parts`; all `g_*` templates are renamed to `tokazerk_*`. The small realm symbols (tree, cup, hammer) are the OLD drawings on maintainer request, source `assets/psd-files/tokazerk/svg/realm_alb.svg`, `realm_mid.svg`, `realm_hib.svg` (drawn after the old ones), atlas `tokazerk_realms`; keep that look. Credits to GhostUI / BysanUI stay in README, `.github/versioninfo.txt` and Interface Elements.
Orphan check (2026-12-23): `alpha_chooser.xml` removed (not included anywhere, window and events unknown to the game files), 32 unused templates and the bar colour variants removed. Kept on purpose: the icon canvases in `*_icons.xml`, the fonts `chat_small` and `chat_large`, and the copies of `realmwar_ruined_*` and `group_buffs_iconset` in `styles.xml`.
Map folder: Git once held both `maps/` and `Maps/`. On Linux the client then picked `maps/` and missed most custom maps. Since 2026-12-23 the folder is `maps/` in lowercase, the spelling used in `game.dll`; only this one may exist. The Eden launcher probably patches into `maps/` too.

custom18 (pulse) done: transparent, silver corner brackets always visible so it can be found, gold frame on hover. custom3 (RR chart) rebuilt as real labels, ranks 1-15 from darkageofcamelot.com/realm-ranks; names with " / " (space before and after).
Test client: after a server restart choose Realm first (Albion), otherwise it lands in Midgard. Do not kill the client without /quit, the character stays locked for a minute.

Options HUD done (2026-12-23): `Options/HUD` and `Options/floatTargetWindow` use the `tokazerk_hud_*` arcs; floatTarget option had the wrong window name and is now a copy of the root file. Maintainer wants the purple target bar (`Options/TargetWindow/purple`) to STAY purple.

custom10 (Healers Helper) done (2026-12-23): `tokazerk_healer_tile`, atlas `tokazerk_healer` (28 levels 64x64), fill in ONE flat scheme colour (maintainer rejected a brighter stripe plus dimmed fill), text outline = 4 black label copies, one dark field PER number for endurance and power (maintainer request). Seen only as preview, not with a real group.

custom1 (Group Helper V2) done (2026-12-23): `tokazerk_group_tile`, one dark field per number, health white. Status symbols: maintainer rejected self-drawn ones and wants the DAoC spell icons from the repo's black sheets `SPL_0.bmp` / `SPL_400.bmp` (32x32 grid, number = row*10+col): mez 49, disease 94 (`diz` = disease, NOT dizzy), poison 86, nearsight 420 (= 20 in `SPL_400`). Atlas `tokazerk_group_status` holds them in 18x18 for custom1. Which spell has which icon: spells.csv + icons.csv in `gamedata.mpk` (MPAK = zlib streams).

custom4 (Status Window) done (2026-12-23): four 54x28 chips, atlas `tokazerk_status` (dim silver when idle, always visible). Maintainer wants frame colours like the game's status colours: mez 00FFFF, disease FD8F4D, poison 9BFF85, nearsight D19DFB (baked; only names get `group_color` live). Windows without title or grip are moved with Shift + left click, so no move grip is needed.

interface_elements (2026-12-23): added ATTRIBUTES, GROUP FINDER, HELP; now 17 buttons per column, window 520x570. All 20 customs are linked. Menu bar warmap button fixed (`ShowWarmap`, spelling as in game.dll; not tested whether the old ShowWarMap really failed). Always take screenshots twice (first one can be stale).
