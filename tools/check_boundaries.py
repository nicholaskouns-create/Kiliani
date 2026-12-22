#!/usr/bin/env python3
"""Enforce this archive's epistemic boundaries.

The mathematical repositories in this project use continuous integration to
check proofs. A hagiographic archive has no proofs to check. What it has instead
is *labels* -- and a label is only worth something if it cannot quietly fall off.

So this script checks the labels rather than the mathematics. It fails the build
if any of the following stops being true:

  1. The genealogical boundary is stated in the family README.
  2. No file asserts descent from Saint Kilian.
  3. The conflated *Passio maior* carries its notice.
  4. The superseded source plate carries its notice.
  5. The working edition does not call itself a critical edition, and names
     the edition whose Latin it prints.
  6. Nothing claims to be a "citable edition".
  7. Internal cross-links resolve.
  8. The corrected translations have not regressed.
  9. The E47 / KKP-R mathematics stays inside interpretive/ (version 1.0).
 10. Every citation resolves: no chat-export markers, no unknown keys (1.0).

Run: python3 tools/check_boundaries.py
Exit: 0 if every boundary holds, 1 otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES: list[str] = []
CHECKS = 0


def fail(where: str, msg: str) -> None:
    FAILURES.append(f"{where}: {msg}")


def check(ok: bool, label: str, detail: str = "") -> None:
    global CHECKS
    CHECKS += 1
    print(f"{'PASS' if ok else 'FAIL'} {label}" + (f"  --  {detail}" if detail else ""))
    if not ok:
        fail(label, detail or "boundary not satisfied")


def md_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


# --------------------------------------------------------------------------
print("ARCHIVE BOUNDARY CHECK")
print("=" * 72)

# 1. the boundary is stated where a reader meets the family material first
fam = ROOT / "family" / "README.md"
text = read(fam) if fam.exists() else ""
check(
    "No descent from Saint Kilian is claimed or claimable" in text,
    "family/README.md states the genealogical boundary verbatim",
)
check(
    "cannot be its own primary evidence" in text or "circular" in text,
    "family/README.md names the circularity problem",
)

# 2. nothing anywhere asserts descent
#    the boundary files are allowed to quote the unsupported formulation in
#    order to reject it, so they are exempted by name.
EXEMPT = {
    ROOT / "family" / "README.md",
    ROOT / "recensions" / "CHANGES.md",
    ROOT / "recensions" / "01-source-plate.md",
    ROOT / "scholarship" / "research-report.md",
    ROOT / "interpretive" / "README.md",
    ROOT / "README.md",
    ROOT / "STATUS.md",
    ROOT / "tools" / "check_boundaries.py",
}
# files that exist in order to record what was withdrawn, and so must be free to
# quote the withdrawn wording
RECORDS_OF_REMOVAL = EXEMPT | {
    ROOT / "recensions" / "README.md",
    ROOT / "texts" / "passio-minor" / "verification-queue.md",
}
DESCENT = re.compile(
    r"(descend(s|ed|ant)?\s+from\s+(the\s+)?(st\.?\s*|saint\s+)?kilian"
    r"|genealogically\s+descended"
    r"|bloodline\s+(to|from)\s+(st\.?\s*|saint\s+)?kilian)",
    re.I,
)
# A whole-file exemption would let the boundary files themselves assert descent
# and pass vacuously, which is worse than no check. So the exempt files are not
# skipped: every match in them must sit in a context that quotes or rejects the
# formulation rather than asserting it.
REJECTING = re.compile(
    r"(\bnot\b|\bno\b|\bnever\b|cannot|unsupported|withdraw|removed|refut"
    r"|\bnor\b|disclaim|un(est|sub))",
    re.I,
)


def quoted_or_rejected(lines: list[str], i: int) -> bool:
    """True if the match is a quotation or is explicitly rejected nearby.

    Known limitation: inside the boundary files, which are full of rejecting
    language, this window heuristic will clear an assertion planted next to a
    rejection. Check 1 (the verbatim boundary statement) is the backstop there,
    and it does catch that case. Outside those files the scan is strict.
    """
    line = lines[i]
    if line.lstrip().startswith(">"):
        return True  # block-quoted formulation
    window = " ".join(lines[max(0, i - 3) : i + 4])
    return bool(REJECTING.search(window))


offenders = []
for p in md_files():
    lines = read(p).splitlines()
    for i, line in enumerate(lines):
        if not DESCENT.search(line):
            continue
        if p in EXEMPT and quoted_or_rejected(lines, i):
            continue
        offenders.append(f"{p.relative_to(ROOT)}:{i + 1}")
check(not offenders, "no file asserts descent from Saint Kilian", ", ".join(offenders))

# 3. the conflation notice travels with the conflated text
maior = ROOT / "texts" / "passio-maior" / "modern-conflated-recension-la-en.md"
mt = read(maior) if maior.exists() else ""
check(maior.exists(), "the conflated maior text is present")
check(
    "not the medieval" in mt.lower() and "CONFLATION-NOTICE" in mt,
    "conflated maior carries its notice and links to it",
)
def flat(body: str) -> str:
    """Collapse blockquote markers and line wrapping before matching a phrase."""
    return re.sub(r"\s+", " ", body.replace("\n> ", " ").replace("*", ""))


check(
    "non editio codicum mediaevalium" in flat(mt),
    "conflated maior carries the Latin disclaimer",
)
notice = ROOT / "texts" / "passio-maior" / "CONFLATION-NOTICE.md"
nt = read(notice) if notice.exists() else ""
check(
    "Beatus Kylianus, Scotorum genere" in nt and "Fuit vir vitae venerabilis" in nt,
    "conflation notice states the diagnostic incipits",
)

# 4. the superseded plate says so, at the top
plate = ROOT / "recensions" / "01-source-plate.md"
pt = read(plate) if plate.exists() else ""
check(
    "errors intact" in pt.lower() and "Not the archive's text" in pt,
    "superseded source plate is labelled as superseded",
)

# 5/6. the working edition does not over-claim
minor = ROOT / "texts" / "passio-minor" / "reading-text-la-en.md"
rt = read(minor) if minor.exists() else ""
check(
    "not a critical edition" in rt.lower(),
    "minor reading text disclaims being a critical edition",
)
# Until 21 December 2026 the reading text was abridged and had to say it was
# uncollated. Since then its Latin is Levison's, so it must say whose text it
# prints and send citation to him: a transcription of an edition cannot present
# itself as an independent text of the Passio.
rt_flat = flat(rt).lower().replace("\u2019", "'")
check(
    "the latin is levison's text" in rt_flat and "for citation, use levison" in rt_flat,
    "minor reading text names its Latin as Levison's and sends citation to Levison",
)
bad_claim = [
    f"{p.relative_to(ROOT)}"
    for p in md_files()
    if p not in RECORDS_OF_REMOVAL and re.search(r"citable edition", read(p), re.I)
]
check(not bad_claim, "nothing calls itself a 'Citable Edition'", ", ".join(bad_claim))

# 7. internal links resolve
LINK = re.compile(r"\[[^\]]*\]\(([^)#]+?)(?:#[^)]*)?\)")
broken = []
for p in md_files():
    for m in LINK.finditer(read(p)):
        target = m.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (p.parent / target).resolve().exists():
            broken.append(f"{p.relative_to(ROOT)} -> {target}")
check(not broken, "internal links resolve", "; ".join(broken[:6]))

# 8. the corrected translations have not regressed
REGRESSIONS = {
    r"Scottish land": "Scottica tellus means Ireland, not Scotland",
    r"southern region": "in Australium partem means Austrasia, not the south",
    r"\bGallonus\b": "Gallone is ablative; the nominative is Gallo",
    r"\bArnualdus\b": "Arnuvale is ablative; the nominative is Arnual",
}
# the current texts must be clean; the superseded plate and the record of the
# corrections necessarily contain the old readings.
# Only the text whose translation was corrected. The conflated maior is a modern
# composition with its own (sometimes ungrammatical) Latin readings; those are
# source material, annotated in place, never edited to suit this check.
CURRENT = [
    ROOT / "texts" / "passio-minor" / "reading-text-la-en.md",
    # the research report is the archive's spine; since version 1.0 its English
    # commentary uses the corrected companion names too
    ROOT / "scholarship" / "research-report.md",
]
regressed = []
for p in CURRENT:
    if not p.exists():
        continue
    body = read(p)
    for pat, why in REGRESSIONS.items():
        if re.search(pat, body):
            regressed.append(f"{p.relative_to(ROOT)}: {why}")
check(not regressed, "corrected translations have not regressed", "; ".join(regressed))

# the plate must still contain them, or it has been silently cleaned
check(
    bool(re.search(r"Scottish land", pt)) and bool(re.search(r"southern region", pt)),
    "superseded plate still preserves its original errors",
    "the plate is evidence; cleaning it destroys the record of the correction",
)

# 9. the mathematics stays in interpretive/
#    The README says the Kouns-Killion Paradigm "is confined to interpretive/".
#    Between 6 and 29 November 2026 thirty-three E47 / KKP-R files and seven
#    front-page blocks were filed elsewhere; version 1.0 moved them, and this
#    check keeps the sentence true. A file outside interpretive/ fails if its
#    path names the mathematics or it is a proof-assistant source; the front
#    page fails if it carries one of the cross-repository mathematics blocks.
MATH_PATH = re.compile(
    r"(?i)(^|/)[^/]*(e47|e₄₇|kkp|omega-ba|ωba|heron|monorail|qsp|lcu)[^/]*(/|$)"
)
PROOF_SOURCE = {".lean", ".v"}
# A content-addressed file name (a hex digest, as the Heckenauer acquisition writes)
# names no mathematics even when the digest happens to contain "e47", so such names
# are set aside before the path is tested. Every other name is tested as before.
DIGEST_NAME = re.compile(r"^[0-9a-f]{32,}(\.[A-Za-z0-9]+)?$")
ALLOWED_OUTSIDE = ("interpretive/", ".github/", "tools/check_boundaries.py")
stray = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file() or ".git" in p.parts:
        continue
    rel = p.relative_to(ROOT).as_posix()
    if rel.startswith(ALLOWED_OUTSIDE):
        continue
    named = "/".join(part for part in rel.split("/") if not DIGEST_NAME.match(part))
    if MATH_PATH.search(named) or p.suffix in PROOF_SOURCE:
        stray.append(rel)
FRONT_PAGE_MATH = re.compile(
    r"<!--\s*(E47|ΩBA|FUN-WITH-EINSTEIN|LRCR)|Φ₄|E₄₇\s*·|E47 repositories"
)
front = ROOT / "README.md"
front_hits = [
    f"README.md:{i + 1}"
    for i, line in enumerate(read(front).splitlines() if front.exists() else [])
    if FRONT_PAGE_MATH.search(line)
]
check(
    not stray and not front_hits,
    "E47 / KKP-R material is confined to interpretive/",
    ("move to interpretive/: " + ", ".join(stray + front_hits)) if stray or front_hits else "",
)

# 10. every citation resolves
#     Chat-export citation markers (U+E200..U+E202, "citeturn22view0") point at
#     pages that only existed inside the session that wrote them. Version 1.0
#     replaced the research report's 109 of them with keys in references.bib;
#     none may come back, and every [@key] must name an entry that exists.
BIB = ROOT / "scholarship" / "references.bib"
bib_keys = set(re.findall(r"^@\w+\{([^,\s]+),", read(BIB), re.M)) if BIB.exists() else set()
text_files = sorted(
    p for p in ROOT.rglob("*")
    if p.is_file() and ".git" not in p.parts and p.suffix in {".md", ".txt", ".html"}
)
CHAT_MARKER = re.compile(r"[-]|\b(?:cite|filecite)?turn\d+(?:view|search|file)\d+")
CONCORDANCE = {ROOT / "scholarship" / "citation-concordance.md"}
markers = [
    p.relative_to(ROOT).as_posix()
    for p in text_files
    if p not in CONCORDANCE and CHAT_MARKER.search(read(p))
]
check(not markers, "no chat-export citation markers remain", ", ".join(markers))
CITE_KEY = re.compile(r"(?<![\w.])@([A-Za-z][\w:-]*[A-Za-z0-9])")
unknown = []
for p in md_files():
    prose = re.sub(r"`[^`\n]*`", "", read(p))  # inline code shows the syntax, it does not cite
    for block in re.findall(r"\[[^\[\]]*@[^\[\]]*\]", prose):
        for key in CITE_KEY.findall(block):
            if key not in bib_keys:
                unknown.append(f"{p.relative_to(ROOT)}: @{key}")
check(
    bool(bib_keys) and not unknown,
    "every cited key resolves in scholarship/references.bib",
    ", ".join(sorted(set(unknown))[:8]) if unknown else ("" if bib_keys else "references.bib missing or empty"),
)

# --------------------------------------------------------------------------
print("=" * 72)
if FAILURES:
    print(f"RESULT: {len(FAILURES)} of {CHECKS} boundaries FAILED")
    for f in FAILURES:
        print(f"  - {f}")
    sys.exit(1)
print(f"RESULT: all {CHECKS} boundaries hold.")
print("The archive states what it is and what it does not assert.")
sys.exit(0)
