# Git 기여도 및 증거 보존 분석

## 조사 기준과 한계

이 문서의 상태·커밋 수·명령 실행 여부는 저작권 헤더를 추가하기 전 최초 분석 및 문서 작성 단계의 스냅샷이다. 이후의 커밋·원격 반영 상태와 구분한다.

- 조사일: 2026-11-23 (Asia/Seoul)
- 저장소: `2026-sunrin-104-5/main` / `https://github.com/2026-sunrin-104-5/main`
- remote: `origin`의 fetch·push URL 모두 위 저장소의 `.git` URL
- 현재 브랜치: `feat/unity-mvp`
- 기준 HEAD: `50ab4939aac09aa4997ffcf9b86d17c120e06c02`
- 기준 tree: `eaacc0821a5371ce76ebe628c25fbee5fb448888`
- GitHub 읽기 전용 조회: PRIVATE, 기본 브랜치 main, viewerPermission ADMIN, licenseInfo null. 관리 권한이 있다는 사실은 코드 저작권 귀속을 의미하지 않는다.
- shallow clone이 아님. 로컬 refs에서 도달 가능한 커밋은 41개이며 모두 현재 HEAD의 조상이다. 병합 커밋 7개를 포함한다. 서버 브랜치 5개의 SHA도 조회 당시 로컬 원격 추적 refs와 일치했다. 원격 fetch·push는 실행하지 않았다.
- Git author·committer 및 blame은 자기신고 메타데이터와 이력을 분석하는 수단이며 법적 저작권 귀속의 확정 자료가 아니다. 삭제된 원격 브랜치·도달 불가능 객체·Git 밖의 대화·공동 편집은 전수 확인하지 않았다.

사용자는 직접 작성 코드 전부를 혼자 제작했으며 이미지 일부는 예외라고 진술했다. 또한 코드 사용을 허락한 사실이 없고 현재도 허락하지 않는다고 밝혔다. 문서는 이 진술을 반영하되, 조사 결과와 진술의 출처를 구분한다. Git 밖의 이용허락이나 양도·공동저작 여부는 확인되지 않았으며, 이용허락이 있었다고 전제하지 않는다.

## 작성자·커미터와 기여 해석

| Git author | Git committer | 커밋 수 | 확인된 범위 |
| --- | --- | ---: | --- |
| `aodjo <jjoons2010@gmail.com>` | `aodjo <jjoons2010@gmail.com>` | 40 | 아래 모든 소스의 도입·변경 및 기타 자료 반입·문서·병합 기록 |
| `kamza-san <jisan10.kim@gmail.com>` | `GitHub <noreply@github.com>` | 1 | `1e427f1`에서 `.gitignore` 최초 도입 |

`.gitignore`에는 최초 도입된 220줄과 aodjo의 추가 20줄이 현재 함께 남아 있다. 원문은 Python용 공통 템플릿 형태이므로 최초 커밋 기록만으로 그 전체의 독창적 저작권까지 판단하지 않는다. 현재 조사에서 다른 팀원의 명의로 작성된 `.py`·`.cs`·`.shader`는 발견되지 않았다. 팀원의 기획·문서·구두 기여가 없었다고 결론 내리는 것은 아니다.

현재 소스 77개의 모든 줄(주석·공백 포함 12,443줄)은 기준 HEAD의 `git blame`에서 aodjo 명의로 표시됐다. 이 수치는 창작 기여율이나 권리 지분 비율이 아니다. 파일 이동과 자동 생성물, 원본 반입 여부는 별도 해석이 필요하다. aodjo 커밋 40개는 서명 없음(N)으로 표시되며 초기 커밋은 로컬에서 서명 검증 불가(E)로 표시됐다. 이를 위조의 증거로 해석하지 않는다. 커밋 시각·계정 표시는 실제 작성 주체나 신뢰할 수 있는 외부 시점을 단독으로 보증하지 않는다.

## 주요 구현 변화

| 커밋 | 코드 변경의 의미 |
| --- | --- |
| `4fa0eee` | JSONC 로딩·저장·검증과 데이터 도입. 데이터 원문의 창작과 소스 구현은 구분한다. |
| `4a6d4ac`, `70cb51a`, `5447cc4` | Pygame 메뉴·음성·그리기·메뉴 이미지 합성. 이미지 반입이 이미지 저작권을 입증하지는 않는다. |
| `b6d1a91`, `e694d57` | 상태 관리, 공통 오류·검증, 데이터 기반 생존 엔진·규칙·원자적 처리. |
| `372374d` | engine/storage/ui/tests 패키지 분리와 파일 이동. 이동을 새 창작량으로 중복 계산하지 않는다. |
| `4cddb79` | 능력값·탐사 상태·운반량·배급 계획 및 관련 검증 추가. |
| `753eb9c`, `e9cd48b`, `13ebff5` | 플레이 가능한 캠페인·자동 저장·구조 엔딩·기내 프롤로그·지연 사건·화면 크기. |
| `16f62c0` | C# 세션·게임·월드·빌더 및 Blender 도구로 Unity 구현 도입. 외부 자산 반입도 동반한다. |
| `d2d1125`, `399062a`, `48e4977` | 비행기 형상·창문 도구 수정, 섬 변환 도구 추가. 섬 자산은 CC BY 3.0. |
| `29b33a9`, `1036d79`, `63f9218` | 착륙 전환, 개별 물자·수집 영속화와 HUD 수정. |
| `d799ba6`, `5b7fa55`, `866ceac` | 오프닝 타임라인·산소마스크·대사 채널·음성 생성 도구. 음성 서비스 결과의 권리는 별도. |
| `a9421b3`, `5794ebf`, `cf9c237` | 바다 셰이더·파도 표시·공간별 파형 수정과 비행기 표면 보완. |
| `906d3f4`, `efc4d9a`, `3193948` | 비상문 탈출, 자유낙하·조종·기체 진동·낙하산 표현. |
| `121bbda` | IllustratedMenu.cs·TitleBlit.shader 도입, AtollGame.cs의 저장 상태별 Continue·설정·새 게임 확인 처리. 21개 파일 변경. |
| `909734c` | HoverBlit.shader·제공 호버 이미지 도입 및 메뉴 표시 수정. 25개 파일 변경. |
| `3a3fe19` | MenuLettering.cs·AlignedHoverBlit.shader 도입, 원본 글자 마스크와 생성 나무판 합성 분리. 23개 파일 변경. |
| `50ab493` | NEW GAME 레터링 자산 반입 및 메뉴·셰이더 정렬 수정. 21개 파일 변경. 이미지 생성 기록도 포함. |

마지막 4개 커밋의 author·committer는 모두 aodjo이며 author·committer 시각은 각각 2026-11-21 00:12:22, 00:24:40, 00:35:41, 00:42:09 (+09:00)으로 일치한다. Discord Webhook에 제시된 약식 SHA를 실제 로컬 커밋과 대조했다.

## 소스별 이력

Python 51개는 앱 22개·테스트 14개·도구 15개이며, C# 20개와 셰이더 6개가 있다. 모든 행의 확인된 author 집합은 `aodjo <jjoons2010@gmail.com>`이다. `--follow`로 파일 이동을 추적했다. 커밋 수는 파일별 조회 결과로, 행 사이에 중복되므로 합산하지 않는다. 원본 해시는 `COPYRIGHT.md`에 있다.

| 소스 | 최초 이력 | 마지막 변경 | 이력 커밋 수 |
| --- | --- | --- | ---: |
| `Unity/Assets/Resources/CabinAO.shader` | `16f62c0` | `a9421b3` | 2 |
| `Unity/Assets/Resources/EngineSmoke.shader` | `d799ba6` | `d799ba6` | 1 |
| `Unity/Assets/Resources/Menu/AlignedHoverBlit.shader` | `3a3fe19` | `50ab493` | 2 |
| `Unity/Assets/Resources/Menu/HoverBlit.shader` | `909734c` | `909734c` | 1 |
| `Unity/Assets/Resources/Menu/TitleBlit.shader` | `121bbda` | `121bbda` | 1 |
| `Unity/Assets/Resources/OceanWater.shader` | `a9421b3` | `cf9c237` | 3 |
| `Unity/Assets/Scripts/Editor/ProjectBuilder.cs` | `16f62c0` | `50ab493` | 15 |
| `Unity/Assets/Scripts/Runtime/AtollGame.cs` | `16f62c0` | `50ab493` | 18 |
| `Unity/Assets/Scripts/Runtime/CabinExit.cs` | `906d3f4` | `906d3f4` | 1 |
| `Unity/Assets/Scripts/Runtime/CabinLighting.cs` | `16f62c0` | `a9421b3` | 2 |
| `Unity/Assets/Scripts/Runtime/CabinSupply.cs` | `1036d79` | `1036d79` | 1 |
| `Unity/Assets/Scripts/Runtime/CabinTurbulence.cs` | `efc4d9a` | `efc4d9a` | 1 |
| `Unity/Assets/Scripts/Runtime/Collectible.cs` | `16f62c0` | `1036d79` | 2 |
| `Unity/Assets/Scripts/Runtime/DescentFlight.cs` | `efc4d9a` | `3193948` | 2 |
| `Unity/Assets/Scripts/Runtime/DescentPresentation.cs` | `efc4d9a` | `3193948` | 2 |
| `Unity/Assets/Scripts/Runtime/IllustratedMenu.cs` | `121bbda` | `50ab493` | 4 |
| `Unity/Assets/Scripts/Runtime/LandingCut.cs` | `29b33a9` | `906d3f4` | 2 |
| `Unity/Assets/Scripts/Runtime/MenuLettering.cs` | `3a3fe19` | `3a3fe19` | 1 |
| `Unity/Assets/Scripts/Runtime/OceanSurface.cs` | `a9421b3` | `5794ebf` | 2 |
| `Unity/Assets/Scripts/Runtime/OpeningDialogue.cs` | `5b7fa55` | `866ceac` | 2 |
| `Unity/Assets/Scripts/Runtime/OpeningSequence.cs` | `d799ba6` | `efc4d9a` | 3 |
| `Unity/Assets/Scripts/Runtime/OverheadBin.cs` | `16f62c0` | `16f62c0` | 1 |
| `Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs` | `d799ba6` | `d799ba6` | 1 |
| `Unity/Assets/Scripts/Runtime/RamAirCanopy.cs` | `3193948` | `3193948` | 1 |
| `Unity/Assets/Scripts/Runtime/SurvivalSession.cs` | `16f62c0` | `3193948` | 7 |
| `Unity/Assets/Scripts/Runtime/WorldFactory.cs` | `16f62c0` | `efc4d9a` | 11 |
| `main.py` | `4a6d4ac` | `372374d` | 2 |
| `silent_atoll/__init__.py` | `4fa0eee` | `4fa0eee` | 1 |
| `silent_atoll/engine/__init__.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/engine/abilities.py` | `4cddb79` | `4cddb79` | 1 |
| `silent_atoll/engine/exploration.py` | `4cddb79` | `4cddb79` | 1 |
| `silent_atoll/engine/game.py` | `e694d57` | `e9cd48b` | 5 |
| `silent_atoll/engine/prologue.py` | `e9cd48b` | `e9cd48b` | 1 |
| `silent_atoll/engine/rules.py` | `e694d57` | `e9cd48b` | 5 |
| `silent_atoll/engine/state.py` | `b6d1a91` | `e9cd48b` | 5 |
| `silent_atoll/errors.py` | `b6d1a91` | `b6d1a91` | 1 |
| `silent_atoll/storage/__init__.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/storage/content.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/storage/json_io.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/storage/paths.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/storage/saves.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/ui/__init__.py` | `372374d` | `372374d` | 1 |
| `silent_atoll/ui/app.py` | `4a6d4ac` | `13ebff5` | 9 |
| `silent_atoll/ui/audio.py` | `4a6d4ac` | `372374d` | 2 |
| `silent_atoll/ui/drawing.py` | `4a6d4ac` | `372374d` | 3 |
| `silent_atoll/ui/gameplay.py` | `753eb9c` | `e9cd48b` | 2 |
| `silent_atoll/ui/menu_assets.py` | `70cb51a` | `372374d` | 3 |
| `silent_atoll/ui/prologue.py` | `e9cd48b` | `e9cd48b` | 1 |
| `tests/__init__.py` | `372374d` | `372374d` | 1 |
| `tests/engine/__init__.py` | `372374d` | `372374d` | 1 |
| `tests/engine/test_abilities.py` | `4cddb79` | `4cddb79` | 1 |
| `tests/engine/test_campaign.py` | `753eb9c` | `753eb9c` | 1 |
| `tests/engine/test_engine.py` | `e694d57` | `e9cd48b` | 4 |
| `tests/engine/test_exploration.py` | `4cddb79` | `4cddb79` | 1 |
| `tests/engine/test_prologue.py` | `e9cd48b` | `e9cd48b` | 1 |
| `tests/engine/test_state.py` | `b6d1a91` | `372374d` | 3 |
| `tests/storage/__init__.py` | `372374d` | `372374d` | 1 |
| `tests/storage/test_storage.py` | `4fa0eee` | `372374d` | 2 |
| `tests/ui/__init__.py` | `372374d` | `372374d` | 1 |
| `tests/ui/test_gameplay.py` | `753eb9c` | `e9cd48b` | 2 |
| `tests/ui/test_menu.py` | `4a6d4ac` | `e9cd48b` | 8 |
| `tests/ui/test_prologue.py` | `e9cd48b` | `e9cd48b` | 1 |
| `tools/aircraft_bins.py` | `16f62c0` | `16f62c0` | 1 |
| `tools/aircraft_engines.py` | `a9421b3` | `a9421b3` | 1 |
| `tools/aircraft_nose.py` | `d2d1125` | `a9421b3` | 2 |
| `tools/aircraft_tail.py` | `16f62c0` | `906d3f4` | 2 |
| `tools/aircraft_windows.py` | `399062a` | `906d3f4` | 3 |
| `tools/build_aircraft.py` | `16f62c0` | `a9421b3` | 4 |
| `tools/build_cabin_supplies.py` | `1036d79` | `1036d79` | 1 |
| `tools/build_descent_survivor.py` | `efc4d9a` | `3193948` | 2 |
| `tools/build_opening_audio.py` | `d799ba6` | `866ceac` | 3 |
| `tools/build_survivor.py` | `16f62c0` | `16f62c0` | 1 |
| `tools/create_cabin_textures.py` | `16f62c0` | `16f62c0` | 1 |
| `tools/detail_aircraft.py` | `16f62c0` | `16f62c0` | 1 |
| `tools/export_unity_content.py` | `16f62c0` | `16f62c0` | 1 |
| `tools/import_island.py` | `48e4977` | `48e4977` | 1 |
| `tools/render_aircraft.py` | `16f62c0` | `a9421b3` | 4 |

