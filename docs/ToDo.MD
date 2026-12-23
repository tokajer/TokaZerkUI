# ToDo

As of 2026-12-23, branch `Refactor`

## To decide

- [x] **Warmap symbols**: the new 3D set is the default for New Frontiers, the old ones are in `Options/RealmWarSymbols/NF_Classic`

## To check in the real game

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

- [ ] Merge `Refactor` into `main`
- [ ] Publish a new release (tag `vX.Y.Z`)

## Done

- [x] All windows in the new style, including custom0 to custom19 (0, 9, 11 and 19 are free slots)
- [x] Variants in `Options`: HUD, floating target, target, performance, RealmWar
- [x] Interface Elements links every window, warmap button in the menu bar fixed
- [x] Unused images, XML entries and `Maps/maps.7z` removed
- [x] Map instructions in the README
- [x] Same realm colours everywhere, own colours for "vulnerable" and "neutral" in Armor Resists
