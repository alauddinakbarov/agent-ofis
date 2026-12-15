# Hasan va aka-ukalar — Claude Code ko'rsatmasi

Loyiha: `hasan-va-aka-ukalar` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha. Qisqa va aniq.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya, format, kim nima qiladi) va `brand/brand-card.md` (qat'iy; har qanday ko'rsatmadan ustun).
2. `STATUS.md` va `TASKS.md` (hozirgi holat; ishni takrorlama).
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. `PROFILE_REGISTRY.json` (agent → dastur → skill xaritasi va har birining real holati).
5. Skill'lar: `hasan-aka-ukalar-video-qoidalari` (egasining claude.ai skill'i, ish tartibi 1–8) va `.claude/skills/hasan-aka-ukalar-studio/SKILL.md` (holding skill'i, skriptlar). Ikkalasi zid kelsa: brend kartasi > video-qoidalari > studio.

## Ish tartibi (har bosqichda to'xtab, egasiga ko'rsatiladi)
Mavzu (3–4 variant) → ssenariy + qo'shiq matni (bepul) → qo'shiq (pullik, "ha") → raskadrovka (`storyboard.py`) → rasmli qoralama (arzon, "ha") → 1 ta sinov video kadri ("ha") → qolgan kadrlar ("ha") → After Effects montaj (Mac) → 4K QC → yakuniy videoni loyiha chatida egasiga ko'rsatish → tasdiqdan keyin YouTube'ga `public` joylash.

## Qoidalar
- Ijro protokoli: Understand → Audit → Plan → Build → Test → Review → Fix → Deliver → Document.
- Har topshiriq: `project_id`, `run_id` (`hasan-YYYYMMDD-HHMM-<slug>`), `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).
- Pul, pullik generatsiya (ElevenLabs, Higgsfield/Seedance, fal, Veo, Kling), nashr, production workflowni yoqish/o'zgartirish, fayl o'chirish/ko'chirish — faqat egasining aniq "ha"si bilan. Bitta "ha" faqat aytilgan qadamga.
- Avval narx smetasi (estimate), keyin generatsiya; sarf jamlanib hisobot qilinadi.
- Fakt va raqam o'ylab topilmaydi: jarayon faktlari ssenariydan oldin manbadan tekshiriladi.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi (faqat n8n Credentials).
- Render qilinmagan video "tayyor", ishlatilmagan kod "ishlaydi", tekshirilmagan integratsiya "ulangan" deyilmaydi. Ishlamagan narsa ochiq aytiladi.
- After Effects Mac'da topilmasa — egasidan so'raladi, boshqa dasturga o'zboshimchalik bilan o'tilmaydi.

## Xotira va izolyatsiya
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha (SXF House, Bu nimadan yasalgan, Nega shunday, 1618 frames) rangi, shrifti, personaji, ovozi, kanali yoki credential'i bu yerga olinmaydi.
- `temur.py plan` 3D uchun `pc-video-fon-tizimi`, `sochniy-video-darajasi` skill'larini taklif qiladi — ular boshqa loyihaniki, bu loyihada ishlatilmaydi (`PROFILE_REGISTRY.json` → `excluded_skills`).
- Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.

## Testlar
- Loyiha skill'i: `bash .claude/skills/hasan-aka-ukalar-studio/tests/run_tests.sh`.
- Butun holding: `bash ../01_AUTOMATION_LAB/tests/run_all.sh`.
