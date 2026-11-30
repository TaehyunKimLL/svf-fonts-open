# jamohybrid-v1 weights

`jamohybrid-v1.npz` is the jamo split model of `tools/jamohybrid.py` (format `jamonet-1`, read by `tools/jamonet.py`).
Licence: MIT, like the code. [NOTICE](../../NOTICE.md#model-weights-toolsmodels) says what it was trained on.

| Item | Value |
|---|---|
| file | `jamohybrid-v1.npz`, 910,733 bytes |
| sha256 | `9cfc3547d894e98ef66113f6956a22d5465fa9376ba400e54d0bb649a67e016a` |
| model | U-Net, base 16 channels, 487,347 parameters as shipped (BatchNorm folded; 488,755 in torch), conditioned on L / V / T (embedding 16); fp16 |
| training command | `python3 tools/train_jamohybrid.py --manifest manifest-v1.tsv --epochs 20 --base 16 --seed 0 --out runs/b16-ship3 --eval apple-seoul12 gulim sans8j` (89.4 s on one GPU, 591 MiB peak) |
| numpy vs torch | on 2,944 training syllables: largest probability difference 3.7e-06 with float32 weights (the numpy code), 0.0040 with the shipped fp16 weights; 15 of 1,918,350 slot pixels change label at 0.5 |
| inference (numpy, 4 CPU threads) | 3.2 s for 2,357 syllables, 14.8 s for 11,172 |

The fp16 rounding of the weights is the only source of the difference; the torch side runs with TF32 off for the comparison.

## Training sources

No bitmap of the proprietary sources (kind `npz`) is in this repository. The `svf` sources are this repository's faces. The sha256 is that of the file the training script read.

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

- Kind `npz`: ground-truth sets prepared outside this repository from the fonts named in the licence column.
  - Apple: HangulTalk 7.1.2 jamo planes, equal to the System 7.5.3 strikes of the same family.
  - Gulim: the Windows 95 strike syllables built from jamo component bitmaps (1,928 per size).
  - HangulTalk 1.0: compositions by the fonts' own rule.
- Kind `svf`: this repository's 1 bpp jamo-set faces (composed syllables and their pieces).

## Evaluation (held-out folds)

Each fold trains without one group (same command with `--holdout GROUP --eval GROUP`) and measures it: the share of ink pixels in the right slot (label accuracy) of the model's planes.

| held-out group | base 16 | base 32 |
|---|---|---|
| Seoul 12 | 0.998 | 0.997 |
| AppleMyungjo 12 | 0.988 | 0.989 |
| AppleMyungjo 24 | 0.994 | 0.995 |
| AppleGothic 24 | 0.997 | 0.996 |
| Windows 95 Gulim 12 / 16 | 0.991 / 0.986 | 0.991 / 0.986 |
| SANS8J | 0.997 | 0.998 |
| Neo Dunggeunmo Pro 16 / 32 | 0.955 / 0.962 | 0.949 / 0.951 |
| Single Day 16 / 18 / 20 / 24 | 0.970 / 0.949 / 0.976 / 0.987 | 0.972 / 0.945 / 0.976 / 0.987 |

Base 16 is never more than 0.002 below base 32 on a held-out face, and is shipped.

Faces built by `jamohybrid.py` with the fold model of each held-out face: bytes, composed IoU against the precomposed face, label accuracy of the built face's pieces.

| face | standard limits | `--big` |
|---|---|---|
| Seoul 12 | 14,088 B, 0.993, 0.995 | 17,920 B, 0.998, 1.000 |
| AppleMyungjo 12 | 18,160 B, 0.982, 0.984 | 34,980 B, 0.995, 0.992 |
| AppleMyungjo 24 | 29,784 B, 0.985, 0.990 | 44,592 B, 0.998, 0.997 |
| AppleGothic 24 | 28,096 B, 0.995, 0.996 | 44,732 B, 0.998, 0.998 |
| Gulim 12 | 23,736 B, 0.949, 0.958 | 35,172 B, 0.982, 0.984 |
| Gulim 16 | 26,220 B, 0.931, 0.948 | 42,980 B, 0.979, 0.982 |

For comparison, `jamoset.py --layout adaptive` on the same faces: 43-96 KB, IoU 0.973-0.999, label accuracy 0.66-0.73 (Gulim, on its 1,928 component syllables: 0.68 / 0.70).

## Retrained with mixed-face batches (2026-11-30): not adopted

Question (audit row R1, card t_0645f7a1): the shipped weights come from a trainer that draws every batch from one face, and
BatchNorm then sees one face's statistics per step. A research run (E1) found that this under-fits the sparse pixel faces
and is seed-unstable; four faces of the same canvas per batch fixed that there. Would the same change, on this note's own
manifest, make better default weights? The answer is no, for the reason in the last subsection. The default weights are
unchanged; the trainer gained an option.

**What was run.** `--mix-faces 4` (new option, default 1 = the code that made the shipped weights): the first face is drawn
by rows x weight as before, up to three more are drawn the same way and kept when their canvas side and scale equal the
first's (up to 8 tries per slot; a face alone on its canvas keeps a one-face batch), and the batch takes `128 // N` rows from
each. Everything else is the shipped recipe: `manifest-v1.tsv` (the same 46 sources: sha256 and syllable counts equal to
the shipped run's provenance), base 16, 4 stages, 20 epochs, the same number of steps, AdamW 2e-3 one cycle, the same
shifts and loss. Three seeds (0, 1, 2), plus one control, the shipped sampler (`--mix-faces 1`) with the new code at seed 0.
97.5 % of the steps held more than one face. Each run took 330 s with four sharing one RTX 4090 (592 MiB peak); the numpy
parity check of each export passed as for the shipped file (float32 difference 3.5e-06 to 4.4e-06).

| run | seed | sampler | sha256 | bytes |
|---|---|---|---|---|
| shipped (`b16-ship3`) | 0 | one face | `9cfc3547d894e98ef66113f6956a22d5465fa9376ba400e54d0bb649a67e016a` | 910,733 |
| `b16-ship`, `b16-ship2` | 0 | one face | `42f8677f...`, `79632002...` | |
| control | 0 | one face | `50e34d6490a0325f788000a3c77ddf3afb3c47a824453de97a4aac6c4dc999f3` | 910,591 |
| mixed s0 | 0 | 4 faces | `16c0d88d2364117bf34be6fa6b0adb11ca69556b4ac4406d2f1b91e261cc00a9` | 910,142 |
| mixed s1 | 1 | 4 faces | `46e97ccae8c4657a97e7ff084293f4d356d1def4f5468cec454333a4da6851e0` | 910,511 |
| mixed s2 | 2 | 4 faces | `14dfb5173900866f54896fb69951f2cf06a42db93e51f0dc450c01d5478b715b` | 910,384 |

The four one-face runs (the three shipped-recipe runs on pc `~/work/jamo-hybrid/runs/b16-ship*` and the control) are the
noise reference: same recipe and seed, four different weight files. The mixed weights are not in this repository; they
are kept on pc under `~/work/jamo-hybrid/runs/v1m-mix4-s{0,1,2}`.

**Decision rule** (stated before the runs): adopt when no face loses by more than the seed band and the sparse faces
improve. Band for a face = the larger of 0.002 (the same-seed difference measured for this recipe) and twice the standard
deviation of the four one-face runs on that face. A gain or loss is the difference of the means.

### Fit on the training faces (label accuracy, share of ink pixels in the right slot, numpy forward pass, fp16 weights)

One-face: mean of four runs (range). Mixed: mean of three seeds (range). All 46 sources were scored; 19 gain, 25 are within
the band, 2 lose. The sparse faces, the faces of the bitmap folds below, and every face that loses or moves by more than
0.01:

| face | one-face | mixed | difference | band |
|---|---|---|---|---|
| NEODG16A / B / C | 0.929 / 0.922 / 0.929 (0.921-0.930) | 0.965 / 0.960 / 0.965 (0.932-0.981) | +0.037 | 0.002 |
| NEODG16D / E / F | 0.960 / 0.963 / 0.958 | 0.9975 / 0.9977 / 0.9979 | +0.038 / +0.035 / +0.040 | 0.004-0.011 |
| NEODG16G | 0.904 (0.901-0.910) | 0.951 (0.936-0.963) | +0.047 | 0.008 |
| NEODG32 | 0.985 (0.980-0.991) | 0.9997 | +0.015 | 0.009 |
| NEODG32A | 0.975 (0.964-0.989) | 0.996 (0.995-0.997) | +0.021 | 0.021 (inside the band) |
| NSQRB36 / NSQRR36 | 0.964 / 0.977 | 0.972 / 0.979 | +0.008 / +0.002 | 0.002 |
| NSQRB16 / NSQRR16 | 0.960 / 0.971 | 0.972 / 0.976 | +0.011 / +0.005 | 0.005 / 0.002 |
| GOTHB16 | 0.927 (0.918-0.937) | 0.955 (0.954-0.956) | +0.027 | 0.017 |
| GOTHA16 | 0.960 | 0.970 | +0.010 | 0.005 |
| SGDAY16 | 0.988 | 0.9956 | +0.008 | 0.004 |
| MARUS20 / 24 | 0.970 / 0.972 | 0.9705 / 0.9725 | +0.0006 / +0.0004 | 0.002 |
| Gulim 16 | 0.992 (0.991-0.993) | 0.996 | +0.004 | 0.002 |
| Munjo 16 | 0.9945 (0.9915-0.9961) | 0.9985 | +0.004 | 0.004 |
| Seoul 12, AppleMyungjo 12 / 24, AppleGothic 24, Gulim 12 | 0.9956-0.9993 | 0.9966-0.9997 | +0.0003 to +0.0010 | 0.002 |
| **SANS8J** | 0.9981 (0.9976-0.9982) | 0.9953 (0.9935-0.9987) | **-0.0028** | 0.002 |
| **NDGPR16** | 0.9920 (0.9913-0.9932) | 0.9779 (0.9704-0.9926) | **-0.0141** | 0.002 |
| NDGPR32 | 0.9945 | 0.9960 | +0.0014 | 0.002 |

The sparse Neo Dunggeunmo faces, GOTHB16 and the NSQR faces improve by 0.01-0.05, as E1 found. They also depend on the seed
(NEODG16A: 0.981 / 0.938 / 0.978 for seeds 0 / 1 / 2). Galmuri 11 is not a source of this manifest and has no slot planes,
so it has no label accuracy; its built-face IoU is below.

### Held-out folds (the evaluation section's folds, retrained with mixed batches)

Each fold holds out one group (`--holdout G --eval G`), seed 0, base 16, as in the evaluation section; the one-face column
is that section's run. Label accuracy; a difference under 0.002 is noise. NDGPR and SGDAY were rerun with seeds 1 and 2 for
both samplers (the Neo Dunggeunmo and Single Day faces whose group differs from the held-out one stay in training, as before).

| held-out | one-face | mixed | difference |
|---|---|---|---|
| Seoul 12 | 0.9976 | 0.9976 | 0.0000 |
| AppleMyungjo 12 / 24 | 0.9881 / 0.9940 | 0.9874 / 0.9943 | -0.0007 / +0.0003 |
| AppleGothic 24 | 0.9970 | 0.9963 | -0.0007 |
| Gulim 12 / 16 | 0.9905 / 0.9863 | 0.9905 / 0.9862 | 0.0000 / -0.0001 |
| SANS8J | 0.9966 | 0.9958 | -0.0008 |
| **NDGPR 16 / 32**, 3 seeds each | 0.970 / 0.976 (0.955-0.982, 0.962-0.983) | **0.923 / 0.931** (0.922-0.924, 0.928-0.934) | **-0.047 / -0.045** |
| SGDAY 16 / 18 / 20 / 24, 3 seeds each | 0.973 / 0.965 / 0.981 / 0.987 | 0.980 / 0.961 / 0.973 / 0.987 | +0.007 / -0.004 / -0.008 / 0.000 |

The Apple, Gulim and SANS8J folds do not move. Neo Dunggeunmo Pro, held out, loses 0.047 with every seed, far outside the
one-face seed spread (sd 0.014); Single Day 20 loses 0.008 (the band is 0.008: twice the one-face sd).

Faces built by `jamohybrid.py` (current tools, standard limits / `--big`) with each fold model, bytes, composed IoU, label
accuracy of the built pieces; one-face / mixed. These rebuilt numbers differ from the evaluation section's table, which was
made with an earlier builder; the comparison is between the two columns. Seed 0, so differences under 0.002 are noise.

| face | standard | `--big` |
|---|---|---|
| Seoul 12 | 7,996 B 0.9970 0.9979 / 7,996 B 0.9971 0.9978 | 15,940 B 0.9958 0.9969 / 15,940 B 0.9958 0.9968 |
| AppleMyungjo 12 | 15,136 B 0.9916 0.9914 / 17,416 B 0.9930 0.9920 | 22,516 B 0.9951 0.9923 / 22,624 B 0.9948 0.9937 |
| AppleMyungjo 24 | 29,148 B 0.9926 0.9949 / 29,304 B 0.9929 0.9950 | 34,308 B 0.9958 0.9966 / 34,480 B 0.9962 0.9966 |
| AppleGothic 24 | 25,112 B 0.9960 0.9975 / 25,120 B 0.9958 0.9966 | 33,284 B 0.9986 0.9984 / 32,928 B 0.9984 0.9976 |
| Gulim 12 | 29,072 B 0.9879 0.9874 / 28,748 B 0.9875 0.9869 | 29,688 B 0.9887 0.9876 / 29,468 B 0.9883 0.9872 |
| Gulim 16 | 34,048 B 0.9700 0.9734 / 33,960 B 0.9688 0.9736 | 41,748 B 0.9743 0.9755 / 42,416 B 0.9739 0.9749 |

Built faces: flat within 0.0012 IoU everywhere (AppleMyungjo 12 at standard limits +0.0014 with 2.3 KB more, a different
point of the class-cap ladder).

### Hard-set anchors and full builds (shipped tools, default builder)

Faces built from every syllable of the TrueType font with the weights named, scored on the 240-syllable hard set (mean IoU
against the source raster). The anchors are NanumGothic 16 and Windows XP Gulim 12 (0.9434 and 0.9777 in the hard-set
report with the shipped weights; 0.9430 and 0.9777 rebuilt here with today's builder). IoU over all 11,172 syllables in
brackets, and the class cap the default ladder chose.

| weights | NanumGothic 16 | Gulim XP 12 |
|---|---|---|
| shipped | 0.9430 (0.9799, 12x12) | 0.9777 (0.9916, 8x8) |
| control (one-face, seed 0) | 0.9462 (0.9797, 12x12) | 0.9771 (0.9914, 8x8) |
| mixed s0 | 0.9464 (0.9802, 12x12) | 0.9783 (0.9926, 8x8) |
| mixed s1 | 0.9230 (0.9743, 12x6) | 0.9785 (0.9924, 8x8) |
| mixed s2 | 0.9392 (0.9801, 12x12) | 0.9863 (0.9929, 12x6) |

At the same class cap the full-face IoU is equal within 0.0005 (Nanum 12x12: 0.9799 shipped, 0.9802 / 0.9785 / 0.9801
mixed). The 0.923 of seed 1 is the ladder: its 12x12 point is 0.0014 lower, which makes the 12x6 point the smallest within
0.005 of the best, and the hard set then loses 0.02. The one-face control moves the same anchors by +0.003 / -0.0006, so
the hard-set noise of one weight file is about 0.003 before a ladder step, 0.02 with one.
Galmuri 11 (16 x 16 raster of `jamo-gt`, not a source, no planes; built at standard limits): shipped 20,948 B IoU 0.9818,
control 20,956 B 0.9817, mixed 21,148 / 21,008 / 21,024 B 0.9826 / 0.9820 / 0.9821 (flat within 0.001).

### Why it is not adopted

Two faces lose beyond the band, both on the same 16 x 16 canvas as the sparse faces that gain: NDGPR16 in training (-0.014)
and, held out, Neo Dunggeunmo Pro (-0.047 with all three seeds), and SANS8J (-0.003). The fitted loss is seed-dependent
(seed 1: NDGPR16 0.9926, SANS8J 0.9987, but NEODG16A 0.938); the held-out loss is not.

The manifest contradicts itself. Where two of its faces have the same bitmap for a syllable, their slot labels differ:
NEODG16A and NDGPR16 share 1,507 identical 16 x 16 syllables and label 6.2 % of their ink pixels differently; NEODG16A against
NEODG16G, 766 syllables, 6.7 %; against SANS8J, 274 syllables, 8.2 %; NEODG16G against NDGPR16, 488 syllables, 9.3 %. These
are different designers' decisions about where one jamo ends. With one face per batch the BatchNorm statistics of the batch
tell the network which face it is looking at, so it can keep both conventions, at the price of the under-fit the mixed
batches remove. With four faces per batch the cue is gone, the network has to answer one way for identical input, and the
face that follows the minority convention loses (NDGPR16 and SANS8J against the three NEODG16A-C faces, which are the same
design at 2,343 identical syllables); a held-out face gets the majority's convention. This is read from the
measurements above and has not been tested by an ablation. The remedy would be a different recipe (a face or convention
input, or dropping the faces that contradict), which changes the model rather than its sampler and is not part of this
retraining.

**Decision.** `jamohybrid-v1.npz` stays the default; the file, its sha256 above, NOTICE and the tests that pin it are
unchanged. `--mix-faces N` stays in the trainer, default 1. Do not cite "the shipped v1 under-fits its sparse sources" as a
defect to fix by mixing alone: it is the price of two labelings of the same pixels. E1's mixed-batch recipe measures
against a mixed-batch baseline, which this retraining reproduces on the sparse faces (+0.01 to +0.05) while exposing
the contradiction.
