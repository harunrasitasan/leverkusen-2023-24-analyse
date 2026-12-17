"""Social-Media-Grafiken (16:9) und GitHub-Vorschaubild nach output/social/.

Voraussetzung: etl.py ist gelaufen (liest die Tabellen aus output/ und die Events aus dem
Cache in data/cache/ – kein Netzwerkzugriff).

Aufruf:  .venv/bin/python social.py
"""

import matplotlib.pyplot as plt
import pandas as pd

from analyse import config, extract, kennzahlen, social, transform

# Beispielspiel für Bild 5 und die beiden Spieler für Bild 3
BEISPIEL_SPIELTAG = 21
AUFBAU_LINKS, AUFBAU_RECHTS = "Grimaldo", "Frimpong"


def main() -> None:
    lies = lambda name: pd.read_csv(config.OUTPUT_DIR / f"{name}.csv")
    uebersicht, spiele, tore = lies("spieluebersicht"), lies("spiele"), lies("tore")
    vergleich, vergleich_spiele, aktionen = lies("vergleich_saison"), lies("vergleich_spiele"), lies("aktionen")

    spiel = uebersicht[uebersicht["spieltag"] == BEISPIEL_SPIELTAG].iloc[0]
    events = transform.transformiere(extract.extrahiere())["events"]
    verlauf = kennzahlen.xg_verlauf(events, spiel["match_id"])

    ziel = social.SOCIAL_DIR
    social.bild_saison(uebersicht, ziel / "social_1_saison.png")
    social.bild_spaete_tore(tore, spiele, ziel / "social_2_spaete_tore.png")
    social.bild_aufbau(aktionen, AUFBAU_LINKS, AUFBAU_RECHTS, ziel / "social_3_aufbau.png")
    social.bild_pressing(vergleich, vergleich_spiele, ziel / "social_4_pressing.png")
    namen = lies("spielerprofile").set_index("player_id")["anzeigename"].to_dict()
    social.bild_spiel(spiel, verlauf, vergleich_spiele[vergleich_spiele["match_id"] == spiel["match_id"]],
                        namen, ziel / "social_5_bayern.png")
    social.social_preview(uebersicht, ziel / "social_preview.png")
    plt.close("all")
    print(f"Social-Media-Grafiken in {ziel.relative_to(config.PROJEKT_DIR)}/: "
          + ", ".join(sorted(p.name for p in ziel.glob("*.png"))))


if __name__ == "__main__":
    main()
