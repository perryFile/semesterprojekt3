"""Plot a DTMF recording and the Goertzel magnitudes of one selected block.

    python3 dtmf_block.py                 # data.txt next to this script
    python3 dtmf_block.py recording.txt   # another recording
    python3 dtmf_block.py --demo          # generated example, no file needed

Edit the settings below. Click the waveform to centre the block, press the
arrow keys to step by one hop, W to cycle windows, and S to save the view.
Requires NumPy and Matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, LinearLocator
import numpy as np

# --------------------------- User settings ---------------------------
DATA_FILE = Path(__file__).with_name("data30ms.txt")
FS = 8000                         # samples per second
TIME_SPAN = (2.579250, 2.829250)         # displayed (start, end) in seconds, or None for all
BLOCK_START = 2.698375             # seconds from the beginning of the recording
BLOCK_SIZE = 220                  # samples
HOP_SIZE = 11                     # samples per arrow-key step
BLOCK_NUMBER = None               # e.g. 1311 overrides BLOCK_START (MATLAB counts from 1)
WINDOW = "Hann"                   # see WINDOWS below

PEAK_RATIO = 2.5
MIN_AMPLITUDE = 0.005
NOISE_MARGIN = 3.0
# Optional calibration, one list of 8 positive RMS values per window, in Hz order.
# Empty means use MIN_AMPLITUDE. Example format: {"Hann": [eight values]}
NOISE_RMS = {}

# Fixed across blocks and window functions. Increase the upper limit if peaks
# or thresholds exceed the displayed range. The detector uses the full values.
GOERTZEL_XLIM = (600, 1750)      # Hz
GOERTZEL_YLIM = (0, 1.2)         # magnitude, e.g. (0, 0.15) for weak signals
FIGSIZE = (12, 3.3)              # width, height in inches, also used when pressing S
SAVE_PADDING = 0.04              # outer white margin in inches

# Font sizes in points
TITLE_SIZE = 22
LABEL_SIZE = 18
TICK_SIZE = 17
LEGEND_SIZE = 14
SCALE_TEXT = True                 # enlarge text further in large windows

OUTPUT = Path("dtmf_block.png")   # saved in the current working directory
DPI = 300
SHOW = True                       # False saves the figure without opening a window
# ---------------------------------------------------------------------

FREQ = np.array([697, 770, 852, 941, 1209, 1336, 1477, 1633])
WINDOWS = ("Rectangular", "Hann", "Hamming", "Blackman",
           "Blackman-Harris", "Kaiser", "Flat Top")


def load_samples(path):
    """Read mono text samples in columns or rows, using MATLAB's y(:) order."""
    with path.open(encoding="utf-8-sig") as file:
        lines = (line.replace(",", " ").replace(";", " ") for line in file)
        samples = np.loadtxt(lines, ndmin=1).ravel(order="F")
    if not samples.size or not np.isfinite(samples).all():
        raise ValueError("The recording must contain finite numeric samples.")
    return samples


def demo_signal():
    """Synthetic four-tone sequence. The third pair is 770 and 1633 Hz."""
    rng = np.random.default_rng(42)
    signal = rng.normal(0, 0.006, round(2.1 * FS))
    for k, (low, high) in enumerate([(697, 1209), (852, 1477), (770, 1633), (941, 1336)]):
        start = round((1.685 + 0.050 * k) * FS)
        t = np.arange(round(0.078 * FS)) / FS
        envelope = np.minimum(t / 0.0015, 1) * np.exp(-np.maximum(t - 0.040, 0) / 0.005)
        signal[start:start + len(t)] += envelope * (
            0.55 * np.sin(2*np.pi*low*t) + 0.32 * np.sin(2*np.pi*high*t))
    return signal


def window_weights(name, size):
    a = 2 * np.pi * np.arange(size) / (size - 1)
    if name == "Rectangular":
        return np.ones(size)
    if name == "Hann":
        return np.hanning(size)
    if name == "Hamming":
        return np.hamming(size)
    if name == "Blackman":
        return np.blackman(size)
    if name == "Blackman-Harris":
        return (0.35875 - 0.48829*np.cos(a) + 0.14128*np.cos(2*a)
                - 0.01168*np.cos(3*a))
    if name == "Kaiser":
        return np.kaiser(size, 5)
    if name == "Flat Top":
        return (0.21557895 - 0.41663158*np.cos(a) + 0.277263158*np.cos(2*a)
                - 0.083578947*np.cos(3*a) + 0.006947368*np.cos(4*a))
    raise ValueError(f"Choose WINDOW from {WINDOWS}.")


