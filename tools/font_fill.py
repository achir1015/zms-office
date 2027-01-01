"""補齊 ONLYOFFICE 字型對應表（sdkjs/common/AllFonts.js）缺的粗體、斜體。

原因：離線版的對應表裡，有些名稱（例如 Calibri，實際用 Carlito 顯示）只登記了一般體。
文件用到粗體時，編輯器會拿粗體的字符編號去畫別的字型檔，中文後面的英文和數字變成亂字。
做法：兩個名稱的一般體是同一個字型檔時，把缺的樣式補成一樣。可重複執行。

python tools/font_fill.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "vendor", "onlyoffice", "sdkjs", "common", "AllFonts.js")
ROW = re.compile(r'\["([^"]+)"((?:\s*,\s*-?\d+){8})\]')


def main():
    with open(FILE, encoding="utf-8", newline="") as f:
        s = f.read()
    rows = {m.group(1): json.loads("[" + m.group(2).strip().lstrip(",") + "]") for m in ROW.finditer(s)}
    full = {}
    for v in rows.values():
        if v[0] >= 0 and sum(x >= 0 for x in v[::2]) > sum(x >= 0 for x in full.get(v[0], [-1])[::2]):
            full[v[0]] = v
    done = []

    def fix(m):
        v = rows[m.group(1)]
        best = full.get(v[0], v)
        new = [x for i in range(0, 8, 2) for x in (v[i:i + 2] if v[i] >= 0 else best[i:i + 2])]
        if new == v:
            return m.group(0)
        done.append(m.group(1))
        return '["%s",%s]' % (m.group(1), ",".join(map(str, new)))

    s = ROW.sub(fix, s)
    with open(FILE, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("字型對應 %d 個，補齊 %d 個：%s" % (len(rows), len(done), "、".join(done)))


if __name__ == "__main__":
    main()
