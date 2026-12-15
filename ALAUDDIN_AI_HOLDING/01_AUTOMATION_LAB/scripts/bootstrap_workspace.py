#!/usr/bin/env python3
"""ALAUDDIN AI HOLDING workspace bootstrap.

Idempotent and non-destructive: creates only missing folders and files.
Never overwrites, moves or deletes anything. Safe to run on the Mac Desktop:

    python3 bootstrap_workspace.py --root ~/Desktop/ALAUDDIN_AI_HOLDING

Exit code 0 = structure complete. Prints what was created and what was kept.
"""
import argparse
import json
import sys
from pathlib import Path

TOP_DIRS = ["SHARED_SKILLS", "SHARED_TOOLS", "SHARED_ASSETS", "INTEGRATIONS", "REPORTS", "BACKUPS"]
PROJECT_DIRS = [".claude/skills", "brand", "references", "research", "assets", "scripts",
                "production", "tests", "output", "reports"]
PROJECT_FILES = ["CLAUDE.md", "AGENTS.md", "PROJECT.md", "ROADMAP.md", "STATUS.md", "TASKS.md",
                 "QUALITY_STANDARDS.md", "DECISIONS.md"]

# Project specific quality gates (added on top of SHARED_SKILLS/quality-control).
GATES = {
    "temur": ["Har topshiriqda project_id, run_id, status, inputs, outputs, acceptance_criteria bor",
              "Har yakunlangan run uchun REPORTS/ da hisobot bor",
              "Pullik/nashr/qaytarib bo'lmaydigan qadamlar egasining aniq 'ha'si bilan"],
    "automation-lab": ["Skript kamida bir marta ishga tushirilgan va natijasi yozilgan",
                       "n8n workflow o'zgarishi: validate -> test -> keyin publish (egasi ruxsati bilan)",
                       "Maxfiy kalit kodda, logda, gitda yo'q"],
    "sxf-house": ["Geometriya chizmaga mos (AI faqat material va yorug'likni o'zgartiradi)",
                  "Har render real foto bilan bir tomondan solishtirilgan",
                  "Vizualizatsiya deb belgilangan; dizayn loyihasi yo'q interyer 'dizayn namunasi'"],
    "ai-architecture": ["Kulrang model chizmadan, o'lchamlar metrda tekshirilgan",
                        "Kamera bino ichida emas (qora/kulrang kadr yo'q)",
                        "Nima chizmadan, nima fotodan, nima taxmin — hisobotda"],
    "bu-nimadan-yasalgan": ["Hero frame 3840x2160 (yoki 2160x3840), klip <1%, keskinlik testi o'tgan",
                            "Har 2 s da yangi tasvir/burchak; raqamlar manbali",
                            "Render qilinmagan video 'tayyor' deyilmaydi; ovoz eshitilmagan bo'lsa aytiladi"],
    "nega-shunday": ["Qog'oz-chizma uslubi, 1:1 real obyekt, 2D kamerasi qimirlamaydi",
                     "Har fakt manbali (USGS, NASA, OpenStax, HyperPhysics)",
                     "Kadr <=2.8 s, xavfsiz zona: tepa 270, past 672, yon 65 px"],
    "1618-frames": ["Phi/oltin nisbat kompozitsiyasi aniq ko'rinadi",
                    "Caption'da model nomi va 'AI' belgisi bor",
                    "Navbatga faqat egasi tasdiqlagan media"],
    "hasan-va-aka-ukalar": ["Hech bir personajning ko'zi ko'rinmaydi",
                            "Yakuniy fayl 4K, ekranda subtitr yo'q",
                            "Brend ranglari #F4B93E #4FA3E0 #6CC04A #FFF4E0 #4A2E1A"],
}


