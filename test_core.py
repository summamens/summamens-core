import json
import tempfile
import unittest
from pathlib import Path

from summamens_core import Evidence, EvidenceLedger, Proposal, evaluate, demo


class ArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.ledger = EvidenceLedger()
        self.a = self.ledger.append(Evidence("source-a", "Memory persists.", .8))
        self.b = self.ledger.append(Evidence("source-b", "Memory retrieval.", .7))

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "memory.json"
            self.ledger.save(p)
            self.assertEqual(self.ledger.events, EvidenceLedger.load(p).events)

    def test_tampering_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "memory.json"
            self.ledger.save(p)
            data = json.loads(p.read_text())
            data[0]["evidence"]["confidence"] = .9
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                EvidenceLedger.load(p)

    def test_retrieval(self):
        self.assertEqual(self.ledger.retrieve("memory", 1), (self.a,))
        self.assertEqual(self.ledger.retrieve("unrelated"), ())

    def test_agreement_is_not_execution(self):
        result = evaluate([Proposal("a", "compare", (self.a.identifier,)),
                           Proposal("b", "compare", (self.b.identifier,))],
                          self.ledger, {"compare"})
        self.assertEqual(result.status, "eligible_for_review")

    def test_disagreement_and_unauthorized_action(self):
        result = evaluate([Proposal("a", "publish", (self.a.identifier,)),
                           Proposal("b", "compare", (self.b.identifier,))],
                          self.ledger, {"compare"})
        self.assertIn("agents disagree", result.reasons)
        self.assertIn("outside allowed action set", result.reasons)

    def test_unknown_evidence_and_duplicate_agent(self):
        result = evaluate([Proposal("a", "compare", ("unknown",)),
                           Proposal("a", "compare", (self.a.identifier,))],
                          self.ledger, {"compare"})
        self.assertEqual(result.status, "review")
        self.assertIn("unverified evidence identifiers", result.reasons)
        self.assertIn("insufficient distinct agents", result.reasons)

    def test_single_source_not_independent(self):
        result = evaluate([Proposal("a", "compare", (self.a.identifier,)),
                           Proposal("b", "compare", (self.a.identifier,))],
                          self.ledger, {"compare"})
        self.assertIn("insufficient distinct source labels", result.reasons)

    def test_low_confidence(self):
        c = self.ledger.append(Evidence("source-c", "A tentative observation.", .2))
        result = evaluate([Proposal("a", "compare", (self.a.identifier,)),
                           Proposal("b", "compare", (c.identifier,))],
                          self.ledger, {"compare"})
        self.assertIn("confidence below threshold", result.reasons)

    def test_deterministic_demo(self):
        self.assertEqual(demo(), demo())


if __name__ == "__main__":
    unittest.main()
