"""Kennzahlen: fachlich definierte Messgrößen für Spielaufbau, Pressing und Spieler.

Jede Kennzahl ist im Docstring definiert (Was wird gezählt? Welche Schwellen? Quelle?)
und im README erklärt.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from analyse import config

# Mittelpunkt des gegnerischen Tores im StatsBomb-System (Yards).
# In den Event-Daten spielt jedes Team immer von links nach rechts → Tor bei x = 120.
TOR_X = config.FELD_LAENGE
TOR_Y = config.FELD_BREITE / 2
MITTELLINIE_X = config.FELD_LAENGE / 2


# --- Progressive Pässe -------------------------------------------------------------

def distanz_zum_tor_m(x: pd.Series, y: pd.Series) -> pd.Series:
    """Luftlinie vom Punkt (x, y) zur Tormitte in Metern (StatsBomb-Yards × 0,9144)."""
    return np.hypot(TOR_X - x, TOR_Y - y) * config.YARD_IN_METER


def ist_pass_aus_dem_spiel_angekommen(events: pd.DataFrame) -> pd.Series:
    """True für angekommene Pässe aus dem laufenden Spiel.

    - Pass: ``type == "Pass"``
    - angekommen: StatsBomb lässt ``pass_outcome`` bei erfolgreichen Pässen leer;
      jeder Eintrag (Incomplete, Out, Pass Offside, Unknown, Injury Clearance) heißt
      „nicht angekommen“.
    - aus dem Spiel: ``pass_type`` ist keine Standardsituation
      (Ecke, Freistoß, Einwurf, Abstoß, Anstoß – siehe config.AUSGESCHLOSSENE_PASSTYPEN).
      Pässe nach Ballgewinn (``Recovery``/``Interception``) zählen als Spielpässe.
    """
    return ((events["type"] == "Pass")
            & events["pass_outcome"].isna()
            & ~events["pass_type"].isin(config.AUSGESCHLOSSENE_PASSTYPEN))


def ist_progressiver_pass(events: pd.DataFrame) -> pd.Series:
    """True für progressive Pässe nach der Wyscout-Definition.

    Definition (Wyscout Glossary, „Progressive pass“): Ein Pass ist progressiv, wenn er
    den Ball dem gegnerischen Tor um mindestens folgende Distanz näher bringt:

    ==========================================  ===========
    Start und Ende                               Raumgewinn
    ==========================================  ===========
    beide in der eigenen Hälfte                  ≥ 30 m
    Start eigene, Ende gegnerische Hälfte        ≥ 15 m
    beide in der gegnerischen Hälfte             ≥ 10 m
    ==========================================  ===========

    Raumgewinn = Distanz(Start, Tormitte) − Distanz(Ende, Tormitte), in Metern.
    Die Schwelle sinkt nach vorne, weil Raum nahe am gegnerischen Tor knapper und
    wertvoller ist. Ein Pass zurück über die Mittellinie ist nie progressiv.

    Projekt-Festlegungen:
    - Bezugspunkt für „näher zum Tor“ ist die Tormitte (Wyscout nennt keinen Bezugspunkt).
    - Abweichend von Wyscout (zählt auch versuchte Pässe) zählen nur angekommene Pässe
      aus dem laufenden Spiel (siehe :func:`ist_pass_aus_dem_spiel_angekommen`).
    """
    return ist_pass_aus_dem_spiel_angekommen(events) & _raumgewinn_progressiv(events)


def _raumgewinn_progressiv(events: pd.DataFrame) -> pd.Series:
    """Wyscout-Schwellen (30 / 15 / 10 m) für den Raumgewinn von (x, y) nach (end_x, end_y).

    Gemeinsame Grundlage für progressive Pässe und progressive Ballführungen.
    """
    gewinn = distanz_zum_tor_m(events["x"], events["y"]) - distanz_zum_tor_m(events["end_x"], events["end_y"])
    start_eigene = events["x"] < MITTELLINIE_X
    ende_eigene = events["end_x"] < MITTELLINIE_X

    schwelle = pd.Series(np.nan, index=events.index)          # NaN = nie progressiv
    schwelle[start_eigene & ende_eigene] = config.PROGRESSIV_EIGENE_HAELFTE_M
    schwelle[start_eigene & ~ende_eigene] = config.PROGRESSIV_UEBER_MITTE_M
    schwelle[~start_eigene & ~ende_eigene] = config.PROGRESSIV_GEGNER_HAELFTE_M

    # Winzige Toleranz gegen Rundungsfehler der Gleitkommarechnung genau an der Schwelle
    return gewinn >= schwelle - 1e-9


def pro_90(anzahl: pd.Series, minuten: pd.Series, ausreichend: pd.Series) -> pd.Series:
    """Wert pro 90 Minuten = Anzahl / Minuten × 90.

    Nur für Spieler mit ausreichend Einsatzzeit (config.MIN_MINUTEN); sonst NaN,
    damit Kurzeinsätze keine extremen Ausreißer erzeugen.
    """
    return (anzahl / minuten * 90).where(ausreichend)


def progressive_paesse_pro_spieler(events: pd.DataFrame, saisonminuten: pd.DataFrame,
                                   team: str = config.TEAM) -> pd.DataFrame:
    """Progressive Pässe je Spieler eines Teams über die Saison.

    Spalten: player_id, player_name, anzeigename, hauptposition, minuten, ausreichend_minuten,
    paesse_aus_dem_spiel (angekommen), progressive_paesse, anteil_progressiv
    (progressive / angekommene Spielpässe), progressive_paesse_pro_90.
    Sortiert nach progressive_paesse_pro_90 (Spieler unter Mindestminuten am Ende).
    """
    team_events = events[events["team"] == team]
    spielpass = ist_pass_aus_dem_spiel_angekommen(team_events)
    progressiv = ist_progressiver_pass(team_events)

    zaehlung = (team_events.assign(spielpass=spielpass, progressiv=progressiv)
                .groupby("player_id")
                .agg(paesse_aus_dem_spiel=("spielpass", "sum"),
                     progressive_paesse=("progressiv", "sum")))

    df = saisonminuten.merge(zaehlung, on="player_id", how="left")
    if "anzeigename" not in df.columns:
        df["anzeigename"] = df["player_name"]
    df[["paesse_aus_dem_spiel", "progressive_paesse"]] = (
        df[["paesse_aus_dem_spiel", "progressive_paesse"]].fillna(0).astype(int))
    df["anteil_progressiv"] = (df["progressive_paesse"]
                               / df["paesse_aus_dem_spiel"].replace(0, np.nan)).round(3)
    df["progressive_paesse_pro_90"] = pro_90(df["progressive_paesse"], df["minuten"],
                                             df["ausreichend_minuten"]).round(2)
    spalten = ["player_id", "player_name", "anzeigename", "hauptposition", "minuten", "ausreichend_minuten",
               "paesse_aus_dem_spiel", "progressive_paesse", "anteil_progressiv",
               "progressive_paesse_pro_90"]
    return (df[spalten].sort_values("progressive_paesse_pro_90", ascending=False, na_position="last")
            .reset_index(drop=True))


# --- Progressive Ballführungen -------------------------------------------------------

def ist_progressive_ballfuehrung(events: pd.DataFrame) -> pd.Series:
    """True für progressive Ballführungen nach der Wyscout-Definition („Progressive run“).

    Eine Ballführung (StatsBomb ``type == "Carry"``: der Spieler bewegt sich mit dem Ball
    am Fuß) ist progressiv, wenn sie den Ball dem Tor so weit näher bringt wie ein
    progressiver Pass: ≥ 30 m (eigene Hälfte), ≥ 15 m (über die Mittellinie),
    ≥ 10 m (gegnerische Hälfte). Bezugspunkt ist die Tormitte.

    Quelle: Wyscout Glossary, „Progressive run“ – https://dataglossary.wyscout.com/progressive_run/
    """
    return (events["type"] == "Carry") & _raumgewinn_progressiv(events)


def progressive_ballfuehrungen_pro_spieler(events: pd.DataFrame, saisonminuten: pd.DataFrame,
                                           team: str = config.TEAM) -> pd.DataFrame:
    """Progressive Ballführungen je Spieler (gesamt und pro 90), sortiert nach pro 90."""
    team_events = events[events["team"] == team]
    zaehlung = (team_events.assign(prog=ist_progressive_ballfuehrung(team_events),
                                   carry=team_events["type"] == "Carry")
                .groupby("player_id")
                .agg(ballfuehrungen=("carry", "sum"), progressive_ballfuehrungen=("prog", "sum")))
    df = saisonminuten.merge(zaehlung, on="player_id", how="left")
    if "anzeigename" not in df.columns:
        df["anzeigename"] = df["player_name"]
    df[["ballfuehrungen", "progressive_ballfuehrungen"]] = (
        df[["ballfuehrungen", "progressive_ballfuehrungen"]].fillna(0).astype(int))
    df["progressive_ballfuehrungen_pro_90"] = pro_90(
        df["progressive_ballfuehrungen"], df["minuten"], df["ausreichend_minuten"]).round(2)
    spalten = ["player_id", "player_name", "anzeigename", "hauptposition", "minuten",
               "ausreichend_minuten", "ballfuehrungen", "progressive_ballfuehrungen",
               "progressive_ballfuehrungen_pro_90"]
    return (df[spalten].sort_values("progressive_ballfuehrungen_pro_90", ascending=False,
                                    na_position="last").reset_index(drop=True))


# --- Zonen ---------------------------------------------------------------------------

def zone(x: pd.Series, y: pd.Series) -> pd.DataFrame:
    """Ordnet Koordinaten einer von 15 Zonen zu: 3 Drittel (Länge) × 5 Kanäle (Breite).

    Drittel: Aufbau- (x < 40), Mittel- (40–80), Angriffsdrittel (≥ 80).
    Kanäle an Strafraum- und Torraumlinien: Flügel (y < 18 bzw. ≥ 62), Halbraum
    (18–30 bzw. 50–62), Zentrum (30–50). Grenzwerte gehören zur Zone rechts davon.
    Die Halbräume sind die Kanäle zwischen Flügel und Zentrum – ein zentraler Begriff
    der Positionsspiel-Lehre, weil Spieler dort gleichzeitig Pass- und Schusswinkel haben.
    """
    drittel = pd.cut(x, [-np.inf, *config.DRITTEL_GRENZEN_X, np.inf], right=False,
                     labels=config.DRITTEL_NAMEN)
    kanal = pd.cut(y, [-np.inf, *config.KANAL_GRENZEN_Y, np.inf], right=False,
                   labels=config.KANAL_NAMEN)
    return pd.DataFrame({"drittel": drittel, "kanal": kanal}, index=x.index)


def ballfuehrungen_nach_zonen(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Ballführungen und progressive Ballführungen je Startzone (alle 15 Zonen, auch leere).

    Spalten: drittel, kanal, ballfuehrungen, progressive_ballfuehrungen,
    anteil_an_progressiven (Anteil der Zone an allen progressiven Ballführungen des Teams).
    """
    carries = events[(events["team"] == team) & (events["type"] == "Carry")]
    df = zone(carries["x"], carries["y"]).assign(prog=ist_progressive_ballfuehrung(carries))
    tabelle = (df.groupby(["drittel", "kanal"], observed=False)
                 .agg(ballfuehrungen=("prog", "size"), progressive_ballfuehrungen=("prog", "sum"))
                 .reset_index())
    tabelle["progressive_ballfuehrungen"] = tabelle["progressive_ballfuehrungen"].astype(int)
    gesamt = tabelle["progressive_ballfuehrungen"].sum()
    tabelle["anteil_an_progressiven"] = (tabelle["progressive_ballfuehrungen"] / gesamt).round(3) if gesamt else 0.0
    return tabelle


