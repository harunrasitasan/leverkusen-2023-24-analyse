"""Grafiken: Visualisierungen mit mplsoccer/matplotlib, gespeichert als PNG in docs/.

Gestaltungsregeln für alle Grafiken:
- Jede Grafik nennt die Datenquelle („Daten: StatsBomb Open Data“) in der Fußzeile.
- Eine Farbe für Leverkusen (Datenpunkte), Text in neutralem Grau/Schwarz.
- Dünne Linien, helles Spielfeld, damit die Daten im Vordergrund stehen.
- Spielrichtung immer von links nach rechts (so speichert StatsBomb die Events).
"""

from __future__ import annotations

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
    text = config.QUELLE + " · Bundesliga 2023/24" + (f" · {zusatz}" if zusatz else "")
    fig.text(0.02, 0.015, text, fontsize=9, color=TEXT_GRAU, ha="left", va="bottom")


def zahl_de(wert: float, nachkommastellen: int = 0) -> str:
    """Zahl im deutschen Format: Punkt als Tausender-, Komma als Dezimaltrennzeichen."""
    text = f"{wert:,.{nachkommastellen}f}"                  # 2,262.50 (englisch)
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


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
        ax.text(0, -4, f"{zahl_de(s.progressive_paesse_pro_90, 2)} pro 90 · "
                       f"{s.progressive_paesse} gesamt · {zahl_de(s.minuten)} Min.",
                fontsize=10, color=TEXT_GRAU, ha="left", va="bottom")

    titel = axs["title"]
    titel.text(0, 0.75, "Wer trägt den Ball nach vorne? Progressive Pässe von Bayer Leverkusen",
               fontsize=17, color=TEXT, fontweight="bold", ha="left", va="center")
    titel.text(0, 0.22, f"Top {len(top)} nach progressiven Pässen pro 90 Minuten (mind. "
                        f"{config.MIN_MINUTEN} Min.) · angekommene Pässe aus dem Spiel, "
                        "Wyscout-Definition · Spielrichtung →",
               fontsize=11, color=TEXT_GRAU, ha="left", va="center")
    axs["endnote"].axis("off")
    _fusszeile(fig, "Linie = Pass, Punkt = Ankunft")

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
    titel.text(0, 0.72, "Passnetzwerk Bayer Leverkusen 2023/24", fontsize=18, color=TEXT,
               fontweight="bold", ha="left", va="center")
    titel.text(0, 0.12, f"Stammspieler (≥ {config.STAMMSPIELER_MIN_STARTS} Startelf-Einsätze), "
                        "Anpfiff bis zum ersten Wechsel · Position = Ø Pass- und Annahmeort\n"
                        f"Linien ab {min_paesse} Pässen in der Saison · Spielrichtung →",
               fontsize=11, color=TEXT_GRAU, ha="left", va="center")
    axs["endnote"].axis("off")
    _fusszeile(fig, "Linienstärke = Pässe zwischen zwei Spielern, Kreisgröße = gespielte Pässe")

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
                f"{zahl_de(getattr(z, wert_spalte))}\n{zahl_de(100 * getattr(z, anteil_spalte), 0)} %",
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
        ax.text(-2, (y_grenzen[j] + y_grenzen[j + 1]) / 2, kanal, ha="right", va="center",
                fontsize=10, color=TEXT_GRAU)
    for i, drittel in enumerate(config.DRITTEL_NAMEN):  # Drittel unter dem Feld
        ax.text((x_grenzen[i] + x_grenzen[i + 1]) / 2, config.FELD_BREITE + 3, drittel,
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
        "Wo Leverkusen den Ball nach vorne trägt",
        f"{zahl_de(gesamt)} progressive Ballführungen (Wyscout-Definition) nach Startzone · "
        "Zahl und Anteil je Zone · Spielrichtung →",
        "Zonen: 3 Drittel × 5 Kanäle (Flügel, Halbräume, Zentrum)", pfad)


