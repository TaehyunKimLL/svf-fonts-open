[English](face-transforms.md) | **한국어**

# 페이스 변환과 내보내기

상위: [도구 목차](../tools.ko.md) · 이전: [완성형·합성 페이스 빌더](face-builders.ko.md) · 다음: [자모 세트 빌더와 맞춤 모듈](jamo-builders.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 페이스 변환과 내보내기

### `tools/svfdy.py`

**목적.** 기존 SVFN 페이스의 글리프별 dy를 설정하거나 지운다. `jamoset.parse_svfn`으로 읽고 `jamoset.pack_svfn`으로 v3로 다시 쓰므로, 모든 글리프, 메트릭, JSET 블록, 플래그는 유지되고 dy 필드만 바뀐다(글리프는 `--profile` 레이아웃에서 코드 포인트 순서로 끝난다).

**상태.** 범용이다.

**입력.** 메트릭 표가 있는 SVFN v3 페이스. `jamoset.py`로 읽는다(v2 페이스는 변환 안내 메시지와 함께 거부된다(`tools/svf2to3.py`)). `--json`은 코드 포인트를
dy에 대응시킨 JSON 객체를 읽는다.

**출력.** dy 바이트와 헤더 범위가 바뀐 v3 페이스(입력과 같은 종류, bpp, 픽셀).

**사용법.**

    python3 tools/svfdy.py INPUT [OUTPUT] [--range CPS --dy N] [--set CPS=N]... [--json FILE] [--clear] [--show] [--profile NAME] [--box x|y|full]

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--range CPS` | 없음 | `--dy`를 줄 코드 포인트(예: `0x20-0x7e,0x2026`) |
| `--dy N` | 없음 | `--range`의 dy |
| `--set CPS=DY` | 없음 (repeatable) | 코드 포인트와 그 dy |
| `--json FILE` | 없음 | JSON 객체 `{code point: dy}` |
| `--clear` | 꺼짐 | 먼저 모든 글리프의 dy를 0으로 한다 |
| `--show` | 꺼짐 | 범위와 dy가 있는 글리프를 출력한다(출력 파일은 필요 없다) |
| `--profile NAME`, `--box x\|y\|full` | 입력의 레이아웃, 프로파일의 상자 정책 | 출력의 SVFN v3 레이아웃 프로파일과 잉크 상자 정책(`--profile`이 없으면 입력 자체의 레이아웃을 유지한다) |

자모 조각(`U+F0000..`)에 dy를 주는 것은 거부된다. 폰트에 없는 코드 포인트는 세어서 건너뛴다.

**내부 모듈.** `jamoset.py`. **서드파티.** 없음. **테스트.** `tools/test_jamoset.py`.

### `tools/svfscale.py`

**목적.** 비트맵 페이스를 더 작은 픽셀 크기로 그린다(40 / 48 px DOS나 프린터 페이스, 24 px BDF를 16 px로). 1 bpp는 임계값으로, 2 bpp는
커버리지를 네 단계로 양자화한다. 비트맵 축소로 중간 커버리지를 만든다.

**상태.** 범용이다.

**입력.** 1 bpp SVFN v3 페이스(완성형 또는 자모 세트: 모든 글리프를 `svfline.py`로 그리므로 자모 세트의 음절은 먼저 조합된다) 또는
BDF(`bdfface.read_bdf`: KS X 1001 또는 유니코드 인코딩).

**출력.** 셀이 `round(W x h / H)` x `h`인 완성형 SVFN v3 페이스(가변 폭. 플래그 비트 2, 원점의 표시는 원본 SVF에 있을 때만: 없으면 음수 bearing_x는 표시의 원점이
아니다). 높이(ascent, 글리프별 dy)는 h / H, 너비(전진 폭, 결합 부호의 음수
bearing_x)는 w / W로 비례해 반올림한다(w = `round(W x h / H)`). 글리프마다 자기 비트맵(`svfline.Face.coverage`: dy 이동도 부호 원점도
없고 잘리지도 않는다)에서 다시 샘플링한다. 출력 픽셀은 원본 영역 중 잉크가 차지한 정확한 비율이다. 1 bpp는 비율 >= `--threshold`
(0 < threshold <= 1)를 남기고, 2 bpp는 비율을 0..255의 커버리지 c로 반올림한 뒤 `(c x 3 + 127) // 255`를 저장한다(mkfont의 규칙).
64 MiB를 넘는 원본은 거부한다. `--compare`는 두 페이스를 한 기준선에, 모든 글리프의 dy까지 담는 화면에 그린다.

**사용법.** `python3 tools/svfscale.py SRC --size H [--bpp 1|2] [--threshold 0.5] [--chars ks|face|all|FILE] [--compare FACE.SVF] [--profile NAME] -o OUT.SVF`

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--size H` | 필수 | 새 셀 높이(원본보다 작게) |
| `--bpp 1\|2` | 1 | 임계값 또는 네 단계 |
| `--threshold F` | 0.5 | 1 bpp: 픽셀을 남기는 잉크 비율 |
| `--chars` | `ks` | `ks`: ASCII 0x20-0x7E, KS X 1001 음절 2,350개, 원본의 다른 코드 포인트(평면 15에 있는 자모 세트의 조각은 빼고). `face`: 원본이 나열하는 것. `all`: 11,172 음절 전부와 함께. 또는 문자 파일 |
| `--compare FACE.SVF` | 없음 | 1 bpp 결과를 쓴 뒤, 다른 1 bpp 페이스와의 겹침(둘 다 그리는 KS 음절의 평균 IoU, 두 페이스를 한 기준선에, 2 px 안의 가장 좋은 이동)을 출력 |
| `--profile NAME`, `--box x\|y\|full` | `default`, 프로파일의 값 | v3 레이아웃 프로파일과 잉크 상자 정책 |

메시지와 함께 종료 코드 1(1 bpp가 아님, `--size`가 1보다 작거나 원본보다 작지 않음, (0, 1] 밖의 임계값, `--bpp 2`와 `--compare`,
`bdfface.py`가 읽지 못하는 BDF). **내부 모듈.** `jamoset.py`, `svfline.py`,
`bdfface.py`. **서드파티.** 없음. **테스트.** `tools/test_extract.py`(합성 32 px BDF를 16 px로 줄인 박스 필터 단계, 48에서 16 px로의 2 bpp 단계 규칙, 반올림한 ascent와 비례한 전진 폭과 dy가 있는
24에서 16 px, 너비 29 셀에서 w / W로 줄인 전진 폭과 부호의 bearing_x, ascent가 다른 페이스와 dy가 셀 아래로 미는 잉크의 겹침).

### `tools/svf2to3.py`

**목적.** SVFN v2 페이스를 v3로 변환하고, v3 페이스를 다른 프로파일로 다시 레이아웃하며, 픽셀, 메트릭,
합성된 음절이 하나도 바뀌지 않았다는 증명을 함께 낸다.

**상태.** 범용이다. 다른 모든 작성기는 v3만 쓰고, `jamoset.parse_svfn`은 v3만 읽는다(v2 페이스는 이 도구를 지목하는 변환 안내 메시지와 함께 거부된다). v2 파서는 `svf2to3.py`에만 있다.

**입력.** SVFN v2 또는 v3 페이스. 또는 `--tree`로 `*.SVF`(대소문자 무관)를 재귀적으로 찾는 폴더.

**출력.** `jamoset.pack_svfn`이 쓴 v3 페이스. `--tree`이면 DST 아래의 같은 상대 경로(SRC가 DST와 같을 수
있다. 다른 파일은 복사하지 않는다). 각 페이스는 대상 옆의 임시 파일에 쓰이고, `--check`가 주어지면 거기서 검사한 뒤
검사를 통과했을 때만 대상 위로 이름을 바꾼다.

**JSET 버전.** `--jset-version`의 기본은 1이다(v2는 메모리가 제한된 대상 전용). v1 블록은 v1으로 남고 v2 블록은 v1으로 쓰인다. `2`는 v2를 쓰고, `auto`는 1024 B 이상 작을 때 v2를 쓴다. 단, 입력 블록이 이미 v2이면 `2`와 `auto` 모두 그 바이트를 유지한다. `--jset-big`은 다시 인코딩되거나 그대로 복사되는 블록(v2 블록, 또는 JMAP 영역의 폴백)이 표준 한계를 넘는 것을 허용한다. `--check`는 파서가 자모 세트를 거부한 페이스를 `composed=unchecked`로 보고한다. JMAP 영역(JSET 버전 3)은 그대로 복사된다(출력의 영역 바이트가 입력과, 조각 번호까지 모두 같다). `--jset-version`은 거기에 아무것도 적용되지 않으며 stderr의 메모가 그렇게 알린다. `--check`는 `svfline.py`를 통해 두 페이스를 모두 합성하며(JMAP에만 있는 누락은 합성되지 않는다: 일반 페이스처럼 cmap 글리프이거나 없음) 출력 줄은 `jset=3 jmap=BYTES`로 읽힌다(LIST 영역, 플래그 0x08은 같은 방식으로 복사되고 다시 인코딩되지 않으며 ` list=1`이 더 붙는다). 같은 해석이 `svfline.py`, `maker/detect.py`(종류 `svf-jamo`, `jset_version` 3, `jmap_mode` `dense` / `sparse` / `list`. plane 조각, 폴백 조각, 호환이 모두 글리프를 가질 때만 사용 가능. `maker/quality.py`의 `face_facts`는 LIST에 대해 `pool`을 보고한다: LIST 블록 자체가 지명하는 서로 다른 조각의 수로, 그 항목과 자체 호환 항목을 센 것이며 폴백의 것은 아니다), `web/mkindex.py`(그런 페이스에 `jamo`가 true)에도 적용된다.

**사용법.**

    python3 -I tools/svf2to3.py IN OUT [--profile P | --units R,W,T,O] [--box x|y|full] [--jset-version 1|2|auto] [--jset-big] [--check]
    python3 -I tools/svf2to3.py --tree SRC DST [same options]

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--profile P` | `default` | 아래 표의 작성기 프리셋 |
| `--units R,W,T,O` | 없음 | 레코드, 행, 표 단위의 log2와 오프셋 폭 16 또는 32(박스 `x`) |
| `--box B` | 프로파일의 값 | 박스 정책: `x`(x-boxed), `y`, `full`(전체 셀) |
| `--check` | 꺼짐 | 출력을 입력과 `svfline.Face`로 비교한다: 모든 코드 포인트의 has, 메트릭, 셀과 합성된 모든 음절(U+AC00..U+D7A3, U+3131..U+3163) |
| `--tree` | 꺼짐 | 폴더를 변환한다. 페이스마다 `REL in= out= data_in= data_out=`를 출력하고 마지막에 `total faces= ... data_out= v3_faces= v3_jset= v1_faces= ... failed=` 줄을 출력한다(`v3_*`: JMAP 페이스와 그 영역 바이트. LIST 영역은 다른 버전 3 블록처럼 그대로 복사되며 그 줄에 ` list=1`을 더한다: ` jset=3 jmap=BYTES list=1`) |

| 프로파일 | REC / ROW / TAB (log2) | 상자 | 오프셋 |
|---|---|---|---|
| `mcu-strict` | 4 / 1 / 4 bytes (2 / 0 / 2) | x | u16, u32 when the data passes `65535 << REC` |
| `default` | 4 / 1 / 4 bytes | x | u32 |
| `dos` | 1 / 1 / 1 bytes | x | u16, u32 past 64 KB |
| `wasm` | 1 / 1 / 1 bytes | x | u16, u32 past 64 KB |
| `full` | 4 / 1 / 4 bytes | 전체 셀 | u32 |
| `simd16` | 16 / 1 / 16 bytes | x | u32 |

종료 상태: 0은 모든 페이스 통과, 1은 검사 차이(처음 다른 코드 포인트나 marks-at-origin 플래그를 지목한다), 2는 읽을 수 없거나 잘못된 입력, 디렉터리가 아닌 SRC, 읽을 수 없는 하위 디렉터리이다. 실패한
페이스는 대상을 건드리지 않고 두며 실행은 계속된다. 마지막 줄의 `faces=`, `in=`, `out=`, `data_in=`, `data_out=`는
변환된 페이스만 센다. `failed=`는 나머지를 센다. SIGTERM은 종료 전에 임시 파일을 제거한다.

**내부 모듈.** `jamoset.py`, `svfline.py`. **서드파티.** 없음. **테스트.** `tools/test_svf2to3.py`
(픽스처는 `tools/testdata/v2/`).

### `tools/svf2ttf.py`

**목적.** 완성형이든 자모 세트든 SVF 페이스를 비트맵 폰트로 되돌린다: TrueType 폰트(픽셀 아웃라인과 내장 비트맵 스트라이크; 참고 문헌 5–8)나
BDF(참고 문헌 11). 그리고 두 페이스를 글리프마다 비교한다(왕복 점검).

**상태.** 범용이다.

**입력.** SVFN v3 페이스. C 라이브러리가 읽는 방식(`svfline.Face`)으로 읽는다: 글리프(자모 세트의 U+F0000..U+FFFFF 조각은 빼고, 완성형
페이스의 사용자 정의 영역 글리프는 지킨다. 서로게이트와 U+FFFF는 내보내지 않는다)와, 자모 세트라면 그 표가 주는 모든 음절과 호환
자모(`jamoset.compose`로 합성). 내보낼 것이 없는 페이스는 오류이다. `--licence`가 지정하지 않으면 페이스 옆의 라이선스 노트(출력 참고).

**출력.**

- `ttf`: `unitsPerEm` = ppem x 64인 TrueType 폰트(ppem의 기본은 셀 높이). `glyf`: 각 글리프에서 커버리지가 `--threshold`(기본
  128: 1 bpp는 모든 픽셀, 2 bpp는 단계 2와 3) 이상인 픽셀을 윤곽선으로 추적한 것. ppem과 그 정수배에서 정확하며 힌팅은 없다(no-op 하나의
  `prep`이 FreeType의 자동 힌팅을 막아 다른 크기의 아웃라인은 FreeType의 래스터라이저로 그려진다).
  `EBLC`/`EBDT`: 페이스의 비트 깊이(1, 2, 8)로 ppem의 스트라이크 하나(이미지 형식 1, 인덱스 형식 1). 각 글리프는 잉크 상자로
  잘리고 bearing과 advance를 가진다(부호 있는 바이트: -128..127을 넘는 ascent, descent, 글리프의 bearing x나 잉크 위끝, 스트라이크 전체의 최소 side bearing이나 잉크 극값은 그 필드를 밝히고 `--no-strike`를
  권하는 오류. 단 127을 넘는 최소 오른쪽 side bearing은 127로 저장한다. `--no-strike`는 스트라이크를 빼고, `--apple`은 `bloc`/`bdat`으로도 쓴다). 글리프는 65,534개까지. `cmap`(4, U+FFFF를 넘으면 12),
  `hmtx`(페이스의 advance. 결합 부호는 `svfline.py`가 놓는 대로 원점에 advance 0), `hhea` / OS/2 typo 메트릭 = ascent와 셀 높이 -
  ascent, dy가 옮긴 잉크까지 덮는 OS/2 win 메트릭, `post` 형식 3, `head`, `maxp`, `gasp`, `name`(패밀리, 스타일, 버전, 페이스를
  밝히는 설명, 그리고 라이선스: `svf/`의 페이스는 `web/LICENCES.tsv`의 해당 행이 지명하는 파일(`svf/` 아래에서 행이 없는
  페이스는 `--licence`가 없으면 오류), 그 밖에는 페이스 옆에서 제목 줄이 그 파일 이름이나 그에 맞는 패턴을 적은 `*.TXT`와 그것이
  이름을 든 라이선스 파일, 없으면 옆 `FACES.TSV`의 licence 열. 이를 name 13으로. OFL 파일 머리 위의 저작권 문단은 name 0, OFL
  URL은 OFL 텍스트가 들어갈 때만 name 14).
  GSUB, GPOS, 첫가끝 자모 셰이핑은 없다: 출력은 완성형이다. 타임스탬프는 `$SOURCE_DATE_EPOCH`가 있으면 그 값. `--composite`(자모
  세트): 자모 조각마다 글리프 하나, 음절마다 그 조각들의 `glyf` 합성 글리프(`OVERLAP_COMPOUND`)와 `EBDT` 복합 비트맵(이미지 형식 8, 별도 인덱스
  하위 테이블). 호환 자모는 조각 글리프를 가리킨다. 2와 8 bpp: 조각 비트맵은 펜에서 시작하고, 조각들이 OR가 최댓값이 아닌 단계로 겹치는 음절은 펼친 비트맵을 유지한다(FreeType은 복합 구성요소를 OR한다).
  구성요소 오프셋이 부호 있는 바이트를 넘을 음절(128 px를 넘는 셀)도 그렇다. 요약 줄이 그 수를 센다.
- `bdf`: BDF 2.1(1 bpp) 또는 2.3(2 / 8 bpp: 비트 깊이를 `SIZE`의 네 번째 필드에. `--bpp1`은 1 bpp로 자른다), ISO10646-1,
  글리프마다 잉크 상자(BBX)와 advance(DWIDTH), `FONT_ASCENT` / `FONT_DESCENT`는 페이스의 값, 72 dpi(`SIZE ppem 72 72`,
  `POINT_SIZE`는 ppem x 10, `SWIDTH`는 advance x 1000 / ppem), `AVERAGE_WIDTH`, 라이선스 노트는 `COMMENT` 줄, 저작권은 `COPYRIGHT`, UTF-8로.
- `compare`: 한 줄 `compared N glyphs: mismatches M (pixels P, advance A, inked only in A X, only in B Y); blank glyphs only
  one face has Z`와, 이어서 처음 다른 코드 포인트들. 글리프는 `svfline.py`가 놓는 대로 놓는다(펜과 기준선에 대한 픽셀의
  커버리지, 그리고 advance). 한쪽에만 있는 빈 글리프는 따로 세지만 U+0020, U+00A0, U+3000은 불일치이다.
- `cps`: 페이스의 코드 포인트를 `mkfont.py --unicode` 범위로.

**사용법.**

    python3 tools/svf2ttf.py ttf FACE.SVF OUT.ttf [--family F] [--style S] [--version V] [--ppem N] [--threshold C]
                                                  [--licence FILE|없음] [--no-strike] [--apple] [--composite]
    python3 tools/svf2ttf.py bdf FACE.SVF OUT.bdf [--family F] [--style S] [--version V] [--ppem N] [--threshold C]
                                                  [--licence FILE|없음] [--bpp1]
    python3 tools/svf2ttf.py compare A.SVF B.SVF
    python3 tools/svf2ttf.py cps FACE.SVF

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--family F` | `<FACE STEM> SVF` | 패밀리 이름(기본값은 원본 폰트의 이름을 되풀이하지 않는다: OFL의 Reserved Font Name이 이를 금할 수 있다) |
| `--style S` | `Regular` | 스타일 이름. "Bold" / "Italic" / "Oblique"에 따라 OS/2와 `head`의 스타일 비트를 설정한다. 굵기는 Bold일 때 700, 그 외에는 400 |
| `--version V` | `1.000` | name 5. 숫자 형식이면 `head.fontRevision`도 그 값, 그 외에는 1.0 |
| `--ppem N` | 셀 높이 | 스트라이크의 크기이자 em(1..255) |
| `--threshold C` | 128 (1..255) | 아웃라인(과 `--bpp1` BDF)에 들어갈 픽셀의 커버리지 |
| `--licence FILE\|없음` | 페이스 옆의 노트 | 넣을 라이선스 노트. `없음`은 넣지 않는다 |
| `--no-strike` (ttf) | 꺼짐 | 아웃라인만 |
| `--apple` (ttf) | 꺼짐 | 스트라이크를 `bloc`/`bdat`으로도 쓴다 |
| `--composite` (ttf) | 꺼짐 | 자모 세트: 조각은 한 번, 음절은 합성 글리프(glyf 합성, EBDT 형식 8). 완성형 페이스에는 안내만 찍고 그대로 |
| `--bpp1` (bdf) | 꺼짐 | 2 또는 8 bpp 페이스를 1 bpp BDF로 |

종료 상태: 0. 1은 읽을 수 없는 페이스(모든 하위 명령), 범위를 벗어난 값(1..255 밖의 `--ppem`, 스트라이크 필드), 내보낼 것이 없는 페이스(`compare`: 불일치가 있으면 1). 2는 사용법 오류. `svf/` 아래에서
`web/LICENCES.tsv`가 다루지 않는 페이스는 `--licence`가 없으면 1로 끝난다. 그 밖에서 옆에 라이선스 노트가 없는 페이스는 경고를
찍고, 원본 폰트의 라이선스가 적용된다는 한 줄을 받는다.

왕복 점검과 여섯 페이스(완성형과 자모 세트, 1과 2 bpp, 16과 24 px, HWP 1.x 페이스)의 결과:
[recipes/svf-and-ttf.ko.md, SVF 페이스를 다시 TTF 비트맵 폰트로](../recipes/svf-and-ttf.ko.md#svf-페이스를-다시-ttf-비트맵-폰트로). 자모 세트 여섯의
`--composite`(크기, 펼친 비트맵, 한계): [합성 글리프](../recipes/svf-and-ttf.ko.md#합성-글리프--composite).

**내부 모듈.** `jamoset.py`, `svfline.py`. **서드파티.** fontTools(`ttf`). **테스트.** `tools/test_svf2ttf.py`(`svf/`의
페이스로: 글리프 집합과 합성 수, 메트릭과 이름, 페이스와 대조한 스트라이크, 2비트 스트라이크, 1 x, 1.5 x(힌팅 없음), 2 x의 FreeType 렌더, 스트라이크가
있을 때와 없을 때의 `mkfont.py` 왕복, dy, BDF. `--composite`: 구성요소 수와 오프셋, `maxp`, FreeType처럼 풀어 본 복합 스트라이크, 2 bpp의
펼친 비트맵 집합, 렌더, 2 bpp 왕복, fontTools 재컴파일, 완성형에서의 no-op).

---

상위: [도구 목차](../tools.ko.md) · 이전: [완성형·합성 페이스 빌더](face-builders.ko.md) · 다음: [자모 세트 빌더와 맞춤 모듈](jamo-builders.ko.md)
