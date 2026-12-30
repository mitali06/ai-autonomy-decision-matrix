"""Explanatory text shown beside a recommendation.

Nothing here decides anything. The questions, rules and cases live in decision_rules.py.
Text is keyed by the names used there, and test_tool.py fails if a name has no text.
"""
from decision_rules import QUESTIONS, flips, recommend

DISCLAIMER = (
    "This is research-informed guidance for choosing a starting point. The rules are proposed "
    "assumptions that have not been validated against real systems. A result does not certify "
    "safety, compliance, production readiness or return on investment.")

# name: (what it is, [risks to plan for])
ARCHITECTURES = {
    "Deterministic automation": (
        "Code or business rules do the work. No AI model is involved.", [
            "Inputs that change format or break an assumption can fail, or pass through wrongly.",
            "Rules need an owner who updates them when policy changes."]),
    "Fixed LLM workflow": (
        "Code sets the order of the steps, and a language model fills in the ones that need it.", [
            "The model can return a wrong answer that reads well, so validate each output.",
            "Cases that fall outside the planned steps need a route to a person."]),
    "Bounded agent": (
        "One agent chooses among approved tools, within limits on steps, cost and permissions.", [
            "The same task can succeed once and fail the next time, so test repeated attempts.",
            "Cost and delay vary by case, so cap both.",
            "Each tool the agent can use is something it can misuse, so start with read-only access."]),
    "Do not automate yet": (
        "Build a way to check results first, then answer the questions again.", [
            "Without checks, a serious error could go unnoticed.",
            "Delay has a cost too, so give the missing checks an owner and a date."]),
}

OVERSIGHT = {
    "Monitor": "Log the activity and have a person sample it.",
    "Review exceptions and a sample": "A person handles unusual, uncertain or failed cases, and spot-checks a small sample of the normal ones.",
    "Approve before action": "A person approves each result before it takes effect.",
    "Person does the work": "The process stays with a person until results can be checked.",
}

SOURCES = {
    "Anthropic": ("Anthropic, Building Effective Agents (2024)", "https://www.anthropic.com/research/building-effective-agents"),
    "AWS": ("AWS, Agentic AI Lens (2026)", "https://docs.aws.amazon.com/wellarchitected/latest/agentic-ai-lens/agentic-ai-lens.html"),
    "Lwin": ("Lwin and Kumar (2026)", "https://arxiv.org/abs/2605.09894"),
    "Nandi": ("Nandi et al. (2026)", "https://arxiv.org/html/2611.12953v1"),
    "NIST": ("NIST AI Risk Management Framework (2023)", "https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf"),
    "OpenAI": ("OpenAI, A Practical Guide to Building AI Agents", "https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/"),
    "Prucha": ("Průcha et al. (2025)", "https://arxiv.org/abs/2509.04198v1"),
    "Schulz": ("Schulz et al. (2026)", "https://arxiv.org/abs/2611.03853"),
    "Yao": ("Yao et al. (2024)", "https://arxiv.org/abs/2406.12045"),
}

# rule id: (what the evidence says and how far it goes, [source keys])
EVIDENCE = {
    "F1": ("In one laboratory portal, a script was more accurate, faster and cheaper than an agent. "
           "A small office-task study pointed the same way, but its reliability gap was not "
           "statistically significant.", ["Schulz", "Prucha"]),
    "F2": ("In one code-modernization study, fixed control used up to 3.5 times fewer tokens, but "
           "agent-style control had the higher overall success rate. Anthropic advises starting with "
           "the simplest approach that works.", ["Lwin", "Anthropic"]),
    "F3": ("Provider guidance recommends agents where the path cannot be written in advance. "
           "This is practitioner advice, not controlled evidence.", ["Anthropic", "OpenAI"]),
    "V1": ("In simulated enterprise procedures, designs that coordinated several agents used 1.4 to "
           "4.7 times the tokens of a single agent. That is indirect support, because it compares "
           "agents with agents.", ["Nandi"]),
    "G1": ("NIST says that where risk is unacceptable, development and deployment should stop until "
           "the risk can be managed. Applying that to this pair of answers is this project's judgment.", ["NIST"]),
    "G2": ("In a 2024 customer-service benchmark, a leading agent solved the same retail task in all "
           "eight attempts less than 25% of the time. That supports checking agents closely, "
           "but the rule itself is a design judgment.", ["Yao", "NIST"]),
    "G3": ("AWS advises matching oversight to an action's risk and reversibility, and NIST treats "
           "risk as dependent on context. Including costly mistakes that cannot be checked is this "
           "project's judgment.", ["AWS", "NIST"]),
    "G4": ("AWS advises matching oversight to an action's risk and reversibility. Where to draw the "
           "line for moderate risk, and adding a sample because some mistakes do not look unusual, "
           "are this project's judgment.", ["AWS"]),
}

# case name: hypothetical scenario
SCENARIOS = {
    "Loan review: reading documents": "A lender receives pay slips, bank statements and tax forms that sometimes disagree. An officer makes the credit decision.",
    "Loan review: calculating ratios": "The same lender calculates income and debt ratios from figures that have already been extracted.",
    "Requirements extraction": "A team turns long specifications into a structured list of requirements. The wording varies, but the steps do not.",
    "Support troubleshooting": "A customer reports an intermittent fault. The next useful check depends on what the last one revealed.",
    "Invoice processing: reading invoices": "Invoices arrive as PDFs and scans in different layouts. The supplier, order number and amounts must be read from each one, and unclear readings go to a person.",
    "Invoice processing: matching to orders": "The same finance team compares the extracted invoice fields with purchase orders and delivery receipts. A person reviews mismatches.",
}


def changes(answers):
    """Rows for 'what would change this result', with answers in full wording."""
    options = {label: (n, opts) for n, (label, _, opts) in enumerate(QUESTIONS.values(), 1)}
    return [{"If this answer changed": f"Q{options[label][0]} {label}",
             "To": options[label][1][key], "Start with": arch, "Human oversight": level}
            for label, key, arch, level in flips(answers)]


def to_markdown(answers, title, scenario=""):
    """One recommendation as Markdown, used for the download and WALKTHROUGHS.md."""
    r = recommend(**answers)
    what, risks = ARCHITECTURES[r["architecture"]]
    out = [f"## {title}", ""]
    if scenario:
        out += [f"**Scenario (hypothetical).** {scenario}", ""]
    out += [f"**Start with: {r['architecture']}.** {what}", "",
            f"**Human oversight: {r['oversight']}.** {OVERSIGHT[r['oversight']]}", ""]
    out += [f"**Check your answers.** {c}\n" for c in r["conflicts"]]
    out += ["| Question | Answer |", "|---|---|"]
    out += [f"| {n}. {q} | {opts[answers[k]]} |" for n, (k, (_, q, opts)) in enumerate(QUESTIONS.items(), 1)]
    out += ["", "**Why**", ""] + [f"- {i}: {reason}" for i, reason in r["rules"]]
    out += ["", "**Risks to plan for**", ""] + [f"- {x}" for x in risks]
    out += ["", "**What would change this result**", ""]
    rows = changes(answers)
    if rows:
        heads = list(rows[0])
        out += ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)]
        out += ["| " + " | ".join(row.values()) + " |" for row in rows]
    else:
        out += ["No single changed answer would alter this result."]
    return "\n".join(out) + "\n"
