[English](inspection-and-build.md) | **한국어**

# 검사·문서 그림·빌드·웹 도구

상위: [도구 목차](../tools.ko.md) · 이전: [학습 분리·채우기·병합·예외 도구](jamo-hybrid-and-patch.ko.md) · 다음: [바이너리와 ROM에서 폰트 찾기·잘라 내기](extraction.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 4. 검사와 확인

문서와 에이전트 스킬은 테스트로 검사한다. `python3 -B -m unittest tools.test_tools_doc tools.test_recipes
tools.test_skills`를 실행한다. `tools/test_skills.py`는 `skills/*/SKILL.md`를 읽어 프런트매터, 존재하는 도구 파일,
`jamohybrid.py`와 `jamoset.py`가 정의한 옵션, 해석되는 링크와 앵커, 로컬 절대 경로가 없음을 확인한다. 테스트 파일은
이 문서의 집계 대상이 아니므로 절로 두지 않고 여기서 설명한다.

### `tools/facecheck.py`

**목적.** 페이스 매니페스트와 맵 페이스 검사: 커밋된 모든 페이스의 sha256을 기록하고, 이동 후 매니페스트를 검증하며,
맵이 지명하는 모든 페이스를 찾을 수 있는지 검사한다.

**상태.** 범용이다.

**입력.** git blob(`manifest`), 매니페스트 TSV(`verify`), 맵 파일, 그리고 선택적으로 builtin zip(`mapfaces`).

**출력.** 매니페스트 TSV, 또는 `MISSING`/`CHANGED` 줄과 종료 코드. 폰트는 쓰지 않는다.

**사용법.**

    python3 tools/facecheck.py manifest --git REPO --rev REV --path DIR [--path DIR ...] [--exclude GLOB] [--exclude GLOB ...] -o OUT.tsv
    python3 tools/facecheck.py verify MANIFEST.tsv [--map OLD_PREFIX=NEW_DIR] [--map OLD_PREFIX=NEW_DIR ...]
    python3 tools/facecheck.py mapfaces --maps DIR [--maps DIR ...] --root PREFIX=DIR [--root PREFIX=DIR ...] [--builtin-zip FILE] [--builtin-zip FILE ...]

모든 목록 옵션은 `action="append"`이다. 플래그마다 값 하나를 주고 플래그를 반복한다. `manifest`: `--git`, `--rev`,
`--path`(필수), `--exclude`, `-o`(필수). `verify`: `MANIFEST.tsv`, `--map`. `mapfaces`: `--maps`(필수),
`--root`(필수), `--builtin-zip`.

**내부 모듈.** 없음. **서드파티.** 없음(git, zipfile). **테스트.** `tools/test_facecheck.py`.

### `tools/fontmetrics.py`

**목적.** 저장된 메트릭에서 잉크가 전진 폭을 넘는지 보고한다. 헤더, 관찰된 advance와 잉크 폭을 출력하고,
`bearingX + inkWidth`가 advance를 넘는 글리프를 나열한다.

**상태.** 범용이다.

**입력.** SVFN v3 페이스. `jamoset.parse_svfn`으로 읽는다.

**출력.** 텍스트 보고서(파일 없음).

**사용법.** `python3 tools/fontmetrics.py FACE [FACE ...]`(옵션 없음).

**내부 모듈.** `jamoset.py`. **서드파티.** 없음. **테스트.** 없음.

### `tools/svfline.py`

**목적.** C 렌더러의 줄 그리기를 위한 Python 레퍼런스: UTF-8을 디코딩하고, 체인에서 각 코드 포인트의 페이스를 고르며,
advance, dy, 결합 표시와 함께 한 기준선에 셀을 그리고, 한 줄을 측정한다.

**상태.** 범용이다.

**입력.** SVFN 페이스. `jamoset.parse_svfn`과 엔진의 로드 규칙으로 읽는다(dy 범위는 유효할 때만, 메트릭 표는
맞을 때만, JSET 블록은 풀리고 모든 조각에 글리프가 있을 때만).

**출력.** stdout의 GRAY8 버퍼(`line`) 또는 한 줄 측정값(`measure`). 라이브러리로도 쓰인다. `layout`, `measure`,
`placements`, 그리고 `Target` 변환.

**사용법.**

    python3 tools/svfline.py line W H X Y TEXT FACE...
    python3 tools/svfline.py measure TEXT FACE...

옵션 없음. `TEXT`는 인자의 바이트이며 UTF-8로 디코딩된다(잘못된 부분은 U+FFFD가 되거나, 어떤
페이스에도 없으면 건너뛴다). 라이브러리는 렌더러의 스케일링을 위해 `scale=(num, den)`을 받는다.

**내부 모듈.** `jamoset.py`. **서드파티.** 없음. **테스트.** `tools/test_c_renderer.py`와
`tools/test_web_picker.py`.

### `tools/vesa_lines.py`

**목적.** `c/ports/dos/vesa-lines.txt`(DOS VESA 예제의 색과 줄 표)의 Python 리더이며
그 예제의 오라클이다. 파일의 줄을 그린 뒤 `c/ports/dos/svfvesa.c`의 백 버퍼가 담아야 할 내용이다. 이 파서는 `c/ports/dos/vesa_lines.c`와 일치한다(같은 표, 팔레트, 같은 줄에서의 거부 메시지). 둘을
함께 바꾼다.

**상태.** 특수 목적(DOS VESA 예제).

**입력.** `vesa-lines.txt` 파일(형식은 `c/ports/dos/vesa_lines.h`와 `c/ports/dos/README.md`에 있다)과, `--expect`에서는 그것이 지명하는 페이스의 디렉터리(8.3 대문자 `.SVF` 이름).

**출력.** `--print-table`: `c/tests/vesa-lines-dump`가 출력하는 형태의 파싱된 표와 팔레트. `--expect`:
`sum=<예상 백 버퍼의 FNV-1a, 16진수 8자리>`. 거부는 `line N: message`를 출력하고 0이 아닌 값으로 종료한다.

**사용법.**

    python3 tools/vesa_lines.py --print-table FILE [--dac 6|8]
    python3 tools/vesa_lines.py --expect FILE --faces DIR W H BPP

`BPP`는 8, 15, 16, 24, 32이다(INDEXED8, RGB555, RGB565, RGB888, XRGB8888).

**내부 모듈.** `svfline.py`(그리고 그것을 통해 `jamoset.py`). **서드파티.** 없음. **테스트.**
`tools/test_c_renderer.py`(`TestVesaLines`). `c/ports/dos/vesa-shots.sh`가 쓴다.

### `tools/doc_figures_jamo.py`

**목적.** [jamo-sets.ko.md](../jamo-sets.ko.md)의 픽셀 그림(조각과 조합, 한 자모의 벌들, 완성형과 조합형의 비교, 한 음절의
JSET 버전 1 조회)을 그린다.

**상태.** 특수 목적(문서).

**입력.** OFL 페이스 `svf/iolo/SANS8J.SVF`(참고 문헌 12)(8x4x4 자모 세트)와 `svf/dos/NEODG16.SVF`(완성형)만 읽는다. 다른 경로는
거부하므로 Apple 데이터나 ROM 데이터가 공개 그림에 들어갈 수 없다.

**출력.** `docs/images/jamo-sets/`의 `compose.png`, `sets.png`, `precomposed.png`, `lookup.png`(인덱스 PNG, 고정 팔레트:
실행할 때마다 같은 바이트)와, 두 페이스를 KS X 1001 음절 2,350자에서 비교한 한 줄.

**사용법.**

    python3 -I tools/doc_figures_jamo.py [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르면 종료 코드 1).

**내부 모듈.** `jamoset.py`. **서드파티.** Pillow. **테스트.** `--check`.

### `tools/doc_figures_split.py`

**목적.** [jamo-split.ko.md](../jamo-split.ko.md)의 픽셀 그림(완성형 음절과 맞춘 조각, 다시 합친 결과, 차이; 정확한 맞춤과 근사한
맞춤의 비교; `NEODG16A`의 빈 중성 ㅡ 조각; 윤곽 글꼴의 12, 16, 24 px에서 닿는 획; 벌 체계마다 바이트에 대한 평균 IoU)을 그리고, 문서가 인용하는 측정값을 출력한다.
벌 체계 그래프는 스크립트의 `BUDGET` 표에 적어 둔 맞춤 결과(`jamoset.py --from-ttf`로 측정, 약 10분)를 그릴 뿐 그 맞춤을
다시 돌리지는 않는다.

**상태.** 특수 목적(문서).

**입력.** 허용 목록의 OFL 글꼴만 읽는다. `ttf/nanumgothic/NanumGothic-Regular.ttf`(`mkfont.py`의 `render()`로 16 px,
`--clip-cell`처럼 굽고 메모리에서 `jamoset.fit_font`로 8x4x4에 맞춘다), `svf/dos/NEODG16.SVF`(비교와 라벨),
`svf/dos/NEODG16A.SVF`, `svf/jamo-extra/NDGPR16.SVF`. 다른 경로는 거부하므로 Apple, ROM, 독점 글꼴의 데이터가 공개 그림에
들어갈 수 없다.

**출력.** `docs/images/jamo-split/`의 `split.png`, `exact.png`, `blank.png`, `touch.png`(인덱스 PNG, 고정 팔레트)와
`budget.png`(RGB)(메타데이터 없음: 같은 Pillow와 FreeType이면 실행할 때마다 같은 바이트, 두 버전을 출력한다)와, KS X 1001 음절 2,350자에서 맞춤의
바이트·정확 개수·평균 IoU, `NEODG16A`와 `NEODG16`의 비교, 중성 ㅡ 조각에 잉크가 없는 음절 수, 닿는 획 그림의 잉크 덩어리
수를 알리는 줄들.

**사용법.**

    python3 -I tools/doc_figures_split.py [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1). 1초 남짓 걸린다.

**내부 모듈.** `jamoset.py`, `jamofit.py`(`jamoset`을 거쳐), `mkfont.py`. **서드파티.** Pillow. **테스트.** `--check`.

### `tools/doc_figures_jamoguide.py`

**목적.** [jamo-split-guide.ko.md](../jamo-split-guide.ko.md)와 [jamo-split-guide.md](../jamo-split-guide.md)의 샘플 및 조각 그림을 그린다. Neo둥근모 16, 나눔고딕 12 / 16 px, Galmuri11 12 px에 대한 원본·분리 비교와 초성·중성·종성 조각 분해 표를 만든다.

**상태.** 특수 목적(문서).

**입력.** OFL 폰트 경로를 인수로 받는다. `--neodg`(기본 `svf/dos/NEODG16.SVF`), `--nanumgothic FILE`(`NanumGothic.ttf`), `--galmuri11 FILE`(`Galmuri11.ttf`), 그리고 선택적으로 `numpy` / `freetype-py`용 `--pylib DIR`. 스크립트에 사설 폰트 경로는 없으며, 지정하지 않거나 파일이 없는 사례는 건너뛴다. 각 페이스는 임시 디렉터리에서 가이드의 명령(`jamohybrid.py`, `jamoset.py`, `mkfont.py`)을 `-I`로 실행해 만든다.

**출력.** `docs/images/jamo-split-guide/`에 인덱스 PNG 6장(고정 팔레트, 메타데이터 없음): `case1-neodg16-sample.png`, `case1-neodg16-pieces.png`, `case2-nanumgothic-sample.png`, `case2-nanumgothic-pieces.png`, `case3-galmuri11-sample.png`, `case3-galmuri11-pieces.png`. 샘플 그림은 흰 바탕 검정 글자 2배 확대이고, 조각 표는 초성·중성·종성을 색으로 구분해 4배 확대하며 라벨은 `NEODG16.SVF`로 그린다.

**사용법.**

    OMP_NUM_THREADS=4 python3 -I tools/doc_figures_jamoguide.py --nanumgothic FONT --galmuri11 FONT [--neodg FILE] [--pylib DIR] [--out DIR] [--check]

`--check`는 메모리에서 다시 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없거나 건너뛴 페이스가 하나라도 있으면 종료 코드 1이며, 건너뛴 페이스를 출력해 일부 실행이 `ok`를 내지 않게 한다).

