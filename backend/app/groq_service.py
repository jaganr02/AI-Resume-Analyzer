import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import HTTPException
from groq import APIConnectionError, APIError, APITimeoutError, AuthenticationError, BadRequestError, Groq

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

DEFAULT_MODEL = "llama-3.3-70b-versatile"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()


def _build_client() -> Groq:
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is missing from the .env file.")
    return Groq(api_key=GROQ_API_KEY)


def _parse_json_response(content: str) -> dict[str, Any]:
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail="Groq returned invalid JSON.") from exc

    required_fields = [
        "ats_score",
        "match_level",
        "matched_skills",
        "missing_skills",
        "strengths",
        "weaknesses",
        "suggestions",
    ]
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        raise HTTPException(
            status_code=500,
            detail=f"Groq JSON response is missing required fields: {', '.join(missing_fields)}",
        )

    return data


def analyze_with_groq(resume_text: str, job_description: str) -> dict[str, Any]:
    client = _build_client()

    prompt = f"""
You are an ATS resume analyzer.
Compare the resume and job description semantically.
Return ONLY valid JSON with this exact structure:
{{
  "ats_score": 0,
  "match_level": "",
  "matched_skills": [],
  "missing_skills": [],
  "strengths": [],
  "weaknesses": [],
  "suggestions": []
}}

Rules:
- ats_score must be a number from 0 to 100.
- match_level should be one short label like Low, Medium, or High.
- matched_skills and missing_skills must be short skill names.
- strengths, weaknesses, and suggestions must be short beginner-friendly phrases.
- Do not include markdown, code fences, or extra text.

Resume:
{resume_text}

Job Description:
{job_description}
""".strip()

    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": "You are a precise JSON-only resume analysis engine."},
                {"role": "user", "content": prompt},
            ],
            temperature=0,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content or "{}"
        data = _parse_json_response(content)
    except AuthenticationError as exc:
        raise HTTPException(status_code=401, detail="Invalid Groq API key.") from exc
    except APITimeoutError as exc:
        raise HTTPException(status_code=504, detail="Groq request timed out.") from exc
    except (APIConnectionError, APIError, BadRequestError) as exc:
        raise HTTPException(status_code=500, detail=f"Groq analysis failed: {exc}") from exc

    return {
        "ats_score": float(data["ats_score"]),
        "match_level": str(data["match_level"]),
        "matched_skills": list(data["matched_skills"]),
        "missing_skills": list(data["missing_skills"]),
        "strengths": list(data["strengths"]),
        "weaknesses": list(data["weaknesses"]),
        "suggestions": list(data["suggestions"]),
    }