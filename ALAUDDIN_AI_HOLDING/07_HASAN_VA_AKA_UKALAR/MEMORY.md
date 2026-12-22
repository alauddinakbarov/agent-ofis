# Hasan va aka-ukalar — loyiha xotirasi

Faqat shu loyihaga tegishli, TEKSHIRILGAN faktlar. Har yozuv: sana + manba. Taxmin yozilmaydi.
Har topshiriq oxirida yangilanadi (xato → sabab → yangi qoida/test → saboq).

## Doimiy faktlar
- Missiya: Bolalar YouTube kanali @hasanvaakaukalar, rukn 'Bu nimadan tayyorlanadi?': qo'shiq-video epizodlar, 4K.
- Kanallar: YouTube: @hasanvaakaukalar
- n8n workflow/jadval: RfyTKgdBQfZx0Wvs
- Loyiha skill'i: `hasan-aka-ukalar-studio`; mavjud skill'lar: hasan-aka-ukalar-video-qoidalari

- 1-qism "Non nimadan tayyorlanadi?" 2026-12-11 da joylangan: YouTube id F9YFw-5WLz4 (manba: n8n exec 3361).
- 2026-12-10: bir xil fayl ikki marta yuklangan, id FPUY190ezwY va oXIC6znBrRM (manba: n8n exec 3225, 3227). Takrorligi YouTube'da tekshirilmagan.
- Mac'da Adobe After Effects 2027 va aerender bor; Baloo 2 va Nunito ~/Library/Fonts ga o'rnatildi (manba: mac_navbat #147, 2026-12-15).
- Ritm: haftada 1 ta sifatli video (egasi qarori 2026-12-15). Ovozlar keyin tanlanadi.
- AE montaj yo'li ishlaydi: `tests/ae_brand_test.py` (osascript DoScript → renderQueue H.264 4K), mac_navbat #291, 2026-12-22.
- Agent/dastur/skill xaritasi: `PROFILE_REGISTRY.json`.

## Qarorlar
- To'liq ro'yxat: `DECISIONS.md`.

## Saboqlar (xato → qoida)
- Joylash qoidasi (egasi, 2026-12-15): privacy `public`; lekin yakuniy video avval loyiha chatida ko'rsatiladi va egasi tasdiqlagandan keyingina n8n joylash chaqiriladi.

## Izolyatsiya
Bu loyihada faqat `brand/brand-card.md` ishlatiladi. Boshqa loyihalarning brend belgilari (ro'yxati: `../00_TEMUR/registry/projects.json` → brand_tokens) bu papkada uchramasligi kerak.
Tekshiruv: `python3 ../SHARED_SKILLS/quality-control/scripts/isolation_check.py`.
