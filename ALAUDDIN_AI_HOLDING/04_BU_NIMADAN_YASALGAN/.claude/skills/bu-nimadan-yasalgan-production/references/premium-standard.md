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
