"""Tests für extract.py – komplett ohne Netzwerk (statsbombpy wird durch eine Fake-Klasse ersetzt)."""

import pandas as pd
import pytest

from analyse import extract


class FakeSB:
    """Ersatz für statsbombpy.sb: liefert kleine, feste Tabellen und zählt die Aufrufe."""

    def __init__(self):
        self.aufrufe = {"matches": 0, "events": 0, "lineups": 0}

    def matches(self, competition_id, season_id):
        self.aufrufe["matches"] += 1
        return pd.DataFrame({"match_id": [2, 1], "match_date": ["2023-08-26", "2023-08-19"]})

    def events(self, match_id):
        self.aufrufe["events"] += 1
        return pd.DataFrame({"id": [f"e{match_id}"], "type": ["Pass"], "location": [[60.0, 40.0]]})

    def lineups(self, match_id):
        self.aufrufe["lineups"] += 1
        return {
            "Bayer Leverkusen": pd.DataFrame({"player_id": [1], "positions": [[]]}),
            "Gegner": pd.DataFrame({"player_id": [2], "positions": [[]]}),
        }


@pytest.fixture
def fake_sb(monkeypatch):
    fake = FakeSB()
    monkeypatch.setattr(extract, "_sb", lambda: fake)
    return fake


def test_cache_ruft_ladefunktion_nur_einmal_auf(tmp_path):
    aufrufe = []

    def laden():
        aufrufe.append(1)
        return pd.DataFrame({"a": [1, 2]})

    erst = extract.lade_mit_cache("test", laden, tmp_path)
    zweit = extract.lade_mit_cache("test", laden, tmp_path)

    assert len(aufrufe) == 1                     # zweiter Aufruf kommt aus dem Cache
    assert (tmp_path / "test.pkl").exists()
    pd.testing.assert_frame_equal(erst, zweit)


def test_cache_erhaelt_verschachtelte_spalten(tmp_path):
    # Koordinaten sind Listen – sie dürfen im Cache nicht zu Text werden
    df = pd.DataFrame({"location": [[1.0, 2.0]]})
    extract.lade_mit_cache("liste", lambda: df, tmp_path)
    geladen = extract.lade_mit_cache("liste", lambda: None, tmp_path)
    assert geladen.loc[0, "location"] == [1.0, 2.0]


def test_aufstellungen_zusammenfuegen():
    teams = {"A": pd.DataFrame({"player_id": [1, 2]}), "B": pd.DataFrame({"player_id": [3]})}
    df = extract._aufstellungen_zusammenfuegen(teams, match_id=99)
    assert len(df) == 3
    assert df["team"].tolist() == ["A", "A", "B"]
    assert (df["match_id"] == 99).all()


def test_extrahiere_sortiert_und_ergaenzt_match_id(tmp_path, fake_sb):
    daten = extract.extrahiere(tmp_path)

    assert daten["spiele"]["match_id"].tolist() == [1, 2]          # nach Datum sortiert
    assert set(daten["events"]["match_id"]) == {1, 2}
    assert len(daten["aufstellungen"]) == 4                         # 2 Spiele × 2 Teams


def test_extrahiere_zweiter_lauf_ohne_download(tmp_path, fake_sb):
    extract.extrahiere(tmp_path)
    extract.extrahiere(tmp_path)
    assert fake_sb.aufrufe == {"matches": 1, "events": 2, "lineups": 2}
