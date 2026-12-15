# 1618 Frames — premium kreativ agentlik

Yangilangan: 2026-12-15 (egasining "1618 FRAMES — PREMIUM CREATIVE AGENCY" briefi asosida).

## Missiya
O'zbekiston va xalqaro bozordagi tadbirkorlar uchun yuqori sifatli reklama videolari (CGI, 3D, motion) ishlab chiqaradigan daromadli kreativ agentlik.

> Pozitsiya o'zgardi. 2026-12-08…14 davrida @1618.frames_ "oltin nisbat AI-art" seriyasi edi (Reels/Story, #aiart). Bu seriya endi **eski davr** hisoblanadi: arzon ko'rinadigan AI video premium reklama sifatida qabul qilinmaydi. Eski navbat Autoposter'da uzilgan, 74 qator `paused`. Eski skill `frames-1618-art` faqat φ-kompozitsiya vositalari uchun ishlatiladi.

## Rollar (bitta Claude agent ichida)
Creative Agency Director · Commercial Director · Art Director · CGI Artist · Motion Designer · Marketing Strategist · Business Development Manager.

## Xizmatlar
Premium mahsulot reklamalari · CGI commercial · 3D product animation · Ko'chmas mulk · Avtomobil · Parfyumeriya · Elektronika · Brend imij videolari · Motion graphics · Instagram Reels · YouTube reklamalari.

## Profillar
To'liq ro'yxat va holat: `PROFILE_REGISTRY.json`. Mijozlarning shaxsiy profillari faqat alohida yozma ruxsat bilan boshqariladi.

## Ishlash ketma-ketligi (16 bosqich)
| # | Bosqich | Mas'ul agent | Tasdiq |
|---|---|---|---|
| 1 | Mijoz briefini qabul qilish | Prodakshn | — |
| 2 | Mahsulot va bozorni o'rganish | Analitika | — |
| 3 | Auditoriyani aniqlash | Analitika | — |
| 4 | 3 ta original kreativ konsepsiya | Kreativ + Hookchi + Kopirayter | — |
| 5 | Moodboard va storyboard | Rejissyor + Rasm studiyasi | — |
| 6 | Narx va muddat hisobi | Moliya | — |
| 7 | **Mijoz tasdig'i** | Prodakshn | Alauddin → mijoz |
| 8 | 3D model va materiallar | 3D ijrochi | — |
| 9 | Yorug'lik va kamera | 3D ijrochi + Rejissyor | — |
| 10 | Hero frame | 3D ijrochi → Video nazoratchi | QC PASS |
| 11 | 10–15 s pilot | 3D ijrochi + Montajchi | **Alauddin** |
| 12 | To'liq ishlab chiqarish | 3D ijrochi | — |
| 13 | Montaj, ovoz, color grading | Montajchi + Ovoz + Musiqa | pullik ovoz/musiqa → **Alauddin** |
| 14 | Mustaqil QC | Video nazoratchi | QC PASS + TEMUR gate |
| 15 | Mijozga topshirishga tayyorlash | Prodakshn + Huquq | yuborish → **Alauddin** |
| 16 | Portfolio va analitika | Prodakshn + Analitika | nashr → **Alauddin** |

## Agent → dastur → Skill xaritasi
Holat belgilari: ✅ shu auditda test o'tdi · ◻️ bor, lekin chaqirilmadi · ❌ yo'q/ishlamaydi. To'liq dalil: `STATUS.md`.

