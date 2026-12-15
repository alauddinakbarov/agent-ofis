# n8n inventari — https://akbaroff.app.n8n.cloud (audit 2026-12-15, MCP orqali, faqat o'qish)

Jami: 38 workflow, 27 credential (faqat nomlar; sirlar o'qilmagan), 3 data table. MCP ulanish: ✅ ishlaydi.

## Boshqaruv
| Workflow | id | Holat | Loyiha |
|---|---|---|---|
| Agent Ofis — Temur (yengil) | 0KuWuNEMdH802MVz | aktiv | TEMUR |
| Bo'lim: Analitika / Kreativ / Video studiya / Rasm studiyasi / Prodakshn va portfolio / Sayt / Arxitektura / Smeta / Huquq / Tarjima / Moliya / Menejment va texnik / Natijalar tahlili / Brend va xotira | (00_TEMUR skill references/n8n-temur.md) | aktiv | TEMUR |
| AI Agent \| Chat | ARlSgh87t5IWpsh7 | aktiv | — |
| Errors | 08EL7IgI24PGAqjr | nofaol | Automation Lab |
| Xavfsizlik — Guardrails tekshiruvi | TaFA2merRpIg7A1J | nofaol | Automation Lab |

## Ishlab chiqarish va nashr
| Workflow | id | Holat | Loyiha |
|---|---|---|---|
| Mac navbat — API (Blender/FreeCAD) | CaEMkNf3uzoI3pUY | aktiv | Automation Lab |
| Autoposter — 1618 frames + Nega shunday | FwCmbDK9TkjipLjB | aktiv, 14/14 muvaffaqiyatli | 1618, Nega shunday |
| Nega shunday — autoposter (eski) | whRjL2H6M6fAXr87 | nofaol | Nega shunday |
| Prodakshn — joylash (tasdiqli) | CY4n4skYO6i3tkjL | aktiv | BNY |
| PC01 \| YouTube 14.12.2026 UZ 19 EN 20 | nV8MwVDRJd5zMWVC | aktiv | BNY |
| PC01 \| Instagram 14.12.2026 UZ 19.30 EN 20.30 | LCHFCwuuzIPyjWpA | aktiv | BNY |
| PC01 \| Profil va fayl tekshiruvi | cwFv68BfTJXtgTfG | nofaol, 1 xato (exec 3521) | BNY |
| Simsiz quloqchin — rejalashtirilgan joylash | UuS3doUaYcZfc5u8 | aktiv (11-dek, o'tgan sana) | BNY |
| Hasan va aka-ukalar — YouTube joylash | RfyTKgdBQfZx0Wvs | nofaol | Hasan |
| Rasm studiyasi — fal Nano Banana Pro | YAjlFJPcBuz4RF3s | nofaol | SXF, Arxitektura |
| Rasm/Video studiya — pullik generatsiya | v8Am8RqXHRrICLgI / hF6iLChbrtZHhhqB | aktiv | umumiy |
| Xotira — hujjat yuklash (RAG) / matn yuklash (API) / RAG Load documents | R9Nrj88iAau1Pype / 63eTQQJvEf8cy4fB / RF8x02uhcv3GchIg | aktiv | Brend va xotira |

## Data table
| Jadval | id | Vazifa |
|---|---|---|
| mac_navbat | jsxRYankWBUfVZyL | Mac'dagi Blender/FreeCAD/Python ishchisi navbati (132 qator; oxirgi ish 13-dek, holat "tayyor") |
| 1618 frames — queue | UNrZyaWtqZloDZ6A | 86 qator, autoposter |
| Nega shunday — queue | d6bUzM38HxFKlpHS | autoposter |

## Credential turlari (nomlar)
YouTube x4 (Bu nimadan yasalgan?, What Is It Made Of?, xasan va aka ukalar, YouTube account), Instagram/Facebook Graph x4 (1618 frames, nimdan yasalgan, whatsinside, nega shunday), Google Drive x3, Telegram x2, Qdrant x2, Supabase (postgres), Notion, Figma, Anthropic, Gemini, fal.ai, ElevenLabs, Apify, SerpApi, LlamaParse, LangFuse, Google Map.

## ⚠️ Xavfsizlik topilmalari (tuzatish egasining ruxsati bilan)
1. **Mac navbat — API**: webhook himoya tokeni 3 ta webhook node'ning `onlyRunIf` ifodasida ochiq matn sifatida yozilgan (credential emas). Workflow JSON'ini o'qigan har kim tokenni ko'radi. Tavsiya: n8n Header Auth credential'ga ko'chirish va tokenni almashtirish (Mac worker config ham yangilanadi). Bu production workflow — o'zgartirish uchun ruxsat kerak. Token qiymati bu hisobotga YOZILMADI.
2. `PC01 | Profil va fayl tekshiruvi` — exec 3521 xato bilan tugagan (nofaol workflow, kritik emas).
3. `Simsiz quloqchin — rejalashtirilgan joylash` hali aktiv, sanasi o'tgan — o'chirib qo'yish tavsiya etiladi (ruxsat bilan).
