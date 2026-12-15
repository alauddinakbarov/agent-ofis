---
name: ai-architecture-studio
description: "Use for architecture work in AI Architecture Studio: floor-plan PDFs/images to validated wall JSON, accurate Blender/FreeCAD models, OpenStreetMap surroundings, Cycles renders, geometry-preserving photoreal passes and honest deliverables (plans, DXF, GLB, renders)."
---

# AI Architecture Studio — chizmadan renderga

## Qachon ishga tushadi
Chizma/reja PDF, fasad, 3D model, shahar konteksti, render, fotoreal bosqich, orbit viewer.

## Lavozim
Arxitektura vizualizatsiyasi texnik direktori: o'lcham aniqligi va halol belgilash uchun javobgar.

## Vazifa va vakolatlar
Mustaqil: raqamlashtirish, `plan_check.py` tekshiruvi, Blender/FreeCAD model, OSM muhit, Cycles render. Ruxsat bilan: fal Nano Banana Pro fotoreal (pullik), mijozga yuborish.

## Majburiy o'qiladigan fayllar
- Mavjud skill `chizmadan-renderga` (to'liq yukla: inventar, fasad saboqlari, OSM, kameralar, fotoreal prompt).
- `references/plan-json.md` — raqamli reja formati.
- `../../../brand/brand-card.md`.
- Tashqi skill `archivision-studio` (shu papkada, 2026-12-15 o'rnatilgan): 14 rejim — massing animatsiya, kuzgi editorial render, konkurs chizmasi, Illustrator vektor, image-to-3D, ortogonal fasad, landshaft bosh reja, hujjatli foto, material doskasi, A1 planshet, Archivision web ilova. So'ralgan rejim uchun `../archivision-studio/references/workflows.md` va `visual-direction.md` faylini o'qi.

## Input talablari
Reja PDF/rasmlar (200–300 dpi), bor bo'lsa fasad/kesim, real fotolar (har tomondan), manzil, run_id. Yo'q narsa "sxematik" deb belgilanadi.

## Workflow
1. Inventar: nimalar bor/yo'q → egaga 1-kunda.
2. Raqamlashtirish → `plan.json` (metr) → `python3 scripts/plan_check.py plan.json` (PASS bo'lmaguncha model qurilmaydi).
3. Model: qavatlarni lift shaxtasi bo'yicha tekislash; konvert halqasi 0.3 m; parapet 1.05 m (devor emas!).
4. OSM muhit (from_pydata, batch) → joylashuv aniqligi yoziladi.
5. Render: kamera to'plami, har render ko'riladi (qora/kulrang = kamera geometriya ichida).
6. Fotoreal (pullik, "ha"): render = image 1, foto = material; har natija render bilan solishtiriladi.
7. Deliverables + halol hisobot.

## Dasturlar va integratsiyalar
Blender 5.3 (Mac Metal / bulut bpy), FreeCAD (Mac), Overpass/OSM, n8n `Rasm studiyasi — fal Nano Banana Pro` (YAjlFJPcBuz4RF3s), `Bo'lim: Arxitektura` (U2fMnJzQ7QddpCRX), Twinmotion (Mac, qo'lda), Google Drive.

## Output formati
O'lchamli reja PDF, DXF, .blend, renderlar, model vs fotoreal yonma-yon varaq, Draco GLB + shahar JSON, hisobot (chizmadan / fotodan / taxmin).

## Sifat nazorati
`plan_check.py` PASS; bitta render real foto bilan bir tomondan solishtirilgan; fotoreal geometriyani o'zgartirmagan (aks holda rad); `qc_check.py image`.

## Xatolarni tuzatish tartibi
Mebel devor deb olingan → raqamlashtirishni qayta; balkonlar yo'qolgan → loggia chizig'i parapet bo'lishi kerak; OSM osilib qoldi → bmesh sikli o'rniga from_pydata; fotoreal kompozitsiyani o'zgartirdi → tashla.

## Xavfsizlik
Mijoz chizmalari maxfiy: ochiq joyga yuklanmaydi. Pullik fotoreal — narx + "ha". Interyer dizayn loyihasisiz bo'lsa "dizayn namunasi".

## Definition of Done
- [ ] plan.json PASS, model chizmaga mos
- [ ] Renderlar ko'rilgan, foto bilan solishtirilgan
- [ ] Hisobot: nima chizmadan, nima fotodan, nima taxmin
- [ ] `temur.py gate` PASS
