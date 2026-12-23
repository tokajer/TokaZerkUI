# Weiterarbeiten auf einem anderen PC

Diese Datei fasst zusammen, was man wissen muss, um am TokaZerk-UI weiterzuarbeiten. Sie ist für Claude und für Menschen gedacht. Was noch offen ist, steht in [ToDo.MD](ToDo.MD).

## Einrichten

1. Im Ordner `ui` der Spielinstallation das Repo als `custom` holen. Einen vorhandenen Ordner `custom` vorher umbenennen.
   ```
   git clone -b Refactor https://github.com/tokajer/TokaZerkUI.git custom
   ```
2. Python 3 mit Pillow installieren (`pip install Pillow`), dazu `xmllint` (Paket `libxml2`).
3. Prüfen, ob alles läuft:
   ```
   xmllint --noout *.xml Options/*/*.xml Options/*/*/*.xml
   python3 -B assets/psd-files/tokazerk/check_ui.py
   ```
   Einzige erwartete Meldung: `no_map` in `map_window.xml`.
4. Claude in diesem Ordner starten und schreiben: **„Lies docs/Weiterarbeiten.md und docs/ToDo.MD und mach dort weiter.“**

## Regeln für die Zusammenarbeit

- **Claude committet nie** und legt nichts in den Index. Claude liefert nur den Commit-Text.
- Gearbeitet wird direkt in `ui/custom`. Keine zweite Kopie anlegen.
- Antworten auf Deutsch, kurz und einfach.
- Vor dem Löschen fragen. Vorher alle XML-Dateien (auch `Options/`) **und** `strings game.dll` durchsuchen, denn manche Namen kennt nur das Spiel.
- DAoCED speichert beim Schließen oder Sichern alte Stände zurück. Ist es offen, nach Änderungen die Dateien dort neu laden und prüfen, ob frühere Änderungen noch da sind.
- Abstände pixelgenau setzen und am Bild im Spiel nachmessen, nicht nur an den Zahlen im XML.

## Stil

Flach, dunkel, runde Ecken. Farben bleiben, wie sie in Git sind, außer es wird anders gewünscht.

| Zweck | Farbe |
|---|---|
| Gold (der einzige Goldton) | `#E2B862` |
| Silber: Symbole, Haken, Hover-Rahmen | `#CCCDD2` |
| Überschriften, aktive Reiter | `#38A59D` |
| Leben | `#721010` |
| Ausdauer | `#1C7507` |
| Mana | `#F1D032` |
| Ziel | `#0B6132` |
| Fensterfläche | `#151515`, Deckkraft 212 |
| Mez / Krankheit / Gift / Nearsight | `#00FFFF` / `#FD8F4D` / `#9BFF85` / `#D19DFB` |

Feste Wünsche:

- **Durchsichtig bleiben:** Karte, Mini Group, Pulse (`custom18`), Performance.
- **Unverändert bleiben:** die Warmap-Karten und die violette Target-Variante.
- **Gruppenkacheln:** eine einzige Farbe je Füllung, Schrift mit schwarzer Kontur, jede Zahl auf einem eigenen dunklen Feld.
- **Statussymbole:** die Zauberbilder aus `SPL_0.bmp` und `SPL_400.bmp`, keine selbst gezeichneten. Nummer = Zeile × 10 + Spalte: Mez 49, Krankheit 94, Gift 86, Nearsight 20 in `SPL_400`.
- **Freie Plätze** (custom0, 9, 11, 19) nur in Interface Elements verlinken.
- **Scrollbalken** 4 px Abstand zum Rahmen.
- **Tabellen** (Crafting): eine je Beruf, nicht je Reich. Namen mit Leerzeichen um den Schrägstrich: `A / B`.

## Aufbau

