# Project Plan: HR Knowledge and Policy Assistant (Project 4)

> **Project Goal:** Design and build a working **HR Knowledge and Policy Assistant** agent alongside the complete **End-Term Assessment** deliverables (Business Plan, Prompt Log, Reflection Note, and Viva preparation) grounded in an **Indian business context**.

---

## 1. Context & Problem Framing (Indian Business Context)
- **Target Organisation Profile:** A growing mid-sized Indian company (e.g., 350–1,000 employees across Bengaluru/Hyderabad/Mumbai/hybrid) experiencing rapid hiring and frequent HR policy updates.
- **Core Pain Point:** HR teams spend disproportionate time answering repetitive employee queries on leave, benefits, travel/reimbursements, and performance cycles, while policy documents are lengthy, scattered, and updated frequently.
- **Regulatory & Cultural Nuances (India):**
  - Digital Personal Data Protection (DPDP) Act, 2023 (employee PII & consent).
  - Indian labour & statutory frameworks (e.g., Maternity Benefit (Amendment) Act, Payment of Gratuity Act, EPF/ESI, state-specific Shops & Establishments Acts, POSH Act 2013).
  - Escalation sensitivity around workplace harassment (POSH), termination/PIP disputes, medical accommodations, and salary/taxation edge cases.

---

## 2. Project Architecture: Dual-Track Roadmap

We will execute the project across two synchronized tracks:
1. **Track A — Working Agent & Technical Prototype** (so the solution is tangible, testable, and demonstrable in the viva).
2. **Track B — Assessment Deliverables & Documentation** (ensuring full coverage of the 60-mark rubric and Non-Negotiable Rules).

### Phase 1: Ideation, Scope & Knowledge Base Design *(Completed)*
- [x] Establish structured project plan (`PLAN.md`) and chronological prompt log (`PROMPT_LOG.md`).
- [x] Define the **Target Indian Organisation Persona** (headcount, locations, HR team size, policy categories) in `SCOPE_AND_MATRIX.md`.
- [x] Design the **Self-Service vs. Escalation Matrix** (answering Project Question 1) in `SCOPE_AND_MATRIX.md`:
  - *Self-Service (Tier 1):* Leave balances/types, travel & expense limits, WFH/hybrid rules, holiday calendar, standard benefits FAQ.
  - *Escalation (Tier 2 — Human HR):* POSH/harassment complaints, medical/disability accommodations, PIP/disciplinary actions, compensation disputes, policy exceptions, low-confidence/ambiguous queries.
- [x] Draft synthetic, non-confidential **Sample Indian HR Policy Documents** (`policies/leave_policy_v2.1.md`, `travel_expense_policy_v1.4.md`, `benefits_insurance_policy_v3.0.md`, `performance_appraisal_policy_v2.0.md`, plus `policies/archive/leave_policy_v1.0_SUPERSEDED.md`) with version numbers and effective dates.

### Phase 2: Agent & RAG Workflow Build (Track A) *(Completed)*
- [x] **Document Ingestion & Versioning Pipeline (`src/ingest.py`):** Chunk approved policies with metadata (`policy_name`, `version`, `effective_date`, `section_id`, `owner`), strictly excluding `SUPERSEDED` versions.
- [x] **Grounded Q&A + Citation Engine (`src/retriever.py`, `src/assistant.py`):** 100% offline BM25 retrieval + optional Gemini Hybrid Mode (`GEMINI_API_KEY`) enforcing inline citations (`[Policy Name, vX.Y, Section Z (Effective YYYY-MM-DD)]`).
- [x] **Confidence & Sensitivity Escalation Router (`src/router.py`):**
  - Keyword/intent guardrails for sensitive topics (POSH, PIP/disciplinary, medical/disability, financial waivers, explicit HR requests).
  - Confidence threshold check (`min_confidence = 1.8`) to prevent hallucination and generate a structured handoff summary.
