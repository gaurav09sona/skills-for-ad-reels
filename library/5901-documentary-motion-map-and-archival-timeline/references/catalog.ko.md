---
summary: "QGIS·MapLibre·BlenderGIS·Remotion 기반 다큐멘터리 모션 지도와 아카이브 타임라인 제작 시 CRS·투영 왜곡 고지(고위도 Web Mercator 면적 비교 금지), 미검증 정보 폴더와 분리된 fact_checked 벡터 레이어 게이트, 아카이브 날짜·좌표 경계 교차 검증 및 화면 하단 출처·촬영일 표기를 강제합니다."
use-when: "북위 60도 부근 분쟁 지역 면적 비교를 EPSG:3857 웹 메르카토르로 렌더링하거나, 검증 전 소셜미디어 GeoJSON을 그대로 묶고 노이즈 GPX 스무딩과 하단 출처·날짜 자막을 누락한 파이프라인을 점검할 때 사용합니다."
not-for: "일반 GIS 폴리곤 위상 오류 수정(gis-geometry-repair-and-validate)에는 맞지 않습니다."
sample-prompts:
  - "북위 60도 분쟁 국경과 부대 이동 히트맵을 EPSG:3857 타일 위에 올리고 미검증 소셜 GeoJSON을 Remotion에 직결한 다큐 파이프라인을 감사해 주세요."
  - "fact_checked 레이어 게이트, QGIS GPX 스무딩, 출처·위성 촬영일 하단 자막 필수 검증 규칙을 구성해 주세요."
---

# Documentary Motion Map and Archival Timeline (KO catalog metadata)