def goertzel(block, window, fs):
    """Evaluate all eight exact frequencies simultaneously, with window correction."""
    weights = window_weights(window, len(block))
    coeff = 2 * np.cos(2 * np.pi * FREQ / fs)
    prev = np.zeros(8)
    prev2 = np.zeros(8)
    for sample in block * weights:
        current = sample + coeff * prev - prev2
        prev2, prev = prev, current
    power = prev**2 + prev2**2 - coeff * prev * prev2
    # MATLAB's (2/N) * (N/sum(weights)) correction, returning amplitude.
    return 2 * np.sqrt(np.maximum(power, 0)) / weights.sum()


def detect(mag, window):
    """Use the strongest and second strongest magnitude in each group."""
    groups = mag.reshape(2, 4)
    indices = groups.argmax(axis=1) + np.array([0, 4])
    peaks = mag[indices]
    ratio_limits = PEAK_RATIO * np.sort(groups, axis=1)[:, -2]
    if window in NOISE_RMS:
        rms = np.asarray(NOISE_RMS[window], dtype=float)
        if rms.shape != (8,) or not np.all(np.isfinite(rms) & (rms > 0)):
            raise ValueError(f"Enter 8 positive noise RMS values for {window}.")
        floor = NOISE_MARGIN * rms[indices]
        floor_ok = np.all(peaks > floor)
    else:
        floor = MIN_AMPLITUDE
        floor_ok = np.all(peaks >= floor)
    accepted = bool(floor_ok and np.all(peaks > ratio_limits))
    return indices, np.maximum(ratio_limits, floor), accepted


