"""Tests für kennzahlen.py: progressive Pässe an konstruierten Pässen mit bekannter Distanz.

Trick für einfache Rechnungen: Pässe entlang der Mittelachse (y = 40) verlaufen direkt
auf die Tormitte zu – der Raumgewinn ist dann einfach Δx in Yards × 0,9144.
"""

import math

import pandas as pd
import pytest

from analyse import config, kennzahlen

M = 1 / config.YARD_IN_METER   # 1 Meter in Yards


def pass_event(x, end_x, y=40.0, end_y=40.0, outcome=None, pass_type=None,
               team=config.TEAM, player_id=1, typ="Pass"):
    return {"type": typ, "team": team, "player_id": player_id, "x": x, "y": y,
            "end_x": end_x, "end_y": end_y, "pass_outcome": outcome, "pass_type": pass_type}


def progressiv(*events):
    return kennzahlen.ist_progressiver_pass(pd.DataFrame(list(events))).tolist()


# --- Distanz -------------------------------------------------------------------------

def test_distanz_zum_tor():
    d = kennzahlen.distanz_zum_tor_m(pd.Series([120.0, 110.0]), pd.Series([40.0, 40.0]))
    assert d.tolist() == pytest.approx([0.0, 10 * config.YARD_IN_METER])


# --- Schwellen je Zone (knapp darunter / genau darauf) ------------------------------

def test_eigene_haelfte_30_meter():
    start = 10.0
    assert progressiv(pass_event(start, start + 29.9 * M)) == [False]
    assert progressiv(pass_event(start, start + 30.0 * M)) == [True]


def test_ueber_die_mittellinie_15_meter():
    start = 55.0
    assert progressiv(pass_event(start, start + 14.9 * M)) == [False]
    assert progressiv(pass_event(start, start + 15.0 * M)) == [True]


def test_gegnerische_haelfte_10_meter():
    start = 80.0
    assert progressiv(pass_event(start, start + 9.9 * M)) == [False]
    assert progressiv(pass_event(start, start + 10.0 * M)) == [True]


def test_gleicher_raumgewinn_zaehlt_nur_vorne():
    # 12 m nach vorne: in der gegnerischen Hälfte progressiv, in der eigenen nicht
    assert progressiv(pass_event(20.0, 20.0 + 12 * M), pass_event(80.0, 80.0 + 12 * M)) == [False, True]


def test_rueckpass_ueber_mittellinie_nie_progressiv():
    assert progressiv(pass_event(70.0, 40.0)) == [False]


def test_querpass_nicht_progressiv():
    # Langer Seitenwechsel ohne Raumgewinn Richtung Tor
    assert progressiv(pass_event(70.0, 70.0, y=5.0, end_y=75.0)) == [False]


def test_diagonaler_pass_nutzt_distanz_zur_tormitte():
    # Von der Seitenlinie in die Mitte: Δx klein, aber Distanz zum Tor sinkt stark
    p = pass_event(90.0, 100.0, y=5.0, end_y=40.0)
    gewinn = (math.hypot(30, 35) - 20) * config.YARD_IN_METER    # ≈ 23,9 m
    assert gewinn > 10
    assert progressiv(p) == [True]


# --- Ausschlüsse -----------------------------------------------------------------------

@pytest.mark.parametrize("outcome", ["Incomplete", "Out", "Pass Offside", "Unknown"])
def test_nicht_angekommene_paesse_zaehlen_nicht(outcome):
    assert progressiv(pass_event(80.0, 110.0, outcome=outcome)) == [False]


@pytest.mark.parametrize("pass_type", ["Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off"])
def test_standardsituationen_zaehlen_nicht(pass_type):
    assert progressiv(pass_event(10.0, 80.0, pass_type=pass_type)) == [False]


@pytest.mark.parametrize("pass_type", ["Recovery", "Interception"])
def test_paesse_nach_ballgewinn_zaehlen(pass_type):
    assert progressiv(pass_event(10.0, 80.0, pass_type=pass_type)) == [True]


