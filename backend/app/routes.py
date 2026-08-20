from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from .database import save_analysis
from .groq_service import analyze_with_groq
from .file_utils import extract_resume_text_from_file
from .models import AnalysisDocument, AnalyzeResponse
from .skills import extract_skills

router = APIRouter()


@router.get("/")
def health_check() -> dict[str, str]:
    return {"message": "AI Resume Analyzer API is running"}


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    resume_text: str = Form(default=""),
    job_description: str = Form(...),
    resume_file: UploadFile | None = File(default=None),
) -> AnalyzeResponse:
    try:
        uploaded_file_name = None

        if resume_file is not None:
            resume_text, uploaded_file_name = await extract_resume_text_from_file(resume_file)
        elif not resume_text.strip():
            raise HTTPException(status_code=400, detail="Please paste resume text or upload a resume file.")

        if not job_description.strip():
            raise HTTPException(status_code=400, detail="Please enter a job description.")

        if len(resume_text.strip()) < 20:
            raise HTTPException(status_code=400, detail="Resume text is too short to analyze.")

        if len(job_description.strip()) < 20:
            raise HTTPException(status_code=400, detail="Job description is too short to analyze.")

        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_description)

        groq_result = analyze_with_groq(resume_text, job_description)

        analysis_doc = AnalysisDocument(
            uploaded_file_name=uploaded_file_name,
            resume_text=resume_text,
            job_description=job_description,
            resume_skills=resume_skills,
            job_skills=job_skills,
            matched_skills=groq_result["matched_skills"],
            missing_skills=groq_result["missing_skills"],
            match_level=groq_result["match_level"],
            strengths=groq_result["strengths"],
            weaknesses=groq_result["weaknesses"],
            suggestions=groq_result["suggestions"],
            ats_score=groq_result["ats_score"],
            created_at=None,
        ).model_dump()

        save_analysis(analysis_doc)

        return AnalyzeResponse(
            resume_skills=resume_skills,
            job_skills=job_skills,
            matched_skills=groq_result["matched_skills"],
            missing_skills=groq_result["missing_skills"],
            match_level=groq_result["match_level"],
            strengths=groq_result["strengths"],
            weaknesses=groq_result["weaknesses"],
            suggestions=groq_result["suggestions"],
            ats_score=groq_result["ats_score"],
            uploaded_file_name=uploaded_file_name,
            message="Analysis completed and saved successfully.",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(exc)}") from exc
