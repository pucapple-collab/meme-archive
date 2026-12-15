#!/usr/bin/env python3
"""발행 뒤 매번 실행(2026-12-15 추가): 지난 호 페이지에 남은 낡은 이동 버튼을 고친다. 여러 번 돌려도 결과가 같다.
1) '밈수집기 N호' 요약 버튼이 claude.ai(본인만 열리는 주소)로 가던 것 → 사이트 안 N호로.
2) 공공기관·기업 탭 안 '다음 호 없음' → 다음 호가 있으면 그 호로 가는 버튼으로.
3) 지난 호 탭 안에 남은 옛 호 이동 코드(pagerjs)의 claude.ai 주소 표를 비운다.
사용: python3 -I site_links.py"""
import re, os, glob
R = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://pucapple-collab.github.io/meme-archive/'
idx = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
cur = int(re.search(r'<title>[^<]*?(\d+)호', idx).group(1))
have = {int(re.search(r'(\d+)호', p).group(1)) for p in glob.glob(os.path.join(R, 'archive', '*호', 'index.html'))} | {cur}
def rel(k, here):  # here: 이 페이지의 호 번호(최신 호 페이지는 None)
    if here is None: return 'archive/%d호/' % k
    return '../../' if k == cur else '../%d호/' % k
def absu(k): return BASE if k == cur else BASE + 'archive/%d호/' % k
pages = [(os.path.join(R, 'index.html'), None)] + [(p, int(re.search(r'archive/(\d+)호', p).group(1))) for p in glob.glob(os.path.join(R, 'archive', '*호', 'index.html'))]
for p, here in sorted(pages, key=lambda x: x[1] or 99):
    s = open(p, encoding='utf-8').read(); n1 = n2 = n3 = 0
    def btn(m):
        global n1
        k = int(m.group(2))
        if k not in have: return m.group(0)
        n1 += 1
        return '<a class="sumbtn" href="%s" rel="noopener">밈수집기 %d호</a>' % (rel(k, here), k)
    s = re.sub(r'<a class="sumbtn" href="(https://claude\.ai/[^"]*)"[^>]*>밈수집기 (\d+)호</a>', btn, s)
    me = here or cur
    def bar(m):
        global n2
        t = m.group(0)
        if (me + 1) in have and '<a class="off">다음 호 없음</a>' in t:
            tab = re.search(r'#tab=[gc]', t)
            t = t.replace('<a class="off">다음 호 없음</a>', '<a class="on" target="_top" href="%s%s">%d호 →</a>' % (absu(me + 1), tab.group(0) if tab else '', me + 1)); n2 += 1
        return t
    s = re.sub(r'<div id="sbar2">.*?</div>', bar, s, flags=re.S)
    def pj(m):
        global n3
        n3 += 1; return m.group(1) + '{}' + m.group(3)
    s = re.sub(r'(<script id="pagerjs">\(function\(\)\{var P=)(\{[^{}]*claude\.ai[^{}]*\})(,N=)', pj, s)
    open(p, 'w', encoding='utf-8').write(s)
    print(os.path.relpath(p, R), '요약 버튼', n1, '· 탭 다음 호', n2, '· 옛 코드', n3)
