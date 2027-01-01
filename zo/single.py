"""同一台電腦只能開一個文件office彙整（桌面版）。

為什麼：每開一個視窗都會啟動自己的 MariaDB，兩個資料庫程式同時用同一個資料夾會弄壞資料。
做法：在資料夾放一個鎖定檔（instance.lock），程式開著時一直鎖住；第二次開啟時拿不到鎖，就把原本的視窗叫到最前面後結束。
程式內更新會「關閉舊版 → 安裝 → 自動開新版」，新版可能比舊版早一點啟動，所以拿不到鎖時先等幾秒再判斷。
線上版子程序、手機 App 不使用（各自沒有本機資料庫）。
"""
import os
import sys
import time

from . import APP_ID, APP_NAME
from .settings import data_dir, legacy_dir

_handle = None          # 程式結束前一直開著（作業系統在程式結束時自動解鎖）
_legacy = None          # Store 版：同時鎖住一般安裝版，兩種版本不會一起執行（連接埠會互搶）


def _try_lock(f):
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


_mutex = None           # Windows：一般安裝版與 Store 版共用的鎖（兩者的資料夾不同，鎖定檔擋不到對方）


def _lock_mutex():
    global _mutex
    if os.name != "nt" or _mutex:
        return True
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.restype = ctypes.c_void_p
    h = k.CreateMutexW(None, False, "Local\\" + APP_ID + ".desktop")
    if h and ctypes.get_last_error() != 183:            # 183＝已經存在；拿不到（權限不足）代表對方以系統管理員執行
        _mutex = h
        return True
    if h:
        k.CloseHandle(ctypes.c_void_p(h))
    return False


def _lock_legacy():
    global _legacy
    p = os.path.join(legacy_dir(), "instance.lock") if legacy_dir() else ""
    if _legacy or not os.path.isfile(p):
        return True
    f = open(p, "rb")                      # 只讀不寫：Store 版寫入一般安裝版的資料夾會被 Windows 導到別處
    if _try_lock(f):
        _legacy = f
        return True
    f.close()
    return False


def acquire(wait=10.0, path=None):
    """拿到鎖回傳 True；別的視窗開著（等了 wait 秒仍拿不到）回傳 False。"""
    global _handle
    default = os.path.join(data_dir(), "instance.lock")
    path = path or default
    f = open(path, "a+")
    t0 = time.time()
    while True:
        if (path != default or (_lock_mutex() and _lock_legacy())) and _try_lock(f):
            f.seek(0)
            f.truncate()
            f.write(str(os.getpid()))
            f.flush()
            _handle = f
            return True
        if time.time() - t0 >= wait:
            f.close()
            return False
        time.sleep(0.5)


def activate_existing():
    """把已經開著的視窗叫到最前面。"""
    try:
        if os.name == "nt":
            _activate_windows()
        elif sys.platform == "darwin":
            exe = os.path.realpath(sys.executable)
            app = exe.split(".app/")[0] + ".app" if ".app/" in exe else ""
            if app:
                import subprocess
                subprocess.run(["open", app], timeout=10)      # App 已在執行時，open 只會把它叫到前面
    except Exception:
        pass


def _activate_windows():
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lp):
        n = user32.GetWindowTextLengthW(hwnd)
        if n and user32.IsWindowVisible(hwnd):
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if buf.value in (APP_NAME, APP_NAME + "（測試版）"):
                found.append(hwnd)
        return True
    user32.EnumWindows(cb, 0)
    for hwnd in found[:1]:
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)          # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
