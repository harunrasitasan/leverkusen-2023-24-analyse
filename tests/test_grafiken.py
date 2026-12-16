"""Tests für grafiken.py: Datei wird erzeugt, Quelle steht drauf, Zahlenformat ist deutsch;
englische Fassung (docs/en/) mit englischen Fachbegriffen und englischem Zahlenformat."""

import pandas as pd
import pytest

from analyse import config, grafiken, kennzahlen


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


def _quelle_auf(fig):
    return any(config.QUELLE in t.get_text() for t in fig.texts)


def test_karte_passnetzwerk(tmp_path):
    knoten = pd.DataFrame({"player_id": [1, 2, 3], "x": [20.0, 60.0, 60.5],
                           "y": [40.0, 40.0, 40.5], "paesse": [100, 300, 200]})
    kanten = pd.DataFrame({"spieler_a": [1, 2], "spieler_b": [2, 3], "paesse": [150, 50]})
    namen = pd.Series({1: "Max Muster", 2: "Erik Beispiel", 3: "Tom Test"})
    pfad = tmp_path / "netz.png"
    fig = grafiken.karte_passnetzwerk(knoten, kanten, namen, pfad, min_paesse=100)

    assert pfad.exists() and _quelle_auf(fig)
    beschriftungen = [t.get_text() for t in fig.axes[0].texts]
    assert {"Muster", "Beispiel", "Test"} <= set(beschriftungen)
    # Fast deckungsgleiche Spieler (2 und 3) bekommen getrennte Beschriftungsorte
    orte = {t.get_text(): t.get_position() for t in fig.axes[0].texts}
    assert orte["Beispiel"] != orte["Test"]


def test_karte_ballfuehrungen_zonen(tmp_path):
    from analyse import kennzahlen
    leer = kennzahlen.ballfuehrungen_nach_zonen(pd.DataFrame(
        {"team": [config.TEAM], "type": ["Carry"], "x": [85.0], "y": [10.0],
         "end_x": [105.0], "end_y": [10.0]}))
    pfad = tmp_path / "zonen.png"
    fig = grafiken.karte_ballfuehrungen_zonen(leer, pfad)
    assert pfad.exists() and _quelle_auf(fig)
    zonen_texte = [t.get_text() for t in fig.axes[0].texts if "%" in t.get_text()]
    assert len(zonen_texte) == 15                         # jede Zone ist beschriftet


def test_pressing_grafiken(tmp_path):
    from analyse import kennzahlen
    events = pd.DataFrame({"team": config.TEAM, "type": "Pressure", "x": [100.0, 20.0],
                           "y": [40.0, 5.0], "counterpress": [True, None]})
    fig = grafiken.karte_pressures_zonen(kennzahlen.pressures_nach_zonen(events), tmp_path / "p.png")
    assert (tmp_path / "p.png").exists() and _quelle_auf(fig)

    gewinne = pd.DataFrame({"x": [100.0, 20.0], "y": [40.0, 5.0]})
    kz = {"ballgewinne": 2, "ballgewinne_feldspieler": 2, "torwartaktionen": 0,
          "high_turnovers": 1, "high_turnovers_mit_schuss": 1}
    fig = grafiken.karte_ballgewinne_zonen(kennzahlen.ballgewinne_nach_zonen(gewinne), kz,
                                           tmp_path / "b.png")
    assert (tmp_path / "b.png").exists() and _quelle_auf(fig)
    assert any("40 m" in t.get_text() for t in fig.axes[0].texts)


def test_ppda_verlauf_markiert_ausreisser(tmp_path):
    spiele = pd.DataFrame({"match_id": [1, 2], "match_week": [1, 2], "home_team": "A",
                           "away_team": "B", "home_score": 1, "away_score": 0})
    team = pd.DataFrame({"match_id": [1, 2], "gegnerpaesse": [100, 500],
                         "defensivaktionen": [10, 10], "ppda": [10.0, 50.0]})
    fig = grafiken.ppda_verlauf(team, team, spiele, tmp_path / "v.png", y_max=35)
    assert (tmp_path / "v.png").exists() and _quelle_auf(fig)
    assert "50,0" in [t.get_text() for t in fig.axes[0].texts]      # gekappter Wert beschriftet