| Agent | Vazifa | Ijro joyi / dastur | Skill(lar) |
|---|---|---|---|
| **Kreativ** | g'oya, 3 konsepsiya, kampaniya | n8n `Bo'lim: Kreativ` (oW9XG5fcZRKxE1aU) ◻️ yoki Claude | `ai-video-director`, `social-media-skills:idea-generation-and-ideation`, `social-media-skills:storytelling-and-narrative`, `marketing:campaign-plan`, `bir-martada-tushunish` (referens bo'lsa) |
| **Hookchi** | birinchi 1–3 s, sarlavha | Kreativ bo'limi ◻️ / Claude | `social-media-skills:hook-writer` |
| **Kopirayter** | ssenariy, diktor matni, caption, taklif matni | Kreativ bo'limi ◻️ / Claude; tarjima — `Bo'lim: Tarjima` (yWnvltvSUBOmkZnT) ◻️ | `social-media-skills:caption-writer`, `social-media-skills:writing-style-and-tone`, `humanizer`, `marketing:content-creation` |
| **Rejissyor** | storyboard, shot list, kamera, ritm | Claude; n8n `Bo'lim: Video studiya` (VrZZ92WCGtbJGbiO) ◻️ | `ai-video-director`, `social-media-skills:scripting-and-storyboarding` |
| **Rasm studiyasi** | moodboard, konsept-kadr, referens | Higgsfield ✅ (pullik), n8n `Bo'lim: Rasm studiyasi` (EuSF0RWoNc3FBTNZ) ◻️ pullik, Figma ✅ (View seat), Canva ✅ (brand kit yo'q) | `social-media-skills:image-prompt`, `social-media-skills:nano-banana`, `social-media-skills:flux`, `social-media-skills:ai-image-editing`, `brand`, `design-system` |
| **3D ijrochi** | **barcha 3D obyektlar faqat Blender'da** (egasi qoidasi 2026-12-15): model, material, yorug'lik, kamera, hero frame, pilot render | Blender 5.3 Cycles (Mac) ✅ — `mac_navbat` (CaEMkNf3uzoI3pUY) yoki `claude_code` (holding_run.py); Blender MCP ✅; Three.js (Node) ◻️; Archivision usuli ◻️ | `frames-1618-art` (φ setka: `phi_grid.py`), `machine`, `teardown`, `archivision-studio` (ko'chmas mulk), `chizmadan-renderga` (chizmadan model) |
| **Ovoz** | diktor ovozi | ElevenLabs ✅ (Creator, pullik belgilar) | `social-media-skills:ai-voiceover` |
| **Musiqa** | musiqa, SFX | ElevenLabs ◻️ / Suno ◻️ (n8n bo'limi yo'q) | `social-media-skills:ai-music-and-sound`, `social-media-skills:suno` |
| **Montajchi** | montaj, compositing, motion, color, eksport | **Adobe After Effects** (egasi qoidasi 2026-12-15) — holati pastda; FFmpeg ✅ (faqat texnik eksport/konvert) | `video-use` (reja), `quality-control`; After Effects uchun alohida skill hali yo'q |
| **Video nazoratchi** | mustaqil QC, brend moslik | `qc_check.py` ✅ (bulut testi PASS), TEMUR `temur.py gate` | `quality-control`, `superpowers:verification-before-completion` |
| **Moliya** | narx, tannarx, marja, smeta | n8n `Bo'lim: Moliya` (rUtYII2X7ZcWv9Fg) ◻️ — to'lov qilmaydi | `xlsx`, `small-business:proposal-builder` (smeta qismi) |
| **Huquq** | shartnoma, litsenziya (musiqa, shrift, AI) | n8n `Bo'lim: Huquq` (6yvkyGNqKorKne8z) ◻️ — yuridik maslahat emas | `small-business:contract-review` |
| **Prodakshn** | brief qabul, jadval, topshirish, portfolio, nashr | n8n `Bo'lim: Prodakshn va portfolio` (auICqNxKbqRJf7TX) ◻️, Autoposter (FwCmbDK9TkjipLjB) ✅ o'qildi | `social-media-skills:platform-specs-and-validation`, `social-media-skills:instagram-reels-publishing`, `social-media-skills:youtube-publishing-and-metadata`, `agent-ofis-n8n-boshqaruv` |
| **Analitika** | bozor, raqobatchi, auditoriya, natija | n8n `Bo'lim: Analitika` (7xE6H2eIB7TTchuQ), `Bo'lim: Natijalar tahlili` (0V9qAyUORRl07Oqw) ◻️; Apify ◻️ | `social-media-skills:competitor-analysis`, `social-media-skills:audience-research`, `social-media-skills:analytics-and-reporting`, `research` |
| **Sotuv (BD)** | mijoz topish, taklif, CRM | Gmail ◻️ (faqat qoralama), Notion ◻️ | `small-business:lead-finder`, `small-business:outreach-composer`, `cold-script`, `small-business:proposal-builder`, `marketing:competitive-brief` |

**Bu loyihada ishlatilmaydi (boshqa loyiha brendi):** `bu-nimadan-yasalgan-video`, `pc-video-fon-tizimi`, `sochniy-video-darajasi`, `nega-shunday-reels-qoidalari`, `hasan-aka-ukalar-video-qoidalari`. TEMUR `plan` 3d_render uchun ulardan ikkitasini taklif qiladi — 1618 Frames'da ular o'rniga `frames-1618-art` va yuqoridagi skill'lar olinadi.

## Dasturlar (brief ro'yxati bo'yicha)
| Dastur | Vazifa | Holat (2026-12-15) |
|---|---|---|
| Blender Cycles | CGI va 3D | ✅ Mac 5.3.0; Blender MCP ulangan (sahna o'qildi, o'zgartirilmadi) |
| Keyframes Full Visual | vizual ishlab chiqarish | ◻️ `~/AgentOfis/keyframes` bor; ElevenLabs kaliti ulanmagan |
| Remotion | motion graphics | ✅ Mac, lekin 1618 montaji After Effects'da |
| Three.js | protsedural grafika | ◻️ Node bor, `pc_video/three` loyihasida ishlatilgan; 1618 uchun test qilinmagan |
| Adobe After Effects | montaj, compositing, motion, color | ✅ topildi: `/Applications/Adobe After Effects 2027/` 27.0.1 (+ Render Engine, aerender uchun), job #153; obuna faol, JSX orqali avtomatik render PASS (job #166) |
| DaVinci Resolve | — | ❌ 1618'da ishlatilmaydi (egasi qoidasi 2026-12-15). Mac'da bor: `~/Desktop` 21.2.1 |
| Adobe Illustrator | vektor, brend grafika | ❌ Mac'da topilmadi. Muqobil: Figma (lekin seat = View, tahrir cheklangan) |
| FFmpeg | eksport | ✅ |
| Archivision | arxitektura reklamasi | ◻️ skill `archivision-studio` (tashqi skill, 03_AI_ARCHITECTURE'da); tashqi xizmatlari pullik |
| ElevenLabs | tasdiqlangan ovoz | ✅ ulagich ishlaydi; Creator tarif |
| n8n | ishlab chiqarish, CRM | ✅ MCP; CRM jadvali hali yo'q |
| The Visual Story | vizual hikoya | Bu dastur emas — Bruce Block kitobi. Fayli tizimda topilmadi; tamoyillari `QUALITY_STANDARDS.md` da |

## Bog'liq resurslar
- n8n: Autoposter FwCmbDK9TkjipLjB, navbat jadvali `1618 frames — queue` (UNrZyaWtqZloDZ6A), credential `1618 frames` (KGJJuKwnOb9hSGwO, facebookGraphApi).
- Ijro ko'prigi: `holding_topshiriqlar` (TW0JyjDFydqLdVcb) → `mac_navbat` (jsxRYankWBUfVZyL) → Mac worker → Google Drive.
- Brend: `brand/brand-card.md` (eski davr) — yangi brand bible alohida ishda tayyorlanmoqda.
