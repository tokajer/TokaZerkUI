# Colours

All colours of the TokaZerk UI, and at the end those of the overlay. In the UI, gold and silver each have exactly one tone, do not add a second one.

## Text and accents

| Purpose | Colour | RGB |
|---|---|---|
| Gold: column titles, selected and hovered symbols | `#E2B862` | 226, 184, 98 |
| Silver: symbols, ticks, hover frames, table text | `#CCCDD2` | 204, 205, 210 |
| Eden teal: headings, active tabs | `#38A59D` | 56, 165, 157 |
| White: titles, button text | `#FFFFFF` | 255, 255, 255 |
| Light grey: body text | `#E5E5E5` | 229, 229, 229 |
| Grey: disabled text | `#808080` | 128, 128, 128 |

Other text greys:

| Used for | Colour |
|---|---|
| Labels in the attributes and group tabs | `#C8C8C8` |
| Numbers on the HUD arcs | `#E0E0E0` |
| Class names in the mini group | `#999999` |
| Battlegroup and quest texts, one highlighted font | `#C0C0C0` |
| Normal or highlighted text of some shared fonts | `#E1E1E1` |
| Disabled text of some shared fonts | `#7F7F7F`, `#666666`, `#CCCCCC` |

Coloured text:

| Used for | Colour |
|---|---|
| Endurance number in the Healers Helper and Group Helper V2 | `#41CC3D` |
| Power number in the Healers Helper and Group Helper V2 | `#FFFC20` |
| Hp, Af and Ws in Mini Stats; body, energy and spirit in Mini Resists | `#9999FF` |
| Target name, until the server sends its own colour | `#FFFF00` |
| Armor Resists: resistant / neutral / vulnerable | `#D6D3D6` / `#005DD6` / `#731010` |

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

## Realms

The realms do not have the same tones everywhere.

| Where | Albion | Midgard | Hibernia |
|---|---|---|---|
| Large realm symbols (warmap) | `#C22F2F` | `#3F6FD8` | `#3C9A46` |
| Armor Resists | `#731010` | `#005DD6` | `#187508` |
| Target Resists | `#F70000` | `#0069EF` | `#00FF18` |
| Realm Bonuses | `#FF0033` | `#6666FF` | `#009933` |

## Bars

| Bar | Colour |
|---|---|
| Health | `#741616` |
| Health in HUD arcs and group windows | `#721010` |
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

### Bar colours to choose from

Each colour is a subfolder of `assets/textures/Bars/Health`, `Power`, `Endo` and `Target`. To switch, close the game and copy the `.tga` file from the subfolder into `assets/textures/Bars`. The values are set in `BAR_COLOURS` in `assets/psd-files/tokazerk/build_textures.py`.

| Folder | Colour |
|---|---|
| Arapawa | `#0A0A55` |
| Biscay | `#1F4169` |
| Blue | `#0A344A` |
| Cyan | `#0E7061` |
| Disco | `#72104A` |
| Eucalyptus | `#0B6132` |
| Gold | `#F1D032` |
| Gray | `#979797` |
| Green | `#1C520B` |
| Laurel | `#1C7507` |
| Magenta | `#6D1C6D` |
| Matisse | `#135F92` |
| Orange | `#723910` |
| Red | `#721010` |
| Yellow | `#A89615` |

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
| Attack mode frame | `#FF0000` |
| Compass in combat | `#FF3030` |
| Group Helper warning frame, four levels | `#FF0000`, `#FFFF00`, `#8080FF`, `#808080` |
| Performance: bad / medium / good | `#D03434` / `#F1D032` / `#50DC5A` |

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
