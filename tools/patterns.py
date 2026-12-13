"""전술 그래픽 패턴 모음. 라운드 빌드 스크립트에서 불러 data.json의 fig를 만든다.

from patterns import formation, goal
- formation('4-3-3', names, hl='페르민', extra=[...]) → 전체 피치 배치도 fig
- goal(kind, no, cap, names..., steps, extra, note) → 확대 피치 득점 그래픽 fig
  kind: through(침투 패스) cross(크로스) cutback(컷백) rebound(재차 슈팅) penalty(PK)
        longshot(중거리) counter(역습) owngoal(자책골) header_set(세트피스 헤더)
  against=True 면 바르사 수비 쪽(왼쪽 골문)으로 뒤집고 상대 색으로 그린다.
"""

POS = {
    '4-3-3': [(60, 254), (210, 392), (165, 302), (165, 206), (210, 116), (285, 254), (380, 322), (380, 186), (545, 400), (595, 254), (545, 108)],
    '4-2-3-1': [(60, 254), (210, 392), (165, 302), (165, 206), (210, 116), (300, 298), (300, 210), (545, 400), (440, 254), (545, 108), (600, 254)],
    '4-1-4-1': [(60, 254), (210, 392), (165, 302), (165, 206), (210, 116), (285, 254), (520, 392), (420, 312), (420, 196), (520, 116), (600, 254)],
    '4-4-2': [(60, 254), (210, 392), (165, 302), (165, 206), (210, 116), (360, 392), (330, 300), (330, 208), (360, 116), (560, 300), (560, 208)],
}


def formation(form, names, hl=None, cap='', no=1, note=None, legend=None, arrows=None, opp=None):
    """names: GK부터 포메이션 순서(오른쪽→왼쪽, 뒤→앞)의 11명."""
    pts = POS[form]
    players = []
    for (x, y), n in zip(pts, names):
        players.append({'n': n, 'x': x, 'y': y, 'team': 'hl' if n == hl else 'fcb'})
    for o in opp or []:
        players.append({'n': o[0], 'x': o[1], 'y': o[2], 'team': 'opp'})
    f = {'type': 'fig', 'view': 'full', 'no': no, 'cap': cap, 'players': players, 'lines': arrows or []}
    f['legend_items'] = legend or [('fcb', '바르사 선발')] + ([('hl', f'{hl}')] if hl else [])
    f['note'] = note or '위치는 보도를 바탕으로 한 개략도다.'
    return f


def _mir(p):
    return 760 - p


