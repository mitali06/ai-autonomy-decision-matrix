"""Checks that the interface covers every rule, name and answer the rules can produce."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

import guidance as g
from build_docs import methodology, walkthroughs
from matrix_view import matrix_html
from decision_rules import ARCHITECTURES, CASES, QUESTIONS, all_answers, recommend

HERE = Path(__file__).parent


def test_every_result_has_explanatory_text():
    for answers in all_answers():
        r = recommend(**answers)
        assert g.sentence(r).endswith(".")
        for rule, _ in r["rules"]:
            assert all(s in g.SOURCES for s in g.EVIDENCE[rule][1])
    assert set(g.SCENARIOS) == set(CASES)


def test_plain_questions_match_the_rules():
    assert list(g.PLAIN) == list(QUESTIONS)
    for key, (_, _, options) in g.PLAIN.items():
        assert list(options) == list(QUESTIONS[key][2])


def test_headline_counts_are_true():
    rules = {rule for a in all_answers() for rule, _ in recommend(**a)["rules"]}
    assert g.CREDENTIALS.startswith(f"{len(QUESTIONS)} questions · {len(rules)} decision rules")


def test_download_text_works_for_every_answer_set():
    for answers in all_answers():
        assert recommend(**answers)["architecture"] in g.to_markdown(answers, "x")


def page(at):
    assert not at.exception and not at.code
    return "\n".join(e.value for e in [*at.title, *at.header, *at.markdown, *at.warning, *at.caption])


def click(at, label):
    next(b for b in at.button if b.label == label).click()
    return at.run()


def start():
    return AppTest.from_file(str(HERE / "app.py"), default_timeout=30).run()


def test_home_shows_the_headline_and_every_outcome():
    text = page(start())
    assert g.HEADLINE in text and g.CREDENTIALS in text
    assert "Simple automation" in text and "AI in fixed steps" in text and "AI agent with limits" in text


def test_every_example_gives_the_result_the_rules_give():
    at = click(start(), "See an example")
    for name, answers in CASES.items():
        at.button_group(key="example").set_value(name).run()
        r = recommend(**answers)
        text = page(at)
        assert f"### {g.sentence(r)}" in text and f"Technical names: {r['architecture']}; {r['oversight']}" in text


def test_answering_questions_reaches_the_right_result():
    conflicted = next(a for a in all_answers() if recommend(**a)["conflicts"])
    for answers in [*CASES.values(), conflicted]:
        at = click(start(), "Try my own process")
        for key in QUESTIONS:
            assert g.PLAIN[key][0] in page(at)
            at.button(key=f"{key}-{answers[key]}").click().run()
        r = recommend(**answers)
        assert f"### {g.sentence(r)}" in page(at)
        assert [w.value for w in at.warning] == r["conflicts"]


def test_changing_one_answer_returns_to_the_result():
    answers = CASES["Support troubleshooting"]
    at = click(start(), "Try my own process")
    for key in QUESTIONS:
        at.button(key=f"{key}-{answers[key]}").click().run()
    at.button(key="change-budget").click().run()
    at.button(key="budget-tight").click().run()
    assert f"### {g.sentence(recommend(**{**answers, 'budget': 'tight'}))}" in page(at)


def test_documents_match_the_rules():
    assert (HERE / "WALKTHROUGHS.md").read_text(encoding="utf-8") == walkthroughs(), "Run: python build_docs.py"
    assert (HERE / "METHODOLOGY.md").read_text(encoding="utf-8") == methodology(), "Run: python build_docs.py"


def test_matrix_page_matches_the_rules():
    """Each claim in the summary table and the control cards, checked over every answer set."""
    results = [(a, recommend(**a)) for a in all_answers()]
    names = list(ARCHITECTURES)
    simple, fixed, agent = ([a for a, r in results if r["architecture"] == n] for n in names)
    stop = "Do not automate yet"
    assert [recommend(**CASES[case])["architecture"] for _, case in g.MATRIX_EXAMPLES] == names

    def seen(group, key):
        return {a[key] for a in group}

    everything = {key: set(options) for key, (_, _, options) in QUESTIONS.items()}
    assert seen(simple, "path") == {"fixed", "branches"} and seen(agent, "path") == {"open"}
    assert seen(simple, "runtime_choice") == {"no"} and seen(agent, "runtime_choice") == {"yes"}
    assert seen(simple, "data") == {"structured"}
    assert seen(fixed, "data") == seen(agent, "data") == everything["data"]
    assert seen(simple, "budget") == seen(fixed, "budget") == everything["budget"]
    assert seen(agent, "budget") == {"moderate", "flexible"}
    assert seen(simple, "checkable") == seen(fixed, "checkable") == {"yes", "no"} and seen(agent, "checkable") == {"yes"}
    for a, r in results:
        if a["checkable"] == "no":
            assert (r["architecture"] == stop) == (a["consequence"] == "high")
            assert r["oversight"] != "Monitor"

    def control(consequence, checkable):
        return {r["architecture"] if r["architecture"] == stop else r["oversight"] for a, r in results
                if a["consequence"] == consequence and a["checkable"] == checkable
                and (consequence == "high" or a["oversight"] == "none")}

    assert control("low", "yes") == {"Monitor"}
    assert control("moderate", "yes") == {"Review exceptions and a sample"}
    assert control("high", "yes") == {"Approve before action"}
    assert control("high", "no") == {stop}


def test_matrix_rules_and_sources_are_real():
    fired = {tuple(a.values()): {rule for rule, _ in recommend(**a)["rules"]} for a in all_answers()}
    assert set(g.RULE_KEY) == set().union(*fired.values())
    assert [row["key"] for row in g.MATRIX] == ["path", "runtime_choice", "data", "budget", "checkable", "consequence", "oversight"]
    for row in g.MATRIX:
        assert sum(span for _, span in row["cells"]) == len(ARCHITECTURES)
        assert set(row.get("indirect", {})) <= set(row["types"])
        assert set(row["types"]) <= set(g.EVIDENCE_KEY) and set(row["sources"]) <= set(g.SOURCES)
        # Changing only this answer must switch each listed rule on or off somewhere.
        switched = set()
        for a in all_answers():
            for option in QUESTIONS[row["key"]][2]:
                switched |= fired[tuple(a.values())] ^ fired[tuple({**a, row["key"]: option}.values())]
        assert set(row["rules"]) <= switched


def test_matrix_opens_and_returns_to_the_same_example():
    at = click(start(), "See an example")
    name = "Support troubleshooting"
    at.button_group(key="example").set_value(name).run()
    click(at, "View the decision matrix")
    assert g.MATRIX_INTRO in page(at) and g.CONTROL_NOTE in page(at)
    html = matrix_html()
    assert all(row["criterion"] in html for row in g.MATRIX)
    click(at, "Back to the result")
    assert g.sentence(recommend(**CASES[name])) in page(at)
