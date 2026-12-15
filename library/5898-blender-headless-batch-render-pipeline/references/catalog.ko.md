---
summary: "헤드리스 Blender Python(blender -b --python) 배치 렌더 파이프라인의 버전 고정, --factory-startup 격리, Cycles/EEVEE GPU 장치 선택, AgX/ACES 색관리 잠금, OpenEXR 대 PNG/MP4 인코딩, 누락 프레임 검증을 감사합니다."
use-when: "렌더 팜 CLI 스크립트가 버전 미고정이나 --factory-startup 누락, 잘못된 8비트 PNG 중간 출력, exit 0 이후 프레임 공백 검사를 건너뛸 때 사용하세요."
not-for: "대화형 3D 모델링/스컬핑이나 실제 렌더 로그·프레임 출력 없이 렌더 성공을 단정하는 작업에는 맞지 않습니다."
sample-prompts:
  - "--factory-startup과 버전 고정 없이 8비트 PNG를 뽑고 exit 0만 믿고 프레임 누락 검사를 안 하는 Blender 헤드리스 스크립트를 감사해 줘"
  - "선형 OpenEXR 출력 후 AgX MP4로 인코딩하는 Cycles GPU 배치 파이프라인의 색관리 잠금과 종료 코드 처리를 점검해 줘"
---

# Blender Headless Batch Render Pipeline (KO catalog metadata)
