---
summary: "렌더링된 3D 애니메이션·모션 그래픽·UI 캡처에 대해 CLI exit 0을 신뢰하지 않고 구간별 타임코드 결함 원장, 관측·원인 분리, 영향 구간 타깃 재렌더로 폐루프 자가 QA를 수행합니다."
use-when: "Blender·Remotion·ffmpeg 렌더가 exit 0으로 끝났지만 조명 튐, 카메라 클리핑, 오디오 싱크 밀림 등을 전체 재렌더 없이 체계적으로 점검·수정해야 할 때 사용하세요."
not-for: "초기 스토리보드 작성이나 대본·콘셉트를 처음부터 생성하는 작업에는 맞지 않습니다."
sample-prompts:
  - "headless ffmpeg가 exit 0을 반환했는데 00:04 조명 튐과 00:11 카메라 벽 관통, 350ms 나레이션 싱크 지연을 타임코드 결함 표와 부분 재렌더 루프로 정리해 줘"
  - "렌더링된 영상에서 프레임 스터터와 HUD 겹침, 오디오 클릭음을 관측 사실과 추정 원인으로 분리해 자가 QA 체크리스트를 만들어 줘"
---

# Audiovisual Render Self-QA Loop (KO catalog metadata)
