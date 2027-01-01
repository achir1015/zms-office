"""從 MariaDB 官方網站取得 Windows 版，只取出內附需要的檔案到 packaging/mariadb。

版本與 SHA256 寫死在這裡，下載的內容不符就停止（官方公布：sha256sums.txt）。
用法：python tools/fetch_mariadb.py [輸出資料夾]
"""
import hashlib
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile

VER = "10.11.18"
NAME = "mariadb-%s-winx64" % VER
URL = "https://archive.mariadb.org/mariadb-%s/winx64-packages/%s.zip" % (VER, NAME)
SHA256 = "1e36bb0834718e56fd53e150978b55429e5da921a97c07c16b41086c0c61099c"
KEEP = """COPYING README.md THIRDPARTY
bin/concrt140.dll bin/msvcp140.dll bin/msvcp140_1.dll bin/msvcp140_2.dll bin/msvcp140_atomic_wait.dll
bin/msvcp140_codecvt_ids.dll bin/vcruntime140.dll bin/vcruntime140_1.dll bin/server.dll
bin/mariadb-admin.exe bin/mariadb-dump.exe bin/mariadb-install-db.exe bin/mariadb.exe bin/mariadbd.exe bin/mysqld.exe
share/errmsg-utf8.txt share/fill_help_tables.sql share/maria_add_gis_sp.sql share/maria_add_gis_sp_bootstrap.sql
share/mysql_performance_tables.sql share/mysql_system_tables.sql share/mysql_system_tables_data.sql
share/mysql_sys_schema.sql share/mysql_test_data_timezone.sql share/mysql_test_db.sql
share/chinese/errmsg.sys share/english/errmsg.sys""".split()
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "packaging", "mariadb")
    if os.path.exists(out):
        raise SystemExit("已經有 %s，不覆蓋" % out)
    with tempfile.TemporaryFile() as f:
        h = hashlib.sha256()
        with urllib.request.urlopen(URL, timeout=120) as r:
            while chunk := r.read(1 << 20):
                h.update(chunk)
                f.write(chunk)
        if h.hexdigest() != SHA256:
            raise SystemExit("SHA256 不符，停止：" + h.hexdigest())
        with zipfile.ZipFile(f) as z:
            names = [n[len(NAME) + 1:] for n in z.namelist() if n.startswith(NAME + "/")]
            want = KEEP + [n for n in names if n.startswith("share/charsets/") and not n.endswith("/")]
            for n in want:
                p = os.path.join(out, *n.split("/"))
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with z.open(NAME + "/" + n) as src, open(p, "wb") as dst:
                    shutil.copyfileobj(src, dst)
    print("完成：MariaDB %s，%d 個檔案 → %s" % (VER, len(want), out))


if __name__ == "__main__":
    main()
