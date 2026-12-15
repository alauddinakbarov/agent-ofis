# Hero 4K v2 — QC (2026-12-15)
run_id: `bny-20261215-0140-pc-pilot-001-hero-frame-4k` · fayl: `04_BU_NIMADAN_YASALGAN/production/pc_pilot_001/renders/hero_4k_v2.png` (3840x2160, 16-bit; gitda JPG q94 nusxa)
Render: Blender 5.3.1 Cycles CPU (4 yadro), 256 sample, OIDN, 27 min 26 s.

## Obyektiv (qc_check hero-4k): PASS
clip 0.41% · crushed 2.23% · DR 0.925 · median 0.314 · centre sharpness 17.21 · flat noise 0.0 (OIDN'da bu metrika sezgir emas).

## Ko'z bilan (100% crop)
- ✅ Kuler fani: v1'dagi tekis parraklar o'rniga 9 ta egilgan, burilgan parrak va aylana qobiq (venturi). Endi sun'iy ko'rinmaydi.
- ✅ GPU fanlari: 11 ta egilgan parrak.
- ✅ CPU, issiqlik pastasi, RAM, VRM radiatorlari va mis issiqlik quvurlari toza; firefly va shovqin yo'q.
- ✅ 9:16 markaziy crop: kuler, CPU va RAM kadrda qoladi.
- ⚠️ Kichik kamchiliklar: (1) GPU'dagi VELTRON yozuvi oxirida ortiqcha belgi ko'rinadi (fokusdan tashqari, kichik); (2) PCB'dagi oltin padlar 100% kattalikda ushoqqa o'xshaydi; (3) issiqlik pastasi tomchisi CPU'dagi yozuvning bir qismini yopib turibdi.

## Verdikt
Gate PASS. Animatsiyadan oldin egasining tasdig'i kerak. Yuqoridagi 3 ta kamchilikni v3'da tuzatish mumkin: bepul, ~27 daqiqa render.
