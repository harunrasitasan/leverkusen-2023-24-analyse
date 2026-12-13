"""Load: Ergebnisse als CSV-Dateien und als SQLite-Datenbank speichern (Grundlage für Tableau).

Zwei Schritte:
1. :func:`exporttabellen` stellt aus den Pipeline-Daten flache, sprechende Tabellen zusammen
   (eine Zeile = ein Spiel, ein Spieler, eine Aktion …). Verschachtelte Spalten wie
   ``location = [x, y]`` gibt es dort nicht mehr – Tableau und SQL brauchen einfache Werte.
2. :func:`speichere` schreibt jede Tabelle als CSV nach ``output/`` und in eine
   SQLite-Datei. Bestehende Dateien werden ersetzt, damit jeder Lauf denselben Stand erzeugt.

Warum beides? CSV lässt sich direkt in Tableau Public öffnen (die kostenlose Version kann
keine Datenbanken anbinden). SQLite erlaubt SQL-Abfragen über alle Tabellen hinweg und zeigt
im Portfolio den Umgang mit einer relationalen Datenbank.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from analyse import config, kennzahlen

# Event-Typen, die als einzelne Aktionen exportiert werden (für eigene Karten in Tableau)
AKTIONSTYPEN = ("Pass", "Carry", "Shot", "Pressure")


def _spiele(spiele: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Spielplan aus Leverkusen-Sicht: Gegner, Heim/Auswärts, Tore, Ergebnis (S/U/N)."""
    heim = spiele["home_team"] == team
    df = pd.DataFrame({
        "match_id": spiele["match_id"],
        "spieltag": spiele["match_week"],
        "datum": pd.to_datetime(spiele["match_date"]).dt.date.astype(str),
        "gegner": spiele["away_team"].where(heim, spiele["home_team"]),
        "heim": heim,
        "tore": spiele["home_score"].where(heim, spiele["away_score"]),
        "gegentore": spiele["away_score"].where(heim, spiele["home_score"]),
    })
    df["ergebnis"] = "U"
    df.loc[df["tore"] > df["gegentore"], "ergebnis"] = "S"
    df.loc[df["tore"] < df["gegentore"], "ergebnis"] = "N"
    return df.sort_values("spieltag").reset_index(drop=True)


def _aktionen(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Einzelne Leverkusen-Aktionen (Pässe, Ballführungen, Schüsse, Pressures) mit Koordinaten,
    Zone und Kennzeichen (progressiv, Gegenpressing, xG)."""
    ev = events[(events["team"] == team) & events["type"].isin(AKTIONSTYPEN)].copy()
    ev["progressiv"] = (kennzahlen.ist_progressiver_pass(ev)
                        | kennzahlen.ist_progressive_ballfuehrung(ev))
    ev["pass_aus_dem_spiel_angekommen"] = kennzahlen.ist_pass_aus_dem_spiel_angekommen(ev)
    zone = kennzahlen.zone(ev["x"], ev["y"])
    return pd.DataFrame({
        "event_id": ev["id"], "match_id": ev["match_id"], "periode": ev["period"],
        "minute": ev["minute"], "sekunde": ev["second"], "player_id": ev["player_id"],
        "spieler": ev["player"], "typ": ev["type"],
        "x": ev["x"], "y": ev["y"], "end_x": ev["end_x"], "end_y": ev["end_y"],
        "drittel": zone["drittel"].astype(str), "kanal": zone["kanal"].astype(str),
        "progressiv": ev["progressiv"],
        "pass_aus_dem_spiel_angekommen": ev["pass_aus_dem_spiel_angekommen"],
        "gegenpressing": ev["counterpress"].fillna(False).astype(bool),
        "xg": ev["shot_statsbomb_xg"], "tor": ev["shot_outcome"] == "Goal",
    }).reset_index(drop=True)


def exporttabellen(daten: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Stellt alle Exporttabellen zusammen. Schlüssel = Tabellenname (CSV-Datei / SQL-Tabelle)."""
    namen = daten["saisonminuten"].set_index("player_id")["anzeigename"]

    ppda = (daten["ppda_team"].rename(columns={"gegnerpaesse": "gegnerpaesse_zone",
                                               "defensivaktionen": "defensivaktionen_zone"})
            .merge(daten["ppda_gegner"][["match_id", "ppda"]].rename(columns={"ppda": "ppda_gegner"}),
                   on="match_id", how="left"))

    knoten = daten["passnetz_knoten"].assign(spieler=lambda d: d["player_id"].map(namen))
    kanten = daten["passnetz_kanten"].assign(spieler_a_name=lambda d: d["spieler_a"].map(namen),
                                             spieler_b_name=lambda d: d["spieler_b"].map(namen))

    ballgewinne = daten["ballgewinne"].assign(spieler=lambda d: d["player_id"].map(namen))
    ballgewinne = ballgewinne.join(kennzahlen.zone(ballgewinne["x"], ballgewinne["y"]).astype(str))

    zonen = (daten["ballfuehrungen_zonen"]
             .merge(daten["pressures_zonen"], on=["drittel", "kanal"], suffixes=("", "_pressures"))
             .merge(daten["ballgewinne_zonen"], on=["drittel", "kanal"], suffixes=("", "_ballgewinne"))
             .rename(columns={"anteil": "anteil_pressures"}))
    zonen[["drittel", "kanal"]] = zonen[["drittel", "kanal"]].astype(str)

    return {
        "spiele": _spiele(daten["spiele"]),
        "spielminuten": daten["spielminuten"],
        "spielerprofile": daten["spielerprofile"],
        "aktionen": _aktionen(daten["events"]),
        "ppda_spiele": ppda,
        "ballgewinne": ballgewinne,
        "zonen": zonen,
        "passnetz_knoten": knoten,
        "passnetz_kanten": kanten,
        "vergleich_spiele": daten["vergleich_spiele"],
        "vergleich_saison": daten["vergleich_saison"],
        "spielstand": daten["spielstand"],
        "tore_spielphasen": daten["tore_spielphasen"],
        "tore": daten["tore"],
        "spieluebersicht": daten["spieluebersicht"],
        "dq_bericht": daten["dq_bericht"],
    }


def pruefe_flach(tabellen: dict[str, pd.DataFrame]) -> None:
    """Stellt sicher, dass keine Zelle eine Liste/ein Dict enthält (nicht CSV-/SQL-tauglich)."""
    for name, df in tabellen.items():
        for spalte in df.columns[df.dtypes == object]:
            if df[spalte].map(lambda w: isinstance(w, (list, dict, tuple))).any():
                raise ValueError(f"Tabelle {name}, Spalte {spalte}: verschachtelte Werte")


def speichere(tabellen: dict[str, pd.DataFrame], output_dir: Path = config.OUTPUT_DIR,
              sqlite_pfad: Path = config.SQLITE_PFAD) -> dict[str, int]:
    """Schreibt jede Tabelle als CSV (UTF-8, Komma-getrennt) und in die SQLite-Datenbank.

    Rückgabe: Zeilenanzahl je Tabelle.
    """
    pruefe_flach(tabellen)
    output_dir.mkdir(parents=True, exist_ok=True)
    sqlite_pfad.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(sqlite_pfad) as verbindung:
        for name, df in tabellen.items():
            df.to_csv(output_dir / f"{name}.csv", index=False, encoding="utf-8")
            df.to_sql(name, verbindung, if_exists="replace", index=False)
    return {name: len(df) for name, df in tabellen.items()}
