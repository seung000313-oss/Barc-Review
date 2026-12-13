# 바르사 라운드 리뷰 제작 프롬프트

매 라운드 경기 리뷰(A4 세로 PDF, 사이버펑크 테마)를 같은 품질로 다시 만들기 위한 단계별 프롬프트다. 규칙은 이 폴더 한 곳에만 두고, Claude Code 스킬(`.claude/skills/barca-review`)도 이 파일들을 읽어 그대로 따른다.

## 쓰는 법

### 1. Claude Code에서 한 번에 (권장)
```
/barca-review 15
```
- S1~S5를 순서대로 진행한다. S2가 끝나면 시안을 보여 주고 확인을 받은 뒤 S3로 넘어간다.
- 특정 단계만 다시 하려면 `/barca-review 15 S4`처럼 단계를 붙인다.

### 2. 단계별 프롬프트를 복사해서
1. `S1_자료수집.md`부터 순서대로 연다.
2. 파일 맨 위 `[프롬프트]` 블록을 복사하고 `{ROUND}`만 라운드 번호로 바꿔 붙여 넣는다.
3. 단계가 끝날 때마다 결과를 확인하고 다음 파일로 넘어간다.

## 변수
| 변수 | 뜻 | 예 |
| --- | --- | --- |
| `{ROUND}` | 리뷰할 LaLiga 라운드 번호 | `15` |
| `{DIR}` | 라운드 폴더. S1이 `j{ROUND}`로 정한다 | `j15` |

순연·선행 경기는 실제 라운드 번호를 쓰고 표지에 "(선행 경기)"처럼 밝힌다(예: 12월 2일 아틀레티코전 → `j23`).

## 단계
| 단계 | 파일 | 산출물 | 사용자 확인 |
| --- | --- | --- | --- |
| S1 | `S1_자료수집.md` | `{DIR}/sources/` 공식 기록·기사·평점, `{DIR}/facts.md` | 경기 특정이 애매하면 |
| S2 | `S2_원고와시안.md` | `{DIR}/manuscript.md`, 1~2쪽 시안 | 필수(시안 방향) |
| S3 | `S3_전체제작.md` | `{DIR}/01~NN.html` | - |
| S4 | `S4_점검.md` | 점검표 결과, 수정 반영 | - |
| S5 | `S5_출력.md` | PDF, Canva 링크, 커밋·푸시 | - |

## 미리 갖출 것
- **Claude Code 환경 네트워크**: 'Baseball' 환경에 아래 호스트가 허용돼 있어야 한다. 새 매체가 필요하면 그때 추가를 요청한다.
  `www.laliga.com, www.canva.com, fonts.googleapis.com, fonts.gstatic.com, es-us.noticias.yahoo.com, sports.yahoo.com, www.goal.com, goal.com, www.cope.es, socblaugrana.com, daiguallapelota.com, www.riazor.org, espndeportes.espn.com, okdiario.com, vavel.com, www.fcbarcelona.com, www.barcablaugranes.com`
- **Canva 커넥터**: claude.ai 설정에서 연결. 없으면 PDF만 만들고 그 사실을 보고한다.
- **im-not-ai 스킬**: 세션에 없으면 S4에서 설치한다(방법은 S4에 있다).
- **문체·디자인 규칙**: 저장소 루트 `CLAUDE.md`의 표준 문체와 디자인 토큰.

## 폴더 구조
```
pages/          J13 리뷰(테마 원본 base.css 포함)
j14/, j23/ ...  라운드별 쪽 HTML(01.html~)
j{ROUND}/sources/  받은 기사·기록(커밋하지 않음, .gitignore)
tools/          render.js(넘침 점검) pdf.js build.sh laliga.py article.py
Prompt/         이 폴더
```

## 지금까지 얻은 교훈
- WebFetch는 이 환경에서 DNS가 막혀 실패한다. 기사는 `curl`로 받아 `tools/article.py`로 본문만 뽑는다.
- ElDesmarque는 자동 요청을 403으로 막는다. 평점은 Yahoo Noticias(스페인어) → GOAL 순서로 찾는다.
- Orbitron의 숫자 7은 'ᄀ'처럼 보인다. 표·지표 숫자는 Noto Sans KR로 쓰고, Orbitron은 표지 스코어와 쪽 번호에만 쓴다.
- Orbitron의 0은 빗금 친 상자처럼 보인다. 표지 스코어가 0이면 그 숫자만 Black Han Sans(168px, line-height .8)로 바꾼다(`j16/01.html` 참고).
- Yahoo Noticias에 평점이 없으면 GOAL, GOAL도 없으면 Barca Universal 순서로 쓰고 출처 쪽에 밝힌다.
- 허용 목록 밖 매체는 세션에 Firecrawl이 연결돼 있으면 `firecrawl_scrape`로 읽는다.
- 보도끼리 사실이 엇갈리면 공식 기록(LaLiga)을 따르고, 엇갈린 내용은 본문이나 출처 쪽에 밝힌다. 공식 기록과 다른 선발 명단을 낸 기사는 쓰지 않는다.
- Canva `create-design`은 PDF를 그대로 가져오는 것이 아니라 새로 생성한다. 기준본은 로컬 PDF이고, 생성에 7~10분 걸린다.