**내부 모듈.** `jamoset.py`, `svfline.py`(그리고 `jamohybrid.py`, `jamoset.py`, `mkfont.py`를 실행한다). **서드파티.** Pillow, numpy, freetype-py. **테스트.** `--check`.

### `tools/doc_figures_aa.py`

**목적.** [anti-aliasing.ko.md](../anti-aliasing.ko.md)의 픽셀 그림(한 음절의 1/2/8 bpp, 타깃별 2 bpp 단계, 2 bpp 자모 조합의 최댓값과
OR, 윤곽에서 커버리지와 단계로, 36 px 페이스의 축소, MONO, GRAY, GRAY8, RGB565, XRGB8888에 그린 한 줄)을 그린다.

**상태.** 특수 목적(문서).

**입력.** 허용 목록의 OFL 글꼴만 읽는다. `svf/jamo-extra/GOTHA16.SVF`, `GOTHA16A.SVF`, `SGDAY16A.SVF`, `NSQRR16.SVF`,
`svf/dos/NSQRR36.SVF`, `NSQRR16A.SVF`, `PAPLG16.SVF`, `PAPLG18.SVF`, `NEODG16.SVF`(라벨),
`ttf/nanumgothic/NanumGothic-Regular.ttf`. 다른 경로는 거부하므로 Apple 데이터나 ROM 데이터가 공개 그림에 들어갈 수 없다.
글리프는 `svfline.py`(페이스, 줄 배치, `Target`)로 읽고 그리며, 윤곽 그림은 `mkfont.py`의 `render()`로 그려
`jamoset.pack_svfn`으로 묶는다.

