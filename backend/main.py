from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Assessment(BaseModel):
    answers: dict


@app.get("/")
def home():
    return {"message": "MindGuard Advanced Screening Running 🧠"}


@app.post("/assess/")
def assess(data: Assessment):

    answers = data.answers
    score = 0

    # Core depression-style questions
    questions = [
        "little_interest",
        "feeling_down",
        "sleep_issues",
        "low_energy",
        "low_self_worth"
    ]

    for q in questions:
        score += int(answers.get(q, 0))

    suicide_flag = answers.get("self_harm", 0)

    # Suicide override
    if suicide_flag >= 2:
        return {
            "severity": "Severe",
            "risk_percentage": 95,
            "crisis": True,
            "message": "Immediate support is strongly recommended."
        }

    # Severity classification
    if score <= 4:
        severity = "Minimal"
        risk_percentage = 10
    elif score <= 9:
        severity = "Mild"
        risk_percentage = 30
    elif score <= 14:
        severity = "Moderate"
        risk_percentage = 55
    elif score <= 19:
        severity = "Moderately Severe"
        risk_percentage = 75
    else:
        severity = "Severe"
        risk_percentage = 90

    # Adaptive questioning trigger
    ask_more = False
    next_questions = []

    if severity in ["Moderate", "Moderately Severe"]:
        ask_more = True
        next_questions = [
            {
                "id": "concentration",
                "question": "Have you had difficulty concentrating?",
            },
            {
                "id": "social_withdrawal",
                "question": "Have you been avoiding social interaction?",
            }
        ]

    # Suggestions
    suggestions = []

    if severity == "Minimal":
        suggestions.append("Maintain healthy habits and regular sleep.")
    elif severity == "Mild":
        suggestions.append("Try journaling daily and light physical activity.")
    elif severity == "Moderate":
        suggestions.append("Consider speaking with a counselor.")
        suggestions.append("Practice structured breathing exercises.")
    elif severity == "Moderately Severe":
        suggestions.append("Professional consultation is recommended.")
        suggestions.append("Reach out to a trusted support person.")
    else:
        suggestions.append("Please seek professional help immediately.")
        suggestions.append("Contact a crisis support line.")

    return {
        "severity": severity,
        "risk_percentage": risk_percentage,
        "ask_more": ask_more,
        "next_questions": next_questions,
        "suggestions": suggestions
    }
