# AI-Powered Resume Ranking System

An intelligent Applicant Tracking System (ATS) that automates resume screening, candidate evaluation, and ranking using **Natural Language Processing (NLP)**, **Semantic Similarity**, and **Large Language Models (LLMs)**.

The system helps recruiters identify the most suitable candidates by analyzing resumes against job descriptions and generating explainable AI-driven rankings.

---

## Project Overview

Traditional recruitment systems rely heavily on manual screening or keyword-based Applicant Tracking Systems (ATS), which often fail to understand the contextual relevance of candidate profiles.

This project addresses these limitations by combining:

* Resume Parsing
* NLP-Based Text Processing
* Semantic Similarity Analysis
* Gemini LLM Evaluation
* Candidate Ranking Engine
* Recruiter Dashboard
* Application Form Integration

The system evaluates resumes based on both semantic relevance and contextual understanding, enabling more accurate candidate selection.

---

# Key Features

### Resume Parsing

* Extracts text from PDF, DOC, and DOCX resumes
* Handles multiple resume formats
* Converts resumes into structured text for analysis

### NLP Preprocessing

Performs:

* Text Cleaning
* Lowercasing
* Tokenization
* Stop-word Removal
* Lemmatization

### Semantic Similarity Matching

Uses Sentence Transformers to:

* Generate contextual embeddings
* Compare resumes against job descriptions
* Calculate cosine similarity scores

### Gemini LLM Evaluation

Performs intelligent candidate assessment based on:

* Skills Relevance
* Work Experience
* Educational Background
* Certifications
* Overall Profile Strength

Generates structured JSON evaluation outputs.

### Candidate Ranking Engine

Combines:

* Semantic Similarity Score
* LLM Evaluation Score

to generate a final weighted ranking score.

### Application Form Portal

Applicants can:

* Fill application details
* Upload resumes
* Submit applications

### Recruiter Dashboard

Recruiters can:

* View candidate rankings
* Review AI-generated summaries
* Analyze evaluation scores

### MongoDB Integration

Stores:

* Candidate Information
* Resumes
* Evaluation Results
* Job Descriptions

---

# System Architecture

User
↓
Application Form / Evaluator Portal (Gradio)
↓
Resume Upload
↓
Resume Parsing Module
↓
NLP Preprocessing
↓
Sentence Transformer Embeddings
↓
Semantic Similarity Calculation
↓
Gemini LLM Evaluation
↓
Weighted Scoring Engine
↓
Candidate Ranking
↓
MongoDB Storage
↓
Recruiter Dashboard

---

# AI Components Used

## 1. Natural Language Processing (NLP)

Responsible for:

* Cleaning resume text
* Removing irrelevant information
* Standardizing candidate data

Techniques:

* Tokenization
* Stop-word Removal
* Lemmatization

---

## 2. Semantic Similarity Model

Model:

* Sentence Transformers
* all-MiniLM-L6-v2

Purpose:

* Convert resumes and job descriptions into embeddings
* Measure contextual similarity using cosine similarity

Benefits:

* Understands meaning instead of simple keywords
* Improves matching accuracy

---

## 3. Gemini Large Language Model

Purpose:

* Perform contextual resume evaluation
* Generate structured candidate assessments

Evaluation Criteria:

* Skills
* Experience
* Education
* Certifications

Output:

```json
{
  "skills_score": 8,
  "experience_score": 7,
  "education_score": 9,
  "certification_score": 6,
  "summary": "Strong backend development experience..."
}
```

---

# Technology Stack

## Frontend

* Gradio

## Backend

* Python

## Database

* MongoDB
* PyMongo

## NLP Libraries

* NLTK
* spaCy

## AI & Machine Learning

* Sentence Transformers
* Transformers
* Gemini API

## Resume Processing

* PyPDF2
* pdfplumber
* python-docx

## Utilities

* NumPy
* Pandas
* JSON

---

# Project Structure

```bash
resume-ranking-system/
│
├── form/
│   ├── app.py
│   ├── db.py
│   ├── jd_templates.py
│   ├── models.py
│   └── service.py
│
├── app/
│   ├── main.py
│   └── core/
│       ├── gemini_manager.py
│       ├── llm_evaluator.py
│       ├── nlp_pipeline.py
│       ├── ranker.py
│       ├── resume_parser.py
│       └── scorer.py
│
├── models/
│   ├── .locks/
│   └── models--/
│
├── ui/
│   └── application_from.py
│   └── evaluator_app.py
│
├── resumes/
│
├── job_descriptions/
│
├── requirements.txt
│
└── README.md
```

---

# Installation

### Clone Repository

```bash
git clone https://github.com/your-username/resume-ranking-system.git
cd resume-ranking-system
```

### Create Virtual Environment

```bash
python -m venv .venv
```

### Activate Environment

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create `.env`

```env
MONGO_URI=your_mongodb_uri
GEMINI_API_KEY=your_gemini_api_key
```

### Run Application

```bash
python -m ui.gradio_app
```

---

# 📊 Evaluation Workflow

1. Upload Resume
2. Extract Resume Text
3. Apply NLP Preprocessing
4. Generate Embeddings
5. Compute Semantic Similarity
6. Perform Gemini Evaluation
7. Calculate Final Score
8. Rank Candidates
9. Store Results in MongoDB
10. Display Rankings

---

# Project Outcomes

* Automated Resume Screening
* Reduced Manual Recruitment Effort
* Context-Aware Candidate Matching
* Explainable AI Evaluation
* Intelligent Candidate Ranking
* End-to-End Recruitment Workflow

---

# Future Enhancements

* Multi-Job Evaluation Support
* Resume Skill Gap Analysis
* Recruiter Analytics Dashboard
* Role Recommendation Engine
* Interview Question Generation
* ATS Compliance Checker
* Cloud Deployment (AWS/Azure/GCP)

---

# License

This project is developed for academic and educational purposes.
