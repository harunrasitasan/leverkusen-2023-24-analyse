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

## Ergebnisse I – Spielaufbau

### Progressive Pässe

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

### Passnetzwerk

![Passnetzwerk der Stammspieler](docs/passnetzwerk.png)

**Granit Xhaka ist die Schaltzentrale:** Er ist an den vier stärksten Verbindungen der Saison
beteiligt – mit Palacios (665 Pässe), Tah (524), Tapsoba (432) und Wirtz (420).
Leverkusen baut aus einer Dreierkette (Tapsoba, Tah, Kossonou) auf; die Schienenspieler
Grimaldo und Frimpong stehen hoch und breit, Wirtz und Hofmann besetzen die Halbräume
dahinter.

**Befund Doppel-Sechs:** Xhaka und Palacios haben über die Saison praktisch dieselbe
Durchschnittsposition (Mitte, knapp hinter der Mittellinie). Beide wechseln innerhalb der
Spiele die Seiten – ein Saisondurchschnitt kann diese Rotation nicht zeigen, sondern nur
ihren gemeinsamen Schwerpunkt.

### Progressive Ballführungen nach Zonen

![Progressive Ballführungen nach Startzone](docs/ballfuehrungen_zonen.png)

Leverkusen trägt den Ball in **940 progressiven Ballführungen** nach vorne. 61 % starten im
Mitteldrittel, nur 8,5 % im Aufbaudrittel – im Aufbau wird gepasst, ab der Mittellinie auch
gedribbelt. **Der rechte Flügel ist die Dribbel-Seite** (35 % aller progressiven
Ballführungen, links 23 %); im Angriffsdrittel geht über das Zentrum kaum etwas (1 %).

Zusammen mit den Passkarten ergibt sich ein **asymmetrisches Muster:** links bringt
Grimaldo den Ball per Pass nach vorne (156 progressive Pässe, 62 progressive Ballführungen),
rechts trägt Frimpong ihn selbst (66 progressive Pässe, 178 progressive Ballführungen).

| Spieler | Position (meist) | Minuten | Progressive Ballführungen | pro 90 |
|---|---|---:|---:|---:|
| Jeremie Frimpong | Rechter Schienenspieler | 2.372 | 178 | 6,75 |
| Florian Wirtz | Offensives Mittelfeld links | 2.528 | 153 | 5,45 |
| Nathan Tella | Rechter Schienenspieler | 921 | 36 | 3,52 |
| Josip Stanišić | Innenverteidiger rechts | 1.377 | 52 | 3,40 |
| Amine Adli | Offensives Mittelfeld links | 1.002 | 35 | 3,15 |

## Ergebnisse II – Pressing

### Pressing-Intensität (PPDA)

![PPDA je Spieltag](docs/ppda_verlauf.png)

Leverkusen ließ den Gegnern im Aufbau im Schnitt **13,8 Pässe pro eigener Defensivaktion**
(Saison-PPDA). Umgekehrt liefen die Gegner Leverkusen deutlich weniger an (**17,5**) – viele
Teams zogen sich gegen den Meister zurück, statt hoch zu pressen.

Die Intensität schwankt stark mit Gegner und Spielstand: am höchsten gegen Dortmund
(1:1, PPDA 6,7) und Gladbach (0:0, 7,1), am niedrigsten beim 5:1 in Frankfurt (56,3), als
Leverkusen früh führte und den Ball kommen ließ, und beim 2:2 in München (25,2).

### Wo gepresst und wo der Ball gewonnen wird

![Pressures nach Zonen](docs/pressures_zonen.png)

**4.786 Pressures** (140,8 pro Spiel), davon **34 % im Angriffsdrittel** und **23 % als
Gegenpressing** (innerhalb von 5 Sekunden nach Ballverlust). Schwerpunkte sind die Flügel im
Mitteldrittel und das Zentrum vor dem gegnerischen Strafraum.

![Ballgewinne nach Zonen](docs/ballgewinne_zonen.png)

**1.332 Ballgewinne aus dem Spiel** (39,2 pro Spiel) – aber nur **22 % in der gegnerischen
Hälfte**. Die meisten Bälle gewinnt Leverkusen im Mitteldrittel und im eigenen Zentrum
(inkl. gefangener Flanken des Torhüters). **High Turnovers** (Ballgewinn ≤ 40 m vor dem Tor)
gab es 59-mal (1,7 pro Spiel) – doch **41 % davon führten zu einem Schuss**.

**Lesart:** Leverkusen presst viel und früh an, gewinnt den Ball aber überwiegend im
Mittelfeld zurück. Wenn der Ballgewinn hoch gelingt, ist er sehr gefährlich.

*Schlüsselspieler (xG/xA) folgen.*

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

### Progressive Ballführung

**Definition (Wyscout, „Progressive run“):** Eine Ballführung (StatsBomb-Event `Carry`: der
Spieler bewegt sich mit dem Ball am Fuß) ist progressiv, wenn sie den Ball dem Tor um dieselben
Distanzen näher bringt wie ein progressiver Pass: ≥ 30 m / ≥ 15 m / ≥ 10 m je nach Hälfte.
Bezugspunkt ist wieder die Tormitte.

- **Warum zusätzlich zu Pässen?** Ein Team kann den Ball auch durch Dribblings vorwärts bringen;
  nur Pässe zu zählen, würde Spieler wie Frimpong unterschätzen.
