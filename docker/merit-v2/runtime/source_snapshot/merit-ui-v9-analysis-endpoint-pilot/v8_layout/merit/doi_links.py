"""Build DOI links from deposited identifiers, never from untrusted URL strings."""

from __future__ import annotations

import html
import re
from urllib.parse import quote, unquote


_DOI = re.compile(r"(?<![A-Za-z0-9])10\.\d{4,9}/[^\s<>\"'\\?#]+", re.I)


def canonical_doi(value: object) -> str:
    """Return one DOI name from a bare name, DOI label, or resolver URL.

    Workbench records can contain a URL, an escaped URL, or ``DOI:`` before
    the name. Ambiguous or malformed values are deliberately left unlinked.
    """
    raw = html.unescape(str(value or "")).strip()
    if not raw or len(raw) > 5000:
        return ""
    raw = unquote(raw).replace("\\/", "/").replace("\\:", ":")
    found = []
    for match in _DOI.finditer(raw):
        doi = match.group(0).rstrip(".,;")
        while doi.endswith(")") and doi.count("(") < doi.count(")"):
            doi = doi[:-1]
        if doi and doi not in found:
            found.append(doi)
    return found[0] if len(found) == 1 else ""


def project_doi(value: object) -> str:
    """Only 10.21228 names are established as Workbench project DOIs here."""
    doi = canonical_doi(value)
    return doi if doi.lower().startswith("10.21228/") else ""


def doi_url(value: object) -> str:
    doi = canonical_doi(value)
    return "https://doi.org/" + quote(doi, safe="/") if doi else ""
