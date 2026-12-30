# Custom Windows

The game offers 20 custom windows, `custom0` to `custom19`. Three of them are free and can be used for something new.
As of 2026-12-30.

## Free slots

| Window | File | Command | Used to be |
|---|---|---|---|
| `custom0` | [custom0_window.xml](../custom0_window.xml) | `ToggleCustom0` | UI manager, now part of Interface Elements |
| `custom1` | [custom1_window.xml](../custom1_window.xml) | `ToggleCustom1` | Group Helper V2, now `Options/HealersHelper/Wide` |
| `custom19` | [custom19_window.xml](../custom19_window.xml) | `ToggleCustom19` | Eden info, now in the launcher |

They are identical placeholders: a small window titled **FREE** that shows its own file name. They are linked only in Interface Elements, under "Free Slots:".

### Using a free slot

1. Build the new window in the placeholder file. Keep the file name, `<Name>` and `<WindowId>` as they are, the game finds the window by them.
2. Replace the title `FREE` and remove the placeholder text.
3. In [interface_elements_window.xml](../interface_elements_window.xml), find the button with the matching `ToggleCustom…` command, change its label and move it from "Free Slots:" to the group it belongs to.
4. Update this file and the free slots listed in [HANDOVER.md](HANDOVER.md).

To free a slot again, copy one of the placeholders over it, adjust the number in `<Name>`, `<WindowId>` and the placeholder text, and set the button label back to `FREE`.

## Slots in use

The name is the button label in Interface Elements.

| Window | Name |
|---|---|
| `custom2` | Target Window (variants in `Options/TargetWindow`) |
| `custom3` | RR Chart |
| `custom4` | Status Window |
| `custom5` | Health (Float) |
| `custom6` | Mini Stats |
| `custom7` | Group Helper (variant in `Options/GroupHelper`) |
| `custom8` | Mini Toolbar |
| `custom9` | Money (variant in `Options/Money`) |
| `custom10` | Healers Helper (variants in `Options/HealersHelper`) |
| `custom11` | Wallet |
| `custom12` | Target Resists |
| `custom13` | Armor Resists |
| `custom14` | Crafting Journal |
| `custom15` | Mini Resists |
| `custom16` | Endurance (Float) |
| `custom17` | Power (Float) |
| `custom18` | Pulse |