## refs 스냅샷

```text
38f79a54c166281ed92b527d15ef6fc9d30892a8 refs/heads/develop
13ebff5c9ff0c7dd1fe5f4f83026ec6f433ed977 refs/heads/feat/playable-mvp
50ab4939aac09aa4997ffcf9b86d17c120e06c02 refs/heads/feat/unity-mvp
2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a refs/heads/main
2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a refs/remotes/origin/HEAD
38f79a54c166281ed92b527d15ef6fc9d30892a8 refs/remotes/origin/develop
4cddb7909216d53bbfe20fdb5c23db7e66d0f206 refs/remotes/origin/feat/game-engine
13ebff5c9ff0c7dd1fe5f4f83026ec6f433ed977 refs/remotes/origin/feat/playable-mvp
50ab4939aac09aa4997ffcf9b86d17c120e06c02 refs/remotes/origin/feat/unity-mvp
2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a refs/remotes/origin/main
```

## 전체 커밋 메타데이터와 변경 파일

이하 목록은 로컬 `--all` refs의 고유 커밋을 위상순으로 정렬한다. 일반 커밋은 부모 대비, 초기 커밋은 빈 트리 대비 변경이다. 병합은 **첫 번째 부모 대비 결과 차이**를 별도로 표시하며, 같은 소스를 새 창작으로 중복 산정하지 않는다. 이름 변경은 `-M`으로 감지한다. numstat은 일반 커밋의 텍스트 추가·삭제 줄 수이며 바이너리의 `-`는 줄 수를 계산할 수 없다는 뜻이다. 변경 파일 목록과 줄 수만으로 실제 창작성이나 소유권을 판정하지 않는다. 핵심 코드 패치를 선별 열람했으며 모든 줄의 독창성·법적 권리 관계를 전수 심사한 결과는 아니다.

### `1e427f1db4de2413588d3e02704b54813dce7d49` — Initial commit

- Author: `kamza-san <jisan10.kim@gmail.com>` / `2026-10-26T09:00:07+09:00`
- Committer: `GitHub <noreply@github.com>` / `2026-10-26T09:00:07+09:00`
- Parents: (root)

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
A	.gitignore
```

추가 줄 / 삭제 줄 / 경로:

```text
220	0	.gitignore
```

### `b7d02105307b3ffe350c3ed63655643b471b565d` — main

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-10-26T10:09:34+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-10-26T10:09:34+09:00`
- Parents: `1e427f1db4de2413588d3e02704b54813dce7d49`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
A	README.md
```

추가 줄 / 삭제 줄 / 경로:

```text
1	0	README.md
```

### `2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a` — chore: init project

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-10-26T10:13:43+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-10-26T10:13:43+09:00`
- Parents: `b7d02105307b3ffe350c3ed63655643b471b565d`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	.gitignore
M	README.md
```

추가 줄 / 삭제 줄 / 경로:

```text
4	0	.gitignore
3	1	README.md
```

### `4fa0eee982b0da0d86cf04ffba4a6392e68c2f71` — feat: add JSONC game data and save storage

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T08:54:54+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T08:54:54+09:00`
- Parents: `2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	.gitignore
A	data/characters.jsonc
A	data/events.jsonc
A	data/game_config.jsonc
A	data/items.jsonc
A	data/loot_tables.jsonc
A	silent_atoll/__init__.py
A	silent_atoll/storage.py
A	tests/test_storage.py
```

추가 줄 / 삭제 줄 / 경로:

```text
5	1	.gitignore
97	0	data/characters.jsonc
261	0	data/events.jsonc
10	0	data/game_config.jsonc
65	0	data/items.jsonc
49	0	data/loot_tables.jsonc
1	0	silent_atoll/__init__.py
369	0	silent_atoll/storage.py
134	0	tests/test_storage.py
```

### `96e7dc27024c707f8c24c56f2ffc7bf6c72867b4` — feat: merge game data and save storage into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:04:32+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:04:32+09:00`
- Parents: `2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a`, `4fa0eee982b0da0d86cf04ffba4a6392e68c2f71`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	.gitignore
A	data/characters.jsonc
A	data/events.jsonc
A	data/game_config.jsonc
A	data/items.jsonc
A	data/loot_tables.jsonc
A	silent_atoll/__init__.py
A	silent_atoll/storage.py
A	tests/test_storage.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `4a6d4ac031fdb98cbef637770ed7933169c4dd8f` — feat: add image-based Pygame main menu

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T08:54:55+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T08:54:55+09:00`
- Parents: `2d49df44fd24c3bbfbdf4f63b86845b2e789bc7a`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
A	assets/image.png
A	main.py
A	requirements.txt
A	silent_atoll/app.py
A	silent_atoll/audio.py
A	silent_atoll/ui.py
A	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
-	-	assets/image.png
30	0	main.py
1	0	requirements.txt
736	0	silent_atoll/app.py
87	0	silent_atoll/audio.py
513	0	silent_atoll/ui.py
199	0	tests/test_menu.py
```

### `6432fb88e34293cdcdc2f24f30062c0433d13dc0` — feat: merge main menu into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:04:32+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:04:32+09:00`
- Parents: `96e7dc27024c707f8c24c56f2ffc7bf6c72867b4`, `4a6d4ac031fdb98cbef637770ed7933169c4dd8f`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
A	assets/image.png
A	main.py
A	requirements.txt
A	silent_atoll/app.py
A	silent_atoll/audio.py
A	silent_atoll/ui.py
A	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `70cb51a943ed7e9b96edebe7c7c77b52e232a2c4` — fix: render separate main menu image assets

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:19:20+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:19:20+09:00`
- Parents: `6432fb88e34293cdcdc2f24f30062c0433d13dc0`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
D	assets/image.png
A	assets/image_background.png
A	assets/image_continue_disabled.png
A	assets/image_continue_enabled.png
A	assets/image_new_game_disabled.png
A	assets/image_new_game_enabled.png
A	assets/image_quit_disabled.png
A	assets/image_quit_enabled.png
A	assets/image_settings_disabled.png
A	assets/image_settings_enabled.png
M	silent_atoll/app.py
A	silent_atoll/menu_assets.py
M	silent_atoll/ui.py
M	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
-	-	assets/image.png
-	-	assets/image_background.png
-	-	assets/image_continue_disabled.png
-	-	assets/image_continue_enabled.png
-	-	assets/image_new_game_disabled.png
-	-	assets/image_new_game_enabled.png
-	-	assets/image_quit_disabled.png
-	-	assets/image_quit_enabled.png
-	-	assets/image_settings_disabled.png
-	-	assets/image_settings_enabled.png
7	22	silent_atoll/app.py
160	0	silent_atoll/menu_assets.py
1	145	silent_atoll/ui.py
57	0	tests/test_menu.py
```

### `1f2377cc5103328daaef5db6285f7f21b9ec4959` — feat: merge menu image assets into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:22:02+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:22:02+09:00`
- Parents: `6432fb88e34293cdcdc2f24f30062c0433d13dc0`, `70cb51a943ed7e9b96edebe7c7c77b52e232a2c4`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
D	assets/image.png
A	assets/image_background.png
A	assets/image_continue_disabled.png
A	assets/image_continue_enabled.png
A	assets/image_new_game_disabled.png
A	assets/image_new_game_enabled.png
A	assets/image_quit_disabled.png
A	assets/image_quit_enabled.png
A	assets/image_settings_disabled.png
A	assets/image_settings_enabled.png
M	silent_atoll/app.py
A	silent_atoll/menu_assets.py
M	silent_atoll/ui.py
M	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `5447cc4de91e8abcaaca352b7c1dd2b8e6801c7c` — fix: preserve background signs for unselected menus

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:28:02+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:28:02+09:00`
- Parents: `1f2377cc5103328daaef5db6285f7f21b9ec4959`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	assets/image_background.png
M	silent_atoll/app.py
M	silent_atoll/menu_assets.py
M	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
-	-	assets/image_background.png
5	8	silent_atoll/app.py
38	46	silent_atoll/menu_assets.py
32	0	tests/test_menu.py
```

### `e7e555323c37cbae58bc8b3604872a77c36cebd1` — fix: merge background menu sign updates into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:34:21+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:34:21+09:00`
- Parents: `1f2377cc5103328daaef5db6285f7f21b9ec4959`, `5447cc4de91e8abcaaca352b7c1dd2b8e6801c7c`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	assets/image_background.png
M	silent_atoll/app.py
M	silent_atoll/menu_assets.py
M	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `b6d1a91961f2e5d8b1142ef49e0e6c6a281464bb` — feat: add managed game state and shared validation

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:11:24+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:11:24+09:00`
- Parents: `6432fb88e34293cdcdc2f24f30062c0433d13dc0`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	silent_atoll/app.py
A	silent_atoll/errors.py
A	silent_atoll/state.py
M	silent_atoll/storage.py
M	tests/test_menu.py
A	tests/test_state.py
```

추가 줄 / 삭제 줄 / 경로:

```text
9	6	silent_atoll/app.py
5	0	silent_atoll/errors.py
433	0	silent_atoll/state.py
7	76	silent_atoll/storage.py
28	0	tests/test_menu.py
236	0	tests/test_state.py
```

### `66d5da388169e9da314e5b2bbbbf255fcbf5e9d0` — chore: sync develop into game state branch

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:22:23+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:22:23+09:00`
- Parents: `b6d1a91961f2e5d8b1142ef49e0e6c6a281464bb`, `1f2377cc5103328daaef5db6285f7f21b9ec4959`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
D	assets/image.png
A	assets/image_background.png
A	assets/image_continue_disabled.png
A	assets/image_continue_enabled.png
A	assets/image_new_game_disabled.png
A	assets/image_new_game_enabled.png
A	assets/image_quit_disabled.png
A	assets/image_quit_enabled.png
A	assets/image_settings_disabled.png
A	assets/image_settings_enabled.png
M	silent_atoll/app.py
A	silent_atoll/menu_assets.py
M	silent_atoll/ui.py
M	tests/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `01d0fdc44e89d2f9053830ca2c1ebd453a52c7fa` — feat: merge game state management into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:34:21+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:34:21+09:00`
- Parents: `e7e555323c37cbae58bc8b3604872a77c36cebd1`, `66d5da388169e9da314e5b2bbbbf255fcbf5e9d0`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	silent_atoll/app.py
A	silent_atoll/errors.py
A	silent_atoll/state.py
M	silent_atoll/storage.py
M	tests/test_menu.py
A	tests/test_state.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `e694d5750a781c27f65dbcbeee5e7e70be7ef83a` — feat: add data-driven survival game engine

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:50:12+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:50:12+09:00`
- Parents: `01d0fdc44e89d2f9053830ca2c1ebd453a52c7fa`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	data/game_config.jsonc
M	silent_atoll/app.py
A	silent_atoll/engine.py
A	silent_atoll/rules.py
M	silent_atoll/state.py
M	silent_atoll/storage.py
A	tests/test_engine.py
M	tests/test_menu.py
M	tests/test_state.py
```

추가 줄 / 삭제 줄 / 경로:

```text
14	2	data/game_config.jsonc
13	5	silent_atoll/app.py
653	0	silent_atoll/engine.py
339	0	silent_atoll/rules.py
18	4	silent_atoll/state.py
6	12	silent_atoll/storage.py
440	0	tests/test_engine.py
25	0	tests/test_menu.py
15	0	tests/test_state.py
```

### `372374d411bee130478fb44792716fc6bad3249a` — refactor: organize engine storage and UI packages

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:58:52+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-02T09:58:52+09:00`
- Parents: `e694d5750a781c27f65dbcbeee5e7e70be7ef83a`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	main.py
A	silent_atoll/engine/__init__.py
R099	silent_atoll/engine.py	silent_atoll/engine/game.py
R099	silent_atoll/rules.py	silent_atoll/engine/rules.py
R099	silent_atoll/state.py	silent_atoll/engine/state.py
D	silent_atoll/storage.py
A	silent_atoll/storage/__init__.py
A	silent_atoll/storage/content.py
A	silent_atoll/storage/json_io.py
A	silent_atoll/storage/paths.py
A	silent_atoll/storage/saves.py
A	silent_atoll/ui/__init__.py
R099	silent_atoll/app.py	silent_atoll/ui/app.py
R100	silent_atoll/audio.py	silent_atoll/ui/audio.py
R100	silent_atoll/ui.py	silent_atoll/ui/drawing.py
R098	silent_atoll/menu_assets.py	silent_atoll/ui/menu_assets.py
A	tests/__init__.py
A	tests/engine/__init__.py
R099	tests/test_engine.py	tests/engine/test_engine.py
R099	tests/test_state.py	tests/engine/test_state.py
A	tests/storage/__init__.py
R100	tests/test_storage.py	tests/storage/test_storage.py
A	tests/ui/__init__.py
R098	tests/test_menu.py	tests/ui/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	main.py
7	0	silent_atoll/engine/__init__.py
2	2	silent_atoll/{engine.py => engine/game.py}
2	2	silent_atoll/{ => engine}/rules.py
2	2	silent_atoll/{ => engine}/state.py
0	294	silent_atoll/storage.py
19	0	silent_atoll/storage/__init__.py
80	0	silent_atoll/storage/content.py
113	0	silent_atoll/storage/json_io.py
6	0	silent_atoll/storage/paths.py
114	0	silent_atoll/storage/saves.py
32	0	silent_atoll/ui/__init__.py
4	5	silent_atoll/{ => ui}/app.py
0	0	silent_atoll/{ => ui}/audio.py
0	0	silent_atoll/{ui.py => ui/drawing.py}
2	2	silent_atoll/{ => ui}/menu_assets.py
1	0	tests/__init__.py
1	0	tests/engine/__init__.py
1	1	tests/{ => engine}/test_engine.py
1	1	tests/{ => engine}/test_state.py
1	0	tests/storage/__init__.py
0	0	tests/{ => storage}/test_storage.py
1	0	tests/ui/__init__.py
3	3	tests/{ => ui}/test_menu.py
```

