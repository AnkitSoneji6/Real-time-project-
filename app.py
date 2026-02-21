import streamlit as st
import streamlit.components.v1 as components
import time
from utils import extract_text_from_pdf, send_email
from agents import configure_gemini, parse_resume, discover_jobs, generate_cover_letter, generate_interview_questions

# --- Page Config & Styles ---
st.set_page_config(page_title="AI Job Application Ecosystem", page_icon="🌊", layout="wide")

def load_css():
    try:
        with open("style.css", "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()

# --- Session State Management ---
if "logs" not in st.session_state:
    st.session_state.logs = []
if "jobs_identified" not in st.session_state:
    st.session_state.jobs_identified = 0
if "successful_dispatches" not in st.session_state:
    st.session_state.successful_dispatches = 0
if "api_fallbacks" not in st.session_state:
    st.session_state.api_fallbacks = 0
if "resume_parsed" not in st.session_state:
    st.session_state.resume_parsed = False
if "parsed_data" not in st.session_state:
    st.session_state.parsed_data = {}

def add_log(message, level="info"):
    timestamp = time.strftime("%H:%M:%S")
    st.session_state.logs.append({"time": timestamp, "message": message, "level": level})

# --- Sidebar Security & Config ---
st.sidebar.title("Security & Config 🔒")

# Secret-First approach for API Key
try:
    api_key = st.secrets.get("GEMINI_API_KEY", None)
except Exception:
    api_key = None

if not api_key:
    api_key = st.sidebar.text_input("Gemini API Key", value="AIzaSyBYgdVsLdM9G4AYeH3Fu2-COVJd-yglEBA", type="password")

if api_key:
    configure_gemini(api_key)

st.sidebar.subheader("SMTP Configuration")
user_email = st.sidebar.text_input("Email Address", value="asoneji518@gmail.com")
app_password = st.sidebar.text_input("App Password", value="wgln rleu lihk oxzz", type="password")

st.sidebar.subheader("Manual Overrides")
manual_role_input = st.sidebar.text_input("Override Role (Optional)", placeholder="e.g. Data Scientist")
preferred_location = st.sidebar.text_input("Preferred Location", value="Remote")

st.sidebar.divider()
st.sidebar.title("📊 Track Record")
st.sidebar.metric("Jobs Identified", st.session_state.jobs_identified)
st.sidebar.metric("Successful Dispatches", st.session_state.successful_dispatches)
st.sidebar.metric("API Fallbacks", st.session_state.api_fallbacks)

# --- UI Layout Architecture ---

# Dashboard Header
st.markdown("""
<div class="header-container">
    <h1>TOPS Technologies</h1>
    <p>⚡ Agentic AI Job Application Ecosystem</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# Main App Logic
st.markdown("### 📄 1. Intelligent Parsing")
uploaded_file = st.file_uploader("Upload your Resume (PDF)", type=["pdf"])

if uploaded_file is not None and not st.session_state.resume_parsed:
    if st.button("Start Agentic Workflow", type="primary"):
        if not api_key:
            st.error("Please provide a Gemini API Key in the sidebar.")
            st.stop()
            
        add_log("Starting Intelligent Parsing...", "info")
        pdf_bytes = uploaded_file.read()
        resume_text = extract_text_from_pdf(pdf_bytes)
        
        if resume_text.startswith("Error"):
            add_log(f"PDF Extraction Failed: {resume_text}", "error")
        else:
            add_log("Extracting details via Gemini...", "info")
            parsed_data = parse_resume(resume_text)
            
            if "error" in parsed_data:
                if parsed_data["error"] == "Quota Exceeded":
                    st.session_state.api_fallbacks += 1
                    add_log("Gemini API Quota Exceeded during parsing. Using Fallback.", "warning")
                else:
                    add_log(f"Parsing error: {parsed_data['error']}", "error")
                    
            # Override Logic
            final_role = manual_role_input if manual_role_input else parsed_data.get("role", "Software Engineer")
            skills = parsed_data.get("skills", ["Python", "Problem Solving"])
            
            st.session_state.parsed_data = {
                "role": final_role,
                "skills": skills,
                "pdf_bytes": pdf_bytes,
                "filename": uploaded_file.name
            }
            st.session_state.resume_parsed = True
            add_log(f"Parsing Complete. Identified Role: {final_role}", "success")
            st.rerun()

if st.session_state.resume_parsed:
    st.markdown("### 🔍 2. Simulated Discovery & Dispatch")
    parsed_data = st.session_state.parsed_data
    
    st.info(f"**Target Role:** {parsed_data['role']} | **Core Skills:** {', '.join(parsed_data['skills'])}")
    
    if st.button("Find Jobs & Dispatch Applications", type="primary"):
        add_log("Starting Simulated Discovery...", "info")
        jobs = discover_jobs(parsed_data['role'], preferred_location)
        
        if not jobs:
            add_log("Failed to discover jobs. Output was empty.", "error")
            st.session_state.api_fallbacks += 1
        else:
            st.session_state.jobs_identified += len(jobs)
            add_log(f"Discovered {len(jobs)} opportunities.", "success")
            
            # The Dispatch Loop
            for i, job in enumerate(jobs):
                add_log(f"Processing Job {i+1}: {job['role']} at {job['company']}", "info")
                
                # Generate Cover Letter
                cover_letter = generate_cover_letter(parsed_data['skills'], job['company'], job['role'])
                if "Fallback" in cover_letter or "[Candidate]" in cover_letter:
                    st.session_state.api_fallbacks += 1
                    add_log("Used Fallback Template for Cover Letter.", "warning")
                
                # Send Email
                add_log(f"Dispatching email to {job['email']}...", "info")
                success, msg = send_email(
                    to_email=job['email'],
                    subject=f"Application for {job['role']} - {parsed_data['role']}",
                    body=cover_letter,
                    attachment_bytes=parsed_data['pdf_bytes'],
                    attachment_name=parsed_data['filename'],
                    user_email=user_email,
                    app_password=app_password
                )
                
                if success:
                    st.session_state.successful_dispatches += 1
                    add_log(f"Successfully dispatched to {job['company']}", "success")
                else:
                    if "Authentication Error" in msg:
                        st.sidebar.error("SMTP Authentication Error. Check App Password.")
                    add_log(f"Dispatch failed: {msg}", "error")
                
                # Rate Limiting (20 seconds) between emails as per spec
                if i < len(jobs) - 1:
                    add_log("Rate limiting: Waiting 20 seconds before next dispatch...", "info")
                    
                    # Update logs visually mid-loop since we are sleeping
                    st.session_state["_placeholder"] = True 
                    time.sleep(20)
                    
            add_log("Dispatch Loop Complete.", "success")
            
            # Post-Process Value
            add_log("Generating Interview Preparation Questions...", "info")
            questions = generate_interview_questions(parsed_data['role'])
            if "Fallback" in questions:
                st.session_state.api_fallbacks += 1
                
            st.markdown("### 💡 Interview Preparation Questions")
            st.markdown(questions)
            
        if st.button("Reset Workflow"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

st.divider()

# --- Execution Logs ---
st.markdown("### 💻 Execution Logs")

# We use an iframe component with JS to ensure auto-scroll behavior for the terminal
log_content = ""
for log in st.session_state.logs:
    log_content += f'<p><span class="log-time">[{log["time"]}]</span> <span class="log-{log["level"]}">{log["message"]}</span></p>'

html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
    body {{
        margin: 0; padding: 0;
        font-family: 'Courier New', Courier, monospace;
        font-weight: 600; font-size: 14px;
        background: transparent;
    }}
    .terminal-log {{
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 2px solid rgba(26, 35, 126, 0.2);
        border-radius: 12px;
        padding: 20px;
        height: 310px;
        overflow-y: auto;
        color: #1a237e;
        box-sizing: border-box;
    }}
    .terminal-log p {{ margin: 4px 0; }}
    .log-time {{ color: #0288d1; margin-right: 8px; }}
    .log-success {{ color: #2e7d32; }}
    .log-error {{ color: #c62828; }}
    .log-info {{ color: #1a237e; }}
    .log-warning {{ color: #f57f17; }}
</style>
</head>
<body>
    <div class="terminal-log" id="terminal">
        {log_content}
    </div>
    <script>
        var term = document.getElementById("terminal");
        term.scrollTop = term.scrollHeight;
    </script>
</body>
</html>
"""

components.html(html_code, height=350)
