"""Tests für die Pressing-Kennzahlen: PPDA, Pressures, Gegenpressing, Ballgewinne."""

import math

import pandas as pd
import pytest

from analyse import config, kennzahlen

GEGNER = "Gegner"


def ev(team, typ, x, y=40.0, match_id=1, **extra):
    zeile = {"match_id": match_id, "team": team, "type": typ, "x": x, "y": y,
             "pass_type": None, "duel_type": None, "counterpress": None}
    zeile.update(extra)
    return zeile


# --- PPDA ----------------------------------------------------------------------------

@pytest.mark.parametrize("typ, duel_type, zaehlt", [
    ("Duel", "Tackle", True),
    ("Duel", "Aerial Lost", False),          # Kopfballduelle zählen nicht
    ("Interception", None, True),
    ("Dribbled Past", None, True),           # verlorener Bodenzweikampf
    ("Foul Committed", None, True),
    ("Pressure", None, False),               # Pressure ist keine Defensivaktion im PPDA-Sinn
    ("Clearance", None, False),
])
def test_ppda_defensivaktionen(typ, duel_type, zaehlt):
    df = pd.DataFrame([ev(config.TEAM, typ, 60.0, duel_type=duel_type)])
    assert kennzahlen.ist_ppda_defensivaktion(df).tolist() == [zaehlt]


def test_ppda_zone_gilt_fuer_beide_werte():
    events = pd.DataFrame([
        # Gegnerpässe (Gegnersicht): zählen bei x < 72
        ev(GEGNER, "Pass", 10.0), ev(GEGNER, "Pass", 71.9), ev(GEGNER, "Pass", 72.0),
        ev(GEGNER, "Pass", 30.0, pass_type="Goal Kick"),          # Standard zählt nicht
        ev(GEGNER, "Pass", 30.0, pass_type="Recovery"),           # Spielpass zählt
        # Leverkusen-Aktionen (eigene Sicht): zählen bei x >= 48
        ev(config.TEAM, "Interception", 48.0), ev(config.TEAM, "Foul Committed", 47.9),
    ])
    df = kennzahlen.ppda_je_spiel(events)
    assert df.loc[0, ["gegnerpaesse", "defensivaktionen"]].tolist() == [3, 1]
    assert df.loc[0, "ppda"] == 3.0


def test_ppda_ohne_aktion_ist_nan():
    events = pd.DataFrame([ev(GEGNER, "Pass", 10.0), ev(config.TEAM, "Pass", 60.0)])
    assert math.isnan(kennzahlen.ppda_je_spiel(events).loc[0, "ppda"])


def test_ppda_saison_ist_summe_durch_summe():
    # Spiel 1: 100 / 10 = 10, Spiel 2: 2 / 1 = 2
    spiele = pd.DataFrame({"gegnerpaesse": [100, 2], "defensivaktionen": [10, 1]})
    # Summe durch Summe: 102 / 11 = 9,27 – der Mittelwert der Spiele wäre (10 + 2) / 2 = 6
    assert kennzahlen.ppda_saison(spiele) == round(102 / 11, 2)


# --- Pressures -----------------------------------------------------------------------

def test_pressures_nach_zonen_und_gegenpressing():
    events = pd.DataFrame([
        ev(config.TEAM, "Pressure", 100.0, 40.0, counterpress=True),
        ev(config.TEAM, "Pressure", 100.0, 40.0),
        ev(config.TEAM, "Pressure", 20.0, 5.0),
        ev(GEGNER, "Pressure", 100.0, 40.0, counterpress=True),
    ])
    z = kennzahlen.pressures_nach_zonen(events)
    zentrum = z[(z["drittel"] == "Angriffsdrittel") & (z["kanal"] == "Zentrum")].iloc[0]
    assert (zentrum["pressures"], zentrum["davon_gegenpressing"]) == (2, 1)
    assert z["pressures"].sum() == 3
    assert len(z) == 15

    k = kennzahlen.pressing_kennzahlen(events, None)
    assert k["pressures"] == 3
    assert k["anteil_angriffsdrittel"] == round(2 / 3, 3)
    assert k["anteil_gegenpressing"] == round(1 / 3, 3)


# --- Ballgewinne ---------------------------------------------------------------------

