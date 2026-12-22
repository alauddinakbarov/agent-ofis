# Worker tuzatishi v3 (egasi ruxsati 2026-12-22: "shularni tuzatginda o'zing").
# 1) Uyqu: har topshiriq /usr/bin/caffeinate -i -m -s ostida ishlaydi (render paytida Mac uxlamaydi;
#    -s faqat quvvatga ulanganda). Qopqoq yopilsa macOS baribir uxlaydi (tashqi monitor bo'lmasa).
# 2) Drive yuklash: fayllar BITTADAN yuboriladi, 900 s timeout, 3 urinish (oldin hammasi bitta so'rovda, 300 s).
# 3) Log belgisi: "[token <sha256[:6]>]" (oldingi v1/v2 belgisi har jarayonda v1 ko'rsatardi).
# 4) #276-278 natija fayllari (Drive'ga yuklanmagan) AGENT_OUT ga NUSXA qilinadi (asl fayllar joyida qoladi).
# Zaxira: worker.py.bak-20261222. sha tekshiriladi; mos kelmasa hech narsa o'zgarmaydi. Hech narsa o'chirilmaydi.
import os, json, glob, hashlib, shutil, py_compile, tempfile
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
W = H + "/AgentOfis/worker.py"
EXPECTED = "268e1a6df5c88793d9a9dceb342b12775a68efa59f3f1e8d3714e371ec50c1c5"

UPLOAD_OLD = '''def upload_all(fps, job):
    data, ctype = build_multipart(fps, job)
    res = req("/fayl", data, {"Content-Type": ctype}, "POST")
    links = res.get("links") or []
    if not isinstance(links, list): links = [links]
    return [str(l or "") for l in links]
'''
UPLOAD_NEW = '''def upload_all(fps, job):
    # v3 (2026-12-22): fayllar bittadan, 900 s, 3 urinish
    out = []
    for fp in fps:
        link, err = "", None
        for attempt in range(3):
            try:
                data, ctype = build_multipart([fp], job)
                res = req("/fayl", data, {"Content-Type": ctype}, "POST", timeout=900)
                links = res.get("links") or [res.get("link")]
                if not isinstance(links, list): links = [links]
                link = str(links[0] or "") if links else ""
                if link: break
            except Exception as e:
                err = e
            time.sleep(10 * (attempt + 1))
        if not link: log("Yuklash xatosi %s: %s" % (os.path.basename(fp), err or "havola qaytmadi"))
        out.append(link)
    return out
'''

EDITS = [
    ('def req(path, data=None, headers=None, method="GET"):',
     'def req(path, data=None, headers=None, method="GET", timeout=300):'),
    ("    with urllib.request.urlopen(r, timeout=300, context=CTX) as resp:",
     "    with urllib.request.urlopen(r, timeout=timeout, context=CTX) as resp:"),
    (UPLOAD_OLD, UPLOAD_NEW),
    ('    log("Topshiriq #%s: %s ishga tushdi" % (job["id"], dastur))\n',
     '    if os.path.exists("/usr/bin/caffeinate"):\n'
     '        cmd = ["/usr/bin/caffeinate", "-i", "-m", "-s"] + cmd  # v3: render paytida uyqu yo\'q\n'
     '    log("Topshiriq #%s: %s ishga tushdi" % (job["id"], dastur))\n'),
    ('"log": text + "\\n[token %s]" % TOKEN_V}',
     '"log": text + "\\n[token %s]" % __import__("hashlib").sha256(TOKEN.encode()).hexdigest()[:6]}'),
]

def patch(src):
    for old, new in EDITS:
        n = src.count(old)
        if n != 1:
            raise SystemExit("YAMOQ TO'XTATILDI: kutilgan matn %d marta topildi: %r" % (n, old[:60]))
        src = src.replace(old, new)
    return src

if os.environ.get("AGENT_OUT"):
    src = open(W).read()
    R["worker_sha256_oldin"] = hashlib.sha256(src.encode()).hexdigest()
    if "v3 (2026-12-22)" in src:
        R["yamoq"] = "oldin qo'yilgan (o'tkazildi)"
    elif R["worker_sha256_oldin"] != EXPECTED:
        R["yamoq"] = "TO'XTATILDI: worker.py kutilgandan farq qiladi"
    else:
        bk = W + ".bak-20261222"
        if not os.path.exists(bk): shutil.copy2(W, bk); os.chmod(bk, 0o600)
        new = patch(src)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(W), suffix=".py")
        with os.fdopen(fd, "w") as f: f.write(new)
        py_compile.compile(tmp, doraise=True)
        os.chmod(tmp, os.stat(W).st_mode & 0o777)
        os.replace(tmp, W)
        R["yamoq"] = "qo'yildi"
        R["worker_sha256_keyin"] = hashlib.sha256(new.encode()).hexdigest()
    R["caffeinate"] = os.path.exists("/usr/bin/caffeinate")
    # #276-278: yuklanmagan natijalarni nusxalash (faqat kichik fayllar, <=40 MB)
    copied = []
    for jid in ("276", "277", "278"):
        for d in glob.glob(H + "/AgentOfis/natijalar/%s_*" % jid):
            for f in sorted(glob.glob(d + "/*")):
                b = os.path.basename(f)
                if os.path.isfile(f) and not b.startswith("_") and 0 < os.path.getsize(f) <= 40 * 1024 * 1024:
                    dst = os.path.join(OUT, "job%s_%s" % (jid, b))
                    shutil.copy2(f, dst); copied.append(os.path.basename(dst))
    R["qayta_yuklash"] = copied
    json.dump(R, open(os.path.join(OUT, "worker_fix_v3.json"), "w"), ensure_ascii=False, indent=1)
    print("OK worker_fix_v3", R["yamoq"], "caffeinate", R["caffeinate"], "nusxa", len(copied))
