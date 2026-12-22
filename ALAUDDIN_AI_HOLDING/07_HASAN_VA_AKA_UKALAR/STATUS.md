# Hasan va aka-ukalar — holat

Yangilandi: 2026-12-15 (run_id `hasan-20261215-0645-route-test`).

## Jurnal
| Sana | run_id | Holat | Izoh |
|---|---|---|---|
| 2026-12-10 | — | joylangan | n8n exec 3225 va 3227: bir xil fayl ikki marta YouTube'ga yuklangan (id FPUY190ezwY, oXIC6znBrRM). Takror bo'lishi mumkin — YouTube Studio'da tekshirish kerak |
| 2026-12-11 | — | joylangan | 1-qism "Non nimadan tayyorlanadi?" — n8n exec 3361, YouTube id F9YFw-5WLz4, privacy `public` |
| 2026-12-15 | init | done | Workspace yaratildi (bootstrap) |
| 2026-12-15 | skill-v1 | done | Skill `hasan-aka-ukalar-studio`: validator PASS, tests PASS |
| 2026-12-15 | hasan-20261215-0645-route-test | done | Doimiy fayllar yangilandi, integratsiyalar sinaldi (pastda) |
| 2026-12-20 | — | o'tdi | Mac navbati to'xtagan edi, AE sinovi qoldirilgan |
| 2026-12-22 | hasan-20261222-0650-ae-test | done | AE real render: mac_navbat #291, `tests/ae_brand_test.py`. 3840x2160 25fps H.264 4 s, AE 7 s; Baloo2-ExtraBold va Nunito-Bold AE'da ishladi; brand_check PASS (98% brend rangi). Natija Drive'da |

## Integratsiyalar (2026-12-15, faqat bepul o'qish/dry-run)
| Bo'g'in | Natija | Dalil |
|---|---|---|
| Loyiha testlari (bulut) | ✅ PASS | `run_tests.sh` 4/4, `run_all.sh` ALL PASS, isolation PASS, validate_skill PASS |
| TEMUR marshruti | ✅ | `temur.py route` → hasan-va-aka-ukalar / hasan-aka-ukalar-studio |
| Claude → n8n → Mac | ✅ | holding_topshiriqlar qatori + mac_navbat #145 → 41 s da "tayyor", natija Drive'da |
| Mac `holding_run.py --dry-run` (hasan) | ✅ rc 0 | mac_navbat #145 |
| After Effects 2027 | ✅ real render | #291: ExtendScript (osascript DoScript) → renderQueue → 4K H.264, brand_check PASS. `aerender` CLI bilan alohida render sinalmagan |
| Blender (Mac) | ◻️ o'rnatilgan | #145; `hasan-ovoz/blender/sinov_ali_01.mp4` bor |
| ElevenLabs | ✅ o'qish | Creator tarif, 16 139 / 121 431 belgi |
| n8n YouTube joylash RfyTKgdBQfZx0Wvs | ⚠️ ishlaydi, xavfli sozlama | 3 ta muvaffaqiyatli qo'lda ijro; nofaol (publish qilinmagan) — pastga qarang |
| n8n Temur (0KuWuNEMdH802MVz) | ◻️ chaqirilmadi | LLM tokeni sarflaydi; egasi so'rasa |
| Brend shriftlari (Baloo 2, Nunito) Mac'da | ✅ o'rnatildi | #147: ~/Library/Fonts ga Baloo2[wght], Nunito[wght], Nunito-Italic[wght] (Google Fonts, OFL). AE'da #291 da ishladi |
| ElevenLabs oila voice_id lari | ❌ topilmadi | Brend kartasida yo'q; ElevenLabs'da "Hasan/Husan" nomli o'z ovozi topilmadi |
| Mac repo nusxasi | ⚠️ orqada | Mac HEAD d451e64, GitHub'da yangiroq commitlar bor |

## Ochiq savollar (egasi hal qiladi)
1. ~~Jadval~~ — hal qilindi 2026-12-15: haftada 1 ta sifatli video (`DECISIONS.md`).
2. Hasan, Husan, Ali ovozlari — egasi keyinroq tanlaydi (ElevenLabs).
3. ~~Privacy~~ — hal qilindi 2026-12-15: `public` qoladi; yakuniy video Claude loyiha chatida ko'rsatiladi, egasi tasdiqlagandan keyingina joylanadi.
4. 10-dekabrdagi ikki yuklash (FPUY190ezwY, oXIC6znBrRM) takrormi — kanalda qoldirilsinmi?
5. ~~Shriftlar~~ — o'rnatildi 2026-12-15 (mac_navbat #147).
