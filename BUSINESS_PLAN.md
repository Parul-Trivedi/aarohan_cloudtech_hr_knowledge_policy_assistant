# Business Plan: Aarohan HR Knowledge & Policy Assistant

**Team:** Parul Trivedi (Project Lead), Aradhya Shukla, Somya Maurya, Saurabh Kumar, Gaurav Chhabra, Ashish Sharma  
**Context:** Growing Indian Mid-Sized Technology Organisation (Aarohan CloudTech Pvt. Ltd. — 650 employees)

---

## 1. Executive Summary and Problem Definition

Growing Indian mid-sized organisations face a persistent operational bottleneck in Human Resources: as headcount scales across hybrid hubs, HR teams are overwhelmed by repetitive, routine employee questions about leave entitlements, travel and expense caps, medical insurance, and appraisal timelines. At our target organisation, **Aarohan CloudTech Pvt. Ltd.** (650 full-time employees across Bengaluru, Hyderabad, Pune, and remote India, growing ~25% year-on-year), a lean 6-person HR team (~1:108 HR-to-employee ratio) fields an estimated 450–600 repetitive Slack and email queries every month.

Meanwhile, HR policy documents are 15–30 pages long, updated 2–3 times annually to reflect state-specific Shops and Establishments norms and internal benefit revisions, and stored across scattered folders. Employees struggle to locate the latest active rule, while HR Operations Specialists spend roughly 100 hours per month answering Tier-1 policy lookups instead of focusing on talent retention, learning, and employee wellbeing. Conversely, generic AI chatbots pose severe legal and reputational risks if they hallucinate statutory entitlements, cite superseded policy versions, or attempt to advise on sensitive workplace harassment (POSH) or Performance Improvement Plan (PIP) disputes.

This business plan proposes a **Responsible, Offline-First Hybrid HR Knowledge and Policy Assistant**. Rather than replacing human HR judgment, the assistant resolves routine, well-documented Tier-1 queries in seconds with **mandatory versioned citations**, while **immediately escalating** sensitive, ambiguous, or low-confidence cases to Human HR with a privacy-minimised handoff summary.

---

## 2. Customer Segment, Market Evidence, and Alternatives

### Target Customer Segment
Our primary internal customer is **growth-stage Indian mid-market enterprises (300–1,500 employees)** in IT/SaaS, professional services, and distributed operations. At this scale, organisations are too large for informal word-of-mouth HR support, yet lean enough that HR Operations teams cannot afford dedicated 24/7 helpdesk shifts across hybrid time zones. Within Aarohan CloudTech, the dual user groups are:
- **Employees (650 users):** Seeking instant, trustworthy, mobile/desktop answers to everyday policy questions without waiting 1–2 business days for an email reply.
- **HR Operations & HRBPs (6 users):** Seeking relief from repetitive Tier-1 ticket volume while retaining 100% control over sensitive employee relations, exceptions, and statutory compliance.

### Market & Regulatory Evidence (India Context)
Indian employers operate within a strict statutory environment where inaccurate HR advice carries direct legal liability:
1. **Maternity Benefit (Amendment) Act, 2017:** Mandates 26 weeks of paid maternity leave for the first two surviving children (for employees with at least 80 days of service in the preceding 12 months) and 12 weeks from the third child onwards, alongside crèche mandates for establishments with 50+ employees (Ministry of Labour and Employment, Government of India).
2. **POSH Act, 2013 (Section 4):** Requires every workplace with 10 or more employees to constitute an Internal Committee (IC) with at least 50% women members and an external member; non-compliance attracts penalties up to ₹50,000 and potential license cancellation. Automated bots must never adjudicate or delay harassment reports.
3. **Digital Personal Data Protection (DPDP) Act, 2023:** Permits employers to process employee data under Section 7 (*"for the purposes of employment"*) as a legitimate use, but strictly enforces **data minimisation**, **purpose limitation**, and **storage limitation**. Relying on blanket employee consent is legally fragile due to employer-employee power asymmetry.

### Evaluation of Alternatives
| Alternative | Strengths | Weaknesses / Why Rejected |
| :--- | :--- | :--- |
| **Status Quo (Static PDFs + HR Email/Slack)** | Zero software cost; human judgment on all cases | Slow response times (24–48h); ~100 hrs/month HR Ops bottleneck; employees read outdated PDFs |
| **Enterprise SaaS HR Helpdesk (e.g., ServiceNow/Zendesk AI)** | Mature ticketing & analytics | High per-seat licensing cost; overkill for a 650-person firm; cloud data residency/PII concerns |
| **Unconstrained Public LLM (e.g., raw ChatGPT)** | Fluent natural language | High hallucination risk; no awareness of internal company versions; DPDP violation if PII is pasted |
| **Proposed Solution (Offline-First Hybrid RAG + Escalation Router)** | **100% grounded in active policies; zero-cost offline core; mandatory Tier-2 escalation; Dockerised** | Requires disciplined policy metadata tagging and weekly HR audit (addressed in Governance) |

