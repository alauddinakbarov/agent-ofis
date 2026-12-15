#!/usr/bin/env python3
"""Lint a Claude Code SKILL.md against the holding's skill architecture.

Checks: YAML frontmatter (name, description), name == folder name, the 13 required
sections, every referenced relative path (references/..., scripts/...) exists,
size budget, and no secrets. Usage: validate_skill.py <skill_dir_or_SKILL.md>...
Exit 0 when all skills pass.
"""
import re
import sys
from pathlib import Path

REQUIRED = [  # (label, regex matched against "## " headings, case-insensitive)
    ("Qachon ishga tushadi", r"qachon"),
    ("Lavozim", r"lavozim"),
    ("Vazifa va vakolat", r"vazifa|vakolat"),
    ("Majburiy o'qiladigan fayllar", r"majburiy"),
    ("Input talablari", r"input|kirish"),
    ("Workflow", r"workflow|ish tartibi"),
    ("Dasturlar va integratsiyalar", r"dastur|integratsiya"),
    ("Output formati", r"output|chiqish"),
    ("Sifat nazorati", r"sifat"),
    ("Xatolarni tuzatish", r"xato"),
    ("Xavfsizlik", r"xavfsizlik"),
    ("Definition of Done", r"definition of done|dod"),
]
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-|ghp_[A-Za-z0-9]{20,}|"
                    r"-----BEGIN [A-Z ]*PRIVATE KEY|[A-Za-z0-9]{32}(?=['\"]\s*\}))")
REF = re.compile(r"`((?:references|scripts|assets|tests)/[^`\s]+)`")


def check(path):
    p = Path(path).resolve()
    f = p / "SKILL.md" if p.is_dir() else p
    d = f.parent
    errs = []
    if not f.exists():
        return [f"{f}: yo'q"]
    t = f.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m:
        errs.append("frontmatter yo'q")
    else:
        fm = m.group(1)
        name = re.search(r"^name:\s*\"?([^\"\n]+)\"?", fm, re.M)
        desc = re.search(r"^description:\s*(.+)", fm, re.M)
        if not name:
            errs.append("frontmatter: name yo'q")
        elif name.group(1).strip() != d.name:
            errs.append(f"name '{name.group(1).strip()}' != papka '{d.name}'")
        if not desc or len(desc.group(1)) < 40:
            errs.append("frontmatter: description yo'q yoki juda qisqa")
        elif len(desc.group(1)) > 1024:
            errs.append("description 1024 belgidan uzun")
    heads = [h.lower() for h in re.findall(r"^##\s+(.+)$", t, re.M)]
    for label, rx in REQUIRED:
        if not any(re.search(rx, h) for h in heads):
            errs.append(f"bo'lim yo'q: {label}")
    for ref in sorted(set(REF.findall(t))):
        if not (d / ref.rstrip("/")).exists():
            errs.append(f"havola mavjud emas: {ref}")
    if len(t.splitlines()) > 500:
        errs.append(f"SKILL.md juda uzun ({len(t.splitlines())} qator > 500): references/ ga ajrat")
    if SECRET.search(t):
        errs.append("maxfiy kalitga o'xshash qator bor")
    return errs


def main():
    bad = 0
    for a in sys.argv[1:]:
        e = check(a)
        q = Path(a).resolve()
        name = q.name if q.is_dir() else q.parent.name
        if e:
            bad += 1
            print(f"FAIL {name}")
            for x in e:
                print("   -", x)
        else:
            print(f"PASS {name}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
