# How the UI is Assembled

How the XML files, templates, textures and fonts of this package turn into windows.
Engine event names are listed separately in [ENGINE_EVENTS.md](ENGINE_EVENTS.md).

The rules come from the parser and renderer in
[daoc-ui-forge-core](https://github.com/tokajer/daoc-ui-forge-core), a reimplementation of the
client's behaviour, not the client itself. Points where the two may differ are marked **Editor only**
or **Unverified**. The file lists reflect the package as of 2026-12-22.

---

## Overview

```
uimain.xml
 ├─ styles.xml              base templates
 ├─ <window>.xml ...        command, timer, clock, chat, minigroup, ...
 ├─ *_icons.xml             item, combat, skill, spell and weapon icons
 └─ assets.xml              textures and fonts (TTFFont)
     ├─ TokaZerkStyles.xml  g_* textures and templates
     └─ custom0_window.xml – custom19_window.xml
```

Everything is connected by **name**, not by file. A window can use any template from any loaded file:

```
WindowTemplate
 └─ *Def element ── TemplateName ──> *Template ── TextureName ──> Texture ── File ──> .tga / .dds
                 └─ AdapterName ──> live value supplied by the engine
Label / template ── font name ──> TTFFont ── File ──> .ttf
```

---

## Files

- The include chain starts at `uimain.xml` and follows every `<Include>`. It reaches 47 of the 105 root XML files.
- The other 58 (for example `map_window.xml`, `options_window.xml`, `stats_*_window.xml`, `realmwar_*.xml`)
  are in no include. **Do not treat them as dead files.** The game patch overwrites `uimain.xml`, so this copy
  is only a snapshot, and those windows are still maintained and shipped.
- **Editor only:** the parser ignores the include chain when loading. It reads every XML file in the root folder.
- `Options/` holds variants (warmaps in `Options/RealmWar/NF` and `/OF`). The parser does not load XML from subfolders; a variant only
  takes effect when its file replaces the one in the root.
- A file that is not well-formed XML is skipped completely by the parser, with all its windows and templates.
- 96 of the 105 root XML files contain UTF-8 text, usually under an `ISO-8859-1` declaration. The parser ignores the declaration: it tries
  UTF-8 first, then ISO-8859-1. Keep a file's existing encoding when editing it.

---

## Definitions

| Tag | Purpose | Identified by |
|---|---|---|
| `<WindowTemplate>` | A window | `<Name>`; `<WindowId>` is not unique |
| `<...Template>` | Reusable look (button, image, status bar, ...) | `<Name>` |
| `<Texture>` with `<File>` | Texture file | `<Name>`, case-insensitive |
| `<TTFFont>` | Font file and size | `<Name>`, case-insensitive |

- Template lookup tries the matching template type first, then any type by name, ignoring case.
  The name `none` means "no template".
- When a name is defined twice, the definition loaded last wins. **Unverified:** the parser's load order is
  its file order, which need not match the include order in the game. Avoid conflicting duplicates.
- `<Height>` of a `<TTFFont>` is the font size in pixels, not the line height.

### Asset paths

- `custom/...` refers to this package: `custom/assets/fonts/TokaFontRegular.ttf` is `assets/fonts/TokaFontRegular.ttf`.
- `atlantis/...` and `isles/...` refer to the game installation. These files are not part of this package.
- **Editor only:** if a path does not match, the parser falls back to the last two path segments and then to the
  bare file name. A wrong path can therefore look fine in the editor.

---

## Windows and Elements

Only direct children of a `<WindowTemplate>` whose tag ends in `Def` are elements. They are drawn in file order,
so later elements cover earlier ones. Backgrounds go first.

| Field | Effect |
|---|---|
| `<Position>` | Offset from the top left, unless `<Alignment>` says otherwise |
| `<Width>` / `<Height>` | Size; if missing, it usually comes from the template or content |
| `<TemplateName>` | The look |
| `<AdapterName>` | The live value to show, for example `group_health0` |
| `<ControlId>` | ID, also used to assign the element to tabs |
| `<Visible>` | `false` hides the element |

### Alignment

A flag is active only if its text is exactly `true`.

| Flag | Effect |
|---|---|
| `OffsetRight` | X is measured from the right edge, also together with `TopLeft` |
| `Right`, `EndAligned` | X is measured from the right edge, only without `TopLeft` |
| `Bottom`, `OffsetBottom` | Y is measured from the bottom edge, also together with `TopLeft` |
| `CenterHorizontally`, `CenterVertically` | Centred; `<Position>` is ignored on that axis |
| `GrowWidth`, `GrowHeight` | Grows by the amount the window grows |

### Tabs

- `<TabsDef>` lists the tabs. `<TabControl>` links a `<TabId>` to a `<ControlId>`.
- An element without a tab assignment is visible on every tab.
- A `<TabsDef>` is drawn at **twice** its `<Position>`.

### Special cases

- `HorizontalResize...`, `VerticalResize...` and `FullResize...` templates tile their middle parts; they do not stretch them.
- `<TitleWidth>` and `<TitleHeight>` define the drag area only. They draw nothing.
- In the window named `chat`, the client positions `ControlId` 1001–1004 itself. Their `<Position>` is not used.
- Leading spaces in label text are intentional alignment.

---

## Known Duplicates

Several template names are defined more than once, mostly as identical copies. These differ, so the
load order decides which one is used:

| Template | Type | Defined in |
|---|---|---|
| `realmwar_ruined_keep` | `StatusIconTemplate` | `realmwar_key.xml`, `styles.xml` |
| `selection_box` | `FullResizeImageTemplate` | `styles.xml` (twice) |
| `vscroll_no_gutter` | `VerticalScrollbarTemplate` | `styles.xml` (twice) |
| `dialog_inset` | `HorizontalResizeImageTemplate` | `styles.xml` (twice) |

Two texture names point to different files:

| Texture | Files | Used |
|---|---|---|
| `page2` | `ghost_page2.tga` (`TokaZerkStyles.xml`), `atlantis_02.tga` (`assets.xml`) | Yes, mostly in `styles.xml` |
| `page4b` | `_gh_o_atlantis_04b.tga`, `atlantis_04b.tga` (both `assets.xml`) | No `<TextureName>` reference found |
