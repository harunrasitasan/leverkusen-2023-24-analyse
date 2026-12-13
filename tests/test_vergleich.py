"""Tests für den Teamvergleich Leverkusen gegen die Gegner."""

import pandas as pd
import pytest

from analyse import config, kennzahlen

L, G = config.TEAM, "Gegner FC"


def ev(index, team, typ, x=60.0, possession=1, **extra):
    """Ein Event mit allen Spalten, die die Kennzahlen lesen."""
    zeile = {"match_id": 1, "index": index, "team": team, "type": typ, "x": x, "y": 40.0,
             "end_x": None, "end_y": None, "pass_type": None, "pass_outcome": None,
             "duel_type": None, "shot_type": None, "shot_statsbomb_xg": None,
             "shot_outcome": None, "possession": possession, "possession_team": team,
             "play_pattern": "Regular Play", "player_id": 1, "counterpress": None}
    zeile.update(extra)
    return zeile


@pytest.fixture
def spiel():
    return pd.DataFrame([
        # Besitz 1 – Leverkusen: 3 Pässe (1 progressiv, 1 nicht angekommen), Tor + Elfmeter
        ev(1, L, "Pass", x=50, end_x=80, end_y=40.0),                       # 1 progressiv
        ev(2, L, "Pass", x=60, end_x=62, end_y=40.0),
        ev(3, L, "Pass", x=70, end_x=75, end_y=40.0, pass_outcome="Incomplete"),
        ev(4, L, "Pass", x=0, end_x=60, end_y=40.0, pass_type="Goal Kick"),  # Standard: zählt nicht
        ev(5, L, "Shot", x=108, shot_type="Open Play", shot_statsbomb_xg=0.3, shot_outcome="Goal"),
        ev(6, L, "Shot", x=108, shot_type="Penalty", shot_statsbomb_xg=0.78, shot_outcome="Goal"),
        # Besitz 2 – Gegner: 1 Pass in Leverkusens Pressing-Zone
        ev(7, G, "Pass", x=30, possession=2, end_x=35, end_y=40.0),
        ev(8, L, "Pressure", x=90, possession=2, possession_team=G),
        ev(9, L, "Interception", x=90, possession=2, possession_team=G),
        # Besitz 3 – Leverkusen gewinnt den Ball hoch (≤ 40 m vor dem Tor)
        ev(10, L, "Ball Recovery", x=95, possession=3),
        # Besitz 4 – Gegner: Eigentor für Leverkusen, 1 Pressure des Gegners
        ev(11, G, "Pressure", x=50, possession=4, possession_team=L),
        ev(12, L, "Own Goal For", x=None, possession=4),
    ])


def test_teamwerte_je_spiel(spiel):
    df = kennzahlen.teamvergleich_je_spiel(spiel).set_index("seite")
    lev, geg = df.loc["team"], df.loc["gegner"]
    assert (lev["team_name"], geg["team_name"]) == (L, G)
    assert (lev["paesse_versucht"], lev["paesse_angekommen"]) == (3, 2)   # Abstoß fehlt
    assert lev["passanteil"] == pytest.approx(0.75)                      # 3 von 4 Spielpässen
    assert lev["passquote"] == pytest.approx(0.667)
    assert lev["progressive_paesse"] == 1
    assert lev["npxg"] == pytest.approx(0.3)                             # ohne Elfmeter
    assert lev["tore"] == 3                                              # 2 Schüsse + Eigentor
    assert (lev["gegnerpaesse_zone"], lev["defensivaktionen_zone"], lev["ppda"]) == (1, 1, 1.0)
    assert lev["pressures_je_100"] == pytest.approx(100.0)              # 1 Pressure / 1 Gegnerpass
    assert (lev["ballgewinne"], lev["high_turnovers"]) == (1, 1)
    assert geg["pressures_je_100"] == pytest.approx(100 / 3, abs=0.01)   # 1 Pressure / 3 Pässe


def _je_spiel(werte):
    """Zwei Spiele mit vorgegebenen Werten je Seite (alle übrigen Spalten 1)."""
    zeilen = []
    for match_id, (team, gegner) in enumerate(werte, start=1):
        for seite, w in (("team", team), ("gegner", gegner)):
            zeile = {s: 1 for s, *_ in kennzahlen.VERGLEICH_KENNZAHLEN}
            zeile.update({"paesse_versucht": 1, "paesse_beide": 2, "paesse_angekommen": 1,
                          "gegnerpaesse_zone": 1, "defensivaktionen_zone": 1,
                          "gegnerpaesse": 1, "pressures": 1, "ballgewinne": 1})
            zeile.update(match_id=match_id, seite=seite, **w)
            zeilen.append(zeile)
    return pd.DataFrame(zeilen)


def test_saison_pro_spiel_und_spiele_besser():
    df = _je_spiel([({"schuesse": 20}, {"schuesse": 10}), ({"schuesse": 6}, {"schuesse": 8})])
    zeile = kennzahlen.teamvergleich_saison(df).set_index("kennzahl").loc["schuesse"]
    assert (zeile["team"], zeile["gegner"]) == (13.0, 9.0)
    assert (zeile["spiele_besser"], zeile["spiele"]) == (1, 2)


def test_ppda_saison_summe_durch_summe_und_niedriger_ist_besser():
    df = _je_spiel([
        ({"gegnerpaesse_zone": 30, "defensivaktionen_zone": 10, "ppda": 3.0},
         {"gegnerpaesse_zone": 40, "defensivaktionen_zone": 4, "ppda": 10.0}),
        ({"gegnerpaesse_zone": 10, "defensivaktionen_zone": 1, "ppda": 10.0},
         {"gegnerpaesse_zone": 10, "defensivaktionen_zone": 2, "ppda": 5.0}),
    ])
    zeile = kennzahlen.teamvergleich_saison(df).set_index("kennzahl").loc["ppda"]
    assert zeile["team"] == pytest.approx(40 / 11, abs=0.001)    # nicht (3 + 10) / 2
    assert zeile["spiele_besser"] == 1                           # nur Spiel 1 niedriger
    assert not zeile["hoeher_besser"]


def test_gleichstand_zaehlt_nicht_als_besser():
    df = _je_spiel([({"tore": 1}, {"tore": 1})])
    assert kennzahlen.teamvergleich_saison(df).set_index("kennzahl").loc["tore", "spiele_besser"] == 0
