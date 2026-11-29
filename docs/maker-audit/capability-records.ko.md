[English](capability-records.md) | **한국어**

# SVF maker 점검 기록: 입력, 제어, 미리보기와 사이드카

상위: [SVF maker 기능 점검](../maker-audit.ko.md) · 다음: [계획, 격차와 마감 근거](closing-evidence.ko.md)

## 7. 기록 / Records

2026-11-03의 입력·제어 감사와 이후 11-04~22의 구현·종결 기록을 보존한다.
본문의 날짜, 커밋, 카드 ID, 당시 테스트 개수와 미검증 항목은 그 시점의 기록이다.
원문이 개별 실행일을 적지 않은 부분은 날짜를 새로 추정하지 않았다.
“현재”, “없음”, “해야 한다” 등은 당시 상태를 뜻한다. 현재 동작은 1~5절을 따른다.
HWP는 이후 확장이 원문에 덧붙어 있으며, Windows는 [2026-11-27 상태](../maker-desktop.ko.md#65-windows와-macos-2026-11-27-상태)를 따른다.
실행 기록의 명령은 보존했으며 이번에 다시 실행했다는 뜻은 아니다.


카드 t_c3d8c80b. `maker/`(detect.py, jobs.py, routes.py, presets.py, settings.py, naming.py,
preview.py, server.py, static/*)를 레시피(당시 한 파일, 지금은 [색인](../recipes.ko.md)과 [그 문서들](../recipes.ko.md#레시피-문서))와 대조한 읽기 전용 감사이며, 2026-11-03에 `ec5c6b3`(선별된 OFL 전용
저장소)에서 수행했다. 근거는 해당 커밋의 `file:line`이다(이 브랜치를 위해 다시 쓴 행은 줄 번호가 변하므로 심볼 이름을 인용한다). "Not verified"는 읽기만 하고 실행하지 않은 부분을 뜻한다.

maker의 동작을 한 단락으로 설명하면 다음과 같다. `detect.sniff`(maker/detect.py:84)가 매직 바이트와 크기로 파일에 태그를 붙이고,
`_detect_file`(detect.py:331)이 이를 `source_kind`를 가진 폰트 항목으로 바꾸며, `routes.routes`(maker/routes.py:253)가
`source_kind`를 도구 argv에 대응시키고, `settings.plan_steps`(maker/settings.py:1036)가 단계를 만들고, `jobs.run_command`
(maker/jobs.py:160)가 각 도구를 서브프로세스로 실행하며, `zipout`이 `svf/` 레이아웃의 zip을 쓴다. maker-controls 브랜치 이후
페이지는 생성된 모든 페이스(face)와 구워 낸 모든 원본 페이스를 WebAssembly로 빌드한 C 렌더러로 직접 그린다(3절). 서버는
FreeType으로 읽을 수 있는 원본의 원본 PNG만 Pillow(`preview.source_png`)로 그린다. 아래 1절과 2절은 `ec5c6b3`에서 감사한 내용이며 당시의 행을
그대로 두되, 브랜치에서 바뀐 곳에는 갱신을 덧붙였다("Now:"가 현재 상태를 나타낸다). 3절과 7절은 현재 상태이다.

### 7.1. 레시피 입력 종류

열: **Detect** = 경로(route)가 있는 `source_kind`; **Convert** = 경로가 실행하는 명령; **Preview** = 원본 미리보기(감사 당시 기준. 생성된 모든 페이스의 결과 미리보기는 이제 페이지에서 WASM으로 그린다, 3절).

| 레시피 입력 (recipes.md) | Detect | Convert (도구/명령) | Preview | 근거 |
|---|---|---|---|---|
| TTF (static) | 예: `ttf` -> `outline`; 합성 음절 -> `outline-composite` | 완성형: `mkfont.py SRC TMP --size S --bpp B --unicode ascii,ksx1001-hangul`(또는 `ascii,hangul`, 또는 목록 파일), 이어서 `tools/build/build_faces.py`처럼 `svf2to3.py TMP OUT --profile default`(배포된 페이스와 같은 페이스는 바이트 단위로 동일하다). 자모: 합성 -> `jamovec.py master --components [--adaptive]` 다음 `jamovec.py render --binarize threshold --check`; 비합성 -> "experimental fit" `jamoset.py --layout 844\|adaptive --from-ttf --binarize threshold\|--bpp 2 --check` | 예, 첫 크기에서 Pillow `source_png` | detect.py:91, 346-350, 851, 1108; routes.py:113-117, 119-130, 132-141, 263-272; preview.py:118 |
| OTF (CFF) | 예: `otf` -> `outline`(합성은 없음: CFF에는 없다) | TTF와 같음: mkfont; 자모는 experimental fit으로만 | 예 (Pillow/FreeType) | detect.py:93, 346; routes.py:263-272 |
| TTC / OTC | 예: 모든 페이스(최대 64개)를 나열한다; 첫 번째가 아닌 페이스, 또는 Mac 전용 cmap을 가진 페이스는 `prep` 목록(`ttc-face`)을 가진다 | 먼저 `source` 단계: `maker/srcprep.py ttc-face SRC OUT --index N`이 페이스를 일반 sfnt(CFF는 `.otf`)로 저장하고, 이후 TTF/OTF 경로가 그것을 읽는다 | 모든 페이스에 대해 예(`preview.source_png`가 페이스 인덱스를 받는다); Now: 미리보기와 클리핑 프로브는 준비된 페이스를 읽는다(`settings.source_ops`) | maker/detect.py `_ttc_entries`; maker/srcprep.py; routes.py `source_commands`; branch maker-inputs, A3/B1 |
| Variable font | 예: `fvar` 축과 이름 있는 인스턴스를 읽는다(항목의 `variable`, 레이블 `; variable (wght 100..900)`) | 작업당 폰트마다 인스턴스 하나: 설정 `instance`가 모든 축을 고정하는(기본값 위에 선택이 덧씌워짐) `fontTools.varLib.instancer` 원본 연산을 추가한다; 페이지에 인스턴스 선택이 있다 | Now 예: 미리보기와 프로브가 인스턴스화된 사본(`work/preview/<font>/source.ttf`)을 읽는다; 감사 당시: 기본 인스턴스 | settings.py `instance`, `instance_coords`; routes.py `source_commands`; maker.js `perFontInstance`; B2/C1 |
| GSUB로 분해 가능한 윤곽(`ljmo`/`vjmo`/`tjmo`) | Now 예: GSUB FeatureList를 읽는다(`gsub_jamo`, 레이블 "; conjoining jamo (GSUB)") | Now `mask fit` 경로(`jamoset.py --from-ttf --mask-font SRC --no-clean`, `--pylib DIR`)는 폰트에 자모 feature가 있고 라이브러리가 로드될 때 제공되며, `vector fit` 경로(`--components` 없는 `jamovec.py master`)도 있다. 자유 fit은 `--mask-font none`을 넘기므로 워커의 환경이 mask를 켤 수 없다. **mask-fit 작업은 한 번도 실행된 적이 없다: 이것을 빌드한 호스트에 freetype-py와 uharfbuzz가 설치되어 있지 않아서 argv, 제공 여부, 거부만 테스트했다.** vector fit은 합성 폰트에서 실행되었고(1.1 s) 그 master는 maker 밖에서 NanumGothic Regular로 한 번 시간을 쟀다: 높은 부하에서 172 s | TTF와 같음 | routes.py:132-141; jobs.py:66; tools/jamoset.py:2297-2302, 2855 |
| BDF ISO 10646 (Unicode) | 예: `bdf-iso10646`, 크기 = FreeType이 여는 스트라이크 | 완성형: 스트라이크에서 mkfont, 1 bpp만 | 예 (Pillow) | detect.py:355-373, 516; routes.py:273-276 |
| BDF ISO 8859 | 예: `bdf-iso8859`, 라틴 동반 폰트로만 사용 | 자체 경로 없음 | 아니오 | detect.py:516; routes.py (분기 없음); 동반 폰트 설정 detect.py:1120-1130 |
| hanterm (johab BDF) | 예: `bdf-johab`(레지스트리에 `johab`/`hanterm` 포함) | `jamoset.py SRC --layout hanterm-johab --check [--eng]` | 아니오: FreeType이 Unicode charmap을 주지 않아 `_draws_sample`이 거부한다 | detect.py:516-525; routes.py:153-158, 280-281; preview.py:236 |
| KS X 1001 BDF (KSC5601.1987 / KSX1001) | 예: `bdf-ksc5601` | 완성형: `bdfface.py --hangul SRC --ascii LATIN --cell WxH --chars-from LIST`; 라틴 동반 폰트가 필요하다. 실험적 자모 경로 "bdfface + from-svf fit": `bdfface.py -o precomposed.svf` 다음 `jamoset.py --layout 844\|adaptive --from-svf precomposed.svf --check` | 아니오 (같은 이유) | routes.py `_bdfface_fit_commands`; B4 |
| PCF | 예. KSC5601/KSX1001 또는 johab PCF는 `srcprep.pcf_properties`가 읽어 `pcf-bdf` prep 연산이 붙은 `bdf-ksc5601` / `bdf-johab`이 된다; 그 밖의 PCF는 일반 `bitmap`으로 남는다(`.pcf.gz`는 FreeType이 읽는다) | `source` 단계 `srcprep.py pcf-bdf IN OUT`(maker 자체 리더, `pcf2bdf` 없음), 이어서 BDF 경로; 그 밖의 PCF: 스트라이크에서 mkfont | KSC/johab: 아니오; 그 밖: 예 | detect.py `_ksc_pcf_entry`; srcprep.py `pcf_to_bdf`; B3 |
| HBF | 예: `hbf`, 라틴 동반 폰트로만 | 경로 없음 | 아니오 | detect.py:101, 375-383; routes.py (분기 없음) |
| DOS johab raw (`.FNT`, `*.KOR`, HBIOS, san, 621, Dokkaebi, Kyra) | 예: 정확한 크기(`DOS_SIZES`)로 판별하고, 후보를 레이아웃 opener로 거른다; 소유자가 레이아웃을 확인한다 | `jamoset.py SRC --layout L --check [--eng ENG] [--face 0\|1]`; `--eng` = 옆에 있는 2048/4096바이트 파일 | 예: 첫 크기에서 같은 명령으로 구운 뒤 `svfline` | detect.py:29-33, 241-253, 417-436; routes.py:144-150, 277-279; preview.py:146-197; server.py:906-913 |
| DOS `johab844.py` (raw 조각에서 만든 완성형) | 예: 후보 `844`를 가진 11,520바이트 raw 폰트(`dos_bytes`) | 완성형 경로 `johab844`: `johab844.py SRC svf/dos/NEODG16.SVF OUT [--eng ENG]`; 레이아웃 844와 8x16 영문 폰트만; 선택한 범위는 무시되고 노트가 기준 페이스를 명시한다 | 해당 없음 | routes.py `_johab844_commands`; settings.py `_route_errors`; B5 |
| 12x24 영문 `.PFT` (12,288바이트: 태백 `GASCII24.PFT`. HWP 1.x 자신의 `ASCII.PFT`는 14x24, 41,654바이트이며 t_d4cf7f46부터 헤더로 읽는다) / HBIOS 12x24 영문 (15,360) | 예: 둘 다 `eng` 항목이다(`eng` = 바이트와 셀); 15,360바이트 파일은 `hbios_eng_like`(빈 여백 행, 12 px 셀, `A`에 잉크)일 때만 HBIOS 영문이고, 아니면 Dokkaebi 페이스이다; UI 재정의 없음 | DOS 자모 경로의 `jamoset.py --eng FILE`; 24 px 미만 페이스에서는 거부 | 아니오 | detect.py `hbios_eng_like`; settings.py `_route_errors`; A5/B6 |
| HWP 한글 `.PFT` | 로컬 모드 전용(Task 14): 크기가 `eng` 크기가 아닐 때 `.pft` 확장자(바이트 규칙 없음)로 이름 붙은 `other` 항목, 형식 `hwp-pft`, 다른 곳에서 변환해 그 파일을 추가하라는 레이블을 가진다; 업로드는 `unknown (...)`을 유지한다. 12,288바이트 12x24 영문 `.PFT`(태백 `GASCII24.PFT`. 테스트의 `ASCII.PFT` 픽스처)는 배치의 어느 폴더에 있든 24 px DOS raw 페이스와 짝지어진다(`detect.detect_file`, `HWP_PFT_LABEL`, `scan`). t_d4cf7f46부터 HWP 1.x `.SFT`/`.PFT`(자신의 `ASCII.PFT`는 14x24, 41,654바이트), HWP 3.0 `.FNT`, KS X 1001 덤프는 `tools/hwpfont.py`가 읽는다(종류 `hwp1`, `ks-raw`). `hwp-pft`는 여기서 읽는 레이아웃이 아닌 `.PFT`만 가리킨다 | 당시에는 없음(recipes: BDF 또는 완성형 SVF를 넣을 것). 지금은 `hwp1` / `hwp bdf + mkfont` / `hwp3 844` / `hwp bdf + from-svf fit` 경로 | 아니오 | `test_hwp_pft_label`, `test_ascii_pft_from_another_folder`, `test_8x16_eng_keeps_the_folder_rule` (test_detect_inputs.py), `test_hwp_inputs.py`; 실제 HWP 파일은 손으로, 그리고 `JOHAB_FONTS`와 함께 `tools/test_hwpfont.py`로 실행했다(recipes/dos-fonts.ko.md) |
| Windows `.FNT` / `.FON` | 예: `fnt`/`fon` -> `bitmap`; FON은 페이스 0만 | 스트라이크에서 mkfont, 1 bpp | 예 | detect.py:109-112, 391-415; routes.py:273-276 |
| Unicode cmap을 가진 Mac TrueType (`true` 매직) | 예: `ttf` | TTF와 같음 | 예 | detect.py:90-91 |
| Mac Korean (1,3) 또는 Wansung (3,5) cmap만 가진 Mac TrueType | 예: `mac_cmap_only`가 항목에 `mac-cmap` prep 연산을 주고 커버리지를 그것을 통해 읽는다(Unicode 서브테이블도 있는 폰트에는 주지 않는다) | `source` 단계: `macsfnt.py unicode IN OUT`, 이어서 TTF 경로 | Now 예(준비된 사본을 그린다) | detect.py `_sfnt_entry`; srcprep.py `mac_cmap_only`; B1 |
| `.dfont`, suitcase, resource fork, AppleDouble, MacBinary | 예: `mac-rsrc`; `sfnt` 리소스마다 항목 하나(`rsrc-sfnt` 연산, 필요하면 `mac-cmap`도); `NFNT`/`fbit` 리소스만 있으면 `other` 항목 하나; 손상된 맵은 `unknown` 항목 하나 | `source` 단계: `macsfnt.py extract IN OUT --id N`(그다음 `unicode`) | Now 예(준비된 사본을 그린다) | detect.py `_mac_head`, `_mac_entries`; B1 |
| Mac HangulTalk 1.0 `fbit` (`--layout mac-fbit-45sets`) | 로컬 모드 전용(Task 12): `mac-fbit1`, 45세트의 `fbit`와 `fdef` 3을 가진 fork(raw fork, AppleDouble, MacBinary); `fbit` 리소스만 있는 경우는 없는 `fdef`를 이름으로 알려 주는 `other` 항목이다(`detect._mac_fbit1_entry`) | 경로 `mac fbit 1.0`: `jamoset.py --layout mac-fbit-45sets SRC --check -o OUT`(`routes._mac10_commands`); 감싸진 원본은 jamoset의 golden 조회를 위해 `<stem>.rsrc`로 끝난다 | 예: 구운 원본 페이스 | `MacEndToEndTest.test_mac10_end_to_end_and_prepared_name`; Task 12 Step 1 결과 (a)가 유지되었다: 합성 픽스처(`macfx.fbit1_fork`, 모두 0인 `fdef`)가 `--check`를 통과한다. 실제 1.0 폰트와 그 golden은 실행하지 않았다(`SVF_MAKER_REAL_MAC1`, `RealMac1Test`) |
| Mac HangulTalk 7.1 type-3 `fbit` (+ HTBL) | 로컬 모드 전용(Task 11): `mac-fbit3`(resource fork, AppleDouble, MacBinary, JM 아카이브, raw `fbit`), `mac-htbl`(HTBL 1 테이블, raw 9,612 또는 9,816바이트), `mac-suitcase`(FOND + 스트라이크를 가진 NFNT); HTBL과 선택적 suitcase는 동반 파일이며, 각각 한 번씩 자체 원본 단계로 계획되고 페이스 단계에 `needs`가 걸린다 | 경로 `mac fbit 7.1 direct` / `derived`: `macfbit_svf.py build SRC HTBL -o OUT --mode ... [--latin]`; `mac fbit 7.1 bdf + mkfont`: `macfbit3.py bdf`, `srcprep.py bdf-pixel-size`(도구의 BDF에는 `PIXEL_SIZE`가 없다), `mkfont.py`, `svf2to3.py --profile default` | 예: 구운 원본 페이스(HTBL 필요; 선택한 suitcase는 구워 넣는다) | `MacEndToEndTest`(direct는 `macfbit_svf.py verify`와 facecheck로 검증, wrapped와 JM, derived와 bdf + mkfont, gz fork, 동반 파일 연쇄, 원본 페이스), `LocalKindsTest`, `MacRoutesTest`, `LocalSettingsTest`. 실제 7.1.2 폰트와 HTBL은 실행하지 않았다(`SVF_MAKER_REAL_MAC3`, `RealMac3Test`) |
| 내장 비트맵 스트라이크 (`EBDT`/`bdat`) | 예: `EBLC`/`bloc` 스트라이크 크기를 나열한다(`strikes`); 스트라이크가 있고 윤곽이 없는 sfnt는 그 크기의 `bitmap` 원본이다(`sizes_fixed`) | 스트라이크에서 mkfont(계획 및 테스트됨; 실제 비트맵 전용 폰트는 `SVF_MAKER_REAL_EBDT`로만 실행된다) | 윤곽 폰트에 대해 예 | detect.py `_sfnt_entry`; srcprep.py `embedded_strikes`; A3/B1 |
| WOFF / WOFF2 | 아니오: `unknown`(레시피 입력도 아니다) | 없음 | 아니오 | detect.py:84-117 |
| SVF v3 (완성형 / 자모) | 예: `svf-precomposed` / `svf-jamo`, JSET 버전과 JMAP 모드 포함 | 복사, 또는 `svf2to3.py --jset-version V --check`; 완성형 1 bpp는 "from-svf fit" `jamoset.py --layout 844\|adaptive --from-svf --check`도 가능 | 예: 복사한 뒤 `svfline` | detect.py:438-451; routes.py:224-250, 286-296; preview.py:173-179 |
| SVF v2 | 예: v3로 변환된다 | `svf2to3.py --jset-version 1 --check` | 예 | detect.py:103-105, 438-451; routes.py:200-221 |
| SVF v1 | 거부됨("convert from the original font") | 없음 | 아니오 | detect.py:440-441 |
| 아카이브 (zip/tar/gz/xz) | 업로드 시 보호 장치와 함께 풀린다; 단일 파일 `.gz`는 압축 해제된다(128 MiB 상한) | 해당 없음 | 해당 없음 | detect.py:106-107, 120-134; maker/archive.py |

요약(maker-inputs 브랜치, 카드 t_f3ef3189 이후): maker는 정적 및 variable TTF/OTF(작업당 폰트마다 인스턴스 하나), 모든 TTC/OTC 페이스, Mac-cmap TTF,
dfont/suitcase/AppleDouble/MacBinary, Unicode BDF/PCF/FNT/FON, KSC/johab PCF,
hanterm, KS X 1001 BDF(완성형, 그리고 실험적 `--from-svf` 자모 경로), `jamoset.py`의 모든 DOS raw 레이아웃,
`johab844.py`, 12x24 영문 동반 폰트, SVF v2/v3를 다룬다. 아직 Mac `fbit`(두 세대 모두)와 HWP
한글 `.PFT`에 대해서는 아무것도 없다. Now(maker-controls 브랜치): GSUB로 분해 가능한 폰트는 `mask fit`과 `vector fit` 경로를 얻고
(mask fit은 여기서 실행된 적이 없다), 원본 미리보기와 프로브는 선택한 variable 인스턴스, TTC 페이스, Mac 폰트를 보여 준다.

### 7.2. 레시피에 비해 빠진 제어

**`ec5c6b3`에서 감사한 대로**(아래 표는 발견된 격차를 그대로 두며, "Now" 열은 브랜치가 추가한 것을, 7절의 격차 목록은 각각을 닫은 작업을 알려 준다): 당시 페이지가 제공하던 것(maker/static/index.html;
maker/static/maker.js:62-83; maker/settings.py:32-37; maker/presets.py:16-60, 63-90)은 배치 종류(완성형 / 자모), 레이아웃(844 / adaptive), 크기(목록), bpp(1, 2),
범위(2350 / 11172 / 업로드한 목록), 프리셋, 그리고 `cell`, `ascent`, `space_advance`,
`mono_hint`, `clip_cell`(mkfont)과 `embolden`, `symbols`, `jset_version`(jamoset)이 있는 고급 패널이다.

| 레시피 제어 | maker에 있는가? | 격차 (감사 당시) | Now |
|---|---|---|---|
| AA 2 bpp, 완성형 | 예: 윤곽 원본에 bpp 2(mkfont `--bpp 2`) | 비트맵/BDF/DOS 원본은 1 bpp뿐이며(routes.py:273-284) 이는 올바르다. `--bpp 8`(호스트 페이스)은 제공되지 않는다 | 변경 없음 |
| AA 2 bpp, 자모 세트 | 윤곽에 대해 예: 합성 경로 `jamovec.py render --bpp 2`, fit 경로 `jamoset.py --bpp 2`(routes.py:126-141) | `--aa-refine N`, `--clean/--no-clean`이 노출되지 않음; `quality.py`의 IoU(maker/quality.py) 외에는 레벨 오차 수치가 표시되지 않음 | `--aa-refine`와 `clean`이 옵션이다(`clean`은 2 bpp에서만); `binarize` threshold/ridge/mono |
| 베이스라인 / ascent | mkfont에만 `--ascent`(presets.py:69-70) | jamoset 경로(DOS raw, hanterm, fit, from-svf; tools/jamoset.py:2839)에도 bdfface(`--ascent` / `--hangul-ascent`)에도 `--ascent`가 없음; `--latin`(대문자 높이를 맨 위로)이 노출되지 않음 | 도구별 ascent 키(`ascent`, `jamo_ascent`, `fit_baseline`, `latin_ascent`, `hangul_ascent`), `latin`, 미리보기에서 테스트해 볼 ascent |
| 글리프별 수직 이동 (`svfdy.py --range --dy`) | 아니오 | 단계도 제어도 없음; `svfdy.py`는 maker/ 어디에도 언급되지 않음 | 폰트별 dy 표와 완성형 페이스에 대한 `svfdy.py` 단계, 미리보기에서 테스트해 볼 dy |
| 위/아래 클리핑 | `--clip-cell`만 | `--fit-cell`(잉크가 잘리지 않을 때까지 크기를 낮춤)이 노출되지 않음; mkfont가 stdout에 찍는 잘림 횟수는 빌드 로그에만 있고 단계별로 표시되지 않음; 빌드 전에 "잘린 행"을 보는 화면이 없음 | `fit_cell`; mkfont `--report`에서 얻은 단계별 잘림 횟수; 클리핑 패널이 빌드 전에 어떤 ascent에서든 잘리는 행을 보여 준다 |
| 셀 너비 / 고정 advance | 프리셋을 통해서만(`latin-18cell-2bpp`의 `--width`) | `--width` 필드 없음; `--punct-extra`, `--ink-advance`, `--only-listed`, `--fallback-ttf`, `--limit`, `--require`가 패널에 없음; jamoset `--advance`, `--cell`(from-ttf)이 노출되지 않음 | `width`가 옵션이다; 나머지 플래그는 여전히 노출되지 않는다 |
| 크기 / bpp / 문자 집합 | 크기, bpp 1/2, 범위 2350 / 11172 / 목록 파일 | 이 둘 너머의 이름 있는 범위(`ksx1001-nohanja`, `ksx1001-symbols`, `jamo`, `cp949`, `ksx1001`)는 프리셋을 통해서만; ASCII는 항상 추가된다(`ascii,` 접두, routes.py:98-110) | 이름 있는 범위 다섯 개를 선택할 수 있다(모두 일곱 개) |
| 분해 가능한 폰트에서 만드는 자모 세트 | 합성 TTF 경로(`jamovec.py --components`)와 비네이티브 "experimental fit" | GSUB-mask 경로(`--mask-font`, `--mask-radius`, `--pylib`) 없음, `--components` 없는 `jamovec.py master`(결정 크기에서의 벡터 분리) 없음, `--binarize mono\|ridge` 선택 없음(항상 `threshold`, routes.py:128, 135) | `mask fit`(여기서 실행된 적 없음), `vector fit`(master에 수 분이 걸림: NanumGothic 172 s), `binarize` 선택, `jamo_route` 선택 |
| 조각 정체성 검사 | 아니오 | 경로는 `--check`를 실행하는데, 이는 표가 11,172개 음절을 모두 조합함을 증명할 뿐 각 조각이 해당 자모임을 증명하지 않는다. `quality.py`는 기준에 대한 IoU만 점수 낸다. 이 저장소에는 자모 인식기가 없다(tools/에서 "recogni"를 grep하면 JMAP_RECOG 플래그 처리만 나온다); 카드 t_9acea7ab 요건은 인식기를 가져오거나 작성해야 한다 | `SVF_RECOG_DIR`가 인식기를 가리킬 때 자모 단계마다 `maker/recog_score.py`; **실제 인식기는 실행되지 않았다: 스텁만 있다**(이 저장소에는 없다) |
| Mac/HWP 옵션 (fbit용 `--symbols`, `--mode derived`, `jamomerge.py`, `jamoexc.py`) | 아니오 | 이 도구 중 어느 것도 호출되지 않는다 | 변경 없음 |

### 7.3. 미리보기: 브라우저가 WASM 렌더러로 그린다

**상태(카드 t_9acea7ab).** 생성된 모든 페이스와 구워 낸 모든 원본 페이스는 WebAssembly로 빌드된 C 렌더러가 페이지에서 그린다
(`maker/build-wasm.sh`가 `maker/static/wasm/`로 빌드하며, 컴파일 줄은 `c/ports/web/emcc-flags.sh`를 통해 `web/build.sh`와 공유한다).
`svfline.py`는 바이트 단위 오라클로 남는다(`tools/test_web_picker.py`
`TestModule`이 페이지의 글리프별 컴포지터와 대상 디코더도 고정한다). 워커는 더 이상 결과 PNG를 쓰지 않는다.

- **바이트를 제공하는 엔드포인트**(`maker/server.py`, 모두 GET, `no-cache`, 호스트 검사; 바이트 파일은 ETag를 갖고 `If-None-Match`에 304로 답하며, 생성되는 프로브 JSON은 그렇지 않다): `face/<step>.svf`
  (완료된 페이스 단계만), `source/<font>.svf`(DOS raw 또는 SVF 항목의 구운 원본), `repo/face/<group>/<FILE>`
  (라틴 동반 폰트 `dos/NEODG16.SVF`), `report/<step>.json`, `probe/<font>/<size>/<bpp>.(svf|json)`,
  `identity/<step>.json`; `/api/caps`가 어떤 선택적 부분이 있는지 알려 준다.
- 그리기 경로 외에 `c/ports/web/svf_web.c`의 **export**: `svfw_metrics`, `svfw_cell_bytes`, `svfw_glyph`,
  `svfw_pieces`, `svfw_cmap_cp`, `svfw_line_box`(`svf.h`로의 얇은 호출; `c/src`는 바뀌지 않았다).
- **페이지**(`maker/static/svfview.js`, `maker.js`): 완료된 단계마다 샘플 텍스트, 배율, 대상(GRAY8, MONO, RGB565), 임계값, 가이드, 글리프 격자,
  그리고 재빌드 없이 글리프별 컴포지터(`walk_next`를 따르는 `drawGlyphsInto`)가 그리는 테스트용 ascent(`dos raw`/`hanterm`) 또는 테스트용 dy(완성형)를 가진 결과 셀;
  하나를 적용하면 끝난 작업을 다시 열어 저장한다. 단계 행은 mkfont 보고서(`cut N`, `nudged N`, `fit at
  S px`)를 보여 준다; 자모 단계는 정체성 판정을 보여 주고, 열면 그 조각들을 보여 준다.
- **빌드 전 클리핑**(`mkfont --probe` / `--report`, `clip.js`): 프로브는 그 단계 자신의 argv(`settings.face_argv` / `probe_argv`)로, 아무것도 자르지 않는 셀에서 구워진다;
  "clipping" 패널은 `fit_counts`의 규칙으로 어떤 ascent가 자르게 될 행을 계산해 프로브 페이스 위에 그린다.
- **서버가 계속 그리는 것:** FreeType으로 읽을 수 있는 원본의 원본 PNG(Pillow, `preview.source_png`); 구운 원본의
  PNG는 여전히 서버가 쓰지만(그리고 테스트되지만) 페이지는 그것들을 WASM으로 그린다.
- **Caps:** `wasm`(모듈이 빌드됨), `mask_libs`(`mask fit`과 `binarize mono`를 위한 freetype-py와 uharfbuzz),
  `recog`(정체성 검사를 위해 numpy와 torch가 있는 `SVF_RECOG_DIR`).

### 7.4. 127.0.0.1의 Python 사이드카를 가진 Electron 셸

현재 있는 것과 바뀔 것:

| 영역 | 현재 | Electron + 사이드카를 위한 변경 |
|---|---|---|
| Bind | `SVF_MAKER_BIND`, 기본값 `127.0.0.1:8766`; 호스트가 없으면 127.0.0.1(server.py:118-125, 993-997) | `127.0.0.1:0`에 bind하고 실제 포트를 출력(서버는 이미 "listening on host:port"를 출력한다, server.py:999); Electron이 stdout에서 읽는다 |
| Tailnet | 명세만 tailnet을 말한다(`docs/superpowers/specs/2026-10-21-svf-maker-design.md:80-81, 504-523`, 100.78.108.85); tailnet을 가정하는 코드는 없다 | 코드에는 없음; T15의 unit/README만이 유일한 위치가 된다 |
| Auth | 없음; 상태를 바꾸는 요청은 `Host`가 {127.0.0.1, localhost, ::1, bound host}에 속하는지와 `Origin`이 같은 호스트+포트인지를 검사한다(server.py:380-403) | 어떤 로컬 프로세스든 127.0.0.1에 닿을 수 있으므로 실행마다 토큰을 추가한다(Electron이 env로 주고 모든 요청에 헤더로 붙임); `file://` 페이지는 `Origin: null`을 보내 거부되므로 창은 `http://127.0.0.1:PORT/`를 로드해야 한다(검증됨: 외부 Origin은 403을 받는다) |
| Repo dir | `SVF_MAKER_REPO`, 기본값은 `maker/` 위의 체크아웃(server.py:994); 서버에는 `tools/`(모든 도구), `svf/`(이름 충돌, 라이선스 텍스트, NEODG16 라틴 대체), `web/mkindex.py`와 `web/LICENCES.tsv`/`FAMILIES.tsv` 리더(maker/zipout.py:273-292, 409-420; maker/naming.py:129-142; preview.py:202-216), 그리고 `git rev-parse HEAD`(zipout.py:78-88, git이 없으면 "unknown")가 필요하다 | `tools/`, `svf/`(또는 부분집합), `web/mkindex.py`를 데이터로 싣는다; "repo head"를 빌드 id로 만든다 |
| Tool launch | 모든 도구는 `[sys.executable, "-P", tools/X.py]`(routes.py:20) | PyInstaller에서는 `sys.executable`이 python이 아니라 동결된 사이드카이다: 실제 python을 싣거나, 사이드카에 `run-tool NAME ARGS` 진입점을 주고 거기서 argv를 만든다(카드 t_e64a56a7) |
| Data / temp dirs | `SVF_MAKER_DATA`, 기본값 `~/.local/share/svf-maker`; 작업마다 `upload/ work/ out/`; 최대 20개 작업, 7일(server.py:995; jobs.py:42-48) | Electron의 `app.getPath('userData')`를 쓴다; 보존 정책은 유지한다 |
| Upload limits | 본문 64 MiB, 작업 256 MiB, 파일 2,000개(server.py:41-43); `.gz`는 압축 해제 후 128 MiB(detect.py:44) | 업로드에는 유지한다; 경로 모드는 복사 한도가 필요 없지만 압축 해제 상한은 유지한다 |
| Subprocess env | PATH/HOME/LANG만 있는 명시적 `ENV`(jobs.py:66; preview.py:48) | GSUB 경로를 추가하면 `JAMOSET_PYLIB`/`JAMOSET_MASK_FONT` 통과를 추가한다 |
| systemd | 저장소에 unit 없음(계획 Task 15 미완) | Electron에는 필요 없음(Electron이 사이드카의 수명을 관리한다); 서버 용도로는 unit을 유지한다 |
| Page | 사이드카가 제공하는 `static/`, `<input type=file webkitdirectory>` 업로드(static/index.html:38) | Electron 안에서 그대로 동작한다; 네이티브 대화상자와 드래그 앤 드롭은 경로를 넘긴다(아래) |
| Output | `GET /api/jobs/<id>/zip`의 zip 다운로드(server.py:974-983) | Electron이 저장하거나, 사이드카가 선택한 폴더에 쓴다(경로 모드) |

**독점 입력을 위한 Local 전용 모드**(Mac fbit, HWP, 그 밖의 비 OFL 폰트): 현재는 모든 입력이 `PUT /api/jobs/<id>/files?path=`
(server.py:567-632)를 통해 작업의 `upload/`로 복사되고, 미리보기와 zip은 작업 디렉터리 아래에 써진다. 로컬 모드는 다음과 같이 한다. Electron의 대화상자에서 온 절대 경로 목록을
토큰 보유자만 호출할 수 있는 새 엔드포인트로 받는다; 그 경로에서 제자리로 감지하고 변환한다(detect는 이미 경로에서 동작한다;
`plan_steps`는 `upload_dir`을 받으며, settings.py:1016-1027, 이는 폰트별 원본 루트가 된다); 출력은 선택한 출력 폴더에만 쓰고,
작업 파일은 작업 후 지워지는 임시 디렉터리에 둔다; 원본을 데이터 디렉터리에 복사하지 않으며 zip에 쓰지도 않는다(지금 zip에는 생성된 페이스와 라이선스 텍스트만 들어 있다, zipout.py). 이를 위한 테스트는
listen 소켓이 127.0.0.1 전용이고 출력 폴더와 임시 디렉터리 밖에는 아무것도 쓰이지 않음을 보여야 한다.

---

상위: [SVF maker 기능 점검](../maker-audit.ko.md) · 다음: [계획, 격차와 마감 근거](closing-evidence.ko.md)
