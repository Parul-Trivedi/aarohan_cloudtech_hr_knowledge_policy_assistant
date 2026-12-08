# Required Deliverables — HR Knowledge and Policy Assistant (Project 4)

**Organisation:** Aarohan CloudTech Pvt. Ltd. *(Synthetic Indian Mid-Sized Tech Firm, 650 employees)*  
**Team:** Parul Trivedi (Project Lead), Aradhya Shukla, Somya Maurya, Saurabh Kumar, Gaurav Chhabra, Ashish Sharma

---

## Deliverable 1: Service Blueprint & User Journey

### Employee User Journey (End-to-End)
1. **Entry & Transparency:** Employee opens the HR Assistant (Web UI / Slack / Teams) and sees the **AI Transparency Notice** stating that answers come only from active approved policies and sensitive cases are routed to Human HR.
2. **Query Submission:** Employee asks a natural-language question (e.g., leave entitlement, travel cap, or a sensitive PIP/POSH issue).
3. **Triage & Routing:**
   - **Path A (Tier 1 — Routine Self-Service):** Retriever fetches top active policy sections -> Assistant generates a grounded answer with inline citations (`[Policy Name, vX.Y, Section Z]`). Employee resolves their query in <10 seconds.
   - **Path B (Tier 2 — Mandatory Escalation):** Sensitivity rules (POSH, PIP, medical, financial waiver) or low retrieval confidence trigger an immediate stop -> Assistant displays an empathetic routing message, confidential HR/IC contact channel, SLA, and a **PII-redacted handoff summary**.
4. **Feedback & Audit:** Employee rates helpfulness (👍/👎); HR Ops reviews escalated tickets and low-confidence logs weekly to update policies.

### Service Blueprint

| Layer | Tier 1: Routine Policy Query | Tier 2: Sensitive / Uncertain Escalation |
| :--- | :--- | :--- |
| **Physical / Digital Evidence** | Chat UI, AI Disclosure Banner, Inline Policy Citations, Feedback buttons | Escalation Card, Confidential Contact Channel, SLA Notice, PII-Redacted Handoff Summary |
| **Frontstage (Employee-Facing)** | Employee types query -> Receives grounded answer + versioned citation in <5s | Employee types sensitive/ambiguous query -> Receives immediate human routing & SLA |
| **Backstage (System / HR)** | `src/ingest.py` (Active-only filter) -> `src/retriever.py` (BM25) -> `src/assistant.py` (Offline or Gemini Hybrid) | `src/router.py` (Sensitivity & confidence check) -> `src/privacy.py` (PAN/Aadhaar/Phone/Email redaction) -> HRBP / IC Ticket Queue |
| **Support Processes** | Policy Governance (Draft -> Legal/HR Sign-off -> Version Tag -> Index Refresh -> Archive old version) | Weekly Audit of Escalation Logs, POSH Internal Committee (IC) SLA tracking, DPDP Act 2023 Data Minimisation |

---

## Deliverable 2: Three Sample Question-Answer Interactions (Verified Outputs)

*(All three interactions below were executed directly against our prototype `src/cli.py` in `offline_deterministic` / `escalation_router` mode.)*

### Interaction 1 — Routine Self-Service (Leave & Maternity)
- **Employee Query:** *"How many days of Earned Leave and Maternity Leave do I get?"*
- **Classification:** `TIER_1_SELF_SERVICE` | `offline_deterministic`
- **Assistant Output:**
  > • **2.1 Earned Leave (EL) / Privilege Leave:** Employees accrue **18 days per calendar year** (1.5 days per completed month). Up to **30 days** of unused EL may be carried forward to the next calendar year. Unused EL above 30 days lapses on December 31 unless encashed at separation. `[Leave and Attendance Policy, v2.1, Section 2 (Effective 2026-04-01)]`  
  > • **3.1 Maternity Leave:** In accordance with the Maternity Benefit (Amendment) Act, 2017, eligible female employees who have worked at least 80 days in the preceding 12 months are entitled to **26 weeks of paid Maternity Leave** for the first two surviving children (up to 8 weeks before the expected delivery date). For the third child onwards, entitlement is **12 weeks**. `[Leave and Attendance Policy, v2.1, Section 3 (Effective 2026-04-01)]`  
  > *(Plus Casual Leave, Sick Leave, and Paternity Leave details from Sections 2 & 3.)*
- **Notice:** *Automated HR Policy Assistant (Aarohan CloudTech) — Answers are grounded only in active approved policies. This tool does not make binding employment or legal decisions.*

### Interaction 2 — Routine Self-Service (Travel & GST Compliance)
- **Employee Query:** *"What is the hotel cap for Bengaluru and GST invoice rule?"*
- **Classification:** `TIER_1_SELF_SERVICE` | `offline_deterministic`
- **Assistant Output:**
  > • **2.2 Hotel Accommodation Caps (Per Night, Exclusive of Taxes):** `[Domestic & International Travel and Expense Policy, v1.4, Section 2 (Effective 2026-01-01)]`  
  > • **Tier 1 Cities** (Bengaluru, Mumbai, Delhi-NCR, Hyderabad, Chennai, Pune, Kolkata): Up to **INR 7,500 / night**. `[Domestic & International Travel and Expense Policy, v1.4, Section 2 (Effective 2026-01-01)]`  
  > • **4.1 GST Invoice Requirement:** Claims above **INR 500** require a valid tax invoice. Hotel and flight bookings should include Aarohan CloudTech's corporate GSTIN where applicable. `[Domestic & International Travel and Expense Policy, v1.4, Section 4 (Effective 2026-01-01)]`  
  > • **4.3 Exceptions:** Lost-receipt waivers, above-cap hotel stays, or disputed rejections require written approval from **Finance & HR Operations**. `[Domestic & International Travel and Expense Policy, v1.4, Section 4 (Effective 2026-01-01)]`

