"""
Resume Parsing Module
=====================

Purpose:
--------
Extract plain text from uploaded resume files.

Supported Formats:
------------------
- PDF (.pdf)
- Microsoft Word (.docx)

Why This Module Exists:
-----------------------
Before evaluating resumes with:
- LLM (Gemini)
- Semantic similarity (SentenceTransformer)

We must convert resume files into plain text.

Design Principles:
------------------
- No OS dependency
- No Microsoft Word requirement
- Production-safe
- Cloud-ready
- Clean error handling
"""

# -----------------------------
# a. Import required libraries
# -----------------------------

import pdfplumber
import docx
import os
import win32com.client


# ONLY FOR DOC FILE
def extract_text_from_doc(file_path: str) -> str:
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(file_path)
    text = doc.Content.Text
    doc.Close()
    word.Quit()
    return text.strip()


# ==========================================================
# 2. MAIN RESUME EXTRACTION FUNCTION
# ==========================================================

def extract_resume_text(file_path: str) -> str:
    """
    Extracts text content from resume file.
    Parameters:
    ----------
    file_path : str
        Absolute or relative path of uploaded resume file.
    Returns:
    -------
    str
        Extracted plain text from resume.
    Raises:
    -------
    ValueError if file format is unsupported.
    """

    # -----------------------------
    # Safety Check
    # -----------------------------
    if not file_path or not isinstance(file_path, str):
        raise ValueError("Invalid file path provided.")

    
    # Extract file extension (.pdf, .docx)
    ext = os.path.splitext(file_path)[1].lower()

    try:
        # ==================================================
        # CASE 1 : PDF FILE
        # ==================================================

        if ext == ".pdf":
            text = ""

            # Open PDF safely using context manager
            with pdfplumber.open(file_path) as pdf:

                # Loop through each page
                for page in pdf.pages:

                    # Extract text from pages
                    text += page.extract_text() or ""

            return text.strip()



        # ==================================================
        # CASE 2 : DOCX FILE
        # ==================================================

        elif ext == ".docx":

            # Load DOCX file
            document = docx.Document(file_path)

            # Join text from all paragraphs into single string
            return "\n".join([p.text for p in document.paragraphs]).strip()



        # ==================================================
        # CASE 3 : DOC FORMAT
        # ==================================================

        elif ext == ".doc":
            return extract_text_from_doc(file_path)



        # ==================================================
        # CASE 4 : UNSUPPORTED FORMAT
        # ==================================================
        else:
            raise ValueError(
                "Unsupported file format. Please upload PDF or DOCX."
            )


    except Exception as e:
        return f"Failed to read resume: {str(e)}"