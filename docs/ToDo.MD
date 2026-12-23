# ToDo

Stand: 23.12.2026, Branch `Refactor`

## Entscheiden

- [ ] **Warmap-Symbole** (Keeps, Türme, Schwerter, Flammen in `assets/textures/map_icons.tga`): neu zeichnen oder so lassen?

## Im echten Spiel prüfen

Diese Fenster wurden nur mit Beispielwerten getestet, nicht mit einer echten Gruppe.

- [ ] **Healers Helper** (`custom10`), **Group Helper** (`custom7`), **Group Helper V2** (`custom1`): leere Plätze, tote Mitglieder, lange Namen
- [ ] **Status Window** (`custom4`): leuchtet die richtige Kachel bei Mez, Krankheit, Nearsight und Gift?
- [ ] **Statusfarben**: Passen Mez hellblau, Krankheit orange, Gift grün und Nearsight violett zu den Farben im Spiel? Sonst Screenshot machen und angleichen.
- [ ] **Karte**: Gruppennummern 1 bis 8
- [ ] **Blaue Target-Variante** (`Options/TargetWindow/blue(TokaZerk)`)
- [ ] **Vierte Quickbar**: Gibt es dafür auf Eden einen Schalter in den Optionen? Im Client und im Testclient waren nur drei zu finden.

## Danach

- [ ] `Refactor` nach `main` übernehmen
- [ ] Neue Version als Release veröffentlichen (Tag `vX.Y.Z`)

## Erledigt

- [x] Alle Fenster im neuen Stil, auch custom0 bis custom19 (0, 9, 11 und 19 sind freie Plätze)
- [x] Varianten in `Options`: HUD, Floating Target, Target, Performance, RealmWar
- [x] Interface Elements vollständig verlinkt, Warmap-Knopf in der Menüleiste repariert
- [x] Unbenutzte Bilder, XML-Einträge und `Maps/maps.7z` gelöscht
- [x] Karten-Anleitung in der README
