"""Sammenlign to DTMF-tærskler for samme blok. Kræver numpy og matplotlib.

    python3 dtmf_thresholds.py               # data.txt ved siden af scriptet
    python3 dtmf_thresholds.py optagelse.txt # valgfri tekstfil med monosamples
    python3 dtmf_thresholds.py --demo        # syntetisk test
    python3 dtmf_thresholds.py --demo --save-only

Mellemrum starter/pauser. Brug piletasterne til at gå én blok ad gangen.
W skifter vinduesfunktion, S gemmer de to diagrammer som PNG.
Home og End går til første og sidste blok. Visningen afspiller én blok pr.
timertrin i slowmotion. Den afspiller ikke lyd.
"""
import argparse
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.ticker import LinearLocator

# --------------------------- Indstillinger ---------------------------
DATA_FILE = Path(__file__).with_name("data.txt")
FS = 8000
TIME_SPAN = (1.986, 3.9)                   # hele optagelsen, eller fx (1.59, 1.995) i s
BLOCK_SIZE = 220                   # samples
HOP_SIZE = 11                      # samples pr. trin
BLOCK_START = None                 # starttid i s, fx 1.80125, eller None
BLOCK_NUMBER = None                # MATLAB-blok fra 1, har prioritet over BLOCK_START
WINDOW = "Hann"
FRAME_MS = 40                      # ønsket tid i ms mellem trin, sænk for hurtigere visning

# Kun den oprindelige metode bruger disse grænser.
PEAK_RATIO = 2.5
MIN_AMPLITUDE = 0.005
NOISE_MARGIN = 3.0
NOISE_RMS = {}                     # valgfrit: {"Hann": [8 målte RMS-værdier]}

