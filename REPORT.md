# What-If Academic Advisor — AI 303 Project Report (Updated, December 2026)

**Live system:** https://must-academic-whatif-advisor-vima.vercel.app
**Prolog engine:** https://must-whatif-advisor-prolog.onrender.com
**Source code:** https://github.com/hossyehiaa/must-academic-whatif-advisor

Team: Hassan Yehia (200038003) · Loai Medhat (200039405) · Mohamed Elsawy (200043857) · Mohamed Asad (200054095)

## Abstract
Students who join the credit-hour system often struggle to understand how prerequisites, course offerings, and failed or postponed courses affect their graduation date. This project presents the What-If Academic Advisor, a rule-based expert system for the AI, CS, and IS programs of the Faculty of IT at MUST. The system stores curriculum knowledge as facts, applies forward chaining to simulate a study plan of up to fourteen terms, and reports the cascading impact of a student's scenario together with an explanation of every decision. It is implemented twice, in Python and in SWI-Prolog, behind one web interface that shares a single knowledge base and a single API, and it is deployed live on the web so that both engines can be used — and compared — from the same page.

Keywords: expert system; forward chaining; knowledge representation; academic advising; Prolog; what-if analysis.

## Acknowledgement
We would like to thank our course instructor and the teaching assistants of AI 303 for their guidance and timely feedback, and the Faculty of IT at MUST for the program information that shaped this work. We are also grateful to our families and colleagues for their continuous support.

## 1. Introduction
New students at a credit-hour university must plan their own path through a network of prerequisites and seasonal course offerings. A course offered only in the fall and required by several later courses can add a full year to the study time if the student fails or postpones it, yet this chain reaction is rarely visible to the student. Academic advisors can explain it, but their time is limited and every student has a different situation.

This project proposes an expert system guide that lets a new student ask "what if?" questions: what happens if I fail a course, postpone it, or drop it? The system builds the baseline plan, applies the scenario, and shows which courses are delayed or blocked and when the student will graduate. The objectives are (1) to build a knowledge base for the AI, CS, and IS programs, (2) to infer study plans using forward chaining, (3) to explain every decision, (4) to deliver the result as a web application implemented in both Python and Prolog, and (5) to keep the knowledge separate from the engine so official program specifications can replace the prototype data. The rest of this report follows the expert-system life cycle: knowledge acquisition, representation, inference, user interface, and implementation tools.

## 2. Literature Review
Expert systems emerged in the 1970s as programs that capture the knowledge of human specialists in a form a computer can reason with. MYCIN established the classic architecture of a knowledge base, an inference engine, and an explanation facility that can justify its conclusions (Buchanan & Shortliffe, 1984). Later textbooks formalised the development cycle that this project follows, from knowledge acquisition to validation (Giarratano & Riley, 2004).

Knowledge representation studies how facts and rules are encoded so that conclusions can be derived automatically. Production rules of the form IF–THEN and logic facts are the two representations used here (Brachman & Levesque, 2004). Russell and Norvig (2020) describe forward chaining as a data-driven strategy that starts from known facts and derives new ones until nothing more can be added, in contrast to backward chaining, which starts from a goal and searches for supporting evidence. They also treat planning and scheduling under precedence constraints, which is exactly the structure of a prerequisite graph.

Prolog is a natural language for rule bases because facts, rules, and search are built into the language (Bratko, 2012; Clocksin & Mellish, 2003). SWI-Prolog adds mature libraries, including an HTTP server, which makes it suitable for web-facing applications (Wielemaker et al., 2012). For large production systems, the Rete algorithm avoids re-matching all rules at every cycle (Forgy, 1982); our knowledge base is small enough that direct matching is sufficient and easier to explain.

Degree planning and prerequisite checking are common functions of registration systems, which usually answer questions such as which courses a student may register for now. This project focuses on a different question: how a change in one course propagates through the rest of the plan, and why. Combining a what-if simulation with an explicit explanation facility, implemented on two independent engines over the same knowledge and deployed as one live website, is the contribution of this work.