- [UI_ASSEMBLY.md](../UI_ASSEMBLY.md): wie der Client das UI zusammensetzt. [ENGINE_EVENTS.md](../ENGINE_EVENTS.md): Befehle für Knöpfe.
- `TokaZerkStyles.xml`: unsere gemeinsamen Vorlagen. Neue kommen ans Ende. `styles.xml` und `assets.xml`: ältere Vorlagen und Texturen.
- `Options/`: austauschbare Varianten. Wird ein Fenster geändert, die Variante mitprüfen.
- `assets/psd-files/tokazerk/`:
  - `build_textures.py` zeichnet alle `tokazerk_*`-Texturen als TGA und PSD neu und schreibt die Koordinaten nach `cells.json`. Von Hand geänderte Dateien gleichen Namens werden überschrieben.
  - `build_oldstyle.py` zeichnet die Bilder in `oldstyle/`.
  - `check_ui.py` findet fehlende Dateien, Texturen, Vorlagen und doppelte Namen.

Häufig gebraucht: `tokazerk_window`, `tokazerk_titlebar` (26 px hoch, Titel auf y 5), `tokazerk_field`, `tokazerk_editbox`, `tokazerk_combobox`, `tokazerk_menu_button`, `tokazerk_tabs`, `tokazerk_tabs_82`, `tokazerk_check_silver`.

## Eigenheiten des Clients

**Dateien**

- XML ist ISO-8859-1. Zeilenenden so lassen, wie sie sind. In `<Data>` muss `<` als `&lt;` stehen.
- Seitenlängen von Texturen müssen Zweierpotenzen sein, sonst wird das Bild türkis.
- TGA-Dateien brauchen die TGA-2.0-Kennung am Ende, sonst meldet DAoCED „Invalid file format“.
- Groß- und Kleinschreibung zählt bei Dateinamen. Befehle so schreiben, wie sie in `game.dll` stehen, zum Beispiel `ShowWarmap`.
- Bilder in `oldstyle/` lädt das Spiel direkt, auch wenn keine XML-Datei sie nennt. Nicht löschen.

**Darstellung**

- Die Reihenfolge im XML ist die Zeichenreihenfolge, Späteres liegt oben.
- Bis zum ersten Klick zeichnet der Client alle Reiterseiten übereinander. Die Startseite muss deshalb als letzte kommen und einen deckenden Hintergrund haben.
- Die Position einer `TabsDef` wird doppelt angewendet: 7,17 erscheint bei 14,34.
- Schrift sitzt mittig etwa 7 px unter dem Y-Wert des Labels.
- Bei Eingabefeldern mit 26 px Höhe darf der Textversatz Y höchstens 6 sein, sonst sieht man keinen Text.
- Bei `StatusIconDef` ist die Spalte im Bild die gemeldete Stufe. Gruppenstatus: 1 Mez, 2 Krankheit (`diz`), 3 Gift, 4 Nearsight.
- Rahmen und Bilder können keine Farbe vom Server übernehmen, nur Schrift über `ColorAdapter`.
- Fenster ohne Titelzeile verschiebt man mit Shift und Linksklick.
- Manche Knöpfe steuert die `ControlId` und nicht `OnClickEvent`. Im Zweifel mit `ui/atlantis` vergleichen.

## Testen

Der Testclient ist nicht im Repo und muss auf einem neuen PC neu aufgebaut werden. Zum Weiterarbeiten reicht auch das echte Spiel: Änderung machen, Prüfungen laufen lassen, Spiel neu starten, Screenshot schicken.

So war der Testclient unter Linux aufgebaut:

- eigener Spielserver in zwei Podman-Containern: `docker.io/library/mariadb:10.6` und `ghcr.io/opendaoc/opendaoc-core:latest`
- Kopie der Spieldateien mit eigenem Wine-Prefix, gestartet in `gamescope --backend headless`
- `ui/custom` nur lesend eingebunden, Bedienung mit `xdotool`, Bilder mit ImageMagick

Tipps dafür:

- Gruppenwerte gibt es ohne Gruppe nicht. Für eine Vorschau das UI in einen temporären Ordner kopieren und dort Beispielwerte eintragen, nie im Repo.
- Vor jedem Bild einmal zusätzlich auslösen, das erste kann veraltet sein. Der erste Klick nach dem Einloggen geht oft verloren.
- Den Client immer mit `/quit` beenden, sonst bleibt der Charakter etwa eine Minute gesperrt.
