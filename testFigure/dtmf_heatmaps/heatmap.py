"""Generer sammenlignelige heatmaps for DTMF-test med og uden stoej."""
import argparse
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, DrawingArea
from matplotlib.patches import Rectangle
from matplotlib.text import Text
from matplotlib.ticker import FixedLocator

import config as cfg
from data2 import WITHOUT_NOISE, WITH_NOISE, TRIALS_PER_CELL


def cell_label(correct, percent):
    fraction = f"{correct}/{TRIALS_PER_CELL}"
    percentage = f"{percent:.1f}%"
    if cfg.ANNOTATION_FORMAT == "fraction":
        return fraction
    if cfg.ANNOTATION_FORMAT == "percent":
        return percentage
    if cfg.ANNOTATION_FORMAT == "both":
        return f"{fraction}\n{percentage}"
    raise ValueError("Ukendt ANNOTATION_FORMAT")


def contrasting_text_color(rgba):
    """Vaelg sort eller hvid tekst efter cellens relative luminans."""
    rgb = np.asarray(rgba[:3])
    linear_rgb = np.where(rgb <= 0.04045, rgb / 12.92,
                          ((rgb + 0.055) / 1.055) ** 2.4)
    luminance = np.dot(linear_rgb, [0.2126, 0.7152, 0.0722])
    return "black" if luminance > 0.179 else "white"


def draw_speaker(ax, rows):
    """Vis 1 m fra højttalerboksen til midten af gitterets nederste kant."""
    front_y = -1 / rows
    font_size = cfg.TICK_LABEL_SIZE
    width, height = 5.7 * font_size, 2.3 * font_size
    box = DrawingArea(width, height)
    box.add_artist(Rectangle((0, 0), width, height, facecolor="#D9D9D9",
                             edgecolor="#555555", linewidth=1))
    box.add_artist(Text(width / 2, height / 2, "Speakers", ha="center", va="center",
                        fontsize=font_size, fontweight="bold"))
    ax.add_artist(AnnotationBbox(
        box, (0.5, front_y), xycoords="axes fraction", box_alignment=(0.5, 1),
        frameon=False, pad=0, annotation_clip=False,
    ))
    ax.annotate(
        "", xy=(0.5, 0), xytext=(0.5, front_y), xycoords="axes fraction",
        annotation_clip=False,
        arrowprops=dict(arrowstyle="<|-|>,head_length=0.55,head_width=0.25",
                        mutation_scale=15, linewidth=2, color="black", shrinkA=0, shrinkB=0),
    )
    ax.annotate("1 m", xy=(0.5, front_y / 2), xycoords="axes fraction",
                xytext=(-8, 0), textcoords="offset points", ha="right", va="center",
                fontsize=font_size, annotation_clip=False)


def plot_heatmap(data, title, filename):
    """Opret, gem og returner en figur med en faelles procentskala."""
    data = np.asarray(data)
    if data.ndim != 2 or data.size == 0:
        raise ValueError("Testdata skal vaere en ikke-tom 2D-matrix.")
    if TRIALS_PER_CELL <= 0 or np.any(data < 0) or np.any(data > TRIALS_PER_CELL):
        raise ValueError("Ugyldigt antal korrekte detektioner.")
    rows, cols = data.shape
    if len(cfg.X_TICKS) != cols or len(cfg.Y_TICKS) != rows:
        raise ValueError("Antal akse-labels skal matche testdata.")

    percentages = 100.0 * data / TRIALS_PER_CELL
    total_correct = int(data.sum())
    total_trials = data.size * TRIALS_PER_CELL
    total_rate = 100.0 * total_correct / total_trials

    fig, ax = plt.subplots()
    im = ax.imshow(percentages, cmap=cfg.COLORMAP,
                   vmin=cfg.VMIN, vmax=cfg.VMAX,
                   interpolation=cfg.INTERPOLATION,
                   aspect=cfg.ASPECT, origin=cfg.ORIGIN)

    ax.set_xticks(np.arange(cols), labels=[f"{x} m" for x in cfg.X_TICKS],
                  rotation=cfg.X_TICK_ROTATION, fontsize=cfg.RC_PARAMS["xtick.labelsize"]+2)
    ax.set_yticks(np.arange(rows), labels=[f"{y} m" for y in cfg.Y_TICKS],
                  rotation=cfg.Y_TICK_ROTATION, fontsize=cfg.RC_PARAMS["ytick.labelsize"]+2)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.set_xlabel(cfg.X_LABEL)
    ax.set_ylabel(cfg.Y_LABEL)
    if cfg.SHOW_TITLE:
        full_title = title
        if cfg.SHOW_TOTAL_RATE:
            full_title += f"\nTotal: {total_correct}/{total_trials} ({total_rate:.1f} %)"
        ax.set_title(full_title, pad=cfg.TITLE_PAD)

    if cfg.CELL_GRID:
        ax.xaxis.set_minor_locator(FixedLocator(np.arange(cols + 1) - 0.5))
        ax.yaxis.set_minor_locator(FixedLocator(np.arange(rows + 1) - 0.5))
        ax.grid(which="minor", color=cfg.CELL_GRID_COLOR,
                linewidth=cfg.CELL_GRID_WIDTH, alpha=cfg.CELL_GRID_ALPHA)
        ax.tick_params(which="minor", bottom=False, top=False, left=False)

    if cfg.ANNOTATE_CELLS:
        for (row, col), correct in np.ndenumerate(data):
            percent = percentages[row, col]
            ax.text(col, row, cell_label(correct, percent),
                    ha="center", va="center",
                    fontsize=cfg.ANNOTATION_SIZE,
                    fontweight=cfg.ANNOTATION_WEIGHT,
                    color=contrasting_text_color(im.cmap(im.norm(percent))))

    draw_speaker(ax, rows)

    if cfg.COLORBAR_ENABLED:
        bar_height = cfg.COLORBAR_SHRINK
        cax = ax.inset_axes([1 + cfg.COLORBAR_PAD, (1 - bar_height) / 2,
                             cfg.COLORBAR_FRACTION, bar_height])
        colorbar = fig.colorbar(im, cax=cax, ticks=cfg.COLORBAR_TICKS)
        colorbar.set_label(cfg.COLORBAR_LABEL)

    cfg.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for extension in cfg.OUTPUT_FORMATS:
        fig.savefig(cfg.OUTPUT_DIR / f"{filename}.{extension}")
    print(f"{title}: {total_correct}/{total_trials} ({total_rate:.2f} %)")
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-show", action="store_true", help="Gem uden at aabne figurer.")
    args = parser.parse_args()
    plt.rcParams.update(cfg.RC_PARAMS)
    figures = [
        plot_heatmap(WITHOUT_NOISE, cfg.TITLE_WITHOUT_NOISE,
                     cfg.FILENAME_WITHOUT_NOISE),
        plot_heatmap(WITH_NOISE, cfg.TITLE_WITH_NOISE,
                     cfg.FILENAME_WITH_NOISE),
    ]
    if cfg.SHOW_FIGURES and not args.no_show:
        plt.show()
    else:
        for fig in figures:
            plt.close(fig)


if __name__ == "__main__":
    main()