### `4cddb7909216d53bbfe20fdb5c23db7e66d0f206` — feat: add managed exploration and atomic ration plans

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-03T17:31:18+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-03T17:31:18+09:00`
- Parents: `372374d411bee130478fb44792716fc6bad3249a`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	data/events.jsonc
M	data/game_config.jsonc
A	silent_atoll/engine/abilities.py
A	silent_atoll/engine/exploration.py
M	silent_atoll/engine/game.py
M	silent_atoll/engine/rules.py
A	tests/engine/test_abilities.py
M	tests/engine/test_engine.py
A	tests/engine/test_exploration.py
M	tests/ui/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
12	1	data/events.jsonc
5	0	data/game_config.jsonc
103	0	silent_atoll/engine/abilities.py
409	0	silent_atoll/engine/exploration.py
133	51	silent_atoll/engine/game.py
10	0	silent_atoll/engine/rules.py
73	0	tests/engine/test_abilities.py
8	3	tests/engine/test_engine.py
308	0	tests/engine/test_exploration.py
15	0	tests/ui/test_menu.py
```

### `38f79a54c166281ed92b527d15ef6fc9d30892a8` — feat: merge game engine into develop

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T10:53:47+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T10:53:47+09:00`
- Parents: `01d0fdc44e89d2f9053830ca2c1ebd453a52c7fa`, `4cddb7909216d53bbfe20fdb5c23db7e66d0f206`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	data/events.jsonc
M	data/game_config.jsonc
M	main.py
A	silent_atoll/engine/__init__.py
A	silent_atoll/engine/abilities.py
A	silent_atoll/engine/exploration.py
A	silent_atoll/engine/game.py
A	silent_atoll/engine/rules.py
R095	silent_atoll/state.py	silent_atoll/engine/state.py
D	silent_atoll/storage.py
A	silent_atoll/storage/__init__.py
A	silent_atoll/storage/content.py
A	silent_atoll/storage/json_io.py
A	silent_atoll/storage/paths.py
A	silent_atoll/storage/saves.py
A	silent_atoll/ui/__init__.py
R097	silent_atoll/app.py	silent_atoll/ui/app.py
R100	silent_atoll/audio.py	silent_atoll/ui/audio.py
R100	silent_atoll/ui.py	silent_atoll/ui/drawing.py
R098	silent_atoll/menu_assets.py	silent_atoll/ui/menu_assets.py
A	tests/__init__.py
A	tests/engine/__init__.py
A	tests/engine/test_abilities.py
A	tests/engine/test_engine.py
A	tests/engine/test_exploration.py
R093	tests/test_state.py	tests/engine/test_state.py
A	tests/storage/__init__.py
R100	tests/test_storage.py	tests/storage/test_storage.py
A	tests/ui/__init__.py
R085	tests/test_menu.py	tests/ui/test_menu.py
```

추가 줄 / 삭제 줄 / 경로:

```text
(병합: 첫 부모 대비 변경 목록만 기록, 추가·삭제 줄 수 미합산)
```

### `753eb9c3ce0c0c9a8d6f320a92a537737e1845b9` — feat: build playable survival MVP with autosave and rescue ending

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:03:33+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:03:33+09:00`
- Parents: `38f79a54c166281ed92b527d15ef6fc9d30892a8`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	data/game_config.jsonc
M	silent_atoll/engine/game.py
M	silent_atoll/engine/rules.py
M	silent_atoll/engine/state.py
M	silent_atoll/ui/app.py
A	silent_atoll/ui/gameplay.py
A	tests/engine/test_campaign.py
A	tests/ui/test_gameplay.py
```

추가 줄 / 삭제 줄 / 경로:

```text
44	2	README.md
2	0	data/game_config.jsonc
18	0	silent_atoll/engine/game.py
5	0	silent_atoll/engine/rules.py
9	2	silent_atoll/engine/state.py
31	4	silent_atoll/ui/app.py
560	0	silent_atoll/ui/gameplay.py
78	0	tests/engine/test_campaign.py
236	0	tests/ui/test_gameplay.py
```

### `e9cd48b761e94589ac1aa5c2e4be4fcd88e84542` — feat: add playable flight prologue and delayed event result reports

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:14:31+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:14:31+09:00`
- Parents: `753eb9c3ce0c0c9a8d6f320a92a537737e1845b9`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	data/game_config.jsonc
M	silent_atoll/engine/game.py
A	silent_atoll/engine/prologue.py
M	silent_atoll/engine/rules.py
M	silent_atoll/engine/state.py
M	silent_atoll/ui/app.py
M	silent_atoll/ui/gameplay.py
A	silent_atoll/ui/prologue.py
M	tests/engine/test_engine.py
A	tests/engine/test_prologue.py
M	tests/ui/test_gameplay.py
M	tests/ui/test_menu.py
A	tests/ui/test_prologue.py
```

추가 줄 / 삭제 줄 / 경로:

```text
26	9	README.md
16	0	data/game_config.jsonc
20	0	silent_atoll/engine/game.py
289	0	silent_atoll/engine/prologue.py
3	0	silent_atoll/engine/rules.py
2	0	silent_atoll/engine/state.py
87	12	silent_atoll/ui/app.py
68	1	silent_atoll/ui/gameplay.py
400	0	silent_atoll/ui/prologue.py
12	2	tests/engine/test_engine.py
122	0	tests/engine/test_prologue.py
2	2	tests/ui/test_gameplay.py
8	4	tests/ui/test_menu.py
106	0	tests/ui/test_prologue.py
```

### `13ebff5c9ff0c7dd1fe5f4f83026ec6f433ed977` — fix: set default window size to 1920x1080

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:15:40+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T11:15:40+09:00`
- Parents: `e9cd48b761e94589ac1aa5c2e4be4fcd88e84542`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	silent_atoll/ui/app.py
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
2	2	silent_atoll/ui/app.py
```

### `16f62c065efddd60f2af7910eb921af39d8b53d3` — feat: migrate survival MVP to Unity with detailed first-person aircraft

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T12:25:58+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T12:25:58+09:00`
- Parents: `13ebff5c9ff0c7dd1fe5f4f83026ec6f433ed977`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
A	.gitattributes
M	.gitignore
A	PYTHON_PROTOTYPE.md
M	README.md
A	SourceArt/Aircraft/GeometryReport.json
A	SourceArt/Aircraft/Previews/Cabin.png
A	SourceArt/Aircraft/Previews/Exterior.png
A	SourceArt/Aircraft/Previews/Tail.png
A	SourceArt/Aircraft/SilentAtollPassenger.blend
A	SourceArt/Characters/MakeHuman/LICENSE.md
A	SourceArt/Characters/MakeHuman/base.obj
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.mhclo
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.mhmat
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.obj
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.thumb
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_ao.png
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_diffuse.png
A	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_normal.png
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhclo
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhmat
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhw
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.obj
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.thumb
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01_diffuse.png
A	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01_normal.png
A	SourceArt/Characters/MakeHuman/hair/short01/short01.mhclo
A	SourceArt/Characters/MakeHuman/hair/short01/short01.mhmat
A	SourceArt/Characters/MakeHuman/hair/short01/short01.obj
A	SourceArt/Characters/MakeHuman/hair/short01/short01.thumb
A	SourceArt/Characters/MakeHuman/hair/short01/short01_diffuse.png
A	SourceArt/Characters/MakeHuman/skins/young_caucasian_male/young_caucasian_male.mhmat
A	SourceArt/Characters/MakeHuman/skins/young_caucasian_male/young_lightskinned_male_diffuse.png
A	SourceArt/Characters/Survivor.blend
A	SourceArt/Characters/Survivor.png
A	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Art.meta
A	Unity/Assets/Art/Characters.meta
A	Unity/Assets/Art/Characters/Survivor.fbx
A	Unity/Assets/Art/Characters/Survivor.fbx.meta
A	Unity/Assets/Art/Characters/Textures.meta
A	Unity/Assets/Art/Characters/Textures/male_casualsuit01_diffuse.png
A	Unity/Assets/Art/Characters/Textures/male_casualsuit01_diffuse.png.meta
A	Unity/Assets/Art/Characters/Textures/male_casualsuit01_normal.png
A	Unity/Assets/Art/Characters/Textures/male_casualsuit01_normal.png.meta
A	Unity/Assets/Art/Characters/Textures/shoes01_diffuse.png
A	Unity/Assets/Art/Characters/Textures/shoes01_diffuse.png.meta
A	Unity/Assets/Art/Characters/Textures/shoes01_normal.png
A	Unity/Assets/Art/Characters/Textures/shoes01_normal.png.meta
A	Unity/Assets/Art/Characters/Textures/short01_diffuse.png
A	Unity/Assets/Art/Characters/Textures/short01_diffuse.png.meta
A	Unity/Assets/Art/Characters/Textures/young_lightskinned_male_diffuse.png
A	Unity/Assets/Art/Characters/Textures/young_lightskinned_male_diffuse.png.meta
A	Unity/Assets/Art/Materials.meta
A	Unity/Assets/Art/Materials/Aisle_Carpet.mat
A	Unity/Assets/Art/Materials/Aisle_Carpet.mat.meta
A	Unity/Assets/Art/Materials/Armrest_Rubber.mat
A	Unity/Assets/Art/Materials/Armrest_Rubber.mat.meta
A	Unity/Assets/Art/Materials/Cabin_Light.mat
A	Unity/Assets/Art/Materials/Cabin_Light.mat.meta
A	Unity/Assets/Art/Materials/Cabin_WarmIvory.mat
A	Unity/Assets/Art/Materials/Cabin_WarmIvory.mat.meta
A	Unity/Assets/Art/Materials/Fuselage_Pearl.mat
A	Unity/Assets/Art/Materials/Fuselage_Pearl.mat.meta
A	Unity/Assets/Art/Materials/Headrest_Linen.mat
A	Unity/Assets/Art/Materials/Headrest_Linen.mat.meta
A	Unity/Assets/Art/Materials/Livery_DeepTeal.mat
A	Unity/Assets/Art/Materials/Livery_DeepTeal.mat.meta
A	Unity/Assets/Art/Materials/Mechanical_Graphite.mat
A	Unity/Assets/Art/Materials/Mechanical_Graphite.mat.meta
A	Unity/Assets/Art/Materials/Polished_Alloy.mat
A	Unity/Assets/Art/Materials/Polished_Alloy.mat.meta
A	Unity/Assets/Art/Materials/Rudder_PaintedPanel.001.mat
A	Unity/Assets/Art/Materials/Rudder_PaintedPanel.001.mat.meta
A	Unity/Assets/Art/Materials/Rudder_PaintedPanel.mat
A	Unity/Assets/Art/Materials/Rudder_PaintedPanel.mat.meta
A	Unity/Assets/Art/Materials/Safety_Ochre.mat
A	Unity/Assets/Art/Materials/Safety_Ochre.mat.meta
A	Unity/Assets/Art/Materials/Smoked_Aviation_Glass.mat
A	Unity/Assets/Art/Materials/Smoked_Aviation_Glass.mat.meta
A	Unity/Assets/Art/Materials/Survivor_CasualClothing.mat
A	Unity/Assets/Art/Materials/Survivor_CasualClothing.mat.meta
A	Unity/Assets/Art/Materials/Survivor_EyeWhite.mat
A	Unity/Assets/Art/Materials/Survivor_EyeWhite.mat.meta
A	Unity/Assets/Art/Materials/Survivor_Hair.mat
A	Unity/Assets/Art/Materials/Survivor_Hair.mat.meta
A	Unity/Assets/Art/Materials/Survivor_Iris.mat
A	Unity/Assets/Art/Materials/Survivor_Iris.mat.meta
A	Unity/Assets/Art/Materials/Survivor_Skin.mat
A	Unity/Assets/Art/Materials/Survivor_Skin.mat.meta
A	Unity/Assets/Art/Materials/Survivor_WalkingShoes.mat
A	Unity/Assets/Art/Materials/Survivor_WalkingShoes.mat.meta
A	Unity/Assets/Art/Materials/Textures.meta
A	Unity/Assets/Art/Materials/Textures/CabinFabric_Albedo.png
A	Unity/Assets/Art/Materials/Textures/CabinFabric_Albedo.png.meta
A	Unity/Assets/Art/Materials/Textures/CabinFabric_Normal.png
A	Unity/Assets/Art/Materials/Textures/CabinFabric_Normal.png.meta
A	Unity/Assets/Art/Materials/Textures/CabinPlastic_Normal.png
A	Unity/Assets/Art/Materials/Textures/CabinPlastic_Normal.png.meta
A	Unity/Assets/Art/Materials/Upholstery_Stitch.mat
A	Unity/Assets/Art/Materials/Upholstery_Stitch.mat.meta
A	Unity/Assets/Art/Materials/Woven_Seat_Fabric.mat
A	Unity/Assets/Art/Materials/Woven_Seat_Fabric.mat.meta
A	Unity/Assets/Art/SilentAtollPassenger.fbx
A	Unity/Assets/Art/SilentAtollPassenger.fbx.meta
A	Unity/Assets/Resources.meta
A	Unity/Assets/Resources/CabinAO.shader
A	Unity/Assets/Resources/CabinAO.shader.meta
A	Unity/Assets/Resources/Data.meta
A	Unity/Assets/Resources/Data/characters.json
A	Unity/Assets/Resources/Data/characters.json.meta
A	Unity/Assets/Resources/Data/events.json
A	Unity/Assets/Resources/Data/events.json.meta
A	Unity/Assets/Resources/Data/game_config.json
A	Unity/Assets/Resources/Data/game_config.json.meta
A	Unity/Assets/Resources/Data/items.json
A	Unity/Assets/Resources/Data/items.json.meta
A	Unity/Assets/Resources/Data/loot_tables.json
A	Unity/Assets/Resources/Data/loot_tables.json.meta
A	Unity/Assets/Resources/Environment.meta
A	Unity/Assets/Resources/Environment/CloudySky.hdr
A	Unity/Assets/Resources/Environment/CloudySky.hdr.meta
A	Unity/Assets/Resources/Environment/Sky.mat
A	Unity/Assets/Resources/Environment/Sky.mat.meta
A	Unity/Assets/Resources/Fonts.meta
A	Unity/Assets/Resources/Fonts/NotoSansKR.ttf
A	Unity/Assets/Resources/Fonts/NotoSansKR.ttf.meta
A	Unity/Assets/Resources/Fonts/OFL.txt
A	Unity/Assets/Resources/Fonts/OFL.txt.meta
A	Unity/Assets/Scenes.meta
A	Unity/Assets/Scenes/SilentAtoll.unity
A	Unity/Assets/Scenes/SilentAtoll.unity.meta
A	Unity/Assets/Scripts.meta
A	Unity/Assets/Scripts/Editor.meta
A	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
A	Unity/Assets/Scripts/Editor/ProjectBuilder.cs.meta
A	Unity/Assets/Scripts/Runtime.meta
A	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/AtollGame.cs.meta
A	Unity/Assets/Scripts/Runtime/CabinLighting.cs
A	Unity/Assets/Scripts/Runtime/CabinLighting.cs.meta
A	Unity/Assets/Scripts/Runtime/Collectible.cs
A	Unity/Assets/Scripts/Runtime/Collectible.cs.meta
A	Unity/Assets/Scripts/Runtime/OverheadBin.cs
A	Unity/Assets/Scripts/Runtime/OverheadBin.cs.meta
A	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
A	Unity/Assets/Scripts/Runtime/SurvivalSession.cs.meta
A	Unity/Assets/Scripts/Runtime/WorldFactory.cs
A	Unity/Assets/Scripts/Runtime/WorldFactory.cs.meta
A	Unity/Packages/manifest.json
A	Unity/Packages/packages-lock.json
A	Unity/ProjectSettings/AudioManager.asset
A	Unity/ProjectSettings/ClusterInputManager.asset
A	Unity/ProjectSettings/DynamicsManager.asset
A	Unity/ProjectSettings/EditorBuildSettings.asset
A	Unity/ProjectSettings/EditorSettings.asset
A	Unity/ProjectSettings/GraphicsSettings.asset
A	Unity/ProjectSettings/InputManager.asset
A	Unity/ProjectSettings/MemorySettings.asset
A	Unity/ProjectSettings/MultiplayerManager.asset
A	Unity/ProjectSettings/NavMeshAreas.asset
A	Unity/ProjectSettings/Physics2DSettings.asset
A	Unity/ProjectSettings/PresetManager.asset
A	Unity/ProjectSettings/ProjectSettings.asset
A	Unity/ProjectSettings/ProjectVersion.txt
A	Unity/ProjectSettings/QualitySettings.asset
A	Unity/ProjectSettings/SceneTemplateSettings.json
A	Unity/ProjectSettings/TagManager.asset
A	Unity/ProjectSettings/TimeManager.asset
A	Unity/ProjectSettings/UnityConnectSettings.asset
A	Unity/ProjectSettings/VFXManager.asset
A	Unity/ProjectSettings/VersionControlSettings.asset
A	Verification/Unity/aimed-supply.png
A	Verification/Unity/aircraft.png
A	Verification/Unity/build-checks.json
A	Verification/Unity/first-person.png
A	Verification/Unity/locker-closed.png
A	Verification/Unity/locker-open.png
A	Verification/Unity/playthrough.json
A	Verification/Unity/tail.png
A	tools/aircraft_bins.py
A	tools/aircraft_tail.py
A	tools/build_aircraft.py
A	tools/build_survivor.py
A	tools/create_cabin_textures.py
A	tools/detail_aircraft.py
A	tools/export_unity_content.py
A	tools/render_aircraft.py
```

