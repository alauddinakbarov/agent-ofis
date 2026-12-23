# Automation Lab — yo'l xaritasi

Har production o'zgarishi: joriy versiya ID → draft → validate → egasi "ha" → publish → smoke test. Rollback: oldingi versiyani `restore_workflow_version`.

## Hozir (egasi ruxsati kerak)
- [ ] Errors: chatId to'ldirish, publish, barcha aktiv workflowlarga error workflow sifatida ulash
- [ ] Mac navbat tokenini aylantirish → n8n Header Auth credential; worker tokenni Keychain'dan o'qiydi; ijro redaction yoqish
- [ ] Temur chat: `public: false`
- [ ] RAG: Drive OAuth qayta ulash, embeddings'ni Gemini + `brand_v2` ga moslash yoki workflow'ni o'chirish (egasi qarori)

## Keyin
- [ ] Mac worker: heartbeat (`mac_holat`), stale `ishlanmoqda` recovery (max 3 urinish), run_id dublikat himoyasi, webhook `/keyingi` ni yopish
- [ ] Worker ichida skript allowlist / lint (mac_job.py qoidalari)
- [ ] `holding_topshiriqlar` dispetcher workflow
- [ ] Guardrails'ni Temur kirishiga ulash
- [ ] `capabilities.json` ga n8n capability; mac_job.py ga `remotion`
- [ ] Katta fayl (>200 MB) uchun Drive resumable upload

## Test (har integratsiya)
- Smoke: bepul ping/probe · Integration: bitta zanjir · E2E: Project → jadval → Mac → Drive → QC → Telegram (nashrsiz)
