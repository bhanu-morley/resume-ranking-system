"""
LLM Evaluation Module
=====================

Purpose:
--------
This module handles structured evaluation of resumes using
Google Gemini LLM.

Pipeline:
---------
1. Build structured evaluation prompt
2. Send prompt to Gemini
3. Extract JSON safely from response
4. Sanitize numeric values
5. Return structured evaluation dictionary

Output Format:
--------------
{
  "skills": int (0-10),
  "experience": int (0-10),
  "education": int (0-10),
  "certifications": int (0-10),
  "summary": str
}
"""


# Standard library imports
import json
import re

# Import shared Gemini key rotation manager
from app.core.gemini_manager import gemini_manager


# ==========================================================
# 1. PROMPT BUILDER
# ==========================================================

def build_prompt(resume: str, jd: str, experience_level: str = None) -> str:
    """
    Builds a strict, bias-safe evaluation prompt for Gemini.

    Parameters:
    -----------
    resume : Full resume text
    jd : Full job description text
    experience_level : "Fresher" or "Experienced" (optional)

    Returns:
    --------
    Structured evaluation prompt string
    """

    # Limit token usage to avoid hitting model limits
    resume = resume[:2200]      # Resume truncated safely
    jd = jd[:1200]              # JD truncated safely

    # Context adjustment based on experience level
    experience_context = ""

    if experience_level == "Fresher":
        experience_context = """
            Candidate is a Fresher.
            Evaluate potential, academic projects, internships,
            transferable skills, and learning ability more generously.
            Lower weight on years of experience.
        """

    elif experience_level == "Experienced":
        experience_context = """
            Candidate is Experienced.
            Evaluate depth of work impact, real-world contributions,
            leadership, production exposure, and measurable results.
        """

    else:
        experience_context = ""

    # Final structured prompt
    return f"""
        You are a senior technical recruiter evaluating candidates for hiring.

        {experience_context}

        IMPORTANT:
        Return valid JSON only.
        No markdown.
        No explanation.
        If you cannot evaluate, still return JSON with zeros.



        STRICT RULES:
        - Evaluate ONLY based on professional relevance to the job description.
        - Do NOT infer gender, ethnicity, age, or personal background.
        - Ignore writing style and formatting quality.
        - Focus on skill alignment, experience depth, domain relevance, and certifications.
        - Consider transferable skills logically.
        - Be consistent and objective.
        - Avoid bias.

        Scoring Guidelines (0-10 scale):
        - skills: Technical skill alignment and semantic similarity to JD.
        - experience: Relevant hands-on experience and impact.
        - education: Relevance and level of formal education.
        - certifications: Relevant professional certifications.

        Return ONLY valid JSON.
        No markdown.
        No explanation outside JSON.
        No trailing commas.

        Output EXACT format:

        {{
        "skills": 0,
        "experience": 0,
        "education": 0,
        "certifications": 0,
        "summary": "Neutral 70 word evaluation explaining reasoning briefly."
        }}

        Resume:
        {resume}

        Job Description:
        {jd}
    """



# ==========================================================
# 2. SAFE JSON EXTRACTION
# ==========================================================

def extract_json(text: str):
    """
    Extracts valid JSON object from LLM response.

    Handles:
    - Markdown wrappers
    - Extra explanations
    - Trailing commas
    """

    if not text:
        raise ValueError("Empty response from model")
    
    # Remove markdown code blocks if present
    text = text.replace("```json", "").replace("```", "").strip()

    # Find first JSON object in response
    match = re.search(r"\{[\s\S]*\}", text)

    if not match:
        raise ValueError(f"No JSON found in:\n{text}")

    json_text = match.group()

    # Remove trailing commas before closing braces
    json_text = re.sub(r",\s*}", "}", json_text)

    # Convert to Python dictionary
    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON structure:\n{json_text}")



# ==========================================================
# 3. SANITIZATION & SAFETY CHECK
# ==========================================================

def sanitize_result(result):
    """
    Ensures:
    - All required keys exist
    - Scores are integers
    - Scores are within 0-10 range
    """

    keys = ["skills", "experience", "education", "certifications", "summary"]

    # Ensure all keys exist
    for key in keys:
        if key not in result:
            result[key] = 0 if key != "summary" else "Evaluation unavailable."

    # Force numeric scores into 0-10 range
    for key in ["skills", "experience", "education", "certifications"]:
        try:
            result[key] = int(float(result[key]))
            result[key] = max(0, min(10, result[key]))
        except:
            result[key] = 0

    return result



# ==========================================================
# 4. MAIN LLM EVALUATION FUNCTION
# ==========================================================

def llm_evaluate(resume: str, jd: str, experience_level: str = None) -> dict:
    """
    Main entry point for LLM evaluation.

    Steps:
    ------
    1. Build evaluation prompt
    2. Rotate through Gemini API keys
    3. Send request
    4. Extract & sanitize JSON
    5. Handle rate limits safely
    """

    # Build structured prompt
    if experience_level:
        prompt = build_prompt(resume, jd, experience_level)
    else:
        prompt = build_prompt(resume, jd)


    # Try each API key once
    for attempt in range(len(gemini_manager.api_keys)):
        try:
            # Get next available Gemini client
            client = gemini_manager.get_next_client()

            # Send request to Gemini model
            response = client.models.generate_content(
            model="models/gemini-2.5-flash",
            contents=prompt
        )

            # Extract text safely
            text = None

            if hasattr(response, "text") and response.text:
                text = response.text
            elif hasattr(response, "candidates") and response.candidates:
                parts = response.candidates[0].content.parts
                if parts and hasattr(parts[0], "text"):
                    text = parts[0].text

            if not text:
                raise ValueError("Gemini returned empty response.")

            # Parse and sanitize result
            result = extract_json(text)
            return sanitize_result(result)


        except Exception as e:
            error_str = str(e) if e else ""

            # If rate limited - mark key in cooldown
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                try:
                    gemini_manager.mark_cooldown(client.api_key, seconds=300)
                except:
                    pass

            print("Gemini failed:", error_str)

    # If all keys fail
    raise Exception("All Gemini API keys failed.")