추가 줄 / 삭제 줄 / 경로:

```text
9	0	.gitattributes
12	0	.gitignore
62	0	PYTHON_PROTOTYPE.md
37	41	README.md
16	0	SourceArt/Aircraft/GeometryReport.json
-	-	SourceArt/Aircraft/Previews/Cabin.png
-	-	SourceArt/Aircraft/Previews/Exterior.png
-	-	SourceArt/Aircraft/Previews/Tail.png
-	-	SourceArt/Aircraft/SilentAtollPassenger.blend
95	0	SourceArt/Characters/MakeHuman/LICENSE.md
59167	0	SourceArt/Characters/MakeHuman/base.obj
8463	0	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.mhclo
54	0	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.mhmat
25762	0	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.obj
-	-	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01.thumb
-	-	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_ao.png
-	-	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_diffuse.png
-	-	SourceArt/Characters/MakeHuman/clothes/male_casualsuit01/male_casualsuit01_normal.png
1756	0	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhclo
40	0	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhmat
17826	0	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.mhw
5302	0	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.obj
-	-	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01.thumb
-	-	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01_diffuse.png
-	-	SourceArt/Characters/MakeHuman/clothes/shoes01/shoes01_normal.png
3014	0	SourceArt/Characters/MakeHuman/hair/short01/short01.mhclo
55	0	SourceArt/Characters/MakeHuman/hair/short01/short01.mhmat
8016	0	SourceArt/Characters/MakeHuman/hair/short01/short01.obj
-	-	SourceArt/Characters/MakeHuman/hair/short01/short01.thumb
-	-	SourceArt/Characters/MakeHuman/hair/short01/short01_diffuse.png
55	0	SourceArt/Characters/MakeHuman/skins/young_caucasian_male/young_caucasian_male.mhmat
-	-	SourceArt/Characters/MakeHuman/skins/young_caucasian_male/young_lightskinned_male_diffuse.png
-	-	SourceArt/Characters/Survivor.blend
-	-	SourceArt/Characters/Survivor.png
36	0	THIRD_PARTY_ASSETS.md
8	0	Unity/Assets/Art.meta
8	0	Unity/Assets/Art/Characters.meta
-	-	Unity/Assets/Art/Characters/Survivor.fbx
141	0	Unity/Assets/Art/Characters/Survivor.fbx.meta
8	0	Unity/Assets/Art/Characters/Textures.meta
-	-	Unity/Assets/Art/Characters/Textures/male_casualsuit01_diffuse.png
182	0	Unity/Assets/Art/Characters/Textures/male_casualsuit01_diffuse.png.meta
-	-	Unity/Assets/Art/Characters/Textures/male_casualsuit01_normal.png
182	0	Unity/Assets/Art/Characters/Textures/male_casualsuit01_normal.png.meta
-	-	Unity/Assets/Art/Characters/Textures/shoes01_diffuse.png
182	0	Unity/Assets/Art/Characters/Textures/shoes01_diffuse.png.meta
-	-	Unity/Assets/Art/Characters/Textures/shoes01_normal.png
182	0	Unity/Assets/Art/Characters/Textures/shoes01_normal.png.meta
-	-	Unity/Assets/Art/Characters/Textures/short01_diffuse.png
182	0	Unity/Assets/Art/Characters/Textures/short01_diffuse.png.meta
-	-	Unity/Assets/Art/Characters/Textures/young_lightskinned_male_diffuse.png
182	0	Unity/Assets/Art/Characters/Textures/young_lightskinned_male_diffuse.png.meta
8	0	Unity/Assets/Art/Materials.meta
84	0	Unity/Assets/Art/Materials/Aisle_Carpet.mat
8	0	Unity/Assets/Art/Materials/Aisle_Carpet.mat.meta
84	0	Unity/Assets/Art/Materials/Armrest_Rubber.mat
8	0	Unity/Assets/Art/Materials/Armrest_Rubber.mat.meta
84	0	Unity/Assets/Art/Materials/Cabin_Light.mat
8	0	Unity/Assets/Art/Materials/Cabin_Light.mat.meta
84	0	Unity/Assets/Art/Materials/Cabin_WarmIvory.mat
8	0	Unity/Assets/Art/Materials/Cabin_WarmIvory.mat.meta
84	0	Unity/Assets/Art/Materials/Fuselage_Pearl.mat
8	0	Unity/Assets/Art/Materials/Fuselage_Pearl.mat.meta
84	0	Unity/Assets/Art/Materials/Headrest_Linen.mat
8	0	Unity/Assets/Art/Materials/Headrest_Linen.mat.meta
84	0	Unity/Assets/Art/Materials/Livery_DeepTeal.mat
8	0	Unity/Assets/Art/Materials/Livery_DeepTeal.mat.meta
84	0	Unity/Assets/Art/Materials/Mechanical_Graphite.mat
8	0	Unity/Assets/Art/Materials/Mechanical_Graphite.mat.meta
84	0	Unity/Assets/Art/Materials/Polished_Alloy.mat
8	0	Unity/Assets/Art/Materials/Polished_Alloy.mat.meta
84	0	Unity/Assets/Art/Materials/Rudder_PaintedPanel.001.mat
8	0	Unity/Assets/Art/Materials/Rudder_PaintedPanel.001.mat.meta
84	0	Unity/Assets/Art/Materials/Rudder_PaintedPanel.mat
8	0	Unity/Assets/Art/Materials/Rudder_PaintedPanel.mat.meta
84	0	Unity/Assets/Art/Materials/Safety_Ochre.mat
8	0	Unity/Assets/Art/Materials/Safety_Ochre.mat.meta
84	0	Unity/Assets/Art/Materials/Smoked_Aviation_Glass.mat
8	0	Unity/Assets/Art/Materials/Smoked_Aviation_Glass.mat.meta
85	0	Unity/Assets/Art/Materials/Survivor_CasualClothing.mat
8	0	Unity/Assets/Art/Materials/Survivor_CasualClothing.mat.meta
84	0	Unity/Assets/Art/Materials/Survivor_EyeWhite.mat
8	0	Unity/Assets/Art/Materials/Survivor_EyeWhite.mat.meta
86	0	Unity/Assets/Art/Materials/Survivor_Hair.mat
8	0	Unity/Assets/Art/Materials/Survivor_Hair.mat.meta
84	0	Unity/Assets/Art/Materials/Survivor_Iris.mat
8	0	Unity/Assets/Art/Materials/Survivor_Iris.mat.meta
84	0	Unity/Assets/Art/Materials/Survivor_Skin.mat
8	0	Unity/Assets/Art/Materials/Survivor_Skin.mat.meta
85	0	Unity/Assets/Art/Materials/Survivor_WalkingShoes.mat
8	0	Unity/Assets/Art/Materials/Survivor_WalkingShoes.mat.meta
8	0	Unity/Assets/Art/Materials/Textures.meta
-	-	Unity/Assets/Art/Materials/Textures/CabinFabric_Albedo.png
182	0	Unity/Assets/Art/Materials/Textures/CabinFabric_Albedo.png.meta
-	-	Unity/Assets/Art/Materials/Textures/CabinFabric_Normal.png
182	0	Unity/Assets/Art/Materials/Textures/CabinFabric_Normal.png.meta
-	-	Unity/Assets/Art/Materials/Textures/CabinPlastic_Normal.png
182	0	Unity/Assets/Art/Materials/Textures/CabinPlastic_Normal.png.meta
84	0	Unity/Assets/Art/Materials/Upholstery_Stitch.mat
8	0	Unity/Assets/Art/Materials/Upholstery_Stitch.mat.meta
84	0	Unity/Assets/Art/Materials/Woven_Seat_Fabric.mat
8	0	Unity/Assets/Art/Materials/Woven_Seat_Fabric.mat.meta
-	-	Unity/Assets/Art/SilentAtollPassenger.fbx
186	0	Unity/Assets/Art/SilentAtollPassenger.fbx.meta
8	0	Unity/Assets/Resources.meta
38	0	Unity/Assets/Resources/CabinAO.shader
9	0	Unity/Assets/Resources/CabinAO.shader.meta
8	0	Unity/Assets/Resources/Data.meta
82	0	Unity/Assets/Resources/Data/characters.json
7	0	Unity/Assets/Resources/Data/characters.json.meta
387	0	Unity/Assets/Resources/Data/events.json
7	0	Unity/Assets/Resources/Data/events.json.meta
117	0	Unity/Assets/Resources/Data/game_config.json
7	0	Unity/Assets/Resources/Data/game_config.json.meta
71	0	Unity/Assets/Resources/Data/items.json
7	0	Unity/Assets/Resources/Data/items.json.meta
131	0	Unity/Assets/Resources/Data/loot_tables.json
7	0	Unity/Assets/Resources/Data/loot_tables.json.meta
8	0	Unity/Assets/Resources/Environment.meta
-	-	Unity/Assets/Resources/Environment/CloudySky.hdr
182	0	Unity/Assets/Resources/Environment/CloudySky.hdr.meta
42	0	Unity/Assets/Resources/Environment/Sky.mat
8	0	Unity/Assets/Resources/Environment/Sky.mat.meta
8	0	Unity/Assets/Resources/Fonts.meta
-	-	Unity/Assets/Resources/Fonts/NotoSansKR.ttf
21	0	Unity/Assets/Resources/Fonts/NotoSansKR.ttf.meta
93	0	Unity/Assets/Resources/Fonts/OFL.txt
7	0	Unity/Assets/Resources/Fonts/OFL.txt.meta
8	0	Unity/Assets/Scenes.meta
252	0	Unity/Assets/Scenes/SilentAtoll.unity
7	0	Unity/Assets/Scenes/SilentAtoll.unity.meta
8	0	Unity/Assets/Scripts.meta
8	0	Unity/Assets/Scripts/Editor.meta
206	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
2	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs.meta
8	0	Unity/Assets/Scripts/Runtime.meta
399	0	Unity/Assets/Scripts/Runtime/AtollGame.cs
2	0	Unity/Assets/Scripts/Runtime/AtollGame.cs.meta
22	0	Unity/Assets/Scripts/Runtime/CabinLighting.cs
2	0	Unity/Assets/Scripts/Runtime/CabinLighting.cs.meta
10	0	Unity/Assets/Scripts/Runtime/Collectible.cs
2	0	Unity/Assets/Scripts/Runtime/Collectible.cs.meta
30	0	Unity/Assets/Scripts/Runtime/OverheadBin.cs
2	0	Unity/Assets/Scripts/Runtime/OverheadBin.cs.meta
359	0	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
2	0	Unity/Assets/Scripts/Runtime/SurvivalSession.cs.meta
219	0	Unity/Assets/Scripts/Runtime/WorldFactory.cs
2	0	Unity/Assets/Scripts/Runtime/WorldFactory.cs.meta
39	0	Unity/Packages/manifest.json
286	0	Unity/Packages/packages-lock.json
23	0	Unity/ProjectSettings/AudioManager.asset
6	0	Unity/ProjectSettings/ClusterInputManager.asset
45	0	Unity/ProjectSettings/DynamicsManager.asset
12	0	Unity/ProjectSettings/EditorBuildSettings.asset
50	0	Unity/ProjectSettings/EditorSettings.asset
68	0	Unity/ProjectSettings/GraphicsSettings.asset
296	0	Unity/ProjectSettings/InputManager.asset
35	0	Unity/ProjectSettings/MemorySettings.asset
9	0	Unity/ProjectSettings/MultiplayerManager.asset
93	0	Unity/ProjectSettings/NavMeshAreas.asset
57	0	Unity/ProjectSettings/Physics2DSettings.asset
7	0	Unity/ProjectSettings/PresetManager.asset
934	0	Unity/ProjectSettings/ProjectSettings.asset
2	0	Unity/ProjectSettings/ProjectVersion.txt
347	0	Unity/ProjectSettings/QualitySettings.asset
121	0	Unity/ProjectSettings/SceneTemplateSettings.json
45	0	Unity/ProjectSettings/TagManager.asset
14	0	Unity/ProjectSettings/TimeManager.asset
40	0	Unity/ProjectSettings/UnityConnectSettings.asset
20	0	Unity/ProjectSettings/VFXManager.asset
7	0	Unity/ProjectSettings/VersionControlSettings.asset
-	-	Verification/Unity/aimed-supply.png
-	-	Verification/Unity/aircraft.png
12	0	Verification/Unity/build-checks.json
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
16	0	Verification/Unity/playthrough.json
-	-	Verification/Unity/tail.png
23	0	tools/aircraft_bins.py
80	0	tools/aircraft_tail.py
271	0	tools/build_aircraft.py
126	0	tools/build_survivor.py
30	0	tools/create_cabin_textures.py
163	0	tools/detail_aircraft.py
32	0	tools/export_unity_content.py
53	0	tools/render_aircraft.py
```

