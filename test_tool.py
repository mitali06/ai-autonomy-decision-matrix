"""Checks that the interface covers every rule, name and answer the rules can produce."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

import guidance as g
from build_docs import methodology, walkthroughs
from decision_rules import CASES, QUESTIONS, all_answers, recommend

HERE = Path(__file__).parent


def test_every_result_has_explanatory_text():
    for answers in all_answers():
        r = recommend(**answers)
        assert r["architecture"] in g.ARCHITECTURES and r["oversight"] in g.OVERSIGHT
        for rule, _ in r["rules"]:
            assert all(s in g.SOURCES for s in g.EVIDENCE[rule][1])
    assert set(g.SCENARIOS) == set(CASES)


def test_download_text_works_for_every_answer_set():
    for answers in all_answers():
        assert recommend(**answers)["architecture"] in g.to_markdown(answers, "x")


def page(at):
    assert not at.exception
    return "\n".join(e.value for e in [*at.markdown, *at.info, *at.warning, *at.caption])


def test_app_shows_each_case():
    at = AppTest.from_file(str(HERE / "app.py"), default_timeout=30).run()
    for name, answers in CASES.items():
        at.selectbox[0].set_value(name).run()
        r = recommend(**answers)
        text = page(at)
        assert f"### {r['architecture']}" in text and f"Human oversight: {r['oversight']}." in text


def test_app_waits_for_answers_then_flags_conflicts():
    at = AppTest.from_file(str(HERE / "app.py"), default_timeout=30).run()
    at.selectbox[0].set_value("My own process").run()
    assert "Answer every question" in page(at)
    conflicted = next(a for a in all_answers() if recommend(**a)["conflicts"])
    for k in QUESTIONS:
        at.radio(key=k).set_value(conflicted[k])
    at.run()
    assert recommend(**conflicted)["conflicts"][0] in [w.value for w in at.warning]


def test_documents_match_the_rules():
    assert (HERE / "WALKTHROUGHS.md").read_text(encoding="utf-8") == walkthroughs(), "Run: python build_docs.py"
    assert (HERE / "METHODOLOGY.md").read_text(encoding="utf-8") == methodology(), "Run: python build_docs.py"
