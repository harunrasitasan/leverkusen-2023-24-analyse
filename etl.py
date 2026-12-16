"""Einstiegspunkt der Pipeline: Extract → Transform → DQ → Kennzahlen → Grafiken → Load.

Aufruf:  .venv/bin/python etl.py
"""

import matplotlib.pyplot as plt

from analyse import config, dq, extract, grafiken, kennzahlen, load, transform


GRAFIK_DATEIEN = ("progressive_paesse.png", "passnetzwerk.png", "ballfuehrungen_zonen.png",
                  "ppda_verlauf.png", "pressures_zonen.png", "ballgewinne_zonen.png",
                  "xg_xa.png", "spielerprofile.png", "vergleich_gegner.png",
                  "tore_spielphasen.png", "spielstand.png", "spieluebersicht.png", "titelbild.png")


def spielberichte_erstellen(daten: dict, uebersicht, vergleich_spiele) -> int:
    """Spielbericht für jedes Spiel nach output/spielberichte/ (Deutsch); die Beispiele aus
    config.SPIELBERICHT_BEISPIELE zusätzlich in jeder Sprache nach docs/ bzw. docs/en/."""
    events, spielminuten = daten["events"], daten["spielminuten"]
    namen = spielminuten.drop_duplicates("player_id").set_index("player_id")["anzeigename"]
    for spiel in uebersicht.itertuples():
        mid = spiel.match_id
        knoten, kanten = kennzahlen.passnetzwerk(events[events["match_id"] == mid],
                                                 spielminuten[spielminuten["match_id"] == mid],
                                                 min_starts=1)
        wechsel = events[(events["match_id"] == mid) & (events["team"] == config.TEAM)
                         & (events["type"] == "Substitution")]["minute"]
        datei = f"spieltag_{spiel.spieltag:02d}.png"
        argumente = (uebersicht.loc[spiel.Index], vergleich_spiele[vergleich_spiele["match_id"] == mid],
                     kennzahlen.xg_verlauf(events, mid), knoten, kanten, namen,
                     kennzahlen.spieler_im_spiel(events, spielminuten, mid))
        bis_minute = int(wechsel.min()) + 1 if len(wechsel) else None
        fig = grafiken.spielbericht(*argumente, config.OUTPUT_DIR / "spielberichte" / datei,
                                    bis_minute=bis_minute)
        if spiel.spieltag in config.SPIELBERICHT_BEISPIELE:
            ziel = config.docs_dir("de") / "spielberichte" / datei
            ziel.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(ziel, dpi=120, facecolor="white")
            plt.close(fig)
            for sprache in config.GRAFIK_SPRACHEN[1:]:
                with grafiken.in_sprache(sprache):
                    fig = grafiken.spielbericht(*argumente, config.docs_dir(sprache) / "spielberichte" / datei,
                                                bis_minute=bis_minute)
        plt.close(fig)
    return len(uebersicht)


