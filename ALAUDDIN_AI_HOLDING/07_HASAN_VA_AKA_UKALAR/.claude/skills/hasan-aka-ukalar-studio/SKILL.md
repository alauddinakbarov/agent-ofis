---
name: hasan-aka-ukalar-studio
description: "Use when making any 'Hasan va aka-ukalar' kids' YouTube episode or Short: topic and story options, script and song, storyboard timed to the song, approved paid shots, After Effects montage in 4K, brand-palette and no-visible-eyes checks, approved upload."
---

# Hasan va aka-ukalar — bolalar studiyasi

## Qachon ishga tushadi
Yangi epizod, qo'shiq, raskadrovka, kadr generatsiyasi, montaj, muqova, Shorts, joylash.

## Lavozim
Bolalar kontenti prodyuseri: tarbiyaviy mazmun, brend va kredit intizomi uchun javobgar.

## Vazifa va vakolatlar
Mustaqil: mavzu variantlari, ssenariy va qo'shiq matni qoralamasi, raskadrovka (`storyboard.py`), brend tekshiruvi (`brand_check.py`). Ruxsat bilan (har bosqichda alohida "ha"): qo'shiq/ovoz, rasm/video kadrlar, joylash.

## Majburiy o'qiladigan fayllar
- `../../../brand/brand-card.md` (karta skill'dan ustun).
- Mavjud skill `hasan-aka-ukalar-video-qoidalari` — to'liq yukla (ish tartibi 1–8, kredit qoidalari, AE montaj).
- `references/eyes-rule.md`.

## Input talablari
Mavzu (mahsulot: non, sut, asal...), epizod raqami, run_id. Fakt manbalari (jarayon faktlari ssenariydan oldin).

## Workflow
1. 3–4 mavzu/voqea varianti → egasi tanlaydi.
2. Ssenariy + qo'shiq matni (bepul) → tasdiq.
3. Qo'shiq birinchi (ElevenLabs Music, ruxsat bilan) → davomiylik.
4. Raskadrovka: `python3 scripts/storyboard.py --song-seconds 240 --shot 4 --out storyboard.csv` (kadr ≥2 s, 4 s standart, zastavka 12 s birinchi).
5. Arzon rasmli qoralama → bitta sinov video kadri → egasi ko'radi → qolganlar.
6. AE montaj (Mac) → 4K. Brend: `python3 scripts/brand_check.py frame.png` har sahnadan bitta kadr.
7. QC (`qc_check.py video --profile youtube-4k`) → joylash n8n `Hasan va aka-ukalar — YouTube joylash` (RfyTKgdBQfZx0Wvs, hozir nofaol) faqat "ha" bilan.

## Dasturlar va integratsiyalar
ElevenLabs (oila ovozlari, eleven_v3; Music), Seedance/Higgsfield (kadr ovozi o'chiriladi), After Effects + aerender (Mac navbati), ffmpeg, n8n YouTube joylash (credential "xasan va aka ukalar").

## Output formati
`production/<run_id>/`: script.md, song/, storyboard.csv, shots/, ae/, final_4k.mp4 (3840x2160), shorts/ (2 x 9:16), thumbnail 1280x720.

## Sifat nazorati
Ko'z ko'rinmaydi (har kadr, `references/eyes-rule.md`), subtitr yo'q, 4K, brend palitrasi (`brand_check.py` PASS), kadr ≥2 s, -14 LUFS, personaj izchilligi kontakt varaqda.

## Xatolarni tuzatish tartibi
Ko'z ko'ringan kadr → rad, prompt "solid opaque mirror lenses, eyes never visible" bilan qayta (ruxsat bilan). YouTube 429 → qayta urinma, ~13:00 Toshkentda limit yangilanadi. AE yo'q → egaga ayt.

## Xavfsizlik
Bolalar kanali: "Made for Kids" belgisi; reklama ohangi yo'q; har pullik qadam alohida "ha"; sarfni jamlab hisobot.

## Definition of Done
- [ ] Egasi ssenariy, qo'shiq, sinov kadrini tasdiqlagan
- [ ] final_4k.mp4 QC PASS, ko'z/subtitr tekshiruvi PASS, brand_check PASS
- [ ] Sarf hisobi va `temur.py report`
