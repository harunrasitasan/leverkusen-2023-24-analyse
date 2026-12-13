"""Tests für Torgefahr (xG, npxG, xA) und Spielerprofile pro 90."""

import math

import pandas as pd
import pytest

from analyse import config, kennzahlen


def schuss(id_, spieler, xg, tor=False, elfmeter=False, team=config.TEAM):
    return {"id": id_, "team": team, "type": "Shot", "player_id": spieler,
            "shot_statsbomb_xg": xg, "shot_outcome": "Goal" if tor else "Saved",
            "shot_type": "Penalty" if elfmeter else "Open Play",
            "pass_assisted_shot_id": None, "pass_goal_assist": None}


def vorlage(id_, spieler, schuss_id, assist=False, team=config.TEAM):
    return {"id": id_, "team": team, "type": "Pass", "player_id": spieler,
            "shot_statsbomb_xg": None, "shot_outcome": None, "shot_type": None,
            "pass_assisted_shot_id": schuss_id, "pass_goal_assist": True if assist else None}


@pytest.fixture
def events():
    return pd.DataFrame([
        schuss("s1", 9, 0.30, tor=True),
        schuss("s2", 9, 0.10),
        schuss("s3", 9, 0.78, tor=True, elfmeter=True),      # Elfmeter
        schuss("s4", 10, 0.05),
        vorlage("p1", 10, "s1", assist=True),                # Vorlage zum Tor (xG 0,30)
        vorlage("p2", 10, "s2"),                              # Schlüsselpass (xG 0,10)
        {"id": "p3", "team": config.TEAM, "type": "Pass", "player_id": 10,
         "shot_statsbomb_xg": None, "shot_outcome": None, "shot_type": None,
         "pass_assisted_shot_id": None, "pass_goal_assist": None},   # normaler Pass
        schuss("g1", 99, 0.90, tor=True, team="Gegner"),      # Gegner zählt nicht
    ])


def test_xg_und_npxg(events):
    df = kennzahlen.torgefahr_pro_spieler(events).set_index("player_id")
    assert df.loc[9, "schuesse"] == 3
    assert df.loc[9, "xg"] == pytest.approx(1.18)
    assert df.loc[9, "npxg"] == pytest.approx(0.40)           # ohne den Elfmeter
    assert (df.loc[9, "tore"], df.loc[9, "np_tore"]) == (2, 1)


def test_xa_ist_xg_der_vorbereiteten_schuesse(events):
    df = kennzahlen.torgefahr_pro_spieler(events).set_index("player_id")
    assert df.loc[10, "xa"] == pytest.approx(0.40)            # 0,30 + 0,10
    assert df.loc[10, "schluesselpaesse"] == 2
    assert df.loc[10, "assists"] == 1
    assert df.loc[9, "xa"] == 0                               # Schütze ohne Vorlage
    assert 99 not in df.index


def test_spielerprofile_pro_90(events):
    tg = kennzahlen.torgefahr_pro_spieler(events)
    saison = pd.DataFrame({"player_id": [9, 10, 11], "player_name": ["A", "B", "C"],
                           "anzeigename": ["A", "B", "C"], "hauptposition": "x",
                           "minuten": [900.0, 1800.0, 300.0],
                           "ausreichend_minuten": [True, True, False]})
    prog_p = pd.DataFrame({"player_id": [10], "progressive_paesse": [20]})
    prog_c = pd.DataFrame({"player_id": [9], "progressive_ballfuehrungen": [10]})
    ev = pd.DataFrame({"team": config.TEAM, "type": ["Pressure"] * 3, "player_id": [10, 10, 11]})
    gewinne = pd.DataFrame({"player_id": [10, 11]})

    df = kennzahlen.spielerprofile(saison, tg, prog_p, prog_c, ev, gewinne).set_index("player_name")

    assert df.loc["A", "npxg_p90"] == pytest.approx(0.04)     # 0,40 in 900 Min. → 0,40 / 900 × 90
    assert df.loc["B", "xa_p90"] == pytest.approx(0.02)       # 0,40 in 1800 Min.
    assert df.loc["B", "progressive_paesse_p90"] == 1.0
    assert df.loc["A", "progressive_ballfuehrungen_p90"] == 1.0
    assert df.loc["B", "pressures_p90"] == 0.1
    assert df.loc["C", "pressures"] == 1                       # Saisonwert vorhanden …
    assert math.isnan(df.loc["C", "pressures_p90"])            # … aber kein Pro-90-Wert
    assert df.loc["C", "schuesse"] == 0                        # Spieler ohne Schuss → 0
    assert list(df.index)[0] == "A"                            # sortiert nach npxG + xA pro 90
