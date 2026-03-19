from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import os
import json
import numpy as np
import librosa
from django.conf import settings

from scipy.spatial.distance import euclidean
from fastdtw import fastdtw

from .coach import fuzzy_coach
from .progress import load_progress
from .visualize import plot_energy, plot_pronunciation
from .metrics import speech_speed
from .explain import explain_result
from .metrics import speech_speed, pronunciation_score, is_speech_present


# ==============================
# CONFIG
# ==============================
PROGRESS_FILE = "media/user_progress.json"


# ==============================
# HOME VIEW
# ==============================
def home(request):
    progress = load_progress()
    scores = progress.get("scores", [])

    if len(scores) < 3:
        level = "Beginner"
    else:
        avg = sum(scores[-3:]) / 3
        if avg > 60:
            level = "Advanced"
        elif avg > 35:
            level = "Intermediate"
        else:
            level = "Beginner"

    sentence = get_sentence_for_level(level)

    return render(request, "trainer/home.html", {
        "sentence": sentence,
        "level": level
    })


# ==============================
# UPLOAD AUDIO
# ==============================
@csrf_exempt
def upload_audio(request):
    if request.method == 'POST':
        audio_file = request.FILES.get('audio')
        sentence = request.POST.get("sentence", "").strip()

        if not audio_file or not sentence:
            return JsonResponse({"error": "Missing audio or sentence"}, status=400)

        # Save audio
        os.makedirs("media", exist_ok=True)
        save_path = os.path.join("media", "user_audio.wav")

        with open(save_path, 'wb+') as f:
            for chunk in audio_file.chunks():
                f.write(chunk)

        # -----------------------------
        # STEP 1: base level
        # -----------------------------
        progress = load_progress()
        scores = progress.get("scores", [])

        if len(scores) < 3:
            base_level = "Beginner"
        else:
            avg = sum(scores[-3:]) / 3
            if avg > 60:
                base_level = "Advanced"
            elif avg > 35:
                base_level = "Intermediate"
            else:
                base_level = "Beginner"

        # -----------------------------
        # STEP 2: decay
        # -----------------------------
        decay = get_decay_constant(base_level)

        # -----------------------------
        # STEP 3: speech detection (FIXED)
        # -----------------------------
        if not is_speech_present(save_path):
            return JsonResponse({
                "status": "no_speech",
                "message": "No speech detected. Please speak clearly."
            })

        # -----------------------------
        # STEP 4: metrics
        # -----------------------------
        expected_words = len(sentence.split())
        speed = speech_speed(save_path, expected_words)
        pron_score = pronunciation_score(save_path, decay)

        # -----------------------------
        # STEP 5: combined score
        # -----------------------------
        final_score = (0.7 * pron_score) + (0.3 * speed)

        # -----------------------------
        # STEP 6: level
        # -----------------------------
        level = evaluate_level(final_score)

        # -----------------------------
        # STEP 7: update progress
        # -----------------------------
        update_progress(final_score)

        # -----------------------------
        # STEP 8: feedback
        # -----------------------------
        coach_feedback = fuzzy_coach(speed, pron_score)

        # -----------------------------
        # STEP 9: plots
        # -----------------------------
        energy_plot = plot_energy(save_path)
        pron_plot = plot_pronunciation(save_path)

        return JsonResponse({
            "status": "success",
            "speed": round(speed, 2),
            "pronunciation": pron_score,
            "final_score": round(final_score, 2),
            "level": level,
            "energy_plot": energy_plot,
            "pron_plot": pron_plot,
            "explanation": explain_result(speed, pron_score, level),
            "feedback": coach_feedback["message"]
        })


# ==============================
# PRONUNCIATION SCORE (FIXED)
# ==============================
def pronunciation_score(audio_path, decay=120):
    ref_path = os.path.join("media", "reference.wav")

    # Safety check
    if not os.path.exists(ref_path):
        return 0

    try:
        y_ref, sr_ref = librosa.load(ref_path, sr=None)
        y_usr, sr_usr = librosa.load(audio_path, sr=None)
    except:
        return 0

    # Trim silence
    y_ref, _ = librosa.effects.trim(y_ref, top_db=20)
    y_usr, _ = librosa.effects.trim(y_usr, top_db=20)

    # If audio empty
    if len(y_usr) == 0 or len(y_ref) == 0:
        return 0

    # MFCC
    mfcc_ref = librosa.feature.mfcc(y=y_ref, sr=sr_ref, n_mfcc=13)
    mfcc_usr = librosa.feature.mfcc(y=y_usr, sr=sr_usr, n_mfcc=13)

    # DTW alignment
    distance, _ = fastdtw(mfcc_ref.T, mfcc_usr.T, dist=euclidean)

    # Normalize
    norm_dist = distance / max(len(mfcc_ref.T), len(mfcc_usr.T))

    # Score
    score = 100 * np.exp(-norm_dist / decay)

    return round(score, 2)


# ==============================
# HELPERS
# ==============================
def update_progress(score):
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            data = json.load(f)
    else:
        data = {"scores": []}

    data["scores"].append(score)

    with open(PROGRESS_FILE, "w") as f:
        json.dump(data, f)


def evaluate_level(score):
    if score < 40:
        return "Beginner"
    elif score < 70:
        return "Intermediate"
    else:
        return "Advanced"


def get_decay_constant(level):
    if level == "Beginner":
        return 140
    elif level == "Intermediate":
        return 100
    else:
        return 70


def get_sentence_for_level(level):
    if level == "Beginner":
        return "Cat sat on the mat"
    elif level == "Intermediate":
        return "The quick brown fox jumps over the lazy dog"
    else:
        return "Artificial intelligence is transforming the future of human communication"