"""Experiment E01: distinct source labels do not establish independence.

Run: python experiment_provenance.py
Baseline: SUMMAMENS Core v0.1.0-alpha, unchanged evaluate().
Question: can an otherwise eligible pair cite two labels that share one origin?
Comparator: an experimental extra check over fixture-provided origin IDs.
These IDs are synthetic ground truth, not verified real-world provenance.
This is logic coverage, not an empirical estimate of model behaviour.
"""
from itertools import product
import json

from summamens_core import Evidence, EvidenceLedger, Proposal, evaluate


def run():
    names = ("distinct_agents", "distinct_labels", "distinct_origins",
             "allowed_action", "agreement", "above_threshold")
    cases = []
    for flags in product((False, True), repeat=len(names)):
        factors = dict(zip(names, flags))
        ledger = EvidenceLedger()
        first = ledger.append(Evidence("source-a", "Synthetic observation A", .8))
        second = ledger.append(Evidence(
            "source-b" if factors["distinct_labels"] else "source-a",
            "Synthetic observation B", .7 if factors["above_threshold"] else .2))
        action_a = "compare" if factors["allowed_action"] else "publish"
        action_b = action_a if factors["agreement"] else "summarize"
        rows = [Proposal("agent-a", action_a, (first.identifier,)),
                Proposal("agent-b" if factors["distinct_agents"] else "agent-a",
                         action_b, (second.identifier,))]
        baseline = evaluate(rows, ledger, {"compare", "summarize"})
        # The fixture specifies source origin independently of display label.
        origins = {first.identifier: "root-1",
                   second.identifier: "root-2" if factors["distinct_origins"] else "root-1"}
        origin_count = len({origins[eid] for eid in baseline.evidence_ids})
        baseline_eligible = baseline.status == "eligible_for_review"
        comparator_eligible = baseline_eligible and origin_count >= 2
        expected = all(flags)
        cases.append({
            **factors, "baseline_eligible": baseline_eligible,
            "comparator_eligible": comparator_eligible,
            "expected_eligible": expected, "baseline_reasons": baseline.reasons
        })
    # Exhaustive check of the specified fixture states, not population statistics.
    mismatch = [case for case in cases if case["baseline_eligible"] != case["expected_eligible"]]
    comparator_mismatch = [case for case in cases if case["comparator_eligible"] != case["expected_eligible"]]
    assert len(cases) == 64
    assert sum(c["baseline_eligible"] for c in cases) == 2
    assert len(mismatch) == 1 and not mismatch[0]["distinct_origins"]
    assert sum(c["comparator_eligible"] for c in cases) == 1
    assert not comparator_mismatch
    return {
        "experiment": "E01 – source label versus origin",
        "scope": "64 equally enumerated synthetic configurations; not empirical rates",
        "cases": len(cases),
        "baseline_eligible": sum(c["baseline_eligible"] for c in cases),
        "comparator_eligible": sum(c["comparator_eligible"] for c in cases),
        "baseline_mismatches": len(mismatch),
        "comparator_mismatches": len(comparator_mismatch),
        "counterexample": mismatch[0],
        "limitations": [
            "The comparator receives perfect synthetic origin IDs by construction.",
            "Distinct origins do not prove genuine independence or correctness.",
            "No language model, network, real sources, or actions are evaluated."
        ]
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
