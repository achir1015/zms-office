"""製作 Microsoft Store 格式（MSIX）。先執行 tools/build_windows.py prepare vendor pack。

用法：python tools/build_msix.py                     測試版（未簽章，只能在自己的電腦試裝）
      python tools/build_msix.py --store             送審版，身分資料讀 packaging/store.json（合作夥伴中心 → 產品識別）
需要 Windows SDK 的 makeappx.exe、makepri.exe。
"""
import glob
import json
import os
import shutil
import subprocess
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from zo import APP_ID, APP_NAME, APP_VERSION, AUTHOR  # noqa: E402

# 未簽章的測試套件，發行者一定要帶這個識別碼，Windows 才肯安裝
TEST = dict(name="ZMS.Office.Test", publisher="CN=ZMS Office Test, OID.2.25.311729368913984317654407730594956997722=1",
            publisher_display=AUTHOR, display=APP_NAME + "（測試版）")
DESC = "免費的文件工具：文書、試算表、簡報、PDF 與流程圖，五個工具在同一個程式裡"
# 「開啟檔案」清單：只加入選項，不搶預設程式（和 packaging/installer.iss 一致）
TYPES = "docx doc docm dotx odt rtf xlsx xls xlsm ods csv pptx ppt pptm ppsx odp pdf epub drawio vsdx".split()

RESERVED = ("[content_types].xml", "appxmanifest.xml", "appxblockmap.xml", "appxsignature.p7x")    # 由 MSIX 自己產生，內容裡不能有

MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:uap5="http://schemas.microsoft.com/appx/manifest/uap/windows10/5"
  xmlns:desktop4="http://schemas.microsoft.com/appx/manifest/desktop/windows10/4"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
  IgnorableNamespaces="uap uap5 desktop4 rescap">
  <Identity Name="{name}" Publisher="{publisher}" Version="{version}" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>{display}</DisplayName>
    <PublisherDisplayName>{publisher_display}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>
  <Resources>
    <Resource Language="zh-TW" />
  </Resources>
  <Applications>
    <Application Id="App" Executable="{exe}" EntryPoint="Windows.FullTrustApplication"
      desktop4:SupportsMultipleInstances="true">
      <uap:VisualElements DisplayName="{display}" Description="{desc}" BackgroundColor="transparent"
        Square150x150Logo="Assets\\Square150x150Logo.png" Square44x44Logo="Assets\\Square44x44Logo.png" />
      <Extensions>
        <uap5:Extension Category="windows.appExecutionAlias" Executable="{mcp}" EntryPoint="Windows.FullTrustApplication">
          <uap5:AppExecutionAlias desktop4:Subsystem="console">
            <uap5:ExecutionAlias Alias="{mcp}" />
          </uap5:AppExecutionAlias>
        </uap5:Extension>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="zmsoffice">
            <uap:SupportedFileTypes>
{types}
            </uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
      </Extensions>
    </Application>
  </Applications>
  <Capabilities>
    <Capability Name="internetClient" />
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
"""


def sdk(name):
    found = glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\%s" % name)
    if not found:
        raise SystemExit("找不到 %s（Windows SDK）" % name)
    return max(found, key=lambda p: [int(x) for x in p.split(os.sep)[-3].split(".")])


def run(*cmd):
    """執行 SDK 工具；失敗時把它的訊息印出來，不然只看得到代碼 1。"""
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode:
        raise SystemExit("%s 失敗（%d）：\n%s" % (os.path.basename(cmd[0]), r.returncode, r.stdout.decode("utf-8", "replace")[-3000:]))


def images(out):
    from PIL import Image
    os.makedirs(out)
    src = Image.open(os.path.join(HERE, "web", "assets", "icon-512.png")).convert("RGBA")

    def save(name, size, pad=0.0):
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        n = round(size * (1 - pad))
        im.paste(src.resize((n, n), Image.LANCZOS), ((size - n) // 2,) * 2)
        im.save(os.path.join(out, name))
    for scale in (100, 200, 400):
        save("StoreLogo.scale-%d.png" % scale, 50 * scale // 100)
        save("Square44x44Logo.scale-%d.png" % scale, 44 * scale // 100)
        save("Square150x150Logo.scale-%d.png" % scale, 150 * scale // 100, 0.3)
    for n in (16, 24, 32, 48, 256):                         # 工作列、開始功能表：不要系統底色
        save("Square44x44Logo.targetsize-%d.png" % n, n)
        save("Square44x44Logo.targetsize-%d_altform-unplated.png" % n, n)


def main():
    store = "--store" in sys.argv
    ids = json.load(open(os.path.join(HERE, "packaging", "store.json"), encoding="utf-8")) if store else TEST
    major, minor, patch = APP_VERSION.split(".")
    version = "%d.%s.%s.0" % (int(major) + 1, minor, patch)    # Store 規定第一碼不能是 0、第四碼一定是 0
    exe = APP_ID + ".exe"
    dist = os.path.join(HERE, "dist", APP_ID)
    if not os.path.isfile(os.path.join(dist, exe)):
        raise SystemExit("請先執行 tools/build_windows.py prepare vendor pack")
    vendor = os.path.join(HERE, "build", "vendor")
    if not os.path.isdir(vendor):
        raise SystemExit("請先執行 tools/build_windows.py vendor")
    root = os.path.join(HERE, "build", "msix")
    shutil.rmtree(root, ignore_errors=True)
    shutil.copytree(dist, root)
    shutil.copytree(os.path.join(HERE, "packaging", "mariadb"), os.path.join(root, "mariadb"))
    shutil.copytree(vendor, os.path.join(root, "vendor"))
    # python-docx 附的範本原始資料夾，執行時只用 default.docx；裡面的 [Content_Types].xml 是 MSIX 的保留檔名，會讓打包失敗（0x8007007b）
    shutil.rmtree(os.path.join(root, "_internal", "docx", "templates", "default-docx-template"), ignore_errors=True)
    bad = [os.path.join(r, f) for r, _, fs in os.walk(root) for f in fs if f.lower() in RESERVED]
    if bad:
        raise SystemExit("MSIX 不接受的保留檔名：\n" + "\n".join(bad))
    images(os.path.join(root, "Assets"))
    vals = dict(ids, version=version, exe=exe, mcp=APP_ID + "MCP.exe", desc=DESC)
    with open(os.path.join(root, "AppxManifest.xml"), "w", encoding="utf-8") as f:
        types = "\n".join("              <uap:FileType>.%s</uap:FileType>" % t for t in TYPES)
        f.write(MANIFEST.format(types=types, **{k: escape(v, {'"': "&quot;"}) for k, v in vals.items()}))
    if "AppListEntry" in MANIFEST or MANIFEST.count("<Application ") != 1:
        raise SystemExit("Microsoft Store 不接受隱藏的程式（AppListEntry=none）：MCP 要掛在主程式的執行別名")
    cfg = os.path.join(HERE, "build", "priconfig.xml")
    run(sdk("makepri.exe"), "createconfig", "/cf", cfg, "/dq", "zh-TW", "/pv", "10.0.0", "/o")
    # 只登記圖示，不把整個程式資料夾的檔案都當成資源
    pri = os.path.join(HERE, "build", "msix-pri")
    shutil.rmtree(pri, ignore_errors=True)
    os.makedirs(pri)
    shutil.copytree(os.path.join(root, "Assets"), os.path.join(pri, "Assets"))
    run(sdk("makepri.exe"), "new", "/pr", pri, "/cf", cfg, "/mn", os.path.join(root, "AppxManifest.xml"),
        "/of", os.path.join(root, "resources.pri"), "/o")
    out = os.path.join(HERE, "dist-installer", "%s-%s-%s.msix" % (APP_ID, version, "store" if store else "test"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run(sdk("makeappx.exe"), "pack", "/d", root, "/p", out, "/o")
    print("完成：%s（%.1f MB）" % (out, os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()
