"""Logical checks over every possible set of answers. They show consistency, not validity."""
from collections import Counter
from decision_rules import *

ALL = [(a, recommend(**a)) for a in all_answers()]
RANK = {STOP: -1, **{n: i for i, n in enumerate(ARCHITECTURES)}}
OV = {**{n: i for i, n in enumerate(OVERSIGHT)}, "Person does the work": 3}


def test_every_combination_has_an_answer():
    assert len(ALL) == 972

def test_high_consequence_never_runs_without_approval():
    assert all(OV[r["oversight"]] >= 2 for a, r in ALL if a["consequence"] == "high" or a["oversight"] == "required")

def test_costly_mistakes_that_cannot_be_checked_need_a_person_every_time():
    assert all(OV[r["oversight"]] >= 2 for a, r in ALL if a["consequence"] != "low" and a["checkable"] == "no")

def test_agent_needs_open_path_runtime_choice_budget_and_checks():
    for a, r in ALL:
        want = a["path"] == "open" and a["runtime_choice"] == "yes" and a["budget"] != "tight" and a["checkable"] == "yes"
        assert (r["architecture"] == "Bounded agent") == want

def test_more_risk_never_adds_autonomy_or_removes_oversight():
    for a, r in ALL:
        for k in ("consequence", "oversight", "checkable"):
            opts = list(QUESTIONS[k][2])
            for worse in opts[opts.index(a[k]) + 1:]:
                w = recommend(**{**a, k: worse})
                assert RANK[w["architecture"]] <= RANK[r["architecture"]]
                assert OV[w["oversight"]] >= OV[r["oversight"]]

def test_cases():
    got = {n: (recommend(**a)["architecture"], recommend(**a)["oversight"]) for n, a in CASES.items()}
    assert got == {
        "Loan review: reading documents": ("Fixed LLM workflow", "Approve before action"),
        "Loan review: calculating ratios": ("Deterministic automation", "Approve before action"),
        "Requirements extraction": ("Fixed LLM workflow", "Review exceptions and a sample"),
        "Support troubleshooting": ("Bounded agent", "Review exceptions and a sample"),
        "Invoice processing: reading invoices": ("Fixed LLM workflow", "Review exceptions and a sample"),
        "Invoice processing: matching to orders": ("Deterministic automation", "Review exceptions and a sample")}

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("pass", n)
    print(Counter(r["architecture"] for _, r in ALL))
    print("with conflicts:", sum(bool(r["conflicts"]) for _, r in ALL))
