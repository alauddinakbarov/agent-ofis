# Claude Projects → n8n → Temur → MacBook: ko'prik (2026-12-15)

## Sxema
```
Claude Project (claude.ai, n8n konnektori bilan)
  ├─ holding_topshiriqlar (n8n jadval TW0JyjDFydqLdVcb) ← har topshiriq bitta qator: project_id, run_id, ijrochi, tasdiq
  ├─ mac_navbat (jsxRYankWBUfVZyL) → Mac worker → Blender / FreeCAD / Python / Remotion → Google Drive → natija havolasi
  ├─ Temur workflow (0KuWuNEMdH802MVz, MCP orqali chaqiriladi) → 14 bo'lim (LLM tokeni sarflanadi)
  └─ Claude Code: mac_navbat python job → holding_run.py → `claude -p` loyiha papkasida (skill, QC) → natija Drive'ga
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
| Keyframes 0.2.14 | doctor (15-dek, probe v4) | ◻️ hammasi ok; ovoz kaliti yo'q (egasi kirishi kerak); transkripsiya modeli birinchi ishlatishda o'rnatiladi |
| Mac Claude Code 2.1.345 | worker'dan `claude -p` (probe v4) | ✅ `HOLDING_OK`, 1.9 s, xato yo'q |
| holding_run.py | mac_navbat qator 142, automation-lab xulosa topshirig'i | ✅ 18.8 s, 7 tur, sonnet; `holding_run_xulosa.md` Drive'da, mazmuni STATUS/MEMORY'ga mos. Hisobotdagi `total_cost_usd` 0.23 — ro'yxat narxi ekvivalenti; Mac'dagi Claude Code obuna bilan kirgan bo'lsa alohida to'lov yo'q, API kalit bilan bo'lsa haqiqiy xarajat (egasi tekshiradi: Mac Terminal'da `claude` → `/status`) |
| Temur workflow | 13 muvaffaqiyatli ijro tarixi | ◻️ bugun chaqirilmadi (LLM tokeni sarflanadi) |
| Twinmotion | /Applications | ❌ o'rnatilmagan |
| DaVinci Resolve 21.2.1 | mdfind (#148) | ✅ `~/Desktop` da (Desktop TCC tufayli worker'dan skript bilan ishlatish uchun /Applications ga ko'chirish tavsiya — egasi) |
| After Effects 2027 | aerender -help (#146) | ✅ |

## Cheklovlar va ularni yopish qadamlari (yashirilmaydi)
- Claude Project chati repodagi skill fayllarini o'qiy olmaydi: qoidalar Project Instructions ichida beriladi, brend kartasi va MEMORY.md Project Knowledge'ga yuklanadi. Skill talab qiladigan ish `claude_code` ijrochisiga (holding_run.py) beriladi.
- **Desktop/Downloads/Documents: PermissionError (macOS TCC).** Worker `launchd` ostida Xcode Python 3.9 bilan ishlaydi. Yopish (egasi, 1 daqiqa): System Settings → Privacy & Security → Full Disk Access → «+» → Cmd+Shift+G → `/Applications/Xcode.app/Contents/Developer/Library/Frameworks/Python3.framework/Versions/3.9/Resources/Python.app` → yoqish → worker'ni qayta ishga tushirish (yoki Mac'ni qayta yoqish). Xavfsizroq muqobil: kerakli fayllarni `~/AgentOfis/kirish/` ga ko'chirib qo'yish (TCC talab qilmaydi).
- **Keyframes ovozi (ElevenLabs kaliti yo'q).** Kalit chat/faylga yozilmaydi; egasi Mac Terminal'da: `cd ~/AgentOfis/keyframes && npx -y @elevenlabs/cli@1.8.0 onboard init --env-path .env.local` → brauzerda ElevenLabs'ga kirib «Authorize». Ovoz generatsiyasi ElevenLabs kreditini sarflaydi: har ishlatishdan oldin ruxsat.
- **Twinmotion o'rnatilmagan; Mac'da Homebrew yo'q.** Epic Games Launcher (epicgames.com) → Twinmotion (hisob va admin paroli kerak: faqat egasi). DaVinci Resolve 21.2.1 bor, lekin `~/Desktop` da turibdi (oldingi «o'rnatilmagan» yozuvi xato edi: tekshiruv faqat /Applications ni ko'rgan). Hozircha arch-viz Blender (verified), montaj ffmpeg/Remotion/Keyframes orqali.
- Mac worker PATH'ida `claude` yo'q: holding_run.py to'liq yo'l `~/.local/bin/claude` bilan chaqiradi.
- `holding_topshiriqlar` jadvalini avtomatik qayta ishlaydigan n8n dispetcher yo'q: hozir Claude Project qatorni yozadi va o'zi `mac_navbat` ga job qo'yadi. Avtomatik dispetcher (yangi n8n workflow) faollashtirish production o'zgarishi — egasi ruxsati bilan.
