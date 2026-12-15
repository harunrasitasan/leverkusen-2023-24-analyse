# Bayer Leverkusen 2023/24 – Analyse einer ungeschlagenen Meistersaison

Datenanalyse der Bundesliga-Saison 2023/24 von Bayer 04 Leverkusen (28 Siege, 6 Unentschieden,
0 Niederlagen) mit den frei verfügbaren **StatsBomb Open Data**.

> **Datenquelle:** [StatsBomb Open Data](https://github.com/statsbomb/open-data) –
> Bundesliga 2023/24 (`competition_id = 9`, `season_id = 281`, 34 Spiele).
> Alle Grafiken tragen den Hinweis „Daten: StatsBomb Open Data“.

## Kernaussagen

1. **Aufbau über viele Stationen, asymmetrisch:** Progressive Pässe kommen aus der Innenverteidigung
   (Tapsoba), von den Sechsern (Xhaka) und aus dem Halbraum (Wirtz). Links spielt Grimaldo den Ball
   nach vorne, rechts trägt Frimpong ihn – 35 % aller progressiven Ballführungen laufen über rechts.
2. **Xhaka ist die Schaltzentrale:** Er ist an den vier stärksten Passverbindungen der Saison beteiligt.
3. **Viel Pressing, Ballgewinn meist tief:** PPDA 13,8 und 23 % der Pressures als Gegenpressing –
   aber nur 22 % der Ballgewinne in der gegnerischen Hälfte. Gelingt der Ballgewinn hoch, endet
   er in 41 % der Fälle mit einem Schuss.
4. **Mehr Tore als erwartet:** 78 Tore ohne Elfmeter aus 66,4 npxG. Boniface schafft die meiste
   eigene Torgefahr, Wirtz, Hofmann und Grimaldo die meisten Chancen für andere.
5. **Überlegen in jedem Bereich:** Gegen die eigenen Gegner liegt Leverkusen bei allen elf
   Vergleichskennzahlen vorn – bei npxG in 27 von 34 Spielen. Absolut pressten die Gegner mehr;
   bereinigt um den Ballbesitz presst Leverkusen intensiver und gewinnt pro 100 Gegnerpässe
   doppelt so viele Bälle.
6. **Spät entschieden:** 18 Tore ab der 80. Minute, davon 8 in der Nachspielzeit – ohne ein
   einziges Gegentor dort. Späte Tore brachten 10 Punkte in 6 Spielen. Lag Leverkusen zurück
   (nur 9 % der Spielzeit), presste und schoss das Team mehr und drehte 10:1 Tore.
7. **Nicht jedes Spiel dominiert:** In 5 von 34 Spielen hatte der Gegner mehr xG – drei davon
   gewann Leverkusen trotzdem. Umgekehrt blieben klare xG-Vorsprünge ohne Sieg, am deutlichsten
   beim 0:0 gegen Gladbach (2,56 zu 0,18 xG).

## Interaktive Dashboards

**[Spielerprofile auf Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/Leverkusen2023-24Spielerprofile/Spielerprofile)**

Links die Torgefahr jedes Spielers (npxG gegen xA pro 90 Minuten), rechts eine Rangliste für
sieben Kennzahlen zu Torgefahr, Aufbau und Pressing. Darunter eine Profil-Matrix mit denselben
sieben Kennzahlen pro 90, jede Spalte mit eigener Farbskala. Ein Klick auf einen Spieler hebt
ihn in allen Ansichten hervor. Grundlage ist die Tabelle `spielerprofile` (Feldspieler ab
900 Minuten).

**[Spielübersicht auf Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/BayerLeverkusen202324Spielbersicht/Spielbersicht)**

Oben die xG-Differenz aller 34 Spiele mit Ergebnis, unten Leverkusens Ballgewinne auf dem
Spielfeld; High Turnovers (≤ 40 m vor dem gegnerischen Tor) sind rot markiert. Ein Klick auf ein
Spiel filtert das Spielfeld auf dieses Spiel. Grundlage sind die Tabellen `spieluebersicht` und
`ballgewinne`, verknüpft über `match_id`.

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
(1:1, PPDA 6,7) und Gladbach (0:0, 7,1), am niedrigsten beim 5:1 in Frankfurt (56,3), wo Leverkusen ab
der 43. Minute führte und kaum noch anlief, und beim 2:2 in München (25,2).

### Wo gepresst und wo der Ball gewonnen wird

![Pressures nach Zonen](docs/pressures_zonen.png)

**4.786 Pressures** (140,8 pro Spiel), davon **34 % im Angriffsdrittel** und **23 % als
Gegenpressing** (innerhalb von 5 Sekunden nach Ballverlust). Schwerpunkte sind die Flügel im
Mitteldrittel und das Zentrum vor dem gegnerischen Strafraum.

![Ballgewinne nach Zonen](docs/ballgewinne_zonen.png)

**1.332 Ballgewinne aus dem Spiel** (39,2 pro Spiel) – aber nur **22 % in der gegnerischen
Hälfte**. Nach Dritteln: **52 % im eigenen Drittel**, 42 % im Mitteldrittel, 6 % im
Angriffsdrittel. Die häufigste Zone ist das eigene Zentrum (258, inkl. gefangener Flanken des
Torhüters). **High Turnovers** (Ballgewinn ≤ 40 m vor dem Tor)
gab es 59-mal (1,7 pro Spiel) – doch **41 % davon führten zu einem Schuss**.

**Lesart:** Leverkusen presst viel und früh an, gewinnt den Ball aber überwiegend in der
eigenen Hälfte zurück – das Pressing lenkt und stört den Gegner eher, als dass es den Ball
direkt vorne erobert. Wenn der Ballgewinn hoch gelingt, ist er sehr gefährlich.

## Ergebnisse III – Schlüsselspieler

### Torgefahr: npxG und xA

![npxG gegen xA pro 90](docs/xg_xa.png)

Leverkusen erzielte **86 Tore** (plus 3 Eigentore der Gegner) aus **72,7 xG**. Ohne Elfmeter:
**78 Tore aus 66,4 npxG** – rund 12 Tore mehr, als die Chancenqualität erwarten ließ.

- **Boniface** ist der klare Abschluss-Spieler: **0,70 npxG pro 90**, mehr als jeder andere.
- **Wirtz, Hofmann und Grimaldo** sind die Vorbereiter: je rund **0,28–0,30 xA pro 90** und die
  meisten Schlüsselpässe (Grimaldo und Hofmann je 76, Wirtz 71). Wirtz, Tella und Adli liegen
  bei beidem über 0,2 pro 90 – Wirtz aber mit mehr als doppelt so vielen Minuten.
- **Grimaldo übertrifft sein npxG am deutlichsten:** 10 Tore ohne Elfmeter aus 5,2 npxG
  (8 aus dem Spiel aus 4,3 xG, 2 per direktem Freistoß aus 0,9 xG) – dazu 13 Assists aus 9,2 xA.

### Spielerprofile

![Spielerprofile pro 90](docs/spielerprofile.png)

Die Profile zeigen die Arbeitsteilung: **Wirtz** ist in fast allen Offensivspalten unter den
Besten – Torgefahr, Vorlagen, progressive Pässe und Ballführungen *und* viele Pressures.
**Frimpong** trägt den Ball (6,8 progressive Ballführungen pro 90), **Tapsoba, Xhaka und
Palacios** eröffnen mit progressiven Pässen, die **Innenverteidiger und Sechser** gewinnen die
meisten Bälle zurück. Die Offensivspieler (Adli, Wirtz, Hofmann) pressen am häufigsten.

## Ergebnisse IV – Leverkusen gegen die Gegner

![Leverkusen gegen die Gegner](docs/vergleich_gegner.png)

Wie stark sind die Werte aus den Abschnitten I–III? Als Maßstab dienen die **Gegner in
denselben 34 Spielen** – gemessen mit exakt denselben Definitionen.

- **Ballbesitz und Aufbau:** Leverkusen spielt 63 % der Pässe (in 28 Spielen mehr als der
  Gegner), mit 88 % statt 80 % Passquote. Progressive Pässe (47,2 zu 29,2) und progressive
  Ballführungen (27,6 zu 15,0) liegen deutlich höher.
- **Torgefahr:** 18,3 zu 8,6 Schüsse und 1,95 zu 0,82 npxG pro Spiel. Mehr npxG als der
  Gegner hatte Leverkusen in 27 von 34 Spielen – weniger gegen Leipzig, Bayern, Hoffenheim,
  Mainz, Frankfurt und zweimal gegen Stuttgart. Tore: 89 zu 24.
- **Pressing – der Ballbesitz-Effekt:** Absolut pressten die Gegner mehr (195 zu 141 Pressures
  pro Spiel), weil sie viel häufiger ohne Ball waren. **Bezogen auf 100 Pässe des Gegners**
  presst Leverkusen intensiver (35,3 zu 29,1) und gewinnt doppelt so oft den Ball (9,8 zu 4,9).
  Auch die PPDA (13,8 zu 17,5) und die High Turnovers (1,7 zu 1,0) sprechen für Leverkusen.

**Lesart:** Leverkusen war nicht nur in einzelnen Bereichen stark, sondern in jedem gemessenen
Bereich überlegen. Ohne Bereinigung hätte das Pressing schwächer gewirkt als das der Gegner –
ein Beispiel, warum Kennzahlen am Ballbesitz gemessen werden sollten.

## Ergebnisse V – Spielstand und Schlussphase

### Wann fallen die Tore?

![Tore und Gegentore je Spielphase](docs/tore_spielphasen.png)

Leverkusen trifft in der zweiten Halbzeit häufiger (52 Tore zu 37 in der ersten). **Ab der
80. Minute fielen 18 Tore, davon 8 in der Nachspielzeit der zweiten Halbzeit – dort kassierte
Leverkusen kein einziges Gegentor.**

Welche späten Tore Punkte entschieden haben, zeigt der **Punktwert** (Punkte nach dem Tor −
Punkte davor): **+10 Punkte in 6 Spielen** – Ausgleich in München (93., Spieltag 4), Siegtor in
Augsburg (93., ST 17), Siegtor gegen Leipzig (90., ST 18), Ausgleich und Siegtor gegen Hoffenheim
(87. und 90., ST 27), Ausgleich in Dortmund (96., ST 30) und gegen Stuttgart (95., ST 31).
Späte Gegentore kosteten 2 Punkte. Hätten alle Spiele nach der 79. Minute geendet, hätte
Leverkusen 82 statt 90 Punkte gehabt.

### Wie verändert der Spielstand das Spiel?

![Kennzahlen je Spielstand](docs/spielstand.png)

Leverkusen führte in **52 % der Spielzeit**, stand 40 % unentschieden und lag nur **9 %
(291 Minuten)** zurück.

- **Bei Führung kontrolliert Leverkusen:** weniger Pressing (PPDA 15,9), weniger progressive
  Pässe (39,7 pro 90), höchste Passquote (89 %) – und der Gegner kommt nur auf 0,71 npxG pro 90.
  Trotzdem bleibt die eigene Torgefahr hoch (1,85 npxG pro 90).
- **Bei Rückstand erhöht Leverkusen das Risiko:** das intensivste Pressing (PPDA 9,5,
  40 Pressures je 100 Gegnerpässe), die meisten Schüsse (21,4 pro 90) und das höchste npxG
  (2,07 pro 90). Ergebnis in diesen 291 Minuten: **10:1 Tore**.
- **Der Ballbesitz bleibt stabil** (61–65 %) – Leverkusen ändert die Intensität, nicht den Stil.

**Grenze:** 291 Minuten Rückstand sind gut drei Spiele – die Werte dort beruhen auf einer
kleinen Stichprobe. Der Spielstand beeinflusst auch den Gegner: Ein führender Gegner kann sich
zurückziehen und Leverkusen so mehr Ballbesitz und Schüsse überlassen.

## Ergebnisse VI – Einzelne Spiele

### Alle 34 Spiele im Überblick

![xG und Ergebnis je Spieltag](docs/spieluebersicht.png)

Im Schnitt hatte Leverkusen **1,32 xG mehr als der Gegner** pro Spiel. Weniger xG als der Gegner
gab es nur fünfmal: gegen Leipzig (ST 1), Hoffenheim (ST 10), Mainz (ST 23) und zweimal gegen
Stuttgart (ST 14, ST 31). Leipzig, Hoffenheim und Mainz wurden trotzdem knapp besiegt, gegen Stuttgart
reichte es zweimal zum Remis. Die anderen vier Unentschieden kamen trotz mehr xG zustande –
besonders deutlich beim **0:0 gegen Gladbach** (2,56 zu 0,18 xG) und beim 1:1 gegen Dortmund am
13. Spieltag (2,14 zu 0,81).

### Spielberichte

Für jedes Spiel erzeugt die Pipeline einen Spielbericht (`output/spielberichte/`, 34 Dateien).
Er zeigt den **xG-Verlauf**, die **Kennzahlen beider Teams** mit denselben Definitionen wie im
Teamvergleich, das **Passnetzwerk der Startelf** und die **Leverkusen-Spieler nach xG + xA**.
Drei Beispiele:

**Bayern München (H), 21. Spieltag, 3:0:** Leverkusen gewinnt das Spitzenspiel mit nur 38 %
Passanteil – einem der sechs Spiele unter 50 %. Bayern presst intensiver (PPDA 9,7 zu 14,0) und
spielt mehr progressive Pässe (40 zu 19), Leverkusen hat aber mehr xG (1,03 zu 0,62) und trifft
dreimal.

![Spielbericht Leverkusen – Bayern München](docs/spielberichte/spieltag_21.png)

**Dortmund (A), 30. Spieltag, 1:1:** Leverkusen hat mehr xG (1,36 zu 0,55), liegt aber ab der
81. Minute nach Füllkrugs Tor zurück. Der Ausgleich durch Stanišić fällt in der 7. Minute der
Nachspielzeit – eines der späten Tore aus Ergebnisse V.

![Spielbericht Dortmund – Leverkusen](docs/spielberichte/spieltag_30.png)

**VfB Stuttgart (A), 14. Spieltag, 1:1:** Das Spiel mit der größten xG-Unterlegenheit der Saison
(1,53 zu 2,40). Stuttgart hat mehr Passanteil, mehr Schüsse (22 zu 19) und presst intensiver (PPDA
9,8 zu 16,2). Leverkusen gleicht kurz nach der Pause durch Wirtz aus.

![Spielbericht Stuttgart – Leverkusen](docs/spielberichte/spieltag_14.png)

**Grenze:** Ein einzelnes Spiel ist eine kleine Stichprobe. Wenige Schüsse entscheiden über das
xG, ein Elfmeter verschiebt es um rund 0,8. Die Berichte beschreiben deshalb, *wie* ein Spiel
verlief, und vergeben bewusst keine Gesamtnote.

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
| Load | `analyse/load.py` | Export als CSV und SQLite (siehe *Ergebnisdaten*) |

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

## Grenzen der Analyse

- **Eine Saison, ein Team:** Die Open Data enthalten für 2023/24 nur die 34 Spiele von
  Leverkusen. Maßstab sind deshalb die Gegner in diesen Spielen (Ergebnisse IV), kein
  Ligadurchschnitt; die Spielerprofile sind nur kaderintern vergleichbar.
- **Event-Daten, keine Tracking-Daten:** Erfasst ist, was am Ball passiert. Laufwege ohne Ball,
  Abstände und Pressing-Strukturen ohne Ballaktion fehlen.
- **Definitionen sind Entscheidungen:** Schwellen (30/15/10 m, 40 m, 900 Minuten, 60-%-Zone) und
  Auslegungen (Bezugspunkt Tormitte, nur angekommene Pässe) sind begründet, aber nicht die
  einzig möglichen. Andere Anbieter kommen deshalb zu anderen Zahlen.
- **xG ist ein Modell:** Es bewertet Chancen, nicht die Qualität der Schützen. Die Differenz
  Tore − xG mischt Abschlussstärke und Zufall.
- **Saisondurchschnitte** verdecken Entwicklungen und Rotation (siehe Doppel-Sechs).

## Ergebnisdaten (CSV und SQLite)

`etl.py` schreibt am Ende 16 flache Tabellen – jede als CSV in `output/` und als Tabelle in
`output/leverkusen_2023_24.sqlite`. Die CSV-Dateien lassen sich direkt in Tableau Public
öffnen; die SQLite-Datei erlaubt SQL-Abfragen über alle Tabellen. Bei jedem Lauf werden beide
neu geschrieben, damit sie immer zum Code passen.

| Tabelle | Eine Zeile = | Wichtige Spalten |
|---|---|---|
| `spiele` | ein Spiel (34) | `match_id`, `spieltag`, `datum`, `gegner`, `heim`, `tore`, `gegentore`, `ergebnis` (S/U/N) |
| `spielminuten` | Spieler × Spiel (beide Teams) | `minuten`, `startelf`, `hauptposition`, `platzverweis` |
| `spielerprofile` | ein Leverkusen-Spieler | Saisonwerte und `*_p90` (nur ab 900 Minuten) |
| `aktionen` | Pass, Ballführung, Schuss oder Pressure von Leverkusen | `x`, `y`, `end_x`, `end_y`, `drittel`, `kanal`, `progressiv`, `gegenpressing`, `xg`, `tor` |
| `ppda_spiele` | ein Spiel | `gegnerpaesse_zone`, `defensivaktionen_zone`, `ppda`, `ppda_gegner` |
| `ballgewinne` | ein Ballgewinn | `x`, `y`, `drittel`, `kanal`, `spieler`, `high_turnover`, `mit_schuss` |
| `zonen` | eine der 15 Zonen | Ballführungen, Pressures und Ballgewinne je Zone |
| `passnetz_knoten` / `passnetz_kanten` | Spieler / Spielerpaar | Durchschnittsposition, Pässe zwischen zwei Spielern |
| `vergleich_spiele` | Spiel × Seite (Leverkusen/Gegner) | alle Vergleichskennzahlen mit Zählern und Nennern |
| `vergleich_saison` | eine Vergleichskennzahl | `team`, `gegner`, `spiele_besser` |
| `spielstand` | ein Spielstand | Minuten, Kennzahlen pro 90 und Quoten, Tore und Gegentore |
| `tore_spielphasen` | eine Spielphase | `tore`, `gegentore` |
| `tore` | ein Tor oder Gegentor | `minute`, `richtung`, `stand_vorher`, `stand_nachher`, `punktwert`, `spaet` |
| `spieluebersicht` | ein Spiel (34) | `tore`, `gegentore`, `xg`, `xg_gegner`, `npxg`, `npxg_gegner`, `xg_differenz`, `passanteil`, `ppda`, `punkte_spaete_tore` |
| `dq_bericht` | eine DQ-Regel | `status`, `beschreibung`, `details` |

**Verknüpfung:** über `match_id` (Spiel) und `player_id` (Spieler). Koordinaten in
StatsBomb-Yards (120 × 80), Leverkusen spielt immer von links nach rechts.
**Tableau:** Die CSV-Dateien sind die Datenquelle für Dashboards in Tableau Public
(Verknüpfung über `match_id` und `player_id`); beide sind oben unter *Interaktive Dashboards*
verlinkt.
**PPDA nie mitteln:** Den Saisonwert bildet man als `SUM(gegnerpaesse_zone) /
SUM(defensivaktionen_zone)` – genauso wie die Pipeline (13,79).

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
docs/             erzeugte Grafiken für dieses README (spielberichte/: drei Beispiele)
output/           Ergebnisse als CSV/SQLite und alle 34 Spielberichte (nicht versioniert)
data/cache/       zwischengespeicherte StatsBomb-Daten (nicht versioniert)
```
