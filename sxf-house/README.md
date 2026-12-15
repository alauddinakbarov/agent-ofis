# SXF House — CRM prototipi

Faqat test ma'lumotlari. Haqiqiy mijoz, narx yoki shartnoma yo'q.

- `calc.js` — narx, bo'lib to'lash jadvali, FIFO to'lov taqsimoti, qarzdorlik (aging), zaxira, moliya, smeta farqi
- `calc.test.js` — `node --test sxf-house/calc.test.js`
- `schema.sql` — Supabase qoralamasi, alohida `sxf_draft` sxemasida, RLS yoqilgan. Ega tasdig'isiz qo'llanmaydi.
- `prototype/` — `template.html` + `build.js` → `index.html` (calc.js ichiga joylanadi)

## Supabase (2026-12-15)
- `schema.sql` `sxf_draft` sxemasiga qo'llandi; API uchun yopiq (anon/authenticated huquqsiz, RLS yoqilgan).
- `seed_test.sql` — soxta test ma'lumoti. SQL'dagi `debt_aging` natijasi `expected_test.json` (calc.js) bilan 9/9 mos.
- `public.n8n_chat_histories` uchun RLS yoqildi; n8n `postgres` roli bilan ulanadi va RLS'ni chetlab o'tadi, shuning uchun ish buzilmaydi.

## n8n
- "SXF House — to'lov nazorati (ichki eslatma)" (nofaol): har kuni 09:00 muddati o'tgan va 3 kun ichidagi to'lovlarni faqat egaga Telegram'da yuboradi. Mijozlarga hech narsa yubormaydi.
