"""Generer sammenlignelige heatmaps for DTMF-test med og uden stoej."""
import argparse
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator

import config as cfg
from data import WITHOUT_NOISE, WITH_NOISE, TRIALS_PER_CELL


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

    ax.set_xticks(np.arange(cols), labels=cfg.X_TICKS,
                  rotation=cfg.X_TICK_ROTATION)
    ax.set_yticks(np.arange(rows), labels=cfg.Y_TICKS,
                  rotation=cfg.Y_TICK_ROTATION)
    ax.set_xlabel(cfg.X_LABEL)
    ax.set_ylabel(cfg.Y_LABEL)
    if cfg.SHOW_TITLE:
        full_title = title
        if cfg.SHOW_TOTAL_RATE:
            full_title += f"\nSamlet: {total_correct}/{total_trials} ({total_rate:.1f} %)"
        ax.set_title(full_title, pad=cfg.TITLE_PAD)

    if cfg.CELL_GRID:
        ax.xaxis.set_minor_locator(FixedLocator(np.arange(cols + 1) - 0.5))
        ax.yaxis.set_minor_locator(FixedLocator(np.arange(rows + 1) - 0.5))
        ax.grid(which="minor", color=cfg.CELL_GRID_COLOR,
                linewidth=cfg.CELL_GRID_WIDTH, alpha=cfg.CELL_GRID_ALPHA)
        ax.tick_params(which="minor", bottom=False, left=False)

    if cfg.ANNOTATE_CELLS:
        for (row, col), correct in np.ndenumerate(data):
            percent = percentages[row, col]
            ax.text(col, row, cell_label(correct, percent),
                    ha="center", va="center",
                    fontsize=cfg.ANNOTATION_SIZE,
                    fontweight=cfg.ANNOTATION_WEIGHT,
                    color=contrasting_text_color(im.cmap(im.norm(percent))))

    if cfg.COLORBAR_ENABLED:
        colorbar = fig.colorbar(im, ax=ax, ticks=cfg.COLORBAR_TICKS,
                                pad=cfg.COLORBAR_PAD,
                                shrink=cfg.COLORBAR_SHRINK,
                                fraction=cfg.COLORBAR_FRACTION)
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
