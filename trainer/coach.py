def fuzzy_coach(speed, pronunciation):
    """
    speed: "Too Slow" | "Good Speed" | "Too Fast"
    pronunciation: 0–100
    """

    if pronunciation < 40:
        return {
            "level": "Beginner",
            "message": "Your pronunciation needs work. Speak slowly and clearly. You're doing fine — focus on clarity."
        }

    if speed == "Too Slow" and pronunciation >= 60:
        return {
            "level": "Intermediate",
            "message": "Your pronunciation is good! Try speaking a bit faster without losing clarity."
        }

    if speed == "Too Fast" and pronunciation < 60:
        return {
            "level": "Intermediate",
            "message": "Slow down slightly. Focus on forming each word clearly."
        }

    return {
        "level": "Advanced",
        "message": "Great job! Your speed and pronunciation are well balanced."
    }
