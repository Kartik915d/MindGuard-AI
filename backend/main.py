from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import os
import json
import re

# -----------------------------
# CONFIGURE GEMINI
# -----------------------------
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Assessment(BaseModel):
    structured_answers: dict
    reflection_text: str


@app.get("/")
def home():
    return {"message": "MindGuard AI Advanced System Running 🧠"}


@app.post("/assess/")
def assess(data: Assessment):

    # -----------------------------
    # 1️⃣ STRUCTURED SCORING (PHQ-style)
    # -----------------------------
    answers = data.structured_answers
    structured_score = sum(int(v) for v in answers.values())

    if structured_score <= 4:
        severity = "Minimal"
    elif structured_score <= 9:
        severity = "Mild"
    elif structured_score <= 14:
        severity = "Moderate"
    elif structured_score <= 19:
        severity = "Moderately Severe"
    else:
        severity = "Severe"

    # -----------------------------
    # 2️⃣ GEMINI AI ANALYSIS
    # -----------------------------
    prompt = f"""
You are a mental health AI assistant.

Analyze the following reflection text and return STRICT JSON only.

Return format:

{{
  "primary_emotion": "",
  "secondary_emotion": "",
  "burnout_probability": 0-100,
  "risk_level": "Low/Moderate/High",
  "explanation": "",
  "personalized_plan": [
      "step1",
      "step2",
      "step3"
  ]
}}

Text:
{data.reflection_text}
"""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()

        # Extract JSON safely
        json_match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not json_match:
            raise ValueError("No JSON found")

        ai_result = json.loads(json_match.group())

    except Exception as e:
        ai_result = {
            "primary_emotion": "Unknown",
            "secondary_emotion": "Unknown",
            "burnout_probability": 50,
            "risk_level": "Moderate",
            "explanation": "AI analysis failed.",
            "personalized_plan": [
                "Maintain healthy routine.",
                "Consider journaling.",
                "Practice relaxation exercises."
            ]
        }

    # -----------------------------
    # 3️⃣ FINAL RISK CALCULATION
    # -----------------------------
    combined_risk = int(
        (structured_score / 27) * 50 +
        (ai_result["burnout_probability"] / 100) * 50
    )

    # -----------------------------
    # 4️⃣ GENERATE FINAL REPORT
    # -----------------------------
    report = {
        "Structured Severity": severity,
        "Structured Score": structured_score,
        "AI Primary Emotion": ai_result["primary_emotion"],
        "AI Secondary Emotion": ai_result["secondary_emotion"],
        "Burnout Probability (%)": ai_result["burnout_probability"],
        "Combined Risk Score (%)": combined_risk,
        "Risk Level": ai_result["risk_level"],
        "AI Explanation": ai_result["explanation"],
        "Personalized Plan": ai_result["personalized_plan"]
    }

    return report
