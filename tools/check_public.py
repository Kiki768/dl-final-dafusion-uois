"""Block things that must never reach this PUBLIC repo: sealed / test results, IP addresses, personal emails.

  python tools/check_public.py --staged        # pre-commit hook (.githooks/pre-commit): staged changes
  python tools/check_public.py --range A B     # CI: changes between two commits
  python tools/check_public.py --tree          # audit every tracked file

Rules
  PATH        sealed/ or preds/ folders, *__ocid_sealed*, *__osd*, *__todtest*, model / array files
  KEYWORD     a line that names the sealed or test split (sealed, TOD-test, test300, OCID-test) AND has a metric-like number
  FINGERPRINT (local only) a line sharing 2+ numbers with one table row, or any pair count, of the private reports listed
              in .public_check_sources (gitignored, one path per line). The numbers themselves never enter the repo.
  IP / EMAIL  IPv4 addresses (except 0.0.0.0 / 127.0.0.1) and email addresses (except noreply / example)
Output masks digits, so a CI log never shows the numbers it caught.
Exit 1 if anything is found. After a human checked a false alarm: ALLOW_PUBLIC=1 git commit ...
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

PATH_RULES = [
    r"(^|/)sealed(/|$)", r"(^|/)preds(/|$)", r"__ocid_sealed", r"__osd", r"__todtest", r"(^|/)sealed_r15/",
    r"\.(pth|pt|pkl|npz|tgz|ckpt)$",
]
KEYWORD = re.compile(r"(?i)(\bsealed\b|tod[-_ ]?test|test[-_ ]?300|ocid[-_ ]?test)")
METRIC = re.compile(r"(?<![\d.])\d{1,3}\.\d{1,3}(?![\d.])")
RATIO = re.compile(r"(?<![\d/])\d{2,6}/\d{3,6}(?![\d/])")
IPV4 = re.compile(r"(?<![\d.=v-])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")  # not versions like ==4.10.0.84
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
EMAIL_OK = re.compile(r"(?i)(noreply|no-reply|example\.(com|org)|@users\.noreply\.github\.com)")
DATA_URI = re.compile(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+")
FP_NUMBER = re.compile(r"(?<![\d.])\d{1,3}\.\d{2}(?![\d.])")   # report style: two decimals
EMAIL_EXEMPT = ("DA-Fusion/dafusion/dafusion/eval/",)   # upstream MIT code keeps its authors' public addresses
WARN_ONLY = {"KEYWORD"}   # dev numbers next to the word "sealed" are common; a human checks, the commit is not blocked


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          check=True).stdout


def mask(text):
    return re.sub(r"\d", "#", text.strip())[:120]


def load_fingerprints(root):
    """Rows of numbers from the private reports listed in .public_check_sources (missing file -> no fingerprints)."""
    rows, ratios = [], set()
    listing = root / ".public_check_sources"
    if not listing.exists():
        return rows, ratios
    for line in listing.read_text(encoding="utf-8").splitlines():
        path = Path(line.strip().strip('"'))
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not path.exists():
            print(f"check_public: WARNING fingerprint source missing: {path}", file=sys.stderr)
            continue
        for row in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not row.lstrip().startswith("|"):
                continue
            numbers = {n for n in FP_NUMBER.findall(row) if float(n) >= 3.0}   # small values / deltas are everywhere
            if len(numbers) >= 2:
                rows.append(numbers)
            ratios.update(RATIO.findall(row))
    return rows, ratios


def check_line(line, rows, ratios, path=""):
    found = []
    line = DATA_URI.sub("", line)
    if KEYWORD.search(line) and METRIC.search(line):
        found.append("KEYWORD")
    numbers = {n for n in FP_NUMBER.findall(line) if float(n) >= 3.0}
    if rows and len(numbers) >= 2 and any(len(numbers & row) >= 2 for row in rows):
        found.append("FINGERPRINT")
    if ratios and any(r in ratios for r in RATIO.findall(line)):
        found.append("FINGERPRINT(pairs)")
    if any(ip not in ("0.0.0.0", "127.0.0.1") and all(int(p) <= 255 for p in ip.split("."))
           for ip in IPV4.findall(line)):
        found.append("IP")
    if not path.startswith(EMAIL_EXEMPT) and any(not EMAIL_OK.search(e) for e in EMAIL.findall(line)):
        found.append("EMAIL")
    return found


def added_lines(diff_text):
    """(path, line number in new file, text) for every added line of a unified diff with -U0."""
    path, number = None, 0
    for raw in diff_text.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            number = int(m.group(1)) if m else 0
        elif raw.startswith("+") and path:
            yield path, number, raw[1:]
            number += 1


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"))
    mode.add_argument("--tree", action="store_true")
    args = ap.parse_args()

    root = Path(git("rev-parse", "--show-toplevel").strip())
    os.chdir(root)
    rows, ratios = load_fingerprints(root)
    problems = []

    if args.tree:
        paths = [p for p in git("ls-files").splitlines() if p]
    else:
        spec = ["--cached"] if args.staged else list(args.range)
        paths = [p for p in git("diff", "--name-only", "--diff-filter=ACMR", *spec).splitlines() if p]
    for p in paths:
        if any(re.search(rule, p) for rule in PATH_RULES):
            problems.append((p, "PATH", ""))

    if args.tree:
        lines = []
        for p in paths:
            data = Path(p).read_bytes() if Path(p).is_file() else b""
            if b"\0" in data[:8192]:
                continue
            lines += [(p, i, t) for i, t in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1)]
    else:
        lines = added_lines(git("diff", "-U0", "--no-color", "--no-ext-diff", *spec))
    for p, i, text in lines:
        for rule in check_line(text, rows, ratios, p):
            problems.append((f"{p}:{i}", rule, mask(text)))

    show = lambda item: f"{item[0]}: {item[1]}" + (f": {item[2]}" if item[2] else "")
    warnings = [show(x) for x in problems if x[1] in WARN_ONLY]
    problems = [show(x) for x in problems if x[1] not in WARN_ONLY]
    ci = os.environ.get("GITHUB_ACTIONS") == "true"
    for line in warnings:
        print(("::warning::" if ci else "check_public: WARNING (check by hand) ") + line, file=sys.stderr)
    if problems:
        print("check_public: blocked (this repo is PUBLIC; digits masked):", file=sys.stderr)
        for line in problems:
            print(("::error::" if ci else "  ") + line, file=sys.stderr)
        if os.environ.get("ALLOW_PUBLIC") == "1":
            print("check_public: ALLOW_PUBLIC=1 set -> allowed after human review", file=sys.stderr)
            return 0
        print("Fix it, or after a human checked a false alarm: ALLOW_PUBLIC=1 git commit ...", file=sys.stderr)
        return 1
    print(f"check_public: OK ({len(paths)} files, {len(warnings)} warnings, fingerprints from {len(rows)} private rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
