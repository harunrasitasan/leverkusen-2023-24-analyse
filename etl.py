"""Einstiegspunkt der Pipeline: Extract → Transform → DQ → Kennzahlen → Grafiken → Load.

Aufruf:  .venv/bin/python etl.py
"""

from analyse import config, extract

OFFENE_SCHRITTE = ["Transform", "DQ", "Kennzahlen", "Grafiken", "Load"]


def main() -> None:
    """Führt die Pipeline-Schritte nacheinander aus."""
    print(f"Analyse {config.TEAM} – Saison-ID {config.SEASON_ID} ({config.QUELLE})")

    # 1. Extract
    daten = extract.extrahiere()
    print(f"  1. Extract: {len(daten['spiele'])} Spiele, {len(daten['events']):,} Events, "
          f"{len(daten['aufstellungen']):,} Aufstellungszeilen")

    for nr, schritt in enumerate(OFFENE_SCHRITTE, start=2):
        print(f"  {nr}. {schritt}: noch nicht umgesetzt")


if __name__ == "__main__":
    main()
