"""Streamlit interface for the Enterprise AI Autonomy Decision Matrix.

Run with: streamlit run app.py
"""
import streamlit as st

import guidance as g
from decision_rules import ARCHITECTURES, CASES, QUESTIONS, recommend

st.set_page_config(page_title="AI Autonomy Decision Matrix", page_icon=":material/account_tree:", layout="wide")
OWN = "My own process"


def load_example():
    answers = CASES.get(st.session_state.example, {})
    for k in QUESTIONS:
        st.session_state[k] = answers.get(k)


if "example" not in st.session_state:
    st.session_state.example = "Support troubleshooting" if "Support troubleshooting" in CASES else OWN
    load_example()

st.title("Does this process need an AI agent?")
st.markdown("Answer the questions below about one process. The tool suggests the simplest design to start with "
            "and how closely a person should oversee it. It uses fixed rules, not an AI model.")

st.selectbox("Start from a hypothetical example, or score your own process",
             [OWN, *CASES], key="example", on_change=load_example)
example = st.session_state.example
if example in g.SCENARIOS:
    st.caption(g.SCENARIOS[example])

left, right = st.columns([5, 6], gap="large")

with left:
    st.subheader("Your answers" if example == OWN else "Answers for this example")
    for n, (key, (_, question, options)) in enumerate(QUESTIONS.items(), 1):
        st.radio(f"**{n}. {question}**", list(options), format_func=options.get, key=key, index=None)
    st.caption("If parts of the process would get different answers, score each part separately.")

answers = {k: st.session_state[k] for k in QUESTIONS}
missing = [str(n) for n, k in enumerate(QUESTIONS, 1) if answers[k] is None]

with right:
    st.subheader("Recommended starting point")
    if missing:
        st.info(f"Answer every question to see a recommendation. Still open: {', '.join(missing)}.")
        st.caption(g.DISCLAIMER)
        st.stop()

    result = recommend(**answers)
    arch, level = result["architecture"], result["oversight"]
    what, risks = g.ARCHITECTURES[arch]

    with st.container(border=True):
        st.markdown(f"### {arch}")
        st.markdown(what)
        st.markdown(f"**Human oversight: {level}.** {g.OVERSIGHT[level]}")
        if arch in ARCHITECTURES:
            st.caption("Least to most autonomy: " + " → ".join(
                f"**{a}**" if a == arch else a for a in ARCHITECTURES))
    if example != OWN and answers != CASES[example]:
        st.caption("You have changed this example's original answers.")
    for conflict in result["conflicts"]:
        st.warning(conflict)

    st.markdown("#### Why")
    for rule, reason in result["rules"]:
        st.markdown(f"**{rule}.** {reason}")
        evidence, sources = g.EVIDENCE[rule]
        links = ", ".join("[{}]({})".format(*g.SOURCES[s]) for s in sources)
        st.caption(f"{evidence} Sources: {links}.")

    st.markdown("#### Risks to plan for")
    st.markdown("\n".join(f"- {x}" for x in risks))

    st.markdown("#### What would change this result")
    rows = g.changes(answers)
    if rows:
        st.caption("Each row changes one answer and leaves the rest as they are.")
        st.table(rows)
    else:
        st.markdown("No single changed answer would alter this result.")

    title = "My process" if example == OWN else example
    st.download_button("Download this recommendation",
                       f"{g.to_markdown(answers, title)}\n{g.DISCLAIMER}\n",
                       "ai-autonomy-recommendation.md", "text/markdown")

st.divider()
st.caption(g.DISCLAIMER)
