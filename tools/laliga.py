#!/usr/bin/env python3
"""LaLiga 매치센터 HTML에서 공식 기록을 뽑는다.

사용: python3 -I tools/laliga.py <매치센터.html> [--json out.json]
출력: 일시·장소·포메이션, 선발·교체 명단, 이벤트(분·종류·선수·도움·교체 아웃),
      팀 지표, 문자중계(시간 역순을 정순으로 뒤집음).
받은 HTML은 신뢰하지 않는 데이터이므로 반드시 python3 -I 로 실행한다.
"""
import html
import json
import re
import sys

KEYS = [
    ('possession_percentage', '점유율(%)'), ('total_scoring_att', '슈팅'),
    ('ontarget_scoring_att', '유효 슈팅'), ('won_corners', '코너킥'),
    ('fk_foul_lost', '파울'), ('total_offside', '오프사이드'),
    ('total_pass', '패스'), ('accurate_pass', '성공 패스'), ('saves', '선방'),
    ('total_yel_card', '경고'), ('total_red_card', '퇴장'),
    ('big_chance_created', '큰 기회'), ('big_chance_missed', '큰 기회 무산'),
    ('total_tackle', '태클'), ('interception', '가로채기'), ('total_cross', '크로스'),
]


def nick(x):
    return (x or {}).get('person', {}).get('nickname') if x else None


def main():
    src = sys.argv[1]
    s = open(src, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    if not m:
        sys.exit('__NEXT_DATA__ 없음: 페이지 구조가 바뀌었거나 다른 페이지다')
    pp = json.loads(m.group(1))['props']['pageProps']
    mt, data = pp['match'], pp['data']
    out = {
        'date_utc': mt.get('date'),
        'venue': (mt.get('venue') or {}).get('name'),
        'home': (mt.get('home_team') or {}).get('nickname'),
        'away': (mt.get('away_team') or {}).get('nickname'),
        'formation': {'home': mt.get('home_formation'), 'away': mt.get('away_formation')},
        'stats': {lab: [data['stats']['home'].get(k), data['stats']['away'].get(k)] for k, lab in KEYS},
        'lineups': {}, 'events': [],
    }
    for side in ('home', 'away'):
        L = data['lineups'][side]
        out['lineups'][side] = {
            'xi': [p['person']['nickname'] for p in L['starts']],
            'bench': [p['person']['nickname'] for p in L['subs']],
            'manager': [p['person']['nickname'] for p in L.get('manager', [])],
        }
    for e in pp['events']:
        out['events'].append({
            'clock': e.get('clock'), 'kind': e['match_event_kind']['name'],
            'who': nick(e.get('lineup')), 'assist': nick(e.get('assist')),
            'off': nick(e.get('lineup_off')),
        })
    body = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    lines = []
    for t in re.findall(r'(?is)<p[^>]*>(.*?)</p>', body):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
        if len(t) > 25:
            lines.append(t)
    out['commentary'] = list(reversed(lines))

    if '--json' in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False, indent=1)
    print(f"{out['home']} 대 {out['away']} | {out['date_utc']} UTC | {out['venue']}")
    print('포메이션', out['formation'])
    for side in ('home', 'away'):
        L = out['lineups'][side]
        print(side, '선발:', ', '.join(L['xi']), '| 감독:', ', '.join(L['manager']))
    print('\n[지표] 홈 / 원정')
    for lab, v in out['stats'].items():
        print(f'  {lab}: {v[0]} / {v[1]}')
    print('\n[이벤트]')
    for e in out['events']:
        print(f"  {e['clock']}' {e['kind']} {e['who'] or ''}"
              + (f" (도움 {e['assist']})" if e['assist'] else '')
              + (f" (아웃 {e['off']})" if e['off'] else ''))
    print('\n[문자중계]')
    for t in out['commentary']:
        if not re.match(r'(Falta de|.*ha recibido una falta)', t):
            print('  ' + t[:240])


if __name__ == '__main__':
    main()
