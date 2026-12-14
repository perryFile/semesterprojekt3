"""Faelles indstillinger for alle figurer. Ret parametrene her."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "figures"
OUTPUT_FORMATS = ("png", "svg")
SHOW_FIGURES = True

# Matplotlibs globale typografi og layout.
FONT_FAMILY = "DejaVu Sans"
FONT_SIZE = 12
TITLE_SIZE = 16
TITLE_WEIGHT = "bold"
AXIS_LABEL_SIZE = 13
TICK_LABEL_SIZE = 11
LEGEND_SIZE = 11
FIGURE_SIZE = (7.2, 6.0)  # inches
FIGURE_DPI = 120
SAVE_DPI = 300
LINE_WIDTH = 1.5
GRID_ENABLED = False
TRANSPARENT_BACKGROUND = False

RC_PARAMS = {
    "font.family": FONT_FAMILY,
    "font.size": FONT_SIZE,
    "axes.titlesize": TITLE_SIZE,
    "axes.titleweight": TITLE_WEIGHT,
    "axes.labelsize": AXIS_LABEL_SIZE,
    "xtick.labelsize": TICK_LABEL_SIZE,
    "ytick.labelsize": TICK_LABEL_SIZE,
    "legend.fontsize": LEGEND_SIZE,
    "figure.figsize": FIGURE_SIZE,
    "figure.dpi": FIGURE_DPI,
    "savefig.dpi": SAVE_DPI,
    "lines.linewidth": LINE_WIDTH,
    "axes.grid": GRID_ENABLED,
    "figure.constrained_layout.use": True,
    "savefig.transparent": TRANSPARENT_BACKGROUND,
    "svg.fonttype": "none",
}

# Heatmap. Farverne viser succesrate i procent.
COLORMAP = "RdYlGn"
VMIN = 0
VMAX = 100
COLORBAR_ENABLED = True
COLORBAR_LABEL = "Succesrate [%]"
COLORBAR_TICKS = (0, 20, 40, 60, 80, 100)
COLORBAR_PAD = 0.035
COLORBAR_SHRINK = 0.88
COLORBAR_FRACTION = 0.06

# Celler og tal.
ANNOTATE_CELLS = True
ANNOTATION_FORMAT = "fraction"  # "fraction", "percent" eller "both"
ANNOTATION_SIZE = 12
ANNOTATION_WEIGHT = "medium"
CELL_GRID = True
CELL_GRID_COLOR = "white"
CELL_GRID_WIDTH = 0.8
CELL_GRID_ALPHA = 0.7
INTERPOLATION = "nearest"
ASPECT = "equal"
ORIGIN = "upper"  # Foerste raekke fra tabellen vises oeverst.

# De fysiske akser er ikke angivet i testdata; erstat disse med de rigtige.
X_LABEL = "Column"
Y_LABEL = "Row"
X_TICKS = (1, 2, 3, 4, 5, 6)
Y_TICKS = (1, 2, 3, 4, 5, 6)
X_TICK_ROTATION = 0
Y_TICK_ROTATION = 0
TITLE_WITHOUT_NOISE = "Without motor noise – Hann-window"
TITLE_WITH_NOISE = "With motor noise – Hann-window"
SHOW_TITLE = True
SHOW_TOTAL_RATE = True
TITLE_PAD = 12
FILENAME_WITHOUT_NOISE = "without_noise"
FILENAME_WITH_NOISE = "with_noise"
