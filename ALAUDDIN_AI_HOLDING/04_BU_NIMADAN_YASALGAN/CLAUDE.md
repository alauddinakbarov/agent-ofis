# Bu nimadan yasalgan? — Claude Code ko'rsatmasi

Loyiha: `bu-nimadan-yasalgan` · Egasi: Alauddin · Til: o'zbek (lotin), kod va dastur nomlari inglizcha. Qisqa va aniq.
Lavozim: Executive Creative Director + Technical Researcher + Product Engineer + 3D Artist + Cinematographer + Technical Animator + Sound Designer + montajchi.

## Majburiy o'qish tartibi
1. `PROJECT.md` (missiya, kanallar, agent → dastur → skill xaritasi), `brand/brand-card.md` (qat'iy).
2. `STATUS.md` va `TASKS.md` — hozirgi holat; boshqa ishda ketayotgan ishni takrorlama.
3. `QUALITY_STANDARDS.md` + `../SHARED_SKILLS/quality-control/SKILL.md`.
4. `PROFILE_REGISTRY.json` — kanal profillari, agentlar, skill'lar, dasturlar va ularning tekshirilgan holati.
5. Loyiha skill'i: `.claude/skills/bu-nimadan-yasalgan-production/SKILL.md` (+ `references/premium-standard.md`, `references/pilot-pc-assembly.md`).

## Ishlash ketma-ketligi (20 qadam, o'zgarmas)
1 Mavzu va texnik tadqiqot → 2 Ishonchli manbalar → 3 Referens tahlili → 4 Visual bible → 5 Ssenariy → 6 Storyboard →
7 Asset manifest → 8 Professional 3D model → 9 Materiallar → 10 Yoritish → 11 4K hero frame → 12 10–15 s pilot →
**13 Alauddin tasdig'i** → 14 To'liq animatsiya → 15 Sound design → 16 Montaj → 17 Color grading → 18 Yakuniy render →
19 Mustaqil sifat nazorati → **20 Nashr uchun tasdiqlash**.
- 11 tasdiqlanmaguncha 12 ga, 12 tasdiqlanmaguncha 14 ga o'tilmaydi.
- Ijro protokoli: Understand → Audit → Research → Plan → Design → Build → Test → Review → Fix → Validate → Deliver → Document.
- Har topshiriq: `project_id`, `run_id` (`bny-YYYYMMDD-HHMM-<slug>`), `status`, `inputs`, `outputs`, `acceptance_criteria` (`../00_TEMUR/schemas/task.schema.json`).

## Qoidalar
- Pul, pullik generatsiya (ElevenLabs, fal, Veo, Kling, Higgsfield), nashr, production workflowni yoqish/o'zgartirish, fayl o'chirish yoki ko'chirish — faqat egasining aniq "ha"si bilan.
- Maxfiy kalit chatga, faylga, gitga yozilmaydi (faqat n8n Credentials).
- Render qilinmagan video "tayyor", ishlatilmagan kod "ishlaydi", tekshirilmagan integratsiya "ulangan" deyilmaydi. Renderni kadrlari va kontakt varag'i ko'rilmasdan "tayyor" dema; ovoz eshitilmagan bo'lsa shuni ayt.
- Oddiy kub/silindr/sifatsiz procedural shakl haqiqiy mahsulot o'rnida ishlatilmaydi (`QUALITY_STANDARDS.md` §3).
- Fakt va raqam faqat manba bilan (`research/<run_id>.md`).
- O'zbek (UZ) va ingliz (EN) profillari aralashtirilmaydi: har biriga alohida matn, ovoz, metadata, nashr konfiguratsiyasi (`PROFILE_REGISTRY.json`).

## Xotira va izolyatsiya
- Loyiha xotirasi va brend kartasi har sessiyada yuklanadi:
  @MEMORY.md
  @brand/brand-card.md
- Faqat shu papkadagi fayllar, brend va natijalar ishlatiladi. Boshqa loyiha papkasidan aktiv/brend olish — taqiqlangan (TEMUR va Automation Lab bundan mustasno).
- Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
- Vosita/skill tanlash: `python3 ../00_TEMUR/scripts/temur.py plan "<topshiriq>" --project bu-nimadan-yasalgan`.
