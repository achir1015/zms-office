"""程式設定與資料夾位置。

* 開發時：資料放在專案下 data/
* 安裝版：Windows %LOCALAPPDATA%\\ZMSOffice、macOS ~/Library/Application Support/ZMSOffice
  （程式更新、解除安裝都不會動到資料）
* Microsoft Store 版：%LOCALAPPDATA%\\Packages\\<套件>\\LocalState\\ZMSOffice（移除程式時 Windows 會一併刪除）
"""
import json
import os
import secrets
import sys
from dataclasses import asdict, dataclass, field

from . import APP_ID

DEFAULT_PORT = 3578          # 與其他資料助秘系統（3318／3338／3358／3378／3418／3538／3558…）錯開


def program_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resource_dir() -> str:
    """assets 等唯讀資源所在（PyInstaller 打包後在 _internal 或 _MEIPASS）。"""
    return getattr(sys, "_MEIPASS", program_dir())


_family = None


def store_family() -> str:
    """Microsoft Store 版（MSIX）的套件名稱；一般安裝版、開發模式是空字串。"""
    global _family
    if _family is None:
        _family = ""
        if os.name == "nt" and getattr(sys, "frozen", False):
            import ctypes
            n = ctypes.c_uint32(256)
            buf = ctypes.create_unicode_buffer(256)
            try:
                if ctypes.windll.kernel32.GetCurrentPackageFamilyName(ctypes.byref(n), buf) == 0:
                    _family = buf.value
            except AttributeError:                      # 太舊的 Windows 沒有這個功能
                pass
    return _family


def legacy_dir() -> str:
    """Store 版：一般安裝版的資料夾（有資料才回傳）。"""
    if not store_family() or os.environ.get("ZO_DATA_DIR"):
        return ""
    d = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), APP_ID)
    return d if os.path.isfile(os.path.join(d, "settings.json")) else ""


def import_legacy(src="", dst="") -> bool:
    """Store 版第一次開啟：把一般安裝版的帳號、文件清單、設定複製過來（原資料不動）。

    文件本身在「文件」資料夾，兩種版本看到的是同一份。要先確定一般安裝版已經關閉（single.acquire）。
    settings.json 最後才寫，中途失敗下次會重來。
    """
    import shutil
    src, dst = src or legacy_dir(), dst or data_dir()
    if not src or os.path.isfile(os.path.join(dst, "settings.json")):
        return False
    with open(os.path.join(src, "settings.json"), encoding="utf-8") as f:
        o = json.load(f)
    old = o.get("datadir") or os.path.join(src, "mariadb")
    if o.get("mode", "embedded") == "embedded":
        from .dbserver import listening
        if listening("127.0.0.1", o.get("port") or DEFAULT_PORT):
            raise RuntimeError("原本版本的資料庫還在執行，請重新開機後再打開一次。")
        if os.path.isdir(old):
            shutil.copytree(old, os.path.join(dst, "mariadb"), dirs_exist_ok=True)
        o["datadir"] = ""
    o["mariadb_bin"] = ""
    tmp = os.path.join(dst, "settings.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)
    os.replace(tmp, os.path.join(dst, "settings.json"))
    return True


def data_dir() -> str:
    env = os.environ.get("ZO_DATA_DIR") or os.environ.get("FLET_APP_STORAGE_DATA")   # 後者＝手機 App 的資料夾
    if env:
        os.makedirs(env, exist_ok=True)
        return env
    if getattr(sys, "frozen", False):
        if os.name == "nt":
            base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
            if store_family():
                base = os.path.join(base, "Packages", store_family(), "LocalState")
        elif sys.platform == "darwin":
            base = os.path.expanduser("~/Library/Application Support")
        else:
            base = os.path.expanduser("~/.local/share")
        d = os.path.join(base, APP_ID)
    else:
        d = os.path.join(program_dir(), "data")
    os.makedirs(d, exist_ok=True)
    return d


def bundled_mariadb() -> str:
    """安裝版附帶的 MariaDB：Windows 在程式旁 mariadb/bin；macOS 在 .app/Contents/Resources/mariadb/bin。"""
    exe = "mariadbd.exe" if os.name == "nt" else "mariadbd"
    for c in (os.path.join(program_dir(), "mariadb", "bin"),
              os.path.normpath(os.path.join(program_dir(), "..", "Resources", "mariadb", "bin")),
              os.path.normpath(os.path.join(program_dir(), "..", "mariadb", "bin"))):   # macOS 的 MCP 在 Resources/mcp
        if os.path.isfile(os.path.join(c, exe)):
            return c
    return ""


def _mariadb_candidates():
    exe = "mariadbd.exe" if os.name == "nt" else "mariadbd"
    yield os.environ.get("ZO_MARIADB_BIN", "")
    yield os.path.join(program_dir(), "mariadb", "bin")                                    # Windows 安裝版
    yield os.path.normpath(os.path.join(program_dir(), "..", "Resources", "mariadb", "bin"))  # macOS .app
    yield r"C:\mariadb\bin"
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    if os.path.isdir(pf):
        for n in sorted(os.listdir(pf), reverse=True):
            if n.lower().startswith("mariadb"):
                yield os.path.join(pf, n, "bin")
    yield from ("/opt/homebrew/opt/mariadb/bin", "/usr/local/opt/mariadb/bin", "/usr/bin", "/usr/sbin")
    _ = exe


def find_mariadb() -> str:
    exe = "mariadbd.exe" if os.name == "nt" else "mariadbd"
    for c in _mariadb_candidates():
        if c and os.path.isfile(os.path.join(c, exe)):
            return c
    return ""


@dataclass
class Settings:
    mode: str = "embedded"       # embedded＝程式自己啟停資料庫；server＝連到既有的 MariaDB
    host: str = "127.0.0.1"
    port: int = DEFAULT_PORT
    user: str = "root"
    password: str = ""
    database: str = "zms_office"
    mariadb_bin: str = ""
    datadir: str = ""
    last_user: str = ""
    skipped_version: str = ""
    extra: dict = field(default_factory=dict)

    @staticmethod
    def file() -> str:
        return os.path.join(data_dir(), "settings.json")

    @classmethod
    def load(cls) -> "Settings":
        s = cls()
        if os.path.isfile(cls.file()):
            with open(cls.file(), encoding="utf-8") as f:
                for k, v in json.load(f).items():
                    if hasattr(s, k):
                        setattr(s, k, v)
        if not s.datadir:
            s.datadir = os.path.join(data_dir(), "mariadb")
        exe = "mariadbd.exe" if os.name == "nt" else "mariadbd"
        bundled = bundled_mariadb()
        if bundled:
            s.mariadb_bin = bundled            # 安裝版一律用附帶的資料庫程式（程式搬家或更新後路徑也對）
        elif not os.path.isfile(os.path.join(s.mariadb_bin or "", exe)):
            s.mariadb_bin = find_mariadb()
        if s.mode == "embedded" and not s.password:
            s.password = secrets.token_urlsafe(18)
        return s

    def save(self):
        with open(self.file(), "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=2)
