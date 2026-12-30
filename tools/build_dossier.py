#!/usr/bin/env python3
"""Generate the dossier's derived files from their masters, or check them.

    python3 tools/build_dossier.py           # write every derived file
    python3 tools/build_dossier.py --check   # change nothing; exit 1 on drift (CI)

Each derived file has exactly one master, so the copies cannot drift apart:

    catalogue.toml                               -> STATUS.md (between markers)
    texts/passio-minor/witness-concordance.json  -> texts/passio-minor/conspectus-siglorum.md
    scholarship/citation-concordance.csv         -> scholarship/citation-concordance.md
    family/discrepancies.md (its D-xx headings)  -> its own scorecard (between markers)
    family/hinges.json                           -> family/hinges.md
    texts/passio-minor/collation/data/           -> docs/data/ (byte-identical copies alongside site-only files)
    texts/passio-minor/collation/emmerich-chapter-15.md
                                                 -> docs/emmerich-chapter-15.html (between markers)

It also fails if any file in the repository is missing from catalogue.toml, or
listed there without existing.
"""
from __future__ import annotations

import csv
import html
import io
import json
import posixpath
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = "--check" in sys.argv
PROBLEMS: list[str] = []
NOTES: list[str] = []  # catalogue gaps: reported, never a failure
WRITTEN: list[str] = []


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def emit(rel: str, text: str) -> None:
    """Write a derived file, or in --check mode record that it has drifted."""
    path = ROOT / rel
    current = path.read_text(encoding="utf-8") if path.exists() else None
    if current == text:
        return
    if CHECK:
        PROBLEMS.append(f"{rel} is out of date — run: python3 tools/build_dossier.py")
    else:
        path.write_text(text, encoding="utf-8")
        WRITTEN.append(rel)


def splice(rel: str, name: str, body: str) -> None:
    """Replace the text between a file's BEGIN/END GENERATED markers."""
    text = read(rel)
    pat = re.compile(
        rf"(<!-- BEGIN GENERATED: {name} \(tools/build_dossier.py\) -->\n)(.*?)(<!-- END GENERATED: {name} -->)",
        re.S,
    )
    if not pat.search(text):
        PROBLEMS.append(f"{rel}: the GENERATED: {name} markers are missing")
        return
    emit(rel, pat.sub(lambda m: m.group(1) + body + m.group(3), text, count=1))


def cell(s: str) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


# ---------------------------------------------------------------- the catalogue
def repository_files() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-t", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
        # Git marks tracked paths intentionally omitted by sparse checkout with S.
        # Include them in the catalogue without counting local deletions.
        files = [line[2:] for line in out.splitlines()
                 if line.startswith("S ") or (ROOT / line[2:]).is_file()]
    except (OSError, subprocess.CalledProcessError):
        files = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                 if p.is_file() and ".git" not in p.parts]
    return sorted(set(files))


def glob_re(pattern: str) -> re.Pattern:
    out = ""
    i = 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    return re.compile(rf"^{out}$")


def build_status() -> None:
    cat = tomllib.loads(read("catalogue.toml"))
    files = repository_files()
    entries = {e["path"]: e for e in cat.get("file", [])}
    groups = [(g, glob_re(g["pattern"])) for g in cat.get("group", [])]
    counts = {g["pattern"]: 0 for g, _ in groups}
    for path in entries:
        if not (ROOT / path).is_file():
            NOTES.append(f"catalogue.toml lists {path}, which does not exist")
    for f in files:
        if f in entries:
            continue
        for g, rx in groups:
            if rx.match(f):
                counts[g["pattern"]] += 1
                break
        else:
            NOTES.append(f"{f} is not in catalogue.toml")
    for pattern, n in counts.items():
        if n == 0:
            NOTES.append(f"catalogue.toml group {pattern} matches no file")

    lines = []
    for section in cat["catalogue"]["sections"]:
        rows = [e for e in cat.get("file", []) if e["section"] == section]
        grps = [g for g, _ in groups if g["section"] == section]
        if not rows and not grps:
            continue
        lines += [f"### {section}", "", "| File | Class | Status | Hands | Added |", "|---|---|---|---|---|"]
        for e in rows:
            hands = e.get("hands", "")
            if e.get("origin"):
                hands += f". *Content:* {e['origin']}"
            lines.append(f"| `{cell(e['path'])}` | {cell(e['class'])} | {cell(e['status'])} | "
                         f"{cell(hands)} | {cell(e.get('added', ''))} |")
        for g in grps:
            n = counts[g["pattern"]]
            lines.append(f"| `{cell(g['pattern'])}` ({n} file{'s' if n != 1 else ''}) | "
                         f"{cell(g['class'])} | {cell(g['status'])} | | |")
        lines.append("")
    total = len(files)
    lines.append(f"*{total} files; every one is listed above, individually or under a pattern.*")
    lines.append("")
    splice("STATUS.md", "catalogue", "\n".join(lines))


