# Bu nimadan yasalgan? — PC pilot 001 hero frame 4K

- run_id: `bny-20261215-0140-pc-pilot-001-hero-frame-4k`
- status: **new**
- gate: PASS

## Inputs
```json
{
  "format": "3840x2160",
  "engine": "Blender 5.3 Cycles",
  "brand": "VELTRON"
}
```

## Outputs
- `04_BU_NIMADAN_YASALGAN/production/pc_pilot_001/renders/hero_4k_v2.png` (QC: `04_BU_NIMADAN_YASALGAN/production/pc_pilot_001/qc/hero_4k_v2_qc.json`)

## Acceptance criteria
- [x] 3840x2160 PNG render mavjud va ochiladi — hero_4k_v2.png 3840x2160 16-bit PNG, 31 MB, ochildi (ImageMagick crop/resize)
- [x] qc_check hero-4k PASS — qc_check hero-4k PASS: clip 0.41%, crushed 2.23%, DR 0.925, median 0.314, sharp 17.21 (qc/hero_4k_v2_qc.json)
- [x] Vizual korik: fotoreal materiallar, kontakt soyalar, 100% cropda shovqin/firefly yoq — 100% crop: qc/v2_crop100_fan.jpg (egilgan parraklar + venturi), v2_crop100_cpu_ram.jpg, v2_crop100_gpu_label.jpg; firefly/shovqin yo'q; izoh: GPU yorlig'ida kichik artefakt, PCB padlari ushoqqa o'xshaydi
- [x] 9:16 markaziy crop ham ishlaydi — qc/v2_crop_9x16.jpg: kuler, CPU, RAM markazda qoladi

## Ruxsatlar
- (kerak emas)

## Tarix
- 2026-12-15T01:40 created 
- 2026-12-15T02:38 output 04_BU_NIMADAN_YASALGAN/production/pc_pilot_001/renders/hero_4k_v2.png 
- 2026-12-15T02:38 criterion 0 met 
- 2026-12-15T02:38 criterion 1 met 
- 2026-12-15T02:38 criterion 2 met 
- 2026-12-15T02:38 criterion 3 met 
