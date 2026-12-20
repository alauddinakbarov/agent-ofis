# Integratsiyalar holati — 2026-12-15 (bulut sessiyasidan haqiqiy so'rov bilan)

"✅ tekshirildi" = shu sessiyada real o'qish so'rovi javob berdi. "◻️ mavjud" = ulagich ro'yxatda bor, lekin chaqirilmadi (pul sarflamaslik yoki kerak bo'lmagani uchun). Hech qanday pullik so'rov yuborilmadi.

| Integratsiya | Holat | Dalil / izoh |
|---|---|---|
| n8n Cloud MCP (akbaroff.app.n8n.cloud) | ✅ tekshirildi | 38 workflow, 27 credential nomi, 3 jadval o'qildi |
| Mac worker (mac_navbat) | ✅ tekshirildi (15-dek) | probe v1/v2/v3 bajarildi: Blender, FreeCAD, Remotion testlari o'tdi. Tafsilot: `claude_projects_bridge.md` |
| Google Drive | ✅ tekshirildi | Mac natijalar papkasidagi s2ref fayllari topildi |
| Notion | ✅ tekshirildi | Workspace "Aluddin Akbarov's Notion" |
| Supabase | ✅ tekshirildi | Loyiha `agent-ofis` ACTIVE_HEALTHY (ap-south-1, Postgres 17) |
| Higgsfield | ✅ tekshirildi | Ultra tarif, 5 980.51 kredit |
| ElevenLabs | ✅ tekshirildi | Creator tarif, 16 139 / 121 431 belgi ishlatilgan |
| Qdrant | ◻️ n8n credential orqali | `Xotira — matn/hujjat yuklash` workflowlari aktiv; bevosita chaqirilmadi |
| Telegram | ◻️ n8n credential orqali | Tasdiq va xabar oqimlarida; chaqirilmadi |
| YouTube / Instagram (Graph) | ◻️ n8n credential orqali | Nashr oqimlari; nashr ruxsatsiz — chaqirilmadi |
| Canva, Figma, Everygen, Picsart, HyperFrames, Gmail, Google Docs/Sheets | ◻️ mavjud | Ulagichlar ro'yxatda; bu topshiriqda kerak bo'lmadi |
| GitHub (gh) | ✅ | `alauddinakbarov/agent-ofis` repo, `claude/intelligent-rubin-g37zbg` branch |
| Plugin MCP'lar (github plugin, asana, slack, hubspot, stripe va b. ~40) | ❌ ulanmadi | Bulut tarmoq siyosati hostlarni bloklaydi (proxy 403). Holdingga hozir kerak emas |
| datadog plugin | ❌ avtorizatsiya kerak | Kerak emas |
| MacBook (Remote Control papka) | ❌ ulanmagan | `list_computer_folders` bo'sh — Desktop, ~/.claude, ~/.agents, Keyframes paketini o'qib bo'lmadi |

## Vositalar (bulut konteyner)
`stack_cloud_container.md`: bpy 5.3.1 (Cycles CPU, OIDN), ffmpeg 6.1, Python 3.13, Node 22, Chromium, ImageMagick 6, gh. Blender GUI, FreeCAD, After Effects, DaVinci, Twinmotion — bulutda YO'Q (Mac'da bor-yo'qligi tekshirilmadi; Blender 5.3.0 Mac'da borligi mac_navbat logidan ma'lum).

## Mac dasturlari (probe 2026-12-15, macOS 26.6.2 arm64)
Blender 5.3.0 ✅ test · FreeCAD 1.1.4 ✅ test · Remotion 4.0.548 ✅ test · Keyframes 0.2.14 (full-visual 0.2.2) ◻️ o'rnatilgan · Claude Code 2.1.345 ◻️ · Node 26.13.1, uv, ffmpeg ◻️ · CapCut, Shapr3D, Figma, Canva, Cursor, VS Code, Claude Desktop ◻️ ilova bor · Claude Desktop MCP: blender, excel, freecad ◻️ · **Twinmotion ❌ o'rnatilmagan** · DaVinci Resolve 21.2.1 ✅ bor (`~/Desktop/DaVinci Resolve.app`, probe #148); After Effects 2027 ✅ (aerender, #146).
`~/.claude/skills` ichida faqat `synced` bor: holding skill'lari Mac'ga hali ulanmagan (`SHARED_SKILLS/install_shared_skills.sh`).
