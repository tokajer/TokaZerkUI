# Colours

All colours of the TokaZerk UI, and at the end those of the launcher overlays. In the UI, gold and silver each have exactly one tone, do not add a second one.

## Text and accents

| Purpose | Colour | RGB |
|---|---|---|
| Gold: column titles, clock, highlighted text, other selected and hovered symbols | `#E2B862` | 226, 184, 98 |
| Silver: symbols, ticks, hover frames, table text | `#CCCDD2` | 204, 205, 210 |
| Eden teal: headings, active tabs, active or hovered symbols in the menu bar, the character tab bar and the warmaps | `#38A59D` | 56, 165, 157 |
| White: titles, button text | `#FFFFFF` | 255, 255, 255 |
| Light grey: body text | `#E5E5E5` | 229, 229, 229 |
| Grey: disabled text | `#808080` | 128, 128, 128 |

Other text greys:

| Used for | Colour |
|---|---|
| Labels in the attributes and group tabs | `#C8C8C8` |
| Class names in the mini group | `#999999` |
| Battlegroup and quest texts, one highlighted font | `#C0C0C0` |
| Disabled text of one shared font | `#666666` |

Coloured text:

| Used for | Colour |
|---|---|
| Endurance number in the Healers Helper | `#3C9A46` |
| Power number in the Healers Helper | `#F1D032` |
| Hp, Af and Ws in Mini Stats; body, energy and spirit in Mini Resists | `#9999FF` |
| Target name, until the server sends its own colour | `#F1D032` |
| Armor Resists: resistant / neutral / vulnerable | `#CCCDD2` / `#808080` / `#FD8F4D` |

## Windows

| Purpose | Colour |
|---|---|
| Window background | `#151515`, alpha 191 (75 %) |
| Bar track | `#000000`, alpha 213 |
| Input fields and lists | `#0A0A0A`, alpha 64, on top of the window (together about 81 %) |
| Field behind numbers on group tiles | `#0A0A0A`, alpha 213 |
| Raised panel | `#1C1C1C`, alpha 235 |
| Tooltip, menu rows | `#0C0C0C`, alpha 245 |
| Button / disabled button | `#000000` / `#101010` |
| Tick box, hovered | `#DFDFE4` |
| Tick inside the silver box | `#121212` |
| Active chat tab | `#151515` with `#38A59D` at alpha 90, teal edge, white text |
| Circle behind a hovered or selected symbol | `#0A0A0A`, alpha 179, silver edge |

**Window opacity.** The client multiplies our texture with the *Window Alpha* of each window. Eden's `default.ini` starts these windows at 68 in every resolution: community, mount, title, concentration, mini friends, mini pet, group buffs, floating group, new summary, group finder, group results and the character pages (`stats_*`). They draw `tokazerk_window` twice, which gives 76 %, the same as 75 % at alpha 100. A new window that starts at 68 needs the second layer too. The chat (Main 58, Combat 38) has the window frame in `Background` and in the chat field: about 68 % and 49 %. Characters the client set up without these values have 100 everywhere: the double windows are then about 94 %, readable but darker. The UI files cannot detect that; `build_overlay.py` corrects it (see [OVERLAY.md](OVERLAY.md)).

The inventory picture cannot be see-through, so it uses solid greys for areas and lines. The housing garden uses one of them for its grid.

| Used for | Colour |
|---|---|
| Bag list and money field, bag column | `#0F0F0F` |
| Garden grid | `#303030` |
| Inventory outline | `#343434` |
| Frame of the bag list and money field | `#484848` |
| Frame of the item slots | `#5A5A5A` |

## Realms

The same tones everywhere: warmap symbols, Armor Resists, Target Resists and Realm Bonuses.

| Realm | Colour | RGB |
|---|---|---|
| Albion | `#C22F2F` | 194, 47, 47 |
| Midgard | `#3F6FD8` | 63, 111, 216 |
| Hibernia | `#3C9A46` | 60, 154, 70 |

## Bars

| Bar | Colour |
|---|---|
| Health | `#721010` |
| Endurance | `#1C7507` |
| Power | `#F1D032` |
| Target | `#0B6132` |
| Target in the summary and the HUD arcs | `#1F4169` |
| Target, purple variants of the target window and the summary | `#800080` |
| Pet | `#93541C` |
| Experience: level | `#1F4169` |
| Experience: realm | `#9F5627`, alpha 180 |
| Experience: champion | `#1C7507`, segments `#297F08` alpha 180 |
| Mini group, missing health / dead | `#721010` / `#2A0808` |

The power yellow is a bar colour, not a gold tone.