def goal(kind, no, cap, scorer, helper=None, defender=None, keeper=None, steps=None, extra='', note=None,
         against=False, side='L', finish='C', helper2=None):
    """side: 크로스·침투가 오는 쪽(L=왼쪽 측면=그림 위, R=오른쪽=그림 아래). finish: 골문 위치 L/C/R(골문 기준 위/가운데/아래)."""
    fy = {'L': 238, 'C': 254, 'R': 270}[finish]
    top = side == 'L'
    sy = (lambda y: y) if top else (lambda y: 508 - y)
    P, L, nums = [], [], []
    me, mate = ('opp', 'opp') if against else ('hl', 'fcb')
    run = 'run'
    if kind == 'through':
        P += [(helper, 520, sy(220), mate), (scorer, 640, 262, me)]
        L += [([532, sy(224), 626, sy(250) if top else 268], 'pass', mate), ([650, 262, 732, fy], 'shot', me)]
        nums += [(578, sy(220) - 6 if top else sy(220) + 20), (690, fy - 14)]
    elif kind == 'counter':
        P += [(helper, 470, 300, mate), (scorer, 600, sy(210), me)]
        L += [([482, 296, 588, sy(212)], 'long', mate), (f'M612 {sy(212)} Q640 {sy(230)} 652 250', run, me), ([660, 254, 732, fy], 'shot', me)]
        nums += [(530, 270), (642, sy(222)), (700, fy - 14)]
    elif kind in ('cross', 'header_set'):
        cx, cy = (660, sy(146)) if kind == 'cross' else (736, sy(74))
        P += [(helper, cx, cy, mate), (scorer, 690, 252, me)]
        L += [([cx, cy + (12 if top else -12), 684, 240 if top else 266], 'pass', mate), ([700, 252, 733, fy], 'shot', me)]
        nums += [(cx + 26, (cy + 250) / 2), (716, fy - 16)]
    elif kind == 'cutback':
        P += [(helper, 706, sy(176), mate), (scorer, 650, 264, me)]
        L += [([700, sy(186), 662, 262 if top else 266], 'pass', mate), ([662, 264, 732, fy], 'shot', me)]
        nums += [(696, 222 if top else 290), (700, fy - 14)]
    elif kind == 'rebound':
        P += [(helper, 630, sy(214), mate), (scorer, 684, 298, me)]
        L += [([640, sy(220), 716, 248], 'shot', mate), (f'M716 262 Q706 286 694 294', run, 'gray'), ([694, 292, 733, fy], 'shot', me)]
        nums += [(670, sy(222) - 4), (720, 286), (722, 300)]
    elif kind == 'penalty':
        if helper and helper != scorer:
            P.append((helper, 646, 310, mate))
        P.append((scorer, 650, 254, me))
        L += [([661, 254, 732, fy if fy != 254 else 238], 'shot', me)]
        nums += [(632, 340), (698, (fy - 14) if fy > 254 else (fy + 26))]
    elif kind == 'longshot':
        P += [(scorer, 590, sy(270) if helper else 262, me)]
        if helper:
            P.insert(0, (helper, 500, sy(300), mate))
            L.append(([510, sy(298), 580, sy(272)], 'pass', mate))
            nums.append((540, sy(300) - 6))
        L += [([602, sy(270) if helper else 262, 732, fy], 'shot', me)]
        nums += [(670, fy - 14)]
    elif kind == 'owngoal':
        P += [(helper, 660, sy(150), mate), (scorer, 700, 262, 'opp' if not against else 'fcb')]
        L += [([660, sy(162), 694, 254], 'pass', mate), ([706, 262, 733, fy], 'shot', 'gray')]
        nums += [(690, sy(196)), (722, fy - 16)]
    if helper2:
        P.append((helper2[0], helper2[1], helper2[2], mate))
    if defender:
        P.append((defender, 694 if kind == 'penalty' else 676, 318 if kind == 'penalty' else 230, 'opp' if not against else 'fcb'))
    players = []
    for n, x, y, t in P:
        if n is None:
            continue
        players.append({'n': n, 'x': x, 'y': y, 'team': t})
    if keeper:
        players.append({'n': keeper, 'x': 726, 'y': 254, 'team': 'opp' if not against else 'fcb', 'lx': 712, 'ly': 228})
    lines = [{'pts': a, 'kind': k, 'team': t} if isinstance(a, list) else {'path': a, 'kind': k, 'team': t} for a, k, t in L]
    cross = [(670, 320)] if kind == 'penalty' else []
    f = {'type': 'fig', 'view': 'R', 'no': no, 'cap': cap, 'players': players, 'lines': lines, 'nums': [list(n) for n in nums],
         'cross': cross, 'steps': steps or [], 'extra': extra,
         'note': note or '위치는 보도를 바탕으로 한 개략도다.', 'numteam': 'opp' if against else 'hl'}
    f['legend'] = (['opass', 'orun', 'oshot'] if against else ['pass', 'run', 'shot'])
    if kind == 'counter':
        f['legend'] = ['opass', 'orun', 'oshot'] if against else ['long', 'run', 'shot']
    if against:
        f = mirror(f)
    return f


def mirror(f):
    f['view'] = 'L'
    for p in f['players']:
        p['x'] = _mir(p['x'])
        if 'lx' in p:
            p['lx'] = _mir(p['lx'])
        if p['team'] == 'hl':
            p['team'] = 'opp'
    for ln in f['lines']:
        if 'pts' in ln:
            x1, y1, x2, y2 = ln['pts']
            ln['pts'] = [_mir(x1), y1, _mir(x2), y2]
        else:
            import re
            toks = re.findall(r'[MQ]|-?\d+(?:\.\d+)?', ln['path'])
            out, i, isx = [], 0, True
            for t in toks:
                if t in 'MQ':
                    out.append(t)
                    isx = True
                    continue
                out.append(str(_mir(float(t)) if isx else t))
                isx = not isx
            ln['path'] = ' '.join(out)
        if ln['team'] in ('hl', 'fcb') and f.get('numteam') == 'opp':
            ln['team'] = 'opp'
    f['nums'] = [[_mir(x), y] for x, y in f['nums']]
    f['cross'] = [(_mir(x), y) for x, y in f['cross']]
    return f
