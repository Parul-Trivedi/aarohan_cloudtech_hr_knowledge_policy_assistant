# Phase 1: Target Organisation Persona & Self-Service vs. Escalation Matrix

## 1. Target Indian Organisation Persona (Synthetic Case)

| Attribute | Details |
| :--- | :--- |
| **Company Name** | **Aarohan CloudTech Pvt. Ltd.** *(Synthetic Indian B2B SaaS & Cloud Services firm)* |
| **Headcount** | 650 full-time employees (~25% YoY headcount growth) |
| **Locations** | Bengaluru (HQ — 380), Hyderabad (150), Pune (80), Remote across India (40) |
| **HR Team Structure** | 6 HR staff total: 1 Head of HR, 2 HR Business Partners (HRBPs), 2 HR Operations Specialists, 1 Talent Acquisition Lead |
| **Core Problem** | HR Operations receives ~450–600 repetitive Slack/email queries per month on leave rules, travel caps, insurance claims, and appraisal timelines. Policies are 15–30 page documents updated 2–3 times a year across different state Shops & Establishments rules. |
| **Applicable Indian Frameworks** | Digital Personal Data Protection (DPDP) Act, 2023; POSH Act, 2013; Maternity Benefit (Amendment) Act, 2017; Payment of Gratuity Act, 1972; EPF & MP Act, 1952; Karnataka/Telangana/Maharashtra Shops & Establishments Acts. |

---

## 2. Self-Service vs. Escalation Matrix (Project Question 1)

To balance **efficiency (deflecting routine queries)** with **safety, empathy, and legal compliance**, every employee query is classified into **Tier 1 (Self-Service)** or **Tier 2 (Mandatory Human HR Escalation)**.

| Category | Tier 1: Self-Service (AI Answers with Citations) | Tier 2: Mandatory Escalation (Routed to Human HR) | Rationale & Risk Control |
| :--- | :--- | :--- | :--- |
| **Leave & Attendance** | • Leave types & annual entitlements (EL, CL, SL)<br>• Carry-forward & encashment caps<br>• Standard Maternity (26 weeks) / Paternity leave eligibility<br>• Public holiday list & optional holidays<br>• Standard WFH / hybrid attendance norms | • Extended unpaid medical leave / sabbatical requests<br>• Leave dispute or manager rejection appeal<br>• Bereavement/compassionate exceptions beyond policy<br>• Pregnancy complication or adoption/surrogacy edge cases | Statutory & empathetic edge cases require human discretion and confidential medical context. |
| **Travel & Expenses** | • City-tier hotel & per diem caps (Tier 1 vs Tier 2/3)<br>• Domestic flight/rail class eligibility<br>• Local conveyance & client meal rules<br>• GST invoice requirements & 15-day claim SLA | • Exception requests above policy cap<br>• Lost-receipt waivers or disputed reimbursements<br>• International visa/relocation tax queries<br>• Suspected expense policy violation | Financial exceptions and compliance audits must be signed off by HR/Finance. |
| **Benefits & Statutory** | • Group Medical Insurance (GMC) sum insured & room-rent caps<br>• Parental insurance add-on rules & timelines<br>• EPF contribution % & UAN/Gratuity eligibility rules (5-year rule)<br>• Wellness/OPD allowance & EAP helpline info | • Active hospitalisation / cashless claim rejection<br>• Disability or chronic illness accommodation<br>• Nominee disputes or bereavement settlement<br>• Individual salary/CTC/taxation restructuring | Medical privacy (DPDP sensitive data) and financial/legal liability require direct HRBP handling. |
| **Performance & Conduct** | • Appraisal cycle dates (mid-year & annual)<br>• Rating scale definitions & promotion eligibility criteria<br>• L&D budget & certification reimbursement process | • Performance Improvement Plan (PIP) disputes or appeals<br>• Interpersonal conflict, bullying, or **POSH (harassment)** complaints<br>• Disciplinary action, termination, or severance<br>• Whistleblower or ethics concerns | **Zero-tolerance for AI handling** of POSH, disciplinary, or legal-risk matters. |
| **System / Meta** | • General "Where do I find X policy?" navigation | • **Low retrieval confidence** (no strong policy match)<br>• **Conflicting or ambiguous** multi-policy query<br>• Employee explicitly types *"talk to HR"* / *"human"* | Prevents hallucination and preserves employee trust. |

---

## 3. Escalation Handoff Protocol
When a Tier 2 trigger fires, the assistant:
1. **Stops** policy-advice generation immediately (especially for POSH/grievance/medical).
2. Displays a **transparent, empathetic message** stating why a human HR specialist is best suited to help.
3. Provides the **direct escalation channel** (e.g., Internal Committee for POSH, assigned HRBP ticket queue for PIP/medical, HR Ops for exceptions).
4. Generates a **PII-minimised structured handoff summary** (Category, Trigger Reason, Timestamp, Employee-confirmed summary) with user consent before logging.
