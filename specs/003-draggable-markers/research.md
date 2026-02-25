# Research: マーカードラッグによる自動リルート

## Decision 1: Leaflet ドラッグ可能マーカーの実装方法

**Decision**: `L.marker(latlng, { draggable: true })` オプションと `dragend` イベントを使用する

**Rationale**:
- Leaflet 1.x に標準搭載されている機能であり、外部ライブラリ不要
- `dragend` イベントのコールバックで `e.target.getLatLng()` を呼ぶと
  ドロップ後の正確な座標を取得できる
- `marker.dragging.enable()` / `marker.dragging.disable()` で
  ランタイム時に動的に有効/無効を切り替えられる
- 既存の `L.marker()` 生成コードに `draggable: true` を1行追加するだけで有効化できる

**Alternatives considered**:
- マーカー削除→再配置方式: ドラッグ UX がなくなり操作感が悪い
- カスタムドラッグ実装（mousedown/mousemove/mouseup）: 不要な複雑さ。Leaflet 標準機能で十分

---

## Decision 2: リルートのトリガータイミング

**Decision**: `dragend` イベント（マウスボタンを放した瞬間）でリルートする

**Rationale**:
- `drag` イベント（移動中）は毎フレーム発火するため、
  リルートをかけるとリクエストが大量発生しパフォーマンスが悪化する
- ドロップ後1回だけリクエストすることで Constitution II（3秒以内）を満たしやすい
- Google Maps・Apple Maps 等の主要地図サービスも dragend でリルートするのが標準

**Alternatives considered**:
- `drag` イベント + デバウンス（500ms）: 実装が複雑になり、サンプルプロジェクトとしての
  読みやすさ（Constitution IV）を損なう
- `dragend` + 遅延リルート（setTimeout）: 不要な遅延で UX が悪化

---

## Decision 3: ドラッグ中の既存ルート表示

**Decision**: ドラッグ中はルート線・ステップマーカーを表示し続け、ドロップ後に `clearRouteOnly()` → `doRouting()` を呼ぶ

**Rationale**:
- `clearRouteOnly()` は既存の関数で、ルート線とステップマーカーだけを削除する
- ドラッグ中にルートを消すと視覚的に不安定になるため、ドロップ直後に消す
- 既存の `clearRouteOnly()` を再利用することでコードの重複を避けられる

---

## Decision 4: 経路探索中のドラッグ制御

**Decision**: `appState === State.ROUTING` のとき `marker.dragging.disable()` を呼び、
探索完了後に `marker.dragging.enable()` を呼ぶ

**Rationale**:
- `doRouting()` の開始時に disable、完了時（成功・失敗ともに）に enable することで
  二重リクエストを防止できる
- Leaflet の `marker.dragging.disable()` は即座に効果があり実装が簡潔

**Alternatives considered**:
- `dragend` ハンドラ内で `appState === ROUTING` をチェックして無視:
  ドラッグ操作自体は発生してしまうため、マーカー位置が変わるが
  `originLatLng`/`destinationLatLng` が更新されないという不整合が生じる

---

## Decision 5: ドラッグ後の appState 管理

**Decision**: `dragend` → `clearRouteOnly()` → `doRouting()` の順で呼ぶ

**Rationale**:
- `clearRouteOnly()` は appState を変更しないため、
  `doRouting()` 内で `appState = State.ROUTING` に遷移させる通常フローが使える
- ただし、`dragend` 時点で `appState` が `ROUTE_DISPLAYED` であることを確認してから
  処理を行う（始点のみ設定状態では `ORIGIN_SET` なのでリルートしない）

---

## Decision 6: 始点のみ設定時（ルートなし）のドラッグ

**Decision**: `appState === State.ORIGIN_SET` の場合、`dragend` では
`originLatLng` を更新するだけでリルートしない

**Rationale**:
- 終点がない状態では `doRouting()` を呼べない（`destinationLatLng` が null）
- 始点マーカーの移動はそのまま反映し、次に終点をクリックしたとき
  新しい始点位置からルートが計算される自然な動作になる

---

## Summary: 変更が必要なファイル

| ファイル | 変更内容 |
|---------|---------|
| `src/templates/index.html` | マーカー生成時に `draggable: true` 追加、`dragend` ハンドラ追加、ドラッグ中の dragging.disable/enable 制御 |
| `tests/e2e/test_route_flow.py` | E2E テスト追加（始点ドラッグリルート・終点ドラッグリルート・始点のみドラッグ） |

バックエンド（`src/config.py`, `src/main.py`）・設定ファイル（`config.json`）の変更は不要。
