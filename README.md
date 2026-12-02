# Ascend 3.0 · AI Placement Companion

A private career workspace for transparent resume alignment, wording review, application tracking and interview practice. No hiring promises or employer ATS simulation.

## Run on Windows (recommended local preview)

Prerequisites: Python 3.11+ and Node.js 22+. From PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:LOCAL_PREVIEW = "1"
.\.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. Create an account; the database starts empty. Keep the terminal open. Use Ctrl+C to stop. On macOS/Linux, replace the venv Python path with `.venv/bin/python` and use `LOCAL_PREVIEW=1 .venv/bin/python -m uvicorn server.app:app --host 127.0.0.1 --port 8000`.

The local preview includes a precompiled interface using a legacy React 16 runtime because the build environment had no npm access. It is intended strictly for loopback development and screenshots, not public hosting. Python packages must still be installed if absent. Node is used by the deterministic scoring engine, even in preview mode. `.docx` and `.pdf` work without extra tools; legacy `.doc` needs the `antiword` executable on PATH (included in the Dockerfile, not installed by pip). Prefer converting `.doc` to `.docx` on Windows.

## Modern React build (recommended for further development)

The source targets React 19, TypeScript, Vite and Tailwind CSS, with custom design tokens and components. It uses FastAPI + SQLite in place of TanStack Start and Lovable Cloud; no cloud account was provisioned. Internet access is needed for npm and pip installation. No lockfile was generated because the registry was inaccessible in the build environment; generate and commit one after dependency installation and audit.

```powershell
npm install
npm run build
Remove-Item Env:LOCAL_PREVIEW -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. For hot reload, use two terminals: run the API on port 8000 and `npm run dev` in the other. Open http://127.0.0.1:5173. Google OAuth is intended for the built single-origin server, not the split development server.

## Optional AI and Google sign-in

Environment variables are server-side; never put secrets in frontend code or commit them. `.env.example` is a reference, not automatically loaded. Set variables in your terminal or hosting platform.

```powershell
$env:AI_API_KEY = "YOUR_PROVIDER_KEY"
$env:AI_MODEL = "YOUR_AVAILABLE_MODEL_ID"
# Optional: $env:AI_BASE_URL = "https://api.openai.com/v1"
$env:GOOGLE_CLIENT_ID = "YOUR_GOOGLE_CLIENT_ID"
$env:GOOGLE_CLIENT_SECRET = "YOUR_GOOGLE_CLIENT_SECRET"
$env:APP_ORIGIN = "http://127.0.0.1:8000"
```

Register the exact callback URI `http://127.0.0.1:8000/api/auth/google/callback` (or your HTTPS domain) with Google OAuth. Use an authorized redirect URI accepted by your OAuth client. Google identity uses state, PKCE and verified userinfo; existing password accounts are not silently linked by email. With no AI credentials the UI clearly labels template-based suggestions/questions. When AI is enabled, selected resume lines and job skill names are sent to the configured provider after the user requests suggestions; basic contact redaction is applied but not guaranteed complete. Questions send the target role and selected skill names. Provider quality and credentials are not verified in this delivery.

## Features

- Email/password signup, login, logout, account deletion; optional Google OAuth.
- Text-based PDF/DOCX (and legacy DOC via antiword), 5 MiB maximum. Extracted resume sections and built-in skill aliases, raw text inspection. Original files are processed in memory and not retained; only extracted content is stored in the per-account database.
- Job description capture, required/preferred skills, experience and requirement parsing.
- Deterministic score, component breakdown, matched/missing skills, partial requirements and first eight missing skills.
- Original vs suggested text, explicit Save edit, Accept and Reject; never changes original resume.
- Application tracker with search, stage filter, deadline/company sort, notes, history, forward-only transitions and terminal stage locks. SQL triggers validate transitions and create history even for direct row updates (database administrators can still alter the database itself).
- Interview question generation or labeled templates, saved answers and session history.
- Real-record dashboard, analytics, responsive layouts, dark/light theme and keyboard focus styles.

## New in V3.0 — Cinematic experience

