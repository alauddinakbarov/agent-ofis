# Automation Lab — loyiha xotirasi

Faqat shu loyihaga tegishli, TEKSHIRILGAN faktlar. Har yozuv: sana + manba. Taxmin yozilmaydi.
Har topshiriq oxirida yangilanadi (xato → sabab → yangi qoida/test → saboq).

## Doimiy faktlar
- Missiya: n8n workflowlar, MCP integratsiyalar, Mac navbati, skriptlar va testlar: holdingning texnik infratuzilmasi.
- Kanallar: —
- n8n workflow/jadval: CaEMkNf3uzoI3pUY, 08EL7IgI24PGAqjr, TaFA2merRpIg7A1J
- Loyiha skill'i: `automation-lab-engineer`; mavjud skill'lar: agent-ofis-n8n-boshqaruv, mcp-ornatuvchi

- 2026-12-15 (audit): Errors va Guardrails publish qilinmagan; RAG Load documents 82/82 xato; Mac navbat tokeni workflow ifodasida, worker.py da va ijro loglarida ochiq. Manba: n8n MCP o'qish.
- 2026-12-15 (audit): Mac worker API usulida shartli PATCH bilan atomik lock qiladi; webhook `/keyingi` usuli atomik emas. Manba: worker.py.
- 2026-12-15 (audit): `temur.py plan` n8n topshiriqlariga capability bermaydi; mac_job.py `remotion` ni qabul qilmaydi.

## Qarorlar
- To'liq ro'yxat: `DECISIONS.md`.

## Saboqlar (xato → qoida)
- 2026-12-15: mac_navbat job skripti repodagi faylni `exec(open(...))` bilan chaqirgan, fayl hali pull qilinmagan → FileNotFoundError (#141). Qoida: yangi skript job ichiga to'liq matn bilan beriladi yoki avval pull qilinadi.
- 2026-12-22: worker v3 (caffeinate -i -m -s, Drive yuklash fayl-bafayl 900 s x3) #317 da qo'yildi va ishlayapti; log belgisi token xeshi prefiksi.
- 2026-12-22: token rotatsiyasi to'xtovsiz: yangi token .next faylda, n8n eski+yangi xesh, worker xeshni API orqali ko'rib o'zi almashtiradi, keyin faqat yangi. macOS uyquda monotonic soat to'xtaydi → worker TIMEOUT ishlamaydi.
- 2026-12-19: render kadrlari loyiha papkasiga yozilib AGENT_OUT bo'sh qolsa worker «xato» deydi; 0 baytli fayl n8n Drive yuklashini yiqitadi. Qoida: har Mac job oxirida `mac_job_helpers.finish()`; holat faqat `kutilmoqda`.

- 2026-12-15: oldingi hisobot DaVinci Resolve'ni "yo'q" degan, chunki faqat /Applications tekshirilgan; ilova ~/Desktop da edi. Qoida: dastur mavjudligi Spotlight/bir nechta joy bo'yicha tekshiriladi, bitta yo'l bilan "yo'q" deyilmaydi.

## Izolyatsiya
Bu loyihada faqat `brand/brand-card.md` ishlatiladi. Boshqa loyihalarning brend belgilari (ro'yxati: `../00_TEMUR/registry/projects.json` → brand_tokens) bu papkada uchramasligi kerak.
Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
