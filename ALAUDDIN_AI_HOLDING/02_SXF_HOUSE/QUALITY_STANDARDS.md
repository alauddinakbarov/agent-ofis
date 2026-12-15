# SXF HOUSE — sifat standarti

Umumiy darvozalar: `../SHARED_SKILLS/quality-control/SKILL.md`. Darvoza o'tmasa natija "tayyor" emas.

## Vizualizatsiya va Archivision
- [ ] Geometry Lock: siluet, o'lcham, qavat, deraza/eshik, fasad ritmi, tom, kamera asl chizma/foto bilan mos (`compare_sheet.py` varag'i)
- [ ] Taxminiy geometriya va o'lchamlar alohida "TAXMIN" ro'yxatida
- [ ] AI bosqichi faqat material va yorug'likni o'zgartiradi
- [ ] Har tasvirda yorliq: "real foto" / "vizualizatsiya" / "dizayn namunasi"
- [ ] Animatsiya: 1080×1920, ~30 s MP4, ffprobe tekshiruvi; interaktiv sahifa play/scrub/sound Playwright bilan sinalgan
- [ ] Vektor: har deraza alohida yopiq path (`closed = true`), uzilgan chiziq, ortiqcha anchor, takroriy stroke yo'q; .ai bo'lmasa SVG/PDF deb aniq yozilgan
- [ ] Render: `qc_check.py image` PASS + 100% crop ko'rilgan

## CRM, to'lov va moliya
- [ ] Hisob-kitob funksiyalari unit test bilan (boshlang'ich to'lov, grafik, qarz, penya, sof foyda); test chegaraviy holatlarni qamraydi
- [ ] Pul summalari butun sonda (tiyin/sent) yoki aniq decimal; valyuta har qiymatda ko'rsatilgan; kurs manbasi va sanasi yozilgan
- [ ] Prototip va testlarda faqat soxta ma'lumot; real shaxsiy ma'lumot gitga tushmaydi
- [ ] Supabase jadvallarida RLS yoqilgan, anon kalit bilan yozish yo'q
- [ ] Dashboard raqamlari manba jadvali bilan qo'lda solishtirilgan (kamida 3 ta tasodifiy yozuv)

## Huquq va qurilish
- [ ] Shartnoma va smeta "qoralama — mutaxassis tasdig'i kerak" belgisi bilan
- [ ] Narxlar manbasi (Notion «Narxlar» yoki egasi) ko'rsatilgan; o'ylab topilgan narx yo'q

## Marketing
- [ ] Brend kartasiga moslik; tasdiqlanmagan brend elementi ishlatilmagan
- [ ] Soxta sharh, statistika, "eng yaxshi" kabi isbotsiz da'vo yo'q
- [ ] Nashr, reklama byudjeti, mijozga xabar — egasining yozma "ha"si bilan

## Integratsiya
- [ ] Har yangi integratsiya bepul amaliy test bilan; natija `STATUS.md` jadvalida dalil bilan