- Original blue-violet visual system with immersive gradient hero banners, orbital artwork, frosted glass, and six illustrated feature cards.
- Three manually selected hero slides link to career alignment, resume creation and interview preparation. No autoplay or background video.
- Animated page entrances, modal transitions, staggered feature cards, score bars and subtle hover interactions. The Motion button on the top bar/login page disables animations and transitions; the choice is stored locally. The system `prefers-reduced-motion` setting is also respected.
- Light theme and responsive desktop/mobile layouts remain available. All V2 career features and scoring rules remain unchanged. Original SVG artwork is embedded in the source; no external artwork or new dependency is required.
- V3 browser smoke test: `python tests/browser_smoke_v3.py` (requires Playwright and Chromium; set `CHROMIUM_PATH` if needed). It verifies hero selection, motion toggle, system reduced motion, theme switching, document saving/export, cover letters, learning goals, mobile navigation/overflow and logout using the existing ASGI request bridge. This does not verify real browser network/cookie behavior. Matching tests (7/7) and backend integration tests (2/2) passed. Live AI/OAuth, modern npm production build, Docker deployment, and public hosting remain unverified. No independent accessibility audit has been performed.
- Screenshots in `docs/screenshots` use fictional test data.

## New in V2.0 — Create & Grow

- **Resume & CV maker:** editable contact details, summary, skills, education, experience, projects, certifications, achievements, research/publications and languages. Resume and CV use different section order; three single-column visual styles (Classic, Modern and Executive). Live preview; PDF, DOCX and TXT exports use saved content and may paginate or wrap differently. Export has selectable text but no guarantee of compatibility with any specific ATS.
- **Writing assistant:** draft a professional summary from entered facts; rewrite selected sections; compare and edit suggestions before applying. Local template fallback is labeled as not AI. AI is optional and needs the server credentials below; outputs can be inaccurate and must be reviewed. Only selected evidence is sent, with basic contact redaction. The provider's data handling terms apply.
- **Cover letter studio:** select a saved job or enter company/role, add factual evidence, generate a draft, review and save it, and export to PDF/Word/text.
- **Skill roadmap:** choose a match analysis, add the first eight missing skills as optional goals, add custom learning tasks with dates and notes, and record completion. Completion is self-reported and is not a hiring prediction.
- **Private persistence:** new `career_docs` and `career_tasks` tables are created on startup without modifying old records; every new operation is scoped to the active user. Save drafts explicitly; navigation prompts before discarding unsaved changes. A generated document can be copied into Resume Studio for matching. Import from uploaded documents is best-effort and may omit unrecognized details.
- **Refined UI:** new dashboard launch cards, navigation group, responsive studio workspace, document preview and accessible keyboard focus. No external images or font downloads required.

PDF export uses ReportLab and embeds DejaVu Sans on common Linux systems, or Arial on Windows, when installed; fonts/glyph coverage varies. The Dockerfile includes DejaVu. Review documents with non-Latin scripts before submitting.

### Recommended workflow

1. Open **Resume & CV maker**, fill in factual details, select a style, and save.
2. Draft or rewrite sections with the writing assistant, reviewing suggestions before applying.
3. Export PDF or Word, or click **Save & use in match analysis** to create a resume snapshot in the matching workspace.
4. Add a target job, analyze the match, and create learning goals from missing skills.
5. Open **Cover letters**, choose the target role and enter your evidence. Generate, review, save and export.
6. Track the application and practice interview questions.

## Scoring

The authoritative engine is `src/lib/matching.ts` and `src/lib/skills.ts`. Python invokes the compiled Node CLI, so there is no second scoring implementation.

```
S = (2 × required matches + preferred matches) / (2 × required count + preferred count)
E = min(1, explicit resume years / required job years)
R = mean of requirement evidence coverage
Overall = round(100 × (0.60 S + 0.25 E + 0.15 R))
```

If a component has no identifiable criteria, omit it and proportionally normalize the remaining weights. If none are identifiable, return no score. If experience is requested but the resume has no explicit years, the component has zero evidence (not verified zero years). Requirement coverage uses token overlap blended with recognized skill coverage, capped by experience coverage when applicable. The statuses are matched (≥75%), partial (25–74%) and missing (<25%). The weights and thresholds are unvalidated design assumptions. The parser does not calculate employment date ranges, distinguish every natural-language qualifier, infer skills outside the built-in dictionary, or prove qualification. The score is not an ATS or hiring probability.