def test_ballfuehrung_ist_kein_pass():
    assert progressiv(pass_event(10.0, 80.0, typ="Carry")) == [False]


# --- Pro Spieler und pro 90 ----------------------------------------------------------

def test_pro_90_nur_mit_ausreichend_minuten():
    werte = kennzahlen.pro_90(pd.Series([10, 10]), pd.Series([900.0, 450.0]),
                              pd.Series([True, False]))
    assert werte.iloc[0] == 1.0
    assert math.isnan(werte.iloc[1])


def test_progressive_paesse_pro_spieler():
    events = pd.DataFrame([
        pass_event(80.0, 110.0, player_id=1),                    # progressiv
        pass_event(80.0, 110.0, player_id=1),                    # progressiv
        pass_event(80.0, 82.0, player_id=1),                     # angekommen, nicht progressiv
        pass_event(80.0, 110.0, player_id=1, outcome="Out"),      # nicht angekommen
        pass_event(80.0, 110.0, player_id=2),                    # Spieler unter Mindestminuten
        pass_event(80.0, 110.0, player_id=9, team="Gegner"),      # anderes Team
    ])
    saison = pd.DataFrame({"player_id": [1, 2, 3], "player_name": ["A", "B", "C"],
                           "hauptposition": "Center Back", "minuten": [1800.0, 300.0, 1000.0],
                           "ausreichend_minuten": [True, False, True]})
    df = kennzahlen.progressive_paesse_pro_spieler(events, saison).set_index("player_name")

    assert df.loc["A", "paesse_aus_dem_spiel"] == 3
    assert df.loc["A", "progressive_paesse"] == 2
    assert df.loc["A", "anteil_progressiv"] == pytest.approx(0.667, abs=1e-3)
    assert df.loc["A", "progressive_paesse_pro_90"] == 0.1      # 2 / 1800 × 90
    assert df.loc["B", "progressive_paesse"] == 1
    assert math.isnan(df.loc["B", "progressive_paesse_pro_90"])  # zu wenig Minuten
    assert df.loc["C", "progressive_paesse"] == 0                # ohne Pass → 0, nicht NaN
    assert list(df.index)[-1] == "B"                             # ohne Pro-90-Wert ans Ende


# --- Progressive Ballführungen -------------------------------------------------------

def test_progressive_ballfuehrung_gleiche_schwellen_wie_pass():
    carries = pd.DataFrame([pass_event(80.0, 80.0 + 9.9 * M, typ="Carry"),
                            pass_event(80.0, 80.0 + 10.0 * M, typ="Carry"),
                            pass_event(10.0, 10.0 + 29.9 * M, typ="Carry"),
                            pass_event(80.0, 110.0, typ="Pass")])     # Pass ist keine Ballführung
    assert kennzahlen.ist_progressive_ballfuehrung(carries).tolist() == [False, True, False, False]


def test_progressive_ballfuehrungen_pro_spieler():
    events = pd.DataFrame([pass_event(80.0, 100.0, typ="Carry", player_id=1),
                           pass_event(80.0, 82.0, typ="Carry", player_id=1),
                           pass_event(80.0, 100.0, typ="Carry", player_id=9, team="Gegner")])
    saison = pd.DataFrame({"player_id": [1], "player_name": ["A"], "hauptposition": "Wing",
                           "minuten": [900.0], "ausreichend_minuten": [True]})
    df = kennzahlen.progressive_ballfuehrungen_pro_spieler(events, saison)
    assert df.loc[0, ["ballfuehrungen", "progressive_ballfuehrungen"]].tolist() == [2, 1]
    assert df.loc[0, "progressive_ballfuehrungen_pro_90"] == 0.1


# --- Zonen ---------------------------------------------------------------------------

