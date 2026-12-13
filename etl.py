"""Einstiegspunkt der Pipeline: Extract → Transform → DQ → Kennzahlen → Grafiken → Load.

Aufruf:  .venv/bin/python etl.py
"""

from analyse import config, dq, extract, transform

OFFENE_SCHRITTE = ["Kennzahlen", "Grafiken", "Load"]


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

    for nr, schritt in enumerate(OFFENE_SCHRITTE, start=4):
        print(f"  {nr}. {schritt}: noch nicht umgesetzt")


if __name__ == "__main__":
    main()
