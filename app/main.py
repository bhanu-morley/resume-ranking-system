"""
Main Evaluation Pipeline
------------------------
Combines:
1. Text preprocessing
2. Semantic similarity
3. LLM evaluation
4. Weighted scoring
"""


from app.core.nlp_pipeline import preprocess
from app.core.scorer import semantic_similarity
from app.core.llm_evaluator import llm_evaluate
from app.core.ranker import final_score



def evaluate_resume(resume_text: str, jd_text: str, experience_level: str = None):
    """
    Evaluates a single resume against a Job Description.
    """

    # Step 1: Clean text for semantic comparison
    jd_clean = preprocess(jd_text)
    resume_clean = preprocess(resume_text)

    # Step 2: Compute semantic similarity score (0-1)
    semantic = semantic_similarity(resume_clean, jd_clean)

    # Step 3: Get structured LLM evaluation (0-10) scale
    llm_scores = llm_evaluate(resume_text, jd_text, experience_level)

    # Step 4: Combine scores using weighted formula
    score = final_score(llm_scores, semantic)

    return {
        "final_score": score,
        "semantic_similarity": semantic,
        "llm_scores": llm_scores
    }
    

def rank_resumes(resume_texts: list[str], jd: str, experience_level: str):
    """
    Rank Multiple Resumes Against a Single Job Description
    =======================================================

    Purpose:
    --------
    Evaluates a list of resumes and ranks them from highest to lowest
    based on final computed score.

    This function is used when:
    - Bulk screening candidates
    - Shortlisting top applicants
    - Creating ranked candidate lists for recruiters
    """


    # This will store evaluation result of each resume
    results = []

    # We clean the JD only once instead of inside the loop
    # because JD remains same for all resumes.
    jd_clean = preprocess(jd)


    # 1. Iterate through each resume
    for resume in resume_texts:

        # Preprocess
        resume_clean = preprocess(resume)

        # Compute semantic similarity
        semantic = semantic_similarity(resume_clean, jd_clean)

        # Perform LLM evaluation
        llm_scores = llm_evaluate(resume, jd, experience_level)

        # Compute final weighted score
        score = final_score(llm_scores, semantic)

        # Store results
        results.append({
            "final_score": score,
            "semantic_similarity": semantic,
            "llm_scores": llm_scores
        })


    # Sort results by final_score (descending order)
    # Highest scoring candidates appear first
    return sorted(results, key=lambda x: x["final_score"], reverse=True)