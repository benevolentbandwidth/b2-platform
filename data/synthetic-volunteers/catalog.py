"""Hand-built source catalog for the B2 synthetic volunteer dataset."""

RETRIEVED_AT = "2026-12-17"
ORG_URL = "https://github.com/benevolentbandwidth"

# ---------------------------------------------------------------------------
# Sources: one row per repository that was read.
# ---------------------------------------------------------------------------
SOURCES = [
    # source_id, repo, signals used
    ("SRC-01", "b2-ai-academy", "README session archive (4 sessions: GenAI bootcamp, impact dashboard, n8n agentic workflows); HTML; practice datasets folder"),
    ("SRC-02", "b2-platform-agents", "Repo description only (privacy-first 24/7 agents for nonprofit admin tasks); repo holds only LICENSE at read time"),
    ("SRC-03", "b2-platform", "README: WhatsApp channel adapter, guardrails (PII scrub, uncertain cases go to a person), router, agent/tool registry, GiveLight intake agent running, volunteer management agent next; Python; pytest; Cloud Build"),
    ("SRC-04", "delivery-optimizer", "README: C++ API (Conan/CMake), OSRM + VROOM routing, PostgreSQL async job API, Next.js UI, Docker Compose, ctest + HTTP integration tests"),
    ("SRC-05", "ecotag", "README: Node.js backend calling a vision-language model, React Native (Expo) mobile app, CO2 lifecycle calculation, EcoRating, mock mode, benchmarks.md; 7 open issues"),
    ("SRC-06", "the-real-cost-of-lending", "README: FastAPI on Cloud Run, agent orchestrator with skills (loan term extractor, NBFC verifier, rate calculator, red flag scanner, bookkeeping assistant), WhatsApp webhook placeholder, Gemini via Vertex AI"),
    ("SRC-07", "researchagent", "README: Streamlit app, arXiv fetch, Semantic Scholar 'Moneyball' ranking, multi-provider LLM (OpenAI/Gemini/Groq/local), daily corpus pipeline in GitHub Actions, pytest; 7 open issues"),
    ("SRC-08", "revive_recycle", "README: Flask backend, Streamlit MVP, Next.js web scaffold, Gemini Vision device detection, eBay/iFixit/Google Places APIs, stateless design; PRD and S2-S7 research docs; 75 open issues"),
    ("SRC-09", "secondlook", "README: privacy-preserving on-device mammogram triage prototype; Python, TensorFlow MobileNetV2, data pipeline (label mapping, preprocessing, splits), GCS + Vertex AI, pytest smoke tests"),
    ("SRC-10", "ultraprocessed", "README: Android app (Kotlin, Jetpack Compose), on-device ML Kit OCR, backend proxy to Vertex AI, NOVA classification, allergen flags, USDA barcode lookup; abuse controls listed as required hardening"),
    ("SRC-11", "b2-ai-academy/session-03/03_Practice_Datasets/ngo_volunteer_engagement.csv",
     "Aggregate only: 120 fictional volunteers, tenure-in-months histogram, 94% shift attendance, ~10.5 hours/month. Used to shape drop-off and engagement, not copied."),
]

