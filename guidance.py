"""All the wording the app shows around a recommendation.

Nothing here decides anything. The questions, rules and cases live in decision_rules.py.
Text is keyed by the names used there, and test_tool.py fails if a name has no text.
"""
from decision_rules import QUESTIONS, recommend

HEADLINE = "A research-backed framework for choosing the right level of AI autonomy."
INTRO = (
    "I compared published studies with expert guidance on cost, reliability, risk and human oversight. "
    "Answer 7 questions about a business process to see which approach fits, and why.")
CREDENTIALS = (
    "7 questions · 8 decision rules · Informed by published research and guidance from Anthropic, "
    "OpenAI, AWS and NIST · Created by Mitali Kasurde")

ABOUT = (
    "AI agents can take on messy, open-ended work, but they also add cost, delay and risk. Use this tool "
    "before you build, to find the simplest approach that fits a business process and decide where a "
    "person should stay in control.")

# The matrix page. Cells summarize decision_rules.py and test_tool.py checks them against it.
# The evidence follows Table 2 of the research paper.
# A cell is (text, how many designs it covers). Columns follow ARCHITECTURES in decision_rules.py.
MATRIX = [
    {"criterion": "Workflow variability", "key": "path",
     "cells": [("Known steps", 1), ("Steps can be set in code", 1), ("Open-ended", 1)],
     "rules": ["F1", "F2", "F3"], "types": ["Studies", "Guidance"],
     "sources": ["Schulz", "Prucha", "Lwin", "Anthropic", "Google"]},
    {"criterion": "Dynamic planning", "key": "runtime_choice",
     "cells": [("Not needed", 1), ("Kept in code", 1), ("Required", 1)],
     "rules": ["F1", "F2", "F3"], "types": ["Studies", "Guidance"],
     "indirect": {"Studies": "partly indirect"}, "sources": ["Kim", "Lwin", "Anthropic", "OpenAI"]},
    {"criterion": "Data ambiguity", "key": "data",
     "cells": [("Structured", 1), ("Any, usually text or contradictory", 1), ("Any", 1)],
     "rules": ["F1", "F2"], "types": ["Guidance"], "indirect": {"Guidance": "partly indirect"},
     "sources": ["OpenAI", "Google", "AWS economics"]},
    {"criterion": "Cost and latency", "key": "budget",
     "cells": [("Any budget", 1), ("Any budget", 1), ("Not a tight budget", 1)],
     "rules": ["V1"], "types": ["Studies", "Model"], "sources": ["Nandi", "Fu", "Schulz", "Yang"]},
    {"criterion": "Verifiability", "key": "checkable",
     "cells": [("If results can't be checked: add review, or stop when errors are serious", 2),
               ("Must be checkable", 1)],
     "rules": ["G1", "G2", "G3", "G4"], "types": ["Studies", "Framework"],
     "indirect": {"Studies": "indirect"},
     "sources": ["Gao", "Lwin", "Yao", "NIST"]},
    {"criterion": "Error consequences", "key": "consequence",
     "cells": [("Sets the level of human oversight for every design, and stops automation when "
                "serious errors can't be checked", 3)],
     "rules": ["G1", "G3", "G4"], "types": ["Framework", "Guidance"],
     "sources": ["NIST", "AWS", "AWS economics"]},
    {"criterion": "Required review", "key": "oversight",
     "cells": [("Law, policy or contract can raise the level of human oversight", 3)],
     "rules": ["G3", "G4"], "types": ["Framework", "Guidance", "Regulation"],
     "sources": ["NIST", "AWS", "Regulation B"]},
]
# One hypothetical case per design: (text, name in decision_rules.CASES).
MATRIX_EXAMPLES = [
    ("Matching invoices to orders", "Invoice processing: matching to orders"),
    ("Reading scanned invoices", "Invoice processing: reading invoices"),
    ("Troubleshooting a customer's fault", "Support troubleshooting"),
]
MATRIX_INTRO = "Seven criteria, the rules each one drives and the evidence behind it. Every source links to the original."
RULE_KEY = {
    "F1": "Known steps, structured data and no runtime choice: deterministic automation.",
    "F2": "Anything between F1 and F3: fixed LLM workflow.",
    "F3": "Open-ended path and AI must choose its actions: bounded agent.",
    "V1": "Tight budget: an agent steps down to a fixed LLM workflow.",
    "G1": "Serious errors that can't be checked: don't automate yet.",
    "G2": "Actions can't be checked: an agent steps down to a fixed LLM workflow.",
    "G3": "Serious errors, a mandate, or costly errors that can't be checked: a person approves everything.",
    "G4": "Other costly errors, a review policy or weak checks: a person reviews exceptions and a sample.",
}
RULE_GROUPS = "F rules judge task fit, V1 judges value for money, and G rules are risk gates that can only restrict."
EVIDENCE_KEY = {
    "Studies": "Experiments that compared designs or measured reliability. Some compare agents only with other agents, so they are indirect support.",
    "Model": "A mathematical model, not field measurements.",
    "Guidance": "Advice from AI and cloud providers, based on practice.",
    "Framework": "The NIST AI Risk Management Framework.",
    "Regulation": "US rules on explaining credit decisions, as one example of a legal duty.",
}
EVIDENCE_NOTE = "Indirect means the source covers a related point, not this exact one. The sources informed the criteria. They don't prove the rules, which haven't been tested on real systems."

