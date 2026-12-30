"""Small HTML building blocks shared by the pages.

They return HTML strings, and the page decides where they go. The styles are in
src/ui/css.py. The parts that belong to the first page alone are in
src/ui/answer.py.

All user-facing strings come from SWEDISH_LABELS in src/ui/labels.py.
"""

from src.ui.answer import escape
from src.ui.labels import GLOSSARY, SWEDISH_LABELS


def help_badge(*terms: str) -> str:
    """Render a '?' that reveals the glossary entries a section relies on.

    A reader who meets "försörjningskvot" under a chart should find out what
    it means there, not on another page.  Pure CSS, revealed on hover and on
    keyboard focus, so it costs no rerun and works without JavaScript.

    Args:
        *terms: Keys into labels.GLOSSARY, shown in the order given.

    Returns:
        HTML string for the badge, or "" when no term is named.

    Raises:
        KeyError: If a term is not in the glossary.
    """
    if not terms:
        return ""
    entries = "".join(
        f'<span class="kb-help-item">'
        f"<strong>{GLOSSARY[term].title}</strong> {GLOSSARY[term].text}"
        f"</span>"
        for term in terms
    )
    return (
        '<span class="kb-help" tabindex="0" role="note" '
        f'aria-label="{SWEDISH_LABELS["help_aria"]}">'
        '<span class="kb-help-mark">?</span>'
        f'<span class="kb-help-pop">{entries}</span>'
        "</span>"
    )


def text_html(*paragraphs: str) -> str:
    """Running text, one paragraph per argument."""
    return "".join(f'<p class="kb-p">{escape(p)}</p>' for p in paragraphs)


def section_header(title: str, *paragraphs: str, help_terms: tuple[str, ...] = ()) -> str:
    """The heading of a section, and the text that belongs to it.

    Args:
        title: What the section found, as a short sentence.
        *paragraphs: Running text under the heading.
        help_terms: Glossary keys to offer behind a '?' beside the title.
    """
    return (
        f'<div class="kb-head"><h2 class="kb-h2">{escape(title)}</h2>'
        f"{help_badge(*help_terms)}</div>{text_html(*paragraphs)}"
    )


def figures_html(figures: list[tuple[str, str]], main: str) -> str:
    """A row of figures. Each is (label, value).

    ``main`` is the label of the one that answers, which gets the yellow of the
    board. Only one per row, or the yellow stops meaning anything.
    """
    items = "".join(
        f'<li class="{"main" if label == main else ""}"><span>{escape(label)}</span><b>{escape(value)}</b></li>'
        for label, value in figures
    )
    return f'<ul class="kb-figs">{items}</ul>'


def table_html(headers: list[str], rows: list[list[str]], main: list[str] | None = None) -> str:
    """A small table whose text wraps, so a phone shows every column.

    ``st.dataframe`` scrolls sideways and hides its last column on a phone,
    which here holds the answer. The first cell of a row names the row, and
    ``main`` lists the names of the rows to mark in yellow.
    """
    head = "".join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = "".join(
        f'<tr class="{"main" if first in (main or []) else ""}"><th scope="row">{escape(first)}</th>'
        + "".join(f"<td>{escape(cell)}</td>" for cell in rest)
        + "</tr>"
        for first, *rest in rows
    )
    return f'<table class="kb-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def flow_html(
    drivers: tuple[str, list[str]],
    controls: tuple[str, list[str]],
    model: tuple[str, str],
    results: list[str],
) -> str:
    """The model as a flow: variables in, the model, results out.

    Built from boxes and not from an SVG, because ``st.html`` strips ``<svg>``
    and because boxes can stand in one column on a phone.

    Args:
        drivers: Heading and names of the variables with a certain effect.
        controls: Heading and names of those whose effect can be zero.
        model: Name of the model, and what kind it is.
        results: What the model gives.
    """

    def items(names: list[str], kind: str) -> str:
        return "<ul>" + "".join(f'<li class="{kind}">{escape(n)}</li>' for n in names) + "</ul>"

    def group(heading: str, names: list[str], kind: str) -> str:
        return f"<p>{escape(heading)}</p>{items(names, kind)}" if names else ""

    arrow = '<div class="kb-flow-arrow" aria-hidden="true"></div>'
    return (
        f'<div class="kb-flow"><div>{group(*drivers, "sure")}{group(*controls, "unsure")}</div>'
        f'{arrow}<div class="kb-flow-model">{escape(model[0])}<span>{escape(model[1])}</span></div>'
        f'{arrow}{items(results, "out")}</div>'
    )


def steps_html(steps: list[tuple[str, str]]) -> str:
    """Numbered steps. Each is (name, what happens)."""
    items = "".join(f"<li><b>{escape(name)}</b>{escape(text)}</li>" for name, text in steps)
    return f'<ol class="kb-steps">{items}</ol>'


def terms_html(terms: list[tuple[str, str]]) -> str:
    """Names and what they stand for."""
    items = "".join(f"<dt>{escape(name)}</dt><dd>{escape(text)}</dd>" for name, text in terms)
    return f'<dl class="kb-defs">{items}</dl>'


def footer_note(source: str, version: str, updated: str = "") -> str:
    """The last line of a page: source, date and version.

    Args:
        source: Data source string (Swedish).
        version: Version code (e.g. 'v1.0').
        updated: Optional last-updated date string (e.g. '2026-04-24').
    """
    parts = [f'{SWEDISH_LABELS["footer_source_label"]}: {source}']
    if updated:
        parts.append(f'{SWEDISH_LABELS["footer_updated"]}: {updated}')
    parts.append(version)
    return f'<p class="kb-note">{escape(". ".join(parts))}</p>'
