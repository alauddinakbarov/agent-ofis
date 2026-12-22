# Tizim tekshiruvi — 2026-12-19 (Automation Lab)

## Ko'rilgan manbalar
- mac_navbat qatorlar #156–265 (110 ta, 15–19 dekabr): tayyor 75+, xato 14, `navbatda` 12, ishlanmoqda/kutilmoqda 5.
- n8n ijrolar (15-dekabrdan): xato 6 ta (3 tasi 19-dek Mac navbat API, 3 tasi eski Lab sinovlari).
- Repo testlari `run_all.sh`: ALL PASS.

## Topilgan xatolar va tuzatishlar
| # | Xato | Sabab | Tuzatish | Holat |
|---|---|---|---|---|
| 1 | Blender render tugagan, lekin «xato» (#195, 235, 236, 248–250, 260) | Kadrlar loyiha papkasiga yozilgan, AGENT_OUT bo'sh → worker xato deydi | `scripts/mac_lib/mac_job_helpers.py` `finish()`: hisobot + kontakt-varaq AGENT_OUT ga; linter blender `-a` render'da `finish(` talab qiladi | ✅ repo (test PASS) |
| 2 | Drive yuklash yiqiladi (n8n ijro 3824/3827/3830, #254 atrofi) | AGENT_OUT da 0 baytli `ns03_render_log.txt` → Google Drive node «Invalid identifier» | `finish()` 0 baytli fayllarni olib tashlaydi; qoidaga yozildi | ✅ repo; ✅ workflow «Fayllarni ajratish» 0 baytni o'tkazadi (publish 19.12) |
| 3 | `ffprobe` topilmadi (#179, 181, 183, 185) | worker PATH'ida ffprobe yo'q | probe v5 (#266): ffprobe worker PATH'ida bor (n4.4.1), symlink kerak bo'lmadi; disk 364.6 GB bo'sh | ✅ |
| 4 | 12 qator `navbatda` (#220, 221, 225–234) hech qachon ishlanmagan | Worker faqat `kutilmoqda` ni oladi | Qoida yozildi; bu qatorlar keyinroq qayta yuborilgan (#256–259), eskirgan | ✅ qoida; ✅ 12 qator `bekor` (19.12, vaqtinchalik workflow arxivlandi) |
| 5 | 3 soatda to'xtatildi (#202) | worker TIMEOUT 3 soat | Qoida: ≤2.5 soatlik bo'laklar | ✅ qoida |
| 6 | Mac'dan `git push` (#259) rc 128 | Mac'da GitHub login yo'q | Linter ogohlantiradi; natija Drive orqali | ✅ |
| 7 | `git show origin/<branch>` rc 128 (#200) | branch fetch qilinmagan | Qoida: avval `fetch`, keyin `FETCH_HEAD` | ✅ qoida |
| 8 | ffmpeg amix xatosi (#216, 1618 VEYRA ovoz) | Loyiha skripti (kirish fayli) | 1618 loyihasi o'zi qayta ishlagan bo'lishi mumkin; tekshirilmadi | ◻️ |

## Xavfsizlik
- `Mac navbat — API` workflow'i tokenni ochiq saqlamaydi (faqat sha256 xeshi bilan solishtiradi), lekin n8n xato-ijrolari webhook header'ini saqlaydi → eski token sizgan deb hisoblanadi. Token bu hisobotga yozilmadi.
- Rotatsiya rejasi (to'xtovsiz): 1) Mac'da yangi token (`~/AgentOfis/.agent_token`, 600) — job #267; 2) n8n eski YOKI yangi xeshni qabul qiladi; 3) worker.py yangi tokenni o'qiydi + qayta ishga tushadi; 4) n8n faqat yangi xesh → eski token o'ladi.
- ✅ Muddati o'tgan 3 ta joylash workflow'i nofaol qilindi (19.12): UuS3doUaYcZfc5u8, nV8MwVDRJd5zMWVC, LCHFCwuuzIPyjWpA.

## Production o'zgarishlar (egasi 19.12 ruxsat berdi)
1. ⏳ (sec2 bilan) `worker.py`: «skript ishladi, fayl yo'q» → `tayyor` + ogohlantirish; 0 baytli faylni yubormaslik.
2. ✅ `Mac navbat — API` workflow: Drive'ga yuklashdan oldin 0 baytli binary'ni o'tkazib yuborish.
3. ⏳ Token rotatsiyasi: #267 tahlili — worker tokenni `~/AgentOfis/.agent_token` dan o'qiydi (kodda yo'q), launchd har daqiqa ishga tushiradi. `sec_rotate_step2.py` (lab-20261219-sec2, navbatda NS03 v2 renderlaridan keyin): yangi token `.agent_token.next` (600), worker yamog'i, n8n yangi xeshni qabul qilgach worker o'zi almashtiradi → keyin n8n faqat yangi xesh.
4. ✅ 3 ta muddati o'tgan joylash workflow'ini nofaol qilish; 12 ta `navbatda` qatorni `bekor` qilish.

## Qo'shimcha (2026-12-20/21)
- ✅ `Mac navbat — API`: «Fayllarni ajratish» 0 baytni o'tkazadi (publish); 3 ta eski workflow nofaol; 12 qator `bekor`.
- ⏳ Token rotatsiyasi `lab-20261219-sec2` (#285) navbatda. Mac navbati 19.12 14:07–20.12 06:29 UTC va 20.12 09:16 UTC dan beri to'xtagan/juda sekin (#277 19+ soat «ishlanmoqda»). Ehtimoliy sabab: Mac uyqusi (macOS monotonic soat uyquda yurmaydi → worker 3 soatlik TIMEOUT ham ishlamaydi). Egasi: uyquni o'chirish / Mac'ni tekshirish.
- #276: render tayyor, lekin Drive yuklash `read operation timed out` (Mac → n8n /fayl, 300 s). Kuzatish kerak.

## Yakun (2026-12-22)
- ✅ #285 `sec_rotate_step2`: worker.py yamog'i qo'yildi (sha tekshirildi, zaxira `worker.py.bak-20261219`), yangi token Mac'da (600). Yangi xesh `07e8d40c…`.
- ✅ n8n `Mac navbat — API`: avval eski+yangi xesh, worker o'zi yangi tokenga o'tdi (#293 log `[token v2]`, `.agent_token.next` yo'q, yuklash+natija OK), so'ng faqat yangi xesh (publish d269f35a). Eski token o'lik.
- ✅ worker: rc=0 + fayl yo'q → `tayyor` + ogohlantirish; 0 baytli fayl yuborilmaydi.
- Ochiq: Mac uyqusi (render paytida uyquni o'chirish — egasi); `/fayl` yuklash timeout (#276–278, katta fayllar, 300 s).
- ✅ 2026-12-22 08:51 UTC tasdiq: n8n faqat yangi xesh (07:10 dan) — #295–300 hammasi Drive havolalari bilan `tayyor`. Token rotatsiyasi YAKUNLANDI, eski token o'lik.
- Eslatma: logdagi `[token v1]` belgisi kosmetik xato (belgi har yangi jarayonda v1 dan boshlanadi); worker v3 (`lab-20261222-wfix3`) uni token xeshi prefiksiga almashtiradi.
- ✅ 2026-12-22 17:56 UTC #317 `worker_fix_v3`: yamoq qo'yildi, caffeinate bor, #276–278 dan 6 fayl Drive'ga qayta yuklandi. #322 dan boshlab log belgisi `[token 07e8d4]` — v3 ishlayapti.
- Kuzatuv (boshqa loyihalar): AE 2027 osilib/crash bo'lyapti (#318, #324, #327: AppleEvent timeout -1712; AdobeCrashReport; "After Effects Installer" tomi ochiq). VOLTA va NS04 montajlari shundan to'xtagan.
