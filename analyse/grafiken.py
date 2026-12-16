"""Grafiken: Visualisierungen mit mplsoccer/matplotlib, gespeichert als PNG in docs/ (Deutsch)
bzw. docs/en/ (Englisch).

Gestaltungsregeln für alle Grafiken:
- Jede Grafik nennt die Datenquelle („Daten: StatsBomb Open Data“) in der Fußzeile.
- Eine Farbe für Leverkusen (Datenpunkte), Text in neutralem Grau/Schwarz.
- Dünne Linien, helles Spielfeld, damit die Daten im Vordergrund stehen.
- Spielrichtung immer von links nach rechts (so speichert StatsBomb die Events).

Sprache: Alle Texte entstehen in der aktiven Sprache (``in_sprache("en")``). Deutsche
Bezeichnungen aus den Daten (Zonen, Spielstände, Kennzahlnamen) übersetzt ``begriff``;
Fachbegriffe im Englischen wie in der Analytics-Szene üblich (progressive passes, carries,
high turnovers, PPDA).
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

import matplotlib

matplotlib.use("Agg")                     # ohne Bildschirm rendern (Skript, Tests)
import matplotlib.lines  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from mplsoccer import Pitch  # noqa: E402

from analyse import config  # noqa: E402

FARBE_TEAM = "#c8102e"        # Leverkusen-Rot (Kontrast zu Weiß geprüft)
TEXT = "#191919"
TEXT_GRAU = "#666666"
LINIEN_FELD = "#c4c4c4"


def _fusszeile(fig, zusatz: str = "") -> None:
    """Quellenangabe unten links – Pflicht auf jeder Grafik."""
    text = config.QUELLEN[_sprache] + " · Bundesliga 2023/24" + (f" · {zusatz}" if zusatz else "")
    fig.text(0.02, 0.015, text, fontsize=9, color=TEXT_GRAU, ha="left", va="bottom")


def zahl_de(wert: float, nachkommastellen: int = 0) -> str:
    """Zahl im deutschen Format: Punkt als Tausender-, Komma als Dezimaltrennzeichen."""
    text = f"{wert:,.{nachkommastellen}f}"                  # 2,262.50 (englisch)
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


# --- Sprache ---------------------------------------------------------------------------
_sprache = "de"


def setze_sprache(sprache: str) -> None:
    """Aktive Sprache aller folgenden Grafiken (siehe config.GRAFIK_SPRACHEN)."""
    global _sprache
    if sprache not in config.GRAFIK_SPRACHEN:
        raise ValueError(f"Unbekannte Sprache: {sprache}")
    _sprache = sprache


def aktive_sprache() -> str:
    return _sprache


@contextmanager
def in_sprache(sprache: str):
    """Grafiken innerhalb des Blocks in ``sprache`` erzeugen, danach die alte Sprache zurück."""
    alt = _sprache
    setze_sprache(sprache)
    try:
        yield
    finally:
        setze_sprache(alt)


def tx(de: str, en: str) -> str:
    """Text in der aktiven Sprache (für Titel und Sätze mit eingesetzten Zahlen)."""
    return en if _sprache == "en" else de


def zahl(wert: float, nachkommastellen: int = 0) -> str:
    """Zahl im Format der aktiven Sprache: 1.234,5 (Deutsch) bzw. 1,234.5 (Englisch)."""
    if _sprache == "en":
        return f"{wert:,.{nachkommastellen}f}"
    return zahl_de(wert, nachkommastellen)


def prozent(wert: float, nachkommastellen: int = 0) -> str:
    """Prozentwert (schon ×100): „63 %“ (Deutsch) bzw. „63%“ (Englisch)."""
    return zahl(wert, nachkommastellen) + ("%" if _sprache == "en" else " %")


# Deutsche Bezeichnungen aus Daten und Tabellenköpfen → englische Fachbegriffe.
BEGRIFFE_EN = {
    # Spielfeldzonen (config.DRITTEL_NAMEN, config.KANAL_NAMEN)
    "Aufbaudrittel": "Defensive third", "Mitteldrittel": "Middle third",
    "Angriffsdrittel": "Final third",
    "Flügel links": "Left wing", "Halbraum links": "Left half-space", "Zentrum": "Centre",
    "Halbraum rechts": "Right half-space", "Flügel rechts": "Right wing",
    # Spielstände (config.SPIELSTAENDE)
    "Führung": "Leading", "Unentschieden": "Level", "Rückstand": "Trailing",
    # Spielphasen (kennzahlen.SPIELPHASEN)
    "1.–15.": "1–15", "16.–30.": "16–30", "31.–45.": "31–45", "45.+": "45+",
    "46.–60.": "46–60", "61.–75.": "61–75", "76.–90.": "76–90", "90.+": "90+",
    # Kennzahlen (kennzahlen.VERGLEICH_KENNZAHLEN, Tabellen in diesem Modul)
    "Passanteil (Ballbesitz)": "Pass share (possession)", "Passanteil": "Pass share",
    "Passquote": "Pass completion", "Progressive Pässe": "Progressive passes",
    "Progressive Ballführungen": "Progressive carries", "Progr. Ballführungen": "Progressive carries",
    "Schüsse": "Shots", "Tore": "Goals", "npxG": "npxG", "xG": "xG", "xA": "xA",
    "PPDA": "PPDA", "PPDA (niedriger = mehr Pressing)": "PPDA (lower = more pressing)",
    "Pressures je 100 Gegnerpässe": "Pressures per 100 opp. passes",
    "Ballgewinne je 100 Gegnerpässe": "Ball recoveries per 100 opp. passes",
    "Ballgewinne": "Ball recoveries", "High Turnovers": "High turnovers",
    "Progressive Pässe pro 90": "Progressive passes per 90", "Schüsse pro 90": "Shots per 90",
    "npxG pro 90": "npxG per 90", "npxG des Gegners pro 90": "Opponent npxG per 90",
    # Spaltenköpfe der Profiltabelle
    "Schlüssel-\npässe": "Key\npasses", "Progr.\nPässe": "Prog.\npasses",
    "Progr.\nBallführ.": "Prog.\ncarries", "Pressures": "Pressures",
    "Ball-\ngewinne": "Ball\nrecoveries",
}


def begriff(text: str) -> str:
    """Deutsche Bezeichnung in der aktiven Sprache (unbekannte Begriffe bleiben unverändert)."""
    return BEGRIFFE_EN.get(text, text) if _sprache == "en" else text


def karte_progressive_paesse(paesse: pd.DataFrame, spieler: pd.DataFrame,
                             pfad: Path, anzahl: int = 6) -> plt.Figure:
    """Kleine Vielfache: progressive Pässe der Top-Spieler (nach Wert pro 90) auf je einem Feld.

    ``paesse``: progressive Pässe mit Spalten player_id, x, y, end_x, end_y.
    ``spieler``: Ergebnis von kennzahlen.progressive_paesse_pro_spieler.
    Es werden nur Spieler mit ausreichend Minuten gezeigt.
    """
    top = spieler[spieler["ausreichend_minuten"]].head(anzahl)
    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1, pitch_color="white")
    fig, axs = pitch.grid(nrows=2, ncols=3, figheight=9.5, title_height=0.09, title_space=0.05,
                          endnote_height=0.03, endnote_space=0.01, grid_height=0.76,
                          space=0.14, axis=False)

    for ax, s in zip(axs["pitch"].flat, top.itertuples()):
        p = paesse[paesse["player_id"] == s.player_id]
        pitch.lines(p["x"], p["y"], p["end_x"], p["end_y"], ax=ax, comet=True,
                    color=FARBE_TEAM, lw=1.2, alpha=0.35, transparent=True)
        pitch.scatter(p["end_x"], p["end_y"], ax=ax, s=6, color=FARBE_TEAM, alpha=0.6, zorder=3)
        # Name und Werte bündig mit der linken Torlinie (x = 0), oberhalb des Feldes
        ax.text(0, -11, s.anzeigename, fontsize=13, color=TEXT, fontweight="bold",
                ha="left", va="bottom")
        ax.text(0, -4, tx(f"{zahl(s.progressive_paesse_pro_90, 2)} pro 90 · "
                          f"{s.progressive_paesse} gesamt · {zahl(s.minuten)} Min.",
                          f"{zahl(s.progressive_paesse_pro_90, 2)} per 90 · "
                          f"{s.progressive_paesse} total · {zahl(s.minuten)} mins"),
                fontsize=10, color=TEXT_GRAU, ha="left", va="bottom")

    titel = axs["title"]
    titel.text(0, 0.75, tx("Wer trägt den Ball nach vorne? Progressive Pässe von Bayer Leverkusen",
                           "Who moves the ball forward? Bayer Leverkusen's progressive passes"),
               fontsize=17, color=TEXT, fontweight="bold", ha="left", va="center")
    titel.text(0, 0.22, tx(f"Top {len(top)} nach progressiven Pässen pro 90 Minuten (mind. "
                           f"{config.MIN_MINUTEN} Min.) · angekommene Pässe aus dem Spiel, "
                           "Wyscout-Definition · Spielrichtung →",
                           f"Top {len(top)} by progressive passes per 90 (min. "
                           f"{config.MIN_MINUTEN} mins) · completed open-play passes, "
                           "Wyscout definition · direction of play →"),
               fontsize=11, color=TEXT_GRAU, ha="left", va="center")
    axs["endnote"].axis("off")
    _fusszeile(fig, tx("Linie = Pass, Punkt = Ankunft", "line = pass, dot = end location"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def _nachname(name: str) -> str:
    """Kurzer Beschriftungsname: letzter Namensteil („Álex Grimaldo“ → „Grimaldo“)."""
    return name.split()[-1]


def _zeichne_passnetz(pitch, ax, knoten: pd.DataFrame, kanten: pd.DataFrame, namen: pd.Series,
                      min_paesse: int, kreis: tuple[float, float] = (250, 1250),
                      schrift: float = 11, kandidaten: list | None = None) -> None:
    """Zeichnet Knoten, Kanten und Namen eines Passnetzwerks in ``ax`` (Saison- und Spielbericht).

    Linienstärke ∝ Pässe zwischen zwei Spielern; Kreisgröße ∝ gespielte Pässe.
    """
    pos = knoten.set_index("player_id")
    gezeigt = kanten[kanten["paesse"] >= min_paesse]
    max_paesse = max(kanten["paesse"].max(), 1) if len(kanten) else 1
    for k in gezeigt.itertuples():
        a, b = pos.loc[k.spieler_a], pos.loc[k.spieler_b]
        pitch.lines(a.x, a.y, b.x, b.y, ax=ax, lw=1 + 9 * k.paesse / max_paesse,
                    color=FARBE_TEAM, alpha=0.25 + 0.45 * k.paesse / max_paesse, zorder=1)

    groesse = kreis[0] + kreis[1] * pos["paesse"] / max(pos["paesse"].max(), 1)
    pitch.scatter(pos["x"], pos["y"], s=groesse, ax=ax, color=FARBE_TEAM, edgecolors="white",
                  linewidth=2, zorder=3)

    # Beschriftung: Für jeden Spieler wird aus vier Kandidaten (unten, oben, rechts, links)
    # die Stelle gewählt, die am weitesten von anderen Kreisen und bereits gesetzten Namen
    # entfernt ist. Die Kreise selbst bleiben exakt an der berechneten Position.
    from matplotlib import patheffects
    mit_linie = kandidaten is not None          # eigene Kandidaten: Name per Linie mit dem Punkt verbinden
    kandidaten = kandidaten or [(0, 6.5), (0, -6.5), (9, 0), (-9, 0)]   # StatsBomb: y wächst nach unten
    breite = 1.6 if mit_linie else 1.0
    hindernisse = list(zip(pos["x"], pos["y"]))
    for pid, k in pos.sort_values("paesse", ascending=False).iterrows():
        def abstand(dx, dy):
            lx, ly = k.x + dx, k.y + dy
            return min((((lx - hx) / breite) ** 2 + ((ly - hy) * 2) ** 2) ** 0.5   # Höhe enger gewichtet
                       for hx, hy in hindernisse if (hx, hy) != (k.x, k.y))
        dx, dy = max(kandidaten, key=lambda d: abstand(*d))
        if mit_linie:
            pitch.lines(k.x, k.y, k.x + dx * 0.75, k.y + dy * 0.75, ax=ax, lw=0.8,
                        color=TEXT_GRAU, zorder=2)
        pitch.annotate(_nachname(namen.get(pid, str(pid))), (k.x + dx, k.y + dy), ax=ax,
                       ha="center", va="center", fontsize=schrift, color=TEXT, fontweight="bold",
                       zorder=4, path_effects=[patheffects.withStroke(linewidth=3, foreground="white")])
        hindernisse.append((k.x + dx, k.y + dy))


def karte_passnetzwerk(knoten: pd.DataFrame, kanten: pd.DataFrame, namen: pd.Series,
                       pfad: Path, min_paesse: int = config.PASSNETZ_MIN_PAESSE) -> plt.Figure:
    """Passnetzwerk: Durchschnittspositionen der Stammspieler und ihre häufigsten Passverbindungen.

    ``knoten``/``kanten``: Ergebnis von kennzahlen.passnetzwerk.
    ``namen``: Anzeigename je player_id.
    Linienstärke ∝ Pässe zwischen zwei Spielern; Kreisgröße ∝ gespielte Pässe.
    """
    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1, pitch_color="white")
    fig, axs = pitch.grid(figheight=9, title_height=0.10, title_space=0.02, endnote_height=0.03,
                          endnote_space=0.01, grid_height=0.80, axis=False)
    _zeichne_passnetz(pitch, axs["pitch"], knoten, kanten, namen, min_paesse)

    titel = axs["title"]
    titel.text(0, 0.72, tx("Passnetzwerk Bayer Leverkusen 2023/24",
                           "Bayer Leverkusen passing network 2023/24"), fontsize=18, color=TEXT,
               fontweight="bold", ha="left", va="center")
    titel.text(0, 0.12, tx(f"Stammspieler (≥ {config.STAMMSPIELER_MIN_STARTS} Startelf-Einsätze), "
                           "Anpfiff bis zum ersten Wechsel · Position = Ø Pass- und Annahmeort\n"
                           f"Linien ab {min_paesse} Pässen in der Saison · Spielrichtung →",
                           f"Regular starters (≥ {config.STAMMSPIELER_MIN_STARTS} starts), "
                           "kick-off to first substitution · position = average pass and "
                           f"reception location\nLines from {min_paesse} passes over the season · "
                           "direction of play →"),
               fontsize=11, color=TEXT_GRAU, ha="left", va="center")
    axs["endnote"].axis("off")
    _fusszeile(fig, tx("Linienstärke = Pässe zwischen zwei Spielern, Kreisgröße = gespielte Pässe",
                       "line width = passes between two players, circle size = passes played"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def zonenkarte(zonen: pd.DataFrame, wert_spalte: str, anteil_spalte: str, titel: str,
               untertitel: str, fusszeile: str, pfad: Path,
               kreis_radius_m: float | None = None, kreis_text: str = "") -> plt.Figure:
    """Flächenkarte für 15 Zonen (3 Drittel × 5 Kanäle) mit Anzahl und Anteil je Zone.

    Farbe: eine Farbe von hell (wenig) nach dunkel (viel). Optional ein Halbkreis um das
    gegnerische Tor (z. B. 40 m für High Turnovers).
    """
    from matplotlib import colormaps
    from matplotlib.colors import Normalize
    from matplotlib.patches import Arc, Rectangle

    farbskala = colormaps["Reds"]
    norm = Normalize(0, zonen[wert_spalte].max())
    x_grenzen = [0.0, *config.DRITTEL_GRENZEN_X, config.FELD_LAENGE]
    y_grenzen = [0.0, *config.KANAL_GRENZEN_Y, config.FELD_BREITE]

    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1,
                  pitch_color="white", line_zorder=3)
    fig, axs = pitch.grid(figheight=9, title_height=0.10, title_space=0.02, endnote_height=0.03,
                          endnote_space=0.01, grid_height=0.80, axis=False)
    ax = axs["pitch"]

    for z in zonen.itertuples():
        i = config.DRITTEL_NAMEN.index(z.drittel)
        j = config.KANAL_NAMEN.index(z.kanal)
        x0, x1, y0, y1 = x_grenzen[i], x_grenzen[i + 1], y_grenzen[j], y_grenzen[j + 1]
        wert = norm(getattr(z, wert_spalte))
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=farbskala(0.08 + 0.8 * wert),
                               edgecolor="white", linewidth=2, zorder=1))
        schrift = "white" if wert > 0.55 else TEXT
        ax.text((x0 + x1) / 2, (y0 + y1) / 2,
                f"{zahl(getattr(z, wert_spalte))}\n{prozent(100 * getattr(z, anteil_spalte))}",
                ha="center", va="center", fontsize=12, color=schrift, fontweight="bold", zorder=4)

    if kreis_radius_m:
        r = kreis_radius_m / config.YARD_IN_METER
        bogen = Arc((config.FELD_LAENGE, config.FELD_BREITE / 2), 2 * r, 2 * r, theta1=90,
                    theta2=270, color=TEXT, linewidth=2, linestyle="--", zorder=5)
        ax.add_patch(bogen)
        feld = Rectangle((0, 0), config.FELD_LAENGE, config.FELD_BREITE, transform=ax.transData)
        bogen.set_clip_path(feld)                        # Bogen endet an den Seitenlinien
        # Beschriftung innen am unteren Ende des Bogens
        y_text = config.FELD_BREITE - 2
        x_bogen = config.FELD_LAENGE - (r ** 2 - (y_text - config.FELD_BREITE / 2) ** 2) ** 0.5
        ax.text(x_bogen + 1.5, y_text, kreis_text, ha="left", va="bottom", fontsize=10,
                color=TEXT, zorder=5)

    for j, kanal in enumerate(config.KANAL_NAMEN):     # Kanalnamen links neben dem Feld
        ax.text(-2, (y_grenzen[j] + y_grenzen[j + 1]) / 2, begriff(kanal), ha="right", va="center",
                fontsize=10, color=TEXT_GRAU)
    for i, drittel in enumerate(config.DRITTEL_NAMEN):  # Drittel unter dem Feld
        ax.text((x_grenzen[i] + x_grenzen[i + 1]) / 2, config.FELD_BREITE + 3, begriff(drittel),
                ha="center", va="top", fontsize=10, color=TEXT_GRAU)

    kopf = axs["title"]
    kopf.text(0, 0.72, titel, fontsize=18, color=TEXT, fontweight="bold", ha="left", va="center")
    kopf.text(0, 0.22, untertitel, fontsize=11, color=TEXT_GRAU, ha="left", va="center")
    axs["endnote"].axis("off")
    _fusszeile(fig, fusszeile)

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white", bbox_inches="tight", pad_inches=0.3)
    return fig


def karte_ballfuehrungen_zonen(zonen: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Progressive Ballführungen je Startzone (Ergebnis von kennzahlen.ballfuehrungen_nach_zonen)."""
    gesamt = int(zonen["progressive_ballfuehrungen"].sum())
    return zonenkarte(
        zonen, "progressive_ballfuehrungen", "anteil_an_progressiven",
        tx("Wo Leverkusen den Ball nach vorne trägt", "Where Leverkusen carry the ball forward"),
        tx(f"{zahl(gesamt)} progressive Ballführungen (Wyscout-Definition) nach Startzone · "
           "Zahl und Anteil je Zone · Spielrichtung →",
           f"{zahl(gesamt)} progressive carries (Wyscout definition) by starting zone · "
           "count and share per zone · direction of play →"),
        tx("Zonen: 3 Drittel × 5 Kanäle (Flügel, Halbräume, Zentrum)",
           "zones: 3 thirds × 5 channels (wings, half-spaces, centre)"), pfad)