# --- Passnetzwerk --------------------------------------------------------------------

def startelf_phasen(events: pd.DataFrame, team: str = config.TEAM) -> pd.Series:
    """True für Events, die vor dem ersten Wechsel des Teams im jeweiligen Spiel liegen.

    Warum nur bis zum ersten Wechsel? Ein Passnetzwerk zeigt das Zusammenspiel einer festen
    Elf. Nach Wechseln stehen andere Spieler auf dem Platz, die Durchschnittspositionen
    würden verwischen. Die Reihenfolge der Events liefert die StatsBomb-Spalte ``index``.
    """
    wechsel = events[(events["team"] == team) & (events["type"] == "Substitution")]
    erster_wechsel = wechsel.groupby("match_id")["index"].min()
    grenze = events["match_id"].map(erster_wechsel).fillna(np.inf)   # ohne Wechsel: ganzes Spiel
    return events["index"] < grenze


def passnetzwerk(events: pd.DataFrame, spielminuten: pd.DataFrame, team: str = config.TEAM,
                 min_starts: int = config.STAMMSPIELER_MIN_STARTS) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Saison-Passnetzwerk eines Teams aus allen Startelf-Phasen (Anpfiff bis erster Wechsel).

    Knoten (Spieler): Stammspieler, d. h. mindestens ``min_starts`` Startelf-Einsätze
    (Standard: die Hälfte der Spiele). Eine feste Zahl von 11 wäre irreführend: Teilen sich
    zwei Spieler eine Rolle über die Saison, fiele sonst eine ganze Position weg.
    Position = Durchschnitt aller Orte, an denen der
    Spieler in Startelf-Phasen einen Pass aus dem Spiel gespielt oder angenommen hat.
    ``paesse`` = Anzahl seiner angekommenen Pässe aus dem Spiel in diesen Phasen.

    Kanten (Verbindungen): angekommene Pässe aus dem Spiel zwischen zwei Knoten-Spielern,
    beide Richtungen zusammengezählt (A→B + B→A).

    Rückgabe: (knoten, kanten). Knoten-Spalten: player_id, x, y, paesse, starts.
    Kanten-Spalten: spieler_a, spieler_b, paesse (spieler_a < spieler_b).
    """
    team_minuten = spielminuten[spielminuten["team"] == team]
    starts = team_minuten.groupby("player_id")["startelf"].sum()
    spieler = starts[starts >= min_starts].index

    phase = events[startelf_phasen(events, team) & (events["team"] == team)]
    paesse = phase[ist_pass_aus_dem_spiel_angekommen(phase)
                   & phase["player_id"].isin(spieler) & phase["pass_recipient_id"].isin(spieler)]
    annahmen = phase[(phase["type"] == "Ball Receipt*") & phase["ball_receipt_outcome"].isna()
                     & phase["player_id"].isin(spieler)]

    # Durchschnittsposition aus Pass-Startorten und Annahmeorten
    orte = pd.concat([paesse[["player_id", "x", "y"]], annahmen[["player_id", "x", "y"]]])
    knoten = orte.groupby("player_id")[["x", "y"]].mean()
    knoten["paesse"] = paesse.groupby("player_id").size()
    knoten = knoten.fillna({"paesse": 0}).astype({"paesse": int})
    knoten["starts"] = starts.reindex(knoten.index).astype(int)
    knoten = knoten.reset_index()

    paar = pd.DataFrame({"spieler_a": paesse[["player_id", "pass_recipient_id"]].min(axis=1).astype(int),
                         "spieler_b": paesse[["player_id", "pass_recipient_id"]].max(axis=1).astype(int)})
    kanten = (paar.groupby(["spieler_a", "spieler_b"]).size().rename("paesse")
              .reset_index().sort_values("paesse", ascending=False, ignore_index=True))
    return knoten, kanten
