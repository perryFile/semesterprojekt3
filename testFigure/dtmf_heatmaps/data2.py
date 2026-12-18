"""Antal korrekte detektioner for hver celle med Hann-vindue."""
import numpy as np

TRIALS_PER_CELL = 12

WITHOUT_NOISE = np.array([
    [11, 9, 10, 11, 12, 12],
    [12, 12, 12, 12, 12, 12],
    [12, 11, 12, 12, 12, 12],
    [12, 10, 12, 11, 12, 12],
    [12, 12, 12, 12, 12, 12],
    [11, 12, 12, 12, 12, 12],
], dtype=int)

WITH_NOISE = np.array([
    [10, 11, 8, 8, 12, 11],
    [10, 10, 12, 12, 12, 11],
    [11, 12, 12, 12, 12, 12],
    [10, 12, 12, 11, 11, 10],
    [12, 11, 12, 12, 12, 12],
    [12, 12, 12, 12, 12, 12],
], dtype=int)