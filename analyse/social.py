"""Grafiken für Social Media (X-Thread, GitHub-Vorschaubild), alle auf Englisch.

Die Bilder landen in output/social/ und werden nicht versioniert. Alle Zahlen kommen aus
den Tabellen der Pipeline (output/*.csv bzw. kennzahlen.xg_verlauf), nichts ist fest
eingetragen.

Gestaltung für das Handy: 1600 × 900 px (16:9), große Schrift, je Bild EINE Kernaussage als
Überschrift. Wie bei allen Grafiken steht die Quelle („Data: StatsBomb Open Data“) unten.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from mplsoccer import Pitch

from analyse import config
from analyse.grafiken import (FARBE_GEGNER, FARBE_TEAM, LINIEN_FELD, TEXT, TEXT_GRAU, _gegner_kurz,
                              in_sprache, zahl)

SOCIAL_DIR = config.OUTPUT_DIR / "social"
HANDLE = "github.com/harunrasitasan"
FARBE_DUNKEL = "#3a3a3a"            # zweite Farbe für Leverkusen-Spieler (Ballführungen)

# Thread-Bilder: 16 × 9 Zoll bei 100 dpi = 1600 × 900 px
THREAD_GROESSE, THREAD_DPI = (16, 9), 100
# Social-Preview für GitHub: 1280 × 640 px, Inhalte mit mindestens 40 px Rand
PREVIEW_GROESSE, PREVIEW_DPI, PREVIEW_RAND_PX = (12.8, 6.4), 100, 40


def _figur(titel: str, untertitel: str, zusatz: str = "") -> plt.Figure:
    """Leere Thread-Grafik mit Überschrift (Kernaussage), Unterzeile und Fußzeile."""
    fig = plt.figure(figsize=THREAD_GROESSE)
    _passend(fig, fig.text(0.04, 0.94, titel, fontsize=36, color=TEXT, fontweight="bold",
                           ha="left", va="top"))
    _passend(fig, fig.text(0.04, 0.855, untertitel, fontsize=19, color=TEXT_GRAU, ha="left", va="top"))
    text = f"{config.QUELLEN['en']} · Bundesliga 2023/24" + (f" · {zusatz}" if zusatz else "")
    fig.text(0.04, 0.03, text, fontsize=15, color=TEXT_GRAU, ha="left", va="bottom")
    fig.text(0.96, 0.03, HANDLE, fontsize=15, color=TEXT_GRAU, ha="right", va="bottom")
    return fig


def _passend(fig: plt.Figure, text, rechts: float = 0.96) -> None:
    """Schrift verkleinern, bis der Text vor ``rechts`` (Anteil der Bildbreite) endet."""
    renderer = fig.canvas.get_renderer()
    while text.get_window_extent(renderer).x1 > rechts * fig.bbox.width and text.get_fontsize() > 10:
        text.set_fontsize(text.get_fontsize() - 1)


def _minute(zeit: float) -> str:
    """Spieluhr → Spielminute in üblicher Schreibweise: 17:30 → 18', 94:10 → 90+5'."""
    m = int(zeit) + 1
    return f"90+{m - 90}'" if m > 90 else f"{m}'"


def _speichern(fig: plt.Figure, pfad: Path, dpi: int = THREAD_DPI) -> plt.Figure:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pfad, dpi=dpi, facecolor="white")      # ohne bbox_inches: feste Pixelgröße
    return fig


def _plus(wert: float, stellen: int) -> str:
    return ("+" if wert > 0 else "") + zahl(wert, stellen)


def _bilanz(uebersicht: pd.DataFrame) -> dict:
    """Saisonbilanz aus den Spielen gezählt (Siege, Remis, Niederlagen, Tore, xG)."""
    tore, gegen = uebersicht["tore"], uebersicht["gegentore"]
    return {"siege": int((tore > gegen).sum()), "remis": int((tore == gegen).sum()),
            "niederlagen": int((tore < gegen).sum()), "tore": int(tore.sum()),
            "gegentore": int(gegen.sum()), "spiele": len(uebersicht),
            "mehr_xg": int((uebersicht["xg_differenz"] > 0).sum()),
            "xg_diff_je_spiel": (uebersicht["xg"].sum() - uebersicht["xg_gegner"].sum()) / len(uebersicht)}


def _xg_balken(ax, uebersicht: pd.DataFrame, schrift: float = 15) -> None:
    """xG-Differenz je Spieltag als Balken (rot Sieg, grau Remis), Werte nahe 0 mit Marker."""
    farben = [FARBE_TEAM if t > g else FARBE_GEGNER
              for t, g in zip(uebersicht["tore"], uebersicht["gegentore"])]
    ax.bar(uebersicht["spieltag"], uebersicht["xg_differenz"], width=0.72, color=farben,
           edgecolor="white", linewidth=1)
    ax.axhline(0, color=TEXT_GRAU, lw=1)
    for spieltag, diff, farbe in zip(uebersicht["spieltag"], uebersicht["xg_differenz"], farben):
        if abs(diff) < 0.1:
            ax.scatter([spieltag], [0], s=70, color=farbe, edgecolors="white", linewidths=1.5, zorder=3)
    ax.set_xlim(0.3, len(uebersicht) + 0.7)
    ax.tick_params(axis="both", colors=TEXT_GRAU, labelsize=schrift, length=0)
    ax.yaxis.set_major_formatter(lambda v, _: _plus(v, 0) if v else "0")
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    for seite in ax.spines.values():
        seite.set_visible(False)


# --- 1. Saisonüberblick ----------------------------------------------------------------

def thread_saison(uebersicht: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Bild 1: Bilanz und xG-Differenz je Spieltag (Grundlage: Titelbild)."""
    with in_sprache("en"):
        b = _bilanz(uebersicht)
        fig = _figur(f"Unbeaten in {b['spiele']} matches – more xG in {b['mehr_xg']} of them",
                     "Bayer Leverkusen, Bundesliga 2023/24 · xG difference per match (Leverkusen − opponent)",
                     "xG incl. penalties")
        kacheln = [(f"{b['siege']}-{b['remis']}-{b['niederlagen']}", "wins-draws-defeats"),
                   (f"{b['tore']}:{b['gegentore']}", "goals"),
                   (_plus(b["xg_diff_je_spiel"], 2), "xG difference per match")]
        for i, (wert, text) in enumerate(kacheln):
            x = 0.04 + 0.92 * (i + 0.5) / len(kacheln)
            fig.text(x, 0.76, wert, fontsize=44, color=FARBE_TEAM if i == 0 else TEXT,
                     fontweight="bold", ha="center", va="top")
            fig.text(x, 0.655, text, fontsize=18, color=TEXT_GRAU, ha="center", va="top")
        ax = fig.add_axes([0.07, 0.15, 0.89, 0.39])
        _xg_balken(ax, uebersicht)
        ax.set_xticks([1, 10, 20, 30, 34])
        ax.set_xlabel("Matchday", color=TEXT_GRAU, fontsize=16)
        for x, farbe, name in ((0.07, FARBE_TEAM, "win"), (0.15, FARBE_GEGNER, "draw")):
            fig.patches.append(plt.Rectangle((x, 0.567), 0.012, 0.022, color=farbe,
                                             transform=fig.transFigure, figure=fig))
            fig.text(x + 0.018, 0.578, name, fontsize=17, color=TEXT, va="center")
        return _speichern(fig, pfad)


