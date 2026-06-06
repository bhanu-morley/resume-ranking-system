"""
Final Weighted Scoring Logic
----------------------------
Combines:
- LLM category scores (0-10)
- Semantic similarity (0-1)

Weights:
skills         -> 40%
experience     -> 30%
education      -> 15%
certifications -> 5%
semantic       -> 10%
"""



def final_score(llm: dict, semantic: float) -> float:
    score = (
        0.4 * llm["skills"] +
        0.3 * llm["experience"] +
        0.15 * llm["education"] +
        0.05 * llm["certifications"] +
        0.1 * semantic * 10     # scale semantic (0-1 to 0-10)
    )
    return round(score, 3)
