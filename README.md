# Enterprise AI Autonomy Decision Matrix

**A research-backed framework for choosing the right level of AI autonomy.**

Not every business problem needs an AI agent. This small tool helps decide when one does.

**[Try the live tool](https://ai-autonomy-matrix.streamlit.app/)**. If it has gone to sleep, click the button on the page to wake it.

Answer seven questions about a process, and it recommends a starting architecture (ordinary automation, a fixed LLM workflow or a bounded agent) and a level of human oversight. It also shows the rules it used, the evidence behind them, the risks to plan for and which changed answers would change the result.

![The opening screen of the tool](docs/screenshot.png)

## Run it yourself

You need Python 3.10 or later. No API key is required, because the tool uses fixed rules and calls no AI model.

```
pip install -r requirements.txt
streamlit run app.py
```

## What is here

| File | Contents |
|---|---|
| `decision_rules.py` | The questions, rules and example cases |
| `guidance.py` | All the wording in the app, including plain-language questions, risks and sources |
| `app.py` | The Streamlit interface |
| `matrix_view.py` | The layout of the evidence matrix |
| `style.css`, `static/` | The look of the app and its two fonts, Inter and Libre Caslon Text (SIL Open Font License) |
| [METHODOLOGY.md](METHODOLOGY.md) | How the rules work, their evidence and their limits |
| [WALKTHROUGHS.md](WALKTHROUGHS.md) | Worked hypothetical examples |

After changing a rule, run `python build_docs.py` to update the two documents. To run the tests, use `pip install pytest`, then `pytest`.

## Limits

This is research-informed guidance for choosing a starting point. The rules are proposed assumptions that have not been validated against real systems. A result does not certify safety, compliance, production readiness or return on investment. All examples are hypothetical.

## Author

Mitali Kasurde. Claude, an AI assistant, helped draft the rules and build the tool.
