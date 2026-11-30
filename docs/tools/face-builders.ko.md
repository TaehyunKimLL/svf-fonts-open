[English](face-builders.md) | **한국어**

# 완성형·합성 페이스 빌더

상위: [도구 목차](../tools.ko.md) · 다음: [페이스 변환과 내보내기](face-transforms.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 완성형·합성 빌더

### `tools/mkfont.py`

**목적.** TTF 또는 OTF를 명시적인 코드 포인트 목록(`--unicode` 또는 `--chars-from`. 없으면 `mkfont: version 1 (code page order) is gone:
pass --unicode SET`과 함께 종료 코드 2로 끝난다)에서 Pillow의 FreeType 래스터라이저(참고 문헌 3·4)로 완성형 SVFN v3 페이스로 굽는다. 비트맵 BDF나 PCF도
FreeType을 통해 열리지만, 파일에 내장된 스트라이크 크기에서만 열린다.

**상태.** 범용이다.

**입력.** Pillow의 FreeType(`PIL.ImageFont.truetype`)으로 읽는 TTF, OTF, BDF, PCF. 비트맵 BDF나 PCF는
파일에 내장된 픽셀 크기(스트라이크)에서만 열리며, 다른 크기는 `OSError: invalid pixel size`이다. `fontTools`는 cmap 확인(`cmap_has`), `--fallback-ttf`, 요청한 코드 포인트의 유지 여부 판단,
비트맵 전용 TrueType의 스트라이크 전진 폭 읽기(`strike_advance`)에 쓰인다. `cmap_has`는 sfnt가 아닌 파일(BDF, PCF, FNT)에는 None(알 수 없음)을 돌려주므로 그런 파일도
cmap 검사에서 거부되지 않는다. 실제 로드 가능 여부는 FreeType에 달려 있다. `--chars-from`은 게임이 쓴 파일을 읽는다(아래 참고).

**출력.** 완성형 SVFN v3 페이스. 1, 2, 8 bpp이고 가변 폭(메트릭 표), 플래그 비트 2 설정, `--profile` 레이아웃이다.
v1 옵션 `--codepage`, `--count`, `--shadow`, `--center`, `--fixed`, `--fullwidth`, `--variable`은 없어졌다(argparse가 거부한다).

**사용법.** `python3 tools/mkfont.py INPUT OUTPUT --size N [options]`

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--size N` (필수) | - | 렌더링할 픽셀 크기 |
| `--cell N` | 0 (= `--size`) | 셀 높이 |
| `--width N` | 0 (= 셀 높이) | 셀 폭 |
| `--bpp {1,2,8}` | 8 | 1 스텐실, 2 네 단계, 8 커버리지 |
| `--mono-hint` | 꺼짐 | 1 bpp: FreeType 모노크롬 렌더러와 폰트의 힌팅 |
| `--latin` | 꺼짐 | Latin 기준선 규칙(ascent)을 고른다. `--fit-cell`/`--clip-cell`에서도 적용된다 |
| `--ink-advance` | 꺼짐 | 가변 폭을 폰트 메트릭이 아니라 잉크에서 가져온다 |
| `--space-advance N` | 없음 | 가변 폭: U+0020/U+00A0의 advance를 고정한다 |
| `--punct-extra N` | 0 | 가변 폭: `. , : ; ! ? ' …`에 N px를 더한다 |
| `--ascent N` | 0 (= 자동 선택) | 셀 위에서부터의 기준선 행 |
| `--fit-cell` | 꺼짐 | 모든 잉크가 셀에 들어올 때까지 크기를 줄인다 |
| `--clip-cell` | 꺼짐 | 기준선 하나를 유지하고 셀 밖의 잉크를 잘라낸다 |
| `--report FILE.json` | 없음 | 페이스 옆에 JSON 보고서를 쓴다: 글리프별 잉크 상자, 셀이 자르거나(`--clip-cell`) 밀어내는 행, 개수, 선택된 크기/ascent(어느 모드든). 셀이 통째로 잘라내는 글리프는 `gone`으로 표시된다(빌드가 버린다) |
| `--probe` | 꺼짐 | 아무것도 자르지 않는 키 큰 셀로 굽고 `--report`를 쓴다(셀 높이와 ascent는 잉크 상자에서 나온다). 255행을 넘으면 보고서만 쓴다. `--cell`, `--ascent`, `--clip-cell`, `--fit-cell`을 거부한다(종료 코드 2) |
| `--probe-cell H` | 없음 | `--probe`와 함께: 호출자의 셀 높이(1..255). 보고서의 `auto_ascent`가 `--clip-cell`이 그 셀에 대해 고를 기준선이 된다 |
| `--unicode SPEC` | "" | 코드 포인트 목록(이것 또는 `--chars-from`이 필요하다): 16진 범위, 이름 있는 세트(`ascii`, `latin1`, `hangul`, `jamo`, `cjk-punct`, `kana`, `thai`, `ksx1001`, `ksx1001-nohanja`, `ksx1001-hangul`, `ksx1001-symbols`, `cp949`, `cp949-hangul`), 또는 `file:PATH` |
| `--chars-from FILE...` | 없음 | 그 파일들이 쓰는 코드 포인트의 합집합 |
| `--limit SPEC` | "" | 결과를 이 코드 포인트 집합과 교집합한다 |
| `--only-listed` | 꺼짐 | ASCII와 U+25A1을 항상 유지하지 않는다 |
| `--fallback-ttf FILE` | "" | 주 폰트에 없는 코드 포인트를 이 TTF에서 그린다 |
| `--fail-on-drop` | 꺼짐 | `--limit`이 `--chars-from`의 문자를 버렸으면 실패한다 |
| `--require` | 꺼짐 | 요청한 코드 포인트가 폰트에 없으면 실패한다 |
| `--profile NAME` | `default` | SVFN v3 레이아웃 프로파일(이름 또는 `REC,ROW,TAB,OFF` 단위) |
| `--box x\|y\|full` | 프로파일의 값 | 글리프 레코드의 잉크 상자 정책 |

`--chars-from`은 파일 이름으로 다음 네 형식을 구분하며, 나머지 파일은 평문 UTF-8로 읽는다. `TEXT.nnn`/`text.nnn`(SCI TEXT 패치: 2바이트 헤더 뒤에 NUL로 구분된
UTF-8 문자열), `*.str`/`sci-ko.str`(`script<TAB>id[<TAB>room]<TAB>text`, UTF-8), `*.map`(hires_text INI의 `missing=`
과 `[glyphs]` 절대 코드), `*.trs`(SCUMM `SCVMTRS` 번들: 본문이 BOM으로 시작하면 UTF-8, 아니면 CP949),
그리고 그 외에는 평문 UTF-8 텍스트이다.

**내부 모듈.** `jamoset.py`(SVFN 작성과 프로파일). `bdfface.py` 등이 이 모듈을 import한다. **서드파티.** Pillow(필수),
fontTools(선택).

**테스트.** `tools/test_mkfont.py`.

### `tools/bdfface.py`

**목적.** 완성형 한글 비트맵 폰트(BDF)와 ASCII 비트맵 폰트(BDF 또는 HBF)에서 완성형 1 bpp SVF를 굽는다.
MI1/MI2 "L" 페이스용으로 작성되었으나 게임 전용은 아니다.

**상태.** 범용이다.

**입력.** 자체 정규식 BDF 리더(KS X 1001 `ENCODING` 또는 유니코드)와 HBF 리더(비트맵 파일이 옆에 있는 단일 바이트 코드
범위. gzip 가능). 한글 BDF와 ASCII BDF/HBF. `--chars-from`이 지정한 한글 음절(그래서 그것을 나열한 텍스트
파일이 필요하다), `--ascii`의 ASCII 0x20-0x7E, 그리고 자체 U+2026/U+25A1만 유지하며, `--symbols`가 없으면 어느 비트맵 페이스에서도
기호나 자모를 가져오지 않는다. `--symbols`가 있으면 `--chars-from`이 지정한 다른 문자(KS X 1001 기호, 자모, 한자)도 한글 BDF에
있는 것은 가져온다. 셀은 BDF 자체의 박스와 관계없이 기본 24x24이다. 2바이트 범위 밖의 `ENCODING`(인코딩 없는 글리프의 -1)은 건너뛴다.

**출력.** 완성형 SVFN v3 페이스. 1 bpp, 가변 폭, 플래그 5(가변 폭 + 원점의 표시). U+2026(점 셋)과 U+25A1(누락 글리프 상자)을
스스로 쓴다. `--fill-absent`가 있으면 페이스에 없는, 요청된 음절을 페이스에 맞춘 자모 조각으로 합성한다(`jamoset.fit_font`를 통해).

**사용법.**

    python3 tools/bdfface.py --hangul HANGUL.bdf --ascii ASCII.bdf|.hbf --chars-from FILE... -o OUT.SVF [options]

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--hangul FILE...` (필수) | - | 한글 BDF. 여러 개(드라이버에서 잘라 낸 음절과 그 한자 파일)를 주면 한 페이스로 읽는다: 글자는 그것을 가진 첫 BDF에서 오고, 뒤 BDF의 글리프는 셀 안의 행을 지킨다(기준선을 첫 BDF의 FONT_ASCENT로 옮긴다) |
| `--ascii FILE` (필수) | - | ASCII BDF 또는 HBF |
| `--cell WxH` | `24x24` | 셀 |
| `--ascent N` | ASCII 페이스의 FONT_ASCENT | ASCII 기준선의 셀 행 |
| `--hangul-ascent N` | 한글 페이스의 FONT_ASCENT | 한글 기준선의 셀 행 |
| `--chars-from FILE...` (필수) | - | 문자를 지정하는 파일(`mkfont.py` 규칙) |
| `--hangul-advance N` | BDF의 DWIDTH | 음절 advance |
| `--fill-absent` | 꺼짐 | 페이스에 없는, 요청된 음절을 합성한다 |
| `--symbols` | 꺼짐 | `--chars-from`이 지정한 다른 문자(기호, 자모, 한자)도 한글 BDF에서 가져온다. 한글 기준선에 그 DWIDTH로 놓으며, BDF의 U+2026 / U+25A1이 그려 넣는 것을 대신한다 |
| `--mask-font FILE` | `$JAMOSET_MASK_FONT` / 동봉된 NotoSansKR | `--fill-absent` 마스크 폰트(`없음` = 자유 조각) |
| `--pylib DIR` | `$JAMOSET_PYLIB` | freetype과 uharfbuzz가 있는 디렉터리 |
| `--profile NAME`, `--box x\|y\|full` | `default`, 프로파일의 값 | SVFN v3 레이아웃 프로파일과 잉크 상자 정책 |
| `-o`, `--output` (필수) | - | 출력 경로 |

**내부 모듈.** `jamoset.py`(그리고 `collect_chars_from_files`를 위한 `mkfont.py`). **서드파티.** 없음
(BDF/HBF 리더는 자체 것이다. 마스크 폰트를 쓰는 `--fill-absent`는 `jamoset.py`를 통해 freetype/uharfbuzz를 쓴다).

**테스트.** `tools/test_bdfface.py`.

### `tools/johab844.py`

**목적.** 원시 8x4x4 Johab 비트맵 폰트의 한글을 기존 16x16 1 bpp SVFN base에 넣어, base에 저장된
음절을 조각의 OR로 다시 그리고 base의 다른 글리프는 유지한다.

**상태.** 범용이다.

**입력.** 원시 8x4x4 Johab 폰트(11520바이트, 조각 360개. 자체 리더로 읽는다)와 SVFN v3 16x16 1 bpp base(`jamoset.parse_svfn`. v2 페이스는 변환 안내 메시지와 함께 거부된다(`tools/svf2to3.py`)).
`--eng`는 원시 8x16 DOS 영문 폰트(2048 또는 4096바이트)를 읽는다.

**출력.** 한글 음절이 다시 그려진 SVFN v3 형태의 base(`jamoset.pack_svfn`. 여전히 완성형 1 bpp 페이스이다). 글리프는 코드 포인트 순서로 저장된다.

**사용법.** `python3 tools/johab844.py JOHAB.KOR BASE.SVF OUTPUT [--eng ENG] [--profile NAME] [--box x|y|full]`

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--eng FILE` | 없음 | ASCII 0x21-0x7E용 원시 8x16 영문 폰트 |
| `--profile NAME`, `--box x\|y\|full` | base의 레이아웃, 프로파일의 상자 정책 | SVFN v3 레이아웃 프로파일과 잉크 상자 정책(`--profile`이 없으면 base 자체의 레이아웃을 유지한다) |

**내부 모듈.** `jamoset.py`. **서드파티.** 없음. **테스트.** `tools/test_jamoset.py`.

### `tools/macfbit_svf.py`

**목적.** Mac HangulTalk 7.1.x type-3 'fbit' 자모 plane 폰트(Seoul12, AppleGothic12/24, AppleMyungjo12/24)를
SVF v3 자모 세트 페이스로 변환한다. 모든 KS X 1001 음절이 Mac이 그리는 그대로 나온다.

**상태.** 특수 목적(HangulTalk type-3 fbit). 사용자가 제공한 리소스를 읽는다.

**입력.** 'fbit' 리소스(글리프 슬롯 482개, 241개씩 2 bank)와 InputBackSupport 'HTBL' 1(KS 코드당 4바이트:
bank와 글리프 바이트 셋. 포맷은 `tools/macfbit3.py`와 [recipes/classic-mac.ko.md](../recipes/classic-mac.ko.md#클래식-mac-hangultalk-71)에 설명되어 있다). `--latin`은
패밀리 suitcase의 리소스 포크('FOND' + 'NFNT')에서 셀의 포인트 크기로 ASCII 0x20-0x7E를 읽는다.

**방법.** Mac은 모든 Mac 슬롯이 조각 하나일 때(`slot_conflicts`) 중성(그리고 ㄱ ㄹ ㅇ 종성)을 초성에 따라 12개 초성 클래스가 허용하는 것보다 더 세밀하게
고르므로, 조각은 Mac plane의 셀 상한(cap)이다. 중성 = 셀의 Mac 중성들의 AND, 종성 = 셀의 Mac 종성들의 AND, 초성 = 각 음절의 나머지(Mac 초성에
공유 중성이 빠뜨리는 초성 고유의 획을 더한 것. 잔여 픽셀로 보고된다)이다. `search_classes`는 어떤 KS 음절도 정확하지 않게 되지 않고 잔여 픽셀이 더해지지 않는 동안(또는 개수가 12를 넘을 때까지) 초성과 종성
클래스를 병합한다.
`fit_limits`는 표에 32 / 24 / 16개보다 많은 벌이 필요할 때 개별 자모를 클래스 사이에서 옮긴다. 벌: 영역(초성
클래스 / 모음 / 종성 클래스)별로 셀의 부분 행들이 일치하는 곳에서 병합된다(`cluster`). KS 밖의 8,822개 음절은
외삽한다. 음절의 각 셀이 KS 음절을 담고 벌이 KS 데이터에서 그 자모를 확정하면 "regular", 아니면 "guess"이다(어떤 KS 음절도 닿지 않는 셀은
가장 가까운 관측 셀의 벌을 취하고, 벌에 없는 자모는 가장 가까운 문맥의 평범한 Mac 글리프로 채운다). 외삽된 음절은 Mac의 출력이 아니다.

**direct 모드(기본, `--mode direct`).** 외삽 없이 Mac의 구조 자체를 쓴다. 조각이 Mac 슬롯인 JMAP 블록(JSET 버전 3,
명세 [SVF 명세](../../spec/SVF.ko.md)의 "자모 세트 폰트 (플래그 비트 1)")이다(`direct_jmap`). plane별로 슬롯 순서대로(초성, 중성, 종성.
두 plane에서 참조되는 슬롯은 거부된다), `--no-dedup`이 아니면 한 plane의 바이트 단위로 같은 비트맵은 하나로 접히고(plane을 가로지르지는 않는다),
KS 음절마다 항목이 하나(필드 = plane 안의 조각, 0 = plane 없음)이며, 한 plane짜리 호환 자모는 자기 종류 plane의 조각으로, plane이 둘 이상인 호환 자모는 U+3131 + k에 통째로 저장된다.
2,350개 KS 음절과 51개 호환 자모만 합성된다(다른 음절은 단순한 누락 글리프이다). `--with-jset`은 위와 같이 외삽된
JSET도 도출해(`--classes` 또는 탐색) JMAP 폴백으로 저장하므로(`--jset-version`이 여기에 적용되고, 조각은
JMAP의 것보다 위에 번호가 매겨지며 호환 항목은 비어 있다) 11,172개 전부가 합성된다(실제 Mac 페이스에 대한 `--with-jset`의 크기는 측정되지 않았다). JMAP 블록(폴백 포함)은
65,534바이트 이내여야 한다. `--mode derived`는 위 방법 절의 외삽된 페이스를 쓰며, direct 모드 이전에 도구가 쓰던 것과
바이트 단위로 같다. `verify`는 모드를 페이스에서 가져오며(direct 페이스는 `--classes`가 필요 없다) Python에서, 그리고 `--svfdump`가 있으면 C 리더에서(`-DSVF_JMAP=1`로 빌드) `macfbit3.Fbit3(fbit, htbl).compose`의 모든 코드(2,350 + 51)를 비교한다. `build`의 보고서에는 `mode`, `jmap`(블록 바이트),
`pieces`(plane 조각), `fallback_pieces`, `pieces_as_slots`(참조된 Mac 슬롯당 plane 조각 하나), `fallback`
(바이트)이 추가된다. `verify_direct`는 LIST 페이스를 거부하며(`verify: a LIST face (JSET version 3 flag 0x08) is not a direct-mode face`. 여기의 빌더는 plane 전용이다) `non_ks_present`(페이스에 조각이 있는 KS 밖 음절)를 보고하고, C 검사는
`non_ks_ink`(셀에 잉크가 있는 것들)를 보고한다. `--sheets` / `--name`은 `--mode derived`에 속하며 direct는 이를 거부한다.

**실제 입력을 사용하는 선택적 테스트.** `tools/test_macfbit_svf.py`의 `RealFaces` 클래스는 `SVF_MAC71_INPUTS`가 `Seoul12`, `AppleGothic12`, `AppleGothic24`, `AppleMyungjo12`, `AppleMyungjo24`를 `<Name>.fbit`(디코딩된
'fbit' 리소스)와 `<Name>.htbl1`(InputBackSupport 'HTBL' 1. 모든 페이스에 같은 파일)로 담은 디렉터리를 가리킬 때 다섯 페이스를 실행한다. 직접 디코딩한 리소스로 채운다. 각
폰트의 리소스 포크에서 'fbit' 리소스(`python3 tools/macfbit3.py fbit FORK OUT`)와 InputBackSupport의 'HTBL' 1 리소스를 쓴다.

```sh
DST=/path/to/mac71-inputs; mkdir -p "$DST"
for n in Seoul12 AppleGothic12 AppleGothic24 AppleMyungjo12 AppleMyungjo24; do
  python3 tools/macfbit3.py fbit "/path/to/forks/$n.rsrc" "$DST/$n.fbit"; cp /path/to/HTBL1.bin "$DST/$n.htbl1"; done
SVF_MAC71_INPUTS=$DST python3 -m unittest tools.test_macfbit_svf.RealFaces
```

**출력.** SVFN v3, 1 bpp, 셀 h x h(12 또는 24), ascent h - h/6, JSET 플래그. 조각은 U+F0000 + n에 있다. 호환
자모는 Mac 글리프가 자기 자연 표의 조각이면 호환 조각으로, 아니면 통째로 저장된다. Latin은
글리프별 dy를 가진다(셀보다 넓은 글리프는 셀 안으로 밀어 넣으며, 기록된다). `--report`는 JSON(클래스, 벌, JSET v1과 v2의 크기,
외삽 개수, 검증)을 쓴다. `--sheets`는 PNG 시트(Mac 대 페이스 대 XOR, KS 1x/3x,
외삽 샘플, 조각. PIL 필요)를 쓴다.

**사용법.**
`python3 tools/macfbit_svf.py analyse FBIT HTBL1 [-o OUT.json]`
`python3 tools/macfbit_svf.py build FBIT HTBL1 -o FACE.SVF [--mode direct|derived] [--no-dedup] [--with-jset] [--classes OUT.json] [--latin SUITCASE.rsrc] [--latin-size N] [--report R.json] [--sheets DIR] [--name P] [--jset-version 1|2|auto] [--jset-big]`
`python3 tools/macfbit_svf.py verify FACE.SVF FBIT HTBL1 [--classes OUT.json] [--svfdump PATH ...]`

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--mode direct\|derived` | direct | Mac 구조의 JMAP 페이스(KS만), 또는 외삽된 JSET 페이스 |
| `--no-dedup` | 중복 제거 켜짐 | direct: plane의 서로 다른 비트맵마다 하나가 아니라 Mac 슬롯마다 조각 하나 |
| `--with-jset` | 꺼짐 | direct: 도출된 JSET이 JMAP 폴백이 된다(11,172개 음절 전부 합성된다) |
| `--classes FILE` | 탐색 | `analyse` JSON의 `lc` / `tc`를 쓴다(derived, `--with-jset`, derived 페이스의 verify) |
| `--latin FILE`, `--latin-size N` | 없음, 셀 크기 | 패밀리의 'NFNT' 스트라이크에서 가져오는 ASCII |
| `--jset-version 1\|2\|auto` | 1 | JSET 블록 버전(`jamoset.pack_jset`. direct: `--with-jset` 폴백의 것. auto = `jamoset.choose_jset_version`) |
| `--jset-big` | 꺼짐 | derived와 `--with-jset`: 19 x 28 클래스까지 탐색하고 128 / 128 / 64 벌에 맞춘다. JSET은 `big=True`로 쓰인다 |
| `--svfdump PATH` | 없음 | C 렌더러의 음절도 함께 비교한다(`c/tests/svfdump.c`). 반복 가능 |

`analyse`와 `build`의 `-o`는 `--out`으로도 지정할 수 있다.

**내부 모듈.** `jamoset`, `macfbit3`. **서드파티.** `--sheets`에만 PIL. **테스트.** `tools/test_macfbit_svf.py`(합성 fbit / HTBL / NFNT 픽스처).

### `tools/svf_synth.py`

**목적.** `jamoset.write_svfn`으로 만든, C 렌더러 테스트용 합성 SVFN 페이스를 쓴다.

**상태.** 테스트/지원 전용.

**입력.** `--marks`를 뺀 모든 종류에서 `--from`은 유효한 자모 세트 페이스이다.

**출력.** 합성 SVFN 페이스: 깨진 JSET 블록(잘못된 종류 하나)을 가진 자모 세트, JMAP(JSET
버전 3) 블록을 가진 유효한 페이스 또는 깨진 것, 8 bpp 페이스, 또는 16 px 1 bpp 플래그 비트 2 marks 페이스.

**사용법.** `python3 tools/svf_synth.py (--jset-bad KIND | --reencode | --jset-variant V | --jmap-variant V | --jmap-bad KIND |
--jset-unused-finset | --jset-cut N | --bpp8 | --marks | --layout-bad KIND) [--from FACE] [--jset-version 1|2] OUT`

`--jset-version`은 쓰이는 모든 JSET의 JSET 블록 버전이며, 동봉된 작성기와 달리 **기본값이 2**이다.
이것은 테스트 도구이고 대부분의 경우가 버전 2 리더와 그 거부를 테스트하기 때문이다. `--jset-bad KIND`는 블록의
규칙 하나를 깨뜨린다. 버전 2 종류는 `lc13`, `tc13`, `ni33`, `nm25`, `nf17`, `length`, `leadclass`, `finset`,
`initset`, `missing_piece`, `magic`, `version`, `version4`, `short`, `na_over`, `reserved`, `pad_bits`,
`alias_no_presence`, `abase_over`, `alias_blank`, `missing_alias_piece`, `base_wrap`, `compat_set_over`,
`compat_slot_blank`, `compat_bits56`과 `compat_*_bit7` 종류이다. `--jset-version 1`이면 버전 1 종류는
`lc13`, `tc13`, `ni33`, `nm25`, `nf17`, `length`, `leadclass`, `finset`, `missing_piece`, `magic`, `version`, `short`이다.
다섯 개 개수 종류 `lc13` ... `nf17`(`BAD_KINDS_STD`)은 좁은 리더에게만 잘못된 것이다. BIG 리더와
`jamoset.unpack`은 이를 유효한 표로 읽는다. BIG 종류 `lc20`, `tc29`, `ni129`, `nm129`, `nf65`(`BAD_KINDS_BIG`,
두 버전 모두)는 BIG 상한 하나씩을 하나 넘는 것이며 모든 리더가 거부한다
(`python3 tools/svf_synth.py --help`와 모듈 docstring이 각각을 설명한다). `--reencode`는 FACE의 JSET 블록을
`--jset-version`으로 다시 쓴다(1: `pack_v1`, 조각 번호 유지. 2: `pack`, 조각 번호 재부여). `--jset-variant V`는 다른 모양의
유효한 버전 2 블록(`alias`, `bit7`, `overlap`, `limits`, `w0`. 버전 2만)을, 또는 BIG
리더용으로 `limits_big`(19 x 28 클래스, 128/128/64 벌, 별칭 없음: 버전 2에서 29,708 B, `--jset-version 1`이면 47,373 B)과 `limits_big_alias`(같되 모든 슬롯이 별칭. 45,068 B. 버전 2만)를 쓰며, 각각 모든 조각에
글리프가 있다.
`--jmap-variant V`는 `jamoset.jmap_from_tables`로 FACE의 표에서 만든 유효한 JSET 버전 3(JMAP) 블록을 쓴다
(`sparse3`, `sparse4`, `dense3`, `dense4`, `hybrid1`, `hybrid2`(버전 1 또는 2 폴백 위에 16개 예외 음절), `dhybrid1` / `dhybrid2`(dense, 3 / 4바이트 항목, 버전 1 / 2 폴백 위: 34 / 45 KB 영역), `hybrid_big1`, `hybrid_big2`(BIG 폴백), `adv0`, `adv0fb`(JMAP과 그 버전 1 폴백의 advance가 0), `sparse_full`(11,172개 항목 전부를 가진 SPARSE 플래그. `pack_jmap`은 그 개수를 dense로 쓰므로 손으로 조립했다), `blanks`, `pi2047`). `--jmap-bad KIND`는 JMAP 규칙 하나를 깨뜨린다(23개의 `JMAP_BAD_KINDS`. 각각의 규칙은 모듈
docstring이 알려 준다. `jmap_missing_piece`와 `jmap_region_max`는 블록은 유효하되 리더에서 조각 글리프
규칙과 65,534바이트 영역 상한에 실패한다. `v2_as_v3`는 그 필드가 처음 깨뜨리는 규칙이며 NEODG16G에서는 R3이다).
LIST 변형과 종류는 별도의 목록이다(`LIST_VARIANTS`, `LIST_BAD_KINDS`. `JMAP_VARIANTS`와 `JMAP_BAD_KINDS`는 15개와 23개 이름을 유지하며 `--jmap-variant` / `--jmap-bad`는 둘 다 받는다). `--jmap-variant list1`(38개 항목, s = 0, 300, ..., 11,100: 폴백 자체와 다른 온전한 셀과 재조합. 원본 자신의 폴백 버전을 advance 16으로 다시 인코딩한 것 위), `list2`(버전 2 폴백, 조각 번호 5, 3, 9, ... 재부여), `list_nofb`(항목 하나, 폴백 없음), `list_blank`, `list_zero`, `list_compat`, `list_max`(255개 항목, 키 0과 11,171, 폴백 없음, 2,158바이트), `list_big`(`limits_big` 표 위). `--jmap-bad`는 22개의 `jlist_*` 종류를 받는다. `list1`의 바이트 편집(`jlist_short_nofb`, `list_nofb`의 `jlist_length`)이며 각각 `unpack_jmap`의 규칙 하나(R1, L2, L3, R4, L6. 모듈 docstring이 이름을 알려 준다)를 깨뜨린다. 단 `jlist_field_noglyph`, `jlist_field_fffe`, `jlist_compat_noglyph`(`parse_svfn`이 페이스를 나쁜 것으로 표시한다)와 `jlist_region_max`(헤더 JSET 크기 0x10000)는 예외이다.
둘 다 `--jset-version`을 무시하고, JSET 표가 있는 FACE(그 자체로 JMAP 페이스는 아님)가 필요하며, 조각 글리프의 dy를 버린다(plane은
dy 없이 쓰인다). 3바이트 종류는 4바이트 블록을 주는 FACE를, 4바이트 종류는 3바이트 블록을 주는 FACE를 거부한다(명확한 오류).
`sparse4`/`dense4`는 세 plane 모두를 255 너머까지 패딩하고 패딩된 조각을 인덱스 256부터 지명한다.
`pi2047`은 손으로 만든다. `hybrid1`은 JMAP 호환 항목 하나를 비워 폴백이 답하게 한다. `--from FACE`는 `--marks`를 뺀 모든 종류에 필요하다. `--profile P` / `--units R,W,T,O`와 `--box`는
v3 레이아웃을 고른다(기본: `default` 프로파일. `--layout-bad`와는 함께 쓸 수 없다). 기본 출력 경로는 없다.

**내부 모듈.** `jamoset.py`. **서드파티.** 없음. **테스트.** `tools/test_c_renderer.py`.

---

상위: [도구 목차](../tools.ko.md) · 다음: [페이스 변환과 내보내기](face-transforms.ko.md)