GOERTZEL_XLIM = (600, 1750)
GOERTZEL_YLIM = (0, 1.2)           # samme faste skala i begge plot
FIGSIZE = (12.8, 3.7)              # kompakt PNG uden knapper og tidslinje
TITLE_SIZE = 22
LABEL_SIZE = 18
TICK_SIZE = 16
LEGEND_SIZE = 17
DPI = 300
OUTPUT = Path("dtmf_thresholds.svg")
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
    """Tre tonepar. Det første har også en konkurrerende lav frekvens."""
    rng = np.random.default_rng(42)
    n = max(round(0.42 * FS), 4 * BLOCK_SIZE)
    samples = rng.normal(0, 0.004, n)
    for i, (low, high) in enumerate([(697, 1209), (770, 1633), (941, 1336)]):
        start = i * (n // 3)
        t = np.arange(n // 4) / FS
        tone = 0.56 * np.sin(2*np.pi*low*t) + 0.34 * np.sin(2*np.pi*high*t)
        if i == 0:
            tone += 0.26 * np.sin(2*np.pi*770*t)
        samples[start:start + len(t)] += tone
    return samples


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


def original_threshold(mag, window):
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


def mean_threshold(mag):
    """Én fælles tærskel for alle otte magnituder. Ingen ekstra støjgrænse."""
    level = float(np.mean(mag)/2)
    peaks = mag.reshape(2, 4).max(axis=1)
    return level, bool(np.all(peaks > level))


def block_range(samples):
    if FS <= 2 * max(FREQ) or BLOCK_SIZE < 4 or HOP_SIZE < 1 or FRAME_MS < 1:
        raise ValueError("Brug FS > 3266, BLOCK_SIZE >= 4, HOP_SIZE og FRAME_MS >= 1.")
    duration = len(samples) / FS
    left, right = TIME_SPAN if TIME_SPAN is not None else (0, duration)
    if not 0 <= left < right <= duration:
        raise ValueError(f"Vælg TIME_SPAN inden for 0–{duration:g} s.")
    first = int(np.ceil(left * FS - 1e-8))
    stop = int(np.floor(right * FS + 1e-8))
    last = stop - BLOCK_SIZE
    if first > last:
        raise ValueError("Det valgte tidsinterval er kortere end én blok.")
    start = first if BLOCK_START is None else round(BLOCK_START * FS)
    if BLOCK_NUMBER is not None:
        start = (BLOCK_NUMBER - 1) * HOP_SIZE
    if not first <= start <= last:
        raise ValueError(f"Vælg en blok med start mellem {first / FS:g} og {last / FS:g} s.")
    # Bevar den præcise valgte start og samme hop i begge retninger.
    first += (start - first) % HOP_SIZE
    last -= (last - first) % HOP_SIZE
    return first, last, start


class Comparison:
    """De to paneler deler magnituder, frekvensakse og y-skala."""
    def __init__(self, axes):
        self.axes = axes
        self.stems = []
        self.labels = []
        self.lines = []
        for i, ax in enumerate(axes):
            ax.set_axisbelow(True)
            ax.grid(True, color="0.7", alpha=0.3)
            ax.set_xlabel("Frequency [Hz]", fontsize=LABEL_SIZE)
            ax.set_ylabel("Magnitude", fontsize=LABEL_SIZE)
            ax.set_xticks(FREQ)
            ax.tick_params(labelsize=TICK_SIZE)
            ax.tick_params(axis="x", labelrotation=45)
            ax.set_xlim(*GOERTZEL_XLIM)
            ax.set_ylim(*GOERTZEL_YLIM)
            ax.yaxis.set_major_locator(LinearLocator(7))
            ax.set_autoscale_on(False)
            title = "Combined Threshold" if i == 0 else "Thresholds for Low and High Frequencies"
            ax.set_title(title, fontsize=TITLE_SIZE, pad=31)
            segments = [(697, 1633)] if i == 0 else [(697, 941), (1209, 1633)]
            for ends, colour in zip(segments, ("tab:red", "tab:purple")):
                line, = ax.plot(ends, [0, 0], "--", lw=1.8, color=colour, zorder=3)
                self.lines.append(line)
            stem = ax.stem(FREQ, np.zeros(8), basefmt=" ")
            plt.setp(stem.markerline, color="tab:blue", markersize=6, zorder=4)
            plt.setp(stem.stemlines, color="tab:blue", linewidth=1.5)
            self.stems.append(stem)
            handles = self.lines[-len(segments):]
            legend = ax.legend(handles, [" "] * len(handles), loc="lower center",
                               bbox_to_anchor=(0.5, 1.0), frameon=False, ncol=len(handles),
                               fontsize=LEGEND_SIZE, handlelength=2.1, columnspacing=1.4,
                               borderaxespad=0, borderpad=0.4)
            self.labels.extend(legend.get_texts())

    def draw(self, mag, window):
        _, (low, high), _ = original_threshold(mag, window)
        mean, _ = mean_threshold(mag)
        for stem in self.stems:
            stem.markerline.set_ydata(mag)
            stem.stemlines.set_segments([[(f, 0), (f, m)] for f, m in zip(FREQ, mag)])
        for line, label, name, value in zip(self.lines, self.labels,
                                             ("Threshold", "Low", "High"), (mean, low, high)):
            line.set_ydata([value, value])
            label.set_text(f"{name} = {value:.4g}")


class Player:
    def __init__(self, samples, demo=False):
        self.samples = samples
        self.first, self.last, self.start = block_range(samples)
        self.window = WINDOW
        self.demo = demo
        self.playing = False
        self.fig, axes = plt.subplots(1, 2, figsize=FIGSIZE, constrained_layout=True,
                                      sharex=True, sharey=True)
        self.fig.canvas.manager.set_window_title("DTMF threshold comparison" +
                                                (" – synthetic demo" if demo else ""))
        axes[1].tick_params(labelleft=True)
        self.plots = Comparison(axes)
        self.timer = self.fig.canvas.new_timer(interval=FRAME_MS)
        self.timer.add_callback(self.tick)
        self.fig.canvas.mpl_connect("key_press_event", self.key)
        self.fig.canvas.mpl_connect("close_event", lambda event: self.timer.stop())
        self.update()

    def update(self):
        stop = self.start + BLOCK_SIZE
        self.mag = goertzel(self.samples[self.start:stop], self.window, FS)
        self.plots.draw(self.mag, self.window)
        self.fig.canvas.draw_idle()

    def pause(self):
        self.timer.stop()
        self.playing = False

    def toggle(self):
        if self.playing:
            self.pause()
        elif self.first != self.last:
            if self.start == self.last:
                self.start = self.first
                self.update()
            self.playing = True
            self.timer.start()

    def tick(self):
        if self.playing:
            self.start = min(self.last, self.start + HOP_SIZE)
            if self.start == self.last:
                self.pause()
            self.update()

    def seek(self, sample):
        self.pause()
        index = round((sample - self.first) / HOP_SIZE)
        self.start = max(self.first, min(self.last, self.first + index * HOP_SIZE))
        self.update()

    def step(self, direction):
        self.seek(self.start + direction * HOP_SIZE)

    def change_window(self):
        self.window = WINDOWS[(WINDOWS.index(self.window) + 1) % len(WINDOWS)]
        self.update()
        print(f"Vinduesfunktion: {self.window}")

    def key(self, event):
        actions = {" ": self.toggle, "space": self.toggle, "left": lambda: self.step(-1),
                   "right": lambda: self.step(1), "w": self.change_window, "s": self.save,
                   "home": lambda: self.seek(self.first), "end": lambda: self.seek(self.last)}
        if event.key in actions:
            actions[event.key]()

    def save(self):
        self.pause()
        target = OUTPUT.with_name("dtmf_thresholds_demo.png") if self.demo else OUTPUT
        fig = Figure(figsize=FIGSIZE, constrained_layout=True)
        chart = Comparison(fig.subplots(1, 2))
        chart.draw(self.mag, self.window)
        fig.savefig(target, dpi=DPI, bbox_inches="tight", pad_inches=.05, facecolor="white")
        print(f"Gemt {target.resolve()}  |  {self.window}  |  {self.start/FS:.6f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("file", type=Path, nargs="?", default=DATA_FILE)
    parser.add_argument("--demo", action="store_true", help="brug syntetiske data")
    parser.add_argument("--save-only", action="store_true", help="gem startblokken uden at åbne vinduet")
    args = parser.parse_args()
    for action in ("back", "forward", "home", "save"):
        key = "keymap." + action
        plt.rcParams[key] = [k for k in plt.rcParams[key] if k not in ("left", "right", "home", "s")]
    try:
        samples = demo_signal() if args.demo else load_samples(args.file)
        player = Player(samples, args.demo)
        if args.save_only:
            player.save()
            plt.close(player.fig)
        else:
            plt.show()
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
