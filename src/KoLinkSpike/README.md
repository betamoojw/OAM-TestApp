# Spike: interne KO-Verbindungen (OGM-Common)

Ziel: prüfen, was die ETS für das Konzept „Interne Verbindungen“ wirklich kann, bevor es in OGM-Common gebaut wird.
Design: Artboard https://claude.ai/artifact/6WsBj2rLbijcfn7PoTeqzV (Repo-Kopie `OGM-Common/doc/design/`).

## Was der Spike enthält

Modul `KLS` (nur in dieser Test-App, ModuleType 61), Seite „KO-Verbindungen (Spike)“:

| Teil | Umsetzung |
|---|---|
| 4 Slots Quelle/Ziel/Modus | im Gerät 5 Byte pro Slot (uint16 Quelle, uint16 Ziel, 1 Byte Modus) |
| Text zur KO-Nummer | ParameterCalculation `KLS_calcNumToRef` (LR) schreibt Text, symbolische Referenz (`LOG/5/1`) und Layout-Kennung in reine ETS-Parameter |
| Schutz nach Update | LR überschreibt eine Referenz nicht, wenn sie mit einem anderen Layout gespeichert wurde → Text „⚠ KO-Belegung geändert“ |
| Reparatur | Button „Verbindungen prüfen / reparieren“ rechnet die Referenz in die KO-Nummer des aktuellen Layouts um und ergänzt den Kanalnamen (LOG `f~Name`) |
| Diagnose | Seite „Diagnose (Spike)“: Referenz, Layout und je ein Trace für LR- und RL-Aufrufe (Uhrzeit + Layout) |

Die KO-Tabelle steht von Hand im Script (`KoLinkSpike.script.js`). Im fertigen Feature erzeugt sie der Producer.

Zwei Applikationen, die sich nur im KO-Layout unterscheiden:

| Datei | Version | Layout | LOG KoOffset |
|---|---|---|---|
| `src/TestApp.knxprod` | 1.0 (Runde 1: 0.12, Runde 2: 0.14) | A | 340 |
| `src/TestAppKlsB.knxprod` | 1.1 (Runde 1: 0.13, Runde 2: 0.15) | B | 350 (alle LOG-KOs +10) |
| `src/TestAppKlsC.knxprod` | 1.2 (nur Runde 3) | C | 360 (alle LOG-KOs +20) |

## Bauen

```bash
python3 src/KoLinkSpike/gen-share.py
OpenBUS-Producer create -d -h include/knxprod.h -p TestApp src/TestApp.xml
OpenBUS-Producer create -d -h /tmp/knxprodB.h -p TestApp src/TestAppKlsB.xml
uv run --project ../../../xknx-editor pytest test/kolink -p no:cacheprovider --rootdir test/kolink
```

## ETS-Test Runde 1 (0.12 → 0.13, erledigt 2026-12-09)

1. Beide `.knxprod` in den Katalog importieren.
2. Gerät „TestApp KO-Link Spike“ 0.12 einfügen. Logik: mindestens 5 Kanäle sichtbar, Kanal 5 Beschreibung „Licht Flur“.
3. Seite „KO-Verbindungen (Spike)“:
   - Nr 1: Quelle `100`, Ziel `352` → erwartet „Taster 1: Sperre · 1 Bit“ und „Logik 5: Eingang 1 · 1 Bit“
   - Nr 2: Quelle `5` (OpenBUS: Sommerzeit aktiv), Ziel `60` (nicht belegt)
   - Diagnose-Seite: Trace LR hat je einen Eintrag „@A“.
4. Gerät auf 0.13 aktualisieren (Applikation aktualisieren).
5. Direkt danach, **ohne etwas zu ändern**, die Diagnose-Seite ansehen und notieren:
   - **F1:** Neue Trace-Einträge mit „@B“? Wenn ja: LR, RL oder beide? → zeigt, ob die ETS beim Update Calculations ausführt.
   - **F2:** Sind Referenz, Layout und Trace noch da (reine ETS-Parameter überleben das Update)?
   - **F3:** Was zeigt der Text von Nr 1 Ziel (alter Text, „⚠ KO-Belegung geändert“ oder neu berechnet)?
