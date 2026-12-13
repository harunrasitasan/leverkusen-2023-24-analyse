"""Tests für dq.py: Jede Regel bekommt einen sauberen Fall (OK) und einen Fehlerfall."""

import pandas as pd
import pytest

from analyse import config, dq

# --- Hilfsfunktionen für kleine Testdaten ----------------------------------------


def spiele(n=34, mit_team=True):
    heim = config.TEAM if mit_team else "Andere"
    return pd.DataFrame({"match_id": range(n), "home_team": heim, "away_team": "Gegner"})


def events(**spalten):
    """Zwei saubere Events (ein Pass, ein Half End); Spalten lassen sich überschreiben."""
    basis = {
        "id": ["a", "b"], "match_id": [1, 1], "type": ["Pass", "Half End"],
        "team": [config.TEAM, config.TEAM], "period": [1, 1], "minute": [10, 45],
        "second": [0, 0], "player": ["Wirtz", None],
        "x": [60.0, float("nan")], "y": [40.0, float("nan")],
        "end_x": [80.0, float("nan")], "end_y": [30.0, float("nan")],
    }
    basis.update(spalten)
    return pd.DataFrame(basis)


def pos(von, bis, von_p, bis_p, ende="Final Whistle"):
    return {"position": "Center Back", "from": von, "to": bis, "from_period": von_p,
            "to_period": bis_p, "start_reason": "Starting XI", "end_reason": ende}


def status(ergebnis):
    return ergebnis["status"]


# --- Spiele --------------------------------------------------------------------

def test_anzahl_spiele():
    assert status(dq.pruefe_anzahl_spiele(spiele(34))) == "OK"
    assert status(dq.pruefe_anzahl_spiele(spiele(33))) == "FEHLER"


def test_anzahl_spiele_doppelte_match_id():
    doppelt = pd.concat([spiele(34), spiele(1)])
    assert status(dq.pruefe_anzahl_spiele(doppelt)) == "FEHLER"


def test_team_in_allen_spielen():
    assert status(dq.pruefe_team_in_allen_spielen(spiele())) == "OK"
    assert status(dq.pruefe_team_in_allen_spielen(spiele(mit_team=False))) == "FEHLER"


# --- Events --------------------------------------------------------------------

def test_doppelte_events():
    assert status(dq.pruefe_doppelte_events(events())) == "OK"
    assert status(dq.pruefe_doppelte_events(events(id=["a", "a"]))) == "FEHLER"


def test_pflichtfelder():
    assert status(dq.pruefe_pflichtfelder(events())) == "OK"
    ergebnis = dq.pruefe_pflichtfelder(events(team=[config.TEAM, None]))
    assert status(ergebnis) == "FEHLER"
    assert "team: 1" in ergebnis["details"]


def test_spieler_vorhanden():
    # Half End ohne Spieler ist erlaubt …
    assert status(dq.pruefe_spieler_vorhanden(events())) == "OK"
    # … ein Pass ohne Spieler nicht
    assert status(dq.pruefe_spieler_vorhanden(events(player=[None, None]))) == "WARNUNG"


def test_ort_vorhanden():
    assert status(dq.pruefe_ort_vorhanden(events())) == "OK"
    assert status(dq.pruefe_ort_vorhanden(events(x=[float("nan")] * 2))) == "WARNUNG"


@pytest.mark.parametrize("spalte, wert", [("x", 120.5), ("x", -1.0), ("y", 80.1),
                                           ("end_x", 121.0), ("end_y", -0.5)])
def test_koordinaten_ausserhalb(spalte, wert):
    werte = {"x": [60.0, float("nan")], "y": [40.0, float("nan")],
             "end_x": [80.0, float("nan")], "end_y": [30.0, float("nan")]}
    werte[spalte][0] = wert
    assert status(dq.pruefe_koordinaten_im_feld(events(**werte))) == "FEHLER"


def test_koordinaten_auf_der_linie_sind_ok():
    assert status(dq.pruefe_koordinaten_im_feld(events(x=[0.0, 120.0], y=[0.0, 80.0]))) == "OK"


def test_endpunkte():
    assert status(dq.pruefe_endpunkte(events())) == "OK"
    assert status(dq.pruefe_endpunkte(events(end_x=[float("nan")] * 2))) == "FEHLER"


# --- Aufstellungen, Wechsel, Minuten -----------------------------------------------

def spielminuten(startelf_anzahl=11, joker=True):
    """Ein Team: n Startspieler à 90 Min. + optional ein Einwechselspieler."""
    zeilen = [{"match_id": 1, "team": config.TEAM, "player_id": i, "player_name": f"S{i}",
               "minuten": 90.0, "eingesetzt": True, "startelf": True, "platzverweis": False}
              for i in range(startelf_anzahl)]
    if joker:
        zeilen.append({"match_id": 1, "team": config.TEAM, "player_id": 99, "player_name": "Joker",
                       "minuten": 20.0, "eingesetzt": True, "startelf": False,
                       "platzverweis": False})
    return pd.DataFrame(zeilen)