def _profile():
    return pd.DataFrame({
        "anzeigename": ["Anna Sturm", "Ben Mitte", "Carl Abwehr", "Tim Tor", "Kurz Einsatz"],
        "hauptposition": ["Center Forward", "Center Midfield", "Center Back", "Goalkeeper", "Wing"],
        "minuten": [1800.0, 2000.0, 2500.0, 3000.0, 200.0],
        "ausreichend_minuten": [True, True, True, True, False],
        "npxg_p90": [0.6, 0.2, 0.05, 0.0, None], "xa_p90": [0.1, 0.3, 0.02, 0.0, None],
        "npxg_plus_xa_p90": [0.7, 0.5, 0.07, 0.0, None],
        "schluesselpaesse_p90": [1.0, 2.5, 0.2, 0.0, None],
        "progressive_paesse_p90": [1.0, 5.0, 4.0, 1.5, None],
        "progressive_ballfuehrungen_p90": [2.0, 3.0, 1.0, 0.0, None],
        "pressures_p90": [12.0, 20.0, 8.0, 0.1, None],
        "ballgewinne_p90": [0.8, 2.0, 4.5, 5.0, None],
    })


def test_xg_xa_streuung(tmp_path):
    fig = grafiken.xg_xa_streuung(_profile(), tmp_path / "s.png", min_beschriftung=0.15)
    assert (tmp_path / "s.png").exists() and _quelle_auf(fig)
    texte = " ".join(t.get_text() for t in fig.axes[0].texts)
    assert "Sturm 0,70" in texte and "Mitte 0,50" in texte
    assert "Abwehr" not in texte and "Einsatz" not in texte    # unter Schwelle / zu wenig Minuten


def test_profil_tabelle_ohne_torhueter_und_kurzeinsaetze(tmp_path):
    fig = grafiken.profil_tabelle(_profile(), tmp_path / "t.png")
    assert (tmp_path / "t.png").exists() and _quelle_auf(fig)
    namen = [t.get_text() for t in fig.axes[0].texts]
    assert {"Anna Sturm", "Ben Mitte", "Carl Abwehr"} <= set(namen)
    assert "Tim Tor" not in namen and "Kurz Einsatz" not in namen


def test_vergleich_gegner(tmp_path):
    saison = pd.DataFrame({
        "kennzahl": ["passanteil", "npxg", "ppda"],
        "bezeichnung": ["Passanteil", "npxG", "PPDA"],
        "team": [0.627, 1.95, 13.8], "gegner": [0.373, 0.82, 17.5],
        "hoeher_besser": [True, True, False], "spiele_besser": [28, 27, 23], "spiele": 34})
    fig = grafiken.vergleich_gegner(saison, tmp_path / "v.png")
    assert (tmp_path / "v.png").exists() and _quelle_auf(fig)
    texte = [t.get_text() for t in fig.axes[0].texts]
    assert {"63 %", "37 %", "1,95", "0,82", "13,8", "17,5"} <= set(texte)
    assert "23 von 34" in texte


def test_tore_nach_phase(tmp_path):
    phasen = pd.DataFrame({"phase": ["1.–15.", "16.–30.", "31.–45.", "45.+",
                                     "46.–60.", "61.–75.", "76.–90.", "90.+"],
                           "tore": [1, 2, 3, 0, 4, 5, 6, 7], "gegentore": [1, 0, 0, 0, 1, 0, 2, 0]})
    schluss = {"spaete_tore": 9, "spaete_gegentore": 1, "punkte_durch_spaete_tore": 4,
               "punkte_durch_spaete_gegentore": -1, "spiele_mit_punkten_durch_spaete_tore": 2}
    fig = grafiken.tore_nach_phase(phasen, schluss, tmp_path / "p.png")
    assert (tmp_path / "p.png").exists() and _quelle_auf(fig)
    texte = " ".join(t.get_text() for t in fig.axes[0].texts)
    assert "+4 Punkte in 2 Spielen" in texte and "kosteten 1 Punkte" in texte
    assert "7 Tore in der Nachspielzeit" in " ".join(t.get_text() for t in fig.texts)


def test_spielstand_tabelle(tmp_path):
    stand = pd.DataFrame({"spielstand": ["Führung", "Unentschieden", "Rückstand"],
                          "minuten": [1700.0, 1300.0, 300.0], "anteil_minuten": [0.52, 0.39, 0.09],
                          "passanteil": [0.6, 0.65, 0.65], "passquote": [0.89, 0.88, 0.84],
                          "progressive_paesse_p90": [40, 48, 49], "schuesse_p90": [15, 17, 21],
                          "npxg_p90": [1.8, 1.7, 2.1], "npxg_gegner_p90": [0.7, 0.8, 0.9],
                          "ppda": [15.9, 12.6, 9.5], "pressures_je_100": [34, 36, 40],
                          "ballgewinne_je_100": [9, 10, 11], "tore": [44, 35, 10],
                          "gegentore": [14, 9, 1]})
    fig = grafiken.spielstand_tabelle(stand, tmp_path / "s.png")
    assert (tmp_path / "s.png").exists() and _quelle_auf(fig)
    texte = [t.get_text() for t in fig.axes[0].texts]
    assert {"44 : 14", "10 : 1", "9,5", "60 %"} <= set(texte)
    assert "1.700 Min. (52 %)" in texte


