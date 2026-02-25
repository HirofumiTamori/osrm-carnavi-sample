# Data Model: マーカードラッグによる自動リルート

このフィーチャーは新しいエンティティを追加しない。
既存のアプリケーション状態（JavaScript フロントエンド）を拡張する。

---

## 既存エンティティの拡張

### OriginMarker（始点マーカー）

**既存属性**:
- `latlng`: 始点の緯度経度
- `icon`: 緑色マーカーアイコン

**追加属性**:
- `draggable`: `true`（ドラッグ可能フラグ）

**追加イベント**:
- `dragend`: ドロップ完了時に `originLatLng` を更新し、
  `appState === ORIGIN_SET` の場合はそのまま、
  `appState === ROUTE_DISPLAYED` の場合は `clearRouteOnly()` → `doRouting()` を実行

---

### DestinationMarker（終点マーカー）

**既存属性**:
- `latlng`: 終点の緯度経度
- `icon`: 赤色マーカーアイコン

**追加属性**:
- `draggable`: `true`（ドラッグ可能フラグ）

**追加イベント**:
- `dragend`: ドロップ完了時に `destinationLatLng` を更新し、
  `clearRouteOnly()` → `doRouting()` を実行
  （終点マーカーは常に `ROUTE_DISPLAYED` 状態でのみ存在する）

---

## アプリケーション状態遷移（拡張）

```
IDLE
  │ クリック
  ▼
ORIGIN_SET ←─────── dragend (始点移動)
  │ クリック
  ▼
ROUTING ──────────── doRouting() 呼び出し中
  │ 成功
  ▼
ROUTE_DISPLAYED ←── dragend (始点 or 終点移動) → clearRouteOnly → ROUTING
  │ エラー
  ▼
ERROR ←──────────── dragend → clearRouteOnly → ROUTING
  │ クリック
  ▼
IDLE
```

**ドラッグ中の制約**:
- `ROUTING` 状態では `marker.dragging.disable()` が呼ばれ操作不可
- `ROUTING` 完了後（成功・失敗ともに）`marker.dragging.enable()` を呼ぶ

---

## 変数マッピング（JavaScript）

| 変数 | 型 | 役割 | dragend での更新 |
|------|----|------|----------------|
| `originLatLng` | `L.LatLng` | 始点座標 | `e.target.getLatLng()` で上書き |
| `destinationLatLng` | `L.LatLng` | 終点座標 | `e.target.getLatLng()` で上書き |
| `originMarker` | `L.Marker` | 始点マーカー参照 | 変更なし（同じオブジェクトが移動） |
| `destinationMarker` | `L.Marker` | 終点マーカー参照 | 変更なし（同じオブジェクトが移動） |
