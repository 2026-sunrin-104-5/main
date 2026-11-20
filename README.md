# SILENT ATOLL — Unity

3D 여객기 안에서 직접 물자를 수집하고 낙하산으로 탈출한 뒤, 섬에서 배급·탐사·사건 선택으로 생존하는 게임입니다. 기본 화면은 **1920×1080**입니다.

## 실행

Unity Hub에서 이 저장소의 **`Unity/` 폴더**를 추가하고 **Unity 6.3 LTS `6000.3.19f1`**로 여세요. `Assets/Scenes/SilentAtoll.unity`를 열고 Play를 누릅니다. C# 런타임이 모든 진행을 처리하므로 Python 서버나 별도 프로세스는 필요하지 않습니다.

macOS 빌드는 `Unity/Builds/macOS/Silent Atoll.app`에 생성됩니다. 빌드 파일은 Git에서 제외합니다.

## 조작과 흐름

- **시작 메뉴:** 제공된 섬 일러스트의 NEW GAME / CONTINUE / SETTINGS / QUIT 표지판을 직접 클릭합니다. 표지판 모양에 맞춰 마우스 호버 시 새로 생성한 황금빛 나무판 이미지로 바뀝니다. NEW GAME은 새로 생성한 굵고 또렷한 레터링을 표지판 가운데에 배치합니다. 기본 상태와 호버 상태 모두 같은 글자 이미지와 좌표를 사용하며 색상만 바뀝니다. 나머지 글씨는 기본 메뉴의 비트맵에서 추출해 같은 좌표·크기로 합성합니다. 나무판 무늬의 변형과 글씨 좌표를 독립시킵니다. CONTINUE는 정상적으로 읽을 수 있는 진행 중 저장이 있을 때만 활성화됩니다. 원본 PNG는 그대로 보존하고 전용 출력 셰이더로 중복 감마 보정을 피합니다. SETTINGS에서 전체 음량·전체 화면을 변경하면 다음 실행에도 유지됩니다. 기존 저장을 교체하는 새 게임에는 확인창이 표시됩니다.

