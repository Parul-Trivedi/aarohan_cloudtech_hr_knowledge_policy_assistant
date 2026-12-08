# Reflection Note — Errors, Overrides, Verification, and Learning

**Project:** HR Knowledge and Policy Assistant (Project 4)  
**Team:** Parul Trivedi (Project Lead), Aradhya Shukla, Somya Maurya, Saurabh Kumar, Gaurav Chhabra, Ashish Sharma

---

### 1. Specific AI & Automation Errors Caught
- **False-Positive Sensitivity Escalation (`src/router.py`):** While designing the Tier-2 escalation guardrails, the AI-assisted regex list included a broad `r"\baccommodation\b"` pattern intended to catch disability and chronic-illness workplace accommodations. When we ran our evaluation suite (`tests/test_evaluation.py`), the routine query *"What is the hotel accommodation cap for Bengaluru?"* failed because it was falsely escalated to Human HR.
- **Runtime & Environment Assumptions (`str | Path` & Docker):** Initial code generation used Python 3.10+ union type hints (`str | Path`), which would fail on older local Python 3.8 runtimes, and assumed the Docker Desktop daemon was running. Attempting `docker build` revealed the daemon was stopped (`dockerDesktopLinuxEngine` pipe unavailable), forcing us to verify locally on Python 3.8 and refactor type hints to `Union[str, Path]`.

### 2. Human Overrides & Business Judgment
- **Refining Guardrails Without Weakening Safety:** Instead of removing the accommodation check, we exercised domain judgment and narrowed the pattern to `(disability|medical|workplace|reasonable)\s+accommodation`, ensuring hotel travel caps remain self-service while genuine medical accommodation requests still escalate.
- **Choosing Offline-First Hybrid Over Cloud-Only LLM:** Rather than relying solely on an external LLM API (which introduces latency, token costs, DPDP data-transfer concerns, and viva-demo fragility), we designed an offline-first BM25 + deterministic extraction core with optional Gemini API synthesis.
- **Synthetic Policy Authoring:** To uphold the non-negotiable rule against uploading confidential company data, we authored synthetic Indian HR policies and added a `SUPERSEDED` v1.0 archive file specifically to prove our governance filter works in practice.

### 3. Verification Discipline
We treated every legal and operational claim as unverified until checked against credible sources. Specifically, we verified:
- **Maternity Benefit (Amendment) Act, 2017:** 26 weeks for first two surviving children (80-day service threshold, crèche rule for 50+ employees).
- **POSH Act, 2013 (Section 4):** Mandatory Internal Committee per workplace with 10+ employees, 50% women representation, and Section 26 penalties.
- **DPDP Act, 2023 (Section 7):** Legitimate-use basis (*"for the purposes of employment"*), data minimisation, and why blanket employee consent is legally weak due to power asymmetry.
All prototype claims (10/10 unit tests, 3 CLI Q&A outputs, PII redaction) were verified directly by running the code. Operational figures (500 queries/month, ₹600/hr HR rate) are explicitly marked as **illustrative model assumptions** pending the 90-day pilot.

### 4. Key Learning
The most important lesson from this project is that **GenAI governance is a systems-engineering problem, not just a prompt-engineering problem**. Accurate HR assistance depends on metadata versioning (`status == "ACTIVE"`), deterministic escalation boundaries for legal/human-sensitivity topics, and automated regression testing—using AI as a fast thinking partner while keeping human judgment in control.