- **Grenzen:** StatsBomb erfasst sehr viele kurze Ballführungen (Median 3 Yards); nur die
  langen, raumgreifenden überschreiten die Schwellen. Ob ein Gegenspieler überlaufen wurde,
  misst die Kennzahl nicht.

**Quelle:** Wyscout Glossary, *Progressive run* – <https://dataglossary.wyscout.com/progressive_run/>

### Spielfeldzonen

15 Zonen = **3 Drittel × 5 Kanäle**. Drittel: Aufbau- (x < 40 Yards), Mittel- (40–80),
Angriffsdrittel (≥ 80). Kanäle an den Strafraum- und Torraumlinien: Flügel (außerhalb des
Strafraums), **Halbräume** (zwischen Strafraum- und Torraumlinie) und Zentrum (Breite des
Torraums). Die Halbräume stammen aus der Positionsspiel-Lehre: Ein Spieler dort hat zugleich
Pass- und Schusswinkel und ist schwerer zu verteidigen als am Flügel. Zonen werden nach dem
**Startpunkt** der Aktion gezählt.

### Passnetzwerk

- **Knoten:** Stammspieler mit mindestens 17 Startelf-Einsätzen (Hälfte der Saison). Eine feste
  Elf wäre irreführend: Teilen sich zwei Spieler eine Rolle (z. B. Boniface/Schick im Sturm),
  fiele sonst eine Position weg.
- **Zeitraum:** jeweils von Anpfiff bis zum ersten Leverkusener Wechsel, damit nur Phasen einer
  festen Elf eingehen (≈ 68 % aller Events).
- **Position:** Durchschnitt aller Orte, an denen der Spieler einen Pass aus dem Spiel gespielt
  oder angenommen hat.
- **Verbindungen:** angekommene Pässe aus dem Spiel zwischen zwei Stammspielern, beide Richtungen
  zusammen; gezeichnet ab 100 Pässen in der Saison.
- **Grenzen:** Der Saisondurchschnitt mischt Spiele mit unterschiedlicher Besetzung und
  verwischt Rotationen (siehe Doppel-Sechs). Er zeigt die Struktur, nicht einzelne Spielzüge.

### PPDA (Passes per Defensive Action)

**Definition:** PPDA = gegnerische Pässe ÷ eigene Defensivaktionen – **beide gezählt in
derselben Zone**, den vorderen 60 % des Feldes aus Sicht des pressenden Teams.

- **Gegnerische Pässe:** alle Pässe aus dem laufenden Spiel (angekommen oder nicht, ohne
  Standards), die in den hinteren 60 % des Gegners beginnen.
- **Defensivaktionen:** Tacklings (`Duel`/`Tackle`), Interceptions, verlorene Bodenzweikämpfe
  (`Dribbled Past`, entspricht Opta „Challenge“) und Fouls (`Foul Committed`). Kopfballduelle
  zählen nicht – PPDA misst das Anlaufen am Boden.
- **Lesart:** Wie viele Pässe lässt ein Team den Gegner spielen, bevor es eingreift?
  **Niedriger = intensiveres Pressing.**
- **Saisonwert = Summe der Pässe ÷ Summe der Aktionen**, nicht Mittelwert der Spielwerte –
  sonst würden Spiele mit wenigen Aktionen überbewertet.
- **Koordinaten:** StatsBomb speichert jedes Event aus Sicht des ausführenden Teams. Gegnerpässe
  bei x < 72 und eigene Aktionen bei x ≥ 48 beschreiben deshalb dieselbe Fläche.
- **Grenzen:** PPDA hängt vom Ballbesitz des Gegners und vom Spielstand ab; Pressures ohne
  Ballkontakt fließen nicht ein (dafür die eigene Kennzahl Pressures).

**Quellen:** Colin Trainor (2014), *Defensive Metrics: Measuring the Intensity of a High Press*;
StatsBomb-Glossar „PPDA“.

### Pressures und Gegenpressing

- **Pressure** (StatsBomb-Event): Ein Spieler läuft den ballführenden Gegner an und setzt ihn
  unter Druck – unabhängig davon, ob der Ball gewonnen wird.
- **Gegenpressing** (StatsBomb-Merkmal `counterpress`): Pressure innerhalb von **5 Sekunden
  nach einem eigenen Ballverlust** aus dem Spiel.

**Quelle:** StatsBomb Open Data, Event-Spezifikation (Pressure, counterpress).

### Ballgewinn und High Turnover

- **Ballgewinn:** Beginn eines eigenen Ballbesitzes (StatsBomb `possession`), wenn der Ball
  vorher beim Gegner war und der Besitz **aus dem Spiel** entsteht (`play_pattern` Regular Play,
  From Counter, From Keeper – nicht nach Einwurf, Freistoß, Ecke, Abstoß, Anstoß). Ort = erste
  eigene Aktion. Über Ballbesitze statt einzelner Events wird jeder Ballgewinn genau einmal
  gezählt, egal ob er durch Tackling, Interception oder einen aufgesammelten Ball entstand.
- **High Turnover:** Ballgewinn **höchstens 40 m vor dem gegnerischen Tor** (Distanz zur
  Tormitte). Zusätzlich: Anteil der High Turnovers, deren Ballbesitz mit einem Schuss endet.

**Quelle:** StatsBomb, Definition „High Turnovers“ (Ballbesitze, die innerhalb von 40 m vor
dem gegnerischen Tor beginnen).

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
