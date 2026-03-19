SENTENCES = {
    "Beginner": [
        "The cat sat on the mat",
        "I like apples"
    ],
    "Intermediate": [
        "The quick brown fox jumps over the lazy dog",
        "She sells seashells by the seashore"
    ],
    "Advanced": [
        "Artificial intelligence is transforming modern education",
        "Speech perception varies across acoustic environments"
    ]
}

def get_sentence(level):
    import random
    return random.choice(SENTENCES[level])
