# DAoCED editor requirements

> Working notes, anonymised. Dates show when a note was written; older ones can be outdated. Current rules: [HANDOVER.md](../HANDOVER.md).

The maintainer checks this UI in DAoCED (Java).

- New TGA files need the 26-byte TGA 2.0 footer (8 zero bytes + `TRUEVISION-XFILE.` + NUL). Without it DAoCED reports "Invalid file format". Pillow-style or hand-written TGAs may lack it.
- File names must match `<Include>` and `<File>` exactly in case. The include list comes from `ui/uimain.xml` in GameDir, not from `custom/uimain.xml`.
- Textures resolve through `GameDir`, not `CustomDir`. DAoCED rewrites settings.ini while running, so edit it only when it is closed.

**Why:** Each of these caused an editor warning on 2026-12-22.
**How to apply:** Check footer and case before handing over new or renamed assets.
