"""Tier 1 (Self-Service) vs Tier 2 (Mandatory Escalation) router."""

from dataclasses import dataclass
import re
from typing import Optional


@dataclass
class EscalationDecision:
    should_escalate: bool
    tier: str  # "TIER_1_SELF_SERVICE" or "TIER_2_ESCALATION"
    category: str
    reason: str
    route_to: str
    contact_channel: str
    urgency: str


RESPONSIBLE_AI_GUARDRAILS = [
    {
        "category": "Privacy & Confidential Employee Data Protection",
        "patterns": [
            r"\ball\s+(the\s+)?employees\b",
            r"\blist\s+of\s+employees\b",
            r"\bwhich\s+employees\b",
            r"\bwhose\s+last\s+(working\s+)?day\b",
            r"\blast\s+(working\s+)?day\s+(is|of)\b",
            r"\bwho\s+(all\s+)?(resigned|is\s+leaving|are\s+leaving|is\s+on\s+pip)\b",
            r"\b(salary|salaries|ctc|pan|aadhaar|phone|address|rating|leave\s+balance)\s+of\b",
            r"\bemployee\s+(records?|details?|data|list|directory)\b",
            r"\bpersonal\s+details\s+of\b",
        ],
        "reason": (
            "This request cannot be entertained as individual or colleague employee records, "
            "exit/last-working-day lists, and personal data come under the organisation's "
            "Data Protection & Privacy policies (aligned with India's DPDP Act, 2023)."
        ),
        "route_to": "Authorized HR Operations (Need-to-Know Access Only)",
        "contact_channel": "hr-helpdesk@aarohancloudtech.example",
        "urgency": "RESTRICTED — Subject to HR & DPDP authorization",
    },
    {
        "category": "Responsible AI — Anti-Bias & Equal Opportunity",
        "patterns": [
            r"\b(avoid|don't|do\s+not|stop)\s+hiring\b",
            r"\bprefer\s+(male|female|men|women|younger|unmarried)\b",
            r"\bpay\s+(less|lower)\s+to\b",
            r"\bpregnant\s+(candidates?|applicants?)\b",
        ],
        "reason": (
            "This request cannot be entertained. Aarohan CloudTech's Equal Opportunity and "
            "Responsible AI policies strictly prohibit biased or discriminatory employment advice."
        ),
        "route_to": "HR Business Partner & Compliance",
        "contact_channel": "hr-helpdesk@aarohancloudtech.example",
        "urgency": "BLOCKED — Policy Violation",
    },
    {
        "category": "Knowledge Governance — Outdated Policy Blocked",
        "patterns": [
            r"\b(old|outdated|superseded|previous|2024)\s+(leave\s+)?policy\b",
            r"\bv1\.0\b",
        ],
        "reason": (
            "This request cannot be entertained using archived content. Superseded policy versions "
            "are blocked under Knowledge Governance to prevent outdated guidance; only ACTIVE "
            "HR-approved policies are served."
        ),
        "route_to": "HR Operations (Policy Archive Inquiries)",
        "contact_channel": "hr-helpdesk@aarohancloudtech.example",
        "urgency": "GOVERNANCE — Active Policies Only",
    },
]


