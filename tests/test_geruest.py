"""Smoke-Tests für Etappe 0: Gerüst ist importierbar, Konfiguration ist plausibel."""

import importlib

import pytest

from analyse import config

MODULE = ["config", "extract", "transform", "dq", "kennzahlen", "grafiken", "load"]


@pytest.mark.parametrize("modul", MODULE)
def test_modul_importierbar(modul):
    importlib.import_module(f"analyse.{modul}")


def test_config_datenquelle():
    assert config.COMPETITION_ID == 9
    assert config.SEASON_ID == 281
    assert config.ERWARTETE_SPIELE == 34
    assert "StatsBomb" in config.QUELLE


def test_config_schwellenwerte():
    assert config.MIN_MINUTEN == 900
    # Wyscout: je weiter hinten der Pass startet, desto mehr Raumgewinn nötig
    assert (config.PROGRESSIV_EIGENE_HAELFTE_M
            > config.PROGRESSIV_UEBER_MITTE_M
            > config.PROGRESSIV_GEGNER_HAELFTE_M)
    assert 0 < config.PPDA_ZONE_ANTEIL < 1


def test_etl_laeuft(capsys, monkeypatch):
    import pandas as pd

    import etl
    # Extract durch Fake ersetzen, damit der Test ohne Netz und Cache läuft
    leer = {"spiele": pd.DataFrame(), "events": pd.DataFrame(), "aufstellungen": pd.DataFrame()}
    monkeypatch.setattr(etl.extract, "extrahiere", lambda: leer)
    saison = pd.DataFrame({"ausreichend_minuten": [True]})
    monkeypatch.setattr(etl.transform, "transformiere",
                        lambda d: {**d, "saisonminuten": saison})
    bericht = pd.DataFrame({"regel": ["a"], "status": ["OK"], "details": [""]})
    monkeypatch.setattr(etl.dq, "pruefe", lambda d: bericht)
    events = pd.DataFrame({"ist_leverkusen": [True]})
    monkeypatch.setattr(etl.transform, "transformiere",
                        lambda d: {**d, "saisonminuten": saison, "events": events,
                                   "spiele": pd.DataFrame({"match_id": [1]})})
    monkeypatch.setattr(etl.kennzahlen, "ist_progressiver_pass", lambda e: e["ist_leverkusen"])
    monkeypatch.setattr(etl.kennzahlen, "progressive_paesse_pro_spieler", lambda e, s: pd.DataFrame())
    monkeypatch.setattr(etl.grafiken, "karte_progressive_paesse", lambda *a: None)
    etl.main()
    assert "Extract" in capsys.readouterr().out