---

## 3. Solution and GenAI Workflow

Our solution is a **dual-tier, offline-first hybrid HR Policy Assistant** built in Python and packaged in Docker (`Dockerfile`, `docker-compose.yml`) so it runs reliably even without external internet access, with optional Gemini API synthesis when `GEMINI_API_KEY` is configured.

### End-to-End GenAI Workflow
1. **Active-Only Policy Ingestion (`src/ingest.py`):** All policy documents carry YAML frontmatter (`policy_id`, `version`, `status`, `effective_date`, `owner`). The ingestion pipeline strictly filters out any document where `status != "ACTIVE"`, automatically blocking archived or superseded policies (e.g., `leave_policy_v1.0_SUPERSEDED.md`) from entering the search index.
2. **Offline BM25 Retrieval (`src/retriever.py`):** Employee queries are matched against active section-level chunks using BM25 ranking—requiring zero external vector-database fees or GPU hardware.
3. **Sensitivity & Confidence Escalation Router (`src/router.py`):** Before generating any policy answer, the router evaluates two gates:
   - *Gate 1 (Sensitivity Guardrails):* Regex/intent rules immediately intercept POSH/harassment, PIP/disciplinary/termination disputes, active hospitalisation claim rejections, disability accommodations, financial waivers, and explicit *"talk to HR"* requests.
   - *Gate 2 (Confidence Threshold):* If the top BM25 retrieval score falls below `1.8`, the system refuses to guess and escalates as an out-of-scope query.
4. **Grounded Response & Citation (`src/assistant.py`):** For Tier-1 queries, the assistant extracts relevant clauses (offline deterministic mode) or synthesises a concise summary strictly from retrieved chunks (Gemini Hybrid Mode), appending inline citations (`[Policy Name, vX.Y, Section Z (Effective YYYY-MM-DD)]`) and an **AI Transparency Notice**.
5. **DPDP-Aligned Privacy Filter (`src/privacy.py`):** Masks Indian PII (PAN, Aadhaar, phone numbers, email addresses) before storing query logs or generating Tier-2 handoff summaries.

---

## 4. Validation Method and Findings

To test our assumptions before committing to a company-wide rollout, we built a working prototype and executed a 10-case automated evaluation suite (`tests/test_evaluation.py`) alongside three end-to-end CLI interaction tests.

### Key Findings from Prototype Testing
1. **Outdated Policy Prevention (100% Pass):** When queried on Earned Leave, the assistant correctly returned **18 days** from `Leave and Attendance Policy v2.1` and completely ignored the archived `v1.0` file (which listed 15 days).
2. **Real-World False-Positive Bug Caught & Fixed:** During initial testing of *"What is the hotel accommodation cap for Bengaluru?"*, our sensitivity router falsely escalated the query to Tier 2 because the word `"accommodation"` triggered the disability-accommodation rule. We overrode and refined the rule to require specific qualifiers (`(disability|medical|workplace|reasonable)\s+accommodation`), restoring Tier-1 accuracy while preserving medical escalation safety.
3. **Escalation Recall & PII Redaction (100% Pass):** All 5 sensitive/out-of-scope test cases (POSH, PIP appeal, hospitalisation claim rejection, lost-receipt waiver, and an absurd out-of-scope query) escalated cleanly without hallucination, and PAN/phone numbers were masked in handoff summaries.
4. **Objections Addressed:**
   - *Objection: "Employees won't trust a bot with HR rules."* -> Mitigated via mandatory section-level citations, visible effective dates, and a prominent one-click escalation path.
   - *Objection: "Cloud AI downtime or API costs will break the tool."* -> Mitigated via 100% offline deterministic fallback inside Docker.

---

## 5. Operating Model, Technology Needs, and Implementation Roadmap

### Operating Model
- **Policy Owners (HR Ops & Total Rewards):** Author and tag policy updates in Markdown/Git or SharePoint.
- **Compliance Gate (Legal / HRBP):** Reviews statutory alignment before flipping `status: ACTIVE`.
- **Escalation Handlers:** Internal Committee (`ic-posh@...`) for POSH (immediate SLA); assigned HRBPs for PIP/medical (24h SLA); Finance & HR Ops for travel/expense exceptions (2-day SLA).

