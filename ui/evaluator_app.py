"""
Evaluator Dashboard (Recruiter Side)
=====================================

Purpose:
--------
Provides recruiter interface to:
- Evaluate resumes against Job Descriptions
- View structured scoring
- Flag high-quality candidates
- Manage Job Descriptions (CRUD-lite)

Architecture:
-------------
UI -> Evaluation Pipeline -> MongoDB -> GridFS (for resume storage)
"""

import os
import gradio as gr
from gridfs import GridFS
from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.resume_parser import extract_resume_text
from app.main import evaluate_resume
from form.db import jd_collection, evaluations_collection


# Global Runtime Storage
selected_eval = {}
fs = GridFS(evaluations_collection.database)


# DATABASE HELPER FUNCTIONS

def fetch_jd_roles():
    return [jd["role"] for jd in jd_collection.find()]

def get_jd_text(role):
    jd = jd_collection.find_one({"role": role})
    return jd["description"] if jd else ""

def save_jd(role, text):
    """
    Create or update Job Description in database.
    Uses upsert=True -> creates if not exists.
    """

    jd_collection.update_one(
        {"role": role},
        {"$set": {"role": role, "description": text}},
        upsert=True
    )
    roles = fetch_jd_roles()

    return "JD saved successfully.", gr.update(choices=roles), gr.update(choices=roles)


# Load JD roles when app starts.
def load_jd_dropdowns():
    roles = fetch_jd_roles()
    return gr.update(choices=roles), gr.update(choices=roles)



# RESUME EVALUATION FUNCTION
def evaluate(resume, role):
    """
    Evaluates uploaded resume against selected JD.
    Returns structured score outputs to UI.
    """

    if resume is None:
        print("Resume missing...")
        gr.Warning("Please upload a resume.")
        return (
            "",
            "",
            "",
            "",
            "",
            "",
            gr.update(visible=False)
        )
    
    if not role:
        print("JD not selected...")
        gr.Warning("Please select a Job Description.")
        return (
            "",
            "",
            "",
            "",
            "",
            "",
            gr.update(visible=False)
        )
    
    jd_text = get_jd_text(role)

    if not jd_text:
        print("Invalid JD selected...")
        gr.Warning("⚠ Selected JD does not exist in database.")
        return (
                "",
                "",
                "",
                "",
                "",
                "",
                gr.update(visible=False)
            )
    
    
    # Extract Resume Text
    try:
        resume_path = resume["name"] if isinstance(resume, dict) else resume
        resume_text = extract_resume_text(resume.name)
    
    except Exception as e:
        gr.Warning(f"Resume parsing failed: {str(e)}")
        return (
            "",
            "",
            "",
            "",
            "",
            "",
            gr.update(visible=False)
        )

    
    # Run Evaluation Pipeline
    try:
        result = evaluate_resume(resume_text, jd_text)

    except Exception as e:
        gr.Warning(f"Evaluation failed: {str(e)}")
        return (
            "",
            "",
            "",
            "",
            "",
            "",
            gr.update(visible=False)
        )


    # Store Evaluation in Memory
    selected_eval["data"] = {
        "role": role,
        "resume_text": resume_text,
        "jd_text": jd_text,
        "evaluation": result,
        "resume_file_path": resume_path,
        "timestamp": datetime.now(ZoneInfo("Asia/Kolkata"))
    }

    llm = result["llm_scores"]

    return (
        result["final_score"],
        llm["skills"],
        llm["experience"],
        llm["education"],
        llm["certifications"],
        llm["summary"],
        gr.update(visible=True)
    )


