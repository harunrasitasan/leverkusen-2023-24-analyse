# Bayer Leverkusen 2023/24 – Analyse einer ungeschlagenen Meistersaison

Datenanalyse der Bundesliga-Saison 2023/24 von Bayer 04 Leverkusen (28 Siege, 6 Unentschieden,
0 Niederlagen) mit den frei verfügbaren **StatsBomb Open Data**.

> **Datenquelle:** [StatsBomb Open Data](https://github.com/statsbomb/open-data) –
> Bundesliga 2023/24 (`competition_id = 9`, `season_id = 281`, 34 Spiele).
> Alle Grafiken tragen den Hinweis „Daten: StatsBomb Open Data“.

## Fragestellungen

1. **Spielaufbau:** Wie hat Leverkusen den Ball nach vorne gebracht?
2. **Pressing:** Wo und wie intensiv hat Leverkusen gepresst und Bälle zurückgewonnen?
3. **Schlüsselspieler:** Welche Spieler prägten Spielaufbau und Torgefahr?

## Erste Ergebnisse: Progressive Pässe

![Progressive Pässe der Top-6-Spieler](docs/progressive_paesse.png)

Leverkusen spielte in der Saison **1.606 progressive Pässe** (47,2 pro Spiel).
Die Top 6 pro 90 Minuten (mindestens 900 Minuten Einsatzzeit):

| Spieler | Position (meist) | Minuten | Progressive Pässe | pro 90 | Anteil an Spielpässen |
|---|---|---:|---:|---:|---:|
| Edmond Tapsoba | Innenverteidiger links | 2.262 | 160 | 6,36 | 9,3 % |
| Florian Wirtz | Offensives Mittelfeld links | 2.528 | 178 | 6,34 | 12,0 % |
| Granit Xhaka | Defensives Mittelfeld rechts | 3.033 | 212 | 6,29 | 7,1 % |
| Exequiel Palacios | Defensives Mittelfeld links | 1.950 | 124 | 5,72 | 6,8 % |
| Josip Stanišić | Innenverteidiger rechts | 1.377 | 75 | 4,90 | 8,2 % |
| Álex Grimaldo | Linker Schienenspieler | 2.994 | 156 | 4,69 | 10,3 % |

**Lesart:** Der Ball kommt bei Leverkusen über mehrere Stationen nach vorne – aus der
Innenverteidigung (Tapsoba), über die Sechser (Xhaka, Palacios) und aus den Halbräumen
(Wirtz) sowie über die linke Seite (Grimaldo). Xhaka spielt die meisten progressiven Pässe
insgesamt, Wirtz hat den höchsten Anteil progressiver Pässe an seinen Spielpässen.
Die Karten zeigen die Rollen: Tapsoba eröffnet aus der eigenen Hälfte, Wirtz spielt fast
nur im letzten Drittel, Grimaldo bedient den Strafraum von links.

*Weitere Kennzahlen (Passnetzwerk, Pressing, xG/xA) folgen.*

## Methodik

### Pipeline

```
Extract → Transform → Datenqualität → Kennzahlen → Grafiken → Load
```

| Schritt | Modul | Inhalt |
|---|---|---|
| Extract | `analyse/extract.py` | Spiele, Events, Aufstellungen laden; lokaler Cache in `data/cache/` |
| Transform | `analyse/transform.py` | Koordinaten auflösen, Spielminuten berechnen |
| Datenqualität | `analyse/dq.py` | 12 Prüfregeln, Abbruch bei schweren Fehlern |
| Kennzahlen | `analyse/kennzahlen.py` | fachlich definierte Messgrößen (siehe unten) |
| Grafiken | `analyse/grafiken.py` | Visualisierungen mit mplsoccer, Ausgabe nach `docs/` |
| Load | `analyse/load.py` | Export als CSV und SQLite *(folgt)* |

Alle Annahmen und Schwellenwerte stehen zentral in [`analyse/config.py`](analyse/config.py).

### Spielminuten

Grundlage aller Pro-90-Werte. Berechnet aus den Positionszeiträumen der StatsBomb-Aufstellungen,
**je Halbzeit getrennt**: Die Spieluhr läuft in der 1. Halbzeit ab 00:00 (inkl. Nachspielzeit,
z. B. bis 48:02) und beginnt in der 2. Halbzeit wieder bei 45:00. Einsatzzeit = Summe über die
Halbzeiten von (Ende − Beginn); das Halbzeitende ist das letzte Event der Halbzeit.

So sind Nachspielzeit, Wechsel, Platzverweise und Behandlungspausen korrekt erfasst.
Ein Spiel dauerte im Schnitt **97,4 Minuten** – „90 minus Wechselminute“ würde die Einsatzzeit
um rund 7 Minuten pro Spiel unterschätzen und alle Pro-90-Werte überhöhen.

**Pro-90-Werte** (Anzahl ÷ Minuten × 90) werden nur für Spieler mit **mindestens 900 Minuten**
(≈ 10 volle Spiele) ausgewiesen, weil Werte aus wenigen Einsätzen stark schwanken.

### Datenqualität

12 Regeln mit zwei Schweregraden: **FEHLER** stoppt die Pipeline (z. B. nicht genau 34 Spiele,
Koordinaten außerhalb des Feldes 120 × 80, nicht 11 Startspieler), **WARNUNG** wird dokumentiert.

**Befund:** Bei allen 5 Platzverweisen der Saison (alle bei Gegnern) enthalten die Rohdaten nach
dem Platzverweis einen weiteren Positionsabschnitt bis zum Abpfiff – der Spieler hätte sonst bis zu
81 Minuten zu viel. Korrektur nach Spielregel: Nach einem Platzverweis zählt kein weiterer Abschnitt.
Die DQ-Prüfung meldet die Rohdatenfehler weiterhin. Leverkusen ist nicht betroffen.

## Kennzahlen

### Progressiver Pass

**Definition (Wyscout):** Ein Pass ist progressiv, wenn er den Ball dem gegnerischen Tor um
mindestens folgende Distanz näher bringt:

| Start und Ende des Passes | nötiger Raumgewinn |
|---|---|
| beide in der eigenen Hälfte | ≥ 30 m |
| Start eigene, Ende gegnerische Hälfte | ≥ 15 m |
| beide in der gegnerischen Hälfte | ≥ 10 m |

- **Raumgewinn** = Distanz (Start → Tormitte) − Distanz (Ende → Tormitte), in Metern
  (StatsBomb-Koordinaten in Yards × 0,9144).
- **Warum sinkende Schwellen?** Raum nahe am gegnerischen Tor ist knapper und wertvoller;
  10 m im letzten Drittel sind schwerer zu gewinnen als 30 m in der eigenen Hälfte.
- **Auslegung „näher zum Tor“:** Wyscout nennt die Schwellen, aber keinen Bezugspunkt. Dieses
  Projekt misst die Distanz zur **Tormitte** – damit zählt auch ein Pass von der Seitenlinie in
  die Mitte vor dem Strafraum, der den Weg zum Tor stark verkürzt.
- **Abweichung von Wyscout:** Wyscout zählt auch *versuchte* Pässe. Dieses Projekt zählt nur
  **angekommene Pässe aus dem laufenden Spiel** –
  ohne Ecken, Freistöße, Einwürfe, Abstöße und Anstöße. Gemessen wird so, wer den Ball
  tatsächlich nach vorne bringt; Standards haben eigene Abläufe und würden z. B. Torhüter
  (Abstöße) künstlich nach oben ziehen.
- **Grenzen:** starre Schwellen (ein 9-m-Pass in den Strafraum zählt nicht); ein Pass zurück über
  die Mittellinie ist nie progressiv; die Anzahl hängt von der Ballbesitzquote – deshalb zusätzlich der
  Anteil an allen Spielpässen.

**Quelle:** Wyscout Glossary, *Progressive pass* –
<https://dataglossary.wyscout.com/progressive_pass/>

## Ausführen

```bash
/opt/homebrew/bin/python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python etl.py          # erster Lauf lädt die Daten (~30 s), danach aus dem Cache
.venv/bin/python -m pytest       # Unit-Tests, ohne Netzwerk
```

## Projektstruktur

```
etl.py            Einstieg der Pipeline
analyse/          Module (config, extract, transform, dq, kennzahlen, grafiken, load)
tests/            Unit-Tests für jede Kennzahl und jede DQ-Regel
docs/             erzeugte Grafiken für dieses README
output/           Ergebnisse als CSV/SQLite (nicht versioniert)
data/cache/       zwischengespeicherte StatsBomb-Daten (nicht versioniert)
```
