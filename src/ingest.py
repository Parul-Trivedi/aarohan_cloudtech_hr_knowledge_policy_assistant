"""Document ingestion and active-version policy chunking pipeline."""

from dataclasses import dataclass
from pathlib import Path
import re
from typing import List, Tuple, Union


@dataclass
class PolicyChunk:
    policy_id: str
    policy_name: str
    version: str
    status: str
    effective_date: str
    owner: str
    section_id: str
    section_title: str
    text: str
    source_file: str

    @property
    def citation(self) -> str:
        return f"[{self.policy_name}, {self.version}, {self.section_id} (Effective {self.effective_date})]"


@dataclass
class IngestionReport:
    active_chunks: List[PolicyChunk]
    active_policies: List[dict]
    excluded_policies: List[dict]


def _parse_frontmatter(raw: str) -> Tuple[dict, str]:
    """Parse simple YAML frontmatter delimited by --- lines."""
    match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n(.*)$", raw, re.DOTALL)
    if not match:
        return {}, raw

    meta = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip()
    return meta, match.group(2)


def _split_sections(body: str) -> List[Tuple[str, str, str]]:
    """Split markdown body by ## Section headers into (section_id, section_title, text)."""
    sections: List[Tuple[str, str, str]] = []
    current_id = "Overview"
    current_title = "Overview"
    buffer: List[str] = []

    for line in body.splitlines():
        header_match = re.match(r"^##\s+(Section\s+\d+[^:]*):?\s*(.*)$", line.strip())
        if header_match:
            if buffer:
                text = "\n".join(buffer).strip()
                if text:
                    sections.append((current_id, current_title, text))
            current_id = header_match.group(1).strip()
            current_title = header_match.group(2).strip() or current_id
            buffer = [line]
        else:
            # Skip top-level # title line if buffer is empty
            if not buffer and line.strip().startswith("# "):
                continue
            buffer.append(line)

    if buffer:
        text = "\n".join(buffer).strip()
        if text:
            sections.append((current_id, current_title, text))

    return sections


def ingest_policies(policies_dir: Union[str, Path]) -> IngestionReport:
    """Load all markdown policies, strictly excluding non-ACTIVE versions."""
    root = Path(policies_dir)
    active_chunks: List[PolicyChunk] = []
    active_policies: List[dict] = []
    excluded_policies: List[dict] = []

    for md_file in sorted(root.rglob("*.md")):
        raw = md_file.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(raw)
        status = meta.get("status", "UNKNOWN").upper()
        policy_info = {
            "policy_id": meta.get("policy_id", "UNKNOWN"),
            "policy_name": meta.get("policy_name", md_file.stem),
            "version": meta.get("version", "v0.0"),
            "status": status,
            "effective_date": meta.get("effective_date", "N/A"),
            "owner": meta.get("owner", "HR Operations"),
            "file": str(md_file.relative_to(root)),
        }

        if status != "ACTIVE":
            excluded_policies.append(policy_info)
            continue

        active_policies.append(policy_info)
        for sec_id, sec_title, sec_text in _split_sections(body):
            active_chunks.append(
                PolicyChunk(
                    policy_id=policy_info["policy_id"],
                    policy_name=policy_info["policy_name"],
                    version=policy_info["version"],
                    status=status,
                    effective_date=policy_info["effective_date"],
                    owner=policy_info["owner"],
                    section_id=sec_id,
                    section_title=sec_title,
                    text=sec_text,
                    source_file=policy_info["file"],
                )
            )

    return IngestionReport(
        active_chunks=active_chunks,
        active_policies=active_policies,
        excluded_policies=excluded_policies,
    )
