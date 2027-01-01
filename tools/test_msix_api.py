"""Microsoft Store 版的功能測試（由 tools/test_msix.ps1 在 GitHub 建置機呼叫，不要在自己的電腦執行）。

python tools/test_msix_api.py <連接埠> setup   一般版：建立測試帳號與一份文件
python tools/test_msix_api.py <連接埠> store   Store 版：帶入的文件、交給其他工具、MCP 執行別名
"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

if not os.environ.get("GITHUB_ACTIONS"):
    raise SystemExit("只能在 GitHub Actions 執行")
PORT, MODE = int(sys.argv[1]), sys.argv[2]
USER, PW = "admin", "admin123"          # 和 tests/app_e2e.py 相同，只存在用完即丟的建置機
SID = ""


def api(name, body=None, raw=None, **q):
    url = "http://127.0.0.1:%d/api/%s?%s" % (PORT, name, urllib.parse.urlencode(dict(q, k="dev")))
    data = raw if raw is not None else (None if body is None else json.dumps(body).encode())
    req = urllib.request.Request(url, data=data, headers={"X-Session": SID, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())["data"]


def check(ok, text):
    if not ok:
        raise SystemExit("FAIL " + text)
    print("OK  ", text, flush=True)


if MODE == "setup":
    SID = api("setup", dict(uid=USER, name="Admin", pw=PW))["session"]
    d = api("doc_new", dict(kind="word", name="帶入測試"))
    check(d.get("id"), "一般版建立帳號與文件")
    sys.exit(0)

SID = api("login", dict(uid=USER, pw=PW))["session"]
docs = api("docs", view="mine")
check(any("帶入測試" in d["filename"] for d in docs), "看得到一般版的文件")
r = api("to_flipbook", raw=b"%PDF-1.4 test", name="交接測試")
check(r["web"] and os.path.isfile(r["path"]), "交給其他工具的檔案放在文件庫：" + r["path"])

cmd = api("mcp_info")["command"]
check("WindowsApps" in cmd and os.path.lexists(cmd), "MCP 執行別名 " + cmd)
msgs = [dict(jsonrpc="2.0", id=1, method="initialize", params=dict(protocolVersion="2025-06-18", capabilities={}, clientInfo=dict(name="ci", version="1"))),
        dict(jsonrpc="2.0", method="notifications/initialized"),
        dict(jsonrpc="2.0", id=2, method="tools/call", params=dict(name="list_documents", arguments=dict(view="mine")))]
p = subprocess.run([cmd], input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True, text=True, encoding="utf-8", timeout=120,
                   env=dict(os.environ, ZO_MCP_USER=USER, ZO_MCP_PASSWORD=PW, PYTHONUTF8="1"))
check("帶入測試" in p.stdout or "\\u5e36\\u5165" in p.stdout, "MCP 列出文件（%d 字）%s" % (len(p.stdout), p.stderr[-300:]))
