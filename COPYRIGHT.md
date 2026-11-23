# 저작권자 및 적용 범위

Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.

- 저작권 표시 명의: Junsung Lee / 이준성 (GitHub: `aodjo`)
- 정책: Proprietary / All Rights Reserved
- 작성일: 2026-11-23 (Asia/Seoul)
- 기준 저장소: `https://github.com/2026-sunrin-104-5/main`
- 기준 브랜치: `feat/unity-mvp`
- 기준 커밋: `50ab4939aac09aa4997ffcf9b86d17c120e06c02`
- 기준 Git tree: `eaacc0821a5371ce76ebe628c25fbee5fb448888`

## 작성자 진술과 확인된 기록

사용자는 2026-11-23에 이미지 일부를 제외한 코드를 본인이 혼자 자체 제작하였다고 진술하고, 이미지 제외 모든 직접 작성 코드에 독점 라이선스 표시를 요청했다. 또한 해당 코드의 이용을 허락한 사실이 없고 현재도 허락하지 않는다고 밝혔다. 이 문서와 이용 중단 요청은 그 진술을 반영한다.

Git에서는 아래 소스 77개(C# 20개, Python 51개, 셰이더 6개)의 도입·변경 이력이 모두 `aodjo <jjoons2010@gmail.com>` 명의로 확인된다. 이는 기록상 기여 확인이며, 실제 창작성·권리 양도·공동저작 여부·묵시적 이용허락 등 법적 사실을 확정하는 절차를 대신하지 않는다. Git 외부의 공동 편집, 원본 반입, 과거 대화·학교 규정·계약은 확인하지 못했다. 기존 이용허락이 있었다고 전제하지 않는다.

## 독점 고지의 적용 원칙

아래 특정된 직접 작성 소스의 보호 가능한 표현 중 Junsung Lee가 독립적으로 창작하고 저작권을 보유하는 부분에 `LICENSE`를 적용한다. 이번 변경은 해당 소스에 저작권 주석을 추가하며 실행 로직은 변경하지 않는다. 표는 헤더 추가 전 기준 커밋의 파일을 특정한다. SHA-256은 당시 파일 내용의 해시이며 현재 파일의 해시가 아니다.

학업·수행평가 목적도 포괄적으로 허락하지 않는다. 다른 사람이 이용 권한을 주장하면 구체적인 근거와 범위를 확인해야 한다. 법령상 예외를 존중한다는 문구는 이용 동의가 아니며, 고지로 이미 유효하게 성립한 별도 권리를 일방적으로 없앨 수 있다고 단정하지 않는다.

## 적용 대상 소스 목록

이 목록은 특정 버전의 소스 범위를 식별하기 위한 것이다. 향후 이 디렉터리에 들어오는 외부 코드에 자동으로 독점 고지를 적용하지 않는다. 단순한 초기화 파일·예외 선언·경로 상수 등은 별도의 저작물성이 인정되는 범위에서만 보호를 주장한다.

| 소스 경로 | 기준 버전 SHA-256 |
| --- | --- |
| `Unity/Assets/Resources/CabinAO.shader` | `9645b21c89743c04625cbe735a5582df5773fe9b1a7a00b9b9dfb8900e0bf60a` |
| `Unity/Assets/Resources/EngineSmoke.shader` | `c53eb9251e4c5703fee5b0d3f3948425b0548ddf6607afcfad6236b827cbb5ef` |
| `Unity/Assets/Resources/Menu/AlignedHoverBlit.shader` | `c618a4dac12f7e56db03ecacf35379043b076a7c767445db7af319d0c8d0cfb3` |
| `Unity/Assets/Resources/Menu/HoverBlit.shader` | `cacfc86f80b77c93aca8aaa0afea7efdcb46f48150205b6d163f7b31aa61b74d` |
| `Unity/Assets/Resources/Menu/TitleBlit.shader` | `c43201480324e1d1c924bd880f4a951ca8240961155acaf45ea71031dc3fc8a7` |
| `Unity/Assets/Resources/OceanWater.shader` | `6f677afe2a95aeb37a39746e6d2a011b304c5e58fbc67838ce1306ff5b259c92` |
| `Unity/Assets/Scripts/Editor/ProjectBuilder.cs` | `ba57a8706bf4927ec0031eec71d7b51b1fb5fd6417114a48d4a53ea8ac607136` |
| `Unity/Assets/Scripts/Runtime/AtollGame.cs` | `5a665eed40c8775e7a0262a6e98bf9b28c400de5c609257483fd1ab2937b4f29` |
| `Unity/Assets/Scripts/Runtime/CabinExit.cs` | `0f3107d9850bfbebb0dc55ece1d2a864beb3887943d864c90f47560421eed3f2` |
| `Unity/Assets/Scripts/Runtime/CabinLighting.cs` | `5b2768c178998002799f225c539e56e316634684ba27574d02e752311edc1ba8` |
| `Unity/Assets/Scripts/Runtime/CabinSupply.cs` | `1b2f4e49a42c977d806ceda0592d75ad2dbfcb7a16d0a8c35a6da5cd839a90d5` |
| `Unity/Assets/Scripts/Runtime/CabinTurbulence.cs` | `afe0b5bba9e17b0837624e0e83b10d647f695c613082a4ceffc65fb70410e269` |
| `Unity/Assets/Scripts/Runtime/Collectible.cs` | `e9b61b763dfbed4ec26abd53bbcd6996169413c1f1ece8bdb1cfc91322387dee` |
| `Unity/Assets/Scripts/Runtime/DescentFlight.cs` | `0d359ccfbc5488a805d2ca1b413dc1e1bc91318aaa54ef767f9f1fe0a2cd10ab` |
| `Unity/Assets/Scripts/Runtime/DescentPresentation.cs` | `dec96bbc79a21c996a4066a02a55267b96de03efbe0f38f8aa1ad47219e09bb4` |
| `Unity/Assets/Scripts/Runtime/IllustratedMenu.cs` | `9a12a2b8b2defc2b8ad5f2fe756329f1c0b7b1bfd657f9c46236f6edf0ad1d73` |
| `Unity/Assets/Scripts/Runtime/LandingCut.cs` | `9d75f8cf209fb681a672e53fea052a65c45eca59632f4ee7bc1e8810aa6abd41` |
| `Unity/Assets/Scripts/Runtime/MenuLettering.cs` | `b9d7dcdf671d252da11f968c44b99e0e8a0ff921018c2e19e08272869a4dec28` |
| `Unity/Assets/Scripts/Runtime/OceanSurface.cs` | `684b5b95e03f4ff483692d8e6055ff2a750ce42610871b3f175f95aaf813c7d4` |
| `Unity/Assets/Scripts/Runtime/OpeningDialogue.cs` | `8d5a60ec00395ee6ff8f3e693f062f53455ed8c5ee6ae52ad414b7ddbbecf8c3` |
| `Unity/Assets/Scripts/Runtime/OpeningSequence.cs` | `48db2f946e5fcda40d4445dc5ce3b22f6491c178a54003ef0d7aae5fe28072fd` |
| `Unity/Assets/Scripts/Runtime/OverheadBin.cs` | `9f8ca912c05d0a1c2ad6893f24063f62be2a0bcebb4173997f3883e8926edc7e` |
| `Unity/Assets/Scripts/Runtime/OxygenMaskRig.cs` | `a222943bfddb7000aa2cfd6191edc272f654ee3ded8e80389b880c664b4e063b` |
| `Unity/Assets/Scripts/Runtime/RamAirCanopy.cs` | `519da3e5e760bc3f21a6117eebca09e6ff3823b7e70957c2247d7f91ceaf95a6` |
| `Unity/Assets/Scripts/Runtime/SurvivalSession.cs` | `d1f7fb6761cea95769a2a6b4d553b3ec45cf5fe21399aefb0c129e8721b57fc7` |
| `Unity/Assets/Scripts/Runtime/WorldFactory.cs` | `24925c95e405c961e3506fb5a820ccaabf81f29367489c74ff8fd21760474bf2` |
| `main.py` | `7692a400c2f42301a5129cde1d3406cf176c08082b4502563063436252372d75` |
| `silent_atoll/__init__.py` | `f99ebdd2f94995662d1f2527446b0d2533990c238a66a4f6c65da72fafab70fc` |
| `silent_atoll/engine/__init__.py` | `ed275704cbb7c6e8a3affd8843803ef5213f14980dce7dc0654d784d68f8c219` |
| `silent_atoll/engine/abilities.py` | `5af590527bcc75538f2182369387d24a9419eb91ae2165a63254931020538f93` |
| `silent_atoll/engine/exploration.py` | `6814493daeb053b8561f7844a97030af09d1201162406b6cff03e9d2fc7cbcbc` |
| `silent_atoll/engine/game.py` | `80971eb37ae5fb8198e343d681f73c16d91b9e379ae05be7fa08c3f071a07267` |
| `silent_atoll/engine/prologue.py` | `1f7d25df770b16d203f7144b9748eb8e3b5671b1ca489664d8c5b32ba7a88543` |
| `silent_atoll/engine/rules.py` | `3a18a54d2a2e9dac26656a6178afaf1d005223289d6f0120a36c57ed4a963852` |
| `silent_atoll/engine/state.py` | `fd36a674a36688efbf68deef392b19fcc01795088ae61cb66f64d1e435114bdb` |
| `silent_atoll/errors.py` | `038d9295833f78046914f4bb798508e574cb819a3464dabed5afab2d66bfc87d` |
| `silent_atoll/storage/__init__.py` | `0d1017acf25256d6c88ac9fc635572639f9ad021554fc2bbde3e41107a8e2c47` |
| `silent_atoll/storage/content.py` | `1f7e3d933a9347df12962c109616075e910072b32ff398ce350270ec4c0efb36` |
| `silent_atoll/storage/json_io.py` | `576dee52062c7d1d6bdb9bd2fbbd432090950dd46adef42e3f990af411743a6e` |
| `silent_atoll/storage/paths.py` | `b4ffbfe4642cd3ec1965403cffbfe7776e2642af148a707c703367e66314be62` |
| `silent_atoll/storage/saves.py` | `3155314232eec6a6c5b7850d2ef766b44a0dcc38751c992a3176f6466047898e` |
| `silent_atoll/ui/__init__.py` | `944db150d60590dab5140b1adb4ae3be49c4b0badc77ee36bb2fbdb9d2b90e78` |
| `silent_atoll/ui/app.py` | `58609e33352c259f6e704a47e746543bfbe82796648ea56651ad3ebc5e8b7a4a` |
| `silent_atoll/ui/audio.py` | `cb15a5d12ca61c5ef385fdabfedea827107974eb50901295a5a5d77cae7317b3` |
| `silent_atoll/ui/drawing.py` | `53c51f526232e490e11327ff50008a67d71da08bb61df558007d73f52237d22f` |
| `silent_atoll/ui/gameplay.py` | `715905ec4d161621a2c33a5ba4091d8bb25ccc63527e39f6b68f9b5c2f55073d` |
| `silent_atoll/ui/menu_assets.py` | `c9e26eb326ae8601bc35dcb1ec86bde726395fc1bb9e489b4b6a7051fa22ccb3` |
| `silent_atoll/ui/prologue.py` | `5835feb407413d7f8ceaef50529dbbf24a0ca543e230d84f059eaf63426802de` |
| `tests/__init__.py` | `a3d585aab9e793b613abee2605075c578cfd58353e05a8cb4f91a3b4ecb6fad8` |
| `tests/engine/__init__.py` | `e6726bc45d12dbf00d60aa485c04ad6ff6803c41768aecc5771e680220f0ed77` |
| `tests/engine/test_abilities.py` | `d41e95474e2713c6a86ae5d7d4ce86324d3f741a5bcd3300efec55cc115ddc73` |
| `tests/engine/test_campaign.py` | `65fb8a76c1cc8fef4f3300dce657bd883123cbd11c48f52242b5e43fe64a79e2` |
| `tests/engine/test_engine.py` | `a618b619151d3604442495d4378178f0e6f0d81b276ff0085b18017cd8c78aa9` |
| `tests/engine/test_exploration.py` | `3d297392752932c96ed8a521848fa583eebd64c2a180ed095c41755bd82700ea` |
| `tests/engine/test_prologue.py` | `42a6a30087cafbbdc89ed25d7a553395ce4f0e3ffeba902fc57f9ee98602e2a1` |
| `tests/engine/test_state.py` | `ce68ffd9aaf4b1af07651f8dff2122e8f2290dd7ba4e96e104b52c53186ffd85` |
| `tests/storage/__init__.py` | `4363f2d2f3205840481fbb89e896bbfc6bebfeea27ecfa766c2506fd6f8d2e20` |
| `tests/storage/test_storage.py` | `e383ef014b6d819c52e13557e1df5f6f510bead1d063591ce7b4103cefec49c3` |
| `tests/ui/__init__.py` | `82e5ba139d4b17e34d590c8ef724a41a0b12b80b204dfa314c58eb55ac2c5baa` |
| `tests/ui/test_gameplay.py` | `ff6c1880063fee8492d85f0300dcd81bb6760d36239bff0635c986701ee0cc5c` |
| `tests/ui/test_menu.py` | `0aca05bae0832559d12d699b150870350f5c8daf5de3b37e464ca0a834347a39` |
| `tests/ui/test_prologue.py` | `2af39db6e46c454c042efe718fd3d711ecc9614cc9839401d378e73b4ec46406` |
| `tools/aircraft_bins.py` | `34d21dc549f0d081d6aed2c8b8d80a5e428c54d52adc0085cb6195f3444e0038` |
| `tools/aircraft_engines.py` | `6f2ccb336f29f6e6a51812decd9eda69dc138798262fddb2ef0ee68e2770dc2f` |
| `tools/aircraft_nose.py` | `f42444c411da0e9d88b757658c96a8d1ec45cdf03384bc122d5f76f1c324bb63` |
| `tools/aircraft_tail.py` | `efe9b0fe943a31e17c6579c40ccc0269701b332db5e8a30cbcbd7e2793f4b91f` |
| `tools/aircraft_windows.py` | `430cd3c72db108a0549d2dc73e018d473d8eb8e5320bfb03de75f328621d096a` |
| `tools/build_aircraft.py` | `e2000a4cae863fcf255806c21494c2dc121b23460ab1164739ddfb8949720ead` |
| `tools/build_cabin_supplies.py` | `435e3cb90da3122c427c293a1c57310d6797aec0a14fd0c6c2c86f7bf5918c01` |
| `tools/build_descent_survivor.py` | `c93a981c101526fea0ec66e8c084dde4d2ba3b63bb13a1e28957708d7a4ecaa0` |
| `tools/build_opening_audio.py` | `5ee631739ce1c1bee6b561519e7477498cfd9240de5476d0c860f3b009a3faf0` |
| `tools/build_survivor.py` | `90c843531dfae92510a6263c820602a0cf4128ff29f109149dfba8e345c249d5` |
| `tools/create_cabin_textures.py` | `b6ca4d96fa95a291747ffdb461905134fbb2ee844558cbb1c2f4c7786426ba12` |
| `tools/detail_aircraft.py` | `7d35bd9bbafb8d6e0e314baa657beb2b57f1b8dc0a0c8f591cdbf745e97c1460` |
| `tools/export_unity_content.py` | `cf5fc31ea100323ecfd2aeaaffec0719cb3dac73ecdea925f4347e47581d5fdc` |
| `tools/import_island.py` | `eb5dc316fd5488c5ed47ccb98c029aed3eadca95b66b1bdb36f862a7518d1d57` |
| `tools/render_aircraft.py` | `c13022c59de7081086644c2c78fbeb8b048bfc4734f99e4dcd53343d43ceba80` |

## 적용 제외 대상

| 대상 | 처리 및 확인 사항 |
| --- | --- |
| 이미지 전체: `assets/`의 PNG/JPG, `Unity/Assets/Resources/Menu/`의 PNG, 텍스처, `Verification/` 스크린샷 등 | 이번 코드 독점 고지에서 전부 제외한다. 이미지의 제공·생성·가공 여부만으로 독점 소유를 주장하지 않는다. |
| `assets/island/` 및 `Unity/Assets/Art/Island/`의 Tropical Island 원본·변환 모델·텍스처 | nathanferguson, CC BY 3.0 표시를 유지한다. 도구 `tools/import_island.py`의 자체 작성 코드와 입력·출력 자산의 권리를 구분한다. |
| `SourceArt/Characters/MakeHuman/` 및 여기서 파생한 캐릭터 모델 | 보관된 고지는 그래픽 자산 CC0와 MakeHuman 프로그램 코드 AGPL을 구분한다. 자체 작성 변환 스크립트는 위 소스 목록에 포함하지만 외부 자산에는 이 독점 고지를 적용하지 않는다. |
| `Unity/Assets/Resources/Fonts/` | 보관된 Noto Sans KR의 SIL OFL 1.1 고지와 조건을 유지한다. |
| `Unity/Assets/Resources/Environment/CloudySky.hdr` | 기존 기록상 Poly Haven CC0 자산으로, 독점 고지 대상에서 제외한다. |
| 오프닝 WAV, 영상, Blender/FBX/OBJ 모델과 기타 비코드 자산 | 이번 소스코드 고지로 단독 저작권을 주장하지 않는다. 음성 서비스 이용 조건 및 파생 자산의 원출처는 별도 확인 대상이다. |
| `data/*.jsonc`, `data/opening_dialogue.json`, Unity 리소스 데이터·씬·재질·메타데이터·설정, 기획·문서 | 이번 소스코드 적용 목록에 포함하지 않는다. 코드 작성 기록과 기획·서사·데이터 원문의 권리는 구분한다. |
| `.gitignore` | 최초 도입자 `kamza-san`의 220줄과 이후 `aodjo`의 추가가 함께 남아 있다. 템플릿일 가능성도 있어 단독 소유 대상으로 취급하지 않는다. |
| Unity 엔진·패키지, Newtonsoft.Json, pygame-ce, Blender·edge-tts 등 외부 도구·라이브러리 자체 | 원래 라이선스·서비스 조건을 따른다. `.venv/`, `Unity/Library/` 등 설치·캐시 코드를 수정하거나 독점 고지로 덮어쓰지 않는다. |
| 다른 팀원의 독립 창작물 및 공동저작 부분이 확인되는 경우 | 이준성에게 권리를 일방적으로 귀속시키지 않는다. 공동저작 부분의 처리는 관계 권리자와 합의한다. |
| 아이디어·일반적인 알고리즘·규약·단순 사실·보호되지 않는 상투적 표현 | 소스에 고지가 있다는 이유로 독점권을 주장하지 않는다. 독립적으로 작성된 다른 구현에는 권리를 주장하지 않는다. |

`THIRD_PARTY_ASSETS.md` 및 보관된 외부 라이선스는 그대로 유지한다. 코드의 독점 정책과 외부 자료의 허용 조건이 만나는 경우 외부 자료 부분에는 그 원래 조건이 적용된다. 기존 파일을 독점 정책으로 덮어쓰지 않는다.

## 현재 확인된 제3자 조건과 남은 검토

- 프로젝트 루트의 기존 LICENSE·COPYRIGHT·CONTRIBUTING은 없었으며, 로컬의 모든 도달 가능한 41개 커밋 경로 이력에서도 프로젝트 전체에 대한 LICENSE 파일은 찾지 못했다. GitHub의 기본 브랜치 라이선스 인식 결과도 `null`이었다. 이는 Git 밖에서 허락이 없었다는 독립적인 입증은 아니다.
- `Unity/Packages/manifest.json`은 Unity 모듈과 `com.unity.nuget.newtonsoft-json` 3.2.2를 참조한다. 로컬 패키지의 `LICENSE.md`에는 Unity Companion License가 명시되어 있다. Newtonsoft.Json 본체와 번들 의존성의 개별 조건은 별도 보존·확인 대상이다.
- `requirements.txt`의 pygame-ce 2.5.8과 로컬 설치 METADATA에는 LGPL v2.1이 확인된다. 라이브러리 자체를 이 독점 라이선스로 재지정하지 않는다. 실제 바이너리를 배포할 때는 포함된 라이브러리와 배포 방식에 따른 의무를 별도로 확인해야 한다.
- MakeHuman `LICENSE.md`의 `LICENSE.ASSETS.md` 등 상대 링크 대상 파일은 해당 폴더에 보관되어 있지 않다. 기존 파일을 삭제하지 않고, 향후 배포 시 원출처의 전체 조건·출처 보존을 보완할 필요가 있다. 메타데이터만으로 자산별 권리 관계를 전부 검증한 것은 아니다.
- 제공받은 메뉴 이미지, 이미지 생성 결과 및 음성 서비스 결과의 권리와 이용 조건은 이번 코드 고지로 해결하거나 변경하지 않는다.
- 학교의 제출·평가 규정과 팀 내 합의·대화 원문은 조사 범위에 제공되지 않았다. 해당 자료가 제시되면 허락의 존재를 전제하지 않고 내용을 확인해야 한다.

## 법령 및 참고 자료

- [저작물 이용허락의 범위: 저작권법 제46조](https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033063223)
- [프로그램 보호 대상: 저작권법 제101조의2](https://www.law.go.kr/LSW/lsSideInfoP.do?docCls=jo&joBrNo=02&joNo=0101&lsiSeq=283335&urlMode=lsScJoRltInfoR)
- [프로그램 저작재산권 제한: 저작권법 제101조의3](https://www.law.go.kr/LSW/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1033063629)
- [현행 저작권법: 공동저작물 등 권리 관계 확인](https://www.law.go.kr/법령/저작권법)
- [GitHub의 저장소 라이선스 안내](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)

소스코드의 구체적인 표현에 관한 권리 유보와 일반적인 알고리즘의 독점을 구분해야 한다. 교육 목적이라는 사정만으로 이 문서가 허락하는 것은 아니며, 법령상 허용 여부 역시 개별 요건을 검토해야 한다. 분쟁이 생긴 경우 실제 창작 자료·대화·규정과 대상 코드의 대조를 통해 확인할 필요가 있다.
