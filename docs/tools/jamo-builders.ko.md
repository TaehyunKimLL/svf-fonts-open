[English](jamo-builders.md) | **한국어**

# 자모 세트 빌더와 맞춤 모듈

상위: [도구 목차](../tools.ko.md) · 이전: [페이스 변환과 내보내기](face-transforms.ko.md) · 다음: [학습 분리·채우기·병합·예외 도구](jamo-hybrid-and-patch.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 자모 세트 빌더

### `tools/jamoset.py`

**목적.** DOS 시대 원본 폰트에서 자모 세트 SVF(플래그 비트 1과 JSET 블록)를 만들거나, 조각을 아웃라인 폰트나 기존의
완성형 페이스에 맞춘다. SVFN v3도 쓰고(`write_svfn`, `pack_svfn`, `--profile`, `--box`) 읽으며(v2 페이스는 변환 안내
메시지와 함께 거부된다, `tools/svf2to3.py`), JSET 블록을 묶고 풀며, 검사를 위해 음절을 합성한다.

**상태.** 범용이다. 게임 전용 벌 체계(SAGA IHNM, hanterm, Dokkaebi 프린터, Kyra LoK, Mac
HangulTalk, HWP 1.x)의 이름을 갖지만 특정 게임에 묶여 있지 않다.

**입력.** 모드에 따라 다르다.
- 자체 파서로 읽는 DOS Johab 원시 폰트: 원시 8x4x4(`844`, 16/24/40/48 px, 11520/11522/25920/72000/103680/15584
  바이트), 10x4x4(`1044-san`, 12800바이트), 6x2x1(`621`, 6144바이트, 바이트 열 순서), HBIOS/Taebaek 24x30
  (`844-hbios24`, 243900바이트), SAGA IHNM(`844-ihnm`), Kyra `MK15.BIT`(11550바이트), Dokkaebi 프린터
  `HANGUL16/24.FNT`(15360/34560, 열 우선)와 `HANGUL40/48.FNT`(176000/253440);
- `ENCODING`이 johab-1 글리프 번호인 hanterm BDF(`hanterm-johab`). 정규식 리더로 파싱한다. hanterm johab844-1 BDF(`hanterm-844`:
  글리프 360개, `ENCODING` = DOS 8x4x4 순서의 글리프 번호. 같은 리더로 읽고 `844` 표로 조합한다);
- Mac HangulTalk 1.0 `fbit` 리소스 포크(`mac-fbit-45sets`). 원시 리소스 맵에서 파싱한다;
- HWP 1.x `HANGUL.SFT` / `HANGUL1/2/3.PFT`(`hwp1`, `--face 0..2`): JSET 표는 그 페이스에 대한 HWP.EXE 자체의 규칙이며 `hwpfont.py`를
  통해 읽는다. HWP 3.0 `HAN16_*.FNT`(`844-hwp3`: 음절 2,350자 뒤의 360개 조각으로 이루어진 8x4x4 벌 체계);
- `rawcarve.py` compose 명세가 설명하는 모든 폰트(`spec`, `--spec SPEC.json` 또는 내장 `spc1500`, `sambo-elite`): 위치 인자 파일은 명세의
  오프셋이 가리키는 바이트이고, JSET은 명세 자신의 규칙 그대로다(정확);
- `--eng` 원시 8x16 DOS 영문 폰트(2048 또는 4096바이트), 16x16 영문 폰트(8192바이트: 2바이트 16행짜리 글리프 256개,
  `rawcarve.py eng --width 16`이 쓰는 것. 전진 폭은 0-9, A-Z, a-z 잉크의 오른쪽 끝에 그들의 가장 작은 왼쪽 여백을 더한 값(잉크가 없으면 16), 또는
  `--eng-advance`), 또는 HBIOS 12x24(15360) / PFT 12x24(12288) / Taebaek PFT 20x40(30720, GASCII40) / 24x48(49152, GASCII48), 또는 HWP 영문 폰트: HWP 1.x `ASCII.SFT`(8x16) / `ASCII.PFT`(14x24, 전진 폭 14. 여섯 페이스 중 `--eng-face`) 또는 HWP 3.0 `ENG*.FNT`(8x16, 12x24, 20x40). 헤더로 알아본다;
- `--base` SVFN v3 페이스(음절이 아닌 글리프를 유지한다. v2 페이스는 변환 안내 메시지와 함께 거부된다(`tools/svf2to3.py`));
- `--from-ttf` 아웃라인 TTF/OTF. 1 bpp `mono` 대상은 freetype-py로, 2 bpp와 `--binarize threshold|ridge`는
  fontTools(`jamoaa.py`를 통해)로 읽는다;
- `--from-svf` 완성형 1 bpp SVFN v3 페이스(v2 페이스는 변환 안내 메시지와 함께 거부된다(`tools/svf2to3.py`)).

**출력.** SVFN v3 자모 세트 페이스(플래그 비트 1, 메트릭이 있으면 비트 0도). 기본은 1 bpp이고 `--bpp 2`이면 2 bpp이다.
조각은 `U+F0000 + n`에 있으며, `--from-ttf`/`--from-svf`는 ASCII 글리프도 담는다. `--blank-compat`는 대신 기존 자모 세트를
다시 쓴다.

**사용법.**

    python3 tools/jamoset.py SOURCE --layout LAYOUT -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --from-ttf FONT --size N -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --from-svf FACE.SVF -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --blank-compat FACE.SVF -o OUT.SVF

옵션(기본값은 괄호 안). **모드** 열은 옵션이 어느 모드에 속하는지 나타낸다. `source`(위치 인자로 주는 DOS Johab,
hanterm BDF, Kyra `.BIT`, Dokkaebi FNT, HWP 3.0 HAN16 FNT 파일), `mac-fbit-45sets`(위치 인자로 주는 Mac HangulTalk `fbit`
리소스 포크. 독자적인 모드로, `--from-*`, `--eng`, `--base`를 받지 않는다), `hwp1`(위치 인자로 주는 HWP 1.x 한글 파일. 독자적인
모드로 `--from-*`는 받지 않고, `--eng`와 `--base`는 `source`처럼 받는다), `--from-ttf`, `--from-svf`, `--bpp 2`
(`--from-ttf`와 함께일 때만), `--blank-compat`. 모드에 나열되지 않은 옵션은 결과에 적용되지 않을 수 있다. 다만 `--eng`와 `--base`처럼 사용 전에 읽는 입력은 잘못된 파일이면 오류가 날 수 있다.
단, 표에 "refused"라고 적힌 경우는 예외이다.

| 옵션(기본값) | 모드 | 의미 |
|---|---|---|
| `--layout` (필수) | 모든 모드 | 벌 체계: `1044-san`, `621`, `844`, `844-hbios24`, `844-hwp3`, `844-ihnm`, `dkb-printer-12x4x4`, `dkb-printer-7x2x2`, `hanterm-844`, `hanterm-johab`, `hwp1`, `kyra-lok`, `mac-fbit-45sets`, `spec`, `adaptive[:NI,NM,NF]`. `adaptive`는 `--from-ttf` 또는 `--from-svf`가 필요하다. `mac-fbit-45sets`와 `hwp1`은 독자적인 모드이다(위치 인자 파일이 `fbit` 리소스 포크, HWP 1.x 한글 파일) |
| `--face N` (0) | `source`, `hwp1` | Dokkaebi 프린터 폰트의 서체(0 또는 1), HWP 1.x 한글 파일의 페이스(0, 1, 2) |
| `--eng FILE` (없음) | `source`, `hwp1`, `--from-ttf`, `--from-svf` | ASCII용 원시 8x16 영문 폰트(2048 또는 4096바이트; 12x24, 20x40, 24x48 페이스와 위의 HWP 영문 폰트도 읽는다). `--bpp 2` 및 `mac-fbit-45sets`와 함께면 거부된다 |
| `--spec SPEC.json\|spc1500\|sambo-elite` (없음) | `spec` | 위치 인자 파일의 `rawcarve.py` compose 명세(JSON 파일, 또는 내장 `spc1500`, `sambo-elite`: 이 이름은 언제나 내장 명세이고, 그 이름의 파일은 `./spc1500`으로 준다). 명세가 이름 붙인 초성 조각 벌마다 JSET 초성 벌 하나(`novowel` 벌이 먼저), 중성 표마다 중성 벌 하나(`nofinal`, `final`, 그리고 초성 부류를 둘로 만드는 `*_kk` 표), 종성 조각 벌마다 종성 벌 하나, 종성 부류 둘. 다른 배치와 함께 주면 거부한다 |
| `--eng-advance N` (없음) | `--eng`가 있는 곳 | 16x16, 12x24, 20x40, 24x48 영문 폰트의 `--eng` 글리프 전진 폭(1..255. 전진 폭이 8인 8x16 폰트에는 거부한다) |
| `--eng-face N` (0) | `--eng`가 있는 곳 | `--eng`로 준 HWP 1.x `ASCII.SFT` / `ASCII.PFT`의 페이스(0..5: HWP 메뉴의 명조, 고딕, 위첨자, 아래첨자, 이탤릭, 필기체) |
| `--base FILE` (없음) | `source`, `hwp1`, `--from-ttf` | 음절이 아닌 글리프를 유지하는 SVFN v3(같은 셀, 1 bpp). `--from-svf`는 무시한다(입력 페이스가 base이다). `--bpp 2` 및 `mac-fbit-45sets`와 함께면 거부된다 |
| `-o`, `--output` (필수) | 모든 모드 | 출력 경로 |
| `--profile NAME` (`default`), `--box x\|y\|full` (프로파일의 값) | 모든 모드 | 출력의 SVFN v3 레이아웃 프로파일과 잉크 상자 정책(`svf2to3.py` 참고) |
| `--jset-version 1\|2\|auto` (1; `--blank-compat`: 입력의 값) | 모든 모드 | 쓰는 JSET 블록의 버전(아래 "JSET 버전" 참고) |
| `--jset-big` (꺼짐) | 모든 모드 | 표준 한계(12 x 12 클래스, 32/24/16 벌)를 넘어 BIG 한계(19 x 28 클래스, 128/128/64 벌)까지 허용한다(리더에 `SVF_JSET_BIG`가 필요하다). 표준 한계 안의 출력은 이 옵션이 있든 없든 같다("JSET 버전" 참고) |
| `--advance N` (없음) | `source`, `mac-fbit-45sets`, `hwp1`, `--from-ttf`, `--from-svf`, `--bpp 2` | 합성된 음절의 전진 폭(JSET advance 바이트. 레이아웃의 값, 0 = 셀 폭) |
| `--ascent N` (없음) | `source`, `mac-fbit-45sets`, `hwp1` | SVF의 기준선 행(12x24, 14x24, 20x40, 24x48 페이스는 `--eng` 페이스의 기준선, 그 외에는 셀의 7/8). 맞춤 모드는 맞춘 페이스에서 가져오므로 무시한다 |
| `--embolden` (꺼짐) | `source`, `mac-fbit-45sets`, `hwp1` | 모든 조각과 ASCII 글리프를 오른쪽으로 1 px 민 자기 자신과 OR한다. 맞춤 모드는 무시하고, `--bpp 2`와 함께면 거부된다 |
| `--symbols` (꺼짐) | `source`, `mac-fbit-45sets`, `hwp1`, `--bpp 2` | U+2026과 U+25A1을 추가한다. 1 bpp `--from-ttf`/`--from-svf`는 무시한다 |
| `--check` (꺼짐) | `source`, `mac-fbit-45sets`, `hwp1`, `--from-ttf`, `--from-svf`, `--bpp 2` | 출력에서 11,172개 음절 전부를 합성해 검증한다(16 px의 `844`와 `844-hwp3`는 `johab844.py`와도, `hwp1`은 `hwpfont.py`의 HWP 규칙과도 비교해 `hwp1: 11172 syllables identical to the HWP 1.x rule (hwpfont.py)`를 출력한다. `spec`은 모든 음절을 `rawcarve.py compose`와도 비교해 `all 11172 syllables identical to rawcarve.py compose`를 출력한다) |
| `--from-ttf FONT` (없음) | mode | 조각을 `--size`에서의 아웃라인 폰트 음절에 맞춘다 |
| `--from-svf FACE.SVF` (없음) | mode | 1 bpp 완성형 SVFN 페이스를 분해한다(다른 bpp는 거부된다) |
| `--size N` (없음) | `--from-ttf` | 픽셀 크기 |
| `--cell WxH` (없음) | `--from-ttf` | 셀(기본 `SIZExSIZE`) |
| `--baseline N` (없음) | `--from-ttf` | 기준선 행(기본: 잉크 상자 중앙) |
| `--present-only` / `--no-present-only` (켜짐) | `--from-ttf` 1 bpp `mono` | 폰트가 그리는 음절만 맞출지, `.notdef`도 맞출지. `--binarize threshold\|ridge`는 그려진 음절만 맞추며 `--no-present-only`를 거부한다. `--bpp 2`와 함께면 거부된다 |
| `--blank-compat FACE.SVF` (없음) | mode | 온전한 글리프가 있는 호환 자모는 그 글리프에 맡기도록 자모 세트를 다시 쓴다 |
| `--mask-font FONT\|없음` (별칭 `--mask`) | `--from-ttf`, `--from-svf` 1 bpp | OpenType `ljmo`/`vjmo`/`tjmo`가 있는 마스크 폰트. 기본은 `$JAMOSET_MASK_FONT` 또는 freetype/uharfbuzz를 import할 수 있을 때 동봉된 NotoSansKR, 그렇지 않으면 자유 조각 |
| `--mask-radius N` (auto) | `--from-ttf`, `--from-svf` 1 bpp | 마스크 팽창(1은 16 px까지, 2는 24까지, 그 이상은 3) |
| `--passes N` (12) | `--from-ttf`, `--from-svf`, `--bpp 2` | 좌표 하강(coordinate-descent)의 최대 패스 수 |
| `--pylib DIR` (없음) | `--from-ttf`, `--from-svf`, `--bpp 2` | freetype과 uharfbuzz가 있는 디렉터리(`$JAMOSET_PYLIB`도 가능) |
| `--report FILE.json` (없음) | `mac-fbit-45sets`, `--from-ttf`, `--from-svf`, `--bpp 2` | 품질 보고서를 쓴다 |
| `--bpp {1,2}` (1) | `--from-ttf` | 2 = 안티앨리어싱된 조각(fontTools 필요) |
| `--aa-refine N` (2) | `--from-ttf --bpp 2` | 레벨 오차 개선 패스(0 = 중앙값만) |
| `--binarize {mono,threshold,ridge}` (mono) | `--from-ttf` 1 bpp | FreeType 모노크롬, 정확한 면적 커버리지, 또는 그것에 희미한 능선을 더한 것(fontTools) |
| `--threshold F` (0.5) | `--from-ttf --binarize threshold\|ridge` | 커버리지 컷 |
| `--clean` / `--no-clean` (auto) | `--from-ttf`, `--from-svf`, `--bpp 2` | 노이즈 정리(`--bpp 2`와 `--layout adaptive`에서는 켜짐, 그 외에는 꺼짐) |

**JSET 버전.** 버전 1은 일반 빌더의 기본값이다(`svf_synth.py`는 테스트용으로 기본값 2를 쓴다). 버전 2(compact)는 메모리가 제한된 대상을 겨냥한 빌드와
팩용이다([SVF 명세](../../spec/SVF.ko.md), "버전 2를 쓸 때"). `--jset-version`은 `1`, `2`, `auto`를 받는다. `auto`는 페이스의 버전 1
블록이 버전 2 블록보다 `JSET_V2_MIN_SAVING`(1,024)바이트 이상 크면 버전 2를 쓰고, 아니면 버전 1을 쓴다. 같은 플래그가
`jamovec.py render`와 `svf2to3.py`에도 있다. `jamoaa.py`(라이브러리)는 빌더의 `jset_version` 인자로 받으며, `jamoset.py --bpp 2`가 이를
넘긴다. `jamovec.py`는 `pack_jset`을 직접 호출한다.
라이브러리로서 `jamoset.py`에는 다음이 있다. `pack(tables, big=False)`(버전 2 블록. `Packed(block, piece_map)`로 반환되며, 맵은
조각 번호를 다시 매긴다: 처음 보면 새 번호, 나중에 보면 별칭), `pack_v1(tables, big=False)`(버전 1 블록), `pack_jset(tables,
version, big=False)`(1, 2 또는 `"auto"`. 같은 `Packed`이며 버전 1은 항등 맵), `choose_jset_version(tables, big=False)`(`auto`가 고르는 것),
`renumber_glyphs(glyphs, piece_map)`(글리프 딕셔너리나 리스트의 plane-15 코드 포인트에 맵을 적용하므로 블록과 글리프가
어긋날 수 없다), `jset_size(...)`(버전 2 크기), `jset_line(face_bytes)`(버전과 두 크기), 그리고
`unpack(block)`. `unpack`은 **두** 버전을 모두 읽고(BIG 개수도 항상) 어느 쪽이든 같은 `Tables`(슬롯별로 풀어낸 조각 목록.
빈 슬롯은 `BLANK`, 호환은 51개 조각 번호)를 돌려준다. SVF Maker는 실행하는 경로에 추가 플래그로 `--jset-version 1|2`를 넘기며,
넘기지 않으면 업로드된 자모 세트 페이스는 블록의 버전을 그대로 유지한다.

**BIG (`--jset-big`).** JSET 한계는 `jamoset.JSET_LIMITS`이다. 표준은 12 x 12 클래스, 32 / 24 / 16 벌이고, BIG은 19 x 28 클래스,
128 / 128 / 64 벌이다(가장 큰 블록: 버전 1은 47,373바이트, 버전 2는 NA = 0일 때 29,708, 모든 슬롯이 별칭이면 45,068).
`unpack`은 항상 두 행을 모두 읽는다. 작성기(`pack`, `pack_v1`, `pack_jset`, `pack_fallback`, 그리고 `--jset-version`이 있는 모든 CLI인 `jamoset.py`,
`jamovec.py render`, `svf2to3.py`. `jamoaa.py`는 `jset_big`)는 표준 행을 넘는 표를 `--jset-big` / `big=True` 없이는
`JSET {name} {v} is not 1..{hi} (--jset-big allows 19 x 28 classes, 128/128/64 sets)`라는 메시지로 거부한다. `svf2to3.py`는 이 규칙을 재인코딩뿐 아니라 v2 블록(또는 JMAP 영역의 폴백)의 그대로 복사에도 적용한다. `jamoset.py --layout adaptive`와 `jamovec.py`의 `--jset-big`는 BIG 표를 쓰는 것만 허용할 뿐이며, 적응형(adaptive) 탐색 한계는 이로 인해 넓어지지 않는다(`--adaptive` / `--class-limit`를 따른다). `jamomerge.py`와 `jamofill.py`에는 그런 옵션이 없으며 BIG 표를 거부한다. `jamofill.py`(골격 읽기), `jamomerge.py`(`read_face`), `jamovec.py`(`tables_json`)는 JMAP 또는 LIST 페이스(JSET 버전 3)를 ValueError로 거부한다. 벌 표가 없기 때문이다. 표준 한계 안의 출력은 플래그가 있든 없든
바이트 단위로 같다. `needs_big(tables)`는 표에 BIG이 필요한지 알려 주고, `class_limits(big)`는
(초성, 종성) 클래스 한계를 주며, `jset_line`은 그런 페이스에 ` big=1`을 덧붙인다. `jamoadapt.FORMAT_LIMITS` / `CLASS_LIMITS`는 두 행을 모두 담고
`adapt(..., class_limit=)`는 정수 또는 (초성, 종성) 쌍을 받는다.

**JMAP (JSET 버전 3).** 라이브러리로서 `jamoset.py`는 [SVF 명세](../../spec/SVF.ko.md)("버전 3: 매핑 테이블 (JMAP)")의 매핑 표 블록도 읽고 쓴다.
`Jmap`(advance, plane 개수 `pi`/`pm`/`pf`, `entries` 음절 인덱스 -> plane 인덱스, `block_compat`, 유효한 `compat`, `fallback` Tables, `pieces(cp)`), `jmap_size(ns, four, sparse,
fallback_len)`, `pack_jmap(jmap, fallback_block)`(개수가 255를 넘으면 4B, 항목이 11,172개보다 적으면 SPARSE. 한계를 넘거나 65,534바이트를 넘는 것은 거부한다), `unpack_jmap(block)`(규칙 R1-R7을 명세의 순서대로. ValueError 메시지는
`JMAP Rn ...`), `jmap_from_tables(tables, syllables, glyphs, pad)`(JSET 페이스에서 plane별로 연속된 조각과, U+F0000 + 번호를 키로 하는 새 조각 글리프. 입력 글리프는 조각 번호 또는 코드 포인트를 키로 쓸 수 있다. 페이스의 글리프 딕셔너리 전체가 통하며 낮은 키는 무시된다), 그리고
`shift_pieces(tables, delta)`(모든 조각 번호를 올린 사본. JMAP 폴백은 PI+PM+PF 이상의 조각을 지정해야 하며,
`pack_jmap`은 겹침을 거부한다). `pack_fallback(tables, version, base=0, big=False)`는 JMAP 폴백으로 쓰도록 주어진 조각 번호(에 `base`를 더한 것)를 유지하는 버전 1 또는 2 블록을 쓴다. 버전 2는 각 행을 첫 조각에서 시작해 탐욕적으로 걸으며, 하나씩 증가하는 슬롯은 새 조각으로 저장하고 그 밖의 그려진 슬롯은 모두 별칭으로 저장하므로(가장 긴 연속 탐색이 아니다) `pack`의 것보다 크다. `renumber`, `pack_v1`, `pack`, `pack_jset`, `choose_jset_version`은 `Jmap`을 거부한다
("a JMAP block has no set tables"). `blank_compat`와 `blank_whole_compat`는 JMAP 자체의 호환 항목과 폴백의 호환 항목을 비운다(`blank_compat`는 그 결과 폴백이 바뀌었으면 `fallback_block`을 같은 버전과 번호 체계로 `pack_fallback`으로 다시 인코딩한다(BIG 폴백은 `--jset-big` 여부와 관계없이 자신의 크기로 다시 인코딩되므로 `jamoset.py --blank-compat`는 이를 보존한다). `blank_whole_compat`는 JMAP의 모든 조각을 유지하고 벌 표의 쓰이지 않는 조각만 버린다). LIST 모드(플래그 0x08): `Jmap(..., list_mode=True)`는 `entries`를 음절 인덱스 -> 하나의 공유 풀에 있는 조각 번호 셋(BLANK = 없음. `pi`/`pm`/`pf`는 0)으로 유지한다. 상수 `JMAP_FLAG_LIST`, `JMAP_LIST_MAX`(255), `JMAP_LIST_ENTRIES`(118), `JMAP_LIST_ENTRY`(8). `jmap_size(ns, four, sparse, fallback_len, list_mode)`. `pack_jmap`은 list-mode `Jmap`에 대해 LIST를 쓰고(겹침 거부 없음, 255개 항목 초과는 SPARSE 힌트와 함께 거부), `unpack_jmap`은 그것을 읽으며(규칙 R1', L2, L3, R4, L6. L5/L7은 `parse_svfn`의 사용 가능 규칙이다) `jset_line`은 `list=1`을 출력한다. `unpack`은 버전 3 블록에 `Jmap`을 돌려주며, `pieces_of`, `used_pieces`, `compose`, `jset_line`(`jset=v3 jmap=BYTES ns=NS fallback=v1|v2|없음`, 폴백에 BIG이 필요하면 이어서 ` big=1`)이 이를 받는다. `jmap_list(f, exceptions, compat=None, jset_version=None, fallback=True, advance=0)`는 파싱된 자모 페이스 `f` 위에 LIST를 만든다. `exceptions`는 음절 인덱스(0..11171)를 1-3개의 조각 번호(BLANK로 채움) 또는 온전한 셀(바이트, 묶인 행)에 대응시키고, `compat`는 호환 인덱스(0..50)를 조각 번호 하나 또는 온전한 셀에 대응시킨다(나머지 k는 BLANK로 남아 폴백으로 간다). 온전한 셀은 페이스의 가장 높은 U+F0000 + n 코드 포인트보다 위의 번호를 가진 새 조각이 된다(음절은 s 오름차순, 그다음 호환은 k 오름차순). 0xFFFF에 이르게 되는 번호는 거부된다. `fallback`이 켜져 있으면 페이스의 JSET(버전 1 또는 2)이 그대로 폴백으로 유지되고(`jset_version`이 다르면 번호를 유지한 채 `pack_fallback`으로 다시 인코딩된다) LIST advance는 그 advance 바이트이며 `advance`는 무시된다. `fallback=False`는 폴백 없이 `advance`로 LIST를 만든다. 필드는 BLANK(0xFFFF)일 수 있다(BLANK 번호로 준 호환은 주지 않은 것을 뜻한다). 페이스에 글리프가 없는 조각 번호는 거부된다. 255개 초과 항목, 버전 3 원본(`fallback=False`여도), `fallback=False`와 함께 준 `jset_version`, 쓸 수 있는 JSET이 없는 페이스(`fallback=False`가 아니면), 범위를 벗어난 s 또는 k, 셀도 아니고 1-3개 조각의 목록도 아닌 값, 크기가 잘못된 셀을 거부한다. `(Jmap, {cp: cell})`을 돌려주며, 호출자가 `pack_jmap(jm, jm.fallback_block)`을 쓴다. `jamoset.py`에는 JMAP을 쓰는 옵션이 없고, `jamoexc.py build`가 LIST를 쓴다.

**내부 모듈.** `johab844.py`(844 동일성 검사용), `hwpfont.py`(`hwp1`, `844-hwp3`, HWP 영문 폰트), `rawcarve.py`(`spec`), `jamoaa.py`, `jamofit.py`,
`jamoadapt.py`. **서드파티.** fontTools(`--bpp 2`, `--binarize threshold|ridge`, `--clean` 윤곽 도너용), freetype-py와
uharfbuzz(마스크 폰트와 1 bpp `mono`의 `--from-ttf`용). 둘 다 선택 사항이다.
없으면 `mono` 아웃라인 맞춤은 실패한다. 자동 마스크는 메시지와 함께 생략되고, 명시적으로 지정한 마스크는 실패한다.

**테스트.** `tools/test_jamoset.py`. `tools/test_hwpfont.py`(`hwp1`, `844-hwp3`, HWP `--eng`). `tools/test_tiles.py`(`spec`: 내장
`spc1500` 명세를 MAME 그리기 코드의 독립된 읽기와, 초성 부류가 둘인 8x4x4 명세를 `johab844.py`와, 자체 모음 순서와 반 셀 벌이 있는
명세. 16x16 `--eng`, `--eng-advance`).

### `tools/jamovec.py`

**목적.** 폰트의 자모를 아웃라인으로 한 번 분리해 마스터 JSON에 담고, 이후 어떤 크기든 다시 맞추지 않고 그것에서
렌더링한다.

**상태.** 범용이다.

**입력.** `master`는 fontTools(`jamoaa.OutlineFace`를 통해)로 TTF/OTF를 읽는다(`--components`는 `glyf`
합성 컴포넌트를 읽는다). `render`는 마스터 JSON을 읽는다.

**출력.** `master`는 JSON 마스터를 쓰고, `render`는 1 또는 2 bpp의 SVFN v3 자모 세트 페이스를 쓴다.

**사용법.**

    python3 tools/jamovec.py master FONT -o MASTER.json [options]
    python3 tools/jamovec.py render MASTER.json --size N -o OUT.SVF [options]

`master` 옵션: `-o`/`--output`(필수), `--adaptive [NI,NM,NF]`(없음. 상수 `32,24,12`),
`--decision-px N`(48), `--class-limit N`(12, 엔진의 한계), `--components`(꺼짐), `--pylib DIR`(없음).
`render` 옵션: `--size N`(필수), `--bpp {1,2}`(2), `--binarize {threshold,ridge}`(threshold),
`--cell WxH`(없음), `--baseline N`(없음), `--symbols`(꺼짐), `--check`(꺼짐), `--profile NAME`(`default`),
`--box x|y|full`(프로파일의 값), `--jset-version 1|2|auto`(1), `--jset-big`(꺼짐), `-o`/`--output`(필수).

**내부 모듈.** `jamoaa.py`, `jamoset.py`, `jamoadapt.py`, `jamofit.py`. **서드파티.** fontTools
(`master`에 필수. 래스터라이저는 자체 것이다).

**테스트.** `tools/test_jamoaa.py`.

## 3. 맞춤 및 분리 모듈(명령줄 없음)

`jamofit.py`, `jamoaa.py`, `jamoadapt.py`는 `jamoset.py`와 `jamovec.py`가 import한다. `jamoseg.py`는
어떤 도구도 import하지 않고 `tools/test_jamoaa.py`만 import한다. 이들 중 `main`을 가진 것은 없다.

### `tools/jamoaa.py`

**목적.** 아웃라인 폰트에서 안티앨리어싱된(2 bpp) 자모 세트를 만든다. 그리고 `jamoset.py --from-ttf --bpp 2`와 `jamovec.py`가 쓰는 공유 아웃라인 래스터라이저/윤곽 로직이다.

**상태.** 범용이다.

**입력.** fontTools로 읽는 아웃라인 폰트(glyf 또는 CFF, 컴포짓 분해). fontTools pen을 통한다.

**출력.** 직접 쓰는 것은 없다. 호출자가 쓰는 커버리지 래스터, 묶인 레벨, 맞춘 조각, 표를 돌려준다.

**명령줄.** 없음. 함수는 `jamoset.main_aa`와 `jamovec.py`가 호출한다.

**내부 모듈.** `jamofit.py`, `jamoset.py`, `jamoadapt.py`(지연 import). **서드파티.** fontTools
(아웃라인 경로에 필수. `--pylib` 또는 `$JAMOSET_PYLIB`로 찾는다).

**테스트.** `tools/test_jamoaa.py`.

### `tools/jamoadapt.py`

**목적.** 맞춘 자모 세트를 위한 적응형(adaptive) 벌 체계. 844에서 시작해 조각을 공유하는 음절들이 서로 어긋나는 곳에서 벌을 쪼개며, 엔진의 JSET 한계(초성 12개와 종성 12개 클래스, 32/24/16 벌)까지 간다.

**상태.** 범용이다.

**입력.** "도너(donor)": `jamoaa.contour_donors`(아웃라인) 또는
`jamoaa.pixel_donors`(비트맵)에서 가져온, 슬롯별로 존재하는 각 음절 자신의 래스터.

**출력.** 표가 매핑을 인코딩하는 `adaptive`라는 이름의 `jamoset.Layout`(파일 없음).

**명령줄.** 없음. `jamoset.py --layout adaptive`와 `jamovec.py --adaptive`를 통해 쓰인다.

**내부 모듈.** `jamoset.py`. **서드파티.** 없음.

**테스트.** `tools/test_jamoaa.py`가 테스트한다(`--layout adaptive` 경우들).

### `tools/jamofit.py`

**목적.** 마스크가 있는 좌표 하강으로 자모 세트 조각을 완성형 1 bpp 음절에 맞추고, 그 맞춤에 점수를 매긴다
(IoU, 1 px 허용 F1, blob과 stray-ink 메트릭).

**상태.** 범용이다.

**입력.** Python 정수("gints")로 된 글리프 래스터. 선택적인 아웃라인 마스크 폰트(OpenType 자모
변형이 있는 NotoSansKR)는 freetype-py로 읽고 uharfbuzz로 셰이핑한다.

**출력.** 맞춘 조각과 품질 수치(파일 없음).

**명령줄.** 없음. `jamoset.py --from-ttf`/`--from-svf`와 `bdfface.py --fill-absent`가 쓴다.

**내부 모듈.** 없음. **서드파티.** freetype-py와 uharfbuzz(선택: 마스크 폰트와
아웃라인 `mono` 대상만 필요로 한다).

**테스트.** `tools/test_jamoset.py`(직접 import한다)와 `tools/test_jamoaa.py`.

### `tools/jamoseg.py`

**목적.** 벡터 자모 분할: 윤곽 그룹화, peer, 영역 클리핑으로 음절의 아웃라인을 초성, 중성, 종성의 아웃라인으로
폰트 단위에서 나눈다.

**상태.** 범용이다.

**입력.** 폰트 단위의 음절 아웃라인(fontTools pen에서).

**출력.** 음절별로 슬롯마다의 닫힌 폴리라인 목록과 각 그룹이 어떻게 결정되었는지(파일 없음).

**명령줄.** 없음. **내부 모듈.** 없음. **서드파티.** 병합된 아웃라인을 클리핑하는 skia-pathops(`pathops`, 선택: 없으면
`load_pathops`가 None을 돌려준다).

**테스트.** `tools/test_jamoaa.py`.

---

상위: [도구 목차](../tools.ko.md) · 이전: [페이스 변환과 내보내기](face-transforms.ko.md) · 다음: [학습 분리·채우기·병합·예외 도구](jamo-hybrid-and-patch.ko.md)
