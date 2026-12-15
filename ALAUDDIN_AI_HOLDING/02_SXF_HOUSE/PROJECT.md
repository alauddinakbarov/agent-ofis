# SXF HOUSE

**Missiya:** SXF HOUSE qurilish kompaniyasini boshqarish (obyektlar, kvartiralar bazasi, CRM, sotuv, to'lov va qarzdorlik nazorati, smeta, ombor, moliya, marketing) va Archivision studiyasi orqali chizmadan 3D, render, diagramma va interaktiv saytgacha vizual materiallar tayyorlash.

> ⚠️ Ochiq savol: brend kartasida "xususiy uylar", yangi topshiriqda "kvartiralar/bloklar". Egasi aniqlaguncha ikkalasi ham ma'lumot modelida qo'llab-quvvatlanadi (`../../sxf-house/schema.sql` da birlik turi).

## Ikki yo'nalish
| Yo'nalish | Maqsad | Asosiy natija | Joriy ish |
|---|---|---|---|
| Biznes (CRM) | Kvartiralar, mijozlar, shartnoma, to'lov, qarz, moliya | Supabase sxemasi + dashboard prototipi | «Audit SXF House and build CRM prototype» threadi, PR #2 (`sxf-house/`) |
| Archivision | PDF/DWG/SketchUp → 3D → render → diagramma → web | Bitta bino misolida prototip | «Build Archivision drawing-to-web prototype» threadi |

## Agentlar → vazifa → ijro joyi
| Agent | Vazifa | n8n workflow (id) | Asosiy skill | Holat |
|---|---|---|---|---|
| TEMUR | Strategiya, topshiriqni bo'limlarga bo'lish (ODAF) | Agent Ofis — Temur (yengil) `0KuWuNEMdH802MVz` | temur-holding-ceo, temur-buyruq | ⚠️ ishlaydi; LLM tokeni sarflaydi, chat public |
| Moliya | Daromad/xarajat, CBU kursi, oylik hisobot (to'lov qilmaydi) | Bo'lim: Moliya `rUtYII2X7ZcWv9Fg` | xlsx, small-business:cash-flow-snapshot | ◻️ SXF uchun sinalmagan |
| Smeta | Hajm, materiallar, Notion «Narxlar» asosida smeta | Bo'lim: Smeta `6rOuPDDXDemChAxA` | sxf-house-studio | ◻️ Narxlar bazasi tasdiqlanmagan |
| Huquq | Shartnoma qoralamasi/tahlili (yuridik maslahat emas) | Bo'lim: Huquq `6yvkyGNqKorKne8z` | small-business:contract-review | ◻️ |
| Arxitektura | Reja, chizma, DXF, 3D, render | Bo'lim: Arxitektura `U2fMnJzQ7QddpCRX` | archivision-studio, chizmadan-renderga, ai-architecture-studio | ✅ Mac Blender/FreeCAD |
| Analitika | Bozor va reklama natijalari tahlili | Bo'lim: Analitika `7xE6H2eIB7TTchuQ`, Natijalar tahlili `0V9qAyUORRl07Oqw` | data-analytics, marketing:performance-report | ◻️ SXF kanallari ulanmagan |
| Kreativ | Reklama g'oyasi, hook, ssenariy | Bo'lim: Kreativ `oW9XG5fcZRKxE1aU` | instagram-content-growth, reels-script | ◻️ |
| Video studiya | Reklama videolari, qurilish jarayoni videolari | Bo'lim: Video studiya `VrZZ92WCGtbJGbiO` | ai-video-director, hyperframes, remotion-* | ◻️ pullik qismi ruxsat bilan |
| Sayt studiyasi | Kompaniya sayti, kvartira tanlash sayti | Bo'lim: Sayt studiyasi `VhKDooaAO1UoJk2L` | scroll-tur-sayt, sayt-dizayn-didi, frontend-design | ◻️ |
| Automation Lab | n8n/Supabase/Telegram integratsiyalari | Bo'lim: Menejment va texnik `VHZqokYtRwU8qrgK`, Mac navbat `CaEMkNf3uzoI3pUY` | automation-lab-engineer, agent-ofis-n8n-boshqaruv | ✅ mac_navbat |
| Rasm studiyasi | Referensli fotoreal rasm (fal, pullik) | Rasm studiyasi — fal Nano Banana Pro `YAjlFJPcBuz4RF3s` | sxf-house-studio | ❌ nofaol (7-dek xato) |
| Sotuv | Lid, CRM, follow-up | — (Temur'da SOTUV tool o'chirilgan) | small-business:crm-autopilot, lead-triage | ❌ bo'lim yo'q |

## Dasturlar → vazifa → holat (2026-12-15)
| Dastur | Vazifa | Qayerda | Holat |
|---|---|---|---|
| n8n | Avtomatlashtirish, agentlar | n8n Cloud (MCP) | ✅ |
| Supabase | Kvartiralar va mijozlar bazasi | loyiha `agent-ofis` (MCP) | ⚠️ faqat chat xotira jadvali; SXF jadvallari yo'q; RLS o'chiq |
| Google Sheets / Excel | Hisob-kitob | Google MCP; Mac Excel MCP | ◻️ SXF asl jadvallari topilmagan |
| Google Drive | Shartnoma va hujjatlar | Drive MCP, n8n | ⚠️ SXF hisobot PDF'lari bor (boshqa akkauntdan); n8n RAG Drive OAuth xato |
| Notion | Vazifalar, Narxlar | Notion MCP, n8n | ◻️ SXF qoralamalari bor |
| Telegram | Mijoz va bildirishnoma | n8n (`Telegram account`, `... 2`) | ⚠️ faqat egaga tasdiq xabari; SXF kanal/bot tasdiqlanmagan |
| Blender 5.3 | 3D, material, animatsiya, render | bulut + Mac (mac_navbat) | ✅ |
| FreeCAD 1.1.4 | O'lchamli CAD | Mac (mac_navbat) | ✅ |
| Twinmotion | Fotoreal render | — | ❌ o'rnatilmagan (Epic Games Launcher bor — egasi o'rnatadi); hozircha Blender Cycles |
| SketchUp | Arxitektura modeli | — | ❌ Mac'da yo'q (probe 15-dek); .skp kirish uchun Shapr3D / FreeCAD import yoki egasi eksport qiladi |
| Adobe Illustrator | Tahrirlanadigan vektor | — | ❌ Mac'da yo'q (probe 15-dek) → yopiq path'li SVG/PDF, aniq belgilanib topshiriladi |
| Shapr3D, CAD Import (PDF→DWG), CAD Viewer Editor | CAD ko'rish/konvertatsiya | Mac (qo'lda) | ◻️ o'rnatilgan, avtomatlashtirilmagan |
| Figma, Canva, CapCut | Marketing grafikasi va qisqa video | Mac + MCP | ◻️ SXF uchun sinalmagan |
| DaVinci Resolve 21 | Montaj | Mac `~/Desktop` | ⚠️ bor, avtomatlashtirilmagan |
| Three.js / React / Remotion / FFmpeg / Playwright | Web, diagramma animatsiyasi, eksport, test | bulut + Mac | ✅ (Remotion Mac'da verified) |
| Meshy / Hexa3D / fal | Image-to-3D, fotoreal | pullik API | 💲 faqat ruxsat bilan, sinalmagan |
| 1618 Frames | Reklama ishlab chiqarish | — | ◻️ SXF uchun ish oqimi aniqlanmagan |

## Skill'lar → qachon ishlatiladi
| Skill | Vazifa | Manba |
|---|---|---|
| sxf-house-studio | SXF loyiha skill'i: vizualizatsiya, sayt, marketing, smeta yo'naltiruvchisi | `.claude/skills/sxf-house-studio` |
| archivision-studio | 14 arxitektura ishlab chiqarish rejimi | `../03_AI_ARCHITECTURE/.claude/skills/archivision-studio` |
| chizmadan-renderga | PDF reja → JSON → Blender model → render | claude.ai synced |
| scroll-tur-sayt, sayt-dizayn-didi | Interaktiv bino/kvartira tanlash sayti | claude.ai synced |
| quality-control | Har natija QC darvozasi | `../SHARED_SKILLS/quality-control` |
| xlsx, dataviz | Hisob-kitob va dashboard | claude.ai |
| small-business:* (cash-flow-snapshot, invoice-chase, contract-review, crm-autopilot) | Moliya, qarz, shartnoma, CRM tahlili — faqat qoralama, yuborish ruxsat bilan | plugin |
| social-media-skills:* (reels-script, instagram-growth, content-calendar) | Marketing kontent rejasi | plugin |
| agent-ofis-n8n-boshqaruv | Topshiriqni n8n/Temur/Mac'ga uzatish qoidasi | claude.ai synced |

Topilmagan (o'rnatilmagan) nomlar: "AI Architecture Production", "Keyframes Full Visual", "Professional Quality Control", "The Visual Story" — o'rniga `ai-architecture-studio`, Keyframes CLI (`~/AgentOfis/keyframes`), `quality-control` ishlatiladi.

## Topshiriq yo'li (Claude Project → ijro)
Claude Project chati → n8n `holding_topshiriqlar` (TW0JyjDFydqLdVcb) qatori → ijrochi:
`mac_navbat` (jsxRYankWBUfVZyL, Blender/FreeCAD/Python) · `claude_code` (mac_navbat → `holding_run.py --project sxf-house`) · `n8n_temur` (0KuWuNEMdH802MVz, LLM tokeni).
Natija → Google Drive havolasi → `natija` ustuni.
Avtomatik dispetcher (qoralama, nashr qilinmagan): `Holding — topshiriq dispetcheri` y2aqxH5UJSJuVYLh — `holat=yangi, ijrochi=claude_code, tasdiq=kerak_emas` qatorlarni mac_navbat'ga qo'yadi. Batafsil: `../INTEGRATIONS/claude_projects_bridge.md`.

## Brend
`brand/brand-card.md`. Karta bilan zid kelgan ko'rsatmada karta ustun. Archivision web ilovasi uchun alohida dizayn spetsifikatsiyasi `brand/brand-card.md` ichida.