6. „Nur prüfen“ → Ergebnis „1 geändert“ (Nr 1 Ziel 352 → 362).
7. „Verbindungen prüfen / reparieren“ → Ziel `362`, Text „Logik 5: Eingang 1 · 1 Bit „Licht Flur““.
   - **F4:** Hat das Setzen der Nummer durch den Button die LR-Calculation ausgelöst (neuer Trace-Eintrag)?
8. **F5:** Darstellung: Sind die schreibgeschützten Textfelder im Grid gut lesbar (Breite, Abschneiden)?

## ETS-Test Runde 2: automatische Reparatur in RL (0.14 → 0.15)

Änderungen: zusätzlicher ETS-Parameter „KO-Nr bei Referenz“ (`KoAt`). RL repariert beim Update die Nummer,
wenn das Layout anders ist und die Nummer noch `KoAt` entspricht (also nicht vom Benutzer geändert). LR
vergleicht über die Nummer, gleiche Nummer wird still übernommen. Modus als Dropdown, Zahlenfeld breiter.

1. Beide neuen `.knxprod` (0.14, 0.15) importieren.
2. Neues Gerät 0.14 einfügen, Logik ≥ 5 Kanäle, Kanal 5 „Licht Flur“, Nr 1: `100` / `352`, Nr 2: `5` / `60`.
3. Auf 0.15 aktualisieren, nichts anklicken, Hauptseite und Diagnose ansehen:
   - **R1:** Nr 1 Ziel steht ohne Zutun auf **362**, Text „Logik 5: Eingang 1 · 1 Bit“?
   - **R2:** Nr 1 Quelle und Nr 2 ohne „⚠“?
   - **R3:** Diagnose Nr 1 Ziel: Trace RL mit `-> 362`, Layout B, KO-Nr bei Referenz 362?
4. „Nur prüfen“ → erwartet „0 geändert“.
5. Nr 1 Ziel von Hand auf `351` ändern → Text „Logik 1: Eingang 2 · 1 Bit“ (Benutzereingabe gewinnt).
6. Darstellung: Modus-Dropdown und Zahlenfeld lesbar?

## Bisherige Befunde

- Der Producer ersetzt Config-Platzhalter (`%KLS_Layout%`) **nicht** in eingebundenen Scripts, aber in XML-Attributen.
  Darum kommt die Layout-Kennung über `LRTransformationParameters` / `EventHandlerParameters` in den `context`.
  Fürs echte Feature erzeugt der Producer Tabelle und Kennung direkt im Script.
- Headless (xknx-editor): Text, Referenz, Schutz nach Layoutwechsel und Reparatur funktionieren (3 Tests grün).
  Das Update ist dort nur nachgestellt (Werte per Name übernommen); das echte ETS-Verhalten klären F1–F4.
- ETS 0.12 (2026-12-09): Texte erscheinen sofort nach der Eingabe; Referenz, Layout und LR-Trace wie erwartet.
  Bei nicht belegter KO bleibt die Referenz leer.
- F5: Die Textfelder im Grid sind gut lesbar, längere Texte brechen um. Die Modus-Radiobuttons sind zu schmal
  („Intern…“ statt „Intern + senden“). Im Feature: Modus als Dropdown oder kürzere Bezeichnungen.
- F1 (Update 0.12 → 0.13): Die ETS führt beim Update für **jede** Calculation **RL** aus (gleiche Uhrzeit, mit
  dem Kontext der neuen Version, „@B“), **kein LR**. RL bekommt Referenz und Layout aus der alten Version.
  → Die automatische Reparatur gehört in RL: Referenz → KO-Nummer des neuen Layouts.
- F2: Die reinen ETS-Parameter (Referenz, Layout, Trace) überleben das Update.
- Auffällig: Nr 2 Ziel (KO 60, ohne Referenz) hat danach Layout „B“, obwohl kein neuer LR-Eintrag da ist.
  Das RL sah bereits „lay=B“. Ursache noch offen.
