# PROJECT_INTEGRATION_REPORT — Alauddin AI Holding

Sana: 2026-12-15 · run_id: `lab-20261215-integration-audit` · Bajardi: Claude (Automation Lab, audit rejimi)
Qamrov: 1-bosqich (Audit) + "Birinchi vazifa". 2–6-bosqichlar faqat reja sifatida (bajarilmadi).

**Qoidalar bajarildi:** n8n'da hech narsa publish/update/execute qilinmadi (faqat o'qish). Pullik chaqiruv, nashr, o'chirish yo'q. Mac'ga faqat **o'qish** huquqi bilan kirildi (`~/Desktop`, `~/AgentOfis`). Credential qiymatlari hisobotga yozilmadi — faqat nomi va turi.

Belgilar: ✅ ishlaydi (shu auditda dalil bor) · ⚠️ ishlaydi, lekin xavf/kamchilik bor · ❌ ishlamaydi yoki ulanmagan · ◻️ tekshirilmadi (kirish yo'q yoki pul sarflaydi)

---

## 1. Qisqa xulosa (eng muhim 10 ta topilma)

| # | Topilma | Daraja | Ta'sir |
|---|---|---|---|
| 1 | **RAG | Load documents** (`RF8x02uhcv3GchIg`): 82 ijrodan 82 tasi xato (7–10 dek, "Unable to sign without access token" — Drive OAuth). Bundan tashqari `Embeddings OpenAI` tugunida credential yo'q va kolleksiya `knowledge`, boshqa xotira oqimlari esa `brand_v2` + Gemini embeddings ishlatadi | ❌ | Drive'ga tashlangan hujjatlar RAG xotiraga tushmaydi; tushsa ham agentlar o'qiydigan kolleksiyaga emas |
| 2 | **Errors** (`08EL7IgI24PGAqjr`): publish qilinmagan, Telegram `chatId` = placeholder, birorta workflow uni error workflow sifatida ishlatmaydi (dependency = 0) | ❌ | Production xatolari hech kimga yetib bormaydi |
| 3 | **Guardrails** (`TaFA2merRpIg7A1J`): publish qilinmagan. Uni faqat `Bo'lim: Menejment va texnik` chaqiradi; Temur va boshqa bo'limlar chaqirmaydi | ⚠️ | Prompt-injection/sir sizish tekshiruvi asosiy oqimda yo'q |
| 4 | **Mac navbat API** tokeni ochiq: workflow ifodasida (3 webhook), `~/AgentOfis/worker.py` ichida, va ijro ma'lumotlarida (header redaction o'chirilgan) saqlanadi. n8n Public API kaliti Mac'da oddiy faylda (`~/AgentOfis/.n8n_api_key`) | ⚠️ yuqori | Token egasi Mac'da ixtiyoriy Python/Blender kodini ishga tushira oladi |
| 5 | **Mac worker** navbatdagi `skript` maydonidagi kodni tekshiruvsiz ishga tushiradi (sandbox yo'q) | ⚠️ yuqori | 5-bosqich talabi ("noma'lum kodni nazoratsiz ishga tushirmaslik") bajarilmagan |
| 6 | **Mac worker ishonchliligi**: heartbeat yo'q, retry yo'q, `ishlanmoqda` holatida qolgan ishni tiklash (recovery) yo'q, 200 MB dan katta fayl yuklanmaydi (#132: "read operation timed out") | ⚠️ | Mac uxlasa yoki o'chsa ish "ishlanmoqda"da qotib qoladi |
| 7 | **Temur chat** (`0KuWuNEMdH802MVz`): `Temur bilan chat` trigger **public: true**; draft ≠ published (nashr qilinmagan o'zgarishlar bor); `SOTUV` tool o'chirilgan va workflow ID bo'sh | ⚠️ | Havola bilan istalgan kishi Temurga (Opus 5.5 tokenlari) yoza oladi |
| 8 | **Telegram tasdiqlash** (`Prodakshn — joylash`): `sendAndWait` Ha/Yo'q, 60 daq. limit, faqat egasi ID — to'g'ri ishlaydi. Lekin draft ≠ published, Instagram'da 90 s qat'iy kutish (holat so'ralmaydi) | ⚠️ | Katta Reels'da `media_publish` "not ready" xatosi ehtimoli |
| 9 | **DaVinci Resolve 21.2.1** Mac'da bor (`~/Desktop/DaVinci Resolve.app`, App Store kvitansiyasi bilan) — oldingi hisobotdagi "o'rnatilmagan" xulosasi noto'g'ri. **Twinmotion** topilmadi | ✅ / ❌ | Registry'ni tuzatish kerak (DaVinci `/Applications` da emas — worker topa olmaydi) |
| 10 | **OmniBridge**: repo, n8n (38 workflow), Mac `~/AgentOfis` va `~/Desktop` ichida hech qanday iz topilmadi | ◻️ | Qayerda o'rnatilganini egasi aytishi kerak |

---

## 2. Sakkizta loyiha

Manba: `ALAUDDIN_AI_HOLDING/00_TEMUR/registry/projects.json` (2026-12-15). Har loyiha papkasida CLAUDE.md, MEMORY.md, brand-card, o'z skill'i bor; `run_all.sh` bulutda **ALL PASS** (shu audit, 2026-12-15).

| # | Loyiha | Skill | n8n workflowlar | Kanal / ijro muhiti | Holat | Asosiy bo'shliq |
|---|---|---|---|---|---|---|
| 00 | TEMUR — AI Holding | temur-holding-ceo | Temur `0KuWuNEMdH802MVz` (+14 bo'lim) | n8n Cloud, Claude Opus 5.5, Supabase chat xotira, Langfuse | ⚠️ | Public chat; Guardrails ulanmagan; Sotuv bo'limi yo'q; oxirgi ijro 11-dek |
| 01 | Automation Lab | automation-lab-engineer | Mac navbat, Errors, Guardrails | n8n + Mac worker | ⚠️ | Errors/Guardrails o'chiq; token ochiq; worker recovery yo'q |
| 02 | SXF HOUSE | sxf-house-studio | Rasm (fal) `YAjlFJPcBuz4RF3s` ❌nofaol, Arxitektura, Smeta | Mac Blender/FreeCAD | ⚠️ | Rasm workflow nofaol (7-dek manual xato); `~/Downloads/SXF_House` worker uchun TCC bilan yopiq |
| 03 | AI Architecture | ai-architecture-studio, archivision-studio | Arxitektura `U2fMnJzQ7QddpCRX` | Mac Blender ✅, FreeCAD ✅ | ✅ | Twinmotion yo'q; archivision tashqi xizmatlari (pullik) tekshirilmadi |
| 04 | Bu nimadan yasalgan? | bu-nimadan-yasalgan-production | Prodakshn joylash, PC01 YouTube/Instagram 14.12 | Blender, Remotion, YouTube×2, Instagram×2 | ⚠️ | PC01 jadval workflowlari sanasi o'tgan, lekin hali aktiv |
| 05 | Nega shunday? | nega-shunday-physics | Autoposter `FwCmbDK9TkjipLjB` ✅, eski autoposter nofaol | Instagram @nega_shunday_fizika | ✅ | Autoposter 14×/14 muvaffaqiyatli; eski workflow arxivlanmagan |
| 06 | 1618 Frames | frames-1618-art | Autoposter (umumiy) | Instagram @1618.frames_ | ⚠️ | Navbat versiya izohiga ko'ra "pauzada"; o'z skill'i yo'q (existing_skills bo'sh) |
| 07 | Hasan va aka-ukalar | hasan-aka-ukalar-studio | YouTube joylash `RfyTKgdBQfZx0Wvs` | YouTube (Made for Kids) | ❌ | Workflow nofaol, 2 ta qo'lda sinov xato (9 va 10-dek; sababi o'qilmadi) |

---

## 3. Talab qilingan integratsiyalar

| Integratsiya | Holat | Dalil | Xato / bo'shliq |
|---|---|---|---|
| **RAG xotira** | ❌ / ⚠️ | `RAG | Load documents` 82/82 xato; `Xotira — matn yuklash (API)` va `Xotira — hujjat yuklash (RAG)` aktiv (`brand_v2`, Gemini); `Bo'lim: Brend va xotira` shu kolleksiyani o'qiydi | Drive OAuth tokeni (3-akkaunt) RAG trigger'da xato bergan; OpenAI embeddings credential'siz; ikki xil kolleksiya (`knowledge` vs `brand_v2`). Qdrant credential ikkita (`Qdrant account`, `Qdrant account 2`) — qaysi biri amaldagi aniq emas |
| **Mac navbat API** | ✅ / ⚠️ | 2417 ijro; 15-dek 06:20 gacha 19 ta ketma-ket muvaffaqiyat; `launchd.log` har daqiqa "Navbat bo'sh, aloqa bor"; worker API usulida shartli `PATCH` bilan atomik lock qiladi | Token ochiq (1-bo'lim, 4); webhook `/keyingi` yo'li atomik emas (get → update orasida poyga); heartbeat/retry/recovery yo'q; 200 MB limit; 3 soat timeout |
| **Telegram tasdiqlash** | ✅ / ⚠️ | `Prodakshn — joylash (tasdiqli)`: `sendAndWait`, approverIds = egasi, 60 daq. | Draft ≠ published; `Telegram account` va `Telegram account 2` — ikkinchisi qayerda ishlatilishi tekshirilmadi |
| **Agent iteratsiyalari** | ⚠️ | Temur: `maxIterations: 25`, Opus 5.5, 14 bo'lim tool; 13 ijro (12 ✅, 1 ❌ 7-dek); ijro vaqti 5–60 daq. | Iteratsiya natijasini sifat nazorati (QC) avtomatik tekshirmaydi; Langfuse hisobot `continueRegularOutput` — xato yashirinadi; bo'limlarda 7–9-dek xatolari bor (Huquq #3183, Rasm #3055, Video #855, Menejment #805) |
| **Keyframes** | ◻️ / ⚠️ | `~/AgentOfis/keyframes` va `~/Desktop/skill/$` — ikkalasi `keyframes 0.2.14 / full-visual 0.2.2` | Ikki nusxa (qaysi biri asosiy — egasi hal qiladi); ElevenLabs ovoz kaliti yo'q (oldingi probe v4); funksional video render qilinmadi |
| **Archivision** | ◻️ | `03_AI_ARCHITECTURE/.claude/skills/archivision-studio` (asl nusxa o'zgartirilmagan) | Tashqi xizmatlar (hexa3d, meshy, Gemini) pullik — sinalmadi; `arch-diagram-animation` skill'i paketda yo'q |
| **Remotion** | ✅ | Mac `~/AgentOfis/remotion`, probe v3 still render rc 0 (15-dek) | Worker `remotion` rejimi kompozitsiya nomini qat'iy `Main` deb oladi |
| **Blender** | ✅ | Mac Blender 5.3.0, mac_navbat #128–131 (13-dek) to'liq 348 kadr animatsiya; probe v3 | Blender MCP Claude Desktop'da "announced" — chatdan ishlatish sinalmadi |
| FreeCAD | ✅ | Mac FreeCAD 1.1.4, probe v3 STEP eksport | — |
| DaVinci Resolve | ⚠️ | 21.2.1, `~/Desktop` ichida | `/Applications` ga ko'chirilmagan; avtomatlashtirish (scripting API) ulanmagan |
| Twinmotion | ❌ | topilmadi | O'rnatish egasi tomonidan |
| OmniBridge | ◻️ | hech qayerda iz yo'q | Joyi noma'lum |
| Claude Projects → n8n → Mac | ✅ (qo'lda) | `holding_topshiriqlar` jadvali, `holding_run.py` #142 rc 0 | Avtomatik dispetcher workflow yo'q |

---

## 4. Inventar: n8n workflowlar (38 ta, faqat o'qildi)

Aktiv (published) — 27, nofaol — 11. Asosiylari:

| ID | Nomi | Holat | Oxirgi test / ijro | Xato |
|---|---|---|---|---|
| CaEMkNf3uzoI3pUY | Mac navbat — API | ✅ aktiv | 15-dek 06:20 ✅ | token ochiq; 7 va 10-dek eski xatolar (Drive papka 404 — tuzatilgan) |
| RF8x02uhcv3GchIg | RAG \| Load documents | ❌ aktiv, lekin buzuq | 10-dek 09:00 ❌ | OAuth; embeddings credential yo'q |
| 08EL7IgI24PGAqjr | Errors | ❌ nofaol | hech qachon | chatId placeholder |
| TaFA2merRpIg7A1J | Guardrails | ⚠️ nofaol | ◻️ | faqat Menejment chaqiradi |
| 0KuWuNEMdH802MVz | Temur (yengil) | ⚠️ aktiv | 11-dek ✅ | public chat, draft≠published |
| CY4n4skYO6i3tkjL | Prodakshn — joylash | ✅ aktiv | 9-dek #3149 ❌ (sub-call) | draft≠published |
| FwCmbDK9TkjipLjB | Autoposter 1618 + Nega shunday | ✅ aktiv | 15-dek ✅ (14/14) | — |
| 63eTQQJvEf8cy4fB / R9Nrj88iAau1Pype | Xotira matn/hujjat yuklash | ✅ aktiv | ◻️ | — |
| v8Am8RqXHRrICLgI / hF6iLChbrtZHhhqB | Rasm/Video — pullik generatsiya | ✅ aktiv | ◻️ (pullik — sinalmadi) | — |
| UuS3doUaYcZfc5u8, nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA | Sanasi o'tgan jadval joylashlar | ⚠️ aktiv | 14-dek ✅ | o'z sanasi o'tgan, o'chirilmagan |
| whRjL2H6M6fAXr87, YAjlFJPcBuz4RF3s, RfyTKgdBQfZx0Wvs | Eski autoposter, fal rasm, Hasan YouTube | ❌ nofaol | 7–10-dek ❌ (qo'lda) | — |
| PC01 \| … (5 ta) | Bir martalik yordamchi | nofaol | 14-dek | `Profil va fayl tekshiruvi` #3521 ❌ |

Data table'lar: `mac_navbat` (142 qator), `holding_topshiriqlar` (1 test qatori), `Nega shunday — queue`, `1618 frames — queue`.

## 5. Inventar: credentiallar (27 ta, faqat nom/tur)

| Tur | Nomlar |
|---|---|
| LLM | Anthropic account (anthropicApi), Google Gemini(PaLM) Api account (googlePalmApi) |
| Xotira/DB | Qdrant account, Qdrant account 2 (qdrantApi); Supabase-Agent Ofis xotira (postgres) |
| Google | Google Drive account / 2 / 3 (googleDriveOAuth2Api); Google Map, SerpApi (httpQueryAuth) |
| YouTube | YouTube account, Bu nimadan yasalgan?, What Is It Made Of?, xasan va aka ukalar (youTubeOAuth2Api) |
| Meta | 1618 frames, Instagram nimdan yasalgan, Instagram nega shunday, Instagram-whatsinside (facebookGraphApi) |
| Telegram | Telegram account, Telegram account 2 |
| Boshqa | Notion account (OAuth2), Figma account, fal.ai, ElevenLabs (httpHeaderAuth), Apify, LlamaParse (httpBearerAuth), LangFuse (httpBasicAuth) |

Kuzatuv: OpenAI credential **yo'q**, lekin `RAG | Load documents` OpenAI embeddings tugunini ishlatadi. Brendlar credential darajasida ajratilgan (har kanalga alohida) — ✅.

## 6. Inventar: Mac (MacBook, macOS arm64; faqat o'qish)

| Element | Versiya | Manzil | Holat |
|---|---|---|---|
| Mac worker | worker.py (11-dek) + 3 ta `.bak` | `~/AgentOfis/worker.py`, launchd `uz.agentofis.worker` (har daqiqa) | ✅ aloqa bor (06:27) |
| Natijalar | 147 papka | `~/AgentOfis/natijalar` | — |
| Holding repo + venv | Python 3.12 | `~/AgentOfis/holding`, `holding_venv` | ✅ |
| Keyframes | 0.2.14 / full-visual 0.2.2 | `~/AgentOfis/keyframes`, `~/Desktop/skill/$` | ◻️ ikki nusxa |
| Silicon12 (BNY uslub sinovi) | — | `~/Desktop/skill/Silicon12` (Metal/Swift render) | ◻️ |
| Skill to'plami | 37 skill (engineering, productivity, misc, in-progress) | `~/Desktop/skill/skills`, `skills 2` (farqli), `skills.zip` | ◻️ o'rnatilmagan, faqat papka |
| Claude Desktop MCP | blender, freecad, excel | Claude ilovasi | "announced" |
| Docker/Colima | — | `colima_*`, `docker_setup.*` loglari | ◻️ |
| `~/.claude/skills` | — | Claude ma'lumot papkasi | ◻️ bu ulanish orqali o'qib bo'lmaydi (himoyalangan); oldingi probe: `synced` + 10 holding symlink |

## 7. Repo (`alauddinakbarov/agent-ofis`)

- `main`: Agent Ofis sahifasi (Three.js), app sahifasi, 2 ta media.
- `claude/intelligent-rubin-g37zbg`: butun `ALAUDDIN_AI_HOLDING` tuzilmasi (8 loyiha, 10 skill, registry, testlar). **PR ochilmagan, main'ga birlashtirilmagan.** Bu hisobot shu branch ustiga qurildi.
- Repoda Mac navbat tokeni topilmadi (`git grep`) — ✅.

---

## 8. Ishlamayotgan va ulanmagan imkoniyatlar (Birinchi vazifa javobi)

1. RAG hujjat yuklash (Drive → Qdrant) — ❌.
2. Markaziy xato xabarnomasi (Errors) — ❌.
3. Guardrails asosiy oqimda — ❌ ulanmagan.
4. Mac worker: heartbeat, online/offline holat, retry, recovery, katta fayl yuklash — ❌.
5. Mac worker uchun kod nazorati (sandbox/allowlist) — ❌.
6. `holding_topshiriqlar` → ijrochiga avtomatik dispetcher — ❌.
7. Iteratsiya natijalarini avtomatik QC — ❌.
8. Sotuv bo'limi — ❌ (tool o'chirilgan).
9. Hasan va aka-ukalar YouTube joylash — ❌ nofaol.
10. Twinmotion — ❌ yo'q; DaVinci — bor, lekin ulanmagan.
11. Keyframes ovozi (ElevenLabs kaliti) — ❌.
12. Desktop/Downloads worker uchun (macOS TCC) — ❌.
13. OmniBridge — ◻️ topilmadi.
14. Render, Supabase (to'g'ridan), Google Drive MCP, Notion — bu auditda qayta tekshirilmadi ◻️ (oldingi `integrations_status.md` da ✅).

---

## 9. Keyingi qadamlar rejasi (2–6-bosqich, BAJARILMADI)

Har production o'zgarishidan oldin: `get_workflow_versions` bilan joriy versiya ID yoziladi (rollback nuqtasi), o'zgarish alohida draft'da, egasi tasdig'idan keyin publish.

**2-bosqich — Integratsiya**
- `holding_topshiriqlar` uchun dispetcher workflow: `holat=yangi` → `ijrochi` bo'yicha (temur / mac_navbat / claude_code) yo'naltirish → natija + QC.
- Temur → `holding_topshiriqlar` ga yozadigan tool; run_id bitta zanjirda.
- Claude Project → n8n MCP → Temur: Project Instructions'dagi yo'riqni (bor) dispetcher bilan bog'lash.

**3-bosqich — Skill boshqaruvi**
- `SKILL_REGISTRY.json` ni bitta manba qilish; `capabilities.json` dagi DaVinci holatini tuzatish.
- Keyframes asosiy nusxasini tanlash (egasi); Archivision va Keyframes original fayllari `cp -n` bilan, o'zgartirmasdan saqlanadi.
- `~/Desktop/skill/skills` to'plamini o'rnatish-o'rnatmaslik — egasi qarori.

**4-bosqich — Mac worker**
- Heartbeat: har ishga tushishda `mac_holat` jadvaliga `last_seen` yozish; n8n schedule 15 daq. ichida yangilanmasa Telegram ogohlantirish.
- Recovery: `ishlanmoqda` + `updatedAt` > timeout → `kutilmoqda` ga qaytarish (`urinish` ustuni, max 3).
- Duplicate prevention: `run_id` unikal tekshiruv; webhook `/keyingi` ni o'chirish, faqat atomik API yo'li.
- Katta fayl: Drive resumable upload yoki to'g'ridan Drive API.
- File validation: kutilgan fayl nomi/hajmi/format tekshiruvi natijada.
- Lokal dastur talab qilmaydigan ishlar (ffmpeg, python, Remotion) — bulut Claude Code yoki serverga (Render) ko'chirish imkoniyatini baholash.

**5-bosqich — Xavfsizlik**
- Mac navbat tokenini aylantirish (rotate) va n8n credential (Header Auth) ga ko'chirish; worker tokenni Keychain'dan o'qiydi.
- `.n8n_api_key` → macOS Keychain; n8n API kalitini minimal huquqli qilib qayta yaratish.
- Ijro ma'lumotlarida header redaction yoqish.
- Worker: faqat repo ichidagi imzolangan/ro'yxatdagi skriptlar (allowlist) yoki tasdiq bayrog'i.
- Temur chat: `public: false` yoki autentifikatsiya.
- Errors workflow'ni yoqib, barcha aktiv workflowlarga error workflow sifatida ulash.

**6-bosqich — Test**
- Smoke: har webhook/jadval uchun bepul ping (mac_navbat probe), Errors'ga sun'iy xato.
- Integration: Drive test fayli → RAG → Qdrant qidiruv (embeddings tuzatilgandan keyin).
- E2E: Claude Project → holding_topshiriqlar → dispetcher → Mac → Drive → QC → Telegram (nashrsiz, private).
- Pullik generatsiya va ijtimoiy tarmoqqa nashr orqali sinov qilinmaydi.

---

## 10. Egasidan kerak bo'ladigan ma'lumot

- OmniBridge qayerda o'rnatilgan (ilova nomi / papka)?
- Keyframes'ning qaysi nusxasi asosiy: `~/AgentOfis/keyframes` yoki `~/Desktop/skill/$`?
- `Qdrant account` va `Qdrant account 2`, `Telegram account 2` — qaysi biri amaldagi?


## Ilova: production tuzatishlar (2026-12-15, ega ruxsati bilan)
| # | Ish | Natija | Rollback |
|---|---|---|---|
| 1 | Errors (08EL7IgI24PGAqjr) | ✅ Telegram tugun sozlandi, nashr 6ba73054; 27 faol workflow errorWorkflow'ga ulandi; sinov: "Lab \| Errors sinovi" exec 3576 xato → Errors exec 3577 muvaffaqiyat (sinov workflow keyin nashrdan olindi, o'chirilmagan) | debb51d2 ni publish; errorWorkflow=DEFAULT |
| 2 | Temur chati (0KuWuNEMdH802MVz) | ✅ chatTrigger authentication=n8nUserAuth, live 3ea3760b (diff: faqat shu parametr). Qoralama 79141b4a ga ham qo'shildi (fd5c1462), nashr qilinmagan. Tashqi URL sinovi: bu muhitdan host yopiq — tekshirilmadi | ef3402f3 ni publish |
| 3 | RAG (RF8x02uhcv3GchIg) | 🟡 OpenAI embeddings (credentialsiz) → Gemini gemini-embedding-001; knowledge → brand_v2; metadata loyiha/tur/fayl/sana; nashr 5b380d1f, trigger activated. To'liq sinov: AI Knowledge papkasiga fayl tushganda | e19b801c ni publish |
| 4 | Mac navbat tokeni | ⏸ bajarilmadi: MCP orqali credential yaratib bo'lmaydi, Mac faqat o'qish uchun ulangan, worker faol ishlayapti (token almashsa uziladi) | — |

Token uchun egasi qadamlari: (a) n8n → Credentials → Header Auth (nom: `Mac navbat token`, header `X-Agent-Token`, yangi qiymat); (b) Mac'da `~/AgentOfis` ga yozish ruxsati — worker.py tokenni Keychain/fayldan o'qiydigan qilib yangilanadi; (c) keyin bir vaqtda workflow webhook'lari credential'ga o'tkaziladi va eski token bekor qilinadi.

### Davomi (2026-12-15 08:18 UTC)
- RAG: kuzatilgan papka `1XSYdWb2...` Drive account 3 uchun 404 (yo'q) edi — trigger shuning uchun ham ishlamasdi. "Lab | RAG papka yaratish" (F5ilNpzR65ROR6Qw) bilan yangi `AI Knowledge` papka (1HMnjpHy2zLtiXzW5UGP0wJgMSfZBximb) yaratildi, trigger unga ulandi (v 5d6c246f). "Lab | RAG sinov fayli" (xe42VYV59l7ehDJ3) bilan txt yuklandi → exec 3614 success, 1 bo'lak brand_v2 ga (metadata loyiha='Agent Ofis (umumiy)'). Sinov bo'lagi kolleksiyada qoldi (kalit ibora LAB-RAG-SINOV-1215).
- Mac worker: `worker.py.bak-20261215-token` zaxira; TOKEN endi `~/AgentOfis/.agent_token` (600) dan o'qiladi, qiymat o'zgarmagan. Keyingi jarayonlar #161–#169 muvaffaqiyatli. Yangi token `~/AgentOfis/.agent_token_new` (600) da tayyor, hali ishlatilmagan. Eski `worker.py.bak-*` fayllarda eski token qoldi (o'chirilmadi).
- Qolgan yagona egasi qadami: n8n'da Header Auth credential (`Mac navbat token`, header `X-Agent-Token`, qiymat `.agent_token_new` dan). Keyin webhook'lar credential'ga o'tkaziladi va `.agent_token` yangisiga almashtiriladi.
- Yakun (08:25 UTC): egasi "eskisi qolaversin, men uni allaqachon o'zgartirganman" dedi — rotatsiya bekor qilindi. Joriy token ishlayapti; worker uni `.agent_token` dan o'qiydi. `.agent_token_new` ishlatilmaydi (o'chirish ruxsati yo'q, egasi xohlasa o'chiradi).
- Yangilanish (09:05 UTC): egasi rozi bo'ldi va token haqiqatan almashtirildi, uzilishsiz. (1) Mac'da yangi token yaratildi; (2) n8n Mac navbat'ga o'tish davri versiyasi (984e3e5f: eski yoki yangi); (3) worker `.agent_token` yangisiga o'tkazildi; (4) eski token n8n'dan olib tashlandi — webhook'lar endi faqat `sha256(token)` ni solishtiradi, token qiymati workflow'da yo'q (live ce1558cb); muvaffaqiyatli bajarilishlar saqlanmaydi (header tarixda qolmasin). Sinov: #180 (blender) yangi token bilan Drive'ga yuklandi va natija yozildi. #179 xatosi skriptning o'zida (`ffprobe` Mac'da yo'q), tokenga bog'liq emas. Eski token `worker.py.bak-2026121*` zaxiralarida qolgan — endi yaroqsiz. Rollback: 984e3e5f.
