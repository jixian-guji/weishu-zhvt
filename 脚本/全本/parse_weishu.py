# -*- coding: utf-8 -*-
r"""《魏书》底本解析器（北齐·魏收，130 卷，无独立附录）

底本结构：
  卷首目录 L5..L134「卷一 帝纪第一」共 130 行，末 L135「附录」（底本空列）
  正文篇名行 130 条，形如「帝纪第一 序纪」「列传外戚第七十一上 高肇…」
              「灵征八上 志第十七」；与目录严格一一对应
  正文段     2 个全角空格缩进，含句读标点
  文末 L11544 汇总行、L11545 广告行 —— 排除
"""
import re
import json
import os

W = os.path.dirname(os.path.abspath(__file__))
os.chdir(W)
SRC = "魏书_底本.txt"

RE_TOC = re.compile(r"^(卷[一二三四五六七八九十百之上下中]+)\s+(.+?)\s*$")
RE_HEAD = re.compile(r"^(帝纪|列传|志|灵征)(.*?)[ 　]+(.+?)\s*$")
RE_HEAD2 = re.compile(r"^(帝纪|列传|志|灵征)(.*?)\s*$")


def is_name_list(l):
    """名单行：起首全角空格、无句读、含全角空格分隔的人名。"""
    lead = len(l) - len(l.lstrip("\u3000"))
    return (lead >= 2 and "\u3000" in l
            and not re.search(r"[，。、；：？！]", l)
            and len(l.strip()) <= 120)


def parse():
    lines = open(SRC, encoding="utf-8-sig").read().splitlines()

    # ① 卷首目录 130 行
    toc = []
    for l in lines[:140]:
        m = RE_TOC.match(l.strip())
        if m:
            toc.append((m.group(1), m.group(2)))
    assert len(toc) == 130, "目录行数 %d ≠ 130" % len(toc)

    # ② 正文篇名行 130 条（排除末尾汇总行：长度 > 120）
    marks = []
    for i, l in enumerate(lines):
        if i < 140 or len(l.strip()) > 120:
            continue
        t = l.strip()
        m = RE_HEAD.match(t)
        if m:
            marks.append((i, m.group(1) + m.group(2), m.group(3)))
            continue
        m2 = RE_HEAD2.match(t)
        if m2:
            marks.append((i, m2.group(1) + m2.group(2), ""))
    assert len(marks) == 130, "正文篇名行数 %d ≠ 130" % len(marks)
    assert len(marks) == len(toc)

    # ③ 逐卷切分
    vols = []
    for k, (li, buord, pname) in enumerate(marks):
        end = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
        paras = [l.strip() for l in lines[li + 1:end]
                 if l.strip() and not is_name_list(l)
                 and "emgog.com" not in l
                 and len(l.strip()) <= 1500]
        juanstr, title = toc[k]
        # 空篇名卷：以部类序号为 short；否则去全角空格取首名，最长 7 字
        short = re.split(r"[\u3000（）○◎，、]", pname.lstrip("\u3000"), 1)[0].strip() \
            if pname else buord
        if not short:
            short = buord
        if len(short) > 7:
            short = short[:7]
        vols.append({
            "no": k + 1, "bu": buord, "ord": buord,
            "title": buord, "head": buord + "　" + pname,
            "short": short, "juanstr": juanstr, "paras": paras,
        })
    patch_garbled(vols)
    return vols


# ===== 底本整段乱码校补（编码损坏，非底本笔误）=====
# 卷「列传第四十二 尉元」奏表后半自「路亦」以下，底本 GBK 字节流错映射成
# PUA+生僻字整段乱码（60 处 PUA）。据校本校补：
#   维基文库《魏书/卷50 尉元传》 https://zh.wikisource.org/zh-hans/魏書/卷50
#   汉典古籍《全后魏文·卷27》 https://gj.zdic.net/jibu/1232/35367.html
#   钦定古今图书集成·戎政典·第138卷（三源文字一致）
# 底本原貌保留于 魏书_底本.txt，校补仅作用于解析产物，并于校勘表留痕。
GARBLED_ANCHOR = "路亦S上纶"
GARBLED_FIX = (
    "由下邳入沂水，经东安。即为贼用师之要。今若先定下邳，平宿豫，镇淮阳，"
    "戍东安，则青冀诸镇可不攻而克。若四处不服，青冀虽拔，百姓狼顾，犹怀侥幸之心。"
    "臣愚以为宜释青冀之师，先定东南之地，断刘彧北顾之意，绝愚民南望之心。"
    "夏水虽盛，无津途可因；冬路虽通，无高城可固。如此，则淮北自举，暂劳永逸。"
    "今虽向热，犹可行师，兵尚神速，久则生变。若天雨既降，或因水通，运粮益众，"
    "规为进取。恐近淮民庶，翻然改图，青冀二州，卒未可拔。臣辄与僚佐共议，"
    "咸谓可然。若隐而不陈，惧有损败之责；陈而无验，恐成诬罔之罪。"
    "惟天鉴悬量，照臣愚款。"
)


def patch_garbled(vols):
    n = 0
    for v in vols:
        for i, p in enumerate(v["paras"]):
            j = p.find(GARBLED_ANCHOR)
            if j >= 0:
                v["paras"][i] = p[:j + len("路亦")] + GARBLED_FIX
                n += 1
    if n:
        print("乱码校补 %d 段" % n)
    return n


if __name__ == "__main__":
    vols = parse()
    from collections import Counter
    print("卷数", len(vols), "| 首卷", vols[0]["juanstr"], "| 末卷", vols[-1]["juanstr"])
    bad = [v for v in vols if not v["paras"]]
    print("正文为空", len(bad), [v["no"] for v in bad[:10]])
    han = sum(len(re.findall(r"[\u4e00-\u9fff]", "".join(v["paras"]))) for v in vols)
    print("正文汉字", han)
    for no in (1, 14, 15, 50, 110, 111, 130):
        v = next(x for x in vols if x["no"] == no)
        print("  卷%-3d %-10s 篇题=%-24s 段数=%4d 汉字=%7d"
              % (no, v["juanstr"], v["head"][:22], len(v["paras"]),
                 len(re.findall(r"[\u4e00-\u9fff]", "".join(v["paras"])))))
    # 分册试算：六册按字数平衡
    for lo, hi in [(1, 14), (15, 45), (46, 80), (81, 110), (111, 120), (121, 130)]:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", "".join(v["paras"])))
                for v in vols if lo <= v["no"] <= hi)
        print("册卷%3d-%3d 汉字 %7d" % (lo, hi, n))
    L = sorted([(len(v["head"]), v["no"], v["head"][:30]) for v in vols], reverse=True)
    print("最长篇题 top5", L[:5])
    json.dump(vols, open("vols.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已写 vols.json")
