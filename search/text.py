"""Persian-aware text normalisation shared by the index, the query and highlighting."""
import unicodedata

from django.utils.html import escape
from django.utils.safestring import mark_safe

ZWNJ = "\u200c"
_MAP = str.maketrans("يىكةۀأإآ۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "ییکههااا01234567890123456789")


def normalize_with_map(text):
    """Return the normalised text and, for each of its characters, the source index."""
    out, positions = [], []
    for index, char in enumerate(text):
        # Drop half-spaces, tatweel and combining marks (Arabic diacritics).
        if char in (ZWNJ, "ـ") or unicodedata.category(char) == "Mn":
            continue
        for lowered in char.translate(_MAP).lower():
            out.append(lowered)
            positions.append(index)
    return "".join(out), positions


def normalize(text):
    return normalize_with_map(text or "")[0]


def index_text(text):
    """Index a half-space word both joined (میشود) and split (می شود)."""
    text = text or ""
    joined = normalize(text)
    if ZWNJ in text:
        joined += " " + normalize(text.replace(ZWNJ, " "))
    return joined


def tokens(query):
    cleaned = "".join(c if c.isalnum() else " " for c in normalize(query))
    return cleaned.split()


def snippet(text, query, width=160):
    """Escaped excerpt of the original text with matched words wrapped in <mark>."""
    normal, positions = normalize_with_map(text or "")
    spans = []
    for token in tokens(query):
        start = normal.find(token)
        while start != -1:
            spans.append((positions[start], positions[start + len(token) - 1] + 1))
            start = normal.find(token, start + len(token))
    if not spans:
        return ""
    spans.sort()
    begin = max(spans[0][0] - width // 3, 0)
    end = min(begin + width, len(text))
    parts, cursor = [], begin
    for start, stop in spans:
        if start < cursor or stop > end:
            continue
        parts += [escape(text[cursor:start]), "<mark>", escape(text[start:stop]), "</mark>"]
        cursor = stop
    parts.append(escape(text[cursor:end]))
    return mark_safe(("… " if begin else "") + "".join(parts) + (" …" if end < len(text) else ""))