def besitz(possession, team, muster, typ="Pass", x=60.0, y=40.0, index=None, match_id=1):
    return {"match_id": match_id, "index": index if index is not None else possession * 10,
            "possession": possession, "possession_team": team, "play_pattern": muster,
            "team": team, "type": typ, "x": x, "y": y, "player_id": 7}


def test_ballgewinne():
    events = pd.DataFrame([
        besitz(1, GEGNER, "From Kick Off"),
        besitz(2, config.TEAM, "Regular Play", typ="Ball Recovery", x=100.0),   # Ballgewinn, hoch
        {**besitz(2, config.TEAM, "Regular Play", typ="Shot", x=110.0), "index": 21},
        besitz(3, GEGNER, "Regular Play"),
        besitz(4, config.TEAM, "From Throw In", x=70.0),                         # Einwurf: kein Ballgewinn
        besitz(5, config.TEAM, "Regular Play", x=30.0),                          # vorher eigener Besitz
        besitz(6, GEGNER, "Regular Play"),
        {**besitz(7, config.TEAM, "From Keeper", typ="Goal Keeper", x=5.0),      # Ballgewinn, Torwart
         "position": "Goalkeeper"},
        besitz(8, GEGNER, "Regular Play"),
        besitz(9, config.TEAM, "Regular Play", typ="Interception", x=30.0),      # Ballgewinn, tief
    ])
    g = kennzahlen.ballgewinne(events).set_index("possession")

    assert list(g.index) == [2, 7, 9]
    assert g.loc[2, "high_turnover"] and g.loc[2, "mit_schuss"]
    assert g.loc[2, "erstes_event"] == "Ball Recovery"
    assert not g.loc[7, "high_turnover"] and not g.loc[7, "mit_schuss"]
    assert g["torwart"].tolist() == [False, True, False]

    k = kennzahlen.ballgewinn_kennzahlen(g.reset_index(), anzahl_spiele=1)
    assert k["ballgewinne"] == 3 and k["high_turnovers"] == 1
    assert k["anteil_high_turnovers_mit_schuss"] == 1.0
    # Verteilung nur Feldspieler: Torwart-Parade (x=5) zählt nicht
    assert k["torwartaktionen"] == 1 and k["ballgewinne_feldspieler"] == 2
    assert k["anteil_gegnerische_haelfte_feldspieler"] == 0.5
    assert (k["anteil_aufbaudrittel_feldspieler"], k["anteil_angriffsdrittel_feldspieler"]) == (0.5, 0.5)


def test_high_turnover_grenze_40_meter():
    m = 1 / config.YARD_IN_METER
    events = pd.DataFrame([
        besitz(1, GEGNER, "Regular Play"),
        besitz(2, config.TEAM, "Regular Play", x=120 - 40.0 * m),       # genau 40 m
        besitz(3, GEGNER, "Regular Play"),
        besitz(4, config.TEAM, "Regular Play", x=120 - 40.2 * m),       # knapp darüber
    ])
    g = kennzahlen.ballgewinne(events)
    assert g["high_turnover"].tolist() == [True, False]


def test_ballgewinne_nach_zonen():
    g = pd.DataFrame({"x": [100.0, 100.0, 20.0], "y": [40.0, 40.0, 5.0]})
    z = kennzahlen.ballgewinne_nach_zonen(g)
    assert len(z) == 15 and z["ballgewinne"].sum() == 3
    assert z["anteil"].max() == round(2 / 3, 3)


def test_ballgewinne_nach_zonen_ohne_torwart():
    g = pd.DataFrame({"x": [100.0, 5.0, 5.0], "y": [40.0, 40.0, 40.0],
                      "torwart": [False, True, False]})
    z = kennzahlen.ballgewinne_nach_zonen(g)
    assert z["ballgewinne"].sum() == 2          # Torwartaktion zählt nicht
    assert z["anteil"].max() == 0.5


def test_ppda_gegner_je_spiel():
    events = pd.DataFrame([
        ev(config.TEAM, "Pass", 10.0), ev(config.TEAM, "Pass", 20.0),       # Leverkusen-Aufbau
        ev(GEGNER, "Interception", 60.0),                                    # Gegner presst
        ev(GEGNER, "Pass", 10.0), ev(config.TEAM, "Interception", 60.0),
    ])
    df = kennzahlen.ppda_gegner_je_spiel(events)
    assert df.loc[0, "gegner"] == GEGNER
    assert df.loc[0, ["gegnerpaesse", "defensivaktionen", "ppda"]].tolist() == [2, 1, 2.0]
