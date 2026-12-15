#!/usr/bin/env python3
"""Har loyihaga MEMORY.md (loyiha xotirasi) yaratadi va CLAUDE.md ga @import bo'limini qo'shadi.
Idempotent, faqat yaratadi/qo'shadi: mavjud MEMORY.md ustidan yozmaydi, CLAUDE.md'dagi matnni o'chirmaydi."""
import json, pathlib, sys
ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
reg = json.loads((ROOT / "00_TEMUR/registry/projects.json").read_text())["projects"]
MARK = "## Xotira va izolyatsiya"
for p in reg:
    d = ROOT / p["dir"]
    if not d.is_dir():
        continue
    mem = d / "MEMORY.md"
    if not mem.exists():
        mem.write_text(f"""# {p['name']} — loyiha xotirasi

Faqat shu loyihaga tegishli, TEKSHIRILGAN faktlar. Har yozuv: sana + manba. Taxmin yozilmaydi.
Har topshiriq oxirida yangilanadi (xato → sabab → yangi qoida/test → saboq).

## Doimiy faktlar
- Missiya: {p['mission']}
- Kanallar: {', '.join(p['channels']) or '—'}
- n8n workflow/jadval: {', '.join(p['n8n']) or '—'}
- Loyiha skill'i: `{p['skill']}`; mavjud skill'lar: {', '.join(p.get('existing_skills', [])) or '—'}

## Qarorlar
- To'liq ro'yxat: `DECISIONS.md`.

## Saboqlar (xato → qoida)
- (hali yo'q)

## Izolyatsiya
Bu loyihada faqat `brand/brand-card.md` ishlatiladi. Boshqa loyihalarning brend belgilari (ro'yxati: `../00_TEMUR/registry/projects.json` → brand_tokens) bu papkada uchramasligi kerak.
Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
""")
        print("created", mem.relative_to(ROOT))
    cm = d / "CLAUDE.md"
    if cm.exists() and MARK not in cm.read_text():
        with cm.open("a") as f:
            f.write(f"""
{MARK}
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish — taqiqlangan (TEMUR va Automation Lab bundan mustasno).
- Vosita/skill tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project {p['id']}`.
""")
        print("appended", cm.relative_to(ROOT))
