# Nega shunday? — Visual bible (v1, 2026-12-15)

Asos: `brand-card.md` (qat'iy) + skill `nega-shunday-reels-qoidalari` + `sochniy-video-darajasi`. Bu hujjat ularni 9 sohaga kengaytiradi; zid kelsa brend kartasi ustun.

## 1. Bitta dunyo: "olim daftari"
Hamma narsa kvadrat setkali qog'ozda grafit qalam bilan chizilgandek: qog'oz #FAF8F3 + tola teksturasi, setka #D9D6CE (54 px, har 5-chi qalin), kontur grafit #2B2B2B (5–6 px, yengil "titrash" har 4 kadrda), ikkinchi daraja #5A5A5A, shtrixli soya 45°/60°. **Qizil #C8102E faqat urg'u**: asosiy qism, kalit so'z, javob. Boshqa rang yo'q (ko'k suv ham shtrix bilan beriladi).

## 2. Vizual standartlar → qog'oz uslubida
| Standart | Qanday chiziladi | Vosita |
|---|---|---|
| Anatomik 3D | aniq 3D model → Freestyle kontur + shtrix; muhim a'zo qizil | Blender |
| Molekulyar animatsiya | haqiqiy geometriya (bog' uzunligi, burchak) dan hisoblangan atomlar; O kulrang-oq, urg'u qizil, vodorod bog' — punktir | Blender bpy (ice_lattice.py namunasi) |
| Makro/mikro | masshtab sakrashi kadr almashuvi bilan (kamera zoom emas): 1 sm → 1 mm → 1 µm, har birida o'lchov chizig'i | Blender / 2D |
| Cutaway | obyekt kesimi, kesik yuza shtrixli, ichki qismlar raqamli yorliq bilan | Blender + 2D |
| Scientific simulation | oqim chiziqlari, traektoriyalar, zarralar — formula/simulyatsiyadan hisoblanadi, qo'lda chizilmaydi | Python (numpy), Three.js |
| Scale comparison | noma'lum kattalik tanish narsa yonida (tanga, qo'l, avtobus) | 2D |
| Kinetic typography | so'zma-so'z subtitr, kalit so'z qizil ramkada burchak nuqtalari bilan | Remotion / compose |
| Diagramma | grafit o'qlar, JetBrains Mono raqamlar, birlik majburiy | Remotion / compose |

## 3. Kadr qoidalari (o'zgarmas)
- Kadr ≤2,8 s (odatda ~2–2,6 s); hook birinchi 2 s da.
- 2D: kamera qimirlamaydi (zoom/pan/silkinish yo'q), faqat elementlar harakatlanadi.
- 3D: bir xil masofada, chiziqli tezlikda aylanish; har sahna boshqa tomondan; obyekt kadrni katta egallaydi.
- Har kadr 4–5 qatlam: qog'oz fon → asosiy obyekt → raqamli yorliqlar (01, 02… + leader chiziq) → raqam/o'lchov → subtitr.
- Detal zichligi: har kadrda kamida 3 ta "jonli" mayda element (pufakcha, zarra, shtrix, tebranish).
- Ilmiy to'g'rilik: proporsiya va raqamlar manbadan/hisobdan (masalan aysberg kesimida suv usti maydoni aynan 10%). Sxema masshtabsiz bo'lsa ekranda "sxema" deb yoziladi.

## 4. Tipografiya va joylashuv (1080x1920)
- Xavfsiz zona: tepa 270 px, past 672 px, yon 65 px. Asosiy kontent 270–1248 px oralig'ida.
- Subtitr: Barlow Condensed Bold 76 px, tepada (y≈300), 1–2 qator; aytilayotgan so'z #2B2B2B, o'tganlari #5A5A5A, kelajakdagilar och; kalit so'z qizil + ramka.
- Yorliq: Barlow Condensed SemiBold 44 px; raqam doirasi JetBrains Mono Bold 34 px. Formula: STIX Two Math. Kichik izoh/manba: Inter Medium 30 px, o'ng past burchakda.

## 5. Tuzilma
Hook (savol/kutilmagan da'vo, 0–2 s) → 1/3 nima bo'ladi → 2/3 nega (mexanizm) → 3/3 natija/taqqoslash → logo (shesterna + qizil nuqta) → izohga CTA.

## 6. Taqiqlar
Neon, gradient, stok-foto, tekis "flat vektor" ikonka, multfilm yuz, AI-generatsiya qilingan "ilmiy" tasvir (ruxsatsiz va tekshirilmagan), manbasiz raqam, harakat yo'nalishi xatosi.
