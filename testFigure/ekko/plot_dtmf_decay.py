"""Mål og plot henfaldet af en DTMF-tone i to optagelser."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


MAPPE = Path(__file__).resolve().parent
DATA_MAPPE = MAPPE  # Brug fx MAPPE / "data", hvis filerne ligger i data/
OPTAGELSER = [
    ("dataUdenEkko.txt", "Room A", "tab:blue"),
    ("dataMedEkko.txt", "Room B", "tab:orange"),
]

FS = 8000
FREKVENSER = (697, 1209)
TONEVARIGHED_S = 1.0
STARTAMPLITUDE = 0.4
VINDUE = 161
GRAENSE_DB = -20
HOLD_MS = 50
X_LIM = (-100, 600)
Y_LIM = (-45, 7)


def maal_henfald(fil):
    signal = np.loadtxt(fil)
    if signal.ndim != 1 or not np.isfinite(signal).all():
        raise ValueError(f"{fil.name} skal indeholde én kanal med gyldige samples.")

    startpunkter = np.flatnonzero(np.abs(signal) > STARTAMPLITUDE)
    if startpunkter.size == 0:
        raise ValueError(f"Ingen tonestart fundet i {fil.name}.")
    start = startpunkter[0]
    tone_samples = round(TONEVARIGHED_S * FS)
    stop = start + tone_samples
    hold_samples = round(HOLD_MS * FS / 1000)
    if stop + hold_samples > signal.size:
        raise ValueError(f"{fil.name} er for kort til at måle henfaldet.")

    # Mål hver DTMF-frekvens i et centreret Hann-vindue.
    vindue = np.hanning(VINDUE)
    n = np.arange(VINDUE)
    amplituder = []
    for frekvens in FREKVENSER:
        kerne = 2 * vindue * np.exp(2j * np.pi * frekvens * n / FS) / vindue.sum()
        amplituder.append(np.abs(np.convolve(signal, kerne, mode="same")))
    amplitude = np.hypot(*amplituder)

    # 0 dB er medianen over de midterste 60 % af tonen i dette rum.
    reference = np.median(amplitude[start + round(0.2 * tone_samples):
                                    start + round(0.8 * tone_samples)])
    if reference <= 0:
        raise ValueError(f"Referenceniveauet er nul i {fil.name}.")
    niveau_db = 20 * np.log10(np.maximum(amplitude / reference, np.finfo(float).tiny))
    tid_ms = (np.arange(signal.size) - stop) * 1000 / FS

    # Find første interval under grænsen i sekundet efter tonestop.
    under = niveau_db[stop:stop + FS] < GRAENSE_DB
    antal_under = np.convolve(under, np.ones(hold_samples, dtype=int), mode="valid")
    intervaller = np.flatnonzero(antal_under == hold_samples)
    fald_ms = intervaller[0] * 1000 / FS if intervaller.size else None
    return tid_ms, niveau_db, fald_ms


def main():
    plt.style.use("default")
    fig, ax = plt.subplots(figsize=(9, 4.7), constrained_layout=True)
    for filnavn, rum, farve in OPTAGELSER:
        tid_ms, niveau_db, fald_ms = maal_henfald(DATA_MAPPE / filnavn)
        synlig = (tid_ms >= X_LIM[0]) & (tid_ms <= X_LIM[1])
        ax.plot(tid_ms[synlig], niveau_db[synlig], color=farve, lw=1.5, label=rum)
        if fald_ms is None:
            print(f"{rum} ({filnavn}): Intet interval på {HOLD_MS} ms under {GRAENSE_DB} dB.")
            continue
        print(f"{rum} ({filnavn}): {fald_ms:.2f} ms")
        ax.vlines(fald_ms, Y_LIM[0], GRAENSE_DB, color=farve, ls=":", lw=1.2)
        ax.plot(fald_ms, GRAENSE_DB, "o", color=farve, markersize=6)
        ax.text(fald_ms + 7, Y_LIM[0] + 2, f"{fald_ms:.0f} ms", color=farve, fontsize=12)

    ax.axvline(0, color="0.35", ls=":", lw=1.2)
    ax.annotate("Tone off", (0, Y_LIM[1]), xytext=(5, -6), textcoords="offset points",
                va="top", fontsize=11)
    ax.axhline(GRAENSE_DB, color="tab:red", ls="--", lw=1.3,
               label=f"{GRAENSE_DB} dB threshold")
    ax.set_title("DTMF tone decay in two rooms", fontsize=18)
    ax.set_xlabel("Time relative to the end of playback [ms]", fontsize=14)
    ax.set_ylabel("Relative tone level [dB]", fontsize=14)
    ax.tick_params(labelsize=12)
    ax.set(xlim=X_LIM, ylim=Y_LIM)
    ax.grid(True, alpha=0.25)
    ax.legend(loc="upper right", fontsize=11)
    fig.savefig(MAPPE / "dtmf_room_decay.png", dpi=300)
    plt.show()


if __name__ == "__main__":
    main()
