# ============================================================
#  app.py  —  Flask Web Application (Production Ready)
#  Resume Screening & Job Matching System
#
#  Local dev : python app.py
#  Production: gunicorn is used via Procfile (Render reads it)
# ============================================================

import os
import uuid
from flask import Flask, render_template, request, jsonify
from matcher import analyze_match, rank_candidates
from pdf_reader import extract_text_from_file

# ---- Create Flask app ----
app = Flask(__name__)

# ---- Secret key ----
# On Render: set SECRET_KEY as an Environment Variable in the dashboard.
# Locally: falls back to a dev default (never use this default in prod).
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")

# ---- Upload folder ----
# Render's free tier has an ephemeral filesystem — /tmp is safe for temp files.
# Locally it just creates an 'uploads' folder in the project directory.
UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "/tmp/resume_uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ---- Max upload size: 5 MB ----
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Allowed resume file types
ALLOWED_EXTENSIONS = {"pdf", "txt"}


def allowed_file(filename):
    """Return True only if the file has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ============================================================
#  HEALTH CHECK
#  Render pings /health after every deploy to confirm the app
#  started successfully. Must return HTTP 200.
# ============================================================
@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


# ============================================================
#  HOME PAGE
# ============================================================
@app.route("/")
def index():
    return render_template("index.html")


# ============================================================
#  ROUTE 1: Analyze single resume
#  POST /analyze
# ============================================================
@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Accepts job description + resume (text or file upload).
    Runs NLP analysis and returns JSON result.
    """
    job_description = request.form.get("job_description", "").strip()

    if not job_description:
        return jsonify({"error": "Job description is required."}), 400

    resume_text = ""

    # --- File upload path ---
    if "resume_file" in request.files and request.files["resume_file"].filename != "":
        file = request.files["resume_file"]

        if not allowed_file(file.filename):
            return jsonify({"error": "Only PDF and TXT files are supported."}), 400

        # Use a UUID filename to avoid collisions on the server
        ext      = file.filename.rsplit(".", 1)[1].lower()
        safe_name = f"{uuid.uuid4().hex}.{ext}"
        filepath  = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
        file.save(filepath)

        resume_text = extract_text_from_file(filepath)

        # Always clean up temp file
        try:
            os.remove(filepath)
        except OSError:
            pass

        if not resume_text:
            return jsonify({"error": "Could not read the file. Try pasting the text instead."}), 400

    else:
        resume_text = request.form.get("resume_text", "").strip()

    if not resume_text:
        return jsonify({"error": "Resume text or file is required."}), 400

    result = analyze_match(job_description, resume_text)
    return jsonify(result)


# ============================================================
#  ROUTE 2: Rank multiple candidates
#  POST /rank
# ============================================================
@app.route("/rank", methods=["POST"])
def rank():
    """
    Accepts job description + list of candidates (JSON body).
    Returns candidates sorted by match score.

    Expected body:
    {
        "job_description": "...",
        "candidates": [
            { "name": "Alice", "role": "Dev", "resume_text": "..." }
        ]
    }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON data received."}), 400

    job_description = data.get("job_description", "").strip()
    candidates      = data.get("candidates", [])

    if not job_description:
        return jsonify({"error": "Job description is required."}), 400
    if not candidates:
        return jsonify({"error": "At least one candidate is required."}), 400

    for i, c in enumerate(candidates):
        if not c.get("name"):
            return jsonify({"error": f"Candidate {i+1} is missing a name."}), 400
        if not c.get("resume_text"):
            return jsonify({"error": f"Candidate '{c.get('name')}' is missing resume text."}), 400

    ranked = rank_candidates(job_description, candidates)
    return jsonify({"ranked": ranked})


# ============================================================
#  ERROR HANDLERS — return JSON instead of HTML error pages
# ============================================================
@app.errorhandler(413)
def file_too_large(e):
    return jsonify({"error": "File is too large. Maximum size is 5 MB."}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Route not found."}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error."}), 500


# ============================================================
#  LOCAL DEV ENTRY POINT
#  In production, gunicorn runs the app — this block is ignored.
#  gunicorn command: gunicorn app:app --bind 0.0.0.0:$PORT
# ============================================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print(f"\n{'='*50}")
    print(f"  Resume Screening System running on port {port}")
    print(f"  Open: http://127.0.0.1:{port}")
    print(f"{'='*50}\n")
    app.run(host="0.0.0.0", port=port, debug=debug)
