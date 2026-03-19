import numpy as np

# -------- FUZZY MEMBERSHIP FUNCTIONS -------- #

def low(x, a, b):
    if x <= a: return 1
    if x >= b: return 0
    return (b - x) / (b - a)

def medium(x, a, b, c):
    if x <= a or x >= c: return 0
    if x == b: return 1
    if x < b: return (x - a) / (b - a)
    return (c - x) / (c - b)

def high(x, a, b):
    if x <= a: return 0
    if x >= b: return 1
    return (x - a) / (b - a)


# -------- FUZZY EVALUATION -------- #

def fuzzy_level(speed, pronunciation):
    """
    speed: words per minute (normalized 0–1)
    pronunciation: clarity score (0–100)
    """

    # Normalize
    speed_n = min(speed / 150, 1)      # human speaking range
    pron_n = pronunciation / 100

    # Memberships
    speed_slow = low(speed_n, 0.2, 0.5)
    speed_med  = medium(speed_n, 0.3, 0.5, 0.7)
    speed_fast = high(speed_n, 0.6, 0.9)

    pron_poor  = low(pron_n, 0.3, 0.5)
    pron_ok    = medium(pron_n, 0.4, 0.6, 0.8)
    pron_good  = high(pron_n, 0.7, 0.9)

    # -------- FUZZY RULES -------- #
    beginner = max(
        min(speed_slow, pron_poor),
        min(speed_med, pron_poor)
    )

    intermediate = max(
        min(speed_med, pron_ok),
        min(speed_slow, pron_ok),
        min(speed_fast, pron_ok)
    )

    advanced = max(
        min(speed_med, pron_good),
        min(speed_fast, pron_good)
    )

    # Defuzzification (winner)
    scores = {
        "Beginner": beginner,
        "Intermediate": intermediate,
        "Advanced": advanced
    }

    level = max(scores, key=scores.get)

    return level, round(scores[level], 2)
