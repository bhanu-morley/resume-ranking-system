"""
Application Form Controller (for gradio_app.py)
===========================

Purpose:
--------
Handles form submission from Gradio UI.

Pipeline:
---------
1. Validate user input
2. Convert academic fields to numeric
3. Extract resume text
4. Fetch Job Description from DB
5. Call application service
6. Return result to UI

This file acts as the controller layer between:
UI -> Service -> Database
"""


# Required Imports
import re
import gradio as gr
from form.service import submit_application
from form.db import jd_collection
from app.core.resume_parser import extract_resume_text


# 1. MAIN FORM HANDLER
def handle_submit(
    full_name, email, mobile, gender,
    experience, role,
    tenth_percent, twelfth_percent, btech_cgpa,
    passing_year, resume
):

    """
    Main handler triggered when user submits application form.

    Validates input -> Extracts resume -> Evaluates -> Saves to DB
    """


    if not full_name.strip():
        gr.Warning("Full Name is required.")
        return ""

    if not email.strip():
        gr.Warning("Email is required.")
        return ""

    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        gr.Warning("Enter a valid email address.")
        return ""

    if not mobile.isdigit() or len(mobile) != 10:
        gr.Warning("Enter a valid 10-digit mobile number.")
        return ""

    if not gender:
        gr.Warning("Please select your gender.")
        return ""

    if not experience:
        gr.Warning("Please select your experience level.")
        return ""

    if not role:
        gr.Warning("Please select a role.")
        return ""

    if not tenth_percent.strip():
        gr.Warning("10th Percentage is required.")
        return ""

    if not twelfth_percent.strip():
        gr.Warning("12th / Intermediate Percentage is required.")
        return ""

    if not btech_cgpa.strip():
        gr.Warning("B.Tech CGPA is required.")
        return ""

    if not passing_year:
        gr.Warning("Please select graduation year.")
        return ""

    if not resume:
        gr.Warning("Please upload your resume.")
        return ""

    # NUMERIC VALIDATION
    try:
        tenth_percent = float(tenth_percent)
        twelfth_percent = float(twelfth_percent)
        btech_cgpa = float(btech_cgpa)
    except:
        gr.Warning("Academic percentages/CGPA must be numeric.")
        return ""


    # DATABASE SAVE
    try:
        if isinstance(resume, dict):
            resume_path = resume.get("name")
        else:
            resume_path = resume

        resume_text = extract_resume_text(resume_path)

        # FETCH JOB DESCRIPTION FROM DATABASE

        jd_doc = jd_collection.find_one({"role": role})
        
        if not jd_doc:
            gr.Warning("Job Description not found for selected role.")
            return ""

        jd_text = jd_doc["description"]

        # CALL SERVICE LAYER (Evaluation + Save)
        confirmation_message = submit_application(
            full_name,
            email,
            mobile,
            gender,
            experience,
            role,
            tenth_percent,
            twelfth_percent,
            btech_cgpa,
            passing_year,
            resume_text,
            jd_text
        )

    except ValueError as ve:
        gr.Warning(str(ve))
        return ""

    except Exception as e:
        print(f"Database error: {str(e)}")
        gr.Warning("Something went wrong while processing application.")
        return ""


    # SUCCESS RESPONSE
    # gr.Success("Application submitted successfully")
    print("Application submitted successfully.")


    return str(confirmation_message)