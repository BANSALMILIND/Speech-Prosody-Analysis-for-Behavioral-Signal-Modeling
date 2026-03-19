def explain_result(speed, pronunciation, level):
    reasons = []

    # Speed explanation (words/sec)
    if speed < 1.5:
        reasons.append("Your speaking speed was slow; try maintaining a smoother flow.")
    elif speed > 3.5:
        reasons.append("Your speaking speed was fast; slow down slightly for clarity.")
    else:
        reasons.append("Your speaking speed was well balanced.")

    # Pronunciation explanation (0–100 scale)
    if pronunciation < 35:
        reasons.append("Pronunciation clarity is weak; focus on correct articulation.")
    elif pronunciation < 65:
        reasons.append("Pronunciation is understandable but inconsistent.")
    else:
        reasons.append("Pronunciation is clear and stable.")

    reasons.append(f"Overall performance classified as {level} level.")

    return reasons
