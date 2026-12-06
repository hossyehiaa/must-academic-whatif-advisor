# MUST Academic What-If Advisor

An expert system for the Faculty of Information Technology, Misr University for Science & Technology (MUST).
It helps new students in the **AI, CS and IS** programs complete their studies smoothly: remove, postpone or
fail a course and the system re-plans the degree, traces the prerequisite cascade, and explains its reasoning.

**AI 303 · Knowledge Representation — Course Project, Fall 2026**

## Knowledge base
65 courses across the three programs (`kb.json`): prerequisites plus Fall / Spring / both offering pattern.

## Inference engine (forward chaining)
- **R1 — Cascade:** a course is blocked when any prerequisite in its chain becomes unavailable
- **R2 — Eligibility:** a course can be scheduled in a term only if it is offered that term and all prerequisites passed
- **R3 — Conflict resolution:** when more than 6 courses are eligible, the most critical (most dependents) go first

## Run locally
- Python engine: `python server.py` → http://localhost:8000
- Prolog engine: `swipl server.pl` → http://localhost:8001 (identical REST API)

## Deploy on Vercel
Static `index.html` at the root; the API runs as Python serverless functions in `api/`
(`/api/info`, `/api/simulate`) with the knowledge base embedded. Import this repository in Vercel — no build step.

## Stack
HTML/CSS/JS (single file, MUST branding) · Python (stdlib only) · SWI-Prolog · JSON knowledge base
