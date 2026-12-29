# TokaZerk compass for the Eden launcher overlay

The look of the TokaZerk UI compass in the **Round dial** style with the
**Eden - Dark** design: a gold ring as view pointer at 12 o'clock, behind the
letters, the DAoC logo in silver in the middle, silver letters and rim.

Settings it is made for: Style "Round dial", Cardinal size and In-between
size 155 %.

## Size

One variable sets the size of the whole dial, `--c-dialscale` in the first
`:root` of both files. Ring, logo, letters and the window box follow it.

| `--c-dialscale` | Dial | NE, SE, SW, NW |
|---|---|---|
| `1` | 160px, the launcher's size | letters |
| `0.7` | 112px | letters |
| `0.5` (ours) | 80px | dots |
| `0.4` | 64px | dots |

Up to 0.65 the four letters are too small to read, so they become dots.

To make it an option for players, a slider in `compass.vars.json` could set the
variable on `.cm-root`, the way "Cardinal size (%)" sets `--c-cardscale`:

```json
{ "name": "dialSize", "kind": "slider", "label": "Dial size (%)", "default": 100,
  "min": 40, "max": 150, "step": 5, "group": "Layout",
  "showWhen": { "style": ["Round dial"] } }
```

`compass.js` then has to set `--c-dialscale` to `dialSize / 100`. Without the
variable the rules fall back to 1.

## Files

- `compass.css`: the launcher's compass.css of this version with our values
  and rules, ready to drop into the overlay folder.
- `compass-tokazerk.css`: only what we add: the variables (first :root) and
  the rules. They only act on `.cm-root.design-dark.style-round`, so other
  styles and the light design stay as they are. The logo is a CSS mask with
  the PNG inline (base64).

Colours: disc #0A0A0A, rim, letters and logo #CCCDD2, ring #E2B862 on
#0A0A0A, facing marker #38A59D. The share code for the compass (colours and
options) is in share-codes.txt.