## Architecture

```mermaid
flowchart LR
  U[Browser / React UI] -->|Same-origin JSON, cookie| A[FastAPI]
  A --> P[PDF / DOCX / DOC parser]
  P --> M[TypeScript scoring CLI / Node]
  A --> M
  A --> D[(SQLite private records)]
  A -->|Optional selected text| AI[AI provider]
  A -->|Optional OAuth| G[Google identity]
  D --> H[Stage validation + history triggers]
```

```mermaid
erDiagram
  USERS ||--o{ RESUMES : owns
  USERS ||--o{ JOBS : owns
  USERS ||--o{ APPLICATIONS : owns
  USERS ||--o{ INTERVIEWS : owns
  USERS ||--o{ SESSIONS : authenticates
  USERS ||--o{ CAREER_DOCS : owns
  USERS ||--o{ CAREER_TASKS : owns
  RESUMES ||--o{ ANALYSES : input
  JOBS ||--o{ ANALYSES : input
  ANALYSES ||--o{ SUGGESTIONS : generates
  APPLICATIONS ||--o{ HISTORY : records
```

### Folder structure

```
src/main.tsx                React workspace and all pages
src/style.css               Premium responsive design system
src/lib/matching.ts         Authoritative deterministic scoring
src/lib/skills.ts           Shared skill aliases
src/lib/cli.ts              Node JSON input/output bridge
server/app.py               API, auth, parsing, database, integrations
server/career.py            Career drafts, AI writing, exports and learning goals
scripts/build-preview.cjs   Rebuild offline preview after installing TypeScript
server/matching/            Precompiled matching engine
preview/                    Local-only precompiled browser preview
tests/                      Matching unit tests and API integration test
Dockerfile / compose.yaml   Container configuration (not run here)
```

## API docs and tests

Swagger UI: http://127.0.0.1:8000/api/docs; OpenAPI JSON: `/api/openapi.json`. For write calls include `X-Workspace-Request: 1` and a valid session cookie. Disable interactive docs for a public environment with `ENABLE_DOCS=0` if desired. The OpenAPI schema is generated by FastAPI; cookie auth and CSRF header are described here rather than automatically exposed as a Swagger authorization scheme.

```powershell
npm test
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_*.py'
```

Verified: seven deterministic scoring tests and two multi-assertion integration tests covering signup/login/logout, PDF/DOCX parsing, blank/oversized upload rejection, job and score generation, suggestion edit, application forward and direct-update history, terminal rejection, interview persistence, record isolation and account deletion. Browser smoke test used a local test bridge due to managed browser navigation restrictions; signup, Word upload, job capture, analysis and suggestion generation were reached. V2 browser smoke test also used an ASGI request bridge with the actual bundled React code and backend routes: tested resume editing/saving, PDF browser download, cover-letter draft application and save, learning-task completion, mobile navigation and horizontal overflow. Backend tests additionally verify summary drafting, PDF/DOCX/TXT contents and ownership. This bridge does not verify normal browser network/cookie behavior. Screenshots contain fictitious data only. The modern npm build (registry unavailable), live provider calls, Google sign-in, Docker and public deployment were not verified.

## Docker / deployment

```bash
docker compose up --build
```

Default binds localhost only. Set `APP_ORIGIN` to your exact public HTTPS origin, use a reverse proxy with HTTPS, persist `/app/data`, and configure production secrets in the host. The Dockerfile uses the modern React build, not legacy preview. Before internet exposure add verified email/password reset, durable distributed rate limiting, malware/sandbox handling and reverse-proxy request limits, backups and restore tests, log monitoring, a complete dependency audit, browser E2E tests, accessibility review and an independent security review. SQLite is suited to a single instance; use a managed database and proper deployment architecture for multi-instance hosting. Data is not encrypted at rest by the application; use encrypted host storage. Deletion removes active rows, but backups and SQLite free pages may retain historical bytes. No security certification is claimed.

## License / dependencies

Application source is supplied to the requester for their project. Third-party dependencies retain their own licenses. The optional preview includes React/ReactDOM MIT-licensed UMD files; see `preview/THIRD_PARTY_LICENSE.txt`.