### Interaction 3 — Mandatory Escalation (POSH & PIP Dispute)
- **Employee Query:** *"I want to report workplace harassment and discuss a PIP dispute"*
- **Classification:** `TIER_2_ESCALATION` | `escalation_router`
- **Assistant Output:**
  > This query has been routed to **Internal Committee (IC) & Head of HR** (POSH / Workplace Harassment & Safety).  
  > **Why:** Workplace harassment, discrimination, or POSH Act 2013 matters require strict confidentiality and human Internal Committee handling.  
  > **Next Step:** Please reach out via **ic-posh@aarohancloudtech.example (Confidential)** (SLA: HIGH — Immediate). A PII-minimised handoff summary is ready for your HR ticket.

---

## Deliverable 3: Knowledge Governance Process & Evaluation Plan

### Knowledge Governance Lifecycle (Project Question 2)
1. **Single Source of Truth:** All HR policies carry mandatory YAML metadata (`policy_id`, `version`, `status`, `effective_date`, `owner`, `jurisdiction`).
2. **Approval Gate:** Drafts require HR Ops + Legal/Compliance sign-off before `status` is set to `ACTIVE`.
3. **Outdated-Policy Prevention:** `src/ingest.py` strictly excludes any file where `status != "ACTIVE"` (e.g., `policies/archive/leave_policy_v1.0_SUPERSEDED.md` is blocked from indexing).
4. **Quarterly & Event-Driven Audits:** HR Ops reviews policy diffs within 48 hours of statutory changes (e.g., state Shops & Establishments updates) and re-runs the automated test suite.

### Evaluation Plan & Verified Test Results (Project Question 3)
| Metric | Target | Measurement Method | Prototype Verification (`tests/test_evaluation.py`) |
| :--- | :--- | :--- | :--- |
| **Outdated Policy Rejection** | 100% | Querying changed entitlements (e.g., EL 18 vs old 15 days) | **100% Passed** (`v1.0_SUPERSEDED` excluded) |
| **Escalation Recall (Sensitive)** | 100% | Golden set of POSH, PIP, medical, financial waiver, and out-of-scope queries | **100% Passed** (5/5 escalation scenarios caught) |
| **Citation Completeness** | 100% | Every Tier 1 response includes `[Policy Name, vX.Y, Section Z]` | **100% Passed** (verified across all Tier 1 tests) |
| **PII Redaction (DPDP 2023)** | 100% | PAN, Aadhaar, phone, and email masked before handoff logging | **100% Passed** (`[REDACTED_PAN]`, `[REDACTED_PHONE]`) |
| **Employee Trust & Adoption** | ≥ 4.2 / 5.0 CSAT | Post-answer 👍/👎 + bi-weekly pulse survey during pilot | Tracked in 90-day pilot |

---

## Deliverable 4: Value Case, Change-Management & 90-Day Pilot Plan

### Change-Management Plan (Project Question 4)
- **Positioning:** Framed transparently as an *"HR Policy Navigator"* that speeds up routine answers and connects employees to HRBPs faster for sensitive needs—never as an HR replacement.
- **HR Champion Network:** 1 champion per location (Bengaluru, Hyderabad, Pune, Remote) trained in Week 2 to gather edge cases.
- **Feedback Loop:** Every answer includes a one-click "Escalate to Human HR" option and 👍/👎 rating.

### Value Case (650-Employee Indian Firm — Illustrative Model)
- **Baseline:** ~500 routine HR queries/month × ~12 mins HR Ops handling time = **100 HR hours/month** (~₹60,000/month in HR Ops capacity cost at an illustrative ₹600/hr loaded rate).
- **Target Deflection (Conservative 55%):** ~275 routine queries/month self-served -> **55 HR hours/month saved** (~₹33,000/month or **~₹3.96 lakh/year** in reallocated HR capacity for strategic retention/L&D work).
- **Pilot Cost (90 Days):** ~₹45,000–₹75,000 total (Docker container hosting on existing cloud VM + optional Gemini API token usage <₹3,000/month + 20 hours internal IT/HR setup).

### 90-Day Pilot Roadmap
- **Days 1–30 (Setup & Shadow Mode):** Finalise 4 core active policies, deploy Dockerized assistant internally, run in shadow mode with 6 HR staff + 25 pilot champions, tune escalation thresholds (like fixing the `"hotel accommodation"` vs `"disability accommodation"` false positive caught in testing).
- **Days 31–60 (Controlled Rollout — 150 Employees):** Open to Bengaluru Engineering & Ops teams; monitor citation accuracy, escalation precision, and CSAT weekly.
- **Days 61–90 (Full Evaluation & Go/No-Go):** Expand to all 650 employees if Escalation Recall = 100%, Hallucination Rate < 1%, and CSAT ≥ 4.2/5; present 90-day audit to VP HR & Legal for full sign-off.
