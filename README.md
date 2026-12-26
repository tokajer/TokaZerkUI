# TokaZerk DAoC User Interface
[![License](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)  
[![Last Commit](https://img.shields.io/github/last-commit/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/commits/main)  
[![GitHub Stars](https://img.shields.io/github/stars/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/stargazers)  
[![GitHub Forks](https://img.shields.io/github/forks/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/network/members)  
![GitHub all releases](https://img.shields.io/github/downloads/tokajer/TokaZerkUI/total?cacheSeconds=60)

![TokaZerk UI with the main menu, Interface Elements and options open](docs/images/overview.jpg)

---

## Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
  - [Installation](#installation)
  - [Updating](#updating)
- [Usage](#usage)
  - [Opening Windows](#opening-windows)
  - [Changing the Map Style](#changing-the-map-style)
  - [Other Variants](#other-variants)
  - [Free Window Slots](#free-window-slots)
  - [Eden Launcher Overlays and Window Alpha](#eden-launcher-overlays-and-window-alpha)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)
- [Acknowledgements](#acknowledgements)

---

## About the Project

Welcome, adventurers, to a reimagined experience in the realms of Albion, Midgard, and Hibernia.  
**TokaZerk UI** is a custom user interface for **Dark Age of Camelot**, specifically tailored for the **Eden freeshard** server.

Crafted by **Tokajer** and **Zerker**, this UI combines modern readability and sleek performance with the classic DAoC vibe. Whether you're a fresh recruit or a long-time realm defender, this UI will enhance your battlefield awareness and provide a cleaner, more immersive experience.

---

## Features

- 🎨 **One consistent look** – Flat, dark windows with silver icons and a single gold tone, including the windows built into the client, such as the inventory, quickbars and dialogs.
- 🧭 **Everything in one place** – **Interface Elements** opens almost every window, sorted into groups.
- 🔤 **Font-based text** – TokaZerk uses true fonts instead of text drawn as images, so text stays crisp and readable.
- 🛡️ **Group windows** – Group Helper, Group Helper V2, Healers Helper and Mini Group.
- 📖 **In-game guides** – Crafting Journal, Realm Rank Chart, Armor Resists and Target Resists.
- 🗺️ **Switchable maps** – Choose between **large** and **small** map layouts.
- 🔧 **Variants and free slots** – Swap single windows for another version, or build your own in three free window slots.

---

## Screenshots

**In the game**

![HUD with a target selected](docs/images/hud.jpg)

**Group windows** (example data)

| Healers Helper | Group Helper | Group Helper V2 |
|---|---|---|
| ![Healers Helper](docs/images/windows/healers-helper.jpg) | ![Group Helper](docs/images/windows/group-helper.jpg) | ![Group Helper V2](docs/images/windows/group-helper-v2.jpg) |

**Crafting Journal**

![Crafting Journal, weapon page](docs/images/crafting-journal.png)

**Realm Rank Chart**

![Realm Rank Chart](docs/images/realm-rank-chart.png)

**Armor Resists**

![Armor Resists for all three realms](docs/images/armor-resists.png)

More than 90 pictures of the other windows are in the [window gallery](docs/SCREENSHOTS.md).

---

## Getting Started

### Installation

1. Download `TokaZerkUI-….zip` from the [latest release](https://github.com/tokajer/TokaZerkUI/releases) and unzip it.
2. Copy the entire `custom` folder into the `ui` folder of your game. This is typically located at:
   ```
   C:\Program Files (x86)\Electronic Arts\Dark Age of Camelot\ui
   ```
3. Launch DAoC and, on the **character selection screen**, go to:  
   `Options > Interface > Custom Skin`  
   Then select the custom UI.

### Updating

Close the game, back up your own changes and delete the old `custom` folder before you copy the new one. This way no old files are left behind.

---

## Usage

### Opening Windows

Press **Esc** to open the main menu and choose **Interface Elements**. If you have a target selected, the first press only clears the target.

The **Menu Bar** has icons for the warmap, map, realm status, bonuses, journal, crafting journal, social, commands and settings. The **T** at the top of the character window shows or hides it, the **G** does the same for the Mini Toolbar.

Windows without a title bar are moved with **Shift + left click**.

### Changing the Map Style

The `maps` folder inside `custom` holds the active map style. Each release has both styles as separate downloads:

- `TokaZerkMaps-large-….zip` for **large maps**
- `TokaZerkMaps-small-….zip` for **small maps**

Close the game, unzip the one you want into the `ui` folder and overwrite the existing files.

**Linux, when updating from an older version:** delete the old `Maps` folder first. It is now called `maps`, and with both folders the game shows the wrong maps.

Both styles are also included in the UI. To use them without another download, close the game, delete the `maps` folder, copy `Options/Maps_large` or `Options/Maps_small` into `custom` and rename the copy to `maps`.

### Other Variants

The `Options` folder has other versions of some windows. To use one, close the game and copy its files into the `custom` folder, replacing the existing ones. Keep a copy of the originals if you want to switch back.

| Folder | Changes |
|---|---|
| `Options/HUD` | New Summary window |
| `Options/Summary/Compact` | Compact Summary window: target on top, health below it, endurance and power side by side. `square` has the same window with square ends |
| `Options/floatTargetWindow` | Floating target (the default version) |
| `Options/TargetWindow` | Target health, in blue (default) or purple |
| `Options/FloatingBars/square` | Floating health, endurance, power, target and experience bars and both Summary windows with square ends instead of round ones |
| `Options/Performance` | Performance meter with signal bars |
| `Options/RealmWar` | Warmap for New Frontiers (`NF`, e.g. Eden, active by default) or Old Frontiers (`OF`, e.g. Blackthorn). On the New Frontiers maps, click the small round switch beside the realm symbol to show or hide the lines between the keeps |
| `Options/MapPointer` | Your own position on the map and the warmap: `pink` arrow (default), the same arrow in `red`, or `red_classic`, the old red drop. Copy the `assets` folder inside it into `custom` |
| `Options/RealmWarSymbols` | Symbols on the warmap. New Frontiers uses the 3D symbols by default, `NF_Classic` brings back the old ones. Old Frontiers uses the old ones by default, `OF_3D` has the 3D symbols. To go back, copy `realmwar_key.xml` from `Options/RealmWar/NF` or `OF` |

### Free Window Slots

Three custom windows are empty and labelled **FREE** in Interface Elements. [CUSTOM_WINDOWS.md](docs/CUSTOM_WINDOWS.md) explains how to build your own window in them.

### Eden Launcher Overlays and Window Alpha

The script [build_overlay.py](assets/overlay/build_overlay.py) gives the overlays of the Eden launcher (FCT, cast bar, compass, buffs, maps, shop and more) the colours and the font of this UI. It needs Python 3 and nothing else. **Close the game first**, then run in the `custom` folder:

```
python3 -B assets/overlay/build_overlay.py --dry-run   # show what it would do
python3 -B assets/overlay/build_overlay.py             # do it
```

Run it again after every launcher update. The overlays change at the next game start.

The script also sets the window alpha of your characters to the values of Eden's `default.ini`, which this UI is made for. Chat Main gets 58 and Combat 38, so the chat no longer turns dark when you click the Group or Guild tab. It only changes characters whose windows are still at the game's built-in 100, so your own settings stay. On Linux it finds the character files in the Wine or Proton prefix of the launcher. If it does not, give the folder with `--characters DIR`. If the game is running, the script does not touch the character files, because the game would write its own values back when you log out. Backups go next to the overlay folder and next to the character folder.

Details and all options are in [OVERLAY.md](docs/OVERLAY.md).

---

## Contributing

Suggestions and improvements are welcome!  
Feel free to open issues or pull requests on the [GitHub repository](https://github.com/tokajer/TokaZerkUI).

---

## License

This project is licensed under the [GNU General Public License v3.0](LICENSE).

---

## Contact

Created by:
- [Tokajer](https://github.com/tokajer)
- [Zerker](https://github.com/zerker)

For support or questions, open an issue on GitHub.

---

## Acknowledgements

- This UI started out from GhostUI, BysanUI and countless other UIs before it. Most of it has been redrawn and rebuilt since. Thanks to their authors.
- Thanks to the Eden freeshard team for an incredible server.

## If you like our work you can

Tokajer:

[![Buy me a coffee](https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=☕&slug=tokajer&button_colour=1e4c7a&font_colour=ffffff&font_family=Inter&outline_colour=ffffff&coffee_colour=FFDD00)](https://www.buymeacoffee.com/tokajer)

