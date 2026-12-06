# Defense Cheat Sheet — MUST Academic What-If Advisor
### AI 303 · Knowledge Representation · Course Project — Fall 2026
**Live site:** https://must-academic-whatif-advisor-vima.vercel.app
**Repo:** https://github.com/hossyehiaa/must-academic-whatif-advisor

---

## 1) The project in 30 seconds (say this first)

> "We built an **expert system** that advises new students in the Faculty of Information Technology — AI, CS and IS programs. The student asks a *what-if* question: *What happens if I remove, postpone, or fail a course?* The system re-plans the whole degree term by term, shows which courses are delayed or blocked through the prerequisite chain, tells him when he will graduate — and **explains how it reached that answer**. The knowledge base and the rules are implemented **twice**: once in **Prolog** and once in **Python**, with the same API and identical results, and both engines are **live inside one website** with a switch."

Key numbers to memorize: **65 courses · 3 programs (AI 33, CS 30, IS 28) · baseline graduation = term 8 · max 6 courses per term · planning horizon = 14 terms.**

---

## 2) System architecture (draw this on the board)

```
        ┌──────────────────────── Knowledge Base ────────────────────────┐
        │  kb.json — 65 courses: name, offering (Fall/Spring/Both),      │
        │  prerequisites + the 3 program course lists                    │
        └──────────────┬──────────────────────────┬──────────────────────┘
                       │ loaded as facts          │ loaded as data
              ┌────────▼─────────┐       ┌────────▼─────────┐
              │  Prolog engine   │       │  Python engine   │
              │  server.pl       │       │  server.py       │
              │  (SWI-Prolog)    │       │  (stdlib only)   │
              └────────┬─────────┘       └────────┬─────────┘
                       │   same REST API: /api/info · /api/simulate   │
                       └──────────────┬───────────────────────────────┘
                              ┌───────▼────────┐
                              │  Web UI (HTML) │  one page, engine switch
                              └────────────────┘
```

- **Live deployment:** the page + Python engine run on **Vercel**; the Prolog engine runs on **Render** (Docker, SWI-Prolog). The page calls whichever engine the user selects (CORS enabled on both).

---

## 3) Phase 1 — Knowledge Acquisition

- **Source:** the faculty's program specifications for AI, CS and IS (course lists, prerequisites, offering pattern).
- **What we extracted for every course:** code, name, offering semester (`f` = Fall only, `s` = Spring only, `b` = both), and its direct prerequisites.
- **Honesty line if asked:** "The curriculum in the knowledge base is a faithful but *simplified* model of the official plans — no credit hours, no summer term, no GPA rules. We state this in the limitations."

## 4) Phase 2 — Knowledge Representation

One JSON entry per course — read it field by field:

```json
"ai302": ["Neural Networks", "f", ["ai202"]]
```
= course **ai302**, name *Neural Networks*, offered in **Fall** only, prerequisite **ai202** (Machine Learning).

**In Prolog** the same knowledge becomes facts, loaded at startup from the same `kb.json`:

```prolog
course(ai302, 'Neural Networks', f).   % course/3
prereq(ai302, ai202).                  % prereq/2
in_prog('AI', ai302).                  % in_prog/2 — program membership
```

**Working memory** (dynamic facts, change every run): `passed/2`, `taken/2`, `removed/1`, `postponed/2`, `failed/2`, and the explanation log `logline/1`.
*Static knowledge = the KB. Dynamic knowledge = the facts of the current scenario. Separating them is a core expert-system idea — say it.*

## 5) Phase 3 — The Inference Engine (the heart — expect most questions here)

**Forward chaining:** start from facts (the scenario), keep applying rules until no new conclusion can be derived (a *fixpoint*), term by term, from term 1 to 14.

**The three rules:**

| Rule | Name | What it does | Where |
|---|---|---|---|
| **R1** | Cascade blocking | A course is **blocked** if any prerequisite in its chain is removed or blocked. Fires repeatedly until fixpoint — this is what makes one removal close 8 courses. | `blocked/1` in Prolog; the `while changed` loop in Python |
| **R2** | Eligibility | A course can be scheduled in term *T* if: it belongs to the program, not passed/removed/blocked, it is **offered** in T's season, it is not postponed beyond T, and **all prerequisites have passed**. | `eligible/2`; the list comprehension in `infer()` |
| **R3** | Conflict resolution | If more than **6** courses are eligible in one term, schedule first the ones with the **most dependents** (transitive) — the critical path. This is a classic conflict-resolution strategy: *specificity/priority ordering*. | `dep/2` sorts by `-dependents`; Python sorts by `-dep()` |

**Transitive prerequisites** — the two-line rule that shows Prolog's power:

```prolog
requires(D, P) :- prereq(D, P).
requires(D, P) :- prereq(D, X), requires(X, P).   % recursion + backtracking
```
In Python the same idea is an explicit stack loop (`dep()` function).

**Termination (if asked "why doesn't it loop forever?"):** terms are bounded (14), each term passes at least the scheduled courses or the loop breaks when nothing remains schedulable, and R1's fixpoint is monotone — blocked only grows, and there are finitely many courses.

## 6) Phase 4 — User Interface & Explanation Facility

- One page: choose program → search & pick a course → choose **Remove / Postpone / Fail** (+ term) → *Add & run* (results update automatically).
- Output: baseline vs scenario graduation, a plain verdict (on track / delayed / blocked), both study plans side by side, the **cascading impact** list, expert advice for critical courses, and the **Explanation** panel.
- **Explanation facility** = the reasoning trace (`log`): every scheduling decision is recorded ("T4: ai202 scheduled (prerequisites … passed)"). *An expert system must justify its conclusions — this is what separates it from a plain calculator. Say this sentence.*