### `d2d112578d3d17971e2fbdb4d54b23e00898dc94` — fix: round aircraft nose and frame cockpit glazing

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T12:36:45+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T12:36:45+09:00`
- Parents: `16f62c065efddd60f2af7910eb921af39d8b53d3`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Aircraft/GeometryReport.json
M	SourceArt/Aircraft/Previews/Exterior.png
A	SourceArt/Aircraft/Previews/Nose.png
A	SourceArt/Aircraft/Previews/NoseSide.png
M	SourceArt/Aircraft/SilentAtollPassenger.blend
M	Unity/Assets/Art/SilentAtollPassenger.fbx
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/first-person.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
A	Verification/Unity/nose-side.png
A	Verification/Unity/nose.png
M	Verification/Unity/playthrough.json
M	Verification/Unity/tail.png
A	tools/aircraft_nose.py
M	tools/build_aircraft.py
M	tools/render_aircraft.py
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
9	4	SourceArt/Aircraft/GeometryReport.json
-	-	SourceArt/Aircraft/Previews/Exterior.png
-	-	SourceArt/Aircraft/Previews/Nose.png
-	-	SourceArt/Aircraft/Previews/NoseSide.png
-	-	SourceArt/Aircraft/SilentAtollPassenger.blend
-	-	Unity/Assets/Art/SilentAtollPassenger.fbx
15	14	Unity/Assets/Scenes/SilentAtoll.unity
6	1	Unity/Assets/Scripts/Runtime/AtollGame.cs
8	1	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
-	-	Verification/Unity/aircraft.png
2	2	Verification/Unity/build-checks.json
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/nose-side.png
-	-	Verification/Unity/nose.png
4	4	Verification/Unity/playthrough.json
-	-	Verification/Unity/tail.png
139	0	tools/aircraft_nose.py
4	13	tools/build_aircraft.py
8	0	tools/render_aircraft.py
```

### `399062a55b93479f89099bd1d89fd6a3103c6d6d` — fix: align rounded cabin windows and contain interior panels

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T13:47:21+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T13:47:21+09:00`
- Parents: `d2d112578d3d17971e2fbdb4d54b23e00898dc94`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Aircraft/GeometryReport.json
A	SourceArt/Aircraft/Previews/Door.png
M	SourceArt/Aircraft/Previews/Exterior.png
M	SourceArt/Aircraft/Previews/Nose.png
M	SourceArt/Aircraft/Previews/NoseSide.png
A	SourceArt/Aircraft/Previews/Window.png
M	SourceArt/Aircraft/SilentAtollPassenger.blend
M	Unity/Assets/Art/SilentAtollPassenger.fbx
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
A	Verification/Unity/door.png
M	Verification/Unity/first-person.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/nose-side.png
M	Verification/Unity/nose.png
M	Verification/Unity/playthrough.json
M	Verification/Unity/tail.png
A	Verification/Unity/window.png
A	tools/aircraft_windows.py
M	tools/build_aircraft.py
M	tools/render_aircraft.py
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
4	4	SourceArt/Aircraft/GeometryReport.json
-	-	SourceArt/Aircraft/Previews/Door.png
-	-	SourceArt/Aircraft/Previews/Exterior.png
-	-	SourceArt/Aircraft/Previews/Nose.png
-	-	SourceArt/Aircraft/Previews/NoseSide.png
-	-	SourceArt/Aircraft/Previews/Window.png
-	-	SourceArt/Aircraft/SilentAtollPassenger.blend
-	-	Unity/Assets/Art/SilentAtollPassenger.fbx
70	70	Unity/Assets/Scenes/SilentAtoll.unity
4	0	Unity/Assets/Scripts/Runtime/AtollGame.cs
9	1	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
-	-	Verification/Unity/aircraft.png
2	2	Verification/Unity/build-checks.json
-	-	Verification/Unity/door.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/nose-side.png
-	-	Verification/Unity/nose.png
3	3	Verification/Unity/playthrough.json
-	-	Verification/Unity/tail.png
-	-	Verification/Unity/window.png
111	0	tools/aircraft_windows.py
4	0	tools/build_aircraft.py
6	0	tools/render_aircraft.py
```

### `48e4977076ecb02d2debc9d425a7723daa6db850` — feat: use supplied Tropical Island for landing and camp map

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T14:57:32+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T14:57:32+09:00`
- Parents: `399062a55b93479f89099bd1d89fd6a3103c6d6d`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Art/Island.meta
A	Unity/Assets/Art/Island/BLENDSWAP_LICENSE.txt
A	Unity/Assets/Art/Island/BLENDSWAP_LICENSE.txt.meta
A	Unity/Assets/Art/Island/ImportReport.json
A	Unity/Assets/Art/Island/ImportReport.json.meta
A	Unity/Assets/Art/Island/Island_Greenery.mat
A	Unity/Assets/Art/Island/Island_Greenery.mat.meta
A	Unity/Assets/Art/Island/Island_Terrain.mat
A	Unity/Assets/Art/Island/Island_Terrain.mat.meta
A	Unity/Assets/Art/Island/Island_rock_001.mat
A	Unity/Assets/Art/Island/Island_rock_001.mat.meta
A	Unity/Assets/Art/Island/Island_treewood.mat
A	Unity/Assets/Art/Island/Island_treewood.mat.meta
A	Unity/Assets/Art/Island/Terrain.jpg
A	Unity/Assets/Art/Island/Terrain.jpg.meta
A	Unity/Assets/Art/Island/TropicalIsland.fbx
A	Unity/Assets/Art/Island/TropicalIsland.fbx.meta
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
A	Verification/Unity/island-camp.png
A	Verification/Unity/island-map.png
A	Verification/Unity/island-overview.png
A	Verification/Unity/island-parachute.png
M	Verification/Unity/playthrough.json
A	assets/island/BLENDSWAP_LICENSE.txt
A	assets/island/Clouds2.jpg
A	assets/island/ISLAND3.blend
A	assets/island/island_terrain_texturemap.jpg
A	assets/island/ocean_with_shore_texturemap.jpg
A	tools/import_island.py
```

추가 줄 / 삭제 줄 / 경로:

```text
2	0	README.md
17	1	THIRD_PARTY_ASSETS.md
8	0	Unity/Assets/Art/Island.meta
79	0	Unity/Assets/Art/Island/BLENDSWAP_LICENSE.txt
7	0	Unity/Assets/Art/Island/BLENDSWAP_LICENSE.txt.meta
17	0	Unity/Assets/Art/Island/ImportReport.json
7	0	Unity/Assets/Art/Island/ImportReport.json.meta
84	0	Unity/Assets/Art/Island/Island_Greenery.mat
8	0	Unity/Assets/Art/Island/Island_Greenery.mat.meta
84	0	Unity/Assets/Art/Island/Island_Terrain.mat
8	0	Unity/Assets/Art/Island/Island_Terrain.mat.meta
84	0	Unity/Assets/Art/Island/Island_rock_001.mat
8	0	Unity/Assets/Art/Island/Island_rock_001.mat.meta
84	0	Unity/Assets/Art/Island/Island_treewood.mat
8	0	Unity/Assets/Art/Island/Island_treewood.mat.meta
-	-	Unity/Assets/Art/Island/Terrain.jpg
182	0	Unity/Assets/Art/Island/Terrain.jpg.meta
-	-	Unity/Assets/Art/Island/TropicalIsland.fbx
131	0	Unity/Assets/Art/Island/TropicalIsland.fbx.meta
73	70	Unity/Assets/Scenes/SilentAtoll.unity
33	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
23	3	Unity/Assets/Scripts/Runtime/AtollGame.cs
49	18	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aircraft.png
9	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/island-camp.png
-	-	Verification/Unity/island-map.png
-	-	Verification/Unity/island-overview.png
-	-	Verification/Unity/island-parachute.png
10	4	Verification/Unity/playthrough.json
79	0	assets/island/BLENDSWAP_LICENSE.txt
-	-	assets/island/Clouds2.jpg
-	-	assets/island/ISLAND3.blend
-	-	assets/island/island_terrain_texturemap.jpg
-	-	assets/island/ocean_with_shore_texturemap.jpg
83	0	tools/import_island.py
```

### `29b33a9ca2c4d818a157dc143f40ad0236ec16f4` — feat: cut emergency landing to black before first camp day

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T15:04:45+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T15:04:45+09:00`
- Parents: `48e4977076ecb02d2debc9d425a7723daa6db850`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/LandingCut.cs
A	Unity/Assets/Scripts/Runtime/LandingCut.cs.meta
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/build-checks.json
A	Verification/Unity/camp-reveal.png
A	Verification/Unity/camp-start.png
A	Verification/Unity/landing-blackout.png
A	Verification/Unity/landing-transition.mp4
M	Verification/Unity/playthrough.json
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
70	70	Unity/Assets/Scenes/SilentAtoll.unity
6	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
38	5	Unity/Assets/Scripts/Runtime/AtollGame.cs
50	0	Unity/Assets/Scripts/Runtime/LandingCut.cs
2	0	Unity/Assets/Scripts/Runtime/LandingCut.cs.meta
2	2	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
5	0	Unity/Assets/Scripts/Runtime/WorldFactory.cs
7	0	Verification/Unity/build-checks.json
-	-	Verification/Unity/camp-reveal.png
-	-	Verification/Unity/camp-start.png
-	-	Verification/Unity/landing-blackout.png
-	-	Verification/Unity/landing-transition.mp4
5	4	Verification/Unity/playthrough.json
```

### `1036d79d7368beac901aea4ded3c40b0daa5b7fd` — feat: place individually collectible cabin supplies with persistent world state

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T23:58:32+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-12T23:58:32+09:00`
- Parents: `29b33a9ca2c4d818a157dc143f40ad0236ec16f4`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Art/Supplies.meta
A	Unity/Assets/Art/Supplies/CabinSupplies.fbx
A	Unity/Assets/Art/Supplies/CabinSupplies.fbx.meta
A	Unity/Assets/Art/Supplies/Supply_BottleBlue.mat
A	Unity/Assets/Art/Supplies/Supply_BottleBlue.mat.meta
A	Unity/Assets/Art/Supplies/Supply_BrushedSteel.mat
A	Unity/Assets/Art/Supplies/Supply_BrushedSteel.mat.meta
A	Unity/Assets/Art/Supplies/Supply_FoodOlive.mat
A	Unity/Assets/Art/Supplies/Supply_FoodOlive.mat.meta
A	Unity/Assets/Art/Supplies/Supply_LabelIvory.mat
A	Unity/Assets/Art/Supplies/Supply_LabelIvory.mat.meta
A	Unity/Assets/Art/Supplies/Supply_Lens.mat
A	Unity/Assets/Art/Supplies/Supply_Lens.mat.meta
A	Unity/Assets/Art/Supplies/Supply_MedicalCase.mat
A	Unity/Assets/Art/Supplies/Supply_MedicalCase.mat.meta
A	Unity/Assets/Art/Supplies/Supply_PrintNavy.mat
A	Unity/Assets/Art/Supplies/Supply_PrintNavy.mat.meta
A	Unity/Assets/Art/Supplies/Supply_Rubber.mat
A	Unity/Assets/Art/Supplies/Supply_Rubber.mat.meta
A	Unity/Assets/Resources/Data/cabin_supplies.json
A	Unity/Assets/Resources/Data/cabin_supplies.json.meta
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/CabinSupply.cs
A	Unity/Assets/Scripts/Runtime/CabinSupply.cs.meta
M	Unity/Assets/Scripts/Runtime/Collectible.cs
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/camp-start.png
A	Verification/Unity/canned-food.png
M	Verification/Unity/first-person.png
A	Verification/Unity/full-backpack.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
A	Verification/Unity/medical-galley.png
M	Verification/Unity/playthrough.json
A	Verification/Unity/radio-galley.png
A	Verification/Unity/supply-deposit.png
A	tools/build_cabin_supplies.py
```

추가 줄 / 삭제 줄 / 경로:

```text
5	3	README.md
1	1	THIRD_PARTY_ASSETS.md
8	0	Unity/Assets/Art/Supplies.meta
-	-	Unity/Assets/Art/Supplies/CabinSupplies.fbx
151	0	Unity/Assets/Art/Supplies/CabinSupplies.fbx.meta
85	0	Unity/Assets/Art/Supplies/Supply_BottleBlue.mat
8	0	Unity/Assets/Art/Supplies/Supply_BottleBlue.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_BrushedSteel.mat
8	0	Unity/Assets/Art/Supplies/Supply_BrushedSteel.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_FoodOlive.mat
8	0	Unity/Assets/Art/Supplies/Supply_FoodOlive.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_LabelIvory.mat
8	0	Unity/Assets/Art/Supplies/Supply_LabelIvory.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_Lens.mat
8	0	Unity/Assets/Art/Supplies/Supply_Lens.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_MedicalCase.mat
8	0	Unity/Assets/Art/Supplies/Supply_MedicalCase.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_PrintNavy.mat
8	0	Unity/Assets/Art/Supplies/Supply_PrintNavy.mat.meta
85	0	Unity/Assets/Art/Supplies/Supply_Rubber.mat
8	0	Unity/Assets/Art/Supplies/Supply_Rubber.mat.meta
204	0	Unity/Assets/Resources/Data/cabin_supplies.json
7	0	Unity/Assets/Resources/Data/cabin_supplies.json.meta
1730	15	Unity/Assets/Scenes/SilentAtoll.unity
52	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
86	46	Unity/Assets/Scripts/Runtime/AtollGame.cs
34	0	Unity/Assets/Scripts/Runtime/CabinSupply.cs
2	0	Unity/Assets/Scripts/Runtime/CabinSupply.cs.meta
23	1	Unity/Assets/Scripts/Runtime/Collectible.cs
35	0	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
27	42	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
12	0	Verification/Unity/build-checks.json
-	-	Verification/Unity/camp-start.png
-	-	Verification/Unity/canned-food.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/full-backpack.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/medical-galley.png
14	6	Verification/Unity/playthrough.json
-	-	Verification/Unity/radio-galley.png
-	-	Verification/Unity/supply-deposit.png
78	0	tools/build_cabin_supplies.py
```