def plot_sequence(samples, demo=False):
    if FS <= 2 * max(FREQ) or BLOCK_SIZE < 4 or HOP_SIZE < 1:
        raise ValueError("Use FS > 3266 Hz, BLOCK_SIZE >= 4 and HOP_SIZE >= 1.")
    if BLOCK_NUMBER is not None and BLOCK_NUMBER < 1:
        raise ValueError("MATLAB block numbers start at 1.")
    duration = len(samples) / FS
    left, right = TIME_SPAN if TIME_SPAN is not None else (0, duration)
    if not 0 <= left < right <= duration:
        raise ValueError(f"Set TIME_SPAN inside 0–{duration:.10g} s or use None.")
    first = int(np.ceil(left * FS - 1e-8))
    stop = int(np.floor(right * FS + 1e-8))
    display_stop = int(np.ceil(right * FS - 1e-8))
    last = stop - BLOCK_SIZE
    if first > last:
        raise ValueError("Increase TIME_SPAN or reduce BLOCK_SIZE to fit a full block.")
    start = (round(BLOCK_START * FS) if BLOCK_NUMBER is None
             else (BLOCK_NUMBER - 1) * HOP_SIZE)
    if not first <= start <= last:
        raise ValueError(f"Set BLOCK_START between {first/FS:.10g} and {last/FS:.10g} s "
                         "and BLOCK_NUMBER to None, or select a block inside TIME_SPAN.")
    window = WINDOW
    blue, red, purple = "tab:blue", "tab:red", "tab:purple"
    fig, (wave, spec) = plt.subplots(1, 2, figsize=FIGSIZE, constrained_layout=True)
    for ax in (wave, spec):
        ax.set_axisbelow(True)
        ax.grid(True, color="0.7", alpha=0.3)
        ax.tick_params(colors="black")

    wave.set_title("Time domain")
    wave.set_xlabel("Time [s]")
    wave.set_ylabel("Amplitude")
    wave.set_xlim(left, right)
    wave.xaxis.set_major_locator(MaxNLocator(nbins=7))
    wave.ticklabel_format(axis="x", useOffset=False)
    times = np.arange(first, display_stop) / FS
    trace = samples[first:display_stop]
    wave.plot(times, trace, color=blue, lw=0.85)
    limit = max(np.abs(trace).max() * 1.05, 0.01)
    wave.set_ylim(-limit, limit)

    # Set axis limits once. Only the data and verdict change during navigation.
    spec.set_xlabel("Frequency [Hz]")
    spec.set_ylabel("Magnitude")
    spec.set_xticks(FREQ)
    spec.tick_params(axis="x", labelrotation=45)
    spec.set_xlim(*GOERTZEL_XLIM)
    spec.set_ylim(*GOERTZEL_YLIM)
    spec.yaxis.set_major_locator(LinearLocator(7))
    spec.set_autoscale_on(False)
    low_line, = spec.plot(FREQ[[0, 3]], [0, 0], "--", color=red,
                          lw=1.2, label="Low threshold")
    high_line, = spec.plot(FREQ[[4, 7]], [0, 0], "--", color=purple,
                           lw=1.2, label="High threshold")
    stems = spec.stem(FREQ, np.zeros(8), basefmt=" ", label="Magnitude")
    plt.setp(stems.markerline, color=blue, markersize=6)
    plt.setp(stems.stemlines, color=blue, linewidth=1.4)

    def resize_text(event=None):
        # Matplotlib normally keeps text at the same point size when maximized.
        width, height = fig.get_size_inches()
        scale = np.clip(min(width / FIGSIZE[0], height / FIGSIZE[1])**0.5, 1, 1.4) if SCALE_TEXT else 1
        for ax in (wave, spec):
            ax.title.set_fontsize(TITLE_SIZE * scale)
            ax.xaxis.label.set_fontsize(LABEL_SIZE * scale)
            ax.yaxis.label.set_fontsize(LABEL_SIZE * scale)
            ax.tick_params(labelsize=TICK_SIZE * scale)
        spec.legend(loc="upper left", fontsize=LEGEND_SIZE * scale,
                    markerscale=1.2 * scale, handlelength=2.2, labelspacing=0.4)

    resize_text()
    fig.canvas.mpl_connect("resize_event", resize_text)

    highlight = []

    def update():
        for artist in highlight:
            artist.remove()
        highlight.clear()
        end = start + BLOCK_SIZE
        block = samples[start:end]
        t0, t1 = start / FS, end / FS
        mag = goertzel(block, window, FS)
        _, limits, ok = detect(mag, window)

        highlight.append(wave.axvspan(t0, t1, color=red, alpha=.12, lw=0, zorder=0))
        highlight.append(wave.plot(np.arange(start, end)/FS, block, color=red, lw=.9)[0])
        for x in (t0, t1):
            highlight.append(wave.axvline(x, color=red, lw=1.2))

        spec.title.set_text("Goertzel | " + ("ACCEPTED" if ok else "REJECTED"))
        low_line.set_ydata([limits[0]] * 2)
        high_line.set_ydata([limits[1]] * 2)
        stems.markerline.set_ydata(mag)
        stems.stemlines.set_segments([[(f, 0), (f, m)] for f, m in zip(FREQ, mag)])
        # Keep the selection info available in the window bar, outside the saved plot.
        if fig.canvas.manager is not None:
            fig.canvas.manager.set_window_title(f"{window} | {t0:.10g}–{t1:.10g} s")
        fig.canvas.draw_idle()

    def save():
        output = OUTPUT.with_name("dtmf_demo.png") if demo else OUTPUT
        # Keep the exported aspect ratio independent of the interactive window.
        screen_size = fig.get_size_inches().copy()
        resized = not np.allclose(screen_size, FIGSIZE)
        try:
            if resized:
                fig.set_size_inches(*FIGSIZE, forward=False)
                resize_text()
            fig.savefig(output, dpi=DPI, facecolor="white",
                        bbox_inches="tight", pad_inches=SAVE_PADDING)
        finally:
            if resized:
                fig.set_size_inches(*screen_size, forward=False)
                resize_text()
                fig.canvas.draw_idle()
        print(f"Saved {output.resolve()}")

    def move(position):
        nonlocal start
        start = min(last, max(first, position))
        update()

    def click(event):
        if event.inaxes == wave and event.button == 1 and event.xdata is not None:
            if not getattr(fig.canvas.toolbar, "mode", ""):
                move(round(event.xdata * FS - BLOCK_SIZE / 2))

    def key(event):
        nonlocal window
        if event.key in ("left", "right"):
            move(start + (HOP_SIZE if event.key == "right" else -HOP_SIZE))
        elif event.key == "w":
            window = WINDOWS[(WINDOWS.index(window) + 1) % len(WINDOWS)]
            update()
        elif event.key == "s":
            save()

    update()
    save()
    if SHOW:
        fig.canvas.mpl_connect("button_press_event", click)
        fig.canvas.mpl_connect("key_press_event", key)
        plt.show()
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("file", type=Path, nargs="?", default=DATA_FILE)
    parser.add_argument("--demo", action="store_true", help="use synthetic samples")
    args = parser.parse_args()
    # Reserve these keys for moving the block and saving, instead of toolbar shortcuts.
    for action in ("back", "forward", "save"):
        keymap = plt.rcParams["keymap." + action]
        plt.rcParams["keymap." + action] = [k for k in keymap if k not in ("left", "right", "s")]
    try:
        plot_sequence(demo_signal() if args.demo else load_samples(args.file), args.demo)
    except (OSError, ValueError) as error:
        parser.error(str(error))
