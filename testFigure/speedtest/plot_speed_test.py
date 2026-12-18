"""Plot resultaterne fra DTMF-hastighedstesten uden motorstøj."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


OUTPUT = Path(__file__).with_name("speed_test_no_motor_noise.svg")
FONT_SIZE = 16
FIGSIZE = (12, 5.8)
DPI = 300
CELL_GAP_PT = 5  # Bredden af det hvide mellemrum mellem felterne i punkter

ATTEMPTS = 14  # Antal sendte pakker pr. celle
DISTANCES_M = np.arange(1, 11)
TONE_GAP_MS = [(40, 30), (30, 20), (20, 10), (10, 5)]

# Hver række følger TONE_GAP_MS. Kolonnerne går fra 1 til 10 m.
RECEIVED = np.array([
    [14, 14, 14, 14, 14, 14, 14, 14, 14, 14],
    [13, 13, 14, 14, 14, 14, 14, 14, 10, 13],
    [14, 14, 14, 14, 13, 13, 14, 12, 14, 11],
    [ 3,  0,  1,  5,  1,  0,  7,  4,  0,  2],
])


def main():
    plt.style.use("default")
    plt.rcParams.update({"font.size": FONT_SIZE})
    fig, ax = plt.subplots(figsize=FIGSIZE, constrained_layout=True)

    success_pct = 100 * RECEIVED / ATTEMPTS
    rows, cols = RECEIVED.shape
    heatmap = ax.pcolormesh(np.arange(cols + 1) - 0.5, np.arange(rows + 1) - 0.5,
                            success_pct, cmap="RdYlGn", vmin=0, vmax=100,
                            edgecolors="white", linewidth=CELL_GAP_PT)
    ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)

    ax.set_xticks(np.arange(len(DISTANCES_M)), labels=DISTANCES_M)
    ax.set_yticks(np.arange(len(TONE_GAP_MS)),
                  labels=[f"{tone} / {gap}" for tone, gap in TONE_GAP_MS])
    ax.set_xlabel("Distance from speakers [m]", fontsize=FONT_SIZE+2)
    ax.set_ylabel("Tone / gap [ms]", fontsize=FONT_SIZE+2, labelpad=12)

    for (row, col), count in np.ndenumerate(RECEIVED):
        pct = success_pct[row, col]
        text_color = "white" if pct < 15 or pct > 85 else "black"
        ax.text(col, row, f"{count}/{ATTEMPTS}", color=text_color,
                ha="center", va="center", fontsize=FONT_SIZE)

    received = RECEIVED.sum()
    sent = ATTEMPTS * RECEIVED.size
    ax.set_title(f"Speed test without motor noise\n"
                 f"Total: {received}/{sent} ({100 * received / sent:.1f}%)",
                 fontsize=FONT_SIZE + 3, fontweight="bold", pad=12)

    colorbar = fig.colorbar(
        heatmap, ax=ax, shrink=0.65, pad=0.025,
        ticks=np.arange(0, 101, 20)
    )
    colorbar.set_label("Packet success rate [%]")
    fig.savefig(OUTPUT, dpi=DPI, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
