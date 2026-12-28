
import os
import gradio as gr
from groq import Groq
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

ROLES = [
    "Data Analyst Intern",
    "Software Developer Intern",
    "UI Design Intern",
    "Python Full Stack Developer Intern"
]


def review_pdf(pdf_path, role):
    if pdf_path is None:
        return "Please upload a resume PDF."

    if not role:
        return "Please select a job role."

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return "GROQ_API_KEY is not configured."

    reader = PdfReader(pdf_path)
    resume_text = ""

    for page in reader.pages:
        resume_text += page.extract_text() or ""

    if not resume_text.strip():
        return "Could not extract text from this PDF."

    prompt = f"Review this resume for the role of {role}."
    prompt += " Identify one strength and one improvement."
    prompt += " Suggest one technical interview question based on the resume and the selected role."
    prompt += f"\n\nResume:\n{resume_text}"

    client = Groq(api_key=api_key)

       response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


app = gr.Interface(
    fn=review_pdf,
    inputs=[
        gr.File(
            label="Upload your resume (PDF)",
            file_types=[".pdf"],
            type="filepath"
        ),
        gr.Dropdown(
            choices=ROLES,
            label="Select a job role"
        )
    ],
    outputs=gr.Textbox(
        label="Resume Feedback",
        lines=12
    ),
    title="AI Resume Reviewer",
    description="Upload your resume and receive personalized feedback."
)

app.launch()