## 3. Knowledge Acquisition Phase

### 3.1 Knowledge sources and technique
The task description identifies the program specification documents of the AI, CS, and IS programs as the primary source of domain knowledge. The knowledge was acquired by document analysis: for each program we extract the course list, course titles, prerequisites, and the semester in which each course is offered. General credit-hour regulations (alternating fall and spring terms, a maximum study load per term, and an eight-term study plan) were added as constraints. Heuristic knowledge, such as prioritising courses that block many others, was elicited from how academic advisors reason about delays.

### 3.2 Knowledge collected
| Category | Content | Example |
|---|---|---|
| Course facts | Code, title, offering season (fall, spring, or both) | ai202, Machine Learning, spring |
| Structural knowledge | Prerequisite relations between courses | ai202 requires ai201 and ma201 |
| Program knowledge | The courses that belong to each program | AI: 33 courses, CS: 30, IS: 28 |
| Regulations | Terms alternate fall and spring; up to 6 courses per term | Eight-term plan, 14-term horizon |
| Heuristic knowledge | Courses with the most dependent courses are scheduled first | ai202 has 9 transitive dependents |

The knowledge base currently contains **65 courses** across the three programs. Because the official specification files were not available during the prototype phase, the course list is a representative curriculum model built on the usual structure of AI, CS, and IS programs. This is a limitation of the current version, not of the design: the knowledge is stored in a single file, kb.json, and loading the official specification requires editing that file only.

### 3.3 Validation
The knowledge was checked for consistency (every prerequisite exists and belongs to the same program, and no prerequisite cycle exists) and validated with scenario tests whose expected outcomes can be reasoned by hand, as shown in Section 5.4. The same scenarios were run on both engines and on the deployed system, and all produced identical results. Structured review of the final data by an academic advisor is planned as future work.

## 4. Knowledge Representation Phase

### 4.1 Static knowledge
The curriculum is a directed acyclic graph in which each node is a course and each edge is a prerequisite. It is stored in kb.json and loaded as Prolog facts or Python dictionaries:

| Representation | Meaning | Example |
|---|---|---|
| course(Code, Title, Offered) | A course and when it is offered (f, s, or b) | course(ai202, 'Machine Learning', s) |
| prereq(Course, Required) | A prerequisite edge | prereq(ai202, ai201) |
| in_prog(Program, Course) | Course membership in a program | in_prog('AI', ai202) |

### 4.2 Working memory
The facts that change during a consultation form the working memory: removed(C), postponed(C, Term), failed(C, Term), taken(C, Term), and passed(C, Term). The first three are created from the student's scenario; the last two are produced by the inference engine.

### 4.3 Rules
| Rule | IF | THEN |
|---|---|---|
| R1 Cascade | A prerequisite of C is removed or blocked | C is blocked |
| R2 Eligibility | C is offered in term T, all its prerequisites are passed, and C is not passed, removed, blocked, or postponed beyond T | C is eligible in T |
| R3 Priority | More than six courses are eligible in T | Select the six with the most dependent courses |
| R4 Outcome | A selected course is marked failed in T | Do not assert passed(C); C is re-evaluated by R2 in later terms (retake) |
| R5 Advice | A course named in the scenario has three or more dependents | Flag it as a critical course |
| R6 Graduation | Every course of the program is passed | Graduation term is the last term with a passed fact; otherwise graduation is not possible |

## 5. Inference Engine Phase

### 5.1 Strategy
The engine uses forward chaining because the problem is data-driven: the student supplies facts about what happened, and the system derives what follows. Backward chaining would suit a goal-driven question such as "can I graduate?", but it cannot produce the term-by-term plan that the student needs to see.

### 5.2 Algorithm
1. Load the program's facts and assert the scenario facts into working memory.
2. Apply R1 repeatedly until no new course becomes blocked (fixpoint).
3. For each term T = 1, 2, ... up to 14: apply R2 to find the eligible courses (match), order them with R3 (conflict resolution), and assert taken and passed facts for the selected courses (act), applying R4 to failed courses.
4. Stop when every remaining course is passed, removed, or blocked, or when the horizon is reached.
5. Run the engine once without the scenario to obtain the baseline, compare the two results, and apply R5 and R6 to produce the report.