- F3: Nach dem Update zeigen alle Verbindungen mit Referenz „⚠ KO-Belegung geändert (A → B)“, auch BTN/BASE,
  deren Nummer gleich geblieben ist. LR ist also doch gelaufen (Text/Layout geändert), aber ohne neuen
  Trace-Eintrag. Lehre fürs Feature: nicht das Layout vergleichen, sondern die Nummer, die sich aus der
  Referenz im neuen Layout ergibt. Gleiche Nummer → still übernehmen.
- Auch beim erneuten Öffnen der Diagnose kein LR-Eintrag „@B“: Beim Update übernimmt die ETS von LR Text und
  Layout, die Änderung am Trace-Parameter aber nicht (Ursache unklar). Für Diagnose also nicht auf LR-Traces
  beim Update verlassen.
- Schritt 6/7: „Nur prüfen“ und „Reparieren“ funktionieren in der ETS wie headless. Der Button setzt Nummer,
  Text (mit Kanalname „Licht Flur“) und Layout. Mehrzeiliges Ergebnisfeld gut lesbar.
- F5 Nachtrag: Das Zahlenfeld ist für dreistellige KO-Nummern zu schmal („100“ wird angeschnitten). Im Feature
  sind bis zu vierstellige Nummern nötig → Feld breiter machen.
- F4: Ja. Setzt der Button die KO-Nummer, läuft LR sofort (`LR n=362 ref=LOG/5/1 lay=B @B`). Setzt er reine
  ETS-Parameter der R-Seite (Layout, Text), läuft jeweils RL (zwei RL-Einträge pro Seite mit gleicher Uhrzeit).
  Script-Schreibzugriffe lösen also Calculations aus wie Benutzereingaben.

## Folgerungen fürs Feature

1. **Automatische Reparatur in RL:** Beim Update ruft die ETS RL mit der alten Referenz und dem alten Layout auf,
   im Kontext der neuen Version. RL rechnet die Referenz in die neue Nummer um und setzt sie. Der Button bleibt
   für Prüfung/Fehlerfälle (Referenz nicht auflösbar).
2. **Vergleich über die Nummer, nicht das Layout:** Ergibt die Referenz im neuen Layout dieselbe Nummer, wird
   still übernommen. Gewarnt wird nur, wenn sie nicht auflösbar ist.
3. **Rekursion beachten:** RL setzt die Nummer → LR → Text/Ref/Layout → RL. Die Funktionen müssen idempotent
   sein (nichts ändern, wenn schon passend), sonst Schleife.
4. **Layout-Kennung** kommt über den Calculation-/Button-Kontext; der Producer muss sie (oder einen Hash des
   KO-Layouts) pro Version erzeugen.
5. **UI:** Modus als Dropdown, Zahlenfeld vierstellig breit.

## Ergebnis Runde 2 (0.14 → 0.15, 2026-12-09)

- **R1/R2 erfüllt:** Nach dem Update steht Nr 1 Ziel ohne Zutun auf 362 mit „Logik 5: Eingang 1 · 1 Bit“, keine
  Warnungen, Layout überall B. Die automatische Reparatur beim Update funktioniert.
- **R3 auffällig:** Der RL-Trace zeigt zwei Aufrufe mit gleicher Uhrzeit: `at=362 n=362` und `at=352 n=362`.
  Einen RL-Aufruf mit `-> 362` gibt es nicht, und „KO-Nr bei Referenz“ steht danach wieder auf **352**.
  Die Nummer war also schon 362, bevor ein sichtbarer RL-Eintrag entstand, und `KoAt` wurde auf den alten Wert
  zurückgesetzt. Wie in Runde 1 fehlen auch die LR-Einträge vom Update.
  Deutung: Die ETS führt beim Update Calculations aus und schreibt danach einen Teil der reinen ETS-Parameter
  (Trace LR, KoAt) mit den alten Werten zurück; Text, Layout und die Nummer bleiben neu.
- **Risiko:** `KoAt` bleibt veraltet (352 statt 362). Beim nächsten Update mit Layoutwechsel hält RL die Nummer
  dann für „vom Benutzer geändert“ und repariert nicht. → `KoAt` in den Layout-Parameter verlegen
  (z. B. `B@362`), der nachweislich neu bleibt, und mit einem dritten Layout C prüfen.
