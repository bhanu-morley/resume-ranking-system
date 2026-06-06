"""
NLP Preprocessing Module
=========================

Purpose:
--------
This module prepares text before semantic similarity comparison.

Why Needed?
-----------
SentenceTransformer embeddings work better when:
- Text is normalized
- Stopwords are removed
- Words are lemmatized
- Punctuation is removed

This reduces noise and improves similarity accuracy.

Used In:
--------
main.py - semantic_similarity()
"""


# Import spaCy NLP library
import spacy

# ----------------------------------------------------------
# 1. Load spaCy English Model (loaded once globally)
# ----------------------------------------------------------
# This loads:
# - Tokenizer
# - Lemmatizer
# - Stopword list
# - POS tagger
#
# IMPORTANT:
# Run this once if not installed:
# python -m spacy download en_core_web_sm

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise OSError(
        "spaCy model not found. Run:\n"
        "python -m spacy download en_core_web_sm"
    )

# ----------------------------------------------------------
# 2. Text Preprocessing Function
# ----------------------------------------------------------

def preprocess(text: str) -> str:
    """
    Cleans and normalizes text before embedding comparison.

    Steps:
    ------
    1. Lowercase text (normalize case)
    2. Tokenize using spaCy
    3. Remove stopwords (e.g., 'the', 'is', 'and')
    4. Remove punctuation
    5. Lemmatize words (running - run)
    6. Join cleaned tokens back into string

    Parameters:
    ----------
    text : Raw input string (resume or JD)

    Returns:
    -------
    Cleaned string ready for embedding
    """

    # Safety check - avoid crashing on empty input
    if not text or not isinstance(text, str):
        return ""

    # Convert text to lowercase for uniform comparison
    text = text.lower()

    # Process text through spaCy pipeline
    doc = nlp(text)

    # Extract cleaned tokens
    tokens = []

    for token in doc:
        # Skip:
        # - Stopwords (the, is, at, etc.)
        # - Punctuation
        # - Spaces
        if token.is_stop:
            continue

        if token.is_punct:
            continue

        if token.is_space:
            continue

        # Use lemma (base form of word)
        lemma = token.lemma_.strip()

        if lemma:
            tokens.append(lemma)

    # Join tokens back into cleaned string
    cleaned_text = " ".join(tokens)

    return cleaned_text