@pytest.mark.parametrize("x, y, drittel, kanal", [
    (10.0, 5.0, "Aufbaudrittel", "Flügel links"),
    (39.9, 18.0, "Aufbaudrittel", "Halbraum links"),     # y = 18 gehört schon zum Halbraum
    (40.0, 40.0, "Mitteldrittel", "Zentrum"),             # x = 40 gehört schon zum Mitteldrittel
    (80.0, 55.0, "Angriffsdrittel", "Halbraum rechts"),
    (120.0, 80.0, "Angriffsdrittel", "Flügel rechts"),
])
def test_zone(x, y, drittel, kanal):
    z = kennzahlen.zone(pd.Series([x]), pd.Series([y]))
    assert (z.loc[0, "drittel"], z.loc[0, "kanal"]) == (drittel, kanal)


def test_ballfuehrungen_nach_zonen_hat_alle_15_zonen():
    events = pd.DataFrame([pass_event(85.0, 105.0, y=10.0, end_y=10.0, typ="Carry"),  # progressiv
                           pass_event(85.0, 86.0, y=10.0, end_y=10.0, typ="Carry"),
                           pass_event(50.0, 51.0, typ="Carry")])
    z = kennzahlen.ballfuehrungen_nach_zonen(events)
    assert len(z) == 15
    fluegel = z[(z["drittel"] == "Angriffsdrittel") & (z["kanal"] == "Flügel links")].iloc[0]
    assert (fluegel["ballfuehrungen"], fluegel["progressive_ballfuehrungen"]) == (2, 1)
    assert fluegel["anteil_an_progressiven"] == 1.0
    assert z["ballfuehrungen"].sum() == 3


# --- Passnetzwerk --------------------------------------------------------------------

def test_startelf_phasen_endet_beim_ersten_wechsel():
    events = pd.DataFrame({"match_id": [1, 1, 1, 1, 2], "index": [1, 2, 3, 4, 1],
                           "team": [config.TEAM] * 5,
                           "type": ["Pass", "Substitution", "Pass", "Substitution", "Pass"]})
    # Spiel 1: nur vor dem ersten Wechsel (index 2); Spiel 2 ohne Wechsel: komplett
    assert kennzahlen.startelf_phasen(events).tolist() == [True, False, False, False, True]


def test_startelf_phasen_ignoriert_gegnerwechsel():
    events = pd.DataFrame({"match_id": [1, 1, 1], "index": [1, 2, 3],
                           "team": [config.TEAM, "Gegner", config.TEAM],
                           "type": ["Pass", "Substitution", "Pass"]})
    assert kennzahlen.startelf_phasen(events).tolist() == [True, True, True]


def test_passnetzwerk():
    def p(von, an, x, y, index, outcome=None):
        return {"match_id": 1, "index": index, "team": config.TEAM, "type": "Pass",
                "player_id": von, "pass_recipient_id": an, "x": x, "y": y,
                "pass_outcome": outcome, "pass_type": None, "ball_receipt_outcome": None}

    events = pd.DataFrame([
        p(1, 2, 20.0, 40.0, 1), p(2, 1, 40.0, 40.0, 2), p(1, 2, 20.0, 40.0, 3),
        p(1, 3, 20.0, 40.0, 4),                          # 3 ist kein Stammspieler
        p(2, 1, 40.0, 40.0, 5, outcome="Incomplete"),     # nicht angekommen
        {"match_id": 1, "index": 6, "team": config.TEAM, "type": "Substitution",
         "player_id": 2, "pass_recipient_id": None, "x": None, "y": None,
         "pass_outcome": None, "pass_type": None, "ball_receipt_outcome": None},
        p(1, 2, 20.0, 40.0, 7),                          # nach dem ersten Wechsel
    ])
    minuten = pd.DataFrame({"team": config.TEAM, "player_id": [1, 2, 3],
                            "startelf": [True, True, False], "minuten": [90.0, 60.0, 30.0]})
    knoten, kanten = kennzahlen.passnetzwerk(events, minuten, min_starts=1)

    assert set(knoten["player_id"]) == {1, 2}
    assert knoten.set_index("player_id").loc[1, "paesse"] == 2      # nur Pässe an Stammspieler
    assert knoten.set_index("player_id").loc[1, "x"] == 20.0
    assert kanten.to_dict("records") == [{"spieler_a": 1, "spieler_b": 2, "paesse": 3}]
