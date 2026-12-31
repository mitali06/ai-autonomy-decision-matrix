"""Streamlit interface for the Enterprise AI Autonomy Decision Matrix.

Run with: streamlit run app.py

Four screens, chosen by st.session_state.screen: home, question, result and example.
"""
import importlib

import streamlit as st

import decision_rules
import guidance as g

# Streamlit Community Cloud can keep old copies of these files in memory after an update.
importlib.reload(decision_rules)
importlib.reload(g)
from decision_rules import ARCHITECTURES, CASES, QUESTIONS, recommend  # noqa: E402

st.set_page_config(page_title="AI Autonomy Decision Matrix", page_icon=":material/account_tree:")
KEYS = list(QUESTIONS)
state = st.session_state
state.setdefault("screen", "home")
state.setdefault("answers", {})
state.setdefault("step", 0)


def go(screen, step=0, clear=False):
    state.screen, state.step = screen, step
    if clear:
        state.answers = {}


def answer(key, option):
    """Save an answer, then open the next unanswered question, or the result."""
    state.answers = {**state.answers, key: option}
    left = [n for n, k in enumerate(KEYS) if k not in state.answers]
    if left:
        go("question", left[0])
    else:
        go("result")


def outcome_cards():
    for column, name in zip(st.columns(len(ARCHITECTURES)), ARCHITECTURES):
        info = g.ARCHITECTURES[name]
        with column.container(border=True, height="stretch"):
            st.markdown(f"**{info['name']}**")
            st.markdown(info["summary"])
            st.caption(f"Example: {info['example']}")
            st.caption(f"Technical name: {name}")


def about():
    st.subheader("About")
    st.markdown("Mitali Kasurde created this tool to help teams decide how much AI a process needs before they "
                "build anything. It applies fixed, published rules. No AI model reads your answers.")
    with st.container(horizontal=True):
        if g.LINKEDIN_URL:
            st.link_button("Mitali on LinkedIn", g.LINKEDIN_URL)
        st.link_button("See the code", g.CODE_URL)
        st.link_button("How the rules work", f"{g.CODE_URL}/blob/main/METHODOLOGY.md")


def show_result(answers):
    result = recommend(**answers)
    arch, level = result["architecture"], result["oversight"]
    info = g.ARCHITECTURES[arch]
    with st.container(border=True):
        st.caption("Recommended starting point")
        st.markdown(f"### {g.sentence(result)}")
        st.markdown(f"**{info['name']}:** {info['summary']}")
        st.markdown(f"**A person's role:** {g.OVERSIGHT[level][1]}")
        st.caption(f"Technical names: {arch}; {level}")
    for conflict in result["conflicts"]:
        st.warning(conflict)

    st.markdown("#### What to watch for")
    st.markdown("\n".join(f"- {x}" for x in info["risks"]))

    with st.expander("See the reasoning"):
        for rule, reason in result["rules"]:
            st.markdown(f"**Rule {rule}.** {reason}")
            evidence, sources = g.EVIDENCE[rule]
            links = ", ".join("[{}]({})".format(*g.SOURCES[s]) for s in sources)
            st.caption(f"{evidence} Sources: {links}.")
    with st.expander("What would change this result"):
        st.markdown(g.changes_markdown(answers))


def actions(answers, title, label, kind):
    with st.container(horizontal=True):
        st.button(label, type=kind, on_click=go, args=("question",), kwargs={"clear": True})
        st.download_button("Download this result", f"{g.to_markdown(answers, title)}\n{g.DISCLAIMER}\n",
                           "ai-autonomy-recommendation.md", "text/markdown", on_click="ignore")
    st.caption(g.DISCLAIMER)


def home():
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
    st.progress(n / len(KEYS), f"Question {n + 1} of {len(KEYS)}")
    st.header(text)
    st.caption(f"For example: {example}")
    for option, label in options.items():
        chosen = state.answers.get(key) == option
        st.button(label, key=f"{key}-{option}", width="stretch", on_click=answer, args=(key, option),
                  icon=":material/check:" if chosen else None)
    if n == 0:
        st.button("Back", type="tertiary", icon=":material/arrow_back:", on_click=go, args=("home",))
        st.caption("Think of one process. If its parts are very different, answer for one part at a time.")
    else:
        st.button("Back", type="tertiary", icon=":material/arrow_back:", on_click=go, args=("question", n - 1))


def result():
    show_result(state.answers)
    with st.expander("Review or change my answers"):
        for n, key in enumerate(KEYS):
            text, _, options = g.PLAIN[key]
            st.markdown(f"**{n + 1}. {text}**  \n{options[state.answers[key]]}")
            st.button("Change", key=f"change-{key}", type="tertiary", icon=":material/edit:", on_click=go, args=("question", n))
    actions(state.answers, "My process", "Start again", "secondary")
    about()


def example():
    st.header("See an example")
    name = st.pills("Choose a made-up business process", list(CASES), default=list(CASES)[0], required=True, key="example")
    st.markdown(g.SCENARIOS[name])
    show_result(CASES[name])
    with st.expander("The answers behind this result"):
        for n, key in enumerate(KEYS, 1):
            text, _, options = g.PLAIN[key]
            st.markdown(f"**{n}. {text}**  \n{options[CASES[name][key]]}")
    actions(CASES[name], name, "Try my own process", "primary")
    about()


if state.screen != "home":
    st.button("Home", type="tertiary", icon=":material/home:", on_click=go, args=("home",))
{"home": home, "question": question, "result": result, "example": example}[state.screen]()
