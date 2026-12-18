"""Plot one DTMF analysis block for Rectangular, Hann and Flat Top windows."""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# ======================= CONFIGURATION =======================
DATA_FILE = Path(__file__).with_name("data.txt")
BLOCK_NUMBER = 713  # MATLAB numbering: first block = 1
FS = 8000
WINDOW_SIZE = 220
HOP_SIZE = 11

DTMF_FREQUENCIES = np.array([697, 770, 852, 941, 1209, 1336, 1477, 1633])
PEAK_RATIO = 2.5
MIN_AMPLITUDE = 0.005
NOISE_MARGIN = 3.0
USE_CALIBRATED_NOISE = False
# If enabled, enter eight positive calibrated RMS values for each window.
NOISE_RMS = {
    "Rectangular": None,
    "Hann": None,
    "Flat Top": None,
}

FONT_SIZE = 20
FONT_FAMILY = "DejaVu Sans"
LINE_WIDTH = 1.3
FIG_SIZE = (19, 11)
FFT_XLIM = (0, 2000)
# None = automatic, shared limits across the three window types.
SIGNAL_YLIM = None       # e.g. (-1.1, 1.1)
FFT_YLIM = None          # e.g. (0, 1.5)
GOERTZEL_YLIM = None     # e.g. (0, 1.5)
SAVE_PLOT = True
DPI = 300
# =============================================================


def make_windows(n):
    a = 2 * np.pi * np.arange(n) / (n - 1)
    return {
        "Rectangular": np.ones(n),
        "Hann": 0.5 * (1 - np.cos(a)),
        "Flat-top": (
            0.21557895
            - 0.41663158 * np.cos(a)
            + 0.277263158 * np.cos(2 * a)
            - 0.083578947 * np.cos(3 * a)
            + 0.006947368 * np.cos(4 * a)
        ),
    }


def fft_magnitude(signal, window):
    """One-sided amplitude spectrum, corrected for window coherent gain."""
    n = len(signal)
    magnitude = np.abs(np.fft.rfft(signal)) / n
    if n % 2 == 0:
        magnitude[1:-1] *= 2
    else:
        magnitude[1:] *= 2
    return magnitude * n / np.sum(window)


def goertzel(signal, window):
    """Goertzel at exact DTMF frequencies, without rounding to FFT bins."""
    omega = 2 * np.pi * DTMF_FREQUENCIES / FS
    coeff = 2 * np.cos(omega)
    s1 = np.zeros(len(omega))
    s2 = np.zeros(len(omega))
    for sample in signal:
        s0 = sample + coeff * s1 - s2
        s2, s1 = s1, s0
    power = s1**2 + s2**2 - coeff * s1 * s2
    return 2 * np.sqrt(np.maximum(power, 0)) / np.sum(window)


