"""Conservative display of the licence actually supplied by a study record.

Plain-language summaries are not permissions and never override the source text.
No external request is performed by this module.
"""
from __future__ import annotations
import re
from urllib.parse import urlsplit

SUMMARIES = {
    'BY-NC-ND': 'You may copy and share the original data for non-commercial purposes with attribution. You may not share modified or adapted versions.',
    'BY-NC-SA': 'Non-commercial use with attribution. Adapted versions must be shared under the same licence.',
    'BY-NC': 'Non-commercial use with attribution. Adapted versions may be shared.',
    'BY-ND': 'Use with attribution, including commercial use. You may not share modified or adapted versions.',
    'BY-SA': 'Use with attribution. Adapted versions must be shared under the same licence.',
    'BY': 'Use with attribution, including commercial use and adaptation.',
    'CC0': 'Public domain dedication. Citation is still expected by the repository.',
}
GENERIC = 'See the licence link and the study record for the exact terms.'
MISMATCH = 'The licence name and link in the record do not match. Check the study page.'


def safe_url(value):
    if not isinstance(value, str) or len(value) > 4096 or re.search(r'[\x00-\x20\x7f\\]', value):
        return None
    try:
        url = urlsplit(value)
        if url.scheme.lower() == 'https' and url.hostname and not url.username and not url.password:
            # Force validation of a malformed port even when not needed by the caller.
            url.port
            return value
    except ValueError:
        pass
    return None


def licence_display(licence=None, licence_url=None, *, fetched=True, retrieved_utc=None):
    raw = licence if isinstance(licence, str) else ''
    url = safe_url(licence_url)
    result = dict(licence_display=raw, licence_raw=raw, licence_url=url,
                  licence_retrieved_utc=retrieved_utc, summary=GENERIC, warning=None)
    if not fetched:
        result.update(licence_display='Licence could not be retrieved',
                      summary='Check the study page before reuse. Reload the report to try again.')
        return result
    if not raw.strip():
        result.update(licence_display='No licence declared in the Workbench record',
                      summary='Check the study page and the Workbench data sharing policy before reuse.')
        return result
    token = re.sub(r'[\s_]+', '-', raw.strip()).upper()
    kind = next((k for k in SUMMARIES if re.search(r'(?<![A-Z0-9])'+re.escape(k)+r'(?![A-Z0-9]|-[A-Z])', token)), None)
    if not kind:
        return result
    parsed = urlsplit(url) if url else None
    path = parsed.path.lower() if parsed and parsed.hostname.lower() in ('creativecommons.org', 'www.creativecommons.org') else ''
    match = re.match(r'^/(?:licenses/(by(?:-nc)?(?:-nd|-sa)?)/(\d+\.\d+)|publicdomain/(zero)/(\d+\.\d+))(?:/|$)', path)
    linked_kind = (match[1].upper() if match and match[1] else 'CC0' if match else None)
    version = (match[2] or match[4]) if match else None
    if linked_kind and linked_kind != kind:
        result.update(licence_display=raw+' (version not stated)', warning=MISMATCH)
        return result
    expected = '1.0' if kind == 'CC0' else '4.0'
    if linked_kind == kind and version == expected:
        result.update(licence_display=('CC0 1.0' if kind == 'CC0' else 'CC '+kind+' 4.0'), summary=SUMMARIES[kind])
    else:
        # A bare CC0 name does not verify version 1.0. This follows the brief's
        # stronger rule against summarising a version that was not detected.
        result['licence_display'] = raw+' (version not stated)'
    return result
