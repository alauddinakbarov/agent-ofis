# Nega shunday? — kontent strategiyasi (v1, 2026-12-15)

## 1. Pozitsiya
"Nega shunday?" — o'zbek tilidagi yagona "olim daftari" uslubidagi ilmiy kanal: har javob 1:1 aniq chizma, har raqam manbali, har video bitta savolga to'liq javob beradi.
Va'da: **"60 soniyada — tushunarli va tekshirilgan."**

## 2. Auditoriya (gipoteza, analitika bilan tekshiriladi)
14–35 yoshli o'zbekzabon tomoshabin: maktab/OTM o'quvchilari, ota-onalar (bolaga tushuntirish uchun), qiziquvchan kattalar. Til: oddiy, ammo atama to'g'ri.

## 3. Mavzu tanlash formulasi
Ball = Auditoriya (1–10) + Vizual (1–10). Faqat ≥15 ball + birlamchi manbasi borlari kalendarga kiradi. Har 10 videodan: 4 ta "kundalik hayot" (piyoz, telefon, dush), 3 ta "wow" (gekkon, GPS, Mentos), 3 ta "fan asosi" (osmon, muz, kamalak).
Soha balansi: bir soha ketma-ket 2 martadan ortiq chiqmaydi.

## 4. Formatlar
| Format | Davomiylik | Ishlatilishi |
|---|---|---|
| Asosiy Reels | 45–60 s (brend kartasi) | 1/3–2/3–3/3 to'liq tushuntirish |
| Pilot / teaser | 10–15 s | uslub va hook testi; asosiy Reels'ning qisqa "javob" versiyasi (egasi tasdiqlasa) |
| Story | 15 s | Reels chiqqan kuni, savol stikeri bilan ("Siz bilarmidingiz?") |
| Karusel (keyin) | 6 slayd | eng ko'p saqlangan mavzular qayta ishlanadi |

## 5. Hook qoidalari
Birinchi 2 s: (a) noto'g'ri tushunchani buzish ("Bu kimyoviy reaksiya EMAS"), (b) shaxsiy tajriba ("Piyoz sizni ataylab yig'latadi"), (c) kutilmagan raqam (manbali). Hook ekranda ham, subtitrda ham.

## 6. Ritm va nashr
- Boshlanish: pilot tasdig'idan keyin kuniga 1 Reels, 19:00 Toshkent (oldingi post vaqti bilan bir xil), Story — 20:30.
- Ishlab chiqarish quvvati realligi: 1 to'liq 45–60 s video ≈ 1 kun ishlab chiqarish. Shuning uchun kalendar "rejada" holatida; har haftada 7 ta emas, avval 3–4 ta sifatli video bilan boshlash tavsiya etiladi, keyin bufer yig'ilgach kunlikka o'tish.
- Navbatga faqat egasi tasdiqlagan video qo'yiladi (`Nega shunday — queue`), boshqa brend navbatiga hech qachon.

## 7. Caption shabloni
1-qator: hook savoli. 2–3 qator: javobning qisqa mazmuni. Izohga savol (CTA). Oxirida: `Manbalar: ...` (birlamchi manba nomlari). 5–8 heshteg: #negashunday #ilm + soha (#fizika, #biologiya, #kosmos ...) + #oʻzbekcha.

## 8. Analitika (har video, 48 soat va 7 kundan keyin)
| Ko'rsatkich | Nimani bildiradi | Qaror |
|---|---|---|
| 3 s ushlab qolish / hook | hook kuchi | past bo'lsa hook formatini almashtirish |
| O'rtacha ko'rish % | ritm va tushunarlilik | past bo'lsa kadr/matn qisqartirish |
| Saqlash (saves) | foydalilik | yuqori mavzular → karusel |
| Ulashish (shares) | "wow" omili | o'xshash mavzular soni oshiriladi |
| Izohlardagi savollar | yangi mavzular manbai | `research/topics-*.md` ga qo'shiladi |
Ma'lumot manbai: Instagram Graph API insights (n8n credential orqali) — avtomatik yig'ish workflow'i rejada, yoqish ruxsat bilan. Hozircha qo'lda kiritiladi (`calendar-30d.csv` → `analitika`).

## 9. Eksperimentlar (birinchi 30 kun)
1. Hook turi (a/b/c) bo'yicha 3 s ushlab qolish taqqoslash.
2. Diktorli vs faqat subtitr (ElevenLabs ruxsat berilsa).
3. 45 s vs 60 s bir xil mavzu darajasida.
Har eksperiment natijasi `MEMORY.md` → Saboqlar.
