# Test client

> Working notes, anonymised. Dates show when a note was written; older ones can be outdated. Current rules: [HANDOVER.md](../HANDOVER.md).

`ui/custom` of the real game install is the only working copy. Do all UI work there and never create a second copy.

The scripts named here are not in the repo; they only existed on the first PC and show how the setup worked.

Test setup `<test-dir>`, containers `<db-container>`, `<server-container>` (normally stopped). Since 2026-12-22 `run.sh` binds the repo read-only as the client's `ui/custom`; `sync.sh` is a no-op. `UI_DIR=<dir> bash start.sh` runs another state, e.g. a temporary `git archive` export for a "before" picture.

Start: db, 6 s, server, 9 s, `start.sh`, 23 s, then `ck.sh x 316 350 4`, `ck.sh x 1484 189 1`, `ck.sh x 1636 838 13`. `shots.sh prefix` takes the comparison pictures. Damage for partly filled bars: select a target, `/harm 100`. Stop: `/quit`, wineserver -k with that prefix, `podman stop`.

Bazaar window: `/jump <character> to 430059 559119 3632 2`, wait ~12 s, `bash npc.sh out 906 540` clicks the Market Explorer. `/mob create` writes to the database, so delete such NPCs afterwards. If the client starts on another realm's character list, click Realm (560 1024) first.

The client reacts to the mouse with a delay: move with `mousemove_relative` steps and wait 1.5 s before a screenshot, otherwise hover and clicks look broken.

`source act.sh` gives `m x y [button]` (move and click) and `h x y` (hover). Close menus before `/quit`, otherwise it is not sent and the account stays locked; wait for "just disconnected" in `podman logs <server-container>`.

