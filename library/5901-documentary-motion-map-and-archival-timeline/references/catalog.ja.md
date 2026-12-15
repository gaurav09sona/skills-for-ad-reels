---
summary: "QGIS・MapLibre・BlenderGIS・Remotionによるドキュメンタリー用モーションマップとアーカイブ年表制作において、CRSと投影歪みの開示（高緯度でのWeb Mercator面積比較防止）、未検証フォルダと分離されたfact_checkedベクタゲート、日付・座標境界チェック、出典・撮影日テロップを徹底します。"
use-when: "北緯60度付近の係争地をEPSG:3857のまま等面積主張で描画したり、未精査のSNS由来GeoJSONを本番レイヤーへ直結し、GPX平滑化や出典・撮影日テロップが欠落しているときに使います。"
not-for: "汎用GISポリゴンのトポロジ修復（gis-geometry-repair-and-validate）には向きません。"
sample-prompts:
  - "北緯60度付近の国境変化と移動ヒートマップをEPSG:3857で描画し、fact_checked未確認のSNS GeoJSONをRemotionへ直接渡している構成を監査してください。"
  - "raw_unverifiedと本番レイヤーの分離、QGISでのGPX平滑化、出典・撮影日ローワーサード必須化を組み込んでください。"
---

# Documentary Motion Map and Archival Timeline (JA catalog metadata)
