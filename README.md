**Deutsch** · [English](README.en.md)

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
3. **Kontrolle über Ballbesitz, relativ intensiveres Pressing:** Leverkusen spielt 63 % der Pässe.
   Absolut pressten die Gegner mehr; bezogen auf die gegnerischen Pässe presst Leverkusen
   intensiver (PPDA 13,8 zu 17,5). 23 % der Pressures sind Gegenpressing, aber nur 26 % der
   Ballgewinne von Feldspielern liegen in der gegnerischen Hälfte. Gelingt der Ballgewinn hoch, endet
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
   gewann Leverkusen trotzdem. Ohne Elfmeter (npxG) sind es 7, weil Leverkusen in München und
   Frankfurt nur durch Elfmeter vorn lag. Umgekehrt blieben klare xG-Vorsprünge ohne Sieg, am deutlichsten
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

**[Pressing & Gegnervergleich auf Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/BayerLeverkusen202324PressingGegnervergleich/PressingGegnervergleich)**

Oben links, in wie vielen der 34 Spiele Leverkusen bei 11 Kennzahlen besser war als der Gegner;
oben rechts eine Heatmap der Pressures nach Drittel und Kanal; unten die PPDA je Spiel für
Leverkusen und die Gegner. Grundlage sind die Tabellen `vergleich_saison`, `vergleich_spiele`
(verknüpft mit `spiele` über `match_id`) und `zonen`.

## Fragestellungen

1. **Spielaufbau:** Wie hat Leverkusen den Ball nach vorne gebracht?
2. **Pressing:** Wo und wie intensiv hat Leverkusen gepresst und Bälle zurückgewonnen?
3. **Schlüsselspieler:** Welche Spieler prägten Spielaufbau und Torgefahr?

## Vorgehen

Fragestellungen, Prüfung und Interpretation stammen von mir; beim Programmieren hat
mich Claude Code (KI-Assistent von Anthropic) unterstützt – deshalb steht es in den
Commits als Co-Autor.

- **Definitionen ausgewählt und begründet:** Für jede Kennzahl habe ich Vorschläge
  geprüft, mit Quellen abgeglichen und teils korrigiert (z. B. PPDA: gleiche
  60-%-Zone für Pässe und Defensivaktionen; progressive Pässe nur aus dem Spiel).
- **In kleinen Schritten mit Tests:** 14 Etappen, nach jeder liefen die Tests
  (heute 144, ohne Netzwerkzugriff). Erst nach meiner Prüfung wurde committet.
- **Prüfen statt glauben:** Die Datenqualitätsprüfung fand fehlerhafte Spielminuten
  nach Platzverweisen in den StatsBomb-Rohdaten; sie werden korrigiert und gemeldet.
- **Tableau-Dashboards eigenständig gebaut:** Die drei interaktiven Dashboards
  (Spielerprofile, Spielübersicht, Pressing & Gegnervergleich) habe ich selbst in Tableau Public entworfen und
  ihre Werte gegen die Pipeline abgeglichen.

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
(Saison-PPDA), die Gegner Leverkusen **17,5**. Gemessen an den eigenen Gegnern presst Leverkusen
also intensiver – bezogen auf die Pässe des Gegners, denn absolut pressten die Gegner mehr, weil
sie viel häufiger ohne Ball waren (siehe Ergebnisse IV). Ob 13,8 im Bundesliga-Vergleich hoch
oder niedrig ist, lässt sich mit diesen Daten nicht sagen (siehe Grenzen).

Die Intensität schwankt stark mit Gegner und Spielstand: am höchsten gegen Dortmund
(1:1, PPDA 6,7) und Gladbach (0:0, 7,1), am niedrigsten beim 5:1 in Frankfurt (56,3), wo Leverkusen ab
der 43. Minute führte und kaum noch anlief, und beim 2:2 in München (25,2).

### Wo gepresst und wo der Ball gewonnen wird

![Pressures nach Zonen](docs/pressures_zonen.png)

**4.786 Pressures** (140,8 pro Spiel), davon **34 % im Angriffsdrittel** und **23 % als
Gegenpressing** (innerhalb von 5 Sekunden nach Ballverlust). Schwerpunkte sind die Flügel im
Mitteldrittel und das Zentrum vor dem gegnerischen Strafraum.

