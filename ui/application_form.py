"""
Job Application Portal (Candidate Side UI)
==========================================

Purpose:
--------
This is the public-facing application form where candidates:
- Enter personal details
- Upload resume
- Submit application

Flow:
-----
UI -> handle_submit() -> Service Layer -> Evaluation -> MongoDB
"""


# from sentence_transformers import SentenceTransformer

# model = SentenceTransformer(
#     "sentence-transformers/all-MiniLM-L6-v2",
#     cache_folder="./models"
# )


# Imports
import gradio as gr
from form.app import handle_submit
import re


# CSS LAYOUT
CSS = """
#main { 
    max-width: 1000px; 
    margin: 0 auto;
} 

#title {
    border: 2px solid #8f8f8f;
}

footer { 
    display: none !important; 
}

#btn {
    background: #0A84FF !important;
    color: white !important;
    font-weight: 700 !important;
    font-size: 18px !important;
    height: 50px !important;
    transition: all 0.2s ease-in-out !important;
}

#btn:hover {
    background: #18cc33 !important;
    color: black !important;
}

#btn:disabled {
    opacity: 0.6 !important;
    cursor: not-allowed !important;
}

.upload-box {
    color: black;
    padding: 3px !important;
    border: 2px dashed #8f8f8f !important;
    border-radius: 8px !important;
    transition: border-color 0.2s ease-in-out !important;
}

.upload-box:hover { 
    border-color: #0A84FF !important;
}

* {
    box-sizing: border-box;
}

@media (max-width: 1024px) {
    #main {
        padding: 20px;
    }
}

@media (max-width: 768px) {

    #main {
        padding: 15px;
    }

    input, textarea, select {
        font-size: 14px !important;
    }

    #btn {
        width: 100% !important;
    }

    .upload-box {
        padding: 3px !important;
    }

}

@media (max-width: 480px) {

    #main {
        padding: 10px;
    }

    h2 {
        font-size: 20px !important;
    }

    input, textarea, select {
        font-size: 13px !important;
        padding: 8px !important;
    }

    #btn {
        width: 100% !important;
        font-size: 16px !important;
        height: 45px !important;
    }

    .upload-box {
        padding: 3px !important;
    }

    #modal-box {
        width: 80% !important;
    }

}
"""

# UI LAYOUT
with gr.Blocks(title="Job Application Portal") as app:

    with gr.Column(elem_id="main"):
        toast = gr.Markdown(visible=False, elem_id="toast")

        gr.Markdown("## Job Application Form", elem_id="title")

        full_name = gr.Textbox(label="Full Name", placeholder="Enter your full name",)
        email = gr.Textbox(label="Email", placeholder="Enter your email address",)

        mobile = gr.Textbox(
            label="Mobile Number",
            placeholder="Enter 10 digit mobile number",
        )

        gender = gr.Radio(["Male", "Female", "Other"], label="Gender")
        experience = gr.Radio(["Fresher", "Experienced"], label="Experience Level")

        role = gr.Dropdown(
            ["Power BI Developer", "Data Analyst",
            "Python Developer", "Machine Learning Engineer",
            "Backend Developer"],
            value=None,
            label="Role Applying For"
        )


        gr.Markdown("### Academic Details")

        tenth_percent = gr.Textbox(label="10th Percentage", placeholder="Enter 10th Percentage",)
        twelfth_percent = gr.Textbox(label="12th / Intermediate Percentage", placeholder="Enter 12th Percentage",)
        btech_cgpa = gr.Textbox(label="B.Tech CGPA", placeholder="Enter B.Tech CGPA",)

        passing_year = gr.Dropdown(["2025", "2026", "2027"], value=None, label="Graduation Year")

        resume = gr.File(file_types=[".pdf", ".doc", ".docx"], label="Upload Resume", elem_classes="upload-box")

        submit_btn = gr.Button("Submit Application", elem_id="btn")
        

        output = gr.Markdown()

        
        # Center Modal
        modal_overlay = gr.HTML("""
            <div id="modal-overlay" style="display:none;">
            <div id="modal-box">
                <button id="modal-close" onclick="document.getElementById('modal-overlay').style.display='none'">×</button>
                <h3>Evaluation Result</h3>
                <div id="modal-content"></div>
            </div>
            </div>

            <style>
            #modal-overlay {
                position: fixed;
                inset: 0;
                background: rgba(0,0,0,0.55);
                backdrop-filter: blur(4px);
                justify-content: center;
                align-items: center;
                z-index: 9999;
            }

            #modal-box {
                background: linear-gradient(135deg,#0A84FF,#0066ff);
                width: 320px;
                padding: 20px;
                border-radius: 16px;
                color: white;
                position: relative;
                box-shadow: 0 20px 50px rgba(0,0,0,0.4);
            }

            #modal-close {
                position: absolute;
                top: 10px;
                right: 12px;
                width: 26px;
                height: 26px;
                border: none;
                border-radius: 50%;
                background: white;
                color: #0A84FF;
                font-weight: bold;
                cursor: pointer;
            }
        </style>
    """)

        # Submission Handler Wrapper
        def submit_with_modal(*inputs):

            result = handle_submit(*inputs)

            # Validation errors return empty string
            if not result:
                return ""

            formatted = result.replace("\n", "<br>")

            return f"""
            <div id="modal-overlay" style="
                position:fixed;
                inset:0;
                background:rgba(0,0,0,0.35);
                backdrop-filter:blur(4px);
                display:flex;
                justify-content:center;
                align-items:center;
                z-index:9999;
            ">
            <div style="
                background:var(--block-background-fill);
                color:var(--body-text-color);
                width:420px;
                min-height: 240px;
                padding:28px;
                border-radius:18px;
                position:relative;
                box-shadow:0 20px 50px rgba(0,0,0,0.25);
            ">
                <button onclick="document.getElementById('modal-overlay').style.display='none'"
                    style="
                    position:absolute;
                    top:13px;
                    right:14px;
                    width:32px;
                    height:32px;
                    border:none;
                    border-radius:50%;
                    background:var(--button-secondary-background-fill);
                    color:var(--body-text-color);
                    font-size:18px;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    cursor:pointer;
                    transition: all 0.2s ease;
                ">✖</button>

                <h2 style="margin-top:0;">Evaluation Result</h2>

                <div style="font-size:16px; line-height:1.6;">
                    {formatted}
                </div>
            </div>
        </div>
    """

        
        # Button State Controls
        def disable_submit_button():
            return gr.update(value="Submitting...", interactive=False)

        def enable_submit_button():
            return gr.update(value="Submit Application", interactive=True)


        submit_btn.click(
            disable_submit_button,
            outputs=submit_btn
        ).then(
            submit_with_modal,
            inputs=[
                full_name, email, mobile, gender,
                experience, role,
                tenth_percent, twelfth_percent, btech_cgpa,
                passing_year, resume
            ],
            outputs=modal_overlay
        ).then(
            enable_submit_button,
            outputs=submit_btn
        )

# Gradio Launch
app.launch(
    server_name="127.0.0.1", 
    server_port=7860,
    css=CSS,
    share=False, 
)