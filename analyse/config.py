"""Zentrale Konfiguration: alle IDs, Pfade und fachlichen Schwellenwerte an einer Stelle.

Warum zentral? So ist jede Annahme der Analyse an genau einem Ort sichtbar und
änderbar – und im Vorstellungsgespräch schnell nachvollziehbar.
"""

from pathlib import Path

# --- Datenquelle: StatsBomb Open Data ---------------------------------------
COMPETITION_ID = 9      # 1. Bundesliga
SEASON_ID = 281         # Saison 2023/24
TEAM = "Bayer Leverkusen"
ERWARTETE_SPIELE = 34   # komplette Ligasaison
QUELLE = "Daten: StatsBomb Open Data"  # Pflicht-Hinweis auf jeder Grafik

# --- Sprache der Grafiken ------------------------------------------------------
# Die Grafiken entstehen auf Deutsch (docs/) und auf Englisch (docs/en/) für README.en.md.
GRAFIK_SPRACHEN = ("de", "en")
QUELLEN = {"de": QUELLE, "en": "Data: StatsBomb Open Data"}

# --- Pfade -------------------------------------------------------------------
PROJEKT_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJEKT_DIR / "data" / "cache"
OUTPUT_DIR = PROJEKT_DIR / "output"
DOCS_DIR = PROJEKT_DIR / "docs"
SQLITE_PFAD = OUTPUT_DIR / "leverkusen_2023_24.sqlite"


def docs_dir(sprache: str = "de") -> Path:
    """Zielordner der README-Grafiken: docs/ für Deutsch, docs/<sprache>/ für andere Sprachen."""
    if sprache not in GRAFIK_SPRACHEN:
        raise ValueError(f"Unbekannte Sprache: {sprache}")
    return DOCS_DIR if sprache == "de" else DOCS_DIR / sprache


# --- Spielfeld (StatsBomb-Koordinatensystem) ---------------------------------
# StatsBomb misst in Yards: x = 0..120 (Länge), y = 0..80 (Breite).
# Jedes Team spielt in den Event-Daten immer von links (x=0) nach rechts (x=120).
FELD_LAENGE = 120.0
FELD_BREITE = 80.0
YARD_IN_METER = 0.9144

# --- Spielerkennzahlen -------------------------------------------------------
# Pro-90-Werte nur für Spieler mit mindestens 900 Minuten (≈ 10 volle Spiele).
# Grund: Bei wenig Einsatzzeit schwanken Pro-90-Werte stark (kleine Stichprobe).
MIN_MINUTEN = 900

# --- Progressive Pässe (Wyscout-Definition) ----------------------------------
# Verkürzung der Distanz zum gegnerischen Tor in Metern, abhängig von der Zone.
PROGRESSIV_EIGENE_HAELFTE_M = 30.0   # Start und Ende in der eigenen Hälfte
PROGRESSIV_UEBER_MITTE_M = 15.0      # Start eigene, Ende gegnerische Hälfte
PROGRESSIV_GEGNER_HAELFTE_M = 10.0   # Start und Ende in der gegnerischen Hälfte
# Standardsituationen, die NICHT zählen (StatsBomb-Feld pass_type)
AUSGESCHLOSSENE_PASSTYPEN = ("Corner", "Free Kick", "Throw-in", "Goal Kick", "Kick Off")

# --- Pressing ----------------------------------------------------------------
# PPDA-Zone: vordere 60 % des Feldes aus Sicht des pressenden Teams (x >= 48 bei Länge 120).
# Für beide Werte gleich: gegnerische Pässe in ihren hinteren 60 % (x < 72 aus Gegnersicht)
# und eigene Defensivaktionen in den vorderen 60 % (x >= 48 aus eigener Sicht).
PPDA_ZONE_ANTEIL = 0.60
# Defensivaktionen für PPDA (StatsBomb-Events):
#   Tackling      = Duel mit duel_type "Tackle"
#   Interception  = Interception
#   Zweikampf     = Dribbled Past (verlorener Bodenzweikampf, entspricht Opta „Challenge“)
#   Foul          = Foul Committed
# Kopfballduelle zählen nicht – PPDA misst das Anlaufen am Boden.
PPDA_AKTIONEN = ("Tackle", "Interception", "Dribbled Past", "Foul Committed")
# Ballgewinn = neuer Ballbesitz aus dem Spiel heraus (StatsBomb play_pattern),
# nicht nach Einwurf, Freistoß, Ecke, Abstoß, Anstoß.
BALLGEWINN_SPIELMUSTER = ("Regular Play", "From Counter", "From Keeper")
# High Turnover: Ballgewinn höchstens 40 m vor dem gegnerischen Tor.
HIGH_TURNOVER_DISTANZ_M = 40.0
# Ballgewinne, deren erste Aktion der Torwart ausführt (Parade, gefangene Flanke,
# aufgenommener Ball), sind Torwartarbeit und kein Pressing. Die Zonenverteilung
# der Ballgewinne wird deshalb nur für Feldspieler ausgewiesen.
TORWART_POSITION = "Goalkeeper"

# --- Spielfeldzonen (3 Drittel × 5 Kanäle) -------------------------------------
# Drittel entlang der Länge: Aufbau-, Mittel-, Angriffsdrittel (je 40 Yards).
DRITTEL_GRENZEN_X = (40.0, 80.0)
DRITTEL_NAMEN = ("Aufbaudrittel", "Mitteldrittel", "Angriffsdrittel")
# Kanäle entlang der Breite, an den Strafraum- und Torraumlinien ausgerichtet
# (Strafraum y 18–62, Torraum y 30–50). y = 0 ist aus Sicht des angreifenden
# Teams die linke Seitenlinie.
KANAL_GRENZEN_Y = (18.0, 30.0, 50.0, 62.0)
KANAL_NAMEN = ("Flügel links", "Halbraum links", "Zentrum", "Halbraum rechts", "Flügel rechts")

# --- Passnetzwerk ------------------------------------------------------------------
# Knoten = Stammspieler: mindestens in der Hälfte der Spiele in der Startelf (≥ 17 von 34).
STAMMSPIELER_MIN_STARTS = ERWARTETE_SPIELE // 2
# Verbindungen mit weniger Pässen (Saisonsumme, beide Richtungen) werden nicht gezeichnet,
# damit das Netzwerk lesbar bleibt.
PASSNETZ_MIN_PAESSE = 100

# --- Spielstand und Schlussphase ---
# Spielstand aus Sicht des Teams, abgeleitet aus den Toren vor dem jeweiligen Event.
SPIELSTAENDE = ("Führung", "Unentschieden", "Rückstand")
# Beginn der Schlussphase (Minute der Spieluhr in der 2. Halbzeit) für „Punkte durch späte Tore“.
SCHLUSSPHASE_AB_MINUTE = 80

# --- Einzelne Spiele ---
# Spieltage, deren Spielbericht ins README (docs/) kommt; alle 34 Berichte landen in output/.
SPIELBERICHT_BEISPIELE = (14, 21, 30)
# Mindestanzahl Pässe für eine Linie im Passnetzwerk eines einzelnen Spiels
SPIELBERICHT_MIN_PAESSE = 4