**출력.** `docs/images/anti-aliasing/`의 `bpp.png`, `levels.png`, `compose.png`, `outline.png`, `downscale.png`, `targets.png`
(RGB PNG, 메타데이터 없음: 같은 Pillow와 FreeType이면 실행할 때마다 같은 바이트, 두 버전을 출력한다)와, 2 bpp 축소 결과가
그릴 때 축소한 커버리지를 4단계로 양자화한 것과 같은지 알리는 한 줄.

**사용법.**

    python3 -I tools/doc_figures_aa.py [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르면 종료 코드 1).

**내부 모듈.** `jamoset.py`, `svfline.py`, `mkfont.py`, `svfscale.py`. **서드파티.** Pillow. **테스트.** `--check`.

### `tools/doc_figures_x11.py`

**목적.** [recipes/x-window.ko.md](../recipes/x-window.ko.md)의 샘플 그림을 그린다. 레시피가 만드는 페이스마다 하나: 대우 고딕 16,
대우 명조 16과 24, 백묵 굴림, 바탕, 돋움 16과 굴림 12, hanterm johab844-1 폰트 `dkbgoth`와 johab-1 폰트 `johabm16`, 한양 고딕 16,
KAIST newmj 16, iyagi 16, philgi 16.

**상태.** 특수 목적(문서).

