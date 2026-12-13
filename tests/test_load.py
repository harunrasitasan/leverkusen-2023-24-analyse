"""Tests für load.py: Spielplan aus Leverkusen-Sicht, flache Tabellen, verlustfreier Export."""

import sqlite3

import pandas as pd
import pytest

from analyse import config, load


def test_spiele_aus_leverkusen_sicht():
    spiele = pd.DataFrame({
        "match_id": [2, 1, 3], "match_week": [2, 1, 3],
        "match_date": ["2023-08-26", "2023-08-19", "2023-09-02"],
        "home_team": ["Gegner A", config.TEAM, config.TEAM],
        "away_team": [config.TEAM, "Gegner B", "Gegner C"],
        "home_score": [0, 2, 1], "away_score": [3, 2, 0],
    })
    df = load._spiele(spiele)
    assert df["spieltag"].tolist() == [1, 2, 3]                       # sortiert
    assert df["gegner"].tolist() == ["Gegner B", "Gegner A", "Gegner C"]
    assert df["heim"].tolist() == [True, False, True]
    assert df[["tore", "gegentore"]].values.tolist() == [[2, 2], [3, 0], [1, 0]]
    assert df["ergebnis"].tolist() == ["U", "S", "S"]


def test_aktionen_flach_mit_kennzeichen():
    events = pd.DataFrame({
        "id": ["a", "b", "c"], "match_id": 1, "period": 1, "minute": [1, 2, 3], "second": 0,
        "team": [config.TEAM, config.TEAM, "Gegner"], "player_id": [7, 7, 9],
        "player": ["A", "A", "G"], "type": ["Pass", "Duel", "Pass"],
        "x": [70.0, 50.0, 10.0], "y": [40.0, 40.0, 40.0],
        "end_x": [100.0, None, 20.0], "end_y": [40.0, None, 40.0],
        "pass_outcome": None, "pass_type": None, "counterpress": None,
        "shot_statsbomb_xg": None, "shot_outcome": None,
    })
    df = load._aktionen(events)
    assert df["event_id"].tolist() == ["a"]                 # nur Leverkusen, nur Aktionstypen
    assert bool(df.loc[0, "progressiv"]) and df.loc[0, "drittel"] == "Mitteldrittel"


def test_pruefe_flach_erkennt_listen():
    load.pruefe_flach({"ok": pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})})
    with pytest.raises(ValueError, match="location"):
        load.pruefe_flach({"roh": pd.DataFrame({"location": [[1.0, 2.0]]})})


def test_speichere_csv_und_sqlite_verlustfrei(tmp_path):
    tabellen = {
        "spieler": pd.DataFrame({"player_id": [1, 2], "name": ["Wirtz", "Xhaka"],
                                 "minuten": [2528.5, 3033.3], "ausreichend": [True, True]}),
        "zonen": pd.DataFrame({"drittel": ["Mitteldrittel"], "anteil": [0.12]}),
    }
    db = tmp_path / "test.sqlite"
    zeilen = load.speichere(tabellen, tmp_path, db)
    assert zeilen == {"spieler": 2, "zonen": 1}

    csv = pd.read_csv(tmp_path / "spieler.csv")
    pd.testing.assert_frame_equal(csv, tabellen["spieler"])

    with sqlite3.connect(db) as v:
        sql = pd.read_sql("SELECT * FROM spieler", v)
    assert sql["name"].tolist() == ["Wirtz", "Xhaka"]
    assert sql["minuten"].tolist() == [2528.5, 3033.3]


def test_speichere_ersetzt_alten_stand(tmp_path):
    db = tmp_path / "test.sqlite"
    load.speichere({"t": pd.DataFrame({"a": [1, 2, 3]})}, tmp_path, db)
    load.speichere({"t": pd.DataFrame({"a": [9]})}, tmp_path, db)      # zweiter Lauf
    with sqlite3.connect(db) as v:
        assert pd.read_sql("SELECT * FROM t", v)["a"].tolist() == [9]
    assert pd.read_csv(tmp_path / "t.csv")["a"].tolist() == [9]