- **시작:** 영어 음성과 한국어 자막으로 시작하는 비행 → 엔진 고장과 연기 → 기내 전환·산소마스크 낙하 → 1인칭 물자 수집 → 문 밖 자유낙하 → 낙하산 전개·활공 → 착륙 암전 → 야영지. 22초 오프닝은 자동으로 이어지며 Enter로 건너뛸 수 있습니다. 수집 중에도 연기·내려온 마스크·비상 조명과 불규칙한 기체 진동·기울어짐이 이어집니다. 흔들림은 시선에 적용하며 물자와 좌석의 충돌 좌표는 유지합니다.
- **기내 수집:** 마우스로 둘러보고 WASD / 방향키로 이동합니다. 중앙 점으로 물자를 바라본 뒤 **E / Space / 좌클릭**으로 해당 물자 **1개**를 줍습니다. 통조림 6개·생수 6병·구급함·손전등·라디오·금속 부품 3개를 좌석, 갤리 선반, 위 수납함에 배치했습니다. 조준한 물자는 강조되며, 수납함 속 물자는 문을 열어야 수집할 수 있습니다. 벽과 좌석을 통과할 수 없습니다.
- **위 수납함:** 수납함 문을 바라보고 **E**로 열고 닫습니다. 24개 문의 열림 상태와 각 물자의 수집 여부가 개별 저장됩니다.
- **수집 화면:** 큰 조작 안내·제목·수집 알림 바 없이 작은 시간·가방 표시와 조준 대상의 짧은 문구만 표시합니다.
- **가방:** 한 번에 8개까지 담습니다. **Tab / I**로 가방을 확인합니다. 기내 뒤쪽 노란 보관함을 조준한 뒤 **E / 좌클릭**으로 반입하면 다시 물자를 주울 수 있습니다.
- **탈출:** **60초 안에** 기내 뒤쪽 왼편의 **EXIT 비상문**으로 나가야 합니다. 문 가까이에서 **F / E / 좌클릭**으로 문을 열고, WASD로 실제 문 밖으로 이동하면 자유낙하로 이어집니다. 문을 열기만 하거나 통로·꼬리에 머물면 탈출로 인정하지 않습니다. 60초가 지나면 추락해 사망하며 자동 탈출하지 않습니다. 직접 수집·반입한 물자만 섬으로 이어집니다.
- **자유낙하 / 낙하산:** 문을 나서면 캐릭터를 따라가는 3인칭 시점에서 섬을 향해 자유낙하합니다. **W / S**로 전진·제동, **A / D**로 선회, **마우스**로 시점과 진행 방향, **Space**로 낙하산을 펼칩니다. **왼쪽 Shift**를 누르면 몸을 모아 급강하하고, 낙하산 아래에서는 빠르게 전진하며 고도를 낮춥니다. 낮은 고도에서는 자동 전개합니다. 팔·다리를 벌리는 낙하 자세와 몸을 모으는 급강하 자세가 이어집니다. 전개 시 줄이 먼저 펴진 뒤 9개 셀에 공기가 차며 감속하고, 캐릭터가 당겨졌다가 매달립니다. 선회 시 캐노피가 기울고 몸과 카메라가 관성을 두고 따라옵니다. 올리브색 립스톱 천, 부푼 단면·열린 흡입구·보강 봉제선과 실제 손·어깨에 연결된 줄을 표시합니다. 고도·속도와 처음 잠깐의 작은 조작 안내만 표시합니다. 지면에 닿으면 암전되고, 짧은 착지음·2.6초의 검은 화면 후 첫날 야영지가 1.15초에 걸쳐 나타납니다. 착륙 지점을 맞추는 조건이나 착륙 진행 버튼은 없습니다.
- **야영지:** 배급·치료, 하루 한 번의 생존자별 탐사, 사건 선택, 운반량에 따른 물자 회수, 일지·이벤트 큐 확인을 할 수 있습니다. 허기와 갈증은 낮을수록 좋습니다. 14일째 아침까지 한 명 이상 살아남으면 구조됩니다.
- **바다:** 큰 너울과 이동하는 잔물결, 시선에 따른 하늘 반사와 햇빛 반짝임을 표시합니다. 해안 수심에 따라 물색이 바뀌고 움직이는 흰 포말이 생깁니다. 비행 중·낙하·야영지·지도에서 같은 바다를 사용합니다. 비행 중에는 고도에서도 읽히는 큰 너울·불규칙한 흰 파도·바람과 구름에 따른 넓은 명암 변화를 더하고, 수면이 기체 아래로 흘러 비행 속도를 표현합니다. 서로 다른 일곱 파도의 세기와 위상을 위치마다 변형해 긴 파도 줄이 일정한 간격으로 반복되지 않게 하며, 거품은 전체 파도가 가파르게 겹치는 곳에 드물게 생깁니다. 먼 파도는 화면의 픽셀 크기에 맞춰 걸러냅니다. 야영지에서는 해안에 맞춘 낮은 파도를 사용합니다.
- **섬 지도:** 야영지의 **섬 지도 보기**로 전체 지형을 확인합니다. 돌아가기 또는 Esc로 야영지 화면에 복귀합니다.
- **저장:** 행동 직후, 비행 중에는 1초마다 자동 저장합니다. Esc는 저장 후 메인입니다. 창이 비활성화되면 수집 타이머가 멈춥니다. F11은 전체 화면 전환입니다.

저장 위치는 Unity의 `Application.persistentDataPath/unity-slot-v2.json`입니다. 실행 파일에 `-save-dir /원하는/폴더`를 전달하면 독립된 슬롯을 사용합니다. 기존 Python 세이브와는 구분됩니다. 예전 45초 기내 수집 저장은 이미 사용한 시간을 유지해 60초 규칙으로 이행합니다. 문 열림 상태와 제한시간 초과 사망도 저장됩니다. 낙하 중 위치·속도·시선·선회 방향·기울기·급강하·전개 상태도 복원하며 이전 버전의 낙하산 저장은 펼쳐진 낙하산 상태로 이행합니다.

## 모델과 데이터

