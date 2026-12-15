#!/usr/bin/env python3
"""把复盘报告 Markdown 转成简单 HTML（标题、段落、引用、有序/无序列表、表格、加粗），
用于上传 Google Drive 自动转 Google 文档。用法：python3 md_to_html.py 报告.md 输出.html"""
import html, re, sys

def inl(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    return s.replace("\\*", "*")

src = open(sys.argv[1], encoding="utf-8").read().splitlines()
out, i = [], 0
while i < len(src):
    l = src[i]
    if l.startswith("|"):
        rows = []
        while i < len(src) and src[i].startswith("|"):
            if not re.match(r"^\|[-:| ]+\|$", src[i]):
                rows.append([c.strip() for c in src[i].strip("|").split("|")])
            i += 1
        t = '<table border="1" style="border-collapse:collapse">'
        for k, r in enumerate(rows):
            tag = "th" if k == 0 else "td"
            t += "<tr>" + "".join(f"<{tag}>{inl(c)}</{tag}>" for c in r) + "</tr>"
        out.append(t + "</table>")
        continue
    m = re.match(r"^(#{1,3}) (.*)", l)
    if m:
        out.append(f"<h{len(m[1])}>{inl(m[2])}</h{len(m[1])}>")
    elif l.startswith("> "):
        out.append(f"<p><i>{inl(l[2:])}</i></p>")
    elif re.match(r"^\d+\. ", l):
        items = []
        while i < len(src) and re.match(r"^\d+\. ", src[i]):
            items.append(re.sub(r"^\d+\. ", "", src[i])); i += 1
        out.append("<ol>" + "".join(f"<li>{inl(x)}</li>" for x in items) + "</ol>")
        continue
    elif l.startswith("- "):
        items = []
        while i < len(src) and src[i].startswith("- "):
            items.append(src[i][2:]); i += 1
        out.append("<ul>" + "".join(f"<li>{inl(x)}</li>" for x in items) + "</ul>")
        continue
    elif l.strip():
        out.append(f"<p>{inl(l)}</p>")
    i += 1
open(sys.argv[2], "w", encoding="utf-8").write("<html><body>" + "\n".join(out) + "</body></html>")
