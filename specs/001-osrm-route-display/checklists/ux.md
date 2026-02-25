# UX Requirements Quality Checklist: OSRM リアルタイム経路探索・ルート表示

**Purpose**: UI/UX 要件の完全性・明確性・一貫性を著者セルフレビューで検証する
**Created**: 2026-02-20
**Feature**: [spec.md](../spec.md)
**Audience**: 著者セルフレビュー
**Depth**: スタンダード（20〜30項目）

---

## Requirement Completeness — UI要素の定義漏れ

- [ ] CHK001 - 情報パネル（距離・所要時間）の表示位置・サイズ・z-index 等のレイアウト要件は仕様として定義されているか？ [Completeness, Gap, Spec §FR-014]
- [ ] CHK002 - ローディングインジケーターのビジュアル要件（テキスト/スピナー、配置場所）は仕様として明記されているか？ [Completeness, Gap, Spec §FR-007]
- [ ] CHK003 - エラーパネルの表示位置・配色・テキスト形式の要件は定義されているか？ [Completeness, Gap, Spec §FR-009]
- [ ] CHK004 - ターンバイターンのステップマーカー（ポップアップ）に表示するフィールド（道路名・距離・方向）の要件は spec.md に記載されているか？ [Completeness, Spec §FR-015]
- [ ] CHK005 - 「高速道路を使わない」チェックボックスパネルのUX要件（配置・常時表示・ラベル文言）は spec.md または追加仕様として文書化されているか？ [Completeness, Gap]
- [ ] CHK006 - チェックボックス切り替え時の自動リルート中、UI がどの状態（ローディング表示など）になるかの要件は定義されているか？ [Completeness, Gap]

---

## Requirement Clarity — 曖昧な表現の定量化

- [ ] CHK007 - 「視覚的に区別できるマーカー」（FR-004）は具体的な色・形・サイズで定義されているか、それとも実装に委ねられているか？ [Clarity, Spec §FR-004]
- [ ] CHK008 - 「滑らかにスクロールされる」（US2シナリオ2）は測定可能な基準（フレームレートや遅延許容値など）で定義されているか？ [Clarity, Ambiguity, Spec §FR-012]
- [ ] CHK009 - 「わかりやすいエラーメッセージ」（FR-009）は、表示すべきメッセージ内容・エラー種別ごとの文言が定義されているか？ [Clarity, Ambiguity, Spec §FR-009]
- [ ] CHK010 - ターンバイターンの方向案内テキスト（「曲がる（左）」など）の表示形式・翻訳方針は要件として明記されているか？ [Clarity, Spec §FR-015]
- [ ] CHK011 - 情報パネルの距離表示フォーマット（単位・小数点桁数）と所要時間の丸め方針は仕様で定義されているか？ [Clarity, Spec §FR-014]

---

## Requirement Consistency — 仕様間の整合性

- [ ] CHK012 - data-model.md の状態遷移表（IDLE→ORIGIN_SET→ROUTING 等）と spec.md の受け入れシナリオにおける UI 表示要件は矛盾なく対応しているか？ [Consistency, Spec §US1–US4]
- [ ] CHK013 - ERROR 状態でのクリック時（エラークリア→新始点設定）の UI 要件は、ROUTE_DISPLAYED 後のクリック時と対称的に定義されているか？ [Consistency, Spec §Edge Cases]
- [ ] CHK014 - US2（始点・終点マーカー）の要件と、ルートリセット後に同じマーカーが再配置される US4 の要件でマーカーの外観仕様は一貫しているか？ [Consistency, Spec §US2, §US4]
- [ ] CHK015 - ステップマーカーのズームレベルによる表示/非表示要件は spec.md に含まれているか、またはその動作は「実装の詳細」として意図的に仕様外とされているか？ [Consistency, Gap]

---

## Acceptance Criteria Quality — 受け入れ基準の測定可能性

- [ ] CHK016 - SC-003「初めてのユーザーが操作説明なしにルートを表示できる」は客観的に検証可能な基準（ユーザーテスト手法・成功率など）に落とし込まれているか？ [Measurability, Spec §SC-003]
- [ ] CHK017 - SC-002「3秒以内にルートが表示される」は、計測開始・終了タイミング（終点クリックから路線描画完了まで）が明確に定義されているか？ [Measurability, Spec §SC-002]
- [ ] CHK018 - 複数の UI オーバーレイ（情報パネル・エラーパネル・ローディング・チェックボックスパネル）が同時に存在した場合の視覚的優先順位は要件として定義されているか？ [Measurability, Gap]

---

## Scenario Coverage — インタラクションフロー網羅性

- [ ] CHK019 - チェックボックスを ON にした状態で始点のみ設定し、終点未設定のままチェックを OFF にした場合の UI 要件は定義されているか？ [Coverage, Edge Case, Gap]
- [ ] CHK020 - 経路探索中（ROUTING 状態）にチェックボックスを操作しようとした場合の挙動要件は定義されているか？ [Coverage, Exception Flow, Gap]
- [ ] CHK021 - ルート表示完了後にチェックボックスを切り替えてリルートした場合、始点・終点マーカーが保持されることの要件は spec.md または追加仕様として文書化されているか？ [Coverage, Gap]
- [ ] CHK022 - 「経路が見つからない」（NoRoute）場合と「道路が見つからない」（NoSegment）場合で異なるメッセージを出す要件は定義されているか？ [Coverage, Spec §FR-010]

---

## Edge Case Coverage — 境界条件

- [ ] CHK023 - ターンバイターンのポップアップで道路名が空（`name` フィールドが空文字）の場合の表示要件は定義されているか？ [Edge Case, Gap]
- [ ] CHK024 - 非常に短いルート（ステップが1〜2件）や非常に長いルート（多数のステップ）での情報パネル・ステップマーカー表示の要件は定義されているか？ [Edge Case, Gap]

---

## Non-Functional Requirements — アクセシビリティ・レスポンシブ

- [ ] CHK025 - チェックボックス（`#avoid-highway`）に対してキーボード操作・スクリーンリーダー対応などのアクセシビリティ要件は定義されているか？ [Accessibility, Gap]
- [ ] CHK026 - 情報パネル・エラーパネル・チェックボックスパネルのモバイル/小画面ビューポートでのレイアウト要件は定義されているか？ [Responsiveness, Gap]
- [ ] CHK027 - Leaflet CDN が読み込めない場合（ネットワーク障害）の UI フォールバック要件は定義されているか？ [Resilience, Gap]

---

## Notes

- `[Gap]` = 現時点の spec.md に要件が見当たらない箇所（意図的な省略か要件漏れかを著者が判断する）
- `[Ambiguity]` = 用語・基準が複数の解釈を許す箇所
- チェック済みは `[x]` に変更し、「意図的に省略」と判断した項目はインラインでメモを追記する
- 高速道路回避機能は spec.md 外で追加実装されたため、CHK005・CHK006・CHK021 は仕様文書化の必要性を確認することを推奨
