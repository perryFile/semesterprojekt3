"""Antal korrekte detektioner for hver celle i de to forsøg."""
import numpy as np

TRIALS_PER_CELL = 12

WITHOUT_NOISE = np.array([
    [9,  8,  6, 12, 11,  9],
    [12, 12, 11, 12, 11, 12],
    [9, 12, 12, 12, 12, 11],
    [11, 12, 12, 12, 12, 12],
    [12, 12, 11, 12, 12, 12],
    [8, 11,  9, 12, 12, 12],
], dtype=int)

WITH_NOISE = np.array([
    [10,  6,  4,  9,  7,  6],
    [8,  10,  9,  7,  8, 10],
    [6,   9, 12, 11, 10, 10],
    [9,   8, 12,  9, 10, 11],
    [7,  12, 11, 12,  9, 11],
    [7,   9, 10, 11,  9, 10],
], dtype=int)