**입력.** 폴더와 파일을 인수로 받는다. `--misc DIR`(X11 기본 폰트 폴더: 대우 PCF와 ASCII 폰트 `8x16.pcf.gz`, `12x24.pcf.gz`,
`6x12.pcf.gz`, 필수), `--baekmuk DIR`, `--hanterm DIR`, `--hanyang DIR`, `--newmj F`, `--iyagi F`, `--philgi F`. 스크립트에는
폰트 경로가 없고, 파일이 없는 페이스는 건너뛴다. 페이스마다 임시 폴더에서 레시피의 명령(`maker/srcprep.py pcf-bdf`,
`bdfface.py --symbols`; hanterm 폰트는 ASCII 페이스용 `mkfont.py`와 `jamoset.py --layout hanterm-844 / hanterm-johab --base
--check`)을 `python3 -I`로 실행해 만든다.

**출력.** `docs/images/recipes/x-window/`의 PNG 파일(8비트 회색, 흰 바탕에 검은 글자, 픽셀마다 2배, 메타데이터 없음): 페이스마다
네 줄, 한국어 팬그램 두 줄, 영어 한 줄, ASCII 기호와 KS X 1001 기호 `※☆★○●◎◇◆□■△▲→←↑↓`. 페이스에 없는 문자는 그 줄에서
빼고 출력한다(자모 세트에는 기호가 없다).

**사용법.**

    python3 -I tools/doc_figures_x11.py --misc DIR [--baekmuk DIR] [--hanterm DIR] [--hanyang DIR] [--newmj F] [--iyagi F] [--philgi F] [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1. 옵션을 주지 않았거나
파일이 없어 건너뛴 페이스가 있어도 1이고 그 목록을 출력하므로, 일부만 돌린 실행은 `ok`를 내지 않는다). 그림은 폰트 파일에만 달려 있다.

