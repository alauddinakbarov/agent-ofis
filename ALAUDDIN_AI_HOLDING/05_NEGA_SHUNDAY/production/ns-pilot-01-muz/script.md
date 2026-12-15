# Pilot 01 — «Nega muz suvda cho'kmaydi?» (run_id: ns-20261215-pilot-01-muz)

Format: 9:16, 1080x1920, 30 fps, 14,5 s, 6 kadr (har biri ≤2,8 s). Diktor yo'q (ElevenLabs pullik — ruxsat kutilmoqda), so'zma-so'z subtitr tepada, sintez sound design −14 LUFS.

## Tekshirilgan faktlar (sahifa o'qildi, 2026-12-15)
| # | Da'vo | Manba (so'zma-so'z) |
|---|---|---|
| F1 | Aysbergning ~90% suv ostida | USGS: "Ninety percent of an iceberg is below the waterline." — https://usgs.gov/media/images/ninety-percent-iceberg-below-waterline |
| F2 | 0 °C da zichlik: suv 0,9998 g/sm³, muz 0,9168 g/sm³ | Lumen/OpenStax Chemistry, jadval "Density of Water and Ice" — https://courses.lumenlearning.com/umes-cheminter/chapter/the-structure-of-ice/ |
| F3 | Muzda vodorod bog'lari olti burchakli, o'rtasi bo'sh tarmoq hosil qiladi | Lumen: "...a generally hexagonal structure ... with open spaces in the middle of the hexagons." (yuqoridagi URL) |
| F4 | Tartibli olti burchakli tuzilma suyuq suvdan kam zich | PSU MATSE 81: "the ordered, hexagonal structure is less dense than the disordered structure of liquid water." — https://courses.ems.psu.edu/matse81/node/2119 |
| H1 | Chuchuk suvda muz kubining ≈92% botadi | Hisob (Arximed): 0,9168 ÷ 0,9998 ≈ 0,917 — F2 dan |
| M1 | 3D modeldagi O···O ≈ 2,76 Å | Model hisobi: muz Ih panjarasi a=4,52 Å, c=7,36 Å dan (skript chiqaradi: 2,765 Å). Ekranda "(model)" deb belgilangan |

Ishlatilmagan (manbada topilmadi): "muzlaganda hajm 9% oshadi" — o'qilgan sahifalarda foiz yo'q, shuning uchun videoga kiritilmadi.

## Kadrlar
| # | Vaqt | Ko'rinadi | Subtitr (tepada) | Yorliq / raqam |
|---|---|---|---|---|
| 1 | 0,0–2,6 | Aysberg kesimi, qog'oz-chizma: suv usti qismi (maydon 10%) va suv osti (90%, qizil kontur), to'lqin, ko'tarilayotgan pufakchalar, yoriqlar. Kamera qo'zg'almas | Muz qattiq va og'ir ko'rinadi. Nega **cho'kmaydi?** | 01 ~10% suv ustida · 02 ~90% suv ostida (F1) |
| 2 | 2,6–5,2 | Tarozi: 1 sm³ suv kubi vs 1 sm³ muz kubi, tarozi suv tomonga og'adi, hisoblagich | Bir xil hajmda muz suvdan **yengilroq.** | 0,9998 g · 0,9168 g (F2) |
| 3 | 5,2–8,0 | 3D muz Ih panjarasi (Blender, Freestyle grafit kontur), kamera bir xil masofada chiziqli 60° aylanadi; bitta olti burchak qizil | Muzlaganda molekulalar **olti burchakli** panjara quradi. | legenda O / H / vodorod bog'i (F3) |
| 4 | 8,0–10,6 | Ikki oyna: chapda suyuq suv (tartibsiz, harakatda), o'ngda muz (olti burchak, markazlari bo'sh — qizil doira). Bir xil maydonda suyuqda 1,09 marta ko'p molekula | Panjara ichi **bo'sh** — shuning uchun zichligi kam. | 46 ta molekula · 03 42 ta · bo'shliq (F2, F4; sxema) |
| 5 | 10,6–13,2 | Stakandagi muz kubi suzadi, ≈92% botgan, pufakchalar | Zichligi kam narsa **suzadi:** muz ham, aysberg ham. | 04 ≈92% botgan, 0,9168 ÷ 0,9998 ≈ 0,917 (H1) |
| 6 | 13,2–14,5 | Logo: shesterna + qizil nuqta, NEGA SHUNDAY? | — | CTA: Keyingi savolingizni izohda yozing |

## Caption (qoralama, nashr qilinmaydi)
Muz qattiq — lekin suvda suzadi. Sababi: muzlaganda suv molekulalari olti burchakli, ichi bo'sh panjara quradi, shuning uchun muz suvdan yengilroq.
Aysbergning qariyb 90% suv ostida turadi.
Siz yana qaysi "nega?"ni bilmoqchisiz? Izohda yozing 👇
Manbalar: USGS — Ninety percent of an iceberg is below the waterline; Lumen/OpenStax Chemistry — The Structure of Ice; Penn State MATSE 81 — Water (Its Volume Expansion Upon Freezing).
#negashunday #ilm #fizika #kimyo #muz #oʻzbekcha

## Fayllar
- `ice_lattice.py` — 3D panjara (bpy 5.3.1, Cycles CPU + Freestyle), muz qoidalari Eyler yo'nalishi bilan tekshiriladi (assert).
- `compose.py` — 2D qog'oz kadrlar + 3D kompozit + subtitr. `sound.py` — sound design.
- Eksport: ffmpeg H.264 (yuv420p, CRF 18) + AAC, −14 LUFS.

## Pilotda yo'q (yashirilmaydi)
- Diktor ovozi (ElevenLabs — ruxsat kerak). After Effects/DaVinci finishing qo'llanmadi (bulutda kompozit). Musiqa — sintez pad, litsenziyali trek emas.
