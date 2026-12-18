from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# ======================= CONFIGURATION =======================

DATA_FILE = Path(__file__).resolve().parent / "dataUdenStøj.txt"

#for rejectedToneDueToNoise 2329
#For nummer 1 430
#for nummer 2 1500
#for nummer 3 2299

BLOCK_NUMBER = 430 
FS = 8000
WINDOW_SIZE = 220
HOP_SIZE = 11

DTMF_FREQUENCIES = np.array([
    697, 770, 852, 941,
    1209, 1336, 1477, 1633
])

# Detection thresholds
PEAK_RATIO = 2.5
MIN_AMPLITUDE = 0.005

# Plot configuration
FONT_SIZE = 22
FONT_FAMILY = "DejaVu Sans"
LINE_WIDTH = 1.3
FIG_SIZE = (17, 4)

FFT_XLIM = (0, 2000)
GOERTZEL_XLIM = (600, 1750)

# None = automatic scaling
SIGNAL_YLIM = (-0.4, 0.4)    # e.g. (-1.1, 1.1)
FFT_YLIM = (0, 0.12)          # e.g. (0, 1.5)
GOERTZEL_YLIM = (0, 0.15)       # e.g. (0, 1.5)

SAVE_PLOT = True
DPI = 300

# =============================================================


def fft_magnitude(signal, window):
    """One-sided amplitude spectrum."""

    n = len(signal)
    magnitude = np.abs(np.fft.rfft(signal)) / n

    if n % 2 == 0:
        magnitude[1:-1] *= 2
    else:
        magnitude[1:] *= 2

    return magnitude * n / np.sum(window)


def goertzel(signal, window):
    """Goertzel at exact DTMF frequencies."""

    omega = 2 * np.pi * DTMF_FREQUENCIES / FS
    coeff = 2 * np.cos(omega)

    s1 = np.zeros(len(omega))
    s2 = np.zeros(len(omega))

    for sample in signal:
        s0 = sample + coeff * s1 - s2
        s2, s1 = s1, s0

    power = s1**2 + s2**2 - coeff * s1 * s2

    return 2 * np.sqrt(np.maximum(power, 0)) / np.sum(window)


def detect_tone(magnitude):
    """Detect DTMF tone using peak ratio and minimum amplitude."""

    low_index = int(np.argmax(magnitude[:4]))
    high_index = 4 + int(np.argmax(magnitude[4:]))

    low_peak = magnitude[low_index]
    high_peak = magnitude[high_index]

    second_low = np.sort(magnitude[:4])[-2]
    second_high = np.sort(magnitude[4:])[-2]

    ratio_low = PEAK_RATIO * second_low
    ratio_high = PEAK_RATIO * second_high

    floor_low = MIN_AMPLITUDE
    floor_high = MIN_AMPLITUDE

    floor_ok = (
        low_peak >= floor_low
        and high_peak >= floor_high
    )

    accepted = bool(
        low_peak > ratio_low
        and high_peak > ratio_high
        and floor_ok
    )

    return {
        "low_index": low_index,
        "high_index": high_index,
        "low_peak": low_peak,
        "high_peak": high_peak,
        "threshold_low": max(ratio_low, floor_low),
        "threshold_high": max(ratio_high, floor_high),
        "accepted": accepted,
    }


