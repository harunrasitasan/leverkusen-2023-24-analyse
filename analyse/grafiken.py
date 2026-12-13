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


def karte_passnetzwerk(knoten: pd.DataFrame, kanten: pd.DataFrame, namen: pd.Series,
                       pfad: Path, min_paesse: int = config.PASSNETZ_MIN_PAESSE) -> plt.Figure:
    """Passnetzwerk: Durchschnittspositionen der Stammspieler und ihre häufigsten Passverbindungen.

    ``knoten``/``kanten``: Ergebnis von kennzahlen.passnetzwerk.
    ``namen``: Anzeigename je player_id.
    Linienstärke ∝ Pässe zwischen zwei Spielern; Kreisgröße ∝ gespielte Pässe.
    """
    pos = knoten.set_index("player_id")
    gezeigt = kanten[kanten["paesse"] >= min_paesse]

    pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1, pitch_color="white")
    fig, axs = pitch.grid(figheight=9, title_height=0.10, title_space=0.02, endnote_height=0.03,
                          endnote_space=0.01, grid_height=0.80, axis=False)
    ax = axs["pitch"]

    max_paesse = kanten["paesse"].max()
    for k in gezeigt.itertuples():
        a, b = pos.loc[k.spieler_a], pos.loc[k.spieler_b]
        pitch.lines(a.x, a.y, b.x, b.y, ax=ax, lw=1 + 9 * k.paesse / max_paesse,
                    color=FARBE_TEAM, alpha=0.25 + 0.45 * k.paesse / max_paesse, zorder=1)

    groesse = 250 + 1250 * pos["paesse"] / pos["paesse"].max()
    pitch.scatter(pos["x"], pos["y"], s=groesse, ax=ax, color=FARBE_TEAM, edgecolors="white",
                  linewidth=2, zorder=3)

    # Beschriftung: Für jeden Spieler wird aus vier Kandidaten (unten, oben, rechts, links)
    # die Stelle gewählt, die am weitesten von anderen Kreisen und bereits gesetzten Namen
    # entfernt ist. Die Kreise selbst bleiben exakt an der berechneten Position.
    from matplotlib import patheffects
    kandidaten = [(0, 6.5), (0, -6.5), (9, 0), (-9, 0)]          # StatsBomb: y wächst nach unten
    hindernisse = list(zip(pos["x"], pos["y"]))
    for pid, k in pos.sort_values("paesse", ascending=False).iterrows():
        def abstand(dx, dy):
            lx, ly = k.x + dx, k.y + dy
            return min(((lx - hx) ** 2 + ((ly - hy) * 2) ** 2) ** 0.5     # Höhe enger gewichtet
                       for hx, hy in hindernisse if (hx, hy) != (k.x, k.y))
        dx, dy = max(kandidaten, key=lambda d: abstand(*d))
        pitch.annotate(_nachname(namen.get(pid, str(pid))), (k.x + dx, k.y + dy), ax=ax,
                       ha="center", va="center", fontsize=11, color=TEXT, fontweight="bold",
                       zorder=4, path_effects=[patheffects.withStroke(linewidth=3, foreground="white")])
        hindernisse.append((k.x + dx, k.y + dy))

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
