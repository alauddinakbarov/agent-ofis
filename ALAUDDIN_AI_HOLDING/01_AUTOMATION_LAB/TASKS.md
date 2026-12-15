# Automation Lab — vazifalar

Format: `- [ ] <run_id> | <vazifa> | acceptance: <mezon>`

- [x] lab-errors-enable | Errors workflow'ni yoqish va ulash | acceptance: sun'iy xato Telegram'ga keladi (egasi ruxsati)
- [x] lab-token-rotate (egasi: tokenni o'zi almashtirgan, rotatsiya kerak emas; worker kodidan chiqarildi) | Mac navbat tokenini credential'ga ko'chirish | acceptance: token workflow/kod/logda yo'q, worker ishlaydi
- [ ] lab-worker-recovery | heartbeat + recovery | acceptance: o'ldirilgan job 1 soatda qayta navbatga tushadi
- [x] lab-rag-fix | RAG yuklashni tuzatish (exec 3614: test fayl brand_v2 ga yozildi) | acceptance: test fayl Qdrant'dan topiladi
- [ ] lab-dispatcher | holding_topshiriqlar dispetcheri | acceptance: yangi qator 5 daqiqada ijrochiga yetadi