def karte_pressures_zonen(zonen: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Pressures je Zone (Ergebnis von kennzahlen.pressures_nach_zonen)."""
    gesamt = int(zonen["pressures"].sum())
    gegen = int(zonen["davon_gegenpressing"].sum())
    return zonenkarte(
        zonen, "pressures", "anteil", "Wo Leverkusen presst",
        f"{zahl_de(gesamt)} Pressures, davon {zahl_de(100 * gegen / gesamt, 0)} % Gegenpressing "
        "(≤ 5 s nach Ballverlust) · Zahl und Anteil je Zone · Spielrichtung →",
        "Pressure = Spieler setzt den ballführenden Gegner unter Druck (StatsBomb)", pfad)


def karte_ballgewinne_zonen(zonen: pd.DataFrame, kennzahl: dict, pfad: Path) -> plt.Figure:
    """Ballgewinne je Zone mit 40-m-Bogen für High Turnovers."""
    return zonenkarte(
        zonen, "ballgewinne", "anteil", "Wo Leverkusen den Ball zurückgewinnt",
        f"{zahl_de(kennzahl['ballgewinne'])} Ballgewinne aus dem Spiel · "
        f"{kennzahl['high_turnovers']} High Turnovers (≤ 40 m vor dem Tor), davon "
        f"{kennzahl['high_turnovers_mit_schuss']} mit Schuss · Spielrichtung →",
        "Ballgewinn = neuer Ballbesitz aus dem Spiel, Ort = erste eigene Aktion", pfad,
        kreis_radius_m=config.HIGH_TURNOVER_DISTANZ_M, kreis_text="40 m vor dem Tor")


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
    for df, farbe, name, z in [(gegner, "#8a8a8a", "Gegner", 2),
                               (team, FARBE_TEAM, "Leverkusen", 3)]:
        y = df["ppda"].clip(upper=y_max)
        ax.plot(df["match_week"], y, color=farbe, lw=2, marker="o", ms=6, zorder=z,
                markeredgecolor="white", markeredgewidth=1.5)
        for w, wert in zip(df["match_week"], df["ppda"]):
            if wert > y_max:                                   # gekappter Ausreißer
                ax.annotate(f"{zahl_de(wert, 1)}", (w, y_max), xytext=(0, 8),
                            textcoords="offset points", ha="center", fontsize=9, color=TEXT)
        saison = df["gegnerpaesse"].sum() / df["defensivaktionen"].sum()
        # Direkte Beschriftung am Linienende statt Legende
        ax.text(34.8, min(df["ppda"].iloc[-1], y_max), f"{name}\nSaison: {zahl_de(saison, 1)}",
                va="center", ha="left", fontsize=10, color=TEXT, fontweight="bold")

    ax.set_xlim(0.5, 34.5)
    ax.set_ylim(0, y_max + 3)
    ax.set_xticks(range(1, 35))
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.set_xlabel("Spieltag", color=TEXT_GRAU)
    ax.set_ylabel("PPDA (niedriger = intensiveres Pressing)", color=TEXT_GRAU)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.spines["bottom"].set_color(LINIEN_FELD)

    fig.text(0.06, 0.93, "Pressing-Intensität je Spieltag (PPDA)", fontsize=18, color=TEXT,
             fontweight="bold", ha="left")
    fig.text(0.06, 0.875, "Rot: Leverkusens Pressing · Grau: Pressing der Gegner gegen Leverkusen · "
                          "Gegnerische Pässe ÷ eigene Defensivaktionen in den vorderen 60 % des Feldes",
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, f"Werte über {y_max:g} am oberen Rand markiert")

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
        ax.annotate(f"{_nachname(r.anzeigename)} {zahl_de(r.npxg_plus_xa_p90, 2)}",
                    (r.npxg_p90, r.xa_p90), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va=va, fontsize=10, color=TEXT)
        belegt.append((px + dx / 700 * 3, py + dy / 500))

    ax.set_xlabel("npxG pro 90 – eigene Torgefahr (ohne Elfmeter)", color=TEXT_GRAU)
    ax.set_ylabel("xA pro 90 – vorbereitete Chancen", color=TEXT_GRAU)
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.xaxis.set_major_formatter(lambda v, _: zahl_de(v, 1))
    ax.yaxis.set_major_formatter(lambda v, _: zahl_de(v, 2))
    ax.grid(color="#e6e6e6", lw=0.8)
    for seite in ("top", "right"):
        ax.spines[seite].set_visible(False)
    for seite in ("left", "bottom"):
        ax.spines[seite].set_color(LINIEN_FELD)

    fig.text(0.09, 0.935, "Wer schafft Torgefahr? Schüsse und Vorlagen pro 90 Minuten",
             fontsize=17, color=TEXT, fontweight="bold", ha="left")
    fig.text(0.09, 0.885, f"Spieler mit mind. {config.MIN_MINUTEN} Minuten · Zahl am Namen = "
                          "npxG + xA pro 90 · grau: unter "
                          f"{zahl_de(min_beschriftung, 2)} npxG + xA pro 90",
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, "xG-Modell: StatsBomb")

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
            ax.text(j + 0.5, i + 0.5, zahl_de(r[spalte], stellen), ha="center", va="center",
                    fontsize=10.5, color="white" if wert > 0.7 else TEXT)
        ax.text(-0.15, i + 0.5, r["anzeigename"], ha="right", va="center", fontsize=10.5,
                color=TEXT, fontweight="bold")
        ax.text(-0.15, i + 0.82, f"{zahl_de(r['minuten'])} Min.", ha="right", va="center",
                fontsize=8, color=TEXT_GRAU)
    for j, (_, titel, _) in enumerate(PROFIL_SPALTEN):
        ax.text(j + 0.5, -0.2, titel, ha="center", va="bottom", fontsize=10, color=TEXT_GRAU)

    ax.set_xlim(0, n_spalten)
    ax.set_ylim(zeilen, 0)
    ax.axis("off")
    fig.text(0.02, 1 - 0.45 / (0.48 * zeilen + 2.6), "Spielerprofile pro 90 Minuten",
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, 1 - 0.95 / (0.48 * zeilen + 2.6),
             f"Feldspieler mit mind. {config.MIN_MINUTEN} Minuten · sortiert nach npxG + xA pro 90 · "
             "Farbe = Rang im Kader je Spalte (dunkel = Bestwert)",
             fontsize=11, color=TEXT_GRAU, ha="left", va="top")
    _fusszeile(fig, "Definitionen siehe README")

    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


FARBE_GEGNER = "#9a9a9a"

# Darstellung der Werte im Teamvergleich: Kennzahl → (Format, Nachkommastellen)
_VERGLEICH_FORMAT = {"passanteil": ("prozent", 0), "passquote": ("prozent", 0),
                     "npxg": ("zahl", 2), "high_turnovers": ("zahl", 1)}


def _vergleich_text(kennzahl: str, wert: float) -> str:
    art, stellen = _VERGLEICH_FORMAT.get(kennzahl, ("zahl", 1))
    return f"{zahl_de(wert * 100, stellen)} %" if art == "prozent" else zahl_de(wert, stellen)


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
        ax.text(-0.03, i, r.bezeichnung, ha="right", va="center", fontsize=11, color=TEXT,
                transform=ax.get_yaxis_transform())
        ax.text(1.06, i, f"{r.spiele_besser} von {r.spiele}", ha="left", va="center",
                fontsize=11, color=TEXT, transform=ax.get_yaxis_transform())

    ax.text(1.06, -0.9, "Spiele, in denen\nLeverkusen besser war", ha="left", va="bottom",
            fontsize=9.5, color=TEXT_GRAU, transform=ax.get_yaxis_transform())
    ax.set_xlim(-0.12, 1.12)
    ax.set_ylim(n - 0.5, -0.9)
    ax.axis("off")

    oben = 1 - 0.45 / hoehe
    fig.text(0.02, oben, "Leverkusen gegen die Gegner – Saisonvergleich",
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, oben - 0.5 / hoehe,
             "Gleiche Definitionen für beide Seiten · Quoten als Summe ÷ Summe · "
             "jede Zeile mit eigener Skala",
             fontsize=11, color=TEXT_GRAU, ha="left", va="top")
    for x, farbe, name in ((0.02, FARBE_TEAM, "Leverkusen"), (0.14, FARBE_GEGNER, "Gegner (Durchschnitt)")):
        y = oben - 0.95 / hoehe
        fig.add_artist(matplotlib.lines.Line2D([x + 0.006], [y], marker="o", markersize=9,
                                               color=farbe, transform=fig.transFigure))
        fig.text(x + 0.018, y, name, fontsize=10.5, color=TEXT, ha="left", va="center")
    _fusszeile(fig, "Pressures und Ballgewinne je 100 Pässe des Gegners (ballbesitzbereinigt)")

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
        ax.text(i, -8.6, r.phase, ha="center", va="top", fontsize=10.5, color=TEXT)
    ax.axhline(0, color=LINIEN_FELD, lw=1, zorder=1)
    ax.axvline(3.5, color=LINIEN_FELD, lw=1, ls=(0, (3, 3)), zorder=1)
    ax.text(1.5, 19.2, "1. Halbzeit", ha="center", fontsize=10, color=TEXT_GRAU)
    ax.text(5.5, 19.2, "2. Halbzeit", ha="center", fontsize=10, color=TEXT_GRAU)
    ax.text(-0.5, 0.6, "Tore ↑", ha="right", va="bottom", fontsize=10, color=TEXT_GRAU)
    ax.text(-0.5, -0.6, "Gegentore ↓", ha="right", va="top", fontsize=10, color=TEXT_GRAU)
    ax.set_xlim(-1.4, len(phasen) - 0.5)
    ax.set_ylim(-10, 20.5)
    ax.axis("off")

    kasten = (f"Ab der {config.SCHLUSSPHASE_AB_MINUTE}. Minute: {schluss['spaete_tore']} Tore, "
              f"{schluss['spaete_gegentore']} Gegentore\n"
              f"Späte Tore brachten {schluss['punkte_durch_spaete_tore']:+d} Punkte "
              f"in {schluss['spiele_mit_punkten_durch_spaete_tore']} Spielen,\n"
              f"späte Gegentore kosteten {abs(schluss['punkte_durch_spaete_gegentore'])} Punkte")
    ax.text(2.0, 15.5, kasten, ha="center", va="center", fontsize=11, color=TEXT, linespacing=1.5,
            bbox={"boxstyle": "round,pad=0.7", "facecolor": "#f6f6f6", "edgecolor": LINIEN_FELD})

    fig.text(0.04, 0.93, f"Spät gefährlich: {phasen['tore'].iloc[-1]} Tore in der Nachspielzeit, "
                         f"{phasen['gegentore'].iloc[-1]} Gegentore",
             fontsize=17, color=TEXT, fontweight="bold", ha="left")
    fig.text(0.04, 0.875, "Tore und Gegentore von Leverkusen je Spielphase · „45.+“ und „90.+“ = "
                          "Nachspielzeit · Eigentore des Gegners zählen als Tor",
             fontsize=11, color=TEXT_GRAU, ha="left")
    _fusszeile(fig, "Punktwert = Punkte nach dem Tor − Punkte davor")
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
        ax.text(j + 0.5, -0.55, r.spielstand, ha="center", va="bottom", fontsize=12.5,
                color=TEXT, fontweight="bold")
        ax.text(j + 0.5, -0.12, f"{zahl_de(r.minuten)} Min. ({zahl_de(r.anteil_minuten * 100)} %)",
                ha="center", va="bottom", fontsize=9.5, color=TEXT_GRAU)
    for i, (spalte, titel, format_) in enumerate(SPIELSTAND_ZEILEN):
        rang = stand[spalte].rank(pct=True, ascending=spalte != "ppda")
        for j, (wert, rg) in enumerate(zip(stand[spalte], rang)):
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=farbskala(0.08 + 0.45 * rg),
                                       edgecolor="white", linewidth=2))
            text = f"{zahl_de(wert * 100)} %" if format_ == "prozent" else zahl_de(wert, format_)
            ax.text(j + 0.5, i + 0.5, text, ha="center", va="center", fontsize=11.5,
                    color=TEXT)
        ax.text(-0.08, i + 0.5, titel, ha="right", va="center", fontsize=11, color=TEXT)
    i = len(SPIELSTAND_ZEILEN)
    for j, r in enumerate(stand.itertuples()):
        ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor="#f6f6f6", edgecolor="white", linewidth=2))
        ax.text(j + 0.5, i + 0.5, f"{r.tore} : {r.gegentore}", ha="center", va="center",
                fontsize=11.5, color=TEXT, fontweight="bold")
    ax.text(-0.08, i + 0.5, "Tore : Gegentore", ha="right", va="center", fontsize=11, color=TEXT)

    ax.set_xlim(0, spalten)
    ax.set_ylim(zeilen, -0.6)
    ax.axis("off")
    fig.text(0.02, 1 - 0.4 / hoehe, "Wie spielt Leverkusen je nach Spielstand?",
             fontsize=17, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, 1 - 0.9 / hoehe,
             "Saisonwerte je Spielstand · pro 90 = bezogen auf die Minuten in diesem Spielstand · "
             "Farbe: dunkel = höchster Wert der Zeile (PPDA: niedrigster)",
             fontsize=10.5, color=TEXT_GRAU, ha="left", va="top")
    _fusszeile(fig, "Spielstand aus den Toren vor jeder Aktion")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


def _gegner_kurz(name: str) -> str:
    """Kürzere, deutsche Vereinsnamen für die Beschriftung."""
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
        ax.text(-0.02, i, f"{r.spieltag:>2}.  {_gegner_kurz(r.gegner)} ({ort})", ha="right",
                va="center", fontsize=10, color=TEXT, transform=ax.get_yaxis_transform())
        ax.text(1.03, i, f"{r.tore}:{r.gegentore}", ha="left", va="center", fontsize=10.5,
                color=TEXT, fontweight="bold", transform=ax.get_yaxis_transform())
        ax.text(1.12, i, zahl_de(r.xg_differenz, 2) if r.xg_differenz < 0 else "+" + zahl_de(r.xg_differenz, 2),
                ha="left", va="center", fontsize=9.5, color=TEXT_GRAU, transform=ax.get_yaxis_transform())
    ax.text(1.03, -1.1, "Tore", ha="left", va="bottom", fontsize=9.5, color=TEXT_GRAU,
            transform=ax.get_yaxis_transform())
    ax.text(1.12, -1.1, "xG-Diff.", ha="left", va="bottom", fontsize=9.5, color=TEXT_GRAU,
            transform=ax.get_yaxis_transform())

    ax.set_ylim(n - 0.5, -0.5)
    ax.set_xlim(0, x_max)
    ax.xaxis.set_major_formatter(lambda v, _: zahl_de(v, 1))
    ax.tick_params(axis="x", colors=TEXT_GRAU, labelsize=9, length=0)
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.grid(axis="x", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.spines["bottom"].set_color(LINIEN_FELD)
    ax.set_xlabel("xG im Spiel (inkl. Elfmeter)", color=TEXT_GRAU, fontsize=10)

    oben = 1 - 0.4 / hoehe
    weniger = int((uebersicht["xg_differenz"] < 0).sum())
    fig.text(0.02, oben, f"34 Spiele, 34-mal ungeschlagen – {weniger}-mal mit weniger xG als der Gegner",
             fontsize=16, color=TEXT, fontweight="bold", ha="left", va="top")
    fig.text(0.02, oben - 0.45 / hoehe,
             "Chancen (xG) beider Teams und Ergebnis je Spieltag · grau hinterlegt: Gegner mit mehr xG",
             fontsize=10.5, color=TEXT_GRAU, ha="left", va="top")
    y = oben - 0.85 / hoehe
    for x, farbe, name in ((0.02, FARBE_TEAM, "Leverkusen"), (0.14, FARBE_GEGNER, "Gegner")):
        fig.add_artist(matplotlib.lines.Line2D([x + 0.006], [y], marker="o", markersize=8,
                                               color=farbe, transform=fig.transFigure))
        fig.text(x + 0.018, y, name, fontsize=10, color=TEXT, ha="left", va="center")
    _fusszeile(fig, "xG-Modell: StatsBomb · H = Heimspiel, A = Auswärtsspiel")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=150, facecolor="white")
    return fig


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
    return f"{zahl_de(wert * 100)} %" if format_ == "prozent" else zahl_de(wert, format_)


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
    datum = pd.to_datetime(spiel["datum"]).strftime("%d.%m.%Y")
    fig.text(0.05, 0.905, f"Spielbericht · {spiel['spieltag']}. Spieltag · {datum} · "
                          f"xG Leverkusen {zahl_de(spiel['xg'], 2)} – {zahl_de(spiel['xg_gegner'], 2)} "
                          f"{gegner_name}", fontsize=12, color=TEXT_GRAU, ha="left", va="top")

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
                                        f"{zahl_de(xg_gesamt, 2)} xG", fontsize=10.5, color=TEXT,
                va="center", ha="left", transform=ax.transAxes)
        for t in teil[teil["tor"]].itertuples():
            ax.scatter([t.zeit_fortlaufend], [t.xg_kumuliert], s=70, color=farbe,
                       edgecolors="white", linewidths=1.5, zorder=3)
            schuetze = _nachname(namen.get(t.player_id, t.player) if pd.notna(t.player_id) else "Eigentor")
            minute = f"{int(t.zeit) + 1}." if t.zeit < (45 if t.period == 1 else 90) else \
                     f"{45 if t.period == 1 else 90}.+{int(t.zeit) + 1 - (45 if t.period == 1 else 90)}"
            ax.annotate(f"{schuetze} {minute}", (t.zeit_fortlaufend, t.xg_kumuliert),
                        xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9,
                        color=TEXT)
    ax.axvline(hz, color=LINIEN_FELD, lw=1, ls=(0, (3, 3)), zorder=1)
    verschiebung = max(hz - 45, 0)
    ticks = [0, 15, 30, 45 + verschiebung, 60 + verschiebung, 75 + verschiebung, 90 + verschiebung]
    ax.set_xticks(ticks, ["0", "15", "30", "45", "60", "75", "90"])
    ax.set_xlim(0, ende + 1.5)
    ax.set_ylim(0, max(verlauf["xg_kumuliert"].max() if len(verlauf) else 0.5, 0.5) * 1.35)
    ax.yaxis.set_major_formatter(lambda v, _: zahl_de(v, 1))
    ax.tick_params(colors=TEXT_GRAU, labelsize=9, length=0)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    for seite in ("top", "right"):
        ax.spines[seite].set_visible(False)
    for seite in ("left", "bottom"):
        ax.spines[seite].set_color(LINIEN_FELD)
    ax.set_title("xG-Verlauf (kumuliert, Punkte = Tore)", loc="left", fontsize=13, color=TEXT,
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
        ax.text(0.0, i, titel, ha="left", va="center", fontsize=10.5, color=TEXT)
        ax.text(0.62, i, _wert_text(team[spalte], format_), ha="center", va="center",
                fontsize=11, color=TEXT, fontweight="bold")
        ax.text(0.88, i, _wert_text(gegner[spalte], format_), ha="center", va="center",
                fontsize=11, color=TEXT_GRAU)
    ax.set_title("Kennzahlen im Vergleich", loc="left", fontsize=13, color=TEXT,
                 fontweight="bold", pad=10)

    # 3) Passnetzwerk der Startelf
    ax = fig.add_subplot(raster[1, 0])
    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1, pitch_color="white")
    pitch.draw(ax=ax)
    if len(knoten):
        _zeichne_passnetz(pitch, ax, knoten, kanten, namen, min_paesse, kreis=(120, 700), schrift=9.5,
                          kandidaten=[(0, 6), (0, -6), (10, 0), (-10, 0), (9, 6), (-9, 6),
                                      (9, -6), (-9, -6), (0, 9), (0, -9)])
    zeitraum = f"bis zum ersten Wechsel ({bis_minute}. Min.)" if bis_minute else "bis zum ersten Wechsel"
    ax.set_title(f"Passnetzwerk der Startelf {zeitraum} · Linien ab {min_paesse} Pässen · "
                 "Spielrichtung →", loc="left", fontsize=11.5, color=TEXT, pad=8)

    # 4) Wichtigste Spieler
    ax = fig.add_subplot(raster[1, 1])
    ax.axis("off")
    top = spieler.head(8)
    spalten = [("Min.", "minuten", 0), ("Schüsse", "schuesse", 0), ("Tore", "tore", 0),
               ("xG", "xg", 2), ("xA", "xa", 2), ("Progr.", "progressive_aktionen", 0),
               ("Press.", "pressures", 0)]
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
            ax.text(x, i, zahl_de(getattr(r, spalte), stellen), ha="center", va="center",
                    fontsize=10.5, color=TEXT)
    ax.set_title("Leverkusen-Spieler nach xG + xA", loc="left", fontsize=13, color=TEXT,
                 fontweight="bold", pad=10)
    ax.text(0.0, len(top) + 0.25, "Progr. = progressive Pässe + Ballführungen · Press. = Pressures",
            fontsize=9, color=TEXT_GRAU, va="top")

    _fusszeile(fig, "xG-Modell: StatsBomb · Definitionen siehe README")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=120, facecolor="white")
    return fig
