"""Transform: Events aufbereiten und Spielminuten je Spieler berechnen.

Zwei Aufgaben:

1. **Koordinaten auflösen** – StatsBomb speichert Orte als Listen (``location = [x, y]``).
   Für Filter wie „Pass endet in der gegnerischen Hälfte“ brauchen wir einzelne Spalten
   ``x, y`` (Start) und ``end_x, end_y`` (Ende von Pass bzw. Ballführung).

2. **Spielminuten** – Grundlage aller Pro-90-Kennzahlen. Wir berechnen sie aus den
   Positionszeiträumen der Aufstellungen (``positions``), nicht aus „90 minus
   Wechselminute“. So sind Nachspielzeit, Auswechslungen, Platzverweise und kurze
   Behandlungspausen („Player Off“/„Player On“) automatisch korrekt erfasst.

Wie funktioniert die Uhr bei StatsBomb?
Die Zeit läuft als Spieluhr im Format „MM:SS“. Die 1. Halbzeit beginnt bei 00:00 und
endet inkl. Nachspielzeit z. B. bei 48:02. Die 2. Halbzeit beginnt wieder bei 45:00 und
endet z. B. bei 95:49. Deshalb rechnen wir **je Halbzeit** (Periode) getrennt:
Einsatzzeit = Summe über alle Perioden von (Ende im Spiel − Beginn im Spiel).
"""

from __future__ import annotations

import pandas as pd

from analyse import config

# Startzeit der Spieluhr je Periode in Sekunden (1./2. Halbzeit, 1./2. Verlängerung)
PERIODEN_START_SEK = {1: 0, 2: 45 * 60, 3: 90 * 60, 4: 105 * 60}

# Endgründe, die einen Platzverweis bedeuten
PLATZVERWEIS_GRUENDE = ("Foul Committed (Red Card)", "Foul Committed (Second Yellow)",
                        "Bad Behaviour (Red Card)", "Bad Behaviour (Second Yellow)")


# --- 1. Koordinaten ------------------------------------------------------------

def _teile_koordinate(serie: pd.Series) -> pd.DataFrame:
    """Zerlegt eine Spalte mit [x, y]-Listen in zwei Spalten; fehlende Werte bleiben NaN."""
    def teil(wert, i):
        return wert[i] if isinstance(wert, (list, tuple)) and len(wert) > i else float("nan")
    return pd.DataFrame({"x": serie.map(lambda w: teil(w, 0)),
                         "y": serie.map(lambda w: teil(w, 1))}, index=serie.index)


def transformiere_events(events: pd.DataFrame) -> pd.DataFrame:
    """Ergänzt Start- und Endkoordinaten sowie ein Kennzeichen für Leverkusen-Events.

    Neue Spalten:
    - ``x, y``: Startort des Events (aus ``location``)
    - ``end_x, end_y``: Endort bei Pässen (``pass_end_location``) bzw.
      Ballführungen (``carry_end_location``), sonst NaN
    - ``ist_leverkusen``: True, wenn das Event von Leverkusen ausgeführt wurde
    """
    df = events.copy()
    start = _teile_koordinate(df["location"])
    df["x"], df["y"] = start["x"], start["y"]

    # Endort: Pass-Ende oder Ballführungs-Ende – ein Event ist nie beides
    ende = df["pass_end_location"].where(df["type"] == "Pass", df["carry_end_location"])
    ende_xy = _teile_koordinate(ende)
    df["end_x"], df["end_y"] = ende_xy["x"], ende_xy["y"]

    df["ist_leverkusen"] = df["team"] == config.TEAM
    return df


# --- 2. Spielminuten -------------------------------------------------------------

def uhr_in_sekunden(uhr: str) -> int:
    """Wandelt die Spieluhr „MM:SS“ in Sekunden um, z. B. „74:36“ → 4476."""
    minuten, sekunden = uhr.split(":")
    return int(minuten) * 60 + int(sekunden)


def periodenende(events: pd.DataFrame) -> pd.DataFrame:
    """Ende jeder Periode je Spiel in Sekunden Spieluhr (letztes Event der Periode).

    Rückgabe: Spalten match_id, period, ende_sek.
    """
    sek = events["minute"] * 60 + events["second"]
    return (events.assign(sek=sek)
            .groupby(["match_id", "period"], as_index=False)["sek"].max()
            .rename(columns={"sek": "ende_sek"}))


