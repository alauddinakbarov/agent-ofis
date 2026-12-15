# Premium standart (oldingi PC videodan saboqlar)

Oldingi PC01 "2-qadam" videosi (mac_navbat run s2ref_anim_1/2, 13-dek): Blender **12 sample**, 348 kadr,
sarlavhalar overlay bilan ffmpeg'da yig'ilgan, 13.8 MB yuklashda Drive timeout. Egasi sifatsiz deb baholadi.
Asosiy sabablar (texnik tahlil): juda kam sample (shovqin/denoise "plastik" ko'rinish), hero kadr tasdiqlanmasdan to'liq animatsiya
render qilingan, yorug'lik/material sozlamasi kadr bo'yicha tekshirilmagan.

## Shuning uchun majburiy qoidalar
1. **Hero frame birinchi**: 4K, ≥192 sample + OIDN, QC PASS va egasi tasdig'i → keyin animatsiya.
2. Animatsiya kadrlari: ≥64 sample + denoise (Mac GPU), 2x supersampling yoki 4K→1080 downscale.
3. Har sahna uchun preview iteratsiyasi (kamida 2) va kontakt varaq.
4. Material: PCB qora matli + izlar teksturasi; metallar real IOR/roughness; bevel hamma qirrada (yorug'lik "qirrani ushlaydi").
5. Yorug'lik: to'q fon, kalit + kontur (rim) + qovurg'aga yon nur; kulrang "studiya" emas.
6. Kamera: 3D da obyektga yaqinlashmaydi/uzoqlashmaydi, bir tekis orbit (Alauddin qoidasi); 50–70 mm, f/4 DOF.
7. Detal: termopasta tomchisi, oltin kontaktlar, vintlar, CMOS batareya, SMD qatorlari, raqamli yorliqlar (01, 02...).
8. Fayl hajmi: H.264 CRF 16–18, 25 MB dan katta bo'lsa yuklashdan oldin siqiladi.

## Saboq (2026-12-15, hero v1 → v2)
- Ob'ektiv QC PASS ≠ premium. v1 metrikalar bo'yicha o'tdi, lekin 100% crop'da tekis "kurak" fan parraklari sun'iy ko'rindi.
- Qoida: aylanadigan/egri detallar (fan, parrak, kabel) hech qachon to'g'ri qutilardan yasalmaydi — `fan_rotor()` (egilgan, burilgan, Solidify+Subsurf) va venturi g'ilof ishlatiladi.
- Qoida: preview bosqichida eng katta detalni 2x crop bilan alohida ko'r (`convert ... -crop`), keyin 4K.
- Kadr chetida kesilgan mayda obyekt (vint) chalg'itadi — chetdan 3% ichkarida bo'lmasa olib tashla.