# ---------------------------------------------------------------------------
# Shared skill taxonomy.
# ---------------------------------------------------------------------------
SKILLS = [
    # skill_id, name, category
    ("python", "Python", "language"),
    ("typescript", "TypeScript / JavaScript", "language"),
    ("cpp", "C++", "language"),
    ("kotlin_android", "Kotlin / Android", "mobile"),
    ("react_native", "React Native / Expo", "mobile"),
    ("web_frontend", "Web frontend (React / Next.js / Streamlit)", "frontend"),
    ("backend_api", "Backend APIs (FastAPI / Flask / Node)", "backend"),
    ("databases", "Databases (PostgreSQL)", "backend"),
    ("data_engineering", "Data pipelines", "data"),
    ("data_analysis", "Data analysis and dashboards", "data"),
    ("ml_modeling", "ML modeling (TensorFlow, classifiers)", "ml"),
    ("llm_apps", "LLM apps and prompting", "ml"),
    ("optimization", "Routing and optimization", "algorithms"),
    ("cloud_gcp", "Google Cloud (Cloud Run, Vertex AI, GCS)", "infra"),
    ("devops_ci", "DevOps and CI (Docker, GitHub Actions)", "infra"),
    ("testing", "Testing and QA", "quality"),
    ("security_privacy", "Security and privacy", "quality"),
    ("ux_design", "UX / UI design", "design"),
    ("accessibility", "Accessibility", "design"),
    ("documentation", "Documentation and technical writing", "docs"),
    ("research", "Product and domain research", "research"),
    ("teaching", "Curriculum and teaching", "education"),
]

# ---------------------------------------------------------------------------
# Projects. proposal_name is the name used in the team proposal; repo is the
# actual repository name in the org at read time.
# ---------------------------------------------------------------------------
PROJECTS = [
    dict(project_id="P01", proposal_name="ai-academy", repo="b2-ai-academy", source_id="SRC-01",
         theme="Nonprofit AI education and training",
         stack="HTML; slides and workbooks; n8n; CSV practice data",
         required=["teaching", "documentation"], nice=["data_analysis", "llm_apps", "ux_design"],
         max_active=5),
    dict(project_id="P02", proposal_name="platform-agents", repo="b2-platform-agents + b2-platform", source_id="SRC-02;SRC-03",
         theme="Agent platform and volunteer management",
         stack="Python; WhatsApp channel; Gemini; guardrails; Cloud Run; pytest",
         required=["python", "backend_api"], nice=["llm_apps", "security_privacy", "testing", "cloud_gcp"],
         max_active=8),
    dict(project_id="P03", proposal_name="delivery-optimizer", repo="delivery-optimizer", source_id="SRC-04",
         theme="Routing, optimization and APIs",
         stack="C++ (Conan/CMake); OSRM; VROOM; PostgreSQL; Next.js; Docker",
         required=["cpp", "optimization"], nice=["databases", "web_frontend", "devops_ci", "testing"],
         max_active=5),
    dict(project_id="P04", proposal_name="eco-tag", repo="ecotag", source_id="SRC-05",
         theme="Garment labels and carbon estimates",
         stack="Node.js backend; React Native (Expo); vision-language model",
         required=["typescript"], nice=["react_native", "backend_api", "llm_apps", "data_analysis", "ux_design"],
         max_active=6),
    dict(project_id="P05", proposal_name="real-cost-of-lending", repo="the-real-cost-of-lending", source_id="SRC-06",
         theme="Lending analysis and financial tools",
         stack="Python; FastAPI; Cloud Run; Gemini via Vertex AI",
         required=["python", "backend_api"], nice=["llm_apps", "research", "cloud_gcp", "testing"],
         max_active=5),
    dict(project_id="P06", proposal_name="research-agent", repo="researchagent", source_id="SRC-07",
         theme="Research-paper discovery and summarization",
         stack="Python; Streamlit; arXiv; Semantic Scholar; multi-provider LLM; GitHub Actions",
         required=["python"], nice=["llm_apps", "data_engineering", "web_frontend", "testing"],
         max_active=6),
    dict(project_id="P07", proposal_name="revive_recycle", repo="revive_recycle", source_id="SRC-08",
         theme="Electronics repair and recycling",
         stack="Python (Flask); Streamlit; Next.js; Gemini Vision; eBay / iFixit / Places APIs",
         required=["python"], nice=["backend_api", "web_frontend", "research", "ux_design"],
         max_active=7),
    dict(project_id="P08", proposal_name="second-look", repo="secondlook", source_id="SRC-09",
         theme="Privacy-first medical-imaging research",
         stack="Python; TensorFlow MobileNetV2; GCS; Vertex AI; pytest",
         required=["python", "ml_modeling"], nice=["data_engineering", "security_privacy", "cloud_gcp", "testing"],
         max_active=4),
    dict(project_id="P09", proposal_name="ultraprocessed", repo="ultraprocessed", source_id="SRC-10",
         theme="Food-label analysis",
         stack="Kotlin; Jetpack Compose; ML Kit OCR; backend proxy to Vertex AI",
         required=["kotlin_android"], nice=["backend_api", "security_privacy", "accessibility", "testing"],
         max_active=5),
]

