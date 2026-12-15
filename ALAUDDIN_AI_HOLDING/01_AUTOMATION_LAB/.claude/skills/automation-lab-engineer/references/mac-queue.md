# Mac navbati (mac_navbat, id jsxRYankWBUfVZyL)
- Qator: holat='kutilmoqda', dastur blender|freecad|python, skript (to'liq matn), fayl_nomi, run_id, izoh.
- Worker tartib bilan oladi (GET /webhook/mac-navbat/keyingi), natija fayllarini Drive papkasiga yuklaydi, holat/log yozadi, Telegram'ga xabar beradi.
- Skript kamida bitta faylni `os.environ['AGENT_OUT']` ga yozishi shart, aks holda 'xato'.
- Uzun skript: Mac'dagi `~/AgentOfis/<loyiha>/` ga fayl sifatida qo'yib, qatorda faqat `exec(open(...).read())`.
- Blender 5.3.0 Mac'da (Metal GPU). Bulutdagi bpy 5.3.1 bilan skriptlar mos.
- Katta fayl (>25 MB) Drive yuklashda timeout berishi mumkin (13-dek, run s2ref_compose_1): siqib yubor.
- Ishlayotgan job bor bo'lsa (holat 'ishlanmoqda') — yangi og'ir render qo'shma, kut.
