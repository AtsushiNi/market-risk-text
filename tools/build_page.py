"""章の Markdown から、読書用の HTML ページを1枚作る。

使い方：python tools/build_page.py 章のフォルダ "ページの題名" "検索用の短い説明"
  入力：章のフォルダ/chapter.md と 章のフォルダ/figs/*.html
  出力：章のフォルダ/page.html
本文に [[FIG:名前]] とだけ書いた段落は、figs/名前.html に置き換わる。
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
    tpl = pathlib.Path(__file__).with_name("page_template.html").read_text(encoding="utf-8")
    values = {"TITLE": html.escape(title), "DESC": html.escape(desc), "BODY": body}
    page = re.sub(r"\{\{(TITLE|DESC|BODY)\}\}", lambda m: values[m.group(1)], tpl)
    out = folder / "page.html"
    out.write_text(page, encoding="utf-8")
    print("作成:", out, len(page), "文字")


main()
