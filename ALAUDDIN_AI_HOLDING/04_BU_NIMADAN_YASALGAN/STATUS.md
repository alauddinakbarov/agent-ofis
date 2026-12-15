# Bu nimadan yasalgan? — holat

Yangilandi: 2026-12-15 (run_id `bny-20261215-0705-route-test`).

## Jurnal
| Sana | run_id | Holat | Izoh |
|---|---|---|---|
| 2026-12-11 | — | joylangan | Simsiz quloqchin (earbuds) UZ/EN — `~/AgentOfis/yuklash/` (n8n UuS3doUaYcZfc5u8) |
| 2026-12-14 | PC01 | joylangan | «Kompyuter qanday yig'iladi?» — YouTube UZ `ycZkJCD0H60` (exec 3540), EN `uLF0AYBYcgI` (3543); Instagram UZ media `18028659113717169` (3542), EN `17915747433596733` (3545). Eski (12-sample) uslub — premium standart emas |
| 2026-12-15 | init / skill-v1 | done | Workspace, skill `bu-nimadan-yasalgan-production` (tests PASS) |
| 2026-12-15 | bny-20261215-0140-pc-pilot-001-hero-frame-4k | egasi tasdig'i kutilmoqda | Hero 4K v2 gate PASS; pilot alohida ishda davom etmoqda (`~/AgentOfis/bny_pilot002`) — bu yerda takrorlanmaydi |
| 2026-12-15 | bny-20261215-0705-route-test | done | Doimiy fayllar yangilandi, integratsiyalar sinaldi (pastda) |

## Integratsiyalar (2026-12-15, faqat bepul o'qish / dry-run)
| Bo'g'in | Natija | Dalil |
|---|---|---|
| Loyiha testlari (bulut) | ✅ PASS | skill `run_tests.sh` 2/2, `isolation_check.py` PASS |
| Claude Project → n8n → Mac | ✅ | `holding_topshiriqlar` qatori (run_id route-test) + `mac_navbat` #151 → ~40 s da «tayyor», JSON Drive'da (1FFognXsRJIyyCHSCkm2rRQgD5fSg-wwc) |
| Mac `holding_run.py --dry-run --project bu-nimadan-yasalgan` | ✅ rc 0 | #151 |
| Mac Claude Code CLI | ✅ topildi | `~/.local/bin/claude` (#151) |
| Holding skill'lari Mac'da | ✅ ulangan, qayta o'rnatilmadi | #150: `bu-nimadan-yasalgan-production` va `quality-control` symlink KEPT |
| Blender (Mac) | ✅ `--version` rc 0 | #151. Blender MCP ham javob beradi, lekin hozir unda boshqa loyihaning saqlanmagan sahnasi ochiq — tegilmadi |
| ffmpeg (Mac) | ✅ rc 0 | #151 |
| Remotion 4 (Mac) | ✅ o'rnatilgan | `~/AgentOfis/remotion/node_modules/remotion` (#151); render sinalmagan |
| Keyframes Full Visual (Mac) | ◻️ o'rnatilgan | `~/AgentOfis/keyframes` (engine, editor, packs) — funksional sinalmagan |
| **DaVinci Resolve** | ❌ topilmadi | `/Applications` da yo'q (#151). Color grading hozircha Blender AgX/ffmpeg LUT bilan; o'rnatish egasi qarori (bepul versiya bor) |
| Three.js | ◻️ | bulutda/brauzerda mavjud; asosiy mahsulot modeli uchun ishlatilmaydi |
| ElevenLabs | ✅ o'qish | Creator tarif, 16 139 / 121 431 belgi ishlatilgan. Generatsiya qilinmadi (pullik) |
| YouTube UZ/EN credential | ✅ | exec 3535: UC64Du_9mPhBCpuzqpWohAcA «Bu nimadan yasalgan?», UCb-BaMR2SnRYF4BqIIKzUHA «What Is It Made Of?» |
| Instagram UZ/EN (Meta Graph) | ✅ | exec 3542/3545 Reels nashr qilingan |
| TikTok | ❌ yo'q | n8n credential va hisob topilmadi |
| Facebook sahifa | ❓ tekshirilmadi | n8n'da Instagram/Facebook Graph credential bor; alohida FB sahifa nashri sinalmagan |
| n8n Temur (0KuWuNEMdH802MVz) va bo'limlar | ◻️ chaqirilmadi | LLM tokeni sarflaydi; faqat egasi so'rasa |
| n8n PC01 jadvalli nashr (nV8M…, LCHF…) | ⚠️ hali aktiv | 14-dek bajarildi. Sana qo'riqchisi (`toISODate()==='2026-12-14'` + staticData) qayta nashrni to'xtatadi, lekin keraksiz aktiv triggerlar. O'chirish — egasi qarori |
| n8n agentlari (first-class) | — | n8n'da Agent artefakti yo'q; agentlar = `Bo'lim: …` sub-workflowlari |
| Drive natija fayllarini bulutdan o'qish | ⚠️ | Drive havolasi bor; mazmuni `mac_navbat.log` dan o'qildi |

## Ochiq savollar (egasi hal qiladi)
1. Hero 4K v2 ni tasdiqlaysizmi (yoki 3 kichik kamchilik tuzatilgan v3)? — pilot ishida.
2. DaVinci Resolve o'rnatilsinmi (bepul versiya)?
3. TikTok va Facebook profillari bormi? Bo'lsa nomlari.
4. EN diktor ovozi (ElevenLabs) — qaysi?
5. PC01 jadvalli nashr workflowlari (nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA) o'chirib qo'yilsinmi?
