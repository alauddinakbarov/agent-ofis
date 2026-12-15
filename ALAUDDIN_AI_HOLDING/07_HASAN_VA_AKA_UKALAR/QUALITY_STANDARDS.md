# Hasan va aka-ukalar — sifat standarti

Umumiy darvozalar: `../SHARED_SKILLS/quality-control/SKILL.md`. Bitta darvoza FAIL bo'lsa, natija "tayyor" deyilmaydi.

## 1. Brend va xavfsizlik (bolalar kanali)
- [ ] Hech bir personajning ko'zi ko'rinmaydi (Hasan, Husan, Ali, novvoy, dehqon, mashinalar ham). Bitta kadrda ko'rinsa — butun epizod FAIL. Prompt: "solid opaque mirror lenses, eyes never visible".
- [ ] Personajlar kartadagidek: Hasan — ko'k jemper, dumaloq ko'k ko'zoynak; Husan — to'q sariq futbolka, jingalak soch, to'q sariq sport ko'zoynak; Ali — yashil kombinezon, do'ppi, katta yashil ko'zoynak. Kontakt varaqda izchil.
- [ ] Ranglar #F4B93E #4FA3E0 #6CC04A #FFF4E0, matn #4A2E1A (`brand_check.py` PASS, har sahnadan bitta kadr). Shrift: Baloo 2 (sarlavha), Nunito.
- [ ] Taqiqlar yo'q: zo'ravonlik, kattalarga hurmatsizlik, ne'mat isrofi (non yerga tushmaydi, daraxtga osilmaydi), mashhur qahramonlar nusxasi, reklama ohangi, arabcha ibora qo'shilmagan.
- [ ] Yangi nom, rukn, personaj buyumi o'ylab topilmagan.
- [ ] Jarayon faktlari manba bilan tekshirilgan (ssenariyda manba ro'yxati).

## 2. Texnik
- [ ] Yakuniy fayl 3840x2160, 16:9, H.264 yoki ProRes (`qc_check.py video --profile youtube-4k` PASS). 720p faqat qoralama.
- [ ] Ekranda subtitr yo'q.
- [ ] 12 s zastavka boshida; kadr ≥2 s (standart 4 s); sekinlashtirilgan kadr yo'q; juda tez montaj yo'q.
- [ ] Ovoz −14 LUFS; gap paytida musiqa pasayadi; Seedance kadr ovozi o'chirilgan.
- [ ] Shorts: 2 ta, 9:16, subtitrsiz.
- [ ] Muqova 1280x720: bitta personaj + mavzu buyumi, 2–3 so'zli savol.

## 3. Jarayon
- [ ] Egasi tasdiqlagan: mavzu, ssenariy va qo'shiq matni, qo'shiq, sinov kadri, yakuniy video.
- [ ] Har pullik qadam uchun alohida "ha" va narx smetasi; sarf hisoboti `reports/<run_id>.md` da.
- [ ] Butun videodan kadrlar varag'i ko'rib chiqilgan. Ovoz eshitilmagan bo'lsa — hisobotda ochiq yozilgan.
- [ ] Joylashdan oldin yakuniy video (4K fayl yoki havola) Claude loyiha chatida egasiga ko'rsatilgan va u aniq tasdiqlagan. Shundan keyin `privacy: public`, "Made for Kids" yoqilgan holda joylanadi.
- [ ] `isolation_check.py` PASS (boshqa loyiha brendi yo'q).
