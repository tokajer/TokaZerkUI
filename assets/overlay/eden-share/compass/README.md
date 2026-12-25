# TokaZerk compass for the Eden launcher overlay

The look of the TokaZerk UI compass in the **Round dial** style with the
**Eden - Dark** design: a gold ring as view pointer at 12 o'clock, behind the
letters, the DAoC logo in silver in the middle, silver letters and rim.

Settings it is made for: Style "Round dial", Cardinal size and In-between
size 155 %.

- `compass.css`: the launcher's compass.css of this version with our values
  and rules, ready to drop into the overlay folder.
- `compass-tokazerk.css`: only what we add: the variables (first :root) and
  the rules. They only act on `.cm-root.design-dark.style-round`, so other
  styles and the light design stay as they are. The logo is a CSS mask with
  the PNG inline (base64).

Colours: disc #0A0A0A, rim, letters and logo #CCCDD2, ring #E2B862 on
#0A0A0A, facing marker #38A59D. The share code for the compass (colours and
options) is in share-codes.txt.
