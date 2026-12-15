# Bu nimadan yasalgan? — PREMIUM TECH MEDIA

**Missiya:** buyumlar, texnologiyalar, avtomobillar, elektronika va mexanik qurilmalarning ichki tuzilishi, ishlab chiqarilishi va yig'ilishini premium fotorealistik CGI videolar orqali ko'rsatish.
**Vizual daraja:** premium mahsulot reklamasi (exploded view, cutaway, X-ray, macro, PBR, studio light, DOF, motion blur, fizik to'g'ri animatsiya).

## Kanallar (to'liq ma'lumot: `PROFILE_REGISTRY.json`)
| Profil | Til | Holat (2026-12-15) |
|---|---|---|
| YouTube «Bu nimadan yasalgan?» @nimadanyasalgan | UZ | ✅ n8n credential bilan tasdiqlangan |
| YouTube «What Is It Made Of?» @whatsinside.explained | EN | ✅ n8n credential bilan tasdiqlangan |
| Instagram nimadanyasalgan | UZ | ✅ n8n orqali Reels joylangan (14-dek) |
| Instagram whatsinside_explained | EN | ✅ n8n orqali Reels joylangan (14-dek) |
| TikTok | UZ/EN | ❓ topilmadi (n8n'da credential yo'q) |
| Facebook | UZ/EN | ❓ tekshirilmagan |

## Video formatlari
- Uzunlik 90–120 s (to'liq video); pilot 10–15 s.
- 16:9 3840×2160 (YouTube) va 9:16 1080×1920 (Reels/Shorts/TikTok) — **vertikal uchun alohida kompozitsiya** (crop emas).
- 30 fps boshlang'ich standart.

## Agent → dastur → skill xaritasi
| # | Agent | Vazifa | Ijrochi (qayerda ishlaydi) | Dastur | Skill |
|---|---|---|---|---|---|
| 1 | Kreativ | Original g'oya, mavzu | n8n `Bo'lim: Kreativ` (oW9XG5fcZRKxE1aU) yoki Claude | LLM | bu-nimadan-yasalgan-production, idea-generation-and-ideation |
| 2 | Hookchi | Birinchi 3 soniya | Claude (Code/Project) | — | hook-writer, sochniy-video-darajasi |
| 3 | Ssenariynavis | Ssenariy (UZ va EN alohida) | Claude; tarjima uchun n8n `Bo'lim: Tarjima` (yWnvltvSUBOmkZnT) | — | short-form-video-script, scripting-and-storyboarding |
| 4 | Rejissyor | Sahna, kamera, storyboard | Claude Code | The Visual Story tamoyillari | ai-video-director, bu-nimadan-yasalgan-production |
| 5 | Rasm studiyasi | Tasdiqlangan vizual aktiv, referens | n8n `Bo'lim: Rasm studiyasi` (EuSF0RWoNc3FBTNZ) / fal (pullik, o'chiq) | Blender render, fal Nano Banana Pro | image-prompt, nano-banana |
| 6 | 3D ijrochi | Model, material, yorug'lik, animatsiya | Claude Code → Mac `mac_navbat` (Blender Metal) yoki bulut bpy | Blender 5.3 Cycles; Three.js (procedural, yordamchi) | bu-nimadan-yasalgan-production, pc-video-fon-tizimi, teardown/machine (prototip) |
| 7 | Ovoz | Diktor | n8n `Bo'lim: Video studiya` (VrZZ92WCGtbJGbiO) yoki ElevenLabs konnektori — pullik, ruxsat bilan | ElevenLabs (Farruh UZ; EN ovozi tanlanmagan) | ai-voiceover |
| 8 | Musiqa | Sound design, SFX | Claude Code (numpy/ffmpeg sintez) | ffmpeg, Python | ai-music-and-sound |
| 9 | Subtitr | Titrlar | Claude Code / Mac | Remotion 4, ElevenLabs Scribe (pullik) | remotion-captions, captions-and-clipping |
| 10 | Montajchi | Kompozitsiya, timeline | Mac (Keyframes, Remotion), Claude Code | Keyframes Full Visual, Remotion, DaVinci Resolve (o'rnatilgani tekshirilmoqda) | remotion-best-practices, davinci-resolve-editor, hyperframes |
| 11 | Video nazoratchi | Mustaqil QC | Claude Code (ijrochidan alohida sessiya) | ffmpeg/ffprobe, qc_check.py | quality-control, verification-before-completion |
| 12 | Prodakshn | Nashrga tayyorlash, metadata, joylash | n8n `Prodakshn — joylash (tasdiqli)` (CY4n4skYO6i3tkjL) + `Bo'lim: Prodakshn va portfolio` — faqat egasi «ha»si bilan | YouTube/Instagram API (n8n) | youtube-publishing-and-metadata, instagram-reels-publishing, thumbnail-design |
| 13 | Analitika | Retention, watch time, engagement | n8n `Bo'lim: Natijalar tahlili` (0V9qAyUORRl07Oqw), `Bo'lim: Analitika` (7xE6H2eIB7TTchuQ) | YouTube/Instagram statistikasi | analytics-and-reporting |
| — | TEMUR | Marshrut, run_id, darvoza | `../00_TEMUR`, n8n Temur (0KuWuNEMdH802MVz) | temur.py | temur-holding-ceo, temur-buyruq |

## Dasturlar va vazifalari
- **Blender Cycles** — asosiy fotoreal 3D (model, PBR, yorug'lik, render). Mac Metal GPU (`mac_navbat`) yoki bulut bpy 5.3.1 CPU.
- **Keyframes Full Visual** — vizual ishlab chiqarish (Mac `~/AgentOfis/keyframes`).
- **Remotion** — timeline, kinetic typography, compositing (Mac `~/AgentOfis/remotion`).
- **Three.js** — procedural 3D (yordamchi; asosiy mahsulot modeli emas).
- **DaVinci Resolve** — color grading va finishing (Mac'da o'rnatilgani: `STATUS.md`).
- **FFmpeg** — eksport, loudness, QC.
- **ElevenLabs** — diktor (zarur bo'lsa, pullik).
- **Claude Code** — texnik ijro (bulut + Mac headless `holding_run.py`).
- **n8n** — agentlar, topshiriq kirish qutisi (`holding_topshiriqlar`), render navbati (`mac_navbat`), nashr.
- **The Visual Story** (Bruce Block) — makon, rang, harakat, ritm, kontrast tamoyillari storyboard va visual bible'da.

## Brend
`brand/brand-card.md`. Karta bilan zid kelgan ko'rsatmada karta ustun (2026-12-15 premium brif bilan yangilangan).