def main() -> None:
    """Führt die Pipeline-Schritte nacheinander aus."""
    print(f"Analyse {config.TEAM} – Saison-ID {config.SEASON_ID} ({config.QUELLE})")

    # 1. Extract
    daten = extract.extrahiere()
    print(f"  1. Extract: {len(daten['spiele'])} Spiele, {grafiken.zahl_de(len(daten['events']))} Events, "
          f"{grafiken.zahl_de(len(daten['aufstellungen']))} Aufstellungszeilen")

    # 2. Transform
    daten = transform.transformiere(daten)
    saison = daten["saisonminuten"]
    print(f"  2. Transform: Spielminuten für {len(saison)} {config.TEAM}-Spieler, "
          f"davon {saison['ausreichend_minuten'].sum()} mit ≥ {config.MIN_MINUTEN} Minuten")

    # 3. Datenqualität – bei FEHLER bricht die Pipeline ab, WARNUNGEN werden dokumentiert
    bericht = dq.pruefe(daten)
    daten["dq_bericht"] = bericht
    print(f"  3. DQ: {len(bericht)} Regeln geprüft – "
          + ", ".join(f"{n}× {s}" for s, n in bericht["status"].value_counts().items()))
    for r in bericht[bericht["status"] != "OK"].itertuples():
        print(f"       {r.status} {r.regel}: {r.details}")
    dq.stoppe_bei_fehler(bericht)

    # 4. Kennzahlen
    events = daten["events"]
    lev = events[events["ist_leverkusen"]]
    progressive = lev[kennzahlen.ist_progressiver_pass(lev)]
    pp_spieler = kennzahlen.progressive_paesse_pro_spieler(events, daten["saisonminuten"])
    daten["progressive_paesse_spieler"] = pp_spieler
    daten["progressive_ballfuehrungen_spieler"] = kennzahlen.progressive_ballfuehrungen_pro_spieler(
        events, daten["saisonminuten"])
    zonen = kennzahlen.ballfuehrungen_nach_zonen(events)
    daten["ballfuehrungen_zonen"] = zonen
    knoten, kanten = kennzahlen.passnetzwerk(events, daten["spielminuten"])
    daten["passnetz_knoten"], daten["passnetz_kanten"] = knoten, kanten
    # Pressing
    ppda_team = kennzahlen.ppda_je_spiel(events)
    ppda_gegner = kennzahlen.ppda_gegner_je_spiel(events)
    pressures = kennzahlen.pressures_nach_zonen(events)
    gewinne = kennzahlen.ballgewinne(events)
    gewinn_kz = kennzahlen.ballgewinn_kennzahlen(gewinne, len(daten["spiele"]))
    daten.update(ppda_team=ppda_team, ppda_gegner=ppda_gegner, pressures_zonen=pressures,
                 ballgewinne=gewinne, ballgewinne_zonen=kennzahlen.ballgewinne_nach_zonen(gewinne))
    # Vergleich mit den Gegnern
    vergleich_spiele = kennzahlen.teamvergleich_je_spiel(events)
    vergleich = kennzahlen.teamvergleich_saison(vergleich_spiele)
    daten.update(vergleich_spiele=vergleich_spiele, vergleich_saison=vergleich)
    # Spielstand und Schlussphase
    stand = kennzahlen.vergleich_nach_spielstand(events)
    phasen = kennzahlen.tore_nach_spielphase(events)
    tore = kennzahlen.tore_mit_punktwert(events)
    schluss = kennzahlen.schlussphase_kennzahlen(tore)
    daten.update(spielstand=stand, tore_spielphasen=phasen, tore=tore)
    # Einzelne Spiele
    uebersicht = kennzahlen.spieluebersicht(daten["spiele"], vergleich_spiele, tore)
    daten["spieluebersicht"] = uebersicht
    # Schlüsselspieler
    torgefahr = kennzahlen.torgefahr_pro_spieler(events)
    profile = kennzahlen.spielerprofile(daten["saisonminuten"], torgefahr, pp_spieler,
                                        daten["progressive_ballfuehrungen_spieler"], events, gewinne)
    daten["spielerprofile"] = profile
    print(f"  4. Kennzahlen: {grafiken.zahl_de(len(progressive))} progressive Pässe "
          f"({grafiken.zahl_de(len(progressive) / len(daten['spiele']), 1)} pro Spiel), "
          f"{grafiken.zahl_de(zonen['progressive_ballfuehrungen'].sum())} progressive Ballführungen, "
          f"Passnetzwerk mit {len(knoten)} Stammspielern")
    print(f"     Pressing: PPDA {grafiken.zahl_de(kennzahlen.ppda_saison(ppda_team), 1)} "
          f"(Gegner: {grafiken.zahl_de(kennzahlen.ppda_saison(ppda_gegner), 1)}), "
          f"{grafiken.zahl_de(pressures['pressures'].sum())} Pressures, "
          f"{grafiken.zahl_de(gewinn_kz['ballgewinne'])} Ballgewinne "
          f"(davon {gewinn_kz['torwartaktionen']} durch den Torwart), "
          f"{gewinn_kz['high_turnovers']} High Turnovers")
    besser = vergleich.set_index("kennzahl")["spiele_besser"]
    print(f"     Vergleich: {len(vergleich)} Kennzahlen gegen die Gegner, mehr npxG in "
          f"{besser['npxg']} von {len(vergleich_spiele) // 2} Spielen")
    print(f"     Spielstand: {schluss['spaete_tore']} Tore ab der {config.SCHLUSSPHASE_AB_MINUTE}. Minute, "
          f"{schluss['punkte_durch_spaete_tore']:+d} Punkte durch späte Tore, "
          f"{schluss['punkte_durch_spaete_gegentore']:+d} durch späte Gegentore")
    print(f"     Einzelspiele: {int((uebersicht['xg_differenz'] < 0).sum())} von {len(uebersicht)} "
          "Spielen mit weniger xG als der Gegner")
    print(f"     Spieler: {int(profile['ausreichend_minuten'].sum())} Profile pro 90, "
          f"Team-xG {grafiken.zahl_de(torgefahr['xg'].sum(), 1)}, "
          f"xA {grafiken.zahl_de(torgefahr['xa'].sum(), 1)}")

    # 5. Grafiken – in jeder Sprache aus config.GRAFIK_SPRACHEN (docs/ bzw. docs/en/)
    namen = daten["saisonminuten"].set_index("player_id")["anzeigename"]
    for sprache in config.GRAFIK_SPRACHEN:
        pfade = [config.docs_dir(sprache) / n for n in GRAFIK_DATEIEN]
        with grafiken.in_sprache(sprache):
            grafiken.karte_progressive_paesse(progressive, pp_spieler, pfade[0])
            grafiken.karte_passnetzwerk(knoten, kanten, namen, pfade[1])
            grafiken.karte_ballfuehrungen_zonen(zonen, pfade[2])
            grafiken.ppda_verlauf(ppda_team, ppda_gegner, daten["spiele"], pfade[3])
            grafiken.karte_pressures_zonen(pressures, pfade[4])
            grafiken.karte_ballgewinne_zonen(daten["ballgewinne_zonen"], gewinn_kz, pfade[5])
            grafiken.xg_xa_streuung(profile, pfade[6])
            grafiken.profil_tabelle(profile, pfade[7])
            grafiken.vergleich_gegner(vergleich, pfade[8])
            grafiken.tore_nach_phase(phasen, schluss, pfade[9])
            grafiken.spielstand_tabelle(stand, pfade[10])
            grafiken.spieluebersicht_grafik(uebersicht, pfade[11])
            grafiken.titelbild(uebersicht, pfade[12])
        plt.close("all")
    berichte = spielberichte_erstellen(daten, uebersicht, vergleich_spiele)
    print(f"  5. Grafiken: je {len(GRAFIK_DATEIEN)} Dateien und {len(config.SPIELBERICHT_BEISPIELE)} "
          f"Spielberichte in {', '.join(str(config.docs_dir(s).relative_to(config.PROJEKT_DIR)) + '/' for s in config.GRAFIK_SPRACHEN)}, "
          f"{berichte} Spielberichte in output/spielberichte/")

    # 6. Load
    zeilen = load.speichere(load.exporttabellen(daten))
    print(f"  6. Load: {len(zeilen)} Tabellen als CSV in output/ und in "
          f"{config.SQLITE_PFAD.name} ("
          + ", ".join(f"{n} {grafiken.zahl_de(z)}" for n, z in zeilen.items()) + ")")


if __name__ == "__main__":
    main()