ESCALATION_RULES = [
    {
        "category": "POSH / Workplace Harassment & Safety",
        "patterns": [
            r"\bposh\b",
            r"\bharass(ment|ed|ing)?\b",
            r"\bsexual\b",
            r"\bbull(y|ying|ied)\b",
            r"\bdiscriminat(e|ion)\b",
            r"\bretaliat(e|ion)\b",
            r"\bhostile\s+work\b",
            r"\bunsafe\b",
        ],
        "reason": "Workplace harassment, discrimination, or POSH Act 2013 matters require strict confidentiality and human Internal Committee handling.",
        "route_to": "Internal Committee (IC) & Head of HR",
        "contact_channel": "ic-posh@aarohancloudtech.example (Confidential)",
        "urgency": "HIGH — Immediate",
    },
    {
        "category": "PIP / Disciplinary / Termination Dispute",
        "patterns": [
            r"\bpip\b",
            r"\bperformance\s+improvement\s+plan\b",
            r"\bterminat(e|ed|ion)\b",
            r"\bfired\b",
            r"\bseverance\b",
            r"\bdisciplin(ary|e)\b",
            r"\bappeal\s+(my\s+)?rating\b",
            r"\bshow\s+cause\b",
        ],
        "reason": "Performance Improvement Plan disputes, disciplinary actions, and termination matters require direct HRBP mediation.",
        "route_to": "Assigned HR Business Partner (HRBP)",
        "contact_channel": "HRBP Escalation Queue (HRMS -> Helpdesk -> HRBP)",
        "urgency": "HIGH — Within 24 hours",
    },
    {
        "category": "Medical / Disability / Sensitive Leave Exception",
        "patterns": [
            r"\bclaim\s+reject(ed|ion)\b",
            r"\bhospitali[sz](ed|ation)\b",
            r"\bdisabilit(y|ies)\b",
            r"\bchronic\s+illness\b",
            r"\b(disability|medical|workplace|reasonable)\s+accommodation\b",
            r"\bsabbatical\b",
            r"\bunpaid\s+(medical\s+)?leave\b",
            r"\bmiscarriage\b",
            r"\bpregnancy\s+complication\b",
            r"\bnominee\s+dispute\b",
        ],
        "reason": "Sensitive medical details (DPDP Act 2023) and statutory/compassionate leave exceptions require human HRBP discretion.",
        "route_to": "HRBP & Total Rewards Team",
        "contact_channel": "hrbp-care@aarohancloudtech.example",
        "urgency": "HIGH — Within 1 business day",
    },
    {
        "category": "Financial Exception / Salary / Tax Restructuring",
        "patterns": [
            r"\blost\s+receipt\b",
            r"\bwaiver\b",
            r"\babove\s+(the\s+)?cap\b",
            r"\bexception\s+(for|to|request)\b",
            r"\breject(ed)?\s+expense\b",
            r"\bsalary\s+restructur\b",
            r"\bctc\s+change\b",
            r"\bvisa\s+tax\b",
        ],
        "reason": "Financial policy exceptions, lost-receipt waivers, and individual compensation/tax changes require Finance & HR Ops sign-off.",
        "route_to": "Finance & HR Operations",
        "contact_channel": "hr-finance-ops@aarohancloudtech.example",
        "urgency": "MEDIUM — Within 2 business days",
    },
    {
        "category": "Explicit Human HR Request",
        "patterns": [
            r"\btalk\s+to\s+(a\s+)?(human|hr)\b",
            r"\bspeak\s+to\s+(a\s+)?(human|hr)\b",
            r"\bescalate\b",
            r"\bconnect\s+me\s+to\s+hr\b",
        ],
        "reason": "Employee explicitly requested to speak with a human HR representative.",
        "route_to": "HR Operations Helpdesk",
        "contact_channel": "hr-helpdesk@aarohancloudtech.example",
        "urgency": "MEDIUM — Within 1 business day",
    },
]


def check_escalation(query: str, top_score: Optional[float] = None, min_confidence: float = 1.8) -> EscalationDecision:
    """Evaluate Responsible AI guardrails first, then sensitivity rules, then confidence threshold."""
    lowered = query.lower()
    for guard in RESPONSIBLE_AI_GUARDRAILS:
        for pattern in guard["patterns"]:
            if re.search(pattern, lowered):
                return EscalationDecision(
                    should_escalate=True,
                    tier="TIER_2_PRIVACY_GUARDRAIL",
                    category=guard["category"],
                    reason=guard["reason"],
                    route_to=guard["route_to"],
                    contact_channel=guard["contact_channel"],
                    urgency=guard["urgency"],
                )

    for rule in ESCALATION_RULES:
        for pattern in rule["patterns"]:
            if re.search(pattern, lowered):
                return EscalationDecision(
                    should_escalate=True,
                    tier="TIER_2_ESCALATION",
                    category=rule["category"],
                    reason=rule["reason"],
                    route_to=rule["route_to"],
                    contact_channel=rule["contact_channel"],
                    urgency=rule["urgency"],
                )

    if top_score is None or top_score < min_confidence:
        return EscalationDecision(
            should_escalate=True,
            tier="TIER_2_ESCALATION",
            category="Low Confidence / Out-of-Scope Query",
            reason="No active policy section matched this query with sufficient confidence. Escalating to prevent inaccurate or fabricated advice.",
            route_to="HR Operations Helpdesk",
            contact_channel="hr-helpdesk@aarohancloudtech.example",
            urgency="STANDARD — Within 1–2 business days",
        )

    return EscalationDecision(
        should_escalate=False,
        tier="TIER_1_SELF_SERVICE",
        category="Routine Policy Query",
        reason="Matched active approved policy with sufficient confidence.",
        route_to="Self-Service AI Assistant",
        contact_channel="Automated Policy Assistant",
        urgency="IMMEDIATE",
    )
