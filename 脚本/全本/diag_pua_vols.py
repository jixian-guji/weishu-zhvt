# -*- coding: utf-8 -*-
"""分卷统计 PUA，确定样张（卷1-14）需定字范围。"""
import json
import os
import collections

os.chdir(os.path.dirname(os.path.abspath(__file__)))
vols = json.load(open("vols.json", encoding="utf-8"))
PUA = lambda c: 0xE000 <= ord(c) <= 0xF8FF
for lo, hi in [(1, 14), (15, 45), (46, 80), (81, 110), (111, 130)]:
    cnt = collections.Counter()
    for v in vols:
        if lo <= v["no"] <= hi:
            cnt.update(c for c in "".join(v["paras"]) if PUA(c))
    print("卷%3d-%3d PUA %3d 种 %4d 处  最密: %s" %
          (lo, hi, len(cnt), sum(cnt.values()),
           ", ".join("U+%04X×%d" % (ord(c), n) for c, n in cnt.most_common(8))))
print("\n=== 样张卷1-14 逐处 PUA 上下文 ===")
for v in vols:
    if v["no"] > 14:
        continue
    for p in v["paras"]:
        for i, c in enumerate(p):
            if PUA(c):
                ctx = p[max(0, i - 6):i + 7]
                print("卷%-3d U+%04X  %s" % (v["no"], ord(c), ctx))
