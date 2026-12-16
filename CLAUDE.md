# CLAUDE.md – Leverkusen 2023/24 Analyse

## Ziel
Portfolio-Projekt für Bewerbungen als Fußball-/Datenanalyst:
Analyse der ungeschlagenen Meistersaison von Bayer 04 Leverkusen 2023/24 (Bundesliga)
mit den kostenlosen **StatsBomb Open Data** (`competition_id=9`, `season_id=281`, 34 Spiele).

### Fragestellungen
1. **Spielaufbau:** Wie hat Leverkusen den Ball nach vorne gebracht?
   (Passnetzwerke, progressive Pässe, Ballführungen in Zonen)
2. **Pressing:** Wo und wie intensiv hat Leverkusen gepresst und Bälle zurückgewonnen?
3. **Schlüsselspieler:** Welche Spieler prägten Spielaufbau und Torgefahr?
   (Spieler-Profile pro 90 Minuten, xG und xA)

## Technik
- Python 3.13, pandas, statsbombpy, mplsoccer, matplotlib, pytest
- Feste Versionen in `requirements.txt` (exakt gepinnt mit `==`)
- Ergebnisse als CSV und SQLite; Dashboards in Tableau Public (selbst gebaut, im README verlinkt)

## Struktur
```
etl.py              Einstieg: Extract → Transform → DQ → Kennzahlen → Grafiken → Load
social.py           Social-Media-Bilder (X-Thread, GitHub-Vorschau) nach output/social/
analyse/
  config.py         Konstanten (IDs, Team, Mindestminuten, Schwellenwerte, Pfade)
  extract.py        Laden der StatsBomb-Daten inkl. Cache in data/cache/
  transform.py      Bereinigung, Spielminuten, abgeleitete Spalten
  dq.py             Datenqualitätsregeln (fehlende Werte, Minuten, Wechsel, Koordinaten)
  kennzahlen.py     Fachliche Kennzahlen (progressive Pässe, PPDA, xG/xA pro 90 …)
  grafiken.py       Visualisierungen mit mplsoccer/matplotlib
  social.py         Social-Media-Grafiken (englisch, 1600 × 900 bzw. 1280 × 640 px)
  load.py           Export nach CSV und SQLite
tests/              Unit-Tests für jede Kennzahl und jede DQ-Regel (kleine Testdaten, kein Netz)
docs/               Methodik (methodik.md, methodik.en.md) und erzeugte Grafiken (wird versioniert)
  en/               dieselben Grafiken auf Englisch für README.en.md
output/             Ergebnisse (in .gitignore)
data/cache/         Zwischengespeicherte StatsBomb-Daten (in .gitignore)
```

## Festgelegte fachliche Entscheidungen
- **Progressiver Pass (Wyscout-Definition):** Pass bringt den Ball dem gegnerischen Tor
  näher um ≥ 30 m (Start und Ende in eigener Hälfte), ≥ 15 m (über die Mittellinie)
  bzw. ≥ 10 m (Start und Ende in gegnerischer Hälfte). **Nur angekommene Pässe aus dem
  laufenden Spiel** – ohne Ecken, Freistöße, Einwürfe, Abstöße (und Anstöße).
  StatsBomb-Koordinaten sind Yards → in Meter umrechnen.
- **Mindestminuten für Pro-90-Werte:** 900 (in `analyse/config.py`).
- **PPDA:** Die vorderen 60 % des Feldes (aus Leverkusen-Sicht) gelten für **beide** Werte:
  gegnerische Pässe in diesem Bereich ÷ Leverkusens Defensivaktionen (Tacklings,
  Interceptions, Zweikämpfe, Fouls) im selben Bereich. Niedriger = intensiveres Pressing.
- **xA:** Summe des xG der Schüsse, die direkt aus einem Pass des Spielers entstehen.

## Etappen
0. Fundament (Python 3.13, venv, requirements, Gerüst, Smoke-Test)
1. Extract + Cache
2. Transform + Spielminuten
3. Datenqualität
4. **Durchstich:** progressive Pässe pro Spieler + Karte der progressiven Pässe bis `docs/`
5. Kennzahlen Spielaufbau (Passnetzwerk, Ballführungen nach Zonen)
6. Kennzahlen Pressing (PPDA, Pressures, Gegenpressing, Ballgewinne/High Turnovers)
7. Schlüsselspieler (Pro-90-Profile, xG, xA)
8./9. Load (CSV, SQLite für Tableau) – Etappe 8 „Grafiken“ ist in 5–7 aufgegangen
10. README und Abschluss
11. Vergleich mit den Gegnern (gleiche Kennzahlen für beide Seiten, ballbesitzbereinigt)
12. Spielstand und Schlussphase (Kennzahlen je Spielstand, Tore je Phase, Punktwert später Tore)
13. Einzelne Spiele (Saisonübersicht xG je Spiel, Spielbericht für jedes Spiel)
14. Tableau Public: Dashboards „Spielerprofile“, „Spielübersicht“ und „Pressing & Gegnervergleich“
    (Werte gegen die Pipeline geprüft, im README verlinkt); dazu englische Fassung
    (README.en.md, docs/methodik.en.md, Grafiken in docs/en/)
15. Kritische Überarbeitung: Pressing-Aussage präzisiert (PPDA ohne Ligamaßstab),
    Ballgewinne ohne Torwartaktionen, xG/npxG-Unterschied erklärt, Kernaussagen auf 5
    gekürzt, Titelbild aus der Pipeline (docs/titelbild.png, docs/en/titelbild.png),
    Datenstand mit StatsBomb-Commit im README

## Arbeitsregeln
- **Nach jeder freigegebenen Etappe ein Commit** mit klarer deutscher Commit-Nachricht.
- **Kleine Schritte.** Nach jedem Schritt: `pytest` laufen lassen, kurz erklären, was
  gemacht wurde, und **auf Freigabe warten**, bevor der nächste Schritt beginnt.
- **Jede Kennzahl fachlich definieren** – im Code (Docstring) und im README –
  inkl. Schwellenwerten (z. B. ab wann ein Pass „progressiv“ ist) und **Quelle**.
- **Erklärbarkeit:** Jede Berechnung so erläutern, dass der Nutzer sie im
  Vorstellungsgespräch selbst erklären kann (Was? Warum so? Grenzen?).
- **Datenqualität prüfen:** fehlende Werte, Spielminuten, Auswechslungen,
  Plausibilität der Koordinaten (StatsBomb-Feld 120 × 80).
- **Pro-90-Kennzahlen** nur für Spieler mit ausreichend Einsatzzeit;
  Mindestminuten zentral in `analyse/config.py`.
- **Quellenangabe:** StatsBomb im README und auf **jeder** Grafik nennen
  (z. B. „Daten: StatsBomb Open Data“).
- **Sprache:** README und Code-Kommentare auf Deutsch. Bezeichner dürfen deutsch sein
  (Vorbild IHK-Projekt), Bibliotheks-/Datenfelder bleiben im Original.
  Die englische Fassung (README.en.md, docs/methodik.en.md) bei jeder Änderung mitziehen.
- Keine Netzwerkzugriffe in Tests; Testdaten als kleine DataFrames/Fixtures.
- Keine Zahlen „aus dem Gedächtnis“ ins README – nur, was die Pipeline berechnet.
