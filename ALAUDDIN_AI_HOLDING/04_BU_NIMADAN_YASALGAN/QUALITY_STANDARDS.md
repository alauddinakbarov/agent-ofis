# Bu nimadan yasalgan? — sifat standarti

Umumiy darvozalar: `../SHARED_SKILLS/quality-control/SKILL.md`. Batafsil premium qoidalar: `.claude/skills/bu-nimadan-yasalgan-production/references/premium-standard.md`.

## 1. Darvozalar (har biri o'tmaguncha keyingi qadam yo'q)
| Darvoza | Mezon | Kim tasdiqlaydi |
|---|---|---|
| Tadqiqot | Har raqam/fakt manbali (`research/<run_id>.md`) | Claude |
| Hero frame | 3840×2160, ≥192 sample + OIDN, `qc_check image --profile hero-4k` PASS, 100% crop ko'rigi | Alauddin |
| Pilot 10–15 s | 16:9 va alohida 9:16, kontakt varaq, kadrlar ko'rilgan | Alauddin |
| Yakuniy video | `qc_check video --profile youtube-4k` va `reel-1080` PASS, -14 LUFS, mustaqil QC | Video nazoratchi |
| Nashr | Profil to'g'ri (UZ↔EN aralashmagan), metadata, thumbnail | Alauddin |

## 2. Texnik standart
- 16:9 3840×2160 va 9:16 1080×1920, 30 fps, H.264/H.265, CRF 16–18; audio -14 LUFS, true peak ≤ -1 dBTP.
- Animatsiya kadrlari ≥64 sample + denoise, motion blur yoqilgan (controlled), DOF real f-stop bilan.
- Vertikal versiya — alohida kamera kompozitsiyasi, crop emas; matn xavfsiz zonada (tepa/past 250 px, o'ng 120 px).

## 3. Vizual standart (premium reklama darajasi)
- Realistik modellar: real o'lchamlar, bevel hamma qirrada, kichik detallar (vint, SMD, kontakt, yozuv).
- **Taqiq:** oddiy kub, silindr va sifatsiz procedural shakl haqiqiy mahsulot o'rnida; tekis «kurak» parrak; kesilgan obyekt; firefly; plastik denoise.
- Qora va grafit studio fonlar; kalit + rim + yon nur; PBR metall/plastik (real IOR/roughness).
- Exploded view, cutaway, X-ray, macro close-up — mavzuga mos.
- Fizik to'g'ri harakat: yig'ish tartibi haqiqiy, ulanishlar o'z joyiga tushadi, ease/inertsiya.

## 4. Ovoz standarti
- Diktorsiz: mexanik klik, metall kontakt, vint, konnektor qulflanishi, elektron impuls, fan start, cinematic ambience — har biri kadr bilan sinxron.
- Diktorli: tabiiy talaffuz, ovoz rejissurasi; effektlar ovozdan past.
- Ovoz eshitilmagan bo'lsa natijada «ovoz tekshirilmagan» deb yoziladi.

## 5. Tekshirish ro'yxati (topshirishdan oldin)
- [ ] Render fayli ochiladi, ffprobe o'lcham/fps/davomiylik to'g'ri
- [ ] Kontakt varaq ko'rildi: bo'sh/takror/kesilgan kadr yo'q
- [ ] 100% crop: eng nozik detal toza
- [ ] Raqamlar manbali, UZ va EN matnlar alohida
- [ ] Brend kartasiga mos (`brand/brand-card.md`), boshqa loyiha belgisi yo'q (`isolation_check.py`)
