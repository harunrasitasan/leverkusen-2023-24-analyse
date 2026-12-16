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
    """Ablauf von etl.py: alle Schritte werden aufgerufen und ausgegeben (ohne Netz, ohne Dateien)."""
    import pandas as pd

    import etl

    leer = pd.DataFrame({"progressive_ballfuehrungen": [0], "ausreichend_minuten": [True],
                         "pressures": [0], "gegnerpaesse": [1], "defensivaktionen": [1],
                         "xg": [0.0], "xa": [0.0],
                         "player_id": [1], "anzeigename": ["A"], "ist_leverkusen": [True],
                         "match_id": [1], "regel": ["a"], "status": ["OK"], "details": [""]})
    daten = {n: leer for n in ("spiele", "events", "aufstellungen", "saisonminuten", "spielminuten")}
    monkeypatch.setattr(etl.extract, "extrahiere", lambda: daten)
    monkeypatch.setattr(etl.transform, "transformiere", lambda d: d)
    monkeypatch.setattr(etl.dq, "pruefe", lambda d: leer)
    for name in ("progressive_paesse_pro_spieler", "progressive_ballfuehrungen_pro_spieler",
                 "ballfuehrungen_nach_zonen", "ppda_je_spiel", "ppda_gegner_je_spiel",
                 "pressures_nach_zonen", "ballgewinne", "ballgewinne_nach_zonen",
                 "torgefahr_pro_spieler", "spielerprofile", "teamvergleich_je_spiel",
                 "vergleich_nach_spielstand", "tore_nach_spielphase", "tore_mit_punktwert",
                 "spieluebersicht"):
        monkeypatch.setattr(etl.kennzahlen, name, lambda *a: leer)
    monkeypatch.setattr(etl.kennzahlen, "ist_progressiver_pass", lambda e: e["ist_leverkusen"])
    monkeypatch.setattr(etl.kennzahlen, "passnetzwerk", lambda *a: (leer, leer))
    monkeypatch.setattr(etl.kennzahlen, "teamvergleich_saison", lambda *a: pd.DataFrame(
        {"kennzahl": ["npxg"], "spiele_besser": [1]}))
    monkeypatch.setattr(etl, "spielberichte_erstellen", lambda *a: 0)
    monkeypatch.setattr(etl.kennzahlen, "spieluebersicht", lambda *a: pd.DataFrame({"xg_differenz": [0.5]}))
    monkeypatch.setattr(etl.kennzahlen, "schlussphase_kennzahlen", lambda *a: {
        "spaete_tore": 0, "punkte_durch_spaete_tore": 0, "punkte_durch_spaete_gegentore": 0})
    monkeypatch.setattr(etl.kennzahlen, "ballgewinn_kennzahlen",
                        lambda *a: {"ballgewinne": 0, "high_turnovers": 0,
                                    "torwartaktionen": 0})
    for name in ("karte_progressive_paesse", "karte_passnetzwerk", "karte_ballfuehrungen_zonen",
                 "ppda_verlauf", "karte_pressures_zonen", "karte_ballgewinne_zonen",
                 "xg_xa_streuung", "profil_tabelle", "vergleich_gegner",
                 "tore_nach_phase", "spielstand_tabelle", "spieluebersicht_grafik", "titelbild"):
        monkeypatch.setattr(etl.grafiken, name, lambda *a: None)

    monkeypatch.setattr(etl.load, "exporttabellen", lambda d: {"spiele": leer})
    monkeypatch.setattr(etl.load, "speichere", lambda t: {"spiele": 1})

    etl.main()
    ausgabe = capsys.readouterr().out
    for schritt in ("Extract", "Transform", "DQ", "Kennzahlen", "Grafiken", "Load"):
        assert schritt in ausgabe
