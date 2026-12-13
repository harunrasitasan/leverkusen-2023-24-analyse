"""Einstiegspunkt der Pipeline: Extract → Transform → DQ → Kennzahlen → Grafiken → Load.

Aufruf:  .venv/bin/python etl.py
"""

from analyse import config, dq, extract, grafiken, kennzahlen, transform

OFFENE_SCHRITTE = ["Load"]


def main() -> None:
    """Führt die Pipeline-Schritte nacheinander aus."""
    print(f"Analyse {config.TEAM} – Saison-ID {config.SEASON_ID} ({config.QUELLE})")

    # 1. Extract
    daten = extract.extrahiere()
    print(f"  1. Extract: {len(daten['spiele'])} Spiele, {len(daten['events']):,} Events, "
          f"{len(daten['aufstellungen']):,} Aufstellungszeilen")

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
    print(f"  4. Kennzahlen: {grafiken.zahl_de(len(progressive))} progressive Pässe "
          f"({grafiken.zahl_de(len(progressive) / len(daten['spiele']), 1)} pro Spiel)")

    # 5. Grafiken
    pfad = config.DOCS_DIR / "progressive_paesse.png"
    grafiken.karte_progressive_paesse(progressive, pp_spieler, pfad)
    print(f"  5. Grafiken: {pfad.relative_to(config.PROJEKT_DIR)}")

    for nr, schritt in enumerate(OFFENE_SCHRITTE, start=6):
        print(f"  {nr}. {schritt}: noch nicht umgesetzt")


if __name__ == "__main__":
    main()
