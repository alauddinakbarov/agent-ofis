# Nega shunday? — agentlar, dasturlar va skill'lar xaritasi

Bu fayl boshqa AI agentlar (Claude Code, Codex, n8n agentlari) uchun. Asosiy qoidalar `CLAUDE.md` da.
Kirish nuqtasi: TEMUR (`../00_TEMUR`). Topshiriq `run_id` bilan keladi. Natija `output/<run_id>/` yoki `production/<run_id>/`, hisobot `reports/<run_id>.md`.

## 12 agent → vazifa → dastur → skill
| Agent | Vazifa (chiqishi) | Dastur / vosita | Skill | Ruxsat |
|---|---|---|---|---|
| Tadqiqotchi | savol topish, mavzu bahosi → `research/topics-*.md` | WebSearch, birlamchi manbalar | `research`, `content-research-and-sourcing`, `idea-generation-and-ideation` | bepul |
| Fakt tekshiruvchi | har da'voga so'zma-so'z iqtibos + URL → script.md "Tekshirilgan faktlar" | web-fetch | `nega-shunday-physics` (references/sources.md), `content-research-and-sourcing` | bepul |
| Kreativ | vizual g'oya, metafora, taqqoslash | — | `sochniy-video-darajasi`, `idea-refine` | bepul |
| Hookchi | birinchi 2 s: savol/kutilmagan da'vo | — | `hook-writer`, `reels-script` | bepul |
| Ssenariynavis | o'zbekcha tabiiy matn, kadr ro'yxati | — | `nega-shunday-reels-qoidalari`, `short-form-video-script`, `scripting-and-storyboarding` | bepul |
| Rejissyor | storyboard, kamera, ritm (≤2,8 s kadr) | Blender, Three.js | `nega-shunday-reels-qoidalari`, `ai-video-director` | bepul |
| 3D/vizual rassom | ilmiy 3D aktiv, Freestyle qatlamlar | Blender 5.3 (Mac + bulut bpy), Three.js | `nega-shunday-physics`, `manim-video` (formula), `anima` (anatomiya/molekula) | bepul |
| Ovoz | diktor "Davronbek" (agoC45V78njTIxYzwmSb) | ElevenLabs | `ai-voiceover` | **pullik — ruxsat** |
| Musiqa | pad, SFX, miks −14 LUFS | Python sintez, ffmpeg | `ai-music-and-sound` | bepul (pullik musiqa — ruxsat) |
| Montajchi | kompozit, subtitr, eksport | compose.py / Remotion / After Effects 2027 (Mac, aerender) / FFmpeg | `remotion-best-practices`, `davinci-resolve-editor`, `video-use` | bepul |
| Video nazoratchi | QC: texnik + ilmiy + vizual | qc_check.py, ffprobe, ebur128 | `quality-control` | bepul |
| Prodakshn | GitHub Pages media + navbat qatori | git, n8n (queue d6bUzM38HxFKlpHS) | `nega-shunday-physics`, `instagram-reels-publishing` | **nashr — ruxsat** |
| Analitika | Reels ko'rsatkichlari → keyingi mavzu bahosi | Instagram Graph insights (n8n orqali, rejada) | `analytics-and-reporting`, `experimentation-and-ab-testing` | bepul (yangi workflow yoqish — ruxsat) |

## Dasturlar holati (2026-12-15, tekshirilgan)
| Dastur | Holat | Dalil |
|---|---|---|
| Blender | ✅ Mac 5.3.0 (MCP javob berdi) · ✅ bulut bpy 5.3.1 | pilot 3D panjara bulutda render qilindi |
| Three.js | ✅ Node 22 (bulut), Three.js MCP | — |
| Remotion | ✅ Mac 4.0.548 (holding probe) | `../INTEGRATIONS/claude_projects_bridge.md` |
| FFmpeg | ✅ bulut 6.1, Mac ✅ | pilot eksporti |
| After Effects 2027 | ✅ Mac'da o'rnatilgan, aerender bor | mac_navbat probe 122 |
| DaVinci Resolve | ❌ o'rnatilmagan | holding probe; o'rnatish faqat egasi |
| ElevenLabs | ✅ hisob bor (Creator) | holding integrations_status; pullik |
| Keyframes | ◻️ Mac'da o'rnatilgan (0.2.14), ovoz kaliti yo'q | holding probe v4 |
| n8n | ✅ MCP: credential, autoposter, queue o'qildi | `PROFILE_REGISTRY.json` |
| "The Visual Story" | ❓ tizimda topilmadi (skill, ilova yoki MCP sifatida yo'q) | egasidan aniqlashtirish kerak |

## Eslatmalar
- Mac Blender MCP'da hozir boshqa loyiha sahnasi ochiq: unga tegilmaydi; Nega shunday 3D ishlari bulut bpy yoki alohida .blend faylda.
- n8n workflowlar: FwCmbDK9TkjipLjB (aktiv, umumiy), whRjL2H6M6fAXr87 (eski, nofaol).
- Sifat nazorati: `../SHARED_SKILLS/quality-control` (`qc_check.py`).
