[Deutsch](methodik.md) · **English**

# Methodology and metrics

Detailed companion to the [README](../README.en.md) of the project *Bayer Leverkusen 2023/24 –
Analysis of an Unbeaten Title-Winning Season*: how the pipeline works, how minutes played and
data quality are checked, and how every metric is defined – with thresholds, rationale,
limitations and source.

> **Data source:** [StatsBomb Open Data](https://github.com/statsbomb/open-data) –
> Bundesliga 2023/24 (`competition_id = 9`, `season_id = 281`, 34 matches).

Module, function and column names in the code are German (e.g. `kennzahlen` = metrics); they are
kept as they are and explained where they appear.

## Methodology

### Pipeline

```
Extract → Transform → Data quality → Metrics → Graphics → Load
```

| Step | Module | Content |
|---|---|---|
| Extract | `analyse/extract.py` | load matches, events and line-ups; local cache in `data/cache/` |
| Transform | `analyse/transform.py` | unpack coordinates, calculate minutes played |
| Data quality | `analyse/dq.py` | 12 check rules, abort on severe errors |
| Metrics | `analyse/kennzahlen.py` | metrics with a football definition (see below) |
| Graphics | `analyse/grafiken.py` | visualisations with mplsoccer, written to `docs/` |
| Load | `analyse/load.py` | export as CSV and SQLite (see [*Output data* in the README](../README.en.md#output-data-csv-and-sqlite)) |

All assumptions and thresholds are kept in one place: [`analyse/config.py`](../analyse/config.py).

### Minutes played

The basis of every per-90 value. Calculated from the position periods in the StatsBomb line-ups,
**separately for each half**: in the first half the match clock runs from 00:00 (including
stoppage time, e.g. up to 48:02) and in the second half it starts again at 45:00. Playing time =
sum over both halves of (end − start); the end of a half is its last event.

This captures stoppage time, substitutions, red cards and treatment breaks correctly. A match
lasted **97.4 minutes** on average – "90 minus the minute of substitution" would underestimate
playing time by around 7 minutes per match and inflate every per-90 value.

**Per-90 values** (count ÷ minutes × 90) are only shown for players with **at least 900 minutes**
(≈ 10 full matches), because values from few appearances fluctuate strongly.

### Data quality

12 rules with two severity levels: **FEHLER** (error) stops the pipeline (e.g. not exactly 34
matches, coordinates outside the 120 × 80 pitch, not 11 starters), **WARNUNG** (warning) is
documented.

**Finding:** For all 5 red cards of the season (all shown to opponents), the raw data contain a
further position period after the dismissal that runs until the final whistle – otherwise the
player would be credited with up to 81 minutes too many. Correction according to the Laws of the
Game: after a red card no further period counts. The data quality check still reports the errors
in the raw data. Leverkusen are not affected.

## Metrics

### Progressive pass

**Definition (Wyscout):** A pass is progressive if it moves the ball closer to the opponent's goal
by at least:

| Start and end of the pass | required gain |
|---|---|
| both in own half | ≥ 30 m |
| start in own half, end in opponent's half | ≥ 15 m |
| both in opponent's half | ≥ 10 m |

- **Gain** = distance (start → centre of goal) − distance (end → centre of goal), in metres
  (StatsBomb coordinates in yards × 0.9144).
- **Why decreasing thresholds?** Space close to the opponent's goal is scarcer and more valuable;
  10 m in the final third are harder to gain than 30 m in your own half.
- **Interpreting "closer to goal":** Wyscout gives the thresholds but no reference point. This
  project measures the distance to the **centre of the goal** – so a pass from the touchline into
  the middle in front of the box, which greatly shortens the way to goal, also counts.
- **Difference from Wyscout:** Wyscout also counts *attempted* passes. This project only counts
  **completed open-play passes** – without corners, free kicks, throw-ins, goal kicks and
  kick-offs. That measures who actually moves the ball forward; set pieces follow their own
  patterns and would, for example, artificially boost goalkeepers (goal kicks).
- **Limitations:** fixed thresholds (a 9 m pass into the box does not count); a pass back across
  the halfway line is never progressive; the count depends on possession – hence also the share of
  all open-play passes.

**Source:** Wyscout Glossary, *Progressive pass* –
<https://dataglossary.wyscout.com/progressive_pass/>

### Progressive carry

**Definition (Wyscout, "progressive run"):** A carry (StatsBomb event `Carry`: the player moves
with the ball at their feet) is progressive if it moves the ball closer to goal by the same
distances as a progressive pass: ≥ 30 m / ≥ 15 m / ≥ 10 m depending on the half. The reference
point is again the centre of the goal.

- **Why in addition to passes?** A team can also move the ball forward by dribbling; counting only
  passes would underrate players such as Frimpong.
- **Limitations:** StatsBomb records very many short carries (median 3 yards); only the long,
  ground-covering ones pass the thresholds. Whether an opponent was beaten is not measured.

**Source:** Wyscout Glossary, *Progressive run* – <https://dataglossary.wyscout.com/progressive_run/>

### Pitch zones

15 zones = **3 thirds × 5 channels**. Thirds: defensive (x < 40 yards), middle (40–80) and
attacking third (≥ 80). Channels follow the lines of the penalty area and the six-yard box: wings
(outside the penalty area), **half-spaces** (between the penalty-area and six-yard-box lines) and
centre (width of the six-yard box). The half-spaces come from positional play theory: a player
there has both passing and shooting angles and is harder to defend than on the wing. Zones are
assigned by the **starting point** of the action. Left and right are seen from Leverkusen's
direction of attack.

In the output data the zones carry their German names: *Aufbaudrittel* (defensive third),
*Mitteldrittel* (middle third), *Angriffsdrittel* (attacking third); *Flügel* (wing), *Halbraum*
(half-space), *Zentrum* (centre), *links/rechts* (left/right).

### Passing network

- **Nodes:** regular starters with at least 17 starts (half the season). A fixed XI would be
  misleading: if two players share a role (e.g. Boniface/Schick up front), a position would
  otherwise disappear.
- **Time window:** from kick-off until Leverkusen's first substitution in each match, so that only
  phases with a fixed XI are included (≈ 68% of all events).
- **Position:** average of all locations where the player played or received an open-play pass.
- **Connections:** completed open-play passes between two regular starters, both directions
  combined; drawn from 100 passes in the season.
- **Limitations:** The season average mixes matches with different line-ups and blurs rotation
  (see [double pivot in the README](../README.en.md#passing-network)). It shows the structure, not
  individual moves.

### PPDA (Passes per Defensive Action)

**Definition:** PPDA = opponent passes ÷ own defensive actions – **both counted in the same zone**,
the front 60% of the pitch from the pressing team's point of view.

- **Opponent passes:** all open-play passes (completed or not, excluding set pieces) that start in
  the opponent's rear 60%.
- **Defensive actions:** tackles (`Duel`/`Tackle`), interceptions, lost ground duels
  (`Dribbled Past`, equivalent to an Opta "challenge") and fouls (`Foul Committed`). Aerial duels
  do not count – PPDA measures pressing on the ground.
- **Reading:** How many passes does a team allow the opponent before it intervenes?
  **Lower = more intense pressing.**
- **Season value = sum of passes ÷ sum of actions**, not the mean of the match values – otherwise
  matches with few actions would be overweighted. On a single match the value can spike when a
  team made hardly any defensive actions high up the pitch (small denominator).
- **Coordinates:** StatsBomb stores every event from the point of view of the team performing it.
  Opponent passes at x < 72 and own actions at x ≥ 48 therefore describe the same area.
- **Limitations:** PPDA depends on the opponent's possession and on the game state; pressures
  without contact with the ball are not included (they have their own metric, pressures).

**Sources:** Colin Trainor (2014), *Defensive Metrics: Measuring the Intensity of a High Press*,
StatsBomb blog (now at Hudl): <https://www.hudl.com/blog/defensive-metrics-measuring-the-intensity-of-a-high-press>;
Wyscout Glossary, *PPDA*: <https://dataglossary.wyscout.com/ppda/>.

### Pressures and counterpressing

- **Pressure** (StatsBomb event): a player closes down the opponent in possession and puts them
  under pressure – regardless of whether the ball is won.
- **Counterpressing** (StatsBomb attribute `counterpress`): a pressure within **5 seconds of losing
  the ball** in open play.

**Source:** StatsBomb Open Data, event specification (Pressure, counterpress).

### Ball recovery and high turnover

- **Ball recovery:** start of an own possession (StatsBomb `possession`) when the ball was
  previously with the opponent and the possession arises **from open play** (`play_pattern`
  Regular Play, From Counter, From Keeper – not after a throw-in, free kick, corner, goal kick or
  kick-off). Location = first own action. Using possessions instead of individual events counts
  every recovery exactly once, whether it came from a tackle, an interception or a loose ball.
- **Goalkeeper actions:** If the goalkeeper performs the first own action (save, claimed cross,
  coming off the line, ball picked up), that is goalkeeping, not pressing. These recoveries (187
  of 1,332) are included in the total but not in the distribution across the pitch – otherwise
  the defensive third would be inflated. Clearances do not create an own possession and are
  therefore never a ball recovery.
- **High turnover:** ball recovery **at most 40 m from the opponent's goal** (distance to the
  centre of the goal). In addition: the share of high turnovers whose possession ends in a shot.

**Source:** Opta / The Analyst, *Possessions and sequences in football* (high turnovers = open-play
recoveries at most 40 m from the opponent's goal):
<https://theanalyst.com/2021/03/possessions-and-sequences-in-football>. The possessions themselves
come from the StatsBomb data (`possession`).

### xG and npxG

- **xG (expected goals):** probability that a shot becomes a goal, from the StatsBomb model
  (`shot_statsbomb_xg`). Among other things the model takes into account location, angle, body
  part, type of assist and the positions of the goalkeeper and defenders (StatsBomb "freeze
  frame"). A player's xG = sum over their shots.
- **npxG:** xG without penalties. A penalty always has a high, fixed xG; who takes it is the team's
  decision – that says little about who creates chances.
- **Reading:** goals − xG shows finishing skill *or* luck; over one season the two are hard to
  separate. xG is more stable than goals and therefore the better measure of goal threat.

**Source:** StatsBomb, *What are Expected Goals (xG)?* (now at Hudl):
<https://www.hudl.com/blog/expected-goals-xg-explained>; event specification of the Open Data.

### xA (expected assists)

- **Definition:** sum of the xG of the shots that come **directly** from the player's pass
  (StatsBomb `pass_assisted_shot_id` → xG of that shot).
- **Why?** Assists depend on whether the teammate scores. xA rates the quality of the chance
  created – a perfect pass that the striker misses still counts.
- **Scope:** set pieces (corners, free kicks) count here, because they create chances too – unlike
  progressive passes, which are about gaining ground in open play.
- **Key pass:** a pass directly followed by a shot.

### Team comparison

- **Same measurement:** for every match all metrics are calculated twice – for Leverkusen and for
  the opponent, with the same functions and thresholds.
- **Season value:** counts as sum ÷ 34 matches; ratios (pass share, pass accuracy, PPDA, values per
  100 opponent passes) as sum ÷ sum.
- **"Matches better":** number of matches in which Leverkusen had the better value (for PPDA the
  lower one). A tie does not count. This shows whether an advantage was consistent or came from a
  few outlier matches.
- **Pass share (possession):** own open-play passes ÷ passes of both teams. This is how a StatsBomb
  article describes it; according to its author, Opta calculates possession the same way.
- **Per 100 opponent passes:** pressures and ball recoveries divided by the opponent's open-play
  passes × 100. A team with a lot of possession has fewer chances to press; absolute numbers would
  put it at a disadvantage.
- **Limitation:** the "opponent" is the average of all teams **in their matches against
  Leverkusen** – not the league average. Teams may have played more defensively against the
  champions than usual.

**Source (possession via pass share):** StatsBomb, *Splitting Possession into Offense/Defense*:
<https://blogarchive.statsbomb.com/articles/soccer/splitting-possession-into-offensedefense/>

### Game state and points value

- **Game state per action:** goals (own shots with outcome "Goal" plus opponent own goals)
  **before** the action, in StatsBomb order (`index`). The scoring shot itself still belongs to the
  old game state.
- **Minutes per game state:** each half runs from kick-off to the last event (including stoppage
  time) and is split at the goals. Total over all matches: 3,310 minutes.
- **Metrics per game state:** the same definitions as in the team comparison, calculated only on
  the actions in that game state. Per 90 refers to the minutes in that game state.
- **Match phases:** 15-minute periods by match clock; "45+" and "90+" are stoppage time (StatsBomb
  keeps counting the minutes there, e.g. 93).
- **Points value of a goal:** points after the goal − points before, as if the match ended at that
  moment (win 3, draw 1, defeat 0). Equaliser +1, goal to take the lead from a draw +2, goal to
  3–0 ± 0, conceded equaliser −2. Unlike comparing "score in the 80th minute vs. final score", the
  points value also shows points rescued when a late goal is conceded and then a late goal is
  scored (e.g. in Dortmund: 0–1 in the 80th, 1–1 in the 96th).
- **Check:** the sum of all points values is 56 = 90 points − 34 starting points (every match
  starts at 0–0 with one point).

### Individual matches

- **xG per match incl. penalties:** because the result also includes penalty goals, the match
  overview compares result and xG including penalties. Season comparisons still use npxG.
- **xG difference:** Leverkusen xG − opponent xG in the same match.
- **xG race:** cumulative xG of both teams over the match; dots = goals (including own goals, which
  have no xG). The match clock restarts the second half at 45:00. So that stoppage time and the
  restart do not overlap, the second half is shifted by the first half's stoppage time; the axis
  still shows the usual minutes.
- **Passing network per match:** as for the season, but for one match's starting XI until
  Leverkusen's first substitution (the minute is in the title) and with lines from 4 passes. With
  early substitutions (e.g. 31st minute in Leipzig, matchday 18) it is based on few passes.
- **Player table:** all Leverkusen players who played, sorted by xG + xA, ties broken by
  progressive actions (progressive passes + progressive carries). The first eight are shown.

### Per-90 profiles

All player values are also given **per 90 minutes** (season total ÷ minutes played × 90), so that
regulars and rotation players can be compared – but only from **900 minutes**, because small
samples produce extreme values. In the profile table the colour shows the **rank within the squad**
for each metric, so that columns of different magnitudes (0.05 npxG vs. 20 pressures) can be
compared. Goalkeepers are excluded there.