**내부 모듈.** `svfline.py`, `binscan.py`(그리고 실행하는 도구들). **서드파티.** Pillow(hanterm 폰트의 ASCII 페이스를 만드는
`mkfont.py`를 거쳐). **테스트.** `--check`.

### `tools/doc_figures_mac.py`

**목적.** [recipes/classic-mac.ko.md](../recipes/classic-mac.ko.md)의 샘플 그림을 그린다. 페이스마다 하나: HangulTalk 1.0 'fbit'
폰트 Gotic12와 Munjo24, HangulTalk 7.1.2 type-3 'fbit' 폰트 Seoul12, AppleGothic12, AppleMyungjo24, 한글 시스템 7.5.3 비트맵 전용
폰트의 'bloc'/'bdat' 스트라이크 AppleGothic 12와 16, AppleMyungjo 16과 24, Seoul 12와 16, #신명조 16, #궁서체 16, Mac OS 8.5의
한강체 16. 그리고 7.5.3 Seoul의 스트라이크 여덟 개.

**상태.** 특수 목적(문서).

**입력.** 폴더를 인수로 받는다. `--ht10 DIR`(HangulTalk 1.0 System Folder: `Gotic12.rsrc`, `Munjo24.rsrc`), `--ht712 DIR`와
`--htbl FILE`(7.1.2 CD의 `[splt]` 아카이브와 패밀리 suitcase, 그리고 그 CD의 `InputBackSupport[INIT].rsrc`), `--kh753 DIR`(7.5.3
CD의 비트맵 서체 설치 폴더, `NAME/NAME[FFIL].rsrc`), `--kh85 DIR`(Mac OS 8.5 자형 폴더, `한강체[FFIL].rsrc`). 스크립트에는 폰트
경로가 없고, 파일이 없는 페이스는 건너뛴다. 페이스마다 임시 폴더에서 레시피의 명령(`jamoset.py --layout mac-fbit-45sets --check`;
`srcprep.py mac-htbl`, `macfbit3.py unpack` / `fbit`, `macfbit_svf.py build --latin`과 `verify`; `macsfnt.py extract` / `unicode`와
스트라이크 크기에서의 `mkfont.py --size N --bpp 1`. 스트라이크 크기는 스크립트가 폰트의 `bloc` / `EBLC` 표를 경계 검사하는
읽기 함수로 읽는다)을 `python3 -I`로 실행해 만든다. 짧은 부트스트랩이 도구의 경로 맨 앞에 도구 자신의 폴더를,
맨 뒤에 사용자 site-packages 폴더를 넣어 `macsfnt.py`와 `mkfont.py`가 사용자 설치 fontTools를 찾게 한다. 그 폴더는 스크립트가
계산해(`site.getusersitepackages()`. `PYTHONUSERBASE`와 홈 폴더를 따르므로 호출한 쪽의 환경에서 온다) 인수로 넘긴다. 작업 폴더는
경로에 들어가지 않는다.

**출력.** `docs/images/recipes/mac/`의 PNG 파일(8비트 회색, 흰 바탕에 검은 글자, 픽셀마다 2배, 메타데이터 없음): 페이스마다
`tools/doc_figures_x11.py`의 네 줄. 페이스에 없는 문자는 그 줄에서 빼고 출력하며, 비게 된 줄은 뺀다(HangulTalk 1.0 폰트에는 한글만
있고, 7.1.2 페이스에는 KS X 1001 기호가 없다). U+0020이 없는 페이스는 공백에서 반 셀을 띄운다. 출력하는 줄마다 페이스의 셀,
바이트 크기, 첫 줄의 `width ascent descent`를 보여 준다. 그림 하나 더, `kh753-seoul-sizes.png`는 7.5.3 Seoul의 스트라이크(9, 10, 12, 14, 16, 18, 20, 24)마다
`<ppem> 다람쥐 헌 쳇바퀴에 타고파 ABC 123`을 그 스트라이크의 페이스로 한 줄씩 그린다.

