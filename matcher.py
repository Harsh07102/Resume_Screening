# ============================================================
#  matcher.py  —  Core NLP Engine
#  Resume Screening & Job Matching System
#
#  Libraries used:
#    - sklearn  : TF-IDF vectorizer + cosine similarity
#    - re       : regex for text cleaning
#    - pdfplumber : read PDF resumes
#
#  NO API KEY NEEDED. Everything runs locally on your machine.
# ============================================================

import re
import math
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ============================================================
#  STEP 1: A big list of skills we want to detect
#  You can keep adding more skills to this list anytime
# ============================================================
SKILL_KEYWORDS = [
    # Python & Data Science
    "python", "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "scikit-learn", "sklearn", "scipy", "jupyter", "anaconda",

    # Machine Learning / AI
    "machine learning", "deep learning", "neural network", "nlp",
    "natural language processing", "computer vision", "tensorflow",
    "pytorch", "keras", "xgboost", "lightgbm", "random forest",
    "regression", "classification", "clustering", "decision tree",
    "feature engineering", "model deployment", "mlops",

    # Data & Databases
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "nosql",
    "data analysis", "data wrangling", "data cleaning", "etl",
    "data pipeline", "data visualization", "power bi", "tableau",
    "excel", "spreadsheet",

    # Web Development
    "flask", "django", "fastapi", "html", "css", "javascript",
    "react", "nodejs", "rest api", "api", "json", "xml",

    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "git", "github", "ci/cd", "linux", "bash", "shell scripting",

    # Soft Skills
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "project management", "agile", "scrum",

    # Other common tech
    "java", "c++", "c#", "r", "scala", "spark", "hadoop",
    "opencv", "selenium", "web scraping", "automation",
]