# --- 2. Späte Tore ---------------------------------------------------------------------

def thread_spaete_tore(tore: pd.DataFrame, spiele: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Bild 2: Alle Spiele mit späten Toren (ab config.SCHLUSSPHASE_AB_MINUTE), je Tor ein Punkt
    auf der Minutenachse; rot = Tor hat Punkte gebracht. Rechts die Punkte je Spiel."""
    with in_sprache("en"):
        spaet = tore[tore["spaet"] & (tore["richtung"] == 1)].merge(
            spiele[["match_id", "spieltag", "gegner", "heim", "tore", "gegentore"]], on="match_id")
        punkte = int(spaet["punktwert"].sum())
        spiele_mit_punkten = spaet.loc[spaet["punktwert"] > 0, "match_id"].nunique()
        nachspielzeit = int((spaet["minute"] >= 90).sum())
        gegen_nachspielzeit = int(((tore["richtung"] == -1) & (tore["period"] == 2)
                                   & (tore["minute"] >= 90)).sum())
        gegen_text = "none" if gegen_nachspielzeit == 0 else str(gegen_nachspielzeit)
        fig = _figur(f"{len(spaet)} goals from the {config.SCHLUSSPHASE_AB_MINUTE}th minute on – "
                     f"worth {punkte} points",
                     f"{nachspielzeit} of them in stoppage time, {gegen_text} conceded there · "
                     f"late goals won points in {spiele_mit_punkten} matches")
        reihen = (spaet.groupby("match_id")
                  .agg(spieltag=("spieltag", "first"), gegner=("gegner", "first"), heim=("heim", "first"),
                       tore=("tore", "first"), gegentore=("gegentore", "first"), punkte=("punktwert", "sum"))
                  .sort_values("spieltag"))
        ax = fig.add_axes([0.30, 0.13, 0.56, 0.62])
        for i, (mid, r) in enumerate(reihen.iterrows()):
            ax.axhline(i, color="#eeeeee", lw=1, zorder=0)
            for t in spaet[spaet["match_id"] == mid].itertuples():
                wichtig = t.punktwert > 0
                ax.scatter([t.minute + 0.5], [i], s=260 if wichtig else 150, zorder=3,
                           color=FARBE_TEAM if wichtig else FARBE_GEGNER, edgecolors="white", linewidths=1.5)
            ort = "H" if r.heim else "A"
            ax.text(-0.02, i, f"MD {r.spieltag}  {_gegner_kurz(r.gegner)} ({ort})  {r.tore}:{r.gegentore}",
                    transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=16, color=TEXT)
            if r.punkte:
                ax.text(1.02, i, f"+{r.punkte} pt{'s' if r.punkte > 1 else ''}", transform=ax.get_yaxis_transform(), ha="left",
                        va="center", fontsize=16, color=FARBE_TEAM, fontweight="bold")
        ax.axvline(90, color=TEXT_GRAU, lw=1, ls=(0, (4, 3)))
        ax.text(90.3, -0.9, "stoppage time →", fontsize=14, color=TEXT_GRAU, va="center")
        ax.set_ylim(len(reihen) - 0.5, -1.3)
        ax.set_xlim(config.SCHLUSSPHASE_AB_MINUTE - 0.5, spaet["minute"].max() + 2)
        ax.set_xticks([80, 85, 90, 95, 100])
        ax.set_xticklabels(["80'", "85'", "90'", "90+5'", "90+10'"])
        ax.tick_params(axis="x", colors=TEXT_GRAU, labelsize=15, length=0)
        ax.tick_params(axis="y", left=False, labelleft=False)
        for seite in ax.spines.values():
            seite.set_visible(False)
        for x, farbe, name in ((0.04, FARBE_TEAM, "goal that won points"),
                               (0.25, FARBE_GEGNER, "other late goal")):
            fig.add_artist(plt.Line2D([x + 0.007], [0.79], marker="o", markersize=13, color=farbe,
                                      transform=fig.transFigure))
            fig.text(x + 0.02, 0.79, name, fontsize=16, color=TEXT, va="center")
        return _speichern(fig, pfad)


# --- 3. Aufbau -------------------------------------------------------------------------

def thread_aufbau(aktionen: pd.DataFrame, links: str, rechts: str, pfad: Path) -> plt.Figure:
    """Bild 3: Progressive Pässe von ``links`` und progressive Ballführungen von ``rechts``
    (Spielername enthält den Text) auf einem Spielfeld, Spielrichtung nach rechts."""
    with in_sprache("en"):
        prog = aktionen[aktionen["progressiv"].astype(bool)]

        def zaehle(name):
            s = prog[prog["spieler"].str.contains(name, na=False)]
            return s, int((s["typ"] == "Pass").sum()), int((s["typ"] == "Carry").sum())

        l, l_paesse, l_fuehr = zaehle(links)
        r, r_paesse, r_fuehr = zaehle(rechts)
        fig = _figur(f"Left: {links} passes it. Right: {rechts} carries it.",
                     "How Leverkusen moved the ball forward on the flanks · progressive passes and carries, "
                     "whole season", "progressive: Wyscout definition")
        ax = fig.add_axes([0.03, 0.15, 0.62, 0.62])
        pitch = Pitch(pitch_type="statsbomb", line_color=LINIEN_FELD, linewidth=1.2)
        pitch.draw(ax=ax)
        p = l[l["typ"] == "Pass"]
        pitch.lines(p["x"], p["y"], p["end_x"], p["end_y"], ax=ax, color=FARBE_TEAM, lw=1.6,
                    alpha=0.45, comet=True, zorder=2)
        c = r[r["typ"] == "Carry"]
        pitch.lines(c["x"], c["y"], c["end_x"], c["end_y"], ax=ax, color=FARBE_DUNKEL, lw=1.6,
                    alpha=0.45, comet=True, zorder=2)
        ax.annotate("", xy=(0.66, -0.04), xytext=(0.52, -0.04), xycoords="axes fraction",
                    arrowprops={"arrowstyle": "->", "color": TEXT_GRAU, "lw": 1.5})
        ax.text(0.50, -0.04, "direction of play", transform=ax.transAxes, ha="right", va="center",
                fontsize=14, color=TEXT_GRAU)

        for y, farbe, name, haupt, haupt_text, neben, neben_text in (
                (0.70, FARBE_TEAM, links, l_paesse, "progressive passes", l_fuehr, "progressive carries"),
                (0.40, FARBE_DUNKEL, rechts, r_fuehr, "progressive carries", r_paesse, "progressive passes")):
            fig.text(0.69, y, name, fontsize=24, color=farbe, fontweight="bold", va="top")
            fig.text(0.69, y - 0.06, zahl(haupt), fontsize=46, color=TEXT, fontweight="bold", va="top")
            fig.text(0.80, y - 0.085, haupt_text, fontsize=18, color=TEXT, va="center")
            fig.text(0.69, y - 0.17, f"but only {zahl(neben)} {neben_text}", fontsize=16,
                     color=TEXT_GRAU, va="top")
        return _speichern(fig, pfad)


# --- 4. Pressing -----------------------------------------------------------------------

def thread_pressing(vergleich: pd.DataFrame, vergleich_spiele: pd.DataFrame, pfad: Path) -> plt.Figure:
    """Bild 4: Pressing ballbesitzbereinigt (je 100 Gegnerpässe, PPDA) gegen die Gegner,
    dazu die absoluten Pressures als Einordnung."""
    with in_sprache("en"):
        v = vergleich.set_index("kennzahl")
        absolut = vergleich_spiele.groupby("seite")["pressures"].sum()
        fig = _figur("Per opponent pass, Leverkusen pressed more",
                     f"In total the opponents pressed more ({zahl(absolut['gegner'])} vs "
                     f"{zahl(absolut['team'])} pressures) – they were without the ball far more often.")
        panels = [("pressures_je_100", "Pressures\nper 100 opponent passes", 1, "higher = more pressing"),
                  ("ballgewinne_je_100", "Ball recoveries\nper 100 opponent passes", 1, "higher = more won back"),
                  ("ppda", "PPDA: opponent passes\nper defensive action", 1, "lower = more pressing")]
        for i, (kennzahl, titel, stellen, hinweis) in enumerate(panels):
            ax = fig.add_axes([0.05 + i * 0.32, 0.14, 0.26, 0.48])
            werte = [v.loc[kennzahl, "team"], v.loc[kennzahl, "gegner"]]
            ax.bar([0, 1], werte, width=0.62, color=[FARBE_TEAM, FARBE_GEGNER])
            for x, w in enumerate(werte):
                ax.text(x, w, zahl(w, stellen), ha="center", va="bottom", fontsize=30,
                        fontweight="bold", color=TEXT)
            ax.set_ylim(0, max(werte) * 1.3)
            ax.set_xticks([0, 1], ["Leverkusen", "Opponents"])
            ax.tick_params(axis="x", labelsize=17, colors=TEXT, length=0)
            ax.tick_params(axis="y", left=False, labelleft=False)
            for seite in ("top", "right", "left"):
                ax.spines[seite].set_visible(False)
            ax.spines["bottom"].set_color(LINIEN_FELD)
            ax.text(0.5, 1.30, titel, transform=ax.transAxes, ha="center", va="top", fontsize=19,
                    color=TEXT, fontweight="bold")
            ax.text(0.5, 1.06, hinweis, transform=ax.transAxes, ha="center", va="top", fontsize=15,
                    color=TEXT_GRAU)
        return _speichern(fig, pfad, THREAD_DPI)


# --- 5. Einzelspiel --------------------------------------------------------------------

def thread_spiel(spiel: pd.Series, verlauf: pd.DataFrame, werte: pd.DataFrame, namen: dict,
                 pfad: Path) -> plt.Figure:
    """Bild 5: xG-Verlauf eines Spiels mit Toren, daneben Passanteil, Schüsse und xG beider Teams.

    ``spiel``: Zeile aus spieluebersicht; ``verlauf``: kennzahlen.xg_verlauf;
    ``werte``: die zwei Zeilen dieses Spiels aus vergleich_spiele (seite team/gegner);
    ``namen``: Anzeigename je player_id (Torschützen werden mit Nachnamen beschriftet).
    """
    with in_sprache("en"):
        team = werte.set_index("seite").loc["team"]
        gegner = werte.set_index("seite").loc["gegner"]
        name = _gegner_kurz(spiel["gegner"])
        fig = _figur(f"{spiel['tore']}:{spiel['gegentore']} against {name} with only "
                     f"{zahl(team['passanteil'] * 100)}% of the passes",
                     f"Matchday {spiel['spieltag']}, {'home' if spiel['heim'] else 'away'} · "
                     f"cumulative xG over the match, goals marked")
        ax = fig.add_axes([0.07, 0.13, 0.52, 0.62])
        ende = verlauf.attrs.get("spielende", 95.0)
        for team_name, farbe in ((gegner["team_name"], FARBE_GEGNER), (config.TEAM, FARBE_TEAM)):
            s = verlauf[verlauf["team"] == team_name]
            x = [0, *s["zeit_fortlaufend"], ende]
            y = [0, *s["xg_kumuliert"], s["xg_kumuliert"].iloc[-1] if len(s) else 0]
            ax.step(x, y, where="post", color=farbe, lw=3.5)
            for t in s[s["tor"]].itertuples():
                ax.scatter([t.zeit_fortlaufend], [t.xg_kumuliert], s=220, color=farbe,
                           edgecolors="white", linewidths=2, zorder=3)
                name_tor = namen.get(t.player_id, str(t.player)).split()[-1]
                ax.text(t.zeit_fortlaufend, t.xg_kumuliert + 0.05, f"{name_tor} {_minute(t.zeit)}",
                        fontsize=15, color=TEXT, ha="center", va="bottom")
            ax.text(ende + 1, y[-1], "Leverkusen" if team_name == config.TEAM else name,
                    fontsize=16, color=farbe, fontweight="bold", va="center")
        ax.set_xlim(0, ende)
        ax.set_ylim(0, max(verlauf["xg_kumuliert"].max() * 1.3, 0.5))
        ax.set_xticks([0, 15, 30, 45, 60, 75, 90])
        ax.xaxis.set_major_formatter(lambda v, _: f"{int(v)}'")
        ax.yaxis.set_major_formatter(lambda v, _: zahl(v, 1))
        ax.tick_params(axis="both", colors=TEXT_GRAU, labelsize=15, length=0)
        ax.set_ylabel("cumulative xG", color=TEXT_GRAU, fontsize=16)
        ax.grid(axis="y", color="#e6e6e6", lw=0.8)
        for seite in ("top", "right"):
            ax.spines[seite].set_visible(False)
        for seite in ("left", "bottom"):
            ax.spines[seite].set_color(LINIEN_FELD)

        # Kennzahlen rechts
        fig.text(0.78, 0.74, "Leverkusen", fontsize=16, color=FARBE_TEAM, fontweight="bold", ha="center")
        fig.text(0.91, 0.74, name, fontsize=16, color=TEXT_GRAU, fontweight="bold", ha="center")
        zeilen = [("Share of passes", f"{zahl(team['passanteil'] * 100)}%", f"{zahl(gegner['passanteil'] * 100)}%"),
                  ("Shots", zahl(team["schuesse"]), zahl(gegner["schuesse"])),
                  ("xG", zahl(team["xg"], 2), zahl(gegner["xg"], 2)),
                  ("Goals", str(spiel["tore"]), str(spiel["gegentore"]))]
        for i, (bez, w_team, w_gegner) in enumerate(zeilen):
            y = 0.63 - i * 0.13
            fig.text(0.845, y + 0.045, bez, fontsize=15, color=TEXT_GRAU, ha="center")
            fig.text(0.78, y, w_team, fontsize=30, color=TEXT, fontweight="bold", ha="center")
            fig.text(0.91, y, w_gegner, fontsize=30, color=TEXT, ha="center")
        return _speichern(fig, pfad)


# --- GitHub-Vorschaubild ---------------------------------------------------------------

def social_preview(uebersicht: pd.DataFrame, pfad: Path) -> plt.Figure:
    """1280 × 640 px für die GitHub-Einstellung „Social preview“: Titel, Bilanz, eine Kernzahl,
    Quelle. Alle Inhalte halten PREVIEW_RAND_PX Abstand zum Rand."""
    with in_sprache("en"):
        b = _bilanz(uebersicht)
        fig = plt.figure(figsize=PREVIEW_GROESSE)
        breite, hoehe = (g * PREVIEW_DPI for g in PREVIEW_GROESSE)
        rx, ry = PREVIEW_RAND_PX / breite, PREVIEW_RAND_PX / hoehe
        fig.text(rx, 1 - ry, "Bayer Leverkusen 2023/24", fontsize=34, color=TEXT,
                 fontweight="bold", ha="left", va="top")
        fig.text(rx, 1 - ry - 0.11, "Data analysis of an unbeaten Bundesliga season",
                 fontsize=19, color=TEXT_GRAU, ha="left", va="top")
        fig.text(rx, 0.64, f"{b['siege']}-{b['remis']}-{b['niederlagen']}", fontsize=64,
                 color=FARBE_TEAM, fontweight="bold", ha="left", va="top")
        fig.text(rx, 0.43, "wins-draws-defeats", fontsize=17, color=TEXT_GRAU, ha="left", va="top")
        fig.text(0.38, 0.64, _plus(b["xg_diff_je_spiel"], 2), fontsize=64, color=TEXT,
                 fontweight="bold", ha="left", va="top")
        fig.text(0.38, 0.43, "xG difference per match", fontsize=17, color=TEXT_GRAU, ha="left", va="top")
        ax = fig.add_axes([0.70, 0.30, 1 - rx - 0.70, 0.36])
        _xg_balken(ax, uebersicht, schrift=11)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0, -0.08, "xG difference, matchday 1–34", transform=ax.transAxes, fontsize=12,
                color=TEXT_GRAU, va="top")
        fig.text(rx, ry, f"{config.QUELLEN['en']} · Python · {HANDLE}", fontsize=15, color=TEXT_GRAU,
                 ha="left", va="bottom")
        return _speichern(fig, pfad, PREVIEW_DPI)