CONTROL = [
    ("Cheap mistakes", "Monitor the results"),
    ("Costly mistakes", "A person reviews unusual cases and a sample"),
    ("Serious mistakes", "A person approves everything"),
    ("Serious and can't be checked", "Don't automate yet"),
]
CONTROL_NOTE = "The first two assume results can be checked and no policy requires more review."

DISCLAIMER = (
    "This is research-informed guidance for choosing a starting point. The rules are proposed "
    "assumptions that have not been validated against real systems. A result does not certify "
    "safety, compliance, production readiness or return on investment.")

# Name in the rules: plain name, one-line summary, example, how the result sentence starts, risks.
ARCHITECTURES = {
    "Deterministic automation": {
        "name": "Simple automation",
        "summary": "Code follows set rules, with no AI.",
        "example": "Matching invoice amounts to purchase orders.",
        "start": "Start with simple automation",
        "risks": [
            "Inputs that change format or break an assumption can fail, or pass through wrongly.",
            "Rules need an owner who updates them when policy changes."]},
    "Fixed LLM workflow": {
        "name": "AI in fixed steps",
        "summary": "AI reads or writes, but the order of the steps is set in advance.",
        "example": "Pulling key details out of contracts.",
        "start": "Start with AI in fixed steps",
        "risks": [
            "AI can return a wrong answer that reads well, so check each output.",
            "Cases that fall outside the planned steps need a route to a person."]},
    "Bounded agent": {
        "name": "AI agent with limits",
        "summary": "AI decides what to do next, within boundaries you set.",
        "example": "Tracking down the cause of an unusual fault.",
        "start": "Start with an AI agent that has clear limits",
        "risks": [
            "The same task can succeed once and fail the next time, so test repeated attempts.",
            "Cost and delay vary by case, so cap both.",
            "Each tool the agent can use is something it can misuse, so start with read-only access."]},
    "Do not automate yet": {
        "name": "Don't automate yet",
        "summary": "Build a way to check results first, then answer the questions again.",
        "example": "",
        "start": "Don't automate this yet",
        "risks": [
            "Without checks, a serious error could go unnoticed.",
            "Delay has a cost too, so give the missing checks an owner and a date."]},
}

# Name in the rules: how the result sentence ends, what it means in practice.
OVERSIGHT = {
    "Monitor": ("and have a person look over a sample of the results",
                "Log what the system does, and have a person check a sample of it."),
    "Review exceptions and a sample": (
        "and have a person review unusual cases",
        "A person handles unusual, uncertain or failed cases, and spot-checks a small sample of the normal ones."),
    "Approve before action": ("and have a person approve every result",
                              "A person approves each result before it takes effect."),
    "Person does the work": ("and keep a person doing the work",
                             "The process stays with a person until results can be checked."),
}

# Plain wording used in the app: question, example, {answer key: answer}.
# The formal wording is in decision_rules.py. Both must mean the same thing.
PLAIN = {
    "path": ("Could you write down the steps in advance?",
             "Matching an invoice to an order takes the same steps every time. Investigating a fault doesn't.", {
                 "fixed": "Yes, the same steps every time",
                 "branches": "Mostly, with a few known variations",
                 "open": "No, each step depends on what the last one finds"}),
    "runtime_choice": ("Does the system need to decide for itself what to do next?",
                       "A support assistant that chooses whether to check the logs or the account settings is deciding for itself.", {
                           "no": "No, code or a person can decide",
                           "yes": "Yes, based on what it finds along the way"}),
    "data": ("What kind of information goes in?",
             "An order table is organized. A contract is text. Pay slips and bank statements that disagree are contradictory.", {
                 "structured": "Organized fields, like a spreadsheet",
                 "unstructured": "Text or documents with a consistent meaning",
                 "ambiguous": "Information that is incomplete or contradictory"}),
    "consequence": ("What happens if the result is wrong?",
                    "A wrong label on a document is easy to fix. A wrong loan decision can harm someone.", {
                        "low": "It's cheap to notice and undo",
                        "moderate": "It costs money or trust, but we can recover",
                        "high": "It affects rights, safety, legal duties or large sums, or can't be undone"}),
    "budget": ("How much extra time and money can you spend on each case?",
               "Routine invoices leave little room. A complex support case may be worth a longer wait.", {
                   "tight": "Almost none",
                   "moderate": "Some, if results improve",
                   "flexible": "A lot, because each case is valuable"}),
    "oversight": ("Do laws, policies or contracts require a person's review?",
                  "A company policy might say that a manager must sign off every refund.", {
                      "none": "No",
                      "exceptions": "Yes, for unusual cases",
                      "required": "Yes, a person must authorize the outcome"}),
    "checkable": ("Can you check the results, and log and limit what the system does?",
                  "You might compare extracted figures with the original document and keep a record of every action.", {
                      "yes": "Yes",
                      "no": "Not yet"}),
}

