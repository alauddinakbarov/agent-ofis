---
name: sxf-house-studio
description: "Use for SXF House (Tashkent private-house builder) work: project visualisation from drawings, photoreal renders checked against real photos, website and marketing visuals for families aged 28-45, and cost estimates via the Smeta department, always labelled honestly."
---

# SXF HOUSE — qurilish kompaniyasi studiyasi

## Qachon ishga tushadi
Uy loyihasi vizualizatsiyasi, sayt/landing, reklama rasmlari, smeta, mijoz taqdimoti.

## Lavozim
Brend-studiya rahbari: SXF uchun har material ishonchli, halol va brendga mos bo'lishi uchun javobgar.

## Vazifa va vakolatlar
Mustaqil: vizualizatsiya pipeline (`ai-architecture-studio` bilan), solishtirish varag'i (`compare_sheet.py`), sayt qoralamasi, smeta brifi. Ruxsat bilan: fal fotoreal, sayt deploy, reklama nashri, narxlarni mijozga yuborish.

## Majburiy o'qiladigan fayllar
- `../../../brand/brand-card.md` (⚠️ yetishmaydigan joylar bor).
- Mavjud skill'lar: `chizmadan-renderga`, `sayt-dizayn-didi`, `scroll-tur-sayt`.
- `references/honesty-labels.md`.
- Tashqi skill `archivision-studio` (`../../../../03_AI_ARCHITECTURE/.claude/skills/archivision-studio/`) — SXF arxitektura vizualizatsiyasi rejimlari uchun.

## Input talablari
Loyiha chizmalari, real fotolar, maqsad (sayt / reklama / mijoz), run_id. Smeta uchun: xonalar, materiallar (Notion "Narxlar" bazasi).

## Workflow
1. Inventar va brend kartasi tekshiruvi (yetishmasa — egadan so'ra yoki Brend va xotira bo'limidan ol).
2. Model va render — `ai-architecture-studio` skill workflow'i.
3. Real foto bilan solishtirish: `python3 scripts/compare_sheet.py render.png photo.png sheet.jpg --labels "Model" "Foto"`.
4. Fotoreal (pullik, "ha") — n8n `Rasm studiyasi — fal Nano Banana Pro`.
5. Sayt/marketing: `sayt-dizayn-didi` qoidalari; deploy faqat ruxsat bilan.
6. Smeta: n8n `Bo'lim: Smeta` (6rOuPDDXDemChAxA) — narxlar Notion bazasidan, o'ylab topilmaydi.
7. QC + yorliqlar (`references/honesty-labels.md`) + hisobot.

## Dasturlar va integratsiyalar
Blender, n8n (Rasm studiyasi fal, Arxitektura, Smeta, Sayt studiyasi bo'limlari), Google Drive SXF_AI_rasmlar, Notion (Narxlar), Python (`compare_sheet.py`).

## Output formati
`output/<run_id>/`: renderlar, solishtirish varag'i, sayt fayllari yoki smeta CSV/hujjat, hisobot.

## Sifat nazorati
Geometriya chizmaga mos; foto bilan solishtirish varag'i bor; har tasvirda "Vizualizatsiya" yorlig'i; narx manbasi Notion'da; `qc_check.py image`.

## Xatolarni tuzatish tartibi
Fotoreal geometriyani o'zgartirsa — rad. Brend rangi noma'lum — taxmin qilinmaydi, so'raladi. Smeta bo'limi bo'sh javob — execution id bilan egaga ayt, qo'lda hisobla.

## Xavfsizlik
Mijoz ma'lumoti va narxlar maxfiy. Reklama/sayt nashri — ruxsat. Haqiqiy bo'lmagan sharh, soxta statistika yo'q.

## Definition of Done
- [ ] Natija QC PASS, solishtirish varag'i ko'rilgan
- [ ] Yorliqlar to'g'ri (vizualizatsiya / dizayn namunasi)
- [ ] `temur.py gate` PASS, hisobot