def plot_block(data, block_number):

    data = np.asarray(data, dtype=float).ravel()

    if not np.all(np.isfinite(data)):
        raise ValueError("Data contains NaN or infinite values.")

    num_blocks = (len(data) - WINDOW_SIZE) // HOP_SIZE + 1

    if num_blocks < 1:
        raise ValueError("Not enough samples for one window.")

    if not 1 <= block_number <= num_blocks:
        raise ValueError(
            f"BLOCK_NUMBER must be between 1 and {num_blocks}."
        )

    # Extract selected block
    start = (block_number - 1) * HOP_SIZE
    end = start + WINDOW_SIZE

    block = data[start:end]

    # Time and frequency axes
    t = np.arange(start, end) / FS
    f = np.fft.rfftfreq(WINDOW_SIZE, d=1 / FS)

    # Rectangular window
    window = np.ones(WINDOW_SIZE)
    signal = block * window

    # FFT and Goertzel
    fft = fft_magnitude(signal, window)
    g = goertzel(signal, window)

    # Detection
    d = detect_tone(g)

    verdict = "ACCEPTED" if d["accepted"] else "REJECTED"

    # ======================= AXIS LIMITS =======================

    max_signal = max(np.max(np.abs(signal)), 1e-6)

    max_fft = max(np.max(fft), 1e-6)

    max_goertzel = max(
        np.max(g),
        d["threshold_low"],
        d["threshold_high"],
        1e-6
    )

    signal_lim = (
        SIGNAL_YLIM if SIGNAL_YLIM is not None
        else (-1.1 * max_signal, 1.1 * max_signal)
    )

    fft_lim = (
        FFT_YLIM if FFT_YLIM is not None
        else (0, 1.1 * max_fft)
    )

    goertzel_lim = (
        GOERTZEL_YLIM if GOERTZEL_YLIM is not None
        else (0, 1.15 * max_goertzel)
    )

    # ========================== PLOT ===========================

    plt.rcParams.update({
        "font.size": FONT_SIZE,
        "font.family": FONT_FAMILY
    })

    fig, axes = plt.subplots(
        1, 3,
        figsize=FIG_SIZE,
        layout="constrained"
    )

    ax_signal, ax_fft, ax_g = axes

    # ----------------------- Time domain -----------------------

    ax_signal.plot(
        t,
        signal,
        linewidth=LINE_WIDTH
    )

    ax_signal.set_title("Time domain")
    ax_signal.set_xlabel("Time [s]")
    ax_signal.set_ylabel("Amplitude")
    ax_signal.set_xlim(t[0], t[-1])
    ax_signal.set_ylim(signal_lim)

    ax_signal.ticklabel_format(
        axis="x",
        style="plain",
        useOffset=False
    )

    # --------------------------- FFT ---------------------------

    ax_fft.plot(
        f,
        fft,
        linewidth=LINE_WIDTH
    )

    ax_fft.set_title("FFT")
    ax_fft.set_xlabel("Frequency [Hz]")
    ax_fft.set_ylabel("Amplitude")
    ax_fft.set_xlim(FFT_XLIM)
    ax_fft.set_ylim(fft_lim)

    # ------------------------- Goertzel ------------------------

    ax_g.stem(
        DTMF_FREQUENCIES,
        g,
        basefmt=" ",
        label="Magnitude"
    )

    ax_g.hlines(
        d["threshold_low"],
        697, 941,
        colors="tab:red",
        linestyles="--",
        linewidth=LINE_WIDTH,
        label="Low threshold"
    )

    ax_g.hlines(
        d["threshold_high"],
        1209, 1633,
        colors="tab:purple",
        linestyles="--",
        linewidth=LINE_WIDTH,
        label="High threshold"
    )

    ax_g.set_title(f"Goertzel | {verdict}")
    ax_g.set_xlabel("Frequency [Hz]")
    ax_g.set_ylabel("Magnitude")

    ax_g.set_xlim(GOERTZEL_XLIM)
    ax_g.set_ylim(goertzel_lim)

    ax_g.set_xticks(DTMF_FREQUENCIES)
    ax_g.tick_params(axis="x", labelrotation=45, labelsize = FONT_SIZE - 5)

    ax_g.legend(
        loc="upper left",
        fontsize=max(2, FONT_SIZE - 5)
    )

    # Grid
    for ax in axes:
        ax.grid(True, alpha=0.25)

    # ========================== OUTPUT =========================

    print(f"Block: {block_number}/{num_blocks}")
    print(f"Start: {start / FS:.6f} s")
    print(f"Window duration: {1000 * WINDOW_SIZE / FS:.3f} ms")
    print(f"Hop duration: {1000 * HOP_SIZE / FS:.3f} ms")

    print(f"\nDetection: {verdict}")

    print(
        f"Low frequency: "
        f"{DTMF_FREQUENCIES[d['low_index']]} Hz"
    )
    print(f"Low magnitude: {d['low_peak']:.6f}")
    print(f"Low threshold: {d['threshold_low']:.6f}")

    print(
        f"High frequency: "
        f"{DTMF_FREQUENCIES[d['high_index']]} Hz"
    )
    print(f"High magnitude: {d['high_peak']:.6f}")
    print(f"High threshold: {d['threshold_high']:.6f}")

    return fig


def main():

    try:
        data = np.loadtxt(DATA_FILE)
    except ValueError:
        data = np.loadtxt(DATA_FILE, delimiter=",")

    fig = plot_block(data, BLOCK_NUMBER)

    if SAVE_PLOT:
        output = Path(__file__).resolve().parent / (
            f"dtmf_block_{BLOCK_NUMBER}.svg"
        )

        fig.savefig(output, dpi=DPI, bbox_inches="tight")
        print(f"\nSaved: {output}")

    plt.show()


if __name__ == "__main__":
    main()