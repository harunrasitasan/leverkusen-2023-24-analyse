"""Datenqualität (DQ): prüft die Daten, bevor Kennzahlen berechnet werden.

Grundidee: Jede Regel ist eine kleine Funktion, die genau eine Annahme prüft und ein
einheitliches Ergebnis liefert (Regel, Schwere, Status, Anzahl Auffälligkeiten, Details).
Alle Ergebnisse zusammen ergeben den DQ-Bericht.

Schweregrade:
- **FEHLER**: Die Annahme ist für die Analyse zwingend (z. B. 34 Spiele, Koordinaten im
  Feld). Ist sie verletzt, bricht die Pipeline ab – lieber keine Zahlen als falsche.
- **WARNUNG**: Bekannte, eingegrenzte Datenprobleme, die einzelne Werte betreffen. Sie
  werden im Bericht dokumentiert; die Pipeline läuft weiter.

Status je Regel: OK (keine Auffälligkeit) oder die Schwere der Regel.
"""

from __future__ import annotations

import pandas as pd

from analyse import config, transform

# Event-Typen, die naturgemäß keinen Spieler haben (Spielsteuerung, Teamereignisse)
TYPEN_OHNE_SPIELER = {"Half Start", "Half End", "Tactical Shift", "Starting XI",
                      "Referee Ball-Drop", "Own Goal For"}
# Event-Typen, die naturgemäß keinen Ort auf dem Feld haben
TYPEN_OHNE_ORT = TYPEN_OHNE_SPIELER | {"Substitution", "Injury Stoppage", "Bad Behaviour",
                                       "Player Off", "Player On"}
PFLICHTFELDER = ["id", "match_id", "type", "team", "period", "minute", "second"]
# Spielraum bei der Teamminuten-Prüfung:
# oben 0,5 % für Rundungen; unten 1 %, weil Behandlungspausen („Player Off“) die Summe
# legitim senken – in der Saison bis zu ~6 Minuten je Team und Spiel (≈ 0,6 %).
TOLERANZ_OBEN = 0.005
TOLERANZ_UNTEN = 0.01


def _ergebnis(regel: str, schwere: str, auffaellig: int, beschreibung: str,
              details: str = "") -> dict:
    """Einheitliches Ergebnis einer DQ-Regel."""
    return {"regel": regel, "schwere": schwere,
            "status": "OK" if auffaellig == 0 else schwere,
            "anzahl_auffaellig": int(auffaellig), "beschreibung": beschreibung,
            "details": details if auffaellig else ""}


def _liste(werte, max_anzahl: int = 5) -> str:
    """Kurze Textliste der ersten Auffälligkeiten für den Bericht."""
    werte = list(werte)
    text = "; ".join(str(w) for w in werte[:max_anzahl])
    return text + (f" … (+{len(werte) - max_anzahl})" if len(werte) > max_anzahl else "")


# --- Spiele --------------------------------------------------------------------

def pruefe_anzahl_spiele(spiele: pd.DataFrame, erwartet: int = config.ERWARTETE_SPIELE) -> dict:
    """Die Saison muss vollständig sein (34 Spiele, keine doppelten match_ids)."""
    anzahl = spiele["match_id"].nunique()
    abweichung = abs(anzahl - erwartet) + spiele["match_id"].duplicated().sum()
    return _ergebnis("anzahl_spiele", "FEHLER", abweichung,
                     f"Genau {erwartet} verschiedene Spiele vorhanden",
                     f"{anzahl} verschiedene Spiele, {len(spiele)} Zeilen")


def pruefe_team_in_allen_spielen(spiele: pd.DataFrame, team: str = config.TEAM) -> dict:
    """Leverkusen muss in jedem Spiel Heim- oder Auswärtsteam sein."""
    ohne = spiele[(spiele["home_team"] != team) & (spiele["away_team"] != team)]
    return _ergebnis("team_in_allen_spielen", "FEHLER", len(ohne),
                     f"{team} spielt in jedem Spiel mit", _liste(ohne["match_id"]))


# --- Events --------------------------------------------------------------------

def pruefe_doppelte_events(events: pd.DataFrame) -> dict:
    """Jede Event-ID darf nur einmal vorkommen (sonst würden Aktionen doppelt gezählt)."""
    doppelt = events.loc[events["id"].duplicated(), "id"]
    return _ergebnis("doppelte_events", "FEHLER", len(doppelt),
                     "Event-IDs sind eindeutig", _liste(doppelt))


def pruefe_pflichtfelder(events: pd.DataFrame) -> dict:
    """Grundfelder jedes Events (ID, Spiel, Typ, Team, Zeit) dürfen nicht fehlen."""
    fehlend = events[PFLICHTFELDER].isna().sum()
    fehlend = fehlend[fehlend > 0]
    return _ergebnis("pflichtfelder", "FEHLER", int(fehlend.sum()),
                     "Pflichtfelder " + ", ".join(PFLICHTFELDER) + " vollständig",
                     _liste(f"{spalte}: {n}" for spalte, n in fehlend.items()))


