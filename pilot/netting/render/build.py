"""Render chapter Markdown files into one self-contained HTML reading page.

Usage: python build.py OUT.html TITLE label1=path1.md [label2=path2.md ...]
Requires: markdown-it-py, mdit-py-plugins
"""
import sys, html, re, pathlib
from markdown_it import MarkdownIt
from mdit_py_plugins.footnote import footnote_plugin

def render(md_text, prefix):
    md = MarkdownIt("commonmark", {"html": False}).enable("table").use(footnote_plugin)
    out = md.render(md_text)
    # make footnote ids unique per version
    out = re.sub(r'(id|href)="(#?)(fn|fnref)(\d+(?::\d+)?)"', lambda m: f'{m.group(1)}="{m.group(2)}{prefix}-{m.group(3)}{m.group(4)}"', out)
    out = out.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    figdir = pathlib.Path(__file__).with_name("figs")
    out = re.sub(r"<p>\[\[FIG:([\w-]+)\]\]</p>", lambda m: (figdir / f"{m.group(1)}.html").read_text(), out)
    return out

def main():
    out_path, title, *pairs = sys.argv[1:]
    versions = []
    for i, p in enumerate(pairs):
        label, path = p.split("=", 1)
        versions.append((f"v{i}", label, render(pathlib.Path(path).read_text(), f"v{i}")))
    tabs = "".join(f'<a href="#{vid}" data-v="{vid}">{html.escape(label)}</a>' for vid, label, _ in versions)
    bodies = "".join(f'<article id="{vid}" class="ver" hidden>{body}</article>' for vid, _, body in versions)
    tpl = pathlib.Path(__file__).with_name("template.html").read_text()
    page = tpl.replace("{{TITLE}}", html.escape(title)).replace("{{TABS}}", tabs).replace("{{BODIES}}", bodies)
    pathlib.Path(out_path).write_text(page)
    print("wrote", out_path, len(page), "bytes")

main()
