// ============================================================
//  main.js  —  Frontend Logic
//  Talks to the Flask backend (app.py) via fetch()
// ============================================================

// Stores all candidates added in bulk mode
let candidates = [];


// ============================================================
//  TAB SWITCHING
// ============================================================
function switchTab(tab) {
  document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
  document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
  document.getElementById("tab-"   + tab).classList.add("active");
  document.getElementById("panel-" + tab).classList.add("active");
}


// ============================================================
//  LOAD EXAMPLE DATA
// ============================================================
function loadExample() {
  document.getElementById("jd-text").value =
`We are looking for a Python Developer to join our data science team.

Required Skills:
- Python (3+ years)
- Machine learning with scikit-learn or TensorFlow
- Data analysis using pandas and numpy
- SQL and MySQL databases
- Data visualization (matplotlib, seaborn)
- Git version control

Good to have:
- Flask or Django web framework
- Cloud experience (AWS / GCP)
- NLP or text processing
- Docker
- Strong communication and teamwork`;

  document.getElementById("resume-text").value =
`RAHUL VERMA
Email: rahul@email.com

SKILLS
- Python (4 years), SQL, JavaScript
- pandas, numpy, matplotlib, seaborn, scikit-learn
- Git, Jupyter Notebook, MySQL, Flask
- Teamwork, communication, problem solving

EXPERIENCE
Data Analyst — TechSolutions Pvt Ltd (2 years)
- Cleaned and analyzed large datasets using Python and pandas
- Built dashboards using matplotlib and seaborn
- Wrote SQL queries for business reporting
- Worked with cross-functional teams

EDUCATION
B.Tech Computer Science — VIT University 2022

PROJECTS
1. Customer Churn Prediction — scikit-learn, pandas, Python
2. Sales Dashboard — Python, matplotlib, MySQL
3. Student Performance Analyzer — pandas, seaborn`;
}


// ============================================================
//  CLEAR FORMS
// ============================================================
function clearSingle() {
  document.getElementById("jd-text").value      = "";
  document.getElementById("resume-text").value  = "";
  document.getElementById("resume-file").value  = "";
  document.getElementById("file-name").textContent = "";
  document.getElementById("single-result").innerHTML = "";
}

function clearBulk() {
  candidates = [];
  document.getElementById("bulk-jd").value   = "";
  document.getElementById("bulk-result").innerHTML = "";
  renderCandidateList();
}


// ============================================================
//  FILE UPLOAD HANDLER
// ============================================================
function handleFileSelect(input) {
  const fileName = input.files[0] ? input.files[0].name : "";
  document.getElementById("file-name").textContent = fileName ? "✓ " + fileName : "";
  // Clear text area if file is selected
  if (fileName) {
    document.getElementById("resume-text").value = "";
  }
}


// ============================================================
//  COLOR HELPER
// ============================================================
function scoreColor(score) {
  if (score >= 75) return "#2d9e1f";
  if (score >= 50) return "#d97706";
  return "#dc2626";
}

function recClass(rec) {
  if (rec === "Strongly Recommend") return "rec-strong";
  if (rec === "Recommend")          return "rec-yes";
  if (rec === "Maybe")              return "rec-maybe";
  return "rec-no";
}


// ============================================================
//  SINGLE RESUME — ANALYZE
// ============================================================
async function analyzeSingle() {
  const jd          = document.getElementById("jd-text").value.trim();
  const resumeText  = document.getElementById("resume-text").value.trim();
  const resumeFile  = document.getElementById("resume-file").files[0];

  if (!jd) { showError("single-result", "Please paste the job description."); return; }
  if (!resumeText && !resumeFile) {
    showError("single-result", "Please paste the resume text OR upload a PDF/TXT file.");
    return;
  }

  // Show loading
  const btn = document.getElementById("analyze-btn");
  btn.disabled    = true;
  btn.textContent = "Analyzing...";
  document.getElementById("single-result").innerHTML =
    `<div class="loading"><span class="spinner"></span>Running NLP analysis...</div>`;

  try {
    // Build form data (supports both text and file)
    const formData = new FormData();
    formData.append("job_description", jd);

    if (resumeFile) {
      formData.append("resume_file", resumeFile);
    } else {
      formData.append("resume_text", resumeText);
    }

    // Call Flask backend
    const response = await fetch("/analyze", { method: "POST", body: formData });
    const result   = await response.json();

    if (result.error) { showError("single-result", result.error); return; }

    renderSingleResult(result);

  } catch (err) {
    showError("single-result", "Something went wrong. Make sure app.py is running.");
  }

  btn.disabled    = false;
  btn.textContent = "Analyze Match";
}


