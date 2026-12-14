# -*- coding: utf-8 -*-
"""《魏书》底本诊断：规模、卷目、正文篇名、异常字符。"""
import re
import collections

SRC = r"C:\git\daizhigev20\史藏\正史\魏书.txt"
s = open(SRC, encoding="utf-8-sig").read()
lines = s.splitlines()
han = len(re.findall(r"[\u4e00-\u9fff]", s))
print("规模: 行数=%d 字符=%d 汉字=%d" % (len(lines), len(s), han))

toc = [(i + 1, l.strip()) for i, l in enumerate(lines) if re.match(r"^卷", l.strip())]
print("目录条目=%d 首=%s 末=%s" % (len(toc), toc[0][1], toc[-1][1]))

heads = [(i + 1, l.strip()) for i, l in enumerate(lines)
         if re.match(r"^(帝纪|列传|志|灵征|附录)", l.strip())]
print("正文篇名行=%d" % len(heads))
for i, l in heads[:8]:
    print("  %d %s" % (i, l))
print("  ...")
for i, l in heads[-8:]:
    print("  %d %s" % (i, l))

pua = collections.Counter(c for c in s if 0xE000 <= ord(c) <= 0xF8FF)
pua2 = collections.Counter(c for c in s
                           if (0xF0000 <= ord(c) <= 0xFFFFD) or (0x100000 <= ord(c) <= 0x10FFFD))
print("PUA(BMP) 种类=%d 总处=%d" % (len(pua), sum(pua.values())))
for c, n in sorted(pua.items(), key=lambda x: -x[1]):
    print("  U+%04X %r %d" % (ord(c), c, n))
print("PUA(SIP) 种类=%d 总处=%d" % (len(pua2), sum(pua2.values())))
for c, n in sorted(pua2.items(), key=lambda x: -x[1]):
    print("  U+%05X %r %d" % (ord(c), c, n))

for name, pat in [("方框□", r"□"), ("黑方块■", r"■"), ("拉丁字母", r"[A-Za-z]"),
                  ("全角拉丁", r"[\uFF21-\uFF3A\uFF41-\uFF5A]")]:
    hits = re.findall(pat, s)
    print("%s: %d" % (name, len(hits)))

# 裸部首拆字：氵/亻/扌/木/火/金/言/糹 后接常用字且该组合可能缺字
for radical in "氵亻扌木火金言糹讠钅":
    hits = re.findall(radical + r"[\u4e00-\u9fff]", s)
    if hits:
        cnt = collections.Counter(hits)
        print("裸部首 %s: %d 种 %d 处 -> %s" %
              (radical, len(cnt), sum(cnt.values()), cnt.most_common(8)))

# 篇名行是否覆盖所有卷
print("附录字样出现:", s.count("附录"))