SOURCES = {
    "AWS economics": ("AWS, Understanding Agentic AI Economics", "https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-economics/understanding.html"),
    "Fu": ("Fu et al. (2026)", "https://arxiv.org/html/2606.05670v2"),
    "Gao": ("Gao et al. (2025)", "https://arxiv.org/html/2505.18286v1"),
    "Google": ("Google Cloud, Choose a Design Pattern for Your Agentic AI System (2026)", "https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system"),
    "Kim": ("Kim et al. (2026)", "https://arxiv.org/abs/2512.08296"),
    "Regulation B": ("Equal Credit Opportunity Act, Regulation B, 12 C.F.R. 1002.9", "https://www.law.cornell.edu/cfr/text/12/1002.9"),
    "Yang": ("Yang and Zhu (2026)", "https://arxiv.org/html/2605.23929v1"),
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

# Short source names for the matrix. Sources not listed here use their key.
SHORT = {
    "AWS": "AWS Agentic AI Lens", "AWS economics": "AWS Agentic AI Economics", "Fu": "Fu 2026", "Gao": "Gao 2025",
    "Google": "Google Cloud", "Kim": "Kim 2026", "Lwin": "Lwin & Kumar 2026", "Nandi": "Nandi 2026",
    "Prucha": "Průcha 2025", "Regulation B": "US Regulation B", "Schulz": "Schulz 2026",
    "Yang": "Yang & Zhu 2026", "Yao": "Yao 2024",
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


def sentence(result):
    """The whole recommendation in one plain sentence."""
    return f"{ARCHITECTURES[result['architecture']]['start']}, {OVERSIGHT[result['oversight']][0]}."


def changes(answers):
    """Every single changed answer that alters the result: (number, question, new answer, new sentence)."""
    base, out = sentence(recommend(**answers)), []
    for n, key in enumerate(QUESTIONS, 1):
        question, _, options = PLAIN[key]
        for option, text in options.items():
            new = sentence(recommend(**{**answers, key: option}))
            if new != base:
                out.append((n, question, text, new))
    return out


def changes_markdown(answers):
    """The same changes as a list, grouped by question."""
    lines, last = [], None
    for n, question, text, new in changes(answers):
        if n != last:
            lines += ["", f"**{n}. {question}**", ""]
            last = n
        lines.append(f"- If the answer were \u201c{text}\u201d: {new}")
    return "\n".join(lines).strip() or "No single changed answer would alter this result."


def to_markdown(answers, title, scenario=""):
    """One recommendation as Markdown, used for the download and WALKTHROUGHS.md."""
    r = recommend(**answers)
    arch = ARCHITECTURES[r["architecture"]]
    out = [f"## {title}", ""]
    if scenario:
        out += [f"**Scenario (hypothetical).** {scenario}", ""]
    out += [f"**{sentence(r)}**", "",
            f"- **{arch['name']}** (technical name: {r['architecture']}). {arch['summary']}",
            f"- **Human oversight** ({r['oversight']}). {OVERSIGHT[r['oversight']][1]}", ""]
    out += [f"**Check your answers.** {c}\n" for c in r["conflicts"]]
    out += ["| Question | Answer |", "|---|---|"]
    out += [f"| {n}. {PLAIN[k][0]} | {PLAIN[k][2][answers[k]]} |" for n, k in enumerate(QUESTIONS, 1)]
    out += ["", "### Why", ""] + [f"- {i}: {reason}" for i, reason in r["rules"]]
    out += ["", "### What to watch for", ""] + [f"- {x}" for x in arch["risks"]]
    out += ["", "### What would change this result", "", changes_markdown(answers)]
    return "\n".join(out) + "\n"