### `63f9218188f8f1f09486649ee065dbd03bfcd8e5` — style: remove cabin collection banners and reduce HUD

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T10:32:21+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T10:32:21+09:00`
- Parents: `1036d79d7368beac901aea4ded3c40b0daa5b7fd`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/canned-food.png
M	Verification/Unity/first-person.png
M	Verification/Unity/full-backpack.png
A	Verification/Unity/inventory.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/medical-galley.png
M	Verification/Unity/playthrough.json
M	Verification/Unity/radio-galley.png
M	Verification/Unity/supply-deposit.png
```

추가 줄 / 삭제 줄 / 경로:

```text
1	0	README.md
39	28	Unity/Assets/Scripts/Runtime/AtollGame.cs
-	-	Verification/Unity/aimed-supply.png
2	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/canned-food.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/full-backpack.png
-	-	Verification/Unity/inventory.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/medical-galley.png
3	3	Verification/Unity/playthrough.json
-	-	Verification/Unity/radio-galley.png
-	-	Verification/Unity/supply-deposit.png
```

### `d799ba69ad1ec1c06f273b2647bbef115d62f939` — feat: narrate engine failure and deploy oxygen masks before collection

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T10:58:02+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T10:58:02+09:00`
- Parents: `63f9218188f8f1f09486649ee065dbd03bfcd8e5`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Resources/Audio.meta
A	Unity/Assets/Resources/Audio/Opening.meta
A	Unity/Assets/Resources/Audio/Opening/Narration.json
A	Unity/Assets/Resources/Audio/Opening/Narration.json.meta
A	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
A	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav.meta
A	Unity/Assets/Resources/Audio/Opening/emergency.wav
A	Unity/Assets/Resources/Audio/Opening/emergency.wav.meta
A	Unity/Assets/Resources/Audio/Opening/ordinary.wav
A	Unity/Assets/Resources/Audio/Opening/ordinary.wav.meta
A	Unity/Assets/Resources/Audio/Opening/survive.wav
A	Unity/Assets/Resources/Audio/Opening/survive.wav.meta
A	Unity/Assets/Resources/EngineSmoke.shader
A	Unity/Assets/Resources/EngineSmoke.shader.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
A	Unity/Assets/Scripts/Runtime/OpeningSequence.cs.meta
A	Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs
A	Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs.meta
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/canned-food.png
M	Verification/Unity/first-person.png
M	Verification/Unity/full-backpack.png
M	Verification/Unity/inventory.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/medical-galley.png
A	Verification/Unity/opening-calm.png
A	Verification/Unity/opening-checks.json
A	Verification/Unity/opening-collection.png
A	Verification/Unity/opening-engine-smoke.png
A	Verification/Unity/opening-masks.png
A	Verification/Unity/opening.mp4
M	Verification/Unity/playthrough.json
M	Verification/Unity/radio-galley.png
M	Verification/Unity/supply-deposit.png
A	tools/build_opening_audio.py
```

추가 줄 / 삭제 줄 / 경로:

```text
11	1	README.md
10	0	THIRD_PARTY_ASSETS.md
8	0	Unity/Assets/Resources/Audio.meta
8	0	Unity/Assets/Resources/Audio/Opening.meta
22	0	Unity/Assets/Resources/Audio/Opening/Narration.json
7	0	Unity/Assets/Resources/Audio/Opening/Narration.json.meta
-	-	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
23	0	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav.meta
-	-	Unity/Assets/Resources/Audio/Opening/emergency.wav
23	0	Unity/Assets/Resources/Audio/Opening/emergency.wav.meta
-	-	Unity/Assets/Resources/Audio/Opening/ordinary.wav
23	0	Unity/Assets/Resources/Audio/Opening/ordinary.wav.meta
-	-	Unity/Assets/Resources/Audio/Opening/survive.wav
23	0	Unity/Assets/Resources/Audio/Opening/survive.wav.meta
24	0	Unity/Assets/Resources/EngineSmoke.shader
9	0	Unity/Assets/Resources/EngineSmoke.shader.meta
3	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
52	2	Unity/Assets/Scripts/Runtime/AtollGame.cs
183	0	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
2	0	Unity/Assets/Scripts/Runtime/OpeningSequence.cs.meta
23	0	Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs
2	0	Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs.meta
1	1	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
5	2	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
10	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/canned-food.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/full-backpack.png
-	-	Verification/Unity/inventory.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/medical-galley.png
-	-	Verification/Unity/opening-calm.png
11	0	Verification/Unity/opening-checks.json
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening.mp4
4	4	Verification/Unity/playthrough.json
-	-	Verification/Unity/radio-galley.png
-	-	Verification/Unity/supply-deposit.png
16	0	tools/build_opening_audio.py
```

### `5b7fa55f2bfd36e42a19e448fda9c3b326fa3421` — feat: separate dialogue roles and replace opening system speech with neural voices

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T11:29:24+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T11:29:24+09:00`
- Parents: `d799ba69ad1ec1c06f273b2647bbef115d62f939`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
M	Unity/Assets/Resources/Audio/Opening/Narration.json
M	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
M	Unity/Assets/Resources/Audio/Opening/emergency.wav
M	Unity/Assets/Resources/Audio/Opening/ordinary.wav
D	Unity/Assets/Resources/Audio/Opening/survive.wav
D	Unity/Assets/Resources/Audio/Opening/survive.wav.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs
A	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs.meta
M	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
M	Verification/Unity/build-checks.json
A	Verification/Unity/narration-preview.m4a
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-checks.json
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-masks.png
A	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
A	data/opening_dialogue.json
M	tools/build_opening_audio.py
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
11	4	THIRD_PARTY_ASSETS.md
21	9	Unity/Assets/Resources/Audio/Opening/Narration.json
-	-	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
-	-	Unity/Assets/Resources/Audio/Opening/emergency.wav
-	-	Unity/Assets/Resources/Audio/Opening/ordinary.wav
-	-	Unity/Assets/Resources/Audio/Opening/survive.wav
0	23	Unity/Assets/Resources/Audio/Opening/survive.wav.meta
5	2	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
12	3	Unity/Assets/Scripts/Runtime/AtollGame.cs
50	0	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs
2	0	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs.meta
36	21	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
6	2	Verification/Unity/build-checks.json
-	-	Verification/Unity/narration-preview.m4a
-	-	Verification/Unity/opening-calm.png
2	0	Verification/Unity/opening-checks.json
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
38	0	data/opening_dialogue.json
58	14	tools/build_opening_audio.py
```

### `866ceacbba3d5cab78ef8b51730c2d779e508041` — feat: switch opening voices to English with independent Korean subtitles

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T11:37:41+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T11:37:41+09:00`
- Parents: `5b7fa55f2bfd36e42a19e448fda9c3b326fa3421`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
M	Unity/Assets/Resources/Audio/Opening/Narration.json
M	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
M	Unity/Assets/Resources/Audio/Opening/emergency.wav
M	Unity/Assets/Resources/Audio/Opening/ordinary.wav
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs
M	Verification/Unity/build-checks.json
A	Verification/Unity/narration-english.m4a
M	Verification/Unity/narration-preview.m4a
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-checks.json
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
A	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
M	data/opening_dialogue.json
M	tools/build_opening_audio.py
```

추가 줄 / 삭제 줄 / 경로:

```text
2	2	README.md
3	3	THIRD_PARTY_ASSETS.md
11	3	Unity/Assets/Resources/Audio/Opening/Narration.json
-	-	Unity/Assets/Resources/Audio/Opening/across_the_sea.wav
-	-	Unity/Assets/Resources/Audio/Opening/emergency.wav
-	-	Unity/Assets/Resources/Audio/Opening/ordinary.wav
2	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
4	3	Unity/Assets/Scripts/Runtime/OpeningDialogue.cs
6	4	Verification/Unity/build-checks.json
-	-	Verification/Unity/narration-english.m4a
-	-	Verification/Unity/narration-preview.m4a
-	-	Verification/Unity/opening-calm.png
4	2	Verification/Unity/opening-checks.json
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
15	9	data/opening_dialogue.json
1	1	tools/build_opening_audio.py
```

### `a9421b38b32a547ae0e28554ac2178bfd9ff693f` — Fix aircraft windows and wing surfaces; animate ocean

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:05:27+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:05:46+09:00`
- Parents: `866ceacbba3d5cab78ef8b51730c2d779e508041`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Aircraft/GeometryReport.json
M	SourceArt/Aircraft/SilentAtollPassenger.blend
M	Unity/Assets/Art/SilentAtollPassenger.fbx
M	Unity/Assets/Resources/CabinAO.shader
A	Unity/Assets/Resources/OceanWater.shader
A	Unity/Assets/Resources/OceanWater.shader.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/CabinLighting.cs
A	Unity/Assets/Scripts/Runtime/OceanSurface.cs
A	Unity/Assets/Scripts/Runtime/OceanSurface.cs.meta
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/camp-reveal.png
M	Verification/Unity/camp-start.png
M	Verification/Unity/canned-food.png
M	Verification/Unity/door.png
A	Verification/Unity/engine-mount-rear.png
A	Verification/Unity/engine-mount.png
M	Verification/Unity/first-person.png
M	Verification/Unity/full-backpack.png
M	Verification/Unity/inventory.png
M	Verification/Unity/island-camp.png
M	Verification/Unity/island-map.png
M	Verification/Unity/island-overview.png
M	Verification/Unity/island-parachute.png
A	Verification/Unity/left-wing.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/medical-galley.png
M	Verification/Unity/nose-side.png
M	Verification/Unity/nose.png
A	Verification/Unity/ocean-shore.png
A	Verification/Unity/ocean-waves.png
A	Verification/Unity/ocean.mp4
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
M	Verification/Unity/playthrough.json
M	Verification/Unity/radio-galley.png
A	Verification/Unity/rear-door.png
A	Verification/Unity/right-wing.png
A	Verification/Unity/seated-window.png
M	Verification/Unity/supply-deposit.png
M	Verification/Unity/tail.png
M	Verification/Unity/window.png
A	tools/aircraft_engines.py
M	tools/aircraft_nose.py
M	tools/aircraft_windows.py
M	tools/build_aircraft.py
M	tools/render_aircraft.py
```

추가 줄 / 삭제 줄 / 경로:

```text
2	1	README.md
20	4	SourceArt/Aircraft/GeometryReport.json
-	-	SourceArt/Aircraft/SilentAtollPassenger.blend
-	-	Unity/Assets/Art/SilentAtollPassenger.fbx
10	6	Unity/Assets/Resources/CabinAO.shader
84	0	Unity/Assets/Resources/OceanWater.shader
9	0	Unity/Assets/Resources/OceanWater.shader.meta
4	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
25	0	Unity/Assets/Scripts/Runtime/AtollGame.cs
1	1	Unity/Assets/Scripts/Runtime/CabinLighting.cs
60	0	Unity/Assets/Scripts/Runtime/OceanSurface.cs
2	0	Unity/Assets/Scripts/Runtime/OceanSurface.cs.meta
35	5	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
-	-	Verification/Unity/aircraft.png
24	2	Verification/Unity/build-checks.json
-	-	Verification/Unity/camp-reveal.png
-	-	Verification/Unity/camp-start.png
-	-	Verification/Unity/canned-food.png
-	-	Verification/Unity/door.png
-	-	Verification/Unity/engine-mount-rear.png
-	-	Verification/Unity/engine-mount.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/full-backpack.png
-	-	Verification/Unity/inventory.png
-	-	Verification/Unity/island-camp.png
-	-	Verification/Unity/island-map.png
-	-	Verification/Unity/island-overview.png
-	-	Verification/Unity/island-parachute.png
-	-	Verification/Unity/left-wing.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/medical-galley.png
-	-	Verification/Unity/nose-side.png
-	-	Verification/Unity/nose.png
-	-	Verification/Unity/ocean-shore.png
-	-	Verification/Unity/ocean-waves.png
-	-	Verification/Unity/ocean.mp4
-	-	Verification/Unity/opening-calm.png
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
4	4	Verification/Unity/playthrough.json
-	-	Verification/Unity/radio-galley.png
-	-	Verification/Unity/rear-door.png
-	-	Verification/Unity/right-wing.png
-	-	Verification/Unity/seated-window.png
-	-	Verification/Unity/supply-deposit.png
-	-	Verification/Unity/tail.png
-	-	Verification/Unity/window.png
61	0	tools/aircraft_engines.py
9	0	tools/aircraft_nose.py
17	2	tools/aircraft_windows.py
3	8	tools/build_aircraft.py
1	1	tools/render_aircraft.py
```

### `5794ebff6e919a557990ecc1b3ca0d522944e27d` — Add moving open-ocean swells and whitecaps to aircraft views

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:31:13+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:31:13+09:00`
- Parents: `a9421b38b32a547ae0e28554ac2178bfd9ff693f`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	Unity/Assets/Resources/OceanWater.shader
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/OceanSurface.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/engine-mount-rear.png
M	Verification/Unity/engine-mount.png
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
M	Verification/Unity/playthrough.json
M	Verification/Unity/seated-window.png
A	Verification/Unity/window-ocean-motion.png
A	Verification/Unity/window-ocean.png
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
36	6	Unity/Assets/Resources/OceanWater.shader
3	0	Unity/Assets/Scripts/Runtime/AtollGame.cs
9	1	Unity/Assets/Scripts/Runtime/OceanSurface.cs
9	1	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aircraft.png
14	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/engine-mount-rear.png
-	-	Verification/Unity/engine-mount.png
-	-	Verification/Unity/opening-calm.png
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
3	3	Verification/Unity/playthrough.json
-	-	Verification/Unity/seated-window.png
-	-	Verification/Unity/window-ocean-motion.png
-	-	Verification/Unity/window-ocean.png
```

### `cf9c23756760088f7cd3b6a234a832dccf633b82` — Break up ocean wave repetition with spatially varying wave packets

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:49:32+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T13:49:32+09:00`
- Parents: `5794ebff6e919a557990ecc1b3ca0d522944e27d`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	Unity/Assets/Resources/OceanWater.shader
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/engine-mount-rear.png
M	Verification/Unity/engine-mount.png
M	Verification/Unity/ocean-shore.png
A	Verification/Unity/ocean-wave-packets.mp4
M	Verification/Unity/ocean-waves.png
M	Verification/Unity/ocean.mp4
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
M	Verification/Unity/playthrough.json
M	Verification/Unity/seated-window.png
M	Verification/Unity/window-ocean-motion.png
A	Verification/Unity/window-ocean-wave-packets.png
M	Verification/Unity/window-ocean.png
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
73	31	Unity/Assets/Resources/OceanWater.shader
-	-	Verification/Unity/aircraft.png
15	5	Verification/Unity/build-checks.json
-	-	Verification/Unity/engine-mount-rear.png
-	-	Verification/Unity/engine-mount.png
-	-	Verification/Unity/ocean-shore.png
-	-	Verification/Unity/ocean-wave-packets.mp4
-	-	Verification/Unity/ocean-waves.png
-	-	Verification/Unity/ocean.mp4
-	-	Verification/Unity/opening-calm.png
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
4	4	Verification/Unity/playthrough.json
-	-	Verification/Unity/seated-window.png
-	-	Verification/Unity/window-ocean-motion.png
-	-	Verification/Unity/window-ocean-wave-packets.png
-	-	Verification/Unity/window-ocean.png
```

