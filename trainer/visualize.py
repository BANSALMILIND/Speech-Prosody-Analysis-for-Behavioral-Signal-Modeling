import matplotlib
matplotlib.use("Agg")

import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np
import os


def plot_energy(audio_path):
    y, sr = librosa.load(audio_path, sr=None)
    energy = librosa.feature.rms(y=y)[0]

    out_path = "media/plots/energy.png"
    os.makedirs("media/plots", exist_ok=True)

    plt.figure(figsize=(10, 3))
    plt.plot(energy)
    plt.title("Speech Energy & Pauses")
    plt.xlabel("Frames")
    plt.ylabel("Energy")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

    return "plots/energy.png"


def plot_pronunciation(audio_path):
    y, sr = librosa.load(audio_path, sr=None)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    stability = np.mean(np.abs(np.diff(mfcc, axis=1)), axis=0)

    out_path = "media/plots/pron.png"
    os.makedirs("media/plots", exist_ok=True)

    plt.figure(figsize=(10, 3))
    plt.plot(stability)
    plt.title("Pronunciation Stability")
    plt.xlabel("Frames")
    plt.ylabel("Variation")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

    return "plots/pron.png"
