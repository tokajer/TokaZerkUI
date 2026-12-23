# Eden launcher overlays in TokaZerk colours

The Eden launcher draws its own overlays over the game: FCT, cast bar, compass, buffs, maps and more. This page explains how to give them the colours of the TokaZerk UI. The colours are taken from [COLOURS.md](COLOURS.md).

The overlay files are not part of this repo. They are in the launcher's settings folder, so every PC has to be set up once.

## Where the files are

| System | Folder |
|---|---|
| Linux | `~/.config/eden-launcher/overlay/` |
| Windows | `%APPDATA%\eden-launcher\overlay\` |

- `<module>.css` holds the look of one overlay, for example `compass.css` or `tasks.css`. A file in this folder replaces the one that comes with the launcher.
- `<module>-presets/custom.css` holds a short list of colours. The launcher uses it when the preset is set to "custom" in the overlay settings (in `config.json` under `overlayPresets`). FCT, Action, Perf and Fight work this way.
- With hot reload on, the launcher picks up a saved file at once. A new preset folder needs a restart of the launcher.

Make a backup of the folder before you change anything.

## How it works

1. In the overlay settings, set **Design** to **Eden - Dark** for every module that offers it. Our colours only go into the dark design.
2. In each `<module>.css`, change only the values in the **first** `:root { … }` block. The customizer in the launcher reads only that block. Only the variables with `dark` in their name count for Eden - Dark, for example `--c-dark-text` or `--maps-dark-bg`.
3. For FCT, Action, Perf and Fight, write the colours into `<module>-presets/custom.css` as a `:root { … }` block and set the preset to "custom".
4. Leave the colours of markers on the maps, realm colours and the status colours of crafting items alone. They have to stand out on the game picture.

**After a launcher update:** A file in the folder keeps replacing the new one from the launcher, even when it is out of date. That happened to `compass.css` in December 2026: its layout no longer fitted the launcher. In that case take the current file from the launcher and change its colours again. The launcher files are in the AppImage under `resources/app.asar` → `resources/overlay/`. Extract them with `eden_launcher.appimage --appimage-extract "resources/*"`.

## Colours

| Purpose | Colour |
|---|---|
| Panel background | `rgba(21, 21, 21, 0.83)` (`#151515`, like the windows) |
| Tooltip background | `rgba(12, 12, 12, 0.96)` (`#0C0C0C`) |
| Frames, labels, secondary text | `#CCCDD2` silver |
| Body text | `#E5E5E5` |
| Titles, spell names | `#FFFFFF` |
| Faint text | `#808080` |
| Headings, values, active state | `#38A59D` Eden teal |
| Quest titles, rewards, column titles, accents | `#E2B862` gold |
| Warnings, debuffs, failures | `#C22F2F` |
| Bars | Health `#721010`, endurance `#1C7507`, power `#F1D032`, cast and pool `#1F4169`, pet and charges `#93541C` |