**사용법.**

    python3 -I tools/doc_figures_mac.py [--ht10 DIR] [--ht712 DIR --htbl F] [--kh753 DIR] [--kh85 DIR] [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1. 옵션을 주지 않았거나
파일이 없어 건너뛴 페이스가 있어도 1이고 그 목록을 출력하므로, 일부만 돌린 실행은 `ok`를 내지 않는다). 'fbit' 그림은 폰트 파일에만
달려 있고, 스트라이크 그림은 Pillow와 그 FreeType에도 달려 있다(출력한다). 저장소의 그림은 Pillow 10.2.0, FreeType 2.13.2로 만들었다.

**내부 모듈.** `doc_figures_x11.py`, `svfline.py`, `binscan.py`(그리고 실행하는 도구들). **서드파티.** Pillow와
fontTools(`mkfont.py`와 `macsfnt.py`를 거쳐). **테스트.** `tools/test_doc_figures_mac.py`(합성 표와 잘린 표에 대한 스트라이크
읽기, 건너뜀 보고, 합성 페이스 둘로 그린 크기 그림의 높이, 부트스트랩의 경로: 모듈을 심어 둔 작업 폴더에서 실행해도 그 폴더가 경로에 없고 사용자 site가 맨 뒤에 온다), `--check`.

## 5. 빌드 스크립트

### `tools/build/build_faces.py`

**목적.** [페이스 빌더](face-builders.ko.md)와 [자모 세트 빌더](jamo-builders.ko.md)로 `svf/`의 페이스를 업스트림 폰트에서 다시 빌드하되, 레시피 표
`tools/build/faces.tsv`가 정한 대로 하고, 각 결과를 `svf/`의 페이스와 비교한다.

**상태.** 범용(동봉된 페이스의 출처 검사. [recipes/svf-faces.ko.md](../recipes/svf-faces.ko.md)가 모든 레시피를 설명한다).

**입력.** `tools/build/faces.tsv`(face, method, source, args, codepoints, expect, note. `svf/`의 모든 페이스마다 한 행), `tools/build/cps/` 아래의 코드 포인트 목록, `ttf/`의 원본 폰트. source가
`ext:NAME`인 행은 외부에서 공급할 폰트를 지정한다. `--ext NAME=PATH`가 그것을 공급하며, 없으면 그 행은
`skipped`로 보고된다.

**출력.** 빌드하는 모든 행에 대한 `OUT/<face>`와, stdout에 페이스당 한 줄: `identical`(`svf/`와 같은 바이트),
`pixels`(같은 글리프, 메트릭, 헤더 값이 다른 바이트 레이아웃으로) 또는 `differs: ...`(무엇이 다른지).
그다음 `build_faces:` 합계 줄. `OUT` 밖에는 아무것도 쓰지 않는다.

**사용법.** `python3 tools/build/build_faces.py --out DIR [FACE ...] [--ext NAME=PATH ...] [--list]`. FACE는 행의
face(`dos/NGOTB15.SVF`) 또는 그 파일 이름이다. 없으면 레시피가 있는 모든 행을 뜻한다. 빌드된 모든 페이스가 행의 `expect`와 일치하면 종료 코드 0(`identical` 행은 동일해야 한다), 아니면 1, 사용법 오류는 2이다. `mkfont` 행은
`tools/mkfont.py SOURCE OUT ARGS --unicode CODEPOINTS`를 실행한 다음 `tools/svf2to3.py --profile default`(
`svf/`의 표준 레코드 순서)를 실행한다. `jamoset` 행은 `|` 앞의 인자로 `mkfont.py`를, 뒤의 인자로 `tools/jamoset.py --from-svf`를
실행한다.

**내부 모듈.** `tools/jamoset.py`(그리고 `mkfont.py`, `svf2to3.py`, `jamoset.py`를 실행한다).
**서드파티.** `mkfont.py`의 것(Pillow, fontTools). **테스트.** `tools/test_build_faces.py`.

### `tools/build/faces.tsv`