- Schritt 4: „Nur prüfen“ → 0 geändert. Schritt 5: Eingabe 351 → „Logik 1: Eingang 2 · 1 Bit“, Referenz LOG/1/2,
  KoAt 351, neuer LR-Trace. Bei normaler Eingabe übernimmt die ETS alle LR-Ausgaben; nur beim Update werden
  Teile zurückgesetzt. Der LR-Trace zeigt `at=352` → bestätigt den veralteten KoAt nach dem Update.
  LR-Ausgaben auf der R-Seite lösen kein RL aus (keine Rekursion), Button-Schreibzugriffe schon.

## ETS-Test Runde 3: gemerkte Nummer im Layout-Parameter, zwei Updates (1.0 → 1.1 → 1.2)

Änderungen: Parameter `KoAt` entfällt. Der Layout-Parameter enthält jetzt Layout und Nummer, z. B. `B@362`
(Diagnose: „Layout@KO“). Versionen 1.0/1.1/1.2, weil der Producer keine Nebenversion > 15 erlaubt.

1. Alle drei `.knxprod` (1.0, 1.1, 1.2) importieren.
2. Neues Gerät 1.0, Logik ≥ 5 Kanäle, Kanal 5 „Licht Flur“, Nr 1: `100` / `352`, Nr 2: `5` / `60`.
   Diagnose: Nr 1 Ziel Layout@KO = `A@352`.
3. Update auf 1.1, nichts anklicken. Erwartet: Nr 1 Ziel = 362, keine Warnungen.
   - **R4:** Diagnose Nr 1 Ziel Layout@KO = `B@362`? (in Runde 2 blieb `KoAt` auf dem alten Wert)
4. Update auf 1.2, nichts anklicken.
   - **R5:** Nr 1 Ziel = **372**, Text „Logik 5: Eingang 1 · 1 Bit“, Layout@KO = `C@372`?
5. Gegenprobe Benutzereingabe: in 1.2 Nr 1 Ziel auf `361` → „Logik 1: Eingang 2 · 1 Bit“, Layout@KO `C@361`.

## Ergebnis Runde 3 (2026-12-09)

- **R4 erfüllt:** Nach 1.0 → 1.1 steht Nr 1 Ziel auf 362, Layout@KO `B@362` (der Layout-Parameter wird beim
  Update nicht zurückgesetzt, anders als `KoAt` in Runde 2).
- **R5 erfüllt:** Nach 1.1 → 1.2 steht Nr 1 Ziel auf 372, Text richtig, `C@372`; alle anderen `C@<Nr>`.
  Zwei Updates hintereinander reparieren automatisch.
- Der RL-Aufruf, der die Nummer umstellt, ist im Trace nie zu sehen (die ETS setzt Trace-Parameter beim Update
  zurück); die sichtbaren RL-Einträge finden schon das neue Layout vor. Für das Ergebnis egal.
- Gegenprobe: Eingabe 361 in 1.2 → „Logik 1: Eingang 2 · 1 Bit“, Referenz LOG/1/2, `C@361`. Benutzereingaben
  werden normal übernommen.

## Fazit Spike (2026-12-09)

Das Konzept ist in der ETS umsetzbar:
- Gerät: nur absolute KO-Nummer (+ Modus). ETS: Referenz `PRÄFIX/Kanal/Index` und `Layout@KO` als reine
  ETS-Parameter, beide überstehen Updates.
- Reparatur automatisch beim Update in **RL** (ETS ruft RL mit alter Referenz und neuem Kontext auf), über
  beliebig viele Updates. Benutzereingaben gewinnen (Nummer ≠ gemerkte Nummer).
- Gemerkte Nummer **muss** im selben Parameter wie das Layout stehen; eigene ETS-only-Parameter werden beim
  Update teils auf den alten Wert zurückgesetzt.
- Button „Prüfen/Reparieren“ nur noch für nicht auflösbare Referenzen und Kanalnamen im Text.
- Offen fürs Feature: Producer erzeugt KO-Tabelle + Layout-Kennung (Hash) ins Script; Hinweis bei inaktiven
  Ziel-KOs; ConfigTransfer-Export/-Import; Kanalkopie/-tausch; Firmware-Hook in Common.
