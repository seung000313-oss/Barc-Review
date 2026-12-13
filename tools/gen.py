#!/usr/bin/env python3
"""라운드 데이터(JSON)로 리뷰 쪽 HTML을 만든다.

사용: python3 tools/gen.py j12            → j12/data.json을 읽어 j12/01.html~ 생성
데이터 형식은 Prompt/S3_전체제작.md의 '데이터 파일' 절과 j12/data.json을 참고한다.
"""
import html as H
import json
import os
import sys

FONT = 'https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Black+Han+Sans&family=Orbitron:wght@500;700;900&display=swap'
CY, MG, YL, TX, SUB, BG = '#2BE4FF', '#FF2E63', '#FFD60A', '#E8EDF7', '#8B94B2', '#0A0D1C'
CIRC = '①②③④⑤⑥'


def esc(s):
    return s if s is None else str(s)


def head(title, extra=''):
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link href="{FONT}" rel="stylesheet">
<link rel="stylesheet" href="../pages/base.css">
<style>
.ev td{{padding:3px 8px 3px 0}}
.ev td:first-child{{font-weight:700;font-size:12px;font-variant-numeric:tabular-nums;padding-top:4px;white-space:nowrap}}
.ev tr.gl td:first-child{{color:var(--mg)}}
.ev tr.op td:first-child{{color:var(--yl)}}
.kpi{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:24px;row-gap:12px}}
.kpi>div{{display:flex;flex-direction:column;gap:5px}}
.kpi .l{{font-size:12px;color:var(--sub)}}
.kpi .v{{font-weight:700;font-size:20px;font-variant-numeric:tabular-nums}}
.kpi .v small{{font-weight:500;color:var(--sub);font-size:14px;margin-left:4px}}
.kpi .bar{{display:flex;height:4px}}
.kpi .bar i{{display:block;background:var(--cy)}}
.kpi .bar u{{display:block;background:var(--line)}}
.pl td{{padding:6px 8px 6px 0}}
.pl td:nth-child(3){{font-size:12px;font-variant-numeric:tabular-nums;white-space:nowrap}}
.pl td:nth-child(4){{white-space:nowrap}}
.pl td:last-child,.pl th:last-child{{text-align:right;padding-right:0}}
.pl td:last-child{{font-weight:700;font-size:15px;font-variant-numeric:tabular-nums;color:var(--cy)}}
.pl tr.sub td:first-child{{color:var(--sub)}}
.pl tr.top td:nth-child(4),.pl tr.top td:last-child{{color:var(--mg);font-weight:700}}
.pl tr.sep td{{border-top:1.5px solid var(--cy)}}
.flow{{display:grid;grid-template-columns:64px repeat(3,minmax(0,1fr));column-gap:16px;row-gap:7px;align-items:stretch;font-size:12px;line-height:1.35}}
.flow .lb{{display:flex;align-items:center;font-weight:700;font-size:13px;border-top:1px solid var(--cy);padding-top:2px}}
.flow .bx{{position:relative;border:1px solid #E8EDF7;padding:5px 8px;display:flex;align-items:center}}
.flow .bx:not(.end)::after{{content:'';position:absolute;right:-14px;top:50%;width:11px;border-top:1px solid var(--cy)}}
.flow .bx:not(.end)::before{{content:'';position:absolute;right:-15px;top:calc(50% - 3px);border-left:5px solid var(--cy);border-top:3.5px solid transparent;border-bottom:3.5px solid transparent}}
.flow .miss{{border:1px dashed var(--sub);color:var(--sub)}}
.flow .gl{{background:#FF2E63;border-color:#FF2E63;color:#0A0D1C;font-weight:700}}
.flow .og{{background:#FFD60A;border-color:#FFD60A;color:#0A0D1C;font-weight:700}}
.flow .hd2{{grid-column:1/-1;font-size:12px;font-weight:700;margin-top:4px}}
.src{{margin:0;padding:0;list-style:none;font-size:12px;line-height:1.5}}
.src li{{display:grid;grid-template-columns:24px 1fr;padding:9px 0;border-bottom:1px solid var(--line)}}
.src li>span:first-child{{color:var(--cy);font-weight:700}}
.src b{{font-weight:700;font-size:13px}}
.src em{{font-style:normal;color:var(--sub)}}
.src a{{display:block;color:var(--sub);word-break:break-all;font-size:11.5px}}
{extra}
</style>
</head>
<body>
'''


TAIL = '</div>\n</body>\n</html>\n'


def hd(no, sec, match):
    return f'  <div class="hd"><span><b>{no:02d}</b>{sec}</span><span>{match}</span></div>\n'


def jv(text, label='자비스 해석', style=''):
    return f'  <div class="jv"{style}>\n    <span>{label}</span>\n    <span>{text}</span>\n  </div>\n'


def ul(items):
    return '  <ul class="ul">\n' + ''.join(f'    <li>{i}</li>\n' for i in items) + '  </ul>\n'


def dl(items, small=False):
    st = ' style="font-size: 13px; line-height: 1.6"' if small else ''
    return f'  <dl class="dl"{st}>\n' + ''.join(f'    <dt>{a}</dt><dd>{b}</dd>\n' for a, b in items) + '  </dl>\n'


# ---------------------------------------------------------------- 피치 그래픽
PITCH = {
    'full': ('16 50 728 404', 560, 311),
    'R': ('440 110 304 290', 360, 343),
    'L': ('16 120 304 270', 372, 330),
}


def pitch_lines(view):
    g = [f'<g fill="none" stroke="#3A4670" stroke-width="1.5">', '<rect x="24" y="64" width="712" height="380"/>']
    if view == 'full':
        g += ['<line x1="380" y1="64" x2="380" y2="444"/>', '<circle cx="380" cy="254" r="48"/>',
              '<rect x="24" y="141" width="112" height="226"/>', '<rect x="624" y="141" width="112" height="226"/>',
              '<rect x="24" y="211" width="38" height="86"/>', '<rect x="698" y="211" width="38" height="86"/>']
    elif view == 'R':
        g += ['<line x1="380" y1="64" x2="380" y2="444"/>', '<circle cx="380" cy="254" r="48"/>',
              '<rect x="624" y="141" width="112" height="226"/>', '<rect x="698" y="211" width="38" height="86"/>',
              '<circle cx="661" cy="254" r="2" fill="#3A4670"/>']
    else:
        g += ['<rect x="24" y="141" width="112" height="226"/>', '<rect x="24" y="211" width="38" height="86"/>',
              '<circle cx="99" cy="254" r="2" fill="#3A4670"/>']
    g.append('</g>')
    if view == 'R':
        g.append('<line x1="736" y1="230" x2="736" y2="278" stroke="#E8EDF7" stroke-width="4"/>')
    elif view == 'L':
        g.append('<line x1="24" y1="230" x2="24" y2="278" stroke="#E8EDF7" stroke-width="4"/>')
    return '\n        '.join(g)


def color(team):
    return {'fcb': CY, 'hl': MG, 'opp': YL, 'gray': SUB}.get(team, CY)


def svg_fig(f):
    view = f.get('view', 'R')
    vb, w, h = PITCH[view]
    w, h = f.get('w', w), f.get('h', h)
    defs = ''.join(
        f'<marker id="a{k}{t}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="{s}" markerHeight="{s}" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
        for t, c in (('c', CY), ('m', MG), ('y', YL), ('g', SUB)) for k, s in (('n', 6), ('s', 4)))
    out = [f'<svg viewBox="{vb}" width="{w}" height="{h}" style="flex: none" role="img" aria-label="{H.escape(f.get("cap", ""))}">',
           f'<defs>{defs}</defs>', pitch_lines(view)]
    if view == 'full':
        out.append(f'<line x1="640" y1="56" x2="730" y2="56" stroke="{SUB}" stroke-width="1.2" marker-end="url(#ang)"/>'
                   f'<text x="632" y="61" font-size="14" fill="{SUB}" text-anchor="end">{f.get("dir", "바르사 공격 방향")}</text>')
    for ln in f.get('lines', []):
        c = color(ln.get('team', 'fcb'))
        tid = {'#2BE4FF': 'c', '#FF2E63': 'm', '#FFD60A': 'y', '#8B94B2': 'g'}[c]
        kind = ln.get('kind', 'pass')
        attr = {'pass': 'stroke-width="2.5"', 'long': 'stroke-width="2" stroke-dasharray="7 5"',
                'run': 'stroke-width="2.5" stroke-dasharray="1 5" stroke-linecap="round"',
                'shot': 'stroke-width="4.5"'}[kind]
        mk = f'url(#a{"s" if kind == "shot" else "n"}{tid})'
        if 'path' in ln:
            out.append(f'<path d="{ln["path"]}" stroke="{c}" fill="none" {attr} marker-end="{mk}"/>')
        else:
            x1, y1, x2, y2 = ln['pts']
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" fill="none" {attr} marker-end="{mk}"/>')
    for tx in f.get('texts', []):
        out.append(f'<text x="{tx[1]}" y="{tx[2]}" font-size="{tx[3] if len(tx) > 3 else 12}" fill="{tx[4] if len(tx) > 4 else CY}" text-anchor="{tx[5] if len(tx) > 5 else "middle"}">{tx[0]}</text>')
    fs = f.get('fs', 15 if view == 'full' else 13)
    g = [f'<g font-size="{fs}" text-anchor="middle" fill="{TX}">']
    for p in f.get('players', []):
        n, x, y = p['n'], p['x'], p['y']
        t = p.get('team', 'fcb')
        r = 12 if view == 'full' else 11
        if t == 'opp':
            g.append(f'<circle cx="{x}" cy="{y}" r="{r - 1}" fill="{BG}" stroke="{YL}" stroke-width="3"/>')
        else:
            g.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color(t)}"/>')
        if n:
            lx, ly = p.get('lx', x), p.get('ly', y + (30 if view == 'full' else 28))
            anc = p.get('anchor', 'middle')
            sty = f' fill="{MG}" font-weight="700"' if t == 'hl' else ''
            g.append(f'<text x="{lx}" y="{ly}" text-anchor="{anc}"{sty}>{n}</text>')
    g.append('</g>')
    out += g
    if f.get('ball'):
        bx, by = f['ball']
        out.append(f'<circle cx="{bx}" cy="{by}" r="5" fill="{TX}"/>')
    for x in f.get('cross', []):
        out.append(f'<text x="{x[0]}" y="{x[1]}" font-size="17" font-weight="700" fill="{YL}" text-anchor="middle">✕</text>')
    nc = color(f.get('numteam', 'hl'))
    for i, (x, y) in enumerate(f.get('nums', [])):
        out.append(f'<text x="{x}" y="{y}" font-size="15" font-weight="700" fill="{nc}" text-anchor="middle">{CIRC[i]}</text>')
    out.append('</svg>')
    return '\n        '.join(out)


def legend(kinds):
    rows = {
        'pass': (f'<line x1="0" y1="4" x2="34" y2="4" stroke="{CY}" stroke-width="2"/>', '패스'),
        'opass': (f'<line x1="0" y1="4" x2="34" y2="4" stroke="{YL}" stroke-width="2"/>', '상대 패스'),
        'long': (f'<line x1="0" y1="4" x2="34" y2="4" stroke="{CY}" stroke-width="2" stroke-dasharray="7 5"/>', '롱패스·이동'),
        'run': (f'<line x1="1" y1="4" x2="34" y2="4" stroke="{MG}" stroke-width="2.5" stroke-dasharray="1 5" stroke-linecap="round"/>', '드리블·침투'),
        'orun': (f'<line x1="1" y1="4" x2="34" y2="4" stroke="{YL}" stroke-width="2.5" stroke-dasharray="1 5" stroke-linecap="round"/>', '상대 침투'),
        'shot': (f'<line x1="0" y1="4" x2="34" y2="4" stroke="{MG}" stroke-width="4.5"/>', '슈팅'),
        'oshot': (f'<line x1="0" y1="4" x2="34" y2="4" stroke="{YL}" stroke-width="4.5"/>', '상대 슈팅'),
    }
    s = '        <div style="display: grid; grid-template-columns: 34px 1fr; row-gap: 6px; column-gap: 8px; font-size: 12px; color: var(--sub); align-items: center">\n'
    for k in kinds:
        a, b = rows[k]
        s += f'          <svg width="34" height="8">{a}</svg><span>{b}</span>\n'
    return s + '        </div>\n'


def fig_block(f):
    steps = ''.join(f'<li><span>{CIRC[i]}</span><span>{t}</span></li>' for i, t in enumerate(f.get('steps', [])))
    side = f'        <ol class="ol" style="font-size: 13px; line-height: 1.5">{steps}</ol>\n' if steps else ''
    if f.get('legend'):
        side += legend(f['legend'])
    if f.get('legend_items'):
        side += '        <div style="display: flex; flex-direction: column; gap: 9px; font-size: 12px; color: var(--sub)">\n'
        for kind, label in f['legend_items']:
            ic = {'fcb': f'<circle cx="6" cy="6" r="5.5" fill="{CY}"/>', 'hl': f'<circle cx="6" cy="6" r="5.5" fill="{MG}"/>',
                  'opp': f'<circle cx="6" cy="6" r="4.5" fill="none" stroke="{YL}" stroke-width="2"/>',
                  'long': f'<line x1="0" y1="6" x2="12" y2="6" stroke="{CY}" stroke-width="2" stroke-dasharray="4 3"/>',
                  'mlong': f'<line x1="0" y1="6" x2="12" y2="6" stroke="{MG}" stroke-width="2" stroke-dasharray="4 3"/>'}[kind]
            side += f'          <span style="display: flex; gap: 6px; line-height: 1.4"><svg width="12" height="12" style="flex: none; margin-top: 2px">{ic}</svg>{label}</span>\n'
        side += '        </div>\n'
    if f.get('extra'):
        side += f'        <p class="b" style="font-size: 13px; line-height: 1.55">{f["extra"]}</p>\n'
    side += f'        <p class="n">{f.get("note", "위치는 보도를 바탕으로 한 개략도다.")}</p>\n'
    align = 'flex-end' if f.get('view') == 'full' else 'flex-start'
    return f'''  <figure class="fig">
    <figcaption>그래픽 {f["no"]} · {f["cap"]}</figcaption>
    <div style="display: flex; gap: 18px; align-items: {align}">
      {svg_fig(f)}
      <div style="display: flex; flex-direction: column; gap: 12px; padding-top: 4px">
{side}      </div>
    </div>
  </figure>
'''


def flow_block(f):
    s = f'  <figure class="fig">\n    <figcaption>그래픽 {f["no"]} · {f["cap"]}</figcaption>\n    <div class="flow" style="margin-top: 2px">\n'
    for g in f['groups']:
        if g.get('title'):
            s += f'      <div class="hd2" style="color: var(--{g.get("color", "cy")})">{g["title"]}</div>\n'
        for r in g['rows']:
            lb, b1, b2, end, cls = r
            s += f'      <div class="lb">{lb}</div><div class="bx">{b1}</div><div class="bx">{b2}</div><div class="bx end {cls}">{end}</div>\n'
    s += '    </div>\n'
    if f.get('note'):
        s += f'    <p class="n">{f["note"]}</p>\n'
    return s + '  </figure>\n'


def block(b):
    t = b['type']
    if t == 'h':
        mt = b.get('mt', 4)
        return f'  <h3 class="s" style="margin-top: {mt}px"><small>{b["tag"]}</small>{b["title"]}</h3>\n'
    if t == 'ul':
        return ul(b['items'])
    if t == 'dl':
        return dl(b['items'])
    if t == 'p':
        return f'  <p class="b" style="max-width: 650px">{b["text"]}</p>\n'
    if t == 'fig':
        return fig_block(b)
    if t == 'flow':
        return flow_block(b)
    if t == 'jarvis':
        return jv(b['text'])
    raise ValueError(t)


# ---------------------------------------------------------------- 쪽
def cover(d, no):
    c = d['cover']
    hs, as_ = c['home_score'], c['away_score']
    barca_home = c['barca_home']
    def num(v, fcb):
        cls = 'v fcb' if fcb else 'v opp'
        st = ' style="font-family: \'Black Han Sans\', sans-serif; font-weight: 400; font-size: 168px; line-height: .8"' if str(v) == '0' else ''
        return f'<span class="{cls}"{st}>{v}</span>'
    hn = f'<span class="tm" style="color: var(--{"cy" if barca_home else "yl"})">{c["home"]}</span>'
    an = f'<span class="tm" style="color: var(--{"yl" if barca_home else "cy"})">{c["away"]}</span>'
    marks = ''
    for g in c['goals']:
        x = max(0, min(668, round(g['min'] / 90 * 682 - 7)))
        if g['team'] == 'fcb':
            marks += f'      <div class="g f" style="left: {x}px"></div>'
        else:
            marks += f'      <div class="g v" style="left: {x + 2}px"></div>'
        top = g.get('top', 0)
        col = '' if g['team'] == 'fcb' else '; color: var(--yl)'
        marks += f'<span class="m" style="left: {max(0, x - 6 + g.get("dx", 0))}px; top: {top}px{col}">{g["label"]}</span>\n'
    legend_txt = '마젠타는 바르셀로나 득점' + (f', 노랑 테두리는 {c["opp_short"]} 득점' if any(g['team'] != 'fcb' for g in c['goals']) else '')
    if not c['goals']:
        legend_txt = '득점 없음'
    style = '''.ghost{position:absolute;right:-18px;top:118px;font-family:'Orbitron',sans-serif;font-weight:900;font-size:250px;line-height:1;color:transparent;-webkit-text-stroke:1.2px rgba(43,228,255,.16);letter-spacing:-.02em;pointer-events:none}
.tag{display:inline-block;font-size:12px;font-weight:700;color:var(--bg);background:var(--mg);padding:3px 12px 3px 8px;clip-path:polygon(0 0,100% 0,calc(100% - 8px) 100%,0 100%);letter-spacing:.06em}
.score{display:grid;grid-template-columns:auto auto auto;align-items:end;column-gap:26px;justify-content:start}
.score .tm{font-size:15px;font-weight:700;letter-spacing:.04em;margin-bottom:6px}
.score .v{font-family:'Orbitron',sans-serif;font-weight:900;font-size:150px;line-height:.9}
.score .bar{font-family:'Orbitron',sans-serif;font-weight:500;font-size:70px;line-height:1.3;color:var(--sub)}
.v.fcb{color:var(--cy);text-shadow:0 0 18px rgba(43,228,255,.55),0 0 2px rgba(43,228,255,.9)}
.v.opp{color:transparent;-webkit-text-stroke:3px var(--yl)}
.tl{position:relative;height:70px;width:682px}
.tl .ax{position:absolute;left:0;top:32px;width:682px;height:2px;background:linear-gradient(90deg,var(--line),var(--cy))}
.tl .lb{position:absolute;top:42px;font-family:'Orbitron',sans-serif;font-size:11px;color:var(--sub)}
.tl .g{position:absolute;top:26px;width:14px;height:14px;transform:rotate(45deg)}
.tl .g.f{background:var(--mg);box-shadow:0 0 10px rgba(255,46,99,.8)}
.tl .g.v{border:2px solid var(--yl);width:10px;height:10px;top:27px;background:var(--bg)}
.tl .m{position:absolute;top:0;font-size:12px;font-weight:700;color:var(--mg);font-family:'Orbitron',sans-serif}
.jnote{position:absolute;right:56px;top:78px;font-size:10.5px;color:var(--sub);text-align:right}'''
    info = ''.join(f'      <span style="color: var(--sub)">{a}</span><span>{b}</span>\n' for a, b in c['info'])
    return head(f'J{d["round"]} 리뷰 표지', style) + f'''<div class="page" style="padding: 56px 56px 52px; gap: 0">
  <div class="ghost">J{d["round"]}</div>
  <div class="hd"><span><b>{no:02d}</b>표지</span><span>{c["comp_line"]}</span></div>

  <div style="margin-top: 170px; display: flex; flex-direction: column; gap: 16px; position: relative">
    <span><span class="tag">MATCH REVIEW</span></span>
    <h1 style="margin: 0; font-family: 'Black Han Sans', sans-serif; font-weight: 400; font-size: 54px; line-height: 1.1">바르사 J{d["round"]} 리뷰</h1>
  </div>

  <div class="score" style="margin-top: 40px; position: relative">
    {hn}<span></span>{an}
    {num(hs, barca_home)}<span class="bar">-</span>{num(as_, not barca_home)}
  </div>

  <p style="margin: 40px 0 0; max-width: 480px; font-size: 17px; line-height: 1.7; position: relative; padding-left: 16px; border-left: 2px solid var(--mg)">{c["lead"]}</p>

  <div style="display: flex; flex-direction: column; gap: 8px; margin-top: auto">
    <span style="font-size: 12px; color: var(--cy); font-weight: 700; letter-spacing: .04em">득점 시점(분)</span>
    <div class="tl">
      <div class="ax"></div>
      <div style="position: absolute; left: 340px; top: 26px; width: 1px; height: 14px; background: var(--sub)"></div>
      <span class="lb" style="left: 0">0'</span><span class="lb" style="left: 328px">45'</span><span class="lb" style="left: 656px">90'</span>
{marks}    </div>
    <span style="font-size: 12px; color: var(--sub)">{legend_txt}</span>
  </div>

  <div class="g12" style="margin-top: 44px">
    <div style="grid-column: 6 / span 7; border-top: 1.5px solid var(--cy); padding-top: 14px; display: grid; grid-template-columns: 64px 1fr; row-gap: 8px; font-size: 13px; line-height: 1.5">
{info}    </div>
  </div>
  <span class="jnote">J는 스페인어 Jornada(라운드)의 머리글자다. J{d["round"]}{"는" if d["round"] % 10 in (2, 4, 5, 9) else "은"} LaLiga {d["round"]}라운드를 뜻한다.</span>
''' + TAIL


def summary(d, no):
    s = d['summary']
    rows = ''.join(f'      <tr{(" class=" + chr(34) + r[3] + chr(34)) if len(r) > 3 and r[3] else ""}><td>{r[0]}</td><td>{r[1]}</td><td>{r[2] if len(r) > 2 else ""}</td></tr>\n' for r in s['events'])
    kpi = ''
    for lab, a, b, pa in s['kpi']:
        kpi += f'      <div><span class="l">{lab}</span><span class="v">{a}<small>{b}</small></span><span class="bar"><i style="width:{pa}%"></i><u style="width:{round(100 - pa, 1)}%"></u></span></div>\n'
    return head(f'J{d["round"]} 리뷰 경기 요약') + f'''<div class="page" style="gap: 10px">
{hd(no, "경기 요약", d["match"])}  <h2 class="t">경기 요약</h2>
  <p class="b" style="max-width: 660px">{s["intro"]}</p>

  <table class="tb ev">
    <thead><tr><th style="width: 62px">분</th><th style="width: 396px">이벤트</th><th>의미</th></tr></thead>
    <tbody>
{rows}    </tbody>
  </table>

  <div style="display: flex; flex-direction: column; gap: 10px; margin-top: 2px">
    <div style="display: flex; justify-content: space-between; align-items: baseline">
      <span style="font-size: 14px; font-weight: 700">주요 지표</span>
      <span style="font-size: 12px; color: var(--sub)">LaLiga 공식 · 왼쪽 바르셀로나, 오른쪽 {s["opp"]}</span>
    </div>
    <div class="kpi">
{kpi}    </div>
    <span class="n">{s["kpi_note"]}</span>
  </div>

  <div class="g12" style="border-top: 1px solid var(--line); padding-top: 12px; font-size: 13px; line-height: 1.6">
    <div style="grid-column: span 6; display: flex; flex-direction: column; gap: 4px">
      <span style="font-weight: 700; color: var(--cy)">바르셀로나 {s["fcb_form"]}</span>
      <span>{s["fcb_xi"]}</span>
    </div>
    <div style="grid-column: 8 / span 5; display: flex; flex-direction: column; gap: 4px; color: #C3CADB">
      <span style="font-weight: 700; color: var(--yl)">{s["opp"]} {s["opp_form"]}</span>
      <span>{s["opp_xi"]}</span>
    </div>
  </div>

{jv("공식 기록과 현지 보도를 교차해 재구성했다. 경기 영상은 쓰지 않았다. 보도에 없는 판단은 '자비스 해석'으로 따로 표시했다.", "자비스 메모")}''' + TAIL


def model(d, no):
    m = d['model']
    f = dict(m['fig'])
    f.setdefault('view', 'full')
    f.setdefault('no', 1)
    pr = ''.join(f'        <li><span>{i + 1}</span><span>{t}</span></li>\n' for i, t in enumerate(m['principles']))
    dh = m['diff_head']
    dr = ''.join(f'          <tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{e}</td></tr>\n' for a, b, c, e in m['diff_rows'])
    return head(f'J{d["round"]} 리뷰 게임모델') + f'''<div class="page">
{hd(no, "게임모델", d["match"])}  <h2 class="t">게임모델</h2>
  <p class="b" style="max-width: 650px">{m["intro"]}</p>

{fig_block(f)}
  <div class="g12" style="margin-top: 4px">
    <div style="grid-column: span 5; display: flex; flex-direction: column; gap: 8px">
      <h3 class="s" style="margin: 0">이번 경기에서 드러난 원칙</h3>
      <ol class="ol" style="font-size: 13px; line-height: 1.55">
{pr}      </ol>
    </div>
    <div style="grid-column: 6 / span 7; display: flex; flex-direction: column; gap: 8px">
      <h3 class="s" style="margin: 0">{m["diff_title"]}</h3>
      <table class="tb">
        <thead><tr><th style="width: 74px">자리</th><th style="width: 100px">{dh[0]}</th><th style="width: 104px">{dh[1]}</th><th>배경</th></tr></thead>
        <tbody>
{dr}        </tbody>
      </table>
    </div>
  </div>

{jv(m["jarvis"])}''' + TAIL


def seq_page(d, no, blocks, first):
    body = ''
    if first:
        body += '  <h2 class="t">시퀀스별 전술 해제</h2>\n'
    body += ''.join(block(b) for b in blocks)
    return head(f'J{d["round"]} 리뷰 시퀀스') + f'<div class="page" style="gap: 10px">\n{hd(no, "시퀀스별 전술 해제", d["match"])}' + body + TAIL


def players(d, no):
    p = d['players']
    tr = ''
    for r in p['rows']:
        n, pos, mins, rec, txt, rt = r[:6]
        cls = r[6] if len(r) > 6 else ''
        c = f' class="{cls}"' if cls else ''
        tr += f'      <tr{c}><td>{n}</td><td>{pos}</td><td>{mins}</td><td>{rec}</td><td>{txt}</td><td>{rt}</td></tr>\n'
    return head(f'J{d["round"]} 리뷰 선수별 역할') + f'''<div class="page">
{hd(no, "선수별 역할과 주요 기능", d["match"])}  <h2 class="t">선수별 역할과 주요 기능</h2>
  <p class="b" style="max-width: 650px">{p["intro"]}</p>

  <table class="tb pl">
    <thead><tr><th style="width: 92px">선수</th><th style="width: 44px">포지션</th><th style="width: 58px">출전(분)</th><th style="width: 72px">공식 기록</th><th>주요 장면</th><th style="width: 34px">평점</th></tr></thead>
    <tbody>
{tr}    </tbody>
  </table>
  <p class="n">{p["note"]}</p>
''' + TAIL


def table(t):
    hd_ = ''.join(f'<th{" style=" + chr(34) + "text-align: right" + chr(34) if i else ""}>{h}</th>' for i, h in enumerate(t['head']))
    rows = ''.join('          <tr>' + ''.join(f'<td{" style=" + chr(34) + "text-align: right" + chr(34) if i else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>\n' for r in t['rows'])
    note = f'      <p class="n">{t["note"]}</p>\n' if t.get('note') else ''
    return f'''      <h3 class="s" style="margin: 0">{t["title"]}</h3>
      <table class="tb">
        <thead><tr>{hd_}</tr></thead>
        <tbody>
{rows}        </tbody>
      </table>
{note}'''


def opp(d, no):
    o = d['opp']
    return head(f'J{d["round"]} 리뷰 상대 팀 평가') + f'''<div class="page" style="gap: 10px">
{hd(no, "상대 팀 평가", d["match"])}  <h2 class="t">{o["title"]}</h2>
  <p class="b" style="max-width: 650px">{o["intro"]}</p>
{dl(o["dl"], True)}
  <div class="g12" style="margin-top: 6px">
    <div style="grid-column: span 6; display: flex; flex-direction: column; gap: 8px">
{table(o["t1"])}    </div>
    <div style="grid-column: 8 / span 5; display: flex; flex-direction: column; gap: 8px">
{table(o["t2"])}    </div>
  </div>

{jv(o["jarvis"])}''' + TAIL


def lessons(d, no):
    l = d['lessons']
    items = ''.join(f'    <li><span>{i + 1}</span><span>{t}</span></li>\n' for i, t in enumerate(l['items']))
    rows = l.get('compare') or auto_compare(d)
    cmp_ = ''.join('      <tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>\n' for r in rows)
    nxt = ''.join(f'      <span style="color: var(--sub)">{a}</span><span{" style=" + chr(34) + "font-weight: 700" + chr(34) if i == 0 else ""}>{b}</span>\n' for i, (a, b) in enumerate(l['next']))
    return head(f'J{d["round"]} 리뷰 시사점') + f'''<div class="page" style="gap: 10px">
{hd(no, "시사점과 다음 경기 과제", d["match"])}  <h2 class="t">시사점과 다음 경기 과제</h2>
  <p class="b" style="max-width: 650px">{l["intro"]}</p>
  <ol class="ol" style="font-size: 13px; line-height: 1.65; gap: 9px">
{items}  </ol>

{jv(l["jarvis"], style=' style="margin-top: 6px"')}
  <h3 class="s" style="margin: 8px 0 0">최근 세 경기 비교</h3>
  <table class="tb">
    <thead><tr><th style="width: 80px">경기</th><th style="width: 132px">결과</th><th style="width: 70px">점유율</th><th style="width: 60px">슈팅</th><th>실점 장면</th><th style="width: 118px">최고 평점</th></tr></thead>
    <tbody>
{cmp_}    </tbody>
  </table>
  <p class="n">{l["compare_note"]}</p>

  <div class="g12" style="margin-top: 10px">
    <div style="grid-column: 6 / span 7; border-top: 1.5px solid var(--cy); padding-top: 10px; display: grid; grid-template-columns: 64px 1fr; row-gap: 6px; font-size: 13px; line-height: 1.5">
{nxt}    </div>
  </div>
''' + TAIL


def auto_compare(d):
    import glob
    rows = []
    for f in glob.glob('j*/data.json'):
        try:
            x = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if x.get('date_sort') and x['date_sort'] <= d['date_sort'] and x.get('compare_row'):
            rows.append((x['date_sort'], x['compare_row']))
    rows.sort()
    return [r for _, r in rows[-3:]]


def sources(d, no):
    s = d['sources']
    li = ''.join(f'    <li><span>{i}</span><span><b>{t}</b> <em>{e}</em><a href="{u}">{u}</a></span></li>\n' for i, (t, e, u) in enumerate(s['items'], 1))
    notes = ''.join(f'  <p class="n"{" style=" + chr(34) + "margin-top: 8px" + chr(34) if i == 0 else ""}>{n}</p>\n' for i, n in enumerate(s['notes']))
    return head(f'J{d["round"]} 리뷰 출처') + f'''<div class="page">
{hd(no, "출처", d["match"])}  <h2 class="t">출처</h2>
  <p class="b" style="max-width: 650px">아래 공식 기록과 현지 보도를 교차해 재구성했다. 경기 영상은 쓰지 않았다.</p>
  <ol class="src" style="border-top: 1.5px solid var(--cy); margin-top: 6px">
{li}  </ol>
{notes}''' + TAIL


def main():
    dirn = sys.argv[1]
    d = json.load(open(os.path.join(dirn, 'data.json'), encoding='utf-8'))
    pages = [cover, summary, model]
    out = [cover(d, 1), summary(d, 2), model(d, 3)]
    no = 4
    for i, blocks in enumerate(d['seq_pages']):
        out.append(seq_page(d, no, blocks, i == 0))
        no += 1
    for fn in (players, opp, lessons, sources):
        out.append(fn(d, no))
        no += 1
    for f in os.listdir(dirn):
        if f.endswith('.html') and f[:2].isdigit():
            os.remove(os.path.join(dirn, f))
    for i, h in enumerate(out, 1):
        open(os.path.join(dirn, f'{i:02d}.html'), 'w', encoding='utf-8').write(h)
    print(dirn, len(out), '쪽 생성')


if __name__ == '__main__':
    main()
