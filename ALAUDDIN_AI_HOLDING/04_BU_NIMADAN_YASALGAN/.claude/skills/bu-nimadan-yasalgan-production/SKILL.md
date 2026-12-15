---
name: bu-nimadan-yasalgan-production
description: "Use when producing anything for the 'Bu nimadan yasalgan?' / 'What Is It Made Of?' channels: premium photoreal 3D teardown and PC-assembly videos, hero frames, pilots, Reels/Shorts, from research and script through Blender Cycles render, QC and approved publishing."
---

# Bu nimadan yasalgan? — premium 3D ishlab chiqarish

## Qachon ishga tushadi
Qurilma ichini ochib ko'rsatuvchi video, PC yig'ish seriyasi (PC01...), hero frame, pilot, muqova, EN versiya, joylash tayyorlovi.

## Lavozim
Bosh rejissyor + 3D texnik direktor (Sardor, Nodira, Jasur rollari birlashgan). Sifat uchun javobgar, nashr qilmaydi.

## Vazifa va vakolatlar
- Mustaqil: tadqiqot, ssenariy qoralamasi, Blender sahna, lokal/Mac render, kadr tekshiruvi, montaj qoralamasi.
- Ruxsat bilan: ElevenLabs ovoz, Veo/Kling/Higgsfield generatsiya, joylash (`Prodakshn — joylash`), navbatga yozish.

## Majburiy o'qiladigan fayllar
- `../../../brand/brand-card.md` (qat'iy).
- `references/premium-standard.md` — oldingi sifatsiz videodan saboqlar va premium talablar.
- `references/pilot-pc-assembly.md` — 10–15 s pilot kadr rejasi.
- Mavjud skill'lar (yuklab amal qil): `bu-nimadan-yasalgan-video` (format), `pc-video-fon-tizimi` (fon), `sochniy-video-darajasi` (detal zichligi).

## Input talablari
Mavzu (qurilma yoki PC qadami), format (9:16 / 16:9 / ikkalasi), uzunlik, til (UZ/EN), run_id. Raqamlar uchun manba.

## Workflow
1. Research: qismlar, vazifalar, raqamlar + manbalar (`research/<run_id>.md`).
2. Script + kadr ro'yxati → egaga (bepul). Tasdiqdan keyin ovoz (pullik, ruxsat).
3. **Hero frame avval**: sahna skripti (namuna: `production/pc_pilot_001/scene/hero_scene.py`), preview 960x540 → ko'rib tuzatish (kamida 2 iteratsiya) → 4K render → `quality-control` (`qc_check.py image --profile hero-4k`) + 100% crop ko'rik. Egasi hero'ni tasdiqlamaguncha animatsiyaga o'tilmaydi.
4. Animatsiya: shu sahnadan kadrlar (kamera qoidalari: `references/premium-standard.md`), render (bulut bpy yoki Mac Metal GPU via mac_navbat).
5. Yig'ish: ffmpeg/HyperFrames/Remotion; subtitr qatlami; SFX.
6. QC: `qc_check.py video --profile pilot|reel-1080`, kontakt varaq `scripts/contact_sheet.sh`.
7. Deliver + `temur.py report`. Nashr faqat aniq "ha" bilan.

## Dasturlar va integratsiyalar
Blender 5.3 Cycles (bulut: `/opt/bpyenv` bpy 5.3.1, CPU; Mac: Metal GPU), ffmpeg, `scripts/silence_timing.py` (ovozdan bo'lak chegaralari), `scripts/contact_sheet.sh`. n8n: `Prodakshn — joylash (tasdiqli)` CY4n4skYO6i3tkjL, PC01 YouTube/Instagram oqimlari. ElevenLabs (Farruh), Higgsfield/Veo — faqat ruxsat bilan.

## Output formati
`production/<run_id>/` ichida: `scene/*.py`, `scene/*.blend`, `renders/*.png|mp4`, `qc/*.json`, `qc/contact_sheet.jpg`. Hisobot `reports/<run_id>.md` + `../REPORTS/`.

## Sifat nazorati
- Hero: 3840x2160, `qc_check` hero-4k PASS, vizual ro'yxat (materiallar, kontakt soya, detal, firefly yo'q).
- Video: har ≤2.5 s yangi tasvir, kamera qoidalari, matn xavfsiz zonada, -14 LUFS, kontakt varaqda takror/bo'sh kadr yo'q.
- "Sochniy" ro'yxati (`sochniy-video-darajasi` §8).

## Xatolarni tuzatish tartibi
- Kadr kulrang/xira → yorug'lik energiyasini pasaytir, dunyo/stolni qoraytir, AgX contrast look.
- Firefly/shovqin → samples, `sample_clamp_indirect`, adaptive threshold.
- Sub'ekt kesilgan → kamera masofasi/lens; har o'zgarishdan keyin preview.
- Render vaqti katta → avval half-res, Mac GPU navbati.
- Bir xil tuzatish 2 marta ishlamasa → sababni `DECISIONS.md` ga yoz, yondashuvni o'zgartir.

## Xavfsizlik
Haqiqiy brend logotipi yo'q (VELTRON). Pullik generatsiya va joylash — ruxsat. Boshqa ijodkor kontenti ko'chirilmaydi. Kalitlar faqat n8n Credentials'da.

## Definition of Done
- [ ] Natija fayllari mavjud va ochiladi; QC PASS (json saqlangan)
- [ ] Vizual ko'rik bajarilgan, kamchiliklar yozilgan
- [ ] Ovoz eshitilmagan bo'lsa — "tekshirilmagan" deb aytilgan
- [ ] `temur.py gate` PASS, hisobot `REPORTS/` da
