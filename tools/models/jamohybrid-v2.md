# jamohybrid-v2 weights

`jamohybrid-v2.npz` is the jamo split model of `tools/jamohybrid.py` (format `jamonet-1`, read by `tools/jamonet.py`).
It was the default from 2026-11-29 for a few hours and is **selectable, not the default** since a review measured a
collapse on the large-cell Neo Dunggeunmo faces (below); `--model tools/models/jamohybrid-v2.npz` selects it, and the
default weights are `jamohybrid-v1.npz`. Licence: MIT, like the code.
[NOTICE](../../NOTICE.md#model-weights-toolsmodels) says what it was trained on.

| Item | Value |
|---|---|
| file | `jamohybrid-v2.npz`, 911,158 bytes |
| sha256 | `3d69eff318422a485ce91c6b1b6c11ce704c069993e782886c1c9e2c288d689a` |
| model | U-Net, base 16 channels, 487,347 parameters as shipped (BatchNorm folded; 488,755 in torch), conditioned on L / V / T (embedding 16); fp16 |
| training command | `python3 tools/train_jamohybrid.py --manifest manifest-v2.tsv --base 16 --epochs 20 --seed 0 --sizes 9,12,16,24 --cache cache --out runs/ship-v2-b16` (443.2 s on an RTX 4090, 592 MiB peak) |
| numpy vs torch | on 14,656 training syllables: largest probability difference 1.3e-05 with float32 weights (the numpy code), 0.0073 with the shipped fp16 weights; 94 of 8,939,301 slot pixels change label at 0.5 |
| inference (numpy, 4 threads) | 2.8 s for 2,350 syllables, 12.0 s for 11,172 |

The fp16 rounding of the weights is the only source of the difference; the torch side runs with TF32 off for the
comparison. v1 carried 0.0040 / 15 flips on the same measure; the weights are marginally less well conditioned under
fp16, and the float32 parity is unchanged.

What v2 adds to v1 is the training source kind `ttf`: a composite TrueType syllable is one component per slot, so its
whole glyph gives a precomposed target and its parts give exact planes at any size. Every render is cached as npz
(with the font's sha256), so training needs no fonts. Nothing rendered is in this repository.

## Training sources

No bitmap of the proprietary sources is in this repository. The `svf` sources are this repository's faces; the `ttf`
sources are rendered at training time from the font named by the sha256. "Syllables" counts one per size and mode
rendered (a `ttf` source renders up to four sizes, mono and grey, at most 2,350 syllables each).

| name | kind | group | licence | file | sha256 | syllables |
|---|---|---|---|---|---|---|
| Seoul12 | npz | apple-seoul12 | proprietary (Apple): HangulTalk 7.1.2 planes = System 7.5.3 strikes | `Seoul12.npz` | `f900697f6ddff5c7f9d7483be324fe4c827e5f25d6fdaf6f39fd128be417a63f` | 2,350 |
| AppleMyungjo12 | npz | apple-am12 | proprietary (Apple): HangulTalk 7.1.2 planes = System 7.5.3 strikes | `AppleMyungjo12.npz` | `d6acca98786bf4f76ea20f8f0a80518e483f034385b25948b3b56eb5de50c190` | 2,350 |
| AppleMyungjo24 | npz | apple-am24 | proprietary (Apple): HangulTalk 7.1.2 planes = System 7.5.3 strikes | `AppleMyungjo24.npz` | `227a077d1aec710d272abbdf06df48db520280e67056f3f98fe839b631226fec` | 2,350 |
| AppleGothic24 | npz | apple-ag24 | proprietary (Apple): HangulTalk 7.1.2 planes = System 7.5.3 strikes | `AppleGothic24.npz` | `cce19195f9bcbc2fb5ad392321fd6c554c7767b46ba27871a28222a8a84a9153` | 2,349 |
| Gulim12 | npz | gulim | proprietary (Microsoft): Windows 95 gulim.ttc EBDT component strikes | `Gulim12.npz` | `ea495fbb93791b50efdde559bc987cbdec681267f5ca985e8851f05b94b46c02` | 1,928 |
| Gulim16 | npz | gulim | proprietary (Microsoft): Windows 95 gulim.ttc EBDT component strikes | `Gulim16.npz` | `d6b5e78a2c0fd0a2b8e056ccf54af06ef7cda91dfba0f4cc30aba90651b05c99` | 1,928 |
| Gotic12 | npz | ht10 | proprietary (Apple): HangulTalk 1.0 fbit composition | `Gotic12.npz` | `ea84282d19b22b1b4ef175c84abd154cbf106a6eaa664af2e114942a8f90c1b3` | 2,350 |
| Munjo12 | npz | ht10 | proprietary (Apple): HangulTalk 1.0 fbit composition | `Munjo12.npz` | `f65cd0a76211b232abc16a5ad285b69d72c6bc981d741938f1261696e93831b8` | 2,350 |
| Munjo16 | npz | ht10 | proprietary (Apple): HangulTalk 1.0 fbit composition | `Munjo16.npz` | `d56671be81e010cd72cd5c9af3e267f2b2e813830253a01a7bd0bac432731690` | 2,350 |
| Munjo24 | npz | ht10 | proprietary (Apple): HangulTalk 1.0 fbit composition | `Munjo24.npz` | `6af0db37fd745143032de2c77a838a81165e1707fbb5e5cdbec7e3828b7f43db` | 2,350 |
| MARUS20 | svf | maru | OFL-1.1 (MaruBuri) | `MARUS20.SVF` | `8ef71d81b0cce93d1af77e2b57806842b1c2b71d771907edbefec2fd7deb3f4d` | 2,350 |
| MARUS24 | svf | maru | OFL-1.1 (MaruBuri) | `MARUS24.SVF` | `8f5edb2f114955c1f59c31cff2701c16baadf7105e844da71b96f24579295014` | 2,350 |
| NEODG16A | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16A.SVF` | `ed5771be5ca55d7dedd3066d24db6bc4af397e3d3cc23f14d4a22e32a0f898ed` | 2,350 |
| NEODG16B | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16B.SVF` | `443d825f7e5d471ab11cc8bfa2dd6db1b3167a00a54b282483bbb4d0e60c8cc5` | 2,350 |
| NEODG16C | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16C.SVF` | `3b4d56ce7c2f4ec563db96a5f756edbcea5b0969eb17e93b01dbd138980d370a` | 2,350 |
| NEODG16D | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16D.SVF` | `7d97f0dba946d5ff93e733582aa6339f7928fd6a6f7024c6c13688272e2d9b91` | 2,350 |
| NEODG16E | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16E.SVF` | `7e3d6065d110be17c5f19bd5738601b17b50c4d90c6c20247f4a1a1df72f3749` | 2,350 |
| NEODG16F | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16F.SVF` | `4225caeeaab9a51022b96ae02ecff4ac76e5f4b54e8c4925fa981cbd150a4853` | 2,350 |
| NEODG16G | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG16G.SVF` | `e3c7d0209bf9c92eacd0402bc848a7a14aa6635f06fbebc439a293cec71765a7` | 2,350 |
| NEODG32 | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG32.SVF` | `a85e642724beedd7b07f476cefcf5567d8e79bc7c8a13c2c9a274f2f82323cbf` | 2,350 |
| NEODG32A | svf | neodg | OFL-1.1 (Neo Dunggeunmo) | `NEODG32A.SVF` | `be375f9cd4729a5e76efa21e4fc2777ecb783ee095fe5448a9c0a542ba6dd2cf` | 2,350 |
| NSQRB36 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRB36.SVF` | `e5473c10969f7efd7c9e2e201897bd498c79550ce11072d2f7abc37a0eb9cb85` | 2,350 |
| NSQRR36 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRR36.SVF` | `29c96b72d5e42957f617a118ceb9d6d8f5694e0536861627b430e786d9b0b83a` | 2,350 |
| SANS8J | svf | sans8j | OFL-1.1 / MIT (iolo SANS8J) | `SANS8J.SVF` | `18954398d318e7d54a5754b21ddcacdf8f667700b677bcb0f89e3ba48c14908d` | 2,350 |
| GOTHA16 | svf | gotha | OFL-1.1 (Gothic A1) | `GOTHA16.SVF` | `1b7835cf78e40cae34f7c023d44b81b12fdc0d49882ca726cdf4c04ccd675426` | 2,350 |
| GOTHA18 | svf | gotha | OFL-1.1 (Gothic A1) | `GOTHA18.SVF` | `b3241346f4830b1c983b80f183ed8fcab040deafcd3253ff852fb0f62c06c245` | 2,350 |
| GOTHA20 | svf | gotha | OFL-1.1 (Gothic A1) | `GOTHA20.SVF` | `457dafd4bf6735b5214122e68403e10f054d52fe14b8d91196c8248bb03c4351` | 2,350 |
| GOTHA24 | svf | gotha | OFL-1.1 (Gothic A1) | `GOTHA24.SVF` | `ca71204358649540a4fbf1b4ccc044d30fe8c95c45e59353c985840e4843216a` | 2,350 |
| GOTHB16 | svf | gothb | OFL-1.1 (Gothic A1) | `GOTHB16.SVF` | `c3e3fad04a0a6b5fa455048be9d3b742dbc94156dd7a03982ad84dab93c5caab` | 2,350 |
| GOTHB18 | svf | gothb | OFL-1.1 (Gothic A1) | `GOTHB18.SVF` | `8c22f7cdc19e78abeeb74a714ca4749e935858fa5e321c116f01ea53e73d22e0` | 2,350 |
| GOTHB20 | svf | gothb | OFL-1.1 (Gothic A1) | `GOTHB20.SVF` | `b37852e99c0e0bd820f547bb2b963200f01174cb3ff8f3289831144db0d7a775` | 2,350 |
| GOTHB24 | svf | gothb | OFL-1.1 (Gothic A1) | `GOTHB24.SVF` | `255d80b6b20fca24a45a59de0c98e8e22d52b32f145cb37e5cfcce32eeb9b604` | 2,350 |
| NDGPR16 | svf | ndgpr | OFL-1.1 (Neo Dunggeunmo Pro) | `NDGPR16.SVF` | `6756bdee2345bee22e4412f7b1f7ae1de69292bf412aeb63515fecb25fd46f70` | 2,350 |
| NDGPR32 | svf | ndgpr | OFL-1.1 (Neo Dunggeunmo Pro) | `NDGPR32.SVF` | `835f6ad25964fa72abf0f79747963bd27ae492610da070fb7260dd22417fd872` | 2,350 |
| NSQRB16 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRB16.SVF` | `d10b31699a52df8cf917ba4c840ab94a82189e8bfae4b57729c0ceb3b59ec134` | 2,350 |
| NSQRB18 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRB18.SVF` | `e548133a8d0c5c751a15b6e2560dde43270960d2a63e7358377c3facd7e8bf90` | 2,350 |
| NSQRB20 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRB20.SVF` | `53037329756a0ca3b282c3c277f0e45911b7a39f0f517405871d445ec71e2220` | 2,350 |
| NSQRB24 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRB24.SVF` | `a4defde68c1fd1798349dcf3a4f281b97a97328a023a7b46a72c6e2dd64868f1` | 2,350 |
| NSQRR16 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRR16.SVF` | `9267d4f09781db3e588743605ff535122a2d4da4d219e7326c905fae5f80e66b` | 2,350 |
| NSQRR18 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRR18.SVF` | `d45568c73d90c8f5fd4b458d2389feee4f7698d4d45438e4d52a3b012483573e` | 2,350 |
| NSQRR20 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRR20.SVF` | `fc6228234d8322b79b3cc7ac2c19d3ce2fc2a4b1734da78d99f5868dedcbd7d5` | 2,350 |
| NSQRR24 | svf | nsqr | OFL-1.1 (NanumSquareRound) | `NSQRR24.SVF` | `bbfc697c89c7974c806ee9e801293a6814afe2f96143eb6868bbad211cc5c9d1` | 2,350 |
| SGDAY16 | svf | sgday | OFL-1.1 (Single Day) | `SGDAY16.SVF` | `70ce173fc98285bfeb10847a5db8f1cd42bb33ce865437ab124d398f6a79256c` | 2,350 |
| SGDAY18 | svf | sgday | OFL-1.1 (Single Day) | `SGDAY18.SVF` | `bc8fff7cb6cd2b668f28e06fe14d10b8a39c3be8395780ef5d0820d1cc2a3b0d` | 2,350 |
| SGDAY20 | svf | sgday | OFL-1.1 (Single Day) | `SGDAY20.SVF` | `b89e63fd0e44a923f697accd117f3dba8432daa5d2df2e27532a2c0cd51faa05` | 2,350 |
| SGDAY24 | svf | sgday | OFL-1.1 (Single Day) | `SGDAY24.SVF` | `0dc8b9c7da13174552a4f02a7b39380450fb7f728b8c297ef86f531cfe875a81` | 2,350 |
| NanumGothic | ttf | ttf-nanumgothic | OFL-1.1 (Naver NanumGothic) | `NanumGothic.ttf` | `48a28e97b34fc8e5b157657633670cd1b7de126cfc414da65ce9c3d5bc8be733` | 16,450 |
| NanumMyeongjo | ttf | ttf-nanummyeongjo | OFL-1.1 (Naver NanumMyeongjo) | `NanumMyeongjo.ttf` | `a21faae83d2d16d11c639f04f25fbe410eda905969ad75eff50d63ca31569f25` | 14,100 |
| NanumBarunGothic | ttf | ttf-nanumbarun | OFL-1.1 (Naver NanumBarunGothic) | `NanumBarunGothic.ttf` | `9b872773134e2e4d8c0b17021266786576db06c843ede0d0b523b214a450756c` | 18,800 |
| NanumSquareRound | ttf | ttf-nanumsqround | OFL-1.1 (Naver NanumSquareRound) | `NanumSquareRoundR.ttf` | `52862fdf05b55ba886ca21998222d9598ef84c975e68046b9a8d8f1af09228a0` | 18,800 |
| NanumPen | ttf | ttf-nanumpen | OFL-1.1 (Naver Nanum Pen Script) | `NanumPen.ttf` | `0e1e2cc07fd5c5d181936ecaf97363263a8d4ae6b6151039ea83cb9002b63152` | 16,450 |
| D2Coding | ttf | ttf-d2coding | OFL-1.1 (Naver D2Coding) | `D2Coding-Regular.ttf` | `272cfb55b382b1939cc4f436b099ea225d7007d5b1188040255a81ed87ab16d7` | 18,800 |
| KoPubBatang | ttf | ttf-kopubbatang | OFL-1.1 (KoPub Batang, Korea Productivity Center) | `KoPubBatang-Regular.ttf` | `e7e51c6d8d1131d8dab207ad8da64be861070700b20b19fcb4cd13556d0cc27c` | 16,450 |
| NEXONLv1Gothic | ttf | ttf-nexonlv1 | Nexon typeface licence: free use, font files not to be modified or redistributed | `NEXONLv1GothicRegular.ttf` | `1cdab384930c49f8a7ee53001d0a46e2c2bd5d88b68153d6c7c6977a294f97e2` | 18,800 |
| NEXONLv2Gothic | ttf | ttf-nexonlv2 | Nexon typeface licence: free use, font files not to be modified or redistributed | `NEXON Lv2 Gothic.ttf` | `389ad546769c0cb958b1c5c5c1d4b473867b433e0a6697b01907c7d7e1565c60` | 18,800 |
| KakaoSmallSans | ttf | ttf-kakaosmall | OFL-1.1 (Kakao Small Sans) | `KakaoSmallSans-Regular.ttf` | `8a88877006a18f92bc41af86b363481eaa51d97a61c197dda8a7840de2bbb831` | 16,450 |
| NeoDunggeunmo | ttf | ttf-neodgm | OFL-1.1 (NeoDunggeunmo) | `neodgm.ttf` | `77305267996073aae07bad9313dad2e306a4128e55bfafbed4c41558fee57b4d` | 18,800 |
| WenQuanYiZenHei | ttf | ttf-wqy | GPL-2.0 with font embedding exception (WenQuanYi Zen Hei) | `wqy-zenhei.ttc#0` | `79c18ebe7b811951e8311bad7103ebeae8c337ed9988ea69e8a78a66cfe029b9` | 16,450 |
| UnDotum | ttf | ttf-un | GPL-2.0 with font embedding exception (Un fonts) | `UnDotum.ttf` | `16eb6a671826b7eab164a7af5214f5cea8830680a5dbbad490125c7e340ba22f` | 16,450 |
| UnShinmun | ttf | ttf-un | GPL-2.0 with font embedding exception (Un fonts) | `UnShinmun.ttf` | `5375a3381f50a4d7f8432bf5f42ba4051d27c96d9893e39d7cc7066bf427fa81` | 14,100 |
| GulimXP | ttf | ttf-windows-gulim | proprietary (Microsoft / Hanyang): Windows XP gulim.ttc | `gulim.ttc#0` | `ed7502755424c560f4538647eff0833b738fe7f3f4ba4de8fca9ff8c4d6a776c` | 16,450 |
| DotumXP | ttf | ttf-windows-gulim | proprietary (Microsoft / Hanyang): Windows XP gulim.ttc | `gulim.ttc#2` | `ed7502755424c560f4538647eff0833b738fe7f3f4ba4de8fca9ff8c4d6a776c` | 16,450 |
| BatangXP | ttf | ttf-windows-gulim | proprietary (Microsoft / Hanyang): Windows XP batang.ttc | `batang.ttc#0` | `0ea38ac53e8d293a9598d913cb49740808164dfef972b10bfd3115159c5ac2c8` | 14,100 |
| GungsuhXP | ttf | ttf-windows-gulim | proprietary (Microsoft / Hanyang): Windows XP batang.ttc | `batang.ttc#2` | `0ea38ac53e8d293a9598d913cb49740808164dfef972b10bfd3115159c5ac2c8` | 16,450 |
| NewGulim | ttf | ttf-windows-gulim | proprietary (Microsoft): Windows New Gulim | `NGULIM.TTF` | `871b6190046c01ccabf52c80e393af623176c1a30a86a8a297f6f1acfbdd9b43` | 16,450 |
| PyunjiR | ttf | ttf-windows-ms | proprietary (Microsoft): Windows Pyunji R | `HMFMPYUN.TTF` | `39d01b794c09d199f08248656aee098f208ebde82fb87cd395714546863cbc37` | 16,450 |
| MagicR | ttf | ttf-windows-ms | proprietary (Microsoft): Windows Magic R | `HMKMMAG.TTF` | `ee9a3250e1198ac5960f9ead0cf4d32c99b80a4adc94ed782526e2ddd4853529` | 11,750 |
| AmiR | ttf | ttf-windows-ms | proprietary (Microsoft): Windows Ami R | `HMKMAMI.TTF` | `ca0da5f083be40d27772d4482f05947c3c5091585189aadc64900aaf914baf3f` | 16,450 |
| HeadlineR | ttf | ttf-windows-ms | proprietary (Microsoft): Windows Headline R | `HMKMRHD.TTF` | `950272dc7af1fb7cdd4c33f74f0619256b9ac84d5d3815f1c295b590bd2243e2` | 14,100 |
| UnBatang | ttf | ttf-un | GPL-2.0 with font embedding exception (Un fonts) | `UnBatang.ttf` | `69e00dea29f5fa66e8be583e970963078e6f4c5637adbd370595669e82cf05f8` | 14,100 |
| GothicA1 | ttf | ttf-gothica1 | OFL-1.1 (Gothic A1) | `GothicA1-Regular.ttf` | `211151bea98098c579610ab1114bb1bfe909057207db561f357b896d076c21ac` | 18,800 |
| SingleDay | ttf | ttf-singleday | OFL-1.1 (Single Day) | `SingleDay-Regular.ttf` | `716ff67a4b0675b35c26d60a4bb83173f7d153ab754474ed36c3369593ca1ca8` | 18,800 |

- Kind `npz`: ground-truth sets prepared outside this repository from the fonts named in the licence column.
  - Apple: HangulTalk 7.1.2 jamo planes, equal to the System 7.5.3 strikes of the same family.
  - Gulim: the Windows 95 strike syllables built from jamo component bitmaps (1,928 per size).
  - HangulTalk 1.0: compositions by the fonts' own rule.
- Kind `svf`: this repository's 1 bpp jamo-set faces (composed syllables and their pieces).
- Kind `ttf`: composite fonts, rendered by the split-whole recipe of the zero-shot research: the whole composite is
  loaded, its scaled outline split by the components' contour ranges, and the whole and each part rasterised by the
  same FreeType rasteriser. Mode m is the monochrome rasteriser on the outline hinted by the font's own bytecode with
  the auto-hinter off (what `mkfont.py` renders); mode g is the grey rasteriser on the unhinted outline, a pixel on at
  coverage 0.5. A whole-on pixel no part has goes to the part with the most coverage; a (font, size, mode) where that
  rule decides more than 2 % of the ink is dropped (9 px grey is dropped for most of them). The component order is
  found per font; Un Batang and the Un fonts are I, F, M. Sizes 9, 12, 16, 24, at most 2,350 syllables each, evenly
  spaced over the font's composite syllables, so the KS 2,350 and the other 8,822 both stay. Each lineage carries the
  weight of one source, not one per face.
- **Proprietary sources, named honestly.** Apple: HangulTalk 7.1.2 / 1.0 bitmaps (kind `npz`). Microsoft: Windows 95
  `gulim.ttc` `EBDT` strikes (kind `npz`); the Windows XP outlines of Gulim, Dotum, Batang and Gungsuh, New Gulim,
  Pyunji, Magic, Ami and Headline (kind `ttf`). **No font file or rendered bitmap of any of them is included**; the
  weights are a statistical summary.
- Open and free licences: Naver (NanumGothic, NanumMyeongjo, NanumBarunGothic, NanumSquareRound, Nanum Pen Script,
  D2Coding) and Kakao Small Sans, Neo Dunggeunmo, KoPub Batang, Gothic A1, Single Day under OFL-1.1; the Un fonts and
  WenQuanYi Zen Hei under GPL-2.0 with a font embedding exception; the NEXON Lv1 / Lv2 Gothic under Nexon's typeface
  licence (free use, the font files are not to be modified or redistributed).

## Evaluation

Label accuracy is the share of ink pixels the model gives to the right slot; "exact" counts syllables whose planes
are wholly right. Every number below is from a model trained without the held-out source or lineage (a fold), or, for
v1 on the composite labels, from the shipped v1 weights, which never saw a composite TrueType font.

### (a) the bitmap folds of `jamohybrid-v1.md` (no regress beyond 0.002)

Same fold command as v1 with the composite sources added (`--holdout GROUP ... --eval GROUP ...`, base 16, 20 epochs).

| held-out group | v1 | v2 |
|---|---|---|
| Seoul 12 | 0.998 | 0.998 |
| AppleMyungjo 12 | 0.988 | 0.993 |
| AppleMyungjo 24 | 0.994 | 0.996 |
| AppleGothic 24 | 0.997 | 0.998 |
| Windows 95 Gulim 12 / 16 | 0.991 / 0.986 | 0.992 / 0.986 |
| SANS8J | 0.997 | 0.997 |
| Neo Dunggeunmo Pro 16 / 32 | 0.955 / 0.962 | 0.990 / 0.993 |
| Single Day 16 / 18 / 20 / 24 | 0.970 / 0.949 / 0.976 / 0.987 | 0.973 / 0.974 / 0.985 / 0.989 |
| Gothic A1 SVF 16 / 18 / 20 / 24 (A; B) | not in v1's table | 0.958 / 0.968 / 0.970 / 0.970; 0.929 / 0.951 / 0.957 / 0.956 |

The largest drop against v1's fold numbers is 0.0004 (Seoul 12, SANS8J 0.0003): inside the 0.002 the card allows. The
Neo Dunggeunmo Pro and Single Day folds gain 0.008-0.035.

### (b) held-out composite lineages, mono / grey (v1 never saw these labels)

| face | 9 m | 12 m | 12 g | 16 m | 16 g | 24 m | 24 g |
|---|---|---|---|---|---|---|---|
| Gulim (Windows XP) v1 | 0.940 | 0.978 | 0.969 | 0.991 | 0.982 | 0.993 | 0.995 |
| Gulim (Windows XP) v2 | 0.963 | 0.985 | 0.990 | 0.995 | 0.994 | 0.996 | 0.996 |
| Un Batang v1 | 0.912 | 0.959 | - | 0.982 | 0.973 | 0.991 | 0.990 |
| Un Batang v2 | 0.957 | 0.981 | - | 0.992 | 0.980 | 0.995 | 0.994 |
| Single Day v1 | 0.975 | 0.986 | 0.982 | 0.990 | 0.987 | 0.995 | 0.994 |
| Single Day v2 | 0.982 | 0.989 | 0.986 | 0.988 | 0.984 | 0.992 | 0.991 |
| Gothic A1 v1 | 0.960 | 0.985 | 0.979 | 0.990 | 0.990 | 0.995 | 0.996 |
| Gothic A1 v2 | 0.976 | 0.990 | 0.990 | 0.992 | 0.993 | 0.996 | 0.996 |

The targets improve: Gulim 12 mono 0.978 to 0.985 and 24 mono 0.993 to 0.996, Single Day 12 mono 0.986 to 0.989,
Un Batang 12 mono 0.959 to 0.981. Grey gains more than mono (Gulim 12 g 0.969 to 0.990). Not every cell is a gain:
Single Day 16 and 24 lose 0.002-0.003, and its 9 px grey loses 0.006. Un Dotum at 12 mono 0.987 to 0.994 and Un
Shinmun 12 mono 0.952 to 0.966 (16 grey 0.975 to 0.971).

### (c) built faces, `jamohybrid.py` default, fold model of each held-out lineage

| font, size | v1 | v2 | gates failing |
|---|---|---|---|
| Gulim 12 | 0.9916, 27,948 B | 0.9908, 27,580 B | 0 / 0 |
| Gulim 24 | 0.9952, 41,544 B | 0.9942, 41,200 B | 0 / 0 |
| Single Day 12 | 0.9954, 20,848 B | 0.9956, 21,572 B | 0 / 0 |
| Un Batang 12 | 0.9800, 39,812 B | 0.9805, 38,872 B | 0 / 0 |
| Gothic A1 12 | 0.9652, 48,068 B | 0.9656, 48,072 B | 0 / 0 |

Composition is flat (within 0.001 either way) while the split is measurably better: grouping, not splitting, is what
limits a built face, as the zero-shot research found.

### (d) hard set (`research/hardset` `bench.py`, 240 syllables, the same rasters on both sides)

| face | v1 IoU | v2 IoU | exact | gates | thin pieces |
|---|---|---|---|---|---|
| NanumGothic 16 | 0.943 | 0.948 | 0.242 / 0.242 | 7 / 7 | 18 / 14 |
| Gulim 12 (Windows XP) | 0.978 | 0.978 | 0.654 / 0.608 | 3 / 3 | 7 / 8 |

### (e) the Neo Dunggeunmo regression (found in review, 2026-11-29)

Label accuracy on the repository's open Neo Dunggeunmo faces, same rasters and loader for both models:

| face | cell | canvas | v1 | v2 | Δ |
|---|---|---|---|---|---|
| NEODG16A / B / C / G | 16x16 | 32 | 0.903-0.929 | 0.897-0.928 | -0.002 to -0.007 |
| NEODG16D | 22x22 | 32 | 0.9582 | 0.8936 | **-0.065** |
| NEODG16E | 18x24 | 32 | 0.9586 | 0.9222 | **-0.036** |
| NEODG16F | 20x24 | 32 | 0.9500 | 0.9144 | **-0.036** |
| NEODG32 | 36x36 | 40 | 0.9841 | 0.9302 | **-0.054** |
| NEODG32A | 46x54 | 56 | 0.9719 | 0.7733 | **-0.199** (0 exact syllables) |
| NDGPR16 (Pro) | 16x16 | 32 | 0.9913 | 0.9939 | +0.003 |
| NDGPR32 (Pro) | 32x32 | 32 | 0.9940 | 0.9942 | 0.000 |

Every face above is in v2's training data, so this is a failure to fit, not a generalisation gap: the model puts the
initial's ink 2.6 px right of its true centre and the medial's 4 px left on NEODG32A. It is not a shift (the best
translation recovers nothing), and it is not the canvas size or the family (NSQR 36, canvas 40, gains 0.007; the Pro
faces at the same family are fine); it is the Neo Dunggeunmo base faces at cells above 16 px, the faces with the
sparsest, thinnest ink per canvas. Four independently trained v2-recipe fold models show it too (NEODG32A 0.802-0.866),
so it is the recipe (the composite sources in the training mix), not one run.

Built faces are much less sensitive than the split, which is why the earlier criteria did not catch it:

| built face | v1 | v2 |
|---|---|---|
| NEODG16 (Neo Dunggeunmo 16, the repository's precomposed source) | 0.9914, 260 pieces, 2,116 / 2,357 exact | 0.9879, 247 pieces, 2,142 / 2,357 exact |
| Neo Dunggeunmo Pro 16 (composed from NDGPR16.SVF) | 0.9961, 328 pieces, 8,241 / 11,172 | 0.9946, 312 pieces, 7,540 / 11,172 |
| Neo Dunggeunmo Pro 32 (composed from NDGPR32.SVF) | 0.9985, 332 pieces, 7,554 / 11,172 | 0.9989, 329 pieces, 8,005 / 11,172 |

No gate fails and no face is blank, so the damage is a composition cost of 0.0015-0.0035 rather than a broken build —
but the split that a 32-54 px pixel source gets is what matters, and there v2 is 0.05-0.20 below v1.

## Decision

**Not the default.** It was made the default on 2026-11-29 on the evidence of (a)-(d), then a review measured (e): on
the Neo Dunggeunmo base faces at 18-54 px cells, which are in the repository and in the training set, v2 splits the
initial and the medial into the wrong pixels (NEODG32A 0.9719 to 0.7733, 0 exact syllables), and every v2-recipe model
reproduces it. The gains in (a)-(d) are real and the built-face cost is small, so the weights stay in the repository
and `--model tools/models/jamohybrid-v2.npz` selects them, where the TrueType designers of (a)-(c) are the target and
no large-cell pixel source is in play. v1 is the default until the composite mix stops overriding those faces; the
line to follow is either up-weighting the sparse large-cell sources or giving the model a canvas-geometry input (the
`--ppem` and `--coord` variants of the scaling study did not fix it, and `--ppem` was much worse overall).

## Reproducing

The manifest (`name`, `kind`, `path`, `group`, `weight`, `licence`, `note`) and the render cache are outside this
repository: the fonts of the proprietary and most open sources were not distributed here, and the rendered labels are
derived from font bitmaps. `tools/train_jamohybrid.py --help` documents the format; a `ttf` source needs `fontTools`
and `freetype-py` once, at render time only.