# ============================================================
#  STEP 2: Clean text — remove punctuation, lowercase, etc.
# ============================================================
def clean_text(text):
    """
    Lowercase the text, remove special characters,
    and strip extra whitespace.
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)   # keep only letters & numbers
    text = re.sub(r"\s+", " ", text)              # remove extra spaces
    return text.strip()


# ============================================================
#  STEP 3: Extract skills from any text
# ============================================================
def extract_skills(text):
    """
    Scan the text and return a list of skills found.
    We check multi-word skills (e.g. 'machine learning') too.
    """
    cleaned = clean_text(text)
    found_skills = []

    for skill in SKILL_KEYWORDS:
        # Use word boundary matching so 'r' doesn't match inside 'javascript'
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, cleaned):
            found_skills.append(skill)

    return found_skills


# ============================================================
#  STEP 4: Calculate match score using TF-IDF + Cosine Similarity
#
#  What is TF-IDF?
#    TF  = Term Frequency  → how often a word appears in a doc
#    IDF = Inverse Doc Frequency → how rare the word is overall
#    Together they give each word a weight/importance score
#
#  What is Cosine Similarity?
#    It measures the angle between two text vectors.
#    Score = 1.0  → identical texts
#    Score = 0.0  → completely different texts
# ============================================================
def calculate_tfidf_score(job_text, resume_text):
    """
    Converts both texts into TF-IDF vectors and
    returns the cosine similarity as a 0-100 score.
    """
    cleaned_job    = clean_text(job_text)
    cleaned_resume = clean_text(resume_text)

    # TfidfVectorizer converts text into a matrix of numbers
    vectorizer = TfidfVectorizer(
        stop_words="english",   # remove common words like 'the', 'is', 'and'
        ngram_range=(1, 2)      # consider both single words AND two-word phrases
    )

    # Fit and transform both texts together
    tfidf_matrix = vectorizer.fit_transform([cleaned_job, cleaned_resume])

    # Calculate cosine similarity between job (row 0) and resume (row 1)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])

    # similarity is a 2D array like [[0.72]], so we extract the number
    score = float(similarity[0][0])

    return score


# ============================================================
#  STEP 5: Skill-based score (separate from TF-IDF)
# ============================================================
def calculate_skill_score(jd_skills, resume_skills):
    """
    What % of the required skills does the candidate have?
    e.g. JD needs 8 skills, candidate has 6 → skill score = 75%
    """
    if not jd_skills:
        return 0.0

    # Find common skills between JD and resume
    matched = set(jd_skills) & set(resume_skills)
    score = len(matched) / len(jd_skills)
    return score


# ============================================================
#  STEP 6: Main function — bring everything together
# ============================================================
def analyze_match(job_description, resume_text):
    """
    Full analysis function.
    Returns a dictionary with all results.

    Parameters:
        job_description (str) : the job posting text
        resume_text     (str) : the candidate's resume text

    Returns:
        dict with keys:
            score           → final match score (0-100)
            matched_skills  → list of skills the candidate HAS
            missing_skills  → list of skills the candidate LACKS
            recommendation  → string label
            tfidf_score     → raw TF-IDF similarity (0-1)
            skill_score     → raw skill overlap score (0-1)
    """

    # --- Extract skills from both documents ---
    jd_skills     = extract_skills(job_description)
    resume_skills = extract_skills(resume_text)

    matched_skills = sorted(set(jd_skills) & set(resume_skills))
    missing_skills = sorted(set(jd_skills) - set(resume_skills))

    # --- Calculate individual scores ---
    tfidf_score = calculate_tfidf_score(job_description, resume_text)
    skill_score = calculate_skill_score(jd_skills, resume_skills)

    # --- Combine scores ---
    # 60% weight on TF-IDF (overall text similarity)
    # 40% weight on skill match (specific skill overlap)
    combined_score = (tfidf_score * 0.60) + (skill_score * 0.40)

    # Convert to 0-100 percentage
    final_score = round(combined_score * 100)

    # Cap at 100 just in case
    final_score = min(final_score, 100)

    # --- Recommendation based on score ---
    if final_score >= 75:
        recommendation = "Strongly Recommend"
    elif final_score >= 55:
        recommendation = "Recommend"
    elif final_score >= 35:
        recommendation = "Maybe"
    else:
        recommendation = "Do Not Recommend"

    return {
        "score"          : final_score,
        "matched_skills" : matched_skills,
        "missing_skills" : missing_skills,
        "recommendation" : recommendation,
        "tfidf_score"    : round(tfidf_score * 100, 1),
        "skill_score"    : round(skill_score * 100, 1),
        "jd_skills"      : jd_skills,
        "resume_skills"  : resume_skills,
    }


# ============================================================
#  STEP 7: Rank multiple candidates
# ============================================================
def rank_candidates(job_description, candidates):
    """
    Analyze and rank a list of candidates.

    Parameters:
        job_description (str)   : the job posting
        candidates      (list)  : list of dicts, each with:
                                  'name', 'role', 'resume_text'

    Returns:
        List of candidates sorted by score (highest first),
        each with their full analysis result added.
    """
    results = []

    for candidate in candidates:
        analysis = analyze_match(job_description, candidate["resume_text"])
        result = {
            "name"           : candidate["name"],
            "role"           : candidate.get("role", "Candidate"),
            "score"          : analysis["score"],
            "matched_skills" : analysis["matched_skills"],
            "missing_skills" : analysis["missing_skills"],
            "recommendation" : analysis["recommendation"],
            "tfidf_score"    : analysis["tfidf_score"],
            "skill_score"    : analysis["skill_score"],
        }
        results.append(result)

    # Sort by score, highest first
    results.sort(key=lambda x: x["score"], reverse=True)
    return results


# ============================================================
#  QUICK TEST — run this file directly to test
#  Command: python matcher.py
# ============================================================
if __name__ == "__main__":
    sample_jd = """
    We need a Python developer with experience in machine learning,
    pandas, numpy, scikit-learn, SQL, and data visualization.
    Experience with Flask and Git is a plus.
    Good communication and teamwork skills required.
    """

    sample_resume = """
    Rahul Verma — Data Analyst
    Skills: Python, pandas, numpy, matplotlib, SQL, scikit-learn, Git
    Experience: 2 years building data pipelines and dashboards.
    Education: B.Tech Computer Science
    """

    result = analyze_match(sample_jd, sample_resume)

    print("=" * 40)
    print(f"  Match Score     : {result['score']}%")
    print(f"  TF-IDF Score    : {result['tfidf_score']}%")
    print(f"  Skill Score     : {result['skill_score']}%")
    print(f"  Recommendation  : {result['recommendation']}")
    print(f"  Matched Skills  : {result['matched_skills']}")
    print(f"  Missing Skills  : {result['missing_skills']}")
    print("=" * 40)
