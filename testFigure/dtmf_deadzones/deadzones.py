from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

FS = 8000
STARTAFSTAND = 1.0
HASTIGHED = 0.1
FREKVENSER = [697, 770, 852, 941, 1209, 1336, 1477, 1633]
VINDUE = 800
HOP = 160

# --------------------------------------------------
# Konfiguration af røde pile
# --------------------------------------------------

    
PILE = {
    852: {
        "start": (7.94, 1),
        "end": (7.94, 0.12),
        "text": "Deadspot\nAmplitude close to zero",
        "text_pos": (7.85, 1.025),
        "fontsize": 18,
    }

    # Tilføj eventuelt pile til andre frekvenser:
    # 697: {
    #     "start": (4.0, 0.10),
    #     "end": (4.5, 0.005),
    # },
}

PIL_FARVE = "red"
PIL_TYKKELSE = 1.8
PIL_HOVEDSTOERRELSE = 10

# --------------------------------------------------

mappe = Path(__file__).resolve().parent
figurer = mappe / "figures"
figurer.mkdir(exist_ok=True)

n = np.arange(VINDUE)
hann = np.hanning(VINDUE)

for nummer, frekvens in enumerate(FREKVENSER, start=1):
    data = np.loadtxt(mappe / "maalinger" / f"data{nummer}.txt")
    rammer = np.lib.stride_tricks.sliding_window_view(
        data, VINDUE
    )[::HOP]

    # Mål amplituden ved den afspillede frekvens i hvert vindue.
    basis = hann * np.exp(-2j * np.pi * frekvens * n / FS)
    amplitude = 2 * np.abs(rammer @ basis) / hann.sum()

    tid = (
        np.arange(len(rammer)) * HOP + (VINDUE - 1) / 2
    ) / FS

    afstand = STARTAFSTAND + HASTIGHED * tid

    fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)

    ax.plot(afstand, amplitude, linewidth=1.2)
    ax.set_title(f"{frekvens} Hz", fontsize=20)
    ax.set_xlabel("Distance from speakers [m]", fontsize=18)
    ax.set_ylabel("Amplitude", fontsize=18)
    ax.tick_params(axis="both", labelsize=18)
    ax.set_xlim(STARTAFSTAND, 9)
    ax.set_ylim(bottom=0)

    # Tilføj rød pil, hvis frekvensen er angivet i PILE.
    if frekvens in PILE:
        pil = PILE[frekvens]

                # Pil
        ax.annotate(
            "",
            xy=pil["end"],
            xytext=pil["start"],
            arrowprops=dict(arrowstyle="->", color="red", lw=2),
        )

        # Tekst
        ax.text(
            *pil["text_pos"],
            pil["text"],
            fontsize=pil["fontsize"],
            color="red",
            ha="right",
            va="center",
            multialignment="center",
        )

    fig.savefig(figurer / f"{frekvens}_Hz.svg", dpi=300)
    plt.close(fig)