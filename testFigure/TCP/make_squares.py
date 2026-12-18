#!/usr/bin/env python3
"""Plot målepositioner med og uden ACK. Kør: python make_squares.py [udmappe]."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.offsetbox import AnnotationBbox, DrawingArea
from matplotlib.patches import Patch, Rectangle
from matplotlib.text import Text


# Rækkerne følger kildens billede fra top (5 m) til bund (0 m).
# 1 = Success (grøn), 0 = Error (rød).
WITH_ACK = np.array([
    [0, 1, 1, 1, 0, 0],
    [0, 1, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 0],
    [0, 1, 1, 1, 1, 0],
    [1, 1, 1, 1, 1, 1],
    [1, 1, 1, 1, 1, 1],
])
WITHOUT_ACK = np.array([
    [0, 0, 1, 1, 0, 0],
    [0, 0, 0, 0, 0, 0],
    [0, 0, 1, 1, 0, 0],
    [0, 0, 1, 1, 0, 0],
    [0, 0, 1, 1, 0, 0],
    [0, 0, 1, 1, 0, 0],
])

GREEN, RED = "#006837", "#A50026"
TICK_SIZE = 15
DPI = 300


def draw_speakers(ax, rows):
    """Placér højttalerne én gitterafstand under midten af nederste kant."""
    front = -1 / rows
    width, height = 63, 25  # punkter
    box = DrawingArea(width, height)
    box.add_artist(Rectangle((0, 0), width, height,
                             facecolor="#D9D9D9", edgecolor="#555555"))
    box.add_artist(Text(width / 2, height / 2, "Speakers", fontsize=11,
                        fontweight="bold", ha="center", va="center"))
    ax.add_artist(AnnotationBbox(box, (0.5, front), xycoords="axes fraction",
                                 box_alignment=(0.5, 1), frameon=False, pad=0,
                                 annotation_clip=False))
    ax.annotate("", xy=(0.5, 0), xytext=(0.5, front), xycoords="axes fraction",
                annotation_clip=False,
                arrowprops=dict(arrowstyle="<|-|>,head_length=0.55,head_width=0.25",
                                mutation_scale=15, lw=2, color="black", shrinkA=0, shrinkB=0))
    ax.annotate("1 m", xy=(0.5, front / 2), xycoords="axes fraction",
                xytext=(-8, 0), textcoords="offset points", ha="right", va="center",
                annotation_clip=False, fontsize=11)


def draw_grid(ax, data, title):
    rows, cols = data.shape
    ax.imshow(data, cmap=ListedColormap([RED, GREEN]), vmin=0, vmax=1,
              interpolation="nearest", origin="upper", aspect="equal")
    ax.set_xticks(range(cols), labels=[f"{col} m" for col in range(cols)])
    ax.set_yticks(range(rows), labels=[f"{rows - 1 - row} m" for row in range(rows)])
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.set_xlabel("Column", fontsize=16)
    ax.set_ylabel("Row", fontsize=16)
    ax.tick_params(which="major", labelsize=TICK_SIZE)
    ax.set_xticks(np.arange(cols - 1) + 0.5, minor=True)
    ax.set_yticks(np.arange(rows - 1) + 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)

    successes = int(data.sum())
    ax.set_title(f"{title}\nTotal: {successes}/{data.size} "
                 f"({100 * successes / data.size:.1f} %)",
                 fontsize=16, fontweight="bold", pad=12)
    ax.legend(handles=[Patch(facecolor=GREEN, label="Success"),
                       Patch(facecolor=RED, label="Error")],
              loc="center left", bbox_to_anchor=(1.025, 0.5),
              frameon=False, borderaxespad=0, handlelength=1, fontsize=11)
    draw_speakers(ax, rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", nargs="?", type=Path, default=Path("."))
    outdir = parser.parse_args().outdir
    outdir.mkdir(parents=True, exist_ok=True)
    plt.style.use("default")
    plt.rcParams["font.family"] = "DejaVu Sans"
    tests = [(WITH_ACK, "With ACK", "with_ack.png"),
             (WITHOUT_ACK, "Without ACK", "without_ack.png")]
    for data, title, filename in tests:
        fig, ax = plt.subplots(figsize=(7.2, 7.2), layout="compressed")
        fig.get_layout_engine().set(h_pad=0.15)
        draw_grid(ax, data, title)
        fig.savefig(outdir / filename, dpi=DPI, bbox_inches="tight", pad_inches=0.12)
        plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(14.4, 7.2), layout="compressed")
    fig.get_layout_engine().set(h_pad=0.15, w_pad=0.12)
    for ax, (data, title, _) in zip(axes, tests):
        draw_grid(ax, data, title)
    fig.savefig(outdir / "ack_comparison.png", dpi=DPI, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


if __name__ == "__main__":
    main()
