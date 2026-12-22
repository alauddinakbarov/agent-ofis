# Hasan va aka-ukalar

**Missiya:** bolalar YouTube kanali @hasanvaakaukalar, rukn "Bu nimadan tayyorlanadi?": 3D multfilm qo'shiq-video epizodlar, 4K. Auditoriya 4–11 yosh bolalar va ota-onalar.

## Brend
Brend kartasi: `brand/brand-card.md` (qat'iy). Karta bilan zid kelgan har qanday ko'rsatmada karta ustun.

## Format (karta + `hasan-aka-ukalar-video-qoidalari`)
- YouTube 16:9, 3840x2160, 4–5 daqiqa + 2 ta 9:16 Shorts; ekranda subtitr yo'q.
- 12 soniyalik tayyor zastavka bilan boshlanadi (qayta yasalmaydi), keyin boshidan oxirigacha qo'shiq-video.
- Husan xato taxmin qiladi → Hasan tushuntiradi (diktor) → Ali kuldiradi; naqoratni uchalasi aytadi.
- Kadr 4 s (kamida 2 s), sekinlashtirilgan kadr yo'q; ovoz −14 LUFS.

## Kim nima qiladi
| Bosqich | Agent / ijrochi | Dastur | Skill | Pul |
|---|---|---|---|---|
| Mavzu, ssenariy, qo'shiq matni | Claude (bu loyiha) yoki n8n Kreativ bo'limi | Claude, web search (faktlar) | hasan-aka-ukalar-video-qoidalari | bepul (n8n — LLM tokeni) |
| Qo'shiq, ovozlar | Video studiya bo'limi / Claude | ElevenLabs Music + eleven_v3 | hasan-aka-ukalar-video-qoidalari | pullik, "ha" |
| Raskadrovka | Claude Code | `storyboard.py` | hasan-aka-ukalar-studio | bepul |
| Personaj va kadr rasmlari | Rasm studiyasi / Claude | Higgsfield, fal Nano Banana Pro (n8n), Blender | hasan-aka-ukalar-studio | pullik, "ha" (Blender bepul) |
| Video kadrlar | Video studiya / Claude | Higgsfield (Seedance), kadr ovozi o'chiriladi | hasan-aka-ukalar-video-qoidalari | pullik, "ha" |
| 3D model, render | mac_navbat → Mac | Blender 5.3 | hasan-aka-ukalar-studio | bepul |
| Montaj | mac_navbat → Mac | After Effects + aerender (ExtendScript) | hasan-aka-ukalar-video-qoidalari | bepul (AE holati: `STATUS.md`) |
| QC | Claude Code (bulut yoki Mac) | `brand_check.py`, `qc_check.py`, ffmpeg | quality-control | bepul |
| Joylash | n8n | "Hasan va aka-ukalar — YouTube joylash" (RfyTKgdBQfZx0Wvs) | — | bepul, nashr — "ha" |

To'liq xarita va holatlar: `PROFILE_REGISTRY.json`.

## Topshiriq yo'li (Claude Project chati → ijro)
Claude Project chati → n8n `holding_topshiriqlar` (TW0JyjDFydqLdVcb) qatori → ijrochi: `mac_navbat` (jsxRYankWBUfVZyL → Mac worker → Google Drive), `n8n_temur` (0KuWuNEMdH802MVz, LLM tokeni) yoki `claude_code` (Mac `holding_run.py`). Chat uchun ko'rsatma: `../INTEGRATIONS/claude_projects/07_HASAN_VA_AKA_UKALAR.md`.

## Bog'liq resurslar
- YouTube: @hasanvaakaukalar (n8n credential "xasan va aka ukalar").
- n8n: RfyTKgdBQfZx0Wvs (joylash, nofaol, faqat qo'lda/MCP orqali).
- Mac: `~/AgentOfis/hasan-ovoz/` (ovoz namunalari, Blender sinovi).
