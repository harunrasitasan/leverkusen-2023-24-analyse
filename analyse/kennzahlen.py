"""Kennzahlen: fachlich definierte Messgrößen für Spielaufbau, Pressing und Spieler.

Jede Kennzahl ist im Docstring definiert (Was wird gezählt? Welche Schwellen? Quelle?)
und im README erklärt.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from analyse import config

# Mittelpunkt des gegnerischen Tores im StatsBomb-System (Yards).
# In den Event-Daten spielt jedes Team immer von links nach rechts → Tor bei x = 120.
TOR_X = config.FELD_LAENGE
TOR_Y = config.FELD_BREITE / 2
MITTELLINIE_X = config.FELD_LAENGE / 2


# --- Progressive Pässe -------------------------------------------------------------

def distanz_zum_tor_m(x: pd.Series, y: pd.Series) -> pd.Series:
    """Luftlinie vom Punkt (x, y) zur Tormitte in Metern (StatsBomb-Yards × 0,9144)."""
    return np.hypot(TOR_X - x, TOR_Y - y) * config.YARD_IN_METER


def ist_pass_aus_dem_spiel_angekommen(events: pd.DataFrame) -> pd.Series:
    """True für angekommene Pässe aus dem laufenden Spiel.

    - Pass: ``type == "Pass"``
    - angekommen: StatsBomb lässt ``pass_outcome`` bei erfolgreichen Pässen leer;
      jeder Eintrag (Incomplete, Out, Pass Offside, Unknown, Injury Clearance) heißt
      „nicht angekommen“.
    - aus dem Spiel: ``pass_type`` ist keine Standardsituation
      (Ecke, Freistoß, Einwurf, Abstoß, Anstoß – siehe config.AUSGESCHLOSSENE_PASSTYPEN).
      Pässe nach Ballgewinn (``Recovery``/``Interception``) zählen als Spielpässe.
    """
    return ((events["type"] == "Pass")
            & events["pass_outcome"].isna()
            & ~events["pass_type"].isin(config.AUSGESCHLOSSENE_PASSTYPEN))


def ist_progressiver_pass(events: pd.DataFrame) -> pd.Series:
    """True für progressive Pässe nach der Wyscout-Definition.

    Definition (Wyscout Glossary, „Progressive pass“): Ein Pass ist progressiv, wenn er
    den Ball dem gegnerischen Tor um mindestens folgende Distanz näher bringt:

    ==========================================  ===========
    Start und Ende                               Raumgewinn
    ==========================================  ===========
    beide in der eigenen Hälfte                  ≥ 30 m
    Start eigene, Ende gegnerische Hälfte        ≥ 15 m
    beide in der gegnerischen Hälfte             ≥ 10 m
    ==========================================  ===========

    Raumgewinn = Distanz(Start, Tormitte) − Distanz(Ende, Tormitte), in Metern.
    Die Schwelle sinkt nach vorne, weil Raum nahe am gegnerischen Tor knapper und
    wertvoller ist. Ein Pass zurück über die Mittellinie ist nie progressiv.

    Projekt-Festlegungen:
    - Bezugspunkt für „näher zum Tor“ ist die Tormitte (Wyscout nennt keinen Bezugspunkt).
    - Abweichend von Wyscout (zählt auch versuchte Pässe) zählen nur angekommene Pässe
      aus dem laufenden Spiel (siehe :func:`ist_pass_aus_dem_spiel_angekommen`).
    """
    gewinn = distanz_zum_tor_m(events["x"], events["y"]) - distanz_zum_tor_m(events["end_x"], events["end_y"])
    start_eigene = events["x"] < MITTELLINIE_X
    ende_eigene = events["end_x"] < MITTELLINIE_X

    schwelle = pd.Series(np.nan, index=events.index)          # NaN = nie progressiv
    schwelle[start_eigene & ende_eigene] = config.PROGRESSIV_EIGENE_HAELFTE_M
    schwelle[start_eigene & ~ende_eigene] = config.PROGRESSIV_UEBER_MITTE_M
    schwelle[~start_eigene & ~ende_eigene] = config.PROGRESSIV_GEGNER_HAELFTE_M

    # Winzige Toleranz gegen Rundungsfehler der Gleitkommarechnung genau an der Schwelle
    return ist_pass_aus_dem_spiel_angekommen(events) & (gewinn >= schwelle - 1e-9)


def pro_90(anzahl: pd.Series, minuten: pd.Series, ausreichend: pd.Series) -> pd.Series:
    """Wert pro 90 Minuten = Anzahl / Minuten × 90.

    Nur für Spieler mit ausreichend Einsatzzeit (config.MIN_MINUTEN); sonst NaN,
    damit Kurzeinsätze keine extremen Ausreißer erzeugen.
    """
    return (anzahl / minuten * 90).where(ausreichend)


def progressive_paesse_pro_spieler(events: pd.DataFrame, saisonminuten: pd.DataFrame,
                                   team: str = config.TEAM) -> pd.DataFrame:
    """Progressive Pässe je Spieler eines Teams über die Saison.

    Spalten: player_id, player_name, anzeigename, hauptposition, minuten, ausreichend_minuten,
    paesse_aus_dem_spiel (angekommen), progressive_paesse, anteil_progressiv
    (progressive / angekommene Spielpässe), progressive_paesse_pro_90.
    Sortiert nach progressive_paesse_pro_90 (Spieler unter Mindestminuten am Ende).
    """
    team_events = events[events["team"] == team]
    spielpass = ist_pass_aus_dem_spiel_angekommen(team_events)
    progressiv = ist_progressiver_pass(team_events)

    zaehlung = (team_events.assign(spielpass=spielpass, progressiv=progressiv)
                .groupby("player_id")
                .agg(paesse_aus_dem_spiel=("spielpass", "sum"),
                     progressive_paesse=("progressiv", "sum")))

    df = saisonminuten.merge(zaehlung, on="player_id", how="left")
    if "anzeigename" not in df.columns:
        df["anzeigename"] = df["player_name"]
    df[["paesse_aus_dem_spiel", "progressive_paesse"]] = (
        df[["paesse_aus_dem_spiel", "progressive_paesse"]].fillna(0).astype(int))
    df["anteil_progressiv"] = (df["progressive_paesse"]
                               / df["paesse_aus_dem_spiel"].replace(0, np.nan)).round(3)
    df["progressive_paesse_pro_90"] = pro_90(df["progressive_paesse"], df["minuten"],
                                             df["ausreichend_minuten"]).round(2)
    spalten = ["player_id", "player_name", "anzeigename", "hauptposition", "minuten", "ausreichend_minuten",
               "paesse_aus_dem_spiel", "progressive_paesse", "anteil_progressiv",
               "progressive_paesse_pro_90"]
    return (df[spalten].sort_values("progressive_paesse_pro_90", ascending=False, na_position="last")
            .reset_index(drop=True))
