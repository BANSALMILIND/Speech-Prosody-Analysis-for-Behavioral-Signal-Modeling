import librosa
import numpy as np


# ---------- SPEECH SPEED (CALIBRATED) ----------
def speech_speed(audio_path, expected_words=5):
    y, sr = librosa.load(audio_path, sr=None)

    # Remove silence
    y, _ = librosa.effects.trim(y, top_db=20)
    duration = librosa.get_duration(y=y, sr=sr)

    if duration <= 0:
        return 0.0

    # Words per second
    wps = expected_words / duration

    # 🔥 CALIBRATED SCORING (0–100)
    if wps < 1.2:
        score = 30        # too slow
    elif wps < 2.0:
        score = 60        # slightly slow
    elif wps < 3.0:
        score = 85        # good
    elif wps < 3.8:
        score = 75        # slightly fast
    else:
        score = 50        # too fast

    return float(score)


# ---------- PRONUNCIATION SCORE (STABLE VERSION) ----------
def is_speech_present(audio_path):
    y, sr = librosa.load(audio_path, sr=None)

    # Remove silence
    y_trim, _ = librosa.effects.trim(y, top_db=20)

    # Energy check
    energy = np.mean(np.abs(y_trim))

    # Threshold (tuneable)
    if energy < 0.01:
        return False

    # Duration check
    duration = librosa.get_duration(y=y_trim, sr=sr)

    if duration < 0.5:  # too short
        return False

    return True

def pronunciation_score(audio_path, decay=120):
    """
    Scores pronunciation based on MFCC stability
    (lower instability = better pronunciation)
    """

    try:
        y, sr = librosa.load(audio_path, sr=None)
    except:
        return 0.0

    y, _ = librosa.effects.trim(y, top_db=20)

    if len(y) == 0:
        return 0.0

    # MFCCs
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

    # Frame-to-frame variation (instability)
    delta = np.diff(mfcc, axis=1)

    if delta.shape[1] == 0:
        return 0.0

    instability = np.mean(np.linalg.norm(delta, axis=0))

    # 🔥 NORMALIZE instability (important fix)
    instability = instability / (np.max(np.abs(mfcc)) + 1e-6)

    # 🔥 SMOOTH SCORING
    score = 100 * np.exp(-instability / (decay * 0.5))

    # Clamp score
    score = max(0, min(100, score))

    return round(float(score), 2)