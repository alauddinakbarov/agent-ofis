# Bu nimadan yasalgan? — PC pilot 002 (kompyuterning noldan yig'ilishi)

Sana: 2026-12-15 · Holat: pilot bosqichi (to'liq video tasdiqdan keyin)

## 1. Oldingi Claude videolari tahlili

Ko'rib chiqildi: `~/AgentOfis/pc_video/three/montaj/PC_yigish_AE.mp4` (1080x1920, 24 fps, 105.6 s, Three.js) va `S2_motion.mp4` (8 s), hamda repo'dagi hero v1/v2 (Blender, 4K still).

| Kamchilik | Nima ko'rindi | Pilot 002 da yechim |
|---|---|---|
| Real emas | Three.js, tekis soya, GI yo'q, hammasi bir xil ko'k-kulrang plastik | Blender Cycles, PBR (nikel, mis, oltin, anodlangan alyuminiy, poroshok bo'yoq), AgX |
| Oddiy shakllar | Korpus, PSU, quti — bo'sh qutilar; karton quti bilan CPU | Har detal real o'lchamda, o'z qismlari bilan (ILM, latch, fin, heatpipe, honeycomb) |
| Fon | Har qadamda to'yingan rangli fon (binafsha, pushti, to'q sariq), kesma rangli o'tishlar | Qora-grafit studiya siklorama + rim yorug'lik (egasining yangi standarti) |
| Kamera | Ko'pincha tepadan izometrik, bir xil burchak, CPU kadrdan chiqib ketadi | Har shot boshqa burchak: keng 3/4, makro past, pastdan yuqoriga, frontal makro, yon profil, keng orbita; tezlik chiziqli |
| Masshtab | CPU soketdan katta, RAM korpusdan baland | Hamma o'lcham manbadan (ATX 305x244, DDR5 133.35 mm, LGA1851 45x37.5, M.2 22x80, PSU 150x86x140) |
| Fizika | Detallar sakrab o'rnashadi, latch/qulf yo'q | Sekinlashib yaqinlashish, kontakt, kichik bosilish; load plate + lever yopiladi, RAM latch, PCIe latch, M.2 vint buraladi, fanlar sekin aylana boshlaydi |
| Hero v2 | Plata ustida tasodifiy oltin "ushoqlar", kuler havoda osilgan, fon bo'sh | Tartibli trassalar, chip atrofida SMD guruhlari; butun yig'ilish kontekstda |
| Matn | Yirik rangli sarlavhalar kadrni to'sadi | Pilotda yozuv minimal; yorliqlar keyingi bosqichda Remotion'da |

## 2. Texnik faktlar (manbalar)

| Fakt | Qiymat | Manba |
|---|---|---|
| ATX plata | 305 x 244 mm (12 x 9.6 in) | https://en.wikipedia.org/wiki/ATX |
| DDR5 modul | 288 pin, 1.1 V, modulda PMIC | https://en.wikipedia.org/wiki/DDR5 |
| DIMM uzunligi | 133.35 mm | https://en.wikipedia.org/wiki/DIMM |
| LGA 1851 | 1851 kontakt, CPU 45 x 37.5 mm, Arrow Lake-S (Core Ultra 200S), 2024-10-24 | https://en.wikipedia.org/wiki/LGA_1851 |
| LGA 1851 kuler | LGA 1700 bilan bir xil montaj teshiklari | https://en.wikipedia.org/wiki/LGA_1851 , Corsair |
| M.2 2280 | 22 mm eni, 80 mm uzunligi; NVMe odatda M-key | https://en.wikipedia.org/wiki/M.2 |
| ATX PSU | 150 x 86 x 140 mm | https://en.wikipedia.org/wiki/ATX , https://seasonic.com/insights/what-is-atx-psu/ |
| ATX 3.1 | 12VHPWR o'rniga 12V-2x6 | https://en.wikipedia.org/wiki/ATX |

Tekshirilmagan (videoda raqam sifatida ishlatilmaydi): termopasta miqdori, 12V-2x6 quvvati, DDR4/DDR5 notch farqi.

## 3. Visual bible

- **Fon:** qora-grafit siklorama (albedo ~0.01–0.02, mayda notekislik), orqa devorda yumshoq sovuq nur. Tekis qora emas.
- **Yorug'lik:** katta softbox (old-chap-tepa, iliq oq), tepada ingichka strip, ikki yon rim (chap sovuq ko'k, o'ng iliq), past old fill, orqa fon nuri.
- **Materiallar:** PCB qora niqob + lak, mis trassalar, oltin kontaktlar; IHS nikel (cho'tkalangan); fin alyuminiy; heatpipe mis; korpus qora poroshok bo'yoq (mikro-bump); kabel o'ralgan qora sleeve.
- **Ranglar:** asosan neytral metall; aksent: mis (iliq), oq LED strip (sovuq). Neon yo'q.
- **Kamera:** 40–85 mm, DOF f/4–f/8, chiziqli orbita (masofa o'zgarmaydi), har shot boshqa tomondan; motion blur shutter 0.5.
- **Brend:** VELTRON (o'ylab topilgan); haqiqiy logotip yo'q. Model nomlari ham o'ylab topilgan.
- **Format:** master 3840x2160 16:9 30 fps; 9:16 alohida kompozitsiya (pilot tasdiqlangach).

## 4. Pilot ssenariysi (13 s, diktorsiz, sound design bilan)

| # | Vaqt | Kadr | Harakat | Ovoz |
|---|---|---|---|---|
| 0 | 0.0–2.0 | CAM_0 keng 3/4 | Korpus ichida plata; CPU, RAM, SSD, kuler, GPU oldinga "portlatilgan" holda suzadi | past ambient, yumshoq whoosh |
| A | 2.0–4.0 | CAM_A makro, soketga 3/4 | CPU sekinlashib soketga tushadi, load plate yopiladi, richag qulflanadi | metall tegishi, "klik", richag |
| B | 4.0–6.0 | CAM_B pastdan, DIMM bo'ylab | Ikki DDR5 modul slotga kiradi (A2, B2), latchlar yopiladi | ikki "klik" |
| C | 6.0–7.5 | CAM_C frontal makro | M.2 SSD 18° burchakda kiradi, pastga bosiladi, vint buraladi | plastik kontakt, vint |
| D | 7.5–9.5 | CAM_D yon profil | Termopasta, kuler tushadi, fan aylana boshlaydi | og'ir metall tegishi, fan start |
| E | 9.5–13.0 | CAM_E keng orbita | GPU PCIe ga tushadi, latch, hamma fanlar ishga tushadi | og'ir "klik", fanlar, elektron puls |

## 5. Asset manifest

| # | Aktiv | O'lcham | Detallar | Animatsiya |
|---|---|---|---|---|
| 1 | Motherboard (ATX) | 305x244x1.6 mm | trassa/via/silk tekstura, LGA soket (plastik, kontakt maydoni, ILM, load plate, richag), VRM choke + finli radiator, I/O shroud + LED, 4 DIMM (latch), PCIe x16 armor + latch, x16b, x1, M.2 + standoff, chipset radiator, SATA, headerlar, CMOS, audio kondensatorlar, IC + SMD guruhlari, 9 montaj vinti | load plate, richag, RAM latch, PCIe latch |
| 2 | CPU (LGA1851) | 45x37.5 mm | substrat, 1851-pad tekstura (pastki), markaz kondensatorlari, IHS + quloqlar, lazer yozuv, pin-1 uchburchak, termopasta | tushish, o'rnashish |
| 3 | RAM DDR5 x2 | 133.35x31 mm | PCB, 288 oltin kontakt, off-centre notch, alyuminiy spreader, accent, top fin | tushish, latch |
| 4 | SSD M.2 2280 | 22x80 mm | M-key barmoqlar, controller (nikel qopqoq), 2 NAND, DRAM, SMD, vint | burchak bilan kirish, bosish, vint |
| 5 | Kuler (tower) | 127x54x~160 mm | nikel kontakt, blok, 4 mis U-heatpipe, 58 fin (tishli qirra), top cover, 120 mm fan (9 egilgan parrak, venturi, rezina pad), mount bar, prujinali vintlar | tushish, fan spin-up |
| 6 | PSU (ATX) | 150x86x140 mm | poroshok bo'yoq, yorliq, honeycomb panjara, IEC + switch, modulli panel, fan panjarasi + rotor | fan |
| 7 | GPU (3 fan) | ~300x122x50 mm | PCB, PCIe oltin barmoqlar, backplate (ventlar, logo), fin stack, 5 heatpipe, shroud + accent, 3 rotor (11 parrak), I/O bracket + portlar, 12V-2x6 ulagich, LED | tushish, fanlar |
| 8 | Korpus (mid-tower) | 460x440x230 mm | poroshok bo'yoq, tray + CPU cutout, top vent, rear I/O cutout, 7 slot qopqoq, rear 120 fan, 3 old fan, PSU shroud (vent, logo), rezina grommetlar, oyoqlar | fanlar |
| 9 | Kabellar | — | 24-pin (2x12 sleeve sim), EPS 8-pin (2x4), ulagichlar | statik |

## 6. Render rejasi

- Mac M5 Pro (20 yadroli GPU, Metal), Blender 5.3 Cycles, OIDN denoise, AgX Medium High Contrast.
- Hero: 3840x2160, frame 1, CAM_HERO.
- Pilot: 390 kadr 3840x2160 30 fps → ffmpeg H.264 + numpy SFX.
- QC: har shotdan kadrlar, 100% crop, kontakt varag'i; `qc_check.py` (hero-4k, video).