- [x] **Transparency & Responsible AI Layer (`src/privacy.py`, `src/assistant.py`):** Clear AI disclosure banner, Indian PII redaction (PAN, Aadhaar, phone, email), and outdated-policy filtering.
- [x] **Interactive Demo Interface & Docker Runtime (`src/app.py`, `src/cli.py`, `Dockerfile`, `docker-compose.yml`):** Zero-dependency Python Web UI & CLI packaged for 100% offline Docker execution.

### Phase 3: Evaluation, Testing & Validation (Track A + B) *(Completed)*
- [x] **Evaluation Suite (`tests/test_evaluation.py`):** 10/10 unit tests passing — verifying outdated-policy exclusion, Tier 1 citation accuracy, 100% Tier 2 escalation recall, low-confidence handling, and DPDP PII redaction.
- [x] **Market & Assumption Validation:** Verified Indian statutory provisions (Maternity Benefit Amendment Act 2017, DPDP Act 2023, POSH Act 2013) via web search and documented objections & mitigations.

### Phase 4: Business Deliverables & Governance (Track B) *(Completed)*
- [x] **Service Blueprint & User Journey (`DELIVERABLES.md`):** Frontstage, Backstage, and Support Processes.
- [x] **Three Sample Q&A Interactions (`DELIVERABLES.md`):** 2 routine + 1 escalation, captured directly from `src/cli.py`.
- [x] **Knowledge Governance Process & Change-Management Plan (`DELIVERABLES.md`):** Version lifecycle, active-only filtering, and phased adoption plan.
- [x] **Value Case & 90-Day Pilot Plan (`DELIVERABLES.md`):** INR cost breakdown, deflection ROI, Days 1–30 / 31–60 / 61–90 roadmap.
- [x] **Business Plan (`BUSINESS_PLAN.md`):** Coherent 1,500–2,000 word plan strictly following all 8 sections.

### Phase 5: Critical Review, Reflection & Viva Readiness *(Completed)*
- [x] **Fact-Check & Citation Audit:** Verified Indian statutory claims against authoritative sources; clearly labeled illustrative operational assumptions.
- [x] **Reflection Note (`REFLECTION_NOTE.md`):** 1-page reflection on AI errors (false-positive `"accommodation"` bug), human overrides, verification, and key learnings.

---

## 3. Deliverable Mapping & File Structure

| File / Artifact | Purpose | Rubric / Assessment Link | Status |
| :--- | :--- | :--- | :--- |
| `PLAN.md` | Master project roadmap & architecture | Project structure & tracking | In Progress |
| `PROMPT_LOG.md` | Chronological log of all prompts, revisions & verification | Prompt log (15 marks) | Active (Updated every change) |
| `policies/` | Synthetic Indian HR policy markdown files (v1.0) | Approved policy sources | Planned |
| `src/` | HR Assistant agent (RAG, citations, escalation router) | Working prototype for demo/viva | Planned |
| `tests/` | Evaluation suite (accuracy, citations, escalation recall) | Evaluation plan & validation | Planned |
| `DELIVERABLES.md` | Service blueprint, 3 Q&As, governance, 90-day pilot | Required deliverables | Planned |
| `BUSINESS_PLAN.md` | 1,500–2,000 word 8-section Business Plan | Business plan (15 marks) | Planned |
| `REFLECTION_NOTE.md` | 1-page reflection on AI errors, overrides & learning | Reflection note (10 marks) | Planned |

---

## 4. Non-Negotiable Rules Checklist
- [ ] **No confidential/copyrighted uploads:** Only synthetic or explicitly permitted policy text used.
- [ ] **Verify all AI claims:** Every statistic, legal reference, and benchmark checked against credible primary/secondary sources and cited.
- [ ] **GenAI as thinking partner:** All business judgments, tradeoffs, and revisions explicitly documented.
- [ ] **Model, tool, access date & limitations:** Recorded for every entry in `PROMPT_LOG.md`.
- [ ] **Team attribution:** Every prompt log entry tagged with the contributing team member.
