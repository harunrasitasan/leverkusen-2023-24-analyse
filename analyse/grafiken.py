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
