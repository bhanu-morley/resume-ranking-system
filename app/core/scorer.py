"""
Semantic Similarity Scorer
--------------------------
Uses SentenceTransformer to compute cosine similarity
between resume and JD.
"""

# BERT Model Warning suppress
from transformers import logging as hf_logging
hf_logging.set_verbosity_error()

from sentence_transformers import SentenceTransformer, util

# Load embedding model once (global load for performance)
model = SentenceTransformer("all-MiniLM-L6-v2")

def semantic_similarity(resume: str, jd: str) -> float:
    """
    Returns cosine similarity score between 0 and 1.
    """

    # Convert text to embeddings
    resume_embedding = model.encode(resume, convert_to_tensor=True)
    jd_embedding = model.encode(jd, convert_to_tensor=True)

    # Compute cosine similarity
    score = util.cos_sim(resume_embedding, jd_embedding)

    # Convert tensor to float
    return float(score[0][0])


