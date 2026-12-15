# Claude Projects → n8n → Temur → MacBook: ko'prik (2026-12-15)

## Sxema
```
Claude Project (claude.ai, n8n konnektori bilan)
  ├─ holding_topshiriqlar (n8n jadval TW0JyjDFydqLdVcb) ← har topshiriq bitta qator: project_id, run_id, ijrochi, tasdiq
  ├─ mac_navbat (jsxRYankWBUfVZyL) → Mac worker → Blender / FreeCAD / Python / Remotion → Google Drive → natija havolasi
  ├─ Temur workflow (0KuWuNEMdH802MVz, MCP orqali chaqiriladi) → 14 bo'lim (LLM tokeni sarflanadi)
  └─ Claude Code (bulut yoki Mac) ← skill va kod talab qiladigan ishlar; repo: ALAUDDIN_AI_HOLDING
```

## Bepul amaliy testlar (shu sessiya, 2026-12-15)
| Bo'g'in | Test | Natija |
|---|---|---|
| n8n MCP | workflow/ijro/jadval o'qish | ✅ |
| holding_topshiriqlar | jadval yaratildi, test qatori yozildi/o'qildi | ✅ |
| mac_navbat → Mac | probe v1/v2/v3 (faqat o'qish + kichik render) | ✅ 12–60 s ichida olindi, natija Drive'ga |
| Mac Blender 5.3.0 | Cycles 128x72 render | ✅ 1.7 s |
| Mac FreeCAD 1.1.4 | quti → STEP | ✅ hajm 180 000 000 mm³ |
| Mac Remotion 4 | still 320x180 | ✅ rasm Drive'da ko'rildi |
| Keyframes 0.2.14 | o'rnatilgan, doctor (8-dek) | ◻️ tayyor; ovoz kaliti yo'q; funksional render qilinmadi |
| Mac Claude Code 2.1.345 | `--version` | ◻️ bor; headless (`claude -p`) sinovi qilinmadi |
| Temur workflow | 13 muvaffaqiyatli ijro tarixi | ◻️ bugun chaqirilmadi (LLM tokeni sarflanadi) |
| Twinmotion, DaVinci Resolve | /Applications | ❌ o'rnatilmagan |

## Cheklovlar (yashirilmaydi)
- Claude Project chati repodagi skill fayllarini o'qiy olmaydi: qoidalar Project Instructions ichida beriladi, brend kartasi va MEMORY.md Project Knowledge'ga yuklanadi.
- Mac worker uchun Desktop va ~/Downloads/SXF_House papkalari `PermissionError` beradi (macOS maxfiylik ruxsati). Worker'ga Full Disk Access berilmaguncha u yerdan o'qib bo'lmaydi.
- Mac worker PATH'ida `claude` yo'q: to'liq yo'l `~/.local/bin/claude` bilan chaqiriladi.
- n8n'dagi topshiriq jadvalini avtomatik qayta ishlaydigan workflow hali yo'q: qatorni agent yoki Claude Code o'qib bajaradi. Avtomatik dispetcher yaratish production o'zgarishi hisoblanadi, shuning uchun ruxsat bilan qilinadi.