### 5.3 Explanation facility
Every firing of a rule writes a line to the explanation log, for example "T1: ma101 scheduled (prerequisites none passed, offered in fall)" or "R1: ai302 is blocked because a prerequisite is unavailable". The user interface displays this log, so the student can see why each course appears in each term. The log of the fail–Machine Learning scenario below contains 34 steps.

### 5.4 Test scenarios (verified on the live system, December 2026)
Both engines implement the same rules and return identical results; the table shows the results obtained from the deployed system.

| # | Program | Scenario | Baseline | Result |
|---|---|---|---|---|
| 1 | AI, CS, IS | No change | Term 8 | Term 8 |
| 2 | AI | Fail ai202 (Machine Learning) in term 4 | Term 8 | Term 10; 10 courses delayed |
| 3 | AI | Remove ai202 | Term 8 | Cannot graduate; 10 courses not completed (ai202, ai302, ai304, ai305, ai306, ai307, ai401, ai402, ai403, ai405) |
| 4 | AI | Remove cs101 (Programming I) | Term 8 | Cannot graduate; 8 courses not completed |
| 5 | CS | Postpone cs201 (Data Structures) to term 5 | Term 8 | Term 9; 11 courses delayed |
| 6 | CS | Remove cs302 (Computer Networks) | Term 8 | Cannot graduate; 4 courses not completed (cs302, cs306, cs307, cs402) |
| 7 | IS | Fail cs101 (Programming I) in term 1 | Term 8 | Term 9; 12 courses delayed |

Scenarios 2 and 3 show the central lesson of the system: failing a spring-only course delays the student by one academic year because the course is offered only once a year, while removing it blocks everything that depends on it.

## 6. User Interface Design

### 6.1 Layout
The interface is a single responsive web page, branded for MUST, that is used with both engines. Inside the simulator panel the student can switch between the Python engine and the Prolog engine with one click, without reloading the page or losing the scenario. The scenario panel lets the student choose a program, search for a course by name or code, choose a change type (remove, postpone, or fail) and a term, and add the change with "Add & Run" — the simulation runs automatically whenever the scenario changes, so no separate Run step is needed. The results area shows a clear verdict (on track, delayed, or graduation blocked), two summary cards (baseline and scenario graduation), advice for critical courses, the baseline and scenario plans side by side with delayed courses highlighted, the cascading-impact list, and the explanation log.

Live system: https://must-academic-whatif-advisor-vima.vercel.app
Source code: https://github.com/hossyehiaa/must-academic-whatif-advisor

### 6.2 Design principles
The design follows four principles: simplicity (one task per screen), immediate feedback (results update as soon as a change is added), clear colour coding (orange for delayed, red for blocked, green for no delay), and transparency (the reasoning is always visible). The page adapts to small screens.

### 6.3 Interface contract
| Endpoint | Purpose |
|---|---|
| GET / | Serves the web page |
| GET /api/info | Returns the engine name, the programs, and their courses |
| POST /api/simulate | Receives the program and the list of scenario actions; returns both plans, delayed and blocked courses, advice, and the explanation log |

A request has the form {"program": "AI", "actions": [{"type": "fail", "course": "ai202", "term": 4}]}. Both engines respect the same contract and send CORS headers, so the page can call either engine — including across hosts — without knowing which one is serving it.

## 7. Programming Language Tools and Deployment

| Tool | Role |
|---|---|
| Python 3 | Engine 1: forward chaining, REST API with the standard library only (http.server, json); runs locally on port 8000 and as serverless functions in production |
| SWI-Prolog | Engine 2: facts, rules, and the HTTP/JSON libraries; runs locally on port 8001 and in a Docker container in production |
| JSON (kb.json) | Single shared knowledge base file |
| HTML5, CSS3, JavaScript | One shared user interface using the fetch API |
| Windows batch files | One-click launchers for both local versions |
| Git & GitHub | Version control and the single source of the deployed code |

