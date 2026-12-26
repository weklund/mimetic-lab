"""Public C3c design. Only the five available curves appear in this package's observer."""

from itertools import product

import numpy as np

LABELS = ("U", "W", "R", "V", "T")
ARMS = ("fixed", "rolling")
VIEWS = ("votes", "reports")
BUDGETS = (24, 48, 96)
DOSES = np.tile(np.repeat(np.arange(1, 5), 6), 4)
SIDES = np.tile(np.repeat([1, -1], 3), 16)
PATHS = np.array(list(product((1, -1, 0), repeat=4)))
BITS = np.unpackbits(np.arange(256, dtype=np.uint8)[:, None], axis=1)
CAL = 4095
UNKNOWN = len(LABELS)
REJECTED = UNKNOWN + 1
