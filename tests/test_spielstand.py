"""Tests für Spielstand, Minuten je Spielstand, Torphasen und Punktwert von Toren."""

import pandas as pd
import pytest

from analyse import config, kennzahlen

L, G = config.TEAM, "Gegner FC"


def ev(index, team, typ, period, minute, second=0, **extra):
    zeile = {"match_id": 1, "index": index, "team": team, "type": typ, "period": period,
             "minute": minute, "second": second, "shot_outcome": None}
    zeile.update(extra)
    return zeile


@pytest.fixture
def spiel():
    """0:1 (20.), 1:1 (60.), Eigentor zum 2:1 (90.+3); Halbzeiten enden bei 45:00 und 95:00."""
    return pd.DataFrame([
        ev(1, L, "Pass", 1, 0),
        ev(2, G, "Shot", 1, 20, shot_outcome="Goal"),
        ev(3, L, "Pass", 1, 44, 59),
        ev(4, L, "Pass", 1, 45, 0),                        # Halbzeitende 1 = 45:00
        ev(5, L, "Shot", 2, 60, shot_outcome="Goal"),
        ev(6, L, "Shot", 2, 70, shot_outcome="Saved"),       # kein Tor
        ev(7, L, "Own Goal For", 2, 93),
        ev(8, G, "Own Goal Against", 2, 93),                 # Gegenstück – kein zweites Tor
        ev(9, G, "Pass", 2, 95, 0),                          # Halbzeitende 2 = 95:00
    ])


def test_spielstand_vor_und_nach_toren(spiel):
    stand = kennzahlen.spielstand(spiel).tolist()
    assert stand == ["Unentschieden", "Unentschieden",            # Torschuss selbst: alter Stand
                     "Rückstand", "Rückstand", "Rückstand",
                     "Unentschieden", "Unentschieden",
                     "Führung", "Führung"]


def test_minuten_je_spielstand(spiel):
    df = kennzahlen.minuten_je_spielstand(spiel).set_index("spielstand")["minuten"]
    assert df["Unentschieden"] == pytest.approx(20 + (93 - 60))   # 0.–20. und 60.–93.
    assert df["Rückstand"] == pytest.approx((45 - 20) + (60 - 45))  # 20.–45. und 45.–60.
    assert df["Führung"] == pytest.approx(95 - 93)
    assert df.sum() == pytest.approx(45 + 50)                     # beide Halbzeiten komplett


def test_tore_nach_spielphase(spiel):
    df = kennzahlen.tore_nach_spielphase(spiel).set_index("phase")
    assert df.loc["16.–30.", "gegentore"] == 1
    assert df.loc["46.–60.", "tore"] == 0 and df.loc["61.–75.", "tore"] == 1   # Minute 60 → 61.–75.
    assert df.loc["90.+", "tore"] == 1                                         # Eigentor zählt
    assert (df["tore"].sum(), df["gegentore"].sum()) == (2, 1)


def test_punktwert_und_schlussphase(spiel):
    tore = kennzahlen.tore_mit_punktwert(spiel)
    assert tore["stand_nachher"].tolist() == ["0:1", "1:1", "2:1"]
    assert tore["punktwert"].tolist() == [-1, 1, 2]            # 0:1 −1, Ausgleich +1, Siegtor +2
    assert tore["spaet"].tolist() == [False, False, True]
    kz = kennzahlen.schlussphase_kennzahlen(tore)
    assert kz["spaete_tore"] == 1 and kz["punkte_durch_spaete_tore"] == 2
    assert kz["spaete_gegentore"] == 0 and kz["spiele_mit_punkten_durch_spaete_tore"] == 1


def test_punktwert_tor_ohne_einfluss_auf_punkte():
    spiel = pd.DataFrame([ev(i, L, "Shot", 1, 10 + i, shot_outcome="Goal") for i in range(1, 4)])
    assert kennzahlen.tore_mit_punktwert(spiel)["punktwert"].tolist() == [2, 0, 0]   # 1:0, 2:0, 3:0


def test_vergleich_nach_spielstand_teilt_werte_und_minuten():
    from tests.test_vergleich import ev as voll

    def e(index, team, typ, minute, **extra):
        return {**voll(index, team, typ, **extra), "period": 2 if minute >= 45 else 1,
                "minute": minute, "second": 0}

    spiel = pd.DataFrame([
        e(1, L, "Pass", 0, end_x=62.0, end_y=40.0),
        e(2, G, "Pass", 10, possession=2, end_x=35.0, end_y=40.0),
        e(3, L, "Shot", 30, possession=3, shot_type="Open Play", shot_statsbomb_xg=0.4,
          shot_outcome="Goal"),                                     # 1:0 nach 30 Minuten
        e(4, G, "Pass", 40, possession=4, end_x=35.0, end_y=40.0),
        e(5, L, "Pressure", 41, possession=4, possession_team=G),
        e(6, L, "Pass", 45, possession=5, end_x=62.0, end_y=40.0),  # 2. Halbzeit beginnt
        e(7, G, "Pass", 90, possession=6, end_x=35.0, end_y=40.0),  # Ende 90:00
    ])
    df = kennzahlen.vergleich_nach_spielstand(spiel).set_index("spielstand")
    assert df.loc["Unentschieden", "minuten"] == pytest.approx(30)
    assert df.loc["Führung", "minuten"] == pytest.approx(11 + 45)    # Halbzeit 1 endet beim letzten Event (41.)
    assert pd.isna(df.loc["Unentschieden", "ppda"])                  # keine Defensivaktion → kein Wert
    assert df.loc["Unentschieden", "tore"] == 1                       # Tor fällt beim 0:0
    assert df.loc["Unentschieden", "npxg_p90"] == pytest.approx(0.4 / 30 * 90)
    assert df.loc["Führung", "passanteil"] == pytest.approx(0.333)    # 1 eigener, 2 Gegnerpässe
    assert df.loc["Führung", "pressures_je_100"] == pytest.approx(50)  # 1 Pressure / 2 Gegnerpässe
    assert "Rückstand" not in df.index