def tpl(p, fname):
    name, pid, skill = p["name"], p["id"], p["skill"]
    n8n = ", ".join(p.get("n8n", [])) or "—"
    ch = "\n".join(f"- {c}" for c in p.get("channels", [])) or "- (kanal yo'q)"
    ex = ", ".join(p.get("existing_skills", [])) or "—"
    gates = "\n".join(f"- [ ] {g}" for g in GATES.get(pid, []))
    t = {
        "CLAUDE.md": f"""# {name} — Claude Code ko'rsatmasi

Loyiha: `{pid}` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya va brend), `brand/` (brend kartasi — qat'iy).
2. `STATUS.md` va `TASKS.md` (hozirgi holat; ishni takrorlama).
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. Loyiha skill'i: `.claude/skills/{skill}/SKILL.md`.

## Qoidalar
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id`, `run_id`, `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- Pul, pullik generatsiya, nashr, production workflowni yoqish — faqat egasining aniq "ha"si bilan.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi. Mavjud fayllar ruxsatsiz o'chirilmaydi/ko'chirilmaydi.
- Render qilinmagan video, ishlatilmagan kod, tekshirilmagan integratsiya "tayyor" deyilmaydi.
- Mavjud skill'lar: {ex}.
""",
        "AGENTS.md": f"""# {name} — agentlar

Bu fayl boshqa AI agentlar (Codex, n8n agentlari) uchun. Asosiy qoidalar `CLAUDE.md` da.

- Kirish nuqtasi: TEMUR (`../00_TEMUR`). Topshiriq TEMUR orqali `run_id` bilan keladi.
- n8n workflowlar: {n8n}
- Natija `output/<run_id>/`, hisobot `reports/<run_id>.md`, umumiy nusxa `../REPORTS/`.
- Sifat nazorati: `../SHARED_SKILLS/quality-control` (`qc_check.py`).
""",
        "PROJECT.md": f"""# {name}

**Missiya:** {p['mission']}

## Kanallar
{ch}

## Brend
Brend kartasi `brand/` papkasida. Karta bilan zid kelgan har qanday ko'rsatmada karta ustun.

## Bog'liq resurslar
- n8n: {n8n}
- Mavjud skill'lar: {ex}
""",
        "ROADMAP.md": f"""# {name} — yo'l xaritasi

## Hozir
- [ ] Skill `{skill}` ni real topshiriqda sinash

## Keyin
- [ ] Natijalar tahlili asosida skill'ni yangilash
""",
        "STATUS.md": f"""# {name} — holat

| Sana | run_id | Holat | Izoh |
|---|---|---|---|
| 2026-12-15 | init | done | Workspace yaratildi (bootstrap) |
""",
        "TASKS.md": f"""# {name} — vazifalar

Format: `- [ ] <run_id> | <vazifa> | acceptance: <mezon>`
""",
        "QUALITY_STANDARDS.md": f"""# {name} — sifat standarti

Umumiy darvozalar: `../SHARED_SKILLS/quality-control/SKILL.md`.

## Loyihaga xos darvozalar
{gates}
""",
        "DECISIONS.md": f"""# {name} — qarorlar jurnali

| Sana | Qaror | Sabab | Kim |
|---|---|---|---|
""",
    }
    return t[fname]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--registry", default=None)
    a = ap.parse_args()
    root = Path(a.root).expanduser()
    reg = Path(a.registry) if a.registry else root / "00_TEMUR/registry/projects.json"
    projects = json.loads(reg.read_text())["projects"]
    created, kept = [], []

    def mkdir(d):
        (kept if d.exists() else created).append(str(d.relative_to(root)) + "/")
        d.mkdir(parents=True, exist_ok=True)

    def mkfile(f, text):
        if f.exists():
            kept.append(str(f.relative_to(root)))
        else:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            created.append(str(f.relative_to(root)))

    root.mkdir(parents=True, exist_ok=True)
    for d in TOP_DIRS:
        mkdir(root / d)
    for p in projects:
        pr = root / p["dir"]
        for d in PROJECT_DIRS:
            mkdir(pr / d)
        for f in PROJECT_FILES:
            mkfile(pr / f, tpl(p, f))
    print(f"created={len(created)} kept={len(kept)}")
    for c in created:
        print("  +", c)
    # verify
    missing = [f"{p['dir']}/{f}" for p in projects for f in PROJECT_FILES + PROJECT_DIRS
               if not (root / p["dir"] / f).exists()]
    missing += [d for d in TOP_DIRS if not (root / d).exists()]
    if missing:
        print("MISSING:", missing)
        sys.exit(1)
    print("STRUCTURE_OK")


if __name__ == "__main__":
    main()