The FCT keeps its own colours, see [COLOURS.md](COLOURS.md#floating-combat-text).

## Settings per module

### Presets (`<module>-presets/custom.css`)

| Module | Variable | Value |
|---|---|---|
| Action (cast bar) | `--bg-1`, `--bg-2` | `rgba(21, 21, 21, 0.83)` |
| | `--text` / `--text-mute` | `#FFFFFF` / `#E5E5E5` |
| | `--cast-fill`, `--ramp-flash` | `#1F4169` |
| | `--style-fill`, `--glow-quickcast` | `#FFA500` |
| | `--style-tick` | `#38A59D` |
| | `--style-fail`, `--style-grace` | `#C22F2F` |
| | `--pet-fill` | `#22D3EE` |
| | `--glow-moc` | `#C89BFF` |
| | `--interrupted-bg` / `--interrupted-stroke` | `#800080` / `#B300B3` |
| Perf | `--bg-panel` | `rgba(21, 21, 21, 0.83)` |
| | `--color-label` / `--color-value` | `#CCCDD2` / `#38A59D` |
| | `--border-panel` | `rgba(204, 205, 210, 0.35)` |
| | `--font-family-mono` | `'Toka', sans-serif` |
| Fight | `--bg-window-tint` | `rgba(21, 21, 21, 0.83)` |
| | `--border-window` / `--border-header` / `--border-th` | silver at 0.35 / 0.20 / 0.12 |
| | `--bg-realm-alb` / `-mid` / `-hib` | `#C22F2F` / `#3F6FD8` / `#3C9A46` at 0.15, `-hover` 0.25, `-alt` 0.08 |
| | `--color-text` / `--color-th` | `#E5E5E5` / `#E2B862` |
| | `--color-class`, `--color-mode`, `--color-close` | `#CCCDD2` |
| | `--color-guild` | `#808080` |
| | `--color-duration` | `#38A59D` |
| | `--color-winner` / `--color-loser` | `#3C9A46` / `#C22F2F` |
| | `--color-kills` / `--color-deaths` | `#E2B862` / `#C22F2F` |
| | `--color-dmg-done` / `--color-dmg-taken` | `#FFA500` / `#FF0000` |
| | `--color-heal-done` / `--color-heal-recv` | `#005DD6` / `#00D6C7` |
| | `--color-cc` | `#F1D032` |

### Module files (`<module>.css`, first `:root`)

| Module | Variable | Value |
|---|---|---|
| Buff window | `--bw-debuff`, `--bw-coexist` | `#C22F2F` |
| | `--bw-immunity` | `#CCCDD2` |
| | `--bw-low` | `#F1D032` |
| | `--bw-pulse` | `#38A59D` |
| | `--bw-resist` | `#B300B3` |
| Conc window | `--cw-pool` / `--cw-pool-high` / `--cw-pool-full` | `#1F4169` / `#F1D032` / `#C22F2F` |
| | `--cw-mine` / `--cw-charge` | `#F1D032` / `#93541C` |
| Pulse window | `--pw-bar` / `--pw-warn` | `#1F4169` / `#C22F2F` |
| Storm | `--storm-fill` / `--bg-darker` | `#800080` / panel background |
| Links | `--link-guard` / `-protect` / `-intercept` / `-engage` | `#1C7507` / `#1F4169` / `#F1D032` / `#721010` |
| Tasks | `--task-bg` | panel background |
| | `--task-edge`, `--task-prog` | `#CCCDD2` |
| | `--task-title`, `--task-reward` | `#E2B862` |
| | `--task-text` / `--task-dim` | `#E5E5E5` / `#38A59D` |
| | `--task-done` / `--task-mission` / `--task-campaign` | `#B300B3` / `#1F4169` / `#C89BFF` |
| Tooltip | `--dark-panel-bg`, `--dark-header-bg` | tooltip background |
| | `--dark-panel-border`, `--dark-header-border`, `--dark-stat-label-text` | `#CCCDD2` |
| | `--dark-spell-name-text` | `#FFFFFF` |
| | `--dark-body-text`, `--dark-description-text` | `#E5E5E5` |
| | `--dark-stat-value-text`, `--dark-section-heading-text` | `#38A59D` |
| Group Pets | `--gp-dark-surf` | panel background |
| | `--gp-dark-border` | `rgba(204, 205, 210, 0.75)` |
| | `--gp-dark-name`, `--gp-dark-scroll` | `#CCCDD2` |
| | `--gp-dark-lvl` | `#FFFFFF` |
| | `--gp-dark-hi`, `--gp-dark-mid`, `--gp-dark-low` | `#721010` |
| | `--gp-cc-mez` / `-disease` / `-nearsight` | `#00FFFF` / `#FD8F4D` / `#D19DFB` |
| | `--gp-cc-stun` / `-root` / `-diffregion` | `#1F4169` / `#F1D032` / `#CCCDD2` |
| Maps | `--maps-dark-bg`, `--maps-dark-surface` | panel background |
| | `--maps-dark-map-frame`, `--maps-dark-edge`, `--maps-dark-edge-soft`, `--maps-dark-muted` | `#CCCDD2` |
| | `--maps-dark-title` / `--maps-dark-text` / `--maps-dark-faint` | `#FFFFFF` / `#E5E5E5` / `#808080` |
| | `--maps-dark-accent`, `--maps-dark-feed` | `#E2B862` |
| | `--maps-dark-accent-dim` | `#38A59D` |
| | `--maps-dark-on-accent` | `#151515` |
| | `--maps-poi-dungeon` | `#C22F2F` |
| Crafting | `--gold` | `#E2B862`, `--gold-edge` and `--gold-glow` in the same tone |
| | `--dark-ink` / `--dark-ink-dim` / `--dark-ink-faint` / `--dark-cream` | `#E5E5E5` / `#CCCDD2` / `#808080` / `#E5E5E5` |

## Compass

The compass looks like the UI compass from `compass.xml` (`tokazerk_compass`). It needs the colours and a few more rules.

**Colours** (first `:root` of `compass.css`):

| Variable | Value | Used for |
|---|---|---|
| `--c-dark-b1`, `--c-dark-b2` | `rgba(10, 10, 10, 0.59)` | Disc, flat (`#0A0A0A` alpha 150) |
| `--c-dark-surf` | panel background | Strip and minimal styles |
| `--c-dark-bd` | `#CCCDD2` | Rim |
| `--c-dark-text`, `--c-dark-n` | `#CCCDD2` | Letters; N is not coloured, as in the UI |
| `--c-dark-dim` | `rgba(204, 205, 210, 0.67)` | Letters between N, E, S and W |
| `--c-dark-tick` / `--c-dark-tickmaj` | silver at 0.35 / 0.80 | Ticks |
| `--c-dark-acc` | `#E2B862` | Ring at 12 o'clock (view direction) |
| `--c-dark-char` | `#38A59D` | Marker for the way the character faces |
| `--c-dark-wp` / `--c-dark-rally` | `#F1D032` / `#FFFFFF` | Waypoint / rally point |

**Extra rules** at the end of `compass.css`. They only work in the "Round dial" style; the other styles only get the colours.

```css
.cm-root.design-dark { --font-title: 'Toka', sans-serif; }
.cm-root.design-dark .cm-label span,
.cm-root.design-dark .cm-out { text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85); }
.cm-root.design-dark.style-round .cm-dial {
  border-width: 1.5px;
  box-shadow: 0 1px 6px rgba(0, 0, 0, 0.45);
}
/* Letters above the ring, the marker above both */
.cm-root.design-dark.style-round .cm-ring { z-index: 2; }
.cm-root.design-dark.style-round .cm-char { z-index: 3; }
/* The view pointer becomes the gold ring of the UI compass. It is
   sized from the cardinal size, so the front letter sits inside it.
   Centre = radius 64 - 8 * cardscale (label arm 60px, span 4px past it). */
.cm-root.design-dark.style-round .cm-ptr {
  z-index: 1; box-sizing: border-box;
  top: calc(16px + 8px * var(--c-cardscale, 1)); transform: translate(-50%, -50%);
  width: calc(26px * var(--c-cardscale, 1)); height: calc(26px * var(--c-cardscale, 1));
  border: 1.5px solid var(--c-acc); border-radius: 50%;
  background: rgba(10, 10, 10, 0.92); filter: none;
}
/* DAoC logo in the middle, silver */
.cm-root.design-dark.style-round .cm-dial::after {
  content: ''; position: absolute; left: 50%; top: 50%; z-index: 0;
  width: 46px; height: 41px; transform: translate(-50%, -50%);
  background: #cccdd2; pointer-events: none;
  -webkit-mask: url("data:image/png;base64,…") center / contain no-repeat;
          mask: url("data:image/png;base64,…") center / contain no-repeat;
}
/* The degrees readout would sit on the logo */
.cm-root.design-dark.style-round:not(.no-deg) .cm-dial::after { visibility: hidden; }
```

In place of `…`, use the base64 of [daoc_logo.png](../assets/psd-files/tokazerk/daoc_logo.png) (`base64 -w0 daoc_logo.png`). The mask takes the shape of the logo, and `background` sets its colour.

In the UI the logo turns red in combat. The overlay cannot do that, because its CSS does not know whether you are in combat.