def _uebersicht():
    return pd.DataFrame({"match_id": [1, 2], "spieltag": [1, 2], "datum": ["2023-08-19", "2023-08-26"],
                         "gegner": ["Bayern Munich", "Anderer SV"], "heim": [True, False],
                         "tore": [3, 1], "gegentore": [0, 1], "xg": [1.03, 1.2],
                         "xg_gegner": [0.62, 1.8], "xg_differenz": [0.41, -0.6]})


def test_spieluebersicht_grafik(tmp_path):
    fig = grafiken.spieluebersicht_grafik(_uebersicht(), tmp_path / "u.png")
    assert (tmp_path / "u.png").exists() and _quelle_auf(fig)
    texte = [t.get_text() for t in fig.axes[0].texts]
    assert " 1.  Bayern München (H)" in texte and "+0,41" in texte and "-0,60" in texte
    assert "1-mal mit weniger xG" in " ".join(t.get_text() for t in fig.texts)


def test_titelbild(tmp_path):
    fig = grafiken.titelbild(_uebersicht(), tmp_path / "t.png")
    assert (tmp_path / "t.png").exists() and _quelle_auf(fig)
    texte = " ".join(t.get_text() for t in fig.texts)
    # Bilanz und Tore aus den Spielen gezählt: 3:0 Sieg, 1:1 Remis
    assert "1 · 1 · 0" in texte and "4:1" in texte
    assert "2,2 : 2,4" in texte and "+-" not in texte      # negative Differenz ohne „+“


def test_titelbild_markiert_spiele_nahe_null(tmp_path):
    spiele = _uebersicht().assign(xg_differenz=[0.01, -0.6])
    fig = grafiken.titelbild(spiele, tmp_path / "t.png")
    werte = [t.get_text() for t in fig.axes[0].texts]
    assert "+0,01" in werte and "-0,60" not in werte       # nur der Balken nahe 0


def test_kaufmaennisch_runden():
    assert grafiken._kaufmaennisch(72.64999999999999) == 72.7      # Summe der Spielwerte
    assert grafiken._kaufmaennisch(27.82) == 27.8


def _spielbericht_daten():
    spiel = _uebersicht().iloc[0]
    werte = pd.DataFrame({"seite": ["team", "gegner"], "team_name": [config.TEAM, "Bayern Munich"],
                          **{s: [1.0, 2.0] for s, _, _ in grafiken.SPIELBERICHT_KENNZAHLEN}})
    werte.loc[0, "xg"], werte.loc[1, "xg"] = 1.03, 0.62
    verlauf = pd.DataFrame({"team": [config.TEAM, "Bayern Munich"], "player_id": [7, 8],
                            "zeit": [17.5, 50.0], "zeit_fortlaufend": [17.5, 52.0], "period": [1, 2],
                            "player": ["A", "B"], "xg": [0.4, 0.1], "tor": [True, False],
                            "xg_kumuliert": [0.4, 0.1]})
    verlauf.attrs = {"halbzeit1_ende": 47.0, "spielende": 97.0}
    knoten = pd.DataFrame({"player_id": [7, 9], "x": [50.0, 70.0], "y": [40.0, 30.0], "paesse": [20, 10]})
    kanten = pd.DataFrame({"spieler_a": [7], "spieler_b": [9], "paesse": [6]})
    namen = pd.Series({7: "Josip Stanišić", 9: "Florian Wirtz"})
    spieler = pd.DataFrame({"anzeigename": ["Josip Stanišić"], "minuten": [98], "schuesse": [1],
                            "tore": [1], "xg": [0.4], "xa": [0.0], "progressive_aktionen": [4],
                            "pressures": [26]})
    return spiel, werte, verlauf, knoten, kanten, namen, spieler


def _alle_texte(fig):
    return " ".join(t.get_text() for ax in fig.axes for t in ax.texts) + \
        " ".join(t.get_text() for t in fig.texts)


def test_spielbericht(tmp_path):
    fig = grafiken.spielbericht(*_spielbericht_daten(), tmp_path / "b.png")
    assert (tmp_path / "b.png").exists() and _quelle_auf(fig)
    alle = " ".join(t.get_text() for ax in fig.axes for t in ax.texts) + \
        " ".join(t.get_text() for t in fig.texts)
    assert "Bayer Leverkusen 3:0 Bayern München" in alle and "19.08.2023" in alle
    assert "Leverkusen 1,03 xG" in alle and "Stanišić 18." in alle


# --- Englische Fassung -----------------------------------------------------------------

def test_sprache_standard_deutsch_und_kontext_setzt_zurueck():
    assert grafiken.aktive_sprache() == "de"
    with grafiken.in_sprache("en"):
        assert grafiken.aktive_sprache() == "en"
        assert grafiken.tx("Tore", "Goals") == "Goals"
    assert grafiken.aktive_sprache() == "de"
    assert grafiken.tx("Tore", "Goals") == "Tore"


