"""章の Markdown から、読書用の HTML ページを1枚作る。

使い方：python tools/build_page.py 章のフォルダ "ページの題名" "検索用の短い説明"
  入力：章のフォルダ/chapter.md と 章のフォルダ/figs/*.html
  出力：章のフォルダ/page.html
本文に [[FIG:名前]] とだけ書いた段落は、figs/名前.html に置き換わる。
本文に [[TERM:名前 名前…]] とだけ書いた段落は、terms.md の項目の枠になり、すぐ前の段落の横に置かれる。
必要なもの：markdown-it-py、mdit-py-plugins
"""
import html
import pathlib
import re
import sys

from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    folder, title, desc = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    md = MarkdownIt("commonmark", {"html": False}).enable("table").use(footnote_plugin)
    body = md.render((folder / "chapter.md").read_text(encoding="utf-8"))
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    body = re.sub(r"<p>\[\[FIG:([\w-]+)\]\]</p>",
                  lambda m: (folder / "figs" / f"{m.group(1)}.html").read_text(encoding="utf-8"), body)
    if "[[FIG" in body:
        sys.exit("置き換わらない [[FIG:…]] が残っている。独立した段落になっているか確かめる")
    body = add_terms(body, folder, md)
    body, nav = decorate(body)
    text = (folder / "chapter.md").read_text(encoding="utf-8").split("\n## 演習")[0]
    chars = len(re.sub(r"[\s|#*>\-]|\[\[(FIG|TERM):[\w -]+\]\]", "", text))
    tpl = pathlib.Path(__file__).with_name("page_template.html").read_text(encoding="utf-8")
    values = {"TITLE": html.escape(title), "DESC": html.escape(desc), "BODY": body, "NAV": nav,
              "META": f"本文 約{round(chars, -3):,}字・読む時間の目安 約{round(chars / 500, -1):.0f}分"}
    page = re.sub(r"\{\{(TITLE|DESC|BODY|NAV|META)\}\}", lambda m: values[m.group(1)], tpl)
    out = folder / "page.html"
    out.write_text(page, encoding="utf-8")
    print("作成:", out, len(page), "文字")


def add_terms(body, folder, md):
    """[[TERM:…]] の段落を、すぐ前の段落と組にして、横（狭い画面では下）に用語の枠を置く。"""
    if "[[TERM" not in body:
        return body
    terms = {}
    for block in re.split(r"^## ", (folder / "terms.md").read_text(encoding="utf-8"), flags=re.M)[1:]:
        name, rest = block.split("\n", 1)
        head = re.search(r"^見出し：(.+)$", rest, re.M).group(1).strip()
        text = rest.split("\n\n", 1)[1]
        terms[name.strip()] = (head, md.render(text))

    def box(m):
        items = "".join(f'<details class="term" open><summary>{terms[n][0]}</summary><div class="tb">{terms[n][1]}</div></details>'
                        for n in m.group(2).split())
        return f'<div class="tw">{m.group(1)}<div class="terms">{items}</div></div>'

    body = re.sub(r"(<p>(?:(?!<p>).)*?</p>)\s*<p>\[\[TERM:([\w ]+)\]\]</p>", box, body, flags=re.S)
    if "[[TERM" in body:
        sys.exit("置き換わらない [[TERM:…]] が残っている。すぐ前が段落か確かめる")
    return body


def decorate(body):
    """見た目のための印を付ける。文字は変えない。"""
    links = []

    def h2(m):  # 目次用の id と、見出しの番号
        i, text = len(links) + 1, m.group(1)
        num = re.match(r"(\d+)\.\s*(.*)", text, re.S)
        inner = f'<span class="no">{num.group(1)}</span>{num.group(2)}' if num else text
        links.append(f'<a href="#s{i}">{inner}</a>')
        return f'<h2 id="s{i}">{inner}</h2>'

    body = re.sub(r"<h2>(.*?)</h2>", h2, body, flags=re.S)

    def steps(m):  # 「A → B → C」だけの引用は、順番の図にする
        parts = [s.strip() for s in m.group(1).split("→")]
        if len(parts) < 3:
            return m.group(0)
        return '<ol class="steps">' + "".join(f"<li>{s}</li>" for s in parts) + "</ol>"

    body = re.sub(r"<blockquote>\s*<p>([^<]*)</p>\s*</blockquote>", steps, body)

    def table(m):  # 4列以上で文が中心の表は、スマホでは行ごとの縦並びにする。数字を比べる表は、表のまま残す
        cols = len(re.findall(r"<th[ >]", m.group(0).split("</tr>")[0]))
        cells = re.findall(r"<td>(.*?)</td>", m.group(0), re.S)
        nums = sum(bool(re.fullmatch(r"[+\-−]?[\d,.]+%?", c.strip())) for c in cells)
        stack = cols >= 4 and nums * 2 < len(cells)
        return m.group(0).replace("<table>", '<table class="stack">') if stack else m.group(0)

    body = re.sub(r"<table>.*?</table>", table, body, flags=re.S)
    body = body.replace("<p>原典を読むなら", '<p class="src">原典を読むなら')
    return body, "".join(links)


main()
