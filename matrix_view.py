"""HTML for the evidence matrix. All wording comes from guidance.py."""
from html import escape

import guidance as g
from decision_rules import ARCHITECTURES

# Wide screens show a grid. Phones show one card per criterion, using the same markup.
CSS = """<style>
[data-testid="stMainBlockContainer"] {max-width: 1120px}
.em table {border-collapse: collapse; width: 100%; font-size: 14px; line-height: 1.45}
.em th, .em td {border: 1px solid #CBD5E0; padding: 9px 10px; text-align: left; vertical-align: top}
.em th {font-weight: 600}
.em thead th {background: #E3EAF2}
.em thead small {display: block; font-weight: 400; color: #4A5867; font-size: 12.5px}
.em tbody th {background: #F6F8FB}
.em .ex td, .em .ex th {background: #FBFCFD; font-style: italic}
.em code, .ek code {font: 600 13px ui-monospace, Consolas, Menlo, monospace; color: #1F5F99; background: none; padding: 0; margin-right: 7px}
.em .tag, .ek .tag {display: inline-block; font-size: 11.5px; font-weight: 600; font-style: normal; border: 1px solid currentColor;
  border-radius: 4px; padding: 0 5px; margin: 0 4px 4px 0; white-space: nowrap}
.Studies {color: #1E7046} .Guidance {color: #1F5F99} .Framework {color: #8A5200} .Model {color: #6B4FA0} .Regulation {color: #A03A3A}
.em .note {font-size: 12.5px; color: #4A5867; margin-right: 6px}
.em a {color: #1F5F99; text-decoration: underline; text-underline-offset: 2px}
.ek {display: grid; grid-template-columns: 1fr 1fr; gap: 6px 32px; font-size: 14px; line-height: 1.5}
.ek > div {display: grid; grid-template-columns: 92px 1fr; align-items: baseline}
.ek > .rule {grid-template-columns: 36px 1fr}
@media (max-width: 760px) {
  .ek {grid-template-columns: 1fr}
  .em table, .em tbody, .em tr, .em th, .em td {display: block; border: 0}
  .em thead {display: none}
  .em tr {border: 1px solid #CBD5E0; border-radius: 8px; margin-bottom: 14px; overflow: hidden}
  .em tbody th {background: #E3EAF2; padding: 10px 12px; font-size: 16px}
  .em .ex th {background: #E3EAF2; font-style: normal}
  .em td {padding: 8px 12px 0; font-size: 15px}
  .em td:last-child {padding-bottom: 12px}
  .em td::before {content: attr(data-label); display: block; font-size: 12.5px; font-style: normal; color: #4A5867}
}
</style>"""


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
    return (f'{CSS}<div class="em"><table><thead><tr><th>Criterion</th>{head}<th>Rules</th><th>Evidence</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def rules_key_html():
    return '<div class="ek">' + "".join(
        f'<div class="rule"><code>{r}</code><span>{escape(t)}</span></div>' for r, t in g.RULE_KEY.items()) + "</div>"


def evidence_key_html():
    return '<div class="ek">' + "".join(
        f"<div><span>{tag(k)}</span><span>{escape(t)}</span></div>" for k, t in g.EVIDENCE_KEY.items()) + "</div>"