현재 비행기 모델은 **1,379,332폴리곤 / 2,763,596삼각형**이며 모든 형상 변형이 적용된 수치입니다. 둥근 기수·개별 조종석 창틀, 좌석 곡면·봉제선·포켓, 곡면 수납함 문·경첩, 독서등·송풍구, 창문 프레임과 갤리 장비가 포함됩니다. 창문 중심은 바닥 기준 1.29m(모델 높이 1.85m)로 앉은 눈높이에 맞췄으며, 엔진 지지대는 날개 아랫면에 맞춘 닫힌 입체 메시입니다. 양쪽 날개 면 방향을 바깥으로 정리하고 표면에서 뜨던 선을 제거했습니다. 객실 창문 42개는 출입문 구간을 피해 배치합니다. 꼬리 외피의 양 끝은 닫힌 메시이며, 기내 끝은 충돌 가능한 원형 압력 격벽으로 막았습니다. 왼쪽 뒤 비상문은 실제 동체 개구부와 움직이는 문·손잡이·문턱으로 구성됩니다.

- `SourceArt/Aircraft/SilentAtollPassenger.blend`: 직접 만든 비행기 원본. 곡면 동체, 날개 단면, 팬 블레이드, 108석 기내, 경첩 수납함을 개별 편집할 수 있습니다. 최종 적용 메시의 폴리곤·삼각형 수는 `SourceArt/Aircraft/GeometryReport.json`에 기록되며, 빌드 시 실제 폴리곤이 90만 개를 초과하는지와 Unity에 전부 들어왔는지 검증합니다.
- `assets/island/ISLAND3.blend`: 사용자가 제공한 Tropical Island 원본(nathanferguson, CC BY 3.0). 지형·UV·텍스처와 식생 메시를 사용합니다. `tools/import_island.py`를 Blender에서 실행하면 `Unity/Assets/Art/Island/`의 FBX와 재질용 텍스처를 갱신합니다. 레거시 식생 파티클은 간소화한 메시로 재배치하며, 착륙·야영지는 실제 지형 충돌로 찾은 평탄한 해안에 놓입니다.
- `Unity/Assets/Resources/Data/cabin_supplies.json`: 개별 물자 18개의 안정적인 저장 키, 위치·회전·받침 표면·수납함 연결을 정의합니다. 기존 수량 기반 저장도 읽어 개별 수집 기록으로 이행합니다.
- `Unity/Assets/Art/Supplies/CabinSupplies.fbx`: 라벨·뚜껑·캡·손잡이가 포함된 실제 크기의 수집 모델 6종. `tools/build_cabin_supplies.py`로 다시 생성합니다. 편집 씬에서도 기내 배치를 확인할 수 있습니다.
- `Unity/Assets/Art/SilentAtollPassenger.fbx`: Unity용 비행기 모델.
- `SourceArt/Characters/DescentSurvivor.blend`: 기존 CC0 생존자에서 자유낙하·급강하·낙하산 자세와 줄 연결점을 만든 원본. `tools/build_descent_survivor.py`로 FBX와 블렌드 셰이프를 생성합니다.
- `SourceArt/Characters/`: 인체 베이스·의복과 수정된 캐릭터 원본. 외부 CC0 자산의 출처와 라이선스는 `THIRD_PARTY_ASSETS.md`에 기록합니다.
- `data/*.jsonc`: 기존 생존 데이터의 원본. `.venv/bin/python tools/export_unity_content.py`로 검증 후 Unity 리소스를 갱신합니다.
- `Unity/Assets/Scripts/Runtime/`: C# 세션·저장·이벤트·3D 입력과 화면.
- `Unity/Assets/Scripts/Editor/ProjectBuilder.cs`: 씬 생성, 엔진 검증, macOS 빌드.

이벤트의 `change_item` 양수/음수는 획득/손실입니다. `schedule_event`의 `after_days`로 N일 뒤 사건을 예약합니다. 예약은 발생일과 같은 날의 등록 순서로 실행되며 저장 후에도 유지됩니다. 실패한 행동은 물자·예약·난수 상태를 함께 되돌립니다.

## 빌드와 검증

Unity 메뉴 **Silent Atoll → Build verified macOS player**로 빌드하거나 다음 명령을 사용합니다.

```sh
/Applications/Unity/Hub/Editor/6000.3.19f1/Unity.app/Contents/MacOS/Unity \
  -batchmode -nographics -projectPath "$PWD/Unity" \
  -executeMethod ProjectBuilder.Build -buildTarget StandaloneOSX -quit \
  -logFile /tmp/silent-atoll-unity-build.log
```

