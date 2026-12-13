"""Einstiegspunkt der Pipeline: Extract → Transform → DQ → Kennzahlen → Grafiken → Load.

Aufruf:  .venv/bin/python etl.py
"""

from analyse import config

SCHRITTE = ["Extract", "Transform", "DQ", "Kennzahlen", "Grafiken", "Load"]


def main() -> None:
    """Führt die Pipeline-Schritte nacheinander aus (Etappe 0: nur Ablauf-Ausgabe)."""
    print(f"Analyse {config.TEAM} – Saison-ID {config.SEASON_ID} ({config.QUELLE})")
    for nr, schritt in enumerate(SCHRITTE, start=1):
        print(f"  {nr}. {schritt}: noch nicht umgesetzt")


if __name__ == "__main__":
    main()