def karte_pressures_zonen(zonen: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Pressures je Zone (Ergebnis von kennzahlen.pressures_nach_zonen)."""
    gesamt = int(zonen["pressures"].sum())
    gegen = int(zonen["davon_gegenpressing"].sum())
    return zonenkarte(
        zonen, "pressures", "anteil", tx("Wo Leverkusen presst", "Where Leverkusen press"),
        tx(f"{zahl(gesamt)} Pressures, davon {prozent(100 * gegen / gesamt)} Gegenpressing "
           "(≤ 5 s nach Ballverlust) · Zahl und Anteil je Zone · Spielrichtung →",
           f"{zahl(gesamt)} pressures, {prozent(100 * gegen / gesamt)} of them counterpressing "
           "(≤ 5 s after losing the ball) · count and share per zone · direction of play →"),
        tx("Pressure = Spieler setzt den ballführenden Gegner unter Druck (StatsBomb)",
           "pressure = player closes down the opponent in possession (StatsBomb)"), pfad)


def karte_ballgewinne_zonen(zonen: pd.DataFrame, kennzahl: dict, pfad: Path) -> plt.Figure:
    """Ballgewinne je Zone mit 40-m-Bogen für High Turnovers."""
    return zonenkarte(
        zonen, "ballgewinne", "anteil",
        tx("Wo Leverkusen den Ball zurückgewinnt", "Where Leverkusen win the ball back"),
        tx(f"{zahl(kennzahl['ballgewinne_feldspieler'])} Ballgewinne von Feldspielern "
           f"(ohne {kennzahl['torwartaktionen']} Torwartaktionen) · "
           f"{kennzahl['high_turnovers']} High Turnovers (≤ 40 m vor dem Tor), davon "
           f"{kennzahl['high_turnovers_mit_schuss']} mit Schuss · Spielrichtung →",
           f"{zahl(kennzahl['ballgewinne_feldspieler'])} ball recoveries by outfield players "
           f"(excluding {kennzahl['torwartaktionen']} goalkeeper actions) · "
           f"{kennzahl['high_turnovers']} high turnovers (≤ 40 m from goal), "
           f"{kennzahl['high_turnovers_mit_schuss']} ending in a shot · direction of play →"),
        tx("Ballgewinn = neuer Ballbesitz aus dem Spiel, Ort = erste eigene Aktion; "
           "Torwartaktionen (Paraden, gefangene Flanken) ausgenommen",
           "ball recovery = new open-play possession, location = first own action; "
           "goalkeeper actions (saves, claimed crosses) excluded"), pfad,
        kreis_radius_m=config.HIGH_TURNOVER_DISTANZ_M,
        kreis_text=tx("40 m vor dem Tor", "40 m from goal"))


def ppda_verlauf(ppda_team: pd.DataFrame, ppda_gegner: pd.DataFrame, spiele: pd.DataFrame,
                 pfad: Path, y_max: float = 35.0) -> plt.Figure:
    """PPDA je Spieltag: Leverkusen (Pressing) und Gegner (Pressing gegen Leverkusen).

    Niedriger = intensiveres Pressing. Werte über ``y_max`` werden am oberen Rand markiert und
    mit ihrem echten Wert beschriftet, damit einzelne Ausreißer die Skala nicht zerdrücken.
    """
    info = spiele[["match_id", "match_week", "home_team", "away_team", "home_score", "away_score"]]
    team = ppda_team.merge(info, on="match_id").sort_values("match_week")
    gegner = ppda_gegner.merge(info, on="match_id").sort_values("match_week")

    fig, ax = plt.subplots(figsize=(13, 6.5))
    fig.subplots_adjust(top=0.82, bottom=0.14, left=0.06, right=0.86)
    for df, farbe, name, z in [(gegner, "#8a8a8a", tx("Gegner", "Opponents"), 2),
                               (team, FARBE_TEAM, "Leverkusen", 3)]:
        y = df["ppda"].clip(upper=y_max)
        ax.plot(df["match_week"], y, color=farbe, lw=2, marker="o", ms=6, zorder=z,
                markeredgecolor="white", markeredgewidth=1.5)
        for w, wert in zip(df["match_week"], df["ppda"]):
            if wert > y_max:                                   # gekappter Ausreißer
                ax.annotate(f"{zahl(wert, 1)}", (w, y_max), xytext=(0, 8),
                            textcoords="offset points", ha="center", fontsize=9, color=TEXT)
        saison = df["gegnerpaesse"].sum() / df["defensivaktionen"].sum()
        # Direkte Beschriftung am Linienende statt Legende
        ax.text(34.8, min(df["ppda"].iloc[-1], y_max), f"{name}\n{tx('Saison', 'Season')}: {zahl(saison, 1)}",
                va="center", ha="left", fontsize=10, color=TEXT, fontweight="bold")

    ax.set_xlim(0.5, 34.5)
    ax.set_ylim(0, y_max + 3)
    ax.set_xticks(range(1, 35))
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.set_xlabel(tx("Spieltag", "Matchday"), color=TEXT_GRAU)
    ax.set_ylabel(tx("PPDA (niedriger = intensiveres Pressing)", "PPDA (lower = more intense pressing)"),
                  color=TEXT_GRAU)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.spines["bottom"].set_color(LINIEN_FELD)

    fig.text(0.06, 0.93, tx("Pressing-Intensität je Spieltag (PPDA)", "Pressing intensity by matchday (PPDA)"),
             fontsize=18, color=TEXT,
             fontweight="bold", ha="left")
    fig.text(0.06, 0.875, tx("Rot: Leverkusens Pressing · Grau: Pressing der Gegner gegen Leverkusen · "
                             "Gegnerische Pässe ÷ eigene Defensivaktionen in den vorderen 60 % des Feldes",
                             "Red: Leverkusen's pressing · grey: opponents' pressing against Leverkusen · "
                             "opponent passes ÷ defensive actions in the front 60% of the pitch"),
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, tx(f"Werte über {y_max:g} am oberen Rand markiert",
                       f"values above {y_max:g} marked at the top edge"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def xg_xa_streuung(profile: pd.DataFrame, pfad: Path, min_beschriftung: float = 0.15) -> plt.Figure:
    """Streudiagramm npxG pro 90 (Torgefahr selbst) gegen xA pro 90 (Chancen für andere).

    Nur Spieler mit ausreichend Minuten. Beschriftet werden Spieler mit npxG + xA pro 90
    ab ``min_beschriftung``; die übrigen erscheinen als graue Punkte.
    """
    df = profile[profile["ausreichend_minuten"]].copy()
    stark = df["npxg_plus_xa_p90"] >= min_beschriftung

    fig, ax = plt.subplots(figsize=(11, 8))
    fig.subplots_adjust(top=0.84, bottom=0.11, left=0.09, right=0.96)
    ax.scatter(df.loc[~stark, "npxg_p90"], df.loc[~stark, "xa_p90"], s=60, color="#b5b5b5",
               edgecolors="white", linewidths=1.5, zorder=2)
    ax.scatter(df.loc[stark, "npxg_p90"], df.loc[stark, "xa_p90"], s=90, color=FARBE_TEAM,
               edgecolors="white", linewidths=2, zorder=3)

    x_max = df["npxg_p90"].max() * 1.15
    y_max = df["xa_p90"].max() * 1.25
    ax.set_xlim(-0.02, x_max)
    ax.set_ylim(-0.02, y_max)

    # Beschriftung: aus vier Kandidaten die Stelle mit dem meisten Abstand zu Punkten und Namen
    punkte = [(x / x_max, y / y_max) for x, y in zip(df["npxg_p90"], df["xa_p90"])]
    kandidaten = [(10, 0, "left", "center"), (-10, 0, "right", "center"),
                  (0, 10, "center", "bottom"), (0, -12, "center", "top")]
    belegt = []
    for r in df[stark].sort_values("npxg_plus_xa_p90", ascending=False).itertuples():
        px, py = r.npxg_p90 / x_max, r.xa_p90 / y_max

        def abstand(k):
            lx, ly = px + k[0] / 700 * (3 if k[2] != "center" else 1), py + k[1] / 500
            andere = [p for p in punkte if p != (px, py)] + belegt
            return min(((lx - ax_) ** 2 + (ly - ay) ** 2) ** 0.5 for ax_, ay in andere)

        dx, dy, ha, va = max(kandidaten, key=abstand)
        ax.annotate(f"{_nachname(r.anzeigename)} {zahl(r.npxg_plus_xa_p90, 2)}",
                    (r.npxg_p90, r.xa_p90), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va=va, fontsize=10, color=TEXT)
        belegt.append((px + dx / 700 * 3, py + dy / 500))

    ax.set_xlabel(tx("npxG pro 90 – eigene Torgefahr (ohne Elfmeter)",
                     "npxG per 90 – own goal threat (excl. penalties)"), color=TEXT_GRAU)
    ax.set_ylabel(tx("xA pro 90 – vorbereitete Chancen", "xA per 90 – chances created"), color=TEXT_GRAU)
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.xaxis.set_major_formatter(lambda v, _: zahl(v, 1))
    ax.yaxis.set_major_formatter(lambda v, _: zahl(v, 2))
    ax.grid(color="#e6e6e6", lw=0.8)
    for seite in ("top", "right"):
        ax.spines[seite].set_visible(False)
    for seite in ("left", "bottom"):
        ax.spines[seite].set_color(LINIEN_FELD)

    fig.text(0.09, 0.935, tx("Wer schafft Torgefahr? Schüsse und Vorlagen pro 90 Minuten",
                             "Who creates the danger? Shooting and chance creation per 90"),
             fontsize=17, color=TEXT, fontweight="bold", ha="left")
    fig.text(0.09, 0.885, tx(f"Spieler mit mind. {config.MIN_MINUTEN} Minuten · Zahl am Namen = "
                             "npxG + xA pro 90 · grau: unter "
                             f"{zahl(min_beschriftung, 2)} npxG + xA pro 90",
                             f"Players with min. {config.MIN_MINUTEN} minutes · number next to name = "
                             f"npxG + xA per 90 · grey: below {zahl(min_beschriftung, 2)} npxG + xA per 90"),
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, tx("xG-Modell: StatsBomb", "xG model: StatsBomb"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


PROFIL_SPALTEN = [
    ("npxg_p90", "npxG", 2), ("xa_p90", "xA", 2), ("schluesselpaesse_p90", "Schlüssel-\npässe", 1),
    ("progressive_paesse_p90", "Progr.\nPässe", 1),
    ("progressive_ballfuehrungen_p90", "Progr.\nBallführ.", 1),
    ("pressures_p90", "Pressures", 1), ("ballgewinne_p90", "Ball-\ngewinne", 1),
]


def profil_tabelle(profile: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Farbige Tabelle der Feldspieler (≥ Mindestminuten): Werte pro 90 je Kennzahl.

    Farbe = Rang innerhalb des Kaders je Spalte (dunkel = höchster Wert). So sieht man auf
    einen Blick, wer in welchem Bereich heraussticht – über Kennzahlen mit ganz
    unterschiedlichen Größenordnungen hinweg. Torhüter sind ausgenommen (ihre Ballgewinne
    sind vor allem gefangene Flanken).
    """
    from matplotlib import colormaps

    df = profile[profile["ausreichend_minuten"] & (profile["hauptposition"] != "Goalkeeper")]
    df = df.sort_values("npxg_plus_xa_p90", ascending=False).reset_index(drop=True)
    spalten = [s for s, _, _ in PROFIL_SPALTEN]
    rang = df[spalten].rank(pct=True)                    # 0..1 je Spalte
    farbskala = colormaps["Reds"]

    zeilen, n_spalten = len(df), len(spalten)
    fig, ax = plt.subplots(figsize=(12.5, 0.48 * zeilen + 2.6))
    fig.subplots_adjust(top=1 - 1.9 / (0.48 * zeilen + 2.6), bottom=0.6 / (0.48 * zeilen + 2.6),
                        left=0.2, right=0.98)
    for i, r in df.iterrows():
        for j, (spalte, _, stellen) in enumerate(PROFIL_SPALTEN):
            wert = rang.loc[i, spalte]
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=farbskala(0.05 + 0.75 * wert),
                                       edgecolor="white", linewidth=2))
            ax.text(j + 0.5, i + 0.5, zahl(r[spalte], stellen), ha="center", va="center",
                    fontsize=10.5, color="white" if wert > 0.7 else TEXT)
        ax.text(-0.15, i + 0.5, r["anzeigename"], ha="right", va="center", fontsize=10.5,
                color=TEXT, fontweight="bold")
        ax.text(-0.15, i + 0.82, f"{zahl(r['minuten'])} {tx('Min.', 'mins')}", ha="right", va="center",
                fontsize=8, color=TEXT_GRAU)
    for j, (_, titel, _) in enumerate(PROFIL_SPALTEN):
        ax.text(j + 0.5, -0.2, begriff(titel), ha="center", va="bottom", fontsize=10, color=TEXT_GRAU)

    ax.set_xlim(0, n_spalten)
    ax.set_ylim(zeilen, 0)
    ax.axis("off")
    fig.text(0.02, 1 - 0.45 / (0.48 * zeilen + 2.6), tx("Spielerprofile pro 90 Minuten", "Player profiles per 90 minutes"),
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, 1 - 0.95 / (0.48 * zeilen + 2.6),
             tx(f"Feldspieler mit mind. {config.MIN_MINUTEN} Minuten · sortiert nach npxG + xA pro 90 · "
                "Farbe = Rang im Kader je Spalte (dunkel = Bestwert)",
                f"Outfield players with min. {config.MIN_MINUTEN} minutes · sorted by npxG + xA per 90 · "
                "colour = squad rank per column (dark = best)"),
             fontsize=11, color=TEXT_GRAU, ha="left", va="top")
    _fusszeile(fig, tx("Definitionen siehe README", "definitions: see README"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


FARBE_GEGNER = "#9a9a9a"

# Darstellung der Werte im Teamvergleich: Kennzahl → (Format, Nachkommastellen)
_VERGLEICH_FORMAT = {"passanteil": ("prozent", 0), "passquote": ("prozent", 0),
                     "npxg": ("zahl", 2), "high_turnovers": ("zahl", 1)}


def _vergleich_text(kennzahl: str, wert: float) -> str:
    art, stellen = _VERGLEICH_FORMAT.get(kennzahl, ("zahl", 1))
    return prozent(wert * 100, stellen) if art == "prozent" else zahl(wert, stellen)


def vergleich_gegner(saison: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Leverkusen gegen die Gegner: Saisonwert je Kennzahl als Hantel-Diagramm.

    Jede Zeile hat ihre eigene Skala (0 bis größerer Wert), weil die Kennzahlen
    unterschiedliche Einheiten haben; die echten Werte stehen deshalb als Zahl daneben.
    Rechts: in wie vielen Spielen Leverkusen besser war (bei PPDA: niedriger).
    """
    n = len(saison)
    fig, ax = plt.subplots(figsize=(12, 0.55 * n + 2.8))
    hoehe = 0.55 * n + 2.8
    fig.subplots_adjust(left=0.27, right=0.80, top=1 - 1.75 / hoehe, bottom=0.7 / hoehe)

    for i, r in enumerate(saison.itertuples()):
        groesser = max(r.team, r.gegner)
        pos_t, pos_g = r.team / groesser, r.gegner / groesser
        ax.plot([0, 1], [i, i], color="#ececec", lw=1, zorder=1, solid_capstyle="round")
        ax.plot([pos_t, pos_g], [i, i], color=LINIEN_FELD, lw=2, zorder=2)
        ax.scatter([pos_g], [i], s=110, color=FARBE_GEGNER, edgecolors="white", linewidths=2, zorder=3)
        ax.scatter([pos_t], [i], s=110, color=FARBE_TEAM, edgecolors="white", linewidths=2, zorder=4)
        for pos, wert, andere in ((pos_t, r.team, pos_g), (pos_g, r.gegner, pos_t)):
            rechts = pos >= andere
            ax.annotate(_vergleich_text(r.kennzahl, wert), (pos, i),
                        xytext=(9 if rechts else -9, 0), textcoords="offset points",
                        ha="left" if rechts else "right", va="center", fontsize=10.5, color=TEXT,
                        fontweight="bold" if wert == r.team else "normal")
        ax.text(-0.03, i, begriff(r.bezeichnung), ha="right", va="center", fontsize=11, color=TEXT,
                transform=ax.get_yaxis_transform())
        ax.text(1.06, i, f"{r.spiele_besser} {tx('von', 'of')} {r.spiele}", ha="left", va="center",
                fontsize=11, color=TEXT, transform=ax.get_yaxis_transform())

    ax.text(1.06, -0.9, tx("Spiele, in denen\nLeverkusen besser war",
                           "Matches in which\nLeverkusen were better"), ha="left", va="bottom",
            fontsize=9.5, color=TEXT_GRAU, transform=ax.get_yaxis_transform())
    ax.set_xlim(-0.12, 1.12)
    ax.set_ylim(n - 0.5, -0.9)
    ax.axis("off")

    oben = 1 - 0.45 / hoehe
    fig.text(0.02, oben, tx("Leverkusen gegen die Gegner – Saisonvergleich",
                            "Leverkusen vs. their opponents – season comparison"),
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, oben - 0.5 / hoehe,
             tx("Gleiche Definitionen für beide Seiten · Quoten als Summe ÷ Summe · "
                "jede Zeile mit eigener Skala",
                "Same definitions for both sides · ratios as sum ÷ sum · each row on its own scale"),
             fontsize=11, color=TEXT_GRAU, ha="left", va="top")
    for x, farbe, name in ((0.02, FARBE_TEAM, "Leverkusen"), (0.14, FARBE_GEGNER, tx("Gegner (Durchschnitt)", "Opponents (average)"))):
        y = oben - 0.95 / hoehe
        fig.add_artist(matplotlib.lines.Line2D([x + 0.006], [y], marker="o", markersize=9,
                                               color=farbe, transform=fig.transFigure))
        fig.text(x + 0.018, y, name, fontsize=10.5, color=TEXT, ha="left", va="center")
    _fusszeile(fig, tx("Pressures und Ballgewinne je 100 Pässe des Gegners (ballbesitzbereinigt)",
                       "pressures and ball recoveries per 100 opponent passes (possession-adjusted)"))

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def tore_nach_phase(phasen: pd.DataFrame, schluss: dict, pfad: Path) -> plt.Figure:
    """Tore (nach oben, rot) und Gegentore (nach unten, grau) je Spielphase.

    Der Kasten fasst die Schlussphase ab config.SCHLUSSPHASE_AB_MINUTE zusammen: Tore,
    Gegentore und deren Punktwert (siehe kennzahlen.tore_mit_punktwert).
    """
    fig, ax = plt.subplots(figsize=(12, 7.2))
    fig.subplots_adjust(top=0.80, bottom=0.14, left=0.04, right=0.98)
    x = range(len(phasen))
    ax.bar(x, phasen["tore"], width=0.62, color=FARBE_TEAM, zorder=2)
    ax.bar(x, -phasen["gegentore"], width=0.62, color=FARBE_GEGNER, zorder=2)
    for i, r in enumerate(phasen.itertuples()):
        ax.text(i, r.tore + 0.4, str(r.tore), ha="center", va="bottom", fontsize=12,
                color=TEXT, fontweight="bold")
        ax.text(i, -r.gegentore - 0.4, str(r.gegentore), ha="center", va="top", fontsize=11,
                color=TEXT_GRAU)
        ax.text(i, -8.6, begriff(r.phase), ha="center", va="top", fontsize=10.5, color=TEXT)
    ax.axhline(0, color=LINIEN_FELD, lw=1, zorder=1)
    ax.axvline(3.5, color=LINIEN_FELD, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(1.5, 19.2, tx("1. Halbzeit", "1st half"), ha="center", fontsize=10, color=TEXT_GRAU)
    ax.text(5.5, 19.2, tx("2. Halbzeit", "2nd half"), ha="center", fontsize=10, color=TEXT_GRAU)
    ax.text(-0.5, 0.6, tx("Tore ↑", "Scored ↑"), ha="right", va="bottom", fontsize=10, color=TEXT_GRAU)
    ax.text(-0.5, -0.6, tx("Gegentore ↓", "Conceded ↓"), ha="right", va="top", fontsize=10,
            color=TEXT_GRAU)
    ax.set_xlim(-1.4, len(phasen) - 0.5)
    ax.set_ylim(-10, 20.5)
    ax.axis("off")

    kasten = tx(f"Ab der {config.SCHLUSSPHASE_AB_MINUTE}. Minute: {schluss['spaete_tore']} Tore, "
                f"{schluss['spaete_gegentore']} Gegentore\n"
                f"Späte Tore brachten {schluss['punkte_durch_spaete_tore']:+d} Punkte "
                f"in {schluss['spiele_mit_punkten_durch_spaete_tore']} Spielen,\n"
                f"späte Gegentore kosteten {abs(schluss['punkte_durch_spaete_gegentore'])} Punkte",
                f"From the {config.SCHLUSSPHASE_AB_MINUTE}th minute: {schluss['spaete_tore']} scored, "
                f"{schluss['spaete_gegentore']} conceded\n"
                f"Late goals earned {schluss['punkte_durch_spaete_tore']:+d} points "
                f"in {schluss['spiele_mit_punkten_durch_spaete_tore']} matches,\n"
                f"late goals conceded cost {abs(schluss['punkte_durch_spaete_gegentore'])} points")
    ax.text(2.0, 15.5, kasten, ha="center", va="center", fontsize=11, color=TEXT, linespacing=1.5,
            bbox={"boxstyle": "round,pad=0.7", "facecolor": "#f6f6f6", "edgecolor": LINIEN_FELD})

    fig.text(0.04, 0.93, tx(f"Spät gefährlich: {phasen['tore'].iloc[-1]} Tore in der Nachspielzeit, "
                            f"{phasen['gegentore'].iloc[-1]} Gegentore",
                            f"Late danger: {phasen['tore'].iloc[-1]} stoppage-time goals, "
                            f"{phasen['gegentore'].iloc[-1]} conceded"),
             fontsize=17, color=TEXT, fontweight="bold", ha="left")
    fig.text(0.04, 0.875, tx("Tore und Gegentore von Leverkusen je Spielphase · „45.+“ und „90.+“ = "
                             "Nachspielzeit · Eigentore des Gegners zählen als Tor",
                             "Leverkusen goals scored and conceded by match phase · “45+” and “90+” = "
                             "stoppage time · opponent own goals count as goals"),
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, tx("Punktwert = Punkte nach dem Tor − Punkte davor",
                       "points value = points after the goal − points before"))
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


SPIELSTAND_ZEILEN = [
    ("passanteil", "Passanteil (Ballbesitz)", "prozent"),
    ("passquote", "Passquote", "prozent"),
    ("progressive_paesse_p90", "Progressive Pässe pro 90", 1),
    ("schuesse_p90", "Schüsse pro 90", 1),
    ("npxg_p90", "npxG pro 90", 2),
    ("npxg_gegner_p90", "npxG des Gegners pro 90", 2),
    ("ppda", "PPDA (niedriger = mehr Pressing)", 1),
    ("pressures_je_100", "Pressures je 100 Gegnerpässe", 1),
    ("ballgewinne_je_100", "Ballgewinne je 100 Gegnerpässe", 1),
]


def spielstand_tabelle(stand: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Tabelle: Leverkusens Kennzahlen bei Führung, Unentschieden und Rückstand.

    Farbe je Zeile: dunkel = höchster der drei Werte; bei PPDA umgekehrt (dunkel = niedrigster
    Wert = stärkstes Pressing), damit dunkel überall „mehr Aktivität“ bedeutet.
    """
    from matplotlib import colormaps

    farbskala = colormaps["Reds"]
    zeilen, spalten = len(SPIELSTAND_ZEILEN) + 1, len(stand)
    hoehe = 0.55 * zeilen + 2.6
    fig, ax = plt.subplots(figsize=(11.5, hoehe))
    fig.subplots_adjust(top=1 - 2.0 / hoehe, bottom=0.6 / hoehe, left=0.33, right=0.98)

    for j, r in enumerate(stand.itertuples()):
        ax.text(j + 0.5, -0.55, begriff(r.spielstand), ha="center", va="bottom", fontsize=12.5,
                color=TEXT, fontweight="bold")
        ax.text(j + 0.5, -0.12, f"{zahl(r.minuten)} {tx('Min.', 'mins')} ({prozent(r.anteil_minuten * 100)})",
                ha="center", va="bottom", fontsize=9.5, color=TEXT_GRAU)
    for i, (spalte, titel, format_) in enumerate(SPIELSTAND_ZEILEN):
        rang = stand[spalte].rank(pct=True, ascending=spalte != "ppda")
        for j, (wert, rg) in enumerate(zip(stand[spalte], rang)):
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=farbskala(0.08 + 0.45 * rg),
                                       edgecolor="white", linewidth=2))
            text = prozent(wert * 100) if format_ == "prozent" else zahl(wert, format_)
            ax.text(j + 0.5, i + 0.5, text, ha="center", va="center", fontsize=11.5,
                    color=TEXT)
        ax.text(-0.08, i + 0.5, begriff(titel), ha="right", va="center", fontsize=11, color=TEXT)
    i = len(SPIELSTAND_ZEILEN)
    for j, r in enumerate(stand.itertuples()):
        ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="#f6f6f6", edgecolor="white", linewidth=2))
        ax.text(j + 0.5, i + 0.5, f"{r.tore} : {r.gegentore}", ha="center", va="center",
                fontsize=11.5, color=TEXT, fontweight="bold")
    ax.text(-0.08, i + 0.5, tx("Tore : Gegentore", "Scored : conceded"), ha="right", va="center", fontsize=11, color=TEXT)

    ax.set_xlim(0, spalten)
    ax.set_ylim(zeilen, -0.6)
    ax.axis("off")
    fig.text(0.02, 1 - 0.4 / hoehe, tx("Wie spielt Leverkusen je nach Spielstand?",
                                       "How do Leverkusen play depending on the game state?"),
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, 1 - 0.9 / hoehe,
             tx("Saisonwerte je Spielstand · pro 90 = bezogen auf die Minuten in diesem Spielstand · "
                "Farbe: dunkel = höchster Wert der Zeile (PPDA: niedrigster)",
                "Season values by game state · per 90 = relative to the minutes in that game state · "
                "colour: dark = highest value in the row (PPDA: lowest)"),
             fontsize=10.5, color=TEXT_GRAU, ha="left", va="top")
    _fusszeile(fig, tx("Spielstand aus den Toren vor jeder Aktion",
                       "game state from the goals before each action"))
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def _gegner_kurz(name: str) -> str:
    """Kürzere Vereinsnamen für die Beschriftung (Deutsch: deutsche Namen, Englisch: StatsBomb-Namen)."""
    if _sprache == "en":
        return {"Borussia Mönchengladbach": "Mönchengladbach",
                "Borussia Dortmund": "Dortmund"}.get(name, name)
    return {"Bayern Munich": "Bayern München", "Borussia Mönchengladbach": "Mönchengladbach",
            "Borussia Dortmund": "Dortmund", "FC Köln": "1. FC Köln"}.get(name, name)


