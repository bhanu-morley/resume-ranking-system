"""
Application Submission Service
------------------------------
Handles:
- Duplicate checks
- Resume evaluation
- Shortlisting decision
- Database storage
"""


from .db import applications_collection
from app.main import evaluate_resume
from datetime import datetime
from zoneinfo import ZoneInfo


def submit_application(
    full_name, email, mobile, gender,
    experience_level, role,
    tenth_percent, twelfth_percent, btech_cgpa,
    passing_year, resume_text, jd_text
):

    # ---------------------------
    # 1. Duplicate Check
    # ---------------------------

    existing = applications_collection.find_one({
        "$or": [
            {"email": email},
            {"mobile": mobile}
        ]
    })

    if existing:
        raise ValueError("An application already exists for this email or mobile.")



    # ---------------------------
    # 2. Evaluate Resume
    # ---------------------------

    evaluation = evaluate_resume(resume_text, jd_text, experience_level)

    final_score = evaluation["final_score"]

    
    
    # ---------------------------
    # 3. Reject if below threshold
    # ---------------------------

    if final_score < 7:
        # raise ValueError("Your resume score is below 7. Application rejected.")
        return f"""
            REJECTED
            Final Score: {final_score}

            Your resume score is below the required threshold.
        """

    
    
    # ---------------------------
    # 4. Store in Database
    # ---------------------------

    utc_now = datetime.utcnow()

    ist_now = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S")

    applicant = {
        "full_name": full_name,
        "email": email,
        "mobile": mobile,
        "gender": gender,
        "experience_level": experience_level,
        "role": role,
        "academics": {
            "tenth_percent": tenth_percent,
            "twelfth_percent": twelfth_percent,
            "btech_cgpa": btech_cgpa,
            "passing_year": passing_year,
        },
        "resume_text": resume_text,
        "evaluation": evaluation,
        "shortlisted": final_score >= 7,  # Only >=7 allowed
        "applied_at": ist_now
    }

    applications_collection.insert_one(applicant)

    return f"""
        SHORTLISTED
        Final Score: {final_score}

        Application saved successfully.
    """