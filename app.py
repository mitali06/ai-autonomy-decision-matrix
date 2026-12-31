"""Streamlit interface for the Enterprise AI Autonomy Decision Matrix.

Run with: streamlit run app.py

Five screens, chosen by st.session_state.screen: home, question, result, example and matrix.
"""
import importlib
from pathlib import Path

import streamlit as st

import decision_rules
import guidance as g
import matrix_view

# Streamlit Community Cloud can keep old copies of these files in memory after an update.
importlib.reload(decision_rules)
importlib.reload(g)
importlib.reload(matrix_view)
from decision_rules import ARCHITECTURES, CASES, QUESTIONS, recommend  # noqa: E402

st.set_page_config(page_title="AI Autonomy Decision Matrix", page_icon=":material/account_tree:")
st.html(Path(__file__).with_name("style.css"))
KEYS = list(QUESTIONS)
state = st.session_state
state.setdefault("screen", "home")
state.setdefault("answers", {})
state.setdefault("step", 0)
state.setdefault("moves", 0)


def go(screen, step=0, clear=False):
    state.screen, state.step = screen, step
    state.moves += 1
    if clear:
        state.answers = {}


def open_matrix():
    state.before_matrix = state.screen
    go("matrix")


def answer(key, option):
    """Save an answer, then open the next unanswered question, or the result."""
    state.answers = {**state.answers, key: option}
    left = [n for n, k in enumerate(KEYS) if k not in state.answers]
    if left:
        go("question", left[0])
    else:
        go("result")


def outcome_cards():
    with st.container(key="outcomes"):
        for column, name in zip(st.columns(len(ARCHITECTURES)), ARCHITECTURES):
            info = g.ARCHITECTURES[name]
            with column:
                st.markdown(f"#### {info['name']}")
                st.markdown(info["summary"])
                st.caption(f"Example: {info['example']}")
                st.caption(f"Technical name: {name}")


def about():
    with st.container(key="about"):
        st.subheader("About this tool")
        st.markdown(g.ABOUT)
        st.button("View the decision matrix", on_click=open_matrix)


def list_answers(answers, changeable=False):
    for n, key in enumerate(KEYS):
        text, _, options = g.PLAIN[key]
        st.markdown(f"**{n + 1}. {text}**  \n{options[answers[key]]}")
        if changeable:
            st.button("Change", key=f"change-{key}", type="tertiary", icon=":material/edit:",
                      on_click=go, args=("question", n))


def show_result(answers, answers_label, changeable=False):
    result = recommend(**answers)
    arch, level = result["architecture"], result["oversight"]
    info = g.ARCHITECTURES[arch]
    with st.container(key="result"):
        st.html('<span class="label">Recommended starting point</span>')
        st.header(g.sentence(result))
        with st.container(key="parts"):
            design, person = st.columns(2)
            design.markdown(f"**{info['name']}:** {info['summary']}")
            person.markdown(f"**A person's role:** {g.OVERSIGHT[level][1]}")
        st.caption(f"Technical names: {arch}; {level}")
    for conflict in result["conflicts"]:
        st.warning(conflict)

    st.markdown("#### What to watch for")
    st.markdown("\n".join(f"- {x}" for x in info["risks"]))

    with st.container(key="details"):
        with st.expander("See the reasoning"):
            for rule, reason in result["rules"]:
                st.markdown(f"**Rule {rule}.** {reason}")
                evidence, sources = g.EVIDENCE[rule]
                links = ", ".join("[{}]({})".format(*g.SOURCES[s]) for s in sources)
                st.caption(f"{evidence} Sources: {links}.")
        with st.expander("What would change this result"):
            st.markdown(g.changes_markdown(answers))
        with st.expander(answers_label):
            list_answers(answers, changeable)


def actions(answers, title, label, kind):
    with st.container(horizontal=True):
        st.button(label, type=kind, on_click=go, args=("question",), kwargs={"clear": True})
        st.download_button("Download this result", f"{g.to_markdown(answers, title)}\n{g.DISCLAIMER}\n",
                           "ai-autonomy-recommendation.md", "text/markdown", on_click="ignore")
    st.caption(g.DISCLAIMER)


def home():
    with st.container(key="intro"):
        st.title(g.HEADLINE)
        st.markdown(g.INTRO)
        with st.container(horizontal=True):
            st.button("Try my own process", type="primary", on_click=go, args=("question",), kwargs={"clear": True})
            st.button("See an example", on_click=go, args=("example",))
        st.caption(g.CREDENTIALS)
    st.subheader("Three possible starting points")
    outcome_cards()
    st.caption("If a serious mistake could go unnoticed, the tool tells you not to automate yet.")
    about()


def question():
    n, key = state.step, KEYS[state.step]
    text, example, options = g.PLAIN[key]
    with st.container(key="band"):
        st.html('<div class="steps">' + "".join(f'<i class="{"done" if i < n else ""}"></i>' for i in range(len(KEYS)))
                + "</div>")
        st.markdown(f"Question {n + 1} of {len(KEYS)}")
        st.header(text)
        st.caption(f"For example: {example}")
        with st.container(key="answers"):
            for option, label in options.items():
                chosen = state.answers.get(key) == option
                st.button(label, key=f"{key}-{option}", width="stretch", on_click=answer, args=(key, option),
                          icon=":material/check:" if chosen else None)
        back = ("question", n - 1) if n else ("home",)
        st.button("Back", type="tertiary", icon=":material/arrow_back:", on_click=go, args=back)
    if n == 0:
        st.caption("Think of one process. If its parts are very different, answer for one part at a time.")


def result():
    show_result(state.answers, "Review or change my answers", changeable=True)
    actions(state.answers, "My process", "Start again", "secondary")
    about()


def example():
    st.header("See an example")
    name = st.pills("Choose a made-up business process", list(CASES), required=True, key="example",
                    default=state.get("last_example", list(CASES)[0]))
    state.last_example = name
    st.markdown(g.SCENARIOS[name])
    show_result(CASES[name], "The answers behind this result")
    actions(CASES[name], name, "Try my own process", "primary")
    about()


def matrix():
    if state.before_matrix != "home":
        st.button("Back to the result", type="tertiary", icon=":material/arrow_back:",
                  on_click=go, args=(state.before_matrix,))
    st.header("The decision matrix")
    st.markdown(g.MATRIX_INTRO)
    st.html(matrix_view.matrix_html())
    st.markdown("#### What the rule codes mean")
    st.html(matrix_view.rules_key_html())
    st.caption(g.RULE_GROUPS)
    st.markdown("#### What the evidence tags mean")
    st.html(matrix_view.evidence_key_html())
    st.caption(g.EVIDENCE_NOTE)
    st.subheader("How much human control?")
    with st.container(key="control"):
        for column, (mistakes, control) in zip(st.columns(len(g.CONTROL)), g.CONTROL):
            column.markdown(f"**{mistakes}**")
            column.markdown(control)
    st.caption(g.CONTROL_NOTE)
    st.button("Try my own process", type="primary", on_click=go, args=("question",), kwargs={"clear": True})


if state.screen != "home":
    st.button("Home", type="tertiary", icon=":material/home:", on_click=go, args=("home",))
{"home": home, "question": question, "result": result, "example": example,
 "matrix": matrix}[state.screen]()
if state.moves:
    # Open each new screen at the top. The changing number makes the script run once per move.
    st.html(f"<script>/* {state.moves} */ document.querySelector('[data-testid=stMain]').scrollTo(0, 0)</script>",
            unsafe_allow_javascript=True)
