# ToDo

As of 2026-12-29, branch `main`

## To decide

- [x] **Warmap symbols**: the new 3D set is the default for New Frontiers, the old ones are in `Options/RealmWarSymbols/NF_Classic`

## To check in the real game

- [ ] **4K version** on Eden: quickbars and inventory stay small, the inventory overlaps the tab icons (known, XML cannot change it)
- [ ] **New zone maps and war maps** from the `daoc-ui-maps` release
- [ ] **Icon sheets** from SVG: spells, items, weapons and combat styles in quickbars and inventory

These windows were only tested with sample values, not with a real group.

- [ ] **Healers Helper** (`custom10`), **Group Helper** (`custom7`), **Group Helper V2** (`custom1`): empty slots, dead members, long names
- [ ] **Status Window** (`custom4`): does the right tile light up for mez, disease, nearsight and poison?
- [ ] **Status colours**: do mez light blue, disease orange, poison green and nearsight purple match the colours in the game? If not, take a screenshot and adjust them.
- [ ] **Map**: group numbers 1 to 8
- [ ] **Blackthorn warmap** (`Options/RealmWar/OF`): are supply camps and scouting outposts shown? The slots are there, the test server has none.
- [ ] **Bars at 0 %**: nothing left over after login (target) and out of range (Group Helper)?
- [x] **Fourth quickbar**: switch is back in the options window on Eden, seen in the real game
- [ ] **Mini group on Eden**: do clicks go through the empty window? Our vertical health bars may prevent it.
- [ ] **Item and ability popups on Eden**: Eden draws its own, do they look fine next to our windows?

## Afterwards

- [x] Merge `Refactor` into `main`
- [x] Test releases `v2.1.0-beta.1` to `v2.1.0-beta.6`
- [ ] Publish the final release `v2.1.0` when the checks above are fine

## Done

- [x] All windows in the new style, including custom0 to custom19 (0, 9, 11 and 19 are free slots)
- [x] Variants in `Options`: HUD, floating target, target, performance, RealmWar
- [x] Interface Elements links every window, warmap button in the menu bar fixed
- [x] Unused images, XML entries and `Maps/maps.7z` removed
- [x] All UI graphics and icon sheets are built from SVG, the coloured glow behind the weapons is a real gradient
- [x] 4K version in every release, with 1024 px maps
- [x] UI manager: choice between normal and 4K, with matching maps, map window and font sizes
- [x] Zone maps and war maps come from the `daoc-ui-maps` release
- [x] Map instructions in the README
- [x] Same realm colours everywhere, own colours for "vulnerable" and "neutral" in Armor Resists