def pruefe_spieler_vorhanden(events: pd.DataFrame) -> dict:
    """Spieleraktionen (Pass, Schuss, Pressure …) brauchen einen Spieler."""
    betroffen = events[events["player"].isna() & ~events["type"].isin(TYPEN_OHNE_SPIELER)]
    return _ergebnis("spieler_vorhanden", "WARNUNG", len(betroffen),
                     "Spieleraktionen haben einen Spieler",
                     _liste(f"{t}: {n}" for t, n in betroffen["type"].value_counts().items()))


def pruefe_ort_vorhanden(events: pd.DataFrame) -> dict:
    """Feldaktionen brauchen einen Ort (x, y); nur Spielsteuerung darf ohne Ort sein."""
    betroffen = events[events["x"].isna() & ~events["type"].isin(TYPEN_OHNE_ORT)]
    return _ergebnis("ort_vorhanden", "WARNUNG", len(betroffen),
                     "Feldaktionen haben eine Startkoordinate",
                     _liste(f"{t}: {n}" for t, n in betroffen["type"].value_counts().items()))


def pruefe_koordinaten_im_feld(events: pd.DataFrame) -> dict:
    """Alle Koordinaten liegen im StatsBomb-Feld: x 0–120, y 0–80 (Yards)."""
    ausserhalb = pd.Series(False, index=events.index)
    for spalte, grenze in [("x", config.FELD_LAENGE), ("end_x", config.FELD_LAENGE),
                           ("y", config.FELD_BREITE), ("end_y", config.FELD_BREITE)]:
        werte = events[spalte]
        ausserhalb |= werte.notna() & ((werte < 0) | (werte > grenze))
    return _ergebnis("koordinaten_im_feld", "FEHLER", int(ausserhalb.sum()),
                     f"Koordinaten in 0–{config.FELD_LAENGE:g} × 0–{config.FELD_BREITE:g}",
                     _liste(events.loc[ausserhalb, "id"]))


def pruefe_endpunkte(events: pd.DataFrame) -> dict:
    """Jeder Pass und jede Ballführung hat einen Endpunkt (nötig für progressive Aktionen)."""
    betroffen = events[events["type"].isin(["Pass", "Carry"]) & events["end_x"].isna()]
    return _ergebnis("endpunkte_vorhanden", "FEHLER", len(betroffen),
                     "Pässe und Ballführungen haben einen Endpunkt", _liste(betroffen["id"]))


# --- Aufstellungen, Wechsel, Spielminuten ------------------------------------------

def pruefe_startelf(spielminuten: pd.DataFrame) -> dict:
    """Jedes Team beginnt jedes Spiel mit genau 11 Spielern."""
    anzahl = spielminuten.groupby(["match_id", "team"])["startelf"].sum()
    falsch = anzahl[anzahl != 11]
    return _ergebnis("startelf_elf_spieler", "FEHLER", len(falsch),
                     "Genau 11 Startspieler je Team und Spiel",
                     _liste(f"{m}/{t}: {n}" for (m, t), n in falsch.items()))


def pruefe_wechsel(events: pd.DataFrame, spielminuten: pd.DataFrame) -> dict:
    """Wechsel-Events und Aufstellungen müssen zusammenpassen – in beide Richtungen.

    1. Jeder eingewechselte Spieler (Substitution-Event) ist in der Aufstellung als
       eingesetzt und nicht in der Startelf geführt.
    2. Jeder eingesetzte Nicht-Startspieler hat ein passendes Substitution-Event.
    """
    wechsel = events.loc[events["type"] == "Substitution",
                         ["match_id", "substitution_replacement_id"]]
    wechsel = wechsel.rename(columns={"substitution_replacement_id": "player_id"})
    einwechsel_ids = set(map(tuple, wechsel[["match_id", "player_id"]].values))

    eingewechselt = spielminuten[spielminuten["eingesetzt"] & ~spielminuten["startelf"]]
    aufstellung_ids = set(map(tuple, eingewechselt[["match_id", "player_id"]].values))

    probleme = sorted(einwechsel_ids ^ aufstellung_ids)   # symmetrische Differenz
    return _ergebnis("wechsel_konsistent", "WARNUNG", len(probleme),
                     "Substitution-Events passen zu den Einwechselspielern der Aufstellung",
                     _liste(f"Spiel {m}, Spieler {p}" for m, p in probleme))


def _zeitpunkt(periode, uhr) -> tuple[int, int]:
    """Vergleichbarer Zeitpunkt (Periode, Sekunden Spieluhr)."""
    return (int(periode), transform.uhr_in_sekunden(uhr))