def test_startelf():
    assert status(dq.pruefe_startelf(spielminuten(11))) == "OK"
    assert status(dq.pruefe_startelf(spielminuten(10))) == "FEHLER"


def test_wechsel_konsistent():
    wechsel = pd.DataFrame({"match_id": [1], "type": ["Substitution"],
                            "substitution_replacement_id": [99]})
    assert status(dq.pruefe_wechsel(wechsel, spielminuten())) == "OK"


def test_wechsel_ohne_einwechselspieler_in_aufstellung():
    wechsel = pd.DataFrame({"match_id": [1], "type": ["Substitution"],
                            "substitution_replacement_id": [99]})
    assert status(dq.pruefe_wechsel(wechsel, spielminuten(joker=False))) == "WARNUNG"


def test_einwechselspieler_ohne_wechsel_event():
    keine = pd.DataFrame({"match_id": [], "type": [], "substitution_replacement_id": []})
    assert status(dq.pruefe_wechsel(keine, spielminuten())) == "WARNUNG"


def aufstellung(*positionen):
    return pd.DataFrame([{"match_id": 1, "player_name": "Test", "positions": list(positionen)}])


def test_positionsabschnitte_sauber():
    sauber = aufstellung(pos("00:00", "60:00", 1, 2, ende="Tactical Shift"),
                         pos("60:00", None, 2, None))
    assert status(dq.pruefe_positionsabschnitte(sauber)) == "OK"


def test_positionsabschnitt_ende_vor_beginn():
    verkehrt = aufstellung(pos("45:00", "47:30", 2, 1, ende="Tactical Shift"))
    assert status(dq.pruefe_positionsabschnitte(verkehrt)) == "WARNUNG"


def test_positionsabschnitt_ueberlappt_vorherigen():
    # ausgewechselt bei 45:00 (2. Hz.), dann angeblich wieder rein bei 47:52 (1. Hz.)
    ueberlappt = aufstellung(pos("00:00", "45:00", 1, 2, ende="Substitution - Off (Tactical)"),
                             pos("47:52", None, 1, None))
    assert status(dq.pruefe_positionsabschnitte(ueberlappt)) == "WARNUNG"


def test_positionsabschnitt_nach_platzverweis():
    nach_rot = aufstellung(pos("00:00", "30:00", 1, 1, ende="Foul Committed (Red Card)"),
                           pos("65:00", None, 2, None))
    ergebnis = dq.pruefe_positionsabschnitte(nach_rot)
    assert status(ergebnis) == "WARNUNG"
    assert "Platzverweis" in ergebnis["details"]


def minuten_events(ende_1=45, ende_2=90):
    """Events, die eine Spieldauer festlegen: 1. Hz. bis ende_1, 2. Hz. bis ende_2."""
    return pd.DataFrame({"match_id": [1, 1], "period": [1, 2],
                         "minute": [ende_1, ende_2], "second": [0, 0]})


def test_teamminuten_plausibel():
    # 11 × 90 Min. bei 90 Min. Spieldauer
    assert status(dq.pruefe_teamminuten(spielminuten(joker=False), minuten_events())) == "OK"


def test_teamminuten_zu_viele():
    # 11 × 90 + 20 Min. Joker → mehr als 11 Spieler gleichzeitig
    assert status(dq.pruefe_teamminuten(spielminuten(), minuten_events())) == "WARNUNG"


def test_teamminuten_platzverweis_erlaubt_weniger():
    df = spielminuten(joker=False)
    df.loc[0, ["minuten", "platzverweis"]] = [30.0, True]      # Rot nach 30 Min.
    assert status(dq.pruefe_teamminuten(df, minuten_events())) == "OK"


def test_teamminuten_zu_wenige_ohne_platzverweis():
    df = spielminuten(joker=False)
    df.loc[0, "minuten"] = 30.0                                 # fehlt ohne Grund
    assert status(dq.pruefe_teamminuten(df, minuten_events())) == "WARNUNG"


# --- Gesamtablauf -----------------------------------------------------------------

def test_stoppe_bei_fehler():
    ok = pd.DataFrame({"regel": ["a", "b"], "status": ["OK", "WARNUNG"]})
    dq.stoppe_bei_fehler(ok)                                    # Warnung stoppt nicht
    with pytest.raises(dq.DatenqualitaetsFehler, match="c"):
        dq.stoppe_bei_fehler(pd.DataFrame({"regel": ["c"], "status": ["FEHLER"]}))