![Ballgewinne nach Zonen](docs/ballgewinne_zonen.png)

**1.332 Ballgewinne aus dem Spiel** (39,2 pro Spiel). 187 davon beginnen mit einer Aktion des
Torwarts – Paraden, gefangene Flanken, aufgenommene Bälle. Das ist Torwartarbeit, kein Pressing;
die Karte zeigt deshalb die **1.145 Ballgewinne der Feldspieler**: **44 % im eigenen Drittel**,
49 % im Mitteldrittel, 7 % im Angriffsdrittel – nur **26 % in der gegnerischen Hälfte**. Die
häufigste Zone ist der rechte Flügel im Mitteldrittel (128). **High Turnovers** (Ballgewinn
≤ 40 m vor dem Tor) gab es 59-mal (1,7 pro Spiel) – doch **41 % davon führten zu einem Schuss**.

**Lesart:** Auch ohne Torwartaktionen gewinnen die Feldspieler den Ball zu drei Vierteln in der
eigenen Hälfte, nur 7 % im Angriffsdrittel. Ob das Pressing den Gegner dabei in ungünstige Zonen
lenkt, können Event-Daten nicht zeigen, denn Laufwege ohne Ball fehlen (siehe Grenzen). Wenn der
Ballgewinn hoch gelingt, ist er sehr gefährlich.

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
  Mainz, Frankfurt und zweimal gegen Stuttgart. Mit Elfmetern (xG) wären es nur fünf Spiele:
  In München und Frankfurt lag Leverkusen erst durch Elfmeter vorn (siehe Ergebnisse VI).
  Tore: 89 zu 24.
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
Stuttgart (ST 14, ST 31). Ohne Elfmeter (npxG, wie in Ergebnisse IV) sind es sieben: Beim 2:2 in
München (ST 4) und beim 5:1 in Frankfurt (ST 32) lag Leverkusen nur dank Elfmetern vorn – einem
verwandelten Strafstoß in der Nachspielzeit in München, zwei in Frankfurt (je 0,78 xG).
Leipzig, Hoffenheim und Mainz wurden trotzdem knapp besiegt, gegen Stuttgart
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

## Kennzahlen auf einen Blick

Jede Kennzahl ist im Code (Docstring) definiert und ausführlich – mit Begründung, Grenzen und
Quelle – in **[docs/methodik.md](docs/methodik.md)** beschrieben. Dort stehen auch Pipeline,
Spielminuten und Datenqualitätsregeln.