The system has three layers: the interface (index.html), the inference engine (server.py or server.pl), and the knowledge base (kb.json). Python was chosen for its readability and its zero-dependency web server, and Prolog because its facts-and-rules model mirrors the expert-system architecture directly. Using two languages also demonstrates that the knowledge is independent of the engine.

**Deployment.** The system is deployed live. The website and the Python engine run on Vercel (the engine as serverless functions with the knowledge base embedded). The Prolog engine runs on Render as a Docker container built from the official SWI-Prolog image. The page calls whichever engine the student selects; because the free Render service sleeps when idle, the first Prolog request after a quiet period can take up to a minute — a hosting limitation, not a limitation of the system design.

## 8. Conclusion and Future Work
This project delivered a working, deployed expert system that helps new students understand how course decisions affect their study path. It represents curriculum knowledge as facts and rules, uses forward chaining to simulate the study plan, explains its reasoning, and offers the same web interface over two independent engines in Python and Prolog, switchable from a single live page. The separation of knowledge from inference means the system can be maintained by editing data rather than code.

The main limitations are the representative course data, the simplified credit model (no variable credit hours, summer terms, electives, or GPA rules), and the cold start of the free Prolog hosting. Future work includes loading the official program specifications and validating them with academic advisors, adding a program-recommendation module for students choosing between AI, CS, and IS, suggesting the best courses for the next term, supporting variable credit hours and electives, connecting the system to real student records, adding an Arabic interface, and running a usability study with new students.

## References
- Bratko, I. (2012). Prolog Programming for Artificial Intelligence (4th ed.). Pearson Education.
- Brachman, R. J., & Levesque, H. J. (2004). Knowledge Representation and Reasoning. Morgan Kaufmann.
- Buchanan, B. G., & Shortliffe, E. H. (Eds.). (1984). Rule-Based Expert Systems: The MYCIN Experiments of the Stanford Heuristic Programming Project. Addison-Wesley.
- Clocksin, W. F., & Mellish, C. S. (2003). Programming in Prolog (5th ed.). Springer.
- Forgy, C. L. (1982). Rete: A fast algorithm for the many pattern/many object pattern match problem. Artificial Intelligence, 19(1), 17–37.
- Giarratano, J. C., & Riley, G. D. (2004). Expert Systems: Principles and Programming (4th ed.). Course Technology.
- Russell, S., & Norvig, P. (2020). Artificial Intelligence: A Modern Approach (4th ed.). Pearson.
- Wielemaker, J., Schrijvers, T., Triska, M., & Lager, T. (2012). SWI-Prolog. Theory and Practice of Logic Programming, 12(1–2), 67–96.
- Python Software Foundation. Python documentation. https://docs.python.org
- SWI-Prolog. Official website and manual. https://www.swi-prolog.org

## Appendix A – SWOT and PEST Analysis

**SWOT**
- Strengths: Transparent, explainable rules; knowledge separated from the engine; the same knowledge runs on two engines; instant what-if analysis; deployed live on the web at no cost.
- Weaknesses: Prototype data instead of the official specification; simplified credit model; no electives; no connection to student records; the free Prolog host sleeps when idle.
- Opportunities: Official specifications can be loaded directly; extension to program recommendation and next-term advice; integration with the registration system; reuse by other faculties.
- Threats: Curriculum changes can make the knowledge base outdated; students may over-trust the advice; privacy concerns if student records are connected.

**PEST**
- Political: Higher-education regulations and accreditation requirements define program structure and credit-hour rules.
- Economic: Extra semesters mean extra tuition and delayed employment; the open-source tools and free hosting used carry no licence or running cost.
- Social: New students are unfamiliar with the credit-hour system and need guidance that is clear and available at any time.
- Technological: Web technologies, containers, and open-source languages make an accessible, maintainable advisor possible; growth of AI tools raises expectations for intelligent support.
