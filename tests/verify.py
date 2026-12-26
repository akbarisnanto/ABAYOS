#!/usr/bin/env python3
"""Verifikasi ABAYOS di server: setup, login, metrics, katalog, hak akses, pairing, install."""
import json, os, subprocess, sys, time, urllib.request, urllib.error, http.cookiejar

BASE = os.environ.get("ABAYOS_BASE", "http://127.0.0.1")  # port 80 bawaan
def client():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def call(op, path, data=None, method=None):
    req = urllib.request.Request(BASE + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"}, method=method or ("POST" if data is not None else "GET"))
    try:
        with op.open(req, timeout=120) as r: return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}")

admin, user = client(), client()
print("status:", call(admin, "/api/status"))
print("setup admin uji:", call(admin, "/api/setup", {"username": "adminuji", "password": "uji-password-123"}))
s, nodes = call(admin, "/api/nodes"); n = nodes["nodes"][0]
print("node:", n["name"], "online:", n["online"], "cpu%:", n["metrics"]["cpu_percent"],
      "ram GB:", round(n["metrics"]["ram"]["total"]/1e9, 2), "disks:", [(d["label"], round(d["total"]/1e9)) for d in n["metrics"]["disks"]])
print("apps terdeteksi:", len(n["apps"]), [a["name"] for a in n["apps"]][:8])
print("free -m:"); print(subprocess.run(["free","-m"],capture_output=True,text=True).stdout)
s, cat = call(admin, "/api/catalog")
print("katalog:", len(cat["apps"]), "aplikasi; contoh:", [a["title"] for a in cat["apps"][:5]])
adminer = next((a for a in cat["apps"] if a["title"].lower() == "adminer"), None)
print("adminer di katalog:", adminer["id"] if adminer else None)
# user biasa
print("buat user biasa:", call(admin, "/api/users", {"username": "temanuji", "password": "teman-password-123",
      "role": "user", "permissions": ["view_dashboard"]}))
print("login user:", call(user, "/api/login", {"username": "temanuji", "password": "teman-password-123"}))
print("user akses file manager (harus 403):", call(user, "/api/files?path=/DATA")[0])
print("user install (harus 403):", call(user, "/api/install", {"app_id": adminer["id"]})[0])
print("user lihat nodes:", call(user, "/api/nodes")[0])
print("admin file manager:", call(admin, "/api/files?path=/DATA")[0])
print("admin traversal /etc (harus 400):", call(admin, "/api/files?path=/etc")[0])
# pairing agent loopback
s, inv = call(admin, "/api/nodes/invite", {})
print("kode pairing:", inv)
agent = subprocess.Popen([sys.executable, "/opt/abayos/abayos.py", "--agent", "--controller", BASE,
                          "--code", inv["code"], "--name", "STB-Uji-Loopback"],
                         env={"ABAYOS_DATA": "/tmp/abayos-agent-data", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"},
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(5)
s, pend = call(admin, "/api/nodes/pending"); print("pending:", pend)
if pend["pending"]:
    print("approve:", call(admin, "/api/nodes/pending/%s/approve" % pend["pending"][0]["id"], {}))
time.sleep(12)
s, nodes = call(admin, "/api/nodes")
print("nodes setelah pairing:", [(x["name"], x["online"]) for x in nodes["nodes"]])
# install Adminer sungguhan (otomatis)
s, res = call(admin, "/api/install", {"app_id": adminer["id"], "node_mode": "auto", "storage_mode": "auto"})
print("install job:", res)
job_id = res["job"]["id"]
for i in range(60):
    time.sleep(5)
    s, job = call(admin, "/api/jobs/" + job_id)
    print(" job:", job["status"])
    if job["status"] in ("done", "error"): break
print("hasil install:", job)
if job["status"] == "done":
    port = job["result"]["port"]
    time.sleep(3)
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/" % port, timeout=15) as r:
            print("Adminer HTTP:", r.status, "port:", port)
    except Exception as e: print("Adminer belum menjawab:", e)
    s, nodes = call(admin, "/api/nodes")
    print("adminer di daftar apps:", [a for x in nodes["nodes"] for a in x["apps"] if "adminer" in a["name"]])
    # aksi stop/start pada container uji
    print("stop adminer:", call(admin, "/api/apps/local/adminer/action", {"action": "stop"})[1]["status"])
    print("start adminer:", call(admin, "/api/apps/local/adminer/action", {"action": "start"})[1]["status"])
    print("logs adminer:", len(call(admin, "/api/apps/local/adminer/logs")[1].get("logs", "")), "char")
    print("uninstall adminer:", call(admin, "/api/uninstall", {"node_id": "local", "app_id": adminer["id"]}))
    print("docker ps adminer:", subprocess.run(["docker","ps","-a","--filter","name=adminer","--format","{{.Names}} {{.Status}}"],capture_output=True,text=True).stdout or "(tidak ada)")
agent.terminate()
print("SELESAI VERIFIKASI")
