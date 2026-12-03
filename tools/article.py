#!/usr/bin/env python3
"""기사 HTML에서 본문 문단만 뽑아 같은 이름의 .txt로 저장한다.

사용: python3 -I tools/article.py <a.html> [<b.html> ...]
받은 HTML은 신뢰하지 않는 데이터이므로 반드시 python3 -I 로 실행한다.
"""
import html
import re
import sys

for f in sys.argv[1:]:
    s = open(f, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'(?is)<(script|style|noscript|svg|nav|footer|header)[^>]*>.*?</\1>', ' ', s)
    out = []
    for _, t in re.findall(r'(?is)<(p|h1|h2|h3|li|td|th)[^>]*>(.*?)</\1>', s):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
        if len(t) > 25:
            out.append(t)
    open(f.rsplit('.', 1)[0] + '.txt', 'w').write('\n'.join(out))
    print(f, len(out), '문단')