Bars of your own and the target (floating bars, Summary, target windows): endurance `#0B6132`, target `#1F4169`. Colours to choose from in `Options/BarColors`:

| Bar | Choices |
|---|---|
| Health | green `#0B6132`, blue `#1F4169`, purple `#800080` |
| Power | blue `#3F6FD8`, purple `#800080` |
| Endurance | yellow `#F1D032`, orange `#93541C` |
| Target | purple `#800080`, red `#721010`, green `#0B6132`, orange `#93541C` |

The four standard bars are set in `BARS` in `assets/psd-files/tokazerk/build_textures.py`. To change a colour, change the value there and run the script.

## Group tiles

One flat colour per tile, depending on the value.

| Value | Colour |
|---|---|
| Low | `#721010` |
| Medium | `#F1D032` |
| High | `#0B6132` |

`Options/HealersHelper/Colorblind` avoids red and green, and the pattern alone tells the levels apart: low is `#3F6FD8` with vertical stripes, medium `#F1D032` with diagonal stripes, high plain `#808080`. The target tile in `Options/HealersHelper/Target` is `#1F4169`.

**Colour-blind mode** (`Options/Colorblind`, made by `colourblind` in `svgkit.py` and `colourblind_atlases` in `build_textures.py`). The tones were chosen with a simulation of all three kinds of colour blindness, so that no two bars look alike and names stay readable on them:

| Used for | Colour |
|---|---|
| Health, low health level | `#3F6FD8` |
| Health in the mini group, where class names are grey | `#1F4169` |
| Endurance | `#D07A28` |
| Power, medium health level | `#F1D032` |
| Target | `#505050` |
| High health level | `#808080` |
| Dead members, because the client writes their name in dark red | `#8C8C8C`, mini group `#D8D8D8` |
| Group Helper warning frame, four levels | white 4 px, `#F1D032` 3 px, `#3F6FD8` 2 px, `#808080` 1 px |

## Status effects

| Effect | Colour |
|---|---|
| Mez | `#00FFFF` |
| Stun | `#3F6FD8` |
| Root | `#F1D032` |
| Disease | `#FD8F4D` |
| Poison | `#9BFF85` |
| Nearsight | `#D19DFB` |

The health bars in the `Status` folders of `Options/GroupHelper`, `Options/GroupWindow` and `Options/HealersHelper/Large` and `Small` use darker colours of the palette, because the client writes the name in the bright colour on top of them. They are set in `STATUS_FILL` in `svgkit.py`. The frame of the tile, also in `Options/HealersHelper/Status`, has the bright colour of the table above (`STATUS_FRAME`).

| Effect | Bar |
|---|---|
| Mez | `#1C534F`, the teal accent at half brightness |
| Stun | `#1F4169` |
| Root | `#6E5F17`, the yellow darkened |
| Disease | `#93541C` |
| Poison | `#0B6132` |
| Nearsight | `#800080` |

## Warnings and signals

| Purpose | Colour |
|---|---|
| Attack mode frame | `#C22F2F` |
| Compass in combat | `#C22F2F` |
| Group Helper warning frame, four levels | `#C22F2F`, `#F1D032`, `#3F6FD8`, `#808080` |
| Performance: bad / medium / good | `#C22F2F` / `#F1D032` / `#3C9A46` |

## Coins

| Coin | Colour |
|---|---|
| Copper | `#C07A45` |
| Silver | `#CCCDD2` |
| Gold | `#E2B862` |
| Platinum | `#9CC4DC` |
| Mithril | `#8A8F98` |

## Overlay

The Eden launcher overlays use the UI colours above and the UI font. [build_overlay.py](../assets/overlay/build_overlay.py) writes them; [OVERLAY.md](OVERLAY.md) explains how and lists the colours. The floating combat text takes the nearest UI colour where there is one. Critical hit, critical damage taken, critical heal, immune and miss keep their own:

### Floating combat text

| Text | Colour |
|---|---|
| Damage, spell damage | `#E2B862` gold |
| Critical hit | `#B300B3` (own) |
| Damage taken | `#C22F2F` |
| Critical damage taken | `#FF0000` (own) |
| Pet damage | `#38A59D` teal |
| Heal | `#3F6FD8` |
| Critical heal | `#00A0D6` (own) |
| Heal received | `#38A59D` teal |
| Immune | `#800080` |
| Miss | `#C0C0C0` |
| Block | `#9CC4DC` |
| Parry | `#D19DFB` |
| Evade | `#9BFF85` |
| Morph | `#D19DFB` |
| Centred message | `#E2B862` gold |
| Alternative message 1 | `#9CC4DC` |
| Alternative message 2 | `#C0C0C0` |
