from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# ======================= CONFIGURATION =======================

DATA_FILE = Path(__file__).resolve().parent / "data" / "852_spektrum_deadspot_7.9_meter.txt"

DTMF_FREQUENCIES = np.array([
    697, 770, 852, 941,
    1209, 1336, 1477, 1633
])

# Detection thresholds
PEAK_RATIO = 2.5
MIN_AMPLITUDE = 0.005

# Amplitude scaling
SCALE_FACTOR = 1.0  # Change to 2.1 if required

# Plot configuration
FONT_SIZE = 14
FONT_FAMILY = "DejaVu Sans"
LINE_WIDTH = 1.3
FIG_SIZE = (8, 4)

XLIM = (600, 1750)
YLIM = None  # e.g. (0, 1.5)

SHOW_VERDICT = True
SAVE_PLOT = True
DPI = 300

# =============================================================

# Load frequency spectrum
data = np.loadtxt(DATA_FILE)

frequencies = data[:, 0]
amplitude = data[:, 1] / SCALE_FACTOR

# Check frequency coverage
if (frequencies.min() > DTMF_FREQUENCIES.min()
        or frequencies.max() < DTMF_FREQUENCIES.max()):
    raise ValueError("Spectrum does not cover all DTMF frequencies.")

# Estimate magnitude at each DTMF frequency
magnitude = np.interp(
    DTMF_FREQUENCIES,
    frequencies,
    amplitude
)

# Find strongest frequency in each group
low_index = np.argmax(magnitude[:4])
high_index = 4 + np.argmax(magnitude[4:])

low_peak = magnitude[low_index]
high_peak = magnitude[high_index]

# Find second-highest magnitude in each group
second_low = np.sort(magnitude[:4])[-2]
second_high = np.sort(magnitude[4:])[-2]

# Calculate peak ratio thresholds
ratio_low = PEAK_RATIO * second_low
ratio_high = PEAK_RATIO * second_high

threshold_low = max(ratio_low, MIN_AMPLITUDE)
threshold_high = max(ratio_high, MIN_AMPLITUDE)

# Determine whether the DTMF tone is accepted
accepted = (
    low_peak > ratio_low
    and high_peak > ratio_high
    and low_peak >= MIN_AMPLITUDE
    and high_peak >= MIN_AMPLITUDE
)

verdict = "ACCEPTED" if accepted else "REJECTED"

# =========================== PLOT ============================

plt.rcParams.update({
    "font.size": FONT_SIZE,
    "font.family": FONT_FAMILY
})

fig, ax = plt.subplots(
    figsize=FIG_SIZE,
    constrained_layout=True
)

# Plot DTMF magnitudes
ax.stem(
    DTMF_FREQUENCIES,
    magnitude,
    basefmt=" ",
    label="Magnitude"
)

# Low-frequency threshold
ax.hlines(
    threshold_low,
    697, 941,
    colors="tab:red",
    linestyles="--",
    linewidth=LINE_WIDTH,
    label="Low threshold"
)

# High-frequency threshold
ax.hlines(
    threshold_high,
    1209, 1633,
    colors="tab:purple",
    linestyles="--",
    linewidth=LINE_WIDTH,
    label="High threshold"
)

# Title
if SHOW_VERDICT:
    ax.set_title(f"DTMF Detection | {verdict}")
else:
    ax.set_title("DTMF Frequency Magnitudes")

ax.set_xlabel("Frequency [Hz]")
ax.set_ylabel("Magnitude")

ax.set_xlim(XLIM)
ax.set_xticks(DTMF_FREQUENCIES)
ax.tick_params(axis="x", labelrotation=45)

if YLIM is not None:
    ax.set_ylim(YLIM)
else:
    ax.set_ylim(
        0,
        1.15 * max(
            magnitude.max(),
            threshold_low,
            threshold_high
        )
    )

ax.grid(True, alpha=0.25)
ax.legend(loc="upper right", fontsize=FONT_SIZE - 2)

# Print detection results
print(f"Detection: {verdict}")
print(f"Low frequency: {DTMF_FREQUENCIES[low_index]} Hz")
print(f"Low magnitude: {low_peak:.6f}")
print(f"Low threshold: {threshold_low:.6f}")

print(f"High frequency: {DTMF_FREQUENCIES[high_index]} Hz")
print(f"High magnitude: {high_peak:.6f}")
print(f"High threshold: {threshold_high:.6f}")

# Save plot
if SAVE_PLOT:
    output = DATA_FILE.with_name(
        DATA_FILE.stem + "_detection.png"
    )
    fig.savefig(output, dpi=DPI, bbox_inches="tight")
    print(f"Saved: {output}")

plt.show()