# ---------------------------------------------------------------------------
# Tasks. origin:
#   readme_derived  - the work area is named in the repo README; the task
#                     wording, size and estimate are still synthetic.
#   synthetic       - invented for the dataset; not taken from any repo.
# Issue metadata was NOT used in this version.
# (task_id, project_id, title, required_skills, difficulty 1-3, est_hours, kind, origin)
# kind: code | docs | design | research | teaching
# ---------------------------------------------------------------------------
TASKS = [
    ("T001", "P01", "Turn the volunteer-engagement practice dataset into a guided exercise", ["teaching", "data_analysis"], 1, 6, "teaching", "readme_derived"),
    ("T002", "P01", "Write a beginner lab guide for building an n8n agent workflow", ["teaching", "documentation"], 2, 10, "teaching", "readme_derived"),
    ("T003", "P01", "Add alt text and accessible headings to session reference pages", ["accessibility", "documentation"], 1, 4, "docs", "synthetic"),
    ("T004", "P01", "Draft a session outline on evaluating LLM outputs for nonprofits", ["teaching", "llm_apps"], 2, 8, "teaching", "synthetic"),
    ("T005", "P01", "Build a sample impact dashboard notebook from session data", ["data_analysis", "python"], 2, 8, "code", "readme_derived"),

    ("T010", "P02", "Add unit tests for the PII-scrub guardrail", ["python", "testing", "security_privacy"], 2, 8, "code", "readme_derived"),
    ("T011", "P02", "Prototype a volunteer-management agent intent in the router", ["python", "llm_apps", "backend_api"], 3, 16, "code", "readme_derived"),
    ("T012", "P02", "Write a weekly-report parsing tool for the volunteer agent", ["python", "llm_apps"], 2, 10, "code", "synthetic"),
    ("T013", "P02", "Document the agent and tool registry for new contributors", ["documentation", "python"], 1, 5, "docs", "readme_derived"),
    ("T014", "P02", "Add a handoff-to-human path for sensitive volunteer messages", ["python", "security_privacy"], 3, 12, "code", "readme_derived"),
    ("T015", "P02", "Set up a Cloud Run staging deploy check", ["cloud_gcp", "devops_ci"], 2, 6, "code", "synthetic"),

    ("T020", "P03", "Add ctest coverage for the optimization job API", ["cpp", "testing"], 2, 8, "code", "readme_derived"),
    ("T021", "P03", "Benchmark VROOM solve times for 50-stop routes", ["optimization", "cpp"], 3, 12, "code", "readme_derived"),
    ("T022", "P03", "Build a route-map results view in the Next.js UI", ["web_frontend", "typescript"], 2, 10, "code", "readme_derived"),
    ("T023", "P03", "Index the job table for status lookups", ["databases"], 1, 4, "code", "synthetic"),
    ("T024", "P03", "Write a local setup guide for the routing stack", ["documentation", "devops_ci"], 1, 5, "docs", "synthetic"),

    ("T030", "P04", "Add a mock-mode fixture set for backend tests", ["typescript", "testing"], 1, 5, "code", "readme_derived"),
    ("T031", "P04", "Improve the closet comparison screen in the Expo app", ["react_native", "ux_design"], 2, 10, "code", "readme_derived"),
    ("T032", "P04", "Validate CO2 emission factors against benchmarks.md", ["data_analysis", "research"], 2, 8, "research", "readme_derived"),
    ("T033", "P04", "Retry and timeout handling for VLM calls", ["typescript", "backend_api"], 2, 6, "code", "synthetic"),
    ("T034", "P04", "Screen-reader labels for scan and results screens", ["react_native", "accessibility"], 1, 5, "code", "synthetic"),

    ("T040", "P05", "Implement the rate calculator skill endpoint", ["python", "backend_api"], 2, 10, "code", "readme_derived"),
    ("T041", "P05", "Draft red-flag rules for loan terms", ["research", "documentation"], 2, 8, "research", "readme_derived"),
    ("T042", "P05", "Add API tests for the health and skills endpoints", ["python", "testing"], 1, 5, "code", "readme_derived"),
    ("T043", "P05", "Prompt templates for the loan term extractor", ["llm_apps", "python"], 2, 8, "code", "readme_derived"),
    ("T044", "P05", "Write the WhatsApp webhook request schema", ["backend_api", "documentation"], 1, 4, "docs", "synthetic"),

    ("T050", "P06", "Add tests for papers too new for an impact score", ["python", "testing"], 1, 5, "code", "readme_derived"),
    ("T051", "P06", "Add a filter by arXiv category to the Streamlit UI", ["web_frontend", "python"], 1, 6, "code", "readme_derived"),
    ("T052", "P06", "Make the daily corpus pipeline retry on API errors", ["data_engineering", "devops_ci"], 2, 8, "code", "readme_derived"),
    ("T053", "P06", "Compare summary quality across LLM providers", ["llm_apps", "research"], 2, 10, "research", "synthetic"),
    ("T054", "P06", "Update the developer section of the README", ["documentation"], 1, 3, "docs", "synthetic"),

    ("T060", "P07", "Add iFixit guide lookup to the revive pipeline", ["python", "backend_api"], 2, 8, "code", "readme_derived"),
    ("T061", "P07", "Research repair prices for one more MVP device", ["research"], 1, 6, "research", "readme_derived"),
    ("T062", "P07", "Build the verdict comparison view", ["web_frontend", "ux_design"], 2, 10, "code", "readme_derived"),
    ("T063", "P07", "Tests for the recycle pipeline zip-code edge cases", ["python", "testing"], 1, 5, "code", "readme_derived"),
    ("T064", "P07", "Write a contributor guide for the failure taxonomy", ["documentation"], 1, 4, "docs", "synthetic"),
    ("T065", "P07", "Cache marketplace results per session", ["python", "backend_api"], 2, 6, "code", "synthetic"),

    ("T070", "P08", "Add a label-mapping round-trip test for a new dataset", ["python", "testing", "ml_modeling"], 2, 6, "code", "readme_derived"),
    ("T071", "P08", "Tune the quality-check gate thresholds", ["ml_modeling", "data_analysis"], 3, 12, "code", "readme_derived"),
    ("T072", "P08", "Document the patient-grouped split and why it prevents leakage", ["documentation", "security_privacy"], 1, 4, "docs", "readme_derived"),
    ("T073", "P08", "Script a Vertex AI training run with checkpoints", ["cloud_gcp", "ml_modeling"], 3, 14, "code", "readme_derived"),

    ("T080", "P09", "Rate limiting and abuse controls for the backend proxy", ["backend_api", "security_privacy"], 3, 12, "code", "readme_derived"),
    ("T081", "P09", "Compose UI tests for the allergen section", ["kotlin_android", "testing"], 2, 8, "code", "readme_derived"),
    ("T082", "P09", "TalkBack support for ingredient capsules", ["kotlin_android", "accessibility"], 2, 6, "code", "synthetic"),
    ("T083", "P09", "Handle USDA lookup failures gracefully", ["kotlin_android"], 1, 5, "code", "readme_derived"),
    ("T084", "P09", "Write the testing doc for contributors", ["documentation", "testing"], 1, 4, "docs", "readme_derived"),
]
