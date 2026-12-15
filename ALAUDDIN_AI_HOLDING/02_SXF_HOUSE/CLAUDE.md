# SXF HOUSE — Claude Code ko'rsatmasi

Loyiha: `sxf-house` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya va brend), `brand/` (brend kartasi — qat'iy).
2. `STATUS.md` va `TASKS.md` (hozirgi holat; ishni takrorlama).
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. Loyiha skill'i: `.claude/skills/sxf-house-studio/SKILL.md`.

## Qoidalar
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id`, `run_id`, `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- Pul, pullik generatsiya, nashr, production workflowni yoqish — faqat egasining aniq "ha"si bilan.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi. Mavjud fayllar ruxsatsiz o'chirilmaydi/ko'chirilmaydi.
- Render qilinmagan video, ishlatilmagan kod, tekshirilmagan integratsiya "tayyor" deyilmaydi.
- Mavjud skill'lar: chizmadan-renderga, sayt-dizayn-didi, scroll-tur-sayt.

## Xotira va izolyatsiya
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish — taqiqlangan (TEMUR va Automation Lab bundan mustasno).
- Vosita/skill tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project sxf-house`.