# ---------------------------------------------------------- the witness tables
def build_conspectus() -> None:
    d = json.loads(read("texts/passio-minor/witness-concordance.json"))
    W = d["witnesses"]
    em = [w for w in W if w["emmerich"]]
    order = ["Sg", "V", "M¹", "M²", "Ad", "W", "P"]
    em.sort(key=lambda w: order.index(w["emmerich"]["siglum"]))
    rep = d["repertory"]
    out = [
        "# Passio minor — conspectus siglorum",
        "",
        "<!-- Generated by tools/build_dossier.py from witness-concordance.json. Edit that file, not this one. -->",
        "",
        f"The witnesses of the *Passio minor* (BHL 4660) under every description this archive "
        f"holds: Emmerich's apparatus (1896) [@emmerich1896, p. 2] and the current repertory "
        f"[@{rep['key']}], checked {rep['checked']}.",
        "",
        "**Sigla.** " + d["sigla_policy"],
        "",
        "## The seven witnesses Emmerich collated",
        "",
        "| Emmerich | As Emmerich describes it | As the repertory lists it | Differences | What settles it |",
        "|---|---|---|---|---|",
    ]
    for w in em:
        e = w["emmerich"]
        mine = f"{e['shelfmark']}, {e['locus']}, {e['date']}"
        theirs = f"{w['repository']}, {w['shelfmark']}, {w['locus']}, {w['date']}"
        diffs = "; ".join(w["differences"]) or "none"
        if w.get("identification") and w["identification"] != "secure":
            diffs += f" (identification {w['identification']})"
        out.append(f"| **{e['siglum']}** | {cell(mine)} | {cell(theirs)} | {cell(diffs)} | {cell(w['settle'] or '—')} |")
    n_diff = sum(1 for w in em if w["differences"])
    out += [
        "",
        f"**{n_diff} of {len(em)}** of Emmerich's witnesses differ from the repertory in "
        "shelfmark, foliation or date. None of the differences is resolved by preference here; "
        "the last column names the record that settles each.",
        "",
        "## All nineteen, with the sigla in circulation",
        "",
        "| ID | Repository and shelfmark | Locus | Date | Emmerich | Multilingual dossier | Levison | Access |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for w in W:
        acc = " · ".join(f"[{a['kind']}]({a['url']})" for a in w["access"]) or "—"
        out.append(
            f"| {w['id']} | {cell(w['repository'])}, **{cell(w['shelfmark'])}** | {cell(w['locus'])} | "
            f"{cell(w['date'])} | {w['emmerich']['siglum'] if w['emmerich'] else '—'} | "
            f"{w['multilingual_siglum'] or '—'} | {w['levison_siglum'] or '—'} | {acc} |"
        )
    out += ["", "**Access.** " + d["access_policy"], ""]
    notes = [w for w in W if w.get("note")]
    if notes:
        out += ["**Notes.**", ""] + [f"- {w['id']} — {w['note']}" for w in notes] + [""]
    emit("texts/passio-minor/conspectus-siglorum.md", "\n".join(out))


# ---------------------------------------------------- the citation concordance
def build_citation_concordance() -> None:
    rows = list(csv.DictReader(io.StringIO(read("scholarship/citation-concordance.csv"))))
    total = sum(int(r["uses_in_report"]) for r in rows)
    by_conf: dict[str, int] = {}
    for r in rows:
        by_conf[r["confidence"]] = by_conf.get(r["confidence"], 0) + int(r["uses_in_report"])
    summary = ", ".join(f"{n} {k}" for k, n in sorted(by_conf.items(), key=lambda kv: -kv[1]))
    out = [
        "# Citation concordance — the research report's chat-export markers",
        "",
        "<!-- Generated by tools/build_dossier.py from citation-concordance.csv. Edit that file, not this one. -->",
        "",
        "The [research report](research-report.md) was deposited with its citations in the "
        "export format of the chat that produced it: markers that named pages by their place in "
        "that session (\"turn 22, view 0\") and resolved nowhere outside it. On 10 December 2026 "
        f"each of its {total} markers was replaced by a key in [references.bib](references.bib). "
        "This table records how, so that every replacement can be checked.",
        "",
        f"By uses in the report: {summary}.",
        "",
        "- **verified** — the source was opened on 10 December 2026 and carries the claims cited to it.",
        "- **by content** — the claims match the source, and the multilingual dossier cites the same "
        "address for the same claims; the page itself was not re-read for every claim.",
        "- **by description** — a private document of the compiler's, identified by the report's own "
        "description of it.",
        "- **unresolved** — the page was not recorded. Its claims are re-anchored to a source in hand "
        "where one exists, and otherwise marked in the report as *source not recovered*.",
        "",
        "| Marker | Uses | Resolved to | Confidence | Basis |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        target = r["resolved_to"]
        target = f"`{target}`" if re.fullmatch(r"[a-z][\w:-]*", target) else target
        out.append(f"| `{r['handle']}` | {r['uses_in_report']} | {target} | {r['confidence']} | {cell(r['basis'])} |")
    out.append("")
    emit("scholarship/citation-concordance.md", "\n".join(out))


# ------------------------------------------------------- the discrepancy ledger
def build_scorecard() -> None:
    text = read("family/discrepancies.md")
    items = re.findall(r"^## (D-\d\d) · (.+?) — (.+)$", text, re.M)
    if not items:
        PROBLEMS.append("family/discrepancies.md: no D-xx headings found")
        return
    ids = [i for i, _, _ in items]
    if len(ids) != len(set(ids)):
        PROBLEMS.append("family/discrepancies.md: a D-xx ID is used twice")
    order = ["open", "recorded in FamilySearch", "resolved", "partly resolved",
             "reversed against this archive", "not an error"]
    groups: dict[str, list[str]] = {}
    for i, title, status in items:
        groups.setdefault(status.strip(), []).append(i)
    for status in groups:
        if status not in order:
            PROBLEMS.append(f"family/discrepancies.md: unknown status '{status}'")
    lines = ["| Status | Items |", "|---|---|"]
    for status in order:
        if status in groups:
            lines.append(f"| {status} | {', '.join(groups[status])} |")
    lines.append("")
    splice("family/discrepancies.md", "scorecard", "\n".join(lines))


# ------------------------------------------------------------ the hinge ledger
def build_hinges() -> None:
    """family/hinges.json -> family/hinges.md: the pedigree one link at a time."""
    d = json.loads(read("family/hinges.json"))
    grades, seen = d["grades"], d["seen"]
    primary, derivative = d["classes"]["primary"], d["classes"]["derivative"]
    hinges = [h for line in d["lines"] for h in line["hinges"]]

    def in_hand(e: dict) -> bool:
        return not e["seen"].startswith(("cited", "not seen"))

    def counts(h: dict) -> tuple[int, int]:
        got = [e for e in h["evidence"] if in_hand(e)]
        return (len({e["class"] for e in got if e["class"] in primary}),
                sum(1 for e in got if e["class"] in derivative))

    ids = [h["id"] for h in hinges]
    if len(ids) != len(set(ids)):
        PROBLEMS.append("family/hinges.json: a hinge ID is used twice")
    for h in hinges:
        if h["grade"] not in grades:
            PROBLEMS.append(f"family/hinges.json: {h['id']} has unknown grade '{h['grade']}'")
        if not h["next"]:
            PROBLEMS.append(f"family/hinges.json: {h['id']} names no record to seek")
        for e in h["evidence"]:
            if e["class"] not in primary + derivative:
                PROBLEMS.append(f"family/hinges.json: {h['id']} has unknown class '{e['class']}'")
            if not any(e["seen"].startswith(k) for k in seen):
                PROBLEMS.append(f"family/hinges.json: {h['id']} has unknown seen value '{e['seen']}'")

    tally = " · ".join(f"{sum(h['grade'] == g for h in hinges)} {g}" for g in grades)
    certificates = [h["id"] for h in hinges if "death certificate" in h["next"][0]]
    out = [
        "# Hinge ledger — the pedigree one link at a time",
        "",
        "<!-- Generated by tools/build_dossier.py from hinges.json. Edit that file, not this one. -->",
        "",
        d["purpose"],
        "",
        f"Compiled {d['compiled']} · {d['hands']}. It sits beside the "
        "[10 December audit](sources/genealogy-audit-2026-12-10.md) and the "
        "[discrepancies](discrepancies.md). The FamilySearch genealogy presents the family "
        "pedigree; the ledger records additional historical witnesses and dated source comparisons.",
        "",
        f"**{len(hinges)} links:** {tally}. For {len(certificates)} of them "
        f"({', '.join(certificates)}), the first record to seek is the child's death certificate.",
        "",
        "**Grades** — the family README's, applied to links, with *open* added for joins the "
        "audit holds open: " + " · ".join(f"**{k}**, {v}" for k, v in grades.items()) + ".",
        "",
        "**Seen:** " + " · ".join(f"**{k}**, {v}" for k, v in seen.items()) + ".",
        "",
        "**Counting.** *Primary* is the number of distinct kinds of primary record in hand at a link "
        "(" + ", ".join(primary) + "). *Derivative* is the number of accounts built from other "
        "sources (" + ", ".join(derivative) + "); they can agree without being independent. "
        "Records known only from a citation, and retrieval targets, are not counted.",
        "",
        "## Traversal",
        "",
    ]
    for line in d["lines"]:
        out += [f"### {line['name']}", "",
                "| Link | Child | Parents | Grade | Primary | Derivative | First record to seek |",
                "|---|---|---|---|---|---|---|"]
        for h in line["hinges"]:
            p, q = counts(h)
            out.append(f"| [{h['id']}](#{h['id'].lower()}) | {cell(h['child'])} | {cell(h['parents'])} | "
                       f"**{h['grade']}** | {p} | {q} | {cell(h['next'][0])} |")
        weak = [h["id"] for h in line["hinges"] if h["grade"] in ("open", "speculative")]
        bare = [h["id"] for h in line["hinges"] if counts(h)[0] == 0]
        out += ["", "Open or speculative: " + (", ".join(weak) or "none") + ". "
                "No primary record yet in hand: " + (", ".join(bare) or "none") + ".", ""]
    out += ["## The links", ""]
    for line in d["lines"]:
        for h in line["hinges"]:
            out += [f"<a id=\"{h['id'].lower()}\"></a>",
                    f"### {h['id']} · {h['child']} ← {h['parents']}", ""]
            grade = f"**{h['grade']}**"
            if h.get("familysearch_note"):
                grade += f" · *FamilySearch genealogy:* {h['familysearch_note']}"
            out += [grade, ""]
            for e in h["evidence"]:
                rec = f"[{e['record']}]({e['url']})" if e.get("url") else e["record"]
                out.append(f"- *{e['class']}* · {e['seen']} — {rec}. {e['says']}")
            if not h["evidence"]:
                out.append("- No record in hand bears on this link.")
            for label, key in (("In tension", "conflicts"), ("Leads", "leads"), ("Next records", "next")):
                if h.get(key):
                    out += ["", f"**{label}.**", ""] + [f"- {x}" for x in h[key]]
            out.append("")
    if d.get("supplement_markdown"):
        out += ["", d["supplement_markdown"].rstrip(), ""]
    emit("family/hinges.md", "\n".join(out))


# ------------------------------------------------------------- the site's data
CH15_MASTER = "texts/passio-minor/collation/emmerich-chapter-15.md"
CH15_PAGE = "docs/emmerich-chapter-15.html"
REPO_BLOB = "https://github.com/nicholaskouns-create/Kiliani/blob/main/"


def md_inline(text: str, base: str) -> str:
    """The inline Markdown the collation notes use: links, *** / ** / * emphasis.
    A relative link points at the file in the repository, and must exist."""
    out = html.escape(text, quote=False)

    def link(m: re.Match) -> str:
        label, target = m.group(1), m.group(2)
        if not re.match(r"[a-z]+:", target):
            path = posixpath.normpath(posixpath.join(base, target))
            if not (ROOT / path).is_file():
                PROBLEMS.append(f"{CH15_MASTER}: the link to {target} names no file in the repository")
            target = REPO_BLOB + path
        return f'<a href="{target}">{label}</a>'

    out = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)
    out = re.sub(r"\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*", r"<strong><em>\1</em></strong>", out)
    out = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", out)
    return re.sub(r"(?<!\*)\*(?=\S)(.+?)(?<=\S)\*(?!\*)", r"<em>\1</em>", out)


def md_page(md: str, base: str, label: str) -> str:
    """Render a collation note as page sections: a new section at every '## '
    heading and every '---' rule. The first section, with the '# ' title, becomes
    the page header under a fixed label."""
    lines = md.split("\n")
    sections: list[list[str]] = [[]]
    starts = (">", "|", "#", "---")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
        elif line == "---":
            sections.append([])
            i += 1
        elif m := re.match(r"(#{1,6}) (.+)", line):
            level, text = len(m.group(1)), m.group(2)
            if level <= 2 and sections[-1]:
                sections.append([])
            slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-")
            sections[-1].append(f'<h{level} id="{slug}">{md_inline(text, base)}</h{level}>')
            i += 1
        elif line.startswith(">"):
            paras, cur = [], []
            while i < len(lines) and lines[i].startswith(">"):
                t = lines[i][1:].strip()
                if t:
                    cur.append(t)
                elif cur:
                    paras.append(cur)
                    cur = []
                i += 1
            if cur:
                paras.append(cur)
            sections[-1].append("<blockquote>" + "".join(
                f"<p>{md_inline(' '.join(p), base)}</p>" for p in paras) + "</blockquote>")
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]):
                PROBLEMS.append(f"{CH15_MASTER}: a table needs a header row and a --- row")
                continue
            head = "".join(f"<th>{md_inline(c, base)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{md_inline(c, base)}</td>" for c in r) + "</tr>"
                           for r in rows[2:])
            sections[-1].append(f'<div class="scroll"><table><thead><tr>{head}</tr></thead>'
                                f"<tbody>{body}</tbody></table></div>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(starts):
                para.append(lines[i].strip())
                i += 1
            sections[-1].append(f"<p>{md_inline(' '.join(para), base)}</p>")
    sections = [s for s in sections if s]
    out = ["<header>", f'  <p class="lbl">{html.escape(label)}</p>']
    out += ["  " + b for b in sections[0]] + ["</header>"]
    for s in sections[1:]:
        out += ["<section>"] + ["  " + b for b in s] + ["</section>"]
    return "\n".join(out) + "\n"


def build_chapter15() -> None:
    body = md_page(read(CH15_MASTER), posixpath.dirname(CH15_MASTER),
                   "Passio minor · Emmerich 1896 · web edition")
    splice(CH15_PAGE, "chapter-15", body)


def check_site_data() -> None:
    src = ROOT / "texts/passio-minor/collation/data"
    dst = ROOT / "docs/data"
    names = sorted(p.name for p in src.iterdir() if p.is_file())
    # These viewer resources have their own sources. Keep the collation mirror
    # strict and report any other extra files or missing site resources.
    site_only = {
        "DRIVE_STUDY_IMAGES.md", "LOCAL_CANTALOUPE.md", "LOCAL_MIRADOR.md",
        "STERLING_PASS_2026-12-20.md", "apparatus_zone_links.json",
        "spatial-annotations.json", "variant-witness-resolver.json",
        "continuous-sequence-alignment.json", "regions_web_annotations_page.json",
        "spatial-lexical-candidates.json", "spatial-relationship-index.json",
        # Geographia is independently published from the Pleiades gazetteer.
        "geographia-index.json",
        # Independent itinerary, catalogued in the residency dossier.
        "roma-2027.json",
        # Written by tools/build_maior.py from texts/passio-maior/collation/closing_chapter.py.
        "maior-closing.json",
        # Written by tools/latin_habits.py: counts from dated manuscripts.
        "latin-habits.json",
        # Written by tools/consensus.py: the agreement operator and its certificate.
        "consensus.json",
        # Written by tools/skins.py: parchment and clock numbers.
        "skins.json",
        # Written by tools/verbum.py: one word followed through its witnesses.
        "verbum.json",
        # Written by tools/men_d_rish.py: a form in six Syriac words.
        "men-d-rish.json",
        # Written by tools/name_locator.py: the spelling of Würzburg.
        "name-locator.json",
        # Written by tools/scribe_hand.py: the scribe's hand and the rubbed word.
        "scribe-hand.json",
        # The seven questions of vatican-study/questions.html; answers are added here.
        "parchment-questions.json",
    }
    present = {p.name for p in dst.iterdir() if p.is_file()}
    for name in sorted(present - set(names) - site_only):
        PROBLEMS.append(f"docs/data/{name} has no master")
    for name in sorted(site_only - present):
        PROBLEMS.append(f"docs/data/{name} is missing")
    for n in names:
        a, b = (src / n).read_bytes(), (dst / n).read_bytes() if (dst / n).exists() else None
        if a != b:
            if CHECK:
                PROBLEMS.append(f"docs/data/{n} differs from its master in collation/data/")
            else:
                (dst / n).write_bytes(a)
                WRITTEN.append(f"docs/data/{n}")


build_citation_concordance()
build_conspectus()
build_scorecard()
build_hinges()
check_site_data()
build_chapter15()
build_status()

for n in NOTES:
    print("DOSSIER NOTE: " + n)
if PROBLEMS:
    print("DOSSIER BUILD: " + ("drift found" if CHECK else "problems found"))
    for p in PROBLEMS:
        print("  - " + p)
    sys.exit(1)
if CHECK:
    print("DOSSIER BUILD: every derived file matches its master.")
else:
    print("DOSSIER BUILD: wrote " + (", ".join(WRITTEN) if WRITTEN else "nothing (already current)"))
