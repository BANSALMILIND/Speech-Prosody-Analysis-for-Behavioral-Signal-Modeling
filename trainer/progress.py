import json
import os

PROGRESS_FILE = "media/user_progress.json"


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {"scores": []}


def update_progress(score):
    data = load_progress()
    data["scores"].append(score)

    os.makedirs("media", exist_ok=True)

    with open(PROGRESS_FILE, "w") as f:
        json.dump(data, f)


def get_trend():
    data = load_progress()
    scores = data["scores"]

    if len(scores) < 2:
        return "Not enough data"

    if scores[-1] > scores[-2]:
        return "Improving"
    elif scores[-1] < scores[-2]:
        return "Declining"
    else:
        return "Stable"

def get_level():
    data = load_progress()
    scores = data["scores"]

    if len(scores) < 3:
        return 1

    avg = sum(scores[-3:]) / 3

    if avg > 60:
        return 3
    elif avg > 35:
        return 2
    else:
        return 1