### Technology Needs
- **Runtime:** Python 3.12 (standard library only for core), Docker & Docker Compose for portable, offline-ready deployment.
- **Optional LLM Layer:** Gemini API (`gemini-2.0-flash`) via REST for conversational phrasing when `GEMINI_API_KEY` is enabled.
- **Integration (Post-Pilot):** Slack/Microsoft Teams webhook connector and read-only HRMS link-outs.

### 90-Day Pilot Roadmap
- **Days 1–30 (Setup & Shadow Mode):** Finalise 4 core active policies, deploy Docker container on internal VM, run shadow-mode testing with 6 HR staff and 25 location champions, calibrate confidence thresholds.
- **Days 31–60 (Controlled Pilot — 150 Employees):** Launch to Bengaluru Engineering & Ops; track weekly citation accuracy, escalation precision, and 👍/👎 feedback.
- **Days 61–90 (Evaluation & Go/No-Go Decision):** Audit logs for zero hallucinations and 100% sensitive-case recall; present ROI and trust metrics to VP HR for full 650-employee rollout.

---

## 6. Business Model, Costs, Benefits, and Success Metrics

As an internal enterprise productivity tool, the assistant operates on a **cost-avoidance and HR-capacity reallocation model** rather than external revenue.

### Illustrative Costs vs. Benefits (650-Employee Organisation)
- **90-Day Pilot & Year-1 Cost:**
  - Internal Docker hosting on existing cloud VM: ~₹1,500/month (₹18,000/year).
  - Optional Gemini API usage (~300 hybrid queries/month): <₹2,500/month (~₹30,000/year; ₹0 in pure offline mode).
  - Setup & Governance Maintenance (~20 hrs setup + 4 hrs/month audit at illustrative ₹600/hr): ~₹40,800/year.
  - **Total Year-1 Illustrative Cost:** **~₹88,800** (under ₹1 lakh).
- **Quantified Benefits (Conservative 55% Tier-1 Deflection):**
  - Baseline: 500 routine queries/month × 12 mins = 100 HR Ops hours/month.
  - Deflected: 275 queries/month -> **55 HR hours/month saved** (660 hours/year).
  - At an illustrative ₹600/hr loaded HR Ops cost, this represents **~₹3,96,000/year in reallocated HR capacity** (~4.4× Year-1 cost) plus faster employee turnaround (<5 seconds vs. 24–48 hours).

### Success Metrics (KPIs)
| Metric | Target |
| :--- | :--- |
| **Sensitive Escalation Recall** | **100%** (zero missed POSH/PIP/medical cases) |
| **Citation Accuracy** | **≥ 99%** (verified against active policies) |
| **Outdated Policy Leakage** | **0%** (`SUPERSEDED` files blocked) |
| **Tier-1 Query Deflection** | **≥ 50–55%** within 90 days |
| **Employee Trust / CSAT** | **≥ 4.2 / 5.0** |

---

## 7. Responsible AI, Legal, Privacy, and Governance Plan

1. **Privacy & DPDP Act 2023 Compliance:** The assistant processes only policy-lookup queries, never stores Aadhaar/PAN/phone numbers in logs (`src/privacy.py` redacts PII automatically), and restricts data use strictly to employment support under Section 7 legitimate-use boundaries.
2. **Employment-Law Sensitivity:** Statutory rules (Maternity Benefit Act, Gratuity, EPF, POSH) are cited verbatim from Legal-approved policy text; generative paraphrasing is prohibited for POSH and disciplinary matters, which trigger immediate human routing.
3. **Bias & Fairness:** Deterministic policy extraction ensures identical, neutral answers regardless of employee gender, band, or location (aside from explicit city-tier travel caps).
4. **Outdated Policy Mitigation:** Automated `status == "ACTIVE"` enforcement prevents stale 2024 rules from ever reaching employees.
5. **Transparency:** Every response displays a persistent **AI Transparency Notice** clarifying that the tool is automated and does not make binding legal or employment decisions.

---

## 8. Conclusion: Recommendation and Next Decision

Our working prototype and 10/10 evaluation results demonstrate that a **lightweight, offline-first Hybrid HR Knowledge and Policy Assistant** solves Aarohan CloudTech's Tier-1 HR bottleneck safely, affordably (<₹1 lakh/year), and in full alignment with Indian labour and data-protection laws. By combining strict active-version governance with deterministic escalation guardrails, the organisation captures ~55 hours/month of HR capacity without compromising employee trust or legal compliance.

**Next Decision Required:** Approve the **90-day controlled pilot** (starting with 150 Bengaluru employees in Days 31–60) and designate one HR Operations lead and one Legal reviewer as Policy Governance Owners.