// ============================================================
//  RENDER SINGLE RESULT
// ============================================================
function renderSingleResult(r) {
  const color = scoreColor(r.score);
  const rc    = recClass(r.recommendation);

  document.getElementById("single-result").innerHTML = `
    <div class="result-card">

      <!-- Overall score -->
      <div class="score-section">
        <div class="score-number" style="color:${color}">${r.score}%</div>
        <div class="score-bar-wrap">
          <div class="score-bar" style="width:${r.score}%; background:${color}"></div>
        </div>
        <div class="score-sub">Overall match score</div>

        <!-- Score breakdown -->
        <div class="score-breakdown">
          <div class="score-sub-card">
            <div class="sub-num" style="color:${color}">${r.tfidf_score}%</div>
            <div class="sub-label">Text Similarity<br>(TF-IDF)</div>
          </div>
          <div class="score-sub-card">
            <div class="sub-num" style="color:${color}">${r.skill_score}%</div>
            <div class="sub-label">Skill Match<br>(Keyword)</div>
          </div>
          <div class="score-sub-card">
            <div class="sub-num">${r.matched_skills.length}</div>
            <div class="sub-label">Skills<br>Matched</div>
          </div>
          <div class="score-sub-card">
            <div class="sub-num" style="color:#dc2626">${r.missing_skills.length}</div>
            <div class="sub-label">Skills<br>Missing</div>
          </div>
        </div>
      </div>

      <!-- Skills -->
      <div class="analysis-grid">
        <div>
          <div class="section-title">Matched Skills (${r.matched_skills.length})</div>
          <div class="tags">
            ${r.matched_skills.length > 0
              ? r.matched_skills.map(s => `<span class="tag tag-match">${s}</span>`).join("")
              : `<span style="color:#aaa; font-size:13px;">No skill keywords matched</span>`}
          </div>
        </div>
        <div>
          <div class="section-title">Missing Skills (${r.missing_skills.length})</div>
          <div class="tags">
            ${r.missing_skills.length > 0
              ? r.missing_skills.map(s => `<span class="tag tag-missing">${s}</span>`).join("")
              : `<span style="color:#2d9e1f; font-size:13px;">No missing skills detected!</span>`}
          </div>
        </div>
      </div>

      <!-- Recommendation -->
      <div class="rec-row">
        <div class="section-title" style="margin:0">Recommendation:</div>
        <span class="rec-badge ${rc}">${r.recommendation}</span>
      </div>

    </div>
  `;
}


// ============================================================
//  BULK MODE — MODAL
// ============================================================
function openModal()  { document.getElementById("modal-bg").classList.add("open"); }
function closeModal() {
  document.getElementById("modal-bg").classList.remove("open");
  document.getElementById("m-name").value   = "";
  document.getElementById("m-role").value   = "";
  document.getElementById("m-resume").value = "";
}
function closeModalBg(e) {
  if (e.target === document.getElementById("modal-bg")) closeModal();
}

function addCandidate() {
  const name   = document.getElementById("m-name").value.trim();
  const role   = document.getElementById("m-role").value.trim();
  const resume = document.getElementById("m-resume").value.trim();

  if (!name)   { alert("Please enter candidate name.");   return; }
  if (!resume) { alert("Please paste the resume text.");  return; }

  candidates.push({ name, role: role || "Candidate", resume_text: resume,
                    score: null, matched_skills: [], missing_skills: [] });
  renderCandidateList();
  closeModal();
}

function removeCandidate(i) {
  candidates.splice(i, 1);
  renderCandidateList();
  document.getElementById("bulk-result").innerHTML = "";
}

