"""Experimental, deterministic cognitive architecture for local research.

No model calls, network access, autonomous actions, or claims of consciousness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value: object) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def tokens(text: str) -> set[str]:
    return set(re.findall(r"\b\w+\b", text.casefold()))


@dataclass(frozen=True)
class Evidence:
    source: str
    claim: str
    confidence: float

    def __post_init__(self) -> None:
        if not self.source.strip() or not self.claim.strip():
            raise ValueError("A source and claim are required")
        if not math.isfinite(self.confidence) or not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be in [0, 1]")


@dataclass(frozen=True)
class MemoryEvent:
    sequence: int
    previous: str
    evidence: Evidence
    identifier: str


class EvidenceLedger:
    """Append-only in-memory chain; save/load verifies sequence and content."""

    def __init__(self) -> None:
        self._events: list[MemoryEvent] = []

    @property
    def events(self) -> tuple[MemoryEvent, ...]:
        return tuple(self._events)

    def append(self, evidence: Evidence) -> MemoryEvent:
        previous = self._events[-1].identifier if self._events else "genesis"
        seq = len(self._events) + 1
        identifier = digest({"sequence": seq, "previous": previous, "evidence": asdict(evidence)})
        event = MemoryEvent(seq, previous, evidence, identifier)
        self._events.append(event)
        return event

    def retrieve(self, question: str, limit: int = 5) -> tuple[MemoryEvent, ...]:
        if limit < 0:
            raise ValueError("Limit must be non-negative")
        query = tokens(question)
        scored = [(len(query & tokens(event.evidence.claim)), event) for event in self.events]
        return tuple(event for score, event in sorted(
            scored, key=lambda pair: (-pair[0], pair[1].sequence)
        ) if score > 0)[:limit]

    def save(self, path: Path) -> None:
        path.write_text(canonical([asdict(event) for event in self.events]) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> EvidenceLedger:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Expected an event list")
        ledger = cls()
        for row in data:
            event = ledger.append(Evidence(**row["evidence"]))
            if asdict(event) != row:
                raise ValueError("Ledger integrity check failed")
        return ledger


@dataclass(frozen=True)
class Proposal:
    agent: str
    action: str
    evidence_ids: tuple[str, ...]


@dataclass(frozen=True)
class Verdict:
    status: str
    reasons: tuple[str, ...]
    evidence_ids: tuple[str, ...]


def evaluate(proposals: Iterable[Proposal], ledger: EvidenceLedger,
             allowed_actions: set[str], minimum_agents: int = 2,
             minimum_sources: int = 2, threshold: float = 0.6) -> Verdict:
    """A deliberately conservative gate; an approval is not execution."""
    if minimum_agents < 1 or minimum_sources < 1 or not 0 <= threshold <= 1:
        raise ValueError("Invalid gate configuration")
    rows = tuple(proposals)
    ids = tuple(sorted({eid for row in rows for eid in row.evidence_ids}))
    reasons: list[str] = []
    known = {event.identifier: event.evidence for event in ledger.events}
    if not rows:
        reasons.append("no proposals")
    if len({row.agent for row in rows if row.agent.strip()}) < minimum_agents:
        reasons.append("insufficient distinct agents")
    actions = {row.action for row in rows}
    if len(actions) != 1:
        reasons.append("agents disagree")
    if any(not row.agent.strip() for row in rows):
        reasons.append("missing agent identity")
    if not actions <= allowed_actions:
        reasons.append("outside allowed action set")
    if any(not row.evidence_ids for row in rows):
        reasons.append("proposal without evidence")
    if set(ids) - known.keys():
        reasons.append("unverified evidence identifiers")
    evidence = [known[eid] for eid in ids if eid in known]
    if len({item.source.strip().casefold() for item in evidence}) < minimum_sources:
        reasons.append("insufficient distinct source labels")
    if any(item.confidence < threshold for item in evidence):
        reasons.append("confidence below threshold")
    return Verdict("review" if reasons else "eligible_for_review", tuple(reasons), ids)


def demo() -> dict:
    ledger = EvidenceLedger()
    a = ledger.append(Evidence("synthetic:observer-a", "Memory remains available across a restart.", .8))
    b = ledger.append(Evidence("synthetic:observer-b", "Memory recalls an earlier observation.", .7))
    accepted = evaluate([Proposal("agent-a", "compare", (a.identifier,)),
                         Proposal("agent-b", "compare", (b.identifier,))],
                        ledger, {"compare"})
    rejected = evaluate([Proposal("agent-a", "publish", (a.identifier,)),
                         Proposal("agent-b", "compare", (b.identifier,))],
                        ledger, {"compare"})
    return {"scenario": "synthetic illustration, not empirical findings",
            "retrieved_memory": [event.identifier for event in ledger.retrieve("memory")],
            "agreement": asdict(accepted), "disagreement": asdict(rejected)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Run the deterministic synthetic scenario")
    args = parser.parse_args()
    if args.demo:
        print(json.dumps(demo(), indent=2))
    else:
        parser.print_help()