### `906d3f4cc7c6e3c0e7278cf2de958ae37e69a3fa` — Seal aircraft tail and require door escape within sixty seconds

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T14:21:30+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-13T14:21:30+09:00`
- Parents: `cf9c23756760088f7cd3b6a234a832dccf633b82`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Aircraft/GeometryReport.json
M	SourceArt/Aircraft/SilentAtollPassenger.blend
A	Unity/Assets/Art/Materials/Escape_Green.mat
A	Unity/Assets/Art/Materials/Escape_Green.mat.meta
M	Unity/Assets/Art/SilentAtollPassenger.fbx
M	Unity/Assets/Art/SilentAtollPassenger.fbx.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/CabinExit.cs
A	Unity/Assets/Scripts/Runtime/CabinExit.cs.meta
M	Unity/Assets/Scripts/Runtime/LandingCut.cs
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/aircraft.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/camp-reveal.png
M	Verification/Unity/camp-start.png
M	Verification/Unity/canned-food.png
M	Verification/Unity/door.png
A	Verification/Unity/emergency-exit-closed.png
A	Verification/Unity/emergency-exit-open.png
M	Verification/Unity/engine-mount-rear.png
M	Verification/Unity/engine-mount.png
A	Verification/Unity/escape-rules.json
A	Verification/Unity/escape-timeout-death.png
M	Verification/Unity/first-person.png
M	Verification/Unity/full-backpack.png
M	Verification/Unity/inventory.png
M	Verification/Unity/island-camp.png
M	Verification/Unity/island-map.png
M	Verification/Unity/island-overview.png
M	Verification/Unity/island-parachute.png
M	Verification/Unity/left-wing.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/medical-galley.png
M	Verification/Unity/nose-side.png
M	Verification/Unity/nose.png
M	Verification/Unity/ocean-shore.png
M	Verification/Unity/ocean-waves.png
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
A	Verification/Unity/physical-door-escape.png
M	Verification/Unity/playthrough.json
M	Verification/Unity/radio-galley.png
M	Verification/Unity/rear-door.png
A	Verification/Unity/rear-pressure-bulkhead.png
M	Verification/Unity/right-wing.png
M	Verification/Unity/seated-window.png
M	Verification/Unity/supply-deposit.png
M	Verification/Unity/tail.png
M	Verification/Unity/window-ocean-motion.png
M	Verification/Unity/window-ocean.png
M	tools/aircraft_tail.py
M	tools/aircraft_windows.py
```

추가 줄 / 삭제 줄 / 경로:

```text
5	3	README.md
15	14	SourceArt/Aircraft/GeometryReport.json
-	-	SourceArt/Aircraft/SilentAtollPassenger.blend
84	0	Unity/Assets/Art/Materials/Escape_Green.mat
8	0	Unity/Assets/Art/Materials/Escape_Green.mat.meta
-	-	Unity/Assets/Art/SilentAtollPassenger.fbx
5	0	Unity/Assets/Art/SilentAtollPassenger.fbx.meta
23	2	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
78	7	Unity/Assets/Scripts/Runtime/AtollGame.cs
31	0	Unity/Assets/Scripts/Runtime/CabinExit.cs
2	0	Unity/Assets/Scripts/Runtime/CabinExit.cs.meta
1	0	Unity/Assets/Scripts/Runtime/LandingCut.cs
50	7	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
6	3	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
-	-	Verification/Unity/aircraft.png
28	3	Verification/Unity/build-checks.json
-	-	Verification/Unity/camp-reveal.png
-	-	Verification/Unity/camp-start.png
-	-	Verification/Unity/canned-food.png
-	-	Verification/Unity/door.png
-	-	Verification/Unity/emergency-exit-closed.png
-	-	Verification/Unity/emergency-exit-open.png
-	-	Verification/Unity/engine-mount-rear.png
-	-	Verification/Unity/engine-mount.png
12	0	Verification/Unity/escape-rules.json
-	-	Verification/Unity/escape-timeout-death.png
-	-	Verification/Unity/first-person.png
-	-	Verification/Unity/full-backpack.png
-	-	Verification/Unity/inventory.png
-	-	Verification/Unity/island-camp.png
-	-	Verification/Unity/island-map.png
-	-	Verification/Unity/island-overview.png
-	-	Verification/Unity/island-parachute.png
-	-	Verification/Unity/left-wing.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/medical-galley.png
-	-	Verification/Unity/nose-side.png
-	-	Verification/Unity/nose.png
-	-	Verification/Unity/ocean-shore.png
-	-	Verification/Unity/ocean-waves.png
-	-	Verification/Unity/opening-calm.png
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
-	-	Verification/Unity/physical-door-escape.png
5	5	Verification/Unity/playthrough.json
-	-	Verification/Unity/radio-galley.png
-	-	Verification/Unity/rear-door.png
-	-	Verification/Unity/rear-pressure-bulkhead.png
-	-	Verification/Unity/right-wing.png
-	-	Verification/Unity/seated-window.png
-	-	Verification/Unity/supply-deposit.png
-	-	Verification/Unity/tail.png
-	-	Verification/Unity/window-ocean-motion.png
-	-	Verification/Unity/window-ocean.png
7	3	tools/aircraft_tail.py
56	8	tools/aircraft_windows.py
```

### `efc4d9aef95ccb3726ecacbd49b8334271a820b8` — Add playable freefall, parachute steering and continuous cabin turbulence

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-14T16:51:30+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-14T16:51:30+09:00`
- Parents: `906d3f4cc7c6e3c0e7278cf2de958ae37e69a3fa`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
A	SourceArt/Characters/DescentSurvivor.blend
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Art/Characters/DescentSurvivor.fbx
A	Unity/Assets/Art/Characters/DescentSurvivor.fbx.meta
M	Unity/Assets/Scenes/SilentAtoll.unity
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/CabinTurbulence.cs
A	Unity/Assets/Scripts/Runtime/CabinTurbulence.cs.meta
A	Unity/Assets/Scripts/Runtime/DescentFlight.cs
A	Unity/Assets/Scripts/Runtime/DescentFlight.cs.meta
A	Unity/Assets/Scripts/Runtime/DescentPresentation.cs
A	Unity/Assets/Scripts/Runtime/DescentPresentation.cs.meta
M	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Unity/Assets/Scripts/Runtime/WorldFactory.cs
M	Verification/Unity/aimed-supply.png
M	Verification/Unity/build-checks.json
M	Verification/Unity/camp-reveal.png
M	Verification/Unity/camp-start.png
A	Verification/Unity/canopy-flight.png
A	Verification/Unity/collection-buffeting.mp4
A	Verification/Unity/collection-buffeting.png
M	Verification/Unity/emergency-exit-closed.png
M	Verification/Unity/emergency-exit-open.png
M	Verification/Unity/escape-rules.json
M	Verification/Unity/escape-timeout-death.png
A	Verification/Unity/flight-resumed.png
A	Verification/Unity/flight.json
A	Verification/Unity/freefall.png
M	Verification/Unity/island-parachute.png
M	Verification/Unity/locker-closed.png
M	Verification/Unity/locker-open.png
M	Verification/Unity/opening-calm.png
M	Verification/Unity/opening-checks.json
M	Verification/Unity/opening-collection.png
M	Verification/Unity/opening-engine-smoke.png
M	Verification/Unity/opening-english.mp4
M	Verification/Unity/opening-masks.png
M	Verification/Unity/opening-thought.png
M	Verification/Unity/opening.mp4
M	Verification/Unity/physical-door-escape.png
A	Verification/Unity/playable-descent.mp4
M	Verification/Unity/playthrough.json
A	tools/build_descent_survivor.py
```

추가 줄 / 삭제 줄 / 경로:

```text
7	4	README.md
-	-	SourceArt/Characters/DescentSurvivor.blend
1	1	THIRD_PARTY_ASSETS.md
-	-	Unity/Assets/Art/Characters/DescentSurvivor.fbx
141	0	Unity/Assets/Art/Characters/DescentSurvivor.fbx.meta
1	0	Unity/Assets/Scenes/SilentAtoll.unity
30	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
72	12	Unity/Assets/Scripts/Runtime/AtollGame.cs
24	0	Unity/Assets/Scripts/Runtime/CabinTurbulence.cs
2	0	Unity/Assets/Scripts/Runtime/CabinTurbulence.cs.meta
72	0	Unity/Assets/Scripts/Runtime/DescentFlight.cs
2	0	Unity/Assets/Scripts/Runtime/DescentFlight.cs.meta
160	0	Unity/Assets/Scripts/Runtime/DescentPresentation.cs
2	0	Unity/Assets/Scripts/Runtime/DescentPresentation.cs.meta
7	1	Unity/Assets/Scripts/Runtime/OpeningSequence.cs
19	2	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
16	27	Unity/Assets/Scripts/Runtime/WorldFactory.cs
-	-	Verification/Unity/aimed-supply.png
30	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/camp-reveal.png
-	-	Verification/Unity/camp-start.png
-	-	Verification/Unity/canopy-flight.png
-	-	Verification/Unity/collection-buffeting.mp4
-	-	Verification/Unity/collection-buffeting.png
-	-	Verification/Unity/emergency-exit-closed.png
-	-	Verification/Unity/emergency-exit-open.png
1	1	Verification/Unity/escape-rules.json
-	-	Verification/Unity/escape-timeout-death.png
-	-	Verification/Unity/flight-resumed.png
15	0	Verification/Unity/flight.json
-	-	Verification/Unity/freefall.png
-	-	Verification/Unity/island-parachute.png
-	-	Verification/Unity/locker-closed.png
-	-	Verification/Unity/locker-open.png
-	-	Verification/Unity/opening-calm.png
2	4	Verification/Unity/opening-checks.json
-	-	Verification/Unity/opening-collection.png
-	-	Verification/Unity/opening-engine-smoke.png
-	-	Verification/Unity/opening-english.mp4
-	-	Verification/Unity/opening-masks.png
-	-	Verification/Unity/opening-thought.png
-	-	Verification/Unity/opening.mp4
-	-	Verification/Unity/physical-door-escape.png
-	-	Verification/Unity/playable-descent.mp4
5	5	Verification/Unity/playthrough.json
70	0	tools/build_descent_survivor.py
```

### `3193948be74708a96fad800d003baf45843bf37f` — Rework parachute canopy, opening snatch and inertial flight controls

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-15T15:48:42+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-15T15:48:42+09:00`
- Parents: `efc4d9aef95ccb3726ecacbd49b8334271a820b8`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Characters/DescentSurvivor.blend
M	Unity/Assets/Art/Characters/DescentSurvivor.fbx
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/DescentFlight.cs
M	Unity/Assets/Scripts/Runtime/DescentPresentation.cs
A	Unity/Assets/Scripts/Runtime/RamAirCanopy.cs
A	Unity/Assets/Scripts/Runtime/RamAirCanopy.cs.meta
M	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
M	Verification/Unity/build-checks.json
A	Verification/Unity/canopy-banked-turn.png
M	Verification/Unity/canopy-flight.png
A	Verification/Unity/canopy-inlets.png
A	Verification/Unity/canopy-opening.png
M	Verification/Unity/flight-resumed.png
M	Verification/Unity/flight.json
M	Verification/Unity/freefall.png
A	Verification/Unity/head-down-dive.png
M	Verification/Unity/island-parachute.png
A	Verification/Unity/parachute-overhaul.mp4
M	Verification/Unity/playable-descent.mp4
M	Verification/Unity/playthrough.json
M	tools/build_descent_survivor.py
```

추가 줄 / 삭제 줄 / 경로:

```text
6	4	README.md
-	-	SourceArt/Characters/DescentSurvivor.blend
-	-	Unity/Assets/Art/Characters/DescentSurvivor.fbx
15	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
21	6	Unity/Assets/Scripts/Runtime/AtollGame.cs
50	34	Unity/Assets/Scripts/Runtime/DescentFlight.cs
75	59	Unity/Assets/Scripts/Runtime/DescentPresentation.cs
178	0	Unity/Assets/Scripts/Runtime/RamAirCanopy.cs
2	0	Unity/Assets/Scripts/Runtime/RamAirCanopy.cs.meta
3	2	Unity/Assets/Scripts/Runtime/SurvivalSession.cs
17	8	Verification/Unity/build-checks.json
-	-	Verification/Unity/canopy-banked-turn.png
-	-	Verification/Unity/canopy-flight.png
-	-	Verification/Unity/canopy-inlets.png
-	-	Verification/Unity/canopy-opening.png
-	-	Verification/Unity/flight-resumed.png
7	2	Verification/Unity/flight.json
-	-	Verification/Unity/freefall.png
-	-	Verification/Unity/head-down-dive.png
-	-	Verification/Unity/island-parachute.png
-	-	Verification/Unity/parachute-overhaul.mp4
-	-	Verification/Unity/playable-descent.mp4
4	4	Verification/Unity/playthrough.json
18	6	tools/build_descent_survivor.py
```

### `121bbda9096fafd93a391a7c25ee91132cbfacdc` — Add illustrated title menu, sign highlights and save-aware continue

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:12:22+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:12:22+09:00`
- Parents: `3193948be74708a96fad800d003baf45843bf37f`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Resources/Menu.meta
A	Unity/Assets/Resources/Menu/Title.png
A	Unity/Assets/Resources/Menu/Title.png.meta
A	Unity/Assets/Resources/Menu/TitleBlit.shader
A	Unity/Assets/Resources/Menu/TitleBlit.shader.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
A	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
A	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs.meta
M	Verification/Unity/build-checks.json
A	Verification/Unity/menu-continued-game.png
A	Verification/Unity/menu-hover-continue.png
A	Verification/Unity/menu-hover-new-game.png
A	Verification/Unity/menu-hover-quit.png
A	Verification/Unity/menu-hover-settings.png
A	Verification/Unity/menu-no-save.png
A	Verification/Unity/menu-overwrite-confirmation.png
A	Verification/Unity/menu-settings.png
A	Verification/Unity/menu.json
```

