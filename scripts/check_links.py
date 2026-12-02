"""Check that every link in data/resources.csv still opens.

Usage (from the project root, needs internet access):

    python scripts/check_links.py              # check all links
    python scripts/check_links.py --timeout 20 # slower connections

Each link is requested with a normal browser User-Agent. A link passes when the
final page answers 2xx (redirects are followed and shown). Some sites refuse
automated requests (HTTP 403/429 or bot checks) even though they open in a
browser; those are reported as "blocked" - open them by hand to confirm.
The script exits with status 1 if any link is broken, so it can run in CI.
"""
import argparse
import csv
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}
BLOCKED_CODES = {401, 403, 429, 999}


def check(url, timeout):
    """Return (state, detail) where state is ok / blocked / broken."""
    last = "no response"
    for method in ("HEAD", "GET"):          # some servers reject HEAD, so fall back to GET
        request = urllib.request.Request(url, headers=HEADERS, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                final = response.geturl()
                note = "" if final.rstrip("/") == url.rstrip("/") else f" -> {final}"
                return "ok", f"{response.status}{note}"
        except urllib.error.HTTPError as error:
            last = f"HTTP {error.code}"
            if error.code in BLOCKED_CODES:
                return "blocked", last
            if method == "HEAD" and error.code in (400, 405, 501):
                continue
            return "broken", last
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last = str(getattr(error, "reason", error))
    return "broken", last


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", default=str(ROOT / "data" / "resources.csv"))
    parser.add_argument("--timeout", type=float, default=15)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args(argv)

    with open(args.csv, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(lambda r: check(r["url"], args.timeout), rows))

    counts = {"ok": 0, "blocked": 0, "broken": 0}
    for row, (state, detail) in zip(rows, results):
        counts[state] += 1
        print(f"{state.upper():8} {row['resource_id']} {row['title']}: {row['url']} ({detail})")
    print(f"\n{len(rows)} links: {counts['ok']} ok, {counts['blocked']} blocked (check by hand), {counts['broken']} broken")
    return 1 if counts["broken"] else 0


if __name__ == "__main__":
    sys.exit(main())
