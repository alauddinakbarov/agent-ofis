# Nega shunday? — Sound bible (v1, 2026-12-15)

## 1. Ovoz (diktor)
- Brend kartasi: ElevenLabs "Davronbek - Journalist" (ElevenLabs voice_id agoC45V78njTIxYzwmSb, o'zbek erkak, egasi tanlovi 15-dek), o'zbekcha, tabiiy so'zlashuv tilida, ~2,3–2,6 so'z/s, gaplar orasida 0,3–0,5 s pauza.
- Pullik: har generatsiyadan oldin egasidan ruxsat (nechta belgi, taxminiy kredit). Ruxsat bo'lmasa video subtitr + sound design bilan chiqadi.
- Talaffuz lug'ati: ilmiy atamalar (vodorod, molekula, Arximed) bir xil o'qilishi uchun ElevenLabs pronunciation dictionary (ruxsat bilan).

## 2. Musiqa
- "Ilmiy qiziqish" kayfiyati: yumshoq pad/pianino/pizzikato, 80–100 BPM, diktordan 18–22 dB past (miksda ~−30 dB).
- Manba tartibi: 1) o'zimiz sintez qilgan pad (bepul, litsenziya muammosiz) 2) litsenziyasi aniq kutubxona (YouTube Audio Library va h.k., shartlari tekshiriladi) 3) pullik/AI musiqa — faqat ruxsat bilan.
- Trend audio faqat Instagram ichida, mualliflik huquqi tekshirilib.

## 3. Sound design (har videoda majburiy, "sochniy" qatlam)
| Hodisa | Tovush |
|---|---|
| Kadr almashuvi | qog'oz shitirlashi (0,2–0,3 s) |
| Yorliq paydo bo'lishi | qalam "chizish" (qisqa) |
| Raqam/hisoblagich | yengil tik-tik |
| Suv/pufakcha | chastotasi ko'tariluvchi "plop" |
| Muz/shisha | noharmonik jiringlash |
| Javob/xulosa | yumshoq "ding" (logo oldidan) |
Tovush ekrandagi harakat bilan kadrma-kadr mos bo'lishi shart.

## 4. Miks va eksport
- Yakuniy: −14 LUFS integrated, true peak ≤ −1,5 dBTP, 48 kHz, AAC 192 kb/s+.
- Diktor −14 LUFS ga loudnorm, musiqa −30 dB pad (mavjud qoida), SFX diktor ustiga chiqmaydi (−6 dB ducking).
- Tekshiruv: `ffmpeg -af ebur128` natijasi QC hisobotiga yoziladi.