| Kennzahl | Kurzdefinition | Quelle |
|---|---|---|
| [Progressiver Pass](docs/methodik.md#progressiver-pass) | angekommener Pass aus dem Spiel, der den Ball der Tormitte um ≥ 30 m (eigene Hälfte) / ≥ 15 m (über die Mittellinie) / ≥ 10 m (gegnerische Hälfte) näher bringt | Wyscout |
| [Progressive Ballführung](docs/methodik.md#progressive-ballführung) | Ballführung (`Carry`) mit denselben Schwellen | Wyscout |
| [Spielfeldzonen](docs/methodik.md#spielfeldzonen) | 3 Drittel × 5 Kanäle (Flügel, Halbräume, Zentrum) | Positionsspiel-Lehre |
| [PPDA](docs/methodik.md#ppda-passes-per-defensive-action) | gegnerische Pässe ÷ eigene Defensivaktionen, beide in den vorderen 60 % des Feldes; Saisonwert als Summe ÷ Summe; niedriger = mehr Pressing | Trainor (StatsBomb), Wyscout |
| [Pressures / Gegenpressing](docs/methodik.md#pressures-und-gegenpressing) | Anlaufen des ballführenden Gegners; Gegenpressing = innerhalb von 5 s nach eigenem Ballverlust | StatsBomb |
| [Ballgewinn / High Turnover](docs/methodik.md#ballgewinn-und-high-turnover) | eigener Ballbesitz aus dem Spiel nach Gegnerbesitz; High Turnover = höchstens 40 m vor dem gegnerischen Tor | Opta / The Analyst |
| [xG / npxG](docs/methodik.md#xg-und-npxg) | Torwahrscheinlichkeit eines Schusses aus dem StatsBomb-Modell; npxG ohne Elfmeter | StatsBomb |
| [xA](docs/methodik.md#xa-expected-assists) | Summe des xG der Schüsse, die direkt aus einem Pass des Spielers entstehen | StatsBomb-Daten |
| [Teamvergleich](docs/methodik.md#teamvergleich) | gleiche Kennzahlen für beide Seiten; Pressing je 100 Gegnerpässe (ballbesitzbereinigt) | StatsBomb |
| [Punktwert eines Tores](docs/methodik.md#spielstand-und-punktwert) | Punkte nach dem Tor − Punkte davor, als endete das Spiel in diesem Moment | eigene Definition |
| [Pro-90-Werte](docs/methodik.md#pro-90-profile) | Saisonsumme ÷ Spielminuten × 90, nur ab 900 Minuten; Minuten je Halbzeit inkl. Nachspielzeit | – |

## Grenzen der Analyse

- **Eine Saison, ein Team:** Die Open Data enthalten für 2023/24 nur die 34 Spiele von
  Leverkusen. Maßstab sind deshalb die Gegner in diesen Spielen (Ergebnisse IV), kein
  Ligadurchschnitt; die Spielerprofile sind nur kaderintern vergleichbar.
- **Event-Daten, keine Tracking-Daten:** Erfasst ist, was am Ball passiert. Laufwege ohne Ball,
  Abstände und Pressing-Strukturen ohne Ballaktion fehlen.
- **Definitionen sind Entscheidungen:** Schwellen (30/15/10 m, 40 m, 900 Minuten, 60-%-Zone) und
  Auslegungen (Bezugspunkt Tormitte, nur angekommene Pässe) sind begründet, aber nicht die
  einzig möglichen. Andere Anbieter kommen deshalb zu anderen Zahlen.
- **PPDA ohne Ligamaßstab:** Ohne Ligadurchschnitt bleibt offen, ob Leverkusens PPDA von 13,8
  im Bundesliga-Vergleich hoch oder niedrig ist. Andere Anbieter grenzen Zone und
  Defensivaktionen teils anders ab und kommen deshalb zu anderen PPDA-Werten; Zahlen aus
  verschiedenen Quellen sind nicht direkt vergleichbar.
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
| `ballgewinne` | ein Ballgewinn | `x`, `y`, `drittel`, `kanal`, `spieler`, `high_turnover`, `mit_schuss`, `torwart` (erste Aktion durch den Torwart) |
| `zonen` | eine der 15 Zonen | Ballführungen, Pressures und Ballgewinne je Zone (Ballgewinne nur Feldspieler) |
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
(Verknüpfung über `match_id` und `player_id`); alle drei sind oben unter *Interaktive Dashboards*
verlinkt.
**PPDA nie mitteln:** Den Saisonwert bildet man als `SUM(gegnerpaesse_zone) /
SUM(defensivaktionen_zone)` – genauso wie die Pipeline (13,79).

## Ausführen

```bash
python3.13 -m venv .venv         # setzt Python 3.13 voraus
.venv/bin/pip install -r requirements.txt
.venv/bin/python etl.py          # erster Lauf lädt die Daten (~30 s), danach aus dem Cache
.venv/bin/python -m pytest       # Unit-Tests, ohne Netzwerk
```

Die Grafiken entstehen auf Deutsch (`docs/`) und auf Englisch (`docs/en/`); die Sprachen
stehen in `analyse/config.py` (`GRAFIK_SPRACHEN`).

## Projektstruktur

```
etl.py            Einstieg der Pipeline
analyse/          Module (config, extract, transform, dq, kennzahlen, grafiken, load)
tests/            Unit-Tests für jede Kennzahl und jede DQ-Regel
docs/             Methodik und Kennzahlen (methodik.md) und erzeugte Grafiken
                  für dieses README (spielberichte/: drei Beispiele)
docs/en/          dieselben Grafiken auf Englisch für README.en.md
output/           Ergebnisse als CSV/SQLite und alle 34 Spielberichte (nicht versioniert)
data/cache/       zwischengespeicherte StatsBomb-Daten (nicht versioniert)
```
