"""Job description analyzer: keyword mode and AI mode (Groq)."""
import json
import re

import streamlit as st
from groq import Groq

MODEL = "openai/gpt-oss-120b"

# Fixed list of common tech skills
SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "golang", "rust",
    "php", "ruby", "swift", "kotlin", "sql", "mysql", "postgresql", "mongodb",
    "redis", "sqlite", "html", "css", "react", "angular", "vue", "node.js",
    "express", "django", "flask", "fastapi", "spring boot", "rest api", "graphql",
    "docker", "kubernetes", "aws", "azure", "gcp", "linux", "git", "jenkins",
    "terraform", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
    "machine learning", "deep learning", "nlp", "power bi", "tableau",
]


def find_skills(text):
    """Return the listed skills that appear in the text as whole words."""
    text = text.lower()
    return [s for s in SKILLS
            if re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9+#])", text)]


def compare_skills(job_description, my_skills):
    """Compare the job's skills with the user's comma or line separated skills."""
    required = find_skills(job_description)
    mine = {s.strip().lower() for s in re.split(r"[,\n]", my_skills) if s.strip()}
    have = [s for s in required if s in mine]
    missing = [s for s in required if s not in mine]
    score = round(100 * len(have) / len(required)) if required else 0
    return score, have, missing


def analyze_with_ai(job_description, my_skills, api_key=""):
    """Ask Groq to analyze the job. Fall back to keywords if anything fails."""
    try:
        client = Groq(api_key=api_key.strip() or st.secrets["GROQ_API_KEY"],
                      timeout=30)
        prompt = (
            "Compare the job description with the candidate's skills. Reply with ONLY "
            "a JSON object with these keys: required_skills (list), have (list), "
            "missing (list), summary (two sentences: how well the skills fit, then "
            "what to improve).\n\n"
            f"Job description:\n{job_description}\n\nCandidate skills:\n{my_skills}")
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        ).choices[0].message.content
        # Remove markdown code fences, if any, before reading the JSON
        reply = re.sub(r"^```(?:json)?|```$", "", reply.strip()).strip()
        data = json.loads(reply)
        have, missing = list(data["have"]), list(data["missing"])
        total = len(have) + len(missing)
        return {"mode": "AI", "message": "",
                "score": 100 * len(have) / total if total else 0,
                "required": list(data["required_skills"]), "have": have,
                "missing": missing, "summary": str(data["summary"])}
    except Exception as error:
        result = analyze_with_keywords(job_description, my_skills)
        result["message"] = f"AI mode failed, so keyword mode was used. ({type(error).__name__})"
        return result


def analyze_with_keywords(job_description, my_skills):
    """Keyword result in the same shape as the AI result."""
    score, have, missing = compare_skills(job_description, my_skills)
    return {"mode": "Keyword", "message": "", "score": score,
            "required": find_skills(job_description), "have": have,
            "missing": missing, "summary": ""}