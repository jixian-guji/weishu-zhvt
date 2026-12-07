# -*- coding: utf-8 -*-
"""魏书目录 vs 正文篇名对照，确认一一映射与附录边界。"""
import re

SRC = r"C:\git\daizhigev20\史藏\正史\魏书.txt"
lines = open(SRC, encoding="utf-8-sig").read().splitlines()

toc = [(i + 1, l.strip()) for i, l in enumerate(lines) if re.match(r"^卷", l.strip())]
heads = [(i + 1, l.strip()) for i, l in enumerate(lines)
         if re.match(r"^(帝纪|列传|志|灵征)", l.strip())]
print("目录=%d 正文篇名=%d（不含目录区附录行/末尾汇总行）" % (len(toc), len(heads)))

# 跳过末尾汇总行（极长）与目录区
real_heads = [(i, l) for i, l in heads if len(l) < 120]
print("去汇总后正文篇名=%d" % len(real_heads))

for k in range(max(len(toc), len(real_heads))):
    t = toc[k][1] if k < len(toc) else "—"
    h = real_heads[k][1] if k < len(real_heads) else "—"
    mark = "  " if k < min(len(toc), len(real_heads)) else "!!"
    print("%s%3d | %-28s | %s" % (mark, k + 1, t, h[:55]))

print("\n=== 文末 11520-11545 ===")
for i in range(11519, 11545):
    print("%d %s" % (i + 1, lines[i].strip()[:100]))
