**Deutsch** · [English](methodik.en.md)

# Methodik und Kennzahlen

Ausführliche Fassung zum [README](../README.md) des Projekts *Bayer Leverkusen 2023/24 – Analyse
einer ungeschlagenen Meistersaison*: wie die Pipeline arbeitet, wie Spielminuten und
Datenqualität geprüft werden und wie jede Kennzahl definiert ist – mit Schwellenwerten,
Begründung, Grenzen und Quelle.

> **Datenquelle:** [StatsBomb Open Data](https://github.com/statsbomb/open-data) –
> Bundesliga 2023/24 (`competition_id = 9`, `season_id = 281`, 34 Spiele).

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
| Load | `analyse/load.py` | Export als CSV und SQLite (siehe [*Ergebnisdaten* im README](../README.md#ergebnisdaten-csv-und-sqlite)) |

Alle Annahmen und Schwellenwerte stehen zentral in [`analyse/config.py`](../analyse/config.py).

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
**Startpunkt** der Aktion gezählt. Links und rechts gelten aus Leverkusens Angriffsrichtung.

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
  verwischt Rotationen (siehe [Doppel-Sechs im README](../README.md#passnetzwerk)). Er zeigt die Struktur, nicht einzelne Spielzüge.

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
  sonst würden Spiele mit wenigen Aktionen überbewertet. Im einzelnen Spiel kann der Wert hochschießen,
  wenn ein Team kaum Defensivaktionen weit vorne hatte (kleiner Nenner).
- **Koordinaten:** StatsBomb speichert jedes Event aus Sicht des ausführenden Teams. Gegnerpässe
  bei x < 72 und eigene Aktionen bei x ≥ 48 beschreiben deshalb dieselbe Fläche.
- **Grenzen:** PPDA hängt vom Ballbesitz des Gegners und vom Spielstand ab; Pressures ohne
  Ballkontakt fließen nicht ein (dafür die eigene Kennzahl Pressures).

**Quellen:** Colin Trainor (2014), *Defensive Metrics: Measuring the Intensity of a High Press*,
StatsBomb-Blog (heute bei Hudl): <https://www.hudl.com/blog/defensive-metrics-measuring-the-intensity-of-a-high-press>;
Wyscout Glossary, *PPDA*: <https://dataglossary.wyscout.com/ppda/>.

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
- **Torwartaktionen:** Führt der Torwart die erste eigene Aktion aus (Parade, gefangene Flanke,
  Herauslaufen, aufgenommener Ball), ist das Torwartarbeit, kein Pressing. Diese Ballgewinne
  (187 von 1.332) zählen bei der Anzahl mit, aber nicht bei der Verteilung über das Feld –
  sonst würde das eigene Drittel aufgebläht. Klärungen erzeugen keinen eigenen Ballbesitz und
  sind deshalb nie ein Ballgewinn.
- **High Turnover:** Ballgewinn **höchstens 40 m vor dem gegnerischen Tor** (Distanz zur
  Tormitte). Zusätzlich: Anteil der High Turnovers, deren Ballbesitz mit einem Schuss endet.

**Quelle:** Opta / The Analyst, *Possessions and sequences in football* (High Turnovers =
Ballgewinne aus dem Spiel höchstens 40 m vor dem gegnerischen Tor):
<https://theanalyst.com/2021/03/possessions-and-sequences-in-football>. Die Ballbesitze selbst
stammen aus den StatsBomb-Daten (`possession`).

### xG und npxG

- **xG (Expected Goals):** Wahrscheinlichkeit, dass ein Schuss ein Tor wird, aus dem
  StatsBomb-Modell (`shot_statsbomb_xg`). Das Modell berücksichtigt u. a. Ort, Winkel,
  Körperteil, Art der Vorlage sowie die Positionen von Torwart und Verteidigern
  (StatsBomb-„Freeze Frame“). xG eines Spielers = Summe über seine Schüsse.
- **npxG:** xG ohne Elfmeter. Ein Elfmeter hat immer ein hohes, festes xG; wer schießt,
  entscheidet die Mannschaft – das sagt wenig darüber, wer Chancen herausspielt.
- **Lesart:** Tore − xG zeigt Abschlussstärke *oder* Glück; über eine Saison ist das schwer zu
  trennen. xG ist stabiler als Tore und deshalb der bessere Maßstab für Torgefahr.

**Quelle:** StatsBomb, *What are Expected Goals (xG)?* (heute bei Hudl):
<https://www.hudl.com/blog/expected-goals-xg-explained>; Event-Spezifikation der Open Data.

### xA (Expected Assists)

- **Definition:** Summe des xG der Schüsse, die **direkt** aus einem Pass des Spielers entstehen
  (StatsBomb `pass_assisted_shot_id` → xG dieses Schusses).
- **Warum?** Assists hängen davon ab, ob der Mitspieler trifft. xA bewertet die Qualität der
  vorbereiteten Chance – ein perfekter Pass, den der Stürmer vergibt, zählt trotzdem.
- **Abgrenzung:** Hier zählen auch Standards (Ecken, Freistöße), denn sie bereiten ebenfalls
  Chancen vor – anders als bei den progressiven Pässen, wo es um Raumgewinn im Spiel geht.
- **Schlüsselpass:** Pass, auf den direkt ein Schuss folgt.

### Teamvergleich

- **Gleiche Messung:** Für jedes Spiel werden alle Kennzahlen zweimal berechnet – für Leverkusen
  und für den Gegner, mit denselben Funktionen und Schwellen.
- **Saisonwert:** Zählwerte als Summe ÷ 34 Spiele; Quoten (Passanteil, Passquote, PPDA, Werte
  je 100 Gegnerpässe) als Summe ÷ Summe.
- **„Spiele besser“:** Anzahl der Spiele, in denen Leverkusen den besseren Wert hatte (bei PPDA
  den niedrigeren). Gleichstand zählt nicht. Das zeigt, ob ein Vorsprung konstant war oder nur
  aus wenigen Ausreißerspielen stammt.
- **Passanteil (Ballbesitz):** eigene Pässe aus dem Spiel ÷ Pässe beider Teams. So beschreibt es
  ein StatsBomb-Artikel; laut dem Autor berechnet Opta den Ballbesitz ebenso.
- **Je 100 Gegnerpässe:** Pressures und Ballgewinne geteilt durch die Pässe des Gegners aus dem
  Spiel × 100. Ein Team mit viel Ballbesitz hat weniger Gelegenheit zu pressen; absolute Zahlen
  würden es benachteiligen.
- **Grenze:** Der „Gegner“ ist der Durchschnitt aller Teams **in ihren Spielen gegen
  Leverkusen** – nicht der Ligadurchschnitt. Teams können gegen den Meister defensiver gespielt haben
  als sonst.

**Quelle (Ballbesitz über Passanteil):** StatsBomb, *Splitting Possession into Offense/Defense*:
<https://blogarchive.statsbomb.com/articles/soccer/splitting-possession-into-offensedefense/>

### Spielstand und Punktwert

- **Spielstand je Aktion:** Tore (eigene Schüsse mit Ergebnis „Goal“ plus Eigentore des Gegners)
  **vor** der Aktion, in der StatsBomb-Reihenfolge (`index`). Der Torschuss selbst gehört noch
  zum alten Spielstand.
- **Minuten je Spielstand:** Jede Halbzeit läuft vom Anpfiff bis zum letzten Event (inklusive
  Nachspielzeit) und wird an den Toren geteilt. Summe aller Spiele: 3.310 Minuten.
- **Kennzahlen je Spielstand:** dieselben Definitionen wie im Teamvergleich, berechnet nur auf
  den Aktionen im jeweiligen Spielstand. Pro 90 bezieht sich auf die Minuten in diesem
  Spielstand.
- **Spielphasen:** 15-Minuten-Abschnitte nach Spieluhr; „45.+“ und „90.+“ sind die
  Nachspielzeiten (StatsBomb zählt die Minuten dort weiter, z. B. 93).
- **Punktwert eines Tores:** Punkte nach dem Tor − Punkte davor, als wäre das Spiel in diesem
  Moment beendet (Sieg 3, Remis 1, Niederlage 0). Ausgleich +1, Führungstor aus einem Remis +2,
  Tor zum 3:0 ± 0, Gegentor zum Ausgleich −2. Anders als ein Vergleich „Stand in der 80. Minute
  gegen Endstand“ zeigt der Punktwert auch gerettete Punkte, wenn erst ein spätes Gegentor und
  dann ein spätes Tor fallen (z. B. in Dortmund: 0:1 in der 80., 1:1 in der 96.).
- **Kontrolle:** Die Summe aller Punktwerte ist 56 = 90 Punkte − 34 Startpunkte (jedes Spiel
  beginnt beim 0:0 mit einem Punkt).

### Einzelne Spiele

- **xG im Spiel inkl. Elfmeter:** Weil das Ergebnis auch Elfmetertore enthält, vergleicht die
  Spielübersicht Ergebnis und xG einschließlich Elfmeter. Für Saisonvergleiche gilt weiter npxG.
- **xG-Differenz:** xG Leverkusen − xG Gegner im selben Spiel.
- **xG-Verlauf:** kumuliertes xG beider Teams über die Spielzeit; Punkte = Tore (inkl. Eigentore,
  die kein xG haben). Die Spieluhr beginnt die 2. Halbzeit wieder bei 45:00. Damit Nachspielzeit
  und Wiederanpfiff nicht übereinanderliegen, wird die 2. Halbzeit um die Nachspielzeit der
  ersten verschoben; die Achse zeigt trotzdem die gewohnten Minuten.
- **Passnetzwerk im Spiel:** wie in der Saison, aber für die Startelf eines Spiels bis zum ersten
  Leverkusener Wechsel (die Minute steht im Titel) und mit Linien ab 4 Pässen. Bei frühen
  Wechseln (z. B. 31. Minute in Leipzig, 18. Spieltag) beruht es auf wenigen Pässen.
- **Spielertabelle:** alle eingesetzten Leverkusen-Spieler, sortiert nach xG + xA, bei Gleichstand
  nach progressiven Aktionen (progressive Pässe + progressive Ballführungen). Gezeigt werden die
  ersten acht.

### Pro-90-Profile

Alle Spielerwerte werden zusätzlich **pro 90 Minuten** angegeben (Saisonsumme ÷ Spielminuten
× 90), damit Stammspieler und Rotationsspieler vergleichbar sind – aber nur ab **900 Minuten**,
weil kleine Stichproben extreme Werte erzeugen. In der Profiltabelle zeigt die Farbe den
**Rang im Kader** je Kennzahl, damit Spalten mit unterschiedlichen Größenordnungen
(0,05 npxG vs. 20 Pressures) vergleichbar sind. Torhüter sind dort ausgenommen.
