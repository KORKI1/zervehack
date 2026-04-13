# Zerve Platform Integration Guide

> Research conducted for ZerveHack 2026 submission
> Last updated: 2026-04-11

## 1. What is Zerve?

Zerve is an AI-native data science platform that combines three components in one workspace:

- **Agentic AI**: A context-aware agent that understands your schema, prior analyses, hypotheses, and results. It can autonomously pull data, clean it, run segmentation, generate visualizations, and schedule workflows.
- **Notebook/Canvas environment**: Two UI modes — "Canvas" (visual, block-based workflow graph) and "Notebook" (linear, code-first like Jupyter). Both support Python, R, and SQL in the same project.
- **Integrated deployment layer**: Deploy REST APIs, web apps (Streamlit/Gradio/Flask/Dash), and scheduled jobs directly from the notebook — no separate infrastructure, YAML, or CLI required.

### Zerve vs. Jupyter

| Feature | Zerve | Jupyter |
|---|---|---|
| Native AI agent | Yes (context-aware) | No |
| Deployment | One-click (API/App/Job) | Requires separate tools |
| Environment | Managed cloud container | Local kernel |
| Parallel execution | Yes (block-level) | No (sequential) |
| Real-time collaboration | Yes | No |
| Language interop | Python + R + SQL | Single kernel per notebook |
| Dependency management | Per-project virtual env (UI) | Manual requirements.txt |

### Zerve Agents

The agent monitors your data context, hypotheses, and results across sessions. It can:
- Explore datasets and infer schema automatically
- Execute iterative analysis (run → fix → rerun until complete)
- Select and configure deployment frameworks automatically
- Write entrypoint code for API/App deployments

Interaction is conversational — you describe what you need in natural language, and the agent generates and runs the code.

---

## 2. Deployment Workflow for This Project

All deployment steps happen inside the Zerve web platform (app.zerve.ai). There is no local CLI deployment command.

### Step 1: Create a Public Zerve Project

1. Sign up or log in at https://app.zerve.ai
2. Create a new project (Canvas or Notebook view)
3. Build your analysis using Python/SQL code blocks
4. Add required packages via the Requirements UI panel (not requirements.txt — done through the platform interface)
5. Run all blocks to verify zero errors
6. Click **Share** / **Publish** to make the project public
7. Copy the resulting public URL: `https://zerve.ai/gallery/[UUID]`

This public URL is the "Public Zerve Project" required for submission.

### Step 2: Deploy as API (Bonus — improves score)

API deployment requires three block types in the Deployment layer:

1. **API Controller block**: Set DNS name and API key
2. **API Route block**: Set route name (e.g., `/predict`) and HTTP method (POST)
3. **Code blocks**: The logic blocks to execute, referenced from the Development layer

The `variable()` function passes outputs from notebook blocks into the deployment layer (e.g., trained model objects, DataFrames).

Steps:
1. In your Zerve project, switch to the Deployment layer/tab
2. Add an API Controller block — configure DNS name and API key
3. Connect an API Route block — set route and method
4. Reference the analysis code blocks
5. Test via the built-in HTTP playground with live logs
6. The deployed API endpoint URL is provided automatically (no server setup)

### Step 3: Deploy as App (Bonus — improves score)

1. In the Deployment layer, choose App deployment
2. Describe to the AI agent which framework you want (Streamlit, Gradio, Flask, or Dash)
3. The agent generates the entrypoint code and configuration
4. Use `variable()` to pull model outputs, charts, or DataFrames from notebook blocks
5. Preview in-browser with hot reload
6. Configure custom domain if needed

---

## 3. Python SDK Status

**Result: No confirmed installable Python SDK with `import zerve` interface.**

