import numpy as np

def compute_trend(scores, window=3):
    if len(scores) < window:
        return 0
    recent = scores[-window:]
    return np.mean(np.diff(recent))


def adaptive_decay(level, trend):
    base = {
        "Beginner": 140,
        "Intermediate": 100,
        "Advanced": 70
    }[level]

    # If improving → stricter
    if trend > 0:
        return max(base - 15, 50)

    # If degrading → lenient
    if trend < 0:
        return base + 15

    return base
