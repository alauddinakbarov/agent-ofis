# Umumiy sifat darvozalari

Ish faqat hammasi bajarilganda tugaydi (Master OS §8):
1. Haqiqiy natija mavjud (fayl diskda, hajmi > 0).
2. Fayllar ochiladi (`qc_check.py file`, rasm/video decode).
3. Dastur/workflow ishlaydi (ishga tushirish logi yoki n8n execution id).
4. Majburiy testlar PASS.
5. Natija topshiriqqa mos (acceptance criteria bittalab).
6. Kritik xato yo'q.
7. Sifat nazorati bajarilgan (shu skill).
8. Yakuniy hisobot mavjud.

## Rasm chegaralari (qc_check.py)
| Gate | Chegara | Nega |
|---|---|---|
| resolution | profil bo'yicha (4K = 3840x2160) | hero frame 4K talab |
| highlight_clip_pct | < 1 % | oq dog'lar detalni yo'qotadi |
| crushed_black_pct | < 5 % | qora fon kerak, lekin detal yo'qolmasin |
| dynamic_range_p99_p1 | > 0.55 | "kulrang, xira" kadrni ushlaydi |
| median_luma | 0.06..0.75 | juda qorong'i/yorug' emas |
| centre_sharpness | Laplacian var x1e4 > 2.0 | markaziy sub'ekt fokusda |
| flat_area_noise | < 1.5 daraja (8-bit) | Cycles shovqini qolmagan |

## Video chegaralari
| Gate | Chegara |
|---|---|
| fps | profil (Reels 30) |
| pix_fmt | yuv420p (Instagram/YouTube mos) |
| black_segments | 0 (>0.25 s qora) |
| frozen_segments | 0 (>1.5 s qotgan kadr) |
| integrated_lufs | -14 ± 1.5 (ovoz bo'lsa) |
| pilot duration | 10..15.5 s |

## Hech qachon
- Render qilinmagan videoni "tayyor" deyish.
- Ishlatilmagan kodni "ishlaydi" deyish.
- Tekshirilmagan integratsiyani "ulangan" deyish.
- Eshitilmagan ovozni "yaxshi" deyish.
