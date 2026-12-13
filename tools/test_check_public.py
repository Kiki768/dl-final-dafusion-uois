"""Checks for tools/check_public.py with made-up numbers (no real results here). Run: python tools/test_check_public.py"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_public as c  # noqa: E402

rows, ratios = [{"91.23", "87.65", "15.43"}], {"1234/56789"}
# Fake IP / email are assembled at run time so this file itself passes the check.
FAKE_IP = ".".join(["10", "1", "2", "3"])
FAKE_MAIL = "someone" + "@" + "gmail.com"
cases = [
    ("two numbers of one private row", "we reach 91.23 OF and 87.65 BF", ["FINGERPRINT"]),
    ("one number alone is fine", "OF 91.23 on dev", []),
    ("private pair count", "merged 1234/56789 pairs", ["FINGERPRINT(pairs)"]),
    ("small values do not count", "delta 0.07 and 1.02", []),
    ("IPv4", "ssh -p 22 user at " + FAKE_IP, ["IP"]),
    ("version is not an IP", "pip install opencv==4.10.0.84", []),
    ("personal email", "mail me: " + FAKE_MAIL, ["EMAIL"]),
    ("noreply email ok", "Co-Authored-By: Bot <noreply@anthropic.com>", []),
    ("keyword warns", "sealed panel OF 80.00", ["KEYWORD"]),
    ("keyword without number is fine", "sealed sets are never used for a choice", []),
    ("base64 image stripped", 'src="data:image/png;base64,iVBORw0KGgo9123+8765/=" 91.23', []),
]
ok = True
for name, line, want in cases:
    got = c.check_line(line, rows, ratios)
    ok &= got == want
    print(("PASS " if got == want else "FAIL ") + f"{name}: {got}")
upstream = c.check_line(FAKE_MAIL, rows, ratios, "DA-Fusion/dafusion/dafusion/eval/model.py")
ok &= upstream == []
print(("PASS " if upstream == [] else "FAIL ") + "upstream author emails exempt")
paths = {"uois/sealed/x.json": True, "a/b__ocid_sealed.npz": True, "runs/model_final.pth": True, "RESULTS.md": False}
for p, want in paths.items():
    got = any(re.search(rule, p) for rule in c.PATH_RULES)
    ok &= got == want
    print(("PASS " if got == want else "FAIL ") + f"path rule {p}: {got}")
masked = c.mask("OF 91.23 at " + FAKE_IP)
ok &= not re.search(r"\d", masked)
print(("PASS " if not re.search(r"\d", masked) else "FAIL ") + f"output masks digits: {masked}")
sys.exit(0 if ok else 1)
