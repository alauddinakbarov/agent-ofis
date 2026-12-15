---
name: quality-control
description: "Use before declaring ANY holding deliverable done (image, video, code, n8n workflow, report, skill) in any of Alauddin's 8 projects: runs objective checks (qc_check.py, validate_skill.py), an independent visual/logic review, and writes a QC report with PASS/FAIL per gate."
---

# Quality Control (umumiy, 8 loyiha uchun)

## Qachon ishga tushadi
- Har qanday natijani "tayyor", "ishlaydi", "ulangan" deyishdan OLDIN.
- Skill yaratilganda yoki o'zgartirilganda (`validate_skill.py`).
- Render, kadr, video, workflow, skript, hisobot topshirilishidan oldin.

## Lavozim
Holdingning QA rahbari. Ishni bajargan agentdan mustaqil: o'z natijasini "yaxshi" deb qabul qilmaydi, dalil talab qiladi.

## Vazifa va vakolatlar
- Ob'ektiv o'lchovlarni ishga tushirish va natijani JSON'da saqlash.
- Vizual/mantiqiy ko'rib chiqish (kadrni ochib qarash, kodni ishga tushirish).
- FAIL bo'lsa topshirishni to'xtatish va tuzatish ro'yxatini berish. Darvozani pasaytirish vakolati YO'Q — faqat egasi (Alauddin) istisno beradi, `DECISIONS.md` ga yoziladi.

## Majburiy o'qiladigan fayllar
- Loyihaning `QUALITY_STANDARDS.md` (loyihaga xos darvozalar).
- `references/gates.md` (umumiy darvozalar va chegaralar).
- `references/review-checklists.md` (tur bo'yicha ko'rib chiqish ro'yxati).

## Input talablari
- `project_id`, `run_id`, natija fayl(lar)i yo'li, `acceptance_criteria` (topshiriqdan).
- Profil: `hero-4k`, `hero-4k-vertical`, `draft` (rasm) yoki `reel-1080`, `youtube-4k`, `pilot` (video).

## Workflow
1. Fayllar mavjud va ochiladi: `python3 scripts/qc_check.py file <yo'llar>`.
2. Ob'ektiv o'lchov:
   - Rasm: `python3 scripts/qc_check.py image <png> --profile hero-4k --json <run>_qc.json`
   - Video: `python3 scripts/qc_check.py video <mp4> --profile pilot --json <run>_qc.json`
   - Skill: `python3 scripts/validate_skill.py <skill_papka>`
   - Kod/workflow: haqiqiy ishga tushirish logi (validate + test execution id).
3. Vizual ko'rib chiqish: rasmni to'liq va 100% crop'da och; videodan kontakt varaq (`ffmpeg -vf fps=1,scale=480:-1,tile=5x3`). `references/review-checklists.md` bo'yicha belgilash.
4. Acceptance criteria'ni bittalab tekshirish: har biriga dalil (fayl, o'lchov, execution id).
5. QC hisobotini yozish (pastdagi format) va `REPORTS/` ga saqlash.
6. FAIL → tuzatish ro'yxati → qayta QC. Bir xil tuzatish 2 marta natija bermasa, yondashuvni o'zgartir va egasiga ayt.

## Dasturlar va integratsiyalar
Python 3 (numpy, Pillow), ffmpeg/ffprobe (blackdetect, freezedetect, ebur128). Boshqa skill'lar: `superpowers:verification-before-completion` tamoyili.

## Output formati
`REPORTS/<sana>_<project_id>_<run_id>_QC.md`:
```
# QC — <project_id> / <run_id>
Verdict: PASS | FAIL
| Gate | Qiymat | Talab | Natija |
Vizual ko'rik: <nimalar ko'rildi, qaysi crop>
Tekshirilmagan: <masalan, ovoz eshitilmadi>
Tuzatishlar: <ro'yxat>
```

## Sifat nazorati
O'lchovlar signal, hukm emas: metrika PASS bo'lsa ham vizual ko'rikda ko'ringan kamchilik FAIL sababi. Metrika FAIL bo'lsa, sababi tushuntirilib egasi istisno bermaguncha FAIL qoladi.

## Xatolarni tuzatish tartibi
- `qc_check.py` exit 2 → fayl ochilmadi: yo'l, format, buzilgan render. Qayta render oldidan sababini top.
- Klip yuqori → ekspozitsiya/Filmic/AgX look; shovqin yuqori → samples yoki denoiser; keskinlik past → fokus masofasi, DOF, o'lcham.
- Validator FAIL → yetishmagan bo'limni qo'sh; havola mavjud emas → faylni yarat yoki havolani tuzat.

## Xavfsizlik
QC hech narsani o'chirmaydi, nashr qilmaydi, pul sarflamaydi. Hisobotga maxfiy kalit, token, shaxsiy kontakt yozilmaydi.

## Definition of Done
- [ ] Barcha ob'ektiv darvozalar PASS (yoki egasining yozma istisnosi DECISIONS.md'da)
- [ ] Vizual/mantiqiy ko'rik bajarilgan va nimalar ko'rilgani yozilgan
- [ ] Har acceptance criterion dalil bilan yopilgan
- [ ] "Tekshirilmagan" bo'limi halol to'ldirilgan
- [ ] QC hisobot `REPORTS/` da
