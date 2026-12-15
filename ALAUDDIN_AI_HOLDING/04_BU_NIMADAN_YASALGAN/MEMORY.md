# Bu nimadan yasalgan? — loyiha xotirasi

Faqat shu loyihaga tegishli, TEKSHIRILGAN faktlar. Har yozuv: sana + manba. Taxmin yozilmaydi.
Har topshiriq oxirida yangilanadi (xato → sabab → yangi qoida/test → saboq).

## Doimiy faktlar
- Missiya: O'zbekcha (va EN 'What Is It Made Of?') qurilma ichini ochib ko'rsatuvchi premium 3D explainer va PC yig'ish videolari.
- Kanallar (2026-12-15, n8n exec 3535/3542/3545): YouTube UZ UC64Du_9mPhBCpuzqpWohAcA @nimadanyasalgan; YouTube EN UCb-BaMR2SnRYF4BqIIKzUHA @whatsinside.explained; Instagram nimadanyasalgan (UZ), whatsinside_explained (EN). TikTok yo'q, Facebook tekshirilmagan.
- PC01 14-dekabrda 4 profilga joylangan (STATUS.md). Premium seriya undan yuqori darajada bo'lishi kerak.
- Mac: Blender, ffmpeg, Remotion, Keyframes, Claude CLI bor; DaVinci Resolve yo'q (mac_navbat #151).
- n8n workflow/jadval: CY4n4skYO6i3tkjL, nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA
- Loyiha skill'i: `bu-nimadan-yasalgan-production`; mavjud skill'lar: bu-nimadan-yasalgan-video, pc-video-fon-tizimi, sochniy-video-darajasi

## Qarorlar
- To'liq ro'yxat: `DECISIONS.md`.

## Saboqlar (xato → qoida)
- 2026-12-15: hero 4K v1 obyektiv QC'dan o'tdi, lekin ko'z bilan tekshiruvda FAIL bo'ldi: fan parraklari tekis va sun'iy edi. Qoida: parraklar egilgan va burilgan bo'lishi, aylana qobiq (venturi) bilan qilinishi shart; 100% crop ko'rigi majburiy (`premium-standard.md`).

- 2026-12-15: Blender MCP'da boshqa loyiha sahnasi ochiq bo'lishi mumkin. Qoida: MCP orqali ochiq sahnani o'zgartirmaslik; BNY render faqat `mac_navbat` (alohida Blender jarayoni) yoki bulut bpy orqali.

## Izolyatsiya
Bu loyihada faqat `brand/brand-card.md` ishlatiladi. Boshqa loyihalarning brend belgilari (ro'yxati: `../00_TEMUR/registry/projects.json` → brand_tokens) bu papkada uchramasligi kerak.
Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
