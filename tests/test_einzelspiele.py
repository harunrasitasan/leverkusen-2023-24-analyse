"""Tests für die Auswertung einzelner Spiele: Übersicht, xG-Verlauf, Spieler im Spiel."""

import pandas as pd
import pytest

from analyse import config, kennzahlen

L, G = config.TEAM, "Gegner FC"


def test_spieluebersicht_aus_leverkusen_sicht():
    spiele = pd.DataFrame({"match_id": [2, 1], "match_week": [2, 1],
                           "match_date": ["2023-08-26", "2023-08-19"],
                           "home_team": [G, L], "away_team": [L, "Anderer SV"]})
    zeilen = []
    for mid, (t, g) in {1: ((2, 1.5), (2, 2.0)), 2: ((1, 0.4), (0, 0.9))}.items():
        for seite, (tore, xg) in (("team", t), ("gegner", g)):
            zeilen.append({"match_id": mid, "seite": seite, "tore": tore, "xg": xg, "npxg": xg,
                           "schuesse": 5, "passanteil": 0.6, "ppda": 10.0})
    tore = pd.DataFrame({"match_id": [2, 2, 1], "spaet": [True, True, False],
                         "richtung": [1, -1, 1], "punktwert": [2, -1, 2]})
    df = kennzahlen.spieluebersicht(spiele, pd.DataFrame(zeilen), tore)
    assert df["spieltag"].tolist() == [1, 2]
    assert df["gegner"].tolist() == ["Anderer SV", G] and df["heim"].tolist() == [True, False]
    assert df["ergebnis"].tolist() == ["U", "S"]
    assert df["xg_differenz"].tolist() == pytest.approx([-0.5, -0.5])
    assert df["punkte_spaete_tore"].tolist() == [0, 2]          # nur eigene späte Tore


def _ereignis(index, team, typ, minute, xg=None, tor=False, player="X"):
    return {"match_id": 1, "index": index, "team": team, "type": typ, "minute": minute,
            "second": 30, "period": 1 if minute < 45 else 2, "player": player,
            "shot_statsbomb_xg": xg, "shot_outcome": "Goal" if tor else None}


def test_xg_verlauf_kumuliert_je_team():
    events = pd.DataFrame([
        _ereignis(1, L, "Shot", 10, 0.2),
        _ereignis(2, G, "Shot", 20, 0.5, tor=True),
        _ereignis(3, L, "Pass", 30),
        _ereignis(4, L, "Shot", 60, 0.3, tor=True),
        _ereignis(5, L, "Own Goal For", 80),
    ])
    df = kennzahlen.xg_verlauf(events, 1)
    assert df["team"].tolist() == [L, G, L, L]                     # Pass fehlt
    assert df["zeit"].iloc[0] == pytest.approx(10.5)
    assert df["xg_kumuliert"].tolist() == pytest.approx([0.2, 0.5, 0.5, 0.5])
    assert df["tor"].tolist() == [False, True, True, True]          # Eigentor zählt als Tor
    # 1. Halbzeit endet beim letzten Event der Periode (30:30) → keine Verschiebung nötig
    assert df["zeit_fortlaufend"].tolist() == pytest.approx(df["zeit"].tolist())


def test_xg_verlauf_verschiebt_zweite_halbzeit_um_nachspielzeit():
    events = pd.DataFrame([
        {**_ereignis(1, L, "Pass", 47), "period": 1},             # 1. Halbzeit bis 47:30
        _ereignis(2, L, "Shot", 50, 0.1),                          # 2. Halbzeit, Uhr 50:30
    ])
    df = kennzahlen.xg_verlauf(events, 1)
    assert df["zeit_fortlaufend"].iloc[0] == pytest.approx(50.5 + 2.5)
    assert df.attrs["halbzeit1_ende"] == pytest.approx(47.5)


def test_spieler_im_spiel():
    events = pd.DataFrame([
        {"match_id": 1, "id": "s1", "team": L, "type": "Shot", "player_id": 9,
         "shot_statsbomb_xg": 0.4, "shot_outcome": "Goal", "shot_type": "Open Play",
         "pass_assisted_shot_id": None, "pass_goal_assist": None, "x": 100.0, "y": 40.0,
         "end_x": None, "end_y": None, "pass_outcome": None, "pass_type": None},
        {"match_id": 1, "id": "p1", "team": L, "type": "Pass", "player_id": 10,
         "shot_statsbomb_xg": None, "shot_outcome": None, "shot_type": None,
         "pass_assisted_shot_id": "s1", "pass_goal_assist": True, "x": 50.0, "y": 40.0,
         "end_x": 85.0, "end_y": 40.0, "pass_outcome": None, "pass_type": None},   # progressiv
        {"match_id": 1, "id": "r1", "team": L, "type": "Pressure", "player_id": 10,
         "shot_statsbomb_xg": None, "shot_outcome": None, "shot_type": None,
         "pass_assisted_shot_id": None, "pass_goal_assist": None, "x": 90.0, "y": 40.0,
         "end_x": None, "end_y": None, "pass_outcome": None, "pass_type": None},
    ])
    minuten = pd.DataFrame({"match_id": 1, "team": L, "player_id": [9, 10, 11],
                            "anzeigename": ["Stürmer", "Zehner", "Bank"],
                            "minuten": [90.4, 70.0, 0.0], "startelf": [True, True, False],
                            "eingesetzt": [True, True, False]})
    df = kennzahlen.spieler_im_spiel(events, minuten, 1).set_index("anzeigename")
    assert list(df.index) == ["Zehner", "Stürmer"]    # gleiches xG + xA → mehr progressive Aktionen zuerst; Bank fehlt
    assert (df.loc["Stürmer", "tore"], df.loc["Stürmer", "xg"]) == (1, 0.4)
    assert df.loc["Zehner", "xa"] == pytest.approx(0.4)
    assert (df.loc["Zehner", "progressive_aktionen"], df.loc["Zehner", "pressures"]) == (1, 1)
    assert df.loc["Stürmer", "minuten"] == 90
