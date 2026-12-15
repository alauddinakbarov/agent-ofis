# SXF HOUSE — holat

Belgilar: ✅ dalil bilan ishlaydi · ⚠️ ishlaydi, kamchilik bor · ❌ ishlamaydi/yo'q · ◻️ tekshirilmagan · 💲 pullik, ruxsatsiz sinalmaydi

## Jurnal
| Sana | run_id | Holat | Izoh |
|---|---|---|---|
| 2026-12-15 | init | done | Workspace yaratildi (bootstrap) |
| 2026-12-15 | skill-v1 | done | Skill `sxf-house-studio` yaratildi: validator PASS, tests/run_tests.sh PASS |
| 2026-12-15 | skill-archivision | done | Tashqi skill archivision-studio bog'landi |
| 2026-12-15 | sxf-20261215-route-test | done | Claude Project → `holding_topshiriqlar` (qator) → `mac_navbat` #143 → Mac → Drive: 24 s, `holding_run.py --project sxf-house --dry-run` rc 0. Natija: Drive `sxf_probe_v1.json` |
| 2026-12-15 | sxf-20261215-dispatcher | review | n8n `Holding — topshiriq dispetcheri` (y2aqxH5UJSJuVYLh) yaratildi, NASHR QILINMAGAN. Pin-data testi #3628 success: to'g'ri qator → mac_navbat, noto'g'ri (loyiha/run_id) → xato; Python skriptga argumentlar JSON literal orqali (kod in'ektsiyasi sinovi o'tdi). Real jadvallarga yozilmadi |
| 2026-12-15 | sxf-20261215-project-files | review | CLAUDE/PROJECT/STATUS/ROADMAP/QUALITY_STANDARDS yangilandi, PROFILE_REGISTRY.json yaratildi (PR) |

## Parallel ishlar (takrorlanmaydi)
- **CRM prototipi** — thread «Audit SXF House and build CRM prototype»: `sxf-house/` (calc.js + testlar, schema.sql `sxf_draft`, dashboard prototipi), draft PR #2. Egadan 10 ta umumiy savolga javob kutilmoqda.
- **Archivision prototipi** — thread «Build Archivision drawing-to-web prototype»: bitta bino PDF/SketchUp → 3D → render → diagramma → web.

## Integratsiyalar (2026-12-15 tekshiruvi)
| Bo'g'in | Holat | Dalil / muammo |
|---|---|---|
| Claude Project → n8n MCP (o'qish/yozish) | ✅ | workflow, credential, jadval o'qildi; `holding_topshiriqlar` ga qator yozildi |
| n8n `mac_navbat` → Mac worker | ✅ | #143 24 s ichida `tayyor`, natija Drive'da |
| Mac `holding_run.py` (sxf-house) | ✅ dry-run | cwd `02_SXF_HOUSE`, ruxsat/taqiq ro'yxati to'g'ri. To'liq `claude -p` ishga tushirilmadi (Claude limiti/hisob turi egasi tasdiqlamagan); avval #142 da automation-lab uchun ✅ |
| Mac'dagi repo nusxasi | ⚠️ | `~/AgentOfis/holding` = `claude/intelligent-rubin-g37zbg` @ d451e64 — bu PR'dagi yangi fayllar Mac'ga merge/pull'dan keyin tushadi |
| Mac `~/.claude/skills/sxf-house-studio` | ✅ | o'rnatilgan (probe) |
| Temur (`0KuWuNEMdH802MVz`) | ◻️ | chaqirilmadi (LLM tokeni); chat trigger public, SOTUV tool o'chirilgan |
| Rasm studiyasi fal (`YAjlFJPcBuz4RF3s`) | ❌ 💲 | nofaol, 7-dek qo'lda sinov xato |
| Supabase (`agent-ofis`) | ⚠️ | faqat `n8n_chat_histories`, RLS o'chiq; SXF jadvallari yo'q (CRM threadi `sxf_draft` sxemasini taklif qilgan, qo'llanmagan) |
| Google Drive | ⚠️ | SXF hisobot PDF'lari bor (boshqa akkauntdan ulashilgan, shaxs ismlari bor); n8n RAG Drive OAuth 82/82 xato |
| Notion | ◻️ | SXF qoralamalari bor; «Narxlar» bazasi tasdiqlanmagan |
| Telegram (SXF mijoz kanali/bot) | ❌ | n8n'da SXF uchun alohida Telegram credential yo'q; mavjudlari egaga tasdiq xabari uchun |
| Instagram / Facebook SXF | ❌ | n8n'da SXF Meta credential yo'q; profil nomi tasdiqlanmagan (`PROFILE_REGISTRY.json`) |
| Sotuv bo'limi | ❌ | n8n'da yo'q |
| Blender / FreeCAD (Mac) | ✅ | probe v3 (avvalgi) + bugungi mavjudlik |
| Twinmotion, SketchUp, Illustrator | ❌ | Mac'da yo'q (probe #143) |
| Shapr3D, CAD Import PDF→DWG, DaVinci Resolve | ◻️ | o'rnatilgan, avtomatlashtirilmagan |
| Meshy / Hexa3D / fal | 💲 | ruxsatsiz sinalmaydi |

## Egasi qaror qilishi kerak
- Dispetcherni nashr qilish: har 5 daqiqada `holding_topshiriqlar` dagi `claude_code` qatorlarini Mac Claude Code'ga avtomatik beradi. Oldin: Mac'dagi Claude Code obuna bilanmi yoki API kalit bilanmi (Mac Terminal: `claude` → `/status`)?

## Ochiq savollar (egaga)
1. ✅ Javob (egasi, 2026-12-15): SXF HOUSE ko'p qavatli turar joy quradi, pastki qavatda magazinlar (tijorat). Keyingi qadam: 5 ta blokning tuzilmasi (planirovkalardan) → egasi tasdig'i → keyingi bosqich.
2. SXF rasmiy Instagram/Telegram/sayt havolalari va kim boshqaradi?
3. Brend: logotip fayli, asosiy rang, shrift.
4. Asl sotuv jadvallari (Sheets/Excel) qayerda?
