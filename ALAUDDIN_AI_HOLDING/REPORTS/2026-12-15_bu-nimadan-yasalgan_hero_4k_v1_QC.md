# QC — bu-nimadan-yasalgan / bny-20261215-0140-pc-pilot-001-hero-frame-4k — hero_4k_v1
Verdict: **FAIL (vizual)** — ob'ektiv darvozalar PASS, lekin premium talabiga yetmadi.

| Gate | Qiymat | Talab | Natija |
|---|---|---|---|
| resolution | 3840x2160 | 3840x2160 | PASS |
| highlight_clip_pct | 0.412 | < 1.0 | PASS |
| crushed_black_pct | 1.95 | < 5.0 | PASS |
| dynamic_range_p99_p1 | 0.925 | > 0.55 | PASS |
| median_luma | 0.307 | 0.06..0.75 | PASS |
| centre_sharpness | 17.21 | > 2.0 | PASS |
| flat_area_noise | 0.0 | < 1.5 | PASS (⚠️ OIDN tekis joyni to'liq silliqlaydi — bu metrika denoise qilingan renderda sezgir emas) |

Render: Blender 5.3.1 Cycles CPU (4 yadro), 256 sample adaptive, OIDN, AgX, 26 daq 34 s.

## Vizual ko'rik (to'liq kadr + 2 ta 100% crop)
- ✅ RAM, oltin kontaktlar, CPU + termopasta, mis quvurlar, alyuminiy qovurg'alar, PCB izlari, DOF, yorug'lik; shovqin/firefly yo'q.
- ❌ Kuler fani: tekis to'g'ri parraklar, dumaloq g'ilof yo'q → CG/o'yinchoq ko'rinishi (asosiy nuqson).
- ⚠️ Chap chetda kesilgan vint; GPU fon fanlari tekis spitsalar.
## Tuzatish
Fan va GPU rotorlari egilgan/burilgan parraklar bilan qayta modellashtirildi (`fan_rotor()`), venturi g'ilof qo'shildi, chetdagi vint olib tashlandi → hero_4k_v2.
## Tekshirilmagan
Ovoz yo'q (still). Rang profil boshqa monitorlarda tekshirilmagan.
