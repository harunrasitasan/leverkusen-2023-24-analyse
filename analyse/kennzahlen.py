"""Kennzahlen: fachlich definierte Messgrößen für Spielaufbau, Pressing und Spieler.

Jede Kennzahl ist im Docstring definiert (Was wird gezählt? Welche Schwellen? Quelle?)
und im README (Kurzfassung) sowie in docs/methodik.md ausführlich erklärt.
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


# --- Pressing: PPDA ------------------------------------------------------------------

def ist_ppda_defensivaktion(events: pd.DataFrame) -> pd.Series:
    """True für Defensivaktionen im Sinne der PPDA (siehe config.PPDA_AKTIONEN).

    Tackling (Duel/Tackle), Interception, verlorener Bodenzweikampf (Dribbled Past) und Foul.
    """
    tackling = (events["type"] == "Duel") & (events["duel_type"] == "Tackle")
    andere = events["type"].isin(["Interception", "Dribbled Past", "Foul Committed"])
    return tackling | andere


def ppda_je_spiel(events: pd.DataFrame, pressendes_team: str = config.TEAM) -> pd.DataFrame:
    """PPDA (Passes per Defensive Action) des pressenden Teams je Spiel.

    Definition: PPDA = gegnerische Pässe in der Pressing-Zone ÷ eigene Defensivaktionen in
    derselben Zone. Die Zone sind die vorderen 60 % des Feldes aus Sicht des pressenden
    Teams – für **beide** Werte:

    - gegnerische Pässe: aus dem laufenden Spiel (ohne Standards), angekommen oder nicht,
      mit Startpunkt in den hinteren 60 % des Gegners (x < 72 aus Gegnersicht)
    - Defensivaktionen: Tacklings, Interceptions, verlorene Bodenzweikämpfe, Fouls des
      pressenden Teams mit x ≥ 48 (aus eigener Sicht)

    Lesart: Wie viele Pässe lässt ein Team den Gegner im Aufbau spielen, bevor es
    eingreift? **Niedriger = intensiveres Pressing.**
    Quellen: Colin Trainor (2014), „Defensive Metrics: Measuring the Intensity of a High Press“
    (StatsBomb-Blog, heute https://www.hudl.com/blog/defensive-metrics-measuring-the-intensity-of-a-high-press);
    Wyscout Glossary „PPDA“ – https://dataglossary.wyscout.com/ppda/

    Hinweis zu den Koordinaten: StatsBomb speichert jedes Event aus Sicht des ausführenden
    Teams (Angriff nach rechts). Deshalb x < 72 für Gegnerpässe und x ≥ 48 für eigene Aktionen
    – beides beschreibt dieselbe Fläche des Platzes.

    Spalten: match_id, gegnerpaesse, defensivaktionen, ppda.
    """
    grenze_eigen = config.FELD_LAENGE * (1 - config.PPDA_ZONE_ANTEIL)   # 48
    grenze_gegner = config.FELD_LAENGE * config.PPDA_ZONE_ANTEIL        # 72
    spiele = events.loc[events["team"] == pressendes_team, "match_id"].unique()
    im_spiel = events[events["match_id"].isin(spiele)]

    gegner = im_spiel[im_spiel["team"] != pressendes_team]
    paesse = gegner[(gegner["type"] == "Pass")
                    & ~gegner["pass_type"].isin(config.AUSGESCHLOSSENE_PASSTYPEN)
                    & (gegner["x"] < grenze_gegner)]
    eigen = im_spiel[im_spiel["team"] == pressendes_team]
    aktionen = eigen[ist_ppda_defensivaktion(eigen) & (eigen["x"] >= grenze_eigen)]

    df = pd.DataFrame({"gegnerpaesse": paesse.groupby("match_id").size(),
                       "defensivaktionen": aktionen.groupby("match_id").size()})
    df = df.reindex(spiele).fillna(0).astype(int)
    df["ppda"] = (df["gegnerpaesse"] / df["defensivaktionen"].replace(0, np.nan)).round(2)
    return df.rename_axis("match_id").reset_index()


def ppda_saison(ppda_spiele: pd.DataFrame) -> float:
    """Saison-PPDA = Summe aller Pässe ÷ Summe aller Aktionen (nicht Mittelwert der Spiele).

    So zählt jedes Spiel mit seinem tatsächlichen Gewicht; ein Mittelwert von Quotienten
    würde Spiele mit wenigen Aktionen überbewerten.
    """
    return round(ppda_spiele["gegnerpaesse"].sum() / ppda_spiele["defensivaktionen"].sum(), 2)


# --- Pressing: Pressures und Gegenpressing ------------------------------------------

def pressures_nach_zonen(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Pressures (StatsBomb: Spieler setzt den ballführenden Gegner unter Druck) je Zone.

    Spalten: drittel, kanal, pressures, davon_gegenpressing, anteil (an allen Pressures).
    Gegenpressing = StatsBomb-Merkmal ``counterpress``: Pressure innerhalb von 5 Sekunden
    nach einem eigenen Ballverlust aus dem Spiel.
    """
    p = events[(events["team"] == team) & (events["type"] == "Pressure")]
    df = zone(p["x"], p["y"]).assign(gegenpressing=p["counterpress"].fillna(False).astype(bool))
    tabelle = (df.groupby(["drittel", "kanal"], observed=False)
                 .agg(pressures=("gegenpressing", "size"), davon_gegenpressing=("gegenpressing", "sum"))
                 .reset_index())
    tabelle["davon_gegenpressing"] = tabelle["davon_gegenpressing"].astype(int)
    gesamt = tabelle["pressures"].sum()
    tabelle["anteil"] = (tabelle["pressures"] / gesamt).round(3) if gesamt else 0.0
    return tabelle


def pressing_kennzahlen(events: pd.DataFrame, spielminuten: pd.DataFrame,
                        team: str = config.TEAM) -> dict[str, float]:
    """Kompakte Team-Kennzahlen zu Pressures.

    - pressures_pro_spiel
    - anteil_angriffsdrittel: Anteil der Pressures im Angriffsdrittel (x ≥ 80)
    - anteil_gegenpressing: Anteil der Pressures mit counterpress = True
    """
    p = events[(events["team"] == team) & (events["type"] == "Pressure")]
    spiele = events.loc[events["team"] == team, "match_id"].nunique()
    return {
        "pressures": int(len(p)),
        "pressures_pro_spiel": round(len(p) / spiele, 1),
        "anteil_angriffsdrittel": round((p["x"] >= config.DRITTEL_GRENZEN_X[1]).mean(), 3),
        "anteil_gegenpressing": round(p["counterpress"].fillna(False).astype(bool).mean(), 3),
    }


# --- Pressing: Ballgewinne und High Turnovers --------------------------------------

def ballgewinne(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Alle Ballgewinne eines Teams aus dem laufenden Spiel – eine Zeile je Ballgewinn.

    Definition: Ein Ballgewinn ist der Beginn eines eigenen Ballbesitzes (StatsBomb-Spalte
    ``possession``), wenn
    - der vorherige Ballbesitz beim Gegner lag und
    - der Ballbesitz aus dem Spiel entsteht (``play_pattern`` Regular Play, From Counter,
      From Keeper) – nicht durch Einwurf, Freistoß, Ecke, Abstoß oder Anstoß.
    Ort = erstes eigenes Event mit Koordinate in diesem Ballbesitz.

    Warum über Ballbesitze statt über einzelne Events (Ball Recovery, Interception, Tackling)?
    So wird jeder Ballgewinn genau einmal gezählt, egal durch welche Aktion er entstand.

    Zusätzliche Spalten:
    - ``distanz_tor_m``: Distanz zur gegnerischen Tormitte
    - ``high_turnover``: Ballgewinn höchstens 40 m vor dem gegnerischen Tor
      (Definition Opta / The Analyst „High Turnovers“ –
      https://theanalyst.com/2021/03/possessions-and-sequences-in-football)
    - ``mit_schuss``: dieser Ballbesitz endete mit einem eigenen Schuss
    - ``torwart``: die erste eigene Aktion führt der Torwart aus (StatsBomb-Spalte
      ``position`` = Goalkeeper), z. B. Parade, gefangene Flanke oder aufgenommener Ball.
      Das ist Torwartarbeit, kein Pressing; die Zonenverteilung zählt deshalb nur Feldspieler.
    """
    ev = events.sort_values(["match_id", "index"])
    besitz = (ev.groupby(["match_id", "possession"], as_index=False)
                .agg(besitz_team=("possession_team", "first"), spielmuster=("play_pattern", "first")))
    besitz["vorher_team"] = besitz.groupby("match_id")["besitz_team"].shift()
    gewonnen = besitz[(besitz["besitz_team"] == team) & (besitz["vorher_team"].notna())
                      & (besitz["vorher_team"] != team)
                      & besitz["spielmuster"].isin(config.BALLGEWINN_SPIELMUSTER)]

    eigene = ev[(ev["team"] == team) & ev["x"].notna()]
    if "position" not in eigene:
        eigene = eigene.assign(position=None)
    ort = eigene.groupby(["match_id", "possession"], as_index=False).first()[
        ["match_id", "possession", "type", "x", "y", "player_id", "position"]]
    schuss = (ev[(ev["team"] == team) & (ev["type"] == "Shot")]
              .groupby(["match_id", "possession"]).size().rename("schuesse").reset_index())

    df = (gewonnen.merge(ort, on=["match_id", "possession"], how="inner")
                  .merge(schuss, on=["match_id", "possession"], how="left"))
    df["distanz_tor_m"] = distanz_zum_tor_m(df["x"], df["y"]).round(1)
    df["high_turnover"] = df["distanz_tor_m"] <= config.HIGH_TURNOVER_DISTANZ_M
    df["mit_schuss"] = df["schuesse"].fillna(0) > 0
    df["torwart"] = df["position"] == config.TORWART_POSITION
    return df.drop(columns=["schuesse", "besitz_team", "vorher_team", "position"]).rename(
        columns={"type": "erstes_event"})


def ballgewinne_nach_zonen(gewinne: pd.DataFrame) -> pd.DataFrame:
    """Ballgewinne je Zone – nur Feldspieler. Spalten: drittel, kanal, ballgewinne, anteil.

    Ballgewinne mit ``torwart = True`` (Parade, gefangene Flanke …) zählen nicht: Sie sind
    Torwartarbeit, kein Pressing, und würden das eigene Drittel aufblähen.
    """
    if "torwart" in gewinne:
        gewinne = gewinne[~gewinne["torwart"].astype(bool)]
    df = zone(gewinne["x"], gewinne["y"])
    tabelle = df.groupby(["drittel", "kanal"], observed=False).size().rename("ballgewinne").reset_index()
    gesamt = tabelle["ballgewinne"].sum()
    tabelle["anteil"] = (tabelle["ballgewinne"] / gesamt).round(3) if gesamt else 0.0
    return tabelle


def ballgewinn_kennzahlen(gewinne: pd.DataFrame, anzahl_spiele: int) -> dict[str, float]:
    """Team-Kennzahlen zu Ballgewinnen und High Turnovers.

    Anzahl und High Turnovers zählen alle Ballgewinne. Die Verteilung über das Feld
    (``*_feldspieler``) zählt nur Ballgewinne von Feldspielern – sonst würden Paraden und
    gefangene Flanken des Torwarts das eigene Drittel aufblähen.
    """
    ht = gewinne[gewinne["high_turnover"]]
    feld = gewinne[~gewinne["torwart"]]
    drittel = zone(feld["x"], feld["y"])["drittel"].astype(str)
    anteil = lambda name: round((drittel == name).mean(), 3) if len(feld) else 0.0
    return {
        "ballgewinne": int(len(gewinne)),
        "ballgewinne_pro_spiel": round(len(gewinne) / anzahl_spiele, 1),
        "torwartaktionen": int(gewinne["torwart"].sum()),
        "ballgewinne_feldspieler": int(len(feld)),
        "anteil_gegnerische_haelfte_feldspieler": round((feld["x"] >= MITTELLINIE_X).mean(), 3)
                                                  if len(feld) else 0.0,
        "anteil_aufbaudrittel_feldspieler": anteil("Aufbaudrittel"),
        "anteil_mitteldrittel_feldspieler": anteil("Mitteldrittel"),
        "anteil_angriffsdrittel_feldspieler": anteil("Angriffsdrittel"),
        "high_turnovers": int(len(ht)),
        "high_turnovers_pro_spiel": round(len(ht) / anzahl_spiele, 1),
        "high_turnovers_mit_schuss": int(ht["mit_schuss"].sum()),
        "anteil_high_turnovers_mit_schuss": round(ht["mit_schuss"].mean(), 3) if len(ht) else 0.0,
    }


def ppda_gegner_je_spiel(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """PPDA der jeweiligen Gegner gegen ``team`` – wie stark wurde Leverkusen selbst angelaufen?

    Gleiche Definition wie :func:`ppda_je_spiel`, nur mit dem Gegner als pressendem Team.
    Spalten wie ppda_je_spiel plus ``gegner``.
    """
    teile = []
    for _, spiel in events.groupby("match_id"):
        gegner = sorted(set(spiel["team"].dropna()) - {team})
        if len(gegner) == 1:
            teile.append(ppda_je_spiel(spiel, gegner[0]).assign(gegner=gegner[0]))
    return pd.concat(teile, ignore_index=True)


# --- Schlüsselspieler: xG, xA und Profil pro 90 ---------------------------------------

def torgefahr_pro_spieler(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Schüsse, Tore, xG, npxG, xA, Schlüsselpässe und Assists je Spieler (Saisonsummen).

    Definitionen:
    - **xG (Expected Goals):** Wahrscheinlichkeit, dass ein Schuss zum Tor führt, aus dem
      StatsBomb-Modell (``shot_statsbomb_xg``; berücksichtigt u. a. Ort, Winkel, Körperteil,
      Position von Torwart und Verteidigern). Summe über alle Schüsse des Spielers.
    - **npxG:** xG ohne Elfmeter. Elfmeter haben ein festes hohes xG (≈ 0,78) und sagen
      wenig über das Herausspielen von Chancen; wer schießt, entscheidet der Trainer.
    - **xA (Expected Assists):** Summe des xG der Schüsse, die **direkt** aus einem Pass des
      Spielers entstehen (StatsBomb ``pass_assisted_shot_id``). Misst die Qualität der
      vorbereiteten Chancen – unabhängig davon, ob der Mitspieler trifft.
      Standards (Ecken, Freistöße) zählen hier mit: Auch sie bereiten Chancen vor.
    - **Schlüsselpass:** Pass, nach dem direkt ein Schuss folgt.
    - **Tore / Assists:** tatsächliche Tore (ohne Eigentore) und torvorbereitende Pässe.
    """
    ev = events[events["team"] == team]
    schuesse = ev[ev["type"] == "Shot"].assign(
        tor=lambda d: d["shot_outcome"] == "Goal",
        elfmeter=lambda d: d["shot_type"] == "Penalty")
    schuesse = schuesse.assign(np_xg=schuesse["shot_statsbomb_xg"].where(~schuesse["elfmeter"], 0.0),
                               np_tor=schuesse["tor"] & ~schuesse["elfmeter"])
    schuss = (schuesse.groupby("player_id")
              .agg(schuesse=("id", "size"), tore=("tor", "sum"), np_tore=("np_tor", "sum"),
                   xg=("shot_statsbomb_xg", "sum"), npxg=("np_xg", "sum")))

    xg_je_schuss = schuesse.set_index("id")["shot_statsbomb_xg"]
    vorlagen = ev[(ev["type"] == "Pass") & ev["pass_assisted_shot_id"].notna()]
    vorlagen = vorlagen.assign(xa=vorlagen["pass_assisted_shot_id"].map(xg_je_schuss).fillna(0.0),
                               assist=vorlagen["pass_goal_assist"].fillna(False).astype(bool))
    pass_teil = (vorlagen.groupby("player_id")
                 .agg(schluesselpaesse=("id", "size"), assists=("assist", "sum"), xa=("xa", "sum")))

    df = schuss.join(pass_teil, how="outer").fillna(0)
    ganzzahlig = ["schuesse", "tore", "np_tore", "schluesselpaesse", "assists"]
    df[ganzzahlig] = df[ganzzahlig].astype(int)
    df[["xg", "npxg", "xa"]] = df[["xg", "npxg", "xa"]].round(2)
    return df.reset_index()


def spielerprofile(saisonminuten: pd.DataFrame, torgefahr: pd.DataFrame,
                   prog_paesse: pd.DataFrame, prog_ballfuehrungen: pd.DataFrame,
                   events: pd.DataFrame, gewinne: pd.DataFrame,
                   team: str = config.TEAM) -> pd.DataFrame:
    """Profil je Spieler mit Saisonwerten und Werten pro 90 Minuten.

    Pro-90-Werte (Spalten ``*_p90``) nur für Spieler mit mindestens config.MIN_MINUTEN
    Minuten, sonst NaN. Kennzahlen:
    npxG, xA, npxG + xA, Schlüsselpässe, progressive Pässe, progressive Ballführungen,
    Pressures (StatsBomb-Event „Pressure“) und Ballgewinne (erste Aktion eines eigenen
    Ballbesitzes nach Ballverlust des Gegners, siehe :func:`ballgewinne`).
    """
    pressures = (events[(events["team"] == team) & (events["type"] == "Pressure")]
                 .groupby("player_id").size().rename("pressures"))
    gewinne_je = gewinne.groupby("player_id").size().rename("ballgewinne")

    df = (saisonminuten
          .merge(torgefahr, on="player_id", how="left")
          .merge(prog_paesse[["player_id", "progressive_paesse"]], on="player_id", how="left")
          .merge(prog_ballfuehrungen[["player_id", "progressive_ballfuehrungen"]], on="player_id", how="left")
          .merge(pressures, left_on="player_id", right_index=True, how="left")
          .merge(gewinne_je, left_on="player_id", right_index=True, how="left"))
    if "anzeigename" not in df.columns:
        df["anzeigename"] = df["player_name"]
    zaehl = ["schuesse", "tore", "np_tore", "schluesselpaesse", "assists", "progressive_paesse",
             "progressive_ballfuehrungen", "pressures", "ballgewinne"]
    df[zaehl] = df[zaehl].fillna(0).astype(int)
    df[["xg", "npxg", "xa"]] = df[["xg", "npxg", "xa"]].fillna(0.0)
    df["npxg_plus_xa"] = (df["npxg"] + df["xa"]).round(2)

    for spalte in ["npxg", "xa", "npxg_plus_xa", "schluesselpaesse", "progressive_paesse",
                   "progressive_ballfuehrungen", "pressures", "ballgewinne"]:
        df[f"{spalte}_p90"] = pro_90(df[spalte], df["minuten"], df["ausreichend_minuten"]).round(2)
    return df.sort_values("npxg_plus_xa_p90", ascending=False, na_position="last").reset_index(drop=True)


# --- Vergleich mit den Gegnern ----------------------------------------------------------

# Kennzahlen des Teamvergleichs: (Spalte, Bezeichnung, Art, höher ist besser)
# Art „pro_spiel“: Summe ÷ Anzahl Spiele; „quote“: Summe Zähler ÷ Summe Nenner.
VERGLEICH_KENNZAHLEN = [
    ("passanteil", "Passanteil (Ballbesitz)", "quote", True),
    ("passquote", "Passquote", "quote", True),
    ("progressive_paesse", "Progressive Pässe", "pro_spiel", True),
    ("progressive_ballfuehrungen", "Progressive Ballführungen", "pro_spiel", True),
    ("schuesse", "Schüsse", "pro_spiel", True),
    ("npxg", "npxG", "pro_spiel", True),
    ("tore", "Tore", "pro_spiel", True),
    ("ppda", "PPDA (niedriger = mehr Pressing)", "quote", False),
    ("pressures_je_100", "Pressures je 100 Gegnerpässe", "quote", True),
    ("ballgewinne_je_100", "Ballgewinne je 100 Gegnerpässe", "quote", True),
    ("high_turnovers", "High Turnovers", "pro_spiel", True),
]

# Zähler und Nenner der Quoten (für den Saisonwert Summe ÷ Summe)
_QUOTEN = {
    "passanteil": ("paesse_versucht", "paesse_beide"),
    "passquote": ("paesse_angekommen", "paesse_versucht"),
    "ppda": ("gegnerpaesse_zone", "defensivaktionen_zone"),
    "pressures_je_100": ("pressures", "gegnerpaesse"),
    "ballgewinne_je_100": ("ballgewinne", "gegnerpaesse"),
}
# Quoten, die als Wert je 100 angegeben werden
_JE_100 = {"pressures_je_100", "ballgewinne_je_100"}


def _teamwerte(spiel: pd.DataFrame, team: str) -> dict[str, float]:
    """Zählwerte eines Teams in einem Spiel (Grundlage für den Teamvergleich)."""
    ev = spiel[spiel["team"] == team]
    aus_dem_spiel = (ev["type"] == "Pass") & ~ev["pass_type"].isin(config.AUSGESCHLOSSENE_PASSTYPEN)
    schuesse = ev[ev["type"] == "Shot"]
    elfmeter = schuesse["shot_type"] == "Penalty"
    ppda = ppda_je_spiel(spiel, team).iloc[0]
    gewinne = ballgewinne(spiel, team)
    return {
        "paesse_versucht": int(aus_dem_spiel.sum()),
        "paesse_angekommen": int(ist_pass_aus_dem_spiel_angekommen(ev).sum()),
        "progressive_paesse": int(ist_progressiver_pass(ev).sum()),
        "progressive_ballfuehrungen": int(ist_progressive_ballfuehrung(ev).sum()),
        "schuesse": len(schuesse),
        "xg": float(schuesse["shot_statsbomb_xg"].sum()),
        "npxg": float(schuesse.loc[~elfmeter, "shot_statsbomb_xg"].sum()),
        "tore": int((schuesse["shot_outcome"] == "Goal").sum() + (ev["type"] == "Own Goal For").sum()),
        "gegnerpaesse_zone": int(ppda["gegnerpaesse"]),
        "defensivaktionen_zone": int(ppda["defensivaktionen"]),
        "pressures": int((ev["type"] == "Pressure").sum()),
        "ballgewinne": len(gewinne),
        "high_turnovers": int(gewinne["high_turnover"].sum()),
    }


def teamvergleich_je_spiel(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Dieselben Kennzahlen für ``team`` und seinen Gegner – eine Zeile je Spiel und Seite.

    Spalte ``seite``: „team“ oder „gegner“; ``team_name``: Name des Teams.
    Alle Kennzahlen folgen den Definitionen der Einzelfunktionen (progressive Pässe,
    PPDA, Ballgewinne …), damit beide Seiten exakt gleich gemessen werden.

    - **Passanteil:** eigene Pässe aus dem Spiel (versucht) ÷ Pässe beider Teams.
      Näherung für den Ballbesitz – wer mehr passt, hat länger den Ball.
    - **Passquote:** angekommene ÷ versuchte Pässe aus dem Spiel.
    - **Tore:** Tore aus Schüssen plus Eigentore des Gegners.
    - **Pressures / Ballgewinne je 100 Gegnerpässe:** ballbesitzbereinigt. Wer viel den Ball
      hat, kann wenig pressen; absolute Zahlen würden das Team mit weniger Ballbesitz
      bevorzugen. Bezugsgröße = Pässe des Gegners aus dem Spiel (versucht).
    """
    zeilen = []
    for match_id, spiel in events.groupby("match_id"):
        teams = sorted(set(spiel["team"].dropna()))
        if team not in teams or len(teams) != 2:
            continue
        gegner = next(t for t in teams if t != team)
        for seite, name in (("team", team), ("gegner", gegner)):
            zeilen.append({"match_id": match_id, "seite": seite, "team_name": name,
                           **_teamwerte(spiel, name)})
    df = pd.DataFrame(zeilen)
    df["paesse_beide"] = df.groupby("match_id")["paesse_versucht"].transform("sum")
    df["gegnerpaesse"] = df["paesse_beide"] - df["paesse_versucht"]
    for spalte, (zaehler, nenner) in _QUOTEN.items():
        faktor = 100 if spalte in _JE_100 else 1
        df[spalte] = (faktor * df[zaehler] / df[nenner].replace(0, np.nan)).round(3)
    df[["xg", "npxg"]] = df[["xg", "npxg"]].round(2)
    return df


def teamvergleich_saison(je_spiel: pd.DataFrame) -> pd.DataFrame:
    """Saisonvergleich: eine Zeile je Kennzahl mit Team- und Gegnerwert.

    - Werte „pro_spiel“: Summe ÷ Anzahl Spiele; Quoten: Summe Zähler ÷ Summe Nenner
      (wie beim PPDA-Saisonwert – sonst zählen Spiele mit kleinem Nenner zu stark).
    - ``spiele_besser``: in wie vielen Spielen das Team besser war als der Gegner
      (bei PPDA: niedriger). Gleichstand zählt nicht.

    Spalten: kennzahl, bezeichnung, team, gegner, hoeher_besser, spiele_besser, spiele.
    """
    team = je_spiel[je_spiel["seite"] == "team"].set_index("match_id").sort_index()
    gegner = je_spiel[je_spiel["seite"] == "gegner"].set_index("match_id").loc[team.index]
    n = len(team)

    def saisonwert(df, spalte, art):
        if art == "quote":
            zaehler, nenner = _QUOTEN[spalte]
            return (100 if spalte in _JE_100 else 1) * df[zaehler].sum() / df[nenner].sum()
        return df[spalte].sum() / n

    zeilen = []
    for spalte, bezeichnung, art, hoeher_besser in VERGLEICH_KENNZAHLEN:
        differenz = team[spalte] - gegner[spalte]
        besser = (differenz > 0) if hoeher_besser else (differenz < 0)
        zeilen.append({"kennzahl": spalte, "bezeichnung": bezeichnung,
                       "team": round(saisonwert(team, spalte, art), 3),
                       "gegner": round(saisonwert(gegner, spalte, art), 3),
                       "hoeher_besser": hoeher_besser,
                       "spiele_besser": int(besser.sum()), "spiele": n})
    return pd.DataFrame(zeilen)


# --- Spielstand und Schlussphase ------------------------------------------------------

# Beginn jeder Halbzeit auf der StatsBomb-Spieluhr in Sekunden (2. Halbzeit startet bei 45:00)
_HALBZEIT_START_SEK = {1: 0, 2: 45 * 60}

# Spielphasen für die Torverteilung: (Name, Halbzeit, Minute von, Minute bis ausschließlich)
SPIELPHASEN = [
    ("1.–15.", 1, 0, 15), ("16.–30.", 1, 15, 30), ("31.–45.", 1, 30, 45), ("45.+", 1, 45, 999),
    ("46.–60.", 2, 45, 60), ("61.–75.", 2, 60, 75), ("76.–90.", 2, 75, 90), ("90.+", 2, 90, 999),
]


def ist_tor_fuer(events: pd.DataFrame, team: str) -> pd.Series:
    """True für Events, die ``team`` ein Tor bringen: eigener Schuss mit Ergebnis „Goal“
    oder ein Eigentor des Gegners (StatsBomb-Event „Own Goal For“ beim begünstigten Team)."""
    eigen = events["team"] == team
    schuss_tor = (events["type"] == "Shot") & (events["shot_outcome"] == "Goal")
    return eigen & (schuss_tor | (events["type"] == "Own Goal For"))


def _tore(events: pd.DataFrame, team: str) -> pd.DataFrame:
    """Alle Tore eines Spiels mit Zeitpunkt und Richtung (+1 für team, −1 für den Gegner)."""
    spiel_teams = events.groupby("match_id")["team"].agg(lambda t: set(t.dropna()))
    fuer = ist_tor_fuer(events, team)
    gegen = pd.Series(False, index=events.index)
    for match_id, teams in spiel_teams.items():
        if team in teams and len(teams) == 2:
            gegner = next(t for t in teams if t != team)
            im_spiel = events["match_id"] == match_id
            gegen |= im_spiel & ist_tor_fuer(events, gegner)
    tore = events[fuer | gegen].assign(richtung=np.where(fuer[fuer | gegen], 1, -1))
    tore = tore.assign(sek=tore["minute"] * 60 + tore["second"])
    return tore[["match_id", "index", "period", "minute", "sek", "richtung"]]


def _stand_name(differenz) -> pd.Series:
    """Tordifferenz aus Teamsicht → Spielstand (Führung / Unentschieden / Rückstand)."""
    return pd.Series(np.select([differenz > 0, differenz < 0], ["Führung", "Rückstand"],
                               "Unentschieden"), index=getattr(differenz, "index", None))


def spielstand(events: pd.DataFrame, team: str = config.TEAM) -> pd.Series:
    """Spielstand aus Sicht von ``team`` zum Zeitpunkt jedes Events.

    Gezählt werden die Tore **vor** dem Event (Reihenfolge nach StatsBomb-``index``): Der
    Torschuss selbst gehört noch zum alten Spielstand, alles danach zum neuen.
    Rückgabe: Series („Führung“, „Unentschieden“, „Rückstand“) mit dem Index von ``events``.
    """
    tore = _tore(events, team)
    differenz = pd.Series(0, index=events.index)
    for t in tore.itertuples():
        nachher = (events["match_id"] == t.match_id) & (events["index"] > t.index)
        differenz[nachher] += t.richtung
    return _stand_name(differenz)


def minuten_je_spielstand(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Gespielte Minuten je Spiel und Spielstand (aus Sicht von ``team``).

    Jede Halbzeit läuft vom Anpfiff (Spieluhr 0:00 bzw. 45:00) bis zum letzten Event der
    Halbzeit und wird an den Toren geteilt. Nachspielzeit zählt also mit.
    Spalten: match_id, spielstand, minuten.
    """
    ende = (events.assign(sek=events["minute"] * 60 + events["second"])
            .groupby(["match_id", "period"])["sek"].max())
    tore = _tore(events, team)
    zeilen = []
    for (match_id, periode), ende_sek in ende.items():
        if periode not in _HALBZEIT_START_SEK:
            continue
        vorher = tore[(tore["match_id"] == match_id) & (tore["period"] < periode)]["richtung"].sum()
        in_halbzeit = tore[(tore["match_id"] == match_id) & (tore["period"] == periode)].sort_values("index")
        grenzen = [_HALBZEIT_START_SEK[periode], *in_halbzeit["sek"], ende_sek]
        richtungen = [0, *in_halbzeit["richtung"]]
        differenz = vorher
        for start, stop, richtung in zip(grenzen[:-1], grenzen[1:], richtungen):
            differenz += richtung
            zeilen.append({"match_id": match_id, "differenz": differenz,
                           "minuten": max(stop - start, 0) / 60})
    df = pd.DataFrame(zeilen)
    df["spielstand"] = _stand_name(df["differenz"]).values
    return df.groupby(["match_id", "spielstand"], as_index=False)["minuten"].sum()


def vergleich_nach_spielstand(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Kennzahlen von ``team`` und Gegner getrennt nach Spielstand (Saisonsumme).

    Vorgehen: Jedes Event erhält den Spielstand; je Spiel und Spielstand wird
    :func:`teamvergleich_je_spiel` mit denselben Definitionen berechnet und dann summiert.
    Pro-90-Werte beziehen sich auf die **Minuten in diesem Spielstand** (für beide Teams
    gleich), Quoten auf Summe ÷ Summe.

    Grenze: Ballbesitze, die über ein Tor hinweg laufen, werden geteilt – das betrifft nur
    wenige Events direkt nach dem Anstoß.
    Spalten: spielstand, minuten, anteil_minuten, passanteil, passquote, ppda,
    pressures_je_100, ballgewinne_je_100, schuesse_p90, npxg_p90, tore,
    schuesse_gegner_p90, npxg_gegner_p90, gegentore, progressive_paesse_p90.
    """
    stand = spielstand(events, team)
    markiert = events.assign(match_id=events["match_id"].astype(str) + "|" + stand)
    je_teil = teamvergleich_je_spiel(markiert, team)
    je_teil["spielstand"] = je_teil["match_id"].str.split("|").str[1]
    minuten = minuten_je_spielstand(events, team).groupby("spielstand")["minuten"].sum()

    summen = je_teil.groupby(["spielstand", "seite"]).sum(numeric_only=True)
    zeilen = []
    for name in config.SPIELSTAENDE:
        if (name, "team") not in summen.index:
            continue
        t, g = summen.loc[(name, "team")], summen.loc[(name, "gegner")]
        m = minuten.get(name, 0.0)
        p90 = lambda wert: round(wert / m * 90, 2) if m else np.nan
        quote = lambda z, n, faktor=1, stellen=3: round(faktor * z / n, stellen) if n else np.nan
        zeilen.append({
            "spielstand": name, "minuten": round(m, 1),
            "passanteil": quote(t["paesse_versucht"], t["paesse_versucht"] + g["paesse_versucht"]),
            "passquote": quote(t["paesse_angekommen"], t["paesse_versucht"]),
            "ppda": quote(t["gegnerpaesse_zone"], t["defensivaktionen_zone"], stellen=2),
            "pressures_je_100": quote(t["pressures"], g["paesse_versucht"], 100, 1),
            "ballgewinne_je_100": quote(t["ballgewinne"], g["paesse_versucht"], 100, 1),
            "progressive_paesse_p90": p90(t["progressive_paesse"]),
            "schuesse_p90": p90(t["schuesse"]), "npxg_p90": p90(t["npxg"]), "tore": int(t["tore"]),
            "schuesse_gegner_p90": p90(g["schuesse"]), "npxg_gegner_p90": p90(g["npxg"]),
            "gegentore": int(g["tore"]),
        })
    df = pd.DataFrame(zeilen)
    df.insert(2, "anteil_minuten", (df["minuten"] / df["minuten"].sum()).round(3))
    return df


def tore_nach_spielphase(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Tore und Gegentore je Spielphase (15-Minuten-Abschnitte plus Nachspielzeiten).

    „45.+“ und „90.+“ sind die Nachspielzeiten der beiden Halbzeiten (Spieluhr ab 45:00 in
    der 1. bzw. ab 90:00 in der 2. Halbzeit). Spalten: phase, tore, gegentore.
    """
    tore = _tore(events, team)
    zeilen = []
    for name, periode, von, bis in SPIELPHASEN:
        in_phase = tore[(tore["period"] == periode) & (tore["minute"] >= von) & (tore["minute"] < bis)]
        zeilen.append({"phase": name, "tore": int((in_phase["richtung"] == 1).sum()),
                       "gegentore": int((in_phase["richtung"] == -1).sum())})
    return pd.DataFrame(zeilen)


def _punkte(tore_eigen: int, tore_gegner: int) -> int:
    return 3 if tore_eigen > tore_gegner else 1 if tore_eigen == tore_gegner else 0


def tore_mit_punktwert(events: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Alle Tore und Gegentore von ``team`` mit Spielstand und Punktwert.

    **Punktwert eines Tores** = Punkte nach dem Tor − Punkte davor, als wäre das Spiel in
    diesem Moment beendet (Sieg 3, Remis 1, Niederlage 0), immer aus Sicht von ``team``.
    Beispiele: Ausgleich zum 1:1 → +1, Siegtor zum 2:1 → +2, Gegentor zum 2:2 → −2,
    Tor zum 3:0 → 0. So zeigt sich, welche Tore Punkte entschieden haben – auch, wenn ein
    früheres Gegentor desselben Spiels den Saldo wieder ausgleicht.

    ``spaet``: Tor in der 2. Halbzeit ab Minute config.SCHLUSSPHASE_AB_MINUTE (inkl.
    Nachspielzeit). Spalten: match_id, period, minute, richtung (+1 eigenes Tor, −1 Gegentor),
    stand_vorher, stand_nachher, punktwert, spaet.
    """
    tore = _tore(events, team).sort_values(["match_id", "index"])
    zeilen = []
    for match_id, im_spiel in tore.groupby("match_id"):
        eigen = gegner = 0
        for t in im_spiel.itertuples():
            vorher = _punkte(eigen, gegner)
            stand_vorher = f"{eigen}:{gegner}"
            if t.richtung == 1:
                eigen += 1
            else:
                gegner += 1
            zeilen.append({"match_id": match_id, "period": t.period, "minute": t.minute,
                           "richtung": t.richtung, "stand_vorher": stand_vorher,
                           "stand_nachher": f"{eigen}:{gegner}",
                           "punktwert": _punkte(eigen, gegner) - vorher})
    df = pd.DataFrame(zeilen)
    df["spaet"] = (df["period"] == 2) & (df["minute"] >= config.SCHLUSSPHASE_AB_MINUTE)
    return df


def schlussphase_kennzahlen(tore: pd.DataFrame) -> dict[str, int]:
    """Punkte, die späte Tore gebracht und späte Gegentore gekostet haben (aus tore_mit_punktwert)."""
    spaet = tore[tore["spaet"]]
    eigene, gegen = spaet[spaet["richtung"] == 1], spaet[spaet["richtung"] == -1]
    return {
        "spaete_tore": len(eigene),
        "spaete_gegentore": len(gegen),
        "punkte_durch_spaete_tore": int(eigene["punktwert"].sum()),
        "punkte_durch_spaete_gegentore": int(gegen["punktwert"].sum()),
        "spiele_mit_punkten_durch_spaete_tore": int(eigene.loc[eigene["punktwert"] > 0, "match_id"].nunique()),
    }


# --- Einzelne Spiele ------------------------------------------------------------------

def spieluebersicht(spiele: pd.DataFrame, vergleich_spiele: pd.DataFrame,
                    tore: pd.DataFrame, team: str = config.TEAM) -> pd.DataFrame:
    """Eine Zeile je Spiel: Ergebnis neben den wichtigsten Kennzahlen beider Teams.

    - ``xg`` / ``xg_gegner``: **mit** Elfmetern, weil auch das Ergebnis Elfmetertore enthält –
      so lassen sich Ergebnis und Chancen direkt vergleichen. npxG steht zusätzlich daneben.
    - ``xg_differenz``: xG − xG des Gegners. Positiv = mehr und bessere Chancen.
    - ``punkte_spaete_tore``: Summe der Punktwerte eigener Tore ab der Schlussphase.

    Grenze: Ein einzelnes Spiel ist eine kleine Stichprobe. Eine xG-Differenz zeigt eine
    Tendenz, kein Urteil über „verdient“ oder „unverdient“.
    """
    heim = spiele["home_team"] == team
    basis = pd.DataFrame({
        "match_id": spiele["match_id"], "spieltag": spiele["match_week"],
        "datum": pd.to_datetime(spiele["match_date"]).dt.date.astype(str),
        "gegner": spiele["away_team"].where(heim, spiele["home_team"]), "heim": heim,
    })
    eigen = vergleich_spiele[vergleich_spiele["seite"] == "team"].set_index("match_id")
    gegen = vergleich_spiele[vergleich_spiele["seite"] == "gegner"].set_index("match_id")
    werte = pd.DataFrame({
        "tore": eigen["tore"], "gegentore": gegen["tore"],
        "xg": eigen["xg"], "xg_gegner": gegen["xg"],
        "npxg": eigen["npxg"], "npxg_gegner": gegen["npxg"],
        "schuesse": eigen["schuesse"], "schuesse_gegner": gegen["schuesse"],
        "passanteil": eigen["passanteil"], "ppda": eigen["ppda"],
    })
    spaet = tore[tore["spaet"] & (tore["richtung"] == 1)].groupby("match_id")["punktwert"].sum()
    df = basis.merge(werte, left_on="match_id", right_index=True, how="left")
    df["ergebnis"] = np.select([df["tore"] > df["gegentore"], df["tore"] < df["gegentore"]],
                               ["S", "N"], "U")
    df["xg_differenz"] = (df["xg"] - df["xg_gegner"]).round(2)
    df["punkte_spaete_tore"] = df["match_id"].map(spaet).fillna(0).astype(int)
    return df.sort_values("spieltag").reset_index(drop=True)


def xg_verlauf(events: pd.DataFrame, match_id: int) -> pd.DataFrame:
    """Alle Schüsse und Eigentore eines Spiels in zeitlicher Reihenfolge mit kumuliertem xG je Team.

    ``zeit``: Spielminute als Kommazahl (Spieluhr, 2. Halbzeit ab 45). Eigentore haben kein xG
    (0), zählen aber als Tor für das begünstigte Team.
    ``zeit_fortlaufend``: tatsächlich gespielte Zeit. Die Spieluhr beginnt die 2. Halbzeit
    wieder bei 45:00, deshalb wird sie um die Nachspielzeit der 1. Halbzeit verschoben –
    sonst lägen Nachspielzeit und Beginn der 2. Halbzeit übereinander.
    ``df.attrs``: ``halbzeit1_ende`` und ``spielende`` (fortlaufende Minuten).
    Spalten: team, player_id, zeit, zeit_fortlaufend, period, player, xg, tor, xg_kumuliert.
    """
    spiel = events[events["match_id"] == match_id].sort_values("index")
    teams = set(spiel["team"].dropna())
    tor = pd.Series(False, index=spiel.index)
    for t in teams:
        tor |= ist_tor_fuer(spiel, t)
    auswahl = spiel[(spiel["type"] == "Shot") | (spiel["type"] == "Own Goal For")]
    zeit_alle = spiel["minute"] + spiel["second"] / 60
    halbzeit1_ende = zeit_alle[spiel["period"] == 1].max()
    verschiebung = max(halbzeit1_ende - 45, 0)
    df = pd.DataFrame({
        "team": auswahl["team"], "player_id": auswahl.get("player_id"),
        "zeit": auswahl["minute"] + auswahl["second"] / 60,
        "period": auswahl["period"], "player": auswahl["player"],
        "xg": auswahl["shot_statsbomb_xg"].fillna(0.0), "tor": tor.loc[auswahl.index],
    })
    df.insert(3, "zeit_fortlaufend", df["zeit"] + np.where(df["period"] >= 2, verschiebung, 0))
    df["xg_kumuliert"] = df.groupby("team")["xg"].cumsum().round(3)
    df = df.reset_index(drop=True)
    df.attrs = {"halbzeit1_ende": float(halbzeit1_ende),
                "spielende": float(zeit_alle.max() + verschiebung)}
    return df


def spieler_im_spiel(events: pd.DataFrame, spielminuten: pd.DataFrame, match_id: int,
                     team: str = config.TEAM) -> pd.DataFrame:
    """Leverkusen-Spieler in einem Spiel: Minuten, Schüsse, Tore, xG, xA, progressive Aktionen
    (Pässe + Ballführungen) und Pressures. Gleiche Definitionen wie in der Saisonauswertung.

    Sortiert nach xG + xA. Spalten: player_id, anzeigename, minuten, startelf, schuesse, tore,
    xg, xa, progressive_aktionen, pressures.
    """
    spiel = events[events["match_id"] == match_id]
    minuten = spielminuten[(spielminuten["match_id"] == match_id) & (spielminuten["team"] == team)
                           & spielminuten["eingesetzt"]]
    tg = torgefahr_pro_spieler(spiel, team).set_index("player_id")
    eigen = spiel[spiel["team"] == team]
    progressiv = eigen[ist_progressiver_pass(eigen) | ist_progressive_ballfuehrung(eigen)]
    pressures = eigen[eigen["type"] == "Pressure"]

    df = minuten[["player_id", "anzeigename", "minuten", "startelf"]].copy()
    df["schuesse"] = df["player_id"].map(tg["schuesse"]).fillna(0).astype(int)
    df["tore"] = df["player_id"].map(tg["tore"]).fillna(0).astype(int)
    df["xg"] = df["player_id"].map(tg["xg"]).fillna(0.0)
    df["xa"] = df["player_id"].map(tg["xa"]).fillna(0.0)
    df["progressive_aktionen"] = df["player_id"].map(progressiv.groupby("player_id").size()).fillna(0).astype(int)
    df["pressures"] = df["player_id"].map(pressures.groupby("player_id").size()).fillna(0).astype(int)
    df["minuten"] = df["minuten"].round(0).astype(int)
    return (df.assign(_rang=df["xg"] + df["xa"])
              .sort_values(["_rang", "progressive_aktionen"], ascending=False)
              .drop(columns="_rang").reset_index(drop=True))