**목적.** `tools/build/build_faces.py`의 레시피 표. `svf/`의 모든 페이스마다 한 행(face, method, source,
args, codepoints, expect, note). `method`는 `mkfont`, `jamoset`, `none`(해당 빌더로는 레시피 없음.
note가 이유를 말한다)이다. `codepoints`는 `mkfont.py --unicode` 세트 또는 `tools/build/cps/` 아래 파일(한 줄에 16진 코드 포인트
하나 또는 범위. 페이스 자체의 코드 포인트 목록)을 지명한다. [recipes/svf-faces.ko.md](../recipes/svf-faces.ko.md)가 모든 행을 설명하며, `tools/test_build_faces.py`가
표를 완전하게 유지한다.

## 6. 웹(WASM 선택기)

### `web/build.sh`

**목적.** WASM 폰트 선택기를 빌드한다: `svf.js` + `svf.wasm`으로서의 C 렌더러, 페이스 인덱스, 페이스와
라이선스 파일.

**상태.** 범용이다.

**입력.** `c/` 아래의 C 소스, `svf/`, 페이지 소스. emsdk의 emcc가 필요하다.

**출력.** `OUT`(기본 `web/dist`) 아래에: `svf.js`, `svf.wasm`, `faces.json`, `faces/<group>/<FILE>.SVF`,
`licences/<group>/<FILE>`, 그리고 `index.html`, `picker.js`, `style.css`의 사본.

**사용법.** `bash web/build.sh [OUT]`. 환경 변수: `EMSDK`(기본 `~/opt/emsdk`). `web/mkindex.py`와
`web/copyfaces.py`를 호출한다.

**내부 모듈.** 없음(`web/mkindex.py`와 `web/copyfaces.py`를 실행한다). **서드파티.** emscripten
(emsdk의 `emcc`). **테스트.** `tools/test_web_picker.py`(`web/build.sh`를 통해).

### `web/copyfaces.py`

**목적.** `faces.json`이 지명하는 페이스와 라이선스 파일을 `SVF_DIR`에서 `OUT`으로 복사하며, 모든 경로가
루트 아래에 머무는지 검사한다.

**상태.** 범용이다.

**입력.** `SVF_DIR`과 `faces.json`(표준 `json` 모듈로 읽는다).

**출력.** `OUT` 아래에 복사된 페이스와 라이선스 파일(폰트는 바뀌지 않는다).

**사용법.** `python3 web/copyfaces.py SVF_DIR FACES_JSON OUT`(옵션 없음). `F faces, N MB copied`를 출력하며
첫 번째 잘못된 경로에서 종료 코드 2로 끝난다.

**내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_web_picker.py`(`web/build.sh`를 통해).

### `web/mkindex.py`

**목적.** `svf/`와 라이선스 및 패밀리 표에서 선택기의 페이스 인덱스인 `faces.json`(형식 `svf-fonts-web-index/1`)을 쓴다.

**상태.** 범용이다.

**입력.** 모든 `svf/**/*.SVF`. `tools/jamoset.py parse_svfn`과 `tools/svfline.py Face`(경로로 로드)로 읽는다.
`LICENCES.tsv`와 `FAMILIES.tsv`(그리고 `svf/jamo-extra/FACES.TSV`).

**출력.** `faces.json`. 페이스당 항목 하나(key, url, group, label, cell, px, bpp, ascent, glyphs, jamo, flags,
bytes, licences, hangul, latin_only, subset, family, style, variant). 폰트는 쓰지 않는다.

**사용법.** `python3 web/mkindex.py SVF_DIR OUT_JSON [--licences TSV] [--families TSV]` 또는
`python3 web/mkindex.py SVF_DIR --check [--licences TSV] [--families TSV]`.

| 옵션 | 기본값 | 의미 |
|---|---|---|
| `--check` | 꺼짐 | 모든 검사를 실행하고 아무것도 쓰지 않는다 |
| `--licences TSV` | `LICENCES.tsv` beside this script | 페이스-라이선스 표 |
| `--families TSV` | `FAMILIES.tsv` beside this script | 페이스-패밀리 표 |

**내부 모듈.** `tools/svfline.py`(그리고 그것을 통해 `tools/jamoset.py`). **서드파티.** 없음.
**테스트.** `tools/test_web_picker.py`.

---

상위: [도구 목차](../tools.ko.md) · 이전: [학습 분리·채우기·병합·예외 도구](jamo-hybrid-and-patch.ko.md) · 다음: [바이너리와 ROM에서 폰트 찾기·잘라 내기](extraction.ko.md)