function renderCandidateList() {
  const list = document.getElementById("candidates-list");
  if (candidates.length === 0) { list.innerHTML = ""; return; }

  list.innerHTML = candidates.map((c, i) => `
    <div class="candidate-card">
      <div class="rank-badge ${i === 0 && c.score !== null ? 'top' : ''}">${i+1}</div>
      <div class="cand-info">
        <div class="cand-name">${c.name}</div>
        <div class="cand-role">${c.role}</div>
      </div>
      ${c.score !== null
        ? `<div class="cand-score" style="color:${scoreColor(c.score)}">${c.score}%</div>`
        : ""}
      <button class="btn-secondary" style="padding:6px 14px;font-size:12px"
              onclick="removeCandidate(${i})">Remove</button>
    </div>
  `).join("");
}


// ============================================================
//  BULK MODE — RANK ALL
// ============================================================
async function rankAll() {
  const jd = document.getElementById("bulk-jd").value.trim();

  if (!jd) { showError("bulk-result", "Please paste a job description."); return; }
  if (candidates.length === 0) {
    showError("bulk-result", "Please add at least one candidate first.");
    return;
  }

  const btn = document.getElementById("rank-btn");
  btn.disabled    = true;
  btn.textContent = "Ranking...";
  document.getElementById("bulk-result").innerHTML =
    `<div class="loading"><span class="spinner"></span>Ranking ${candidates.length} candidate(s)...</div>`;

  try {
    const response = await fetch("/rank", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ job_description: jd, candidates })
    });

    const data = await response.json();
    if (data.error) { showError("bulk-result", data.error); return; }

    // Update candidates array with results
    candidates = data.ranked.map(r => ({
      name:           r.name,
      role:           r.role,
      resume_text:    candidates.find(c => c.name === r.name)?.resume_text || "",
      score:          r.score,
      matched_skills: r.matched_skills,
      missing_skills: r.missing_skills,
      recommendation: r.recommendation,
      tfidf_score:    r.tfidf_score,
      skill_score:    r.skill_score,
    }));

    renderCandidateList();
    renderBulkResult();

  } catch (err) {
    showError("bulk-result", "Error calling the server. Make sure app.py is running.");
  }

  btn.disabled    = false;
  btn.textContent = "Rank All Candidates";
}


// ============================================================
//  RENDER BULK RESULT
// ============================================================
function renderBulkResult() {
  const rows = candidates.map((c, i) => `
    <div style="display:flex;align-items:flex-start;gap:14px;padding:16px 0;
         ${i > 0 ? 'border-top:1.5px solid #eee;' : ''}">
      <div class="rank-badge ${i === 0 ? 'top' : ''}" style="margin-top:2px;flex-shrink:0">${i+1}</div>
      <div style="flex:1;min-width:0">
        <div style="display:flex;align-items:baseline;gap:10px;flex-wrap:wrap">
          <span style="font-size:15px;font-weight:800">${c.name}</span>
          <span style="font-size:13px;color:#888">${c.role}</span>
          <span style="font-size:24px;font-weight:900;color:${scoreColor(c.score)};margin-left:auto">
            ${c.score}%
          </span>
        </div>
        <div style="display:flex;gap:10px;font-size:12px;color:#888;margin:4px 0 10px">
          <span>Text similarity: <strong>${c.tfidf_score}%</strong></span>
          <span>Skill match: <strong>${c.skill_score}%</strong></span>
          <span class="rec-badge ${recClass(c.recommendation)}"
                style="font-size:11px;padding:2px 10px">${c.recommendation}</span>
        </div>
        <div class="tags">
          ${c.matched_skills.slice(0,6).map(s => `<span class="tag tag-match">${s}</span>`).join("")}
          ${c.missing_skills.slice(0,4).map(s => `<span class="tag tag-missing">${s}</span>`).join("")}
        </div>
      </div>
    </div>
  `).join("");

  document.getElementById("bulk-result").innerHTML = `
    <div class="result-card">
      <div class="section-title" style="margin-bottom:16px">
        Ranked Results — ${candidates.length} Candidates
      </div>
      ${rows}
    </div>
  `;
}


// ============================================================
//  HELPER — Show error message
// ============================================================
function showError(id, msg) {
  document.getElementById(id).innerHTML = `<div class="error-msg">${msg}</div>`;
}
