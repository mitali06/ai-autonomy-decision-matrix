"""HTML for the evidence matrix. All wording comes from guidance.py and the look from style.css."""
from html import escape

import guidance as g
from decision_rules import ARCHITECTURES


def link(key):
    title, url = g.SOURCES[key]
    return f'<a href="{escape(url)}" target="_blank" title="{escape(title)}">{escape(g.SHORT.get(key, key))}</a>'


def tag(kind, note=""):
    note = f'<span class="note">{note}</span> ' if note else ""
    return f'<span class="tag {kind}">{kind}</span>{note}'


def cells(row_cells, plain_names=False):
    """Table cells for the designs. A merged cell names every design it covers on phones."""
    out, start = [], 0
    for text, span in row_cells:
        label = "All three designs" if span == len(ARCHITECTURES) else " and ".join(ARCHITECTURES[start:start + span])
        if plain_names:
            label += f" ({g.ARCHITECTURES[label]['name']})"
        out.append(f'<td colspan="{span}" data-label="{escape(label)}">{escape(text)}</td>')
        start += span
    return "".join(out)


def matrix_html():
    head = "".join(f"<th>{a}<small>{escape(g.ARCHITECTURES[a]['name'])}</small></th>" for a in ARCHITECTURES)
    rows = [f'<tr class="ex"><th>Example</th>{cells([(text, 1) for text, _ in g.MATRIX_EXAMPLES], plain_names=True)}'
            '<td colspan="2" data-label="Source">Made-up cases from this tool</td></tr>']
    for row in g.MATRIX:
        rules = " ".join(f"<code>{r}</code>" for r in row["rules"])
        evidence = "".join(tag(t, row.get("indirect", {}).get(t, "")) for t in row["types"]) + "<br>" + ", ".join(map(link, row["sources"]))
        rows.append(f'<tr><th>{row["criterion"]}</th>{cells(row["cells"])}'
                    f'<td data-label="Rules">{rules}</td><td data-label="Evidence">{evidence}</td></tr>')
    return (f'<div class="em"><table><thead><tr><th>Criterion</th>{head}<th>Rules</th><th>Evidence</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def rules_key_html():
    return '<div class="ek">' + "".join(
        f'<div class="rule"><code>{r}</code><span>{escape(t)}</span></div>' for r, t in g.RULE_KEY.items()) + "</div>"


def evidence_key_html():
    return '<div class="ek">' + "".join(
        f"<div><span>{tag(k)}</span><span>{escape(t)}</span></div>" for k, t in g.EVIDENCE_KEY.items()) + "</div>"
