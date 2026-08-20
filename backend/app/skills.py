from typing import List, Set

# Predefined list of common skills to keep extraction simple and transparent.
PREDEFINED_SKILLS: List[str] = [
    "python", "java", "javascript", "typescript", "react", "angular", "vue",
    "html", "css", "node.js", "express", "fastapi", "django", "flask",
    "sql", "mongodb", "postgresql", "mysql", "git", "github", "docker",
    "kubernetes", "aws", "azure", "gcp", "rest", "api", "microservices",
    "pandas", "numpy", "machine learning", "data analysis", "excel",
    "communication", "problem solving", "leadership", "teamwork", "agile",
]


def normalize_text(text: str) -> str:
    """Lowercase and remove extra spaces for reliable matching."""
    return " ".join(text.lower().split())


def extract_skills(text: str) -> List[str]:
    """Extract skills by checking if each predefined skill appears in text."""
    normalized = normalize_text(text)
    found: Set[str] = set()

    for skill in PREDEFINED_SKILLS:
        if skill in normalized:
            found.add(skill)

    return sorted(found)


def compare_skills(resume_skills: List[str], job_skills: List[str]) -> tuple[List[str], List[str], float]:
    """Return matched skills, missing skills, and ATS score percentage."""
    resume_set = set(resume_skills)
    job_set = set(job_skills)

    matched = sorted(resume_set.intersection(job_set))
    missing = sorted(job_set - resume_set)

    if not job_set:
        return matched, missing, 0.0

    score = (len(matched) / len(job_set)) * 100
    return matched, missing, round(score, 2)


def generate_suggestions(missing_skills: List[str]) -> List[str]:
    """Create simple beginner-friendly improvement suggestions from missing skills."""
    suggestion_map = {
        "fastapi": "Learn FastAPI and build a small REST API project.",
        "docker": "Add Docker experience by containerizing one of your projects.",
        "github": "Mention GitHub projects or add your portfolio link.",
        "sql": "Improve SQL knowledge with queries, joins, and database practice.",
        "mongodb": "Practice MongoDB CRUD operations and document design.",
        "react": "Build a small React project to show frontend experience.",
        "python": "Add more Python projects to strengthen your profile.",
        "aws": "Explore basic AWS services and deploy one demo project.",
        "api": "Describe APIs you have worked with and the endpoints you built.",
        "communication": "Add examples that show teamwork and communication skills.",
        "problem solving": "Mention a project where you solved a real problem.",
    }

    suggestions: List[str] = []

    for skill in missing_skills:
        suggestion = suggestion_map.get(skill)
        if suggestion and suggestion not in suggestions:
            suggestions.append(suggestion)

    if not suggestions and missing_skills:
        suggestions.append(f"Strengthen your resume by showing experience with {missing_skills[0]}.")

    if not suggestions:
        suggestions.append("Add more project details and measurable achievements to your resume.")

    return suggestions
