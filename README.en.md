[Deutsch](README.md) · **English**

# Bayer Leverkusen 2023/24 – Analysis of an Unbeaten Title-Winning Season

Data analysis of Bayer 04 Leverkusen's 2023/24 Bundesliga season (28 wins, 6 draws, 0 defeats)
using the freely available **StatsBomb Open Data**.

> **Data source:** [StatsBomb Open Data](https://github.com/statsbomb/open-data) –
> Bundesliga 2023/24 (`competition_id = 9`, `season_id = 281`, 34 matches).
> Every graphic carries the note "Data: StatsBomb Open Data".

## Key findings

1. **Build-up through many players, asymmetric:** Progressive passes come from the centre-backs
   (Tapsoba), the defensive midfielders (Xhaka) and the half-space (Wirtz). On the left, Grimaldo
   passes the ball forward; on the right, Frimpong carries it – 35% of all progressive carries go
   down the right.
2. **Xhaka is the hub:** He is part of the four strongest passing connections of the season.
3. **Control through possession, relatively more intense pressing:** Leverkusen play 63% of the
   passes. In absolute terms the opponents pressed more; relative to the opponents' passes
   Leverkusen press more intensely (PPDA 13.8 to 17.5). 23% of pressures are counterpressing,
   but only 26% of outfield players' ball recoveries are in the opponent's half. When the ball is won
   high up, 41% of those recoveries end in a shot.
4. **More goals than expected:** 78 non-penalty goals from 66.4 npxG. Boniface creates the most
   goal threat himself; Wirtz, Hofmann and Grimaldo create the most chances for others.
5. **Superior in every area:** Against their own opponents, Leverkusen lead on all eleven
   comparison metrics – on npxG in 27 of 34 matches. In absolute terms the opponents pressed
   more; adjusted for possession, Leverkusen press more intensely and win twice as many balls per
   100 opponent passes.
6. **Decided late:** 18 goals from the 80th minute on, 8 of them in stoppage time – without
   conceding a single goal there. Late goals earned 10 points in 6 matches. When Leverkusen were
   trailing (only 9% of playing time), the team pressed and shot more and turned it around with a
   10:1 goal difference.
7. **Not every match was dominated:** In 5 of 34 matches the opponent had more xG – Leverkusen
   still won three of them. Without penalties (npxG) it is 7, because in Munich and Frankfurt
   Leverkusen were only ahead thanks to penalties. Conversely, clear xG leads did not always bring a win, most clearly in
   the 0:0 against Gladbach (2.56 to 0.18 xG).

## Interactive dashboards

**[Player profiles on Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/Leverkusen2023-24Spielerprofile/Spielerprofile)**

On the left, each player's goal threat (npxG vs. xA per 90 minutes); on the right, a ranking for
seven metrics covering goal threat, build-up and pressing. Below, a profile matrix with the same
seven metrics per 90, each column on its own colour scale. Clicking a player highlights them in
every view. Based on the `spielerprofile` table (outfield players with at least 900 minutes).
The dashboards are in German.

**[Match overview on Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/BayerLeverkusen202324Spielbersicht/Spielbersicht)**

At the top, the xG difference and result of all 34 matches; at the bottom, Leverkusen's ball
recoveries on the pitch, with high turnovers (≤ 40 m from the opponent's goal) marked in red.
Clicking a match filters the pitch to that match. Based on the `spieluebersicht` and
`ballgewinne` tables, joined on `match_id`.

**[Pressing & opponent comparison on Tableau Public](https://public.tableau.com/app/profile/harun.rasit.asan7349/viz/BayerLeverkusen202324PressingGegnervergleich/PressingGegnervergleich)**

Top left, in how many of the 34 matches Leverkusen were better than their opponent on each of 11
metrics; top right, a heatmap of pressures by third and channel; at the bottom, PPDA per match
for Leverkusen and their opponents. Based on the `vergleich_saison`, `vergleich_spiele` (joined
with `spiele` on `match_id`) and `zonen` tables.

## Research questions

1. **Build-up:** How did Leverkusen move the ball forward?
2. **Pressing:** Where and how intensely did Leverkusen press and win the ball back?
3. **Key players:** Which players shaped the build-up and the goal threat?

## Approach

The research questions, checks and interpretation are my own; Claude Code (an AI assistant by
Anthropic) supported me with the programming – which is why it appears as co-author in the
commits.

- **Definitions chosen and justified:** For every metric I reviewed proposals, checked them
  against sources and corrected some of them (e.g. PPDA: the same 60% zone for passes and
  defensive actions; progressive passes from open play only).
- **In small steps with tests:** 14 stages, with the tests run after each one (144 today, no
  network access). Nothing was committed before I had reviewed it.
- **Verify instead of trust:** The data quality checks found incorrect minutes played after red
  cards in the StatsBomb raw data; they are corrected and reported.
- **Tableau dashboards built independently:** I designed all three interactive dashboards
  (player profiles, match overview, pressing & opponent comparison) myself in Tableau Public and checked their values against the
  pipeline.

## Results I – Build-up

### Progressive passes

![Progressive passes of the top 6 players](docs/en/progressive_paesse.png)

Leverkusen played **1,606 progressive passes** over the season (47.2 per match).
The top 6 per 90 minutes (at least 900 minutes played):

| Player | Position (mostly) | Minutes | Progressive passes | per 90 | Share of open-play passes |
|---|---|---:|---:|---:|---:|
| Edmond Tapsoba | Left centre-back | 2,262 | 160 | 6.36 | 9.3% |
| Florian Wirtz | Left attacking midfield | 2,528 | 178 | 6.34 | 12.0% |
| Granit Xhaka | Right defensive midfield | 3,033 | 212 | 6.29 | 7.1% |
| Exequiel Palacios | Left defensive midfield | 1,950 | 124 | 5.72 | 6.8% |
| Josip Stanišić | Right centre-back | 1,377 | 75 | 4.90 | 8.2% |
| Álex Grimaldo | Left wing-back | 2,994 | 156 | 4.69 | 10.3% |

**Reading:** Leverkusen move the ball forward through several players – from the centre-backs
(Tapsoba), via the defensive midfielders (Xhaka, Palacios), from the half-spaces (Wirtz) and down
the left (Grimaldo). Xhaka plays the most progressive passes in total; Wirtz has the highest share
of progressive passes among his open-play passes.
The maps show the roles: Tapsoba starts attacks from his own half, Wirtz plays almost exclusively
in the final third, Grimaldo supplies the box from the left.

### Passing network

![Passing network of the regular starters](docs/en/passnetzwerk.png)

**Granit Xhaka is the hub:** He is part of the four strongest connections of the season – with
Palacios (665 passes), Tah (524), Tapsoba (432) and Wirtz (420).
Leverkusen build up from a back three (Tapsoba, Tah, Kossonou); the wing-backs Grimaldo and
Frimpong push high and wide, Wirtz and Hofmann occupy the half-spaces behind them.

**Finding on the double pivot:** Over the season, Xhaka and Palacios have practically the same
average position (central, just behind the halfway line). Both switch sides within matches – a
season average cannot show this rotation, only their shared centre of gravity.

### Progressive carries by zone

![Progressive carries by starting zone](docs/en/ballfuehrungen_zonen.png)

Leverkusen carry the ball forward in **940 progressive carries**. 61% start in the middle third,
only 8.5% in the defensive third – in build-up they pass, from the halfway line on they also
dribble. **The right wing is the dribbling side** (35% of all progressive carries, the left 23%);
in the final third almost nothing goes through the centre (1%).

Together with the pass maps, this gives an **asymmetric pattern:** on the left, Grimaldo moves the
ball forward with passes (156 progressive passes, 62 progressive carries); on the right, Frimpong
carries it himself (66 progressive passes, 178 progressive carries).

| Player | Position (mostly) | Minutes | Progressive carries | per 90 |
|---|---|---:|---:|---:|
| Jeremie Frimpong | Right wing-back | 2,372 | 178 | 6.75 |
| Florian Wirtz | Left attacking midfield | 2,528 | 153 | 5.45 |
| Nathan Tella | Right wing-back | 921 | 36 | 3.52 |
| Josip Stanišić | Right centre-back | 1,377 | 52 | 3.40 |
| Amine Adli | Left attacking midfield | 1,002 | 35 | 3.15 |

## Results II – Pressing

### Pressing intensity (PPDA)

![PPDA by matchday](docs/en/ppda_verlauf.png)

In their build-up, Leverkusen allowed opponents an average of **13.8 passes per defensive
action** (season PPDA); the opponents allowed Leverkusen **17.5**. Measured against their own
opponents, Leverkusen therefore press more intensely – relative to the opponents' passes, because
in absolute terms the opponents pressed more, as they were out of possession far more often (see
Results IV). Whether 13.8 is high or low by Bundesliga standards cannot be said from these data
(see Limitations).

The intensity varies strongly with opponent and game state: highest against Dortmund
(1:1, PPDA 6.7) and Gladbach (0:0, 7.1), lowest in the 5:1 in Frankfurt (56.3), where Leverkusen
led from the 43rd minute and hardly pressed any more, and in the 2:2 in Munich (25.2).

### Where they press and where they win the ball

![Pressures by zone](docs/en/pressures_zonen.png)

**4,786 pressures** (140.8 per match), **34% of them in the final third** and **23% as
counterpressing** (within 5 seconds of losing the ball). The focal points are the wings in the
middle third and the centre in front of the opponent's box.

![Ball recoveries by zone](docs/en/ballgewinne_zonen.png)

**1,332 open-play ball recoveries** (39.2 per match). 187 of them start with an action by the
goalkeeper – saves, claimed crosses, balls picked up. That is goalkeeping, not pressing; the map
therefore shows the **1,145 recoveries by outfield players**: **44% in the defensive third**, 49%
in the middle third, 7% in the final third – only **26% in the opponent's half**. The most frequent
zone is the right wing in the middle third (128). **High turnovers** (ball recovered ≤ 40 m from
goal) happened 59 times (1.7 per match) – but **41% of them led to a shot**.

**Reading:** Even without goalkeeper actions, the outfield players win the ball back about three
quarters of the time in their own half, only 7% in the final third. Whether the pressing steers
the opponent into unfavourable zones cannot be shown with event data, because off-ball runs are
missing (see Limitations). When a high recovery does succeed, it is very dangerous.

## Results III – Key players

### Goal threat: npxG and xA

![npxG vs. xA per 90](docs/en/xg_xa.png)

Leverkusen scored **86 goals** (plus 3 opponent own goals) from **72.7 xG**. Excluding penalties:
**78 goals from 66.4 npxG** – around 12 goals more than the chance quality suggested.

- **Boniface** is the clear finisher: **0.70 npxG per 90**, more than anyone else.
- **Wirtz, Hofmann and Grimaldo** are the creators: around **0.28–0.30 xA per 90** each and the
  most key passes (Grimaldo and Hofmann 76 each, Wirtz 71). Wirtz, Tella and Adli are above 0.2
  per 90 in both – but Wirtz with more than twice as many minutes.
- **Grimaldo outperforms his npxG the most:** 10 non-penalty goals from 5.2 npxG
  (8 from open play from 4.3 xG, 2 from direct free kicks from 0.9 xG) – plus 13 assists from
  9.2 xA.

### Player profiles

![Player profiles per 90](docs/en/spielerprofile.png)

The profiles show the division of labour: **Wirtz** is among the best in almost every attacking
column – goal threat, chance creation, progressive passes and carries *and* many pressures.
**Frimpong** carries the ball (6.8 progressive carries per 90), **Tapsoba, Xhaka and Palacios**
start attacks with progressive passes, the **centre-backs and defensive midfielders** win the
most balls back. The attacking players (Adli, Wirtz, Hofmann) press most often.

## Results IV – Leverkusen vs. their opponents

![Leverkusen vs. their opponents](docs/en/vergleich_gegner.png)

How strong are the values from sections I–III? The benchmark is the **opponents in the same
34 matches** – measured with exactly the same definitions.

- **Possession and build-up:** Leverkusen play 63% of the passes (more than the opponent in
  28 matches), with 88% instead of 80% pass completion. Progressive passes (47.2 to 29.2) and
  progressive carries (27.6 to 15.0) are clearly higher.
- **Goal threat:** 18.3 to 8.6 shots and 1.95 to 0.82 npxG per match. Leverkusen had more npxG
  than the opponent in 27 of 34 matches – less against Leipzig, Bayern, Hoffenheim, Mainz,
  Frankfurt and twice against Stuttgart. Including penalties (xG) it would be only five matches:
  in Munich and Frankfurt Leverkusen were only ahead thanks to penalties (see Results VI).
  Goals: 89 to 24.
- **Pressing – the possession effect:** In absolute terms the opponents pressed more (195 to 141
  pressures per match), because they were out of possession far more often. **Per 100 opponent
  passes**, Leverkusen press more intensely (35.3 to 29.1) and win the ball twice as often (9.8 to
  4.9). PPDA (13.8 to 17.5) and high turnovers (1.7 to 1.0) also favour Leverkusen.

**Reading:** Leverkusen were not just strong in individual areas but superior in every area
measured. Without the adjustment, their pressing would have looked weaker than the opponents' –
an example of why metrics should be measured relative to possession.

## Results V – Game state and late phase

### When are the goals scored?

![Goals scored and conceded by match phase](docs/en/tore_spielphasen.png)

Leverkusen score more often in the second half (52 goals to 37 in the first). **From the 80th
minute on, 18 goals were scored, 8 of them in second-half stoppage time – where Leverkusen did
not concede a single goal.**

Which late goals decided points is shown by the **points value** (points after the goal − points
before): **+10 points in 6 matches** – equaliser in Munich (93', matchday 4), winner in Augsburg
(93', MD 17), winner against Leipzig (90', MD 18), equaliser and winner against Hoffenheim
(87' and 90', MD 27), equalisers in Dortmund (96', MD 30) and against Stuttgart (95', MD 31).
Late goals conceded cost 2 points. Had every match ended after the 79th minute, Leverkusen would
have had 82 points instead of 90.

### How does the game state change the game?

![Metrics by game state](docs/en/spielstand.png)

Leverkusen were leading for **52% of playing time**, level for 40% and trailing for only **9%
(291 minutes)**.

- **When leading, Leverkusen control:** less pressing (PPDA 15.9), fewer progressive passes
  (39.7 per 90), highest pass completion (89%) – and the opponent only reaches 0.71 npxG per 90.
  Their own goal threat still stays high (1.85 npxG per 90).
- **When trailing, Leverkusen take more risk:** the most intense pressing (PPDA 9.5,
  40 pressures per 100 opponent passes), the most shots (21.4 per 90) and the highest npxG
  (2.07 per 90). Result in those 291 minutes: **10:1 goals**.
- **Possession stays stable** (61–65%) – Leverkusen change the intensity, not the style.

**Limitation:** 291 minutes of trailing are just over three matches – the values there rest on a
small sample. The game state also affects the opponent: a team that is leading can drop deep and
thereby concede more possession and shots to Leverkusen.

## Results VI – Individual matches

### All 34 matches at a glance

![xG and result by matchday](docs/en/spieluebersicht.png)

On average Leverkusen had **1.32 xG more than the opponent** per match. They had less xG than the
opponent only five times: against Leipzig (MD 1), Hoffenheim (MD 10), Mainz (MD 23) and twice
against Stuttgart (MD 14, MD 31). Without penalties (npxG, as in Results IV) it is seven: in the
2:2 in Munich (MD 4) and the 5:1 in Frankfurt (MD 32) Leverkusen were only ahead thanks to
penalties – one converted in stoppage time in Munich, two in Frankfurt (0.78 xG each).
Leipzig, Hoffenheim and Mainz were still narrowly beaten;
against Stuttgart it was a draw both times. The other four draws came despite more xG – most
clearly in the **0:0 against Gladbach** (2.56 to 0.18 xG) and the 1:1 against Dortmund on
matchday 13 (2.14 to 0.81).

### Match reports

For every match the pipeline produces a match report (`output/spielberichte/`, 34 files, in
German). It shows the **xG race**, the **metrics of both teams** with the same definitions as in
the team comparison, the **starting XI passing network** and the **Leverkusen players by
xG + xA**. Three examples:

**Bayern Munich (H), matchday 21, 3:0:** Leverkusen win the top-of-the-table clash with only 38%
pass share – one of six matches below 50%. Bayern press more intensely (PPDA 9.7 to 14.0) and play
more progressive passes (40 to 19), but Leverkusen have more xG (1.03 to 0.62) and score three
times.

![Match report Leverkusen – Bayern Munich](docs/en/spielberichte/spieltag_21.png)

**Dortmund (A), matchday 30, 1:1:** Leverkusen have more xG (1.36 to 0.55) but trail from the
81st minute after Füllkrug's goal. Stanišić's equaliser comes in the 7th minute of stoppage
time – one of the late goals from Results V.

![Match report Dortmund – Leverkusen](docs/en/spielberichte/spieltag_30.png)

**VfB Stuttgart (A), matchday 14, 1:1:** The match with the biggest xG deficit of the season
(1.53 to 2.40). Stuttgart have more pass share, more shots (22 to 19) and press more intensely
(PPDA 9.8 to 16.2). Wirtz equalises for Leverkusen shortly after half-time.

![Match report Stuttgart – Leverkusen](docs/en/spielberichte/spieltag_14.png)

**Limitation:** A single match is a small sample. A few shots decide the xG, and a penalty shifts
it by around 0.8. The reports therefore describe *how* a match unfolded and deliberately give no
overall rating.

## Metrics at a glance

Every metric is defined in the code (docstring) and described in detail – with rationale,
limitations and source – in **[docs/methodik.en.md](docs/methodik.en.md)**. That document
also covers the pipeline, minutes played and the data quality rules.

| Metric | Short definition | Source |
|---|---|---|
| [Progressive pass](docs/methodik.en.md#progressive-pass) | completed open-play pass that moves the ball ≥ 30 m (own half) / ≥ 15 m (across the halfway line) / ≥ 10 m (opponent's half) closer to the centre of the goal | Wyscout |
| [Progressive carry](docs/methodik.en.md#progressive-carry) | carry (`Carry`) with the same thresholds | Wyscout |
| [Pitch zones](docs/methodik.en.md#pitch-zones) | 3 thirds × 5 channels (wings, half-spaces, centre) | positional play theory |
| [PPDA](docs/methodik.en.md#ppda-passes-per-defensive-action) | opponent passes ÷ own defensive actions, both in the front 60% of the pitch; season value as sum ÷ sum; lower = more pressing | Trainor (StatsBomb), Wyscout |
| [Pressures / counterpressing](docs/methodik.en.md#pressures-and-counterpressing) | closing down the opponent in possession; counterpressing = within 5 s of losing the ball | StatsBomb |
| [Ball recovery / high turnover](docs/methodik.en.md#ball-recovery-and-high-turnover) | own open-play possession after opponent possession; high turnover = at most 40 m from the opponent's goal | Opta / The Analyst |
| [xG / npxG](docs/methodik.en.md#xg-and-npxg) | probability of a shot becoming a goal from the StatsBomb model; npxG excludes penalties | StatsBomb |
| [xA](docs/methodik.en.md#xa-expected-assists) | sum of the xG of shots that come directly from the player's pass | StatsBomb data |
| [Team comparison](docs/methodik.en.md#team-comparison) | the same metrics for both sides; pressing per 100 opponent passes (possession-adjusted) | StatsBomb |
| [Points value of a goal](docs/methodik.en.md#game-state-and-points-value) | points after the goal − points before, as if the match ended at that moment | own definition |
| [Per-90 values](docs/methodik.en.md#per-90-profiles) | season total ÷ minutes played × 90, only from 900 minutes; minutes per half incl. stoppage time | – |

## Limitations of the analysis

- **One season, one team:** For 2023/24 the Open Data only contain Leverkusen's 34 matches. The
  benchmark is therefore the opponents in these matches (Results IV), not a league average; the
  player profiles are only comparable within the squad.
- **Event data, not tracking data:** What is recorded is what happens on the ball. Off-ball runs,
  distances and pressing structures without a ball action are missing.
- **Definitions are decisions:** Thresholds (30/15/10 m, 40 m, 900 minutes, 60% zone) and
  interpretations (centre of the goal as reference point, completed passes only) are justified
  but not the only possible ones. Other providers therefore arrive at different numbers.
- **PPDA without a league benchmark:** Without a league average it remains open whether
  Leverkusen's PPDA of 13.8 is high or low by Bundesliga standards. Other providers define the
  zone and the defensive actions partly differently and therefore arrive at different PPDA
  values; numbers from different sources are not directly comparable.
- **xG is a model:** It rates chances, not the quality of the shooters. The difference
  goals − xG mixes finishing skill and luck.
- **Season averages** hide developments and rotation (see the double pivot).

## Output data (CSV and SQLite)

At the end, `etl.py` writes 16 flat tables – each as a CSV in `output/` and as a table in
`output/leverkusen_2023_24.sqlite`. The CSV files can be opened directly in Tableau Public; the
SQLite file allows SQL queries across all tables. Both are rewritten on every run so they always
match the code. Table and column names are in German.

| Table | One row = | Key columns |
|---|---|---|
| `spiele` | a match (34) | `match_id`, `spieltag` (matchday), `datum` (date), `gegner` (opponent), `heim` (home), `tore` (goals), `gegentore` (goals conceded), `ergebnis` (W/D/L as S/U/N) |
| `spielminuten` | player × match (both teams) | `minuten`, `startelf` (starting XI), `hauptposition` (main position), `platzverweis` (sent off) |
| `spielerprofile` | a Leverkusen player | season values and `*_p90` (only from 900 minutes) |
| `aktionen` | a Leverkusen pass, carry, shot or pressure | `x`, `y`, `end_x`, `end_y`, `drittel` (third), `kanal` (channel), `progressiv`, `gegenpressing` (counterpressing), `xg`, `tor` (goal) |
| `ppda_spiele` | a match | `gegnerpaesse_zone`, `defensivaktionen_zone`, `ppda`, `ppda_gegner` |
| `ballgewinne` | a ball recovery | `x`, `y`, `drittel`, `kanal`, `spieler` (player), `high_turnover`, `mit_schuss` (with shot), `torwart` (first action by the goalkeeper) |
| `zonen` | one of the 15 zones | carries, pressures and ball recoveries per zone (recoveries by outfield players only) |
| `passnetz_knoten` / `passnetz_kanten` | player / pair of players | average position, passes between two players |
| `vergleich_spiele` | match × side (Leverkusen/opponent) | all comparison metrics with numerators and denominators |
| `vergleich_saison` | a comparison metric | `team`, `gegner`, `spiele_besser` (matches better) |
| `spielstand` | a game state | minutes, metrics per 90 and ratios, goals scored and conceded |
| `tore_spielphasen` | a match phase | `tore`, `gegentore` |
| `tore` | a goal scored or conceded | `minute`, `richtung` (direction), `stand_vorher` (score before), `stand_nachher` (score after), `punktwert` (points value), `spaet` (late) |
| `spieluebersicht` | a match (34) | `tore`, `gegentore`, `xg`, `xg_gegner`, `npxg`, `npxg_gegner`, `xg_differenz`, `passanteil` (pass share), `ppda`, `punkte_spaete_tore` |
| `dq_bericht` | a DQ rule | `status`, `beschreibung` (description), `details` |

**Joins:** via `match_id` (match) and `player_id` (player). Coordinates in StatsBomb yards
(120 × 80); Leverkusen always play from left to right.
**Tableau:** The CSV files are the data source for the dashboards in Tableau Public (joined via
`match_id` and `player_id`); all three are linked above under *Interactive dashboards*.
**Never average PPDA:** The season value is computed as `SUM(gegnerpaesse_zone) /
SUM(defensivaktionen_zone)` – exactly as the pipeline does (13.79).

## Running it

```bash
python3.13 -m venv .venv         # requires Python 3.13
.venv/bin/pip install -r requirements.txt
.venv/bin/python etl.py          # first run downloads the data (~30 s), then uses the cache
.venv/bin/python -m pytest       # unit tests, no network
```

The graphics are produced in German (`docs/`) and English (`docs/en/`); the languages are set in
`analyse/config.py` (`GRAFIK_SPRACHEN`).

## Project structure

```
etl.py            pipeline entry point
analyse/          modules (config, extract, transform, dq, kennzahlen, grafiken, load)
tests/            unit tests for every metric and every DQ rule
docs/             methodology and metrics (methodik.md, English: methodik.en.md) and generated graphics
                  for the German README (spielberichte/: three examples)
docs/en/          the same graphics in English for this README
output/           results as CSV/SQLite and all 34 match reports (not versioned)
data/cache/       cached StatsBomb data (not versioned)
```

Code comments and identifiers are in German.