def detect_tone(magnitude, window_name):
    """Same group thresholds and acceptance inequalities as MATLAB."""
    low_index = int(np.argmax(magnitude[:4]))
    high_index = 4 + int(np.argmax(magnitude[4:]))
    low_peak = magnitude[low_index]
    high_peak = magnitude[high_index]

    second_low = np.sort(magnitude[:4])[-2]
    second_high = np.sort(magnitude[4:])[-2]
    ratio_low = PEAK_RATIO * second_low
    ratio_high = PEAK_RATIO * second_high

    if USE_CALIBRATED_NOISE:
        noise = np.asarray(NOISE_RMS[window_name], dtype=float)
        if noise.shape != (8,) or not np.all(np.isfinite(noise)) or np.any(noise <= 0):
            raise ValueError(f"Enter eight positive noise RMS values for {window_name}.")
        floor_low = NOISE_MARGIN * noise[low_index]
        floor_high = NOISE_MARGIN * noise[high_index]
        floor_ok = low_peak > floor_low and high_peak > floor_high
    else:
        floor_low = floor_high = MIN_AMPLITUDE
        floor_ok = low_peak >= floor_low and high_peak >= floor_high

    accepted = bool(low_peak > ratio_low and high_peak > ratio_high and floor_ok)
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
        raise ValueError(f"BLOCK_NUMBER must be between 1 and {num_blocks}.")

    # MATLAB block 1 starts at Python sample index 0.
    start = (block_number - 1) * HOP_SIZE
    end = start + WINDOW_SIZE
    block = data[start:end]
    t = np.arange(start, end) / FS
    f = np.fft.rfftfreq(WINDOW_SIZE, d=1 / FS)

    results = {}
    for name, window in make_windows(WINDOW_SIZE).items():
        signal = block * window
        fft = fft_magnitude(signal, window)
        g = goertzel(signal, window)
        detection = detect_tone(g, name)
        results[name] = (signal, fft, g, detection)

    # Shared y-limits per column for direct window comparison.
    max_signal = max(np.max(np.abs(r[0])) for r in results.values())
    max_fft = max(np.max(r[1]) for r in results.values())
    max_goertzel = max(
        max(np.max(r[2]), r[3]["threshold_low"], r[3]["threshold_high"])
        for r in results.values()
    )
    signal_lim = SIGNAL_YLIM if SIGNAL_YLIM is not None else (-max(1.1 * max_signal, 1e-6), max(1.1 * max_signal, 1e-6))
    fft_lim = FFT_YLIM if FFT_YLIM is not None else (0, max(1.1 * max_fft, 1e-6))
    goertzel_lim = GOERTZEL_YLIM if GOERTZEL_YLIM is not None else (0, max(1.15 * max_goertzel, 1e-6))

    plt.rcParams.update({"font.size": FONT_SIZE, "font.family": FONT_FAMILY})
    fig, axes = plt.subplots(3, 3, figsize=FIG_SIZE, sharex="col", sharey="col", layout="constrained")

    print(f"Block {block_number}/{num_blocks} | Start: {start / FS:.6f} s")
    print(f"Window duration: {1000 * WINDOW_SIZE / FS:.3f} ms | Hop: {1000 * HOP_SIZE / FS:.3f} ms")

    for row, (name, (signal, fft, g, d)) in enumerate(results.items()):
        ax_signal, ax_fft, ax_g = axes[row]
        ax_signal.plot(t, signal, linewidth=LINE_WIDTH)
        ax_signal.set_title(f"{name} — Time domain")
        ax_signal.set(xlim=(t[0], t[-1]), ylim=signal_lim, ylabel="Amplitude")
        ax_signal.ticklabel_format(axis="x", style="plain", useOffset=False)

        ax_fft.plot(f, fft, linewidth=LINE_WIDTH)
        ax_fft.set_title(f"{name} — FFT")
        ax_fft.set(xlim=FFT_XLIM, ylim=fft_lim, ylabel="Amplitude")

        ax_g.stem(DTMF_FREQUENCIES, g, basefmt=" ", label="Magnitude")
        ax_g.hlines(d["threshold_low"], 697, 941, colors="tab:red", linestyles="--", linewidth=LINE_WIDTH, label="Low threshold")
        ax_g.hlines(d["threshold_high"], 1209, 1633, colors="tab:purple", linestyles="--", linewidth=LINE_WIDTH, label="High threshold")
        verdict = "ACCEPTED" if d["accepted"] else "REJECTED"
        ax_g.set_title(f"{name} — Goertzel | {verdict}")
        ax_g.set(xlim=(600, 1750), ylim=goertzel_lim, ylabel="Magnitude", xticks=DTMF_FREQUENCIES)
        ax_g.legend(loc="upper right", fontsize=max(7, FONT_SIZE - 4))

        for ax in axes[row]:
            ax.grid(True, alpha=0.25)
            ax.tick_params(labelbottom=True)
        ax_g.tick_params(axis="x", labelrotation=45)

        print(f"{name:12s} | {verdict:8s} | "
              f"Low {DTMF_FREQUENCIES[d['low_index']]} Hz: {d['low_peak']:.4f} / {d['threshold_low']:.4f} | "
              f"High {DTMF_FREQUENCIES[d['high_index']]} Hz: {d['high_peak']:.4f} / {d['threshold_high']:.4f}")

    axes[-1, 0].set_xlabel("Time [s]")
    axes[-1, 1].set_xlabel("Frequency [Hz]")
    axes[-1, 2].set_xlabel("Frequency [Hz]")
    return fig


def main():
    # Supports the usual one-column sample file and whitespace-separated rows.
    # Fall back to comma-separated values, as MATLAB readmatrix also accepts.
    try:
        data = np.loadtxt(DATA_FILE)
    except ValueError:
        data = np.loadtxt(DATA_FILE, delimiter=",")
    fig = plot_block(data, BLOCK_NUMBER)
    if SAVE_PLOT:
        output = Path(__file__).with_name(f"dtmf_block_{BLOCK_NUMBER}.svg")
        fig.savefig(output, dpi=DPI, bbox_inches="tight")
        print(f"Saved: {output}")
    plt.show()


if __name__ == "__main__":
    main()
