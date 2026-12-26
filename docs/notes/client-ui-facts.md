# Client UI facts

> Working notes, anonymised. Dates show when a note was written; older ones can be outdated. Current rules: [HANDOVER.md](../HANDOVER.md).

Verified in game with the OpenDAoC client on 2026-12-22:

- Texture sides must be powers of two; otherwise the client shows solid cyan.
- `oldstyle/*.bmp` is loaded by the client by name although no XML mentions it (verified 2026-12-22 by marker bitmaps in game and by game.dll). The 20 files left are all used, do not delete any:
  hbar_horz/hbar_vert/hbar_min = quickbar shapes; pperdoll/sacks/hldbrite = inventory; interact = crafting recipe list (click a trade skill in the quickbar); scrlbtns = scroll buttons there; dialog_sm = Accept/Decline; leftbot = small dialog with Alpha value and housing rotate; rename/edit_box = rename; buttons = all built-in dialogs; minipet = Money Selector; trade = trade window; options/garden/consignment/buttons2/buttons3 = housing (these, minipet and trade: proven from code only).
  `npctalk` was removed: it is only drawn for server dialogs of type >= 2, and DOL knows only 0 and 1. Fallback for missing files is `data/`.
  All 20 match the material style since 2026-12-22, drawn by `build_oldstyle.py` (safe to rerun). The client blits each 40x38 tile of `hldbrite` over the inventory including transparent pixels, so the tile must contain the matching part of `pperdoll`. Pure green in `pperdoll` and (0,44,43) in `scrlbtns` are the see-through colours.
  In general: `edit_box`, `pperdoll`, `scrlbtns` must stay 24 bit (key colour), the rest 32 bit.
- Some template/texture names are looked up from the dll: tab_button, window_close, stats_*, group_location, mino_relic_*, performance, emotes, *_icons.xml names, small_arrows, font `title`.
- Until the first click on a tab all tab pages are drawn stacked, so page backgrounds must be opaque.
- The map folder is `maps/` in lowercase, as in `game.dll`. On Linux a second folder `Maps/` next to it makes the client pick wrong maps.
- The client turns the player pointer of the map around the centre of its cell, without smoothing: use a square cell, arrow up, and no lines thinner than about 1.8 px. Pink `#FF2BD6` was measured against all 525 zone maps; white is the weakest on Midgard (2026-12-26).
- Texture `map_icons` is the GAME picture `isles/map_icons.tga` (256x256, has ruins at y128/y144) in the root and `Options/RealmWar/NF`; only `Options/RealmWar/OF` uses the UI picture `assets/tokazerk/map_icons.tga` (256x128, `map_icons_custom`). Capturable docks do not exist in the game picture; fixed 2026-12-22 with four docks at 176,48 in the UI picture. Guild list class/rank icons fixed the same day.
- Button ControlIds decide the action, not `OnClickEvent`: in `stats_group_window.xml` 1005 = group buffs, 1006 = casual group finder. Compare IDs with `../atlantis` when a button does the wrong thing.
- "Rename Window" and the Money Selector are built into the client and drawn from `oldstyle/*.bmp` (`rename`, `buttons*`, `edit_box`). `ChatRename.xml` is never shown (the name is not in the dll), so it was removed on 2026-12-22 at the maintainer's request; do not add it again. `build_oldstyle.py` redraws the bitmaps.
- Chat buttons for channels and emotes (`chat_window.xml`, controls 1004 and 1001): the client places the button itself, 3 px below the top of the input line. `Position` only moves the picture. The frame is therefore part of the picture, and the button behind it only draws the hover line through a gap.
- Chat tabs use the template `tab_button` in `styles.xml` (name fixed in `game.dll`). Each tab fades with the alpha of its own chat window, saved per character in the ini (`ChatWindowN`). The client sets the width from the text.
- Rows in chat context menus show no hover in the test client, although the same button template does in `chat_config_window.xml`.

Test setup: see [Test client](test-client.md).
- Vertical sliders: with `Numticks=100` keep the slider height at 135. At 132 the travel (height - 2x10 ends - 13 knob) is under 100 px and the knob vanishes at value 100. Styled template: `tokazerk_vslider` (context alpha menus); `training_window.xml` still uses the old `generic_vertical_slider`.
- Texture name `selected_icon` (registered in `assets.xml`) is used only by game.dll: selection frame in the subclass window, 64x64 with the 32x32 icon in the middle. It was once deleted as "unused" (136b735). Before deleting any texture/template, also check `strings game.dll`. The client places the subclass icons itself: rows at y 30 + 59*n, five rows, last ends at 298.

## Warmap on Blackthorn (Old Frontiers)

Checked on 2026-12-23 with the Blackthorn client against a local test server.

- The keep positions are not in the XML. The plain 1.127 client places them for New Frontiers, so `Options/RealmWar/OF` looks wrong on such a client. The Blackthorn launcher patches the client at start, then they sit on the Old Frontiers maps.
- Blackthorn uses the tower controls `1300` to `1327` (7 keeps with 4 slots each) for its supply camps and scouting outposts. Without them in the XML they are not shown.
- Blackthorn compares the position of the four map tiles (`1000` to `1003`) with its own layout. If they are too far off, it moves the tiles and our buttons. Midgard was 16 px off and got rearranged, Albion with 2 px is accepted. Expected offsets from the top left corner of the map: Albion 128,128 / 192,0 / 128,256 / 0,34; Hibernia 0,128 / 192,0 / 128,128 / 128,256; Midgard 0,0 / 256,64 / 128,64 / 128,192.
- `btui-stats-panel.log` in the game folder shows the result. Good: `28 tower slots`, `already Old Frontiers, controls kept`, `0 controls moved`.