## 7) The three demo scenarios (verified live — memorize the numbers)

**Demo 1 — Fail Machine Learning (AI, term 4)** ⭐ run this one first
- Graduation **8 → 10** (delayed 2 terms) · **10 courses delayed**
- Chain: ML 4→6, Neural Networks 5→7, Computer Vision 6→8, Data Mining 6→8, NLP 6→8, Robotics 6→8, Deep Learning 7→9, Reinforcement Learning 7→9, Graduation I 7→9, Graduation II 8→10
- Advice line: *"ai202 is a critical course: 9 other courses depend on it"* · Explanation = **34 steps**

**Demo 2 — Remove Programming I (AI)**
- Graduation **BLOCKED** · **8 courses** can never be taken: Programming II, Data Structures, Databases, Algorithms, Operating Systems, Data Mining, Computer Architecture (+ the removed course itself)

**Demo 3 — Postpone Data Structures to term 5 (CS)**
- Graduation **8 → 9** · **11 courses delayed**

**The killer move:** run Demo 1 on Python, then press **🧠 Prolog engine** in the same page (first wake-up can take ~1 minute — open the Prolog tab a minute before you present) and show the **identical result**. Two engines, one knowledge base.

## 8) Python vs Prolog (guaranteed question)

| | Prolog | Python |
|---|---|---|
| Paradigm | **Declarative** — facts & rules; you state *what is true* | **Imperative** — you state *the steps* |
| Inference | **Built in**: unification + backtracking search | **Hand-written**: our own forward-chaining loop |
| Knowledge | Native: facts/rules *are* the language | Data structures (dicts) + code on top |
| Strength here | Shortest, clearest rules; the classic KR language | Deployment, web, practicality (runs on Vercel) |
| In our system | `server.pl` — the theoretical engine | `server.py` + Vercel functions — the production engine |

**Why both?** "To prove the knowledge base and the rules are *independent of the implementation language* — the same `kb.json` and the same API give identical results from two completely different engines."

## 9) SWOT & PEST (from the project brief)

**SWOT** — *Strengths:* real inference + explanations, two engines, live & free to run, data-driven (edit JSON, no code change). *Weaknesses:* simplified curriculum, no credit hours/GPA, cold-start delay on the free Prolog host. *Opportunities:* official curriculum import, personal student records, Arabic UI, mobile app. *Threats:* curriculum changes making the KB stale, free-tier hosting limits.

**PEST** — *Political:* university regulations & accreditation define prerequisites — the KB must follow faculty decisions. *Economic:* zero-cost hosting & open-source tools (SWI-Prolog, Python). *Social:* new students struggle to plan; advisors are overloaded — the tool reduces advising load. *Technological:* web + serverless + Docker make it accessible anywhere.

## 10) Limitations & future work (say them before he asks)

1. Simplified curriculum — no credit hours, summer term, GPA or course-load-by-GPA rules.
2. A *Fail* action only applies if the course is actually scheduled in the chosen term.
3. Free-tier Prolog host sleeps when idle (first call up to ~1 minute).
4. Future: load the official study plans, add credit hours & summer, save personal student profiles, Arabic interface, prerequisite-graph visualization.

## 11) Expected questions — short model answers

- **What is an expert system?** A system that captures human expert knowledge (here: academic advising rules) as a knowledge base + inference engine, and can *explain* its conclusions.
- **Why forward chaining and not backward chaining?** Our problem is *data-driven*: we start from a complete scenario and want all its consequences. Backward chaining fits goal questions like "can I take X?" — forward chaining naturally produces the full plan and every cascade.
- **What is unification? (Prolog)** Pattern matching that binds variables so a rule can fire — e.g. matching `prereq(C, P)` against facts finds every (course, prerequisite) pair automatically.
- **What is backtracking?** If a choice leads to a dead end, Prolog automatically returns and tries the next alternative — our transitive `requires/2` explores the whole prerequisite chain this way.
- **What is working memory?** The dynamic facts of the current run (`passed`, `removed`, `failed`…) — separate from the static knowledge base.
- **How did you validate the system?** Same scenarios on both engines → identical outputs; baseline plans graduate all three programs in exactly 8 terms; hand-checked the ML-failure cascade against the prerequisite graph.
- **What if prerequisites had a cycle?** The KB is a DAG by construction (a course only depends on earlier courses); R1's fixpoint and the bounded horizon still guarantee termination.
- **Why max 6 courses per term?** It models a realistic student load and forces R3's priority decision — without a cap there is no conflict to resolve.
- **Is the JSON a knowledge base or just data?** It becomes knowledge when the engine interprets it: in Prolog it is asserted as facts and reasoned over with rules; the representation + inference together make it a KB.
- **Rule-based vs machine learning?** Advising rules are exact regulations — they must be precise, auditable and explainable. ML would guess; a rule system *guarantees* and can show its proof.

## 12) Presentation flow (15 minutes)

1. **(2 min)** Problem & idea — new students can't see consequences; advisors are overloaded.
2. **(2 min)** Knowledge acquisition + representation — show one JSON entry and its Prolog facts.
3. **(3 min)** Inference engine — R1/R2/R3 on the board with the `requires/2` example.
4. **(5 min)** Live demo — Demo 1 on Python → switch to Prolog → Demo 2 (blocked) if time.
5. **(2 min)** SWOT/PEST in one slide-breath + limitations honestly.
6. **(1 min)** Close: "One knowledge base, two engines, live on the web — and every answer explained."

**Before you present:** open the site, press the Prolog button once so the engine is awake, and keep Demo 1's numbers in front of you (8 → 10, 10 courses, 34 steps).
