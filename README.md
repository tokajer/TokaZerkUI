# TokaZerk DAoC User Interface

[![License](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE) [![Last Commit](https://img.shields.io/github/last-commit/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/commits/main) [![GitHub Stars](https://img.shields.io/github/stars/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/stargazers) [![GitHub Forks](https://img.shields.io/github/forks/tokajer/TokaZerkUI)](https://github.com/tokajer/TokaZerkUI/network/members) [![Downloads](https://img.shields.io/github/downloads/tokajer/TokaZerkUI/total?cacheSeconds=60)](https://github.com/tokajer/TokaZerkUI/releases)

**Install it with the TokaZerk UI Manager:** [Download for Windows](https://github.com/ZZerker/tokazerk-ui-manager/releases/latest/download/TokaZerkUIManager-win-x64.exe) | [Download for Linux](https://github.com/ZZerker/tokazerk-ui-manager/releases/latest/download/TokaZerkUIManager-linux-x64.AppImage) | [How to install](#installation)

![TokaZerk UI in Hibernia with the map, Interface Elements, a target and the group windows open](docs/images/overview.jpg)

*Preview with example data, made with the TokaZerk UI Manager*

---

## Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
  - [Installation](#installation)
  - [Manual Installation](#manual-installation)
  - [Updating](#updating)
- [Usage](#usage)
  - [Opening Windows](#opening-windows)
  - [Changing the Map Style](#changing-the-map-style)
  - [Other Variants](#other-variants)
  - [4K Monitors](#4k-monitors)
  - [Free Window Slots](#free-window-slots)
  - [Eden Launcher Overlays and Window Alpha](#eden-launcher-overlays-and-window-alpha)
  - [TokaZerk Maps in the Eden Launcher (Linux)](#tokazerk-maps-in-the-eden-launcher-linux)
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

- **One consistent look:** Flat, dark windows with silver icons and a single gold tone, including the windows built into the client, such as the inventory, quickbars and dialogs.
- **Everything in one place:** **Interface Elements** opens almost every window, sorted into groups.
- **Font-based text:** TokaZerk uses true fonts instead of text drawn as images, so text stays crisp and readable.
- **Group windows:** Floating group, Group Helper, Healers Helper and Mini Group, each in several layouts. Symbols show mez, stun, root, disease, poison and nearsight.
- **Status colours:** The floating group, the Group Helper and the Healers Helper can glow in the colour of the effect, so you see at once who needs a cure.
- **Inverted bars:** The floating group and the Group Helper can show only the missing health, so the wounded stand out.
- **Colours:** Choose the colours of your own bars and the target bar, or turn on the colour-blind mode.
- **Many window versions:** Compass, Summary, target, pet, money, concentration, clock and more come in different shapes and sizes.
- **In-game guides:** Crafting Journal, Realm Rank Chart, Armor Resists and Target Resists.
- **Maps:** Zone maps in 256, 512 or 1024 px and war maps with zone names.
- **4K package:** The whole UI in double size for 3840 x 2160 monitors.
- **Easy setup:** The [TokaZerk UI Manager](https://github.com/ZZerker/tokazerk-ui-manager) installs and updates the UI and shows every version in a live preview.
- **Free slots:** Build your own windows in three free window slots.

---

## Screenshots

**The whole UI** (preview with example data)

![The UI with a group, a pet, a target, the warmap and chat](docs/images/hud.jpg)

This picture uses other window versions than the standard: the healer group, the Healers Helper with buffs, the inverted Group Helper, the wide Summary and pet windows, the bar compass and the money window with ping and FPS.

**Group windows** (example data)

| Healers Helper | Floating group | Floating group, slim and inverted |
|---|---|---|
| ![Healers Helper](docs/images/windows/healers-helper.jpg) | ![Floating group](docs/images/windows/floating-group.jpg) | ![Floating group, slim and inverted](docs/images/options/group-slim-inverted.jpg) |

| Healers Helper with buffs | Floating group for healers |
|---|---|
| ![Healers Helper with buffs](docs/images/options/helper-buffs.jpg) | ![Floating group for healers](docs/images/options/group-healer.jpg) |

| Healers Helper with large tiles | Group Helper with status colours |
|---|---|
| ![Healers Helper with large tiles](docs/images/options/helper-large.jpg) | ![Group Helper with status colours](docs/images/options/group-helper-status.jpg) |

| Healers Helper with large tiles and status colours | Healers Helper with small tiles, inverted |
|---|---|
| ![Healers Helper with large tiles and status colours](docs/images/options/helper-large-status.jpg) | ![Healers Helper with small tiles, inverted](docs/images/options/helper-small-inverted.jpg) |

| Healers Helper with status colours | Floating group with status colours |
|---|---|
| ![Healers Helper with status colours](docs/images/options/helper-status.jpg) | ![Floating group with status colours](docs/images/options/group-healer-status.jpg) |

**Colours** (example data)

| Standard | Other bar colours | Colour-blind mode |
|---|---|---|
| ![Standard](docs/images/windows/summary.jpg) | ![Other bar colours](docs/images/options/colours-green.jpg) | ![Colour-blind mode](docs/images/options/cb-summary.jpg) |

| Floating group, colour-blind | Healers Helper, colour-blind |
|---|---|
| ![Floating group, colour-blind](docs/images/options/cb-group.jpg) | ![Healers Helper, colour-blind](docs/images/options/cb-helper.jpg) |

**Compass**

| Round | 3D ring | Bar |
|---|---|---|
| ![Round](docs/images/windows/compass.jpg) | ![3D ring](docs/images/options/compass-ring.jpg) | ![Bar](docs/images/options/compass-bar.jpg) |

**Crafting Journal**

![Crafting Journal, weapon page](docs/images/crafting-journal.png)

**Realm Rank Chart**

![Realm Rank Chart](docs/images/realm-rank-chart.png)

**Armor Resists**

![Armor Resists for all three realms](docs/images/armor-resists.png)

Pictures of almost every window and of the [window options](docs/SCREENSHOTS.md#window-options) are in the [window gallery](docs/SCREENSHOTS.md).

---

## Getting Started

### Installation

**Recommended: the TokaZerk UI Manager.** It installs and updates the UI, saves your old UI as a backup and lets you choose fonts, maps and window versions with a live preview.

| Download the latest manager | |
|---|---|
| **Windows** | [TokaZerkUIManager-win-x64.exe](https://github.com/ZZerker/tokazerk-ui-manager/releases/latest/download/TokaZerkUIManager-win-x64.exe) |
| **Linux** | [TokaZerkUIManager-linux-x64.AppImage](https://github.com/ZZerker/tokazerk-ui-manager/releases/latest/download/TokaZerkUIManager-linux-x64.AppImage) |

1. Close the game and start the manager. There is nothing to install.
   - **Windows** may warn about an unknown app: **More info** → **Run anyway**.
   - **Linux:** make the file executable first: `chmod +x TokaZerkUIManager-linux-x64.AppImage`
2. Check the game folder and click **Install TokaZerk UI**.
3. Launch DAoC and, on the **character selection screen**, go to:  
   `Options > Interface > Custom Skin`  
   Then select the custom UI.

More about it is on the [page of the manager](https://github.com/ZZerker/tokazerk-ui-manager).

### Manual Installation

1. Download `TokaZerkUI-….zip` from the [latest release](https://github.com/tokajer/TokaZerkUI/releases/latest) and unzip it.
2. Copy the entire `custom` folder into the `ui` folder of your game. This is typically located at:
   ```
   C:\Program Files (x86)\Electronic Arts\Dark Age of Camelot\ui
   ```
3. Select the custom UI in the game, as in step 3 above.

### Updating

**With the manager:** start it. It tells you when a new version is out, and it keeps your fonts, maps and window versions.

**By hand:** close the game, back up your own changes and delete the old `custom` folder before you copy the new one. This way no old files are left behind.

---

## Usage

### Opening Windows

Press **Esc** to open the main menu and choose **Interface Elements**. If you have a target selected, the first press only clears the target.

The **Menu Bar** has icons for the warmap, map, realm status, bonuses, journal, crafting journal, social, commands and settings. The **T** at the top of the character window shows or hides it, the **G** does the same for the Mini Toolbar.

Windows without a title bar are moved with **Shift + left click**.

### Changing the Map Style

The [manager](#installation) does this for you on its **Maps** page. By hand it works like this:

The `maps` folder inside `custom` holds the active map style. Each release has three sizes as separate downloads:

- `TokaZerkMaps-small-….zip` for **small maps** (256 px)
- `TokaZerkMaps-large-….zip` for **large maps** (512 px, default)
- `TokaZerkMaps-xlarge-….zip` for **extra large maps** (1024 px)

Close the game, unzip the one you want into the `ui` folder and overwrite the existing files. The matching map window is included. Do this again after every update of the UI, which brings back the large maps. Do not use these downloads with the [4K package](#4k-monitors), it already has the 1024 px maps.

**Linux, when updating from an older version:** delete the old `Maps` folder first. It is now called `maps`, and with both folders the game shows the wrong maps.

The map window has a dark surface behind the map, which must have the size of the maps. If you copy maps with another size than 512 px yourself, also copy the matching `map_window.xml` into `custom`: `Options/MapWindow/small_maps` for 256 px or `Options/MapWindow/xlarge_maps` for 1024 px. The 4K package is made for 1024 px and needs no other file for them.

### Other Variants

The [manager](#installation) lets you choose most of these on its **Fonts & Windows** page and shows them right away. By hand it works like this:

The `Options` folder has other versions of some windows. To use one, close the game and copy its files into the `custom` folder, replacing the existing ones. Keep a copy of the originals if you want to switch back.

| Folder | Changes |
|---|---|
| `Options/HUD` | New Summary window |
| `Options/Summary/Compact` | Compact Summary window: target on top, health below it, endurance and power side by side. `square` has the same window with square ends, `purple` a purple target bar |
| `Options/Summary/purple` | The normal Summary window with a purple target bar |
| `Options/Summary/Wide` | Wide Summary window (522 px) without gaps: target on top, health below it, endurance and power side by side. Target bar in `blue` or `purple` |
| `Options/floatTargetWindow` | Floating target without buttons: `Compact` has the name above a narrow bar (120 px), `Wide` is one long bar (500 px). `square` has square ends. The normal window has the buttons Face, Follow, Stick, Invite, Assist and Attack |
| `Options/TargetWindow` | Target Window, in blue (default) or purple |
| `Options/FloatingBars/square` | Floating health, endurance, power, target and experience bars and both Summary windows with square ends instead of round ones |
| `Options/GroupWindow` | Floating group window as tiles or a short list: `Healer` is a 3 x 3 block with large health bars and yourself in the middle, `Columns` has two columns with the classes, `Rows` has two rows with health, power and endurance bars and a skull for the dead, `Slim` is the list without class and level. `Inverted` inside each folder (and in `List` for the normal list) shows only the missing health in red, at 100 % the bar is invisible. A symbol shows mez, stun, root, disease, poison and nearsight, also in the normal list. `square` has square ends |
| `Options/GroupBuffs/wide` | Group Buffs in landscape format: four members side by side in two rows, ten buffs per row, no title bar. Move it with Shift + left click, open and close it with **GROUP BUFFS** in Interface Elements |
| `Options/GroupHelper/Inverted` | Group Helper (`custom7`) that shows only the missing health in red, at 100 % the bar is invisible. `square` has square ends |
| `Options/GroupHelper/Status` | Group Helper (`custom7`) whose health bar and frame take the colour of the status: mez, stun, root, disease, poison or nearsight. Without a status the frame shows the health warning as usual. Its length still shows the health. With several effects the game reports only one. `square` has square ends |
| `Options/HealersHelper` | Healers Helper (`custom10`): `Wide` has flat tiles in two rows with symbols for mez, stun, root, disease, poison and nearsight (formerly Group Helper V2, `custom1`), `Buffs` has larger tiles that also show the buffs of each member, `Target` is a 3 x 3 block with your target in the middle (click it to face it), `Row` puts all eight members in one row, `Colorblind` shows the health levels in grey, yellow with diagonal stripes and blue with vertical stripes, dead members have a skull. The normal window and the other ones show the same symbols at the top of each tile |
| `Options/HealersHelper/Large` | Healers Helper with large tiles (510 x 218 px): name, class and health in percent, power and endurance as bars with numbers. The red field above the bars is as high as the health, at 100 % it disappears. The layout follows WarUI |
| `Options/HealersHelper/Small` | The same with small tiles (390 x 152 px) |
| `Options/HealersHelper/Large/Inverted`, `Small/Inverted` | The same tiles, but only the missing health is red. It grows from the top |
| `Options/HealersHelper/Large/Status`, `Small/Status` | The same tiles, but the health field and a frame take the colour of the status. The tiles are not see-through. `Inverted` inside them colours the missing health |
| `Options/HealersHelper/Status` | The normal Healers Helper with a frame in the colour of the status |
| `Options/GroupWindow/Healer/Status`, `Columns/Status`, `Rows/Status` | The same tiles, but health bar and frame take the colour of the status. In `Healer` your own tile in the middle stays red. `square` has square ends |
| `Options/MiniGroup` | Mini group with four members side by side in two rows (`Horizontal`) or all eight in one column (`Vertical`) |
| `Options/PetWindow` | Pet window in `Small` (health, Attack, Release and four effects) or `Wide` (everything in one flat block). `square` has square ends |
| `Options/MiniStats/SingleColumn` | Mini Stats and Mini Resists in one column each |
| `Options/GroupBuffs/horizontal`, `vertical` | Group Buffs with all members in one row or one column, no title bar |
| `Options/MiniGroup/Mirrored`, `VerticalMirrored` | Mini group for the right edge of the screen: bars on the right, missing health grows from the left. In two columns or one |
| `Options/FloatingBars/Medium`, `Small` | Smaller floating health, endurance and power bars. `square` has square ends |
| `Options/BarColors` | Other colours for your own bars and the target bar: `Health` in `green`, `blue` or `purple`, `Power` in `blue` or `purple`, `Endurance` in `yellow` or `orange`, `Target` in `purple`, `red`, `green` or `orange`. They change the floating bars, the Summary windows and the target windows in every size, the group windows keep their colours. Copy the `assets` folder inside the colour into `custom` |
| `Options/Colorblind` | Colour-blind mode, one set of pictures for every window: health blue, power yellow, endurance orange, target grey, health levels in the Healers Helper also as patterns, warning frames in the Group Helper also by thickness, a light field for the dead. It works with every variant except the purple targets and `BarColors`. Copy the `assets` folder inside it over the one of the UI, to undo it copy the original `assets` folder back |
| `Options/Experience` | Experience bars in one line (`Compact`, `square` has square ends) or only the ten segments (`Segments`) |
| `Options/Compass` | Four designs in three sizes. Round: the normal one has 64 px, `Small` 48 px, `Large` 96 px. `Bar` is a strip that moves with your view, `Ring` a flat 3D ring, `BarClear` and `RingClear` are the same without the dark area. Each of them has its own `Small` and `Large` folder |
| `Options/Concentration` | Concentration window: `Small` without title bar, `Long` for ten spells, `Transparent` without background, `Bar` only the bar. All of them show the value as a number |
| `Options/Merchant/Long` | Merchant window 216 px longer, so you scroll less |
| `Options/Commands` | Commands in two rows (`Horizontal`) or one column (`Vertical`), no title bar |
| `Options/Pulse/Small`, `Options/Status/Small` | Pulse icon with 16 px and the status window with symbols only |
| `Options/Clock` | `Small` or `Large` clock |
| `Options/Money` | `Large` is a larger money window, `Info` also shows ping and FPS as traffic light symbols. The normal one is `custom9_window.xml`, open it with **MONEY** in Interface Elements. A click on either opens the money selector |
| `Options/Performance` | Performance meter with signal bars |
| `Options/RealmWar` | Warmap for New Frontiers (`NF`, e.g. Eden, active by default) or Old Frontiers (`OF`, e.g. Blackthorn). On the New Frontiers maps, click the small round switch beside the realm symbol to show or hide the lines between the keeps |
| `Options/MapWindow` | Map window for maps with 256 px (`small_maps`), 512 px (`large_maps`, default) or 1024 px (`xlarge_maps`) |
| `Options/MapPointer` | Your own position on the map and the warmap: `pink` arrow (default), the same arrow in `red`, or `red_classic`, the old red drop. Copy the `assets` folder inside it into `custom` |
| `Options/RealmWarSymbols` | Symbols on the warmap. New Frontiers uses the 3D symbols by default, `NF_Classic` brings back the old ones. Old Frontiers uses the old ones by default, `OF_3D` has the 3D symbols. To go back, copy `realmwar_key.xml` from `Options/RealmWar/NF` or `OF` |

### 4K Monitors

On a 3840 x 2160 monitor the normal UI is very small. There are two ways to make it twice as large. Both have a drawback, and you can only use one of them:

- **4K package:** another version of this UI, drawn in double size. Everything it enlarges is sharp, but the game keeps some parts small.
- **`ui_scale`:** a setting of the game that enlarges the picture of the normal UI. Everything gets larger, also the quickbars and the inventory, but text looks pixelated.

**Which one?** Take the 4K package if you want sharp text and can live with small quickbars. Take `ui_scale` if you want large quickbars and a large inventory.

All pictures here were taken in the game at 3840 x 2160, with the same windows in the same places. Click a picture and open it in its full size to see the difference.

#### The normal UI on a 4K monitor

![Normal UI at 3840 x 2160, all windows are very small](docs/images/4k/normal.jpg)

#### With the 4K package

The marked parts stay as small as in the normal UI:

![4K package at 3840 x 2160, the parts that stay small are marked](docs/images/4k/package.jpg)

| Part | What happens | Why |
|---|---|---|
| Quickbars, buff icons | Stay small | The game draws them itself, always in the same size |
| Inventory | Stays small and slides under the tab icons of its window, which are large | Same reason. The icons cover part of its top row |
| Warmap, options window | Stay small as a whole | The game puts their content at fixed places. In a larger window it would be in the wrong spot |
| Chat tabs, channel and emote buttons | Stay small, or almost. The chat itself is large | The game sets their places |
| Lists, such as friends or skills | Larger, but the text less than elsewhere | The game sets the width of the columns. Merchant and vault have only one wide column, so their text has the full size |
| All other windows and the zone map | Twice as large and sharp | |

No file of the UI can change the small parts.

#### With `ui_scale`

The game draws the normal UI in its small size first and then makes every pixel twice as large. The world behind it stays in sharp 4K.

![ui_scale at 3840 x 2160, everything is twice as large](docs/images/4k/ui-scale.jpg)

- Everything has the same proportions as on a Full HD monitor, nothing stays small.
- Letters and icons have visible steps at the edges, and the zone map is softer. Another font or font size does not change that.
- There is as much room for windows as on a Full HD monitor (1920 x 1080).

#### The difference up close

Text and bars. Left the 4K package, right `ui_scale`:

![Text is smooth with the 4K package and has steps with ui_scale](docs/images/4k/sharpness.png)

Inventory. Left small and under the tab icons, right in double size:

![Inventory, small with the 4K package and large with ui_scale](docs/images/4k/inventory.png)

#### Installing the 4K package

**With the [manager](#installation)** (1.0.9 or newer): choose the 4K version above the install button.

**By hand:**

1. Close the game and delete the old `custom` folder.
2. Download `TokaZerkUI-4K-….zip` from the [latest release](https://github.com/tokajer/TokaZerkUI/releases/latest) and install it as in [Manual Installation](#manual-installation). The large zone maps are included.
3. Arrange your windows once again.

Leave `ui_scale` at `1000`. Manager versions up to 1.0.9-beta.1 do not know this package: updating with them brings back the normal version.

#### Turning on `ui_scale`

1. Keep the normal UI and close the game.
2. Open `%APPDATA%\Electronic Arts\Dark Age of Camelot\eden\user.dat` in a text editor.
3. Change `ui_scale=1000` to `ui_scale=2000`. `1000` is the normal size.
4. Start the game and arrange your windows once again.

Do not combine it with the 4K package, the pictures of the windows would be cut out wrongly.

### Free Window Slots

Three custom windows are empty and labelled **FREE** in Interface Elements. [CUSTOM_WINDOWS.md](docs/CUSTOM_WINDOWS.md) explains how to build your own window in them.

### Eden Launcher Overlays and Window Alpha

The Eden launcher draws its own overlays over the game (FCT, cast bar, compass, buffs, maps, shop and more). They can get the colours of this UI. The game windows are also made for the window alpha of Eden's `default.ini`. Characters that never got those values look darker. Both can be done by hand or with a script.

#### By hand

**Overlays**

1. In the launcher's overlay settings, set **Design** to **Eden - Dark** for every overlay that offers it. That is the default.
2. Open [share-codes.txt](assets/overlay/eden-share/share-codes.txt). It has one code per overlay. For each one: **Customize Overlays** → pick the overlay → **Tools** → **Import settings** → paste the code → **Save Changes**.
3. Compass: **Style** "Round dial", **Cardinal size** and **In-between size** 155 %. Group Pets: **Dense** on, **Tint** 100 %.

The codes only carry the colours of the customizer. The compass ring and logo, the font, the shop and item windows and the fixed colours inside some windows only come with the script.

**Window alpha**

Right-click a window in the game, choose **Window Alpha** and set the value:

| Window | Alpha |
|---|---|
| Most windows (group, pet, friends, character, map, menu bar …) | 68 |
| Target | 100 |
| Chat tab Main | 58 |
| Chat tab Combat and the clock | 38 |

The Summary window needs no change. Its bars are solid at 68 and at 100.

The other chat tabs (Group, Guild …) need no change. The chat looks the same in every tab of a window.

#### Automatic: the script

The script [build_overlay.py](assets/overlay/build_overlay.py) does all of the above. It needs Python 3 and nothing else, on Windows there is also an exe. **Close the game first**, then run in the `custom` folder:

```
python3 -B assets/overlay/build_overlay.py --dry-run   # show what it would do
python3 -B assets/overlay/build_overlay.py             # do it
```

**Windows without Python:** download `TokaZerkOverlay.exe` from the [latest release](https://github.com/tokajer/TokaZerkUI/releases/latest), close the game and double-click it. It is the same script and needs nothing else. Windows may warn about an unknown app: **More info** → **Run anyway**. To see first what it would do, run `TokaZerkOverlay.exe --dry-run` in a command prompt. The options in [OVERLAY.md](docs/OVERLAY.md) work the same way.

With Python from python.org, the command on Windows is `py` instead of `python3`: `py -B assets\overlay\build_overlay.py`.

Run it again after every launcher update. The overlays change at the next game start.

It finds the launcher, the overlay folder and the character files on its own: on Windows in `%LOCALAPPDATA%`, `%APPDATA%` and `Program Files`, on Linux the AppImage and the Wine or Proton prefix of the launcher. If it does not find them, give them with `--asar PATH`, `--overlay PATH` or `--characters DIR`.

It only changes the window alpha of characters whose windows are still at the game's built-in 100. Your own settings stay. If the game is running, it leaves the character files alone, because the game would write its own values back when you log out. Backups go next to the overlay folder and next to the character folder.

Details and all options are in [OVERLAY.md](docs/OVERLAY.md).

### TokaZerk Maps in the Eden Launcher (Linux)

[eden_launcher_tokazerk.appimage](assets/launcher-maps/eden_launcher_tokazerk.appimage) starts the Eden launcher with the [TokaZerk maps](https://github.com/ZZerker/daoc-ui-maps) in the launcher and its overlay. It contains only a start script. The Eden launcher itself is not included and not changed.

- It needs `python3` (3.11 or newer) and `bwrap` (bubblewrap), and the Eden launcher at `~/AppImages/eden_launcher.appimage`. If yours is somewhere else, set `EDEN_APPIMAGE` to its path.
- Download the file, make it executable and start it instead of the Eden launcher. The first start downloads about 135 MB of maps.
- The launcher replaces some in-game maps in `custom/maps` with its own at every start. The script puts the TokaZerk maps back, in the size you use. It downloads them from [daoc-ui-maps](https://github.com/ZZerker/daoc-ui-maps/releases) when they are needed (8 to 107 MB, depending on the size).
- **Gear Lever:** add the file from your download folder, not from `~/AppImages`, or you get a second copy.
- To see the original maps in the launcher, start the Eden launcher directly.

After a change to the script [eden-launcher-tokazerk](assets/launcher-maps/eden-launcher-tokazerk), build the AppImage again (needs `mksquashfs` and `desktop-file-validate`):

```
cd assets/launcher-maps
./build.sh icon.png ~/AppImages/eden_launcher.appimage eden_launcher_tokazerk.appimage
```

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