추가 줄 / 삭제 줄 / 경로:

```text
4	0	README.md
4	0	THIRD_PARTY_ASSETS.md
8	0	Unity/Assets/Resources/Menu.meta
-	-	Unity/Assets/Resources/Menu/Title.png
182	0	Unity/Assets/Resources/Menu/Title.png.meta
24	0	Unity/Assets/Resources/Menu/TitleBlit.shader
9	0	Unity/Assets/Resources/Menu/TitleBlit.shader.meta
6	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
120	23	Unity/Assets/Scripts/Runtime/AtollGame.cs
145	0	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
2	0	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs.meta
29	0	Verification/Unity/build-checks.json
-	-	Verification/Unity/menu-continued-game.png
-	-	Verification/Unity/menu-hover-continue.png
-	-	Verification/Unity/menu-hover-new-game.png
-	-	Verification/Unity/menu-hover-quit.png
-	-	Verification/Unity/menu-hover-settings.png
-	-	Verification/Unity/menu-no-save.png
-	-	Verification/Unity/menu-overwrite-confirmation.png
-	-	Verification/Unity/menu-settings.png
29	0	Verification/Unity/menu.json
```

### `909734c3690ee993a6f32c0b1a35a6e714afcf97` — Use supplied yellow sign artwork for menu hover states

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:24:40+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:24:40+09:00`
- Parents: `121bbda9096fafd93a391a7c25ee91132cbfacdc`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Resources/Menu/HoverBlit.shader
A	Unity/Assets/Resources/Menu/HoverBlit.shader.meta
A	Unity/Assets/Resources/Menu/HoverContinue.png
A	Unity/Assets/Resources/Menu/HoverContinue.png.meta
A	Unity/Assets/Resources/Menu/HoverNewGame.png
A	Unity/Assets/Resources/Menu/HoverNewGame.png.meta
A	Unity/Assets/Resources/Menu/HoverQuit.png
A	Unity/Assets/Resources/Menu/HoverQuit.png.meta
A	Unity/Assets/Resources/Menu/HoverSettings.png
A	Unity/Assets/Resources/Menu/HoverSettings.png.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
M	Verification/Unity/build-checks.json
M	Verification/Unity/menu-continued-game.png
M	Verification/Unity/menu-hover-continue.png
M	Verification/Unity/menu-hover-new-game.png
M	Verification/Unity/menu-hover-quit.png
M	Verification/Unity/menu-hover-settings.png
M	Verification/Unity/menu-no-save.png
M	Verification/Unity/menu-overwrite-confirmation.png
M	Verification/Unity/menu-settings.png
M	Verification/Unity/menu.json
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
1	1	THIRD_PARTY_ASSETS.md
32	0	Unity/Assets/Resources/Menu/HoverBlit.shader
9	0	Unity/Assets/Resources/Menu/HoverBlit.shader.meta
-	-	Unity/Assets/Resources/Menu/HoverContinue.png
182	0	Unity/Assets/Resources/Menu/HoverContinue.png.meta
-	-	Unity/Assets/Resources/Menu/HoverNewGame.png
182	0	Unity/Assets/Resources/Menu/HoverNewGame.png.meta
-	-	Unity/Assets/Resources/Menu/HoverQuit.png
182	0	Unity/Assets/Resources/Menu/HoverQuit.png.meta
-	-	Unity/Assets/Resources/Menu/HoverSettings.png
182	0	Unity/Assets/Resources/Menu/HoverSettings.png.meta
8	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
3	2	Unity/Assets/Scripts/Runtime/AtollGame.cs
66	21	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
20	1	Verification/Unity/build-checks.json
-	-	Verification/Unity/menu-continued-game.png
-	-	Verification/Unity/menu-hover-continue.png
-	-	Verification/Unity/menu-hover-new-game.png
-	-	Verification/Unity/menu-hover-quit.png
-	-	Verification/Unity/menu-hover-settings.png
-	-	Verification/Unity/menu-no-save.png
-	-	Verification/Unity/menu-overwrite-confirmation.png
-	-	Verification/Unity/menu-settings.png
20	1	Verification/Unity/menu.json
```

### `3a3fe191d7adc76619a53aa114b245229668bbff` — Keep title lettering fixed over generated hover wood

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:35:41+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:35:41+09:00`
- Parents: `909734c3690ee993a6f32c0b1a35a6e714afcf97`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
A	SourceArt/Menu/hover-generation.md
M	THIRD_PARTY_ASSETS.md
A	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader
A	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader.meta
A	Unity/Assets/Resources/Menu/AlignedHoverWood.png
A	Unity/Assets/Resources/Menu/AlignedHoverWood.png.meta
M	Unity/Assets/Resources/Menu/Title.png.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
A	Unity/Assets/Scripts/Runtime/MenuLettering.cs
A	Unity/Assets/Scripts/Runtime/MenuLettering.cs.meta
M	Verification/Unity/build-checks.json
M	Verification/Unity/menu-continued-game.png
M	Verification/Unity/menu-hover-continue.png
M	Verification/Unity/menu-hover-new-game.png
M	Verification/Unity/menu-hover-quit.png
M	Verification/Unity/menu-hover-settings.png
M	Verification/Unity/menu-no-save.png
M	Verification/Unity/menu-overwrite-confirmation.png
M	Verification/Unity/menu-settings.png
M	Verification/Unity/menu.json
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
13	0	SourceArt/Menu/hover-generation.md
3	1	THIRD_PARTY_ASSETS.md
39	0	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader
9	0	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader.meta
-	-	Unity/Assets/Resources/Menu/AlignedHoverWood.png
182	0	Unity/Assets/Resources/Menu/AlignedHoverWood.png.meta
1	1	Unity/Assets/Resources/Menu/Title.png.meta
7	9	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
2	2	Unity/Assets/Scripts/Runtime/AtollGame.cs
27	27	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
52	0	Unity/Assets/Scripts/Runtime/MenuLettering.cs
2	0	Unity/Assets/Scripts/Runtime/MenuLettering.cs.meta
53	20	Verification/Unity/build-checks.json
-	-	Verification/Unity/menu-continued-game.png
-	-	Verification/Unity/menu-hover-continue.png
-	-	Verification/Unity/menu-hover-new-game.png
-	-	Verification/Unity/menu-hover-quit.png
-	-	Verification/Unity/menu-hover-settings.png
-	-	Verification/Unity/menu-no-save.png
-	-	Verification/Unity/menu-overwrite-confirmation.png
-	-	Verification/Unity/menu-settings.png
53	20	Verification/Unity/menu.json
```

### `50ab4939aac09aa4997ffcf9b86d17c120e06c02` — Refine New Game lettering and keep both menu states aligned

- Author: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:42:09+09:00`
- Committer: `aodjo <jjoons2010@gmail.com>` / `2026-11-21T00:42:09+09:00`
- Parents: `3a3fe191d7adc76619a53aa114b245229668bbff`

변경 파일 (A 추가 / M 수정 / D 삭제 / R 이름 변경):

```text
M	README.md
M	SourceArt/Menu/hover-generation.md
A	SourceArt/Menu/new-game-lettering.md
M	THIRD_PARTY_ASSETS.md
M	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader
A	Unity/Assets/Resources/Menu/NewGameLettering.png
A	Unity/Assets/Resources/Menu/NewGameLettering.png.meta
M	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
M	Unity/Assets/Scripts/Runtime/AtollGame.cs
M	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
M	Verification/Unity/build-checks.json
M	Verification/Unity/menu-continued-game.png
M	Verification/Unity/menu-hover-continue.png
M	Verification/Unity/menu-hover-new-game.png
M	Verification/Unity/menu-hover-quit.png
M	Verification/Unity/menu-hover-settings.png
A	Verification/Unity/menu-new-game-normal.png
M	Verification/Unity/menu-no-save.png
M	Verification/Unity/menu-overwrite-confirmation.png
M	Verification/Unity/menu-settings.png
M	Verification/Unity/menu.json
```

추가 줄 / 삭제 줄 / 경로:

```text
1	1	README.md
2	0	SourceArt/Menu/hover-generation.md
11	0	SourceArt/Menu/new-game-lettering.md
2	0	THIRD_PARTY_ASSETS.md
17	4	Unity/Assets/Resources/Menu/AlignedHoverBlit.shader
-	-	Unity/Assets/Resources/Menu/NewGameLettering.png
182	0	Unity/Assets/Resources/Menu/NewGameLettering.png.meta
6	0	Unity/Assets/Scripts/Editor/ProjectBuilder.cs
3	2	Unity/Assets/Scripts/Runtime/AtollGame.cs
24	3	Unity/Assets/Scripts/Runtime/IllustratedMenu.cs
40	9	Verification/Unity/build-checks.json
-	-	Verification/Unity/menu-continued-game.png
-	-	Verification/Unity/menu-hover-continue.png
-	-	Verification/Unity/menu-hover-new-game.png
-	-	Verification/Unity/menu-hover-quit.png
-	-	Verification/Unity/menu-hover-settings.png
-	-	Verification/Unity/menu-new-game-normal.png
-	-	Verification/Unity/menu-no-save.png
-	-	Verification/Unity/menu-overwrite-confirmation.png
-	-	Verification/Unity/menu-settings.png
40	9	Verification/Unity/menu.json
```

## 증거 보존 방법

아래는 **안내용 명령이며 이 작업에서 실행한 백업이 아니다**. 저장소 밖의 새 개인 폴더에 저장하고 접근을 제한한다. 원본을 수정하지 않고, 생성된 백업도 외부에 게시하지 않는다. 아래 명령은 현재 로컬 refs의 커밋과 트리를 보존하며 `.git`의 모든 데이터나 작업 파일을 전부 백업하지는 않는다.

```sh
cd /Users/aodjo/Documents/sunrin_jaryogujo
evidence_dir=$(mktemp -d /Users/aodjo/Documents/silent-atoll-evidence.XXXXXX)
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$evidence_dir/captured-at-utc.txt"
git rev-parse HEAD 'HEAD^{tree}' > "$evidence_dir/head-and-tree.txt"
git status --porcelain=v1 --untracked-files=all > "$evidence_dir/status.txt"
git remote -v > "$evidence_dir/remotes.txt"
git show-ref > "$evidence_dir/refs.txt"
git bundle create "$evidence_dir/repository.bundle" --all
git bundle verify "$evidence_dir/repository.bundle"
git log --all --reverse --topo-order --format=fuller --stat --no-color > "$evidence_dir/history.txt"
git log --all --format=fuller --no-ext-diff --no-textconv --patch --binary --no-color > "$evidence_dir/history-with-patches.txt"
git diff --binary --no-ext-diff --no-textconv > "$evidence_dir/worktree.patch"
git diff --cached --binary --no-ext-diff --no-textconv > "$evidence_dir/index.patch"
git ls-files --others --exclude-standard -z > "$evidence_dir/untracked-paths.nul"
shasum -a 256 "$evidence_dir/repository.bundle" "$evidence_dir/history.txt" "$evidence_dir/history-with-patches.txt" "$evidence_dir/worktree.patch" "$evidence_dir/index.patch" > "$evidence_dir/SHA256SUMS.txt"
```

- `bundle --all`은 로컬 refs에서 도달 가능한 Git 객체를 보존한다. reflog 전용 커밋, 미추적·무시 파일, LFS 실제 객체, GitHub PR·이슈·Discord 원문 등은 포함되지 않는다. 필요한 경우 원본 `.git` 폴더와 작업 파일의 별도 읽기 전용 복사본을 보관하고 각각 해시를 남긴다. 복사 도중 Git 작업이 실행되지 않도록 해 일관된 스냅샷을 확보한다.
- `git diff`에는 위 네 신규 문서 등 미추적 파일 내용이 들어가지 않는다. `untracked-paths.nul`에 나타난 필요한 파일을 실제로 별도 복사하고 해시를 기록한다. 삭제 상태도 status와 patch로 보존한다. 무시된 원본·로컬 자료가 필요하면 개별적으로 추가 보존하며 캐시·인증정보를 무분별하게 수집하거나 공유하지 않는다.
- Webhook·대화는 작성자·채널·시각·앞뒤 문맥·메시지 링크와 원본 내보내기 또는 캡처를 함께 보관한다. 팀원들의 개발 기여 인정, 코드 미사용 결정, 이용허락에 관한 주장이 있다면 그 원문도 보존한다. 화면 캡처만이 아니라 원본 자료와 대응 관계를 남긴다.
- 로컬 커밋·파일 해시는 자료가 같은지 확인하는 데 도움이 되지만 실제 작성자·창작 시점·허락 부존재를 단독으로 입증하지 않는다. 외부 시점 자료와 직접 작성 원본을 함께 보존한다.
- 통지할 때는 실제 전달일·수신자·대상 SHA·파일 목록·회신 원문을 기록한다. 증거를 수정하거나 원본을 지우지 않는다. 학교 제출본은 담당 교사와 제출 버전을 확인한다.
- 권리자가 동의하는 개인 보관본을 안전하게 유지한다. 접근 통제나 팀 저장소 운영 변경은 관계자와 합의한 범위에서 진행한다. 최초 분석·문서 작성 단계에서는 권한 변경·저장소 삭제·브랜치 삭제·기록 재작성·강제 push·외부 통지를 하지 않았다.

## 이용 중단을 구체화하기 위해 필요한 사항

1. `CODE_USAGE_NOTICE.md`를 당사자에게 실제로 전달하고 수신 사실을 남긴다. 이 저장소의 파일 작성만으로 전달이 완료되지 않는다.
2. 기준 SHA와 대상 코드 목록, 사용 중인 소스·복제본·빌드·제출본, 이용 여부를 구체적으로 확인한다. 원본 코드를 삭제하지 않고 제출용 결과물의 제외·교체 범위를 합의한다.
3. 상대방이 별도 이용 권한을 주장하면 그 근거와 범위를 확인한다. 사용자의 진술과 상반되는 권리 주장이 존재하는지는 현재 확인되지 않았다.
4. 이용 중단 시점, 과제 제외 범위, 기존 제출물 정정, 증거 보관본 처리, 앞으로의 재사용 여부를 서면으로 정한다. 기여자 이름 포함과 코드 이용 동의는 별도로 확인한다.
5. 이견이 계속되면 담당 교사에게 실제 기여 기록과 제출물 구분을 설명하고, 권리 귀속·기존 합의 해석이 쟁점이면 관련 자료를 갖추어 법률 검토를 받는다. 고지 자체가 복제본의 기술적 사용을 막거나 분쟁을 확정적으로 해결하지는 않는다.
