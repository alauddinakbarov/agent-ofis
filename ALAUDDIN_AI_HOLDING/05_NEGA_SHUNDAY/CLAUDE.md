# Nega shunday? — Claude Code ko'rsatmasi

Loyiha: `nega-shunday` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya va brend), `brand/` (brend kartasi — qat'iy).
2. `STATUS.md` va `TASKS.md` (hozirgi holat; ishni takrorlama).
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. Loyiha skill'i: `.claude/skills/nega-shunday-physics/SKILL.md`.
5. `AGENTS.md` (12 agent → dastur → skill xaritasi), `PROFILE_REGISTRY.json` (profil, credential, navbat ID'lari).
6. Uslub va reja: `brand/visual-bible.md`, `brand/sound-bible.md`, `production/content-strategy.md`, `production/calendar-30d.csv`, `research/topics-30.md`.

## Qoidalar
- Ishlab chiqarish pipeline (egasi, 15-dek, qat'iy): 3D obyektlar Blender'da (`production/ns-pilot-01-muz/v2/ns01_v3.py` namunasi), montaj+FX After Effects'da (`v2/build_ae3.py` → .jsx → Mac navbati `run_build.py`). Python/PIL kompozit faqat qoralama.
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id`, `run_id`, `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- Pul, pullik generatsiya, nashr, production workflowni yoqish — faqat egasining aniq "ha"si bilan.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi. Mavjud fayllar ruxsatsiz o'chirilmaydi/ko'chirilmaydi.
- Render qilinmagan video, ishlatilmagan kod, tekshirilmagan integratsiya "tayyor" deyilmaydi.
- Mavjud skill'lar: nega-shunday-reels-qoidalari, sochniy-video-darajasi (qayta o'rnatilmaydi, `AGENTS.md` dagi xarita bo'yicha chaqiriladi).
- Brend va navbat izolyatsiyasi: autoposter 1618 Frames bilan umumiy workflow, lekin Nega shunday faqat `NS:` tugunlari, o'z credential'i va `Nega shunday — queue` jadvali bilan ishlaydi. 1618 jadvaliga yoki credential'iga tegilmaydi.
- Ilmiy da'vo: so'zma-so'z iqtibos + URL `script.md` da; manbasiz raqam yo'q.
- Mac Blender MCP'da boshqa loyiha sahnasi ochiq bo'lishi mumkin: unga tegma; 3D ishlarni bulut bpy yoki alohida .blend faylda qil.

## Xotira va izolyatsiya
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish — taqiqlangan (TEMUR va Automation Lab bundan mustasno).
- Vosita/skill tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project nega-shunday`.