Details:
- `zerve-public` exists on PyPI (https://pypi.org/project/zerve-public/) but the page failed to render due to JavaScript requirements. Its functionality is **unconfirmed** — it may be a thin internal utility.
- `zerve` also appears on PyPI but the page presented a client-challenge error — content unverifiable.
- No GitHub repository in the Zerve-AI organization provides a `pip install zerve` style SDK with documented Python API.
- The GitHub repos include `pypelines` (data pipeline library, MIT license) and `canvas-templates` (Jupyter notebook tutorials). Neither is an SDK for programmatic Zerve control.
- The platform's deployment mechanism is UI-driven, not code-driven from the outside.

**Conclusion**: Do NOT assume `import zerve` works. Do NOT write code that depends on a Zerve Python SDK unless you have tested it in the actual Zerve environment.

**Alternative approach**: Write standard Python code (pandas, scikit-learn, FastAPI, Streamlit, etc.) inside the Zerve notebook editor. The platform provides the runtime — no SDK bridge is needed.

The `zerve_app/zerve_integration.py` module in this repo follows exactly this strategy: it uses environment variables (`ZERVE_PROJECT_ID`, `ZERVE_API_KEY`) as optional runtime hooks and exposes JSON-serializable entry points that can be pasted directly into a Zerve notebook cell.

---

## 4. Required Files & Configuration

Zerve does NOT use local files for project configuration in the traditional sense. Everything is managed through the platform UI. However:

| Item | Zerve Approach |
|---|---|
| Python dependencies | Added via Requirements panel in UI (per-project virtual env) |
| Linux packages | Added via Requirements panel (latest version by default) |
| Environment variables | Set in the Requirements/Settings panel per Canvas |
| Data files | Uploaded directly to the project or fetched via API in code blocks |
| Code structure | Code blocks within the Canvas/Notebook — no `.py` files to upload |
| GitHub integration | Built-in GitHub sync (connect repo to Zerve project) |

The `canvas-templates` GitHub repo shows a `template.yaml` file — this may be used for Canvas template configuration, but its exact schema is unconfirmed (확인 필요).

**For local development before uploading to Zerve:**
- Develop in standard Jupyter notebooks locally
- Use `requirements.txt` locally for dependency tracking (done — see project root)
- When ready, recreate the notebook inside Zerve and add the same packages via the UI

---

## 5. Submission Checklist

- [ ] Public Zerve Project URL (required) — `https://zerve.ai/gallery/[UUID]`
- [ ] Project must run without errors end-to-end
- [ ] 300-word project summary (question asked, findings, significance)
- [ ] 3-minute demo video (YouTube/Vimeo/Facebook, publicly visible)
- [ ] SNS post on LinkedIn or X/Twitter tagging @Zerve_AI with project link
- [ ] API endpoint deployment (bonus — raises "End-to-End Workflow" score)
- [ ] Streamlit/Gradio app deployment (bonus)

**Judging weights:**
- Analytical Depth: 35%
- End-to-End Workflow (deployment = higher score): 30%
- Storytelling & Clarity: 20%
- Creativity & Ambition: 15%

---

## 6. Integration Points in Current Codebase

**Current state**: The project at `/Users/a311/Documents/GitHub/zervehack` contains:
- `app/main.py` — Streamlit UI with 4-tab layout
- `data/polymarket_client.py` — hardened Polymarket Gamma API client
- `data/sentiment_analyzer.py` — defused-XML Google News + TextBlob analyzer
- `zerve_app/bias_modeling.py` — calibration-gap scoring engine
- `zerve_app/zerve_integration.py` — Zerve-notebook-friendly entry points
- `tests/` — pytest suite with mocked fixtures

**Recommended path to publish on Zerve:**

1. Create a new Zerve project at https://app.zerve.ai
2. Add packages via the Requirements panel (copy from `requirements.txt`):
   - streamlit, pandas, requests, textblob, defusedxml, nltk
3. Create notebook blocks matching the module structure:
   - Block 1 (Data): paste `polymarket_client.py` content — fetches market data
   - Block 2 (Sentiment): paste `sentiment_analyzer.py` content — fetches news sentiment
   - Block 3 (Modeling): paste `bias_modeling.py` content — computes calibration gap
   - Block 4 (Integration): paste `zerve_integration.py` content — `zerve_run_analysis()`
4. In the Deployment layer:
   - Add an API Controller block
   - Add an API Route block pointing to `zerve_run_analysis(limit=10)`
   - Use `variable()` to reference the result for the API payload
5. (Optional) Add a Streamlit app block wrapping the `app/main.py` code
6. Publish the project → copy the gallery URL for submission

**The `variable()` function** (Zerve-specific, used inside Zerve only):
```python
# Inside Zerve deployment layer — reference outputs from notebook blocks
# Exact syntax to be confirmed in Zerve UI
model = variable("trained_model")  # References a block output by name
```

This is NOT standard Python — it only works inside the Zerve runtime environment.

---

## 7. Open Questions / Risks

| Question | Status | Risk Level |
|---|---|---|
| What does `zerve-public` PyPI package actually do? | 확인 필요 — page failed to render | Medium |
| Exact syntax of `variable()` function in deployment blocks | 확인 필요 — referenced in marketing copy but not in docs | Medium |
| Does `template.yaml` in canvas-templates have a required schema? | 확인 필요 — file exists but content not retrieved | Low |
| Is GitHub integration (sync local repo to Zerve project) bidirectional? | 확인 필요 | Low |
| Are Zerve accounts free to create, or is there a waitlist? | Platform states "Free to get started, no credit card required" — likely open | Low |
| Does Zerve support custom compute (GPU) for free tier? | 확인 필요 — "serverless GPU & CPU access" mentioned but tier limits unknown | High (if ML-heavy) |
| Exact "Public Project" sharing flow in UI (button location) | 확인 필요 — must verify in actual platform | Medium |
| Can local `.py` files be imported as modules inside Zerve? | 확인 필요 — Zerve uses block-based code, not file system imports | Medium |

---

## 8. References

- [Zerve AI Homepage](https://www.zerve.ai/) — Main platform overview
- [Zerve Features](https://www.zerve.ai/features) — Deployment, agents, language support
- [Zerve Deployments Page](https://www.zerve.ai/deployments) — API and App deployment details
- [Zerve vs Jupyter Comparison](https://www.zerve.ai/compare/zerve-vs-jupyter) — Key differentiators
- [Zerve Documentation — Welcome](https://docs.zerve.ai/guide) — Official user docs entry point
- [Zerve Docs — Requirements/Dependencies](https://docs.zerve.ai/guide/canvas-view/installing-packages/requirements) — Package management
- [Zerve Docs — Functions & Classes](https://docs.zerve.ai/guide/notebook-view/assets/functions-and-classes) — Reusable code assets
- [Zerve Docs — Create Deployment](https://docs.zerve.ai/guide/layers-overview/deployment/create-deployment) — Deployment setup guide
- [Zerve Docs — AI Coding Agent](https://docs.zerve.ai/guide/ai-coding-agent) — Agent capabilities
- [ZerveHack 2026 Devpost](https://zervehack.devpost.com/) — Hackathon main page
- [ZerveHack 2026 Rules](https://zervehack.devpost.com/rules) — Official submission rules and judging criteria
- [Zerve Gallery Example (ZerveHack 2026)](https://www.zerve.ai/gallery/5f3e316c-580f-40c7-9920-0376a35b14d6) — Example of a public project URL format
- [zerve-public on PyPI](https://pypi.org/project/zerve-public/) — Python package (content unverified)
- [Zerve-AI GitHub Organization](https://github.com/Zerve-AI) — Official repos (canvas-templates, pypelines, usecases)
- [Zerve canvas-templates repo](https://github.com/Zerve-AI/canvas-templates) — Tutorial templates in Jupyter format