빌드 전에 수집 용량·반입·실패 롤백·저장 복원·물자 획득/손실·N일 뒤 사건·탐사 제한·성공/실패 엔딩을 검증합니다. 실행 빌드에도 실제 충돌 이동과 카메라 조준을 사용하는 검증 모드가 있습니다.

```sh
"Unity/Builds/macOS/Silent Atoll.app/Contents/MacOS/Silent Atoll" \
  -qa-playthrough -qa-dir /tmp/atoll-qa -save-dir /tmp/atoll-qa-save \
  -logFile /tmp/atoll-player.log
```

이 모드는 기내 이동, 수납함 열기·닫기·저장, 물자 조준 수집, 보관함 반입, 비상구 탈출, 착륙을 실제 실행하고 스크린샷과 `playthrough.json`을 남깁니다.

기존 Pygame 프로토타입은 보존되어 있습니다. 실행과 이전 데이터 구조는 [PYTHON_PROTOTYPE.md](PYTHON_PROTOTYPE.md)를 참고하세요.

오프닝 연출은 `OpeningSequence.cs`의 같은 시간축으로 카메라·일반 내레이션·기내 방송·무음 속마음 자막·엔진 연기·산소마스크 108개를 동기화합니다. 중간 저장과 이어하기에도 진행 시간을 복원합니다. 대사는 `data/opening_dialogue.json`에서 `narration`, `cabin_announcement`, `thought`로 나눕니다. 영어 일반 내레이션(Andrew Neural)과 스피커 음색의 영어 기내 방송(Ava Neural)은 별도 음성·재생 채널을 사용합니다. 음성용 영어 `text`와 한국어 `subtitle`을 분리하며, 속마음은 음성 없이 한국어 괄호 자막으로만 표시합니다. 영어 음성 WAV는 포함되어 있으며 FFmpeg를 설치한 환경에서 `uv run --with edge-tts==7.3.1 tools/build_opening_audio.py`로 재생성합니다. 생성 시에만 네트워크를 사용하며 게임 실행에는 네트워크가 필요 없습니다.

```sh
"Unity/Builds/macOS/Silent Atoll.app/Contents/MacOS/Silent Atoll" \
  -qa-opening -qa-dir /tmp/atoll-opening-qa -save-dir /tmp/atoll-opening-save \
  -logFile /tmp/atoll-opening-player.log
```

이 검증은 정상 비행, 음성 재생, 엔진 연기, 마스크 낙하, 자동 수집 전환 및 연출 중 저장 복원을 확인합니다.

비상문·시간 초과 검증은 `-qa-escape -qa-dir /tmp/atoll-escape-qa -save-dir /tmp/atoll-escape-save`로 실행합니다. 뒤쪽 격벽과 닫힌 문 충돌, 열린 문 통과, 60초 초과 사망·저장 복원을 검사하며 `escape-rules.json`과 실제 화면을 남깁니다.

낙하·난기류 검증은 `-qa-flight -qa-dir /tmp/atoll-flight-qa -save-dir /tmp/atoll-flight-save`로 실행합니다. 실제 문 탈출 후 자유낙하·급강하 자세, 조향, 수동 전개, 9개 셀과 줄 연결, 기울어진 선회, 공중 저장·이어하기, 착륙 암전·야영지 전환과 수집 중 카메라 진동을 검사하며 `flight.json`과 프레임을 남깁니다. 빌드 시 자동 저고도 전개, 제동·급강하 속도 차이, 선회 관성과 이전 낙하 저장 이행도 검사합니다.

최근 낙하산 모델·전개·선회 화면: [실제 플레이 영상](Verification/Unity/parachute-overhaul.mp4), [기울어진 선회](Verification/Unity/canopy-banked-turn.png), [흡입구와 줄 연결](Verification/Unity/canopy-inlets.png).

일러스트 메뉴 검증은 `-qa-menu -qa-dir /tmp/atoll-menu-qa -save-dir /tmp/atoll-menu-save`로 실행합니다. 빈 슬롯·손상된 슬롯·종료된 기록의 Continue 비활성화, 정상 저장 복원, 네 표지판 호버·다양한 화면 비율의 클릭 좌표, 설정과 새 게임 교체 확인창을 검사합니다. `-save-dir`는 실제 저장을 보호하기 위해 필수입니다.
