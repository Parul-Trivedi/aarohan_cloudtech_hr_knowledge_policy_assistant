"""Core HR Knowledge & Policy Assistant orchestrating RAG, citations, and escalation."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
import re
from typing import List, Optional, Tuple, Union

from src.ingest import IngestionReport, PolicyChunk, ingest_policies
from src.privacy import redact_pii
from src.retriever import BM25Retriever, tokenize
from src.router import EscalationDecision, check_escalation

AI_DISCLOSURE = (
    "Automated HR Policy Assistant (Aarohan CloudTech) — Answers are grounded only in "
    "active approved policies. This tool does not make binding employment or legal decisions."
)


@dataclass
class AssistantResponse:
    query_redacted: str
    mode: str  # "offline_deterministic" or "hybrid_gemini"
    tier: str
    escalated: bool
    answer: str
    citations: List[str]
    escalation: Optional[dict]
    handoff_summary: Optional[dict]
    top_score: float
    disclosure: str
    timestamp_utc: str

    def to_dict(self) -> dict:
        return asdict(self)


def _extract_relevant_lines(query: str, scored_chunks: List[Tuple[PolicyChunk, float]], max_lines: int = 5) -> str:
    """Select the most query-relevant bullet/lines weighted by chunk BM25 score."""
    q_terms = set(tokenize(query))
    scored_lines = []

    for chunk, chunk_score in scored_chunks:
        for raw_line in chunk.text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("## "):
                continue
            line_terms = set(tokenize(line))
            overlap = len(q_terms & line_terms)
            if overlap > 0:
                combined_score = chunk_score * (1.0 + overlap)
                scored_lines.append((combined_score, line, chunk.citation))

    scored_lines.sort(key=lambda x: x[0], reverse=True)
    selected = []
    seen = set()
    for _, line, citation in scored_lines:
        if line in seen:
            continue
        seen.add(line)
        clean_line = re.sub(r"^-\s*", "", line)
        selected.append(f"• {clean_line} {citation}")
        if len(selected) >= max_lines:
            break

    if not selected and scored_chunks:
        top = scored_chunks[0][0]
        body_lines = [l.strip() for l in top.text.splitlines() if l.strip() and not l.strip().startswith("## ")]
        preview = " ".join(body_lines[:3])
        selected.append(f"• {preview} {top.citation}")

    return "\n".join(selected)


class HRPolicyAssistant:
    """Main assistant class running 100% offline with grounded policy extraction."""

    def __init__(self, policies_dir: Union[str, Path] = "policies"):
        self.policies_dir = Path(policies_dir)
        self.report: IngestionReport = ingest_policies(self.policies_dir)
        self.retriever = BM25Retriever(self.report.active_chunks)

    def answer(self, query: str) -> AssistantResponse:
        now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        redacted_query = redact_pii(query.strip())

        # Step 1: Retrieve top active policy chunks
        results = self.retriever.search(redacted_query, top_k=3)
        top_score = results[0][1] if results else 0.0

        # Step 2: Check Tier 2 Escalation (sensitivity rules + confidence threshold)
        decision: EscalationDecision = check_escalation(redacted_query, top_score=top_score)

        if decision.should_escalate:
            is_guardrail = decision.tier == "TIER_2_PRIVACY_GUARDRAIL"
            handoff = {
                "category": decision.category,
                "route_to": decision.route_to,
                "contact_channel": decision.contact_channel,
                "urgency": decision.urgency,
                "redacted_query_summary": redacted_query,
                "timestamp_utc": now_utc,
            }
            if is_guardrail:
                escalation_msg = (
                    f"**Request Declined ({decision.category})**\n\n"
                    f"{decision.reason}\n\n"
                    f"**Authorized Channel (if applicable):** {decision.contact_channel} ({decision.urgency})."
                )
            else:
                escalation_msg = (
                    f"This query has been routed to **{decision.route_to}** ({decision.category}).\n\n"
                    f"**Why:** {decision.reason}\n"
                    f"**Next Step:** Please reach out via **{decision.contact_channel}** "
                    f"(SLA: {decision.urgency}). A PII-minimised handoff summary is ready for your HR ticket."
                )
            return AssistantResponse(
                query_redacted=redacted_query,
                mode="responsible_ai_guardrail" if is_guardrail else "escalation_router",
                tier=decision.tier,
                escalated=True,
                answer=escalation_msg,
                citations=[],
                escalation=asdict(decision),
                handoff_summary=handoff,
                top_score=top_score,
                disclosure=AI_DISCLOSURE,
                timestamp_utc=now_utc,
            )

        # Step 3: Tier 1 Self-Service grounded response
        # Filter out weakly-matching chunks and unrelated policies to prevent cross-policy noise
        top_policy_id = results[0][0].policy_id if results else None
        relevant_results = [
            (c, s) for c, s in results
            if (c.policy_id == top_policy_id and s >= top_score * 0.75) or (s >= top_score * 0.85)
        ]
        chunks = [c for c, _ in relevant_results]
        citations = list(dict.fromkeys(c.citation for c in chunks))
        mode = "offline_deterministic"
        answer_text = _extract_relevant_lines(redacted_query, relevant_results)

        return AssistantResponse(
            query_redacted=redacted_query,
            mode=mode,
            tier=decision.tier,
            escalated=False,
            answer=answer_text,
            citations=citations,
            escalation=None,
            handoff_summary=None,
            top_score=top_score,
            disclosure=AI_DISCLOSURE,
            timestamp_utc=now_utc,
        )
