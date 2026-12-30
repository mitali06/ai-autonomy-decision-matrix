"""Enterprise AI Autonomy Decision Matrix: executable rules.

Recommends a STARTING architecture and a separate human-oversight level.
Every rule is a proposed design assumption, not an empirically validated threshold.
No dependencies. `recommend()` is the only function a user interface needs.
"""
from itertools import product

# Each question: (label, question text, {answer key: answer text}). Answers run low to high.
QUESTIONS = {
    "path": ("Workflow variability", "Can the steps be written down in advance?", {
        "fixed": "Yes, the same steps every time",
        "branches": "Mostly, with known branches",
        "open": "No, the next step depends on what the last one finds"}),
    "runtime_choice": ("Dynamic planning", "Must the system itself choose tools or actions while it runs?", {
        "no": "No, code or a person can choose",
        "yes": "Yes, based on intermediate results"}),
    "data": ("Data ambiguity", "What does the input look like?", {
        "structured": "Structured fields that rules can process",
        "unstructured": "Free text or documents with a consistent meaning",
        "ambiguous": "Incomplete or contradictory"}),
    "consequence": ("Error consequences", "What happens if the output or action is wrong?", {
        "low": "Cheap to notice and undo",
        "moderate": "Costs money or trust, but recoverable",
        "high": "Affects rights, safety, legal duties or large sums, or cannot be undone"}),
    "budget": ("Cost and latency", "How much extra cost and delay can each case absorb?", {
        "tight": "Almost none",
        "moderate": "Some, if results improve",
        "flexible": "A lot, because each case is valuable"}),
    "oversight": ("Human oversight", "Do law, policy or contract require a person's review?", {
        "none": "No requirement",
        "exceptions": "Unusual cases must be reviewed",
        "required": "A person must authorize the outcome"}),
    "checkable": ("Verifiability", "Can outputs be checked, and actions logged and limited?", {
        "yes": "Yes", "no": "Not yet"}),
}

ARCHITECTURES = ["Deterministic automation", "Fixed LLM workflow", "Bounded agent"]
STOP = "Do not automate yet"
OVERSIGHT = ["Monitor", "Review exceptions and a sample", "Approve before action"]


def recommend(**a):
    """Return architecture, oversight, rules fired (id, reason) and answer conflicts."""
    for k, (_, _, options) in QUESTIONS.items():
        if a.get(k) not in options:
            raise ValueError(f"{k} must be one of {list(options)}")
    fired, conflicts = [], []

    # Step 1. Task fit: the least complex architecture that suits the task.
    if a["path"] == "open" and a["runtime_choice"] == "yes":
        arch = 2
        fired.append(("F3", "The path is open-ended and the system must choose its own actions."))
    elif a["data"] == "structured" and a["path"] != "open" and a["runtime_choice"] == "no":
        arch = 0
        fired.append(("F1", "Known steps on structured data can be written as ordinary code."))
    else:
        arch = 1
        fired.append(("F2", "The input or a step needs a model, but the control flow can stay in code. "
                            "Test an agent only if this version falls measurably short."))

    # Step 2. Value: an agent must be affordable per case.
    if arch == 2 and a["budget"] == "tight":
        arch = 1
        fired.append(("V1", "The budget cannot absorb an agent's extra cost and delay; "
                            "use a fixed workflow and pass unresolved cases to a person."))

    # Step 3. Risk gates: these only restrict. No other answer can offset them.
    if a["checkable"] == "no" and a["consequence"] == "high":
        fired.append(("G1", "High-consequence results that cannot be checked should not be automated yet."))
        return _result(STOP, "Person does the work", fired, _conflicts(a))
    if a["checkable"] == "no" and arch == 2:
        arch = 1
        fired.append(("G2", "An agent whose actions cannot be checked, logged and limited is not bounded."))
    costly_unchecked = a["consequence"] == "moderate" and a["checkable"] == "no"
    if a["consequence"] == "high" or a["oversight"] == "required" or costly_unchecked:
        level = 2
        fired.append(("G3", "High consequence, a mandate, or costly mistakes that cannot be checked mean "
                            "a person approves before anything takes effect."))
    elif a["consequence"] == "moderate" or a["oversight"] == "exceptions" or a["checkable"] == "no":
        level = 1
        fired.append(("G4", "Moderate consequence, a review policy or weak checks mean a person reviews "
                            "exceptions and spot-checks a small sample of normal cases."))
    else:
        level = 0
    return _result(ARCHITECTURES[arch], OVERSIGHT[level], fired, _conflicts(a))


def _conflicts(a):
    out = []
    if a["path"] == "fixed" and a["runtime_choice"] == "yes":
        out.append("Steps are fixed, yet the system must choose actions. Recheck questions 1 and 2.")
    if a["path"] == "open" and a["runtime_choice"] == "no":
        out.append("Steps are unknown, yet the system need not choose. Recheck questions 1 and 2.")
    return out


def _result(architecture, oversight, fired, conflicts):
    return {"architecture": architecture, "oversight": oversight, "rules": fired, "conflicts": conflicts}


def all_answers():
    keys = list(QUESTIONS)
    for combo in product(*(QUESTIONS[k][2] for k in keys)):
        yield dict(zip(keys, combo))


def flips(answers):
    """Every single-answer change that alters the recommendation."""
    base = recommend(**answers)
    out = []
    for k, (label, _, options) in QUESTIONS.items():
        for o in options:
            if o != answers[k]:
                r = recommend(**{**answers, k: o})
                if (r["architecture"], r["oversight"]) != (base["architecture"], base["oversight"]):
                    out.append((label, o, r["architecture"], r["oversight"]))
    return out


def _case(path, runtime_choice, data, consequence, budget, oversight, checkable):
    return dict(path=path, runtime_choice=runtime_choice, data=data, consequence=consequence,
                budget=budget, oversight=oversight, checkable=checkable)


# Hypothetical worked examples used in the paper. A process is scored part by part.
CASES = {
    "Loan review: reading documents": _case("branches", "no", "ambiguous", "high", "moderate", "required", "yes"),
    "Loan review: calculating ratios": _case("fixed", "no", "structured", "high", "moderate", "required", "yes"),
    "Requirements extraction": _case("branches", "no", "unstructured", "moderate", "moderate", "exceptions", "yes"),
    "Support troubleshooting": _case("open", "yes", "ambiguous", "moderate", "moderate", "exceptions", "yes"),
    "Invoice processing: reading invoices": _case("fixed", "no", "unstructured", "moderate", "tight", "exceptions", "yes"),
    "Invoice processing: matching to orders": _case("fixed", "no", "structured", "moderate", "tight", "exceptions", "yes"),
}

if __name__ == "__main__":
    for name, ans in CASES.items():
        r = recommend(**ans)
        print(f"\n{name}: {r['architecture']} + {r['oversight']}  {[i for i, _ in r['rules']]}")
        for f in flips(ans):
            print("   if", *f, sep=" | ")
