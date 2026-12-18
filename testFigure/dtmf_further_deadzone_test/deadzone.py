from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# Indstillinger
FILENAME = "data/852_spektrum_deadspot_8.0_meter.txt"
FONT_SIZE = 22
X_MIN = 600
X_MAX = 1000
Y_MAX = 1.0

# Pilens indstillinger
PIL_AKTIV = True
PIL_START = (852, 0.65)
PIL_END = (852, 0.06)
PIL_TEKST = "Dead zone\nAmplitude close to zero"
PIL_FARVE = "red"
PIL_TYKKELSE = 1.8
PIL_HOVEDSTOERRELSE = 15
PIL_FONT_SIZE = 20

# Indlæs data
mappe = Path(__file__).resolve().parent
data = np.loadtxt(mappe / FILENAME)

frekvens = data[:, 0]
amplitude = data[:, 1] / 2.1

# Plot
fig, ax = plt.subplots(figsize=(6, 5), constrained_layout=True)

ax.plot(frekvens, amplitude, linewidth=1.2)

ax.set_title("Frequency spectrum at 8.0 m", fontsize=FONT_SIZE+2)
ax.set_xlabel("Frequency [Hz]", fontsize=FONT_SIZE)
ax.set_ylabel("Amplitude", fontsize=FONT_SIZE)

ax.tick_params(axis="both", labelsize=18)

ax.set_xlim(X_MIN, X_MAX)
ax.set_ylim(0, Y_MAX)

ax.grid(True, alpha=0.3)

# Tilføj pil og tekst
# if PIL_AKTIV:
#     ax.annotate(
#         PIL_TEKST,
#         xy=PIL_END,
#         xytext=PIL_START,
#         fontsize=PIL_FONT_SIZE,
#         color=PIL_FARVE,
#         fontweight="normal",
#         ha="center",
#         va="bottom",
#         arrowprops=dict(
#             arrowstyle="-|>",
#             color=PIL_FARVE,
#             lw=PIL_TYKKELSE,
#             mutation_scale=PIL_HOVEDSTOERRELSE,
#             shrinkA=5,
#             shrinkB=0,
#         ),
#         zorder=10,
#     )

# Gem figur
fig.savefig(mappe / "frequency_spectrum.svg", dpi=300)

plt.show()