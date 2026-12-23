# ToDo

As of 2026-12-23, branch `Refactor`

## To decide

- [ ] **Warmap symbols** (keeps, towers, swords, flames in `assets/tokazerk/map_icons.tga`): redraw or keep as they are?
- [ ] **Realm colours**: Armor Resists (`custom13`), Target Resists (`custom12`), Realm Bonuses and the large warmap symbols use different tones. Suggestion: use the warmap tones everywhere, Albion `#C22F2F`, Midgard `#3F6FD8`, Hibernia `#3C9A46`. Current values are in [COLOURS.md](COLOURS.md). In Armor Resists, "vulnerable" and "neutral" share the Albion and Midgard tones, so decide on those too.

## To check in the real game

These windows were only tested with sample values, not with a real group.

- [ ] **Healers Helper** (`custom10`), **Group Helper** (`custom7`), **Group Helper V2** (`custom1`): empty slots, dead members, long names
- [ ] **Status Window** (`custom4`): does the right tile light up for mez, disease, nearsight and poison?
- [ ] **Status colours**: do mez light blue, disease orange, poison green and nearsight purple match the colours in the game? If not, take a screenshot and adjust them.
- [ ] **Map**: group numbers 1 to 8
- [ ] **Blackthorn warmap** (`Options/RealmWar/OF`): are supply camps and scouting outposts shown? The slots are there, the test server has none.
- [ ] **Blue target variant** (`Options/TargetWindow/blue(TokaZerk)`)
- [ ] **Fourth quickbar**: is there a switch for it in the options on Eden? Only three could be found in the client and the test client.

## Afterwards

- [ ] Merge `Refactor` into `main`
- [ ] Publish a new release (tag `vX.Y.Z`)

## Done

- [x] All windows in the new style, including custom0 to custom19 (0, 9, 11 and 19 are free slots)
- [x] Variants in `Options`: HUD, floating target, target, performance, RealmWar
- [x] Interface Elements links every window, warmap button in the menu bar fixed
- [x] Unused images, XML entries and `Maps/maps.7z` removed
- [x] Map instructions in the README