def pruefe_positionsabschnitte(aufstellungen: pd.DataFrame) -> dict:
    """Positionsabschnitte eines Spielers müssen zeitlich plausibel sein.

    Auffällig ist ein Abschnitt, der
    - endet, bevor er beginnt (z. B. Beginn 2. Hz., Ende 1. Hz.),
    - beginnt, bevor der vorherige Abschnitt desselben Spielers geendet hat, oder
    - beginnt, nachdem der Spieler bereits einen Platzverweis erhalten hat.
    Solche Abschnitte verfälschen die Spielminuten dieses Spielers.
    """
    befunde = []
    for zeile in aufstellungen.itertuples(index=False):
        positionen = zeile.positions if isinstance(zeile.positions, list) else []
        platzverweis_bei = None
        vorheriges_ende = None
        for pos in positionen:
            beginn = _zeitpunkt(pos["from_period"], pos["from"])
            if vorheriges_ende is not None and beginn < vorheriges_ende:
                befunde.append(f"{zeile.player_name} ({zeile.match_id}): Beginn vor Ende des Vorabschnitts")
            if platzverweis_bei is not None and beginn >= platzverweis_bei:
                befunde.append(f"{zeile.player_name} ({zeile.match_id}): Abschnitt nach Platzverweis")
            if pos["to"] is not None:
                ende = _zeitpunkt(pos["to_period"], pos["to"])
                if ende < beginn:
                    befunde.append(f"{zeile.player_name} ({zeile.match_id}): Ende vor Beginn")
                if pos["end_reason"] in transform.PLATZVERWEIS_GRUENDE:
                    platzverweis_bei = ende
                vorheriges_ende = max(ende, beginn)   # verdrehte Abschnitte nicht doppelt melden
    return _ergebnis("positionsabschnitte_chronologisch", "WARNUNG", len(befunde),
                     "Positionsabschnitte sind zeitlich plausibel", _liste(befunde))


def pruefe_teamminuten(spielminuten: pd.DataFrame, events: pd.DataFrame) -> dict:
    """Summe der Spielerminuten je Team ≈ 11 × Spieldauer.

    Obergrenze: mehr als 11 Spieler gleichzeitig sind unmöglich (Quote ≤ 1).
    Untergrenze: je Platzverweis fehlt höchstens ein Spieler (Quote ≥ (11 − Platzverweise) / 11).
    Behandlungspausen senken die Quote leicht, deshalb nur die grobe Untergrenze.
    """
    enden = transform.periodenende(events)
    enden["dauer_sek"] = enden["ende_sek"] - enden["period"].map(transform.PERIODEN_START_SEK)
    dauer_min = enden.groupby("match_id")["dauer_sek"].sum() / 60

    team = (spielminuten.groupby(["match_id", "team"], as_index=False)
            .agg(minuten=("minuten", "sum"), platzverweise=("platzverweis", "sum")))
    team["quote"] = team["minuten"] / (11 * team["match_id"].map(dauer_min))
    untergrenze = (11 - team["platzverweise"]) / 11 - TOLERANZ_UNTEN
    falsch = team[(team["quote"] > 1 + TOLERANZ_OBEN) | (team["quote"] < untergrenze)]
    return _ergebnis("teamminuten_plausibel", "WARNUNG", len(falsch),
                     "Teamminuten ≈ 11 × Spieldauer (berücksichtigt Platzverweise)",
                     _liste(f"{r.team} ({r.match_id}): Quote {r.quote:.3f}"
                            for r in falsch.itertuples()))


# --- Gesamtprüfung ---------------------------------------------------------------

class DatenqualitaetsFehler(Exception):
    """Wird ausgelöst, wenn eine Regel der Schwere FEHLER verletzt ist."""


def pruefe(daten: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Führt alle DQ-Regeln aus und liefert den Bericht als Tabelle (eine Zeile je Regel)."""
    spiele, events = daten["spiele"], daten["events"]
    minuten, aufstellungen = daten["spielminuten"], daten["aufstellungen"]
    ergebnisse = [
        pruefe_anzahl_spiele(spiele),
        pruefe_team_in_allen_spielen(spiele),
        pruefe_doppelte_events(events),
        pruefe_pflichtfelder(events),
        pruefe_spieler_vorhanden(events),
        pruefe_ort_vorhanden(events),
        pruefe_koordinaten_im_feld(events),
        pruefe_endpunkte(events),
        pruefe_startelf(minuten),
        pruefe_wechsel(events, minuten),
        pruefe_positionsabschnitte(aufstellungen),
        pruefe_teamminuten(minuten, events),
    ]
    return pd.DataFrame(ergebnisse)


def stoppe_bei_fehler(bericht: pd.DataFrame) -> None:
    """Bricht ab, wenn mindestens eine FEHLER-Regel verletzt ist."""
    fehler = bericht[bericht["status"] == "FEHLER"]
    if not fehler.empty:
        raise DatenqualitaetsFehler("DQ-Fehler: " + ", ".join(fehler["regel"]))
