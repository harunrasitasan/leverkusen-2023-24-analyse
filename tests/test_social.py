"""Tests für die Social-Media-Grafiken: feste Pixelgröße, Quelle und Handle auf jedem Bild,
Überschriften mit den berechneten Zahlen (kleine Testdaten, kein Netz)."""

import matplotlib.pyplot as plt
import pandas as pd
import pytest
import matplotlib.image as mpimg

from analyse import config, social


@pytest.fixture(autouse=True)
def _schliessen():
    yield
    plt.close("all")


def _texte(fig) -> str:
    return " ".join(t.get_text() for t in fig.texts) + " " + " ".join(
        t.get_text() for ax in fig.axes for t in ax.texts)


def _pruefe_bild(fig, pfad, groesse=(1600, 900)):
    hoehe, breite = mpimg.imread(pfad).shape[:2]
    assert (breite, hoehe) == groesse
    texte = _texte(fig)
    assert config.QUELLEN["en"] in texte and social.HANDLE in texte


def _uebersicht():
    return pd.DataFrame({"match_id": [1, 2, 3], "spieltag": [1, 2, 3], "gegner": ["Bayern Munich", "B", "C"],
                         "heim": [True, False, True], "tore": [3, 1, 2], "gegentore": [0, 1, 1],
                         "xg": [1.0, 1.0, 2.0], "xg_gegner": [0.5, 1.2, 0.3],
                         "xg_differenz": [0.5, -0.2, 1.7]})


def test_minute_und_nachspielzeit():
    assert social._minute(17.5) == "18'"
    assert social._minute(89.9) == "90'"
    assert social._minute(94.2) == "90+5'"


def test_bilanz_aus_spielen_gezaehlt():
    b = social._bilanz(_uebersicht())
    assert (b["siege"], b["remis"], b["niederlagen"]) == (2, 1, 0)
    assert (b["tore"], b["gegentore"], b["mehr_xg"]) == (6, 2, 2)
    assert b["xg_diff_je_spiel"] == pytest.approx(2.0 / 3)


def test_thread_saison(tmp_path):
    fig = social.thread_saison(_uebersicht(), tmp_path / "s.png")
    _pruefe_bild(fig, tmp_path / "s.png")
    assert "Unbeaten in 3 matches – more xG in 2 of them" in _texte(fig)
    assert "2-1-0" in _texte(fig) and "+0.67" in _texte(fig)


def test_thread_spaete_tore(tmp_path):
    tore = pd.DataFrame({"match_id": [1, 1, 2, 2], "period": [2, 2, 2, 2], "minute": [85, 92, 93, 91],
                         "richtung": [1, 1, 1, -1], "punktwert": [0, 0, 2, -2],
                         "spaet": [True, True, True, True]})
    spiele = _uebersicht()[["match_id", "spieltag", "gegner", "heim", "tore", "gegentore"]]
    fig = social.thread_spaete_tore(tore, spiele, tmp_path / "t.png")
    _pruefe_bild(fig, tmp_path / "t.png")
    texte = _texte(fig)
    assert "3 goals from the 80th minute on – worth 2 points" in texte
    assert "2 of them in stoppage time, 1 conceded there" in texte      # Gegentor zählt mit
    assert "+2 pts" in texte


def test_thread_aufbau(tmp_path):
    aktionen = pd.DataFrame({
        "spieler": ["Alejandro Grimaldo García"] * 3 + ["Jeremie Frimpong"] * 2 + ["Andere"],
        "typ": ["Pass", "Pass", "Carry", "Carry", "Pass", "Pass"],
        "progressiv": [True, True, True, True, True, True],
        "x": [50] * 6, "y": [10, 10, 10, 70, 70, 40], "end_x": [80] * 6, "end_y": [10, 10, 10, 70, 70, 40]})
    fig = social.thread_aufbau(aktionen, "Grimaldo", "Frimpong", tmp_path / "a.png")
    _pruefe_bild(fig, tmp_path / "a.png")
    texte = _texte(fig)
    assert "Grimaldo's progressive passes (red), Frimpong's progressive carries (grey)" in texte
    assert "but only 1 progressive carries" in texte and "but only 1 progressive passes" in texte
    assert [t.get_text() for t in fig.texts if t.get_text() in {"2", "1"}] == ["2", "1"]


def test_thread_pressing(tmp_path):
    vergleich = pd.DataFrame({"kennzahl": ["pressures_je_100", "ballgewinne_je_100", "ppda"],
                              "team": [35.26, 9.81, 13.79], "gegner": [29.05, 4.945, 17.51]})
    spiele = pd.DataFrame({"seite": ["team", "gegner", "team"], "pressures": [100, 3000, 50]})
    fig = social.thread_pressing(vergleich, spiele, tmp_path / "p.png")
    _pruefe_bild(fig, tmp_path / "p.png")
    texte = _texte(fig)
    assert "(3,000 vs 150 pressures)" in texte
    assert {"35.3", "29.1", "9.8", "4.9", "13.8", "17.5"} <= set(texte.split())


def test_thread_spiel(tmp_path):
    spiel = _uebersicht().iloc[0].copy()
    werte = pd.DataFrame({"seite": ["team", "gegner"], "team_name": [config.TEAM, "Bayern Munich"],
                          "passanteil": [0.382, 0.618], "schuesse": [14, 9], "xg": [1.03, 0.62]})
    verlauf = pd.DataFrame({"team": [config.TEAM, "Bayern Munich", config.TEAM], "player_id": [7, 8, 9],
                            "zeit": [17.5, 50.0, 94.2], "zeit_fortlaufend": [17.5, 52.0, 96.0],
                            "player": ["Alejandro Grimaldo García", "B", "C"], "xg": [0.4, 0.1, 0.3],
                            "tor": [True, False, True], "xg_kumuliert": [0.4, 0.1, 0.7]})
    fig = social.thread_spiel(spiel, verlauf, werte, {7: "Álex Grimaldo"}, tmp_path / "b.png")
    _pruefe_bild(fig, tmp_path / "b.png")
    texte = _texte(fig)
    assert "3:0 against Bayern Munich with only 38% of the passes" in texte
    assert "Grimaldo 18'" in texte and "C 90+5'" in texte        # ohne Anzeigename: StatsBomb-Name


def test_social_preview(tmp_path):
    fig = social.social_preview(_uebersicht(), tmp_path / "v.png")
    assert mpimg.imread(tmp_path / "v.png").shape[:2] == (640, 1280)
    assert config.QUELLEN["en"] in _texte(fig) and "2-1-0" in _texte(fig)
    # Alle Texte halten mindestens 40 px Abstand zum Rand
    renderer = fig.canvas.get_renderer()
    for t in fig.texts:
        box = t.get_window_extent(renderer)
        assert box.x0 >= 40 and box.y0 >= 40 and box.x1 <= 1240 and box.y1 <= 600, t.get_text()


def test_lange_ueberschrift_wird_eingepasst():
    fig = social._figur("Eine sehr lange Überschrift " * 4, "Unterzeile")
    titel = fig.texts[0]
    assert titel.get_fontsize() < 36
    assert titel.get_window_extent(fig.canvas.get_renderer()).x1 <= 0.96 * fig.bbox.width
