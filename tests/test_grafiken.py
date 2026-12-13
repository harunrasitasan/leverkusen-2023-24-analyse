"""Tests für grafiken.py: Datei wird erzeugt, Quelle steht drauf, Zahlenformat ist deutsch."""

import pandas as pd

from analyse import config, grafiken


def test_zahl_de():
    assert grafiken.zahl_de(2262.5) == "2.262"
    assert grafiken.zahl_de(6.355, 2) == "6,36"
    assert grafiken.zahl_de(1234567.891, 1) == "1.234.567,9"


def test_karte_progressive_paesse(tmp_path):
    paesse = pd.DataFrame({"player_id": [1, 1, 2], "x": [30.0, 70.0, 50.0],
                           "y": [40.0, 20.0, 60.0], "end_x": [70.0, 100.0, 90.0],
                           "end_y": [30.0, 30.0, 50.0]})
    spieler = pd.DataFrame({"player_id": [1, 2, 3], "anzeigename": ["A", "B", "C"],
                            "minuten": [1800.0, 1000.0, 100.0],
                            "ausreichend_minuten": [True, True, False],
                            "progressive_paesse": [2, 1, 0],
                            "progressive_paesse_pro_90": [0.1, 0.09, None]})
    pfad = tmp_path / "karte.png"
    fig = grafiken.karte_progressive_paesse(paesse, spieler, pfad)

    assert pfad.exists() and pfad.stat().st_size > 0
    texte = [t.get_text() for t in fig.texts]
    assert any(config.QUELLE in t for t in texte)                 # Quellenpflicht
    alle = " ".join(t.get_text() for ax in fig.axes for t in ax.texts)
    assert "A" in alle and "B" in alle and "C" not in alle.split()  # C unter Mindestminuten
