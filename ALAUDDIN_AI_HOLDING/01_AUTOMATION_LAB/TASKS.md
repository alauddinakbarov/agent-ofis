# Automation Lab — vazifalar

Format: `- [ ] <run_id> | <vazifa> | acceptance: <mezon>`

- [x] lab-errors-enable | Errors workflow'ni yoqish va ulash | acceptance: sun'iy xato Telegram'ga keladi (egasi ruxsati)
- [ ] lab-token-rotate | Mac navbat tokenini credential'ga ko'chirish | acceptance: token workflow/kod/logda yo'q, worker ishlaydi
- [ ] lab-worker-recovery | heartbeat + recovery | acceptance: o'ldirilgan job 1 soatda qayta navbatga tushadi
- [~] lab-rag-fix | RAG yuklashni tuzatish (Gemini+brand_v2 nashr qilindi; Drive'ga test fayl kutilmoqda) | acceptance: test fayl Qdrant'dan topiladi
- [ ] lab-dispatcher | holding_topshiriqlar dispetcheri | acceptance: yangi qator 5 daqiqada ijrochiga yetadi
