# Material style

> Working notes, anonymised. Dates show when a note was written; older ones can be outdated. Current rules: [HANDOVER.md](../HANDOVER.md).

Approved on 2026-12-22: flat dark material style, rounded corners, black/white, Eden green `#38A59D` only as an accent (active tab, values). Old summary stays without a frame.

**Colours stay exactly as in Git**, per window and per bar. The maintainer objected when the target bar in `summary.xml` turned green instead of blue. Only shape and borders may change.

| Bar | Colour |
|---|---|
| health | `#721010` |
| endurance | `#1C7507` |
| power | `#F1D032` |
| target (`tokazerk_target_*`), also endurance in `summary.xml` | `#0B6132` |
| target in `summary.xml` (`tokazerk_target_blue_21`) | `#1F4169` |
| target in `new_summary_window.xml` | red, `tokazerk_health_9` |
| track | black, alpha 213 |
| window | `#151515`, alpha 191 |

Checkboxes, maintainer request 2026-12-22, valid for ALL checkbox templates: ticked box flat silver `#CCCDD2` (hover `#DFDFE4`), ticked label silver, label hover gold `#E2B862`. No Eden green on checkboxes any more.

**Why:** Draft 1 (bevels, teal line) was rejected, draft 2 was too bright (stock Material colours), draft 3 changed bar colours nobody asked to change.
**How to apply:** Before restyling an element, measure its current colour in the texture and keep it. Show an in-game before/after picture against Git. Workflow in [Texture workflow and per-window notes](texture-workflow.md).

Icon bars (`stats_index`, `custom8` = G, `custom9` = T): icons are silver by default. The menu bar symbols always have the dark circle behind them and turn Eden teal on hover (maintainer request 2026-12-23). Attributes reuses the `index_*` symbol of the top bar, so both bars match. Combat and social were removed from the menu bar again (maintainer request 2026-12-23); later the same day social replaced attributes (maintainer request). Social has its own symbol, two speech bubbles (cells `bar_friends_*`, drawn by `_social`), so it does not look like the group tab of the character bar (maintainer request 2026-12-30). Maintainer request 2026-12-23: Eden teal (#38A59D) when selected or hovered ONLY in the menu bar, the character tab bar (with T and G) and the warmap realm buttons; all other icon buttons turn gold (#E2B862) on hover/press. Maintainer asked for this on 2026-12-22. Texture `tokazerk_icons`, symbols from `svg/*.svg`, tinted in `build_textures.py`; icon is part of the button image, no ImageArea on top.

Tree lists (spells, combat styles, quest journal; template `tree_check` in `stats_spells_window.xml`): small silver DAoC logo instead of a tick box, asked for by the maintainer. In a TreeControl the client uses Normal = open entry, Pressed = closed entry (reverse of what one expects) and showed no hover state.

Gold: `#E2B862` is the only gold tone. The power bar yellow `#F1D032` is a bar colour, not gold.
