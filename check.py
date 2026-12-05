"""UptimeWatch: check websites and keep a history of the results."""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

TIMEOUT = float(os.getenv("TIMEOUT", "5"))
SITES_FILE = os.getenv("SITES_FILE", "sites.txt")
HISTORY_FILE = os.getenv("HISTORY_FILE", "results/history.json")


def read_sites(path):
    """Return the URLs in the file, skipping blank lines and # comments."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [s.strip() for s in lines if s.strip() and not s.strip().startswith("#")]


def check_site(url, timeout=TIMEOUT):
    """Check one URL and return a result dictionary."""
    result = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "site": url,
        "status": "DOWN",
        "code": None,
        "response_ms": None,
    }
    try:
        response = requests.get(url, timeout=timeout)
    except requests.RequestException:
        return result
    result["code"] = response.status_code
    result["response_ms"] = round(response.elapsed.total_seconds() * 1000)
    if response.status_code < 400:
        result["status"] = "UP"
    return result


def append_history(results, path):
    """Add results to the JSON history file without losing older entries."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    history = []
    if path.exists():
        try:
            history = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(history, list):
                raise ValueError("history is not a list")
        except ValueError:
            backup = path.with_name(path.name + ".bak")
            path.replace(backup)
            print(f"Warning: bad history file moved to {backup}", file=sys.stderr)
            history = []
    history.extend(results)
    path.write_text(json.dumps(history, indent=2), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Website uptime checker")
    parser.add_argument("--json", action="store_true", help="print JSON output")
    args = parser.parse_args(argv)

    results = [check_site(url) for url in read_sites(SITES_FILE)]
    append_history(results, HISTORY_FILE)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            ms = "-" if r["response_ms"] is None else f"{r['response_ms']} ms"
            print(f"{r['status']:<5} {ms:>10}  {r['site']}")

    return 1 if any(r["status"] == "DOWN" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