def spieluebersicht_grafik(uebersicht: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Alle 34 Spiele: xG Leverkusen (rot) gegen xG des Gegners (grau), daneben das Ergebnis.

    Gemeinsame xG-Achse für alle Zeilen. Grau hinterlegt: Spiele, in denen der Gegner mehr
    xG hatte. xG inkl. Elfmeter, weil auch das Ergebnis Elfmetertore enthält.
    """
    n = len(uebersicht)
    hoehe = 0.36 * n + 2.6
    fig, ax = plt.subplots(figsize=(11, hoehe))
    fig.subplots_adjust(left=0.30, right=0.86, top=1 - 1.75 / hoehe, bottom=0.85 / hoehe)
    x_max = max(uebersicht["xg"].max(), uebersicht["xg_gegner"].max()) * 1.08

    for i, r in enumerate(uebersicht.itertuples()):
        if r.xg_differenz < 0:
            ax.axhspan(i - 0.5, i + 0.5, color="#f1f1f1", zorder=0)
        ax.plot([r.xg, r.xg_gegner], [i, i], color=LINIEN_FELD, lw=2, zorder=1)
        ax.scatter([r.xg_gegner], [i], s=55, color=FARBE_GEGNER, edgecolors="white", linewidths=1.5, zorder=2)
        ax.scatter([r.xg], [i], s=55, color=FARBE_TEAM, edgecolors="white", linewidths=1.5, zorder=3)
        ort = "H" if r.heim else "A"
        ax.text(-0.02, i, f"{r.spieltag:>2}{tx('.', '')}  {_gegner_kurz(r.gegner)} ({ort})", ha="right",
                va="center", fontsize=10, color=TEXT, transform=ax.get_yaxis_transform())
        ax.text(1.03, i, f"{r.tore}:{r.gegentore}", ha="left", va="center", fontsize=10.5,
                color=TEXT, fontweight="bold", transform=ax.get_yaxis_transform())
        ax.text(1.12, i, zahl(r.xg_differenz, 2) if r.xg_differenz < 0 else "+" + zahl(r.xg_differenz, 2),
                ha="left", va="center", fontsize=9.5, color=TEXT_GRAU, transform=ax.get_yaxis_transform())
    ax.text(1.03, -1.1, tx("Tore", "Score"), ha="left", va="bottom", fontsize=9.5, color=TEXT_GRAU,
            transform=ax.get_yaxis_transform())
    ax.text(1.12, -1.1, tx("xG-Diff.", "xG diff."), ha="left", va="bottom", fontsize=9.5, color=TEXT_GRAU,
            transform=ax.get_yaxis_transform())

    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlim(0, x_max)
    ax.xaxis.set_major_formatter(lambda v, _: zahl(v, 1))
    ax.tick_params(axis="x", colors=TEXT_GRAU, labelsize=9, length=0)
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.spines["bottom"].set_color(LINIEN_FELD)
    ax.set_xlabel(tx("xG im Spiel (inkl. Elfmeter)", "xG in the match (incl. penalties)"),
                  color=TEXT_GRAU, fontsize=10)

    oben = 1 - 0.4 / hoehe
    weniger = int((uebersicht["xg_differenz"] < 0).sum())
    fig.text(0.02, oben, tx(f"34 Spiele, 34-mal ungeschlagen – {weniger}-mal mit weniger xG als der Gegner",
                            f"34 matches, unbeaten in all 34 – less xG than the opponent in {weniger}"),
             fontsize=16, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, oben - 0.45 / hoehe,
             tx("Chancen (xG) beider Teams und Ergebnis je Spieltag · grau hinterlegt: Gegner mit mehr xG",
                "Chances (xG) of both teams and result by matchday · grey background: opponent had more xG"),
             fontsize=10.5, color=TEXT_GRAU, ha="left", va="top")
    y = oben - 0.85 / hoehe
    for x, farbe, name in ((0.02, FARBE_TEAM, "Leverkusen"), (0.14, FARBE_GEGNER, tx("Gegner", "Opponent"))):
        fig.add_artist(matplotlib.lines.Line2D([x + 0.006], [y], marker="o", markersize=8,
                                               color=farbe, transform=fig.transFigure))
        fig.text(x + 0.018, y, name, fontsize=10, color=TEXT, ha="left", va="center")
    _fusszeile(fig, tx("xG-Modell: StatsBomb · H = Heimspiel, A = Auswärtsspiel",
                       "xG model: StatsBomb · H = home, A = away"))
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


_MONATE_EN = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# Kennzahlen im Spielbericht: (Spalte in vergleich_spiele, Bezeichnung, Format)
SPIELBERICHT_KENNZAHLEN = [
    ("passanteil", "Passanteil", "prozent"), ("passquote", "Passquote", "prozent"),
    ("schuesse", "Schüsse", 0), ("xg", "xG", 2), ("progressive_paesse", "Progressive Pässe", 0),
    ("progressive_ballfuehrungen", "Progr. Ballführungen", 0),
    ("ppda", "PPDA", 1), ("pressures_je_100", "Pressures je 100 Gegnerpässe", 1),
    ("ballgewinne", "Ballgewinne", 0), ("high_turnovers", "High Turnovers", 0),
]


def _wert_text(wert, format_) -> str:
    if pd.isna(wert):
        return "–"
    return prozent(wert * 100) if format_ == "prozent" else zahl(wert, format_)


def spielbericht(spiel: pd.Series, werte: pd.DataFrame, verlauf: pd.DataFrame,
                 knoten: pd.DataFrame, kanten: pd.DataFrame, namen: pd.Series,
                 spieler: pd.DataFrame, pfad: Path, bis_minute: int | None = None,
                 min_paesse: int = config.SPIELBERICHT_MIN_PAESSE) -> plt.Figure:
    """Eine Seite je Spiel: xG-Verlauf, Kennzahlen beider Teams, Passnetzwerk der Startelf,
    wichtigste Leverkusen-Spieler.

    ``spiel``: Zeile aus kennzahlen.spieluebersicht; ``werte``: die zwei Zeilen dieses Spiels aus
    kennzahlen.teamvergleich_je_spiel; ``verlauf``: kennzahlen.xg_verlauf; ``knoten``/``kanten``:
    kennzahlen.passnetzwerk für dieses Spiel (Startelf bis zum ersten Wechsel);
    ``spieler``: kennzahlen.spieler_im_spiel; ``namen``: Anzeigename je player_id;
    ``bis_minute``: Minute des ersten Wechsels (Ende des Passnetzwerk-Zeitraums).
    """
    team = werte.set_index("seite").loc["team"]
    gegner = werte.set_index("seite").loc["gegner"]
    gegner_name = _gegner_kurz(spiel["gegner"])

    fig = plt.figure(figsize=(16, 11.5))
    raster = fig.add_gridspec(2, 2, width_ratios=[1.45, 1], height_ratios=[1, 1.25],
                              left=0.05, right=0.97, top=0.84, bottom=0.06, hspace=0.32, wspace=0.12)

    # Kopf
    heim, gast = (config.TEAM, gegner_name) if spiel["heim"] else (gegner_name, config.TEAM)
    tore_h, tore_g = (spiel["tore"], spiel["gegentore"]) if spiel["heim"] else (spiel["gegentore"], spiel["tore"])
    fig.text(0.05, 0.955, f"{heim} {tore_h}:{tore_g} {gast}", fontsize=22, color=TEXT,
             fontweight="bold", ha="left", va="top")
    tag = pd.to_datetime(spiel["datum"])
    datum = tx(tag.strftime("%d.%m.%Y"), f"{tag.day} {_MONATE_EN[tag.month - 1]} {tag.year}")
    xg_text = f"xG Leverkusen {zahl(spiel['xg'], 2)} – {zahl(spiel['xg_gegner'], 2)} {gegner_name}"
    fig.text(0.05, 0.905, tx(f"Spielbericht · {spiel['spieltag']}. Spieltag · {datum} · {xg_text}",
                             f"Match report · Matchday {spiel['spieltag']} · {datum} · {xg_text}"),
             fontsize=12, color=TEXT_GRAU, ha="left", va="top")

    # 1) xG-Verlauf
    ax = fig.add_subplot(raster[0, 0])
    ende = verlauf.attrs.get("spielende", 95.0)
    hz = verlauf.attrs.get("halbzeit1_ende", 45.0)
    for name, farbe, xg_gesamt, legende_x in (
            (gegner["team_name"], FARBE_GEGNER, gegner["xg"], 0.30),
            (config.TEAM, FARBE_TEAM, team["xg"], 0.02)):
        teil = verlauf[verlauf["team"] == name]
        x = [0, *teil["zeit_fortlaufend"], ende]
        y = [0, *teil["xg_kumuliert"], teil["xg_kumuliert"].iloc[-1] if len(teil) else 0]
        ax.step(x, y, where="post", color=farbe, lw=2.2, zorder=2)
        ax.plot([legende_x, legende_x + 0.03], [0.93, 0.93], color=farbe, lw=2.5,
                transform=ax.transAxes)
        ax.text(legende_x + 0.04, 0.93, f"{'Leverkusen' if name == config.TEAM else gegner_name} "
                                        f"{zahl(xg_gesamt, 2)} xG", fontsize=10.5, color=TEXT,
                va="center", ha="left", transform=ax.transAxes)
        for t in teil[teil["tor"]].itertuples():
            ax.scatter([t.zeit_fortlaufend], [t.xg_kumuliert], s=70, color=farbe,
                       edgecolors="white", linewidths=1.5, zorder=3)
            schuetze = (_nachname(namen.get(t.player_id, t.player)) if pd.notna(t.player_id)
                        else tx("Eigentor", "OG"))
            regulaer = 45 if t.period == 1 else 90
            if t.zeit < regulaer:
                minute = tx(f"{int(t.zeit) + 1}.", f"{int(t.zeit) + 1}'")
            else:
                nachspiel = int(t.zeit) + 1 - regulaer
                minute = tx(f"{regulaer}.+{nachspiel}", f"{regulaer}+{nachspiel}'")
            ax.annotate(f"{schuetze} {minute}", (t.zeit_fortlaufend, t.xg_kumuliert),
                        xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9,
                        color=TEXT)
    ax.axvline(hz, color=LINIEN_FELD, lw=1, ls=(0, (3, 3)), zorder=1)
    verschiebung = max(hz - 45, 0)
    ticks = [0, 15, 30, 45 + verschiebung, 60 + verschiebung, 75 + verschiebung, 90 + verschiebung]
    ax.set_xticks(ticks, ["0", "15", "30", "45", "60", "75", "90"])
    ax.set_xlim(0, ende + 1.5)
    ax.set_ylim(0, max(verlauf["xg_kumuliert"].max() if len(verlauf) else 0.5, 0.5) * 1.35)
    ax.yaxis.set_major_formatter(lambda v, _: zahl(v, 1))
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for seite in ("top", "right"):
        ax.spines[seite].set_visible(False)
    for seite in ("left", "bottom"):
        ax.spines[seite].set_color(LINIEN_FELD)
    ax.set_title(tx("xG-Verlauf (kumuliert, Punkte = Tore)", "xG race (cumulative, dots = goals)"), loc="left", fontsize=13, color=TEXT,
                 fontweight="bold", pad=10)

    # 2) Kennzahlen beider Teams
    ax = fig.add_subplot(raster[0, 1])
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(len(SPIELBERICHT_KENNZAHLEN) + 0.4, -1.2)
    ax.text(0.62, -0.9, "Leverkusen", ha="center", fontsize=10.5, color=TEXT, fontweight="bold")
    ax.text(0.88, -0.9, gegner_name, ha="center", fontsize=10.5, color=TEXT, fontweight="bold")
    for i, (spalte, titel, format_) in enumerate(SPIELBERICHT_KENNZAHLEN):
        if i % 2 == 0:
            ax.axhspan(i - 0.5, i + 0.5, xmin=0, xmax=1, color="#f6f6f6", zorder=0)
        ax.text(0.0, i, begriff(titel), ha="left", va="center", fontsize=10.5, color=TEXT)
        ax.text(0.62, i, _wert_text(team[spalte], format_), ha="center", va="center",
                fontsize=11, color=TEXT, fontweight="bold")
        ax.text(0.88, i, _wert_text(gegner[spalte], format_), ha="center", va="center",
                fontsize=11, color=TEXT_GRAU)
    ax.set_title(tx("Kennzahlen im Vergleich", "Key stats compared"), loc="left", fontsize=13, color=TEXT,
                 fontweight="bold", pad=10)

    # 3) Passnetzwerk der Startelf
    ax = fig.add_subplot(raster[1, 0])
    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1, pitch_color="white")
    pitch.draw(ax=ax)
    if len(knoten):
        _zeichne_passnetz(pitch, ax, knoten, kanten, namen, min_paesse, kreis=(120, 700), schrift=9.5,
                          kandidaten=[(0, 6), (0, -6), (10, 0), (-10, 0), (9, 6), (-9, 6),
                                      (9, -6), (-9, -6), (0, 9), (0, -9)])
    if bis_minute:
        zeitraum = tx(f"bis zum ersten Wechsel ({bis_minute}. Min.)",
                      f"until the first substitution ({bis_minute}')")
    else:
        zeitraum = tx("bis zum ersten Wechsel", "until the first substitution")
    ax.set_title(tx(f"Passnetzwerk der Startelf {zeitraum} · Linien ab {min_paesse} Pässen · "
                    "Spielrichtung →",
                    f"Starting XI passing network {zeitraum} · lines from {min_paesse} passes · "
                    "direction of play →"), loc="left", fontsize=11.5, color=TEXT, pad=8)

    # 4) Wichtigste Spieler
    ax = fig.add_subplot(raster[1, 1])
    ax.axis("off")
    top = spieler.head(8)
    spalten = [(tx("Min.", "Mins"), "minuten", 0), (tx("Schüsse", "Shots"), "schuesse", 0),
               (tx("Tore", "Goals"), "tore", 0), ("xG", "xg", 2), ("xA", "xa", 2),
               (tx("Progr.", "Prog."), "progressive_aktionen", 0), ("Press.", "pressures", 0)]
    xs = [0.40 + 0.09 * j for j in range(len(spalten))]
    ax.set_xlim(0, 1.02)
    ax.set_ylim(len(top) + 0.4, -1.2)
    for x, (titel, _, _) in zip(xs, spalten):
        ax.text(x, -0.9, titel, ha="center", fontsize=9.5, color=TEXT_GRAU)
    for i, r in enumerate(top.itertuples()):
        if i % 2 == 0:
            ax.axhspan(i - 0.5, i + 0.5, color="#f6f6f6", zorder=0)
        ax.text(0.0, i, r.anzeigename, ha="left", va="center", fontsize=10.5, color=TEXT)
        for x, (_, spalte, stellen) in zip(xs, spalten):
            ax.text(x, i, zahl(getattr(r, spalte), stellen), ha="center", va="center",
                    fontsize=10.5, color=TEXT)
    ax.set_title(tx("Leverkusen-Spieler nach xG + xA", "Leverkusen players by xG + xA"), loc="left", fontsize=13, color=TEXT,
                 fontweight="bold", pad=10)
    ax.text(0.0, len(top) + 0.25, tx("Progr. = progressive Pässe + Ballführungen · Press. = Pressures",
                                     "Prog. = progressive passes + carries · Press. = pressures"),
            fontsize=9, color=TEXT_GRAU, va="top")

    _fusszeile(fig, tx("xG-Modell: StatsBomb · Definitionen siehe README",
                       "xG model: StatsBomb · definitions: see README"))
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=120, facecolor="white")
    return fig


# --- Titelbild -------------------------------------------------------------------------

# Ab diesem Betrag ist ein Balken im Titelbild kaum noch zu sehen → Marker mit Wert
NAHE_NULL_XG = 0.1


def _kaufmaennisch(wert: float, stellen: int = 1) -> float:
    """Kaufmännisch runden (0,05 → 0,1), unabhängig von Gleitkomma-Resten."""
    from decimal import ROUND_HALF_UP, Decimal
    return float(Decimal(str(round(wert, 2))).quantize(Decimal(1).scaleb(-stellen), ROUND_HALF_UP))


def titelbild(uebersicht: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Titelbild für das README: Saisonbilanz als Kennzahlen-Kacheln plus xG-Differenz je Spiel.

    Balken = xG Leverkusen − xG Gegner (inkl. Elfmeter, wie in der Spielübersicht), Farbe =
    Ergebnis (rot Sieg, grau Remis). Bilanz und Tore werden aus den Spielen gezählt.
    """
    siege = int((uebersicht["tore"] > uebersicht["gegentore"]).sum())
    remis = int((uebersicht["tore"] == uebersicht["gegentore"]).sum())
    niederlagen = int((uebersicht["tore"] < uebersicht["gegentore"]).sum())
    tore, gegentore = int(uebersicht["tore"].sum()), int(uebersicht["gegentore"].sum())
    # Summe auf 2 Stellen runden, bevor auf 1 Stelle gerundet wird: Die Spielwerte sind schon
    # zweistellig gerundet, und 72,65 wäre als Gleitkommazahl 72,6499… → fälschlich „72,6“.
    xg = _kaufmaennisch(uebersicht["xg"].sum())
    xg_gegner = _kaufmaennisch(uebersicht["xg_gegner"].sum())
    n = len(uebersicht)

    fig = plt.figure(figsize=(12, 6.2))
    fig.text(0.04, 0.94, tx("Bayer 04 Leverkusen 2023/24 – ungeschlagener Meister",
                            "Bayer 04 Leverkusen 2023/24 – unbeaten champions"),
             fontsize=20, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.04, 0.875, tx(f"Bundesliga, alle {n} Spiele · Analyse mit Python und StatsBomb-Eventdaten",
                             f"Bundesliga, all {n} matches · analysis with Python and StatsBomb event data"),
             fontsize=11.5, color=TEXT_GRAU, ha="left", va="top")

    kacheln = [
        (f"{siege} · {remis} · {niederlagen}", tx("Siege · Remis · Niederlagen", "wins · draws · defeats")),
        (f"{tore}:{gegentore}", tx("Tore", "goals")),
        (f"{zahl(xg, 1)} : {zahl(xg_gegner, 1)}", tx("xG Leverkusen : Gegner", "xG Leverkusen : opponents")),
        (("+" if xg > xg_gegner else "") + zahl((xg - xg_gegner) / n, 2),
         tx("xG-Differenz je Spiel", "xG difference per match")),
    ]
    # Vier gleich breite Spalten über die Breite des Diagramms, Inhalt jeweils zentriert
    links, breite = 0.06, 0.9
    for i, (wert, text) in enumerate(kacheln):
        x = links + breite * (i + 0.5) / len(kacheln)
        fig.text(x, 0.79, wert, fontsize=26, color=FARBE_TEAM if i == 0 else TEXT,
                 fontweight="bold", ha="center", va="top")
        fig.text(x, 0.685, text, fontsize=10.5, color=TEXT_GRAU, ha="center", va="top")

    ax = fig.add_axes([0.06, 0.13, 0.9, 0.42])
    farben = [FARBE_TEAM if t > g else FARBE_GEGNER
              for t, g in zip(uebersicht["tore"], uebersicht["gegentore"])]
    ax.bar(uebersicht["spieltag"], uebersicht["xg_differenz"], width=0.7, color=farben,
           edgecolor="white", linewidth=1)
    ax.axhline(0, color=TEXT_GRAU, lw=0.8)
    # Spiele mit xG-Differenz nahe 0 haben kaum sichtbare Balken: Marker und Wert zeigen,
    # dass dort ein (fast ausgeglichenes) Spiel steht und keine Daten fehlen.
    for spieltag, diff, farbe in zip(uebersicht["spieltag"], uebersicht["xg_differenz"], farben):
        if abs(diff) < NAHE_NULL_XG:
            ax.scatter([spieltag], [0], s=40, color=farbe, edgecolors="white", linewidths=1.2, zorder=3)
            ax.text(spieltag, 0.18, ("+" if diff > 0 else "") + zahl(diff, 2), ha="center",
                    va="bottom", fontsize=8.5, color=TEXT)
    ax.set_xlim(0.3, n + 0.7)
    ax.set_xticks(uebersicht["spieltag"])
    ax.tick_params(axis="x", colors=TEXT_GRAU, labelsize=8.5, length=0)
    ax.tick_params(axis="y", colors=TEXT_GRAU, labelsize=9, length=0)
    ax.yaxis.set_major_formatter(lambda v, _: ("+" if v > 0 else "") + zahl(v, 0))
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for seite in ("top", "right", "left", "bottom"):
        ax.spines[seite].set_visible(False)
    ax.set_xlabel(tx("Spieltag", "Matchday"), color=TEXT_GRAU, fontsize=10)
    ax.set_title(tx("xG-Differenz je Spiel (Leverkusen − Gegner)",
                    "xG difference per match (Leverkusen − opponent)"),
                 loc="left", fontsize=11.5, color=TEXT, pad=22)
    for x, farbe, name in ((0.0, FARBE_TEAM, tx("Sieg", "win")), (0.09, FARBE_GEGNER, tx("Remis", "draw"))):
        ax.add_artist(matplotlib.lines.Line2D([x + 0.006], [1.035], marker="s", markersize=8, color=farbe,
                                              transform=ax.transAxes, clip_on=False))
        ax.text(x + 0.018, 1.035, name, fontsize=10, color=TEXT, ha="left", va="center",
                transform=ax.transAxes)

    _fusszeile(fig, tx("xG-Modell: StatsBomb, inkl. Elfmeter", "xG model: StatsBomb, incl. penalties"))
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig
