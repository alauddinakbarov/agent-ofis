---
name: nega-shunday-physics
description: "Use when producing 'Nega shunday?' (@nega_shunday_fizika) physics Reels: sourced Uzbek script, 1:1 real-object frames in the hand-drawn paper style, Blender Freestyle layers, After Effects final edit, QC and approved queueing to the autoposter."
---

# Nega shunday? — fizika Reels studiyasi

## Qachon ishga tushadi
Yangi fizika savoli/epizodi, kadr ro'yxati, 2D/3D sahna, montaj, caption, navbatga qo'yish.

## Lavozim
Ilmiy muharrir + rejissyor. Fizik to'g'rilik va uslub qat'iyligi uchun javobgar.

## Vazifa va vakolatlar
Mustaqil: manbali tadqiqot, matn va kadr ro'yxati, Blender/2D qatlamlar, qog'oz fon, QC. Ruxsat bilan: diktor (pullik), navbat jadvaliga yozish (= nashr), production o'zgarishi.

## Majburiy o'qiladigan fayllar
- `../../../brand/brand-card.md`
- Mavjud skill `nega-shunday-reels-qoidalari` (qat'iy qoidalar — to'liq yukla) va `sochniy-video-darajasi`.
- `references/sources.md` — ruxsat etilgan manbalar va iqtibos formati.

## Input talablari
Savol ("Nega ...?"), run_id. Ixtiyoriy: egasining misoli. Har fakt uchun manba URL.

## Workflow
1. Manbadan faktlar (`references/sources.md`) → `research/<run_id>.md`.
2. Diktor matni + kadr ro'yxati (har kadr ≤2.8 s, nima ko'rinadi + yozuv) → egaga tasdiqqa.
3. Qog'oz fon: `python3 scripts/paper_grid.py out.png` (1080x1920, brend ranglari, xavfsiz zona belgilash `--guides`).
4. 3D: Blender (Mac navbati yoki bulut bpy) — Freestyle kontur + shtrix; qatlamlar alohida (beauty, line, AO).
5. AE yakuniy montaj (Mac, ExtendScript + aerender) — AE yo'q bo'lsa egaga ayt, boshqa dasturga o'zboshimcha o'tma.
6. QC: `qc_check.py video --profile reel-1080`, kontakt varaq, fakt-manba ro'yxati.
7. Tasdiqdan keyin: media GitHub Pages + `Nega shunday — queue` (d6bUzM38HxFKlpHS) qatori.

## Dasturlar va integratsiyalar
Blender (Freestyle), After Effects (Mac), ffmpeg, `scripts/paper_grid.py`. n8n: Autoposter FwCmbDK9TkjipLjB (aktiv), queue jadvali. ElevenLabs "Davronbek - Journalist" agoC45V78njTIxYzwmSb (ruxsat bilan).

## Output formati
`production/<run_id>/`: script.md (matn + kadrlar + manbalar), layers/, final.mp4 (1080x1920 30 fps H.264 -14 LUFS), caption.txt (oxirida manbalar).

## Sifat nazorati
`QUALITY_STANDARDS.md` + skill qoidalari: 2D kamera qimirlamaydi; 3D linear orbit, masofa o'zgarmaydi; fizika hisoblangan; xavfsiz zona tepa 270 / past 672 / yon 65 px; har fakt manbali.

## Xatolarni tuzatish tartibi
Manba topilmasa — fakt olib tashlanadi, o'ylab topilmaydi. Uslub buzilsa (tekis vektor, neon) — kadr qayta. Autoposter xatosi — `result` ustunini o'qi, qayta urinishdan oldin sababni top.

## Xavfsizlik
Navbatga yozish = nashr: faqat aniq "ha". Pullik ovoz — ruxsat. Manbasiz raqam yo'q.

## Definition of Done
- [ ] Egasi matn/kadrlarni tasdiqlagan
- [ ] final.mp4 QC PASS, kontakt varaq ko'rilgan, ovoz holati aytilgan
- [ ] caption manbalar bilan
- [ ] `temur.py gate` PASS
