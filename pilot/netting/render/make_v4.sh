#!/bin/sh
# 使い方（pilot/netting で実行）： sh render/make_v4.sh PYTHON
# PYTHON は markdown-it-py と mdit-py-plugins が入った python
set -e
"$1" render/build.py render/reading_v4.html "ネッティング章：書き直した全文" "新しい版=variants/style_v4/chapter.md" "元の版=variants/c/chapter.md"
"$1" - <<'PY'
import re
p='render/reading_v4.html'; s=open(p,encoding='utf-8').read()
s,a=re.subn(r'(<meta name="claude:search" content=")[^"]*','\\1金融リスクの書籍のパイロット章（ネッティングと担保）の全文。書き直した版を通読し、上部のタブで元の版とも比べられる読書用ページ。図5点と比較表を含む。',s)
s,b=re.subn(r'<p>同じ内容を、注の置き方だけ変えた2つの版です。.*?</p>','<p>章の全体を、読みやすく書き直した版です。「元の版」のタブで、書き直す前の原稿も見られます。比べる必要はなく、新しい版だけを読めば十分です。</p>',s)
s,c=re.subn(r'<p class="note">.*?</p>','',s)
assert (a,b,c)==(1,1,1) and '[[FIG' not in s
open(p,'w',encoding='utf-8').write(s)
PY
