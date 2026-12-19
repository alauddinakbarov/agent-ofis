# 1618 Frames — Claude Code ko'rsatmasi

Loyiha: `1618-frames` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha.
Turi: **premium kreativ agentlik** (CGI commercial, 3D product animation, motion). 2026-12-15 dan eski "AI-art Instagram" pozitsiyasi o'rniga.

## Majburiy o'qish tartibi
1. `PROJECT.md` — missiya, 16 bosqichli jarayon, **agent → dastur → skill xaritasi**.
2. `brand/` — brend kartasi (qat'iy). Hozirgi karta eski davrga tegishli; yangi brand bible tasdiqlangach shu papkaga yoziladi.
3. `STATUS.md` va `TASKS.md` — hozirgi holat, integratsiyalar testi; ishni takrorlama.
4. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
5. `PROFILE_REGISTRY.json` — qaysi profil bor, qaysi credential, kim boshqaradi.
6. Skill'lar: `PROJECT.md` xaritasidagi mos skill; φ kompozitsiya uchun `.claude/skills/frames-1618-art/` (`phi_grid.py`).

## Qoidalar
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id=1618-frames`, `run_id=phi-YYYYMMDD-HHMM-<slug>`, `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- **Alauddinning aniq "ha"sisiz qilinmaydi:** pul sarflash, pullik generatsiya (Higgsfield, fal, Veo, Kling, ElevenLabs), mijozga yuborish, ijtimoiy tarmoqqa nashr, Autoposter yoki boshqa production workflowni yoqish/o'zgartirish, fayl o'chirish/ko'chirish.
- Ruxsat so'rovi bitta paragrafda: nima, qaysi vosita, nechta, taxminiy narx (kredit/USD), qayerga.
- Arzon ko'rinadigan AI video premium reklama sifatida qabul qilinmaydi. Asosiy ishlab chiqarish — Blender Cycles CGI (barcha 3D obyektlar Blender'da), montaj va compositing — Adobe After Effects (DaVinci emas); AI generatsiya faqat moodboard/konsept yoki tasdiqlangan yordamchi qatlam sifatida.
- Mijozlarning shaxsiy profillari faqat alohida yozma ruxsat bilan boshqariladi (`PROFILE_REGISTRY.json` → `client_profiles_policy`).
- Fakt va raqam o'ylab topilmaydi: manbasiz bo'lsa "tekshirilmagan".
- Maxfiy kalit chatga, faylga, gitga yozilmaydi (faqat n8n Credentials).
- Render qilinmagan video "tayyor", ishlatilmagan kod "ishlaydi", tekshirilmagan integratsiya "ulangan" deyilmaydi.

## Ijro muhiti
- Claude Project chati: reja, matn, tekshiruv; topshiriq `holding_topshiriqlar` (TW0JyjDFydqLdVcb) ga yoziladi.
- Mac: `mac_navbat` (jsxRYankWBUfVZyL) → worker → Blender/ffmpeg/Python/Remotion yoki `holding_run.py --project 1618-frames` (Claude Code) → natija Google Drive'ga. 2026-12-15 marshrut testi PASS (`STATUS.md`).
- Mac'dagi repo nusxasi `~/AgentOfis/holding` faqat `git pull` dan keyin bu fayllarni ko'radi.

## Xotira va izolyatsiya
- Har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish taqiqlangan (TEMUR, Automation Lab va SHARED_SKILLS bundan mustasno).
- Boshqa loyiha brend skill'lari bu yerda ishlatilmaydi (ro'yxat `PROJECT.md` da).
- Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
- Vosita tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project 1618-frames` — natijasini `PROJECT.md` xaritasi bilan solishtir.
