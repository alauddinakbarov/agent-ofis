# Yagona AI Holding integratsiyasi — hisobot (2026-12-15)
run_id: `lab-20261215-holding-integration` · Bajardi: Claude (Automation Lab + TEMUR rolida)

## Talablar bo'yicha holat
| # | Talab | Holat | Dalil |
|---|---|---|---|
| 1 | Skills va dasturlar inventari | ✅ | `INTEGRATIONS/skills_inventory.md`, `integrations_status.md`; Mac probe v1/v2/v3 (Drive'da JSON) |
| 2 | Umumiy Skills barcha lokal Claude Code loyihalarida | ✅ Mac'da 10 symlink | `install_shared_skills.sh`; install_v1 job: LINKED 10, clash 0 |
| 3 | Har loyiha CLAUDE.md, xotira, maxsus ko'rsatma | ✅ | 8× `MEMORY.md`, CLAUDE.md `@MEMORY.md` + `@brand/brand-card.md` |
| 4 | Claude Projects → n8n → Mac uzatish | ✅ bo'g'inlar test qilindi | `claude_projects_bridge.md`; `holding_topshiriqlar` jadvali |
| 5 | Agent vazifaga mos skill/dastur tanlaydi | ✅ | `capabilities.json` + `temur.py plan/intake` (5 yangi test) |
| 6 | Brend/fayl/xotira aralashmasin | ✅ | `isolation_check.py` (run_all'da), instruksiyalarda boshqa brend tokeni yo'qligi testi |
| 7 | Keyframes, Archivision, Remotion, Blender, FreeCAD, Twinmotion | ✅ / ❌ Twinmotion | Blender, FreeCAD, Remotion real ishga tushirildi; Keyframes o'rnatilgan (doctor ok); Archivision skill o'rnatilgan; **Twinmotion Mac'da yo'q** |
| 8 | Bepul amaliy test | ✅ | Hech qanday pullik chaqiruv qilinmadi; Temur workflow chaqirilmadi (LLM tokeni) |
| 9 | Ishlamaydigan imkoniyatlar yashirilmaydi | ✅ | Quyidagi ro'yxat |
| 10 | Pul, o'chirish, nashr — yo'q | ✅ | Faqat yaratish: 1 n8n jadval, 5 mac_navbat qatori, Mac'da `~/AgentOfis/holding` va `~/AgentOfis/remotion/jobs/holding_test`, 10 symlink |

## Ishlamaydigan yoki ulanmagan (ochiq)
- Twinmotion va DaVinci Resolve Mac'da o'rnatilmagan.
- Keyframes: ElevenLabs ovoz kaliti yo'q (doctor). Funksional video render qilinmadi.
- Mac Claude Code headless (`claude -p`) sinovi qilinmadi: obuna limitidan foydalanadi, ruxsat bilan.
- Mac worker Desktop va ~/Downloads/SXF_House papkalarini o'qiy olmaydi (macOS Full Disk Access yo'q).
- `holding_topshiriqlar` qatorlarini avtomatik bajaradigan n8n dispetcher yo'q (production o'zgarishi, ruxsat bilan).
- Claude Project chati qc_check va temur.py'ni o'zi ishga tushira olmaydi: bular Claude Code yoki mac_navbat orqali bajariladi.
- n8n: Mac navbat API'da token ifodada ochiq; `Simsiz quloqchin` (11-dek), `PC01 | Instagram 14.12` va `PC01 | YouTube 14.12` jadval workflow'lari sanasi o'tgan, lekin hali aktiv.

## Saboq (self-improvement)
- Xato: MEMORY.md'ga "boshqa loyiha belgilari ishlatilmaydi" deb ro'yxat yozdim. Ro'yxatning o'zi o'sha belgilarni sizdirdi. Sabab: taqiq ro'yxati ham sizish hisoblanadi. Qoida: belgilar faqat registry'da turadi, loyiha fayllarida faqat havola beriladi. Buni `isolation_check.py` endi doim ushlaydi.
- Xato: install skripti `mapfile` ishlatgan edi, macOS'dagi bash 3.2 da bu buyruq yo'q. Qoida: Mac uchun yoziladigan shell skriptlari bash 3.2 ga mos bo'lishi shart.
- Xato: Mac'da testlar avval FAIL bo'ldi, chunki tizim Python 3.9'da numpy va Pillow yo'q edi, ffprobe esa PATH'da emas edi. Tuzatish: alohida `~/AgentOfis/holding_venv` (uv, Python 3.12) yaratildi, `run_all.sh` Mac'da venv va ffmpeg/ffprobe papkalarini PATH'ga qo'shadi. Natija: Mac'da ALL PASS (job `lab-20261215-venv-v2`). Qoida: Mac uchun yozilgan skript tizim Python'iga emas, holding venv'ga tayanadi.

## Mac'da yaratilgan narsalar (hech narsa o'chirilmagan)
`~/AgentOfis/holding` (repo kloni), `~/AgentOfis/holding_venv`, `~/AgentOfis/remotion/jobs/holding_test`, `~/.claude/skills` ichida 10 ta symlink, `git stash` ichida Mac test logi ("mac test log"). n8n'da: `holding_topshiriqlar` jadvali (1 ta test qatori) va mac_navbat'ga 7 ta qator.

## Bo'shliqlarni yopish (2026-12-15, 2-bosqich)
| Bo'shliq | Holat | Dalil / keyingi qadam |
|---|---|---|
| Claude Project → skill/QC talab qiladigan ish | ✅ yopildi | `holding_run.py` (mac_navbat → `claude -p` loyiha papkasida). Test #142: rc 0, 18.8 s, xulosa fayli Drive'da va mazmuni to'g'ri. Project Instructions yangilandi (`claude_code` ijrochisi). |
| Mac Claude Code headless | ✅ verified | probe v4: `HOLDING_OK`. #141 xato (fayl pull'dan oldin chaqirilgan) → saboq: job skripti to'liq matn bilan beriladi. |
| Desktop/Downloads TCC | ⏳ egasi | Full Disk Access: Xcode Python.app (aniq yo'l — `INTEGRATIONS/claude_projects_bridge.md`). |
| Keyframes ovoz kaliti | ⏳ egasi | `npx -y @elevenlabs/cli@1.8.0 onboard init --env-path .env.local` (brauzerda kirish). |
| Twinmotion / DaVinci Resolve | ⏳ egasi | Homebrew yo'q; Epic Launcher / Blackmagic .dmg, hisob + admin. Blender o'rnini bosadi. |
| Avtomatik dispetcher (n8n) | ⏳ ruxsat | Yangi workflow faollashtirish — production o'zgarishi. |
| Xarajat aniqligi | ⚠️ | holding_run hisobotida `total_cost_usd` 0.23 (ro'yxat ekvivalenti). Obuna yoki API kalit ekanini egasi `/status` bilan tasdiqlashi kerak. |
