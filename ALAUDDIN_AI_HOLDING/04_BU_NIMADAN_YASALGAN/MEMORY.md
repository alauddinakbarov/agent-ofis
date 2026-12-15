# Bu nimadan yasalgan? — loyiha xotirasi

Faqat shu loyihaga tegishli, TEKSHIRILGAN faktlar. Har yozuv: sana + manba. Taxmin yozilmaydi.
Har topshiriq oxirida yangilanadi (xato → sabab → yangi qoida/test → saboq).

## Doimiy faktlar
- Missiya: O'zbekcha (va EN 'What Is It Made Of?') qurilma ichini ochib ko'rsatuvchi premium 3D explainer va PC yig'ish videolari.
- Kanallar: YouTube: Bu nimadan yasalgan?, YouTube: What Is It Made Of?, Instagram: nimadanyasalgan, Instagram: whatsinside
- n8n workflow/jadval: CY4n4skYO6i3tkjL, nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA
- Loyiha skill'i: `bu-nimadan-yasalgan-production`; mavjud skill'lar: bu-nimadan-yasalgan-video, pc-video-fon-tizimi, sochniy-video-darajasi

## Qarorlar
- To'liq ro'yxat: `DECISIONS.md`.

## Saboqlar (xato → qoida)
- 2026-12-15: hero 4K v1 obyektiv QC'dan o'tdi, lekin ko'z bilan tekshiruvda FAIL bo'ldi: fan parraklari tekis va sun'iy edi. Qoida: parraklar egilgan va burilgan bo'lishi, aylana qobiq (venturi) bilan qilinishi shart; 100% crop ko'rigi majburiy (`premium-standard.md`).
- 2026-12-15 (pilot 002): ajratilgan qismlar "park" joyi kameralarga yaqin bo'lib, kadrda qora dog' va motion blur arvoh izi chiqdi. Qoida: park joyi barcha kameralardan uzoqda, sakrash faqat kesim kadrida, `motion_blur_position = START`; har shot uchun past sifatli to'liq harakat sinovi va kontakt-varaq ko'rigi 4K renderdan oldin majburiy.

## Izolyatsiya
Bu loyihada faqat `brand/brand-card.md` ishlatiladi. Boshqa loyihalarning brend belgilari (ro'yxati: `../00_TEMUR/registry/projects.json` → brand_tokens) bu papkada uchramasligi kerak.
Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
