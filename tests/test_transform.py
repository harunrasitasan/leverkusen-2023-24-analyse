"""Tests für transform.py: Koordinaten und Spielminuten an kleinen, nachvollziehbaren Beispielen."""

import math

import pandas as pd
import pytest

from analyse import config, transform

# Ein Spiel: 1. Hz. endet bei 47:00, 2. Hz. bei 94:00 (Spieluhr)
# → Spieldauer = 47 + (94 − 45) = 96 Minuten
ENDE = {1: 47 * 60, 2: 94 * 60}


def pos(von, bis, von_p, bis_p, start="Starting XI", ende="Final Whistle", position="Center Back"):
    """Baut einen Positionsabschnitt im StatsBomb-Format."""
    return {"position": position, "from": von, "to": bis, "from_period": von_p,
            "to_period": bis_p, "start_reason": start, "end_reason": ende}


# --- Uhr und Einsatzzeit -------------------------------------------------------

def test_uhr_in_sekunden():
    assert transform.uhr_in_sekunden("00:00") == 0
    assert transform.uhr_in_sekunden("74:36") == 74 * 60 + 36


def test_durchgespielt_inkl_nachspielzeit():
    assert transform.einsatz_sekunden(pos("00:00", None, 1, None), ENDE) == 96 * 60


def test_einwechslung_zweite_halbzeit():
    eingewechselt = pos("70:00", None, 2, None, start="Substitution - On (Tactical)")
    assert transform.einsatz_sekunden(eingewechselt, ENDE) == 24 * 60   # 70:00 bis 94:00


def test_auswechslung_zweite_halbzeit_zaehlt_ganze_erste_halbzeit():
    ausgewechselt = pos("00:00", "60:00", 1, 2, ende="Substitution - Off (Tactical)")
    # 47 Min. 1. Hz. + 15 Min. (45:00 bis 60:00) 2. Hz.
    assert transform.einsatz_sekunden(ausgewechselt, ENDE) == 62 * 60


def test_gelb_rot_in_erster_halbzeit():
    platzverweis = pos("00:00", "30:00", 1, 1, ende="Foul Committed (Second Yellow)")
    assert transform.einsatz_sekunden(platzverweis, ENDE) == 30 * 60


# --- Spielminuten je Spieler ---------------------------------------------------

@pytest.fixture
def beispiel():
    events = pd.DataFrame({"match_id": [1, 1, 1, 1], "period": [1, 1, 2, 2],
                           "minute": [0, 47, 45, 94], "second": [0, 0, 0, 0]})
    aufstellungen = pd.DataFrame([
        # Positionswechsel: zwei Abschnitte, zusammen durchgespielt
        {"match_id": 1, "team": config.TEAM, "player_id": 10, "player_name": "Stamm",
         "positions": [pos("00:00", "74:36", 1, 2, ende="Tactical Shift", position="Left Back"),
                       pos("74:36", None, 2, None, start="Tactical Shift", position="Left Wing")]},
        # Eingewechselt bei 70:00
        {"match_id": 1, "team": config.TEAM, "player_id": 11, "player_name": "Joker",
         "positions": [pos("70:00", None, 2, None, start="Substitution - On (Tactical)")]},
        # Rote Karte bei 30:00
        {"match_id": 1, "team": config.TEAM, "player_id": 12, "player_name": "Rot",
         "positions": [pos("00:00", "30:00", 1, 1, ende="Foul Committed (Red Card)")]},
        # Auf der Bank, kein Einsatz
        {"match_id": 1, "team": config.TEAM, "player_id": 13, "player_name": "Bank",
         "positions": []},
    ])
    return aufstellungen, events


def test_periodenende(beispiel):
    _, events = beispiel
    enden = transform.periodenende(events)
    assert dict(zip(enden["period"], enden["ende_sek"])) == ENDE


def test_spielminuten(beispiel):
    df = transform.spielminuten(*beispiel).set_index("player_name")

    assert df.loc["Stamm", "minuten"] == 96
    assert df.loc["Stamm", "hauptposition"] == "Left Back"     # 74:36 vs. ~21 Min.
    assert df.loc["Joker", "minuten"] == 24
    assert not df.loc["Joker", "startelf"]
    assert df.loc["Rot", "minuten"] == 30
    assert df.loc["Rot", "platzverweis"]
    assert df.loc["Bank", "minuten"] == 0
    assert not df.loc["Bank", "eingesetzt"]


def test_saisonminuten_mindestminuten():
    spiele = pd.DataFrame({
        "match_id": list(range(10)) * 2,
        "team": config.TEAM,
        "player_id": [1] * 10 + [2] * 10,
        "player_name": ["Viel"] * 10 + ["Wenig"] * 10,
        "minuten": [90.0] * 10 + [89.0] * 10,               # 900 vs. 890 Minuten
        "eingesetzt": True, "startelf": True, "hauptposition": "Center Back",
    })
    saison = transform.saisonminuten(spiele).set_index("player_name")
    assert saison.loc["Viel", "ausreichend_minuten"]           # genau 900 reicht
    assert not saison.loc["Wenig", "ausreichend_minuten"]
    assert saison.loc["Viel", "einsaetze"] == 10


# --- Koordinaten ---------------------------------------------------------------

def test_transformiere_events_koordinaten():
    events = pd.DataFrame({
        "type": ["Pass", "Carry", "Pressure"],
        "team": [config.TEAM, config.TEAM, "Gegner"],
        "location": [[10.0, 20.0], [30.0, 40.0], [50.0, 60.0]],
        "pass_end_location": [[70.0, 30.0], float("nan"), float("nan")],
        "carry_end_location": [float("nan"), [35.0, 45.0], float("nan")],
    })
    df = transform.transformiere_events(events)

    assert df[["x", "y"]].values.tolist()[0] == [10.0, 20.0]
    assert df.loc[0, ["end_x", "end_y"]].tolist() == [70.0, 30.0]   # Pass-Ende
    assert df.loc[1, ["end_x", "end_y"]].tolist() == [35.0, 45.0]   # Ballführungs-Ende
    assert math.isnan(df.loc[2, "end_x"])                            # Pressure hat kein Ende
    assert df["ist_leverkusen"].tolist() == [True, True, False]


def test_zeitlich_verkehrter_abschnitt_zaehlt_null():
    # Echter Datenfehler (Union Berlin, match 3895292): Abschnitt endet in einer
    # früheren Periode, als er beginnt → darf keine negative oder doppelte Zeit erzeugen.
    verkehrt = pos("45:00", "47:30", 2, 1, start="Tactical Shift",
                   ende="Foul Committed (Second Yellow)")
    assert transform.einsatz_sekunden(verkehrt, ENDE) == 0


def test_kein_abschnitt_nach_platzverweis():
    # Echtes Muster in den Rohdaten (z. B. Thielmann, Köln): Rot bei 11:50, danach
    # „Tactical Shift“ bis Abpfiff. Es zählen nur die 11:50 Minuten bis zum Platzverweis.
    events = pd.DataFrame({"match_id": [1, 1], "period": [1, 2],
                           "minute": [47, 94], "second": [0, 0]})
    aufstellungen = pd.DataFrame([{
        "match_id": 1, "team": "Gegner", "player_id": 1, "player_name": "Rot",
        "positions": [pos("00:00", "11:50", 1, 1, ende="Foul Committed (Red Card)"),
                      pos("14:51", None, 1, None, start="Tactical Shift")]}])
    df = transform.spielminuten(aufstellungen, events)
    assert df.loc[0, "minuten"] == round((11 * 60 + 50) / 60, 2)
    assert df.loc[0, "platzverweis"]
