# Colours

All colours of the TokaZerk UI, and at the end those of the overlay. In the UI, gold and silver each have exactly one tone, do not add a second one.

## Text and accents

| Purpose | Colour | RGB |
|---|---|---|
| Gold: column titles, clock, symbols of the menu bar, highlighted text, other selected and hovered symbols | `#E2B862` | 226, 184, 98 |
| Silver: symbols, ticks, hover frames, table text | `#CCCDD2` | 204, 205, 210 |
| Eden teal: headings, active tabs, active symbols in the menu bar, the character tab bar and the warmaps | `#38A59D` | 56, 165, 157 |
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
| Endurance number in the Healers Helper and Group Helper V2 | `#3C9A46` |
| Power number in the Healers Helper and Group Helper V2 | `#F1D032` |
| Hp, Af and Ws in Mini Stats; body, energy and spirit in Mini Resists | `#9999FF` |
| Target name, until the server sends its own colour | `#F1D032` |
| Armor Resists: resistant / neutral / vulnerable | `#CCCDD2` / `#808080` / `#FD8F4D` |

## Windows

| Purpose | Colour |
|---|---|
| Window background | `#151515`, alpha 212 |
| Bar track | `#000000`, alpha 213 |
| Input fields and lists | `#0A0A0A`, alpha 213 |
| Raised panel | `#1C1C1C`, alpha 235 |
| Tooltip, menu rows | `#0C0C0C`, alpha 245 |
| Button / disabled button | `#000000` / `#101010` |
| Tick box, hovered | `#DFDFE4` |
| Tick inside the silver box | `#121212` |
| Active chat tab | `#151515` with `#38A59D` at alpha 90, teal edge, white text |
| Circle behind a hovered or selected symbol | `#0A0A0A`, alpha 179, silver edge |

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
| Target, purple variant | `#800080` |
| Pet | `#93541C` |
| Experience: level | `#1F4169` |
| Experience: realm | `#9F5627`, alpha 180 |
| Experience: champion | `#1C7507`, segments `#297F08` alpha 180 |
| Mini group, missing health / dead | `#721010` / `#2A0808` |

The power yellow is a bar colour, not a gold tone.

The four standard bars are set in `BARS` in `assets/psd-files/tokazerk/build_textures.py`. To change a colour, change the value there and run the script.

## Group tiles

One flat colour per tile, depending on the value.

| Value | Colour |
|---|---|
| Low | `#721010` |
| Medium | `#F1D032` |
| High | `#0B6132` |

## Status effects

| Effect | Colour |
|---|---|
| Mez | `#00FFFF` |
| Disease | `#FD8F4D` |
| Poison | `#9BFF85` |
| Nearsight | `#D19DFB` |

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

These colours are for the overlay, not for the UI files. It has its own gold.

| Purpose | Colour |
|---|---|
| Background | `#181717`, opacity 0.92 |
| Eden teal | `#38A59D` |
| Mint turquoise | `#63C6C9` |
| Grey | `#C0C0C0` |
| Light grey | `#E5E5E5` |
| Very light grey | `#E8E8E8` |
| Health red | `#721010` |
| Light red | `#8E2222` |
| Lighter red | `#B42F2F` |
| Endurance green | `#1C7507` |
| Power yellow | `#F1D032` |
| Blue | `#1F4169` |
| Light blue | `#3779C2` |
| Gold | `#6D5E41` |
| Orange brown | `#93541C` |
| Orange | `#B64D0A` |

### Floating combat text

| Text | Colour |
|---|---|
| Damage | `#FFA500` |
| Spell damage | `#FFA500` |
| Critical hit | `#B300B3` |
| Damage taken | `#FF0000` |
| Pet damage | `#22D3EE` |
| Heal | `#005DD6` |
| Critical heal | `#00A0D6` |
| Heal res | `#00D6C7` |
| Immune | `#800080` |
| Miss | `#C0C0C0` |
| Block | `#60A5FA` |
| Parry | `#C084FC` |
| Evade | `#4ADE80` |
| Morth | `#C89BFF` |
| Centred message | `#6D5E41` |
| Alternative message 1 | `#88BBFF` |
| Alternative message 2 | `#C0C0C0` |
