# Tizim tekshiruvi — 2026-12-19 (Automation Lab)

## Ko'rilgan manbalar
- mac_navbat qatorlar #156–265 (110 ta, 15–19 dekabr): tayyor 75+, xato 14, `navbatda` 12, ishlanmoqda/kutilmoqda 5.
- n8n ijrolar (15-dekabrdan): xato 6 ta (3 tasi 19-dek Mac navbat API, 3 tasi eski Lab sinovlari).
- Repo testlari `run_all.sh`: ALL PASS.

## Topilgan xatolar va tuzatishlar
| # | Xato | Sabab | Tuzatish | Holat |
|---|---|---|---|---|
| 1 | Blender render tugagan, lekin «xato» (#195, 235, 236, 248–250, 260) | Kadrlar loyiha papkasiga yozilgan, AGENT_OUT bo'sh → worker xato deydi | `scripts/mac_lib/mac_job_helpers.py` `finish()`: hisobot + kontakt-varaq AGENT_OUT ga; linter blender `-a` render'da `finish(` talab qiladi | ✅ repo (test PASS) |
| 2 | Drive yuklash yiqiladi (n8n ijro 3824/3827/3830, #254 atrofi) | AGENT_OUT da 0 baytli `ns03_render_log.txt` → Google Drive node «Invalid identifier» | `finish()` 0 baytli fayllarni olib tashlaydi; qoidaga yozildi | ✅ repo; ⏳ workflow filtri (ruxsat) |
| 3 | `ffprobe` topilmadi (#179, 181, 183, 185) | worker PATH'ida ffprobe yo'q | probe v5 `~/AgentOfis/tools/bin/ffprobe` symlink (faqat yo'q bo'lsa) | ⏳ navbatda |
| 4 | 12 qator `navbatda` (#220, 221, 225–234) hech qachon ishlanmagan | Worker faqat `kutilmoqda` ni oladi | Qoida yozildi; bu qatorlar keyinroq qayta yuborilgan (#256–259), eskirgan | ✅ qoida; qatorlarni «bekor» qilish — ruxsat |
| 5 | 3 soatda to'xtatildi (#202) | worker TIMEOUT 3 soat | Qoida: ≤2.5 soatlik bo'laklar | ✅ qoida |
| 6 | Mac'dan `git push` (#259) rc 128 | Mac'da GitHub login yo'q | Linter ogohlantiradi; natija Drive orqali | ✅ |
| 7 | `git show origin/<branch>` rc 128 (#200) | branch fetch qilinmagan | Qoida: avval `fetch`, keyin `FETCH_HEAD` | ✅ qoida |
| 8 | ffmpeg amix xatosi (#216, 1618 VEYRA ovoz) | Loyiha skripti (kirish fayli) | 1618 loyihasi o'zi qayta ishlagan bo'lishi mumkin; tekshirilmadi | ◻️ |

## Xavfsizlik
- `Mac navbat — API` workflow'ida X-Agent-Token ochiq yozilgan va n8n ijro tarixida (webhook header) ham saqlanadi. Token bu hisobotga yozilmadi. Tavsiya: tokenni almashtirish va Credentials'ga ko'chirish (egasi ruxsati).
- Muddati o'tgan, lekin faol 3 ta joylash workflow'i: UuS3doUaYcZfc5u8, nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA (o'chirish — egasi ruxsati).

## Egasi ruxsatini kutayotgan production o'zgarishlar
1. `worker.py`: «skript ishladi, fayl yo'q» → `tayyor` + ogohlantirish; 0 baytli faylni yubormaslik.
2. `Mac navbat — API` workflow: Drive'ga yuklashdan oldin 0 baytli binary'ni o'tkazib yuborish.
3. Token rotatsiyasi + Credentials.
4. 3 ta muddati o'tgan joylash workflow'ini nofaol qilish; 12 ta `navbatda` qatorni `bekor` qilish.
