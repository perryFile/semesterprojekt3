"""Plot den optagede DTMF-tone i tidsdomænet, én figur for hvert rum."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


MAPPE = Path(__file__).resolve().parent
DATA_MAPPE = MAPPE  # Skift til MAPPE / "data", hvis filerne ligger i data/
FS = 8000
TONEVARIGHED_S = 1.0
STARTAMPLITUDE = 0.4

# Udsnit i sekunder fra tonestart. Prøv (0.500, 0.520) for at se svingningerne.
UDSNIT_S = (-0.10, 1.75)
OPTAGELSER = [
    ("dataUdenEkko.txt", "Room A", "tab:blue", "tone_uden_ekko.svg"),
    ("dataMedEkko.txt", "Room B", "tab:orange", "tone_med_ekko.svg"),
]


def main():
    plt.style.use("default")
    for filnavn, rum, farve, billednavn in OPTAGELSER:
        signal = np.loadtxt(DATA_MAPPE / filnavn)
        if signal.ndim != 1 or not np.isfinite(signal).all():
            raise ValueError(f"{filnavn} skal indeholde én kanal med gyldige samples.")

        # Samme tonestart som i henfaldsgrafen: første |sample| over 0.4.
        startpunkter = np.flatnonzero(np.abs(signal) > STARTAMPLITUDE)
        if startpunkter.size == 0:
            raise ValueError(f"Ingen tonestart fundet i {filnavn}.")
        tid_s = (np.arange(signal.size) - startpunkter[0]) / FS
        fra_s, til_s = UDSNIT_S
        udsnit = (tid_s >= fra_s) & (tid_s <= til_s)
        if np.count_nonzero(udsnit) < 2:
            raise ValueError(f"Det valgte udsnit indeholder for få samples i {filnavn}.")

        fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
        ax.plot(tid_s[udsnit], signal[udsnit], linewidth=0.8, color=farve)
        for tidspunkt, tekst in [(0, "Tone on"), (TONEVARIGHED_S, "Tone off")]:
            if fra_s <= tidspunkt <= til_s:
                ax.axvline(tidspunkt, color="0.3", linestyle="--", linewidth=1)
                ax.annotate(tekst, (tidspunkt, 1.05), xytext=(3, 0),
                            textcoords="offset points", va="bottom", fontsize=20)

        ax.set_title(f"{rum} — DTMF tone in the time domain", fontsize=22)
        ax.set_xlabel("Time relative to tone onset [s]", fontsize=20)
        ax.set_ylabel("Amplitude", fontsize=20)
        ax.set(xlim=UDSNIT_S, ylim=(-1.1, 1.50), yticks=[-1, -0.5, 0, 0.5, 1])
        ax.tick_params(labelsize=18)
        ax.grid(True, alpha=0.25)
        fig.savefig(MAPPE / billednavn, dpi=300)

    plt.show()


if __name__ == "__main__":
    main()