# FLAG CANDIDATE FUNCTION
def flag_candidate():
    """
    Saves flagged candidate into evaluations collection.
    Stores resume file inside GridFS.
    """

    if "data" not in selected_eval:
        gr.Warning("No evaluation available to flag.")
        return ""

    data = selected_eval["data"]

    resume_path = data.get("resume_file_path")

    if not resume_path:
        gr.Warning("Resume file missing.")
        return ""

    try:
        # Save resume file into GridFS
        with open(resume_path, "rb") as f:
            file_id = fs.put(
                f,
                filename=resume_path.split("\\")[-1]
            )

        # Store file reference
        data["resume_file_id"] = file_id


        # Save evaluation record
        evaluations_collection.insert_one(data)

        gr.Success("Candidate flagged successfully.")
        print("Candidate flagged successfully.")

    except Exception as e:
        print(f"Flagging error: {str(e)}")
        gr.Warning("Failed to flag candidate.")

    return "Candidate flagged and saved."


# RESET STATE FUNCTION
def reset_evaluation_state():

    # Clears UI fields when new file or JD selected.
    return (
        "",
        "",
        "",
        "",
        "",
        "",
        gr.update(visible=False),
        ""
    )


# CSS LAYOUT
CSS = """
:root {
    --bg-primary: #ffffff;
    --bg-secondary: #d9d7d7;
    --sidebar-bg: #eaeaea;
    --text-primary: #000000;
    --accent: #0A84FF;
    --accent-hover: #18cc33;
    --border-color: #8f8f8f;
}

[data-theme="dark"] {
    --bg-primary: #000000;
    --bg-secondary: #111111;
    --sidebar-bg: #17181c;
    --text-primary: #ffffff;
    --accent: #0A84FF;
    --accent-hover: #18cc33;
    --border-color: #444444;
}

body, .gradio-container {
    background: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
    transition: background 0.3s ease, color 0.3s ease;
}

body,
.gradio-container,
.gradio-container * {
    background-color: #000000 !important;
    color: #ffffff !important;
}

#main {
    max-width: 900px;
    margin: 0 auto;
}

footer { 
    display: none !important; 
}

.gradio-tabs {
    display: flex !important;
}

.gradio-tabs > div[role="tablist"] {
    flex-direction: column !important;
    width: 220px;
    min-width: 220px;
    background: var(--sidebar-bg);
    padding-top: 20px;
    transition: background 0.3s ease;
}

.gradio-tabs button[role="tab"] {
    justify-content: flex-start !important;
    padding: 14px 18px !important;
    color: var(--text-primary) !important;
    border-radius: 0 !important;
    transition: background 0.2s ease;
}

.gradio-tabs button[role="tab"][aria-selected="true"] {
    background: var(--accent) !important;
    color: white !important;
}

.gradio-tabs > div[role="tabpanel"] {
    flex-grow: 1;
    padding: 30px 40px;
    background: var(--bg-secondary);
    transition: background 0.3s ease;
}

#btn, #flag-btn {
    background: var(--accent) !important;
    color: white !important;
    font-weight: 700 !important;
    height: 50px !important;
    transition: all 0.2s ease-in-out !important;
}

#btn:hover, 
#flag-btn:hover {
    background: var(--accent-hover) !important;
    color: black !important;
}

#btn:disabled {
    opacity: 0.6 !important;
    cursor: not-allowed !important;
    pointer-events: none !important;
}

.upload-box {
    padding: 3px !important;
    background-color: black !important;
    border: 2px dashed #444444 !important;
    border-radius: 8px !important;
    transition: border-color 0.2s ease-in-out !important;
}

.upload-box:hover { 
    border-color: var(--accent) !important; 
}

#drop-down div[role="button"] {
    cursor: pointer !important;
}

@media (max-width: 1024px) {

    .gradio-tabs > div[role="tablist"] {
        width: 180px;
        min-width: 180px;
    }

    .gradio-tabs > div[role="tabpanel"] {
        padding: 20px;
    }
}

@media (max-width: 768px) {

    .gradio-tabs {
        flex-direction: column !important;
    }

    .gradio-tabs > div[role="tablist"] {
        flex-direction: row !important;
        width: 100%;
        min-width: 100%;
        justify-content: space-around;
        padding: 10px 0;
    }

    .gradio-tabs button[role="tab"] {
        flex: 1;
        justify-content: center !important;
    }

    .gradio-tabs > div[role="tabpanel"] {
        padding: 15px;
    }

    .upload-box {
        padding: 3px !important;
    }

}

@media (max-width: 480px) {

    #main {
        padding: 10px;
    }

    .gradio-tabs button[role="tab"] {
        font-size: 14px !important;
        padding: 10px !important;
    }

    #btn, #flag-btn {
        width: 100% !important;
    }

    .upload-box {
        padding: 3px !important;
    }
}
"""


