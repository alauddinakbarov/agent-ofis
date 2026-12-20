# Xavfsizlik 2-qadam (egasi ruxsati 2026-12-19): yangi token + worker.py tuzatishlari.
# 1) ~/AgentOfis/.agent_token.next (chmod 600) ga YANGI token; hisobotga faqat sha256 xeshi.
# 2) worker.py yamog'i (zaxira: worker.py.bak-20261219, sha tekshiriladi):
#    - skript rc=0 lekin fayl yo'q -> "tayyor" + ogohlantirish (oldin "xato" edi)
#    - 0 baytli fayllar Drive'ga yuborilmaydi
#    - token_promote(): n8n workflow 3 ta webhookda yangi xeshni qabul qila boshlagach,
#      worker o'zi .agent_token ni yangisiga almashtiradi (to'xtovsiz rotatsiya)
#    - natija logiga "[token v1|v2]" belgisi (tekshirish uchun)
# Token qiymati hech qayerga chiqarilmaydi. Hech narsa o'chirilmaydi.
import os, json, hashlib, secrets, shutil, py_compile, tempfile
H = os.path.expanduser("~"); OUT = os.environ.get("AGENT_OUT", "."); R = {}
W = H + "/AgentOfis/worker.py"; NF = H + "/AgentOfis/.agent_token.next"
EXPECTED = "ba2310e0975849103d0bd348efa48ac3656361b83f59b9e23a801f8544c77141"

PROMOTE = r'''
# --- Token rotatsiyasi (2026-12-19): .agent_token.next n8n qabul qilgach asosiy tokenga aylanadi ---
TOKEN_V = "v1"
WF_ID = "CaEMkNf3uzoI3pUY"

def token_promote():
    global TOKEN, TOKEN_V
    base = os.path.dirname(os.path.abspath(__file__))
    nf = os.path.join(base, ".agent_token.next")
    if not os.path.exists(nf):
        return
    try:
        import hashlib
        nt = open(nf).read().strip()
        if not nt:
            return
        h = hashlib.sha256(nt.encode()).hexdigest()
        wf = api("GET", "/workflows/%s" % WF_ID)
        nodes = (wf or {}).get("nodes") or []
        hooks = [n for n in nodes if n.get("type") == "n8n-nodes-base.webhook"]
        okn = [n for n in hooks if h in json.dumps(n.get("parameters") or {})]
        if len(hooks) < 3 or len(okn) != len(hooks):
            return
        cur = os.path.join(base, ".agent_token")
        tmp = cur + ".tmp"
        with open(tmp, "w") as f: f.write(nt)
        os.chmod(tmp, 0o600)
        os.replace(tmp, cur)
        os.remove(nf)
        TOKEN, TOKEN_V = nt, "v2"
        log("Token yangilandi (sha256 %s...)" % h[:12])
    except Exception as e:
        log("Token yangilash tekshiruvi: %s" % e)

'''

EDITS = [
    ("            if os.path.getsize(f) <= 200 * 1024 * 1024: send.append(f)",
     "            if 0 < os.path.getsize(f) <= 200 * 1024 * 1024: send.append(f)\n"
     "            elif os.path.getsize(f) == 0: text += \"\\nOgohlantirish: 0 baytli fayl yuborilmadi: %s\" % os.path.basename(f)"),
    ('    holat = "tayyor" if ok and files else "xato"\n'
     '    if ok and not files: text += "\\nSkript ishladi, lekin AGENT_OUT papkasida fayl yo\'q."',
     '    holat = "tayyor" if ok else "xato"\n'
     '    if ok and not files: text += "\\nOgohlantirish: skript ishladi, lekin AGENT_OUT papkasida fayl yo\'q (holat: tayyor)."'),
    ("\ndef main():\n", "\n" + PROMOTE + "def main():\n"),
    ("    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\n    except OSError: return\n",
     "    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\n    except OSError: return\n"
     "    if api_key(): token_promote()\n"),
    ('"natija": "\\n".join(links), "log": text}',
     '"natija": "\\n".join(links), "log": text + "\\n[token %s]" % TOKEN_V}'),
]

def patch(src):
    for old, new in EDITS:
        n = src.count(old)
        if n != 1:
            raise SystemExit("YAMOQ TO'XTATILDI: kutilgan matn %d marta topildi: %r" % (n, old[:60]))
        src = src.replace(old, new)
    return src

if __name__ in ("__main__", "builtins") or os.environ.get("AGENT_OUT"):
    src = open(W).read()
    R["worker_sha256_oldin"] = hashlib.sha256(src.encode()).hexdigest()
    if "token_promote" in src:
        R["yamoq"] = "oldin qo'yilgan (o'tkazildi)"
    elif R["worker_sha256_oldin"] != EXPECTED:
        R["yamoq"] = "TO'XTATILDI: worker.py kutilgandan farq qiladi"
    else:
        bk = W + ".bak-20261219"
        if not os.path.exists(bk): shutil.copy2(W, bk); os.chmod(bk, 0o600)
        new = patch(src)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(W), suffix=".py")
        with os.fdopen(fd, "w") as f: f.write(new)
        py_compile.compile(tmp, doraise=True)
        os.chmod(tmp, os.stat(W).st_mode & 0o777)
        os.replace(tmp, W)
        R["yamoq"] = "qo'yildi"
        R["worker_sha256_keyin"] = hashlib.sha256(new.encode()).hexdigest()
    if not os.path.exists(NF):
        with open(NF, "w") as f: f.write(secrets.token_urlsafe(32))
        R["yangi_token"] = "yaratildi"
    else:
        R["yangi_token"] = "oldin bor"
    os.chmod(NF, 0o600)
    R["yangi_token_sha256"] = hashlib.sha256(open(NF).read().strip().encode()).hexdigest()
    R["yangi_token_mode"] = oct(os.stat(NF).st_mode & 0o777)
    json.dump(R, open(os.path.join(OUT, "sec_rotate_step2.json"), "w"), ensure_ascii=False, indent=1)
    print("OK step2", R.get("yamoq"), "hash", R["yangi_token_sha256"])
