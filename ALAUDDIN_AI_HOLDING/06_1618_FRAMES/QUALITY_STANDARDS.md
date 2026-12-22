# 1618 Frames — sifat standarti

Umumiy darvozalar: `../SHARED_SKILLS/quality-control/SKILL.md`. Bu yerda loyihaga xos qo'shimcha darvozalar.
Verdict faqat ikki xil: **PASS** yoki **FAIL**. Obyektiv o'lchov o'tib, ko'z bilan qarashda kamchilik chiqsa — FAIL.

## 1. Premium darajasi (eng muhim)
- [ ] Kadr "arzon AI video" kabi ko'rinmaydi: oqib ketgan shakllar, buzilgan logo/matn, mantiqsiz fizika, plastik teri, titrayotgan detallar yo'q.
- [ ] Mahsulot geometriyasi aniq: logo, yozuv, qopqoq, tikuv, chekka (bevel) to'g'ri; 100% crop'da tekshirilgan.
- [ ] Materiallar ishonarli: shisha (sinish, kaustika), metall (anizotropiya), suyuqlik, mato — referensga solishtirilgan.
- [ ] Yorug'lik maqsadli: key/rim/fill sxemasi yozilgan; ortiqcha kuyish (clipping) va bo'g'iq soyalar yo'q.
- [ ] Kamera harakati motivatsiyali, silliq (keyframe egri chiziqlari tekshirilgan); kadrlar orasida sakrash yo'q.

## 2. Vizual hikoya (The Visual Story tamoyillari)
- [ ] Har shot uchun 7 vizual komponent qarori yozilgan: fazo, chiziq, shakl, ton, rang, harakat, ritm.
- [ ] Kontrast/o'xshashlik (contrast/affinity) intensivlik egri chizig'i rejalashtirilgan: avj nuqtasi mahsulot hero kadriga to'g'ri keladi.
- [ ] Kompozitsiya: asosiy detal φ panjarasi kesishmasiga (±3% kenglik) tushadi — `phi_grid.py` overlay saqlangan.

## 3. Texnik
| Natija | Talab |
|---|---|
| Hero frame | ≥ 3840 px uzun tomon, 16-bit/EXR master, PNG/JPG eksport; shovqin ko'rinmaydi (denoise artefaktsiz) |
| Pilot / reklama | 1080p minimum (4K afzal), 24/25/30 fps loyiha bo'yicha bir xil; H.264/H.265 yuqori bitrate; flicker yo'q |
| Reels/Shorts | 1080×1920, 9:16, xavfsiz zonalar (matn chetdan ≥ 10%) |
| Ovoz | −14 LUFS (onlayn), true peak ≤ −1 dBTP; shitirlash va kesilish yo'q |
| Rang | rang boshqaruvi (AgX/ACES yoki tasdiqlangan LUT) hujjatlangan; brend ranglari ΔE ≤ 3 |

## 4. Brend va halollik
- [ ] Faqat 1618 Frames brend kartasi ishlatilgan (isolation PASS).
- [ ] AI vosita ishlatilgan bo'lsa, ichki hisobotda qayd etilgan; mijozga topshirishda shartnoma bo'yicha oshkor qilinadi.
- [ ] Musiqa, shrift, 3D asset, HDRI litsenziyasi Huquq tomonidan tasdiqlangan.
- [ ] Real shaxs, boshqa brend logotipi yoki mijozning tasdiqlanmagan materiali yo'q.

## 5. Jarayon darvozalari
- [ ] Hero frame QC PASS → egasi tasdig'i → keyin pilot.
- [ ] Pilot egasi tasdig'i → keyin to'liq ishlab chiqarish.
- [ ] Mijozga yuborish va nashr — faqat Alauddin "ha"sidan keyin.
- [ ] `temur.py gate <run_id>` PASS bo'lmasa ish "done" emas.

## Eski davr (AI-art seriyasi) darvozalari — faqat arxiv uchun
- φ kompozitsiyasi aniq ko'rinadi · caption'da model nomi va AI belgisi · navbatga faqat egasi tasdiqlagan media.
