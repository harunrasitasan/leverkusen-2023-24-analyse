"""Extract: Laden der StatsBomb Open Data (Spiele, Events, Aufstellungen) mit lokalem Cache.

Ablauf:
1. Spielliste für Wettbewerb/Saison laden (sb.matches).
2. Für jedes Spiel die Events (sb.events) und Aufstellungen (sb.lineups) laden.
3. Jedes Ergebnis wird als Pickle-Datei in data/cache/ abgelegt. Beim nächsten Lauf
   wird zuerst der Cache gelesen – so ist die Pipeline schnell, offline lauffähig und
   belastet die StatsBomb-Server nicht unnötig.

Warum Pickle? Die Events enthalten verschachtelte Spalten (z. B. location = [x, y]).
Pickle speichert DataFrames verlustfrei inkl. Datentypen; CSV würde Listen zu Text
machen. Der Cache ist nur ein lokaler Zwischenspeicher – die Ergebnisse für
Tableau werden in Etappe 9 als CSV/SQLite exportiert.
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Callable

import pandas as pd

from analyse import config


def lade_mit_cache(name: str, ladefunktion: Callable[[], pd.DataFrame],
                   cache_dir: Path = config.CACHE_DIR) -> pd.DataFrame:
    """Liest ``name`` aus dem Cache oder ruft ``ladefunktion`` auf und speichert das Ergebnis.

    Die Ladefunktion wird als Parameter übergeben, damit Tests eine Fake-Funktion
    ohne Netzwerkzugriff einsetzen können.
    """
    pfad = cache_dir / f"{name}.pkl"
    if pfad.exists():
        return pd.read_pickle(pfad)
    df = ladefunktion()
    cache_dir.mkdir(parents=True, exist_ok=True)
    df.to_pickle(pfad)
    return df


def _sb():
    """Importiert statsbombpy und unterdrückt den Hinweis „keine Zugangsdaten“.

    Für die Open Data sind keine Zugangsdaten nötig; die Warnung ist daher nur Rauschen.
    """
    from statsbombpy import sb
    warnings.filterwarnings("ignore", message=".*credentials.*")
    return sb


def lade_spiele(cache_dir: Path = config.CACHE_DIR) -> pd.DataFrame:
    """Alle Spiele des Wettbewerbs/der Saison aus config, sortiert nach Datum."""
    def laden() -> pd.DataFrame:
        df = _sb().matches(competition_id=config.COMPETITION_ID, season_id=config.SEASON_ID)
        return df.sort_values(["match_date", "match_id"]).reset_index(drop=True)
    return lade_mit_cache(f"spiele_{config.COMPETITION_ID}_{config.SEASON_ID}", laden, cache_dir)


def lade_events(match_id: int, cache_dir: Path = config.CACHE_DIR) -> pd.DataFrame:
    """Alle Events eines Spiels (Pässe, Schüsse, Pressures …), ergänzt um match_id."""
    def laden() -> pd.DataFrame:
        df = _sb().events(match_id=match_id)
        df["match_id"] = match_id
        return df
    return lade_mit_cache(f"events_{match_id}", laden, cache_dir)


def lade_aufstellungen(match_id: int, cache_dir: Path = config.CACHE_DIR) -> pd.DataFrame:
    """Aufstellungen beider Teams eines Spiels als eine Tabelle.

    statsbombpy liefert ein Dict {Teamname: DataFrame}; wir fügen die Teams zu einer
    Tabelle zusammen und ergänzen die Spalten ``team`` und ``match_id``. Die Spalte
    ``positions`` (Liste mit Von-/Bis-Zeiten je Position) brauchen wir in Etappe 2
    für die Spielminuten.
    """
    def laden() -> pd.DataFrame:
        teams = _sb().lineups(match_id=match_id)
        return _aufstellungen_zusammenfuegen(teams, match_id)
    return lade_mit_cache(f"aufstellungen_{match_id}", laden, cache_dir)


def _aufstellungen_zusammenfuegen(teams: dict[str, pd.DataFrame], match_id: int) -> pd.DataFrame:
    """Fügt das Dict {Team: Aufstellung} zu einer Tabelle mit Spalten team und match_id zusammen."""
    teile = [df.assign(team=team, match_id=match_id) for team, df in teams.items()]
    return pd.concat(teile, ignore_index=True)


def extrahiere(cache_dir: Path = config.CACHE_DIR) -> dict[str, pd.DataFrame]:
    """Lädt Spiele, Events und Aufstellungen der ganzen Saison.

    Rückgabe: {"spiele": ..., "events": ..., "aufstellungen": ...}
    """
    spiele = lade_spiele(cache_dir)
    match_ids = spiele["match_id"].tolist()
    events = pd.concat([lade_events(m, cache_dir) for m in match_ids], ignore_index=True)
    aufstellungen = pd.concat([lade_aufstellungen(m, cache_dir) for m in match_ids],
                              ignore_index=True)
    return {"spiele": spiele, "events": events, "aufstellungen": aufstellungen}