def einsatz_sekunden(position: dict, perioden_ende: dict[int, int]) -> int:
    """Sekunden, die ein Spieler in einem Positionsabschnitt auf dem Platz stand.

    ``position`` ist ein Eintrag aus der StatsBomb-Spalte ``positions``
    (Schlüssel from, to, from_period, to_period). ``to = None`` bedeutet: bis Abpfiff.
    ``perioden_ende`` ordnet jeder gespielten Periode ihr Ende (Sekunden Spieluhr) zu.

    Beispiel: Einwechslung 2. Hz. bei 70:00, Abpfiff bei 94:00 → 24 Minuten.
    """
    von_periode = position["from_period"]
    von_sek = uhr_in_sekunden(position["from"])
    if position["to"] is None:
        bis_periode = max(perioden_ende)            # bis zum Abpfiff der letzten Periode
        bis_sek = perioden_ende[bis_periode]
    else:
        bis_periode = position["to_period"]
        bis_sek = uhr_in_sekunden(position["to"])

    summe = 0
    for periode in range(von_periode, bis_periode + 1):
        beginn = von_sek if periode == von_periode else PERIODEN_START_SEK[periode]
        ende = bis_sek if periode == bis_periode else perioden_ende[periode]
        summe += max(0, ende - beginn)
    return summe


def _anzeigename(zeile) -> str:
    """Bekannter Name des Spielers: StatsBomb-Spitzname, falls vorhanden, sonst voller Name."""
    spitzname = getattr(zeile, "player_nickname", None)
    return spitzname if isinstance(spitzname, str) and spitzname else zeile.player_name


def spielminuten(aufstellungen: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Spielminuten je Spieler und Spiel (beide Teams).

    Spalten: match_id, team, player_id, player_name, anzeigename (StatsBomb-Spitzname,
    sonst voller Name – z. B. „Álex Grimaldo“), minuten, eingesetzt, startelf,
    hauptposition (Position mit der meisten Einsatzzeit), platzverweis.
    Kaderspieler ohne Einsatz bleiben mit 0 Minuten erhalten (wichtig für die DQ-Prüfung).

    Korrektur nach Spielregel: Nach einem Platzverweis zählen keine weiteren Abschnitte.
    In den StatsBomb-Rohdaten erhält der vom Platz gestellte Spieler teils einen neuen
    Abschnitt „Tactical Shift … Final Whistle“ – das würde ihm Minuten gutschreiben, die
    er nicht gespielt hat. Die DQ-Regel ``positionsabschnitte_chronologisch`` meldet diese
    Rohdatenfehler weiterhin.
    """
    enden = periodenende(events)
    ende_je_spiel = {m: dict(zip(g["period"], g["ende_sek"])) for m, g in enden.groupby("match_id")}

    zeilen = []
    for zeile in aufstellungen.itertuples(index=False):
        positionen = zeile.positions if isinstance(zeile.positions, list) else []
        zeit_je_position: dict[str, int] = {}
        for pos in positionen:
            sek = einsatz_sekunden(pos, ende_je_spiel[zeile.match_id])
            zeit_je_position[pos["position"]] = zeit_je_position.get(pos["position"], 0) + sek
            if pos["end_reason"] in PLATZVERWEIS_GRUENDE:
                break                                   # vom Platz gestellt: keine Rückkehr
        gesamt_sek = sum(zeit_je_position.values())
        zeilen.append({
            "match_id": zeile.match_id,
            "team": zeile.team,
            "player_id": zeile.player_id,
            "player_name": zeile.player_name,
            "anzeigename": _anzeigename(zeile),
            "minuten": round(gesamt_sek / 60, 2),
            "eingesetzt": bool(positionen),
            "startelf": any(p["start_reason"] == "Starting XI" for p in positionen),
            "hauptposition": max(zeit_je_position, key=zeit_je_position.get) if zeit_je_position else None,
            "platzverweis": any(p["end_reason"] in PLATZVERWEIS_GRUENDE for p in positionen),
        })
    return pd.DataFrame(zeilen)


def saisonminuten(spielminuten_df: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Saisonsumme je Spieler eines Teams, absteigend nach Minuten.

    Spalten: player_id, player_name, anzeigename, minuten, einsaetze, startelf, hauptposition,
    ausreichend_minuten (True ab config.MIN_MINUTEN – Voraussetzung für Pro-90-Werte).
    """
    df = spielminuten_df[(spielminuten_df["team"] == team) & spielminuten_df["eingesetzt"]]
    if "anzeigename" not in df.columns:
        df = df.assign(anzeigename=df["player_name"])
    saison = (df.groupby(["player_id", "player_name"], as_index=False)
                .agg(anzeigename=("anzeigename", "first"),
                     minuten=("minuten", "sum"),
                     einsaetze=("match_id", "nunique"),
                     startelf=("startelf", "sum"),
                     hauptposition=("hauptposition", lambda s: s.mode().iat[0])))
    saison["minuten"] = saison["minuten"].round(1)
    saison["ausreichend_minuten"] = saison["minuten"] >= config.MIN_MINUTEN
    return saison.sort_values("minuten", ascending=False).reset_index(drop=True)


def transformiere(daten: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Gesamter Transform-Schritt: aufbereitete Events + Spielminuten (je Spiel und Saison)."""
    events = transformiere_events(daten["events"])
    minuten = spielminuten(daten["aufstellungen"], daten["events"])
    return {**daten, "events": events, "spielminuten": minuten,
            "saisonminuten": saisonminuten(minuten)}