def test_unbekannte_sprache_abgelehnt():
    with pytest.raises(ValueError):
        grafiken.setze_sprache("fr")
    with pytest.raises(ValueError):
        config.docs_dir("fr")


def test_docs_dir_je_sprache():
    assert config.docs_dir("de") == config.DOCS_DIR
    assert config.docs_dir("en") == config.DOCS_DIR / "en"
    assert set(config.QUELLEN) == set(config.GRAFIK_SPRACHEN)


def test_zahlenformat_englisch():
    with grafiken.in_sprache("en"):
        assert grafiken.zahl(1234.56, 1) == "1,234.6"
        assert grafiken.zahl(2262.5) == "2,262"
        assert grafiken.prozent(63.0) == "63%"
    assert grafiken.zahl(1234.56, 1) == "1.234,6" and grafiken.prozent(63.0) == "63 %"


def test_begriffe_en_vollstaendig():
    """Jede deutsche Bezeichnung, die aus Daten oder Konstanten in eine Grafik gelangt,
    hat einen englischen Fachbegriff."""
    deutsch = (list(config.DRITTEL_NAMEN) + list(config.KANAL_NAMEN) + list(config.SPIELSTAENDE)
               + [name for name, *_ in kennzahlen.SPIELPHASEN]
               + [b for _, b, *_ in kennzahlen.VERGLEICH_KENNZAHLEN]
               + [t for _, t, *_ in grafiken.PROFIL_SPALTEN]
               + [t for _, t, *_ in grafiken.SPIELSTAND_ZEILEN]
               + [t for _, t, _ in grafiken.SPIELBERICHT_KENNZAHLEN])
    fehlend = [b for b in deutsch if b not in grafiken.BEGRIFFE_EN]
    assert not fehlend, fehlend
    with grafiken.in_sprache("en"):
        assert grafiken.begriff("Halbraum links") == "Left half-space"
        assert grafiken.begriff("High Turnovers") == "High turnovers"
        assert grafiken.begriff("Progressive Ballführungen") == "Progressive carries"
        assert grafiken.begriff("90.+") == "90+"


def _quelle_en_auf(fig):
    return any(config.QUELLEN["en"] in t.get_text() for t in fig.texts)


def test_vergleich_gegner_englisch(tmp_path):
    saison = pd.DataFrame({
        "kennzahl": ["passanteil", "ppda", "high_turnovers"],
        "bezeichnung": ["Passanteil (Ballbesitz)", "PPDA (niedriger = mehr Pressing)", "High Turnovers"],
        "team": [0.627, 13.8, 1234.5], "gegner": [0.373, 17.5, 1.0],
        "hoeher_besser": [True, False, True], "spiele_besser": [28, 23, 21], "spiele": 34})
    with grafiken.in_sprache("en"):
        fig = grafiken.vergleich_gegner(saison, tmp_path / "v.png")
    assert (tmp_path / "v.png").exists() and _quelle_en_auf(fig) and not _quelle_auf(fig)
    texte = [t.get_text() for t in fig.axes[0].texts]
    assert {"63%", "37%", "13.8", "17.5", "1,234.5", "23 of 34"} <= set(texte)
    assert {"Pass share (possession)", "PPDA (lower = more pressing)", "High turnovers"} <= set(texte)
    assert "season comparison" in _alle_texte(fig)


def test_spielstand_tabelle_englisch(tmp_path):
    stand = pd.DataFrame({"spielstand": ["Führung", "Unentschieden", "Rückstand"],
                          "minuten": [1700.0, 1300.0, 300.0], "anteil_minuten": [0.52, 0.39, 0.09],
                          **{s: [1.0, 2.0, 3.0] for s, *_ in grafiken.SPIELSTAND_ZEILEN},
                          "tore": [44, 35, 10], "gegentore": [14, 9, 1]})
    with grafiken.in_sprache("en"):
        fig = grafiken.spielstand_tabelle(stand, tmp_path / "s.png")
    assert _quelle_en_auf(fig)
    texte = [t.get_text() for t in fig.axes[0].texts]
    assert {"Leading", "Level", "Trailing", "1,700 mins (52%)", "Scored : conceded"} <= set(texte)


def test_spielbericht_englisch(tmp_path):
    with grafiken.in_sprache("en"):
        fig = grafiken.spielbericht(*_spielbericht_daten(), tmp_path / "b.png")
    alle = _alle_texte(fig)
    assert _quelle_en_auf(fig)
    assert "Bayer Leverkusen 3:0 Bayern Munich" in alle and "19 Aug 2023" in alle
    assert "Matchday 1" in alle and "Leverkusen 1.03 xG" in alle and "Stanišić 18'" in alle
    assert "Spieltag" not in alle and "Tore" not in alle
