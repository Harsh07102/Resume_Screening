# Resume Screening & Job Matching System
### Python · Flask · scikit-learn · Deployed on Render

---

## What This Project Does

- Paste a **job description + resume** → get a **match score (0-100%)**
- See **matched skills** (green) and **missing skills** (red)
- Final **recommendation**: Strongly Recommend / Recommend / Maybe / Do Not Recommend
- **Bulk mode**: Add multiple candidates and rank them all at once
- **PDF upload** support for resumes

---

## Project Structure

```
resume-matcher/
│
├── app.py              Flask server (routes, API endpoints)
├── matcher.py          Core NLP engine (TF-IDF + skill matching)
├── pdf_reader.py       Extracts text from PDF/TXT files
│
├── requirements.txt    Python dependencies (including gunicorn)
├── Procfile            Tells Render/gunicorn how to start the app
├── render.yaml         Render auto-deploy config
├── .gitignore          Files to exclude from git
│
├── templates/
│   └── index.html      Web page HTML
│
└── static/
    ├── css/style.css   Styling
    └── js/main.js      Frontend JS (talks to Flask)
```

---

## Run Locally (Development)

```bash
# 1. Create a virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# Open: http://127.0.0.1:5000
```

---

## Deploy to Render (Step by Step)

### Step 1 — Push code to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/resume-matcher.git
git push -u origin main
```

### Step 2 — Create Render account
Go to https://render.com and sign up (free)

### Step 3 — New Web Service
1. Click New + → Web Service
2. Connect GitHub → select your repo
3. Render reads render.yaml automatically

### Step 4 — Confirm settings

| Setting | Value |
|---------|-------|
| Runtime | Python 3 |
| Build Command | pip install -r requirements.txt |
| Start Command | gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120 |
| Plan | Free |

### Step 5 — Environment variables
In Render dashboard → Environment tab:

| Key | Value |
|-----|-------|
| SECRET_KEY | Click Generate |
| FLASK_DEBUG | false |
| UPLOAD_FOLDER | /tmp/resume_uploads |

### Step 6 — Deploy
Click Deploy. Render builds and gives you a live URL like:
https://resume-matcher.onrender.com

Every GitHub push auto-redeploys the app.

---

## Why gunicorn?

Flask's built-in server (python app.py) is for development only.
Gunicorn is the production WSGI server that:
- Spawns multiple worker processes (2 workers here)
- Handles concurrent requests
- Restarts workers if they crash

Request flow:
Browser → Render Load Balancer → Gunicorn (2 workers) → Flask app

---

## How the NLP Works

TF-IDF + Cosine Similarity (60% weight):
- Converts text into numerical vectors
- Cosine similarity measures how close job description and resume are

Skill Keyword Matching (40% weight):
- Scans both texts against 80+ tech/soft skills
- Score = skills candidate has divided by skills required

Final Score = (TF-IDF Score x 0.60) + (Skill Score x 0.40)

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Build fails on Render | Check Build Logs for package errors |
| App not starting | Confirm Procfile exists with correct gunicorn command |
| 502 Bad Gateway | App crashed — check Render Logs tab |
| Free tier slow first load | Free apps sleep after 15 min inactivity, wake-up takes ~30s |
