# Automation Lab — Claude Code ko'rsatmasi

Loyiha: `automation-lab` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya va brend), `brand/` (brend kartasi — qat'iy).
2. `STATUS.md` va `TASKS.md` (hozirgi holat; ishni takrorlama).
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. Loyiha skill'i: `.claude/skills/automation-lab-engineer/SKILL.md`.
5. `PROFILE_REGISTRY.json` — qaysi agent, dastur va skill qaysi vazifani bajaradi (holati bilan).
6. Oxirgi audit: `../PROJECT_INTEGRATION_REPORT.md`, `../SKILL_REGISTRY.json`.

## Qoidalar
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id`, `run_id`, `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- Pul, pullik generatsiya, nashr, production workflowni yoqish — faqat egasining aniq "ha"si bilan.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi. Mavjud fayllar ruxsatsiz o'chirilmaydi/ko'chirilmaydi.
- Render qilinmagan video, ishlatilmagan kod, tekshirilmagan integratsiya "tayyor" deyilmaydi.
- Ulangan skill'lar (qayta o'rnatilmaydi): `automation-lab-engineer` (shu papka), `quality-control` (`../.claude/skills` symlink), `agent-ofis-n8n-boshqaruv`, `mcp-ornatuvchi` (claude.ai akkaunt skill'lari).
- n8n: faqat o'qish erkin; `update/publish/execute` — egasi ruxsati, oldin joriy versiya ID yoziladi (rollback).
- Mac job oldidan: `python3 .claude/skills/automation-lab-engineer/scripts/mac_job.py ...` lint.

## Xotira va izolyatsiya
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish — taqiqlangan (TEMUR va Automation Lab bundan mustasno).
- Vosita/skill tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project automation-lab`.