# UI LAYOUT
with gr.Blocks(title="Evaluator Dashboard") as app:

    with gr.Tabs():

        # Evaluator Tab
        with gr.Tab("💻 Evaluator App", elem_id="main"):
            gr.Markdown("## Resume Evaluator")

            resume = gr.File(file_types=[".pdf", ".doc", ".docx"], elem_classes="upload-box")
            jd_dropdown = gr.Dropdown(choices=[], label="Select JD", elem_id="drop-down")

            eval_btn = gr.Button("Evaluate Resume", elem_id="btn", variant="primary")

            final_score = gr.Textbox(label="Final Score", elem_id="blocks")
            skills = gr.Textbox(label="Skills Score", elem_id="blocks")
            experience = gr.Textbox(label="Experience Score", elem_id="blocks")
            education = gr.Textbox(label="Education Score", elem_id="blocks")
            certs = gr.Textbox(label="Certifications Score", elem_id="blocks")
            summary = gr.Textbox(label="Candidate Summary", lines=6, elem_id="blocks")

            flag_btn = gr.Button("Flag Candidate", visible=False, elem_id="flag-btn")
            status = gr.Markdown()

        # JD Manager Tab
        with gr.Tab("📝 Manage JDs", elem_id="main"):

            gr.Markdown("## Manage JDs")

            jd_list = gr.Dropdown(choices=[], label="Select JD", elem_classes="drop-down")
            jd_text = gr.Textbox(lines=8, label="JD Content")

            save_btn = gr.Button("Save JD", elem_id="btn")
            jd_status = gr.Markdown()

    
    # Button State Controls
    def disable_eval_btn():
        return gr.update(value="Evaluating...", interactive=False)

    def enable_eval_btn():
        return gr.update(value="Evaluate Resume", interactive=True)

    def disable_save_btn():
        return gr.update(value="Saving...", interactive=False)

    def enable_save_btn():
        return gr.update(value="Save JD", interactive=True)


    # Event Bindings
    resume.change(
        reset_evaluation_state,
        outputs=[
            final_score, skills, experience,
            education, certs, summary,
            flag_btn, status
        ]
    )

    jd_dropdown.change(
        reset_evaluation_state,
        outputs=[
            final_score, skills, experience,
            education, certs, summary,
            flag_btn, status
        ]
    )


    jd_list.change(get_jd_text, jd_list, jd_text)


    save_btn.click(
        disable_save_btn,
        outputs=save_btn
    ).then(
        save_jd,
        inputs=[jd_list, jd_text],
        outputs=[jd_status, jd_dropdown, jd_list],
        show_progress=True
    ).then(
        enable_save_btn,
        outputs=save_btn
    )

    eval_btn.click(
        disable_eval_btn,
        outputs=eval_btn
    ).then(
        evaluate,
        inputs=[resume, jd_dropdown],
        outputs=[final_score, skills, experience,
                education, certs, summary, flag_btn],
        show_progress=True
    ).then(
        enable_eval_btn,
        outputs=eval_btn
    )

    flag_btn.click(flag_candidate, outputs=status)

    app.load(load_jd_dropdowns,
             outputs=[jd_dropdown, jd_list])



# Gradio Launch
app.launch(
    server_name="127.0.0.1",
    server_port=7861,
    share=False,
    css=CSS
)