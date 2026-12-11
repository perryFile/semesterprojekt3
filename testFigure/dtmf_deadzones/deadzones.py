from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

FS = 8000                # Samplingsfrekvens [Hz]
STARTAFSTAND = 1.0       # Afstand fra højttalerne ved optagelsens start [m]
HASTIGHED = 0.1          # Konstant hastighed [m/s]
FREKVENSER = [697, 770, 852, 941, 1209, 1336, 1477, 1633]
VINDUE = 800             # 100 ms
HOP = 160                # 20 ms

mappe = Path(__file__).resolve().parent
figurer = mappe / "figures"
figurer.mkdir(exist_ok=True)
n = np.arange(VINDUE)
hann = np.hanning(VINDUE)

for nummer, frekvens in enumerate(FREKVENSER, start=1):
    data = np.loadtxt(mappe / "maalinger" / f"data{nummer}.txt")
    rammer = np.lib.stride_tricks.sliding_window_view(data, VINDUE)[::HOP]

    # Mål amplituden ved den afspillede frekvens i hvert vindue.
    basis = hann * np.exp(-2j * np.pi * frekvens * n / FS)
    amplitude = 2 * np.abs(rammer @ basis) / hann.sum()
    tid = (np.arange(len(rammer)) * HOP + (VINDUE - 1) / 2) / FS
    afstand = STARTAFSTAND + HASTIGHED * tid

    fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
    ax.plot(afstand, amplitude, linewidth=1.2)
    ax.set(title=f"{frekvens} Hz", xlabel="Afstand fra højttalerne [m]", ylabel="Amplitude")
    ax.set_xlim(STARTAFSTAND, STARTAFSTAND + HASTIGHED * len(data) / FS)
    ax.set_ylim(bottom=0)
    fig.savefig(figurer / f"{frekvens}_Hz.png", dpi=300)
    plt.close(fig)
