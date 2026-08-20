import { useMemo, useRef, useState } from "react";

const API_URL = "http://127.0.0.1:8000/api/analyze";
const ALLOWED_EXTENSIONS = [".pdf", ".docx", ".txt"];

function IconUpload() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 3v10m0-10 4 4m-4-4-4 4M5 14v4h14v-4" />
    </svg>
  );
}

function IconBrain() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M9 5a4 4 0 0 0-4 4v1a3 3 0 0 0 0 6v1a4 4 0 0 0 4 4h1M15 5a4 4 0 0 1 4 4v1a3 3 0 0 1 0 6v1a4 4 0 0 1-4 4h-1M12 4v16" />
    </svg>
  );
}

function IconTarget() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="8" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );
}

function IconSpark() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="m12 2 1.8 5.2L19 9l-5.2 1.8L12 16l-1.8-5.2L5 9l5.2-1.8L12 2Z" />
      <path d="m19 14 .8 2.4L22 17l-2.2.6L19 20l-.8-2.4L16 17l2.2-.6L19 14Z" />
    </svg>
  );
}

function IconAlert() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 9v4m0 4h.01M10.3 4.7 2.9 18a2 2 0 0 0 1.7 3h14.8a2 2 0 0 0 1.7-3L13.7 4.7a2 2 0 0 0-3.4 0Z" />
    </svg>
  );
}

function SectionCard({ title, icon, children, className = "" }) {
  return (
    <div className={`card ${className}`}>
      <div className="card-title">
        <span className="card-icon">{icon}</span>
        <h3>{title}</h3>
      </div>
      {children}
    </div>
  );
}

function SkillList({ title, items }) {
  return (
    <SectionCard title={title} icon={<IconSpark />}>
      {items.length === 0 ? (
        <p className="muted">No skills found.</p>
      ) : (
        <div className="chip-wrap">
          {items.map((skill) => (
            <span key={skill} className="chip">
              {skill}
            </span>
          ))}
        </div>
      )}
    </SectionCard>
  );
}

function SuggestionList({ items }) {
  return (
    <SectionCard title="Resume Improvement Suggestions" icon={<IconAlert />}>
      {items.length === 0 ? (
        <p className="muted">No suggestions available.</p>
      ) : (
        <ul className="suggestion-list">
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      )}
    </SectionCard>
  );
}

export default function App() {
  const [resumeText, setResumeText] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [uploadMessage, setUploadMessage] = useState("");
  const fileInputRef = useRef(null);

  const atsColor = useMemo(() => {
    if (!result) return "#f59e0b";
    if (result.ats_score >= 75) return "#16a34a";
    if (result.ats_score >= 45) return "#f59e0b";
    return "#ef4444";
  }, [result]);

  const handleFile = (file) => {
    if (!file) return;

    const extension = `.${file.name.split(".").pop().toLowerCase()}`;
    if (!ALLOWED_EXTENSIONS.includes(extension)) {
      setError("Unsupported file type. Please upload a PDF, DOCX, or TXT file.");
      setUploadMessage("");
      setSelectedFile(null);
      return;
    }

    setError("");
    setSelectedFile(file);
    setUploadMessage(`File selected successfully: ${file.name}. It will be used instead of pasted resume text.`);
  };

  const clearFile = () => {
    setSelectedFile(null);
    setUploadMessage("");
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);
    handleFile(event.dataTransfer.files?.[0]);
  };

  const handleAnalyze = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");
    setResult(null);

    if (!selectedFile && resumeText.trim().length < 20) {
      setError("Please paste resume text or upload a resume file.");
      return;
    }

    if (jobDescription.trim().length < 20) {
      setError("Please enter at least 20 characters in both fields.");
      return;
    }

    try {
      setLoading(true);
      const formData = new FormData();
      formData.append("resume_text", selectedFile ? "" : resumeText);
      formData.append("job_description", jobDescription);

      if (selectedFile) {
        formData.append("resume_file", selectedFile);
      }

      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Request failed");
      }

      setResult(data);
      setSuccess(data.message || "Analysis saved successfully.");
      if (data.uploaded_file_name) {
        setUploadMessage(`File processed successfully: ${data.uploaded_file_name}`);
      }
    } catch (err) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <div className="glow glow-a" />
      <div className="glow glow-b" />

      <main className="container">
        <section className="hero">
          <p className="badge">Beginner Project</p>
          <h1>AI Resume Analyzer</h1>
          <p>
            Paste your resume or upload a file, then compare it with a job description to get an ATS score.
          </p>
        </section>

        <form className="panel" onSubmit={handleAnalyze}>
          <div
            className={`upload-zone ${isDragging ? "dragging" : ""}`}
            onDragOver={(event) => {
              event.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            role="button"
            tabIndex={0}
            onKeyDown={(event) => {
              if (event.key === "Enter" || event.key === " ") {
                fileInputRef.current?.click();
              }
            }}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={(event) => handleFile(event.target.files?.[0])}
              hidden
            />
            <div className="upload-icon">
              <IconUpload />
            </div>
            <div>
              <strong>Drag and drop your resume here</strong>
              <p>PDF, DOCX, or TXT. Click to browse files.</p>
            </div>
            <div className="file-types">
              {ALLOWED_EXTENSIONS.map((type) => (
                <span key={type} className="chip chip-soft">
                  {type}
                </span>
              ))}
            </div>
          </div>

          <div className="file-row">
            <div>
              <span className="field-label">Selected Resume File</span>
              <p className="muted file-name">
                {selectedFile ? selectedFile.name : "No file selected"}
              </p>
            </div>
            {selectedFile && (
              <button type="button" className="secondary-button" onClick={clearFile}>
                Remove File
              </button>
            )}
          </div>

          {uploadMessage && <p className="alert success">{uploadMessage}</p>}

          <label>
            Resume Text
            <textarea
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              placeholder="Paste your full resume text here if you are not uploading a file..."
            />
            <span className="hint">
              If a file is uploaded, its content will be used instead of this text area.
            </span>
          </label>

          <label>
            Job Description
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the target job description here..."
            />
          </label>

          <button type="submit" disabled={loading}>
            {loading ? (
              <>
                <span className="spinner" aria-hidden="true" />
                Analyzing...
              </>
            ) : (
              <>
                <IconBrain />
                Analyze Resume
              </>
            )}
          </button>
        </form>

        {error && <p className="alert error">{error}</p>}
        {success && <p className="alert success">{success}</p>}

        {result && (
          <section className="results">
            <SectionCard title="ATS Score" icon={<IconTarget />} className="ats-card">
              <p className="score" style={{ color: atsColor }}>
                {result.ats_score}%
              </p>
              <div className="progress">
                <div
                  className="progress-fill"
                  style={{ width: `${result.ats_score}%`, backgroundColor: atsColor }}
                />
              </div>
            </SectionCard>

            <SectionCard title="Resume Source" icon={<IconUpload />}>
              <p className="muted">{result.uploaded_file_name || "Paste input used"}</p>
            </SectionCard>

            <SkillList title="Resume Skills" items={result.resume_skills} />
            <SkillList title="Job Skills" items={result.job_skills} />
            <SkillList title="Matched Skills" items={result.matched_skills} />
            <SkillList title="Missing Skills" items={result.missing_skills} />
            <SuggestionList items={result.suggestions} />
          </section>
        )}
      </main>
    </div>
  );
}
