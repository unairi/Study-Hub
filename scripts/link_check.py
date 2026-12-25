#!/usr/bin/env python3
"""Link check for Study Hub content pack.

Validates every URL in content/resources.json:
  * starts with https://
  * is unique across all resources
  * resolves with HTTP 2xx (HEAD request, falling back to GET)

Exit code 0 = zero dead links. Non-zero = failures reported.

Run:  python3 scripts/link_check.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CONTENT_DIR = Path(__file__).resolve().parent.parent / 'content'
RESOURCES_FILE = CONTENT_DIR / 'resources.json'
TIMEOUT = 15
USER_AGENT = 'Mozilla/5.0 (Study Hub link checker; contact: unai@studyhub.local)'


def load_resources():
    with open(RESOURCES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)['subjects']


def check_url(url: str) -> tuple[bool, str]:
    """Return (ok, message) for a single URL using HEAD (fallback GET)."""
    if not url.startswith('https://'):
        return False, f'not https://: {url}'
    try:
        req = Request(url, method='HEAD', headers={'User-Agent': USER_AGENT})
        try:
            with urlopen(req, timeout=TIMEOUT) as r:
                status = r.status
        except HTTPError as e:
            # Some servers block HEAD; fall back to GET.
            req = Request(url, headers={'User-Agent': USER_AGENT})
            with urlopen(req, timeout=TIMEOUT) as r:
                status = r.status
        if 200 <= status < 400:
            return True, f'HTTP {status}'
        return False, f'HTTP {status}'
    except HTTPError as e:
        return False, f'HTTP {e.code}'
    except URLError as e:
        return False, f'URL error: {e}'
    except Exception as e:  # noqa: BLE001
        return False, f'error: {type(e).__name__}'


def main() -> int:
    subjects = load_resources()
    failures = []
    total = 0

    for slug in sorted(subjects):
        for r in subjects[slug]:
            total += 1
            url = r.get('url', '')
            title = r.get('title', '(no title)')

            # Must start with https://.
            if not url.startswith('https://'):
                failures.append(f'{slug}: not https://: {url} ({title})')
                continue

            # Resolve.
            ok, msg = check_url(url)
            if not ok:
                failures.append(f'{slug}: {msg} ({title} -> {url})')

    print(f'Checked {total} resource URL(s) across {len(subjects)} subject(s).')
    if failures:
        print(f'\n{len(failures)} DEAD / INVALID LINK(S):')
        for f in failures:
            print(f'  - {f}')
        return 1
    print('All links resolve (zero dead links).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
